//! 2x Oversampled 64-bit Mastering EQ Engine: 1073 Equalizer + 7-Band Parametric EQ.
//!
//! Uses Andrew Simper's (Cytomic) Linear Trapezoidal Integrated State Variable Filter
//! (TPT SVF) inside a 2x polyphase IIR oversampled f64 domain (-99 dB alias rejection).
//!
//! Advantages over native Web Audio BiquadFilterNode:
//!   - Uncramped high-frequency shelves & bells past 20 kHz (Nyquist at 2*Fs)
//!   - 64-bit internal precision (zero low-frequency quantization noise at 20-60 Hz)
//!   - Unconditionally stable under fast real-time modulation & filter-type switching
//!   - Zero heap allocations in process()

use crate::oversample::{Downsampler2x, Upsampler2x};
use std::f64::consts::PI;

pub const PEQ_BAND_COUNT: usize = 7;
const SQRT2_INV: f64 = std::f64::consts::FRAC_1_SQRT_2;

#[derive(Clone, Copy, PartialEq, Eq)]
pub enum FilterKind {
    Bypass = 0,
    HighPass = 1,
    LowPass = 2,
    LowShelf = 3,
    HighShelf = 4,
    Notch = 5,
    Peaking = 6,
}

impl FilterKind {
    pub fn from_i32(v: i32) -> Self {
        match v {
            1 => Self::HighPass,
            2 => Self::LowPass,
            3 => Self::LowShelf,
            4 => Self::HighShelf,
            5 => Self::Notch,
            6 => Self::Peaking,
            _ => Self::Bypass,
        }
    }
}

#[derive(Clone, Copy)]
struct SvfCoeffs {
    a1: f64,
    a2: f64,
    a3: f64,
    m0: f64,
    m1: f64,
    m2: f64,
}

impl SvfCoeffs {
    fn bypass() -> Self {
        Self {
            a1: 1.0,
            a2: 0.0,
            a3: 0.0,
            m0: 1.0,
            m1: 0.0,
            m2: 0.0,
        }
    }

    fn design(kind: FilterKind, freq: f64, q: f64, gain_db: f64, fs: f64) -> Self {
        if kind == FilterKind::Bypass {
            return Self::bypass();
        }
        let f = freq.clamp(10.0, 0.48 * fs);
        let q = q.clamp(0.1, 20.0);
        let gdb = gain_db.clamp(-24.0, 24.0);

        // Treat near-zero gain bells/shelves as exact bypass
        if matches!(
            kind,
            FilterKind::Peaking | FilterKind::LowShelf | FilterKind::HighShelf
        ) && gdb.abs() < 1e-4
        {
            return Self::bypass();
        }

        let a_amp = 10.0_f64.powf(gdb / 40.0);
        let base_g = (PI * f / fs).tan();

        let (g, k, m0, m1, m2) = match kind {
            FilterKind::LowPass => (base_g, 1.0 / q, 0.0, 0.0, 1.0),
            FilterKind::HighPass => {
                let k = 1.0 / q;
                (base_g, k, 1.0, -k, -1.0)
            }
            FilterKind::Notch => {
                let k = 1.0 / q;
                (base_g, k, 1.0, -k, 0.0)
            }
            FilterKind::Peaking => {
                let k = 1.0 / (q * a_amp);
                (base_g, k, 1.0, k * (a_amp * a_amp - 1.0), 0.0)
            }
            FilterKind::LowShelf => {
                let g_ls = base_g / a_amp.sqrt();
                let k = 1.0 / SQRT2_INV; // S = 1 shelf slope (k = sqrt(2))
                (g_ls, k, 1.0, k * (a_amp - 1.0), a_amp * a_amp - 1.0)
            }
            FilterKind::HighShelf => {
                let g_hs = base_g * a_amp.sqrt();
                let k = 1.0 / SQRT2_INV; // S = 1 shelf slope (k = sqrt(2))
                let a2 = a_amp * a_amp;
                (g_hs, k, a2, k * (1.0 - a_amp) * a_amp, 1.0 - a2)
            }
            FilterKind::Bypass => return Self::bypass(),
        };

        let a1 = 1.0 / (1.0 + g * (g + k));
        let a2 = g * a1;
        let a3 = g * a2;
        Self {
            a1,
            a2,
            a3,
            m0,
            m1,
            m2,
        }
    }
}

#[derive(Clone, Copy)]
struct SvfStereo {
    target: SvfCoeffs,
    cur: SvfCoeffs,
    active: bool,
    // Left integrator states
    ic1_l: f64,
    ic2_l: f64,
    // Right integrator states
    ic1_r: f64,
    ic2_r: f64,
}

impl SvfStereo {
    fn new() -> Self {
        let b = SvfCoeffs::bypass();
        Self {
            target: b,
            cur: b,
            active: false,
            ic1_l: 0.0,
            ic2_l: 0.0,
            ic1_r: 0.0,
            ic2_r: 0.0,
        }
    }

    fn reset(&mut self) {
        self.ic1_l = 0.0;
        self.ic2_l = 0.0;
        self.ic1_r = 0.0;
        self.ic2_r = 0.0;
        self.cur = self.target;
    }

    fn set(&mut self, kind: FilterKind, freq: f64, q: f64, gain_db: f64, fs: f64, snap: bool) {
        let c = SvfCoeffs::design(kind, freq, q, gain_db, fs);
        let is_bypass = (c.m0 - 1.0).abs() < 1e-9 && c.m1.abs() < 1e-9 && c.m2.abs() < 1e-9;
        self.target = c;
        if snap {
            self.cur = c;
            self.active = !is_bypass;
            if is_bypass {
                self.ic1_l = 0.0;
                self.ic2_l = 0.0;
                self.ic1_r = 0.0;
                self.ic2_r = 0.0;
            }
        } else if !is_bypass {
            self.active = true;
        }
    }

    #[inline(always)]
    fn smooth_step(&mut self, sc: f64) {
        self.cur.a1 += sc * (self.target.a1 - self.cur.a1);
        self.cur.a2 += sc * (self.target.a2 - self.cur.a2);
        self.cur.a3 += sc * (self.target.a3 - self.cur.a3);
        self.cur.m0 += sc * (self.target.m0 - self.cur.m0);
        self.cur.m1 += sc * (self.target.m1 - self.cur.m1);
        self.cur.m2 += sc * (self.target.m2 - self.cur.m2);

        // Mark inactive once smoothly settled to exact bypass
        if (self.target.m0 - 1.0).abs() < 1e-9
            && self.target.m1.abs() < 1e-9
            && self.target.m2.abs() < 1e-9
            && (self.cur.m0 - 1.0).abs() < 1e-6
            && self.cur.m1.abs() < 1e-6
            && self.cur.m2.abs() < 1e-6
        {
            self.cur = self.target;
            self.active = false;
            self.ic1_l = 0.0;
            self.ic2_l = 0.0;
            self.ic1_r = 0.0;
            self.ic2_r = 0.0;
        }
    }

    #[inline(always)]
    fn process_sample(&mut self, xl: f64, xr: f64) -> (f64, f64) {
        let c = self.cur;

        let v3_l = xl - self.ic2_l;
        let v1_l = c.a1 * self.ic1_l + c.a2 * v3_l;
        let v2_l = self.ic2_l + c.a2 * self.ic1_l + c.a3 * v3_l;
        let n1_l = 2.0 * v1_l - self.ic1_l;
        let n2_l = 2.0 * v2_l - self.ic2_l;
        self.ic1_l = if n1_l.abs() < 1e-24 { 0.0 } else { n1_l };
        self.ic2_l = if n2_l.abs() < 1e-24 { 0.0 } else { n2_l };
        let yl = c.m0 * xl + c.m1 * v1_l + c.m2 * v2_l;

        let v3_r = xr - self.ic2_r;
        let v1_r = c.a1 * self.ic1_r + c.a2 * v3_r;
        let v2_r = self.ic2_r + c.a2 * self.ic1_r + c.a3 * v3_r;
        let n1_r = 2.0 * v1_r - self.ic1_r;
        let n2_r = 2.0 * v2_r - self.ic2_r;
        self.ic1_r = if n1_r.abs() < 1e-24 { 0.0 } else { n1_r };
        self.ic2_r = if n2_r.abs() < 1e-24 { 0.0 } else { n2_r };
        let yr = c.m0 * xr + c.m1 * v1_r + c.m2 * v2_r;

        (yl, yr)
    }
}

#[derive(Clone, Copy)]
struct PeqBandParams {
    kind: FilterKind,
    freq: f64,
    q: f64,
    gain_db: f64,
}

impl Default for PeqBandParams {
    fn default() -> Self {
        Self {
            kind: FilterKind::Bypass,
            freq: 1000.0,
            q: 1.0,
            gain_db: 0.0,
        }
    }
}

pub struct EqEngine {
    fs_2x: f64,
    smooth_coeff_2x: f64,

    // 2x polyphase IIR oversamplers
    up_l: Upsampler2x,
    up_r: Upsampler2x,
    dn_l: Downsampler2x,
    dn_r: Downsampler2x,

    // 1073 Equalizer filters (4 bands) + smoothed output/phase trim
    eq_hp: SvfStereo,
    eq_low: SvfStereo,
    eq_mid: SvfStereo,
    eq_high: SvfStereo,
    target_out_gain: f64,
    cur_out_gain: f64,

    // 7-Band Parametric EQ
    peq_enabled: bool,
    peq_params: [PeqBandParams; PEQ_BAND_COUNT],
    peq_bands: [SvfStereo; PEQ_BAND_COUNT],
}

impl EqEngine {
    pub fn new(sample_rate: f32) -> Self {
        let sr = if sample_rate.is_finite() && sample_rate >= 8000.0 && sample_rate <= 192000.0 {
            sample_rate as f64
        } else {
            48000.0
        };
        let fs_2x = sr * 2.0;
        // 5 ms smooth coefficient at 2x rate
        let smooth_coeff_2x = 1.0 - (-1.0 / (fs_2x * 0.005)).exp();

        Self {
            fs_2x,
            smooth_coeff_2x,
            up_l: Upsampler2x::new(),
            up_r: Upsampler2x::new(),
            dn_l: Downsampler2x::new(),
            dn_r: Downsampler2x::new(),
            eq_hp: SvfStereo::new(),
            eq_low: SvfStereo::new(),
            eq_mid: SvfStereo::new(),
            eq_high: SvfStereo::new(),
            target_out_gain: 1.0,
            cur_out_gain: 1.0,
            peq_enabled: false,
            peq_params: [PeqBandParams::default(); PEQ_BAND_COUNT],
            peq_bands: [SvfStereo::new(); PEQ_BAND_COUNT],
        }
    }

    pub fn reset(&mut self) {
        self.up_l.reset();
        self.up_r.reset();
        self.dn_l.reset();
        self.dn_r.reset();
        self.eq_hp.reset();
        self.eq_low.reset();
        self.eq_mid.reset();
        self.eq_high.reset();
        self.cur_out_gain = self.target_out_gain;
        for b in &mut self.peq_bands {
            b.reset();
        }
    }

    #[allow(clippy::too_many_arguments)]
    pub fn set_1073(
        &mut self,
        enabled: bool,
        hp_hz: f32,
        low_hz: f32,
        low_db: f32,
        mid_hz: f32,
        mid_db: f32,
        high_db: f32,
        phase_invert: bool,
        out_db: f32,
        snap: bool,
    ) {
        let fs = self.fs_2x;
        let hp = if enabled && hp_hz.is_finite() && hp_hz > 20.5 {
            FilterKind::HighPass
        } else {
            FilterKind::Bypass
        };
        self.eq_hp
            .set(hp, (hp_hz as f64).clamp(20.0, 500.0), SQRT2_INV, 0.0, fs, snap);

        let low_k = if enabled && low_hz.is_finite() && low_hz > 0.0 {
            FilterKind::LowShelf
        } else {
            FilterKind::Bypass
        };
        self.eq_low.set(
            low_k,
            (low_hz as f64).clamp(20.0, 1000.0),
            SQRT2_INV,
            if enabled { low_db as f64 } else { 0.0 },
            fs,
            snap,
        );

        let mid_k = if enabled && mid_hz.is_finite() && mid_hz > 0.0 {
            FilterKind::Peaking
        } else {
            FilterKind::Bypass
        };
        self.eq_mid.set(
            mid_k,
            (mid_hz as f64).clamp(100.0, 16000.0),
            1.1,
            if enabled { mid_db as f64 } else { 0.0 },
            fs,
            snap,
        );

        let hi_k = if enabled {
            FilterKind::HighShelf
        } else {
            FilterKind::Bypass
        };
        // Analog 1073 12k shelf corner at 6800 Hz (uncramped at 2x Fs)
        self.eq_high.set(
            hi_k,
            6800.0,
            SQRT2_INV,
            if enabled { high_db as f64 } else { 0.0 },
            fs,
            snap,
        );

        let out_lin = 10.0_f64.powf((out_db as f64).clamp(-24.0, 24.0) / 20.0);
        self.target_out_gain = if phase_invert { -out_lin } else { out_lin };
        if snap {
            self.cur_out_gain = self.target_out_gain;
        }
    }

    pub fn set_peq_enabled(&mut self, enabled: bool, snap: bool) {
        self.peq_enabled = enabled;
        let fs = self.fs_2x;
        for i in 0..PEQ_BAND_COUNT {
            let p = self.peq_params[i];
            let k = if enabled { p.kind } else { FilterKind::Bypass };
            self.peq_bands[i].set(k, p.freq, p.q, p.gain_db, fs, snap);
        }
    }

    pub fn set_peq_band(
        &mut self,
        index: usize,
        kind: FilterKind,
        freq: f32,
        q: f32,
        gain_db: f32,
        snap: bool,
    ) {
        if index >= PEQ_BAND_COUNT {
            return;
        }
        let p = PeqBandParams {
            kind,
            freq: if freq.is_finite() { freq as f64 } else { 1000.0 },
            q: if q.is_finite() { q as f64 } else { 1.0 },
            gain_db: if gain_db.is_finite() {
                gain_db as f64
            } else {
                0.0
            },
        };
        self.peq_params[index] = p;
        let eff_kind = if self.peq_enabled {
            p.kind
        } else {
            FilterKind::Bypass
        };
        self.peq_bands[index].set(eff_kind, p.freq, p.q, p.gain_db, self.fs_2x, snap);
    }

    fn any_filter_active(&self) -> bool {
        if self.eq_hp.active || self.eq_low.active || self.eq_mid.active || self.eq_high.active {
            return true;
        }
        for b in &self.peq_bands {
            if b.active {
                return true;
            }
        }
        false
    }

    /// Process a stereo block of `frames` samples. Zero heap allocations.
    pub fn process(
        &mut self,
        in_l: &[f32],
        in_r: &[f32],
        out_l: &mut [f32],
        out_r: &mut [f32],
        frames: usize,
    ) {
        let sc = self.smooth_coeff_2x;
        let filters_on = self.any_filter_active();
        // Fast path when both 1073 and 7-Band PEQ filters are completely flat:
        // apply smoothed output/phase trim directly at 1x rate with zero oversampling cost.
        if !filters_on {
            let gain_unity = (self.target_out_gain - 1.0).abs() < 1e-6
                && (self.cur_out_gain - 1.0).abs() < 1e-6;
            if gain_unity {
                for i in 0..frames {
                    out_l[i] = if in_l[i].is_finite() { in_l[i] } else { 0.0 };
                    out_r[i] = if in_r[i].is_finite() { in_r[i] } else { 0.0 };
                }
            } else {
                let sc1 = 1.0 - (1.0 - sc) * (1.0 - sc);
                for i in 0..frames {
                    self.cur_out_gain += sc1 * (self.target_out_gain - self.cur_out_gain);
                    let g = self.cur_out_gain as f32;
                    let xl = if in_l[i].is_finite() { in_l[i] } else { 0.0 };
                    let xr = if in_r[i].is_finite() { in_r[i] } else { 0.0 };
                    out_l[i] = xl * g;
                    out_r[i] = xr * g;
                }
            }
            return;
        }

        for i in 0..frames {
            let xl_in = if in_l[i].is_finite() {
                in_l[i] as f64
            } else {
                0.0
            };
            let xr_in = if in_r[i].is_finite() {
                in_r[i] as f64
            } else {
                0.0
            };

            let os_l = self.up_l.process_f64(xl_in);
            let os_r = self.up_r.process_f64(xr_in);
            let mut y_os_l = [0.0_f64; 2];
            let mut y_os_r = [0.0_f64; 2];

            for k in 0..2 {
                let mut l = os_l[k];
                let mut r = os_r[k];

                // 1. 1073 Equalizer (HPF -> Low Shelf -> Mid Bell -> High 12k Shelf)
                if self.eq_hp.active {
                    self.eq_hp.smooth_step(sc);
                    let p = self.eq_hp.process_sample(l, r);
                    l = p.0;
                    r = p.1;
                }
                if self.eq_low.active {
                    self.eq_low.smooth_step(sc);
                    let p = self.eq_low.process_sample(l, r);
                    l = p.0;
                    r = p.1;
                }
                if self.eq_mid.active {
                    self.eq_mid.smooth_step(sc);
                    let p = self.eq_mid.process_sample(l, r);
                    l = p.0;
                    r = p.1;
                }
                if self.eq_high.active {
                    self.eq_high.smooth_step(sc);
                    let p = self.eq_high.process_sample(l, r);
                    l = p.0;
                    r = p.1;
                }

                // 1073 Phase + Output Trim
                self.cur_out_gain += sc * (self.target_out_gain - self.cur_out_gain);
                l *= self.cur_out_gain;
                r *= self.cur_out_gain;

                // 2. 7-Band Parametric Equalizer
                for b in 0..PEQ_BAND_COUNT {
                    if self.peq_bands[b].active {
                        self.peq_bands[b].smooth_step(sc);
                        let p = self.peq_bands[b].process_sample(l, r);
                        l = p.0;
                        r = p.1;
                    }
                }

                y_os_l[k] = l;
                y_os_r[k] = r;
            }

            out_l[i] = self.dn_l.process_f64(y_os_l[0], y_os_l[1]) as f32;
            out_r[i] = self.dn_r.process_f64(y_os_r[0], y_os_r[1]) as f32;
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    fn measure_gain_db(eq: &mut EqEngine, sr: f64, freq: f64) -> f64 {
        eq.reset();
        let total = 4096;
        let warmup = 1024;
        let mut in_l = [0.0_f32; 128];
        let mut in_r = [0.0_f32; 128];
        let mut out_l = [0.0_f32; 128];
        let mut out_r = [0.0_f32; 128];
        let mut e_in = 0.0_f64;
        let mut e_out = 0.0_f64;
        for start in (0..total).step_by(128) {
            for i in 0..128 {
                let n = start + i;
                let s = 0.25 * (2.0 * PI * freq * (n as f64) / sr).sin();
                in_l[i] = s as f32;
                in_r[i] = s as f32;
                if n >= warmup {
                    e_in += s * s;
                }
            }
            eq.process(&in_l, &in_r, &mut out_l, &mut out_r, 128);
            if start >= warmup {
                for i in 0..128 {
                    let y = out_l[i] as f64;
                    e_out += y * y;
                }
            }
        }
        10.0 * (e_out / e_in).max(1e-12).log10()
    }

    #[test]
    fn flat_eq_is_exact_unity() {
        let mut eq = EqEngine::new(48000.0);
        eq.set_1073(true, 20.0, 60.0, 0.0, 1600.0, 0.0, 0.0, false, 0.0, true);
        eq.set_peq_enabled(false, true);
        for &f in &[100.0, 1000.0, 10000.0, 18000.0] {
            let db = measure_gain_db(&mut eq, 48000.0, f);
            assert!(db.abs() < 0.01, "Flat EQ error at {} Hz: {:.4} dB", f, db);
        }
    }

    #[test]
    fn high_freq_bell_is_uncramped_near_nyquist() {
        // A +12 dB peaking bell at 14 kHz, Q=1.0 on 44.1 kHz sample rate:
        // At 1x bilinear, 18 kHz is cramped down to ~+5.5 dB.
        // At 2x oversampling, 14 kHz hits exact +12.0 dB and 18 kHz stays open (> +7.5 dB)!
        let sr = 44100.0;
        let mut eq = EqEngine::new(sr as f32);
        eq.set_1073(false, 20.0, 60.0, 0.0, 1600.0, 0.0, 0.0, false, 0.0, true);
        eq.set_peq_enabled(true, true);
        eq.set_peq_band(0, FilterKind::Peaking, 14000.0, 1.0, 12.0, true);

        let g14 = measure_gain_db(&mut eq, sr, 14000.0);
        let g18 = measure_gain_db(&mut eq, sr, 18000.0);
        let g1 = measure_gain_db(&mut eq, sr, 1000.0);

        assert!((g14 - 12.0).abs() < 0.15, "14 kHz peak error: {:.3} dB", g14);
        assert!(g18 > 7.5, "18 kHz should remain uncramped (> 7.5 dB), got {:.3} dB", g18);
        assert!(g1.abs() < 0.15, "1 kHz should be near 0 dB, got {:.3} dB", g1);
    }

    #[test]
    fn neve_1073_bands_and_phase_invert() {
        let sr = 48000.0;
        let mut eq = EqEngine::new(sr as f32);
        // 1073: HPF 160 Hz, Mid +6 dB @ 1600 Hz, High +6 dB (6800 Hz shelf), Out +3 dB
        eq.set_1073(true, 160.0, 60.0, 0.0, 1600.0, 6.0, 6.0, false, 3.0, true);

        let g40 = measure_gain_db(&mut eq, sr, 40.0);
        let g1600 = measure_gain_db(&mut eq, sr, 1600.0);
        let g16k = measure_gain_db(&mut eq, sr, 16000.0);

        // 40 Hz is 2 octaves below 160 Hz 12 dB/oct HPF -> ~ -24 dB + 3 dB out = -21 dB
        assert!(g40 < -18.0, "HPF 160 Hz should strongly cut 40 Hz, got {:.2} dB", g40);
        // 1600 Hz: +6 dB mid + 3 dB out + tiny shelf skirt ~= +9.0..+9.5 dB
        assert!((g1600 - 9.0).abs() < 0.7, "1600 Hz gain unexpected: {:.2} dB", g1600);
        // 16 kHz: +6 dB high shelf + 3 dB out ~= +9.0 dB
        assert!((g16k - 9.0).abs() < 0.5, "16 kHz shelf gain unexpected: {:.2} dB", g16k);

        // Verify phase inversion flips sign
        let mut eq_inv = EqEngine::new(sr as f32);
        eq_inv.set_1073(false, 20.0, 60.0, 0.0, 1600.0, 0.0, 0.0, true, 0.0, true);
        let in_l = [0.5_f32; 128];
        let in_r = [-0.25_f32; 128];
        let mut out_l = [0.0_f32; 128];
        let mut out_r = [0.0_f32; 128];
        eq_inv.process(&in_l, &in_r, &mut out_l, &mut out_r, 128);
        assert!((out_l[100] + 0.5).abs() < 1e-4, "Phase invert L failed: {}", out_l[100]);
        assert!((out_r[100] - 0.25).abs() < 1e-4, "Phase invert R failed: {}", out_r[100]);
    }

    #[test]
    fn peq_all_filter_types_and_nan_safe() {
        let sr = 48000.0;
        let mut eq = EqEngine::new(sr as f32);
        eq.set_peq_enabled(true, true);
        // Notch at 1000 Hz, Q=4
        eq.set_peq_band(0, FilterKind::Notch, 1000.0, 4.0, 0.0, true);
        let g_notch = measure_gain_db(&mut eq, sr, 1000.0);
        assert!(g_notch < -30.0, "Notch at 1 kHz failed: {:.2} dB", g_notch);

        // Lowpass at 2000 Hz, Q=0.707
        eq.set_peq_band(0, FilterKind::LowPass, 2000.0, SQRT2_INV as f32, 0.0, true);
        let g_lp_8k = measure_gain_db(&mut eq, sr, 8000.0);
        assert!(g_lp_8k < -20.0, "LowPass 2 kHz failed at 8 kHz: {:.2} dB", g_lp_8k);

        // NaN/Inf safety
        let in_l = [f32::NAN; 128];
        let in_r = [f32::INFINITY; 128];
        let mut out_l = [0.0_f32; 128];
        let mut out_r = [0.0_f32; 128];
        eq.process(&in_l, &in_r, &mut out_l, &mut out_r, 128);
        assert!(out_l.iter().all(|v| v.is_finite()));
        assert!(out_r.iter().all(|v| v.is_finite()));
    }
}

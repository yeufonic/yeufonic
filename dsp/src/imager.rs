//! Vintage Stereo Imager & Spatial Processor ("BiG [STUDIO]").
//!
//! Features:
//!   - 64-bit M/S matrix with 90 Hz mono bass anchor on Side
//!   - Range HPF (2800 Hz HIGH .. 180 Hz OPEN) + Stage allpass depth (350 Hz .. 3200 Hz)
//!   - Smoothly interpolated Bigness stereo width (1.0x .. 2.4x) + 85 Hz Bass Punch (+3 dB Mid)
//!   - 4x polyphase IIR oversampled Valve Tube Harmonics (zero aliasing, unity-calibrated)
//!   - Stereo phase correlation telemetry (-1.0 .. +1.0)
//!   - Zero heap allocations in process()

use crate::oversample::{Downsampler4x, Upsampler4x};
use std::f64::consts::TAU;

#[inline(always)]
fn sanitize(x: f32) -> f32 {
    if x.is_finite() {
        x
    } else {
        0.0
    }
}

#[inline(always)]
fn flush_denormal(x: f64) -> f64 {
    if x.abs() < 1e-24 {
        0.0
    } else {
        x
    }
}

#[derive(Clone, Copy)]
struct Biquad {
    b0: f64,
    b1: f64,
    b2: f64,
    a1: f64,
    a2: f64,
    z1: f64,
    z2: f64,
}

impl Biquad {
    fn unity() -> Self {
        Self {
            b0: 1.0,
            b1: 0.0,
            b2: 0.0,
            a1: 0.0,
            a2: 0.0,
            z1: 0.0,
            z2: 0.0,
        }
    }

    fn set_highpass(&mut self, sr: f64, hz: f64) {
        let w0 = TAU * (hz.clamp(20.0, 0.45 * sr)) / sr;
        let cos = w0.cos();
        let sin = w0.sin();
        let alpha = sin / (2.0 * std::f64::consts::FRAC_1_SQRT_2);
        let a0 = 1.0 + alpha;
        self.b0 = ((1.0 + cos) * 0.5) / a0;
        self.b1 = -(1.0 + cos) / a0;
        self.b2 = ((1.0 + cos) * 0.5) / a0;
        self.a1 = (-2.0 * cos) / a0;
        self.a2 = (1.0 - alpha) / a0;
    }

    fn set_allpass(&mut self, sr: f64, hz: f64) {
        let w0 = TAU * (hz.clamp(40.0, 0.45 * sr)) / sr;
        let cos = w0.cos();
        let sin = w0.sin();
        let alpha = sin / (2.0 * std::f64::consts::FRAC_1_SQRT_2);
        let a0 = 1.0 + alpha;
        self.b0 = (1.0 - alpha) / a0;
        self.b1 = (-2.0 * cos) / a0;
        self.b2 = (1.0 + alpha) / a0;
        self.a1 = (-2.0 * cos) / a0;
        self.a2 = (1.0 - alpha) / a0;
    }

    fn set_lowshelf(&mut self, sr: f64, hz: f64, gain_db: f64) {
        if gain_db.abs() < 1e-3 {
            self.b0 = 1.0;
            self.b1 = 0.0;
            self.b2 = 0.0;
            self.a1 = 0.0;
            self.a2 = 0.0;
            return;
        }
        let a = 10.0_f64.powf(gain_db.clamp(-12.0, 12.0) / 40.0);
        let w0 = TAU * hz / sr;
        let cos = w0.cos();
        let sin = w0.sin();
        let s_alpha = sin * 0.5 * std::f64::consts::SQRT_2 * a.sqrt();
        let a0 = (a + 1.0) + (a - 1.0) * cos + 2.0 * s_alpha;
        self.b0 = (a * ((a + 1.0) - (a - 1.0) * cos + 2.0 * s_alpha)) / a0;
        self.b1 = (2.0 * a * ((a - 1.0) - (a + 1.0) * cos)) / a0;
        self.b2 = (a * ((a + 1.0) - (a - 1.0) * cos - 2.0 * s_alpha)) / a0;
        self.a1 = (-2.0 * ((a - 1.0) + (a + 1.0) * cos)) / a0;
        self.a2 = ((a + 1.0) + (a - 1.0) * cos - 2.0 * s_alpha) / a0;
    }

    fn reset(&mut self) {
        self.z1 = 0.0;
        self.z2 = 0.0;
    }

    #[inline(always)]
    fn process(&mut self, x: f64) -> f64 {
        let y = self.b0 * x + self.z1;
        self.z1 = flush_denormal(self.b1 * x - self.a1 * y + self.z2);
        self.z2 = flush_denormal(self.b2 * x - self.a2 * y);
        y
    }
}

/// First-order 5 Hz DC blocker at 4x oversampled rate for asymmetric valve saturation.
#[derive(Clone, Copy)]
struct DcBlocker {
    r: f64,
    x1: f64,
    y1: f64,
}

impl DcBlocker {
    fn new(fs_os: f64) -> Self {
        Self {
            r: (-TAU * 5.0 / fs_os).exp(),
            x1: 0.0,
            y1: 0.0,
        }
    }

    fn reset(&mut self) {
        self.x1 = 0.0;
        self.y1 = 0.0;
    }

    #[inline(always)]
    fn process(&mut self, x: f64) -> f64 {
        let y = x - self.x1 + self.r * self.y1;
        self.x1 = x;
        self.y1 = flush_denormal(y);
        self.y1
    }
}

pub struct Imager2420 {
    sr: f64,
    smooth_coeff: f64,

    // Target parameters
    enabled: bool,
    last_range_hz: f64,
    last_stage_hz: f64,
    last_bass_on: bool,
    target_width: f64,
    target_harmonics: f64,
    target_drive: f64,

    // Smoothed parameters
    cur_wet: f64,
    cur_width: f64,
    cur_harmonics: f64,
    cur_drive: f64,

    // M/S filters
    mid_bass: Biquad,
    side_hp: Biquad,
    side_range: Biquad,
    side_stage: Biquad,

    // 4x oversampled valve tube harmonics
    up_l: Upsampler4x,
    up_r: Upsampler4x,
    dn_l: Downsampler4x,
    dn_r: Downsampler4x,
    dc_l: DcBlocker,
    dc_r: DcBlocker,

    // Stereo phase correlation (-1.0 .. +1.0)
    last_correlation: f32,
}

impl Imager2420 {
    pub fn new(sample_rate: f32) -> Self {
        let sr = if sample_rate.is_finite() && sample_rate >= 8000.0 && sample_rate <= 192000.0 {
            sample_rate as f64
        } else {
            48000.0
        };
        let smooth_coeff = 1.0 - (-1.0 / (sr * 0.008)).exp();
        let mut side_hp = Biquad::unity();
        side_hp.set_highpass(sr, 90.0);
        let mut side_range = Biquad::unity();
        side_range.set_highpass(sr, 800.0);
        let mut side_stage = Biquad::unity();
        side_stage.set_allpass(sr, 1200.0);

        Self {
            sr,
            smooth_coeff,
            enabled: false,
            last_range_hz: 800.0,
            last_stage_hz: 1200.0,
            last_bass_on: false,
            target_width: 1.0,
            target_harmonics: 0.0,
            target_drive: 1.0,
            cur_wet: 0.0,
            cur_width: 1.0,
            cur_harmonics: 0.0,
            cur_drive: 1.0,
            mid_bass: Biquad::unity(),
            side_hp,
            side_range,
            side_stage,
            up_l: Upsampler4x::new(),
            up_r: Upsampler4x::new(),
            dn_l: Downsampler4x::new(),
            dn_r: Downsampler4x::new(),
            dc_l: DcBlocker::new(sr * 4.0),
            dc_r: DcBlocker::new(sr * 4.0),
            last_correlation: 1.0,
        }
    }

    pub fn reset(&mut self) {
        self.mid_bass.reset();
        self.side_hp.reset();
        self.side_range.reset();
        self.side_stage.reset();
        self.up_l.reset();
        self.up_r.reset();
        self.dn_l.reset();
        self.dn_r.reset();
        self.dc_l.reset();
        self.dc_r.reset();
        self.cur_wet = if self.enabled { 1.0 } else { 0.0 };
        self.cur_width = self.target_width;
        self.cur_harmonics = self.target_harmonics;
        self.cur_drive = self.target_drive;
        self.last_correlation = 1.0;
    }

    #[allow(clippy::too_many_arguments)]
    pub fn set_params(
        &mut self,
        enabled: bool,
        range_val: f32,
        stage_val: f32,
        bigness_val: f32,
        bass_on: bool,
        harmonics_on: bool,
        tube_harmonics_val: f32,
        snap: bool,
    ) {
        self.enabled = enabled;

        // Range: 1 (HIGH, 2800 Hz) .. 9 (OPEN, 180 Hz)
        let rv = if range_val.is_finite() && range_val >= 1.0 {
            (range_val as f64).clamp(1.0, 9.0)
        } else {
            5.0
        };
        let range_hz = 2800.0 * (180.0_f64 / 2800.0).powf((rv - 1.0) / 8.0);
        if (range_hz - self.last_range_hz).abs() > 0.5 {
            self.last_range_hz = range_hz;
            self.side_range.set_highpass(self.sr, range_hz);
        }

        // Stage: 1 (BACK, 350 Hz) .. 9 (FRONT, 3200 Hz)
        let sv = if stage_val.is_finite() && stage_val >= 1.0 {
            (stage_val as f64).clamp(1.0, 9.0)
        } else {
            5.0
        };
        let stage_hz = 350.0 * (3200.0_f64 / 350.0).powf((sv - 1.0) / 8.0);
        if (stage_hz - self.last_stage_hz).abs() > 0.5 {
            self.last_stage_hz = stage_hz;
            self.side_stage.set_allpass(self.sr, stage_hz);
        }

        // Bigness: 1 (1.0x) .. 9 (2.4x)
        let bv = if bigness_val.is_finite() && bigness_val >= 0.0 {
            (bigness_val as f64).clamp(0.0, 9.0)
        } else {
            1.0
        };
        self.target_width = if bv <= 1.0 {
            bv
        } else {
            1.0 + ((bv - 1.0) / 8.0) * 1.4
        };

        if bass_on != self.last_bass_on {
            self.last_bass_on = bass_on;
            self.mid_bass
                .set_lowshelf(self.sr, 85.0, if bass_on { 3.0 } else { 0.0 });
        }

        let th = if tube_harmonics_val.is_finite() && tube_harmonics_val >= 1.0 {
            (tube_harmonics_val as f64).clamp(1.0, 9.0)
        } else {
            1.0
        };
        self.target_harmonics = if harmonics_on { 1.0 } else { 0.0 };
        self.target_drive = if harmonics_on {
            1.0 + ((th - 1.0) / 8.0) * 0.8
        } else {
            1.0
        };

        if snap {
            self.cur_wet = if enabled { 1.0 } else { 0.0 };
            self.cur_width = self.target_width;
            self.cur_harmonics = self.target_harmonics;
            self.cur_drive = self.target_drive;
        }
    }

    pub fn correlation(&self) -> f32 {
        self.last_correlation
    }

    #[inline(always)]
    fn valve_shape(x: f64, dc: &mut DcBlocker) -> f64 {
        // Matches makeTubeCurve() (tanh(1.15 * x) / 1.12) with subtle triode 2nd-harmonic bias
        const BIAS: f64 = 0.035;
        const BIAS_TANH: f64 = 0.04022829098229763; // tanh(1.15 * 0.035)
        let shaped = ((1.15 * (x + BIAS)).tanh() - BIAS_TANH) / 1.12;
        dc.process(shaped)
    }

    pub fn process(
        &mut self,
        in_l: &[f32],
        in_r: &[f32],
        out_l: &mut [f32],
        out_r: &mut [f32],
        frames: usize,
    ) {
        if !self.enabled && self.cur_wet < 1e-5 {
            for i in 0..frames {
                out_l[i] = sanitize(in_l[i]);
                out_r[i] = sanitize(in_r[i]);
            }
            return;
        }

        let sc = self.smooth_coeff;
        let target_wet = if self.enabled { 1.0 } else { 0.0 };
        let run_harm = self.target_harmonics > 0.5 || self.cur_harmonics > 1e-5;

        let mut sum_lr = 0.0_f64;
        let mut sum_ll = 0.0_f64;
        let mut sum_rr = 0.0_f64;

        for i in 0..frames {
            self.cur_wet += sc * (target_wet - self.cur_wet);
            self.cur_width += sc * (self.target_width - self.cur_width);
            self.cur_harmonics += sc * (self.target_harmonics - self.cur_harmonics);
            self.cur_drive += sc * (self.target_drive - self.cur_drive);

            let xl = sanitize(in_l[i]) as f64;
            let xr = sanitize(in_r[i]) as f64;

            // M/S encode
            let mid = 0.5 * (xl + xr);
            let side = 0.5 * (xl - xr);

            // Mid bass punch
            let m_out = self.mid_bass.process(mid);

            // Side mono-bass anchor -> Range HPF -> Stage allpass -> Bigness width
            let s1 = self.side_hp.process(side);
            let s2 = self.side_range.process(s1);
            let s3 = self.side_stage.process(s2);
            let s_out = s3 * self.cur_width;

            // M/S decode
            let mut wl = m_out + s_out;
            let mut wr = m_out - s_out;

            // Optional 4x oversampled valve tube harmonics
            if run_harm {
                let drv = self.cur_drive;
                let os_l = self.up_l.process((wl * drv) as f32);
                let os_r = self.up_r.process((wr * drv) as f32);
                let mut h_l = [0.0_f32; 4];
                let mut h_r = [0.0_f32; 4];
                for k in 0..4 {
                    h_l[k] = Self::valve_shape(os_l[k] as f64, &mut self.dc_l) as f32;
                    h_r[k] = Self::valve_shape(os_r[k] as f64, &mut self.dc_r) as f32;
                }
                let sat_l = self.dn_l.process(h_l) as f64;
                let sat_r = self.dn_r.process(h_r) as f64;
                wl += self.cur_harmonics * (sat_l - wl);
                wr += self.cur_harmonics * (sat_r - wr);
            }

            let yl = xl + self.cur_wet * (wl - xl);
            let yr = xr + self.cur_wet * (wr - xr);

            sum_lr += yl * yr;
            sum_ll += yl * yl;
            sum_rr += yr * yr;

            out_l[i] = yl as f32;
            out_r[i] = yr as f32;
        }

        let denom = (sum_ll * sum_rr).sqrt();
        if denom > 1e-12 {
            self.last_correlation = (sum_lr / denom).clamp(-1.0, 1.0) as f32;
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn widens_high_side_and_keeps_sub_bass_mono() {
        let sr = 48000.0;
        let mut im = Imager2420::new(sr as f32);
        // Range=9 (180 Hz OPEN), Stage=5, Bigness=9 (2.4x width), Bass=OFF, Harmonics=OFF
        im.set_params(true, 9.0, 5.0, 9.0, false, false, 1.0, true);

        let measure_side_ratio = |im: &mut Imager2420, freq: f64| -> f64 {
            im.reset();
            let mut e_in = 0.0_f64;
            let mut e_out = 0.0_f64;
            let mut in_l = [0.0_f32; 128];
            let mut in_r = [0.0_f32; 128];
            let mut out_l = [0.0_f32; 128];
            let mut out_r = [0.0_f32; 128];
            for b in 0..32 {
                for i in 0..128 {
                    let s = 0.25 * (TAU * freq * ((b * 128 + i) as f64) / sr).sin();
                    in_l[i] = s as f32;
                    in_r[i] = (-s) as f32; // pure Side signal
                    if b >= 12 {
                        e_in += s * s;
                    }
                }
                im.process(&in_l, &in_r, &mut out_l, &mut out_r, 128);
                if b >= 12 {
                    for i in 0..128 {
                        let s_out = 0.5 * ((out_l[i] as f64) - (out_r[i] as f64));
                        e_out += s_out * s_out;
                    }
                }
            }
            (e_out / e_in).sqrt()
        };

        let ratio_4k = measure_side_ratio(&mut im, 4000.0);
        let ratio_50 = measure_side_ratio(&mut im, 50.0);
        assert!((ratio_4k - 2.4).abs() < 0.15, "4 kHz width expected ~2.4x, got {:.3}x", ratio_4k);
        assert!(ratio_50 < 0.25, "50 Hz side should be mono-anchored, got {:.3}x", ratio_50);
    }

    #[test]
    fn bass_punch_and_4x_harmonics_nan_safe() {
        let sr = 48000.0;
        let mut im = Imager2420::new(sr as f32);
        im.set_params(true, 5.0, 5.0, 3.0, true, true, 7.0, true);

        let mut in_l = [0.4_f32; 128];
        let mut in_r = [0.4_f32; 128];
        in_l[0] = f32::NAN;
        in_r[1] = f32::INFINITY;
        let mut out_l = [0.0_f32; 128];
        let mut out_r = [0.0_f32; 128];
        for _ in 0..16 {
            im.process(&in_l, &in_r, &mut out_l, &mut out_r, 128);
            in_l[0] = 0.4;
            in_r[1] = 0.4;
            assert!(out_l.iter().all(|v| v.is_finite()));
            assert!(out_r.iter().all(|v| v.is_finite()));
        }
        assert!(im.correlation() > 0.9, "Mono signal should keep high correlation: {}", im.correlation());
    }
}

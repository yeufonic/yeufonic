//! DS-201 Studio Noise Suppressor & Gate / Downward Expander.
//!
//! Combines two zero-latency, music-safe stages at the front of the mastering strip:
//!   1. Broadband De-Noiser: 8-band complementary TPT crossover filterbank (exact unity
//!      reconstruction when band gains = 1.0, 0 samples latency, zero FFT pre-ringing)
//!      with stereo-linked adaptive minimum-statistics noise floor tracking and smooth
//!      Wiener downward suppression across three spectral focus voicings (Hiss, Broadband,
//!      Hum + Hiss).
//!   2. Noise Gate / Downward Expander: Stereo-linked RMS/peak detector with 12 dB/oct
//!      Butterworth Sidechain Key HPF & LPF, Key-Listen audition, dual-threshold
//!      hysteresis (anti-chatter), sample-accurate Hold timer, decoupled Attack/Release
//!      dB ballistics, and variable Range floor (-80..0 dB).
//!
//! Zero heap allocations occur inside `process()`.

use std::f64::consts::PI;

const NUM_BANDS: usize = 8;
const NUM_SPLITS: usize = NUM_BANDS - 1;

/// Crossover split frequencies (Hz) dividing the spectrum into 8 perceptual bands:
///   B0: < 95 Hz        (Sub / 50-60 Hz mains hum)
///   B1: 95 - 250 Hz    (Low warmth / hum harmonics)
///   B2: 250 - 650 Hz   (Low-mid body)
///   B3: 650 - 1700 Hz  (Mid vocal/instrument core)
///   B4: 1.7 - 4.0 kHz  (Upper-mid presence)
///   B5: 4.0 - 8.2 kHz  (Sibilance / brilliance)
///   B6: 8.2 - 13.2 kHz (Lower air / tape hiss)
///   B7: > 13.2 kHz     (Upper air / hiss)
const SPLIT_HZ: [f64; NUM_SPLITS] = [95.0, 250.0, 650.0, 1700.0, 4000.0, 8200.0, 13200.0];

/// Maximum share of a full-band noise floor (`floor_db`) expected in each band across
/// hum-heavy, pink-room, and white-hiss noise profiles.
const BAND_FLOOR_SHARE: [f64; NUM_BANDS] = [0.36, 0.26, 0.22, 0.22, 0.26, 0.34, 0.42, 0.56];

/// Per-band suppression weights for the 3 Focus modes:
///   0 = HISS (high-frequency tape/mic/synth hiss, protects low & mid body)
///   1 = BROAD (balanced broadband room air & demux stem noise)
///   2 = HUM + HISS (targets mains hum/rumble + upper hiss while protecting vocal core)
const FOCUS_WEIGHTS: [[f64; NUM_BANDS]; 3] = [
    [0.04, 0.08, 0.16, 0.30, 0.62, 0.90, 1.00, 1.00],
    [0.55, 0.65, 0.72, 0.78, 0.85, 0.94, 1.00, 1.00],
    [1.00, 0.82, 0.32, 0.30, 0.58, 0.88, 1.00, 1.00],
];

#[inline(always)]
fn sanitize(x: f32) -> f32 {
    if x.is_finite() {
        x
    } else {
        0.0
    }
}

#[inline(always)]
fn db_to_lin(db: f64) -> f64 {
    10.0_f64.powf(db * 0.05)
}

#[inline(always)]
fn db_to_pow(db: f64) -> f64 {
    10.0_f64.powf(db * 0.10)
}

#[inline(always)]
fn pow_to_db(p: f64) -> f64 {
    if p <= 1e-12 {
        -120.0
    } else {
        10.0 * p.log10()
    }
}

/// Zero-delay feedback (TPT) 1-pole lowpass splitter.
/// Guarantees `lp + (x - lp) == x` at every sample for bit-exact unity sum.
#[derive(Clone, Copy)]
struct TptSplit1 {
    g: f64,
    s: f64,
}

impl TptSplit1 {
    fn new(sr: f64, hz: f64) -> Self {
        let mut f = Self { g: 0.0, s: 0.0 };
        f.set_freq(sr, hz);
        f
    }

    fn set_freq(&mut self, sr: f64, hz: f64) {
        let fc = (hz / sr).clamp(0.0002, 0.46);
        let t = (PI * fc).tan();
        self.g = t / (1.0 + t);
    }

    fn reset(&mut self) {
        self.s = 0.0;
    }

    #[inline(always)]
    fn split(&mut self, x: f64) -> (f64, f64) {
        let v = (x - self.s) * self.g;
        let lp = v + self.s;
        let next_s = lp + v;
        self.s = if next_s.abs() < 1e-24 { 0.0 } else { next_s };
        (lp, x - lp)
    }
}

/// 2nd-order Butterworth TPT State-Variable Filter (12 dB/oct HPF or LPF).
#[derive(Clone, Copy)]
struct Svf2 {
    g: f64,
    k: f64,
    a1: f64,
    a2: f64,
    a3: f64,
    ic1eq: f64,
    ic2eq: f64,
}

impl Svf2 {
    fn new(sr: f64, hz: f64) -> Self {
        let mut s = Self {
            g: 0.0,
            k: std::f64::consts::SQRT_2,
            a1: 0.0,
            a2: 0.0,
            a3: 0.0,
            ic1eq: 0.0,
            ic2eq: 0.0,
        };
        s.set_freq(sr, hz);
        s
    }

    fn set_freq(&mut self, sr: f64, hz: f64) {
        let fc = (hz / sr).clamp(0.0002, 0.47);
        let g = (PI * fc).tan();
        let k = std::f64::consts::SQRT_2; // Butterworth Q = 1 / sqrt(2)
        let a1 = 1.0 / (1.0 + g * (g + k));
        let a2 = g * a1;
        let a3 = g * a2;
        self.g = g;
        self.k = k;
        self.a1 = a1;
        self.a2 = a2;
        self.a3 = a3;
    }

    fn reset(&mut self) {
        self.ic1eq = 0.0;
        self.ic2eq = 0.0;
    }

    #[inline(always)]
    fn tick(&mut self, v0: f64) -> (f64, f64) {
        let v3 = v0 - self.ic2eq;
        let v1 = self.a1 * self.ic1eq + self.a2 * v3;
        let v2 = self.ic2eq + self.a2 * self.ic1eq + self.a3 * v3;
        let next1 = 2.0 * v1 - self.ic1eq;
        let next2 = 2.0 * v2 - self.ic2eq;
        self.ic1eq = if next1.abs() < 1e-24 { 0.0 } else { next1 };
        self.ic2eq = if next2.abs() < 1e-24 { 0.0 } else { next2 };
        let lp = v2;
        let hp = v0 - self.k * v1 - v2;
        (lp, hp)
    }

    #[inline(always)]
    fn process_hp(&mut self, x: f64) -> f64 {
        self.tick(x).1
    }

    #[inline(always)]
    fn process_lp(&mut self, x: f64) -> f64 {
        self.tick(x).0
    }
}

#[derive(Clone, Copy, PartialEq, Eq)]
enum GateState {
    Closed = 0,
    Hold = 1,
    Open = 2,
}

pub struct GateDenoiser {
    sr: f64,
    smooth_coeff: f64,
    anti_click_coeff: f64,

    // Target parameters
    target_enabled: bool,
    target_denoise_on: bool,
    target_denoise_amt: f64,
    target_denoise_floor_db: f64,
    target_focus: usize,

    target_gate_on: bool,
    target_gate_mode: u8, // 0 = Expander, 1 = Gate
    target_thresh_db: f64,
    target_range_db: f64, // -80 .. 0 dB
    target_ratio: f64,    // 1.5 .. 20.0
    target_hyst_db: f64,  // 0 .. 12 dB
    target_attack_sec: f64,
    target_hold_sec: f64,
    target_release_sec: f64,
    target_sc_hpf_hz: f64,
    target_sc_lpf_hz: f64,
    target_sc_listen: bool,

    // Smoothed continuous parameters
    cur_wet_en: f64,
    cur_denoise_amt: f64,
    cur_floor_pow: f64,

    // Subsonic rumble HPF used in Hum+Hiss focus mode
    hum_hp_l: Svf2,
    hum_hp_r: Svf2,

    // 8-band complementary splitter banks (L & R)
    splits_l: [TptSplit1; NUM_SPLITS],
    splits_r: [TptSplit1; NUM_SPLITS],

    // De-noiser band trackers
    dn_fast_att: f64,
    dn_fast_rel: f64,
    dn_rms_c: f64,
    dn_min_drop_c: f64,
    dn_min_creep_c: f64,
    dn_gain_att: f64,
    dn_gain_rel: f64,
    band_env: [f64; NUM_BANDS],
    band_rms: [f64; NUM_BANDS],
    band_min: [f64; NUM_BANDS],
    band_gain: [f64; NUM_BANDS],

    // Sidechain filters (L & R)
    sc_hp_l: Svf2,
    sc_hp_r: Svf2,
    sc_lp_l: Svf2,
    sc_lp_r: Svf2,
    sc_hpf_active: bool,
    sc_lpf_active: bool,

    // Detector & Gate/Expander ballistics
    det_att_c: f64,
    det_rel_c: f64,
    det_pow: f64,
    gate_att_c: f64,
    gate_rel_c: f64,
    hold_samples: u32,
    hold_counter: u32,
    state: GateState,
    exp_open: bool,
    cur_att_db: f64,
    cur_gate_lin: f64,

    // Telemetry meters
    last_gate_gr_db: f32,
    last_denoise_gr_db: f32,
    last_gate_state: f32,
}

impl GateDenoiser {
    pub fn new(sample_rate: f32) -> Self {
        let sr = if sample_rate.is_finite() && sample_rate >= 8000.0 && sample_rate <= 192000.0 {
            sample_rate as f64
        } else {
            48000.0
        };
        let smooth_coeff = 1.0 - (-1.0 / (sr * 0.005)).exp();
        let anti_click_coeff = 1.0 - (-1.0 / (sr * 0.0003)).exp();

        let splits_l = [
            TptSplit1::new(sr, SPLIT_HZ[0]),
            TptSplit1::new(sr, SPLIT_HZ[1]),
            TptSplit1::new(sr, SPLIT_HZ[2]),
            TptSplit1::new(sr, SPLIT_HZ[3]),
            TptSplit1::new(sr, SPLIT_HZ[4]),
            TptSplit1::new(sr, SPLIT_HZ[5]),
            TptSplit1::new(sr, SPLIT_HZ[6]),
        ];
        let splits_r = splits_l;

        let default_floor_pow = db_to_pow(-48.0);
        let mut band_min = [0.0; NUM_BANDS];
        for b in 0..NUM_BANDS {
            band_min[b] = default_floor_pow * BAND_FLOOR_SHARE[b] * 0.35;
        }

        let mut gd = Self {
            sr,
            smooth_coeff,
            anti_click_coeff,
            target_enabled: false,
            target_denoise_on: true,
            target_denoise_amt: 0.40,
            target_denoise_floor_db: -48.0,
            target_focus: 1,

            target_gate_on: true,
            target_gate_mode: 0,
            target_thresh_db: -42.0,
            target_range_db: -24.0,
            target_ratio: 3.0,
            target_hyst_db: 4.0,
            target_attack_sec: 0.002,
            target_hold_sec: 0.045,
            target_release_sec: 0.180,
            target_sc_hpf_hz: 80.0,
            target_sc_lpf_hz: 12000.0,
            target_sc_listen: false,

            cur_wet_en: 0.0,
            cur_denoise_amt: 0.40,
            cur_floor_pow: default_floor_pow,

            hum_hp_l: Svf2::new(sr, 36.0),
            hum_hp_r: Svf2::new(sr, 36.0),
            splits_l,
            splits_r,

            dn_fast_att: 1.0 - (-1.0 / (sr * 0.0025)).exp(),
            dn_fast_rel: 1.0 - (-1.0 / (sr * 0.022)).exp(),
            dn_rms_c: 1.0 - (-1.0 / (sr * 0.060)).exp(),
            dn_min_drop_c: 1.0 - (-1.0 / (sr * 0.025)).exp(),
            dn_min_creep_c: 1.0 - (-1.0 / (sr * 1.800)).exp(),
            dn_gain_att: 1.0 - (-1.0 / (sr * 0.002)).exp(),
            dn_gain_rel: 1.0 - (-1.0 / (sr * 0.065)).exp(),
            band_env: [0.0; NUM_BANDS],
            band_rms: [0.0; NUM_BANDS],
            band_min,
            band_gain: [1.0; NUM_BANDS],

            sc_hp_l: Svf2::new(sr, 80.0),
            sc_hp_r: Svf2::new(sr, 80.0),
            sc_lp_l: Svf2::new(sr, 12000.0),
            sc_lp_r: Svf2::new(sr, 12000.0),
            sc_hpf_active: true,
            sc_lpf_active: true,

            det_att_c: 1.0 - (-1.0 / (sr * 0.0012)).exp(),
            det_rel_c: 1.0 - (-1.0 / (sr * 0.016)).exp(),
            det_pow: 0.0,
            gate_att_c: 0.0,
            gate_rel_c: 0.0,
            hold_samples: 0,
            hold_counter: 0,
            state: GateState::Closed,
            exp_open: false,
            cur_att_db: 0.0,
            cur_gate_lin: 1.0,

            last_gate_gr_db: 0.0,
            last_denoise_gr_db: 0.0,
            last_gate_state: 2.0,
        };
        gd.recalc_ballistics();
        gd
    }

    fn recalc_ballistics(&mut self) {
        let att_s = self.target_attack_sec.clamp(0.0002, 0.100);
        let rel_s = self.target_release_sec.clamp(0.010, 2.000);
        let hold_s = self.target_hold_sec.clamp(0.0, 1.000);
        self.gate_att_c = 1.0 - (-1.0 / (self.sr * att_s)).exp();
        self.gate_rel_c = 1.0 - (-1.0 / (self.sr * rel_s)).exp();
        self.hold_samples = (hold_s * self.sr).round() as u32;
    }

    pub fn reset(&mut self) {
        self.hum_hp_l.reset();
        self.hum_hp_r.reset();
        for i in 0..NUM_SPLITS {
            self.splits_l[i].reset();
            self.splits_r[i].reset();
        }
        let floor_pow = db_to_pow(self.target_denoise_floor_db);
        for b in 0..NUM_BANDS {
            self.band_env[b] = 0.0;
            self.band_rms[b] = 0.0;
            self.band_min[b] = floor_pow * BAND_FLOOR_SHARE[b] * 0.35;
            self.band_gain[b] = 1.0;
        }
        self.sc_hp_l.reset();
        self.sc_hp_r.reset();
        self.sc_lp_l.reset();
        self.sc_lp_r.reset();
        self.det_pow = 0.0;
        self.hold_counter = 0;
        self.state = GateState::Closed;
        self.exp_open = false;
        self.cur_att_db = 0.0;
        self.cur_gate_lin = 1.0;
        self.last_gate_gr_db = 0.0;
        self.last_denoise_gr_db = 0.0;
        self.last_gate_state = 2.0;
    }

    #[allow(clippy::too_many_arguments)]
    pub fn set_params(
        &mut self,
        enabled: bool,
        denoise_on: bool,
        denoise_amount: f32,
        denoise_floor_db: f32,
        denoise_focus: i32,
        gate_on: bool,
        gate_mode: i32,
        threshold_db: f32,
        range_db: f32,
        ratio: f32,
        hysteresis_db: f32,
        attack_sec: f32,
        hold_sec: f32,
        release_sec: f32,
        sc_hpf_hz: f32,
        sc_lpf_hz: f32,
        sc_listen: bool,
        snap: bool,
    ) {
        self.target_enabled = enabled;
        self.target_denoise_on = denoise_on;
        self.target_denoise_amt = if denoise_amount.is_finite() {
            (denoise_amount as f64).clamp(0.0, 1.0)
        } else {
            0.40
        };
        let next_floor_db = if denoise_floor_db.is_finite() {
            (denoise_floor_db as f64).clamp(-75.0, -20.0)
        } else {
            -48.0
        };
        if (next_floor_db - self.target_denoise_floor_db).abs() > 0.05 {
            self.target_denoise_floor_db = next_floor_db;
            let fp = db_to_pow(next_floor_db);
            for b in 0..NUM_BANDS {
                let cap = fp * BAND_FLOOR_SHARE[b];
                if self.band_min[b] > cap {
                    self.band_min[b] = cap * 0.5;
                }
            }
        }
        self.target_focus = match denoise_focus {
            0 => 0,
            2 => 2,
            _ => 1,
        };

        self.target_gate_on = gate_on;
        self.target_gate_mode = if gate_mode == 1 { 1 } else { 0 };
        self.target_thresh_db = if threshold_db.is_finite() {
            (threshold_db as f64).clamp(-80.0, 0.0)
        } else {
            -42.0
        };
        self.target_range_db = if range_db.is_finite() {
            (range_db as f64).clamp(-80.0, 0.0)
        } else {
            -24.0
        };
        self.target_ratio = if ratio.is_finite() {
            (ratio as f64).clamp(1.5, 20.0)
        } else {
            3.0
        };
        self.target_hyst_db = if hysteresis_db.is_finite() {
            (hysteresis_db as f64).clamp(0.0, 12.0)
        } else {
            4.0
        };

        let att = if attack_sec.is_finite() {
            (attack_sec as f64).clamp(0.0002, 0.100)
        } else {
            0.002
        };
        let hold = if hold_sec.is_finite() {
            (hold_sec as f64).clamp(0.0, 1.000)
        } else {
            0.045
        };
        let rel = if release_sec.is_finite() {
            (release_sec as f64).clamp(0.010, 2.000)
        } else {
            0.180
        };
        if (att - self.target_attack_sec).abs() > 1e-6
            || (hold - self.target_hold_sec).abs() > 1e-6
            || (rel - self.target_release_sec).abs() > 1e-6
        {
            self.target_attack_sec = att;
            self.target_hold_sec = hold;
            self.target_release_sec = rel;
            self.recalc_ballistics();
        }

        let hpf = if sc_hpf_hz.is_finite() {
            (sc_hpf_hz as f64).clamp(20.0, 2000.0)
        } else {
            80.0
        };
        let lpf = if sc_lpf_hz.is_finite() {
            (sc_lpf_hz as f64).clamp(500.0, 20000.0)
        } else {
            12000.0
        };
        if (hpf - self.target_sc_hpf_hz).abs() > 0.25 {
            self.target_sc_hpf_hz = hpf;
            self.sc_hp_l.set_freq(self.sr, hpf);
            self.sc_hp_r.set_freq(self.sr, hpf);
        }
        if (lpf - self.target_sc_lpf_hz).abs() > 0.5 {
            self.target_sc_lpf_hz = lpf;
            self.sc_lp_l.set_freq(self.sr, lpf);
            self.sc_lp_r.set_freq(self.sr, lpf);
        }
        self.sc_hpf_active = self.target_sc_hpf_hz > 22.0;
        self.sc_lpf_active = self.target_sc_lpf_hz < 19800.0;
        self.target_sc_listen = sc_listen;

        if snap {
            self.cur_wet_en = if enabled { 1.0 } else { 0.0 };
            self.cur_denoise_amt = if denoise_on {
                self.target_denoise_amt
            } else {
                0.0
            };
            self.cur_floor_pow = db_to_pow(self.target_denoise_floor_db);
        }
    }

    pub fn gate_gr_db(&self) -> f32 {
        self.last_gate_gr_db
    }

    pub fn denoise_gr_db(&self) -> f32 {
        self.last_denoise_gr_db
    }

    pub fn gate_state(&self) -> f32 {
        self.last_gate_state
    }

    pub fn process(
        &mut self,
        in_l: &[f32],
        in_r: &[f32],
        out_l: &mut [f32],
        out_r: &mut [f32],
        frames: usize,
    ) {
        let n = frames
            .min(in_l.len())
            .min(in_r.len())
            .min(out_l.len())
            .min(out_r.len());

        if !self.target_enabled && self.cur_wet_en < 1e-5 {
            out_l[..n].copy_from_slice(&in_l[..n]);
            out_r[..n].copy_from_slice(&in_r[..n]);
            self.last_gate_gr_db = 0.0;
            self.last_denoise_gr_db = 0.0;
            self.last_gate_state = 2.0;
            return;
        }

        let target_en = if self.target_enabled { 1.0 } else { 0.0 };
        let target_dn = if self.target_denoise_on {
            self.target_denoise_amt
        } else {
            0.0
        };
        let target_fp = db_to_pow(self.target_denoise_floor_db);
        let weights = &FOCUS_WEIGHTS[self.target_focus];
        let hum_focus = self.target_focus == 2;
        let max_att_db = if self.target_gate_on {
            (-self.target_range_db).clamp(0.0, 80.0)
        } else {
            0.0
        };
        let open_th = self.target_thresh_db;
        let close_th = self.target_thresh_db - self.target_hyst_db;
        let exp_hyst_th = self.target_thresh_db - self.target_hyst_db * 0.25;
        let exp_slope = (self.target_ratio - 1.0).max(0.25);
        let is_gate_mode = self.target_gate_mode == 1;

        let mut peak_gate_gr: f64 = 0.0;
        let mut peak_dn_gr: f64 = 0.0;

        for i in 0..n {
            self.cur_wet_en += self.smooth_coeff * (target_en - self.cur_wet_en);
            self.cur_denoise_amt += self.smooth_coeff * (target_dn - self.cur_denoise_amt);
            self.cur_floor_pow += self.smooth_coeff * (target_fp - self.cur_floor_pow);

            let dry_l = sanitize(in_l[i]) as f64;
            let dry_r = sanitize(in_r[i]) as f64;

            // --- Stage A: 8-Band Zero-Latency Adaptive Broadband De-Noiser ---
            let mut proc_l = dry_l;
            let mut proc_r = dry_r;

            if self.cur_denoise_amt > 1e-4 {
                if hum_focus {
                    let hp_l = self.hum_hp_l.process_hp(proc_l);
                    let hp_r = self.hum_hp_r.process_hp(proc_r);
                    proc_l += self.cur_denoise_amt * (hp_l - proc_l);
                    proc_r += self.cur_denoise_amt * (hp_r - proc_r);
                }

                // Complementary split into 8 bands (unity sum when band gains = 1.0)
                let mut bands_l = [0.0_f64; NUM_BANDS];
                let mut bands_r = [0.0_f64; NUM_BANDS];
                let mut rem_l = proc_l;
                let mut rem_r = proc_r;
                for s in 0..NUM_SPLITS {
                    let (lp_l, hp_l) = self.splits_l[s].split(rem_l);
                    let (lp_r, hp_r) = self.splits_r[s].split(rem_r);
                    bands_l[s] = lp_l;
                    bands_r[s] = lp_r;
                    rem_l = hp_l;
                    rem_r = hp_r;
                }
                bands_l[NUM_SPLITS] = rem_l;
                bands_r[NUM_SPLITS] = rem_r;

                // Track per-band energy, minimum-statistics floor, and raw Wiener gains
                let mut raw_g = [1.0_f64; NUM_BANDS];
                for b in 0..NUM_BANDS {
                    let e = 0.5 * (bands_l[b] * bands_l[b] + bands_r[b] * bands_r[b]);
                    let c_env = if e > self.band_env[b] {
                        self.dn_fast_att
                    } else {
                        self.dn_fast_rel
                    };
                    self.band_env[b] += c_env * (e - self.band_env[b]);
                    self.band_rms[b] += self.dn_rms_c * (e - self.band_rms[b]);

                    let ceil_b = self.cur_floor_pow * BAND_FLOOR_SHARE[b];
                    if self.band_rms[b] < self.band_min[b] {
                        self.band_min[b] += self.dn_min_drop_c * (self.band_rms[b] - self.band_min[b]);
                    } else {
                        let target_min = self.band_rms[b].min(ceil_b);
                        self.band_min[b] += self.dn_min_creep_c * (target_min - self.band_min[b]);
                    }
                    if self.band_min[b] > ceil_b {
                        self.band_min[b] = ceil_b;
                    }

                    let noise_ref = (self.band_min[b] * 2.20)
                        .max(ceil_b * 0.48)
                        .min(ceil_b);
                    let w = self.cur_denoise_amt * weights[b];
                    if w > 1e-4 {
                        let snr = self.band_env[b] / (noise_ref + 1e-16);
                        let alpha = 0.70 + 3.10 * w;
                        let base = snr / (snr + alpha);
                        // Ephraim-Malah soft-exponent Wiener curve: transparent at high SNR, deep at low SNR
                        let wiener = base * base.sqrt();
                        let min_g = db_to_lin(-24.0 * w);
                        raw_g[b] = wiener.clamp(min_g, 1.0);
                    }
                }

                // Cross-band coupling + fast-open / smooth-close ballistics
                let mut sum_l = 0.0;
                let mut sum_r = 0.0;
                let mut weighted_g = 0.0;
                let mut weight_norm = 0.0;
                for b in 0..NUM_BANDS {
                    let prev = if b > 0 { raw_g[b - 1] } else { raw_g[b] };
                    let next = if b + 1 < NUM_BANDS { raw_g[b + 1] } else { raw_g[b] };
                    let coupled = 0.18 * prev + 0.64 * raw_g[b] + 0.18 * next;
                    let c_g = if coupled > self.band_gain[b] {
                        self.dn_gain_att
                    } else {
                        self.dn_gain_rel
                    };
                    self.band_gain[b] += c_g * (coupled - self.band_gain[b]);
                    let g = self.band_gain[b];
                    sum_l += bands_l[b] * g;
                    sum_r += bands_r[b] * g;
                    weighted_g += weights[b] * g;
                    weight_norm += weights[b];
                }
                proc_l = sum_l;
                proc_r = sum_r;

                if weight_norm > 0.0 {
                    let avg_g = (weighted_g / weight_norm).clamp(0.05, 1.0);
                    let dn_db = (-20.0 * avg_g.log10()).max(0.0);
                    if dn_db > peak_dn_gr {
                        peak_dn_gr = dn_db;
                    }
                }
            }

            // --- Stage B: Sidechain Key Filter & Gate / Downward Expander ---
            let mut sc_l = proc_l;
            let mut sc_r = proc_r;
            if self.sc_hpf_active {
                sc_l = self.sc_hp_l.process_hp(sc_l);
                sc_r = self.sc_hp_r.process_hp(sc_r);
            }
            if self.sc_lpf_active {
                sc_l = self.sc_lp_l.process_lp(sc_l);
                sc_r = self.sc_lp_r.process_lp(sc_r);
            }

            let sc_e = 0.5 * (sc_l * sc_l + sc_r * sc_r);
            let det_c = if sc_e > self.det_pow {
                self.det_att_c
            } else {
                self.det_rel_c
            };
            self.det_pow += det_c * (sc_e - self.det_pow);
            let det_db = pow_to_db(self.det_pow);

            let want_att_db = if !self.target_gate_on || max_att_db <= 0.01 {
                self.state = GateState::Open;
                0.0
            } else if is_gate_mode {
                match self.state {
                    GateState::Open | GateState::Hold => {
                        if det_db >= close_th {
                            self.state = GateState::Open;
                            self.hold_counter = self.hold_samples;
                            0.0
                        } else if self.hold_counter > 0 {
                            self.hold_counter -= 1;
                            self.state = GateState::Hold;
                            0.0
                        } else {
                            self.state = GateState::Closed;
                            max_att_db
                        }
                    }
                    GateState::Closed => {
                        if det_db >= open_th {
                            self.state = GateState::Open;
                            self.hold_counter = self.hold_samples;
                            0.0
                        } else {
                            max_att_db
                        }
                    }
                }
            } else {
                let th = if self.exp_open { exp_hyst_th } else { open_th };
                if det_db >= th {
                    self.exp_open = true;
                    self.hold_counter = self.hold_samples;
                    self.state = GateState::Open;
                    0.0
                } else if self.hold_counter > 0 {
                    self.hold_counter -= 1;
                    self.state = GateState::Hold;
                    0.0
                } else {
                    self.exp_open = false;
                    let under = th - det_db;
                    // 4 dB soft knee around threshold for natural musical fade-ins/fade-outs
                    let eff_under = if under < 4.0 {
                        (under * under) / 8.0
                    } else {
                        under - 2.0
                    };
                    let att = (eff_under * exp_slope).min(max_att_db);
                    self.state = if att < 0.5 {
                        GateState::Open
                    } else {
                        GateState::Closed
                    };
                    att
                }
            };

            let g_c = if want_att_db < self.cur_att_db {
                self.gate_att_c
            } else {
                self.gate_rel_c
            };
            self.cur_att_db += g_c * (want_att_db - self.cur_att_db);
            if self.cur_att_db < 1e-4 {
                self.cur_att_db = 0.0;
            }
            if self.cur_att_db > peak_gate_gr {
                peak_gate_gr = self.cur_att_db;
            }

            let target_lin = db_to_lin(-self.cur_att_db);
            self.cur_gate_lin += self.anti_click_coeff * (target_lin - self.cur_gate_lin);

            let (wet_l, wet_r) = if self.target_sc_listen {
                (sc_l, sc_r)
            } else {
                (proc_l * self.cur_gate_lin, proc_r * self.cur_gate_lin)
            };

            let en = self.cur_wet_en;
            out_l[i] = (dry_l + en * (wet_l - dry_l)) as f32;
            out_r[i] = (dry_r + en * (wet_r - dry_r)) as f32;
        }

        self.last_gate_gr_db = (peak_gate_gr * self.cur_wet_en) as f32;
        self.last_denoise_gr_db = (peak_dn_gr * self.cur_wet_en) as f32;
        self.last_gate_state = (self.state as u8) as f32;
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    fn rms(buf: &[f32]) -> f64 {
        if buf.is_empty() {
            return 0.0;
        }
        let sum: f64 = buf.iter().map(|&x| (x as f64) * (x as f64)).sum();
        (sum / buf.len() as f64).sqrt()
    }

    #[test]
    fn bypass_is_bit_exact_zero_latency() {
        let mut gd = GateDenoiser::new(48000.0);
        let mut in_l = [0.0_f32; 256];
        let mut in_r = [0.0_f32; 256];
        for i in 0..256 {
            in_l[i] = ((i as f32) * 0.13).sin() * 0.7;
            in_r[i] = ((i as f32) * 0.09).cos() * 0.5;
        }
        let mut out_l = [0.0_f32; 256];
        let mut out_r = [0.0_f32; 256];
        gd.process(&in_l, &in_r, &mut out_l, &mut out_r, 256);
        assert_eq!(in_l, out_l);
        assert_eq!(in_r, out_r);
        assert_eq!(gd.gate_gr_db(), 0.0);
        assert_eq!(gd.denoise_gr_db(), 0.0);
    }

    #[test]
    fn complementary_filterbank_preserves_loud_music_transparently() {
        let sr = 48000.0;
        let mut gd = GateDenoiser::new(sr);
        gd.set_params(
            true,
            true,
            0.55,
            -55.0,
            0, // Hiss focus
            false,
            0,
            -45.0,
            -24.0,
            3.0,
            4.0,
            0.002,
            0.04,
            0.15,
            80.0,
            12000.0,
            false,
            true,
        );
        // -10 dBFS musical chord (220 Hz + 880 Hz + 3200 Hz) well above -55 dB noise floor
        let n = 4800;
        let mut in_l = vec![0.0_f32; n];
        let mut in_r = vec![0.0_f32; n];
        for i in 0..n {
            let t = i as f64 / sr as f64;
            let s = 0.22 * (2.0 * PI * 220.0 * t).sin()
                + 0.15 * (2.0 * PI * 880.0 * t).sin()
                + 0.10 * (2.0 * PI * 3200.0 * t).sin();
            in_l[i] = s as f32;
            in_r[i] = s as f32;
        }
        let mut out_l = vec![0.0_f32; n];
        let mut out_r = vec![0.0_f32; n];
        for chunk in 0..(n / 256) {
            let s = chunk * 256;
            gd.process(
                &in_l[s..s + 256],
                &in_r[s..s + 256],
                &mut out_l[s..s + 256],
                &mut out_r[s..s + 256],
                256,
            );
        }
        let in_rms = rms(&in_l[2048..]);
        let out_rms = rms(&out_l[2048..]);
        let diff_db = 20.0 * (out_rms / in_rms).log10();
        assert!(
            diff_db.abs() < 0.35,
            "Loud musical signal should pass cleanly (<0.35 dB loss), got {diff_db:.3} dB"
        );
    }

    #[test]
    fn denoiser_attenuates_background_hiss_strongly() {
        let sr = 48000.0;
        let mut gd = GateDenoiser::new(sr);
        gd.set_params(
            true,
            true,
            0.85,
            -42.0,
            1, // Broadband
            false,
            0,
            -50.0,
            -24.0,
            3.0,
            4.0,
            0.002,
            0.04,
            0.15,
            80.0,
            12000.0,
            false,
            true,
        );
        // Deterministic pseudo-random hiss around -50 dBFS
        let n = 9600;
        let mut seed: u32 = 0x1234_5678;
        let mut in_l = vec![0.0_f32; n];
        let mut in_r = vec![0.0_f32; n];
        for i in 0..n {
            seed = seed.wrapping_mul(1664525).wrapping_add(1013904223);
            let rnd = ((seed >> 8) as f32 / 8_388_608.0) - 1.0;
            in_l[i] = rnd * 0.005;
            in_r[i] = -rnd * 0.005;
        }
        let mut out_l = vec![0.0_f32; n];
        let mut out_r = vec![0.0_f32; n];
        for chunk in 0..(n / 256) {
            let s = chunk * 256;
            gd.process(
                &in_l[s..s + 256],
                &in_r[s..s + 256],
                &mut out_l[s..s + 256],
                &mut out_r[s..s + 256],
                256,
            );
        }
        let in_rms = rms(&in_l[4800..]);
        let out_rms = rms(&out_l[4800..]);
        let red_db = -20.0 * (out_rms / in_rms).log10();
        assert!(
            red_db > 10.0,
            "Expected >10 dB broadband hiss suppression, got {red_db:.2} dB"
        );
        assert!(gd.denoise_gr_db() > 8.0);
    }

    #[test]
    fn gate_opens_above_threshold_holds_and_closes_to_range_floor() {
        let sr = 48000.0;
        let mut gd = GateDenoiser::new(sr);
        gd.set_params(
            true,
            false, // denoiser off to test pure gate
            0.0,
            -48.0,
            1,
            true,
            1,     // Gate mode
            -24.0, // Threshold -24 dB
            -30.0, // Range -30 dB
            4.0,
            4.0,   // Hysteresis 4 dB (closes below -28 dB)
            0.001, // 1 ms attack
            0.050, // 50 ms hold (2400 samples)
            0.020, // 20 ms release
            80.0,
            12000.0,
            false,
            true,
        );

        let mut in_l = [0.0_f32; 256];
        let mut in_r = [0.0_f32; 256];
        let mut out_l = [0.0_f32; 256];
        let mut out_r = [0.0_f32; 256];

        // 1. Quiet bleed at -40 dBFS -> gate closes to ~ -30 dB range floor
        for block in 0..40 {
            for i in 0..256 {
                let t = (block * 256 + i) as f64 / sr as f64;
                let s = (0.014 * (2.0 * PI * 440.0 * t).sin()) as f32;
                in_l[i] = s;
                in_r[i] = s;
            }
            gd.process(&in_l, &in_r, &mut out_l, &mut out_r, 256);
        }
        assert_eq!(gd.gate_state(), 0.0);
        let closed_att_db = -20.0 * (rms(&out_l) / rms(&in_l)).log10();
        assert!(
            (closed_att_db - 30.0).abs() < 1.5,
            "Closed gate should attenuate by ~30 dB range, got {closed_att_db:.2} dB"
        );

        // 2. Vocal phrase at -12 dBFS -> gate opens cleanly to ~ 0 dB
        for block in 0..10 {
            for i in 0..256 {
                let t = (block * 256 + i) as f64 / sr as f64;
                let s = (0.35 * (2.0 * PI * 440.0 * t).sin()) as f32;
                in_l[i] = s;
                in_r[i] = s;
            }
            gd.process(&in_l, &in_r, &mut out_l, &mut out_r, 256);
        }
        assert_eq!(gd.gate_state(), 2.0);
        let open_att_db = -20.0 * (rms(&out_l) / rms(&in_l)).log10();
        assert!(
            open_att_db.abs() < 0.15,
            "Open gate should pass vocal unattenuated, got {open_att_db:.3} dB"
        );

        // 3. Drop to -26 dBFS (between open -24 dB and close -28 dB): hysteresis keeps it OPEN!
        for block in 0..15 {
            for i in 0..256 {
                let t = (block * 256 + i) as f64 / sr as f64;
                let s = (0.070 * (2.0 * PI * 440.0 * t).sin()) as f32; // ~ -26 dBFS RMS
                in_l[i] = s;
                in_r[i] = s;
            }
            gd.process(&in_l, &in_r, &mut out_l, &mut out_r, 256);
        }
        assert_eq!(
            gd.gate_state(),
            2.0,
            "Hysteresis should hold gate OPEN between -24 dB and -28 dB"
        );

        // 4. Drop to -45 dBFS: immediately enters HOLD (state == 1.0) for 50 ms before closing
        for i in 0..256 {
            let t = i as f64 / sr as f64;
            let s = (0.006 * (2.0 * PI * 440.0 * t).sin()) as f32;
            in_l[i] = s;
            in_r[i] = s;
        }
        for _ in 0..5 {
            gd.process(&in_l, &in_r, &mut out_l, &mut out_r, 256);
        }
        assert_eq!(gd.gate_state(), 1.0, "Gate should be in HOLD state");
    }

    #[test]
    fn sidechain_hpf_prevents_low_kick_bleed_from_opening_vocal_gate() {
        let sr = 48000.0;
        let mut gd = GateDenoiser::new(sr);
        gd.set_params(
            true,
            false,
            0.0,
            -48.0,
            1,
            true,
            1,     // Gate mode
            -22.0, // Threshold -22 dB
            -40.0,
            4.0,
            3.0,
            0.002,
            0.020,
            0.030,
            450.0, // SC HPF at 450 Hz rejects 60 Hz kick/bass bleed
            12000.0,
            false,
            true,
        );

        let mut in_l = [0.0_f32; 256];
        let mut in_r = [0.0_f32; 256];
        let mut out_l = [0.0_f32; 256];
        let mut out_r = [0.0_f32; 256];

        // 60 Hz bass bleed at -14 dBFS (8 dB louder than threshold!) should NOT open the gate
        for block in 0..25 {
            for i in 0..256 {
                let t = (block * 256 + i) as f64 / sr as f64;
                let s = (0.28 * (2.0 * PI * 60.0 * t).sin()) as f32;
                in_l[i] = s;
                in_r[i] = s;
            }
            gd.process(&in_l, &in_r, &mut out_l, &mut out_r, 256);
        }
        assert_eq!(
            gd.gate_state(),
            0.0,
            "450 Hz SC HPF must reject 60 Hz bleed and keep gate CLOSED"
        );
    }
}

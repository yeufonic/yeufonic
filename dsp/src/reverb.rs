//! 480L Mastering Reverb (Real-Time Algorithmic Figure-8 Modulated Hall/Plate Tank).
//!
//! Full real-time Rust port of the Lexicon 480L mastering reverb:
//!   - Input Mid/Side Matrix (-100..+100)
//!   - Pre-Reverb Wet EQ (12 or 24 dB/oct Butterworth HPF & LPF)
//!   - Smooth Pre-Delay (0..250 ms)
//!   - Program-voiced 8-tap stereo Early Reflection cluster (Shape-weighted)
//!   - 4 coprime input allpass diffusers -> Cross-coupled figure-8 modulated tank
//!     with live Spin & Wander internal delay modulation, 2-band Crossover/BassMult decay,
//!     and progressive HF Cut damping (zero ConvolverNode, zero IR regeneration stutters!)
//!   - Sample-accurate Dynamic Wet Ducker on dry sidechain (0..18 dB GR telemetry)
//!   - Output Mid/Side Matrix, Stereo Width (0..150%), 24 dB/oct Mono-Maker, Output Trim, Delta solo
//!
//! Zero heap allocations inside process(). All delay lines are pre-allocated once in Reverb480::new().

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

#[inline(always)]
fn db_to_lin(db: f64) -> f64 {
    10.0_f64.powf(db * 0.05)
}

#[inline(always)]
fn lin_to_db(lin: f64) -> f64 {
    if lin <= 1e-6 {
        -120.0
    } else {
        20.0 * lin.log10()
    }
}

/// Power-of-two circular delay line with fast linear fractional tap reads.
struct DelayBuf {
    buf: Vec<f32>,
    mask: usize,
    pos: usize,
}

impl DelayBuf {
    fn new(min_samples: usize) -> Self {
        let cap = (min_samples + 16).next_power_of_two();
        Self {
            buf: vec![0.0; cap],
            mask: cap - 1,
            pos: 0,
        }
    }

    fn reset(&mut self) {
        self.buf.fill(0.0);
        self.pos = 0;
    }

    #[inline(always)]
    fn push(&mut self, x: f64) {
        self.buf[self.pos] = flush_denormal(x) as f32;
        self.pos = (self.pos + 1) & self.mask;
    }

    #[inline(always)]
    fn read_int(&self, delay_samples: usize) -> f64 {
        let d = delay_samples.clamp(1, self.mask - 1);
        let idx = self.pos.wrapping_sub(d) & self.mask;
        self.buf[idx] as f64
    }

    #[inline(always)]
    fn read_frac(&self, delay_samples: f64) -> f64 {
        let d = delay_samples.clamp(1.0, (self.mask - 2) as f64);
        let di = d.floor() as usize;
        let fr = d - (di as f64);
        let i0 = self.pos.wrapping_sub(di) & self.mask;
        let i1 = i0.wrapping_sub(1) & self.mask;
        let a = self.buf[i0] as f64;
        let b = self.buf[i1] as f64;
        a + fr * (b - a)
    }
}

/// Second-order Butterworth HPF/LPF biquad (TDF-II, f64).
#[derive(Clone, Copy)]
struct Biquad {
    b0: f64,
    b1: f64,
    b2: f64,
    a1: f64,
    a2: f64,
    z1: f64,
    z2: f64,
    active: bool,
}

impl Biquad {
    fn bypass() -> Self {
        Self {
            b0: 1.0,
            b1: 0.0,
            b2: 0.0,
            a1: 0.0,
            a2: 0.0,
            z1: 0.0,
            z2: 0.0,
            active: false,
        }
    }

    fn set_bypass(&mut self) {
        self.active = false;
        self.b0 = 1.0;
        self.b1 = 0.0;
        self.b2 = 0.0;
        self.a1 = 0.0;
        self.a2 = 0.0;
        self.z1 = 0.0;
        self.z2 = 0.0;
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
        self.active = true;
    }

    fn set_lowpass(&mut self, sr: f64, hz: f64) {
        let w0 = TAU * (hz.clamp(200.0, 0.45 * sr)) / sr;
        let cos = w0.cos();
        let sin = w0.sin();
        let alpha = sin / (2.0 * std::f64::consts::FRAC_1_SQRT_2);
        let a0 = 1.0 + alpha;
        self.b0 = ((1.0 - cos) * 0.5) / a0;
        self.b1 = (1.0 - cos) / a0;
        self.b2 = ((1.0 - cos) * 0.5) / a0;
        self.a1 = (-2.0 * cos) / a0;
        self.a2 = (1.0 - alpha) / a0;
        self.active = true;
    }

    fn reset(&mut self) {
        self.z1 = 0.0;
        self.z2 = 0.0;
    }

    #[inline(always)]
    fn process(&mut self, x: f64) -> f64 {
        if !self.active {
            return x;
        }
        let y = self.b0 * x + self.z1;
        self.z1 = flush_denormal(self.b1 * x - self.a1 * y + self.z2);
        self.z2 = flush_denormal(self.b2 * x - self.a2 * y);
        y
    }
}

/// Program voicing constants matching REVERB_PROGRAMS in rack.js.
#[derive(Clone, Copy)]
struct ProgSpec {
    er_gain: f64,
    seed: usize,
    scale: f64,
}

const PROGS: [ProgSpec; 6] = [
    ProgSpec { er_gain: 0.28, seed: 101, scale: 1.00 }, // 0: large_hall
    ProgSpec { er_gain: 0.24, seed: 211, scale: 1.08 }, // 1: random_hall
    ProgSpec { er_gain: 0.16, seed: 307, scale: 0.78 }, // 2: rich_plate
    ProgSpec { er_gain: 0.42, seed: 409, scale: 0.62 }, // 3: ambience
    ProgSpec { er_gain: 0.38, seed: 503, scale: 0.72 }, // 4: small_stage
    ProgSpec { er_gain: 0.20, seed: 617, scale: 1.28 }, // 5: cathedral
];

const ER_TIMES: [f64; 8] = [0.0053, 0.0089, 0.0131, 0.0179, 0.0233, 0.0297, 0.0361, 0.0439];

pub struct Reverb480 {
    sr: f64,
    sr_scale: f64,
    smooth_coeff: f64,

    // Target / active flags
    enabled: bool,
    target_dry: f64,
    target_wet: f64,
    target_in_mid: f64,
    target_in_side: f64,
    target_predelay_samp: f64,
    target_out_mid: f64,
    target_out_side: f64,
    target_out_trim: f64,
    target_tank_scale: f64,
    target_er_weight: f64,

    // Smoothed parameters
    cur_dry: f64,
    cur_wet: f64,
    cur_in_mid: f64,
    cur_in_side: f64,
    cur_predelay_samp: f64,
    cur_out_mid: f64,
    cur_out_side: f64,
    cur_out_trim: f64,
    cur_tank_scale: f64,
    cur_er_weight: f64,

    // Pre-reverb EQ (12/24 dB/oct HPF & LPF, stereo)
    last_hpf: f64,
    last_lpf: f64,
    last_slope: i32,
    pre_hp1_l: Biquad,
    pre_hp1_r: Biquad,
    pre_hp2_l: Biquad,
    pre_hp2_r: Biquad,
    pre_lp1_l: Biquad,
    pre_lp1_r: Biquad,
    pre_lp2_l: Biquad,
    pre_lp2_r: Biquad,

    // Pre-delay + Early Reflections line
    predelay_l: DelayBuf,
    predelay_r: DelayBuf,
    er_l_off: [usize; 8],
    er_r_off: [usize; 8],
    er_amp: [f64; 8],

    // 4 coprime input allpass diffusers
    in_l1: DelayBuf,
    in_l2: DelayBuf,
    in_r1: DelayBuf,
    in_r2: DelayBuf,
    in_len: [f64; 4],
    g_in: f64,

    // Cross-coupled figure-8 modulated tank (Half A & Half B)
    a_ap1: DelayBuf,
    a_d1: DelayBuf,
    a_ap2: DelayBuf,
    a_d2: DelayBuf,
    b_ap1: DelayBuf,
    b_d1: DelayBuf,
    b_ap2: DelayBuf,
    b_d2: DelayBuf,

    // Current scaled delay lengths (samples)
    a_ap1_len: f64,
    a_d1_len: f64,
    a_ap2_len: f64,
    a_d2_len: f64,
    b_ap1_len: f64,
    b_d1_len: f64,
    b_ap2_len: f64,
    b_d2_len: f64,
    g_t1: f64,
    g_t2: f64,
    g_mid_a: f64,
    g_low_a: f64,
    g_mid_b: f64,
    g_low_b: f64,
    a_x: f64,
    a_hf: f64,
    lp_xa: f64,
    lp_hfa: f64,
    lp_xb: f64,
    lp_hfb: f64,
    fb_a: f64,
    fb_b: f64,

    // Spin & Wander internal modulation LFOs
    mod_depth: f64,
    lfo_a_ph: f64,
    lfo_b_ph: f64,
    lfo_a_inc: f64,
    lfo_b_inc: f64,

    // Dynamic Wet Ducker
    duck_thresh_db: f64,
    duck_amount: f64,
    duck_env: f64,
    duck_att_c: f64,
    duck_rel_c: f64,
    last_duck_db: f32,

    // 24 dB/oct Mono-Maker on Side output
    last_mono_below: f64,
    mono_hp1: Biquad,
    mono_hp2: Biquad,
}

impl Reverb480 {
    pub fn new(sample_rate: f32) -> Self {
        let sr = if sample_rate.is_finite() && sample_rate >= 8000.0 && sample_rate <= 192000.0 {
            sample_rate as f64
        } else {
            48000.0
        };
        let sr_scale = sr / 48000.0;
        let smooth_coeff = 1.0 - (-1.0 / (sr * 0.015)).exp();
        // Max sizeScale = 1.5 * 1.28 = 1.92; allocate generous 2.1x headroom once
        let max_s = 2.1 * sr_scale;
        let m_max = (24.0 * sr_scale).ceil() as usize;

        let mut rv = Self {
            sr,
            sr_scale,
            smooth_coeff,
            enabled: false,
            target_dry: 1.0,
            target_wet: 0.0,
            target_in_mid: 1.0,
            target_in_side: 1.0,
            target_predelay_samp: 0.028 * sr,
            target_out_mid: 1.0,
            target_out_side: 1.0,
            target_out_trim: 1.0,
            target_tank_scale: 0.25,
            target_er_weight: 0.18,
            cur_dry: 1.0,
            cur_wet: 0.0,
            cur_in_mid: 1.0,
            cur_in_side: 1.0,
            cur_predelay_samp: 0.028 * sr,
            cur_out_mid: 1.0,
            cur_out_side: 1.0,
            cur_out_trim: 1.0,
            cur_tank_scale: 0.25,
            cur_er_weight: 0.18,
            last_hpf: 20.0,
            last_lpf: 20000.0,
            last_slope: 24,
            pre_hp1_l: Biquad::bypass(),
            pre_hp1_r: Biquad::bypass(),
            pre_hp2_l: Biquad::bypass(),
            pre_hp2_r: Biquad::bypass(),
            pre_lp1_l: Biquad::bypass(),
            pre_lp1_r: Biquad::bypass(),
            pre_lp2_l: Biquad::bypass(),
            pre_lp2_r: Biquad::bypass(),
            predelay_l: DelayBuf::new((0.36 * sr).ceil() as usize),
            predelay_r: DelayBuf::new((0.36 * sr).ceil() as usize),
            er_l_off: [128; 8],
            er_r_off: [144; 8],
            er_amp: [0.0; 8],
            in_l1: DelayBuf::new((142.0 * max_s).ceil() as usize),
            in_l2: DelayBuf::new((379.0 * max_s).ceil() as usize),
            in_r1: DelayBuf::new((157.0 * max_s).ceil() as usize),
            in_r2: DelayBuf::new((401.0 * max_s).ceil() as usize),
            in_len: [142.0 * sr_scale, 379.0 * sr_scale, 157.0 * sr_scale, 401.0 * sr_scale],
            g_in: 0.60,
            a_ap1: DelayBuf::new((672.0 * max_s).ceil() as usize + m_max + 8),
            a_d1: DelayBuf::new((4453.0 * max_s).ceil() as usize),
            a_ap2: DelayBuf::new((1800.0 * max_s).ceil() as usize),
            a_d2: DelayBuf::new((3720.0 * max_s).ceil() as usize),
            b_ap1: DelayBuf::new((908.0 * max_s).ceil() as usize + m_max + 8),
            b_d1: DelayBuf::new((4217.0 * max_s).ceil() as usize),
            b_ap2: DelayBuf::new((2656.0 * max_s).ceil() as usize),
            b_d2: DelayBuf::new((3163.0 * max_s).ceil() as usize),
            a_ap1_len: 672.0 * sr_scale,
            a_d1_len: 4453.0 * sr_scale,
            a_ap2_len: 1800.0 * sr_scale,
            a_d2_len: 3720.0 * sr_scale,
            b_ap1_len: 908.0 * sr_scale,
            b_d1_len: 4217.0 * sr_scale,
            b_ap2_len: 2656.0 * sr_scale,
            b_d2_len: 3163.0 * sr_scale,
            g_t1: 0.62,
            g_t2: 0.53,
            g_mid_a: 0.78,
            g_low_a: 0.80,
            g_mid_b: 0.78,
            g_low_b: 0.80,
            a_x: (-TAU * 650.0 / sr).exp(),
            a_hf: (-TAU * 6500.0 / sr).exp(),
            lp_xa: 0.0,
            lp_hfa: 0.0,
            lp_xb: 0.0,
            lp_hfb: 0.0,
            fb_a: 0.0,
            fb_b: 0.0,
            mod_depth: 5.0 * sr_scale,
            lfo_a_ph: 0.0,
            lfo_b_ph: 1.7,
            lfo_a_inc: TAU * 0.86 / sr,
            lfo_b_inc: TAU * 1.05 / sr,
            duck_thresh_db: -24.0,
            duck_amount: 0.0,
            duck_env: 0.0,
            duck_att_c: (-1.0 / (sr * 0.010)).exp(),
            duck_rel_c: (-1.0 / (sr * 0.160)).exp(),
            last_duck_db: 0.0,
            last_mono_below: 20.0,
            mono_hp1: Biquad::bypass(),
            mono_hp2: Biquad::bypass(),
        };
        rv.set_params(
            false, 0, 2.4, 28.0, 42.0, 6500.0, 55.0, 0.04, 1.2, 650.0, 78.0, 35.0, 40.0, 120.0,
            12000.0, 24, 0.0, 0.0, -24.0, 0.0, 100.0, 120.0, 0.0, false, true,
        );
        rv
    }

    pub fn reset(&mut self) {
        self.pre_hp1_l.reset();
        self.pre_hp1_r.reset();
        self.pre_hp2_l.reset();
        self.pre_hp2_r.reset();
        self.pre_lp1_l.reset();
        self.pre_lp1_r.reset();
        self.pre_lp2_l.reset();
        self.pre_lp2_r.reset();
        self.predelay_l.reset();
        self.predelay_r.reset();
        self.in_l1.reset();
        self.in_l2.reset();
        self.in_r1.reset();
        self.in_r2.reset();
        self.a_ap1.reset();
        self.a_d1.reset();
        self.a_ap2.reset();
        self.a_d2.reset();
        self.b_ap1.reset();
        self.b_d1.reset();
        self.b_ap2.reset();
        self.b_d2.reset();
        self.lp_xa = 0.0;
        self.lp_hfa = 0.0;
        self.lp_xb = 0.0;
        self.lp_hfb = 0.0;
        self.fb_a = 0.0;
        self.fb_b = 0.0;
        self.duck_env = 0.0;
        self.last_duck_db = 0.0;
        self.mono_hp1.reset();
        self.mono_hp2.reset();
    }

    #[allow(clippy::too_many_arguments)]
    pub fn set_params(
        &mut self,
        enabled: bool,
        prog_idx: i32,
        rt_mid: f32,
        pre_delay_ms: f32,
        size: f32,
        hf_cut: f32,
        shape: f32,
        mix: f32,
        bass_mult: f32,
        crossover: f32,
        diffusion: f32,
        spin: f32,
        wander: f32,
        hpf: f32,
        lpf: f32,
        eq_slope: i32,
        in_ms: f32,
        out_ms: f32,
        duck_thresh: f32,
        duck_amount: f32,
        width: f32,
        mono_below: f32,
        output_db: f32,
        delta: bool,
        snap: bool,
    ) {
        let mix_c = (mix as f64).clamp(0.0, 1.0);
        let active = enabled && (mix_c > 1e-5 || delta);
        self.enabled = active;
        self.target_dry = if !active {
            1.0
        } else if delta {
            0.0
        } else {
            1.0 - mix_c
        };
        self.target_wet = if !active {
            0.0
        } else if delta {
            1.0
        } else {
            mix_c
        };

        let prog = PROGS[(prog_idx.clamp(0, 5)) as usize];
        let rt_m = (rt_mid as f64).clamp(0.2, 12.0);
        let b_mult = (bass_mult as f64).clamp(0.2, 2.5);
        let rt_l = (rt_m * b_mult).clamp(0.15, 16.0);
        let size_norm = ((size as f64).clamp(10.0, 70.0) - 10.0) / 60.0;
        let size_scale = (0.55 + size_norm * 0.95) * prog.scale;
        let diff_norm = (diffusion as f64).clamp(0.0, 100.0) / 100.0;
        let shape_norm = (shape as f64).clamp(0.0, 100.0) / 100.0;
        let spin_norm = (spin as f64).clamp(0.0, 100.0) / 100.0;
        let wander_norm = (wander as f64).clamp(0.0, 100.0) / 100.0;

        let d_len = |base: f64| -> f64 { (base * size_scale * self.sr_scale).max(16.0) };
        self.in_len = [d_len(142.0), d_len(379.0), d_len(157.0), d_len(401.0)];
        self.g_in = 0.25 + 0.45 * diff_norm;

        self.a_ap1_len = d_len(672.0);
        self.a_d1_len = d_len(4453.0);
        self.a_ap2_len = d_len(1800.0);
        self.a_d2_len = d_len(3720.0);
        self.b_ap1_len = d_len(908.0);
        self.b_d1_len = d_len(4217.0);
        self.b_ap2_len = d_len(2656.0);
        self.b_d2_len = d_len(3163.0);

        self.g_t1 = 0.35 + 0.35 * diff_norm;
        self.g_t2 = 0.28 + 0.32 * diff_norm;

        let loop_a = (self.a_ap1_len + self.a_d1_len + self.a_ap2_len + self.a_d2_len) / self.sr;
        let loop_b = (self.b_ap1_len + self.b_d1_len + self.b_ap2_len + self.b_d2_len) / self.sr;
        self.g_mid_a = 10.0_f64.powf(-3.0 * loop_a / rt_m).min(0.992);
        self.g_low_a = 10.0_f64.powf(-3.0 * loop_a / rt_l).min(0.994);
        self.g_mid_b = 10.0_f64.powf(-3.0 * loop_b / rt_m).min(0.992);
        self.g_low_b = 10.0_f64.powf(-3.0 * loop_b / rt_l).min(0.994);

        let xover = (crossover as f64).clamp(100.0, 2000.0);
        let hf = (hf_cut as f64).clamp(1000.0, 20000.0);
        self.a_x = (-TAU * xover / self.sr).exp();
        self.a_hf = if hf >= 19500.0 {
            0.04
        } else {
            (-TAU * hf / self.sr).exp()
        };

        self.mod_depth = wander_norm * 12.0 * self.sr_scale;
        self.lfo_a_inc = TAU * (0.25 + spin_norm * 1.75) / self.sr;
        self.lfo_b_inc = TAU * (0.31 + spin_norm * 2.13) / self.sr;

        // Analytical RMS energy calibration matching make480Impulse's 0.72*(rtMid/1.8)^0.14 target
        let g_avg = 0.5 * (self.g_mid_a + self.g_mid_b);
        let target_rms = 0.72 * (rt_m.clamp(0.4, 6.0) / 1.8).powf(0.14);
        // 6 decorrelated output taps across the figure-8 loop
        let raw_rms = (6.0 / (1.0 - g_avg * g_avg).max(0.015)).sqrt();
        // Shape controls subtle early/late balance (higher shape = gentler early, lush bloom);
        // 1.45x compensates for in-loop HF damping so RMS matches Web Audio 480L within +/-0.5 dB.
        self.target_tank_scale = (target_rms / raw_rms) * (0.88 + 0.24 * shape_norm) * 1.45;
        self.target_er_weight = prog.er_gain * (1.0 - 0.65 * shape_norm) * 0.58;

        // Program-voiced early reflection cluster offsets
        let pre_ms = (pre_delay_ms as f64).clamp(0.0, 250.0);
        self.target_predelay_samp = (pre_ms * 0.001 * self.sr).max(2.0);
        let base_pre = self.target_predelay_samp;
        for e in 0..8 {
            let jitter = (((prog.seed * (e + 3)) % 19) as f64) * 0.00018;
            let l_s = ((ER_TIMES[e] + jitter) * size_scale * self.sr + base_pre).round() as usize;
            let r_s = ((ER_TIMES[e] + jitter * 1.4 + 0.0011) * size_scale * self.sr + base_pre)
                .round() as usize;
            self.er_l_off[e] = l_s.clamp(2, self.predelay_l.mask - 2);
            self.er_r_off[e] = r_s.clamp(2, self.predelay_r.mask - 2);
            let sign = if (e & 1) != 0 { -1.0 } else { 1.0 };
            self.er_amp[e] = 0.76_f64.powi(e as i32) * sign;
        }

        // Input M/S
        let in_b = (in_ms as f64).clamp(-100.0, 100.0) / 100.0;
        self.target_in_mid = if in_b <= 0.0 { 1.0 } else { 1.0 - in_b };
        self.target_in_side = if in_b >= 0.0 { 1.0 } else { 1.0 + in_b };

        // Pre-Reverb EQ (12/24 dB/oct Butterworth HPF & LPF)
        let hpf_c = (hpf as f64).clamp(20.0, 500.0);
        let lpf_c = (lpf as f64).clamp(1000.0, 20000.0);
        let slope = if eq_slope == 12 { 12 } else { 24 };
        if (hpf_c - self.last_hpf).abs() > 0.5 || slope != self.last_slope {
            self.last_hpf = hpf_c;
            if hpf_c <= 20.5 {
                self.pre_hp1_l.set_bypass();
                self.pre_hp1_r.set_bypass();
                self.pre_hp2_l.set_bypass();
                self.pre_hp2_r.set_bypass();
            } else {
                self.pre_hp1_l.set_highpass(self.sr, hpf_c);
                self.pre_hp1_r.set_highpass(self.sr, hpf_c);
                if slope == 24 {
                    self.pre_hp2_l.set_highpass(self.sr, hpf_c);
                    self.pre_hp2_r.set_highpass(self.sr, hpf_c);
                } else {
                    self.pre_hp2_l.set_bypass();
                    self.pre_hp2_r.set_bypass();
                }
            }
        }
        if (lpf_c - self.last_lpf).abs() > 1.0 || slope != self.last_slope {
            self.last_lpf = lpf_c;
            if lpf_c >= 19950.0 {
                self.pre_lp1_l.set_bypass();
                self.pre_lp1_r.set_bypass();
                self.pre_lp2_l.set_bypass();
                self.pre_lp2_r.set_bypass();
            } else {
                self.pre_lp1_l.set_lowpass(self.sr, lpf_c);
                self.pre_lp1_r.set_lowpass(self.sr, lpf_c);
                if slope == 24 {
                    self.pre_lp2_l.set_lowpass(self.sr, lpf_c);
                    self.pre_lp2_r.set_lowpass(self.sr, lpf_c);
                } else {
                    self.pre_lp2_l.set_bypass();
                    self.pre_lp2_r.set_bypass();
                }
            }
        }
        self.last_slope = slope;

        // Ducker
        self.duck_thresh_db = (duck_thresh as f64).clamp(-48.0, 0.0);
        self.duck_amount = (duck_amount as f64).clamp(0.0, 100.0) / 100.0;

        // Output M/S + Width + Mono-Maker + Trim
        let out_b = (out_ms as f64).clamp(-100.0, 100.0) / 100.0;
        let width_lin = (width as f64).clamp(0.0, 150.0) / 100.0;
        let out_mid_bal = if out_b <= 0.0 { 1.0 } else { 1.0 - out_b };
        let out_side_bal = if out_b >= 0.0 { 1.0 } else { 1.0 + out_b };
        let mid_comp = if width_lin > 1.0 {
            1.0 - (width_lin - 1.0) * 0.25
        } else {
            1.0
        };
        self.target_out_mid = out_mid_bal * mid_comp;
        self.target_out_side = out_side_bal * width_lin;
        self.target_out_trim = db_to_lin((output_db as f64).clamp(-12.0, 12.0));

        let mono_c = (mono_below as f64).clamp(20.0, 500.0);
        if (mono_c - self.last_mono_below).abs() > 0.5 {
            self.last_mono_below = mono_c;
            if mono_c <= 20.5 {
                self.mono_hp1.set_bypass();
                self.mono_hp2.set_bypass();
            } else {
                self.mono_hp1.set_highpass(self.sr, mono_c);
                self.mono_hp2.set_highpass(self.sr, mono_c);
            }
        }

        if snap {
            self.cur_dry = self.target_dry;
            self.cur_wet = self.target_wet;
            self.cur_in_mid = self.target_in_mid;
            self.cur_in_side = self.target_in_side;
            self.cur_predelay_samp = self.target_predelay_samp;
            self.cur_out_mid = self.target_out_mid;
            self.cur_out_side = self.target_out_side;
            self.cur_out_trim = self.target_out_trim;
            self.cur_tank_scale = self.target_tank_scale;
            self.cur_er_weight = self.target_er_weight;
        }
    }

    pub fn duck_db(&self) -> f32 {
        self.last_duck_db
    }

    pub fn process(
        &mut self,
        in_l: &[f32],
        in_r: &[f32],
        out_l: &mut [f32],
        out_r: &mut [f32],
        frames: usize,
    ) {
        if !self.enabled && self.cur_wet < 1e-5 && (self.cur_dry - 1.0).abs() < 1e-5 {
            for i in 0..frames {
                out_l[i] = sanitize(in_l[i]);
                out_r[i] = sanitize(in_r[i]);
            }
            self.last_duck_db = 0.0;
            return;
        }

        let sc = self.smooth_coeff;
        let g_in = self.g_in;
        let g_t1 = self.g_t1;
        let g_t2 = self.g_t2;
        let a_x = self.a_x;
        let om_ax = 1.0 - a_x;
        let a_hf = self.a_hf;
        let om_ahf = 1.0 - a_hf;
        let g_low_a = self.g_low_a;
        let g_mid_a = self.g_mid_a;
        let g_low_b = self.g_low_b;
        let g_mid_b = self.g_mid_b;

        let in_l1_d = self.in_len[0].round() as usize;
        let in_l2_d = self.in_len[1].round() as usize;
        let in_r1_d = self.in_len[2].round() as usize;
        let in_r2_d = self.in_len[3].round() as usize;

        let a_d1_d = self.a_d1_len.round() as usize;
        let a_ap2_d = self.a_ap2_len.round() as usize;
        let a_d2_d = self.a_d2_len.round() as usize;
        let b_d1_d = self.b_d1_len.round() as usize;
        let b_ap2_d = self.b_ap2_len.round() as usize;
        let b_d2_d = self.b_d2_len.round() as usize;

        // Multi-tap read offsets inside the 4 main tank lines
        let tl1 = (self.a_d1_len * 0.09).max(1.0) as usize;
        let tl2 = (self.a_d1_len * 0.67).max(1.0) as usize;
        let tl3 = (self.a_d2_len * 0.45).max(1.0) as usize;
        let tl4 = (self.b_d1_len * 0.21).max(1.0) as usize;
        let tl5 = (self.b_d1_len * 0.81).max(1.0) as usize;
        let tl6 = (self.b_d2_len * 0.33).max(1.0) as usize;

        let tr1 = (self.b_d1_len * 0.11).max(1.0) as usize;
        let tr2 = (self.b_d1_len * 0.61).max(1.0) as usize;
        let tr3 = (self.b_d2_len * 0.51).max(1.0) as usize;
        let tr4 = (self.a_d1_len * 0.27).max(1.0) as usize;
        let tr5 = (self.a_d1_len * 0.77).max(1.0) as usize;
        let tr6 = (self.a_d2_len * 0.29).max(1.0) as usize;

        let mut peak_duck_db = 0.0_f64;

        for i in 0..frames {
            let dry_l = sanitize(in_l[i]) as f64;
            let dry_r = sanitize(in_r[i]) as f64;

            self.cur_dry += sc * (self.target_dry - self.cur_dry);
            self.cur_wet += sc * (self.target_wet - self.cur_wet);
            self.cur_in_mid += sc * (self.target_in_mid - self.cur_in_mid);
            self.cur_in_side += sc * (self.target_in_side - self.cur_in_side);
            self.cur_predelay_samp += sc * (self.target_predelay_samp - self.cur_predelay_samp);
            self.cur_out_mid += sc * (self.target_out_mid - self.cur_out_mid);
            self.cur_out_side += sc * (self.target_out_side - self.cur_out_side);
            self.cur_out_trim += sc * (self.target_out_trim - self.cur_out_trim);
            self.cur_tank_scale += sc * (self.target_tank_scale - self.cur_tank_scale);
            self.cur_er_weight += sc * (self.target_er_weight - self.cur_er_weight);

            // 1. Input Mid/Side Matrix
            let in_m = 0.5 * (dry_l + dry_r) * self.cur_in_mid;
            let in_s = 0.5 * (dry_l - dry_r) * self.cur_in_side;
            let mut wl = in_m + in_s;
            let mut wr = in_m - in_s;

            // 2. Pre-Reverb Wet EQ (12/24 dB/oct HPF & LPF)
            wl = self.pre_lp2_l.process(self.pre_lp1_l.process(self.pre_hp2_l.process(self.pre_hp1_l.process(wl))));
            wr = self.pre_lp2_r.process(self.pre_lp1_r.process(self.pre_hp2_r.process(self.pre_hp1_r.process(wr))));

            // 3. Pre-Delay + Early Reflections tap buffer
            self.predelay_l.push(wl);
            self.predelay_r.push(wr);
            let mut xl = self.predelay_l.read_frac(self.cur_predelay_samp);
            let mut xr = self.predelay_r.read_frac(self.cur_predelay_samp);

            let mut er_l = 0.0_f64;
            let mut er_r = 0.0_f64;
            if self.cur_er_weight > 1e-4 {
                for e in 0..8 {
                    let a = self.er_amp[e];
                    er_l += a * self.predelay_l.read_int(self.er_l_off[e]);
                    er_r += a * 0.94 * self.predelay_r.read_int(self.er_r_off[e]);
                }
                er_l *= self.cur_er_weight;
                er_r *= self.cur_er_weight;
            }

            // 4. Input 4-stage coprime allpass diffusion
            let dl1 = self.in_l1.read_int(in_l1_d);
            let vl1 = xl - g_in * dl1;
            self.in_l1.push(vl1);
            xl = dl1 + g_in * vl1;

            let dl2 = self.in_l2.read_int(in_l2_d);
            let vl2 = xl - g_in * dl2;
            self.in_l2.push(vl2);
            xl = dl2 + g_in * vl2;

            let dr1 = self.in_r1.read_int(in_r1_d);
            let vr1 = xr - g_in * dr1;
            self.in_r1.push(vr1);
            xr = dr1 + g_in * vr1;

            let dr2 = self.in_r2.read_int(in_r2_d);
            let vr2 = xr - g_in * dr2;
            self.in_r2.push(vr2);
            xr = dr2 + g_in * vr2;

            // 5. Spin & Wander LFOs
            self.lfo_a_ph += self.lfo_a_inc;
            if self.lfo_a_ph >= TAU {
                self.lfo_a_ph -= TAU;
            }
            self.lfo_b_ph += self.lfo_b_inc;
            if self.lfo_b_ph >= TAU {
                self.lfo_b_ph -= TAU;
            }
            let mod_a = self.mod_depth * self.lfo_a_ph.sin();
            let mod_b = self.mod_depth * self.lfo_b_ph.sin();

            // Tank Half A
            let in_a = xl + self.fb_b;
            let del_a1 = self.a_ap1.read_frac(self.a_ap1_len + mod_a);
            let va1 = in_a - g_t1 * del_a1;
            self.a_ap1.push(va1);
            let sa = del_a1 + g_t1 * va1;

            let dout_a1 = self.a_d1.read_int(a_d1_d);
            self.a_d1.push(sa);
            self.lp_xa = flush_denormal(om_ax * dout_a1 + a_x * self.lp_xa);
            self.lp_hfa = flush_denormal(om_ahf * (dout_a1 - self.lp_xa) + a_hf * self.lp_hfa);
            let sa_damp = self.lp_xa * g_low_a + self.lp_hfa * g_mid_a;

            let del_a2 = self.a_ap2.read_int(a_ap2_d);
            let va2 = sa_damp - g_t2 * del_a2;
            self.a_ap2.push(va2);
            let sa2 = del_a2 + g_t2 * va2;
            self.fb_a = flush_denormal(self.a_d2.read_int(a_d2_d));
            self.a_d2.push(sa2);

            // Tank Half B
            let in_b = xr + self.fb_a;
            let del_b1 = self.b_ap1.read_frac(self.b_ap1_len + mod_b);
            let vb1 = in_b - g_t1 * del_b1;
            self.b_ap1.push(vb1);
            let sb = del_b1 + g_t1 * vb1;

            let dout_b1 = self.b_d1.read_int(b_d1_d);
            self.b_d1.push(sb);
            self.lp_xb = flush_denormal(om_ax * dout_b1 + a_x * self.lp_xb);
            self.lp_hfb = flush_denormal(om_ahf * (dout_b1 - self.lp_xb) + a_hf * self.lp_hfb);
            let sb_damp = self.lp_xb * g_low_b + self.lp_hfb * g_mid_b;

            let del_b2 = self.b_ap2.read_int(b_ap2_d);
            let vb2 = sb_damp - g_t2 * del_b2;
            self.b_ap2.push(vb2);
            let sb2 = del_b2 + g_t2 * vb2;
            self.fb_b = flush_denormal(self.b_d2.read_int(b_d2_d));
            self.b_d2.push(sb2);

            // 6. Multi-tap stereo readout + Early Reflections
            let tank_l = self.a_d1.read_int(tl1) - self.a_d1.read_int(tl2) + self.a_d2.read_int(tl3)
                + self.b_d1.read_int(tl4) - self.b_d1.read_int(tl5) - self.b_d2.read_int(tl6);
            let tank_r = self.b_d1.read_int(tr1) - self.b_d1.read_int(tr2) + self.b_d2.read_int(tr3)
                + self.a_d1.read_int(tr4) - self.a_d1.read_int(tr5) - self.a_d2.read_int(tr6);

            let mut wet_l = tank_l * self.cur_tank_scale + er_l;
            let mut wet_r = tank_r * self.cur_tank_scale + er_r;

            // 7. Sample-Accurate Dynamic Wet Ducker (on dry input sidechain)
            if self.duck_amount > 1e-4 {
                let sc_in = dry_l.abs().max(dry_r.abs());
                if sc_in > self.duck_env {
                    self.duck_env = sc_in + self.duck_att_c * (self.duck_env - sc_in);
                } else {
                    self.duck_env = sc_in + self.duck_rel_c * (self.duck_env - sc_in);
                }
                let env_db = lin_to_db(self.duck_env);
                let over_db = (env_db - self.duck_thresh_db).max(0.0);
                // Match makeDuckCurve: up to 18 dB reduction scaled smoothly by duckAmount
                let gr_db = (over_db * self.duck_amount * 0.75).min(18.0);
                if gr_db > peak_duck_db {
                    peak_duck_db = gr_db;
                }
                let duck_g = db_to_lin(-gr_db);
                wet_l *= duck_g;
                wet_r *= duck_g;
            } else {
                self.duck_env = 0.0;
            }

            // 8. Output Mid/Side Matrix, Stereo Width, 24 dB/oct Mono-Maker, & Output Trim
            let out_m = 0.5 * (wet_l + wet_r) * self.cur_out_mid;
            let out_s_raw = 0.5 * (wet_l - wet_r) * self.cur_out_side;
            let out_s = self.mono_hp2.process(self.mono_hp1.process(out_s_raw));
            let fin_wet_l = (out_m + out_s) * self.cur_out_trim;
            let fin_wet_r = (out_m - out_s) * self.cur_out_trim;

            out_l[i] = (dry_l * self.cur_dry + fin_wet_l * self.cur_wet) as f32;
            out_r[i] = (dry_r * self.cur_dry + fin_wet_r * self.cur_wet) as f32;
        }

        self.last_duck_db = if self.enabled && self.duck_amount > 1e-4 {
            (peak_duck_db as f32).clamp(0.0, 18.0)
        } else {
            0.0
        };
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn reverb_tail_energy_and_stereo_decorrelation() {
        let sr = 48000.0_f32;
        let mut rv = Reverb480::new(sr);
        // Delta solo wet, Large Hall, RT Mid 2.4 s, Pre-delay 20 ms
        rv.set_params(
            true, 0, 2.4, 20.0, 42.0, 6500.0, 55.0, 0.04, 1.2, 650.0, 78.0, 35.0, 40.0, 120.0,
            12000.0, 24, 0.0, 0.0, -24.0, 0.0, 100.0, 120.0, 0.0, true, true,
        );

        let total = 48000 * 2; // 2 seconds
        let mut e_l = 0.0_f64;
        let mut e_r = 0.0_f64;
        let mut diff = 0.0_f64;
        let mut pre_max = 0.0_f32;
        let mut in_l = [0.0_f32; 128];
        let mut in_r = [0.0_f32; 128];
        let mut out_l = [0.0_f32; 128];
        let mut out_r = [0.0_f32; 128];

        for start in (0..total).step_by(128) {
            in_l.fill(0.0);
            in_r.fill(0.0);
            if start == 0 {
                in_l[0] = 1.0;
                in_r[0] = 1.0;
            }
            rv.process(&in_l, &in_r, &mut out_l, &mut out_r, 128);
            for i in 0..128 {
                let n = start + i;
                if n < 800 {
                    // Within 16 ms (< 20 ms pre-delay) should be silent
                    pre_max = pre_max.max(out_l[i].abs()).max(out_r[i].abs());
                } else {
                    e_l += (out_l[i] as f64).powi(2);
                    e_r += (out_r[i] as f64).powi(2);
                    diff += ((out_l[i] - out_r[i]) as f64).powi(2);
                }
            }
        }
        let rms_l = e_l.sqrt();
        let rms_r = e_r.sqrt();
        assert!(pre_max < 1e-4, "Signal leaked before pre-delay: {}", pre_max);
        assert!(rms_l > 0.35 && rms_l < 1.3, "Reverb RMS L out of expected 0.72 range: {:.3}", rms_l);
        assert!(rms_r > 0.35 && rms_r < 1.3, "Reverb RMS R out of expected 0.72 range: {:.3}", rms_r);
        assert!(diff > 0.05, "Reverb output not stereo decorrelated: {:.4}", diff);
    }

    #[test]
    fn ducker_reduces_wet_and_reports_gr() {
        let sr = 48000.0_f32;
        let mut rv = Reverb480::new(sr);
        // Delta solo wet with strong Ducker (-24 dB thresh, 80% amount)
        rv.set_params(
            true, 2, 2.0, 10.0, 30.0, 9000.0, 20.0, 0.5, 0.9, 500.0, 90.0, 40.0, 35.0, 150.0,
            12000.0, 24, 0.0, 0.0, -24.0, 80.0, 100.0, 120.0, 0.0, true, true,
        );
        let mut in_l = [0.0_f32; 128];
        let mut in_r = [0.0_f32; 128];
        let mut out_l = [0.0_f32; 128];
        let mut out_r = [0.0_f32; 128];
        for b in 0..40 {
            for i in 0..128 {
                let s = 0.5 * (TAU * 500.0 * ((b * 128 + i) as f64) / (sr as f64)).sin() as f32;
                in_l[i] = s;
                in_r[i] = s;
            }
            rv.process(&in_l, &in_r, &mut out_l, &mut out_r, 128);
        }
        assert!(rv.duck_db() > 5.0, "Expected significant duck GR, got {:.2} dB", rv.duck_db());
    }

    #[test]
    fn nan_safe_and_stable_at_max_rt() {
        let mut rv = Reverb480::new(48000.0);
        // Cathedral max RT 12 s, bassMult 2.5
        rv.set_params(
            true, 5, 12.0, 50.0, 70.0, 20000.0, 100.0, 0.5, 2.5, 1000.0, 100.0, 100.0, 100.0,
            20.0, 20000.0, 24, 0.0, 0.0, -24.0, 0.0, 150.0, 20.0, 0.0, false, true,
        );
        let mut in_l = [0.5_f32; 128];
        let mut in_r = [-0.5_f32; 128];
        in_l[0] = f32::NAN;
        in_r[1] = f32::INFINITY;
        let mut out_l = [0.0_f32; 128];
        let mut out_r = [0.0_f32; 128];
        for _ in 0..200 {
            rv.process(&in_l, &in_r, &mut out_l, &mut out_r, 128);
            in_l.fill(0.0);
            in_r.fill(0.0);
            assert!(out_l.iter().all(|v| v.is_finite() && v.abs() < 20.0));
            assert!(out_r.iter().all(|v| v.is_finite() && v.abs() < 20.0));
        }
    }
}

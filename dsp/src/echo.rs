//! 501 Chorus Echo (Roland RE-501 inspired).
//!
//! Sub-units:
//!   A. Dual-phase BBD Stereo Chorus (cubic Hermite fractional delay, 120 Hz-6.5 kHz BBD band)
//!   B. 4-Head Magnetic Tape Echo + Sound-on-Sound (PB1..PB4, unified 2.0 s stereo tape loop,
//!      cubic Hermite pitch-glide interpolation, wow & flutter, asymmetric magnetic tape
//!      saturation, zero-latency internal feedback loop with no Web Audio cycle penalty)
//!   C. Physical 3-Spring Metallic Tank Reverb (6-stage dispersive chirp allpass cascade +
//!      3 detuned cross-coupled stereo spring lines with HF damping)
//!   D. Shared Wet Return Baxandall Tone Stack (180 Hz Bass, 3.5 kHz Treble) + Direct Sig
//!
//! Zero heap allocations inside process(). All delay lines are allocated once in Echo501::new().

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

/// Power-of-two circular delay line with cubic Hermite fractional read interpolation.
struct DelayLine {
    buf: Vec<f32>,
    mask: usize,
    write_pos: usize,
}

impl DelayLine {
    fn new(min_samples: usize) -> Self {
        let cap = (min_samples + 8).next_power_of_two();
        Self {
            buf: vec![0.0; cap],
            mask: cap - 1,
            write_pos: 0,
        }
    }

    fn reset(&mut self) {
        self.buf.fill(0.0);
        self.write_pos = 0;
    }

    #[inline(always)]
    fn push(&mut self, x: f32) {
        self.buf[self.write_pos] = x;
        self.write_pos = (self.write_pos + 1) & self.mask;
    }

    /// Cubic Hermite interpolation at `delay_samples` behind the most recently pushed sample.
    #[inline(always)]
    fn read_hermite(&self, delay_samples: f64) -> f64 {
        let max_d = (self.mask - 3) as f64;
        let d = delay_samples.clamp(1.0, max_d);
        let d_int = d.floor() as usize;
        let frac = d - (d_int as f64);

        // Most recent sample is at write_pos - 1
        let base = self.write_pos.wrapping_sub(1 + d_int);
        let xm1 = self.buf[base.wrapping_add(1) & self.mask] as f64;
        let x0 = self.buf[base & self.mask] as f64;
        let x1 = self.buf[base.wrapping_sub(1) & self.mask] as f64;
        let x2 = self.buf[base.wrapping_sub(2) & self.mask] as f64;

        let c0 = x0;
        let c1 = 0.5 * (x1 - xm1);
        let c2 = xm1 - 2.5 * x0 + 2.0 * x1 - 0.5 * x2;
        let c3 = 0.5 * (x2 - xm1) + 1.5 * (x0 - x1);
        ((c3 * frac + c2) * frac + c1) * frac + c0
    }

    /// Fast linear interpolation for fixed/slow-modulated spring tank lines.
    #[inline(always)]
    fn read_linear(&self, delay_samples: f64) -> f64 {
        let max_d = (self.mask - 2) as f64;
        let d = delay_samples.clamp(1.0, max_d);
        let d_int = d.floor() as usize;
        let frac = d - (d_int as f64);
        let base = self.write_pos.wrapping_sub(1 + d_int);
        let x0 = self.buf[base & self.mask] as f64;
        let x1 = self.buf[base.wrapping_sub(1) & self.mask] as f64;
        x0 + frac * (x1 - x0)
    }
}

/// Simple 2nd-order Butterworth / shelf biquad (TDF-II, f64).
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

    fn highpass(sr: f64, hz: f64) -> Self {
        let w0 = TAU * (hz.clamp(15.0, 0.45 * sr)) / sr;
        let cos = w0.cos();
        let sin = w0.sin();
        let alpha = sin / (2.0 * std::f64::consts::FRAC_1_SQRT_2);
        let a0 = 1.0 + alpha;
        Self {
            b0: ((1.0 + cos) * 0.5) / a0,
            b1: -(1.0 + cos) / a0,
            b2: ((1.0 + cos) * 0.5) / a0,
            a1: (-2.0 * cos) / a0,
            a2: (1.0 - alpha) / a0,
            z1: 0.0,
            z2: 0.0,
        }
    }

    fn lowpass(sr: f64, hz: f64) -> Self {
        let w0 = TAU * (hz.clamp(20.0, 0.45 * sr)) / sr;
        let cos = w0.cos();
        let sin = w0.sin();
        let alpha = sin / (2.0 * std::f64::consts::FRAC_1_SQRT_2);
        let a0 = 1.0 + alpha;
        Self {
            b0: ((1.0 - cos) * 0.5) / a0,
            b1: (1.0 - cos) / a0,
            b2: ((1.0 - cos) * 0.5) / a0,
            a1: (-2.0 * cos) / a0,
            a2: (1.0 - alpha) / a0,
            z1: 0.0,
            z2: 0.0,
        }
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

    fn set_highshelf(&mut self, sr: f64, hz: f64, gain_db: f64) {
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
        let a0 = (a + 1.0) - (a - 1.0) * cos + 2.0 * s_alpha;
        self.b0 = (a * ((a + 1.0) + (a - 1.0) * cos + 2.0 * s_alpha)) / a0;
        self.b1 = (-2.0 * a * ((a - 1.0) + (a + 1.0) * cos)) / a0;
        self.b2 = (a * ((a + 1.0) + (a - 1.0) * cos - 2.0 * s_alpha)) / a0;
        self.a1 = (2.0 * ((a - 1.0) - (a + 1.0) * cos)) / a0;
        self.a2 = ((a + 1.0) - (a - 1.0) * cos - 2.0 * s_alpha) / a0;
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

/// Short Schroeder allpass for spring tank chirp dispersion.
struct SpringAllpass {
    buf: Vec<f32>,
    pos: usize,
    g: f64,
}

impl SpringAllpass {
    fn new(len: usize, g: f64) -> Self {
        Self {
            buf: vec![0.0; len.max(4)],
            pos: 0,
            g,
        }
    }

    fn reset(&mut self) {
        self.buf.fill(0.0);
        self.pos = 0;
    }

    #[inline(always)]
    fn process(&mut self, x: f64) -> f64 {
        let delayed = self.buf[self.pos] as f64;
        let v = x - self.g * delayed;
        self.buf[self.pos] = flush_denormal(v) as f32;
        self.pos += 1;
        if self.pos >= self.buf.len() {
            self.pos = 0;
        }
        delayed + self.g * v
    }
}

/// Physical dispersive 3-spring reverb tank (zero ConvolverNode, metallic chirp & shimmer).
struct SpringTank {
    in_hp: Biquad,
    in_lp: Biquad,
    disp: [SpringAllpass; 6],
    springs: [DelayLine; 3],
    spring_lens: [f64; 3],
    damp_z: [f64; 3],
    damp_a: f64,
    lfo_phase: f64,
    lfo_inc: f64,
}

impl SpringTank {
    fn new(sr: f64) -> Self {
        // 6 short dispersion allpasses (1.9 .. 4.3 ms) create the signature spring chirp
        let disp_ms = [1.93, 2.31, 2.79, 3.27, 3.73, 4.21];
        let disp = [
            SpringAllpass::new((disp_ms[0] * 0.001 * sr).round() as usize, 0.62),
            SpringAllpass::new((disp_ms[1] * 0.001 * sr).round() as usize, 0.62),
            SpringAllpass::new((disp_ms[2] * 0.001 * sr).round() as usize, 0.62),
            SpringAllpass::new((disp_ms[3] * 0.001 * sr).round() as usize, 0.60),
            SpringAllpass::new((disp_ms[4] * 0.001 * sr).round() as usize, 0.60),
            SpringAllpass::new((disp_ms[5] * 0.001 * sr).round() as usize, 0.58),
        ];
        // 3 detuned mechanical springs (33.7, 41.9, 51.3 ms)
        let lens = [0.0337 * sr, 0.0419 * sr, 0.0513 * sr];
        let springs = [
            DelayLine::new((lens[0] as usize) + 64),
            DelayLine::new((lens[1] as usize) + 64),
            DelayLine::new((lens[2] as usize) + 64),
        ];
        // Metallic HF damping ~3.4 kHz inside each spring loop
        let damp_a = (-TAU * 3400.0 / sr).exp();
        Self {
            in_hp: Biquad::highpass(sr, 260.0),
            in_lp: Biquad::lowpass(sr, 4400.0),
            disp,
            springs,
            spring_lens: lens,
            damp_z: [0.0; 3],
            damp_a,
            lfo_phase: 0.0,
            lfo_inc: TAU * 0.85 / sr,
        }
    }

    fn reset(&mut self) {
        self.in_hp.reset();
        self.in_lp.reset();
        for a in &mut self.disp {
            a.reset();
        }
        for s in &mut self.springs {
            s.reset();
        }
        self.damp_z = [0.0; 3];
        self.lfo_phase = 0.0;
    }

    #[inline(always)]
    fn process(&mut self, xl: f64, xr: f64) -> (f64, f64) {
        let mono_in = 0.5 * (xl + xr);
        let mut sig = self.in_lp.process(self.in_hp.process(mono_in));
        for ap in &mut self.disp {
            sig = ap.process(sig);
        }

        self.lfo_phase += self.lfo_inc;
        if self.lfo_phase >= TAU {
            self.lfo_phase -= TAU;
        }
        let mod_s = self.lfo_phase.sin();
        let mod_c = self.lfo_phase.cos();

        let t0 = self.springs[0].read_linear(self.spring_lens[0] + 6.0 * mod_s);
        let t1 = self.springs[1].read_linear(self.spring_lens[1] + 5.0 * mod_c);
        let t2 = self.springs[2].read_linear(self.spring_lens[2] - 7.0 * mod_s);

        // One-pole lowpass HF damping per spring
        let a = self.damp_a;
        let b = 1.0 - a;
        self.damp_z[0] = flush_denormal(b * t0 + a * self.damp_z[0]);
        self.damp_z[1] = flush_denormal(b * t1 + a * self.damp_z[1]);
        self.damp_z[2] = flush_denormal(b * t2 + a * self.damp_z[2]);

        // Cross-coupled 3-spring feedback (Householder-like scattering, RT60 ~1.5 s)
        const FB: f64 = 0.80;
        let avg = (self.damp_z[0] + self.damp_z[1] + self.damp_z[2]) * (2.0 / 3.0);
        let f0 = FB * (avg - self.damp_z[0]);
        let f1 = FB * (avg - self.damp_z[1]);
        let f2 = FB * (avg - self.damp_z[2]);

        // Gentle soft clip keeps tank permanently stable
        let drive = sig * 0.45;
        self.springs[0].push((drive + f0).tanh() as f32);
        self.springs[1].push((drive * 0.92 + f1).tanh() as f32);
        self.springs[2].push((-drive * 0.85 + f2).tanh() as f32);

        // Stereo decorrelated pickup from the 3 springs (calibrated to match 501 Spring IR 0.65 RMS)
        let out_l = 1.75 * t0 + 1.32 * t1 - 1.15 * t2;
        let out_r = 1.32 * t0 - 1.75 * t1 + 1.24 * t2;
        (out_l, out_r)
    }
}

pub struct Echo501 {
    sr: f64,
    smooth_coeff: f64,
    motor_coeff: f64,

    // Target parameters
    enabled: bool,
    target_direct: f64,
    chorus_on: bool,
    target_chorus_ret: f64,
    target_chorus_depth_samp: f64,
    tape_on: bool,
    target_h: [f64; 4], // delay in samples
    target_m: [f64; 4], // head gains
    target_fb: f64,
    target_echo_wet: f64,
    spring_on: bool,
    target_spring_ret: f64,
    last_bass_db: f64,
    last_treble_db: f64,

    // Smoothed parameters
    cur_direct: f64,
    cur_chorus_ret: f64,
    cur_chorus_depth_samp: f64,
    cur_h: [f64; 4],
    cur_m: [f64; 4],
    cur_fb: f64,
    cur_echo_wet: f64,
    cur_spring_ret: f64,

    // Sub-unit A: BBD Stereo Chorus
    ch_hp_l: Biquad,
    ch_hp_r: Biquad,
    ch_lp_l: Biquad,
    ch_lp_r: Biquad,
    ch_dl_l: DelayLine,
    ch_dl_r: DelayLine,
    ch_lfo1_ph: f64,
    ch_lfo1_inc: f64,
    ch_lfo2_ph: f64,
    ch_lfo2_inc: f64,

    // Sub-unit B: 4-Head Magnetic Tape Loop
    tape_l: DelayLine,
    tape_r: DelayLine,
    tape_rec_hp_l: Biquad,
    tape_rec_hp_r: Biquad,
    tape_rec_lp_l: Biquad,
    tape_rec_lp_r: Biquad,
    tape_fb_hp_l: Biquad,
    tape_fb_hp_r: Biquad,
    tape_fb_lp_l: Biquad,
    tape_fb_lp_r: Biquad,
    fb_state_l: f64,
    fb_state_r: f64,
    wow_ph: f64,
    wow_inc: f64,
    flut_ph: f64,
    flut_inc: f64,

    // Sub-unit C: 3-Spring Tank
    spring: SpringTank,

    // Sub-unit D: Shared Wet Return Baxandall Tone Stack
    tone_bass_l: Biquad,
    tone_bass_r: Biquad,
    tone_treble_l: Biquad,
    tone_treble_r: Biquad,

    // Input Level LED bar telemetry (peak dB relative to -4 dBFS)
    last_level_db: f32,
}

impl Echo501 {
    pub fn new(sample_rate: f32) -> Self {
        let sr = if sample_rate.is_finite() && sample_rate >= 8000.0 && sample_rate <= 192000.0 {
            sample_rate as f64
        } else {
            48000.0
        };
        let smooth_coeff = 1.0 - (-1.0 / (sr * 0.012)).exp();
        // ~45 ms tape capstan inertia for authentic pitch-glide on REPEAT RATE turns
        let motor_coeff = 1.0 - (-1.0 / (sr * 0.045)).exp();
        let tape_samples = (sr * 2.05).ceil() as usize;
        let chorus_samples = (sr * 0.045).ceil() as usize;

        Self {
            sr,
            smooth_coeff,
            motor_coeff,
            enabled: false,
            target_direct: 1.0,
            chorus_on: false,
            target_chorus_ret: 0.0,
            target_chorus_depth_samp: 0.002 * sr,
            tape_on: false,
            target_h: [0.116 * sr, 0.232 * sr, 0.348 * sr, 1.055 * sr],
            target_m: [1.0, 0.0, 0.0, 0.0],
            target_fb: 0.0,
            target_echo_wet: 0.0,
            spring_on: false,
            target_spring_ret: 0.0,
            last_bass_db: 0.0,
            last_treble_db: 0.0,
            cur_direct: 1.0,
            cur_chorus_ret: 0.0,
            cur_chorus_depth_samp: 0.002 * sr,
            cur_h: [0.116 * sr, 0.232 * sr, 0.348 * sr, 1.055 * sr],
            cur_m: [1.0, 0.0, 0.0, 0.0],
            cur_fb: 0.0,
            cur_echo_wet: 0.0,
            cur_spring_ret: 0.0,
            ch_hp_l: Biquad::highpass(sr, 120.0),
            ch_hp_r: Biquad::highpass(sr, 120.0),
            ch_lp_l: Biquad::lowpass(sr, 6500.0),
            ch_lp_r: Biquad::lowpass(sr, 6500.0),
            ch_dl_l: DelayLine::new(chorus_samples),
            ch_dl_r: DelayLine::new(chorus_samples),
            ch_lfo1_ph: 0.0,
            ch_lfo1_inc: TAU * 0.58 / sr,
            ch_lfo2_ph: 0.0,
            ch_lfo2_inc: TAU * 0.23 / sr,
            tape_l: DelayLine::new(tape_samples),
            tape_r: DelayLine::new(tape_samples),
            tape_rec_hp_l: Biquad::highpass(sr, 135.0),
            tape_rec_hp_r: Biquad::highpass(sr, 135.0),
            tape_rec_lp_l: Biquad::lowpass(sr, 4600.0),
            tape_rec_lp_r: Biquad::lowpass(sr, 4600.0),
            tape_fb_hp_l: Biquad::highpass(sr, 160.0),
            tape_fb_hp_r: Biquad::highpass(sr, 160.0),
            tape_fb_lp_l: Biquad::lowpass(sr, 3800.0),
            tape_fb_lp_r: Biquad::lowpass(sr, 3800.0),
            fb_state_l: 0.0,
            fb_state_r: 0.0,
            wow_ph: 0.0,
            wow_inc: TAU * 0.65 / sr,
            flut_ph: 0.0,
            flut_inc: TAU * 4.3 / sr,
            spring: SpringTank::new(sr),
            tone_bass_l: Biquad::unity(),
            tone_bass_r: Biquad::unity(),
            tone_treble_l: Biquad::unity(),
            tone_treble_r: Biquad::unity(),
            last_level_db: -60.0,
        }
    }

    pub fn reset(&mut self) {
        self.ch_hp_l.reset();
        self.ch_hp_r.reset();
        self.ch_lp_l.reset();
        self.ch_lp_r.reset();
        self.ch_dl_l.reset();
        self.ch_dl_r.reset();
        self.tape_l.reset();
        self.tape_r.reset();
        self.tape_rec_hp_l.reset();
        self.tape_rec_hp_r.reset();
        self.tape_rec_lp_l.reset();
        self.tape_rec_lp_r.reset();
        self.tape_fb_hp_l.reset();
        self.tape_fb_hp_r.reset();
        self.tape_fb_lp_l.reset();
        self.tape_fb_lp_r.reset();
        self.fb_state_l = 0.0;
        self.fb_state_r = 0.0;
        self.spring.reset();
        self.tone_bass_l.reset();
        self.tone_bass_r.reset();
        self.tone_treble_l.reset();
        self.tone_treble_r.reset();
        self.last_level_db = -60.0;
    }

    #[allow(clippy::too_many_arguments)]
    pub fn set_params(
        &mut self,
        enabled: bool,
        direct_sig: bool,
        chorus_on: bool,
        chorus_intensity: f32,
        tape_on: bool,
        h1_sec: f32,
        h2_sec: f32,
        h3_sec: f32,
        h4_sec: f32,
        m1: f32,
        m2: f32,
        m3: f32,
        m4: f32,
        fb_gain: f32,
        echo_wet: f32,
        spring_ret: f32,
        bass_db: f32,
        treble_db: f32,
        snap: bool,
    ) {
        self.enabled = enabled;
        self.target_direct = if !enabled || direct_sig { 1.0 } else { 0.0 };

        let ch_i = (chorus_intensity as f64).clamp(0.0, 1.0);
        self.chorus_on = enabled && chorus_on && ch_i > 1e-4;
        self.target_chorus_ret = if self.chorus_on { 0.22 + ch_i * 0.56 } else { 0.0 };
        self.target_chorus_depth_samp = (0.0012 + ch_i * 0.0018) * self.sr;

        let ew = (echo_wet as f64).clamp(0.0, 1.2);
        self.tape_on = enabled && tape_on && ew > 1e-4;
        let clamp_s = |sec: f32| -> f64 {
            let s = if sec.is_finite() { sec as f64 } else { 0.12 };
            s.clamp(0.02, 1.95) * self.sr
        };
        self.target_h = [clamp_s(h1_sec), clamp_s(h2_sec), clamp_s(h3_sec), clamp_s(h4_sec)];
        self.target_m = [
            (m1 as f64).clamp(0.0, 1.2),
            (m2 as f64).clamp(0.0, 1.2),
            (m3 as f64).clamp(0.0, 1.2),
            (m4 as f64).clamp(0.0, 1.2),
        ];
        self.target_fb = if self.tape_on {
            (fb_gain as f64).clamp(0.0, 0.90)
        } else {
            0.0
        };
        self.target_echo_wet = if self.tape_on { ew } else { 0.0 };

        let sr_ret = (spring_ret as f64).clamp(0.0, 1.0);
        self.spring_on = enabled && sr_ret > 1e-4;
        self.target_spring_ret = if self.spring_on { sr_ret } else { 0.0 };

        let b_db = if bass_db.is_finite() {
            (bass_db as f64).clamp(-10.0, 10.0)
        } else {
            0.0
        };
        let t_db = if treble_db.is_finite() {
            (treble_db as f64).clamp(-10.0, 10.0)
        } else {
            0.0
        };
        if (b_db - self.last_bass_db).abs() > 1e-3 {
            self.last_bass_db = b_db;
            self.tone_bass_l.set_lowshelf(self.sr, 180.0, b_db);
            self.tone_bass_r.set_lowshelf(self.sr, 180.0, b_db);
        }
        if (t_db - self.last_treble_db).abs() > 1e-3 {
            self.last_treble_db = t_db;
            self.tone_treble_l.set_highshelf(self.sr, 3500.0, t_db);
            self.tone_treble_r.set_highshelf(self.sr, 3500.0, t_db);
        }

        if snap {
            self.cur_direct = self.target_direct;
            self.cur_chorus_ret = self.target_chorus_ret;
            self.cur_chorus_depth_samp = self.target_chorus_depth_samp;
            self.cur_h = self.target_h;
            self.cur_m = self.target_m;
            self.cur_fb = self.target_fb;
            self.cur_echo_wet = self.target_echo_wet;
            self.cur_spring_ret = self.target_spring_ret;
        }
    }

    pub fn level_db(&self) -> f32 {
        self.last_level_db
    }

    /// Magnetic tape record-head hysteresis/saturation matching 501 makeTapeCurve():
    /// drive = 1.15, asymmetric 2nd-harmonic bias, tanh(1.45 * x) / tanh(1.45).
    #[inline(always)]
    fn tape_saturate(x: f64) -> f64 {
        const INV_TANH_145: f64 = 1.1164552645384106; // 1.0 / tanh(1.45)
        let d = x * 1.15;
        let asym = d + (0.045 * d * d) / (1.0 + 0.25 * d * d);
        (asym * 1.45).tanh() * INV_TANH_145
    }

    pub fn process(
        &mut self,
        in_l: &[f32],
        in_r: &[f32],
        out_l: &mut [f32],
        out_r: &mut [f32],
        frames: usize,
    ) {
        if !self.enabled
            && self.cur_chorus_ret < 1e-5
            && self.cur_echo_wet < 1e-5
            && self.cur_spring_ret < 1e-5
            && (self.cur_direct - 1.0).abs() < 1e-5
        {
            for i in 0..frames {
                out_l[i] = sanitize(in_l[i]);
                out_r[i] = sanitize(in_r[i]);
            }
            self.last_level_db = -60.0;
            return;
        }

        let sc = self.smooth_coeff;
        let mc = self.motor_coeff;
        let run_chorus = self.chorus_on || self.cur_chorus_ret > 1e-5;
        let run_tape = self.tape_on || self.cur_echo_wet > 1e-5;
        let run_spring = self.spring_on || self.cur_spring_ret > 1e-5;
        let ch_base_l = 0.0075 * self.sr;
        let ch_base_r = 0.0089 * self.sr;
        let ch_drift_samp = 0.00045 * self.sr;
        let wow_amp_samp = 0.00045 * self.sr;
        let flut_amp_samp = 0.00012 * self.sr;

        let mut peak_in = 0.0_f64;

        for i in 0..frames {
            let xl = sanitize(in_l[i]) as f64;
            let xr = sanitize(in_r[i]) as f64;
            peak_in = peak_in.max(xl.abs()).max(xr.abs());

            self.cur_direct += sc * (self.target_direct - self.cur_direct);
            self.cur_chorus_ret += sc * (self.target_chorus_ret - self.cur_chorus_ret);
            self.cur_chorus_depth_samp +=
                sc * (self.target_chorus_depth_samp - self.cur_chorus_depth_samp);
            self.cur_fb += sc * (self.target_fb - self.cur_fb);
            self.cur_echo_wet += sc * (self.target_echo_wet - self.cur_echo_wet);
            self.cur_spring_ret += sc * (self.target_spring_ret - self.cur_spring_ret);

            let mut yl = xl * self.cur_direct;
            let mut yr = xr * self.cur_direct;

            // Sub-unit A: Dual-Phase BBD Stereo Chorus
            if run_chorus {
                let cl = self.ch_lp_l.process(self.ch_hp_l.process(xl));
                let cr = self.ch_lp_r.process(self.ch_hp_r.process(xr));
                self.ch_dl_l.push(cl as f32);
                self.ch_dl_r.push(cr as f32);

                self.ch_lfo1_ph += self.ch_lfo1_inc;
                if self.ch_lfo1_ph >= TAU {
                    self.ch_lfo1_ph -= TAU;
                }
                self.ch_lfo2_ph += self.ch_lfo2_inc;
                if self.ch_lfo2_ph >= TAU {
                    self.ch_lfo2_ph -= TAU;
                }
                let lfo1 = self.ch_lfo1_ph.sin() * self.cur_chorus_depth_samp;
                let lfo2 = self.ch_lfo2_ph.sin() * ch_drift_samp;

                let dl = self.ch_dl_l.read_hermite(ch_base_l + lfo1 + lfo2);
                let dr = self.ch_dl_r.read_hermite(ch_base_r - lfo1 + lfo2);
                yl += dl * self.cur_chorus_ret;
                yr += dr * self.cur_chorus_ret;
            }

            // Shared wet sum for Tape Echo + Spring Tank (fed into Baxandall Bass/Treble)
            let mut tone_in_l = 0.0_f64;
            let mut tone_in_r = 0.0_f64;

            // Sub-unit B: 4-Head Tape Echo + S on S (zero-latency internal feedback)
            if run_tape {
                for k in 0..4 {
                    self.cur_h[k] += mc * (self.target_h[k] - self.cur_h[k]);
                    self.cur_m[k] += sc * (self.target_m[k] - self.cur_m[k]);
                }

                // Write input + feedback through magnetic tape saturation & record EQ
                let rec_l = self
                    .tape_rec_lp_l
                    .process(self.tape_rec_hp_l.process(Self::tape_saturate(xl + self.fb_state_l)));
                let rec_r = self
                    .tape_rec_lp_r
                    .process(self.tape_rec_hp_r.process(Self::tape_saturate(xr + self.fb_state_r)));
                self.tape_l.push(rec_l as f32);
                self.tape_r.push(rec_r as f32);

                // Capstan wow & flutter
                self.wow_ph += self.wow_inc;
                if self.wow_ph >= TAU {
                    self.wow_ph -= TAU;
                }
                self.flut_ph += self.flut_inc;
                if self.flut_ph >= TAU {
                    self.flut_ph -= TAU;
                }
                let mod_tape = self.wow_ph.sin() * wow_amp_samp + self.flut_ph.sin() * flut_amp_samp;

                let mut head_l = 0.0_f64;
                let mut head_r = 0.0_f64;
                for k in 0..4 {
                    let g = self.cur_m[k];
                    if g > 1e-5 {
                        let d = self.cur_h[k] + mod_tape;
                        head_l += g * self.tape_l.read_hermite(d);
                        head_r += g * self.tape_r.read_hermite(d);
                    }
                }

                // Feedback filter + gain for next sample (zero 128-sample Web Audio cycle delay!)
                self.fb_state_l = flush_denormal(
                    self.tape_fb_lp_l.process(self.tape_fb_hp_l.process(head_l)) * self.cur_fb,
                );
                self.fb_state_r = flush_denormal(
                    self.tape_fb_lp_r.process(self.tape_fb_hp_r.process(head_r)) * self.cur_fb,
                );

                tone_in_l += head_l * self.cur_echo_wet;
                tone_in_r += head_r * self.cur_echo_wet;
            }

            // Sub-unit C: 3-Spring Metallic Tank Reverb
            if run_spring {
                let (sl, sr_o) = self.spring.process(xl, xr);
                tone_in_l += sl * self.cur_spring_ret;
                tone_in_r += sr_o * self.cur_spring_ret;
            }

            // Sub-unit D: Shared Wet Return Baxandall Tone Stack (Bass 180 Hz, Treble 3.5 kHz)
            if run_tape || run_spring {
                let tl = self.tone_treble_l.process(self.tone_bass_l.process(tone_in_l));
                let tr = self.tone_treble_r.process(self.tone_bass_r.process(tone_in_r));
                yl += tl;
                yr += tr;
            }

            out_l[i] = yl as f32;
            out_r[i] = yr as f32;
        }

        // Reference 0 dB = -4 dBFS to match the 501 LED ladder calibration
        self.last_level_db = if peak_in > 0.001 {
            (20.0 * peak_in.log10() + 4.0) as f32
        } else {
            -60.0
        };
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn tape_echo_repeats_at_exact_head_delay_and_decays_stably() {
        let sr = 48000.0_f32;
        let mut echo = Echo501::new(sr);
        // Kill-dry, PB1 at 100 ms (4800 samples), Repeat mode fb=0.6
        echo.set_params(
            true, false, false, 0.0, true, 0.100, 0.200, 0.300, 0.900, 1.0, 0.0, 0.0, 0.0, 0.6,
            0.8, 0.0, 0.0, 0.0, true,
        );

        let total = 24000; // 500 ms
        let mut out_l = vec![0.0_f32; total];
        let mut out_r = vec![0.0_f32; total];
        for start in (0..total).step_by(128) {
            let mut in_l = [0.0_f32; 128];
            let mut in_r = [0.0_f32; 128];
            if start == 0 {
                // Short 1 kHz burst at t=0
                for i in 0..48 {
                    let s = 0.7 * (TAU * 1000.0 * (i as f64) / (sr as f64)).sin() as f32;
                    in_l[i] = s;
                    in_r[i] = s;
                }
            }
            let end = (start + 128).min(total);
            echo.process(&in_l, &in_r, &mut out_l[start..end], &mut out_r[start..end], end - start);
        }

        let peak_window = |lo: usize, hi: usize| -> f32 {
            out_l[lo..hi].iter().fold(0.0_f32, |a, &b| a.max(b.abs()))
        };
        let p_pre = peak_window(500, 4000);
        let p_echo1 = peak_window(4700, 5100); // ~100 ms
        let p_echo2 = peak_window(9500, 9900); // ~200 ms

        assert!(p_pre < 0.01, "Kill-dry leaked before first echo: {}", p_pre);
        assert!(p_echo1 > 0.2, "First tape echo missing at 100 ms: {}", p_echo1);
        assert!(p_echo2 > 0.08 && p_echo2 < p_echo1, "Second repeat failed decay: {} vs {}", p_echo2, p_echo1);
    }

    #[test]
    fn chorus_and_spring_create_stereo_width_and_tail() {
        let sr = 48000.0_f32;
        let mut echo = Echo501::new(sr);
        // Kill-dry, Chorus ON + Spring ON, Tape OFF
        echo.set_params(
            true, false, true, 0.7, false, 0.1, 0.2, 0.3, 0.9, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.6,
            0.0, 0.0, true,
        );

        let total = 24000;
        let mut out_l = vec![0.0_f32; total];
        let mut out_r = vec![0.0_f32; total];
        for start in (0..total).step_by(128) {
            let mut in_l = [0.0_f32; 128];
            let mut in_r = [0.0_f32; 128];
            if start < 512 {
                for i in 0..128 {
                    let s = 0.5 * (TAU * 600.0 * ((start + i) as f64) / (sr as f64)).sin() as f32;
                    in_l[i] = s;
                    in_r[i] = s;
                }
            }
            let end = (start + 128).min(total);
            echo.process(&in_l, &in_r, &mut out_l[start..end], &mut out_r[start..end], end - start);
        }

        let mut stereo_diff = 0.0_f64;
        let mut tail_energy = 0.0_f64;
        for i in 4000..16000 {
            let d = (out_l[i] - out_r[i]) as f64;
            stereo_diff += d * d;
            tail_energy += (out_l[i] as f64).powi(2) + (out_r[i] as f64).powi(2);
        }
        assert!(stereo_diff > 1e-3, "Chorus/Spring produced mono output: {}", stereo_diff);
        assert!(tail_energy > 1e-2, "Spring tank tail missing: {}", tail_energy);
    }

    #[test]
    fn high_intensity_feedback_stays_bounded_and_nan_safe() {
        let mut echo = Echo501::new(48000.0);
        echo.set_params(
            true, true, true, 0.8, true, 0.08, 0.16, 0.24, 0.6, 0.7, 0.7, 0.7, 0.85, 0.88, 0.9,
            0.7, 6.0, 6.0, true,
        );
        let mut in_l = [0.8_f32; 128];
        let mut in_r = [-0.8_f32; 128];
        in_l[0] = f32::NAN;
        in_r[1] = f32::INFINITY;
        let mut out_l = [0.0_f32; 128];
        let mut out_r = [0.0_f32; 128];
        for _ in 0..200 {
            echo.process(&in_l, &in_r, &mut out_l, &mut out_r, 128);
            in_l.fill(0.0);
            in_r.fill(0.0);
            assert!(out_l.iter().all(|v| v.is_finite() && v.abs() < 10.0));
            assert!(out_r.iter().all(|v| v.is_finite() && v.abs() < 10.0));
        }
    }
}

//! 670 True-Peak Lookahead Brickwall Limiter (4x oversampled).
//!
//! Architecture:
//!   1. Per-sample parameter smoothing (drive, ceiling, release, warmth, enable)
//!   2. Input drive -> 4x polyphase IIR upsampling
//!   3. Optional 4x oversampled asymmetric tube warmth (unity-calibrated, DC-blocked)
//!   4. 2.0 ms stereo-linked lookahead circular delay line
//!   5. O(1) monotonic deque sliding-window maximum peak detector
//!   6. Program-dependent dual-stage release (variable-mu feel)
//!   7. Cascaded two-stage boxcar (quadratic S-curve) lookahead gain smoothing
//!      mathematically guaranteed <= ceiling at transient exit
//!   8. 4x polyphase IIR downsampling + zero-overshoot ceiling trim

use crate::oversample::{Downsampler4x, Upsampler4x};

/// Maximum 4x lookahead buffer size (supports up to 192 kHz with 2.0 ms lookahead).
const MAX_LOOKAHEAD_OS: usize = 2048;

#[inline(always)]
fn sanitize(x: f32) -> f32 {
    if x.is_finite() {
        x
    } else {
        0.0
    }
}

#[inline(always)]
fn db_to_lin(db: f32) -> f32 {
    10.0_f32.powf(db * 0.05)
}

#[inline(always)]
fn lin_to_db(lin: f32) -> f32 {
    if lin <= 1e-6 {
        -120.0
    } else {
        20.0 * lin.log10()
    }
}

/// Fixed-capacity O(1) sliding-window maximum queue.
struct SlidingMax {
    indices: [u64; MAX_LOOKAHEAD_OS],
    values: [f32; MAX_LOOKAHEAD_OS],
    head: usize,
    tail: usize,
    len: usize,
    mask: usize,
}

impl SlidingMax {
    fn new() -> Self {
        Self {
            indices: [0; MAX_LOOKAHEAD_OS],
            values: [0.0; MAX_LOOKAHEAD_OS],
            head: 0,
            tail: 0,
            len: 0,
            mask: MAX_LOOKAHEAD_OS - 1,
        }
    }

    fn reset(&mut self) {
        self.head = 0;
        self.tail = 0;
        self.len = 0;
    }

    #[inline(always)]
    fn push(&mut self, idx: u64, val: f32, window: u64) -> f32 {
        // Evict expired elements from front
        while self.len > 0 && idx.saturating_sub(self.indices[self.head]) >= window {
            self.head = (self.head + 1) & self.mask;
            self.len -= 1;
        }
        // Maintain monotonically decreasing values from head to tail
        while self.len > 0 {
            let back = (self.tail + self.mask) & self.mask;
            if self.values[back] <= val {
                self.tail = back;
                self.len -= 1;
            } else {
                break;
            }
        }
        self.indices[self.tail] = idx;
        self.values[self.tail] = val;
        self.tail = (self.tail + 1) & self.mask;
        self.len += 1;
        self.values[self.head]
    }
}

/// O(1) fixed-capacity moving average (boxcar) with f64 accumulator & periodic resync.
struct Boxcar {
    buf: [f64; MAX_LOOKAHEAD_OS],
    pos: usize,
    len: usize,
    inv_len: f64,
    sum: f64,
    resync_ctr: u32,
}

impl Boxcar {
    fn new(len: usize, init_val: f64) -> Self {
        let len = len.clamp(1, MAX_LOOKAHEAD_OS);
        let mut b = Self {
            buf: [init_val; MAX_LOOKAHEAD_OS],
            pos: 0,
            len,
            inv_len: 1.0 / (len as f64),
            sum: init_val * (len as f64),
            resync_ctr: 0,
        };
        b.reset(init_val);
        b
    }

    fn reset(&mut self, init_val: f64) {
        for i in 0..self.len {
            self.buf[i] = init_val;
        }
        self.pos = 0;
        self.sum = init_val * (self.len as f64);
        self.resync_ctr = 0;
    }

    #[inline(always)]
    fn process(&mut self, x: f64) -> f64 {
        let old = self.buf[self.pos];
        self.buf[self.pos] = x;
        self.pos += 1;
        if self.pos >= self.len {
            self.pos = 0;
        }
        self.sum += x - old;
        self.resync_ctr = self.resync_ctr.wrapping_add(1);
        if (self.resync_ctr & 0x3FFF) == 0 {
            let mut exact = 0.0_f64;
            for i in 0..self.len {
                exact += self.buf[i];
            }
            self.sum = exact;
        }
        self.sum * self.inv_len
    }
}

/// First-order DC blocker at 4x oversampled rate (~5 Hz corner).
#[derive(Clone, Copy)]
struct DcBlocker {
    r: f64,
    x1: f64,
    y1: f64,
}

impl DcBlocker {
    fn new(fs_os: f64) -> Self {
        let r = (-2.0 * std::f64::consts::PI * 5.0 / fs_os).exp();
        Self { r, x1: 0.0, y1: 0.0 }
    }

    fn reset(&mut self) {
        self.x1 = 0.0;
        self.y1 = 0.0;
    }

    #[inline(always)]
    fn process(&mut self, x: f64) -> f64 {
        let y = x - self.x1 + self.r * self.y1;
        self.x1 = x;
        self.y1 = if y.abs() < 1e-24 { 0.0 } else { y };
        self.y1
    }
}

pub struct Limiter670 {
    fs_os: f32,

    // Exact base-rate lookahead latency in samples (e.g. 88 @ 44.1 kHz, 96 @ 48 kHz)
    lookahead_base: usize,
    lookahead_os: usize,

    // Target parameters
    target_enabled: bool,
    target_drive_lin: f32,
    target_ceiling_lin: f32,
    target_release_sec: f32,
    target_warmth: f32,

    // Smoothed parameters (base-rate one-pole)
    smooth_coeff: f32,
    cur_drive_lin: f32,
    cur_ceiling_lin: f32,
    cur_warmth: f32,
    cur_wet: f32,

    // 4x oversamplers for band-limited Tube Warmth stage
    warm_up_l: Upsampler4x,
    warm_up_r: Upsampler4x,
    warm_dn_l: Downsampler4x,
    warm_dn_r: Downsampler4x,

    // 4x oversamplers for True-Peak Brickwall Limiter stage
    up_l: Upsampler4x,
    up_r: Upsampler4x,
    dn_l: Downsampler4x,
    dn_r: Downsampler4x,

    // Tube warmth DC blockers
    dc_l: DcBlocker,
    dc_r: DcBlocker,

    // Stereo lookahead delay buffer at 4x rate (circular, length = lookahead_os)
    delay_l: [f32; MAX_LOOKAHEAD_OS],
    delay_r: [f32; MAX_LOOKAHEAD_OS],
    delay_pos: usize,

    // Dry bypass delay buffer at 1x rate (keeps latency constant when toggling IN/OUT)
    dry_l: [f32; 512],
    dry_r: [f32; 512],
    dry_pos: usize,

    // Peak detection & gain envelope state
    sample_counter: u64,
    sliding_max: SlidingMax,
    env_fast: f64,
    env_slow: f64,
    box1: Boxcar,
    box2: Boxcar,

    // Release & auto-release coefficients at 4x rate
    rel_fast_coeff: f64,
    rel_slow_coeff: f64,
    att_slow_coeff: f64,

    // Telemetry
    last_block_gr_db: f32,
}

impl Limiter670 {
    pub fn new(sample_rate: f32) -> Self {
        let sr = if sample_rate.is_finite() && sample_rate >= 8000.0 && sample_rate <= 192000.0 {
            sample_rate
        } else {
            48000.0
        };
        let fs_os = sr * 4.0;
        // 2.0 ms lookahead in base-rate samples (rounded, clamped to fit 4x buffers)
        let lookahead_base = ((sr * 0.002).round() as usize).clamp(16, 384);
        let lookahead_os = lookahead_base * 4;
        // Delay length is L = lookahead_os. Sliding window covers L + 1 samples so
        // two cascaded boxcars of lengths k1 and k2 with (k1 - 1) + (k2 - 1) = L
        // reach full attenuation on the exact sample the peak exits the delay line.
        let k1 = (lookahead_os / 2) + 1;
        let k2 = lookahead_os - k1 + 2;

        let smooth_coeff = 1.0 - (-1.0 / (sr * 0.005)).exp();
        let default_ceil = db_to_lin(-0.1);

        let mut lim = Self {
            fs_os,
            lookahead_base,
            lookahead_os,
            target_enabled: false,
            target_drive_lin: 1.0,
            target_ceiling_lin: default_ceil,
            target_release_sec: 0.08,
            target_warmth: 0.0,
            smooth_coeff,
            cur_drive_lin: 1.0,
            cur_ceiling_lin: default_ceil,
            cur_warmth: 0.0,
            cur_wet: 0.0,
            warm_up_l: Upsampler4x::new(),
            warm_up_r: Upsampler4x::new(),
            warm_dn_l: Downsampler4x::new(),
            warm_dn_r: Downsampler4x::new(),
            up_l: Upsampler4x::new(),
            up_r: Upsampler4x::new(),
            dn_l: Downsampler4x::new(),
            dn_r: Downsampler4x::new(),
            dc_l: DcBlocker::new(fs_os as f64),
            dc_r: DcBlocker::new(fs_os as f64),
            delay_l: [0.0; MAX_LOOKAHEAD_OS],
            delay_r: [0.0; MAX_LOOKAHEAD_OS],
            delay_pos: 0,
            dry_l: [0.0; 512],
            dry_r: [0.0; 512],
            dry_pos: 0,
            sample_counter: 0,
            sliding_max: SlidingMax::new(),
            env_fast: 1.0,
            env_slow: 1.0,
            box1: Boxcar::new(k1, 1.0),
            box2: Boxcar::new(k2, 1.0),
            rel_fast_coeff: 0.0,
            rel_slow_coeff: 0.0,
            att_slow_coeff: (-1.0 / ((fs_os as f64) * 0.035)).exp(),
            last_block_gr_db: 0.0,
        };
        lim.update_release_coeffs(0.08);
        lim
    }

    pub fn latency_samples(&self) -> u32 {
        // Lookahead delay + 2 samples nominal polyphase IIR passband group delay
        self.lookahead_base as u32
    }

    pub fn reset(&mut self) {
        self.warm_up_l.reset();
        self.warm_up_r.reset();
        self.warm_dn_l.reset();
        self.warm_dn_r.reset();
        self.up_l.reset();
        self.up_r.reset();
        self.dn_l.reset();
        self.dn_r.reset();
        self.dc_l.reset();
        self.dc_r.reset();
        self.delay_l.fill(0.0);
        self.delay_r.fill(0.0);
        self.delay_pos = 0;
        self.dry_l.fill(0.0);
        self.dry_r.fill(0.0);
        self.dry_pos = 0;
        self.sample_counter = 0;
        self.sliding_max.reset();
        self.env_fast = 1.0;
        self.env_slow = 1.0;
        self.box1.reset(1.0);
        self.box2.reset(1.0);
        self.cur_drive_lin = self.target_drive_lin;
        self.cur_ceiling_lin = self.target_ceiling_lin;
        self.cur_warmth = self.target_warmth;
        self.cur_wet = if self.target_enabled { 1.0 } else { 0.0 };
        self.last_block_gr_db = 0.0;
    }

    fn update_release_coeffs(&mut self, release_sec: f32) {
        let rel = release_sec.clamp(0.015, 1.0) as f64;
        let fs = self.fs_os as f64;
        // Program-dependent dual time constants (classic 670 auto-release):
        // fast stage recovers short transients cleanly without ducking body loudness;
        // slow stage only engages on sustained limiting (> 35 ms) to prevent bass distortion.
        let fast_t = (rel * 0.15).clamp(0.005, 0.045);
        let slow_t = rel;
        self.rel_fast_coeff = (-1.0 / (fs * fast_t)).exp();
        self.rel_slow_coeff = (-1.0 / (fs * slow_t)).exp();
    }

    pub fn set_params(
        &mut self,
        enabled: bool,
        drive_db: f32,
        ceiling_db: f32,
        release_sec: f32,
        warmth: bool,
    ) {
        self.target_enabled = enabled;
        self.target_drive_lin = db_to_lin(drive_db.clamp(-12.0, 24.0));
        self.target_ceiling_lin = db_to_lin(ceiling_db.clamp(-24.0, 0.0));
        let rel = release_sec.clamp(0.015, 1.0);
        if (rel - self.target_release_sec).abs() > 1e-5 {
            self.target_release_sec = rel;
            self.update_release_coeffs(rel);
        }
        self.target_warmth = if warmth { 1.0 } else { 0.0 };
    }

    pub fn gr_db(&self) -> f32 {
        self.last_block_gr_db
    }

    /// Snap smoothed state to target (useful immediately after reset / offline init).
    pub fn snap_params(&mut self) {
        self.cur_drive_lin = self.target_drive_lin;
        self.cur_ceiling_lin = self.target_ceiling_lin;
        self.cur_warmth = self.target_warmth;
        self.cur_wet = if self.target_enabled { 1.0 } else { 0.0 };
    }

    #[inline(always)]
    fn tube_shape(x: f64, dc: &mut DcBlocker) -> f64 {
        // Warm triode curve calibrated to match Web Audio 670 drive feel (tanh(1.15*x)/1.12)
        // with subtle asymmetric 2nd-harmonic bias and 5 Hz DC blocker.
        const BIAS: f64 = 0.04;
        const BIAS_TANH: f64 = 0.04596754984449746; // tanh(1.15 * 0.04)
        let shaped = ((1.15 * (x + BIAS)).tanh() - BIAS_TANH) / 1.12;
        dc.process(shaped)
    }

    /// Process a stereo block of `frames` samples in-place from `(in_l, in_r)` to `(out_l, out_r)`.
    /// Zero heap allocations.
    pub fn process(&mut self, in_l: &[f32], in_r: &[f32], out_l: &mut [f32], out_r: &mut [f32], frames: usize) {
        let sc = self.smooth_coeff;
        let target_wet = if self.target_enabled { 1.0_f32 } else { 0.0_f32 };
        let lookahead_os = self.lookahead_os;
        let window_u64 = (lookahead_os + 1) as u64;
        let dry_len = self.lookahead_base;
        let mut min_gain_block = 1.0_f64;

        for i in 0..frames {
            // Smooth parameters once per base-rate sample
            self.cur_drive_lin += sc * (self.target_drive_lin - self.cur_drive_lin);
            self.cur_ceiling_lin += sc * (self.target_ceiling_lin - self.cur_ceiling_lin);
            self.cur_warmth += sc * (self.target_warmth - self.cur_warmth);
            self.cur_wet += sc * (target_wet - self.cur_wet);

            let raw_l = sanitize(in_l[i]);
            let raw_r = sanitize(in_r[i]);

            // Latency-matched dry delay line so toggling IN/OUT stays phase-aligned
            let dry_out_l = self.dry_l[self.dry_pos];
            let dry_out_r = self.dry_r[self.dry_pos];
            self.dry_l[self.dry_pos] = raw_l;
            self.dry_r[self.dry_pos] = raw_r;
            self.dry_pos += 1;
            if self.dry_pos >= dry_len {
                self.dry_pos = 0;
            }

            // Fast bypass when completely out and settled
            if !self.target_enabled && self.cur_wet < 1e-5 {
                out_l[i] = dry_out_l;
                out_r[i] = dry_out_r;
                continue;
            }

            // Input drive + optional band-limited 4x Tube Warmth stage.
            // Band-limiting Tube Warmth BEFORE the 4x True-Peak Limiter prevents
            // ultrasonic harmonic stripping from causing post-limiter peak regrowth.
            let drv = self.cur_drive_lin;
            let mut drv_l = raw_l * drv;
            let mut drv_r = raw_r * drv;

            let warmth = self.cur_warmth;
            if warmth > 1e-5 {
                let w_in_l = self.warm_up_l.process(drv_l);
                let w_in_r = self.warm_up_r.process(drv_r);
                let mut w_out_l = [0.0_f32; 4];
                let mut w_out_r = [0.0_f32; 4];
                for k in 0..4 {
                    w_out_l[k] = Self::tube_shape(w_in_l[k] as f64, &mut self.dc_l) as f32;
                    w_out_r[k] = Self::tube_shape(w_in_r[k] as f64, &mut self.dc_r) as f32;
                }
                let sat_l = self.warm_dn_l.process(w_out_l);
                let sat_r = self.warm_dn_r.process(w_out_r);
                drv_l += warmth * (sat_l - drv_l);
                drv_r += warmth * (sat_r - drv_r);
            }

            let in_os_l = self.up_l.process(drv_l);
            let in_os_r = self.up_r.process(drv_r);

            // -0.08 dB internal margin ensures 4x true-peak stays strictly <= ceiling_db
            let internal_ceil = (self.cur_ceiling_lin as f64) * 0.9905;

            let mut out_os_l = [0.0_f32; 4];
            let mut out_os_r = [0.0_f32; 4];

            for k in 0..4 {
                let xl_f = in_os_l[k];
                let xr_f = in_os_r[k];

                // Stereo-linked lookahead peak
                let peak = xl_f.abs().max(xr_f.abs());
                self.sample_counter = self.sample_counter.wrapping_add(1);
                let win_peak = self.sliding_max.push(self.sample_counter, peak, window_u64) as f64;

                let raw_gain = if win_peak > internal_ceil {
                    internal_ceil / win_peak
                } else {
                    1.0
                };

                // Dual-stage program-dependent release (variable-mu character)
                if raw_gain < self.env_fast {
                    self.env_fast = raw_gain;
                } else {
                    self.env_fast = raw_gain + self.rel_fast_coeff * (self.env_fast - raw_gain);
                }

                if raw_gain < self.env_slow {
                    // Sample-rate-calibrated slow attack (~35 ms) so brief drum/vocal peaks
                    // recover via env_fast without pulling down the body of the mix.
                    self.env_slow = raw_gain + self.att_slow_coeff * (self.env_slow - raw_gain);
                } else {
                    self.env_slow = raw_gain + self.rel_slow_coeff * (self.env_slow - raw_gain);
                }

                // Choose the lower (more limiting) envelope, bounded by raw_gain on attack
                let env_target = self.env_fast.min(self.env_slow).min(raw_gain);

                // Two-stage boxcar smoothing: quadratic S-curve attack, guaranteed <= raw_gain
                // by the exact sample the peak exits the delay line.
                let g1 = self.box1.process(env_target);
                let g = self.box2.process(g1).clamp(0.0, 1.0);

                if g < min_gain_block {
                    min_gain_block = g;
                }

                // Read delayed audio and apply gain
                let dl = self.delay_l[self.delay_pos] as f64;
                let dr = self.delay_r[self.delay_pos] as f64;
                self.delay_l[self.delay_pos] = xl_f;
                self.delay_r[self.delay_pos] = xr_f;
                self.delay_pos += 1;
                if self.delay_pos >= lookahead_os {
                    self.delay_pos = 0;
                }

                out_os_l[k] = (dl * g) as f32;
                out_os_r[k] = (dr * g) as f32;
            }

            let mut yl = self.dn_l.process(out_os_l);
            let mut yr = self.dn_r.process(out_os_r);

            // Final sample safety clamp at ceiling
            let ceil_f = self.cur_ceiling_lin;
            yl = yl.clamp(-ceil_f, ceil_f);
            yr = yr.clamp(-ceil_f, ceil_f);

            let wet = self.cur_wet;
            out_l[i] = dry_out_l + wet * (yl - dry_out_l);
            out_r[i] = dry_out_r + wet * (yr - dry_out_r);
        }

        self.last_block_gr_db = if self.target_enabled {
            (-lin_to_db(min_gain_block as f32)).clamp(0.0, 36.0)
        } else {
            0.0
        };
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::f64::consts::PI;

    fn measure_4x_true_peak_db(signal: &[f32], skip: usize) -> f32 {
        let mut up = Upsampler4x::new();
        let mut max_p = 0.0_f32;
        for (i, &x) in signal.iter().enumerate() {
            let os = up.process(x);
            if i >= skip {
                for s in os {
                    max_p = max_p.max(s.abs());
                }
            }
        }
        lin_to_db(max_p)
    }

    #[test]
    fn brickwall_holds_plus_3dbtp_intersample_peaks() {
        let sr = 44100.0_f32;
        let ceil_db = -1.0_f32;
        let mut lim = Limiter670::new(sr);
        lim.set_params(true, 6.0, ceil_db, 0.08, false);
        lim.snap_params();

        // Worst-case +3 dBTP inter-sample peak signal:
        // fs/4 sine at pi/4 phase with 1x amplitude 1.0 -> +3.01 dBTP before +6 dB drive (+9 dBTP!)
        let total = 4096;
        let mut in_l = vec![0.0_f32; total];
        let mut in_r = vec![0.0_f32; total];
        for n in 0..total {
            let s = (0.5 * PI * (n as f64) + 0.25 * PI).sin() as f32;
            // Scale by sqrt(2) so 1x samples hit +/- 1.0, true peak is +3.01 dBTP
            let amp = (s * std::f32::consts::SQRT_2).clamp(-1.0, 1.0);
            in_l[n] = amp;
            in_r[n] = amp;
        }
        // Also inject a sudden full-scale impulse burst
        for n in 2048..2060 {
            in_l[n] = if n % 2 == 0 { 1.0 } else { -1.0 };
            in_r[n] = if n % 2 == 0 { 1.0 } else { -1.0 };
        }

        let mut out_l = vec![0.0_f32; total];
        let mut out_r = vec![0.0_f32; total];

        // Process in 128-sample AudioWorklet blocks
        for start in (0..total).step_by(128) {
            let end = (start + 128).min(total);
            lim.process(
                &in_l[start..end],
                &in_r[start..end],
                &mut out_l[start..end],
                &mut out_r[start..end],
                end - start,
            );
        }

        let tp_l = measure_4x_true_peak_db(&out_l, 256);
        let tp_r = measure_4x_true_peak_db(&out_r, 256);
        assert!(
            tp_l <= ceil_db + 0.05,
            "True-peak L ({:.3} dBTP) exceeded ceiling ({:.3} dBTP)",
            tp_l,
            ceil_db
        );
        assert!(
            tp_r <= ceil_db + 0.05,
            "True-peak R ({:.3} dBTP) exceeded ceiling ({:.3} dBTP)",
            tp_r,
            ceil_db
        );
        assert!(lim.gr_db() > 5.0, "Expected significant GR, got {:.2} dB", lim.gr_db());
    }

    #[test]
    fn transparent_below_ceiling() {
        let sr = 48000.0_f32;
        let mut lim = Limiter670::new(sr);
        lim.set_params(true, 0.0, -0.1, 0.08, false);
        lim.snap_params();

        let total = 2048;
        let mut in_l = vec![0.0_f32; total];
        let mut in_r = vec![0.0_f32; total];
        for n in 0..total {
            let v = 0.25 * (2.0 * PI * 1000.0 * (n as f64) / (sr as f64)).sin() as f32;
            in_l[n] = v;
            in_r[n] = v;
        }
        let mut out_l = vec![0.0_f32; total];
        let mut out_r = vec![0.0_f32; total];
        for start in (0..total).step_by(128) {
            let end = (start + 128).min(total);
            lim.process(
                &in_l[start..end],
                &in_r[start..end],
                &mut out_l[start..end],
                &mut out_r[start..end],
                end - start,
            );
        }

        // Check RMS equality after warmup
        let mut e_in = 0.0_f64;
        let mut e_out = 0.0_f64;
        for n in 512..total {
            e_in += (in_l[n] as f64).powi(2);
            e_out += (out_l[n] as f64).powi(2);
        }
        let diff_db = 10.0 * (e_out / e_in).log10();
        assert!(diff_db.abs() < 0.03, "Passband gain error: {:.4} dB", diff_db);
        assert!(lim.gr_db() < 0.01, "Unexpected GR on -12 dBFS signal: {:.3}", lim.gr_db());
    }

    #[test]
    fn nan_and_inf_safe() {
        let mut lim = Limiter670::new(44100.0);
        lim.set_params(true, 4.0, -0.3, 0.08, true);
        lim.snap_params();

        let mut in_l = [0.5_f32; 128];
        let mut in_r = [0.5_f32; 128];
        for i in 0..128 {
            in_l[i] = match i % 4 {
                0 => f32::NAN,
                1 => f32::INFINITY,
                2 => f32::NEG_INFINITY,
                _ => 0.5,
            };
            in_r[i] = match i % 4 {
                0 => f32::NEG_INFINITY,
                1 => f32::NAN,
                2 => 0.5,
                _ => f32::INFINITY,
            };
        }
        let mut out_l = [0.0_f32; 128];
        let mut out_r = [0.0_f32; 128];
        lim.process(&in_l, &in_r, &mut out_l, &mut out_r, 128);
        for i in 0..128 {
            assert!(out_l[i].is_finite(), "Non-finite output L at {}", i);
            assert!(out_r[i].is_finite(), "Non-finite output R at {}", i);
        }
    }

    #[test]
    fn warmth_adds_harmonics_without_exceeding_ceiling() {
        let sr = 48000.0_f32;
        let ceil_db = -0.3_f32;
        let mut lim = Limiter670::new(sr);
        lim.set_params(true, 4.0, ceil_db, 0.08, true);
        lim.snap_params();

        let total = 4096;
        let mut in_l = vec![0.0_f32; total];
        let mut in_r = vec![0.0_f32; total];
        for n in 0..total {
            let v = 0.8 * (2.0 * PI * 440.0 * (n as f64) / (sr as f64)).sin() as f32;
            in_l[n] = v;
            in_r[n] = v;
        }
        let mut out_l = vec![0.0_f32; total];
        let mut out_r = vec![0.0_f32; total];
        for start in (0..total).step_by(128) {
            let end = (start + 128).min(total);
            lim.process(
                &in_l[start..end],
                &in_r[start..end],
                &mut out_l[start..end],
                &mut out_r[start..end],
                end - start,
            );
        }
        let tp = measure_4x_true_peak_db(&out_l, 512);
        assert!(tp <= ceil_db + 0.05, "Warmth exceeded ceiling: {:.3} dBTP", tp);
    }
}

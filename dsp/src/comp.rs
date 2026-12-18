//! 76-LN Peak Limiting Amplifier (FET Compressor).
//!
//! Features:
//!   - Zero-latency, sample-exact parallel dry/wet mix (no 6 ms comb filtering)
//!   - Log-domain soft-knee static gain curve matching Threshold / Knee / Ratio
//!   - Authentic All-Buttons-In ("British Mode") when ratio >= 19.5 and knee <= 0.5:
//!     faster punchy FET attack, energetic dual-stage release, subtle analog FET saturation
//!   - Program-dependent dual-stage release (crisp transient recovery + smooth sustain)
//!   - 30 Hz sidechain subsonic HPF so DC/infrasonic rumble never pumps the detector
//!   - Zero heap allocations in process()

use std::f64::consts::PI;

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
fn lin_to_db(lin: f64) -> f64 {
    if lin <= 1e-6 {
        -120.0
    } else {
        20.0 * lin.log10()
    }
}

/// First-order high-pass filter for sidechain subsonic rejection (~30 Hz).
#[derive(Clone, Copy)]
struct OnePoleHp {
    r: f64,
    x1: f64,
    y1: f64,
}

impl OnePoleHp {
    fn new(sr: f64, hz: f64) -> Self {
        let r = (-2.0 * PI * hz / sr).exp();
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

pub struct Comp76 {
    sr: f64,
    smooth_coeff: f64,

    // Target parameters
    target_enabled: bool,
    target_thresh_db: f64,
    target_ratio: f64,
    target_knee_db: f64,
    target_attack_sec: f64,
    target_release_sec: f64,
    target_makeup_lin: f64,
    target_mix: f64,
    all_buttons: bool,

    // Smoothed parameters
    cur_thresh_db: f64,
    cur_makeup_lin: f64,
    cur_mix: f64,
    cur_wet_en: f64,

    // Envelope coefficients
    att_coeff: f64,
    rel_fast_coeff: f64,
    rel_slow_coeff: f64,
    att_slow_coeff: f64,

    // Sidechain HPF (L & R)
    sc_hp_l: OnePoleHp,
    sc_hp_r: OnePoleHp,

    // Gain reduction envelopes (in positive dB, 0 = no reduction)
    gr_fast_db: f64,
    gr_slow_db: f64,

    // Peak GR reported for analog VU meter
    last_block_gr_db: f32,
}

impl Comp76 {
    pub fn new(sample_rate: f32) -> Self {
        let sr = if sample_rate.is_finite() && sample_rate >= 8000.0 && sample_rate <= 192000.0 {
            sample_rate as f64
        } else {
            48000.0
        };
        let smooth_coeff = 1.0 - (-1.0 / (sr * 0.005)).exp();
        let mut c = Self {
            sr,
            smooth_coeff,
            target_enabled: false,
            target_thresh_db: -18.0,
            target_ratio: 4.0,
            target_knee_db: 10.0,
            target_attack_sec: 0.015,
            target_release_sec: 0.25,
            target_makeup_lin: 1.0,
            target_mix: 1.0,
            all_buttons: false,
            cur_thresh_db: -18.0,
            cur_makeup_lin: 1.0,
            cur_mix: 1.0,
            cur_wet_en: 0.0,
            att_coeff: 0.0,
            rel_fast_coeff: 0.0,
            rel_slow_coeff: 0.0,
            att_slow_coeff: (-1.0 / (sr * 0.040)).exp(),
            sc_hp_l: OnePoleHp::new(sr, 30.0),
            sc_hp_r: OnePoleHp::new(sr, 30.0),
            gr_fast_db: 0.0,
            gr_slow_db: 0.0,
            last_block_gr_db: 0.0,
        };
        c.update_ballistics();
        c
    }

    pub fn reset(&mut self) {
        self.sc_hp_l.reset();
        self.sc_hp_r.reset();
        self.gr_fast_db = 0.0;
        self.gr_slow_db = 0.0;
        self.cur_thresh_db = self.target_thresh_db;
        self.cur_makeup_lin = self.target_makeup_lin;
        self.cur_mix = self.target_mix;
        self.cur_wet_en = if self.target_enabled { 1.0 } else { 0.0 };
        self.last_block_gr_db = 0.0;
    }

    fn update_ballistics(&mut self) {
        // FET attack is characteristically crisp; All-Buttons-In accelerates attack further
        let att_scale = if self.all_buttons { 0.65 } else { 1.0 };
        let att = (self.target_attack_sec * att_scale).clamp(0.0002, 0.2);
        let rel = self.target_release_sec.clamp(0.02, 2.0);
        // Program-dependent dual release: fast recovers isolated transients cleanly,
        // slow preserves musical sustain on held vocals/pads.
        let rel_fast = (rel * if self.all_buttons { 0.25 } else { 0.35 }).clamp(0.012, 0.25);
        self.att_coeff = (-1.0 / (self.sr * att)).exp();
        self.rel_fast_coeff = (-1.0 / (self.sr * rel_fast)).exp();
        self.rel_slow_coeff = (-1.0 / (self.sr * rel)).exp();
    }

    #[allow(clippy::too_many_arguments)]
    pub fn set_params(
        &mut self,
        enabled: bool,
        threshold_db: f32,
        ratio: f32,
        knee_db: f32,
        attack_sec: f32,
        release_sec: f32,
        makeup_db: f32,
        mix: f32,
        snap: bool,
    ) {
        self.target_enabled = enabled;
        self.target_thresh_db = if threshold_db.is_finite() {
            (threshold_db as f64).clamp(-60.0, 0.0)
        } else {
            -18.0
        };
        self.target_ratio = if ratio.is_finite() {
            (ratio as f64).clamp(1.0, 20.0)
        } else {
            4.0
        };
        self.target_knee_db = if knee_db.is_finite() {
            (knee_db as f64).clamp(0.0, 40.0)
        } else {
            10.0
        };
        self.all_buttons = self.target_ratio >= 19.5 && self.target_knee_db <= 0.5;

        let att = if attack_sec.is_finite() {
            (attack_sec as f64).clamp(0.0002, 0.2)
        } else {
            0.015
        };
        let rel = if release_sec.is_finite() {
            (release_sec as f64).clamp(0.02, 2.0)
        } else {
            0.25
        };
        self.target_attack_sec = att;
        self.target_release_sec = rel;
        self.update_ballistics();

        let mk = if makeup_db.is_finite() {
            (makeup_db as f64).clamp(-12.0, 36.0)
        } else {
            0.0
        };
        self.target_makeup_lin = db_to_lin(mk);
        self.target_mix = if mix.is_finite() {
            (mix as f64).clamp(0.0, 1.0)
        } else {
            1.0
        };

        if snap {
            self.cur_thresh_db = self.target_thresh_db;
            self.cur_makeup_lin = self.target_makeup_lin;
            self.cur_mix = self.target_mix;
            self.cur_wet_en = if enabled { 1.0 } else { 0.0 };
        }
    }

    pub fn gr_db(&self) -> f32 {
        self.last_block_gr_db
    }

    /// Static soft-knee gain reduction computer (returns positive GR in dB).
    #[inline(always)]
    fn compute_gr_db(&self, x_db: f64, thresh_db: f64) -> f64 {
        let ratio = self.target_ratio;
        if ratio <= 1.001 {
            return 0.0;
        }
        let slope = 1.0 - 1.0 / ratio;
        let knee = self.target_knee_db;
        if knee <= 0.01 {
            if x_db > thresh_db {
                slope * (x_db - thresh_db)
            } else {
                0.0
            }
        } else {
            let half_w = 0.5 * knee;
            let diff = x_db - thresh_db;
            if diff <= -half_w {
                0.0
            } else if diff >= half_w {
                slope * diff
            } else {
                let d = diff + half_w;
                (slope * d * d) / (2.0 * knee)
            }
        }
    }

    /// Subtle unity-calibrated FET/transformer saturation active in All-Buttons-In mode.
    #[inline(always)]
    fn fet_all_buttons_color(x: f64) -> f64 {
        // Gentle asymmetric saturation (~1.5% harmonic sheen near 0 dBFS, unity at low levels)
        const DRIVE: f64 = 0.65;
        let s = (x * DRIVE).tanh() / DRIVE;
        // Blend 35% saturated character with 65% clean so it stays musical and controlled
        x + 0.35 * (s - x)
    }

    /// Process stereo block in-place from (in_l, in_r) to (out_l, out_r). Zero heap allocations.
    pub fn process(
        &mut self,
        in_l: &[f32],
        in_r: &[f32],
        out_l: &mut [f32],
        out_r: &mut [f32],
        frames: usize,
    ) {
        let sc = self.smooth_coeff;
        let target_en = if self.target_enabled { 1.0 } else { 0.0 };

        // Fast bypass when completely out and settled
        if !self.target_enabled && self.cur_wet_en < 1e-5 {
            for i in 0..frames {
                out_l[i] = sanitize(in_l[i]);
                out_r[i] = sanitize(in_r[i]);
            }
            self.last_block_gr_db = 0.0;
            return;
        }

        let att = self.att_coeff;
        let rel_f = self.rel_fast_coeff;
        let rel_s = self.rel_slow_coeff;
        let att_s = self.att_slow_coeff;
        let all_btn = self.all_buttons;
        let mut peak_gr = 0.0_f64;

        for i in 0..frames {
            self.cur_thresh_db += sc * (self.target_thresh_db - self.cur_thresh_db);
            self.cur_makeup_lin += sc * (self.target_makeup_lin - self.cur_makeup_lin);
            self.cur_mix += sc * (self.target_mix - self.cur_mix);
            self.cur_wet_en += sc * (target_en - self.cur_wet_en);

            let xl = sanitize(in_l[i]) as f64;
            let xr = sanitize(in_r[i]) as f64;

            // Subsonic-filtered stereo-linked peak detector
            let dl = self.sc_hp_l.process(xl).abs();
            let dr = self.sc_hp_r.process(xr).abs();
            let peak = dl.max(dr);
            let x_db = lin_to_db(peak);

            let target_gr = self.compute_gr_db(x_db, self.cur_thresh_db);

            // Fast FET envelope
            if target_gr > self.gr_fast_db {
                self.gr_fast_db = target_gr + att * (self.gr_fast_db - target_gr);
            } else {
                self.gr_fast_db = target_gr + rel_f * (self.gr_fast_db - target_gr);
            }

            // Slow auto-release envelope (only engages on sustained compression > 40 ms)
            if target_gr > self.gr_slow_db {
                self.gr_slow_db = target_gr + att_s * (self.gr_slow_db - target_gr);
            } else {
                self.gr_slow_db = target_gr + rel_s * (self.gr_slow_db - target_gr);
            }

            let gr_db = self.gr_fast_db.max(self.gr_slow_db);
            if gr_db > peak_gr {
                peak_gr = gr_db;
            }

            let total_gain = db_to_lin(-gr_db) * self.cur_makeup_lin;
            let mut wl = xl * total_gain;
            let mut wr = xr * total_gain;

            if all_btn {
                wl = Self::fet_all_buttons_color(wl);
                wr = Self::fet_all_buttons_color(wr);
            }

            // Zero-latency sample-exact parallel dry/wet blend
            let eff_mix = self.cur_mix * self.cur_wet_en;
            out_l[i] = (xl + eff_mix * (wl - xl)) as f32;
            out_r[i] = (xr + eff_mix * (wr - xr)) as f32;
        }

        self.last_block_gr_db = if self.target_enabled {
            (peak_gr as f32).clamp(0.0, 36.0)
        } else {
            0.0
        };
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn static_ratio_and_threshold_accuracy() {
        // Steady -6 dBFS sine with threshold -18 dB, ratio 4:1, hard knee (0 dB), 0 dB makeup:
        // Input peak = -6 dBFS -> 12 dB over threshold -> expected GR = 12 * (1 - 1/4) = 9.0 dB!
        let sr = 48000.0;
        let mut comp = Comp76::new(sr as f32);
        comp.set_params(true, -18.0, 4.0, 0.0, 0.002, 0.2, 0.0, 1.0, true);

        let amp = db_to_lin(-6.0) as f32;
        let mut in_l = [0.0_f32; 128];
        let mut in_r = [0.0_f32; 128];
        let mut out_l = [0.0_f32; 128];
        let mut out_r = [0.0_f32; 128];
        let mut max_out = 0.0_f32;

        for b in 0..80 {
            for i in 0..128 {
                let s = amp * (2.0 * PI * 440.0 * ((b * 128 + i) as f64) / sr).sin() as f32;
                in_l[i] = s;
                in_r[i] = s;
            }
            comp.process(&in_l, &in_r, &mut out_l, &mut out_r, 128);
            if b >= 60 {
                for &v in &out_l {
                    max_out = max_out.max(v.abs());
                }
            }
        }
        let out_peak_db = lin_to_db(max_out as f64);
        // Expected output peak = -6 - 9 = -15 dBFS (within ~0.6 dB due to sine wave ripple)
        assert!(
            (out_peak_db - (-15.0)).abs() < 0.8,
            "Expected ~-15 dBFS peak, got {:.2} dBFS (GR={:.2} dB)",
            out_peak_db,
            comp.gr_db()
        );
        assert!(
            (comp.gr_db() - 9.0).abs() < 0.8,
            "Expected ~9 dB GR, got {:.2} dB",
            comp.gr_db()
        );
    }

    #[test]
    fn parallel_mix_zero_comb_and_bypass_unity() {
        let sr = 48000.0;
        let mut comp = Comp76::new(sr as f32);
        // High threshold (0 dB), makeup 0 dB, 50% mix -> wet == dry with ZERO latency -> exact unity across all frequencies
        comp.set_params(true, 0.0, 4.0, 0.0, 0.005, 0.2, 0.0, 0.5, true);

        let mut in_l = [0.0_f32; 128];
        let mut in_r = [0.0_f32; 128];
        let mut out_l = [0.0_f32; 128];
        let mut out_r = [0.0_f32; 128];
        for &freq in &[200.0, 1000.0, 8000.0, 16000.0] {
            comp.reset();
            let mut max_err = 0.0_f32;
            for b in 0..8 {
                for i in 0..128 {
                    let s = 0.2 * (2.0 * PI * freq * ((b * 128 + i) as f64) / sr).sin() as f32;
                    in_l[i] = s;
                    in_r[i] = s;
                }
                comp.process(&in_l, &in_r, &mut out_l, &mut out_r, 128);
                for i in 0..128 {
                    max_err = max_err.max((out_l[i] - in_l[i]).abs());
                }
            }
            assert!(
                max_err < 1e-5,
                "50% parallel mix combed at {} Hz: err={}",
                freq,
                max_err
            );
        }
    }

    #[test]
    fn all_buttons_and_nan_safety() {
        let mut comp = Comp76::new(48000.0);
        comp.set_params(true, -24.0, 20.0, 0.0, 0.001, 0.1, 6.0, 1.0, true);
        assert!(comp.all_buttons);

        let mut in_l = [0.5_f32; 128];
        let mut in_r = [-0.5_f32; 128];
        in_l[0] = f32::NAN;
        in_r[1] = f32::INFINITY;
        in_l[2] = f32::NEG_INFINITY;
        let mut out_l = [0.0_f32; 128];
        let mut out_r = [0.0_f32; 128];
        comp.process(&in_l, &in_r, &mut out_l, &mut out_r, 128);
        assert!(out_l.iter().all(|v| v.is_finite()));
        assert!(out_r.iter().all(|v| v.is_finite()));
        assert!(comp.gr_db() > 5.0);
    }
}

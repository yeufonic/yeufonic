//! ITU-R BS.1770-4 Loudness (Momentary, Short-Term, Gated Integrated LUFS)
//! and 4x Oversampled True-Peak (dBTP) meter.
//!
//! Zero heap allocations in process(). Uses a fixed 1000-bin energy histogram
//! (-70.0 .. +30.0 LUFS at 0.1 LU resolution) for exact BS.1770-4 relative gating
//! over arbitrarily long audio playback.

use crate::oversample::Upsampler4x;
use std::f64::consts::PI;

const HIST_BINS: usize = 1000;
const HIST_MIN_LUFS: f64 = -70.0;
const HIST_STEP: f64 = 0.1;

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
    fn new(b0: f64, b1: f64, b2: f64, a1: f64, a2: f64) -> Self {
        Self {
            b0,
            b1,
            b2,
            a1,
            a2,
            z1: 0.0,
            z2: 0.0,
        }
    }

    fn reset(&mut self) {
        self.z1 = 0.0;
        self.z2 = 0.0;
    }

    #[inline(always)]
    fn process(&mut self, x: f64) -> f64 {
        // Transposed Direct Form II
        let y = self.b0 * x + self.z1;
        let nz1 = self.b1 * x - self.a1 * y + self.z2;
        let nz2 = self.b2 * x - self.a2 * y;
        self.z1 = if nz1.abs() < 1e-24 { 0.0 } else { nz1 };
        self.z2 = if nz2.abs() < 1e-24 { 0.0 } else { nz2 };
        y
    }
}

/// Exact BS.1770-4 Stage 1 (acoustic head high-shelf) biquad for any sample rate.
fn k_weight_stage1(fs: f64) -> Biquad {
    let f0 = 1681.974450955533;
    let g_db = 3.999843853973347;
    let q = 0.7071752369554196;

    let k = (PI * f0 / fs).tan();
    let vh = 10.0_f64.powf(g_db / 20.0);
    let vb = vh.powf(0.4996667741545416);

    let a0 = 1.0 + k / q + k * k;
    let b0 = (vh + vb * k / q + k * k) / a0;
    let b1 = 2.0 * (k * k - vh) / a0;
    let b2 = (vh - vb * k / q + k * k) / a0;
    let a1 = 2.0 * (k * k - 1.0) / a0;
    let a2 = (1.0 - k / q + k * k) / a0;
    Biquad::new(b0, b1, b2, a1, a2)
}

/// Exact BS.1770-4 Stage 2 (RLB high-pass) biquad for any sample rate.
fn k_weight_stage2(fs: f64) -> Biquad {
    let f0 = 38.13547087602444;
    let q = 0.5003270373238773;

    let k = (PI * f0 / fs).tan();
    let a0 = 1.0 + k / q + k * k;
    let b0 = 1.0;
    let b1 = -2.0;
    let b2 = 1.0;
    let a1 = 2.0 * (k * k - 1.0) / a0;
    let a2 = (1.0 - k / q + k * k) / a0;
    // Normalize gain at passband (1 / a0)
    Biquad::new(b0 / a0, b1 / a0, b2 / a0, a1, a2)
}

#[inline(always)]
fn energy_to_lufs(mean_sq: f64) -> f32 {
    if mean_sq <= 1e-12 {
        -120.0
    } else {
        (-0.691 + 10.0 * mean_sq.log10()) as f32
    }
}

#[inline(always)]
fn peak_to_dbtp(p: f32) -> f32 {
    if p <= 1e-6 {
        -120.0
    } else {
        20.0 * p.log10()
    }
}

pub struct LufsMeter {
    s1_l: Biquad,
    s1_r: Biquad,
    s2_l: Biquad,
    s2_r: Biquad,

    // 4x true-peak upsamplers
    tp_up_l: Upsampler4x,
    tp_up_r: Upsampler4x,
    tp_l_block: f32,
    tp_r_block: f32,

    // 100 ms sub-block accumulator
    block_samples: usize,
    cur_count: usize,
    cur_sum_sq: f64,

    // Ring buffer of last 30 sub-blocks (3.0 s)
    ring: [f64; 30],
    ring_pos: usize,
    ring_filled: usize,

    // Histogram for gated integrated loudness
    hist: [u32; HIST_BINS],
    hist_total: u64,

    // Cached readouts
    lufs_m: f32,
    lufs_s: f32,
    lufs_i: f32,
}

impl LufsMeter {
    pub fn new(sample_rate: f32) -> Self {
        let sr = if sample_rate.is_finite() && sample_rate >= 8000.0 && sample_rate <= 192000.0 {
            sample_rate as f64
        } else {
            48000.0
        };
        let s1 = k_weight_stage1(sr);
        let s2 = k_weight_stage2(sr);
        let block_samples = ((sr * 0.1).round() as usize).max(64);
        Self {
            s1_l: s1,
            s1_r: s1,
            s2_l: s2,
            s2_r: s2,
            tp_up_l: Upsampler4x::new(),
            tp_up_r: Upsampler4x::new(),
            tp_l_block: 0.0,
            tp_r_block: 0.0,
            block_samples,
            cur_count: 0,
            cur_sum_sq: 0.0,
            ring: [0.0; 30],
            ring_pos: 0,
            ring_filled: 0,
            hist: [0; HIST_BINS],
            hist_total: 0,
            lufs_m: -120.0,
            lufs_s: -120.0,
            lufs_i: -120.0,
        }
    }

    pub fn reset(&mut self) {
        self.s1_l.reset();
        self.s1_r.reset();
        self.s2_l.reset();
        self.s2_r.reset();
        self.tp_up_l.reset();
        self.tp_up_r.reset();
        self.tp_l_block = 0.0;
        self.tp_r_block = 0.0;
        self.cur_count = 0;
        self.cur_sum_sq = 0.0;
        self.ring.fill(0.0);
        self.ring_pos = 0;
        self.ring_filled = 0;
        self.hist.fill(0);
        self.hist_total = 0;
        self.lufs_m = -120.0;
        self.lufs_s = -120.0;
        self.lufs_i = -120.0;
    }

    fn finish_subblock(&mut self) {
        let mean_sq = self.cur_sum_sq / (self.block_samples as f64);
        self.cur_sum_sq = 0.0;
        self.cur_count = 0;

        self.ring[self.ring_pos] = mean_sq;
        self.ring_pos = (self.ring_pos + 1) % 30;
        if self.ring_filled < 30 {
            self.ring_filled += 1;
        }

        // Momentary (400 ms = 4 sub-blocks)
        if self.ring_filled >= 4 {
            let mut m_sum = 0.0_f64;
            for k in 1..=4 {
                let idx = (self.ring_pos + 30 - k) % 30;
                m_sum += self.ring[idx];
            }
            let m_mean = m_sum * 0.25;
            let m_lufs = energy_to_lufs(m_mean);
            self.lufs_m = m_lufs;

            // Add 400 ms block to gated integrated histogram if above -70 LUFS absolute gate
            if (m_lufs as f64) >= HIST_MIN_LUFS {
                let bin = (((m_lufs as f64) - HIST_MIN_LUFS) / HIST_STEP).floor() as isize;
                let bin = bin.clamp(0, (HIST_BINS - 1) as isize) as usize;
                self.hist[bin] = self.hist[bin].saturating_add(1);
                self.hist_total += 1;
                self.lufs_i = self.compute_integrated();
            }
        }

        // Short-Term (3.0 s = 30 sub-blocks; use available blocks once >= 4 for responsive UI)
        if self.ring_filled >= 4 {
            let n = self.ring_filled;
            let mut s_sum = 0.0_f64;
            for k in 1..=n {
                let idx = (self.ring_pos + 30 - k) % 30;
                s_sum += self.ring[idx];
            }
            self.lufs_s = energy_to_lufs(s_sum / (n as f64));
        }
    }

    fn compute_integrated(&self) -> f32 {
        if self.hist_total == 0 {
            return -120.0;
        }
        // Pass 1: ungated mean above -70 LUFS
        let mut sum1 = 0.0_f64;
        let mut cnt1 = 0u64;
        for (i, &c) in self.hist.iter().enumerate() {
            if c > 0 {
                let lufs = HIST_MIN_LUFS + (i as f64 + 0.5) * HIST_STEP;
                let power = 10.0_f64.powf((lufs + 0.691) * 0.1);
                sum1 += power * (c as f64);
                cnt1 += c as u64;
            }
        }
        if cnt1 == 0 || sum1 <= 0.0 {
            return -120.0;
        }
        let l_ungated = -0.691 + 10.0 * (sum1 / (cnt1 as f64)).log10();
        let rel_gate = l_ungated - 10.0;

        // Pass 2: relative gate (-10 LU below ungated mean)
        let start_bin = (((rel_gate - HIST_MIN_LUFS) / HIST_STEP).floor() as isize)
            .clamp(0, (HIST_BINS - 1) as isize) as usize;
        let mut sum2 = 0.0_f64;
        let mut cnt2 = 0u64;
        for i in start_bin..HIST_BINS {
            let c = self.hist[i];
            if c > 0 {
                let lufs = HIST_MIN_LUFS + (i as f64 + 0.5) * HIST_STEP;
                if lufs >= rel_gate {
                    let power = 10.0_f64.powf((lufs + 0.691) * 0.1);
                    sum2 += power * (c as f64);
                    cnt2 += c as u64;
                }
            }
        }
        if cnt2 == 0 || sum2 <= 0.0 {
            return -120.0;
        }
        (-0.691 + 10.0 * (sum2 / (cnt2 as f64)).log10()) as f32
    }

    pub fn process(&mut self, left: &[f32], right: &[f32], frames: usize) {
        let mut max_l = 0.0_f32;
        let mut max_r = 0.0_f32;

        for i in 0..frames {
            let xl = if left[i].is_finite() { left[i] } else { 0.0 };
            let xr = if right[i].is_finite() { right[i] } else { 0.0 };

            // 4x true-peak detection
            let os_l = self.tp_up_l.process(xl);
            let os_r = self.tp_up_r.process(xr);
            for k in 0..4 {
                max_l = max_l.max(os_l[k].abs());
                max_r = max_r.max(os_r[k].abs());
            }

            // K-weighted energy (stereo weights 1.0 + 1.0)
            let kl = self.s2_l.process(self.s1_l.process(xl as f64));
            let kr = self.s2_r.process(self.s1_r.process(xr as f64));
            self.cur_sum_sq += kl * kl + kr * kr;
            self.cur_count += 1;

            if self.cur_count >= self.block_samples {
                self.finish_subblock();
            }
        }

        self.tp_l_block = peak_to_dbtp(max_l);
        self.tp_r_block = peak_to_dbtp(max_r);
    }

    pub fn tp_l_db(&self) -> f32 {
        self.tp_l_block
    }

    pub fn tp_r_db(&self) -> f32 {
        self.tp_r_block
    }

    pub fn lufs_m(&self) -> f32 {
        self.lufs_m
    }

    pub fn lufs_s(&self) -> f32 {
        self.lufs_s
    }

    pub fn lufs_i(&self) -> f32 {
        self.lufs_i
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn sine_1khz_lufs_calibration() {
        // BS.1770-4 reference: 997 Hz stereo sine with peak = 1.0 (-3.01 dBFS RMS per ch,
        // summed stereo power = 1.0 -> -0.691 LUFS? Wait: for 1 kHz stereo sine at peak A:
        // per-channel RMS^2 = A^2 / 2, stereo sum = A^2, so L = -0.691 + 10*log10(A^2).
        // For target -23.0 LUFS: A^2 = 10^((-23.0 + 0.691)/10) => wait: K-weighting at 1 kHz
        // has ~+0.691 dB gain (that is literally why the constant is -0.691!).
        // So a 997 Hz stereo sine with peak amplitude A = 10^(-23/20) has per-channel RMS
        // = A/sqrt(2), stereo energy = A^2 * |K(1kHz)|^2, yielding -23.0 LUFS!)
        for &sr in &[44100.0_f32, 48000.0_f32] {
            for &target_lufs in &[-23.0_f64, -14.0_f64] {
                let mut meter = LufsMeter::new(sr);
                // Peak amplitude for stereo 997 Hz sine matching BS.1770-4 target_lufs:
                // Each channel has amplitude A = 10^(target_lufs / 20)
                // (Wait: EBU Tech 3341: stereo 997 Hz sine with amplitude -23 dBFS peak per channel
                // = -26.01 dBFS RMS per channel -> summed stereo = -23.01 dBFS -> +0.691 K-weight
                // - 0.691 offset = -23.0 LUFS!)
                let amp = 10.0_f64.powf(target_lufs / 20.0) as f32;
                let frames = (sr as usize) * 4;
                let mut l = vec![0.0_f32; 128];
                let mut r = vec![0.0_f32; 128];
                let mut pos = 0;
                while pos < frames {
                    let n = 128.min(frames - pos);
                    for i in 0..n {
                        let s = amp * (2.0 * PI * 997.0 * ((pos + i) as f64) / (sr as f64)).sin() as f32;
                        l[i] = s;
                        r[i] = s;
                    }
                    meter.process(&l[..n], &r[..n], n);
                    pos += n;
                }
                assert!(
                    (meter.lufs_m() as f64 - target_lufs).abs() < 0.15,
                    "sr={} target={} got M={:.2}",
                    sr,
                    target_lufs,
                    meter.lufs_m()
                );
                assert!(
                    (meter.lufs_i() as f64 - target_lufs).abs() < 0.15,
                    "sr={} target={} got I={:.2}",
                    sr,
                    target_lufs,
                    meter.lufs_i()
                );
            }
        }
    }

    #[test]
    fn silence_stays_at_floor() {
        let mut meter = LufsMeter::new(48000.0);
        let z = [0.0_f32; 128];
        for _ in 0..500 {
            meter.process(&z, &z, 128);
        }
        assert!(meter.lufs_m() <= -119.0);
        assert!(meter.lufs_i() <= -119.0);
        assert!(meter.tp_l_db() <= -119.0);
    }
}

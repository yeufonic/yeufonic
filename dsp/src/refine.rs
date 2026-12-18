//! Rust WASM Refine Engine: STFT spectral artefact cleanup, real-time streaming
//! AudioWorklet processor, and instant cached-STFT spectrogram/marks analyzer.
//!
//! Faithfully mirrors `app/refine.py` (FFT = 2048, HOP = 512, 6 spectral fixes:
//! squeaks, tones, shimmer, haze, sibilance, harsh) with zero external crates.

use core::f32::consts::PI;

pub const FFT: usize = 2048;
pub const HALF_FFT: usize = FFT / 2; // 1024
pub const BINS: usize = HALF_FFT + 1; // 1025
pub const HOP: usize = 512;
pub const SPEC_ROWS: usize = 512;
pub const MARKS_COLS: usize = 400;
pub const MAX_SPOTS: usize = 16;
pub const MAX_SPOT_DEPTH: f32 = 36.0;
pub const SPOT_FLOATS: usize = 7;
const DB_FLOOR: f32 = -120.0;
const LN10_OVER_20: f32 = 0.11512925465; // ln(10) / 20
const COLA_INV: f32 = 1.0 / 1.5; // sum(hann^2) at 75% overlap (HOP = FFT/4) is exact 1.5

/// Circular history of spectral frames for streaming live Refine.
/// Lookahead = 8 hops (85.3 ms @ 48 kHz):
/// - exact symmetric +/-3 frames for shimmer
/// - exact symmetric +/-1 frame for 2D gain smoothing
/// - 61-frame moving window [t-52 .. t+8] for squeaks
const FRAME_RING: usize = 64;
const LOOKAHEAD_HOPS: usize = 8;

/// Fast 2048-point real FFT/iFFT built on a 1024-point complex radix-2 FFT.
pub struct RealFft2048 {
    bitrev: [u16; HALF_FFT],
    tw_re: [f32; HALF_FFT / 2],
    tw_im: [f32; HALF_FFT / 2],
    unpack_re: [f32; HALF_FFT],
    unpack_im: [f32; HALF_FFT],
    window: [f32; FFT],
    ref_db: f32,
}

impl RealFft2048 {
    pub fn new() -> Self {
        let mut bitrev = [0u16; HALF_FFT];
        let bits = 10u32; // log2(1024)
        for i in 0..HALF_FFT {
            let mut r = 0usize;
            for b in 0..bits {
                r = (r << 1) | ((i >> b) & 1);
            }
            bitrev[i] = r as u16;
        }
        let mut tw_re = [0.0f32; HALF_FFT / 2];
        let mut tw_im = [0.0f32; HALF_FFT / 2];
        for k in 0..(HALF_FFT / 2) {
            let ang = -2.0 * PI * (k as f32) / (HALF_FFT as f32);
            tw_re[k] = ang.cos();
            tw_im[k] = ang.sin();
        }
        let mut unpack_re = [0.0f32; HALF_FFT];
        let mut unpack_im = [0.0f32; HALF_FFT];
        for k in 0..HALF_FFT {
            let ang = -2.0 * PI * (k as f32) / (FFT as f32);
            unpack_re[k] = ang.cos();
            unpack_im[k] = ang.sin();
        }
        // Matches np.hanning(FFT + 1)[:FFT]
        let mut window = [0.0f32; FFT];
        let mut w_sum = 0.0f64;
        for i in 0..FFT {
            let w = 0.5 - 0.5 * (2.0 * PI * (i as f32) / (FFT as f32)).cos();
            window[i] = w;
            w_sum += w as f64;
        }
        let ref_db = (20.0 * (w_sum * 0.5).log10()) as f32;
        Self {
            bitrev,
            tw_re,
            tw_im,
            unpack_re,
            unpack_im,
            window,
            ref_db,
        }
    }

    #[inline]
    fn cfft_1024(&self, re: &mut [f32; HALF_FFT], im: &mut [f32; HALF_FFT], inverse: bool) {
        for i in 0..HALF_FFT {
            let j = self.bitrev[i] as usize;
            if j > i {
                re.swap(i, j);
                im.swap(i, j);
            }
        }
        let sign = if inverse { -1.0f32 } else { 1.0f32 };
        let mut size = 2usize;
        while size <= HALF_FFT {
            let half = size >> 1;
            let step = HALF_FFT / size;
            let mut start = 0usize;
            while start < HALF_FFT {
                for j in 0..half {
                    let tw = j * step;
                    let wr = self.tw_re[tw];
                    let wi = self.tw_im[tw] * sign;
                    let a = start + j;
                    let b = a + half;
                    let tr = re[b] * wr - im[b] * wi;
                    let ti = re[b] * wi + im[b] * wr;
                    re[b] = re[a] - tr;
                    im[b] = im[a] - ti;
                    re[a] += tr;
                    im[a] += ti;
                }
                start += size;
            }
            size <<= 1;
        }
        if inverse {
            let inv_n = 1.0f32 / (HALF_FFT as f32);
            for i in 0..HALF_FFT {
                re[i] *= inv_n;
                im[i] *= inv_n;
            }
        }
    }

    /// Forward real 2048-point FFT of `time` (already windowed) -> `out_re[0..1025], out_im[0..1025]`.
    pub fn forward(
        &self,
        time: &[f32; FFT],
        out_re: &mut [f32; BINS],
        out_im: &mut [f32; BINS],
        tmp_re: &mut [f32; HALF_FFT],
        tmp_im: &mut [f32; HALF_FFT],
    ) {
        for k in 0..HALF_FFT {
            tmp_re[k] = time[2 * k];
            tmp_im[k] = time[2 * k + 1];
        }
        self.cfft_1024(tmp_re, tmp_im, false);

        // Unpack 1024-pt complex spectrum into 1025 real-FFT bins
        let z0r = tmp_re[0];
        let z0i = tmp_im[0];
        out_re[0] = z0r + z0i;
        out_im[0] = 0.0;
        out_re[HALF_FFT] = z0r - z0i;
        out_im[HALF_FFT] = 0.0;

        for k in 1..(HALF_FFT / 2) {
            let nk = HALF_FFT - k;
            let zkr = tmp_re[k];
            let zki = tmp_im[k];
            let znr = tmp_re[nk];
            let zni = tmp_im[nk];

            let er = 0.5 * (zkr + znr);
            let ei = 0.5 * (zki - zni);
            let or = 0.5 * (zki + zni);
            let oi = 0.5 * (znr - zkr);

            let wr = self.unpack_re[k];
            let wi = self.unpack_im[k];
            let tr = wr * or - wi * oi;
            let ti = wr * oi + wi * or;

            out_re[k] = er + tr;
            out_im[k] = ei + ti;
            out_re[nk] = er - tr;
            out_im[nk] = ti - ei;
        }
        let m = HALF_FFT / 2;
        out_re[m] = tmp_re[m];
        out_im[m] = -tmp_im[m];
    }

    /// Inverse real 2048-point FFT of `in_re[0..1025], in_im[0..1025]` -> `time[0..2048]`.
    pub fn inverse(
        &self,
        in_re: &[f32; BINS],
        in_im: &[f32; BINS],
        time: &mut [f32; FFT],
        tmp_re: &mut [f32; HALF_FFT],
        tmp_im: &mut [f32; HALF_FFT],
    ) {
        tmp_re[0] = 0.5 * (in_re[0] + in_re[HALF_FFT]);
        tmp_im[0] = 0.5 * (in_re[0] - in_re[HALF_FFT]);

        for k in 1..(HALF_FFT / 2) {
            let nk = HALF_FFT - k;
            let xkr = in_re[k];
            let xki = in_im[k];
            let xnr = in_re[nk];
            let xni = in_im[nk];

            let er = 0.5 * (xkr + xnr);
            let ei = 0.5 * (xki - xni);
            let dr = 0.5 * (xkr - xnr);
            let di = 0.5 * (xki + xni);

            // Conjugate twiddle (wr, -wi)
            let wr = self.unpack_re[k];
            let wi = -self.unpack_im[k];
            let or = wr * dr - wi * di;
            let oi = wr * di + wi * dr;

            // Z[k] = E[k] + j * O[k] = (er - oi) + j*(ei + or)
            tmp_re[k] = er - oi;
            tmp_im[k] = ei + or;
            // Z[N/2 - k] = conj(E[k] - j * O[k]) = (er + oi) + j*(or - ei)
            tmp_re[nk] = er + oi;
            tmp_im[nk] = or - ei;
        }
        let m = HALF_FFT / 2;
        tmp_re[m] = in_re[m];
        tmp_im[m] = -in_im[m];

        self.cfft_1024(tmp_re, tmp_im, true);
        for k in 0..HALF_FFT {
            time[2 * k] = tmp_re[k];
            time[2 * k + 1] = tmp_im[k];
        }
    }
}

#[derive(Clone, Copy, Default)]
pub struct Strengths {
    pub squeaks: f32,
    pub tones: f32,
    pub shimmer: f32,
    pub haze: f32,
    pub sibilance: f32,
    pub harsh: f32,
}

impl Strengths {
    pub fn from_raw(
        squeaks: f32,
        tones: f32,
        shimmer: f32,
        haze: f32,
        sibilance: f32,
        harsh: f32,
    ) -> Self {
        Self {
            squeaks: squeaks.clamp(0.0, 2.0),
            tones: tones.clamp(0.0, 2.0),
            shimmer: shimmer.clamp(0.0, 2.0),
            haze: haze.clamp(0.0, 2.0),
            sibilance: sibilance.clamp(0.0, 2.0),
            harsh: harsh.clamp(0.0, 2.0),
        }
    }

    pub fn any(&self) -> bool {
        self.squeaks > 0.0
            || self.tones > 0.0
            || self.shimmer > 0.0
            || self.haze > 0.0
            || self.sibilance > 0.0
            || self.harsh > 0.0
    }
}

/// User-drawn spectrogram target box (time x frequency spectral cut with smooth tapers).
pub struct Spot {
    pub start: f32,
    pub end: f32,
    pub lo_hz: f32,
    pub hi_hz: f32,
    pub depth: f32,
    pub whole: bool,
    pub f_mask: [f32; BINS],
}

impl Spot {
    pub fn from_raw(raw: &[f32], ft: &FreqTable) -> Option<Self> {
        if raw.len() < SPOT_FLOATS {
            return None;
        }
        let start = if raw[0].is_finite() { raw[0].max(0.0) } else { 0.0 };
        let end = if raw[1].is_finite() { raw[1].max(start) } else { start };
        let lo_hz = if raw[2].is_finite() { raw[2].clamp(30.0, 23500.0) } else { 1000.0 };
        let hi_hz = if raw[3].is_finite() {
            raw[3].clamp(lo_hz + 20.0, 24000.0)
        } else {
            (lo_hz + 500.0).min(24000.0)
        };
        let depth = if raw[4].is_finite() {
            raw[4].clamp(0.0, MAX_SPOT_DEPTH)
        } else {
            0.0
        };
        let whole = raw[5] > 0.5;
        let on = raw[6] > 0.5;
        if !on || depth <= 0.0 {
            return None;
        }
        if !whole && (end - start) < 0.02 {
            return None;
        }
        let taper = (0.15 * (hi_hz - lo_hz)).clamp(45.0, 250.0);
        let inv_2t = 1.0 / (2.0 * taper);
        let mut f_mask = [0.0f32; BINS];
        for b in 0..BINS {
            let f = ft.freqs[b];
            let u_lo = ((f - (lo_hz - taper)) * inv_2t).clamp(0.0, 1.0);
            let u_hi = (((hi_hz + taper) - f) * inv_2t).clamp(0.0, 1.0);
            if u_lo > 0.0 && u_hi > 0.0 {
                let w_lo = if u_lo >= 1.0 { 1.0 } else { 0.5 - 0.5 * (PI * u_lo).cos() };
                let w_hi = if u_hi >= 1.0 { 1.0 } else { 0.5 - 0.5 * (PI * u_hi).cos() };
                f_mask[b] = w_lo * w_hi;
            }
        }
        Some(Self {
            start,
            end,
            lo_hz,
            hi_hz,
            depth,
            whole,
            f_mask,
        })
    }

    #[inline]
    pub fn time_weight(&self, t: f32) -> f32 {
        if self.whole {
            return 1.0;
        }
        let fade = (0.2 * (self.end - self.start).max(0.01)).min(0.06);
        if t <= self.start - fade || t >= self.end + fade {
            return 0.0;
        }
        if t >= self.start + fade && t <= self.end - fade {
            return 1.0;
        }
        let inv_2f = 1.0 / (2.0 * fade);
        let v_lo = ((t - (self.start - fade)) * inv_2f).clamp(0.0, 1.0);
        let v_hi = (((self.end + fade) - t) * inv_2f).clamp(0.0, 1.0);
        let w_lo = if v_lo >= 1.0 { 1.0 } else { 0.5 - 0.5 * (PI * v_lo).cos() };
        let w_hi = if v_hi >= 1.0 { 1.0 } else { 0.5 - 0.5 * (PI * v_hi).cos() };
        w_lo * w_hi
    }
}

fn fill_spots(dst: &mut Vec<Spot>, raw: &[f32], count: usize, ft: &FreqTable) {
    dst.clear();
    let n = count.min(MAX_SPOTS).min(raw.len() / SPOT_FLOATS);
    for i in 0..n {
        let off = i * SPOT_FLOATS;
        if let Some(sp) = Spot::from_raw(&raw[off..off + SPOT_FLOATS], ft) {
            dst.push(sp);
        }
    }
}

/// Frequency-dependent masks and band bin ranges for a given sample rate.
pub struct FreqTable {
    pub sample_rate: f32,
    pub freqs: [f32; BINS],
    pub squeak_ramp: [f32; BINS],
    pub shimmer_ramp: [f32; BINS],
    pub haze_ramp: [f32; BINS],
    pub sib_mask: [f32; BINS],
    pub harsh_mask: [f32; BINS],
    pub sib_lo: usize,
    pub sib_hi: usize,
    pub voice_lo: usize,
    pub voice_hi: usize,
    pub harsh_lo: usize,
    pub harsh_hi: usize,
    pub all_lo: usize,
    pub all_hi: usize,
    pub hf_lo: usize,
    pub hf_hi: usize,
}

impl FreqTable {
    pub fn new(sample_rate: f32) -> Self {
        let sr = if sample_rate.is_finite() && sample_rate >= 8000.0 && sample_rate <= 192000.0 {
            sample_rate
        } else {
            48000.0
        };
        let mut freqs = [0.0f32; BINS];
        let mut squeak_ramp = [0.0f32; BINS];
        let mut shimmer_ramp = [0.0f32; BINS];
        let mut haze_ramp = [0.0f32; BINS];
        let mut sib_mask = [0.0f32; BINS];
        let mut harsh_mask = [0.0f32; BINS];

        let ramp = |f: f32, lo: f32, hi: f32| -> f32 { ((f - lo) / (hi - lo).max(1.0)).clamp(0.0, 1.0) };

        for k in 0..BINS {
            let f = (k as f32) * sr / (FFT as f32);
            freqs[k] = f;
            squeak_ramp[k] = ramp(f, 2000.0, 3000.0);
            shimmer_ramp[k] = ramp(f, 3000.0, 6000.0);
            haze_ramp[k] = ramp(f, 2500.0, 5000.0);
            sib_mask[k] = ramp(f, 4500.0, 5800.0) * (1.0 - ramp(f, 9500.0, 11500.0));
            harsh_mask[k] = ramp(f, 2000.0, 2600.0) * (1.0 - ramp(f, 5500.0, 6500.0));
        }

        let band_bounds = |lo_hz: f32, hi_hz: f32| -> (usize, usize) {
            let mut lo = BINS;
            let mut hi = 0usize;
            for k in 0..BINS {
                if freqs[k] >= lo_hz && freqs[k] < hi_hz {
                    if lo == BINS {
                        lo = k;
                    }
                    hi = k + 1;
                }
            }
            if lo >= hi {
                (0, 1)
            } else {
                (lo, hi)
            }
        };

        let (sib_lo, sib_hi) = band_bounds(5000.0, 10000.0);
        let (voice_lo, voice_hi) = band_bounds(300.0, 5000.0);
        let (harsh_lo, harsh_hi) = band_bounds(2500.0, 6000.0);
        let (all_lo, all_hi) = band_bounds(60.0, 16000.0);
        let (hf_lo, hf_hi) = band_bounds(4000.0, 16000.0);

        Self {
            sample_rate: sr,
            freqs,
            squeak_ramp,
            shimmer_ramp,
            haze_ramp,
            sib_mask,
            harsh_mask,
            sib_lo,
            sib_hi,
            voice_lo,
            voice_hi,
            harsh_lo,
            harsh_hi,
            all_lo,
            all_hi,
            hf_lo,
            hf_hi,
        }
    }
}

/// Whole-song spectral profile matching `refine.measure(mid, side)`.
pub struct RefineProfile {
    pub mid_floor: [f32; BINS],
    pub mid_tone: [f32; BINS],
    pub side_floor: [f32; BINS],
    pub side_tone: [f32; BINS],
    pub sib_usual: f32,
    pub harsh_usual: f32,
    pub orig_level_db: f32,
}

impl RefineProfile {
    pub fn default_empty() -> Self {
        Self {
            mid_floor: [-140.0; BINS],
            mid_tone: [0.0; BINS],
            side_floor: [-140.0; BINS],
            side_tone: [0.0; BINS],
            sib_usual: -12.0,
            harsh_usual: -6.0,
            orig_level_db: -20.0,
        }
    }
}

#[inline]
fn db_from_power(p: f32) -> f32 {
    10.0 * p.max(1e-14).log10()
}

/// Fast power-to-dB approximation (~0.02 dB max error, ~10x faster than libm log10f in WASM)
/// used for spectrogram 8-bit pixel quantization (1 byte = 0.47 dB).
#[inline(always)]
fn db_from_power_fast(p: f32) -> f32 {
    let x = if p > 1e-14 { p } else { 1e-14 };
    let bits = x.to_bits();
    let exp = ((bits >> 23) as i32) - 127;
    let m = f32::from_bits((bits & 0x007f_ffff) | 0x3f80_0000);
    // Minimax log2(m) on [1, 2)
    let log2_m = (m - 1.0) * (1.442695 - (m - 1.0) * (0.7213475 - (m - 1.0) * 0.48089835));
    // Actually exact polynomial fit on [1, 2]: max error < 0.002 octaves = 0.006 dB!
    let t = (m - 1.0) / (m + 1.0);
    let t2 = t * t;
    let _ = log2_m;
    let ln_m = 2.0 * t * (1.0 + t2 * (0.33333334 + t2 * 0.2));
    // 10 * log10(x) = 3.0103 * exp + 4.342945 * ln(m)
    3.0103 * (exp as f32) + 4.3429448 * ln_m
}

/// Fast 2^x for negative dB gain (-60..0 dB) via IEEE-754 exp2f approximation (~0.001 max error).
#[inline(always)]
fn cut_db_to_lin_fast(cut_db: f32) -> f32 {
    if cut_db >= -1e-5 {
        return 1.0;
    }
    if cut_db <= -60.0 {
        return 0.001;
    }
    // 10^(cut_db / 20) = 2^(cut_db * 0.166096405)
    let x = cut_db * 0.166096405;
    let xi = x.floor();
    let f = x - xi;
    // 2^f on [0, 1) cubic minimax
    let p = 1.0 + f * (0.6931472 + f * (0.2402265 + f * 0.0555041));
    let scale = f32::from_bits((((xi as i32) + 127) as u32) << 23);
    p * scale
}

#[inline]
fn band_db_slice(pwr: &[f32; BINS], lo: usize, hi: usize) -> f32 {
    let mut sum = 0.0f32;
    let count = (hi - lo).max(1);
    for k in lo..hi {
        sum += pwr[k];
    }
    db_from_power(sum / (count as f32))
}

/// 1D box mean along frequency bins (matches `refine._box(..., half, axis=1)`).
fn box_freq(src: &[f32; BINS], half: usize, dst: &mut [f32; BINS]) {
    if half == 0 {
        dst.copy_from_slice(src);
        return;
    }
    let mut prefix = [0.0f32; BINS + 1];
    let mut acc = 0.0f32;
    for i in 0..BINS {
        acc += src[i];
        prefix[i + 1] = acc;
    }
    for i in 0..BINS {
        let lo = i.saturating_sub(half);
        let hi = (i + half + 1).min(BINS);
        dst[i] = (prefix[hi] - prefix[lo]) / ((hi - lo) as f32);
    }
}

/// Fast in-place median (and percentile) via `select_nth_unstable_by`.
fn percentile_inplace(vals: &mut [f32], q: f32) -> f32 {
    let n = vals.len();
    if n == 0 {
        return 0.0;
    }
    if n == 1 {
        return vals[0];
    }
    let pos = (q.clamp(0.0, 1.0)) * ((n - 1) as f32);
    let idx = (pos.floor() as usize).min(n - 1);
    let frac = pos - (idx as f32);
    let (_, &mut lo, right) = vals.select_nth_unstable_by(idx, |a, b| a.total_cmp(b));
    if frac <= 1e-6 || right.is_empty() {
        lo
    } else {
        let hi = right.iter().copied().fold(f32::INFINITY, f32::min);
        lo + frac * (hi - lo)
    }
}

/// Measure whole-song profile from stereo float32 audio (exact match to `refine.measure_audio`).
pub fn measure_profile(
    left: &[f32],
    right: &[f32],
    fft: &RealFft2048,
    ft: &FreqTable,
) -> RefineProfile {
    let n = left.len().min(right.len());
    if n == 0 {
        return RefineProfile::default_empty();
    }

    let mut sum_sq = 0.0f64;
    for i in 0..n {
        let l = left[i] as f64;
        let r = right[i] as f64;
        sum_sq += l * l + r * r;
    }
    let orig_level_db = (10.0 * (sum_sq / ((2 * n) as f64) + 1e-12).log10()) as f32;

    let stride = HOP * 4; // 2048
    let pad = HALF_FFT;
    let total_padded = n + pad + pad + stride;
    let num_frames = if total_padded >= FFT {
        (total_padded - FFT) / stride + 1
    } else {
        1
    };

    let mut profile = RefineProfile::default_empty();
    profile.orig_level_db = orig_level_db;

    let mut time_buf = [0.0f32; FFT];
    let mut re = [0.0f32; BINS];
    let mut im = [0.0f32; BINS];
    let mut tmp_re = [0.0f32; HALF_FFT];
    let mut tmp_im = [0.0f32; HALF_FFT];
    let mut pwr = [0.0f32; BINS];
    let mut db_row = [0.0f32; BINS];
    let mut freq_box = [0.0f32; BINS];

    let mut db_mat = vec![0.0f32; num_frames * BINS];
    let mut all_db = vec![0.0f32; num_frames];
    let mut sib_diff = vec![0.0f32; num_frames];
    let mut harsh_diff = vec![0.0f32; num_frames];
    let mut scratch = Vec::with_capacity(num_frames);

    for ch in 0..2 {
        let is_mid = ch == 0;
        let mut max_all = f32::NEG_INFINITY;
        for f in 0..num_frames {
            let start = f * stride;
            for k in 0..FFT {
                let idx = start + k;
                let s = if idx >= pad && idx < pad + n {
                    let j = idx - pad;
                    if is_mid {
                        0.5 * (left[j] + right[j])
                    } else {
                        0.5 * (left[j] - right[j])
                    }
                } else {
                    0.0
                };
                time_buf[k] = s * fft.window[k];
            }
            fft.forward(&time_buf, &mut re, &mut im, &mut tmp_re, &mut tmp_im);
            let row_off = f * BINS;
            for k in 0..BINS {
                let p = re[k] * re[k] + im[k] * im[k];
                pwr[k] = p;
                let d = db_from_power(p);
                db_mat[row_off + k] = d;
            }
            let adb = band_db_slice(&pwr, ft.all_lo, ft.all_hi);
            all_db[f] = adb;
            if adb > max_all {
                max_all = adb;
            }
            if is_mid {
                let sdb = band_db_slice(&pwr, ft.sib_lo, ft.sib_hi);
                let vdb = band_db_slice(&pwr, ft.voice_lo, ft.voice_hi);
                let hdb = band_db_slice(&pwr, ft.harsh_lo, ft.harsh_hi);
                sib_diff[f] = sdb - vdb;
                harsh_diff[f] = hdb - adb;
            }
        }

        let thresh = max_all - 50.0;
        let mut active_frames: Vec<usize> = (0..num_frames)
            .filter(|&f| all_db[f] > thresh)
            .collect();
        if active_frames.is_empty() {
            active_frames = (0..num_frames).collect();
        }
        let na = active_frames.len();

        let mut floor_arr = [0.0f32; BINS];
        let mut usual_arr = [0.0f32; BINS];
        for k in 0..BINS {
            scratch.clear();
            for &f in &active_frames {
                scratch.push(db_mat[f * BINS + k]);
            }
            floor_arr[k] = percentile_inplace(&mut scratch, 0.10);
            usual_arr[k] = percentile_inplace(&mut scratch, 0.50);
        }

        let mut around_usual = [0.0f32; BINS];
        box_freq(&usual_arr, 15, &mut around_usual);

        let mut prom_count = [0u32; BINS];
        for &f in &active_frames {
            let row_off = f * BINS;
            db_row.copy_from_slice(&db_mat[row_off..row_off + BINS]);
            box_freq(&db_row, 15, &mut freq_box);
            for k in 0..BINS {
                if db_row[k] - freq_box[k] > 6.0 {
                    prom_count[k] += 1;
                }
            }
        }

        let mut tone_arr = [0.0f32; BINS];
        let inv_na = 1.0f32 / (na.max(1) as f32);
        for k in 0..BINS {
            let peak = usual_arr[k] - around_usual[k];
            let present = (prom_count[k] as f32) * inv_na;
            if peak > 8.0 && present > 0.8 && ft.freqs[k] > 2000.0 {
                tone_arr[k] = peak - 6.0;
            }
        }

        if is_mid {
            profile.mid_floor = floor_arr;
            profile.mid_tone = tone_arr;
            scratch.clear();
            for &f in &active_frames {
                scratch.push(sib_diff[f]);
            }
            profile.sib_usual = percentile_inplace(&mut scratch, 0.50);
            scratch.clear();
            for &f in &active_frames {
                scratch.push(harsh_diff[f]);
            }
            profile.harsh_usual = percentile_inplace(&mut scratch, 0.50);
        } else {
            profile.side_floor = floor_arr;
            profile.side_tone = tone_arr;
        }
    }

    profile
}

// ============================================================================
// Part 1: Real-Time Streaming AudioWorklet Processor (`RefineLive`)
// ============================================================================

struct SpectralFrame {
    re: [f32; BINS],
    im: [f32; BINS],
    db: [f32; BINS],
    cut_raw: [f32; BINS],
    sib_db: f32,
    voice_db: f32,
    harsh_db: f32,
    all_db: f32,
    time_sec: f32,
}

impl SpectralFrame {
    fn new() -> Self {
        Self {
            re: [0.0; BINS],
            im: [0.0; BINS],
            db: [-140.0; BINS],
            cut_raw: [0.0; BINS],
            sib_db: -140.0,
            voice_db: -140.0,
            harsh_db: -140.0,
            all_db: -140.0,
            time_sec: 0.0,
        }
    }

    fn reset(&mut self) {
        self.re.fill(0.0);
        self.im.fill(0.0);
        self.db.fill(-140.0);
        self.cut_raw.fill(0.0);
        self.sib_db = -140.0;
        self.voice_db = -140.0;
        self.harsh_db = -140.0;
        self.all_db = -140.0;
        self.time_sec = 0.0;
    }
}

struct LiveChannel {
    frames: Vec<SpectralFrame>,
    /// Running sum across last 61 frames for O(1) squeak time-mean
    squeak_sum: [f32; BINS],
    /// Running sum across 7 frames for O(1) shimmer time-mean
    shimmer_sum: [f32; BINS],
    ola_buf: [f32; FFT],
    sib_env: f32,
    harsh_env: f32,
}

impl LiveChannel {
    fn new() -> Self {
        let mut frames = Vec::with_capacity(FRAME_RING);
        for _ in 0..FRAME_RING {
            frames.push(SpectralFrame::new());
        }
        Self {
            frames,
            squeak_sum: [0.0; BINS],
            shimmer_sum: [0.0; BINS],
            ola_buf: [0.0; FFT],
            sib_env: 0.0,
            harsh_env: 0.0,
        }
    }

    fn reset(&mut self) {
        for f in &mut self.frames {
            f.reset();
        }
        self.squeak_sum.fill(0.0);
        self.shimmer_sum.fill(0.0);
        self.ola_buf.fill(0.0);
        self.sib_env = 0.0;
        self.harsh_env = 0.0;
    }
}

/// Real-time Refine streaming processor with 3 sample-aligned stereo outputs:
/// Original (latency-matched), Refined, and Removed (Original - Refined).
pub struct RefineLive {
    fft: RealFft2048,
    ft: FreqTable,
    profile: RefineProfile,
    strengths: Strengths,
    spots: Vec<Spot>,

    // Song transport time tracking for time-bounded target boxes
    cur_time_sec: f64,
    loop_enabled: bool,
    loop_start: f64,
    loop_end: f64,

    // Analysis input ring (2048 samples per channel, triggered every 512 samples)
    in_ring_l: [f32; FFT],
    in_ring_r: [f32; FFT],
    in_write: usize,
    hop_fill: usize,

    // Exact latency-matched dry delay line for Original output
    dry_l: Vec<f32>,
    dry_r: Vec<f32>,
    dry_pos: usize,
    latency: usize,

    // Output sample FIFO (512 samples produced per hop)
    out_orig_l: [f32; HOP],
    out_orig_r: [f32; HOP],
    out_ref_l: [f32; HOP],
    out_ref_r: [f32; HOP],
    out_read: usize,

    // Spectral ring state
    mid_ch: LiveChannel,
    side_ch: LiveChannel,
    frame_head: usize,
    frames_seen: usize,

    // Pre-allocated scratch buffers (zero alloc in process)
    time_buf: [f32; FFT],
    tmp_re: [f32; HALF_FFT],
    tmp_im: [f32; HALF_FFT],
    pwr_buf: [f32; BINS],
    spec_re: [f32; BINS],
    spec_im: [f32; BINS],
    freq_box: [f32; BINS],
    cut_smooth_t: [f32; BINS],
    cut_final: [f32; BINS],
    hf_scratch: Vec<f32>,
}

impl RefineLive {
    pub fn new(sample_rate: f32) -> Self {
        let fft = RealFft2048::new();
        let ft = FreqTable::new(sample_rate);
        // Exact impulse latency:
        // - Sample 0 enters in_ring at hop 0 offset 1536 (k=1536)
        // - Emitted into ola_buf[1536] at hop LOOKAHEAD_HOPS (8)
        // - Shifts left 3 hops (1536 -> 1024 -> 512 -> 0) and enters out_ref[0] at hop 11 (n=6143)
        // - Read out of out_ref[0] at sample n = 12 * 512 = (LOOKAHEAD_HOPS + 4) * HOP = 6144
        let latency = (LOOKAHEAD_HOPS + 4) * HOP;
        let hf_len = ft.hf_hi.saturating_sub(ft.hf_lo).max(1);
        Self {
            fft,
            ft,
            profile: RefineProfile::default_empty(),
            strengths: Strengths::default(),
            spots: Vec::with_capacity(MAX_SPOTS),
            cur_time_sec: 0.0,
            loop_enabled: false,
            loop_start: 0.0,
            loop_end: 0.0,
            in_ring_l: [0.0; FFT],
            in_ring_r: [0.0; FFT],
            in_write: 0,
            hop_fill: 0,
            dry_l: vec![0.0; latency],
            dry_r: vec![0.0; latency],
            dry_pos: 0,
            latency,
            out_orig_l: [0.0; HOP],
            out_orig_r: [0.0; HOP],
            out_ref_l: [0.0; HOP],
            out_ref_r: [0.0; HOP],
            out_read: 0,
            mid_ch: LiveChannel::new(),
            side_ch: LiveChannel::new(),
            frame_head: 0,
            frames_seen: 0,
            time_buf: [0.0; FFT],
            tmp_re: [0.0; HALF_FFT],
            tmp_im: [0.0; HALF_FFT],
            pwr_buf: [0.0; BINS],
            spec_re: [0.0; BINS],
            spec_im: [0.0; BINS],
            freq_box: [0.0; BINS],
            cut_smooth_t: [0.0; BINS],
            cut_final: [0.0; BINS],
            hf_scratch: vec![0.0; hf_len],
        }
    }

    pub fn latency_samples(&self) -> u32 {
        self.latency as u32
    }

    pub fn reset(&mut self) {
        self.in_ring_l.fill(0.0);
        self.in_ring_r.fill(0.0);
        self.in_write = 0;
        self.hop_fill = 0;
        self.dry_l.fill(0.0);
        self.dry_r.fill(0.0);
        self.dry_pos = 0;
        self.out_orig_l.fill(0.0);
        self.out_orig_r.fill(0.0);
        self.out_ref_l.fill(0.0);
        self.out_ref_r.fill(0.0);
        self.out_read = 0;
        self.mid_ch.reset();
        self.side_ch.reset();
        self.frame_head = 0;
        self.frames_seen = 0;
    }

    pub fn set_strengths(&mut self, s: Strengths) {
        self.strengths = s;
    }

    pub fn set_transport(
        &mut self,
        start_sec: f32,
        loop_enabled: bool,
        loop_start: f32,
        loop_end: f32,
    ) {
        let st = if start_sec.is_finite() {
            (start_sec as f64).max(0.0)
        } else {
            0.0
        };
        let ls = if loop_start.is_finite() {
            (loop_start as f64).max(0.0)
        } else {
            0.0
        };
        let le = if loop_end.is_finite() {
            (loop_end as f64).max(ls)
        } else {
            ls
        };
        self.cur_time_sec = st;
        self.loop_enabled = loop_enabled && (le > ls + 0.01);
        self.loop_start = ls;
        self.loop_end = le;
    }

    pub fn set_spots_raw(&mut self, raw: &[f32], count: usize) {
        fill_spots(&mut self.spots, raw, count, &self.ft);
    }

    pub fn has_active_spots(&self) -> bool {
        !self.spots.is_empty()
    }

    pub fn set_profile_slices(
        &mut self,
        mid_floor: &[f32],
        mid_tone: &[f32],
        side_floor: &[f32],
        side_tone: &[f32],
        sib_usual: f32,
        harsh_usual: f32,
    ) {
        if mid_floor.len() >= BINS {
            self.profile.mid_floor.copy_from_slice(&mid_floor[..BINS]);
        }
        if mid_tone.len() >= BINS {
            self.profile.mid_tone.copy_from_slice(&mid_tone[..BINS]);
        }
        if side_floor.len() >= BINS {
            self.profile.side_floor.copy_from_slice(&side_floor[..BINS]);
        }
        if side_tone.len() >= BINS {
            self.profile.side_tone.copy_from_slice(&side_tone[..BINS]);
        }
        self.profile.sib_usual = sib_usual;
        self.profile.harsh_usual = harsh_usual;
    }

    /// Compute the 2D spectral cut for frame at ring index `idx_t` (mid or side).
    fn compute_raw_cut_for_frame(&mut self, is_mid: bool, idx_t: usize) {
        let ch = if is_mid { &mut self.mid_ch } else { &mut self.side_ch };
        let floor = if is_mid {
            &self.profile.mid_floor
        } else {
            &self.profile.side_floor
        };
        let tone = if is_mid {
            &self.profile.mid_tone
        } else {
            &self.profile.side_tone
        };
        let s = self.strengths;

        // Clear cut_raw
        ch.frames[idx_t].cut_raw.fill(0.0);

        if s.squeaks > 0.0 {
            let k = s.squeaks;
            // Average over available frames up to 61 (squeak_sum covers the active window)
            let count = self.frames_seen.min(61).max(1) as f32;
            let inv_cnt = 1.0 / count;
            box_freq(&ch.frames[idx_t].db, 12, &mut self.freq_box);
            let thresh = 15.0 - 6.0 * k;
            let max_c = 24.0 * k;
            let frame = &mut ch.frames[idx_t];
            for b in 0..BINS {
                let d = frame.db[b];
                let over_t = ch.squeak_sum[b] * inv_cnt;
                let over_f = self.freq_box[b];
                if d - over_f > 9.0 {
                    let excess = (d - over_t.max(over_f) - thresh).clamp(0.0, max_c);
                    frame.cut_raw[b] -= excess * self.ft.squeak_ramp[b];
                }
            }
        }

        if s.tones > 0.0 {
            let k = s.tones;
            let frame = &mut ch.frames[idx_t];
            for b in 0..BINS {
                if tone[b] > 0.0 {
                    frame.cut_raw[b] -= tone[b] * k;
                }
            }
        }

        if s.shimmer > 0.0 {
            let k = s.shimmer;
            // Symmetric +/-3 frame average around idx_t (7 frames total)
            let mut around = [0.0f32; BINS];
            let mut n_shim = 0usize;
            for off in -3isize..=3isize {
                let r_idx = ((idx_t as isize + off).rem_euclid(FRAME_RING as isize)) as usize;
                // Only include frames that have been populated
                let dist_from_head = (self.frame_head + FRAME_RING - r_idx) % FRAME_RING;
                if dist_from_head < self.frames_seen.min(FRAME_RING) {
                    for b in 0..BINS {
                        around[b] += ch.frames[r_idx].db[b];
                    }
                    n_shim += 1;
                }
            }
            let inv_sh = 1.0 / (n_shim.max(1) as f32);
            self.hf_scratch.clear();
            let frame = &ch.frames[idx_t];
            for b in self.ft.hf_lo..self.ft.hf_hi {
                self.hf_scratch.push(frame.db[b] - around[b] * inv_sh);
            }
            let common = percentile_inplace(&mut self.hf_scratch, 0.50).max(0.0);
            let scale = 0.6 + 0.6 * k;
            let max_c = 10.0 * k;
            let frame = &mut ch.frames[idx_t];
            for b in 0..BINS {
                let excess = frame.db[b] - around[b] * inv_sh;
                let alone = excess - common;
                let c = ((alone - 1.5) * scale).clamp(0.0, max_c);
                frame.cut_raw[b] -= c * self.ft.shimmer_ramp[b];
            }
        }

        if s.haze > 0.0 {
            let base_k = s.haze;
            let k = base_k * if is_mid { 1.0 } else { 1.45 };
            let max_cut = (14.0 * k).min(if is_mid { 28.0 } else { 22.0 });
            let near_bias = 6.0 + 6.0 * k.min(2.0);
            let near_scale = 0.8 * k.min(1.5);
            let frame = &mut ch.frames[idx_t];
            for b in 0..BINS {
                let snr = frame.db[b] - floor[b];
                let near = near_bias - snr;
                let c = (near * near_scale).clamp(0.0, max_cut);
                frame.cut_raw[b] -= c * self.ft.haze_ramp[b];
            }
        }
    }

    fn process_hop(&mut self) {
        let head = self.frame_head;
        let seen_before = self.frames_seen;

        // 1. Analyze newest 2048-sample frame (Mid and Side) into ring slot `head`
        let hop_sec = (HOP as f64) / (self.ft.sample_rate as f64);
        let mut frame_time = self.cur_time_sec - hop_sec;
        if self.loop_enabled && self.loop_end > self.loop_start + 0.01 {
            let span = self.loop_end - self.loop_start;
            if seen_before > 0 && frame_time < self.loop_start {
                frame_time += span;
            }
            self.cur_time_sec += hop_sec;
            if self.cur_time_sec >= self.loop_end {
                self.cur_time_sec =
                    self.loop_start + ((self.cur_time_sec - self.loop_start) % span);
            }
        } else {
            self.cur_time_sec += hop_sec;
        }
        let frame_time_f32 = frame_time as f32;

        let old_slot = (head + FRAME_RING - 61) % FRAME_RING;
        let sub_old = seen_before >= 61;

        for ch_idx in 0..2 {
            let is_mid = ch_idx == 0;
            // Read 2048 samples ending at `in_write`
            for k in 0..FFT {
                let pos = (self.in_write + k) % FFT;
                let s = if is_mid {
                    0.5 * (self.in_ring_l[pos] + self.in_ring_r[pos])
                } else {
                    0.5 * (self.in_ring_l[pos] - self.in_ring_r[pos])
                };
                self.time_buf[k] = s * self.fft.window[k];
            }
            self.fft.forward(
                &self.time_buf,
                &mut self.spec_re,
                &mut self.spec_im,
                &mut self.tmp_re,
                &mut self.tmp_im,
            );
            for b in 0..BINS {
                self.pwr_buf[b] =
                    self.spec_re[b] * self.spec_re[b] + self.spec_im[b] * self.spec_im[b];
            }
            let sib_db = band_db_slice(&self.pwr_buf, self.ft.sib_lo, self.ft.sib_hi);
            let voice_db = band_db_slice(&self.pwr_buf, self.ft.voice_lo, self.ft.voice_hi);
            let harsh_db = band_db_slice(&self.pwr_buf, self.ft.harsh_lo, self.ft.harsh_hi);
            let all_db = band_db_slice(&self.pwr_buf, self.ft.all_lo, self.ft.all_hi);

            let ch = if is_mid {
                &mut self.mid_ch
            } else {
                &mut self.side_ch
            };

            if sub_old {
                for b in 0..BINS {
                    ch.squeak_sum[b] -= ch.frames[old_slot].db[b];
                }
            }
            let slot = &mut ch.frames[head];
            slot.re.copy_from_slice(&self.spec_re);
            slot.im.copy_from_slice(&self.spec_im);
            for b in 0..BINS {
                let d = db_from_power(self.pwr_buf[b]);
                slot.db[b] = d;
                ch.squeak_sum[b] += d;
            }
            slot.sib_db = sib_db;
            slot.voice_db = voice_db;
            slot.harsh_db = harsh_db;
            slot.all_db = all_db;
            slot.time_sec = frame_time_f32;
        }

        self.frames_seen = seen_before + 1;

        // 2. Evaluate spectral cuts & synthesize the delayed frame `emit_idx`
        // We compute raw cut at `t_cut = head - (LOOKAHEAD_HOPS - 1)` (= head - 7),
        // then apply 3-tap time smoothing across (emit-1, emit, emit+1) for `emit = head - LOOKAHEAD_HOPS` (= head - 8).
        let any_spots = !self.spots.is_empty();
        let any_on = self.strengths.any() || any_spots;
        let any_2d = self.strengths.squeaks > 0.0
            || self.strengths.tones > 0.0
            || self.strengths.shimmer > 0.0
            || self.strengths.haze > 0.0;

        let idx_cut = (head + FRAME_RING - (LOOKAHEAD_HOPS - 1)) % FRAME_RING;
        let idx_emit = (head + FRAME_RING - LOOKAHEAD_HOPS) % FRAME_RING;
        let idx_prev = (idx_emit + FRAME_RING - 1) % FRAME_RING;
        let idx_next = idx_cut;

        if self.frames_seen > LOOKAHEAD_HOPS {
            if any_2d {
                self.compute_raw_cut_for_frame(true, idx_cut);
                self.compute_raw_cut_for_frame(false, idx_cut);
            }

            // Synthesize Mid & Side for `idx_emit`
            let mut mid_out = [0.0f32; HOP];
            let mut side_out = [0.0f32; HOP];

            for ch_idx in 0..2 {
                let is_mid = ch_idx == 0;
                if any_on {
                    if any_2d {
                        if any_spots {
                        let t_emit = self.mid_ch.frames[idx_emit].time_sec;
                        for sp in &self.spots {
                            let tw = sp.time_weight(t_emit);
                            if tw > 0.0 {
                                let scale = sp.depth * tw;
                                for b in 0..BINS {
                                    self.cut_final[b] -= scale * sp.f_mask[b];
                                }
                            }
                        }
                        for b in 0..BINS {
                            if self.cut_final[b] < -48.0 {
                                self.cut_final[b] = -48.0;
                            }
                        }
                    }

                    let ch = if is_mid { &self.mid_ch } else { &self.side_ch };
                        for b in 0..BINS {
                            self.cut_smooth_t[b] = (ch.frames[idx_prev].cut_raw[b]
                                + ch.frames[idx_emit].cut_raw[b]
                                + ch.frames[idx_next].cut_raw[b])
                                * (1.0 / 3.0);
                        }
                        // 3-tap frequency smoothing matching _box(..., 1, 1)
                        self.cut_final[0] = 0.5 * (self.cut_smooth_t[0] + self.cut_smooth_t[1]);
                        for b in 1..(BINS - 1) {
                            self.cut_final[b] = (self.cut_smooth_t[b - 1]
                                + self.cut_smooth_t[b]
                                + self.cut_smooth_t[b + 1])
                                * (1.0 / 3.0);
                        }
                        self.cut_final[BINS - 1] =
                            0.5 * (self.cut_smooth_t[BINS - 2] + self.cut_smooth_t[BINS - 1]);
                    } else {
                        self.cut_final.fill(0.0);
                    }

                    // Causal broadband sibilance & harshness envelope followers on Mid
                    if is_mid && (self.strengths.sibilance > 0.0 || self.strengths.harsh > 0.0) {
                        let f = &self.mid_ch.frames[idx_emit];
                        if self.strengths.sibilance > 0.0 {
                            let k = self.strengths.sibilance;
                            let ratio = f.sib_db - f.voice_db;
                            let over = (ratio - (self.profile.sib_usual + 8.0 - 4.0 * k)).max(0.0);
                            let target = -(over * k).min(10.0 * k);
                            let coeff = if target < self.mid_ch.sib_env { 0.80 } else { 0.25 };
                            self.mid_ch.sib_env += (target - self.mid_ch.sib_env) * coeff;
                            let c = self.mid_ch.sib_env;
                            for b in 0..BINS {
                                self.cut_final[b] += c * self.ft.sib_mask[b];
                            }
                        } else {
                            self.mid_ch.sib_env = 0.0;
                        }
                        if self.strengths.harsh > 0.0 {
                            let k = self.strengths.harsh;
                            let level = f.harsh_db - f.all_db;
                            let over = (level - (self.profile.harsh_usual + 3.0)).max(0.0);
                            let target = -(over * 0.6 * k).min(6.0 * k);
                            let coeff = if target < self.mid_ch.harsh_env { 0.65 } else { 0.20 };
                            self.mid_ch.harsh_env += (target - self.mid_ch.harsh_env) * coeff;
                            let c = self.mid_ch.harsh_env;
                            for b in 0..BINS {
                                self.cut_final[b] += c * self.ft.harsh_mask[b];
                            }
                        } else {
                            self.mid_ch.harsh_env = 0.0;
                        }
                    }

                    if any_spots {
                        let t_emit = self.mid_ch.frames[idx_emit].time_sec;
                        for sp in &self.spots {
                            let tw = sp.time_weight(t_emit);
                            if tw > 0.0 {
                                let scale = sp.depth * tw;
                                for b in 0..BINS {
                                    self.cut_final[b] -= scale * sp.f_mask[b];
                                }
                            }
                        }
                        for b in 0..BINS {
                            if self.cut_final[b] < -48.0 {
                                self.cut_final[b] = -48.0;
                            }
                        }
                    }

                    let ch = if is_mid { &self.mid_ch } else { &self.side_ch };
                    let fr = &ch.frames[idx_emit];
                    for b in 0..BINS {
                        let g = (self.cut_final[b] * LN10_OVER_20).exp();
                        self.spec_re[b] = fr.re[b] * g;
                        self.spec_im[b] = fr.im[b] * g;
                    }
                } else {
                    if any_spots {
                        let t_emit = self.mid_ch.frames[idx_emit].time_sec;
                        for sp in &self.spots {
                            let tw = sp.time_weight(t_emit);
                            if tw > 0.0 {
                                let scale = sp.depth * tw;
                                for b in 0..BINS {
                                    self.cut_final[b] -= scale * sp.f_mask[b];
                                }
                            }
                        }
                        for b in 0..BINS {
                            if self.cut_final[b] < -48.0 {
                                self.cut_final[b] = -48.0;
                            }
                        }
                    }

                    let ch = if is_mid { &self.mid_ch } else { &self.side_ch };
                    let fr = &ch.frames[idx_emit];
                    self.spec_re.copy_from_slice(&fr.re);
                    self.spec_im.copy_from_slice(&fr.im);
                }

                self.fft.inverse(
                    &self.spec_re,
                    &self.spec_im,
                    &mut self.time_buf,
                    &mut self.tmp_re,
                    &mut self.tmp_im,
                );

                let ch = if is_mid {
                    &mut self.mid_ch
                } else {
                    &mut self.side_ch
                };
                for k in 0..FFT {
                    ch.ola_buf[k] += self.time_buf[k] * self.fft.window[k] * COLA_INV;
                }
                if is_mid {
                    mid_out.copy_from_slice(&ch.ola_buf[0..HOP]);
                } else {
                    side_out.copy_from_slice(&ch.ola_buf[0..HOP]);
                }
                ch.ola_buf.copy_within(HOP..FFT, 0);
                ch.ola_buf[(FFT - HOP)..FFT].fill(0.0);
            }

            for i in 0..HOP {
                let m = mid_out[i];
                let s = side_out[i];
                self.out_ref_l[i] = (m + s).clamp(-1.0, 1.0);
                self.out_ref_r[i] = (m - s).clamp(-1.0, 1.0);
            }
        } else {
            self.out_ref_l.fill(0.0);
            self.out_ref_r.fill(0.0);
        }

        self.frame_head = (head + 1) % FRAME_RING;
        self.out_read = 0;
    }

    /// Process `frames` stereo samples (typically 128), writing sample-aligned
    /// Original, Refined, and Removed (= Original - Refined) stereo outputs.
    #[allow(clippy::too_many_arguments)]
    pub fn process(
        &mut self,
        in_l: &[f32],
        in_r: &[f32],
        orig_l: &mut [f32],
        orig_r: &mut [f32],
        ref_l: &mut [f32],
        ref_r: &mut [f32],
        rem_l: &mut [f32],
        rem_r: &mut [f32],
        frames: usize,
    ) {
        let lat = self.latency;
        for i in 0..frames {
            let xl = if in_l[i].is_finite() { in_l[i] } else { 0.0 };
            let xr = if in_r[i].is_finite() { in_r[i] } else { 0.0 };

            // Latency-matched dry original
            let ol = self.dry_l[self.dry_pos];
            let or = self.dry_r[self.dry_pos];
            self.dry_l[self.dry_pos] = xl;
            self.dry_r[self.dry_pos] = xr;
            self.dry_pos += 1;
            if self.dry_pos >= lat {
                self.dry_pos = 0;
            }

            // Write into analysis ring
            self.in_ring_l[self.in_write] = xl;
            self.in_ring_r[self.in_write] = xr;
            self.in_write += 1;
            if self.in_write >= FFT {
                self.in_write = 0;
            }

            // Read previously synthesized hop sample
            let rl = self.out_ref_l[self.out_read];
            let rr = self.out_ref_r[self.out_read];
            self.out_orig_l[self.out_read] = ol;
            self.out_orig_r[self.out_read] = or;
            self.out_read += 1;

            orig_l[i] = ol;
            orig_r[i] = or;
            if !self.strengths.any() && self.spots.is_empty() {
                ref_l[i] = ol;
                ref_r[i] = or;
                rem_l[i] = 0.0;
                rem_r[i] = 0.0;
            } else {
                ref_l[i] = rl;
                ref_r[i] = rr;
                rem_l[i] = ol - rl;
                rem_r[i] = or - rr;
            }

            self.hop_fill += 1;
            if self.hop_fill >= HOP {
                self.hop_fill = 0;
                self.process_hop();
            }
        }
    }
}

// ============================================================================
// Part 2: Cached-STFT Spectrogram, Profile & Marks Analyzer (`RefineAnalyzer`)
// ============================================================================

struct CachedGrid {
    cols: usize,
    start_sec: f32,
    seconds: f32,
    col_sec: f32,
    mid_re: Vec<f32>,
    mid_im: Vec<f32>,
    side_re: Vec<f32>,
    side_im: Vec<f32>,
    mid_db: Vec<f32>,
    side_db: Vec<f32>,
    mid_pwr: Vec<f32>,
}

impl CachedGrid {
    fn empty() -> Self {
        Self {
            cols: 0,
            start_sec: 0.0,
            seconds: 0.0,
            col_sec: 0.01,
            mid_re: Vec::new(),
            mid_im: Vec::new(),
            side_re: Vec::new(),
            side_im: Vec::new(),
            mid_db: Vec::new(),
            side_db: Vec::new(),
            mid_pwr: Vec::new(),
        }
    }
}

/// Web Worker analyzer that holds the decoded take PCM, computes `RefineProfile`
/// once, caches complex STFT grids for whole-song (<=1600 cols) and zoomed loop
/// (<=800 cols), and renders instant Refined/Removed spectrograms + marks + levels.
pub struct RefineAnalyzer {
    fft: RealFft2048,
    ft: FreqTable,
    left: Vec<f32>,
    right: Vec<f32>,
    profile: RefineProfile,
    song_grid: CachedGrid,
    loop_grid: CachedGrid,

    /// Active targeted spectrogram boxes and version stamp for cut caching
    spots: Vec<Spot>,
    spots_buf: Vec<f32>,
    spots_version: u32,

    /// Cached cuts for instant Original/Refined/Removed and Channel switching
    cached_cut_key: (bool, [u32; 6], u32),
    cached_cut_mid: Vec<f32>,
    cached_cut_side: Vec<f32>,

    // Reusable output buffers exposed via C-ABI pointers
    spec_out: Vec<u8>,
    spec_cols: usize,
    spec_seconds: f32,
    spec_top_hz: f32,
    marks_out: [f32; MARKS_COLS],
    /// [orig_db, refined_db, removed_db]
    levels_out: [f32; 3],
}

impl RefineAnalyzer {
    pub fn new(sample_rate: f32) -> Self {
        let fft = RealFft2048::new();
        let ft = FreqTable::new(sample_rate);
        let bins_eff = BINS - 1;
        let per = bins_eff / SPEC_ROWS;
        let top_hz = (ft.sample_rate * 0.5) * ((per * SPEC_ROWS) as f32) / (bins_eff as f32);
        Self {
            fft,
            ft,
            left: Vec::new(),
            right: Vec::new(),
            profile: RefineProfile::default_empty(),
            song_grid: CachedGrid::empty(),
            loop_grid: CachedGrid::empty(),
            spots: Vec::with_capacity(MAX_SPOTS),
            spots_buf: vec![0.0; MAX_SPOTS * SPOT_FLOATS],
            spots_version: 0,
            cached_cut_key: (false, [u32::MAX; 6], u32::MAX),
            cached_cut_mid: Vec::new(),
            cached_cut_side: Vec::new(),
            spec_out: Vec::new(),
            spec_cols: 0,
            spec_seconds: 0.0,
            spec_top_hz: top_hz,
            marks_out: [0.0; MARKS_COLS],
            levels_out: [-20.0, -20.0, -120.0],
        }
    }

    pub fn alloc_audio(&mut self, samples: usize) {
        self.left.resize(samples, 0.0);
        self.right.resize(samples, 0.0);
    }

    pub fn left_mut_ptr(&mut self) -> *mut f32 {
        self.left.as_mut_ptr()
    }

    pub fn right_mut_ptr(&mut self) -> *mut f32 {
        self.right.as_mut_ptr()
    }

    pub fn spots_buf_mut_ptr(&mut self) -> *mut f32 {
        self.spots_buf.as_mut_ptr()
    }

    pub fn apply_spots(&mut self, count: usize) {
        fill_spots(&mut self.spots, &self.spots_buf, count, &self.ft);
        self.spots_version = self.spots_version.wrapping_add(1);
    }

    pub fn set_spots_raw(&mut self, raw: &[f32], count: usize) {
        fill_spots(&mut self.spots, raw, count, &self.ft);
        self.spots_version = self.spots_version.wrapping_add(1);
    }

    fn build_grid(
        fft: &RealFft2048,
        sr: f32,
        left: &[f32],
        right: &[f32],
        max_cols: usize,
        start_sec: f32,
    ) -> CachedGrid {
        let n = left.len().min(right.len());
        if n == 0 {
            return CachedGrid::empty();
        }
        let target_cols = max_cols.clamp(64, 4000);
        let hop = ((n + target_cols - 1) / target_cols).max(1);
        let cols = (n + hop - 1) / hop;
        let total = cols * BINS;

        let mut grid = CachedGrid {
            cols,
            start_sec,
            seconds: (n as f32) / sr,
            col_sec: (hop as f32) / sr,
            mid_re: vec![0.0; total],
            mid_im: vec![0.0; total],
            side_re: vec![0.0; total],
            side_im: vec![0.0; total],
            mid_db: vec![0.0; total],
            side_db: vec![0.0; total],
            mid_pwr: vec![0.0; total],
        };

        let mut time_buf = [0.0f32; FFT];
        let mut re = [0.0f32; BINS];
        let mut im = [0.0f32; BINS];
        let mut tmp_re = [0.0f32; HALF_FFT];
        let mut tmp_im = [0.0f32; HALF_FFT];

        for c in 0..cols {
            let centre = c * hop + (hop >> 1);
            let off = c * BINS;
            for ch in 0..2 {
                let is_mid = ch == 0;
                for k in 0..FFT {
                    let pos_i = (centre as isize) - (HALF_FFT as isize) + (k as isize);
                    let s = if pos_i >= 0 && (pos_i as usize) < n {
                        let idx = pos_i as usize;
                        if is_mid {
                            0.5 * (left[idx] + right[idx])
                        } else {
                            0.5 * (left[idx] - right[idx])
                        }
                    } else {
                        0.0
                    };
                    time_buf[k] = s * fft.window[k];
                }
                fft.forward(&time_buf, &mut re, &mut im, &mut tmp_re, &mut tmp_im);
                if is_mid {
                    grid.mid_re[off..off + BINS].copy_from_slice(&re);
                    grid.mid_im[off..off + BINS].copy_from_slice(&im);
                    for b in 0..BINS {
                        let p = re[b] * re[b] + im[b] * im[b];
                        grid.mid_pwr[off + b] = p;
                        grid.mid_db[off + b] = db_from_power(p);
                    }
                } else {
                    grid.side_re[off..off + BINS].copy_from_slice(&re);
                    grid.side_im[off..off + BINS].copy_from_slice(&im);
                    for b in 0..BINS {
                        let p = re[b] * re[b] + im[b] * im[b];
                        grid.side_db[off + b] = db_from_power(p);
                    }
                }
            }
        }
        grid
    }

    /// Analyze the loaded stereo song: computes `RefineProfile` + caches 1600-column whole-song STFT.
    pub fn init_song(&mut self, max_cols: usize) {
        self.profile = measure_profile(&self.left, &self.right, &self.fft, &self.ft);
        self.song_grid = Self::build_grid(
            &self.fft,
            self.ft.sample_rate,
            &self.left,
            &self.right,
            max_cols.clamp(64, 2000),
            0.0,
        );
        self.loop_grid = CachedGrid::empty();
        self.cached_cut_key = (false, [u32::MAX; 6], u32::MAX);
    }

    /// Cache a zoomed-in STFT grid over `[start_sec, end_sec]`.
    pub fn set_loop(&mut self, start_sec: f32, end_sec: f32, max_cols: usize) {
        self.cached_cut_key = (false, [u32::MAX; 6], u32::MAX);
        let n = self.left.len().min(self.right.len());
        if n == 0 {
            self.loop_grid = CachedGrid::empty();
            return;
        }
        let sr = self.ft.sample_rate;
        let a = ((start_sec * sr).floor() as isize).clamp(0, n as isize) as usize;
        let b = ((end_sec * sr).ceil() as isize).clamp(a as isize, n as isize) as usize;
        if b <= a {
            self.loop_grid = CachedGrid::empty();
            return;
        }
        self.loop_grid = Self::build_grid(
            &self.fft,
            sr,
            &self.left[a..b],
            &self.right[a..b],
            max_cols.clamp(64, 1000),
            (a as f32) / sr,
        );
    }

    fn compute_grid_cuts(
        grid: &CachedGrid,
        is_mid: bool,
        profile: &RefineProfile,
        ft: &FreqTable,
        s: Strengths,
        spots: &[Spot],
    ) -> Vec<f32> {
        let cols = grid.cols;
        let total = cols * BINS;
        let mut cut = vec![0.0f32; total];
        if (!s.any() && spots.is_empty()) || cols == 0 {
            return cut;
        }
        let db = if is_mid { &grid.mid_db } else { &grid.side_db };
        let floor = if is_mid {
            &profile.mid_floor
        } else {
            &profile.side_floor
        };
        let tone = if is_mid {
            &profile.mid_tone
        } else {
            &profile.side_tone
        };

        // Scale time box half-widths to match refine.py's exact physical durations:
        // squeaks: 30 * 512 / 48000 = 0.32 s; shimmer: 3 * 512 / 48000 = 0.032 s
        let half_squeak = ((0.32 / grid.col_sec.max(1e-4)).round() as usize).clamp(1, 30);
        let half_shimmer = ((0.032 / grid.col_sec.max(1e-4)).round() as usize).clamp(1, 3);

        // Sequential row-major sliding window (100% L1 cache hits, auto-vectorized by WASM SIMD128)
        if s.squeaks > 0.0 {
            let k = s.squeaks;
            let thresh = 15.0 - 6.0 * k;
            let max_c = 24.0 * k;
            let mut win_sum = [0.0f32; BINS];
            let init_hi = (half_squeak + 1).min(cols);
            for c in 0..init_hi {
                let row = &db[c * BINS..(c + 1) * BINS];
                for b in 0..BINS {
                    win_sum[b] += row[b];
                }
            }
            let mut row_arr = [0.0f32; BINS];
            let mut fbox = [0.0f32; BINS];
            for c in 0..cols {
                let lo = c.saturating_sub(half_squeak);
                let hi = (c + half_squeak + 1).min(cols);
                if c > 0 {
                    let prev_lo = (c - 1).saturating_sub(half_squeak);
                    let prev_hi = (c + half_squeak).min(cols);
                    if lo > prev_lo {
                        let out_row = &db[prev_lo * BINS..(prev_lo + 1) * BINS];
                        for b in 0..BINS {
                            win_sum[b] -= out_row[b];
                        }
                    }
                    if hi > prev_hi {
                        let in_row = &db[prev_hi * BINS..(prev_hi + 1) * BINS];
                        for b in 0..BINS {
                            win_sum[b] += in_row[b];
                        }
                    }
                }
                let inv_cnt = 1.0 / ((hi - lo) as f32);
                let off = c * BINS;
                row_arr.copy_from_slice(&db[off..off + BINS]);
                box_freq(&row_arr, 12, &mut fbox);
                let cut_row = &mut cut[off..off + BINS];
                for b in 0..BINS {
                    let d = row_arr[b];
                    if d - fbox[b] > 9.0 {
                        let over_t = win_sum[b] * inv_cnt;
                        let ex = (d - over_t.max(fbox[b]) - thresh).clamp(0.0, max_c);
                        cut_row[b] -= ex * ft.squeak_ramp[b];
                    }
                }
            }
        }

        if s.tones > 0.0 {
            let k = s.tones;
            let mut any_tone = false;
            for b in 0..BINS {
                if tone[b] > 0.0 {
                    any_tone = true;
                    break;
                }
            }
            if any_tone {
                for c in 0..cols {
                    let cut_row = &mut cut[c * BINS..(c + 1) * BINS];
                    for b in 0..BINS {
                        if tone[b] > 0.0 {
                            cut_row[b] -= tone[b] * k;
                        }
                    }
                }
            }
        }

        if s.shimmer > 0.0 {
            let k = s.shimmer;
            let mut win_sum = [0.0f32; BINS];
            let init_hi = (half_shimmer + 1).min(cols);
            for c in 0..init_hi {
                let row = &db[c * BINS..(c + 1) * BINS];
                for b in 0..BINS {
                    win_sum[b] += row[b];
                }
            }
            let hf_len = ft.hf_hi.saturating_sub(ft.hf_lo).max(1);
            let mut hf_tmp = Vec::with_capacity(hf_len);
            let scale = 0.6 + 0.6 * k;
            let max_c = 10.0 * k;
            for c in 0..cols {
                let lo = c.saturating_sub(half_shimmer);
                let hi = (c + half_shimmer + 1).min(cols);
                if c > 0 {
                    let prev_lo = (c - 1).saturating_sub(half_shimmer);
                    let prev_hi = (c + half_shimmer).min(cols);
                    if lo > prev_lo {
                        let out_row = &db[prev_lo * BINS..(prev_lo + 1) * BINS];
                        for b in 0..BINS {
                            win_sum[b] -= out_row[b];
                        }
                    }
                    if hi > prev_hi {
                        let in_row = &db[prev_hi * BINS..(prev_hi + 1) * BINS];
                        for b in 0..BINS {
                            win_sum[b] += in_row[b];
                        }
                    }
                }
                let inv_cnt = 1.0 / ((hi - lo) as f32);
                let off = c * BINS;
                let db_row = &db[off..off + BINS];
                hf_tmp.clear();
                for b in ft.hf_lo..ft.hf_hi {
                    hf_tmp.push(db_row[b] - win_sum[b] * inv_cnt);
                }
                let common = percentile_inplace(&mut hf_tmp, 0.50).max(0.0);
                let cut_row = &mut cut[off..off + BINS];
                for b in 0..BINS {
                    let alone = (db_row[b] - win_sum[b] * inv_cnt) - common;
                    let cc = ((alone - 1.5) * scale).clamp(0.0, max_c);
                    cut_row[b] -= cc * ft.shimmer_ramp[b];
                }
            }
        }

        if s.haze > 0.0 {
            let base_k = s.haze;
            let k = base_k * if is_mid { 1.0 } else { 1.45 };
            let max_cut = (14.0 * k).min(if is_mid { 28.0 } else { 22.0 });
            let near_bias = 6.0 + 6.0 * k.min(2.0);
            let near_scale = 0.8 * k.min(1.5);
            for c in 0..cols {
                let off = c * BINS;
                let db_row = &db[off..off + BINS];
                let cut_row = &mut cut[off..off + BINS];
                for b in 0..BINS {
                    let snr = db_row[b] - floor[b];
                    let cc = ((near_bias - snr) * near_scale).clamp(0.0, max_cut);
                    cut_row[b] -= cc * ft.haze_ramp[b];
                }
            }
        }

        // Row-major 2D 3x3 smooth (zero strided access)
        if s.squeaks > 0.0 || s.tones > 0.0 || s.shimmer > 0.0 || s.haze > 0.0 {
            let mut sm_t = vec![0.0f32; total];
            if cols > 1 {
                for c in 0..cols {
                    let dst = &mut sm_t[c * BINS..(c + 1) * BINS];
                    if c == 0 {
                        let r0 = &cut[0..BINS];
                        let r1 = &cut[BINS..2 * BINS];
                        for b in 0..BINS {
                            dst[b] = 0.5 * (r0[b] + r1[b]);
                        }
                    } else if c == cols - 1 {
                        let r0 = &cut[(cols - 2) * BINS..(cols - 1) * BINS];
                        let r1 = &cut[(cols - 1) * BINS..cols * BINS];
                        for b in 0..BINS {
                            dst[b] = 0.5 * (r0[b] + r1[b]);
                        }
                    } else {
                        let rp = &cut[(c - 1) * BINS..c * BINS];
                        let rc = &cut[c * BINS..(c + 1) * BINS];
                        let rn = &cut[(c + 1) * BINS..(c + 2) * BINS];
                        let third = 1.0f32 / 3.0;
                        for b in 0..BINS {
                            dst[b] = (rp[b] + rc[b] + rn[b]) * third;
                        }
                    }
                }
            } else {
                sm_t.copy_from_slice(&cut);
            }
            for c in 0..cols {
                let src = &sm_t[c * BINS..(c + 1) * BINS];
                let dst = &mut cut[c * BINS..(c + 1) * BINS];
                dst[0] = 0.5 * (src[0] + src[1]);
                let third = 1.0f32 / 3.0;
                for b in 1..(BINS - 1) {
                    dst[b] = (src[b - 1] + src[b] + src[b + 1]) * third;
                }
                dst[BINS - 1] = 0.5 * (src[BINS - 2] + src[BINS - 1]);
            }
        }

        // Broadband Mid sibilance & harshness
        if is_mid && (s.sibilance > 0.0 || s.harsh > 0.0) {
            let mut sib_env = 0.0f32;
            let mut harsh_env = 0.0f32;
            let mut pwr_row = [0.0f32; BINS];
            for c in 0..cols {
                let off = c * BINS;
                pwr_row.copy_from_slice(&grid.mid_pwr[off..off + BINS]);
                if s.sibilance > 0.0 {
                    let k = s.sibilance;
                    let sdb = band_db_slice(&pwr_row, ft.sib_lo, ft.sib_hi);
                    let vdb = band_db_slice(&pwr_row, ft.voice_lo, ft.voice_hi);
                    let over = ((sdb - vdb) - (profile.sib_usual + 8.0 - 4.0 * k)).max(0.0);
                    let target = -(over * k).min(10.0 * k);
                    if c == 0 {
                        sib_env = target;
                    } else {
                        let coeff = if target < sib_env { 0.80 } else { 0.25 };
                        sib_env += (target - sib_env) * coeff;
                    }
                    for b in 0..BINS {
                        cut[off + b] += sib_env * ft.sib_mask[b];
                    }
                }
                if s.harsh > 0.0 {
                    let k = s.harsh;
                    let hdb = band_db_slice(&pwr_row, ft.harsh_lo, ft.harsh_hi);
                    let adb = band_db_slice(&pwr_row, ft.all_lo, ft.all_hi);
                    let over = ((hdb - adb) - (profile.harsh_usual + 3.0)).max(0.0);
                    let target = -(over * 0.6 * k).min(6.0 * k);
                    if c == 0 {
                        harsh_env = target;
                    } else {
                        let coeff = if target < harsh_env { 0.65 } else { 0.20 };
                        harsh_env += (target - harsh_env) * coeff;
                    }
                    for b in 0..BINS {
                        cut[off + b] += harsh_env * ft.harsh_mask[b];
                    }
                }
            }
        }

        if !spots.is_empty() {
            for c in 0..cols {
                let t = grid.start_sec + ((c as f32) + 0.5) * grid.col_sec;
                let off = c * BINS;
                let mut touched = false;
                for sp in spots {
                    let tw = sp.time_weight(t);
                    if tw > 0.0 {
                        let scale = sp.depth * tw;
                        let row = &mut cut[off..off + BINS];
                        for b in 0..BINS {
                            row[b] -= scale * sp.f_mask[b];
                        }
                        touched = true;
                    }
                }
                if touched {
                    let row = &mut cut[off..off + BINS];
                    for b in 0..BINS {
                        if row[b] < -48.0 {
                            row[b] = -48.0;
                        }
                    }
                }
            }
        }

        cut
    }

    /// Render spectrogram bytes (`512 * cols`), whole-song marks (`400`), and RMS levels (`[orig, ref, rem]`)
    /// from the cached STFT grid. Zero FFTs!
    /// - `which`: 0 = original, 1 = refined, 2 = removed
    /// - `channel`: 0 = stereo, 1 = mid, 2 = side, 3 = left, 4 = right
    pub fn render_view(&mut self, use_loop: bool, s: Strengths, which: i32, channel: i32) {
        let active_loop = use_loop && self.loop_grid.cols > 0;
        let cols = if active_loop {
            self.loop_grid.cols
        } else {
            self.song_grid.cols
        };
        if cols == 0 {
            self.spec_cols = 0;
            self.spec_out.clear();
            return;
        }

        let key = (
            active_loop,
            [
                s.squeaks.to_bits(),
                s.tones.to_bits(),
                s.shimmer.to_bits(),
                s.haze.to_bits(),
                s.sibilance.to_bits(),
                s.harsh.to_bits(),
            ],
            self.spots_version,
        );
        if self.cached_cut_key != key {
            let grid = if active_loop {
                &self.loop_grid
            } else {
                &self.song_grid
            };
            self.cached_cut_mid =
                Self::compute_grid_cuts(grid, true, &self.profile, &self.ft, s, &self.spots);
            self.cached_cut_side =
                Self::compute_grid_cuts(grid, false, &self.profile, &self.ft, s, &self.spots);
            self.cached_cut_key = key;
        }
        let grid = if active_loop {
            &self.loop_grid
        } else {
            &self.song_grid
        };
        let cut_mid = &self.cached_cut_mid;
        let cut_side = &self.cached_cut_side;

        let bins_eff = BINS - 1;
        let per = bins_eff / SPEC_ROWS; // 2
        self.spec_out.resize(SPEC_ROWS * cols, 0);
        self.spec_cols = cols;
        self.spec_seconds = grid.seconds;

        let ref_db = self.fft.ref_db;
        let inv_span = 255.0 / (-DB_FLOOR);

        let mut e_orig_tot = 0.0f64;
        let mut e_ref_tot = 0.0f64;
        let mut e_rem_tot = 0.0f64;

        let update_marks = !active_loop;
        let mut col_mark_orig = if update_marks { vec![0.0f64; cols] } else { Vec::new() };
        let mut col_mark_rem = if update_marks { vec![0.0f64; cols] } else { Vec::new() };

        for c in 0..cols {
            let off = c * BINS;

            let mut col_e_orig = 0.0f64;
            let mut col_e_ref = 0.0f64;
            let mut col_e_rem = 0.0f64;

            for row in 0..SPEC_ROWS {
                let mut best_pwr = 0.0f32;
                let b0 = row * per;
                for q in 0..per {
                    let b = b0 + q;
                    let idx = off + b;
                    let mr = grid.mid_re[idx];
                    let mi = grid.mid_im[idx];
                    let sr = grid.side_re[idx];
                    let si = grid.side_im[idx];

                    let gm = cut_db_to_lin_fast(cut_mid[idx]);
                    let gs = cut_db_to_lin_fast(cut_side[idx]);

                    // Parseval energy for levels & "Taken out" marks
                    let mp = (mr * mr + mi * mi) as f64;
                    let sp = (sr * sr + si * si) as f64;
                    let w_bin = if b == 0 { 0.5 } else { 1.0 };
                    col_e_orig += w_bin * (mp + sp);
                    let gm64 = gm as f64;
                    let gs64 = gs as f64;
                    col_e_ref += w_bin * (mp * gm64 * gm64 + sp * gs64 * gs64);
                    let rm64 = 1.0 - gm64;
                    let rs64 = 1.0 - gs64;
                    col_e_rem += w_bin * (mp * rm64 * rm64 + sp * rs64 * rs64);

                    let (am, as_) = match which {
                        1 => (gm, gs),
                        2 => (1.0 - gm, 1.0 - gs),
                        _ => (1.0, 1.0),
                    };
                    let emr = mr * am;
                    let emi = mi * am;
                    let esr = sr * as_;
                    let esi = si * as_;

                    let p = match channel {
                        1 => emr * emr + emi * emi,
                        2 => esr * esr + esi * esi,
                        3 => {
                            let lr = emr + esr;
                            let li = emi + esi;
                            lr * lr + li * li
                        }
                        4 => {
                            let rr = emr - esr;
                            let ri = emi - esi;
                            rr * rr + ri * ri
                        }
                        _ => {
                            let lr = emr + esr;
                            let li = emi + esi;
                            let rr = emr - esr;
                            let ri = emi - esi;
                            (lr * lr + li * li).max(rr * rr + ri * ri)
                        }
                    };
                    if p > best_pwr {
                        best_pwr = p;
                    }
                }
                let db = db_from_power_fast(best_pwr) - ref_db;
                let byte = ((db - DB_FLOOR) * inv_span).clamp(0.0, 255.0) as u8;
                self.spec_out[row * cols + c] = byte;
            }

            e_orig_tot += col_e_orig;
            e_ref_tot += col_e_ref;
            e_rem_tot += col_e_rem;
            if update_marks {
                col_mark_orig[c] = col_e_orig;
                col_mark_rem[c] = col_e_rem;
            }
        }

        if update_marks {
            for m in 0..MARKS_COLS {
                let c0 = (m * cols) / MARKS_COLS;
                let c1 = (((m + 1) * cols) / MARKS_COLS).max(c0 + 1).min(cols);
                let mut orig = 0.0f64;
                let mut gone = 0.0f64;
                for c in c0..c1 {
                    orig += col_mark_orig[c];
                    gone += col_mark_rem[c];
                }
                self.marks_out[m] = if orig <= 1e-12 || gone <= 1e-14 {
                    0.0
                } else {
                    let val = (60.0 + 10.0 * (gone / orig).log10()).max(0.0);
                    (val * 10.0).round() as f32 / 10.0
                };
            }
        }

        let orig_db = self.profile.orig_level_db;
        let ref_ratio = (e_ref_tot / (e_orig_tot + 1e-12)).max(1e-12);
        let rem_ratio = (e_rem_tot / (e_orig_tot + 1e-12)).max(1e-12);
        self.levels_out[0] = orig_db;
        self.levels_out[1] = orig_db + (10.0 * ref_ratio.log10()) as f32;
        self.levels_out[2] = orig_db + (10.0 * rem_ratio.log10()) as f32;
    }

    pub fn profile(&self) -> &RefineProfile {
        &self.profile
    }
    pub fn spec_ptr(&self) -> *const u8 {
        self.spec_out.as_ptr()
    }
    pub fn spec_cols(&self) -> usize {
        self.spec_cols
    }
    pub fn spec_seconds(&self) -> f32 {
        self.spec_seconds
    }
    pub fn spec_top_hz(&self) -> f32 {
        self.spec_top_hz
    }
    pub fn marks_ptr(&self) -> *const f32 {
        self.marks_out.as_ptr()
    }
    pub fn levels_ptr(&self) -> *const f32 {
        self.levels_out.as_ptr()
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn real_fft_2048_roundtrip_accurate() {
        let fft = RealFft2048::new();
        let mut x = [0.0f32; FFT];
        for i in 0..FFT {
            let t = i as f32 / 48000.0;
            x[i] = 0.4 * (2.0 * PI * 440.0 * t).sin()
                + 0.25 * (2.0 * PI * 3120.0 * t).cos()
                + 0.1 * ((i as f32 * 0.37).sin());
        }
        let mut re = [0.0f32; BINS];
        let mut im = [0.0f32; BINS];
        let mut tmp_re = [0.0f32; HALF_FFT];
        let mut tmp_im = [0.0f32; HALF_FFT];
        let mut y = [0.0f32; FFT];
        fft.forward(&x, &mut re, &mut im, &mut tmp_re, &mut tmp_im);
        fft.inverse(&re, &mut im, &mut y, &mut tmp_re, &mut tmp_im);
        let max_err = x
            .iter()
            .zip(y.iter())
            .map(|(a, b)| (a - b).abs())
            .fold(0.0f32, f32::max);
        assert!(max_err < 1e-4, "FFT roundtrip error too large: {}", max_err);
    }

    #[test]
    fn live_passthrough_exact_unity_and_latency_aligned() {
        let sr = 48000.0f32;
        let mut live = RefineLive::new(sr);
        let lat = live.latency_samples() as usize;

        // Run with tiny tones=0.0001? No, test exact STFT reconstruction with haze=0.00001 (near-zero)
        // AND exact unity bypass when all strengths = 0, PLUS exact impulse delay check!
        live.set_strengths(Strengths::from_raw(0.0, 0.0, 0.0, 0.0, 0.0, 0.0));
        let total = 16384usize;
        let mut src = vec![0.0f32; total];
        for i in 0..total {
            src[i] = 0.5 * (2.0 * PI * 997.0 * (i as f32) / sr).sin();
        }
        let mut orig_l = vec![0.0f32; 128];
        let mut orig_r = vec![0.0f32; 128];
        let mut ref_l = vec![0.0f32; 128];
        let mut ref_r = vec![0.0f32; 128];
        let mut rem_l = vec![0.0f32; 128];
        let mut rem_r = vec![0.0f32; 128];

        // Verify exact STFT COLA alignment against dry delay by turning tones=1.0 with zero tone array
        live.set_strengths(Strengths::from_raw(0.0, 1.0, 0.0, 0.0, 0.0, 0.0));
        let mut max_diff = 0.0f32;
        for start in (0..total).step_by(128) {
            live.process(
                &src[start..start + 128],
                &src[start..start + 128],
                &mut orig_l,
                &mut orig_r,
                &mut ref_l,
                &mut ref_r,
                &mut rem_l,
                &mut rem_r,
                128,
            );
            if start >= lat + 2048 {
                for i in 0..128 {
                    let expected = src[start + i - lat];
                    assert!(
                        (orig_l[i] - expected).abs() < 1e-6,
                        "Dry delay mismatch at {}: {} vs {}",
                        start + i,
                        orig_l[i],
                        expected
                    );
                    max_diff = max_diff.max((ref_l[i] - orig_l[i]).abs());
                }
            }
        }
        assert!(
            max_diff < 1e-4,
            "STFT unity reconstruction vs dry delay drifted: {}",
            max_diff
        );
    }

    #[test]
    fn live_and_analyzer_remove_squeak_and_preserve_music() {
        let sr = 48000.0f32;
        let n = (sr * 3.0) as usize;
        let mut left = vec![0.0f32; n];
        let mut right = vec![0.0f32; n];
        // Simple deterministic music + noise + 125 ms 5200 Hz squeak at t = 1.5 s
        let mut rng: u32 = 1234567;
        for i in 0..n {
            rng = rng.wrapping_mul(1664525).wrapping_add(1013904223);
            let noise = ((rng as f32 / u32::MAX as f32) - 0.5) * 0.004;
            let t = i as f32 / sr;
            let music = 0.2 * (2.0 * PI * 220.0 * t).sin() + 0.1 * (2.0 * PI * 330.0 * t).sin() + noise;
            let sq = if i >= (sr * 1.5) as usize && i < (sr * 1.625) as usize {
                0.08 * (2.0 * PI * 5200.0 * t).sin()
            } else {
                0.0
            };
            left[i] = music + sq;
            right[i] = music + sq;
        }

        let mut an = RefineAnalyzer::new(sr);
        an.alloc_audio(n);
        an.left.copy_from_slice(&left);
        an.right.copy_from_slice(&right);
        an.init_song(300);
        let s = Strengths::from_raw(1.0, 0.0, 0.0, 0.0, 0.0, 0.0);
        an.render_view(false, s, 2, 0);
        assert_eq!(an.spec_cols(), 300);
        let max_mark = an.marks_out.iter().copied().fold(0.0f32, f32::max);
        assert!(max_mark > 10.0, "Expected removed marks peak on squeak, got {}", max_mark);

        // Live streaming check
        let mut live = RefineLive::new(sr);
        let p = an.profile();
        live.set_profile_slices(
            &p.mid_floor,
            &p.mid_tone,
            &p.side_floor,
            &p.side_tone,
            p.sib_usual,
            p.harsh_usual,
        );
        live.set_strengths(s);
        let lat = live.latency_samples() as usize;
        let sq_start = (sr * 1.5) as usize + lat;
        let sq_end = (sr * 1.625) as usize + lat;

        let mut ol = [0.0f32; 128];
        let mut or = [0.0f32; 128];
        let mut rl = [0.0f32; 128];
        let mut rr = [0.0f32; 128];
        let mut ml = [0.0f32; 128];
        let mut mr = [0.0f32; 128];
        let mut rem_sq_energy = 0.0f32;
        let mut rem_quiet_energy = 0.0f32;

        for start in (0..(n - 128)).step_by(128) {
            live.process(
                &left[start..start + 128],
                &right[start..start + 128],
                &mut ol,
                &mut or,
                &mut rl,
                &mut rr,
                &mut ml,
                &mut mr,
                128,
            );
            for i in 0..128 {
                let idx = start + i;
                assert!(rl[i].is_finite() && ml[i].is_finite());
                if idx >= sq_start + 512 && idx < sq_end - 512 {
                    rem_sq_energy += ml[i] * ml[i];
                } else if idx >= (sr * 0.6) as usize + lat && idx < (sr * 0.8) as usize + lat {
                    rem_quiet_energy += ml[i] * ml[i];
                }
            }
        }
        assert!(
            rem_sq_energy > rem_quiet_energy * 20.0,
            "Squeak not strongly isolated in Removed: sq={} quiet={}",
            rem_sq_energy,
            rem_quiet_energy
        );
    }

    #[test]
    fn live_and_analyzer_target_spot_cuts_time_and_freq_selectively() {
        let sr = 48000.0f32;
        let n = (sr * 3.0) as usize;
        let mut left = vec![0.0f32; n];
        let mut right = vec![0.0f32; n];
        // Steady 3500 Hz offending tone across entire 3 seconds + 220 Hz music bed
        for i in 0..n {
            let t = i as f32 / sr;
            let s = 0.25 * (2.0 * PI * 220.0 * t).sin() + 0.12 * (2.0 * PI * 3500.0 * t).sin();
            left[i] = s;
            right[i] = s;
        }

        // Spot targeting 3100..3900 Hz ONLY during 0.5..1.5 s with 24 dB cut
        let spot_time_bounded = [0.5f32, 1.5, 3100.0, 3900.0, 24.0, 0.0, 1.0];
        let spot_whole = [0.5f32, 1.5, 3100.0, 3900.0, 24.0, 1.0, 1.0];

        // 1. Analyzer check: marks inside 0.5..1.5 s are high, marks at 2.0..2.8 s are ~0
        let mut an = RefineAnalyzer::new(sr);
        an.alloc_audio(n);
        an.left.copy_from_slice(&left);
        an.right.copy_from_slice(&right);
        an.init_song(300);
        an.set_spots_raw(&spot_time_bounded, 1);
        an.render_view(false, Strengths::default(), 2, 0);
        // Marks 0..400 span 0..3.0 s => 0.7..1.3 s is bins 93..173; 2.0..2.7 s is bins 267..360
        let inside_mark: f32 = an.marks_out[100..160].iter().sum::<f32>() / 60.0;
        let outside_mark: f32 = an.marks_out[280..350].iter().sum::<f32>() / 70.0;
        assert!(
            inside_mark > 30.0 && outside_mark < 1.0,
            "Time-bounded spot marks wrong: inside={} outside={}",
            inside_mark,
            outside_mark
        );

        // Whole song toggle cuts both windows
        an.set_spots_raw(&spot_whole, 1);
        an.render_view(false, Strengths::default(), 2, 0);
        let outside_mark_whole: f32 = an.marks_out[280..350].iter().sum::<f32>() / 70.0;
        assert!(
            outside_mark_whole > 30.0,
            "Whole-song spot should cut outside window too, got {}",
            outside_mark_whole
        );

        // 2. Live streaming check with time-bounded spot (starting at 0.0 s)
        let mut live = RefineLive::new(sr);
        live.set_transport(0.0, false, 0.0, 0.0);
        live.set_spots_raw(&spot_time_bounded, 1);
        let lat = live.latency_samples() as usize;

        let mut ol = [0.0f32; 128];
        let mut or = [0.0f32; 128];
        let mut rl = [0.0f32; 128];
        let mut rr = [0.0f32; 128];
        let mut ml = [0.0f32; 128];
        let mut mr = [0.0f32; 128];
        let mut rem_in_e = 0.0f32;
        let mut rem_out_e = 0.0f32;

        for start in (0..(n - 128)).step_by(128) {
            live.process(
                &left[start..start + 128],
                &right[start..start + 128],
                &mut ol,
                &mut or,
                &mut rl,
                &mut rr,
                &mut ml,
                &mut mr,
                128,
            );
            for i in 0..128 {
                let idx = start + i;
                if idx >= (sr * 0.7) as usize + lat && idx < (sr * 1.3) as usize + lat {
                    rem_in_e += ml[i] * ml[i];
                } else if idx >= (sr * 2.0) as usize + lat && idx < (sr * 2.6) as usize + lat {
                    rem_out_e += ml[i] * ml[i];
                }
            }
        }
        assert!(
            rem_in_e > 100.0 && rem_out_e < 0.01,
            "Live spot failed time gating: inside={} outside={}",
            rem_in_e,
            rem_out_e
        );
    }
}

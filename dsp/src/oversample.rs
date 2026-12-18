//! 4x Polyphase IIR half-band oversampler (cascaded 2x elliptic allpass stages).
//!
//! Stage 1 (1x <-> 2x): 8 coefficients (4 + 4 allpass), passband flat to 0.46*Fs
//! (> 20 kHz at 44.1 kHz) with < 0.0001 dB ripple and -99 dB stopband rejection.
//! Stage 2 (2x <-> 4x): 4 coefficients (2 + 2 allpass), passband flat to 0.54*Fs
//! with < 0.0001 dB ripple and -109 dB stopband rejection.
//!
//! Internal state uses f64 for > 140 dB dynamic range and zero float32 limit cycles.

const STAGE1_A0: [f64; 4] = [
    0.040633460924193,
    0.300757055991874,
    0.609524314896188,
    0.849223810392066,
];
const STAGE1_A1: [f64; 4] = [
    0.150505129022675,
    0.460774504961451,
    0.738503841118857,
    0.949742783705001,
];

const STAGE2_A0: [f64; 2] = [0.044941282386112, 0.405337686113739];
const STAGE2_A1: [f64; 2] = [0.178824723259975, 0.753532147570644];

#[inline(always)]
fn flush_denormal(x: f64) -> f64 {
    if x.abs() < 1e-24 {
        0.0
    } else {
        x
    }
}

#[derive(Clone, Copy, Default)]
struct Allpass1 {
    x1: f64,
    y1: f64,
}

impl Allpass1 {
    #[inline(always)]
    fn process(&mut self, x: f64, a: f64) -> f64 {
        let y = a * (x - self.y1) + self.x1;
        self.x1 = x;
        self.y1 = flush_denormal(y);
        self.y1
    }

    fn reset(&mut self) {
        self.x1 = 0.0;
        self.y1 = 0.0;
    }
}

#[derive(Clone, Copy)]
struct HalfBand2x<const N: usize> {
    a0_coef: [f64; N],
    a1_coef: [f64; N],
    a0: [Allpass1; N],
    a1: [Allpass1; N],
}

impl<const N: usize> HalfBand2x<N> {
    fn new(a0_coef: [f64; N], a1_coef: [f64; N]) -> Self {
        Self {
            a0_coef,
            a1_coef,
            a0: [Allpass1::default(); N],
            a1: [Allpass1::default(); N],
        }
    }

    fn reset(&mut self) {
        for s in &mut self.a0 {
            s.reset();
        }
        for s in &mut self.a1 {
            s.reset();
        }
    }

    #[inline(always)]
    fn upsample(&mut self, x: f64) -> [f64; 2] {
        let mut y0 = x;
        let mut y1 = x;
        for i in 0..N {
            y0 = self.a0[i].process(y0, self.a0_coef[i]);
            y1 = self.a1[i].process(y1, self.a1_coef[i]);
        }
        [y0, y1]
    }

    #[inline(always)]
    fn downsample(&mut self, x0: f64, x1: f64) -> f64 {
        let mut p0 = x1;
        let mut p1 = x0;
        for i in 0..N {
            p0 = self.a0[i].process(p0, self.a0_coef[i]);
            p1 = self.a1[i].process(p1, self.a1_coef[i]);
        }
        0.5 * (p0 + p1)
    }
}

/// Single-channel 2x upsampler (1 sample in -> 2 samples out), -99 dB stopband,
/// passband flat to 0.46 * Fs (> 20 kHz at 44.1 kHz).
pub struct Upsampler2x {
    s1: HalfBand2x<4>,
}

impl Upsampler2x {
    pub fn new() -> Self {
        Self {
            s1: HalfBand2x::new(STAGE1_A0, STAGE1_A1),
        }
    }

    pub fn reset(&mut self) {
        self.s1.reset();
    }

    #[inline(always)]
    pub fn process_f64(&mut self, x: f64) -> [f64; 2] {
        self.s1.upsample(x)
    }
}

/// Single-channel 2x downsampler (2 samples in -> 1 sample out), -99 dB stopband.
pub struct Downsampler2x {
    s1: HalfBand2x<4>,
}

impl Downsampler2x {
    pub fn new() -> Self {
        Self {
            s1: HalfBand2x::new(STAGE1_A0, STAGE1_A1),
        }
    }

    pub fn reset(&mut self) {
        self.s1.reset();
    }

    #[inline(always)]
    pub fn process_f64(&mut self, x0: f64, x1: f64) -> f64 {
        self.s1.downsample(x0, x1)
    }
}

/// Single-channel 4x upsampler (1 sample in -> 4 samples out).
pub struct Upsampler4x {
    s1: HalfBand2x<4>,
    s2: HalfBand2x<2>,
}

impl Upsampler4x {
    pub fn new() -> Self {
        Self {
            s1: HalfBand2x::new(STAGE1_A0, STAGE1_A1),
            s2: HalfBand2x::new(STAGE2_A0, STAGE2_A1),
        }
    }

    pub fn reset(&mut self) {
        self.s1.reset();
        self.s2.reset();
    }

    #[inline(always)]
    pub fn process(&mut self, x: f32) -> [f32; 4] {
        let mid = self.s1.upsample(x as f64);
        let a = self.s2.upsample(mid[0]);
        let b = self.s2.upsample(mid[1]);
        [a[0] as f32, a[1] as f32, b[0] as f32, b[1] as f32]
    }
}

/// Single-channel 4x downsampler (4 samples in -> 1 sample out).
pub struct Downsampler4x {
    s2: HalfBand2x<2>,
    s1: HalfBand2x<4>,
}

impl Downsampler4x {
    pub fn new() -> Self {
        Self {
            s2: HalfBand2x::new(STAGE2_A0, STAGE2_A1),
            s1: HalfBand2x::new(STAGE1_A0, STAGE1_A1),
        }
    }

    pub fn reset(&mut self) {
        self.s2.reset();
        self.s1.reset();
    }

    #[inline(always)]
    pub fn process(&mut self, xs: [f32; 4]) -> f32 {
        let m0 = self.s2.downsample(xs[0] as f64, xs[1] as f64);
        let m1 = self.s2.downsample(xs[2] as f64, xs[3] as f64);
        self.s1.downsample(m0, m1) as f32
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::f64::consts::PI;

    #[test]
    fn dc_unity_gain() {
        let mut up = Upsampler4x::new();
        let mut dn = Downsampler4x::new();
        let mut y = 0.0;
        for _ in 0..512 {
            let os = up.process(1.0);
            y = dn.process(os);
        }
        assert!((y - 1.0).abs() < 1e-5, "DC gain error: {}", y);
    }

    #[test]
    fn passband_flatness() {
        let fs = 44100.0_f64;
        for &freq in &[100.0, 1000.0, 5000.0, 12000.0, 18000.0] {
            let mut up = Upsampler4x::new();
            let mut dn = Downsampler4x::new();
            let mut sum_in = 0.0_f64;
            let mut sum_out = 0.0_f64;
            let total = 4096;
            let warmup = 512;
            for n in 0..total {
                let x = (2.0 * PI * freq * (n as f64) / fs).sin() as f32;
                let os = up.process(x);
                let y = dn.process(os);
                if n >= warmup {
                    sum_in += (x as f64) * (x as f64);
                    sum_out += (y as f64) * (y as f64);
                }
            }
            let db = 10.0 * (sum_out / sum_in).log10();
            assert!(
                db.abs() < 0.02,
                "Passband error at {} Hz: {:.4} dB",
                freq,
                db
            );
        }
    }

    #[test]
    fn stopband_rejection() {
        // Inject a sine at 1.25 * Fs (deep in the 4x stopband) into Downsampler4x
        let mut dn = Downsampler4x::new();
        let fs_os = 4.0 * 44100.0;
        let f_alias = 1.25 * 44100.0;
        let mut max_out = 0.0_f32;
        for n in 0..1024 {
            let mut blk = [0.0_f32; 4];
            for k in 0..4 {
                let t = (n * 4 + k) as f64;
                blk[k] = (2.0 * PI * f_alias * t / fs_os).sin() as f32;
            }
            let y = dn.process(blk);
            if n > 128 {
                max_out = max_out.max(y.abs());
            }
        }
        let db = 20.0 * (max_out.max(1e-12) as f64).log10();
        assert!(db < -85.0, "Stopband rejection too weak: {:.2} dB", db);
    }

    #[test]
    fn reconstructs_intersample_peak() {
        // fs/4 sine shifted by pi/4 has 1x sample peaks of 0.7071 (-3 dBFS)
        // but a true continuous peak of 1.0 (0 dBTP).
        let mut up = Upsampler4x::new();
        let mut max_1x = 0.0_f32;
        let mut max_4x = 0.0_f32;
        for n in 0..512 {
            let x = (0.5 * PI * (n as f64) + 0.25 * PI).sin() as f32;
            let os = up.process(x);
            if n > 128 {
                max_1x = max_1x.max(x.abs());
                for s in os {
                    max_4x = max_4x.max(s.abs());
                }
            }
        }
        assert!((max_1x - std::f32::consts::FRAC_1_SQRT_2).abs() < 1e-4);
        assert!(
            max_4x > 0.980,
            "4x upsampler failed to reconstruct inter-sample peak: {}",
            max_4x
        );
    }
}

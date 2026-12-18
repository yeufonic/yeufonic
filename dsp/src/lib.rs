//! Yeufonic Mastering Rack WASM DSP Engine (bare C-ABI).
//!
//! Phase 1: 4x-oversampled 670 True-Peak Brickwall Limiter + ITU-R BS.1770-4
//! Loudness (M/S/I LUFS) and 4x True-Peak (dBTP) metering.
//!
//! Zero heap allocations occur inside `dsp_process`.

pub mod comp;
pub mod echo;
pub mod eq;
pub mod imager;
pub mod limiter;
pub mod lufs;
pub mod oversample;
pub mod reverb;

use comp::Comp76;
use echo::Echo501;
use eq::{EqEngine, FilterKind};
use imager::Imager2420;
use limiter::Limiter670;
use lufs::LufsMeter;
use reverb::Reverb480;

pub const MAX_BLOCK_FRAMES: usize = 512;

pub struct DspEngine {
    in_l: [f32; MAX_BLOCK_FRAMES],
    in_r: [f32; MAX_BLOCK_FRAMES],
    out_l: [f32; MAX_BLOCK_FRAMES],
    out_r: [f32; MAX_BLOCK_FRAMES],
    /// [gr_db, tp_l_db, tp_r_db, lufs_m, lufs_s, lufs_i]
    meters: [f32; 6],
    limiter: Limiter670,
    lufs: LufsMeter,
}

impl DspEngine {
    pub fn new(sample_rate: f32) -> Self {
        Self {
            in_l: [0.0; MAX_BLOCK_FRAMES],
            in_r: [0.0; MAX_BLOCK_FRAMES],
            out_l: [0.0; MAX_BLOCK_FRAMES],
            out_r: [0.0; MAX_BLOCK_FRAMES],
            meters: [0.0, -120.0, -120.0, -120.0, -120.0, -120.0],
            limiter: Limiter670::new(sample_rate),
            lufs: LufsMeter::new(sample_rate),
        }
    }

    pub fn reset(&mut self) {
        self.limiter.reset();
        self.lufs.reset();
        self.meters = [0.0, -120.0, -120.0, -120.0, -120.0, -120.0];
    }

    pub fn reset_meters(&mut self) {
        self.lufs.reset();
        self.meters[1] = -120.0;
        self.meters[2] = -120.0;
        self.meters[3] = -120.0;
        self.meters[4] = -120.0;
        self.meters[5] = -120.0;
    }

    pub fn process(&mut self, frames: usize) {
        let n = frames.min(MAX_BLOCK_FRAMES);
        self.limiter
            .process(&self.in_l, &self.in_r, &mut self.out_l, &mut self.out_r, n);
        self.lufs.process(&self.out_l, &self.out_r, n);

        self.meters[0] = self.limiter.gr_db();
        self.meters[1] = self.lufs.tp_l_db();
        self.meters[2] = self.lufs.tp_r_db();
        self.meters[3] = self.lufs.lufs_m();
        self.meters[4] = self.lufs.lufs_s();
        self.meters[5] = self.lufs.lufs_i();
    }
}

#[no_mangle]
pub extern "C" fn dsp_create(sample_rate: f32) -> *mut DspEngine {
    Box::into_raw(Box::new(DspEngine::new(sample_rate)))
}

#[no_mangle]
pub unsafe extern "C" fn dsp_destroy(ptr: *mut DspEngine) {
    if !ptr.is_null() {
        drop(Box::from_raw(ptr));
    }
}

#[no_mangle]
pub unsafe extern "C" fn dsp_reset(ptr: *mut DspEngine) {
    if let Some(eng) = ptr.as_mut() {
        eng.reset();
    }
}

#[no_mangle]
pub unsafe extern "C" fn dsp_reset_meters(ptr: *mut DspEngine) {
    if let Some(eng) = ptr.as_mut() {
        eng.reset_meters();
    }
}

#[no_mangle]
pub unsafe extern "C" fn dsp_in_l(ptr: *mut DspEngine) -> *mut f32 {
    if let Some(eng) = ptr.as_mut() {
        eng.in_l.as_mut_ptr()
    } else {
        core::ptr::null_mut()
    }
}

#[no_mangle]
pub unsafe extern "C" fn dsp_in_r(ptr: *mut DspEngine) -> *mut f32 {
    if let Some(eng) = ptr.as_mut() {
        eng.in_r.as_mut_ptr()
    } else {
        core::ptr::null_mut()
    }
}

#[no_mangle]
pub unsafe extern "C" fn dsp_out_l(ptr: *mut DspEngine) -> *const f32 {
    if let Some(eng) = ptr.as_ref() {
        eng.out_l.as_ptr()
    } else {
        core::ptr::null()
    }
}

#[no_mangle]
pub unsafe extern "C" fn dsp_out_r(ptr: *mut DspEngine) -> *const f32 {
    if let Some(eng) = ptr.as_ref() {
        eng.out_r.as_ptr()
    } else {
        core::ptr::null()
    }
}

#[no_mangle]
pub unsafe extern "C" fn dsp_meters(ptr: *mut DspEngine) -> *const f32 {
    if let Some(eng) = ptr.as_ref() {
        eng.meters.as_ptr()
    } else {
        core::ptr::null()
    }
}

#[no_mangle]
pub unsafe extern "C" fn dsp_set_limiter(
    ptr: *mut DspEngine,
    enabled: i32,
    drive_db: f32,
    ceiling_db: f32,
    release_sec: f32,
    warmth: i32,
    snap: i32,
) {
    if let Some(eng) = ptr.as_mut() {
        eng.limiter
            .set_params(enabled != 0, drive_db, ceiling_db, release_sec, warmth != 0);
        if snap != 0 {
            eng.limiter.snap_params();
        }
    }
}

#[no_mangle]
pub unsafe extern "C" fn dsp_latency_samples(ptr: *mut DspEngine) -> u32 {
    if let Some(eng) = ptr.as_ref() {
        eng.limiter.latency_samples()
    } else {
        0
    }
}

#[no_mangle]
pub unsafe extern "C" fn dsp_process(ptr: *mut DspEngine, frames: u32) {
    if let Some(eng) = ptr.as_mut() {
        eng.process(frames as usize);
    }
}

// ------------------------------------------------------------- Phase 2: 2x Oversampled EQ C-ABI

pub struct EqDsp {
    in_l: [f32; MAX_BLOCK_FRAMES],
    in_r: [f32; MAX_BLOCK_FRAMES],
    out_l: [f32; MAX_BLOCK_FRAMES],
    out_r: [f32; MAX_BLOCK_FRAMES],
    eq: EqEngine,
}

impl EqDsp {
    pub fn new(sample_rate: f32) -> Self {
        Self {
            in_l: [0.0; MAX_BLOCK_FRAMES],
            in_r: [0.0; MAX_BLOCK_FRAMES],
            out_l: [0.0; MAX_BLOCK_FRAMES],
            out_r: [0.0; MAX_BLOCK_FRAMES],
            eq: EqEngine::new(sample_rate),
        }
    }
}

#[no_mangle]
pub extern "C" fn eq_create(sample_rate: f32) -> *mut EqDsp {
    Box::into_raw(Box::new(EqDsp::new(sample_rate)))
}

#[no_mangle]
pub unsafe extern "C" fn eq_destroy(ptr: *mut EqDsp) {
    if !ptr.is_null() {
        drop(Box::from_raw(ptr));
    }
}

#[no_mangle]
pub unsafe extern "C" fn eq_reset(ptr: *mut EqDsp) {
    if let Some(eng) = ptr.as_mut() {
        eng.eq.reset();
    }
}

#[no_mangle]
pub unsafe extern "C" fn eq_in_l(ptr: *mut EqDsp) -> *mut f32 {
    if let Some(eng) = ptr.as_mut() {
        eng.in_l.as_mut_ptr()
    } else {
        core::ptr::null_mut()
    }
}

#[no_mangle]
pub unsafe extern "C" fn eq_in_r(ptr: *mut EqDsp) -> *mut f32 {
    if let Some(eng) = ptr.as_mut() {
        eng.in_r.as_mut_ptr()
    } else {
        core::ptr::null_mut()
    }
}

#[no_mangle]
pub unsafe extern "C" fn eq_out_l(ptr: *mut EqDsp) -> *const f32 {
    if let Some(eng) = ptr.as_ref() {
        eng.out_l.as_ptr()
    } else {
        core::ptr::null()
    }
}

#[no_mangle]
pub unsafe extern "C" fn eq_out_r(ptr: *mut EqDsp) -> *const f32 {
    if let Some(eng) = ptr.as_ref() {
        eng.out_r.as_ptr()
    } else {
        core::ptr::null()
    }
}

#[no_mangle]
pub unsafe extern "C" fn eq_set_1073(
    ptr: *mut EqDsp,
    enabled: i32,
    hp_hz: f32,
    low_hz: f32,
    low_db: f32,
    mid_hz: f32,
    mid_db: f32,
    high_db: f32,
    phase_invert: i32,
    out_db: f32,
    snap: i32,
) {
    if let Some(eng) = ptr.as_mut() {
        eng.eq.set_1073(
            enabled != 0,
            hp_hz,
            low_hz,
            low_db,
            mid_hz,
            mid_db,
            high_db,
            phase_invert != 0,
            out_db,
            snap != 0,
        );
    }
}

#[no_mangle]
pub unsafe extern "C" fn eq_set_peq_enabled(ptr: *mut EqDsp, enabled: i32, snap: i32) {
    if let Some(eng) = ptr.as_mut() {
        eng.eq.set_peq_enabled(enabled != 0, snap != 0);
    }
}

#[no_mangle]
pub unsafe extern "C" fn eq_set_peq_band(
    ptr: *mut EqDsp,
    index: u32,
    kind: i32,
    freq: f32,
    q: f32,
    gain_db: f32,
    snap: i32,
) {
    if let Some(eng) = ptr.as_mut() {
        eng.eq.set_peq_band(
            index as usize,
            FilterKind::from_i32(kind),
            freq,
            q,
            gain_db,
            snap != 0,
        );
    }
}

#[no_mangle]
pub unsafe extern "C" fn eq_process(ptr: *mut EqDsp, frames: u32) {
    if let Some(eng) = ptr.as_mut() {
        let n = (frames as usize).min(MAX_BLOCK_FRAMES);
        eng.eq
            .process(&eng.in_l, &eng.in_r, &mut eng.out_l, &mut eng.out_r, n);
    }
}

// ------------------------------------------------------------- Phase 3: 76-LN FET Compressor C-ABI

pub struct CompDsp {
    in_l: [f32; MAX_BLOCK_FRAMES],
    in_r: [f32; MAX_BLOCK_FRAMES],
    out_l: [f32; MAX_BLOCK_FRAMES],
    out_r: [f32; MAX_BLOCK_FRAMES],
    comp: Comp76,
}

impl CompDsp {
    pub fn new(sample_rate: f32) -> Self {
        Self {
            in_l: [0.0; MAX_BLOCK_FRAMES],
            in_r: [0.0; MAX_BLOCK_FRAMES],
            out_l: [0.0; MAX_BLOCK_FRAMES],
            out_r: [0.0; MAX_BLOCK_FRAMES],
            comp: Comp76::new(sample_rate),
        }
    }
}

#[no_mangle]
pub extern "C" fn comp_create(sample_rate: f32) -> *mut CompDsp {
    Box::into_raw(Box::new(CompDsp::new(sample_rate)))
}

#[no_mangle]
pub unsafe extern "C" fn comp_destroy(ptr: *mut CompDsp) {
    if !ptr.is_null() {
        drop(Box::from_raw(ptr));
    }
}

#[no_mangle]
pub unsafe extern "C" fn comp_reset(ptr: *mut CompDsp) {
    if let Some(eng) = ptr.as_mut() {
        eng.comp.reset();
    }
}

#[no_mangle]
pub unsafe extern "C" fn comp_in_l(ptr: *mut CompDsp) -> *mut f32 {
    if let Some(eng) = ptr.as_mut() {
        eng.in_l.as_mut_ptr()
    } else {
        core::ptr::null_mut()
    }
}

#[no_mangle]
pub unsafe extern "C" fn comp_in_r(ptr: *mut CompDsp) -> *mut f32 {
    if let Some(eng) = ptr.as_mut() {
        eng.in_r.as_mut_ptr()
    } else {
        core::ptr::null_mut()
    }
}

#[no_mangle]
pub unsafe extern "C" fn comp_out_l(ptr: *mut CompDsp) -> *const f32 {
    if let Some(eng) = ptr.as_ref() {
        eng.out_l.as_ptr()
    } else {
        core::ptr::null()
    }
}

#[no_mangle]
pub unsafe extern "C" fn comp_out_r(ptr: *mut CompDsp) -> *const f32 {
    if let Some(eng) = ptr.as_ref() {
        eng.out_r.as_ptr()
    } else {
        core::ptr::null()
    }
}

#[no_mangle]
pub unsafe extern "C" fn comp_set_params(
    ptr: *mut CompDsp,
    enabled: i32,
    threshold_db: f32,
    ratio: f32,
    knee_db: f32,
    attack_sec: f32,
    release_sec: f32,
    makeup_db: f32,
    mix: f32,
    snap: i32,
) {
    if let Some(eng) = ptr.as_mut() {
        eng.comp.set_params(
            enabled != 0,
            threshold_db,
            ratio,
            knee_db,
            attack_sec,
            release_sec,
            makeup_db,
            mix,
            snap != 0,
        );
    }
}

#[no_mangle]
pub unsafe extern "C" fn comp_gr_db(ptr: *mut CompDsp) -> f32 {
    if let Some(eng) = ptr.as_ref() {
        eng.comp.gr_db()
    } else {
        0.0
    }
}

#[no_mangle]
pub unsafe extern "C" fn comp_process(ptr: *mut CompDsp, frames: u32) {
    if let Some(eng) = ptr.as_mut() {
        let n = (frames as usize).min(MAX_BLOCK_FRAMES);
        eng.comp
            .process(&eng.in_l, &eng.in_r, &mut eng.out_l, &mut eng.out_r, n);
    }
}

// ------------------------------------------------------------- Phase 4: 501 Chorus Echo C-ABI

pub struct EchoDsp {
    in_l: [f32; MAX_BLOCK_FRAMES],
    in_r: [f32; MAX_BLOCK_FRAMES],
    out_l: [f32; MAX_BLOCK_FRAMES],
    out_r: [f32; MAX_BLOCK_FRAMES],
    echo: Echo501,
}

impl EchoDsp {
    pub fn new(sample_rate: f32) -> Self {
        Self {
            in_l: [0.0; MAX_BLOCK_FRAMES],
            in_r: [0.0; MAX_BLOCK_FRAMES],
            out_l: [0.0; MAX_BLOCK_FRAMES],
            out_r: [0.0; MAX_BLOCK_FRAMES],
            echo: Echo501::new(sample_rate),
        }
    }
}

#[no_mangle]
pub extern "C" fn echo_create(sample_rate: f32) -> *mut EchoDsp {
    Box::into_raw(Box::new(EchoDsp::new(sample_rate)))
}

#[no_mangle]
pub unsafe extern "C" fn echo_destroy(ptr: *mut EchoDsp) {
    if !ptr.is_null() {
        drop(Box::from_raw(ptr));
    }
}

#[no_mangle]
pub unsafe extern "C" fn echo_reset(ptr: *mut EchoDsp) {
    if let Some(eng) = ptr.as_mut() {
        eng.echo.reset();
    }
}

#[no_mangle]
pub unsafe extern "C" fn echo_in_l(ptr: *mut EchoDsp) -> *mut f32 {
    if let Some(eng) = ptr.as_mut() {
        eng.in_l.as_mut_ptr()
    } else {
        core::ptr::null_mut()
    }
}

#[no_mangle]
pub unsafe extern "C" fn echo_in_r(ptr: *mut EchoDsp) -> *mut f32 {
    if let Some(eng) = ptr.as_mut() {
        eng.in_r.as_mut_ptr()
    } else {
        core::ptr::null_mut()
    }
}

#[no_mangle]
pub unsafe extern "C" fn echo_out_l(ptr: *mut EchoDsp) -> *const f32 {
    if let Some(eng) = ptr.as_ref() {
        eng.out_l.as_ptr()
    } else {
        core::ptr::null()
    }
}

#[no_mangle]
pub unsafe extern "C" fn echo_out_r(ptr: *mut EchoDsp) -> *const f32 {
    if let Some(eng) = ptr.as_ref() {
        eng.out_r.as_ptr()
    } else {
        core::ptr::null()
    }
}

#[no_mangle]
#[allow(clippy::too_many_arguments)]
pub unsafe extern "C" fn echo_set_params(
    ptr: *mut EchoDsp,
    enabled: i32,
    direct_sig: i32,
    chorus_on: i32,
    chorus_intensity: f32,
    tape_on: i32,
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
    snap: i32,
) {
    if let Some(eng) = ptr.as_mut() {
        eng.echo.set_params(
            enabled != 0,
            direct_sig != 0,
            chorus_on != 0,
            chorus_intensity,
            tape_on != 0,
            h1_sec,
            h2_sec,
            h3_sec,
            h4_sec,
            m1,
            m2,
            m3,
            m4,
            fb_gain,
            echo_wet,
            spring_ret,
            bass_db,
            treble_db,
            snap != 0,
        );
    }
}

#[no_mangle]
pub unsafe extern "C" fn echo_level_db(ptr: *mut EchoDsp) -> f32 {
    if let Some(eng) = ptr.as_ref() {
        eng.echo.level_db()
    } else {
        -60.0
    }
}

#[no_mangle]
pub unsafe extern "C" fn echo_process(ptr: *mut EchoDsp, frames: u32) {
    if let Some(eng) = ptr.as_mut() {
        let n = (frames as usize).min(MAX_BLOCK_FRAMES);
        eng.echo
            .process(&eng.in_l, &eng.in_r, &mut eng.out_l, &mut eng.out_r, n);
    }
}

// ------------------------------------------------------------- Phase 5: Vintage Stereo Imager C-ABI

pub struct ImagerDsp {
    in_l: [f32; MAX_BLOCK_FRAMES],
    in_r: [f32; MAX_BLOCK_FRAMES],
    out_l: [f32; MAX_BLOCK_FRAMES],
    out_r: [f32; MAX_BLOCK_FRAMES],
    imager: Imager2420,
}

impl ImagerDsp {
    pub fn new(sample_rate: f32) -> Self {
        Self {
            in_l: [0.0; MAX_BLOCK_FRAMES],
            in_r: [0.0; MAX_BLOCK_FRAMES],
            out_l: [0.0; MAX_BLOCK_FRAMES],
            out_r: [0.0; MAX_BLOCK_FRAMES],
            imager: Imager2420::new(sample_rate),
        }
    }
}

#[no_mangle]
pub extern "C" fn imager_create(sample_rate: f32) -> *mut ImagerDsp {
    Box::into_raw(Box::new(ImagerDsp::new(sample_rate)))
}

#[no_mangle]
pub unsafe extern "C" fn imager_destroy(ptr: *mut ImagerDsp) {
    if !ptr.is_null() {
        drop(Box::from_raw(ptr));
    }
}

#[no_mangle]
pub unsafe extern "C" fn imager_reset(ptr: *mut ImagerDsp) {
    if let Some(eng) = ptr.as_mut() {
        eng.imager.reset();
    }
}

#[no_mangle]
pub unsafe extern "C" fn imager_in_l(ptr: *mut ImagerDsp) -> *mut f32 {
    if let Some(eng) = ptr.as_mut() {
        eng.in_l.as_mut_ptr()
    } else {
        core::ptr::null_mut()
    }
}

#[no_mangle]
pub unsafe extern "C" fn imager_in_r(ptr: *mut ImagerDsp) -> *mut f32 {
    if let Some(eng) = ptr.as_mut() {
        eng.in_r.as_mut_ptr()
    } else {
        core::ptr::null_mut()
    }
}

#[no_mangle]
pub unsafe extern "C" fn imager_out_l(ptr: *mut ImagerDsp) -> *const f32 {
    if let Some(eng) = ptr.as_ref() {
        eng.out_l.as_ptr()
    } else {
        core::ptr::null()
    }
}

#[no_mangle]
pub unsafe extern "C" fn imager_out_r(ptr: *mut ImagerDsp) -> *const f32 {
    if let Some(eng) = ptr.as_ref() {
        eng.out_r.as_ptr()
    } else {
        core::ptr::null()
    }
}

#[no_mangle]
pub unsafe extern "C" fn imager_set_params(
    ptr: *mut ImagerDsp,
    enabled: i32,
    range_val: f32,
    stage_val: f32,
    bigness_val: f32,
    bass_on: i32,
    harmonics_on: i32,
    tube_harmonics_val: f32,
    snap: i32,
) {
    if let Some(eng) = ptr.as_mut() {
        eng.imager.set_params(
            enabled != 0,
            range_val,
            stage_val,
            bigness_val,
            bass_on != 0,
            harmonics_on != 0,
            tube_harmonics_val,
            snap != 0,
        );
    }
}

#[no_mangle]
pub unsafe extern "C" fn imager_correlation(ptr: *mut ImagerDsp) -> f32 {
    if let Some(eng) = ptr.as_ref() {
        eng.imager.correlation()
    } else {
        1.0
    }
}

#[no_mangle]
pub unsafe extern "C" fn imager_process(ptr: *mut ImagerDsp, frames: u32) {
    if let Some(eng) = ptr.as_mut() {
        let n = (frames as usize).min(MAX_BLOCK_FRAMES);
        eng.imager
            .process(&eng.in_l, &eng.in_r, &mut eng.out_l, &mut eng.out_r, n);
    }
}

// ------------------------------------------------------------- Phase 6: 480L Mastering Reverb C-ABI

pub struct ReverbDsp {
    in_l: [f32; MAX_BLOCK_FRAMES],
    in_r: [f32; MAX_BLOCK_FRAMES],
    out_l: [f32; MAX_BLOCK_FRAMES],
    out_r: [f32; MAX_BLOCK_FRAMES],
    reverb: Reverb480,
}

impl ReverbDsp {
    pub fn new(sample_rate: f32) -> Self {
        Self {
            in_l: [0.0; MAX_BLOCK_FRAMES],
            in_r: [0.0; MAX_BLOCK_FRAMES],
            out_l: [0.0; MAX_BLOCK_FRAMES],
            out_r: [0.0; MAX_BLOCK_FRAMES],
            reverb: Reverb480::new(sample_rate),
        }
    }
}

#[no_mangle]
pub extern "C" fn reverb_create(sample_rate: f32) -> *mut ReverbDsp {
    Box::into_raw(Box::new(ReverbDsp::new(sample_rate)))
}

#[no_mangle]
pub unsafe extern "C" fn reverb_destroy(ptr: *mut ReverbDsp) {
    if !ptr.is_null() {
        drop(Box::from_raw(ptr));
    }
}

#[no_mangle]
pub unsafe extern "C" fn reverb_reset(ptr: *mut ReverbDsp) {
    if let Some(eng) = ptr.as_mut() {
        eng.reverb.reset();
    }
}

#[no_mangle]
pub unsafe extern "C" fn reverb_in_l(ptr: *mut ReverbDsp) -> *mut f32 {
    if let Some(eng) = ptr.as_mut() {
        eng.in_l.as_mut_ptr()
    } else {
        core::ptr::null_mut()
    }
}

#[no_mangle]
pub unsafe extern "C" fn reverb_in_r(ptr: *mut ReverbDsp) -> *mut f32 {
    if let Some(eng) = ptr.as_mut() {
        eng.in_r.as_mut_ptr()
    } else {
        core::ptr::null_mut()
    }
}

#[no_mangle]
pub unsafe extern "C" fn reverb_out_l(ptr: *mut ReverbDsp) -> *const f32 {
    if let Some(eng) = ptr.as_ref() {
        eng.out_l.as_ptr()
    } else {
        core::ptr::null()
    }
}

#[no_mangle]
pub unsafe extern "C" fn reverb_out_r(ptr: *mut ReverbDsp) -> *const f32 {
    if let Some(eng) = ptr.as_ref() {
        eng.out_r.as_ptr()
    } else {
        core::ptr::null()
    }
}

#[no_mangle]
#[allow(clippy::too_many_arguments)]
pub unsafe extern "C" fn reverb_set_params(
    ptr: *mut ReverbDsp,
    enabled: i32,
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
    delta: i32,
    snap: i32,
) {
    if let Some(eng) = ptr.as_mut() {
        eng.reverb.set_params(
            enabled != 0,
            prog_idx,
            rt_mid,
            pre_delay_ms,
            size,
            hf_cut,
            shape,
            mix,
            bass_mult,
            crossover,
            diffusion,
            spin,
            wander,
            hpf,
            lpf,
            eq_slope,
            in_ms,
            out_ms,
            duck_thresh,
            duck_amount,
            width,
            mono_below,
            output_db,
            delta != 0,
            snap != 0,
        );
    }
}

#[no_mangle]
pub unsafe extern "C" fn reverb_duck_db(ptr: *mut ReverbDsp) -> f32 {
    if let Some(eng) = ptr.as_ref() {
        eng.reverb.duck_db()
    } else {
        0.0
    }
}

#[no_mangle]
pub unsafe extern "C" fn reverb_process(ptr: *mut ReverbDsp, frames: u32) {
    if let Some(eng) = ptr.as_mut() {
        let n = (frames as usize).min(MAX_BLOCK_FRAMES);
        eng.reverb
            .process(&eng.in_l, &eng.in_r, &mut eng.out_l, &mut eng.out_r, n);
    }
}

// ------------------------------------------------------------- Unified Single-Worklet Strip C-ABI

pub struct StripDsp {
    in_l: [f32; MAX_BLOCK_FRAMES],
    in_r: [f32; MAX_BLOCK_FRAMES],
    tmp_l: [f32; MAX_BLOCK_FRAMES],
    tmp_r: [f32; MAX_BLOCK_FRAMES],
    out_l: [f32; MAX_BLOCK_FRAMES],
    out_r: [f32; MAX_BLOCK_FRAMES],
    /// [lim_gr, tp_l, tp_r, lufs_m, lufs_s, lufs_i, comp_gr, echo_lvl_db, rev_duck_db]
    meters: [f32; 9],
    eq: EqEngine,
    comp: Comp76,
    echo: Echo501,
    imager: Imager2420,
    reverb: Reverb480,
    limiter: Limiter670,
    lufs: LufsMeter,
    run_limiter: bool,
}

impl StripDsp {
    pub fn new(sample_rate: f32) -> Self {
        Self {
            in_l: [0.0; MAX_BLOCK_FRAMES],
            in_r: [0.0; MAX_BLOCK_FRAMES],
            tmp_l: [0.0; MAX_BLOCK_FRAMES],
            tmp_r: [0.0; MAX_BLOCK_FRAMES],
            out_l: [0.0; MAX_BLOCK_FRAMES],
            out_r: [0.0; MAX_BLOCK_FRAMES],
            meters: [0.0, -120.0, -120.0, -120.0, -120.0, -120.0, 0.0, -60.0, 0.0],
            eq: EqEngine::new(sample_rate),
            comp: Comp76::new(sample_rate),
            echo: Echo501::new(sample_rate),
            imager: Imager2420::new(sample_rate),
            reverb: Reverb480::new(sample_rate),
            limiter: Limiter670::new(sample_rate),
            lufs: LufsMeter::new(sample_rate),
            run_limiter: false,
        }
    }

    pub fn reset(&mut self) {
        self.eq.reset();
        self.comp.reset();
        self.echo.reset();
        self.imager.reset();
        self.reverb.reset();
        self.limiter.reset();
        self.lufs.reset();
        self.meters = [0.0, -120.0, -120.0, -120.0, -120.0, -120.0, 0.0, -60.0, 0.0];
    }

    pub fn reset_meters(&mut self) {
        self.lufs.reset();
        self.meters[1] = -120.0;
        self.meters[2] = -120.0;
        self.meters[3] = -120.0;
        self.meters[4] = -120.0;
        self.meters[5] = -120.0;
    }

    pub fn process(&mut self, frames: usize) {
        let n = frames.min(MAX_BLOCK_FRAMES);
        // 1. 1073 EQ + 7-Band PEQ (in -> tmp)
        self.eq
            .process(&self.in_l, &self.in_r, &mut self.tmp_l, &mut self.tmp_r, n);
        // 2. 76-LN FET Compressor (tmp -> out)
        self.comp
            .process(&self.tmp_l, &self.tmp_r, &mut self.out_l, &mut self.out_r, n);
        // 3. 501 Chorus Echo (out -> tmp)
        self.echo
            .process(&self.out_l, &self.out_r, &mut self.tmp_l, &mut self.tmp_r, n);
        // 4. Vintage Stereo Imager (tmp -> out)
        self.imager
            .process(&self.tmp_l, &self.tmp_r, &mut self.out_l, &mut self.out_r, n);
        // 5. 480L Mastering Reverb (out -> tmp)
        self.reverb
            .process(&self.out_l, &self.out_r, &mut self.tmp_l, &mut self.tmp_r, n);
        // 6. 670 True-Peak Limiter + ITU-R BS.1770-4 LUFS (tmp -> out)
        if self.run_limiter {
            self.limiter
                .process(&self.tmp_l, &self.tmp_r, &mut self.out_l, &mut self.out_r, n);
            self.lufs.process(&self.out_l, &self.out_r, n);
            self.meters[0] = self.limiter.gr_db();
            self.meters[1] = self.lufs.tp_l_db();
            self.meters[2] = self.lufs.tp_r_db();
            self.meters[3] = self.lufs.lufs_m();
            self.meters[4] = self.lufs.lufs_s();
            self.meters[5] = self.lufs.lufs_i();
        } else {
            self.out_l[..n].copy_from_slice(&self.tmp_l[..n]);
            self.out_r[..n].copy_from_slice(&self.tmp_r[..n]);
            self.meters[0] = 0.0;
            self.meters[1] = -120.0;
            self.meters[2] = -120.0;
            self.meters[3] = -120.0;
            self.meters[4] = -120.0;
            self.meters[5] = -120.0;
        }
        self.meters[6] = self.comp.gr_db();
        self.meters[7] = self.echo.level_db();
        self.meters[8] = self.reverb.duck_db();
    }
}

#[no_mangle]
pub extern "C" fn strip_create(sample_rate: f32) -> *mut StripDsp {
    Box::into_raw(Box::new(StripDsp::new(sample_rate)))
}

#[no_mangle]
pub unsafe extern "C" fn strip_destroy(ptr: *mut StripDsp) {
    if !ptr.is_null() {
        drop(Box::from_raw(ptr));
    }
}

#[no_mangle]
pub unsafe extern "C" fn strip_reset(ptr: *mut StripDsp) {
    if let Some(eng) = ptr.as_mut() {
        eng.reset();
    }
}

#[no_mangle]
pub unsafe extern "C" fn strip_reset_meters(ptr: *mut StripDsp) {
    if let Some(eng) = ptr.as_mut() {
        eng.reset_meters();
    }
}

#[no_mangle]
pub unsafe extern "C" fn strip_in_l(ptr: *mut StripDsp) -> *mut f32 {
    if let Some(eng) = ptr.as_mut() {
        eng.in_l.as_mut_ptr()
    } else {
        core::ptr::null_mut()
    }
}

#[no_mangle]
pub unsafe extern "C" fn strip_in_r(ptr: *mut StripDsp) -> *mut f32 {
    if let Some(eng) = ptr.as_mut() {
        eng.in_r.as_mut_ptr()
    } else {
        core::ptr::null_mut()
    }
}

#[no_mangle]
pub unsafe extern "C" fn strip_out_l(ptr: *mut StripDsp) -> *const f32 {
    if let Some(eng) = ptr.as_ref() {
        eng.out_l.as_ptr()
    } else {
        core::ptr::null()
    }
}

#[no_mangle]
pub unsafe extern "C" fn strip_out_r(ptr: *mut StripDsp) -> *const f32 {
    if let Some(eng) = ptr.as_ref() {
        eng.out_r.as_ptr()
    } else {
        core::ptr::null()
    }
}

#[no_mangle]
pub unsafe extern "C" fn strip_meters(ptr: *mut StripDsp) -> *const f32 {
    if let Some(eng) = ptr.as_ref() {
        eng.meters.as_ptr()
    } else {
        core::ptr::null()
    }
}

#[no_mangle]
pub unsafe extern "C" fn strip_latency_samples(ptr: *mut StripDsp) -> u32 {
    if let Some(eng) = ptr.as_ref() {
        if eng.run_limiter {
            eng.limiter.latency_samples()
        } else {
            0
        }
    } else {
        0
    }
}

#[no_mangle]
#[allow(clippy::too_many_arguments)]
pub unsafe extern "C" fn strip_set_1073(
    ptr: *mut StripDsp,
    enabled: i32,
    hp_hz: f32,
    low_hz: f32,
    low_db: f32,
    mid_hz: f32,
    mid_db: f32,
    high_db: f32,
    phase_invert: i32,
    out_db: f32,
    snap: i32,
) {
    if let Some(eng) = ptr.as_mut() {
        eng.eq.set_1073(
            enabled != 0,
            hp_hz,
            low_hz,
            low_db,
            mid_hz,
            mid_db,
            high_db,
            phase_invert != 0,
            out_db,
            snap != 0,
        );
    }
}

#[no_mangle]
pub unsafe extern "C" fn strip_set_peq_enabled(ptr: *mut StripDsp, enabled: i32, snap: i32) {
    if let Some(eng) = ptr.as_mut() {
        eng.eq.set_peq_enabled(enabled != 0, snap != 0);
    }
}

#[no_mangle]
pub unsafe extern "C" fn strip_set_peq_band(
    ptr: *mut StripDsp,
    index: u32,
    kind: i32,
    freq: f32,
    q: f32,
    gain_db: f32,
    snap: i32,
) {
    if let Some(eng) = ptr.as_mut() {
        eng.eq.set_peq_band(
            index as usize,
            FilterKind::from_i32(kind),
            freq,
            q,
            gain_db,
            snap != 0,
        );
    }
}

#[no_mangle]
#[allow(clippy::too_many_arguments)]
pub unsafe extern "C" fn strip_set_comp(
    ptr: *mut StripDsp,
    enabled: i32,
    threshold_db: f32,
    ratio: f32,
    knee_db: f32,
    attack_sec: f32,
    release_sec: f32,
    makeup_db: f32,
    mix: f32,
    snap: i32,
) {
    if let Some(eng) = ptr.as_mut() {
        eng.comp.set_params(
            enabled != 0,
            threshold_db,
            ratio,
            knee_db,
            attack_sec,
            release_sec,
            makeup_db,
            mix,
            snap != 0,
        );
    }
}

#[no_mangle]
#[allow(clippy::too_many_arguments)]
pub unsafe extern "C" fn strip_set_echo(
    ptr: *mut StripDsp,
    enabled: i32,
    direct_sig: i32,
    chorus_on: i32,
    chorus_intensity: f32,
    tape_on: i32,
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
    snap: i32,
) {
    if let Some(eng) = ptr.as_mut() {
        eng.echo.set_params(
            enabled != 0,
            direct_sig != 0,
            chorus_on != 0,
            chorus_intensity,
            tape_on != 0,
            h1_sec,
            h2_sec,
            h3_sec,
            h4_sec,
            m1,
            m2,
            m3,
            m4,
            fb_gain,
            echo_wet,
            spring_ret,
            bass_db,
            treble_db,
            snap != 0,
        );
    }
}

#[no_mangle]
#[allow(clippy::too_many_arguments)]
pub unsafe extern "C" fn strip_set_imager(
    ptr: *mut StripDsp,
    enabled: i32,
    range_val: f32,
    stage_val: f32,
    bigness_val: f32,
    bass_on: i32,
    harmonics_on: i32,
    tube_harmonics_val: f32,
    snap: i32,
) {
    if let Some(eng) = ptr.as_mut() {
        eng.imager.set_params(
            enabled != 0,
            range_val,
            stage_val,
            bigness_val,
            bass_on != 0,
            harmonics_on != 0,
            tube_harmonics_val,
            snap != 0,
        );
    }
}

#[no_mangle]
#[allow(clippy::too_many_arguments)]
pub unsafe extern "C" fn strip_set_reverb(
    ptr: *mut StripDsp,
    enabled: i32,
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
    delta: i32,
    snap: i32,
) {
    if let Some(eng) = ptr.as_mut() {
        eng.reverb.set_params(
            enabled != 0,
            prog_idx,
            rt_mid,
            pre_delay_ms,
            size,
            hf_cut,
            shape,
            mix,
            bass_mult,
            crossover,
            diffusion,
            spin,
            wander,
            hpf,
            lpf,
            eq_slope,
            in_ms,
            out_ms,
            duck_thresh,
            duck_amount,
            width,
            mono_below,
            output_db,
            delta != 0,
            snap != 0,
        );
    }
}

#[no_mangle]
#[allow(clippy::too_many_arguments)]
pub unsafe extern "C" fn strip_set_limiter(
    ptr: *mut StripDsp,
    run_limiter: i32,
    enabled: i32,
    drive_db: f32,
    ceiling_db: f32,
    release_sec: f32,
    warmth: i32,
    snap: i32,
) {
    if let Some(eng) = ptr.as_mut() {
        let next_run = run_limiter != 0;
        if next_run && !eng.run_limiter {
            eng.limiter.reset();
        }
        eng.run_limiter = next_run;
        eng.limiter
            .set_params(enabled != 0, drive_db, ceiling_db, release_sec, warmth != 0);
        if snap != 0 {
            eng.limiter.snap_params();
        }
    }
}

#[no_mangle]
pub unsafe extern "C" fn strip_process(ptr: *mut StripDsp, frames: u32) {
    if let Some(eng) = ptr.as_mut() {
        eng.process(frames as usize);
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn strip_end_to_end_chain_and_latency() {
        let sr = 48000.0;
        let mut s = StripDsp::new(sr);
        // Without limiter running, latency is 0 and signal passes cleanly
        assert_eq!(if s.run_limiter { s.limiter.latency_samples() } else { 0 }, 0);
        s.eq.set_1073(true, 40.0, 60.0, 2.0, 1600.0, 0.0, 2.0, false, 0.0, true);
        s.comp.set_params(true, -18.0, 4.0, 6.0, 0.005, 0.15, 2.0, 1.0, true);
        s.echo.set_params(
            true, true, true, 0.4, true, 0.12, 0.24, 0.36, 1.0, 0.8, 0.0, 0.0, 0.0, 0.4, 0.3, 0.2,
            0.0, 0.0, true,
        );
        s.imager.set_params(true, 5.0, 5.0, 3.0, true, true, 3.0, true);
        s.reverb.set_params(
            true, 0, 2.0, 20.0, 40.0, 7000.0, 55.0, 0.2, 1.1, 600.0, 75.0, 30.0, 35.0, 120.0,
            12000.0, 24, 0.0, 0.0, -24.0, 6.0, 100.0, 120.0, 0.0, false, true,
        );
        s.run_limiter = true;
        s.limiter.set_params(true, 4.0, -1.0, 0.08, true);
        s.limiter.snap_params();
        assert_eq!(s.limiter.latency_samples(), 96);

        let mut max_tp = -120.0_f32;
        let mut max_comp_gr = 0.0_f32;
        let mut max_echo_lvl = -60.0_f32;
        for b in 0..80 {
            for i in 0..128 {
                let t = (b * 128 + i) as f32 / sr;
                let v = 0.7 * (2.0 * core::f32::consts::PI * 440.0 * t).sin();
                s.in_l[i] = v;
                s.in_r[i] = v * 0.9;
            }
            s.process(128);
            for i in 0..128 {
                assert!(s.out_l[i].is_finite() && s.out_r[i].is_finite());
            }
            if b >= 10 {
                max_tp = max_tp.max(s.meters[1]).max(s.meters[2]);
                max_comp_gr = max_comp_gr.max(s.meters[6]);
                max_echo_lvl = max_echo_lvl.max(s.meters[7]);
            }
        }
        assert!(max_tp <= -0.95, "True peak exceeded -1.0 dBTP ceiling: {}", max_tp);
        assert!(max_comp_gr > 1.0, "Expected compressor GR > 1 dB, got {}", max_comp_gr);
        assert!(max_echo_lvl > -20.0, "Expected echo level telemetry > -20 dB, got {}", max_echo_lvl);
    }
}

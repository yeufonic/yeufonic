/* =====================================================================
   Yeufonic Refine Live AudioWorklet Processor (refine-worklet.js)
   Runs Rust WASM STFT spectral cleanup (refine_live_* in rack-dsp.wasm)
   on the Web Audio render thread with 3 sample-aligned stereo outputs:
     output 0: latency-matched Original
     output 1: Refined
     output 2: Removed (Original - Refined)
   Zero heap allocations inside process().
   ===================================================================== */

'use strict';

class YeufonicRefineProcessor extends AudioWorkletProcessor {
  constructor(options) {
    super();
    var opts = (options && options.processorOptions) || {};
    this._ready = false;
    this._exports = null;
    this._memory = null;
    this._memBuf = null;
    this._handle = 0;
    this._latencySamples = 0;

    this._inLPtr = 0;
    this._inRPtr = 0;
    this._origLPtr = 0;
    this._origRPtr = 0;
    this._refLPtr = 0;
    this._refRPtr = 0;
    this._remLPtr = 0;
    this._remRPtr = 0;
    this._profPtr = 0;
    this._spotsPtr = 0;

    this._inLView = null;
    this._inRView = null;
    this._origLView = null;
    this._origRView = null;
    this._refLView = null;
    this._refRView = null;
    this._remLView = null;
    this._remRView = null;

    try {
      var mod = opts.wasmModule;
      if (!mod && opts.wasmBytes) {
        mod = new WebAssembly.Module(opts.wasmBytes);
      }
      if (mod) {
        var inst = new WebAssembly.Instance(mod, {});
        var exp = inst.exports;
        this._exports = exp;
        this._memory = exp.memory;
        this._handle = exp.refine_live_create(sampleRate);
        this._latencySamples = exp.refine_live_latency_samples(this._handle) >>> 0;
        this._inLPtr = exp.refine_live_in_l(this._handle);
        this._inRPtr = exp.refine_live_in_r(this._handle);
        this._origLPtr = exp.refine_live_orig_l(this._handle);
        this._origRPtr = exp.refine_live_orig_r(this._handle);
        this._refLPtr = exp.refine_live_ref_l(this._handle);
        this._refRPtr = exp.refine_live_ref_r(this._handle);
        this._remLPtr = exp.refine_live_rem_l(this._handle);
        this._remRPtr = exp.refine_live_rem_r(this._handle);
        this._profPtr = exp.refine_live_profile_buf(this._handle);
        this._spotsPtr = exp.refine_live_spots_buf ? exp.refine_live_spots_buf(this._handle) : 0;
        this._refreshViews();
        if (opts.initialStrengths) {
          this._applyStrengths(opts.initialStrengths);
        }
        if (opts.initialSpots) {
          this._applySpots(opts.initialSpots);
        }
        this._ready = true;
        this.port.postMessage({ type: 'ready', latencySamples: this._latencySamples });
      }
    } catch (err) {
      this.port.postMessage({ type: 'error', message: String(err && err.message || err) });
    }

    var self = this;
    this.port.onmessage = function (e) {
      var msg = e && e.data;
      if (!msg || !self._ready) { return; }
      if (msg.type === 'strengths') {
        self._applyStrengths(msg.strengths || msg);
      } else if (msg.type === 'spots') {
        self._applySpots(msg.spots);
      } else if (msg.type === 'profile' && msg.data && msg.data.length >= 4102) {
        self._refreshViews();
        var pv = new Float32Array(self._memory.buffer, self._profPtr, 4102);
        pv.set(msg.data.subarray(0, 4102));
        self._exports.refine_live_apply_profile(self._handle);
      } else if (msg.type === 'reset') {
        self._exports.refine_live_reset(self._handle);
        if (self._exports.refine_live_set_transport) {
          self._exports.refine_live_set_transport(
            self._handle,
            Number(msg.startTimeSec) || 0,
            msg.loopEnabled ? 1 : 0,
            Number(msg.loopStart) || 0,
            Number(msg.loopEnd) || 0
          );
        }
      }
    };
  }

  _refreshViews() {
    if (!this._memory || this._memBuf === this._memory.buffer) { return; }
    var buf = this._memory.buffer;
    this._memBuf = buf;
    this._inLView = new Float32Array(buf, this._inLPtr, 512);
    this._inRView = new Float32Array(buf, this._inRPtr, 512);
    this._origLView = new Float32Array(buf, this._origLPtr, 512);
    this._origRView = new Float32Array(buf, this._origRPtr, 512);
    this._refLView = new Float32Array(buf, this._refLPtr, 512);
    this._refRView = new Float32Array(buf, this._refRPtr, 512);
    this._remLView = new Float32Array(buf, this._remLPtr, 512);
    this._remRView = new Float32Array(buf, this._remRPtr, 512);
  }

  _applyStrengths(s) {
    if (!this._exports || !this._handle || !s) { return; }
    this._exports.refine_live_set_strengths(
      this._handle,
      Number(s.squeaks) || 0,
      Number(s.tones) || 0,
      Number(s.shimmer) || 0,
      Number(s.haze) || 0,
      Number(s.sibilance) || 0,
      Number(s.harsh) || 0
    );
  }

  _applySpots(spots) {
    if (!this._exports || !this._handle || !this._spotsPtr || !this._exports.refine_live_apply_spots) {
      return;
    }
    var arr = Array.isArray(spots) ? spots : [];
    var n = Math.min(arr.length, 16);
    if (n > 0) {
      var view = new Float32Array(this._memory.buffer, this._spotsPtr, n * 7);
      for (var i = 0; i < n; i++) {
        var sp = arr[i] || {};
        var off = i * 7;
        view[off] = Number(sp.start) || 0;
        view[off + 1] = Number(sp.end) || 0;
        view[off + 2] = Number(sp.lo_hz) || 1000;
        view[off + 3] = Number(sp.hi_hz) || 2000;
        view[off + 4] = Number(sp.depth) || 0;
        view[off + 5] = sp.whole ? 1 : 0;
        view[off + 6] = sp.on === false ? 0 : 1;
      }
    }
    this._exports.refine_live_apply_spots(this._handle, n);
  }

  process(inputs, outputs) {
    var outOrig = outputs[0];
    var outRef = outputs[1];
    var outRem = outputs[2];
    if (!outOrig || outOrig.length === 0) { return true; }
    var frames = outOrig[0].length;

    var input = inputs[0];
    var inL = (input && input.length > 0) ? input[0] : null;
    var inR = (input && input.length > 1) ? input[1] : inL;

    if (!this._ready || frames > 512) {
      if (inL) { outOrig[0].set(inL); } else { outOrig[0].fill(0); }
      if (outOrig[1]) { if (inR) { outOrig[1].set(inR); } else { outOrig[1].fill(0); } }
      if (outRef && outRef[0]) { outRef[0].set(outOrig[0]); }
      if (outRef && outRef[1]) { outRef[1].set(outOrig[1] || outOrig[0]); }
      if (outRem && outRem[0]) { outRem[0].fill(0); }
      if (outRem && outRem[1]) { outRem[1].fill(0); }
      return true;
    }

    this._refreshViews();
    if (inL) { this._inLView.set(inL); } else { this._inLView.fill(0, 0, frames); }
    if (inR) { this._inRView.set(inR); } else { this._inRView.fill(0, 0, frames); }

    this._exports.refine_live_process(this._handle, frames);
    this._refreshViews();

    outOrig[0].set(this._origLView.subarray(0, frames));
    if (outOrig[1]) { outOrig[1].set(this._origRView.subarray(0, frames)); }
    if (outRef && outRef[0]) { outRef[0].set(this._refLView.subarray(0, frames)); }
    if (outRef && outRef[1]) { outRef[1].set(this._refRView.subarray(0, frames)); }
    if (outRem && outRem[0]) { outRem[0].set(this._remLView.subarray(0, frames)); }
    if (outRem && outRem[1]) { outRem[1].set(this._remRView.subarray(0, frames)); }

    return true;
  }
}

registerProcessor('yeufonic-refine-dsp', YeufonicRefineProcessor);

/* =====================================================================
   Yeufonic Mastering Rack AudioWorklet Processors (rack-worklet.js)
   Runs compiled Rust WASM DSP (rack-dsp.wasm) on the Web Audio render thread.
   - yeufonic-rack-strip: Unified 7-stage mastering strip (DS-201 Noise Suppressor
     & Gate -> 1073 -> 7-Band PEQ -> 76-LN Comp -> 501 Chorus Echo -> Stereo Imager
     -> 480L Reverb -> 670 Limiter + ITU-R BS.1770-4 LUFS/dBTP) in a single hop.
   - yeufonic-rack-dsp: Standalone 670 True-Peak Limiter + LUFS meter used
     post-Space when 3D Space HRTF processing is active.
   Zero allocations in process(); synchronous instantiation from pre-compiled
   WebAssembly.Module so OfflineAudioContext is ready on sample 0.
   ===================================================================== */

'use strict';

var GATE_FOCUS_MAP = {
  hiss: 0,
  broad: 1,
  hum_hiss: 2
};

var EQ_KIND_MAP = {
  bypass: 0,
  lowcut: 1,
  highpass: 1,
  highcut: 2,
  lowpass: 2,
  lowshelf: 3,
  highshelf: 4,
  notch: 5,
  peaking: 6,
  bell: 6
};

var REVERB_PROG_MAP = {
  large_hall: 0,
  random_hall: 1,
  rich_plate: 2,
  ambience: 3,
  small_stage: 4,
  cathedral: 5
};

class YeufonicRackDspProcessor extends AudioWorkletProcessor {
  constructor(options) {
    super();
    var opts = (options && options.processorOptions) || {};
    this._offline = Boolean(opts.offline);
    this._ready = false;
    this._exports = null;
    this._memory = null;
    this._memBuf = null;
    this._handle = 0;
    this._inLPtr = 0;
    this._inRPtr = 0;
    this._outLPtr = 0;
    this._outRPtr = 0;
    this._metersPtr = 0;
    this._inLView = null;
    this._inRView = null;
    this._outLView = null;
    this._outRView = null;
    this._metersView = null;
    this._meterTick = 0;
    this._grPeak = 0;
    this._tpLPeak = -120;
    this._tpRPeak = -120;
    this._latencySamples = 0;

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
        this._handle = exp.dsp_create(sampleRate);
        this._inLPtr = exp.dsp_in_l(this._handle);
        this._inRPtr = exp.dsp_in_r(this._handle);
        this._outLPtr = exp.dsp_out_l(this._handle);
        this._outRPtr = exp.dsp_out_r(this._handle);
        this._metersPtr = exp.dsp_meters(this._handle);
        this._latencySamples = exp.dsp_latency_samples(this._handle) >>> 0;
        this._refreshViews();
        if (opts.initialParams) {
          this._applyParams(opts.initialParams, true);
        }
        this._ready = true;
        if (!this._offline) {
          this.port.postMessage({ type: 'ready', latencySamples: this._latencySamples });
        }
      }
    } catch (err) {
      if (!this._offline) {
        this.port.postMessage({ type: 'error', message: String(err && err.message || err) });
      }
    }

    var self = this;
    this.port.onmessage = function (e) {
      var msg = e && e.data;
      if (!msg || !self._ready) { return; }
      if (msg.type === 'params') {
        self._applyParams(msg, Boolean(msg.snap));
      } else if (msg.type === 'reset') {
        self._exports.dsp_reset(self._handle);
        self._grPeak = 0;
        self._tpLPeak = -120;
        self._tpRPeak = -120;
      } else if (msg.type === 'resetMeters') {
        self._exports.dsp_reset_meters(self._handle);
        self._tpLPeak = -120;
        self._tpRPeak = -120;
      }
    };
  }

  _refreshViews() {
    if (!this._memory || this._memBuf === this._memory.buffer) { return; }
    var buf = this._memory.buffer;
    this._memBuf = buf;
    this._inLView = new Float32Array(buf, this._inLPtr, 512);
    this._inRView = new Float32Array(buf, this._inRPtr, 512);
    this._outLView = new Float32Array(buf, this._outLPtr, 512);
    this._outRView = new Float32Array(buf, this._outRPtr, 512);
    this._metersView = new Float32Array(buf, this._metersPtr, 6);
  }

  _applyParams(p, snap) {
    if (!this._exports || !this._handle) { return; }
    var enabled = p.enabled ? 1 : 0;
    var drive = Number.isFinite(p.drive) ? p.drive : 0;
    var ceiling = Number.isFinite(p.ceiling) ? p.ceiling : -0.1;
    var release = Number.isFinite(p.release) ? p.release : 0.08;
    var warmth = p.warmth ? 1 : 0;
    this._exports.dsp_set_limiter(
      this._handle,
      enabled,
      drive,
      ceiling,
      release,
      warmth,
      snap ? 1 : 0
    );
  }

  process(inputs, outputs) {
    var output = outputs[0];
    if (!output || output.length === 0) { return true; }
    var outL = output[0];
    var outR = output.length > 1 ? output[1] : null;
    var frames = outL.length;

    var input = inputs[0];
    var inL = (input && input.length > 0) ? input[0] : null;
    var inR = (input && input.length > 1) ? input[1] : inL;

    if (!this._ready || frames > 512) {
      if (inL) { outL.set(inL); } else { outL.fill(0); }
      if (outR) {
        if (inR) { outR.set(inR); } else { outR.fill(0); }
      }
      return true;
    }

    this._refreshViews();

    if (inL) {
      this._inLView.set(inL);
    } else {
      this._inLView.fill(0, 0, frames);
    }
    if (inR) {
      this._inRView.set(inR);
    } else {
      this._inRView.fill(0, 0, frames);
    }

    this._exports.dsp_process(this._handle, frames);
    this._refreshViews();

    if (outR) {
      outL.set(this._outLView.subarray(0, frames));
      outR.set(this._outRView.subarray(0, frames));
    } else {
      for (var i = 0; i < frames; i++) {
        outL[i] = 0.5 * (this._outLView[i] + this._outRView[i]);
      }
    }

    if (!this._offline) {
      var m = this._metersView;
      if (m[0] > this._grPeak) { this._grPeak = m[0]; }
      if (m[1] > this._tpLPeak) { this._tpLPeak = m[1]; }
      if (m[2] > this._tpRPeak) { this._tpRPeak = m[2]; }
      this._meterTick += 1;
      if (this._meterTick >= 12) {
        this._meterTick = 0;
        this.port.postMessage({
          type: 'meters',
          gr: this._grPeak,
          tpL: this._tpLPeak,
          tpR: this._tpRPeak,
          lufsM: m[3],
          lufsS: m[4],
          lufsI: m[5]
        });
        this._grPeak = 0;
        this._tpLPeak = -120;
        this._tpRPeak = -120;
      }
    }

    return true;
  }
}

registerProcessor('yeufonic-rack-dsp', YeufonicRackDspProcessor);

class YeufonicRackStripProcessor extends AudioWorkletProcessor {
  constructor(options) {
    super();
    var opts = (options && options.processorOptions) || {};
    this._offline = Boolean(opts.offline);
    this._ready = false;
    this._exports = null;
    this._memory = null;
    this._memBuf = null;
    this._handle = 0;
    this._inLPtr = 0;
    this._inRPtr = 0;
    this._outLPtr = 0;
    this._outRPtr = 0;
    this._metersPtr = 0;
    this._inLView = null;
    this._inRView = null;
    this._outLView = null;
    this._outRView = null;
    this._metersView = null;
    this._meterTick = 0;
    this._grPeak = 0;
    this._tpLPeak = -120;
    this._tpRPeak = -120;
    this._compGrPeak = 0;
    this._echoLvlPeak = -60;
    this._revDuckPeak = 0;
    this._gateGrPeak = 0;
    this._denoiseGrPeak = 0;
    this._gateState = 2;
    this._latencySamples = 0;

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
        this._handle = exp.strip_create(sampleRate);
        this._inLPtr = exp.strip_in_l(this._handle);
        this._inRPtr = exp.strip_in_r(this._handle);
        this._outLPtr = exp.strip_out_l(this._handle);
        this._outRPtr = exp.strip_out_r(this._handle);
        this._metersPtr = exp.strip_meters(this._handle);
        this._refreshViews();
        if (opts.initialParams) {
          this._applyParams(opts.initialParams, true);
        }
        this._latencySamples = exp.strip_latency_samples(this._handle) >>> 0;
        this._ready = true;
        if (!this._offline) {
          this.port.postMessage({ type: 'ready', latencySamples: this._latencySamples });
        }
      }
    } catch (err) {
      if (!this._offline) {
        this.port.postMessage({ type: 'error', message: String(err && err.message || err) });
      }
    }

    var self = this;
    this.port.onmessage = function (e) {
      var msg = e && e.data;
      if (!msg || !self._ready) { return; }
      if (msg.type === 'params') {
        self._applyParams(msg, Boolean(msg.snap));
      } else if (msg.type === 'reset') {
        self._exports.strip_reset(self._handle);
        self._grPeak = 0;
        self._tpLPeak = -120;
        self._tpRPeak = -120;
        self._compGrPeak = 0;
        self._echoLvlPeak = -60;
        self._revDuckPeak = 0;
        self._gateGrPeak = 0;
        self._denoiseGrPeak = 0;
        self._gateState = 2;
      } else if (msg.type === 'resetMeters') {
        self._exports.strip_reset_meters(self._handle);
        self._tpLPeak = -120;
        self._tpRPeak = -120;
      }
    };
  }

  _refreshViews() {
    if (!this._memory || this._memBuf === this._memory.buffer) { return; }
    var buf = this._memory.buffer;
    this._memBuf = buf;
    this._inLView = new Float32Array(buf, this._inLPtr, 512);
    this._inRView = new Float32Array(buf, this._inRPtr, 512);
    this._outLView = new Float32Array(buf, this._outLPtr, 512);
    this._outRView = new Float32Array(buf, this._outRPtr, 512);
    this._metersView = new Float32Array(buf, this._metersPtr, 12);
  }

  _applyParams(p, snap) {
    if (!this._exports || !this._handle) { return; }
    var exp = this._exports;
    var h = this._handle;
    var sFlag = snap ? 1 : 0;

    if (p.gate && exp.strip_set_gate) {
      var gt = p.gate;
      var focusIdx = GATE_FOCUS_MAP[gt.denoiseFocus] !== undefined ? GATE_FOCUS_MAP[gt.denoiseFocus] : 1;
      var modeIdx = gt.mode === 'gate' ? 1 : 0;
      exp.strip_set_gate(
        h,
        gt.enabled ? 1 : 0,
        gt.denoiseOn !== false ? 1 : 0,
        Number.isFinite(gt.denoiseAmount) ? gt.denoiseAmount : 0.40,
        Number.isFinite(gt.denoiseFloor) ? gt.denoiseFloor : -48,
        focusIdx,
        gt.gateOn !== false ? 1 : 0,
        modeIdx,
        Number.isFinite(gt.threshold) ? gt.threshold : -42,
        Number.isFinite(gt.range) ? gt.range : -24,
        Number.isFinite(gt.ratio) ? gt.ratio : 3,
        Number.isFinite(gt.hysteresis) ? gt.hysteresis : 4,
        Number.isFinite(gt.attack) ? gt.attack : 0.002,
        Number.isFinite(gt.hold) ? gt.hold : 0.045,
        Number.isFinite(gt.release) ? gt.release : 0.180,
        Number.isFinite(gt.scHpf) ? gt.scHpf : 80,
        Number.isFinite(gt.scLpf) ? gt.scLpf : 12000,
        gt.scListen ? 1 : 0,
        sFlag
      );
    }

    if (p.eq1073) {
      var e = p.eq1073;
      exp.strip_set_1073(
        h,
        e.enabled ? 1 : 0,
        Number.isFinite(e.hp) ? e.hp : 20,
        Number.isFinite(e.lowFreq) ? e.lowFreq : 60,
        Number.isFinite(e.lowGain) ? e.lowGain : 0,
        Number.isFinite(e.midFreq) ? e.midFreq : 1600,
        Number.isFinite(e.midGain) ? e.midGain : 0,
        Number.isFinite(e.highGain) ? e.highGain : 0,
        e.phase ? 1 : 0,
        Number.isFinite(e.outLevel) ? e.outLevel : 0,
        sFlag
      );
    }

    if (p.peq) {
      var peq = p.peq;
      exp.strip_set_peq_enabled(h, peq.enabled ? 1 : 0, sFlag);
      var bands = peq.bands || [];
      for (var i = 0; i < 7; i++) {
        var b = bands[i];
        var kind = (b && b.on) ? (EQ_KIND_MAP[b.type] || 6) : 0;
        var freq = (b && Number.isFinite(b.freq)) ? b.freq : 1000;
        var q = (b && Number.isFinite(b.q)) ? b.q : 1.0;
        var gain = (b && Number.isFinite(b.gain)) ? b.gain : 0;
        exp.strip_set_peq_band(h, i, kind, freq, q, gain, sFlag);
      }
    }

    if (p.comp) {
      var c = p.comp;
      exp.strip_set_comp(
        h,
        c.enabled ? 1 : 0,
        Number.isFinite(c.threshold) ? c.threshold : -18,
        Number.isFinite(c.ratio) ? c.ratio : 4,
        Number.isFinite(c.knee) ? c.knee : 10,
        Number.isFinite(c.attack) ? c.attack : 0.015,
        Number.isFinite(c.release) ? c.release : 0.25,
        Number.isFinite(c.makeup) ? c.makeup : 0,
        Number.isFinite(c.mix) ? c.mix : 1.0,
        sFlag
      );
    }

    if (p.echo) {
      var ec = p.echo;
      exp.strip_set_echo(
        h,
        ec.enabled ? 1 : 0,
        ec.directSig !== false ? 1 : 0,
        ec.chorusOn ? 1 : 0,
        Number.isFinite(ec.chorusIntensity) ? ec.chorusIntensity : 0,
        ec.tapeOn ? 1 : 0,
        Number.isFinite(ec.h1) ? ec.h1 : 0.116,
        Number.isFinite(ec.h2) ? ec.h2 : 0.232,
        Number.isFinite(ec.h3) ? ec.h3 : 0.348,
        Number.isFinite(ec.h4) ? ec.h4 : 1.055,
        Number.isFinite(ec.m1) ? ec.m1 : 0,
        Number.isFinite(ec.m2) ? ec.m2 : 0,
        Number.isFinite(ec.m3) ? ec.m3 : 0,
        Number.isFinite(ec.m4) ? ec.m4 : 0,
        Number.isFinite(ec.fbGain) ? ec.fbGain : 0,
        Number.isFinite(ec.echoWet) ? ec.echoWet : 0,
        Number.isFinite(ec.springRet) ? ec.springRet : 0,
        Number.isFinite(ec.bass) ? ec.bass : 0,
        Number.isFinite(ec.treble) ? ec.treble : 0,
        sFlag
      );
    }

    if (p.imager) {
      var im = p.imager;
      exp.strip_set_imager(
        h,
        im.enabled ? 1 : 0,
        Number.isFinite(im.range) ? im.range : 5,
        Number.isFinite(im.stage) ? im.stage : 5,
        Number.isFinite(im.bigness) ? im.bigness : 1,
        im.bass ? 1 : 0,
        im.harmonics ? 1 : 0,
        Number.isFinite(im.tubeHarmonics) ? im.tubeHarmonics : 1,
        sFlag
      );
    }

    if (p.reverb) {
      var rv = p.reverb;
      var progIdx = REVERB_PROG_MAP[rv.program] !== undefined ? REVERB_PROG_MAP[rv.program] : 0;
      exp.strip_set_reverb(
        h,
        rv.enabled ? 1 : 0,
        progIdx,
        Number.isFinite(rv.rtMid) ? rv.rtMid : 2.4,
        Number.isFinite(rv.preDelay) ? rv.preDelay : 28,
        Number.isFinite(rv.size) ? rv.size : 42,
        Number.isFinite(rv.hfCut) ? rv.hfCut : 6500,
        Number.isFinite(rv.shape) ? rv.shape : 55,
        Number.isFinite(rv.mix) ? rv.mix : 0.04,
        Number.isFinite(rv.bassMult) ? rv.bassMult : 1.2,
        Number.isFinite(rv.crossover) ? rv.crossover : 650,
        Number.isFinite(rv.diffusion) ? rv.diffusion : 78,
        Number.isFinite(rv.spin) ? rv.spin : 35,
        Number.isFinite(rv.wander) ? rv.wander : 40,
        Number.isFinite(rv.hpf) ? rv.hpf : 120,
        Number.isFinite(rv.lpf) ? rv.lpf : 12000,
        Number(rv.eqSlope) === 12 ? 12 : 24,
        Number.isFinite(rv.inMS) ? rv.inMS : 0,
        Number.isFinite(rv.outMS) ? rv.outMS : 0,
        Number.isFinite(rv.duckThresh) ? rv.duckThresh : -24,
        Number.isFinite(rv.duckAmount) ? rv.duckAmount : 0,
        Number.isFinite(rv.width) ? rv.width : 100,
        Number.isFinite(rv.monoBelow) ? rv.monoBelow : 120,
        Number.isFinite(rv.output) ? rv.output : 0,
        rv.delta ? 1 : 0,
        sFlag
      );
    }

    if (p.limit) {
      var lim = p.limit;
      exp.strip_set_limiter(
        h,
        lim.runLimiter ? 1 : 0,
        lim.enabled ? 1 : 0,
        Number.isFinite(lim.drive) ? lim.drive : 0,
        Number.isFinite(lim.ceiling) ? lim.ceiling : -0.1,
        Number.isFinite(lim.release) ? lim.release : 0.08,
        lim.warmth ? 1 : 0,
        sFlag
      );
    }
  }

  process(inputs, outputs) {
    var output = outputs[0];
    if (!output || output.length === 0) { return true; }
    var outL = output[0];
    var outR = output.length > 1 ? output[1] : null;
    var frames = outL.length;

    var input = inputs[0];
    var inL = (input && input.length > 0) ? input[0] : null;
    var inR = (input && input.length > 1) ? input[1] : inL;

    if (!this._ready || frames > 512) {
      if (inL) { outL.set(inL); } else { outL.fill(0); }
      if (outR) {
        if (inR) { outR.set(inR); } else { outR.fill(0); }
      }
      return true;
    }

    this._refreshViews();

    if (inL) {
      this._inLView.set(inL);
    } else {
      this._inLView.fill(0, 0, frames);
    }
    if (inR) {
      this._inRView.set(inR);
    } else {
      this._inRView.fill(0, 0, frames);
    }

    this._exports.strip_process(this._handle, frames);
    this._refreshViews();

    if (outR) {
      outL.set(this._outLView.subarray(0, frames));
      outR.set(this._outRView.subarray(0, frames));
    } else {
      for (var i = 0; i < frames; i++) {
        outL[i] = 0.5 * (this._outLView[i] + this._outRView[i]);
      }
    }

    if (!this._offline) {
      var m = this._metersView;
      if (m[0] > this._grPeak) { this._grPeak = m[0]; }
      if (m[1] > this._tpLPeak) { this._tpLPeak = m[1]; }
      if (m[2] > this._tpRPeak) { this._tpRPeak = m[2]; }
      if (m[6] > this._compGrPeak) { this._compGrPeak = m[6]; }
      if (m[7] > this._echoLvlPeak) { this._echoLvlPeak = m[7]; }
      if (m[8] > this._revDuckPeak) { this._revDuckPeak = m[8]; }
      if (m[9] > this._gateGrPeak) { this._gateGrPeak = m[9]; }
      if (m[10] > this._denoiseGrPeak) { this._denoiseGrPeak = m[10]; }
      this._gateState = m[11];
      this._meterTick += 1;
      if (this._meterTick >= 10) {
        this._meterTick = 0;
        this.port.postMessage({
          type: 'meters',
          gr: this._grPeak,
          tpL: this._tpLPeak,
          tpR: this._tpRPeak,
          lufsM: m[3],
          lufsS: m[4],
          lufsI: m[5],
          compGr: this._compGrPeak,
          echoDb: this._echoLvlPeak,
          revDuckDb: this._revDuckPeak,
          gateGr: this._gateGrPeak,
          denoiseGr: this._denoiseGrPeak,
          gateState: this._gateState
        });
        this._grPeak = 0;
        this._tpLPeak = -120;
        this._tpRPeak = -120;
        this._compGrPeak = 0;
        this._echoLvlPeak = -60;
        this._revDuckPeak = 0;
        this._gateGrPeak = 0;
        this._denoiseGrPeak = 0;
      }
    }

    return true;
  }
}

registerProcessor('yeufonic-rack-strip', YeufonicRackStripProcessor);

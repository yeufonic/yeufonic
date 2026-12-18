/* =====================================================================
   Yeufonic Mastering Rack AudioWorklet Processor (rack-worklet.js)
   Runs compiled Rust WASM DSP (rack-dsp.wasm) on the Web Audio render thread.
   Zero allocations in process(); synchronous instantiation from pre-compiled
   WebAssembly.Module so OfflineAudioContext is ready on sample 0.
   ===================================================================== */

'use strict';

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

    // Refresh views in case WASM memory ever grew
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

class YeufonicRackEqProcessor extends AudioWorkletProcessor {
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
    this._inLView = null;
    this._inRView = null;
    this._outLView = null;
    this._outRView = null;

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
        this._handle = exp.eq_create(sampleRate);
        this._inLPtr = exp.eq_in_l(this._handle);
        this._inRPtr = exp.eq_in_r(this._handle);
        this._outLPtr = exp.eq_out_l(this._handle);
        this._outRPtr = exp.eq_out_r(this._handle);
        this._refreshViews();
        if (opts.initialParams) {
          this._applyParams(opts.initialParams, true);
        }
        this._ready = true;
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
        self._exports.eq_reset(self._handle);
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
  }

  _applyParams(p, snap) {
    if (!this._exports || !this._handle) { return; }
    var sFlag = snap ? 1 : 0;
    if (p.eq1073) {
      var e = p.eq1073;
      this._exports.eq_set_1073(
        this._handle,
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
      var peqOn = peq.enabled ? 1 : 0;
      this._exports.eq_set_peq_enabled(this._handle, peqOn, sFlag);
      var bands = peq.bands || [];
      for (var i = 0; i < 7; i++) {
        var b = bands[i];
        var kind = (b && b.on) ? (EQ_KIND_MAP[b.type] || 6) : 0;
        var freq = (b && Number.isFinite(b.freq)) ? b.freq : 1000;
        var q = (b && Number.isFinite(b.q)) ? b.q : 1.0;
        var gain = (b && Number.isFinite(b.gain)) ? b.gain : 0;
        this._exports.eq_set_peq_band(this._handle, i, kind, freq, q, gain, sFlag);
      }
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

    this._exports.eq_process(this._handle, frames);
    this._refreshViews();

    if (outR) {
      outL.set(this._outLView.subarray(0, frames));
      outR.set(this._outRView.subarray(0, frames));
    } else {
      for (var i = 0; i < frames; i++) {
        outL[i] = 0.5 * (this._outLView[i] + this._outRView[i]);
      }
    }

    return true;
  }
}

registerProcessor('yeufonic-rack-eq', YeufonicRackEqProcessor);

class YeufonicRackCompProcessor extends AudioWorkletProcessor {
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
    this._inLView = null;
    this._inRView = null;
    this._outLView = null;
    this._outRView = null;
    this._meterTick = 0;
    this._grPeak = 0;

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
        this._handle = exp.comp_create(sampleRate);
        this._inLPtr = exp.comp_in_l(this._handle);
        this._inRPtr = exp.comp_in_r(this._handle);
        this._outLPtr = exp.comp_out_l(this._handle);
        this._outRPtr = exp.comp_out_r(this._handle);
        this._refreshViews();
        if (opts.initialParams) {
          this._applyParams(opts.initialParams, true);
        }
        this._ready = true;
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
        self._exports.comp_reset(self._handle);
        self._grPeak = 0;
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
  }

  _applyParams(p, snap) {
    if (!this._exports || !this._handle) { return; }
    this._exports.comp_set_params(
      this._handle,
      p.enabled ? 1 : 0,
      Number.isFinite(p.threshold) ? p.threshold : -18,
      Number.isFinite(p.ratio) ? p.ratio : 4,
      Number.isFinite(p.knee) ? p.knee : 10,
      Number.isFinite(p.attack) ? p.attack : 0.015,
      Number.isFinite(p.release) ? p.release : 0.25,
      Number.isFinite(p.makeup) ? p.makeup : 0,
      Number.isFinite(p.mix) ? p.mix : 1.0,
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

    this._exports.comp_process(this._handle, frames);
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
      var gr = this._exports.comp_gr_db(this._handle);
      if (gr > this._grPeak) { this._grPeak = gr; }
      this._meterTick += 1;
      if (this._meterTick >= 10) {
        this._meterTick = 0;
        this.port.postMessage({ type: 'gr', gr: this._grPeak });
        this._grPeak = 0;
      }
    }

    return true;
  }
}

registerProcessor('yeufonic-rack-comp', YeufonicRackCompProcessor);

class YeufonicRackEchoProcessor extends AudioWorkletProcessor {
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
    this._inLView = null;
    this._inRView = null;
    this._outLView = null;
    this._outRView = null;
    this._meterTick = 0;
    this._lvlPeak = -60;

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
        this._handle = exp.echo_create(sampleRate);
        this._inLPtr = exp.echo_in_l(this._handle);
        this._inRPtr = exp.echo_in_r(this._handle);
        this._outLPtr = exp.echo_out_l(this._handle);
        this._outRPtr = exp.echo_out_r(this._handle);
        this._refreshViews();
        if (opts.initialParams) {
          this._applyParams(opts.initialParams, true);
        }
        this._ready = true;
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
        self._exports.echo_reset(self._handle);
        self._lvlPeak = -60;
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
  }

  _applyParams(p, snap) {
    if (!this._exports || !this._handle) { return; }
    this._exports.echo_set_params(
      this._handle,
      p.enabled ? 1 : 0,
      p.directSig !== false ? 1 : 0,
      p.chorusOn ? 1 : 0,
      Number.isFinite(p.chorusIntensity) ? p.chorusIntensity : 0,
      p.tapeOn ? 1 : 0,
      Number.isFinite(p.h1) ? p.h1 : 0.116,
      Number.isFinite(p.h2) ? p.h2 : 0.232,
      Number.isFinite(p.h3) ? p.h3 : 0.348,
      Number.isFinite(p.h4) ? p.h4 : 1.055,
      Number.isFinite(p.m1) ? p.m1 : 0,
      Number.isFinite(p.m2) ? p.m2 : 0,
      Number.isFinite(p.m3) ? p.m3 : 0,
      Number.isFinite(p.m4) ? p.m4 : 0,
      Number.isFinite(p.fbGain) ? p.fbGain : 0,
      Number.isFinite(p.echoWet) ? p.echoWet : 0,
      Number.isFinite(p.springRet) ? p.springRet : 0,
      Number.isFinite(p.bass) ? p.bass : 0,
      Number.isFinite(p.treble) ? p.treble : 0,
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

    this._exports.echo_process(this._handle, frames);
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
      var lvl = this._exports.echo_level_db(this._handle);
      if (lvl > this._lvlPeak) { this._lvlPeak = lvl; }
      this._meterTick += 1;
      if (this._meterTick >= 10) {
        this._meterTick = 0;
        this.port.postMessage({ type: 'level', db: this._lvlPeak });
        this._lvlPeak = -60;
      }
    }

    return true;
  }
}

registerProcessor('yeufonic-rack-echo', YeufonicRackEchoProcessor);

class YeufonicRackImagerProcessor extends AudioWorkletProcessor {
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
    this._inLView = null;
    this._inRView = null;
    this._outLView = null;
    this._outRView = null;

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
        this._handle = exp.imager_create(sampleRate);
        this._inLPtr = exp.imager_in_l(this._handle);
        this._inRPtr = exp.imager_in_r(this._handle);
        this._outLPtr = exp.imager_out_l(this._handle);
        this._outRPtr = exp.imager_out_r(this._handle);
        this._refreshViews();
        if (opts.initialParams) {
          this._applyParams(opts.initialParams, true);
        }
        this._ready = true;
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
        self._exports.imager_reset(self._handle);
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
  }

  _applyParams(p, snap) {
    if (!this._exports || !this._handle) { return; }
    this._exports.imager_set_params(
      this._handle,
      p.enabled ? 1 : 0,
      Number.isFinite(p.range) ? p.range : 5,
      Number.isFinite(p.stage) ? p.stage : 5,
      Number.isFinite(p.bigness) ? p.bigness : 1,
      p.bass ? 1 : 0,
      p.harmonics ? 1 : 0,
      Number.isFinite(p.tubeHarmonics) ? p.tubeHarmonics : 1,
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

    this._exports.imager_process(this._handle, frames);
    this._refreshViews();

    if (outR) {
      outL.set(this._outLView.subarray(0, frames));
      outR.set(this._outRView.subarray(0, frames));
    } else {
      for (var i = 0; i < frames; i++) {
        outL[i] = 0.5 * (this._outLView[i] + this._outRView[i]);
      }
    }

    return true;
  }
}

registerProcessor('yeufonic-rack-imager', YeufonicRackImagerProcessor);

var REVERB_PROG_MAP = {
  large_hall: 0,
  random_hall: 1,
  rich_plate: 2,
  ambience: 3,
  small_stage: 4,
  cathedral: 5
};

class YeufonicRackReverbProcessor extends AudioWorkletProcessor {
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
    this._inLView = null;
    this._inRView = null;
    this._outLView = null;
    this._outRView = null;
    this._meterTick = 0;
    this._duckPeak = 0;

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
        this._handle = exp.reverb_create(sampleRate);
        this._inLPtr = exp.reverb_in_l(this._handle);
        this._inRPtr = exp.reverb_in_r(this._handle);
        this._outLPtr = exp.reverb_out_l(this._handle);
        this._outRPtr = exp.reverb_out_r(this._handle);
        this._refreshViews();
        if (opts.initialParams) {
          this._applyParams(opts.initialParams, true);
        }
        this._ready = true;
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
        self._exports.reverb_reset(self._handle);
        self._duckPeak = 0;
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
  }

  _applyParams(p, snap) {
    if (!this._exports || !this._handle) { return; }
    var progIdx = REVERB_PROG_MAP[p.program] !== undefined ? REVERB_PROG_MAP[p.program] : 0;
    this._exports.reverb_set_params(
      this._handle,
      p.enabled ? 1 : 0,
      progIdx,
      Number.isFinite(p.rtMid) ? p.rtMid : 2.4,
      Number.isFinite(p.preDelay) ? p.preDelay : 28,
      Number.isFinite(p.size) ? p.size : 42,
      Number.isFinite(p.hfCut) ? p.hfCut : 6500,
      Number.isFinite(p.shape) ? p.shape : 55,
      Number.isFinite(p.mix) ? p.mix : 0.04,
      Number.isFinite(p.bassMult) ? p.bassMult : 1.2,
      Number.isFinite(p.crossover) ? p.crossover : 650,
      Number.isFinite(p.diffusion) ? p.diffusion : 78,
      Number.isFinite(p.spin) ? p.spin : 35,
      Number.isFinite(p.wander) ? p.wander : 40,
      Number.isFinite(p.hpf) ? p.hpf : 120,
      Number.isFinite(p.lpf) ? p.lpf : 12000,
      Number(p.eqSlope) === 12 ? 12 : 24,
      Number.isFinite(p.inMS) ? p.inMS : 0,
      Number.isFinite(p.outMS) ? p.outMS : 0,
      Number.isFinite(p.duckThresh) ? p.duckThresh : -24,
      Number.isFinite(p.duckAmount) ? p.duckAmount : 0,
      Number.isFinite(p.width) ? p.width : 100,
      Number.isFinite(p.monoBelow) ? p.monoBelow : 120,
      Number.isFinite(p.output) ? p.output : 0,
      p.delta ? 1 : 0,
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

    this._exports.reverb_process(this._handle, frames);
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
      var d = this._exports.reverb_duck_db(this._handle);
      if (d > this._duckPeak) { this._duckPeak = d; }
      this._meterTick += 1;
      if (this._meterTick >= 10) {
        this._meterTick = 0;
        this.port.postMessage({ type: 'duck', db: this._duckPeak });
        this._duckPeak = 0;
      }
    }

    return true;
  }
}

registerProcessor('yeufonic-rack-reverb', YeufonicRackReverbProcessor);

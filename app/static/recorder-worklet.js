/* =====================================================================
   Yeufonic Mic Capture AudioWorklet Processor (recorder-worklet.js)
   Captures mono microphone/instrument PCM on the dedicated Web Audio render
   thread, eliminating main-thread UI-paint dropouts from ScriptProcessorNode.
   Applies a transparent 10 Hz DC blocker and transfers fixed Float32Array
   chunks to the main thread via zero-copy transferable ArrayBuffers.
   ===================================================================== */

'use strict';

class YeufonicMicCaptureProcessor extends AudioWorkletProcessor {
  constructor(options) {
    super();
    var opts = (options && options.processorOptions) || {};
    var requested = Number(opts.chunkSize);
    this._chunkSize = (Number.isFinite(requested) && requested >= 128 && requested <= 16384)
      ? Math.floor(requested)
      : 1024;
    this._buf = new Float32Array(this._chunkSize);
    this._pos = 0;
    this._capturing = false;
    this._closed = false;

    // 1st-order high-pass DC blocker (-3 dB at 10 Hz, <0.05 dB loss at 50 Hz+)
    var sr = (typeof sampleRate === 'number' && sampleRate > 0) ? sampleRate : 48000;
    this._dcR = Math.exp(-2 * Math.PI * 10 / sr);
    this._dcX1 = 0;
    this._dcY1 = 0;

    var self = this;
    this.port.onmessage = function (ev) {
      var msg = ev && ev.data;
      if (!msg) { return; }
      if (msg.type === 'start') {
        self._buf = new Float32Array(self._chunkSize);
        self._pos = 0;
        self._dcX1 = 0;
        self._dcY1 = 0;
        self._capturing = true;
      } else if (msg.type === 'stop') {
        self._capturing = false;
        self._flush(true);
      } else if (msg.type === 'close') {
        self._capturing = false;
        self._closed = true;
      }
    };
  }

  _flush(isFinal) {
    if (this._pos > 0) {
      var slice = this._buf.slice(0, this._pos);
      this._pos = 0;
      this.port.postMessage({ type: 'pcm', samples: slice, final: Boolean(isFinal) }, [slice.buffer]);
    } else if (isFinal) {
      this.port.postMessage({ type: 'flushed' });
    }
  }

  process(inputs) {
    if (this._closed) { return false; }
    if (!this._capturing) { return true; }

    var input = inputs[0];
    if (!input || input.length === 0) { return true; }
    var ch0 = input[0];
    if (!ch0 || ch0.length === 0) { return true; }

    var r = this._dcR;
    var x1 = this._dcX1;
    var y1 = this._dcY1;
    var buf = this._buf;
    var pos = this._pos;
    var size = this._chunkSize;

    for (var i = 0; i < ch0.length; i++) {
      var x = ch0[i];
      if (!Number.isFinite(x)) { x = 0; }
      var y = x - x1 + r * y1;
      x1 = x;
      y1 = y;
      buf[pos++] = y;
      if (pos >= size) {
        var ready = buf;
        buf = new Float32Array(size);
        pos = 0;
        this.port.postMessage({ type: 'pcm', samples: ready, final: false }, [ready.buffer]);
      }
    }

    this._dcX1 = x1;
    this._dcY1 = y1;
    this._buf = buf;
    this._pos = pos;
    return true;
  }
}

registerProcessor('yeufonic-mic-capture', YeufonicMicCaptureProcessor);

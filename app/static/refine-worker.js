/* =====================================================================
   Yeufonic Refine Analyzer Web Worker (refine-worker.js)
   Runs Rust WASM RefineAnalyzer (refine_an_* in rack-dsp.wasm) off the
   main UI thread:
     1. Computes whole-song spectral profile once on open.
     2. Caches complex STFT grids for whole song (<=1600 cols) and zoomed
        loop (<=800 cols).
     3. Renders instant Refined/Removed spectrograms, "Taken out" marks,
        and RMS loudness levels on every slider tweak with zero FFTs.
   ===================================================================== */

'use strict';

var WHICH_MAP = { original: 0, refined: 1, removed: 2 };
var CHAN_MAP = { stereo: 0, mid: 1, side: 2, left: 3, right: 4 };
var BINS = 1025;
var SPEC_ROWS = 512;
var MARKS_COLS = 400;

var exp = null;
var handle = 0;
var currentSongId = null;
var lastSpotsSig = '';

function syncSpots(spots) {
  if (!exp || !handle || !exp.refine_an_spots_buf || !exp.refine_an_apply_spots) { return; }
  var arr = Array.isArray(spots) ? spots : [];
  var n = Math.min(arr.length, 16);
  var parts = [];
  for (var i = 0; i < n; i++) {
    var sp = arr[i] || {};
    parts.push(
      (Number(sp.start) || 0).toFixed(3),
      (Number(sp.end) || 0).toFixed(3),
      (Number(sp.lo_hz) || 0).toFixed(1),
      (Number(sp.hi_hz) || 0).toFixed(1),
      (Number(sp.depth) || 0).toFixed(1),
      sp.whole ? '1' : '0',
      sp.on === false ? '0' : '1'
    );
  }
  var sig = parts.join(',');
  if (sig === lastSpotsSig) { return; }
  lastSpotsSig = sig;
  if (n > 0) {
    var ptr = exp.refine_an_spots_buf(handle);
    var view = new Float32Array(exp.memory.buffer, ptr, n * 7);
    for (var j = 0; j < n; j++) {
      var s = arr[j] || {};
      var off = j * 7;
      view[off] = Number(s.start) || 0;
      view[off + 1] = Number(s.end) || 0;
      view[off + 2] = Number(s.lo_hz) || 1000;
      view[off + 3] = Number(s.hi_hz) || 2000;
      view[off + 4] = Number(s.depth) || 0;
      view[off + 5] = s.whole ? 1 : 0;
      view[off + 6] = s.on === false ? 0 : 1;
    }
  }
  exp.refine_an_apply_spots(handle, n);
}

function ensureWasm(wasmModule, wasmUrl) {
  if (exp) { return Promise.resolve(exp); }
  if (wasmModule) {
    var inst = new WebAssembly.Instance(wasmModule, {});
    exp = inst.exports;
    return Promise.resolve(exp);
  }
  return fetch(wasmUrl)
    .then(function (res) {
      if (!res.ok) { throw new Error('WASM fetch failed: ' + res.status); }
      return res.arrayBuffer();
    })
    .then(function (bytes) { return WebAssembly.instantiate(bytes, {}); })
    .then(function (res) {
      exp = res.instance.exports;
      return exp;
    });
}

function packProfile() {
  var buf = exp.memory.buffer;
  var out = new Float32Array(BINS * 4 + 2);
  out.set(new Float32Array(buf, exp.refine_an_profile_mid_floor(handle), BINS), 0);
  out.set(new Float32Array(buf, exp.refine_an_profile_mid_tone(handle), BINS), BINS);
  out.set(new Float32Array(buf, exp.refine_an_profile_side_floor(handle), BINS), BINS * 2);
  out.set(new Float32Array(buf, exp.refine_an_profile_side_tone(handle), BINS), BINS * 3);
  out[BINS * 4] = exp.refine_an_sib_usual(handle);
  out[BINS * 4 + 1] = exp.refine_an_harsh_usual(handle);
  return out;
}

self.onmessage = function (ev) {
  var msg = ev && ev.data;
  if (!msg) { return; }

  if (msg.type === 'loadSong') {
    ensureWasm(msg.wasmModule, msg.wasmUrl)
      .then(function () {
        if (handle) {
          exp.refine_an_destroy(handle);
          handle = 0;
        }
        var sr = Number(msg.sampleRate) || 48000;
        handle = exp.refine_an_create(sr);
        var left = msg.left;
        var right = msg.right || left;
        var n = Math.min(left.length, right.length);
        exp.refine_an_alloc_audio(handle, n);
        var buf = exp.memory.buffer;
        new Float32Array(buf, exp.refine_an_left_ptr(handle), n).set(left.subarray(0, n));
        new Float32Array(buf, exp.refine_an_right_ptr(handle), n).set(right.subarray(0, n));
        exp.refine_an_init_song(handle, msg.maxCols || 1600);
        currentSongId = msg.songId;
        lastSpotsSig = '';

        var profile = packProfile();
        var origLevelDb = exp.refine_an_orig_level_db(handle);
        var seconds = n / sr;
        var topHz = exp.refine_an_spec_top_hz(handle);
        self.postMessage(
          {
            type: 'songReady',
            songId: msg.songId,
            profile: profile,
            origLevelDb: origLevelDb,
            seconds: seconds,
            topHz: topHz
          },
          [profile.buffer]
        );
      })
      .catch(function (err) {
        self.postMessage({ type: 'error', songId: msg.songId, message: String(err && err.message || err) });
      });
    return;
  }

  if (!exp || !handle || msg.songId !== currentSongId) {
    return;
  }

  if (msg.type === 'setLoop') {
    try {
      exp.refine_an_set_loop(handle, Number(msg.start) || 0, Number(msg.end) || 0, msg.maxCols || 800);
      self.postMessage({ type: 'loopReady', songId: msg.songId, start: msg.start, end: msg.end });
    } catch (err) {
      self.postMessage({ type: 'error', songId: msg.songId, message: String(err && err.message || err) });
    }
    return;
  }

  if (msg.type === 'renderView') {
    try {
      syncSpots(msg.spots);
      var s = msg.strengths || {};
      var wIdx = WHICH_MAP[msg.which] !== undefined ? WHICH_MAP[msg.which] : 0;
      var cIdx = CHAN_MAP[msg.channel] !== undefined ? CHAN_MAP[msg.channel] : 0;
      var useLoop = msg.useLoop ? 1 : 0;
      exp.refine_an_render_view(
        handle,
        useLoop,
        Number(s.squeaks) || 0,
        Number(s.tones) || 0,
        Number(s.shimmer) || 0,
        Number(s.haze) || 0,
        Number(s.sibilance) || 0,
        Number(s.harsh) || 0,
        wIdx,
        cIdx
      );
      var cols = exp.refine_an_spec_cols(handle) >>> 0;
      var buf = exp.memory.buffer;
      var specLen = SPEC_ROWS * cols;
      var bytes = new Uint8Array(specLen);
      if (specLen > 0) {
        bytes.set(new Uint8Array(buf, exp.refine_an_spec_ptr(handle), specLen));
      }
      var lv = new Float32Array(buf, exp.refine_an_levels_ptr(handle), 3);
      var levels = { original: lv[0], refined: lv[1], removed: lv[2] };
      var marks = null;
      if (!useLoop) {
        var mv = new Float32Array(buf, exp.refine_an_marks_ptr(handle), MARKS_COLS);
        marks = Array.prototype.slice.call(mv);
      }
      self.postMessage(
        {
          type: 'viewReady',
          reqId: msg.reqId,
          songId: msg.songId,
          useLoop: Boolean(useLoop),
          which: msg.which,
          channel: msg.channel,
          bytes: bytes,
          columns: cols,
          rows: SPEC_ROWS,
          seconds: exp.refine_an_spec_seconds(handle),
          top: exp.refine_an_spec_top_hz(handle),
          marks: marks,
          levels: levels
        },
        [bytes.buffer]
      );
    } catch (err) {
      self.postMessage({ type: 'error', reqId: msg.reqId, songId: msg.songId, message: String(err && err.message || err) });
    }
  }
};

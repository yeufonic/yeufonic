/* ============================================================================
   Refine: clean a take of the artefacts a neural render can leave (squeaks, whistles, a glassy shimmer, hiss), and
   hear the take, the refined take and what was taken out against each other.  A spike (feature/refine): the server
   does the work (app/refine.py); this page chooses the fixes, plays the three in step and draws their spectrograms.

   Drag across the spectrogram to loop a stretch: the loop is refined again as the settings change (the server sends
   the stretch's original, refined and removed sound together), played from memory in step, and drawn here, zoomed
   in, from those same samples.  The whole song is refined with the Refine button, and kept from there.
   ============================================================================ */
(function () {
  'use strict';

  var FIXES = [
    { id: 'squeaks', name: 'Squeaks and chirps', hint: 'Short, high squeals and whistles that come and go' },
    { id: 'tones', name: 'Steady whistles', hint: 'A thin tone that hangs over the whole song' },
    { id: 'shimmer', name: 'Glassy shimmer', hint: 'A metallic, swirling sparkle in the top end' },
    { id: 'haze', name: 'Hiss and haze', hint: 'A wash of noise under the music, often wide in the stereo' },
    { id: 'sibilance', name: 'Sharp S sounds', hint: 'S and SH sounds that jump out of the voice' },
    { id: 'harsh', name: 'Harsh upper mids', hint: 'A hard, tiring edge where the voice and guitars are brightest' }
  ];
  var PRESETS = [
    { id: 'light', name: 'Gentle', hint: 'A gentle pass for a take that is nearly there' },
    { id: 'balanced', name: 'Balanced', hint: 'Every fix at a moderate strength: a good first try' },
    { id: 'firm', name: 'Firm', hint: 'Every fix strongly, for a rough render. Check the Removed track' },
    { id: 'extreme', name: 'Extreme', hint: 'Every fix far past Firm, for a badly damaged render. Check the Removed track' }
  ];
  var WHICH = ['original', 'refined', 'removed'];
  // The words for each, asked for when the page is drawn (the locale is known then), and written out so the
  // locale catalog finds them.
  function words(id) {
    return {
      squeaks: [t('Squeaks and chirps'), t('Short, high squeals and whistles that come and go')],
      tones: [t('Steady whistles'), t('A thin tone that hangs over the whole song')],
      shimmer: [t('Glassy shimmer'), t('A metallic, swirling sparkle in the top end')],
      haze: [t('Hiss and haze'), t('A wash of noise under the music, often wide in the stereo')],
      sibilance: [t('Sharp S sounds'), t('S and SH sounds that jump out of the voice')],
      harsh: [t('Harsh upper mids'), t('A hard, tiring edge where the voice and guitars are brightest')],
      light: [t('Gentle'), t('A gentle pass for a take that is nearly there')],
      balanced: [t('Balanced'), t('Every fix at a moderate strength: a good first try')],
      firm: [t('Firm'), t('Every fix strongly, for a rough render. Check the Removed track')],
      extreme: [t('Extreme'), t('Every fix far past Firm, for a badly damaged render. Check the Removed track')],
      original: [t('Original')],
      refined: [t('Refined')],
      removed: [t('Removed')]
    }[id];
  }
  var PALETTES = {
    ember: [[0, 4, 3, 10], [0.22, 34, 10, 66], [0.45, 120, 28, 109], [0.66, 214, 72, 82], [0.84, 247, 170, 80], [1, 255, 244, 200]],
    ice: [[0, 3, 6, 14], [0.3, 12, 40, 90], [0.6, 20, 140, 160], [0.85, 150, 230, 220], [1, 245, 255, 255]],
    grey: [[0, 0, 0, 0], [1, 255, 255, 255]]
  };
  var MIN_LOOP = 0.25;      // seconds: a shorter drag is a click
  var MAX_LOOP = 30;
  var MAX_SPOTS = 16;
  var MAX_SPOT_DEPTH = 36;
  var SPEC_ROWS = 512;
  var FFT = 2048;

  // ------------------------------------------------------------------ Rust WASM Refine Loader
  var WasmRefine = (function () {
    var query = '';
    try {
      var scriptEl = document.querySelector && document.querySelector('script[src*="refine.js"]');
      if (scriptEl && scriptEl.src) {
        var qi = scriptEl.src.indexOf('?');
        if (qi !== -1) { query = scriptEl.src.slice(qi); }
      }
    } catch (e) {}
    var WORKLET_URL = '/static/refine-worklet.js' + query;
    var WORKER_URL = '/static/refine-worker.js' + query;
    var WASM_URL = '/static/wasm/rack-dsp.wasm' + query;
    var modulePromise = null;
    var ctxMap = typeof WeakMap === 'function' ? new WeakMap() : null;

    function supported(ctx) {
      var hasApi = typeof window.AudioWorkletNode === 'function' &&
        typeof WebAssembly === 'object' &&
        typeof window.Worker === 'function' &&
        window.isSecureContext !== false;
      if (!hasApi) { return false; }
      if (!ctx) {
        var AC = window.AudioContext || window.webkitAudioContext;
        return Boolean(AC && AC.prototype && ('audioWorklet' in AC.prototype));
      }
      return Boolean(ctx.audioWorklet && typeof ctx.audioWorklet.addModule === 'function');
    }

    function loadModule() {
      if (window.Rack && window.Rack.wasmDsp && typeof window.Rack.wasmDsp.loadModule === 'function') {
        return window.Rack.wasmDsp.loadModule();
      }
      if (modulePromise) { return modulePromise; }
      modulePromise = fetch(WASM_URL)
        .then(function (res) {
          if (!res.ok) { throw new Error('WASM fetch failed: ' + res.status); }
          return res.arrayBuffer();
        })
        .then(function (bytes) { return WebAssembly.compile(bytes); })
        .catch(function (err) {
          modulePromise = null;
          throw err;
        });
      return modulePromise;
    }

    function ensureWorklet(ctx) {
      if (!supported(ctx)) { return Promise.resolve(false); }
      if (ctxMap && ctxMap.has(ctx)) { return ctxMap.get(ctx); }
      var p = ctx.audioWorklet.addModule(WORKLET_URL).then(function () { return true; }).catch(function (err) {
        if (ctxMap) { ctxMap.delete(ctx); }
        throw err;
      });
      if (ctxMap) { ctxMap.set(ctx, p); }
      return p;
    }

    return {
      WORKLET_URL: WORKLET_URL,
      WORKER_URL: WORKER_URL,
      WASM_URL: WASM_URL,
      supported: supported,
      loadModule: loadModule,
      ensureWorklet: ensureWorklet
    };
  })();

  var R = {
    open: false, take: null, mode: 'ear', preset: null, most: 2,
    strengths: { squeaks: 0.6, tones: 0.5, shimmer: 0.5, haze: 0.4, sibilance: 0, harsh: 0 },
    on: { squeaks: true, tones: true, shimmer: true, haze: true, sibilance: false, harsh: false },
    presets: null, result: null, which: 'original', busy: false,
    view: { channel: 'stereo', scale: 'log', range: 24000, floor: -100, palette: 'ember' },
    match: true, lift: false, specCache: {}, ctx: null, gains: {}, media: {}, playing: false, raf: 0, lut: null,
    // The loop: {start, end} in seconds; its sound (three stereo AudioBuffers), what is playing it, and the time on
    // the audio clock at which it was at its start.
    loop: null, zoom: true, bufs: null, bufLevels: null, sources: [], loopT0: 0, loopAsk: 0, loopVersion: 0, loopAbort: null,
    // Interactive spectrogram target boxes (time x frequency spectral cuts)
    tool: 'loop', spots: [], selectedSpotId: null, spotSeq: 0, dragSpot: null, spotEdit: null,
    specCacheKeys: [],
    // Live Rust WASM Refine state (AudioWorklet for real-time audio + Worker for instant spectrograms)
    wasmMode: false, wasmReady: false, wasmLoading: false, wasmSongId: 0, wasmAbort: null,
    wasmWorklet: null, wasmWorker: null, wasmSrc: null, origBuf: null,
    wasmLatencySec: 0, wasmT0: 0, wasmStartPos: 0, wasmPos: 0, handoffFromMain: null,
    wasmLevels: null, wasmMarks: null, wasmLastData: null, wasmLoopKey: '', wasmViewReq: 0, wasmViewInFlight: false, wasmViewQueued: false,
    // The take's mastering, heard on Original and Refined when asked (off at first: the fixes are judged on the
    // render as it is).  `bus` carries those two through the take's normalisation match (`normGain` + peak guard)
    // into the rack or straight to `outVol` (the player volume/mute knob); Removed goes straight to `outVol`.
    bus: null, normIn: null, normShaper: null, normOut: null, outVol: null,
    origMixGain: null, vocalMixer: null, vocalParts: null, vocalLoading: null, vocalSources: [], vocalActive: false,
    rackOn: false, rackUserTouched: false, rackGraph: null, rackReqId: 0, rackBuilding: null, hasRack: false,
    // Each take's settings, refine, loop and view as they were left, so going back to a take finds them again.
    kept: {}
  };

  function esc(s) { return typeof window.esc === 'function' ? window.esc(s) : String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function el(id) { return document.getElementById(id); }
  function clockOf(sec, fine) {
    sec = Math.max(0, sec || 0);
    var m = Math.floor(sec / 60), s = sec - m * 60;
    var whole = Math.floor(s);
    return m + ':' + (fine ? (s < 10 ? '0' : '') + s.toFixed(1) : (whole < 10 ? '0' : '') + whole);
  }

  // ------------------------------------------------------------------ the page
  function build() {
    var shell = el('refine-shell');
    shell.innerHTML =
      '<header class="refine-head">' +
        '<div class="refine-title"><span class="refine-mark">' + esc(t('Refine')) + '</span>' +
        '<span class="refine-take" id="refine-take-name"></span></div>' +
        '<button type="button" class="refine-close" id="refine-close" title="' + esc(t('Close (Esc)')) + '" aria-label="' + esc(t('Close')) + '">×</button>' +
      '</header>' +
      '<div class="refine-body">' +
        '<aside class="refine-side">' +
          '<div class="refine-side-scroll">' +
          '<div class="refine-tabs" role="tablist">' +
            '<button type="button" data-rmode="ear">' + esc(t('By ear')) + '</button>' +
            '<button type="button" data-rmode="song">' + esc(t('Whole song')) + '</button>' +
          '</div>' +
          '<p class="refine-lead muted small" id="refine-lead"></p>' +
          '<div class="refine-fixes" id="refine-fixes"></div>' +
          '<div class="refine-presets" id="refine-presets"></div>' +
          '<div class="refine-spots hidden" id="refine-spots"></div>' +
          '</div>' +
          '<div class="refine-actions">' +
            '<button type="button" class="primary" id="refine-keep">' + esc(t('Keep as a new take')) + '</button>' +
            '<span class="refine-said muted small" id="refine-said"></span>' +
          '</div>' +
        '</aside>' +
        '<section class="refine-main">' +
          '<div class="refine-ab">' +
            '<div class="refine-transport">' +
              '<button type="button" class="refine-tbtn" id="refine-home" title="' + esc(t('Return to start (Home)')) + '" aria-label="' + esc(t('Return to start (Home)')) + '">' +
                '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M7 5h2.4v14H7z"/><path d="M19 5v14l-9-7z"/></svg>' +
              '</button>' +
              '<button type="button" class="refine-tbtn" id="refine-back" title="' + esc(t('Back 10 seconds')) + '" aria-label="' + esc(t('Back 10 seconds')) + '">' +
                '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M11 5L6 9l5 4"/><path d="M6 9h7a6 6 0 110 12H9"/></svg>' +
              '</button>' +
              '<button type="button" class="refine-play" id="refine-play" title="' + esc(t('Play or pause (Space)')) + '">▶</button>' +
              '<button type="button" class="refine-tbtn" id="refine-fwd" title="' + esc(t('Forward 10 seconds')) + '" aria-label="' + esc(t('Forward 10 seconds')) + '">' +
                '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M13 5l5 4-5 4"/><path d="M18 9h-7a6 6 0 100 12h4"/></svg>' +
              '</button>' +
            '</div>' +
            '<div class="refine-switch" role="radiogroup">' +
              WHICH.map(function (w, i) {
                return '<button type="button" data-rwhich="' + w + '" title="' + esc(t('Key {n}', { n: i + 1 })) + '">' +
                  esc(words(w)[0]) + '</button>';
              }).join('') +
            '</div>' +
            '<span class="refine-time" id="refine-time">0:00 / 0:00</span>' +
            '<span class="refine-stale hidden" id="refine-stale"></span>' +
            '<label class="refine-check" title="' + esc(t('Play Original and Refined at the same loudness, so the quieter one does not sound worse just for being quieter')) + '">' +
              '<input type="checkbox" id="refine-match" checked> ' + esc(t('Same loudness')) + '</label>' +
            '<label class="refine-check" title="' + esc(t('Play what was taken out 12 dB louder, to hear it better')) + '">' +
              '<input type="checkbox" id="refine-lift"> ' + esc(t('Lift Removed')) + '</label>' +
            '<label class="refine-check hidden" id="refine-rack-box" title="' + esc(t('Hear Original and Refined through this take\'s mastering rack, as they will sound in the player. Removed is always heard as it is.')) + '">' +
              '<input type="checkbox" id="refine-rack"> ' + esc(t('Through the mastering')) + '</label>' +
          '</div>' +
          '<div class="refine-loopbar" id="refine-loopbar">' +
            '<div class="refine-tool-seg" role="group">' +
              '<button type="button" data-rtool="loop" class="active">' + esc(t('Loop')) + '</button>' +
              '<button type="button" data-rtool="target">' + esc(t('Target')) + '</button>' +
            '</div>' +
            '<span class="refine-loop-what" id="refine-loop-what"></span>' +
            '<label class="refine-check hidden" id="refine-zoom-box"><input type="checkbox" id="refine-zoom" checked> ' + esc(t('Zoom to the loop')) + '</label>' +
            '<button type="button" class="refine-loop-clear hidden" id="refine-loop-clear">' + esc(t('Whole song')) + '</button>' +
            '<span class="refine-loop-busy muted small" id="refine-loop-busy"></span>' +
          '</div>' +
          '<div class="refine-spec" id="refine-spec-wrap">' +
            '<div class="refine-axis" id="refine-axis"></div>' +
            '<canvas id="refine-spec"></canvas>' +
            '<div class="refine-sel hidden" id="refine-sel"></div>' +
            '<div class="refine-spots-layer" id="refine-spots-layer"></div>' +
            '<div class="refine-spot-draft hidden" id="refine-spot-draft"></div>' +
            '<div class="refine-playhead" id="refine-playhead"></div>' +
            '<div class="refine-hover muted small hidden" id="refine-hover"></div>' +
            '<div class="refine-wait muted hidden" id="refine-wait"></div>' +
          '</div>' +
          '<div class="refine-marks-row"><span class="refine-marks-label muted small">' + esc(t('Taken out')) + '</span>' +
            '<canvas id="refine-marks" class="refine-marks"></canvas></div>' +
          '<div class="refine-view">' +
            viewSelect('channel', t('Channel'), [['stereo', t('Stereo')], ['mid', t('Mid')], ['side', t('Side')], ['left', t('Left')], ['right', t('Right')]]) +
            viewSelect('scale', t('Frequency'), [['log', t('Logarithmic')], ['linear', t('Linear')]]) +
            viewSelect('range', t('Up to'), [['24000', '24 kHz'], ['16000', '16 kHz'], ['12000', '12 kHz'], ['5000', '5 kHz']]) +
            viewSelect('floor', t('Quietest'), [['-60', '−60 dB'], ['-80', '−80 dB'], ['-100', '−100 dB'], ['-120', '−120 dB']]) +
            viewSelect('palette', t('Colours'), [['ember', t('Ember')], ['ice', t('Ice')], ['grey', t('Grey')]]) +
          '</div>' +
          '<p class="refine-tip muted small" id="refine-tip"></p>' +
        '</section>' +
      '</div>';
    if (typeof window.windowJobPill === 'function') {
      var rPill = window.windowJobPill('refine-job');
      var rTitle = shell.querySelector('.refine-title');
      if (rPill && rTitle) { rTitle.insertAdjacentElement('afterend', rPill); }
    }
    Array.prototype.forEach.call(shell.querySelectorAll('[data-rview]'), function (sel) { sel.value = String(R.view[sel.dataset.rview]); });
    wire(shell);
  }

  function viewSelect(key, label, options) {
    return '<label class="refine-select"><span class="muted small">' + esc(label) + '</span><select data-rview="' + key + '">' +
      options.map(function (o) { return '<option value="' + o[0] + '">' + esc(o[1]) + '</option>'; }).join('') + '</select></label>';
  }

  function paintSide() {
    var ear = R.mode === 'ear';
    Array.prototype.forEach.call(document.querySelectorAll('[data-rmode]'), function (b) {
      b.classList.toggle('active', b.dataset.rmode === R.mode);
    });
    el('refine-lead').textContent = ear
      ? t('Turn on what you hear, and set how hard each fix works. Past 100% a fix goes further than it is meant to, to hear what it takes.')
      : t('One setting for every fix at once. It sets the sliders in By ear, to fine-tune from there.');
    el('refine-fixes').classList.toggle('hidden', !ear);
    el('refine-presets').classList.toggle('hidden', ear);
    var top = Math.round(R.most * 100);
    el('refine-fixes').innerHTML = FIXES.map(function (f) {
      var on = R.on[f.id], v = Math.round((R.strengths[f.id] || 0) * 100);
      return '<div class="refine-fix' + (on ? ' on' : '') + (v > 100 ? ' over' : '') + '">' +
        '<button type="button" class="refine-fix-name" data-rfix="' + f.id + '" aria-pressed="' + on + '">' + esc(words(f.id)[0]) + '</button>' +
        '<input type="range" min="0" max="' + top + '" step="5" value="' + v + '" data-rstrength="' + f.id + '"' + (on ? '' : ' disabled') + '>' +
        '<span class="refine-fix-val">' + (on ? v + '%' : t('Off')) + '</span>' +
        '<span class="refine-fix-hint muted small">' + esc(words(f.id)[1]) + '</span></div>';
    }).join('');
    el('refine-presets').innerHTML = PRESETS.map(function (p) {
      return '<button type="button" class="refine-preset' + (R.preset === p.id ? ' active' : '') + '" data-rpreset="' + p.id + '">' +
        '<span class="refine-preset-name">' + esc(words(p.id)[0]) + '</span><span class="refine-preset-hint muted small">' + esc(words(p.id)[1]) + '</span></button>';
    }).join('');
    paintSpotsList();
  }

  function fmtHzShort(hz) {
    hz = Math.round(hz || 0);
    if (hz >= 1000) {
      var k = hz / 1000;
      return (k >= 10 ? k.toFixed(1) : k.toFixed(2)).replace(/\.?0+$/, '') + 'k';
    }
    return hz + ' Hz';
  }

  function fmtHzRange(lo, hi) {
    if (hi >= 1000 && lo >= 1000) {
      var a = (lo / 1000).toFixed(lo >= 10000 ? 1 : 2).replace(/\.?0+$/, '');
      var b = (hi / 1000).toFixed(hi >= 10000 ? 1 : 2).replace(/\.?0+$/, '');
      return a + '\u2013' + b + ' kHz';
    }
    return fmtHzShort(lo) + '\u2013' + fmtHzShort(hi);
  }

  function cleanSpotsList(raw) {
    var out = [];
    if (!Array.isArray(raw)) { return out; }
    for (var i = 0; i < Math.min(raw.length, MAX_SPOTS); i++) {
      var item = raw[i];
      if (!item || typeof item !== 'object') { continue; }
      var start = Math.max(0, Number(item.start) || 0);
      var end = Math.max(start, Number(item.end) || start);
      var lo = Math.max(30, Math.min(23500, Number(item.lo_hz) || 1000));
      var hi = Math.max(lo + 20, Math.min(24000, Number(item.hi_hz) || (lo + 500)));
      var depth = Math.max(0, Math.min(MAX_SPOT_DEPTH, item.depth !== undefined ? Number(item.depth) : 18));
      var whole = Boolean(item.whole);
      var on = item.on !== false;
      if (!whole && end - start < 0.02) { continue; }
      out.push({
        id: ++R.spotSeq,
        start: Math.round(start * 1000) / 1000,
        end: Math.round(end * 1000) / 1000,
        lo_hz: Math.round(lo * 10) / 10,
        hi_hz: Math.round(hi * 10) / 10,
        depth: Math.round(depth * 10) / 10,
        whole: whole,
        on: on
      });
    }
    return out;
  }

  function exportSpots() {
    return R.spots.slice(0, MAX_SPOTS).map(function (sp) {
      return {
        start: Math.round(sp.start * 1000) / 1000,
        end: Math.round(sp.end * 1000) / 1000,
        lo_hz: Math.round(sp.lo_hz * 10) / 10,
        hi_hz: Math.round(sp.hi_hz * 10) / 10,
        depth: Math.round(sp.depth * 10) / 10,
        whole: Boolean(sp.whole),
        on: sp.on !== false
      };
    });
  }

  function sameSpots(a, b) {
    a = Array.isArray(a) ? a : [];
    b = Array.isArray(b) ? b : [];
    if (a.length !== b.length) { return false; }
    for (var i = 0; i < a.length; i++) {
      var x = a[i], y = b[i];
      if (Boolean(x.whole) !== Boolean(y.whole) || (x.on !== false) !== (y.on !== false)) { return false; }
      if (Math.abs((x.start || 0) - (y.start || 0)) > 0.005) { return false; }
      if (Math.abs((x.end || 0) - (y.end || 0)) > 0.005) { return false; }
      if (Math.abs((x.lo_hz || 0) - (y.lo_hz || 0)) > 1) { return false; }
      if (Math.abs((x.hi_hz || 0) - (y.hi_hz || 0)) > 1) { return false; }
      if (Math.abs((x.depth || 0) - (y.depth || 0)) > 0.2) { return false; }
    }
    return true;
  }

  function storedRefinedJson(wanted, spots) {
    var anyFix = FIXES.some(function (f) { return wanted[f.id] > 0; });
    if (!anyFix && (!spots || !spots.length)) { return null; }
    var payload = Object.assign({}, wanted);
    if (spots && spots.length) { payload.spots = spots; }
    return JSON.stringify(payload);
  }

  function paintSpotsList() {
    var wrap = el('refine-spots');
    if (!wrap) { return; }
    var show = R.spots.length > 0 || R.tool === 'target';
    wrap.classList.toggle('hidden', !show);
    if (!show) { wrap.innerHTML = ''; return; }
    var head = '<div class="refine-spots-head">' +
      '<span class="refine-spots-title">' + esc(t('Targeted cuts')) +
      (R.spots.length ? ' <span class="refine-spots-cnt">' + R.spots.length + '</span>' : '') + '</span>' +
      (R.spots.length > 1 ? '<button type="button" class="refine-spots-clear" data-rspots-clear="1">' + esc(t('Clear')) + '</button>' : '') +
      '</div>';
    if (!R.spots.length) {
      wrap.innerHTML = head + '<p class="refine-spots-empty muted small">' +
        esc(t('Drag a box on the spectrogram to remove a frequency range, or Shift+drag anytime.')) + '</p>';
      return;
    }
    wrap.innerHTML = head + R.spots.map(function (sp) {
      var sel = sp.id === R.selectedSpotId;
      var rangeTxt = sp.whole ? t('Whole song') : (clockOf(sp.start, true) + '\u2013' + clockOf(sp.end, true));
      var dVal = Math.round(sp.depth);
      return '<div class="refine-spot-item' + (sp.on ? ' on' : '') + (sel ? ' selected' : '') + '" data-rspot-row="' + sp.id + '">' +
        '<div class="refine-spot-top">' +
          '<button type="button" class="refine-spot-toggle" data-rspot-on="' + sp.id + '" aria-pressed="' + Boolean(sp.on) + '">' +
            '<span class="refine-spot-freq">' + esc(fmtHzRange(sp.lo_hz, sp.hi_hz)) + '</span>' +
            '<span class="refine-spot-span muted small">' + esc(rangeTxt) + '</span>' +
          '</button>' +
          '<button type="button" class="refine-spot-whole' + (sp.whole ? ' active' : '') + '" data-rspot-whole="' + sp.id + '" title="' + esc(t('Whole song')) + '">' + esc(t('All')) + '</button>' +
          '<button type="button" class="refine-spot-del" data-rspot-del="' + sp.id + '" title="' + esc(t('Delete')) + '" aria-label="' + esc(t('Delete')) + '">\u00d7</button>' +
        '</div>' +
        '<div class="refine-spot-bounds">' +
          '<input type="number" class="refine-spot-hz" min="30" max="23500" step="25" value="' + Math.round(sp.lo_hz) + '" data-rspot-lo="' + sp.id + '" aria-label="Low Hz">' +
          '<span class="muted small">\u2013</span>' +
          '<input type="number" class="refine-spot-hz" min="50" max="24000" step="25" value="' + Math.round(sp.hi_hz) + '" data-rspot-hi="' + sp.id + '" aria-label="High Hz">' +
          '<span class="muted small">Hz</span>' +
        '</div>' +
        '<div class="refine-spot-ctrl">' +
          '<span class="muted small">' + esc(t('Depth')) + '</span>' +
          '<input type="range" min="0" max="' + MAX_SPOT_DEPTH + '" step="1" value="' + dVal + '" data-rspot-depth="' + sp.id + '"' + (sp.on ? '' : ' disabled') + '>' +
          '<span class="refine-spot-val">' + (sp.on ? ('\u2212' + dVal + ' dB') : t('Off')) + '</span>' +
        '</div>' +
      '</div>';
    }).join('');
  }

  // What is applied: the By ear settings, which a preset sets (and the sliders then fine-tune).
  function asked() {
    var out = {};
    FIXES.forEach(function (f) { out[f.id] = R.on[f.id] ? R.strengths[f.id] : 0; });
    return out;
  }

  function sameAsked(a, b) {
    return FIXES.every(function (f) { return Math.abs((a[f.id] || 0) - (b[f.id] || 0)) < 0.004; });
  }

  // Is the whole-song result the one the settings now ask for?
  function resultCurrent() {
    return Boolean(R.result) &&
      sameAsked(R.result.strengths || {}, asked()) &&
      sameSpots(R.result.spots || [], exportSpots());
  }

  function paintAB() {
    var have = (R.wasmMode && R.wasmReady) || Boolean(R.result) || Boolean(R.loop && R.bufs);
    Array.prototype.forEach.call(document.querySelectorAll('[data-rwhich]'), function (b) {
      var w = b.dataset.rwhich;
      b.classList.toggle('active', w === R.which);
      b.disabled = w !== 'original' && !have;
      b.classList.add('w-' + w);
    });
    el('refine-play').textContent = R.playing ? '❚❚' : '▶';
    el('refine-keep').disabled = R.busy;
    // In server fallback mode, whole-song playback catches up after sliders stop; in WASM mode it is live.
    var stale = !R.wasmMode && Boolean(R.result) && !resultCurrent() && !R.loop;
    var tag = el('refine-stale');
    tag.classList.toggle('hidden', !stale);
    tag.textContent = R.busy ? t('Updating\u2026') : t('Earlier settings');
    tag.title = t('Refined and Removed are the whole song as refined with the settings before your last change. It is refined again a moment after you stop changing them.');
    var tip;
    if (R.which === 'original') { tip = t('The take as it was rendered.'); }
    else if (R.which === 'refined') { tip = t('The take with the fixes you chose.'); }
    else { tip = t('Only what was taken out. If you can clearly hear the voice or the drums here, the fixes are too strong.'); }
    if (R.tool === 'target') {
      tip += ' ' + t('Drag a box on the spectrogram to remove a frequency range, or Shift+drag anytime.');
    } else if (!R.loop) {
      tip += ' ' + t('Drag across the picture to loop a stretch: it changes as you change the settings.');
    } else if (!R.wasmMode && !R.zoom && R.which !== 'original' && !resultCurrent()) {
      tip += ' ' + t('The picture shows the whole song as last refined.');
    }
    el('refine-tip').textContent = tip;
  }

  function paintLoopBar() {
    Array.prototype.forEach.call(document.querySelectorAll('[data-rtool]'), function (b) {
      b.classList.toggle('active', b.dataset.rtool === R.tool);
    });
    var canvas = el('refine-spec');
    if (canvas) { canvas.classList.toggle('tool-target', R.tool === 'target'); }
    var what = el('refine-loop-what');
    what.textContent = R.loop
      ? t('Loop {from} to {to}', { from: clockOf(R.loop.start, true), to: clockOf(R.loop.end, true) })
      : t('Whole song');
    el('refine-zoom-box').classList.toggle('hidden', !R.loop);
    el('refine-loop-clear').classList.toggle('hidden', !R.loop);
    el('refine-zoom').checked = R.zoom;
  }

  // ------------------------------------------------------------------ audio
  function audioUrl(which) {
    return '/api/takes/' + encodeURIComponent(R.take.id) + '/refine/audio?which=' + which +
      (which === 'original' ? '' : '&key=' + R.result.key);
  }

  // Transparent peak guard above -1.0 dBFS used only when playback applies positive loudness-normalisation makeup,
  // matching library.normalise() without altering any sample below -1.0 dBFS (exact unity y = x up to +/-0.891).
  var NORM_SHAPER_SPAN = 4;
  var _normGuardCurve = null;
  function makeNormGuardCurve() {
    if (_normGuardCurve) { return _normGuardCurve; }
    var n = 2048 * NORM_SHAPER_SPAN;
    var curve = new Float32Array(n + 1);
    var knee = 0.89125;   // -1.0 dBFS
    var headroom = 0.097; // smooth tanh ceiling approaching -0.1 dBFS
    for (var i = 0; i <= n; i++) {
      var x = ((i * 2) / n - 1) * NORM_SHAPER_SPAN;
      var ax = Math.abs(x);
      var y = ax <= knee ? x : (x < 0 ? -1 : 1) * (knee + headroom * Math.tanh((ax - knee) / headroom));
      curve[i] = y / NORM_SHAPER_SPAN;
    }
    _normGuardCurve = curve;
    return curve;
  }

  // Refine always reads the pre-normalised rendered FLAC so spectral cleanup runs before loudness limiting,
  // while the main player plays the normalised FLAC. Match that playback gain on Original & Refined so pressing R
  // (and auditioning through the mastering rack) stays a 1:1 loudness match with the main player.
  function normPlaybackDb() {
    var tk = R.take;
    if (!tk || !tk.normalised) { return 0; }
    var raw = Number(tk.loudness);
    var target = tk.normalised_to == null ? -14 : Number(tk.normalised_to);
    if (!isFinite(raw) || !isFinite(target)) { return 0; }
    return Math.max(-12, Math.min(12, target - raw));
  }

  function applyNormBus(atOnce) {
    if (!R.ctx || !R.bus || !R.normShaper) { return; }
    // When the Vocal bus feeds R.wasmWorklet directly, vocalMatchGain already matches the take's
    // normalisation 1:1 (identical to Engine in rack.js), so leave the post-worklet norm bus at unity.
    var db = R.vocalActive ? 0 : normPlaybackDb();
    var g = Math.abs(db) > 0.01 ? Math.pow(10, db / 20) : 1.0;
    if (atOnce) {
      R.bus.gain.setValueAtTime(g, R.ctx.currentTime);
    } else {
      R.bus.gain.setTargetAtTime(g, R.ctx.currentTime, 0.015);
    }
    var wantGuard = db > 0.05;
    if (R.normShaper._guarded !== wantGuard) {
      R.normShaper.curve = wantGuard ? makeNormGuardCurve() : null;
      R.normShaper._guarded = wantGuard;
    }
  }

  function ensureCtx() {
    if (R.ctx) { return R.ctx; }
    var C = window.AudioContext || window.webkitAudioContext;
    R.ctx = new C();
    R.outVol = R.ctx.createGain();
    R.outVol.gain.value = volume();
    R.outVol.connect(R.ctx.destination);

    R.origMixGain = R.ctx.createGain();
    R.origMixGain.gain.value = 1.0;

    R.bus = R.ctx.createGain();
    R.bus.gain.value = 1.0;
    R.normIn = R.ctx.createGain();
    R.normIn.gain.value = 1 / NORM_SHAPER_SPAN;
    R.normShaper = R.ctx.createWaveShaper();
    R.normShaper.oversample = '2x';
    R.normShaper.curve = null;
    R.normShaper._guarded = false;
    R.normOut = R.ctx.createGain();
    R.normOut.gain.value = NORM_SHAPER_SPAN;

    R.bus.connect(R.normIn);
    R.normIn.connect(R.normShaper);
    R.normShaper.connect(R.normOut);
    R.normOut.connect(R.outVol);

    WHICH.forEach(function (w) {
      var g = R.ctx.createGain();
      g.gain.value = 0;
      g.connect(w === 'removed' ? R.outVol : R.bus);
      R.gains[w] = g;
    });
    applyNormBus(true);
    return R.ctx;
  }

  function teardownRackGraph(graph) {
    if (!graph) { return; }
    try {
      if (graph.chain && typeof graph.chain.applySettings === 'function') {
        graph.chain.applySettings({ masterBypass: true }, true);
      }
    } catch (e) { /* already stopped */ }
    try {
      if (graph.chain && graph.chain.stripWasmNode) {
        graph.chain.stripWasmNode.disconnect();
        if (graph.chain.stripWasmNode.port) { graph.chain.stripWasmNode.port.onmessage = null; }
      }
    } catch (e) {}
    try {
      if (graph.chain && graph.chain.limitWasmNode) {
        graph.chain.limitWasmNode.disconnect();
        if (graph.chain.limitWasmNode.port) { graph.chain.limitWasmNode.port.onmessage = null; }
      }
    } catch (e) {}
    try { graph.inputNode.disconnect(); } catch (e) {}
    try { graph.outputNode.disconnect(); } catch (e) {}
  }

  function rackOpenOnThisTake() {
    return Boolean(
      R.take && window.Rack && window.Rack.isOpen &&
      window.Rack.currentTakeId != null &&
      String(window.Rack.currentTakeId) === String(R.take.id)
    );
  }

  function prepareRackSettings(raw) {
    if (!raw || typeof raw !== 'object') { return null; }
    var settings = JSON.parse(JSON.stringify(raw));
    if (settings.space) { settings.space.enabled = false; }
    return settings;
  }

  function stopVocalSources() {
    if (!R.vocalSources || !R.vocalSources.length) { return; }
    R.vocalSources.forEach(function (src) {
      try { src.stop(); } catch (e) {}
      try { src.disconnect(); } catch (e) {}
    });
    R.vocalSources = [];
  }

  function teardownVocalMixer() {
    stopVocalSources();
    if (R.vocalMixer) {
      try { R.vocalMixer.teardown(); } catch (e) {}
      R.vocalMixer = null;
    }
    R.vocalActive = false;
    if (R.origMixGain && R.ctx) {
      R.origMixGain.gain.setValueAtTime(1.0, R.ctx.currentTime);
    }
  }

  function spawnVocalSources(when, startAt, total) {
    stopVocalSources();
    if (!R.vocalMixer || !R.vocalParts || !R.vocalParts.vocalBuffer || !R.ctx) { return; }
    var loopOn = Boolean(R.loop);
    var lStart = loopOn ? Math.max(0, Math.min(total, R.loop.start)) : 0;
    var lEnd = loopOn ? Math.max(lStart + 0.05, Math.min(total, R.loop.end)) : 0;
    var list = [];
    function spawn(buf, dest) {
      if (!buf) { return; }
      var s = R.ctx.createBufferSource();
      s.buffer = buf;
      if (loopOn) {
        s.loop = true;
        s.loopStart = lStart;
        s.loopEnd = Math.min(buf.duration || lEnd, lEnd);
      } else {
        s.loop = false;
      }
      s.connect(dest);
      if (startAt < (buf.duration || 0)) {
        s.start(when, Math.max(0, startAt));
      }
      list.push(s);
    }
    spawn(R.vocalParts.vocalBuffer, R.vocalMixer.vocalIn);
    (R.vocalParts.backingBuffers || []).forEach(function (b) { spawn(b, R.vocalMixer.backingIn); });
    R.vocalSources = list;
  }

  function ensureVocalParts(takeId) {
    if (!takeId) { return Promise.resolve(null); }
    if (R.vocalParts && String(R.vocalParts.takeId) === String(takeId)) {
      return Promise.resolve(R.vocalParts);
    }
    var ctx = ensureCtx();
    // Reuse already-decoded AudioBuffers from Mastering Rack instantaneously when available.
    if (window.Rack && typeof window.Rack.getVocalParts === 'function') {
      var shared = window.Rack.getVocalParts(takeId);
      if (shared && shared.vocalBuffer && shared.vocalBuffer.sampleRate === ctx.sampleRate) {
        R.vocalParts = {
          takeId: takeId,
          info: shared.info,
          vocalBuffer: shared.vocalBuffer,
          backingBuffers: shared.backingBuffers || []
        };
        return Promise.resolve(R.vocalParts);
      }
    }
    if (R.vocalLoading && String(R.vocalLoading.takeId) === String(takeId)) {
      return R.vocalLoading.promise;
    }
    var p = fetch('/api/takes/' + encodeURIComponent(takeId) + '/vocal-parts')
      .then(function (r) { return r.ok ? r.json() : null; })
      .then(function (info) {
        if (!info || !info.available || !info.vocal_url) {
          var empty = { takeId: takeId, info: info || { available: false }, vocalBuffer: null, backingBuffers: [] };
          if (R.take && String(R.take.id) === String(takeId)) { R.vocalParts = empty; }
          return empty;
        }
        var urls = [info.vocal_url].concat(info.backing_urls || []);
        return Promise.all(urls.map(function (u) {
          return fetch(u).then(function (res) {
            if (!res.ok) { throw new Error('Vocal stem fetch failed'); }
            return res.arrayBuffer();
          }).then(function (ab) { return ctx.decodeAudioData(ab); });
        })).then(function (decoded) {
          var loaded = { takeId: takeId, info: info, vocalBuffer: decoded[0], backingBuffers: decoded.slice(1) };
          if (R.take && String(R.take.id) === String(takeId)) { R.vocalParts = loaded; }
          return loaded;
        });
      })
      .catch(function () { return null; })
      .finally(function () {
        if (R.vocalLoading && R.vocalLoading.promise === p) { R.vocalLoading = null; }
      });
    R.vocalLoading = { takeId: takeId, promise: p };
    return p;
  }

  function setOrigMixActive(useVocal, atOnce) {
    R.vocalActive = Boolean(useVocal);
    if (R.origMixGain && R.ctx) {
      var g = R.vocalActive ? 0.0 : 1.0;
      if (atOnce) { R.origMixGain.gain.setValueAtTime(g, R.ctx.currentTime); }
      else { R.origMixGain.gain.setTargetAtTime(g, R.ctx.currentTime, 0.02); }
    }
    applyNormBus(atOnce);
  }

  function vocalWantedFor(settings) {
    if (!R.rackOn || !R.wasmMode || !settings || settings.masterBypass) { return false; }
    var solo = Boolean(window.Rack && typeof window.Rack.isVocalSolo === 'function' && window.Rack.isVocalSolo());
    var engaged = Boolean(window.Rack && typeof window.Rack.vocalEngaged === 'function' && window.Rack.vocalEngaged(settings));
    return Boolean(engaged || solo);
  }

  async function syncVocalRouting(settings, atOnce) {
    if (!R.take || !R.ctx) {
      setOrigMixActive(false, true);
      return;
    }
    var wantVocal = vocalWantedFor(settings);
    var solo = Boolean(window.Rack && typeof window.Rack.isVocalSolo === 'function' && window.Rack.isVocalSolo());
    if (!wantVocal || !window.Rack || typeof window.Rack.buildVocalMixer !== 'function') {
      if (R.vocalMixer && settings) {
        var matchDbOff = (R.vocalParts && R.vocalParts.info && Number(R.vocalParts.info.gain_db)) || 0;
        R.vocalMixer.applySettings(settings, false, matchDbOff, false, atOnce);
      } else if (R.vocalMixer && R.vocalMixer.outputNode) {
        R.vocalMixer.outputNode.gain.setTargetAtTime(0.0, R.ctx.currentTime, 0.02);
      }
      setOrigMixActive(false, atOnce);
      return;
    }

    var takeId = R.take.id;
    var parts = (R.vocalParts && String(R.vocalParts.takeId) === String(takeId)) ? R.vocalParts : null;
    if (!parts) {
      // Check synchronous shared cache first (0 ms when Mastering Rack already decoded vocal stems).
      if (typeof window.Rack.getVocalParts === 'function') {
        var shared = window.Rack.getVocalParts(takeId);
        if (shared && shared.vocalBuffer && shared.vocalBuffer.sampleRate === R.ctx.sampleRate) {
          parts = { takeId: takeId, info: shared.info, vocalBuffer: shared.vocalBuffer, backingBuffers: shared.backingBuffers || [] };
          R.vocalParts = parts;
        }
      }
    }
    if (!parts) {
      parts = await ensureVocalParts(takeId);
      if (!R.open || !R.take || String(R.take.id) !== String(takeId) || !R.rackOn) { return; }
      var newestRaw = (typeof window.Rack.settingsFor === 'function' && window.Rack.settingsFor(takeId)) || settings;
      settings = prepareRackSettings(newestRaw) || settings;
      solo = Boolean(window.Rack && typeof window.Rack.isVocalSolo === 'function' && window.Rack.isVocalSolo());
      if (!vocalWantedFor(settings)) {
        setOrigMixActive(false, false);
        return;
      }
    }
    if (!parts || !parts.vocalBuffer) {
      setOrigMixActive(false, atOnce);
      return;
    }

    if (!R.vocalMixer || R.vocalMixer.ctx !== R.ctx) {
      teardownVocalMixer();
      R.vocalMixer = window.Rack.buildVocalMixer(R.ctx);
      if (R.wasmWorklet) {
        try { R.vocalMixer.outputNode.connect(R.wasmWorklet); } catch (e) {}
      }
    }
    var wantWasm = (typeof window.Rack.getDspEngine !== 'function' || window.Rack.getDspEngine() !== 'webaudio');
    if (wantWasm && R.vocalMixer.chain && !R.vocalMixer.chain.stripWasmNode && !R.vocalMixer.chain.stripWasmFailed) {
      await R.vocalMixer.ensureWasm(settings);
      if (!R.open || !R.take || String(R.take.id) !== String(takeId) || !R.rackOn || !R.vocalMixer) { return; }
      var latestRaw = (typeof window.Rack.settingsFor === 'function' && window.Rack.settingsFor(takeId)) || settings;
      settings = prepareRackSettings(latestRaw) || settings;
      solo = Boolean(window.Rack && typeof window.Rack.isVocalSolo === 'function' && window.Rack.isVocalSolo());
    }
    var matchDb = (parts.info && Number(parts.info.gain_db)) || 0;
    R.vocalMixer.applySettings(settings, solo, matchDb, true, atOnce);
    setOrigMixActive(true, atOnce);
    if (R.playing && R.wasmSrc && !R.vocalSources.length) {
      startWasmSource(now());
    }
  }

  // Original and Refined through the take's mastering chain (using the same Rust WASM strip or Web Audio engine
  // as the main player, fed at full normalised level BEFORE the output volume knob), or straight out.
  // When the Vocal bus is engaged, separated vocal + backing stems run through the Vocal sub-chain and
  // feed Refine's worklet so Vocal faders, Solo, and Vocal modules respond live alongside the Master chain.
  async function routeRack(liveSettings) {
    ensureCtx();
    if (!R.rackOn || !R.take || !window.Rack || typeof window.Rack.buildGraph !== 'function') {
      R.rackReqId++;
      R.rackBuilding = null;
      await syncVocalRouting(null, false);
      var prev = R.rackGraph;
      R.rackGraph = null;
      R.normOut.disconnect();
      R.normOut.connect(R.outVol);
      teardownRackGraph(prev);
      return;
    }

    var raw = liveSettings;
    if (!raw && typeof window.Rack.settingsFor === 'function') {
      raw = window.Rack.settingsFor(R.take.id);
    }
    // Fast synchronous in-place update when the graph is already live on R.ctx.
    if (R.rackGraph && R.rackGraph.chain && R.rackGraph.chain.ctx === R.ctx && raw) {
      var livePrep = prepareRackSettings(raw);
      if (livePrep) {
        var wantWasmLive = (typeof window.Rack.getDspEngine !== 'function' || window.Rack.getDspEngine() !== 'webaudio');
        if (wantWasmLive && !R.rackGraph.chain.stripWasmNode && !R.rackGraph.chain.stripWasmFailed &&
            typeof R.rackGraph.chain.ensureWasmStrip === 'function') {
          var liveReq = ++R.rackReqId;
          await R.rackGraph.chain.ensureWasmStrip(livePrep, false, false);
          if (liveReq !== R.rackReqId || !R.rackOn || !R.rackGraph) { return; }
          var newest = (typeof window.Rack.settingsFor === 'function' && window.Rack.settingsFor(R.take.id)) || raw;
          livePrep = prepareRackSettings(newest) || livePrep;
        }
        R.rackGraph.chain.applySettings(livePrep, false);
        syncVocalRouting(livePrep, false);
        return;
      }
    }

    // If an initial graph build is already in flight, let it finish and apply the newest settings.
    if (R.rackBuilding) { return; }

    var reqId = ++R.rackReqId;
    var takeId = R.take.id;
    var buildJob = (async function () {
      try {
        var fetched = raw;
        if (!fetched && typeof window.Rack.resolveSettings === 'function') {
          fetched = await window.Rack.resolveSettings(takeId);
          if (reqId !== R.rackReqId || !R.rackOn || !R.take || R.take.id !== takeId) { return; }
        }
        var settings = prepareRackSettings(fetched);
        if (!settings || !R.rackOn) {
          await syncVocalRouting(null, true);
          var prevOff = R.rackGraph;
          R.rackGraph = null;
          R.normOut.disconnect();
          R.normOut.connect(R.outVol);
          teardownRackGraph(prevOff);
          return;
        }
        var graph = window.Rack.buildGraph(R.ctx, settings);
        var wantWasm = (typeof window.Rack.getDspEngine !== 'function' || window.Rack.getDspEngine() !== 'webaudio');
        var initJobs = [];
        if (wantWasm && graph.chain && typeof graph.chain.ensureWasmStrip === 'function') {
          initJobs.push(graph.chain.ensureWasmStrip(settings, false, false));
        }
        initJobs.push(syncVocalRouting(settings, true));
        await Promise.all(initJobs);
        if (reqId !== R.rackReqId || !R.rackOn || !R.take || R.take.id !== takeId) { teardownRackGraph(graph); return; }
        // Pull the very latest settings in case the user dragged a knob during async init.
        var latestRaw = (typeof window.Rack.settingsFor === 'function' && window.Rack.settingsFor(takeId)) || fetched;
        var latestPrep = prepareRackSettings(latestRaw) || settings;
        graph.chain.applySettings(latestPrep, true);
        if (reqId !== R.rackReqId || !R.rackOn || !R.take || R.take.id !== takeId) { teardownRackGraph(graph); return; }
        var old = R.rackGraph;
        R.normOut.disconnect();
        R.normOut.connect(graph.inputNode);
        graph.outputNode.connect(R.outVol);
        R.rackGraph = graph;
        teardownRackGraph(old);
      } catch (err) {
        if (reqId !== R.rackReqId) { return; }
        el('refine-tip').textContent = t('The mastering could not be set up: {message}', { message: err.message });
      } finally {
        if (R.rackBuilding === buildJob) { R.rackBuilding = null; }
      }
    })();
    R.rackBuilding = buildJob;
    await buildJob;
  }

  // The switch is shown whenever the take has active mastering or the Mastering Rack is open on this take.
  // When preserveChecked is true (live Mastering Rack edits, bypass toggles, or resets), never silently
  // uncheck the user's "Through the mastering" toggle behind their back.
  async function findRack(preserveChecked) {
    var take = R.take, has = false;
    if (!take) { return; }
    var rackOpenHere = rackOpenOnThisTake();
    try {
      if (window.Rack && typeof window.Rack.hasActiveMastering === 'function' && window.Rack.hasActiveMastering(take.id)) {
        has = true;
      } else if (window.Rack && window.Rack.hasActiveMasteringAsync) {
        has = Boolean(await window.Rack.hasActiveMasteringAsync(take.id));
      }
    } catch (e) { has = false; }
    if (take !== R.take) { return; }
    rackOpenHere = rackOpenOnThisTake();
    R.hasRack = has;
    var showBox = Boolean(has || rackOpenHere || (preserveChecked && R.rackOn));
    el('refine-rack-box').classList.toggle('hidden', !showBox);
    if (!showBox && R.rackOn) { R.rackOn = false; el('refine-rack').checked = false; routeRack(); }
  }

  // The whole song plays from three media elements, each through its own gain; a loop, from buffers through the same.
  function media(which) {
    var a = R.media[which];
    if (a) { return a; }
    ensureCtx();
    a = new Audio();
    a.preload = 'auto';
    R.ctx.createMediaElementSource(a).connect(R.gains[which]);
    a.addEventListener('ended', function () { if (which === R.which && !R.loop) { pause(); } });
    R.media[which] = a;
    return a;
  }

  function loadMedia() {
    WHICH.forEach(function (w) {
      if (w !== 'original' && !R.result) { return; }
      var a = media(w), url = audioUrl(w);
      if (a.getAttribute('src') !== url) { a.src = url; }
    });
  }

  function volume() {
    var a = el('audio');
    if (a && a.muted) { return 0; }
    var v = el('volume');
    return v ? Math.max(0, Math.min(1, Number(v.value) / 100)) : 1;
  }

  function levels() {
    if (R.wasmMode && R.wasmLevels) { return R.wasmLevels; }
    return R.loop && R.bufLevels ? R.bufLevels : (R.result && R.result.levels);
  }

  function setGains() {
    if (!R.ctx) { return; }
    var lv = levels();
    var nowT = R.ctx.currentTime;
    if (R.outVol) {
      R.outVol.gain.setTargetAtTime(volume(), nowT, 0.015);
    }
    applyNormBus(false);
    WHICH.forEach(function (w) {
      var g = w === R.which ? 1.0 : 0;
      if (g && lv && R.match && w === 'refined') { g *= Math.pow(10, Math.max(-6, Math.min(6, lv.original - lv.refined)) / 20); }
      if (g && R.lift && w === 'removed') { g *= 4; }
      R.gains[w].gain.setTargetAtTime(g, nowT, 0.015);
    });
  }

  // Where the take is: the live WASM playhead, the loop's place, or the media's.
  function now() {
    if (R.wasmMode) {
      if (R.loop) {
        var len = Math.max(1e-4, R.loop.end - R.loop.start);
        if (!R.playing || !R.wasmSrc) { return R.loop.start + (R.loopPaused || 0); }
        var elap = Math.max(0, R.ctx.currentTime - R.wasmT0 - R.wasmLatencySec);
        return R.loop.start + (((R.wasmStartPos - R.loop.start) + elap) % len + len) % len;
      }
      if (!R.playing || !R.wasmSrc) { return R.wasmPos || 0; }
      var elapW = Math.max(0, R.ctx.currentTime - R.wasmT0 - R.wasmLatencySec);
      return Math.min(songSeconds(), R.wasmStartPos + elapW);
    }
    if (R.loop) {
      var len2 = R.loop.end - R.loop.start;
      if (!R.playing || !R.sources.length) { return R.loop.start + (R.loopPaused || 0); }
      return R.loop.start + ((R.ctx.currentTime - R.loopT0) % len2 + len2) % len2;
    }
    var a = R.media[R.which] || R.media.original;
    return a ? a.currentTime : 0;
  }

  function stopWasmSource() {
    stopVocalSources();
    if (R.wasmSrc) {
      var old = R.wasmSrc;
      R.wasmSrc = null;
      try { old.onended = null; old.stop(); } catch (e) { /* already stopped */ }
      try { old.disconnect(); } catch (e) {}
    }
  }

  function startWasmSource(posSec) {
    stopWasmSource();
    if (!R.origBuf || !R.wasmWorklet || !R.ctx) { return; }
    var total = R.origBuf.duration || 0;
    var startAt = Math.max(0, Math.min(Math.max(0, total - 0.005), posSec || 0));
    var lStart = 0, lEnd = 0;
    if (R.loop) {
      lStart = Math.max(0, Math.min(total, R.loop.start));
      lEnd = Math.max(lStart + 0.05, Math.min(total, R.loop.end));
      if (startAt < lStart || startAt >= lEnd) { startAt = lStart; }
    }
    if (R.wasmWorklet.port) {
      try {
        R.wasmWorklet.port.postMessage({
          type: 'reset',
          startTimeSec: startAt,
          loopEnabled: Boolean(R.loop),
          loopStart: lStart,
          loopEnd: lEnd
        });
        R.wasmWorklet.port.postMessage({ type: 'strengths', strengths: asked() });
        R.wasmWorklet.port.postMessage({ type: 'spots', spots: exportSpots() });
      } catch (e) {}
    }
    var src = R.ctx.createBufferSource();
    src.buffer = R.origBuf;
    if (R.loop) {
      src.loop = true;
      src.loopStart = Math.max(0, Math.min(total, R.loop.start));
      src.loopEnd = Math.max(src.loopStart + 0.05, Math.min(total, R.loop.end));
    } else {
      src.loop = false;
      src.onended = function () {
        if (R.wasmSrc === src && R.playing && !R.loop) {
          R.wasmPos = 0;
          pause();
        }
      };
    }
    src.connect(R.origMixGain || R.wasmWorklet);
    var when = R.ctx.currentTime + 0.015;
    src.start(when, startAt);
    spawnVocalSources(when, startAt, total);
    R.wasmSrc = src;
    R.wasmT0 = when;
    R.wasmStartPos = startAt;
  }

  function stopSources() {
    stopWasmSource();
    R.sources.forEach(function (s) { try { s.stop(); } catch (e) { /* already stopped */ } s.disconnect(); });
    R.sources = [];
  }

  function startSources(phase) {
    stopSources();
    if (!R.bufs) { return; }
    var len = R.bufs.original.duration;
    phase = Math.max(0, Math.min(len - 0.001, phase || 0));
    var when = R.ctx.currentTime + 0.02;
    WHICH.forEach(function (w) {
      var s = R.ctx.createBufferSource();
      s.buffer = R.bufs[w];
      s.loop = true;
      s.connect(R.gains[w]);
      s.start(when, phase);
      R.sources.push(s);
    });
    R.loopT0 = when - phase;
  }

  var handoffTimer = 0;
  function cancelHandoffTimer() {
    if (handoffTimer) {
      clearTimeout(handoffTimer);
      handoffTimer = 0;
    }
  }

  function play() {
    if (!R.take) { return; }
    R.handoffFromMain = null;
    cancelHandoffTimer();
    if (typeof window.stopOtherAudio === 'function') { window.stopOtherAudio('refine'); }
    ensureCtx().resume();
    setGains();
    if (R.wasmMode) {
      R.playing = true;
      if (R.wasmReady && R.origBuf) {
        var atW = R.loop ? (R.loop.start + (R.loopPaused || 0)) : (R.wasmPos || 0);
        startWasmSource(atW);
      }
    } else if (R.loop) {
      R.playing = true;
      if (R.bufs) { startSources(R.loopPaused || 0); }
    } else {
      loadMedia();
      var at = now();
      WHICH.forEach(function (w) {
        var a = R.media[w];
        if (!a || !a.getAttribute('src')) { return; }
        try { a.currentTime = at; } catch (e) { /* not loaded yet */ }
        a.play().catch(function () {});
      });
      R.playing = true;
    }
    paintAB();
    tick();
  }

  function pauseMedia() { WHICH.forEach(function (w) { if (R.media[w]) { R.media[w].pause(); } }); }

  function pause() {
    R.handoffFromMain = null;
    cancelHandoffTimer();
    if (R.wasmMode) {
      if (R.playing && R.wasmSrc) {
        var cur = now();
        if (R.loop) { R.loopPaused = Math.max(0, cur - R.loop.start); }
        else { R.wasmPos = cur; }
      }
      stopWasmSource();
    } else if (R.loop && R.sources.length) {
      R.loopPaused = now() - R.loop.start;
    }
    stopSources();
    pauseMedia();
    R.playing = false;
    cancelAnimationFrame(R.raf);
    if (R.open) { paintAB(); paintHead(); }
  }

  function seek(sec) {
    if (R.wasmMode) {
      if (R.loop) {
        var ph = Math.max(0, Math.min(R.loop.end - R.loop.start, sec - R.loop.start));
        R.loopPaused = ph;
        if (R.playing && R.wasmReady) { startWasmSource(R.loop.start + ph); }
      } else {
        R.wasmPos = Math.max(0, Math.min(songSeconds() || sec, sec));
        if (R.playing && R.wasmReady) { startWasmSource(R.wasmPos); }
      }
      paintHead();
      return;
    }
    if (R.loop) {
      var phase = Math.max(0, Math.min(R.loop.end - R.loop.start, sec - R.loop.start));
      R.loopPaused = phase;
      if (R.playing && R.bufs) { startSources(phase); }
    } else {
      loadMedia();
      WHICH.forEach(function (w) {
        var a = R.media[w];
        if (a) { try { a.currentTime = sec; } catch (e) { /* not loaded yet */ } }
      });
    }
    paintHead();
  }

  function rewindToStart() {
    if (R.loop) {
      seek(R.loop.start);
      return;
    }
    if (R.selectedSpotId) {
      var sp = R.spots.find(function (x) { return x.id === R.selectedSpotId; });
      if (sp && !sp.whole && Math.abs(now() - sp.start) > 0.25) {
        seek(sp.start);
        return;
      }
    }
    seek(0);
  }

  function jumpToEnd() {
    if (R.loop) {
      seek(Math.max(R.loop.start, R.loop.end - 0.25));
      return;
    }
    var total = songSeconds();
    seek(Math.max(0, total - 0.25));
  }

  function nudge(deltaSec) {
    var step = deltaSec;
    if (R.loop) {
      var lo = R.loop.start;
      var hi = Math.max(lo, R.loop.end - 0.05);
      var spanLen = hi - lo;
      if (Math.abs(deltaSec) >= 10 && spanLen > 0 && spanLen <= Math.abs(deltaSec)) {
        step = (deltaSec < 0 ? -1 : 1) * Math.max(1, spanLen / 4);
      }
      seek(Math.max(lo, Math.min(hi, now() + step)));
      return;
    }
    var total = songSeconds();
    var target = Math.max(0, now() + step);
    if (total > 0) { target = Math.min(total, target); }
    seek(target);
  }

  function nudgeVolume(delta) {
    var v = el('volume');
    if (!v) { return; }
    v.value = String(Math.max(0, Math.min(100, Number(v.value) + delta)));
    v.dispatchEvent(new Event('input', { bubbles: true }));
    setGains();
  }

  function choose(which) {
    if (which !== 'original' && !(R.wasmMode && R.wasmReady) && !R.result && !(R.loop && R.bufs)) { return; }
    if (!R.wasmMode && !R.loop && R.playing) {
      var prev = R.media[R.which] || R.media.original;
      var next = R.media[which];
      if (prev && next && next !== prev && Math.abs(next.currentTime - prev.currentTime) > 0.015) {
        try { next.currentTime = prev.currentTime; } catch (e) { /* not ready */ }
      }
    }
    R.which = which;
    setGains();
    paintAB();
    drawSpec();
  }

  function tick() {
    cancelAnimationFrame(R.raf);
    var step = function () {
      if (!R.playing) { return; }
      if (!R.wasmMode && !R.loop) {
        // The others kept to the one heard: a media element drifts a little over minutes.
        var main = R.media[R.which] || R.media.original;
        WHICH.forEach(function (w) {
          var a = R.media[w];
          if (a && a !== main && Math.abs(a.currentTime - main.currentTime) > 0.02) { a.currentTime = main.currentTime; }
        });
      }
      paintHead();
      R.raf = requestAnimationFrame(step);
    };
    R.raf = requestAnimationFrame(step);
  }

  function songSeconds() {
    return R.songSeconds || (R.media.original && R.media.original.duration) || Number(R.take && R.take.duration) || 0;
  }

  // The stretch of time the picture shows.
  function span() {
    if (R.loop && R.zoom) { return [R.loop.start, R.loop.end]; }
    return [0, songSeconds()];
  }

  function xOf(sec) {
    var canvas = el('refine-spec'), s = span();
    return canvas.offsetLeft + canvas.clientWidth * Math.max(0, Math.min(1, (sec - s[0]) / Math.max(1e-6, s[1] - s[0])));
  }

  function timeAt(clientX) {
    var r = el('refine-spec').getBoundingClientRect(), s = span();
    return s[0] + (s[1] - s[0]) * Math.max(0, Math.min(1, (clientX - r.left) / r.width));
  }

  function freqAtRelY(y, h) {
    var fy = Math.max(0, Math.min(1, 1 - y / Math.max(1, h)));
    var top = R.top || Math.min(R.view.range || 24000, 24000), lo = 30;
    return R.view.scale === 'log' ? lo * Math.pow(top / lo, fy) : top * fy;
  }

  function freqAt(clientY) {
    var r = el('refine-spec').getBoundingClientRect();
    return freqAtRelY(clientY - r.top, r.height);
  }

  function yRelOf(hz, h) {
    var top = R.top || Math.min(R.view.range || 24000, 24000), lo = 30;
    var clamped = Math.max(lo, Math.min(top, hz));
    var frac = R.view.scale === 'log'
      ? Math.log(clamped / lo) / Math.log(top / lo)
      : clamped / top;
    return h * (1 - frac);
  }

  function spotBoxGeom(sp, w, h) {
    var s = span(), dur = Math.max(1e-6, s[1] - s[0]);
    var topHz = R.top || Math.min(R.view.range || 24000, 24000);
    if (sp.lo_hz >= topHz) { return null; }
    var x1 = sp.whole ? 0 : ((sp.start - s[0]) / dur * w);
    var x2 = sp.whole ? w : ((sp.end - s[0]) / dur * w);
    if (x2 < -1 || x1 > w + 1) { return null; }
    var cx1 = Math.max(0, Math.min(w, x1));
    var cx2 = Math.max(0, Math.min(w, x2));
    var y1 = Math.max(0, Math.min(h, yRelOf(Math.min(sp.hi_hz, topHz), h)));
    var y2 = Math.max(0, Math.min(h, yRelOf(sp.lo_hz, h)));
    return {
      left: cx1, top: y1, width: Math.max(6, cx2 - cx1), height: Math.max(6, y2 - y1),
      tagBelow: y1 < 22,
      tagRight: w > 220 && cx1 > w - 160
    };
  }

  function syncSpotDom(sp) {
    var canvas = el('refine-spec'), layer = el('refine-spots-layer');
    if (canvas && layer) {
      var box = layer.querySelector('[data-rspot-box="' + sp.id + '"]');
      if (box) {
        var g = spotBoxGeom(sp, canvas.clientWidth, canvas.clientHeight);
        if (g) {
          box.style.left = g.left.toFixed(1) + 'px';
          box.style.top = g.top.toFixed(1) + 'px';
          box.style.width = g.width.toFixed(1) + 'px';
          box.style.height = g.height.toFixed(1) + 'px';
          box.classList.toggle('tag-below', g.tagBelow);
          box.classList.toggle('tag-right', g.tagRight);
        }
        var lbl = box.querySelector('.refine-spot-tag span');
        if (lbl) { lbl.textContent = fmtHzRange(sp.lo_hz, sp.hi_hz) + ' \u00b7 \u2212' + Math.round(sp.depth) + ' dB'; }
      }
    }
    var row = document.querySelector('[data-rspot-row="' + sp.id + '"]');
    if (row) {
      var freqEl = row.querySelector('.refine-spot-freq');
      if (freqEl) { freqEl.textContent = fmtHzRange(sp.lo_hz, sp.hi_hz); }
      var spanEl = row.querySelector('.refine-spot-span');
      if (spanEl) { spanEl.textContent = sp.whole ? t('Whole song') : (clockOf(sp.start, true) + '\u2013' + clockOf(sp.end, true)); }
      var loIn = row.querySelector('[data-rspot-lo]');
      if (loIn && document.activeElement !== loIn) { loIn.value = String(Math.round(sp.lo_hz)); }
      var hiIn = row.querySelector('[data-rspot-hi]');
      if (hiIn && document.activeElement !== hiIn) { hiIn.value = String(Math.round(sp.hi_hz)); }
    }
  }

  function paintSpotDraft() {
    var box = el('refine-spot-draft'), canvas = el('refine-spec');
    if (!box || !canvas) { return; }
    var d = R.dragSpot;
    if (!d) { box.classList.add('hidden'); return; }
    var w = canvas.clientWidth, h = canvas.clientHeight;
    var s = span(), dur = Math.max(1e-6, s[1] - s[0]);
    var x1 = Math.max(0, Math.min(w, (d.start - s[0]) / dur * w));
    var x2 = Math.max(0, Math.min(w, (d.end - s[0]) / dur * w));
    var y1 = yRelOf(d.hi_hz, h), y2 = yRelOf(d.lo_hz, h);
    box.style.left = (canvas.offsetLeft + Math.min(x1, x2)) + 'px';
    box.style.top = (canvas.offsetTop + Math.min(y1, y2)) + 'px';
    box.style.width = Math.max(2, Math.abs(x2 - x1)) + 'px';
    box.style.height = Math.max(2, Math.abs(y2 - y1)) + 'px';
    box.classList.remove('hidden');
  }

  function paintSpotsOverlay() {
    var layer = el('refine-spots-layer'), canvas = el('refine-spec');
    if (!layer || !canvas) { return; }
    if (R.spotEdit) {
      var ed = R.spots.find(function (x) { return x.id === R.spotEdit.id; });
      if (ed) { syncSpotDom(ed); }
      return;
    }
    var w = canvas.clientWidth, h = canvas.clientHeight;
    layer.style.left = canvas.offsetLeft + 'px';
    layer.style.top = canvas.offsetTop + 'px';
    layer.style.width = w + 'px';
    layer.style.height = h + 'px';
    if (!R.spots.length || w <= 0 || h <= 0) { layer.innerHTML = ''; return; }
    var html = '';
    R.spots.forEach(function (sp) {
      var g = spotBoxGeom(sp, w, h);
      if (!g) { return; }
      var cls = 'refine-spot-box' + (sp.on ? '' : ' off') + (sp.whole ? ' whole' : '') +
        (sp.id === R.selectedSpotId ? ' selected' : '') + (g.tagBelow ? ' tag-below' : '') + (g.tagRight ? ' tag-right' : '');
      var lbl = fmtHzRange(sp.lo_hz, sp.hi_hz) + ' \u00b7 \u2212' + Math.round(sp.depth) + ' dB';
      html += '<div class="' + cls + '" data-rspot-box="' + sp.id + '" style="left:' + g.left.toFixed(1) + 'px;top:' + g.top.toFixed(1) +
        'px;width:' + g.width.toFixed(1) + 'px;height:' + g.height.toFixed(1) + 'px">' +
        '<div class="refine-spot-edge top" data-rspot-edge="top" data-rspot-id="' + sp.id + '"></div>' +
        '<div class="refine-spot-edge bottom" data-rspot-edge="bottom" data-rspot-id="' + sp.id + '"></div>' +
        (sp.whole ? '' :
          '<div class="refine-spot-edge left" data-rspot-edge="left" data-rspot-id="' + sp.id + '"></div>' +
          '<div class="refine-spot-edge right" data-rspot-edge="right" data-rspot-id="' + sp.id + '"></div>') +
        '<div class="refine-spot-tag" data-rspot-sel="' + sp.id + '">' +
          '<span>' + esc(lbl) + '</span>' +
          '<button type="button" class="refine-spot-x" data-rspot-del="' + sp.id + '" title="' + esc(t('Delete')) + '" aria-label="' + esc(t('Delete')) + '">\u00d7</button>' +
        '</div>' +
      '</div>';
    });
    layer.innerHTML = html;
  }

  function paintHead() {
    var pos = now();
    el('refine-time').textContent = clockOf(pos, Boolean(R.loop)) + ' / ' + clockOf(songSeconds());
    el('refine-playhead').style.left = xOf(pos) + 'px';
    paintSel();
  }

  function paintSel() {
    var sel = el('refine-sel'), canvas = el('refine-spec');
    var range = R.dragging || (R.loop && !R.zoom ? R.loop : null);
    if (!range) { sel.classList.add('hidden'); return; }
    var a = xOf(Math.min(range.start, range.end)), b = xOf(Math.max(range.start, range.end));
    sel.style.left = a + 'px';
    sel.style.width = Math.max(1, b - a) + 'px';
    sel.style.top = canvas.offsetTop + 'px';
    sel.style.height = canvas.clientHeight + 'px';
    sel.classList.remove('hidden');
  }

  // ------------------------------------------------------------------ the loop
  function setLoop(start, end) {
    var total = songSeconds();
    start = Math.max(0, start);
    end = Math.min(total || end, Math.max(end, start + MIN_LOOP));
    if (end - start > MAX_LOOP) { end = start + MAX_LOOP; }
    var was = R.playing;
    pause();
    R.loop = { start: start, end: end };
    R.loopPaused = 0;
    R.bufs = null; R.bufLevels = null;
    R.wasmLoopKey = '';
    R.resume = was;
    paintLoopBar();
    paintAB();
    if (R.wasmMode && R.wasmReady) {
      if (was) { R.resume = false; play(); }
      sendWasmLoop();
      return;
    }
    drawSpec();
    fetchLoop(true);
  }

  function abortLoopFetch() {
    if (R.loopAbort) {
      try { R.loopAbort.abort(); } catch (e) { /* already aborted */ }
      R.loopAbort = null;
    }
  }

  function clearLoop() {
    if (!R.loop) { return; }
    var at = now(), was = R.playing;
    abortLoopFetch();
    clearTimeout(loopTimer);
    pause();
    R.loop = null; R.bufs = null; R.bufLevels = null; R.loopPaused = 0; R.wasmLoopKey = '';
    if (!R.wasmMode && R.which !== 'original' && !R.result) { R.which = 'original'; }
    paintLoopBar();
    seek(at);
    paintAB();
    drawSpec();
    if (was) { play(); }
    if (!R.wasmMode) { autoSoon(0); }
  }

  var loopTimer = 0;
  var saveSettingsTimer = 0;
  var saveSettingsPending = false;
  function flushSaveSettings() {
    clearTimeout(saveSettingsTimer);
    if (!saveSettingsPending || !R.take) { return; }
    saveSettingsPending = false;
    var take = R.take;
    var wanted = asked();
    var spots = exportSpots();
    take.refined = storedRefinedJson(wanted, spots);
    R.changedTakes = true;
    api('/api/takes/' + encodeURIComponent(take.id) + '/refine/settings', {
      method: 'PUT',
      body: JSON.stringify({ strengths: wanted, spots: spots, keep_settings: true })
    }).catch(function () {});
  }

  function saveSettingsSoon() {
    if (!R.take) { return; }
    saveSettingsPending = true;
    clearTimeout(saveSettingsTimer);
    saveSettingsTimer = setTimeout(flushSaveSettings, 350);
  }

  function settingsChanged() {
    R.touched = true;          // chosen now: kept on the take when the whole song is refined with them
    paintAB();
    if (R.wasmMode) {
      if (R.wasmWorklet && R.wasmWorklet.port) {
        try {
          R.wasmWorklet.port.postMessage({ type: 'strengths', strengths: asked() });
          R.wasmWorklet.port.postMessage({ type: 'spots', spots: exportSpots() });
        } catch (e) {}
      }
      if (R.wasmReady) {
        requestWasmView();
      }
      saveSettingsSoon();
      return;
    }
    autoSoon();
    if (!R.loop) { return; }
    clearTimeout(loopTimer);
    loopTimer = setTimeout(function () { fetchLoop(false); }, 180);
  }

  // ------------------------------------------------------------------ live Rust WASM engine
  function ensureWasmWorker() {
    if (R.wasmWorker) { return R.wasmWorker; }
    var worker = new window.Worker(WasmRefine.WORKER_URL);
    worker.onmessage = function (ev) {
      var msg = ev && ev.data;
      if (!msg || msg.songId !== R.wasmSongId) { return; }
      if (msg.type === 'songReady') {
        if (R.wasmWorklet && R.wasmWorklet.port) {
          try {
            R.wasmWorklet.port.postMessage({ type: 'profile', data: msg.profile }, [msg.profile.buffer]);
            R.wasmWorklet.port.postMessage({ type: 'strengths', strengths: asked() });
            R.wasmWorklet.port.postMessage({ type: 'spots', spots: exportSpots() });
          } catch (e) {}
        }
        R.wasmReady = true;
        R.wasmLoading = false;
        R.songSeconds = msg.seconds || R.songSeconds;
        R.wasmLevels = { original: msg.origLevelDb, refined: msg.origLevelDb, removed: -120 };
        var wait = el('refine-wait');
        if (wait) { wait.classList.add('hidden'); }
        paintAB();
        setGains();
        if (R.loop) {
          sendWasmLoop();
        } else {
          requestWasmView();
        }
        if (R.handoffFromMain) {
          completeMainHandoff();
        } else if (R.playing && !R.wasmSrc) {
          var at = R.loop ? (R.loop.start + (R.loopPaused || 0)) : (R.wasmPos || 0);
          startWasmSource(at);
        }
      } else if (msg.type === 'loopReady') {
        R.wasmLoopKey = msg.start.toFixed(4) + '|' + msg.end.toFixed(4);
        requestWasmView();
      } else if (msg.type === 'viewReady') {
        R.wasmViewInFlight = false;
        if (msg.levels) {
          R.wasmLevels = msg.levels;
          setGains();
        }
        if (msg.marks) {
          R.wasmMarks = msg.marks;
        }
        if (R.open && msg.reqId === R.wasmViewReq) {
          var wait2 = el('refine-wait');
          if (wait2) { wait2.classList.add('hidden'); }
          var viewData = {
            bytes: msg.bytes,
            columns: msg.columns,
            rows: msg.rows,
            seconds: msg.seconds,
            top: msg.top,
            which: msg.which,
            channel: msg.channel,
            useLoop: msg.useLoop
          };
          R.wasmLastData = viewData;
          render(viewData);
        }
        if (R.wasmViewQueued) {
          R.wasmViewQueued = false;
          requestWasmView();
        }
      } else if (msg.type === 'error') {
        R.wasmViewInFlight = false;
        if (!R.wasmReady) {
          fallbackToServer();
        }
      }
    };
    worker.onerror = function () {
      R.wasmViewInFlight = false;
      if (!R.wasmReady) { fallbackToServer(); }
    };
    R.wasmWorker = worker;
    return worker;
  }

  function sendWasmLoop() {
    if (!R.wasmMode || !R.wasmReady || !R.loop || !R.wasmWorker) { return; }
    var canvas = el('refine-spec');
    var maxCols = Math.max(64, Math.min(800, (canvas && canvas.clientWidth) || 800));
    R.wasmWorker.postMessage({
      type: 'setLoop',
      songId: R.wasmSongId,
      start: R.loop.start,
      end: R.loop.end,
      maxCols: maxCols
    });
  }

  function requestWasmView() {
    if (!R.wasmMode || !R.wasmReady || !R.wasmWorker || !R.open) { return; }
    if (R.wasmViewInFlight) {
      R.wasmViewQueued = true;
      return;
    }
    var useLoop = Boolean(R.loop && R.zoom);
    if (useLoop) {
      var wantKey = R.loop.start.toFixed(4) + '|' + R.loop.end.toFixed(4);
      if (R.wasmLoopKey !== wantKey) {
        sendWasmLoop();
        return;
      }
    }
    R.wasmViewInFlight = true;
    R.wasmViewQueued = false;
    var reqId = ++R.wasmViewReq;
    R.wasmWorker.postMessage({
      type: 'renderView',
      reqId: reqId,
      songId: R.wasmSongId,
      useLoop: useLoop,
      strengths: asked(),
      spots: exportSpots(),
      which: R.which,
      channel: R.view.channel
    });
  }

  async function completeMainHandoff() {
    var ho = R.handoffFromMain;
    if (!ho || !R.open || !R.take || R.take.id !== ho.takeId) {
      R.handoffFromMain = null;
      return;
    }
    // Wait for any in-flight mastering/vocal chain initialization while main #audio keeps playing
    // seamlessly, so the handoff matches Master + Vocal balance 1:1 with zero level jump.
    if (R.rackOn && (R.rackBuilding || R.vocalLoading)) {
      try {
        await Promise.all([
          R.rackBuilding || Promise.resolve(),
          R.vocalLoading ? R.vocalLoading.promise : Promise.resolve()
        ]);
      } catch (e) {}
      if (!R.handoffFromMain || R.handoffFromMain !== ho || !R.open || !R.take || R.take.id !== ho.takeId) {
        return;
      }
    }
    R.handoffFromMain = null;
    cancelHandoffTimer();
    var mainAudio = document.getElementById('audio');
    var mainStillPlaying = Boolean(mainAudio && !mainAudio.paused && Number.isFinite(mainAudio.currentTime));
    var at = mainStillPlaying ? mainAudio.currentTime : ho.fallbackAt;
    if (R.loop) {
      R.loop = null; R.bufs = null; R.bufLevels = null; R.loopPaused = 0; R.wasmLoopKey = '';
      paintLoopBar();
    }
    if (R.wasmMode && R.wasmReady && R.origBuf && mainStillPlaying) {
      // Pre-roll WASM worklet by its lookahead latency so Refined/Original emerges
      // at the exact timestamp the main player reaches when we pause it (zero gap).
      var lead = 0.015 + (R.wasmLatencySec || 0.128);
      var targetAt = Math.max(0, Math.min(Math.max(0, (R.origBuf.duration || songSeconds()) - 0.05), at + lead));
      ensureCtx().resume();
      // Keep Refine outputs muted during the 140 ms pre-roll while main #audio covers it
      WHICH.forEach(function (w) {
        if (R.gains[w]) { R.gains[w].gain.setValueAtTime(0, R.ctx.currentTime); }
      });
      R.wasmPos = targetAt;
      R.playing = true;
      startWasmSource(targetAt);
      paintAB();
      tick();
      handoffTimer = setTimeout(function () {
        handoffTimer = 0;
        if (!R.open || !R.playing) { return; }
        if (typeof window.stopOtherAudio === 'function') { window.stopOtherAudio('refine'); }
        setGains();
      }, Math.max(20, Math.round(lead * 1000)));
      return;
    }
    if (R.wasmMode) {
      R.wasmPos = Math.max(0, Math.min(songSeconds() || at, at));
    } else {
      seek(at);
    }
    play();
  }

  function fallbackToServer() {
    if (!R.wasmMode) { return; }
    stopWasmSource();
    R.wasmMode = false;
    R.wasmReady = false;
    R.wasmLoading = false;
    paintAB();
    loadMedia();
    autoSoon(0);
    if (R.handoffFromMain) { completeMainHandoff(); }
    if (R.loop) { fetchLoop(false); }
    requestAnimationFrame(drawSpec);
  }

  async function initWasmForTake(take) {
    if (R.wasmAbort) {
      try { R.wasmAbort.abort(); } catch (e) {}
      R.wasmAbort = null;
    }
    var controller = typeof AbortController !== 'undefined' ? new AbortController() : null;
    R.wasmAbort = controller;
    var songId = ++R.wasmSongId;
    R.wasmMode = true;
    R.wasmReady = false;
    R.wasmLoading = true;
    R.origBuf = null;
    R.wasmLevels = null;
    R.wasmMarks = null;
    R.wasmLastData = null;
    R.wasmLoopKey = '';
    R.wasmViewInFlight = false;
    R.wasmViewQueued = false;

    var wait = el('refine-wait');
    if (wait) { wait.textContent = t('Drawing the spectrogram\u2026'); wait.classList.remove('hidden'); }

    try {
      var ctx = ensureCtx();
      if (!WasmRefine.supported(ctx)) {
        fallbackToServer();
        return;
      }
      var pair = await Promise.all([
        WasmRefine.loadModule(),
        WasmRefine.ensureWorklet(ctx),
        fetch(audioUrl('original'), { signal: controller ? controller.signal : undefined }).then(function (r) {
          if (!r.ok) { throw new Error('Audio fetch failed: ' + r.status); }
          return r.arrayBuffer();
        })
      ]);
      if (songId !== R.wasmSongId || R.take !== take) { return; }

      var mod = pair[0];
      var decoded = await ctx.decodeAudioData(pair[2]);
      if (songId !== R.wasmSongId || R.take !== take) { return; }

      if (!R.wasmWorklet) {
        var node = new window.AudioWorkletNode(ctx, 'yeufonic-refine-dsp', {
          numberOfInputs: 1,
          numberOfOutputs: 3,
          outputChannelCount: [2, 2, 2],
          channelCount: 2,
          channelCountMode: 'explicit',
          processorOptions: { wasmModule: mod, initialStrengths: asked(), initialSpots: exportSpots() }
        });
        node.connect(R.gains.original, 0);
        node.connect(R.gains.refined, 1);
        node.connect(R.gains.removed, 2);
        if (R.origMixGain) { R.origMixGain.connect(node); }
        if (R.vocalMixer && R.vocalMixer.outputNode) {
          try { R.vocalMixer.outputNode.connect(node); } catch (e) {}
        }
        R.wasmLatencySec = (12 * 512) / (ctx.sampleRate || 48000);
        if (node.port) {
          node.port.onmessage = function (ev) {
            var m = ev && ev.data;
            if (m && m.type === 'ready' && m.latencySamples) {
              R.wasmLatencySec = m.latencySamples / (ctx.sampleRate || 48000);
            }
          };
        }
        R.wasmWorklet = node;
      }

      R.origBuf = decoded;
      R.songSeconds = decoded.duration || R.songSeconds;
      var L = new Float32Array(decoded.getChannelData(0));
      var Rr = new Float32Array(decoded.numberOfChannels > 1 ? decoded.getChannelData(1) : L);
      var worker = ensureWasmWorker();
      worker.postMessage(
        {
          type: 'loadSong',
          songId: songId,
          sampleRate: decoded.sampleRate,
          left: L,
          right: Rr,
          maxCols: 1600,
          wasmModule: mod,
          wasmUrl: WasmRefine.WASM_URL
        },
        [L.buffer, Rr.buffer]
      );
    } catch (err) {
      if (err && err.name === 'AbortError') { return; }
      if (songId === R.wasmSongId && R.take === take) {
        if (typeof console !== 'undefined' && console.warn) {
          console.warn('[refine] WASM preview unavailable, falling back to server:', err);
        }
        fallbackToServer();
      }
    } finally {
      if (R.wasmAbort === controller) { R.wasmAbort = null; }
    }
  }

  async function fetchLoop(fresh) {
    if (!R.loop || !R.take) { return; }
    abortLoopFetch();
    var controller = typeof AbortController !== 'undefined' ? new AbortController() : null;
    R.loopAbort = controller;
    var ask = ++R.loopAsk, loop = R.loop, busy = el('refine-loop-busy');
    var timer = setTimeout(function () { busy.textContent = t('Refining the loop…'); }, 150);
    try {
      var res = await fetch('/api/takes/' + encodeURIComponent(R.take.id) + '/refine/loop', {
        method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ strengths: asked(), spots: exportSpots(), start: loop.start, end: loop.end }),
        signal: controller ? controller.signal : undefined
      });
      if (!res.ok) {
        var why = '';
        try { why = (await res.json()).detail; } catch (e) { /* not JSON */ }
        throw new Error(typeof why === 'string' && why ? why : t('The loop could not be refined.'));
      }
      var raw = new Int16Array(await res.arrayBuffer());
      if (ask !== R.loopAsk || loop !== R.loop) { return; }
      var rate = Number(res.headers.get('X-Rate')) || 48000;
      var made = toBuffers(raw, rate);
      var phase = R.playing && R.sources.length ? now() - loop.start : (R.loopPaused || 0);
      R.bufs = made.buffers;
      R.bufLevels = made.levels;
      R.loopVersion++;
      busy.textContent = '';
      setGains();
      if (R.playing) { startSources(phase); }
      else if (fresh && R.resume) { R.resume = false; play(); }
      paintAB();
      // Start the new loop audio first, then redraw the zoomed spectrogram on the next paint frame.
      requestAnimationFrame(drawSpec);
    } catch (err) {
      if (err && err.name === 'AbortError') { return; }
      if (ask === R.loopAsk) { busy.textContent = err.message; }
    } finally {
      clearTimeout(timer);
      if (R.loopAbort === controller) { R.loopAbort = null; }
    }
  }

  // Six interleaved channels (original, refined, removed; left and right) to three stereo AudioBuffers.
  function toBuffers(raw, rate) {
    var frames = Math.floor(raw.length / 6), ctx = ensureCtx(), out = {}, lv = {};
    WHICH.forEach(function (w, k) {
      var b = ctx.createBuffer(2, Math.max(1, frames), rate), sum = 0;
      for (var c = 0; c < 2; c++) {
        var d = b.getChannelData(c), at = k * 2 + c;
        for (var i = 0; i < frames; i++) { var v = raw[i * 6 + at] / 32768; d[i] = v; sum += v * v; }
      }
      out[w] = b;
      lv[w] = 10 * Math.log10(sum / Math.max(1, frames * 2) + 1e-12);
    });
    return { buffers: out, levels: lv };
  }

  // ------------------------------------------------------------------ spectrogram
  function lut() {
    var key = R.view.palette;
    if (R.lut && R.lut.key === key) { return R.lut.table; }
    var stops = PALETTES[key] || PALETTES.ember;
    var table = new Uint8ClampedArray(256 * 3);
    for (var i = 0; i < 256; i++) {
      var x = i / 255, j = 1;
      while (j < stops.length - 1 && stops[j][0] < x) { j++; }
      var a = stops[j - 1], b = stops[j], f = (x - a[0]) / Math.max(1e-6, b[0] - a[0]);
      for (var c = 0; c < 3; c++) { table[i * 3 + c] = a[c + 1] + (b[c + 1] - a[c + 1]) * f; }
    }
    R.lut = { key: key, table: table };
    return table;
  }

  var SPEC_CACHE_MAX = 16;
  function specCachePut(key, data) {
    if (!R.specCache[key]) {
      R.specCacheKeys.push(key);
      while (R.specCacheKeys.length > SPEC_CACHE_MAX) {
        var old = R.specCacheKeys.shift();
        delete R.specCache[old];
      }
    }
    R.specCache[key] = data;
  }

  async function fetchSpec(which) {
    var key = 'song|' + which + '|' + R.view.channel + '|' + (which === 'original' ? '' : R.result.key);
    if (R.specCache[key]) { return R.specCache[key]; }
    var url = '/api/takes/' + encodeURIComponent(R.take.id) + '/refine/spectrogram?which=' + which + '&channel=' + R.view.channel +
      '&columns=1600' + (which === 'original' ? '' : '&key=' + R.result.key);
    var res = await fetch(url);
    if (!res.ok) { throw new Error(t('The spectrogram could not be made.')); }
    var data = {
      bytes: new Uint8Array(await res.arrayBuffer()),
      columns: Number(res.headers.get('X-Columns')), rows: Number(res.headers.get('X-Rows')),
      seconds: Number(res.headers.get('X-Seconds')), top: Number(res.headers.get('X-Top-Hz'))
    };
    R.songSeconds = data.seconds;
    specCachePut(key, data);
    return data;
  }

  // An in-place radix-2 FFT of FFT points (re, im).
  var fftTables = null;
  function fftSetup() {
    if (fftTables) { return fftTables; }
    var n = FFT, rev = new Uint32Array(n), bits = Math.log2(n);
    for (var i = 0; i < n; i++) {
      var r = 0;
      for (var b = 0; b < bits; b++) { r = (r << 1) | ((i >> b) & 1); }
      rev[i] = r;
    }
    var cos = new Float64Array(n / 2), sin = new Float64Array(n / 2);
    for (var k = 0; k < n / 2; k++) { cos[k] = Math.cos(2 * Math.PI * k / n); sin[k] = -Math.sin(2 * Math.PI * k / n); }
    var win = new Float64Array(n);
    for (var w = 0; w < n; w++) { win[w] = 0.5 - 0.5 * Math.cos(2 * Math.PI * w / n); }
    fftTables = { rev: rev, cos: cos, sin: sin, win: win };
    return fftTables;
  }

  function fft(re, im) {
    var n = FFT, T = fftSetup();
    for (var x = 0; x < n; x++) {
      var y = T.rev[x];
      if (y > x) { var tr = re[x]; re[x] = re[y]; re[y] = tr; var ti = im[x]; im[x] = im[y]; im[y] = ti; }
    }
    for (var size = 2; size <= n; size <<= 1) {
      var half = size >> 1, step = n / size;
      for (var start = 0; start < n; start += size) {
        for (var j = 0; j < half; j++) {
          var c = T.cos[j * step], s = T.sin[j * step];
          var a = start + j, bb = a + half;
          var xr = re[bb] * c - im[bb] * s, xi = re[bb] * s + im[bb] * c;
          re[bb] = re[a] - xr; im[bb] = im[a] - xi;
          re[a] += xr; im[a] += xi;
        }
      }
    }
  }

  // The loop's picture, made here from the samples it plays, in the server's form.
  function loopSpec(which) {
    var key = 'loop|' + which + '|' + R.view.channel + '|' + R.loopVersion;
    if (R.specCache[key]) { return R.specCache[key]; }
    var buf = R.bufs[which], L = buf.getChannelData(0), Rr = buf.getChannelData(1), n = L.length;
    var ch = R.view.channel, parts;
    if (ch === 'left') { parts = [L]; }
    else if (ch === 'right') { parts = [Rr]; }
    else if (ch === 'mid' || ch === 'side') {
      var m = new Float32Array(n), sign = ch === 'mid' ? 1 : -1;
      for (var i = 0; i < n; i++) { m[i] = (L[i] + sign * Rr[i]) * 0.5; }
      parts = [m];
    } else { parts = [L, Rr]; }
    var columns = Math.max(64, Math.min(800, el('refine-spec').clientWidth || 800));
    var hop = Math.max(1, Math.ceil(n / columns));
    columns = Math.ceil(n / hop);
    var win = fftSetup().win, ref = FFT / 4;                // a full-scale sine reads 0 dBFS (the window's sum / 2)
    var bytes = new Uint8Array(SPEC_ROWS * columns), per = (FFT / 2) / SPEC_ROWS;
    var re = new Float64Array(FFT), im = new Float64Array(FFT), best = new Float64Array(SPEC_ROWS);
    for (var col = 0; col < columns; col++) {
      best.fill(0);
      var centre = col * hop + (hop >> 1);
      for (var p = 0; p < parts.length; p++) {
        var x = parts[p];
        for (var k = 0; k < FFT; k++) {
          var at = centre - FFT / 2 + k;
          re[k] = at >= 0 && at < n ? x[at] * win[k] : 0;
          im[k] = 0;
        }
        fft(re, im);
        for (var row = 0; row < SPEC_ROWS; row++) {
          var most = 0;
          for (var q = 0; q < per; q++) {
            var bin = row * per + q, mag = re[bin] * re[bin] + im[bin] * im[bin];
            if (mag > most) { most = mag; }
          }
          if (most > best[row]) { best[row] = most; }
        }
      }
      for (var r2 = 0; r2 < SPEC_ROWS; r2++) {
        var db = 10 * Math.log10(best[r2] / (ref * ref) + 1e-14);
        bytes[r2 * columns + col] = Math.max(0, Math.min(255, (db + 120) / 120 * 255));
      }
    }
    var data = { bytes: bytes, columns: columns, rows: SPEC_ROWS, seconds: n / buf.sampleRate, top: buf.sampleRate / 2 };
    specCachePut(key, data);
    return data;
  }

  var drawToken = 0;
  async function drawSpec(reuseCached) {
    if (!R.open) { return; }
    if (R.wasmMode) {
      if (reuseCached && R.wasmLastData &&
          R.wasmLastData.which === R.which &&
          R.wasmLastData.channel === R.view.channel &&
          R.wasmLastData.useLoop === Boolean(R.loop && R.zoom)) {
        render(R.wasmLastData);
        return;
      }
      if (R.wasmReady) {
        requestWasmView();
      }
      return;
    }
    var token = ++drawToken;
    var wait = el('refine-wait');
    var data;
    if (R.loop && R.zoom) {
      if (!R.bufs) { wait.textContent = t('Refining the loop…'); wait.classList.remove('hidden'); return; }
      data = loopSpec(R.which);
    } else {
      var which = R.which !== 'original' && !R.result ? 'original' : R.which;
      var timer = setTimeout(function () { wait.textContent = t('Drawing the spectrogram…'); wait.classList.remove('hidden'); }, 250);
      try { data = await fetchSpec(which); } catch (err) {
        clearTimeout(timer);
        wait.textContent = err.message; wait.classList.remove('hidden');
        return;
      }
      clearTimeout(timer);
    }
    wait.classList.add('hidden');
    if (token !== drawToken) { return; }
    render(data);
  }

  function render(data) {
    var canvas = el('refine-spec');
    var w = Math.max(200, canvas.clientWidth), h = Math.max(120, canvas.clientHeight);
    var dpr = Math.min(2, window.devicePixelRatio || 1);
    var H = Math.round(h * dpr);
    var img = new ImageData(data.columns, H);
    var table = lut();
    var top = Math.min(R.view.range, data.top), lo = 30, floor = R.view.floor;
    var rowFor = new Int32Array(H);
    for (var y = 0; y < H; y++) {
      var frac = 1 - y / (H - 1);
      var f = R.view.scale === 'log' ? lo * Math.pow(top / lo, frac) : top * frac;
      rowFor[y] = Math.max(0, Math.min(data.rows - 1, Math.floor(f / data.top * data.rows)));
    }
    var scale = 255 / -floor;
    for (var yy = 0; yy < H; yy++) {
      var base = rowFor[yy] * data.columns, out = yy * data.columns * 4;
      for (var x = 0; x < data.columns; x++) {
        var db = data.bytes[base + x] / 255 * 120 - 120;
        var v = db <= floor ? 0 : Math.min(255, (db - floor) * scale) | 0;
        var o = out + x * 4;
        img.data[o] = table[v * 3]; img.data[o + 1] = table[v * 3 + 1]; img.data[o + 2] = table[v * 3 + 2]; img.data[o + 3] = 255;
      }
    }
    var off = document.createElement('canvas');
    off.width = data.columns; off.height = H;
    off.getContext('2d').putImageData(img, 0, 0);
    canvas.width = Math.round(w * dpr); canvas.height = H;
    var g = canvas.getContext('2d');
    g.imageSmoothingEnabled = true;
    g.drawImage(off, 0, 0, canvas.width, canvas.height);
    R.top = top;
    paintAxis(top, lo);
    paintMarks();
    paintHead();
    paintSpotsOverlay();
  }

  function paintAxis(top, lo) {
    var axis = el('refine-axis'), canvas = el('refine-spec');
    var ticks = [50, 100, 200, 500, 1000, 2000, 5000, 10000, 16000, 20000].filter(function (f) { return f <= top && f >= lo; });
    if (R.view.scale === 'linear') { ticks = [0.25, 0.5, 0.75].map(function (k) { return Math.round(top * k / 1000) * 1000; }); }
    axis.innerHTML = ticks.map(function (f) {
      var frac = R.view.scale === 'log' ? Math.log(f / lo) / Math.log(top / lo) : f / top;
      var y = canvas.offsetTop + canvas.clientHeight * (1 - frac);
      return '<span style="top:' + y.toFixed(0) + 'px">' + (f >= 1000 ? (f / 1000) + 'k' : f) + '</span>';
    }).join('');
  }

  function paintMarks() {
    var c = el('refine-marks');
    if (!c) { return; }
    var w = Math.max(200, c.clientWidth), h = Math.max(16, c.clientHeight);
    c.width = w; c.height = h;
    var g = c.getContext('2d');
    g.clearRect(0, 0, w, h);
    var marks = (R.wasmMode && R.wasmMarks) ? R.wasmMarks : (R.result && R.result.marks);
    if (marks && marks.length) {
      // Drawn from the stretch where least was taken out to where most was: the peaks are where to listen.
      var most = Math.max.apply(null, marks), least = Math.min.apply(null, marks);
      var bw = w / marks.length;
      for (var i = 0; i < marks.length; i++) {
        var k = most > least ? (marks[i] - least) / (most - least) : 0;
        if (k <= 0.05) { continue; }
        g.fillStyle = 'rgba(232, 84, 72, ' + (0.25 + 0.75 * k).toFixed(2) + ')';
        g.fillRect(i * bw, h * (1 - k), Math.max(1, bw), h * k);
      }
    }
    if (R.loop) {
      var total = songSeconds() || 1;
      g.strokeStyle = 'rgba(255, 255, 255, 0.85)';
      g.lineWidth = 1;
      g.strokeRect(R.loop.start / total * w + 0.5, 0.5, Math.max(2, (R.loop.end - R.loop.start) / total * w), h - 1);
    }
  }

  // ------------------------------------------------------------------ running it
  // The whole song, refined with what the sliders say: a moment after they stop moving, or when a take opens with
  // none to match.  While a loop is being tried it waits (the loop is what is heard, and wants the processor),
  // and catches up when the loop is let go.  What was heard before goes on playing until the new one is ready;
  // settings used before come back at once, kept beside the take.
  var autoTimer = 0;
  function autoSoon(delay) {
    if (R.wasmMode) { return; }
    clearTimeout(autoTimer);
    autoTimer = setTimeout(function () {
      if (R.open && R.take && !R.loop && !R.busy && !resultCurrent()) { run(); }
    }, delay === undefined ? 900 : delay);
  }

  async function run() {
    if (R.busy || !R.take) { return false; }
    var wanted = asked(), spots = exportSpots(), take = R.take;
    R.busy = true;
    paintAB();
    var timer = setTimeout(function () { el('refine-said').textContent = t('Refining the whole song\u2026'); }, 300);
    try {
      var res = await api('/api/takes/' + encodeURIComponent(take.id) + '/refine', {
        method: 'POST', body: JSON.stringify({ strengths: wanted, spots: spots, keep_settings: Boolean(R.touched) })
      });
      if (R.touched) {
        take.refined = storedRefinedJson(wanted, spots);
        R.changedTakes = true;
      }
      if (R.take !== take) { return false; }
      R.result = res;
      if (!R.wasmMode) {
        var was = R.playing && !R.loop, at = now();
        if (was) { pause(); }
        loadMedia();
        if (!R.loop) { seek(at); }
        el('refine-said').textContent = (sameAsked(res.strengths || {}, asked()) && sameSpots(res.spots || [], exportSpots()))
          ? t('The whole song is up to date') : '';
        setGains();
        paintAB();
        drawSpec();
        if (was) { play(); }
      } else {
        el('refine-said').textContent = '';
      }
      return true;
    } catch (err) {
      if (R.take === take) { el('refine-said').textContent = (typeof tr === 'function' ? tr(err.message) : err.message); }
      return false;
    } finally {
      clearTimeout(timer);
      R.busy = false;
      if (R.open) { paintAB(); }
      autoSoon(200);           // the sliders may have moved on while this one was made
    }
  }

  async function keep() {
    if (R.busy) { return; }
    if (!resultCurrent() && !(await run())) { return; }
    R.busy = true;
    paintAB();
    try {
      var res = await api('/api/takes/' + encodeURIComponent(R.take.id) + '/refine/' + R.result.key + '/keep', { method: 'POST' });
      if (typeof toast === 'function') { toast(t('Kept as "{title}"', { title: res.title }), 'ok'); }
      // Done here: the new take is chosen in the library, where it plays, saves and masters like any other.
      close({ stopPlayback: true });
      if (typeof loadTakes === 'function') { await loadTakes(); }
      if (typeof selectTake === 'function') {
        try { selectTake(await api('/api/takes/' + encodeURIComponent(res.id))); } catch (e) { /* the list has it */ }
      }
    } catch (err) {
      if (typeof toast === 'function') { toast(typeof tr === 'function' ? tr(err.message) : err.message, 'bad'); }
    } finally {
      R.busy = false;
      paintAB();
    }
  }

  // A preset sets every fix: those it uses on at its strength, the rest off (keeping their sliders for later).
  function applyPreset(id) {
    var values = R.presets && R.presets[id];
    if (!values) { return; }
    R.preset = id;
    FIXES.forEach(function (f) {
      var v = Number(values[f.id]) || 0;
      R.on[f.id] = v > 0;
      if (v > 0) { R.strengths[f.id] = v; }
    });
    paintSide();
    settingsChanged();
  }

  // ------------------------------------------------------------------ wiring
  function wire(shell) {
    el('refine-close').addEventListener('click', close);
    el('refine-keep').addEventListener('click', keep);
    el('refine-home').addEventListener('click', rewindToStart);
    el('refine-back').addEventListener('click', function () { nudge(-10); });
    el('refine-play').addEventListener('click', function () { if (R.playing) { pause(); } else { play(); } });
    el('refine-fwd').addEventListener('click', function () { nudge(10); });
    el('refine-marks').addEventListener('click', function (event) {
      var c = el('refine-marks'), r = c.getBoundingClientRect(), total = songSeconds();
      if (!total || r.width <= 0) { return; }
      var sec = Math.max(0, Math.min(total, ((event.clientX - r.left) / r.width) * total));
      if (R.loop && (sec < R.loop.start || sec > R.loop.end)) {
        clearLoop();
      }
      seek(sec);
    });
    el('refine-match').addEventListener('change', function () { R.match = this.checked; setGains(); });
    el('refine-lift').addEventListener('change', function () { R.lift = this.checked; setGains(); });
    el('refine-rack').addEventListener('change', function () { R.rackUserTouched = true; R.rackOn = this.checked; routeRack(); });
    var volEl = el('volume');
    if (volEl) {
      volEl.addEventListener('input', function () { if (R.open) { setGains(); } });
    }
    var muteEl = el('btn-mute');
    if (muteEl) {
      muteEl.addEventListener('click', function () {
        if (R.open) { setTimeout(setGains, 0); }
      });
    }
    el('refine-zoom').addEventListener('change', function () { R.zoom = this.checked; drawSpec(); paintAB(); });
    el('refine-loop-clear').addEventListener('click', clearLoop);
    shell.addEventListener('click', function (event) {
      var b = event.target.closest('[data-rtool]');
      if (b) {
        R.tool = b.dataset.rtool === 'target' ? 'target' : 'loop';
        paintLoopBar();
        paintSpotsList();
        paintAB();
        return;
      }
      b = event.target.closest('[data-rspots-clear]');
      if (b) {
        R.spots = [];
        R.selectedSpotId = null;
        paintSpotsList();
        paintSpotsOverlay();
        settingsChanged();
        return;
      }
      b = event.target.closest('[data-rspot-del]');
      if (b) {
        event.stopPropagation();
        var delId = Number(b.dataset.rspotDel);
        R.spots = R.spots.filter(function (sp) { return sp.id !== delId; });
        if (R.selectedSpotId === delId) { R.selectedSpotId = R.spots.length ? R.spots[R.spots.length - 1].id : null; }
        paintSpotsList();
        paintSpotsOverlay();
        settingsChanged();
        return;
      }
      b = event.target.closest('[data-rspot-whole]');
      if (b) {
        var wId = Number(b.dataset.rspotWhole);
        var wsp = R.spots.find(function (sp) { return sp.id === wId; });
        if (wsp) {
          wsp.whole = !wsp.whole;
          R.selectedSpotId = wId;
          paintSpotsList();
          paintSpotsOverlay();
          settingsChanged();
        }
        return;
      }
      b = event.target.closest('[data-rspot-on]');
      if (b) {
        var oId = Number(b.dataset.rspotOn);
        var osp = R.spots.find(function (sp) { return sp.id === oId; });
        if (osp) {
          osp.on = !osp.on;
          R.selectedSpotId = oId;
          paintSpotsList();
          paintSpotsOverlay();
          settingsChanged();
        }
        return;
      }
      b = event.target.closest('[data-rspot-sel]');
      if (b) {
        R.selectedSpotId = Number(b.dataset.rspotSel);
        paintSpotsList();
        paintSpotsOverlay();
        return;
      }
      b = event.target.closest('[data-rspot-row]');
      if (b && !event.target.closest('input,button')) {
        R.selectedSpotId = Number(b.dataset.rspotRow);
        paintSpotsList();
        paintSpotsOverlay();
        return;
      }
      b = event.target.closest('[data-rmode]');
      if (b) { R.mode = b.dataset.rmode; paintSide(); return; }
      b = event.target.closest('[data-rfix]');
      if (b) {
        var id = b.dataset.rfix;
        R.on[id] = !R.on[id];
        if (R.on[id] && !R.strengths[id]) { R.strengths[id] = 0.5; }
        R.preset = null;
        paintSide();
        settingsChanged();
        return;
      }
      b = event.target.closest('[data-rpreset]');
      if (b) { applyPreset(b.dataset.rpreset); return; }
      b = event.target.closest('[data-rwhich]');
      if (b && !b.disabled) { choose(b.dataset.rwhich); }
    });
    shell.addEventListener('input', function (event) {
      var hzEl = event.target.closest('[data-rspot-lo],[data-rspot-hi]');
      if (hzEl) {
        var isLo = hzEl.hasAttribute('data-rspot-lo');
        var hzId = Number(isLo ? hzEl.dataset.rspotLo : hzEl.dataset.rspotHi);
        var hsp = R.spots.find(function (x) { return x.id === hzId; });
        var rawV = Number(hzEl.value);
        if (hsp && Number.isFinite(rawV) && rawV >= 30 && rawV <= 24000) {
          if (isLo) {
            if (rawV <= hsp.hi_hz - 20) {
              hsp.lo_hz = Math.round(rawV * 10) / 10;
            } else {
              return;
            }
          } else {
            if (rawV >= hsp.lo_hz + 20) {
              hsp.hi_hz = Math.round(rawV * 10) / 10;
            } else {
              return;
            }
          }
          R.selectedSpotId = hzId;
          syncSpotDom(hsp);
          settingsChanged();
        }
        return;
      }
      var sd = event.target.closest('[data-rspot-depth]');
      if (sd) {
        var sId = Number(sd.dataset.rspotDepth);
        var sp = R.spots.find(function (x) { return x.id === sId; });
        if (sp) {
          sp.depth = Math.max(0, Math.min(MAX_SPOT_DEPTH, Number(sd.value) || 0));
          R.selectedSpotId = sId;
          var sval = sd.parentNode.querySelector('.refine-spot-val');
          if (sval) { sval.textContent = '\u2212' + Math.round(sp.depth) + ' dB'; }
          paintSpotsOverlay();
          settingsChanged();
        }
        return;
      }
      var s = event.target.closest('[data-rstrength]');
      if (!s) { return; }
      R.strengths[s.dataset.rstrength] = Number(s.value) / 100;
      R.preset = null;
      var val = s.parentNode.querySelector('.refine-fix-val');
      if (val) { val.textContent = s.value + '%'; }
      s.parentNode.classList.toggle('over', Number(s.value) > 100);
      settingsChanged();
    });
    shell.addEventListener('change', function (event) {
      var hzEl = event.target.closest('[data-rspot-lo],[data-rspot-hi]');
      if (hzEl) {
        var isLo = hzEl.hasAttribute('data-rspot-lo');
        var hzId = Number(isLo ? hzEl.dataset.rspotLo : hzEl.dataset.rspotHi);
        var hsp = R.spots.find(function (x) { return x.id === hzId; });
        if (hsp) {
          var v = Number(hzEl.value);
          if (!Number.isFinite(v)) { v = isLo ? hsp.lo_hz : hsp.hi_hz; }
          if (isLo) {
            hsp.lo_hz = Math.round(Math.max(30, Math.min(hsp.hi_hz - 20, v)) * 10) / 10;
            hzEl.value = String(Math.round(hsp.lo_hz));
          } else {
            hsp.hi_hz = Math.round(Math.max(hsp.lo_hz + 20, Math.min(24000, v)) * 10) / 10;
            hzEl.value = String(Math.round(hsp.hi_hz));
          }
          syncSpotDom(hsp);
          paintSpotsOverlay();
          settingsChanged();
        }
        return;
      }
      var s = event.target.closest('[data-rview]');
      if (!s) { return; }
      var key = s.dataset.rview;
      R.view[key] = key === 'range' || key === 'floor' ? Number(s.value) : s.value;
      drawSpec(key !== 'channel');
    });
    // Resize or move existing target boxes directly via their edges or header pill
    var spotLayer = el('refine-spots-layer');
    spotLayer.addEventListener('pointerdown', function (event) {
      if (event.button !== 0 || event.target.closest('[data-rspot-del]')) { return; }
      var edge = event.target.closest('[data-rspot-edge]');
      var tag = !edge && event.target.closest('[data-rspot-sel]');
      var box = !edge && !tag && event.target.closest('[data-rspot-box]');
      if (!edge && !tag && !box) { return; }
      var id = Number(edge ? edge.dataset.rspotId : (tag ? tag.dataset.rspotSel : box.dataset.rspotBox));
      var sp = R.spots.find(function (x) { return x.id === id; });
      if (!sp) { return; }
      event.preventDefault();
      event.stopPropagation();
      R.selectedSpotId = id;
      spotLayer.setPointerCapture(event.pointerId);
      R.spotEdit = {
        id: id,
        kind: edge ? edge.dataset.rspotEdge : 'move',
        startX: event.clientX,
        startY: event.clientY,
        startT: timeAt(event.clientX),
        orig: { start: sp.start, end: sp.end, lo_hz: sp.lo_hz, hi_hz: sp.hi_hz },
        moved: false
      };
      Array.prototype.forEach.call(spotLayer.querySelectorAll('[data-rspot-box]'), function (elBox) {
        var isThis = Number(elBox.dataset.rspotBox) === id;
        elBox.classList.toggle('selected', isThis);
        elBox.classList.toggle('dragging', isThis && !edge);
      });
      Array.prototype.forEach.call(document.querySelectorAll('[data-rspot-row]'), function (elRow) {
        elRow.classList.toggle('selected', Number(elRow.dataset.rspotRow) === id);
      });
    });
    spotLayer.addEventListener('pointermove', function (event) {
      var ed = R.spotEdit;
      if (!ed) { return; }
      var sp = R.spots.find(function (x) { return x.id === ed.id; });
      if (!sp) { return; }
      if (!ed.moved && Math.hypot(event.clientX - ed.startX, event.clientY - ed.startY) < 3) { return; }
      ed.moved = true;
      var canvas = el('refine-spec');
      var h = Math.max(1, canvas.clientHeight);
      var total = songSeconds() || ed.orig.end;
      if (ed.kind === 'top') {
        var fTop = Math.max(sp.lo_hz + 20, Math.min(24000, freqAt(event.clientY)));
        sp.hi_hz = Math.round(fTop * 10) / 10;
      } else if (ed.kind === 'bottom') {
        var fBot = Math.max(30, Math.min(sp.hi_hz - 20, freqAt(event.clientY)));
        sp.lo_hz = Math.round(fBot * 10) / 10;
      } else if (ed.kind === 'left' && !sp.whole) {
        var tL = Math.max(0, Math.min(sp.end - 0.05, timeAt(event.clientX)));
        sp.start = Math.round(tL * 1000) / 1000;
      } else if (ed.kind === 'right' && !sp.whole) {
        var tR = Math.max(sp.start + 0.05, Math.min(total, timeAt(event.clientX)));
        sp.end = Math.round(tR * 1000) / 1000;
      } else if (ed.kind === 'move') {
        var dy = event.clientY - ed.startY;
        var yHi0 = yRelOf(ed.orig.hi_hz, h);
        var yLo0 = yRelOf(ed.orig.lo_hz, h);
        var boxH = Math.max(4, yLo0 - yHi0);
        var newYHi = Math.max(0, Math.min(h - boxH, yHi0 + dy));
        var newYLo = Math.min(h, newYHi + boxH);
        var nHi = Math.max(50, Math.min(24000, freqAtRelY(newYHi, h)));
        var nLo = Math.max(30, Math.min(nHi - 20, freqAtRelY(newYLo, h)));
        sp.lo_hz = Math.round(nLo * 10) / 10;
        sp.hi_hz = Math.round(nHi * 10) / 10;
        if (!sp.whole) {
          var dt = timeAt(event.clientX) - ed.startT;
          var dur = ed.orig.end - ed.orig.start;
          var ns = Math.max(0, Math.min(Math.max(0, total - dur), ed.orig.start + dt));
          sp.start = Math.round(ns * 1000) / 1000;
          sp.end = Math.round((ns + dur) * 1000) / 1000;
        }
      }
      syncSpotDom(sp);
      var hb = el('refine-hover');
      if (hb) {
        hb.textContent = (sp.whole ? t('Whole song') : (clockOf(sp.start, true) + '\u2013' + clockOf(sp.end, true))) +
          ' \u00b7 ' + fmtHzRange(sp.lo_hz, sp.hi_hz);
        hb.classList.remove('hidden');
      }
      settingsChanged();
    });
    function finishSpotEdit() {
      if (!R.spotEdit) { return; }
      R.spotEdit = null;
      var hb = el('refine-hover');
      if (hb) { hb.classList.add('hidden'); }
      paintSpotsList();
      paintSpotsOverlay();
    }
    spotLayer.addEventListener('pointerup', finishSpotEdit);
    spotLayer.addEventListener('pointercancel', finishSpotEdit);
    // Drag across the picture to loop a stretch (or draw a target box in Target mode / Shift+drag); a click seeks.
    var canvas = el('refine-spec');
    canvas.addEventListener('pointerdown', function (event) {
      if (event.button !== 0) { return; }
      canvas.setPointerCapture(event.pointerId);
      var mode = (R.tool === 'target' || event.shiftKey) ? 'target' : 'loop';
      R.dragFrom = { x: event.clientX, y: event.clientY, t: timeAt(event.clientX), f: freqAt(event.clientY), mode: mode };
    });
    canvas.addEventListener('pointermove', function (event) {
      hover(event);
      if (!R.dragFrom) { return; }
      if (R.dragFrom.mode === 'target') {
        var dx = Math.abs(event.clientX - R.dragFrom.x);
        var dy = Math.abs(event.clientY - R.dragFrom.y);
        if (dx < 5 && dy < 5 && !R.dragSpot) { return; }
        var t2 = timeAt(event.clientX), f2 = freqAt(event.clientY);
        R.dragSpot = {
          start: Math.min(R.dragFrom.t, t2),
          end: Math.max(R.dragFrom.t, t2),
          lo_hz: Math.min(R.dragFrom.f, f2),
          hi_hz: Math.max(R.dragFrom.f, f2)
        };
        paintSpotDraft();
        var box = el('refine-hover');
        if (box) {
          box.textContent = clockOf(R.dragSpot.start, true) + '\u2013' + clockOf(R.dragSpot.end, true) +
            ' \u00b7 ' + fmtHzRange(R.dragSpot.lo_hz, R.dragSpot.hi_hz);
          box.classList.remove('hidden');
        }
        return;
      }
      if (Math.abs(event.clientX - R.dragFrom.x) < 4 && !R.dragging) { return; }
      R.dragging = { start: R.dragFrom.t, end: timeAt(event.clientX) };
      paintSel();
    });
    canvas.addEventListener('pointerup', function (event) {
      var from = R.dragFrom, drag = R.dragging, ds = R.dragSpot;
      R.dragFrom = null; R.dragging = null; R.dragSpot = null;
      paintSpotDraft();
      if (!from) { return; }
      if (from.mode === 'target') {
        var moved = Math.hypot(event.clientX - from.x, event.clientY - from.y);
        if (ds && moved >= 8 && R.spots.length < MAX_SPOTS) {
          var total = songSeconds() || ds.end;
          var start = Math.max(0, ds.start);
          var end = Math.min(total, ds.end);
          if (end - start < 0.08) {
            var midT = 0.5 * (start + end);
            start = Math.max(0, midT - 0.04);
            end = Math.min(total || (start + 0.08), start + 0.08);
          }
          var loHz = Math.max(30, Math.min(23500, ds.lo_hz));
          var hiHz = Math.max(loHz, Math.min(24000, ds.hi_hz));
          if (hiHz - loHz < 60) {
            var midF = 0.5 * (loHz + hiHz);
            loHz = Math.max(30, midF - 40);
            hiHz = Math.min(24000, loHz + 80);
          }
          var sp = {
            id: ++R.spotSeq,
            start: Math.round(start * 1000) / 1000,
            end: Math.round(end * 1000) / 1000,
            lo_hz: Math.round(loHz * 10) / 10,
            hi_hz: Math.round(hiHz * 10) / 10,
            depth: 18,
            whole: false,
            on: true
          };
          R.spots.push(sp);
          R.selectedSpotId = sp.id;
          paintSpotsList();
          paintSpotsOverlay();
          settingsChanged();
        } else {
          seek(timeAt(event.clientX));
        }
        return;
      }
      if (drag && Math.abs(drag.end - drag.start) >= MIN_LOOP) {
        setLoop(Math.min(drag.start, drag.end), Math.max(drag.start, drag.end));
      } else {
        seek(timeAt(event.clientX));
      }
      paintSel();
    });
    canvas.addEventListener('pointercancel', function () {
      R.dragFrom = null; R.dragging = null; R.dragSpot = null;
      paintSpotDraft();
      paintSel();
    });
    canvas.addEventListener('mouseleave', function () { el('refine-hover').classList.add('hidden'); });
    window.addEventListener('resize', function () { if (R.open) { drawSpec(); } });
  }

  function hover(event) {
    var canvas = el('refine-spec'), r = canvas.getBoundingClientRect(), box = el('refine-hover');
    var fy = 1 - (event.clientY - r.top) / r.height, top = R.top || 24000, lo = 30;
    var f = R.view.scale === 'log' ? lo * Math.pow(top / lo, fy) : top * fy;
    box.textContent = clockOf(timeAt(event.clientX), true) + ' · ' + (f >= 1000 ? (f / 1000).toFixed(1) + ' kHz' : Math.round(f) + ' Hz');
    box.classList.remove('hidden');
  }

  function onKey(event) {
    if (!R.open) { return; }
    var m = el('refine-modal');
    if (m && m.classList.contains('wm-minimized')) { return; }
    if (window.WindowManager && window.WindowManager.topmost() !== 'refine-modal') { return; }
    var target = event.target;
    var typing = target && /^(INPUT|SELECT|TEXTAREA)$/.test(target.tagName) && target.type !== 'range' && target.type !== 'checkbox';
    if (event.key === 'Escape') { event.preventDefault(); event.stopPropagation(); close(); return; }
    if (typing || event.ctrlKey || event.metaKey || event.altKey) { return; }
    if ((event.key === 'r' || event.key === 'R') && !event.shiftKey && !event.repeat) {
      event.preventDefault();
      event.stopPropagation();
      close();
      return;
    }
    if ((event.key === 'm' || event.key === 'M') && !event.shiftKey && !event.repeat && window.Rack && R.take) {
      event.preventDefault();
      event.stopPropagation();
      if (window.Rack.isOpen && String(window.Rack.currentTakeId) === String(R.take.id)) {
        window.Rack.toggle();
      } else {
        window.Rack.openForTake(R.take);
      }
      return;
    }
    if (event.key === 'l' || event.key === 'L' || event.key === '?') { return; }
    if (event.code === 'Space' || event.key === ' ') {
      event.preventDefault(); event.stopPropagation();
      if (target && target.tagName === 'BUTTON') { target.blur(); }
      if (R.playing) { pause(); } else { play(); }
      return;
    }
    if (event.key === 'Home') { event.preventDefault(); event.stopPropagation(); rewindToStart(); return; }
    if (event.key === 'End') { event.preventDefault(); event.stopPropagation(); jumpToEnd(); return; }
    if (event.key === 'ArrowLeft') { event.preventDefault(); event.stopPropagation(); nudge(event.shiftKey ? -2 : -10); return; }
    if (event.key === 'ArrowRight') { event.preventDefault(); event.stopPropagation(); nudge(event.shiftKey ? 2 : 10); return; }
    if (event.key === 'ArrowUp') { event.preventDefault(); event.stopPropagation(); nudgeVolume(5); return; }
    if (event.key === 'ArrowDown') { event.preventDefault(); event.stopPropagation(); nudgeVolume(-5); return; }
    var n = ['1', '2', '3'].indexOf(event.key);
    if (n >= 0) { event.preventDefault(); event.stopPropagation(); choose(WHICH[n]); return; }
    // The page's own hot keys are not for the take behind this one.
    if (event.key.length === 1) { event.stopPropagation(); }
  }

  async function openFromTake(take) {
    var modal = el('refine-modal');
    if (!modal || !take) { return; }
    if (!el('refine-shell').firstChild) { build(); }

    // Detect if the main player is currently playing this take (or another take)
    var mainAudio = document.getElementById('audio');
    var mainPlaying = Boolean(mainAudio && !mainAudio.paused && mainAudio.src);
    var takeUrlA = '/api/takes/' + take.id + '/audio';
    var takeUrlB = '/api/takes/' + encodeURIComponent(take.id) + '/audio';
    var sameTakePlaying = Boolean(mainPlaying && (mainAudio.src.indexOf(takeUrlA) !== -1 || mainAudio.src.indexOf(takeUrlB) !== -1));
    var handoffAt = sameTakePlaying ? Math.max(0, Number(mainAudio.currentTime) || 0) : null;
    if (mainPlaying && !sameTakePlaying && typeof window.stopOtherAudio === 'function') {
      window.stopOtherAudio('refine');
    }
    if (sameTakePlaying) {
      // Unlock AudioContext inside the user gesture so seamless handoff plays without autoplay blocking
      try { ensureCtx().resume(); } catch (e) {}
    }

    var fresh = !R.take || R.take.id !== take.id, back = null;
    if (fresh) {
      pause();
      if (R.take) {
        R.kept[R.take.id] = {
          strengths: Object.assign({}, R.strengths), on: Object.assign({}, R.on), preset: R.preset, mode: R.mode, touched: R.touched,
          spots: exportSpots(),
          result: R.result, loop: R.loop, zoom: R.zoom, which: R.which, at: now(), said: el('refine-said').textContent
        };
      }
      WHICH.forEach(function (w) { if (R.media[w]) { R.media[w].removeAttribute('src'); R.media[w].load(); } });
      abortLoopFetch();
      clearTimeout(loopTimer);
      clearTimeout(saveSettingsTimer);
      stopWasmSource();
      R.result = null; R.specCache = {}; R.specCacheKeys = []; R.which = 'original'; R.loop = null; R.bufs = null; R.bufLevels = null;
      R.songSeconds = 0; R.loopPaused = 0; R.wasmPos = 0;
      R.spots = []; R.selectedSpotId = null; R.dragSpot = null;
      R.vocalParts = null; R.vocalLoading = null;
      teardownVocalMixer();
      el('refine-said').textContent = '';
      R.rackUserTouched = false;
      if (R.rackOn) { R.rackOn = false; el('refine-rack').checked = false; routeRack(); }
      back = R.kept[take.id] || null;
      if (back) {
        R.strengths = Object.assign({}, back.strengths); R.on = Object.assign({}, back.on);
        R.spots = cleanSpotsList(back.spots);
        R.preset = back.preset; R.mode = back.mode; R.result = back.result; R.zoom = back.zoom; R.touched = back.touched;
        R.which = back.which === 'original' || back.result || back.loop ? back.which : 'original';
        el('refine-said').textContent = back.said || '';
      }
    }
    R.take = take;
    R.open = true;
    // If the Mastering Rack is already open on another take, keep it aligned to Refine's take without stealing focus.
    if (window.Rack && window.Rack.isOpen && String(window.Rack.currentTakeId) !== String(take.id) &&
        typeof window.Rack.onTake === 'function') {
      window.Rack.onTake(take);
    }
    applyNormBus(true);
    modal.classList.remove('hidden');
    if (window.WindowManager) {
      window.WindowManager.minimize('refine-modal', false);
      window.WindowManager.bringToFront('refine-modal');
    }
    document.body.classList.add('refine-open');
    if (typeof window.paintTakeChiclets === 'function') { window.paintTakeChiclets(); }
    el('refine-take-name').textContent = take.title || '';
    if (!R.presets) {
      try {
        var opts = await api('/api/refine/options');
        R.presets = opts.presets;
        R.most = opts.most || 1;
      } catch (err) { R.presets = {}; }
    }
    if (fresh && !back) {
      // Opened afresh (or after a reload): the settings kept on the take, if any were chosen; their refine is kept
      // beside it, so it comes back at once.
      R.touched = false;
      var saved = null;
      try { saved = take.refined ? JSON.parse(take.refined) : null; } catch (err) { saved = null; }
      if (saved) {
        FIXES.forEach(function (f) {
          var v = Number(saved[f.id]) || 0;
          R.on[f.id] = v > 0;
          if (v > 0) { R.strengths[f.id] = v; }
        });
        R.spots = cleanSpotsList(saved.spots);
        R.preset = null;
      }
    }
    paintSide();
    paintLoopBar();
    paintSpotsOverlay();
    paintAB();
    var rackEngagedNow = Boolean(window.Rack && (
      (typeof window.Rack.hasActiveMastering === 'function' && window.Rack.hasActiveMastering(take.id)) ||
      (typeof window.Rack.isVocalSolo === 'function' && window.Rack.isVocalSolo() && rackOpenOnThisTake())
    ));
    // If entering Refine while this take is playing with active mastering (or while Mastering Rack is open on it),
    // automatically enable "Through the mastering" so playback hands over with zero level or tonal jump.
    if (!R.rackUserTouched && !R.rackOn && rackEngagedNow && (sameTakePlaying || rackOpenOnThisTake())) {
      R.rackOn = true;
      el('refine-rack').checked = true;
    }
    R.wasmMode = WasmRefine.supported();
    findRack(R.rackOn);
    if (R.rackOn) { routeRack(); }
    R.handoffFromMain = sameTakePlaying ? { takeId: take.id, fallbackAt: handoffAt } : null;
    if (WasmRefine.supported()) {
      if (!sameTakePlaying && back && back.loop) {
        R.loop = back.loop;
        R.loopPaused = Math.max(0, Math.min(back.loop.end - back.loop.start, (back.at || back.loop.start) - back.loop.start));
        paintLoopBar();
      } else if (sameTakePlaying) {
        R.loop = null;
        R.wasmPos = handoffAt;
        paintLoopBar();
      } else if (back && back.at) {
        R.wasmPos = back.at;
      }
      if (fresh || !R.wasmReady || !R.origBuf) {
        initWasmForTake(take);
      } else {
        if (R.wasmWorklet && R.wasmWorklet.port) {
          try {
            R.wasmWorklet.port.postMessage({ type: 'strengths', strengths: asked() });
            R.wasmWorklet.port.postMessage({ type: 'spots', spots: exportSpots() });
          } catch (e) {}
        }
        requestWasmView();
        if (R.handoffFromMain) { completeMainHandoff(); }
      }
    } else {
      R.wasmMode = false;
      loadMedia();
      autoSoon(0);
      if (sameTakePlaying) {
        R.loop = null;
        paintLoopBar();
        completeMainHandoff();
      } else if (back && back.loop) {
        R.loop = back.loop;
        R.loopPaused = Math.max(0, Math.min(back.loop.end - back.loop.start, (back.at || back.loop.start) - back.loop.start));
        paintLoopBar();
        fetchLoop(false);
      } else if (back && back.at) {
        seek(back.at);
      }
      requestAnimationFrame(drawSpec);
    }
  }

  function handoffToMain(take, at) {
    if (!take || !take.id) { return; }
    var audio = document.getElementById('audio');
    if (!audio) { return; }
    // If main #audio is already playing (e.g. closed before opening handoff finished), leave it running.
    if (!audio.paused) { return; }
    var pos = Math.max(0, Number(at) || 0);
    var takeUrlA = '/api/takes/' + take.id + '/audio';
    var takeUrlB = '/api/takes/' + encodeURIComponent(take.id) + '/audio';
    var alreadyLoaded = Boolean(audio.src && (audio.src.indexOf(takeUrlA) !== -1 || audio.src.indexOf(takeUrlB) !== -1));
    function applySeek() {
      try {
        var maxT = isFinite(audio.duration) && audio.duration > 0.1 ? audio.duration - 0.05 : pos;
        audio.currentTime = Math.max(0, Math.min(pos, maxT));
      } catch (e) {}
    }
    if (alreadyLoaded && audio.readyState >= 1) {
      applySeek();
      if (typeof playTake === 'function') {
        playTake(take.id, take);
      } else {
        audio.play().catch(function () {});
      }
      return;
    }
    if (typeof playTake === 'function') {
      playTake(take.id, take);
    }
    if (pos > 0.05) {
      if (audio.readyState >= 1) {
        applySeek();
      } else {
        audio.addEventListener('loadedmetadata', applySeek, { once: true });
      }
    }
  }

  function close(opts) {
    var stopOnly = Boolean(opts && typeof opts === 'object' && opts.stopPlayback);
    var shouldHandoff = Boolean(R.open && R.playing && R.take && !stopOnly);
    var handoffTake = shouldHandoff ? R.take : null;
    var handoffAt = shouldHandoff ? Math.max(0, Number(now()) || 0) : 0;

    R.handoffFromMain = null;
    cancelHandoffTimer();
    abortLoopFetch();
    clearTimeout(loopTimer);
    flushSaveSettings();
    if (R.wasmAbort) {
      try { R.wasmAbort.abort(); } catch (e) {}
      R.wasmAbort = null;
    }
    pause();
    R.open = false;
    var modal = el('refine-modal');
    if (modal) { modal.classList.add('hidden'); }
    document.body.classList.remove('refine-open');
    if (shouldHandoff && handoffTake) {
      handoffToMain(handoffTake, handoffAt);
    }
    if (typeof window.paintTakeChiclets === 'function') { window.paintTakeChiclets(); }
    // A take's settings kept or cleared here light its R on the card.
    if (R.changedTakes && typeof loadTakes === 'function') { R.changedTakes = false; loadTakes(); }
  }

  window.addEventListener('rack:changed', function (ev) {
    if (!R.open || !R.take) { return; }
    var tid = ev && ev.detail && ev.detail.takeId;
    if (tid && String(tid) !== String(R.take.id)) { return; }
    var liveSettings = (window.Rack && typeof window.Rack.settingsFor === 'function')
      ? window.Rack.settingsFor(R.take.id) : null;
    findRack(true);
    if (R.rackOn) { routeRack(liveSettings); }
  });

  document.addEventListener('keydown', onKey, true);
  window.Refine = {
    openFromTake: openFromTake,
    close: close,
    pause: pause,
    togglePlay: function () { if (R.playing) { pause(); } else { play(); } },
    get isOpen() { return R.open; },
    get isPlaying() { return R.playing; },
    get currentTakeId() { return R.take ? R.take.id : null; }
  };
})();

/* =====================================================================
   Yeufonic Vintage Mastering Rack & Channel Strip (rack.js)
   1073 DPX Parametric EQ · 76-LN Compressor · 670 Master Limiter
   Web Audio API · Ultra-low Latency (~2.9ms) · Photorealistic Skeuomorphic UI
   ===================================================================== */

(function (window, document) {
  'use strict';

  // The page's words come from i18n.js; a rack loaded on its own, as the tests load it, keeps its English.
  var I18N = window.I18N || {
    t: function (text, vars) {
      return vars ? text.replace(/\{(\w+)\}/g, function (whole, name) { return vars[name] !== undefined ? vars[name] : whole; }) : text;
    }
  };
  var t = I18N.t;

  // ------------------------------------------------------------- Defaults & Presets
  var PRESETS = {
    'default': {
      name: t('Flat / Transparent'),
      eq: {
        enabled: true,
        preGain: 0,
        hp: 20,
        lowFreq: 60,
        lowGain: 0,
        midFreq: 1600,
        midGain: 0,
        highGain: 0,
        outLevel: 0,
        phase: false,
        // legacy aliases
        mid1Freq: 1600, mid1Gain: 0, highFreq: 12000, airGain: 0
      },
      // out, and waiting at the OUTPUT that gives back what these settings take off: switched in, it
      // compresses without a drop in level, and OUTPUT at 0 is still no gain at all
      comp: { enabled: false, threshold: -18, ratio: 4, attack: 0.015, release: 0.25, makeup: 6.0, mix: 1.0, knee: 10 },
      imager: { enabled: false, bigness: 1, range: 5, stage: 5, harmonics: false, tubeHarmonics: 1, bass: false },
      limit: { enabled: false, drive: 0, ceiling: -0.1, release: 0.08, warmth: false },
      masterBypass: false,
      version: 3
    },
    /* The five below are set by measurement, not by ear alone.  A take arrives finished: at its loudness,
       with its peaks within a decibel or so of full scale.  So each preset turns the input down before it
       adds anything, comes out within about a decibel of the loudness it was given (Radio Ready a little
       more), and keeps its peaks under full scale all the way through, so that the limiter is a guard
       here and not what makes the sound.  The presets these replace came out a good deal louder than
       they went in, and were driven past full scale inside the rack.  The compressor's OUTPUT gives back
       about what its settings take off the loud parts, and no more.  Every ratio is one the rack has a
       button for, so the button is lit when the preset is chosen. */
    'vintage_warmth': {
      name: t('Vintage Tube Warmth'),
      eq: {
        enabled: true,
        preGain: -4,
        hp: 20,
        lowFreq: 110,
        lowGain: 1.5,
        midFreq: 700,
        midGain: 0.5,
        highGain: 1.0,
        outLevel: 0,
        phase: false,
        mid1Freq: 700, mid1Gain: 0.5, highFreq: 12000, airGain: 1.0
      },
      comp: { enabled: true, threshold: -22, ratio: 2, attack: 0.020, release: 0.35, makeup: 4.0, mix: 1.0, knee: 20 },
      imager: { enabled: true, bigness: 2, range: 6, stage: 5, harmonics: true, tubeHarmonics: 2, bass: false },
      limit: { enabled: true, drive: 0, ceiling: -0.5, release: 0.12, warmth: true },
      masterBypass: false,
      version: 3
    },
    'vocal_air': {
      name: t('Vocal Air & Glue'),
      eq: {
        enabled: true,
        preGain: -3,
        hp: 50,
        lowFreq: 110,
        lowGain: -0.5,
        midFreq: 3200,
        midGain: 1.5,
        highGain: 2.0,
        outLevel: 0,
        phase: false,
        mid1Freq: 3200, mid1Gain: 1.5, highFreq: 12000, airGain: 2.0
      },
      comp: { enabled: true, threshold: -20, ratio: 2, attack: 0.010, release: 0.20, makeup: 5.1, mix: 1.0, knee: 12 },
      imager: { enabled: true, bigness: 2, range: 3, stage: 6, harmonics: false, tubeHarmonics: 1, bass: false },
      limit: { enabled: true, drive: 0, ceiling: -0.3, release: 0.08, warmth: false },
      masterBypass: false,
      version: 3
    },
    'radio_master': {
      name: t('Radio Ready Master'),
      eq: {
        enabled: true,
        preGain: -3,
        hp: 50,
        lowFreq: 60,
        lowGain: 1.5,
        midFreq: 1600,
        midGain: 0.5,
        highGain: 1.5,
        outLevel: 0,
        phase: false,
        mid1Freq: 1600, mid1Gain: 0.5, highFreq: 12000, airGain: 1.5
      },
      comp: { enabled: true, threshold: -22, ratio: 4, attack: 0.003, release: 0.15, makeup: 8.8, mix: 1.0, knee: 10 },
      imager: { enabled: true, bigness: 3, range: 5, stage: 5, harmonics: true, tubeHarmonics: 2, bass: false },
      limit: { enabled: true, drive: 0, ceiling: -0.3, release: 0.06, warmth: false },
      masterBypass: false,
      version: 3
    },
    'punchy_bass': {
      name: t('Punchy Club & Bass'),
      eq: {
        enabled: true,
        preGain: -5,
        hp: 20,
        lowFreq: 60,
        lowGain: 2.0,
        midFreq: 3200,
        midGain: 1.0,
        highGain: 1.0,
        outLevel: -0.5,
        phase: false,
        mid1Freq: 3200, mid1Gain: 1.0, highFreq: 12000, airGain: 1.0
      },
      comp: { enabled: true, threshold: -16, ratio: 4, attack: 0.020, release: 0.12, makeup: 6.1, mix: 1.0, knee: 6 },
      imager: { enabled: true, bigness: 2, range: 5, stage: 5, harmonics: false, tubeHarmonics: 1, bass: true },
      limit: { enabled: true, drive: 0, ceiling: -0.3, release: 0.08, warmth: false },
      masterBypass: false,
      version: 3
    },
    'acoustic_clarity': {
      name: t('Acoustic Clarity'),
      eq: {
        enabled: true,
        preGain: -2,
        hp: 50,
        lowFreq: 110,
        lowGain: -1.0,
        midFreq: 4800,
        midGain: 1.0,
        highGain: 1.5,
        outLevel: -0.5,
        phase: false,
        mid1Freq: 4800, mid1Gain: 1.0, highFreq: 12000, airGain: 1.5
      },
      comp: { enabled: true, threshold: -20, ratio: 2, attack: 0.015, release: 0.30, makeup: 3.2, mix: 1.0, knee: 18 },
      imager: { enabled: true, bigness: 2, range: 4, stage: 6, harmonics: false, tubeHarmonics: 1, bass: false },
      limit: { enabled: true, drive: 0, ceiling: -0.3, release: 0.10, warmth: false },
      masterBypass: false,
      version: 3
    },
    /* Made by ear in the rack and kept as it was saved, not to the rules above (it replaced Boost, 2026-11-09): the
       mids and highs lifted, a slow gentle compressor, no limiter, and Space in, wide and high, with all of the
       ambience behind and a little room.  Space is for headphones and never in the take's own file; the rest is. */
    'surround': {
      name: t('Surround'),
      eq: {
        enabled: true,
        preGain: 3,
        hp: 20,
        lowFreq: 60,
        lowGain: 0,
        midFreq: 3200,
        midGain: 8,
        highGain: 5.5,
        outLevel: 1,
        phase: false,
        mid1Freq: 1600, mid1Gain: 0, highFreq: 12000, airGain: 0
      },
      comp: { enabled: true, threshold: -9, ratio: 2, attack: 0.015, release: 1.2, makeup: 2.5, mix: 1.0, knee: 10 },
      imager: { enabled: false, bigness: 1, range: 5, stage: 5, harmonics: false, tubeHarmonics: 1, bass: false },
      limit: { enabled: false, drive: 0, ceiling: -0.1, release: 0.08, warmth: false },
      space: { enabled: true, width: 90, surround: 1, height: 45, room: 0.1, output: 0 },
      masterBypass: false,
      version: 3
    },
    /* Made by ear in the rack and kept as it was saved (2026-11-23), like Surround: a little gain in, the highs lifted
       well up and a touch of presence, the parametric equaliser lifting the low mids around 1 kHz, the imager wide
       and deep with its bass, no compressor, and the limiter catching the peaks.  Space out. */
    'yeufonic': {
      name: t('Yeufonic'),
      eq: {
        enabled: true,
        preGain: 2,
        hp: 20,
        lowFreq: 60,
        lowGain: 0,
        midFreq: 3200,
        midGain: 1.5,
        highGain: 9.5,
        outLevel: 0,
        phase: false,
        mid1Freq: 1600, mid1Gain: 0, highFreq: 12000, airGain: 0
      },
      comp: { enabled: false, threshold: -10, ratio: 20, attack: 0.015, release: 0.25, makeup: 6, mix: 1.0, knee: 0 },
      imager: { enabled: true, bigness: 3, range: 9, stage: 9, harmonics: false, tubeHarmonics: 9, bass: true },
      limit: { enabled: true, drive: 1, ceiling: -0.1, release: 0.08, warmth: false },
      peq: {
        enabled: true,
        bands: [
          { on: true, type: 'bell', freq: 30, gain: 0, q: 0.3 },
          { on: true, type: 'lowshelf', freq: 90, gain: 0, q: 1 },
          { on: true, type: 'bell', freq: 250, gain: 0, q: 1 },
          { on: true, type: 'bell', freq: 963, gain: 4.6, q: 1 },
          { on: true, type: 'bell', freq: 4000, gain: 0, q: 1 },
          { on: true, type: 'highshelf', freq: 10000, gain: 0, q: 1 },
          { on: false, type: 'highcut', freq: 18000, gain: 0, q: 0.71 }
        ]
      },
      masterBypass: false,
      version: 3
    }
  };

  // ------------------------------------------------------------- DSP Helpers & Waveshapers
  /* A waveshaper cuts off flat whatever reaches it outside -1 to 1: its curve covers that span and no more.
     So the tube curve is drawn over four times the span, and the signal is brought to a quarter before the
     shaper and back after it (SHAPER_SPAN): a peak over full scale is then bent like the rest, and
     flattens towards the curve's limit instead of being sliced at it.  Inside full scale the curve is the
     one it always was.  A shaper that is to do nothing has no curve at all, which passes the signal as it
     is; the straight line it used to be given sliced at full scale too. */
  var SHAPER_SPAN = 4;

  function makeTubeCurve() {
    var n = 1024 * SHAPER_SPAN;
    var curve = new Float32Array(n + 1);
    for (var i = 0; i <= n; i++) {
      var x = ((i * 2) / n - 1) * SHAPER_SPAN;          // the signal's own value
      curve[i] = Math.tanh(x * 1.15) / 1.12 / SHAPER_SPAN;
    }
    return curve;
  }

  /* The straight line from -1 to 1, which a shaper holds anything beyond to: the guard after the limiter,
     so that nothing leaves it over full scale whatever the limiter let through. */
  function makeGuardCurve() {
    return new Float32Array([-1, 1]);
  }

  /* The gain a DynamicsCompressorNode adds by itself, in decibels.  The node raises everything it puts
     out by an amount it works out from its threshold, knee and ratio, which nothing can switch off, so a
     compressor set to add nothing still made the sound louder, by more the harder it was set.  This is
     the node's own sum (the Web Audio specification's, as browsers carry it): the curve it compresses by,
     taken at full scale, and six tenths of the way back up from there.  The rack takes the same amount
     off again after the node, so that its OUTPUT is the only gain the compressor adds. */
  function nodeMakeupDb(thresholdDb, kneeDb, ratio) {
    function bound(v, low, high, fallback) { var x = Number(v); return isNaN(x) ? fallback : Math.min(high, Math.max(low, x)); }
    var T = bound(thresholdDb, -100, 0, -24), K = bound(kneeDb, 0, 40, 30), R = bound(ratio, 1, 20, 12);
    function lin(db) { return Math.pow(10, db / 20); }
    function dB(x) { return 20 * Math.log10(x); }
    var linT = lin(T), slope = 1 / R;
    // through the knee the curve bends over from the threshold; past the knee it rises at the ratio
    function knee(x, k) { return x < linT ? x : linT + (1 - Math.exp(-k * (x - linT))) / k; }
    function slopeAt(x, k) {
      if (x < linT) { return 1; }
      var x2 = x * 1.001;
      return (dB(knee(x2, k)) - dB(knee(x, k))) / (dB(x2) - dB(x));
    }
    // the bend that reaches the ratio's slope where the knee ends, found as the node finds it
    var kneeEnd = lin(T + K), low = 0.1, high = 10000, k = 5;
    for (var i = 0; i < 15; i++) {
      if (slopeAt(kneeEnd, k) < slope) { high = k; } else { low = k; }
      k = Math.sqrt(low * high);
    }
    var fullScale = 1 < kneeEnd ? knee(1, k) : lin(dB(knee(kneeEnd, k)) + slope * (0 - (T + K)));
    return -0.6 * dB(fullScale);
  }

  // ------------------------------------------------------------- Parametric equaliser
  /* Seven bands, each a filter of the user's choosing: a low cut, a low shelf, a bell, a notch, a high
     shelf or a high cut, at a frequency, with a gain where the kind has one and a width (Q) where it
     has one.  It sits after the 1073 and before the compressor: with that equaliser it is all filters
     and gains, so the order of the two makes no difference to the sound, and what follows compresses
     the corrected signal.  A band that changes nothing, a band switched off and the whole unit
     switched out are all the same filter, a bell with no gain, which passes the signal as it is. */
  var PEQ_TYPES = ['lowcut', 'lowshelf', 'bell', 'notch', 'highshelf', 'highcut'];
  var PEQ_FREQ = [20, 20000], PEQ_GAIN = [-18, 18], PEQ_Q = [0.3, 12];
  var PEQ_BUTTERWORTH = 0.71;      // the width at which a cut has no bump at its corner

  function defaultPeq() {
    // a cut at each end, waiting switched off, with shelves and bells between them
    return { enabled: false, bands: [
      { on: false, type: 'lowcut', freq: 30, gain: 0, q: PEQ_BUTTERWORTH },
      { on: true, type: 'lowshelf', freq: 90, gain: 0, q: 1 },
      { on: true, type: 'bell', freq: 250, gain: 0, q: 1 },
      { on: true, type: 'bell', freq: 1000, gain: 0, q: 1 },
      { on: true, type: 'bell', freq: 4000, gain: 0, q: 1 },
      { on: true, type: 'highshelf', freq: 10000, gain: 0, q: 1 },
      { on: false, type: 'highcut', freq: 18000, gain: 0, q: PEQ_BUTTERWORTH }
    ] };
  }

  /* The equaliser as settings hold it, whole and within its ranges: settings kept before there was
     one have none, and it is then out. */
  function peqOf(settings) {
    var kept = settings && settings.peq && typeof settings.peq === 'object' ? settings.peq : null;
    var bands = kept && Array.isArray(kept.bands) ? kept.bands : [];
    function within(v, range, fallback) {
      var x = Number(v);
      return (v === undefined || v === null || isNaN(x)) ? fallback : Math.min(range[1], Math.max(range[0], x));
    }
    return {
      enabled: kept ? kept.enabled !== false : false,
      bands: defaultPeq().bands.map(function (start, i) {
        var b = bands[i] && typeof bands[i] === 'object' ? bands[i] : {};
        return {
          on: b.on === undefined ? start.on : b.on !== false,
          type: PEQ_TYPES.indexOf(b.type) >= 0 ? b.type : start.type,
          freq: within(b.freq, PEQ_FREQ, start.freq),
          gain: within(b.gain, PEQ_GAIN, start.gain),
          q: within(b.q, PEQ_Q, start.q)
        };
      })
    };
  }

  function peqHasGain(type) { return type === 'lowshelf' || type === 'bell' || type === 'highshelf'; }
  function peqHasWidth(type) { return type === 'bell' || type === 'notch' || type === 'lowcut' || type === 'highcut'; }

  /* Whether a band changes the sound: a shelf or a bell with no gain does not. */
  function peqBandActive(band) {
    return band.on !== false && (!peqHasGain(band.type) || Number(band.gain) !== 0);
  }

  function peqActive(peq) {
    return Boolean(peq && peq.enabled !== false && peq.bands.some(peqBandActive));
  }

  /* What a band's biquad is given.  A Web Audio low-pass or high-pass takes its Q in decibels, the
     others as a plain figure, and a shelf takes none. */
  function peqBandShape(band, unitIn) {
    if (!unitIn || !peqBandActive(band)) { return { type: 'peaking', frequency: band.freq, Q: 1, gain: 0 }; }
    var cutQ = Math.round(2000 * Math.log10(band.q)) / 100;
    switch (band.type) {
      case 'lowcut': return { type: 'highpass', frequency: band.freq, Q: cutQ, gain: 0 };
      case 'highcut': return { type: 'lowpass', frequency: band.freq, Q: cutQ, gain: 0 };
      case 'lowshelf': return { type: 'lowshelf', frequency: band.freq, Q: 1, gain: band.gain };
      case 'highshelf': return { type: 'highshelf', frequency: band.freq, Q: 1, gain: band.gain };
      case 'notch': return { type: 'notch', frequency: band.freq, Q: band.q, gain: 0 };
      default: return { type: 'peaking', frequency: band.freq, Q: band.q, gain: band.gain };
    }
  }

  /* How much a biquad of this shape raises or lowers a frequency, in decibels: the Web Audio
     specification's own coefficients, so the curve drawn is the filter heard. */
  function biquadDb(shape, hz, rate) {
    var w0 = 2 * Math.PI * Math.min(shape.frequency, rate / 2) / rate, cos = Math.cos(w0), sin = Math.sin(w0);
    var A = Math.pow(10, shape.gain / 40), root = Math.sqrt(A);
    var aQ = sin / (2 * Math.max(shape.Q, 1e-4)), aQdb = sin / (2 * Math.pow(10, shape.Q / 20)), aS = sin / 2 * Math.SQRT2;
    var b0, b1, b2, a0, a1, a2;
    switch (shape.type) {
      case 'lowpass':
        b0 = (1 - cos) / 2; b1 = 1 - cos; b2 = b0; a0 = 1 + aQdb; a1 = -2 * cos; a2 = 1 - aQdb; break;
      case 'highpass':
        b0 = (1 + cos) / 2; b1 = -(1 + cos); b2 = b0; a0 = 1 + aQdb; a1 = -2 * cos; a2 = 1 - aQdb; break;
      case 'notch':
        b0 = 1; b1 = -2 * cos; b2 = 1; a0 = 1 + aQ; a1 = -2 * cos; a2 = 1 - aQ; break;
      case 'lowshelf':
        b0 = A * ((A + 1) - (A - 1) * cos + 2 * aS * root); b1 = 2 * A * ((A - 1) - (A + 1) * cos);
        b2 = A * ((A + 1) - (A - 1) * cos - 2 * aS * root);
        a0 = (A + 1) + (A - 1) * cos + 2 * aS * root; a1 = -2 * ((A - 1) + (A + 1) * cos);
        a2 = (A + 1) + (A - 1) * cos - 2 * aS * root; break;
      case 'highshelf':
        b0 = A * ((A + 1) + (A - 1) * cos + 2 * aS * root); b1 = -2 * A * ((A - 1) + (A + 1) * cos);
        b2 = A * ((A + 1) + (A - 1) * cos - 2 * aS * root);
        a0 = (A + 1) - (A - 1) * cos + 2 * aS * root; a1 = 2 * ((A - 1) - (A + 1) * cos);
        a2 = (A + 1) - (A - 1) * cos - 2 * aS * root; break;
      default:      // peaking
        b0 = 1 + aQ * A; b1 = -2 * cos; b2 = 1 - aQ * A; a0 = 1 + aQ / A; a1 = -2 * cos; a2 = 1 - aQ / A;
    }
    var w = 2 * Math.PI * hz / rate, c1 = Math.cos(w), s1 = Math.sin(w), c2 = Math.cos(2 * w), s2 = Math.sin(2 * w);
    var top = Math.pow(b0 + b1 * c1 + b2 * c2, 2) + Math.pow(b1 * s1 + b2 * s2, 2);
    var bottom = Math.pow(a0 + a1 * c1 + a2 * c2, 2) + Math.pow(a1 * s1 + a2 * s2, 2);
    return 10 * Math.log10(Math.max(top / bottom, 1e-12));
  }

  /* The whole equaliser's curve at a frequency, or one band's. */
  function peqDb(peq, hz, rate, only) {
    var total = 0;
    peq.bands.forEach(function (band, i) {
      if (only === undefined || only === i) { total += biquadDb(peqBandShape(band, peq.enabled !== false), hz, rate || 48000); }
    });
    return total;
  }

  // A preset is the whole rack: each one has the parametric equaliser flat and out.  (Here, and not
  // beside the presets, because the equaliser's own figures above have to exist first.)
  // a preset that sets the equaliser keeps its bands; the rest start from the default layout
  Object.keys(PRESETS).forEach(function (key) { PRESETS[key].peq = PRESETS[key].peq || defaultPeq(); });

  /* Space: the mix around the listener's head, for headphones (issue #65).  The left and right channels play from two
     virtual speakers in front, WIDTH degrees either side; what differs between them (the side signal, where a mix
     keeps its ambience) plays from two more behind, as much as SURROUND; HEIGHT lifts them all; ROOM lays a short
     diffuse room over it.  Each speaker is a Web Audio panner with the browser's own HRTF set, so what is heard is what
     a render writes.  It is for headphones only, so it is never part of the take's own file: Apply and the normal
     downloads leave it out, and it has a download of its own. */
  /* With stems (SOURCE: STEMS) each stem of the take is placed on its own: its left and right channels as a pair of
     speakers SPREAD degrees apart, centred at AZ (0 in front, positive to the right, 180 behind). */
  /* The scenes for stems, as a band would stand.  FRONT: a stage in front of you, the singer in the middle, the drums
     behind them and a little wide, the bass just right of centre, the rest (other, guitar, piano) spread left and
     right.  WIDE: the same stage, wider.  AROUND: you in the band, the drums behind you, the rest round your sides. */
  var SPACE_STEMS = {
    vocals: { az: 0, spread: 10 }, drums: { az: 0, spread: 50 }, bass: { az: 15, spread: 10 }, other: { az: -20, spread: 70 },
    guitar: { az: -35, spread: 20 }, piano: { az: 35, spread: 20 }, instruments: { az: 0, spread: 80 },
  };
  var SPACE_STEM_SCENES = {
    front: SPACE_STEMS,
    wide: { vocals: { az: 0, spread: 10 }, drums: { az: 0, spread: 100 }, bass: { az: 25, spread: 20 }, other: { az: -35, spread: 110 },
            guitar: { az: -65, spread: 30 }, piano: { az: 65, spread: 30 }, instruments: { az: 0, spread: 150 } },
    around: { vocals: { az: 0, spread: 10 }, drums: { az: 180, spread: 80 }, bass: { az: 0, spread: 20 }, other: { az: -90, spread: 120 },
              guitar: { az: -110, spread: 30 }, piano: { az: 110, spread: 30 }, instruments: { az: 0, spread: 240 } },
  };
  function defaultSpace() {
    return { enabled: false, width: 30, surround: 0, height: 0, room: 0, output: 0, source: 'mix', rear: 110,
             stems: JSON.parse(JSON.stringify(SPACE_STEMS)) };
  }
  function stemPlace(space, name) {
    var kept = (space && space.stems && space.stems[name]) || SPACE_STEMS[name] || { az: 0, spread: 30 };
    return { az: Number(kept.az) || 0, spread: Math.max(0, Math.min(300, Number(kept.spread) || 0)) };
  }
  /* What a pair of speakers sharing most of what they play adds at the ears (see the front pair, below), taken off. */
  function pairTrimDb(spread) { return -6.5 + (Math.min(90, Math.max(5, spread)) - 30) * 0.02; }

  /* The browser's HRTF set colours what passes through it: measured on a finished take's kind of sound (most of it
     shared by both speakers), the low end comes out a few dB up and the presence and air 8 to 15 dB down, whatever
     the settings; the take sounds dull.  So the panners are measured (an impulse through the same speakers, both ears
     averaged, octave by octave) and an equaliser of octave bands after them puts the octaves back where they were.
     Only the broad colour is undone: the narrow notches inside an octave, which tell the ear height and front from
     back, are left as they are.  Measured once for each speaker layout, offline, in a few milliseconds. */
  var TONE_BANDS = [63, 125, 250, 500, 1000, 2000, 4000, 8000, 16000];
  var TONE_Q = 1.41;
  var TONE_MOST_DB = 15;
  var toneMeasured = {};
  var hrtfLoaded = {};
  var toneQueue = Promise.resolve();

  /* Chromium loads its HRTF impulse database asynchronously on a background thread the first time an HRTF panner is
     created for a sample rate.  If toneMeasure runs before that finishes (or two measurements start in parallel),
     a panner can output silence or an instant equalpower fallback on sample 0, poisoning toneMeasured[key] for the
     session.  Wait once per sample rate until an impulse shows HRTF convolution latency, and serialise measurements
     so two OfflineAudioContexts never race on the loader. */
  function waitForHrtf(rate) {
    if (hrtfLoaded[rate]) { return hrtfLoaded[rate]; }
    var Ctx = window.OfflineAudioContext || window.webkitOfflineAudioContext;
    var probe = function (left) {
      var length = 8192, ctx = new Ctx(2, length, rate);
      var impulse = ctx.createBuffer(1, length, rate);
      impulse.getChannelData(0)[0] = 1;
      var src = ctx.createBufferSource();
      src.buffer = impulse;
      var p = ctx.createPanner();
      p.panningModel = 'HRTF'; p.distanceModel = 'inverse'; p.refDistance = 1; p.rolloffFactor = 0;
      p.channelCount = 1; p.channelCountMode = 'explicit';
      var at = spacePosition(0, 0);
      if (p.positionX) { p.positionX.value = at.x; p.positionY.value = at.y; p.positionZ.value = at.z; } else { p.setPosition(at.x, at.y, at.z); }
      src.connect(p);
      p.connect(ctx.destination);
      src.start(0);
      return ctx.startRendering().then(function (out) {
        var ch = out.getChannelData(0), first = -1;
        for (var i = 0; i < ch.length; i++) {
          if (Math.abs(ch[i]) > 1e-9) { first = i; break; }
        }
        if (ch.length < 1024 || first > 0 || left <= 0) { return; }
        return new Promise(function (resolve) { setTimeout(resolve, 20); }).then(function () { return probe(left - 1); });
      });
    };
    hrtfLoaded[rate] = probe(25).catch(function () { /* fall through so measurement still attempts */ });
    return hrtfLoaded[rate];
  }

  function toneMeasure(rate, speakers, trimDb) {
    var key = rate + '|' + speakers.map(function (sp) { return sp.join(','); }).join(';') + '|' + trimDb.toFixed(2);
    if (toneMeasured[key]) { return toneMeasured[key]; }
    var Ctx = window.OfflineAudioContext || window.webkitOfflineAudioContext;
    var run = function () {
      return waitForHrtf(rate).then(function () {
        var length = 8192, ctx = new Ctx(2, length, rate);
        var impulse = ctx.createBuffer(1, length, rate);
        impulse.getChannelData(0)[0] = 1;
        var src = ctx.createBufferSource();
        src.buffer = impulse;
        var trim = ctx.createGain();
        trim.gain.value = Math.pow(10, trimDb / 20);
        trim.connect(ctx.destination);
        speakers.forEach(function (sp) {
          var p = ctx.createPanner();
          p.panningModel = 'HRTF'; p.distanceModel = 'inverse'; p.refDistance = 1; p.rolloffFactor = 0;
          p.channelCount = 1; p.channelCountMode = 'explicit';
          var at = spacePosition(sp[0], sp[1]);
          if (p.positionX) { p.positionX.value = at.x; p.positionY.value = at.y; p.positionZ.value = at.z; } else { p.setPosition(at.x, at.y, at.z); }
          src.connect(p);
          p.connect(trim);
        });
        src.start(0);
        return ctx.startRendering().then(function (out) {
          var ears = [out.getChannelData(0), out.getChannelData(1)];
          var response = TONE_BANDS.map(function (fc) {
            var power = 0, n = 0;
            for (var k = 0; k < 8; k++) {
              var hz = fc * Math.pow(2, (k - 3.5) / 8);
              if (hz >= rate / 2) { continue; }
              ears.forEach(function (ear) {
                var re = 0, im = 0, w = 2 * Math.PI * hz / rate;
                for (var i = 0; i < Math.min(2048, ear.length); i++) { re += ear[i] * Math.cos(w * i); im -= ear[i] * Math.sin(w * i); }
                power += re * re + im * im; n++;
              });
            }
            return 10 * Math.log10(Math.max(power / Math.max(n, 1), 1e-12));
          });
          // the bands' gains: the opposite of what was measured, made good where neighbouring bands overlap
          var want = response.map(function (db) { return isFinite(db) ? Math.max(-TONE_MOST_DB, Math.min(TONE_MOST_DB, -db)) : 0; });
          var gains = want.slice();
          for (var round = 0; round < 4; round++) {
            var got = TONE_BANDS.map(function (hz) {
              return gains.reduce(function (sum, g, b) { return sum + biquadDb({ type: 'peaking', frequency: TONE_BANDS[b], Q: TONE_Q, gain: g }, hz, rate); }, 0);
            });
            gains = gains.map(function (g, b) { return Math.max(-TONE_MOST_DB, Math.min(TONE_MOST_DB, g + 0.8 * (want[b] - got[b]))); });
          }
          return gains;
        });
      });
    };
    var job = toneQueue.then(run, run);
    toneQueue = job.then(function () {}, function () {});
    toneMeasured[key] = job;
    return job;
  }

  /* What plays from behind: the side signal (L - R, where a mix keeps its width and ambience), above the bass and a
     little late, opposite in the two rear speakers; and, because many takes are close to mono and have little side
     signal, the shared part too, made diffuse: each rear speaker gets it through a different chain of all-pass
     filters and a different short delay, softened above 7 kHz, so it reads as the room behind rather than a second
     band.  Returns the two rear feeds and the gains SURROUND sets. */
  function makeRearFeeds(ctx, split) {
    function gain(v) { var g = ctx.createGain(); g.gain.value = v; return g; }
    function filter(type, hz, q) { var f = ctx.createBiquadFilter(); f.type = type; f.frequency.value = hz; if (q) { f.Q.value = q; } return f; }
    var feeds = [gain(1), gain(1)];
    var side = gain(1), sideL = gain(0.5), sideR = gain(-0.5);
    split.connect(sideL, 0); split.connect(sideR, 1); sideL.connect(side); sideR.connect(side);
    var sideHP = filter('highpass', 150), sideDelay = ctx.createDelay(0.1), sideGain = gain(0), invert = gain(-1);
    sideDelay.delayTime.value = SPACE_REAR_DELAY;
    side.connect(sideHP); sideHP.connect(sideDelay); sideDelay.connect(sideGain);
    sideGain.connect(feeds[0]); sideGain.connect(invert); invert.connect(feeds[1]);
    var mid = gain(1), midL = gain(0.5), midR = gain(0.5);
    split.connect(midL, 0); split.connect(midR, 1); midL.connect(mid); midR.connect(mid);
    var midHP = filter('highpass', 200), ambGain = gain(0);
    mid.connect(midHP); midHP.connect(ambGain);
    [[[300, 1100, 4300], 0.023], [[470, 1700, 6100], 0.031]].forEach(function (chain, n) {
      var node = ambGain;
      chain[0].forEach(function (hz) { var a = filter('allpass', hz, 0.7); node.connect(a); node = a; });
      var d = ctx.createDelay(0.1); d.delayTime.value = chain[1];
      var soft = filter('lowpass', 7000, 0.7);
      node.connect(d); d.connect(soft); soft.connect(feeds[n]);
    });
    return { feeds: feeds, side: sideGain, ambience: ambGain };
  }
  function setRearFeeds(rear, surround, set) {
    var amount = Math.max(0, Math.min(1, Number(surround) || 0));
    set(rear.side.gain, amount * 1.4);
    set(rear.ambience.gain, amount * 1.1);
  }

  function makeToneBands(ctx) {
    var bands = TONE_BANDS.map(function (hz) {
      var f = ctx.createBiquadFilter();
      f.type = 'peaking'; f.frequency.value = hz; f.Q.value = TONE_Q; f.gain.value = 0;
      return f;
    });
    for (var i = 1; i < bands.length; i++) { bands[i - 1].connect(bands[i]); }
    return bands;
  }

  /* 5.1: the speakers' angles, in WAV channel order (front left, front right, centre, LFE, back left, back right), and a
     direction's share of each by constant-power panning between the two speakers either side of it. */
  var SURROUND_SPEAKERS = [{ ch: 0, az: -30 }, { ch: 1, az: 30 }, { ch: 2, az: 0 }, { ch: 4, az: -110 }, { ch: 5, az: 110 }];
  function surroundGains(az) {
    var a = ((az % 360) + 540) % 360 - 180;                  // -180 .. 180
    var ring = SURROUND_SPEAKERS.slice().sort(function (x, y) { return x.az - y.az; });
    var gains = [0, 0, 0, 0, 0, 0];
    for (var i = 0; i < ring.length; i++) {
      var from = ring[i], to = ring[(i + 1) % ring.length];
      var start = from.az, end = to.az <= from.az ? to.az + 360 : to.az, at = a < start ? a + 360 : a;
      if (at >= start && at <= end) {
        var f = (at - start) / (end - start);
        gains[from.ch] += Math.cos(f * Math.PI / 2);
        gains[to.ch] += Math.sin(f * Math.PI / 2);
        return gains;
      }
    }
    gains[2] = 1;
    return gains;
  }
  Object.keys(PRESETS).forEach(function (key) { PRESETS[key].space = Object.assign(defaultSpace(), PRESETS[key].space || {}); });
  var SPACE_SCENES = {
    front:  { width: 30, surround: 0,    height: 0,  room: 0.15 },   // a pair of speakers in front of you
    wide:   { width: 60, surround: 0.25, height: 5,  room: 0.2 },    // a wider stage, a little around you
    around: { width: 45, surround: 0.6,  height: 10, room: 0.3 },    // inside the band
  };
  var SPACE_REAR = 110;            // the rear speakers' angle either side, as a 5.1 layout puts its surrounds
  var SPACE_REAR_DELAY = 0.018;    // and their sound a little later, so it reads as room rather than a second source
  // The rear pair can be moved on the stage, from beside the ears to nearly behind; the 5.1 file keeps its speakers
  // where a 5.1 room has them.
  function spaceRearAngle(sp) { return Math.max(90, Math.min(170, Number(sp && sp.rear) || SPACE_REAR)); }

  /* A stem's name as the page shows it. */
  function stemLabel(name) {
    var names = { vocals: t('Vocals'), drums: t('Drums'), bass: t('Bass'), other: t('Other'), guitar: t('Guitar'),
                  piano: t('Piano'), instruments: t('Instruments') };
    return names[name] || name;
  }

  function escHtml(v) {
    return String(v).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
  }

  function spaceOn(s) { return Boolean(s && !s.masterBypass && s.space && s.space.enabled); }

  /* Settings as the take's own file has them: Space out, and key-listen monitors off. */
  function withoutSpace(s) {
    var copy = JSON.parse(JSON.stringify(s || {}));
    if (copy.space) { copy.space.enabled = false; }
    if (copy.gate) { copy.gate.scListen = false; }
    if (copy.vocal && copy.vocal.gate) { copy.vocal.gate.scListen = false; }
    return copy;
  }

  /* Where a virtual speaker sits: azimuth (degrees, right of centre is positive) and elevation, a metre away; the
     listener faces -z. */
  function spacePosition(azimuthDeg, elevationDeg) {
    var az = azimuthDeg * Math.PI / 180, el = elevationDeg * Math.PI / 180;
    return { x: Math.sin(az) * Math.cos(el), y: Math.sin(el), z: -Math.cos(az) * Math.cos(el) };
  }

  /* A short diffuse room: decaying noise, different in each ear, after a few milliseconds' gap, scaled to carry as
     much energy as it is given (so ROOM's level is the room's level against the music). */
  function makeRoomImpulse(ctx) {
    var seconds = 1.4, gap = Math.floor(0.008 * ctx.sampleRate);
    var length = Math.floor(seconds * ctx.sampleRate);
    var impulse = ctx.createBuffer(2, length, ctx.sampleRate);
    var seed = 7;
    function random() { seed = (seed * 16807) % 2147483647; return seed / 2147483647 * 2 - 1; }
    for (var ch = 0; ch < 2; ch++) {
      var data = impulse.getChannelData(ch), energy = 0, i;
      for (i = gap; i < length; i++) { data[i] = random() * Math.exp(-(i - gap) / (ctx.sampleRate * seconds / 6)); energy += data[i] * data[i]; }
      var scale = 1 / Math.sqrt(energy || 1);
      for (i = gap; i < length; i++) { data[i] *= scale; }
    }
    return impulse;
  }

  // ------------------------------------------------------------- 480L Mastering Reverb
  /* Vintage 1986 figure-8 modulated all-pass tank reverb with mastering console utilities in the wet path:
     12/24 dB/oct Pre-EQ (HPF & LPF), Input & Output Mid/Side matrix, dry-sidechained Dynamic Wet Ducker,
     wet-signal Stereo Width (0-150%) & 24 dB/oct Mono-Maker, Output Trim, and sample-aligned Dry/Wet mix
     with Mastering Scale (0-10% fine throw) and Delta (Solo Wet) audition. */
  var REVERB_PROGRAMS = {
    large_hall:  { label: 'P1: LARGE HALL',  short: 'HALL',      rtMid: 2.4,  preDelay: 28, size: 42, hfCut: 6500,  shape: 55, bassMult: 1.20, crossover: 650, diffusion: 78, spin: 35, wander: 40, erGain: 0.28, seed: 101, scale: 1.00 },
    random_hall: { label: 'P2: RANDOM HALL', short: 'RND HALL',  rtMid: 2.8,  preDelay: 34, size: 48, hfCut: 5800,  shape: 65, bassMult: 1.15, crossover: 550, diffusion: 85, spin: 55, wander: 65, erGain: 0.24, seed: 211, scale: 1.08 },
    rich_plate:  { label: 'P3: RICH PLATE',  short: 'PLATE',     rtMid: 1.8,  preDelay: 16, size: 28, hfCut: 9500,  shape: 20, bassMult: 0.85, crossover: 500, diffusion: 92, spin: 40, wander: 35, erGain: 0.16, seed: 307, scale: 0.78 },
    ambience:    { label: 'P4: AMBIENCE',    short: 'AMBIENCE',  rtMid: 0.65, preDelay: 12, size: 22, hfCut: 10500, shape: 15, bassMult: 0.80, crossover: 700, diffusion: 90, spin: 25, wander: 25, erGain: 0.42, seed: 409, scale: 0.62 },
    small_stage: { label: 'P5: SMALL STAGE', short: 'STAGE',     rtMid: 1.15, preDelay: 18, size: 24, hfCut: 7500,  shape: 30, bassMult: 1.00, crossover: 600, diffusion: 70, spin: 30, wander: 30, erGain: 0.38, seed: 503, scale: 0.72 },
    cathedral:   { label: 'P6: CATHEDRAL',   short: 'CATHEDRAL', rtMid: 5.2,  preDelay: 48, size: 64, hfCut: 4800,  shape: 80, bassMult: 1.35, crossover: 480, diffusion: 88, spin: 50, wander: 60, erGain: 0.20, seed: 617, scale: 1.28 }
  };
  var REVERB_PROGRAM_ORDER = ['large_hall', 'random_hall', 'rich_plate', 'ambience', 'small_stage', 'cathedral'];
  var REVERB_BUTTERWORTH_QDB = -3.01;  // 20 * log10(1/sqrt(2)): exact Butterworth 12 dB/oct per biquad stage

  /* Classic Lexicon 480L v3.0 factory preset banks (Halls, Rooms, Plates, Random Hall, Ambience, Rich Plate)
     plus dedicated Mastering presets — each pre-voiced with full mastering-tuned defaults (Mastering Scale mix,
     12/24 dB/oct Pre-EQ, M/S routing, Ducker, Stereo Width, and Mono-Maker). */
  var REVERB_PRESET_BANKS = [
    { bank: 'Bank 1 — Halls', presets: [
      { id: '1_1_large_hall',       code: '1.1',  name: 'Large Hall',          program: 'large_hall',  rtMid: 2.60, preDelay: 32, size: 46, hfCut: 6200,  shape: 58, mix: 0.035, bassMult: 1.20, crossover: 620, diffusion: 80, spin: 38, wander: 42, hpf: 130, lpf: 11000, eqSlope: 24, inMS: 0,   outMS: 15, duckThresh: -24, duckAmount: 15, width: 110, monoBelow: 130 },
      { id: '1_2_large_hall_stage', code: '1.2',  name: 'Large Hall + Stage',  program: 'large_hall',  rtMid: 2.80, preDelay: 42, size: 50, hfCut: 6600,  shape: 40, mix: 0.035, bassMult: 1.15, crossover: 600, diffusion: 76, spin: 35, wander: 38, hpf: 120, lpf: 12000, eqSlope: 24, inMS: 0,   outMS: 10, duckThresh: -22, duckAmount: 20, width: 115, monoBelow: 130 },
      { id: '1_3_medium_hall',      code: '1.3',  name: 'Medium Hall',         program: 'large_hall',  rtMid: 1.85, preDelay: 24, size: 36, hfCut: 7000,  shape: 48, mix: 0.030, bassMult: 1.10, crossover: 650, diffusion: 82, spin: 34, wander: 36, hpf: 140, lpf: 11500, eqSlope: 24, inMS: 0,   outMS: 15, duckThresh: -24, duckAmount: 10, width: 108, monoBelow: 125 },
      { id: '1_5_small_hall',       code: '1.5',  name: 'Small Hall',          program: 'large_hall',  rtMid: 1.35, preDelay: 18, size: 28, hfCut: 7600,  shape: 36, mix: 0.030, bassMult: 1.00, crossover: 680, diffusion: 78, spin: 30, wander: 30, hpf: 150, lpf: 12500, eqSlope: 24, inMS: 0,   outMS: 10, duckThresh: -26, duckAmount: 10, width: 105, monoBelow: 120 },
      { id: '1_7_large_church',     code: '1.7',  name: 'Large Church',        program: 'cathedral',   rtMid: 4.40, preDelay: 46, size: 60, hfCut: 4800,  shape: 75, mix: 0.030, bassMult: 1.35, crossover: 500, diffusion: 86, spin: 42, wander: 48, hpf: 160, lpf: 8500,  eqSlope: 24, inMS: 20,  outMS: 25, duckThresh: -22, duckAmount: 30, width: 118, monoBelow: 150 },
      { id: '1_9_jazz_hall',        code: '1.9',  name: 'Jazz Hall',           program: 'large_hall',  rtMid: 1.65, preDelay: 22, size: 34, hfCut: 5600,  shape: 42, mix: 0.035, bassMult: 1.15, crossover: 580, diffusion: 74, spin: 28, wander: 32, hpf: 110, lpf: 9500,  eqSlope: 12, inMS: 0,   outMS: 0,  duckThresh: -26, duckAmount: 0,  width: 105, monoBelow: 110 }
    ] },
    { bank: 'Bank 2 — Rooms', presets: [
      { id: '2_1_music_club',       code: '2.1',  name: 'Music Club',          program: 'small_stage', rtMid: 0.95, preDelay: 14, size: 22, hfCut: 7200,  shape: 24, mix: 0.030, bassMult: 0.95, crossover: 600, diffusion: 72, spin: 26, wander: 24, hpf: 140, lpf: 11000, eqSlope: 24, inMS: 0,   outMS: 10, duckThresh: -24, duckAmount: 10, width: 105, monoBelow: 120 },
      { id: '2_2_large_room',       code: '2.2',  name: 'Large Room',          program: 'small_stage', rtMid: 1.25, preDelay: 18, size: 28, hfCut: 7800,  shape: 28, mix: 0.030, bassMult: 1.00, crossover: 620, diffusion: 76, spin: 30, wander: 28, hpf: 130, lpf: 12000, eqSlope: 24, inMS: 0,   outMS: 10, duckThresh: -24, duckAmount: 10, width: 110, monoBelow: 120 },
      { id: '2_7_small_wood_room',  code: '2.7',  name: 'Small Wood Room',     program: 'small_stage', rtMid: 0.65, preDelay: 10, size: 16, hfCut: 6200,  shape: 18, mix: 0.035, bassMult: 0.90, crossover: 520, diffusion: 68, spin: 22, wander: 20, hpf: 150, lpf: 9500,  eqSlope: 12, inMS: 0,   outMS: 0,  duckThresh: -26, duckAmount: 0,  width: 100, monoBelow: 120 },
      { id: '2_8_large_chamber',    code: '2.8',  name: 'Large Chamber',       program: 'small_stage', rtMid: 2.10, preDelay: 22, size: 36, hfCut: 6800,  shape: 38, mix: 0.030, bassMult: 1.10, crossover: 580, diffusion: 88, spin: 34, wander: 35, hpf: 140, lpf: 10500, eqSlope: 24, inMS: 10,  outMS: 15, duckThresh: -24, duckAmount: 15, width: 112, monoBelow: 130 },
      { id: '2_9_small_chamber',    code: '2.9',  name: 'Small Chamber',       program: 'small_stage', rtMid: 1.10, preDelay: 14, size: 22, hfCut: 7800,  shape: 22, mix: 0.030, bassMult: 0.95, crossover: 620, diffusion: 86, spin: 30, wander: 28, hpf: 160, lpf: 11500, eqSlope: 24, inMS: 0,   outMS: 10, duckThresh: -24, duckAmount: 10, width: 108, monoBelow: 125 }
    ] },
    { bank: 'Bank 4 — Plates', presets: [
      { id: '4_1_plate_a',          code: '4.1',  name: 'Plate A',             program: 'rich_plate',  rtMid: 1.80, preDelay: 18, size: 28, hfCut: 9500,  shape: 18, mix: 0.030, bassMult: 0.85, crossover: 500, diffusion: 92, spin: 40, wander: 35, hpf: 180, lpf: 12500, eqSlope: 24, inMS: 0,   outMS: 15, duckThresh: -24, duckAmount: 15, width: 110, monoBelow: 150 },
      { id: '4_2_snare_plate',      code: '4.2',  name: 'Snare Plate',         program: 'rich_plate',  rtMid: 1.45, preDelay: 12, size: 24, hfCut: 11500, shape: 10, mix: 0.025, bassMult: 0.70, crossover: 480, diffusion: 95, spin: 36, wander: 30, hpf: 220, lpf: 14000, eqSlope: 24, inMS: 0,   outMS: 20, duckThresh: -20, duckAmount: 20, width: 115, monoBelow: 180 },
      { id: '4_4_thin_plate',       code: '4.4',  name: 'Thin Plate',          program: 'rich_plate',  rtMid: 1.60, preDelay: 16, size: 24, hfCut: 12500, shape: 14, mix: 0.025, bassMult: 0.55, crossover: 650, diffusion: 90, spin: 42, wander: 32, hpf: 260, lpf: 15000, eqSlope: 24, inMS: 15,  outMS: 25, duckThresh: -24, duckAmount: 15, width: 115, monoBelow: 200 },
      { id: '4_5_fat_plate',        code: '4.5',  name: 'Fat Plate',           program: 'rich_plate',  rtMid: 2.30, preDelay: 24, size: 34, hfCut: 8200,  shape: 26, mix: 0.035, bassMult: 1.15, crossover: 520, diffusion: 94, spin: 46, wander: 44, hpf: 150, lpf: 11000, eqSlope: 24, inMS: 0,   outMS: 15, duckThresh: -22, duckAmount: 20, width: 112, monoBelow: 140 }
    ] },
    { bank: 'Bank 11 — Random Hall', presets: [
      { id: '11_1_large_rhall',       code: '11.1', name: 'Large Random Hall',   program: 'random_hall', rtMid: 2.90, preDelay: 34, size: 48, hfCut: 5800,  shape: 64, mix: 0.035, bassMult: 1.15, crossover: 550, diffusion: 86, spin: 56, wander: 68, hpf: 130, lpf: 10500, eqSlope: 24, inMS: 0,   outMS: 20, duckThresh: -22, duckAmount: 20, width: 116, monoBelow: 140 },
      { id: '11_2_large_rhall_stage', code: '11.2', name: 'Large RHall + Stage', program: 'random_hall', rtMid: 3.10, preDelay: 44, size: 52, hfCut: 6200,  shape: 48, mix: 0.035, bassMult: 1.15, crossover: 540, diffusion: 82, spin: 52, wander: 62, hpf: 130, lpf: 11000, eqSlope: 24, inMS: 0,   outMS: 15, duckThresh: -22, duckAmount: 25, width: 118, monoBelow: 140 },
      { id: '11_7_large_rchurch',     code: '11.7', name: 'Large R Church',      program: 'cathedral',   rtMid: 5.00, preDelay: 50, size: 64, hfCut: 4600,  shape: 78, mix: 0.030, bassMult: 1.35, crossover: 480, diffusion: 88, spin: 54, wander: 66, hpf: 160, lpf: 8500,  eqSlope: 24, inMS: 25,  outMS: 30, duckThresh: -20, duckAmount: 35, width: 122, monoBelow: 160 },
      { id: '11_9_jazz_rhall',        code: '11.9', name: 'Jazz R Hall',         program: 'random_hall', rtMid: 1.80, preDelay: 24, size: 36, hfCut: 5400,  shape: 46, mix: 0.035, bassMult: 1.15, crossover: 580, diffusion: 80, spin: 48, wander: 55, hpf: 120, lpf: 9500,  eqSlope: 12, inMS: 0,   outMS: 10, duckThresh: -26, duckAmount: 10, width: 110, monoBelow: 120 }
    ] },
    { bank: 'Bank 13 — Ambience', presets: [
      { id: '13_2_large_ambience',  code: '13.2', name: 'Large Ambience',      program: 'ambience',    rtMid: 0.95, preDelay: 16, size: 32, hfCut: 10000, shape: 20, mix: 0.035, bassMult: 0.85, crossover: 680, diffusion: 90, spin: 30, wander: 30, hpf: 140, lpf: 13500, eqSlope: 24, inMS: 0,   outMS: 20, duckThresh: -26, duckAmount: 0,  width: 115, monoBelow: 130 },
      { id: '13_3_medium_ambience', code: '13.3', name: 'Medium Ambience',     program: 'ambience',    rtMid: 0.65, preDelay: 12, size: 22, hfCut: 10500, shape: 15, mix: 0.035, bassMult: 0.80, crossover: 700, diffusion: 90, spin: 25, wander: 25, hpf: 140, lpf: 14000, eqSlope: 24, inMS: 0,   outMS: 15, duckThresh: -26, duckAmount: 0,  width: 112, monoBelow: 120 },
      { id: '13_4_small_ambience',  code: '13.4', name: 'Small Ambience',      program: 'ambience',    rtMid: 0.42, preDelay: 8,  size: 15, hfCut: 11500, shape: 10, mix: 0.040, bassMult: 0.75, crossover: 750, diffusion: 86, spin: 20, wander: 18, hpf: 160, lpf: 14500, eqSlope: 24, inMS: 0,   outMS: 10, duckThresh: -26, duckAmount: 0,  width: 108, monoBelow: 120 },
      { id: '13_7_ambient_hall',    code: '13.7', name: 'Ambient Hall',        program: 'ambience',    rtMid: 1.40, preDelay: 20, size: 36, hfCut: 8800,  shape: 34, mix: 0.030, bassMult: 0.90, crossover: 650, diffusion: 92, spin: 36, wander: 38, hpf: 140, lpf: 12500, eqSlope: 24, inMS: 10,  outMS: 20, duckThresh: -24, duckAmount: 10, width: 116, monoBelow: 130 }
    ] },
    { bank: 'Bank 19 — Rich Plate', presets: [
      { id: '19_1_rich_plate',      code: '19.1', name: 'Rich Plate',          program: 'rich_plate',  rtMid: 2.00, preDelay: 20, size: 30, hfCut: 9200,  shape: 22, mix: 0.030, bassMult: 0.90, crossover: 520, diffusion: 94, spin: 44, wander: 38, hpf: 170, lpf: 12000, eqSlope: 24, inMS: 0,   outMS: 15, duckThresh: -24, duckAmount: 15, width: 112, monoBelow: 145 },
      { id: '19_3_vocal_plate',     code: '19.3', name: 'Vocal Plate',         program: 'rich_plate',  rtMid: 2.10, preDelay: 38, size: 32, hfCut: 8600,  shape: 28, mix: 0.030, bassMult: 0.85, crossover: 560, diffusion: 92, spin: 42, wander: 40, hpf: 200, lpf: 10500, eqSlope: 24, inMS: 0,   outMS: 20, duckThresh: -22, duckAmount: 30, width: 115, monoBelow: 160 },
      { id: '19_4_vox_plate',       code: '19.4', name: 'Vox Plate',           program: 'rich_plate',  rtMid: 1.55, preDelay: 28, size: 26, hfCut: 9400,  shape: 18, mix: 0.025, bassMult: 0.80, crossover: 600, diffusion: 90, spin: 38, wander: 34, hpf: 220, lpf: 11500, eqSlope: 24, inMS: 0,   outMS: 15, duckThresh: -22, duckAmount: 25, width: 110, monoBelow: 160 },
      { id: '19_7_short_plate',     code: '19.7', name: 'Short Plate',         program: 'rich_plate',  rtMid: 0.95, preDelay: 14, size: 20, hfCut: 10200, shape: 12, mix: 0.025, bassMult: 0.75, crossover: 580, diffusion: 92, spin: 32, wander: 26, hpf: 200, lpf: 13000, eqSlope: 24, inMS: 0,   outMS: 15, duckThresh: -24, duckAmount: 10, width: 108, monoBelow: 150 },
      { id: '19_0_silver_plate',    code: '19.0', name: 'Silver Plate',        program: 'rich_plate',  rtMid: 2.40, preDelay: 26, size: 34, hfCut: 13000, shape: 24, mix: 0.025, bassMult: 0.75, crossover: 620, diffusion: 96, spin: 48, wander: 44, hpf: 220, lpf: 16000, eqSlope: 24, inMS: 10,  outMS: 25, duckThresh: -22, duckAmount: 20, width: 118, monoBelow: 180 }
    ] },
    { bank: 'Mastering', presets: [
      { id: 'm_sides_glue',         code: 'M.1',  name: 'Master Glue (Sides)', program: 'ambience',    rtMid: 0.85, preDelay: 16, size: 26, hfCut: 9500,  shape: 22, mix: 0.030, bassMult: 0.75, crossover: 650, diffusion: 92, spin: 32, wander: 34, hpf: 180, lpf: 11000, eqSlope: 24, inMS: 100, outMS: 60, duckThresh: -22, duckAmount: 20, width: 120, monoBelow: 180 },
      { id: 'm_subtle_air',         code: 'M.2',  name: 'Subtle Mastering Air',program: 'random_hall', rtMid: 1.45, preDelay: 22, size: 34, hfCut: 10500, shape: 36, mix: 0.018, bassMult: 0.80, crossover: 680, diffusion: 90, spin: 42, wander: 46, hpf: 200, lpf: 13500, eqSlope: 24, inMS: 35,  outMS: 40, duckThresh: -24, duckAmount: 15, width: 122, monoBelow: 180 },
      { id: 'm_ducked_sheen',       code: 'M.3',  name: 'Ducked Vocal Sheen',  program: 'rich_plate',  rtMid: 2.30, preDelay: 42, size: 34, hfCut: 8800,  shape: 30, mix: 0.035, bassMult: 0.85, crossover: 560, diffusion: 94, spin: 46, wander: 45, hpf: 220, lpf: 10000, eqSlope: 24, inMS: 0,   outMS: 30, duckThresh: -24, duckAmount: 65, width: 118, monoBelow: 180 },
      { id: 'm_wide_halo',          code: 'M.4',  name: 'Wide Master Halo',    program: 'random_hall', rtMid: 2.60, preDelay: 36, size: 48, hfCut: 7400,  shape: 54, mix: 0.025, bassMult: 0.90, crossover: 580, diffusion: 88, spin: 55, wander: 65, hpf: 190, lpf: 10500, eqSlope: 24, inMS: 60,  outMS: 75, duckThresh: -22, duckAmount: 35, width: 140, monoBelow: 200 }
    ] }
  ];
  var REVERB_PRESET_LIST = [];
  var REVERB_PRESETS_BY_ID = {};
  REVERB_PRESET_BANKS.forEach(function (group) {
    group.presets.forEach(function (p) {
      REVERB_PRESET_LIST.push(p);
      REVERB_PRESETS_BY_ID[p.id] = p;
    });
  });
  var REVERB_PRESET_KEYS = ['program', 'rtMid', 'preDelay', 'size', 'hfCut', 'shape', 'mix', 'bassMult', 'crossover',
                            'diffusion', 'spin', 'wander', 'hpf', 'lpf', 'eqSlope', 'inMS', 'outMS', 'duckThresh',
                            'duckAmount', 'width', 'monoBelow'];

  function reverbPresetOf(rv) {
    if (!rv) { return null; }
    for (var i = 0; i < REVERB_PRESET_LIST.length; i++) {
      var p = REVERB_PRESET_LIST[i], same = true;
      for (var k = 0; k < REVERB_PRESET_KEYS.length; k++) {
        var key = REVERB_PRESET_KEYS[k];
        if (key === 'program') {
          if (rv.program !== p.program) { same = false; break; }
        } else if (Math.abs(Number(rv[key]) - Number(p[key])) > 1e-4) {
          same = false; break;
        }
      }
      if (same && Math.abs(Number(rv.output || 0)) < 1e-4) { return p; }
    }
    return null;
  }

  function reverbPresetOptionsHtml() {
    var html = '<option value="custom">' + escHtml(t('Custom')) + '</option>';
    REVERB_PRESET_BANKS.forEach(function (group) {
      html += '<optgroup label="' + escHtml(group.bank) + '">';
      group.presets.forEach(function (p) {
        html += '<option value="' + escHtml(p.id) + '">' + escHtml(p.code + ' ' + p.name) + '</option>';
      });
      html += '</optgroup>';
    });
    return html;
  }

  function defaultReverb() {
    return {
      enabled: false,
      program: 'large_hall',
      rtMid: 2.4,
      preDelay: 28,
      size: 42,
      hfCut: 6500,
      shape: 55,
      mix: 0.04,
      bassMult: 1.2,
      crossover: 650,
      diffusion: 78,
      spin: 35,
      wander: 40,
      hpf: 120,
      lpf: 12000,
      eqSlope: 24,
      inMS: 0,
      outMS: 0,
      duckThresh: -24,
      duckAmount: 0,
      width: 100,
      monoBelow: 120,
      output: 0,
      delta: false,
      masteringScale: true,
      view: 'mastering'
    };
  }

  function reverbOf(settings) {
    var def = defaultReverb();
    var kept = settings && settings.reverb && typeof settings.reverb === 'object' ? settings.reverb : null;
    if (!kept) { return def; }
    function clamp(v, lo, hi, fb) {
      var x = Number(v);
      return (v === undefined || v === null || isNaN(x)) ? fb : Math.min(hi, Math.max(lo, x));
    }
    var out = {
      enabled: Boolean(kept.enabled),
      program: REVERB_PROGRAMS[kept.program] ? kept.program : def.program,
      rtMid: clamp(kept.rtMid, 0.2, 12.0, def.rtMid),
      preDelay: clamp(kept.preDelay, 0, 250, def.preDelay),
      size: clamp(kept.size, 10, 70, def.size),
      hfCut: clamp(kept.hfCut, 1000, 20000, def.hfCut),
      shape: clamp(kept.shape, 0, 100, def.shape),
      mix: clamp(kept.mix, 0, 1, def.mix),
      bassMult: clamp(kept.bassMult, 0.2, 2.5, def.bassMult),
      crossover: clamp(kept.crossover, 100, 2000, def.crossover),
      diffusion: clamp(kept.diffusion, 0, 100, def.diffusion),
      spin: clamp(kept.spin, 0, 100, def.spin),
      wander: clamp(kept.wander, 0, 100, def.wander),
      hpf: clamp(kept.hpf, 20, 500, def.hpf),
      lpf: clamp(kept.lpf, 1000, 20000, def.lpf),
      eqSlope: Number(kept.eqSlope) === 12 ? 12 : 24,
      inMS: clamp(kept.inMS, -100, 100, def.inMS),
      outMS: clamp(kept.outMS, -100, 100, def.outMS),
      duckThresh: clamp(kept.duckThresh, -48, 0, def.duckThresh),
      duckAmount: clamp(kept.duckAmount, 0, 100, def.duckAmount),
      width: clamp(kept.width, 0, 150, def.width),
      monoBelow: clamp(kept.monoBelow, 20, 500, def.monoBelow),
      output: clamp(kept.output, -12, 12, def.output),
      delta: Boolean(kept.delta),
      masteringScale: kept.masteringScale === undefined ? def.masteringScale : Boolean(kept.masteringScale),
      view: kept.view === 'larc' ? 'larc' : 'mastering'
    };
    if (kept.engine === 'webaudio' || kept.engine === 'wasm') {
      out.engine = kept.engine;
    }
    return out;
  }

  function reverbActive(rev) {
    return Boolean(rev && rev.enabled && (Number(rev.mix) > 0 || rev.delta));
  }

  // ------------------------------------------------------------- 501 Chorus Echo (Tape Delay, BBD Chorus & Spring Tank)
  var ECHO_SYNC_DIVS = [
    { id: '1/16', label: '1/16', beats: 0.25 },
    { id: '1/8t', label: '1/8T', beats: 1 / 3 },
    { id: '1/8',  label: '1/8',  beats: 0.5 },
    { id: '1/8d', label: '1/8D', beats: 0.75 },
    { id: '1/4',  label: '1/4',  beats: 1.0 },
    { id: '1/4d', label: '1/4D', beats: 1.5 },
    { id: '1/2',  label: '1/2',  beats: 2.0 }
  ];
  var ECHO_SYNC_MAP = {};
  ECHO_SYNC_DIVS.forEach(function (d) { ECHO_SYNC_MAP[d.id] = d; });

  var ECHO_MODE_LABELS = {
    1: '1: PB1',
    2: '2: PB2',
    3: '3: PB3',
    4: '4: 1+3',
    5: '5: 2+3',
    6: '6: 1+2+3'
  };

  function defaultEcho() {
    return {
      enabled: false,
      directSig: true,
      chorusOn: false,
      chorusIntensity: 0.45,
      echoOn: true,
      sosOn: false,
      mode: 1,
      repeatMode: 'repeat',
      repeatRate: 0.45,
      sync: false,
      syncDiv: '1/8d',
      bpm: 120,
      intensity: 0.40,
      echoVolume: 0.35,
      reverbVolume: 0.0,
      bass: 0,
      treble: 0
    };
  }

  function echoOf(settings) {
    var def = defaultEcho();
    var kept = settings && settings.echo && typeof settings.echo === 'object' ? settings.echo : {};
    function clamp(v, lo, hi, fb) {
      var n = Number(v);
      return (v === undefined || v === null || isNaN(n)) ? fb : Math.min(hi, Math.max(lo, n));
    }
    var mode = Math.round(clamp(kept.mode, 1, 6, def.mode));
    var syncDiv = kept.syncDiv && ECHO_SYNC_MAP[kept.syncDiv] ? kept.syncDiv : def.syncDiv;
    var out = {
      enabled: Boolean(kept.enabled),
      directSig: kept.directSig === undefined ? def.directSig : Boolean(kept.directSig),
      chorusOn: kept.chorusOn === undefined ? def.chorusOn : Boolean(kept.chorusOn),
      chorusIntensity: clamp(kept.chorusIntensity, 0, 1, def.chorusIntensity),
      echoOn: kept.echoOn === undefined ? def.echoOn : Boolean(kept.echoOn),
      sosOn: kept.sosOn === undefined ? def.sosOn : Boolean(kept.sosOn),
      mode: mode,
      repeatMode: kept.repeatMode === 'single' ? 'single' : 'repeat',
      repeatRate: clamp(kept.repeatRate, 0, 1, def.repeatRate),
      sync: Boolean(kept.sync),
      syncDiv: syncDiv,
      bpm: Math.round(clamp(kept.bpm, 40, 240, def.bpm)),
      intensity: clamp(kept.intensity, 0, 1, def.intensity),
      echoVolume: clamp(kept.echoVolume, 0, 1, def.echoVolume),
      reverbVolume: clamp(kept.reverbVolume, 0, 1, def.reverbVolume),
      bass: Math.round(clamp(kept.bass, -10, 10, def.bass) * 2) / 2,
      treble: Math.round(clamp(kept.treble, -10, 10, def.treble) * 2) / 2
    };
    if (kept.engine === 'webaudio' || kept.engine === 'wasm') {
      out.engine = kept.engine;
    }
    return out;
  }

  function echoActive(ec) {
    if (!ec || !ec.enabled) { return false; }
    return Boolean(
      ec.directSig === false ||
      (ec.chorusOn && Number(ec.chorusIntensity) > 0) ||
      ((ec.echoOn || ec.sosOn) && Number(ec.echoVolume) > 0) ||
      Number(ec.reverbVolume) > 0
    );
  }

  /* How much of what the heads play goes back onto the tape.  Every head adds to it (less than its whole level: they are
     seldom in step), so it is shared between those in use, and the drive of the tape is counted, so the repeats die away
     until the last third of the Intensity dial, where they come to go on by themselves as the real one's do. */
  var TAPE_DRIVE = 1.15 * 1.45 / Math.tanh(1.45);      // what the record drive and makeTapeCurve add to a quiet sound
  function echoFeedback(ec, heads) {
    if (ec.repeatMode === 'single') { return 0; }
    var round = Math.pow(ec.intensity, 1.15) * 0.88 * TAPE_DRIVE;      // once round the tape: from 1 up it never dies away
    if (round > 0.85) { round = 0.85 + (round - 0.85) * 0.3; }
    return round / TAPE_DRIVE / Math.pow(Math.max(1, heads), 0.7);
  }

  function echoDelayTimes(ec) {
    var cfg = echoOf({ echo: ec });
    function clampT(sec) { return Math.min(1.85, Math.max(0.025, sec)); }
    if (!cfg.sync) {
      // Tape capstan speed: higher repeatRate = faster tape = shorter delay
      // PB1: 60..200 ms, PB2: 120..400 ms, PB3: 180..600 ms, S on S (PB4): 550..1800 ms (per RE-501 manual)
      var h1 = 0.200 * Math.pow(0.060 / 0.200, cfg.repeatRate);
      var h4 = 1.800 * Math.pow(0.550 / 1.800, cfg.repeatRate);
      var primary = (cfg.sosOn && !cfg.echoOn)
        ? h4
        : (cfg.mode === 1 ? h1 : (cfg.mode === 2 ? h1 * 2.0 : h1 * 3.0));
      return {
        h1: clampT(h1),
        h2: clampT(h1 * 2.0),
        h3: clampT(h1 * 3.0),
        h4: clampT(h4),
        primaryMs: Math.round(clampT(primary) * 1000)
      };
    }
    var div = ECHO_SYNC_MAP[cfg.syncDiv] || ECHO_SYNC_MAP['1/8d'];
    var synced = clampT((60 / cfg.bpm) * div.beats);
    var t1 = synced, t2 = synced, t3 = synced;
    if (cfg.mode === 4) {
      // RE-501 Mode 4: PB1 + PB3
      t1 = clampT(synced * (1 / 3));
      t3 = synced;
    } else if (cfg.mode === 5) {
      // RE-501 Mode 5: PB2 + PB3
      t2 = clampT(synced * (2 / 3));
      t3 = synced;
    } else if (cfg.mode === 6) {
      // RE-501 Mode 6: PB1 + PB2 + PB3
      t1 = clampT(synced * (1 / 3));
      t2 = clampT(synced * (2 / 3));
      t3 = synced;
    }
    return {
      h1: t1,
      h2: t2,
      h3: t3,
      h4: clampT(synced * 2.0),
      primaryMs: Math.round(synced * 1000)
    };
  }

  function takeBpmOf(take) {
    if (!take || typeof take !== 'object') { return null; }
    var tb = Number(take.target_bpm);
    if (tb >= 40 && tb <= 240) { return Math.round(tb); }
    if (typeof take.abc === 'string' && take.abc) {
      var m = /^Q:(?:\d+\/\d+=)?(\d+(?:\.\d+)?)/m.exec(take.abc);
      if (m) {
        var qb = Number(m[1]);
        if (qb >= 40 && qb <= 240) { return Math.round(qb); }
      }
    }
    var beats = take.beats;
    if (typeof beats === 'string' && beats) {
      try { beats = JSON.parse(beats); } catch (e) { beats = null; }
    }
    if (Array.isArray(beats) && beats.length >= 4) {
      var diffs = [];
      for (var i = 1; i < beats.length; i++) {
        var d = Number(beats[i]) - Number(beats[i - 1]);
        if (d > 0.22 && d < 1.6) { diffs.push(d); }
      }
      if (diffs.length >= 3) {
        diffs.sort(function (a, b) { return a - b; });
        var med = diffs[Math.floor(diffs.length / 2)];
        var est = Math.round(60 / med);
        if (est >= 40 && est <= 240) { return est; }
      }
    }
    return null;
  }

  var ECHO_PRESETS = [
    { id: 'vocal_slap', name: t('Vocal Slapback'),
      directSig: true, chorusOn: false, chorusIntensity: 0.45, echoOn: true, sosOn: false,
      mode: 1, repeatMode: 'single', repeatRate: 0.52, sync: false, syncDiv: '1/8',
      intensity: 0.20, echoVolume: 0.34, reverbVolume: 0.0, bass: -2, treble: -1 },
    { id: 'warm_tape', name: t('Warm Tape Echo'),
      directSig: true, chorusOn: false, chorusIntensity: 0.45, echoOn: true, sosOn: false,
      mode: 2, repeatMode: 'repeat', repeatRate: 0.38, sync: false, syncDiv: '1/8d',
      intensity: 0.42, echoVolume: 0.36, reverbVolume: 0.0, bass: -1, treble: -2.5 },
    { id: 'classic_chorus', name: t('Classic 501 Chorus'),
      directSig: true, chorusOn: true, chorusIntensity: 0.55, echoOn: false, sosOn: false,
      mode: 1, repeatMode: 'repeat', repeatRate: 0.45, sync: false, syncDiv: '1/8d',
      intensity: 0.35, echoVolume: 0.30, reverbVolume: 0.0, bass: 0, treble: 0 },
    { id: 'chorus_slap', name: t('Chorus & Slapback'),
      directSig: true, chorusOn: true, chorusIntensity: 0.42, echoOn: true, sosOn: false,
      mode: 1, repeatMode: 'single', repeatRate: 0.50, sync: false, syncDiv: '1/8',
      intensity: 0.22, echoVolume: 0.30, reverbVolume: 0.0, bass: -1.5, treble: 0 },
    { id: 'spring_slap', name: t('Spring & Slap'),
      directSig: true, chorusOn: false, chorusIntensity: 0.40, echoOn: true, sosOn: false,
      mode: 1, repeatMode: 'single', repeatRate: 0.48, sync: false, syncDiv: '1/8',
      intensity: 0.25, echoVolume: 0.30, reverbVolume: 0.34, bass: -2, treble: 1 },
    { id: 'multi_head', name: t('Multi-Head Cascade'),
      directSig: true, chorusOn: false, chorusIntensity: 0.40, echoOn: true, sosOn: false,
      mode: 6, repeatMode: 'repeat', repeatRate: 0.32, sync: false, syncDiv: '1/8d',
      intensity: 0.48, echoVolume: 0.38, reverbVolume: 0.22, bass: -2, treble: -2 },
    { id: 'dub_space', name: t('Dub Space Echo'),
      directSig: true, chorusOn: false, chorusIntensity: 0.35, echoOn: true, sosOn: false,
      mode: 5, repeatMode: 'repeat', repeatRate: 0.22, sync: false, syncDiv: '1/8d',
      intensity: 0.68, echoVolume: 0.48, reverbVolume: 0.38, bass: 1, treble: -3 },
    { id: 'sos_ambient', name: t('Sound-on-Sound Pad'),
      directSig: true, chorusOn: true, chorusIntensity: 0.48, echoOn: false, sosOn: true,
      mode: 3, repeatMode: 'repeat', repeatRate: 0.15, sync: false, syncDiv: '1/4d',
      intensity: 0.62, echoVolume: 0.44, reverbVolume: 0.35, bass: -1, treble: -3 }
  ];
  var ECHO_PRESETS_BY_ID = {};
  ECHO_PRESETS.forEach(function (p) { ECHO_PRESETS_BY_ID[p.id] = p; });

  function echoPresetOf(ec) {
    var cur = echoOf({ echo: ec });
    function eqN(a, b) { return Math.abs(Number(a) - Number(b)) < 1e-4; }
    for (var i = 0; i < ECHO_PRESETS.length; i++) {
      var p = ECHO_PRESETS[i];
      if (cur.directSig === p.directSig && cur.chorusOn === p.chorusOn && eqN(cur.chorusIntensity, p.chorusIntensity) &&
          cur.echoOn === p.echoOn && cur.sosOn === p.sosOn && cur.mode === p.mode &&
          cur.repeatMode === p.repeatMode && cur.sync === p.sync &&
          (cur.sync ? cur.syncDiv === p.syncDiv : eqN(cur.repeatRate, p.repeatRate)) &&
          eqN(cur.intensity, p.intensity) && eqN(cur.echoVolume, p.echoVolume) &&
          eqN(cur.reverbVolume, p.reverbVolume) &&
          eqN(cur.bass, p.bass) && eqN(cur.treble, p.treble)) {
        return p;
      }
    }
    return null;
  }

  function echoPresetOptionsHtml() {
    var html = ['<option value="custom">' + t('Custom') + '</option>'];
    ECHO_PRESETS.forEach(function (p) {
      html.push('<option value="' + p.id + '">' + p.name + '</option>');
    });
    return html.join('');
  }

  // ------------------------------------------------------------- DS-201 Noise Suppressor & Gate / Expander
  var GATE_FOCUSES = ['hiss', 'broad', 'hum_hiss'];
  var GATE_MODES = ['expander', 'gate'];

  function defaultGate() {
    return {
      enabled: false,
      denoiseOn: true,
      denoiseAmount: 0.40,
      denoiseFloor: -48,
      denoiseFocus: 'broad',
      gateOn: true,
      mode: 'expander',
      threshold: -42,
      range: -24,
      ratio: 3,
      hysteresis: 4,
      attack: 0.002,
      hold: 0.045,
      release: 0.180,
      scHpf: 80,
      scLpf: 12000,
      scListen: false
    };
  }

  function gateOf(settings) {
    var def = defaultGate();
    var kept = settings && settings.gate && typeof settings.gate === 'object' ? settings.gate : null;
    if (!kept) { return def; }
    function clamp(v, lo, hi, fb) {
      var x = Number(v);
      return (v === undefined || v === null || isNaN(x)) ? fb : Math.min(hi, Math.max(lo, x));
    }
    return {
      enabled: Boolean(kept.enabled),
      denoiseOn: kept.denoiseOn === undefined ? def.denoiseOn : Boolean(kept.denoiseOn),
      denoiseAmount: clamp(kept.denoiseAmount, 0, 1, def.denoiseAmount),
      denoiseFloor: clamp(kept.denoiseFloor, -75, -20, def.denoiseFloor),
      denoiseFocus: GATE_FOCUSES.indexOf(kept.denoiseFocus) >= 0 ? kept.denoiseFocus : def.denoiseFocus,
      gateOn: kept.gateOn === undefined ? def.gateOn : Boolean(kept.gateOn),
      mode: GATE_MODES.indexOf(kept.mode) >= 0 ? kept.mode : def.mode,
      threshold: clamp(kept.threshold, -75, -5, def.threshold),
      range: clamp(kept.range, -80, 0, def.range),
      ratio: clamp(kept.ratio, 1.5, 20, def.ratio),
      hysteresis: clamp(kept.hysteresis, 0, 12, def.hysteresis),
      attack: clamp(kept.attack, 0.0002, 0.050, def.attack),
      hold: clamp(kept.hold, 0, 0.500, def.hold),
      release: clamp(kept.release, 0.010, 1.500, def.release),
      scHpf: clamp(kept.scHpf, 20, 2000, def.scHpf),
      scLpf: clamp(kept.scLpf, 500, 20000, def.scLpf),
      scListen: Boolean(kept.scListen)
    };
  }

  function gateActive(gt) {
    if (!gt || !gt.enabled) { return false; }
    var dn = Boolean(gt.denoiseOn && Number(gt.denoiseAmount) > 0.001);
    var ga = Boolean(gt.gateOn && Number(gt.range) < -0.05);
    return Boolean(dn || ga || gt.scListen);
  }

  var GATE_PRESETS = [
    { id: 'vocal_cleanup', name: t('Vocal Hiss & Bleed'),
      denoiseOn: true, denoiseAmount: 0.42, denoiseFloor: -48, denoiseFocus: 'broad',
      gateOn: true, mode: 'expander', threshold: -40, range: -22, ratio: 3, hysteresis: 4,
      attack: 0.002, hold: 0.060, release: 0.220, scHpf: 130, scLpf: 8500 },
    { id: 'vocal_gate', name: t('Tight Vocal Gate'),
      denoiseOn: true, denoiseAmount: 0.30, denoiseFloor: -50, denoiseFocus: 'hiss',
      gateOn: true, mode: 'gate', threshold: -36, range: -42, ratio: 6, hysteresis: 5,
      attack: 0.0015, hold: 0.080, release: 0.200, scHpf: 160, scLpf: 7500 },
    { id: 'tape_hiss', name: t('Tape & Air Hiss Only'),
      denoiseOn: true, denoiseAmount: 0.55, denoiseFloor: -46, denoiseFocus: 'hiss',
      gateOn: false, mode: 'expander', threshold: -45, range: -20, ratio: 2.5, hysteresis: 4,
      attack: 0.002, hold: 0.045, release: 0.180, scHpf: 80, scLpf: 12000 },
    { id: 'hum_rumble', name: t('Mains Hum & Room Cleanup'),
      denoiseOn: true, denoiseAmount: 0.60, denoiseFloor: -45, denoiseFocus: 'hum_hiss',
      gateOn: true, mode: 'expander', threshold: -46, range: -18, ratio: 2.5, hysteresis: 3,
      attack: 0.003, hold: 0.050, release: 0.260, scHpf: 90, scLpf: 12000 },
    { id: 'gentle_master', name: t('Transparent Master Cleanup'),
      denoiseOn: true, denoiseAmount: 0.32, denoiseFloor: -54, denoiseFocus: 'hiss',
      gateOn: true, mode: 'expander', threshold: -52, range: -16, ratio: 2, hysteresis: 3,
      attack: 0.002, hold: 0.080, release: 0.320, scHpf: 60, scLpf: 14000 },
    { id: 'tight_mix_gate', name: t('Punchy Silence Gate'),
      denoiseOn: false, denoiseAmount: 0.35, denoiseFloor: -50, denoiseFocus: 'broad',
      gateOn: true, mode: 'gate', threshold: -38, range: -65, ratio: 10, hysteresis: 4,
      attack: 0.0008, hold: 0.040, release: 0.120, scHpf: 80, scLpf: 14000 }
  ];
  var GATE_PRESETS_BY_ID = {};
  GATE_PRESETS.forEach(function (p) { GATE_PRESETS_BY_ID[p.id] = p; });

  function gatePresetOf(gt) {
    var cur = gateOf({ gate: gt });
    function eqN(a, b) { return Math.abs(Number(a) - Number(b)) < 1e-4; }
    for (var i = 0; i < GATE_PRESETS.length; i++) {
      var p = GATE_PRESETS[i];
      if (cur.denoiseOn === p.denoiseOn && eqN(cur.denoiseAmount, p.denoiseAmount) &&
          eqN(cur.denoiseFloor, p.denoiseFloor) && cur.denoiseFocus === p.denoiseFocus &&
          cur.gateOn === p.gateOn && cur.mode === p.mode &&
          eqN(cur.threshold, p.threshold) && eqN(cur.range, p.range) &&
          (cur.mode === 'gate' ? eqN(cur.hysteresis, p.hysteresis) : eqN(cur.ratio, p.ratio)) &&
          eqN(cur.attack, p.attack) && eqN(cur.hold, p.hold) && eqN(cur.release, p.release) &&
          eqN(cur.scHpf, p.scHpf) && eqN(cur.scLpf, p.scLpf)) {
        return p;
      }
    }
    return null;
  }

  function gatePresetOptionsHtml() {
    var html = ['<option value="custom">' + escHtml(t('Custom')) + '</option>'];
    GATE_PRESETS.forEach(function (p) {
      html.push('<option value="' + escHtml(p.id) + '">' + escHtml(p.name) + '</option>');
    });
    return html.join('');
  }

  /* Sidechain Gate/Expander WaveShaper curve for Web Audio fallback:
     maps rectified + smoothed envelope in [0, 1] to VCA gain delta in [-1, 0] (added to base gain 1.0). */
  function makeGateCurve(mode, threshDb, rangeDb, ratio, hystDb) {
    var n = 2048, curve = new Float32Array(n + 1);
    var maxAttDb = Math.max(0, Math.min(80, -Number(rangeDb || 0)));
    var effThDb = Number(threshDb) - (mode === 'gate' ? Number(hystDb || 0) * 0.5 : Number(hystDb || 0) * 0.25);
    var slope = Math.max(0.5, Number(ratio || 3) - 1.0);
    for (var i = 0; i <= n; i++) {
      var env = Math.max(0, (i * 2) / n - 1);
      if (maxAttDb <= 0.01) {
        curve[i] = 0;
      } else if (env <= 1e-5) {
        curve[i] = Math.pow(10, -maxAttDb / 20) - 1.0;
      } else {
        var envDb = 20 * Math.log10(env) + 3.0;
        if (envDb >= effThDb) {
          curve[i] = 0;
        } else {
          var under = effThDb - envDb;
          var attDb;
          if (mode === 'gate') {
            attDb = Math.min(maxAttDb, under * 10.0);
          } else {
            var effUnder = under < 4.0 ? (under * under) / 8.0 : (under - 2.0);
            attDb = Math.min(maxAttDb, effUnder * slope);
          }
          curve[i] = Math.pow(10, -attDb / 20) - 1.0;
        }
      }
    }
    return curve;
  }

  /* Dynamic De-Noiser high-shelf lift curve for Web Audio fallback:
     lifts high-shelf cut (at -maxCutDb) back up to 0 dB whenever HF signal exceeds floorDb. */
  function makeDenoiseLiftCurve(floorDb, maxCutDb) {
    var n = 2048, curve = new Float32Array(n + 1);
    var cut = Math.max(0, Number(maxCutDb || 0));
    var fDb = Number(floorDb || -48);
    for (var i = 0; i <= n; i++) {
      var env = Math.max(0, (i * 2) / n - 1);
      if (cut <= 0.01 || env <= 1e-6) {
        curve[i] = 0;
      } else {
        var envDb = 20 * Math.log10(env) + 4.5;
        if (envDb <= fDb) {
          curve[i] = 0;
        } else {
          var over = Math.min(1.0, (envDb - fDb) / 14.0);
          curve[i] = cut * (over * (2.0 - over));
        }
      }
    }
    return curve;
  }

  /* Warm asymmetric magnetic-tape saturation curve for the 501 record head & feedback loop. */
  var _tapeCurve = null;
  function makeTapeCurve() {
    if (_tapeCurve) { return _tapeCurve; }
    var n = 2048, curve = new Float32Array(n + 1);
    for (var i = 0; i <= n; i++) {
      var x = (i * 2) / n - 1;
      // Gentle even-harmonic asymmetry + soft tanh ceiling so high feedback saturates musically
      var shaped = Math.tanh((x + 0.045 * x * x) * 1.45) / Math.tanh(1.45);
      curve[i] = Math.max(-1, Math.min(1, shaped));
    }
    _tapeCurve = curve;
    return curve;
  }

  /* Deterministic 3-spring tank impulse response (short/medium coiled steel springs with dispersive chirp,
     band-limited metallic resonance ~190 Hz to 4.2 kHz, and ~2.1 s stereo decay). Cached by sample rate. */
  var _springIrData = {};
  function makeSpringImpulse(ctx) {
    var sr = Math.round(ctx.sampleRate || 48000);
    var cached = _springIrData[sr];
    if (!cached) {
      var length = Math.max(256, Math.floor(2.1 * sr));
      var gap = Math.floor(0.008 * sr);
      var outL = new Float32Array(length);
      var outR = new Float32Array(length);

      // 3 mismatched spring loops with dispersive allpass chains for authentic spring chirp/boing
      var springMs = [29.3, 37.1, 46.7];
      var springs = springMs.map(function (ms, idx) {
        var len = Math.max(32, Math.floor((ms / 1000) * sr));
        var apLens = [1.13 + idx * 0.21, 1.67 + idx * 0.19, 2.29 + idx * 0.17, 2.83 + idx * 0.23].map(function (a) {
          return Math.max(8, Math.floor((a / 1000) * sr));
        });
        return {
          buf: new Float32Array(len), idx: 0, len: len,
          fb: 0.78 - idx * 0.025,
          lp: 0, hp: 0, hpPrev: 0,
          aps: apLens.map(function (al) { return { buf: new Float32Array(al), idx: 0, len: al }; })
        };
      });

      var lpAlpha = 1 - Math.exp(-2 * Math.PI * 3800 / sr);
      var hpAlpha = Math.exp(-2 * Math.PI * 210 / sr);
      var seed = 50131;
      function rnd() { seed = (seed * 1664525 + 1013904223) >>> 0; return (seed / 4294967296) * 2 - 1; }
      var fadeStart = Math.floor(length * 0.85), fadeLen = Math.max(1, length - fadeStart);
      var energy = 0;

      for (var n = 0; n < length; n++) {
        // Short splash excitation burst (6 ms)
        var exc = n < Math.floor(0.006 * sr) ? rnd() * Math.exp(-n / (0.0018 * sr)) : 0;
        var s0 = 0, s1 = 0, s2 = 0;
        for (var k = 0; k < 3; k++) {
          var sp = springs[k];
          var delayed = sp.buf[sp.idx];
          // Band-limit inside the coiled steel spring
          sp.lp += lpAlpha * (delayed - sp.lp);
          var hpOut = hpAlpha * (sp.hp + sp.lp - sp.hpPrev);
          sp.hpPrev = sp.lp;
          sp.hp = hpOut;
          // 4 cascaded short allpass stages create frequency-dependent spring chirp dispersion
          var x = hpOut;
          for (var a = 0; a < sp.aps.length; a++) {
            var ap = sp.aps[a];
            var apD = ap.buf[ap.idx];
            var apIn = x - 0.62 * apD;
            ap.buf[ap.idx] = apIn;
            if (++ap.idx >= ap.len) { ap.idx = 0; }
            x = apD + 0.62 * apIn;
          }
          sp.buf[sp.idx] = exc * (k === 1 ? -0.9 : 1.0) + x * sp.fb;
          if (++sp.idx >= sp.len) { sp.idx = 0; }
          if (k === 0) { s0 = x; } else if (k === 1) { s1 = x; } else { s2 = x; }
        }
        if (n < gap) { continue; }
        var env = n > fadeStart ? (length - n) / fadeLen : 1.0;
        var lVal = (s0 * 0.62 + s1 * 0.45 - s2 * 0.38) * env;
        var rVal = (s2 * 0.62 - s1 * 0.45 + s0 * 0.38) * env;
        outL[n] = lVal;
        outR[n] = rVal;
        energy += lVal * lVal + rVal * rVal;
      }
      var scale = 0.65 / Math.sqrt(Math.max(energy * 0.5, 1e-9));
      for (var p = gap; p < length; p++) {
        outL[p] *= scale;
        outR[p] *= scale;
      }
      cached = { length: length, left: outL, right: outR };
      _springIrData[sr] = cached;
    }
    var buf = ctx.createBuffer(2, cached.length, sr);
    buf.getChannelData(0).set(cached.left);
    buf.getChannelData(1).set(cached.right);
    return buf;
  }

  function cloneVal(v) { return JSON.parse(JSON.stringify(v)); }

  function defaultVocal() {
    var base = PRESETS['default'];
    return {
      bypass: false,
      levelDb: 0,
      backingDb: 0,
      gate: defaultGate(),
      eq: cloneVal(base.eq),
      peq: defaultPeq(),
      comp: cloneVal(base.comp),
      echo: defaultEcho(),
      reverb: Object.assign(defaultReverb(), { masteringScale: false }),
      limit: cloneVal(base.limit),
      version: 3
    };
  }

  function makeVocalPreset(name, overrides) {
    var out = defaultVocal();
    out.name = name;
    if (!overrides) { return out; }
    if (overrides.levelDb !== undefined) { out.levelDb = overrides.levelDb; }
    if (overrides.backingDb !== undefined) { out.backingDb = overrides.backingDb; }
    if (overrides.gate) {
      var gateBase = overrides.gate.preset && GATE_PRESETS_BY_ID[overrides.gate.preset]
        ? GATE_PRESETS_BY_ID[overrides.gate.preset]
        : {};
      out.gate = gateOf({ gate: Object.assign(defaultGate(), gateBase, overrides.gate) });
    }
    if (overrides.eq) { Object.assign(out.eq, overrides.eq); }
    if (overrides.comp) { Object.assign(out.comp, overrides.comp); }
    if (overrides.limit) { Object.assign(out.limit, overrides.limit); }
    if (overrides.peq) {
      out.peq = defaultPeq();
      if (overrides.peq.enabled !== undefined) { out.peq.enabled = overrides.peq.enabled; }
      if (Array.isArray(overrides.peq.bands)) {
        overrides.peq.bands.forEach(function (b, idx) {
          if (out.peq.bands[idx] && b) { Object.assign(out.peq.bands[idx], b); }
        });
      }
    }
    if (overrides.reverb) {
      var revBase = overrides.reverb.preset && REVERB_PRESETS_BY_ID[overrides.reverb.preset]
        ? REVERB_PRESETS_BY_ID[overrides.reverb.preset]
        : {};
      out.reverb = reverbOf({ reverb: Object.assign(defaultReverb(), revBase, overrides.reverb, { masteringScale: false }) });
    }
    if (overrides.echo) {
      var echoBase = overrides.echo.preset && ECHO_PRESETS_BY_ID[overrides.echo.preset]
        ? ECHO_PRESETS_BY_ID[overrides.echo.preset]
        : {};
      out.echo = echoOf({ echo: Object.assign(defaultEcho(), echoBase, overrides.echo) });
    }
    return out;
  }

  var VOCAL_PRESETS = {
    'default': makeVocalPreset(t('Flat / Transparent')),
    'vocal_clean': makeVocalPreset(t('Clean & De-Bleed'), {
      gate: { preset: 'vocal_cleanup', enabled: true },
      eq: { enabled: true, hp: 80, midFreq: 3200, midGain: 1.0, highGain: 1.5 },
      comp: { enabled: true, threshold: -20, ratio: 4, attack: 0.010, release: 0.18, makeup: 3.0, mix: 0.85, knee: 10 }
    }),
    'vocal_present': makeVocalPreset(t('Present & Clear'), {
      eq: { enabled: true, hp: 80, midFreq: 3200, midGain: 1.5, highGain: 2.0 },
      peq: {
        enabled: true,
        bands: [
          { on: true, type: 'lowcut', freq: 80, q: PEQ_BUTTERWORTH },
          { on: true, type: 'lowshelf', freq: 110, gain: 0, q: 1 },
          { on: true, type: 'bell', freq: 260, gain: -2.0, q: 1.4 },
          { on: true, type: 'bell', freq: 1000, gain: 0, q: 1 },
          { on: true, type: 'bell', freq: 3500, gain: 1.5, q: 1.2 },
          { on: true, type: 'highshelf', freq: 9000, gain: 1.5, q: 1 },
          { on: false, type: 'highcut', freq: 18000, q: PEQ_BUTTERWORTH }
        ]
      },
      comp: { enabled: true, threshold: -20, ratio: 4, attack: 0.010, release: 0.18, makeup: 3.5, mix: 0.85, knee: 10 },
      reverb: { preset: '19_4_vox_plate', enabled: true, mix: 0.10 }
    }),
    'vocal_warm': makeVocalPreset(t('Warm & Intimate'), {
      eq: { enabled: true, hp: 80, lowFreq: 110, lowGain: 1.5, midFreq: 3200, midGain: -1.0, highGain: 1.0 },
      comp: { enabled: true, threshold: -22, ratio: 2, attack: 0.015, release: 0.25, makeup: 2.5, mix: 0.85, knee: 14 },
      limit: { enabled: true, drive: 0, ceiling: -0.5, release: 0.10, warmth: true }
    }),
    'vocal_plate': makeVocalPreset(t('Studio Plate'), {
      eq: { enabled: true, hp: 80 },
      reverb: { preset: '19_3_vocal_plate', enabled: true, mix: 0.18 }
    }),
    'vocal_upfront': makeVocalPreset(t('Upfront Lead (+2 dB)'), {
      levelDb: 2.0,
      backingDb: -0.5,
      eq: { enabled: true, hp: 80, midFreq: 3200, midGain: 1.0, highGain: 1.5 },
      comp: { enabled: true, threshold: -20, ratio: 4, attack: 0.008, release: 0.16, makeup: 3.0, mix: 0.9, knee: 10 }
    }),
    'vocal_tuck': makeVocalPreset(t('Tuck Into Mix (-2 dB)'), {
      levelDb: -2.0,
      eq: { enabled: true, hp: 80, highGain: -0.5 },
      comp: { enabled: true, threshold: -18, ratio: 2, attack: 0.015, release: 0.22, makeup: 2.0, mix: 0.75, knee: 12 },
      reverb: { preset: '19_4_vox_plate', enabled: true, mix: 0.12 }
    })
  };

  function clampDb(v, lo, hi) {
    var x = Number(v);
    return isNaN(x) ? 0 : Math.min(hi, Math.max(lo, Math.round(x * 10) / 10));
  }

  function vocalOf(settings) {
    var def = defaultVocal();
    var kept = settings && settings.vocal && typeof settings.vocal === 'object' ? settings.vocal : null;
    if (!kept) { return def; }
    var up = upgradeSettings({ eq: kept.eq || def.eq, comp: kept.comp || def.comp, limit: kept.limit || def.limit, version: kept.version || 3 });
    return {
      bypass: Boolean(kept.bypass),
      levelDb: clampDb(kept.levelDb, -12, 12),
      backingDb: clampDb(kept.backingDb, -12, 6),
      gate: gateOf({ gate: kept.gate }),
      eq: Object.assign({}, def.eq, up.eq || {}),
      peq: peqOf({ peq: kept.peq }),
      comp: Object.assign({}, def.comp, up.comp || {}),
      echo: echoOf({ echo: kept.echo }),
      reverb: reverbOf({ reverb: Object.assign({ masteringScale: false }, kept.reverb || {}) }),
      limit: Object.assign({}, def.limit, up.limit || {}),
      version: 3
    };
  }

  function vocalSubchainSettings(settings) {
    var v = vocalOf(settings);
    return {
      gate: v.gate,
      eq: v.eq,
      peq: v.peq,
      comp: v.comp,
      echo: v.echo,
      reverb: v.reverb,
      imager: { enabled: false },
      limit: v.limit,
      space: { enabled: false },
      masterBypass: false,
      version: 3
    };
  }

  function vocalSoundOf(vocal) {
    var v = vocalOf({ vocal: vocal });
    function n(val, fb) { var x = Number(val === undefined || val === null ? fb : val); return isNaN(x) ? fb : Math.round(x * 1e6) / 1e6; }
    return JSON.stringify([n(v.levelDb, 0), n(v.backingDb, 0), soundOf(vocalSubchainSettings({ vocal: v }))]);
  }

  /* Full-wave rectifier curve (y = |x|) for the dry sidechain envelope follower. */
  var _rectifierCurve = null;
  function makeRectifierCurve() {
    if (_rectifierCurve) { return _rectifierCurve; }
    var n = 2048, curve = new Float32Array(n + 1);
    for (var i = 0; i <= n; i++) {
      var x = (i * 2) / n - 1;
      curve[i] = Math.abs(x);
    }
    _rectifierCurve = curve;
    return curve;
  }

  /* Sidechain ducker transfer curve: maps smoothed envelope env in [0, 1] to VCA gain delta in [-0.9, 0],
     added to a GainNode whose base gain is 1.0 (so output gain = 1.0 + delta). */
  function makeDuckCurve(threshDb, amountPct) {
    var n = 2048, curve = new Float32Array(n + 1);
    var amt = Math.max(0, Math.min(1, Number(amountPct || 0) / 100));
    var linT = Math.pow(10, Math.max(-48, Math.min(0, Number(threshDb))) / 20);
    var maxDuckDb = 18 * amt;
    for (var i = 0; i <= n; i++) {
      var env = Math.max(0, (i * 2) / n - 1);
      if (amt <= 0 || env <= linT) {
        curve[i] = 0;
      } else {
        var overDb = 20 * Math.log10(env / Math.max(linT, 1e-6));
        // Soft knee over 6 dB for transparent mastering ducking
        var effOver = overDb < 6 ? (overDb * overDb) / 12 : (overDb - 3);
        var attDb = Math.min(maxDuckDb, effOver * (0.4 + amt * 1.1));
        curve[i] = Math.pow(10, -attDb / 20) - 1.0;
      }
    }
    return curve;
  }

  /* 480L figure-8 modulated all-pass tank impulse synthesizer.
     Runs 4 coprime input diffusers into a cross-coupled stereo figure-8 modulated tank with 2-band
     crossover decay (Bass Multiply below Crossover Hz, RT Mid above, progressive HF Cut rolloff),
     Spin/Wander internal delay modulation, Size-scaled delay geometry, and Shape/Spread attack bloom.
     Leaves a clean 2 ms initial gap (zero dry spike) so blending at 1-5% wet never comb-filters. */
  var _reverbIrCache = {};
  var _reverbIrKeys = [];

  function reverbIrKey(rate, rev) {
    return [
      rate, rev.program,
      Math.round(rev.rtMid * 100), Math.round(rev.size),
      Math.round(rev.hfCut), Math.round(rev.shape),
      Math.round(rev.bassMult * 100), Math.round(rev.crossover),
      Math.round(rev.diffusion), Math.round(rev.spin), Math.round(rev.wander)
    ].join('|');
  }

  function make480Impulse(ctx, rev) {
    var rate = (ctx && ctx.sampleRate) || 48000;
    var key = reverbIrKey(rate, rev);
    if (_reverbIrCache[key]) { return _reverbIrCache[key]; }

    var prog = REVERB_PROGRAMS[rev.program] || REVERB_PROGRAMS.large_hall;
    var rtMid = Math.max(0.2, Math.min(12.0, rev.rtMid));
    var rtLow = Math.max(0.15, Math.min(16.0, rtMid * rev.bassMult));
    var seconds = Math.max(0.5, Math.min(10.0, Math.max(rtMid, rtLow) * 1.05 + 0.15));
    var length = Math.floor(seconds * rate);
    var buf = ctx.createBuffer(2, length, rate);
    var outL = buf.getChannelData(0), outR = buf.getChannelData(1);

    var sr = rate / 48000;
    var sizeNorm = Math.max(0, Math.min(1, (rev.size - 10) / 60));
    var sizeScale = (0.55 + sizeNorm * 0.95) * prog.scale;
    var diffNorm = Math.max(0, Math.min(1, rev.diffusion / 100));
    var shapeNorm = Math.max(0, Math.min(1, rev.shape / 100));
    var spinNorm = Math.max(0, Math.min(1, rev.spin / 100));
    var wanderNorm = Math.max(0, Math.min(1, rev.wander / 100));

    function dLen(base) { return Math.max(16, Math.round(base * sizeScale * sr)); }

    // 4 coprime input all-pass diffusers (2 per channel, flat locals for fast V8 execution)
    var inL1 = new Float32Array(dLen(142)), inL1Len = inL1.length, inL1I = 0;
    var inL2 = new Float32Array(dLen(379)), inL2Len = inL2.length, inL2I = 0;
    var inR1 = new Float32Array(dLen(157)), inR1Len = inR1.length, inR1I = 0;
    var inR2 = new Float32Array(dLen(401)), inR2Len = inR2.length, inR2I = 0;
    var gIn = 0.25 + 0.45 * diffNorm;

    // Cross-coupled figure-8 tank: Half A and Half B
    var mMax = Math.max(2, Math.ceil(16 * sr));
    var aAp1 = new Float32Array(dLen(672) + mMax + 2), aAp1Len = aAp1.length, aAp1I = 0;
    var aD1  = new Float32Array(dLen(4453)), aD1Len = aD1.length, aD1I = 0;
    var aAp2 = new Float32Array(dLen(1800)), aAp2Len = aAp2.length, aAp2I = 0;
    var aD2  = new Float32Array(dLen(3720)), aD2Len = aD2.length, aD2I = 0;

    var bAp1 = new Float32Array(dLen(908) + mMax + 2), bAp1Len = bAp1.length, bAp1I = 0;
    var bD1  = new Float32Array(dLen(4217)), bD1Len = bD1.length, bD1I = 0;
    var bAp2 = new Float32Array(dLen(2656)), bAp2Len = bAp2.length, bAp2I = 0;
    var bD2  = new Float32Array(dLen(3163)), bD2Len = bD2.length, bD2I = 0;

    var gT1 = 0.35 + 0.35 * diffNorm;
    var gT2 = 0.28 + 0.32 * diffNorm;

    var loopA = (aAp1Len + aD1Len + aAp2Len + aD2Len) / rate;
    var loopB = (bAp1Len + bD1Len + bAp2Len + bD2Len) / rate;
    var gMidA = Math.min(0.992, Math.pow(10, -3 * loopA / rtMid));
    var gLowA = Math.min(0.994, Math.pow(10, -3 * loopA / rtLow));
    var gMidB = Math.min(0.992, Math.pow(10, -3 * loopB / rtMid));
    var gLowB = Math.min(0.994, Math.pow(10, -3 * loopB / rtLow));

    var aX = Math.exp(-2 * Math.PI * Math.max(100, Math.min(2000, rev.crossover)) / rate), oneMinusAX = 1 - aX;
    var aHF = rev.hfCut >= 19500 ? 0.04 : Math.exp(-2 * Math.PI * Math.max(1000, Math.min(20000, rev.hfCut)) / rate), oneMinusAHF = 1 - aHF;
    var lpXA = 0, lpHFA = 0, lpXB = 0, lpHFB = 0;
    var fbA = 0, fbB = 0;

    // Coupled-form LFO oscillators for Spin & Wander (no per-sample Math.sin)
    var modDepth = wanderNorm * 12 * sr;
    var wA = 2 * Math.PI * (0.25 + spinNorm * 1.75) / rate;
    var wB = 2 * Math.PI * (0.31 + spinNorm * 2.13) / rate;
    var ph0A = (prog.seed % 17) * 0.37, ph0B = (prog.seed % 23) * 0.53;
    var sinA = Math.sin(ph0A), cosA = Math.cos(ph0A), sinB = Math.sin(ph0B), cosB = Math.cos(ph0B);

    // Multi-tap read offsets inside the 4 main tank delay lines (Griesinger / Dattorro decorrelated layout)
    var tL1 = Math.floor(aD1Len * 0.09), tL2 = Math.floor(aD1Len * 0.67), tL3 = Math.floor(aD2Len * 0.45);
    var tL4 = Math.floor(bD1Len * 0.21), tL5 = Math.floor(bD1Len * 0.81), tL6 = Math.floor(bD2Len * 0.33);
    var tR1 = Math.floor(bD1Len * 0.11), tR2 = Math.floor(bD1Len * 0.61), tR3 = Math.floor(bD2Len * 0.51);
    var tR4 = Math.floor(aD1Len * 0.27), tR5 = Math.floor(aD1Len * 0.77), tR6 = Math.floor(aD2Len * 0.29);

    var gap = Math.floor(0.002 * rate);
    var attackTau = (0.002 + shapeNorm * shapeNorm * 0.16) * rate;
    var attMul = Math.exp(-1 / attackTau), attDecay = 1.0;
    var fadeOut = Math.min(Math.floor(0.03 * rate), Math.floor(length * 0.1));
    var fadeStart = length - fadeOut;

    // Deterministic program-voiced early reflection cluster
    var erTimes = [0.0053, 0.0089, 0.0131, 0.0179, 0.0233, 0.0297, 0.0361, 0.0439];
    var erWeight = prog.erGain * (1 - 0.65 * shapeNorm);
    var erL = new Int32Array(erTimes.length), erR = new Int32Array(erTimes.length), erAmp = new Float32Array(erTimes.length);
    for (var e = 0; e < erTimes.length; e++) {
      var jitter = ((prog.seed * (e + 3)) % 19) * 0.00018;
      erL[e] = Math.min(length - 1, Math.max(gap, Math.floor((erTimes[e] + jitter) * sizeScale * rate)));
      erR[e] = Math.min(length - 1, Math.max(gap, Math.floor((erTimes[e] + jitter * 1.4 + 0.0011) * sizeScale * rate)));
      erAmp[e] = erWeight * Math.pow(0.76, e) * ((e & 1) ? -1 : 1);
    }

    var aBaseOff = aAp1Len - mMax - 1;
    var bBaseOff = bAp1Len - mMax - 1;
    var energy = 0;

    for (var n = 0; n < length; n++) {
      var xL = n === 0 ? 1.0 : 0.0;
      var xR = n === 0 ? -0.92 : (n === 3 ? 0.35 : 0.0);

      // Input diffusion (unrolled)
      var dL1 = inL1[inL1I], vL1 = xL - gIn * dL1; inL1[inL1I] = vL1; if (++inL1I >= inL1Len) { inL1I = 0; } xL = dL1 + gIn * vL1;
      var dL2 = inL2[inL2I], vL2 = xL - gIn * dL2; inL2[inL2I] = vL2; if (++inL2I >= inL2Len) { inL2I = 0; } xL = dL2 + gIn * vL2;
      var dR1 = inR1[inR1I], vR1 = xR - gIn * dR1; inR1[inR1I] = vR1; if (++inR1I >= inR1Len) { inR1I = 0; } xR = dR1 + gIn * vR1;
      var dR2 = inR2[inR2I], vR2 = xR - gIn * dR2; inR2[inR2I] = vR2; if (++inR2I >= inR2Len) { inR2I = 0; } xR = dR2 + gIn * vR2;

      // Tank Half A
      var inA = xL + fbB;
      var offA = aBaseOff - modDepth * sinA;
      var i0A = offA | 0, frA = offA - i0A;
      var r0A = aAp1I - i0A; if (r0A < 0) { r0A += aAp1Len; }
      var r1A = r0A - 1; if (r1A < 0) { r1A += aAp1Len; }
      var delA1 = aAp1[r0A] + frA * (aAp1[r1A] - aAp1[r0A]);
      var vA1 = inA - gT1 * delA1;
      aAp1[aAp1I] = vA1; if (++aAp1I >= aAp1Len) { aAp1I = 0; }
      var sA = delA1 + gT1 * vA1;

      var dOutA1 = aD1[aD1I]; aD1[aD1I] = sA; if (++aD1I >= aD1Len) { aD1I = 0; }
      lpXA = oneMinusAX * dOutA1 + aX * lpXA;
      lpHFA = oneMinusAHF * (dOutA1 - lpXA) + aHF * lpHFA;
      sA = lpXA * gLowA + lpHFA * gMidA;

      var delA2 = aAp2[aAp2I], vA2 = sA - gT2 * delA2;
      aAp2[aAp2I] = vA2; if (++aAp2I >= aAp2Len) { aAp2I = 0; }
      sA = delA2 + gT2 * vA2;
      fbA = aD2[aD2I]; aD2[aD2I] = sA; if (++aD2I >= aD2Len) { aD2I = 0; }

      // Tank Half B
      var inB = xR + fbA;
      var offB = bBaseOff - modDepth * sinB;
      var i0B = offB | 0, frB = offB - i0B;
      var r0B = bAp1I - i0B; if (r0B < 0) { r0B += bAp1Len; }
      var r1B = r0B - 1; if (r1B < 0) { r1B += bAp1Len; }
      var delB1 = bAp1[r0B] + frB * (bAp1[r1B] - bAp1[r0B]);
      var vB1 = inB - gT1 * delB1;
      bAp1[bAp1I] = vB1; if (++bAp1I >= bAp1Len) { bAp1I = 0; }
      var sB = delB1 + gT1 * vB1;

      var dOutB1 = bD1[bD1I]; bD1[bD1I] = sB; if (++bD1I >= bD1Len) { bD1I = 0; }
      lpXB = oneMinusAX * dOutB1 + aX * lpXB;
      lpHFB = oneMinusAHF * (dOutB1 - lpXB) + aHF * lpHFB;
      sB = lpXB * gLowB + lpHFB * gMidB;

      var delB2 = bAp2[bAp2I], vB2 = sB - gT2 * delB2;
      bAp2[bAp2I] = vB2; if (++bAp2I >= bAp2Len) { bAp2I = 0; }
      sB = delB2 + gT2 * vB2;
      fbB = bD2[bD2I]; bD2[bD2I] = sB; if (++bD2I >= bD2Len) { bD2I = 0; }

      // Advance coupled-form LFOs
      sinA += wA * cosA; cosA -= wA * sinA;
      sinB += wB * cosB; cosB -= wB * sinB;

      if (n < gap) { continue; }

      // Multi-tap stereo readout (branch-wrap instead of %)
      var iL1 = aD1I + tL1; if (iL1 >= aD1Len) { iL1 -= aD1Len; }
      var iL2 = aD1I + tL2; if (iL2 >= aD1Len) { iL2 -= aD1Len; }
      var iL3 = aD2I + tL3; if (iL3 >= aD2Len) { iL3 -= aD2Len; }
      var iL4 = bD1I + tL4; if (iL4 >= bD1Len) { iL4 -= bD1Len; }
      var iL5 = bD1I + tL5; if (iL5 >= bD1Len) { iL5 -= bD1Len; }
      var iL6 = bD2I + tL6; if (iL6 >= bD2Len) { iL6 -= bD2Len; }
      var iR1 = bD1I + tR1; if (iR1 >= bD1Len) { iR1 -= bD1Len; }
      var iR2 = bD1I + tR2; if (iR2 >= bD1Len) { iR2 -= bD1Len; }
      var iR3 = bD2I + tR3; if (iR3 >= bD2Len) { iR3 -= bD2Len; }
      var iR4 = aD1I + tR4; if (iR4 >= aD1Len) { iR4 -= aD1Len; }
      var iR5 = aD1I + tR5; if (iR5 >= aD1Len) { iR5 -= aD1Len; }
      var iR6 = aD2I + tR6; if (iR6 >= aD2Len) { iR6 -= aD2Len; }

      var lSum = aD1[iL1] - aD1[iL2] + aD2[iL3] + bD1[iL4] - bD1[iL5] - bD2[iL6];
      var rSum = bD1[iR1] - bD1[iR2] + bD2[iR3] + aD1[iR4] - aD1[iR5] - aD2[iR6];

      var env = 1 - attDecay;
      attDecay *= attMul;
      if (n > fadeStart) { env *= (length - n) / fadeOut; }
      outL[n] = lSum * env;
      outR[n] = rSum * env;
    }

    // Add program-voiced early reflection cluster
    for (var j = 0; j < erTimes.length; j++) {
      outL[erL[j]] += erAmp[j];
      outR[erR[j]] += erAmp[j] * 0.94;
    }

    for (var m = gap; m < length; m++) {
      energy += outL[m] * outL[m] + outR[m] * outR[m];
    }
    var rmsScale = (0.72 * Math.pow(Math.max(0.4, Math.min(6.0, rtMid)) / 1.8, 0.14)) / Math.sqrt(Math.max(energy * 0.5, 1e-9));
    for (var p = gap; p < length; p++) {
      outL[p] *= rmsScale;
      outR[p] *= rmsScale;
    }

    _reverbIrCache[key] = buf;
    _reverbIrKeys.push(key);
    if (_reverbIrKeys.length > 10) {
      delete _reverbIrCache[_reverbIrKeys.shift()];
    }
    return buf;
  }

  Object.keys(PRESETS).forEach(function (key) {
    PRESETS[key].gate = Object.assign(defaultGate(), PRESETS[key].gate || {});
    PRESETS[key].reverb = Object.assign(defaultReverb(), PRESETS[key].reverb || {});
    PRESETS[key].echo = Object.assign(defaultEcho(), PRESETS[key].echo || {});
  });

  /* The sample rate a FLAC or WAV file says it has; 48000, what a take is made at, when the
     header is neither. */
  function fileSampleRate(arrayBuf) {
    var b = new Uint8Array(arrayBuf, 0, Math.min(arrayBuf.byteLength, 44));
    var rate = 0;
    if (b.length >= 21 && b[0] === 0x66 && b[1] === 0x4c && b[2] === 0x61 && b[3] === 0x43) {
      rate = (b[18] << 12) | (b[19] << 4) | (b[20] >> 4);          // fLaC: STREAMINFO
    } else if (b.length >= 28 && b[0] === 0x52 && b[1] === 0x49 && b[2] === 0x46 && b[3] === 0x46) {
      rate = b[24] | (b[25] << 8) | (b[26] << 16) | (b[27] << 24);  // RIFF: fmt
    }
    return (rate >= 8000 && rate <= 192000) ? rate : 48000;
  }

  function audioBufferToWav(buffer) {
    var numChannels = buffer.numberOfChannels;
    var sampleRate = buffer.sampleRate;
    // 24-bit PCM: the render is floating point, and the FLAC or WAV the server makes keeps the depth it is given,
    // so 16 bits here would cut the mastered audio's quietest detail before it is saved.
    var format = 1;
    var bitDepth = 24;
    var bytesPerSample = bitDepth / 8;
    var blockAlign = numChannels * bytesPerSample;
    var length = buffer.length;
    var dataLength = length * blockAlign;
    var bufferLength = 44 + dataLength;

    var arrayBuffer = new ArrayBuffer(bufferLength);
    var view = new DataView(arrayBuffer);

    function writeString(offset, string) {
      for (var i = 0; i < string.length; i++) {
        view.setUint8(offset + i, string.charCodeAt(i));
      }
    }

    writeString(0, 'RIFF');
    view.setUint32(4, 36 + dataLength, true);
    writeString(8, 'WAVE');

    writeString(12, 'fmt ');
    view.setUint32(16, 16, true);
    view.setUint16(20, format, true);
    view.setUint16(22, numChannels, true);
    view.setUint32(24, sampleRate, true);
    view.setUint32(28, sampleRate * blockAlign, true);
    view.setUint16(32, blockAlign, true);
    view.setUint16(34, bitDepth, true);

    writeString(36, 'data');
    view.setUint32(40, dataLength, true);

    var channels = [];
    for (var c = 0; c < numChannels; c++) {
      channels.push(buffer.getChannelData(c));
    }

    var offset = 44;
    for (var i = 0; i < length; i++) {
      for (var ch = 0; ch < numChannels; ch++) {
        var sample = channels[ch][i];
        if (sample < -1) { sample = -1; }
        else if (sample > 1) { sample = 1; }
        var s = Math.round(sample < 0 ? sample * 8388608 : sample * 8388607);
        view.setUint8(offset, s & 0xFF);
        view.setUint8(offset + 1, (s >> 8) & 0xFF);
        view.setUint8(offset + 2, (s >> 16) & 0xFF);
        offset += 3;
      }
    }

    return new Blob([arrayBuffer], { type: 'audio/wav' });
  }

  /* Whether these settings change the sound at all.  When they do not, the take plays and
     saves untouched: the chain is not in the path.  It mirrors what applySettings does with
     each value, and playback, Save and Apply all ask it. */
  function masterChainEngaged(s) {
    if (!s || s.masterBypass) { return false; }
    function num(v) { var n = Number(v); return isNaN(n) ? 0 : n; }
    var eq = s.eq || {};
    if (num(eq.preGain) !== 0 || num(eq.outLevel) !== 0 || eq.phase) { return true; }
    if (s.eq && eq.enabled !== false) {
      var mid = eq.midGain !== undefined ? eq.midGain : eq.mid1Gain;
      var high = eq.highGain !== undefined ? eq.highGain : eq.airGain;
      if (num(eq.hp) > 20 || num(eq.lowGain) !== 0 || num(mid) !== 0 || num(high) !== 0) { return true; }
    }
    if (gateActive(gateOf(s))) { return true; }
    if (peqActive(peqOf(s))) { return true; }
    if (echoActive(echoOf(s))) { return true; }
    if (reverbActive(reverbOf(s))) { return true; }
    return Boolean((s.comp && s.comp.enabled !== false) ||
                   (s.imager && s.imager.enabled !== false) ||
                   (s.limit && s.limit.enabled !== false));
  }

  function vocalChainEngaged(v) {
    if (!v || v.bypass) { return false; }
    return masterChainEngaged({
      gate: v.gate, eq: v.eq, peq: v.peq, comp: v.comp, echo: v.echo, reverb: v.reverb, limit: v.limit,
      imager: { enabled: false }, masterBypass: false
    });
  }

  function vocalEngaged(s) {
    if (!s || s.masterBypass || !s.vocal || s.vocal.bypass) { return false; }
    return (
      Math.abs(Number(s.vocal.levelDb) || 0) > 1e-4 ||
      Math.abs(Number(s.vocal.backingDb) || 0) > 1e-4 ||
      vocalChainEngaged(s.vocal)
    );
  }

  function chainEngaged(s) {
    return masterChainEngaged(s) || vocalEngaged(s);
  }

  /* Settings kept before version 2 had every module switched in at values the rack called
     flat, though a compressor, an imager and a limiter at those values still change the sound.
     A module left exactly there was never touched, so it is read as out. */
  function upgradeSettings(stored) {
    if (!stored || typeof stored !== 'object') { return stored; }
    var s = JSON.parse(JSON.stringify(stored));
    if (s.version === 3) { return s; }
    if (s.version === 2) { return makeupAsHeard(s); }
    function is(v, want, fallback) { return Number(v === undefined ? fallback : v) === want; }
    var c = s.comp, i = s.imager, l = s.limit;
    if (c && c.enabled !== false && is(c.threshold, -18, -18) && is(c.ratio, 4, 4) &&
        is(c.attack, 0.015, 0.015) && is(c.release, 0.25, 0.25) && is(c.makeup, 0, 0) &&
        is(c.mix, 1, 1) && is(c.knee, 10, 10)) {
      c.enabled = false;
    }
    if (i && i.enabled !== false && is(i.bigness, 1, 1) && is(i.range, 5, 5) && is(i.stage, 5, 5) &&
        !i.harmonics && !i.bass) {
      i.enabled = false;
    }
    if (l && l.enabled !== false && is(l.drive, 0, 0) && is(l.ceiling, -0.1, -0.1) &&
        is(l.release, 0.08, 0.08) && !l.warmth) {
      l.enabled = false;
    }
    s.version = 2;
    return makeupAsHeard(s);
  }

  /* Settings kept before version 3 had a compressor's OUTPUT on top of the gain the node adds by itself.
     The rack now takes that gain off, so the amount is written into OUTPUT, to a tenth of a decibel:
     the settings sound as they did, and the knob reads all of the gain there is.  A compressor that is
     out is given it too, as the flat preset's is, so that switching it in sounds as it would have. */
  function makeupAsHeard(s) {
    var c = s.comp;
    if (c) {
      var hidden = nodeMakeupDb(c.threshold !== undefined ? c.threshold : -18, c.knee !== undefined ? c.knee : 10, c.ratio || 4);
      c.makeup = Math.round(((Number(c.makeup) || 0) + hidden) * 10) / 10;
    }
    s.version = 3;
    return s;
  }

  /* The values the chain reads, in one fixed shape, so two sets of settings can be compared:
     a name, an alias kept for older settings or the bypass switch does not make them differ. */
  function soundOf(settings) {
    var s = upgradeSettings(settings) || {};
    var eq = s.eq || {}, c = s.comp || {}, i = s.imager || {}, l = s.limit || {};
    function n(v, fallback) { var x = Number(v === undefined || v === null ? fallback : v); return isNaN(x) ? fallback : Math.round(x * 1e6) / 1e6; }
    return JSON.stringify([
      [eq.enabled !== false, n(eq.preGain, 0), Math.max(20, n(eq.hp, 20)), n(eq.lowFreq, 60), n(eq.lowGain, 0),
       n(eq.midFreq || eq.mid1Freq, 1600), n(eq.midGain !== undefined ? eq.midGain : eq.mid1Gain, 0),
       n(eq.highGain !== undefined ? eq.highGain : eq.airGain, 0), n(eq.outLevel, 0), Boolean(eq.phase)],
      [c.enabled !== false, n(c.threshold, -18), n(c.ratio, 4), n(c.attack, 0.015), n(c.release, 0.25),
       n(c.makeup, 0), n(c.mix, 1), n(c.knee, 10)],
      [i.enabled !== false, n(i.bigness, 1), n(i.range, 5), n(i.stage, 5), Boolean(i.harmonics),
       n(i.tubeHarmonics, 1), Boolean(i.bass)],
      [l.enabled !== false, n(l.drive, 0), n(l.ceiling, -0.1), n(l.release, 0.08), Boolean(l.warmth)],
      (function (sp) {
        return [Boolean(sp.enabled), n(sp.width, 30), n(sp.surround, 0), n(sp.height, 0), n(sp.room, 0), n(sp.output, 0), n(sp.rear, SPACE_REAR)];
      })(s.space || {}),
      // the equaliser by what its filters do: a band that changes nothing is nothing, wherever it sits,
      // and so is the whole unit when it is out
      (function (p) {
        return p.bands.map(function (b) {
          var shape = peqBandShape(b, p.enabled);
          return shape.type === 'peaking' && shape.gain === 0 ? 0 : [shape.type, n(shape.frequency, 0), n(shape.Q, 1), n(shape.gain, 0)];
        });
      })(peqOf(s)),
      // 480L Mastering Reverb: when out (or 0% mix without Delta), contributes nothing so older settings match
      (function (rv) {
        if (!reverbActive(rv)) { return [false]; }
        return [true, rv.program, n(rv.rtMid, 2.4), n(rv.preDelay, 28), n(rv.size, 42), n(rv.hfCut, 6500),
                n(rv.shape, 55), n(rv.mix, 0.04), n(rv.bassMult, 1.2), n(rv.crossover, 650), n(rv.diffusion, 78),
                n(rv.spin, 35), n(rv.wander, 40), n(rv.hpf, 120), n(rv.lpf, 12000), rv.eqSlope,
                n(rv.inMS, 0), n(rv.outMS, 0), n(rv.duckThresh, -24), n(rv.duckAmount, 0),
                n(rv.width, 100), n(rv.monoBelow, 120), n(rv.output, 0), Boolean(rv.delta)];
      })(reverbOf(s)),
      // 501 Chorus Echo: when out or inactive, contributes nothing so older settings match
      (function (ec) {
        if (!echoActive(ec)) { return [false]; }
        return [true, Boolean(ec.directSig), Boolean(ec.chorusOn), n(ec.chorusIntensity, 0.45),
                Boolean(ec.echoOn), Boolean(ec.sosOn), ec.mode, ec.repeatMode,
                Boolean(ec.sync), ec.sync ? ec.syncDiv : null, ec.sync ? n(ec.bpm, 120) : null,
                ec.sync ? null : n(ec.repeatRate, 0.45),
                n(ec.intensity, 0.4), n(ec.echoVolume, 0.35),
                n(ec.reverbVolume, 0), n(ec.bass, 0), n(ec.treble, 0)];
      })(echoOf(s)),
      // DS-201 Noise Suppressor & Gate: when out or inactive, emits [false] so existing presets match
      (function (gt) {
        if (!gateActive(gt)) { return [false]; }
        return [true, Boolean(gt.denoiseOn), n(gt.denoiseAmount, 0.4), n(gt.denoiseFloor, -48), gt.denoiseFocus,
                Boolean(gt.gateOn), gt.mode, n(gt.threshold, -42), n(gt.range, -24),
                gt.mode === 'gate' ? n(gt.hysteresis, 4) : n(gt.ratio, 3),
                n(gt.attack, 0.002), n(gt.hold, 0.045), n(gt.release, 0.18),
                n(gt.scHpf, 80), n(gt.scLpf, 12000)];
      })(gateOf(s))
    ]);
  }

  /* The chain for an offline render: the same nodes and the same settings code as playback,
     on another context, with the values set at once rather than eased in. */
  function buildMasteringDspGraph(ctx, s) {
    var chain = Object.create(Engine);
    var entry = ctx.createGain();
    var out = ctx.createGain();
    chain.ctx = ctx;
    chain.build(ctx, entry, out);
    chain.applySettings(s || PRESETS['default'], true);
    return { inputNode: entry, outputNode: out, chain: chain };
  }

  /* Standalone Vocal + Backing mixer on any AudioContext (e.g. Refine's live AudioContext),
     reusing the exact same vocal sub-chain (WASM or Web Audio) and gain matching as Engine. */
  function buildVocalMixer(ctx) {
    var vIn = ctx.createGain();
    var vOut = ctx.createGain();
    var vChain = Object.create(Engine);
    vChain.ctx = ctx;
    vChain.isVocalSubchain = true;
    vChain.build(ctx, vIn, vOut);
    var vGain = ctx.createGain();
    var bIn = ctx.createGain();
    var bGain = ctx.createGain();
    var sum = ctx.createGain();
    var matchGain = ctx.createGain();
    var outGain = ctx.createGain();
    outGain.gain.value = 0.0;
    vOut.connect(vGain);
    vGain.connect(sum);
    bIn.connect(bGain);
    bGain.connect(sum);
    sum.connect(matchGain);
    matchGain.connect(outGain);
    return {
      ctx: ctx,
      vocalIn: vIn,
      backingIn: bIn,
      vocalGain: vGain,
      backingGain: bGain,
      matchGain: matchGain,
      outputNode: outGain,
      chain: vChain,
      applySettings: function (s, solo, matchDb, active, atOnce) {
        var now = ctx.currentTime, ramp = 0.02;
        function set(param, val) {
          if (atOnce) { param.value = val; } else { param.setTargetAtTime(val, now, ramp); }
        }
        var vCfg = vocalOf(s);
        vChain.applySettings(vocalSubchainSettings(s), atOnce);
        set(vGain.gain, Math.pow(10, (Number(vCfg.levelDb) || 0) / 20));
        set(bGain.gain, solo ? 0.0 : Math.pow(10, (Number(vCfg.backingDb) || 0) / 20));
        set(matchGain.gain, Math.pow(10, (Number(matchDb) || 0) / 20));
        set(outGain.gain, active ? 1.0 : 0.0);
      },
      ensureWasm: function (s) {
        return vChain.ensureWasmStrip(vocalSubchainSettings(s), false, false);
      },
      teardown: function () {
        try { vChain.applySettings({ masterBypass: true }, true); } catch (e) {}
        try {
          if (vChain.stripWasmNode) {
            vChain.stripWasmNode.disconnect();
            if (vChain.stripWasmNode.port) { vChain.stripWasmNode.port.onmessage = null; }
          }
        } catch (e) {}
        try { vIn.disconnect(); } catch (e) {}
        try { bIn.disconnect(); } catch (e) {}
        try { outGain.disconnect(); } catch (e) {}
      }
    };
  }

  // ------------------------------------------------------------- Rust WASM AudioWorklet Loader
  var WasmDsp = (function () {
    var query = '';
    try {
      var scriptEl = document.querySelector && document.querySelector('script[src*="rack.js"]');
      if (scriptEl && scriptEl.src) {
        var qi = scriptEl.src.indexOf('?');
        if (qi !== -1) { query = scriptEl.src.slice(qi); }
      }
    } catch (e) {}
    var WORKLET_URL = '/static/rack-worklet.js' + query;
    var WASM_URL = '/static/wasm/rack-dsp.wasm' + query;
    var modulePromise = null;
    var ctxMap = typeof WeakMap === 'function' ? new WeakMap() : null;
    var warned = false;

    function supported(ctx) {
      var hasApi = typeof window.AudioWorkletNode === 'function' && typeof WebAssembly === 'object';
      if (!hasApi) { return false; }
      if (!ctx) {
        var AC = window.AudioContext || window.webkitAudioContext;
        return Boolean(AC && AC.prototype && ('audioWorklet' in AC.prototype) && window.isSecureContext !== false);
      }
      return Boolean(ctx.audioWorklet && typeof ctx.audioWorklet.addModule === 'function');
    }

    function loadModule() {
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

    function ensureContext(ctx) {
      if (!supported(ctx)) { return Promise.resolve(false); }
      if (ctxMap && ctxMap.has(ctx)) { return ctxMap.get(ctx); }
      var p = ctx.audioWorklet.addModule(WORKLET_URL).then(function () { return true; });
      if (ctxMap) { ctxMap.set(ctx, p); }
      return p;
    }

    function ensureReady(ctx) {
      if (!supported(ctx)) { return Promise.resolve(null); }
      return Promise.all([loadModule(), ensureContext(ctx)])
        .then(function (pair) {
          return pair[1] ? { module: pair[0] } : null;
        })
        .catch(function (err) {
          if (!warned && typeof console !== 'undefined' && console.warn) {
            warned = true;
            console.warn('[rack] WASM DSP unavailable, falling back to Web Audio:', err);
          }
          return null;
        });
    }

    function expectedLatencySamples(sampleRate) {
      var sr = (Number.isFinite(sampleRate) && sampleRate >= 8000 && sampleRate <= 192000) ? sampleRate : 48000;
      return Math.max(16, Math.min(384, Math.round(sr * 0.002)));
    }

    function createLimiterNode(ctx, mod, initialParams, offline) {
      return new window.AudioWorkletNode(ctx, 'yeufonic-rack-dsp', {
        numberOfInputs: 1,
        numberOfOutputs: 1,
        outputChannelCount: [2],
        channelCount: 2,
        channelCountMode: 'explicit',
        processorOptions: {
          wasmModule: mod,
          offline: Boolean(offline),
          initialParams: initialParams || null
        }
      });
    }

    function createStripNode(ctx, mod, initialParams, offline) {
      return new window.AudioWorkletNode(ctx, 'yeufonic-rack-strip', {
        numberOfInputs: 1,
        numberOfOutputs: 1,
        outputChannelCount: [2],
        channelCount: 2,
        channelCountMode: 'explicit',
        processorOptions: {
          wasmModule: mod,
          offline: Boolean(offline),
          initialParams: initialParams || null
        }
      });
    }

    function trimLeadingSamples(ctx, buffer, trimSamples) {
      var cut = Math.max(0, Math.floor(trimSamples || 0));
      if (!cut || !buffer || buffer.length <= cut) { return buffer; }
      var outLen = buffer.length - cut;
      var chCount = buffer.numberOfChannels || 2;
      var trimmed = ctx.createBuffer(chCount, outLen, buffer.sampleRate);
      for (var ch = 0; ch < chCount; ch++) {
        trimmed.getChannelData(ch).set(buffer.getChannelData(ch).subarray(cut, cut + outLen));
      }
      return trimmed;
    }

    return {
      WORKLET_URL: WORKLET_URL,
      WASM_URL: WASM_URL,
      supported: supported,
      loadModule: loadModule,
      ensureReady: ensureReady,
      expectedLatencySamples: expectedLatencySamples,
      createLimiterNode: createLimiterNode,
      createStripNode: createStripNode,
      trimLeadingSamples: trimLeadingSamples
    };
  })();

  var DSP_ENGINE_KEY = 'yeufonic.rack_dsp_engine';
  var _rackDspEngine = 'wasm';
  try {
    var _savedDspEng = localStorage.getItem(DSP_ENGINE_KEY);
    if (_savedDspEng === 'webaudio' || _savedDspEng === 'wasm') { _rackDspEngine = _savedDspEng; }
  } catch (e) {}

  function getDspEngine() {
    return _rackDspEngine;
  }

  function setDspEngine(val) {
    _rackDspEngine = (val === 'webaudio') ? 'webaudio' : 'wasm';
    try { localStorage.setItem(DSP_ENGINE_KEY, _rackDspEngine); } catch (e) {}
    return _rackDspEngine;
  }

  function buildEchoWasmPayload(ec) {
    var cfg = echoOf({ echo: ec });
    var ecOn = echoActive(cfg);
    var chOn = Boolean(ecOn && cfg.chorusOn && cfg.chorusIntensity > 0);
    var tapeOn = Boolean(ecOn && (cfg.echoOn || cfg.sosOn) && cfg.echoVolume > 0);
    var times = echoDelayTimes(cfg);
    var m1 = (cfg.echoOn && (cfg.mode === 1 || cfg.mode === 4 || cfg.mode === 6))
      ? (cfg.mode === 1 ? 1.0 : (cfg.mode === 4 ? 0.75 : 0.62)) : 0.0;
    var m2 = (cfg.echoOn && (cfg.mode === 2 || cfg.mode === 5 || cfg.mode === 6))
      ? (cfg.mode === 2 ? 1.0 : (cfg.mode === 5 ? 0.75 : 0.62)) : 0.0;
    var m3 = (cfg.echoOn && (cfg.mode === 3 || cfg.mode === 4 || cfg.mode === 5 || cfg.mode === 6))
      ? (cfg.mode === 3 ? 1.0 : (cfg.mode === 6 ? 0.62 : 0.75)) : 0.0;
    var m4 = cfg.sosOn ? 0.85 : 0.0;
    var fbGain = tapeOn ? echoFeedback(cfg, m1 + m2 + m3 + m4) : 0.0;
    var sprOn = Boolean(ecOn && cfg.reverbVolume > 0);
    return {
      enabled: ecOn,
      directSig: cfg.directSig !== false,
      chorusOn: chOn,
      chorusIntensity: cfg.chorusIntensity,
      tapeOn: tapeOn,
      h1: times.h1,
      h2: times.h2,
      h3: times.h3,
      h4: times.h4,
      m1: m1,
      m2: m2,
      m3: m3,
      m4: m4,
      fbGain: fbGain,
      echoWet: tapeOn ? (cfg.echoVolume * 0.95) : 0.0,
      springRet: sprOn ? (cfg.reverbVolume * 0.75) : 0.0,
      bass: cfg.bass,
      treble: cfg.treble
    };
  }

  function buildEqWasmPayload(s) {
    var eq = (s && s.eq) || {};
    var eqOn = eq.enabled !== false;
    var hpVal = Number(eq.hp);
    if (isNaN(hpVal) || hpVal <= 20) { hpVal = 20; }
    var lowF = Number(eq.lowFreq);
    if (isNaN(lowF) || lowF <= 0) { lowF = 60; }
    var lowG = eqOn ? (eq.lowGain !== undefined ? Number(eq.lowGain) : 0) : 0;
    var midF = Number(eq.midFreq || eq.mid1Freq);
    if (isNaN(midF) || midF <= 0) { midF = 1600; }
    var midG = eqOn ? (eq.midGain !== undefined ? Number(eq.midGain) : (eq.mid1Gain !== undefined ? Number(eq.mid1Gain) : 0)) : 0;
    var hiG = eqOn ? (eq.highGain !== undefined ? Number(eq.highGain) : (eq.airGain !== undefined ? Number(eq.airGain) : 0)) : 0;
    var outDb = eq.outLevel !== undefined ? Number(eq.outLevel) : 0;
    return {
      eq1073: {
        enabled: eqOn,
        hp: hpVal,
        lowFreq: lowF,
        lowGain: lowG,
        midFreq: midF,
        midGain: midG,
        highGain: hiG,
        phase: Boolean(eq.phase),
        outLevel: isNaN(outDb) ? 0 : outDb
      },
      peq: peqOf(s)
    };
  }

  function buildStripWasmPayload(s, opts) {
    var o = opts || {};
    var gt = Object.assign({}, gateOf(s));
    gt.enabled = gateActive(gt);
    var eqPay = buildEqWasmPayload(s);
    var c = (s && s.comp) || {};
    var cMix = typeof c.mix === 'number' ? c.mix : 1.0;
    var cOn = Boolean(s && s.comp && c.enabled !== false && cMix > 0);
    var im = (s && s.imager) || {};
    var imOn = Boolean(s && s.imager && im.enabled !== false && !o.useStems && !o.isVocalSubchain);
    var rv = Object.assign({}, reverbOf(s));
    rv.enabled = reverbActive(rv);
    var lim = (s && s.limit) || {};
    var runLim = Boolean(o.runLimiter);
    return {
      gate: gt,
      eq1073: eqPay.eq1073,
      peq: eqPay.peq,
      comp: {
        enabled: cOn,
        threshold: c.threshold !== undefined ? Number(c.threshold) : -18,
        ratio: Number(c.ratio) || 4,
        knee: c.knee !== undefined ? Number(c.knee) : 10,
        attack: Number(c.attack) || 0.015,
        release: Number(c.release) || 0.25,
        makeup: Number(c.makeup) || 0,
        mix: cMix
      },
      echo: buildEchoWasmPayload(s && s.echo),
      imager: {
        enabled: imOn,
        range: Number(im.range) || 5,
        stage: Number(im.stage) || 5,
        bigness: im.bigness !== undefined ? Number(im.bigness) : 1,
        bass: Boolean(im.bass),
        harmonics: Boolean(im.harmonics),
        tubeHarmonics: Number(im.tubeHarmonics) || 1
      },
      reverb: rv,
      limit: {
        runLimiter: runLim,
        enabled: Boolean(runLim && lim.enabled !== false),
        drive: Number(lim.drive) || 0,
        ceiling: lim.ceiling !== undefined ? Number(lim.ceiling) : -0.1,
        release: Number(lim.release) || 0.08,
        warmth: Boolean(lim.warmth)
      }
    };
  }

  // ------------------------------------------------------------- DSP Engine
  var Engine = {
    ctx: null,
    sourceNode: null,
    inputGain: null,

    // Unified Rust WASM Strip (DS-201 Gate/Denoiser -> 1073 -> PEQ -> 76-LN -> 501 Echo -> Imager -> 480L -> 670 Limiter)
    stripWasmNode: null,
    stripWasmWetGain: null,
    stripWasmLoading: null,
    stripWasmFailed: false,
    stripUsingWasm: false,
    stripRunLimiter: false,

    // DS-201 Noise Suppressor & Gate (Web Audio fallback + WASM telemetry)
    gateIn: null,
    gateOut: null,
    gateHumHP: null,
    gateHissShelf: null,
    gateDnCurve: null,
    gateDnModGain: null,
    gateDnAnalyser: null,
    gateDnCurveKey: null,
    gateDnMaxCutDb: 0,
    gateScHP: null,
    gateScLP: null,
    gateScEnv: null,
    gateScCurve: null,
    gateScModGain: null,
    gateGrAnalyser: null,
    gateCurveKey: null,
    gateVca: null,
    gateProgGain: null,
    gateListenGain: null,
    gateUsingWasm: false,
    gateWasmGrDb: 0,
    gateWasmDenoiseDb: 0,
    gateWasmState: 2,

    // 1073 EQ Chain
    eqHP: null,
    eqLow: null,
    eqMid: null,
    eqMid1: null,
    eqHigh: null,
    eqAir: null,
    eqPhase: null,
    eqOutput: null,
    eqWebGain: null,
    eqSum: null,

    // Compressor
    peqBands: null,
    spectrum: null,
    compDryGain: null,
    compDryDelay: null,
    compWetGain: null,
    compWasmGr: 0,
    compUsingWasm: false,
    compressor: null,
    compMakeup: null,

    // 501 Chorus Echo (BBD Stereo Chorus, 4-Head Tape Echo + S on S, 3-Spring Tank)
    echoUnitDry: null,
    echoUnitWet: null,
    echoWasmLevelDb: -60,
    echoUsingWasm: false,
    echoDirectGain: null,
    echoAnalyser: null,
    echoChorusSend: null,
    echoChorusReturn: null,
    echoChorusDelayL: null,
    echoChorusDelayR: null,
    echoChorusLfo1: null,
    echoChorusLfo2: null,
    echoChorusDepthL: null,
    echoChorusDepthR: null,
    echoTapeSend: null,
    echoTapeShaper: null,
    echoHead1: null,
    echoHead2: null,
    echoHead3: null,
    echoHead4: null,
    echoHead1Gain: null,
    echoHead2Gain: null,
    echoHead3Gain: null,
    echoHead4Gain: null,
    echoFeedbackHP: null,
    echoFeedbackLP: null,
    echoFeedbackGain: null,
    echoWowLfo: null,
    echoFlutterLfo: null,
    echoWetGain: null,
    echoSpringSend: null,
    echoSpringConvolver: null,
    echoSpringReturn: null,
    echoSpringReady: false,
    echoToneBass: null,
    echoToneTreble: null,

    // Vintage Stereo Imager & Spatial Processor
    imagerDryGain: null,
    imagerWetGain: null,
    imagerSplitter: null,
    imagerMidBus: null,
    imagerSideBus: null,
    imagerBassFilter: null,
    imagerSideHP: null,
    imagerRangeFilter: null,
    imagerStageFilter: null,
    imagerWidthGain: null,
    imagerHarmonicsDrive: null,
    imagerShaper: null,
    imagerShaperIn: null,
    imagerShaperOut: null,
    imagerMerger: null,

    // 480L Mastering Reverb
    reverbDryGain: null,
    reverbWetGain: null,
    reverbWasmDuckDb: 0,
    reverbUsingWasm: false,
    reverbSendGain: null,
    reverbInMidGain: null,
    reverbInSideGain: null,
    reverbPreHP1: null,
    reverbPreHP2: null,
    reverbPreLP1: null,
    reverbPreLP2: null,
    reverbPreDelay: null,
    reverbConvolver: null,
    reverbModDelayL: null,
    reverbModDelayR: null,
    reverbLfoL: null,
    reverbLfoR: null,
    reverbLfoDepthL: null,
    reverbLfoDepthR: null,
    reverbDuckVca: null,
    reverbScRect: null,
    reverbScEnv: null,
    reverbScCurve: null,
    reverbScGate: null,
    reverbDuckAnalyser: null,
    reverbOutMidGain: null,
    reverbOutSideGain: null,
    reverbMono1: null,
    reverbMono2: null,
    reverbOutputTrim: null,
    reverbIrKey: null,
    reverbIrTimer: null,
    reverbDuckKey: null,

    // Space (headphones 3D); and the take's stems, placed one by one, in place of the take when SOURCE is STEMS
    sourceToChain: null,
    stemBus: null,
    stemNodes: null,
    stemsReady: false,
    spaceDryGain: null,
    spaceWetGain: null,
    spaceFront: null,
    spaceRear: null,
    spaceRearFeeds: null,
    spaceRoomGain: null,
    spacePanGain: null,
    spaceTone: null,
    stemTone: null,
    toneReady: null,
    spaceOutput: null,

    // Limiter
    limitDrive: null,
    limitShaper: null,
    limitShaperIn: null,
    limitShaperOut: null,
    limitGuard: null,
    limiter: null,
    limitCeiling: null,
    limitDryGain: null,
    limitWetGain: null,
    limitWasmNode: null,
    limitWasmWetGain: null,
    limitWasmLoading: null,
    limitWasmFailed: false,
    limitWasmLatency: 0,
    limitUsingWasm: false,
    wasmMeters: null,
    _lastAppliedSettings: null,

    // Master / Bypass crossfader
    masterDryGain: null,
    masterWetGain: null,
    analyser: null,

    // Lazy vocal + backing bus (constructed only when engaged or soloed)
    isVocalSubchain: false,
    vocalChain: null,
    vocalIn: null,
    vocalGain: null,
    backingIn: null,
    backingGain: null,
    vocalMatchGain: null,
    vocalBusGain: null,
    vocalReady: false,
    vocalSolo: false,
    vocalMatchDb: 0,

    // Telemetry
    needleVal: 0,
    needleVel: 0,

    init: function () {
      if (this.ctx) { return true; }
      var audioEl = document.getElementById('audio');
      if (!audioEl) { return false; }

      var AudioContextClass = window.AudioContext || window.webkitAudioContext;
      if (!AudioContextClass) { return false; }
      this.ctx = new AudioContextClass();

      try {
        this.sourceNode = this.ctx.createMediaElementSource(audioEl);
      } catch (e) {
        return false;
      }

      var self = this;
      audioEl.addEventListener('play', function () {
        self.resume();
      });

      this.build(this.ctx, this.sourceNode, this.ctx.destination);
      return true;
    },

    /* The chain itself, from source to destination, on any context: the page's for playback,
       an offline one for a file.  Everything starts out of the path; applySettings switches
       in what the settings ask for. */
    build: function (ctx, source, destination) {
      // 1. Input Gain (Preamp Gain / Drive)
      this.inputGain = ctx.createGain();
      this.inputGain.gain.value = 1.0;

      // 2. 1073 Parametric EQ chain
      // High Pass Filter (Low cut: 20Hz, 50Hz, 80Hz, 160Hz, 300Hz)
      this.eqHP = ctx.createBiquadFilter();
      this.eqHP.type = 'highpass';
      this.eqHP.frequency.value = 20;
      this.eqHP.Q.value = 0.707;

      // Low Shelf (35Hz, 60Hz, 110Hz, 220Hz)
      this.eqLow = ctx.createBiquadFilter();
      this.eqLow.type = 'lowshelf';
      this.eqLow.frequency.value = 60;
      this.eqLow.gain.value = 0;

      // Mid Band Peaking (360Hz, 700Hz, 1.6kHz, 3.2kHz, 4.8kHz, 7.2kHz)
      this.eqMid = ctx.createBiquadFilter();
      this.eqMid.type = 'peaking';
      this.eqMid.frequency.value = 1600;
      this.eqMid.Q.value = 1.1;
      this.eqMid.gain.value = 0;
      this.eqMid1 = this.eqMid; // backward compat

      // High Shelf (fixed 12 kHz analog-modeled corner)
      this.eqHigh = ctx.createBiquadFilter();
      this.eqHigh.type = 'highshelf';
      this.eqHigh.frequency.value = 6800; // Analog 1073 12k shelf corner (slopes musically from 5k-14k)
      this.eqHigh.gain.value = 0;
      this.eqAir = this.eqHigh; // backward compat

      // Phase invert node
      this.eqPhase = ctx.createGain();
      this.eqPhase.gain.value = 1.0;

      // Output level trim node
      this.eqOutput = ctx.createGain();
      this.eqOutput.gain.value = 1.0;

      // Connect EQ chain
      this.inputGain.connect(this.eqHP);
      this.eqHP.connect(this.eqLow);
      this.eqLow.connect(this.eqMid);
      this.eqMid.connect(this.eqHigh);
      this.eqHigh.connect(this.eqPhase);
      this.eqPhase.connect(this.eqOutput);

      // 3. Vintage Compressor stage with parallel blend
      this.compDryGain = ctx.createGain();
      this.compWetGain = ctx.createGain();
      this.compressor = ctx.createDynamicsCompressor();
      this.compressor.threshold.value = -18;
      this.compressor.knee.value = 10;
      this.compressor.ratio.value = 4;
      this.compressor.attack.value = 0.015;
      this.compressor.release.value = 0.25;

      this.compMakeup = ctx.createGain();
      this.compMakeup.gain.value = 1.0;

      // 2b. The parametric equaliser: its biquads in a row, after the 1073 and before the compressor
      this.peqBands = [];
      var eqTail = this.eqOutput;
      for (var band = 0; band < defaultPeq().bands.length; band++) {
        var filter = ctx.createBiquadFilter();
        filter.type = 'peaking';
        filter.frequency.value = 1000;
        filter.Q.value = 1;
        filter.gain.value = 0;
        eqTail.connect(filter);
        eqTail = filter;
        this.peqBands.push(filter);
      }

      this.eqWebGain = ctx.createGain();
      this.eqWebGain.gain.value = 1.0;
      var eqSum = ctx.createGain();
      eqTail.connect(this.eqWebGain);
      this.eqWebGain.connect(eqSum);
      this.eqSum = eqSum;
      eqTail = eqSum;

      // 1b. DS-201 Noise Suppressor & Gate (Web Audio fallback; wired before eqHP only when active in WEBAUDIO mode)
      this.gateIn = ctx.createGain();
      this.gateIn.gain.value = 1.0;
      this.gateHumHP = ctx.createBiquadFilter();
      this.gateHumHP.type = 'peaking';
      this.gateHumHP.frequency.value = 55;
      this.gateHumHP.Q.value = 0.707;
      this.gateHumHP.gain.value = 0;

      this.gateHissShelf = ctx.createBiquadFilter();
      this.gateHissShelf.type = 'highshelf';
      this.gateHissShelf.frequency.value = 3200;
      this.gateHissShelf.gain.value = 0;

      var gateDnTap = ctx.createBiquadFilter();
      gateDnTap.type = 'highpass';
      gateDnTap.frequency.value = 2400;
      gateDnTap.Q.value = 0.707;
      var gateDnSum = ctx.createGain();
      gateDnSum.gain.value = 1.0;
      gateDnSum.channelCount = 1;
      gateDnSum.channelCountMode = 'explicit';
      var gateDnRect = ctx.createWaveShaper();
      gateDnRect.curve = makeRectifierCurve();
      var gateDnEnv = ctx.createBiquadFilter();
      gateDnEnv.type = 'lowpass';
      gateDnEnv.frequency.value = 26;
      gateDnEnv.Q.value = -6.02;
      this.gateDnCurve = ctx.createWaveShaper();
      this.gateDnCurve.curve = makeDenoiseLiftCurve(-48, 0);
      this.gateDnCurveKey = '-48|0';
      this.gateDnMaxCutDb = 0;
      this.gateDnModGain = ctx.createGain();
      this.gateDnModGain.gain.value = 0.0;
      this.gateDnAnalyser = ctx.createAnalyser();
      this.gateDnAnalyser.fftSize = 256;

      gateDnTap.connect(gateDnSum);
      gateDnSum.connect(gateDnRect);
      gateDnRect.connect(gateDnEnv);
      gateDnEnv.connect(this.gateDnCurve);
      this.gateDnCurve.connect(this.gateDnModGain);
      this.gateDnModGain.connect(this.gateHissShelf.gain);
      this.gateDnModGain.connect(this.gateDnAnalyser);

      this.gateScHP = ctx.createBiquadFilter();
      this.gateScHP.type = 'highpass';
      this.gateScHP.frequency.value = 80;
      this.gateScHP.Q.value = 0.707;
      this.gateScLP = ctx.createBiquadFilter();
      this.gateScLP.type = 'lowpass';
      this.gateScLP.frequency.value = 12000;
      this.gateScLP.Q.value = 0.707;
      var gateScSum = ctx.createGain();
      gateScSum.gain.value = 1.0;
      gateScSum.channelCount = 1;
      gateScSum.channelCountMode = 'explicit';
      var gateScRect = ctx.createWaveShaper();
      gateScRect.curve = makeRectifierCurve();
      this.gateScEnv = ctx.createBiquadFilter();
      this.gateScEnv.type = 'lowpass';
      this.gateScEnv.frequency.value = 14;
      this.gateScEnv.Q.value = -6.02;
      this.gateScCurve = ctx.createWaveShaper();
      this.gateScCurve.curve = makeGateCurve('expander', -42, -24, 3, 4);
      this.gateCurveKey = 'expander|-42|-24|3|4';
      this.gateScModGain = ctx.createGain();
      this.gateScModGain.gain.value = 0.0;
      this.gateGrAnalyser = ctx.createAnalyser();
      this.gateGrAnalyser.fftSize = 256;

      this.gateVca = ctx.createGain();
      this.gateVca.gain.value = 1.0;
      this.gateProgGain = ctx.createGain();
      this.gateProgGain.gain.value = 1.0;
      this.gateListenGain = ctx.createGain();
      this.gateListenGain.gain.value = 0.0;
      this.gateOut = ctx.createGain();
      this.gateOut.gain.value = 1.0;
      this.gateUsingWasm = false;
      this.gateWasmGrDb = 0;
      this.gateWasmDenoiseDb = 0;
      this.gateWasmState = 2;

      this.gateIn.connect(this.gateHumHP);
      this.gateHumHP.connect(gateDnTap);
      this.gateHumHP.connect(this.gateHissShelf);
      this.gateHissShelf.connect(this.gateScHP);
      this.gateScHP.connect(this.gateScLP);
      this.gateScLP.connect(gateScSum);
      gateScSum.connect(gateScRect);
      gateScRect.connect(this.gateScEnv);
      this.gateScEnv.connect(this.gateScCurve);
      this.gateScCurve.connect(this.gateScModGain);
      this.gateScModGain.connect(this.gateVca.gain);
      this.gateScModGain.connect(this.gateGrAnalyser);
      this.gateHissShelf.connect(this.gateVca);
      this.gateVca.connect(this.gateProgGain);
      this.gateProgGain.connect(this.gateOut);
      this.gateScLP.connect(this.gateListenGain);
      this.gateListenGain.connect(this.gateOut);

      // Unified Rust WASM strip bypass/wet gain (routes inputGain -> stripWasmNode -> limitSum or reverbSum)
      this.stripWasmWetGain = ctx.createGain();
      this.stripWasmWetGain.gain.value = 0.0;
      this.stripWasmNode = null;
      this.stripWasmLoading = null;
      this.stripWasmFailed = false;
      this.stripUsingWasm = false;
      this.stripRunLimiter = false;

      // The compressor looks ahead, so what it puts out is behind what goes in by the frames of 6 ms.
      // The dry signal waits the same, or a blend of the two (MIX) combs the sound.
      this.compDryDelay = ctx.createDelay(0.05);
      this.compDryDelay.delayTime.value = Math.floor(0.006 * ctx.sampleRate) / ctx.sampleRate;
      eqTail.connect(this.compDryDelay);
      this.compDryDelay.connect(this.compDryGain);
      this.compressor.connect(this.compMakeup);
      this.compMakeup.connect(this.compWetGain);

      this.compDryGain.gain.value = 1.0;
      this.compWetGain.gain.value = 0.0;
      this.compWasmGr = 0;
      this.compUsingWasm = false;

      var compSum = ctx.createGain();
      this.compDryGain.connect(compSum);
      this.compInSrc = eqTail;
      this.compSum = compSum;

      // 3b. 501 Chorus Echo (BBD Stereo Chorus, 4-Head Tape Echo + S on S, 3-Spring Tank)
      // Wet sub-paths and the tape feedback cycle start disconnected so idle modules cost zero audio-thread CPU.
      this.echoUnitDry = ctx.createGain();
      this.echoUnitWet = ctx.createGain();
      this.echoUnitDry.gain.value = 1.0;
      this.echoUnitWet.gain.value = 0.0;
      this.echoWasmLevelDb = -60;
      this.echoUsingWasm = false;

      this.echoDirectGain = ctx.createGain();
      this.echoDirectGain.gain.value = 1.0;

      this.echoAnalyser = ctx.createAnalyser();
      this.echoAnalyser.fftSize = 256;

      // Sub-unit A: Classic 501 dual-phase BBD stereo chorus
      this.echoChorusSend = ctx.createGain();
      this.echoChorusSend.gain.value = 0.0;
      var chorusHP = ctx.createBiquadFilter();
      chorusHP.type = 'highpass'; chorusHP.frequency.value = 120; chorusHP.Q.value = 0.707;
      var chorusLP = ctx.createBiquadFilter();
      chorusLP.type = 'lowpass'; chorusLP.frequency.value = 6500; chorusLP.Q.value = 0.707;
      var chorusSplit = ctx.createChannelSplitter(2);
      var chorusMerger = ctx.createChannelMerger(2);
      this.echoChorusDelayL = ctx.createDelay(0.05);
      this.echoChorusDelayR = ctx.createDelay(0.05);
      this.echoChorusDelayL.delayTime.value = 0.0075;
      this.echoChorusDelayR.delayTime.value = 0.0089;
      this.echoChorusLfo1 = ctx.createOscillator();
      this.echoChorusLfo1.type = 'sine';
      this.echoChorusLfo1.frequency.value = 0.58;
      this.echoChorusLfo2 = ctx.createOscillator();
      this.echoChorusLfo2.type = 'sine';
      this.echoChorusLfo2.frequency.value = 0.23;
      this.echoChorusDepthL = ctx.createGain();
      this.echoChorusDepthR = ctx.createGain();
      this.echoChorusDepthL.gain.value = 0.0020;
      this.echoChorusDepthR.gain.value = -0.0020;
      var chorusDriftL = ctx.createGain(); chorusDriftL.gain.value = 0.00045;
      var chorusDriftR = ctx.createGain(); chorusDriftR.gain.value = 0.00045;
      this.echoChorusLfo1.connect(this.echoChorusDepthL);
      this.echoChorusLfo1.connect(this.echoChorusDepthR);
      this.echoChorusDepthL.connect(this.echoChorusDelayL.delayTime);
      this.echoChorusDepthR.connect(this.echoChorusDelayR.delayTime);
      this.echoChorusLfo2.connect(chorusDriftL);
      this.echoChorusLfo2.connect(chorusDriftR);
      chorusDriftL.connect(this.echoChorusDelayL.delayTime);
      chorusDriftR.connect(this.echoChorusDelayR.delayTime);
      try { this.echoChorusLfo1.start(); this.echoChorusLfo2.start(); } catch (e) {}

      this.echoChorusReturn = ctx.createGain();
      this.echoChorusReturn.gain.value = 0.0;
      this.echoChorusSend.connect(chorusHP);
      chorusHP.connect(chorusLP);
      chorusLP.connect(chorusSplit);
      chorusSplit.connect(this.echoChorusDelayL, 0);
      chorusSplit.connect(this.echoChorusDelayR, 1);
      this.echoChorusDelayL.connect(chorusMerger, 0, 0);
      this.echoChorusDelayR.connect(chorusMerger, 0, 1);
      chorusMerger.connect(this.echoChorusReturn);

      // Sub-unit B: 4-Head Tape Echo + Sound-on-Sound with tape saturation & capstan wow/flutter
      this.echoTapeSend = ctx.createGain();
      this.echoTapeSend.gain.value = 0.0;
      var tapeIn = ctx.createGain();
      var tapeDrive = ctx.createGain();
      tapeDrive.gain.value = 1.15;
      this.echoTapeShaper = ctx.createWaveShaper();
      this.echoTapeShaper.curve = null;
      this.echoTapeShaper.oversample = '2x';
      var tapeHP = ctx.createBiquadFilter();
      tapeHP.type = 'highpass'; tapeHP.frequency.value = 135; tapeHP.Q.value = 0.707;
      var tapeLP = ctx.createBiquadFilter();
      tapeLP.type = 'lowpass'; tapeLP.frequency.value = 4600; tapeLP.Q.value = 0.707;
      var tapeBus = ctx.createGain();

      this.echoTapeSend.connect(tapeIn);
      tapeIn.connect(tapeDrive);
      tapeDrive.connect(this.echoTapeShaper);
      this.echoTapeShaper.connect(tapeHP);
      tapeHP.connect(tapeLP);
      tapeLP.connect(tapeBus);

      this.echoHead1 = ctx.createDelay(2.0);
      this.echoHead2 = ctx.createDelay(2.0);
      this.echoHead3 = ctx.createDelay(2.0);
      this.echoHead4 = ctx.createDelay(2.0);
      this.echoHead1.delayTime.value = 0.116;
      this.echoHead2.delayTime.value = 0.232;
      this.echoHead3.delayTime.value = 0.348;
      this.echoHead4.delayTime.value = 1.055;

      this.echoWowLfo = ctx.createOscillator();
      this.echoWowLfo.type = 'sine';
      this.echoWowLfo.frequency.value = 0.65;
      var wowGain = ctx.createGain();
      wowGain.gain.value = 0.00045;
      this.echoFlutterLfo = ctx.createOscillator();
      this.echoFlutterLfo.type = 'sine';
      this.echoFlutterLfo.frequency.value = 4.3;
      var flutterGain = ctx.createGain();
      flutterGain.gain.value = 0.00012;
      this.echoWowLfo.connect(wowGain);
      this.echoFlutterLfo.connect(flutterGain);
      [this.echoHead1, this.echoHead2, this.echoHead3, this.echoHead4].forEach(function (hd) {
        wowGain.connect(hd.delayTime);
        flutterGain.connect(hd.delayTime);
      });
      try { this.echoWowLfo.start(); this.echoFlutterLfo.start(); } catch (e) {}

      this.echoHead1Gain = ctx.createGain(); this.echoHead1Gain.gain.value = 1.0;
      this.echoHead2Gain = ctx.createGain(); this.echoHead2Gain.gain.value = 0.0;
      this.echoHead3Gain = ctx.createGain(); this.echoHead3Gain.gain.value = 0.0;
      this.echoHead4Gain = ctx.createGain(); this.echoHead4Gain.gain.value = 0.0;
      var headMix = ctx.createGain();

      tapeBus.connect(this.echoHead1); this.echoHead1.connect(this.echoHead1Gain); this.echoHead1Gain.connect(headMix);
      tapeBus.connect(this.echoHead2); this.echoHead2.connect(this.echoHead2Gain); this.echoHead2Gain.connect(headMix);
      tapeBus.connect(this.echoHead3); this.echoHead3.connect(this.echoHead3Gain); this.echoHead3Gain.connect(headMix);
      tapeBus.connect(this.echoHead4); this.echoHead4.connect(this.echoHead4Gain); this.echoHead4Gain.connect(headMix);

      this.echoFeedbackHP = ctx.createBiquadFilter();
      this.echoFeedbackHP.type = 'highpass'; this.echoFeedbackHP.frequency.value = 160; this.echoFeedbackHP.Q.value = 0.707;
      this.echoFeedbackLP = ctx.createBiquadFilter();
      this.echoFeedbackLP.type = 'lowpass'; this.echoFeedbackLP.frequency.value = 3800; this.echoFeedbackLP.Q.value = 0.707;
      this.echoFeedbackGain = ctx.createGain();
      this.echoFeedbackGain.gain.value = 0.0;
      headMix.connect(this.echoFeedbackHP);
      this.echoFeedbackHP.connect(this.echoFeedbackLP);
      this.echoFeedbackLP.connect(this.echoFeedbackGain);
      this.echoTapeIn = tapeIn;

      this.echoWetGain = ctx.createGain();
      this.echoWetGain.gain.value = 0.0;
      headMix.connect(this.echoWetGain);

      // Sub-unit C: 3-Spring Tank Reverb (loaded lazily on first activation)
      this.echoSpringSend = ctx.createGain();
      this.echoSpringSend.gain.value = 0.0;
      this.echoSpringConvolver = ctx.createConvolver();
      this.echoSpringConvolver.normalize = false;
      this.echoSpringReady = false;
      this.echoSpringReturn = ctx.createGain();
      this.echoSpringReturn.gain.value = 0.0;
      this.echoSpringSend.connect(this.echoSpringConvolver);
      this.echoSpringConvolver.connect(this.echoSpringReturn);

      // Shared wet return Tone stack (Bass @ 180 Hz, Treble @ 3.5 kHz) + Direct signal
      var echoToneIn = ctx.createGain();
      this.echoToneIn = echoToneIn;
      this.echoToneBass = ctx.createBiquadFilter();
      this.echoToneBass.type = 'lowshelf'; this.echoToneBass.frequency.value = 180; this.echoToneBass.gain.value = 0;
      this.echoToneTreble = ctx.createBiquadFilter();
      this.echoToneTreble.type = 'highshelf'; this.echoToneTreble.frequency.value = 3500; this.echoToneTreble.gain.value = 0;
      echoToneIn.connect(this.echoToneBass);
      this.echoToneBass.connect(this.echoToneTreble);
      this.echoToneTreble.connect(this.echoUnitWet);

      this.echoDirectGain.connect(this.echoUnitWet);

      compSum.connect(this.echoUnitDry);
      var echoSum = ctx.createGain();
      this.echoUnitDry.connect(echoSum);
      this.echoInSrc = compSum;
      this.echoSum = echoSum;

      // 4. Vintage Stereo Imager & Spatial Processor stage
      this.imagerDryGain = ctx.createGain();
      this.imagerWetGain = ctx.createGain();
      this.imagerDryGain.gain.value = 1.0;
      this.imagerWetGain.gain.value = 0.0;

      // M/S Matrix
      this.imagerSplitter = ctx.createChannelSplitter(2);

      // Mid bus
      var lToM = ctx.createGain(); lToM.gain.value = 0.5;
      var rToM = ctx.createGain(); rToM.gain.value = 0.5;
      this.imagerMidBus = ctx.createGain();
      this.imagerBassFilter = ctx.createBiquadFilter();
      this.imagerBassFilter.type = 'lowshelf';
      this.imagerBassFilter.frequency.value = 85;
      this.imagerBassFilter.gain.value = 0;

      // Side bus
      var lToS = ctx.createGain(); lToS.gain.value = 0.5;
      var rToS = ctx.createGain(); rToS.gain.value = -0.5;
      this.imagerSideBus = ctx.createGain();

      // Side filtering & spatial processing
      this.imagerSideHP = ctx.createBiquadFilter();
      this.imagerSideHP.type = 'highpass';
      this.imagerSideHP.frequency.value = 90; // mono bass anchor
      this.imagerSideHP.Q.value = 0.707;

      this.imagerRangeFilter = ctx.createBiquadFilter();
      this.imagerRangeFilter.type = 'highpass';
      this.imagerRangeFilter.frequency.value = 800;
      this.imagerRangeFilter.Q.value = 0.707;

      this.imagerStageFilter = ctx.createBiquadFilter();
      this.imagerStageFilter.type = 'allpass';
      this.imagerStageFilter.frequency.value = 1200;

      this.imagerWidthGain = ctx.createGain();
      this.imagerWidthGain.gain.value = 1.0;

      // Tube Harmonics saturation
      this.imagerHarmonicsDrive = ctx.createGain();
      this.imagerHarmonicsDrive.gain.value = 1.0;
      this.imagerShaper = ctx.createWaveShaper();
      this.imagerShaper.oversample = '4x';
      this.imagerShaper.curve = null;
      this.imagerShaperIn = ctx.createGain();
      this.imagerShaperIn.gain.value = 1 / SHAPER_SPAN;
      this.imagerShaperOut = ctx.createGain();
      this.imagerShaperOut.gain.value = SHAPER_SPAN;

      // M/S reconstruction
      var midToL = ctx.createGain(); midToL.gain.value = 1.0;
      var midToR = ctx.createGain(); midToR.gain.value = 1.0;
      var sideToL = ctx.createGain(); sideToL.gain.value = 1.0;
      var sideToR = ctx.createGain(); sideToR.gain.value = -1.0;
      this.imagerMerger = ctx.createChannelMerger(2);

      // Connect M/S network
      this.imagerSplitter.connect(lToM, 0);
      this.imagerSplitter.connect(rToM, 1);
      lToM.connect(this.imagerMidBus);
      rToM.connect(this.imagerMidBus);
      this.imagerMidBus.connect(this.imagerBassFilter);

      this.imagerSplitter.connect(lToS, 0);
      this.imagerSplitter.connect(rToS, 1);
      lToS.connect(this.imagerSideBus);
      rToS.connect(this.imagerSideBus);
      this.imagerSideBus.connect(this.imagerSideHP);
      this.imagerSideHP.connect(this.imagerRangeFilter);
      this.imagerRangeFilter.connect(this.imagerStageFilter);
      this.imagerStageFilter.connect(this.imagerWidthGain);

      // Reconstruct to stereo
      this.imagerBassFilter.connect(midToL);
      this.imagerBassFilter.connect(midToR);
      this.imagerWidthGain.connect(sideToL);
      this.imagerWidthGain.connect(sideToR);

      midToL.connect(this.imagerMerger, 0, 0);
      sideToL.connect(this.imagerMerger, 0, 0);
      midToR.connect(this.imagerMerger, 0, 1);
      sideToR.connect(this.imagerMerger, 0, 1);

      // Harmonics post-merger
      this.imagerMerger.connect(this.imagerHarmonicsDrive);
      this.imagerHarmonicsDrive.connect(this.imagerShaperIn);
      this.imagerShaperIn.connect(this.imagerShaper);
      this.imagerShaper.connect(this.imagerShaperOut);
      this.imagerShaperOut.connect(this.imagerWetGain);

      // Route echoSum into imager (wet M/S branch connected only while Imager is IN)
      echoSum.connect(this.imagerDryGain);
      var imagerSum = ctx.createGain();
      this.imagerDryGain.connect(imagerSum);
      this.imagerInSrc = echoSum;
      this.imagerSum = imagerSum;

      // 4a. 480L Mastering Reverb (Fed by imagerSum, feeds Space and Limiter)
      // Dry path is a pure unity/gain bus with zero filters and zero latency (sample-accurate linear-phase blend).
      this.reverbDryGain = ctx.createGain();
      this.reverbWetGain = ctx.createGain();
      this.reverbSendGain = ctx.createGain();
      this.reverbDryGain.gain.value = 1.0;
      this.reverbWetGain.gain.value = 0.0;
      this.reverbSendGain.gain.value = 0.0;
      this.reverbWasmDuckDb = 0;
      this.reverbUsingWasm = false;

      // Mid/Side Input Matrix
      var revInSplit = ctx.createChannelSplitter(2);
      var revInLtoM = ctx.createGain(); revInLtoM.gain.value = 0.5;
      var revInRtoM = ctx.createGain(); revInRtoM.gain.value = 0.5;
      var revInLtoS = ctx.createGain(); revInLtoS.gain.value = 0.5;
      var revInRtoS = ctx.createGain(); revInRtoS.gain.value = -0.5;
      this.reverbInMidGain = ctx.createGain(); this.reverbInMidGain.gain.value = 1.0;
      this.reverbInSideGain = ctx.createGain(); this.reverbInSideGain.gain.value = 1.0;
      var revInSideInv = ctx.createGain(); revInSideInv.gain.value = -1.0;
      var revInMerger = ctx.createChannelMerger(2);

      this.reverbSendGain.connect(revInSplit);
      revInSplit.connect(revInLtoM, 0); revInSplit.connect(revInRtoM, 1);
      revInLtoM.connect(this.reverbInMidGain); revInRtoM.connect(this.reverbInMidGain);
      revInSplit.connect(revInLtoS, 0); revInSplit.connect(revInRtoS, 1);
      revInLtoS.connect(this.reverbInSideGain); revInRtoS.connect(this.reverbInSideGain);
      this.reverbInMidGain.connect(revInMerger, 0, 0);
      this.reverbInMidGain.connect(revInMerger, 0, 1);
      this.reverbInSideGain.connect(revInMerger, 0, 0);
      this.reverbInSideGain.connect(revInSideInv);
      revInSideInv.connect(revInMerger, 0, 1);

      // Pre-Reverb Wet EQ (switchable 12 / 24 dB/oct HPF & LPF)
      function makeFlatBiquad(freq) {
        var f = ctx.createBiquadFilter();
        f.type = 'peaking'; f.frequency.value = freq; f.Q.value = 1; f.gain.value = 0;
        return f;
      }
      this.reverbPreHP1 = makeFlatBiquad(120);
      this.reverbPreHP2 = makeFlatBiquad(120);
      this.reverbPreLP1 = makeFlatBiquad(12000);
      this.reverbPreLP2 = makeFlatBiquad(12000);
      revInMerger.connect(this.reverbPreHP1);
      this.reverbPreHP1.connect(this.reverbPreHP2);
      this.reverbPreHP2.connect(this.reverbPreLP1);
      this.reverbPreLP1.connect(this.reverbPreLP2);

      // Pre-Delay & 480L Modulated Figure-8 Tank Convolver
      this.reverbPreDelay = ctx.createDelay(0.3);
      this.reverbPreDelay.delayTime.value = 0.028;
      this.reverbConvolver = ctx.createConvolver();
      this.reverbConvolver.normalize = false;
      this.reverbIrKey = null;
      this.reverbIrTimer = null;
      this.reverbPreLP2.connect(this.reverbPreDelay);
      this.reverbPreDelay.connect(this.reverbConvolver);

      // Real-time Spin & Wander stereo wet-return micro-modulation
      var revModSplit = ctx.createChannelSplitter(2);
      var revModMerger = ctx.createChannelMerger(2);
      this.reverbModDelayL = ctx.createDelay(0.03);
      this.reverbModDelayR = ctx.createDelay(0.03);
      this.reverbModDelayL.delayTime.value = 0.003;
      this.reverbModDelayR.delayTime.value = 0.003;
      this.reverbConvolver.connect(revModSplit);
      revModSplit.connect(this.reverbModDelayL, 0);
      revModSplit.connect(this.reverbModDelayR, 1);
      this.reverbModDelayL.connect(revModMerger, 0, 0);
      this.reverbModDelayR.connect(revModMerger, 0, 1);

      if (ctx.createOscillator) {
        this.reverbLfoL = ctx.createOscillator();
        this.reverbLfoR = ctx.createOscillator();
        this.reverbLfoL.type = 'sine';
        this.reverbLfoR.type = 'sine';
        this.reverbLfoL.frequency.value = 0.61;
        this.reverbLfoR.frequency.value = 0.78;
        this.reverbLfoDepthL = ctx.createGain();
        this.reverbLfoDepthR = ctx.createGain();
        this.reverbLfoDepthL.gain.value = 0;
        this.reverbLfoDepthR.gain.value = 0;
        this.reverbLfoL.connect(this.reverbLfoDepthL);
        this.reverbLfoR.connect(this.reverbLfoDepthR);
        this.reverbLfoDepthL.connect(this.reverbModDelayL.delayTime);
        this.reverbLfoDepthR.connect(this.reverbModDelayR.delayTime);
        this.reverbLfoL.start(0);
        this.reverbLfoR.start(0);
      }

      // Dynamic Wet Ducker (sample-accurate sidechain from dry imagerSum via rectifier + critically-damped envelope + transfer curve)
      this.reverbDuckVca = ctx.createGain();
      this.reverbDuckVca.gain.value = 1.0;
      revModMerger.connect(this.reverbDuckVca);

      var revScSum = ctx.createGain();
      revScSum.gain.value = 1.0;
      revScSum.channelCount = 1;
      revScSum.channelCountMode = 'explicit';
      this.reverbScRect = ctx.createWaveShaper();
      this.reverbScRect.curve = makeRectifierCurve();
      this.reverbScEnv = ctx.createBiquadFilter();
      this.reverbScEnv.type = 'lowpass';
      this.reverbScEnv.frequency.value = 12;
      this.reverbScEnv.Q.value = -6.02;  // linear Q = 0.5 (critically damped: zero overshoot/ringing)
      this.reverbScCurve = ctx.createWaveShaper();
      this.reverbScCurve.curve = makeDuckCurve(-24, 0);
      this.reverbDuckKey = '-24|0';
      this.reverbScGate = ctx.createGain();
      this.reverbScGate.gain.value = 0.0;
      this.reverbDuckAnalyser = ctx.createAnalyser();
      this.reverbDuckAnalyser.fftSize = 256;

      revScSum.connect(this.reverbScRect);
      this.reverbScRect.connect(this.reverbScEnv);
      this.reverbScEnv.connect(this.reverbScCurve);
      this.reverbScCurve.connect(this.reverbScGate);
      this.reverbScGate.connect(this.reverbDuckVca.gain);
      this.reverbScGate.connect(this.reverbDuckAnalyser);
      this.reverbScSum = revScSum;

      // Wet Output Mid/Side Matrix, Stereo Width (0-150%), & 24 dB/oct Mono-Maker (Mono Below X Hz)
      var revOutSplit = ctx.createChannelSplitter(2);
      var revOutLtoM = ctx.createGain(); revOutLtoM.gain.value = 0.5;
      var revOutRtoM = ctx.createGain(); revOutRtoM.gain.value = 0.5;
      var revOutLtoS = ctx.createGain(); revOutLtoS.gain.value = 0.5;
      var revOutRtoS = ctx.createGain(); revOutRtoS.gain.value = -0.5;
      this.reverbOutMidGain = ctx.createGain(); this.reverbOutMidGain.gain.value = 1.0;
      this.reverbMono1 = makeFlatBiquad(120);
      this.reverbMono2 = makeFlatBiquad(120);
      this.reverbOutSideGain = ctx.createGain(); this.reverbOutSideGain.gain.value = 1.0;
      var revOutSideInv = ctx.createGain(); revOutSideInv.gain.value = -1.0;
      var revOutMerger = ctx.createChannelMerger(2);

      this.reverbDuckVca.connect(revOutSplit);
      revOutSplit.connect(revOutLtoM, 0); revOutSplit.connect(revOutRtoM, 1);
      revOutLtoM.connect(this.reverbOutMidGain); revOutRtoM.connect(this.reverbOutMidGain);
      revOutSplit.connect(revOutLtoS, 0); revOutSplit.connect(revOutRtoS, 1);
      revOutLtoS.connect(this.reverbMono1); revOutRtoS.connect(this.reverbMono1);
      this.reverbMono1.connect(this.reverbMono2);
      this.reverbMono2.connect(this.reverbOutSideGain);
      this.reverbOutMidGain.connect(revOutMerger, 0, 0);
      this.reverbOutMidGain.connect(revOutMerger, 0, 1);
      this.reverbOutSideGain.connect(revOutMerger, 0, 0);
      this.reverbOutSideGain.connect(revOutSideInv);
      revOutSideInv.connect(revOutMerger, 0, 1);

      this.reverbOutputTrim = ctx.createGain();
      this.reverbOutputTrim.gain.value = 1.0;
      revOutMerger.connect(this.reverbOutputTrim);
      this.reverbOutputTrim.connect(this.reverbWetGain);

      imagerSum.connect(this.reverbDryGain);
      var reverbSum = ctx.createGain();
      this.reverbDryGain.connect(reverbSum);
      this.reverbInSrc = imagerSum;
      this.reverbSum = reverbSum;

      // 5. Master Limiter & Tube Warmth stage (Fed by spaceSum)
      this.limitDrive = ctx.createGain();
      this.limitDrive.gain.value = 1.0;

      this.limitShaper = ctx.createWaveShaper();
      this.limitShaper.oversample = '4x';
      this.limitShaper.curve = null;
      this.limitShaperIn = ctx.createGain();
      this.limitShaperIn.gain.value = 1 / SHAPER_SPAN;
      this.limitShaperOut = ctx.createGain();
      this.limitShaperOut.gain.value = SHAPER_SPAN;

      this.limiter = ctx.createDynamicsCompressor();
      this.limiter.threshold.value = -0.5;
      this.limiter.knee.value = 0.0;
      this.limiter.ratio.value = 20.0;
      this.limiter.attack.value = 0.001;
      this.limiter.release.value = 0.08;

      // What the limiter lets past full scale, a fraction of a decibel on a hard-driven peak, stops
      // here, so that the ceiling after it is the most the rack puts out.
      this.limitGuard = ctx.createWaveShaper();
      this.limitGuard.curve = makeGuardCurve();

      this.limitCeiling = ctx.createGain();
      this.limitCeiling.gain.value = Math.pow(10, -0.1 / 20); // -0.1 dB

      // Out means out: the limiter has a dry path of its own, like the other two
      this.limitDryGain = ctx.createGain();
      this.limitWetGain = ctx.createGain();
      this.limitWasmWetGain = ctx.createGain();
      this.limitDryGain.gain.value = 1.0;
      this.limitWetGain.gain.value = 0.0;
      this.limitWasmWetGain.gain.value = 0.0;
      this.limitWasmNode = null;
      this.limitWasmLoading = null;
      this.limitWasmFailed = false;
      this.limitWasmLatency = WasmDsp.expectedLatencySamples(ctx.sampleRate);
      this.limitUsingWasm = false;
      this.wasmMeters = { gr: 0, tpL: -120, tpR: -120, lufsM: -120, lufsS: -120, lufsI: -120 };
      this._lastAppliedSettings = null;
      var limitSum = ctx.createGain();

      // 4b. Space: four HRTF panners (a front pair from left and right, a rear pair from the side signal) and a room,
      // with a dry path of its own like the other modules.
      this.spaceDryGain = ctx.createGain();
      this.spaceWetGain = ctx.createGain();
      this.spaceDryGain.gain.value = 1.0;
      this.spaceWetGain.gain.value = 0.0;
      var spaceSplit = ctx.createChannelSplitter(2);
      var spaceBus = ctx.createGain();
      function panner() {
        var p = ctx.createPanner();
        p.panningModel = 'HRTF';
        p.distanceModel = 'inverse';
        p.refDistance = 1;
        p.rolloffFactor = 0;          // the angle places it; the distance does not turn it down
        p.channelCount = 1;
        p.channelCountMode = 'explicit';
        p.connect(spaceBus);
        return p;
      }
      this.spaceFront = [panner(), panner()];
      spaceSplit.connect(this.spaceFront[0], 0);
      spaceSplit.connect(this.spaceFront[1], 1);
      // what plays from behind (makeRearFeeds), to the rear pair
      this.spaceRearFeeds = makeRearFeeds(ctx, spaceSplit);
      this.spaceRear = [panner(), panner()];
      this.spaceRearFeeds.feeds[0].connect(this.spaceRear[0]);
      this.spaceRearFeeds.feeds[1].connect(this.spaceRear[1]);
      // the room, over the whole (impulse loaded and wired only while 3D Space is active)
      var room = ctx.createConvolver();
      room.normalize = false;      // the impulse is scaled already (makeRoomImpulse)
      this.spaceRoom = room;
      this.spaceRoomReady = false;
      this.spaceRoomGain = ctx.createGain();
      this.spaceRoomGain.gain.value = 0;
      this.spaceOutput = ctx.createGain();
      this.spaceOutput.gain.value = 1.0;
      // What the two front speakers share (most of a mix) reaches each ear from both and adds up, as it does from real
      // speakers: about 6 dB more on a finished take, less the wider they stand.  It is taken off again here, so Space
      // keeps the take's loudness and its peaks where they were, and the room is set against the music as heard.
      this.spacePanGain = ctx.createGain();
      this.spacePanGain.gain.value = 1.0;
      room.connect(this.spaceRoomGain);
      this.spaceRoomGain.connect(this.spaceOutput);
      this.spaceTone = makeToneBands(ctx);
      spaceBus.connect(this.spacePanGain);
      this.spacePanGain.connect(this.spaceTone[0]);
      this.spaceTone[this.spaceTone.length - 1].connect(this.spaceOutput);
      this.spaceOutput.connect(this.spaceWetGain);
      reverbSum.connect(this.spaceDryGain);
      var spaceSum = ctx.createGain();
      this.spaceDryGain.connect(spaceSum);
      this.spaceInSrc = reverbSum;
      this.spaceSplit = spaceSplit;
      this.spaceSum = spaceSum;

      spaceSum.connect(this.limitDryGain);
      // Drive, then the tube stage when it is in, then the limiter: an over reaches the limiter whole.
      this.limitDrive.connect(this.limitShaperIn);
      this.limitShaperIn.connect(this.limitShaper);
      this.limitShaper.connect(this.limitShaperOut);
      this.limitShaperOut.connect(this.limiter);
      this.limiter.connect(this.limitGuard);
      this.limitGuard.connect(this.limitCeiling);
      this.limitCeiling.connect(this.limitWetGain);
      this.limitDryGain.connect(limitSum);
      this.limitInSrc = spaceSum;
      this.limitSum = limitSum;

      // 6. Master Output / Bypass Routing
      this.masterDryGain = ctx.createGain();
      this.masterWetGain = ctx.createGain();
      this.masterDryGain.gain.value = 1.0;
      this.masterWetGain.gain.value = 0.0;

      this.analyser = ctx.createAnalyser();
      this.analyser.fftSize = 256;
      // What is heard, finely enough to draw behind the equaliser's curve: it only listens
      this.spectrum = ctx.createAnalyser();
      this.spectrum.fftSize = 4096;
      this.spectrum.smoothingTimeConstant = 0.82;

      this.sourceToChain = ctx.createGain();
      this.sourceToChain.gain.value = 1.0;
      this.stemBus = ctx.createGain();
      this.stemBus.gain.value = 0.0;
      this.stemNodes = {};
      this.stemTone = makeToneBands(ctx);
      source.connect(this.sourceToChain);
      this.stemBus.connect(this.stemTone[0]);
      this.stemTone[this.stemTone.length - 1].connect(this.inputGain);
      source.connect(this.masterDryGain);

      limitSum.connect(this.masterWetGain);

      this.masterDryGain.connect(this.analyser);
      this.analyser.connect(destination);
      this.analyser.connect(this.spectrum);

      this._wired = { eqInDirect: true, eqWeb: true };
      this._wantWired = { eqInDirect: true, eqWeb: true };
      this._unwireTimers = {};

      this.isVocalSubchain = Boolean(this.isVocalSubchain);
      this.vocalChain = null;
      this.vocalIn = null;
      this.vocalGain = null;
      this.backingIn = null;
      this.backingGain = null;
      this.vocalMatchGain = null;
      this.vocalBusGain = null;
      this.vocalReady = false;
      this.vocalSolo = false;
      this.vocalMatchDb = 0;
    },

    makeTubeCurve: function () {
      return makeTubeCurve();
    },

    ensureWasmStrip: function (settingsObj, offline, spActive) {
      if (this.stripWasmNode) { return Promise.resolve(this.stripWasmNode); }
      if (this.stripWasmFailed || !this.ctx || !WasmDsp.supported(this.ctx)) {
        return Promise.resolve(null);
      }
      if (this.stripWasmLoading) { return this.stripWasmLoading; }
      var self = this;
      var ctx = this.ctx;
      var useStems = Boolean(!this.isVocalSubchain && settingsObj && spaceOn(settingsObj) && settingsObj.space.source === 'stems' && this.stemsReady);
      var runLim = Boolean(!spActive && settingsObj && settingsObj.limit && settingsObj.limit.enabled !== false);
      var initP = buildStripWasmPayload(settingsObj, {
        isVocalSubchain: this.isVocalSubchain,
        useStems: useStems,
        runLimiter: runLim
      });

      this.stripWasmLoading = WasmDsp.ensureReady(ctx).then(function (ready) {
        self.stripWasmLoading = null;
        if (!ready || !ready.module || self.ctx !== ctx) {
          self.stripWasmFailed = true;
          return null;
        }
        try {
          var node = WasmDsp.createStripNode(ctx, ready.module, initP, Boolean(offline));
          node.connect(self.stripWasmWetGain);
          if (!offline && node.port) {
            node.port.onmessage = function (ev) {
              var msg = ev && ev.data;
              if (!msg) { return; }
              if (msg.type === 'meters') {
                if (self.stripRunLimiter) {
                  self.wasmMeters = {
                    gr: Number(msg.gr) || 0,
                    tpL: Number.isFinite(msg.tpL) ? msg.tpL : -120,
                    tpR: Number.isFinite(msg.tpR) ? msg.tpR : -120,
                    lufsM: Number.isFinite(msg.lufsM) ? msg.lufsM : -120,
                    lufsS: Number.isFinite(msg.lufsS) ? msg.lufsS : -120,
                    lufsI: Number.isFinite(msg.lufsI) ? msg.lufsI : -120
                  };
                }
                self.compWasmGr = Number(msg.compGr) || 0;
                self.echoWasmLevelDb = Number.isFinite(msg.echoDb) ? msg.echoDb : -60;
                self.reverbWasmDuckDb = Number(msg.revDuckDb) || 0;
                self.gateWasmGrDb = Number(msg.gateGr) || 0;
                self.gateWasmDenoiseDb = Number(msg.denoiseGr) || 0;
                self.gateWasmState = Number.isFinite(msg.gateState) ? msg.gateState : 2;
              } else if (msg.type === 'ready' && msg.latencySamples) {
                self.limitWasmLatency = msg.latencySamples;
              } else if (msg.type === 'error') {
                self.stripWasmFailed = true;
              }
            };
          }
          self.stripWasmNode = node;
          if (!offline && self._lastAppliedSettings) {
            self.applySettings(self._lastAppliedSettings);
          }
          return node;
        } catch (err) {
          self.stripWasmFailed = true;
          return null;
        }
      });
      return this.stripWasmLoading;
    },

    ensureWasmLimiter: function (limitCfg, offline) {
      if (this.limitWasmNode) { return Promise.resolve(this.limitWasmNode); }
      if (this.limitWasmFailed || !this.ctx || !WasmDsp.supported(this.ctx)) {
        return Promise.resolve(null);
      }
      if (this.limitWasmLoading) { return this.limitWasmLoading; }
      var self = this;
      var ctx = this.ctx;
      var initP = limitCfg ? {
        enabled: limitCfg.enabled !== false,
        drive: Number(limitCfg.drive) || 0,
        ceiling: limitCfg.ceiling !== undefined ? Number(limitCfg.ceiling) : -0.1,
        release: Number(limitCfg.release) || 0.08,
        warmth: Boolean(limitCfg.warmth)
      } : { enabled: false, drive: 0, ceiling: -0.1, release: 0.08, warmth: false };

      this.limitWasmLoading = WasmDsp.ensureReady(ctx).then(function (ready) {
        self.limitWasmLoading = null;
        if (!ready || !ready.module || self.ctx !== ctx) {
          self.limitWasmFailed = true;
          return null;
        }
        try {
          var node = WasmDsp.createLimiterNode(ctx, ready.module, initP, Boolean(offline));
          node.connect(self.limitWasmWetGain);
          if (!offline && node.port) {
            node.port.onmessage = function (ev) {
              var msg = ev && ev.data;
              if (!msg) { return; }
              if (msg.type === 'meters') {
                self.wasmMeters = {
                  gr: Number(msg.gr) || 0,
                  tpL: Number.isFinite(msg.tpL) ? msg.tpL : -120,
                  tpR: Number.isFinite(msg.tpR) ? msg.tpR : -120,
                  lufsM: Number.isFinite(msg.lufsM) ? msg.lufsM : -120,
                  lufsS: Number.isFinite(msg.lufsS) ? msg.lufsS : -120,
                  lufsI: Number.isFinite(msg.lufsI) ? msg.lufsI : -120
                };
              } else if (msg.type === 'ready' && msg.latencySamples) {
                self.limitWasmLatency = msg.latencySamples;
              } else if (msg.type === 'error') {
                self.limitWasmFailed = true;
              }
            };
          }
          self.limitWasmNode = node;
          if (!offline && self._lastAppliedSettings) {
            self.applySettings(self._lastAppliedSettings);
          }
          return node;
        } catch (err) {
          self.limitWasmFailed = true;
          return null;
        }
      });
      return this.limitWasmLoading;
    },

    resetWasmMeters: function () {
      this.wasmMeters = { gr: 0, tpL: -120, tpR: -120, lufsM: -120, lufsS: -120, lufsI: -120 };
      if (this.stripWasmNode && this.stripWasmNode.port) {
        try { this.stripWasmNode.port.postMessage({ type: 'resetMeters' }); } catch (e) {}
      }
      if (this.limitWasmNode && this.limitWasmNode.port) {
        try { this.limitWasmNode.port.postMessage({ type: 'resetMeters' }); } catch (e) {}
      }
      if (this.vocalChain && this.vocalChain.resetWasmMeters) {
        this.vocalChain.resetWasmMeters();
      }
    },

    /* A stem's place: its stereo input split to two HRTF panners, a trim, into the stem bus (which feeds the chain where
       the take would). */
    stemNode: function (name) {
      if (this.stemNodes[name]) { return this.stemNodes[name]; }
      var ctx = this.ctx, bus = this.stemBus;
      var node = { input: ctx.createGain(), trim: ctx.createGain(), pans: [] };
      var split = ctx.createChannelSplitter(2);
      node.input.connect(split);
      for (var side = 0; side < 2; side++) {
        var p = ctx.createPanner();
        p.panningModel = 'HRTF'; p.distanceModel = 'inverse'; p.refDistance = 1; p.rolloffFactor = 0;
        p.channelCount = 1; p.channelCountMode = 'explicit';
        split.connect(p, side);
        p.connect(node.trim);
        node.pans.push(p);
      }
      node.trim.connect(bus);
      this.stemNodes[name] = node;
      return node;
    },

    /* Lazy dual-bus (vocal sub-chain + backing sum) inserted before inputGain only when engaged or soloed. */
    ensureVocalBus: function () {
      if (Object.prototype.hasOwnProperty.call(this, 'vocalChain') && this.vocalChain) { return this.vocalChain; }
      if (!this.ctx || !this.inputGain || this.isVocalSubchain) { return null; }
      var ctx = this.ctx;
      var vIn = ctx.createGain();
      var vOut = ctx.createGain();
      var vChain = Object.create(Engine);
      vChain.ctx = ctx;
      vChain.isVocalSubchain = true;
      vChain.build(ctx, vIn, vOut);

      var vGain = ctx.createGain();
      var bIn = ctx.createGain();
      var bGain = ctx.createGain();
      var sum = ctx.createGain();
      var match = ctx.createGain();
      var busGain = ctx.createGain();
      busGain.gain.value = 0.0;

      vOut.connect(vGain);
      vGain.connect(sum);
      bIn.connect(bGain);
      bGain.connect(sum);
      sum.connect(match);
      match.connect(busGain);
      busGain.connect(this.inputGain);

      this.vocalIn = vIn;
      this.vocalGain = vGain;
      this.backingIn = bIn;
      this.backingGain = bGain;
      this.vocalMatchGain = match;
      this.vocalBusGain = busGain;
      this.vocalChain = vChain;
      return vChain;
    },

    /* A shaper as the tube stage, or as nothing.  Its curve is given only when that changes: a turned
       knob calls applySettings many times a second, and a curve handed over again restarts the shaper. */
    setShaper: function (shaper, tube) {
      if (shaper.tube === tube) { return; }
      shaper.curve = tube ? this.makeTubeCurve() : null;
      shaper.tube = tube;
    },

    /* Connect or disconnect a parallel DSP branch so bypassed modules (501 feedback cycle, 480L convolver,
       3D Space HRTF panners, or the whole wet chain) cost zero real-time audio-thread CPU when off.
       On live playback, disconnects wait 120 ms so the 20 ms gain ramp finishes without a click. */
    _wire: function (key, wanted, onConnect, onDisconnect, atOnce) {
      if (!this._wired) { this._wired = {}; }
      if (!this._wantWired) { this._wantWired = {}; }
      if (!this._unwireTimers) { this._unwireTimers = {}; }
      var want = Boolean(wanted);
      this._wantWired[key] = want;
      if (want) {
        if (this._unwireTimers[key]) {
          clearTimeout(this._unwireTimers[key]);
          this._unwireTimers[key] = null;
        }
        if (!this._wired[key]) {
          onConnect();
          this._wired[key] = true;
        }
      } else if (this._wired[key]) {
        if (atOnce) {
          if (this._unwireTimers[key]) {
            clearTimeout(this._unwireTimers[key]);
            this._unwireTimers[key] = null;
          }
          onDisconnect();
          this._wired[key] = false;
        } else if (!this._unwireTimers[key]) {
          var self = this;
          this._unwireTimers[key] = setTimeout(function () {
            self._unwireTimers[key] = null;
            if (!self._wantWired[key] && self._wired[key]) {
              onDisconnect();
              self._wired[key] = false;
            }
          }, 120);
        }
      }
    },

    _connect: function (src, dst) {
      if (!src || !dst || !src.connect) { return; }
      try { src.connect(dst); } catch (e) {}
    },

    _disconnect: function (src, dst) {
      if (!src || !src.disconnect) { return; }
      try { if (dst) { src.disconnect(dst); } else { src.disconnect(); } } catch (e) {}
    },

    resume: function () {
      if (this.ctx && this.ctx.state === 'suspended') {
        return this.ctx.resume().catch(function () {});
      }
      return Promise.resolve();
    },

    applySettings: function (s, atOnce) {
      if (!this.init()) { return; }
      this._lastAppliedSettings = s;
      var ctx = this.ctx;
      var now = ctx.currentTime;
      var ramp = 0.02;
      // Playback eases each value in, so a turned knob does not click; a render sets it.
      function set(param, value) {
        if (atOnce) { param.value = value; } else { param.setTargetAtTime(value, now, ramp); }
      }

      // The take's stems or separated vocal/backing halves in place of the baked file.
      var useStems = false, useVocal = false;
      if (!this.isVocalSubchain) {
        useStems = Boolean(spaceOn(s) && s.space.source === 'stems' && this.stemsReady);
        useVocal = Boolean(!useStems && this.vocalReady && !s.masterBypass && (vocalEngaged(s) || this.vocalSolo));
        set(this.sourceToChain.gain, (useStems || useVocal) ? 0.0 : 1.0);
        set(this.stemBus.gain, useStems ? 1.0 : 0.0);
        if (this.vocalBusGain) { set(this.vocalBusGain.gain, useVocal ? 1.0 : 0.0); }
        if (useVocal && this.ensureVocalBus()) {
          this.vocalChain.applySettings(vocalSubchainSettings(s), atOnce);
          var vCfg = vocalOf(s);
          set(this.vocalGain.gain, Math.pow(10, (Number(vCfg.levelDb) || 0) / 20));
          set(this.backingGain.gain, this.vocalSolo ? 0.0 : Math.pow(10, (Number(vCfg.backingDb) || 0) / 20));
          set(this.vocalMatchGain.gain, Math.pow(10, (Number(this.vocalMatchDb) || 0) / 20));
        }
      }

      // Unified Rust WASM Strip vs Native Web Audio Engine decision
      var spOnPre = !this.isVocalSubchain && Boolean(s.space && s.space.enabled) && !useStems;
      var spActivePre = !this.isVocalSubchain && Boolean(spOnPre || useStems);
      var limitOnPre = Boolean(s.limit && s.limit.enabled !== false);
      var chainNeeded = this.isVocalSubchain
        ? masterChainEngaged(s)
        : Boolean(!s.masterBypass && (masterChainEngaged(s) || spaceOn(s) || useVocal));
      var wantStripWasm = (getDspEngine() !== 'webaudio') && WasmDsp.supported(this.ctx) && !this.stripWasmFailed;
      if (wantStripWasm && chainNeeded && !this.stripWasmNode && !atOnce) {
        this.ensureWasmStrip(s, false, spActivePre);
      }
      var useStripWasm = Boolean(wantStripWasm && this.stripWasmNode);
      var useStripToLimit = Boolean(useStripWasm && !spActivePre);
      var useStripToSpace = Boolean(useStripWasm && spActivePre);
      var wantPostSpaceLimitWasm = Boolean(useStripToSpace && limitOnPre && !this.limitWasmFailed);
      if (wantPostSpaceLimitWasm && !this.limitWasmNode && !atOnce) {
        this.ensureWasmLimiter(s.limit, false);
      }
      var usePostSpaceLimitWasm = Boolean(wantPostSpaceLimitWasm && this.limitWasmNode);
      var stripRunLim = Boolean(useStripToLimit && limitOnPre);
      this.stripUsingWasm = useStripWasm;
      this.stripRunLimiter = stripRunLim;
      this.limitUsingWasm = Boolean(stripRunLim || usePostSpaceLimitWasm);

      if (this.stripWasmWetGain) {
        set(this.stripWasmWetGain.gain, useStripWasm ? 1.0 : 0.0);
        var stSelf = this;
        this._wire('stripIn', useStripWasm, function () {
          stSelf._connect(stSelf.inputGain, stSelf.stripWasmNode);
        }, function () {
          stSelf._disconnect(stSelf.inputGain, stSelf.stripWasmNode);
        }, atOnce);
        this._wire('stripToLimit', useStripToLimit, function () {
          stSelf._connect(stSelf.stripWasmWetGain, stSelf.limitSum);
        }, function () {
          stSelf._disconnect(stSelf.stripWasmWetGain, stSelf.limitSum);
        }, atOnce);
        this._wire('stripToSpace', useStripToSpace, function () {
          stSelf._connect(stSelf.stripWasmWetGain, stSelf.reverbSum);
        }, function () {
          stSelf._disconnect(stSelf.stripWasmWetGain, stSelf.reverbSum);
        }, atOnce);
        if (this.stripWasmNode && this.stripWasmNode.port) {
          try {
            var stripMsg = buildStripWasmPayload(s, {
              isVocalSubchain: this.isVocalSubchain,
              useStems: useStems,
              runLimiter: stripRunLim
            });
            stripMsg.type = 'params';
            stripMsg.snap = Boolean(atOnce);
            this.stripWasmNode.port.postMessage(stripMsg);
          } catch (e) {}
        }
      }

      // 1073 EQ Stage
      if (s.eq) {
        var eqOn = s.eq.enabled !== false;

        // Preamp Gain / Drive
        var preDb = s.eq.preGain !== undefined ? Number(s.eq.preGain) : 0;
        set(this.inputGain.gain, Math.pow(10, preDb / 20));

        // High Pass Filter (Low Cut)
        var hpVal = Number(s.eq.hp);
        if (isNaN(hpVal) || hpVal <= 20) { hpVal = 20; }
        set(this.eqHP.frequency, eqOn ? hpVal : 20);

        // Low Shelf
        var lowF = Number(s.eq.lowFreq);
        if (isNaN(lowF) || lowF <= 0) { lowF = 60; }
        var lowG = eqOn ? (s.eq.lowGain !== undefined ? Number(s.eq.lowGain) : 0) : 0;
        set(this.eqLow.frequency, lowF);
        set(this.eqLow.gain, lowG);

        // Mid Band
        var midF = Number(s.eq.midFreq || s.eq.mid1Freq);
        if (isNaN(midF) || midF <= 0) { midF = 1600; }
        var midG = eqOn ? (s.eq.midGain !== undefined ? Number(s.eq.midGain) : (s.eq.mid1Gain !== undefined ? Number(s.eq.mid1Gain) : 0)) : 0;
        set(this.eqMid.frequency, midF);
        set(this.eqMid.gain, midG);

        // High Shelf (Fixed 12 kHz analog-modeled corner)
        var hiG = eqOn ? (s.eq.highGain !== undefined ? Number(s.eq.highGain) : (s.eq.airGain !== undefined ? Number(s.eq.airGain) : 0)) : 0;
        set(this.eqHigh.frequency, 6800);
        set(this.eqHigh.gain, hiG);

        // Phase Invert
        var isPhaseInvert = Boolean(s.eq.phase);
        set(this.eqPhase.gain, isPhaseInvert ? -1.0 : 1.0);

        // Output Trim
        var outDb = s.eq.outLevel !== undefined ? Number(s.eq.outLevel) : 0;
        set(this.eqOutput.gain, Math.pow(10, outDb / 20));
      }

      // Parametric equaliser
      var peq = peqOf(s);
      for (var b = 0; b < this.peqBands.length; b++) {
        var shape = peqBandShape(peq.bands[b], peq.enabled);
        if (this.peqBands[b].type !== shape.type) { this.peqBands[b].type = shape.type; }
        set(this.peqBands[b].frequency, shape.frequency);
        set(this.peqBands[b].Q, shape.Q);
        set(this.peqBands[b].gain, shape.gain);
      }

      // DS-201 Noise Suppressor & Gate (Unified WASM Strip vs Native Web Audio fallback)
      var gt = gateOf(s);
      var gtOn = gateActive(gt);
      var useGateWasm = Boolean(useStripWasm && gtOn);
      var useGateWeb = Boolean(!useStripWasm && gtOn);
      this.gateUsingWasm = useGateWasm;
      if (this.gateIn) {
        var dnActiveWeb = Boolean(useGateWeb && gt.denoiseOn && gt.denoiseAmount > 0.001);
        var humOnWeb = Boolean(dnActiveWeb && gt.denoiseFocus === 'hum_hiss');
        var wantHumType = humOnWeb ? 'highpass' : 'peaking';
        if (this.gateHumHP.type !== wantHumType) { this.gateHumHP.type = wantHumType; }
        set(this.gateHumHP.frequency, 72);
        set(this.gateHumHP.gain, 0);

        var shelfHz = gt.denoiseFocus === 'hiss' ? 4200 : (gt.denoiseFocus === 'hum_hiss' ? 3200 : 1800);
        var maxCutDb = dnActiveWeb ? Math.round(gt.denoiseAmount * 160) / 10 : 0;
        this.gateDnMaxCutDb = maxCutDb;
        set(this.gateHissShelf.frequency, shelfHz);
        set(this.gateHissShelf.gain, -maxCutDb);
        var dnKey = Math.round(gt.denoiseFloor) + '|' + maxCutDb;
        if (dnActiveWeb && this.gateDnCurveKey !== dnKey) {
          this.gateDnCurve.curve = makeDenoiseLiftCurve(gt.denoiseFloor, maxCutDb);
          this.gateDnCurveKey = dnKey;
        }
        set(this.gateDnModGain.gain, dnActiveWeb ? 1.0 : 0.0);

        var wantScHpType = gt.scHpf > 22 ? 'highpass' : 'peaking';
        if (this.gateScHP.type !== wantScHpType) { this.gateScHP.type = wantScHpType; }
        set(this.gateScHP.frequency, Math.max(20, gt.scHpf));
        set(this.gateScHP.gain, 0);

        var wantScLpType = gt.scLpf < 19800 ? 'lowpass' : 'peaking';
        if (this.gateScLP.type !== wantScLpType) { this.gateScLP.type = wantScLpType; }
        set(this.gateScLP.frequency, Math.min(20000, gt.scLpf));
        set(this.gateScLP.gain, 0);

        var envTau = Math.max(0.008, (gt.attack * 0.5) + (gt.hold * 0.35) + (gt.release * 0.45));
        var envHz = Math.max(1.5, Math.min(60, 1 / (2 * Math.PI * envTau)));
        set(this.gateScEnv.frequency, envHz);

        var gateDynWeb = Boolean(useGateWeb && gt.gateOn && gt.range < -0.05 && !gt.scListen);
        var gCurveKey = [gt.mode, Math.round(gt.threshold * 2), Math.round(gt.range * 2),
                         Math.round(gt.ratio * 10), Math.round(gt.hysteresis * 2)].join('|');
        if (gateDynWeb && this.gateCurveKey !== gCurveKey) {
          this.gateScCurve.curve = makeGateCurve(gt.mode, gt.threshold, gt.range, gt.ratio, gt.hysteresis);
          this.gateCurveKey = gCurveKey;
        }
        set(this.gateScModGain.gain, gateDynWeb ? 1.0 : 0.0);
        set(this.gateProgGain.gain, (useGateWeb && gt.scListen) ? 0.0 : 1.0);
        set(this.gateListenGain.gain, (useGateWeb && gt.scListen) ? 1.0 : 0.0);

        if (!useGateWasm) {
          this.gateWasmGrDb = 0;
          this.gateWasmDenoiseDb = 0;
          this.gateWasmState = 2;
        }
      }

      // Native Web Audio Gate + EQ chain is disconnected whenever the unified WASM strip is active
      if (this.eqWebGain) {
        set(this.eqWebGain.gain, useStripWasm ? 0.0 : 1.0);
        var eqSelf = this;
        this._wire('eqInDirect', !useStripWasm && !useGateWeb, function () {
          eqSelf._connect(eqSelf.inputGain, eqSelf.eqHP);
        }, function () {
          eqSelf._disconnect(eqSelf.inputGain, eqSelf.eqHP);
        }, atOnce);
        this._wire('gateWeb', useGateWeb, function () {
          eqSelf._connect(eqSelf.inputGain, eqSelf.gateIn);
          eqSelf._connect(eqSelf.gateOut, eqSelf.eqHP);
        }, function () {
          eqSelf._disconnect(eqSelf.inputGain, eqSelf.gateIn);
          eqSelf._disconnect(eqSelf.gateOut, eqSelf.eqHP);
        }, atOnce);
        this._wire('eqWeb', !useStripWasm, function () {
          eqSelf._connect(eqSelf.eqWebGain, eqSelf.eqSum);
        }, function () {
          eqSelf._disconnect(eqSelf.eqWebGain, eqSelf.eqSum);
        }, atOnce);
      }

      // Compressor (Unified WASM Strip vs Native Web Audio DynamicsCompressor)
      if (s.comp) {
        // A module that is out keeps its values all the same: only its place in the path changes
        var compOn = s.comp.enabled !== false;
        var mix = typeof s.comp.mix === 'number' ? s.comp.mix : 1.0;
        var useCompWasm = Boolean(useStripWasm && compOn && mix > 0);
        var useCompWeb = Boolean(!useStripWasm && compOn && mix > 0);
        this.compUsingWasm = useCompWasm;

        set(this.compDryGain.gain, useStripWasm ? 0.0 : (compOn ? 1.0 - mix : 1.0));
        set(this.compWetGain.gain, useCompWeb ? mix : 0.0);
        var compSelf = this;
        this._wire('comp', useCompWeb, function () {
          compSelf._connect(compSelf.compInSrc, compSelf.compressor);
          compSelf._connect(compSelf.compWetGain, compSelf.compSum);
        }, function () {
          compSelf._disconnect(compSelf.compInSrc, compSelf.compressor);
          compSelf._disconnect(compSelf.compWetGain, compSelf.compSum);
        }, atOnce);

        var compThreshold = s.comp.threshold !== undefined ? s.comp.threshold : -18;
        var compRatio = s.comp.ratio || 4;
        var compKnee = s.comp.knee !== undefined ? s.comp.knee : 10;
        set(this.compressor.threshold, compThreshold);
        set(this.compressor.ratio, compRatio);
        set(this.compressor.attack, s.comp.attack || 0.015);
        set(this.compressor.release, s.comp.release || 0.25);
        set(this.compressor.knee, compKnee);
        // OUTPUT is all the gain the compressor adds: what the node adds by itself is taken off again
        var makeupDb = (s.comp.makeup || 0) - nodeMakeupDb(compThreshold, compKnee, compRatio);
        set(this.compMakeup.gain, Math.pow(10, makeupDb / 20));
        if (!useCompWasm) {
          this.compWasmGr = 0;
        }
      }

      // 501 Chorus Echo Stage (Unified WASM Strip vs Native Web Audio)
      if (this.echoUnitDry) {
        var ec = echoOf(s);
        var ecOn = echoActive(ec);
        var useEchoWasm = Boolean(useStripWasm && ecOn);
        var useEchoWeb = Boolean(!useStripWasm && ecOn);
        this.echoUsingWasm = useEchoWasm;

        set(this.echoUnitDry.gain, (useStripWasm || ecOn) ? 0.0 : 1.0);
        set(this.echoUnitWet.gain, useEchoWeb ? 1.0 : 0.0);
        set(this.echoDirectGain.gain, ec.directSig !== false ? 1.0 : 0.0);

        var chOn = Boolean(ecOn && ec.chorusOn && ec.chorusIntensity > 0);
        set(this.echoChorusSend.gain, chOn ? 1.0 : 0.0);
        set(this.echoChorusReturn.gain, chOn ? (0.22 + ec.chorusIntensity * 0.56) : 0.0);
        var chDepth = 0.0012 + ec.chorusIntensity * 0.0018;
        set(this.echoChorusDepthL.gain, chDepth);
        set(this.echoChorusDepthR.gain, -chDepth);

        var tapeOn = Boolean(ecOn && (ec.echoOn || ec.sosOn) && ec.echoVolume > 0);
        if (this.echoTapeShaper) {
          var wantTapeCurve = Boolean(useEchoWeb && tapeOn);
          if (this.echoTapeShaper._tapeOn !== wantTapeCurve) {
            this.echoTapeShaper.curve = wantTapeCurve ? makeTapeCurve() : null;
            this.echoTapeShaper._tapeOn = wantTapeCurve;
          }
        }
        set(this.echoTapeSend.gain, tapeOn ? 1.0 : 0.0);
        var times = echoDelayTimes(ec);
        set(this.echoHead1.delayTime, times.h1);
        set(this.echoHead2.delayTime, times.h2);
        set(this.echoHead3.delayTime, times.h3);
        set(this.echoHead4.delayTime, times.h4);

        // RE-501 Mode matrix: 1=PB1, 2=PB2, 3=PB3, 4=PB1+PB3, 5=PB2+PB3, 6=PB1+PB2+PB3
        var m1 = (ec.echoOn && (ec.mode === 1 || ec.mode === 4 || ec.mode === 6))
          ? (ec.mode === 1 ? 1.0 : (ec.mode === 4 ? 0.75 : 0.62)) : 0.0;
        var m2 = (ec.echoOn && (ec.mode === 2 || ec.mode === 5 || ec.mode === 6))
          ? (ec.mode === 2 ? 1.0 : (ec.mode === 5 ? 0.75 : 0.62)) : 0.0;
        var m3 = (ec.echoOn && (ec.mode === 3 || ec.mode === 4 || ec.mode === 5 || ec.mode === 6))
          ? (ec.mode === 3 ? 1.0 : (ec.mode === 6 ? 0.62 : 0.75)) : 0.0;
        var m4 = ec.sosOn ? 0.85 : 0.0;
        set(this.echoHead1Gain.gain, m1);
        set(this.echoHead2Gain.gain, m2);
        set(this.echoHead3Gain.gain, m3);
        set(this.echoHead4Gain.gain, m4);

        var fbGain = tapeOn ? echoFeedback(ec, m1 + m2 + m3 + m4) : 0.0;
        set(this.echoFeedbackGain.gain, fbGain);
        set(this.echoWetGain.gain, tapeOn ? (ec.echoVolume * 0.95) : 0.0);

        var sprOn = Boolean(ecOn && ec.reverbVolume > 0);
        if (useEchoWeb && sprOn && !this.echoSpringReady) {
          this.echoSpringConvolver.buffer = makeSpringImpulse(ctx);
          this.echoSpringReady = true;
        }
        set(this.echoSpringSend.gain, sprOn ? 1.0 : 0.0);
        set(this.echoSpringReturn.gain, sprOn ? (ec.reverbVolume * 0.75) : 0.0);

        set(this.echoToneBass.gain, ec.bass);
        set(this.echoToneTreble.gain, ec.treble);

        var ecSelf = this;
        this._wire('echo', useEchoWeb, function () {
          ecSelf._connect(ecSelf.echoInSrc, ecSelf.echoDirectGain);
          ecSelf._connect(ecSelf.echoInSrc, ecSelf.echoAnalyser);
          ecSelf._connect(ecSelf.echoUnitWet, ecSelf.echoSum);
        }, function () {
          ecSelf._disconnect(ecSelf.echoInSrc, ecSelf.echoDirectGain);
          ecSelf._disconnect(ecSelf.echoInSrc, ecSelf.echoAnalyser);
          ecSelf._disconnect(ecSelf.echoUnitWet, ecSelf.echoSum);
        }, atOnce);
        this._wire('echoChorus', useEchoWeb && chOn, function () {
          ecSelf._connect(ecSelf.echoInSrc, ecSelf.echoChorusSend);
          ecSelf._connect(ecSelf.echoChorusReturn, ecSelf.echoUnitWet);
        }, function () {
          ecSelf._disconnect(ecSelf.echoInSrc, ecSelf.echoChorusSend);
          ecSelf._disconnect(ecSelf.echoChorusReturn, ecSelf.echoUnitWet);
        }, atOnce);
        this._wire('echoTape', useEchoWeb && tapeOn, function () {
          ecSelf._connect(ecSelf.echoInSrc, ecSelf.echoTapeSend);
          ecSelf._connect(ecSelf.echoWetGain, ecSelf.echoToneIn);
        }, function () {
          ecSelf._disconnect(ecSelf.echoInSrc, ecSelf.echoTapeSend);
          ecSelf._disconnect(ecSelf.echoWetGain, ecSelf.echoToneIn);
        }, atOnce);
        this._wire('echoFeedback', useEchoWeb && tapeOn && fbGain > 0, function () {
          ecSelf._connect(ecSelf.echoFeedbackGain, ecSelf.echoTapeIn);
        }, function () {
          ecSelf._disconnect(ecSelf.echoFeedbackGain, ecSelf.echoTapeIn);
        }, atOnce);
        this._wire('echoSpring', useEchoWeb && sprOn, function () {
          if (!ecSelf.echoSpringReady) {
            ecSelf.echoSpringConvolver.buffer = makeSpringImpulse(ctx);
            ecSelf.echoSpringReady = true;
          }
          ecSelf._connect(ecSelf.echoInSrc, ecSelf.echoSpringSend);
          ecSelf._connect(ecSelf.echoSpringReturn, ecSelf.echoToneIn);
        }, function () {
          ecSelf._disconnect(ecSelf.echoInSrc, ecSelf.echoSpringSend);
          ecSelf._disconnect(ecSelf.echoSpringReturn, ecSelf.echoToneIn);
          if (ecSelf.echoSpringConvolver) { ecSelf.echoSpringConvolver.buffer = null; }
          ecSelf.echoSpringReady = false;
        }, atOnce);

        if (!useEchoWasm) {
          this.echoWasmLevelDb = -60;
        }
      }

      // Vintage Stereo Imager Stage (Unified WASM Strip vs Native Web Audio)
      if (s.imager) {
        var imagerOn = s.imager.enabled !== false && !useStems && !this.isVocalSubchain;
        var useImWeb = Boolean(!useStripWasm && imagerOn);

        set(this.imagerDryGain.gain, (useStripWasm || imagerOn) ? 0.0 : 1.0);
        set(this.imagerWetGain.gain, useImWeb ? 1.0 : 0.0);
        var imSelf = this;
        this._wire('imager', useImWeb, function () {
          imSelf._connect(imSelf.imagerInSrc, imSelf.imagerSplitter);
          imSelf._connect(imSelf.imagerWetGain, imSelf.imagerSum);
        }, function () {
          imSelf._disconnect(imSelf.imagerInSrc, imSelf.imagerSplitter);
          imSelf._disconnect(imSelf.imagerWetGain, imSelf.imagerSum);
        }, atOnce);

        // Range knob: 1 ("HIGH", 2800 Hz) to 9 ("OPEN", 180 Hz)
        var rangeVal = Number(s.imager.range);
        if (isNaN(rangeVal) || rangeVal < 1) { rangeVal = 5; }
        var rangeNorm = (rangeVal - 1) / 8;
        var rangeHz = 2800 * Math.pow(180 / 2800, rangeNorm);
        set(this.imagerRangeFilter.frequency, rangeHz);

        // Stage knob: 1 ("BACK", 350 Hz) to 9 ("FRONT", 3200 Hz)
        var stageVal = Number(s.imager.stage);
        if (isNaN(stageVal) || stageVal < 1) { stageVal = 5; }
        var stageNorm = (stageVal - 1) / 8;
        var stageHz = 350 * Math.pow(3200 / 350, stageNorm);
        set(this.imagerStageFilter.frequency, stageHz);

        // Bigness knob: 1 ("MIN", 1.0x width) to 9 ("MAX", 2.4x width)
        var bignessVal = Number(s.imager.bigness);
        if (isNaN(bignessVal) || bignessVal < 0) { bignessVal = 1; }
        var widthFactor = (bignessVal <= 1) ? bignessVal : (1.0 + ((bignessVal - 1) / 8) * 1.4);
        set(this.imagerWidthGain.gain, widthFactor);

        // Bass punch circuit: +3.0 dB low shelf at 85 Hz
        var bassOn = Boolean(s.imager.bass);
        set(this.imagerBassFilter.gain, bassOn ? 3.0 : 0.0);

        // Harmonics toggle & Tube Harmonics drive
        var harmOn = Boolean(s.imager.harmonics);
        var tubeH = Number(s.imager.tubeHarmonics);
        if (isNaN(tubeH) || tubeH < 1) { tubeH = 1; }
        if (harmOn && useImWeb) {
          var driveLinear = 1.0 + ((tubeH - 1) / 8) * 0.8;
          set(this.imagerHarmonicsDrive.gain, driveLinear);
          this.setShaper(this.imagerShaper, true);
        } else {
          set(this.imagerHarmonicsDrive.gain, 1.0);
          this.setShaper(this.imagerShaper, false);
        }
      }

      // Limiter (Inside Unified WASM Strip when Space is OFF; post-Space WASM Limiter when Space is ON; Native Web Audio in WEBAUDIO mode)
      if (s.limit) {
        var limitOn = s.limit.enabled !== false;
        var usePostLimitWasm = Boolean(usePostSpaceLimitWasm);
        var useLimitWeb = Boolean(!useStripToLimit && limitOn && !usePostLimitWasm);
        set(this.limitDryGain.gain, useStripToLimit ? 0.0 : (limitOn ? 0.0 : 1.0));
        set(this.limitWetGain.gain, useLimitWeb ? 1.0 : 0.0);
        if (this.limitWasmWetGain) {
          set(this.limitWasmWetGain.gain, usePostLimitWasm ? 1.0 : 0.0);
        }
        var limSelf = this;
        this._wire('limit', useLimitWeb, function () {
          limSelf._connect(limSelf.limitInSrc, limSelf.limitDrive);
          limSelf._connect(limSelf.limitWetGain, limSelf.limitSum);
        }, function () {
          limSelf._disconnect(limSelf.limitInSrc, limSelf.limitDrive);
          limSelf._disconnect(limSelf.limitWetGain, limSelf.limitSum);
        }, atOnce);
        this._wire('limitWasm', usePostLimitWasm, function () {
          limSelf._connect(limSelf.limitInSrc, limSelf.limitWasmNode);
          limSelf._connect(limSelf.limitWasmWetGain, limSelf.limitSum);
        }, function () {
          limSelf._disconnect(limSelf.limitInSrc, limSelf.limitWasmNode);
          limSelf._disconnect(limSelf.limitWasmWetGain, limSelf.limitSum);
        }, atOnce);
        var driveLin = Math.pow(10, (s.limit.drive || 0) / 20);
        set(this.limitDrive.gain, driveLin);
        set(this.limiter.ratio, 20.0);
        set(this.limiter.release, s.limit.release || 0.08);
        var ceilDb = s.limit.ceiling !== undefined ? s.limit.ceiling : -0.1;
        set(this.limitCeiling.gain, Math.pow(10, ceilDb / 20));
        if (s.limit.warmth && useLimitWeb) {
          this.setShaper(this.limitShaper, true);
        } else {
          this.setShaper(this.limitShaper, false);
        }
        if (this.limitWasmNode && this.limitWasmNode.port) {
          try {
            this.limitWasmNode.port.postMessage({
              type: 'params',
              enabled: usePostLimitWasm,
              drive: Number(s.limit.drive) || 0,
              ceiling: ceilDb,
              release: Number(s.limit.release) || 0.08,
              warmth: Boolean(s.limit.warmth),
              snap: Boolean(atOnce)
            });
          } catch (e) {}
        }
        if (!this.limitUsingWasm && this.wasmMeters) {
          this.wasmMeters.gr = 0;
        }
      }

      // 480L Mastering Reverb (Unified WASM Strip vs Native Convolver)
      if (this.reverbDryGain) {
        var rv = reverbOf(s);
        var rvOn = reverbActive(rv);
        var rvMix = rv.mix;
        var rvDelta = Boolean(rv.enabled && rv.delta);
        var useRvWasm = Boolean(useStripWasm && rvOn);
        var useRvWeb = Boolean(!useStripWasm && rvOn);
        this.reverbUsingWasm = useRvWasm;

        set(this.reverbSendGain.gain, useRvWeb ? 1.0 : 0.0);
        set(this.reverbDryGain.gain, useStripWasm ? 0.0 : (!rvOn ? 1.0 : (rvDelta ? 0.0 : (1.0 - rvMix))));
        set(this.reverbWetGain.gain, useRvWeb ? (rvDelta ? 1.0 : rvMix) : 0.0);

        // Input Mid/Side Matrix (-100 = Mid only, 0 = Stereo, +100 = Sides only)
        var inB = rv.inMS / 100;
        set(this.reverbInMidGain.gain, inB <= 0 ? 1.0 : (1.0 - inB));
        set(this.reverbInSideGain.gain, inB >= 0 ? 1.0 : (1.0 + inB));

        // Pre-Reverb Wet EQ (12 or 24 dB/oct HPF & LPF)
        function setCutPair(f1, f2, type, hz, off, slope) {
          var t1 = off ? 'peaking' : type;
          var t2 = (off || slope !== 24) ? 'peaking' : type;
          if (f1.type !== t1) { f1.type = t1; }
          if (f2.type !== t2) { f2.type = t2; }
          set(f1.frequency, hz);
          set(f1.Q, off ? 1 : REVERB_BUTTERWORTH_QDB);
          set(f1.gain, 0);
          set(f2.frequency, hz);
          set(f2.Q, (off || slope !== 24) ? 1 : REVERB_BUTTERWORTH_QDB);
          set(f2.gain, 0);
        }
        setCutPair(this.reverbPreHP1, this.reverbPreHP2, 'highpass', rv.hpf, rv.hpf <= 20, rv.eqSlope);
        setCutPair(this.reverbPreLP1, this.reverbPreLP2, 'lowpass', rv.lpf, rv.lpf >= 20000, rv.eqSlope);

        // Pre-Delay
        set(this.reverbPreDelay.delayTime, rv.preDelay / 1000);

        // Real-time Spin & Wander stereo modulation
        if (this.reverbLfoL && this.reverbLfoR) {
          set(this.reverbLfoL.frequency, 0.12 + (rv.spin / 100) * 1.4);
          set(this.reverbLfoR.frequency, 0.17 + (rv.spin / 100) * 1.73);
          var modDepthSec = useRvWeb ? (rv.wander / 100) * 0.0014 : 0;
          set(this.reverbLfoDepthL.gain, modDepthSec);
          set(this.reverbLfoDepthR.gain, modDepthSec);
        }

        // Dynamic Wet Ducker
        var duckOn = rvOn && rv.duckAmount > 0;
        var duckKey = rv.duckThresh + '|' + rv.duckAmount;
        if (this.reverbDuckKey !== duckKey) {
          this.reverbScCurve.curve = makeDuckCurve(rv.duckThresh, rv.duckAmount);
          this.reverbDuckKey = duckKey;
        }
        set(this.reverbScGate.gain, (useRvWeb && duckOn) ? 1.0 : 0.0);

        // Output Mid/Side Matrix, Stereo Width (0-150%), & 24 dB/oct Mono-Maker
        var outB = rv.outMS / 100;
        var widthLin = rv.width / 100;
        var outMidBal = outB <= 0 ? 1.0 : (1.0 - outB);
        var outSideBal = outB >= 0 ? 1.0 : (1.0 + outB);
        var midComp = widthLin > 1.0 ? (1.0 - (widthLin - 1.0) * 0.25) : 1.0;
        set(this.reverbOutMidGain.gain, outMidBal * midComp);
        set(this.reverbOutSideGain.gain, outSideBal * widthLin);
        setCutPair(this.reverbMono1, this.reverbMono2, 'highpass', rv.monoBelow, rv.monoBelow <= 20, 24);

        // Output Trim
        set(this.reverbOutputTrim.gain, Math.pow(10, rv.output / 20));

        // 480L Tank Impulse Response (only needed when Web Audio Convolver engine is active!)
        if (useRvWeb) {
          var nextIrKey = reverbIrKey(ctx.sampleRate || 48000, rv);
          if (this.reverbIrKey !== nextIrKey) {
            if (atOnce || !this.reverbIrKey || _reverbIrCache[nextIrKey]) {
              if (this.reverbIrTimer) { clearTimeout(this.reverbIrTimer); this.reverbIrTimer = null; }
              this.reverbConvolver.buffer = make480Impulse(ctx, rv);
              this.reverbIrKey = nextIrKey;
            } else {
              var revEngine = this, revSnap = rv, revKeySnap = nextIrKey;
              if (this.reverbIrTimer) { clearTimeout(this.reverbIrTimer); }
              this.reverbIrTimer = setTimeout(function () {
                revEngine.reverbIrTimer = null;
                if (!revEngine.ctx || !revEngine.reverbConvolver || revEngine.reverbUsingWasm) { return; }
                revEngine.reverbConvolver.buffer = make480Impulse(revEngine.ctx, revSnap);
                revEngine.reverbIrKey = revKeySnap;
              }, 45);
            }
          }
        } else if (this.reverbIrTimer) {
          clearTimeout(this.reverbIrTimer);
          this.reverbIrTimer = null;
        }
        var rvSelf = this;
        this._wire('reverb', useRvWeb, function () {
          rvSelf._connect(rvSelf.reverbInSrc, rvSelf.reverbSendGain);
          rvSelf._connect(rvSelf.reverbWetGain, rvSelf.reverbSum);
        }, function () {
          rvSelf._disconnect(rvSelf.reverbInSrc, rvSelf.reverbSendGain);
          rvSelf._disconnect(rvSelf.reverbWetGain, rvSelf.reverbSum);
          if (rvSelf.reverbConvolver) { rvSelf.reverbConvolver.buffer = null; }
          rvSelf.reverbIrKey = null;
        }, atOnce);
        this._wire('reverbDuck', useRvWeb && duckOn, function () {
          rvSelf._connect(rvSelf.reverbInSrc, rvSelf.reverbScSum);
        }, function () {
          rvSelf._disconnect(rvSelf.reverbInSrc, rvSelf.reverbScSum);
        }, atOnce);

        if (!useRvWasm) {
          this.reverbWasmDuckDb = 0;
        }
      }

      // Space
      if (this.isVocalSubchain) {
        this.toneReady = Promise.resolve();
      } else if (s.space) {
        var sp = s.space;
        // With stems the placing is done before the chain: here only the room is added, over the placed stems
        var spOn = Boolean(sp.enabled) && !useStems;
        var spActive = Boolean(spOn || useStems);
        set(this.spaceDryGain.gain, spOn ? 0.0 : 1.0);
        set(this.spaceWetGain.gain, spActive ? 1.0 : 0.0);
        var spSelf = this;
        this._wire('space', spActive, function () {
          if (spSelf.spaceRoom && !spSelf.spaceRoomReady) {
            spSelf.spaceRoom.buffer = makeRoomImpulse(ctx);
            spSelf.spaceRoomReady = true;
          }
          spSelf._connect(spSelf.spaceInSrc, spSelf.spaceSplit);
          spSelf._connect(spSelf.spaceInSrc, spSelf.spaceRoom);
          spSelf._connect(spSelf.spaceWetGain, spSelf.spaceSum);
        }, function () {
          spSelf._disconnect(spSelf.spaceInSrc, spSelf.spaceSplit);
          spSelf._disconnect(spSelf.spaceInSrc, spSelf.spaceRoom);
          spSelf._disconnect(spSelf.spaceWetGain, spSelf.spaceSum);
          if (spSelf.spaceRoom) { spSelf.spaceRoom.buffer = null; }
          spSelf.spaceRoomReady = false;
        }, atOnce);
        var width = Math.max(5, Math.min(90, Number(sp.width) || 30));
        var height = Math.max(0, Math.min(45, Number(sp.height) || 0));
        function place(p, az, el) {
          var at = spacePosition(az, el);
          if (p.positionX) { set(p.positionX, at.x); set(p.positionY, at.y); set(p.positionZ, at.z); }
          else { p.setPosition(at.x, at.y, at.z); }
        }
        place(this.spaceFront[0], -width, height);
        place(this.spaceFront[1], width, height);
        var rearAt = spaceRearAngle(sp);
        place(this.spaceRear[0], -rearAt, height);
        place(this.spaceRear[1], rearAt, height);
        setRearFeeds(this.spaceRearFeeds, useStems ? 0 : sp.surround, set);
        set(this.spaceRoomGain.gain, Math.max(0, Math.min(1, Number(sp.room) || 0)) * 0.45);
        // measured on finished takes: +6.5 dB with the speakers 30 degrees out, +5.3 dB at 90; and the rear pair and
        // the room add up to 2.5 and 0.7 dB at full, which OUTPUT at 0 takes off too
        set(this.spacePanGain.gain, useStems ? 0 : Math.pow(10, (-6.5 + (width - 30) * 0.02) / 20));
        var spaceExtraDb = (useStems ? 0 : 2.5 * Math.max(0, Math.min(1, Number(sp.surround) || 0))) + 0.7 * Math.max(0, Math.min(1, Number(sp.room) || 0));
        // OUTPUT is in each stem's trim when stems are placed; here it would be on the room alone
        set(this.spaceOutput.gain, Math.pow(10, ((useStems ? 0 : Number(sp.output) || 0) - spaceExtraDb) / 20));
        // the HRTF set's colour, undone: for the mix, its two front speakers as set; for stems, a pair in front
        var chain = this, rate = this.ctx.sampleRate;
        function setBands(bands, gains) {
          bands.forEach(function (f, b) { if (atOnce) { f.gain.value = gains[b]; } else { f.gain.setTargetAtTime(gains[b], chain.ctx.currentTime, 0.05); } });
        }
        var mixTone = toneMeasure(rate, [[-width, height], [width, height]], -6.5 + (width - 30) * 0.02);
        var stemsTone = toneMeasure(rate, [[-5, height], [5, height]], pairTrimDb(10));
        this.toneReady = Promise.all([mixTone, stemsTone]).then(function (both) {
          setBands(chain.spaceTone, both[0]);
          setBands(chain.stemTone, both[1]);
        }).catch(function () { /* the colour stays: the sound is still placed */ });

        // each stem's pair, at its own angle and spread, all at HEIGHT
        for (var stemName in this.stemNodes) {
          if (!this.stemNodes.hasOwnProperty(stemName)) { continue; }
          var at = stemPlace(sp, stemName), node = this.stemNodes[stemName];
          place(node.pans[0], at.az - at.spread / 2, height);
          place(node.pans[1], at.az + at.spread / 2, height);
          set(node.trim.gain, Math.pow(10, (pairTrimDb(at.spread) + (Number(sp.output) || 0)) / 20));
        }
      }

      // Master: the chain is in the path only when something in it changes the sound, so a
      // rack left flat plays the take as it is, and so does Bypass; Space, which the take's own file
      // never has, puts it in the path too
      var engageWet = this.isVocalSubchain
        ? masterChainEngaged(s)
        : Boolean(!s.masterBypass && (masterChainEngaged(s) || spaceOn(s) || useVocal));
      if (!engageWet) {
        set(this.masterDryGain.gain, 1.0);
        set(this.masterWetGain.gain, 0.0);
      } else {
        set(this.masterDryGain.gain, 0.0);
        set(this.masterWetGain.gain, 1.0);
      }
      var wetSelf = this;
      this._wire('wetChain', engageWet, function () {
        wetSelf._connect(wetSelf.masterWetGain, wetSelf.analyser);
      }, function () {
        wetSelf._disconnect(wetSelf.masterWetGain, wetSelf.analyser);
      }, atOnce);
      this._wire('sourceToChain', engageWet && !useStems && !useVocal, function () {
        wetSelf._connect(wetSelf.sourceToChain, wetSelf.inputGain);
      }, function () {
        wetSelf._disconnect(wetSelf.sourceToChain, wetSelf.inputGain);
      }, atOnce);
    },

    getGainReduction: function () {
      if (this.compUsingWasm && this.stripWasmNode) {
        return Math.max(0, Number(this.compWasmGr) || 0);
      }
      if (!this.compressor) { return 0; }
      var red = this.compressor.reduction;
      if (typeof red === 'number') {
        return Math.abs(red);
      }
      return 0;
    },

    /* Current Dynamic Wet Ducker gain reduction in dB (0 .. 18) for the 480L GR meter. */
    getReverbDuckDb: function () {
      if (this.reverbUsingWasm && this.stripWasmNode) {
        return Math.min(18, Math.max(0, Number(this.reverbWasmDuckDb) || 0));
      }
      if (!this.reverbDuckAnalyser || !this.reverbDuckAnalyser.getFloatTimeDomainData) { return 0; }
      if (!this._revDuckBuf || this._revDuckBuf.length !== this.reverbDuckAnalyser.fftSize) {
        this._revDuckBuf = new Float32Array(this.reverbDuckAnalyser.fftSize);
      }
      this.reverbDuckAnalyser.getFloatTimeDomainData(this._revDuckBuf);
      var minDelta = 0;
      for (var i = 0; i < this._revDuckBuf.length; i++) {
        if (this._revDuckBuf[i] < minDelta) { minDelta = this._revDuckBuf[i]; }
      }
      if (minDelta >= -0.001) { return 0; }
      var g = Math.max(0.1, 1.0 + minDelta);
      return Math.min(18, Math.max(0, -20 * Math.log10(g)));
    },

    /* Current DS-201 Gate attenuation (dB), Broadband De-Noiser reduction (dB), and Gate state (0=closed, 1=hold, 2=open). */
    getGateMeters: function (gtCfg) {
      if (!gtCfg || !gateActive(gtCfg)) {
        return { gateGr: 0, denoiseGr: 0, state: 2 };
      }
      if (this.gateUsingWasm && this.stripWasmNode) {
        return {
          gateGr: Math.max(0, Number(this.gateWasmGrDb) || 0),
          denoiseGr: Math.max(0, Number(this.gateWasmDenoiseDb) || 0),
          state: Number.isFinite(this.gateWasmState) ? Math.round(this.gateWasmState) : 2
        };
      }
      var gateGr = 0;
      if (gtCfg.gateOn && gtCfg.range < -0.05 && !gtCfg.scListen &&
          this.gateGrAnalyser && this.gateGrAnalyser.getFloatTimeDomainData) {
        if (!this._gateGrBuf || this._gateGrBuf.length !== this.gateGrAnalyser.fftSize) {
          this._gateGrBuf = new Float32Array(this.gateGrAnalyser.fftSize);
        }
        this.gateGrAnalyser.getFloatTimeDomainData(this._gateGrBuf);
        var minD = 0;
        for (var i = 0; i < this._gateGrBuf.length; i++) {
          if (this._gateGrBuf[i] < minD) { minD = this._gateGrBuf[i]; }
        }
        if (minD < -0.001) {
          gateGr = Math.min(80, Math.max(0, -20 * Math.log10(Math.max(1e-4, 1.0 + minD))));
        }
      }
      var dnGr = 0;
      if (gtCfg.denoiseOn && this.gateDnMaxCutDb > 0.05 &&
          this.gateDnAnalyser && this.gateDnAnalyser.getFloatTimeDomainData) {
        if (!this._gateDnBuf || this._gateDnBuf.length !== this.gateDnAnalyser.fftSize) {
          this._gateDnBuf = new Float32Array(this.gateDnAnalyser.fftSize);
        }
        this.gateDnAnalyser.getFloatTimeDomainData(this._gateDnBuf);
        var maxLift = 0;
        for (var j = 0; j < this._gateDnBuf.length; j++) {
          if (this._gateDnBuf[j] > maxLift) { maxLift = this._gateDnBuf[j]; }
        }
        dnGr = Math.max(0, this.gateDnMaxCutDb - maxLift);
      }
      var st = (!gtCfg.gateOn || gateGr < 0.5) ? 2 : (gateGr < 2.2 ? 1 : 0);
      return { gateGr: gateGr, denoiseGr: dnGr, state: st };
    }
  };

  // ------------------------------------------------------------- UI Controller
  var USER_PRESETS_KEY = 'yeufonic.mastering_user_presets';
  var VOCAL_USER_PRESETS_KEY = 'yeufonic.vocal_user_presets';
  var TRASH_ICON = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" ' +
    'stroke-linejoin="round" aria-hidden="true"><path d="M4.5 7h15M9.5 7V4.8h5V7M6.5 7l1 12.2h9l1-12.2"/></svg>';

  var Rack = {
    currentTakeId: null,
    activeBus: 'master',
    vocalSolo: false,
    vocalWait: null,
    settings: JSON.parse(JSON.stringify(PRESETS['default'])),
    saveTimer: null,
    isOpen: false,
    animFrame: null,
    bayScrolledAt: 0,

    bayScrolling: function () {
      return Date.now() - (this.bayScrolledAt || 0) < 350;
    },

    busRead: function () {
      return this.activeBus === 'vocal' ? vocalOf(this.settings) : this.settings;
    },

    ensureVocalSettings: function () {
      var v = this.settings && this.settings.vocal;
      if (!v || typeof v !== 'object') {
        this.settings.vocal = defaultVocal();
      } else if (!v.gate || !v.eq || !v.peq || !v.comp || !v.echo || !v.reverb || !v.limit ||
                 v.levelDb === undefined || v.backingDb === undefined || v.version !== 3) {
        this.settings.vocal = vocalOf(this.settings);
      }
      return this.settings.vocal;
    },

    busTarget: function () {
      if (this.activeBus !== 'vocal') { return this.settings; }
      return this.ensureVocalSettings();
    },

    meterChain: function () {
      return (this.activeBus === 'vocal' && Engine.vocalReady && Engine.vocalChain &&
        (vocalEngaged(this.settings) || this.vocalSolo)) ? Engine.vocalChain : Engine;
    },

    userPresetsKey: function (bus) {
      return (bus || this.activeBus) === 'vocal' ? VOCAL_USER_PRESETS_KEY : USER_PRESETS_KEY;
    },

    getUserPresets: function (bus) {
      try {
        var raw = localStorage.getItem(this.userPresetsKey(bus));
        if (!raw) { return {}; }
        return JSON.parse(raw) || {};
      } catch (e) {
        return {};
      }
    },

    /* The ids of the user's presets with this name, whatever its case. */
    userPresetsNamed: function (presets, name) {
      var wanted = String(name || '').trim().toLowerCase();
      return Object.keys(presets).filter(function (id) {
        return String((presets[id] && presets[id].name) || '').trim().toLowerCase() === wanted;
      });
    },

    saveUserPresets: function (presets, bus) {
      try {
        localStorage.setItem(this.userPresetsKey(bus), JSON.stringify(presets));
      } catch (e) {}
    },

    init: function () {
      this.renderMarkup();
      this.installFolds();
      this.rebuildPresetDropdown('default');
      this.bindEvents();
      this.syncDspEngineUI();
      this.bindPeq();
      this.initDraggable();
      this.startMeterLoop();
    },

    /* Each module folds to its bar and opens again with the arrow at the left of the bar.  Which are folded is kept
       with the take, beside its settings (settings.folded); a take with none kept has every module open.  Folded or
       not, a module sounds the same. */
    installFolds: function () {
      var self = this;
      Array.prototype.forEach.call(document.querySelectorAll('#rack-panel .rack-unit'), function (unit) {
        var bar = unit.querySelector('.unit-bar');
        if (!bar || !unit.id || bar.querySelector('.unit-fold')) { return; }
        var button = document.createElement('button');
        button.type = 'button';
        button.className = 'unit-fold';
        button.innerHTML = '<svg viewBox="0 0 12 12" width="10" height="10" aria-hidden="true"><path d="M2.5 4.25 6 7.75l3.5-3.5" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg>';
        bar.insertBefore(button, bar.firstChild);
        button.addEventListener('click', function (e) {
          e.stopPropagation();
          unit.classList.toggle('folded');
          self.settings.folded = Array.prototype.map.call(document.querySelectorAll('#rack-panel .rack-unit.folded'), function (u) { return u.id; });
          self.applyFolds(self.settings.folded);
          self.debouncedSave();
        });
      });
      this.applyFolds([]);
    },

    applyFolds: function (folded) {
      var list = Array.isArray(folded) ? folded : [];
      Array.prototype.forEach.call(document.querySelectorAll('#rack-panel .rack-unit'), function (unit) {
        var shut = list.indexOf(unit.id) !== -1;
        unit.classList.toggle('folded', shut);
        var button = unit.querySelector('.unit-fold');
        if (button) {
          button.setAttribute('aria-expanded', shut ? 'false' : 'true');
          button.title = shut ? t('Open this module') : t('Fold this module');
        }
      });
      if (typeof this.fitToWindow === 'function' && document.getElementById('rack-panel')) { this.fitToWindow(); }
    },

    /* Settings put in place of the rack's whole (a preset, Reset, after Apply): the take's folds stay as they are. */
    keepFolds: function (settings) {
      if (Array.isArray(this.settings && this.settings.folded)) { settings.folded = this.settings.folded.slice(); }
      return settings;
    },

    rebuildPresetDropdown: function (selectedKey) {
      var factoryGroup = document.getElementById('rack-factory-presets-group');
      var group = document.getElementById('rack-user-presets-group');
      var select = document.getElementById('rack-preset-select');
      if (!group || !select) { return; }

      if (factoryGroup) {
        var src = this.activeBus === 'vocal' ? VOCAL_PRESETS : PRESETS;
        factoryGroup.innerHTML = '';
        Object.keys(src).forEach(function (id) {
          var opt = document.createElement('option');
          opt.value = id;
          opt.textContent = src[id].name || id;
          factoryGroup.appendChild(opt);
        });
      }

      group.innerHTML = '';
      var userPresets = this.getUserPresets();
      var ids = Object.keys(userPresets);

      if (ids.length === 0) {
        var emptyOpt = document.createElement('option');
        emptyOpt.value = '';
        emptyOpt.disabled = true;
        emptyOpt.textContent = t('(No user presets)');
        group.appendChild(emptyOpt);
      } else {
        ids.forEach(function (id) {
          var opt = document.createElement('option');
          opt.value = id;
          opt.textContent = userPresets[id].name || id;
          group.appendChild(opt);
        });
      }

      if (selectedKey) {
        select.value = selectedKey;
      }
      this.paintPresetButton();
    },

    /* The preset box is a button and a menu drawn over the select, which stays (hidden) as what holds the
       choice: a select cannot put a bin beside each of the user's presets. */
    paintPresetButton: function () {
      var select = document.getElementById('rack-preset-select');
      var label = document.getElementById('rack-preset-label');
      if (!select || !label) { return; }
      var opt = select.options[select.selectedIndex];
      label.textContent = opt ? opt.textContent : t('Custom');
    },

    presetMenuOpen: function () {
      var menu = document.getElementById('rack-preset-menu');
      return !!menu && !menu.classList.contains('hidden');
    },

    paintPresetMenu: function () {
      var menu = document.getElementById('rack-preset-menu');
      var select = document.getElementById('rack-preset-select');
      if (!menu || !select) { return; }
      var html = [];
      var esc = function (t) {
        return String(t).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
      };
      Array.prototype.forEach.call(select.querySelectorAll('optgroup'), function (group) {
        var mine = group.id === 'rack-user-presets-group';
        html.push('<div class="rack-preset-group">' + esc(group.label) + '</div>');
        Array.prototype.forEach.call(group.querySelectorAll('option'), function (opt) {
          if (opt.disabled) {
            html.push('<div class="rack-preset-empty">' + esc(opt.textContent) + '</div>');
            return;
          }
          html.push('<div class="rack-preset-item' + (mine ? ' mine' : '') + (opt.value === select.value ? ' current' : '') +
            '" role="option" data-preset="' + esc(opt.value) + '" aria-selected="' + (opt.value === select.value) + '">' +
            '<span class="rack-preset-name">' + esc(opt.textContent) + '</span>' +
            (mine ? '<button type="button" class="rack-preset-del" data-preset-del="' + esc(opt.value) + '" title="' + t('Delete this preset') + '"' +
              ' aria-label="' + t('Delete the preset {textContent}', { textContent: esc(opt.textContent) }) + '">' + TRASH_ICON + '</button>' : '') +
            '</div>');
        });
      });
      menu.innerHTML = html.join('');
    },

    openPresetMenu: function (open) {
      var menu = document.getElementById('rack-preset-menu');
      var btn = document.getElementById('rack-preset-btn');
      if (!menu) { return; }
      if (open) { this.paintPresetMenu(); }
      menu.classList.toggle('hidden', !open);
      if (btn) { btn.setAttribute('aria-expanded', open ? 'true' : 'false'); }
    },

    /* A user preset goes, after asking.  The sound does not change: a rack holding the preset deleted keeps its
       settings, and the box then says Custom. */
    deleteUserPreset: async function (key) {
      var userPresets = this.getUserPresets();
      if (!userPresets[key]) { return; }
      var name = userPresets[key].name || 'preset';
      var confirmed = typeof window.confirmModal === 'function'
        ? await window.confirmModal({
          title: t('Delete Preset'),
          message: t('Delete custom preset “{name}”?\n\nThis cannot be undone.', { name: name }),
          confirmText: t('Delete'),
          danger: true
        })
        : window.confirm(t('Delete custom preset "{name}"?', { name: name }));
      if (!confirmed) { return; }
      userPresets = this.getUserPresets();   // as they are now: the question may have waited
      delete userPresets[key];
      this.saveUserPresets(userPresets);
      this.rebuildPresetDropdown();
      this.syncPresetSelect();
      this.showToast(t('Deleted preset "{name}"', { name: name }));
    },

    showToast: function (msg) {
      if (typeof window.toast === 'function') {
        window.toast(msg, 'good');
      }
    },

    renderMarkup: function () {
      if (document.getElementById('rack-panel')) { return; }

      var html = [
        '<div id="rack-panel" class="rack-panel" role="region" aria-label="' + t('Mastering Rack') + '">',
        '  <div class="rack-chassis">',
        '    <!-- Top Rack Header -->',
        '    <div class="rack-header">',
        '      <div class="rack-ears left"><span class="screw"></span></div>',
        '      <div class="rack-title-block">',
        '        <span class="rack-drag-grip" title="' + t('Drag to move rack') + '"><svg viewBox="0 0 10 16" width="8" height="13" fill="currentColor" aria-hidden="true"><circle cx="2" cy="2" r="1.4"/><circle cx="8" cy="2" r="1.4"/><circle cx="2" cy="8" r="1.4"/><circle cx="8" cy="8" r="1.4"/><circle cx="2" cy="14" r="1.4"/><circle cx="8" cy="14" r="1.4"/></svg></span>',
        '        <span class="rack-badge" id="rack-badge">STUDIO</span>',
        '        <strong class="rack-title" id="rack-title">VINTAGE MASTERING RACK</strong>',
        '        <span class="rack-take-label" id="rack-take-name">' + t('No take selected') + '</span>',
        '        <button type="button" class="rack-head-btn hidden" id="rack-master-original-btn" title="' + t('Add the original recording to the library and open it in the Mastering Rack') + '">' + t('Master original') + '</button>',
        '      </div>',
        '      <div class="rack-header-tools">',
        '        <div class="rack-preset-wrap">',
        '          <span>PRESET:</span>',
        '          <button type="button" id="rack-preset-btn" class="rack-select rack-preset-btn" title="' + t('Load mastering preset') + '" aria-haspopup="listbox" aria-expanded="false"><span id="rack-preset-label">' + t('Flat / Transparent') + '</span><span class="rack-preset-caret" aria-hidden="true">▾</span></button>',
        '          <div id="rack-preset-menu" class="rack-preset-menu hidden" role="listbox"></div>',
        '          <select id="rack-preset-select" class="rack-select hidden" tabindex="-1" aria-hidden="true">',
        '            <option value="custom" hidden disabled>' + t('Custom') + '</option>',
        '            <optgroup id="rack-factory-presets-group" label="' + t('Factory Presets') + '">',
        '              <option value="default">' + t('Flat / Transparent') + '</option>',
        '              <option value="vintage_warmth">' + t('Vintage Tube Warmth') + '</option>',
        '              <option value="vocal_air">' + t('Vocal Air &amp; Glue') + '</option>',
        '              <option value="radio_master">' + t('Radio Ready Master') + '</option>',
        '              <option value="punchy_bass">' + t('Punchy Club &amp; Bass') + '</option>',
        '              <option value="acoustic_clarity">' + t('Acoustic Clarity') + '</option>',
        '              <option value="surround">' + t('Surround') + '</option>',
        '              <option value="yeufonic">' + t('Yeufonic') + '</option>',
        '            </optgroup>',
        '            <optgroup id="rack-user-presets-group" label="' + t('User Presets') + '">',
        '            </optgroup>',
        '          </select>',
        '        </div>',
        '        <button type="button" class="rack-head-btn" id="rack-save-preset-btn" title="' + t('Save current settings as a user preset') + '">' + t('+ Save Preset') + '</button>',
        '        <button type="button" class="rack-head-btn" id="rack-reset-btn" title="' + t('Reset all rack settings to flat') + '">' + t('Reset') + '</button>',
        '        <button type="button" class="rack-head-btn bypass-btn" id="rack-master-bypass" title="' + t('Toggle Master Bypass (A/B audition)') + '">',
        '          <span class="led-dot" id="rack-master-led"></span> BYPASS',
        '        </button>',
        '        <div class="rack-dsp-switch" id="rack-dsp-engine-switch" role="group" aria-label="DSP Engine">',
        '          <button type="button" class="rack-dsp-btn" data-engine="webaudio" title="Web Audio API DSP">WEBAUDIO</button>',
        '          <button type="button" class="rack-dsp-btn on" data-engine="wasm" title="Rust WASM Unified AudioWorklet DSP">WASM</button>',
        '        </div>',
        '        <button type="button" class="rack-head-btn dock-btn" id="rack-dock-btn" title="' + t('Float window (or drag header to move)') + '">' + t('Float') + '</button>',
        '        <button type="button" class="rack-head-btn" id="rack-fit-btn" title="' + t('Show the rack at full size, and scroll it') + '">' + t('Full size') + '</button>',
        '        <button type="button" class="rack-head-btn close-btn" id="rack-close-btn" title="' + t('Close Rack (Esc)') + '">&times;</button>',
        '      </div>',
        '      <div class="rack-ears right"><span class="screw"></span></div>',
        '    </div>',
        '    <div class="rack-bus-bar hidden" id="rack-bus-bar">',
        '      <div class="rack-bus-left">',
        '        <div class="rack-bus-seg" role="tablist" aria-label="' + t('Rack bus') + '">',
        '          <button type="button" class="rack-bus-btn active" data-bus="master" role="tab" aria-selected="true" title="' + t('Switch to Master bus') + '">' + t('Master') + '</button>',
        '          <button type="button" class="rack-bus-btn" data-bus="vocal" role="tab" aria-selected="false" title="' + t('Switch to Vocal bus') + '"><span class="rack-bus-dot hidden" id="rack-vocal-dot"></span>' + t('Vocal') + '</button>',
        '        </div>',
        '        <div class="rack-vocal-trims" id="rack-vocal-trims">',
        '          <div class="rack-trim-ctrl" title="' + t('Adjust vocal level relative to the backing track') + '">',
        '            <span class="rack-trim-lbl">' + t('Vocal level') + '</span>',
        '            <div class="rack-hfader" id="rack-vocal-level" role="slider" tabindex="0" aria-valuemin="-12" aria-valuemax="12" aria-valuenow="0" aria-valuetext="0.0 dB" aria-label="' + t('Vocal level') + '" data-min="-12" data-max="12">',
        '              <div class="rack-hfader-rail">',
        '                <div class="rack-hfader-ticks">',
        '                  <span class="rack-hfader-tick is-major" style="left:0%"></span>',
        '                  <span class="rack-hfader-tick" style="left:8.33%"></span>',
        '                  <span class="rack-hfader-tick" style="left:16.67%"></span>',
        '                  <span class="rack-hfader-tick is-major" style="left:25%"></span>',
        '                  <span class="rack-hfader-tick" style="left:33.33%"></span>',
        '                  <span class="rack-hfader-tick" style="left:41.67%"></span>',
        '                  <span class="rack-hfader-tick is-zero" style="left:50%"></span>',
        '                  <span class="rack-hfader-tick" style="left:58.33%"></span>',
        '                  <span class="rack-hfader-tick" style="left:66.67%"></span>',
        '                  <span class="rack-hfader-tick is-major" style="left:75%"></span>',
        '                  <span class="rack-hfader-tick" style="left:83.33%"></span>',
        '                  <span class="rack-hfader-tick" style="left:91.67%"></span>',
        '                  <span class="rack-hfader-tick is-major" style="left:100%"></span>',
        '                </div>',
        '                <div class="rack-hfader-slot"><div class="rack-hfader-fill"></div></div>',
        '                <div class="rack-hfader-cap"></div>',
        '              </div>',
        '            </div>',
        '            <span class="rack-trim-val" id="rack-vocal-level-val">0.0 dB</span>',
        '          </div>',
        '          <div class="rack-trim-ctrl" title="' + t('Adjust backing track level') + '">',
        '            <span class="rack-trim-lbl">' + t('Backing') + '</span>',
        '            <div class="rack-hfader" id="rack-backing-level" role="slider" tabindex="0" aria-valuemin="-12" aria-valuemax="6" aria-valuenow="0" aria-valuetext="0.0 dB" aria-label="' + t('Backing') + '" data-min="-12" data-max="6">',
        '              <div class="rack-hfader-rail">',
        '                <div class="rack-hfader-ticks">',
        '                  <span class="rack-hfader-tick is-major" style="left:0%"></span>',
        '                  <span class="rack-hfader-tick" style="left:11.11%"></span>',
        '                  <span class="rack-hfader-tick" style="left:22.22%"></span>',
        '                  <span class="rack-hfader-tick is-major" style="left:33.33%"></span>',
        '                  <span class="rack-hfader-tick" style="left:44.44%"></span>',
        '                  <span class="rack-hfader-tick" style="left:55.56%"></span>',
        '                  <span class="rack-hfader-tick is-zero" style="left:66.67%"></span>',
        '                  <span class="rack-hfader-tick" style="left:77.78%"></span>',
        '                  <span class="rack-hfader-tick" style="left:88.89%"></span>',
        '                  <span class="rack-hfader-tick is-major" style="left:100%"></span>',
        '                </div>',
        '                <div class="rack-hfader-slot"><div class="rack-hfader-fill"></div></div>',
        '                <div class="rack-hfader-cap"></div>',
        '              </div>',
        '            </div>',
        '            <span class="rack-trim-val" id="rack-backing-level-val">0.0 dB</span>',
        '          </div>',
        '          <button type="button" class="rack-head-btn rack-solo-btn" id="rack-vocal-solo" aria-pressed="false" title="' + t('Solo the vocal during playback (never baked into exports)') + '">' + t('Solo') + '</button>',
        '        </div>',
        '      </div>',
        '      <div class="rack-vocal-status hidden" id="rack-vocal-status">',
        '        <span class="rack-vocal-status-text" id="rack-vocal-status-text"></span>',
        '        <button type="button" class="rack-head-btn hidden" id="rack-vocal-make-stems">' + t('Make stems') + '</button>',
        '      </div>',
        '    </div>',

        '    <!-- Rack Modules Container -->',
        '    <div class="rack-bay">',

        '      <!-- MODULE 0: DS-201 NOISE SUPPRESSOR & GATE -->',
        '      <div class="rack-unit unit-gate gate-off" id="unit-gate">',
        '        <div class="unit-bar">',
        '          <div class="unit-brand"><span class="screw-mini"></span> DS-201 NOISE SUPPRESSOR &amp; GATE <span class="screw-mini"></span></div>',
        '          <div class="unit-bar-right gate-bar-tools">',
        '            <div class="gate-preset-bar" title="' + t('Select DS-201 noise suppressor & gate preset') + '">',
        '              <button type="button" class="gate-step-btn" id="gate-preset-prev" title="' + t('Previous preset') + '" aria-label="' + t('Previous preset') + '">&#x2039;</button>',
        '              <select id="gate-preset-select" class="gate-preset-select" aria-label="' + t('Noise suppressor preset') + '">' + gatePresetOptionsHtml() + '</select>',
        '              <button type="button" class="gate-step-btn" id="gate-preset-next" title="' + t('Next preset') + '" aria-label="' + t('Next preset') + '">&#x203A;</button>',
        '            </div>',
        '            <button type="button" class="unit-toggle" id="toggle-gate" title="' + t('Toggle DS-201 Noise Suppressor & Gate in/out') + '"><span class="led"></span> OUT</button>',
        '          </div>',
        '        </div>',
        '        <div class="unit-faceplate gate-faceplate">',

        '          <!-- Bay 1: Broadband De-Noiser -->',
        '          <div class="gate-sec gate-sec-denoise">',
        '            <div class="gate-sec-head">',
        '              <button type="button" class="gate-sub-toggle active" id="gate-btn-denoise" aria-pressed="true" title="' + t('Toggle music-safe broadband de-noiser (continuous hiss, hum & room air)') + '">',
        '                <span class="gate-ind-led" id="gate-led-denoise"></span><span>' + t('DE-NOISER') + '</span>',
        '              </button>',
        '              <div class="gate-seg" role="group" aria-label="' + t('De-noiser spectral focus') + '">',
        '                <button type="button" class="gate-seg-btn" data-gate-focus="hiss" title="' + t('Hiss: Targets high-frequency tape, mic, and air hiss while leaving bass and mids untouched') + '">' + t('HISS') + '</button>',
        '                <button type="button" class="gate-seg-btn active" data-gate-focus="broad" title="' + t('Broadband: Cleans room air and stem background noise across the full spectrum') + '">' + t('BROAD') + '</button>',
        '                <button type="button" class="gate-seg-btn" data-gate-focus="hum_hiss" title="' + t('Hum + Hiss: Targets 50/60 Hz mains hum, rumble, and upper hiss while protecting the vocal core') + '">' + t('HUM+HISS') + '</button>',
        '              </div>',
        '            </div>',
        '            <div class="gate-sec-body">',
        '              <div class="gate-knob" data-gate-knob="denoiseAmount" title="' + t('Suppress (0-100%): Depth of adaptive broadband noise floor reduction') + '">',
        '                <div class="gate-knob-dial"><div class="gate-knob-cap"></div><div class="gate-knob-ptr"></div></div>',
        '                <span class="gate-knob-name">' + t('SUPPRESS') + '</span><span class="gate-knob-val">40%</span>',
        '              </div>',
        '              <div class="gate-knob" data-gate-knob="denoiseFloor" title="' + t('Floor (-75 to -20 dB): Noise sensitivity ceiling below which steady hiss/hum is suppressed') + '">',
        '                <div class="gate-knob-dial"><div class="gate-knob-cap"></div><div class="gate-knob-ptr"></div></div>',
        '                <span class="gate-knob-name">' + t('FLOOR') + '</span><span class="gate-knob-val">-48 dB</span>',
        '              </div>',
        '              <div class="gate-meter-card" title="' + t('Broadband De-Noiser Reduction (dB)') + '">',
        '                <div class="gate-meter-top"><span class="gate-meter-lbl">' + t('SUPPRESS') + '</span><span class="gate-meter-val" id="gate-dn-val">0.0 dB</span></div>',
        '                <div class="gate-led-bar dn-bar" id="gate-dn-leds">',
        '                  <span class="gate-led-seg" data-db="1"></span><span class="gate-led-seg" data-db="2"></span><span class="gate-led-seg" data-db="4"></span><span class="gate-led-seg" data-db="6"></span><span class="gate-led-seg" data-db="9"></span><span class="gate-led-seg" data-db="12"></span><span class="gate-led-seg" data-db="15"></span><span class="gate-led-seg" data-db="18"></span>',
        '                </div>',
        '              </div>',
        '            </div>',
        '          </div>',

        '          <!-- Bay 2: Sidechain Key Filter -->',
        '          <div class="gate-sec gate-sec-key">',
        '            <div class="gate-sec-head">',
        '              <span class="gate-sec-title">' + t('KEY FILTER') + '</span>',
        '              <button type="button" class="gate-listen-btn" id="gate-btn-listen" aria-pressed="false" title="' + t('Key Listen: Solo the filtered sidechain trigger signal to dial in Lo/Hi Cut (never baked into exports)') + '">',
        '                <span class="led"></span><span>' + t('KEY LISTEN') + '</span>',
        '              </button>',
        '            </div>',
        '            <div class="gate-sec-body">',
        '              <div class="gate-knob" data-gate-knob="scHpf" title="' + t('Sidechain Lo Cut (20 Hz - 2 kHz): Rejects low kick/bass bleed from falsely opening the gate') + '">',
        '                <div class="gate-knob-dial"><div class="gate-knob-cap"></div><div class="gate-knob-ptr"></div></div>',
        '                <span class="gate-knob-name">' + t('LO CUT') + '</span><span class="gate-knob-val">80 Hz</span>',
        '              </div>',
        '              <div class="gate-knob" data-gate-knob="scLpf" title="' + t('Sidechain Hi Cut (500 Hz - 20 kHz): Rejects hi-hat/cymbal bleed from falsely opening the gate') + '">',
        '                <div class="gate-knob-dial"><div class="gate-knob-cap"></div><div class="gate-knob-ptr"></div></div>',
        '                <span class="gate-knob-name">' + t('HI CUT') + '</span><span class="gate-knob-val">12 kHz</span>',
        '              </div>',
        '            </div>',
        '          </div>',

        '          <!-- Bay 3: Noise Gate / Downward Expander -->',
        '          <div class="gate-sec gate-sec-dyn">',
        '            <div class="gate-sec-head">',
        '              <div class="gate-dyn-left">',
        '                <button type="button" class="gate-sub-toggle active" id="gate-btn-gate" aria-pressed="true" title="' + t('Toggle noise gate / downward expander (silences & bleed between phrases)') + '">',
        '                  <span class="gate-ind-led" id="gate-led-gate"></span><span>' + t('DYNAMICS') + '</span>',
        '                </button>',
        '                <div class="gate-seg" role="group" aria-label="' + t('Dynamics mode') + '">',
        '                  <button type="button" class="gate-seg-btn active" data-gate-mode="expander" title="' + t('Downward Expander: Smooth, natural soft-knee reduction below threshold') + '">' + t('EXPANDER') + '</button>',
        '                  <button type="button" class="gate-seg-btn" data-gate-mode="gate" title="' + t('Noise Gate: Dual-threshold hysteresis gate for tight silence between phrases') + '">' + t('GATE') + '</button>',
        '                </div>',
        '              </div>',
        '              <div class="gate-traffic" title="' + t('Gate envelope state: Closed (attenuating), Hold, Open (passing audio)') + '">',
        '                <span class="gate-lamp"><span class="lamp-dot red" id="gate-lamp-closed"></span>' + t('CLOSED') + '</span>',
        '                <span class="gate-lamp"><span class="lamp-dot amber" id="gate-lamp-hold"></span>' + t('HOLD') + '</span>',
        '                <span class="gate-lamp"><span class="lamp-dot green" id="gate-lamp-open"></span>' + t('OPEN') + '</span>',
        '              </div>',
        '            </div>',
        '            <div class="gate-sec-body gate-dyn-body">',
        '              <div class="gate-knob" data-gate-knob="threshold" title="' + t('Threshold (-75 to -5 dB): Signal level above which the gate/expander opens') + '">',
        '                <div class="gate-knob-dial"><div class="gate-knob-cap"></div><div class="gate-knob-ptr"></div></div>',
        '                <span class="gate-knob-name">' + t('THRESH') + '</span><span class="gate-knob-val">-42 dB</span>',
        '              </div>',
        '              <div class="gate-knob" data-gate-knob="range" title="' + t('Range (-80 to 0 dB): Maximum attenuation floor when closed (-20 dB tucks bleed naturally; -80 dB mutes completely)') + '">',
        '                <div class="gate-knob-dial"><div class="gate-knob-cap"></div><div class="gate-knob-ptr"></div></div>',
        '                <span class="gate-knob-name">' + t('RANGE') + '</span><span class="gate-knob-val">-24 dB</span>',
        '              </div>',
        '              <div class="gate-knob" data-gate-knob="slope" id="gate-knob-slope" title="' + t('Expander Ratio (1.5:1 - 20:1) in Expander mode, or Close Hysteresis (0 - 12 dB) in Gate mode') + '">',
        '                <div class="gate-knob-dial"><div class="gate-knob-cap"></div><div class="gate-knob-ptr"></div></div>',
        '                <span class="gate-knob-name" id="gate-slope-lbl">' + t('RATIO') + '</span><span class="gate-knob-val">3:1</span>',
        '              </div>',
        '              <div class="gate-knob" data-gate-knob="attack" title="' + t('Attack (0.2 - 50 ms): How fast the gate opens on incoming transients') + '">',
        '                <div class="gate-knob-dial"><div class="gate-knob-cap"></div><div class="gate-knob-ptr"></div></div>',
        '                <span class="gate-knob-name">' + t('ATTACK') + '</span><span class="gate-knob-val">2.0 ms</span>',
        '              </div>',
        '              <div class="gate-knob" data-gate-knob="hold" title="' + t('Hold (0 - 500 ms): Keeps the gate open after signal drops to preserve natural note tails') + '">',
        '                <div class="gate-knob-dial"><div class="gate-knob-cap"></div><div class="gate-knob-ptr"></div></div>',
        '                <span class="gate-knob-name">' + t('HOLD') + '</span><span class="gate-knob-val">45 ms</span>',
        '              </div>',
        '              <div class="gate-knob" data-gate-knob="release" title="' + t('Release (10 ms - 1.5 s): Smooth decay rate from open to the Range floor') + '">',
        '                <div class="gate-knob-dial"><div class="gate-knob-cap"></div><div class="gate-knob-ptr"></div></div>',
        '                <span class="gate-knob-name">' + t('RELEASE') + '</span><span class="gate-knob-val">180 ms</span>',
        '              </div>',
        '              <div class="gate-meter-card" title="' + t('Gate / Expander Attenuation (dB)') + '">',
        '                <div class="gate-meter-top"><span class="gate-meter-lbl">' + t('ATTEN') + '</span><span class="gate-meter-val amber" id="gate-gr-val">0.0 dB</span></div>',
        '                <div class="gate-led-bar gr-bar" id="gate-gr-leds">',
        '                  <span class="gate-led-seg" data-db="1"></span><span class="gate-led-seg" data-db="3"></span><span class="gate-led-seg" data-db="6"></span><span class="gate-led-seg" data-db="10"></span><span class="gate-led-seg" data-db="15"></span><span class="gate-led-seg" data-db="20"></span><span class="gate-led-seg" data-db="30"></span><span class="gate-led-seg" data-db="45"></span>',
        '                </div>',
        '              </div>',
        '            </div>',
        '          </div>',

        '        </div>',
        '      </div>',

        '      <!-- MODULE 1: 1073 EQUALIZER (No company name/logo) -->',
        '      <div class="rack-unit unit-eq unit-1073" id="unit-eq">',
        '        <div class="unit-bar">',
        '          <div class="unit-brand"><span class="screw-mini"></span> 1073 EQUALIZER <span class="screw-mini"></span></div>',
        '          <div class="unit-bar-right unit-bar-actions">',
        '            <button type="button" class="unit-toggle on" id="toggle-eq" title="' + t('Toggle EQ in/out') + '"><span class="led"></span> IN</button>',
        '          </div>',
        '        </div>',
        '        <div class="unit-faceplate dpx-faceplate">',

        '          <!-- 1. Gain Knob -->',
        '          <div class="dpx-sec dpx-gain-sec">',
        '            <div class="knob-wrap marconi-wrap" data-param="eq.preGain" data-min="-15" data-max="20" data-step="1" data-default="0" data-unit="dB" title="' + t('Gain / Drive: Preamp saturation stage (-15 dB to +20 dB)') + '">',
        '              <div class="marconi-dial red"><div class="marconi-wing"></div><div class="marconi-stripe"></div><div class="marconi-cap"></div></div>',
        '              <span class="knob-name">GAIN</span>',
        '              <span class="knob-val">0 dB</span>',
        '            </div>',
        '          </div>',

        '          <!-- 2. High Shelf (12 kHz fixed) -->',
        '          <div class="dpx-sec dpx-hf-sec">',
        '            <div class="filter-symbol high-shelf" title="' + t('High Shelf: Fixed 12 kHz boost/cut') + '">&#x2500;&#x256D;</div>',
        '            <div class="knob-wrap" data-param="eq.highGain" data-min="-16" data-max="16" data-step="0.5" data-default="0" data-unit="dB" title="' + t('High Shelf Gain: 12 kHz (&plusmn;16 dB)') + '">',
        '              <div class="knob-dial knob-neve-grey"><div class="knob-cap"></div><div class="knob-line"></div></div>',
        '              <span class="knob-name">' + t('HIGH 12k') + '</span>',
        '              <span class="knob-val">0 dB</span>',
        '            </div>',
        '          </div>',

        '          <!-- 3. Mid Band (Stepped Frequency + Gain) -->',
        '          <div class="dpx-sec dpx-mid-sec">',
        '            <div class="filter-symbol mid-bell" title="' + t('Mid Band: Parametric bell filter') + '">&#x2500;&#x256D;&#x256E;&#x2500;</div>',
        '            <div class="dpx-concentric-group">',
        '              <div class="knob-wrap concentric-outer" data-param="eq.midFreq" data-default="3" data-values="OFF,360,700,1600,3200,4800,7200" data-labels="OFF,0.36k,0.7k,1.6k,3.2k,4.8k,7.2k" title="' + t('Mid Frequency: Stepped bell center (OFF, 0.36k to 7.2k Hz)') + '">',
        '                <div class="skirt-dial"><div class="skirt-ring"><div class="skirt-pointer"></div></div></div>',
        '                <span class="knob-name">FREQ</span>',
        '                <span class="knob-val">1.6 kHz</span>',
        '              </div>',
        '              <div class="knob-wrap concentric-inner" data-param="eq.midGain" data-min="-18" data-max="18" data-step="0.5" data-default="0" data-unit="dB" title="' + t('Mid Gain: Peaking boost/cut (&plusmn;18 dB)') + '">',
        '                <div class="knob-dial knob-neve-grey small"><div class="knob-cap"></div><div class="knob-line"></div></div>',
        '                <span class="knob-name">GAIN</span>',
        '                <span class="knob-val">0 dB</span>',
        '              </div>',
        '            </div>',
        '          </div>',

        '          <!-- 4. Low Shelf (Stepped Frequency + Gain) -->',
        '          <div class="dpx-sec dpx-lf-sec">',
        '            <div class="filter-symbol low-shelf" title="' + t('Low Shelf: Low frequency shelf filter') + '">&#x256D;&#x2500;</div>',
        '            <div class="dpx-concentric-group">',
        '              <div class="knob-wrap concentric-outer" data-param="eq.lowFreq" data-default="2" data-values="OFF,35,60,110,220" data-labels="OFF,35 Hz,60 Hz,110 Hz,220 Hz" title="' + t('Low Shelf Frequency: Stepped cutoff (OFF, 35 to 220 Hz)') + '">',
        '                <div class="skirt-dial"><div class="skirt-ring"><div class="skirt-pointer"></div></div></div>',
        '                <span class="knob-name">FREQ</span>',
        '                <span class="knob-val">60 Hz</span>',
        '              </div>',
        '              <div class="knob-wrap concentric-inner" data-param="eq.lowGain" data-min="-16" data-max="16" data-step="0.5" data-default="0" data-unit="dB" title="' + t('Low Shelf Gain: Low boost/cut (&plusmn;16 dB)') + '">',
        '                <div class="knob-dial knob-neve-grey small"><div class="knob-cap"></div><div class="knob-line"></div></div>',
        '                <span class="knob-name">GAIN</span>',
        '                <span class="knob-val">0 dB</span>',
        '              </div>',
        '            </div>',
        '          </div>',

        '          <!-- 5. High Pass Filter (Blue Fluted Marconi Knob) -->',
        '          <div class="dpx-sec dpx-hpf-sec">',
        '            <div class="filter-symbol hpf-symbol" title="' + t('High Pass: Low cut filter') + '">&#x250C;&#x2500;</div>',
        '            <div class="knob-wrap marconi-wrap" data-param="eq.hp" data-default="0" data-values="20,50,80,160,300" data-labels="OFF,50 Hz,80 Hz,160 Hz,300 Hz" title="' + t('High Pass Filter: Stepped low cut (OFF, 50, 80, 160, 300 Hz)') + '">',
        '              <div class="marconi-dial blue"><div class="marconi-wing"></div><div class="marconi-stripe"></div><div class="marconi-cap"></div></div>',
        '              <span class="knob-name">HPF</span>',
        '              <span class="knob-val">OFF</span>',
        '            </div>',
        '          </div>',

        '          <!-- 6. Chiclet Switches (Phase, EQ) -->',
        '          <div class="dpx-sec dpx-switch-sec">',
        '            <div class="dpx-chiclets vertical">',
        '              <button type="button" class="dpx-btn" id="dpx-btn-phase" title="' + t('Phase Invert (&Oslash;): Flips audio polarity 180&deg;') + '"><span>&Oslash;</span></button>',
        '              <button type="button" class="dpx-btn active" id="dpx-btn-eq" title="' + t('EQ In/Out (EQL): Toggles 1073 equalizer circuit on/off') + '"><span class="btn-led amber"></span><span>EQL</span></button>',
        '            </div>',
        '          </div>',

        '          <!-- 7. Output Level & 7-Segment LED Meter -->',
        '          <div class="dpx-sec dpx-output-sec">',
        '            <div class="dpx-status-leds">',
        '              <div class="status-led-item" title="' + t('Input signal detected') + '"><span class="mini-led red" id="dpx-led-ip"></span><span class="lbl">I/P</span></div>',
        '              <div class="status-led-item" title="' + t('EQ circuit active') + '"><span class="mini-led amber on" id="dpx-led-eq"></span><span class="lbl">EQ</span></div>',
        '              <div class="status-led-item" title="' + t('Output signal present') + '"><span class="mini-led green on" id="dpx-led-op"></span><span class="lbl">O/P</span></div>',
        '            </div>',
        '            <div class="knob-wrap" data-param="eq.outLevel" data-min="-12" data-max="12" data-step="0.5" data-default="0" data-unit="dB" title="' + t('Output Trim: Channel level adjustment (&plusmn;12 dB)') + '">',
        '              <div class="knob-dial knob-neve-grey small"><div class="knob-cap"></div><div class="knob-line"></div></div>',
        '              <span class="knob-name">LEVEL</span>',
        '              <span class="knob-val">0 dB</span>',
        '            </div>',
        '            <div class="dpx-ladder-wrap" title="' + t('Output Peak Meter (dB)') + '">',
        '              <div class="dpx-ladder" id="dpx-led-ladder">',
        '                <div class="ladder-col"><span class="ladder-led green" data-db="-30"></span><span class="ladder-lbl">-30</span></div>',
        '                <div class="ladder-col"><span class="ladder-led green" data-db="-10"></span><span class="ladder-lbl">-10</span></div>',
        '                <div class="ladder-col"><span class="ladder-led yellow" data-db="0"></span><span class="ladder-lbl">0</span></div>',
        '                <div class="ladder-col"><span class="ladder-led yellow" data-db="5"></span><span class="ladder-lbl">+5</span></div>',
        '                <div class="ladder-col"><span class="ladder-led red" data-db="14"></span><span class="ladder-lbl">+14</span></div>',
        '                <div class="ladder-col"><span class="ladder-led red" data-db="18"></span><span class="ladder-lbl">+18</span></div>',
        '                <div class="ladder-col"><span class="ladder-led red" data-db="24"></span><span class="ladder-lbl">+24</span></div>',
        '              </div>',
        '            </div>',
        '          </div>',

        '          <!-- 8. Right Badge -->',
        '          <div class="dpx-sec dpx-badge-sec">',
        '            <div class="dpx-badge-plate">',
        '              <div class="dpx-badge-model">1073</div>',
        '              <div class="dpx-badge-desc">EQUALIZER</div>',
        '            </div>',
        '          </div>',

        '        </div>',
        '      </div>',

        '      <!-- PARAMETRIC EQUALIZER: a graph of five bands, each a node to drag -->',
        '      <div class="rack-unit unit-peq" id="unit-peq">',
        '        <div class="unit-bar">',
        '          <div class="unit-brand"><span class="screw-mini"></span> PARAMETRIC EQUALIZER <span class="screw-mini"></span></div>',
        '          <div class="unit-bar-actions">',
        '            <button type="button" class="unit-toggle" id="toggle-peq" title="' + t('Toggle the parametric equalizer in/out') + '"><span class="led"></span> OUT</button>',
        '          </div>',
        '        </div>',
        '        <div class="peq-screen">',
        '          <div class="peq-graph">',
        '            <canvas id="peq-canvas" class="peq-canvas" title="' + t('Drag a band to set its frequency and gain. The wheel sets its width. Double-click to reset it.') + '"></canvas>',
        '            <button type="button" class="peq-range" id="peq-range" title="' + t('How many decibels the graph shows') + '">&plusmn;12 dB</button>',
        '          </div>',
        '          <div class="peq-strip" id="peq-strip">',
        '            <div class="peq-dots" id="peq-dots" role="group" aria-label="' + t('Band') + '"></div>',
        '            <button type="button" class="peq-power" id="peq-band-on" title="' + t('Switch this band on or off') + '" aria-label="' + t('Band on or off') + '">',
        '              <svg viewBox="0 0 24 24" width="15" height="15" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" aria-hidden="true"><path d="M12 3v8"/><path d="M6.3 6.8a8 8 0 1 0 11.4 0"/></svg>',
        '            </button>',
        '            <div class="peq-types" id="peq-types" role="group" aria-label="' + t('Kind of filter') + '"></div>',
        '            <button type="button" class="peq-flat" id="peq-flat" title="' + t('Flat: every band back to 0 dB, and the cuts and notches off. Each band stays where it is') + '">',
        '              <svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M3 12h18"/></svg>',
        '              <span>FLAT</span>',
        '            </button>',
        '            <div class="knob-wrap dummy-knob peq-knob" data-peq="freq" title="' + t('Frequency') + '">',
        '              <div class="knob-dial small"><div class="knob-pointer"></div></div>',
        '              <span class="knob-name">FREQ</span><span class="knob-val">1 kHz</span>',
        '            </div>',
        '            <div class="knob-wrap dummy-knob peq-knob" data-peq="gain" title="' + t('Gain') + '">',
        '              <div class="knob-dial small"><div class="knob-pointer"></div></div>',
        '              <span class="knob-name">GAIN</span><span class="knob-val">0 dB</span>',
        '            </div>',
        '            <div class="knob-wrap dummy-knob peq-knob" data-peq="q" title="' + t('Width (Q): higher is narrower') + '">',
        '              <div class="knob-dial small"><div class="knob-pointer"></div></div>',
        '              <span class="knob-name">Q</span><span class="knob-val">1.0</span>',
        '            </div>',
        '          </div>',
        '        </div>',
        '      </div>',

        '      <!-- MODULE 2: PEAK LIMITING AMPLIFIER -->',
        '      <div class="rack-unit unit-comp" id="unit-comp">',
        '        <div class="unit-bar">',
        '          <div class="unit-brand"><span class="screw-mini"></span> 76-LN PEAK LIMITING AMPLIFIER <span class="screw-mini"></span></div>',
        '          <div class="unit-bar-actions">',
        '            <button type="button" class="unit-toggle on" id="toggle-comp" title="' + t('Toggle Compressor on/off') + '"><span class="led"></span> IN</button>',
        '          </div>',
        '        </div>',
        '        <div class="unit-faceplate">',
        '          <div class="knob-group">',
        '            <div class="knob-wrap" data-param="comp.threshold" data-min="-45" data-max="0" data-step="1" data-default="-18" data-unit="dB">',
        '              <div class="knob-dial large"><div class="knob-pointer"></div></div>',
        '              <span class="knob-name">THRESHOLD</span>',
        '              <span class="knob-val">-18 dB</span>',
        '            </div>',
        '            <div class="knob-wrap" data-param="comp.makeup" data-min="-6" data-max="30" data-step="0.5" data-default="6" data-unit="dB" title="' + t('Output: all the gain the compressor adds (-6 dB to +30 dB). Double-click for +6 dB, where Reset leaves it') + '">',
        '              <div class="knob-dial large"><div class="knob-pointer"></div></div>',
        '              <span class="knob-name">OUTPUT</span>',
        '              <span class="knob-val">0 dB</span>',
        '            </div>',
        '          </div>',

        '          <!-- Backlit Analog VU Meter -->',
        '          <div class="vu-meter-box" title="' + t('Analog Gain Reduction (dB)') + '">',
        '            <div class="vu-glass">',
        '              <canvas id="vu-canvas" width="200" height="110"></canvas>',
        '              <div class="vu-label">GAIN REDUCTION</div>',
        '            </div>',
        '          </div>',

        '          <!-- Push Button Ratios -->',
        '          <div class="ratio-bank">',
        '            <span class="ratio-title">RATIO</span>',
        '            <div class="ratio-buttons" id="comp-ratios">',
        '              <button type="button" class="ratio-btn" data-ratio="2">2:1</button>',
        '              <button type="button" class="ratio-btn on" data-ratio="4">4:1</button>',
        '              <button type="button" class="ratio-btn" data-ratio="8">8:1</button>',
        '              <button type="button" class="ratio-btn" data-ratio="12">12:1</button>',
        '              <button type="button" class="ratio-btn" data-ratio="20">20:1</button>',
        '              <button type="button" class="ratio-btn" data-ratio="all">ALL</button>',
        '            </div>',
        '          </div>',

        '          <div class="knob-group separator">',
        '            <div class="knob-wrap" data-param="comp.attack" data-min="0.001" data-max="0.08" data-step="0.002" data-default="0.015" data-unit="s" data-display="ms">',
        '              <div class="knob-dial"><div class="knob-pointer"></div></div>',
        '              <span class="knob-name">ATTACK</span>',
        '              <span class="knob-val">15 ms</span>',
        '            </div>',
        '            <div class="knob-wrap" data-param="comp.release" data-min="0.05" data-max="1.2" data-step="0.05" data-default="0.25" data-unit="s" data-display="ms">',
        '              <div class="knob-dial"><div class="knob-pointer"></div></div>',
        '              <span class="knob-name">RELEASE</span>',
        '              <span class="knob-val">250 ms</span>',
        '            </div>',
        '            <div class="knob-wrap" data-param="comp.mix" data-min="0" data-max="1" data-step="0.05" data-default="1" data-unit="" data-display="pct">',
        '              <div class="knob-dial"><div class="knob-pointer"></div></div>',
        '              <span class="knob-name">MIX</span>',
        '              <span class="knob-val">100%</span>',
        '            </div>',
        '          </div>',
        '        </div>',
        '      </div>',

        '      <!-- MODULE 2b: 501 CHORUS ECHO -->',
        '      <div class="rack-unit unit-echo" id="unit-echo">',
        '        <div class="unit-bar">',
        '          <div class="unit-brand"><span class="screw-mini"></span> 501 CHORUS ECHO <span class="screw-mini"></span></div>',
        '          <div class="unit-bar-right echo-bar-tools">',
        '            <div class="echo-preset-bar" role="group" aria-label="' + t('501 Chorus Echo presets') + '">',
        '              <button type="button" class="echo-step-btn" id="echo-preset-prev" title="' + t('Previous 501 preset') + '" aria-label="' + t('Previous 501 preset') + '">&lsaquo;</button>',
        '              <select id="echo-preset-select" class="echo-preset-select" title="' + t('Load a 501 Chorus Echo preset') + '">' + echoPresetOptionsHtml() + '</select>',
        '              <button type="button" class="echo-step-btn" id="echo-preset-next" title="' + t('Next 501 preset') + '" aria-label="' + t('Next 501 preset') + '">&rsaquo;</button>',
        '            </div>',
        '            <button type="button" class="unit-toggle" id="toggle-echo" title="' + t('Toggle 501 Chorus Echo in/out') + '"><span class="led"></span> OUT</button>',
        '          </div>',
        '        </div>',
        '        <div class="unit-faceplate echo-faceplate">',
        '          <div class="echo-col echo-col-left">',
        '            <div class="echo-meter-box" title="' + t('Tape Input Level Meter (-12 dB to +2 dB)') + '">',
        '              <div class="echo-meter-top">',
        '                <span class="echo-silk-lbl">LEVEL</span>',
        '                <button type="button" class="echo-mini-switch active" id="echo-btn-direct" title="' + t('Direct Signal ON/OFF: switch OFF to hear only the wet chorus, echo, and spring reverb') + '">DIRECT ON</button>',
        '              </div>',
        '              <div class="echo-level-bar" id="echo-level-leds">',
        '                <span class="echo-led-seg" data-db="-24"></span><span class="echo-led-seg" data-db="-18"></span>',
        '                <span class="echo-led-seg" data-db="-15"></span><span class="echo-led-seg" data-db="-12"></span>',
        '                <span class="echo-led-seg" data-db="-9"></span><span class="echo-led-seg" data-db="-6"></span>',
        '                <span class="echo-led-seg" data-db="-3"></span><span class="echo-led-seg" data-db="0"></span>',
        '                <span class="echo-led-seg peak" data-db="1"></span><span class="echo-led-seg peak" data-db="2"></span>',
        '              </div>',
        '              <div class="echo-meter-scale"><span>-12</span><span>0 dB</span><span>+2</span></div>',
        '            </div>',
        '            <div class="echo-push-bank" role="group" aria-label="' + t('501 effect switches') + '">',
        '              <button type="button" class="echo-push-btn" id="echo-btn-chorus" aria-pressed="false" title="' + t('Toggle classic 501 stereo chorus') + '">CHORUS</button>',
        '              <button type="button" class="echo-push-btn active" id="echo-btn-echo" aria-pressed="true" title="' + t('Toggle multi-head tape echo') + '">ECHO</button>',
        '              <button type="button" class="echo-push-btn" id="echo-btn-sos" aria-pressed="false" title="' + t('Toggle Sound-on-Sound long tape head (0.55 s to 1.8 s)') + '">S on S</button>',
        '            </div>',
        '          </div>',
        '          <div class="echo-sec echo-sec-chorus">',
        '            <div class="echo-banner"><span class="echo-ind-led" id="echo-led-chorus"></span><span>CHORUS</span></div>',
        '            <div class="echo-sec-body">',
        '              <div class="echo-knob" data-echo-knob="chorusIntensity" title="' + t('Chorus Intensity: depth and mix of the 501 stereo BBD chorus. Double-click to reset') + '">',
        '                <div class="echo-knob-dial"><div class="echo-knob-cap"></div><div class="echo-knob-ptr"></div></div>',
        '                <span class="echo-knob-name">INTENSITY</span>',
        '                <span class="echo-knob-val">45%</span>',
        '              </div>',
        '            </div>',
        '          </div>',
        '          <div class="echo-sec echo-sec-tape">',
        '            <div class="echo-banner-pair">',
        '              <div class="echo-banner"><span class="echo-ind-led on" id="echo-led-echo"></span><span>ECHO</span></div>',
        '              <div class="echo-banner"><span class="echo-ind-led" id="echo-led-sos"></span><span>S on S</span></div>',
        '            </div>',
        '            <div class="echo-tape-grid">',
        '              <div class="echo-knob echo-knob-mode" data-echo-knob="mode" title="' + t('Echo Mode (1-6): playback head combinations (1=PB1, 2=PB2, 3=PB3, 4=PB1+PB3, 5=PB2+PB3, 6=All 3)') + '">',
        '                <div class="echo-knob-dial"><div class="echo-knob-cap"></div><div class="echo-knob-ptr"></div></div>',
        '                <span class="echo-knob-name">MODE</span>',
        '                <span class="echo-knob-val">1: PB1</span>',
        '              </div>',
        '              <div class="echo-knob" data-echo-knob="echoVolume" title="' + t('Echo / Sound-on-Sound wet volume. Double-click to reset') + '">',
        '                <div class="echo-knob-dial"><div class="echo-knob-cap"></div><div class="echo-knob-ptr"></div></div>',
        '                <span class="echo-knob-name">VOLUME</span>',
        '                <span class="echo-knob-val">35%</span>',
        '              </div>',
        '              <div class="echo-knob" data-echo-knob="intensity" title="' + t('Echo / S on S Intensity: number of tape repeats (feedback). Double-click to reset') + '">',
        '                <div class="echo-knob-dial"><div class="echo-knob-cap"></div><div class="echo-knob-ptr"></div></div>',
        '                <span class="echo-knob-name">INTENSITY</span>',
        '                <span class="echo-knob-val">40%</span>',
        '              </div>',
        '              <div class="echo-knob" data-echo-knob="repeatRate" title="' + t('Repeat Rate: tape speed (delay time), or note division when BPM Sync is on. Double-click to reset') + '">',
        '                <div class="echo-knob-dial"><div class="echo-knob-cap"></div><div class="echo-knob-ptr"></div></div>',
        '                <span class="echo-knob-name">REPEAT RATE</span>',
        '                <span class="echo-knob-val">116 ms</span>',
        '              </div>',
        '              <div class="echo-tape-switches">',
        '                <button type="button" class="echo-mini-switch active" id="echo-btn-repeat-mode" title="' + t('Switch between REPEAT (feedback echoes) and SINGLE (one-shot slapback delay)') + '">REPEAT</button>',
        '                <div class="echo-sync-row">',
        '                  <button type="button" class="echo-mini-switch" id="echo-btn-sync" aria-pressed="false" title="' + t('Sync tape repeat rate to the take tempo (BPM)') + '">SYNC</button>',
        '                  <input type="number" class="echo-bpm-input" id="echo-bpm-input" min="40" max="240" step="1" value="120" title="' + t('Tempo (BPM) used when BPM Sync is on') + '" aria-label="' + t('Echo Sync BPM') + '">',
        '                </div>',
        '              </div>',
        '            </div>',
        '          </div>',
        '          <div class="echo-sec echo-sec-reverb">',
        '            <div class="echo-rev-header">',
        '              <div class="echo-banner echo-banner-reverb"><span>REVERB</span></div>',
        '              <div class="echo-model-plate"><span class="echo-model-series">CHORUS ECHO</span><span class="echo-model-num">501</span></div>',
        '            </div>',
        '            <div class="echo-rev-grid">',
        '              <div class="echo-knob" data-echo-knob="reverbVolume" title="' + t('3-Spring Tank Reverb Volume (0% is off). Double-click to reset') + '">',
        '                <div class="echo-knob-dial"><div class="echo-knob-cap"></div><div class="echo-knob-ptr"></div></div>',
        '                <span class="echo-knob-name">VOLUME</span>',
        '                <span class="echo-knob-val">OFF</span>',
        '              </div>',
        '              <div class="echo-tone-group">',
        '                <span class="echo-tone-lbl">TONE</span>',
        '                <div class="echo-tone-knobs">',
        '                  <div class="echo-knob" data-echo-knob="bass" title="' + t('Wet Echo &amp; Spring Reverb Bass Tone (&plusmn;10 dB, does not affect direct signal). Double-click to reset') + '">',
        '                    <div class="echo-knob-dial"><div class="echo-knob-cap"></div><div class="echo-knob-ptr"></div></div>',
        '                    <span class="echo-knob-name">BASS</span>',
        '                    <span class="echo-knob-val">0 dB</span>',
        '                  </div>',
        '                  <div class="echo-knob" data-echo-knob="treble" title="' + t('Wet Echo &amp; Spring Reverb Treble Tone (&plusmn;10 dB, does not affect direct signal). Double-click to reset') + '">',
        '                    <div class="echo-knob-dial"><div class="echo-knob-cap"></div><div class="echo-knob-ptr"></div></div>',
        '                    <span class="echo-knob-name">TREBLE</span>',
        '                    <span class="echo-knob-val">0 dB</span>',
        '                  </div>',
        '                </div>',
        '              </div>',
        '            </div>',
        '          </div>',
        '        </div>',
        '      </div>',

        '      <!-- MODULE 3: VINTAGE STEREO IMAGER & SPATIAL PROCESSOR -->',
        '      <div class="rack-unit unit-imager" id="unit-imager">',
        '        <div class="unit-bar">',
        '          <div class="unit-brand"><span class="screw-mini"></span> VINTAGE STEREO IMAGER & SPATIAL PROCESSOR <span class="screw-mini"></span></div>',
        '          <div class="unit-bar-actions">',
        '            <button type="button" class="unit-toggle on" id="toggle-imager" title="' + t('Toggle Stereo Imager on/off') + '"><span class="led"></span> IN</button>',
        '          </div>',
        '        </div>',
        '        <div class="unit-faceplate imager-faceplate">',
        '          <div class="knob-group">',
        '            <div class="knob-wrap" data-param="imager.range" data-values="1,2,3,4,5,6,7,8,9" data-labels="1 (HIGH),2,3,4,5,6,7,8,9 (OPEN)" data-default="4" title="' + t('Process Frequency Band (High to Open)') + '">',
        '              <div class="knob-dial"><div class="knob-pointer"></div></div>',
        '              <span class="knob-name">RANGE</span>',
        '              <span class="knob-val">5</span>',
        '            </div>',
        '            <div class="knob-wrap" data-param="imager.stage" data-values="1,2,3,4,5,6,7,8,9" data-labels="1 (BACK),2,3,4,5,6,7,8,9 (FRONT)" data-default="4" title="' + t('Stereo Stage Placement (Back to Front)') + '">',
        '              <div class="knob-dial"><div class="knob-pointer"></div></div>',
        '              <span class="knob-name">STAGE</span>',
        '              <span class="knob-val">5</span>',
        '            </div>',
        '          </div>',
        '          <div class="imager-harmonics-sec">',
        '            <div class="imager-push-wrap">',
        '              <span class="imager-hint-label">' + t('Tubes Warm-Up') + '</span>',
        '              <button type="button" class="imager-btn" id="toggle-imager-harmonics" title="' + t('Toggle Valve Tube Harmonics') + '">',
        '                <span class="imager-btn-led blue"></span>',
        '                <span class="imager-btn-txt">HARMONICS</span>',
        '              </button>',
        '            </div>',
        '            <div class="knob-wrap" data-param="imager.tubeHarmonics" data-values="1,2,3,4,5,6,7,8,9" data-labels="1 (MIN),2,3,4,5,6,7,8,9 (MAX)" data-default="0" title="' + t('Tube Harmonic Saturation Drive') + '">',
        '              <div class="knob-dial"><div class="knob-pointer"></div></div>',
        '              <span class="knob-name">TUBE HARMONICS</span>',
        '              <span class="knob-val">1 (MIN)</span>',
        '            </div>',
        '          </div>',
        '          <div class="imager-center-box">',
        '            <span class="imager-window-title">STEREO IMAGE</span>',
        '            <div class="imager-tube-window" title="' + t('Stereo Valve Spatial Circuit') + '">',
        '              <div class="tube-mesh-grille"></div>',
        '              <div class="tube-glow-core" id="imager-tube-glow"></div>',
        '              <div class="tube-filament"></div>',
        '            </div>',
        '            <span class="imager-window-sub">BIGGER MAKER</span>',
        '          </div>',
        '          <div class="knob-group">',
        '            <div class="knob-wrap" data-param="imager.bigness" data-values="1,2,3,4,5,6,7,8,9" data-labels="1 (MIN),2,3,4,5,6,7,8,9 (MAX)" data-default="0" title="' + t('Stereo Width Intensity') + '">',
        '              <div class="knob-dial large"><div class="knob-pointer"></div></div>',
        '              <span class="knob-name">BIGNESS</span>',
        '              <span class="knob-val">1 (MIN)</span>',
        '            </div>',
        '          </div>',
        '          <div class="imager-push-wrap">',
        '            <button type="button" class="imager-btn" id="toggle-imager-bass" title="' + t('Active Bass Punch & Mono Sub Anchor') + '">',
        '              <span class="imager-btn-led blue"></span>',
        '              <span class="imager-btn-txt">BASS</span>',
        '            </button>',
        '          </div>',
        '          <div class="imager-right-sec">',
        '            <div class="imager-badge-block">',
        '              <div class="imager-badge-main">BiG</div>',
        '              <div class="imager-badge-sub">[ STUDIO ]</div>',
        '            </div>',
        '            <div class="imager-pwr-block">',
        '              <div class="pwr-indicator-wrap">',
        '                <span class="imager-pwr-led red on" id="imager-pwr-led"></span>',
        '                <span class="imager-pwr-lbl">PWR</span>',
        '              </div>',
        '              <button type="button" class="imager-on-btn on" id="toggle-imager-pwr" title="' + t('Toggle Imager Module Power') + '">',
        '                <span class="pwr-lamp amber"></span>',
        '                <span class="pwr-txt">ON</span>',
        '              </button>',
        '              <span class="imager-model-spec">' + t('Model 2420') + '</span>',
        '            </div>',
        '          </div>',
        '        </div>',
        '      </div>',

        '      <!-- MODULE 3a: 480L MASTERING REVERB -->',
        '      <div class="rack-unit unit-reverb" id="unit-reverb">',
        '        <div class="unit-bar">',
        '          <div class="unit-brand"><span class="screw-mini"></span> 480L MASTERING REVERB <span class="screw-mini"></span></div>',
        '          <div class="unit-bar-right rev-bar-tools">',
        '            <div class="rev-preset-bar" role="group" aria-label="' + t('480L presets') + '">',
        '              <button type="button" class="rev-step-btn" id="rev-preset-prev" title="' + t('Previous 480L preset') + '" aria-label="' + t('Previous 480L preset') + '">&lsaquo;</button>',
        '              <select id="rev-preset-select" class="rev-preset-select" title="' + t('Load a classic 480L v3.0 or mastering preset') + '">' + reverbPresetOptionsHtml() + '</select>',
        '              <button type="button" class="rev-step-btn" id="rev-preset-next" title="' + t('Next 480L preset') + '" aria-label="' + t('Next 480L preset') + '">&rsaquo;</button>',
        '            </div>',
        '            <div class="rev-view-seg" id="rev-view-switch" role="group" aria-label="' + t('Reverb view mode') + '">',
        '              <button type="button" class="rev-seg-btn" data-rev-view="larc" title="' + t('Classic 6-fader LARC interface') + '">LARC</button>',
        '              <button type="button" class="rev-seg-btn active" data-rev-view="mastering" title="' + t('All-in-One Mastering View with tank voicing, pre-EQ, M/S matrix, ducker and stereo width') + '">MASTERING</button>',
        '            </div>',
        '            <button type="button" class="rev-delta-btn" id="rev-btn-delta" title="' + t('Delta (Solo Wet): audition only the reverb return to shape and EQ the tail') + '"><span class="led"></span> DELTA</button>',
        '            <button type="button" class="unit-toggle" id="toggle-reverb" title="' + t('Toggle 480L Mastering Reverb in/out') + '"><span class="led"></span> OUT</button>',
        '          </div>',
        '        </div>',
        '        <div class="unit-faceplate rev-faceplate">',
        '          <div class="rev-larc-row">',
        '            <div class="rev-larc-left">',
        '              <div class="rev-led-screen">',
        '                <div class="rev-led-top">',
        '                  <span class="rev-led-prog" id="rev-led-prog">P1: LARGE HALL</span>',
        '                  <span class="rev-led-badge" id="rev-led-badge">0-10%</span>',
        '                </div>',
        '                <div class="rev-led-param" id="rev-led-param">MIX 4.0% &middot; RT 2.4s &middot; 42m</div>',
        '                <div class="rev-duck-strip" title="' + t('Dynamic Wet Ducker Gain Reduction (dB)') + '">',
        '                  <span class="rev-duck-lbl">DUCK</span>',
        '                  <div class="rev-duck-leds" id="rev-duck-leds">',
        '                    <span class="rev-duck-led" data-db="1"></span><span class="rev-duck-led" data-db="3"></span>',
        '                    <span class="rev-duck-led" data-db="5"></span><span class="rev-duck-led" data-db="7"></span>',
        '                    <span class="rev-duck-led" data-db="9"></span><span class="rev-duck-led" data-db="12"></span>',
        '                    <span class="rev-duck-led" data-db="15"></span><span class="rev-duck-led" data-db="18"></span>',
        '                  </div>',
        '                </div>',
        '              </div>',
        '              <div class="rev-programs" id="rev-programs" role="group" aria-label="' + t('480L reverb programs') + '">',
        '                <button type="button" class="rev-prog-btn active" data-rev-prog="large_hall">HALL</button>',
        '                <button type="button" class="rev-prog-btn" data-rev-prog="random_hall">RND HALL</button>',
        '                <button type="button" class="rev-prog-btn" data-rev-prog="rich_plate">PLATE</button>',
        '                <button type="button" class="rev-prog-btn" data-rev-prog="ambience">AMBIENCE</button>',
        '                <button type="button" class="rev-prog-btn" data-rev-prog="small_stage">STAGE</button>',
        '                <button type="button" class="rev-prog-btn" data-rev-prog="cathedral">CATHEDRAL</button>',
        '              </div>',
        '            </div>',
        '            <div class="rev-faders" id="rev-faders">',
        '              <div class="rev-fader-col" data-rev-fader="rtMid" title="' + t('RT Mid (Decay Time): 0.2 s to 12.0 s. Double-click to reset') + '">',
        '                <span class="rev-fader-val">2.4s</span>',
        '                <div class="rev-fader-track"><div class="rev-fader-fill"></div><div class="rev-fader-cap"></div></div>',
        '                <span class="rev-fader-name">DECAY</span>',
        '              </div>',
        '              <div class="rev-fader-col" data-rev-fader="preDelay" title="' + t('Pre-Delay: 0 to 250 ms gap before the reverb begins') + '">',
        '                <span class="rev-fader-val">28ms</span>',
        '                <div class="rev-fader-track"><div class="rev-fader-fill"></div><div class="rev-fader-cap"></div></div>',
        '                <span class="rev-fader-name">PRE-DLY</span>',
        '              </div>',
        '              <div class="rev-fader-col" data-rev-fader="size" title="' + t('Room Size: 10 m to 70 m acoustic tank dimensions') + '">',
        '                <span class="rev-fader-val">42m</span>',
        '                <div class="rev-fader-track"><div class="rev-fader-fill"></div><div class="rev-fader-cap"></div></div>',
        '                <span class="rev-fader-name">SIZE</span>',
        '              </div>',
        '              <div class="rev-fader-col" data-rev-fader="hfCut" title="' + t('HF Rolloff: progressive high-frequency damping inside the reverb tail') + '">',
        '                <span class="rev-fader-val">6.5k</span>',
        '                <div class="rev-fader-track"><div class="rev-fader-fill"></div><div class="rev-fader-cap"></div></div>',
        '                <span class="rev-fader-name">HF CUT</span>',
        '              </div>',
        '              <div class="rev-fader-col" data-rev-fader="shape" title="' + t('Shape / Spread: controls tail attack bloom from immediate to slow swell') + '">',
        '                <span class="rev-fader-val">55%</span>',
        '                <div class="rev-fader-track"><div class="rev-fader-fill"></div><div class="rev-fader-cap"></div></div>',
        '                <span class="rev-fader-name">SHAPE</span>',
        '              </div>',
        '              <div class="rev-fader-col is-mix" data-rev-fader="mix" title="' + t('Dry/Wet Mix: linear-phase sample-aligned blend (use 0-10% button for fine mastering scale)') + '">',
        '                <span class="rev-fader-val">4.0%</span>',
        '                <div class="rev-fader-track"><div class="rev-fader-fill"></div><div class="rev-fader-cap"></div></div>',
        '                <span class="rev-fader-name">MIX</span>',
        '              </div>',
        '            </div>',
        '            <div class="rev-larc-right">',
        '              <button type="button" class="rev-mini-btn active" id="rev-btn-mscale" title="' + t('Mastering Scale: full Mix fader throw covers 0% to 10% wet for precise micro-dosing') + '"><span class="rev-mini-led"></span><span>0&ndash;10%</span></button>',
        '              <div class="knob-wrap dummy-knob rev-knob" data-rev-knob="output" title="' + t('Output Trim: wet return level adjustment (-12 dB to +12 dB)') + '">',
        '                <div class="knob-dial small"><div class="knob-pointer"></div></div>',
        '                <span class="knob-name">OUT TRIM</span><span class="knob-val">0.0 dB</span>',
        '              </div>',
        '              <div class="rev-badge-plate"><div class="rev-badge-model">480L</div><div class="rev-badge-sub">LARC</div></div>',
        '            </div>',
        '          </div>',
        '          <div class="rev-master-row" id="rev-master-row">',
        '            <div class="rev-bay">',
        '              <span class="rev-bay-title">' + t('TANK P2/P3') + '</span>',
        '              <div class="rev-bay-knobs">',
        '                <div class="knob-wrap dummy-knob rev-knob" data-rev-knob="bassMult" title="' + t('Bass Multiply: low-frequency decay time multiplier below crossover (0.2x to 2.5x)') + '">',
        '                  <div class="knob-dial small"><div class="knob-pointer"></div></div>',
        '                  <span class="knob-name">BASS X</span><span class="knob-val">1.20x</span>',
        '                </div>',
        '                <div class="knob-wrap dummy-knob rev-knob" data-rev-knob="crossover" title="' + t('Crossover: frequency split between Bass Multiply and RT Mid decay (100 Hz to 2 kHz)') + '">',
        '                  <div class="knob-dial small"><div class="knob-pointer"></div></div>',
        '                  <span class="knob-name">XOVER</span><span class="knob-val">650 Hz</span>',
        '                </div>',
        '                <div class="knob-wrap dummy-knob rev-knob" data-rev-knob="diffusion" title="' + t('Diffusion: echo smearing density inside the input diffusers and tank (0% to 100%)') + '">',
        '                  <div class="knob-dial small"><div class="knob-pointer"></div></div>',
        '                  <span class="knob-name">DIFFUSE</span><span class="knob-val">78%</span>',
        '                </div>',
        '                <div class="knob-wrap dummy-knob rev-knob" data-rev-knob="spin" title="' + t('Spin: tank LFO modulation rate for silky pitch shimmer (0% to 100%)') + '">',
        '                  <div class="knob-dial small"><div class="knob-pointer"></div></div>',
        '                  <span class="knob-name">SPIN</span><span class="knob-val">35%</span>',
        '                </div>',
        '                <div class="knob-wrap dummy-knob rev-knob" data-rev-knob="wander" title="' + t('Wander: tank LFO modulation depth and delay tap drift (0% to 100%)') + '">',
        '                  <div class="knob-dial small"><div class="knob-pointer"></div></div>',
        '                  <span class="knob-name">WANDER</span><span class="knob-val">40%</span>',
        '                </div>',
        '              </div>',
        '            </div>',
        '            <div class="rev-bay">',
        '              <span class="rev-bay-title">' + t('PRE-EQ (WET)') + '</span>',
        '              <div class="rev-bay-knobs">',
        '                <div class="knob-wrap dummy-knob rev-knob" data-rev-knob="hpf" title="' + t('Pre-Reverb High-Pass Filter: keeps sub-bass out of the tank (OFF to 500 Hz)') + '">',
        '                  <div class="knob-dial small"><div class="knob-pointer"></div></div>',
        '                  <span class="knob-name">HPF</span><span class="knob-val">120 Hz</span>',
        '                </div>',
        '                <div class="knob-wrap dummy-knob rev-knob" data-rev-knob="lpf" title="' + t('Pre-Reverb Low-Pass Filter: tames cymbal sibilance entering the tank (1 kHz to OFF)') + '">',
        '                  <div class="knob-dial small"><div class="knob-pointer"></div></div>',
        '                  <span class="knob-name">LPF</span><span class="knob-val">12.0k</span>',
        '                </div>',
        '                <button type="button" class="rev-mini-btn rev-slope-btn active" id="rev-btn-slope" title="' + t('Switch Pre-Reverb EQ filter slope between 12 dB/oct and 24 dB/oct') + '">24 dB</button>',
        '              </div>',
        '            </div>',
        '            <div class="rev-bay">',
        '              <span class="rev-bay-title">' + t('DUCKER') + '</span>',
        '              <div class="rev-bay-knobs">',
        '                <div class="knob-wrap dummy-knob rev-knob" data-rev-knob="duckThresh" title="' + t('Ducker Threshold: dry transient level that triggers tail ducking (-48 dB to 0 dB)') + '">',
        '                  <div class="knob-dial small"><div class="knob-pointer"></div></div>',
        '                  <span class="knob-name">THRESH</span><span class="knob-val">-24 dB</span>',
        '                </div>',
        '                <div class="knob-wrap dummy-knob rev-knob" data-rev-knob="duckAmount" title="' + t('Ducker Amount: how deeply dry transients duck the wet reverb tail (0% to 100%)') + '">',
        '                  <div class="knob-dial small"><div class="knob-pointer"></div></div>',
        '                  <span class="knob-name">AMOUNT</span><span class="knob-val">0%</span>',
        '                </div>',
        '              </div>',
        '            </div>',
        '            <div class="rev-bay">',
        '              <span class="rev-bay-title">' + t('M/S &amp; WIDTH') + '</span>',
        '              <div class="rev-bay-knobs">',
        '                <div class="knob-wrap dummy-knob rev-knob" data-rev-knob="inMS" title="' + t('Input Mid/Side Balance: route Mid, Stereo, or Sides-only into the reverb tank') + '">',
        '                  <div class="knob-dial small"><div class="knob-pointer"></div></div>',
        '                  <span class="knob-name">IN M/S</span><span class="knob-val">BAL</span>',
        '                </div>',
        '                <div class="knob-wrap dummy-knob rev-knob" data-rev-knob="outMS" title="' + t('Output Mid/Side Balance: position the wet return in Mid, Stereo, or Sides-only') + '">',
        '                  <div class="knob-dial small"><div class="knob-pointer"></div></div>',
        '                  <span class="knob-name">OUT M/S</span><span class="knob-val">BAL</span>',
        '                </div>',
        '                <div class="knob-wrap dummy-knob rev-knob" data-rev-knob="width" title="' + t('Wet Stereo Width: 0% (mono) to 150% (extra wide) on the reverb return') + '">',
        '                  <div class="knob-dial small"><div class="knob-pointer"></div></div>',
        '                  <span class="knob-name">WIDTH</span><span class="knob-val">100%</span>',
        '                </div>',
        '                <div class="knob-wrap dummy-knob rev-knob" data-rev-knob="monoBelow" title="' + t('Mono-Maker: sums wet reverb low frequencies to mono below this frequency (OFF to 500 Hz)') + '">',
        '                  <div class="knob-dial small"><div class="knob-pointer"></div></div>',
        '                  <span class="knob-name">MONO &lt;</span><span class="knob-val">120 Hz</span>',
        '                </div>',
        '              </div>',
        '            </div>',
        '          </div>',
        '        </div>',
        '      </div>',
        '',
        '      <!-- MODULE 3b: SPACE (HEADPHONES 3D) -->',
        '      <div class="rack-unit unit-space" id="unit-space">',
        '        <div class="unit-bar">',
        '          <div class="unit-brand"><span class="screw-mini"></span> 3D SPACE <span class="screw-mini"></span></div>',
        '          <button type="button" class="unit-toggle" id="toggle-space" title="' + t('Toggle 3D Space on/off. For headphones: it is never part of the take\'s own file') + '"><span class="led"></span> OUT</button>',
        '        </div>',
        '        <div class="unit-faceplate space-faceplate">',
        '          <div class="space-scenes" id="space-scenes" role="group" aria-label="' + t('Space scenes') + '">',
        '            <button type="button" class="space-scene" data-scene="front" title="' + t('A pair of speakers in front of you') + '">FRONT</button>',
        '            <button type="button" class="space-scene" data-scene="wide" title="' + t('A wider stage, a little around you') + '">WIDE</button>',
        '            <button type="button" class="space-scene" data-scene="around" title="' + t('Inside the band') + '">AROUND</button>',
        '          </div>',
        '          <div class="space-stage-box">',
        '            <div class="space-source" id="space-source" role="group" aria-label="' + t('What Space places') + '">',
        '              <button type="button" class="space-scene" data-source="mix" title="' + t('The finished mix, from virtual speakers') + '">MIX</button>',
        '              <button type="button" class="space-scene" data-source="stems" title="' + t('The take\'s stems, each placed on its own') + '">STEMS</button>',
        '            </div>',
        '            <svg id="space-stage" class="space-stage" viewBox="0 0 160 160" role="img" aria-label="' + t('Where the sound comes from, seen from above') + '"></svg>',
        '            <div class="space-stem-chips" id="space-stem-chips" role="radiogroup" aria-label="' + t('The stem to place') + '"></div>',
        '            <span class="space-stage-note" id="space-stage-note"></span>',
        '            <button type="button" class="rack-head-btn hidden" id="space-make-stems">' + t('Make stems') + '</button>',
        '          </div>',
        '          <div class="knob-group">',
        '            <div class="knob-wrap" data-param="space.width" data-min="5" data-max="90" data-step="5" data-default="30" data-unit="°" title="' + t('How far either side the two front speakers stand') + '">',
        '              <div class="knob-dial large"><div class="knob-pointer"></div></div>',
        '              <span class="knob-name">WIDTH</span>',
        '              <span class="knob-val">30 °</span>',
        '            </div>',
        '            <div class="knob-wrap" data-param="space.rear" data-min="90" data-max="170" data-step="5" data-default="110" data-unit="°" title="' + t('How far round behind you the two rear speakers stand') + '">',
        '              <div class="knob-dial"><div class="knob-pointer"></div></div>',
        '              <span class="knob-name">REAR</span>',
        '              <span class="knob-val">110 °</span>',
        '            </div>',
        '            <div class="knob-wrap" data-param="space.surround" data-min="0" data-max="1" data-step="0.05" data-default="0" data-display="pct" title="' + t('How much of the mix\'s ambience comes from behind you') + '">',
        '              <div class="knob-dial"><div class="knob-pointer"></div></div>',
        '              <span class="knob-name">SURROUND</span>',
        '              <span class="knob-val">0%</span>',
        '            </div>',
        '            <div class="knob-wrap" data-param="space.height" data-min="0" data-max="45" data-step="5" data-default="0" data-unit="°" title="' + t('How far above your ears the speakers are') + '">',
        '              <div class="knob-dial"><div class="knob-pointer"></div></div>',
        '              <span class="knob-name">HEIGHT</span>',
        '              <span class="knob-val">0 °</span>',
        '            </div>',
        '          </div>',
        '          <div class="knob-group separator">',
        '            <div class="knob-wrap" data-param="space.room" data-min="0" data-max="1" data-step="0.05" data-default="0" data-display="pct" title="' + t('A short room around it all') + '">',
        '              <div class="knob-dial"><div class="knob-pointer"></div></div>',
        '              <span class="knob-name">ROOM</span>',
        '              <span class="knob-val">0%</span>',
        '            </div>',
        '            <div class="knob-wrap" data-param="space.output" data-min="-6" data-max="6" data-step="0.5" data-default="0" data-unit="dB">',
        '              <div class="knob-dial"><div class="knob-pointer"></div></div>',
        '              <span class="knob-name">OUTPUT</span>',
        '              <span class="knob-val">0 dB</span>',
        '            </div>',
        '          </div>',
        '          <div class="space-export">',
        '            <span class="space-note" title="' + t('What you hear in the rack, and this download, are for headphones') + '">' + t('Headphones') + '</span>',
        '            <button type="button" class="rack-head-btn" id="space-download" title="' + t('Download this take with 3D Space, for headphones, as a WAV') + '">' + t('Download') + '</button>',
        '            <span class="space-note">' + t('5.1 speakers') + '</span>',
        '            <div class="space-surround">',
        '              <button type="button" class="rack-head-btn" data-surround="flac" title="' + t('Six-channel FLAC, for computers and media players') + '">FLAC</button>',
        '              <button type="button" class="rack-head-btn" data-surround="ac3" title="' + t('AC-3 (Dolby Digital), for TVs, soundbars and receivers') + '">AC-3</button>',
        '            </div>',
        '          </div>',
        '        </div>',
        '      </div>',

        '      <!-- MODULE 4: MASTER LIMITER -->',
        '      <div class="rack-unit unit-limit" id="unit-limit">',
        '        <div class="unit-bar">',
        '          <div class="unit-brand"><span class="screw-mini"></span> 670 VARIABLE-MU MASTER LIMITER <span class="screw-mini"></span></div>',
        '          <div class="unit-bar-actions">',
        '            <button type="button" class="unit-toggle on" id="toggle-limit" title="' + t('Toggle Limiter on/off') + '"><span class="led"></span> IN</button>',
        '          </div>',
        '        </div>',
        '        <div class="unit-faceplate">',
        '          <div class="knob-group">',
        '            <div class="knob-wrap" data-param="limit.drive" data-min="0" data-max="8" data-step="0.2" data-default="0" data-unit="dB">',
        '              <div class="knob-dial large"><div class="knob-pointer"></div></div>',
        '              <span class="knob-name">DRIVE / THR</span>',
        '              <span class="knob-val">0 dB</span>',
        '            </div>',
        '            <div class="knob-wrap" data-param="limit.ceiling" data-min="-2.0" data-max="0" data-step="0.1" data-default="-0.1" data-unit="dB">',
        '              <div class="knob-dial"><div class="knob-pointer"></div></div>',
        '              <span class="knob-name">CEILING</span>',
        '              <span class="knob-val">-0.1 dB</span>',
        '            </div>',
        '          </div>',

        '          <div class="knob-group separator">',
        '            <div class="knob-wrap" data-param="limit.release" data-min="0.02" data-max="0.5" data-step="0.02" data-default="0.08" data-unit="s" data-display="ms">',
        '              <div class="knob-dial"><div class="knob-pointer"></div></div>',
        '              <span class="knob-name">RECOVERY</span>',
        '              <span class="knob-val">80 ms</span>',
        '            </div>',
        '          </div>',

        '          <div class="warmth-box">',
        '            <span class="warmth-title">TUBE WARMTH</span>',
        '            <button type="button" class="switch-toggle" id="toggle-warmth" title="' + t('Toggle Analog Tube Saturation') + '">',
        '              <span class="switch-arm"></span>',
        '            </button>',
        '            <span class="warmth-status" id="warmth-status">OFF</span>',
        '          </div>',

        '          <div class="limit-meter-box" id="limit-meter-box">',
        '            <div class="limit-meter-row">',
        '              <span class="limit-meter-lbl">GR</span>',
        '              <div class="limit-gr-track"><div class="limit-gr-fill" id="limit-gr-fill"></div></div>',
        '              <span class="limit-meter-val" id="limit-gr-val">0.0 dB</span>',
        '            </div>',
        '            <div class="limit-meter-stats">',
        '              <div class="limit-stat">',
        '                <span class="limit-stat-lbl">TRUE PEAK</span>',
        '                <span class="limit-stat-val" id="limit-tp-val">--</span>',
        '              </div>',
        '              <div class="limit-stat">',
        '                <span class="limit-stat-lbl">LUFS M</span>',
        '                <span class="limit-stat-val" id="limit-lufs-m">--</span>',
        '              </div>',
        '              <button type="button" class="limit-stat limit-stat-btn" id="limit-lufs-reset" title="Reset Integrated LUFS">',
        '                <span class="limit-stat-lbl">LUFS I</span>',
        '                <span class="limit-stat-val" id="limit-lufs-i">--</span>',
        '              </button>',
        '            </div>',
        '          </div>',
        '        </div>',
        '      </div>',

        '    </div>',
        '  </div>',
        '</div>'
      ].join('\n');

      var container = document.createElement('div');
      container.innerHTML = html;
      var panel = container.firstElementChild;

      var player = document.querySelector('.player');
      if (player && player.parentNode) {
        player.parentNode.insertBefore(panel, player);
      } else {
        document.body.appendChild(panel);
      }
    },

    bindEvents: function () {
      var self = this;

      var bay = document.querySelector('#rack-panel .rack-bay');
      if (bay) {
        bay.addEventListener('scroll', function () { self.bayScrolledAt = Date.now(); }, { passive: true });
      }

      // Close button
      var closeBtn = document.getElementById('rack-close-btn');
      if (closeBtn) {
        closeBtn.addEventListener('click', function () { self.toggle(false); });
      }

      // Master / Vocal Bypass
      var bypassBtn = document.getElementById('rack-master-bypass');
      if (bypassBtn) {
        bypassBtn.addEventListener('click', function () {
          var target = self.busTarget();
          if (self.activeBus === 'vocal') {
            target.bypass = !target.bypass;
          } else {
            target.masterBypass = !target.masterBypass;
          }
          self.updateBypassUI();
          Engine.applySettings(self.settings);
          self.syncVocal();
          self.syncVocalBar();
          self.debouncedSave();
        });
      }

      // Bus switcher (Master | Vocal) & trim controls
      var busBar = document.getElementById('rack-bus-bar');
      if (busBar) {
        Array.prototype.forEach.call(busBar.querySelectorAll('[data-bus]'), function (btn) {
          btn.addEventListener('click', function () {
            self.setBus(btn.dataset.bus === 'vocal' ? 'vocal' : 'master');
          });
        });
        function applyTrimChange(field, val) {
          var n = clampDb(val, field === 'levelDb' ? -12 : -12, field === 'levelDb' ? 12 : 6);
          if (!self.settings.vocal && Math.abs(n) < 1e-4) { return; }
          self.ensureVocalSettings()[field] = n;
          Engine.applySettings(self.settings);
          self.syncVocal();
          self.syncVocalBar();
          self.debouncedSave();
        }
        function bindHorizontalFader(el, field, minDb, maxDb) {
          if (!el) { return; }
          var rail = el.querySelector('.rack-hfader-rail') || el;
          var dragging = false;
          function dbFromClientX(clientX, fine) {
            var box = rail.getBoundingClientRect();
            if (!box.width) { return 0; }
            var norm = Math.max(0, Math.min(1, (clientX - box.left) / box.width));
            var raw = minDb + norm * (maxDb - minDb);
            if (!fine && Math.abs(raw) <= 0.25) { return 0; }
            var step = fine ? 0.1 : 0.5;
            return Math.round(raw / step) * step;
          }
          el.addEventListener('pointerdown', function (e) {
            if (e.button !== 0) { return; }
            e.preventDefault();
            Engine.resume();
            dragging = true;
            el.classList.add('dragging');
            try { el.setPointerCapture(e.pointerId); } catch (err) {}
            applyTrimChange(field, dbFromClientX(e.clientX, e.shiftKey));
          });
          el.addEventListener('pointermove', function (e) {
            if (!dragging) { return; }
            applyTrimChange(field, dbFromClientX(e.clientX, e.shiftKey));
          });
          function stopDrag(e) {
            if (!dragging) { return; }
            dragging = false;
            el.classList.remove('dragging');
            try { el.releasePointerCapture(e.pointerId); } catch (err) {}
          }
          el.addEventListener('pointerup', stopDrag);
          el.addEventListener('pointercancel', stopDrag);
          el.addEventListener('dblclick', function (e) {
            e.preventDefault();
            applyTrimChange(field, 0);
          });
          el.addEventListener('keydown', function (e) {
            var cur = vocalOf(self.settings)[field];
            var step = e.shiftKey ? 0.1 : 0.5;
            if (e.key === 'ArrowRight' || e.key === 'ArrowUp') { e.preventDefault(); applyTrimChange(field, cur + step); }
            else if (e.key === 'ArrowLeft' || e.key === 'ArrowDown') { e.preventDefault(); applyTrimChange(field, cur - step); }
            else if (e.key === 'Home') { e.preventDefault(); applyTrimChange(field, minDb); }
            else if (e.key === 'End') { e.preventDefault(); applyTrimChange(field, maxDb); }
            else if (e.key === '0' || e.key === 'Backspace') { e.preventDefault(); applyTrimChange(field, 0); }
          });
        }
        bindHorizontalFader(document.getElementById('rack-vocal-level'), 'levelDb', -12, 12);
        bindHorizontalFader(document.getElementById('rack-backing-level'), 'backingDb', -12, 6);
        var soloBtn = document.getElementById('rack-vocal-solo');
        if (soloBtn) {
          soloBtn.addEventListener('click', function () {
            self.vocalSolo = !self.vocalSolo;
            Engine.vocalSolo = self.vocalSolo;
            self.syncVocal();
            self.syncVocalBar();
            try {
              window.dispatchEvent(new CustomEvent('rack:changed', {
                detail: { takeId: self.currentTakeId ? String(self.currentTakeId) : null }
              }));
            } catch (e) {}
          });
        }
        var vocalStemsBtn = document.getElementById('rack-vocal-make-stems');
        if (vocalStemsBtn) {
          vocalStemsBtn.addEventListener('click', async function () {
            var takeId = self.currentTakeId;
            if (!takeId) { return; }
            if ((self.vocalPlayer && self.vocalPlayer.separating) || self.activeStemJob(takeId)) { return; }
            var label = document.getElementById('rack-take-name');
            if (typeof window.openStemsModal === 'function') {
              window.openStemsModal({ kind: 'take', id: takeId, title: label ? label.textContent : '' });
              self.waitForVocalParts(takeId);
              return;
            }
            vocalStemsBtn.disabled = true;
            try {
              var res = await fetch('/api/takes/' + takeId + '/stems', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: '{}' });
              if (!res.ok) { throw new Error(await res.text()); }
              self.showToast(t('Making the stems: Vocal Rack will use them when ready'), 'good');
              self.onStemsStarted(takeId);
            } catch (err) {
              self.showToast(err.message, 'bad');
              vocalStemsBtn.disabled = false;
            }
          });
        }
      }

      // Preset Select
      var presetSelect = document.getElementById('rack-preset-select');
      var presetBtn = document.getElementById('rack-preset-btn');
      var presetMenu = document.getElementById('rack-preset-menu');
      if (presetBtn && presetMenu) {
        presetBtn.addEventListener('click', function () { self.openPresetMenu(!self.presetMenuOpen()); });
        presetMenu.addEventListener('click', function (e) {
          var bin = e.target.closest('[data-preset-del]');
          if (bin) {
            e.stopPropagation();
            self.openPresetMenu(false);
            self.deleteUserPreset(bin.getAttribute('data-preset-del'));
            return;
          }
          var item = e.target.closest('[data-preset]');
          if (!item || !presetSelect) { return; }
          self.openPresetMenu(false);
          presetSelect.value = item.getAttribute('data-preset');
          presetSelect.dispatchEvent(new Event('change'));
        });
        document.addEventListener('mousedown', function (e) {
          if (self.presetMenuOpen() && !e.target.closest('#rack-preset-menu, #rack-preset-btn')) { self.openPresetMenu(false); }
        });
      }
      if (presetSelect) {
        presetSelect.addEventListener('change', function () {
          var key = this.value;
          var userPresets = self.getUserPresets();
          if (self.activeBus === 'vocal') {
            var chosen = null;
            if (VOCAL_PRESETS[key]) {
              chosen = JSON.parse(JSON.stringify(VOCAL_PRESETS[key]));
            } else if (userPresets[key]) {
              chosen = vocalOf({ vocal: userPresets[key] });
            }
            if (chosen) {
              self.settings.vocal = chosen;
            }
          } else {
            var keptVocal = self.settings && self.settings.vocal;
            if (PRESETS[key]) {
              self.settings = self.keepFolds(JSON.parse(JSON.stringify(PRESETS[key])));
            } else if (userPresets[key]) {
              self.settings = self.keepFolds(self.mergeSettings(PRESETS['default'], upgradeSettings(userPresets[key])));
            }
            if (keptVocal) { self.settings.vocal = keptVocal; }
          }
          self.paintPresetButton();
          self.syncKnobsToState();
          Engine.applySettings(self.settings);
          self.syncVocal();
          self.syncVocalBar();
          self.debouncedSave();
        });
      }

      // Save Custom Preset (using app's native confirmModal)
      var savePresetBtn = document.getElementById('rack-save-preset-btn');
      if (savePresetBtn) {
        savePresetBtn.addEventListener('click', async function () {
          var bus = self.activeBus;
          var userPresets = self.getUserPresets(bus);
          var count = Object.keys(userPresets).length + 1;
          var defaultName = t('My Preset {count}', { count: count });
          var name = null;
          if (typeof window.confirmModal === 'function') {
            name = await window.confirmModal({
              title: t('Save Preset'),
              message: t('Enter a name for this custom preset:'),
              input: true,
              defaultValue: defaultName,
              placeholder: t('Preset name'),
              confirmText: t('Save'),
              cancelText: t('Cancel')
            });
          } else {
            name = window.prompt(t('Enter name for your custom preset:'), defaultName);
          }
          if (!name || !name.trim()) { return; }
          name = name.trim().slice(0, 40);
          // A name already used is that preset saved again: it is written over, after asking, and not
          // added beside itself.  Presets left with the same name by earlier saves go with it.
          var same = self.userPresetsNamed(userPresets, name);
          if (same.length) {
            var kept = userPresets[same[0]].name || name;
            var replace = typeof window.confirmModal === 'function'
              ? await window.confirmModal({
                title: t('Save Preset'),
                message: t('There is already a preset called “{kept}”. Replace it?', { kept: kept }),
                confirmText: t('Replace')
              })
              : window.confirm(t('There is already a preset called "{kept}". Replace it?', { kept: kept }));
            if (!replace) { return; }
            userPresets = self.getUserPresets(bus);   // as they are now: the question may have waited
            same = self.userPresetsNamed(userPresets, name);
          }
          var id = same.length ? same[0] : 'user_' + Date.now();
          same.slice(1).forEach(function (other) { delete userPresets[other]; });
          var snapshot = bus === 'vocal'
            ? JSON.parse(JSON.stringify(vocalOf(self.settings)))
            : JSON.parse(JSON.stringify(self.settings));
          if (bus !== 'vocal') { delete snapshot.vocal; }
          snapshot.name = name;
          userPresets[id] = snapshot;
          self.saveUserPresets(userPresets, bus);
          if (self.activeBus === bus) {
            self.rebuildPresetDropdown(id);
          }
          self.showToast(t('{value} preset "{name}"', { value: same.length ? t('Replaced') : t('Saved'), name: name }));
        });
      }

      // Global WEBAUDIO | WASM DSP engine switch (applies to Master & Vocal buses + Offline export)
      var dspEngineSwitch = document.getElementById('rack-dsp-engine-switch');
      if (dspEngineSwitch) {
        dspEngineSwitch.addEventListener('click', function (e) {
          var btn = e.target.closest('[data-engine]');
          if (!btn || btn.disabled) { return; }
          var eng = btn.dataset.engine === 'webaudio' ? 'webaudio' : 'wasm';
          if (eng === 'wasm' && !WasmDsp.supported(Engine.ctx)) { return; }
          self.setDspEngine(eng);
        });
      }

      // Master original (for Cover takes whose source recording is still in the library)
      var masterOrigBtn = document.getElementById('rack-master-original-btn');
      if (masterOrigBtn) {
        masterOrigBtn.addEventListener('click', function () {
          var take = self.currentTake;
          if (!take || !take.source_id || typeof window.masterOriginalOf !== 'function') { return; }
          masterOrigBtn.disabled = true;
          Promise.resolve(window.masterOriginalOf(take.source_id)).finally(function () {
            masterOrigBtn.disabled = false;
          });
        });
      }

      // Reset
      var resetBtn = document.getElementById('rack-reset-btn');
      if (resetBtn) {
        resetBtn.addEventListener('click', function () {
          if (self.activeBus === 'vocal') {
            delete self.settings.vocal;
            self.vocalSolo = false;
            Engine.vocalSolo = false;
          } else {
            var keptVocal = self.settings && self.settings.vocal;
            self.settings = self.keepFolds(JSON.parse(JSON.stringify(PRESETS['default'])));
            if (keptVocal) { self.settings.vocal = keptVocal; }
          }
          if (presetSelect) { presetSelect.value = 'default'; }
          self.paintPresetButton();
          self.syncKnobsToState();
          Engine.applySettings(self.settings);
          self.syncVocal();
          self.syncVocalBar();
          self.debouncedSave();
        });
      }

      // Module In/Out toggles
      var toggleEq = document.getElementById('toggle-eq');
      var dpxBtnEq = document.getElementById('dpx-btn-eq');
      function onToggleEq() {
        var target = self.busTarget();
        target.eq.enabled = !target.eq.enabled;
        var on = target.eq.enabled;
        if (toggleEq) {
          toggleEq.classList.toggle('on', on);
          toggleEq.innerHTML = '<span class="led"></span> ' + (on ? 'IN' : 'OUT');
        }
        if (dpxBtnEq) {
          dpxBtnEq.classList.toggle('active', on);
        }
        var led = document.getElementById('dpx-led-eq');
        if (led) { led.classList.toggle('on', on); }
        Engine.applySettings(self.settings);
        self.syncVocal();
        self.syncVocalBar();
        self.debouncedSave();
      }
      if (toggleEq) { toggleEq.addEventListener('click', onToggleEq); }
      if (dpxBtnEq) { dpxBtnEq.addEventListener('click', onToggleEq); }

      // 1073 Chiclet Buttons
      var dpxBtnPhase = document.getElementById('dpx-btn-phase');
      if (dpxBtnPhase) {
        dpxBtnPhase.addEventListener('click', function () {
          var target = self.busTarget();
          target.eq.phase = !target.eq.phase;
          this.classList.toggle('active', target.eq.phase);
          Engine.applySettings(self.settings);
          self.syncVocal();
          self.syncVocalBar();
          self.debouncedSave();
        });
      }

      var toggleComp = document.getElementById('toggle-comp');
      if (toggleComp) {
        toggleComp.addEventListener('click', function () {
          var target = self.busTarget();
          target.comp.enabled = !target.comp.enabled;
          this.classList.toggle('on', target.comp.enabled);
          this.innerHTML = '<span class="led"></span> ' + (target.comp.enabled ? 'IN' : 'OUT');
          Engine.applySettings(self.settings);
          self.syncVocal();
          self.syncVocalBar();
          self.debouncedSave();
        });
      }

      // Stereo Imager toggles
      var toggleImager = document.getElementById('toggle-imager');
      var toggleImagerPwr = document.getElementById('toggle-imager-pwr');
      function onToggleImager() {
        if (!self.settings.imager) { self.settings.imager = {}; }
        self.settings.imager.enabled = !self.settings.imager.enabled;
        var on = self.settings.imager.enabled;
        if (toggleImager) {
          toggleImager.classList.toggle('on', on);
          toggleImager.innerHTML = '<span class="led"></span> ' + (on ? 'IN' : 'OUT');
        }
        if (toggleImagerPwr) {
          toggleImagerPwr.classList.toggle('on', on);
        }
        Engine.applySettings(self.settings);
        self.debouncedSave();
      }
      if (toggleImager) { toggleImager.addEventListener('click', onToggleImager); }
      if (toggleImagerPwr) { toggleImagerPwr.addEventListener('click', onToggleImager); }

      // Imager Harmonics toggle
      var toggleImagerHarmonics = document.getElementById('toggle-imager-harmonics');
      if (toggleImagerHarmonics) {
        toggleImagerHarmonics.addEventListener('click', function () {
          if (!self.settings.imager) { self.settings.imager = {}; }
          self.settings.imager.harmonics = !self.settings.imager.harmonics;
          this.classList.toggle('active', self.settings.imager.harmonics);
          if (self.settings.imager.harmonics) { self.engage('imager'); }
          Engine.applySettings(self.settings);
          self.debouncedSave();
        });
      }

      // Imager Bass punch toggle
      var toggleImagerBass = document.getElementById('toggle-imager-bass');
      if (toggleImagerBass) {
        toggleImagerBass.addEventListener('click', function () {
          if (!self.settings.imager) { self.settings.imager = {}; }
          self.settings.imager.bass = !self.settings.imager.bass;
          this.classList.toggle('active', self.settings.imager.bass);
          if (self.settings.imager.bass) { self.engage('imager'); }
          Engine.applySettings(self.settings);
          self.debouncedSave();
        });
      }

      var toggleLimit = document.getElementById('toggle-limit');
      if (toggleLimit) {
        toggleLimit.addEventListener('click', function () {
          var target = self.busTarget();
          target.limit.enabled = !target.limit.enabled;
          this.classList.toggle('on', target.limit.enabled);
          this.innerHTML = '<span class="led"></span> ' + (target.limit.enabled ? 'IN' : 'OUT');
          Engine.applySettings(self.settings);
          self.syncVocal();
          self.syncVocalBar();
          self.debouncedSave();
        });
      }

      var limitLufsReset = document.getElementById('limit-lufs-reset');
      if (limitLufsReset) {
        limitLufsReset.addEventListener('click', function () {
          var chain = self.meterChain();
          if (chain && chain.resetWasmMeters) { chain.resetWasmMeters(); }
        });
      }

      // DS-201 Noise Suppressor & Gate, 501 Chorus Echo & 480L Mastering Reverb
      this.bindGate();
      this.bindEcho();
      this.bindReverb();

      // Space: in or out, a scene, and its own download
      var toggleSpace = document.getElementById('toggle-space');
      if (toggleSpace) {
        toggleSpace.addEventListener('click', function () {
          self.settings.space = Object.assign(defaultSpace(), self.settings.space || {});
          self.settings.space.enabled = !self.settings.space.enabled;
          self.syncKnobsToState();
          Engine.applySettings(self.settings);
          self.syncStems();
          self.debouncedSave();
        });
      }
      var spaceScenes = document.getElementById('space-scenes');
      if (spaceScenes) {
        spaceScenes.addEventListener('click', function (e) {
          var button = e.target.closest('[data-scene]');
          if (!button || !SPACE_SCENES[button.dataset.scene]) { return; }
          self.settings.space = Object.assign(defaultSpace(), self.settings.space || {}, SPACE_SCENES[button.dataset.scene], { enabled: true });
          self.settings.space.stems = JSON.parse(JSON.stringify(SPACE_STEM_SCENES[button.dataset.scene]));
          self.syncKnobsToState();
          Engine.applySettings(self.settings);
          self.syncStems();
          self.debouncedSave();
        });
      }
      var spaceDownload = document.getElementById('space-download');
      if (spaceDownload) {
        spaceDownload.addEventListener('click', function () { self.downloadForHeadphones(); });
      }
      var spaceSource = document.getElementById('space-source');
      if (spaceSource) {
        spaceSource.addEventListener('click', function (e) {
          var button = e.target.closest('[data-source]');
          if (!button) { return; }
          self.settings.space = Object.assign(defaultSpace(), self.settings.space || {}, { source: button.dataset.source, enabled: true });
          self.syncKnobsToState();
          self.syncStems();
          self.debouncedSave();
        });
      }
      var makeStems = document.getElementById('space-make-stems');
      if (makeStems) {
        // The take's own Stems window, so the model (four stems, or six with guitar and piano) is chosen there; Space
        // then takes up the set when it is done.  Without that window (an older page), the default model.
        makeStems.addEventListener('click', async function () {
          var takeId = self.currentTakeId;
          if (!takeId) { return; }
          var label = document.getElementById('rack-take-name');
          if (typeof window.openStemsModal === 'function') {
            window.openStemsModal({ kind: 'take', id: takeId, title: label ? label.textContent : '' });
            self.waitForStems(takeId);
            return;
          }
          makeStems.disabled = true;
          try {
            var res = await fetch('/api/takes/' + takeId + '/stems', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: '{}' });
            if (!res.ok) { throw new Error(await res.text()); }
            self.showToast(t('Making the stems: Space will use them when they are ready'), 'good');
            self.waitForStems(takeId);
          } catch (err) {
            self.showToast(err.message, 'bad');
          } finally {
            makeStems.disabled = false;
          }
        });
      }
      Array.prototype.forEach.call(document.querySelectorAll('[data-surround]'), function (button) {
        button.addEventListener('click', function () { self.downloadSurround(button.dataset.surround); });
      });
      this.bindSpaceStage();
      this.hookStemPlayback();

      // Tube Warmth switch
      var toggleWarmth = document.getElementById('toggle-warmth');
      var warmthStatus = document.getElementById('warmth-status');
      if (toggleWarmth) {
        toggleWarmth.addEventListener('click', function () {
          var target = self.busTarget();
          target.limit.warmth = !target.limit.warmth;
          this.classList.toggle('on', target.limit.warmth);
          if (target.limit.warmth) { self.engage('limit'); }
          if (warmthStatus) {
            warmthStatus.textContent = target.limit.warmth ? t('TUBE ON') : 'OFF';
            warmthStatus.classList.toggle('active', target.limit.warmth);
          }
          Engine.applySettings(self.settings);
          self.syncVocal();
          self.syncVocalBar();
          self.debouncedSave();
        });
      }

      // Ratio buttons
      var ratioBank = document.getElementById('comp-ratios');
      if (ratioBank) {
        ratioBank.addEventListener('click', function (e) {
          var btn = e.target.closest('.ratio-btn');
          if (!btn) { return; }
          var target = self.busTarget();
          Array.prototype.forEach.call(ratioBank.querySelectorAll('.ratio-btn'), function (b) { b.classList.remove('on'); });
          btn.classList.add('on');
          var r = btn.dataset.ratio;
          if (r === 'all') {
            target.comp.ratio = 20;
            target.comp.knee = 0;
          } else {
            target.comp.ratio = Number(r) || 4;
            target.comp.knee = 10;
          }
          self.engage('comp');
          Engine.applySettings(self.settings);
          self.syncVocal();
          self.syncVocalBar();
          self.debouncedSave();
        });
      }

      // Setup Rotary Knobs
      this.bindKnobs();

      // Keyboard Esc to close
      document.addEventListener('keydown', function (e) {
        if (e.key === 'Escape' && self.isOpen && self.presetMenuOpen()) {
          e.rackClosed = true;   // the menu was what Escape closed: the page leaves its windows open
          self.openPresetMenu(false);
          return;
        }
        if (e.key === 'Escape' && self.isOpen) {
          if (window.WindowManager && window.WindowManager.topmost() !== 'rack-panel' &&
              !(document.body && document.body.classList.contains('visualizer-open'))) {
            return;
          }
          // Standing over the editor, Jam, or Visualizer, the rack is what Escape closes first.
          if (document.body && (document.body.classList.contains('rack-over-editor') ||
              document.body.classList.contains('visualizer-open') ||
              document.body.classList.contains('jam-open'))) { e.rackClosed = true; }
          self.toggle(false);
        }
      });
    },

    bindKnobs: function () {
      var self = this;
      var knobWraps = document.querySelectorAll('.knob-wrap');

      Array.prototype.forEach.call(knobWraps, function (wrap) {
        if (wrap.classList.contains('dummy-knob')) { return; }

        var dial = wrap.querySelector('.knob-dial, .marconi-dial, .skirt-dial');
        if (!dial) { return; }

        var valLabel = wrap.querySelector('.knob-val');
        var param = wrap.dataset.param;
        if (!param) { return; }

        var valuesList = wrap.dataset.values ? wrap.dataset.values.split(',') : null;
        var labelsList = wrap.dataset.labels ? wrap.dataset.labels.split(',') : null;

        var min = valuesList ? 0 : Number(wrap.dataset.min);
        var max = valuesList ? (valuesList.length - 1) : Number(wrap.dataset.max);
        var step = valuesList ? 1 : (Number(wrap.dataset.step) || 1);
        var def = Number(wrap.dataset.default);
        var unit = wrap.dataset.unit || '';
        var display = wrap.dataset.display || '';

        var isDragging = false;
        var startY = 0;
        var startVal = def;

        function updateKnobDisplay(val) {
          if (valuesList) {
            var idx = Math.round(val);
            idx = Math.max(0, Math.min(valuesList.length - 1, idx));
            var normStep = idx / (valuesList.length - 1);
            var degStep = -135 + normStep * 270;
            dial.style.transform = 'rotate(' + degStep + 'deg)';
            if (valLabel) {
              valLabel.textContent = labelsList ? labelsList[idx] : valuesList[idx];
            }
            return;
          }

          var norm = (val - min) / (max - min);
          norm = Math.max(0, Math.min(1, norm));
          var deg = -135 + norm * 270;
          dial.style.transform = 'rotate(' + deg + 'deg)';

          if (valLabel) {
            if (display === 'ms') {
              valLabel.textContent = Math.round(val * 1000) + ' ms';
            } else if (display === 'pct') {
              valLabel.textContent = Math.round(val * 100) + '%';
            } else if (unit === 'dB') {
              valLabel.textContent = (val > 0 ? '+' : '') + (Math.round(val * 10) / 10) + ' dB';
            } else if (unit === 'Hz') {
              valLabel.textContent = val >= 1000 ? (Math.round(val / 100) / 10) + ' kHz' : Math.round(val) + ' Hz';
            } else {
              valLabel.textContent = (Math.round(val * 10) / 10) + (unit ? ' ' + unit : '');
            }
          }
        }

        wrap._updateDisplay = updateKnobDisplay;

        function setParamValue(val, quietly) {
          val = Math.max(min, Math.min(max, val));
          val = Math.round(val / step) * step;

          var parts = param.split('.');
          var target = self.busTarget();
          if (parts.length === 2 && target[parts[0]]) {
            if (!quietly) { self.engage(parts[0]); }
            if (valuesList) {
              var rawVal = valuesList[val];
              target[parts[0]][parts[1]] = isNaN(Number(rawVal)) ? rawVal : Number(rawVal);
            } else {
              target[parts[0]][parts[1]] = val;
            }
          }

          updateKnobDisplay(val);
          Engine.applySettings(self.settings);
          self.syncVocal();
          self.syncVocalBar();
          self.debouncedSave();
        }

        function onMouseDown(e) {
          if (e.button !== 0) { return; }
          e.preventDefault();
          Engine.resume();
          isDragging = true;
          startY = e.clientY;

          var parts = param.split('.');
          var cfg = self.busRead();
          if (valuesList) {
            var curStored = parts.length === 2 && cfg[parts[0]] ? cfg[parts[0]][parts[1]] : null;
            var curIdx = curStored !== null ? valuesList.indexOf(String(curStored)) : -1;
            startVal = curIdx >= 0 ? curIdx : def;
          } else {
            startVal = (parts.length === 2 && cfg[parts[0]] && cfg[parts[0]][parts[1]] !== undefined) ? Number(cfg[parts[0]][parts[1]]) : def;
          }

          document.body.classList.add('knob-dragging');

          function onMouseMove(moveEvent) {
            if (!isDragging) { return; }
            var deltaY = startY - moveEvent.clientY;
            var sensitivity = moveEvent.shiftKey ? 800 : 200;
            var deltaVal = (deltaY / sensitivity) * (max - min);
            setParamValue(startVal + deltaVal);
          }

          function onMouseUp() {
            if (!isDragging) { return; }
            isDragging = false;
            document.body.classList.remove('knob-dragging');
            window.removeEventListener('mousemove', onMouseMove);
            window.removeEventListener('mouseup', onMouseUp);
          }

          window.addEventListener('mousemove', onMouseMove);
          window.addEventListener('mouseup', onMouseUp);
        }

        dial.addEventListener('mousedown', onMouseDown);

        // Double-click to reset to default
        dial.addEventListener('dblclick', function (e) {
          e.preventDefault();
          setParamValue(def, true);
        });
      });
    },

    syncKnobsToState: function () {
      var self = this;
      var cfg = this.busRead();
      var knobWraps = document.querySelectorAll('.knob-wrap');
      Array.prototype.forEach.call(knobWraps, function (wrap) {
        if (wrap.classList.contains('dummy-knob')) { return; }
        var param = wrap.dataset.param;
        if (!param) { return; }
        var parts = param.split('.');
        if (parts.length === 2 && cfg[parts[0]] && cfg[parts[0]][parts[1]] !== undefined) {
          var valuesList = wrap.dataset.values ? wrap.dataset.values.split(',') : null;
          if (valuesList) {
            var raw = String(cfg[parts[0]][parts[1]]);
            var idx = valuesList.indexOf(raw);
            if (idx === -1) {
              var numRaw = Number(raw);
              for (var i = 0; i < valuesList.length; i++) {
                if (Number(valuesList[i]) === numRaw) { idx = i; break; }
              }
            }
            if (idx === -1) { idx = Number(wrap.dataset.default) || 0; }
            if (wrap._updateDisplay) { wrap._updateDisplay(idx); }
          } else {
            var val = Number(cfg[parts[0]][parts[1]]);
            if (wrap._updateDisplay) { wrap._updateDisplay(val); }
          }
        }
      });

      // Update EQ toggles and chiclets
      var toggleEq = document.getElementById('toggle-eq');
      var dpxBtnEq = document.getElementById('dpx-btn-eq');
      var dpxLedEq = document.getElementById('dpx-led-eq');
      var eqOn = cfg.eq ? cfg.eq.enabled !== false : true;

      if (toggleEq) {
        toggleEq.classList.toggle('on', eqOn);
        toggleEq.innerHTML = '<span class="led"></span> ' + (eqOn ? 'IN' : 'OUT');
      }
      if (dpxBtnEq) { dpxBtnEq.classList.toggle('active', eqOn); }
      if (dpxLedEq) { dpxLedEq.classList.toggle('on', eqOn); }

      var dpxBtnPhase = document.getElementById('dpx-btn-phase');
      if (dpxBtnPhase && cfg.eq) {
        dpxBtnPhase.classList.toggle('active', Boolean(cfg.eq.phase));
      }

      // Update compressor toggles
      var toggleComp = document.getElementById('toggle-comp');
      if (toggleComp) {
        var compOn = cfg.comp ? cfg.comp.enabled !== false : true;
        toggleComp.classList.toggle('on', compOn);
        toggleComp.innerHTML = '<span class="led"></span> ' + (compOn ? 'IN' : 'OUT');
      }

      // Update stereo imager toggles
      var toggleImager = document.getElementById('toggle-imager');
      var toggleImagerPwr = document.getElementById('toggle-imager-pwr');
      var imagerOn = cfg.imager ? cfg.imager.enabled !== false : false;
      if (toggleImager) {
        toggleImager.classList.toggle('on', imagerOn);
        toggleImager.innerHTML = '<span class="led"></span> ' + (imagerOn ? 'IN' : 'OUT');
      }
      if (toggleImagerPwr) {
        toggleImagerPwr.classList.toggle('on', imagerOn);
      }
      var toggleImagerHarmonics = document.getElementById('toggle-imager-harmonics');
      if (toggleImagerHarmonics && cfg.imager) {
        toggleImagerHarmonics.classList.toggle('active', Boolean(cfg.imager.harmonics));
      }
      var toggleImagerBass = document.getElementById('toggle-imager-bass');
      if (toggleImagerBass && cfg.imager) {
        toggleImagerBass.classList.toggle('active', Boolean(cfg.imager.bass));
      }

      // Update limiter toggles
      var toggleLimit = document.getElementById('toggle-limit');
      if (toggleLimit) {
        var limOn = cfg.limit ? cfg.limit.enabled !== false : true;
        toggleLimit.classList.toggle('on', limOn);
        toggleLimit.innerHTML = '<span class="led"></span> ' + (limOn ? 'IN' : 'OUT');
      }
      this.syncDspEngineUI();

      self.syncStems();      // the stems in step with the settings, and the stage drawn
      var toggleSpaceBtn = document.getElementById('toggle-space');
      if (toggleSpaceBtn) {
        var spaceIn = spaceOn(self.settings) || Boolean(self.settings.space && self.settings.space.enabled);
        toggleSpaceBtn.classList.toggle('on', spaceIn);
        toggleSpaceBtn.innerHTML = '<span class="led"></span> ' + (spaceIn ? 'IN' : 'OUT');
      }
      Array.prototype.forEach.call(document.querySelectorAll('#space-scenes [data-scene]'), function (button) {
        var scene = SPACE_SCENES[button.dataset.scene], sp = self.settings.space || {};
        var lit = Boolean(sp.enabled) && Object.keys(scene).every(function (k) { return Math.abs(Number(sp[k]) - scene[k]) < 1e-6; });
        button.classList.toggle('active', lit);
      });

      var toggleWarmth = document.getElementById('toggle-warmth');
      var warmthStatus = document.getElementById('warmth-status');
      if (toggleWarmth && cfg.limit) {
        var warm = Boolean(cfg.limit.warmth);
        toggleWarmth.classList.toggle('on', warm);
        if (warmthStatus) {
          warmthStatus.textContent = warm ? t('TUBE ON') : 'OFF';
          warmthStatus.classList.toggle('active', warm);
        }
      }

      // Update ratio buttons
      var ratioBank = document.getElementById('comp-ratios');
      if (ratioBank && cfg.comp) {
        var r = cfg.comp.ratio;
        Array.prototype.forEach.call(ratioBank.querySelectorAll('.ratio-btn'), function (b) {
          b.classList.toggle('on', Number(b.dataset.ratio) === r);
        });
      }

      this.syncGate();
      this.syncEcho();
      this.syncReverb();
      this.syncPeq();
      this.syncVocalBar();
      this.updateBypassUI();
      this.syncPresetSelect();
    },

    getDspEngine: function () {
      return getDspEngine();
    },

    setDspEngine: function (eng) {
      setDspEngine(eng);
      this.syncDspEngineUI();
      Engine.applySettings(this.settings);
      this.syncVocal();
      this.drawPeq();
      try {
        window.dispatchEvent(new CustomEvent('rack:changed', {
          detail: { takeId: this.currentTakeId ? String(this.currentTakeId) : null, engineChanged: true }
        }));
      } catch (e) {}
    },

    syncDspEngineUI: function () {
      var sw = document.getElementById('rack-dsp-engine-switch');
      if (!sw) { return; }
      var wasmAvail = WasmDsp.supported(Engine.ctx) && !Engine.stripWasmFailed;
      var activeEng = (!wasmAvail || getDspEngine() === 'webaudio') ? 'webaudio' : 'wasm';
      Array.prototype.forEach.call(sw.querySelectorAll('[data-engine]'), function (btn) {
        var isWasm = btn.dataset.engine === 'wasm';
        btn.disabled = isWasm && !wasmAvail;
        if (isWasm && !wasmAvail) {
          btn.title = 'AudioWorklet requires HTTPS or localhost';
        } else if (isWasm) {
          btn.title = 'Rust WASM Unified AudioWorklet DSP';
        }
        btn.classList.toggle('on', btn.dataset.engine === activeEng);
      });
    },

    // ------------------------------------------------------------- DS-201 Noise Suppressor & Gate UI
    gateState: function (mutate) {
      var target = mutate ? this.busTarget() : this.busRead();
      var gt = gateOf(target);
      if (mutate) { target.gate = gt; }
      return gt;
    },

    gateChanged: function (engage) {
      var gt = this.gateState(true);
      if (engage && !gt.enabled) { gt.enabled = true; }
      Engine.applySettings(this.settings);
      this.syncVocal();
      this.syncVocalBar();
      this.syncGate();
      this.debouncedSave();
    },

    applyGatePreset: function (id) {
      var p = GATE_PRESETS_BY_ID[id];
      if (!p) { return; }
      var cur = this.gateState(true);
      var target = this.busTarget();
      target.gate = gateOf({ gate: Object.assign(defaultGate(), p, { enabled: true, scListen: Boolean(cur.scListen) }) });
      this.gateChanged(true);
    },

    stepGatePreset: function (delta) {
      var gt = this.gateState(false);
      var matched = gatePresetOf(gt);
      var idx = matched ? GATE_PRESETS.indexOf(matched) : (delta > 0 ? -1 : 0);
      var next = (idx + delta + GATE_PRESETS.length) % GATE_PRESETS.length;
      this.applyGatePreset(GATE_PRESETS[next].id);
    },

    gateKnobNormOf: function (key, gt) {
      function lin(v, lo, hi) { return Math.max(0, Math.min(1, (Number(v) - lo) / (hi - lo))); }
      function log(v, lo, hi) { return Math.max(0, Math.min(1, Math.log(Math.max(lo, Number(v)) / lo) / Math.log(hi / lo))); }
      switch (key) {
        case 'denoiseAmount': return lin(gt.denoiseAmount, 0, 1);
        case 'denoiseFloor':  return lin(gt.denoiseFloor, -75, -20);
        case 'scHpf':         return log(gt.scHpf, 20, 2000);
        case 'scLpf':         return log(gt.scLpf, 500, 20000);
        case 'threshold':     return lin(gt.threshold, -75, -5);
        case 'range':         return lin(gt.range, -80, 0);
        case 'slope':         return gt.mode === 'gate' ? lin(gt.hysteresis, 0, 12) : log(gt.ratio, 1.5, 20);
        case 'attack':        return log(gt.attack, 0.0002, 0.050);
        case 'hold':          return Math.pow(Math.max(0, Math.min(1, gt.hold / 0.500)), 1 / 1.6);
        case 'release':       return log(gt.release, 0.010, 1.500);
        default:              return 0.5;
      }
    },

    gateApplyKnobNorm: function (key, gt, norm) {
      var u = Math.max(0, Math.min(1, norm));
      function snap(v, step) { return Math.round(v / step) * step; }
      switch (key) {
        case 'denoiseAmount': gt.denoiseAmount = Math.round(u * 100) / 100; break;
        case 'denoiseFloor':  gt.denoiseFloor = snap(-75 + u * 55, 0.5); break;
        case 'scHpf':         gt.scHpf = Math.round(20 * Math.pow(2000 / 20, u)); break;
        case 'scLpf':         gt.scLpf = Math.round(500 * Math.pow(20000 / 500, u)); break;
        case 'threshold':     gt.threshold = snap(-75 + u * 70, 0.5); break;
        case 'range':         gt.range = snap(-80 + u * 80, 0.5); break;
        case 'slope':
          if (gt.mode === 'gate') {
            gt.hysteresis = snap(u * 12, 0.5);
          } else {
            var r = 1.5 * Math.pow(20 / 1.5, u);
            gt.ratio = r >= 10 ? Math.round(r) : (Math.round(r * 10) / 10);
          }
          break;
        case 'attack':        gt.attack = Math.round(0.0002 * Math.pow(0.050 / 0.0002, u) * 10000) / 10000; break;
        case 'hold':          gt.hold = Math.round(Math.pow(u, 1.6) * 500) / 1000; break;
        case 'release':       gt.release = Math.round(0.010 * Math.pow(1.500 / 0.010, u) * 1000) / 1000; break;
      }
    },

    gateFmtKnob: function (key, gt) {
      function fmtDb(v) { var x = Math.round(v * 10) / 10; return (x % 1 ? x.toFixed(1) : String(x)) + ' dB'; }
      switch (key) {
        case 'denoiseAmount': return Math.round(gt.denoiseAmount * 100) + '%';
        case 'denoiseFloor':  return fmtDb(gt.denoiseFloor);
        case 'scHpf':         return gt.scHpf <= 22 ? 'OFF' : (gt.scHpf >= 1000 ? (Math.round(gt.scHpf / 10) / 100) + ' kHz' : Math.round(gt.scHpf) + ' Hz');
        case 'scLpf':         return gt.scLpf >= 19800 ? 'OFF' : (gt.scLpf >= 1000 ? (Math.round(gt.scLpf / 100) / 10) + ' kHz' : Math.round(gt.scLpf) + ' Hz');
        case 'threshold':     return fmtDb(gt.threshold);
        case 'range':         return fmtDb(gt.range);
        case 'slope':
          if (gt.mode === 'gate') { return fmtDb(gt.hysteresis); }
          var r = gt.ratio >= 10 ? Math.round(gt.ratio) : (Math.round(gt.ratio * 10) / 10);
          return r + ':1';
        case 'attack':
          var ams = gt.attack * 1000;
          return (ams < 2 ? ams.toFixed(1) : Math.round(ams)) + ' ms';
        case 'hold':          return Math.round(gt.hold * 1000) + ' ms';
        case 'release':       return gt.release >= 1.0 ? gt.release.toFixed(2) + ' s' : Math.round(gt.release * 1000) + ' ms';
        default:              return '';
      }
    },

    bindGate: function () {
      var self = this;
      var unit = document.getElementById('unit-gate');
      if (!unit) { return; }

      var toggle = document.getElementById('toggle-gate');
      if (toggle) {
        toggle.addEventListener('click', function () {
          var gt = self.gateState(true);
          gt.enabled = !gt.enabled;
          if (!gt.enabled) { gt.scListen = false; }
          self.gateChanged(false);
        });
      }

      var presetSel = document.getElementById('gate-preset-select');
      if (presetSel) {
        presetSel.addEventListener('change', function () {
          if (GATE_PRESETS_BY_ID[this.value]) {
            self.applyGatePreset(this.value);
          }
        });
      }
      var prevBtn = document.getElementById('gate-preset-prev');
      if (prevBtn) { prevBtn.addEventListener('click', function () { self.stepGatePreset(-1); }); }
      var nextBtn = document.getElementById('gate-preset-next');
      if (nextBtn) { nextBtn.addEventListener('click', function () { self.stepGatePreset(1); }); }

      var dnBtn = document.getElementById('gate-btn-denoise');
      if (dnBtn) {
        dnBtn.addEventListener('click', function () {
          var gt = self.gateState(true);
          gt.denoiseOn = !gt.denoiseOn;
          self.gateChanged(gt.denoiseOn);
        });
      }

      var gaBtn = document.getElementById('gate-btn-gate');
      if (gaBtn) {
        gaBtn.addEventListener('click', function () {
          var gt = self.gateState(true);
          gt.gateOn = !gt.gateOn;
          self.gateChanged(gt.gateOn);
        });
      }

      var listenBtn = document.getElementById('gate-btn-listen');
      if (listenBtn) {
        listenBtn.addEventListener('click', function () {
          var gt = self.gateState(true);
          gt.scListen = !gt.scListen;
          self.gateChanged(gt.scListen);
        });
      }

      Array.prototype.forEach.call(unit.querySelectorAll('[data-gate-focus]'), function (btn) {
        btn.addEventListener('click', function () {
          var f = btn.dataset.gateFocus;
          if (GATE_FOCUSES.indexOf(f) < 0) { return; }
          var gt = self.gateState(true);
          gt.denoiseFocus = f;
          gt.denoiseOn = true;
          self.gateChanged(true);
        });
      });

      Array.prototype.forEach.call(unit.querySelectorAll('[data-gate-mode]'), function (btn) {
        btn.addEventListener('click', function () {
          var m = btn.dataset.gateMode;
          if (GATE_MODES.indexOf(m) < 0) { return; }
          var gt = self.gateState(true);
          gt.mode = m;
          gt.gateOn = true;
          self.gateChanged(true);
        });
      });

      Array.prototype.forEach.call(unit.querySelectorAll('.gate-knob'), function (wrap) {
        var key = wrap.dataset.gateKnob;
        if (!key) { return; }
        var start = null;
        wrap.addEventListener('pointerdown', function (e) {
          if (e.button !== 0) { return; }
          e.preventDefault();
          Engine.resume();
          var gt = self.gateState(false);
          start = { y: e.clientY, norm: self.gateKnobNormOf(key, gt) };
          document.body.classList.add('knob-dragging');
          try { wrap.setPointerCapture(e.pointerId); } catch (err) {}
        });
        wrap.addEventListener('pointermove', function (e) {
          if (!start) { return; }
          var sens = e.shiftKey ? 700 : 180;
          var gt = self.gateState(true);
          self.gateApplyKnobNorm(key, gt, start.norm + (start.y - e.clientY) / sens);
          if (key === 'denoiseAmount' || key === 'denoiseFloor') { gt.denoiseOn = true; }
          if (key === 'threshold' || key === 'range' || key === 'slope') { gt.gateOn = true; }
          self.gateChanged(true);
        });
        function dropGateKnob(e) {
          if (!start) { return; }
          start = null;
          document.body.classList.remove('knob-dragging');
          try { wrap.releasePointerCapture(e.pointerId); } catch (err) {}
        }
        wrap.addEventListener('pointerup', dropGateKnob);
        wrap.addEventListener('pointercancel', dropGateKnob);

        wrap.addEventListener('dblclick', function (e) {
          e.preventDefault();
          var gt = self.gateState(true);
          var def = defaultGate();
          if (key === 'slope') {
            if (gt.mode === 'gate') { gt.hysteresis = def.hysteresis; } else { gt.ratio = def.ratio; }
          } else {
            gt[key] = def[key];
          }
          self.gateChanged(false);
        });
      });
    },

    syncGate: function () {
      var unit = document.getElementById('unit-gate');
      if (!unit) { return; }
      var self = this;
      var gt = this.gateState(false);

      var toggle = document.getElementById('toggle-gate');
      if (toggle) {
        toggle.classList.toggle('on', gt.enabled);
        toggle.innerHTML = '<span class="led"></span> ' + (gt.enabled ? 'IN' : 'OUT');
      }
      unit.classList.toggle('gate-off', !gt.enabled);
      unit.classList.toggle('denoise-disabled', !gt.denoiseOn);
      unit.classList.toggle('dynamics-disabled', !gt.gateOn);

      var presetSel = document.getElementById('gate-preset-select');
      if (presetSel) {
        var matched = gatePresetOf(gt);
        presetSel.value = matched ? matched.id : 'custom';
      }

      var dnBtn = document.getElementById('gate-btn-denoise');
      var dnLed = document.getElementById('gate-led-denoise');
      if (dnBtn) { dnBtn.classList.toggle('active', gt.denoiseOn); dnBtn.setAttribute('aria-pressed', gt.denoiseOn ? 'true' : 'false'); }
      if (dnLed) { dnLed.classList.toggle('on', Boolean(gt.enabled && gt.denoiseOn)); }

      var gaBtn = document.getElementById('gate-btn-gate');
      var gaLed = document.getElementById('gate-led-gate');
      if (gaBtn) { gaBtn.classList.toggle('active', gt.gateOn); gaBtn.setAttribute('aria-pressed', gt.gateOn ? 'true' : 'false'); }
      if (gaLed) { gaLed.classList.toggle('on', Boolean(gt.enabled && gt.gateOn)); }

      var listenBtn = document.getElementById('gate-btn-listen');
      if (listenBtn) {
        listenBtn.classList.toggle('active', Boolean(gt.scListen));
        listenBtn.setAttribute('aria-pressed', gt.scListen ? 'true' : 'false');
      }

      Array.prototype.forEach.call(unit.querySelectorAll('[data-gate-focus]'), function (btn) {
        btn.classList.toggle('active', btn.dataset.gateFocus === gt.denoiseFocus);
      });
      Array.prototype.forEach.call(unit.querySelectorAll('[data-gate-mode]'), function (btn) {
        btn.classList.toggle('active', btn.dataset.gateMode === gt.mode);
      });

      var slopeLbl = document.getElementById('gate-slope-lbl');
      if (slopeLbl) { slopeLbl.textContent = gt.mode === 'gate' ? t('HYST') : t('RATIO'); }

      Array.prototype.forEach.call(unit.querySelectorAll('.gate-knob'), function (wrap) {
        var key = wrap.dataset.gateKnob;
        if (!key) { return; }
        var norm = self.gateKnobNormOf(key, gt);
        var dial = wrap.querySelector('.gate-knob-dial');
        if (dial) { dial.style.transform = 'rotate(' + (-135 + norm * 270) + 'deg)'; }
        var valEl = wrap.querySelector('.gate-knob-val');
        if (valEl) { valEl.textContent = self.gateFmtKnob(key, gt); }
      });
    },

    // ------------------------------------------------------------- 501 Chorus Echo UI
    ECHO_KNOB_SPECS: {
      chorusIntensity: { min: 0, max: 1, step: 0.01 },
      mode:            { min: 1, max: 6, step: 1 },
      echoVolume:      { min: 0, max: 1, step: 0.01 },
      intensity:       { min: 0, max: 1, step: 0.01 },
      repeatRate:      { min: 0, max: 1, step: 0.01 },
      reverbVolume:    { min: 0, max: 1, step: 0.01 },
      bass:            { min: -10, max: 10, step: 0.5 },
      treble:          { min: -10, max: 10, step: 0.5 }
    },

    echoState: function (mutate) {
      var target = mutate ? this.busTarget() : this.busRead();
      var ec = echoOf(target);
      if (mutate) { target.echo = ec; }
      return ec;
    },

    echoChanged: function (engage) {
      var ec = this.echoState(true);
      if (engage && !ec.enabled) { ec.enabled = true; }
      Engine.applySettings(this.settings);
      this.syncVocal();
      this.syncVocalBar();
      this.syncEcho();
      this.debouncedSave();
    },

    applyEchoPreset: function (id) {
      var p = ECHO_PRESETS_BY_ID[id];
      if (!p) { return; }
      var cur = this.echoState(true);
      var keptBpm = this.currentTakeBpm || cur.bpm || 120;
      var keptEngine = cur.engine;
      var target = this.busTarget();
      var nextEcho = Object.assign(defaultEcho(), p, { enabled: true, bpm: keptBpm });
      if (keptEngine) { nextEcho.engine = keptEngine; }
      target.echo = echoOf({ echo: nextEcho });
      this.echoChanged(true);
    },

    stepEchoPreset: function (delta) {
      var ec = this.echoState(false);
      var matched = echoPresetOf(ec);
      var idx = matched ? ECHO_PRESETS.indexOf(matched) : (delta > 0 ? -1 : 0);
      var next = (idx + delta + ECHO_PRESETS.length) % ECHO_PRESETS.length;
      this.applyEchoPreset(ECHO_PRESETS[next].id);
    },

    bindEcho: function () {
      var self = this;
      var unit = document.getElementById('unit-echo');
      if (!unit) { return; }

      var toggle = document.getElementById('toggle-echo');
      if (toggle) {
        toggle.addEventListener('click', function () {
          var ec = self.echoState(true);
          ec.enabled = !ec.enabled;
          self.echoChanged(false);
        });
      }

      var presetSel = document.getElementById('echo-preset-select');
      if (presetSel) {
        presetSel.addEventListener('change', function () {
          if (ECHO_PRESETS_BY_ID[this.value]) {
            self.applyEchoPreset(this.value);
          }
        });
      }
      var prevBtn = document.getElementById('echo-preset-prev');
      if (prevBtn) { prevBtn.addEventListener('click', function () { self.stepEchoPreset(-1); }); }
      var nextBtn = document.getElementById('echo-preset-next');
      if (nextBtn) { nextBtn.addEventListener('click', function () { self.stepEchoPreset(1); }); }

      var directBtn = document.getElementById('echo-btn-direct');
      if (directBtn) {
        directBtn.addEventListener('click', function () {
          var ec = self.echoState(true);
          ec.directSig = !ec.directSig;
          self.echoChanged(true);
        });
      }

      function bindPush(id, field) {
        var btn = document.getElementById(id);
        if (!btn) { return; }
        btn.addEventListener('click', function () {
          var ec = self.echoState(true);
          ec[field] = !ec[field];
          self.echoChanged(ec[field]);
        });
      }
      bindPush('echo-btn-chorus', 'chorusOn');
      bindPush('echo-btn-echo', 'echoOn');
      bindPush('echo-btn-sos', 'sosOn');

      var repBtn = document.getElementById('echo-btn-repeat-mode');
      if (repBtn) {
        repBtn.addEventListener('click', function () {
          var ec = self.echoState(true);
          ec.repeatMode = ec.repeatMode === 'single' ? 'repeat' : 'single';
          self.echoChanged(true);
        });
      }

      var syncBtn = document.getElementById('echo-btn-sync');
      if (syncBtn) {
        syncBtn.addEventListener('click', function () {
          var ec = self.echoState(true);
          ec.sync = !ec.sync;
          if (ec.sync && self.currentTakeBpm) { ec.bpm = self.currentTakeBpm; }
          self.echoChanged(true);
        });
      }

      var bpmInput = document.getElementById('echo-bpm-input');
      if (bpmInput) {
        bpmInput.addEventListener('change', function () {
          var n = Math.round(Number(this.value));
          if (isNaN(n)) { self.syncEcho(); return; }
          var ec = self.echoState(true);
          ec.bpm = Math.min(240, Math.max(40, n));
          self.echoChanged(ec.sync);
        });
      }

      Array.prototype.forEach.call(unit.querySelectorAll('.echo-knob'), function (wrap) {
        var key = wrap.dataset.echoKnob;
        var sp = self.ECHO_KNOB_SPECS[key];
        if (!key || !sp) { return; }
        var start = null;

        function normOf(ec) {
          if (key === 'repeatRate' && ec.sync) {
            var idx = ECHO_SYNC_DIVS.findIndex(function (d) { return d.id === ec.syncDiv; });
            return (idx >= 0 ? idx : 3) / (ECHO_SYNC_DIVS.length - 1);
          }
          return (Number(ec[key]) - sp.min) / (sp.max - sp.min);
        }

        function applyNorm(ec, norm) {
          var clamped = Math.max(0, Math.min(1, norm));
          if (key === 'repeatRate' && ec.sync) {
            var idx = Math.round(clamped * (ECHO_SYNC_DIVS.length - 1));
            ec.syncDiv = ECHO_SYNC_DIVS[idx].id;
            return;
          }
          var raw = sp.min + clamped * (sp.max - sp.min);
          var snapped = Math.round(raw / sp.step) * sp.step;
          ec[key] = Math.round(snapped * 1000) / 1000;
        }

        wrap.addEventListener('pointerdown', function (e) {
          if (e.button !== 0) { return; }
          e.preventDefault();
          Engine.resume();
          var ec = self.echoState(false);
          start = { y: e.clientY, norm: normOf(ec) };
          document.body.classList.add('knob-dragging');
          try { wrap.setPointerCapture(e.pointerId); } catch (err) {}
        });
        wrap.addEventListener('pointermove', function (e) {
          if (!start) { return; }
          var sens = e.shiftKey ? 700 : 180;
          var ec = self.echoState(true);
          applyNorm(ec, start.norm + (start.y - e.clientY) / sens);
          self.echoChanged(true);
        });
        function dropEchoKnob(e) {
          if (!start) { return; }
          start = null;
          document.body.classList.remove('knob-dragging');
          try { wrap.releasePointerCapture(e.pointerId); } catch (err) {}
        }
        wrap.addEventListener('pointerup', dropEchoKnob);
        wrap.addEventListener('pointercancel', dropEchoKnob);

        wrap.addEventListener('dblclick', function (e) {
          e.preventDefault();
          var ec = self.echoState(true);
          var def = defaultEcho();
          if (key === 'repeatRate' && ec.sync) {
            ec.syncDiv = def.syncDiv;
          } else {
            ec[key] = def[key];
          }
          self.echoChanged(false);
        });
      });
    },

    syncEcho: function () {
      var unit = document.getElementById('unit-echo');
      if (!unit) { return; }
      var self = this;
      var ec = this.echoState(false);

      var toggle = document.getElementById('toggle-echo');
      if (toggle) {
        toggle.classList.toggle('on', ec.enabled);
        toggle.innerHTML = '<span class="led"></span> ' + (ec.enabled ? 'IN' : 'OUT');
      }
      unit.classList.toggle('echo-off', !ec.enabled);

      var presetSel = document.getElementById('echo-preset-select');
      if (presetSel) {
        var matched = echoPresetOf(ec);
        presetSel.value = matched ? matched.id : 'custom';
      }

      var directBtn = document.getElementById('echo-btn-direct');
      if (directBtn) {
        directBtn.classList.toggle('active', ec.directSig);
        directBtn.textContent = ec.directSig ? 'DIRECT ON' : 'DIRECT OFF';
      }

      function paintSwitch(btnId, ledId, on) {
        var b = document.getElementById(btnId);
        var l = document.getElementById(ledId);
        if (b) { b.classList.toggle('active', on); b.setAttribute('aria-pressed', on ? 'true' : 'false'); }
        if (l) { l.classList.toggle('on', Boolean(ec.enabled && on)); }
      }
      paintSwitch('echo-btn-chorus', 'echo-led-chorus', ec.chorusOn);
      paintSwitch('echo-btn-echo', 'echo-led-echo', ec.echoOn);
      paintSwitch('echo-btn-sos', 'echo-led-sos', ec.sosOn);

      var repBtn = document.getElementById('echo-btn-repeat-mode');
      if (repBtn) {
        var isRep = ec.repeatMode !== 'single';
        repBtn.classList.toggle('active', isRep);
        repBtn.textContent = isRep ? 'REPEAT' : 'SINGLE';
      }

      var syncBtn = document.getElementById('echo-btn-sync');
      if (syncBtn) {
        syncBtn.classList.toggle('active', ec.sync);
        syncBtn.setAttribute('aria-pressed', ec.sync ? 'true' : 'false');
      }
      var bpmInput = document.getElementById('echo-bpm-input');
      if (bpmInput) {
        bpmInput.disabled = !ec.sync;
        if (document.activeElement !== bpmInput) {
          bpmInput.value = String(ec.sync ? ec.bpm : (this.currentTakeBpm || ec.bpm || 120));
        }
      }

      var times = echoDelayTimes(ec);
      Array.prototype.forEach.call(unit.querySelectorAll('.echo-knob'), function (wrap) {
        var key = wrap.dataset.echoKnob;
        var sp = self.ECHO_KNOB_SPECS[key];
        if (!key || !sp) { return; }
        var norm;
        var text = '';
        if (key === 'mode') {
          norm = (ec.mode - 1) / 5;
          text = ECHO_MODE_LABELS[ec.mode] || String(ec.mode);
        } else if (key === 'repeatRate') {
          if (ec.sync) {
            var idx = ECHO_SYNC_DIVS.findIndex(function (d) { return d.id === ec.syncDiv; });
            var d = ECHO_SYNC_DIVS[idx >= 0 ? idx : 3];
            norm = (idx >= 0 ? idx : 3) / (ECHO_SYNC_DIVS.length - 1);
            text = d.label + ' (' + times.primaryMs + 'ms)';
          } else {
            norm = ec.repeatRate;
            text = times.primaryMs >= 1000 ? (times.primaryMs / 1000).toFixed(2) + 's' : times.primaryMs + ' ms';
          }
        } else if (key === 'bass' || key === 'treble') {
          norm = (ec[key] - sp.min) / (sp.max - sp.min);
          text = (ec[key] > 0 ? '+' : '') + ec[key].toFixed(ec[key] % 1 ? 1 : 0) + ' dB';
        } else if (key === 'reverbVolume') {
          norm = ec.reverbVolume;
          text = ec.reverbVolume <= 0.005 ? 'OFF' : Math.round(ec.reverbVolume * 100) + '%';
        } else {
          norm = (Number(ec[key]) - sp.min) / (sp.max - sp.min);
          text = Math.round(Number(ec[key]) * 100) + '%';
        }
        var dial = wrap.querySelector('.echo-knob-dial');
        if (dial) { dial.style.transform = 'rotate(' + (-135 + Math.max(0, Math.min(1, norm)) * 270) + 'deg)'; }
        var valEl = wrap.querySelector('.echo-knob-val');
        if (valEl) { valEl.textContent = text; }
      });
    },

    // ------------------------------------------------------------- 480L Mastering Reverb UI
    REVERB_SPECS: {
      rtMid:      { min: 0.2,  max: 12.0,  log: true,  label: 'RT MID' },
      preDelay:   { min: 0,    max: 250,   log: false, label: 'PRE-DELAY' },
      size:       { min: 10,   max: 70,    log: false, label: 'ROOM SIZE' },
      hfCut:      { min: 1000, max: 20000, log: true,  label: 'HF ROLLOFF' },
      shape:      { min: 0,    max: 100,   log: false, label: 'SHAPE' },
      mix:        { min: 0,    max: 1,     log: false, label: 'WET MIX' },
      bassMult:   { min: 0.2,  max: 2.5,   log: false, label: 'BASS MULT' },
      crossover:  { min: 100,  max: 2000,  log: true,  label: 'CROSSOVER' },
      diffusion:  { min: 0,    max: 100,   log: false, label: 'DIFFUSION' },
      spin:       { min: 0,    max: 100,   log: false, label: 'SPIN' },
      wander:     { min: 0,    max: 100,   log: false, label: 'WANDER' },
      hpf:        { min: 20,   max: 500,   log: true,  label: 'PRE HPF' },
      lpf:        { min: 1000, max: 20000, log: true,  label: 'PRE LPF' },
      duckThresh: { min: -48,  max: 0,     log: false, label: 'DUCK THR' },
      duckAmount: { min: 0,    max: 100,   log: false, label: 'DUCK AMT' },
      inMS:       { min: -100, max: 100,   log: false, label: 'IN M/S' },
      outMS:      { min: -100, max: 100,   log: false, label: 'OUT M/S' },
      width:      { min: 0,    max: 150,   log: false, label: 'WET WIDTH' },
      monoBelow:  { min: 20,   max: 500,   log: true,  label: 'MONO BELOW' },
      output:     { min: -12,  max: 12,    log: false, label: 'OUT TRIM' }
    },

    reverbState: function (mutate) {
      var target = mutate ? this.busTarget() : this.busRead();
      var rv = reverbOf(target);
      if (mutate) { target.reverb = rv; }
      return rv;
    },

    reverbNormOf: function (key, val, rv) {
      var sp = this.REVERB_SPECS[key];
      if (!sp) { return 0; }
      if (key === 'mix') {
        var top = (rv && rv.masteringScale) ? 0.10 : 1.0;
        return Math.max(0, Math.min(1, Number(val) / top));
      }
      if (sp.log) {
        return Math.max(0, Math.min(1, Math.log(Math.max(sp.min, val) / sp.min) / Math.log(sp.max / sp.min)));
      }
      return Math.max(0, Math.min(1, (val - sp.min) / (sp.max - sp.min)));
    },

    reverbValFromNorm: function (key, norm, rv) {
      var sp = this.REVERB_SPECS[key];
      if (!sp) { return 0; }
      var tNorm = Math.max(0, Math.min(1, norm));
      if (key === 'mix') {
        if (rv && rv.masteringScale) {
          return Math.round(tNorm * 100) / 1000;  // 0.0% .. 10.0% in 0.1% steps
        }
        return Math.round(tNorm * 100) / 100;     // 0% .. 100% in 1% steps
      }
      var raw = sp.log ? sp.min * Math.pow(sp.max / sp.min, tNorm) : sp.min + tNorm * (sp.max - sp.min);
      if (key === 'rtMid' || key === 'bassMult') { return Math.round(raw * 20) / 20; }
      if (key === 'output') { return Math.round(raw * 2) / 2; }
      if (key === 'hfCut' || key === 'lpf') { return raw >= 19800 ? 20000 : Math.round(raw / 50) * 50; }
      if (key === 'hpf' || key === 'monoBelow') { return raw <= 21 ? 20 : Math.round(raw); }
      return Math.round(raw);
    },

    reverbFmt: function (key, val, rv) {
      if (key === 'rtMid') { return (val >= 10 ? val.toFixed(1) : val.toFixed(2)) + 's'; }
      if (key === 'preDelay') { return Math.round(val) + 'ms'; }
      if (key === 'size') { return Math.round(val) + 'm'; }
      if (key === 'hfCut') { return val >= 20000 ? 'OFF' : (val >= 1000 ? (val / 1000).toFixed(1) + 'k' : Math.round(val) + 'Hz'); }
      if (key === 'lpf') { return val >= 20000 ? 'OFF' : (val >= 1000 ? (val / 1000).toFixed(1) + 'k' : Math.round(val) + 'Hz'); }
      if (key === 'hpf' || key === 'monoBelow') { return val <= 20 ? 'OFF' : Math.round(val) + ' Hz'; }
      if (key === 'crossover') { return val >= 1000 ? (val / 1000).toFixed(2) + 'k' : Math.round(val) + ' Hz'; }
      if (key === 'mix') {
        var pct = val * 100;
        return ((rv && rv.masteringScale) || pct < 10 ? pct.toFixed(1) : Math.round(pct)) + '%';
      }
      if (key === 'bassMult') { return val.toFixed(2) + 'x'; }
      if (key === 'duckThresh') { return Math.round(val) + ' dB'; }
      if (key === 'output') { return (val > 0 ? '+' : '') + val.toFixed(1) + ' dB'; }
      if (key === 'inMS' || key === 'outMS') {
        var r = Math.round(val);
        if (Math.abs(r) <= 1) { return 'BAL'; }
        return r < 0 ? ('M ' + Math.abs(r) + '%') : ('S ' + r + '%');
      }
      return Math.round(val) + '%';
    },

    reverbSetReadout: function (text) {
      var el = document.getElementById('rev-led-param');
      if (el) { el.textContent = text; }
    },

    reverbChanged: function (engage, readoutKey) {
      var rv = this.reverbState(true);
      if (engage && !rv.enabled) { rv.enabled = true; }
      Engine.applySettings(this.settings);
      this.syncVocal();
      this.syncVocalBar();
      this.syncReverb(readoutKey);
      this.debouncedSave();
    },

    bindReverb: function () {
      var self = this;
      var unit = document.getElementById('unit-reverb');
      if (!unit) { return; }

      var toggle = document.getElementById('toggle-reverb');
      if (toggle) {
        toggle.addEventListener('click', function () {
          var rv = self.reverbState(true);
          rv.enabled = !rv.enabled;
          self.reverbChanged(false);
        });
      }

      var deltaBtn = document.getElementById('rev-btn-delta');
      if (deltaBtn) {
        deltaBtn.addEventListener('click', function () {
          var rv = self.reverbState(true);
          rv.delta = !rv.delta;
          self.reverbChanged(rv.delta);
        });
      }

      var viewSwitch = document.getElementById('rev-view-switch');
      if (viewSwitch) {
        viewSwitch.addEventListener('click', function (e) {
          var btn = e.target.closest('[data-rev-view]');
          if (!btn) { return; }
          var rv = self.reverbState(true);
          rv.view = btn.dataset.revView === 'larc' ? 'larc' : 'mastering';
          self.syncReverb();
          self.fitToWindow();
          self.debouncedSave();
        });
      }

      var mscaleBtn = document.getElementById('rev-btn-mscale');
      if (mscaleBtn) {
        mscaleBtn.addEventListener('click', function () {
          var rv = self.reverbState(true);
          rv.masteringScale = !rv.masteringScale;
          self.syncReverb('mix');
          self.debouncedSave();
        });
      }

      var slopeBtn = document.getElementById('rev-btn-slope');
      if (slopeBtn) {
        slopeBtn.addEventListener('click', function () {
          var rv = self.reverbState(true);
          rv.eqSlope = rv.eqSlope === 12 ? 24 : 12;
          self.reverbChanged(true);
          self.reverbSetReadout('PRE-EQ SLOPE  ' + rv.eqSlope + ' dB/OCT');
        });
      }

      var progBank = document.getElementById('rev-programs');
      if (progBank) {
        progBank.addEventListener('click', function (e) {
          var btn = e.target.closest('[data-rev-prog]');
          if (!btn || !REVERB_PROGRAMS[btn.dataset.revProg]) { return; }
          var p = REVERB_PROGRAMS[btn.dataset.revProg];
          var rv = self.reverbState(true);
          rv.program = btn.dataset.revProg;
          rv.rtMid = p.rtMid;
          rv.preDelay = p.preDelay;
          rv.size = p.size;
          rv.hfCut = p.hfCut;
          rv.shape = p.shape;
          rv.bassMult = p.bassMult;
          rv.crossover = p.crossover;
          rv.diffusion = p.diffusion;
          rv.spin = p.spin;
          rv.wander = p.wander;
          self.reverbChanged(true);
        });
      }

      var presetSel = document.getElementById('rev-preset-select');
      if (presetSel) {
        presetSel.addEventListener('change', function () {
          if (REVERB_PRESETS_BY_ID[this.value]) {
            self.applyReverbPreset(this.value);
          }
        });
      }
      var prevPreset = document.getElementById('rev-preset-prev');
      if (prevPreset) {
        prevPreset.addEventListener('click', function () { self.stepReverbPreset(-1); });
      }
      var nextPreset = document.getElementById('rev-preset-next');
      if (nextPreset) {
        nextPreset.addEventListener('click', function () { self.stepReverbPreset(1); });
      }

      // 6 Classic Vertical LARC Faders
      Array.prototype.forEach.call(unit.querySelectorAll('.rev-fader-col'), function (col) {
        var key = col.dataset.revFader;
        var track = col.querySelector('.rev-fader-track');
        if (!key || !track) { return; }
        var dragging = false;

        function setFromClientY(clientY) {
          var box = track.getBoundingClientRect();
          if (!box.height) { return; }
          var norm = 1 - (clientY - box.top) / box.height;
          var rv = self.reverbState(true);
          rv[key] = self.reverbValFromNorm(key, norm, rv);
          self.reverbChanged(true, key);
        }

        track.addEventListener('pointerdown', function (e) {
          if (e.button !== 0) { return; }
          e.preventDefault();
          Engine.resume();
          dragging = true;
          try { track.setPointerCapture(e.pointerId); } catch (err) {}
          setFromClientY(e.clientY);
        });
        track.addEventListener('pointermove', function (e) {
          if (!dragging) { return; }
          setFromClientY(e.clientY);
        });
        function endDrag(e) {
          if (!dragging) { return; }
          dragging = false;
          try { track.releasePointerCapture(e.pointerId); } catch (err) {}
        }
        track.addEventListener('pointerup', endDrag);
        track.addEventListener('pointercancel', endDrag);

        track.addEventListener('dblclick', function (e) {
          e.preventDefault();
          var rv = self.reverbState(true);
          var prog = REVERB_PROGRAMS[rv.program] || REVERB_PROGRAMS.large_hall;
          rv[key] = prog[key] !== undefined ? prog[key] : defaultReverb()[key];
          self.reverbChanged(false, key);
        });
      });

      // Mastering View & Output Trim Rotary Knobs
      Array.prototype.forEach.call(unit.querySelectorAll('.rev-knob'), function (wrap) {
        var key = wrap.dataset.revKnob;
        var dial = wrap.querySelector('.knob-dial');
        if (!key || !dial) { return; }
        var start = null;

        wrap.addEventListener('pointerdown', function (e) {
          if (e.button !== 0) { return; }
          e.preventDefault();
          Engine.resume();
          var rv = self.reverbState(false);
          start = { y: e.clientY, norm: self.reverbNormOf(key, rv[key], rv) };
          document.body.classList.add('knob-dragging');
          try { wrap.setPointerCapture(e.pointerId); } catch (err) {}
        });
        wrap.addEventListener('pointermove', function (e) {
          if (!start) { return; }
          var sens = e.shiftKey ? 700 : 180;
          var rv = self.reverbState(true);
          rv[key] = self.reverbValFromNorm(key, start.norm + (start.y - e.clientY) / sens, rv);
          self.reverbChanged(true, key);
        });
        function dropKnob(e) {
          if (!start) { return; }
          start = null;
          document.body.classList.remove('knob-dragging');
          try { wrap.releasePointerCapture(e.pointerId); } catch (err) {}
        }
        wrap.addEventListener('pointerup', dropKnob);
        wrap.addEventListener('pointercancel', dropKnob);

        wrap.addEventListener('dblclick', function (e) {
          e.preventDefault();
          var rv = self.reverbState(true);
          var prog = REVERB_PROGRAMS[rv.program] || REVERB_PROGRAMS.large_hall;
          rv[key] = prog[key] !== undefined ? prog[key] : defaultReverb()[key];
          self.reverbChanged(false, key);
        });
      });
    },

    applyReverbPreset: function (id) {
      var p = REVERB_PRESETS_BY_ID[id];
      if (!p) { return; }
      var rv = this.reverbState(true);
      REVERB_PRESET_KEYS.forEach(function (key) { rv[key] = p[key]; });
      rv.output = 0;
      rv.delta = false;
      rv.masteringScale = this.activeBus !== 'vocal';
      rv.enabled = true;
      this.reverbChanged(true);
    },

    stepReverbPreset: function (dir) {
      var rv = this.reverbState(false);
      var cur = reverbPresetOf(rv);
      var idx = cur ? REVERB_PRESET_LIST.indexOf(cur) : -1;
      var next = idx < 0
        ? (dir >= 0 ? 0 : REVERB_PRESET_LIST.length - 1)
        : (idx + dir + REVERB_PRESET_LIST.length) % REVERB_PRESET_LIST.length;
      this.applyReverbPreset(REVERB_PRESET_LIST[next].id);
    },

    syncReverb: function (activeKey) {
      var unit = document.getElementById('unit-reverb');
      if (!unit) { return; }
      var self = this;
      var rv = this.reverbState(false);
      var prog = REVERB_PROGRAMS[rv.program] || REVERB_PROGRAMS.large_hall;
      var matchedPreset = reverbPresetOf(rv);

      var presetSel = document.getElementById('rev-preset-select');
      if (presetSel) {
        var wantVal = matchedPreset ? matchedPreset.id : 'custom';
        if (presetSel.value !== wantVal) { presetSel.value = wantVal; }
      }

      var toggle = document.getElementById('toggle-reverb');
      if (toggle) {
        toggle.classList.toggle('on', rv.enabled);
        toggle.innerHTML = '<span class="led"></span> ' + (rv.enabled ? 'IN' : 'OUT');
      }
      var deltaBtn = document.getElementById('rev-btn-delta');
      if (deltaBtn) { deltaBtn.classList.toggle('active', Boolean(rv.delta)); }

      var isLarc = rv.view === 'larc';
      unit.classList.toggle('is-larc', isLarc);
      Array.prototype.forEach.call(unit.querySelectorAll('[data-rev-view]'), function (b) {
        b.classList.toggle('active', b.dataset.revView === rv.view);
      });

      var mscaleBtn = document.getElementById('rev-btn-mscale');
      if (mscaleBtn) {
        mscaleBtn.classList.toggle('active', Boolean(rv.masteringScale));
        var span = mscaleBtn.querySelector('span:last-child');
        if (span) { span.textContent = rv.masteringScale ? '0\u201310%' : '0\u2013100%'; }
      }
      var slopeBtn = document.getElementById('rev-btn-slope');
      if (slopeBtn) {
        slopeBtn.textContent = rv.eqSlope + ' dB';
        slopeBtn.classList.toggle('active', rv.eqSlope === 24);
      }

      Array.prototype.forEach.call(unit.querySelectorAll('[data-rev-prog]'), function (b) {
        b.classList.toggle('active', b.dataset.revProg === rv.program);
      });

      // Red Dot-Matrix LED Display
      var progEl = document.getElementById('rev-led-prog');
      if (progEl) {
        progEl.textContent = matchedPreset
          ? (matchedPreset.code + ' ' + matchedPreset.name.toUpperCase())
          : prog.label;
      }
      var badgeEl = document.getElementById('rev-led-badge');
      if (badgeEl) {
        badgeEl.textContent = rv.delta ? 'DELTA WET' : (rv.masteringScale ? 'M-SCALE 0-10%' : 'FULL 0-100%');
        badgeEl.classList.toggle('is-delta', Boolean(rv.delta));
      }
      if (activeKey && this.REVERB_SPECS[activeKey]) {
        this.reverbSetReadout(this.REVERB_SPECS[activeKey].label + '  ' + this.reverbFmt(activeKey, rv[activeKey], rv));
      } else {
        this.reverbSetReadout('MIX ' + this.reverbFmt('mix', rv.mix, rv) + ' \u00B7 RT ' + this.reverbFmt('rtMid', rv.rtMid, rv) + ' \u00B7 ' + Math.round(rv.size) + 'm');
      }

      // Sync 6 LARC Vertical Faders
      Array.prototype.forEach.call(unit.querySelectorAll('.rev-fader-col'), function (col) {
        var key = col.dataset.revFader;
        var norm = self.reverbNormOf(key, rv[key], rv);
        var pct = Math.round(norm * 1000) / 10;
        var cap = col.querySelector('.rev-fader-cap');
        var fill = col.querySelector('.rev-fader-fill');
        var valEl = col.querySelector('.rev-fader-val');
        if (cap) { cap.style.bottom = 'calc(' + pct + '% - 10px)'; }
        if (fill) { fill.style.height = pct + '%'; }
        if (valEl) { valEl.textContent = self.reverbFmt(key, rv[key], rv); }
      });

      // Sync Mastering View & Output Trim Rotary Knobs
      Array.prototype.forEach.call(unit.querySelectorAll('.rev-knob'), function (wrap) {
        var key = wrap.dataset.revKnob;
        var norm = self.reverbNormOf(key, rv[key], rv);
        var dial = wrap.querySelector('.knob-dial');
        var valEl = wrap.querySelector('.knob-val');
        if (dial) { dial.style.transform = 'rotate(' + (-135 + norm * 270) + 'deg)'; }
        if (valEl) { valEl.textContent = self.reverbFmt(key, rv[key], rv); }
      });
    },

    // ------------------------------------------------------------- The parametric equaliser's screen
    PEQ_COLOURS: ['#22d3ee', '#a3e635', '#fbbf24', '#fb7185', '#c084fc', '#34d399', '#60a5fa'],
    PEQ_RANGES: [6, 12, 18],
    PEQ_KINDS: {
      lowcut: [t('Low cut'), 'M3 17c5 0 6-10 10-10h8'],
      lowshelf: [t('Low shelf'), 'M3 15h5c3 0 3-6 6-6h7'],
      bell: [t('Bell'), 'M3 15h4c3 0 3-8 5-8s2 8 5 8h4'],
      notch: [t('Notch'), 'M3 9h5c3 0 3 9 4 9s1-9 4-9h5'],
      highshelf: [t('High shelf'), 'M3 9h7c3 0 3 6 6 6h5'],
      highcut: [t('High cut'), 'M3 7h8c4 0 5 10 10 10']
    },
    peqBand: 0,          // the band the strip's controls are for

    /* What a band does, in words, for its tooltip: a shelf or a cut acts on everything on one side of its
       frequency, which is easy to miss when it sits far from the end it is named for. */
    peqBandTip: function (band, i) {
      var hz = band.freq >= 1000 ? (Math.round(band.freq / 100) / 10) + ' kHz' : Math.round(band.freq) + ' Hz';
      var gain = Math.round(band.gain * 10) / 10, kind = this.PEQ_KINDS[band.type] ? this.PEQ_KINDS[band.type][0] : band.type;
      var head = t('Band {value}: {kind} at {hz}{value2}', { value: i + 1, kind: kind, hz: hz, value2: peqHasGain(band.type) ? ', ' + (gain > 0 ? '+' : '') + gain + ' dB' : '' });
      var how = gain > 0 ? 'raises' : 'lowers';
      var does = {
        lowcut: t('takes away everything below {hz}', { hz: hz }),
        highcut: t('takes away everything above {hz}', { hz: hz }),
        notch: t('takes out a narrow slice at {hz}', { hz: hz }),
        lowshelf: gain ? t('{how} everything below {hz}', { how: how, hz: hz }) : t('no change yet'),
        highshelf: gain ? t('{how} everything above {hz}', { how: how, hz: hz }) : t('no change yet'),
        bell: gain ? t('{how} the sound around {hz}', { how: how, hz: hz }) : t('no change yet')
      }[band.type] || '';
      return head + (does ? ': ' + does : '') + (band.on === false ? ' (off)' : '');
    },

    /* The settings' equaliser, made whole: older settings have none, and a preset replaces it. */
    peq: function (mutate) {
      var target = mutate ? this.busTarget() : this.busRead();
      var held = target.peq;
      if (!held || !Array.isArray(held.bands) || held.bands.length !== defaultPeq().bands.length) {
        held = peqOf(target);
        if (mutate) { target.peq = held; }
      }
      return held;
    },

    /* Where the graph is drawn within the canvas, and the two scales: frequency by octaves along it,
       decibels up it. */
    peqPlot: function (canvas) {
      var w = canvas.clientWidth, h = canvas.clientHeight, type = this.rackType || 1;
      return { left: 8, top: 10, width: Math.max(10, w - 8 - 38 * type), height: Math.max(10, h - 10 - 20 * type), w: w, h: h,
               range: this.peqRange(), type: type };
    },
    /* How many decibels the graph shows either side of the middle: small for fine moves, large for broad
       ones.  It is how the graph is looked at, not part of the sound, so the browser keeps it. */
    peqRange: function () {
      var kept = 12;
      try { kept = Number(localStorage.getItem('yue2.peqRange')) || 12; } catch (err) { /* private mode */ }
      return this.PEQ_RANGES.indexOf(kept) >= 0 ? kept : 12;
    },
    peqX: function (plot, hz) { return plot.left + plot.width * Math.log(hz / PEQ_FREQ[0]) / Math.log(PEQ_FREQ[1] / PEQ_FREQ[0]); },
    peqHz: function (plot, x) {
      var t = Math.min(1, Math.max(0, (x - plot.left) / plot.width));
      return PEQ_FREQ[0] * Math.pow(PEQ_FREQ[1] / PEQ_FREQ[0], t);
    },
    peqY: function (plot, db) {
      var shown = Math.min(plot.range, Math.max(-plot.range, db));     // a value past the edge is drawn at it
      return plot.top + plot.height * (0.5 - shown / (2 * plot.range));
    },
    peqGainAt: function (plot, y) { return (0.5 - (y - plot.top) / plot.height) * 2 * plot.range; },
    /* A band's handle: at its gain, or on the middle line when its kind has none. */
    peqNode: function (plot, band) {
      return { x: this.peqX(plot, band.freq), y: this.peqY(plot, peqHasGain(band.type) ? band.gain : 0) };
    },

    /* A value of the equaliser has changed: heard at once, kept with the take, shown. */
    peqChanged: function (engage) {
      var peq = this.peq(true);
      if (engage && peq.enabled === false) { peq.enabled = true; }
      Engine.applySettings(this.settings);
      this.syncVocal();
      this.syncVocalBar();
      this.debouncedSave();
      this.syncPeq();
    },

    peqSet: function (index, key, value) {
      var band = this.peq(true).bands[index];
      if (!band) { return; }
      if (key === 'freq') { band.freq = Math.round(Math.min(PEQ_FREQ[1], Math.max(PEQ_FREQ[0], value))); }
      if (key === 'gain') { band.gain = Math.round(Math.min(PEQ_GAIN[1], Math.max(PEQ_GAIN[0], value)) * 10) / 10; }
      if (key === 'q') { band.q = Math.round(Math.min(PEQ_Q[1], Math.max(PEQ_Q[0], value)) * 100) / 100; }
      if (key === 'type' && PEQ_TYPES.indexOf(value) >= 0) {
        // a cut starts without a bump at its corner; a bell or a notch at a middling width
        if (!peqHasWidth(band.type) || (peqHasGain(band.type) !== peqHasGain(value))) {
          band.q = (value === 'lowcut' || value === 'highcut') ? PEQ_BUTTERWORTH : 1;
        }
        band.type = value;
      }
      band.on = true;
    },

    bindPeq: function () {
      var self = this;
      var canvas = document.getElementById('peq-canvas');
      var dots = document.getElementById('peq-dots');
      var types = document.getElementById('peq-types');
      if (!canvas || !dots || !types) { return; }

      dots.innerHTML = this.PEQ_COLOURS.map(function (colour, i) {
        return '<button type="button" class="peq-dot" data-band="' + i + '" style="--band:' + colour + '" title="' + t('Band {value}', { value: i + 1 }) + '">' + (i + 1) + '</button>';
      }).join('');
      types.innerHTML = PEQ_TYPES.map(function (kind) {
        return '<button type="button" class="peq-type" data-kind="' + kind + '" title="' + self.PEQ_KINDS[kind][0] + '" aria-label="' + self.PEQ_KINDS[kind][0] + '">' +
          '<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="' + self.PEQ_KINDS[kind][1] + '"/></svg></button>';
      }).join('');

      dots.addEventListener('click', function (e) {
        var dot = e.target.closest('[data-band]');
        if (!dot) { return; }
        self.peqBand = Number(dot.dataset.band);
        self.syncPeq();
      });
      types.addEventListener('click', function (e) {
        var button = e.target.closest('[data-kind]');
        if (!button) { return; }
        self.peqSet(self.peqBand, 'type', button.dataset.kind);
        self.peqChanged(true);
      });
      var power = document.getElementById('peq-band-on');
      if (power) {
        power.addEventListener('click', function () {
          var band = self.peq(true).bands[self.peqBand];
          band.on = band.on === false;
          self.peqChanged(band.on);
        });
      }
      var toggle = document.getElementById('toggle-peq');
      if (toggle) {
        toggle.addEventListener('click', function () {
          var peq = self.peq(true);
          peq.enabled = peq.enabled === false;
          self.peqChanged(false);
        });
      }
      // Flat: the curve is a straight line again.  A band with a gain goes to 0 dB; a cut or a notch has
      // none, so it is switched off.  Each band keeps its place, its kind and its width, to be used again.
      var flat = document.getElementById('peq-flat');
      if (flat) {
        flat.addEventListener('click', function () {
          self.peq(true).bands.forEach(function (band) {
            if (peqHasGain(band.type)) { band.gain = 0; } else { band.on = false; }
          });
          self.peqChanged(false);
        });
      }
      var range = document.getElementById('peq-range');
      if (range) {
        range.addEventListener('click', function () {
          var next = self.PEQ_RANGES[(self.PEQ_RANGES.indexOf(self.peqRange()) + 1) % self.PEQ_RANGES.length];
          try { localStorage.setItem('yue2.peqRange', String(next)); } catch (err) { /* private mode */ }
          self.syncPeq();
        });
      }

      // The graph: a band's handle is dragged across for its frequency and up and down for its gain
      var drag = null;
      function at(e) {
        // the pointer is in the window's pixels and the graph in its own, which a rack drawn smaller makes larger
        var box = canvas.getBoundingClientRect(), scale = box.width ? canvas.clientWidth / box.width : 1;
        return { x: (e.clientX - box.left) * scale, y: (e.clientY - box.top) * scale };
      }
      function bandAt(point) {
        var plot = self.peqPlot(canvas), reach = 16 * plot.type, best = -1, nearest = reach;
        self.peq().bands.forEach(function (band, i) {
          var node = self.peqNode(plot, band), far = Math.hypot(node.x - point.x, node.y - point.y);
          // the chosen band wins where two handles lie together
          if (far < nearest || (far <= nearest + 0.5 && i === self.peqBand && far < reach)) { nearest = far; best = i; }
        });
        return best;
      }
      canvas.addEventListener('pointerdown', function (e) {
        if (e.button !== 0) { return; }
        var hit = bandAt(at(e));
        if (hit < 0) { return; }
        self.peqBand = hit;
        drag = { band: hit, moved: false };
        try { canvas.setPointerCapture(e.pointerId); } catch (err) {}
        self.syncPeq();
        e.preventDefault();
      });
      canvas.addEventListener('pointermove', function (e) {
        var point = at(e);
        if (!drag) {
          var over = bandAt(point);
          canvas.style.cursor = over >= 0 ? 'grab' : 'default';
          if (!canvas.dataset.tip) { canvas.dataset.tip = canvas.title; }
          canvas.title = over >= 0 ? self.peqBandTip(self.peq().bands[over], over) : canvas.dataset.tip;
          return;
        }
        var plot = self.peqPlot(canvas), band = self.peq().bands[drag.band];
        drag.moved = true;
        self.peqSet(drag.band, 'freq', self.peqHz(plot, point.x));
        if (peqHasGain(band.type)) { self.peqSet(drag.band, 'gain', self.peqGainAt(plot, point.y)); }
        self.peqChanged(true);
      });
      function drop(e) {
        if (!drag) { return; }
        try { canvas.releasePointerCapture(e.pointerId); } catch (err) {}
        drag = null;
      }
      canvas.addEventListener('pointerup', drop);
      canvas.addEventListener('pointercancel', drop);
      canvas.addEventListener('dblclick', function (e) {
        var hit = bandAt(at(e));
        if (hit < 0) { return; }
        self.peq(true).bands[hit] = defaultPeq().bands[hit];
        self.peqBand = hit;
        self.peqChanged(false);
      });
      canvas.addEventListener('wheel', function (e) {
        if (self.bayScrolling()) { return; }
        var hit = bandAt(at(e));
        if (hit < 0) { return; }
        var band = self.peq().bands[hit];
        if (!peqHasWidth(band.type)) { return; }
        e.preventDefault();
        self.peqBand = hit;
        self.peqSet(hit, 'q', band.q * Math.pow(1.12, e.deltaY < 0 ? 1 : -1));
        self.peqChanged(true);
      }, { passive: false });

      // The strip's three knobs, for the chosen band: frequency and width by ratio, gain by decibels
      Array.prototype.forEach.call(document.querySelectorAll('.peq-knob'), function (wrap) {
        var key = wrap.dataset.peq, start = null;
        function turned(from, steps) {
          if (key === 'freq') { return from * Math.pow(PEQ_FREQ[1] / PEQ_FREQ[0], steps / 220); }
          if (key === 'q') { return from * Math.pow(PEQ_Q[1] / PEQ_Q[0], steps / 180); }
          return from + steps * (PEQ_GAIN[1] - PEQ_GAIN[0]) / 180;
        }
        function usable() {
          var band = self.peq().bands[self.peqBand];
          return key === 'freq' || (key === 'gain' ? peqHasGain(band.type) : peqHasWidth(band.type));
        }
        wrap.addEventListener('pointerdown', function (e) {
          if (e.button !== 0 || !usable()) { return; }
          start = { y: e.clientY, value: self.peq().bands[self.peqBand][key] };
          try { wrap.setPointerCapture(e.pointerId); } catch (err) {}
          e.preventDefault();
        });
        wrap.addEventListener('pointermove', function (e) {
          if (!start) { return; }
          self.peqSet(self.peqBand, key, turned(start.value, start.y - e.clientY));
          self.peqChanged(true);
        });
        function let_go(e) {
          if (!start) { return; }
          try { wrap.releasePointerCapture(e.pointerId); } catch (err) {}
          start = null;
        }
        wrap.addEventListener('pointerup', let_go);
        wrap.addEventListener('pointercancel', let_go);
        wrap.addEventListener('dblclick', function () {
          if (!usable()) { return; }
          var first = defaultPeq().bands[self.peqBand], band = self.peq().bands[self.peqBand];
          var cut = band.type === 'lowcut' || band.type === 'highcut';
          self.peqSet(self.peqBand, key, key === 'q' ? (cut ? PEQ_BUTTERWORTH : 1) : first[key]);
          self.peqChanged(true);
        });
      });
    },

    /* The unit's switch and the strip, from the settings. */
    syncPeq: function () {
      var peq = this.peq(), self = this;
      if (this.peqBand >= peq.bands.length) { this.peqBand = 0; }
      var band = peq.bands[this.peqBand], unitIn = peq.enabled !== false;
      var toggle = document.getElementById('toggle-peq');
      if (toggle) {
        toggle.classList.toggle('on', unitIn);
        toggle.innerHTML = '<span class="led"></span> ' + (unitIn ? 'IN' : 'OUT');
      }
      var range = document.getElementById('peq-range');
      if (range) { range.textContent = '\u00b1' + this.peqRange() + ' dB'; }
      var strip = document.getElementById('peq-strip');
      if (!strip) { return; }
      strip.style.setProperty('--band', this.PEQ_COLOURS[this.peqBand]);
      Array.prototype.forEach.call(strip.querySelectorAll('.peq-dot'), function (dot) {
        var i = Number(dot.dataset.band);
        dot.classList.toggle('chosen', i === self.peqBand);
        dot.classList.toggle('off', peq.bands[i].on === false);
        dot.title = self.peqBandTip(peq.bands[i], i);
      });
      Array.prototype.forEach.call(strip.querySelectorAll('.peq-type'), function (button) {
        button.classList.toggle('chosen', button.dataset.kind === band.type);
      });
      var power = document.getElementById('peq-band-on');
      if (power) { power.classList.toggle('on', band.on !== false); }
      Array.prototype.forEach.call(strip.querySelectorAll('.peq-knob'), function (wrap) {
        var key = wrap.dataset.peq, dial = wrap.querySelector('.knob-dial'), label = wrap.querySelector('.knob-val');
        var used = key === 'freq' || (key === 'gain' ? peqHasGain(band.type) : peqHasWidth(band.type));
        var turn = key === 'freq' ? Math.log(band.freq / PEQ_FREQ[0]) / Math.log(PEQ_FREQ[1] / PEQ_FREQ[0])
          : key === 'q' ? Math.log(band.q / PEQ_Q[0]) / Math.log(PEQ_Q[1] / PEQ_Q[0])
          : (band.gain - PEQ_GAIN[0]) / (PEQ_GAIN[1] - PEQ_GAIN[0]);
        wrap.classList.toggle('unused', !used);
        if (dial) { dial.style.transform = 'rotate(' + (-135 + Math.min(1, Math.max(0, used ? turn : 0.5)) * 270) + 'deg)'; }
        if (label) {
          label.textContent = !used ? '\u2013'
            : key === 'freq' ? (band.freq >= 1000 ? (Math.round(band.freq / 10) / 100) + ' kHz' : Math.round(band.freq) + ' Hz')
            : key === 'q' ? band.q.toFixed(2)
            : (band.gain > 0 ? '+' : '') + band.gain.toFixed(1) + ' dB';
        }
      });
      this.drawPeq();
    },

    /* The screen: the scales, what is being heard behind them, each band's own curve in its colour,
       and over them the one line that is all of them together. */
    drawPeq: function () {
      var canvas = document.getElementById('peq-canvas');
      if (!canvas || !canvas.getContext || !canvas.clientWidth) { return; }
      var ratio = (window.devicePixelRatio || 1) * (this.rackZoom || 1), plot = this.peqPlot(canvas), self = this;
      if (canvas.width !== Math.round(plot.w * ratio) || canvas.height !== Math.round(plot.h * ratio)) {
        canvas.width = Math.round(plot.w * ratio);
        canvas.height = Math.round(plot.h * ratio);
      }
      var g = canvas.getContext('2d');
      g.setTransform(ratio, 0, 0, ratio, 0, 0);
      g.clearRect(0, 0, plot.w, plot.h);
      var peq = this.peq(), unitIn = peq.enabled !== false;
      var rate = (Engine.ctx && Engine.ctx.sampleRate) || 48000;
      var eqWasmActive = (getDspEngine() !== 'webaudio') && WasmDsp.supported(Engine.ctx) && !Engine.stripWasmFailed;
      var eqPlotRate = eqWasmActive ? rate * 2 : rate;
      var right = plot.left + plot.width, bottom = plot.top + plot.height, zero = this.peqY(plot, 0);
      // the graph's colours are the unit's, so they follow the theme (styles.css, .unit-peq)
      var curTheme = (document.documentElement && document.documentElement.dataset.theme) || 'dark';
      if (!this._peqInk || this._peqInkTheme !== curTheme) {
        var look = window.getComputedStyle(canvas.closest('.unit-peq') || canvas);
        function colour(name, otherwise) { return (look.getPropertyValue(name) || '').trim() || otherwise; }
        this._peqInk = {
          grid: colour('--peq-grid', 'rgba(255,255,255,0.09)'), faint: colour('--peq-grid-faint', 'rgba(255,255,255,0.035)'),
          zero: colour('--peq-zero', 'rgba(255,255,255,0.22)'), line: colour('--peq-line', 'rgba(255,255,255,0.06)'),
          label: colour('--peq-label', 'rgba(148,163,184,0.75)'), labelZero: colour('--peq-label-zero', 'rgba(226,232,240,0.85)'),
          heard: colour('--peq-heard', 'rgba(148,163,184,0.13)'), heardEdge: colour('--peq-heard-edge', 'rgba(203,213,225,0.28)'),
          total: colour('--peq-total', '#f8fafc'), totalOut: colour('--peq-total-out', 'rgba(148,163,184,0.6)'),
          ring: colour('--peq-ring', 'rgba(15,17,22,0.9)'), ringChosen: colour('--peq-ring-chosen', '#ffffff'), number: colour('--peq-number', '#0b0c10')
        };
        this._peqInkTheme = curTheme;
      }
      var ink = this._peqInk;

      // scales
      g.font = Math.round(10 * plot.type * 10) / 10 + 'px ui-monospace, SFMono-Regular, Menlo, monospace';
      g.textBaseline = 'middle';
      [20, 30, 40, 50, 60, 70, 80, 90, 100, 200, 300, 400, 500, 600, 700, 800, 900, 1000, 2000, 3000, 4000, 5000,
       6000, 7000, 8000, 9000, 10000, 20000].forEach(function (hz) {
        var x = Math.round(self.peqX(plot, hz)) + 0.5, named = [20, 50, 100, 200, 500, 1000, 2000, 5000, 10000, 20000].indexOf(hz) >= 0;
        g.strokeStyle = named ? ink.grid : ink.faint;
        g.beginPath(); g.moveTo(x, plot.top); g.lineTo(x, bottom); g.stroke();
        if (named) {
          g.fillStyle = ink.label;
          g.textAlign = hz === 20 ? 'left' : hz === 20000 ? 'right' : 'center';
          g.fillText(hz >= 1000 ? (hz / 1000) + 'k' : String(hz), x, bottom + 11 * plot.type);
        }
      });
      var step = plot.range === 6 ? 2 : plot.range === 12 ? 3 : 6, lines = [0];
      for (var mark = step; mark < plot.range; mark += step) { lines.push(mark, -mark); }
      lines.forEach(function (db) {
        var y = Math.round(self.peqY(plot, db)) + 0.5;
        g.strokeStyle = db === 0 ? ink.zero : ink.line;
        g.beginPath(); g.moveTo(plot.left, y); g.lineTo(right, y); g.stroke();
        g.fillStyle = db === 0 ? ink.labelZero : ink.label;
        g.textAlign = 'left';
        g.fillText((db > 0 ? '+' : '') + db, right + 6, y);
      });

      // what is heard
      var activeChain = this.meterChain();
      var heard = activeChain.spectrum, audio = document.getElementById('audio');
      if (heard && heard.getFloatFrequencyData && audio && !audio.paused) {
        var bins = this.peqBins && this.peqBins.length === heard.frequencyBinCount ? this.peqBins : (this.peqBins = new Float32Array(heard.frequencyBinCount));
        heard.getFloatFrequencyData(bins);
        var perBin = rate / (2 * bins.length);
        g.beginPath(); g.moveTo(plot.left, bottom);
        for (var sx = 0; sx <= plot.width; sx += 2) {
          var from = Math.floor(this.peqHz(plot, plot.left + sx) / perBin), to = Math.max(from, Math.floor(this.peqHz(plot, plot.left + sx + 2) / perBin));
          var loud = -200;
          for (var bin = from; bin <= to && bin < bins.length; bin++) { if (bins[bin] > loud) { loud = bins[bin]; } }
          var level = Math.min(1, Math.max(0, (loud + 105) / 90));
          g.lineTo(plot.left + sx, bottom - level * plot.height);
        }
        g.lineTo(right, bottom); g.closePath();
        g.fillStyle = ink.heard; g.fill();
        g.strokeStyle = ink.heardEdge; g.lineWidth = 1; g.stroke();
      }

      // each band, then all of them
      var xs = [], total = [];
      for (var px = 0; px <= plot.width; px += 2) { xs.push(px); total.push(0); }
      g.save();
      g.beginPath(); g.rect(plot.left, plot.top, plot.width, plot.height); g.clip();
      peq.bands.forEach(function (band, i) {
        if (!peqBandActive(band)) { return; }
        var shape = peqBandShape(band, true), chosen = i === self.peqBand;
        g.beginPath(); g.moveTo(plot.left, zero);
        xs.forEach(function (px, n) {
          var db = biquadDb(shape, self.peqHz(plot, plot.left + px), eqPlotRate);
          total[n] += db;
          g.lineTo(plot.left + px, self.peqY(plot, db));
        });
        g.lineTo(right, zero); g.closePath();
        g.globalAlpha = (unitIn ? 1 : 0.4) * (chosen ? 0.34 : 0.16);
        g.fillStyle = self.PEQ_COLOURS[i]; g.fill();
        g.globalAlpha = (unitIn ? 1 : 0.4) * (chosen ? 0.95 : 0.55);
        g.strokeStyle = self.PEQ_COLOURS[i]; g.lineWidth = 1.2; g.stroke();
      });
      g.globalAlpha = 1;
      g.beginPath();
      xs.forEach(function (px, n) {
        var y = self.peqY(plot, total[n]);
        if (n) { g.lineTo(plot.left + px, y); } else { g.moveTo(plot.left + px, y); }
      });
      g.strokeStyle = unitIn ? ink.total : ink.totalOut;
      g.lineWidth = 2;
      if (!unitIn) { g.setLineDash([5, 5]); }
      g.stroke();
      g.setLineDash([]);
      g.restore();

      // the handles
      peq.bands.forEach(function (band, i) {
        var node = self.peqNode(plot, band), chosen = i === self.peqBand, on = band.on !== false;
        g.globalAlpha = (unitIn ? 1 : 0.55) * (on ? 1 : 0.35);
        g.beginPath(); g.arc(node.x, node.y, (chosen ? 8 : 6) * plot.type, 0, Math.PI * 2);
        g.fillStyle = self.PEQ_COLOURS[i]; g.fill();
        g.lineWidth = chosen ? 2.5 : 1.5;
        g.strokeStyle = chosen ? ink.ringChosen : ink.ring; g.stroke();
        if (chosen) {
          g.fillStyle = ink.number; g.textAlign = 'center';
          g.font = 'bold ' + Math.round(9 * plot.type * 10) / 10 + 'px ui-monospace, SFMono-Regular, Menlo, monospace';
          g.fillText(String(i + 1), node.x, node.y + 0.5);
        }
      });
      g.globalAlpha = 1;
    },

    /* The preset whose values these settings are: a factory one, then one of the user's.
       Null when they are nobody's preset. */
    presetOf: function (settings) {
      var sound = soundOf(settings);
      var key;
      for (key in PRESETS) {
        if (PRESETS.hasOwnProperty(key) && soundOf(PRESETS[key]) === sound) { return key; }
      }
      var mine = this.getUserPresets();
      for (key in mine) {
        if (mine.hasOwnProperty(key) && soundOf(mine[key]) === sound) { return key; }
      }
      return null;
    },

    vocalPresetOf: function (v) {
      var sound = vocalSoundOf(v);
      var key;
      for (key in VOCAL_PRESETS) {
        if (VOCAL_PRESETS.hasOwnProperty(key) && vocalSoundOf(VOCAL_PRESETS[key]) === sound) { return key; }
      }
      var mine = this.getUserPresets('vocal');
      for (key in mine) {
        if (mine.hasOwnProperty(key) && vocalSoundOf(mine[key]) === sound) { return key; }
      }
      return null;
    },

    /* The preset box says what the rack holds, however it came to hold it: a preset chosen
       here, the settings kept with the take now playing, or Custom once a control has moved. */
    syncPresetSelect: function () {
      var select = document.getElementById('rack-preset-select');
      if (!select) { return; }
      var custom = select.querySelector('option[value="custom"]');
      if (!custom) {
        custom = document.createElement('option');
        custom.value = 'custom'; custom.hidden = true; custom.disabled = true; custom.textContent = t('Custom');
        select.insertBefore(custom, select.firstChild);
      }
      var key = this.activeBus === 'vocal'
        ? (this.vocalPresetOf(this.busRead()) || 'custom')
        : (this.presetOf(this.settings) || 'custom');
      if (select.value !== key) { select.value = key; }
      this.paintPresetButton();
    },

    updateBypassUI: function () {
      var bypassBtn = document.getElementById('rack-master-bypass');
      var bypassLed = document.getElementById('rack-master-led');
      var panel = document.getElementById('rack-panel');
      var activeDot = document.getElementById('rack-active-dot');

      var cfg = this.busRead();
      var isBypassed = Boolean(this.activeBus === 'vocal' ? cfg.bypass : cfg.masterBypass);
      if (bypassBtn) {
        bypassBtn.classList.toggle('bypassed', isBypassed);
        bypassBtn.title = this.activeBus === 'vocal'
          ? t('Toggle Vocal Bypass (A/B audition)')
          : t('Toggle Master Bypass (A/B audition)');
      }
      if (bypassLed) { bypassLed.classList.toggle('off', isBypassed); }
      if (panel) { panel.classList.toggle('master-bypassed', isBypassed); }
      if (activeDot) { activeDot.classList.toggle('hidden', Boolean(this.settings.masterBypass)); }
    },

    /* Turning a control of a module that is out switches the module in: a knob that moved
       and changed nothing would be a puzzle.  Putting a knob back with a double click does not. */
    engage: function (module) {
      var m = this.busTarget()[module];
      if (!m || m.enabled !== false) { return; }
      m.enabled = true;
      this.syncKnobsToState();
    },

    mergeSettings: function (base, override) {
      var out = JSON.parse(JSON.stringify(base));
      if (!override || typeof override !== 'object') { return out; }
      for (var k in override) {
        if (override.hasOwnProperty(k)) {
          if (override[k] && typeof override[k] === 'object' && !Array.isArray(override[k])) {
            out[k] = Object.assign({}, out[k] || {}, override[k]);
          } else {
            out[k] = override[k];
          }
        }
      }
      return out;
    },

    toggle: function (force) {
      var panel = document.getElementById('rack-panel');
      if (!panel) { return; }
      if (typeof force !== 'boolean' && panel.classList.contains('is-open') && window.WindowManager) {
        var visOpen = Boolean(document.body && document.body.classList.contains('visualizer-open'));
        if (panel.classList.contains('wm-minimized') || (!visOpen && window.WindowManager.topmost() !== 'rack-panel')) {
          window.WindowManager.minimize('rack-panel', false);
          window.WindowManager.bringToFront('rack-panel');
          return;
        }
      }
      this.isOpen = (typeof force === 'boolean') ? force : !panel.classList.contains('is-open');
      panel.classList.toggle('is-open', this.isOpen);
      if (!this.isOpen) { this.openPresetMenu(false); }

      var btn = document.getElementById('btn-fx-rack');
      if (btn) { btn.classList.toggle('active', this.isOpen); }

      this.updateTakeCardsUI();

      if (this.isOpen) {
        if (window.WindowManager) {
          window.WindowManager.minimize('rack-panel', false);
          window.WindowManager.bringToFront('rack-panel');
        }
        if (!this.currentTakeId && window.State) {
          var tid = State.playing ||
            (window.Refine && window.Refine.isOpen ? window.Refine.currentTakeId : null) ||
            State.loadedId ||
            (typeof selectedTakeId === 'function' ? selectedTakeId() : null);
          if (tid && typeof takeById === 'function') {
            var t = takeById(tid);
            if (t) { this.onTake(t); }
          }
        }
        if (panel.classList.contains('is-floating')) {
          this.clampFloatingBounds();
        }
        Engine.resume();
        this.syncVocalBar();
        this.fitToWindow();
        this.syncKnobsToState();
        if (!this.animFrame) {
          this.startMeterLoop();
        }
        try {
          window.dispatchEvent(new CustomEvent('rack:changed', {
            detail: { takeId: this.currentTakeId ? String(this.currentTakeId) : null }
          }));
        } catch (e) {}
      } else {
        if (this.animFrame) {
          cancelAnimationFrame(this.animFrame);
          this.animFrame = null;
        }
        this.flushSave();
      }
    },

    updateTakeCardsUI: function () {
      var activeTakeId = this.currentTakeId;
      var isOpen = this.isOpen;
      var cardBtns = document.querySelectorAll('button[data-act="mastering"]');
      var self = this;
      Array.prototype.forEach.call(cardBtns, function (b) {
        var card = b.closest('.take');
        var cardId = card ? card.dataset.id : null;
        b.classList.toggle('active', Boolean(isOpen && cardId && String(cardId) === String(activeTakeId)));
        // Lit while the rack changes how the take sounds: set here as well as when the cards are drawn,
        // so a card answers a switch in the rack at once and not when the list is next read.
        if (cardId) { b.classList.toggle('mastered', self.hasActiveMastering(cardId)); }
      });
      // The editor window has a button of its own for the take it holds, which the page paints.
      if (typeof paintEdMastering === 'function') { paintEdMastering(); }
    },

    syncMasterOriginalBtn: function (take) {
      var btn = document.getElementById('rack-master-original-btn');
      if (!btn) { return; }
      var hasSource = Boolean(
        take && take.kind === 'cover' && take.source_id &&
        window.State && Array.isArray(window.State.sources) &&
        window.State.sources.some(function (s) { return s.id === take.source_id; })
      );
      btn.classList.toggle('hidden', !hasSource);
      btn.disabled = false;
    },

    openForTake: function (take) {
      if (!take) { return; }
      if (!this.currentTakeId || String(this.currentTakeId) !== String(take.id)) {
        this.flushSave();
        this.onTake(take);
      } else {
        this.currentTake = take;
        this.syncMasterOriginalBtn(take);
      }
      this.toggle(true);
    },

    onTake: function (take) {
      if (!take) { return; }
      var audio = document.getElementById('audio');
      // If a different take is actively playing, never overwrite rack state or alter active playback DSP
      if (audio && !audio.paused && !audio.ended && window.State && State.playing && String(State.playing) !== String(take.id)) {
        return;
      }
      if (this.currentTakeId && String(this.currentTakeId) === String(take.id)) {
        this.currentTake = take;
        this.syncMasterOriginalBtn(take);
        return;
      }
      this.flushSave();
      this.currentTakeId = take.id;
      this.currentTake = take;
      this.currentTakeBpm = takeBpmOf(take);
      this.syncMasterOriginalBtn(take);
      this.stopLiveVocal();
      this.vocalSolo = false;
      this.activeBus = 'master';
      this.vocalPlayer = { takeId: take.id, info: null, vocalBuffer: null, backingBuffers: null, sources: [], startedAt: 0, rate: 1, loading: null, separating: false, error: '' };
      Engine.vocalReady = false;
      Engine.vocalSolo = false;
      Engine.vocalMatchDb = 0;
      if (Engine.resetWasmMeters) { Engine.resetWasmMeters(); }
      this.applyBusUI();
      var label = document.getElementById('rack-take-name');
      if (label) { label.textContent = take.title || (t('Take #{id}', { id: take.id })); }

      if (take.fx_chain) {
        try {
          var parsed = typeof take.fx_chain === 'string' ? JSON.parse(take.fx_chain) : take.fx_chain;
          if (parsed && typeof parsed === 'object') {
            this.settings = this.mergeSettings(PRESETS['default'], upgradeSettings(parsed));
            this.keptPayload = JSON.stringify(this.settings);
            this.syncKnobsToState();
            if (Engine.ctx || chainEngaged(this.settings) || spaceOn(this.settings)) {
              Engine.applySettings(this.settings);
            }
            this.syncStems();
            this.syncVocal();
            this.loadVocalPartsInfo(take);
            this.applyFolds(this.settings.folded);
            this.updateTakeCardsUI();
            return;
          }
        } catch (e) {}
      }

      // Until the server says otherwise the take has no settings of its own: the rack is flat for it.  Left holding the
      // last take's, the new take's card lit its M as mastered while they loaded, and kept it lit.
      this.settings = JSON.parse(JSON.stringify(PRESETS['default']));
      this.keptPayload = JSON.stringify(this.settings);
      this.syncKnobsToState();
      if (Engine.ctx) { Engine.applySettings(this.settings); }
      this.loadVocalPartsInfo(take);
      this.updateTakeCardsUI();
      var self = this;
      fetch('/api/takes/' + take.id + '/fx')
        .then(function (res) { return res.ok ? res.json() : {}; })
        .then(function (data) {
          if (self.currentTakeId !== take.id) { return; }
          if (data && Object.keys(data).length > 0) {
            self.settings = self.mergeSettings(PRESETS['default'], upgradeSettings(data));
          } else {
            self.settings = JSON.parse(JSON.stringify(PRESETS['default']));
          }
          self.keptPayload = JSON.stringify(self.settings);
          self.syncKnobsToState();
          if (Engine.ctx || chainEngaged(self.settings) || spaceOn(self.settings)) {
            Engine.applySettings(self.settings);
          }
          self.syncStems();
          self.syncVocal();
          self.syncVocalBar();
          self.applyFolds(self.settings.folded);
          self.updateTakeCardsUI();
        })
        .catch(function () {});
    },

    flushSave: function () {
      if (this.saveTimer) {
        clearTimeout(this.saveTimer);
        this.saveTimer = null;
      }
      if (!this.currentTakeId) { return Promise.resolve(); }
      var takeId = this.currentTakeId;
      var payload = JSON.stringify(this.settings);
      // A take that was only played or saved keeps no settings: nothing was changed
      if (payload === this.keptPayload) { return Promise.resolve(); }
      this.keptPayload = payload;

      // Immediately keep take object in State.takes and loadedTake in-sync
      if (window.State && State.takes) {
        var t = State.takes.find(function (x) { return String(x.id) === String(takeId); });
        if (t) { t.fx_chain = payload; }
      }
      if (window.State && State.loadedTake && String(State.loadedTake.id) === String(takeId)) {
        State.loadedTake.fx_chain = payload;
      }

      return fetch('/api/takes/' + takeId + '/fx', {
        method: 'PUT',
        headers: { 'Content-Type': 'application/json' },
        body: payload
      }).catch(function (err) {
        console.error('Failed to save mastering rack FX for take', takeId, err);
      });
    },

    debouncedSave: function () {
      var self = this;
      this.syncPresetSelect();
      if (!this.currentTakeId && window.State) {
        var tid = State.playing ||
          (window.Refine && window.Refine.isOpen ? window.Refine.currentTakeId : null) ||
          State.loadedId ||
          (typeof selectedTakeId === 'function' ? selectedTakeId() : null);
        if (tid) {
          self.currentTakeId = tid;
          var tObj = (typeof takeById === 'function') ? takeById(tid) : null;
          var label = document.getElementById('rack-take-name');
          if (label && tObj) { label.textContent = tObj.title || (I18N.t('Take #{id}', { id: tObj.id })); }
          self.updateTakeCardsUI();
        }
      }
      if (!this.currentTakeId) { return; }

      var takeId = this.currentTakeId;
      var payload = JSON.stringify(this.settings);

      // Immediately update in-memory
      if (window.State && State.takes) {
        var t = State.takes.find(function (x) { return String(x.id) === String(takeId); });
        if (t) { t.fx_chain = payload; }
      }
      if (window.State && State.loadedTake && String(State.loadedTake.id) === String(takeId)) {
        State.loadedTake.fx_chain = payload;
      }
      this.updateTakeCardsUI();
      try {
        window.dispatchEvent(new CustomEvent('rack:changed', { detail: { takeId: String(takeId) } }));
      } catch (e) {}

      if (this.saveTimer) { clearTimeout(this.saveTimer); }
      this.saveTimer = setTimeout(function () {
        self.saveTimer = null;
        self.keptPayload = payload;
        fetch('/api/takes/' + takeId + '/fx', {
          method: 'PUT',
          headers: { 'Content-Type': 'application/json' },
          body: payload
        }).catch(function (err) {
          console.error('Failed to save mastering rack FX for take', takeId, err);
        });
      }, 350);
    },

    /* The settings a take plays with: the rack's own while it holds that take, otherwise the
       ones kept with the take.  Null when the take has none. */
    settingsFor: function (takeId) {
      if (this.currentTakeId && String(this.currentTakeId) === String(takeId)) {
        return this.settings;
      }
      var kept = null;
      var state = (typeof window !== 'undefined' && window.State) || (typeof State !== 'undefined' ? State : null);
      var takes = (state && state.takes) || [];
      var t = takes.find(function (x) { return String(x.id) === String(takeId); });
      if (!t && state && state.loadedTake && String(state.loadedTake.id) === String(takeId)) {
        t = state.loadedTake;
      }
      if (!t && state && state.saveTake && String(state.saveTake.id) === String(takeId)) {
        t = state.saveTake;
      }
      if (t && t.fx_chain) {
        try {
          kept = typeof t.fx_chain === 'string' ? JSON.parse(t.fx_chain) : t.fx_chain;
        } catch (e) {}
      }
      if (!kept || typeof kept !== 'object') { return null; }
      return this.mergeSettings(PRESETS['default'], upgradeSettings(kept));
    },

    /* Resolves settings for a take, falling back to querying /api/takes/{id}/fx from the server if not held locally. */
    resolveSettings: async function (takeId) {
      var s = this.settingsFor(takeId);
      if (s) { return s; }
      try {
        var resp = await fetch('/api/takes/' + encodeURIComponent(takeId) + '/fx');
        if (resp.ok) {
          var data = await resp.json();
          if (data && Object.keys(data).length > 0) {
            var merged = this.mergeSettings(PRESETS['default'], upgradeSettings(data));
            var state = (typeof window !== 'undefined' && window.State) || (typeof State !== 'undefined' ? State : null);
            var takes = (state && state.takes) || [];
            var t = takes.find(function (x) { return String(x.id) === String(takeId); });
            if (t) { t.fx_chain = data; }
            if (state && state.loadedTake && String(state.loadedTake.id) === String(takeId)) {
              state.loadedTake.fx_chain = data;
            }
            return merged;
          }
        }
      } catch (e) {}
      return null;
    },

    /* Whether the rack changes how this take sounds, which is whether Save has to render it. */
    hasActiveMastering: function (takeId) {
      return chainEngaged(this.settingsFor(takeId));
    },

    /* Whether the rack changes how this take sounds, resolving from the server if not cached locally. */
    hasActiveMasteringAsync: async function (takeId) {
      if (this.hasActiveMastering(takeId)) { return true; }
      var s = await this.resolveSettings(takeId);
      return chainEngaged(s);
    },

    chainEngaged: chainEngaged,
    masterChainEngaged: masterChainEngaged,
    defaultVocal: defaultVocal,
    vocalOf: vocalOf,
    vocalEngaged: vocalEngaged,
    vocalPresets: VOCAL_PRESETS,
    spaceOn: spaceOn,
    defaultSpace: defaultSpace,
    defaultReverb: defaultReverb,
    reverbOf: reverbOf,
    reverbActive: reverbActive,
    reverbPresets: REVERB_PRESET_LIST,
    reverbPresetOf: reverbPresetOf,
    make480Impulse: make480Impulse,
    makeDuckCurve: makeDuckCurve,
    defaultGate: defaultGate,
    gateOf: gateOf,
    gateActive: gateActive,
    gatePresets: GATE_PRESETS,
    gatePresetOf: gatePresetOf,
    makeGateCurve: makeGateCurve,
    makeDenoiseLiftCurve: makeDenoiseLiftCurve,
    defaultEcho: defaultEcho,
    echoOf: echoOf,
    echoActive: echoActive,
    echoPresets: ECHO_PRESETS,
    echoPresetOf: echoPresetOf,
    echoDelayTimes: echoDelayTimes,
    takeBpmOf: takeBpmOf,
    makeSpringImpulse: makeSpringImpulse,
    buildGraph: buildMasteringDspGraph,     // the chain on any context, for renders and for checks
    buildVocalMixer: buildVocalMixer,
    getVocalParts: function (takeId) {
      var p = this.vocalPlayer;
      if (p && String(p.takeId) === String(takeId) && p.info && p.info.available && p.vocalBuffer) {
        return { info: p.info, vocalBuffer: p.vocalBuffer, backingBuffers: p.backingBuffers || [] };
      }
      return null;
    },
    isVocalSolo: function () { return Boolean(this.vocalSolo); },
    wasmDsp: WasmDsp,
    nodeMakeupDb: nodeMakeupDb,
    defaultPeq: defaultPeq,
    peqOf: peqOf,
    peqDb: peqDb,
    peqBandShape: peqBandShape,
    biquadDb: biquadDb,
    upgradeSettings: upgradeSettings,
    soundOf: soundOf,

    /* The take through the chain, as an AudioBuffer: the same nodes and settings as playback, rendered offline at the
       file's own sample rate.  When the Vocal bus is engaged, renders from vocal + backing parts through the vocal
       sub-chain and sums before the Master chain.  Space only when asked; with SOURCE: STEMS, placed stems. */
    renderMasterBuffer: async function (takeId, customSettings, withSpace) {
      var s = customSettings || (await this.resolveSettings(takeId)) || PRESETS['default'];
      if (!withSpace) { s = withoutSpace(s); }     // the take's own file never has Space: it is for headphones
      var OfflineContextClass = window.OfflineAudioContext || window.webkitOfflineAudioContext;

      var needVocal = Boolean(!s.masterBypass && vocalEngaged(s) && !(spaceOn(s) && s.space.source === 'stems'));
      if (needVocal) {
        var infoRes = await fetch('/api/takes/' + encodeURIComponent(takeId) + '/vocal-parts');
        if (infoRes.ok) {
          var vInfo = await infoRes.json();
          if (vInfo && vInfo.available && vInfo.vocal_url && vInfo.backing_urls && vInfo.backing_urls.length) {
            var partUrls = [vInfo.vocal_url].concat(vInfo.backing_urls);
            var partResps = await Promise.all(partUrls.map(function (u) {
              return fetch(u).then(function (r) {
                if (!r.ok) { throw new Error(t('Could not read vocal stem for export')); }
                return r.arrayBuffer();
              });
            }));
            var vRate = fileSampleRate(partResps[0]);
            var vDecodeCtx = new OfflineContextClass(2, 1, vRate);
            var decodedParts = await Promise.all(partResps.map(function (ab) { return vDecodeCtx.decodeAudioData(ab); }));
            var vBuf = decodedParts[0];
            var bBufs = decodedParts.slice(1);
            var maxLen = vBuf.length;
            bBufs.forEach(function (b) { if (b.length > maxLen) { maxLen = b.length; } });
            var chCount = Math.max(2, vBuf.numberOfChannels || 2);
            var vSampleRate = vBuf.sampleRate || vRate;
            var vUseWasm = (getDspEngine() !== 'webaudio') && WasmDsp.supported(vDecodeCtx);
            var vSpaceActive = spaceOn(s);
            var vMasterWasm = Boolean(vUseWasm && !s.masterBypass && s.limit && s.limit.enabled !== false);
            var vVocalWasm = Boolean(vUseWasm && s.vocal && !s.vocal.bypass && s.vocal.limit && s.vocal.limit.enabled !== false);
            var vMasterPad = vMasterWasm ? WasmDsp.expectedLatencySamples(vSampleRate) : 0;
            var vVocalPad = vVocalWasm ? WasmDsp.expectedLatencySamples(vSampleRate) : 0;
            var vTotalPad = vMasterPad + vVocalPad;
            var vOffCtx = new OfflineContextClass(chCount, maxLen + vTotalPad, vSampleRate);
            var vGraph = this.buildGraph(vOffCtx, s);
            vGraph.outputNode.connect(vOffCtx.destination);
            vGraph.chain.ensureVocalBus();
            vGraph.chain.vocalReady = true;
            vGraph.chain.vocalSolo = false;
            vGraph.chain.vocalMatchDb = Number(vInfo.gain_db) || 0;
            var vWasmInit = [];
            if (vUseWasm && !s.masterBypass) { vWasmInit.push(vGraph.chain.ensureWasmStrip(s, true, vSpaceActive)); }
            if (vMasterWasm && vSpaceActive) { vWasmInit.push(vGraph.chain.ensureWasmLimiter(s.limit, true)); }
            if (vUseWasm && vGraph.chain.vocalChain) { vWasmInit.push(vGraph.chain.vocalChain.ensureWasmStrip(vocalSubchainSettings(s), true, false)); }
            if (vWasmInit.length) { await Promise.all(vWasmInit); }
            var actualVocalPad = (vVocalWasm && vGraph.chain.vocalChain && vGraph.chain.vocalChain.stripWasmNode) ? vVocalPad : 0;
            var actualMasterPad = (vMasterWasm && (vSpaceActive ? vGraph.chain.limitWasmNode : vGraph.chain.stripWasmNode)) ? vMasterPad : 0;
            var vSrc = vOffCtx.createBufferSource();
            vSrc.buffer = vBuf;
            vSrc.connect(vGraph.chain.vocalIn);
            vSrc.start(0);
            bBufs.forEach(function (b) {
              var bSrc = vOffCtx.createBufferSource();
              bSrc.buffer = b;
              bSrc.connect(vGraph.chain.backingIn);
              bSrc.start(actualVocalPad / vSampleRate);
            });
            vGraph.chain.applySettings(s, true);
            await vGraph.chain.toneReady;
            var vRendered = await vOffCtx.startRendering();
            var vTrim = actualVocalPad + actualMasterPad;
            if (vTrim > 0) {
              var vOut = vOffCtx.createBuffer(vRendered.numberOfChannels, Math.min(maxLen, vRendered.length - vTrim), vRendered.sampleRate);
              for (var vch = 0; vch < vOut.numberOfChannels; vch++) {
                vOut.getChannelData(vch).set(vRendered.getChannelData(vch).subarray(vTrim, vTrim + vOut.length));
              }
              return vOut;
            }
            return vRendered;
          }
        }
      }

      var resp = await fetch('/api/takes/' + takeId + '/audio');
      if (!resp.ok) {
        throw new Error(t('Failed to fetch audio for take {takeId}', { takeId: takeId }));
      }
      var arrayBuf = await resp.arrayBuffer();

      // Decoding resamples to the context's rate, so the context is given the file's
      var rate = fileSampleRate(arrayBuf);
      var decodeCtx = new OfflineContextClass(2, 1, rate);
      var decodedBuffer = await decodeCtx.decodeAudioData(arrayBuf);
      var stems = spaceOn(s) && s.space.source === 'stems' ? await this.stemBuffers(takeId, decodeCtx) : null;

      var offUseWasm = (getDspEngine() !== 'webaudio') && WasmDsp.supported(decodeCtx);
      var offSpaceActive = Boolean(spaceOn(s) || stems);
      var wantMasterWasm = Boolean(offUseWasm && !s.masterBypass && s.limit && s.limit.enabled !== false);
      var masterPad = wantMasterWasm ? WasmDsp.expectedLatencySamples(decodedBuffer.sampleRate) : 0;

      var offlineCtx = new OfflineContextClass(
        decodedBuffer.numberOfChannels,
        decodedBuffer.length + masterPad,
        decodedBuffer.sampleRate
      );

      var src = offlineCtx.createBufferSource();
      src.buffer = decodedBuffer;

      var graph = this.buildGraph(offlineCtx, s);
      src.connect(graph.inputNode);
      graph.outputNode.connect(offlineCtx.destination);
      var offWasmInit = [];
      if (offUseWasm && !s.masterBypass) { offWasmInit.push(graph.chain.ensureWasmStrip(s, true, offSpaceActive)); }
      if (wantMasterWasm && offSpaceActive) { offWasmInit.push(graph.chain.ensureWasmLimiter(s.limit, true)); }
      if (offWasmInit.length) {
        await Promise.all(offWasmInit);
        graph.chain.applySettings(s, true);
      }
      await graph.chain.toneReady;
      if (stems) {
        graph.chain.stemsReady = true;
        Object.keys(stems).forEach(function (name) {
          var stemSrc = offlineCtx.createBufferSource();
          stemSrc.buffer = stems[name];
          stemSrc.connect(graph.chain.stemNode(name).input);
          stemSrc.start(0);
        });
        graph.chain.applySettings(s, true);
        await graph.chain.toneReady;
      }

      src.start(0);
      var rendered = await offlineCtx.startRendering();
      if (masterPad > 0 && (offSpaceActive ? graph.chain.limitWasmNode : graph.chain.stripWasmNode)) {
        return WasmDsp.trimLeadingSamples(offlineCtx, rendered, masterPad);
      }
      return rendered;
    },

    renderMasterWav: async function (takeId, customSettings, withSpace) {
      return audioBufferToWav(await this.renderMasterBuffer(takeId, customSettings, withSpace));
    },

    /* The newest finished set of stems the take has, decoded on `ctx`: { name: AudioBuffer }.  An error says so when
       there are none. */
    stemBuffers: async function (takeId, ctx) {
      var sets = await (await fetch('/api/stem-sets?take_id=' + encodeURIComponent(takeId))).json();
      var set = (sets || []).filter(function (x) { return x.status === 'done' && x.files && x.files.length; })[0];
      if (!set) { throw new Error(t('This take has no stems yet: make them first')); }
      var out = {};
      await Promise.all(set.files.map(async function (f) {
        var res = await fetch('/api/stem-sets/' + set.id + '/' + encodeURIComponent(f.file));
        if (!res.ok) { throw new Error(t('Could not read the stem {name}', { name: f.name })); }
        out[f.name] = await ctx.decodeAudioData(await res.arrayBuffer());
      }));
      return out;
    },

    /* ------------------------------------------------------------ Space: the take's stems while it plays
       Decoded once per take on the page's own context and started with the take, from where it is, on play and seek;
       the take keeps playing (it is what the page follows) but out of the chain while the stems stand in for it. */
    stemPlayer: { takeId: null, names: [], buffers: null, sources: [], startedAt: 0, rate: 1, loading: null, error: '' },

    stemsWanted: function () {
      return Boolean(spaceOn(this.settings) && this.settings.space.source === 'stems');
    },

    syncStems: function () {
      var player = this.stemPlayer, takeId = this.currentTakeId;
      if (player.takeId !== takeId) {       // another take: what was loaded is not its stems
        this.stopLiveStems();
        player.takeId = takeId; player.buffers = null; player.names = []; player.error = ''; player.loading = null;
        if (Engine.ctx) { Engine.stemsReady = false; }
      }
      if (this.stemsWanted() && !player.buffers && !player.loading && takeId) { this.loadLiveStems(takeId); }
      if (!Engine.ctx) { return; }
      Engine.stemsReady = Boolean(player.buffers);
      Engine.applySettings(this.settings);
      // Started only when they are not already playing: a dot dragged, a knob turned, changes where they sit, and
      // starting them again for that would break the sound on every move.
      var audio = document.getElementById('audio');
      if (this.stemsWanted() && player.buffers && audio && !audio.paused) {
        if (!player.sources.length) { this.startLiveStems(); }
      } else {
        this.stopLiveStems();
      }
      this.paintSpaceStage();
    },

    /* Stems asked for from the rack: looked for every few seconds until the set is done, then used. */
    waitForStems: function (takeId, tries) {
      var self = this, left = tries === undefined ? 300 : tries;     // about twenty minutes
      clearTimeout(this.stemWait);
      if (left <= 0) { return; }
      this.stemWait = setTimeout(async function () {
        if (self.currentTakeId !== takeId) { return; }
        try {
          var sets = await (await fetch('/api/stem-sets?take_id=' + encodeURIComponent(takeId))).json();
          var newest = (sets || [])[0];
          if (newest && newest.status === 'done') {
            self.stemPlayer.error = ''; self.stemPlayer.buffers = null; self.stemPlayer.loading = null;
            self.syncStems();
            return;
          }
          // none yet (the Stems window may still be open) or still separating: look again; a failed or cancelled
          // run ends the wait
          if (!newest || (newest.status !== 'failed' && newest.status !== 'cancelled')) { self.waitForStems(takeId, left - 1); }
        } catch (e) { self.waitForStems(takeId, left - 1); }
      }, 4000);
    },

    loadLiveStems: function (takeId) {
      var self = this, player = this.stemPlayer;
      if (!Engine.init()) { return; }
      player.error = '';
      player.loading = this.stemBuffers(takeId, Engine.ctx).then(function (buffers) {
        if (player.takeId !== takeId) { return; }
        player.buffers = buffers;
        player.names = Object.keys(buffers);
        player.names.forEach(function (name) { Engine.stemNode(name); });
        player.loading = null;
        self.syncStems();
      }).catch(function (err) {
        if (player.takeId !== takeId) { return; }
        player.loading = null;
        player.error = err && err.message ? err.message : String(err);
        self.paintSpaceStage();
      });
      this.paintSpaceStage();
    },

    startLiveStems: function () {
      var player = this.stemPlayer, audio = document.getElementById('audio'), ctx = Engine.ctx;
      this.stopLiveStems();
      if (!player.buffers || !audio || !ctx) { return; }
      var when = ctx.currentTime + 0.03, offset = audio.currentTime + 0.03 * (audio.playbackRate || 1);
      player.rate = audio.playbackRate || 1;
      player.startedAt = when - offset / player.rate;
      player.sources = player.names.map(function (name) {
        var src = ctx.createBufferSource();
        src.buffer = player.buffers[name];
        src.playbackRate.value = player.rate;
        src.connect(Engine.stemNode(name).input);
        if (offset < src.buffer.duration) { src.start(when, Math.max(0, offset)); }
        return src;
      });
    },

    stopLiveStems: function () {
      this.stemPlayer.sources.forEach(function (src) { try { src.stop(); } catch (e) { /* not started */ } try { src.disconnect(); } catch (e) {} });
      this.stemPlayer.sources = [];
    },

    /* ------------------------------------------------------------ Vocal bus: kept voice halves or stem set */
    vocalPlayer: { takeId: null, info: null, vocalBuffer: null, backingBuffers: null, sources: [], startedAt: 0, rate: 1, loading: null, separating: false, error: '' },

    activeStemJob: function (takeId) {
      if (!takeId || !window.State || !Array.isArray(window.State.takes)) { return null; }
      var found = window.State.takes.find(function (tk) { return tk && String(tk.id) === String(takeId); });
      if (!found || !Array.isArray(found.stem_sets)) { return null; }
      return found.stem_sets.find(function (st) { return st && (st.status === 'queued' || st.status === 'running'); }) || null;
    },

    onStemsStarted: function (takeId) {
      if (!takeId || String(this.currentTakeId) !== String(takeId)) { return; }
      if (this.vocalPlayer && String(this.vocalPlayer.takeId) === String(takeId)) {
        this.vocalPlayer.separating = true;
        this.vocalPlayer.error = '';
      }
      this.syncVocalBar();
      this.paintSpaceStage();
      this.waitForVocalParts(takeId);
    },

    vocalWanted: function () {
      var info = this.vocalPlayer && this.vocalPlayer.info;
      if (!info || !info.available || this.stemsWanted()) { return false; }
      return Boolean((!this.settings.masterBypass && (vocalEngaged(this.settings) || this.vocalSolo)) || this.activeBus === 'vocal');
    },

    applyBusUI: function () {
      var panel = document.getElementById('rack-panel');
      var badge = document.getElementById('rack-badge');
      var title = document.getElementById('rack-title');
      var resetBtn = document.getElementById('rack-reset-btn');
      var presetBtn = document.getElementById('rack-preset-btn');
      var isVocal = this.activeBus === 'vocal';
      if (panel) { panel.classList.toggle('is-vocal-bus', isVocal); }
      if (badge) { badge.textContent = isVocal ? 'VOCAL' : 'STUDIO'; }
      if (title) { title.textContent = isVocal ? 'VOCAL CHANNEL STRIP' : 'VINTAGE MASTERING RACK'; }
      if (resetBtn) {
        resetBtn.title = isVocal ? t('Reset vocal settings to flat') : t('Reset all rack settings to flat');
      }
      if (presetBtn) {
        presetBtn.title = isVocal ? t('Load vocal preset') : t('Load mastering preset');
      }
      Array.prototype.forEach.call(document.querySelectorAll('#rack-bus-bar [data-bus]'), function (btn) {
        var active = btn.dataset.bus === (isVocal ? 'vocal' : 'master');
        btn.classList.toggle('active', active);
        btn.setAttribute('aria-selected', active ? 'true' : 'false');
      });
    },

    setBus: function (bus) {
      var next = bus === 'vocal' ? 'vocal' : 'master';
      if (this.activeBus === next) { return; }
      this.activeBus = next;
      this.applyBusUI();
      this.rebuildPresetDropdown();
      this.syncKnobsToState();
      this.syncVocal();
      this.fitToWindow();
    },

    syncVocalBar: function () {
      var bar = document.getElementById('rack-bus-bar');
      if (!bar) { return; }
      var info = this.vocalPlayer && this.vocalPlayer.info;
      var show = Boolean(info && (info.available || info.can_separate));
      bar.classList.toggle('hidden', !show);

      var trims = document.getElementById('rack-vocal-trims');
      if (trims) { trims.classList.toggle('hidden', !info || !info.available); }

      var panel = document.getElementById('rack-panel');
      if (panel) {
        panel.classList.toggle('vocal-unready', Boolean(this.activeBus === 'vocal' && info && !info.available));
      }

      var v = vocalOf(this.settings);
      var vDot = document.getElementById('rack-vocal-dot');
      if (vDot) { vDot.classList.toggle('hidden', !vocalEngaged(this.settings)); }

      function paintHorizontalFader(el, valEl, db, minDb, maxDb) {
        var txt = (db > 0 ? '+' : '') + db.toFixed(1) + ' dB';
        var changed = Math.abs(db) > 1e-4;
        if (valEl) {
          valEl.textContent = txt;
          valEl.classList.toggle('is-changed', changed);
        }
        if (!el) { return; }
        var pct = Math.max(0, Math.min(100, ((db - minDb) / (maxDb - minDb)) * 100));
        var zeroPct = ((0 - minDb) / (maxDb - minDb)) * 100;
        var cap = el.querySelector && el.querySelector('.rack-hfader-cap');
        var fill = el.querySelector && el.querySelector('.rack-hfader-fill');
        if (cap) { cap.style.left = pct.toFixed(2) + '%'; }
        if (fill) {
          fill.style.left = Math.min(pct, zeroPct).toFixed(2) + '%';
          fill.style.width = Math.abs(pct - zeroPct).toFixed(2) + '%';
        }
        el.classList.toggle('is-active', changed);
        el.setAttribute('aria-valuenow', String(db));
        el.setAttribute('aria-valuetext', txt);
      }
      paintHorizontalFader(document.getElementById('rack-vocal-level'), document.getElementById('rack-vocal-level-val'), v.levelDb, -12, 12);
      paintHorizontalFader(document.getElementById('rack-backing-level'), document.getElementById('rack-backing-level-val'), v.backingDb, -12, 6);

      var soloBtn = document.getElementById('rack-vocal-solo');
      if (soloBtn) {
        soloBtn.classList.toggle('active', Boolean(this.vocalSolo));
        soloBtn.setAttribute('aria-pressed', this.vocalSolo ? 'true' : 'false');
      }

      var statusEl = document.getElementById('rack-vocal-status');
      var statusText = document.getElementById('rack-vocal-status-text');
      var makeStemsBtn = document.getElementById('rack-vocal-make-stems');
      if (statusEl && statusText && makeStemsBtn) {
        var loading = Boolean(this.vocalPlayer && this.vocalPlayer.loading);
        var needSep = Boolean(info && !info.available && info.can_separate && this.activeBus === 'vocal');
        var separating = Boolean((this.vocalPlayer && this.vocalPlayer.separating) || this.activeStemJob(this.currentTakeId));
        var err = this.vocalPlayer && this.vocalPlayer.error;
        if (loading) {
          statusText.textContent = t('Loading vocal stems...');
          makeStemsBtn.disabled = true;
          makeStemsBtn.classList.add('hidden');
          statusEl.classList.remove('hidden');
        } else if (err) {
          statusText.textContent = err;
          makeStemsBtn.disabled = true;
          makeStemsBtn.classList.add('hidden');
          statusEl.classList.remove('hidden');
        } else if (needSep && separating) {
          statusText.textContent = t('Making the stems: Vocal Rack will use them when ready');
          makeStemsBtn.disabled = true;
          makeStemsBtn.classList.add('hidden');
          statusEl.classList.remove('hidden');
        } else if (needSep) {
          statusText.textContent = t('Separate stems to use the Vocal Rack on this take');
          makeStemsBtn.disabled = false;
          makeStemsBtn.classList.remove('hidden');
          statusEl.classList.remove('hidden');
        } else {
          statusText.textContent = '';
          makeStemsBtn.disabled = false;
          makeStemsBtn.classList.add('hidden');
          statusEl.classList.add('hidden');
        }
      }
    },

    loadVocalPartsInfo: function (take) {
      if (!take || !take.id) { return; }
      var self = this, takeId = take.id;
      if (take.kind === 'instrumental' || take.karaoke) {
        if (this.vocalPlayer.takeId === takeId) {
          this.vocalPlayer.info = { available: false, can_separate: false };
          this.syncVocalBar();
          if (this.isOpen) { this.fitToWindow(); }
        }
        return;
      }
      fetch('/api/takes/' + encodeURIComponent(takeId) + '/vocal-parts')
        .then(function (r) { return r.ok ? r.json() : null; })
        .then(function (info) {
          if (!self.vocalPlayer || self.vocalPlayer.takeId !== takeId) { return; }
          self.vocalPlayer.info = info || { available: false, can_separate: false };
          if (self.vocalPlayer.info.available) {
            self.vocalPlayer.separating = false;
          } else if (self.vocalPlayer.info.can_separate) {
            if (self.activeStemJob(takeId)) {
              self.vocalPlayer.separating = true;
              self.waitForVocalParts(takeId);
            } else {
              fetch('/api/stem-sets?take_id=' + encodeURIComponent(takeId))
                .then(function (r) { return r.ok ? r.json() : []; })
                .then(function (sets) {
                  if (!self.vocalPlayer || self.vocalPlayer.takeId !== takeId) { return; }
                  var running = Array.isArray(sets) && sets.some(function (st) {
                    return st && (st.status === 'queued' || st.status === 'running');
                  });
                  if (running) {
                    self.vocalPlayer.separating = true;
                    self.syncVocalBar();
                    self.waitForVocalParts(takeId);
                  }
                })
                .catch(function () {});
            }
          }
          self.syncVocalBar();
          self.syncVocal();
          if (self.isOpen) { self.fitToWindow(); }
        })
        .catch(function () {});
    },

    waitForVocalParts: function (takeId, tries) {
      var self = this, left = tries === undefined ? 300 : tries;
      clearTimeout(this.vocalWait);
      if (left <= 0) { return; }
      this.vocalWait = setTimeout(async function () {
        if (self.currentTakeId !== takeId) { return; }
        try {
          var res = await fetch('/api/takes/' + encodeURIComponent(takeId) + '/vocal-parts');
          var info = res.ok ? await res.json() : null;
          if (info && info.available) {
            if (self.vocalPlayer && self.vocalPlayer.takeId === takeId) {
              self.vocalPlayer.info = info;
              self.vocalPlayer.separating = false;
              self.vocalPlayer.error = '';
              self.syncVocalBar();
              self.syncVocal();
              self.fitToWindow();
            }
            return;
          }
          var sets = await (await fetch('/api/stem-sets?take_id=' + encodeURIComponent(takeId))).json();
          var list = Array.isArray(sets) ? sets : [];
          var running = list.some(function (st) { return st && (st.status === 'queued' || st.status === 'running'); });
          var newest = list[0];
          if (self.vocalPlayer && self.vocalPlayer.takeId === takeId) {
            if (running !== Boolean(self.vocalPlayer.separating)) {
              self.vocalPlayer.separating = running;
              self.syncVocalBar();
            }
          }
          if (running || (!newest || (newest.status !== 'failed' && newest.status !== 'cancelled'))) {
            self.waitForVocalParts(takeId, left - 1);
          }
        } catch (e) { self.waitForVocalParts(takeId, left - 1); }
      }, 4000);
    },

    loadLiveVocal: function (takeId) {
      var self = this, player = this.vocalPlayer;
      if (!player || !player.info || !player.info.available) { return; }
      if (!Engine.init() || !Engine.ensureVocalBus()) { return; }
      var info = player.info;
      player.error = '';
      var urls = [info.vocal_url].concat(info.backing_urls || []);
      player.loading = Promise.all(urls.map(function (u) {
        return fetch(u).then(function (r) {
          if (!r.ok) { throw new Error(t('Could not read vocal stem')); }
          return r.arrayBuffer();
        }).then(function (ab) {
          return Engine.ctx.decodeAudioData(ab);
        });
      })).then(function (decoded) {
        if (player.takeId !== takeId) { return; }
        player.vocalBuffer = decoded[0];
        player.backingBuffers = decoded.slice(1);
        player.loading = null;
        Engine.vocalMatchDb = Number(info.gain_db) || 0;
        Engine.vocalReady = true;
        self.syncVocal();
        self.syncVocalBar();
        try {
          window.dispatchEvent(new CustomEvent('rack:changed', {
            detail: { takeId: String(takeId) }
          }));
        } catch (e) {}
      }).catch(function (err) {
        if (player.takeId !== takeId) { return; }
        player.loading = null;
        player.error = err && err.message ? err.message : String(err);
        self.syncVocalBar();
      });
      this.syncVocalBar();
    },

    syncVocal: function () {
      var player = this.vocalPlayer, takeId = this.currentTakeId;
      if (!player || player.takeId !== takeId) { return; }
      var info = player.info;
      var wanted = this.vocalWanted();
      if (wanted && info && info.available && !player.vocalBuffer && !player.loading && takeId) {
        this.loadLiveVocal(takeId);
      }
      if (!Engine.ctx) { return; }
      Engine.vocalReady = Boolean(player.vocalBuffer && info && info.available && !this.stemsWanted());
      Engine.vocalSolo = Boolean(this.vocalSolo);
      Engine.vocalMatchDb = info ? (Number(info.gain_db) || 0) : 0;
      Engine.applySettings(this.settings);
      var audio = document.getElementById('audio');
      var useLive = Boolean(Engine.vocalReady && !this.settings.masterBypass && (vocalEngaged(this.settings) || this.vocalSolo));
      if (useLive && player.vocalBuffer && audio && !audio.paused) {
        if (!player.sources.length) { this.startLiveVocal(); }
      } else {
        this.stopLiveVocal();
      }
    },

    startLiveVocal: function () {
      var player = this.vocalPlayer, audio = document.getElementById('audio'), ctx = Engine.ctx;
      this.stopLiveVocal();
      if (!player || !player.vocalBuffer || !audio || !ctx || !Engine.ensureVocalBus()) { return; }
      var when = ctx.currentTime + 0.03, offset = audio.currentTime + 0.03 * (audio.playbackRate || 1);
      player.rate = audio.playbackRate || 1;
      player.startedAt = when - offset / player.rate;
      var sources = [];
      function spawn(buf, dest) {
        var src = ctx.createBufferSource();
        src.buffer = buf;
        src.playbackRate.value = player.rate;
        src.connect(dest);
        if (offset < src.buffer.duration) { src.start(when, Math.max(0, offset)); }
        sources.push(src);
      }
      spawn(player.vocalBuffer, Engine.vocalIn);
      (player.backingBuffers || []).forEach(function (buf) { spawn(buf, Engine.backingIn); });
      player.sources = sources;
    },

    stopLiveVocal: function () {
      if (!this.vocalPlayer || !this.vocalPlayer.sources.length) { return; }
      this.vocalPlayer.sources.forEach(function (src) { try { src.stop(); } catch (e) {} try { src.disconnect(); } catch (e) {} });
      this.vocalPlayer.sources = [];
    },

    /* The stems follow the take: started on play and seek, stopped on pause, and started again should they drift. */
    hookStemPlayback: function () {
      var self = this, audio = document.getElementById('audio');
      if (!audio || audio.dataset.stemsHooked) { return; }
      audio.dataset.stemsHooked = '1';
      function restart() {
        if (self.stemsWanted() && self.stemPlayer.buffers && !audio.paused) { self.startLiveStems(); }
        if (self.vocalPlayer && self.vocalPlayer.vocalBuffer && Engine.vocalReady && !self.settings.masterBypass && (vocalEngaged(self.settings) || self.vocalSolo) && !audio.paused) {
          self.startLiveVocal();
        }
      }
      ['playing', 'seeked', 'ratechange'].forEach(function (name) { audio.addEventListener(name, restart); });
      ['pause', 'ended', 'emptied'].forEach(function (name) { audio.addEventListener(name, function () { self.stopLiveStems(); self.stopLiveVocal(); }); });
      audio.addEventListener('timeupdate', function () {
        var player = self.stemPlayer;
        if (player.sources.length && !audio.paused && Engine.ctx) {
          var heard = (Engine.ctx.currentTime - player.startedAt) * player.rate;
          if (Math.abs(heard - audio.currentTime) > 0.06) { self.startLiveStems(); }
        }
        var vp = self.vocalPlayer;
        if (vp && vp.sources.length && !audio.paused && Engine.ctx) {
          var vHeard = (Engine.ctx.currentTime - vp.startedAt) * vp.rate;
          if (Math.abs(vHeard - audio.currentTime) > 0.06) { self.startLiveVocal(); }
        }
      });
    },

    /* ------------------------------------------------------------ Space: 5.1
       Six channels in WAV order (front left, front right, centre, LFE, back left, back right).  With stems, each stem's
       two channels go to the speakers either side of where they are placed; from the mix, the take through the rack
       (Space out) to the front pair, its side signal to the back pair as much as SURROUND, and in both the bass,
       below 120 Hz, to the LFE.  The rack's other modules shape the mix; placed stems go to the speakers as they are. */
    renderSurroundBuffer: async function (takeId, settings) {
      var s = JSON.parse(JSON.stringify(settings || this.settings));
      s.space = Object.assign(defaultSpace(), s.space || {});
      var OfflineContextClass = window.OfflineAudioContext || window.webkitOfflineAudioContext;
      var fromStems = s.space.source === 'stems';
      var stereo = await this.renderMasterBuffer(takeId, s, false);
      var rate = stereo.sampleRate, length = stereo.length;
      var stems = fromStems ? await this.stemBuffers(takeId, new OfflineContextClass(2, 1, rate)) : null;
      var ctx = new OfflineContextClass(6, length, rate);
      ctx.destination.channelCount = 6;
      ctx.destination.channelInterpretation = 'discrete';
      var merger = ctx.createChannelMerger(6);
      merger.connect(ctx.destination);
      function lfeFrom(node, level) {
        var a = ctx.createBiquadFilter(), b = ctx.createBiquadFilter(), g = ctx.createGain();
        a.type = b.type = 'lowpass'; a.frequency.value = b.frequency.value = 120;
        g.gain.value = level;
        g.channelCount = 1; g.channelCountMode = 'explicit';     // both sides, as one
        node.connect(a); a.connect(b); b.connect(g); g.connect(merger, 0, 3);
      }
      function toSpeakers(mono, az) {
        surroundGains(az).forEach(function (gain, ch) {
          if (gain < 1e-4) { return; }
          var g = ctx.createGain(); g.gain.value = gain;
          mono.connect(g); g.connect(merger, 0, ch);
        });
      }
      if (stems) {
        Object.keys(stems).forEach(function (name) {
          var src = ctx.createBufferSource(); src.buffer = stems[name];
          var split = ctx.createChannelSplitter(2), at = stemPlace(s.space, name);
          src.connect(split);
          [0, 1].forEach(function (side) {
            var mono = ctx.createGain();
            split.connect(mono, side);
            toSpeakers(mono, at.az + (side ? 1 : -1) * at.spread / 2);
          });
          if (name === 'bass' || name === 'drums') { lfeFrom(src, 0.316); }
          src.start(0);
        });
      } else {
        var src = ctx.createBufferSource(); src.buffer = stereo;
        var split = ctx.createChannelSplitter(2);
        src.connect(split);
        split.connect(merger, 0, 0);
        split.connect(merger, 1, 1);
        var rearFeeds = makeRearFeeds(ctx, split);
        setRearFeeds(rearFeeds, s.space.surround, function (param, v) { param.value = v; });
        rearFeeds.feeds[0].connect(merger, 0, 4); rearFeeds.feeds[1].connect(merger, 0, 5);
        lfeFrom(src, 0.316);
        src.start(0);
      }
      var out = await ctx.startRendering();
      // under -1 dBFS on every channel, all turned down together so the balance holds
      var peak = 0;
      for (var ch = 0; ch < out.numberOfChannels; ch++) {
        var d = out.getChannelData(ch);
        for (var i = 0; i < d.length; i++) { var v = Math.abs(d[i]); if (v > peak) { peak = v; } }
      }
      if (peak > 0.891) {
        var k = 0.891 / peak;
        for (var c2 = 0; c2 < out.numberOfChannels; c2++) { var d2 = out.getChannelData(c2); for (var j = 0; j < d2.length; j++) { d2[j] *= k; } }
      }
      return out;
    },

    downloadSurround: async function (format, takeId, title) {
      var target = await this.spaceTarget(takeId, title);
      if (!target) { this.showToast(t('Select a take first')); return; }
      var buttons = document.querySelectorAll('[data-surround]');
      Array.prototype.forEach.call(buttons, function (b) { b.disabled = true; });
      var work = this.pageWork(t('Rendering 5.1 ({format})', { format: format === 'ac3' ? 'AC-3' : 'FLAC' }), target.title);
      try {
        var wav = audioBufferToWav(await this.renderSurroundBuffer(target.id, target.settings));
        var form = new FormData();
        form.append('audio_file', wav, 'surround.wav');
        var res = await fetch('/api/takes/' + target.id + '/export-surround?format=' + encodeURIComponent(format),
                              { method: 'POST', body: form });
        if (!res.ok) { throw new Error(await res.text()); }
        var data = await res.json();
        var link = document.createElement('a');
        link.href = data.download_url;
        link.download = '';
        document.body.appendChild(link);
        link.click();
        setTimeout(function () { link.remove(); }, 1000);
      } catch (err) {
        this.showToast(t('Could not make the 5.1: {message}', { message: err.message }), 'bad');
      } finally {
        Array.prototype.forEach.call(buttons, function (b) { b.disabled = false; });
        work.done();
      }
    },

    /* ------------------------------------------------------------ Space: the stage
       Seen from above, the listener in the middle facing up.  From the mix: the speakers it plays from.  From stems:
       a dot for each, dragged round the circle to place it; the wheel over a dot spreads or narrows its pair. */
    paintSpaceStage: function () {
      var svg = document.getElementById('space-stage');
      if (!svg) { return; }
      var self = this;
      var sp = Object.assign(defaultSpace(), this.settings.space || {});
      var stems = sp.source === 'stems', player = this.stemPlayer;
      var R = 58, C = 80;
      function pt(az, r) { var a = az * Math.PI / 180; return [C + Math.sin(a) * r, C - Math.cos(a) * r]; }
      // seen from above, facing the top: the ears marked, so the drawing cannot be read as a face looking out
      var parts = ['<circle cx="80" cy="80" r="' + R + '" class="space-ring"/>',
                   '<text x="80" y="9" font-size="7" class="space-mark">' + escHtml(t('FRONT')) + '</text>',
                   '<circle cx="80" cy="80" r="11" class="space-head"/><path d="M76 70 80 64 84 70" class="space-nose"/>',
                   '<text x="64" y="83" font-size="8" class="space-mark">L</text><text x="96" y="83" font-size="8" class="space-mark">R</text>'];
      if (!stems) {
        var spk = [-sp.width, sp.width], rear = Number(sp.surround) || 0;
        spk.forEach(function (az) {
          var q = pt(az, R);
          parts.push('<rect x="' + (q[0] - 6) + '" y="' + (q[1] - 6) + '" width="12" height="12" rx="2" class="space-speaker" data-speaker="front"><title>' +
                     escHtml(t('Drag to set the width')) + '</title></rect>');
        });
        var rearAt = spaceRearAngle(sp);
        [-rearAt, rearAt].forEach(function (az) {
          var q = pt(az, R);
          parts.push('<rect x="' + (q[0] - 6) + '" y="' + (q[1] - 6) + '" width="12" height="12" rx="2" class="space-speaker" data-speaker="rear" style="opacity:' +
                     (0.35 + rear * 0.65).toFixed(2) + '"><title>' + escHtml(t('Drag to move the rear pair (REAR); SURROUND sets how much plays from it')) + '</title></rect>');
        });
      } else {
        var names = player.names.length ? player.names : ['vocals', 'drums', 'bass', 'other'];
        if (names.indexOf(this.spaceChosen) === -1) { this.spaceChosen = names[0]; }
        var chosen = this.spaceChosen;
        // each stem on a ring of its own, so stems placed alike stay apart on the drawing (it is the angle that counts)
        var step = names.length > 1 ? Math.min(12, 36 / (names.length - 1)) : 0;
        names.forEach(function (name, n) {
          var at = stemPlace(sp, name), r = R - n * step;
          var a0 = pt(at.az - at.spread / 2, r), a1 = pt(at.az + at.spread / 2, r), big = at.spread > 180 ? 1 : 0;
          if (at.spread > 0) {
            parts.push('<path d="M' + a0[0].toFixed(1) + ' ' + a0[1].toFixed(1) + ' A' + r + ' ' + r + ' 0 ' + big + ' 1 ' + a1[0].toFixed(1) + ' ' + a1[1].toFixed(1) + '" class="space-arc space-' + escHtml(name) + '"/>');
          }
          var q = pt(at.az, r);
          if (name === chosen) { parts.push('<circle cx="' + q[0].toFixed(1) + '" cy="' + q[1].toFixed(1) + '" r="11.5" class="space-chosen"/>'); }
          parts.push('<g class="space-dot space-' + escHtml(name) + '" data-stem="' + escHtml(name) + '"><circle cx="' + q[0].toFixed(1) + '" cy="' + q[1].toFixed(1) + '" r="8.5"/>' +
                     '<text x="' + q[0].toFixed(1) + '" y="' + (q[1] + 3).toFixed(1) + '" font-size="8">' + escHtml(name.charAt(0).toUpperCase()) + '</text><title>' + escHtml(name) + '</title></g>');
        });
      }
      svg.innerHTML = parts.join('');
      svg.classList.toggle('stems', stems);
      var unit = document.getElementById('unit-space');
      if (unit) { unit.classList.toggle('stems-mode', stems); }      // WIDTH and SURROUND are the mix's: dimmed
      var note = document.getElementById('space-stage-note');
      if (note) {
        var text = !stems ? t('From the mix') : player.loading ? t('Loading stems…') : player.error ? player.error
          : player.names.length ? t('Choose a stem, then drag round the circle to place it; the wheel spreads it') : (this.stemsWanted() ? '' : t('Stems, when Space is in'));
        note.textContent = text;
        note.classList.toggle('bad', Boolean(stems && player.error));
      }
      var chips = document.getElementById('space-stem-chips');
      if (chips) {
        var shown = stems && player.names.length ? player.names : [];
        chips.innerHTML = shown.map(function (name) {
          return '<button type="button" role="radio" aria-checked="' + (name === self.spaceChosen) + '" class="space-chip' + (name === self.spaceChosen ? ' active' : '') +
            '" data-chip="' + escHtml(name) + '"><span class="space-swatch space-' + escHtml(name) + '"></span>' + escHtml(stemLabel(name)) + '</button>';
        }).join('');
        chips.classList.toggle('hidden', !shown.length);
      }
      var make = document.getElementById('space-make-stems');
      var stemsBusy = Boolean(this.activeStemJob(this.currentTakeId) || (this.vocalPlayer && this.vocalPlayer.separating));
      if (make) {
        make.disabled = stemsBusy;
        make.classList.toggle('hidden', !(stems && player.error) || stemsBusy);
      }
      Array.prototype.forEach.call(document.querySelectorAll('#space-source [data-source]'), function (b) {
        b.classList.toggle('active', b.dataset.source === sp.source);
      });
    },

    bindSpaceStage: function () {
      var self = this, svg = document.getElementById('space-stage');
      if (!svg) { return; }
      var dragging = false;
      function angleAt(e) {
        var box = svg.getBoundingClientRect();
        var x = (e.clientX - box.left) / box.width * 160 - 80, y = (e.clientY - box.top) / box.height * 160 - 80;
        return Math.round(Math.atan2(x, -y) * 180 / Math.PI / 5) * 5;
      }
      function stems() {
        self.settings.space = Object.assign(defaultSpace(), self.settings.space || {});
        self.settings.space.stems = Object.assign(JSON.parse(JSON.stringify(SPACE_STEMS)), self.settings.space.stems || {});
        return self.settings.space.stems;
      }
      function changed() {
        var wasOut = !(self.settings.space && self.settings.space.enabled);
        self.settings.space.enabled = true;
        Engine.applySettings(self.settings);
        self.paintSpaceStage();
        if (wasOut) { self.syncKnobsToState(); }
        self.debouncedSave();
      }
      function placeChosen(e) {
        var name = self.spaceChosen;
        if (!name) { return; }
        stems()[name] = Object.assign({}, stemPlace(self.settings.space, name), { az: angleAt(e) });
        changed();
      }
      var speaker = null;
      function dragSpeaker(e) {
        var az = Math.abs(angleAt(e));
        self.settings.space = Object.assign(defaultSpace(), self.settings.space || {});
        if (speaker === 'front') {
          self.settings.space.width = Math.max(5, Math.min(90, az));
          var knob = document.querySelector('.knob-wrap[data-param="space.width"]');
          if (knob && knob._updateDisplay) { knob._updateDisplay(self.settings.space.width); }
        } else {
          self.settings.space.rear = Math.max(90, Math.min(170, az));
          var rearKnob = document.querySelector('.knob-wrap[data-param="space.rear"]');
          if (rearKnob && rearKnob._updateDisplay) { rearKnob._updateDisplay(self.settings.space.rear); }
        }
        changed();
      }
      svg.addEventListener('pointerdown', function (e) {
        if (!svg.classList.contains('stems')) {
          var handle = e.target.closest('[data-speaker]');
          if (!handle) { return; }
          speaker = handle.dataset.speaker;
          svg.setPointerCapture(e.pointerId);
          e.preventDefault();
          return;
        }
        var dot = e.target.closest('[data-stem]');
        if (dot) { self.spaceChosen = dot.dataset.stem; self.paintSpaceStage(); return startDrag(e, false); }
        startDrag(e, true);
      });
      function startDrag(e, placeNow) {
        dragging = true;
        svg.setPointerCapture(e.pointerId);
        e.preventDefault();
        if (placeNow) { placeChosen(e); }
      }
      svg.addEventListener('pointermove', function (e) { if (dragging) { placeChosen(e); } else if (speaker) { dragSpeaker(e); } });
      svg.addEventListener('pointerup', function () { dragging = false; if (speaker) { speaker = null; self.syncKnobsToState(); } });
      svg.addEventListener('pointercancel', function () { dragging = false; speaker = null; });
      svg.addEventListener('wheel', function (e) {
        if (self.bayScrolling() || !svg.classList.contains('stems') || !self.spaceChosen) { return; }
        e.preventDefault();
        var all = stems(), name = self.spaceChosen, at = stemPlace(self.settings.space, name);
        all[name] = { az: at.az, spread: Math.max(0, Math.min(300, at.spread + (e.deltaY < 0 ? 10 : -10))) };
        changed();
      }, { passive: false });
      var chips = document.getElementById('space-stem-chips');
      if (chips) {
        chips.addEventListener('click', function (e) {
          var chip = e.target.closest('[data-chip]');
          if (chip) { self.spaceChosen = chip.dataset.chip; self.paintSpaceStage(); }
        });
      }
    },

    /* A render in this browser, shown in the job pill and card like the app's own jobs (app.js pageWork), with the
       take's name; done() takes it away. */
    pageWork: function (title, takeTitle) {
      var label = document.getElementById('rack-take-name');
      var take = takeTitle || (label && this.currentTakeId ? label.textContent : '');
      if (typeof window.pageWork === 'function') { return window.pageWork(title + (take ? ': ' + take : ''), t('Rendering in this browser')); }
      this.showToast(title + '…', 'good');
      return { done: function () {} };
    },

    /* The take with Space, for headphones: rendered here with every module as set, Space in, and saved as a WAV named
       after the take.  Nothing on the server changes. */
    /* The rack's take, or another (the Save window): `takeId` and its title, with the settings kept for it. */
    spaceTarget: async function (takeId, title) {
      var id = takeId || this.currentTakeId;
      if (!id) { return null; }
      var mine = String(id) === String(this.currentTakeId);
      var label = document.getElementById('rack-take-name');
      var s = mine ? this.settings : await this.resolveSettings(id);
      return { id: id, title: title || (mine && label ? label.textContent : '') || 'take',
               settings: JSON.parse(JSON.stringify(s || PRESETS['default'])) };
    },

    /* Whether a take's kept settings have Space in: the Save window offers its downloads then. */
    spaceOnFor: async function (takeId) {
      var s = String(takeId) === String(this.currentTakeId) ? this.settings : await this.resolveSettings(takeId);
      return spaceOn(s);
    },

    downloadForHeadphones: async function (takeId, title) {
      var target = await this.spaceTarget(takeId, title);
      if (!target) { this.showToast(t('Select a take first')); return; }
      var settings = target.settings;
      settings.space = Object.assign(defaultSpace(), settings.space || {}, { enabled: true });
      settings.masterBypass = false;
      var button = document.getElementById('space-download');
      if (button) { button.disabled = true; }
      var work = this.pageWork(t('Rendering for headphones'), target.title);
      try {
        var wav = await this.renderMasterWav(target.id, settings, true);
        var name = String(target.title).replace(/[\\/:*?"<>|]+/g, ' ').trim() || 'take';
        var link = document.createElement('a');
        link.href = URL.createObjectURL(wav);
        link.download = name + ' (headphones 3D).wav';
        document.body.appendChild(link);
        link.click();
        setTimeout(function () { URL.revokeObjectURL(link.href); link.remove(); }, 2000);
      } catch (err) {
        this.showToast(t('Could not render for headphones: {message}', { message: err.message }), 'bad');
      } finally {
        if (button) { button.disabled = false; }
        work.done();
      }
    },

    renderAndDownload: async function (takeId, format, withRecipe, withRecording, onStage, withClick, animated, film) {
      // Its two stages, for the page to show in the top bar's job pill: mastering here, then the server making the file.
      if (typeof onStage === 'function') { onStage('master'); }
      var wavBlob = await this.renderMasterWav(takeId);
      if (typeof onStage === 'function') { onStage('encode'); }
      var formData = new FormData();
      formData.append('audio_file', wavBlob, 'master.wav');
      var res = await fetch('/api/takes/' + takeId + '/export-mastered?format=' + encodeURIComponent(format) + '&prepare=1' + (withClick ? '&click=1' : '') + (animated && format === 'mp4' ? '&animated=1' + (film ? '&film=' + encodeURIComponent(film) : '') : ''), {
        method: 'POST',
        body: formData
      });
      if (!res.ok) {
        throw new Error(t('Server export failed: {status}', { status: res.status }));
      }
      var data = await res.json();
      if (!data || !data.download_url) {
        throw new Error(t('Invalid export response'));
      }
      var link = document.createElement('a');
      link.href = data.download_url + (withRecipe ? '&recipe=1' : '') + (withRecipe && withRecording ? '&recording=1' : '');
      link.download = '';
      document.body.appendChild(link);
      link.click();
      setTimeout(function () {
        link.remove();
      }, 1000);
    },

    invalidateTheme: function () {
      this._peqInk = null;
    },

    startMeterLoop: function () {
      if (this.animFrame) {
        cancelAnimationFrame(this.animFrame);
        this.animFrame = null;
      }
      var canvas = document.getElementById('vu-canvas');
      var self = this;
      var ladderLeds = null;
      var ipLed = null;
      var opLed = null;
      var tubeGlow = null;
      var timeData = null;
      var echoLeds = null;
      var echoData = null;

      function drawMeters() {
        if (!self.isOpen) {
          self.animFrame = null;
          return;
        }
        // the equaliser's screen moves only with what is heard behind its curve
        var heardNow = document.getElementById('audio');
        if (heardNow && !heardNow.paused) { self.drawPeq(); }

        var meterEngine = self.meterChain();
        var activeCfg = self.busRead();
        var busBypassed = self.activeBus === 'vocal'
          ? Boolean(self.settings.masterBypass || activeCfg.bypass)
          : Boolean(self.settings.masterBypass);

        // 0. DS-201 Broadband De-Noiser & Gate / Expander Metering
        var gateDnLeds = document.querySelectorAll('#gate-dn-leds .gate-led-seg');
        var gateGrLeds = document.querySelectorAll('#gate-gr-leds .gate-led-seg');
        if (gateDnLeds.length || gateGrLeds.length) {
          var gtNow = gateOf(activeCfg);
          var gtActive = Boolean(!busBypassed && gateActive(gtNow) && meterEngine && meterEngine.getGateMeters);
          var gm = gtActive ? meterEngine.getGateMeters(gtNow) : { gateGr: 0, denoiseGr: 0, state: 2 };
          var smoothDn = self._gateDnDisplay || 0;
          smoothDn = gm.denoiseGr > smoothDn ? gm.denoiseGr : smoothDn * 0.85;
          if (smoothDn < 0.05) { smoothDn = 0; }
          self._gateDnDisplay = smoothDn;

          var smoothGateGr = self._gateGrDisplay || 0;
          smoothGateGr = gm.gateGr > smoothGateGr ? gm.gateGr : smoothGateGr * 0.85;
          if (smoothGateGr < 0.05) { smoothGateGr = 0; }
          self._gateGrDisplay = smoothGateGr;

          Array.prototype.forEach.call(gateDnLeds, function (seg) {
            seg.classList.toggle('lit', gtActive && gtNow.denoiseOn && smoothDn >= Number(seg.dataset.db));
          });
          Array.prototype.forEach.call(gateGrLeds, function (seg) {
            seg.classList.toggle('lit', gtActive && gtNow.gateOn && smoothGateGr >= Number(seg.dataset.db));
          });
          var dnValEl = document.getElementById('gate-dn-val');
          if (dnValEl) { dnValEl.textContent = (gtActive && gtNow.denoiseOn && smoothDn > 0.05) ? ('-' + smoothDn.toFixed(1) + ' dB') : '0.0 dB'; }
          var grGateValEl = document.getElementById('gate-gr-val');
          if (grGateValEl) { grGateValEl.textContent = (gtActive && gtNow.gateOn && smoothGateGr > 0.05) ? ('-' + smoothGateGr.toFixed(1) + ' dB') : '0.0 dB'; }

          var lampClosed = document.getElementById('gate-lamp-closed');
          var lampHold = document.getElementById('gate-lamp-hold');
          var lampOpen = document.getElementById('gate-lamp-open');
          var showLamps = Boolean(gtActive && gtNow.gateOn && gtNow.range < -0.05);
          if (lampClosed) { lampClosed.classList.toggle('on', showLamps && gm.state === 0); }
          if (lampHold) { lampHold.classList.toggle('on', showLamps && gm.state === 1); }
          if (lampOpen) { lampOpen.classList.toggle('on', showLamps && gm.state === 2); }
        }

        // 1. Draw 1073-DPX Output Meter & Telemetry
        if (meterEngine && meterEngine.analyser) {
          var binCount = meterEngine.analyser.frequencyBinCount;
          if (!timeData || timeData.length !== binCount) {
            timeData = new Uint8Array(binCount);
          }
          meterEngine.analyser.getByteTimeDomainData(timeData);
          var maxAmp = 0;
          for (var i = 0; i < timeData.length; i++) {
            var a = Math.abs(timeData[i] - 128) / 128;
            if (a > maxAmp) { maxAmp = a; }
          }
          // The ladder reads as studio hardware does, with full scale at +24 (0 dBFS = +24 dBu), so the top LED
          // lights only at 0 dBFS.
          var sigDb = maxAmp > 0.001 ? 20 * Math.log10(maxAmp) + 24 : -60;

          // 7-LED ladder
          if (!ladderLeds) {
            ladderLeds = document.querySelectorAll('#dpx-led-ladder .ladder-led');
          }
          Array.prototype.forEach.call(ladderLeds, function (led) {
            var th = Number(led.dataset.db);
            led.classList.toggle('lit', sigDb >= th);
          });

          // Miniature status LEDs
          if (!ipLed) { ipLed = document.getElementById('dpx-led-ip'); }
          if (!opLed) { opLed = document.getElementById('dpx-led-op'); }
          if (ipLed) { ipLed.classList.toggle('on', maxAmp > 0.02); }
          if (opLed) { opLed.classList.toggle('on', maxAmp > 0.02 && !busBypassed); }
        }

        // 1b. 501 Chorus Echo Horizontal Input Level LED Bar (-12 dB .. 0 dB .. +2 dB)
        if (meterEngine && (meterEngine.echoUsingWasm || meterEngine.echoAnalyser)) {
          var eDb = -60;
          if (meterEngine.echoUsingWasm && meterEngine.stripWasmNode) {
            eDb = Number.isFinite(meterEngine.echoWasmLevelDb) ? meterEngine.echoWasmLevelDb : -60;
          } else if (meterEngine.echoAnalyser) {
            var eBins = meterEngine.echoAnalyser.frequencyBinCount;
            if (!echoData || echoData.length !== eBins) { echoData = new Uint8Array(eBins); }
            meterEngine.echoAnalyser.getByteTimeDomainData(echoData);
            var eMax = 0;
            for (var ei = 0; ei < echoData.length; ei++) {
              var ea = Math.abs(echoData[ei] - 128) / 128;
              if (ea > eMax) { eMax = ea; }
            }
            // Reference 0 dB = -4 dBFS so normal vocals sit near 0 dB and peaks kiss +2 dB
            eDb = eMax > 0.001 ? 20 * Math.log10(eMax) + 4 : -60;
          }
          if (!echoLeds) { echoLeds = document.querySelectorAll('#echo-level-leds .echo-led-seg'); }
          Array.prototype.forEach.call(echoLeds, function (seg) {
            seg.classList.toggle('lit', !busBypassed && eDb >= Number(seg.dataset.db));
          });
        }

        // 2. Backlit Analog VU Meter for Compressor Gain Reduction
        if (canvas) {
          var ctx = canvas.getContext('2d');
          var w = canvas.width;
          var h = canvas.height;
          ctx.clearRect(0, 0, w, h);

          // Analog Backlight Background (warm amber glow)
          var grad = ctx.createRadialGradient(w / 2, h * 0.8, 10, w / 2, h * 0.8, w * 0.7);
          grad.addColorStop(0, '#ffe89e');
          grad.addColorStop(0.65, '#f5c868');
          grad.addColorStop(1, '#cca048');
          ctx.fillStyle = grad;
          ctx.fillRect(0, 0, w, h);

          // Dial Arc & Scale
          var cx = w / 2;
          var cy = h + 20;
          var r = h * 0.94;

          ctx.strokeStyle = '#2d2212';
          ctx.lineWidth = 1.5;
          ctx.beginPath();
          ctx.arc(cx, cy, r, -Math.PI * 0.72, -Math.PI * 0.28, false);
          ctx.stroke();

          // Tick marks & Decibel numbers
          var ticks = [
            { val: 0, label: '0', angle: -0.32 },
            { val: 1, label: '1', angle: -0.36 },
            { val: 2, label: '2', angle: -0.40 },
            { val: 3, label: '3', angle: -0.44 },
            { val: 5, label: '5', angle: -0.50 },
            { val: 7, label: '7', angle: -0.56 },
            { val: 10, label: '10', angle: -0.62 },
            { val: 20, label: '20', angle: -0.70 }
          ];

          ctx.fillStyle = '#221608';
          ctx.font = 'bold 9.5px ui-sans-serif, system-ui, sans-serif';
          ctx.textAlign = 'center';

          ticks.forEach(function (t) {
            var a = t.angle * Math.PI;
            var x1 = cx + Math.cos(a) * r;
            var y1 = cy + Math.sin(a) * r;
            var x2 = cx + Math.cos(a) * (r - 7);
            var y2 = cy + Math.sin(a) * (r - 7);
            var tx = cx + Math.cos(a) * (r - 15);
            var ty = cy + Math.sin(a) * (r - 15);

            ctx.beginPath();
            ctx.moveTo(x1, y1);
            ctx.lineTo(x2, y2);
            ctx.stroke();

            ctx.fillText(t.label, tx, ty + 3);
          });

          // Current target reduction in dB
          var targetRed = meterEngine ? meterEngine.getGainReduction() : 0;
          var norm = Math.min(20, Math.max(0, targetRed)) / 20;
          var targetAngle = (-0.32 - norm * 0.38) * Math.PI;

          // Needle Physics (spring + inertia ballistics)
          var curAngle = Engine.needleVal || (-0.32 * Math.PI);
          var vel = Engine.needleVel || 0;
          var diff = targetAngle - curAngle;
          var springK = 0.28;
          var damp = 0.72;

          vel = vel * damp + diff * springK;
          curAngle += vel;
          Engine.needleVal = curAngle;
          Engine.needleVel = vel;

          // Needle Shadow
          ctx.strokeStyle = 'rgba(0,0,0,0.18)';
          ctx.lineWidth = 1.6;
          ctx.beginPath();
          ctx.moveTo(cx + 2, cy);
          ctx.lineTo(cx + Math.cos(curAngle) * (r - 3) + 2, cy + Math.sin(curAngle) * (r - 3));
          ctx.stroke();

          // Needle (Vivid red pointer)
          ctx.strokeStyle = '#c9182b';
          ctx.lineWidth = 1.4;
          ctx.beginPath();
          ctx.moveTo(cx, cy);
          ctx.lineTo(cx + Math.cos(curAngle) * (r - 3), cy + Math.sin(curAngle) * (r - 3));
          ctx.stroke();

          // Pivot cap
          ctx.fillStyle = '#1c150c';
          ctx.beginPath();
          ctx.arc(cx, cy, 6, 0, Math.PI * 2);
          ctx.fill();
        }

        // 3. Stereo Imager Tube Filament Glow Animation
        if (!tubeGlow) { tubeGlow = document.getElementById('imager-tube-glow'); }
        if (tubeGlow && self.settings.imager) {
          var imagerActive = self.settings.imager.enabled !== false && !self.settings.masterBypass;
          var harmActive = Boolean(self.settings.imager.harmonics);
          var tubeLvl = Number(self.settings.imager.tubeHarmonics || 1);
          var baseOpa = imagerActive ? (harmActive ? 0.65 + ((tubeLvl - 1) / 8) * 0.35 : 0.28) : 0.05;
          var sigPulse = (typeof maxAmp === 'number' && maxAmp > 0.02) ? (maxAmp * 0.25) : 0;
          var finalOpa = Math.min(1.0, baseOpa + sigPulse);
          tubeGlow.style.opacity = finalOpa.toFixed(2);
        }

        // 4. 480L Dynamic Wet Ducker Gain Reduction LED Strip
        var duckLeds = document.querySelectorAll('#rev-duck-leds .rev-duck-led');
        if (duckLeds.length) {
          var rvNow = activeCfg.reverb;
          var duckDb = (rvNow && rvNow.enabled && rvNow.duckAmount > 0 && !busBypassed && meterEngine) ? meterEngine.getReverbDuckDb() : 0;
          Array.prototype.forEach.call(duckLeds, function (led) {
            led.classList.toggle('lit', duckDb >= Number(led.dataset.db));
          });
        }

        // 5. 670 Limiter GR / True-Peak (dBTP) / LUFS Metering
        var grFill = document.getElementById('limit-gr-fill');
        var grValEl = document.getElementById('limit-gr-val');
        var tpValEl = document.getElementById('limit-tp-val');
        var lufsMEl = document.getElementById('limit-lufs-m');
        var lufsIEl = document.getElementById('limit-lufs-i');
        if (grFill && grValEl) {
          var limCfg = activeCfg.limit;
          var limActive = Boolean(limCfg && limCfg.enabled !== false && !busBypassed);
          var usingWasm = Boolean(limActive && meterEngine && meterEngine.limitUsingWasm);
          var grNow = 0;
          if (limActive && meterEngine) {
            if (usingWasm && meterEngine.wasmMeters) {
              grNow = Math.max(0, meterEngine.wasmMeters.gr || 0);
            } else if (meterEngine.limiter && typeof meterEngine.limiter.reduction === 'number') {
              grNow = Math.max(0, -meterEngine.limiter.reduction);
            }
          }
          var smoothGr = self._limitGrDisplay || 0;
          smoothGr = grNow > smoothGr ? grNow : smoothGr * 0.86;
          if (smoothGr < 0.05) { smoothGr = 0; }
          self._limitGrDisplay = smoothGr;
          grFill.style.width = Math.min(100, (smoothGr / 12) * 100).toFixed(1) + '%';
          grValEl.textContent = smoothGr > 0.05 ? ('-' + smoothGr.toFixed(1) + ' dB') : '0.0 dB';

          if (tpValEl && lufsMEl && lufsIEl) {
            if (usingWasm && meterEngine.wasmMeters) {
              var wm = meterEngine.wasmMeters;
              var tpMax = Math.max(wm.tpL, wm.tpR);
              if (tpMax > -90) {
                tpValEl.textContent = tpMax.toFixed(1) + ' dBTP';
                tpValEl.classList.toggle('hot', tpMax >= -0.08);
                tpValEl.classList.toggle('warm', tpMax >= -1.0 && tpMax < -0.08);
              } else {
                tpValEl.textContent = '--';
                tpValEl.classList.remove('hot', 'warm');
              }
              lufsMEl.textContent = wm.lufsM > -70 ? wm.lufsM.toFixed(1) : '--';
              lufsIEl.textContent = wm.lufsI > -70 ? wm.lufsI.toFixed(1) : '--';
            } else {
              tpValEl.textContent = '--';
              tpValEl.classList.remove('hot', 'warm');
              lufsMEl.textContent = '--';
              lufsIEl.textContent = '--';
            }
          }
        }

        self.animFrame = requestAnimationFrame(drawMeters);
      }

      drawMeters();
    },

    initDraggable: function () {
      var self = this;
      var panel = document.getElementById('rack-panel');
      var header = document.querySelector('.rack-header');
      if (!panel || !header) { return; }

      var dockBtn = document.getElementById('rack-dock-btn');

      // Restore saved floating position if any
      this.restoreFloatingPosition();

      var isDragging = false;
      var startX = 0, startY = 0;
      var initialLeft = 0, initialTop = 0;
      var width = 0;

      header.addEventListener('pointerdown', function (e) {
        if (e.button !== 0) { return; }
        // A docked rack stays where it is: Float is what lets it be moved.
        if (!panel.classList.contains('is-floating')) { return; }
        // Do not initiate drag on interactive buttons, select dropdowns, or labels
        if (e.target.closest('button, select, input, label, a, .rack-head-btn, .rack-select, .rack-preset-menu')) { return; }

        var rect = panel.getBoundingClientRect();
        startX = e.clientX;
        startY = e.clientY;
        initialLeft = rect.left;
        initialTop = rect.top;
        width = rect.width;
        isDragging = false;

        function onPointerMove(moveEvent) {
          var dx = moveEvent.clientX - startX;
          var dy = moveEvent.clientY - startY;
          if (!isDragging && Math.hypot(dx, dy) > 3) {
            isDragging = true;
            panel.classList.add('is-floating');
            panel.classList.add('is-dragging');
            self.updateDockButtonUI();
          }
          if (!isDragging) { return; }

          var newLeft = initialLeft + dx;
          var newTop = initialTop + dy;

          // Constrain within viewport bounds, never overlapping the bottom transport bar
          var floor = self.transportTop();
          var height = panel.offsetHeight || panel.getBoundingClientRect().height || 0;
          var minLeft = 8;
          var maxLeft = Math.max(minLeft, window.innerWidth - width - 8);
          var minTop = 8;
          var maxTop = Math.max(minTop, Math.floor(floor - 8 - height));

          newLeft = Math.max(minLeft, Math.min(maxLeft, newLeft));
          newTop = Math.max(minTop, Math.min(maxTop, newTop));

          panel.style.left = Math.round(newLeft) + 'px';
          panel.style.top = Math.round(newTop) + 'px';
          panel.style.bottom = 'auto';
          panel.style.right = 'auto';
          panel.style.margin = '0';
          panel.style.transform = 'none';
          panel.style.width = Math.round(width) + 'px';
        }

        function onPointerUp(upEvent) {
          try { header.releasePointerCapture(e.pointerId); } catch (err) {}
          header.removeEventListener('pointermove', onPointerMove);
          header.removeEventListener('pointerup', onPointerUp);
          header.removeEventListener('pointercancel', onPointerUp);

          if (isDragging) {
            panel.classList.remove('is-dragging');
            var curRect = panel.getBoundingClientRect();
            self.saveFloatingPosition(curRect.left, curRect.top, width);
          }
          isDragging = false;
        }

        try { header.setPointerCapture(e.pointerId); } catch (err) {}
        header.addEventListener('pointermove', onPointerMove);
        header.addEventListener('pointerup', onPointerUp);
        header.addEventListener('pointercancel', onPointerUp);
      });

      if (dockBtn) {
        dockBtn.addEventListener('click', function () {
          if (panel.classList.contains('is-floating')) {
            self.dockToBottom();
          } else {
            self.floatToCenter();
          }
        });
      }

      var fitBtn = document.getElementById('rack-fit-btn');
      if (fitBtn) {
        fitBtn.addEventListener('click', function () {
          try { localStorage.setItem('yue2.rackFit', self.fitsWindow() ? '0' : '1'); } catch (err) { /* private mode */ }
          self.fitToWindow();
        });
      }

      window.addEventListener('resize', function () {
        if (panel.classList.contains('is-floating')) {
          self.clampFloatingBounds();
        }
        self.fitToWindow();
      });
      this.fitToWindow();
    },

    /* The rack is taller than most windows.  Unless asked for at full size it is drawn smaller, by as
       much as it takes for all of it to be seen at once and no less than RACK_FLOOR, and it is given
       all the height the window has; whatever still does not fit is scrolled to.  The choice is how the
       rack is looked at, so the browser keeps it. */
    RACK_FLOOR: 0.58,
    RACK_TYPE_KEPT: 0.92,      // the share of its full size the lettering keeps in a rack drawn smaller
    RACK_TYPE_MOST: 1.45,      // and the most it is set larger by
    rackZoom: 1,
    rackType: 1,
    fitsWindow: function () {
      try { return localStorage.getItem('yue2.rackFit') !== '0'; } catch (err) { return true; }
    },
    transportTop: function () {
      var player = document.querySelector('.player');
      if (player) {
        var r = player.getBoundingClientRect();
        if (r && r.height > 0 && r.top > 120 && r.top <= window.innerHeight) {
          return Math.floor(r.top);
        }
      }
      return window.innerHeight - 78;
    },
    fitToWindow: function () {
      var panel = document.getElementById('rack-panel');
      var bay = panel && panel.querySelector('.rack-bay'), header = panel && panel.querySelector('.rack-header');
      if (!panel || !bay || !header) { return; }
      var busBar = document.getElementById('rack-bus-bar');
      function busHeight() {
        return (busBar && !busBar.classList.contains('hidden')) ? busBar.offsetHeight : 0;
      }
      var floating = panel.classList.contains('is-floating'), fits = this.fitsWindow();
      var floor = this.transportTop();
      if (!floating) {
        panel.style.bottom = Math.max(0, window.innerHeight - floor) + 'px';
      }
      var maxBottom = floating ? (floor - 8) : floor;
      var room = Math.max(200, maxBottom - 8);
      var zoom = 1, type = 1;
      // The lettering is set larger by what the rack is drawn smaller, short of all of it and up to a
      // limit the panels can hold; larger lettering makes the rack a little taller, so the two are
      // worked out together, in a few rounds.  Each round measures the rack at full size.
      for (var round = 0; round < 3; round++) {
        panel.style.setProperty('--rack-zoom', '1');
        panel.style.setProperty('--rack-type', String(type));
        var needed = header.offsetHeight + bay.scrollHeight + 2;
        needed += busHeight();
        zoom = fits ? Math.min(1, Math.max(this.RACK_FLOOR, room / needed)) : 1;
        var wanted = Math.round(Math.min(this.RACK_TYPE_MOST, Math.max(1, this.RACK_TYPE_KEPT / zoom)) * 100) / 100;
        if (wanted === type) { break; }
        type = wanted;
      }
      this.rackType = type;
      // larger lettering needs wider rows, so the panel is let out by part of what the lettering grew
      var wide = Math.round(Math.sqrt(type) * 100) / 100;
      panel.style.setProperty('--rack-wide', String(wide));
      var self = this;
      var bayMax = 160;
      function renderedHeight() {
        var r = panel.getBoundingClientRect();
        var rectH = panel.classList.contains('is-open') ? (r && r.height || 0) : 0;
        return Math.max(panel.offsetHeight || 0, rectH);
      }
      function trimToRoom() {
        var actualH = renderedHeight();
        if (actualH > room) {
          bayMax = Math.max(120, bayMax - Math.ceil((actualH - room) / zoom) - 1);
          panel.style.setProperty('--rack-bay-max', bayMax + 'px');
        }
      }
      function drawnAt(size) {
        zoom = Math.floor(size * 100) / 100;
        self.rackZoom = zoom;
        panel.style.setProperty('--rack-zoom', String(zoom));
        // lengths inside the rack are drawn at its size, so the bay's limit is given at full size
        bayMax = Math.max(120, Math.floor(room / zoom) - header.offsetHeight - busHeight() - 4);
        panel.style.setProperty('--rack-bay-max', bayMax + 'px');
        trimToRoom();
      }
      drawnAt(zoom);
      // Drawn smaller, hairlines stay a whole pixel and the rack comes out a little taller than its
      // share: a step or two smaller takes that up.
      for (var again = 0; again < 4 && zoom > this.RACK_FLOOR && zoom < 1 && bay.scrollHeight > bay.clientHeight + 1; again++) {
        drawnAt(Math.max(this.RACK_FLOOR, zoom * bay.clientHeight / bay.scrollHeight - 0.005));
      }
      if (floating) {
        panel.style.width = Math.round(Math.min(1240 * zoom * wide, window.innerWidth - 24)) + 'px';
        trimToRoom();
        var panelH = renderedHeight();
        var curTop = parseFloat(panel.style.top);
        if (!isFinite(curTop)) { curTop = panel.getBoundingClientRect().top; }
        if (curTop + panelH > maxBottom) {
          panel.style.top = Math.max(8, Math.floor(maxBottom - panelH)) + 'px';
        }
      }
      var fitBtn = document.getElementById('rack-fit-btn');
      if (fitBtn) {
        fitBtn.textContent = fits ? t('Full size') : t('Fit');
        fitBtn.title = fits ? t('Show the rack at full size, and scroll it') : t('Fit the whole rack in the window');
      }
      this.drawPeq();
    },

    dockToBottom: function () {
      var panel = document.getElementById('rack-panel');
      if (!panel) { return; }
      panel.classList.remove('is-floating');
      panel.classList.remove('is-dragging');
      panel.style.left = '';
      panel.style.top = '';
      panel.style.bottom = '';
      panel.style.right = '';
      panel.style.margin = '';
      panel.style.transform = '';
      panel.style.width = '';
      // Where it floated is kept, marked as docked, so Float puts it back there.
      try {
        var kept = JSON.parse(localStorage.getItem('yue2.rackFloat') || 'null');
        if (kept) {
          kept.isFloating = false;
          localStorage.setItem('yue2.rackFloat', JSON.stringify(kept));
        }
      } catch (err) {}
      this.updateDockButtonUI();
      this.fitToWindow();
    },

    /* Float: back where it last floated, or, the first time, in the middle of the window by its own
       height, which is most of a window's. */
    floatToCenter: function () {
      var panel = document.getElementById('rack-panel');
      if (!panel) { return; }
      var width = Math.min(1240, window.innerWidth - 24);
      var left = Math.max(10, Math.round((window.innerWidth - width) / 2));
      var floor = this.transportTop();
      var height = panel.offsetHeight || panel.getBoundingClientRect().height || 560;
      var maxTop = Math.max(8, Math.floor(floor - 8 - height));
      var top = Math.max(8, Math.min(maxTop, Math.round((floor - height) / 2)));
      try {
        var last = JSON.parse(localStorage.getItem('yue2.rackFloat') || 'null');
        if (last && isFinite(last.left) && isFinite(last.top)) {
          width = Math.min(last.width || width, window.innerWidth - 24);
          left = Math.max(8, Math.min(window.innerWidth - width - 8, last.left));
          top = Math.max(8, Math.min(maxTop, last.top));
        }
      } catch (err) {}
      panel.classList.add('is-floating');
      panel.style.left = left + 'px';
      panel.style.top = top + 'px';
      panel.style.bottom = 'auto';
      panel.style.right = 'auto';
      panel.style.margin = '0';
      panel.style.transform = 'none';
      panel.style.width = width + 'px';
      this.saveFloatingPosition(left, top, width);
      this.updateDockButtonUI();
      this.fitToWindow();
    },

    saveFloatingPosition: function (left, top, width) {
      try {
        localStorage.setItem('yue2.rackFloat', JSON.stringify({
          isFloating: true,
          left: Math.round(left),
          top: Math.round(top),
          width: Math.round(width)
        }));
      } catch (err) {}
    },

    restoreFloatingPosition: function () {
      var panel = document.getElementById('rack-panel');
      if (!panel) { return; }
      try {
        var raw = localStorage.getItem('yue2.rackFloat');
        if (!raw) {
          this.updateDockButtonUI();
          return;
        }
        var data = JSON.parse(raw);
        if (data && data.isFloating) {
          var floor = this.transportTop();
          var width = Math.min(data.width || 1240, window.innerWidth - 24);
          var left = Math.max(8, Math.min(window.innerWidth - width - 8, data.left || 20));
          var height = panel.offsetHeight || panel.getBoundingClientRect().height || 0;
          var maxTop = Math.max(8, Math.floor(height ? (floor - 8 - height) : (floor - 60)));
          var top = Math.max(8, Math.min(maxTop, data.top || 80));
          panel.classList.add('is-floating');
          panel.style.left = left + 'px';
          panel.style.top = top + 'px';
          panel.style.bottom = 'auto';
          panel.style.right = 'auto';
          panel.style.margin = '0';
          panel.style.transform = 'none';
          panel.style.width = width + 'px';
          this.updateDockButtonUI();
        }
      } catch (err) {}
    },

    clampFloatingBounds: function () {
      var panel = document.getElementById('rack-panel');
      if (!panel || !panel.classList.contains('is-floating')) { return; }
      var rect = panel.getBoundingClientRect();
      var floor = this.transportTop();
      var width = Math.min(rect.width, window.innerWidth - 16);
      var left = Math.max(8, Math.min(window.innerWidth - width - 8, rect.left));
      var height = panel.offsetHeight || rect.height || 0;
      var maxTop = Math.max(8, Math.floor(height ? (floor - 8 - height) : (floor - 60)));
      var top = Math.max(8, Math.min(maxTop, rect.top));
      panel.style.left = Math.round(left) + 'px';
      panel.style.top = Math.round(top) + 'px';
      panel.style.width = Math.round(width) + 'px';
    },

    updateDockButtonUI: function () {
      var panel = document.getElementById('rack-panel');
      var dockBtn = document.getElementById('rack-dock-btn');
      if (!dockBtn || !panel) { return; }
      var isFloating = panel.classList.contains('is-floating');
      dockBtn.textContent = isFloating ? t('Dock') : t('Float');
      dockBtn.title = isFloating ? t('Dock rack to bottom of window') : t('Float rack window, to drag it by its header');
    },

    resume: function () {
      return Engine.resume();
    }
  };

  // Expose Rack on window
  window.Rack = Rack;
  window.RackEngine = Engine;

  // Global user-gesture unlock for AudioContext
  function unlockAudio() {
    if (Engine.ctx && Engine.ctx.state === 'suspended') {
      Engine.ctx.resume().catch(function () {});
    }
  }
  window.addEventListener('click', unlockAudio, { capture: true, passive: true });
  window.addEventListener('keydown', unlockAudio, { capture: true, passive: true });
  window.addEventListener('pointerdown', unlockAudio, { capture: true, passive: true });

  window.addEventListener('beforeunload', function () {
    if (window.Rack) { window.Rack.flushSave(); }
  });

})(window, document);

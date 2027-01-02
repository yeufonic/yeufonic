/**
 * Visual Piano Roll / MIDI Editor for Yeufonic
 * Bidirectional ABC notation <-> visual interactive note editing.
 */
(function (global) {
  'use strict';

  var MIN_PITCH = 24; // C1
  var MAX_PITCH = 96; // C7
  var NUM_PITCHES = MAX_PITCH - MIN_PITCH + 1; // 73 pitches
  var ROW_HEIGHT = 20; // px per semitone
  var TICK_WIDTH = 18; // px per tick (16th note default)

  var PITCH_NAMES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"];
  var BLACK_KEYS = [false, true, false, true, false, false, true, false, true, false, true, false];

  var FLAT_PITCH_NAMES = ["C", "Db", "D", "Eb", "E", "F", "Gb", "G", "Ab", "A", "Bb", "B"];

  function getKeyAccidentals(keyStr) {
    if (!keyStr || typeof keyStr !== "string") return {};
    var clean = keyStr.trim();
    var m = clean.match(/^([A-Ga-g])([#b]?)\s*(mix(?:olydian)?|dor(?:ian)?|lyd(?:ian)?|phr(?:ygian)?|loc(?:rian)?|maj(?:or)?|ion(?:ian)?|aeo(?:lian)?|min(?:or)?|m(?![a-z]))?/i);
    if (!m) return {};
    var letter = m[1].toUpperCase();
    var acc = m[2] || "";
    var modeStr = (m[3] || "").toLowerCase();

    var FIFTHS = { "F": -1, "C": 0, "G": 1, "D": 2, "A": 3, "E": 4, "B": 5 };
    if (FIFTHS[letter] === undefined) return {};
    var fifth = FIFTHS[letter];
    if (acc === "#") fifth += 7;
    if (acc === "b") fifth -= 7;

    var offset = 0;
    if ((modeStr === "m" || modeStr.startsWith("min") || modeStr.startsWith("aeo")) && !modeStr.startsWith("maj") && !modeStr.startsWith("mix")) {
      offset = -3;
    } else if (modeStr.startsWith("dor")) {
      offset = -2;
    } else if (modeStr.startsWith("mix")) {
      offset = -1;
    } else if (modeStr.startsWith("lyd")) {
      offset = 1;
    } else if (modeStr.startsWith("phr")) {
      offset = -4;
    } else if (modeStr.startsWith("loc")) {
      offset = -5;
    }

    var sharps = fifth + offset;
    var SHARP_ORDER = "FCGDAEB";
    var FLAT_ORDER  = "BEADGCF";
    var res = {};
    if (sharps > 0) {
      var count = Math.min(sharps, 7);
      for (var i = 0; i < count; i++) {
        res[SHARP_ORDER.charAt(i)] = 1;
      }
    } else if (sharps < 0) {
      var count = Math.min(-sharps, 7);
      for (var j = 0; j < count; j++) {
        res[FLAT_ORDER.charAt(j)] = -1;
      }
    }
    return res;
  }

  var KEY_ACCIDENTALS = {
    'C': { flats: false }, 'G': { flats: false }, 'D': { flats: false }, 'A': { flats: false },
    'E': { flats: false }, 'B': { flats: false }, 'F#': { flats: false },
    'F': { flats: true }, 'Bb': { flats: true }, 'Eb': { flats: true },
    'Ab': { flats: true }, 'Db': { flats: true }, 'Gb': { flats: true },
    'Am': { flats: false }, 'Em': { flats: false }, 'Bm': { flats: false }, 'F#m': { flats: false },
    'Dm': { flats: true }, 'Gm': { flats: true }, 'Cm': { flats: true }, 'Fm': { flats: true }
  };

  var SHARP_NAMES = ["C", "^C", "D", "^D", "E", "F", "^F", "G", "^G", "A", "^A", "B"];
  var FLAT_NAMES  = ["C", "_D", "D", "_E", "E", "F", "_G", "G", "_A", "A", "_B", "B"];

  function isFlatKey(key) {
    if (!key) return false;
    if (KEY_ACCIDENTALS[key] && KEY_ACCIDENTALS[key].flats !== undefined) {
      return KEY_ACCIDENTALS[key].flats;
    }
    var accs = getKeyAccidentals(key);
    for (var k in accs) {
      if (accs[k] < 0) return true;
    }
    return false;
  }

  function midiToNoteName(pitch, key) {
    var semitone = ((pitch % 12) + 12) % 12;
    var octave = Math.floor(pitch / 12) - 1;
    var names = isFlatKey(key) ? FLAT_PITCH_NAMES : PITCH_NAMES;
    return names[semitone] + octave;
  }

  function escapeHtml(str) {
    if (!str) { return ''; }
    return String(str)
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;')
      .replace(/'/g, '&#39;');
  }

  function midiToAbcNote(pitch, key) {
    var keyAccs = key ? getKeyAccidentals(key) : {};
    var isFlat = isFlatKey(key);
    var names = isFlat ? FLAT_NAMES : SHARP_NAMES;
    var oct = Math.floor(pitch / 12) - 1;
    var semitone = ((pitch % 12) + 12) % 12;
    var rawName = names[semitone];
    
    var acc = "";
    var letter = rawName;
    if (rawName.charAt(0) === '^' || rawName.charAt(0) === '_') {
      acc = rawName.charAt(0);
      letter = rawName.slice(1);
    } else if (keyAccs[rawName] !== undefined && keyAccs[rawName] !== 0) {
      // The note is natural on the keyboard, but the key signature has an accidental on this letter
      acc = "=";
    }

    var noteBody = "";
    if (oct < 4) {
      noteBody = letter;
      for (var i = 0; i < 4 - oct; i++) { noteBody += ","; }
    } else if (oct === 4) {
      noteBody = letter;
    } else if (oct === 5) {
      noteBody = letter.toLowerCase();
    } else {
      noteBody = letter.toLowerCase();
      for (var j = 0; j < oct - 5; j++) { noteBody += "'"; }
    }
    return acc + noteBody;
  }

  function abcNoteToMidi(accidental, letter, octaves, keyAccidentals, measureAccidentals) {
    var baseMap = { C: 60, D: 62, E: 64, F: 65, G: 67, A: 69, B: 71 };
    var isLower = letter === letter.toLowerCase();
    var upperLetter = letter.toUpperCase();
    var base = baseMap[upperLetter];
    if (base === undefined) { base = 60; }
    var oct = isLower ? 5 : 4;
    if (octaves) {
      for (var i = 0; i < octaves.length; i++) {
        var ch = octaves.charAt(i);
        if (ch === "'") { oct++; }
        else if (ch === ",") { oct--; }
      }
    }
    base += (oct - 4) * 12;

    var shift = 0;
    if (accidental && accidental.length > 0) {
      if (accidental.indexOf('=') !== -1) {
        shift = 0;
      } else {
        for (var j = 0; j < accidental.length; j++) {
          var a = accidental.charAt(j);
          if (a === '^') { shift += 1; }
          else if (a === '_') { shift -= 1; }
        }
      }
      if (measureAccidentals) {
        var octKey = upperLetter + '_' + oct;
        measureAccidentals[octKey] = shift;
        measureAccidentals[upperLetter] = shift;
      }
    } else {
      var octKey = upperLetter + '_' + oct;
      if (measureAccidentals && measureAccidentals[octKey] !== undefined) {
        shift = measureAccidentals[octKey];
      } else if (measureAccidentals && measureAccidentals[upperLetter] !== undefined) {
        shift = measureAccidentals[upperLetter];
      } else if (keyAccidentals && keyAccidentals[upperLetter] !== undefined) {
        shift = keyAccidentals[upperLetter];
      }
    }

    return base + shift;
  }

  /* ---------------------------------------------------- Web Audio Synth */
  var audioCtx = null;
  var midiPanner = null;
  function getAudioContext() {
    if (typeof window === 'undefined') { return null; }
    if (!audioCtx) {
      var AudioContextClass = window.AudioContext || window.webkitAudioContext;
      if (AudioContextClass) {
        audioCtx = new AudioContextClass();
      }
    }
    if (audioCtx && audioCtx.state === 'suspended') {
      audioCtx.resume().catch(function () {});
    }
    return audioCtx;
  }

  function getMidiOutput(ctx) {
    if (!ctx) { return null; }
    if (typeof ctx.createStereoPanner === 'function') {
      if (!midiPanner || midiPanner.context !== ctx) {
        midiPanner = ctx.createStereoPanner();
        midiPanner.pan.value = 0;
        midiPanner.connect(ctx.destination);
      }
      return midiPanner;
    }
    return ctx.destination;
  }

  var activeOscillators = [];

  function stopAllAudio() {
    for (var i = 0; i < activeOscillators.length; i++) {
      try {
        activeOscillators[i].stop();
        activeOscillators[i].disconnect();
      } catch (err) {}
    }
    activeOscillators = [];
  }

  function midiToFreq(pitch) {
    return 440 * Math.pow(2, (pitch - 69) / 12);
  }

  var currentInstrument = 'acoustic_grand_piano';
  var sampleCache = {};
  var pendingFetches = {};
  var FLATS_NAMES = ['C', 'Db', 'D', 'Eb', 'E', 'F', 'Gb', 'G', 'Ab', 'A', 'Bb', 'B'];

  function clampPitch(pitch) {
    if (typeof pitch !== 'number' || isNaN(pitch)) return 60;
    return Math.max(21, Math.min(108, Math.round(pitch)));
  }

  function midiToSampleName(pitch) {
    if (typeof pitch !== 'number' || isNaN(pitch)) return null;
    var clamped = clampPitch(pitch);
    var name = FLATS_NAMES[clamped % 12];
    var octave = Math.floor(clamped / 12) - 1;
    return name + octave;
  }

  function loadSamplePromise(instrument, noteName) {
    if (!instrument || !noteName || instrument === 'synth') return Promise.resolve(null);
    var key = instrument + '_' + noteName;
    if (sampleCache[key]) return Promise.resolve(sampleCache[key]);
    var ctx = getAudioContext();
    if (!ctx || typeof fetch === 'undefined') return Promise.resolve(null);

    if (pendingFetches[key]) {
      return pendingFetches[key];
    }

    var url = '/soundfonts/' + instrument + '-mp3/' + encodeURIComponent(noteName) + '.mp3';
    pendingFetches[key] = fetch(url)
      .then(function (res) { return res && res.ok ? res.arrayBuffer() : null; })
      .then(function (buf) {
        if (!buf) return null;
        return ctx.decodeAudioData(buf);
      })
      .then(function (decoded) {
        if (decoded) { sampleCache[key] = decoded; }
        return decoded;
      })
      .catch(function () { return null; })
      .finally(function () { delete pendingFetches[key]; });

    return pendingFetches[key];
  }

  var soundState = {};       // by instrument: 'asked', 'coming' (being fetched), 'here' or 'failed'

  function getOrPreloadSample(instrument, noteName) {
    if (!instrument || !noteName || instrument === 'synth') return null;
    var key = instrument + '_' + noteName;
    if (sampleCache[key]) { return sampleCache[key]; }
    loadSamplePromise(instrument, noteName);
    return null;
  }

  function preloadSamplesForNotes(items, instrument) {
    var inst = instrument || currentInstrument;
    if (inst === 'synth' || !items || !items.length) return Promise.resolve();
    var promises = [];
    var seen = {};
    for (var i = 0; i < items.length; i++) {
      var item = items[i];
      var pitch = (typeof item === 'number') ? item : (item ? item.pitch : null);
      if (typeof pitch !== 'number' || isNaN(pitch)) continue;
      var clamped = clampPitch(pitch);
      var name = midiToSampleName(clamped);
      if (name && !seen[name]) {
        seen[name] = true;
        promises.push(loadSamplePromise(inst, name));
      }
    }
    return Promise.all(promises);
  }

  function getAllModelPitches(model) {
    if (!model) return [];
    var pitches = [];
    if (model.notes) {
      for (var i = 0; i < model.notes.length; i++) {
        if (typeof model.notes[i].pitch === 'number') {
          pitches.push(model.notes[i].pitch);
        }
      }
    }
    if (model.chords) {
      for (var c = 0; c < model.chords.length; c++) {
        var chPitches = chordToMidiPitches(model.chords[c].name);
        for (var p = 0; p < chPitches.length; p++) {
          pitches.push(chPitches[p]);
        }
      }
    }
    return pitches;
  }

  function playTone(pitch, durationSec, voiceType, startTime, instrumentOverride) {
    var ctx = getAudioContext();
    if (!ctx) { return null; }
    var now = startTime !== undefined ? startTime : ctx.currentTime;
    var dur = durationSec || 0.25;

    var inst = instrumentOverride || currentInstrument;
    var clamped = clampPitch(pitch);
    var sampleName = midiToSampleName(clamped);
    var cachedBuf = (inst !== 'synth' && sampleName)
      ? (sampleCache[inst + '_' + sampleName] || getOrPreloadSample(inst, sampleName))
      : null;

    if (cachedBuf) {
      try {
        var src = ctx.createBufferSource();
        src.buffer = cachedBuf;
        if (pitch !== clamped) {
          src.playbackRate.setValueAtTime(Math.pow(2, (pitch - clamped) / 12), now);
        }
        var gain = ctx.createGain();
        var peakVol = (voiceType === 'Vocal') ? 0.35 : 0.26;
        gain.gain.setValueAtTime(peakVol, now);
        if (dur < cachedBuf.duration) {
          gain.gain.setValueAtTime(peakVol, now + dur);
          gain.gain.exponentialRampToValueAtTime(0.0001, now + dur + 0.08);
        } else {
          gain.gain.setValueAtTime(peakVol, now + cachedBuf.duration - 0.05);
          gain.gain.exponentialRampToValueAtTime(0.0001, now + cachedBuf.duration);
        }
        src.connect(gain);
        gain.connect(getMidiOutput(ctx));
        src.start(now);
        src.stop(now + Math.min(cachedBuf.duration, dur + 0.1));
        activeOscillators.push(src);
        src.onended = function () {
          var idx = activeOscillators.indexOf(src);
          if (idx !== -1) { activeOscillators.splice(idx, 1); }
        };
        src._level = gain.gain;
        src._from = now;
        return src;
      } catch (err) {}
    }

    var osc = ctx.createOscillator();
    var gain = ctx.createGain();
    var filter = ctx.createBiquadFilter();


    osc.type = voiceType === 'Ins' ? 'sawtooth' : (voiceType === 'Harmony' ? 'sine' : 'triangle');
    osc.frequency.setValueAtTime(midiToFreq(pitch), now);

    filter.type = 'lowpass';
    filter.frequency.setValueAtTime(voiceType === 'Ins' ? 1400 : 2400, now);

    gain.gain.setValueAtTime(0.0001, now);
    gain.gain.exponentialRampToValueAtTime(0.25, now + 0.015);
    gain.gain.exponentialRampToValueAtTime(0.15, now + Math.min(0.08, dur * 0.5));
    gain.gain.exponentialRampToValueAtTime(0.0001, now + dur);

    osc.connect(filter);
    filter.connect(gain);
    gain.connect(getMidiOutput(ctx));

    osc.start(now);
    osc.stop(now + dur + 0.04);

    activeOscillators.push(osc);
    osc.onended = function () {
      var idx = activeOscillators.indexOf(osc);
      if (idx !== -1) { activeOscillators.splice(idx, 1); }
    };
    osc._level = gain.gain;
    osc._from = now;
    return osc;
  }

  /* Lets a tone go: it dies away at once, though a short press is still heard. */
  function endTone(tone) {
    var ctx = tone && getAudioContext();
    if (!ctx) { return; }
    var at = Math.max(ctx.currentTime, tone._from + 0.15);
    try {
      if (tone._level.cancelAndHoldAtTime) { tone._level.cancelAndHoldAtTime(at); }
      else { tone._level.cancelScheduledValues(at); tone._level.setValueAtTime(Math.max(0.0001, tone._level.value), at); }
      tone._level.exponentialRampToValueAtTime(0.0001, at + 0.12);
      tone.stop(at + 0.14);
    } catch (err) { /* it has ended already */ }
  }

  /* The computer keyboard as a piano, in semitones from its C.  By where a key sits and not by its letter, so it has the
     same shape on every keyboard. */
  var KEY_NOTES = {
    KeyA: 0, KeyW: 1, KeyS: 2, KeyE: 3, KeyD: 4, KeyF: 5, KeyT: 6, KeyG: 7, KeyY: 8, KeyH: 9, KeyU: 10, KeyJ: 11,
    KeyK: 12, KeyO: 13, KeyL: 14, KeyP: 15, Semicolon: 16, Quote: 17
  };
  var keyLetters = null;       // what this keyboard prints on them, where the browser can say

  function playClick(isDownbeat, startTime) {
    var ctx = getAudioContext();
    if (!ctx) { return null; }
    var now = startTime !== undefined ? startTime : ctx.currentTime;
    var osc = ctx.createOscillator();
    var gain = ctx.createGain();

    var freq = isDownbeat ? 1400 : 900;
    var dur = isDownbeat ? 0.035 : 0.025;
    var vol = isDownbeat ? 0.28 : 0.16;

    osc.type = 'sine';
    osc.frequency.setValueAtTime(freq, now);
    osc.frequency.exponentialRampToValueAtTime(freq * 0.5, now + dur);

    gain.gain.setValueAtTime(vol, now);
    gain.gain.exponentialRampToValueAtTime(0.0001, now + dur);

    osc.connect(gain);
    gain.connect(getMidiOutput(ctx));

    osc.start(now);
    osc.stop(now + dur + 0.01);

    activeOscillators.push(osc);
    osc.onended = function () {
      var idx = activeOscillators.indexOf(osc);
      if (idx !== -1) { activeOscillators.splice(idx, 1); }
    };
    return osc;
  }

  var NOTE_SEMITONES = {
    'C': 0, 'C#': 1, 'DB': 1, 'D': 2, 'D#': 3, 'EB': 3,
    'E': 4, 'F': 5, 'F#': 6, 'GB': 6, 'G': 7, 'G#': 8,
    'AB': 8, 'A': 9, 'A#': 10, 'BB': 10, 'B': 11
  };

  function chordToMidiPitches(chordName) {
    if (!chordName || typeof chordName !== 'string') { return []; }
    var clean = chordName.trim().replace(/^["\(\)]+|["\(\)]+$/g, '');
    if (!clean) { return []; }

    var slashBass = null;
    var slashIdx = clean.indexOf('/');
    if (slashIdx !== -1) {
      slashBass = clean.slice(slashIdx + 1).trim().toUpperCase();
      clean = clean.slice(0, slashIdx).trim();
    }

    var match = clean.match(/^([A-Ga-g][#b]?)(.*)$/);
    if (!match) { return []; }
    var rootStr = match[1].toUpperCase();
    var qual = match[2].toLowerCase();

    var rootSemi = NOTE_SEMITONES[rootStr];
    if (rootSemi === undefined) { return []; }

    var baseMidi = 48 + rootSemi;
    var intervals = [0, 4, 7];

    if (/^M7/.test(match[2])) {
      intervals = [0, 4, 7, 11];
    } else if (qual.startsWith('m7') || qual.startsWith('min7')) {
      intervals = [0, 3, 7, 10];
    } else if (qual.startsWith('maj7') || qual.startsWith('m7+')) {
      intervals = [0, 4, 7, 11];
    } else if (qual.startsWith('m') && !qual.startsWith('maj')) {
      intervals = [0, 3, 7];
    } else if (qual.startsWith('7')) {
      intervals = [0, 4, 7, 10];
    } else if (qual.startsWith('dim') || qual.startsWith('o')) {
      intervals = [0, 3, 6];
    } else if (qual.startsWith('aug') || qual.startsWith('+')) {
      intervals = [0, 4, 8];
    } else if (qual.startsWith('sus2')) {
      intervals = [0, 2, 7];
    } else if (qual.startsWith('sus')) {
      intervals = [0, 5, 7];
    }

    var pitches = intervals.map(function (iv) { return baseMidi + iv; });
    var bassSemi = rootSemi;
    if (slashBass && NOTE_SEMITONES[slashBass] !== undefined) {
      bassSemi = NOTE_SEMITONES[slashBass];
    }
    pitches.unshift(36 + bassSemi);
    return pitches;
  }

  /* "% Chorus 2" is a chorus. */
  function sectionName(text) { return String(text || '').replace(/^%\s*/, '').replace(/\s*\d+$/, '').trim().toLowerCase(); }

  function chordTick(model, ch) { return barStartTick(model, ch.barIndex) + (ch.tickInBar || 0); }

  function chordAt(model, tick, name, voice) {
    var spot = tickToBarInfo(model, tick);
    return { voice: voice, barIndex: spot.bar, tickInBar: spot.tickInBar, name: name };
  }

  /* The chords in order, each with the notes it is played with and where it ends: at the next one, or the last with its
     bar.  One written in both voices at the same place is one chord. */
  function chordBlocks(model) {
    var at = {};
    ((model && model.chords) || []).forEach(function (ch) {
      var tick = chordTick(model, ch);
      if (!at[tick]) { at[tick] = { tick: tick, name: ch.name, barEnd: barStartTick(model, ch.barIndex + 1), pitches: chordToMidiPitches(ch.name) }; }
    });
    var blocks = Object.keys(at).map(function (tick) { return at[tick]; }).sort(function (a, b) { return a.tick - b.tick; });
    blocks.forEach(function (b, i) { b.end = i + 1 < blocks.length ? blocks[i + 1].tick : b.barEnd; });
    return blocks;
  }

  /* The name of the chord so many semitones away: its root and any bass note move, the rest of the name stays. */
  function transposeChord(name, semitones, key) {
    if (!(semitones % 12)) { return name; }
    return String(name).replace(/^(\(?)([A-G][#b]?)|\/([A-G][#b]?)/g, function (whole, open, root, bass) {
      var semi = NOTE_SEMITONES[(root || bass).toUpperCase()];
      if (semi === undefined) { return whole; }
      var moved = midiToNoteName(60 + (((semi + semitones) % 12) + 12) % 12, key).replace(/-?\d+$/, '');
      return root ? open + moved : '/' + moved;
    });
  }

  function playChord(pitches, durationSec, startTime) {
    var ctx = getAudioContext();
    if (!ctx || !pitches || pitches.length === 0) { return []; }
    var now = startTime !== undefined ? startTime : ctx.currentTime;
    var dur = durationSec || 1.0;
    var nodes = [];
    var inst = (currentInstrument === 'synth') ? 'synth' : (currentInstrument || 'acoustic_grand_piano');

    for (var i = 0; i < pitches.length; i++) {
      var pitch = pitches[i];
      var isBass = (i === 0);
      var clamped = clampPitch(pitch);
      var sampleName = midiToSampleName(clamped);
      var cachedBuf = (inst !== 'synth' && sampleName)
        ? (sampleCache[inst + '_' + sampleName] || getOrPreloadSample(inst, sampleName))
        : null;

      if (cachedBuf) {
        try {
          var src = ctx.createBufferSource();
          src.buffer = cachedBuf;
          if (pitch !== clamped) {
            src.playbackRate.setValueAtTime(Math.pow(2, (pitch - clamped) / 12), now);
          }
          var gainNode = ctx.createGain();
          var pVol = isBass ? 0.22 : (0.16 / Math.max(1, pitches.length - 1));
          gainNode.gain.setValueAtTime(pVol, now);
          gainNode.gain.setValueAtTime(pVol, now + dur);
          gainNode.gain.exponentialRampToValueAtTime(0.0001, now + dur + 0.12);
          src.connect(gainNode);
          gainNode.connect(getMidiOutput(ctx));
          src.start(now);
          src.stop(now + Math.min(cachedBuf.duration, dur + 0.15));
          activeOscillators.push(src);
          nodes.push(src);
          (function (s) {
            s.onended = function () {
              var idx = activeOscillators.indexOf(s);
              if (idx !== -1) { activeOscillators.splice(idx, 1); }
            };
          })(src);
          continue;
        } catch (err) {}
      }

      var osc = ctx.createOscillator();
      var gain = ctx.createGain();
      var filter = ctx.createBiquadFilter();

      osc.type = isBass ? 'triangle' : 'sine';
      osc.frequency.setValueAtTime(midiToFreq(pitch), now);

      filter.type = 'lowpass';
      filter.frequency.setValueAtTime(isBass ? 450 : 900, now);

      var peakVol = isBass ? 0.11 : (0.07 / Math.max(1, pitches.length - 1));
      gain.gain.setValueAtTime(0.0001, now);
      gain.gain.exponentialRampToValueAtTime(peakVol, now + 0.04);
      gain.gain.exponentialRampToValueAtTime(peakVol * 0.7, now + Math.min(0.2, dur * 0.4));
      gain.gain.exponentialRampToValueAtTime(0.0001, now + dur);

      osc.connect(filter);
      filter.connect(gain);
      gain.connect(getMidiOutput(ctx));

      osc.start(now);
      osc.stop(now + dur + 0.05);

      activeOscillators.push(osc);
      nodes.push(osc);
      (function (o) {
        o.onended = function () {
          var idx = activeOscillators.indexOf(o);
          if (idx !== -1) { activeOscillators.splice(idx, 1); }
        };
      })(osc);
    }
    return nodes;
  }

  /* ---------------------------------------------------- Bar / Meter Layout Helpers */
  function parseMeterSpec(raw, unitLength, fallback) {
    var s = String(raw || '').trim();
    var num = fallback ? fallback.num : 4;
    var den = fallback ? fallback.den : 4;
    var mm = s.match(/^(\d+)\s*\/\s*(\d+)/);
    if (mm && parseInt(mm[2], 10) > 0) {
      num = parseInt(mm[1], 10);
      den = parseInt(mm[2], 10);
    } else if (/^C\|/.test(s)) {
      num = 2; den = 2;
    } else if (/^C\b/.test(s)) {
      num = 4; den = 4;
    } else {
      return fallback
        ? { num: fallback.num, den: fallback.den, ticks: fallback.ticks }
        : { num: 4, den: 4, ticks: unitLength || 16 };
    }
    var ticks = Math.max(1, Math.round(num * ((unitLength || 16) / den)));
    return { num: num, den: den, ticks: ticks };
  }

  function hasVariableBars(model) {
    if (!model || !model.barMeters) { return false; }
    for (var k in model.barMeters) {
      if (Object.prototype.hasOwnProperty.call(model.barMeters, k)) { return true; }
    }
    return false;
  }

  function barMeterAt(model, barIndex) {
    if (model && model.barMeters && model.barMeters[barIndex]) {
      return model.barMeters[barIndex];
    }
    var tpb = (model && model.ticksPerBar) || 16;
    return { num: (model && model.meterNum) || 4, den: (model && model.meterDen) || 4, ticks: tpb };
  }

  function barLengthAt(model, barIndex) {
    return barMeterAt(model, barIndex).ticks;
  }

  function barStartTick(model, barIndex) {
    var tpb = (model && model.ticksPerBar) || 16;
    if (barIndex <= 0) { return 0; }
    if (!hasVariableBars(model)) { return barIndex * tpb; }
    var sum = 0;
    for (var i = 0; i < barIndex; i++) {
      sum += barLengthAt(model, i);
    }
    return sum;
  }

  function tickToBarInfo(model, tick) {
    var tpb = (model && model.ticksPerBar) || 16;
    var safe = Math.max(0, tick || 0);
    if (!hasVariableBars(model)) {
      var bar = Math.floor(safe / tpb);
      var start = bar * tpb;
      return { bar: bar, tickInBar: safe - start, barStart: start, barLen: tpb, meter: barMeterAt(model, bar) };
    }
    var b = 0, acc = 0;
    while (true) {
      var len = barLengthAt(model, b);
      if (safe < acc + len) {
        return { bar: b, tickInBar: safe - acc, barStart: acc, barLen: len, meter: barMeterAt(model, b) };
      }
      acc += len;
      b++;
    }
  }

  /* ---------------------------------------------------- ABC Parser */
  function parseAbc(abcText) {
    var lines = (abcText || "").split(/\r?\n/);
    var headers = [];
    var sections = [];
    var voices = [];
    var chords = [];
    var rawNotes = [];
    
    var key = "C";
    var currentVoice = "Vocal";
    var voiceBarIndex = {};
    var ticksPerBar = 16;
    var unitLength = 16;
    var meterNum = 4;
    var meterDen = 4;
    var bpm = 120;
    var inHeader = true;

    var currentKey = "C";
    var voiceKey = {};
    var voiceMeter = {};
    var barMeters = {};
    var barMeterOwner = {};
    var voiceMeasureAccidentals = {};
    var voiceTieCarry = {};

    var tokenRe = /"([^"]*)"|([zZ])(\d*)|\[([A-Ga-g,=_^'\/\d\s]+)\](\d*)(-?)|([_^=]*[A-Ga-g][,']*)(\d*)(-?)|(\|)|\[K:\s*([^\]]+)\]|\[M:\s*([^\]]+)\]/g;
    var nextId = 1;
    var lastMusicVoice = null;
    var lastMusicBars = null;

    function recordBarMeter(barIdx, voice, meterSpec) {
      if (!meterSpec) { return; }
      var isDefault = meterSpec.num === meterNum && meterSpec.den === meterDen && meterSpec.ticks === ticksPerBar;
      if (isDefault) {
        if (voice === "Vocal" && barMeterOwner[barIdx] && barMeterOwner[barIdx] !== "Vocal") {
          delete barMeters[barIdx];
          barMeterOwner[barIdx] = voice;
        }
        return;
      }
      if (!barMeters[barIdx] || voice === "Vocal") {
        barMeters[barIdx] = { num: meterSpec.num, den: meterSpec.den, ticks: meterSpec.ticks };
        barMeterOwner[barIdx] = voice;
      }
    }

    for (var lineIndex = 0; lineIndex < lines.length; lineIndex++) {
      var raw = lines[lineIndex].trim();
      if (!raw) { continue; }

      if (raw.charAt(0) === "%") {
        inHeader = false;
        var currentBar = (voiceBarIndex["Vocal"] !== undefined) ? voiceBarIndex["Vocal"] : (voiceBarIndex[currentVoice] || 0);
        sections.push({ barIndex: currentBar, text: raw });
        lastMusicBars = null;
        continue;
      }

      if (raw.indexOf("V:") === 0) {
        var vMatch = raw.match(/^V:\s*(\S+)/);
        if (vMatch) {
          currentVoice = vMatch[1];
          if (voices.indexOf(currentVoice) === -1) { voices.push(currentVoice); }
          if (voiceBarIndex[currentVoice] === undefined) { voiceBarIndex[currentVoice] = 0; }
        }
        lastMusicBars = null;
        continue;
      }

      if (/^[A-Za-z]:/.test(raw) && raw.indexOf("V:") !== 0 && raw.indexOf("w:") !== 0 && raw.indexOf("W:") !== 0) {
        if (raw.indexOf("K:") === 0) {
          var km = raw.match(/^K:\s*([A-Ga-g][#b]?(?:mix|dor|lyd|phr|loc|maj|ion|aeo|min|m)?)/i);
          if (km) {
            currentKey = km[1];
            voiceKey[currentVoice] = currentKey;
            voiceMeasureAccidentals[currentVoice] = {};
            if (inHeader) {
              key = currentKey;
              headers.push(raw);
              inHeader = false;
              for (var vi = 0; vi < voices.length; vi++) {
                voiceKey[voices[vi]] = currentKey;
              }
            }
          }
          lastMusicBars = null;
          continue;
        }
        if (inHeader) {
          headers.push(raw);
        }
        if (raw.indexOf("Q:") === 0 && inHeader) {
          var qm = raw.match(/^Q:\s*(?:(\d+)\/(\d+)=)?(\d+)/);
          if (qm) {
            if (qm[1] && qm[2]) {
              bpm = Math.round(parseInt(qm[3], 10) * (parseInt(qm[1], 10) * 4 / parseInt(qm[2], 10)));
            } else {
              bpm = parseInt(qm[3], 10);
            }
          }
        }
        if (raw.indexOf("L:") === 0 && inHeader) {
          var lm = raw.match(/^L:\s*1\/(\d+)/);
          if (lm) {
            unitLength = parseInt(lm[1], 10);
            ticksPerBar = Math.round(meterNum * (unitLength / meterDen));
          }
        }
        if (raw.indexOf("M:") === 0) {
          var parsedM = parseMeterSpec(raw.slice(2), unitLength, { num: meterNum, den: meterDen, ticks: ticksPerBar });
          if (inHeader) {
            meterNum = parsedM.num;
            meterDen = parsedM.den;
            ticksPerBar = parsedM.ticks;
          } else {
            voiceMeter[currentVoice] = parsedM;
          }
        }
        lastMusicBars = null;
        continue;
      }

      if (raw.indexOf("w:") === 0 || raw.indexOf("W:") === 0) {
        if (lastMusicBars && lastMusicVoice) {
          var barChunks = raw.slice(2).trim().split('|');
          if (barChunks.length > 1 && barChunks[barChunks.length - 1].trim() === '') {
            barChunks.pop();
          }
          for (var cIdx = 0; cIdx < barChunks.length; cIdx++) {
            var barNum = lastMusicBars.start + cIdx;
            if (barNum >= lastMusicBars.end) { break; }
            var chunkText = barChunks[cIdx];
            var tokRe = /([^\s-]+-?|\*|_)/g;
            var tokens = [];
            var tm;
            while ((tm = tokRe.exec(chunkText)) !== null) {
              var tok = tm[1].trim();
              if (tok && tok !== '-') {
                tokens.push(tok);
              }
            }
            var barNotes = rawNotes.filter(function (rn) {
              return rn.voice === lastMusicVoice && rn.barIndex === barNum;
            });
            barNotes.sort(function (a, b) { return a.tickInBar - b.tickInBar; });
            // A syllable to each note or chord: the notes of a chord all start together and share one.
            var slot = -1, lastTick = null;
            for (var bnIdx = 0; bnIdx < barNotes.length; bnIdx++) {
              if (barNotes[bnIdx].tickInBar !== lastTick) { slot++; lastTick = barNotes[bnIdx].tickInBar; }
              if (slot >= tokens.length) { break; }
              var tVal = tokens[slot];
              barNotes[bnIdx].lyric = (tVal === '*' || tVal === '_') ? '' : tVal;
            }
          }
        }
        continue;
      }

      if (voiceBarIndex[currentVoice] === undefined) { voiceBarIndex[currentVoice] = 0; }
      if (!voiceMeter[currentVoice]) {
        voiceMeter[currentVoice] = { num: meterNum, den: meterDen, ticks: ticksPerBar };
      }
      var effectiveKey = voiceKey[currentVoice] || currentKey || key || "C";
      var activeKeyAccs = getKeyAccidentals(effectiveKey);
      if (!voiceMeasureAccidentals[currentVoice]) {
        voiceMeasureAccidentals[currentVoice] = {};
      }
      var activeMeasureAccs = voiceMeasureAccidentals[currentVoice];

      var musicLineStartBar = voiceBarIndex[currentVoice];
      var tickInBar = 0;
      var sawZ = false;

      var match;
      tokenRe.lastIndex = 0;
      while ((match = tokenRe.exec(raw)) !== null) {
        if (match[1]) {
          sawZ = false;
          chords.push({
            voice: currentVoice,
            barIndex: voiceBarIndex[currentVoice],
            tickInBar: tickInBar,
            name: match[1]
          });
        } else if (match[2]) {
          var restType = match[2];
          if (restType === "Z") {
            var count = parseInt(match[3] || "1", 10);
            for (var zi = 0; zi < count; zi++) {
              recordBarMeter(voiceBarIndex[currentVoice] + zi, currentVoice, voiceMeter[currentVoice]);
            }
            voiceBarIndex[currentVoice] += count;
            tickInBar = 0;
            sawZ = true;
          } else {
            var rDur = parseInt(match[3] || "1", 10);
            tickInBar += rDur;
            sawZ = false;
          }
        } else if (match[4]) {
          sawZ = false;
          var chordStr = match[4];
          var cDur = parseInt(match[5] || "1", 10);
          var tiedNext = match[6] === "-";
          var chordNoteRe = /([_^=]*[A-Ga-g][,']*)(\d*)/g;
          var cMatch;
          while ((cMatch = chordNoteRe.exec(chordStr)) !== null) {
            if (!cMatch[1]) { continue; }
            var noteParts = cMatch[1].match(/^([_^=]*)([A-Ga-g])([,']*)$/);
            if (noteParts) {
              var pitch = abcNoteToMidi(noteParts[1], noteParts[2], noteParts[3], activeKeyAccs, activeMeasureAccs);
              var nDur = cMatch[2] ? parseInt(cMatch[2], 10) : cDur;
              rawNotes.push({
                id: nextId++,
                voice: currentVoice,
                pitch: pitch,
                barIndex: voiceBarIndex[currentVoice],
                tickInBar: tickInBar,
                durationTicks: nDur,
                tiedNext: tiedNext,
                lyric: ''
              });
            }
          }
          tickInBar += cDur;
        } else if (match[7]) {
          sawZ = false;
          var noteStr = match[7];
          var nDur = parseInt(match[8] || "1", 10);
          var tiedNext = match[9] === "-";

          var noteParts = noteStr.match(/^([_^=]*)([A-Ga-g])([,']*)$/);
          if (noteParts) {
            var oct = (noteParts[2] === noteParts[2].toLowerCase()) ? 5 : 4;
            if (noteParts[3]) {
              for (var oi = 0; oi < noteParts[3].length; oi++) {
                if (noteParts[3].charAt(oi) === "'") oct++;
                else if (noteParts[3].charAt(oi) === ",") oct--;
              }
            }
            var upperLetter = noteParts[2].toUpperCase();
            var carry = voiceTieCarry[currentVoice];
            var pitch;
            if (!noteParts[1] && carry && carry.letter === upperLetter && carry.octave === oct) {
              pitch = carry.pitch;
            } else {
              pitch = abcNoteToMidi(noteParts[1], noteParts[2], noteParts[3], activeKeyAccs, activeMeasureAccs);
            }
            if (tiedNext) {
              voiceTieCarry[currentVoice] = { letter: upperLetter, octave: oct, pitch: pitch };
            } else {
              voiceTieCarry[currentVoice] = null;
            }

            rawNotes.push({
              id: nextId++,
              voice: currentVoice,
              pitch: pitch,
              barIndex: voiceBarIndex[currentVoice],
              tickInBar: tickInBar,
              durationTicks: nDur,
              tiedNext: tiedNext,
              lyric: ''
            });
          }
          tickInBar += nDur;
        } else if (match[10]) {
          if (sawZ) {
            sawZ = false;
          } else {
            recordBarMeter(voiceBarIndex[currentVoice], currentVoice, voiceMeter[currentVoice]);
            voiceBarIndex[currentVoice] += 1;
          }
          tickInBar = 0;
          voiceMeasureAccidentals[currentVoice] = {};
          activeMeasureAccs = voiceMeasureAccidentals[currentVoice];
        } else if (match[11]) {
          currentKey = match[11].trim();
          voiceKey[currentVoice] = currentKey;
          activeKeyAccs = getKeyAccidentals(currentKey);
          voiceMeasureAccidentals[currentVoice] = {};
          activeMeasureAccs = voiceMeasureAccidentals[currentVoice];
        } else if (match[12]) {
          voiceMeter[currentVoice] = parseMeterSpec(match[12], unitLength, voiceMeter[currentVoice]);
        }
      }

      lastMusicVoice = currentVoice;
      lastMusicBars = { start: musicLineStartBar, end: voiceBarIndex[currentVoice] };
    }

    var layoutRef = { ticksPerBar: ticksPerBar, meterNum: meterNum, meterDen: meterDen, barMeters: barMeters };
    var barStartCache = {};
    function startOfBar(b) {
      if (barStartCache[b] === undefined) { barStartCache[b] = barStartTick(layoutRef, b); }
      return barStartCache[b];
    }

    rawNotes.sort(function (a, b) {
      if (a.voice !== b.voice) { return a.voice.localeCompare(b.voice); }
      var aTick = startOfBar(a.barIndex) + a.tickInBar;
      var bTick = startOfBar(b.barIndex) + b.tickInBar;
      if (aTick !== bTick) { return aTick - bTick; }
      return a.pitch - b.pitch;
    });

    var notes = [];
    for (var i = 0; i < rawNotes.length; i++) {
      var rn = rawNotes[i];
      var absTick = startOfBar(rn.barIndex) + rn.tickInBar;
      
      if (notes.length > 0) {
        var prev = notes[notes.length - 1];
        if (prev.voice === rn.voice && prev.pitch === rn.pitch && prev._tiedNext && (prev.startTick + prev.durationTicks === absTick)) {
          prev.durationTicks += rn.durationTicks;
          prev._tiedNext = rn.tiedNext;
          if (!prev.lyric && rn.lyric) { prev.lyric = rn.lyric; }
          continue;
        }
      }

      notes.push({
        id: rn.id,
        voice: rn.voice,
        pitch: rn.pitch,
        startTick: absTick,
        durationTicks: rn.durationTicks,
        lyric: rn.lyric || '',
        _tiedNext: rn.tiedNext
      });
    }

    for (var k = 0; k < notes.length; k++) {
      delete notes[k]._tiedNext;
      if (HARMONY_LINE.test(notes[k].voice)) { notes[k].voice = 'Harmony'; }
    }
    // The Harmony lane is written as a line per stacked note (Harmony, Harmony2, ...): in the roll it is one voice.
    voices = voices.map(function (v) { return HARMONY_LINE.test(v) ? 'Harmony' : v; })
      .filter(function (v, i, all) { return all.indexOf(v) === i; });
    // Two lane notes at the same pitch and time are one note sung (the longer kept): left as two, deleting the one on
    // top seemed to do nothing.
    var laneAt = {};
    notes = notes.filter(function (n) {
      if (n.voice !== 'Harmony') { return true; }
      var at = n.startTick + ':' + n.pitch;
      var have = laneAt[at];
      if (!have) { laneAt[at] = n; return true; }
      have.durationTicks = Math.max(have.durationTicks, n.durationTicks);
      return false;
    });

    if (voices.indexOf("Vocal") === -1) { voices.push("Vocal"); }
    if (voices.indexOf("Ins") === -1) { voices.push("Ins"); }

    return {
      headers: headers,
      key: key,
      bpm: bpm,
      meterNum: meterNum,
      meterDen: meterDen,
      meter: meterNum + "/" + meterDen,
      ticksPerBar: ticksPerBar,
      barMeters: barMeters,
      unitLength: unitLength,
      voices: voices,
      sections: sections,
      chords: chords,
      notes: notes
    };
  }

  /* ---------------------------------------------------- ABC Serializer */
  var HARMONY_LINE = /^Harmony\d*$/;

  /* The Harmony lane's notes, a line each wherever they are stacked: the first line takes each note it can (one that
     starts after its last ends, the highest of notes starting together), the next the rest, and so on.  A line of a
     score holds one note at a time, so a note held under moving ones keeps its length.  { note id: 'Harmony' or
     'Harmony2' ... } and how many lines. */
  function harmonyLines(notes) {
    var lane = notes.filter(function (n) { return n.voice === 'Harmony'; }).sort(function (a, b) {
      return a.startTick - b.startTick || b.pitch - a.pitch;
    });
    var ends = [], lineOf = {};
    lane.forEach(function (n) {
      var line = 0;
      while (line < ends.length && ends[line] > n.startTick) { line++; }
      ends[line] = n.startTick + n.durationTicks;
      lineOf[n.id] = line ? 'Harmony' + (line + 1) : 'Harmony';
    });
    return { lineOf: lineOf, count: ends.length };
  }

  /* `bars`: how many bars to write, for the start of a score; left out, as far as anything goes, and four at least. */
  function serializeToAbc(model, bars) {
    var lines = [];
    var ticksPerBar = model.ticksPerBar || 16;
    var key = model.key || "C";

    var keyLine = null;
    for (var h = 0; h < model.headers.length; h++) {
      if (/^K:/.test(model.headers[h])) {
        keyLine = model.headers[h];
      } else {
        lines.push(model.headers[h]);
      }
    }

    // A roll started empty has no header: without these, nobody else reads its tempo, or how long its notes are.
    [['X', '1'], ['T', ''], ['M', (model.meterNum || 4) + '/' + (model.meterDen || 4)], ['L', '1/' + (model.unitLength || 16)], ['Q', '1/4=' + (model.bpm || 120)]].forEach(function (field, at) {
      if (!model.headers.some(function (x) { return x.charAt(0) === field[0] && x.charAt(1) === ':'; })) { lines.splice(Math.min(at, lines.length), 0, field[0] + ':' + field[1]); }
    });
    if (!model.headers.some(function (x) { return /^V:\s*Vocal\b/.test(x); })) {
      lines.push('V: Vocal clef=treble name="Vocal Melody" snm="Vocal"');
    }
    if (!model.headers.some(function (x) { return /^V:\s*Ins\b/.test(x); })) {
      lines.push('V: Ins clef=treble name="Ins Melody" snm="Inst."');
    }
    lines.push(keyLine || ('K:' + key));

    var maxBar = 3;
    for (var n = 0; n < model.notes.length; n++) {
      var note = model.notes[n];
      var endBar = tickToBarInfo(model, note.startTick + note.durationTicks - 1).bar;
      if (endBar > maxBar) { maxBar = endBar; }
    }
    for (var c = 0; c < model.chords.length; c++) {
      if (model.chords[c].barIndex > maxBar) { maxBar = model.chords[c].barIndex; }
    }
    for (var s = 0; s < model.sections.length; s++) {
      if (model.sections[s].barIndex > maxBar) { maxBar = model.sections[s].barIndex; }
    }
    if (bars) { maxBar = bars - 1; }

    var voiceList = (model.voices && model.voices.length > 0) ? model.voices.slice() : ['Vocal', 'Ins'];
    if (voiceList.indexOf('Vocal') === -1) { voiceList.unshift('Vocal'); }
    if (voiceList.indexOf('Ins') === -1) { voiceList.push('Ins'); }
    for (var nIdx = 0; nIdx < model.notes.length; nIdx++) {
      var nVoice = model.notes[nIdx].voice || 'Vocal';
      if (voiceList.indexOf(nVoice) === -1) {
        voiceList.push(nVoice);
      }
    }
    // The Harmony lane goes last, a line per stacked note, and not at all once it has no notes.
    var harmony = harmonyLines(model.notes);
    voiceList = voiceList.filter(function (v) { return !HARMONY_LINE.test(v); });
    for (var hl = 0; hl < harmony.count; hl++) { voiceList.push(hl ? 'Harmony' + (hl + 1) : 'Harmony'); }

    var barSegments = {};
    for (var vIdx = 0; vIdx < voiceList.length; vIdx++) {
      var vName = voiceList[vIdx];
      barSegments[vName] = {};
      for (var b = 0; b <= maxBar; b++) {
        barSegments[vName][b] = [];
      }
    }

    // A chord symbol is written in front of a note or a rest, so it can only be kept where one starts.  A
    // score has them elsewhere too: at a tie (c8-"G"c8 is one note here, and the chord falls inside it) and
    // part-way through a silence (z8"G"z8 is one gap).  So a note is cut, and tied, where a chord of its
    // voice falls inside it, and a rest is written in pieces around its chords.  Without this the second
    // chord of such a bar was dropped whenever the score was written out.
    var chordTicks = {};
    for (var ct = 0; ct < model.chords.length; ct++) {
      var chordHere = model.chords[ct];
      var chordVoice = chordHere.voice || 'Vocal';
      if (!chordTicks[chordVoice]) { chordTicks[chordVoice] = {}; }
      if (!chordTicks[chordVoice][chordHere.barIndex]) { chordTicks[chordVoice][chordHere.barIndex] = []; }
      chordTicks[chordVoice][chordHere.barIndex].push(chordHere.tickInBar);
    }
    function restWithChords(from, to, chordsAt) {
      var cuts = Object.keys(chordsAt).map(Number).filter(function (t) { return t > from && t < to; })
        .sort(function (a, b) { return a - b; });
      cuts.push(to);
      var text = "", at = from;
      for (var c = 0; c < cuts.length; c++) {
        if (chordsAt[at]) { text += '"' + chordsAt[at] + '"'; }
        text += 'z' + (cuts[c] - at > 1 ? cuts[c] - at : "");
        at = cuts[c];
      }
      return text;
    }

    for (var m = 0; m < model.notes.length; m++) {
      var curNote = model.notes[m];
      if (curNote.voice === 'Harmony') { curNote = Object.assign({}, curNote, { voice: harmony.lineOf[curNote.id] }); }
      var remDur = curNote.durationTicks;
      var curTick = curNote.startTick;

      while (remDur > 0) {
        var bInfo = tickToBarInfo(model, curTick);
        var bIndex = bInfo.bar;
        var tInBar = bInfo.tickInBar;
        var spaceInBar = bInfo.barLen - tInBar;
        var segDur = Math.min(remDur, spaceInBar);
        var inBar = (chordTicks[curNote.voice] && chordTicks[curNote.voice][bIndex]) || [];
        for (var cut = 0; cut < inBar.length; cut++) {
          if (inBar[cut] > tInBar && inBar[cut] < tInBar + segDur) { segDur = inBar[cut] - tInBar; }
        }
        var isTied = remDur > segDur;

        if (!barSegments[curNote.voice]) { barSegments[curNote.voice] = {}; }
        if (!barSegments[curNote.voice][bIndex]) { barSegments[curNote.voice][bIndex] = []; }

        barSegments[curNote.voice][bIndex].push({
          tickInBar: tInBar,
          durationTicks: segDur,
          pitch: curNote.pitch,
          tied: isTied,
          lyric: (curTick === curNote.startTick) ? (curNote.lyric || '') : (curNote.lyric ? '_' : '')
        });

        remDur -= segDur;
        curTick += segDur;
      }
    }

    var sortedSections = model.sections.slice().sort(function (a, b) { return a.barIndex - b.barIndex; })
      .filter(function (sec, i, all) { return !all[i + 1] || all[i + 1].barIndex !== sec.barIndex; });       // one name to a bar: two wrote it twice
    if (sortedSections.length === 0) {
      // Nobody has named a section: a tune to sing is a verse, as the words' first section is.
      sortedSections.push({ barIndex: 0, text: model.notes.some(function (n) { return n.voice === 'Vocal'; }) ? "% verse" : "% intro" });
    } else if (sortedSections[0].barIndex > 0) {
      sortedSections.unshift({ barIndex: 0, text: "% intro" });
    }

    var sectionIntervals = [];
    for (var si = 0; si < sortedSections.length; si++) {
      var secItem = sortedSections[si];
      var nextStart = (si + 1 < sortedSections.length) ? sortedSections[si + 1].barIndex : (maxBar + 1);
      sectionIntervals.push({
        text: secItem.text,
        startBar: secItem.barIndex,
        endBar: Math.max(secItem.barIndex + 1, nextStart)
      });
    }

    var keyAccs = getKeyAccidentals(key);
    var defaultMeterKey = (model.meterNum || 4) + "/" + (model.meterDen || 4);
    var voiceActiveMeter = {};
    for (var av = 0; av < voiceList.length; av++) {
      voiceActiveMeter[voiceList[av]] = defaultMeterKey;
    }

    for (var intIdx = 0; intIdx < sectionIntervals.length; intIdx++) {
      var sec = sectionIntervals[intIdx];
      lines.push(sec.text);

      // Interleave voices in up-to-4-bar systems, splitting on meter changes so each system has one meter.
      var secEnd = Math.min(sec.endBar, maxBar + 1);
      var sysStart = sec.startBar;
      while (sysStart < secEnd) {
        var firstM = barMeterAt(model, sysStart);
        var sysMeterKey = firstM.num + "/" + firstM.den;
        var sysEnd = sysStart + 1;
        while (sysEnd < Math.min(sysStart + 4, secEnd)) {
          var nextM = barMeterAt(model, sysEnd);
          if ((nextM.num + "/" + nextM.den) !== sysMeterKey) { break; }
          sysEnd++;
        }
        var sysBars = sysEnd - sysStart;

        for (var vi = 0; vi < voiceList.length; vi++) {
          var voiceName = voiceList[vi];
          lines.push('V: ' + voiceName);
          if (voiceActiveMeter[voiceName] !== sysMeterKey) {
            lines.push('M:' + sysMeterKey);
            voiceActiveMeter[voiceName] = sysMeterKey;
          }

          // Non-vocal voice completely silent across this system (no notes, no chords): write Z4| / Z2| / Z|.
          if (voiceName !== "Vocal") {
            var anySound = false;
            for (var chk = sysStart; chk < sysEnd; chk++) {
              if ((barSegments[voiceName] && barSegments[voiceName][chk] && barSegments[voiceName][chk].length > 0) ||
                  model.chords.some(function (ch) { return ch.barIndex === chk && ch.voice === voiceName; })) {
                anySound = true;
                break;
              }
            }
            if (!anySound) {
              lines.push('Z' + (sysBars > 1 ? String(sysBars) : '') + '|');
              continue;
            }
          }

          var barBuffer = [];
          var lyricBarBuffer = [];

          for (var barNum = sysStart; barNum < sysEnd; barNum++) {
            var curBarLen = barLengthAt(model, barNum);
            var segs = (barSegments[voiceName] && barSegments[voiceName][barNum]) ? barSegments[voiceName][barNum] : [];
            segs.sort(function (a, b) { return a.tickInBar - b.tickInBar; });

            var barChords = model.chords.filter(function (ch) {
              return ch.barIndex === barNum && (ch.voice === voiceName || (!ch.voice && voiceName === "Vocal"));
            });
            var chordMap = {};
            for (var ci = 0; ci < barChords.length; ci++) {
              chordMap[barChords[ci].tickInBar] = barChords[ci].name;
            }

            var curBarTick = 0;
            var barStr = "";
            // Each letter's active accidental in this bar, starting from the key signature, so in-key notes carry no
            // needless sign and altered ones are put back.  Readers differ on whether a sign holds in its own octave
            // or in them all, so a note goes without one only where every reading gives it the same pitch.
            var barState = {}, octaveState = {};
            var spell = function (pitch) {
              var raw = midiToAbcNote(pitch, key);
              var sign = /^[_^=]/.test(raw) ? raw.charAt(0) : "";
              var body = sign ? raw.slice(1) : raw;
              var letter = body.charAt(0).toUpperCase();
              var target = sign === "^" ? 1 : (sign === "_" ? -1 : 0);
              var inKey = keyAccs[letter] || 0;
              var anywhere = barState[letter] !== undefined ? barState[letter] : inKey;
              var here = octaveState[body] !== undefined ? octaveState[body] : inKey;
              if (anywhere === target && here === target) {
                return body;
              }
              barState[letter] = octaveState[body] = target;
              return (target === 1 ? "^" : (target === -1 ? "_" : "=")) + body;
            };

            if (segs.length === 0) {
              barStr += restWithChords(0, curBarLen, chordMap);
            } else {
              var byTick = {};
              for (var segIdx = 0; segIdx < segs.length; segIdx++) {
                var s = segs[segIdx];
                if (!byTick[s.tickInBar]) { byTick[s.tickInBar] = []; }
                byTick[s.tickInBar].push(s);
              }
              var sortedTicks = Object.keys(byTick).map(Number).sort(function (a, b) { return a - b; });

              for (var ti = 0; ti < sortedTicks.length; ti++) {
                var tVal = sortedTicks[ti];
                var group = byTick[tVal];
                if (tVal > curBarTick) {
                  barStr += restWithChords(curBarTick, tVal, chordMap);
                  curBarTick = tVal;
                }
                if (chordMap[curBarTick]) {
                  barStr += '"' + chordMap[curBarTick] + '"';
                }
                // A line of the score holds one note (or one chord) at a time: notes that start together are a
                // chord, as long as the longest of them, and one that is still sounding when the next starts is
                // cut there.  Laid end to end instead, the bar ran past its length and every later bar moved.
                var nextTick = ti + 1 < sortedTicks.length ? sortedTicks[ti + 1] : curBarLen;
                var longest = Math.max.apply(null, group.map(function (g) { return g.durationTicks; }));
                var dur = Math.max(1, Math.min(longest, nextTick - tVal));
                var dStr = dur > 1 ? String(dur) : "";
                var tStr = group.some(function (g) { return g.tied && g.durationTicks === dur; }) ? "-" : "";
                if (group.length === 1) {
                  var nStr = spell(group[0].pitch);
                  barStr += nStr + dStr + tStr;
                } else {
                  group.sort(function (a, b) { return a.pitch - b.pitch; });
                  var chordPitches = group.map(function (g) { return spell(g.pitch); }).join("");
                  barStr += "[" + chordPitches + "]" + dStr + tStr;
                }
                curBarTick += dur;
              }
              if (curBarTick < curBarLen) {
                barStr += restWithChords(curBarTick, curBarLen, chordMap);
              }
            }

            barBuffer.push(barStr);

            if (voiceName === "Vocal") {
              // One syllable to a note or a chord, as the score reads them: a harmony note stacked on the tune
              // takes no word of its own (written per note, each one moved every later word a note along).  Of
              // the notes that start together, a word beats a hold, and the lowest note's word is taken.
              var barLyricTokens = [];
              var lyricTicks = {};
              for (var si = 0; si < segs.length; si++) {
                var segItem = segs[si];
                var have = lyricTicks[segItem.tickInBar];
                var rank = function (x) { return !x ? 0 : (x.lyric === '_' ? 1 : 2); };
                if (!have || rank(segItem) > rank(have) || (rank(segItem) === rank(have) && segItem.pitch < have.pitch)) {
                  lyricTicks[segItem.tickInBar] = segItem;
                }
              }
              Object.keys(lyricTicks).map(Number).sort(function (a, b) { return a - b; }).forEach(function (tk) {
                barLyricTokens.push(lyricTicks[tk].lyric ? lyricTicks[tk].lyric : "*");
              });
              while (barLyricTokens.length > 0 && barLyricTokens[barLyricTokens.length - 1] === "*") {
                barLyricTokens.pop();
              }
              lyricBarBuffer.push(barLyricTokens.join(" "));
            }
          }

          lines.push(barBuffer.join("|") + "|");
          if (voiceName === "Vocal") {
            var hasAnyLyrics = lyricBarBuffer.some(function (bTxt) { return bTxt.length > 0; });
            if (hasAnyLyrics) {
              lines.push("w: " + lyricBarBuffer.join(" | ") + " |");
            }
          }
        }
        sysStart = sysEnd;
      }
    }

    return lines.join("\n") + "\n";
  }

  /* ---------------------------------------------------- PianoRoll Controller */
  var LAYERS = ['Vocal', 'Ins', 'Harmony', 'Chords'];
  var icon = function (inside) {
    return '<svg viewBox="0 0 24 24" width="13" height="13" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' + inside + '</svg>';
  };
  var LAYER_ICONS = {
    shown: icon('<path d="M2 12s4-7 10-7 10 7 10 7-4 7-10 7S2 12 2 12z"/><circle cx="12" cy="12" r="3"/>'),
    hidden: icon('<path d="M2 12s4-7 10-7 10 7 10 7-4 7-10 7S2 12 2 12z"/><path d="M4 20L20 4"/>'),
    heard: icon('<path d="M4 9v6h4l5 4V5L8 9z"/><path d="M17 9a4 4 0 0 1 0 6"/>'),
    muted: icon('<path d="M4 9v6h4l5 4V5L8 9z"/><path d="M17 9l5 6M22 9l-5 6"/>')
  };

  /* Where a section's singing starts.  Its first words are often sung just before its bar line, as a pickup: notes in
     the bar before it that follow a beat's rest and run on into it are its own, if there are two or more: a lone one
     is as often a stray from the band, as transcribed (aligner._pickup_before). */
  function pickupBefore(notes, tick, ticksPerBar, perSixteenth) {
    function rest(i) { return (notes[i].startTick - notes[i - 1].startTick - notes[i - 1].durationTicks) * perSixteenth; }
    var first = notes.findIndex(function (n) { return n.startTick >= tick; }), from = first;
    if (first < 1 || (notes[first].startTick - tick) * perSixteenth > 2) { return tick; }
    while (from > 0 && notes[from - 1].startTick >= tick - ticksPerBar && rest(from) < 4) { from--; }
    return from < first - 1 && (from === 0 || rest(from) >= 4) ? notes[from].startTick : tick;
  }

  var PianoRoll = {
    model: null,
    currentVoice: "Vocal",
    layer: 'All',
    hidden: {},
    muted: {},
    selectedChords: [],       // the ticks the selected chords start at
    keyboardOn: false,
    keyboardBase: 60,         // the C the computer keyboard starts from
    heldKeys: {},             // the pitch each key held down is playing
    sounding: {},             // the notes being played by hand: their tone, and the tick they began on
    recording: null,          // {voice, from, notes, begunAt} while Record is on
    midi: null,               // {access, pedal, ringing, names} while MIDI keyboards are listened to
    snapTo: 16,           // a sixteenth, as Snap says it

    /* Snap in the score's own steps: half the scores YuE2 writes count in thirty-seconds. */
    snapStep: function () {
      return Math.max(1, Math.round(((this.model && this.model.unitLength) || 16) / this.snapTo));
    },

    tickWidth: TICK_WIDTH,
    rowHeight: ROW_HEIGHT,
    selectedNoteId: null,
    selectedNoteIds: [],
    metronomeEnabled: true,
    chordsEnabled: true,
    splitChannels: false,
    followPlayhead: true,
    isPlaying: false,
    playheadTick: 0,
    playTimer: null,
    playStartTime: 0,
    playStartTick: 0,
    listeners: [],
    initialized: false,

    ensureToolbar: function () {
      if (typeof document === 'undefined') { return; }
      var self = this;

      // Ensure selection buttons exist in toolbar
      var selectAllBtn = document.getElementById('roll-select-all');
      var selectRightBtn = document.getElementById('roll-select-right');
      if (!selectAllBtn) {
        var snapEl = document.querySelector('.roll-snap');
        if (snapEl && snapEl.parentNode) {
          var selGroup = document.createElement('div');
          selGroup.className = 'roll-select';
          selGroup.innerHTML =
            '<button id="roll-select-all" class="ghost compact" title="' + t('Select everything in the layer (Ctrl+A)') + '">' + t('Select All') + '</button>' +
            '<button id="roll-select-right" class="ghost compact" title="' + t('Select everything in the layer from the playhead on (Ctrl+Shift+A or Alt+A)') + '">' + t('From Cursor ▶') + '</button>';
          snapEl.parentNode.insertBefore(selGroup, snapEl);
          selectAllBtn = document.getElementById('roll-select-all');
          selectRightBtn = document.getElementById('roll-select-right');
        }
      }

      if (selectAllBtn && !selectAllBtn._bound) {
        selectAllBtn._bound = true;
        selectAllBtn.addEventListener('click', function () { self.selectAll(); });
      }
      if (selectRightBtn && !selectRightBtn._bound) {
        selectRightBtn._bound = true;
        selectRightBtn.addEventListener('click', function () { self.selectRightOfPlayhead(); });
      }

      // Copy and Paste, after the select buttons, on a page from before them too
      if (selectRightBtn && !document.getElementById('roll-copy')) {
        var copyBtn = document.createElement('button');
        copyBtn.id = 'roll-copy';
        copyBtn.className = 'ghost compact';
        copyBtn.title = t('Copy the selected notes and their chords (Ctrl+C). Ctrl+X cuts them, Ctrl+D repeats them straight after');
        copyBtn.textContent = t('Copy');
        copyBtn.addEventListener('click', function () { self.copySelectedNotes(); });
        var pasteBtn = document.createElement('button');
        pasteBtn.id = 'roll-paste';
        pasteBtn.className = 'ghost compact';
        pasteBtn.title = t('Paste what was copied from the bar the playhead is in, over what is there (Ctrl+V)');
        pasteBtn.textContent = t('Paste');
        pasteBtn.addEventListener('click', function () { self.pasteNotes(); });
        selectRightBtn.parentNode.appendChild(copyBtn);
        selectRightBtn.parentNode.appendChild(pasteBtn);
        this.updateCopyVisual();
      }

      this.paintLayers();

      // Record beside Play, and the computer keyboard beside the sound it plays with
      var play = document.getElementById('roll-play'), sound = document.querySelector('.roll-sound');
      if (play && !document.getElementById('roll-record')) {
        var record = document.createElement('button');
        record.id = 'roll-record';
        record.className = 'ghost compact';
        record.addEventListener('click', function () { self.toggleRecord(); record.blur(); });
        play.parentNode.insertBefore(record, play.nextSibling);
        // Both keep the room of the longest thing they say, so that the ones after them stay where they are
        record.dataset.says = [t('● Count-in'), t('● Record Ins'), t('● Record Harmony'), t('● Record Vocal')].join('\n');
        play.dataset.says = [t('⏸ Pause'), t('▶ Play')].join('\n');
      }
      if (sound && !document.getElementById('roll-keyboard')) {
        var keys = document.createElement('button');
        keys.id = 'roll-keyboard';
        keys.className = 'ghost compact';
        keys.textContent = t('Keyboard');
        keys.addEventListener('click', function () { self.toggleKeyboard(); keys.blur(); });
        sound.appendChild(keys);
        if (navigator.requestMIDIAccess) {          // not in Safari, nor at an address that is neither this computer's nor https
          var midi = document.createElement('button');
          midi.id = 'roll-midi';
          midi.className = 'ghost compact';
          midi.textContent = t('MIDI');             // no longer, or the toolbar takes one more row from the grid
          midi.addEventListener('click', function () { self.toggleMidi(); midi.blur(); });
          sound.appendChild(midi);
        }
        // A list just chosen from would take the next letters for itself.
        sound.parentNode.addEventListener('change', function (e) { if (e.target.tagName === 'SELECT') { e.target.blur(); } });
        window.addEventListener('keyup', function (e) { self.releaseKey(e.code); }, true);
        window.addEventListener('blur', function () { self.releaseAll(); });
      }
      this.paintHands();

      // Update zoom button tooltips
      var zOut = document.getElementById('roll-zoom-out');
      if (zOut) { zOut.title = t('Zoom out (− or _)'); }
      var zIn = document.getElementById('roll-zoom-in');
      if (zIn) { zIn.title = t('Zoom in (+ or =)'); }
      var zFit = document.getElementById('roll-zoom-fit');
      if (zFit) { zFit.title = t('Scroll to notes (F or 0)'); }

      var followBtn = document.getElementById('roll-follow');
      if (followBtn && !followBtn._bound) {
        followBtn._bound = true;
        followBtn.addEventListener('click', function () { self.toggleFollow(); });
      }

      // Update hint bar
      var hintBar = document.querySelector('.roll-hint-bar span');
      if (hintBar && hintBar.textContent.indexOf('Follow') === -1) {
        hintBar.textContent = t('Click: add note • Drag: move note • Edge: resize • Marquee select • V: voice • +/−: zoom • L: lyric • C: click • H: chords • Follow: auto-scroll • Right-click or Del: delete • Shift+Up/Down: semitone • Ctrl+Up/Down: octave • Right-click above the grid: name a chord or section • Left/Right: step bar • Space: play');
      }
    },

    init: function () {
      if (this.initialized) { return; }
      this.initialized = true;

      var self = this;
      this.ensureToolbar();

      // Ghost checkbox (optional backwards compatibility)
      var ghostCheck = document.getElementById('roll-ghost');
      if (ghostCheck) {
        ghostCheck.addEventListener('change', function () {
          self.ghostOther = ghostCheck.checked;
          self.renderNotes();
        });
      }

      // Snap dropdown
      var snapSel = document.getElementById('roll-snap-val');
      if (snapSel) {
        snapSel.addEventListener('change', function () {
          self.snapTo = parseInt(snapSel.value, 10);
          self.drawTicks = 0;
        });
      }

      // Sound / Instrument dropdown
      var soundSel = document.getElementById('roll-sound-val');
      if (soundSel) {
        soundSel.value = currentInstrument;
        soundSel.addEventListener('change', function () {
          self.setInstrument(soundSel.value);
        });
      }

      // Transport Rewind / Prev / Play / Next / Metronome
      var rewindBtn = document.getElementById('roll-rewind');
      if (rewindBtn) {
        rewindBtn.addEventListener('click', function () { self.rewindToStart(); });
      }
      var prevBtn = document.getElementById('roll-prev');
      if (prevBtn) {
        prevBtn.addEventListener('click', function () { self.stepPrev(); });
      }
      var playBtn = document.getElementById('roll-play');
      if (playBtn) {
        playBtn.addEventListener('click', function () { self.togglePlay(); });
      }
      var nextBtn = document.getElementById('roll-next');
      if (nextBtn) {
        nextBtn.addEventListener('click', function () { self.stepNext(); });
      }
      var metroBtn = document.getElementById('roll-metronome');
      if (metroBtn) {
        metroBtn.addEventListener('click', function () { self.toggleMetronome(); });
      }
      var chordsBtn = document.getElementById('roll-chords');
      if (chordsBtn) {
        chordsBtn.addEventListener('click', function () { self.toggleChords(); });
      }
      // Play with: the take's audio, or the recording a cover came from, plays along with the roll from the same
      // point, so a song you do not know can be heard against its notes.  Remembered in this browser.
      var alongSel = document.getElementById('roll-along');
      if (alongSel) {
        try { self.alongMode = localStorage.getItem('yeufonic.roll.along') || 'none'; } catch (err) { self.alongMode = 'none'; }
        alongSel.value = self.alongMode;
        if (alongSel.value !== self.alongMode) { self.alongMode = 'none'; alongSel.value = 'none'; }
        alongSel.addEventListener('change', function () {
          self.alongMode = alongSel.value;
          self._along = null;
          try { localStorage.setItem('yeufonic.roll.along', self.alongMode); } catch (err) { /* private mode */ }
          self.updateSplitVisual();
          self._applyStereoSplit();
          if (self.isPlaying) { self.play(); }   // picks it up, or lets it go, from where the cursor is
        });
        // The page offers only what the take has (no recording for a song from a prompt).
        if (typeof window.paintRollAlong === 'function') { window.paintRollAlong(); }
      }
      var splitBtn = document.getElementById('roll-split');
      if (splitBtn) {
        try { self.splitChannels = localStorage.getItem('yeufonic.roll.split') === '1'; } catch (err) { self.splitChannels = false; }
        splitBtn.addEventListener('click', function () { self.toggleSplitChannels(); });
        self.updateSplitVisual();
      }

      // Zoom controls
      var zoomIn = document.getElementById('roll-zoom-in');
      var zoomOut = document.getElementById('roll-zoom-out');
      var zoomFit = document.getElementById('roll-zoom-fit');
      if (zoomIn) {
        zoomIn.addEventListener('click', function () { self.zoomIn(); });
      }
      if (zoomOut) {
        zoomOut.addEventListener('click', function () { self.zoomOut(); });
      }
      if (zoomFit) {
        zoomFit.addEventListener('click', function () { self.scrollToNotes(); });
      }

      // Mouse wheel zoom (Ctrl + wheel or Alt + wheel on grid) and auto-scroll disengage on deliberate horizontal scroll
      var gridScroll = document.getElementById('roll-grid-scroll');
      if (gridScroll) {
        gridScroll.addEventListener('wheel', function (e) {
          if (e.ctrlKey || e.altKey || e.metaKey) {
            e.preventDefault();
            if (e.deltaY < 0) {
              self.zoomIn(2);
            } else if (e.deltaY > 0) {
              self.zoomOut(2);
            }
          } else if ((Math.abs(e.deltaX) > 15 || (e.shiftKey && Math.abs(e.deltaY) > 15)) && (self.isPlaying || self._following)) {
            // User manually scrolled horizontally away from playhead during playback
            self.setFollow(false);
          }
        }, { passive: false });
      }

      // Show / Hide ABC text split toggle
      var toggleTextBtn = document.getElementById('roll-toggle-text');
      if (toggleTextBtn) {
        toggleTextBtn.addEventListener('click', function () {
          var modalBox = document.querySelector('.modal-box.score');
          if (modalBox) {
            modalBox.classList.toggle('show-split');
            toggleTextBtn.textContent = modalBox.classList.contains('show-split') ? t('Hide ABC') : t('Show ABC');
          }
        });
      }

      // Match lyrics split control (auto-picks recording/take/melody; menu allows choosing explicitly or reverting)
      var matchTakeBtn = document.getElementById('roll-match-take');
      if (matchTakeBtn) {
        matchTakeBtn.addEventListener('click', function () {
          if (typeof global.rollMatchToTake === 'function') { global.rollMatchToTake(matchTakeBtn); }
        });
      }
      var matchLyricsBtn = document.getElementById('roll-match-lyrics');
      var matchMenuBtn = document.getElementById('roll-match-menu-btn');
      var matchMenu = document.getElementById('roll-match-menu');
      var matchSplit = document.getElementById('roll-match-split');
      function closeMatchMenu() {
        if (matchMenu) { matchMenu.classList.add('hidden'); }
        if (matchMenuBtn) { matchMenuBtn.setAttribute('aria-expanded', 'false'); }
      }
      if (matchLyricsBtn) {
        matchLyricsBtn.addEventListener('click', function () {
          closeMatchMenu();
          if (typeof global.rollMatchLyrics === 'function' && global.rollMatchLyrics(matchLyricsBtn)) { return; }
          if (typeof global.rollMatchToRecording === 'function' && global.rollMatchToRecording(matchLyricsBtn)) { return; }
          self.matchSongLyrics();
        });
      }
      if (matchMenuBtn && matchMenu) {
        matchMenuBtn.addEventListener('click', function (e) {
          e.stopPropagation();
          if (matchLyricsBtn && matchLyricsBtn.disabled) { return; }
          var willOpen = matchMenu.classList.contains('hidden');
          matchMenu.classList.toggle('hidden', !willOpen);
          matchMenuBtn.setAttribute('aria-expanded', willOpen ? 'true' : 'false');
        });
        matchMenu.addEventListener('click', function (e) {
          var opt = e.target.closest('.roll-match-opt');
          if (!opt) { return; }
          e.stopPropagation();
          var mode = opt.dataset.match;
          closeMatchMenu();
          if (typeof global.rollMatchBy === 'function') {
            global.rollMatchBy(mode, matchLyricsBtn);
          } else if (mode === 'melody') {
            self.matchSongLyrics();
          }
        });
        document.addEventListener('click', function (e) {
          if (matchMenu.classList.contains('hidden')) { return; }
          if (matchSplit && matchSplit.contains(e.target)) { return; }
          closeMatchMenu();
        });
        document.addEventListener('keydown', function (e) {
          if (e.key === 'Escape' && !matchMenu.classList.contains('hidden')) {
            closeMatchMenu();
          }
        });
      }

      // Fill gaps and compact gaps buttons
      var fillGapsBtn = document.getElementById('roll-fill-gaps');
      if (fillGapsBtn) {
        fillGapsBtn.addEventListener('click', function () {
          self.fillGapsFromChords();
        });
      }
      var continueBtn = document.getElementById('roll-continue');
      if (continueBtn) { continueBtn.addEventListener('click', function () { if (global.rollContinue) { global.rollContinue(); } }); }
      var compactGapsBtn = document.getElementById('roll-compact-gaps');
      if (compactGapsBtn) {
        compactGapsBtn.addEventListener('click', function () {
          self.compactEmptyBars();
        });
      }

      // Synchronized scrolling
      var gridScroll = document.getElementById('roll-grid-scroll');
      var keysEl = document.getElementById('roll-keys');
      var timelineHeader = document.getElementById('roll-timeline-header');
      var lyricsFooter = document.getElementById('roll-lyrics-footer');
      if (gridScroll) {
        gridScroll.addEventListener('scroll', function () {
          if (keysEl) { keysEl.scrollTop = gridScroll.scrollTop; }
          if (timelineHeader) { timelineHeader.scrollLeft = gridScroll.scrollLeft; }
          if (lyricsFooter) { lyricsFooter.scrollLeft = gridScroll.scrollLeft; }
        });
      }

      // Grid interactions: note click, move, resize, add
      this.bindGridEvents();
      this.bindHeaderEvents();
    },

    /* The layers: what is worked on, All of them or one.  With one, clicks, boxes, Select All and Copy take that layer
       alone and the others stay in sight, faded.  The chords are a layer too: each is a name in the score, drawn as the
       notes it is played with, and picked, moved, copied and deleted whole. */
    paintLayers: function () {
      var bar = typeof document === 'undefined' ? null : document.querySelector('.roll-voices');
      if (!bar) { return; }
      var self = this;
      var names = { Vocal: t('Vocal'), Ins: t('Ins'), Harmony: t('Harmony'), Chords: t('Chords') };
      var about = {
        Vocal: t('Work on the sung tune alone. New notes go here'),
        Ins: t('Work on the instrument alone. New notes go here'),
        Harmony: t('Work on the harmony, sung by the take\'s own voice, alone. New notes go here'),
        Chords: t('Work on the chords alone: each is picked, moved, copied and deleted whole')
      };
      var html = '<span class="roll-label">' + t('Layer:') + '</span>' +
        '<button type="button" class="chip compact' + (this.layer === 'All' ? ' active' : '') + '" data-layer="All" title="' +
        escapeHtml(t('Work on every layer at once. New notes go in the layer of the note last clicked')) + '">' + t('All') + '</button>';
      LAYERS.forEach(function (name) {
        var off = Boolean(self.hidden[name]), mute = self.isMuted(name);
        // With All, the layer a new note goes in wears its colour without being filled.
        var draws = self.layer === 'All' && self.currentVoice === name;
        html += '<span class="roll-layer roll-layer-' + name.toLowerCase() + (self.layer === name ? ' active' : '') + (draws ? ' draws' : '') +
          (off ? ' off' : '') + '">' +
          '<button type="button" id="roll-voice-' + name.toLowerCase() + '" data-layer="' + name + '" title="' + escapeHtml(about[name]) + '">' + names[name] + '</button>' +
          '<button type="button" class="roll-layer-set' + (off ? ' is-off' : '') + '" data-hide="' + name + '" aria-pressed="' + off + '" title="' +
          escapeHtml(off ? t('Show this layer') : t('Hide this layer')) + '">' + LAYER_ICONS[off ? 'hidden' : 'shown'] + '</button>' +
          '<button type="button" class="roll-layer-set' + (mute ? ' is-off' : '') + '" data-mute="' + name + '" aria-pressed="' + mute + '" title="' +
          escapeHtml(mute ? t('Play this layer') : t('Mute this layer')) + '">' + LAYER_ICONS[mute ? 'muted' : 'heard'] + '</button></span>';
      });
      html += '<select id="roll-move-to" class="compact-select" title="' + escapeHtml(t('Move the selected notes to another layer')) + '">' +
        '<option value="">' + t('Move to…') + '</option>' +
        ['Vocal', 'Ins', 'Harmony'].map(function (name) { return '<option value="' + name + '">' + names[name] + '</option>'; }).join('') + '</select>';
      bar.innerHTML = html;
      if (!bar._bound) {
        bar._bound = true;
        bar.addEventListener('click', function (event) {
          var button = event.target.closest('button');
          if (!button) { return; }
          if (button.dataset.layer) { self.setLayer(button.dataset.layer); }
          else if (button.dataset.hide) { self.toggleHidden(button.dataset.hide); }
          else if (button.dataset.mute) { self.toggleMuted(button.dataset.mute); }
          button.blur();       // or the next Space would press it again rather than play
        });
        bar.addEventListener('change', function (event) {
          if (event.target.id !== 'roll-move-to' || !event.target.value) { return; }
          self.moveSelectionTo(event.target.value);
          self.paintLayers();
        });
      }
      this.updateCopyVisual();
      this.paintHands();
    },

    setLayer: function (name) {
      this.layer = name;
      if (name !== 'All') { this.hidden[name] = false; }
      if (name !== 'All' && name !== 'Chords') { this.currentVoice = name; }
      this.dropUnreachable();
      this.paintLayers();
      this.renderNotes();
      this.updateSelectionVisuals();
      this.showLayer();
    },

    toggleHidden: function (name) {
      this.hidden[name] = !this.hidden[name];
      if (this.hidden[name] && this.layer === name) { this.layer = 'All'; }
      this.dropUnreachable();
      this.paintLayers();
      this.renderNotes();
      this.updateSelectionVisuals();
    },

    isMuted: function (name) { return name === 'Chords' ? !this.chordsEnabled : Boolean(this.muted[name]); },

    toggleMuted: function (name) {
      if (name === 'Chords') { this.toggleChords(); return; }      // the same thing as Chords beside Play
      this.muted[name] = !this.muted[name];
      this.paintLayers();
    },

    /* A note that can be clicked, boxed and copied as things stand. */
    inReach: function (note) {
      return !this.hidden[note.voice] && (this.layer === 'All' || this.layer === note.voice);
    },

    dropUnreachable: function () {
      var self = this;
      this.selectedNoteIds = ((this.model && this.model.notes) || []).filter(function (n) { return self.isNoteSelected(n.id) && self.inReach(n); })
        .map(function (n) { return n.id; });
      this.selectedNoteId = this.selectedNoteIds.length ? this.selectedNoteIds[0] : null;
      if (this.layer !== 'Chords') { this.selectedChords = []; }
    },

    /* Scrolls to the layer chosen when most of it is out of view: the chords are played well below the tune. */
    showLayer: function () {
      var scroll = typeof document === 'undefined' ? null : document.getElementById('roll-grid-scroll');
      if (!scroll || this.layer === 'All') { return; }
      var row = this.rowHeight;
      var tops = this.layerPitches().map(function (p) { return (MAX_PITCH - p) * row; });
      var seen = tops.filter(function (top) { return top >= scroll.scrollTop && top + row <= scroll.scrollTop + scroll.clientHeight; });
      if (seen.length < tops.length / 2) { this.scrollToNotes(); }
    },

    layerPitches: function () {
      var self = this;
      if (!this.model) { return []; }
      if (this.layer === 'Chords') {
        return [].concat.apply([], chordBlocks(this.model).map(function (b) { return b.pitches; }));
      }
      return this.model.notes.filter(function (n) { return self.inReach(n); }).map(function (n) { return n.pitch; });
    },

    /* The selected notes into another layer.  Choosing a layer never does this by itself. */
    moveSelectionTo: function (voiceName) {
      var self = this, moved = false;
      if (!this.model || !this.hasSelection()) { return false; }
      this.model.notes.forEach(function (n) {
        if (self.isNoteSelected(n.id) && n.voice !== voiceName) { n.voice = voiceName; moved = true; }
      });
      if (!moved) { return false; }
      var lead = this.findNote(this.selectedNoteId);
      if (lead) { playTone(lead.pitch, 0.2, voiceName); }
      this.hidden[voiceName] = false;
      this.dropUnreachable();
      this.commitEdit();
      return true;
    },

    /* The layer new notes go in. */
    setVoice: function (voiceName, convertSelected) {
      this.currentVoice = voiceName || 'Vocal';
      if (convertSelected) { this.moveSelectionTo(this.currentVoice); }
      this.paintLayers();
    },

    /* V: the selected notes to the other of Vocal and Ins; with none selected, new notes go there instead. */
    toggleVoice: function () {
      var self = this;
      var nextVoice = (this.currentVoice === 'Vocal') ? 'Ins' : 'Vocal';
      var picked = this.model ? this.model.notes.filter(function (n) { return self.isNoteSelected(n.id); }) : [];
      if (!picked.length) {
        if (this.layer === 'All') { this.setVoice(nextVoice, false); } else { this.setLayer(nextVoice); }
        return;
      }
      if (picked.every(function (n) { return n.voice === 'Ins'; })) { nextVoice = 'Vocal'; }
      else if (picked.every(function (n) { return n.voice !== 'Ins'; })) { nextVoice = 'Ins'; }
      if (this.layer === 'All') { this.setVoice(nextVoice, true); } else { this.moveSelectionTo(nextVoice); }
    },

    setInstrument: function (inst) {
      currentInstrument = inst || 'acoustic_grand_piano';
      var select = document.getElementById('roll-sound-val');
      if (select && select.value !== currentInstrument) {
        select.value = currentInstrument;
      }
      if (currentInstrument !== 'synth' && this.model) {
        preloadSamplesForNotes(getAllModelPitches(this.model), currentInstrument);
        this.loadKeyboard();
      }
      this.ensureSounds();
    },

    /* An instrument's sounds, under 10 MB, are fetched the first time it is played in the roll, and kept.  Until they are
       here, or with no connection, plain tones are played; the next opening, or choosing it again, tries once more. */
    ensureSounds: function () {
      var self = this, inst = currentInstrument;
      if (typeof document === 'undefined') { return; }
      this.paintSounds();
      if (inst === 'synth' || (soundState[inst] && soundState[inst] !== 'failed')) { return; }
      soundState[inst] = 'asked';
      fetch('/api/soundfonts').then(function (answer) { return answer.json(); }).then(function (have) {
        if (have.installed.indexOf(inst) !== -1) { return null; }
        soundState[inst] = 'coming';
        self.paintSounds();
        return fetch('/api/soundfonts/' + encodeURIComponent(inst) + '/download', { method: 'POST' }).then(function (answer) {
          if (!answer.ok) { throw new Error('the sounds were not fetched'); }
        });
      }).then(function () {
        soundState[inst] = 'here';
        if (self.model && currentInstrument === inst) { preloadSamplesForNotes(getAllModelPitches(self.model), inst); self.loadKeyboard(); }
      }).catch(function () {
        soundState[inst] = 'failed';
      }).then(function () { self.paintSounds(); });
    },

    paintSounds: function () {
      var select = document.getElementById('roll-sound-val');
      if (!select) { return; }
      var note = document.getElementById('roll-sound-note');
      if (!note) {
        note = document.createElement('span');
        note.id = 'roll-sound-note';
        note.className = 'muted small';
        // Up beside the count of lines, which has room: among the tools it came and went with the grid jumping under the pointer.
        var count = document.getElementById('score-count');
        count.parentNode.insertBefore(note, count);
      }
      var state = soundState[currentInstrument];
      note.textContent = state === 'coming' ? t('Getting the sounds…') : state === 'failed' ? t('Plain tones: the sounds could not be fetched') : '';
      note.classList.toggle('hidden', !note.textContent);
    },

    getInstrument: function () {
      return currentInstrument;
    },

    /* `stay`: the view stays where it is, for an Undo: whoever is at work on high notes stays by them. */
    loadAbc: function (abcText, stay) {
      if (this.recording) { this.recording.notes = []; this.stop(); }      // an Undo while recording: what was played belongs to another score
      this.model = parseAbc(abcText);
      if (this.model && currentInstrument !== 'synth') {
        preloadSamplesForNotes(getAllModelPitches(this.model), currentInstrument);
      }
      this.selectedNoteIds = [];
      this.selectedNoteId = null;
      this.selectedChords = [];
      this.paintLayers();         // the layer worked on, and the one new notes go in, stay as they were: an Undo loads too

      // Auto-match song lyrics on load if score has no lyrics embedded yet
      var hasAnyLyrics = this.model.notes.some(function (n) { return n.voice === 'Vocal' && n.lyric; });
      if (!hasAnyLyrics) {
        var songLyrics = '';
        var bigLyricsEl = document.getElementById('lyrics-big');
        var stdLyricsEl = document.getElementById('lyrics');
        if (bigLyricsEl && bigLyricsEl.value && bigLyricsEl.value.trim()) {
          songLyrics = bigLyricsEl.value.trim();
        } else if (stdLyricsEl && stdLyricsEl.value && stdLyricsEl.value.trim()) {
          songLyrics = stdLyricsEl.value.trim();
        }
        if (songLyrics) {
          this.matchSongLyrics(songLyrics, true);
          if (typeof global.rollAutoMatchRecording === 'function') {
            global.rollAutoMatchRecording(songLyrics);
          }
        }
      }

      this.renderAll();
      var self = this;
      if (!stay) { setTimeout(function () { self.scrollToNotes(); }, 50); }
    },

    render: function (abcText) {
      this.init();
      this.stop();
      this.layer = 'All';
      this.hidden = {};
      this.muted = {};
      this.drawTicks = 0;         // a new note is as long as Snap until one is made longer
      if (this.keyboardOn) { this.toggleKeyboard(false); }
      this.loadAbc(abcText);
      var voices = (this.model && this.model.voices) || [];
      this.setVoice(voices.length && voices.indexOf('Vocal') === -1 ? voices[0] : 'Vocal', false);
      this.ensureSounds();
      this.recallMidi();
    },

    renderAll: function () {
      if (!this.model) { return; }
      if (typeof document === 'undefined') { return; }
      this.updateMetadata();
      this.renderKeys();
      this.renderTimeline();
      this.renderGrid();
      this.renderNotes();
      this.renderLyricsFooter();
      this.updatePlayhead();
    },

    updateMetadata: function () {
      var metaEl = document.getElementById('roll-meta');
      if (metaEl && this.model) {
        metaEl.textContent = t('Key {key} • {value} • {bpm} BPM', { key: this.model.key, value: this.model.meter || (this.model.ticksPerBar === 16 ? '4/4' : t('Metre')), bpm: this.model.bpm });
        // The render sings one line from the Vocal lane: notes stacked or overlapping there are not sung as a
        // harmony, so say so once they are there (the score keeps one note or chord at a time).
        var vocal = this.model.notes.filter(function (n) { return n.voice === 'Vocal'; })
          .sort(function (a, b) { return a.startTick - b.startTick; });
        var stacked = false, reach = -1;
        for (var vn = 0; vn < vocal.length && !stacked; vn++) {
          if (vocal[vn].startTick < reach) { stacked = true; }
          reach = Math.max(reach, vocal[vn].startTick + vocal[vn].durationTicks);
        }
        metaEl.classList.toggle('roll-meta-warn', stacked);
        if (stacked) { metaEl.textContent += ' • ' + t('The Vocal lane sings one line: stacked notes are not sung as harmony'); }
        var move = document.getElementById('roll-stacked-move');
        if (!move && stacked && metaEl.parentNode) {
          var self = this;
          move = document.createElement('button');
          move.id = 'roll-stacked-move';
          move.className = 'ghost compact';
          move.textContent = t('Move to Harmony');
          move.title = t('Keep the tune in the Vocal lane and move the notes stacked on it to the Harmony lane, which the take\'s own voice sings');
          move.addEventListener('click', function () { self.moveStackedToHarmony(); });
          metaEl.parentNode.insertBefore(move, metaEl.nextSibling);
        }
        if (move) { move.classList.toggle('hidden', !stacked); }
      }
    },

    /* The Vocal lane sings one line.  Where notes are stacked or overlap there, the one that is the tune stays and the
       others move to the Harmony lane: the one with a word over one without, then the one that started first, then the
       one making the smoother line with the tune's notes either side.  Returns how many moved. */
    moveStackedToHarmony: function () {
      if (!this.model) { return 0; }
      var vocal = this.model.notes.filter(function (n) { return n.voice === 'Vocal'; })
        .sort(function (a, b) { return a.startTick - b.startTick || a.pitch - b.pitch; });
      var sung = function (n) { return n.lyric && n.lyric !== '_' && n.lyric !== '*' ? 1 : 0; };
      var kept = [], moved = 0;
      for (var i = 0; i < vocal.length; i++) {
        var n = vocal[i];
        var last = kept[kept.length - 1];
        if (!last || n.startTick >= last.startTick + last.durationTicks) { kept.push(n); continue; }
        var before = kept[kept.length - 2];
        var stay = last;
        if (sung(n) !== sung(last)) {
          stay = sung(n) ? n : last;
        } else if (n.startTick === last.startTick) {
          // Started together: the one that makes the smoother line with the tune's notes either side.
          var past = Math.max(n.startTick + n.durationTicks, last.startTick + last.durationTicks);
          var after = vocal.filter(function (x) { return x.startTick >= past; })[0];
          var gap = function (x) {
            return (before ? Math.abs(x.pitch - before.pitch) : 0) + (after ? Math.abs(x.pitch - after.pitch) : 0);
          };
          stay = gap(n) < gap(last) ? n : last;
        }
        var go = stay === n ? last : n;
        go.voice = 'Harmony';
        go.lyric = '';
        moved++;
        if (stay === n) { kept[kept.length - 1] = n; }
      }
      if (moved) { this.commitEdit(); }
      return moved;
    },

    renderKeys: function () {
      var keysEl = document.getElementById('roll-keys');
      if (!keysEl) { return; }
      var curKey = (this.model && this.model.key) || 'C';
      if (keysEl.children.length > 0 && keysEl._renderedKey === curKey && keysEl._renderedRowHeight === this.rowHeight) {
        return;
      }
      keysEl._renderedKey = curKey;
      keysEl._renderedRowHeight = this.rowHeight;
      var self = this;
      var html = [];

      for (var p = MAX_PITCH; p >= MIN_PITCH; p--) {
        var semitone = ((p % 12) + 12) % 12;
        var isBlack = BLACK_KEYS[semitone];
        var name = midiToNoteName(p, curKey);
        var isC = semitone === 0;

        html.push(
          '<div class="roll-key ' + (isBlack ? 'black' : 'white') + (isC ? ' c-key' : '') + '" ' +
          'data-pitch="' + p + '" style="height:' + self.rowHeight + 'px; line-height:' + self.rowHeight + 'px">' +
          '<span class="key-label">' + (isC || isBlack ? name : '') + '</span>' +
          '</div>'
        );
      }
      keysEl.innerHTML = html.join('');

      // Key click to audition note
      var keyNodes = keysEl.querySelectorAll('.roll-key');
      Array.prototype.forEach.call(keyNodes, function (node) {
        var pitch = parseInt(node.dataset.pitch, 10);
        node.addEventListener('pointerdown', function () { self.noteOn(pitch); });
        node.addEventListener('pointerup', function () { self.noteOff(pitch); });
        node.addEventListener('pointerleave', function () { self.noteOff(pitch); });
      });
      this.paintLetters();
    },

    /* ------------------------------------------------ Playing by hand */
    /* A note played by hand, on the piano at the left, the computer keyboard or a MIDI one: it sounds until it is let go, and
       while Record is on it goes into the score.  `ago` is how many seconds since the key moved, where that is known. */
    noteOn: function (pitch, ago) {
      if (this.sounding[pitch] || pitch < MIN_PITCH || pitch > MAX_PITCH) { return; }
      if (this.recording && !this.recording.waiting) { this.recording.begun = true; }
      this.sounding[pitch] = { tone: playTone(pitch, 8, this.currentVoice), from: this.recording && this._tickNow ? this._tickNow(ago) : null };
      this.pressPiano(pitch, true);
    },

    noteOff: function (pitch, ago) {
      var note = this.sounding[pitch];
      if (!note) { return; }
      delete this.sounding[pitch];
      endTone(note.tone);
      this.pressPiano(pitch, false);
      if (this.recording && this._tickNow && note.from !== null) { this.writeDown(pitch, note.from, this._tickNow(ago)); }
    },

    pressPiano: function (pitch, down) {
      var key = typeof document === 'undefined' ? null : document.querySelector('#roll-keys [data-pitch="' + pitch + '"]');
      if (key) { key.classList.toggle('pressed', down); }
    },

    releaseKey: function (code) {
      if (this.heldKeys[code] === undefined) { return; }
      var pitch = this.heldKeys[code];
      delete this.heldKeys[code];
      this.noteOff(pitch);
    },

    releaseAll: function () {
      this.heldKeys = {};
      Object.keys(this.sounding).forEach(function (pitch) { this.noteOff(Number(pitch)); }, this);
    },

    /* Every key pressed in the app comes here before any other use of it (windows.js).  True when it was the piano's: with
       the keyboard on, that is every letter, so a slip between notes opens nothing. */
    pressKey: function (e) {
      if (!this.keyboardOn || e.ctrlKey || e.metaKey || e.altKey || e.shiftKey || !this.inFront()) { return false; }
      if (e.code === 'KeyZ' || e.code === 'KeyX') {
        if (!e.repeat) { this.moveKeyboard(e.code === 'KeyZ' ? -12 : 12); }
        return true;
      }
      if (KEY_NOTES[e.code] === undefined) { return /^Key[A-Z]$/.test(e.code); }
      if (!e.repeat && this.heldKeys[e.code] === undefined) {
        this.heldKeys[e.code] = this.keyboardBase + KEY_NOTES[e.code];
        this.noteOn(this.heldKeys[e.code]);
      }
      return true;
    },

    inFront: function () {
      var view = document.getElementById('view-roll');
      return Boolean(view && view.offsetParent) && (!window.WindowManager || window.WindowManager.topmost() === 'score-modal');
    },

    toggleKeyboard: function (on) {
      var self = this;
      this.keyboardOn = on === undefined ? !this.keyboardOn : on;
      this.releaseAll();
      if (this.keyboardOn) {
        // From the C that puts the letters nearest the middle of what is on screen.
        var scroll = document.getElementById('roll-grid-scroll');
        var middle = MAX_PITCH - (scroll.scrollTop + scroll.clientHeight / 2) / this.rowHeight;
        this.keyboardBase = Math.max(MIN_PITCH, Math.min(MAX_PITCH - 17, 12 * Math.round((middle - 8) / 12)));
        if (!keyLetters && navigator.keyboard && navigator.keyboard.getLayoutMap) {
          navigator.keyboard.getLayoutMap().then(function (map) { keyLetters = map; self.paintLetters(); }, function () { /* the usual letters do */ });
        }
      }
      this.paintHands();
      this.moveKeyboard(0);              // after the buttons, which can wrap onto another line and leave the grid less room
    },

    /* Up or down by an octave, kept on the piano and in view. */
    moveKeyboard: function (by) {
      var base = this.keyboardBase + by;
      if (base >= MIN_PITCH && base + 17 <= MAX_PITCH) { this.keyboardBase = base; }
      this.paintLetters();
      this.loadKeyboard();
      var scroll = document.getElementById('roll-grid-scroll');
      if (!this.keyboardOn || !scroll) { return; }
      var top = (MAX_PITCH - this.keyboardBase - 17) * this.rowHeight, bottom = top + 18 * this.rowHeight;
      // In a window too short for them all, the lowest are the ones kept in view.
      if (bottom > scroll.scrollTop + scroll.clientHeight || bottom - top > scroll.clientHeight) { scroll.scrollTop = bottom - scroll.clientHeight; }
      else if (top < scroll.scrollTop) { scroll.scrollTop = top; }
    },

    /* The sounds under the letters, and a MIDI keyboard's middle four octaves, ready before the first is pressed. */
    loadKeyboard: function () {
      var base = this.keyboardBase, wanted = [];
      if (this.keyboardOn) { wanted = Object.keys(KEY_NOTES).map(function (code) { return base + KEY_NOTES[code]; }); }
      if (this.midiKeyboards().length) { for (var pitch = 36; pitch <= 84; pitch++) { wanted.push(pitch); } }
      preloadSamplesForNotes(wanted, currentInstrument);
    },

    paintLetters: function () {
      var piano = typeof document === 'undefined' ? null : document.getElementById('roll-keys');
      if (!piano) { return; }
      Array.prototype.forEach.call(piano.querySelectorAll('.key-letter'), function (old) { old.remove(); });
      if (!this.keyboardOn) { return; }
      Object.keys(KEY_NOTES).forEach(function (code) {
        var key = piano.querySelector('[data-pitch="' + (this.keyboardBase + KEY_NOTES[code]) + '"]');
        if (!key) { return; }
        var letter = document.createElement('span');
        letter.className = 'key-letter';
        letter.textContent = ((keyLetters && keyLetters.get(code)) || { Semicolon: ';', Quote: "'" }[code] || code.slice(3)).toUpperCase();
        key.appendChild(letter);
      }, this);
    },

    /* ------------------------------------------------ A MIDI keyboard */
    /* Plugged into this computer and allowed by the browser, it plays as the piano at the left does.  Chosen once, it is
       listened to each time the roll opens, and one plugged in or switched on later is taken up by itself. */
    midiKeyboards: function () {
      var found = [], keys;
      if (this.midi) {
        this.midi.access.inputs.forEach(function (port) {
          // Linux always lists a loop of its own, which has no keys.
          if (port.state === 'connected' && !/^midi through/i.test(port.name || '')) { found.push(port); }
        });
      }
      // Nor are notes played on the second port many devices have for their knobs and buttons, which their own software uses.
      keys = found.filter(function (port) { return !/\bcontrol$|\bDAW\b/i.test(port.name || ''); });
      return keys.length ? keys : found;
    },

    /* On, or off when one is connected.  With none found yet, pressing looks again. */
    toggleMidi: function () {
      if (!this.midiKeyboards().length) { this.connectMidi(); return; }
      this.dropMidi();
      try { localStorage.removeItem('yeufonic.roll.midi'); } catch (err) { /* private mode */ }
      this.paintHands();
    },

    /* `quiet` when it is not a press of the button that asks. */
    connectMidi: function (quiet) {
      var self = this;
      if (this.midiAsked) { return; }              // the browser's own question is still open
      this.midiAsked = true;
      navigator.requestMIDIAccess().then(function (access) {
        self.midiAsked = false;
        self.dropMidi();
        self.midi = { access: access, pedal: false, ringing: {}, names: '' };
        try { localStorage.setItem('yeufonic.roll.midi', '1'); } catch (err) { /* private mode */ }
        access.onstatechange = function () { self.listenToMidi(); };
        self.listenToMidi(quiet);
        if (!quiet && !self.midiKeyboards().length) {
          window.toast(t('No MIDI keyboard found. Plug it in, switch it on, and close any other music program using it'), 'bad');
        }
      }, function () {
        self.midiAsked = false;
        if (!quiet) { window.toast(t('The browser did not allow a MIDI keyboard. Allow it in the site settings, beside the address, and press the button again'), 'bad'); }
      });
    },

    /* The one used last time, where the browser has already said yes: opening the roll never makes it ask. */
    recallMidi: function () {
      var self = this, chosen = null;
      try { chosen = localStorage.getItem('yeufonic.roll.midi'); } catch (err) { /* private mode */ }
      if (this.midi || !chosen || !navigator.requestMIDIAccess || !navigator.permissions) { return; }
      navigator.permissions.query({ name: 'midi' }).then(function (answer) {
        if (answer.state === 'granted') { self.connectMidi(true); }
      }).catch(function () { /* the button is there */ });
    },

    /* Every keyboard there is, now and each time one comes or goes. */
    listenToMidi: function (quiet) {
      var self = this, found = this.midiKeyboards(), names = found.map(function (port) { return port.name || t('MIDI keyboard'); }).join(', ');
      this.midi.access.inputs.forEach(function (port) {
        if (found.indexOf(port) === -1) {
          if (port.onmidimessage) { port.onmidimessage = null; port.close(); }
        } else if (!port.onmidimessage) { port.onmidimessage = function (e) { self.hearMidi(e); }; }
      });
      if (names !== this.midi.names) {
        this.midi.names = names;
        this.midi.pedal = false;
        this.midi.ringing = {};
        this.releaseAll();                         // one unplugged never says that its keys were let go
        this.loadKeyboard();
        if (names && !quiet) { window.toast(t('Listening to {name}. Play a key', { name: names })); }
      }
      this.paintHands();
    },

    dropMidi: function () {
      if (!this.midi) { return; }
      this.midi.access.onstatechange = null;
      this.midi.access.inputs.forEach(function (port) { port.onmidimessage = null; port.close(); });       // for other programs to use
      this.midi = null;
      this.releaseAll();
    },

    /* One message from a keyboard: a key down, a key up (or down with no force, as many say it), or the sustain pedal, which
       holds the notes let go while it is down. */
    hearMidi: function (e) {
      var midi = this.midi, kind = e.data[0] & 0xf0, key = e.data[1], force = e.data[2];
      if (!midi) { return; }
      // When the key moved, not when the page got round to it.
      var ago = Math.max(0, Math.min(0.5, (performance.now() - e.timeStamp) / 1000)) || 0;
      if (kind === 0x90 && force) {
        if (midi.ringing[key]) { this.noteOff(key, ago); delete midi.ringing[key]; }
        if (this.inFront() && !document.hidden) { this.noteOn(key, ago); }
      } else if (kind === 0x90 || kind === 0x80) {
        if (midi.pedal) { midi.ringing[key] = true; } else { this.noteOff(key, ago); }
      } else if (kind === 0xb0 && key === 64) {
        midi.pedal = force >= 64;
        if (!midi.pedal) {
          Object.keys(midi.ringing).forEach(function (pitch) { this.noteOff(Number(pitch), ago); }, this);
          midi.ringing = {};
        }
      }
    },

    paintHands: function () {
      if (typeof document === 'undefined') { return; }
      var record = document.getElementById('roll-record'), keys = document.getElementById('roll-keyboard');
      var midi = document.getElementById('roll-midi');
      if (midi) {
        var there = Boolean(this.midiKeyboards().length);
        midi.classList.toggle('active', there);
        midi.title = there ? t('Listening to {name}. If no notes come, close any other music program using it. Press to stop listening', { name: this.midi.names })
          : this.midi ? t('Waiting for a MIDI keyboard to be plugged in') : t('Play notes on a MIDI keyboard plugged into this computer');
      }
      if (keys) {
        keys.classList.toggle('active', this.keyboardOn);
        keys.title = this.keyboardOn
          ? t('The computer keyboard plays notes: the letters are on the piano, and Z and X go down and up an octave. Press for its shortcuts back')
          : t('Play notes on the computer keyboard');
      }
      if (record) {
        record.classList.toggle('active', Boolean(this.recording));
        // It says who will have what is played: the singer, or an instrument.
        var into = this.recording ? this.recording.voice : this.currentVoice;
        record.textContent = this.recording && this.recording.waiting ? t('● Count-in')
          : into === 'Ins' ? t('● Record Ins') : into === 'Harmony' ? t('● Record Harmony') : t('● Record Vocal');
        record.disabled = this.layer === 'Chords';
        record.title = this.recording ? t('Stop, and keep what was played') : record.disabled ? t('Chords are added by name: choose another layer to record')
          : into === 'Ins' ? t('Play a part for an instrument, from the playhead on, after a bar of clicks. It takes the place of what Ins has there. Choose another layer for the singer')
          : into === 'Harmony' ? t('Play the harmony, from the playhead on, after a bar of clicks. It takes the place of what Harmony has there')
          : t('Play the tune the singer sings, from the playhead on, after a bar of clicks. It takes the place of the tune that is there. Choose Ins for an instrument');
      }
    },

    /* ------------------------------------------------ Record */
    /* After a bar of clicks the song plays from the playhead, and what is played by hand is written into the layer new notes
       go in.  Stopping, by any button, keeps it. */
    toggleRecord: function () {
      if (this.recording) { this.stop(); return; }
      if (!this.model || this.layer === 'Chords') { return; }
      if (!this.keyboardOn && !this.midiKeyboards().length) { this.toggleKeyboard(true); }
      this.hidden[this.currentVoice] = false;
      this.play({ voice: this.currentVoice, from: this.playheadTick, notes: [], begunAt: {}, waiting: true });
      this.paintLayers();
      this.paintHands();
    },

    /* One note of a recording, moved to the nearest step of Snap.  One begun before the count-in ended is on the first. */
    writeDown: function (pitch, from, to) {
      var snap = this.snapStep(), take = this.recording;
      if (to <= take.from - snap) { return; }
      // Fingers never land quite together: notes begun within a twentieth of a second of each other are one chord.
      var together = 0.05 * (this.model.bpm || 120) / 60 * Math.max(1, Math.round((this.model.unitLength || 16) / 4));
      var chord = take.notes.filter(function (n) { return Math.abs(take.begunAt[n.id] - from) <= together; })[0];
      var start = chord ? chord.startTick : Math.max(take.from, Math.round(from / snap) * snap);
      var end = Math.max(start + snap, Math.round(to / snap) * snap);
      if (take.notes.some(function (n) { return n.pitch === pitch && n.startTick === start; })) { return; }
      var id = this.model.notes.reduce(function (top, n) { return Math.max(top, n.id); }, 0) + 1;
      var note = { id: id, voice: take.voice, pitch: pitch, startTick: start, durationTicks: end - start, lyric: '' };
      take.begunAt[id] = from;
      take.notes.push(note);
      this.model.notes.push(note);
      this.renderNotes();
    },

    /* What was played takes the place of what its layer had from the first note of it to the last, as Paste does, and a note
       held into the next ends there, as the score has it.  One edit, so one Undo. */
    finishRecording: function () {
      this.releaseAll();
      var take = this.recording;
      this.recording = null;
      this._tickNow = null;
      if (take && take.notes.length) {
        var from = Math.min.apply(null, take.notes.map(function (n) { return n.startTick; }));
        var last = Math.max.apply(null, take.notes.map(function (n) { return n.startTick; }));
        var to = Math.max.apply(null, take.notes.map(function (n) { return n.startTick + n.durationTicks; }));
        // The last key let go a touch late does not cost the note that follows it.
        var touch = Math.max(1, Math.round((this.model.unitLength || 16) / 8));
        this.model.notes.forEach(function (n) {
          if (n.voice === take.voice && take.notes.indexOf(n) === -1 && n.startTick > last && n.startTick >= to - touch) { to = Math.min(to, n.startTick); }
        });
        this.model.notes = this.model.notes.filter(function (n) {
          return n.voice !== take.voice || take.notes.indexOf(n) !== -1 || n.startTick < from || n.startTick >= to;
        });
        take.notes.forEach(function (n) {
          var next = Math.min.apply(null, take.notes.map(function (x) { return x.startTick; }).filter(function (tick) { return tick > n.startTick; }));
          n.durationTicks = Math.min(n.durationTicks, Math.min(next, to) - n.startTick);
        });
        this.selectedChords = [];
        this.selectedNoteIds = take.notes.map(function (n) { return n.id; });
        this.selectedNoteId = this.selectedNoteIds[0];
        this.commitEdit();
      }
      this.paintHands();
    },

    renderTimeline: function () {
      var rulerEl = document.getElementById('roll-ruler');
      var chordsEl = document.getElementById('roll-chords-track');
      if (!rulerEl || !chordsEl || !this.model) { return; }

      var totalTicks = this.getTotalTicks();
      var totalBars = tickToBarInfo(this.model, Math.max(0, totalTicks - 1)).bar + 1;
      var self = this;

      // Section markers
      var sectionMap = {};
      for (var s = 0; s < this.model.sections.length; s++) {
        var sec = this.model.sections[s];
        sectionMap[sec.barIndex] = sec.text.replace(/^%\s*/, '');
      }

      var rulerHtml = [];
      var barAcc = 0;
      for (var b = 0; b < totalBars; b++) {
        var bLen = barLengthAt(this.model, b);
        var left = barAcc * self.tickWidth;
        var width = bLen * self.tickWidth;
        var secName = sectionMap[b];

        rulerHtml.push(
          '<div class="roll-bar-marker" style="left:' + left + 'px; width:' + width + 'px">' +
          (secName ? '<span class="roll-sec-badge" data-bar="' + b + '">' + escapeHtml(secName) + '</span>' : '') +
          '<span class="roll-bar-num">' + (b + 1) + '</span>' +
          '</div>'
        );
        barAcc += bLen;
      }
      rulerEl.style.width = (totalTicks * self.tickWidth) + 'px';
      rulerEl.innerHTML = rulerHtml.join('');
      rulerEl.title = t('Click or drag to move the playhead. Right-click or double-click to name a section');

      // Chords lane
      var chordHtml = [];
      var chordBarAcc = 0;
      for (var cb = 0; cb < totalBars; cb++) {
        var cbLen = barLengthAt(this.model, cb);
        var bLeft = chordBarAcc * self.tickWidth;
        var bWidth = cbLen * self.tickWidth;
        chordHtml.push(
          '<div class="roll-chord-slot" data-bar="' + cb + '" style="left:' + bLeft + 'px; width:' + bWidth + 'px"></div>'
        );
        chordBarAcc += cbLen;
      }
      for (var ci = 0; ci < this.model.chords.length; ci++) {
        var ch = this.model.chords[ci];
        var chTick = barStartTick(this.model, ch.barIndex) + (ch.tickInBar || 0);
        var chLeft = chTick * self.tickWidth;
        chordHtml.push(
          '<span class="roll-chord-tag' + (self.selectedChords.indexOf(chTick) !== -1 ? ' selected' : '') + '" data-chord-idx="' + ci +
          '" data-chord-tick="' + chTick + '" style="left:' + chLeft + 'px">' +
          escapeHtml(ch.name) + '</span>'
        );
      }
      chordsEl.style.width = (totalTicks * self.tickWidth) + 'px';
      chordsEl.innerHTML = chordHtml.join('');
      chordsEl.title = t('Click or drag to move the playhead. Right-click or double-click to add or change a chord');
    },

    /* Along the top, in both rows: a click or a drag moves the playhead and opens nothing.  A right-click, or a double one,
       is for typing: a section's name in the first row, a chord's in the second. */
    bindHeaderEvents: function () {
      var header = document.getElementById('roll-timeline-header');
      var scroll = document.getElementById('roll-grid-scroll');
      if (!header || !scroll) { return; }
      var self = this, resume = false;
      var tickAt = function (e) {
        var x = e.clientX - header.getBoundingClientRect().left + header.scrollLeft;
        return Math.max(0, Math.min(self.getTotalTicks() - 1, Math.floor(x / self.tickWidth)));
      };
      var go = function (e) {
        var x = e.clientX - header.getBoundingClientRect().left;
        if (x > header.clientWidth - 24) { scroll.scrollLeft += 24; } else if (x < 24) { scroll.scrollLeft -= 24; }
        header.scrollLeft = scroll.scrollLeft;
        self.playheadTick = tickAt(e);
        self.updatePlayhead();
      };
      var done = function () {
        window.removeEventListener('pointermove', go);
        window.removeEventListener('pointerup', done);
        window.removeEventListener('pointercancel', done);
        if (window.studioAudio) { window.studioAudio.seekTick(self.playheadTick); }
        if (resume) { self.play(); }
      };
      header.addEventListener('pointerdown', function (e) {
        if (e.button !== 0 || !self.model || e.target.closest('.roll-type')) { return; }
        resume = self.isPlaying;
        if (resume) { self.stop(); }
        go(e);
        window.addEventListener('pointermove', go);
        window.addEventListener('pointerup', done);
        window.addEventListener('pointercancel', done);
      });
      var type = function (e) {
        if (!self.model || e.target.closest('.roll-type')) { return; }
        e.preventDefault();
        var spot = tickToBarInfo(self.model, tickAt(e));
        if (!e.target.closest('#roll-chords-track')) { self.typeSection(spot.bar); return; }
        var tag = e.target.closest('.roll-chord-tag');
        var beat = Math.max(1, Math.round(spot.barLen / (spot.meter.num || 4)));
        self.typeChord(tag ? Number(tag.dataset.chordTick) : spot.barStart + Math.floor(spot.tickInBar / beat) * beat);
      };
      header.addEventListener('contextmenu', type);
      header.addEventListener('dblclick', type);
    },

    /* A box to type in, right where the words go.  Enter, or a click anywhere else, keeps what was typed; Escape leaves
       things as they were; Tab keeps it and goes `onward`, to the next place for one. */
    typeHere: function (row, left, width, current, hint, keep, onward) {
      var scroll = document.getElementById('roll-grid-scroll');
      if (scroll) { left = Math.max(scroll.scrollLeft, Math.min(left, scroll.scrollLeft + scroll.clientWidth - width - 2)); }
      var box = document.createElement('input');
      box.type = 'text';
      box.className = 'roll-type';
      box.value = current;
      box.placeholder = hint;
      box.setAttribute('aria-label', hint);
      box.autocomplete = 'off';
      box.spellcheck = false;
      box.style.left = left + 'px';
      box.style.width = width + 'px';
      var over = false;
      var finish = function (kept) {
        if (over) { return; }
        over = true;
        document.removeEventListener('pointerdown', elsewhere, true);
        var typed = box.value.trim();
        box.remove();
        if (kept && typed !== current) { keep(typed); }
      };
      var elsewhere = function (e) { if (e.target !== box) { finish(true); } };
      box.addEventListener('keydown', function (e) {
        e.stopPropagation();        // the roll's keys are letters here, and Escape would close the window
        if (e.key !== 'Enter' && e.key !== 'Escape' && e.key !== 'Tab') { return; }
        e.preventDefault();
        finish(e.key !== 'Escape');
        if (e.key === 'Tab' && onward) { onward(); }
      });
      box.addEventListener('blur', function () { finish(true); });
      document.addEventListener('pointerdown', elsewhere, true);
      row.appendChild(box);
      box.focus({ preventScroll: true });
      box.select();
    },

    typeSection: function (bar) {
      var self = this;
      var here = this.model.sections.filter(function (x) { return x.barIndex === bar; })[0];
      this.typeHere(document.getElementById('roll-ruler'), barStartTick(this.model, bar) * this.tickWidth + 4, 130,
        here ? here.text.replace(/^%\s*/, '') : '', t('Section, e.g. chorus'), function (name) { self.nameSection(bar, name); });
    },

    /* No name takes the section's label away: its bars join the section before. */
    nameSection: function (bar, name) {
      this.model.sections = this.model.sections.filter(function (x) { return x.barIndex !== bar; });
      if (name) { this.model.sections.push({ barIndex: bar, text: '% ' + name }); }
      this.commitEdit();
    },

    typeChord: function (tick) {
      var self = this, model = this.model;
      var here = model.chords.filter(function (ch) { return chordTick(model, ch) === tick; })[0];
      this.typeHere(document.getElementById('roll-chords-track'), tick * this.tickWidth, 92, here ? here.name : '',
        t('Chord, e.g. Am7'), function (name) { self.nameChord(tick, name); }, function () {
          // On to the next chord, or the next bar if that comes first.
          var ahead = chordBlocks(model).map(function (b) { return b.tick; }).filter(function (x) { return x > tick; });
          var next = Math.min.apply(null, ahead.concat(barStartTick(model, tickToBarInfo(model, tick).bar + 1)));
          self.scrollToTick(next);
          self.typeChord(next);
        });
    },

    /* No name takes the chord away. */
    nameChord: function (tick, name) {
      var model = this.model;
      name = name.replace(/"/g, '');       // what a chord's name stands between in the score
      var here = model.chords.filter(function (ch) { return chordTick(model, ch) === tick; });
      if (!name) { model.chords = model.chords.filter(function (ch) { return here.indexOf(ch) === -1; }); }
      else if (here.length) { here.forEach(function (ch) { ch.name = name; }); }
      else { model.chords.push(chordAt(model, tick, name, model.chords.length ? model.chords[0].voice : 'Vocal')); }
      if (name && !chordToMidiPitches(name).length && typeof window !== 'undefined' && window.toast) {
        window.toast(t('{name} is kept as typed, though the roll cannot play it', { name: name }));
      }
      this.commitEdit();
    },

    getTotalTicks: function () {
      if (!this.model) { return 64; }
      var maxBar = 3; // at least 4 bars (0..3)
      for (var n = 0; n < this.model.notes.length; n++) {
        var end = this.model.notes[n].startTick + this.model.notes[n].durationTicks;
        if (end > 0) {
          var endBar = tickToBarInfo(this.model, end - 1).bar;
          if (endBar > maxBar) { maxBar = endBar; }
        }
      }
      for (var c = 0; c < this.model.chords.length; c++) {
        if (this.model.chords[c].barIndex > maxBar) { maxBar = this.model.chords[c].barIndex; }
      }
      if (this.recording) { maxBar = Math.max(maxBar, tickToBarInfo(this.model, this.playheadTick).bar); }
      // Round up to full bar + 2 extra empty bars for breathing room
      return barStartTick(this.model, maxBar + 3);
    },

    renderGrid: function () {
      var gridEl = document.getElementById('roll-grid');
      var linesEl = document.getElementById('roll-grid-lines');
      if (!gridEl || !linesEl || !this.model) { return; }

      var totalTicks = this.getTotalTicks();
      var ticksPerBar = this.model.ticksPerBar || 16;
      var totalWidth = totalTicks * this.tickWidth;
      var totalHeight = NUM_PITCHES * this.rowHeight;
      var self = this;

      gridEl.style.width = totalWidth + 'px';
      gridEl.style.height = totalHeight + 'px';

      var linesHtml = [];
      // Horizontal row backgrounds
      for (var p = MAX_PITCH; p >= MIN_PITCH; p--) {
        var semitone = ((p % 12) + 12) % 12;
        var isBlack = BLACK_KEYS[semitone];
        var top = (MAX_PITCH - p) * self.rowHeight;
        linesHtml.push(
          '<div class="roll-row ' + (isBlack ? 'black-row' : 'white-row') + '" ' +
          'style="top:' + top + 'px; height:' + self.rowHeight + 'px"></div>'
        );
      }

      // Vertical tick / beat / bar lines
      var gridBars = tickToBarInfo(this.model, Math.max(0, totalTicks - 1)).bar + 1;
      var gTick = 0;
      for (var gb = 0; gb < gridBars; gb++) {
        var bm = barMeterAt(this.model, gb);
        var bLenG = bm.ticks;
        var bBeats = bm.num || 4;
        var bBeatTicks = Math.max(1, Math.round(bLenG / bBeats));
        for (var lt = 0; lt < bLenG; lt++) {
          var t = gTick + lt;
          var isBar = (lt === 0);
          var isBeat = (lt % bBeatTicks === 0);
          if (isBar || isBeat || self.tickWidth >= 16) {
            var left = t * self.tickWidth;
            var barNum = gb + 1;
            linesHtml.push(
              '<div class="roll-vline ' + (isBar ? 'bar-line' : (isBeat ? 'beat-line' : 'tick-line')) + '" ' +
              (isBar ? ('data-bar="' + barNum + '" ') : '') +
              'style="left:' + left + 'px">' +
              (isBar ? ('<span class="roll-bar-line-tag">' + barNum + '</span>') : '') +
              '</div>'
            );
          }
        }
        gTick += bLenG;
      }
      linesHtml.push(
        '<div class="roll-vline bar-line" data-bar="' + (gridBars + 1) + '" style="left:' + (totalTicks * self.tickWidth) + 'px"></div>'
      );

      linesEl.innerHTML = linesHtml.join('');
    },

    renderNotes: function () {
      if (typeof document === 'undefined') { return; }
      var notesLayer = document.getElementById('roll-notes-layer');
      if (!notesLayer || !this.model) { return; }
      var self = this;
      var html = [];

      if (!this.hidden.Chords) {
        var apart = this.layer === 'Chords';
        chordBlocks(this.model).forEach(function (block) {
          var picked = self.selectedChords.indexOf(block.tick) !== -1;
          var title = apart ? ' title="' + escapeHtml(t('{name}: drag to move it, right-click to delete it', { name: block.name })) + '"' : '';
          block.pitches.forEach(function (pitch, at) {
            html.push('<div class="roll-note chord' + (apart ? '' : ' ghost') + (picked ? ' selected' : '') + '" data-chord-tick="' + block.tick + '"' + title +
              ' style="left:' + (block.tick * self.tickWidth) + 'px; top:' + ((MAX_PITCH - pitch) * self.rowHeight) + 'px; width:' +
              Math.max(4, (block.end - block.tick) * self.tickWidth - 2) + 'px; height:' + (self.rowHeight - 2) + 'px">' +
              '<span class="roll-note-title">' + (at ? '' : escapeHtml(block.name)) + '</span></div>');
          });
        });
      }

      for (var i = 0; i < this.model.notes.length; i++) {
        var note = this.model.notes[i];
        if (this.hidden[note.voice]) { continue; }
        var left = note.startTick * self.tickWidth;
        var top = (MAX_PITCH - note.pitch) * self.rowHeight;
        var width = Math.max(4, note.durationTicks * self.tickWidth - 2);
        var height = self.rowHeight - 2;
        var isSelected = self.isNoteSelected(note.id);
        var noteName = midiToNoteName(note.pitch, self.model && self.model.key);
        var lyricText = (note.voice === 'Vocal' && note.lyric) ? note.lyric.trim() : '';

        var label = '';
        if (lyricText && width > 16) {
          if (width > 48) {
            label = noteName + ' • ' + lyricText;
          } else {
            label = lyricText;
          }
        } else if (width > 22) {
          label = noteName;
        }

        var voiceClass = (note.voice === 'Ins') ? 'ins' : (note.voice === 'Harmony' ? 'harmony' : 'vocal');
        var voiceLabel = (note.voice === 'Ins') ? t('Instrument') : (note.voice === 'Harmony' ? t('Harmony') : t('Vocal'));
        var selClass = (isSelected ? 'selected' : '') + (self.inReach(note) ? '' : ' ghost');
        var lyrClass = lyricText ? ' has-lyric' : '';
        var noteTitle = t('{voiceLabel} Note ({noteName}) • Press V to flip voice', { voiceLabel: voiceLabel, noteName: noteName });

        html.push(
          '<div class="roll-note ' + voiceClass + ' ' + selClass + lyrClass + '" ' +
          'data-note-id="' + note.id + '" ' +
          'title="' + escapeHtml(noteTitle) + '" ' +
          'style="left:' + left + 'px; top:' + top + 'px; width:' + width + 'px; height:' + height + 'px">' +
          '<span class="roll-note-title">' + label + '</span>' +
          '<div class="roll-note-resize"></div>' +
          '</div>'
        );
      }

      notesLayer.innerHTML = html.join('');

      // Bidirectional hover from vocal notes to footer lyric items
      var vocalNoteEls = notesLayer.querySelectorAll('.roll-note.vocal');
      Array.prototype.forEach.call(vocalNoteEls, function (vel) {
        var vid = vel.dataset.noteId;
        vel.addEventListener('pointerenter', function () {
          var lTag = document.querySelector('.roll-lyric-item[data-note-id="' + vid + '"]');
          if (lTag) { lTag.classList.add('highlight-from-note'); }
        });
        vel.addEventListener('pointerleave', function () {
          var lTag = document.querySelector('.roll-lyric-item[data-note-id="' + vid + '"]');
          if (lTag) { lTag.classList.remove('highlight-from-note'); }
        });
      });
    },

    /* While the take plays with the roll, the strip has its words where they are heard, not where the notes have them: a
       singer does not keep to the score.  Stopped, it has the notes' own again, to be edited. */
    paintSung: function () {
      var footer = typeof document === 'undefined' ? null : document.getElementById('roll-lyrics-footer');
      if (!footer) { return; }
      var words = this.isPlaying && this._sungMap && window.rollSungWords ? window.rollSungWords() : null;
      if (!this._sung && !(words && words.length)) { return; }
      var label = document.querySelector('.roll-lyrics-corner-label');
      var strip = document.getElementById('roll-sung-items');
      this._sung = words && words.length ? words : null;
      this._sungNow = -1;
      footer.classList.toggle('as-sung', Boolean(this._sung));
      if (label) { label.textContent = this._sung ? t('Words as sung') : t('Lyrics'); }
      if (!this._sung) { if (strip) { strip.innerHTML = ''; } return; }
      if (!strip) {
        strip = document.createElement('div');
        strip.id = 'roll-sung-items';
        strip.className = 'roll-lyrics-items';
        document.getElementById('roll-lyrics-strip').appendChild(strip);
      }
      strip.innerHTML = this._sung.map(function (w) { return '<span class="roll-sung-item">' + escapeHtml(String(w[2]).trim()) + '</span>'; }).join('');
      // Each where it is heard; one with no room there is moved along a little.
      var toTick = this._sungMap, width = this.tickWidth, free = 0;
      var wide = Array.prototype.map.call(strip.children, function (el) { return el.offsetWidth; });
      this._sungAt = this._sung.map(function (w, i) {
        var at = Math.max(0, toTick(w[0]) * width), left = Math.max(at, Math.min(free, at + 24));
        free = left + wide[i] + 2;
        strip.children[i].style.left = left + 'px';
        return { left: left, width: wide[i] };
      });
    },

    /* The word being sung at this moment of the take, lit, with the ball over it. */
    lightSung: function (seconds) {
      var words = this._sung, now = -1;
      for (var i = 0; i < words.length && words[i][0] <= seconds; i++) { now = i; }
      if (now >= 0 && seconds > words[now][1] + 0.25) { now = -1; }
      var strip = document.getElementById('roll-sung-items'), ball = document.getElementById('roll-dancing-ball');
      if (now !== this._sungNow) {
        if (strip.children[this._sungNow]) { strip.children[this._sungNow].classList.remove('illuminated'); }
        if (strip.children[now]) { strip.children[now].classList.add('illuminated'); }
        this._sungNow = now;
      }
      if (!ball) { return; }
      ball.classList.toggle('hidden', now < 0);
      if (now < 0) { return; }
      var through = Math.min(1, (seconds - words[now][0]) / Math.max(0.1, words[now][1] - words[now][0])), at = this._sungAt[now];
      ball.style.transform = 'translate3d(' + (at.left + through * Math.max(0, at.width - 14)) + 'px, ' + (6 - Math.sin(through * Math.PI) * 6) + 'px, 0)';
    },

    renderLyricsFooter: function () {
      if (typeof document === 'undefined') { return; }
      var footerEl = document.getElementById('roll-lyrics-footer');
      var stripEl = document.getElementById('roll-lyrics-strip');
      var itemsEl = document.getElementById('roll-lyrics-items');
      if (!footerEl || !stripEl || !itemsEl || !this.model) { return; }

      var totalTicks = this.getTotalTicks();
      var totalWidth = totalTicks * this.tickWidth;
      stripEl.style.width = totalWidth + 'px';

      var vocalNotes = this.model.notes.filter(function (n) { return n.voice === 'Vocal'; });
      vocalNotes.sort(function (a, b) { return a.startTick - b.startTick; });

      var self = this;
      var html = [];

      var totalBars = tickToBarInfo(this.model, Math.max(0, totalTicks - 1)).bar + 1;
      var lyrBarAcc = 0;
      for (var b = 0; b < totalBars; b++) {
        var bLeft = lyrBarAcc * self.tickWidth;
        html.push(
          '<div class="roll-lyric-bar-marker" style="left:' + bLeft + 'px" data-bar="' + (b + 1) + '">' +
          '<span class="roll-lyric-bar-num">' + (b + 1) + '</span>' +
          '</div>'
        );
        lyrBarAcc += barLengthAt(this.model, b);
      }

      for (var vi = 0; vi < vocalNotes.length; vi++) {
        var vNote = vocalNotes[vi];
        var vnLeft = vNote.startTick * self.tickWidth;
        var vnWidth = Math.max(18, vNote.durationTicks * self.tickWidth - 2);
        var hasLyr = Boolean(vNote.lyric && vNote.lyric.trim());
        var rawText = hasLyr ? vNote.lyric.trim() : '';
        var lyrText = hasLyr ? escapeHtml(rawText) : '+';
        var emptyClass = hasLyr ? '' : ' empty';
        var titleAttr = hasLyr
          ? (t('Lyric: "{rawText}" ({midiToNoteName}) • Click to edit', { rawText: escapeHtml(rawText), midiToNoteName: midiToNoteName(vNote.pitch, self.model && self.model.key) }))
          : (t('Add lyric for {midiToNoteName} • Click to edit', { midiToNoteName: midiToNoteName(vNote.pitch, self.model && self.model.key) }));

        var itemWidth = Math.max(22, vnWidth);
        var maxW = Math.max(76, itemWidth + 24);

        html.push(
          '<span class="roll-lyric-item' + emptyClass + '" data-note-id="' + vNote.id + '" ' +
          'data-start-tick="' + vNote.startTick + '" ' +
          'data-end-tick="' + (vNote.startTick + vNote.durationTicks) + '" ' +
          'style="left:' + vnLeft + 'px; min-width:' + itemWidth + 'px; max-width:' + maxW + 'px" ' +
          'title="' + titleAttr + '">' +
          lyrText + '</span>'
        );
      }

      itemsEl.innerHTML = html.join('');
      this.paintSung();

      // Click lyric item to edit; click empty footer space to seek
      footerEl.onclick = function (e) {
        var item = e.target.closest('.roll-lyric-item');
        if (item) {
          var nId = parseInt(item.dataset.noteId, 10);
          self.editLyricForNote(nId);
          return;
        }
        var rect = footerEl.getBoundingClientRect();
        var clickX = e.clientX - rect.left + footerEl.scrollLeft;
        var clickedTick = Math.max(0, Math.floor(clickX / self.tickWidth));
        self.seekTick(clickedTick);
      };

      // Hover highlighting between lyric items and grid notes
      var itemNodes = itemsEl.querySelectorAll('.roll-lyric-item');
      Array.prototype.forEach.call(itemNodes, function (tn) {
        var tnId = tn.dataset.noteId;
        tn.addEventListener('pointerenter', function () {
          var noteEl = document.querySelector('.roll-note[data-note-id="' + tnId + '"]');
          if (noteEl) { noteEl.classList.add('highlight-from-lyric'); }
        });
        tn.addEventListener('pointerleave', function () {
          var noteEl = document.querySelector('.roll-note[data-note-id="' + tnId + '"]');
          if (noteEl) { noteEl.classList.remove('highlight-from-lyric'); }
        });
      });

      // Synchronize scroll position
      var gridScroll = document.getElementById('roll-grid-scroll');
      if (gridScroll) {
        footerEl.scrollLeft = gridScroll.scrollLeft;
      }
    },

    /* ------------------------------------------------ Selection Helpers */
    /* Notes or chords: only ever one kind, since chords are picked in their own layer alone. */
    hasSelection: function () {
      return Boolean((this.selectedNoteIds && this.selectedNoteIds.length > 0) || this.selectedChords.length);
    },

    selectChords: function (ticks) {
      this.selectedChords = ticks.filter(function (tick, at) { return ticks.indexOf(tick) === at; });
      this.selectedNoteIds = [];
      this.selectedNoteId = null;
      this.updateSelectionVisuals();
    },

    isNoteSelected: function (id) {
      if (this.selectedNoteIds && this.selectedNoteIds.length > 0) {
        return this.selectedNoteIds.indexOf(id) !== -1;
      }
      return this.selectedNoteId === id;
    },

    selectNote: function (id, addToSelection) {
      if (!this.selectedNoteIds) { this.selectedNoteIds = []; }
      if (addToSelection) {
        if (this.selectedNoteIds.indexOf(id) === -1) {
          this.selectedNoteIds.push(id);
        }
      } else {
        this.selectedNoteIds = [id];
      }
      this.selectedNoteId = this.selectedNoteIds.length > 0 ? this.selectedNoteIds[0] : null;
      this.updateSelectionVisuals();
    },

    deselectNote: function (id) {
      if (!this.selectedNoteIds) { return; }
      var idx = this.selectedNoteIds.indexOf(id);
      if (idx !== -1) {
        this.selectedNoteIds.splice(idx, 1);
      }
      this.selectedNoteId = this.selectedNoteIds.length > 0 ? this.selectedNoteIds[0] : null;
      this.updateSelectionVisuals();
    },

    clearSelection: function () {
      this.selectedChords = [];
      this.selectedNoteIds = [];
      this.selectedNoteId = null;
      this.updateSelectionVisuals();
    },

    selectAll: function () {
      this.selectFromTick(0);
    },

    selectFromTick: function (fromTick) {
      if (!this.model) { return; }
      fromTick = (fromTick !== undefined && fromTick !== null) ? fromTick : (this.playheadTick || 0);
      if (this.layer === 'Chords') {
        this.selectChords(chordBlocks(this.model).map(function (b) { return b.tick; }).filter(function (tick) { return tick >= fromTick; }));
        return;
      }
      var ids = [];
      for (var i = 0; i < this.model.notes.length; i++) {
        if (this.model.notes[i].startTick >= fromTick && this.inReach(this.model.notes[i])) {
          ids.push(this.model.notes[i].id);
        }
      }
      this.selectedNoteIds = ids;
      this.selectedNoteId = ids.length > 0 ? ids[0] : null;
      this.updateSelectionVisuals();
    },

    selectRightOfPlayhead: function () {
      this.selectFromTick(this.playheadTick || 0);
    },

    selectNotesInBox: function (boxL, boxT, boxW, boxH, addToSelection) {
      if (!this.model) { return []; }
      var self = this;
      if (this.layer === 'Chords') {
        var ticks = addToSelection ? this.selectedChords.slice() : [];
        chordBlocks(this.model).forEach(function (b) {
          var over = b.tick * self.tickWidth < boxL + boxW && b.end * self.tickWidth - 2 > boxL;
          if (over && b.pitches.some(function (p) {
            var top = (MAX_PITCH - p) * self.rowHeight;
            return top < boxT + boxH && top + self.rowHeight - 2 > boxT;
          })) { ticks.push(b.tick); }
        });
        this.selectChords(ticks);
        return ticks;
      }
      var newSel = addToSelection ? (this.selectedNoteIds || []).slice() : [];
      for (var j = 0; j < this.model.notes.length; j++) {
        var note = this.model.notes[j];
        if (!this.inReach(note)) { continue; }
        var nLeft = note.startTick * this.tickWidth;
        var nWidth = Math.max(4, note.durationTicks * this.tickWidth - 2);
        var nRight = nLeft + nWidth;
        var nTop = (MAX_PITCH - note.pitch) * this.rowHeight;
        var nBottom = nTop + (this.rowHeight - 2);

        if (nLeft < (boxL + boxW) && nRight > boxL && nTop < (boxT + boxH) && nBottom > boxT) {
          if (newSel.indexOf(note.id) === -1) {
            newSel.push(note.id);
          }
        }
      }
      this.selectedNoteIds = newSel;
      this.selectedNoteId = newSel.length > 0 ? newSel[0] : null;
      return newSel;
    },

    moveSelectedNotes: function (deltaTicks, deltaPitch) {
      if (!this.model || !this.hasSelection()) { return; }
      deltaTicks = deltaTicks || 0;
      deltaPitch = deltaPitch || 0;

      var selected = [];
      var minStart = Infinity;
      var minPitch = Infinity;
      var maxPitch = -Infinity;

      for (var i = 0; i < this.model.notes.length; i++) {
        var n = this.model.notes[i];
        if (this.isNoteSelected(n.id)) {
          selected.push(n);
          if (n.startTick < minStart) { minStart = n.startTick; }
          if (n.pitch < minPitch) { minPitch = n.pitch; }
          if (n.pitch > maxPitch) { maxPitch = n.pitch; }
        }
      }
      if (selected.length === 0) { return; }

      var clampedDTicks = Math.max(-minStart, deltaTicks);
      var clampedDPitch = Math.max(MIN_PITCH - minPitch, Math.min(MAX_PITCH - maxPitch, deltaPitch));

      for (var j = 0; j < selected.length; j++) {
        selected[j].startTick += clampedDTicks;
        selected[j].pitch += clampedDPitch;
      }
      this.commitEdit();
    },

    /* Up or down by so many semitones, all together: near the top or bottom they stay put rather than squash up. */
    transposeSelectedNotes: function (semitones) {
      var self = this;
      if (this.selectedChords.length) {
        if (semitones % 12) { this.moveChords(this.model.chords, this.selectedChords, 0, semitones); this.commitEdit(); }   // an octave is the same chord
        return;
      }
      var picked = this.model ? this.model.notes.filter(function (n) { return self.isNoteSelected(n.id); }) : [];
      var fits = picked.every(function (n) { return n.pitch + semitones >= MIN_PITCH && n.pitch + semitones <= MAX_PITCH; });
      if (!picked.length || !fits) { return; }
      this.moveSelectedNotes(0, semitones);
      var lead = this.findNote(this.selectedNoteId) || picked[0];
      playTone(lead.pitch, 0.2, lead.voice || this.currentVoice);
    },

    /* What is selected keeps its place in the bar: it is kept as its distance from the start of the bar it begins in, and
       Paste puts that bar where the playhead is.  With All layers the chords of the bars it covers come along; in one layer
       only that layer is copied.  A copy outlasts the score, so a phrase can go into another. */
    copySelectedNotes: function () {
      if (!this.model || !this.hasSelection()) { return 0; }
      var self = this, model = this.model;
      var picked = model.notes.filter(function (n) { return self.isNoteSelected(n.id); });
      var blocks = chordBlocks(model).filter(function (b) { return self.selectedChords.indexOf(b.tick) !== -1; });
      if (!picked.length && !blocks.length) { return 0; }
      var starts = picked.map(function (n) { return n.startTick; }).concat(blocks.map(function (b) { return b.tick; }));
      var ends = picked.map(function (n) { return n.startTick + n.durationTicks; }).concat(blocks.map(function (b) { return b.end; }));
      var first = Math.min.apply(null, starts), last = Math.max.apply(null, ends);
      var from = barStartTick(model, tickToBarInfo(model, first).bar);
      var to = barStartTick(model, tickToBarInfo(model, last - 1).bar + 1);
      // A few notes out of a bar are only notes: pasted in another they leave its chord alone.
      var phrase = last - first > barLengthAt(model, tickToBarInfo(model, first).bar) / 2;
      var span = blocks.length ? [first, last] : (this.layer === 'All' && !this.hidden.Chords && phrase ? [from, to] : null);
      var chords = [];
      if (span) {
        chords = model.chords.filter(function (ch) {
          var tick = chordTick(model, ch);
          return blocks.length ? self.selectedChords.indexOf(tick) !== -1 : tick >= from && tick < to;
        }).map(function (ch) { return { voice: ch.voice, name: ch.name, tick: chordTick(model, ch) - from }; });
        // One still held from an earlier bar is written at the start, or it would be another chord that sounds there.
        var held = blocks.length || chords.some(function (ch) { return ch.tick === 0; }) ? null : this.chordHeldAt(from);
        if (held) { chords.unshift({ voice: held.voice, name: held.name, tick: 0 }); }
      }
      this.copied = {
        notes: picked.map(function (n) { return Object.assign({}, n, { startTick: n.startTick - from }); }),
        chords: chords,
        span: chords.length ? [span[0] - from, span[1] - from] : null,
        sections: this.layer === 'All' && phrase && !blocks.length ? this.wholeSections(from, to) : [],
        bars: tickToBarInfo(model, last - 1).bar + 1 - tickToBarInfo(model, first).bar,
        count: picked.length || blocks.length,
        ticks: last - from
      };
      this.updateCopyVisual();
      return this.copied.count;
    },

    /* The names of the sections from one tick to another, when they start with a whole one: a copied chorus is a chorus
       where it is pasted, and a verse's first bar is no verse.  `nth`: which verse or chorus of the song each is. */
    wholeSections: function (from, to) {
      var model = this.model, start = tickToBarInfo(model, from).bar, end = tickToBarInfo(model, to - 1).bar + 1;
      var all = model.sections.slice().sort(function (a, b) { return a.barIndex - b.barIndex; });
      var first = all.findIndex(function (s) { return s.barIndex === start; });
      if (first < 0 || end < (all[first + 1] ? all[first + 1].barIndex : this.lastNoteBar() + 1)) { return []; }
      return all.slice(first).filter(function (s) { return s.barIndex < end; }).map(function (s) {
        var same = all.filter(function (other) { return sectionName(other.text) === sectionName(s.text); });
        return { text: s.text, bar: s.barIndex - start, name: sectionName(s.text), nth: same.indexOf(s) };
      });
    },

    /* The copied sections' names from bar `bar` on, and after them the name of the section they were put in, if it goes on. */
    pasteSections: function (bar) {
      var model = this.model, copied = this.copied, end = bar + copied.bars;
      if (!copied.sections || !copied.sections.length) { return; }
      var before = model.sections.filter(function (s) { return s.barIndex <= end; }).sort(function (a, b) { return b.barIndex - a.barIndex; })[0];
      var goesOn = model.notes.some(function (n) { return n.startTick >= barStartTick(model, end); });
      model.sections = model.sections.filter(function (s) { return s.barIndex < bar || s.barIndex >= end; })
        .concat(copied.sections.map(function (s) { return { barIndex: bar + s.bar, text: s.text }; }));
      if (before && goesOn && before.barIndex !== end) { model.sections.push({ barIndex: end, text: before.text }); }
    },

    /* The last chord written before this tick, which goes on sounding until the next. */
    chordHeldAt: function (tick) {
      var model = this.model, held = null;
      model.chords.forEach(function (ch) {
        if (chordTick(model, ch) < tick && (!held || chordTick(model, ch) >= chordTick(model, held))) { held = ch; }
      });
      return held;
    },

    cutSelectedNotes: function () {
      var count = this.copySelectedNotes();
      if (count) { this.deleteSelectedNotes(); }
      return count;
    },

    /* Puts what was copied in from bar `toBar` on, in place of the notes their own voices have there (a voice sings one
       line, so notes laid over others would only cut them short) and of the chords there, and answers the bar after it. */
    pasteAt: function (toBar) {
      if (!this.model || !this.copied) { return null; }
      var model = this.model, copied = this.copied;
      var at = barStartTick(model, toBar);
      var atTheEnd = !model.notes.some(function (n) { return n.startTick >= at; });
      var nextId = model.notes.reduce(function (top, n) { return Math.max(top, n.id); }, 0) + 1;
      var added = copied.notes.map(function (n) { return Object.assign({}, n, { id: nextId++, startTick: at + n.startTick }); });
      var spans = {};
      added.forEach(function (n) {
        var span = spans[n.voice] || (spans[n.voice] = { from: Infinity, to: 0 });
        span.from = Math.min(span.from, n.startTick);
        span.to = Math.max(span.to, n.startTick + n.durationTicks);
      });
      model.notes = model.notes.filter(function (n) {
        var span = spans[n.voice];
        return !span || n.startTick < span.from || n.startTick >= span.to;
      }).concat(added);
      if (copied.span) { this.pasteChords(copied.chords, at, at + copied.span[0], at + copied.span[1]); }
      var named = (copied.sections || []).map(function (s) {
        return { name: s.name, nth: s.nth, of: model.sections.filter(function (other) { return sectionName(other.text) === s.name; }).length };
      });
      this.pasteSections(toBar);
      this.selectedNoteIds = added.map(function (n) { return n.id; });
      this.selectedNoteId = added.length ? added[0].id : null;
      this.selectedChords = !added.length && this.layer === 'Chords' ? copied.chords.map(function (ch) { return at + ch.tick; }) : [];
      this.commitEdit();
      if (atTheEnd && named.length && typeof global.rollPastedWords === 'function') {
        global.rollPastedWords(named);          // sung again, they need their words again
      }
      return tickToBarInfo(model, at + copied.ticks - 1).bar + 1;
    },

    /* The copied chords in place of those from one tick to another.  What was sounding at the end is written again there, so
       the music after the paste keeps its own chord. */
    pasteChords: function (chords, at, from, to) {
      var model = this.model;
      var after = this.chordHeldAt(to);
      var goesOn = model.notes.some(function (n) { return n.startTick + n.durationTicks > to; }) ||
        model.chords.some(function (ch) { return chordTick(model, ch) > to; });
      var stated = model.chords.some(function (ch) { return chordTick(model, ch) === to; });
      model.chords = model.chords.filter(function (ch) { var tick = chordTick(model, ch); return tick < from || tick >= to; })
        .concat(chords.map(function (ch) { return chordAt(model, at + ch.tick, ch.name, ch.voice); }));
      if (after && goesOn && !stated && this.chordHeldAt(to).name !== after.name) {
        model.chords.push(chordAt(model, to, after.name, after.voice));
      }
    },

    /* ---- Continue: what is before the playhead stays, and YuE2 writes the rest (rollContinue, app.js). ----
       How many bars stay.  The playhead counts at the bar line nearest to it; at the start, or in or past the last bar
       with anything in it, where recording leaves it, all of them do.  0 for an empty roll. */
    barsKept: function () {
      var model = this.model, last = -1;
      if (!model) { return 0; }
      model.notes.forEach(function (n) { last = Math.max(last, tickToBarInfo(model, n.startTick + n.durationTicks - 1).bar); });
      model.chords.forEach(function (ch) { last = Math.max(last, ch.barIndex); });
      var at = tickToBarInfo(model, this.playheadTick || 0), bar = at.bar + (at.tickInBar * 2 >= at.barLen ? 1 : 0);
      if (!bar || at.bar > last || (at.bar === last && at.tickInBar > 0)) { return last + 1; }
      return bar;
    },

    /* The part of the score that stays, as it is sent: cut at the bar line, a note held over it shortened to it. */
    keptPart: function (bars) {
      var model = this.model, end = barStartTick(model, bars);
      var kept = Object.assign({}, model, {
        notes: this.notesBefore(end),
        chords: model.chords.filter(function (ch) { return ch.barIndex < bars; }),
        sections: model.sections.filter(function (s) { return s.barIndex < bars; })
      });
      return {
        bars: bars,
        abc: serializeToAbc(kept, bars),
        unnamed: !model.sections.some(function (s) { return s.barIndex === 0; }),
        sectionOver: model.sections.some(function (s) { return s.barIndex === bars; })
      };
    },

    notesBefore: function (end) {
      return this.model.notes.filter(function (n) { return n.startTick < end; }).map(function (n) {
        return Object.assign({}, n, { durationTicks: Math.min(n.durationTicks, end - n.startTick) });
      });
    },

    /* The singing starts within the first beat of the song, where YuE2 hums or drops the first words. */
    singsAtOnce: function () {
      var model = this.model;
      return Boolean(model) && model.notes.some(function (n) { return n.voice === 'Vocal' && n.startTick < (model.unitLength || 16) / 4; });
    },

    /* Bars of the song's first chord in front of everything, as an intro. */
    addLeadIn: function (bars) {
      var model = this.model, ticks = bars * barLengthAt(model, 0), meters = {}, first = barMeterAt(model, 0);
      var opening = model.chords.slice().sort(function (a, b) { return chordTick(model, a) - chordTick(model, b); })[0];
      var name = opening ? opening.name : String(model.key || 'C').replace(/^([A-G][#b]?)\s*(m(?!aj|ix)[a-z]*)?.*$/, function (_, root, minor) { return root + (minor ? 'm' : ''); });
      model.notes.forEach(function (n) { n.startTick += ticks; });
      model.chords.forEach(function (ch) { ch.barIndex += bars; });
      model.sections.forEach(function (s) { s.barIndex += bars; });
      Object.keys(model.barMeters || {}).forEach(function (b) { meters[Number(b) + bars] = model.barMeters[b]; });
      if (model.barMeters && model.barMeters[0]) { for (var m = 0; m < bars; m++) { meters[m] = first; } }
      model.barMeters = meters;
      for (var b = 0; b < bars; b++) { model.chords.push(chordAt(model, b * (ticks / bars), name, 'Vocal')); }
      if (!model.sections.some(function (s) { return s.barIndex === bars; })) {      // the song's own start keeps a name of its own
        model.sections.unshift({ barIndex: bars, text: '% verse' });
      }
      model.sections.unshift({ barIndex: 0, text: '% intro' });
      this.playheadTick = (this.playheadTick || 0) > 0 ? this.playheadTick + ticks : 0;
      this.commitEdit();
    },

    /* The whole score, as it came back: everything after the bars that stay is replaced by what it has there, one step to
       undo.  Those bars are not touched, but for the names of chords and of a first section when they had none. */
    landRest: function (abc, bars, words) {
      var model = this.model, written = parseAbc(abc), end = barStartTick(model, bars), from = barStartTick(written, bars);
      var kept = this.notesBefore(end), said = {}, anySaid = false;
      var nextId = kept.reduce(function (top, n) { return Math.max(top, n.id); }, 0) + 1;
      kept.forEach(function (n) { if (n.voice === 'Vocal' && n.lyric) { said[n.id] = n.lyric; anySaid = true; } });
      var hadChords = model.chords.some(function (ch) { return ch.barIndex < bars; });
      var hadName = model.sections.some(function (s) { return s.barIndex === 0; });
      var before = function (x) { return x.barIndex < bars; }, after = function (x) { return x.barIndex >= bars; };
      model.notes = kept.concat(written.notes.filter(function (n) { return n.startTick >= from; }).map(function (n) {
        return Object.assign({}, n, { id: nextId++, startTick: n.startTick - from + end });
      }));
      model.chords = (hadChords ? model.chords : written.chords).filter(before).concat(written.chords.filter(after));
      model.sections = (hadName ? model.sections : written.sections).filter(before).concat(written.sections.filter(after));
      var meters = {};
      Object.keys(model.barMeters || {}).forEach(function (b) { if (Number(b) < bars) { meters[b] = model.barMeters[b]; } });
      Object.keys(written.barMeters || {}).forEach(function (b) { if (Number(b) >= bars) { meters[b] = written.barMeters[b]; } });
      model.barMeters = meters;
      this.selectedNoteIds = [];
      this.selectedNoteId = null;
      this.selectedChords = [];
      if (words) {
        this.matchSongLyrics(words, true);
        if (anySaid) {                // the words placed on the part that stays are left where they were
          kept.forEach(function (n) { if (n.voice === 'Vocal') { if (said[n.id]) { n.lyric = said[n.id]; } else { delete n.lyric; } } });
        }
      }
      this.commitEdit();
      if (!this.isPlaying) { this.seekTick(end); }
    },

    /* The button says where the rest would start, and while it is being written, that pressing it stops. */
    paintContinue: function () {
      var btn = typeof document !== 'undefined' && document.getElementById('roll-continue');
      if (!btn) { return; }
      var writing = Boolean(this.continuing && !this.continuing.asking);
      if (this.isPlaying && !writing) { btn.disabled = true; return; }
      var bars = this.barsKept();
      var label = writing ? t('Stop Writing') : bars ? t('Continue from Bar {n}', { n: bars + 1 }) : t('Continue');
      if (btn.textContent !== label) { btn.textContent = label; }
      btn.classList.toggle('active', writing);
      btn.disabled = !writing && !bars;
      btn.title = writing ? t('YuE2 is writing the rest of the score. Click to stop.')
        : t('Keep everything before the playhead and have YuE2 write the rest of the score for your lyrics');
    },

    /* Pastes at the playhead's bar and moves the playhead past what was pasted, so pasting again carries on from there. */
    pasteNotes: function () {
      var next = this.pasteAt(tickToBarInfo(this.model, this.playheadTick || 0).bar);
      if (next !== null) { this.seekTick(barStartTick(this.model, next)); }
      return next !== null;
    },

    /* The selected notes again, straight after themselves; what was copied before stays copied. */
    duplicateSelectedNotes: function () {
      var kept = this.copied;
      if (!this.copySelectedNotes()) { return false; }
      var self = this, model = this.model;
      var selected = function () {
        return model.notes.filter(function (n) { return self.isNoteSelected(n.id); }).map(function (n) { return n.startTick; })
          .concat(self.selectedChords);
      };
      var from = tickToBarInfo(model, Math.min.apply(null, selected())).barStart;
      this.pasteAt(tickToBarInfo(model, from + this.copied.ticks - 1).bar + 1);
      this.copied = kept || this.copied;
      this.updateCopyVisual();
      this.scrollToTick(Math.min.apply(null, selected()));
      return true;
    },

    scrollToTick: function (tick) {
      var scroll = typeof document === 'undefined' ? null : document.getElementById('roll-grid-scroll');
      if (!scroll) { return; }
      var x = tick * this.tickWidth;
      if (x < scroll.scrollLeft || x > scroll.scrollLeft + scroll.clientWidth * 0.8) { scroll.scrollLeft = Math.max(0, x - scroll.clientWidth * 0.3); }
    },

    updateCopyVisual: function () {
      if (typeof document === 'undefined') { return; }
      var copy = document.getElementById('roll-copy'), paste = document.getElementById('roll-paste');
      // How many, so a selection and a copy can be seen to have been made.
      var picked = this.selectedNoteIds.length || this.selectedChords.length;
      var move = document.getElementById('roll-move-to');
      if (move) { move.disabled = !this.selectedNoteIds.length; }
      if (copy) { copy.disabled = !picked; copy.textContent = t('Copy') + (picked ? ' (' + picked + ')' : ''); }
      if (paste) { paste.disabled = !this.copied; paste.textContent = t('Paste') + (this.copied ? ' (' + this.copied.count + ')' : ''); }
    },

    getSelectionBox: function () {
      var box = document.getElementById('roll-selection-box');
      if (!box) {
        var grid = document.getElementById('roll-grid');
        if (grid) {
          box = document.createElement('div');
          box.id = 'roll-selection-box';
          box.className = 'roll-selection-box hidden';
          grid.appendChild(box);
        }
      }
      return box;
    },

    updateSelectionVisuals: function () {
      if (typeof document === 'undefined') { return; }
      var notesLayer = document.getElementById('roll-notes-layer');
      if (!notesLayer) { return; }
      var noteNodes = notesLayer.querySelectorAll('.roll-note');
      var self = this;
      for (var i = 0; i < noteNodes.length; i++) {
        var data = noteNodes[i].dataset;
        noteNodes[i].classList.toggle('selected', data.chordTick ? self.selectedChords.indexOf(Number(data.chordTick)) !== -1
          : self.isNoteSelected(parseInt(data.noteId, 10)));
      }
      Array.prototype.forEach.call(document.querySelectorAll('.roll-chord-tag'), function (tag) {
        tag.classList.toggle('selected', self.selectedChords.indexOf(Number(tag.dataset.chordTick)) !== -1);
      });
      this.updateCopyVisual();
    },

    bindGridEvents: function () {
      var gridEl = document.getElementById('roll-grid');
      var gridScroll = document.getElementById('roll-grid-scroll');
      if (!gridEl || !gridScroll) { return; }
      var self = this;

      var dragState = null;

      // A right-click on a note deletes it.  Ctrl+click on a Mac asks for the same menu, but is how notes are added to a
      // selection, and so is a long press: only the right button itself counts.
      var lastButton = 0;
      function deleteAt(el) {
        if (el.dataset.chordTick) { self.deleteChords([Number(el.dataset.chordTick)]); }
        else { self.deleteNote(parseInt(el.dataset.noteId, 10)); }
      }
      gridEl.addEventListener('contextmenu', function (e) {
        e.preventDefault();
        var noteEl = e.target.closest('.roll-note');
        if (noteEl && lastButton === 2) { deleteAt(noteEl); }
      });

      gridEl.addEventListener('pointerdown', function (e) {
        lastButton = e.button;
        if (e.button !== 0) { return; }
        var resizeHandle = e.target.closest('.roll-note-resize');
        var noteEl = e.target.closest('.roll-note');

        if (resizeHandle) {
          // Resize note duration
          e.preventDefault();
          e.stopPropagation();
          var pNoteEl = resizeHandle.closest('.roll-note');
          var rId = parseInt(pNoteEl.dataset.noteId, 10);
          var rNote = self.findNote(rId);
          if (!rNote) { return; }

          // One of several selected: they all grow or shrink by as much
          if (self.selectedNoteIds.indexOf(rId) === -1) {
            self.selectedNoteIds = [rId];
            self.selectedNoteId = rId;
            self.updateSelectionVisuals();
          }
          self.setVoice(rNote.voice, false);

          dragState = {
            type: 'resize',
            notes: self.selectedNoteIds.map(function (id) { var n = self.findNote(id); return { note: n, was: n.durationTicks }; }),
            lead: rNote,
            startX: e.clientX,
            origDuration: rNote.durationTicks,
            by: 0
          };
          window.addEventListener('pointermove', onPointerMove);
          window.addEventListener('pointerup', onPointerUp);
          return;
        }

        if (noteEl && noteEl.dataset.chordTick) {
          // A chord: all its notes at once, along with any others selected
          e.preventDefault();
          e.stopPropagation();
          var tick = Number(noteEl.dataset.chordTick);
          var had = self.selectedChords.indexOf(tick) !== -1;
          var adding = e.shiftKey || e.metaKey || e.ctrlKey;
          if (adding && had) { self.selectChords(self.selectedChords.filter(function (x) { return x !== tick; })); return; }
          if (!had) { self.selectChords(adding ? self.selectedChords.concat(tick) : [tick]); }
          var block = chordBlocks(self.model).filter(function (b) { return b.tick === tick; })[0];
          playChord(block.pitches, 0.4);
          dragState = {
            type: 'chords', lead: tick, had: had && !adding, startX: e.clientX, startY: e.clientY, by: 0, up: 0,
            ticks: self.selectedChords.slice(), from: self.model.chords.slice()
          };
          window.addEventListener('pointermove', onPointerMove);
          window.addEventListener('pointerup', onPointerUp);
          return;
        }

        if (noteEl) {
          // Move or select note(s)
          e.preventDefault();
          e.stopPropagation();
          var nId = parseInt(noteEl.dataset.noteId, 10);
          var mNote = self.findNote(nId);
          if (!mNote) { return; }

          var isShift = e.shiftKey || e.metaKey || e.ctrlKey;
          var wasAlreadySelected = self.isNoteSelected(nId);

          if (isShift) {
            if (wasAlreadySelected) {
              self.deselectNote(nId);
              return;
            } else {
              self.selectNote(nId, true);
            }
          } else {
            if (!wasAlreadySelected) {
              self.selectNote(nId, false);
            }
            self.setVoice(mNote.voice, false);      // the next note drawn joins the lane of the one clicked
          }

          playTone(mNote.pitch, 0.2, mNote.voice || self.currentVoice);

          // Prepare list of all selected notes to move in lockstep across all voices
          var notesToMove = [];
          var minStart = Infinity;
          var minPitch = Infinity;
          var maxPitch = -Infinity;
          for (var i = 0; i < self.model.notes.length; i++) {
            var n = self.model.notes[i];
            if (self.isNoteSelected(n.id)) {
              notesToMove.push({
                note: n,
                origStartTick: n.startTick,
                origPitch: n.pitch
              });
              if (n.startTick < minStart) { minStart = n.startTick; }
              if (n.pitch < minPitch) { minPitch = n.pitch; }
              if (n.pitch > maxPitch) { maxPitch = n.pitch; }
            }
          }

          dragState = {
            type: 'move',
            leadNote: mNote,
            notesToMove: notesToMove,
            minStart: minStart,
            minPitch: minPitch,
            maxPitch: maxPitch,
            startX: e.clientX,
            startY: e.clientY,
            lastPitchDelta: 0,
            hasMoved: false,
            wasAlreadySelected: wasAlreadySelected,
            isShift: isShift
          };
          window.addEventListener('pointermove', onPointerMove);
          window.addEventListener('pointerup', onPointerUp);
          return;
        }

        // Click or marquee drag on empty grid space
        var rect = gridEl.getBoundingClientRect();
        var clickX = e.clientX - rect.left;
        var clickY = e.clientY - rect.top;

        dragState = {
          type: 'grid_down',
          startX: e.clientX,
          startY: e.clientY,
          clickGridX: clickX,
          clickGridY: clickY,
          shiftKey: e.shiftKey || e.metaKey || e.ctrlKey,
          origSelectedIds: (self.selectedNoteIds || []).slice()
        };
        window.addEventListener('pointermove', onPointerMove);
        window.addEventListener('pointerup', onPointerUp);
      });

      // Double click note to delete
      gridEl.addEventListener('dblclick', function (e) {
        var noteEl = e.target.closest('.roll-note');
        if (noteEl) {
          e.preventDefault();
          e.stopPropagation();
          deleteAt(noteEl);
        }
      });

      function onPointerMove(e) {
        if (!dragState) { return; }
        var snap = self.snapStep();

        if (dragState.type === 'resize') {
          var deltaX = e.clientX - dragState.startX;
          var deltaTicks = Math.round(deltaX / self.tickWidth);
          var longer = Math.max(snap, Math.round((dragState.origDuration + deltaTicks) / snap) * snap) - dragState.origDuration;
          if (longer !== dragState.by) {
            dragState.by = longer;
            dragState.notes.forEach(function (one) { one.note.durationTicks = Math.max(Math.min(snap, one.was), one.was + longer); });
            self.renderNotes();
          }
        } else if (dragState.type === 'chords') {
          var by = Math.round(Math.round((e.clientX - dragState.startX) / self.tickWidth) / snap) * snap;
          by = Math.max(-Math.min.apply(null, dragState.ticks), by);
          var up = -Math.round((e.clientY - dragState.startY) / self.rowHeight);
          if (by === dragState.by && up === dragState.up) { return; }
          var turned = up !== dragState.up;
          dragState.by = by;
          dragState.up = up;
          self.moveChords(dragState.from, dragState.ticks, by, up);
          self.renderTimeline();
          self.renderNotes();
          if (turned) {
            var sounding = chordBlocks(self.model).filter(function (b) { return b.tick === dragState.lead + by; })[0];
            if (sounding) { playChord(sounding.pitches, 0.3); }
          }
        } else if (dragState.type === 'move') {
          var dX = e.clientX - dragState.startX;
          var dY = e.clientY - dragState.startY;
          if (Math.hypot(dX, dY) > 3) {
            dragState.hasMoved = true;
          }

          var rawDTicks = Math.round(dX / self.tickWidth);
          var rawDPitch = -Math.round(dY / self.rowHeight);
          var snappedDTicks = Math.round(rawDTicks / snap) * snap;

          var clampedDTicks = Math.max(-dragState.minStart, snappedDTicks);
          var clampedDPitch = Math.max(MIN_PITCH - dragState.minPitch, Math.min(MAX_PITCH - dragState.maxPitch, rawDPitch));

          var changed = false;
          for (var i = 0; i < dragState.notesToMove.length; i++) {
            var item = dragState.notesToMove[i];
            var newStart = item.origStartTick + clampedDTicks;
            var newPitch = item.origPitch + clampedDPitch;
            if (item.note.startTick !== newStart) {
              item.note.startTick = newStart;
              changed = true;
            }
            if (item.note.pitch !== newPitch) {
              item.note.pitch = newPitch;
              changed = true;
            }
          }

          if (clampedDPitch !== dragState.lastPitchDelta) {
            playTone(dragState.leadNote.pitch, 0.15, dragState.leadNote.voice || self.currentVoice);
            dragState.lastPitchDelta = clampedDPitch;
          }

          if (changed) {
            self.renderNotes();
          }
        } else if (dragState.type === 'grid_down' || dragState.type === 'marquee') {
          var dist = Math.hypot(e.clientX - dragState.startX, e.clientY - dragState.startY);
          if (dist > 4 && dragState.type === 'grid_down') {
            dragState.type = 'marquee';
          }
          if (dragState.type === 'marquee') {
            var gRect = gridEl.getBoundingClientRect();
            var curGridX = e.clientX - gRect.left;
            var curGridY = e.clientY - gRect.top;

            var boxL = Math.max(0, Math.min(dragState.clickGridX, curGridX));
            var boxT = Math.max(0, Math.min(dragState.clickGridY, curGridY));
            var boxW = Math.abs(curGridX - dragState.clickGridX);
            var boxH = Math.abs(curGridY - dragState.clickGridY);

            var boxEl = self.getSelectionBox();
            if (boxEl) {
              boxEl.style.left = boxL + 'px';
              boxEl.style.top = boxT + 'px';
              boxEl.style.width = boxW + 'px';
              boxEl.style.height = boxH + 'px';
              boxEl.classList.remove('hidden');
            }

            self.selectNotesInBox(boxL, boxT, boxW, boxH, dragState.shiftKey);
            self.updateSelectionVisuals();
          }
        }
      }

      function onPointerUp(e) {
        if (!dragState) { return; }
        window.removeEventListener('pointermove', onPointerMove);
        window.removeEventListener('pointerup', onPointerUp);

        var state = dragState;
        dragState = null;

        if (state.type === 'resize') {
          self.drawTicks = state.lead.durationTicks;
          self.commitEdit();
        } else if (state.type === 'chords') {
          if (state.by || state.up) { self.commitEdit(); }
          else if (state.had) { self.selectChords([state.lead]); }
        } else if (state.type === 'move') {
          if (state.hasMoved) {
            self.commitEdit();
          } else if (state.wasAlreadySelected && !state.isShift) {
            // User just clicked on a previously multi-selected note without moving:
            // reduce selection to just this note
            self.selectedNoteIds = [state.leadNote.id];
            self.selectedNoteId = state.leadNote.id;
            self.renderNotes();
          }
        } else if (state.type === 'marquee') {
          var boxEl = self.getSelectionBox();
          if (boxEl) { boxEl.classList.add('hidden'); }
          self.renderNotes();
        } else if (state.type === 'grid_down') {
          // Click on empty grid space without dragging: lets go of what is selected, or draws a note.  The note just
          // drawn is selected, and is no reason to ignore the click that draws the next one.
          var drawing = self.drawnNoteId && !self.selectedChords.length && self.selectedNoteIds.length === 1 && self.selectedNoteIds[0] === self.drawnNoteId;
          if (self.hasSelection() && !drawing && !state.shiftKey) {
            // Deselect all
            self.clearSelection();
          } else if (self.layer !== 'Chords') {      // a chord is added by its name, in the row above
            // Add note at clicked cell
            var snap = self.snapStep();
            var clickedTick = Math.max(0, Math.floor(state.clickGridX / self.tickWidth));
            var noteStartTick = Math.floor(clickedTick / snap) * snap;
            var clickedPitch = MAX_PITCH - Math.floor(state.clickGridY / self.rowHeight);
            clickedPitch = Math.max(MIN_PITCH, Math.min(MAX_PITCH, clickedPitch));

            // As long as the last note was made by dragging its end, up to the next note of its lane.
            var room = self.model.notes.reduce(function (least, n) {
              return n.voice === self.currentVoice && n.startTick > noteStartTick ? Math.min(least, n.startTick - noteStartTick) : least;
            }, Infinity);
            var newNote = {
              id: Date.now(),
              voice: self.currentVoice,
              pitch: clickedPitch,
              startTick: noteStartTick,
              durationTicks: Math.min(room, Math.max(snap, self.drawTicks || 0))
            };

            self.model.notes.push(newNote);
            self.drawnNoteId = newNote.id;
            self.selectedNoteIds = [newNote.id];
            self.selectedNoteId = newNote.id;
            playTone(clickedPitch, 0.25, self.currentVoice);
            self.commitEdit();
          }
        }
      }
    },

    findNote: function (id) {
      if (!this.model) { return null; }
      for (var i = 0; i < this.model.notes.length; i++) {
        if (this.model.notes[i].id === id) { return this.model.notes[i]; }
      }
      return null;
    },

    deleteNote: function (id) {
      if (!this.model) { return; }
      this.model.notes = this.model.notes.filter(function (n) { return n.id !== id; });
      if (this.selectedNoteIds) {
        var idx = this.selectedNoteIds.indexOf(id);
        if (idx !== -1) { this.selectedNoteIds.splice(idx, 1); }
      }
      this.selectedNoteId = (this.selectedNoteIds && this.selectedNoteIds.length > 0) ? this.selectedNoteIds[0] : null;
      this.commitEdit();
    },

    deleteChords: function (ticks) {
      var model = this.model;
      model.chords = model.chords.filter(function (ch) { return ticks.indexOf(chordTick(model, ch)) === -1; });
      this.selectedChords = this.selectedChords.filter(function (tick) { return ticks.indexOf(tick) === -1; });
      this.commitEdit();
    },

    /* `from` with the chords at `ticks` moved along by so many ticks and up or down by so many semitones; one that lands on
       another takes its place.  A drag starts from the chords as they were each time, so none are lost on the way. */
    moveChords: function (from, ticks, deltaTicks, semitones) {
      var model = this.model;
      deltaTicks = Math.max(-Math.min.apply(null, ticks), deltaTicks);
      var landed = ticks.map(function (tick) { return tick + deltaTicks; });
      var still = [], moved = [];
      from.forEach(function (ch) {
        var tick = chordTick(model, ch);
        if (ticks.indexOf(tick) === -1) { if (landed.indexOf(tick) === -1) { still.push(ch); } return; }
        moved.push(chordAt(model, tick + deltaTicks, transposeChord(ch.name, semitones, model.key), ch.voice));
      });
      model.chords = still.concat(moved);
      this.selectedChords = landed;
    },

    deleteSelectedNotes: function () {
      if (!this.model) { return; }
      if (this.selectedChords.length) { this.deleteChords(this.selectedChords.slice()); return; }
      var idsToDelete = (this.selectedNoteIds && this.selectedNoteIds.length > 0)
        ? this.selectedNoteIds
        : (this.selectedNoteId ? [this.selectedNoteId] : []);
      if (idsToDelete.length === 0) { return; }

      var ended = this.lastNoteBar();
      this.model.notes = this.model.notes.filter(function (n) {
        return idsToDelete.indexOf(n.id) === -1;
      });
      if (this.layer === 'All' && idsToDelete.length > 1) { this.dropEnd(ended); }
      this.selectedNoteIds = [];
      this.selectedNoteId = null;
      this.commitEdit();
    },

    lastNoteBar: function () {
      var model = this.model;
      return model.notes.reduce(function (last, n) { return Math.max(last, tickToBarInfo(model, n.startTick + n.durationTicks - 1).bar); }, -1);
    },

    /* The end of the song deleted on every layer: the chords and section names over the bars it emptied go with it, or the
       song would play on over them.  `ended` is the bar its last note was in. */
    dropEnd: function (ended) {
      var last = this.lastNoteBar(), model = this.model;
      var stays = function (x) { return x.barIndex <= last; };
      var chords = model.chords.filter(stays), sections = model.sections.filter(stays);
      if (last >= ended || (chords.length === model.chords.length && sections.length === model.sections.length)) { return; }
      model.chords = chords;
      model.sections = sections;
      if (typeof window !== 'undefined' && window.toast) {
        window.toast(t('The chords and section names after the last note went too. Undo brings them back.'));
      }
    },

    deleteSelectedNote: function () {
      this.deleteSelectedNotes();
    },

    scrollToNotes: function () {
      var pitches = this.layerPitches();
      if (!pitches.length) {
        // Default scroll to C4 / C5 area
        var centerTop = (MAX_PITCH - 65) * this.rowHeight - 150;
        var gridScroll = document.getElementById('roll-grid-scroll');
        if (gridScroll) { gridScroll.scrollTop = Math.max(0, centerTop); }
        return;
      }
      var avgPitch = Math.round(pitches.reduce(function (sum, p) { return sum + p; }, 0) / pitches.length);
      var rowTop = (MAX_PITCH - avgPitch) * this.rowHeight;
      var scrollEl = document.getElementById('roll-grid-scroll');
      if (scrollEl) {
        var viewH = scrollEl.clientHeight || 400;
        scrollEl.scrollTop = Math.max(0, rowTop - viewH / 2);
      }
    },

    zoomIn: function (step) {
      step = step || 4;
      return this.setZoom(this.tickWidth + step);
    },

    zoomOut: function (step) {
      step = step || 4;
      return this.setZoom(this.tickWidth - step);
    },

    setZoom: function (newTickWidth) {
      newTickWidth = Math.max(6, Math.min(48, Math.round(newTickWidth)));
      if (newTickWidth === this.tickWidth) { return this.tickWidth; }

      var gridScroll = (typeof document !== 'undefined') ? document.getElementById('roll-grid-scroll') : null;
      var anchorTick = (this.playheadTick !== undefined) ? this.playheadTick : 0;

      if (gridScroll) {
        var viewW = gridScroll.clientWidth || 600;
        var centerPixel = gridScroll.scrollLeft + viewW / 2;
        var playheadPixel = (this.playheadTick || 0) * this.tickWidth;
        if (playheadPixel >= gridScroll.scrollLeft && playheadPixel <= gridScroll.scrollLeft + viewW) {
          anchorTick = this.playheadTick || 0;
        } else {
          anchorTick = centerPixel / Math.max(1, this.tickWidth);
        }
      }

      this.tickWidth = newTickWidth;
      this.renderAll();

      if (gridScroll) {
        var viewW = gridScroll.clientWidth || 600;
        var newAnchorPixel = anchorTick * newTickWidth;
        gridScroll.scrollLeft = Math.max(0, Math.round(newAnchorPixel - viewW / 2));
      }
      return this.tickWidth;
    },

    toggleMetronome: function (forceState) {
      this.metronomeEnabled = (forceState !== undefined) ? Boolean(forceState) : !this.metronomeEnabled;
      if (typeof document !== 'undefined') {
        var btn = document.getElementById('roll-metronome');
        if (btn) {
          if (this.metronomeEnabled) {
            btn.classList.add('active');
            btn.title = t('Click track: ON (Press C or M to mute)');
          } else {
            btn.classList.remove('active');
            btn.title = t('Click track: OFF (Press C or M to enable)');
          }
        }
      }
      if (typeof window !== 'undefined' && window.toast) {
        window.toast(t('Click track: {value}', { value: this.metronomeEnabled ? 'ON' : 'OFF' }));
      }
      return this.metronomeEnabled;
    },

    toggleChords: function (forceState) {
      this.chordsEnabled = (forceState !== undefined) ? Boolean(forceState) : !this.chordsEnabled;
      if (typeof document !== 'undefined') {
        var btn = document.getElementById('roll-chords');
        if (btn) {
          if (this.chordsEnabled) {
            btn.classList.add('active');
            btn.title = t('Chord accompaniment: ON (Press H to mute)');
          } else {
            btn.classList.remove('active');
            btn.title = t('Chord accompaniment: OFF (Press H to enable)');
          }
        }
      }
      this.paintLayers();
      if (typeof window !== 'undefined' && window.toast) {
        window.toast(t('Chords playback: {value}', { value: this.chordsEnabled ? 'ON' : 'OFF' }));
      }
      return this.chordsEnabled;
    },

    toggleSplitChannels: function () {
      this.splitChannels = !this.splitChannels;
      try { localStorage.setItem('yeufonic.roll.split', this.splitChannels ? '1' : '0'); } catch (err) { /* private mode */ }
      this.updateSplitVisual();
      this._applyStereoSplit();
      if (typeof window !== 'undefined' && window.toast) {
        window.toast(this.splitChannels
          ? t('Split stereo: MIDI left, audio right')
          : t('Normal stereo playback'));
      }
      return this.splitChannels;
    },

    updateSplitVisual: function () {
      if (typeof document === 'undefined') { return; }
      var btn = document.getElementById('roll-split');
      if (!btn) { return; }
      var withAudio = Boolean(this.alongMode && this.alongMode !== 'none');
      btn.disabled = !withAudio;                   // greyed rather than gone, so that nothing beside it moves
      btn.classList.toggle('active', Boolean(this.splitChannels && withAudio));
      btn.setAttribute('aria-pressed', this.splitChannels && withAudio ? 'true' : 'false');
    },

    _applyStereoSplit: function () {
      var active = Boolean(this.splitChannels && this.isPlaying && this.alongMode && this.alongMode !== 'none');
      var mPan = active ? -1 : 0;
      var aPan = active ? 1 : 0;
      if (midiPanner && midiPanner.pan) { midiPanner.pan.value = mPan; }
      if (this._alongPanner && this._alongPanner.pan) { this._alongPanner.pan.value = aPan; }
      return { active: active, midiPan: mPan, audioPan: aPan };
    },

    togglePlay: function () {
      if (typeof window !== 'undefined' && window.studioAudio && window.studioAudio.toggle()) { return; }   // studio audio is on: it plays or pauses
      if (this.isPlaying) {
        this.stop();
      } else {
        this.play();
      }
    },

    play: function (recording) {
      if (!this.model) { return; }
      this.stop();
      this.recording = recording || null;
      if (typeof window !== 'undefined' && window.studioAudio) { window.studioAudio.takeOver(); }   // one thing plays at a time

      var ctx = getAudioContext();
      if (ctx && ctx.state === 'suspended') {
        ctx.resume().catch(function () {});
      }

      var self = this;
      var playBtn = document.getElementById('roll-play');

      // Preload missing samples so playback never falls back to primitive beeps
      if (currentInstrument !== 'synth' && this.model) {
        var allPitches = getAllModelPitches(this.model);
        var missingPitches = [];
        for (var ni = 0; ni < allPitches.length; ni++) {
          var p = allPitches[ni];
          var sName = midiToSampleName(clampPitch(p));
          if (sName && !sampleCache[currentInstrument + '_' + sName]) {
            missingPitches.push(p);
          }
        }
        if (missingPitches.length > 0) {
          if (playBtn) { playBtn.textContent = t('⏳ Loading...'); }
          var ready = function () { if (self.recording === (recording || null)) { self._startPlayback(ctx); } };      // unless Record was pressed again
          preloadSamplesForNotes(missingPitches, currentInstrument).then(ready, ready);
          return;
        }
      }

      this._startPlayback(ctx);
    },

    /* What plays along (see roll-along): {url, beats} from the page, fetched once per take and mode.  The beats are a
       recording's own, found as for the click track, so a score on one steady tempo can follow a played tempo. */
    _alongFor: function (ctx) {
      var mode = this.alongMode || 'none';
      if (mode === 'none' || typeof window === 'undefined' || typeof window.rollAlong !== 'function') { return null; }
      var key = mode + ':' + (window.rollAlongKey ? window.rollAlongKey() : '');
      if (this._along && this._along.key === key) { return this._along; }
      var self = this;
      var token = this._alongToken = (this._alongToken || 0) + 1;
      this._along = { key: key, pending: true };
      Promise.resolve(window.rollAlong(mode)).then(function (found) {
        if (token !== self._alongToken) { return; }
        self._along = found && found.url ? { key: key, url: found.url, beats: found.beats || null } : { key: key, none: true };
        if (self.isPlaying && self._waitingForAlong) { self._waitingForAlong = false; self._startPlayback(ctx); }
      }, function () {
        if (token !== self._alongToken) { return; }
        self._along = { key: key, none: true };
        if (self.isPlaying && self._waitingForAlong) { self._waitingForAlong = false; self._startPlayback(ctx); }
      });
      return this._along;
    },

    /* Score time (ticks) to seconds of audio, and back.  With beats found in the audio (Beat This!, as for the click
       track), beat by beat, the score's first beat with a note or chord on the audio's first beat: a render does not
       play the empty bars a score may open with, and neither a render nor a recording keeps exactly to the score's
       tempo.  Without beats, at the score's tempo, past any empty opening bars when it is for audio (skipLead). */
    _timeMap: function (timing, skipLead) {
      return this.buildTimeMap(this.model, timing, skipLead);
    },

    buildTimeMap: function (model, timing, skipLead) {
      var beats = timing && !Array.isArray(timing) ? timing.beats : timing;
      var downbeats = timing && !Array.isArray(timing) ? timing.downbeats || [] : [];
      var ticksPerBar = model.ticksPerBar || 16;
      var ticksPerBeat = Math.max(1, Math.round((model.unitLength || 16) / 4));
      var secondsPerTick = (60 / (model.bpm || 120)) / ticksPerBeat;
      beats = beats && beats.length > 1 ? beats : null;
      var firstTick = Infinity;
      for (var fi = 0; fi < model.notes.length; fi++) { firstTick = Math.min(firstTick, model.notes[fi].startTick); }
      var firstChord = Infinity;
      (model.chords || []).forEach(function (ch) { firstChord = Math.min(firstChord, barStartTick(model, ch.barIndex) + ch.tickInBar); });
      // A chord named at the start of a bar whose only notes are a pickup later in it (as a MIDI import writes its
      // opening bar) is not played: the render opens on the pickup.  A chord over whole bars before the first note
      // still sets the start, as it always has.
      if (firstChord < firstTick && (!isFinite(firstTick) || tickToBarInfo(model, firstChord).bar !== tickToBarInfo(model, firstTick).bar)) {
        firstTick = firstChord;
      }
      if (!isFinite(firstTick)) { firstTick = 0; }
      if (!beats) {
        var lead = skipLead ? tickToBarInfo(model, firstTick).barStart : 0;
        return {
          toAudio: function (tick) { return (tick - lead) * secondsPerTick; },
          toTick: function (sec) { return sec / secondsPerTick + lead; }
        };
      }
      // Normalize double-time or half-time beats against the score's tempo (aligner.normalize_beats).
      if (beats && beats.length >= 4 && model.bpm > 0) {
        var diffs = [];
        for (var di = 0; di < beats.length - 1; di++) { diffs.push(beats[di + 1] - beats[di]); }
        diffs.sort(function (x, y) { return x - y; });
        var med = diffs[Math.floor(diffs.length / 2)];
        if (med > 0) {
          var ratio = (60 / med) / model.bpm;
          if (ratio >= 1.75 && ratio <= 2.25) {
            var phase = 0;
            if (downbeats.length) {
              var bestD = 0, bestDist = Infinity;
              for (var bi = 0; bi < beats.length; bi++) {
                var dd = Math.abs(beats[bi] - downbeats[0]);
                if (dd < bestDist) { bestDist = dd; bestD = bi; }
              }
              phase = bestD % 2;
            }
            var dec = [];
            for (var ki = phase; ki < beats.length; ki += 2) { dec.push(beats[ki]); }
            if (dec.length > 1) { beats = dec; }
          } else if (ratio >= 0.44 && ratio <= 0.57) {
            var sub = [];
            for (var si = 0; si < beats.length - 1; si++) {
              sub.push(beats[si], 0.5 * (beats[si] + beats[si + 1]));
            }
            sub.push(beats[beats.length - 1]);
            beats = sub;
          }
        }
      }
      // The score's first sounding beat: align pickup phase to the audio's first downbeat when present,
      // matching aligner.beat_clock.  An explicit timing.anchor (solved from heard words when opening bars are
      // empty) overrides the default first-sound anchor.
      var beatsPerBar = Math.max(1, Math.round(ticksPerBar / ticksPerBeat));
      var knots = (timing && !Array.isArray(timing) && Array.isArray(timing.anchors) && timing.anchors.length) ? timing.anchors : null;
      var hasAnchorOverride = Boolean(knots || (timing && !Array.isArray(timing) && typeof timing.anchor === 'number' && isFinite(timing.anchor)));
      var anchor = knots ? Number(knots[0][1]) : (hasAnchorOverride ? timing.anchor : Math.round(firstTick / ticksPerBeat));
      var nextBar = Math.ceil(firstTick / ticksPerBar) * beatsPerBar;
      if (!hasAnchorOverride && downbeats.length) {
        var d0 = 0, dBest = Infinity;
        for (var dbi = 0; dbi < beats.length; dbi++) {
          var dist = Math.abs(beats[dbi] - downbeats[0]);
          if (dist < dBest) { dBest = dist; d0 = dbi; }
        }
        if (d0 < beatsPerBar && (d0 > 0 || anchor % beatsPerBar !== 0)) {
          var cand = nextBar - d0;
          if (Math.abs(cand - anchor) <= 2) { anchor = cand; }
        }
      }
      function anchorAtBeat(sb) {
        if (!knots) { return anchor; }
        if (knots.length === 1 || sb <= knots[0][0]) { return knots[0][1]; }
        if (sb >= knots[knots.length - 1][0]) { return knots[knots.length - 1][1]; }
        for (var ki = 0; ki < knots.length - 1; ki++) {
          var b0 = knots[ki][0], a0 = knots[ki][1];
          var b1 = knots[ki + 1][0], a1 = knots[ki + 1][1];
          if (sb >= b0 && sb <= b1) {
            return b1 <= b0 ? a1 : (a0 + (a1 - a0) * (sb - b0) / (b1 - b0));
          }
        }
        return knots[knots.length - 1][1];
      }
      function audioBeatToScoreBeat(k) {
        if (!knots) { return k + anchor; }
        var k0 = knots[0][0] - knots[0][1];
        if (knots.length === 1 || k <= k0) { return k + knots[0][1]; }
        var last = knots.length - 1;
        var kLast = knots[last][0] - knots[last][1];
        if (k >= kLast) { return k + knots[last][1]; }
        for (var ki = 0; ki < last; ki++) {
          var b0 = knots[ki][0], a0 = knots[ki][1], ka0 = b0 - a0;
          var b1 = knots[ki + 1][0], a1 = knots[ki + 1][1], ka1 = b1 - a1;
          if (k >= ka0 && k <= ka1) {
            return ka1 <= ka0 ? b1 : (b0 + (b1 - b0) * (k - ka0) / (ka1 - ka0));
          }
        }
        return k + knots[last][1];
      }
      var n = beats.length;
      return {
        anchor: anchor,
        anchors: knots,
        beatsPerBar: beatsPerBar,
        beats: beats,
        toAudio: function (tick) {
          var sb = tick / ticksPerBeat;
          var k = sb - anchorAtBeat(sb);
          if (k <= 0) { return beats[0] + k * (beats[1] - beats[0]); }
          if (k >= n - 1) { return beats[n - 1] + (k - (n - 1)) * (beats[n - 1] - beats[n - 2]); }
          var i = Math.floor(k);
          return beats[i] + (k - i) * (beats[i + 1] - beats[i]);
        },
        toTick: function (sec) {
          var k;
          if (sec <= beats[0]) { k = (sec - beats[0]) / (beats[1] - beats[0]); }
          else if (sec >= beats[n - 1]) { k = n - 1 + (sec - beats[n - 1]) / (beats[n - 1] - beats[n - 2]); }
          else {
            var lo = 0, hi = n - 1;
            while (hi - lo > 1) { var mid = (lo + hi) >> 1; if (beats[mid] <= sec) { lo = mid; } else { hi = mid; } }
            k = lo + (sec - beats[lo]) / (beats[hi] - beats[lo]);
          }
          return audioBeatToScoreBeat(k) * ticksPerBeat;
        }
      };
    },

    _startPlayback: function (ctx) {
      var ticksPerBar = this.model.ticksPerBar || 16;
      var unitLength = this.model.unitLength || 16;
      var bpm = this.model.bpm || 120;
      var ticksPerBeat = Math.max(1, Math.round(unitLength / 4));
      var secondsPerTick = (60 / bpm) / ticksPerBeat;
      var recording = this.recording;
      var drawnTicks = this.getTotalTicks();
      var totalTicks = recording ? Infinity : drawnTicks;      // a recording goes on until it is stopped

      if (this.playheadTick >= totalTicks) {
        this.playheadTick = 0;
      }

      this.isPlaying = true;
      this.setFollow(true);
      this.ensurePlayheadVisible(true);
      var playBtn = document.getElementById('roll-play');
      if (playBtn) {
        playBtn.textContent = t('⏸ Pause');
        playBtn.classList.add('playing');
        playBtn.title = t('Pause (Space)');
      }

      var self = this;
      var startTick = this.playheadTick;
      // A recording waits for a bar of clicks
      var countIn = recording ? barLengthAt(this.model, tickToBarInfo(this.model, startTick).bar) * secondsPerTick : 0;
      var startTime = performance.now() + countIn * 1000;
      var baseAudioTime = (ctx ? ctx.currentTime : 0) + 0.05 + countIn;

      var along = this._alongFor(ctx);
      if (along && along.pending) { this._waitingForAlong = true; return; }   // starts again once it is known
      var alongAudio = null;
      var map = this._timeMap(along && along.beats, !!(along && along.url));
      var tickToAudio = map.toAudio, audioToTick = map.toTick;
      if (along && along.url) {
        if (!this._alongAudio) {
          this._alongAudio = new Audio();
          this._alongAudio.crossOrigin = 'anonymous';
          this._alongAudio.preload = 'auto';
        }
        alongAudio = this._alongAudio;
        if (ctx && !this._alongSource && typeof ctx.createMediaElementSource === 'function' && typeof ctx.createStereoPanner === 'function') {
          try {
            this._alongSource = ctx.createMediaElementSource(alongAudio);
            this._alongPanner = ctx.createStereoPanner();
            this._alongPanner.pan.value = 0;
            this._alongSource.connect(this._alongPanner);
            this._alongPanner.connect(ctx.destination);
          } catch (err) { /* fall back to direct audio element output */ }
        }
        if (alongAudio.getAttribute('src') !== along.url) { alongAudio.src = along.url; }
        var vol = document.getElementById('volume');
        alongAudio.volume = vol ? Math.max(0, Math.min(1, Number(vol.value) / 100)) : 1;
      }
      this._applyStereoSplit();
      this._sungMap = alongAudio && this.alongMode === 'take' ? audioToTick : null;
      this.paintSung();
      // How far after the start a tick falls, in seconds of audio.
      function offsetOf(tick) { return alongAudio ? tickToAudio(tick) - tickToAudio(startTick) : (tick - startTick) * secondsPerTick; }
      var playToken = this._playToken = (this._playToken || 0) + 1;
      var LOOKAHEAD_TICKS = Math.max(8, Math.ceil(0.5 / secondsPerTick));
      var scheduledUpToTick = startTick;

      function scheduleNotes(fromTick, toTick) {
        if (!ctx || !self.model || !self.model.notes) { return; }
        for (var i = 0; i < self.model.notes.length; i++) {
          var note = self.model.notes[i];
          var giveWay = recording && recording.begun && note.voice === recording.voice;     // to what is being played in their place
          if (note.startTick >= fromTick && note.startTick < toTick && !self.muted[note.voice] && !giveWay) {
            var noteOffsetSec = offsetOf(note.startTick);
            var targetAudioTime = baseAudioTime + noteOffsetSec;
            if (targetAudioTime < ctx.currentTime) {
              targetAudioTime = ctx.currentTime;
            }
            var noteDur = note.durationTicks * secondsPerTick;
            playTone(note.pitch, noteDur, note.voice, targetAudioTime);
          }
        }
      }

      function scheduleClicks(fromTick, toTick) {
        if (!self.metronomeEnabled || !ctx) { return; }
        var startInfo = tickToBarInfo(self.model, Math.max(0, Math.floor(fromTick)));
        var cb = startInfo.bar;
        var bStart = startInfo.barStart;
        while (bStart < toTick && bStart < totalTicks) {
          var bm = barMeterAt(self.model, cb);
          var bLenC = bm.ticks;
          var bStep = Math.max(1, Math.round(bLenC / (bm.num || 4)));
          for (var off = 0; off < bLenC; off += bStep) {
            var bt = bStart + off;
            if (bt >= fromTick && bt < toTick && bt < totalTicks) {
              var isDownbeat = (off === 0);
              var clickOffsetSec = offsetOf(bt);
              var targetAudioTime = baseAudioTime + clickOffsetSec;
              if (targetAudioTime < ctx.currentTime) {
                targetAudioTime = ctx.currentTime;
              }
              playClick(isDownbeat, targetAudioTime);
            }
          }
          bStart += bLenC;
          cb++;
        }
      }

      function scheduleChords(fromTick, toTick) {
        if (!self.chordsEnabled || !ctx || !self.model || !self.model.chords || self.model.chords.length === 0) { return; }
        var seen = {};
        var chords = [];
        for (var ci = 0; ci < self.model.chords.length; ci++) {
          var ch = self.model.chords[ci];
          var k = ch.barIndex + ':' + ch.tickInBar + ':' + ch.name;
          if (!seen[k]) {
            seen[k] = true;
            chords.push(ch);
          }
        }
        chords.sort(function (a, b) {
          var at = barStartTick(self.model, a.barIndex) + a.tickInBar;
          var bt = barStartTick(self.model, b.barIndex) + b.tickInBar;
          return at - bt;
        });

        for (var i = 0; i < chords.length; i++) {
          var chord = chords[i];
          var chordStartTick = barStartTick(self.model, chord.barIndex) + chord.tickInBar;
          if (chordStartTick >= fromTick && chordStartTick < toTick) {
            var nextTick = (i + 1 < chords.length)
              ? (barStartTick(self.model, chords[i + 1].barIndex) + chords[i + 1].tickInBar)
              : barStartTick(self.model, chord.barIndex + 1);
            var chordDurTicks = Math.max(ticksPerBar / 4, nextTick - chordStartTick);
            var chordOffsetSec = offsetOf(chordStartTick);
            var targetAudioTime = baseAudioTime + chordOffsetSec;
            if (targetAudioTime < ctx.currentTime) {
              targetAudioTime = ctx.currentTime;
            }
            var chordDurSec = chordDurTicks * secondsPerTick;
            var pitches = chordToMidiPitches(chord.name);
            if (pitches.length > 0) {
              playChord(pitches, chordDurSec, targetAudioTime);
            }
          }
        }
      }

      if (recording && ctx) {
        var beats = Math.max(1, barMeterAt(this.model, tickToBarInfo(this.model, startTick).bar).num || 4);
        for (var beat = 0; beat < beats; beat++) { playClick(beat === 0, baseAudioTime - countIn + beat * countIn / beats); }
      }
      // Where in the song a note played this moment belongs: by the clock the sound keeps, less the time it takes to reach
      // the ear, since a player plays to what is heard.
      var late = ctx ? (ctx.baseLatency || 0) + (ctx.outputLatency || 0) : 0;
      if (recording) {
        this._tickNow = function (ago) {
          if (alongAudio && !alongAudio.paused) { return audioToTick(alongAudio.currentTime - (ago || 0)); }
          var played = (ctx ? ctx.currentTime - late - baseAudioTime : (performance.now() - startTime) / 1000) - (ago || 0);
          return startTick + (alongAudio ? Math.min(0, played) : played) / secondsPerTick;
        };
      }

      function begin() {
      if (playToken !== self._playToken || !self.isPlaying) { return; }
      if (alongAudio && !alongAudio.paused) {
        // It is playing: the roll starts from where it is, on the same clock from here on.
        startTick = audioToTick(alongAudio.currentTime);
        startTime = performance.now();
        baseAudioTime = ctx ? ctx.currentTime : 0;
      }
      // Schedule initial chunk
      scheduleNotes(startTick, startTick + LOOKAHEAD_TICKS);
      scheduleClicks(startTick, startTick + LOOKAHEAD_TICKS);
      scheduleChords(startTick, startTick + LOOKAHEAD_TICKS);
      scheduledUpToTick = startTick + LOOKAHEAD_TICKS;

      // Visual animation & scheduling loop
      function tickLoop() {
        if (!self.isPlaying) { return; }
        var now = performance.now();
        var elapsedSec = (now - startTime) / 1000;
        var currentTick = startTick + (elapsedSec / secondsPerTick);
        if (alongAudio && !alongAudio.paused && !alongAudio.ended) {
          currentTick = audioToTick(alongAudio.currentTime);   // the cursor rides the audio's own clock
        }

        if (currentTick >= totalTicks) {
          self.stop();
          self.seekTick(0);
          return;
        }

        var lookaheadTick = currentTick + LOOKAHEAD_TICKS;
        if (lookaheadTick > scheduledUpToTick) {
          scheduleNotes(scheduledUpToTick, lookaheadTick);
          scheduleClicks(scheduledUpToTick, lookaheadTick);
          scheduleChords(scheduledUpToTick, lookaheadTick);
          scheduledUpToTick = lookaheadTick;
        }

        currentTick = Math.max(startTick, currentTick);      // it waits through the count-in
        self.playheadTick = Math.floor(currentTick);
        if (recording && recording.waiting && performance.now() >= startTime) { recording.waiting = false; self.paintHands(); }
        if (recording && currentTick + ticksPerBar > drawnTicks) { drawnTicks = self.getTotalTicks(); self.renderAll(); }
        self.updatePlayhead(currentTick);
        self.playTimer = requestAnimationFrame(tickLoop);
      }

      self.playTimer = requestAnimationFrame(tickLoop);
      self.updatePlayhead(startTick);
      }

      if (alongAudio) {
        var at = Math.max(0, tickToAudio(startTick));
        var go = function () {
          if (playToken !== self._playToken) { return; }
          try { alongAudio.currentTime = at; } catch (err) { /* not loaded yet */ }
          var started = alongAudio.play();
          if (started && started.then) { started.then(begin, begin); } else { begin(); }
        };
        var ready = function () {
          if (alongAudio.readyState >= 1) { go(); }
          else { alongAudio.addEventListener('loadedmetadata', go, { once: true }); alongAudio.load(); }
        };
        if (countIn) { setTimeout(ready, countIn * 1000); } else { ready(); }
      } else {
        begin();
      }
    },

    // The cursor for audio that plays elsewhere (the studio audio, which comes from the main
    // player): it follows that player's clock, which starts with the score's first tick.
    followAudio: function (audio) {
      if (!this.model || !audio || this._following) { return; }
      var self = this;
      this.setFollow(true);
      this.ensurePlayheadVisible(true);
      var ticksPerBeat = Math.max(1, Math.round((this.model.unitLength || 16) / 4));
      var secondsPerTick = (60 / (this.model.bpm || 120)) / ticksPerBeat;
      this._following = true;
      function loop() {
        if (!self._following) { return; }
        if (audio.paused) { self._following = false; return; }
        var tick = Math.min(audio.currentTime / secondsPerTick, self.getTotalTicks());
        self.playheadTick = Math.floor(tick);
        self.updatePlayhead(tick);
        self._followTimer = requestAnimationFrame(loop);
      }
      loop();
    },

    stopFollowing: function () {
      this._following = false;
      if (this._followTimer) {
        cancelAnimationFrame(this._followTimer);
        this._followTimer = null;
      }
    },

    stop: function () {
      if (this.recording) { this.finishRecording(); }
      this._waitingForAlong = false;
      this._playToken = (this._playToken || 0) + 1;
      if (this._alongAudio && !this._alongAudio.paused) { this._alongAudio.pause(); }
      this.stopFollowing();
      this.isPlaying = false;
      this._applyStereoSplit();
      if (this.playTimer) {
        cancelAnimationFrame(this.playTimer);
        this.playTimer = null;
      }
      stopAllAudio();
      if (typeof document !== 'undefined') {
        var playBtn = document.getElementById('roll-play');
        if (playBtn) {
          playBtn.textContent = t('▶ Play');
          playBtn.classList.remove('playing');
          playBtn.title = t('Play (Space)');
        }
        var ballEl = document.getElementById('roll-dancing-ball');
        if (ballEl) { ballEl.classList.add('hidden'); }
        var oldLyr = document.querySelector('.roll-lyric-item.illuminated');
        if (oldLyr) { oldLyr.classList.remove('illuminated'); }
        var oldNote = document.querySelector('.roll-note.singing-now');
        if (oldNote) { oldNote.classList.remove('singing-now'); }
        this._currentIlluminatedNoteId = null;
      }
      this.paintSung();
      this.updatePlayhead();
    },

    seekTick: function (tick) {
      if (typeof window !== 'undefined' && window.studioAudio && window.studioAudio.seekTick(tick)) {
        this.playheadTick = Math.max(0, tick);
        this.updatePlayhead();
        this.ensurePlayheadVisible(true);
        return;
      }
      var wasPlaying = this.isPlaying;
      if (wasPlaying) {
        this.stop();
      }
      this.playheadTick = Math.max(0, tick);
      this.updatePlayhead();
      this.ensurePlayheadVisible(true);
      if (wasPlaying) {
        this.play();
      }
    },

    stepPrev: function () {
      var info = tickToBarInfo(this.model, this.playheadTick);
      var targetBar = info.tickInBar > 0 ? info.bar : Math.max(0, info.bar - 1);
      this.seekTick(barStartTick(this.model, targetBar));
    },

    stepNext: function () {
      var info = tickToBarInfo(this.model, this.playheadTick);
      this.seekTick(barStartTick(this.model, info.bar + 1));
    },

    rewindToStart: function () {
      this.seekTick(0);
    },

    setFollow: function (enabled) {
      this.followPlayhead = Boolean(enabled);
      this.updateFollowVisual();
      if (this.followPlayhead) {
        this.followActiveBar(this.playheadTick, true, true);
      }
    },

    toggleFollow: function () {
      this.setFollow(!this.followPlayhead);
    },

    updateFollowVisual: function () {
      if (typeof document === 'undefined') { return; }
      var btn = document.getElementById('roll-follow');
      if (btn) {
        btn.classList.toggle('active', Boolean(this.followPlayhead));
      }
    },

    ensurePlayheadVisible: function (smooth) {
      this.followActiveBar(this.playheadTick, true, smooth);
    },

    followActiveBar: function (curTick, force, smooth) {
      if (!this.followPlayhead && !force) { return; }
      if (typeof document === 'undefined') { return; }
      var scrollEl = document.getElementById('roll-grid-scroll');
      if (!scrollEl) { return; }

      var cur = (curTick !== undefined) ? curTick : (this.playheadTick || 0);
      var curInfo = tickToBarInfo(this.model, cur);
      var playheadX = cur * this.tickWidth;
      var barWidth = curInfo.barLen * this.tickWidth;
      var activeBar = curInfo.bar;
      var barStartPx = curInfo.barStart * this.tickWidth;

      var viewW = scrollEl.clientWidth || 600;
      var curScroll = scrollEl.scrollLeft;
      var rightMargin = Math.min(barWidth, Math.max(60, viewW * 0.18));
      var rightThreshold = curScroll + viewW - rightMargin;
      var leftThreshold = curScroll - 10;

      if (playheadX >= rightThreshold || playheadX < leftThreshold || force) {
        var now = Date.now();
        if (!force) {
          if (now - (this._lastAutoScrollTime || 0) < 350) { return; }
          if (this._lastAutoScrollBar === activeBar && playheadX >= rightThreshold) { return; }
        }
        this._lastAutoScrollTime = now;
        this._lastAutoScrollBar = activeBar;

        var leadMargin = Math.min(60, barWidth * 0.4);
        var targetScroll = (barWidth > viewW * 0.5)
          ? Math.max(0, playheadX - leadMargin)
          : Math.max(0, barStartPx - leadMargin);

        if (Math.abs(targetScroll - curScroll) > 8) {
          var useSmooth = (smooth !== undefined) ? smooth : true;
          if (useSmooth && typeof scrollEl.scrollTo === 'function') {
            scrollEl.scrollTo({ left: targetScroll, behavior: 'smooth' });
          } else {
            scrollEl.scrollLeft = targetScroll;
          }
        }
      }
    },

    updatePlayhead: function (continuousTick) {
      if (typeof document === 'undefined') { return; }
      var playhead = document.getElementById('roll-playhead');
      var rulerPlayhead = document.getElementById('roll-ruler-playhead');
      var timeEl = document.getElementById('roll-time');
      var ticksPerBar = (this.model && this.model.ticksPerBar) || 16;
      var unitLength = (this.model && this.model.unitLength) || 16;
      var bpm = (this.model && this.model.bpm) || 120;
      var ticksPerBeat = Math.max(1, unitLength / 4);
      var secondsPerTick = (60 / bpm) / ticksPerBeat;

      var curTick = continuousTick !== undefined ? continuousTick : this.playheadTick;
      var left = curTick * this.tickWidth;

      if (playhead) {
        playhead.style.left = left + 'px';
      }
      if (rulerPlayhead) {
        rulerPlayhead.style.left = left + 'px';
      }
      this.paintContinue();

      if (this.followPlayhead && (this.isPlaying || this._following)) {
        this.followActiveBar(curTick, false, true);
      }

      if (timeEl) {
        var intTick = Math.max(0, Math.floor(curTick));
        var tInfo = tickToBarInfo(this.model, intTick);
        var beatsPerBar = (tInfo.meter && tInfo.meter.num) || 4;
        var barNum = tInfo.bar + 1;
        var beatNum = Math.floor(tInfo.tickInBar / Math.max(1, tInfo.barLen / beatsPerBar)) + 1;
        var totalSec = Math.floor(intTick * secondsPerTick);
        var mins = Math.floor(totalSec / 60);
        var secs = totalSec % 60;
        var timeStr = mins + ':' + (secs < 10 ? '0' : '') + secs;
        timeEl.textContent = barNum + '.' + beatNum + ' (' + timeStr + ')';
      }

      // Dancing ball & singing illumination
      var ballEl = document.getElementById('roll-dancing-ball');
      var activeVocalNote = null;
      if (this.model && this.model.notes) {
        for (var ni = 0; ni < this.model.notes.length; ni++) {
          var vn = this.model.notes[ni];
          if (vn.voice === 'Vocal' && curTick >= vn.startTick && curTick < (vn.startTick + vn.durationTicks)) {
            activeVocalNote = vn;
            break;
          }
        }
      }

      if (activeVocalNote) {
        var activeId = activeVocalNote.id;
        if (this._currentIlluminatedNoteId !== activeId) {
          if (this._currentIlluminatedNoteId !== null) {
            var prevLyr = document.querySelector('.roll-lyric-item.illuminated');
            if (prevLyr) { prevLyr.classList.remove('illuminated'); }
            var prevNote = document.querySelector('.roll-note.singing-now');
            if (prevNote) { prevNote.classList.remove('singing-now'); }
          }
          var curLyr = document.querySelector('.roll-lyric-item[data-note-id="' + activeId + '"]');
          if (curLyr) { curLyr.classList.add('illuminated'); }
          var curNote = document.querySelector('.roll-note[data-note-id="' + activeId + '"]');
          if (curNote) { curNote.classList.add('singing-now'); }
          this._currentIlluminatedNoteId = activeId;
        }

        if (ballEl && !this._sung) {
          if (this.isPlaying) {
            var dur = Math.max(1, activeVocalNote.durationTicks);
            var progress = (curTick - activeVocalNote.startTick) / dur;
            progress = Math.max(0, Math.min(1, progress));
            var noteLeft = activeVocalNote.startTick * this.tickWidth;
            var noteWidth = activeVocalNote.durationTicks * this.tickWidth;
            var pad = Math.min(10, noteWidth * 0.25);
            var ballX = (noteLeft + pad) + progress * Math.max(0, noteWidth - 2 * pad);
            var bounceY = 6 - Math.sin(progress * Math.PI) * 6;
            ballEl.style.transform = 'translate3d(' + ballX + 'px, ' + bounceY + 'px, 0)';
            ballEl.classList.remove('hidden');
          } else {
            ballEl.classList.add('hidden');
          }
        }
      } else {
        if (this._currentIlluminatedNoteId !== null) {
          var oldLyr = document.querySelector('.roll-lyric-item.illuminated');
          if (oldLyr) { oldLyr.classList.remove('illuminated'); }
          var oldNote = document.querySelector('.roll-note.singing-now');
          if (oldNote) { oldNote.classList.remove('singing-now'); }
          this._currentIlluminatedNoteId = null;
        }
        if (ballEl && !this._sung) {
          ballEl.classList.add('hidden');
        }
      }
      if (this._sung && this.isPlaying && this._alongAudio) { this.lightSung(this._alongAudio.currentTime); }

      if (this.isPlaying) {
        var scrollEl = document.getElementById('roll-grid-scroll');
        if (scrollEl) {
          var viewW = scrollEl.clientWidth || 600;
          var curScroll = scrollEl.scrollLeft;
          if (left > curScroll + viewW - 80) {
            scrollEl.scrollLeft = left - 60;
          } else if (left < curScroll) {
            scrollEl.scrollLeft = Math.max(0, left - 60);
          }
        }
      }
    },

    /* ------------------------------------------------ Score Gap Filling & Compaction */
    fillGapsFromChords: function (targetVoice) {
      if (!this.model) { return 0; }
      targetVoice = targetVoice || 'Ins';
      var maxBar = 0;
      for (var n = 0; n < this.model.notes.length; n++) {
        var note = this.model.notes[n];
        var endB = tickToBarInfo(this.model, note.startTick + note.durationTicks - 1).bar;
        if (endB > maxBar) { maxBar = endB; }
      }
      for (var c = 0; c < this.model.chords.length; c++) {
        if (this.model.chords[c].barIndex > maxBar) { maxBar = this.model.chords[c].barIndex; }
      }

      var chordsByBar = {};
      for (var ci = 0; ci < this.model.chords.length; ci++) {
        var ch = this.model.chords[ci];
        if (!chordsByBar[ch.barIndex]) { chordsByBar[ch.barIndex] = []; }
        var exists = false;
        for (var cbi = 0; cbi < chordsByBar[ch.barIndex].length; cbi++) {
          if (chordsByBar[ch.barIndex][cbi].tickInBar === ch.tickInBar && chordsByBar[ch.barIndex][cbi].name === ch.name) {
            exists = true;
            break;
          }
        }
        if (!exists) { chordsByBar[ch.barIndex].push(ch); }
      }

      var filledBars = 0;
      var nextId = Date.now();

      for (var b = 0; b <= maxBar; b++) {
        var hasNotes = false;
        for (var ni = 0; ni < this.model.notes.length; ni++) {
          var nt = this.model.notes[ni];
          if (nt.voice !== targetVoice) { continue; }
          var nStart = tickToBarInfo(this.model, nt.startTick).bar;
          var nEnd = tickToBarInfo(this.model, nt.startTick + nt.durationTicks - 1).bar;
          if (b >= nStart && b <= nEnd) {
            hasNotes = true;
            break;
          }
        }
        if (hasNotes) { continue; }

        var barChords = chordsByBar[b];
        if (!barChords || barChords.length === 0) {
          for (var pb = b - 1; pb >= 0; pb--) {
            if (chordsByBar[pb] && chordsByBar[pb].length > 0) {
              var lastKnown = chordsByBar[pb][chordsByBar[pb].length - 1];
              barChords = [{ barIndex: b, tickInBar: 0, name: lastKnown.name }];
              break;
            }
          }
        }
        if (!barChords || barChords.length === 0) { continue; }

        barChords.sort(function (x, y) { return x.tickInBar - y.tickInBar; });

        var bStartF = barStartTick(this.model, b);
        var bEndF = bStartF + barLengthAt(this.model, b);
        for (var bci = 0; bci < barChords.length; bci++) {
          var barCh = barChords[bci];
          var startT = bStartF + barCh.tickInBar;
          var nextT = (bci + 1 < barChords.length)
            ? (bStartF + barChords[bci + 1].tickInBar)
            : bEndF;
          var chDur = nextT - startT;
          var pitches = chordToMidiPitches(barCh.name);
          if (pitches.length === 0) { continue; }

          var bassPitch = pitches[0];
          var triadRoot = pitches[1];
          var triadThird = pitches[2] || (triadRoot + 4);
          var triadFifth = pitches[3] || (triadRoot + 7);

          if (chDur >= 16) {
            var pat16 = [bassPitch + 12, triadThird, triadFifth, triadThird];
            for (var p1 = 0; p1 < 4; p1++) {
              this.model.notes.push({
                id: nextId++,
                voice: targetVoice,
                pitch: pat16[p1],
                startTick: startT + (p1 * 4),
                durationTicks: 4,
                lyric: ''
              });
            }
          } else if (chDur >= 8) {
            var pat8 = [bassPitch + 12, triadFifth];
            for (var p2 = 0; p2 < 2; p2++) {
              this.model.notes.push({
                id: nextId++,
                voice: targetVoice,
                pitch: pat8[p2],
                startTick: startT + (p2 * 4),
                durationTicks: 4,
                lyric: ''
              });
            }
          } else {
            this.model.notes.push({
              id: nextId++,
              voice: targetVoice,
              pitch: bassPitch + 12,
              startTick: startT,
              durationTicks: chDur,
              lyric: ''
            });
          }
        }
        filledBars++;
      }

      if (filledBars > 0) {
        this.commitEdit();
        if (typeof window !== 'undefined' && window.toast) {
          window.toast(tn(filledBars, 'Harmonized {n} empty bar from chords in {targetVoice}', 'Harmonized {n} empty bars from chords in {targetVoice}', { targetVoice: targetVoice }));
        }
      } else {
        if (typeof window !== 'undefined' && window.toast) {
          window.toast(t('No empty bars found to harmonize in {targetVoice}', { targetVoice: targetVoice }));
        }
      }
      return filledBars;
    },

    compactEmptyBars: function () {
      if (!this.model) { return 0; }
      var maxBar = 0;
      for (var n = 0; n < this.model.notes.length; n++) {
        var note = this.model.notes[n];
        var endB = tickToBarInfo(this.model, note.startTick + note.durationTicks - 1).bar;
        if (endB > maxBar) { maxBar = endB; }
      }
      for (var c = 0; c < this.model.chords.length; c++) {
        if (this.model.chords[c].barIndex > maxBar) { maxBar = this.model.chords[c].barIndex; }
      }
      for (var s = 0; s < this.model.sections.length; s++) {
        if (this.model.sections[s].barIndex > maxBar) { maxBar = this.model.sections[s].barIndex; }
      }

      var emptyBars = [];
      for (var b = 0; b <= maxBar; b++) {
        var hasAnyNote = false;
        for (var ni = 0; ni < this.model.notes.length; ni++) {
          var nt = this.model.notes[ni];
          var nStart = tickToBarInfo(this.model, nt.startTick).bar;
          var nEnd = tickToBarInfo(this.model, nt.startTick + nt.durationTicks - 1).bar;
          if (b >= nStart && b <= nEnd) {
            hasAnyNote = true;
            break;
          }
        }
        if (!hasAnyNote) {
          emptyBars.push(b);
        }
      }

      if (emptyBars.length === 0) {
        if (typeof window !== 'undefined' && window.toast) {
          window.toast(t('No empty bars to compact'));
        }
        return 0;
      }

      emptyBars.sort(function (a, b) { return b - a; });

      for (var ei = 0; ei < emptyBars.length; ei++) {
        var eb = emptyBars[ei];
        var shiftTicks = barLengthAt(this.model, eb);
        var bStartTick = barStartTick(this.model, eb);

        for (var nIdx = 0; nIdx < this.model.notes.length; nIdx++) {
          if (this.model.notes[nIdx].startTick >= (bStartTick + shiftTicks)) {
            this.model.notes[nIdx].startTick -= shiftTicks;
          }
        }

        this.model.chords = this.model.chords.filter(function (ch) { return ch.barIndex !== eb; });
        for (var chIdx = 0; chIdx < this.model.chords.length; chIdx++) {
          if (this.model.chords[chIdx].barIndex > eb) {
            this.model.chords[chIdx].barIndex -= 1;
          }
        }

        // A section none of whose bars are left goes: its name on the bar after would have that bar written twice.
        var onNext = this.model.sections.some(function (sec) { return sec.barIndex === eb + 1; });
        if (onNext || eb === maxBar) { this.model.sections = this.model.sections.filter(function (sec) { return sec.barIndex !== eb; }); }
        maxBar -= 1;
        for (var sIdx = 0; sIdx < this.model.sections.length; sIdx++) {
          if (this.model.sections[sIdx].barIndex > eb) {
            this.model.sections[sIdx].barIndex -= 1;
          }
        }

        if (this.model.barMeters) {
          var nextMeters = {};
          for (var mk in this.model.barMeters) {
            if (!Object.prototype.hasOwnProperty.call(this.model.barMeters, mk)) { continue; }
            var mi = parseInt(mk, 10);
            if (mi < eb) { nextMeters[mi] = this.model.barMeters[mk]; }
            else if (mi > eb) { nextMeters[mi - 1] = this.model.barMeters[mk]; }
          }
          this.model.barMeters = nextMeters;
        }
      }

      this.commitEdit();
      if (typeof window !== 'undefined' && window.toast) {
        window.toast(tn(emptyBars.length, 'Removed {n} empty bar and compacted score', 'Removed {n} empty bars and compacted score'));
      }
      return emptyBars.length;
    },

    /* ------------------------------------------------ Lyrics Management */
    editLyricForNote: function (noteId) {
      if (!this.model) { return; }
      var self = this;
      var note = this.findNote(noteId);
      if (!note || note.voice !== 'Vocal') { return; }
      var words = 1;
      this.typeHere(document.getElementById('roll-lyrics-items'), note.startTick * this.tickWidth, 150, note.lyric || '',
        t('Word, or a line for the notes after it too'), function (typed) { words = self.setLyric(noteId, typed); }, function () {
          var line = self.model.notes.filter(function (n) { return n.voice === 'Vocal'; }).sort(function (a, b) { return a.startTick - b.startTick; });
          var next = line[line.map(function (n) { return n.id; }).indexOf(noteId) + words];
          if (next) { self.scrollToTick(next.startTick); self.editLyricForNote(next.id); }
        });
    },

    /* What a note sings: one word or syllable, or several for it and the notes after it.  Answers how many notes that was. */
    setLyric: function (noteId, entered) {
      var note = this.findNote(noteId);
      if (!entered) {
        delete note.lyric;
        this.commitEdit();
        return 1;
      }

      var tokRe = /([^\s-]+-?|\*|_)/g;
      var tokens = [];
      var tm;
      while ((tm = tokRe.exec(entered)) !== null) {
        var tok = tm[1].trim();
        if (tok && tok !== '-') {
          tokens.push(tok);
        }
      }

      if (tokens.length <= 1) {
        if (entered === '*' || entered === '_') {
          delete note.lyric;
        } else {
          note.lyric = entered;
        }
        this.commitEdit();
        return 1;
      }

      // Distribute multiple tokens across subsequent vocal notes
      var vocalNotes = this.model.notes.filter(function (n) { return n.voice === 'Vocal'; });
      vocalNotes.sort(function (a, b) { return a.startTick - b.startTick; });
      var startIdx = -1;
      for (var vi = 0; vi < vocalNotes.length; vi++) {
        if (vocalNotes[vi].id === note.id) {
          startIdx = vi;
          break;
        }
      }

      if (startIdx !== -1) {
        for (var t = 0; t < tokens.length && (startIdx + t) < vocalNotes.length; t++) {
          var targetNote = vocalNotes[startIdx + t];
          var tokenVal = tokens[t];
          if (tokenVal === '*' || tokenVal === '_') {
            delete targetNote.lyric;
          } else {
            targetNote.lyric = tokenVal;
          }
        }
      } else {
        note.lyric = tokens[0];
      }

      this.commitEdit();
      return tokens.length;
    },

    editSelectedNoteLyric: function () {
      var id = (this.selectedNoteIds && this.selectedNoteIds.length > 0) ? this.selectedNoteIds[0] : this.selectedNoteId;
      if (!id) { return; }
      this.scrollToTick(this.findNote(id).startTick);
      this.editLyricForNote(id);
    },

    matchSongLyrics: function (explicitLyrics, silent) {
      if (!this.model) { return; }
      var lyricsText = explicitLyrics;
      if (typeof lyricsText !== 'string') {
        var bigLyricsEl = document.getElementById('lyrics-big');
        var stdLyricsEl = document.getElementById('lyrics');
        if (bigLyricsEl && bigLyricsEl.value && bigLyricsEl.value.trim()) {
          lyricsText = bigLyricsEl.value.trim();
        } else if (stdLyricsEl && stdLyricsEl.value && stdLyricsEl.value.trim()) {
          lyricsText = stdLyricsEl.value.trim();
        }
      }

      if (!lyricsText || !lyricsText.trim()) {
        if (silent) { return; }
        // Nothing to match yet: the song's words are typed in their own window.
        if (typeof global.openLyricsEditor === 'function') {
          global.openLyricsEditor();
          if (global.toast) { global.toast(t('Type or paste the words, then press Match Lyrics again')); }
        }
        return;
      }

      var vocalNotes = this.model.notes.filter(function (n) { return n.voice === 'Vocal'; });
      if (vocalNotes.length === 0) {
        if (!silent && window.alert) { window.alert(t('No Vocal notes in this score to match lyrics to.')); }
        return;
      }
      vocalNotes.sort(function (a, b) { return a.startTick - b.startTick; });

      var lyricSections = sungSections(extractLyricsSections(lyricsText));
      var ticksPerBar = this.model.ticksPerBar || 16;
      var perSixteenth = 16 / (this.model.unitLength || 16);     // a tick of this score, in sixteenths
      var assignedCount = 0;

      // Group vocal notes by score section, ignoring stray 1-3 note bleeds in instrumental sections
      // (matches aligner.py's MIN_SUNG_NOTES = 4).
      var MIN_SUNG_NOTES = 4;
      for (var ci = 0; ci < vocalNotes.length; ci++) { delete vocalNotes[ci].lyric; }
      var scoreSections = this.model.sections.slice().sort(function (a, b) { return a.barIndex - b.barIndex; });
      var vocalScoreSections = [];

      for (var si = 0; si < scoreSections.length; si++) {
        var sSec = scoreSections[si];
        var nextBar = (si + 1 < scoreSections.length) ? scoreSections[si + 1].barIndex : Infinity;
        var startTick = barStartTick(this.model, sSec.barIndex);
        var endTick = isFinite(nextBar) ? barStartTick(this.model, nextBar) : Infinity;

        startTick = pickupBefore(vocalNotes, startTick, ticksPerBar, perSixteenth);
        endTick = isFinite(endTick) ? pickupBefore(vocalNotes, endTick, ticksPerBar, perSixteenth) : endTick;

        var secNotes = vocalNotes.filter(function (n) {
          return n.startTick >= startTick && n.startTick < endTick;
        });
        if (secNotes.length >= MIN_SUNG_NOTES || (secNotes.length > 0 && scoreSections.length === 1)) {
          vocalScoreSections.push({
            barIndex: sSec.barIndex,
            text: sSec.text,
            notes: secNotes
          });
        }
      }

      // If the score has fewer vocal sections than the lyrics, subdivide coarse sections at vocal pauses
      if (vocalScoreSections.length > 0 && vocalScoreSections.length < lyricSections.length) {
        var refinedSections = [];
        for (var vi = 0; vi < vocalScoreSections.length; vi++) {
          var secItem = vocalScoreSections[vi];
          var notes = secItem.notes;
          var splits = [0];
          var lastB = tickToBarInfo(this.model, notes[0].startTick).bar;
          for (var ni = 0; ni < notes.length - 1; ni++) {
            var e1 = notes[ni].startTick + notes[ni].durationTicks;
            var s2 = notes[ni + 1].startTick;
            var gap = (s2 - e1) * perSixteenth;
            var b2 = tickToBarInfo(this.model, s2).bar;
            if ((gap >= 5 || (b2 - lastB) >= 14) && (b2 - lastB) >= 6) {
              splits.push(ni + 1);
              lastB = b2;
            }
          }
          splits.push(notes.length);
          if (splits.length > 2) {
            for (var sp = 0; sp < splits.length - 1; sp++) {
              var subNotes = notes.slice(splits[sp], splits[sp + 1]);
              if (subNotes.length > 0) {
                var subBar = tickToBarInfo(this.model, subNotes[0].startTick).bar;
                refinedSections.push({
                  barIndex: subBar,
                  text: sp === 0 ? secItem.text : "% verse",
                  notes: subNotes
                });
              }
            }
          } else {
            refinedSections.push(secItem);
          }
        }
        // The finer division is only for counting and sharing out the words here.  It used to be written into the
        // score as well, as new "% verse" lines, so matching the lyrics changed the song's sections.
        if (refinedSections.length > vocalScoreSections.length) {
          vocalScoreSections = refinedSections;
        }
      }

      // The same count of sections can still be out of step: a heard line that runs across a section's end is filed
      // under the next one, so one section has more words than its notes and the one before it is left short.  A
      // section whose words cannot fit its notes is that sign, and the words are then fitted to the whole melody.
      var overflow = vocalScoreSections.length === lyricSections.length && lyricSections.some(function (ls, i) {
        return tokenizeLyricLines(ls.lines).length > vocalScoreSections[i].notes.length;
      });
      if (vocalScoreSections.length > 0 && lyricSections.length > 0 && (vocalScoreSections.length !== lyricSections.length || overflow)) {
        // The score's sections are the plan's or the transcriber's and the lyrics' are their headings, and they
        // rarely agree.  Sharing the lyric sections out by count puts a line in the wrong place and every later
        // one follows, so the words are fitted to the whole melody at once, as the server does.
        var everyLine = [];
        for (var esi = 0; esi < lyricSections.length; esi++) { everyLine = everyLine.concat(lyricSections[esi].lines); }
        var sungNotes = [];
        for (var sni = 0; sni < vocalScoreSections.length; sni++) { sungNotes = sungNotes.concat(vocalScoreSections[sni].notes); }
        assignedCount += fitWordsToMelody(everyLine, sungNotes.length ? sungNotes : vocalNotes, ticksPerBar, perSixteenth, this.model);
      } else if (vocalScoreSections.length > 0 && lyricSections.length > 0) {
        // Chronological alignment: assign lyric sections monotonically to vocal score sections
        var currLyricIdx = 0;
        var numScore = vocalScoreSections.length;
        var numLyric = lyricSections.length;

        for (var vsi = 0; vsi < numScore; vsi++) {
          var targetSec = vocalScoreSections[vsi];
          var targetNotes = targetSec.notes;
          if (!targetNotes || targetNotes.length === 0) { continue; }

          var remScore = numScore - vsi;
          var remLyric = numLyric - currLyricIdx;

          if (remLyric <= 0) {
            for (var ek = 0; ek < targetNotes.length; ek++) { delete targetNotes[ek].lyric; }
            continue;
          }

          var linesToAssign = [];
          if (remScore <= 1) {
            for (var li = currLyricIdx; li < numLyric; li++) {
              linesToAssign = linesToAssign.concat(lyricSections[li].lines);
            }
            currLyricIdx = numLyric;
          } else if (remScore <= remLyric) {
            var takeCount = Math.floor(remLyric / remScore);
            for (var li2 = currLyricIdx; li2 < currLyricIdx + takeCount; li2++) {
              linesToAssign = linesToAssign.concat(lyricSections[li2].lines);
            }
            currLyricIdx += takeCount;
          } else {
            linesToAssign = lyricSections[currLyricIdx].lines;
            currLyricIdx++;
          }

          if (linesToAssign.length > 0) {
            assignedCount += assignLyricsToVocalNotes(linesToAssign, targetNotes, ticksPerBar);
          }
        }
      }

      // If section-by-section didn't assign any notes, do phrase-aware global match
      if (assignedCount === 0) {
        var allLines = [];
        for (var lsi = 0; lsi < lyricSections.length; lsi++) {
          allLines = allLines.concat(lyricSections[lsi].lines);
        }
        assignedCount += assignLyricsToVocalNotes(allLines, vocalNotes, ticksPerBar);
      }

      // Silent auto-match on open only populates the roll's view without rewriting #abc or dirtying the score.
      if (silent) {
        this.renderAll();
      } else {
        this.commitEdit();
      }
      if (!silent && global.toast) {
        global.toast(t('Matched {assignedCount} lyric words to vocal notes', { assignedCount: assignedCount }));
      }
    },

    /* Match to the take: the lyrics put on the notes they are sung on, by when Whisper heard each word in the take's
       vocal (`heard`: [[start, end, word], ...], seconds), the score's ticks turned into the take's seconds by its own
       beats (`beats`, as Play with the take uses them; _timeMap).  Uses phrase-contiguous word alignment, transfers
       times to misheard words sandwiched between matched anchors, distributes multi-syllable words across [start, end],
       and snaps small timing jitter or missed words to rests and barlines (matching aligner.place_heard_words). */
    matchToHeard: function (heard, lyricsText, beats, far, silent) {
      if (!this.model || !heard || !heard.length) { return 0; }
      var vocalNotes = this.model.notes.filter(function (n) { return n.voice === 'Vocal'; });
      vocalNotes.sort(function (a, b) { return a.startTick - b.startTick; });
      if (!vocalNotes.length) { return 0; }
      var map = this._timeMap(beats, true);   // the take's own timing, as Play with the take hears it
      var ticksPerBar = this.model.ticksPerBar || 16;
      var perSixteenth = 16 / (this.model.unitLength || 16);
      function norm(s) { return String(s || '').toLowerCase().replace(/\u2019/g, "'").replace(/[^a-z']/g, '').replace(/^'+|'+$/g, ''); }

      // The lyric words, each with its syllables as the score's word lines write them.  Parenthesized spans are kept
      // as optional words (inParen = true) so sung echoes with transcribed notes show in parentheses while spoken
      // lines over rests drop cleanly (matching aligner.place_heard_words).
      var lines = [];
      var owners = [];
      sungSections(extractLyricsSections(lyricsText || '')).forEach(function (s, si) {
        lines = lines.concat(s.lines);
        for (var oi = 0; oi < s.lines.length; oi++) { owners.push(si); }
      });
      var words = [];
      lines.forEach(function (line, li) {
        var lineWords = [];
        var spanSeq = 0;
        var segs = String(line || '').split(/(\([^)]*\))/);
        for (var sgi = 0; sgi < segs.length; sgi++) {
          var seg = segs[sgi];
          if (!seg) { continue; }
          var inParen = seg.charAt(0) === '(' && seg.charAt(seg.length - 1) === ')';
          var body = inParen ? seg.slice(1, -1) : seg;
          var spanId = inParen ? (li + ':' + (spanSeq++)) : null;
          var wre = /([^\s-]+-?)/g;
          var wm;
          while ((wm = wre.exec(body)) !== null) {
            var rawTok = wm[1].trim();
            if (!rawTok || rawTok === '-') { continue; }
            var syls = splitWordSyllables(rawTok);
            if (!syls.length) { continue; }
            lineWords.push({
              sylls: syls.slice(),
              text: syls.map(function (x) { return x.replace(/-$/, ''); }).join(''),
              line: li,
              inParen: inParen,
              parenSpan: spanId,
              lineStart: false,
              lineEnd: false
            });
          }
        }
        if (lineWords.length) {
          lineWords[0].lineStart = true;
          lineWords[lineWords.length - 1].lineEnd = true;
          for (var lwi = 0; lwi < lineWords.length; lwi++) { words.push(lineWords[lwi]); }
        }
      });
      words.forEach(function (w) {
        w.key = norm(w.text);
        var lastS = w.sylls[w.sylls.length - 1].replace(/[-)]+$/, '');
        w.punct = /[,.;:!?]$/.test(lastS);
      });
      var said = [];
      for (var hi = 0; hi < heard.length; hi++) {
        var h = heard[hi];
        var st = Number(h[0]), en = Number(h[1]), key = norm(h[2]);
        if (key && isFinite(st)) { said.push({ t: st, end: isFinite(en) ? Math.max(st, en) : st, key: key }); }
      }
      if (!words.length || !said.length) { return 0; }

      // Fuzzy word match (aligner._same_word).
      function same(a, b) {
        if (a === b) { return true; }
        if (!a || !b) { return false; }
        if ((/in$/.test(a) && b === a + 'g') || (/in$/.test(b) && a === b + 'g')) { return true; }
        if (a.length < 3 || b.length < 3) { return false; }
        if ((/y$/.test(a) && b === a.slice(0, -1) + 'ied') || (/y$/.test(b) && a === b.slice(0, -1) + 'ied')) { return true; }
        if (a.length < 4 || b.length < 4) { return false; }
        var n = 0;
        while (n < a.length && n < b.length && a[n] === b[n]) { n++; }
        if (n >= Math.min(a.length, b.length) - 1) { return true; }
        if (Math.abs(a.length - b.length) <= 1) {
          if (a.length === b.length) {
            var d = 0;
            for (var k = 0; k < a.length; k++) { if (a[k] !== b[k]) { d++; if (d > 1) { return false; } } }
            return d === 1;
          }
          var sh = a.length < b.length ? a : b;
          var lg = a.length < b.length ? b : a;
          var i = 0, j = 0, diffs = 0;
          while (i < sh.length && j < lg.length) {
            if (sh[i] === lg[j]) { i++; j++; }
            else { diffs++; j++; if (diffs > 1) { return false; } }
          }
          return diffs <= 1;
        }
        return false;
      }

      // Phrase-contiguous monotonic word alignment (aligner.align_word_keys).
      var W = words.length, H = said.length;
      var NEG = -1000000000;
      var M = new Array(W + 1), Sd = new Array(W + 1);
      for (var a = 0; a <= W; a++) { M[a] = new Int32Array(H + 1).fill(NEG); Sd[a] = new Int32Array(H + 1); }
      for (a = W - 1; a >= 0; a--) {
        var wk = words[a].key, Ma = M[a], Sa = Sd[a], Ma1 = M[a + 1], Sa1 = Sd[a + 1];
        for (var b = H - 1; b >= 0; b--) {
          var hk = said[b].key;
          var best = Sa1[b] >= Sa[b + 1] ? Sa1[b] : Sa[b + 1];
          if (wk === hk || same(wk, hk)) {
            var base = wk === hk ? 20 : 14;
            var cont = Ma1[b + 1] > NEG / 2 ? Ma1[b + 1] + 8 : NEG;
            var after = cont > Sa1[b + 1] ? cont : Sa1[b + 1];
            var mv = base + after;
            Ma[b] = mv;
            if (mv > best) { best = mv; }
          }
          Sa[b] = best;
        }
      }
      var pairs = [];
      a = 0; b = 0;
      var inRun = false;
      while (a < W && b < H) {
        var take = false;
        if (M[a][b] > NEG / 2) {
          if (inRun && M[a][b] + 8 >= Sd[a][b]) { take = true; }
          else if (!inRun && M[a][b] === Sd[a][b]) { take = true; }
        }
        if (take) {
          pairs.push([a, b]);
          inRun = (a + 1 < W && b + 1 < H && M[a + 1][b + 1] > NEG / 2 && M[a + 1][b + 1] + 8 >= Sd[a + 1][b + 1]);
          a++; b++;
        } else if (Sd[a + 1][b] >= Sd[a][b + 1]) {
          inRun = false; a++;
        } else {
          inRun = false; b++;
        }
      }
      if (!pairs.length) { return 0; }

      // Solve opening anchor (empty intro bars) and post-interlude anchors (>= 16-beat instrumental breaks where a
      // render may add or drop bars), mirroring aligner.solve_beat_anchors.
      var hasExplicitAnchors = Boolean(beats && !Array.isArray(beats) && Array.isArray(beats.anchors) && beats.anchors.length);
      if (!hasExplicitAnchors && map.beats && map.beats.length > 1 && pairs.length >= 3) {
        var bpbA = map.beatsPerBar;
        var defAnc = map.anchor;
        var baseAnc = defAnc;
        var matchedW = pairs.map(function (p) {
          var sw = said[p[1]];
          return [sw.t, Math.max(sw.t + 0.15, sw.end)];
        });
        var selfRoll = this;
        var hasExplicitSingle = Boolean(beats && !Array.isArray(beats) && typeof beats.anchor === 'number' && isFinite(beats.anchor));
        function scoreNotesAgainstAnchor(noteSlice, anc, restrictWindow) {
          var cm = selfRoll._timeMap({ beats: map.beats, anchor: anc }, true);
          var gTimes = new Array(noteSlice.length);
          var t0 = Infinity, t1 = -Infinity;
          for (var gi = 0; gi < noteSlice.length; gi++) {
            var gs = cm.toAudio(noteSlice[gi].startTick);
            var ge = Math.max(gs + 0.15, cm.toAudio(noteSlice[gi].startTick + noteSlice[gi].durationTicks));
            gTimes[gi] = [gs, ge];
            if (gs < t0) { t0 = gs; }
            if (ge > t1) { t1 = ge; }
          }
          var subW = matchedW;
          if (restrictWindow) {
            t0 -= 2.0; t1 += 2.0;
            subW = matchedW.filter(function (w) { return w[1] >= t0 && w[0] <= t1; });
            if (subW.length < 4) { return { sc: -1e9, iou: 0 }; }
          } else {
            if (matchedW[0][0] < t0) { t0 = matchedW[0][0]; }
            if (matchedW[matchedW.length - 1][1] > t1) { t1 = matchedW[matchedW.length - 1][1]; }
          }
          var nb = Math.max(1, Math.floor((t1 - t0) / 0.2) + 2);
          if (nb > 25000) { return { sc: -1e9, iou: 0 }; }
          var gBin = new Uint8Array(nb), wBin = new Uint8Array(nb);
          for (var gi2 = 0; gi2 < gTimes.length; gi2++) {
            var lo = Math.max(0, Math.floor((gTimes[gi2][0] - 0.15 - t0) / 0.2));
            var hi = Math.min(nb, Math.floor((gTimes[gi2][1] + 0.15 - t0) / 0.2) + 1);
            for (var bi = lo; bi < hi; bi++) { gBin[bi] = 1; }
          }
          for (var wi = 0; wi < subW.length; wi++) {
            var wlo = Math.max(0, Math.floor((subW[wi][0] - 0.15 - t0) / 0.2));
            var whi = Math.min(nb, Math.floor((subW[wi][1] + 0.15 - t0) / 0.2) + 1);
            for (var wbi = wlo; wbi < whi; wbi++) { wBin[wbi] = 1; }
          }
          var inter = 0, union = 0;
          for (var u = 0; u < nb; u++) {
            if (gBin[u] && wBin[u]) { inter++; }
            if (gBin[u] || wBin[u]) { union++; }
          }
          var iou = union ? (inter / union) : 0;
          var firstN = Math.min(5, gTimes.length);
          var firstErr = 0;
          for (var fi = 0; fi < firstN; fi++) {
            var ft = gTimes[fi][0], bestD = Infinity;
            for (var wi2 = 0; wi2 < subW.length; wi2++) {
              var dd = Math.abs(ft - subW[wi2][0]);
              if (dd < bestD) { bestD = dd; }
            }
            firstErr += bestD;
          }
          firstErr /= firstN;
          return { sc: iou - 0.15 * Math.min(3.0, firstErr), iou: iou };
        }
        if (!hasExplicitSingle && defAnc >= bpbA) {
          var candMap = {};
          candMap[0] = true; candMap[defAnc] = true;
          for (var stp = 0; stp <= defAnc; stp += bpbA) { candMap[stp] = true; }
          for (var ad = defAnc - bpbA; ad > 0; ad -= bpbA) { candMap[ad] = true; }
          var candsA = Object.keys(candMap).map(Number).sort(function (x, y) { return x - y; });
          var defRes = scoreNotesAgainstAnchor(vocalNotes, defAnc, false);
          var bestAnc = defAnc, bestScore = defRes.sc;
          for (var ciA = 0; ciA < candsA.length; ciA++) {
            if (candsA[ciA] === defAnc) { continue; }
            var rA = scoreNotesAgainstAnchor(vocalNotes, candsA[ciA], false);
            if (rA.sc > bestScore) { bestScore = rA.sc; bestAnc = candsA[ciA]; }
          }
          if (bestAnc !== defAnc && bestScore > defRes.sc + 0.05) { baseAnc = bestAnc; }
        }
        // Check post-interlude islands separated by >= 16 beats (64 sixteenths).
        var islands = [[vocalNotes[0]]];
        for (var viI = 1; viI < vocalNotes.length; viI++) {
          var prevN = islands[islands.length - 1][islands[islands.length - 1].length - 1];
          var gapSix = (vocalNotes[viI].startTick - (prevN.startTick + prevN.durationTicks)) * perSixteenth;
          if (gapSix >= 64.0) { islands.push([vocalNotes[viI]]); }
          else { islands[islands.length - 1].push(vocalNotes[viI]); }
        }
        islands = islands.filter(function (isl) { return isl.length >= 8; });
        var solvedKnots = null;
        if (islands.length >= 2 && pairs.length >= 6) {
          var curAnc = baseAnc, warped = false, knotsOut = [];
          var maxShift = Math.min(8, Math.max(4, 4 * bpbA));
          var tpbBeat = Math.max(1, Math.round((this.model.unitLength || 16) / 4));
          for (var ii = 0; ii < islands.length; ii++) {
            var isl = islands[ii];
            var s0 = Math.round((isl[0].startTick / tpbBeat) * 100) / 100;
            var lastN = isl[isl.length - 1];
            var s1 = Math.round(((lastN.startTick + lastN.durationTicks) / tpbBeat) * 100) / 100;
            if (ii === 0) { knotsOut.push([s1, curAnc]); continue; }
            var curR = scoreNotesAgainstAnchor(isl, curAnc, true);
            var bAnc = curAnc, bSc = curR.sc, bIou = curR.iou;
            for (var delta = -maxShift; delta <= maxShift; delta += bpbA) {
              if (delta === 0) { continue; }
              var cR = scoreNotesAgainstAnchor(isl, curAnc + delta, true);
              if (cR.sc > bSc) { bSc = cR.sc; bAnc = curAnc + delta; bIou = cR.iou; }
            }
            if (bAnc !== curAnc && bSc > curR.sc + 0.12 && bIou > curR.iou + 0.12) {
              curAnc = bAnc;
              warped = true;
              knotsOut.push([s0, curAnc]);
              knotsOut.push([s1, curAnc]);
            } else {
              knotsOut[knotsOut.length - 1][0] = s1;
            }
          }
          if (warped) { solvedKnots = knotsOut; }
        }
        if (solvedKnots) {
          map = this._timeMap({ beats: map.beats, anchors: solvedKnots }, true);
          if (this._along && this._along.beats && !Array.isArray(this._along.beats)) {
            this._along.beats.anchor = solvedKnots[0][1];
            this._along.beats.anchors = solvedKnots;
          }
        } else if (baseAnc !== defAnc) {
          map = this._timeMap({ beats: map.beats, anchor: baseAnc }, true);
          if (this._along && this._along.beats && !Array.isArray(this._along.beats)) {
            this._along.beats.anchor = baseAnc;
          }
        }
      }

      var noteTimes = vocalNotes.map(function (n) { return map.toAudio(n.startTick); });
      var tLo = noteTimes[0] - 4.0, tHi = noteTimes[noteTimes.length - 1] + 4.0;
      var filtered = [];
      for (var pi = 0; pi < pairs.length; pi++) {
        var stTime = said[pairs[pi][1]].t;
        // Binary search for nearest vocal note to discard isolated hallucinations inside instrumental breaks too.
        var bLo = 0, bHi = noteTimes.length;
        while (bLo < bHi) {
          var bMid = (bLo + bHi) >> 1;
          if (noteTimes[bMid] < stTime) { bLo = bMid + 1; } else { bHi = bMid; }
        }
        var nearestDist = Math.min(
          bLo < noteTimes.length ? Math.abs(stTime - noteTimes[bLo]) : Infinity,
          bLo > 0 ? Math.abs(stTime - noteTimes[bLo - 1]) : Infinity
        );
        if (nearestDist > 4.0) {
          var nearPrev = pi > 0 && (pairs[pi][0] - pairs[pi - 1][0] <= 2 && pairs[pi][1] - pairs[pi - 1][1] <= 2);
          var nearNext = pi + 1 < pairs.length && (pairs[pi + 1][0] - pairs[pi][0] <= 2 && pairs[pi + 1][1] - pairs[pi][1] <= 2);
          if (!nearPrev && !nearNext) { continue; }
        }
        filtered.push(pairs[pi]);
      }
      pairs = filtered;
      // Drop spurious isolated single-word anchors (mirroring aligner.place_heard_words).
      var prunedChanged = true;
      while (prunedChanged) {
        prunedChanged = false;
        var keptPairs = [];
        var np = pairs.length;
        for (pi = 0; pi < np; pi++) {
          var pa = pairs[pi][0], pb = pairs[pi][1];
          var isExact = words[pa].key === said[pb].key;
          var adjPrev = pi > 0 && (pa - pairs[pi - 1][0] === 1 && pb - pairs[pi - 1][1] === 1 &&
            words[pa].line === words[pairs[pi - 1][0]].line);
          var adjNext = pi + 1 < np && (pairs[pi + 1][0] - pa === 1 && pairs[pi + 1][1] - pb === 1 &&
            words[pa].line === words[pairs[pi + 1][0]].line);
          var nPrev = pi > 0 && (pa - pairs[pi - 1][0] <= 2 && pb - pairs[pi - 1][1] <= 2);
          var nNext = pi + 1 < np && (pairs[pi + 1][0] - pa <= 2 && pairs[pi + 1][1] - pb <= 2);
          if (!isExact && !(adjPrev || adjNext)) {
            prunedChanged = true;
            continue;
          }
          if (!nPrev && !nNext) {
            var daP = pi > 0 ? (pa - pairs[pi - 1][0] - 1) : pa;
            var dbP = pi > 0 ? (pb - pairs[pi - 1][1] - 1) : pb;
            var daN = pi + 1 < np ? (pairs[pi + 1][0] - pa - 1) : (words.length - 1 - pa);
            var dbN = pi + 1 < np ? (pairs[pi + 1][1] - pb - 1) : (said.length - 1 - pb);
            if ((Math.max(daP, dbP) >= 5 && Math.max(daN, dbN) >= 5) ||
                ((daP >= 6 || daN >= 6) && words[pa].key.length <= 4)) {
              prunedChanged = true;
              continue;
            }
          }
          keptPairs.push(pairs[pi]);
        }
        pairs = keptPairs;
      }
      for (pi = 0; pi < pairs.length; pi++) {
        words[pairs[pi][0]].at = said[pairs[pi][1]].t;
        words[pairs[pi][0]].end = said[pairs[pi][1]].end;
        words[pairs[pi][0]].conf = 1.0;
      }
      // Misheard leading words before the first anchor (aligner.place_heard_words).
      if (pairs.length) {
        var fa1 = pairs[0][0], fb1 = pairs[0][1];
        if (fa1 > 0 && fa1 <= 4 && fb1 > 0 && (said[fb1].t - said[0].end) <= Math.max(8.0, 2.5 * fa1) &&
            (fa1 === fb1 || (fa1 >= 2 && Math.abs(fa1 - fb1) <= 1 && fb1 >= 0.6 * fa1))) {
          var lLo = 0, lHi = noteTimes.length;
          while (lLo < lHi) {
            var lMid = (lLo + lHi) >> 1;
            if (noteTimes[lMid] < said[0].t) { lLo = lMid + 1; } else { lHi = lMid; }
          }
          var leadNear = Math.min(
            lLo < noteTimes.length ? Math.abs(said[0].t - noteTimes[lLo]) : Infinity,
            lLo > 0 ? Math.abs(said[0].t - noteTimes[lLo - 1]) : Infinity
          );
          if (leadNear <= 1.5) {
            for (var lk = 0; lk < fa1; lk++) {
              var lhIdx = Math.min(fb1 - 1, Math.round(lk * fb1 / fa1));
              words[lk].at = said[lhIdx].t;
              words[lk].end = said[lhIdx].end;
              words[lk].conf = 0.75;
            }
          }
        }
      }
      // Sandwiched misheard-word timing transfer (aligner.place_heard_words).
      for (pi = 0; pi < pairs.length - 1; pi++) {
        var a0 = pairs[pi][0], b0 = pairs[pi][1], a1 = pairs[pi + 1][0], b1 = pairs[pi + 1][1];
        var da = a1 - a0 - 1, db = b1 - b0 - 1;
        if (da > 0 && db > 0 && (said[b1].t - said[b0].end) <= Math.max(8.0, 2.5 * da) &&
            (da === db || (da >= 2 && Math.abs(da - db) <= 1 && db >= 0.6 * da))) {
          for (var k = 0; k < da; k++) {
            var hIdx = b0 + 1 + Math.min(db - 1, Math.round(k * db / da));
            words[a0 + 1 + k].at = said[hIdx].t;
            words[a0 + 1 + k].end = said[hIdx].end;
            words[a0 + 1 + k].conf = 0.75;
          }
        }
      }
      if (!words.some(function (w) { return w.at !== undefined; })) { return 0; }

      // Keep or drop completely unheard lines whole; drop multi-line skipped blocks cleanly (aligner.place_heard_words).
      var lineStats = {};
      var lineOrder = [];
      for (var wi = 0; wi < words.length; wi++) {
        var wLine = words[wi].line;
        if (!lineStats[wLine]) {
          lineStats[wLine] = { cnt: 0, hrd: 0, inp: false };
          lineOrder.push(wLine);
        }
        lineStats[wLine].cnt++;
        if ((words[wi].conf || 0) > 0) { lineStats[wLine].hrd++; }
        if (words[wi].inParen) { lineStats[wLine].inp = true; }
      }
      lineOrder.sort(function (a, b) { return a - b; });
      var unheardLines = {};
      var skippedBlockLines = {};
      var runLines = [];
      var runWords = 0;
      for (var loi = 0; loi < lineOrder.length; loi++) {
        var ln = lineOrder[loi];
        var lsInfo = lineStats[ln];
        if (lsInfo.hrd === 0 && lsInfo.cnt >= 3 && !lsInfo.inp) { unheardLines[ln] = true; }
        if (lsInfo.hrd === 0 && !lsInfo.inp && lsInfo.cnt >= 2) {
          runLines.push(ln);
          runWords += lsInfo.cnt;
        } else {
          if (runLines.length >= 2 && runWords >= 10) {
            for (var rli = 0; rli < runLines.length; rli++) { skippedBlockLines[runLines[rli]] = true; }
          }
          runLines = [];
          runWords = 0;
        }
      }
      if (runLines.length >= 2 && runWords >= 10) {
        for (var rli2 = 0; rli2 < runLines.length; rli2++) { skippedBlockLines[runLines[rli2]] = true; }
      }

      var CAP = 1.5, GAP = 0.01, WORD_GAP = 0.25, DROP = 0.9;
      var sylls = [];
      var lineFirstSyll = {};
      var lineLastWordIdx = {};
      for (wi = 0; wi < words.length; wi++) { lineLastWordIdx[words[wi].line] = wi; }
      words.forEach(function (w, wIdx) {
        var from = sylls.length;
        var ln = w.line;
        if (lineFirstSyll[ln] === undefined) { lineFirstSyll[ln] = from; }
        var conf = w.conf || 0;
        var inParen = Boolean(w.inParen);
        var m = w.sylls.length;
        var isSkippedBlock = Boolean(skippedBlockLines[ln]);
        var isWholeUnheard = Boolean(unheardLines[ln] || isSkippedBlock);
        var out = inParen
          ? (conf > 0 ? 0.55 * m : 0)
          : (isWholeUnheard ? null : (DROP * m + (conf >= 1.0 ? CAP : (conf > 0 ? 0.6 : 0))));
        var dur = conf > 0 ? (w.end - w.at) : 0;
        var winEnd = (conf > 0 && dur > 0.35 + 0.25 * m) ? Math.max(w.at, w.end - 0.12 * (m - 1)) : undefined;
        w.sylls.forEach(function (s, idx) {
          var at, weight, we;
          if (conf > 0) {
            if (idx === 0) { at = w.at; weight = conf; we = winEnd; }
            else { at = w.at + (w.end - w.at) * idx / m; weight = 0.35 * conf; we = undefined; }
          } else {
            at = undefined; weight = 0; we = undefined;
          }
          var sFrom = isWholeUnheard ? lineFirstSyll[ln] : from;
          var sOut;
          if (isWholeUnheard) {
            var isLineEndSyll = (wIdx === lineLastWordIdx[ln] && idx === m - 1);
            var lineSylls = sylls.length + 1 - sFrom;
            sOut = isLineEndSyll ? (isSkippedBlock ? 0 : Math.min(1.5, 0.20 * lineSylls)) : null;
          } else {
            sOut = idx === m - 1 ? out : null;
          }
          sylls.push({
            text: s, at: at, we: we, weight: weight, dur: dur, line: ln,
            inParen: inParen, parenSpan: w.parenSpan,
            skippedBlock: isSkippedBlock,
            lineStart: w.lineStart && idx === 0,
            lineEnd: w.lineEnd && idx === m - 1,
            punct: w.punct && idx === m - 1,
            joinsPrev: idx > 0,
            from: sFrom, out: sOut
          });
        });
      });
      var known = [];
      for (var si = 0; si < sylls.length; si++) { if (sylls[si].at !== undefined) { known.push(si); } }
      for (si = 0; si < sylls.length; si++) {
        if (sylls[si].at !== undefined || sylls[si].inParen || sylls[si].skippedBlock) { continue; }
        var bef = -1, aft = -1;
        for (var ki = 0; ki < known.length; ki++) {
          if (known[ki] < si) { bef = known[ki]; }
          else if (known[ki] > si && aft === -1) { aft = known[ki]; break; }
        }
        if (bef !== -1 && aft !== -1) {
          var dtInterp = sylls[aft].at - sylls[bef].at;
          var gapSylls = aft - bef - 1;
          if (dtInterp <= 12.0 && gapSylls <= 24 && dtInterp >= 0.12 * gapSylls) {
            sylls[si].at = sylls[bef].at + dtInterp * (si - bef) / (aft - bef);
            sylls[si].weight = 0.12;
          }
        }
      }

      var S = sylls.length, N = vocalNotes.length;
      var secBars = {};
      var modelSecs = (this.model && Array.isArray(this.model.sections)) ? this.model.sections : [];
      for (var msi = 0; msi < modelSecs.length; msi++) {
        if (modelSecs[msi].barIndex > 0) { secBars[modelSecs[msi].barIndex] = 1; }
      }
      var restBefore = new Float64Array(N), restAfter = new Float64Array(N), startsBar = new Uint8Array(N), startsSec = new Uint8Array(N);
      for (var ni = 0; ni < N; ni++) {
        var vn = vocalNotes[ni];
        restBefore[ni] = ni > 0 ? (vn.startTick - (vocalNotes[ni - 1].startTick + vocalNotes[ni - 1].durationTicks)) * perSixteenth : 99;
        restAfter[ni] = ni + 1 < N ? (vocalNotes[ni + 1].startTick - (vn.startTick + vn.durationTicks)) * perSixteenth : 99;
        var biInfo = tickToBarInfo(this.model, vn.startTick);
        startsBar[ni] = (biInfo.tickInBar === 0) ? 1 : 0;
        startsSec[ni] = (biInfo.tickInBar === 0 && secBars[biInfo.bar]) ? 1 : 0;
      }

      var f = new Array(S + 1), took = new Array(S + 1);
      for (var s = 0; s <= S; s++) { f[s] = new Float64Array(N + 1).fill(Infinity); took[s] = new Uint8Array(N + 1); }
      for (var n = 0; n <= N; n++) { f[0][n] = 0; }
      for (s = 1; s <= S; s++) {
        var curS = sylls[s - 1];
        var gap = s >= S ? 0 : /-$/.test(curS.text) ? WORD_GAP : sylls[s].line === curS.line ? GAP : 0;
        var whole = curS.out !== null ? f[curS.from] : null;
        if (whole) { f[s][0] = whole[0] + curS.out; took[s][0] = 2; }
        var atS = curS.at, weS = curS.we, wtS = curS.weight, ls = curS.lineStart, le = curS.lineEnd, punct = curS.punct, jp = curS.joinsPrev;
        var sameLineNext = s < S && sylls[s].line === curS.line;
        var sameSecNext = s < S && owners[sylls[s].line] === owners[curS.line];
        for (n = 1; n <= N; n++) {
          var skipPen = gap;
          if (sameLineNext && !punct) {
            if (restAfter[n - 1] >= 16) { skipPen += 1.10; }
            else if (restAfter[n - 1] >= 8) { skipPen += 0.80; }
          } else if (sameSecNext && restAfter[n - 1] >= 48) {
            skipPen += 1.20;
          }
          var skip = f[s][n - 1] + skipPen;
          var tCost = 0;
          if (atS !== undefined) {
            var nt = noteTimes[n - 1];
            var dist;
            if (weS !== undefined) {
              if (nt < atS) { dist = atS - nt; }
              else if (nt > weS) { dist = nt - weS; }
              else { dist = 0.15 * (nt - atS); }
            } else {
              dist = Math.abs(nt - atS);
            }
            tCost = wtS * (dist <= CAP ? dist : CAP + 0.05 * (dist - CAP));
          }
          var pCost = curS.skippedBlock ? 0.05 : 0;
          if (ls && restBefore[n - 1] < 2 && !startsBar[n - 1]) { pCost += 0.06; }
          if (le && restAfter[n - 1] < 1) { pCost += 0.06; }
          if (!le && !punct) {
            if (restAfter[n - 1] >= 16) { pCost += 1.10; }
            else if (restAfter[n - 1] >= 8) { pCost += 0.80; }
            else if (restAfter[n - 1] >= 4) { pCost += 0.35; }
          }
          if (sameSecNext && restAfter[n - 1] >= 48) { pCost += 1.20; }
          if (jp) {
            if (restBefore[n - 1] >= 4) { pCost += 0.80; }
            else if (restBefore[n - 1] >= 2) { pCost += 0.35; }
          }
          var put = f[s - 1][n - 1] + tCost + pCost;
          var left = whole ? whole[n] + curS.out : Infinity;
          if (put <= skip && put <= left) { f[s][n] = put; took[s][n] = 1; }
          else if (left < skip) { f[s][n] = left; took[s][n] = 2; }
          else { f[s][n] = skip; }
        }
      }
      var placed = [];
      for (s = S, n = N; s > 0;) {
        if (took[s][n] === 1) { placed.push([s - 1, n - 1]); s--; n--; }
        else if (took[s][n] === 2) { s = sylls[s - 1].from; }
        else if (n === 0) { break; }
        else { n--; }
      }
      // With `far` (seconds): words heard far from every note mean a score not in the audio's time, and nothing is
      // changed (-1), as the server's aligner does for a cover (place_heard_words).
      if (far) {
        var leadWords = words.filter(function (w) { return !w.inParen; }).length || words.length;
        var misses = placed.filter(function (p) { return sylls[p[0]].weight >= 0.75 && !sylls[p[0]].inParen; })
          .map(function (p) { return Math.abs(noteTimes[p[1]] - sylls[p[0]].at); }).sort(function (x, y) { return x - y; });
        if (misses.length < Math.max(3, Math.floor(leadWords / 4)) || misses[Math.floor(misses.length / 2)] > far) { return -1; }
      }
      // Leading-melisma onset pullback (aligner.place_heard_words).
      placed.reverse();
      for (var pbi = 0; pbi < placed.length; pbi++) {
        var pbSi = placed[pbi][0], pbGi = placed[pbi][1], pbCur = sylls[pbSi];
        if (!pbCur.lineStart || pbCur.inParen || pbCur.skippedBlock || /-$/.test(pbCur.text)) { continue; }
        var pbPrevGi = pbi > 0 ? placed[pbi - 1][1] : -1;
        if (pbGi <= pbPrevGi + 1) { continue; }
        var pbA = pbGi;
        while (pbA > pbPrevGi + 1 && restBefore[pbA] < 2) {
          if (startsSec[pbA]) { break; }
          pbA--;
        }
        var pbStrict = (pbA === 0) || (restBefore[pbA] >= 4) || Boolean(startsSec[pbA]);
        var pbBarline = (pbA === pbPrevGi + 1) && Boolean(startsBar[pbA]);
        if (pbA >= pbGi || !(pbStrict || pbBarline)) { continue; }
        var pbSpan = noteTimes[pbGi] - noteTimes[pbA];
        if (pbSpan < 0.45 || pbSpan > 4.5) { continue; }
        var pbWordT = pbCur.at !== undefined ? pbCur.at : noteTimes[pbGi];
        var pbBlocked = false;
        for (var swi = 0; swi < said.length; swi++) {
          var swItem = said[swi];
          if (swItem.t >= noteTimes[pbA] - 0.25 && swItem.t < pbWordT - 0.15 && swItem.end > noteTimes[pbA] + 0.10) {
            pbBlocked = true;
            break;
          }
        }
        if (pbBlocked) { continue; }
        var pbUnanchored = pbCur.at === undefined || pbCur.weight < 0.5;
        var pbHeldLate = (
          pbCur.dur >= 0.50 &&
          (pbGi - pbA) >= 2 &&
          (startsBar[pbA] || restBefore[pbA] >= 8) &&
          (
            (pbi + 1 < placed.length &&
              sylls[placed[pbi + 1][0]].line === pbCur.line &&
              noteTimes[placed[pbi + 1][1]] - noteTimes[pbGi] <= 1.2) ||
            restAfter[pbGi] >= 2 ||
            (pbGi + 1 < N && restAfter[pbGi + 1] >= 2)
          )
        );
        if ((pbUnanchored && pbStrict) || pbHeldLate) {
          placed[pbi][1] = pbA;
        }
      }
      for (var ci = 0; ci < vocalNotes.length; ci++) { delete vocalNotes[ci].lyric; }
      var spanBounds = {};
      placed.forEach(function (p) {
        var sp = sylls[p[0]].parenSpan;
        if (sp !== null && sp !== undefined) {
          if (!spanBounds[sp]) { spanBounds[sp] = [p[0], p[0]]; }
          else {
            if (p[0] < spanBounds[sp][0]) { spanBounds[sp][0] = p[0]; }
            if (p[0] > spanBounds[sp][1]) { spanBounds[sp][1] = p[0]; }
          }
        }
      });
      placed.forEach(function (p) {
        var siP = p[0], tok = sylls[siP].text, sp = sylls[siP].parenSpan;
        if (sp !== null && sp !== undefined) {
          if (siP === spanBounds[sp][0]) { tok = '(' + tok; }
          if (siP === spanBounds[sp][1]) { tok = tok + ')'; }
        }
        vocalNotes[p[1]].lyric = tok;
      });
      if (silent) {
        this.renderAll();
      } else {
        this.commitEdit();
      }
      return placed.length;
    },

    /* Snapshot and restore Vocal note lyrics so Match to Recording / Match to Take can toggle back to how they were. */
    snapshotLyrics: function () {
      if (!this.model || !this.model.notes) { return []; }
      return this.model.notes.filter(function (n) { return n.voice === 'Vocal'; }).map(function (n) {
        return { id: n.id, startTick: n.startTick, lyric: n.lyric || '' };
      });
    },

    restoreLyrics: function (snap) {
      if (!this.model || !this.model.notes || !Array.isArray(snap)) { return false; }
      var byId = {}, byTick = {};
      for (var i = 0; i < snap.length; i++) {
        byId[snap[i].id] = snap[i].lyric;
        if (byTick[snap[i].startTick] === undefined) { byTick[snap[i].startTick] = snap[i].lyric; }
      }
      var vocalNotes = this.model.notes.filter(function (n) { return n.voice === 'Vocal'; });
      for (var vi = 0; vi < vocalNotes.length; vi++) {
        var vn = vocalNotes[vi];
        var val = byId[vn.id] !== undefined ? byId[vn.id] : byTick[vn.startTick];
        if (val) { vn.lyric = val; } else { delete vn.lyric; }
      }
      this.commitEdit();
      return true;
    },

    /* ------------------------------------------------ Commit Changes */
    commitEdit: function () {
      if (!this.model) { return; }
      var newAbc = serializeToAbc(this.model);
      this.renderAll();

      // Notify external subscribers (e.g. app.js)
      for (var i = 0; i < this.listeners.length; i++) {
        try {
          this.listeners[i](newAbc);
        } catch (err) {
          console.error("PianoRoll listener error:", err);
        }
      }
    },

    onUpdate: function (cb) {
      this.listeners.push(cb);
    }
  };

  function extractLyricsSections(lyricsText) {
    var sections = [];
    var currentSec = { name: '', lines: [] };
    var rawLines = (lyricsText || '').split(/\r?\n/);
    var skippingScraper = false;
    for (var i = 0; i < rawLines.length; i++) {
      var line = rawLines[i].trim();
      if (!line) {
        if (skippingScraper) { skippingScraper = false; }
        continue;
      }
      var tagMatch = line.match(/^(?:(?:\*{1,2}\s*)?\[([^\]]+)\](?:\s*\*{1,2})?|(?:#{1,6}|\*{1,2})\s*([A-Za-z]+(?:\s+[A-Za-z0-9_-]+)*)\s*(?:\*{1,2})?)$/);
      if (tagMatch) {
        skippingScraper = false;
        var secName = (tagMatch[1] || tagMatch[2]).trim();
        var pendingDanglingLine = null;
        if (currentSec.lines.length > 0) {
          var lastLine = currentSec.lines[currentSec.lines.length - 1];
          if (/\b(?:the|a|an|and|to|it|of|in|that|with|for|or|as|by|on|at|so)\s*$/i.test(lastLine)) {
            pendingDanglingLine = currentSec.lines.pop();
          }
        }
        if (currentSec.name || currentSec.lines.length > 0) {
          sections.push(currentSec);
        }
        currentSec = { name: secName, lines: [] };
        if (pendingDanglingLine) {
          currentSec.pendingPrefix = pendingDanglingLine;
        }
      } else {
        if (/^(\d+\s+Contributors?|Embed|\d+\s+Translations?)$/i.test(line)) {
          continue;
        }
        if (/^You might also like/i.test(line)) {
          skippingScraper = true;
          continue;
        }
        if (skippingScraper) {
          continue;
        }
        if (currentSec.pendingPrefix) {
          var prefix = currentSec.pendingPrefix;
          delete currentSec.pendingPrefix;
          if (/^[a-z]/.test(line)) {
            line = prefix + ' ' + line;
          } else {
            currentSec.lines.push(prefix);
          }
        }
        currentSec.lines.push(line);
      }
    }
    if (currentSec.pendingPrefix) {
      currentSec.lines.unshift(currentSec.pendingPrefix);
      delete currentSec.pendingPrefix;
    }
    if (currentSec.name || currentSec.lines.length > 0) {
      sections.push(currentSec);
    }
    return sections;
  }

  function splitWordSyllables(word) {
    if (!word) { return []; }
    // If already hyphenated, keep existing hyphenation
    if (word.indexOf('-') !== -1) {
      var parts = word.split('-').filter(Boolean);
      if (parts.length === 0) { return []; }
      var endsWithHyphen = word.slice(-1) === '-';
      return parts.map(function (p, i) {
        if (i < parts.length - 1 || endsWithHyphen) {
          return p + '-';
        }
        return p;
      });
    }

    // Preserve leading and trailing punctuation
    var match = word.match(/^([^a-zA-Z]*)([a-zA-Z'’]+)([^a-zA-Z]*)$/);
    if (!match) { return [word]; }
    var prefix = match[1];
    var core = match[2];
    var suffix = match[3];

    if (core.length <= 3) { return [word]; }

    // Syllabic -n't contractions (isn't, didn't, doesn't, wasn't, couldn't, haven't, mustn't): two syllables;
    // one-syllable contractions (don't, can't, won't, aren't, weren't, ain't) stay intact.
    var ntMatch = core.match(/^(.+(?:[dsvz]|ve|st|ght))(n['\u2019]t)$/i);
    if (ntMatch) {
      var ntHead = splitWordSyllables(ntMatch[1]);
      ntHead[0] = prefix + ntHead[0];
      ntHead[ntHead.length - 1] = ntHead[ntHead.length - 1] + '-';
      return ntHead.concat([ntMatch[2] + suffix]);
    }

    // Find vowel nuclei
    var vowels = /[aeiouy]+/gi;
    var indices = [];
    var m;
    while ((m = vowels.exec(core)) !== null) {
      indices.push({ start: m.index, end: m.index + m[0].length, str: m[0] });
    }

    var forcedCut = null;
    if (indices.length > 1) {
      var lastVowel = indices[indices.length - 1];
      var lowerCore = core.toLowerCase();
      // Silent trailing 'e' (e.g. dance, love, alone, life, take)
      if (lastVowel.end === core.length && lastVowel.str.toLowerCase() === 'e') {
        var isConsonantLe = (core.length >= 3 && lowerCore[core.length - 2] === 'l' && !/[aeiouy]/.test(lowerCore[core.length - 3]));
        if (!isConsonantLe) {
          indices.pop();
        }
      }
      // Silent 'e' in '-ed' unless preceded by 't' or 'd' (e.g. walked, dreamed vs wait-ed)
      else if (lastVowel.end === core.length - 1 && lowerCore.slice(-2) === 'ed') {
        var beforeE = lowerCore[core.length - 3];
        if (beforeE && beforeE !== 't' && beforeE !== 'd') {
          indices.pop();
        }
      }
      // Silent 'e' before a final s or 's (e.g. wakes, times, there's), but sounded after s, x, z, c, g, ch or sh
      // (dances, boxes, pages, wishes) and in a consonant-le (tables); as app/aligner.py does
      else if (lastVowel.str.toLowerCase() === 'e' && /[^aeiouy]e(s|'s|\u2019s)$/.test(lowerCore) &&
               lastVowel.end === core.length - lowerCore.match(/(s|'s|\u2019s)$/)[0].length) {
        var beforeS = lowerCore[lastVowel.start - 1];
        var twoS = lowerCore.slice(Math.max(0, lastVowel.start - 2), lastVowel.start);
        var consLe = beforeS === 'l' && lastVowel.start >= 2 && !/[aeiouy]/.test(lowerCore[lastVowel.start - 2]);
        if ('sxzcg'.indexOf(beforeS) < 0 && twoS !== 'ch' && twoS !== 'sh' && !consLe) {
          indices.pop();
        }
      }
      // Silent 'e' before suffixes -ment, -ful, -less, -ly, -ness (e.g. movement, lovely, careful, hopeless)
      else {
        var sufMatch = lowerCore.match(/^([a-z]+[aeiouy][a-z]*e)(ment|ful|less|ly|ness)$/);
        if (sufMatch) {
          var ePos = sufMatch[1].length - 1;
          for (var vi = 0; vi < indices.length; vi++) {
            if (indices[vi].start === ePos && indices[vi].str.toLowerCase() === 'e') {
              indices.splice(vi, 1);
              forcedCut = ePos + 1;
              break;
            }
          }
        }
      }
    }

    if (indices.length <= 1) { return [word]; }

    // Cut points between consecutive vowel nuclei
    var cuts = [];
    if (forcedCut !== null) {
      cuts.push(forcedCut);
    } else {
      for (var i = 0; i < indices.length - 1; i++) {
        var v1End = indices[i].end;
        var v2Start = indices[i + 1].start;
        var numConsonants = v2Start - v1End;

        if (numConsonants <= 0) {
          cuts.push(v1End);
        } else if (numConsonants === 1) {
          cuts.push(v1End);
        } else if (numConsonants === 2) {
          var pair = core.slice(v1End, v2Start).toLowerCase();
          if (/^(th|ch|sh|ph|wh|ck|qu)$/.test(pair)) {
            cuts.push(v1End);
          } else {
            cuts.push(v1End + 1);
          }
        } else {
          cuts.push(v1End + 1);
        }
      }
    }

    var syllables = [];
    var lastIdx = 0;
    for (var c = 0; c < cuts.length; c++) {
      var cutPos = cuts[c];
      if (cutPos > lastIdx && cutPos < core.length) {
        syllables.push(core.slice(lastIdx, cutPos) + '-');
        lastIdx = cutPos;
      }
    }
    if (lastIdx < core.length) {
      syllables.push(core.slice(lastIdx));
    }

    if (syllables.length === 0) { return [word]; }
    syllables[0] = prefix + syllables[0];
    syllables[syllables.length - 1] = syllables[syllables.length - 1] + suffix;
    return syllables;
  }

  function tokenizeLyricLines(lines) {
    var tokens = [];
    for (var i = 0; i < lines.length; i++) {
      var line = lines[i].replace(/\([^)]*\)/g, '').trim();
      if (!line) { continue; }
      var re = /([^\s-]+-?)/g;
      var m;
      while ((m = re.exec(line)) !== null) {
        var rawTok = m[1].trim();
        if (rawTok && rawTok !== '-') {
          var sylls = splitWordSyllables(rawTok);
          for (var s = 0; s < sylls.length; s++) {
            tokens.push(sylls[s]);
          }
        }
      }
    }
    return tokens;
  }

  function matchScoreSectionToLyricSection(scoreSecText, lyricSections, usedIndices) {
    var cleanScore = (scoreSecText || '').replace(/^%\s*/, '').toLowerCase().trim();
    if (!cleanScore) { return null; }
    for (var i = 0; i < lyricSections.length; i++) {
      if (usedIndices && usedIndices.indexOf(i) !== -1) { continue; }
      var cleanLyric = (lyricSections[i].name || '').toLowerCase().trim();
      if (cleanLyric === cleanScore) { return i; }
    }
    for (var j = 0; j < lyricSections.length; j++) {
      if (usedIndices && usedIndices.indexOf(j) !== -1) { continue; }
      var lName = (lyricSections[j].name || '').toLowerCase().trim();
      var sBase = cleanScore.replace(/\s*\d+$/, '');
      var lBase = lName.replace(/\s*\d+$/, '');
      if (sBase && lBase && (sBase === lBase || lName.indexOf(sBase) === 0 || cleanScore.indexOf(lBase) === 0)) {
        return j;
      }
    }
    // Fallback: if name differs (e.g. score has "chorus" or generic section), match next available unused section
    for (var k = 0; k < lyricSections.length; k++) {
      if (usedIndices && usedIndices.indexOf(k) !== -1) { continue; }
      return k;
    }
    return null;
  }

  function alignLinesToNotes(linesTokens, notes, ticksPerBar) {
    var L = linesTokens.length;
    var N = notes.length;
    if (L === 0 || N === 0) { return []; }
    if (L === 1) {
      return [{ lineIdx: 0, startIdx: 0, endIdx: N }];
    }

    var bScore = new Float32Array(N);
    for (var i = 1; i < N; i++) {
      var prev = notes[i - 1];
      var curr = notes[i];
      var rest = curr.startTick - (prev.startTick + prev.durationTicks);
      var s = 0;
      if (rest >= 16) { s += 100; }
      else if (rest >= 8) { s += 60; }
      else if (rest >= 4) { s += 40; }
      else if (rest >= 2) { s += 20; }
      else if (rest > 0) { s += 8; }

      if (prev.durationTicks >= 8) { s += 15; }
      else if (prev.durationTicks >= 6) { s += 8; }

      var prevBar = Math.floor(prev.startTick / ticksPerBar);
      var currBar = Math.floor(curr.startTick / ticksPerBar);
      if (currBar > prevBar) { s += 10 * (currBar - prevBar); }
      if ((curr.startTick % ticksPerBar) === 0) { s += 8; }
      bScore[i] = s;
    }

    function segCost(l, j, i) {
      var T = linesTokens[l].length;
      var M = i - j;
      if (M <= 0) { return 10000; }
      var diffCost = 0;
      if (M === T) {
        diffCost = 0;
      } else if (M > T) {
        diffCost = (M - T) * 2;
      } else {
        diffCost = (T - M) * 35;
      }
      var boundaryBonus = (j > 0) ? bScore[j] : 0;
      return diffCost - boundaryBonus;
    }

    var dp = [];
    var parent = [];
    for (var d = 0; d <= L; d++) {
      dp.push(new Float32Array(N + 1).fill(1e9));
      parent.push(new Int32Array(N + 1).fill(-1));
    }

    for (var bIdx = 1; bIdx <= N; bIdx++) {
      dp[1][bIdx] = segCost(0, 0, bIdx);
    }

    for (var l = 2; l <= L; l++) {
      for (var ni = l; ni <= N; ni++) {
        for (var pj = l - 1; pj < ni; pj++) {
          var c = dp[l - 1][pj] + segCost(l - 1, pj, ni);
          if (c < dp[l][ni]) {
            dp[l][ni] = c;
            parent[l][ni] = pj;
          }
        }
      }
    }

    var splits = [];
    var currI = N;
    for (var bl = L; bl >= 1; bl--) {
      var prevJ = (bl === 1) ? 0 : parent[bl][currI];
      if (prevJ < 0) { prevJ = 0; }
      splits.unshift({ lineIdx: bl - 1, startIdx: prevJ, endIdx: currI });
      currI = prevJ;
    }
    return splits;
  }

  function assignLyricsToVocalNotes(lines, secVocalNotes, ticksPerBar) {
    if (!lines || lines.length === 0 || !secVocalNotes || secVocalNotes.length === 0) {
      return 0;
    }
    var lineTokensList = [];
    for (var i = 0; i < lines.length; i++) {
      var toks = tokenizeLyricLines([lines[i]]);
      if (toks.length > 0) {
        lineTokensList.push(toks);
      }
    }
    if (lineTokensList.length === 0) { return 0; }

    var splits = alignLinesToNotes(lineTokensList, secVocalNotes, ticksPerBar);
    var count = 0;

    for (var s = 0; s < splits.length; s++) {
      var sp = splits[s];
      var toks = lineTokensList[sp.lineIdx];
      var segNotes = secVocalNotes.slice(sp.startIdx, sp.endIdx);
      if (segNotes.length === 0) { continue; }

      var limit = Math.min(segNotes.length, toks.length);
      for (var k = 0; k < limit; k++) {
        segNotes[k].lyric = toks[k];
        count++;
      }
      for (var ek = limit; ek < segNotes.length; ek++) {
        delete segNotes[ek].lyric;
      }
    }
    return count;
  }

  /* ------------------------------------------------ the words fitted to the whole melody
     For a score whose sections are not the lyrics' sections, which is most plans.  The same reading
     as the server's (aligner.py: sung_sections, flag_lyric_tokens, _note_groups, align_tokens_to_notes,
     assign_lyrics_to_vocal_notes), kept in step with it by a test that runs both on one score.
     Lengths here are in sixteenths, whatever unit the score counts in. */
  var FILL_RATIO = 0.92;   // most syllables to a note that the melody is expected to carry
  var DROP_COST = 12;      // leaving a trailing syllable out, against holding a phrase-start note
  var SECTION_WORDS = /\b(pre[- ]?chorus|chorus|refrain|hook|verse|bridge|intro|outro|coda|interlude|solo|break|instrumental)\b/i;

  // A heading that only says who sings ("[male voice]") is a cue inside a section, not a section:
  // its lines stay with the section they are in.  The page knows a cue when it sees one (app.js).
  function sungSections(sections) {
    var out = [];
    (sections || []).forEach(function (section) {
      var name = section.name || '';
      var cueOnly = Boolean(name) && !SECTION_WORDS.test(name) &&
        typeof global.hasVoiceCues === 'function' && global.hasVoiceCues('[' + name + ']');
      if (cueOnly && out.length) {
        out[out.length - 1].lines = out[out.length - 1].lines.concat(section.lines);
      } else if (cueOnly) {
        out.push({ name: '', lines: section.lines.slice() });
      } else {
        out.push({ name: name, lines: section.lines.slice() });
      }
    });
    return out.filter(function (s) { return tokenizeLyricLines(s.lines).length > 0; });
  }

  function flagLyricTokens(lines) {
    var out = [];
    lines.forEach(function (line) {
      var toks = tokenizeLyricLines([line]);
      toks.forEach(function (tok, ti) {
        var bare = tok.replace(/-+$/, '');
        out.push({ tok: tok, lineStart: ti === 0, lineEnd: ti === toks.length - 1,
                   comma: ',.;:!?'.indexOf(bare.charAt(bare.length - 1)) >= 0 && bare.length > 0,
                   joins: /-$/.test(tok) });
      });
    });
    return out;
  }

  function noteGroups(notes, per, ticksPerBar, model) {
    var groups = notes.slice().sort(function (a, b) { return a.startTick - b.startTick; }).map(function (n) {
      var starts = model ? (tickToBarInfo(model, n.startTick).tickInBar === 0) : (n.startTick % ticksPerBar === 0);
      return { note: n, start: n.startTick * per, end: (n.startTick + n.durationTicks) * per, startsBar: starts };
    });
    groups.forEach(function (g, i) {
      g.restBefore = i ? g.start - groups[i - 1].end : 99;
      g.restAfter = i + 1 < groups.length ? groups[i + 1].start - g.end : 99;
      g.dur = g.end - g.start;
    });
    return groups;
  }

  // What it costs to leave a note without a syllable: cheap inside a run of short notes, dear at the start of a phrase.
  function skipCost(g) {
    if (g.restBefore >= 4) { return 10; }
    if (g.restBefore >= 2) { return 6; }
    return g.dur <= 3 ? 1.5 : 3;
  }

  // How well a syllable sits on a note: a line ends where the melody rests and begins where a phrase begins.
  function tokenCost(t, g, joined) {
    var cost = 0;
    if (t.lineEnd) {
      cost += g.restAfter >= 3 ? 0 : (g.restAfter >= 1 ? 3 : 8);
    } else if (t.comma) {
      cost += g.restAfter >= 2 ? 0 : 1.5;
    }
    if (t.lineStart) {
      cost += (g.restBefore >= 2 || g.startsBar) ? 0 : 4;
    } else if (g.restBefore >= 4) {
      cost += 2;
    }
    if (joined && g.restBefore >= 2) { cost += 6; }
    return cost;
  }

  // The note each syllable is sung on, in order, chosen over the whole stretch at once; null for one that does not fit.
  function alignTokensToNotes(tokens, groups) {
    var T = tokens.length, N = groups.length, reach = Math.min(T, N), INF = 1e12, i, j, k;
    var out = [];
    for (j = 0; j < T; j++) { out.push(null); }
    if (!reach) { return out; }
    var prefix = [0];
    for (k = 0; k < N; k++) { prefix.push(prefix[k] + skipCost(groups[k])); }
    var prev = [], rows = [], back = [], first = [];
    for (i = 0; i < N; i++) { prev.push(prefix[i] + tokenCost(tokens[0], groups[i], false)); first.push(-1); }
    rows.push(prev);
    back.push(first);
    for (j = 1; j < reach; j++) {
      var cur = [], arg = [], best = INF, bestI = -1;
      for (i = 0; i < N; i++) { cur.push(INF); arg.push(-1); }
      for (i = 1; i < N; i++) {
        var cand = prev[i - 1] - prefix[i];              // the notes between the two are skipped
        if (cand < best) { best = cand; bestI = i - 1; }
        cur[i] = best + prefix[i] + tokenCost(tokens[j], groups[i], tokens[j - 1].joins);
        arg[i] = bestI;
      }
      prev = cur;
      rows.push(cur);
      back.push(arg);
    }
    // More syllables than notes: the last ones are left out, at a price, rather than squeezing every earlier line.
    var endJ = 0, endCost = INF * 10;
    for (j = 0; j < reach; j++) {
      var least = Math.min.apply(null, rows[j]) + DROP_COST * (T - 1 - j);
      if (least < endCost) { endCost = least; endJ = j; }
    }
    i = 0;
    for (k = 1; k < N; k++) { if (rows[endJ][k] < rows[endJ][i]) { i = k; } }
    for (j = endJ; j >= 0; j--) { out[j] = i; i = back[j][i]; }
    // The second half of a split word follows the first at once: it is the word's end that is held.
    for (j = 1; j <= endJ; j++) {
      var before = out[j - 1], here = out[j];
      if (tokens[j - 1].joins && before !== null && here !== null && here > before + 1) {
        var next = j + 1 <= endJ ? out[j + 1] : N;
        if (next !== null && before + 1 < next) { out[j] = before + 1; }
      }
    }
    return out;
  }

  /**
   * Every line of the words set on the melody at once, for a score whose sections are not the lyrics' sections.
   * `per` is how many sixteenths one tick of these notes is. Returns how many syllables found a note.
   */
  function fitWordsToMelody(lines, notes, ticksPerBar, per, model) {
    if (!lines || !lines.length || !notes || !notes.length) { return 0; }
    var groups = noteGroups(notes, per || 1, ticksPerBar || 16, model);
    var tokens = flagLyricTokens(lines);
    // Words longer than the melody can carry leave no note to hold: whole lines go from the end until some can.
    var keep = lines.length;
    var limit = tokens.length > groups.length ? FILL_RATIO * groups.length : tokens.length;
    while (keep > 1 && tokens.length > limit) {
      keep -= 1;
      tokens = flagLyricTokens(lines.slice(0, keep));
    }
    if (!tokens.length) { return 0; }
    var where = alignTokensToNotes(tokens, groups);
    groups.forEach(function (g) { delete g.note.lyric; });
    var count = 0;
    tokens.forEach(function (tok, j) {
      if (where[j] === null) { return; }
      groups[where[j]].note.lyric = tok.tok;
      count += 1;
    });
    return count;
  }

  /* Match lyrics onto an ABC string without disturbing any open PianoRoll instance.
     Uses heard word timings when provided, falling back to melody alignment. */
  PianoRoll.matchAbcHeadless = function (abcText, lyricsText, heardData) {
    if (!abcText || !lyricsText || !String(lyricsText).trim()) { return null; }
    var savedModel = PianoRoll.model;
    var savedOnChange = PianoRoll.onChange;
    try {
      PianoRoll.onChange = null;
      PianoRoll.model = parseAbc(abcText);
      var vocalCount = (PianoRoll.model.notes || []).filter(function (n) { return n.voice === 'Vocal'; }).length;
      if (!vocalCount) { return null; }
      var matched = 0;
      if (heardData && Array.isArray(heardData.words) && heardData.words.length) {
        matched = PianoRoll.matchToHeard(
          heardData.words,
          lyricsText,
          { beats: heardData.beats || [], downbeats: heardData.downbeats || [] },
          0.6,
          true
        );
      }
      if (!matched) {
        PianoRoll.matchSongLyrics(lyricsText, true);
      }
      return serializeToAbc(PianoRoll.model);
    } finally {
      PianoRoll.model = savedModel;
      PianoRoll.onChange = savedOnChange;
    }
  };

  global.PianoRoll = PianoRoll;
  global.buildTimeMap = PianoRoll.buildTimeMap;
  global.parseAbc = parseAbc;
  global.serializeToAbc = serializeToAbc;
  global.abcNoteToMidi = abcNoteToMidi;
  global.midiToAbcNote = midiToAbcNote;
  global.midiToNoteName = midiToNoteName;
  global.isFlatKey = isFlatKey;
  global.getKeyAccidentals = getKeyAccidentals;
  global.extractLyricsSections = extractLyricsSections;
  global.splitWordSyllables = splitWordSyllables;
  global.tokenizeLyricLines = tokenizeLyricLines;
  global.matchScoreSectionToLyricSection = matchScoreSectionToLyricSection;
  global.playClick = playClick;
  global.playChord = playChord;
  global.chordToMidiPitches = chordToMidiPitches;
  global.alignLinesToNotes = alignLinesToNotes;
  global.assignLyricsToVocalNotes = assignLyricsToVocalNotes;
  global.fitWordsToMelody = fitWordsToMelody;
  global.sungSections = sungSections;

})(typeof window !== 'undefined' ? window : this);

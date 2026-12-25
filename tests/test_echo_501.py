"""Tests for the 501 Chorus Echo rack unit (Tape Echo, S on S, BBD Chorus, 3-Spring Tank, BPM Sync)."""
from __future__ import annotations

import json
import subprocess
from pathlib import Path

STATIC = Path(__file__).resolve().parent.parent / "app" / "static"

ECHO_501_HARNESS = r"""
const fs = require('fs'), vm = require('vm');
function param(v) { return { value: v, setTargetAtTime(x) { this.target = x; } }; }
function heading(p) { return p.target !== undefined ? p.target : p.value; }
function makeCtx(rate) {
  const made = [];
  function node(kind, extra) {
    const n = Object.assign({ kind, to: [], connect(other) { this.to.push(other); return other; }, disconnect() {} }, extra || {});
    made.push(n);
    return n;
  }
  return {
    made, sampleRate: rate || 48000, currentTime: 0, state: 'running',
    destination: { kind: 'destination', to: [] },
    createGain: () => node('gain', { gain: param(1) }),
    createBiquadFilter: () => node('biquad', { type: 'lowpass', frequency: param(350), Q: param(1), gain: param(0) }),
    createDynamicsCompressor: () => node('dynamics', { threshold: param(-24), knee: param(30), ratio: param(12),
                                                       attack: param(0.003), release: param(0.25), reduction: 0 }),
    createWaveShaper: () => node('shaper', { curve: null, oversample: 'none' }),
    createDelay: (maxT) => node('delay', { maxDelayTime: maxT || 1, delayTime: param(0) }),
    createOscillator: () => node('oscillator', { type: 'sine', frequency: param(440), start() {} }),
    createChannelSplitter: () => node('splitter'),
    createChannelMerger: () => node('merger'),
    createAnalyser: () => node('analyser', { fftSize: 256 }),
    createPanner: () => node('panner', { positionX: param(0), positionY: param(0), positionZ: param(-1) }),
    createConvolver: () => node('convolver', { buffer: null, normalize: true }),
    createBuffer: (ch, len) => {
      const data = Array.from({ length: ch }, () => new Float32Array(len));
      return { numberOfChannels: ch, length: len, sampleRate: rate || 48000, getChannelData: (c) => data[c] };
    },
    createMediaElementSource: () => node('element'),
    createBufferSource: () => node('buffer', { playbackRate: param(1), start() {}, stop() {} }),
    resume: () => Promise.resolve(),
    decodeAudioData: async () => ({ numberOfChannels: 2, length: 64, sampleRate: rate || 48000, getChannelData: () => new Float32Array(64) }),
    startRendering: async () => ({ numberOfChannels: 2, length: 64, sampleRate: rate || 48000, getChannelData: () => new Float32Array(64) }),
  };
}
const input = JSON.parse(fs.readFileSync(0, 'utf8'));
const header = new Uint8Array(64);
header.set([0x66, 0x4c, 0x61, 0x43]);
header[18] = input.rate >> 12; header[19] = (input.rate >> 4) & 255; header[20] = (input.rate & 15) << 4;
const window = {
  addEventListener() {},
  AudioContext: function () { return makeCtx(input.rate); },
  OfflineAudioContext: function (ch, len, rate) { return makeCtx(rate); },
  State: { takes: [] },
};
const document = { getElementById: (id) => id === 'audio' ? { addEventListener() {}, dataset: {}, paused: true, currentTime: 0 } : null, querySelectorAll: () => [] };
const sandbox = {
  window, document, console, setTimeout, clearTimeout, Promise, JSON, Math, Blob, Float32Array, Uint8Array, ArrayBuffer, DataView, FormData: function () {},
  localStorage: { getItem: () => null, setItem() {} },
  fetch: async (url) => {
    if (url.endsWith('/vocal-parts')) {
      return { ok: true, url, json: async () => ({ available: true, source: 'voice', vocal_url: '/api/takes/te1/voice-parts/vocal', backing_urls: ['/api/takes/te1/voice-parts/backing'], gain_db: 0 }) };
    }
    return { ok: true, url, arrayBuffer: async () => header.buffer.slice(0), json: async () => ({}) };
  },
};
vm.runInNewContext(fs.readFileSync(input.rack, 'utf8'), sandbox);
const Rack = window.Rack, Engine = window.RackEngine;

(async () => {
  const flat = JSON.parse(JSON.stringify(Rack.settings));
  const flatEcho = flat.echo;

  // 1. All 8 presets round-trip and engage cleanly
  const presets = Rack.echoPresets.map((p) => {
    const cfg = Rack.echoOf({ echo: Object.assign({ enabled: true }, p) });
    const matched = Rack.echoPresetOf(cfg);
    return { id: p.id, matched: matched ? matched.id : null, active: Rack.echoActive(cfg) };
  });

  // 2. Mode 1..6 head-gain matrix (per RE-501 manual: Mode 4 = PB1 + PB3)
  const ctx = makeCtx(input.rate);
  const g = Rack.buildGraph(ctx, flat);
  const modeMatrix = {};
  for (let mode = 1; mode <= 6; mode++) {
    const s = JSON.parse(JSON.stringify(flat));
    s.echo = Object.assign(Rack.defaultEcho(), { enabled: true, echoOn: true, sosOn: false, mode, echoVolume: 0.5 });
    g.chain.applySettings(s, true);
    modeMatrix[mode] = [
      heading(g.chain.echoHead1Gain.gain) > 0 ? 1 : 0,
      heading(g.chain.echoHead2Gain.gain) > 0 ? 1 : 0,
      heading(g.chain.echoHead3Gain.gain) > 0 ? 1 : 0,
      heading(g.chain.echoHead4Gain.gain) > 0 ? 1 : 0,
    ];
  }

  // 3. Free-running S on S range (0.55 s to 1.80 s) & BPM Sync calculations
  const freeSlow = Rack.echoDelayTimes({ sync: false, repeatRate: 0, sosOn: true, echoOn: false });
  const freeFast = Rack.echoDelayTimes({ sync: false, repeatRate: 1, sosOn: true, echoOn: false });
  const sync120Dotted8 = Rack.echoDelayTimes({ sync: true, bpm: 120, syncDiv: '1/8d', mode: 4 });
  const sync90Quarter = Rack.echoDelayTimes({ sync: true, bpm: 90, syncDiv: '1/4', mode: 6 });
  const bpmDetect = {
    fromTarget: Rack.takeBpmOf({ target_bpm: 128, abc: 'Q:1/4=96' }),
    fromAbc: Rack.takeBpmOf({ abc: 'X:1\nM:4/4\nL:1/8\nQ:1/4=108\nK:C' }),
    fromBeats: Rack.takeBpmOf({ beats: [0.0, 0.5, 1.0, 1.5, 2.0, 2.5] }),
    none: Rack.takeBpmOf({}),
  };

  // 4. Repeat vs Single, Direct Sig kill-dry, Chorus opposite-phase LFO, Spring IR & Tone
  const full = JSON.parse(JSON.stringify(flat));
  full.echo = Object.assign(Rack.defaultEcho(), {
    enabled: true, directSig: false, chorusOn: true, chorusIntensity: 0.6,
    echoOn: true, sosOn: true, mode: 4, repeatMode: 'repeat',
    sync: true, bpm: 120, syncDiv: '1/8d', intensity: 0.55, echoVolume: 0.5,
    reverbVolume: 0.4, bass: -3.5, treble: 2.5,
  });
  g.chain.applySettings(full, true);
  const fullState = {
    unitDry: heading(g.chain.echoUnitDry.gain),
    unitWet: heading(g.chain.echoUnitWet.gain),
    direct: heading(g.chain.echoDirectGain.gain),
    chorusSend: heading(g.chain.echoChorusSend.gain),
    chorusReturn: heading(g.chain.echoChorusReturn.gain),
    chorusDepthL: heading(g.chain.echoChorusDepthL.gain),
    chorusDepthR: heading(g.chain.echoChorusDepthR.gain),
    head1: heading(g.chain.echoHead1.delayTime),
    head3: heading(g.chain.echoHead3.delayTime),
    head4: heading(g.chain.echoHead4.delayTime),
    head4Gain: heading(g.chain.echoHead4Gain.gain),
    feedbackRepeat: heading(g.chain.echoFeedbackGain.gain),
    springReady: g.chain.echoSpringReady,
    springSend: heading(g.chain.echoSpringSend.gain),
    springReturn: heading(g.chain.echoSpringReturn.gain),
    bass: heading(g.chain.echoToneBass.gain),
    treble: heading(g.chain.echoToneTreble.gain),
  };

  const single = JSON.parse(JSON.stringify(full));
  single.echo.repeatMode = 'single';
  g.chain.applySettings(single, true);
  const feedbackSingle = heading(g.chain.echoFeedbackGain.gain);

  // 5. Spring IR properties (stereo, zero dry spike in pre-gap, decaying tail)
  const sprIr = Rack.makeSpringImpulse(ctx);
  const sprL = sprIr.getChannelData(0), sprR = sprIr.getChannelData(1);
  let preMax = 0, earlyE = 0, lateE = 0, diffE = 0;
  for (let i = 0; i < Math.floor(0.007 * input.rate); i++) {
    preMax = Math.max(preMax, Math.abs(sprL[i]), Math.abs(sprR[i]));
  }
  for (let i = Math.floor(0.01 * input.rate); i < Math.floor(0.25 * input.rate); i++) {
    earlyE += sprL[i] * sprL[i] + sprR[i] * sprR[i];
    diffE += (sprL[i] - sprR[i]) * (sprL[i] - sprR[i]);
  }
  for (let i = Math.floor(1.5 * input.rate); i < sprIr.length; i++) {
    lateE += sprL[i] * sprL[i] + sprR[i] * sprR[i];
  }

  // 6. Both Master & Vocal bus offline render parity
  const rendered = [];
  const origBuild = Rack.buildGraph;
  Rack.buildGraph = function () {
    const built = origBuild.apply(Rack, arguments);
    rendered.push(built);
    return built;
  };
  await Rack.renderMasterBuffer('te1', full, false);
  const masterOff = rendered[rendered.length - 1].chain;

  const vocalSettings = JSON.parse(JSON.stringify(flat));
  vocalSettings.vocal = Rack.defaultVocal();
  vocalSettings.vocal.echo = Object.assign(Rack.defaultEcho(), {
    enabled: true, chorusOn: true, chorusIntensity: 0.5, echoOn: true, mode: 4,
    repeatMode: 'single', sync: true, bpm: 120, syncDiv: '1/8', echoVolume: 0.4,
    reverbVolume: 0.3, bass: -2, treble: 1.5,
  });
  await Rack.renderMasterBuffer('te1', vocalSettings, false);
  const vocalOff = rendered[rendered.length - 1].chain;

  console.log(JSON.stringify({
    flatEchoEnabled: flatEcho.enabled,
    flatEchoActive: Rack.echoActive(flatEcho),
    flatEngaged: Rack.chainEngaged(flat),
    presets,
    modeMatrix,
    freeSlow,
    freeFast,
    sync120Dotted8,
    sync90Quarter,
    bpmDetect,
    fullState,
    feedbackSingle,
    springIr: { len: sprIr.length, preMax, earlyE, lateE, diffE },
    masterOffParity: {
      unitWet: heading(masterOff.echoUnitWet.gain),
      direct: heading(masterOff.echoDirectGain.gain),
      head3: heading(masterOff.echoHead3.delayTime),
      fb: heading(masterOff.echoFeedbackGain.gain),
      springReady: masterOff.echoSpringReady,
      bass: heading(masterOff.echoToneBass.gain),
    },
    vocalOffParity: {
      vocalEngaged: Rack.vocalEngaged(vocalSettings),
      vUnitWet: heading(vocalOff.vocalChain.echoUnitWet.gain),
      vChorusReturn: heading(vocalOff.vocalChain.echoChorusReturn.gain),
      vHead1: heading(vocalOff.vocalChain.echoHead1.delayTime),
      vHead3: heading(vocalOff.vocalChain.echoHead3.delayTime),
      vFeedback: heading(vocalOff.vocalChain.echoFeedbackGain.gain),
      vSpringReady: vocalOff.vocalChain.echoSpringReady,
      vBass: heading(vocalOff.vocalChain.echoToneBass.gain),
      vTreble: heading(vocalOff.vocalChain.echoToneTreble.gain),
    },
  }));
})().catch((e) => { console.error(e && e.stack || e); process.exit(1); });
"""


def test_echo_501_dsp_presets_bpm_sync_and_both_buses():
    res = subprocess.run(
        ["node", "-e", ECHO_501_HARNESS],
        input=json.dumps({"rack": str(STATIC / "rack.js"), "rate": 48000}),
        capture_output=True, text=True,
    )
    assert res.returncode == 0, res.stderr
    got = json.loads(res.stdout)

    # Flat default keeps 501 out of the path
    assert got["flatEchoEnabled"] is False
    assert got["flatEchoActive"] is False
    assert got["flatEngaged"] is False

    # All 8 factory presets round-trip and engage cleanly
    assert len(got["presets"]) == 8
    for p in got["presets"]:
        assert p["matched"] == p["id"]
        assert p["active"] is True

    # Authentic RE-501 Mode 1..6 playback head matrix (Mode 4 = PB1 + PB3)
    assert got["modeMatrix"] == {
        "1": [1, 0, 0, 0],
        "2": [0, 1, 0, 0],
        "3": [0, 0, 1, 0],
        "4": [1, 0, 1, 0],
        "5": [0, 1, 1, 0],
        "6": [1, 1, 1, 0],
    }

    # S on S Head 4 free-running range matches RE-501 manual (0.55 s to 1.80 s)
    assert abs(got["freeSlow"]["h4"] - 1.80) < 1e-3
    assert abs(got["freeFast"]["h4"] - 0.55) < 1e-3

    # BPM Sync delay times (120 BPM dotted 1/8 = 375 ms; 90 BPM 1/4 = 667 ms)
    assert abs(got["sync120Dotted8"]["h3"] - 0.375) < 1e-4
    assert abs(got["sync120Dotted8"]["h1"] - 0.125) < 1e-4
    assert abs(got["sync90Quarter"]["h3"] - (60.0 / 90.0)) < 1e-4
    assert got["bpmDetect"] == {"fromTarget": 128, "fromAbc": 108, "fromBeats": 120, "none": None}

    # Full DSP state: Direct Sig kill-dry, opposite-phase Chorus LFO, S on S, Repeat vs Single, Spring & Tone
    fs = got["fullState"]
    assert fs["unitDry"] == 0 and fs["unitWet"] == 1 and fs["direct"] == 0
    assert fs["chorusSend"] == 1 and fs["chorusReturn"] > 0.5
    assert fs["chorusDepthL"] > 0 and abs(fs["chorusDepthL"] + fs["chorusDepthR"]) < 1e-9
    assert abs(fs["head3"] - 0.375) < 1e-4 and fs["head4Gain"] > 0
    assert fs["feedbackRepeat"] > 0.15 and got["feedbackSingle"] == 0
    assert fs["springReady"] is True and fs["springSend"] == 1 and fs["springReturn"] > 0.2
    assert fs["bass"] == -3.5 and fs["treble"] == 2.5

    # 3-Spring tank impulse has zero dry spike, stereo decorrelation, and decaying tail
    ir = got["springIr"]
    assert ir["len"] > 90000
    assert ir["preMax"] == 0
    assert ir["earlyE"] > ir["lateE"] > 0
    assert ir["diffE"] > 0

    # Master & Vocal offline render parity
    mo = got["masterOffParity"]
    assert mo["unitWet"] == 1 and mo["direct"] == 0 and mo["springReady"] is True and mo["bass"] == -3.5
    assert abs(mo["head3"] - 0.375) < 1e-4 and abs(mo["fb"] - fs["feedbackRepeat"]) < 1e-6

    vo = got["vocalOffParity"]
    assert vo["vocalEngaged"] is True
    assert vo["vUnitWet"] == 1 and vo["vChorusReturn"] > 0.4 and vo["vFeedback"] == 0
    assert abs(vo["vHead3"] - 0.25) < 1e-4 and abs(vo["vHead1"] - (0.25 / 3)) < 1e-4
    assert vo["vSpringReady"] is True and vo["vBass"] == -2 and vo["vTreble"] == 1.5


REPEATS = r"""
(async () => {
  const { instance } = await WebAssembly.instantiate(fs.readFileSync(input.wasm), {});
  const exp = instance.exports, sr = 24000, flat = JSON.parse(JSON.stringify(Rack.settings));
  const g = Rack.buildGraph(makeCtx(input.rate), flat);
  // half a second of noise into the echo as the rack sets it, then nothing: how loud the repeats are after a while and later
  function run(echo) {
    const s = JSON.parse(JSON.stringify(flat));
    s.echo = Object.assign(Rack.defaultEcho(), { enabled: true, echoOn: true }, echo, { directSig: false, chorusOn: false, reverbVolume: 0 });
    const c = g.chain, h = exp.echo_create(sr), v = (n) => heading(n);
    c.applySettings(s, true);
    const fb = v(c.echoFeedbackGain.gain);
    exp.echo_set_params(h, 1, 0, 0, 0, 1, v(c.echoHead1.delayTime), v(c.echoHead2.delayTime), v(c.echoHead3.delayTime), v(c.echoHead4.delayTime),
      v(c.echoHead1Gain.gain), v(c.echoHead2Gain.gain), v(c.echoHead3Gain.gain), v(c.echoHead4Gain.gain), fb, 0.8, 0, 0, 0, 1);
    const blocks = Math.ceil(input.seconds * sr / 512), sums = [0, 0];
    let seed = 1;
    for (let b = 0; b < blocks; b++) {
      const inL = new Float32Array(exp.memory.buffer, exp.echo_in_l(h), 512), inR = new Float32Array(exp.memory.buffer, exp.echo_in_r(h), 512);
      for (let i = 0; i < 512; i++) { seed = (seed * 16807) % 2147483647; inL[i] = inR[i] = b * 512 < sr / 2 ? (seed / 2147483647 - 0.5) * 0.5 : 0; }
      exp.echo_process(h, 512);
      const out = new Float32Array(exp.memory.buffer, exp.echo_out_l(h), 512), at = b * 512 / sr;
      const w = at >= 4 && at < 8 ? 0 : at >= input.seconds - 4 ? 1 : -1;
      if (w >= 0) { for (let i = 0; i < 512; i++) { sums[w] += out[i] * out[i]; } }
    }
    exp.echo_destroy(h);
    return { fb, change: 10 * Math.log10((sums[1] + 1e-20) / (sums[0] + 1e-20)), later: 10 * Math.log10(sums[1] / (4 * sr) + 1e-20) };
  }
  const got = { presets: {}, heads: {} };
  Rack.echoPresets.forEach((p) => { if (p.repeatMode !== 'single' && (p.echoOn || p.sosOn)) { got.presets[p.id] = run(p); } });
  for (const sosOn of [false, true]) {
    for (let mode = 1; mode <= 6; mode++) {
      got.heads[mode + (sosOn ? '+' : '')] = input.dial.map((intensity) => run({ mode, sosOn, intensity, repeatRate: 0.45 }));
    }
  }
  console.log(JSON.stringify(got));
})().catch((e) => { console.error(e && e.stack || e); process.exit(1); });
"""


def test_the_repeats_die_away_until_the_last_of_the_dial():
    out = subprocess.run(["node", "-e", ECHO_501_HARNESS.split("(async () => {")[0] + REPEATS], capture_output=True, text=True, timeout=120,
                         input=json.dumps({"rack": str(STATIC / "rack.js"), "wasm": str(STATIC / "wasm" / "rack-dsp.wasm"), "rate": 48000,
                                           "seconds": 24, "dial": [0.4, 0.6, 1.0]}))
    assert out.returncode == 0, out.stderr
    got = json.loads(out.stdout)
    assert {"dub_space", "multi_head", "sos_ambient", "warm_tape"} <= set(got["presets"])
    assert all(p["change"] < -6 for p in got["presets"].values()), got["presets"]
    for heads, (usual, high, full) in got["heads"].items():
        assert usual["change"] < -6 and high["change"] < -6, (heads, usual, high)
        assert full["later"] > max(usual["later"], high["later"]) + 20, (heads, full)
    assert all(got["heads"][heads][2]["change"] > 0 for heads in ("1", "2", "3", "5", "6"))      # by themselves, at the top
    one, three = got["heads"]["1"][0]["fb"], got["heads"]["5+"][0]["fb"]
    assert abs(one - 0.4 ** 1.15 * 0.88) < 1e-9 and three < one * 0.6                    # one head is as it always was


def test_echo_501_markup_css_and_no_scroll_wheel_hijack():
    rack_js = (STATIC / "rack.js").read_text(encoding="utf-8")
    styles_css = (STATIC / "styles.css").read_text(encoding="utf-8")

    # Placed between Compressor and Imager, visible on both Master and Vocal buses
    assert rack_js.index('id="unit-comp"') < rack_js.index('id="unit-echo"') < rack_js.index('id="unit-imager"')
    assert "#unit-echo" not in styles_css.split("/* Stack modules vertically")[0]
    assert ".unit-echo" in styles_css and ".echo-faceplate" in styles_css

    # Light theme gives 501 Chorus Echo a light faceplate matching the rest of the rack
    light_echo = styles_css[styles_css.index(':root[data-theme="light"] .unit-echo {'):styles_css.index(':root[data-theme="light"] .unit-reverb {')]
    assert "#f2eee9" in light_echo and ".echo-knob-val" in light_echo and ".echo-sec" in light_echo

    # Zero wheel hijack listeners in bindEcho (respects trackpad scroll protection)
    bind_echo = rack_js[rack_js.index("    bindEcho: function () {"):rack_js.index("    syncEcho: function () {")]
    assert ".addEventListener('wheel'" not in bind_echo

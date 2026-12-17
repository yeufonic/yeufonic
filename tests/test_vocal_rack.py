"""Tests for the Mastering Rack's separate Vocal Bus and level/backing trim support."""
from __future__ import annotations

import json
import os
import subprocess
from pathlib import Path

from app import config, jobs, library, storage
from app.db import JAM_SPACE, TRASH_SPACE, execute
from conftest import make_take

STATIC = Path(__file__).resolve().parent.parent / "app" / "static"


def _setup_voiced_take(data_dir: Path, take_id: str = "vr1", *, space_id: str = "default",
                       normalised: int = 0, loudness: float | None = None,
                       normalised_to: float | None = None, vocal_harmony: str | None = None) -> dict:
    take = make_take(id=take_id, title=f"Voice {take_id}", space_id=space_id, voice_id="v1")
    audio = library.take_audio_path(take_id, f"Voice {take_id}")
    audio.parent.mkdir(parents=True, exist_ok=True)
    audio.write_bytes(b"fLaCmixed")
    execute(
        "UPDATE takes SET audio_path = ?, normalised = ?, loudness = ?, normalised_to = ?, vocal_harmony = ? WHERE id = ?",
        (str(audio), normalised, loudness, normalised_to, vocal_harmony, take_id),
    )
    vp = jobs.voice_parts_folder(audio)
    vp.mkdir(parents=True, exist_ok=True)
    (vp / "vocal.flac").write_bytes(b"fLaCvocal-part")
    (vp / "backing.flac").write_bytes(b"fLaCbacking-part")
    return {**take, "audio_path": str(audio), "voice_dir": vp}


def test_vocal_parts_endpoints_and_fallbacks(client, data_dir):
    # 1. Recorded-voice take with kept voice halves + loudness normalisation offset
    t1 = _setup_voiced_take(data_dir, "vr1", normalised=1, loudness=-18.5, normalised_to=-14.0)
    info = client.get("/api/takes/vr1/vocal-parts")
    assert info.status_code == 200
    body = info.json()
    assert body == {
        "available": True,
        "can_separate": False,
        "source": "voice",
        "vocal_url": "/api/takes/vr1/voice-parts/vocal",
        "backing_urls": ["/api/takes/vr1/voice-parts/backing"],
        "gain_db": 4.5,
    }
    assert client.get("/api/takes/vr1").json()["vocal_parts_ready"] is True
    assert client.get("/api/takes").json()[0]["vocal_parts_ready"] is True

    # Serve vocal & backing halves; reject bad names & missing files
    rv = client.get("/api/takes/vr1/voice-parts/vocal")
    rb = client.get("/api/takes/vr1/voice-parts/backing")
    assert rv.status_code == 200 and rv.content == b"fLaCvocal-part"
    assert rb.status_code == 200 and rb.content == b"fLaCbacking-part"
    assert client.get("/api/takes/vr1/voice-parts/other").status_code == 400
    assert client.get("/api/takes/missing/voice-parts/vocal").status_code == 404
    assert client.get("/api/takes/missing/vocal-parts").status_code == 404

    # 2. Loudness offset is clamped safely to [-12, +12] dB
    _setup_voiced_take(data_dir, "vr2", normalised=1, loudness=-32.0, normalised_to=-14.0)
    assert client.get("/api/takes/vr2/vocal-parts").json()["gain_db"] == 12.0

    # 3a. Harmony-baked take WITHOUT dry.flac cannot reconstruct harmonies; falls back to stems / can_separate=True
    _setup_voiced_take(data_dir, "vr3", vocal_harmony="third")
    h_info = client.get("/api/takes/vr3/vocal-parts").json()
    assert h_info["available"] is False and h_info["can_separate"] is True

    # 3b. Harmony-baked take WITH kept voice halves + dry.flac builds vocal-harmony = vocal + (mix - dry) on demand
    import numpy as np
    from app import vocalharmony
    t3b = _setup_voiced_take(data_dir, "vr3b", vocal_harmony="third")
    a3b = Path(t3b["audio_path"])
    vp3b = jobs.voice_parts_folder(a3b)
    hp3b = jobs.harmony_parts(a3b)
    hp3b.mkdir(parents=True, exist_ok=True)
    rate = 44100
    t_arr = np.arange(rate // 4) / rate
    lead = np.stack([0.25 * np.sin(2 * np.pi * 220 * t_arr), 0.25 * np.sin(2 * np.pi * 220 * t_arr)], axis=-1).astype("float32")
    back = np.stack([0.15 * np.sin(2 * np.pi * 110 * t_arr), 0.15 * np.sin(2 * np.pi * 110 * t_arr)], axis=-1).astype("float32")
    harm = np.stack([0.12 * np.sin(2 * np.pi * 330 * t_arr), 0.12 * np.sin(2 * np.pi * 330 * t_arr)], axis=-1).astype("float32")
    vocalharmony.write_audio(vp3b / "vocal.flac", lead, rate, 16)
    vocalharmony.write_audio(vp3b / "backing.flac", back, rate, 16)
    vocalharmony.write_audio(hp3b / "dry.flac", lead + back, rate, 16)
    vocalharmony.write_audio(a3b, lead + back + harm, rate, 16)

    hb_info = client.get("/api/takes/vr3b/vocal-parts").json()
    assert hb_info["available"] is True and hb_info["source"] == "voice"
    assert hb_info["vocal_url"] == "/api/takes/vr3b/voice-parts/vocal-harmony"
    assert hb_info["backing_urls"] == ["/api/takes/vr3b/voice-parts/backing"]
    rh = client.get("/api/takes/vr3b/voice-parts/vocal-harmony")
    assert rh.status_code == 200 and (vp3b / "vocal-harmony.flac").is_file()
    rebuilt = vocalharmony.read_audio(vp3b / "vocal-harmony.flac", rate)
    assert np.max(np.abs(rebuilt - (lead + harm))) < 1e-3

    # 4. RoFormer Karaoke stem-set fallback: uses instruments (which already contains backing_vocals), no duplicates
    t4 = make_take(id="vr4", title="RoFormer Karaoke")
    a4 = library.take_audio_path("vr4", "RoFormer Karaoke")
    a4.parent.mkdir(parents=True, exist_ok=True)
    a4.write_bytes(b"fLaCaudio4")
    execute("UPDATE takes SET audio_path = ? WHERE id = 'vr4'", (str(a4),))
    sdir4 = data_dir / "stems" / "s4"
    sdir4.mkdir(parents=True, exist_ok=True)
    for fn in ("vocals.flac", "instruments.flac", "backing_vocals.flac"):
        (sdir4 / fn).write_bytes(b"fLaCstem")
    execute(
        "INSERT INTO stem_sets (id, take_id, title, model, wanted, fmt, status, folder, created_at) "
        "VALUES ('s4', 'vr4', 'RoFormer Karaoke', 'roformer_karaoke', 'vocals,instruments,backing_vocals', 'flac', 'done', ?, 1)",
        (str(sdir4),),
    )
    info4 = client.get("/api/takes/vr4/vocal-parts").json()
    assert info4["available"] is True and info4["source"] == "stems" and info4["gain_db"] == 0.0
    assert info4["vocal_url"] == "/api/stem-sets/s4/vocals.flac"
    assert info4["backing_urls"] == ["/api/stem-sets/s4/instruments.flac"]

    # 5. Demucs 4-stem fallback: mixes all non-vocal stems
    t5 = make_take(id="vr5", title="Demucs Four")
    a5 = library.take_audio_path("vr5", "Demucs Four")
    a5.parent.mkdir(parents=True, exist_ok=True)
    a5.write_bytes(b"fLaCaudio5")
    execute("UPDATE takes SET audio_path = ? WHERE id = 'vr5'", (str(a5),))
    sdir5 = data_dir / "stems" / "s5"
    sdir5.mkdir(parents=True, exist_ok=True)
    for fn in ("vocals.flac", "drums.flac", "bass.flac", "other.flac"):
        (sdir5 / fn).write_bytes(b"fLaCstem")
    execute(
        "INSERT INTO stem_sets (id, take_id, title, model, wanted, fmt, status, folder, created_at) "
        "VALUES ('s5', 'vr5', 'Demucs Four', 'htdemucs', 'vocals,drums,bass,other', 'flac', 'done', ?, 1)",
        (str(sdir5),),
    )
    info5 = client.get("/api/takes/vr5/vocal-parts").json()
    assert info5["available"] is True and info5["source"] == "stems"
    assert info5["vocal_url"] == "/api/stem-sets/s5/vocals.flac"
    assert info5["backing_urls"] == [
        "/api/stem-sets/s5/bass.flac",
        "/api/stem-sets/s5/drums.flac",
        "/api/stem-sets/s5/other.flac",
    ]

    # 6. Instrumental & karaoke takes do not expose Vocal Rack separation
    make_take(id="inst1", kind="instrumental", title="Inst")
    a_inst = library.take_audio_path("inst1", "Inst")
    a_inst.parent.mkdir(parents=True, exist_ok=True)
    a_inst.write_bytes(b"fLaCinst")
    execute("UPDATE takes SET audio_path = ? WHERE id = 'inst1'", (str(a_inst),))
    assert client.get("/api/takes/inst1/vocal-parts").json()["can_separate"] is False
    assert client.get("/api/takes/inst1").json()["vocal_parts_ready"] is False

    make_take(id="kar1", title="Kar", karaoke="chorus_lift")
    a_kar = library.take_audio_path("kar1", "Kar")
    a_kar.parent.mkdir(parents=True, exist_ok=True)
    a_kar.write_bytes(b"fLaCkar")
    execute("UPDATE takes SET audio_path = ? WHERE id = 'kar1'", (str(a_kar),))
    assert client.get("/api/takes/kar1/vocal-parts").json()["can_separate"] is False


def test_storage_reclaim_voice_parts_keeps_harmony_hardlinks(client, data_dir):
    t_live = _setup_voiced_take(data_dir, "vstore1")
    hp = jobs.harmony_parts(Path(t_live["audio_path"]))
    hp.mkdir(parents=True, exist_ok=True)
    os.link(t_live["voice_dir"] / "vocal.flac", hp / "vocal.flac")

    # Trash and Jam scratch passes have their own Storage entries and must not be double-counted under voice-parts.
    _setup_voiced_take(data_dir, "vtrash", space_id=TRASH_SPACE)
    _setup_voiced_take(data_dir, "vjam", space_id=JAM_SPACE)

    scan = client.get("/api/storage").json()
    vp_item = next(i for i in scan["items"] if i["id"] == "voice-parts")
    assert vp_item["files"] == 2
    assert vp_item["bytes"] == len(b"fLaCvocal-part") + len(b"fLaCbacking-part")

    reclaimed = storage.reclaim(["voice-parts"], storage.Busy(), lambda _: "x")
    assert reclaimed["freed"] == vp_item["bytes"]
    assert not t_live["voice_dir"].exists()
    assert Path(t_live["audio_path"]).is_file()
    assert (hp / "vocal.flac").read_bytes() == b"fLaCvocal-part"
    assert client.get("/api/takes/vstore1/vocal-parts").json() == {
        "available": False, "can_separate": True, "source": None,
        "vocal_url": None, "backing_urls": [], "gain_db": 0.0,
    }


VOCAL_RACK_HARNESS = r"""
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
    createDelay: () => node('delay', { delayTime: param(0) }),
    createOscillator: () => node('oscillator', { type: 'sine', frequency: param(440), start() {} }),
    createChannelSplitter: () => node('splitter'),
    createChannelMerger: () => node('merger'),
    createAnalyser: () => node('analyser', { fftSize: 2048 }),
    createPanner: () => node('panner', { positionX: param(0), positionY: param(0), positionZ: param(-1) }),
    createConvolver: () => node('convolver', { buffer: null, normalize: true }),
    createBuffer: (channels, length) => ({ getChannelData: () => new Float32Array(length) }),
    createMediaElementSource: () => node('element'),
    createBufferSource: () => node('buffer', { playbackRate: param(1), start() {}, stop() {} }),
    resume: () => Promise.resolve(),
    decodeAudioData: async () => ({ numberOfChannels: 2, length: 64, sampleRate: rate, getChannelData: () => new Float32Array(64) }),
    startRendering: async function () { return { numberOfChannels: 2, length: 64, sampleRate: rate, getChannelData: () => new Float32Array(64) }; },
  };
}
const input = JSON.parse(fs.readFileSync(0, 'utf8'));
const header = new Uint8Array(64);
header.set([0x66, 0x4c, 0x61, 0x43]);
header[18] = input.rate >> 12; header[19] = (input.rate >> 4) & 255; header[20] = (input.rate & 15) << 4;
const fetched = [];
const window = {
  addEventListener() {},
  AudioContext: function () { return makeCtx(input.rate); },
  OfflineAudioContext: function (channels, length, rate) { return makeCtx(rate); },
  State: { takes: [] },
};
const document = { getElementById: (id) => id === 'audio' ? { addEventListener() {}, dataset: {}, paused: true, currentTime: 0 } : null, querySelectorAll: () => [] };
const sandbox = {
  window, document, console, setTimeout, clearTimeout, Promise, JSON, Math, Blob, Float32Array, Uint8Array, ArrayBuffer, DataView, FormData: function () {},
  localStorage: { getItem: () => null, setItem() {} },
  fetch: async (url) => {
    fetched.push(url);
    if (url.endsWith('/vocal-parts')) {
      return {
        ok: true, url,
        json: async () => ({
          available: true, source: 'voice',
          vocal_url: '/api/takes/tv1/voice-parts/vocal',
          backing_urls: ['/api/takes/tv1/voice-parts/backing'],
          gain_db: 1.5,
        }),
      };
    }
    return { ok: true, url, arrayBuffer: async () => header.buffer.slice(0), json: async () => ({}) };
  }
};
vm.runInNewContext(fs.readFileSync(input.rack, 'utf8'), sandbox);
const Rack = window.Rack, Engine = window.RackEngine;

(async () => {
  const flat = JSON.parse(JSON.stringify(Rack.settings));
  const hasVocalKeyInFlat = Object.prototype.hasOwnProperty.call(flat, 'vocal');
  Engine.applySettings(flat);
  const idleNodes = Engine.ctx.made.length;
  const idleVocalChain = Engine.vocalChain;

  const presetsRoundTrip = {};
  const presetEngaged = {};
  for (const k of Object.keys(Rack.vocalPresets)) {
    presetsRoundTrip[k] = Rack.vocalPresetOf(Rack.vocalPresets[k]);
    presetEngaged[k] = Rack.vocalEngaged({ vocal: Rack.vocalPresets[k] });
  }

  const s = JSON.parse(JSON.stringify(flat));
  s.vocal = Rack.defaultVocal();
  s.vocal.levelDb = 3.5;
  s.vocal.backingDb = -2.0;
  s.vocal.eq = Object.assign({}, s.vocal.eq, { enabled: true, hp: 80, midFreq: 3200, midGain: 1.5, highGain: 2.0 });
  s.vocal.comp = Object.assign({}, s.vocal.comp, { enabled: true, threshold: -20, ratio: 4, attack: 0.01, release: 0.2, makeup: 3.0, mix: 1, knee: 10 });

  Engine.ensureVocalBus();
  Engine.vocalReady = true;
  Engine.vocalMatchDb = 1.5;
  Engine.vocalSolo = true;
  Engine.applySettings(s);
  await Engine.toneReady;

  const live = {
    sourceToChain: heading(Engine.sourceToChain.gain),
    vocalBusGain: heading(Engine.vocalBusGain.gain),
    vocalGain: heading(Engine.vocalGain.gain),
    backingGain: heading(Engine.backingGain.gain),
    vocalMatchGain: heading(Engine.vocalMatchGain.gain),
    masterDry: heading(Engine.masterDryGain.gain),
    masterWet: heading(Engine.masterWetGain.gain),
    vEqHp: heading(Engine.vocalChain.eqHP.frequency),
    vEqHigh: heading(Engine.vocalChain.eqHigh.gain),
    vCompThresh: heading(Engine.vocalChain.compressor.threshold),
  };

  // Capture offline graph constructed inside renderMasterBuffer via Rack.buildGraph wrapper
  const renderedEntries = [];
  const origBuild = Rack.buildGraph;
  Rack.buildGraph = function (ctx, settings) {
    const g = origBuild.apply(Rack, arguments);
    renderedEntries.push({ graph: g, ctx });
    return g;
  };
  fetched.length = 0;
  await Rack.renderMasterBuffer('tv1', s, false);
  const offlineEntry = renderedEntries[renderedEntries.length - 1];
  const offlineChain = offlineEntry.graph.chain;
  const off = {
    fetched: fetched.slice(),
    offlineOutputConnected: offlineEntry.graph.outputNode.to.includes(offlineEntry.ctx.destination),
    sourceToChain: heading(offlineChain.sourceToChain.gain),
    vocalBusGain: heading(offlineChain.vocalBusGain.gain),
    vocalGain: heading(offlineChain.vocalGain.gain),
    backingGain: heading(offlineChain.backingGain.gain),
    vocalMatchGain: heading(offlineChain.vocalMatchGain.gain),
    masterDry: heading(offlineChain.masterDryGain.gain),
    masterWet: heading(offlineChain.masterWetGain.gain),
    vEqHp: heading(offlineChain.vocalChain.eqHP.frequency),
    vEqHigh: heading(offlineChain.vocalChain.eqHigh.gain),
    vCompThresh: heading(offlineChain.vocalChain.compressor.threshold),
  };

  // Master Bypass disables vocal bus and renders the single baked file cleanly
  const bypassed = JSON.parse(JSON.stringify(s));
  bypassed.masterBypass = true;
  fetched.length = 0;
  await Rack.renderMasterBuffer('tv1', bypassed, false);
  const bypassEntry = renderedEntries[renderedEntries.length - 1];
  const bypassChain = bypassEntry.graph.chain;

  // Regression: setParamValue pattern on Vocal bus (busTarget -> engage -> mutate target) keeps stable object reference
  Rack.settings = JSON.parse(JSON.stringify(flat));
  Rack.activeBus = 'vocal';
  const t1 = Rack.busTarget();
  Rack.engage('eq');
  const t2 = Rack.busTarget();
  t1.eq.highGain = 6.0;
  t1.eq.hp = 160;
  t1.eq.preGain = 4;
  const tc = Rack.busTarget();
  Rack.engage('comp');
  tc.comp.threshold = -24;
  const tl = Rack.busTarget();
  Rack.engage('limit');
  tl.limit.drive = 3.0;
  Engine.vocalSolo = false;
  Engine.vocalReady = true;
  Engine.applySettings(Rack.settings);
  await Engine.toneReady;
  const vocalKnobFlow = {
    sameRef: t1 === t2 && Rack.settings.vocal === t1 && tc === t1 && tl === t1,
    vocalEngaged: Rack.vocalEngaged(Rack.settings),
    storedEqHigh: Rack.settings.vocal.eq.highGain,
    storedEqHp: Rack.settings.vocal.eq.hp,
    storedEqPre: Rack.settings.vocal.eq.preGain,
    storedCompEnabled: Rack.settings.vocal.comp.enabled,
    storedCompThresh: Rack.settings.vocal.comp.threshold,
    storedLimitEnabled: Rack.settings.vocal.limit.enabled,
    storedLimitDrive: Rack.settings.vocal.limit.drive,
    dspEqHigh: heading(Engine.vocalChain.eqHigh.gain),
    dspEqHp: heading(Engine.vocalChain.eqHP.frequency),
    dspEqPre: heading(Engine.vocalChain.inputGain.gain),
    dspCompThresh: heading(Engine.vocalChain.compressor.threshold),
    dspDry: heading(Engine.vocalChain.masterDryGain.gain),
    dspWet: heading(Engine.vocalChain.masterWetGain.gain),
  };

  console.log(JSON.stringify({
    hasVocalKeyInFlat,
    idleVocalChainNull: idleVocalChain === null,
    idleNodes,
    engagedDefault: Rack.chainEngaged(flat),
    vocalEngagedDefault: Rack.vocalEngaged(flat),
    vocalEngagedCustom: Rack.vocalEngaged(s),
    chainEngagedCustom: Rack.chainEngaged(s),
    vocalEngagedBypassed: Rack.vocalEngaged(Object.assign({}, s, { vocal: Object.assign({}, s.vocal, { bypass: true }) })),
    vocalEngagedMasterBypassed: Rack.vocalEngaged(bypassed),
    presetsRoundTrip,
    presetEngaged,
    live,
    off,
    bypassFetched: fetched.slice(),
    bypassDry: heading(bypassChain.masterDryGain.gain),
    bypassWet: heading(bypassChain.masterWetGain.gain),
    vocalKnobFlow,
  }));
})().catch((e) => { console.error(e && e.stack || e); process.exit(1); });
"""


def test_vocal_rack_dsp_presets_and_offline_parity():
    res = subprocess.run(
        ["node", "-e", VOCAL_RACK_HARNESS],
        input=json.dumps({"rack": str(STATIC / "rack.js"), "rate": 48000}),
        capture_output=True, text=True,
    )
    assert res.returncode == 0, res.stderr
    got = json.loads(res.stdout)

    # Flat default leaves Rack.settings untouched and creates zero extra vocal nodes lazily
    assert got["hasVocalKeyInFlat"] is False
    assert got["idleVocalChainNull"] is True
    assert got["engagedDefault"] is False and got["vocalEngagedDefault"] is False
    assert got["vocalEngagedCustom"] is True and got["chainEngagedCustom"] is True
    assert got["vocalEngagedBypassed"] is False and got["vocalEngagedMasterBypassed"] is False

    # Factory vocal presets round-trip and engage cleanly
    for key, matched in got["presetsRoundTrip"].items():
        assert matched == key
        assert got["presetEngaged"][key] is (key != "default")

    # Live Engine routing & parameters (including live Solo muting backing)
    live = got["live"]
    assert live["sourceToChain"] == 0 and live["vocalBusGain"] == 1
    assert live["masterDry"] == 0 and live["masterWet"] == 1
    assert abs(live["vocalGain"] - 10 ** (3.5 / 20)) < 1e-5
    assert live["backingGain"] == 0
    assert abs(live["vocalMatchGain"] - 10 ** (1.5 / 20)) < 1e-5
    assert live["vEqHp"] == 80 and live["vEqHigh"] == 2.0 and live["vCompThresh"] == -20

    # Offline render uses vocal + backing URLs (never /audio) and never bakes live Solo mute
    off = got["off"]
    assert off["offlineOutputConnected"] is True
    assert off["fetched"] == [
        "/api/takes/tv1/vocal-parts",
        "/api/takes/tv1/voice-parts/vocal",
        "/api/takes/tv1/voice-parts/backing",
    ]
    assert off["sourceToChain"] == 0 and off["vocalBusGain"] == 1
    assert off["masterDry"] == 0 and off["masterWet"] == 1
    assert abs(off["vocalGain"] - live["vocalGain"]) < 1e-5
    assert abs(off["backingGain"] - 10 ** (-2.0 / 20)) < 1e-5
    assert abs(off["vocalMatchGain"] - live["vocalMatchGain"]) < 1e-5
    assert (off["vEqHp"], off["vEqHigh"], off["vCompThresh"]) == (80, 2.0, -20)

    # Master Bypass bypasses vocal parts fetch and renders single baked audio file dry
    assert got["bypassFetched"] == ["/api/takes/tv1/audio"]
    assert got["bypassDry"] == 1 and got["bypassWet"] == 0

    # Regression: Vocal bus rotary knob changes survive busTarget -> engage -> mutation -> DSP
    vkf = got["vocalKnobFlow"]
    assert vkf["sameRef"] is True and vkf["vocalEngaged"] is True
    assert (vkf["storedEqHigh"], vkf["storedEqHp"], vkf["storedEqPre"]) == (6.0, 160, 4)
    assert vkf["storedCompEnabled"] is True and vkf["storedCompThresh"] == -24
    assert vkf["storedLimitEnabled"] is True and vkf["storedLimitDrive"] == 3.0
    assert vkf["dspEqHigh"] == 6.0 and vkf["dspEqHp"] == 160
    assert abs(vkf["dspEqPre"] - 10 ** (4 / 20)) < 1e-5
    assert vkf["dspCompThresh"] == -24
    assert vkf["dspDry"] == 0 and vkf["dspWet"] == 1


def test_rack_knobs_and_faders_do_not_hijack_scroll_wheel():
    rack_js = (STATIC / "rack.js").read_text(encoding="utf-8")
    bind_knobs = rack_js[rack_js.index("    bindKnobs: function () {"):rack_js.index("    syncKnobsToState: function () {")]
    bind_reverb = rack_js[rack_js.index("    bindReverb: function () {"):rack_js.index("    applyReverbPreset: function (")]
    peq_knobs = rack_js[rack_js.index("document.querySelectorAll('.peq-knob')"):rack_js.index("    syncPeq: function () {")]
    assert ".addEventListener('wheel'" not in bind_knobs
    assert ".addEventListener('wheel'" not in bind_reverb
    assert ".addEventListener('wheel'" not in peq_knobs

    peq_canvas = rack_js[rack_js.index("canvas.addEventListener('wheel'"):rack_js.index("document.querySelectorAll('.peq-knob')")]
    svg_wheel = rack_js.index("svg.addEventListener('wheel'")
    space_svg = rack_js[svg_wheel:rack_js.index("pageWork:", svg_wheel)]
    assert "if (self.bayScrolling())" in peq_canvas
    assert "self.bayScrolling()" in space_svg
    assert "bay.addEventListener('scroll'" in rack_js


def test_make_stems_button_hidden_and_disabled_while_stems_generate():
    rack_js = (STATIC / "rack.js").read_text(encoding="utf-8")
    app_js = (STATIC / "app.js").read_text(encoding="utf-8")

    # runStems notifies the rack immediately when stem separation is queued for a take
    assert "window.Rack.onStemsStarted(target.id)" in app_js
    assert "activeStemJob: function (takeId)" in rack_js
    assert "onStemsStarted: function (takeId)" in rack_js

    # syncVocalBar hides and disables Make stems while separating, and re-enables when idle
    sync_bar = rack_js[rack_js.index("    syncVocalBar: function () {"):rack_js.index("    loadVocalPartsInfo: function (take) {")]
    assert "else if (needSep && separating)" in sync_bar
    assert "makeStemsBtn.disabled = true;" in sync_bar
    assert "makeStemsBtn.classList.add('hidden');" in sync_bar
    assert "makeStemsBtn.disabled = false;" in sync_bar

    # Behavioral check in Node: Make stems hides & disables once onStemsStarted or active queued stem_set appears
    script = r"""
const fs = require('fs'), vm = require('vm');
function makeEl(id) {
  const cls = new Set();
  return {
    id, textContent: '', disabled: false, value: '',
    classList: {
      add(c) { cls.add(c); },
      remove(c) { cls.delete(c); },
      toggle(c, f) { if (f === undefined ? !cls.has(c) : f) cls.add(c); else cls.delete(c); },
      contains(c) { return cls.has(c); },
    },
    setAttribute() {}, addEventListener() {}, querySelectorAll: () => [],
  };
}
const els = {
  'rack-bus-bar': makeEl('rack-bus-bar'),
  'rack-vocal-trims': makeEl('rack-vocal-trims'),
  'rack-panel': makeEl('rack-panel'),
  'rack-vocal-status': makeEl('rack-vocal-status'),
  'rack-vocal-status-text': makeEl('rack-vocal-status-text'),
  'rack-vocal-make-stems': makeEl('rack-vocal-make-stems'),
};
const window = { addEventListener() {}, State: { takes: [{ id: 't1', stem_sets: [] }] } };
const document = { getElementById: (id) => els[id] || null, querySelectorAll: () => [] };
const sandbox = {
  window, document, console, setTimeout: () => 1, clearTimeout() {}, Promise, JSON, Math, Float32Array, Uint8Array,
  localStorage: { getItem: () => null, setItem() {} },
  fetch: async () => ({ ok: true, json: async () => ([]) }),
};
vm.runInNewContext(fs.readFileSync(process.argv[1], 'utf8'), sandbox);
const Rack = window.Rack;
Rack.currentTakeId = 't1';
Rack.activeBus = 'vocal';
Rack.vocalPlayer = { takeId: 't1', info: { available: false, can_separate: true }, vocalBuffer: null, backingBuffers: null, sources: [], startedAt: 0, rate: 1, loading: null, separating: false, error: '' };
Rack.syncVocalBar();
const before = { hidden: els['rack-vocal-make-stems'].classList.contains('hidden'), disabled: els['rack-vocal-make-stems'].disabled };
Rack.onStemsStarted('t1');
const during = { hidden: els['rack-vocal-make-stems'].classList.contains('hidden'), disabled: els['rack-vocal-make-stems'].disabled, text: els['rack-vocal-status-text'].textContent };
Rack.vocalPlayer.separating = false;
window.State.takes[0].stem_sets = [{ id: 's1', status: 'running' }];
Rack.syncVocalBar();
const fromState = { hidden: els['rack-vocal-make-stems'].classList.contains('hidden'), disabled: els['rack-vocal-make-stems'].disabled };
window.State.takes[0].stem_sets = [{ id: 's1', status: 'failed' }];
Rack.syncVocalBar();
const afterFail = { hidden: els['rack-vocal-make-stems'].classList.contains('hidden'), disabled: els['rack-vocal-make-stems'].disabled };
console.log(JSON.stringify({ before, during, fromState, afterFail }));
"""
    res = subprocess.run(["node", "-e", script, str(STATIC / "rack.js")], capture_output=True, text=True)
    assert res.returncode == 0, res.stderr
    got = json.loads(res.stdout)
    assert got["before"] == {"hidden": False, "disabled": False}
    assert got["during"]["hidden"] is True and got["during"]["disabled"] is True
    assert "Making the stems" in got["during"]["text"]
    assert got["fromState"] == {"hidden": True, "disabled": True}
    assert got["afterFail"] == {"hidden": False, "disabled": False}


def test_rack_never_extends_over_transport_bar_in_fit_or_full_size():
    script = r"""
const fs = require('fs'), vm = require('vm');
const props = {};
const cls = new Set(['is-open']);
const header = { offsetHeight: 44 };
const busBar = { offsetHeight: 48, classList: { contains: () => false } };
const bay = {
  scrollHeight: 1360,
  get clientHeight() {
    const m = parseFloat(props['--rack-bay-max'] || '9999');
    return Math.min(this.scrollHeight, m);
  },
};
const panel = {
  style: {
    top: '220px', bottom: '', width: '', left: '20px',
    setProperty(k, v) { props[k] = String(v); },
  },
  classList: {
    add(c) { cls.add(c); },
    remove(c) { cls.delete(c); },
    contains(c) { return cls.has(c); },
  },
  querySelector(sel) {
    if (sel === '.rack-bay') return bay;
    if (sel === '.rack-header') return header;
    return null;
  },
  get offsetHeight() {
    const z = parseFloat(props['--rack-zoom'] || '1');
    return Math.ceil((header.offsetHeight + busBar.offsetHeight + bay.clientHeight + 6) * z);
  },
  getBoundingClientRect() {
    const h = this.offsetHeight;
    const t = cls.has('is-floating') ? (parseFloat(this.style.top) || 8) : (window.innerHeight - (parseFloat(this.style.bottom) || 78) - h);
    return { top: t, bottom: t + h, height: h, width: parseFloat(this.style.width) || 1000, left: 20 };
  },
};
const player = { getBoundingClientRect: () => ({ top: 823, bottom: 900, height: 77 }) };
let fitSetting = '1';
const window = { innerHeight: 900, innerWidth: 1440, addEventListener() {}, getComputedStyle: () => ({ bottom: '78px' }) };
const document = {
  getElementById(id) {
    if (id === 'rack-panel') return panel;
    if (id === 'rack-bus-bar') return busBar;
    return null;
  },
  querySelector(sel) { return sel === '.player' ? player : null; },
  querySelectorAll: () => [],
};
const sandbox = {
  window, document, console, setTimeout: () => 1, clearTimeout() {}, Promise, JSON, Math, Float32Array, Uint8Array,
  localStorage: { getItem: (k) => k === 'yue2.rackFit' ? fitSetting : null, setItem() {} },
};
vm.runInNewContext(fs.readFileSync(process.argv[1], 'utf8'), sandbox);
const Rack = window.Rack;
Rack.drawPeq = () => {};

function snap() {
  const r = panel.getBoundingClientRect();
  return { top: r.top, bottom: r.bottom, height: r.height, bottomStyle: panel.style.bottom, zoom: Rack.rackZoom };
}

const out = {};
// 1. Docked + Fit
cls.delete('is-floating'); fitSetting = '1'; Rack.fitToWindow(); out.dockedFit = snap();
// 2. Docked + Full size
cls.delete('is-floating'); fitSetting = '0'; Rack.fitToWindow(); out.dockedFull = snap();
// 3. Floating + Fit (starting low enough that old code would overlap .player)
cls.add('is-floating'); panel.style.top = '300px'; fitSetting = '1'; Rack.fitToWindow(); out.floatingFit = snap();
// 4. Floating + Full size
cls.add('is-floating'); panel.style.top = '300px'; fitSetting = '0'; Rack.fitToWindow(); out.floatingFull = snap();
console.log(JSON.stringify(out));
"""
    res = subprocess.run(["node", "-e", script, str(STATIC / "rack.js")], capture_output=True, text=True)
    assert res.returncode == 0, res.stderr
    got = json.loads(res.stdout)
    for mode in ("dockedFit", "dockedFull"):
        assert got[mode]["bottomStyle"] == "77px", got[mode]
        assert got[mode]["bottom"] <= 823 and got[mode]["top"] >= 8, got[mode]
    for mode in ("floatingFit", "floatingFull"):
        assert got[mode]["bottom"] <= 815 and got[mode]["top"] >= 8, got[mode]


"""Refine (spike): the signal path gives back what it was given where nothing is cut, and the fixes take out what
they are for."""
import numpy as np

from app import refine


def _tone(freq, seconds, rate=refine.RATE, level=0.1):
    t = np.arange(int(seconds * rate)) / rate
    return (level * np.sin(2 * np.pi * freq * t)).astype(np.float32)


def test_the_transform_gives_back_what_it_was_given():
    x = np.random.default_rng(1).standard_normal(refine.RATE * 3).astype(np.float32) * 0.1
    y = refine._istft(refine._stft(x), len(x))
    assert np.max(np.abs(y - x)) < 1e-4


def test_nothing_asked_changes_nothing():
    audio = np.stack([_tone(440, 2), _tone(660, 2)], axis=1)
    out, removed = refine.refine(audio, {})
    assert np.array_equal(out, audio) and not np.any(removed)


def test_a_short_squeak_is_taken_out_and_the_music_kept():
    rng = np.random.default_rng(2)
    seconds = 6
    music = _tone(220, seconds, level=0.2) + _tone(330, seconds, level=0.1) + rng.standard_normal(refine.RATE * seconds).astype(np.float32) * 0.002
    squeak = np.zeros_like(music)
    at = refine.RATE * 3
    squeak[at:at + refine.RATE // 8] = _tone(5200, 0.125, level=0.05)
    audio = np.stack([music + squeak, music + squeak], axis=1)
    out, removed = refine.refine(audio, {"squeaks": 1.0})

    def energy_at(x, freq):
        spec = np.abs(np.fft.rfft(x[at:at + refine.RATE // 8, 0]))
        bins = np.fft.rfftfreq(refine.RATE // 8, 1 / refine.RATE)
        return float(np.sum(spec[(bins > freq - 100) & (bins < freq + 100)] ** 2))

    assert energy_at(out, 5200) < 0.25 * energy_at(audio, 5200)       # at least 6 dB less squeak
    assert energy_at(out, 220) > 0.9 * energy_at(audio, 220)           # the music below it untouched
    assert np.allclose(out + removed, audio, atol=1e-5)


def test_a_spectrogram_has_the_shape_it_says():
    audio = np.stack([_tone(1000, 2), _tone(1000, 2)], axis=1)
    pic = refine.spectrogram(audio, "mid", 300)
    assert len(pic["data"]) == pic["columns"] * pic["rows"]
    row = int(1000 / pic["top_hz"] * pic["rows"])
    column = np.frombuffer(pic["data"], np.uint8).reshape(pic["rows"], pic["columns"])[:, pic["columns"] // 2]
    assert abs(int(np.argmax(column)) - row) <= 1


# ---- the routes


def _take_with_sound(tmp_path):
    import subprocess

    from conftest import make_take
    audio = tmp_path / "takes" / "r1" / "song.flac"
    audio.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "quiet", "-f", "lavfi", "-i", "sine=frequency=440:duration=3",
                    "-ac", "2", "-ar", "48000", str(audio)], check=True)
    return make_take(audio_path=str(audio))


def test_settings_chosen_are_kept_on_the_take_and_a_kept_copy_starts_without(client, tmp_path):
    from app.db import one
    take = _take_with_sound(tmp_path)
    opened = client.post(f"/api/takes/{take['id']}/refine", json={"strengths": {"haze": 0.5}}).json()
    assert one("SELECT refined FROM takes WHERE id = ?", (take["id"],))["refined"] is None, "opening keeps nothing"

    chosen = client.post(f"/api/takes/{take['id']}/refine", json={"strengths": {"haze": 0.5}, "keep_settings": True}).json()
    assert chosen["key"] == opened["key"], "the same settings come back from what was kept"
    kept = one("SELECT refined FROM takes WHERE id = ?", (take["id"],))["refined"]
    assert kept and '"haze": 0.5' in kept

    copy = client.post(f"/api/takes/{take['id']}/refine/{chosen['key']}/keep").json()
    row = one("SELECT refined, audio_path, title FROM takes WHERE id = ?", (copy["id"],))
    assert row["refined"] is None and row["title"].endswith("refined")
    assert client.get(f"/api/takes/{take['id']}/refine/audio", params={"which": "removed", "key": chosen["key"]}).status_code == 200

    client.post(f"/api/takes/{take['id']}/refine", json={"strengths": {}, "keep_settings": True})
    assert one("SELECT refined FROM takes WHERE id = ?", (take["id"],))["refined"] is None, "every fix off clears them"


def test_a_loop_comes_back_as_six_channels_of_the_stretch_asked_for(client, tmp_path):
    take = _take_with_sound(tmp_path)
    r = client.post(f"/api/takes/{take['id']}/refine/loop", json={"strengths": {"squeaks": 1}, "start": 1.0, "end": 2.0})
    assert r.status_code == 200 and r.headers["x-channels"] == "6"
    assert len(r.content) == refine.RATE * 6 * 2
    assert client.post(f"/api/takes/{take['id']}/refine/loop", json={"start": 2.0, "end": 1.0}).status_code == 400


def test_new_settings_refine_from_the_take_decoded_and_measured_once(client, tmp_path, monkeypatch):
    from app import main, vocalharmony
    take = _take_with_sound(tmp_path)
    decoded, measured = [], []
    read, measure = vocalharmony.read_audio, refine.measure_audio
    monkeypatch.setattr(vocalharmony, "read_audio", lambda *a, **k: decoded.append(1) or read(*a, **k))
    monkeypatch.setattr(refine, "measure_audio", lambda *a, **k: measured.append(1) or measure(*a, **k))
    main.REFINE_SONGS.clear()
    for strengths in ({"haze": 0.5}, {"haze": 0.5, "harsh": 1.0}, {"harsh": 1.0}):
        assert client.post(f"/api/takes/{take['id']}/refine", json={"strengths": strengths}).status_code == 200
    client.post(f"/api/takes/{take['id']}/refine/loop", json={"strengths": {"tones": 1}, "start": 0.5, "end": 1.5})
    assert len(decoded) == 1 and len(measured) == 1


def test_extreme_sets_every_fix_far_past_firm():
    assert set(refine.PRESETS["extreme"]) == set(refine.FIXES)
    assert all(refine.PRESETS["extreme"][f] > refine.PRESETS["firm"][f] for f in refine.FIXES)
    assert all(v <= refine.MOST for v in refine.PRESETS["extreme"].values())


def test_tones_catches_steady_whistle_and_ignores_loud_broadband_chorus():
    rng = np.random.default_rng(7)
    seconds = 6
    n = refine.RATE * seconds
    noise = rng.standard_normal(n).astype(np.float32) * 0.015
    # Loud broadband chorus in the second half (10 dB louder, no narrow whistle)
    chorus = noise.copy()
    chorus[n // 2:] *= 3.2
    song_clean = refine.measure_audio(np.stack([chorus, chorus], axis=1))
    assert float(np.max(song_clean["mid"]["tone"])) == 0.0

    # Add a genuine steady narrow whistle at 6.5 kHz
    whistle = chorus + _tone(6500, seconds, level=0.04)
    song_whistle = refine.measure_audio(np.stack([whistle, whistle], axis=1))
    peak_bin = int(np.argmax(song_whistle["mid"]["tone"]))
    assert song_whistle["mid"]["tone"][peak_bin] > 4.0
    assert abs(float(refine.FREQS[peak_bin]) - 6500.0) < 60.0


def test_harsh_and_sibilance_masks_taper_smoothly_at_edges():
    # No brick-wall 0 -> 1 jumps between adjacent FFT bins
    assert float(np.max(np.abs(np.diff(refine._HARSH_MASK)))) < 0.08
    assert float(np.max(np.abs(np.diff(refine._SIB_MASK)))) < 0.05


def test_refine_peak_guard_prevents_new_clipping_and_preserves_removed_sum():
    rng = np.random.default_rng(9)
    n = refine.RATE * 3
    # Build a near-0 dBFS signal with a sharp 5.5 kHz transient so spectral subtraction could push peaks up
    base = (_tone(300, 3, level=0.6) + _tone(5500, 3, level=0.35) + rng.standard_normal(n).astype(np.float32) * 0.02).astype(np.float32)
    base *= 0.99 / float(np.max(np.abs(base)))
    audio = np.stack([base, base], axis=1)
    out, removed = refine.refine(audio, refine.PRESETS["firm"])
    assert float(np.max(np.abs(out))) <= 0.996
    assert np.allclose(out + removed, audio, atol=1e-5)


def test_refine_settings_endpoint_and_static_wasm_assets(client, tmp_path):
    """PUT /refine/settings persists slider positions without a whole-song render,
    and refine-worklet.js / refine-worker.js are served with proper JS MIME types."""
    from app.db import one

    take = _take_with_sound(tmp_path)
    res = client.put(f"/api/takes/{take['id']}/refine/settings", json={"strengths": {"squeaks": 0.8, "haze": 0.4}})
    assert res.status_code == 200
    assert res.json()["saved"] is True
    row = one("SELECT refined FROM takes WHERE id = ?", (take["id"],))
    assert row["refined"] and '"squeaks": 0.8' in row["refined"]

    res_clear = client.put(f"/api/takes/{take['id']}/refine/settings", json={"strengths": {}})
    assert res_clear.status_code == 200
    assert res_clear.json()["saved"] is False
    assert one("SELECT refined FROM takes WHERE id = ?", (take["id"],))["refined"] is None

    for asset in ("/static/refine-worklet.js", "/static/refine-worker.js"):
        r = client.get(asset)
        assert r.status_code == 200, f"Missing {asset}"
        assert "javascript" in r.headers.get("content-type", "")
        assert r.headers.get("cache-control") == "no-cache"


def test_wasm_refine_live_analyzer_parity_and_speed():
    """Exercise compiled refine_live_* and refine_an_* exports in rack-dsp.wasm and
    verify whistle/squeak detection parity with app/refine.py, exact Original - Refined = Removed,
    fast cached spectrogram redraws, and real-time AudioWorklet CPU speed."""
    import json
    import subprocess
    from pathlib import Path

    root = Path(__file__).resolve().parent.parent
    wasm_path = root / "app" / "static" / "wasm" / "rack-dsp.wasm"
    worklet_path = root / "app" / "static" / "refine-worklet.js"

    # Reference Python profile on a 4-second synthetic signal with a 6.5 kHz steady whistle
    sr = refine.RATE
    n = sr * 4
    t = np.arange(n, dtype=np.float32) / sr
    rng = np.random.default_rng(11)
    base = (
        0.2 * np.sin(2 * np.pi * 220.0 * t)
        + 0.04 * np.sin(2 * np.pi * 6500.0 * t)
        + rng.standard_normal(n).astype(np.float32) * 0.008
    ).astype(np.float32)
    py_prof = refine.measure_audio(np.stack([base, base], axis=1))
    py_peak_bin = int(np.argmax(py_prof["mid"]["tone"]))

    script = f"""
const fs = require('fs');
const vm = require('vm');
const bytes = fs.readFileSync({json.dumps(str(wasm_path))});
const wkCode = fs.readFileSync({json.dumps(str(worklet_path))}, 'utf8');

(async () => {{
  const mod = await WebAssembly.compile(bytes);
  const inst = await WebAssembly.instantiate(mod, {{}});
  const exp = inst.exports;
  const sr = 48000;
  const n = sr * 4;

  // Deterministic signal matching Python test: 220 Hz + 6500 Hz steady whistle + noise + 5200 Hz squeak at 2.0s
  const left = new Float32Array(n);
  const right = new Float32Array(n);
  let seed = 1337;
  for (let i = 0; i < n; i++) {{
    seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0;
    const noise = ((seed / 4294967296) - 0.5) * 0.016;
    const t = i / sr;
    const squeak = (i >= sr * 2 && i < sr * 2 + 6000) ? 0.08 * Math.sin(2 * Math.PI * 5200 * t) : 0;
    const v = 0.2 * Math.sin(2 * Math.PI * 220 * t) + 0.04 * Math.sin(2 * Math.PI * 6500 * t) + noise + squeak;
    left[i] = v;
    right[i] = v;
  }}

  // 1. RefineAnalyzer: profile + cached 1600-col spectrogram + instant redraw speed
  const an = exp.refine_an_create(sr);
  exp.refine_an_alloc_audio(an, n);
  new Float32Array(exp.memory.buffer, exp.refine_an_left_ptr(an), n).set(left);
  new Float32Array(exp.memory.buffer, exp.refine_an_right_ptr(an), n).set(right);
  exp.refine_an_init_song(an, 1600);

  const midTone = new Float32Array(exp.memory.buffer, exp.refine_an_profile_mid_tone(an), 1025);
  let wasmPeakBin = 0, wasmPeakVal = 0;
  for (let b = 0; b < 1025; b++) {{
    if (midTone[b] > wasmPeakVal) {{ wasmPeakVal = midTone[b]; wasmPeakBin = b; }}
  }}

  // Pack profile for live processor
  const profPacked = new Float32Array(1025 * 4 + 2);
  profPacked.set(new Float32Array(exp.memory.buffer, exp.refine_an_profile_mid_floor(an), 1025), 0);
  profPacked.set(new Float32Array(exp.memory.buffer, exp.refine_an_profile_mid_tone(an), 1025), 1025);
  profPacked.set(new Float32Array(exp.memory.buffer, exp.refine_an_profile_side_floor(an), 1025), 2050);
  profPacked.set(new Float32Array(exp.memory.buffer, exp.refine_an_profile_side_tone(an), 1025), 3075);
  profPacked[4100] = exp.refine_an_sib_usual(an);
  profPacked[4101] = exp.refine_an_harsh_usual(an);

  const tSpec0 = Date.now();
  exp.refine_an_render_view(an, 0, 0.8, 0.8, 0.5, 0.4, 0.3, 0.3, 1, 0);
  const specMs = Date.now() - tSpec0;
  const specCols = exp.refine_an_spec_cols(an) >>> 0;
  const lv = new Float32Array(exp.memory.buffer, exp.refine_an_levels_ptr(an), 3);
  const marks = new Float32Array(exp.memory.buffer, exp.refine_an_marks_ptr(an), 400);
  let maxMark = 0;
  for (let m = 0; m < 400; m++) if (marks[m] > maxMark) maxMark = marks[m];
  const levelOrig = lv[0], levelRef = lv[1], levelRem = lv[2];
  exp.refine_an_destroy(an);

  // 2. RefineLive via actual refine-worklet.js processor class
  let ProcCls = null;
  class FakeAWP {{
    constructor() {{ this.port = {{ onmessage: null, sent: [], postMessage(m) {{ this.sent.push(m); }} }}; }}
  }}
  const sb = {{
    AudioWorkletProcessor: FakeAWP,
    registerProcessor: (name, cls) => {{ ProcCls = cls; }},
    sampleRate: sr,
    WebAssembly, Float32Array, Number, Boolean, String
  }};
  vm.runInNewContext(wkCode, sb);
  const proc = new ProcCls({{
    processorOptions: {{
      wasmModule: mod,
      initialStrengths: {{ squeaks: 1.0, tones: 1.0, shimmer: 0.4, haze: 0.4, sibilance: 0.2, harsh: 0.2 }}
    }}
  }});
  proc.port.onmessage({{ data: {{ type: 'profile', data: profPacked }} }});

  const o0L = new Float32Array(128), o0R = new Float32Array(128);
  const o1L = new Float32Array(128), o1R = new Float32Array(128);
  const o2L = new Float32Array(128), o2R = new Float32Array(128);
  let maxSumErr = 0, remEnergy = 0, refEnergy = 0;
  const tLive0 = Date.now();
  for (let start = 0; start < n; start += 128) {{
    const inL = left.subarray(start, start + 128);
    const inR = right.subarray(start, start + 128);
    proc.process([[inL, inR]], [[o0L, o0R], [o1L, o1R], [o2L, o2R]]);
    if (start >= 8192) {{
      for (let i = 0; i < 128; i++) {{
        const err = Math.abs((o1L[i] + o2L[i]) - o0L[i]);
        if (err > maxSumErr) maxSumErr = err;
        remEnergy += o2L[i] * o2L[i];
        refEnergy += o1L[i] * o1L[i];
      }}
    }}
  }}
  const live4sMs = Date.now() - tLive0;

  console.log(JSON.stringify({{
    wasmPeakBin, wasmPeakVal, specMs, specCols, maxMark,
    levelOrig, levelRef, levelRem, maxSumErr, remEnergy, refEnergy, live4sMs
  }}));
}})();
"""
    proc = subprocess.run(["node", "-e", script], capture_output=True, text=True, check=True)
    got = json.loads(proc.stdout.strip())
    assert abs(got["wasmPeakBin"] - py_peak_bin) <= 1, f"Whistle bin mismatch: WASM {got['wasmPeakBin']} vs Py {py_peak_bin}"
    assert got["wasmPeakVal"] > 4.0
    assert got["specCols"] == 1600
    assert got["specMs"] < 1500, f"Cached 1600-col spectrogram redraw too slow: {got['specMs']} ms"
    assert got["maxMark"] > 10.0
    assert got["levelRef"] <= got["levelOrig"] + 0.05
    assert got["maxSumErr"] < 1e-6, f"Refined + Removed != Original: {got['maxSumErr']}"
    assert got["remEnergy"] > 0.1 and got["refEnergy"] > 10.0
    assert got["live4sMs"] < 2000, f"4s live Refine AudioWorklet too slow: {got['live4sMs']} ms"


def test_refine_target_spots_python_time_and_freq():
    """Targeted spectrogram boxes cut only inside their time x frequency window (or whole song when whole=True)."""
    sr = refine.RATE
    n = sr * 3
    t = np.arange(n, dtype=np.float32) / sr
    bed = 0.25 * np.sin(2 * np.pi * 220.0 * t)
    tone = 0.12 * np.sin(2 * np.pi * 3500.0 * t)
    mono = (bed + tone).astype(np.float32)
    audio = np.stack([mono, mono], axis=1)

    spot = {"start": 0.5, "end": 1.5, "lo_hz": 3100.0, "hi_hz": 3900.0, "depth": 24.0, "whole": False, "on": True}
    out, rem = refine.refine(audio, {}, spots=[spot])
    assert np.allclose(out + rem, audio, atol=1e-5)

    sl_in = slice(int(0.7 * sr), int(1.3 * sr))
    sl_out = slice(int(2.0 * sr), int(2.6 * sr))
    rem_in_rms = float(np.sqrt(np.mean(rem[sl_in] ** 2)))
    rem_out_rms = float(np.sqrt(np.mean(rem[sl_out] ** 2)))
    assert rem_in_rms > 0.06, f"Spot did not remove target tone inside window: {rem_in_rms}"
    assert rem_out_rms < 1e-4, f"Spot leaked outside time window: {rem_out_rms}"

    # 220 Hz bed inside the window must stay intact (within 0.5 dB)
    bed_in_orig = float(np.sqrt(np.mean(bed[sl_in] ** 2)))
    out_in_rms = float(np.sqrt(np.mean(out[sl_in, 0] ** 2)))
    assert abs(out_in_rms - bed_in_orig) < 0.02

    # Whole song mode cuts both inside and outside the box's time window
    spot_whole = {**spot, "whole": True}
    _, rem_whole = refine.refine(audio, {}, spots=[spot_whole])
    assert float(np.sqrt(np.mean(rem_whole[sl_out] ** 2))) > 0.06

    # Muted spot leaves audio completely untouched
    spot_off = {**spot, "on": False}
    out_off, rem_off = refine.refine(audio, {}, spots=[spot_off])
    assert np.allclose(out_off, audio) and float(np.max(np.abs(rem_off))) == 0.0


def test_refine_spots_api_persistence_and_keep(client, tmp_path):
    """Spots persist in takes.refined, change the render cache key, work in /loop, and survive /keep."""
    from app.db import one

    take = _take_with_sound(tmp_path)
    spot = [{"start": 0.2, "end": 1.2, "lo_hz": 4500.0, "hi_hz": 5800.0, "depth": 20.0, "whole": False, "on": True}]

    r_set = client.put(f"/api/takes/{take['id']}/refine/settings", json={"strengths": {}, "spots": spot})
    assert r_set.status_code == 200
    assert r_set.json()["saved"] is True
    row = one("SELECT refined FROM takes WHERE id = ?", (take["id"],))
    assert row["refined"] and '"spots"' in row["refined"]

    r_plain = client.post(f"/api/takes/{take['id']}/refine", json={"strengths": {}, "spots": []})
    r_spot = client.post(f"/api/takes/{take['id']}/refine", json={"strengths": {}, "spots": spot})
    assert r_plain.status_code == 200 and r_spot.status_code == 200
    assert r_plain.json()["key"] != r_spot.json()["key"]
    assert len(r_spot.json()["spots"]) == 1

    r_loop = client.post(
        f"/api/takes/{take['id']}/refine/loop",
        json={"strengths": {}, "spots": spot, "start": 0.1, "end": 1.4},
    )
    assert r_loop.status_code == 200 and len(r_loop.content) > 0

    r_keep = client.post(f"/api/takes/{take['id']}/refine/{r_spot.json()['key']}/keep")
    assert r_keep.status_code == 200 and r_keep.json()["id"] != take["id"]


def test_wasm_refine_spots_parity():
    """Verify compiled rack-dsp.wasm RefineLive + RefineAnalyzer + refine-worklet.js spot gating and loop wrap."""
    import json
    import subprocess
    from pathlib import Path

    root = Path(__file__).resolve().parent.parent
    wasm_path = root / "app" / "static" / "wasm" / "rack-dsp.wasm"
    worklet_path = root / "app" / "static" / "refine-worklet.js"

    script = f"""
const fs = require('fs');
const vm = require('vm');
const bytes = fs.readFileSync({json.dumps(str(wasm_path))});
const wkCode = fs.readFileSync({json.dumps(str(worklet_path))}, 'utf8');

(async () => {{
  const mod = await WebAssembly.compile(bytes);
  const inst = await WebAssembly.instantiate(mod, {{}});
  const exp = inst.exports;
  const sr = 48000;
  const n = sr * 3;

  const left = new Float32Array(n);
  const right = new Float32Array(n);
  for (let i = 0; i < n; i++) {{
    const t = i / sr;
    const v = 0.25 * Math.sin(2 * Math.PI * 220 * t) + 0.12 * Math.sin(2 * Math.PI * 3500 * t);
    left[i] = v;
    right[i] = v;
  }}

  // 1. Analyzer marks check with time-bounded spot 0.5..1.5s, 3100..3900 Hz, -24 dB
  const an = exp.refine_an_create(sr);
  exp.refine_an_alloc_audio(an, n);
  new Float32Array(exp.memory.buffer, exp.refine_an_left_ptr(an), n).set(left);
  new Float32Array(exp.memory.buffer, exp.refine_an_right_ptr(an), n).set(right);
  exp.refine_an_init_song(an, 400);
  const sbuf = new Float32Array(exp.memory.buffer, exp.refine_an_spots_buf(an), 7);
  sbuf.set([0.5, 1.5, 3100, 3900, 24, 0, 1]);
  exp.refine_an_apply_spots(an, 1);
  exp.refine_an_render_view(an, 0, 0, 0, 0, 0, 0, 0, 2, 0);
  const marks = new Float32Array(exp.memory.buffer, exp.refine_an_marks_ptr(an), 400);
  let markIn = 0, markOut = 0;
  for (let m = 100; m < 160; m++) markIn += marks[m] / 60;
  for (let m = 280; m < 350; m++) markOut += marks[m] / 70;
  exp.refine_an_destroy(an);

  // 2. Worklet live streaming with spots + transport reset
  let ProcCls = null;
  class FakeAWP {{
    constructor() {{ this.port = {{ onmessage: null, sent: [], postMessage(m) {{ this.sent.push(m); }} }}; }}
  }}
  const sb = {{
    AudioWorkletProcessor: FakeAWP,
    registerProcessor: (name, cls) => {{ ProcCls = cls; }},
    sampleRate: sr,
    WebAssembly, Float32Array, Array, Number, Boolean, String
  }};
  vm.runInNewContext(wkCode, sb);
  const spot = [{{ start: 0.5, end: 1.5, lo_hz: 3100, hi_hz: 3900, depth: 24, whole: false, on: true }}];
  const proc = new ProcCls({{
    processorOptions: {{ wasmModule: mod, initialStrengths: {{}}, initialSpots: spot }}
  }});
  proc.port.onmessage({{ data: {{ type: 'reset', startTimeSec: 0.0, loopEnabled: false, loopStart: 0, loopEnd: 0 }} }});

  const lat = proc._latencySamples;
  const o0L = new Float32Array(128), o0R = new Float32Array(128);
  const o1L = new Float32Array(128), o1R = new Float32Array(128);
  const o2L = new Float32Array(128), o2R = new Float32Array(128);
  let remIn = 0, remOut = 0;
  for (let start = 0; start < n - 128; start += 128) {{
    proc.process([[left.subarray(start, start + 128), right.subarray(start, start + 128)]], [[o0L, o0R], [o1L, o1R], [o2L, o2R]]);
    for (let i = 0; i < 128; i++) {{
      const idx = start + i;
      if (idx >= sr * 0.7 + lat && idx < sr * 1.3 + lat) remIn += o2L[i] * o2L[i];
      else if (idx >= sr * 2.0 + lat && idx < sr * 2.6 + lat) remOut += o2L[i] * o2L[i];
    }}
  }}
  console.log(JSON.stringify({{ markIn, markOut, remIn, remOut }}));
}})();
"""
    proc = subprocess.run(["node", "-e", script], capture_output=True, text=True, check=True)
    got = json.loads(proc.stdout.strip())
    assert got["markIn"] > 30.0 and got["markOut"] < 0.5, f"Analyzer spot marks failed: {got}"
    assert got["remIn"] > 100.0 and got["remOut"] < 0.01, f"Live worklet spot gating failed: {got}"


def test_refine_playback_norm_and_wasm_rack_routing():
    """Verify refine.js matches normalised take loudness (with transparent -1 dBFS peak guard),
    applies player volume/mute AFTER the mastering rack, and initializes the Rust WASM strip
    when 'Through the mastering' is enabled."""
    from pathlib import Path
    js_path = Path(__file__).resolve().parent.parent / "app" / "static" / "refine.js"
    code = js_path.read_text(encoding="utf-8")
    assert "function normPlaybackDb()" in code
    assert "function makeNormGuardCurve()" in code
    assert "R.outVol = R.ctx.createGain()" in code
    assert "R.normOut.connect(graph.inputNode)" in code
    assert "graph.outputNode.connect(R.outVol)" in code
    assert "graph.chain.ensureWasmStrip(settings, false, false)" in code
    assert "volEl.addEventListener('input'" in code
    assert "muteEl.addEventListener('click'" in code
    assert "function handoffToMain(take, at)" in code
    assert "handoffToMain(handoffTake, handoffAt)" in code
    assert "close({ stopPlayback: true })" in code


def test_refine_live_mastering_rack_sync_and_coexistence():
    """Verify Mastering Rack tweaks apply in-place to Refine's live mastering chain without
    rebuilding or dropping 'Through the mastering' on bypass/reset, and that Refine + Rack
    stay synced on the same take without overlapping playback."""
    from pathlib import Path
    root = Path(__file__).resolve().parent.parent / "app" / "static"
    refine_js = (root / "refine.js").read_text(encoding="utf-8")
    rack_js = (root / "rack.js").read_text(encoding="utf-8")
    app_js = (root / "app.js").read_text(encoding="utf-8")
    win_js = (root / "windows.js").read_text(encoding="utf-8")

    # Refine updates an already-built mastering graph in-place without tearing it down
    assert "R.rackGraph.chain.applySettings(livePrep, false)" in refine_js
    assert "function rackOpenOnThisTake()" in refine_js
    assert "findRack(true)" in refine_js
    assert "R.rackBuilding" in refine_js
    # Full Vocal bus parity (vocal/backing faders, Solo, vocal strip) runs live inside Refine
    assert "function buildVocalMixer(ctx)" in rack_js
    assert "buildVocalMixer: buildVocalMixer" in rack_js
    assert "getVocalParts:" in rack_js
    assert "isVocalSolo:" in rack_js
    assert "async function syncVocalRouting(settings, atOnce)" in refine_js
    assert "function spawnVocalSources(when, startAt, total)" in refine_js
    assert "R.origMixGain" in refine_js
    assert "R.rackUserTouched" in refine_js
    # Live DS-201 Key Listen is preserved during live Refine auditioning
    assert "settings.gate.scListen = false" not in refine_js
    # Refine exposes pause/togglePlay/isPlaying so main transport & Space never double-play
    assert "pause: pause," in refine_js
    assert "togglePlay:" in refine_js
    assert "get isPlaying()" in refine_js
    # Rack notifies Refine on DSP engine switch and panel open
    assert "engineChanged: true" in rack_js
    # stopOtherAudio pauses Refine when another audio source starts
    assert "except !== 'refine' && window.Refine && window.Refine.isPlaying" in app_js
    # M hotkey and transport M chiclet align Mastering Rack to Refine's take when Refine is open
    assert "window.Refine.currentTakeId" in app_js
    assert "window.Refine.currentTakeId" in win_js





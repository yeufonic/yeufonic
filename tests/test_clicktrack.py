"""Offline tests for beat-tracked click track detection, caching, synthesis, and API routes."""
from __future__ import annotations

import time
from pathlib import Path

import numpy as np

from app import clicktrack, config, db
from conftest import make_take


def _synthetic_logits(duration_s: float = 12.0, bpm: float = 120.0, fps: float = 50.0):
    """Build synthetic neural beat/downbeat logits at `bpm` in 4/4."""
    n = int(round(duration_s * fps))
    beat_logit = np.full(n, -6.0, dtype=np.float32)
    db_logit = np.full(n, -8.0, dtype=np.float32)
    period = 60.0 / bpm
    idx = 0
    t = 0.5
    while t < duration_s - 0.5:
        f = int(round(t * fps))
        if 0 <= f < n:
            beat_logit[f] = 4.0
            if f > 0:
                beat_logit[f - 1] = 1.0
            if f + 1 < n:
                beat_logit[f + 1] = 1.0
            if idx % 4 == 0:
                db_logit[f] = 4.5
        t += period
        idx += 1
    return beat_logit, db_logit


def test_dp_postprocess_tracks_steady_beats_and_downbeats():
    b_logit, db_logit = _synthetic_logits(duration_s=12.0, bpm=120.0)
    beats, downbeats, bpm = clicktrack.dp_postprocess(b_logit, db_logit, fps=50.0)
    assert 118.0 <= bpm <= 122.0
    assert len(beats) >= 20
    assert len(downbeats) >= 5
    # Every beat spacing is close to 0.5 s (120 BPM)
    iois = np.diff(beats)
    assert np.all((iois > 0.44) & (iois < 0.56))


def test_dp_postprocess_rejects_double_click_and_bridges_quiet_gap():
    b_logit, db_logit = _synthetic_logits(duration_s=14.0, bpm=100.0)
    # Inject a false weak bump 0.20 s before a strong beat at ~5.3 s
    b_logit[int(round(5.10 * 50))] = 0.25
    # Drop two consecutive beats around 8.3 s and 8.9 s (quiet pause)
    for drop_t in (8.3, 8.9):
        f = int(round(drop_t * 50))
        b_logit[max(0, f - 2):f + 3] = -2.0
    beats, _, bpm = clicktrack.dp_postprocess(b_logit, db_logit, fps=50.0)
    assert 98.0 <= bpm <= 102.0
    iois = np.diff(beats)
    # No rapid double-click (< 0.42 s) and no dropped long gap (> 0.85 s)
    assert float(np.min(iois)) > 0.42
    assert float(np.max(iois)) < 0.85


def test_dp_postprocess_does_not_flip_to_half_time_when_alternate_beats_are_stronger():
    """Stronger beats 1 & 3 (giving a taller 2x-period autocorrelation peak) must still track 105 BPM, not 52.5."""
    n = int(round(14.0 * 50.0))
    b_logit = np.full(n, -6.0, dtype=np.float32)
    db_logit = np.full(n, -8.0, dtype=np.float32)
    period = 60.0 / 105.0
    t, idx = 0.5, 0
    while t < 13.5:
        f = int(round(t * 50.0))
        b_logit[f] = 5.0 if idx % 2 == 0 else 1.5
        if idx % 4 == 0:
            db_logit[f] = 4.5
        t += period
        idx += 1
    beats, downbeats, bpm = clicktrack.dp_postprocess(b_logit, db_logit, fps=50.0)
    assert 102.0 <= bpm <= 108.0
    assert len(beats) >= 20 and len(downbeats) >= 5


def test_dp_postprocess_handles_silence():
    n = 200
    beats, downbeats, bpm = clicktrack.dp_postprocess(
        np.full(n, -6.0, dtype=np.float32),
        np.full(n, -8.0, dtype=np.float32),
    )
    assert len(beats) == 0 and len(downbeats) == 0 and bpm == 0.0


def test_synth_click_exact_length_and_downbeat_accent():
    sr = 48000
    click = clicktrack.synth_click([0.5, 1.0, 1.5, 2.0], [0.5], duration=2.5, sr=sr, accents=True)
    assert len(click) == int(round(2.5 * sr))
    db_peak = float(np.max(np.abs(click[int(0.5 * sr):int(0.55 * sr)])))
    off_peak = float(np.max(np.abs(click[int(1.0 * sr):int(1.05 * sr)])))
    quiet_peak = float(np.max(np.abs(click[int(0.7 * sr):int(0.9 * sr)])))
    assert db_peak > off_peak > 0.2
    assert quiet_peak < 1e-5


def test_synth_click_is_plain_by_default():
    """The downbeats are found without the time signature, so every click sounds the same unless asked."""
    sr = 48000
    click = clicktrack.synth_click([0.5, 1.0, 1.5, 2.0], [0.5], duration=2.5, sr=sr)
    first = click[int(0.5 * sr):int(0.55 * sr)]
    second = click[int(1.0 * sr):int(1.05 * sr)]
    assert np.allclose(first, second, atol=1e-4)


def test_expand_beats_doubles_the_clicks():
    assert clicktrack.expand_beats([1.0, 2.0, 3.0], 1) == [1.0, 2.0, 3.0]
    assert clicktrack.expand_beats([1.0, 2.0, 3.0], 2) == [1.0, 1.5, 2.0, 2.5, 3.0, 3.5]
    sr = 48000
    click = clicktrack.synth_click([0.5, 1.0], [], duration=2.0, sr=sr, subdivide=2)
    assert float(np.max(np.abs(click[int(0.75 * sr):int(0.8 * sr)]))) > 0.2


def test_detect_beats_caches_and_invalidates_on_audio_change(tmp_path, monkeypatch):
    audio = tmp_path / "song.flac"
    audio.write_bytes(b"fake-audio-v1")
    calls = {"n": 0}
    b_logit, db_logit = _synthetic_logits(duration_s=8.0, bpm=120.0)

    monkeypatch.setattr(clicktrack, "_decode_mono", lambda p, sr=clicktrack.ANALYSIS_SR: np.zeros(8 * sr, dtype=np.float32))

    def fake_predict(y, progress=None):
        calls["n"] += 1
        return b_logit, db_logit

    monkeypatch.setattr(clicktrack, "_predict_logits", fake_predict)

    first = clicktrack.detect_beats(audio)
    assert calls["n"] == 1
    assert clicktrack.beats_cache_path(audio).is_file()
    assert len(first["beats"]) > 10

    # Second call reads cache without running inference
    second = clicktrack.detect_beats(audio)
    assert calls["n"] == 1
    assert second == first

    # Rewritten audio invalidates the cache
    audio.write_bytes(b"fake-audio-v2-different-length")
    third = clicktrack.detect_beats(audio)
    assert calls["n"] == 2
    assert len(third["beats"]) > 10


def test_beats_endpoint_click_save_and_volume_setting(client, tmp_path, monkeypatch):
    # Setting exists in Audio, Takes & Stems with default 100 (and boost options above 100%)
    settings = client.get("/api/settings").json()["settings"]
    spec = next(item for item in settings if item["key"] == "audio.click_volume")
    assert spec["group"] == "audio"
    assert spec["default"] == "100"
    assert spec["value"] == "100"
    assert any(int(opt["value"]) > 100 for opt in spec["options"])

    # Create a done take with a real silent WAV file
    tid = make_take(status="done", title="Steady Beat")["id"]
    audio_path = config.TAKES_DIR / tid / "steady-beat.wav"
    audio_path.parent.mkdir(parents=True, exist_ok=True)
    # Write a 4 s silent WAV via ffmpeg or python wave
    import wave
    with wave.open(str(audio_path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(22050)
        wf.writeframes(b"\x00\x00" * (22050 * 4))
    db.execute("UPDATE takes SET audio_path = ?, duration = 4.0 WHERE id = ?", (str(audio_path), tid))

    b_logit, db_logit = _synthetic_logits(duration_s=4.0, bpm=120.0)
    monkeypatch.setattr(clicktrack, "_predict_logits", lambda y, progress=None: (b_logit, db_logit))

    # GET /api/takes/{id}/beats
    res = client.get(f"/api/takes/{tid}/beats")
    assert res.status_code == 200
    body = res.json()
    assert 115.0 <= body["bpm"] <= 125.0
    assert len(body["beats"]) >= 5

    # POST /api/takes/{id}/prepare-download with format="click"
    prep = client.post(f"/api/takes/{tid}/prepare-download", json={"format": "click"})
    assert prep.status_code == 200
    token = prep.json()["token"]
    for _ in range(50):
        st = client.get(f"/api/downloads/{token}").json()
        if st["state"] != "working":
            break
        time.sleep(0.05)
    assert st["state"] == "done", st
    dl = client.get(f"/api/downloads/{token}/file")
    assert dl.status_code == 200
    assert dl.headers["content-type"].startswith("audio/mpeg")
    from urllib.parse import unquote
    assert "Steady Beat - click.mp3" in unquote(dl.headers.get("content-disposition", ""))
    assert len(dl.content) > 1000

    # POST /api/takes/{id}/prepare-download with format="mp3" and click=True bundles both into a zip
    import io
    import zipfile
    prep_zip = client.post(f"/api/takes/{tid}/prepare-download", json={"format": "mp3", "click": True})
    assert prep_zip.status_code == 200
    token_zip = prep_zip.json()["token"]
    for _ in range(50):
        st = client.get(f"/api/downloads/{token_zip}").json()
        if st["state"] != "working":
            break
        time.sleep(0.05)
    assert st["state"] == "done", st
    dl_zip = client.get(f"/api/downloads/{token_zip}/file")
    assert dl_zip.status_code == 200
    assert dl_zip.headers["content-type"].startswith("application/zip")
    assert "Steady Beat.zip" in unquote(dl_zip.headers.get("content-disposition", ""))
    with zipfile.ZipFile(io.BytesIO(dl_zip.content)) as zf:
        names = set(zf.namelist())
        assert "Steady Beat.mp3" in names
        assert "Steady Beat - click.mp3" in names
        assert zf.getinfo("Steady Beat - click.mp3").file_size > 1000

    # POST /api/takes/{id}/prepare-download with format="click" and recipe=True strips " - click" from zip stem
    prep_cr = client.post(f"/api/takes/{tid}/prepare-download", json={"format": "click", "recipe": True})
    assert prep_cr.status_code == 200
    token_cr = prep_cr.json()["token"]
    for _ in range(50):
        st = client.get(f"/api/downloads/{token_cr}").json()
        if st["state"] != "working":
            break
        time.sleep(0.05)
    assert st["state"] == "done", st
    dl_cr = client.get(f"/api/downloads/{token_cr}/file")
    assert dl_cr.status_code == 200
    assert "Steady Beat.zip" in unquote(dl_cr.headers.get("content-disposition", ""))
    with zipfile.ZipFile(io.BytesIO(dl_cr.content)) as zf:
        names = set(zf.namelist())
        assert "Steady Beat - click.mp3" in names
        assert any(n.endswith(".yeufonic.json") for n in names)

    # POST /api/takes/{id}/daw-bundle with click=true adds the click MP3 inside the DAW zip
    daw_res = client.post(f"/api/takes/{tid}/daw-bundle", data={"click": "true"})
    assert daw_res.status_code == 200
    daw_dl = client.get(daw_res.json()["download_url"])
    assert daw_dl.status_code == 200
    assert daw_dl.headers["content-type"].startswith("application/zip")
    assert "Steady Beat - DAW.zip" in unquote(daw_dl.headers.get("content-disposition", ""))
    with zipfile.ZipFile(io.BytesIO(daw_dl.content)) as zf:
        names = set(zf.namelist())
        assert "Steady Beat.wav" in names
        assert "Steady Beat - click.mp3" in names
        assert "Steady Beat - chart.txt" in names

    # POST /api/takes/{id}/export-mastered?format=mp3&prepare=1&click=1 bundles mastered MP3 + click MP3 into a zip
    master_res = client.post(
        f"/api/takes/{tid}/export-mastered?format=mp3&prepare=1&click=1",
        files={"audio_file": ("master.wav", audio_path.read_bytes(), "audio/wav")},
    )
    assert master_res.status_code == 200
    master_dl = client.get(master_res.json()["download_url"])
    assert master_dl.status_code == 200
    assert master_dl.headers["content-type"].startswith("application/zip")
    with zipfile.ZipFile(io.BytesIO(master_dl.content)) as zf:
        names = set(zf.namelist())
        assert "Steady Beat.mp3" in names
        assert "Steady Beat - click.mp3" in names


def test_ensure_model_uses_hf_primary_and_falls_back_to_upstream(tmp_path, monkeypatch):
    import hashlib
    dest = tmp_path / "models" / "beat_this" / "final0.ckpt"
    monkeypatch.setattr(clicktrack, "model_path", lambda: dest)
    monkeypatch.delenv("BEAT_THIS_URL", raising=False)
    monkeypatch.delenv("HF_ENDPOINT", raising=False)

    urls = clicktrack.model_urls()
    assert urls[0] == "https://huggingface.co/pshields/yeufonic-beat-this/resolve/main/final0.ckpt"
    assert urls[1] == clicktrack.MODEL_UPSTREAM_URL

    payload = b"x" * 1_100_000
    expected_sha = hashlib.sha256(payload).hexdigest()
    monkeypatch.setattr(clicktrack, "MODEL_SHA256", expected_sha)

    tried: list[str] = []

    def fake_download(url, tmp, sha, progress):
        tried.append(url)
        if len(tried) == 1:
            raise OSError("simulated primary failure")
        assert sha == expected_sha
        tmp.write_bytes(payload)

    monkeypatch.setattr(clicktrack, "_download_one", fake_download)

    got = clicktrack.ensure_model()
    assert got == dest
    assert dest.read_bytes() == payload
    assert tried == urls


def test_parse_abc_bpm():
    assert clicktrack.parse_abc_bpm("X:1\nM:2/4\nQ:1/4=66\nK:Eb\n") == 66.0
    assert clicktrack.parse_abc_bpm("X:1\nM:6/8\nQ:3/8=62.5\n") == 62.5
    assert clicktrack.parse_abc_bpm("X:1\nQ:118\n") == 118.0
    assert clicktrack.parse_abc_bpm("X:1\nM:4/4\nK:C\n") is None
    assert clicktrack.parse_abc_bpm("") is None
    assert clicktrack.parse_abc_bpm(None) is None


def test_align_beats_to_hint_folds_double_time_and_doubles_half_time():
    # Double-time detection (132 BPM) on a 66 BPM score folds to even/odd phase matching downbeats
    beats = [round(0.45 + 0.4545 * i, 4) for i in range(16)]
    downbeats_odd = [beats[1], beats[5], beats[9], beats[13]]
    kept, kept_db, bpm = clicktrack.align_beats_to_hint(beats, downbeats_odd, 132.0, 66.0)
    assert bpm == 66.0
    assert kept == beats[1::2]
    assert kept_db == downbeats_odd

    # Half-time detection (66 BPM) on a 132 BPM score subdivides midpoints and preserves downbeats
    slow_beats = [0.5, 1.4, 2.3, 3.2]
    slow_db = [0.5, 2.3]
    doubled, db2, bpm2 = clicktrack.align_beats_to_hint(slow_beats, slow_db, 66.0, 132.0)
    assert bpm2 == 132.0
    assert doubled == [0.5, 0.95, 1.4, 1.85, 2.3, 2.75, 3.2]
    assert db2 == slow_db

    # Same octave or unrelated tempo is left untouched
    same, _, bpm_same = clicktrack.align_beats_to_hint(beats, downbeats_odd, 132.0, 130.0)
    assert same == beats and bpm_same == 132.0
    unrel, _, bpm_unrel = clicktrack.align_beats_to_hint(beats, downbeats_odd, 132.0, 95.0)
    assert unrel == beats and bpm_unrel == 132.0


def test_beats_endpoint_folds_cached_double_time_to_abc_bpm(client):
    import json
    import wave
    from app import config, db
    from conftest import make_take

    tid = make_take(status="done", title="Half Time Waltz")["id"]
    audio_path = config.TAKES_DIR / tid / "half-time-waltz.wav"
    audio_path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(audio_path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(22050)
        wf.writeframes(b"\x00\x00" * (22050 * 4))
    db.execute(
        "UPDATE takes SET audio_path = ?, duration = 10.0, abc = ? WHERE id = ?",
        (str(audio_path), "X:1\nM:2/4\nL:1/16\nQ:1/4=66\nK:Eb\n", tid),
    )

    # Pretend Beat This! detected 132 BPM (double-time) with downbeats every 4 fast beats
    fast_beats = [round(0.5 + 0.4545 * i, 4) for i in range(20)]
    fast_db = [fast_beats[0], fast_beats[4], fast_beats[8], fast_beats[12], fast_beats[16]]
    stamp = clicktrack._audio_stamp(audio_path)
    clicktrack.beats_cache_path(audio_path).write_text(json.dumps({
        "version": clicktrack.CACHE_VERSION,
        "stamp": stamp,
        "bpm": 132.0,
        "beats": fast_beats,
        "downbeats": fast_db,
        "duration": 10.0,
    }), encoding="utf-8")

    res = client.get(f"/api/takes/{tid}/beats")
    assert res.status_code == 200
    body = res.json()
    assert body["bpm"] == 66.0
    assert body["beats"] == fast_beats[0::2]
    assert body["downbeats"] == fast_db



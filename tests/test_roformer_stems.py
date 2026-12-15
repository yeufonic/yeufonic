"""Targeted tests for the RoFormer stem separation engine toggle and promoting
an instruments stem into a karaoke take."""
from __future__ import annotations

import asyncio
import json
import subprocess
import time
from pathlib import Path

import pytest
import torch

from app import clicktrack, config, db, jobs, library, main, roformer, stems


def _write_tone_flac(path: Path, seconds: float = 1.0, freq: float = 440.0) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        [
            "ffmpeg", "-v", "error", "-y",
            "-f", "lavfi", "-i", f"sine=frequency={freq}:duration={seconds}:sample_rate=44100",
            "-ac", "2", "-c:a", "flac", str(path),
        ],
        check=True,
        capture_output=True,
    )
    return path


def test_stems_engine_setting_and_options(client):
    r = client.get("/api/settings")
    assert r.status_code == 200
    spec = {item["key"]: item for item in r.json()["settings"]}
    assert "stems.engine" in spec
    assert spec["stems.engine"]["group"] == "audio"
    assert spec["stems.engine"]["value"] == "demucs"
    values = [opt["value"] for opt in spec["stems.engine"]["options"]]
    assert values == ["demucs", "roformer"]

    opts = client.get("/api/stems/options").json()
    assert opts["engine"] == "demucs"
    assert opts["default_model"] == "htdemucs"
    model_engines = {m["id"]: m["engine"] for m in opts["models"]}
    assert model_engines["htdemucs"] == "demucs"
    assert model_engines["bs_roformer"] == "roformer"
    assert model_engines["roformer_karaoke"] == "roformer"

    # Switching to RoFormer moves the effective default model to bs_roformer.
    r2 = client.put("/api/settings", json={"key": "stems.engine", "value": "roformer"})
    assert r2.status_code == 200
    opts2 = client.get("/api/stems/options").json()
    assert opts2["engine"] == "roformer"
    assert opts2["default_model"] == "bs_roformer"


def test_can_separate_on_engine_checks_roformer_models(client, monkeypatch):
    monkeypatch.setattr(jobs, "gpu_wanted", lambda: True)
    monkeypatch.setattr(jobs.ENGINE, "online", True)
    monkeypatch.setitem(jobs.ENGINE.options, "separate", True)
    monkeypatch.setitem(jobs.ENGINE.options, "separate_models", ["htdemucs", "htdemucs_ft", "htdemucs_6s"])

    assert jobs._can_separate_on_engine("htdemucs") is True
    assert jobs._can_separate_on_engine("bs_roformer") is False
    assert jobs._can_separate_on_engine("roformer_karaoke") is False

    monkeypatch.setitem(
        jobs.ENGINE.options,
        "separate_models",
        ["htdemucs", "htdemucs_ft", "htdemucs_6s", "bs_roformer", "roformer_karaoke"],
    )
    assert jobs._can_separate_on_engine("bs_roformer") is True
    assert jobs._can_separate_on_engine("roformer_karaoke") is True


def test_find_checkpoint_reuses_voice_addon_bs_roformer(tmp_path):
    voice_ckpt = (
        tmp_path
        / "voice"
        / "assets"
        / "pymss"
        / "vocal"
        / "vocal_extraction"
        / roformer.CHECKPOINTS["bs_roformer"]["filename"]
    )
    voice_ckpt.parent.mkdir(parents=True, exist_ok=True)
    voice_ckpt.write_bytes(b"0" * 1_100_000)

    found = roformer.find_checkpoint("bs_roformer", [tmp_path])
    assert found == voice_ckpt


def test_separate_roformer_karaoke_mixes_backing_vocals(tmp_path, monkeypatch):
    src = _write_tone_flac(tmp_path / "song.flac", seconds=0.5)
    dest = tmp_path / "out"

    monkeypatch.setattr(roformer, "ensure_checkpoint", lambda key, *a, **kw: tmp_path / f"{key}.ckpt")

    def fake_sep(wave, rate, key, ckpt_path, device, **kw):
        n = wave.shape[-1]
        if key == "bs_roformer":
            vocals = torch.full((2, n), 0.30, dtype=torch.float32)
            inst = torch.full((2, n), 0.20, dtype=torch.float32)
            return vocals, inst, rate
        # mel_band_karaoke splits vocals (0.30) into lead (0.20) + backing (0.10)
        lead = torch.full((2, n), 0.20, dtype=torch.float32)
        backing = torch.full((2, n), 0.10, dtype=torch.float32)
        return lead, backing, rate

    monkeypatch.setattr(roformer, "separate_target", fake_sep)

    res = asyncio.run(
        stems.separate(src, dest, "roformer_karaoke", ["vocals", "instruments", "backing_vocals"], "flac", work_root=tmp_path)
    )
    assert set(res["stems"]) == {"vocals", "instruments", "backing_vocals"}
    for name in ("vocals", "instruments", "backing_vocals"):
        p = Path(res["stems"][name])
        assert p.is_file() and p.stat().st_size > 100
    # Instruments should be clean_inst (0.20) + backing_vocals (0.10) ~= 0.30
    inst_wave = stems._decode_stereo_f32(Path(res["stems"]["instruments"]), 44100)
    assert abs(float(inst_wave.mean()) - 0.30) < 0.02


def test_promote_instruments_stem_to_karaoke_take_preserves_sync(client, tmp_path):
    take_id = "take00000001"
    take_audio = _write_tone_flac(library.take_audio_path(take_id, "Harbour Song"), seconds=1.5, freq=440.0)
    abc = (
        "X:1\nT:Harbour Song\nM:4/4\nL:1/8\nQ:1/4=120\nK:C\n"
        "% verse\nV: Vocal\nC2 D2 E2 F2|\nw: Lights a-long the\n"
    )
    lyrics = "[Verse]\nLights along the"
    now = time.time()
    db.execute(
        """INSERT INTO takes(id, kind, title, style, lyrics, abc, mode, seed, checkpoint, audio_path, duration, status,
                             space_id, created_at, finished_at)
           VALUES(?, 'song', 'Harbour Song', 'indie folk', ?, ?, 'full', 1, 'test.safetensors', ?, 1.5, 'done', 'default', ?, ?)""",
        (take_id, lyrics, abc, str(take_audio), now, now),
    )

    # Seed a cached beat map beside the original take.
    beats_payload = {
        "version": clicktrack.CACHE_VERSION,
        "stamp": clicktrack._audio_stamp(take_audio),
        "bpm": 120.0,
        "beats": [0.0, 0.5, 1.0],
        "downbeats": [0.0],
        "duration": 1.5,
    }
    clicktrack.beats_cache_path(take_audio).write_text(json.dumps(beats_payload), encoding="utf-8")

    # Seed a finished stem set with vocals + instruments.
    set_id = "set000000001"
    stem_dir = config.STEMS_DIR / f"harbour-song-{set_id}"
    _write_tone_flac(stem_dir / "vocals.flac", seconds=1.5, freq=660.0)
    _write_tone_flac(stem_dir / "instruments.flac", seconds=1.5, freq=220.0)
    db.execute(
        """INSERT INTO stem_sets(id, take_id, title, model, wanted, fmt, status, created_at, folder)
           VALUES(?, ?, 'Harbour Song', 'bs_roformer', 'vocals,instruments', 'flac', 'done', ?, ?)""",
        (set_id, take_id, now, str(stem_dir)),
    )

    resp = client.post(f"/api/stem-sets/{set_id}/karaoke")
    assert resp.status_code == 200
    body = resp.json()
    new_id = body["id"]
    assert "karaoke" in body["title"].lower()

    promoted = db.one("SELECT * FROM takes WHERE id = ?", (new_id,))
    assert promoted is not None
    assert promoted["karaoke"] == "stem"
    assert promoted["lyrics"] == lyrics
    assert promoted["abc"] == abc
    assert promoted["style"] == "indie folk"

    new_audio = Path(promoted["audio_path"])
    assert new_audio.is_file()
    # Beat cache must hit immediately without invoking Beat This! neural inference.
    cached = clicktrack.detect_beats(new_audio)
    assert cached["beats"] == [0.0, 0.5, 1.0]
    assert cached["downbeats"] == [0.0]

    # Karaoke kind filter includes promoted song karaoke take, and Song filter excludes it.
    karaoke_takes = client.get("/api/takes?kinds=karaoke").json()
    karaoke_ids = [t["id"] for t in karaoke_takes]
    song_ids = [t["id"] for t in client.get("/api/takes?kinds=song").json()]
    assert new_id in karaoke_ids
    assert new_id not in song_ids
    assert take_id in song_ids
    assert take_id not in karaoke_ids

    # Guide vocal stem was kept beside the promoted take and is served for the visualiser cue button.
    promoted_item = next(t for t in karaoke_takes if t["id"] == new_id)
    assert promoted_item["has_guide_vocal"] is True
    gv = client.get(f"/api/takes/{new_id}/guide-vocal")
    assert gv.status_code == 200
    assert len(gv.content) > 100

    # Previously promoted takes (before guide-vocal.flac existed) still resolve the parent stem set's vocals.
    (new_audio.parent / "guide-vocal.flac").unlink()
    gv_fallback = client.get(f"/api/takes/{new_id}/guide-vocal")
    assert gv_fallback.status_code == 200
    assert len(gv_fallback.content) > 100
    assert client.get(f"/api/takes/{new_id}").json()["has_guide_vocal"] is True


def test_promote_requires_instruments_stem(client):
    take_id = "take00000002"
    take_audio = _write_tone_flac(library.take_audio_path(take_id, "Drums Only"), seconds=1.0)
    now = time.time()
    db.execute(
        """INSERT INTO takes(id, kind, title, style, lyrics, mode, seed, checkpoint, audio_path, duration, status,
                             space_id, created_at, finished_at)
           VALUES(?, 'song', 'Drums Only', 'rock', '', 'full', 1, 'test.safetensors', ?, 1.0, 'done', 'default', ?, ?)""",
        (take_id, str(take_audio), now, now),
    )
    set_id = "set000000002"
    stem_dir = config.STEMS_DIR / f"drums-only-{set_id}"
    _write_tone_flac(stem_dir / "drums.flac", seconds=1.0)
    db.execute(
        """INSERT INTO stem_sets(id, take_id, title, model, wanted, fmt, status, created_at, folder)
           VALUES(?, ?, 'Drums Only', 'htdemucs', 'drums', 'flac', 'done', ?, ?)""",
        (set_id, take_id, now, str(stem_dir)),
    )
    resp = client.post(f"/api/stem-sets/{set_id}/karaoke")
    assert resp.status_code == 400
    assert "instruments" in resp.json()["detail"].lower()


def test_state_reports_active_stem_extraction_for_progress_pill(client):
    now = time.time()
    set_id = "set000000003"
    db.execute(
        """INSERT INTO stem_sets(id, take_id, title, model, wanted, fmt, status, stage, progress, created_at, folder)
           VALUES(?, 'take-abc', 'Harbour Song', 'bs_roformer', 'vocals,instruments', 'flac', 'running',
                  'Separating (GPU)', 0.42, ?, '/tmp/stems')""",
        (set_id, now),
    )
    jobs.CURRENT_STEMS.clear()
    jobs.CURRENT_STEMS.update({"id": set_id, "kind": "stems", "title": "Harbour Song", "started": now - 5.0})
    try:
        st = client.get("/api/state").json()["stems"]["current"]
        assert st is not None
        assert st["id"] == set_id
        assert st["kind"] == "stems"
        assert st["take_id"] == "take-abc"
        assert st["stage"] == "Separating (GPU)"
        assert abs(st["progress"] - 0.42) < 1e-6
    finally:
        jobs.CURRENT_STEMS.clear()


def test_karaoke_video_mux_endpoint_h264_and_mjpeg(client, tmp_path):
    take_id = "takekv000001"
    take_audio = _write_tone_flac(library.take_audio_path(take_id, "Harbour Karaoke"), seconds=1.0, freq=440.0)
    now = time.time()
    db.execute(
        """INSERT INTO takes(id, kind, title, style, lyrics, abc, mode, seed, checkpoint, audio_path, duration, status,
                             karaoke, space_id, created_at, finished_at)
           VALUES(?, 'cover', 'Harbour Karaoke', 'indie pop', '[Verse]\nHello world', '', 'full', 1,
                  'test.safetensors', ?, 1.0, 'done', 'stem', 'default', ?, ?)""",
        (take_id, str(take_audio), now, now),
    )

    # Generate a tiny real 1-second 320x180 Annex-B H.264 bitstream via ffmpeg.
    raw_h264 = tmp_path / "sample.h264"
    subprocess.run(
        [
            "ffmpeg", "-v", "error", "-y",
            "-f", "lavfi", "-i", "color=c=navy:s=320x180:d=1:r=30",
            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-f", "h264", str(raw_h264),
        ],
        check=True,
        capture_output=True,
    )
    resp = client.post(
        f"/api/takes/{take_id}/karaoke-video?fps=30&codec=h264",
        content=raw_h264.read_bytes(),
        headers={"Content-Type": "application/octet-stream"},
    )
    assert resp.status_code == 200
    assert resp.headers["content-type"] == "video/mp4"
    assert "karaoke.mp4" in resp.headers.get("content-disposition", "")

    out_mp4 = tmp_path / "out.mp4"
    out_mp4.write_bytes(resp.content)
    probe = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,codec_name", "-of", "json", str(out_mp4)],
        check=True,
        capture_output=True,
        text=True,
    )
    streams = {s["codec_type"]: s["codec_name"] for s in json.loads(probe.stdout)["streams"]}
    assert streams.get("video") == "h264"
    assert streams.get("audio") == "aac"

    # Also test multipart upload with mastered WAV audio.
    master_wav = tmp_path / "master.wav"
    subprocess.run(
        [
            "ffmpeg", "-v", "error", "-y",
            "-f", "lavfi", "-i", "sine=frequency=523:duration=1:sample_rate=48000",
            "-ac", "2", "-c:a", "pcm_s24le", str(master_wav),
        ],
        check=True,
        capture_output=True,
    )
    resp2 = client.post(
        f"/api/takes/{take_id}/karaoke-video?fps=30&codec=h264",
        files={
            "video_file": ("video.h264", raw_h264.read_bytes(), "application/octet-stream"),
            "audio_file": ("master.wav", master_wav.read_bytes(), "audio/wav"),
        },
    )
    assert resp2.status_code == 200
    assert resp2.headers["content-type"] == "video/mp4"
    out_mp4_2 = tmp_path / "out_mastered.mp4"
    out_mp4_2.write_bytes(resp2.content)
    probe2 = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,codec_name", "-of", "json", str(out_mp4_2)],
        check=True,
        capture_output=True,
        text=True,
    )
    streams2 = {s["codec_type"]: s["codec_name"] for s in json.loads(probe2.stdout)["streams"]}
    assert streams2.get("video") == "h264"
    assert streams2.get("audio") == "aac"


def test_karaoke_cover_guide_vocal_and_beat_sync(client):
    src_id = "src_cov_0001"
    src_audio = _write_tone_flac(config.SOURCES_DIR / f"{src_id}.flac", seconds=6.0, freq=220.0)
    _write_tone_flac(src_audio.with_suffix(".vocals.flac"), seconds=6.0, freq=440.0)
    now = time.time()
    db.execute(
        """INSERT INTO sources(id, title, filename, stored_path, sha256, created_at, duration)
           VALUES(?, 'Cover Source', 'cover.flac', ?, 'abc123', ?, 6.0)""",
        (src_id, str(src_audio), now),
    )

    take_id = "covkar000001"
    take_audio = _write_tone_flac(library.take_audio_path(take_id, "Cover Source"), seconds=6.0, freq=330.0)
    db.execute(
        """INSERT INTO takes(id, kind, title, style, lyrics, abc, mode, seed, checkpoint, audio_path, duration,
                             status, space_id, source_id, karaoke, created_at, finished_at)
           VALUES(?, 'cover', 'Cover Source', 'rock', 'hello', '', 'full', 1, 'test.safetensors', ?, 6.0,
                  'done', 'default', ?, 'chorus_lift', ?, ?)""",
        (take_id, str(take_audio), src_id, now, now),
    )

    # Seed cached beats on both take and source with a 0.5s intro offset.
    take_beats = [0.5 + 0.5 * i for i in range(9)]
    src_beats = [1.0 + 0.5 * i for i in range(9)]
    clicktrack.beats_cache_path(take_audio).write_text(
        json.dumps({
            "version": clicktrack.CACHE_VERSION,
            "stamp": clicktrack._audio_stamp(take_audio),
            "bpm": 120.0,
            "beats": take_beats,
            "downbeats": take_beats[::4],
            "duration": 6.0,
        }),
        encoding="utf-8",
    )
    clicktrack.beats_cache_path(src_audio).write_text(
        json.dumps({
            "version": clicktrack.CACHE_VERSION,
            "stamp": clicktrack._audio_stamp(src_audio),
            "bpm": 120.0,
            "beats": src_beats,
            "downbeats": src_beats[::4],
            "duration": 6.0,
        }),
        encoding="utf-8",
    )

    got = client.get(f"/api/takes/{take_id}").json()
    assert got["has_guide_vocal"] is True

    gv = client.get(f"/api/takes/{take_id}/guide-vocal")
    assert gv.status_code == 200
    assert len(gv.content) > 100

    sync = client.get(f"/api/takes/{take_id}/guide-vocal/sync").json()
    assert sync["mode"] == "beats"
    assert len(sync["pairs"]) >= 3
    # First beat at take t=0.5 maps to source t=1.0.
    assert [0.5, 1.0] in sync["pairs"]


def test_roformer_stems_gate_requires_explicit_download_approval(client, tmp_path, monkeypatch):
    monkeypatch.setattr(config, "MODELS_DIR", tmp_path / "models")
    monkeypatch.setattr(stems, "installed", lambda: True)
    take_id = "rofgate00001"
    take_audio = _write_tone_flac(library.take_audio_path(take_id, "Harbour Gate"), seconds=1.0, freq=440.0)
    now = time.time()
    db.execute(
        """INSERT INTO takes(id, kind, title, style, lyrics, abc, mode, seed, checkpoint, audio_path, duration, status,
                             space_id, created_at, finished_at)
           VALUES(?, 'song', 'Harbour Gate', 'indie', '', '', 'full', 1, 'test.safetensors', ?, 1.0, 'done', 'default', ?, ?)""",
        (take_id, str(take_audio), now, now),
    )

    opts = client.get("/api/stems/options").json()
    by_id = {m["id"]: m for m in opts["models"]}
    assert by_id["bs_roformer"]["missing_mb"] == 610
    assert by_id["roformer_karaoke"]["missing_mb"] == 610 + 871
    assert by_id["htdemucs"]["missing_mb"] == 0

    # Without download_ok, RoFormer refuses to silently download and returns 409
    r_gate = client.post(f"/api/takes/{take_id}/stems", json={"model": "bs_roformer", "stems": ["vocals", "instruments"]})
    assert r_gate.status_code == 409
    body = r_gate.json()
    assert body["needs_download"] is True
    assert body["size_label"] == "610 MB"

    # Karaoke preset reports both missing models (1.4 GB)
    r_kar = client.post(f"/api/takes/{take_id}/stems", json={"model": "roformer_karaoke", "stems": ["vocals", "instruments"]})
    assert r_kar.status_code == 409
    assert len(r_kar.json()["models"]) == 2

    # With download_ok=True, queuing succeeds
    r_ok = client.post(
        f"/api/takes/{take_id}/stems",
        json={"model": "bs_roformer", "stems": ["vocals", "instruments"], "download_ok": True},
    )
    assert r_ok.status_code == 200
    assert r_ok.json()["status"] == "queued"

    # Demucs never triggers the RoFormer gate
    r_dem = client.post(f"/api/takes/{take_id}/stems", json={"model": "htdemucs", "stems": ["vocals"]})
    assert r_dem.status_code == 200

    # Once checkpoint exists on disk, bs_roformer queues without needing download_ok
    ckpt = tmp_path / "models" / "roformer" / roformer.CHECKPOINTS["bs_roformer"]["filename"]
    ckpt.parent.mkdir(parents=True, exist_ok=True)
    ckpt.write_bytes(b"\0" * 1_100_000)
    r_ready = client.post(f"/api/takes/{take_id}/stems", json={"model": "bs_roformer", "stems": ["vocals"]})
    assert r_ready.status_code == 200

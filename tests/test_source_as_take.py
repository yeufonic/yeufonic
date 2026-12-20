"""Source recording -> Original take in the library (for Mastering Rack, Refine, Stems, Playlists, Artwork)."""
import os
import time
import uuid
from pathlib import Path

from app import config
from app.db import execute
from conftest import make_take, tone

SCORE = "X:1\nT:Origin\nM:4/4\nL:1/8\nQ:1/4=112\nK:C\n% verse\nV:Vocal\nCDEF GABc|\n"


def _make_source(ext: str = ".flac", title: str = "Midnight Tape", abc: str | None = SCORE,
                 lyrics: str | None = "[verse]\nunder neon skies", raw_bytes: bytes | None = None) -> tuple[dict, Path]:
    sid = uuid.uuid4().hex[:12]
    stored = Path(config.SOURCES_DIR) / f"{sid}-track{ext}"
    if raw_bytes is not None:
        stored.parent.mkdir(parents=True, exist_ok=True)
        stored.write_bytes(raw_bytes)
    else:
        tone(stored, seconds=2.0)
    record = {
        "id": sid,
        "title": title,
        "filename": f"{title}{ext}",
        "stored_path": str(stored),
        "engine_file": None,
        "sha256": uuid.uuid4().hex,
        "created_at": time.time(),
        "duration": 2.0,
        "abc": abc,
        "abc_updated_at": time.time() if abc else None,
        "transcribe_state": "done" if abc else "none",
        "lyrics": lyrics,
        "lyrics_state": "done" if lyrics else "none",
        "origin": "upload",
    }
    cols = ", ".join(record.keys())
    vals = ", ".join(f":{k}" for k in record.keys())
    execute(f"INSERT INTO sources({cols}) VALUES({vals})", record)
    return record, stored


def test_flac_source_becomes_original_take_linked_not_copied(client):
    src, stored = _make_source(".flac", title="Midnight Tape")
    r = client.post(f"/api/takes/from-source/{src['id']}")
    assert r.status_code == 200, r.text
    made = r.json()
    assert made["kind"] == "recording"
    assert made["source_id"] == src["id"]
    assert made["title"] == "Midnight Tape"
    assert made["status"] == "done"
    assert made["has_audio"] is True
    assert made["duplicate"] is False
    assert made["abc"] == SCORE
    assert made["lyrics"] == "[verse]\nunder neon skies"
    assert made["ran_to_cap"] is False
    assert made["stopped_early"] is False
    assert made["context_room"] is None

    dest = Path(made["audio_path"])
    assert dest.is_file()
    assert os.stat(dest).st_ino == os.stat(stored).st_ino

    audio_resp = client.get(f"/api/takes/{made['id']}/audio")
    assert audio_resp.status_code == 200
    assert audio_resp.headers["content-type"].startswith("audio/flac")


def test_wav_source_converts_losslessly_to_flac_take(client):
    src, stored = _make_source(".wav", title="Acoustic Demo", abc=None, lyrics=None)
    r = client.post(f"/api/takes/from-source/{src['id']}")
    assert r.status_code == 200, r.text
    made = r.json()
    dest = Path(made["audio_path"])
    assert dest.suffix == ".flac"
    assert dest.is_file()
    assert stored.is_file()
    assert dest.read_bytes()[:4] == b"fLaC"
    assert client.get(f"/api/takes/{made['id']}/audio").status_code == 200


def test_same_source_twice_returns_existing_original_take(client):
    src, _ = _make_source(".flac", title="Echoes")
    first = client.post(f"/api/takes/from-source/{src['id']}").json()
    second = client.post(f"/api/takes/from-source/{src['id']}").json()
    assert second["id"] == first["id"]
    assert second["duplicate"] is True


def test_deleting_original_take_leaves_source_recording_intact(client):
    src, stored = _make_source(".flac", title="Safe Source")
    made = client.post(f"/api/takes/from-source/{src['id']}").json()
    # Move to Trash, then delete permanently
    assert client.delete(f"/api/takes/{made['id']}").status_code == 200
    assert client.delete(f"/api/takes/{made['id']}").status_code == 200
    assert stored.is_file()
    assert stored.stat().st_size > 0
    # Re-adding after deleting creates a fresh take
    readded = client.post(f"/api/takes/from-source/{src['id']}").json()
    assert readded["id"] != made["id"]
    assert readded["duplicate"] is False


def test_original_take_supports_mastering_fx_and_reuses_source_stems(client):
    src, _ = _make_source(".flac", title="Vocal Track")
    made = client.post(f"/api/takes/from-source/{src['id']}").json()
    take_id = made["id"]

    # Mastering Rack FX chain round-trip
    fx_payload = {"masterBypass": False, "eq": {"enabled": True, "lowGain": 2.5}}
    assert client.put(f"/api/takes/{take_id}/fx", json=fx_payload).status_code == 200
    assert client.get(f"/api/takes/{take_id}/fx").json()["eq"]["lowGain"] == 2.5

    # Without stems, vocal channel strip reports separable
    vp_before = client.get(f"/api/takes/{take_id}/vocal-parts").json()
    assert vp_before["available"] is False
    assert vp_before["can_separate"] is True

    # Add a completed stem set on the source recording; the Original take reuses it immediately
    stem_id = uuid.uuid4().hex[:12]
    stem_dir = Path(config.STEMS_DIR) / f"src-{stem_id}"
    tone(stem_dir / "vocals.flac", seconds=1.0)
    tone(stem_dir / "instruments.flac", seconds=1.0)
    execute(
        """INSERT INTO stem_sets(id, source_id, take_id, title, status, wanted, model, fmt, folder, created_at)
           VALUES(?, ?, NULL, ?, 'done', 'vocals,instruments', 'roformer_karaoke', 'flac', ?, ?)""",
        (stem_id, src["id"], src["title"], str(stem_dir), time.time()),
    )

    vp_after = client.get(f"/api/takes/{take_id}/vocal-parts").json()
    assert vp_after["available"] is True
    assert vp_after["source"] == "stems"
    assert f"/api/stem-sets/{stem_id}/vocals.flac" == vp_after["vocal_url"]
    assert vp_after["backing_urls"] == [f"/api/stem-sets/{stem_id}/instruments.flac"]
    assert client.get(f"/api/takes/{take_id}").json()["vocal_parts_ready"] is True


def test_filter_takes_by_recording_kind(client):
    make_take(title="Prompt Song", kind="song")
    make_take(title="Cover Song", kind="cover")
    src, _ = _make_source(".flac", title="Original Track")
    orig = client.post(f"/api/takes/from-source/{src['id']}").json()

    only_orig = client.get("/api/takes?kinds=recording").json()
    assert [t["id"] for t in only_orig] == [orig["id"]]

    only_song = client.get("/api/takes?kinds=song").json()
    assert all(t["kind"] == "song" for t in only_song)
    assert orig["id"] not in [t["id"] for t in only_song]


def test_original_take_refuses_ai_generation_endpoints(client):
    src, _ = _make_source(".flac", title="Do Not Overwrite")
    orig = client.post(f"/api/takes/from-source/{src['id']}").json()
    tid = orig["id"]

    assert client.post(f"/api/takes/{tid}/render", json={}).status_code == 400
    assert client.post(f"/api/takes/{tid}/replan", json={}).status_code == 400
    assert client.post(f"/api/takes/{tid}/revoice").status_code == 400
    assert client.post(f"/api/takes/{tid}/variations", json={"interpretations": ["tight"]}).status_code == 400
    assert client.post(f"/api/takes/{tid}/tries", json={"count": 2}).status_code == 400
    assert client.post(f"/api/takes/{tid}/words", json={"lyrics": "[verse]\nnew"}).status_code == 400
    assert client.post(f"/api/takes/{tid}/rearrange", json={"abc": SCORE}).status_code == 400
    assert client.post(f"/api/takes/{tid}/instrumental", json={}).status_code == 400


def test_source_from_original_take_returns_existing_source(client):
    src, _ = _make_source(".flac", title="Roundtrip")
    orig = client.post(f"/api/takes/from-source/{src['id']}").json()
    back = client.post(f"/api/sources/from-take/{orig['id']}")
    assert back.status_code == 200, back.text
    assert back.json()["id"] == src["id"]
    assert back.json()["duplicate"] is True


def test_midi_source_without_soundfont_is_refused_cleanly(client, monkeypatch):
    from app import soundfonts
    monkeypatch.setattr(soundfonts, "get_active_sf2", lambda: None)
    src, _ = _make_source(".mid", title="Piano Sketch", raw_bytes=b"MThd\x00\x00\x00\x06\x00\x00\x00\x01\x00\x60")
    r = client.post(f"/api/takes/from-source/{src['id']}")
    assert r.status_code == 400
    takes_dir = Path(config.TAKES_DIR)
    assert not takes_dir.exists() or not list(takes_dir.iterdir())

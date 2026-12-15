"""Tests for CTC forced lyric alignment (MMS_FA), sidecar caching, API endpoints,
and integration with heard-words and stem-to-karaoke promotion."""
from __future__ import annotations

import json
import subprocess
import time
from pathlib import Path

import numpy as np

from app import config, db, forced_align, jobs, library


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


def test_romanize_word_handles_multilingual_scripts():
    assert forced_align.romanize_word("Café") == "cafe"
    assert forced_align.romanize_word("Straße") == "strasse"
    assert forced_align.romanize_word("cœur") == "coeur"
    assert forced_align.romanize_word("Don't") == "don't"
    # Russian Cyrillic
    assert forced_align.romanize_word("привет") == "privet"
    # Korean Hangul
    assert forced_align.romanize_word("사랑") == "sarang"
    # Japanese Hiragana & Katakana
    assert forced_align.romanize_word("さくら") == "sakura"
    assert forced_align.romanize_word("カラオケ") == "karaoke"
    # Arabic
    assert forced_align.romanize_word("سلام") == "slam"


def test_romanize_word_uses_uroman_for_mandarin_and_other_scripts():
    if forced_align._get_uroman() is None:
        return
    # Mandarin Han characters
    assert forced_align.romanize_word("月") == "yue"
    assert forced_align.romanize_word("亮") == "liang"
    # Universal non-ASCII fallback (e.g. Hindi Devanagari, Greek)
    assert forced_align.romanize_word("नमस्ते")
    assert forced_align.romanize_word("Ελλάδα")


def test_phased_viterbi_locks_words_across_instrumental_break():
    # Minimal MMS_FA-style dictionary: blank=0, a..z=1..26
    dictionary = {"-": 0}
    for i, ch in enumerate("abcdefghijklmnopqrstuvwxyz", start=1):
        dictionary[ch] = i
    dictionary["'"] = 27
    dictionary["*"] = 28

    # 300 frames at 0.02 s/frame = 6.0 s total
    # Line 1 ("go now") at frames 25..45 (0.50s..0.90s)
    # Long silent instrumental break at frames 46..219 (0.92s..4.38s)
    # Line 2 ("by sea") at frames 220..240 (4.40s..4.80s)
    T, V = 300, 29
    em = np.full((T, V), -8.0, dtype=np.float32)
    em[:, 0] = -0.05  # strong blank everywhere by default

    def paint_word(word: str, start_f: int, step: int = 3) -> None:
        for idx, ch in enumerate(word):
            f0 = start_f + idx * step
            em[f0 : f0 + step, 0] = -6.0
            em[f0 : f0 + step, dictionary[ch]] = -0.05

    paint_word("go", 25, step=3)
    paint_word("now", 34, step=3)
    paint_word("by", 220, step=3)
    paint_word("sea", 229, step=3)

    lyrics = "[Verse]\nGo now\n\n[Chorus]\nBy sea\n"
    result = forced_align.align_emissions_to_lyrics(em, 0.02, lyrics, dictionary)

    lines = result["lines"]
    assert len(lines) == 2
    assert lines[0]["section"] == "Verse"
    assert lines[0]["text"] == "Go now"
    assert 0.45 <= lines[0]["start"] <= 0.56
    assert 0.80 <= lines[0]["end"] <= 0.96
    # Line 1 must NOT stretch into the instrumental gap
    assert lines[0]["end"] < 1.10

    assert lines[1]["section"] == "Chorus"
    assert lines[1]["text"] == "By sea"
    assert 4.35 <= lines[1]["start"] <= 4.46
    assert 4.70 <= lines[1]["end"] <= 4.86

    # Heard-words export produces [[start, end, word], ...]
    hw = forced_align.sync_to_heard_words(result)
    assert [w[2] for w in hw] == ["Go", "now", "By", "sea"]
    assert all(w[1] > w[0] for w in hw)


def test_condition_emissions_penalizes_flat_entropy_and_silent_frames():
    T, V = 100, 10
    # 70 normal frames (mean letter = -8.0), 30 flat-entropy frames (mean letter = -6.0)
    em = np.full((T, V), -8.0, dtype=np.float32)
    em[:, 0] = -0.05
    em[70:, 1:] = -6.0
    # Audio: loud for first 50 frames, silent for last 50 frames
    wav = np.zeros(T * 320, dtype=np.float32)
    wav[: 50 * 320] = 0.5

    out = forced_align.condition_emissions(em, wav, sample_rate=16000, blank=0)
    # Loud normal frames keep their exact letter scores
    assert np.allclose(out[:45, 1:], -8.0, atol=1e-4)
    # Silent normal frames get the -2.5 silence gate
    assert np.allclose(out[55:68, 1:], -10.5, atol=1e-4)
    # Silent flat-entropy frames get BOTH entropy neutralization (-2.0) and silence gate (-2.5)
    assert np.allclose(out[75:, 1:], -10.5, atol=1e-4)
    # Blank channel is untouched
    assert np.allclose(out[:, 0], -0.05, atol=1e-6)
    # Engine job timeout is registered for GPU alignment
    assert "align" in config.TIMEOUTS and config.TIMEOUTS["align"] >= 600


def test_silent_mask_prevents_word_stretching_across_silent_gap():
    dictionary = {"-": 0}
    for i, ch in enumerate("abcdefghijklmnopqrstuvwxyz", start=1):
        dictionary[ch] = i
    # 200 frames: "go" at frames 10..16, silent gap frames 20..120,
    # "now" has a slightly better emission at frame 130..136 than at frame 17..20,
    # while "now" also appears at frames 16..19 right next to "go" before the silent gap.
    T, V = 200, 27
    em = np.full((T, V), -8.0, dtype=np.float32)
    em[:, 0] = -0.05
    # Paint "go" at 10..14
    em[10:12, dictionary["g"]] = -0.1; em[10:12, 0] = -5.0
    em[12:14, dictionary["o"]] = -0.1; em[12:14, 0] = -5.0
    # Paint "now" near "go" at 15..18 (moderate score -1.5) AND far across silent gap at 140..143 (slightly higher -0.5)
    for f, ch in zip((15, 16, 17), "now"):
        em[f, dictionary[ch]] = -1.5
    for f, ch in zip((140, 141, 142), "now"):
        em[f, dictionary[ch]] = -0.5
    silent = np.zeros(T, dtype=bool)
    silent[20:135] = True

    res = forced_align.align_emissions_to_lyrics(em, 0.02, "[Verse]\nGo now\n", dictionary, silent_mask=silent)
    ln = res["lines"][0]
    # Because frames 20..135 are silent, "Go now" stays together before the silent gap instead of stretching 2.6s across it
    assert ln["end"] < 0.60


def test_sync_cache_invalidation_copy_and_beat_remapping(tmp_path):
    src = _write_tone_flac(tmp_path / "source.flac", seconds=0.5, freq=440.0)
    dst = _write_tone_flac(tmp_path / "karaoke.flac", seconds=0.5, freq=520.0)
    lyrics = "[Verse]\nLantern glows\n"
    sample = {
        "engine": "mms_fa",
        "lines": [
            {
                "section": "Verse",
                "text": "Lantern glows",
                "start": 2.0,
                "end": 4.0,
                "words": [["Lantern", 2.0, 2.9], ["glows", 3.1, 4.0]],
            }
        ],
        "words": [[2.0, 2.9, "Lantern"], [3.1, 4.0, "glows"]],
    }

    forced_align.save_sync(src, lyrics, sample)
    loaded = forced_align.load_sync(src, lyrics)
    assert loaded is not None
    assert loaded["lines"][0]["start"] == 2.0

    # Changing lyrics invalidates cache
    assert forced_align.load_sync(src, "[Verse]\nDifferent words\n") is None

    # Copying to another sample-aligned file updates its stamp and hits immediately
    assert forced_align.copy_sync_cache(src, dst) is True
    loaded_dst = forced_align.load_sync(dst, lyrics)
    assert loaded_dst is not None
    assert loaded_dst["lines"][0]["text"] == "Lantern glows"

    # Beat-pair remapping shifts source times onto take times (2x slower take: take_t = source_t * 1.5 + 1.0)
    pairs = [[1.0, 0.0], [7.0, 4.0], [13.0, 8.0]]
    mapped = forced_align.map_sync_with_pairs(loaded, pairs)
    assert mapped["lines"][0]["start"] == 4.0
    assert mapped["lines"][0]["end"] == 7.0
    assert mapped["words"][0][0] == 4.0


def test_sync_lyrics_endpoints_and_heard_words_integration(client, tmp_path, monkeypatch):
    take_id = "sync00000001"
    take_audio = _write_tone_flac(library.take_audio_path(take_id, "Harbour Light"), seconds=1.0, freq=440.0)
    vocal_audio = _write_tone_flac(take_audio.parent / "harmony" / "vocal.flac", seconds=1.0, freq=660.0)
    st = take_audio.stat()
    (take_audio.parent / "harmony" / "source.json").write_text(
        json.dumps({"size": st.st_size, "mtime": int(st.st_mtime), "from": jobs.HARMONY_STEM_MODEL}),
        encoding="utf-8",
    )
    lyrics = "[Verse]\nHarbour light shines bright\n"
    abc = "X:1\nT:Harbour Light\nM:4/4\nL:1/8\nQ:1/4=120\nK:C\n% verse\nV: Vocal\nC2 D2 E2 F2|\n"
    now = time.time()
    db.execute(
        """INSERT INTO takes(id, kind, title, style, lyrics, abc, mode, seed, checkpoint, audio_path, duration, status,
                             space_id, created_at, finished_at)
           VALUES(?, 'song', 'Harbour Light', 'folk', ?, ?, 'full', 1, 'test.safetensors', ?, 1.0, 'done', 'default', ?, ?)""",
        (take_id, lyrics, abc, str(take_audio), now, now),
    )

    # Initial GET reports can_sync=True, has=False, and model_ready=False when model.pt is not installed
    monkeypatch.setattr(config, "MODELS_DIR", tmp_path / "models")
    r0 = client.get(f"/api/takes/{take_id}/sync-lyrics")
    assert r0.status_code == 200
    d0 = r0.json()
    assert d0["has"] is False
    assert d0["can_sync"] is True
    assert d0["running"] is False
    assert d0["model_ready"] is False
    assert d0["model_size"] == "1.2 GB"

    # Mock jobs.align_lyrics so POST runs synchronously fast without loading model weights
    seen = {}

    async def fake_align(vocal_path, lyrics_text, on_progress=None, stop_event=None):
        seen["vocal"] = Path(vocal_path)
        if on_progress:
            on_progress(0.5, "Aligning lyrics to vocal")
        return {
            "version": forced_align.SYNC_VERSION,
            "engine": "mms_fa",
            "lines": [
                {
                    "section": "Verse",
                    "text": "Harbour light shines bright",
                    "start": 0.10,
                    "end": 0.90,
                    "words": [
                        ["Harbour", 0.10, 0.30],
                        ["light", 0.32, 0.50],
                        ["shines", 0.52, 0.70],
                        ["bright", 0.72, 0.90],
                    ],
                }
            ],
            "words": [
                [0.10, 0.30, "Harbour"],
                [0.32, 0.50, "light"],
                [0.52, 0.70, "shines"],
                [0.72, 0.90, "bright"],
            ],
        }

    monkeypatch.setattr(jobs, "align_lyrics", fake_align)

    # POST without download_ok refuses to silently download 1.2 GB and returns 409 with needs_download=True
    r_gate = client.post(f"/api/takes/{take_id}/sync-lyrics")
    assert r_gate.status_code == 409
    gate_body = r_gate.json()
    assert gate_body["needs_download"] is True
    assert gate_body["size_label"] == "1.2 GB"

    # Once user explicitly approves download_ok=1, POST starts alignment cleanly
    r1 = client.post(f"/api/takes/{take_id}/sync-lyrics?download_ok=1")
    assert r1.status_code == 202
    assert r1.json()["running"] is True

    # Poll until completed
    final = None
    last_poll = None
    for _ in range(40):
        poll = client.get(f"/api/takes/{take_id}/sync-lyrics").json()
        last_poll = poll
        assert not poll.get("error"), f"sync failed: {poll.get('error')}"
        if poll.get("has"):
            final = poll
            break
        time.sleep(0.05)

    assert final is not None, f"sync did not finish; last_poll={last_poll}, seen={seen}, state={jobs.CURRENT_SYNC.get(take_id)}"
    assert seen["vocal"] == vocal_audio
    assert final["lines"][0]["text"] == "Harbour light shines bright"
    assert forced_align.sync_cache_path(take_audio).is_file()

    # Subsequent POST without force returns 200 immediately from cache
    r2 = client.post(f"/api/takes/{take_id}/sync-lyrics")
    assert r2.status_code == 200
    assert r2.json()["has"] is True

    # GET /api/takes/{id}/heard-words prefers the forced-aligned .sync.json words
    hw = client.get(f"/api/takes/{take_id}/heard-words")
    assert hw.status_code == 200
    hw_data = hw.json()
    assert hw_data["source"] == "forced_align"
    assert [w[2] for w in hw_data["words"]] == ["Harbour", "light", "shines", "bright"]

    # /api/state exposes sync_current for the header progress pill while running
    jobs.CURRENT_SYNC[take_id] = {
        "take_id": take_id,
        "title": "Harbour Light",
        "stage": "Aligning lyrics to vocal",
        "progress": 0.42,
        "started_at": time.time() - 5.0,
        "done": False,
    }
    try:
        st_running = client.get("/api/state").json()
        assert st_running["sync_current"] is not None
        assert st_running["sync_current"]["take_id"] == take_id
        assert st_running["sync_current"]["title"] == "Harbour Light"
        assert st_running["sync_current"]["progress"] == 0.42
    finally:
        jobs.CURRENT_SYNC.pop(take_id, None)
    st_idle = client.get("/api/state").json()
    assert st_idle["sync_current"] is None


def test_promote_stem_to_karaoke_copies_sync_cache(client, tmp_path):
    take_id = "sync00000002"
    take_audio = _write_tone_flac(library.take_audio_path(take_id, "Sea Glass"), seconds=1.0, freq=440.0)
    lyrics = "[Verse]\nSea glass on the shore\n"
    now = time.time()
    db.execute(
        """INSERT INTO takes(id, kind, title, style, lyrics, abc, mode, seed, checkpoint, audio_path, duration, status,
                             space_id, created_at, finished_at)
           VALUES(?, 'song', 'Sea Glass', 'folk', ?, '', 'full', 1, 'test.safetensors', ?, 1.0, 'done', 'default', ?, ?)""",
        (take_id, lyrics, str(take_audio), now, now),
    )

    forced_align.save_sync(
        take_audio,
        lyrics,
        {
            "engine": "mms_fa",
            "lines": [
                {
                    "section": "Verse",
                    "text": "Sea glass on the shore",
                    "start": 0.15,
                    "end": 0.85,
                    "words": [["Sea", 0.15, 0.30], ["glass", 0.32, 0.48], ["on", 0.50, 0.58], ["the", 0.60, 0.68], ["shore", 0.70, 0.85]],
                }
            ],
            "words": [[0.15, 0.30, "Sea"], [0.32, 0.48, "glass"], [0.50, 0.58, "on"], [0.60, 0.68, "the"], [0.70, 0.85, "shore"]],
        },
    )

    set_id = "stemset00002"
    stem_dir = config.STEMS_DIR / f"sea-glass-{set_id}"
    _write_tone_flac(stem_dir / "instruments.flac", seconds=1.0, freq=330.0)
    _write_tone_flac(stem_dir / "vocals.flac", seconds=1.0, freq=660.0)
    db.execute(
        """INSERT INTO stem_sets(id, take_id, title, model, wanted, fmt, status, created_at, folder)
           VALUES(?, ?, 'Sea Glass', 'bs_roformer', 'vocals,instruments', 'flac', 'done', ?, ?)""",
        (set_id, take_id, now, str(stem_dir)),
    )

    resp = client.post(f"/api/stem-sets/{set_id}/karaoke")
    assert resp.status_code == 200
    promoted_id = resp.json()["id"]

    # The promoted karaoke take inherits the forced-aligned .sync.json cache directly
    sync_resp = client.get(f"/api/takes/{promoted_id}/sync-lyrics")
    assert sync_resp.status_code == 200
    sync_data = sync_resp.json()
    assert sync_data["has"] is True
    assert sync_data["lines"][0]["text"] == "Sea glass on the shore"
    assert sync_data["lines"][0]["start"] == 0.15

    # Saving that promoted karaoke take as a recording ("Use as a recording") and making a karaoke cover
    # from it still resolves the parent take's guide vocal so Guide Vocal and Sync to audio stay available.
    src_resp = client.post(f"/api/sources/from-take/{promoted_id}")
    assert src_resp.status_code == 200
    src_id = src_resp.json()["id"]

    cover_id = "sync00000003"
    cover_audio = _write_tone_flac(library.take_audio_path(cover_id, "Sea Glass Remixed"), seconds=1.0, freq=390.0)
    db.execute(
        """INSERT INTO takes(id, kind, title, style, lyrics, abc, mode, seed, checkpoint, audio_path, duration, status,
                             space_id, source_id, karaoke, created_at, finished_at)
           VALUES(?, 'cover', 'Sea Glass Remixed', 'synthwave', ?, '', 'full', 2, 'test.safetensors', ?, 1.0, 'done',
                  'default', ?, 'chorus_lift', ?, ?)""",
        (cover_id, lyrics, str(cover_audio), src_id, now, now),
    )
    cover_sync = client.get(f"/api/takes/{cover_id}/sync-lyrics")
    assert cover_sync.status_code == 200
    assert cover_sync.json()["can_sync"] is True
    cover_take = client.get(f"/api/takes/{cover_id}").json()
    assert cover_take["has_guide_vocal"] is True


def test_cover_audio_bar_alignment_handles_shorter_intro_and_extra_hold():
    from app import aligner

    # Synthetic 40-bar source: repeating 4-bar verse chord loop (bars 0..23), distinct bridge (24..31), outro (32..39).
    rng = np.random.default_rng(7)
    chords = np.eye(12, dtype=np.float32)
    src_ch = np.zeros((40, 12), dtype=np.float32)
    src_bd = np.zeros((40, 6), dtype=np.float32)
    for b in range(24):
        src_ch[b] = chords[[0, 5, 5, 7][b % 4]]
        src_bd[b] = -0.8 if b < 8 else 0.4
    for b in range(24, 32):
        src_ch[b] = chords[[3, 8, 10, 1][b % 4]]
        src_bd[b] = 0.7
    for b in range(32, 40):
        src_ch[b] = chords[[2, 9, 4, 11][b % 4]]
        src_bd[b] = 0.2

    # Cover drops 4 bars from the intro (starts at src bar 4) and holds 2 extra bridge bars before the outro.
    cov_ch = np.vstack([src_ch[4:32], src_ch[30:32], src_ch[32:40]])
    cov_bd = np.vstack([src_bd[4:32], src_bd[30:32], src_bd[32:40]])
    # Slight timbral noise so test is realistic
    cov_ch = np.clip(cov_ch + rng.normal(0.0, 0.03, cov_ch.shape).astype(np.float32), 0.0, None)
    cov_ch /= np.maximum(np.linalg.norm(cov_ch, axis=1, keepdims=True), 1e-6)

    # Aligned source vs itself stays at shift 0
    plats_same, gain_same = aligner.solve_audio_bar_plateaus(src_ch, src_bd, src_ch, src_bd)
    assert plats_same == [[0, 39, 0]]
    assert gain_same <= 0.01

    # Cover detects -4 shift across intro/verse/bridge and -2 shift across outro
    plats, gain = aligner.solve_audio_bar_plateaus(cov_ch, cov_bd, src_ch, src_bd)
    assert gain >= 3.0
    assert plats[0][2] == -4
    assert plats[-1][2] == -2

    # Built pairs are strictly monotone in both take_t and source_t, and shift Verse 1 earlier by 4 bars (8.0s at 2s/bar)
    take_beats = [i * 0.5 for i in range(len(cov_ch) * 4 + 1)]
    src_beats = [i * 0.5 for i in range(len(src_ch) * 4 + 1)]
    pairs = aligner.build_beat_sync_pairs(take_beats, src_beats, plateaus=plats, beats_per_bar=4)
    assert len(pairs) >= 10
    assert all(pairs[i][0] < pairs[i + 1][0] and pairs[i][1] < pairs[i + 1][1] for i in range(len(pairs) - 1))

    src_sync = {
        "engine": "mms_fa",
        "lines": [
            {"section": "Verse", "text": "Early dawn", "start": 20.0, "end": 22.0, "words": [["Early", 20.0, 21.0], ["dawn", 21.0, 22.0]]},
            {"section": "Outro", "text": "Fade away", "start": 68.0, "end": 70.0, "words": [["Fade", 68.0, 69.0], ["away", 69.0, 70.0]]},
        ],
        "words": [[20.0, 21.0, "Early"], [21.0, 22.0, "dawn"], [68.0, 69.0, "Fade"], [69.0, 70.0, "away"]],
    }
    mapped = forced_align.map_sync_with_pairs(src_sync, pairs)
    assert mapped["cover_aligned"] is True
    assert abs(mapped["lines"][0]["start"] - 12.0) < 0.05
    assert abs(mapped["lines"][1]["start"] - 64.0) < 0.05


def test_load_sync_invalidates_unaligned_legacy_cover_beats_cache(tmp_path):
    audio = _write_tone_flac(tmp_path / "cover.flac", seconds=1.0, freq=440.0)
    lyrics = "[Verse]\nSilver harbour\n"
    sample_lines = [{"section": "Verse", "text": "Silver harbour", "start": 0.1, "end": 0.8, "words": [["Silver", 0.1, 0.4], ["harbour", 0.45, 0.8]]}]
    # Legacy +beats cache without cover_aligned flag is invalidated
    forced_align.save_sync(audio, lyrics, {"engine": "mms_fa+beats", "lines": sample_lines, "words": [[0.1, 0.4, "Silver"], [0.45, 0.8, "harbour"]]})
    assert forced_align.load_sync(audio, lyrics) is None
    # Cover-aligned +beats cache loads cleanly
    forced_align.save_sync(audio, lyrics, {"engine": "mms_fa+beats", "cover_aligned": True, "lines": sample_lines, "words": [[0.1, 0.4, "Silver"], [0.45, 0.8, "harbour"]]})
    loaded = forced_align.load_sync(audio, lyrics)
    assert loaded is not None and loaded["cover_aligned"] is True
    # Normal direct mms_fa cache continues to load cleanly
    forced_align.save_sync(audio, lyrics, {"engine": "mms_fa", "lines": sample_lines, "words": [[0.1, 0.4, "Silver"], [0.45, 0.8, "harbour"]]})
    assert forced_align.load_sync(audio, lyrics) is not None


def test_karaoke_cover_separates_source_vocal_on_demand_for_sync_and_guide(client, tmp_path, monkeypatch):
    from app import clicktrack

    monkeypatch.setattr(
        clicktrack,
        "detect_beats",
        lambda path, *a, **k: {
            "beats": [i * 0.5 for i in range(12)],
            "downbeats": [0.0, 2.0, 4.0],
            "bpm": 120.0,
            "duration": 6.0,
        },
    )
    sep_calls = []

    async def fake_separate(src, dest_dir, model, wanted, fmt, on_progress=None, work_root=None):
        sep_calls.append(Path(src))
        if on_progress:
            on_progress(0.5, "Separating vocal")
        _write_tone_flac(Path(dest_dir) / "vocals.flac", seconds=1.0, freq=520.0)
        return {"stems": {"vocals": str(Path(dest_dir) / "vocals.flac")}}

    async def fake_align(vocal_path, lyrics_text, on_progress=None, stop_event=None):
        return {
            "version": forced_align.SYNC_VERSION,
            "engine": "mms_fa",
            "lines": [
                {
                    "section": "Verse",
                    "text": "Golden harbour lights",
                    "start": 1.0,
                    "end": 2.0,
                    "words": [["Golden", 1.0, 1.3], ["harbour", 1.35, 1.65], ["lights", 1.7, 2.0]],
                }
            ],
            "words": [[1.0, 1.3, "Golden"], [1.35, 1.65, "harbour"], [1.7, 2.0, "lights"]],
        }

    monkeypatch.setattr(jobs, "separate_stems", fake_separate)
    monkeypatch.setattr(jobs, "align_lyrics", fake_align)

    lyrics = "[Verse]\nGolden harbour lights\n"
    now = time.time()

    # 1. Sung cover take with NO separated stems -> "Use as a recording" -> karaoke cover.
    parent_id = "parent000001"
    parent_audio = _write_tone_flac(library.take_audio_path(parent_id, "Golden Harbour"), seconds=2.0, freq=440.0)
    db.execute(
        """INSERT INTO takes(id, kind, title, style, lyrics, abc, mode, seed, checkpoint, audio_path, duration, status,
                             space_id, created_at, finished_at)
           VALUES(?, 'cover', 'Golden Harbour', 'indie', ?, '', 'full', 1, 'test.safetensors', ?, 2.0, 'done', 'default', ?, ?)""",
        (parent_id, lyrics, str(parent_audio), now, now),
    )
    src_resp = client.post(f"/api/sources/from-take/{parent_id}")
    assert src_resp.status_code == 200
    src_id = src_resp.json()["id"]
    src_path = Path(db.one("SELECT stored_path FROM sources WHERE id = ?", (src_id,))["stored_path"])

    cover_id = "kcover000001"
    cover_audio = _write_tone_flac(library.take_audio_path(cover_id, "Golden Harbour Karaoke"), seconds=2.0, freq=390.0)
    db.execute(
        """INSERT INTO takes(id, kind, title, style, lyrics, abc, mode, seed, checkpoint, audio_path, duration, status,
                             space_id, source_id, karaoke, created_at, finished_at)
           VALUES(?, 'cover', 'Golden Harbour Karaoke', 'indie', ?, '', 'full', 2, 'test.safetensors', ?, 2.0, 'done',
                  'default', ?, 'chorus_lift', ?, ?)""",
        (cover_id, lyrics, str(cover_audio), src_id, now, now),
    )

    # Before separation: Sync to audio & Guide vocal are both available, with guide_vocal_ready=False
    take_meta = client.get(f"/api/takes/{cover_id}").json()
    assert take_meta["has_guide_vocal"] is True
    assert take_meta["guide_vocal_ready"] is False
    listed = {t["id"]: t for t in client.get("/api/takes").json()}
    assert listed[cover_id]["has_guide_vocal"] is True
    assert listed[cover_id]["guide_vocal_ready"] is False

    sync_info = client.get(f"/api/takes/{cover_id}/sync-lyrics").json()
    assert sync_info["can_sync"] is True
    assert sync_info["has_guide_vocal"] is True
    assert sync_info["guide_vocal_ready"] is False

    # Starting Sync to audio separates <source>.vocals.flac on demand and syncs the cover
    r_post = client.post(f"/api/takes/{cover_id}/sync-lyrics?download_ok=1")
    assert r_post.status_code == 202
    done = None
    for _ in range(40):
        poll = client.get(f"/api/takes/{cover_id}/sync-lyrics").json()
        assert not poll.get("error"), f"sync failed: {poll.get('error')}"
        if poll.get("has"):
            done = poll
            break
        time.sleep(0.05)
    assert done is not None
    assert done["guide_vocal_ready"] is True
    assert library.vocal_path(src_path).is_file()
    assert len(sep_calls) == 1
    assert client.get(f"/api/takes/{cover_id}/guide-vocal").status_code == 200

    # 2. Separate un-extracted audio source prepared directly via POST /guide-vocal/prepare
    raw_src = tmp_path / "external.flac"
    _write_tone_flac(raw_src, seconds=2.0, freq=330.0)
    db.execute(
        """INSERT INTO sources(id, title, filename, stored_path, sha256, created_at, instrument)
           VALUES('rawsrc0001', 'External', 'external.flac', ?, 'extsha', ?, 0)""",
        (str(raw_src), now),
    )
    cover2_id = "kcover000002"
    cover2_audio = _write_tone_flac(library.take_audio_path(cover2_id, "External Karaoke"), seconds=2.0, freq=350.0)
    db.execute(
        """INSERT INTO takes(id, kind, title, style, lyrics, abc, mode, seed, checkpoint, audio_path, duration, status,
                             space_id, source_id, karaoke, created_at, finished_at)
           VALUES(?, 'cover', 'External Karaoke', 'indie', ?, '', 'full', 3, 'test.safetensors', ?, 2.0, 'done',
                  'default', 'rawsrc0001', 'chorus_lift', ?, ?)""",
        (cover2_id, lyrics, str(cover2_audio), now, now),
    )
    assert client.get(f"/api/takes/{cover2_id}").json()["guide_vocal_ready"] is False
    prep = client.post(f"/api/takes/{cover2_id}/guide-vocal/prepare")
    assert prep.status_code in (200, 202)
    ready = False
    for _ in range(40):
        pst = client.get(f"/api/takes/{cover2_id}/guide-vocal/prepare").json()
        assert not pst.get("error"), f"prepare failed: {pst.get('error')}"
        if pst.get("ready"):
            ready = True
            break
        time.sleep(0.05)
    assert ready is True
    assert library.vocal_path(raw_src).is_file()
    assert client.get(f"/api/takes/{cover2_id}").json()["guide_vocal_ready"] is True
    assert client.get(f"/api/takes/{cover2_id}/guide-vocal").status_code == 200

    # 3. Instrumental / MIDI sources must NOT falsely expose Guide vocal or Sync to audio
    inst_src = tmp_path / "inst.flac"
    _write_tone_flac(inst_src, seconds=1.0, freq=220.0)
    db.execute(
        """INSERT INTO sources(id, title, filename, stored_path, sha256, created_at, instrument)
           VALUES('instsrc001', 'Piano', 'inst.flac', ?, 'instsha', ?, 1)""",
        (str(inst_src), now),
    )
    inst_cover_id = "kcover000003"
    inst_cover_audio = _write_tone_flac(library.take_audio_path(inst_cover_id, "Inst Karaoke"), seconds=1.0, freq=260.0)
    db.execute(
        """INSERT INTO takes(id, kind, title, style, lyrics, abc, mode, seed, checkpoint, audio_path, duration, status,
                             space_id, source_id, karaoke, created_at, finished_at)
           VALUES(?, 'cover', 'Inst Karaoke', 'piano', ?, '', 'full', 4, 'test.safetensors', ?, 1.0, 'done',
                  'default', 'instsrc001', 'chorus_lift', ?, ?)""",
        (inst_cover_id, lyrics, str(inst_cover_audio), now, now),
    )
    inst_meta = client.get(f"/api/takes/{inst_cover_id}").json()
    assert inst_meta["has_guide_vocal"] is False
    assert inst_meta["guide_vocal_ready"] is False
    assert client.get(f"/api/takes/{inst_cover_id}/sync-lyrics").json()["can_sync"] is False
    assert client.post(f"/api/takes/{inst_cover_id}/guide-vocal/prepare").status_code == 404

"""Notes written in the piano roll's Harmony lane, sung by retuned copies of the take's lead (app/writtenharmony.py)."""
import json
from pathlib import Path

import numpy as np
import pytest

import app.jobs as jobs
from app import library, vocalharmony as vh, writtenharmony as wh
from app.db import execute, one
from tests.conftest import make_take
from tests.test_vocal_harmony import RATE, median_note, sung

TUNE = [60, 64, 67, 64, 60, 62, 65, 69]
BARS = "C E G E|C D F A|C E G E|C D F A|"
# Two sections of four bars at 120 bpm in 4/4 (a quarter note is half a second); the Harmony lane has a third above
# the tune on the first bar of the chorus only.
ABC = ("X:1\nT:Paper boat\nM:4/4\nL:1/4\nQ:1/4=120\nK:C\n"
       "%verse\nV:Vocal\n" + BARS + "\nV:Harmony\nz4|z4|z4|z4|\n"
       "%chorus\nV:Vocal\n" + BARS + "\nV:Harmony\nE G B G|z4|z4|z4|\n")
LATE = 0.5          # the render sings this much behind the score's own clock (before its section lead)


def heard(late=LATE) -> np.ndarray:
    """The tune as a render might sing it: each quarter note held 0.4 s, late on the score by `late` seconds."""
    return np.concatenate([np.zeros(int(late * RATE), np.float32), sung(TUNE * 4, seconds=0.4, gap=0.1)])


def pitch_frames(x: np.ndarray) -> np.ndarray:
    times, f0 = vh.track_pitch(x, RATE)
    return np.where(f0 > 0, 69 + 12 * np.log2(np.maximum(f0, 1e-6) / 440.0), np.nan)


def test_the_lane_is_read_as_the_piano_roll_lays_it_out():
    score = wh.read(ABC)
    assert len(score.of("Vocal")) == 32
    written = score.written()
    assert [n["pitch"] for n in written] == [64, 67, 71, 67]
    assert [n["start"] for n in written] == [16, 17, 18, 19] and score.seconds(16) == 8.0
    assert wh.written_sections(ABC) == {1} and wh.has_written(ABC)
    assert not wh.has_written(ABC.replace("E G B G|", "z4|"))
    # Ties join, a key's flats apply, a bar's accidental holds to the bar's end, and stacked lines are each a voice.
    other = ("X:1\nM:4/4\nL:1/8\nQ:1/4=100\nK:Eb\n%chorus\nV:Vocal\nB4- B2 E2|\nV:Harmony\n_D2 D2 =E4|\nV:Harmony2\nG8|\n")
    notes = wh.read(other)
    assert [(n["start"], n["length"], n["pitch"]) for n in notes.of("Vocal")] == [(0, 6, 70), (6, 2, 63)]
    assert [n["pitch"] for n in notes.of("Harmony")] == [61, 61, 64] and notes.of("Harmony2")[0]["pitch"] == 67
    # However the lane was written, stacked notes are sung in lines of their own: a chord in one V: line too.
    chord = wh.read("X:1\nM:4/4\nL:1/4\nK:C\nV:Harmony\n[EG]2 A2|\n")
    assert [(n["pitch"], line) for n, line in wh.lines(chord.written())] == [(67, 0), (64, 1), (69, 0)]


def test_the_engine_never_sees_the_lane():
    plain = wh.without(ABC)
    assert "Harmony" not in plain and plain.count("V:Vocal") == 2 and BARS in plain and "%chorus" in plain
    assert plain == ABC.replace("V:Harmony\nz4|z4|z4|z4|\n", "").replace("V:Harmony\nE G B G|z4|z4|z4|\n", "")
    assert wh.same_but_written(ABC, plain)
    assert wh.same_but_written(ABC, ABC.replace("E G B G|", "G B d B|"))
    assert not wh.same_but_written(ABC, ABC.replace("C E G E|", "C E G G|", 1))
    take = {"id": "t1", "checkpoint": "ck", "style": "rock", "lyrics": "la", "abc": ABC, "seed": 42,
            "mode": "full", "max_duration": 120, "variety": "normal"}
    sent = jobs.build_render_graph(take)["11"]["inputs"]["abc"]
    assert "Harmony" not in sent and "E G B G" not in sent and BARS in sent


def test_the_lane_moves_with_the_tune():
    from app import transpose
    moved = transpose.move_vocal(ABC, -12)
    assert [n["pitch"] for n in wh.read(moved).written()] == [52, 55, 59, 55]
    assert wh.read(moved).of("Vocal")[0]["pitch"] == 48


def test_written_notes_are_placed_where_the_tune_around_them_is_sung():
    midi = pitch_frames(heard())
    placed, octaves = wh.place(ABC, midi, vh.section_lead(ABC))
    assert octaves == 0 and [n["pitch"] for n in placed] == [64, 67, 71, 67]
    for k, note in enumerate(placed):
        sung_at = LATE + (16 + k) * 0.5             # where the tune's note under it is sung
        assert abs(note["start"] - sung_at) <= 0.08, (k, note)
        assert note["end"] - note["start"] >= 0.3


def test_a_short_written_note_is_not_lost_where_the_tune_moves():
    """Sixteenths over quarter notes: both ends of one can be nearest the same step of the tune."""
    abc = ("X:1\nM:4/4\nL:1/16\nQ:1/4=120\nK:C\n%verse\nV:Vocal\nC4 E4 G4 E4|C4 D4 F4 A4|\n"
           "V:Harmony\nEFGA GABc BcBA GFGA|EFGA FGAB ABcd cBcd|\n")
    midi = np.repeat(np.array(TUNE, float), 50)                  # sung on the score's own clock, half a second a note
    for late in (0, 4, 8):                                       # and a little after it, as a render sings
        placed, _ = wh.place(abc, np.concatenate([np.full(late, np.nan), midi]), 0.0)
        assert [n["pitch"] for n in placed] == [n["pitch"] for n in wh.read(abc).written()]
        assert all(abs(n["start"] - late / 100 - k * 0.125) <= wh.SNAP and n["end"] - n["start"] >= 0.1 for k, n in enumerate(placed)), placed


def test_the_written_line_is_sung_at_its_pitches_and_takes_the_place_of_the_sections_voices(tmp_path):
    voice = heard()
    vh.write_audio(tmp_path / "vocal.flac", np.stack([voice, voice], axis=1), RATE)
    vh.write_audio(tmp_path / "dry.flac", np.stack([voice, voice], axis=1), RATE)
    # The chorus is given an octave below too, but its written notes take the section's place: only they are sung.
    request = vh.clean_request({"sections": {"1": ["octave_below"]}, "voices": {"written": {"level_db": 0, "pan": 0}}},
                               2, written=True)
    assert request["voices"]["written"] == {"level_db": 0.0, "pan": 0}
    stats = vh.make(tmp_path / "dry.flac", tmp_path / "vocal.flac", tmp_path / "out.flac", ABC, request, RATE)
    assert stats["voices"] == ["written"]
    out = vh.read_audio(tmp_path / "out.flac", RATE).mean(axis=1)
    added = out - voice[:len(out)]
    bar = (LATE + 8.0, LATE + 10.0)             # the chorus's first bar, as sung
    there = added[int(bar[0] * RATE):int(bar[1] * RATE)]
    rest = added[int((bar[1] + 0.3) * RATE):int((LATE + 15.5) * RATE)]
    verse = added[int(1.0 * RATE):int((LATE + 7.5) * RATE)]
    assert np.sqrt(np.mean(there ** 2)) > 0.03
    assert np.sqrt(np.mean(rest ** 2)) < 0.01 and np.sqrt(np.mean(verse ** 2)) < 0.01
    # The written third above, not the octave below: the second note of the bar is sung at G (67) over E.
    assert abs(median_note(added, LATE + 8.55, LATE + 8.85) - 67) < 0.6
    # Without the request naming it, the lane is sung at its own level and place.
    plain = vh.clean_request({}, 2, written=True)
    assert plain == {"sections": {}, "voices": {"written": {"level_db": -8.0, "pan": -30}}}
    with pytest.raises(ValueError):
        vh.clean_request({}, 2)


def heard_take(abc=ABC, **fields) -> dict:
    voice = heard()
    take = make_take(abc=abc, **fields)
    path = library.take_audio_path(take["id"], take["title"])
    path.parent.mkdir(parents=True, exist_ok=True)
    vh.write_audio(path, np.stack([voice, voice], axis=1), RATE)
    execute("UPDATE takes SET audio_path = ? WHERE id = ?", (str(path), take["id"]))
    return {**take, "audio_path": str(path)}


def test_a_harmony_take_keeps_the_lane_written_in_the_editor(client):
    take = heard_take(abc=wh.without(ABC))
    made = client.post(f"/api/takes/{take['id']}/vocal-harmony", json={"abc": ABC})
    assert made.status_code == 200, made.text
    row = one("SELECT * FROM takes WHERE id = ?", (made.json()["id"],))
    assert row["abc"] == ABC and json.loads(row["vocal_harmony"]) == {
        "sections": {}, "voices": {"written": {"level_db": -8.0, "pan": -30}}}
    assert one("SELECT abc FROM takes WHERE id = ?", (take["id"],))["abc"] == wh.without(ABC)
    changed = client.post(f"/api/takes/{take['id']}/vocal-harmony", json={"abc": ABC.replace("C E G E|", "C E G G|", 1)})
    assert changed.status_code == 400 and "Harmony lane" in changed.json()["detail"]
    nothing = client.post(f"/api/takes/{take['id']}/vocal-harmony", json={"abc": wh.without(ABC)})
    assert nothing.status_code == 400 and "at least one section" in nothing.json()["detail"]


def test_a_take_with_a_written_lane_gets_its_harmony_as_it_renders(client, monkeypatch, tmp_path):
    import asyncio
    import shutil
    from test_jobs import FakeEngine, render_history, use
    audio = tmp_path / "engine" / "yeufonic" / "take_00001_.flac"
    audio.parent.mkdir(parents=True)
    voice = heard()
    vh.write_audio(audio, np.stack([voice, voice], axis=1), RATE)

    async def separate(src, dest_dir, model, wanted, fmt, on_progress=None, work_root=None):
        dest_dir.mkdir(parents=True, exist_ok=True)
        shutil.copy(src, dest_dir / "vocals.flac")
        return {"stems": {"vocals": str(dest_dir / "vocals.flac")}, "model": model, "format": fmt, "seconds": 0}
    monkeypatch.setattr(jobs, "separate_stems", separate)
    monkeypatch.setattr(jobs, "art_for_new_take", lambda take_id: None)
    engine = FakeEngine([render_history()], audio=audio)
    # Nothing chosen by section: the lane alone is enough.
    take = make_take(status="queued", abc=ABC, lyrics="[verse]\nla\n[chorus]\nla")
    use(monkeypatch, engine)
    asyncio.run(jobs.run_job("render", take["id"]))
    row = one("SELECT * FROM takes WHERE id = ?", (take["id"],))
    assert row["status"] == "done", row["error"]
    assert not row["vocal_harmony_note"], row["vocal_harmony_note"]
    sent = engine.submitted[0]["11"]["inputs"]["abc"]
    assert "Harmony" not in sent and "E G B G" not in sent
    added = (vh.read_audio(Path(row["audio_path"]), RATE) - vh.read_audio(Path(row["audio_path"]).parent / "harmony" / "dry.flac", RATE)).mean(axis=1)
    assert np.sqrt(np.mean(added[int((LATE + 8.0) * RATE):int((LATE + 10.0) * RATE)] ** 2)) > 0.01
    assert np.sqrt(np.mean(added[int(1.0 * RATE):int((LATE + 7.5) * RATE)] ** 2)) < 0.01


def test_an_agent_sees_the_lane_and_has_it_sung(client):
    from tests.test_vocal_harmony import mcp_call
    take = heard_take()
    error, seen = mcp_call(client, "get_take", take_id=take["id"])
    assert not error and seen["harmony_written_in"] == ["chorus 1"], seen
    error, made = mcp_call(client, "add_vocal_harmony", take_id=take["id"], sections={},
                           voices={"written": {"level_db": -4, "pan": 50}})
    assert not error, made
    row = one("SELECT * FROM takes WHERE id = ?", (made["id"],))
    assert json.loads(row["vocal_harmony"]) == {"sections": {}, "voices": {"written": {"level_db": -4.0, "pan": 50}}}
    plain = heard_take(abc=wh.without(ABC))
    error, said = mcp_call(client, "add_vocal_harmony", take_id=plain["id"], sections={})
    assert error and "choose the sections" in said

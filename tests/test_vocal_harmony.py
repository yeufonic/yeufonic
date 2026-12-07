"""Vocal harmony: harmony voices on chosen sections, made from a take's own vocal (vocalharmony.py), as a new take."""
import asyncio
import json
import shutil
from pathlib import Path

import numpy as np
import pytest

import app.jobs as jobs
from app import library, stems, vocalharmony as vh
from app.db import execute, one
from tests.conftest import make_take

RATE = 24000
# Two sections of four bars at 120 bpm in 4/4: eight seconds each.
ABC = "X:1\nT:Paper boat\nM:4/4\nL:1/4\nQ:1/4=120\nK:C\n%verse\nV:Vocal\nC D E F|G A B c|C D E F|G A B c|\n%chorus\nC D E F|G A B c|C D E F|G A B c|\n"
NOTES = [60, 64, 67, 64, 60, 62, 65, 69]          # a tune in C major


def sung(notes=NOTES, seconds=0.5, gap=0.1, rate=RATE) -> np.ndarray:
    """A voice-like tone: each note a stack of harmonics with a little vibrato, with a breath between."""
    out = []
    for note in notes:
        f = 440.0 * 2 ** ((note - 69) / 12)
        t = np.arange(int(seconds * rate)) / rate
        phase = 2 * np.pi * np.cumsum(f * (1 + 0.004 * np.sin(2 * np.pi * 5.5 * t))) / rate
        tone = sum(np.sin(k * phase) / k for k in range(1, 8)) * np.hanning(len(t)) ** 0.25
        out.append(0.3 * tone)
        out.append(np.zeros(int(gap * rate)))
    return np.concatenate(out).astype(np.float32)


def median_note(x: np.ndarray, start: float, end: float, rate=RATE) -> float:
    times, f0 = vh.track_pitch(x, rate)
    keep = (times >= start) & (times < end) & (f0 > 0)
    return float(np.median(69 + 12 * np.log2(f0[keep] / 440.0)))


def test_the_tracker_hears_the_notes_sung():
    voice = sung()
    for index, note in enumerate(NOTES):
        start = index * 0.6 + 0.1
        assert abs(median_note(voice, start, start + 0.3) - note) < 0.2


def test_a_third_above_is_counted_in_the_key():
    """C to E is four semitones, E to G three: the interval is the key's, not a fixed one."""
    midi = np.array([60.0, 64.0, 67.0, 62.0, np.nan])
    scale, _ = vh.scale_of(ABC, midi)
    assert list(vh.degree_shift(midi, scale, 2)) == [4, 3, 4, 3, 0]          # C-E, E-G, G-B, D-F
    assert list(vh.degree_shift(midi, scale, -2)) == [-3, -4, -3, -3, 0]     # C-A, E-C, G-E, D-B


def test_the_key_is_what_is_sung_when_the_score_says_otherwise():
    midi = np.array([float(n) for n in [62, 66, 69, 71, 73, 74] * 20])        # D major, sung
    scale, came_from = vh.scale_of(ABC, midi)                               # the score says C
    assert came_from == "sung"
    assert 6 in scale and 1 in scale                                         # F sharp and C sharp


def test_a_retuned_copy_sings_the_harmony_and_keeps_the_rhythm():
    voice = sung()
    times, f0 = vh.track_pitch(voice, RATE)
    midi = vh.smooth_midi(f0)
    scale, _ = vh.scale_of(ABC, midi)
    shift = vh.hold_notes(vh.degree_shift(midi, scale, 2))
    up = vh.retune(voice, RATE, times, f0, 2.0 ** (shift / 12), vh.VOICES["third_above"]["formant"])
    assert len(up) == len(voice)
    wanted = [64, 67, 71, 67, 64, 65, 69, 72]                                # a third above each, in C
    for index, note in enumerate(wanted):
        start = index * 0.6 + 0.12
        assert abs(median_note(up, start, start + 0.26) - note) < 0.35, index


def test_the_score_sections_and_where_they_are_heard():
    spans = vh.section_spans(ABC)
    assert [(name, round(a, 1), round(b, 1)) for name, a, b in spans] == [("verse", 0.0, 8.0), ("chorus", 8.0, 16.0)]
    lead = vh.section_lead(ABC)
    assert lead == pytest.approx(0.75)
    wanted = vh.wanted_spans(ABC, {"1": ["double"]}, 16.0)
    assert wanted == [(pytest.approx(8.0 - lead), 17.0, ["double"])]


def test_a_request_is_checked():
    # Every voice used gets a level and a place: its own where none is given, and only the voices used are kept.
    assert vh.clean_request({"sections": {"1": ["third_above", "third_above", "sixth_below"]},
                             "voices": {"sixth_below": {"level_db": -12, "pan": 70}, "double": {"pan": 10}}}, 2) == \
        {"sections": {"1": ["third_above", "sixth_below"]},
         "voices": {"third_above": {"level_db": -7.0, "pan": -40}, "sixth_below": {"level_db": -12.0, "pan": 70}}}
    assert vh.clean_request({"sections": {"-1": ["double"]}}, 0)["sections"] == {"-1": ["double"]}
    for bad in ({"sections": {}}, {"sections": {"5": ["double"]}}, {"sections": {"0": ["choir"]}},
                {"sections": {"0": ["double"]}, "voices": {"double": {"level_db": 6}}},
                {"sections": {"0": ["double"]}, "voices": {"double": {"pan": -120}}},
                {"sections": {"0": ["double"]}, "voices": {"double": {"pan": "left"}}},
                {"sections": {"0": ["double"]}, "voices": {"choir": {"pan": 0}}},
                {"sections": {"0": ["double", "third_above", "third_below", "fifth_above"]}},
                {"sections": {"-1": ["double"]}}):
        with pytest.raises(ValueError):
            vh.clean_request(bad, 2)


def test_only_the_chosen_sections_are_harmonised(tmp_path):
    voice = 0.5 * sung(NOTES * 4, seconds=0.4, gap=0.1)                      # 16 seconds of singing, room to spare
    band = 0.1 * np.sin(2 * np.pi * 110 * np.arange(len(voice)) / RATE).astype(np.float32)
    vh.write_audio(tmp_path / "vocal.flac", np.stack([voice, voice], axis=1), RATE)
    vh.write_audio(tmp_path / "dry.flac", np.stack([voice + band, voice + band], axis=1), RATE)
    request = vh.clean_request({"sections": {"1": ["third_above"]}, "voices": {"third_above": {"level_db": 0, "pan": 0}}}, 2)
    stats = vh.make(tmp_path / "dry.flac", tmp_path / "vocal.flac", tmp_path / "out.flac", ABC, request, RATE)
    assert stats["voices"] == ["third_above"] and stats["key"] == "score"
    dry = vh.read_audio(tmp_path / "dry.flac", RATE)
    out = vh.read_audio(tmp_path / "out.flac", RATE)
    added = (out - dry).mean(axis=1)
    lead = vh.section_lead(ABC)
    verse = added[:int((8.0 - lead - 0.5) * RATE)]
    chorus = added[int((8.0 - lead + 1.6) * RATE):int(15.0 * RATE)]
    assert np.sqrt(np.mean(verse ** 2)) < 0.01                               # 16-bit noise, no voice
    assert np.sqrt(np.mean(chorus ** 2)) > 0.03


def test_each_voice_sits_where_it_is_put(tmp_path):
    voice = 0.5 * sung(NOTES * 4, seconds=0.4, gap=0.1)
    vh.write_audio(tmp_path / "vocal.flac", np.stack([voice, voice], axis=1), RATE)
    vh.write_audio(tmp_path / "dry.flac", np.zeros((len(voice), 2), np.float32), RATE)
    request = vh.clean_request({"sections": {"1": ["third_above", "octave_below"]},
                                "voices": {"third_above": {"level_db": -3, "pan": -100},
                                           "octave_below": {"level_db": -18, "pan": -100}}}, 2)
    vh.make(tmp_path / "dry.flac", tmp_path / "vocal.flac", tmp_path / "loud.flac", ABC, request, RATE)
    out = vh.read_audio(tmp_path / "loud.flac", RATE)
    left, right = np.sqrt(np.mean(out ** 2, axis=0))
    assert left > 0.02 and right < 1e-3                                       # both hard left: nothing on the right
    request["voices"]["third_above"].update(level_db=-18, pan=100)
    vh.make(tmp_path / "dry.flac", tmp_path / "vocal.flac", tmp_path / "quiet.flac", ABC, request, RATE)
    quiet = vh.read_audio(tmp_path / "quiet.flac", RATE)
    assert np.sqrt(np.mean(quiet[:, 1] ** 2)) < np.sqrt(np.mean(out[:, 0] ** 2)) / 3   # 15 dB down, on the right now
    assert np.sqrt(np.mean(quiet[:, 1] ** 2)) > 1e-3


def test_nothing_sung_in_the_sections_is_an_error(tmp_path):
    quiet = np.zeros((RATE * 16, 2), np.float32)
    vh.write_audio(tmp_path / "vocal.flac", quiet, RATE)
    vh.write_audio(tmp_path / "dry.flac", quiet, RATE)
    with pytest.raises(vh.HarmonyError):
        vh.make(tmp_path / "dry.flac", tmp_path / "vocal.flac", tmp_path / "out.flac", ABC,
                vh.clean_request({"sections": {"0": ["double"]}}, 2), RATE)


# ------------------------------------------------------------------ the route and the job
@pytest.fixture(autouse=True)
def pause_stems_worker(monkeypatch):
    event = asyncio.Event()

    async def idle():
        await event.wait()
    monkeypatch.setattr(jobs, "stems_worker", idle)
    monkeypatch.setattr(stems, "installed", lambda: True)
    while not jobs.STEM_QUEUE.empty():
        jobs.STEM_QUEUE.get_nowait()
    yield
    event.set()
    while not jobs.STEM_QUEUE.empty():
        jobs.STEM_QUEUE.get_nowait()


def heard_take(**fields) -> dict:
    voice = sung(NOTES * 4, seconds=0.4, gap=0.1)
    take = make_take(abc=ABC, **fields)
    path = library.take_audio_path(take["id"], take["title"])
    path.parent.mkdir(parents=True, exist_ok=True)
    vh.write_audio(path, np.stack([voice, voice], axis=1), RATE)
    execute("UPDATE takes SET audio_path = ? WHERE id = ?", (str(path), take["id"]))
    return {**take, "audio_path": str(path)}


def test_harmony_is_a_new_take_inside_the_one_it_is_made_from(client):
    take = heard_take()
    made = client.post(f"/api/takes/{take['id']}/vocal-harmony",
                       json={"sections": {"1": ["third_above", "sixth_below"]},
                             "voices": {"third_above": {"level_db": -6, "pan": -55}}}).json()
    child = one("SELECT * FROM takes WHERE id = ?", (made["id"],))
    assert child["parent_id"] == take["id"] and child["vocal_harmony_from"] == take["id"]
    assert child["status"] == "queued" and not child["audio_path"]
    assert child["title"] == "Test song · vocal harmony"
    assert json.loads(child["vocal_harmony"]) == {"sections": {"1": ["third_above", "sixth_below"]},
                                                  "voices": {"third_above": {"level_db": -6.0, "pan": -55},
                                                             "sixth_below": {"level_db": -8.0, "pan": 40}}}
    assert jobs.STEM_QUEUE.get_nowait() == {"kind": "harmony", "id": made["id"]}
    source = one("SELECT * FROM takes WHERE id = ?", (take["id"],))
    assert source["audio_path"] == take["audio_path"] and source["vocal_harmony"] is None
    # One made from a harmony take goes beside it, not inside it, and its title does not grow.
    execute("UPDATE takes SET status = 'done', audio_path = ? WHERE id = ?", (take["audio_path"], made["id"]))
    again = client.post(f"/api/takes/{made['id']}/vocal-harmony", json={"sections": {"0": ["double"]}}).json()
    second = one("SELECT * FROM takes WHERE id = ?", (again["id"],))
    assert second["parent_id"] == take["id"] and second["vocal_harmony_from"] == made["id"]
    assert second["title"] == "Test song · vocal harmony"


@pytest.mark.parametrize("fields, body, says", [
    ({"kind": "instrumental"}, {"sections": {"0": ["double"]}}, "instrumental"),
    ({"status": "planned"}, {"sections": {"0": ["double"]}}, "no audio"),
    ({}, {"sections": {"0": ["choir"]}}, "no harmony voice"),
    ({}, {"sections": {"9": ["double"]}}, "no such section"),
    ({}, {"sections": {}}, "at least one section"),
])
def test_a_harmony_that_cannot_be_made_is_refused(client, fields, body, says):
    take = heard_take(**fields)
    response = client.post(f"/api/takes/{take['id']}/vocal-harmony", json=body)
    assert response.status_code == 400 and says in response.json()["detail"]
    assert jobs.STEM_QUEUE.empty()


def test_the_job_separates_once_and_mixes_the_harmony(client, monkeypatch):
    take = heard_take()
    separations = []

    async def separate(src, dest_dir, model, wanted, fmt, on_progress=None, work_root=None):
        separations.append((Path(src).name, model))
        dest_dir.mkdir(parents=True, exist_ok=True)
        shutil.copy(src, dest_dir / "vocals.flac")                          # the take is all voice
        return {"stems": {"vocals": str(dest_dir / "vocals.flac")}, "model": model, "format": fmt, "seconds": 0}
    monkeypatch.setattr(jobs, "separate_stems", separate)

    def make(sections):
        made = client.post(f"/api/takes/{take['id']}/vocal-harmony", json={"sections": sections}).json()
        jobs.STEM_QUEUE.get_nowait()
        asyncio.run(jobs.run_harmony_job(made["id"]))
        return one("SELECT * FROM takes WHERE id = ?", (made["id"],))

    first = make({"1": ["third_above"]})
    assert first["status"] == "done", first["error"]
    audio = Path(first["audio_path"])
    assert audio.exists() and first["duration"] > 15
    parts = audio.parent / "harmony"
    assert {p.name for p in parts.iterdir()} == {"dry.flac", "vocal.flac", "source.json"}
    assert separations == [(Path(take["audio_path"]).name, "htdemucs_2s")]
    assert (Path(take["audio_path"]).parent / "harmony" / "vocal.flac").exists()   # kept beside the source
    second = make({"0": ["double"]})
    assert second["status"] == "done" and len(separations) == 1               # the kept vocal was used
    # A harmony made from a harmony take starts from the take before any harmony.
    made = client.post(f"/api/takes/{first['id']}/vocal-harmony", json={"sections": {"0": ["double"]}}).json()
    jobs.STEM_QUEUE.get_nowait()
    asyncio.run(jobs.run_harmony_job(made["id"]))
    third = one("SELECT * FROM takes WHERE id = ?", (made["id"],))
    assert third["status"] == "done" and len(separations) == 1
    dry = Path(third["audio_path"]).parent / "harmony" / "dry.flac"
    assert dry.read_bytes() == Path(take["audio_path"]).read_bytes()


def test_a_failed_harmony_is_made_again_from_its_card(client):
    take = heard_take()
    made = client.post(f"/api/takes/{take['id']}/vocal-harmony", json={"sections": {"0": ["double"]}}).json()
    jobs.STEM_QUEUE.get_nowait()
    execute("UPDATE takes SET status = 'failed', error = 'interrupted by a restart' WHERE id = ?", (made["id"],))
    again = client.post(f"/api/takes/{made['id']}/render", json={})
    assert again.status_code == 200, again.text
    assert jobs.STEM_QUEUE.get_nowait() == {"kind": "harmony", "id": made["id"]}
    assert jobs.QUEUE.empty()                                                 # never rendered from its score
    assert one("SELECT status FROM takes WHERE id = ?", (made["id"],))["status"] == "queued"


def test_a_section_is_auditioned_once_the_vocal_is_separated(client, monkeypatch):
    take = heard_take()

    async def separate(src, dest_dir, model, wanted, fmt, on_progress=None, work_root=None):
        dest_dir.mkdir(parents=True, exist_ok=True)
        shutil.copy(src, dest_dir / "vocals.flac")
        return {"stems": {"vocals": str(dest_dir / "vocals.flac")}, "model": model, "format": fmt, "seconds": 0}
    monkeypatch.setattr(jobs, "separate_stems", separate)
    body = {"sections": {"0": ["double"], "1": ["third_above"]}, "section": "1"}
    url = f"/api/takes/{take['id']}/vocal-harmony/audition"
    # The first asks for the vocal to be separated, once, and says so while it waits.
    first = client.post(url, json=body)
    assert first.status_code == 202 and first.json()["preparing"]
    assert jobs.STEM_QUEUE.get_nowait() == {"kind": "harmony-prep", "id": take["id"] + "|take"}
    assert client.post(url, json=body).status_code == 202 and jobs.STEM_QUEUE.empty()
    asyncio.run(jobs.run_harmony_prep(take["id"] + "|take"))
    assert take["id"] + "|take" not in jobs.HARMONY_PREP
    heard = client.post(url, json=body)
    assert heard.status_code == 200 and heard.headers["content-type"] == "audio/flac"
    clip = Path(library.take_audio_path(take["id"], take["title"])).parent / "clip.flac"
    clip.write_bytes(heard.content)
    audio = vh.read_audio(clip, RATE)
    lead = vh.section_lead(ABC)
    assert len(audio) / RATE == pytest.approx(16.0 - (8.0 - lead - vh.AUDITION_BEFORE), abs=0.1)   # the chorus to the end
    assert one("SELECT COUNT(*) AS n FROM takes")["n"] == 1                                         # nothing kept
    # A section without a harmony is refused.
    assert client.post(url, json={**body, "section": "5"}).status_code == 400


def test_an_audition_mixes_as_the_take_would(tmp_path):
    voice = 0.5 * sung(NOTES * 4, seconds=0.4, gap=0.1)
    vh.write_audio(tmp_path / "vocal.flac", np.stack([voice, voice], axis=1), RATE)
    vh.write_audio(tmp_path / "dry.flac", np.zeros((len(voice), 2), np.float32), RATE)
    request = vh.clean_request({"sections": {"1": ["third_above"]}, "voices": {"third_above": {"pan": -100}}}, 2)
    vh.make(tmp_path / "dry.flac", tmp_path / "vocal.flac", tmp_path / "take.flac", ABC, request, RATE)
    assert (tmp_path / f"vocal.pitch-{RATE}.npz").exists()                                     # the pitch is kept
    clip, start = vh.audition(tmp_path / "dry.flac", tmp_path / "vocal.flac", ABC, request, "1", RATE)
    whole = vh.read_audio(tmp_path / "take.flac", RATE)
    at = int(round(start * RATE))
    # The same voice at the same level and time (the grains of a retuned copy fall a little differently from a cut
    # start, so it is the loudness of each 100 ms that is compared, away from the fades and the cut).
    def loudness(x):
        frames = x[RATE * 2:RATE * 5, 0].reshape(-1, RATE // 10)
        return np.sqrt(np.mean(frames ** 2, axis=1))
    assert np.allclose(loudness(clip), loudness(whole[at:]), rtol=0.15, atol=2e-3)
    assert np.sqrt(np.mean(clip[:, 1] ** 2)) < 1e-3                                     # hard left, as asked
    with pytest.raises(vh.HarmonyError):
        vh.audition(tmp_path / "dry.flac", tmp_path / "vocal.flac", ABC, request, "0", RATE)


# ------------------------------------------------------------------ harmony asked for before the render
def test_harmony_is_asked_for_by_section_or_by_kind():
    assert vh.clean_pending(None, ABC) is None and vh.clean_pending({"sections": {}}, ABC) is None
    assert vh.clean_pending({"kinds": {"Chorus 2": ["third_above"], "verse": []}}, None) == \
        {"kinds": {"chorus": ["third_above"]}, "voices": {"third_above": {"level_db": -7.0, "pan": -40}}}
    assert vh.clean_pending({"sections": {"1": ["double"]}, "sung_by": "yue2"}, ABC)["sung_by"] == "yue2"
    for bad in ({"kinds": {"chorus!": ["double"]}}, {"kinds": {"chorus": ["choir"]}},
                {"sections": {"7": ["double"]}}, {"sections": {"0": ["double"]}, "sung_by": "someone"}):
        with pytest.raises(ValueError):
            vh.clean_pending(bad, ABC)
    # Every section of a kind asked for, as the plan names them; the kinds the plan has none of are said.
    two_choruses = ABC + "%chorus\nC D E F|\n%bridge\nG A B c|\n"
    resolved, missing = vh.resolve({"kinds": {"chorus": ["double"], "middle": ["third_above"]},
                                    "voices": {"double": {"level_db": -9.0, "pan": 20}, "third_above": {"level_db": -7.0, "pan": -40}}},
                                   two_choruses)
    assert resolved == {"sections": {"1": ["double"], "2": ["double"]}, "voices": {"double": {"level_db": -9.0, "pan": 20}}}
    assert missing == ["middle"]
    assert vh.resolve({"kinds": {"middle": ["double"]}, "voices": {}}, two_choruses) == (None, ["middle"])


def test_a_new_take_carries_its_harmony_to_the_render(client):
    song = client.post("/api/songs", json={"title": "S", "style": "rock", "lyrics": "[verse]\nla la\n[chorus]\nla la",
                                           "vocal_harmony": {"parts": {"chorus 1": ["third_above"]}}}).json()
    stored = json.loads(one("SELECT vocal_harmony FROM takes WHERE id = ?", (song["id"],))["vocal_harmony"])
    assert stored["parts"] == {"chorus 1": ["third_above"]}
    assert client.post("/api/songs", json={"title": "S", "style": "rock", "lyrics": "[verse]\nla",
                                           "vocal_harmony": {"parts": {"chorus 1": ["choir"]}}}).status_code == 400
    # A planned take: Render this score says what to add ({} for none) and keeps it otherwise.
    planned = make_take(status="planned", abc=ABC)
    url = f"/api/takes/{planned['id']}/render"
    assert client.post(url, json={"vocal_harmony": {"sections": {"1": ["double"]}}}).status_code == 200
    assert json.loads(one("SELECT vocal_harmony FROM takes WHERE id = ?", (planned["id"],))["vocal_harmony"])["sections"] == {"1": ["double"]}
    execute("UPDATE takes SET status = 'planned' WHERE id = ?", (planned["id"],))
    assert client.post(url, json={}).status_code == 200
    assert one("SELECT vocal_harmony FROM takes WHERE id = ?", (planned["id"],))["vocal_harmony"]
    execute("UPDATE takes SET status = 'planned' WHERE id = ?", (planned["id"],))
    assert client.post(url, json={"vocal_harmony": {}}).status_code == 200
    assert one("SELECT vocal_harmony FROM takes WHERE id = ?", (planned["id"],))["vocal_harmony"] is None


def rendered(monkeypatch, tmp_path, voice=None, **fields):
    """A render job run to its end with a fake engine whose audio is the sung test tune (all voice), and a fake
    separator that hands the audio back as its vocal."""
    from test_jobs import FakeEngine, render_history, use
    sung_audio = tmp_path / "engine" / "yeufonic" / "take_00001_.flac"
    sung_audio.parent.mkdir(parents=True)
    tune = 0.5 * sung(NOTES * 4, seconds=0.4, gap=0.1)
    vh.write_audio(sung_audio, np.stack([tune, tune], axis=1), RATE)
    separated = []

    async def separate(src, dest_dir, model, wanted, fmt, on_progress=None, work_root=None):
        separated.append(Path(src).name)
        dest_dir.mkdir(parents=True, exist_ok=True)
        shutil.copy(src, dest_dir / "vocals.flac")
        return {"stems": {"vocals": str(dest_dir / "vocals.flac")}, "model": model, "format": fmt, "seconds": 0}
    monkeypatch.setattr(jobs, "separate_stems", separate)
    monkeypatch.setattr(jobs, "art_for_new_take", lambda take_id: None)
    if voice:
        monkeypatch.setattr(jobs, "_sing_in_voice", voice)
    take = make_take(status="queued", abc=ABC, lyrics="[verse]\nla\n[chorus]\nla", **fields)
    use(monkeypatch, FakeEngine([render_history()], audio=sung_audio))
    asyncio.run(jobs.run_job("render", take["id"]))
    return one("SELECT * FROM takes WHERE id = ?", (take["id"],)), separated, tune


def test_harmony_asked_for_is_added_as_the_take_is_rendered(client, monkeypatch, tmp_path):
    asked = {"parts": {"chorus 1": ["third_above"], "bridge 1": ["double"]}, "voices": {"third_above": {"level_db": 0, "pan": -100}}}
    take, separated, tune = rendered(monkeypatch, tmp_path, vocal_harmony=json.dumps(asked))
    assert take["status"] == "done", take["error"]
    audio = vh.read_audio(Path(take["audio_path"]), RATE)
    parts = Path(take["audio_path"]).parent / "harmony"
    dry = vh.read_audio(parts / "dry.flac", RATE)                 # the take as rendered, kept
    added = audio - dry
    lead = vh.section_lead(ABC)
    assert np.sqrt(np.mean(added[:int((8.0 - lead - 0.5) * RATE)] ** 2)) < 0.01       # nothing on the verse
    assert np.sqrt(np.mean(added[int((8.0 - lead + 1.6) * RATE):int(15 * RATE), 0] ** 2)) > 0.03
    assert np.sqrt(np.mean(added[:, 1] ** 2)) < 0.01                                    # hard left, as asked
    assert json.loads(take["vocal_harmony"])["sections"] == {"1": ["third_above"]}    # what the plan made of it
    assert "no bridge 1" in take["vocal_harmony_note"]
    assert separated == ["dry.flac"]
    # Another harmony made from it starts from the take as rendered, not from the one with harmony.
    src = jobs.harmony_source(take)
    assert src["dry"] == parts / "dry.flac" and src["fresh"]


def test_a_recorded_voice_take_can_have_its_harmony_sung_by_yue2(client, monkeypatch, tmp_path):
    async def voice(take_id, record, dest):          # the recorded voice: the same tune, quieter, in a new file
        sung_again = vh.read_audio(dest, RATE) * 0.5
        out = dest.with_name("sung.flac")
        vh.write_audio(out, sung_again, RATE)
        out.replace(dest)
    asked = {"sections": {"1": ["double"]}, "sung_by": "yue2"}
    take, separated, tune = rendered(monkeypatch, tmp_path, voice=voice, voice_id="v1", vocal_harmony=json.dumps(asked))
    assert take["status"] == "done", take["error"]
    assert not take["vocal_harmony_note"], take["vocal_harmony_note"]
    parts = Path(take["audio_path"]).parent / "harmony"
    assert (parts / "yue2.flac").is_file() and separated == ["yue2.flac"]
    # The render as YuE2 sang it is louder than the recorded voice's: the harmony is YuE2's.
    yue2 = vh.read_audio(parts / "vocal-yue2.flac", RATE)
    dry = vh.read_audio(parts / "dry.flac", RATE)
    assert np.sqrt(np.mean(yue2 ** 2)) > 1.8 * np.sqrt(np.mean(dry ** 2))
    # Without a kept render, a harmony in YuE2's voice is refused up front.
    plain = heard_take()
    refused = client.post(f"/api/takes/{plain['id']}/vocal-harmony", json={"sections": {"1": ["double"]}, "sung_by": "yue2"})
    assert refused.status_code == 400 and "YuE2" in refused.json()["detail"]


def test_new_words_carry_the_harmony_asked_for(client):
    take = make_take(status="planned", abc=ABC)
    made = client.post(f"/api/takes/{take['id']}/words", json={"lyrics": "[verse]\nnew words",
                                                               "vocal_harmony": {"sections": {"1": ["octave_below"]}}}).json()
    stored = json.loads(one("SELECT vocal_harmony FROM takes WHERE id = ?", (made["id"],))["vocal_harmony"])
    assert stored["sections"] == {"1": ["octave_below"]}


def test_the_page_sends_the_harmony_with_a_take_still_to_be_rendered():
    app_js = (Path(__file__).parent.parent / "app" / "static" / "app.js").read_text(encoding="utf-8")
    assert app_js.count("vocal_harmony: vocalHarmonyWanted(),") == 2          # a new song and a new cover
    assert "if (harmony !== undefined) { data.vocal_harmony = harmony; }" in app_js   # Render this score

import asyncio
import pytest
import app.jobs as jobs
from app.db import execute, one


@pytest.fixture(autouse=True)
def pause_stems_worker(monkeypatch):
    event = asyncio.Event()
    async def idle():
        await event.wait()
    monkeypatch.setattr(jobs, "stems_worker", idle)
    yield
    event.set()


def a_source(client, tmp_path):
    path = tmp_path / "song.wav"
    path.write_bytes(b"RIFF" + b"\0" * 64)
    execute("""INSERT INTO sources(id, title, filename, stored_path, sha256, created_at, abc)
               VALUES('src1', 'Song', 'song.wav', ?, 'abc', 1.0, '% intro\n% verse\n')""", (str(path),))
    return "src1"


def test_asking_for_lyrics_queues_a_cpu_job(client, tmp_path):
    source_id = a_source(client, tmp_path)
    r = client.post(f"/api/sources/{source_id}/lyrics")
    assert r.status_code == 200
    assert r.json()["state"] == "queued"
    assert one("SELECT lyrics_state FROM sources WHERE id = ?", (source_id,))["lyrics_state"] == "queued"
    # It goes to the CPU lane, so it cannot hold up a render.
    job = jobs.STEM_QUEUE.get_nowait()
    assert job == {"kind": "lyrics", "id": source_id}


def test_asking_twice_does_not_queue_twice(client, tmp_path):
    source_id = a_source(client, tmp_path)
    client.post(f"/api/sources/{source_id}/lyrics")
    jobs.STEM_QUEUE.get_nowait()
    again = client.post(f"/api/sources/{source_id}/lyrics")
    assert again.json()["state"] == "queued"
    assert jobs.STEM_QUEUE.empty()


def test_the_state_reads_back(client, tmp_path):
    source_id = a_source(client, tmp_path)
    execute("UPDATE sources SET lyrics_state = 'running', lyrics_progress = 0.4,"
            " lyrics_stage = 'Listening for words' WHERE id = ?", (source_id,))
    body = client.get(f"/api/sources/{source_id}/lyrics").json()
    assert (body["state"], body["progress"], body["stage"]) == ("running", 0.4, "Listening for words")


def test_a_queued_job_can_be_stopped(client, tmp_path):
    source_id = a_source(client, tmp_path)
    client.post(f"/api/sources/{source_id}/lyrics")
    jobs.STEM_QUEUE.get_nowait()
    client.delete(f"/api/sources/{source_id}/lyrics")
    row = one("SELECT lyrics_state, lyrics_error FROM sources WHERE id = ?", (source_id,))
    assert (row["lyrics_state"], row["lyrics_error"]) == ("failed", "cancelled")


def test_a_recording_with_no_file_is_refused(client, tmp_path):
    execute("""INSERT INTO sources(id, title, filename, stored_path, sha256, created_at)
               VALUES('gone', 'Gone', 'g.wav', '/nowhere/g.wav', 'x', 1.0)""")
    assert client.post("/api/sources/gone/lyrics").status_code == 400


def test_the_list_says_whether_words_were_heard(client, tmp_path):
    source_id = a_source(client, tmp_path)
    assert client.get("/api/sources").json()[0]["has_lyrics"] == 0
    execute("UPDATE sources SET lyrics = '[Verse]\nwords' WHERE id = ?", (source_id,))
    assert client.get("/api/sources").json()[0]["has_lyrics"] == 1


def test_a_recording_offers_the_words_last_used_for_a_cover_of_it(client, tmp_path):
    from conftest import make_take
    source_id = a_source(client, tmp_path)
    assert client.get(f"/api/sources/{source_id}/lyrics").json()["last_used"] is None
    make_take(kind="cover", source_id=source_id, lyrics="[Verse]\nold words", created_at=1.0)
    make_take(kind="cover", source_id=source_id, lyrics="[Verse]\nnewer words", created_at=2.0)
    make_take(kind="cover", source_id=source_id, lyrics="   ", created_at=3.0)          # blank words do not count
    make_take(kind="song", source_id=source_id, lyrics="[Verse]\nnot a cover", created_at=4.0)
    body = client.get(f"/api/sources/{source_id}/lyrics").json()
    assert body["last_used"] == "[Verse]\nnewer words"
    assert body["lyrics"] is None                      # nothing was heard: the two are kept apart


SPOKEN_SCORE = """X:1
M:4/4
L:1/8
Q:1/4=120
V: Vocal
V: Ins
K:C
% intro
V: Vocal
z8|z8|z8|z8|
V: Ins
c2e2g2e2|c2e2g2e2|c2e2g2e2|c2e2g2e2|
% verse
V: Vocal
c2d2e2z2|e2d2c2z2|c2d2e2z2|e2d2c4|
V: Ins
Z4|
"""


def test_vocal_onsets_follow_the_tempo():
    from app import identities
    onsets = identities.vocal_onsets(SPOKEN_SCORE)
    assert len(onsets) == 12
    assert onsets[0] == 8.0                       # four bars of 4/4 at 120 come before the first sung note
    assert onsets[1] == 8.5


def test_lines_with_no_singing_under_them_are_bracketed_as_spoken():
    from app import identities
    lines = [{"start": 1.0, "end": 4.0, "text": "here is a tale about a lantern"},
             {"start": 8.0, "end": 9.8, "text": "glass bells ring"},
             {"start": 12.0, "end": 15.5, "text": "over the harbour wall"}]
    marked, count = identities.mark_spoken(lines, SPOKEN_SCORE)
    assert count == 1
    assert marked[0]["text"] == "(here is a tale about a lantern)" and marked[0]["spoken"]
    assert [m["text"] for m in marked[1:]] == ["glass bells ring", "over the harbour wall"]
    # A line already in brackets, a single word, or a score with no tempo are left as they are.
    assert identities.mark_spoken([{"start": 1.0, "end": 2.0, "text": "hey"}], SPOKEN_SCORE)[1] == 0
    assert identities.mark_spoken(lines, SPOKEN_SCORE.replace("Q:1/4=120\n", ""))[1] == 0


def test_a_bracketed_line_is_not_matched_to_notes():
    from app import aligner
    lyrics = "[Intro]\n(here is a tale about a lantern)\n\n[Verse]\nglass bells ring out\nover the harbour wall\n"
    out = aligner.align_lyrics_to_abc(SPOKEN_SCORE, lyrics, name_sections=True)
    words = " ".join(line[2:] for line in out.splitlines() if line.startswith("w:"))
    assert "lan" not in words and "tale" not in words
    assert words.split()[0] == "glass"


def test_a_recording_can_be_renamed(client, tmp_path):
    source_id = a_source(client, tmp_path)
    r = client.put(f"/api/sources/{source_id}/title", json={"title": "  The Harbour Band - Glass Orchard "})
    assert r.status_code == 200
    assert one("SELECT title FROM sources WHERE id = ?", (source_id,))["title"] == "The Harbour Band - Glass Orchard"
    assert client.put(f"/api/sources/{source_id}/title", json={"title": "   "}).status_code == 400
    assert client.put("/api/sources/nope/title", json={"title": "x"}).status_code == 404


def test_lrclib_match_is_stored_and_cleared_on_whisper_retry(client, tmp_path, monkeypatch):
    from app import clicktrack, identities, instrumental, library
    from app.db import set_setting

    source_id = a_source(client, tmp_path)
    path = tmp_path / "song.wav"
    library.vocal_path(path).write_bytes(b"fLaC" + b"\0" * 32)
    monkeypatch.setattr(instrumental, "duration_of", lambda p: 40.0)
    monkeypatch.setattr(clicktrack, "detect_beats", lambda p: None)
    whisper_lines = [
        {"start": 2.0, "end": 5.0, "text": "Walking down the harbour lane tonight"},
        {"start": 6.0, "end": 9.0, "text": "Lanterns glowing softly in the rain"},
    ]
    monkeypatch.setattr(identities, "transcribe", lambda *a, **kw: list(whisper_lines))
    monkeypatch.setattr(identities, "file_metadata", lambda p, title: {"artist": None, "title": "Glass Orchard", "duration": 40.0})
    monkeypatch.setattr(identities, "fetch_lrclib", lambda artist, title, dur: {
        "lyrics": "Walking down the harbour lane tonight\nLanterns glowing softly in the rain",
        "synced": None,
        "lines": list(whisper_lines),
        "artist": "The Harbour Band",
        "title": "Glass Orchard",
        "duration": 40.0,
    })
    set_setting("lyrics.lrclib", "on")

    execute("UPDATE sources SET lyrics_state = 'queued' WHERE id = ?", (source_id,))
    asyncio.run(jobs.run_cover_lyrics(source_id))
    body = client.get(f"/api/sources/{source_id}/lyrics").json()
    assert body["state"] == "done"
    assert "LRCLIB" in (body["method"] or "")
    assert body["match"] == {
        "source": "LRCLIB",
        "artist": "The Harbour Band",
        "title": "Glass Orchard",
    }

    # Re-extracting with LRCLIB off clears the stored match so stale metadata is not offered.
    set_setting("lyrics.lrclib", "off")
    execute("UPDATE sources SET lyrics_state = 'queued' WHERE id = ?", (source_id,))
    asyncio.run(jobs.run_cover_lyrics(source_id))
    body = client.get(f"/api/sources/{source_id}/lyrics").json()
    assert body["state"] == "done"
    assert body["method"] == "Whisper"
    assert body["match"] is None

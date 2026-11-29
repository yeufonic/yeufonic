"""Use as a recording: a take, as it plays, becomes a recording to cover or play as an instrumental."""
import os
from pathlib import Path

from app import config
from conftest import make_take, tone

SCORE = "X:1\nT:Test\nM:4/4\nL:1/8\nQ:1/4=100\nK:C\n% verse\nV:Vocal\nCDEF GABc|\n"


def _take(**fields):
    audio = tone(Path(config.DATA_DIR) / "takes" / f"take-{os.urandom(3).hex()}" / "take.flac")
    return make_take(audio_path=str(audio), duration=2.0, abc=SCORE, lyrics="[verse]\nla la la", **fields), audio


def test_a_take_becomes_a_recording_with_its_score_and_words_linked_not_copied(client):
    take, audio = _take(title="Paper Lanterns")
    r = client.post(f"/api/sources/from-take/{take['id']}")
    assert r.status_code == 200, r.text
    made = r.json()
    assert made["origin"] == "take" and made["take_id"] == take["id"] and not made["duplicate"]
    assert made["transcribe_state"] == "done" and made["abc"] == SCORE
    assert made["lyrics"] == "[verse]\nla la la"
    stored = Path(made["stored_path"])
    assert os.stat(stored).st_ino == os.stat(audio).st_ino          # one file, two names: no extra space
    listed = [s for s in client.get("/api/sources").json() if s["id"] == made["id"]]
    assert listed and listed[0]["origin"] == "take" and listed[0]["take_id"] == take["id"]


def test_the_same_take_twice_is_the_same_recording(client):
    take, _ = _take()
    first = client.post(f"/api/sources/from-take/{take['id']}").json()
    again = client.post(f"/api/sources/from-take/{take['id']}").json()
    assert again["id"] == first["id"] and again["duplicate"]


def test_the_recording_outlives_its_take(client):
    take, audio = _take()
    made = client.post(f"/api/sources/from-take/{take['id']}").json()
    audio.unlink()                                                  # as deleting the take does
    assert Path(made["stored_path"]).is_file()


def test_an_instrumental_brings_its_score_but_no_words(client):
    take, _ = _take(kind="instrumental")
    made = client.post(f"/api/sources/from-take/{take['id']}").json()
    assert made["abc"] == SCORE and not made["lyrics"] and made["lyrics_state"] == "none"


def test_a_take_with_no_score_is_left_to_transcribe(client):
    take, _ = _take(mode="off")
    made = client.post(f"/api/sources/from-take/{take['id']}").json()
    assert made["transcribe_state"] == "none" and not made["abc"]


def test_a_take_with_no_audio_is_refused(client):
    take = make_take(status="planned")
    assert client.post(f"/api/sources/from-take/{take['id']}").status_code == 400

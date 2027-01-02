"""A recording's style, heard by the music tagger (app/heardstyle.py). The models are not downloaded here: what they
say is given, and what is made of it is tested."""
import numpy as np
import pytest

from app import clicktrack, heardstyle, main
from app.db import execute

HEARD = {"genres": {"Rock---Hard Rock": 0.60, "Rock---Classic Rock": 0.28, "Rock---Pub Rock": 0.26, "Rock---Glam": 0.16},
         "instruments": {"electric guitar": 0.67, "drums": 0.58, "bass": 0.46, "guitar": 0.25, "piano": 0.03},
         "moods": {"energetic": 0.17, "heavy": 0.02}, "voice": 0.9, "male": 0.93}


def test_what_is_heard_is_one_line_surest_first():
    assert heardstyle.style_of(HEARD, 107.4) == \
        "hard rock, classic rock, pub rock, male vocal, electric guitar, drums, bass, energetic, 107 BPM"


@pytest.mark.parametrize("voice, male, said", [
    (0.9, 0.1, "female vocal"), (0.9, 0.5, "vocals"), (0.1, 0.9, "instrumental"), (0.5, 0.9, None)])
def test_a_singer_is_named_only_when_it_is_clear_who_sings(voice, male, said):
    tags = heardstyle.style_of({**HEARD, "voice": voice, "male": male}).split(", ")
    assert [t for t in tags if "voc" in t or t == "instrumental"] == ([said] if said else [])


def test_an_instrumental_is_not_told_about_the_singer():
    assert "vocal" not in heardstyle.style_of(HEARD, sung=False)


def test_an_unsure_ear_still_names_one_kind_of_music_and_nothing_it_only_guesses():
    faint = {"genres": {"Electronic---Downtempo": 0.06, "Hip Hop---Instrumental": 0.09, "Non-Music---Poetry": 0.5},
             "instruments": {"harp": 0.1}, "moods": {"sad": 0.05}, "voice": 0.5, "male": 0.5}
    assert heardstyle.style_of(faint) == "downtempo"


def test_genres_read_as_a_style_does():
    words = {"Hip Hop---RnB/Swing": "R&B", "Electronic---Synth-pop": "synth-pop", "Rock---AOR": "AOR", "Pop---K-pop": "K-pop",
             "Electronic---Drum n Bass": "drum and bass", "Electronic---UK Garage": "UK garage"}
    assert {label: heardstyle.genre_words(label) for label in words} == words


def test_every_output_of_the_models_has_its_word():
    assert len(heardstyle.INSTRUMENTS) == 40 and len(heardstyle.MOODS) == 56


def test_the_sound_is_pictured_as_the_tagger_was_trained_on_it():
    tone = np.sin(2 * np.pi * 1000 * np.arange(heardstyle.RATE * 5) / heardstyle.RATE).astype(np.float32)
    seen = heardstyle.patches(tone)
    assert seen.shape[1:] == (128, 96) and seen.dtype == np.float32 and len(seen) == 3
    # 1 kHz is 15 on Slaney's scale of 0 to 45.245 at 8 kHz: the 32nd of the 96 triangles.
    assert int(seen[0][64].argmax()) == round(15 / 45.245 * 97) - 1
    assert len(heardstyle.patches(tone[:4000])) == 1, "a recording shorter than one picture is padded"


def test_a_model_that_arrives_damaged_is_not_kept(tmp_path, monkeypatch):
    for path, _ in heardstyle.MODELS.values():
        (tmp_path / "server" / path).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / "server" / path).write_bytes(b"not the model")
    monkeypatch.setenv("MUSIC_TAGS_URL", (tmp_path / "server").as_uri())
    with pytest.raises(heardstyle.HeardStyleError, match="music tagger checksum mismatch"):
        heardstyle.ensure_models()
    assert not list(heardstyle.folder().iterdir())


def test_the_publisher_is_asked_when_the_copy_cannot_be_reached(monkeypatch):
    monkeypatch.delenv("MUSIC_TAGS_URL", raising=False)
    monkeypatch.setenv("HF_ENDPOINT", "https://copy.example/")
    asked = []

    def fetch(url, tmp, sha, progress, what):
        asked.append(url)
        if url.startswith("https://copy.example/"):
            raise OSError("no answer")
        tmp.write_bytes(b"a model")

    monkeypatch.setattr(clicktrack, "_download_one", fetch)
    where = heardstyle.ensure_models()
    assert sorted(p.name for p in where.iterdir()) == sorted(heardstyle.MODELS)
    paths = [path for path, _ in heardstyle.MODELS.values()]
    assert asked == [f"https://copy.example/{heardstyle.COPY_REPO}/resolve/main/{paths[0]}"] \
        + [f"{heardstyle.MODELS_URL}/{path}" for path in paths], "a server that does not answer is waited for once"


def _recording(tmp_path, filename="paper-demo.wav", abc=None):
    path = tmp_path / filename
    path.write_bytes(b"sound")
    execute("INSERT INTO sources(id, title, filename, stored_path, sha256, created_at, abc) VALUES('rec1', 'Paper demo', ?, ?, 'x', 1.0, ?)",
            (filename, str(path), abc))


def test_the_tempo_is_the_scores_where_there_is_one(client, tmp_path, monkeypatch):
    _recording(tmp_path, abc="X:1\nM:4/4\nL:1/8\nQ:1/4=96\nK:G\nV: Vocal\nG8|\n")
    monkeypatch.setattr(main.heardstyle, "listen", lambda path: HEARD)
    monkeypatch.setattr(main.clicktrack, "detect_beats", lambda path: pytest.fail("the score says"))
    got = client.post("/api/sources/rec1/style", json={})
    assert got.status_code == 200 and got.json()["style"].endswith("male vocal, electric guitar, drums, bass, energetic, 96 BPM")
    assert "vocal" not in client.post("/api/sources/rec1/style", json={"instrumental": True}).json()["style"]


def test_without_a_score_the_tempo_comes_from_the_beats_or_is_left_out(client, tmp_path, monkeypatch):
    _recording(tmp_path)
    monkeypatch.setattr(main.heardstyle, "listen", lambda path: HEARD)
    monkeypatch.setattr(main.clicktrack, "detect_beats", lambda path: {"bpm": 121.6})
    assert client.post("/api/sources/rec1/style", json={}).json()["style"].endswith("122 BPM")

    def no_model(path):
        raise clicktrack.ClickTrackError("could not download the beat tracker model")
    monkeypatch.setattr(main.clicktrack, "detect_beats", no_model)
    assert client.post("/api/sources/rec1/style", json={}).json()["style"].endswith("energetic")


def test_what_cannot_be_heard_says_why(client, tmp_path, monkeypatch):
    assert client.post("/api/sources/none/style", json={}).status_code == 404
    _recording(tmp_path, "tune.mid")
    assert "MIDI" in client.post("/api/sources/rec1/style", json={}).json()["detail"]
    execute("UPDATE sources SET filename = 'tune.wav'")     # a file that is no sound at all
    assert client.post("/api/sources/rec1/style", json={}).json()["detail"] == "this recording could not be read"

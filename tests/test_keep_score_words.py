"""A score that already sings the lyrics keeps its words where they are (#87): Render and Jam fitted the lyric sheet
again whatever the score carried, so words arranged in the piano roll moved, and a note added to the Vocal lane moved
every word after it."""
import re

from app import aligner
from app.db import execute, one

ABC = """X:1
T:Fit Test
M:4/4
L:1/16
Q:1/4=80
V: Vocal clef=treble name="Vocal Melody" snm="Vocal"
V: Ins clef=treble name="Ins Melody" snm="Inst."
K:C
% verse
V: Vocal
C4D4E4F4|G4A4G4E4|C4D4E4F4|G8z8|
C4D4E4F4|G4A4G4E4|C4D4E4F4|G8z8|
V: Ins
[C,E,G,]16|[C,E,G,]16|[C,E,G,]16|[C,E,G,]16|
[C,E,G,]16|[C,E,G,]16|[C,E,G,]16|[C,E,G,]16|
"""

WORDS = """[Verse]
Paper lanterns over water
Drifting slowly into night
"""


def w_lines(abc):
    return [l for l in abc.splitlines() if l.startswith("w:")]


def test_a_fitted_score_is_read_as_singing_its_lyrics():
    fitted = aligner.align_lyrics_to_abc(ABC, WORDS)
    assert w_lines(fitted)
    assert aligner.score_has_words_for(fitted, WORDS)


def test_changed_lyrics_or_no_words_are_fitted():
    fitted = aligner.align_lyrics_to_abc(ABC, WORDS)
    assert not aligner.score_has_words_for(fitted, WORDS.replace("water", "river"))
    assert not aligner.score_has_words_for(ABC, WORDS)
    assert not aligner.score_has_words_for(fitted, "")


def test_headings_punctuation_and_syllable_breaks_do_not_count():
    fitted = aligner.align_lyrics_to_abc(ABC, WORDS)
    tidied = WORDS.replace("[Verse]", "[Verse 1]").replace("night", "night,").replace("Drifting", "drifting")
    assert aligner.score_has_words_for(fitted, tidied)


def a_source(tmp_path, abc):
    path = tmp_path / "song.wav"
    path.write_bytes(b"RIFF" + b"\0" * 64)
    execute("""INSERT INTO sources(id, title, filename, stored_path, sha256, created_at, abc)
               VALUES('src87', 'Song', 'song.wav', ?, 'abc', 1.0, ?)""", (str(path), abc))
    return "src87"


def arranged(fitted):
    """The words moved by hand, as in the piano roll: the first note left without a word, every word one later."""
    lines = fitted.splitlines()
    first = next(i for i, l in enumerate(lines) if l.startswith("w:"))
    lines[first] = re.sub(r"^w:\s*", "w: * ", lines[first])
    return "\n".join(lines) + "\n"


def test_render_keeps_the_words_the_score_already_sings(client, tmp_path):
    mine = arranged(aligner.align_lyrics_to_abc(ABC, WORDS))
    source = a_source(tmp_path, ABC)
    made = client.post("/api/takes", json={"source_id": source, "abc": mine, "lyrics": WORDS})
    assert made.status_code == 200, made.text
    stored = one("SELECT abc FROM takes WHERE id = ?", (made.json()["id"],))["abc"]
    assert w_lines(stored) == w_lines(mine)


def test_render_fits_lyrics_that_have_changed(client, tmp_path):
    mine = arranged(aligner.align_lyrics_to_abc(ABC, WORDS))
    source = a_source(tmp_path, ABC)
    changed = WORDS.replace("water", "river")
    made = client.post("/api/takes", json={"source_id": source, "abc": mine, "lyrics": changed})
    assert made.status_code == 200, made.text
    stored = one("SELECT abc FROM takes WHERE id = ?", (made.json()["id"],))["abc"]
    assert w_lines(stored) != w_lines(mine)
    assert aligner.score_has_words_for(stored, changed)

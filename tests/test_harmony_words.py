"""Harmony on chosen words (#91): the lyrics' words placed on what Whisper heard, and the request that carries them."""
import pytest

from app import harmonywords as hw
from app import vocalharmony as vh

LYRICS = """[Verse]
Lanterns over the harbour wall
Counting boats as the evening falls

[Chorus]
Hold on, hold on
Zorvane
"""


def seg(words):
    """A Whisper segment of (start, end, word) words."""
    return {"start": words[0][0], "end": words[-1][1], "text": " ".join(w[2] for w in words),
            "words": [list(w) for w in words]}


def spaced(text, start, step=0.5):
    return [(round(start + n * step, 2), round(start + n * step + 0.4, 2), w) for n, w in enumerate(text.split())]


def test_words_heard_wrongly_still_take_the_time_sung_in_their_place():
    heard = [seg(spaced("lantern over the harbor wall", 10.0)), seg(spaced("counting boats as the evening falls", 14.0)),
             seg(spaced("hold on hold on", 20.0)), seg(spaced("sore vein", 24.0))]
    placed = hw.timed(LYRICS, heard)
    assert [w["text"] for w in placed][:5] == ["Lanterns", "over", "the", "harbour", "wall"]
    assert placed[0]["at"] == 10.0 and placed[3]["at"] == 11.5     # "harbor" heard for "harbour"
    name = [w for w in placed if w["text"] == "Zorvane"]
    assert name and name[0]["at"] == 24.0                          # a made-up name heard as other words


def test_a_line_whisper_missed_is_given_the_singing_before_the_next_heard_word():
    heard = [{"start": 1.0, "end": 3.0, "text": " Thank you.", "words": [[1.0, 2.0, " Thank"], [2.0, 3.0, " you."]]},
             seg(spaced("counting boats as the evening falls", 14.0)), seg(spaced("hold on hold on", 20.0)),
             seg(spaced("zorvane", 24.0))]
    placed = hw.timed(LYRICS, heard, sung=[[9.8, 13.6], [14.0, 17.0], [20.0, 22.0], [24.0, 25.0]])
    first = [w for w in placed if w["line"] == 0]
    assert len(first) == 5
    assert 9.8 <= first[0]["at"] and first[-1]["to"] <= 14.0      # not on "Thank you." over the silence


def test_lines_go_in_the_section_they_are_sung_in_even_a_little_before_its_edge():
    heard = [seg(spaced("lanterns over the harbour wall", 10.0)), seg(spaced("counting boats as the evening falls", 14.0)),
             seg(spaced("hold on hold on", 19.0)), seg(spaced("zorvane", 23.0))]
    windows = [(0, 0.0, 9.0), (1, 9.0, 20.5), (2, 20.5, 40.0)]     # the score has the chorus 1.5 s late
    out = hw.lines(LYRICS, heard, windows)
    assert [[w["text"] for w in line][0] for line in out["1"]] == ["Lanterns", "Counting"]
    assert [[w["text"] for w in line][0] for line in out["2"]] == ["Hold", "Zorvane"]
    assert "0" not in out


def test_sections_with_almost_no_singing_are_unsung():
    windows = [(0, 0.0, 20.0), (1, 20.0, 40.0), (2, 40.0, 60.0)]
    assert vh.unsung_sections(windows, [[18.5, 30.0], [41.0, 42.0]]) == [0, 2]


def test_the_request_keeps_chosen_words_as_seconds_and_refuses_nonsense():
    picked = {2: ["third_above", "third_below"]}
    got = vh._words_of({"2": {"third_above": [[36.62, 38.9]], "third_below": [], "double": [[1, 2]]},
                        "5": {"third_above": [[1, 2]]}}, picked)
    assert got == {"2": {"third_above": [[36.62, 38.9]], "third_below": []}}
    for bad in ([[3.0, 2.0]], [[-1, 2]], [["a", 2]], [[1.0]], [[True, 2]]):
        with pytest.raises(ValueError):
            vh._words_of({"2": {"third_above": bad}}, picked)

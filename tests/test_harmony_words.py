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


def test_missed_first_line_after_break_ignores_previous_section_tail():
    lyrics = """[Chorus]
Lanterns over the harbour wall
Counting boats as the evening falls

[Solo]

[Chorus]
Lanterns over the harbour wall
Counting boats as the evening falls
"""
    heard = [
        seg(spaced("lanterns over the harbour wall", 10.0)),
        seg(spaced("counting boats as the evening falls", 13.0)),
        # Whisper missed the opening line of the second chorus after the solo
        seg(spaced("counting boats as the evening falls", 43.0)),
    ]
    # First chorus has a 0.45 s vocal tail past its last heard word (15.9 -> 16.35); solo until 40.2
    sung = [[10.0, 16.35], [40.2, 46.5]]
    windows = [(0, 0.0, 9.5), (1, 9.5, 20.0), (2, 20.0, 40.5), (3, 40.5, 50.0)]
    out = hw.lines(lyrics, heard, windows, sung=sung)
    assert len(out["1"]) == 2
    assert len(out["3"]) == 2
    assert [w["text"] for w in out["3"][0]] == ["Lanterns", "over", "the", "harbour", "wall"]
    assert out["3"][0][0]["from"] == 40.2
    assert out["3"][0][-1]["to"] <= 43.0
    assert all(w["to"] - w["from"] < 2.0 for line in out["3"] for w in line)


def test_missed_last_line_before_break_stays_before_the_break():
    lyrics = """[Chorus]
Lanterns over the harbour wall
Counting boats as the evening falls

[Solo]

[Chorus]
Lanterns over the harbour wall
Counting boats as the evening falls
"""
    heard = [
        seg(spaced("lanterns over the harbour wall", 10.0)),
        # Whisper missed the second line of the first chorus; second chorus phrase starts 0.4 s before its first heard word
        seg(spaced("lanterns over the harbour wall", 41.0)),
        seg(spaced("counting boats as the evening falls", 44.0)),
    ]
    sung = [[10.0, 16.0], [40.6, 47.0]]
    windows = [(0, 0.0, 9.5), (1, 9.5, 20.0), (2, 20.0, 40.8), (3, 40.8, 50.0)]
    out = hw.lines(lyrics, heard, windows, sung=sung)
    assert len(out["1"]) == 2
    assert len(out["3"]) == 2
    assert out["1"][1][0]["from"] >= 12.4 and out["1"][1][-1]["to"] <= 16.0


def test_spread_keeps_each_word_within_one_sung_phrase():
    run = [{"text": w, "line": 0, "part": 0} for w in ("Lanterns", "over", "harbour", "wall")]
    hw._spread(run, [(10.0, 12.0), (18.0, 20.0)])
    for w in run:
        assert (10.0 <= w["at"] <= w["to"] <= 12.0) or (18.0 <= w["at"] <= w["to"] <= 20.0)


def test_snapped_windows_and_lines_handle_extra_chorus_after_humming_bridge():
    lyrics = """[Verse]
Lanterns over the harbour wall

[Bridge]

[Chorus]
Hold on to the light
Hold on to the light
"""
    heard = [
        seg(spaced("lanterns over the harbour wall", 10.0)),
        # After a humming bridge (20..38), the render sings the chorus twice (39.3..45 and 52..57);
        # the first pass is slightly misheard so the single written [Chorus] matches the second pass.
        {"start": 39.3, "end": 45.0, "text": "Cold on to the light, hold on to the light",
         "words": [[39.3, 40.3, " Cold"], [40.3, 40.7, " on"], [40.7, 41.0, " to"], [41.0, 41.3, " the"], [41.3, 41.8, " light,"],
                   [42.5, 43.0, " hold"], [43.0, 43.4, " on"], [43.4, 43.7, " to"], [43.7, 44.0, " the"], [44.0, 45.0, " light"]]},
        seg(spaced("hold on to the light", 52.0)),
        seg(spaced("hold on to the light", 55.0)),
    ]
    sung = [[10.0, 13.0], [21.0, 38.4], [40.2, 41.8], [42.6, 45.0], [52.0, 54.5], [55.0, 57.5]]
    # Score places the Bridge/Chorus boundary at 41.2, inside the first line of the extra chorus
    windows = [(0, 0.0, 20.0), (1, 20.0, 41.2), (2, 41.2, 60.0)]
    snapped = hw.snapped_windows(lyrics, heard, windows, sung=sung)
    # Boundary snaps cleanly into the silence between the humming bridge (38.4) and the chorus entry (40.2)
    assert 38.4 <= snapped[1][2] <= 40.2
    assert snapped[2][1] == snapped[1][2]

    out = hw.lines(lyrics, heard, windows, sung=sung)
    # Both passes of the chorus appear under Section 2 in chronological order
    assert len(out["2"]) == 4
    assert [w["text"] for w in out["2"][0]] == ["Cold", "on", "to", "the", "light"]
    assert [w["text"] for w in out["2"][2]] == ["Hold", "on", "to", "the", "light"]


def test_word_start_trims_previous_phrase_decay_tail():
    lyrics = """[Chorus]
Out past the pier
Out past the pier
"""
    heard = [
        {"start": 11.9, "end": 17.5, "text": "Out past the pier, out past the pier",
         "words": [[11.96, 13.04, " Out"], [13.04, 13.48, " past"], [13.48, 13.76, " the"], [13.76, 14.50, " pier,"],
                   # Whisper places line 2's "out" at 14.76 inside line 1's decaying tail (12.95..15.58)
                   [14.76, 16.14, " out"], [16.14, 16.56, " past"], [16.56, 16.88, " the"], [16.88, 17.52, " pier"]]},
    ]
    sung = [[12.95, 15.58], [16.06, 17.48]]
    placed = hw.timed(lyrics, heard, sung=sung)
    line2_first = [w for w in placed if w["line"] == 1][0]
    assert line2_first["at"] > 15.58
    assert line2_first["at"] <= 16.06


def test_section_names_align_shifted_abc_labels_to_sung_lyrics():
    lyrics = """[Intro]

[Verse]
Walking down the quiet road
Carrying a heavy load

[Chorus]
Calling out across the bay
Waiting for the break of day

[Verse]
Turning past the harbour light
Shadow falling into night

[Chorus]
Calling out across the bay
Waiting for the break of day

[Bridge]
Someday we will find the shore

[Chorus]
Calling out across the bay
Waiting for the break of day

[Outro]
"""
    heard = [
        seg(spaced("walking down the quiet road carrying a heavy load", 21.0)),
        seg(spaced("calling out across the bay waiting for the break of day", 40.0)),
        seg(spaced("turning past the harbour light shadow falling into night", 67.0)),
        seg(spaced("calling out across the bay waiting for the break of day", 86.0)),
        seg(spaced("someday we will find the shore", 122.0)),
        seg(spaced("calling out across the bay waiting for the break of day", 141.0)),
    ]
    # Transcribed ABC had two % intro sections, shifting Verse/Chorus labels off by one,
    # plus an unsung instrumental break at section 5 labelled % chorus.
    abc_names = ["intro", "intro", "verse", "chorus", "verse", "chorus", "bridge", "chorus", "outro"]
    windows = [
        (0, 0.0, 20.6),
        (1, 20.6, 38.9),
        (2, 38.9, 66.3),
        (3, 66.3, 84.6),
        (4, 84.6, 102.9),
        (5, 102.9, 121.1),
        (6, 121.1, 139.4),
        (7, 139.4, 157.7),
        (8, 157.7, 169.1),
    ]
    names = hw.section_names(lyrics, heard, windows, abc_names=abc_names, unsung=[0, 5, 8])
    assert names == {
        "1": "Verse",
        "2": "Chorus",
        "3": "Verse",
        "4": "Chorus",
        "5": "Interlude",
        "6": "Bridge",
        "7": "Chorus",
    }
    # When ABC labels already match (not shifted), an unsung Chorus stays Chorus instead of becoming Interlude
    aligned_abc = ["intro", "verse", "chorus", "verse", "chorus", "chorus", "bridge", "chorus", "outro"]
    names_aligned = hw.section_names(lyrics, heard, windows, abc_names=aligned_abc, unsung=[0, 5, 8])
    assert "5" not in names_aligned


def test_section_names_does_not_overwrite_when_multiple_lyric_sections_share_window():
    lyrics = """[Verse]
Lanterns on the harbour wall
Cold wind in the narrow hall

[Chorus]
Calling out across the bay
Calling out across the bay
Waiting for the break of day

[Verse]
Footsteps on the wooden pier
Voices fading soft and clear

[Chorus]
Calling out across the bay
Calling out across the bay
Waiting for the break of day
"""
    # Render sings faster than the ABC grid, so Verse 1 + Chorus 1 land in section 0 and Verse 2 + Chorus 2 in section 2.
    heard = [
        seg(spaced("lanterns on the harbour wall cold wind in the narrow hall", 1.0)),
        seg(spaced("calling out across the bay calling out across the bay waiting for the break of day", 11.0)),
        seg(spaced("footsteps on the wooden pier voices fading soft and clear", 33.0)),
        seg(spaced("calling out across the bay calling out across the bay waiting for the break of day", 42.0)),
    ]
    abc_names = ["verse", "chorus", "verse", "chorus"]
    windows = [(0, 0.0, 23.0), (1, 23.0, 32.0), (2, 32.0, 54.0), (3, 54.0, 75.0)]
    assert hw.section_names(lyrics, heard, windows, abc_names=abc_names, unsung=[1, 3]) == {}




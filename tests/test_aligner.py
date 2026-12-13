"""Tests for syllabification, monotonic phrase alignment, and ABC lyric embedding."""
import pytest
from app import aligner, score


def test_split_word_syllables_basic():
    """Verify standard English words split into sung syllables with hyphens."""
    assert aligner.split_word_syllables("better") == ["bet-", "ter"]
    assert aligner.split_word_syllables("remember") == ["re-", "mem-", "ber"]
    assert aligner.split_word_syllables("shoulder") == ["shoul-", "der"]
    assert aligner.split_word_syllables("refrain") == ["ref-", "rain"]
    assert aligner.split_word_syllables("performing") == ["per-", "for-", "ming"]


def test_split_word_syllables_silent_e_and_suffixes():
    """Verify silent trailing e rules and suffixes like -ment, -ful."""
    # Monosyllabic words with silent e
    assert aligner.split_word_syllables("make") == ["make"]
    assert aligner.split_word_syllables("Jude") == ["Jude"]
    assert aligner.split_word_syllables("take") == ["take"]
    assert aligner.split_word_syllables("colder") == ["col-", "der"]

    # Silent e before -ment
    assert aligner.split_word_syllables("movement") == ["move-", "ment"]
    # Silent e before -ful
    assert aligner.split_word_syllables("careful") == ["care-", "ful"]

    # Silent e before a final s or 's: one syllable, so each later word stays on its own note
    for word in ("wakes", "times", "smiles", "there's", "there\u2019s", "lives"):
        assert aligner.split_word_syllables(word) == [word], word
    # ...but sounded after s, x, z, c, g, ch, sh, and in a consonant-le
    for word in ("dances", "boxes", "pages", "wishes", "horses", "tables"):
        assert len(aligner.split_word_syllables(word)) == 2, word


def test_split_word_syllables_punctuation_and_hyphens():
    """Verify punctuation and pre-existing hyphens are preserved."""
    assert aligner.split_word_syllables("Hey,") == ["Hey,"]
    assert aligner.split_word_syllables("bad!") == ["bad!"]
    assert aligner.split_word_syllables("Na-na-na") == ["Na-", "na-", "na"]


def test_extract_lyrics_sections():
    """Verify lyric section header parsing and dangling connector clause handling."""
    lyrics = """[Verse 1]
Hey, Jude, don't make it bad
Take a sad song and

[Chorus]
make it better
"""
    sections = aligner.extract_lyrics_sections(lyrics)
    assert len(sections) == 2
    assert sections[0]["name"] == "Verse 1"
    # Dangling 'and' was moved to prefix the next line
    assert "and make it better" in sections[1]["lines"][0]


def test_align_lines_to_notes():
    """Verify DP alignment maps lines to notes respecting rests and under-allocation penalties."""
    # 2 lines, 6 notes: 3 notes, rest gap, 3 notes
    tokens = [["Hey,", "Jude,"], ["make", "it", "bet-", "ter"]]
    notes = [
        {"start_tick": 0, "dur": 4},
        {"start_tick": 4, "dur": 4},
        {"start_tick": 8, "dur": 4},
        {"start_tick": 24, "dur": 4},  # gap of 12 ticks
        {"start_tick": 28, "dur": 4},
        {"start_tick": 32, "dur": 4},
        {"start_tick": 36, "dur": 4},
    ]
    splits = aligner.align_lines_to_notes(tokens, notes, ticks_per_bar=16)
    assert len(splits) == 2
    assert splits[0]["start_idx"] == 0
    assert splits[0]["end_idx"] == 3
    assert splits[1]["start_idx"] == 3
    assert splits[1]["end_idx"] == 7


def test_align_lyrics_to_abc_clean_roundtrip():
    """Verify full ABC score has w: lines embedded cleanly and passes score check."""
    abc = """X:1
T:Alignment Test
M:4/4
L:1/16
Q:1/4=80
V: Vocal clef=treble name="Vocal Melody" snm="Vocal"
V: Ins clef=treble name="Ins Melody" snm="Inst."
K:F
% verse
V: Vocal
"Am"C4A,10A,2|"C"C2D2G,8z4|"Edim"G,2A,2_B,4F6F2|"F"E2C2D2C_B,A,7z|
"C7"z2C2D2D4D2GF2E-|"Dm7"EFD2C5z3F,2G,2|"C"A,2D2C4z2C2_B,2A,2|"Csus4"E,2F,2F,5z7|
V: Ins
[C,F,A,]16|[C,E,G,]16|[E,G,_B,]16|[F,,F,A,]16|
[C,F,A,]16|[F,,F,A,]16|[C,E,G,]16|[F,,F,A,]16|
"""

    lyrics = """[Verse 1]
Hey, Jude, don't make it bad
Take a sad song and make it better
Remember to let her into your heart
Then you can start to make it better
"""

    aligned = aligner.align_lyrics_to_abc(abc, lyrics)
    assert "w: " in aligned
    assert "Hey, Jude, don't" in aligned
    assert "make it bet- ter" in aligned

    # Check for validity
    issues = score.problems(aligned)
    assert issues == []


def test_align_lyrics_to_abc_preserves_score_when_no_lyrics():
    """Verify empty or whitespace lyrics returns identical ABC unchanged."""
    abc = """X:1
T:No Lyrics
M:4/4
L:1/16
Q:1/4=120
K:C
% verse
V: Vocal
C4D4E4G4|G4F4E4D4|C4D4E4G4|G4F4E4D4|
V: Ins
[CEG]16|[G,B,D]16|[CEG]16|[G,B,D]16|
"""
    assert aligner.align_lyrics_to_abc(abc, "") == abc
    assert aligner.align_lyrics_to_abc(abc, "   \n\n  ") == abc


def test_align_lyrics_updates_abc_section_tags():
    """A MIDI import's sections take their names from structured lyrics: % chorus, % bridge, etc."""
    abc = """X:1
T:Multi Section Test
M:4/4
L:1/16
Q:1/4=100
K:C
% verse
V: Vocal
C4D4E4F4|G4A4B4c4|
V: Ins
[CEG]16|[CEG]16|
% verse
V: Vocal
c4B4A4G4|F4E4D4C4|
V: Ins
[G,B,D]16|[CEG]16|
% verse
V: Vocal
E4F4G4A4|B4c4d4e4|
V: Ins
[A,CE]16|[CEG]16|
"""
    lyrics = """[Verse 1]
Here comes the sun
It is alright

[Chorus]
Sun, sun, sun
Here it comes

[Outro]
Yeah yeah yeah
"""
    aligned = aligner.align_lyrics_to_abc(abc, lyrics, name_sections=True)
    assert "% verse" in aligned
    assert "% chorus" in aligned
    assert "% outro" in aligned
    # Any other score keeps the names it has, whatever the words call their sections.
    kept = aligner.align_lyrics_to_abc(abc, lyrics)
    assert [line for line in kept.splitlines() if line.startswith("% ")] == ["% verse"] * 3


def test_moved_sections_keep_their_names_and_a_stray_note_gets_no_words():
    """Sections moved and words not: each section keeps its own name, so the render is told what the music is, and an
    interlude with one stray note from the transcription is not started on the next verse's words."""
    abc = """X:1
M:4/4
L:1/16
Q:1/4=100
K:C
% chorus
V: Vocal
C4D4E4F4|G4A4B4c4|
V: Ins
[CEG]16|[CEG]16|
% interlude
V: Vocal
z12 C4|z16|
V: Ins
[CEG]16|[CEG]16|
% verse
V: Vocal
E4F4G4A4|B4c4d4e4|
V: Ins
[A,CE]16|[CEG]16|
"""
    lyrics = "[Verse]\nfirst line here\nsecond line now\n\n[Chorus]\nsing it out loud\nsing it once more\n"
    aligned = aligner.align_lyrics_to_abc(abc, lyrics)
    assert [line for line in aligned.splitlines() if line.startswith("% ")] == ["% chorus", "% interlude", "% verse"]
    interlude = aligned.split("% interlude")[1].split("% verse")[0]
    assert "w:" not in interlude


def test_build_render_graph_strips_w_lines():
    """Verify that build_render_graph strips embedded w: lines from the score sent to YuE2."""
    from app import jobs
    take = {
        "id": "t123",
        "style": "indie rock",
        "lyrics": "[Verse 1]\nHello world",
        "abc": "X:1\nK:C\n% verse\nV: Vocal\nC4D4E4F4|\nw: Hel- lo world _ |\nV: Ins\n[CEG]16|\n",
        "seed": 42,
        "mode": "melody",
        "max_duration": 180,
    }
    graph = jobs.build_render_graph(take)
    submitted_abc = graph["11"]["inputs"]["abc"]
    assert "w: " not in submitted_abc
    assert "Hel- lo" not in submitted_abc
    assert "C4D4E4F4" in submitted_abc



def _notes(spec):
    """(duration, rest after) pairs as vocal notes in the aligner's own shape."""
    out, tick = [], 0
    for dur, rest in spec:
        out.append({"start_tick": tick, "dur": dur, "tied": False})
        tick += dur + rest
    return out


def _words(notes):
    return [n.get("lyric") for n in notes]


def test_a_held_note_follows_the_word_not_the_middle_of_it():
    notes = _notes([(4, 0), (4, 0), (4, 0), (4, 0), (4, 0), (4, 8)])      # six notes, then a rest
    assert aligner.assign_lyrics_to_vocal_notes(["Make it better"], notes, 16) == 4
    assert _words(notes) == ["Make", "it", "bet-", "ter", "_", "_"]


def test_words_follow_the_phrases_when_the_sections_do_not_match():
    """Two melody phrases, one heading: the words split where the melody rests, not by count."""
    phrase = [(4, 0)] * 5 + [(4, 8)]
    notes = _notes(phrase + phrase + phrase)
    lines = ["one two three four five six", "red blue green gold pink grey", "cat dog fox hen cow pig"]
    aligner.assign_lyrics_to_vocal_notes(lines, notes, 16)
    assert [n["lyric"] for n in notes[6:8]] == ["red", "blue"]
    assert [n["lyric"] for n in notes[12:14]] == ["cat", "dog"]


def test_a_text_longer_than_the_melody_loses_its_last_lines_not_its_held_notes():
    phrase = [(4, 0), (2, 0), (2, 0), (4, 0), (4, 8)]                      # five notes, two of them short
    notes = _notes(phrase * 4)                                              # 20 notes
    lines = ["la la la la la"] * 4 + ["na na na na na"] * 8                # 60 syllables
    placed = aligner.assign_lyrics_to_vocal_notes(lines, notes, 16)
    assert 0 < placed <= 20
    assert notes[0]["lyric"] == "la" and notes[5]["lyric"] == "la"         # the start is where it should be
    assert any(n["lyric"] == "_" for n in notes)                           # and notes are still held


def test_every_note_gets_a_syllable_or_a_hold():
    notes = _notes([(4, 0)] * 7 + [(8, 4)])
    aligner.assign_lyrics_to_vocal_notes(["a b c d"], notes, 16)
    assert all(n["lyric"] for n in notes)


def test_a_cue_in_brackets_does_not_rename_a_section_of_the_score():
    """A bracketed line such as [strings] is not a section heading, and a section it stood over used to be
    relabelled "verse", so a transcription's intro, interlude and outro all read as verses."""
    assert aligner.clean_section_tag("Verse 2", "intro") == "verse"
    assert aligner.clean_section_tag("Hook", "intro") == "chorus"
    assert aligner.clean_section_tag("strings", "interlude") == "interlude"
    assert aligner.clean_section_tag("full orchestra", "intro") == "intro"
    assert aligner.clean_section_tag("", "outro") == "outro"
    assert aligner.clean_section_tag("strings") == "verse"            # nothing of the score's own to keep
    assert aligner.own_section_name("% interlude") == "interlude"
    assert aligner.own_section_name("%") is None


def test_the_scores_own_section_names_survive_lyrics_that_are_headed_by_cues():
    abc = ('X:1\nT:\nM:4/4\nL:1/16\nQ:1/4=80\nV: Vocal clef=treble name="Vocal Melody" snm="Vocal"\n'
           'V: Ins clef=treble name="Ins Melody" snm="Inst."\nK:C\n'
           '% intro\nV: Vocal\n"C"C4E4G4E4|"F"F4A4c4A4|\nV: Ins\n[C,E,G,]16|[F,,A,C]16|\n'
           '% chorus\nV: Vocal\n"C"G4G4A4G4|"F"F4A4c4A4|\nV: Ins\n[C,E,G,]16|[F,,A,C]16|\n')
    lyrics = "[strings]\nOne two three four\nFive six seven eight\n[full orchestra]\nNine ten eleven twelve\nLast line of the song\n"
    names = [line[1:].strip() for line in aligner.align_lyrics_to_abc(abc, lyrics).splitlines() if line.startswith("% ")]
    assert names == ["intro", "chorus"]


def test_a_midi_score_with_fewer_sections_than_the_words_is_cut_where_each_starts():
    """A MIDI file's sections are guessed from its rests, and one long run of singing comes in as one section.  The
    render pairs the words' sections with the score's in order, so the score is cut where each section of the words
    starts, every voice at the same bar, with no note or word lost."""
    vocal = "C4D4E4F4|G4A4G4z4|E4D4C4D4|E4E4E4z4|G4G4A4A4|G4F4E4z4|C4C4D4D4|E4D4C4z4|"
    ins = "[CEG]16|[CEG]16|[FAc]16|[CEG]16|[CEG]16|[GBd]16|[FAc]16|[CEG]16|"
    abc = ("X:1\nM:4/4\nL:1/16\nQ:1/4=100\nK:C\n% verse\nV: Vocal\n" + vocal + "\nV: Ins\n" + ins + "\n"
           "% outro\nV: Vocal\nC4z12|z16|\nV: Ins\n[CEG]16|[CEG]16|\n")
    lyrics = ("[Verse 1]\nPaper lanterns float above\nover the quiet bay\n\n"
              "[Chorus]\nglow on, glow on\ncarry me home\n\n[Verse 2]\nhere the tide is low\n")
    out = aligner.align_lyrics_to_abc(abc, lyrics, name_sections=True)
    names = [line for line in out.splitlines() if line.startswith("% ")]
    assert names == ["% verse", "% chorus", "% verse"]

    def bars(text, voice):
        found, current = [], None
        for line in text.splitlines():
            raw = line.strip()
            if raw.startswith("V:"):
                current = raw[2:].split()[0]
            elif raw and current == voice and not raw.startswith(("%", "w:")) and not raw[:2].endswith(":"):
                found += [b for b in raw.split("|") if b.strip()]
        return found

    assert bars(out, "Vocal") == bars(abc, "Vocal") and bars(out, "Ins") == bars(abc, "Ins")
    assert aligner.score_words(out) == aligner._letters(" ".join(lyrics.splitlines()[1:3] + lyrics.splitlines()[5:7]
                                                                  + lyrics.splitlines()[9:10]))
    # Each section's words start in it: the chorus's first word is in the chorus.
    chorus = out.split("% chorus")[1].split("% verse")[0]
    assert next(line for line in chorus.splitlines() if line.startswith("w:"))[2:].split()[0] == "glow"
    # A score whose own sections are kept (not a MIDI import) is not cut.
    assert [line for line in aligner.align_lyrics_to_abc(abc, lyrics).splitlines() if line.startswith("% ")] == \
        ["% verse", "% outro"]

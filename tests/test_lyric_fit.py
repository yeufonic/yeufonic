"""Words set on the notes of a score whose sections are not the lyrics' sections.

A plan names its own sections and lyrics have their own headings, with cue lines such as
"[male voice]" among them, so the two seldom count the same.  The server (aligner.py) and the
piano roll (pianoroll.js) both then fit every line to the whole melody at once, and must agree:
these tests run both on one score."""
import json
import subprocess
from pathlib import Path

from app import aligner

STATIC = Path(__file__).resolve().parent.parent / "app" / "static"

HEAD = ('X:1\nT:\nM:4/4\nL:1/{unit}\nQ:1/4=96\nV: Vocal clef=treble name="Vocal Melody" snm="Vocal"\n'
        'V: Ins clef=treble name="Ins Melody" snm="Inst."\nK:C\n')
# One syllable to a word, and none the syllable splitter would divide, so a line is six notes' worth.
LINES = ["walk down the long white road", "count all the lamps we pass", "hold on to what you know",
         "keep time with slow grey ships", "sing it out loud and clear", "ring all the bells we own"]
# Cues among the headings, as a duet is written: two real sections, and four headings that are not.
WORDS = "\n".join(["[Verse 1]", "[male voice]", LINES[0], LINES[1], "", "[female voice]", LINES[2], LINES[3], "",
                   "[Chorus]", "[both voices]", LINES[4], LINES[5]])


def plan(unit: int) -> str:
    """Six phrases, one to a bar (six notes and a rest), in three sections of the plan's own naming."""
    step = unit // 8                                        # an eighth note, in this score's units
    bar = "".join(f"{note}{step}" for note in "CDEFGA") + f"z{2 * step}"
    out = [HEAD.format(unit=unit)]
    for name, chord in (("verse", "C"), ("verse", "F"), ("chorus", "G")):
        out.append(f'% {name}\nV: Vocal\n"{chord}"{bar}|"{chord}"{bar}|\nV: Ins\nZ2|\n')
    return "".join(out)


def bars_of_words(abc: str) -> list[list[str]]:
    """The words under each bar, from a score's w: lines."""
    out = []
    for line in abc.splitlines():
        if line.startswith("w:"):
            out.extend(bar.split() for bar in line[2:].strip().rstrip("|").split("|"))
    return out


def in_the_roll(abc: str, lyrics: str) -> dict:
    """The piano roll matching these lyrics to this score, and the server's answer read by the same roll."""
    page = (STATIC / "app.js").read_text(encoding="utf-8")
    cues = page[page.index("var VOICE_WORDS"):page.index("/* The tick is offered once")]
    script = (
        "const fs = require('fs'); const d = JSON.parse(fs.readFileSync(0, 'utf8'));"
        + cues + ";"
        # the roll looks for the page's cue reader on the window, which under node is what it exports
        "const P = require(%s); P.hasVoiceCues = hasVoiceCues;"
        "function sung(model) { return model.notes.filter(n => n.voice === 'Vocal' && n.lyric).sort((a, b) => a.startTick - b.startTick)"
        "  .map(n => [n.startTick * 16 / model.unitLength, n.lyric]); }"
        "P.PianoRoll.model = P.parseAbc(d.abc); P.PianoRoll.listeners = []; P.PianoRoll.renderAll = function () {};"
        "P.PianoRoll.matchSongLyrics(d.lyrics, true);"
        "console.log(JSON.stringify({ roll: sung(P.PianoRoll.model), server: sung(P.parseAbc(d.server)),"
        "  sections: P.PianoRoll.model.sections.map(s => s.text), abc: P.serializeToAbc(P.PianoRoll.model) }));"
        % json.dumps(str(STATIC / "pianoroll.js")))
    data = {"abc": abc, "lyrics": lyrics, "server": aligner.align_lyrics_to_abc(abc, lyrics)}
    res = subprocess.run(["node", "-e", script], input=json.dumps(data), capture_output=True, text=True, check=True)
    return json.loads(res.stdout)


# ------------------------------------------------------------------ the server
def test_a_cue_line_is_not_a_section_of_the_lyrics():
    sections = aligner.sung_sections(WORDS)
    assert [(s["name"], s["lines"]) for s in sections] == [("Verse 1", LINES[:4]), ("Chorus", LINES[4:])]
    # a direction that names no voice is still a block of its own, as it was
    assert [s["name"] for s in aligner.sung_sections("[strings]\none two\n[full orchestra]\nthree four")] == ["strings", "full orchestra"]
    # and cues with no section above them are one run of lines
    assert [(s["name"], len(s["lines"])) for s in aligner.sung_sections("[male voice]\na b\n[female voice]\nc d")] == [("", 2)]


def test_every_line_starts_its_own_phrase_whatever_unit_the_score_counts_in():
    for unit in (32, 16, 8):
        aligned = aligner.align_lyrics_to_abc(plan(unit), WORDS)
        assert bars_of_words(aligned) == [line.split() for line in LINES], unit


def test_the_first_sung_phrase_gets_the_first_line_when_a_heading_is_followed_by_a_cue():
    aligned = aligner.align_lyrics_to_abc(plan(32), WORDS)
    assert bars_of_words(aligned)[0] == LINES[0].split()
    assert aligned.count("\nw:") == 3                       # every sung line of the score has its words


def test_lengths_written_as_fractions_and_bars_of_rest_keep_their_place():
    score = (HEAD.format(unit=8) + "% verse\nV: Vocal\n"
             '"C"C/2D/2E/2F/2 G/2A/2B/2c/2 z4|Z2|"F"c/D/E/F/ G/A/B/c/ z4|\nV: Ins\nZ4|\n')
    aligned = aligner.align_lyrics_to_abc(score, "one two three four five six strong eight\nnine ten some more words in a line")
    assert bars_of_words(aligned) == [["one", "two", "three", "four", "five", "six", "strong", "eight"], [],
                                      ["nine", "ten", "some", "more", "words", "in", "a", "line"]]


def test_a_field_written_in_a_line_is_not_a_note():
    score = plan(16).replace('% chorus\nV: Vocal\n"G"', '% chorus\nV: Vocal\n[M:4/4]"G"')
    assert bars_of_words(aligner.align_lyrics_to_abc(score, WORDS)) == [line.split() for line in LINES]


# ------------------------------------------------------------------ the piano roll
def test_the_roll_sets_the_words_where_the_server_does():
    for unit in (32, 16):
        out = in_the_roll(plan(unit), WORDS)
        assert out["roll"] == out["server"] and len(out["roll"]) == 36, unit
        assert [word for _, word in out["roll"]] == " ".join(LINES).split()
        # each line on its own bar: a bar is sixteen sixteenths, and a line is six eighths from its start
        assert [at for at, _ in out["roll"]] == [bar * 16 + note * 2 for bar in range(6) for note in range(6)]


def test_the_roll_leaves_the_plans_sections_as_the_plan_named_them():
    out = in_the_roll(plan(32), WORDS)
    assert out["sections"] == ["% verse", "% verse", "% chorus"]
    assert bars_of_words(out["abc"])[0] == LINES[0].split()


def test_the_roll_and_the_server_agree_when_the_words_outrun_the_tune():
    long_words = "\n".join(["[Verse 1]", "[male voice]"] + LINES + ["[female voice]"] + LINES + ["[Chorus]"] + LINES)
    out = in_the_roll(plan(32), long_words)
    assert out["roll"] == out["server"]
    assert [word for _, word in out["roll"]][:6] == LINES[0].split()        # the start is where it should be


def test_a_heading_with_a_cue_under_it_does_not_take_a_section_of_the_score_for_itself():
    """Three headings and three sections of the score, but one heading is a cue: counted as a section, the
    first heading had no lines of its own and the first sung phrase was left without words."""
    words = "\n".join(["[Verse 1]", "[male voice]"] + LINES[:4] + ["[Chorus]"] + LINES[4:])
    assert bars_of_words(aligner.align_lyrics_to_abc(plan(32), words)) == [line.split() for line in LINES]
    out = in_the_roll(plan(32), words)
    assert out["roll"] == out["server"]
    assert [word for _, word in out["roll"]][:6] == LINES[0].split() and out["roll"][0][0] == 0


def test_the_roll_and_the_server_hold_the_same_notes_when_a_line_is_shorter_than_its_phrase():
    """Short and long notes, and fewer syllables than notes: which notes are held is the fitting's choice."""
    bar = "C2D2E4F2G2A4B8z8"                                 # seven notes of three lengths, then a rest
    score = HEAD.format(unit=32) + "".join(
        f'% {name}\nV: Vocal\n"C"{bar}|"F"{bar}|\nV: Ins\nZ2|\n' for name in ("verse", "verse", "chorus"))
    words = "\n".join(["[Verse 1]"] + [" ".join(line.split()[:4]) for line in LINES[:4]] + ["[Chorus]", "sing loud", "ring all the bells we own"])
    out = in_the_roll(score, words)
    assert out["roll"] == out["server"] and len(out["roll"]) == 4 * 4 + 2 + 6
    assert [at for at, _ in out["roll"]][:5] == [0, 1, 2, 8, 16]        # a line's last word is on the note the phrase rests after


def test_matching_the_lyrics_never_adds_sections_to_the_score():
    """One long section in the score and two headings in the lyrics: the roll divides the section at a pause to
    share the words out, and that division is its own working, not a change to the song."""
    bar = "".join(f"{note}4" for note in "CDEFGA") + "z8"
    score = HEAD.format(unit=32) + "% verse\nV: Vocal\n" + "\n".join('"C"' + "|".join([bar] * 2) + "|" for _ in range(7)) + "\nV: Ins\nZ14|\n"
    lines = [LINES[n % 6] for n in range(14)]
    words = "\n".join(["[Verse 1]"] + lines[:7] + ["[Chorus]"] + lines[7:])
    out = in_the_roll(score, words)
    assert out["sections"] == ["% verse"]
    assert out["abc"].count("\n%") == 1 and bars_of_words(out["abc"]) == [line.split() for line in lines]
    assert out["roll"] == out["server"]


def test_sections_that_count_the_same_are_still_matched_one_to_one():
    words = "\n".join(["[Verse 1]", LINES[0], LINES[1], "[Verse 2]", LINES[2], LINES[3], "[Chorus]", LINES[4], LINES[5]])
    out = in_the_roll(plan(32), words)
    assert [word for _, word in out["roll"]] == " ".join(LINES).split()
    assert [at for at, _ in out["roll"]][::6] == [0, 16, 32, 48, 64, 80]


def test_empty_lyric_sections_and_stray_notes_do_not_shift_chorus_onto_verse():
    """#93: [Intro]/[Outro] headings with no sung words plus 1-note transcription bleeds in % interlude/% outro
    used to make the section counts coincide while shifted off by one, putting verse words on chorus and chorus
    words on verse."""
    step = 2
    bar = "".join(f"{note}{step}" for note in "CDEFGA") + f"z{2 * step}"
    score = (
        HEAD.format(unit=16)
        + '% intro\nV: Vocal\nz16|\nV: Ins\nZ1|\n'
        + f'% verse\nV: Vocal\n"C"{bar}|"C"{bar}|\nV: Ins\nZ2|\n'
        + f'% chorus\nV: Vocal\n"F"{bar}|"F"{bar}|\nV: Ins\nZ2|\n'
        + '% interlude\nV: Vocal\nz12 C4|\nV: Ins\nZ1|\n'
        + f'% verse\nV: Vocal\n"G"{bar}|"G"{bar}|\nV: Ins\nZ2|\n'
        + '% outro\nV: Vocal\nC4 z12|\nV: Ins\nZ1|\n'
    )
    words = "\n".join([
        "[Intro]", "",
        "[Verse 1]", LINES[0], LINES[1], "",
        "[Chorus]", LINES[2], LINES[3], "",
        "[Instrumental]", "(Guitar solo)", "",
        "[Verse 2]", LINES[4], LINES[5], "",
        "[Outro]", "",
    ])
    assert [s["name"] for s in aligner.sung_sections(words)] == ["Verse 1", "Chorus", "Verse 2"]
    out = in_the_roll(score, words)
    assert out["roll"] == out["server"]
    # Bar 0 = intro (no words); bar 1-2 = verse 1 (ticks 16..47); bar 3-4 = chorus (ticks 48..79);
    # bar 5 = interlude stray note (no words, tick 92); bar 6-7 = verse 2 (ticks 96..127); bar 8 = outro stray note.
    assert [w for t, w in out["roll"] if 16 <= t < 48] == " ".join(LINES[:2]).split()
    assert [w for t, w in out["roll"] if 48 <= t < 80] == " ".join(LINES[2:4]).split()
    assert [w for t, w in out["roll"] if 80 <= t < 96] == []
    assert [w for t, w in out["roll"] if 96 <= t < 128] == " ".join(LINES[4:6]).split()
    assert [w for t, w in out["roll"] if t >= 128] == []


def test_stray_intro_note_does_not_steal_first_syllable_when_section_counts_differ():
    """When score and lyric section counts differ (global DP path), a stray 1-note bleed in % intro
    must still receive no words so the first word starts in % verse."""
    step = 2
    bar = "".join(f"{note}{step}" for note in "CDEFGA") + f"z{2 * step}"
    score = (
        HEAD.format(unit=16)
        + '% intro\nV: Vocal\nC4 z12|z16|\nV: Ins\nZ2|\n'
        + f'% verse\nV: Vocal\n"C"{bar}|"C"{bar}|"F"{bar}|"F"{bar}|\nV: Ins\nZ4|\n'
        + f'% chorus\nV: Vocal\n"G"{bar}|"G"{bar}|\nV: Ins\nZ2|\n'
    )
    words = "\n".join([
        "[Intro]", "",
        "[Verse]", LINES[0], LINES[1],
        "[Pre-Chorus]", LINES[2], LINES[3],
        "[Chorus]", LINES[4], LINES[5],
        "[Outro]", "",
    ])
    out = in_the_roll(score, words)
    assert out["roll"] == out["server"]
    assert [w for t, w in out["roll"] if t < 32] == []
    assert out["roll"][0] == [32, LINES[0].split()[0]]


def test_words_sung_just_before_a_sections_bar_line_are_that_sections():
    """A chorus often opens with a pickup: "Bring it | home".  Its first words go on those notes, not a phrase late."""
    score = (HEAD.format(unit=8) + "% verse\nV: Vocal\n"
             f'"C"CDEFGAz2|"F"CDEFGAz2|"G"z4GGGG|\nV: Ins\nZ3|\n% chorus\nV: Vocal\n"C"AAz6|"F"CDEFGAz2|\nV: Ins\nZ2|\n')
    words = "\n".join(["[Verse]", LINES[0], LINES[1], "[Chorus]", LINES[2], LINES[3]])
    got = in_the_roll(score, words)
    assert got["roll"] == got["server"]
    assert [w for _, w in got["roll"]] == " ".join(LINES[:4]).split()
    assert [t for t, w in got["roll"] if w == "hold"] == [2 * 16 + 8]
    # Notes that end a phrase of the verse, with a rest before the line, stay the verse's own.
    kept = score.replace('"G"z4GGGG|', '"G"GGGGz4|').replace('"F"CDEFGAz2|"G"', '"F"CDz6|"G"')
    got = in_the_roll(kept, "\n".join(["[Verse]", LINES[0], LINES[1], "[Chorus]", LINES[2] + " now then"]))
    assert got["roll"] == got["server"] and [t for t, w in got["roll"] if w == "hold"] == [3 * 16]

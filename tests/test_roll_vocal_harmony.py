"""Notes stacked in the piano roll's Vocal lane (#87): a harmony note written over the tune took a word of its own
in the score's w: line, though a chord is one note of the score, so every later word moved a note along; and a note
still sounding when the next began was laid end to end with it, so the bar ran past its length."""
import json
import subprocess
from pathlib import Path

from app import aligner, score

PIANOROLL_JS = Path(__file__).resolve().parent.parent / "app" / "static" / "pianoroll.js"

HEAD = ('X:1\nT:\nM:4/4\nL:1/16\nQ:1/4=90\nV: Vocal clef=treble name="Vocal Melody" snm="Vocal"\n'
        'V: Ins clef=treble name="Ins Melody" snm="Inst."\nK:C\n')
TUNE = HEAD + '% verse\nV: Vocal\n"C"C4D4E4F4|"G"G4A4G4z4|\nw: Lan- terns on the | wa- ter glow |\nV: Ins\nZ2|\n'
WORDS = "[Verse]\nLanterns on the water glow\n"


def roll(abc: str, edit: str) -> dict:
    """The score read into the roll, changed by `edit` (JS on `m`, the model), and written out again."""
    script = (f"const P = require({json.dumps(str(PIANOROLL_JS))});"
              f"const m = P.parseAbc({json.dumps(abc)}); {edit};"
              "const out = P.serializeToAbc(m); const back = P.parseAbc(out);"
              "console.log(JSON.stringify({abc: out, words: back.notes.filter(n => n.voice === 'Vocal')"
              ".sort((a, b) => a.startTick - b.startTick || a.pitch - b.pitch).map(n => [n.startTick, n.pitch, n.lyric])}));")
    return json.loads(subprocess.run(["node", "-e", script], capture_output=True, text=True, check=True).stdout)


def harmony(start: int, pitch_up: int, length: int | None = None) -> str:
    """A note added a few steps above the tune's note at `start`, with the same word, as a harmony is written."""
    return (f"(() => {{ const t = m.notes.find(n => n.voice === 'Vocal' && n.startTick === {start});"
            f" m.notes.push(Object.assign({{}}, t, {{id: 9000 + {start}, pitch: t.pitch + {pitch_up},"
            f" durationTicks: {length if length is not None else 't.durationTicks'}}})); }})()")


def w_words(abc: str) -> list[str]:
    return [tok for line in abc.splitlines() if line.startswith("w:") for tok in line[2:].replace("|", " ").split()]


def test_a_stacked_harmony_takes_no_word_of_its_own():
    out = roll(TUNE, harmony(4, 3) + ";" + harmony(8, 3))
    assert w_words(out["abc"]) == w_words(TUNE)
    assert "[DF]4" in out["abc"] and "[EG]4" in out["abc"]
    # read back, both notes of a chord carry its word, and every later word is where it was
    words = {(s, p): w for s, p, w in out["words"]}
    assert words[(4, 62)] == words[(4, 65)] == "terns"
    assert words[(16, 67)] == "wa-"
    # so the score still sings its lyrics, and Render keeps its words where they are
    assert aligner.score_has_words_for(out["abc"], WORDS)


def test_an_overlapping_note_never_makes_a_bar_too_long():
    # a harmony note held over the next two notes of the tune
    out = roll(TUNE, harmony(4, 3, 12))
    assert score.problems(out["abc"]) == []
    assert score.estimate(out["abc"]) == score.estimate(roll(TUNE, "")["abc"])
    assert w_words(out["abc"]) == w_words(TUNE)


def test_the_harmony_lane_is_written_a_line_per_stacked_note_and_never_reaches_the_engine():
    from app import writtenharmony
    # A note held under two moving ones, all in the Harmony lane.
    lane = ("m.notes.push({id: 1, voice: 'Harmony', pitch: 64, startTick: 0, durationTicks: 8, lyric: ''},"
            " {id: 2, voice: 'Harmony', pitch: 67, startTick: 0, durationTicks: 4, lyric: ''},"
            " {id: 3, voice: 'Harmony', pitch: 69, startTick: 4, durationTicks: 4, lyric: ''})")
    out = roll(TUNE, lane)
    assert "V: Harmony\n" in out["abc"] and "V: Harmony2\n" in out["abc"]
    assert w_words(out["abc"]) == w_words(TUNE) and score.problems(out["abc"]) == []
    written = sorted((n["start"], n["length"], n["pitch"]) for n in writtenharmony.read(out["abc"]).written())
    assert written == [(0, 4, 67), (0, 8, 64), (4, 4, 69)]
    # Read back into the roll, the lines are one Harmony voice again.
    again = json.loads(subprocess.run(["node", "-e", (
        f"const P = require({json.dumps(str(PIANOROLL_JS))}); const m = P.parseAbc({json.dumps(out['abc'])});"
        "console.log(JSON.stringify({voices: m.voices, lane: m.notes.filter(n => n.voice === 'Harmony').length}))")],
        capture_output=True, text=True, check=True).stdout)
    assert again == {"voices": ["Vocal", "Ins", "Harmony"], "lane": 3}
    # The engine is given the score as it was before the lane was written.
    assert writtenharmony.without(out["abc"]).strip() == roll(TUNE, "")["abc"].strip()
    # With its notes taken off, the lane is gone from the score.
    assert "Harmony" not in roll(TUNE, lane + "; m.notes = m.notes.filter(n => n.voice !== 'Harmony')")["abc"]


def test_notes_stacked_on_the_tune_move_to_the_harmony_lane():
    out = roll(TUNE, harmony(4, 3) + ";" + harmony(8, 3, 12) +
               "; P.PianoRoll.moveStackedToHarmony.call({model: m, commitEdit: function () {}})")
    assert w_words(out["abc"]) == w_words(TUNE)
    assert [p for _, p, _ in out["words"]] == [60, 62, 64, 65, 67, 69, 67]      # the tune, as it was
    from app import writtenharmony
    assert [(n["start"], n["pitch"]) for n in writtenharmony.read(out["abc"]).written()] == [(4, 65), (8, 67)]


def test_a_lane_note_written_twice_is_one_note():
    from app import writtenharmony
    twice = ("m.notes.push({id: 1, voice: 'Harmony', pitch: 64, startTick: 0, durationTicks: 4, lyric: ''},"
             " {id: 2, voice: 'Harmony', pitch: 64, startTick: 0, durationTicks: 8, lyric: ''})")
    out = roll(TUNE, twice)
    again = json.loads(subprocess.run(["node", "-e", (
        f"const P = require({json.dumps(str(PIANOROLL_JS))}); const m = P.parseAbc({json.dumps(out['abc'])});"
        "console.log(JSON.stringify(m.notes.filter(n => n.voice === 'Harmony').map(n => [n.startTick, n.durationTicks, n.pitch])))")],
        capture_output=True, text=True, check=True).stdout)
    assert again == [[0, 8, 64]]
    assert [(n["length"], line) for n, line in writtenharmony.lines(writtenharmony.read(out["abc"]).written())] == [(8, 0)]

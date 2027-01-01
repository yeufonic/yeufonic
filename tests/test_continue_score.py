"""Continue, in the piano roll: what is written stays note for note, and the planner writes the rest."""
import asyncio
import json
import re

import pytest

from app import composer, jobs, score
from test_pianoroll import CHORDED, _roll

WORDS = "[Verse]\nPaper boats along the gutter\n[male voice]\nCarried off before the rain\n\n[Chorus]\nCarry on without me\n\n[Verse]\nWinter folded up the garden\n\n[Chorus]\nCarry on without me"
HEAD = 'X:1\nT:Mine\nM:4/4\nL:1/16\nQ:1/4=96\nV: Vocal\nV: Ins\nV: Harmony\nK:G\n'
ONE = 'V: Vocal\n"G"B3AG4A3Bd4|"Em"e6d2B8|\nw: Pa- per boats a- long the | gut- ter _ |\nV: Ins\nZ2|\nV: Harmony\nd16|g16|\n'


def test_the_start_is_held_as_the_planner_writes_a_score():
    got = composer.opening_of(HEAD + "% Verse 1\n" + ONE, WORDS)
    assert got.text.startswith("X:1\nT:\nM:4/4\nL:1/16\nQ:1/4=96\n") and "K:G\n% verse\nV: Vocal\n" in got.text
    assert "Harmony" not in got.text and "w:" not in got.text and got.text.endswith('V: Ins\nZ2|\n')
    assert got.sections == ["verse", "chorus", "verse", "chorus"] and got.bpm == 96      # 9 notes for 15 syllables: still the verse


def test_a_section_that_is_over_is_closed_with_the_next_ones_name():
    assert composer.opening_of(HEAD + "% verse\n" + ONE, WORDS, section_over=True).text.endswith("Z2|\n% chorus\n")
    sung = composer.opening_of(HEAD + "% verse\n" + ONE + ONE, WORDS)                    # a note for every syllable of it
    assert sung.text.endswith("% chorus\n") and sung.sections == ["verse", "chorus", "verse", "chorus"]
    both = composer.opening_of(HEAD + "% intro\n" + ONE + "% verse\n" + ONE + "% chorus\n" + ONE, WORDS)
    assert both.sections == ["intro", "verse", "chorus", "verse", "chorus"] and both.text.endswith("% verse\n")
    with pytest.raises(composer.NothingToWrite):
        composer.opening_of(HEAD + "".join(f"% {n}\n" + ONE for n in ("verse", "chorus", "verse", "chorus")), WORDS)


def test_a_start_nobody_named_is_the_words_first_section():
    got = composer.opening_of(HEAD + "% intro\n" + ONE, WORDS, unnamed=True)
    assert "% verse\n" in got.text and "intro" not in got.text and got.sections[0] == "verse"


def test_a_tune_with_no_chords_is_given_some_and_nothing_at_all_is_refused():
    bare = re.sub(r'"[^"]*"', "", HEAD + "% verse\n" + ONE)
    assert score.CHORD.search(composer.opening_of(bare, WORDS).text)
    with pytest.raises(composer.NoChords):
        composer.opening_of(HEAD + "% verse\nV: Vocal\nz16|z16|\nV: Ins\nc16|d16|\n", WORDS)
    with pytest.raises(ValueError, match="lyrics first"):
        composer.opening_of(HEAD + "% verse\n" + ONE, "  \n")


def test_an_instrumental_is_carried_on_by_its_structure():
    got = composer.opening_of(HEAD + '% intro\nV: Vocal\n"G"z16|"Em"z16|\nV: Ins\nG16|E16|\n', "[intro]\n[verse]\n[outro]", tune_only=True)
    assert got.sections == ["intro", "verse", "outro"] and got.text.endswith("G16|E16|\n")


def _asked(client, **more):
    res = client.post("/api/score/continue", json={"title": "Boats", "style": "folk pop", "lyrics": WORDS, "abc": HEAD + "% verse\n" + ONE, **more})
    assert res.status_code == 200, res.text
    return jobs.CARRIES[res.json()["id"]]


def _finished(record, abc):
    record["status"] = "running"
    job = {"status": {"status_str": "success"}, "outputs": {"3": {"text": [abc]}}, "prompt": [0, "p", jobs.build_plan_graph(record)]}
    asyncio.run(jobs._finish("carry", record["id"], record, job, 0.0))
    return record


def _rest(record, notes="BABABABA"):
    bar = "".join(f"{n}2" for n in notes) + "|"
    return record["opening"] + f"V: Vocal\n{bar}{bar}\n" + "".join(
        f'% {name}\nV: Vocal\n"G"{bar}"C"{bar}"D"{bar}"G"{bar}\nV: Ins\nZ4|\n' for name in record["opening_sections"][1:])


def test_the_planner_is_held_to_the_start_and_writes_the_sections_that_are_left(client):
    record = _asked(client)
    node = jobs.build_plan_graph(record)["2"]
    assert node["class_type"] == jobs.HARMONY_NODE and node["inputs"]["hook_head"] == record["opening"]
    assert not node["inputs"].get("hook_body") and node["inputs"]["follow_sections"] == "verse,chorus,verse,chorus"
    assert node["inputs"]["temperature"] == jobs.PLAN_VARIETY["lively"]["temperature"] and "96 BPM" in node["inputs"]["style"]
    assert jobs.build_plan_graph(_asked(client, variety="calm"))["2"]["inputs"]["temperature"] == jobs.PLAN_VARIETY["calm"]["temperature"]
    _finished(record, _rest(record))
    got = client.get(f"/api/score/continue/{record['id']}").json()
    assert got["status"] == "done" and got["abc"].startswith(record["opening"])
    assert not [t for t in client.get("/api/takes").json() if t["title"] == "Boats"]      # it is the roll's, and no take


def test_a_rest_that_came_out_wrong_is_written_again_and_then_said(client):
    record = _asked(client)
    seed = record["seed"]
    _finished(record, _rest(record).replace("B3A", "B4", 1))                   # the start was not kept
    assert record["status"] == "queued" and record["seed"] != seed
    _finished(record, "X:1\nK:C\n")
    assert record["status"] == "queued"
    _finished(record, "X:1\nK:C\n")
    got = client.get(f"/api/score/continue/{record['id']}").json()
    assert got["status"] == "failed" and "Press Continue again" in got["error"]


def test_a_section_with_no_room_for_its_words_is_written_again(client):
    record = _asked(client)
    assert record["wanted"][0] >= 14 and len(record["wanted"]) == 4             # the verse begun is judged with what was kept of it
    full = _rest(record)
    last = full.rindex("% verse\n")
    thin = full[:last] + '% verse\nV: Vocal\n"G"B16|"C"c16|\nV: Ins\nZ2|\n' + full[full.index("% chorus\n", last):]
    _finished(record, thin)
    assert record["status"] == "queued"
    _finished(record, full)
    assert record["status"] == "done" and record["abc"] == full
    never = _asked(client)                                                      # three thin ones: the fullest of them, not nothing
    for text in (thin, "X:1\nK:C\n", thin):
        _finished(never, text)
    assert never["status"] == "done" and never["abc"] == thin


def test_it_can_be_stopped_while_it_waits_and_says_what_it_needs(client, monkeypatch):
    record = _asked(client)
    assert client.post(f"/api/score/continue/{record['id']}/cancel").json() == {"cancelled": True}
    assert client.get(f"/api/score/continue/{record['id']}").json()["error"] == "cancelled"
    full = HEAD + "".join(f"% {n}\n" + ONE for n in ("verse", "chorus", "verse", "chorus"))
    res = client.post("/api/score/continue", json={"lyrics": WORDS, "abc": full})
    assert res.status_code == 400 and "already" in res.json()["detail"]
    monkeypatch.setattr(jobs.ENGINE, "options_loaded", True)
    monkeypatch.setattr(jobs.ENGINE, "options", {**jobs.ENGINE.options, "hook": False})
    assert client.post("/api/score/continue", json={"lyrics": WORDS, "abc": HEAD + "% verse\n" + ONE}).status_code == 400


# ------------------------------------------------ the roll
def _kept(playhead: int, raw: str = CHORDED) -> dict:
    got = _roll(f"PianoRoll.playheadTick = {playhead}; const bars = PianoRoll.barsKept(); const k = PianoRoll.keptPart(bars); "
                "console.error(''); PianoRoll.copied = { count: [k, PianoRoll.singsAtOnce()] };", raw)["copied"]
    return {**got[0], "atOnce": got[1]}


def test_the_playhead_says_how_much_stays():
    assert [_kept(tick)["bars"] for tick in (0, 30, 34, 70, 80, 90, 500)] == [6, 2, 2, 4, 5, 6, 6]
    two = _kept(32)
    assert two["abc"].count("|") == 4 and '"C"c8"Am"d8|e16|' in two["abc"] and "f16" not in two["abc"]
    assert not two["unnamed"] and not two["sectionOver"] and two["atOnce"]
    held = _kept(16, CHORDED.replace("c8\"Am\"d8|e16|", "c8\"Am\"d8-|d16|"))
    assert "d8|" in held["abc"] and "d8-" not in held["abc"]                     # a note held over the line ends at it


def test_the_rest_takes_the_place_of_what_was_after_and_leaves_the_start_alone():
    start, _, _ = CHORDED.partition('|c16|d16|')
    whole = start + '|\nV: Ins\nC16|D16|E16|F16|\n% chorus\nV: Vocal\n"Dm"d4f4a8|"G"g16|\nV: Ins\nZ2|\n'
    got = _roll("PianoRoll.model.notes.push({id: 900, voice: 'Harmony', pitch: 79, startTick: 0, durationTicks: 8});"
                "PianoRoll.model.notes.find(n => n.voice === 'Vocal').lyric = 'mine';"
                f"PianoRoll.landRest({json.dumps(whole)}, 4, '[Verse]\\none two three four five six\\n[Chorus]\\nred blue green gold');", CHORDED)
    assert [n[:3] for n in got["vocal"]] == [[0, 72, 8], [8, 74, 8], [16, 76, 16], [32, 77, 16], [48, 79, 8], [56, 81, 8],
                                             [64, 74, 4], [68, 77, 4], [72, 81, 8], [80, 79, 16]]
    assert [n[3] for n in got["vocal"]] == ["mine", "", "", "", "", "", "red", "blue", "green", "gold"]       # the words already placed stay as they were
    assert [n[0] for n in got["ins"]] == [0, 16, 32, 48] and got["harmony"] == [[0, 79, 8, ""]] and got["unique"] and got["playhead"] == 64
    assert got["chords"] == [[0, "C"], [8, "Am"], [32, "F"], [48, "G"], [56, "G7"], [64, "Dm"], [80, "G"]] and "% chorus" in got["abc"]


def test_a_lead_in_puts_two_bars_of_the_first_chord_before_everything():
    got = _roll("PianoRoll.addLeadIn(2);", CHORDED)
    plain = _roll("", CHORDED)
    assert [[n[0] - 32, n[1], n[2]] for n in got["vocal"]] == [n[:3] for n in plain["vocal"]]
    assert got["chords"] == [[0, "C"], [16, "C"]] + [[t + 32, c] for t, c in plain["chords"]]
    assert [line for line in got["abc"].splitlines() if line.startswith("%")] == ["% intro", "% verse"]
    assert _kept(0, got["abc"])["atOnce"] is False
    minor = _roll("PianoRoll.addLeadIn(2);", "X:1\nT:\nM:3/4\nL:1/16\nQ:1/4=100\nV: Vocal\nV: Ins\nK:F#m\n% verse\nV: Vocal\nf12|a12|f12|a12|\nV: Ins\nZ4|\n")
    assert [c[1] for c in minor["chords"]] == ["F#m", "F#m"] and minor["vocal"][0][0] == 24


def test_a_section_with_far_too_few_notes_or_far_too_many_for_its_words_is_not_full():
    of = lambda *bars: HEAD + "".join(f"% {name}\n" + ONE * n for name, n in zip(("verse", "chorus"), bars))       # nine notes each
    assert composer.fullness(of(2, 3), [15, 20]) == 1.0
    assert composer.fullness(of(1, 3), [15, 20]) == pytest.approx(9 / 15)
    assert composer.fullness(of(2, 5), [15, 20]) == pytest.approx(40 / 45)               # drawn out, and still a chorus
    assert composer.fullness(of(2, 8), [15, 20]) < jobs.CARRY_FULL                       # the same lines again and again, with no words
    assert composer.fullness(of(2, 4), [15, 5]) == 1.0                                   # one short line, sung over and over
    assert composer.fullness(of(2, 8), [15, 0]) == 1.0                                   # a part that is not this one's to judge

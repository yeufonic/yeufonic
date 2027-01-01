"""Tests for the visual Piano Roll / MIDI editor and ABC bidirectional conversion."""
import json
import subprocess
from pathlib import Path

from app import score

PIANOROLL_JS = Path(__file__).resolve().parent.parent / "app" / "static" / "pianoroll.js"


def run_node_script(js_code: str) -> dict:
    """Run a small JS snippet importing pianoroll.js and return parsed JSON result."""
    script = f"""
    const {{ parseAbc, serializeToAbc, abcNoteToMidi, midiToAbcNote, midiToNoteName, isFlatKey, getKeyAccidentals, PianoRoll, extractLyricsSections, tokenizeLyricLines, matchScoreSectionToLyricSection, splitWordSyllables, playClick, playChord, chordToMidiPitches, alignLinesToNotes, assignLyricsToVocalNotes }} = require({json.dumps(str(PIANOROLL_JS))});
    {js_code}
    """
    res = subprocess.run(["node", "-e", script], capture_output=True, text=True, check=True)
    return json.loads(res.stdout)


def test_abc_to_piano_roll_roundtrip():
    """Verify that an ABC score converts to Piano Roll model and serializes back without loss."""
    raw_abc = (
        "X:1\n"
        "T:Melody Test\n"
        "M:4/4\n"
        "L:1/16\n"
        "Q:1/4=128\n"
        "V: Vocal clef=treble name=\"Vocal Melody\" snm=\"Vocal\"\n"
        "V: Ins clef=treble name=\"Ins Melody\" snm=\"Inst.\"\n"
        "K:C\n"
        "% intro\n"
        "V: Vocal\n"
        "\"C\"z4 c4 d4 e4 | \"G\"d8 \"C\"c8 | \"F\"a4 g4 f4 e4 | \"C\"c16 |\n"
        "V: Ins\n"
        "\"C\"C8 E8 | \"G\"G8 C8 | \"F\"F8 A8 | \"C\"C16 |\n"
    )

    js = f"""
    const input = {json.dumps(raw_abc)};
    const model = parseAbc(input);
    const output = serializeToAbc(model);
    console.log(JSON.stringify({{
        noteCount: model.notes.length,
        voices: model.voices,
        sections: model.sections,
        chords: model.chords,
        outputAbc: output
    }}));
    """
    data = run_node_script(js)

    assert data["noteCount"] == 17
    assert "Vocal" in data["voices"] and "Ins" in data["voices"]
    assert len(data["sections"]) >= 1
    assert len(data["chords"]) >= 4

    out_abc = data["outputAbc"]
    assert score.problems(out_abc) == []
    est_orig = score.estimate(raw_abc)
    est_out = score.estimate(out_abc)
    assert est_orig == est_out
    assert est_out["bars"] == 4
    assert est_out["bpm"] == 128


def test_piano_roll_note_editing():
    """Verify modifying note pitch, timing, duration, adding and deleting notes in Piano Roll."""
    raw_abc = (
        "X:1\n"
        "M:4/4\n"
        "L:1/16\n"
        "Q:1/4=120\n"
        "K:C\n"
        "% intro\n"
        "V: Vocal\n"
        "\"C\"c4 d4 e4 f4 | \"G\"g16 | \"Am\"a8 e8 | \"F\"f16 |\n"
        "V: Ins\n"
        "z16 | z16 | z16 | z16 |\n"
    )

    js = f"""
    const input = {json.dumps(raw_abc)};
    const model = parseAbc(input);

    // 1. Move pitch of first note (C5/72 -> D5/74)
    model.notes[0].pitch = 74;

    // 2. Lengthen second note from 4 ticks to 6 ticks
    model.notes[1].durationTicks = 6;

    // 3. Shift third note later by 2 ticks
    model.notes[2].startTick += 2;
    model.notes[2].durationTicks = 2;

    // 4. Delete fourth note
    model.notes.splice(3, 1);

    // 5. Add a new note in Ins voice at bar 1 (tick 16)
    model.notes.push({{
        id: 999,
        voice: 'Ins',
        pitch: 60,
        startTick: 16,
        durationTicks: 8
    }});

    const output = serializeToAbc(model);
    console.log(JSON.stringify({{ outputAbc: output }}));
    """
    data = run_node_script(js)
    edited_abc = data["outputAbc"]

    assert score.problems(edited_abc) == []
    est = score.estimate(edited_abc)
    assert est["bars"] == 4
    assert est["bpm"] == 120


def test_piano_roll_tied_notes_across_bars():
    """Verify notes crossing measure boundaries are tied with '-' in ABC and re-merged on read."""
    raw_abc = (
        "X:1\n"
        "M:4/4\n"
        "L:1/16\n"
        "Q:1/4=100\n"
        "K:C\n"
        "% intro\n"
        "V: Vocal\n"
        "\"C\"z16 | \"G\"z16 | \"F\"z16 | \"C\"z16 |\n"
        "V: Ins\n"
        "z16 | z16 | z16 | z16 |\n"
    )

    js = f"""
    const input = {json.dumps(raw_abc)};
    const model = parseAbc(input);

    // Create a note spanning across bar 0 into bar 1:
    // Starts at tick 12 of bar 0, lasts 20 ticks (ends at tick 16 of bar 1)
    model.notes.push({{
        id: 101,
        voice: 'Vocal',
        pitch: 65, // F4
        startTick: 12,
        durationTicks: 20
    }});

    const outAbc = serializeToAbc(model);
    const reparsed = parseAbc(outAbc);

    console.log(JSON.stringify({{
        outAbc: outAbc,
        reparsedNoteCount: reparsed.notes.length,
        firstNote: reparsed.notes[0]
    }}));
    """
    data = run_node_script(js)
    out_abc = data["outAbc"]

    assert "F4-" in out_abc or "f4-" in out_abc or "F" in out_abc
    assert score.problems(out_abc) == []

    # Verify re-parsing merges it back into one continuous 20-tick note
    assert data["reparsedNoteCount"] == 1
    assert data["firstNote"]["startTick"] == 12
    assert data["firstNote"]["durationTicks"] == 20
    assert data["firstNote"]["pitch"] == 65


def test_key_accidentals_flats_and_sharps():
    """Verify flat keys (F, Bb, Dm) and sharp keys (G, D, A) omit redundant key-signature accidentals
    and spell out-of-key accidentals cleanly using flats/sharps matching the key."""
    js = """
    const inputF = `X:1\\nM:4/4\\nL:1/16\\nQ:1/4=110\\nK:F\\n% intro\\nV: Vocal\\n\"F\"z16|\"Bb\"z16|\"C\"z16|\"F\"z16|\\nV: Ins\\nz16|z16|z16|z16|\\n`;
    const modelF = parseAbc(inputF);
    // Add in-key Bb4 (pitch 70) and out-of-key Eb4 (pitch 63)
    modelF.notes.push({ id: 1, voice: 'Vocal', pitch: 70, startTick: 0, durationTicks: 4 });
    modelF.notes.push({ id: 2, voice: 'Vocal', pitch: 63, startTick: 4, durationTicks: 4 });
    const outF = serializeToAbc(modelF);
    const pitchesF = parseAbc(outF).notes.filter(n => n.voice === 'Vocal').map(n => n.pitch);

    const inputG = `X:1\\nM:4/4\\nL:1/16\\nQ:1/4=110\\nK:G\\n% intro\\nV: Vocal\\n\"G\"z16|\"D\"z16|\"C\"z16|\"G\"z16|\\nV: Ins\\nz16|z16|z16|z16|\\n`;
    const modelG = parseAbc(inputG);
    // Add in-key F#4 (pitch 66) and out-of-key C#4 (pitch 61)
    modelG.notes.push({ id: 3, voice: 'Vocal', pitch: 66, startTick: 0, durationTicks: 4 });
    modelG.notes.push({ id: 4, voice: 'Vocal', pitch: 61, startTick: 4, durationTicks: 4 });
    const outG = serializeToAbc(modelG);
    const pitchesG = parseAbc(outG).notes.filter(n => n.voice === 'Vocal').map(n => n.pitch);

    console.log(JSON.stringify({ outF, pitchesF, outG, pitchesG }));
    """
    data = run_node_script(js)

    assert score.problems(data["outF"]) == []
    assert '"F"B4_E4' in data["outF"]
    assert data["pitchesF"] == [70, 63]

    assert score.problems(data["outG"]) == []
    assert '"G"F4^C4' in data["outG"]
    assert data["pitchesG"] == [66, 61]


def test_good_score_roundtrip_and_editing():
    """Verify that a real YuE2 plan (like GOOD in test_score) roundtrips with 0 problems."""
    good_abc = (
        'X:1\nT:\nM:4/4\nL:1/32\nQ:1/4=97\n'
        'V: Vocal clef=treble name="Vocal Melody" snm="Vocal"\n'
        'V: Ins clef=treble name="Ins Melody" snm="Inst."\nK:Dm\n'
        '% intro\nV: Vocal\n'
        '"Dm"d8f8a8z8|"Dm"z32|"Dm"z32|"Bbmaj7"z32|\n'
        'V: Ins\n'
        'Z|D2F2E2F2|D,4D,4|B,,4A,4|\n'
        'V: Vocal\n'
        '"Gm"z32|"Bm7b5"z32|"C7/Bb"z16"Bm7"z16|"Bm7"z32|\n'
    )
    assert score.problems(good_abc) == []
    est_orig = score.estimate(good_abc)

    js = f"""
    const input = {json.dumps(good_abc)};
    const model = parseAbc(input);
    const out = serializeToAbc(model);

    // Edit in piano roll: add a note in Vocal voice in bar 1
    model.notes.push({{
        id: 777,
        voice: 'Vocal',
        pitch: 62, // D4
        startTick: 32, // Bar 1 (since L:1/32 has 32 ticks per bar)
        durationTicks: 8
    }});
    const edited = serializeToAbc(model);

    console.log(JSON.stringify({{ out, edited }}));
    """
    data = run_node_script(js)

    assert score.problems(data["out"]) == []
    est_out = score.estimate(data["out"])
    assert est_out["bars"] == est_orig["bars"]
    assert est_out["bpm"] == est_orig["bpm"]

    assert score.problems(data["edited"]) == []
    est_edited = score.estimate(data["edited"])
    assert est_edited["bars"] == est_orig["bars"]


def test_piano_roll_transport_stepping():
    """Verify transport operations: stepNext, stepPrev (at boundary vs mid-bar), and rewindToStart."""
    js = """
    PianoRoll.model = parseAbc("X:1\\nM:4/4\\nL:1/16\\nQ:1/4=120\\nK:C\\n% intro\\nV: Vocal\\nz16|z16|z16|z16|\\n");
    PianoRoll.playheadTick = 0;

    // 1. Step forward 1 bar (16 ticks per bar in 4/4 with L:1/16)
    PianoRoll.stepNext();
    const tick1 = PianoRoll.playheadTick;

    // 2. Step forward another bar
    PianoRoll.stepNext();
    const tick2 = PianoRoll.playheadTick;

    // 3. Move playhead midway into bar 2 (tick 37)
    PianoRoll.seekTick(37);

    // 4. Stepping back while midway into bar 2 rewinds to the start of bar 2 (tick 32)
    PianoRoll.stepPrev();
    const tick3 = PianoRoll.playheadTick;

    // 5. Stepping back while at the start of bar 2 steps back to bar 1 (tick 16)
    PianoRoll.stepPrev();
    const tick4 = PianoRoll.playheadTick;

    // 6. Rewind to start returns to bar 0 (tick 0)
    PianoRoll.rewindToStart();
    const tick5 = PianoRoll.playheadTick;

    console.log(JSON.stringify({ tick1, tick2, tick3, tick4, tick5 }));
    """
    data = run_node_script(js)

    assert data["tick1"] == 16
    assert data["tick2"] == 32
    assert data["tick3"] == 32
    assert data["tick4"] == 16
    assert data["tick5"] == 0


def test_piano_roll_multi_selection_and_mass_deletion():
    """Verify multi-selection, select all, deselect, and mass deletion of selected notes."""
    js = """
    PianoRoll.model = parseAbc("X:1\\nM:4/4\\nL:1/16\\nQ:1/4=120\\nK:C\\n% intro\\nV: Vocal\\n\\"C\\"c4 d4 e4 f4 | \\"G\\"g16 |\\nV: Ins\\nz16|z16|\\n");
    PianoRoll.currentVoice = "Vocal";
    PianoRoll.clearSelection();

    const noteCountInitial = PianoRoll.model.notes.length; // 5 notes (c4, d4, e4, f4, g16)

    // 1. Select all in active voice
    PianoRoll.selectAll();
    const allSelectedCount = PianoRoll.selectedNoteIds.length;

    // 2. Clear selection
    PianoRoll.clearSelection();
    const hasSelAfterClear = PianoRoll.hasSelection();

    // 3. Select first 2 notes
    const id0 = PianoRoll.model.notes[0].id;
    const id1 = PianoRoll.model.notes[1].id;
    PianoRoll.selectNote(id0, false);
    PianoRoll.selectNote(id1, true); // add to selection
    const twoSelected = PianoRoll.selectedNoteIds.length;
    const is0Sel = PianoRoll.isNoteSelected(id0);
    const is1Sel = PianoRoll.isNoteSelected(id1);

    // 4. Delete selected notes (mass deletion)
    PianoRoll.deleteSelectedNotes();
    const countAfterDelete = PianoRoll.model.notes.length;
    const hasSelAfterDelete = PianoRoll.hasSelection();

    const outAbc = serializeToAbc(PianoRoll.model);

    console.log(JSON.stringify({
        noteCountInitial,
        allSelectedCount,
        hasSelAfterClear,
        twoSelected,
        is0Sel,
        is1Sel,
        countAfterDelete,
        hasSelAfterDelete,
        outAbc
    }));
    """
    data = run_node_script(js)

    assert data["noteCountInitial"] == 5
    assert data["allSelectedCount"] == 5
    assert data["hasSelAfterClear"] is False
    assert data["twoSelected"] == 2
    assert data["is0Sel"] is True
    assert data["is1Sel"] is True
    assert data["countAfterDelete"] == 3
    assert data["hasSelAfterDelete"] is False
    assert score.problems(data["outAbc"]) == []


def test_piano_roll_group_moving_and_gap_filling():
    """Verify selecting multiple notes and shifting them together across the timeline."""
    raw_abc = (
        "X:1\n"
        "M:4/4\n"
        "L:1/16\n"
        "Q:1/4=120\n"
        "K:C\n"
        "% intro\n"
        "V: Vocal\n"
        "\"C\"c4 d4 e4 f4 | \"G\"g4 a4 b4 c'4 |\n"
        "V: Ins\n"
        "z16 | z16 |\n"
    )
    js = f"""
    PianoRoll.model = parseAbc({json.dumps(raw_abc)});
    PianoRoll.currentVoice = "Vocal";

    // Delete notes 2 and 3 (e4, f4 at ticks 8 and 12)
    const id2 = PianoRoll.model.notes[2].id;
    const id3 = PianoRoll.model.notes[3].id;
    PianoRoll.selectedNoteIds = [id2, id3];
    PianoRoll.deleteSelectedNotes();

    // Select all the notes to the right of the gap (g4, a4, b4, c'4)
    PianoRoll.selectedNoteIds = [
        PianoRoll.model.notes[2].id,
        PianoRoll.model.notes[3].id,
        PianoRoll.model.notes[4].id,
        PianoRoll.model.notes[5].id
    ];

    // Shift them left by 8 ticks to close the gap
    const shiftTicks = -8;
    for (let i = 0; i < PianoRoll.model.notes.length; i++) {{
        const n = PianoRoll.model.notes[i];
        if (PianoRoll.isNoteSelected(n.id)) {{
            n.startTick += shiftTicks;
        }}
    }}

    const newStartTicks = PianoRoll.model.notes.map(n => n.startTick);
    const outAbc = serializeToAbc(PianoRoll.model);

    console.log(JSON.stringify({{
        newStartTicks,
        outAbc
    }}));
    """
    data = run_node_script(js)

    assert data["newStartTicks"] == [0, 4, 8, 12, 16, 20]
    assert score.problems(data["outAbc"]) == []


def test_abc_lyrics_parsing_and_serialization_roundtrip():
    """Verify that ABC with w: lyric lines parses syllables onto Vocal notes and roundtrips cleanly."""
    raw_abc = (
        "X:1\n"
        "T:Lyrics Test\n"
        "M:4/4\n"
        "L:1/16\n"
        "Q:1/4=120\n"
        "K:C\n"
        "% verse\n"
        "V: Vocal\n"
        "\"C\"C4 D4 E4 G4 | \"G\"G4 F4 E4 D4 | \"Am\"A4 G4 E4 D4 | \"F\"C16 |\n"
        "w: Hel- lo beau- ti- | ful morn- ing light | shin- ing so bright | _ |\n"
        "V: Ins\n"
        "\"C\"C16 | \"G\"G16 | \"Am\"A16 | \"F\"F16 |\n"
    )
    js = f"""
    const model = parseAbc({json.dumps(raw_abc)});
    const vocalNotes = model.notes.filter(n => n.voice === 'Vocal');
    const lyrics = vocalNotes.map(n => n.lyric);
    const outputAbc = serializeToAbc(model);
    const reparsed = parseAbc(outputAbc);
    const reparsedLyrics = reparsed.notes.filter(n => n.voice === 'Vocal').map(n => n.lyric);

    console.log(JSON.stringify({{
        lyrics,
        reparsedLyrics,
        outputAbc
    }}));
    """
    data = run_node_script(js)

    expected = ["Hel-", "lo", "beau-", "ti-", "ful", "morn-", "ing", "light", "shin-", "ing", "so", "bright", ""]
    assert data["lyrics"] == expected
    assert data["reparsedLyrics"] == expected
    assert "w: Hel- lo beau- ti- | ful morn- ing light | shin- ing so bright |" in data["outputAbc"]
    assert score.problems(data["outputAbc"]) == []


def test_piano_roll_edit_lyrics_and_distribution():
    """Verify setLyric updates single notes or distributes multiple words across notes."""
    raw_abc = (
        "X:1\n"
        "M:4/4\n"
        "L:1/16\n"
        "Q:1/4=120\n"
        "K:C\n"
        "% verse\n"
        "V: Vocal\n"
        "\"C\"C4 D4 E4 G4 | \"G\"G4 F4 E4 D4 |\n"
        "V: Ins\n"
        "z16 | z16 |\n"
    )
    js = f"""
    PianoRoll.model = parseAbc({json.dumps(raw_abc)});
    PianoRoll.currentVoice = "Vocal";
    const vocalNotes = PianoRoll.model.notes.filter(n => n.voice === 'Vocal');

    // 1. Single syllable edit
    PianoRoll.setLyric(vocalNotes[0].id, "Sing");

    // 2. Multi-syllable distribution starting at note 1
    PianoRoll.setLyric(vocalNotes[1].id, "to the morn- ing sun");

    const resultingLyrics = PianoRoll.model.notes.filter(n => n.voice === 'Vocal').map(n => n.lyric);
    const outAbc = serializeToAbc(PianoRoll.model);

    console.log(JSON.stringify({{
        resultingLyrics,
        outAbc
    }}));
    """
    data = run_node_script(js)

    assert data["resultingLyrics"][:6] == ["Sing", "to", "the", "morn-", "ing", "sun"]
    assert "w: Sing to the morn- | ing sun |" in data["outAbc"]
    assert score.problems(data["outAbc"]) == []


def test_piano_roll_match_song_lyrics():
    """Verify auto-matching song lyrics text to vocal melody notes section by section."""
    raw_abc = (
        "X:1\n"
        "M:4/4\n"
        "L:1/16\n"
        "Q:1/4=120\n"
        "K:C\n"
        "% verse\n"
        "V: Vocal\n"
        "\"C\"C4 D4 E4 G4 | \"G\"G4 F4 E4 D4 |\n"
        "V: Ins\n"
        "z16 | z16 |\n"
        "% chorus\n"
        "V: Vocal\n"
        "\"F\"A4 B4 c4 d4 | \"C\"e16 |\n"
        "V: Ins\n"
        "z16 | z16 |\n"
    )
    song_lyrics = (
        "[Verse]\n"
        "Walk-ing down the lone-ly ave-nue\n\n"
        "[Chorus]\n"
        "We are fly-ing high\n"
    )
    js = f"""
    PianoRoll.model = parseAbc({json.dumps(raw_abc)});
    PianoRoll.matchSongLyrics({json.dumps(song_lyrics)});

    const verseNotes = PianoRoll.model.notes.filter(n => n.voice === 'Vocal' && n.startTick < 32);
    const chorusNotes = PianoRoll.model.notes.filter(n => n.voice === 'Vocal' && n.startTick >= 32);
    const outAbc = serializeToAbc(PianoRoll.model);

    console.log(JSON.stringify({{
        verseLyrics: verseNotes.map(n => n.lyric),
        chorusLyrics: chorusNotes.map(n => n.lyric),
        outAbc
    }}));
    """
    data = run_node_script(js)

    assert data["verseLyrics"][:6] == ["Walk-", "ing", "down", "the", "lone-", "ly"]
    assert data["chorusLyrics"][:4] == ["We", "are", "fly-", "ing"]
    assert "w: Walk- ing down the | lone- ly ave- nue |" in data["outAbc"]
    assert "w: We are fly- ing | high |" in data["outAbc"]
    assert score.problems(data["outAbc"]) == []


def test_lyrics_move_and_delete_with_notes():
    """Verify moving or deleting notes updates lyric alignment and ABC serialization."""
    raw_abc = (
        "X:1\n"
        "M:4/4\n"
        "L:1/16\n"
        "Q:1/4=120\n"
        "K:C\n"
        "% verse\n"
        "V: Vocal\n"
        "\"C\"C4 D4 E4 G4 | \"G\"G4 F4 E4 D4 |\n"
        "w: Hel- lo beau- ti- | ful morn- ing light |\n"
        "V: Ins\n"
        "z16 | z16 |\n"
    )
    js = f"""
    PianoRoll.model = parseAbc({json.dumps(raw_abc)});
    PianoRoll.currentVoice = "Vocal";

    // Delete note with lyric 'beau-' (3rd note, index 2)
    const delId = PianoRoll.model.notes[2].id;
    PianoRoll.deleteNote(delId);

    // Move first note from tick 0 to tick 2
    PianoRoll.model.notes[0].startTick = 2;

    const outAbc = serializeToAbc(PianoRoll.model);
    const reparsed = parseAbc(outAbc);
    const remainingLyrics = reparsed.notes.filter(n => n.voice === 'Vocal').map(n => n.lyric);

    console.log(JSON.stringify({{
        remainingLyrics,
        outAbc
    }}));
    """
    data = run_node_script(js)

    assert "beau-" not in data["remainingLyrics"]
    assert data["remainingLyrics"] == ["Hel-", "lo", "ti-", "ful", "morn-", "ing", "light"]
    assert score.problems(data["outAbc"]) == []


def test_syllable_splitting():
    """Verify rule-based syllable hyphenation splits unhyphenated English words."""
    js = """
    console.log(JSON.stringify({
        walking: splitWordSyllables("walking"),
        avenue: splitWordSyllables("avenue"),
        tonight: splitWordSyllables("tonight"),
        manual: splitWordSyllables("walk-ing"),
        dont: splitWordSyllables("don't"),
        waited: splitWordSyllables("waited"),
        walked: splitWordSyllables("walked"),
        silentES: ["wakes", "times", "smiles", "there's", "lives"].map(w => splitWordSyllables(w).length),
        soundedES: ["dances", "boxes", "pages", "wishes", "horses", "tables"].map(w => splitWordSyllables(w).length)
    }));
    """
    data = run_node_script(js)
    assert data["walking"] == ["wal-", "king"]
    assert data["avenue"] == ["a-", "ve-", "nue"]
    assert data["tonight"] == ["to-", "night"]
    assert data["manual"] == ["walk-", "ing"]
    assert data["silentES"] == [1, 1, 1, 1, 1]
    assert data["soundedES"] == [2, 2, 2, 2, 2, 2]
    assert data["dont"] == ["don't"]
    assert data["waited"] == ["wai-", "ted"]
    assert data["walked"] == ["walked"]


def test_unhyphenated_lyrics_matching_expands_to_vocal_notes():
    """Verify plain unhyphenated text splits across vocal notes without leaving large gaps."""
    raw_abc = (
        "X:1\n"
        "M:4/4\n"
        "L:1/8\n"
        "Q:1/4=120\n"
        "K:C\n"
        "V: Vocal\n"
        "C D E F | G A B c |\n"
    )
    song_lyrics = "Walking down the avenue tonight"
    js = f"""
    PianoRoll.model = parseAbc({json.dumps(raw_abc)});
    PianoRoll.matchSongLyrics({json.dumps(song_lyrics)});
    const assigned = PianoRoll.model.notes.filter(n => n.voice === 'Vocal').map(n => n.lyric);
    console.log(JSON.stringify({{ assigned }}));
    """
    data = run_node_script(js)
    assigned = data["assigned"]
    # 8 vocal notes should all receive syllables
    assert len(assigned) == 8
    assert assigned[0] == "Wal-"
    assert assigned[1] == "king"
    assert assigned[2] == "down"
    assert assigned[3] == "the"
    assert assigned[4] == "a-"
    assert assigned[5] == "ve-"
    assert assigned[6] == "nue"
    assert assigned[7] == "to-"


def test_lyrics_footer_and_dancing_ball_dom_rendering():
    """Verify lyrics footer DOM items and real-time dancing ball/illumination updates."""
    raw_abc = (
        "X:1\n"
        "M:4/4\n"
        "L:1/8\n"
        "Q:1/4=120\n"
        "K:C\n"
        "V: Vocal\n"
        "C2 D2 E2 F2 |\n"
        "w: Hel- lo world now |\n"
    )
    js = f"""
    // Minimal DOM environment for node
    class MockClassList {{
      constructor() {{ this.classes = new Set(); }}
      add(c) {{ this.classes.add(c); }}
      remove(c) {{ this.classes.delete(c); }}
      contains(c) {{ return this.classes.has(c); }}
    }}
    class MockElement {{
      constructor(id = '', tag = 'div') {{
        this.id = id;
        this.tagName = tag;
        this.classList = new MockClassList();
        this.style = {{}};
        this.dataset = {{}};
        this.children = [];
        this.innerHTML = '';
        this.textContent = '';
      }}
      addEventListener() {{}}
      removeEventListener() {{}}
      getBoundingClientRect() {{ return {{ left: 0, top: 0, width: 400, height: 44 }}; }}
      querySelector() {{ return null; }}
      querySelectorAll() {{ return []; }}
    }}

    const elements = {{
      'roll-lyrics-footer': new MockElement('roll-lyrics-footer'),
      'roll-lyrics-strip': new MockElement('roll-lyrics-strip'),
      'roll-lyrics-items': new MockElement('roll-lyrics-items'),
      'roll-dancing-ball': new MockElement('roll-dancing-ball'),
      'roll-playhead': new MockElement('roll-playhead'),
      'roll-ruler-playhead': new MockElement('roll-ruler-playhead'),
      'roll-time': new MockElement('roll-time'),
      'roll-grid-scroll': new MockElement('roll-grid-scroll'),
    }};
    elements['roll-dancing-ball'].classList.add('hidden');

    global.document = {{
      getElementById: (id) => elements[id] || null,
      querySelector: (sel) => {{
        if (sel === '.roll-lyric-item.illuminated') return null;
        if (sel === '.roll-note.singing-now') return null;
        return null;
      }},
      querySelectorAll: () => []
    }};

    PianoRoll.model = parseAbc({json.dumps(raw_abc)});
    PianoRoll.renderLyricsFooter();

    const footerHtml = elements['roll-lyrics-items'].innerHTML;
    const hasItems = footerHtml.includes('roll-lyric-item') && footerHtml.includes('Hel-') && footerHtml.includes('world');

    // Test playhead at tick 1.5 during playback
    PianoRoll.isPlaying = true;
    PianoRoll.updatePlayhead(1.5);
    const ballHiddenDuringSinging = elements['roll-dancing-ball'].classList.contains('hidden');
    const ballTransform = elements['roll-dancing-ball'].style.transform;

    // Test stop()
    PianoRoll.stop();
    const ballHiddenAfterStop = elements['roll-dancing-ball'].classList.contains('hidden');

    console.log(JSON.stringify({{
      hasItems,
      ballHiddenDuringSinging,
      ballTransform,
      ballHiddenAfterStop
    }}));
    """
    data = run_node_script(js)
    assert data["hasItems"] is True
    assert data["ballHiddenDuringSinging"] is False
    assert "translate3d" in data["ballTransform"]
    assert data["ballHiddenAfterStop"] is True


def test_metronome_click_track():
    """Verify metronome toggle, default enabled state, and audio click synthesis."""
    js = """
    // Mock Web Audio Context
    class MockAudioParam {
      constructor() { this.value = 0; }
      setValueAtTime(v, t) { this.value = v; }
      exponentialRampToValueAtTime(v, t) { this.value = v; }
    }
    class MockNode {
      constructor() {
        this.frequency = new MockAudioParam();
        this.gain = new MockAudioParam();
      }
      connect() {}
      disconnect() {}
      start() {}
      stop() {}
    }
    class MockAudioContext {
      constructor() {
        this.currentTime = 1.0;
        this.destination = new MockNode();
        this.state = 'running';
      }
      createOscillator() { return new MockNode(); }
      createGain() { return new MockNode(); }
      createBiquadFilter() { return new MockNode(); }
    }

    global.window = {
      AudioContext: MockAudioContext
    };

    const initialEnabled = PianoRoll.metronomeEnabled;
    const toggledOff = PianoRoll.toggleMetronome();
    const toggledOn = PianoRoll.toggleMetronome();

    // Verify click synthesis works without error for both downbeat and regular beat
    const downbeatOsc = playClick(true, 1.0);
    const beatOsc = playClick(false, 1.5);

    console.log(JSON.stringify({
      initialEnabled,
      toggledOff,
      toggledOn,
      hasDownbeat: Boolean(downbeatOsc),
      hasBeat: Boolean(beatOsc)
    }));
    """
    data = run_node_script(js)
    assert data["initialEnabled"] is True
    assert data["toggledOff"] is False
    assert data["toggledOn"] is True
    assert data["hasDownbeat"] is True
    assert data["hasBeat"] is True


def test_chord_to_midi_pitches():
    """Verify chord name parsing into root bass and triad/seventh MIDI pitches."""
    js = """
    console.log(JSON.stringify({
        c: chordToMidiPitches('C'),
        am: chordToMidiPitches('Am'),
        g: chordToMidiPitches('G'),
        gb: chordToMidiPitches('G/B'),
        fmaj7: chordToMidiPitches('Fmaj7'),
        dm7: chordToMidiPitches('Dm7'),
        e7: chordToMidiPitches('E7'),
        bb: chordToMidiPitches('Bb'),
        csus4: chordToMidiPitches('Csus4'),
        bdim: chordToMidiPitches('Bdim')
    }));
    """
    data = run_node_script(js)
    # C major: bass C2 (36), C3 (48), E3 (52), G3 (55)
    assert data["c"] == [36, 48, 52, 55]
    # Am: bass A2 (45), A3 (57), C4 (60), E4 (64)
    assert data["am"] == [45, 57, 60, 64]
    # G/B slash chord: slash bass B2 (47), triad G3 (55), B3 (59), D4 (62)
    assert data["gb"] == [47, 55, 59, 62]
    # Fmaj7: bass F2 (41), F3 (53), A3 (57), C4 (60), E4 (64)
    assert data["fmaj7"] == [41, 53, 57, 60, 64]
    # Dm7: bass D2 (38), D3 (50), F3 (53), A3 (57), C4 (60)
    assert data["dm7"] == [38, 50, 53, 57, 60]


def test_chord_accompaniment_playback_and_toggle():
    """Verify chords playback toggle, default enabled state, and polyphonic audio synthesis."""
    js = """
    class MockAudioParam {
      constructor() { this.value = 0; }
      setValueAtTime(v, t) { this.value = v; }
      exponentialRampToValueAtTime(v, t) { this.value = v; }
    }
    class MockNode {
      constructor() {
        this.frequency = new MockAudioParam();
        this.gain = new MockAudioParam();
      }
      connect() {}
      disconnect() {}
      start() {}
      stop() {}
    }
    class MockAudioContext {
      constructor() {
        this.currentTime = 1.0;
        this.destination = new MockNode();
        this.state = 'running';
      }
      createOscillator() { return new MockNode(); }
      createGain() { return new MockNode(); }
      createBiquadFilter() { return new MockNode(); }
    }

    global.window = {
      AudioContext: MockAudioContext
    };

    const initialChords = PianoRoll.chordsEnabled;
    const toggledOff = PianoRoll.toggleChords();
    const toggledOn = PianoRoll.toggleChords();

    // Verify playChord creates multiple polyphonic oscillators for chord pitches
    const oscs = playChord([36, 48, 52, 55], 1.0, 1.0);

    console.log(JSON.stringify({
      initialChords,
      toggledOff,
      toggledOn,
      oscCount: oscs.length
    }));
    """
    data = run_node_script(js)
    assert data["initialChords"] is True
    assert data["toggledOff"] is False
    assert data["toggledOn"] is True
    assert data["oscCount"] == 4


def test_phrase_aware_lyrics_alignment_across_rests():
    """Verify lyrics do not spill across musical rests into subsequent phrases."""
    raw_abc = (
        "X:1\n"
        "M:4/4\n"
        "L:1/16\n"
        "Q:1/4=120\n"
        "K:C\n"
        "% verse\n"
        "V: Vocal\n"
        "\"C\"C4 D4 E4 G4 | \"C\"G16 | \"G\"z16 | \"F\"F4 E4 D4 C4 |\n"
        "V: Ins\n"
        "z16 | z16 | z16 | z16 |\n"
    )
    # Line 1 has 4 syllables, Phrase 1 has 5 notes (bar 0: 4 notes, bar 1: 1 whole note)
    # Bar 2 is 16 ticks of rest
    # Line 2 has 4 syllables, Phrase 2 has 4 notes in bar 3
    song_lyrics = (
        "[verse]\n"
        "Walk down the lane\n"
        "Look at the moon\n"
    )

    js = f"""
    PianoRoll.model = parseAbc({json.dumps(raw_abc)});
    PianoRoll.matchSongLyrics({json.dumps(song_lyrics)});

    const vocalNotes = PianoRoll.model.notes.filter(n => n.voice === 'Vocal');
    vocalNotes.sort((a, b) => a.startTick - b.startTick);

    const outAbc = serializeToAbc(PianoRoll.model);

    console.log(JSON.stringify({{
        noteLyrics: vocalNotes.map(n => ({{ tick: n.startTick, lyric: n.lyric || '' }})),
        outAbc
    }}));
    """
    data = run_node_script(js)
    lyrics_by_tick = {item["tick"]: item["lyric"] for item in data["noteLyrics"]}

    # Line 1 assigned to phrase 1
    assert lyrics_by_tick[0] == "Walk"
    assert lyrics_by_tick[4] == "down"
    assert lyrics_by_tick[8] == "the"
    assert lyrics_by_tick[12] == "lane"
    # Held note in bar 1 does NOT take the first word of Line 2!
    assert lyrics_by_tick[16] == ""

    # Line 2 strictly starts after the 16-tick rest in bar 2 (at tick 48 in bar 3)
    assert lyrics_by_tick[48] == "Look"
    assert lyrics_by_tick[52] == "at"
    assert lyrics_by_tick[56] == "the"
    assert lyrics_by_tick[60] == "moon"

    assert score.problems(data["outAbc"]) == []


def test_fill_gaps_from_chords():
    """Verify fillGapsFromChords populates empty bars in Ins voice with accompaniment matching chords."""
    raw_abc = (
        "X:1\n"
        "M:4/4\n"
        "L:1/16\n"
        "Q:1/4=120\n"
        "K:C\n"
        "% verse\n"
        "V: Vocal\n"
        "\"C\"C4 D4 E4 G4 | \"G\"z16 | \"Am\"z16 | \"F\"F4 E4 D4 C4 |\n"
        "V: Ins\n"
        "\"C\"z16 | \"G\"z16 | \"Am\"z16 | \"F\"z16 |\n"
    )

    js = f"""
    PianoRoll.model = parseAbc({json.dumps(raw_abc)});
    const insNotesBefore = PianoRoll.model.notes.filter(n => n.voice === 'Ins').length;

    const filledCount = PianoRoll.fillGapsFromChords('Ins');
    const insNotesAfter = PianoRoll.model.notes.filter(n => n.voice === 'Ins').length;
    const outAbc = serializeToAbc(PianoRoll.model);

    console.log(JSON.stringify({{
        insNotesBefore,
        filledCount,
        insNotesAfter,
        outAbc
    }}));
    """
    data = run_node_script(js)

    assert data["insNotesBefore"] == 0
    assert data["filledCount"] == 4
    assert data["insNotesAfter"] == 16  # 4 notes per bar across 4 bars
    assert score.problems(data["outAbc"]) == []
    est = score.estimate(data["outAbc"])
    assert est["bars"] == 4


def test_compact_empty_bars():
    """Verify compactEmptyBars removes completely empty measures and shifts later notes and chords."""
    raw_abc = (
        "X:1\n"
        "M:4/4\n"
        "L:1/16\n"
        "Q:1/4=120\n"
        "K:C\n"
        "% verse\n"
        "V: Vocal\n"
        "\"C\"C4 D4 E4 G4 | \"G\"z16 | \"Am\"z16 | \"F\"F4 E4 D4 C4 |\n"
        "V: Ins\n"
        "\"C\"z16 | \"G\"z16 | \"Am\"z16 | \"F\"z16 |\n"
    )

    js = f"""
    PianoRoll.model = parseAbc({json.dumps(raw_abc)});
    const removedCount = PianoRoll.compactEmptyBars();
    const outAbc = serializeToAbc(PianoRoll.model);

    // After compacting 2 empty bars (bars 1 and 2), the F chord and phrase 2 should be at bar 1 (tick 16)
    const phrase2Notes = PianoRoll.model.notes.filter(n => n.voice === 'Vocal' && n.pitch === 65); // F4
    const fChord = PianoRoll.model.chords.find(c => c.name === 'F');

    console.log(JSON.stringify({{
        removedCount,
        phrase2StartTick: phrase2Notes.length ? phrase2Notes[0].startTick : -1,
        fChordBarIndex: fChord ? fChord.barIndex : -1,
        outAbc
    }}));
    """
    data = run_node_script(js)

    assert data["removedCount"] == 2
    assert data["phrase2StartTick"] == 16  # Shifted from tick 48 to tick 16
    assert data["fChordBarIndex"] == 1    # Shifted from bar 3 to bar 1
    assert score.problems(data["outAbc"]) == []


def test_meter_and_unit_length_header_order_independent():
    """Verify ticksPerBar is correctly calculated regardless of M: and L: header ordering."""
    # M: before L:
    abc_m_before_l = "X:1\nM:4/4\nL:1/32\nQ:1/4=166\nK:C\n% intro\nV: Vocal\nz32|\n"
    # L: before M:
    abc_l_before_m = "X:1\nL:1/32\nM:4/4\nQ:1/4=166\nK:C\n% intro\nV: Vocal\nz32|\n"

    js = f"""
    const m1 = parseAbc({json.dumps(abc_m_before_l)});
    const m2 = parseAbc({json.dumps(abc_l_before_m)});
    console.log(JSON.stringify({{
        m1Ticks: m1.ticksPerBar,
        m1Unit: m1.unitLength,
        m1Bpm: m1.bpm,
        m1Meter: m1.meter,
        m2Ticks: m2.ticksPerBar,
        m2Unit: m2.unitLength
    }}));
    """
    data = run_node_script(js)
    assert data["m1Ticks"] == 32
    assert data["m1Unit"] == 32
    assert data["m1Bpm"] == 166
    assert data["m1Meter"] == "4/4"
    assert data["m2Ticks"] == 32
    assert data["m2Unit"] == 32


def test_multimeasure_rest_bar_index_alignment():
    """Verify multimeasure rests Z| or Z2| do not insert phantom bars that desync voices."""
    raw_abc = (
        "X:1\n"
        "M:4/4\n"
        "L:1/16\n"
        "K:C\n"
        "% intro\n"
        "V: Vocal\n"
        "z16|z16|z16|z16|\n"
        "V: Ins\n"
        "z16|Z|z16|z16|\n"
        "% verse\n"
        "V: Vocal\n"
        "c4 d4 e4 f4|g16|z16|z16|\n"
        "V: Ins\n"
        "Z2|z16|z16|\n"
    )
    js = f"""
    const model = parseAbc({json.dumps(raw_abc)});
    const verseSec = model.sections.find(s => s.text.includes("verse"));
    const vocalNotes = model.notes.filter(n => n.voice === 'Vocal');
    console.log(JSON.stringify({{
        verseBar: verseSec ? verseSec.barIndex : -1,
        firstNoteStartTick: vocalNotes.length ? vocalNotes[0].startTick : -1
    }}));
    """
    data = run_node_script(js)
    # Intro is 4 bars (bars 0..3), so verse must start at bar 4 (tick 64)
    assert data["verseBar"] == 4
    assert data["firstNoteStartTick"] == 64


def test_lyrics_matching_with_32_tick_bars_and_tied_notes():
    """Verify lyrics matching on score with L:1/32, tied notes across bars, and multi-sections."""
    raw_abc = (
        "X:1\n"
        "M:4/4\n"
        "L:1/32\n"
        "Q:1/4=166\n"
        "K:E\n"
        "% intro\n"
        "V: Vocal\n"
        "z32|z32|\n"
        "V: Ins\n"
        "Z2|\n"
        "% verse\n"
        "V: Vocal\n"
        "\"E\"z8B8B8B4B4-|\"G\"B8B8=d8c8|\"A\"A8z24|\"A\"z32|\n"
        "V: Ins\n"
        "E8z24|Z|z12A4z16|A8z4A8A4A4A4|\n"
        "% chorus\n"
        "V: Vocal\n"
        "\"E\"z8B8B8B4B4-|\"G\"B8B8=d8c8|\"A\"A16z16|\"A\"z32|\n"
        "V: Ins\n"
        "Z4|\n"
    )
    song_lyrics = (
        "[Verse]\n"
        "We bought the boy a na-vy suit\n\n"
        "[Chorus]\n"
        "We mapped the route for Ni-gel's feet\n"
    )
    js = f"""
    PianoRoll.model = parseAbc({json.dumps(raw_abc)});
    PianoRoll.matchSongLyrics({json.dumps(song_lyrics)});
    const vocalNotes = PianoRoll.model.notes.filter(n => n.voice === 'Vocal');
    vocalNotes.sort((a,b) => a.startTick - b.startTick);
    
    // Check start ticks strictly monotonic
    let monotonic = true;
    for (let i = 1; i < vocalNotes.length; i++) {{
        if (vocalNotes[i].startTick <= vocalNotes[i-1].startTick) {{
            monotonic = false;
        }}
    }}

    const matched = vocalNotes.filter(n => n.lyric);
    console.log(JSON.stringify({{
        ticksPerBar: PianoRoll.model.ticksPerBar,
        vocalNotesCount: vocalNotes.length,
        isMonotonic: monotonic,
        lyrics: matched.map(n => n.lyric),
        startTicks: matched.map(n => n.startTick)
    }}));
    """
    data = run_node_script(js)
    assert data["ticksPerBar"] == 32
    assert data["isMonotonic"] is True
    # Verse words: We (bar 2), bought, the, boy, a (bar 3), na-, vy, suit
    assert data["lyrics"][:8] == ["We", "bought", "the", "boy", "a", "na-", "vy", "suit"]
    # Chorus words: We, mapped, the, route, for, Ni-, gel's, feet
    assert data["lyrics"][8:16] == ["We", "mapped", "the", "route", "for", "Ni-", "gel's", "feet"]


def test_piano_roll_vertical_bar_markers_rendering():
    """Verify vertical bar markers and bar numbers are rendered across the grid, ruler, and lyrics footer."""
    raw_abc = (
        "X:1\n"
        "M:4/4\n"
        "L:1/16\n"
        "Q:1/4=120\n"
        "K:C\n"
        "% intro\n"
        "V: Vocal\n"
        "c16 | d16 | e16 | f16 |\n"
        "w: one | two | three | four |\n"
    )
    js = f"""
    class MockClassList {{
      constructor() {{ this.classes = new Set(); }}
      add(c) {{ this.classes.add(c); }}
      remove(c) {{ this.classes.delete(c); }}
      contains(c) {{ return this.classes.has(c); }}
    }}
    class MockElement {{
      constructor(id = '', tag = 'div') {{
        this.id = id;
        this.tagName = tag;
        this.classList = new MockClassList();
        this.style = {{}};
        this.dataset = {{}};
        this.innerHTML = '';
      }}
      addEventListener() {{}}
      removeEventListener() {{}}
      getBoundingClientRect() {{ return {{ left: 0, top: 0, width: 400, height: 44 }}; }}
      querySelector() {{ return null; }}
      querySelectorAll() {{ return []; }}
    }}

    const elements = {{
      'roll-grid': new MockElement('roll-grid'),
      'roll-grid-lines': new MockElement('roll-grid-lines'),
      'roll-notes-layer': new MockElement('roll-notes-layer'),
      'roll-ruler': new MockElement('roll-ruler'),
      'roll-chords-track': new MockElement('roll-chords-track'),
      'roll-lyrics-footer': new MockElement('roll-lyrics-footer'),
      'roll-lyrics-strip': new MockElement('roll-lyrics-strip'),
      'roll-lyrics-items': new MockElement('roll-lyrics-items'),
      'roll-meta': new MockElement('roll-meta'),
      'roll-keys': new MockElement('roll-keys')
    }};

    global.document = {{
      getElementById: (id) => elements[id] || null,
      querySelector: () => null,
      querySelectorAll: () => []
    }};

    PianoRoll.model = parseAbc({json.dumps(raw_abc)});
    PianoRoll.renderGrid();
    PianoRoll.renderTimeline();
    PianoRoll.renderLyricsFooter();

    const gridLinesHtml = elements['roll-grid-lines'].innerHTML;
    const rulerHtml = elements['roll-ruler'].innerHTML;
    const lyricsHtml = elements['roll-lyrics-items'].innerHTML;

    // Check bar lines in grid
    const hasBar1Line = gridLinesHtml.includes('bar-line') && gridLinesHtml.includes('data-bar="1"');
    const hasBar2Line = gridLinesHtml.includes('bar-line') && gridLinesHtml.includes('data-bar="2"');
    const hasBarTags = gridLinesHtml.includes('roll-bar-line-tag');

    // Check bar markers in ruler
    const hasRulerBars = rulerHtml.includes('roll-bar-marker') && rulerHtml.includes('roll-bar-num');

    // Check bar markers in lyrics footer
    const hasLyricBarMarkers = lyricsHtml.includes('roll-lyric-bar-marker') && lyricsHtml.includes('roll-lyric-bar-num');

    console.log(JSON.stringify({{
      hasBar1Line,
      hasBar2Line,
      hasBarTags,
      hasRulerBars,
      hasLyricBarMarkers
    }}));
    """
    data = run_node_script(js)
    assert data["hasBar1Line"] is True
    assert data["hasBar2Line"] is True
    assert data["hasBarTags"] is True
    assert data["hasRulerBars"] is True
    assert data["hasLyricBarMarkers"] is True


def test_piano_roll_unified_multi_voice_selection_and_drag_left():
    """Verify selecting notes across both Vocal and Ins voices and moving them left in lockstep."""
    raw_abc = (
        "X:1\n"
        "M:4/4\n"
        "L:1/16\n"
        "Q:1/4=120\n"
        "K:C\n"
        "% intro\n"
        "V: Vocal\n"
        "\"C\"c4 d4 e4 f4 | z16 | \"G\"g4 a4 b4 c'4 | \"C\"c'16 |\n"
        "w: Hel- lo to you | | sing with the band | yes |\n"
        "V: Ins\n"
        "\"C\"C8 E8 | z16 | \"G\"G8 B8 | \"C\"C16 |\n"
    )

    js = f"""
    const input = {json.dumps(raw_abc)};
    PianoRoll.model = parseAbc(input);
    PianoRoll.tickWidth = 10;
    PianoRoll.rowHeight = 16;
    PianoRoll.playheadTick = 32; // at bar 2

    // 1. selectAll selects ALL notes across both Vocal and Ins
    PianoRoll.selectAll();
    const totalNoteCount = PianoRoll.model.notes.length; // 4 vocal (bar 0) + 4 vocal (bar 2) + 1 vocal (bar 3) + 2 ins (bar 0) + 2 ins (bar 2) + 1 ins (bar 3) = 14
    const selectAllCount = PianoRoll.selectedNoteIds.length;
    const vocalSelected = PianoRoll.model.notes.filter(n => PianoRoll.isNoteSelected(n.id) && n.voice === 'Vocal').length;
    const insSelected = PianoRoll.model.notes.filter(n => PianoRoll.isNoteSelected(n.id) && n.voice === 'Ins').length;

    // 2. selectRightOfPlayhead (from tick 32 onwards)
    PianoRoll.selectRightOfPlayhead();
    const rightSelectedIds = PianoRoll.selectedNoteIds.slice();
    const rightVocalCount = PianoRoll.model.notes.filter(n => PianoRoll.isNoteSelected(n.id) && n.voice === 'Vocal').length;
    const rightInsCount = PianoRoll.model.notes.filter(n => PianoRoll.isNoteSelected(n.id) && n.voice === 'Ins').length;
    // Earliest startTick among right-selected notes should be >= 32
    const minRightTick = Math.min(...PianoRoll.model.notes.filter(n => PianoRoll.isNoteSelected(n.id)).map(n => n.startTick));

    // 3. Move selected notes left by 1 bar (16 ticks) to close the silent gap at bar 1 (ticks 16-31)
    const prevVocalTicks = PianoRoll.model.notes.filter(n => PianoRoll.isNoteSelected(n.id) && n.voice === 'Vocal').map(n => n.startTick);
    PianoRoll.moveSelectedNotes(-16, 0);
    const newVocalTicks = PianoRoll.model.notes.filter(n => PianoRoll.isNoteSelected(n.id) && n.voice === 'Vocal').map(n => n.startTick);

    // 4. Marquee box selection: select box covering bar 1 (tick 16 to 32)
    // In our coordinate space: x = tick * 10 -> x from 160 to 320
    PianoRoll.clearSelection();
    PianoRoll.selectNotesInBox(150, 0, 180, 2000, false);
    const boxVocalCount = PianoRoll.model.notes.filter(n => PianoRoll.isNoteSelected(n.id) && n.voice === 'Vocal').length;
    const boxInsCount = PianoRoll.model.notes.filter(n => PianoRoll.isNoteSelected(n.id) && n.voice === 'Ins').length;

    const outAbc = serializeToAbc(PianoRoll.model);
    const reparsed = parseAbc(outAbc);
    const reparsedVocalMoved = reparsed.notes.filter(n => n.voice === 'Vocal' && n.startTick >= 16 && n.startTick < 32);
    const reparsedInsMoved = reparsed.notes.filter(n => n.voice === 'Ins' && n.startTick >= 16 && n.startTick < 32);

    console.log(JSON.stringify({{
        totalNoteCount,
        selectAllCount,
        vocalSelected,
        insSelected,
        rightVocalCount,
        rightInsCount,
        minRightTick,
        prevVocalTicks,
        newVocalTicks,
        boxVocalCount,
        boxInsCount,
        reparsedVocalCount: reparsedVocalMoved.length,
        reparsedInsCount: reparsedInsMoved.length,
        lyricsMoved: reparsedVocalMoved.map(n => n.lyric),
        outAbc
    }}));
    """
    data = run_node_script(js)

    # 1. selectAll includes ALL notes
    assert data["selectAllCount"] == data["totalNoteCount"]
    assert data["vocalSelected"] > 0
    assert data["insSelected"] > 0

    # 2. selectRightOfPlayhead includes both voices starting from tick 32
    assert data["rightVocalCount"] > 0
    assert data["rightInsCount"] > 0
    assert data["minRightTick"] >= 32

    # 3. moving left by 16 ticks shifted all selected notes by exactly 16 ticks
    for prev_t, new_t in zip(data["prevVocalTicks"], data["newVocalTicks"]):
        assert new_t == prev_t - 16

    # 4. Box selection captured both vocal and instrument notes in the moved bar
    assert data["boxVocalCount"] > 0
    assert data["boxInsCount"] > 0

    # 5. Serialized ABC is valid and preserves moved notes and lyrics
    assert data["reparsedVocalCount"] == 4
    assert data["reparsedInsCount"] == 2
    assert data["lyricsMoved"] == ["sing", "with", "the", "band"]
    assert score.problems(data["outAbc"]) == []


def test_piano_roll_unified_multi_voice_deletion():
    """Verify deleting selected notes removes notes across both Vocal and Ins in unison."""
    raw_abc = (
        "X:1\n"
        "M:4/4\n"
        "L:1/16\n"
        "Q:1/4=120\n"
        "K:C\n"
        "V: Vocal\n"
        "\"C\"c4 d4 e4 f4 | \"G\"g16 |\n"
        "V: Ins\n"
        "\"C\"C8 E8 | \"G\"G16 |\n"
    )

    js = f"""
    const input = {json.dumps(raw_abc)};
    PianoRoll.model = parseAbc(input);

    const initialTotal = PianoRoll.model.notes.length;
    // Select bar 0 notes across both voices (startTick < 16)
    PianoRoll.selectFromTick(0);
    // Keep only bar 0
    PianoRoll.selectedNoteIds = PianoRoll.model.notes.filter(n => n.startTick < 16).map(n => n.id);
    const selectedBar0Count = PianoRoll.selectedNoteIds.length;
    const vocalInBar0 = PianoRoll.model.notes.filter(n => PianoRoll.isNoteSelected(n.id) && n.voice === 'Vocal').length;
    const insInBar0 = PianoRoll.model.notes.filter(n => PianoRoll.isNoteSelected(n.id) && n.voice === 'Ins').length;

    // Mass delete
    PianoRoll.deleteSelectedNotes();

    const remainingTotal = PianoRoll.model.notes.length;
    const remainingVocal = PianoRoll.model.notes.filter(n => n.voice === 'Vocal').length;
    const remainingIns = PianoRoll.model.notes.filter(n => n.voice === 'Ins').length;

    const outAbc = serializeToAbc(PianoRoll.model);

    console.log(JSON.stringify({{
        initialTotal,
        selectedBar0Count,
        vocalInBar0,
        insInBar0,
        remainingTotal,
        remainingVocal,
        remainingIns,
        outAbc
    }}));
    """
    data = run_node_script(js)

    assert data["vocalInBar0"] == 4
    assert data["insInBar0"] == 2
    assert data["remainingTotal"] == data["initialTotal"] - data["selectedBar0Count"]
    assert data["remainingVocal"] == 1  # only g16 remains
    assert data["remainingIns"] == 1    # only G16 remains
    assert score.problems(data["outAbc"]) == []


def test_piano_roll_zoom_in_and_out():
    """Verify zooming in (+) and out (-) adjusts tickWidth within bounds."""
    raw_abc = "X:1\nM:4/4\nL:1/16\nQ:1/4=120\nK:C\n\"C\"c4 d4 e4 f4 | \"G\"g16 |\n"

    js = f"""
    const input = {json.dumps(raw_abc)};
    PianoRoll.model = parseAbc(input);
    PianoRoll.tickWidth = 12;

    // Zoom in by default step (4)
    PianoRoll.zoomIn();
    const zoomedIn1 = PianoRoll.tickWidth; // 16

    // Zoom in again
    PianoRoll.zoomIn(8);
    const zoomedIn2 = PianoRoll.tickWidth; // 24

    // Zoom out by 4
    PianoRoll.zoomOut();
    const zoomedOut1 = PianoRoll.tickWidth; // 20

    // Zoom out to lower clamp bound (min 6)
    for (let i = 0; i < 10; i++) {{ PianoRoll.zoomOut(); }}
    const minClamped = PianoRoll.tickWidth;

    // Zoom in to upper clamp bound (max 48)
    for (let i = 0; i < 20; i++) {{ PianoRoll.zoomIn(); }}
    const maxClamped = PianoRoll.tickWidth;

    console.log(JSON.stringify({{
        zoomedIn1,
        zoomedIn2,
        zoomedOut1,
        minClamped,
        maxClamped
    }}));
    """
    data = run_node_script(js)

    assert data["zoomedIn1"] == 16
    assert data["zoomedIn2"] == 24
    assert data["zoomedOut1"] == 20
    assert data["minClamped"] == 6
    assert data["maxClamped"] == 48


def test_parse_and_serialize_chords_in_abc():
    """Verify chords in brackets [...] parse simultaneous notes with shared ticks and serialize back as chords."""
    js = """
    const abc = 'X:1\\nM:4/4\\nL:1/16\\nK:C\\nV: Ins\\n[CF]2 [A,DF]2 z12 |';
    const model = parseAbc(abc);
    const serialized = serializeToAbc(model);
    console.log(JSON.stringify({ notes: model.notes, serialized }));
    """
    res = run_node_script(js)
    notes = res["notes"]
    assert len(notes) == 5
    # Notes in first chord start at tick 0 with duration 2
    assert notes[0]["pitch"] == 60 and notes[0]["startTick"] == 0 and notes[0]["durationTicks"] == 2
    assert notes[1]["pitch"] == 65 and notes[1]["startTick"] == 0 and notes[1]["durationTicks"] == 2
    # Notes in second chord start at tick 2 with duration 2
    assert notes[2]["pitch"] == 57 and notes[2]["startTick"] == 2 and notes[2]["durationTicks"] == 2
    assert notes[3]["pitch"] == 62 and notes[3]["startTick"] == 2 and notes[3]["durationTicks"] == 2
    assert notes[4]["pitch"] == 65 and notes[4]["startTick"] == 2 and notes[4]["durationTicks"] == 2
    # Serialized output preserves chords in brackets and exact bar duration
    assert "[CF]2" in res["serialized"]
    assert "[A,DF]2" in res["serialized"]
    assert "z12" in res["serialized"]


def test_extract_lyrics_sections_with_markdown_headers():
    """Verify markdown headers like **[Verse 1]** and ## Chorus are extracted as section tags, not lyric words."""
    js = """
    const text = '**[Verse 1]**\\nMorning light, all my worries seemed far away\\n[Verse 2]\\nSlowly, I\\x27m not the one I used to be\\n## Chorus\\nWhy the road had to end';
    const sections = extractLyricsSections(text);
    console.log(JSON.stringify({ sections }));
    """
    res = run_node_script(js)
    sections = res["sections"]
    assert len(sections) == 3
    assert sections[0]["name"] == "Verse 1"
    assert sections[0]["lines"] == ["Morning light, all my worries seemed far away"]
    assert sections[1]["name"] == "Verse 2"
    assert sections[1]["lines"] == ["Slowly, I'm not the one I used to be"]
    assert sections[2]["name"] == "Chorus"
    assert sections[2]["lines"] == ["Why the road had to end"]


def test_key_signature_accidentals_lookup():
    """Verify circle of fifths key signature accidentals for major, minor, and modal keys."""
    js = """
    const keys = ["C", "G", "D", "A", "E", "B", "F#", "F", "Bb", "Eb", "Ab", "Db", "Am", "Em", "Bm", "Dm", "Gm", "Cm", "Fm", "Ddor", "Dmix"];
    const results = {};
    for (const k of keys) {
        results[k] = getKeyAccidentals(k);
    }
    console.log(JSON.stringify(results));
    """
    res = run_node_script(js)
    assert res["C"] == {}
    assert res["G"] == {"F": 1}
    assert res["D"] == {"F": 1, "C": 1}
    assert res["F"] == {"B": -1}
    assert res["Bb"] == {"B": -1, "E": -1}
    assert res["Eb"] == {"B": -1, "E": -1, "A": -1}
    assert res["Ab"] == {"B": -1, "E": -1, "A": -1, "D": -1}
    assert res["Am"] == {}
    assert res["Em"] == {"F": 1}
    assert res["Dm"] == {"B": -1}
    assert res["Gm"] == {"B": -1, "E": -1}
    assert res["Cm"] == {"B": -1, "E": -1, "A": -1}
    assert res["Ddor"] == {}
    assert res["Dmix"] == {"F": 1}


def test_abc_note_to_midi_with_key_and_measure_accidentals():
    """Verify abcNoteToMidi applies active key signature, explicit accidentals, and bar scope."""
    js = """
    const keyBb = getKeyAccidentals("Bb");
    const keyG = getKeyAccidentals("G");
    const barAccs = {};

    // In K:Bb, unmarked B4 and e5 are flatted to Bb4 (70) and Eb5 (75)
    const bInBb = abcNoteToMidi("", "B", "", keyBb, barAccs);
    const eInBb = abcNoteToMidi("", "e", "", keyBb, barAccs);

    // In K:Bb, explicit =B is natural B4 (71)
    const bNatInBb = abcNoteToMidi("=", "B", "", keyBb, barAccs);

    // In K:G, unmarked F4 is sharped to F#4 (66), =F is natural (65)
    const fInG = abcNoteToMidi("", "F", "", keyG, {});
    const fNatInG = abcNoteToMidi("=", "F", "", keyG, {});

    // Bar accidental persistence: _A in bar sets bar accidental for subsequent A in same bar
    const barAccs2 = {};
    const aFlat = abcNoteToMidi("_", "A", ",", keyBb, barAccs2); // _A, -> 56 (Ab3)
    const aSubsequent = abcNoteToMidi("", "A", ",", keyBb, barAccs2); // A, in same bar -> 56 (Ab3)

    console.log(JSON.stringify({ bInBb, eInBb, bNatInBb, fInG, fNatInG, aFlat, aSubsequent }));
    """
    res = run_node_script(js)
    assert res["bInBb"] == 70  # Bb4
    assert res["eInBb"] == 75  # Eb5
    assert res["bNatInBb"] == 71  # B4
    assert res["fInG"] == 66  # F#4
    assert res["fNatInG"] == 65  # F4
    assert res["aFlat"] == 56  # Ab3
    assert res["aSubsequent"] == 56  # Ab3 in same bar inherits flat


def test_bushy_take_score_pitches_in_key_bb_and_cm():
    """Verify take 'bushy' (c81c76e329dd) with K:Bb and K:Cm parses to correct MIDI pitches."""
    bushy_json = Path(__file__).resolve().parent.parent / "data" / "takes" / "bushy-c81c76e329dd" / "take.json"
    if not bushy_json.exists():
        return
    with open(bushy_json, "r") as f:
        take_data = json.load(f)
    score_abc = take_data["score"]

    js = f"""
    const abc = {json.dumps(score_abc)};
    const model = parseAbc(abc);

    // Opening Ins notes in bar 1: E2B2e2g4B2e2g2-
    const insNotesBar1 = model.notes.filter(n => n.voice === 'Ins' && n.startTick >= 16 && n.startTick < 32);
    insNotesBar1.sort((a,b) => a.startTick - b.startTick);

    // Vocal verse notes in bar 17: "Ebmaj7"e4f4f4e2g2-
    const vocalVerseNotes = model.notes.filter(n => n.voice === 'Vocal' && n.startTick >= 17*16 && n.startTick < 18*16);
    vocalVerseNotes.sort((a,b) => a.startTick - b.startTick);

    console.log(JSON.stringify({{
        key: model.key,
        insPitches: insNotesBar1.map(n => n.pitch),
        vocalPitches: vocalVerseNotes.map(n => n.pitch)
    }}));
    """
    res = run_node_script(js)
    assert res["key"] == "Bb"
    # Opening Ins notes must be Eb4 (63), Bb4 (70), Eb5 (75), G5 (79)
    assert res["insPitches"][:4] == [63, 70, 75, 79]
    # Vocal verse in Ebmaj7 begins on Eb5 (75), F5 (77), F5 (77), Eb5 (75), G5 (79)
    assert res["vocalPitches"][0] == 75  # Eb5 (NOT 76 E natural)
    assert res["vocalPitches"][1] == 77  # F5
    assert res["vocalPitches"][3] == 75  # Eb5


def test_midi_to_abc_note_naturals_in_key():
    """Verify midiToAbcNote produces = natural accidentals for natural notes in non-C keys."""
    js = """
    // In K:Bb, B natural (71) and E natural (64) need =B and =E
    const bNatInBb = midiToAbcNote(71, "Bb");
    const eNatInBb = midiToAbcNote(64, "Bb");

    // In K:G, F natural (65) needs =F
    const fNatInG = midiToAbcNote(65, "G");

    // In K:Bb, Bb4 (70) and Eb4 (63) format cleanly as _B and _E
    const bFlatInBb = midiToAbcNote(70, "Bb");
    const eFlatInBb = midiToAbcNote(63, "Bb");

    console.log(JSON.stringify({ bNatInBb, eNatInBb, fNatInG, bFlatInBb, eFlatInBb }));
    """
    res = run_node_script(js)
    assert res["bNatInBb"] == "=B"
    assert res["eNatInBb"] == "=E"
    assert res["fNatInG"] == "=F"
    assert res["bFlatInBb"] == "_B"
    assert res["eFlatInBb"] == "_E"


def test_midi_to_note_name_in_keys():
    """Verify midiToNoteName formats flat notes in flat keys and sharp notes in sharp/default keys."""
    js = """
    const eb4InBb = midiToNoteName(63, "Bb");
    const bb4InBb = midiToNoteName(70, "Bb");
    const eb5InBb = midiToNoteName(75, "Bb");
    const g5InBb  = midiToNoteName(79, "Bb");

    const eb4InCm = midiToNoteName(63, "Cm");
    const ab4InFm = midiToNoteName(68, "Fm");

    const ds4InG  = midiToNoteName(63, "G");
    const ds4InC  = midiToNoteName(63, "C");
    const ds4NoKey = midiToNoteName(63);

    console.log(JSON.stringify({ eb4InBb, bb4InBb, eb5InBb, g5InBb, eb4InCm, ab4InFm, ds4InG, ds4InC, ds4NoKey }));
    """
    res = run_node_script(js)
    assert res["eb4InBb"] == "Eb4"
    assert res["bb4InBb"] == "Bb4"
    assert res["eb5InBb"] == "Eb5"
    assert res["g5InBb"] == "G5"
    assert res["eb4InCm"] == "Eb4"
    assert res["ab4InFm"] == "Ab4"
    assert res["ds4InG"] == "D#4"
    assert res["ds4InC"] == "D#4"
    assert res["ds4NoKey"] == "D#4"


def test_piano_roll_voice_toggle_and_drawing_instrument_notes():
    """Verify switching active voice to Ins draws Instrument notes and serializes to ABC."""
    raw_abc = (
        "X:1\n"
        "M:4/4\n"
        "L:1/16\n"
        "Q:1/4=120\n"
        "K:C\n"
        "% verse\n"
        "V: Vocal\n"
        "\"C\"c4 d4 e4 f4 | \"G\"g16 |\n"
        "w: Hel- lo world here | sing |\n"
    )

    js = f"""
    const input = {json.dumps(raw_abc)};
    PianoRoll.model = parseAbc(input);
    PianoRoll.tickWidth = 10;
    PianoRoll.rowHeight = 16;
    PianoRoll.snapTo = 4;

    // Initially defaults to Vocal
    const initialVoice = PianoRoll.currentVoice;

    // Switch to Ins voice
    PianoRoll.setVoice("Ins");
    const switchedVoice = PianoRoll.currentVoice;

    // Add a new Instrument note at bar 1 (tick 16), pitch 60 (C4)
    const newNote = {{
        id: 9999,
        voice: PianoRoll.currentVoice,
        pitch: 60,
        startTick: 16,
        durationTicks: 4
    }};
    PianoRoll.model.notes.push(newNote);

    const outAbc = serializeToAbc(PianoRoll.model);
    const reparsed = parseAbc(outAbc);
    const vocalNotes = reparsed.notes.filter(n => n.voice === 'Vocal');
    const insNotes = reparsed.notes.filter(n => n.voice === 'Ins');

    console.log(JSON.stringify({{
        initialVoice,
        switchedVoice,
        vocalCount: vocalNotes.length,
        insCount: insNotes.length,
        insPitch: insNotes.length > 0 ? insNotes[0].pitch : null,
        insTick: insNotes.length > 0 ? insNotes[0].startTick : null,
        outAbc
    }}));
    """
    res = run_node_script(js)
    assert res["initialVoice"] == "Vocal"
    assert res["switchedVoice"] == "Ins"
    assert res["vocalCount"] == 5
    assert res["insCount"] == 1
    assert res["insPitch"] == 60
    assert res["insTick"] == 16
    assert "V: Ins" in res["outAbc"]
    assert score.problems(res["outAbc"]) == []


def test_piano_roll_convert_selected_notes_and_toggle_voice():
    """Verify converting selected notes between Vocal and Ins and keyboard toggleVoice."""
    raw_abc = (
        "X:1\n"
        "M:4/4\n"
        "L:1/16\n"
        "Q:1/4=120\n"
        "K:C\n"
        "V: Vocal\n"
        "\"C\"c4 d4 e4 f4 |\n"
        "V: Ins\n"
        "\"C\"C16 |\n"
    )

    js = f"""
    const input = {json.dumps(raw_abc)};
    PianoRoll.model = parseAbc(input);

    // Select the first 2 vocal notes (ids 1 and 2)
    const id0 = PianoRoll.model.notes[0].id;
    const id1 = PianoRoll.model.notes[1].id;
    PianoRoll.selectNote(id0, false);
    PianoRoll.selectNote(id1, true);

    // Convert selected notes to Ins
    PianoRoll.setVoice("Ins", true);
    const note0VoiceAfterIns = PianoRoll.findNote(id0).voice;
    const note1VoiceAfterIns = PianoRoll.findNote(id1).voice;
    const activeVoiceAfterIns = PianoRoll.currentVoice;

    // Toggle voice with selected notes (should flip from Ins back to Vocal)
    PianoRoll.toggleVoice();
    const note0VoiceAfterToggle = PianoRoll.findNote(id0).voice;
    const note1VoiceAfterToggle = PianoRoll.findNote(id1).voice;
    const activeVoiceAfterToggle = PianoRoll.currentVoice;

    // Deselect all notes and test toggleVoice
    PianoRoll.clearSelection();
    PianoRoll.setVoice("Vocal");
    PianoRoll.toggleVoice(); // Should switch to Ins
    const noSelVoice1 = PianoRoll.currentVoice;
    PianoRoll.toggleVoice(); // Should switch back to Vocal
    const noSelVoice2 = PianoRoll.currentVoice;

    const outAbc = serializeToAbc(PianoRoll.model);

    console.log(JSON.stringify({{
        note0VoiceAfterIns,
        note1VoiceAfterIns,
        activeVoiceAfterIns,
        note0VoiceAfterToggle,
        note1VoiceAfterToggle,
        activeVoiceAfterToggle,
        noSelVoice1,
        noSelVoice2,
        outAbc
    }}));
    """
    res = run_node_script(js)
    assert res["note0VoiceAfterIns"] == "Ins"
    assert res["note1VoiceAfterIns"] == "Ins"
    assert res["activeVoiceAfterIns"] == "Ins"
    assert res["note0VoiceAfterToggle"] == "Vocal"
    assert res["note1VoiceAfterToggle"] == "Vocal"
    assert res["activeVoiceAfterToggle"] == "Vocal"
    assert res["noSelVoice1"] == "Ins"
    assert res["noSelVoice2"] == "Vocal"
    assert score.problems(res["outAbc"]) == []


def test_piano_roll_follow_active_bar_and_toggle():
    """Verify followPlayhead state toggling and followActiveBar auto-scroll calculations."""
    js = """
    // 1. Initial follow state should be true
    const initFollow = PianoRoll.followPlayhead;

    // 2. Toggle follow flips to false, then back to true
    PianoRoll.toggleFollow();
    const followAfterToggle1 = PianoRoll.followPlayhead;
    PianoRoll.toggleFollow();
    const followAfterToggle2 = PianoRoll.followPlayhead;

    // 3. Mock DOM scrollEl to test followActiveBar right-threshold detection and smooth scrolling
    PianoRoll.model = { ticksPerBar: 16, unitLength: 16, bpm: 120, key: "C" };
    PianoRoll.tickWidth = 10; // bar width = 160px

    let scrolledTo = null;
    const mockScrollEl = {
        clientWidth: 600,
        scrollLeft: 0,
        scrollTo: function(options) {
            scrolledTo = options;
            this.scrollLeft = options.left;
        }
    };

    // Inject mock document
    global.document = {
        getElementById: function(id) {
            if (id === 'roll-grid-scroll') return mockScrollEl;
            return null;
        }
    };

    // At tick 0 (bar 0, playheadX = 0), well within visible screen [0, 600]
    PianoRoll.followActiveBar(0, false, true);
    const scrollAtStart = scrolledTo;

    // At tick 60 (bar 3, tick 60 * 10 = 600px >= rightThreshold = 600 - rightMargin)
    // Should trigger smooth scroll forward so active bar is on the left
    PianoRoll.followActiveBar(60, false, true);
    const scrollAtBar3 = scrolledTo;

    // At tick 120 (bar 7, 1200px), moving beyond what is visible
    PianoRoll._lastAutoScrollTime = 0; // reset cooldown
    PianoRoll.followActiveBar(120, false, true);
    const scrollAtBar7 = scrolledTo;

    // Clean up mock document
    delete global.document;

    console.log(JSON.stringify({
        initFollow,
        followAfterToggle1,
        followAfterToggle2,
        scrollAtStart,
        scrollAtBar3,
        scrollAtBar7
    }));
    """
    res = run_node_script(js)
    assert res["initFollow"] is True
    assert res["followAfterToggle1"] is False
    assert res["followAfterToggle2"] is True
    assert res["scrollAtStart"] is None
    assert res["scrollAtBar3"] is not None
    assert res["scrollAtBar3"]["behavior"] == "smooth"
    assert res["scrollAtBar3"]["left"] > 0
    assert res["scrollAtBar7"] is not None
    assert res["scrollAtBar7"]["behavior"] == "smooth"
    assert res["scrollAtBar7"]["left"] > res["scrollAtBar3"]["left"]





def test_a_chord_at_a_tie_or_part_way_through_a_rest_survives_a_rewrite():
    """A chord symbol can only be written in front of a note or a rest.  A chord at a tie falls inside
    one note of the roll, and one part-way through a silence inside one gap: both were dropped when
    the roll wrote the score out, which it does whenever it saves."""
    raw_abc = (
        "X:1\nM:4/4\nL:1/16\nQ:1/4=100\nK:C\n"
        "% verse\n"
        "V: Vocal\n"
        "z12\"C\"z4|\"Am\"c8-\"F\"c4z4|\"G\"z8\"Em\"z4\"D\"z4|\"C\"e4d4c4z4|\n"
        "w: | sing _ | | one two three |\n"
        "V: Ins\n"
        "z16|z16|z16|z16|\n"
    )
    js = f"""
    const first = parseAbc({json.dumps(raw_abc)});
    const out = serializeToAbc(first);
    const second = parseAbc(out);
    const chords = m => m.chords.map(c => [c.barIndex, c.tickInBar, c.name]);
    const notes = m => m.notes.filter(n => n.voice === 'Vocal').map(n => [n.startTick, n.durationTicks, n.pitch, n.lyric || '']);
    console.log(JSON.stringify({{ out, before: chords(first), after: chords(second), notesBefore: notes(first), notesAfter: notes(second),
                                 again: serializeToAbc(second) === out }}));
    """
    data = run_node_script(js)
    assert data["before"] == [[0, 12, "C"], [1, 0, "Am"], [1, 8, "F"], [2, 0, "G"], [2, 8, "Em"], [2, 12, "D"], [3, 0, "C"]]
    assert data["after"] == data["before"]
    # the held note is one note still, with its word, and written with its tie where the chord changes
    assert data["notesAfter"] == data["notesBefore"] and data["notesBefore"][0] == [16, 12, 72, "sing"]
    assert '"Am"c8-"F"c4z4' in data["out"] and 'z12"C"z4' in data["out"] and '"G"z8"Em"z4"D"z4' in data["out"]
    assert data["again"] is True                       # writing it out again changes nothing
    assert score.problems(data["out"]) == []


def test_a_plain_note_after_a_sharp_in_the_bar_is_written_natural():
    """A sharp or flat holds for its letter to the end of the bar.  The roll wrote F sharp then F as
    "^F F", which reads back as two F sharps: the second note came back a semitone out."""
    raw_abc = (
        "X:1\nM:4/4\nL:1/16\nQ:1/4=100\nK:C\n"
        "% verse\n"
        "V: Vocal\n"
        "\"C\"^F4=F4_B4=B4|\"G\"^f4F4^F4f4|\"C\"[^F=A]4[=FA]4z8|\n"
        "V: Ins\n"
        "z16|z16|z16|\n"
    )
    js = f"""
    const first = parseAbc({json.dumps(raw_abc)});
    const out = serializeToAbc(first);
    const second = parseAbc(out);
    const pitches = m => m.notes.filter(n => n.voice === 'Vocal').sort((a, b) => a.startTick - b.startTick || a.pitch - b.pitch).map(n => n.pitch);
    console.log(JSON.stringify({{ out, before: pitches(first), after: pitches(second) }}));
    """
    data = run_node_script(js)
    assert data["before"][:4] == [66, 65, 70, 71]
    assert data["after"] == data["before"]
    assert "^F4=F4" in data["out"] and "[^FA]4[=FA]4" in data["out"]     # the natural is said, alone and in a chord


def test_serialize_interleaves_4bar_systems_and_silent_match_does_not_commit():
    """serializeToAbc emits YuE2's native interleaved 4-bar V: Vocal / V: Ins systems with Z4| for silent
    instrument blocks and K: after V: headers; silent auto-match on open must not call commitEdit."""
    raw_abc = (
        'X:1\nM:4/4\nL:1/16\nQ:1/4=100\n'
        'V: Vocal clef=treble name="Vocal Melody" snm="Vocal"\n'
        'V: Ins clef=treble name="Ins Melody" snm="Inst."\n'
        'K:D\n'
        '% verse\n'
        'V: Vocal\n'
        '"D"f4e4d4A4|"D"f4e4d4A4|"G"B4A4G4F4|"A"E4D4C4D4|\n'
        'V: Ins\n'
        'Z4|\n'
        'V: Vocal\n'
        '"D"f4e4d4A4|"D"f4e4d4A4|"G"B4A4G4F4|"A"E4D4C4D4|\n'
        'V: Ins\n'
        'Z4|\n'
    )
    js = f"""
    const m = parseAbc({json.dumps(raw_abc)});
    const out = serializeToAbc(m);
    let committed = 0;
    PianoRoll.model = m;
    PianoRoll.listeners = [() => {{ committed++; }}];
    PianoRoll.renderAll = () => {{}};
    PianoRoll.matchSongLyrics("[Verse]\\nWalk down the road\\nCount all the lamps", true);
    const silentLyrics = PianoRoll.model.notes.filter(n => n.voice === 'Vocal' && n.lyric).length;
    console.log(JSON.stringify({{ out, committed, silentLyrics }}));
    """
    data = run_node_script(js)
    out = data["out"]
    assert score.problems(out) == []
    # K:D follows V: headers, voices interleave every 4 bars with Z4|, and no redundant ^f/^F/^C in K:D
    assert out.index("K:D") > out.index("V: Ins clef=treble")
    assert out.count("V: Vocal\n") == 2 and out.count("V: Ins\nZ4|\n") == 2
    assert "^f" not in out and "^F" not in out and "^C" not in out
    assert data["silentLyrics"] > 0 and data["committed"] == 0


MATCH_ABC = (
    "X:1\nM:4/4\nL:1/4\nQ:1/4=60\n"
    'V: Vocal clef=treble name="Vocal Melody" snm="Vocal"\nK:C\n'
    "V: Vocal\n"
    "z4|C D E F|G A B c|d z3|\n"
)


def _match_to_heard(heard: list, beats) -> list:
    js = f"""
    PianoRoll.model = parseAbc({json.dumps(MATCH_ABC)});
    PianoRoll.commitEdit = function () {{}};
    PianoRoll.matchToHeard({json.dumps(heard)}, "[Verse]\\nRed sun over the hill\\nBlue sea", {json.dumps(beats)});
    const v = PianoRoll.model.notes.filter(n => n.voice === 'Vocal').sort((a, b) => a.startTick - b.startTick);
    console.log(JSON.stringify(v.map(n => n.lyric || '')));
    """
    return run_node_script(js)


BEATS = [0.5 + k for k in range(16)]   # the take's first beat at 0.5 s, then one a second


def test_match_to_heard_follows_the_takes_beats_past_an_empty_opening_bar():
    """A render does not play the score's empty opening bar: with the take's beats the first note is its first beat,
    so each heard word lands on the note sung at its time, and the ad-lib on the third note is left without a word."""
    heard = [[0.5, 1, "Red"], [1.5, 2, "sun"], [3.5, 4, "over"], [5.5, 6, "the"], [6.5, 7, "hill"],
             [7.5, 8, "blue"], [8.5, 9, "sea"]]
    assert _match_to_heard(heard, BEATS) == ["Red", "sun", "", "o-", "ver", "the", "hill", "Blue", "sea"]


def test_match_to_heard_with_a_limit_leaves_words_heard_far_from_the_notes_alone():
    """Match Lyrics on a cover (the recording's words, app.js rollMatchToRecording): words heard far from every note
    mean a score not in the recording's time, and nothing changes (-1); in time, the words go where they are heard."""
    heard = [[0.5, 1, "Red"], [1.5, 2, "sun"], [3.5, 4, "over"], [5.5, 6, "the"], [6.5, 7, "hill"],
             [7.5, 8, "blue"], [8.5, 9, "sea"]]
    late = [[s + 30, e + 30, w] for s, e, w in heard]
    js = f"""
    PianoRoll.model = parseAbc({json.dumps(MATCH_ABC)});
    PianoRoll.commitEdit = function () {{}};
    const lyrics = "[Verse]\\nRed sun over the hill\\nBlue sea";
    const words = () => PianoRoll.model.notes.filter(n => n.voice === 'Vocal').sort((a, b) => a.startTick - b.startTick).map(n => n.lyric || '');
    const far = PianoRoll.matchToHeard({json.dumps(late)}, lyrics, {json.dumps(BEATS)}, 0.6);
    const after = words();
    const near = PianoRoll.matchToHeard({json.dumps(heard)}, lyrics, {json.dumps(BEATS)}, 0.6);
    console.log(JSON.stringify({{ far, after, near, words: words() }}));
    """
    data = run_node_script(js)
    assert data["far"] == -1 and not any(data["after"])
    assert data["near"] == 8
    assert data["words"] == ["Red", "sun", "", "o-", "ver", "the", "hill", "Blue", "sea"]


def test_match_to_heard_leaves_off_a_line_the_audio_does_not_sing():
    """A line the lyrics have and the audio does not (a spoken part cut from a recording): left off, so the words
    heard after it keep their notes rather than all coming a bar or more late."""
    heard = [[0.5, 1, "Red"], [1.5, 2, "sun"], [2.5, 3, "blue"], [3.5, 4, "sea"], [4.5, 5, "green"], [5.5, 6, "tree"]]
    js = f"""
    PianoRoll.model = parseAbc({json.dumps(MATCH_ABC)});
    PianoRoll.commitEdit = function () {{}};
    PianoRoll.matchToHeard({json.dumps(heard)}, "[Verse]\\nRed sun\\nbest actress winner\\nblue sea green tree", {json.dumps(BEATS)}, 0.6);
    console.log(JSON.stringify(PianoRoll.model.notes.filter(n => n.voice === 'Vocal').sort((a, b) => a.startTick - b.startTick).map(n => n.lyric || '')));
    """
    lyrics = run_node_script(js)
    assert lyrics[:6] == ["Red", "sun", "blue", "sea", "green", "tree"]


def test_match_to_heard_never_drops_a_word_while_there_are_notes():
    """Words Whisper did not hear still each get a note, in order, between the heard ones."""
    lyrics = _match_to_heard([[0.5, 1, "Red"], [8.5, 9, "sea"]], BEATS)
    assert lyrics[0] == "Red" and lyrics[-1] == "sea"
    assert [x for x in lyrics if x] == ["Red", "sun", "o-", "ver", "the", "hill", "Blue", "sea"]


def test_time_map_puts_a_short_pickup_before_the_audios_first_beat():
    """A score opening with an eighth-note pickup: the beat tracker hears the bar after it first, so the take's first
    beat is that bar's first beat, and the pickup falls just before it."""
    abc = ("X:1\nM:4/4\nL:1/8\nQ:1/4=60\n"
           'V: Vocal clef=treble name="Vocal Melody" snm="Vocal"\nK:C\n'
           "V: Vocal\n"
           "z7 B,|C2 D2 E2 F2|G8|\n")
    js = f"""
    PianoRoll.model = parseAbc({json.dumps(abc)});
    const timing = {{ beats: [0.5, 1.5, 2.5, 3.5, 4.5, 5.5, 6.5, 7.5], downbeats: [0.5, 4.5] }};
    const map = PianoRoll._timeMap(timing, true);
    const tpb = PianoRoll.model.ticksPerBar;
    console.log(JSON.stringify({{ bar2: map.toAudio(tpb), pickup: map.toAudio(tpb - tpb / 8) }}));
    """
    data = run_node_script(js)
    assert abs(data["bar2"] - 0.5) < 1e-6
    assert abs(data["pickup"] - 0.0) < 1e-6


def test_time_map_starts_at_the_first_note_not_a_chord_over_an_empty_bar():
    """A MIDI import names the chord of its opening bar even when only a pickup is sung in it.  The render opens on
    the pickup, so the take's first beat is the pickup's beat, not the chord's (the words were three beats late)."""
    abc = ("X:1\nM:4/4\nL:1/16\nQ:1/4=60\n"
           'V: Vocal clef=treble name="Vocal Melody" snm="Vocal"\nK:C\n'
           "V: Vocal\n"
           '"C"z12c4|"F"A8c8|G16|\n')
    js = f"""
    PianoRoll.model = parseAbc({json.dumps(abc)});
    const timing = {{ beats: [0.2, 1.0, 1.8, 2.6, 3.4, 4.2, 5.0, 5.8, 6.6], downbeats: [1.0, 4.2] }};
    const map = PianoRoll._timeMap(timing, true);
    const tpb = PianoRoll.model.ticksPerBar;
    console.log(JSON.stringify({{ pickup: map.toAudio(tpb * 3 / 4), bar2: map.toAudio(tpb) }}));
    """
    data = run_node_script(js)
    assert abs(data["pickup"] - 0.2) < 1e-6
    assert abs(data["bar2"] - 1.0) < 1e-6


def test_time_map_normalizes_double_time_and_half_time_beats():
    """Double-time (120 BPM beats for a 60 BPM score) and half-time (30 BPM beats) normalize to the score's tempo."""
    js = f"""
    PianoRoll.model = parseAbc({json.dumps(MATCH_ABC)});
    const tpb = PianoRoll.model.ticksPerBar;
    const doubleBeats = Array.from({{ length: 32 }}, (_, i) => 0.5 + i * 0.5);
    const map2 = PianoRoll._timeMap({{ beats: doubleBeats, downbeats: [0.5, 4.5] }}, true);
    const halfBeats = Array.from({{ length: 8 }}, (_, i) => 0.5 + i * 2.0);
    const mapH = PianoRoll._timeMap({{ beats: halfBeats }}, true);
    console.log(JSON.stringify({{
      dBar1: map2.toAudio(tpb), dBar2: map2.toAudio(tpb * 2),
      hBar1: mapH.toAudio(tpb), hBar2: mapH.toAudio(tpb * 2)
    }}));
    """
    data = run_node_script(js)
    assert abs(data["dBar1"] - 0.5) < 1e-6 and abs(data["dBar2"] - 4.5) < 1e-6
    assert abs(data["hBar1"] - 0.5) < 1e-6 and abs(data["hBar2"] - 4.5) < 1e-6


def test_time_map_aligns_pickup_phase_to_first_downbeat():
    """A 2-beat pickup in the score against a 3-beat pickup before the audio's first downbeat aligns bar 1 to downbeat 0."""
    abc = ("X:1\nM:4/4\nL:1/16\nQ:1/4=60\n"
           'V: Vocal clef=treble name="Vocal Melody" snm="Vocal"\nK:C\n'
           "V: Vocal\n"
           "z8c4d4|e4f4g4a4|\n")
    js = f"""
    PianoRoll.model = parseAbc({json.dumps(abc)});
    const timing = {{ beats: [0.0, 1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0], downbeats: [3.0, 7.0] }};
    const map = PianoRoll._timeMap(timing, true);
    const tpb = PianoRoll.model.ticksPerBar;
    console.log(JSON.stringify({{ pickup: map.toAudio(tpb / 2), bar2: map.toAudio(tpb) }}));
    """
    data = run_node_script(js)
    assert abs(data["pickup"] - 1.0) < 1e-6
    assert abs(data["bar2"] - 3.0) < 1e-6


def test_match_to_heard_silent_does_not_commit_edit():
    """Silent auto-sync on load populates note lyrics without rewriting or dirtying the score."""
    heard = [[0.5, 1, "Red"], [1.5, 2, "sun"], [3.5, 4, "over"], [5.5, 6, "the"], [6.5, 7, "hill"],
             [7.5, 8, "blue"], [8.5, 9, "sea"]]
    js = f"""
    PianoRoll.model = parseAbc({json.dumps(MATCH_ABC)});
    let committed = 0;
    PianoRoll.commitEdit = function () {{ committed++; }};
    PianoRoll.renderAll = function () {{}};
    const count = PianoRoll.matchToHeard({json.dumps(heard)}, "[Verse]\\nRed sun over the hill\\nBlue sea", {json.dumps(BEATS)}, 0.6, true);
    const v = PianoRoll.model.notes.filter(n => n.voice === 'Vocal').sort((a, b) => a.startTick - b.startTick);
    console.log(JSON.stringify({{ count, committed, words: v.map(n => n.lyric || '') }}));
    """
    data = run_node_script(js)
    assert data["count"] == 8 and data["committed"] == 0
    assert data["words"] == ["Red", "sun", "", "o-", "ver", "the", "hill", "Blue", "sea"]


def test_syllabic_nt_split_and_snapshot_restore_lyrics():
    """JS syllable splitter matches Python on -n't contractions, and snapshotLyrics/restoreLyrics cleanly reverts."""
    js = f"""
    PianoRoll.model = parseAbc({json.dumps(MATCH_ABC)});
    PianoRoll.commitEdit = function () {{}};
    const v = PianoRoll.model.notes.filter(n => n.voice === 'Vocal').sort((a, b) => a.startTick - b.startTick);
    v[0].lyric = "Old";
    v[1].lyric = "words";
    const snap = PianoRoll.snapshotLyrics();
    v[0].lyric = "New";
    v[1].lyric = "line";
    v[2].lyric = "here";
    PianoRoll.restoreLyrics(snap);
    console.log(JSON.stringify({{
      isnt: splitWordSyllables("Isn't"),
      didnt: splitWordSyllables("didn't"),
      dont: splitWordSyllables("don't"),
      restored: v.slice(0, 3).map(n => n.lyric || '')
    }}));
    """
    data = run_node_script(js)
    assert data["isnt"] == ["Is-", "n't"]
    assert data["didnt"] == ["did-", "n't"]
    assert data["dont"] == ["don't"]
    assert data["restored"] == ["Old", "words", ""]


def test_mixed_meter_parse_roundtrip_and_match_to_heard():
    """Mid-song M:2/4 changes preserve exact bar start ticks, roundtrip losslessly through serializeToAbc, and keep
    matchToHeard locked onto the beat after the meter change."""
    abc = (
        "X:1\nM:4/4\nL:1/32\nQ:1/4=60\n"
        'V: Vocal clef=treble name="Vocal Melody" snm="Vocal"\n'
        'V: Ins clef=treble name="Ins Melody" snm="Inst."\n'
        "K:C\n"
        "% verse\n"
        "V: Vocal\n"
        '"C"c8d8e8f8|\n'
        "V: Ins\n"
        '"C"C32|\n'
        "V: Vocal\n"
        "M:2/4\n"
        '"F"g8a8|\n'
        "V: Ins\n"
        "M:2/4\n"
        "Z|\n"
        "V: Vocal\n"
        "M:4/4\n"
        '"G"b8c\'8d\'8e\'8|"C"c\'8b8a8g8|\n'
        "V: Ins\n"
        "M:4/4\n"
        "Z2|\n"
    )
    beats = [float(i) for i in range(18)]
    heard = [
        [0.0, 0.9, "One"], [1.0, 1.9, "two"], [2.0, 2.9, "three"], [3.0, 3.9, "four"],
        [4.0, 4.9, "five"], [5.0, 5.9, "six"],
        [6.0, 6.9, "north"], [7.0, 7.9, "wind"], [8.0, 8.9, "cold"], [9.0, 9.9, "rain"],
        [10.0, 10.9, "bright"], [11.0, 11.9, "sun"], [12.0, 12.9, "warm"], [13.0, 13.9, "day"],
    ]
    lyrics = "[Verse]\nOne two three four\nfive six\nnorth wind cold rain\nbright sun warm day\n"
    js = f"""
    const m1 = parseAbc({json.dumps(abc)});
    PianoRoll.model = m1;
    PianoRoll.renderAll = function () {{}};
    PianoRoll.commitEdit = function () {{}};
    const matched = PianoRoll.matchToHeard({json.dumps(heard)}, {json.dumps(lyrics)}, {json.dumps(beats)}, 0.6, true);
    const outAbc = serializeToAbc(m1);
    const m2 = parseAbc(outAbc);
    const v1 = m1.notes.filter(n => n.voice === 'Vocal').sort((a, b) => a.startTick - b.startTick);
    const v2 = m2.notes.filter(n => n.voice === 'Vocal').sort((a, b) => a.startTick - b.startTick);
    console.log(JSON.stringify({{
      barMeters1: m1.barMeters,
      barMeters2: m2.barMeters,
      matched,
      ticks1: v1.map(n => n.startTick),
      ticks2: v2.map(n => n.startTick),
      words1: v1.map(n => n.lyric || ''),
      words2: v2.map(n => n.lyric || ''),
      outAbc
    }}));
    """
    data = run_node_script(js)
    # Bar 0 (4/4): 0..31, Bar 1 (2/4): 32..47, Bar 2 (4/4): 48..79, Bar 3 (4/4): 80..111
    assert data["barMeters1"] == {"1": {"num": 2, "den": 4, "ticks": 16}}
    assert data["barMeters2"] == data["barMeters1"]
    assert data["ticks1"] == [0, 8, 16, 24, 32, 40, 48, 56, 64, 72, 80, 88, 96, 104]
    assert data["ticks2"] == data["ticks1"]
    assert data["matched"] == 14
    assert data["words1"] == [
        "One", "two", "three", "four", "five", "six",
        "north", "wind", "cold", "rain", "bright", "sun", "warm", "day",
    ]
    assert data["words2"] == data["words1"]
    assert score.problems(data["outAbc"]) == []
    assert score.estimate(data["outAbc"]) == score.estimate(abc)


def test_split_channels_pans_midi_left_and_audio_right_only_during_along_playback():
    """Split L/R pans MIDI left (-1) and backing audio right (+1) only while playing along with take/recording."""
    js = """
    PianoRoll.splitChannels = false;
    PianoRoll.alongMode = 'take';
    PianoRoll.isPlaying = true;
    const off = PianoRoll._applyStereoSplit();
    PianoRoll.toggleSplitChannels();
    const onTake = PianoRoll._applyStereoSplit();
    PianoRoll.alongMode = 'source';
    const onSource = PianoRoll._applyStereoSplit();
    PianoRoll.alongMode = 'none';
    const onNone = PianoRoll._applyStereoSplit();
    PianoRoll.alongMode = 'take';
    PianoRoll.isPlaying = false;
    const stopped = PianoRoll._applyStereoSplit();
    PianoRoll.toggleSplitChannels();
    PianoRoll.isPlaying = true;
    const toggledOff = PianoRoll._applyStereoSplit();
    console.log(JSON.stringify({ off, onTake, onSource, onNone, stopped, toggledOff }));
    """
    data = run_node_script(js)
    assert data["off"] == {"active": False, "midiPan": 0, "audioPan": 0}
    assert data["onTake"] == {"active": True, "midiPan": -1, "audioPan": 1}
    assert data["onSource"] == {"active": True, "midiPan": -1, "audioPan": 1}
    assert data["onNone"] == {"active": False, "midiPan": 0, "audioPan": 0}
    assert data["stopped"] == {"active": False, "midiPan": 0, "audioPan": 0}
    assert data["toggledOff"] == {"active": False, "midiPan": 0, "audioPan": 0}


def test_time_map_anchor_override_and_match_to_heard_opening_intro():
    """Explicit timing.anchor shifts _timeMap to the solved opening anchor, and matchToHeard automatically solves the
    anchor when a score opens with empty bars whose intro is played in the audio."""
    abc = (
        "X:1\nM:2/4\nL:1/32\nQ:1/4=60\n"
        'V: Vocal clef=treble name="Vocal Melody" snm="Vocal"\n'
        'V: Ins clef=treble name="Ins Melody" snm="Inst."\n'
        "K:C\n"
        "% intro\n"
        "V: Vocal\n"
        "Z3|z16|z16|z16|\n"
        "V: Ins\n"
        "Z3|C16|D16|E16|\n"
        "% verse\n"
        "V: Vocal\n"
        "c8d8|e8f8|g8a8|b8c'8|\n"
        "V: Ins\n"
        "Z4|\n"
    )
    beats = [float(i) for i in range(24)]
    heard = [
        [10.0, 10.8, "red"], [11.0, 11.8, "moon"],
        [12.0, 12.8, "calm"], [13.0, 13.8, "sea"],
        [14.0, 14.8, "warm"], [15.0, 15.8, "wind"],
        [16.0, 16.8, "soft"], [17.0, 17.8, "light"],
    ]
    lyrics = "[Verse]\nred moon\ncalm sea\nwarm wind\nsoft light\n"
    js = f"""
    PianoRoll.model = parseAbc({json.dumps(abc)});
    PianoRoll.renderAll = function () {{}};
    PianoRoll.commitEdit = function () {{}};
    const v = PianoRoll.model.notes.filter(n => n.voice === 'Vocal').sort((a, b) => a.startTick - b.startTick);
    const tmDef = PianoRoll._timeMap({{ beats: {json.dumps(beats)} }}, true);
    const tmAnc = PianoRoll._timeMap({{ beats: {json.dumps(beats)}, anchor: 2 }}, true);
    const matched = PianoRoll.matchToHeard({json.dumps(heard)}, {json.dumps(lyrics)}, {{ beats: {json.dumps(beats)} }}, 0.6, true);
    console.log(JSON.stringify({{
      defT0: tmDef.toAudio(v[0].startTick),
      ancT0: tmAnc.toAudio(v[0].startTick),
      matched,
      words: v.map(n => n.lyric || '')
    }}));
    """
    data = run_node_script(js)
    assert abs(data["defT0"] - 6.0) < 1e-6
    assert abs(data["ancT0"] - 10.0) < 1e-6
    assert data["matched"] == 8
    assert data["words"] == ["red", "moon", "calm", "sea", "warm", "wind", "soft", "light"]


def test_time_map_piecewise_anchors_roundtrip_and_match_to_heard_post_interlude():
    """Piecewise timing.anchors warp smoothly across a long interlude with exact toTick(toAudio(t)) roundtrip, and
    matchToHeard solves post-interlude anchor shifts automatically."""
    abc = (
        "X:1\nM:2/4\nL:1/32\nQ:1/4=60\n"
        'V: Vocal clef=treble name="Vocal Melody" snm="Vocal"\n'
        'V: Ins clef=treble name="Ins Melody" snm="Inst."\n'
        "K:C\n"
        "% verse\n"
        "V: Vocal\n"
        "c8d8|e8f8|g8a8|b8c'8|\n"
        "V: Ins\n"
        "C16|D16|E16|F16|\n"
        "% interlude\n"
        "V: Vocal\n"
        "Z10|\n"
        "V: Ins\n"
        "Z10|\n"
        "% verse\n"
        "V: Vocal\n"
        "c8d8|e8f8|g8a8|b8c'8|\n"
        "V: Ins\n"
        "C16|D16|E16|F16|\n"
    )
    beats = [float(i) for i in range(40)]
    heard = [
        [0.0, 0.8, "red"], [1.0, 1.8, "moon"], [2.0, 2.8, "calm"], [3.0, 3.8, "sea"],
        [4.0, 4.8, "warm"], [5.0, 5.8, "wind"], [6.0, 6.8, "soft"], [7.0, 7.8, "light"],
        [24.0, 24.8, "bright"], [25.0, 25.8, "star"], [26.0, 26.8, "dark"], [27.0, 27.8, "sky"],
        [28.0, 28.8, "blue"], [29.0, 29.8, "wave"], [30.0, 30.8, "high"], [31.0, 31.8, "tide"],
    ]
    lyrics = "[Verse]\nred moon\ncalm sea\nwarm wind\nsoft light\n[Interlude]\n[Verse]\nbright star\ndark sky\nblue wave\nhigh tide\n"
    js = f"""
    PianoRoll.model = parseAbc({json.dumps(abc)});
    PianoRoll.renderAll = function () {{}};
    PianoRoll.commitEdit = function () {{}};
    const tm = PianoRoll._timeMap({{ beats: {json.dumps(beats)}, anchors: [[8, 0], [28, 4], [36, 4]] }}, true);
    let maxRt = 0;
    for (const tk of [0, 32, 64, 144, 224, 256, 280]) {{
      maxRt = Math.max(maxRt, Math.abs(tm.toTick(tm.toAudio(tk)) - tk));
    }}
    const matched = PianoRoll.matchToHeard({json.dumps(heard)}, {json.dumps(lyrics)}, {{ beats: {json.dumps(beats)} }}, 0.6, true);
    const v = PianoRoll.model.notes.filter(n => n.voice === 'Vocal').sort((a, b) => a.startTick - b.startTick);
    console.log(JSON.stringify({{
      tBefore: tm.toAudio(0),
      tMid: tm.toAudio(144),
      tAfter: tm.toAudio(224),
      maxRt,
      matched,
      words: v.map(n => n.lyric || '')
    }}));
    """
    data = run_node_script(js)
    assert abs(data["tBefore"] - 0.0) < 1e-6
    assert abs(data["tMid"] - 16.0) < 1e-6   # midpoint of interlude: score beat 18 -> audio beat 16
    assert abs(data["tAfter"] - 24.0) < 1e-6  # bar 15 (score beat 28) -> audio beat 24
    assert data["maxRt"] < 1e-9
    assert data["matched"] == 16
    assert data["words"] == [
        "red", "moon", "calm", "sea", "warm", "wind", "soft", "light",
        "bright", "star", "dark", "sky", "blue", "wave", "high", "tide",
    ]


def test_match_to_heard_places_parenthesized_echoes_on_notes_and_drops_spoken_rests():
    """JS matchToHeard mirrors Python: sung parenthesized echoes appear in balanced parentheses on their notes while
    spoken parenthesized lines over rests are cleanly dropped."""
    abc = (
        "X:1\nM:4/4\nL:1/16\nQ:1/4=60\n"
        'V: Vocal clef=treble name="Vocal Melody" snm="Vocal"\n'
        'V: Ins clef=treble name="Ins Melody" snm="Inst."\n'
        "K:C\n"
        "% verse\n"
        "V: Vocal\n"
        "c4d4e4f4|z16|g4a4z8|\n"
        "V: Ins\n"
        "C16|D16|E16|\n"
    )
    beats = [float(i) for i in range(16)]
    heard = [
        [0.0, 0.8, "red"], [1.0, 1.8, "sky"], [2.0, 2.8, "blue"], [3.0, 3.8, "sea"],
        [5.0, 5.8, "quiet"], [6.0, 6.8, "voice"],
        [8.0, 8.8, "soft"], [9.0, 9.8, "call"],
    ]
    lyrics = "[Verse]\nred sky blue sea\n(quiet voice)\n(soft call)\n"
    js = f"""
    PianoRoll.model = parseAbc({json.dumps(abc)});
    PianoRoll.renderAll = function () {{}};
    PianoRoll.commitEdit = function () {{}};
    const matched = PianoRoll.matchToHeard({json.dumps(heard)}, {json.dumps(lyrics)}, {{ beats: {json.dumps(beats)} }}, 0.6, true);
    const v = PianoRoll.model.notes.filter(n => n.voice === 'Vocal').sort((a, b) => a.startTick - b.startTick);
    console.log(JSON.stringify({{ matched, words: v.map(n => n.lyric || '') }}));
    """
    data = run_node_script(js)
    assert data["matched"] == 6
    assert data["words"] == ["red", "sky", "blue", "sea", "(soft", "call)"]


def test_match_to_heard_drops_skipped_multi_line_blocks_without_shredding():
    """JS matchToHeard mirrors Python: isolated stray words inside a multi-line skipped/improvised stretch
    do not anchor random shredded words onto those bars."""
    abc = (
        "X:1\nM:4/4\nL:1/16\nQ:1/4=60\n"
        'V: Vocal clef=treble name="Vocal Melody" snm="Vocal"\n'
        'V: Ins clef=treble name="Ins Melody" snm="Inst."\n'
        "K:C\n"
        "% verse\n"
        "V: Vocal\n"
        "c4d4e4f4|g4a4b4c'4|c4d4e4f4|g4a4b4c'4|c4d4e4f4|\n"
        "V: Ins\n"
        "C16|D16|E16|F16|G16|\n"
    )
    beats = [float(i) for i in range(24)]
    heard = [
        [0.0, 0.8, "red"], [1.0, 1.8, "sky"], [2.0, 2.8, "blue"], [3.0, 3.8, "sea"],
        [4.0, 4.8, "that's"], [5.0, 5.8, "random"], [6.0, 6.8, "you"], [7.0, 7.8, "moonlight"],
        [8.0, 8.8, "silver"], [9.0, 9.8, "you"], [10.0, 10.8, "velvet"], [11.0, 11.8, "morning"],
        [12.0, 12.8, "drifting"], [13.0, 13.8, "far"], [14.0, 14.8, "away"], [15.0, 15.8, "now"],
        [16.0, 16.8, "gold"], [17.0, 17.8, "moon"], [18.0, 18.8, "calm"], [19.0, 19.8, "shore"],
    ]
    lyrics = (
        "[Verse]\n"
        "red sky blue sea\n"
        "what's the lantern by the harbour wall with you\n"
        "quiet harbour bells ring out across the lane to wake you\n"
        "gold moon calm shore\n"
    )
    js = f"""
    PianoRoll.model = parseAbc({json.dumps(abc)});
    PianoRoll.renderAll = function () {{}};
    PianoRoll.commitEdit = function () {{}};
    const matched = PianoRoll.matchToHeard({json.dumps(heard)}, {json.dumps(lyrics)}, {{ beats: {json.dumps(beats)} }}, 0.6, true);
    const v = PianoRoll.model.notes.filter(n => n.voice === 'Vocal').sort((a, b) => a.startTick - b.startTick);
    console.log(JSON.stringify({{ matched, words: v.map(n => n.lyric || '') }}));
    """
    data = run_node_script(js)
    assert data["matched"] == 8
    assert data["words"][:4] == ["red", "sky", "blue", "sea"]
    assert data["words"][4:16] == [""] * 12
    assert data["words"][16:20] == ["gold", "moon", "calm", "shore"]


def test_match_to_heard_recovers_leading_misheard_word_and_pulls_late_melisma():
    """JS matchToHeard mirrors Python: recovers a misheard song-opening word before the first anchor and pulls a
    late-timestamped single-syllable opening melisma back to the section barline or post-rest onset."""
    chorus_v = '"D"f8e4d4"G"c4d4c4B4|"D"A8z4A4"G"B4d4e4B4|"D"d8z24|'
    abc = (
        "X:1\nM:4/4\nL:1/32\nQ:1/4=120\n"
        'V: Vocal clef=treble name="Vocal Melody" snm="Vocal"\n'
        'V: Ins clef=treble name="Ins Melody" snm="Inst."\n'
        "K:D\n"
        "% intro\nV: Vocal\n\"A\"z32|\"A\"z32|\nV: Ins\nA32|A32|\n"
        f"% chorus\nV: Vocal\n{chorus_v}\nV: Ins\nD32|D32|D32|\n"
        f'V: Vocal\n"D"z32|{chorus_v}\nV: Ins\nD32|D32|D32|D32|\n'
    )
    beats = [0.5 * i for i in range(40)]
    downbeats = [2.0 * i for i in range(10)]
    heard = [
        [4.0, 4.6, "Ah,"], [6.0, 6.4, "the"], [6.75, 7.0, "one"],
        [7.0, 7.25, "who"], [7.25, 7.5, "wandered"], [7.75, 8.0, "home"],
        [13.25, 14.00, "I'm"], [14.00, 14.40, "the"], [14.75, 15.00, "one"],
        [15.00, 15.25, "who"], [15.25, 15.50, "wandered"], [15.75, 16.00, "home"],
    ]
    lyrics = "[Intro]\n\n[Chorus]\nI'm the one who wandered home\nI'm the one who wandered home\n"
    js = f"""
    PianoRoll.model = parseAbc({json.dumps(abc)});
    PianoRoll.renderAll = function () {{}};
    PianoRoll.commitEdit = function () {{}};
    const matched = PianoRoll.matchToHeard(
      {json.dumps(heard)},
      {json.dumps(lyrics)},
      {{ beats: {json.dumps(beats)}, downbeats: {json.dumps(downbeats)} }},
      0.6,
      true
    );
    const v = PianoRoll.model.notes.filter(n => n.voice === 'Vocal').sort((a, b) => a.startTick - b.startTick);
    console.log(JSON.stringify({{ matched, words: v.map(n => n.lyric || '') }}));
    """
    data = run_node_script(js)
    assert data["matched"] == 14
    # First chorus opens at vocal note 0 (bar 2 beat 1); second chorus opens at vocal note 14 (bar 6 beat 1)
    assert data["words"][0] == "I'm"
    assert data["words"][1:7] == [""] * 6
    assert data["words"][7:13] == ["the", "one", "who", "wan-", "dered", "home"]
    assert data["words"][14] == "I'm"
    assert data["words"][15:21] == [""] * 6
    assert data["words"][21:27] == ["the", "one", "who", "wan-", "dered", "home"]


def _roll(steps: str, raw: str = "") -> dict:
    """A four-bar tune in the roll, `steps` run on it, and the notes and the score it is left with."""
    raw = raw or ("X:1\nT:Copying\nM:4/4\nL:1/16\nQ:1/4=100\nV: Vocal\nV: Ins\nK:C\n% verse\nV: Vocal\n"
           '"C"z4c4d4e4|f8g8|a16|b16|\nw: one two three | four five | six | sev-en |\nV: Ins\nC16|D16|E16|F16|\n')
    return run_node_script(f"""
    PianoRoll.model = parseAbc({json.dumps(raw)});
    PianoRoll.playheadTick = 0;
    PianoRoll.selectedNoteIds = [];
    const pick = function (voice, from, to) {{
      PianoRoll.selectedNoteIds = PianoRoll.model.notes.filter(n => n.voice === voice && n.startTick >= from && n.startTick < to).map(n => n.id);
    }};
    {steps}
    const line = v => PianoRoll.model.notes.filter(n => n.voice === v).sort((a, b) => a.startTick - b.startTick)
      .map(n => [n.startTick, n.pitch, n.durationTicks, (n.lyric || '').trim()]);
    const ids = PianoRoll.model.notes.map(n => n.id);
    console.log(JSON.stringify({{ vocal: line('Vocal'), ins: line('Ins'), playhead: PianoRoll.playheadTick,
      chords: PianoRoll.model.chords.map(c => [c.barIndex * 16 + c.tickInBar, c.name]).sort((a, b) => a[0] - b[0]),
      picked: PianoRoll.selectedChords, harmony: line('Harmony'), copied: PianoRoll.copied && PianoRoll.copied.count,
      unique: new Set(ids).size === ids.length, selected: PianoRoll.selectedNoteIds.length, abc: serializeToAbc(PianoRoll.model) }}));
    """)


def test_pasted_notes_keep_their_place_in_the_bar_and_replace_only_their_own_voice():
    got = _roll("pick('Vocal', 0, 16); PianoRoll.copySelectedNotes(); PianoRoll.playheadTick = 35; PianoRoll.pasteNotes();")
    assert [n[:2] for n in got["vocal"]] == [[4, 72], [8, 74], [12, 76], [16, 77], [24, 79], [32, 81], [36, 72], [40, 74], [44, 76], [48, 83]]
    assert [n[3] for n in got["vocal"]][6:9] == ["one", "two", "three"]
    assert [n[:2] for n in got["ins"]] == [[0, 60], [16, 62], [32, 64], [48, 65]]
    assert got["selected"] == 3 and got["unique"] and got["playhead"] == 48
    assert score.problems(got["abc"]) == []


def test_pasting_again_carries_on_after_the_last_paste():
    got = _roll("pick('Ins', 0, 16); PianoRoll.copySelectedNotes(); PianoRoll.playheadTick = 64;"
                "PianoRoll.pasteNotes(); PianoRoll.pasteNotes();")
    assert [n[:3] for n in got["ins"]][4:] == [[64, 60, 16], [80, 60, 16]]
    assert score.estimate(got["abc"])["bars"] == 6


def test_cut_takes_the_notes_away_and_duplicate_repeats_them_straight_after():
    cut = _roll("pick('Vocal', 0, 16); PianoRoll.cutSelectedNotes();")
    assert [n[0] for n in cut["vocal"]] == [16, 24, 32, 48]
    twice = _roll("pick('Vocal', 16, 32); PianoRoll.duplicateSelectedNotes();")
    assert [n[:2] for n in twice["vocal"]][5:] == [[32, 77], [40, 79], [48, 83]]


CHORDED = ("X:1\nT:Chords\nM:4/4\nL:1/16\nQ:1/4=100\nV: Vocal\nV: Ins\nK:C\n% verse\nV: Vocal\n"
           '"C"c8"Am"d8|e16|"F"f16|"G"g8"G7"a8|c16|d16|\nV: Ins\nC16|D16|E16|F16|G16|A16|\n')


def test_chords_go_along_with_the_bars_copied():
    first = [[0, "C"], [8, "Am"], [32, "F"], [48, "G"], [56, "G7"]]
    got = _roll("pick('Vocal', 0, 16); PianoRoll.copySelectedNotes(); PianoRoll.playheadTick = 32; PianoRoll.pasteNotes();", CHORDED)
    assert got["chords"] == [[0, "C"], [8, "Am"], [32, "C"], [40, "Am"], [48, "G"], [56, "G7"]]
    assert score.problems(got["abc"]) == []
    # Repeated to the end of the song and past it, and cut: the chords are left where they were, as Delete leaves them.
    on = _roll("pick('Vocal', 0, 16); PianoRoll.copySelectedNotes(); PianoRoll.playheadTick = 96; PianoRoll.pasteNotes(); PianoRoll.pasteNotes();", CHORDED)
    assert on["chords"] == first + [[96, "C"], [104, "Am"], [112, "C"], [120, "Am"]]
    assert _roll("pick('Vocal', 0, 16); PianoRoll.cutSelectedNotes();", CHORDED)["chords"] == first


def test_a_chord_held_into_what_is_copied_goes_along_and_one_held_past_a_paste_is_kept():
    """Bar 2 has no chord of its own: Am is still sounding.  Pasted in bar 4 it is still Am there, and bar 5 is still G7."""
    got = _roll("pick('Vocal', 16, 32); PianoRoll.copySelectedNotes(); PianoRoll.playheadTick = 48; PianoRoll.pasteNotes();", CHORDED)
    assert got["chords"] == [[0, "C"], [8, "Am"], [32, "F"], [48, "Am"], [64, "G7"]]
    back = parse_chords(got["abc"])
    assert back == got["chords"]


def parse_chords(abc: str) -> list:
    return _roll("", abc)["chords"]


def test_one_layer_copies_only_itself_and_a_few_notes_leave_the_chords_alone():
    for steps in ("PianoRoll.setLayer('Vocal'); pick('Vocal', 0, 16);", "pick('Vocal', 0, 8);", "PianoRoll.toggleHidden('Chords'); pick('Vocal', 0, 16);"):
        got = _roll(steps + "PianoRoll.copySelectedNotes(); PianoRoll.playheadTick = 32; PianoRoll.pasteNotes();", CHORDED)
        assert got["chords"] == [[0, "C"], [8, "Am"], [32, "F"], [48, "G"], [56, "G7"]], steps


def test_whole_chords_are_picked_moved_copied_repeated_and_deleted():
    chords = "PianoRoll.setLayer('Chords');"
    everything = _roll(chords + "PianoRoll.selectAll();", CHORDED)
    assert everything["picked"] == [0, 8, 32, 48, 56] and everything["selected"] == 0
    boxed = _roll(chords + "PianoRoll.tickWidth = 10; PianoRoll.rowHeight = 20; PianoRoll.selectNotesInBox(330, 0, 100, 5000, false);", CHORDED)
    assert boxed["picked"] == [32]
    up = _roll(chords + "PianoRoll.selectChords([0, 8]); PianoRoll.transposeSelectedNotes(2);", CHORDED)
    assert up["chords"][:3] == [[0, "D"], [8, "Bm"], [32, "F"]]
    gone = _roll(chords + "PianoRoll.selectChords([8, 48]); PianoRoll.deleteSelectedNotes();", CHORDED)
    assert gone["chords"] == [[0, "C"], [32, "F"], [56, "G7"]]
    twice = _roll(chords + "PianoRoll.selectChords([0, 8]); PianoRoll.duplicateSelectedNotes();", CHORDED)
    # Am is held for bar 2 as well, so the two of them last two bars, and bar 5 still has the G7 it had.
    assert twice["chords"] == [[0, "C"], [8, "Am"], [32, "C"], [40, "Am"], [64, "G7"]] and twice["picked"] == [32, 40]
    for got in (up, gone, twice):
        assert got["vocal"] == everything["vocal"] and got["ins"] == everything["ins"]
        assert parse_chords(got["abc"]) == got["chords"] and score.problems(got["abc"]) == []


def test_a_chord_dragged_over_others_and_back_leaves_them_as_they_were():
    got = _roll("const from = PianoRoll.model.chords.slice(); [16, 32, 48, 4].forEach(by => PianoRoll.moveChords(from, [0], by, 0));", CHORDED)
    assert got["chords"] == [[4, "C"], [8, "Am"], [32, "F"], [48, "G"], [56, "G7"]]
    named = run_node_script("""
    const roll = n => { PianoRoll.model = parseAbc('X:1\\nM:4/4\\nL:1/16\\nK:' + n[1] + '\\nV: Vocal\\n"' + n[0] + '"c16|\\n');
      PianoRoll.moveChords(PianoRoll.model.chords, [0], 0, n[2]); return PianoRoll.model.chords[0].name; };
    console.log(JSON.stringify([['C', 'C', 1], ['C', 'F', 1], ['Am7/G', 'C', 2], ['Bbmaj7', 'F', -1], ['F#dim', 'C', 12]].map(roll)));
    """)
    assert named == ["C#", "Db", "Bm7/A", "Amaj7", "F#dim"]


def test_choosing_a_layer_never_moves_notes_and_move_to_does():
    still = _roll("pick('Vocal', 0, 16); PianoRoll.setLayer('Ins'); PianoRoll.setLayer('Harmony'); PianoRoll.setLayer('All');")
    assert len(still["vocal"]) == 7 and len(still["ins"]) == 4 and still["harmony"] == [] and still["selected"] == 0
    only = _roll("PianoRoll.setLayer('Ins'); PianoRoll.selectAll();")
    assert only["selected"] == 4
    moved = _roll("PianoRoll.setLayer('Vocal'); pick('Vocal', 16, 32); PianoRoll.moveSelectionTo('Harmony');")
    assert [n[0] for n in moved["harmony"]] == [16, 24] and len(moved["vocal"]) == 5
    hidden = _roll("PianoRoll.toggleHidden('Ins'); PianoRoll.selectAll();")
    assert hidden["selected"] == 7


def test_chords_are_drawn_as_they_are_named():
    assert run_node_script("console.log(JSON.stringify(['Csus2', 'Csus4', 'CM7', 'Cmaj7', 'Cm7'].map(chordToMidiPitches)));") == [
        [36, 48, 50, 55], [36, 48, 53, 55], [36, 48, 52, 55, 59], [36, 48, 52, 55, 59], [36, 48, 51, 55, 58]]


def test_sections_and_chords_are_named_added_and_taken_away_by_typing():
    got = _roll("PianoRoll.nameSection(2, 'chorus'); PianoRoll.nameChord(32, ''); PianoRoll.nameChord(20, 'Dm7'); PianoRoll.nameChord(0, 'C' + String.fromCharCode(34) + '6');", CHORDED)
    assert got["chords"] == [[0, "C6"], [8, "Am"], [20, "Dm7"], [48, "G"], [56, "G7"]]
    assert parse_chords(got["abc"]) == got["chords"] and score.problems(got["abc"]) == []
    labels = [line for line in got["abc"].splitlines() if line.startswith("%")]
    assert labels == ["% verse", "% chorus"]
    gone = _roll("PianoRoll.nameSection(2, 'chorus'); PianoRoll.nameSection(2, '');", CHORDED)
    assert [line for line in gone["abc"].splitlines() if line.startswith("%")] == ["% verse"]
    assert gone["vocal"] == got["vocal"]


def _recorded(presses: str, snap: int = 1, voice: str = "Vocal") -> dict:
    """What a recording from bar 2 leaves, `presses` being [pitch, from tick, to tick] as they were played."""
    return _roll(f"""
    PianoRoll.snapTo = {16 // snap};
    let now = 0;
    PianoRoll._tickNow = () => now;
    PianoRoll.recording = {{ voice: {json.dumps(voice)}, from: 16, notes: [], begunAt: {{}} }};
    {presses}.flatMap(([p, a, b]) => [[a, 1, p], [b, 0, p]]).sort((x, y) => x[0] - y[0] || x[1] - y[1]).forEach(([t, down, p]) => {{
      now = t; if (down) {{ PianoRoll.noteOn(p); }} else {{ PianoRoll.noteOff(p); }} }});
    PianoRoll.finishRecording();""", CHORDED)


def test_what_is_played_while_recording_goes_to_the_nearest_step_in_place_of_what_was_there():
    got = _recorded("[[60, 16.3, 19.8], [62, 20.4, 23.7], [64, 24.2, 33.1]]")
    assert [n[:3] for n in got["vocal"]] == [[0, 72, 8], [8, 74, 8], [16, 60, 4], [20, 62, 4], [24, 64, 8], [32, 77, 16], [48, 79, 8], [56, 81, 8], [64, 72, 16], [80, 74, 16]]
    assert len(got["ins"]) == 6 and got["chords"] == [[0, "C"], [8, "Am"], [32, "F"], [48, "G"], [56, "G7"]] and got["selected"] == 3 and got["unique"]
    assert score.problems(got["abc"]) == []
    coarse = _recorded("[[60, 16.9, 18.2], [62, 21.1, 21.4]]", snap=4, voice="Ins")
    assert [n[:3] for n in coarse["ins"]][:4] == [[0, 60, 16], [16, 60, 4], [20, 62, 4], [32, 64, 16]] and len(coarse["vocal"]) == 8


def test_a_recording_forgives_early_held_and_repeated_notes():
    early = _recorded("[[60, 13.5, 18], [62, 5, 9]]")                        # begun in the count-in; and one only tried out in it
    assert [n[:3] for n in early["vocal"] if n[0] >= 16][0] == [16, 60, 2]
    assert 62 not in [n[1] for n in early["vocal"]]
    held = _recorded("[[60, 16, 23], [62, 20, 28]]")                         # held into the next: it ends there
    assert [n[:3] for n in held["vocal"] if 16 <= n[0] < 32] == [[16, 60, 4], [20, 62, 8]]
    chord = _recorded("[[64, 16.6, 20.1], [60, 16.4, 22], [67, 16.45, 19], [60, 23, 23.1]]", voice="Ins")      # fingers never quite together
    assert sorted(n[:3] for n in chord["ins"] if 16 <= n[0] < 32) == [[16, 60, 6], [16, 64, 4], [16, 67, 3], [23, 60, 1]]
    assert score.problems(chord["abc"]) == []
    over = _recorded("[[60, 24, 33.6]]")                                     # let go late: the next bar keeps its note
    assert [n[:3] for n in over["vocal"] if 16 <= n[0] < 48] == [[16, 76, 16], [24, 60, 8], [32, 77, 16]]
    through = _recorded("[[60, 24, 44]]")                                    # held right through it: it goes
    assert [n[:3] for n in through["vocal"] if 24 <= n[0] < 48] == [[24, 60, 20]]
    nothing = _recorded("[]")
    assert nothing["vocal"] == _roll("", CHORDED)["vocal"]


SECTIONED = ("X:1\nT:\nM:4/4\nL:1/16\nQ:1/4=100\nV: Vocal\nV: Ins\nK:C\n% intro\nV: Vocal\n\"C\"c16|\"Am\"A16|\nV: Ins\nZ2|\n"
             "% verse\nV: Vocal\n\"F\"f16|\"G\"g16|\nV: Ins\nZ2|\n% chorus\nV: Vocal\n\"C\"c8c8|\"F\"f8f8|\nV: Ins\nZ2|\n"
             "% outro\nV: Vocal\n\"C\"c16|\"C\"e16|\nV: Ins\nZ2|\n")


def test_compacting_a_section_away_takes_its_name_and_no_bar_is_written_twice():
    def left(start, end):
        got = _roll(f"pick('Vocal', {start}, {end}); PianoRoll.deleteSelectedNotes(); PianoRoll.compactEmptyBars();", SECTIONED)
        return [line[2:] for line in got["abc"].splitlines() if line.startswith("%")], len(score.vocal_bars(got["abc"])), len(got["vocal"])
    assert left(32, 64) == (["intro", "chorus", "outro"], 6, 8)          # the verse, in the middle
    assert left(96, 128) == (["intro", "verse", "chorus"], 6, 8)         # the last one
    assert left(64, 128) == (["intro", "verse"], 4, 4)                   # the last two
    assert left(0, 16) == (["intro", "verse", "chorus", "outro"], 7, 9)  # part of one: the rest of it keeps the name
    twice = _roll("PianoRoll.model.sections.push({ barIndex: 2, text: '% bridge' });", SECTIONED)
    assert len(score.vocal_bars(twice["abc"])) == 8 and "% verse" not in twice["abc"]


def test_deleting_the_end_of_the_song_takes_its_chords_and_names_too():
    def after(start, end, layer="All"):
        got = _roll(f"PianoRoll.layer = {json.dumps(layer)}; pick('Vocal', {start}, {end}); PianoRoll.deleteSelectedNotes(); PianoRoll.layer = 'All';", SECTIONED)
        return [line[2:] for line in got["abc"].splitlines() if line.startswith("%")], len(got["chords"]), len(score.vocal_bars(got["abc"]))
    assert after(64, 999) == (["intro", "verse"], 4, 4)
    assert after(80, 999) == (["intro", "verse", "chorus"], 5, 5)                                 # part of the chorus stays
    every = ["intro", "verse", "chorus", "outro"]
    assert after(64, 999, "Vocal") == (every, 8, 8)                                               # the tune alone, to write another over its chords
    assert after(32, 64) == (every, 8, 8) and after(112, 999) == (every, 8, 8)                    # the middle; and one note


def test_a_sharp_in_one_octave_does_not_change_the_note_an_octave_away():
    """A bass in octaves with the same letter sharp in one and natural in the other, in one bar: each is written so that it
    is the same note whether a sign is taken to hold in its own octave only or in every octave."""
    raw = "X:1\nM:4/4\nL:1/16\nK:D\n% verse\nV: Vocal\nz16|\nV: Ins\nz16|\n"
    data = run_node_script(f"""
        const m = parseAbc({json.dumps(raw)});
        const tune = [[75, 0], [62, 2], [74, 2], [75, 4], [63, 6], [74, 8], [62, 10], [61, 12], [73, 14]];
        m.notes = tune.map(([pitch, at], id) => ({{ id, voice: 'Ins', pitch, startTick: at, durationTicks: 2 }}));
        const abc = serializeToAbc(m);
        const read = parseAbc(abc).notes.map(n => [n.pitch, n.startTick]);
        console.log(JSON.stringify({{ tune, read, abc }}));
    """)
    order = lambda notes: sorted(notes, key=lambda n: (n[1], n[0]))
    assert order(data["read"]) == order(data["tune"])
    # and for a reader that has a sign hold in every octave
    import re
    held, heard = {"F": 1, "C": 1}, []
    for sign, letter, marks in re.findall(r"([_^=]?)([A-Ga-g])([,']*)", data["abc"].split("V: Ins\n")[1]):
        if sign:
            held[letter.upper()] = {"^": 1, "_": -1, "=": 0}[sign]
        heard.append({"C": 60, "D": 62}[letter.upper()] + (12 if letter.islower() else 0) + 12 * (marks.count("'") - marks.count(",")) + held.get(letter.upper(), 0))
    assert heard == [n[0] for n in order(data["tune"])]


def test_a_tune_started_from_an_empty_roll_is_a_whole_score():
    """It has the header every reader of ABC needs, and a sung tune nobody has named a part of is a verse."""
    data = run_node_script("""
        const from = voice => { const m = parseAbc(''); m.notes = [0, 1, 2, 3].map(i => ({ id: i + 1, voice, pitch: 62, startTick: i * 16, durationTicks: 4 })); return serializeToAbc(m); };
        const abc = from('Vocal'), again = parseAbc(abc);
        console.log(JSON.stringify({ sung: abc.split('\\n'), played: from('Ins').split('\\n'), same: serializeToAbc(again) === abc }));
    """)
    assert data["sung"][:5] == ["X:1", "T:", "M:4/4", "L:1/16", "Q:1/4=120"] and "K:C" in data["sung"]
    assert [line for line in data["sung"] if line.startswith("%")] == ["% verse"]
    assert [line for line in data["played"] if line.startswith("%")] == ["% intro"]
    assert data["same"]


def test_a_whole_section_copied_keeps_its_name_where_it_is_pasted():
    """SECTIONED: an intro, a verse, a chorus and an outro of two bars each."""
    def after(start, end, bar):
        got = _roll(f"pick('Vocal', {start}, {end}); PianoRoll.copySelectedNotes(); PianoRoll.pasteAt({bar});", SECTIONED)
        return [line[2:] for line in got["abc"].splitlines() if line.startswith("%")]
    every = ["intro", "verse", "chorus", "outro"]
    assert after(64, 96, 8) == every + ["chorus"]
    assert after(32, 96, 8) == every + ["verse", "chorus"]
    assert after(64, 80, 8) == every                                                # a bar of it is no chorus
    assert after(64, 96, 0) == ["chorus", "verse", "chorus", "outro"]                # in place of the intro
    assert after(64, 96, 1) == ["intro", "chorus", "verse", "chorus", "outro"]       # over a part of two: the verse goes on after it

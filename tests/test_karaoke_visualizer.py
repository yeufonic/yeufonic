"""Tests for the Karaoke visualizer mode: ABC lyric timing, 3-line rolling slots, and settings."""
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PIANOROLL_JS = ROOT / "app" / "static" / "pianoroll.js"
VISUALIZER_JS = ROOT / "app" / "static" / "visualizer.js"
INDEX_HTML = ROOT / "app" / "static" / "index.html"


def run_vis_node(js_code: str) -> dict:
    script = f"""
    const pr = require({json.dumps(str(PIANOROLL_JS))});
    const vis = require({json.dumps(str(VISUALIZER_JS))});
    const opts = {{ parseAbc: pr.parseAbc, buildTimeMap: pr.PianoRoll.buildTimeMap }};
    {js_code}
    """
    res = subprocess.run(["node", "-e", script], capture_output=True, text=True, check=True)
    return json.loads(res.stdout)


def test_extract_abc_words_joins_hyphens_across_melisma():
    abc = (
        "X:1\nT:Test\nM:4/4\nL:1/16\nQ:1/4=120\n"
        "V: Vocal\nV: Ins\nK:C\n"
        "% verse\n"
        "V: Vocal\n"
        "c4 d4 e4 f4 | g4 a4 g8 |\n"
        "w: Lan- _ tern | _ light _ |\n"
        "V: Ins\nZ2|\n"
    )
    data = run_vis_node(f"""
    const model = pr.parseAbc({json.dumps(abc)});
    const ext = vis.extractAbcWords(model);
    console.log(JSON.stringify(ext.words));
    """)
    assert [w["text"] for w in data] == ["Lantern", "light"]
    assert data[0]["startTick"] == 0
    assert data[0]["endTick"] == 12
    assert data[1]["startTick"] == 20


def test_build_timed_lyrics_aligns_lines_and_extends_melisma():
    abc = (
        "X:1\nT:Harbour\nM:4/4\nL:1/16\nQ:1/4=120\n"
        "V: Vocal\nV: Ins\nK:C\n"
        "% intro\n"
        "V: Vocal\n\"C\"z16|\"G\"z16|\n"
        "V: Ins\nC8 G8|G8 D8|\n"
        "% verse\n"
        "V: Vocal\n"
        "c4 d4 e4 f4 | g4 a4 g4 e4 | d4 c4 d4 e4 | c8 c8 |\n"
        "w: lan- tern glows by | har- bour wall | Rain comes down u- | pon the |\n"
        "V: Ins\nZ4|\n"
        "V: Vocal\n"
        "d4 e4 f4 g4 | a8 g8 |\n"
        "w: qui- et bay _ | _ _ |\n"
        "V: Ins\nZ2|\n"
    )
    lyrics = (
        "[Intro]\n\n"
        "[Verse]\n"
        "The lantern glows by harbour wall\n"
        "Rain comes down upon the quiet bay\n"
    )
    data = run_vis_node(f"""
    const built = vis.buildTimedLyricsFromAbc({json.dumps(abc)}, {json.dumps(lyrics)}, null, opts);
    console.log(JSON.stringify(built.lines));
    """)
    sing = [l for l in data if not l["isSection"]]
    assert len(sing) == 2
    # Missing leading word "The" is tolerated and full lyric text is preserved
    assert sing[0]["text"] == "The lantern glows by harbour wall"
    assert sing[0]["section"] == "Verse"
    assert abs(sing[0]["startTime"] - 4.0) < 0.01  # 2 bars intro at 120 BPM = 4.0s
    assert sing[1]["text"] == "Rain comes down upon the quiet bay"
    # Second line extends across the held melisma notes in bar 8 (up to 16.0s)
    assert sing[1]["startTime"] > sing[0]["endTime"] - 0.01
    assert sing[1]["endTime"] >= 15.5


def test_build_timed_lyrics_falls_back_to_abc_phrases_without_text():
    abc = (
        "X:1\nT:Score Only\nM:4/4\nL:1/16\nQ:1/4=120\n"
        "V: Vocal\nK:C\n"
        "% verse\n"
        "V: Vocal\n"
        "c4 d4 e4 z4 | z8 f4 g4 | a4 b4 c'8 |\n"
        "w: One two three | four five | six se- ven |\n"
    )
    data = run_vis_node(f"""
    const built = vis.buildTimedLyricsFromAbc({json.dumps(abc)}, "", null, opts);
    console.log(JSON.stringify(built.lines));
    """)
    sing = [l for l in data if not l["isSection"]]
    assert [l["text"] for l in sing] == ["One two three", "four five six seven"]
    assert sing[0]["startTime"] == 0
    assert sing[1]["startTime"] == 3.0


def test_karaoke_3_slot_paging_replaces_top_line_on_third_line_and_handles_breaks():
    lines = [
        {"id": 0, "text": "Line zero", "isSection": False, "section": "Verse", "startTime": 10.0, "endTime": 13.0},
        {"id": 1, "text": "Line one", "isSection": False, "section": "Verse", "startTime": 13.0, "endTime": 16.0},
        {"id": 2, "text": "Line two", "isSection": False, "section": "Verse", "startTime": 16.0, "endTime": 19.0},
        {"id": 3, "text": "Line three", "isSection": False, "section": "Verse", "startTime": 19.0, "endTime": 22.0},
        {"id": 4, "text": "Line four", "isSection": False, "section": "Verse", "startTime": 22.0, "endTime": 25.0},
        # 12 second instrumental break before chorus
        {"id": 5, "text": "Chorus one", "isSection": False, "section": "Chorus", "startTime": 37.0, "endTime": 40.0},
        {"id": 6, "text": "Chorus two", "isSection": False, "section": "Chorus", "startTime": 40.0, "endTime": 43.0},
    ]
    data = run_vis_node(f"""
    const lines = {json.dumps(lines)};
    const times = [3.0, 7.5, 11.5, 14.5, 17.5, 20.5, 23.5, 30.0, 35.0, 38.0, 50.0];
    const out = times.map(t => {{
      const s = vis.computeKaraokeState(lines, t);
      return {{
        t,
        phase: s.phase,
        countdown: s.countdown,
        slots: s.slots.map(sl => sl ? [sl.line.text, sl.state] : null)
      }};
    }});
    console.log(JSON.stringify(out));
    """)
    by_t = {item["t"]: item for item in data}

    # Intro (>5s out): shows first 3 lines, no countdown yet
    assert by_t[3.0]["phase"] == "intro"
    assert by_t[3.0]["countdown"] is None
    assert by_t[3.0]["slots"] == [["Line zero", "next"], ["Line one", "upcoming"], ["Line two", "upcoming"]]

    # Lead-in (2.5s out): countdown active
    assert by_t[7.5]["phase"] == "leadin"
    assert abs(by_t[7.5]["countdown"] - 2.5) < 0.01

    # Singing line 0 (slot 0 active)
    assert by_t[11.5]["slots"] == [["Line zero", "active"], ["Line one", "next"], ["Line two", "upcoming"]]

    # Singing line 1 (slot 1 active, line 0 stays quiet in slot 0)
    assert by_t[14.5]["slots"] == [["Line zero", "past"], ["Line one", "active"], ["Line two", "next"]]

    # Singing line 2 (slot 2 active): top slot is replaced with Line three
    assert by_t[17.5]["slots"] == [["Line three", "next"], ["Line one", "past"], ["Line two", "active"]]

    # Singing line 3 (slot 0 active): middle slot is replaced with Line four
    assert by_t[20.5]["slots"] == [["Line three", "active"], ["Line four", "next"], ["Line two", "past"]]

    # Singing line 4 (slot 1 active): does not pre-spoil Chorus one across the 12s break
    assert by_t[23.5]["slots"] == [["Line three", "past"], ["Line four", "active"], None]

    # Mid-instrumental break: resets cleanly to Chorus block in slots 0..1
    assert by_t[30.0]["phase"] == "instrumental"
    assert by_t[30.0]["slots"] == [["Chorus one", "next"], ["Chorus two", "upcoming"], None]

    # Lead-in before Chorus: 2.0s countdown
    assert by_t[35.0]["phase"] == "leadin"
    assert abs(by_t[35.0]["countdown"] - 2.0) < 0.01

    # Singing Chorus one at slot 0
    assert by_t[38.0]["slots"] == [["Chorus one", "active"], ["Chorus two", "next"], None]

    # Outro after last line fades
    assert by_t[50.0]["phase"] == "outro"


def test_karaoke_active_line_lingers_and_fades_out_smoothly():
    lines = [
        {"id": 0, "text": "Hold the last note", "isSection": False, "section": "Verse", "startTime": 5.0, "endTime": 8.0},
        {"id": 1, "text": "Next phrase arrives", "isSection": False, "section": "Verse", "startTime": 11.0, "endTime": 14.0},
        # 10s instrumental break
        {"id": 2, "text": "After the break", "isSection": False, "section": "Chorus", "startTime": 24.0, "endTime": 27.0},
    ]
    data = run_vis_node(f"""
    const lines = {json.dumps(lines)};
    const times = [4.90, 5.05, 5.35, 8.4, 9.2, 9.8, 10.6, 10.90, 11.05, 14.5, 15.6, 16.6];
    const out = times.map(t => {{
      const s = vis.computeKaraokeState(lines, t);
      return {{
        t,
        phase: s.phase,
        fade: s.fade,
        s0: s.slots[0] ? {{ text: s.slots[0].line.text, state: s.slots[0].state, glow: s.slots[0].glow, alpha: s.slots[0].alpha, progress: s.slots[0].progress }} : null,
        s1: s.slots[1] ? {{ text: s.slots[1].line.text, state: s.slots[1].state, glow: s.slots[1].glow, alpha: s.slots[1].alpha }} : null
      }};
    }});
    console.log(JSON.stringify(out));
    """)
    by_t = {item["t"]: item for item in data}

    # Smooth fade-in: gentle warm-up just before startTime, blooming smoothly to full glow
    assert by_t[4.90]["s0"]["state"] == "next"
    assert 0.05 < by_t[4.90]["s0"]["glow"] < 0.65
    assert by_t[5.05]["s0"]["state"] == "active"
    assert by_t[4.90]["s0"]["glow"] < by_t[5.05]["s0"]["glow"] < 1.0
    assert by_t[5.35]["s0"]["glow"] == 1

    # 0.4s past endTime: still actively highlighted for held final syllables, bar still approaching end
    assert by_t[8.4]["s0"]["state"] == "active"
    assert by_t[8.4]["s0"]["glow"] == 1
    assert 0.85 < by_t[8.4]["s0"]["progress"] < 1.0

    # During cool-down after linger: smoothly fading glow instead of snapping to 0
    assert by_t[9.2]["s0"]["state"] == "past"
    assert 0.3 < by_t[9.2]["s0"]["glow"] < 0.9
    assert 0.0 < by_t[9.8]["s0"]["glow"] < by_t[9.2]["s0"]["glow"]
    assert by_t[10.6]["s0"]["glow"] == 0

    # Following line warms up and blooms smoothly into active state too
    assert by_t[10.90]["s1"]["state"] == "next"
    assert 0.05 < by_t[10.90]["s1"]["glow"] < 0.65
    assert by_t[11.05]["s1"]["state"] == "active"
    assert by_t[10.90]["s1"]["glow"] < by_t[11.05]["s1"]["glow"] < 1.0

    # End of block before instrumental break: lingers active then dissolves smoothly
    assert by_t[14.5]["s1"]["state"] == "active"
    assert by_t[15.6]["phase"] == "singing"
    assert 0.1 < by_t[15.6]["fade"] < 0.9
    assert by_t[15.6]["s1"]["glow"] > 0.1

    # Start of instrumental break: upcoming block fades in gently
    assert by_t[16.6]["phase"] == "instrumental"
    assert by_t[16.6]["s0"]["text"] == "After the break"
    assert 0.0 < by_t[16.6]["s0"]["alpha"] < 1.0


def test_karaoke_visualizer_mode_setting_and_toolbar(client):
    html = INDEX_HTML.read_text(encoding="utf-8")
    assert 'data-mode="karaoke"' in html

    for mode in ("karaoke", "video"):
        res = client.put("/api/settings", json={"key": "appearance.visualizer_mode", "value": mode})
        assert res.status_code == 200
        saved = {item["key"]: item["value"] for item in res.json()["settings"]}
        assert saved["appearance.visualizer_mode"] == mode


def test_direct_waveform_sync_overrides_abc_and_ignores_beat_remap():
    abc = (
        "X:1\nT:Harbour\nM:4/4\nL:1/16\nQ:1/4=120\n"
        "V: Vocal\nK:C\n"
        "% verse\n"
        "V: Vocal\n"
        "c4 d4 e4 f4 | g8 z8 |\n"
        "w: Lan- tern glows by | bay |\n"
    )
    lyrics = "[Verse]\nLantern glows by bay\n\n[Chorus]\nShine on\n"
    sync_payload = {
        "has": True,
        "running": False,
        "can_sync": True,
        "lines": [
            {"section": "Verse", "text": "Lantern glows by bay", "start": 12.5, "end": 15.2, "words": []},
            {"section": "Chorus", "text": "Shine on", "start": 28.0, "end": 30.4, "words": []},
        ],
    }
    data = run_vis_node(f"""
    vis.syncCache = {{ "t1": {json.dumps(sync_payload)} }};
    vis.currentTake = {{ id: "t1", abc: {json.dumps(abc)}, lyrics: {json.dumps(lyrics)} }};
    vis.parseLyrics();
    // Beat remap must NOT clobber direct waveform sync
    vis.remapAbcLyrics({{ beats: [0, 0.5, 1.0, 1.5], downbeats: [0] }});
    const sing = vis.lyricsLines.filter(l => !l.isSection);
    const secs = vis.lyricsLines.filter(l => l.isSection);
    console.log(JSON.stringify({{
      hasTimings: vis.hasTimings,
      hasDirectSync: vis.hasDirectSync,
      sing: sing.map(l => ({{ text: l.text, section: l.section, startTime: l.startTime, endTime: l.endTime }})),
      secs: secs.map(s => s.text)
    }}));
    """)
    assert data["hasTimings"] is True
    assert data["hasDirectSync"] is True
    assert data["secs"] == ["Verse", "Chorus"]
    assert data["sing"][0]["startTime"] == 12.5
    assert data["sing"][0]["endTime"] == 15.2
    assert data["sing"][1]["startTime"] == 28.0


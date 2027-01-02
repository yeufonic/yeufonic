"""Jam's scratch passes live in a hidden space of their own.

A pass is a real take, so it renders like any other, but it is kept out of the spaces, the library
and Trash.  Takes made from one go to the space its Jam was opened from, as takes of their own."""
import pytest

from app.db import JAM_SPACE, TRASH_SPACE, execute, one, rows

from conftest import make_take
from test_score import GOOD


def roll(client, **body):
    reply = client.post("/api/jam/roll", json={"title": "Night drive · Pass #1", "style": "synthwave", **body})
    assert reply.status_code == 200, reply.text
    return reply.json()


def a_pass(client, space_id="default"):
    made = roll(client, space_id=space_id, instrumental=False, lyrics="[verse]\nla la la")
    execute("UPDATE takes SET status = 'done', abc = ? WHERE id = ?", (GOOD, made["id"]))
    return made["id"]


def where(take_id):
    return one("SELECT space_id, parent_id, trashed_from FROM takes WHERE id = ?", (take_id,))


def test_a_pass_is_hidden_and_remembers_its_jams_space(client):
    space = client.post("/api/spaces", json={"name": "Ideas"}).json()
    made = roll(client, space_id=space["id"])
    assert where(made["id"]) == {"space_id": JAM_SPACE, "parent_id": None, "trashed_from": space["id"]}
    assert JAM_SPACE not in [s["id"] for s in client.get("/api/spaces").json()]
    assert client.get("/api/takes").json() == []
    assert client.get(f"/api/takes?space_id={space['id']}").json() == []


def test_a_full_song_is_a_take_in_the_jams_space(client):
    space = client.post("/api/spaces", json={"name": "Ideas"}).json()
    made = roll(client, space_id=space["id"], snippet=False, max_duration=360)
    assert where(made["id"]) == {"space_id": space["id"], "parent_id": None, "trashed_from": None}
    # its cap is Settings', which a longer score raises; a pass's length is Jam's
    assert made["cap_typed"] == 0 and made["lyrics"] == "[instrumental]"
    short = roll(client, max_duration=90)
    assert short["cap_typed"] == 1 and short["max_duration"] == 90 and short["lyrics"] == "[intro]\n[verse]"
    assert client.post("/api/jam/roll", json={"snippet": False, "space_id": TRASH_SPACE}).status_code == 400
    assert client.post("/api/jam/roll", json={"snippet": False, "space_id": JAM_SPACE}).status_code == 400


def test_a_pass_for_a_space_that_is_gone_belongs_to_default(client):
    made = roll(client, space_id="gone")
    assert where(made["id"])["trashed_from"] == "default"


def test_deleting_a_pass_is_for_good(client):
    take_id = a_pass(client)
    reply = client.delete(f"/api/takes/{take_id}").json()
    assert reply["permanent"] is True
    assert one("SELECT id FROM takes WHERE id = ?", (take_id,)) is None


def test_the_scratch_space_cannot_be_renamed_deleted_or_moved_into(client):
    take = make_take()
    assert client.put(f"/api/spaces/{JAM_SPACE}", json={"name": "Mine"}).status_code == 400
    assert client.delete(f"/api/spaces/{JAM_SPACE}").status_code == 400
    assert client.post(f"/api/takes/{take['id']}/move", json={"space_id": JAM_SPACE}).status_code == 400
    assert where(take["id"])["space_id"] == "default"
    reply = client.post("/api/songs", json={"lyrics": "[Verse]\nla la", "space_id": JAM_SPACE})
    assert reply.status_code == 400 and "Jam" in reply.json()["detail"]
    # a space of the user's own may share its name
    assert client.post("/api/spaces", json={"name": "Jam Scratch"}).status_code == 200


def test_keeping_a_pass_moves_it_to_a_space(client):
    space = client.post("/api/spaces", json={"name": "Ideas"}).json()
    take_id = a_pass(client, space["id"])
    assert client.post(f"/api/takes/{take_id}/move", json={"space_id": space["id"]}).status_code == 200
    assert where(take_id) == {"space_id": space["id"], "parent_id": None, "trashed_from": None}
    assert [t["id"] for t in client.get(f"/api/takes?space_id={space['id']}").json()] == [take_id]


def test_a_pass_sent_to_trash_restores_to_its_jams_space(client):
    space = client.post("/api/spaces", json={"name": "Ideas"}).json()
    take_id = a_pass(client, space["id"])
    client.post(f"/api/takes/{take_id}/move", json={"space_id": TRASH_SPACE})
    assert where(take_id) == {"space_id": TRASH_SPACE, "parent_id": None, "trashed_from": space["id"]}
    assert client.post(f"/api/takes/{take_id}/restore").json()["space_id"] == space["id"]


def test_takes_made_from_a_pass_go_to_its_jams_space_as_takes_of_their_own(client):
    space = client.post("/api/spaces", json={"name": "Ideas"}).json()
    take_id = a_pass(client, space["id"])
    made = [m["id"] for m in client.post(f"/api/takes/{take_id}/tries", json={"count": 2}).json()["created"]]
    made += [m["id"] for m in client.post(f"/api/takes/{take_id}/variations",
                                          json={"interpretations": ["tight"]}).json()["created"]]
    made.append(client.post(f"/api/takes/{take_id}/revoice").json()["id"])
    made.append(client.post(f"/api/takes/{take_id}/instrumental", json={}).json()["id"])
    for made_id in made:
        assert where(made_id) == {"space_id": space["id"], "parent_id": None, "trashed_from": None}, made_id
    assert rows("SELECT id FROM takes WHERE parent_id = ?", (take_id,)) == []


def test_storage_offers_the_passes_and_clears_them(client, data_dir):
    take_id = a_pass(client)
    folder = data_dir / "takes" / "t-jam"
    folder.mkdir(parents=True)
    audio = folder / "pass.flac"
    audio.write_bytes(b"fLaC" + b"\0" * 4096)
    execute("UPDATE takes SET audio_path = ? WHERE id = ?", (str(audio), take_id))
    kept = make_take()
    item = next(i for i in client.get("/api/storage").json()["items"] if i["id"] == "jam")
    assert item["bytes"] >= 4100 and item["blocked"] is None

    # not while a pass is being made
    cooking = roll(client)
    item = next(i for i in client.get("/api/storage").json()["items"] if i["id"] == "jam")
    assert item["blocked"]
    execute("UPDATE takes SET status = 'done' WHERE id = ?", (cooking["id"],))

    reply = client.post("/api/storage/reclaim", json={"ids": ["jam"]}).json()
    assert reply["freed"] >= 4100
    assert rows("SELECT id FROM takes WHERE space_id = ?", (JAM_SPACE,)) == []
    assert not folder.exists()
    assert one("SELECT id FROM takes WHERE id = ?", (kept["id"],))


def test_a_pass_gets_no_picture_until_it_is_kept(client, monkeypatch):
    from app import artwork, jobs
    started = []
    monkeypatch.setattr(artwork, "automatic", lambda: True)
    monkeypatch.setattr(jobs, "start_art", lambda take_id, style=None: started.append(take_id))
    take_id = a_pass(client)
    jobs.art_for_new_take(take_id)
    assert started == []
    client.post(f"/api/takes/{take_id}/move", json={"space_id": "default"})
    assert started == [take_id]


def test_rock_and_roll_plans_again_and_a_roll_keeps_the_seeds_score(client):
    from app import jobs
    seed = make_take(kind="instrumental", abc=GOOD, lyrics="[intro]\n[verse]\n[chorus]\n[outro]")
    kept = roll(client, base_take_id=seed["id"], lock_score=True)
    assert kept["abc"] and kept["auto_render"] == 0
    planned = roll(client, base_take_id=seed["id"], lock_score=False, structure=seed["lyrics"])
    assert planned["abc"] == "" and planned["auto_render"] == 1
    assert planned["lyrics"] == "[intro]\n[verse]\n[chorus]\n[outro]"
    queued = list(jobs.QUEUE._queue)
    assert [(job["kind"], job["id"]) for job in queued][-2:] == [("render", kept["id"]), ("plan", planned["id"])]
    # a structure the planner cannot follow is planned freely, not refused
    loose = roll(client, structure="[interlude]\n[verse]")
    assert loose["lyrics"] == "[intro]\n[verse]"


def test_the_pass_length_is_a_setting(client):
    spec = {item["key"]: item for item in client.get("/api/settings").json()["settings"]}["jam.pass_seconds"]
    assert spec["default"] == "40" and spec["group"] == "audio"


def test_planning_or_rendering_a_pass_in_the_editor_makes_a_new_take(client):
    space = client.post("/api/spaces", json={"name": "Ideas"}).json()
    take_id = a_pass(client, space["id"])
    before = one("SELECT status, abc, seed, max_duration FROM takes WHERE id = ?", (take_id,))
    rendered = client.post(f"/api/takes/{take_id}/render", json={}).json()
    planned = client.post(f"/api/takes/{take_id}/replan", json={}).json()
    for reply in (rendered, planned):
        made = one("SELECT space_id, parent_id, title, cap_typed, max_duration, status FROM takes WHERE id = ?", (reply["id"],))
        assert reply["id"] != take_id
        assert made["space_id"] == space["id"] and made["parent_id"] is None and made["status"] == "queued"
        assert made["title"] == "Night drive · Pass #1" and made["cap_typed"] == 0 and made["max_duration"] > 40
    # the pass itself is as it was, still a scratch pass
    assert one("SELECT status, abc, seed, max_duration FROM takes WHERE id = ?", (take_id,)) == before
    assert where(take_id)["space_id"] == JAM_SPACE
    # a take of the person's own is still planned and rendered in place
    own = make_take(abc=GOOD)
    assert client.post(f"/api/takes/{own['id']}/render", json={}).json()["id"] == own["id"]


def test_a_score_edited_in_the_editor_goes_onto_the_new_take_not_the_pass(client):
    space = client.post("/api/spaces", json={"name": "Ideas"}).json()
    take_id = a_pass(client, space["id"])
    before = one("SELECT abc FROM takes WHERE id = ?", (take_id,))["abc"]
    edited = before.replace("Q:1/4=", "Q:1/4=1", 1) if "Q:1/4=" in before else before + "\n"
    assert edited != before
    made = client.post(f"/api/takes/{take_id}/render", json={"abc": edited}).json()
    assert one("SELECT abc FROM takes WHERE id = ?", (made["id"],))["abc"] == edited
    assert one("SELECT abc FROM takes WHERE id = ?", (take_id,))["abc"] == before
    # a take of the person's own ignores it: its score is saved with the score route
    own = make_take(abc=GOOD)
    client.post(f"/api/takes/{own['id']}/render", json={"abc": "X:1"})
    assert one("SELECT abc FROM takes WHERE id = ?", (own["id"],))["abc"] == GOOD


def test_a_pass_can_start_at_a_section_of_the_kept_score(client):
    body = GOOD[GOOD.index("% intro"):]
    two = GOOD.rstrip("\n") + "\n" + body.replace("% intro", "% chorus")
    seed = make_take(abc=two, lyrics="[intro]\n\n[verse]\nla la la\n\n[chorus]\nhey hey\n")
    marks = [line for line in two.splitlines() if line.startswith("% ")]
    later = marks[1][2:].strip()
    made = roll(client, base_take_id=seed["id"], lock_score=True, instrumental=False,
                lyrics=seed["lyrics"], start_section=later)
    abc = made["abc"]
    assert abc.startswith("X:1") and "K:" in abc
    assert [line for line in abc.splitlines() if line.startswith("% ")][0] == marks[1]
    # a section the score does not have leaves it whole
    whole = roll(client, base_take_id=seed["id"], lock_score=True, instrumental=True, start_section="coda")
    assert [line for line in whole["abc"].splitlines() if line.startswith("% ")][0] == marks[0]


def test_jam_sync_wiring_and_transport_hooks():
    from pathlib import Path
    root = Path(__file__).resolve().parent.parent / "app" / "static"
    jam_js = (root / "jam.js").read_text(encoding="utf-8")
    app_js = (root / "app.js").read_text(encoding="utf-8")
    css = (root / "styles.css").read_text(encoding="utf-8")

    # Sync button in Roll History header, click handler, and 0/1-9 keyboard jump
    assert 'data-jam-act="toggle-sync"' in jam_js
    assert "act === 'toggle-sync'" in jam_js
    assert "linearRampToValueAtTime(target, now + 0.008)" in jam_js
    assert "if (JamSync.enabled) { JamSync.disable({ handoff: true }); }" in jam_js
    assert "function jumpToSyncPass(num)" in jam_js
    assert "/^[0-9]$/.test(event.key)" in jam_js
    assert ".jam-sync-btn.on" in css

    # Bottom transport bar delegates cleanly to Jam Sync when active
    for hook in ("isSyncActive", "isSyncPlaying", "syncClock", "syncSeek", "syncNudge", "onVolumeChange", "onRateChange", "stopSyncForMain"):
        assert hook in jam_js, f"Missing window.Jam.{hook} export in jam.js"
        assert hook in app_js, f"Missing window.Jam.{hook} hook in app.js"

    # Jam lyrics button in Vocals row and shared lyrics modal hook
    html = (root / "index.html").read_text(encoding="utf-8")
    assert 'data-jam-act="edit-lyrics"' in jam_js
    assert "window.openLyricsEditor" in jam_js and "window.openLyricsEditor = openLyricsEditor" in app_js
    assert 'id="lyrics-reset"' in html and 'id="lyrics-modal-write"' in html
    assert "#lyrics-modal { z-index: 70; }" in css and "#write-modal { z-index: 72; }" in css


def test_jam_edited_lyrics_align_to_vocal_seed_and_plan_from_instrumental_seed(client):
    from app import instrumental, jobs

    # 1. Vocal Seed with edited lyrics keeps the locked score and aligns the new words.
    vocal_seed = make_take(kind="song", abc=GOOD, lyrics="[verse]\nOld harbour lights\n")
    edited = "[verse]\nNew lantern glow\n"
    p1 = roll(client, base_take_id=vocal_seed["id"], lock_score=True, instrumental=False, lyrics=edited)
    assert p1["lyrics"] == edited.strip()
    assert p1["auto_render"] == 0 and p1["abc"].startswith("X:1")
    assert one("SELECT lyrics FROM takes WHERE id = ?", (vocal_seed["id"],))["lyrics"] == "[verse]\nOld harbour lights\n"
    assert list(jobs.QUEUE._queue)[-1]["kind"] == "render"

    # 2. Instrumental Seed turned into a vocal pass cannot lock onto an unsung score: it plans a vocal melody.
    inst_abc = instrumental.tune_on_instrument(GOOD)
    assert not instrumental.sings(inst_abc)
    inst_seed = make_take(kind="instrumental", abc=inst_abc, lyrics="[verse]")
    added = "[verse]\nSinging over the tide\n"
    p2 = roll(client, base_take_id=inst_seed["id"], lock_score=True, instrumental=False, lyrics=added)
    assert p2["kind"] == "song" and p2["lyrics"] == added.strip()
    assert p2["abc"] == "" and p2["auto_render"] == 1
    assert list(jobs.QUEUE._queue)[-1]["kind"] == "plan"


def test_jam_vocal_tags_do_not_conflict_and_lead_parts():
    from pathlib import Path
    jam_js = (Path(__file__).resolve().parent.parent / "app" / "static" / "jam.js").read_text(encoding="utf-8")
    assert "var GENDER_VOCAL_RE =" in jam_js and "var ANY_VOCAL_RE =" in jam_js
    compile_block = jam_js[jam_js.index("function compileStyle("):jam_js.index("function computeDiffs(")]
    parts_block = jam_js[jam_js.index("function partsFromStyle("):jam_js.index("function applyLoraSong(")]
    assert "if (GENDER_VOCAL_RE.test(low)) { return; }" in parts_block
    assert "if (GENDER_VOCAL_RE.test(p.name)) { return; }" in compile_block
    assert "if (s.vocals === 'instrumental' && ANY_VOCAL_RE.test(p.name)) { return; }" in compile_block
    assert compile_block.index("tokens.push(tonePrefix + vLabel)") < compile_block.index("sorted.forEach(")


def test_jam_vocal_shift_applies_light_style_grip():
    from pathlib import Path
    jam_js = (Path(__file__).resolve().parent.parent / "app" / "static" / "jam.js").read_text(encoding="utf-8")
    assert "VOCAL_SHIFT_CFG = 1.15" in jam_js
    assert "seedVocals:" in jam_js
    assert "function vocalsOfTake(" in jam_js
    grip_block = jam_js[jam_js.index("function effectiveGrip("):jam_js.index("var SECTION_CACHE")]
    assert "JamState.seedVocals" in grip_block and "VOCAL_SHIFT_CFG" in grip_block


def test_jam_custom_vocal_tone_dropdown_and_persistence():
    import json
    import subprocess
    from pathlib import Path

    root = Path(__file__).resolve().parent.parent / "app" / "static"
    jam_js = (root / "jam.js").read_text(encoding="utf-8")
    css = (root / "styles.css").read_text(encoding="utf-8")

    # 1. Dropdown UI, default None option, CSS pill wrapper, and session/pass persistence hooks
    assert '<select id="jam-custom-tone" class="jam-tone-custom-select"' in jam_js
    assert "<option value=\"\"' + (!customTone ? ' selected' : '') + '>' + escHtml(t('None')) + '</option>" in jam_js
    tone_row_start = jam_js.index("VOCAL_TONES.map(")
    assert tone_row_start < jam_js.index("customToneHtml +", tone_row_start)
    assert ".jam-tone-custom-wrap" in css and "select.jam-tone-custom-select" in css

    for marker in (
        "customTone: '',",
        "customTone: JamState.customTone,",
        "JamState.customTone = typeof s.customTone === 'string' ? s.customTone : '';",
        "JamState.customTone = '';",
        "JamState.customTone = s.customTone || '';",
        "if (tg.id === 'jam-custom-tone')",
    ):
        assert marker in jam_js, f"Missing customTone marker: {marker}"

    # 2. All 48 timbres, typo fixes, prompt compilation ordering/dedup, and diff badges in Node
    custom_slice = jam_js[jam_js.index("var CUSTOM_VOCAL_TONES"):jam_js.index("  // 4x4 grid")]
    vibe_slice = jam_js[jam_js.index("var VIBE_GRID ="):jam_js.index("\n  var LEVEL_LABELS")]
    fn_slice = jam_js[jam_js.index("function vibeInfo("):jam_js.index("  function pendingChangeCount(")]
    script = "\n".join([
        "function t(s) { return s; }",
        "function jamLora(name) { return name ? { trigger: 'kermit' } : null; }",
        "function vibeLabel(w) { return w; }",
        "function vocalsLabel(v) { return v; }",
        "function sectionLabel(s) { return s; }",
        "function performanceLabel(p) { return p; }",
        "function gripLabel(g) { return g; }",
        "var JamState = {};",
        custom_slice,
        vibe_slice,
        fn_slice,
        """
        const base = {
          parts: [{ name: 'Indie rock', cat: 'genre', level: 2 }],
          vibe: { x: 0.5, y: 0.5 },
          bpm: 110,
          vocals: 'male',
          tones: ['Warm'],
          customTone: '',
          lyrics: 'la',
          key: '', startSection: '', performance: '', grip: '', polish: 'polished',
          voiceMix: {}, styleLora: ''
        };
        const withBaritone = Object.assign({}, base, { customTone: 'Baritone' });
        const compiled = compileStyle(withBaritone);
        const withLora = compileStyle(Object.assign({}, withBaritone, { styleLora: 'voice-lora' }));
        const deduped = compileStyle(Object.assign({}, base, { tones: [], customTone: 'Male vocal' }));
        const inst = compileStyle(Object.assign({}, base, { vocals: 'instrumental', customTone: 'Falsetto' }));
        const addDiff = computeDiffs(base, Object.assign({}, base, { customTone: 'Falsetto' }));
        const remDiff = computeDiffs(Object.assign({}, base, { customTone: 'Falsetto' }), base);
        console.log(JSON.stringify({ tones: CUSTOM_VOCAL_TONES, compiled, withLora, deduped, inst, addDiff, remDiff }));
        """,
    ])
    res = subprocess.run(["node", "-e", script], capture_output=True, text=True, check=True)
    got = json.loads(res.stdout)

    tones = got["tones"]
    assert len(tones) == 48
    assert "barriton" not in [x.lower() for x in tones]
    assert "theatrical vocall" not in [x.lower() for x in tones]
    for expected in ("Bass", "Baritone", "Tenor", "Theatrical vocal", "Falsetto", "Fry scream", "Spoken word", "Nasal vocal"):
        assert expected in tones

    compiled = got["compiled"].split(", ")
    assert compiled[0] == "baritone"
    assert "warm male vocal" in compiled
    assert compiled.index("baritone") < compiled.index("indie rock")
    with_lora = got["withLora"].split(", ")
    assert with_lora[0] == "kermit" and with_lora[1] == "baritone"
    assert got["deduped"].split(", ").count("male vocal") == 1
    assert "instrumental" in got["inst"] and "falsetto" not in got["inst"]
    assert {"text": "+ Falsetto", "cls": "add"} in got["addDiff"]
    assert {"text": "\u2212 Falsetto", "cls": "rem"} in got["remDiff"]


MALE_SCORE = (
    "X:1\nT:Harbor\nM:4/4\nL:1/8\nQ:1/4=96\n"
    "V: Vocal clef=treble\nV: Ins clef=treble\nK:Bb\n"
    "% verse\n"
    "V: Vocal\n"
    "\"Bb\"F2 B,2 C2 D2 | \"Eb\"E2 D2 C2 B,2 | \"F\"F2 G2 A2 B2 | \"Bb\"F4 z4 |\n"
    "w: Lan- terns on the | pier glow- ing in | the rain to- night | now |\n"
    "\"Bb\"F2 B,2 C2 D2 | \"Eb\"E2 D2 C2 B,2 | \"F\"F2 G2 A2 F2 | \"Bb\"B,4 z4 |\n"
    "w: sil- ver on the | tide drif- ting in | to o- pen sea | here |\n"
    "V: Ins\n"
    "B2 d2 f2 d2 | e2 g2 b2 g2 | f2 a2 c'2 a2 | B4 z4 |\n"
    "B2 d2 f2 d2 | e2 g2 b2 g2 | f2 a2 c'2 a2 | B4 z4 |\n"
)


def test_jam_roll_shifts_locked_score_vocal_register_for_chosen_gender(client):
    from app import voices

    lyrics_text = "[verse]\nLanterns on the pier\nglowing in the rain tonight now\nsilver on the tide\ndrifting into open sea here"
    orig = make_take(kind="recording", title="Harbor", style="", seed=0, abc=MALE_SCORE,
                     lyrics=lyrics_text)
    assert voices.register_of(MALE_SCORE) == voices.MALE

    # Asking Jam for a female voice shifts the locked Vocal line up +1 octave while keeping w: and V: Ins intact.
    fem = roll(client, base_take_id=orig["id"], lock_score=True, instrumental=False,
               voice_gender="female", style="female vocal, indie pop",
               lyrics=lyrics_text)
    assert voices.register_of(fem["abc"]) == voices.FEMALE
    assert "w: Lan- terns on the | pier glow- ing in | the rain to- night | now |" in fem["abc"]
    assert "B2 d2 f2 d2 | e2 g2 b2 g2 | f2 a2 c'2 a2 | B4 z4 |" in fem["abc"]

    # Idempotent when building another female pass on top of the female pass.
    fem2 = roll(client, base_take_id=fem["id"], lock_score=True, instrumental=False,
                voice_gender="female", style="female vocal, afro-cuban jazz",
                lyrics=lyrics_text)
    assert fem2["abc"] == fem["abc"]


    # Explicit lyric voice cues keep control instead of being overwritten by voice_gender.
    cued = roll(client, base_take_id=orig["id"], lock_score=True, instrumental=False,
                voice_gender="female", style="female vocal, indie pop",
                lyrics="[verse]\n[male]\nLanterns on the pier\nglowing in the rain")
    assert voices.register_of(cued["abc"]) == voices.MALE


def test_jam_leaves_a_tune_where_its_singer_already_sings_it(client):
    """The planner writes for a man between about C4 and F5, and it is sung an octave lower.  A pass used to put every
    one written above A4 down an octave, so an unchanged male voice came out an octave below the Seed."""
    from app import voices

    def written(abc):
        return voices._mean(voices.read(abc)["notes"])

    words = "[verse]\nLanterns on the pier\nglowing in the rain tonight now\nsilver on the tide\ndrifting into open sea here"
    ask = {"lock_score": True, "instrumental": False, "lyrics": words}
    high = voices.move_octaves(MALE_SCORE, 2)
    seed = make_take(title="Harbor", style="indie rock, male vocal", seed=7, abc=high, lyrics=words)
    assert written(high) > voices.ALONE[voices.MALE][1], "higher than most men are given, and sung by this one"
    for known in ({}, {"seed_take_id": seed["id"]}):
        same = roll(client, base_take_id=seed["id"], voice_gender="male", style="male vocal, jazz-funk", **ask, **known)
        assert written(same["abc"]) == written(high), "the same singer: the tune is not moved, wherever it is"

    # Another singer and back again: the Seed's is where the Seed has it, and so is one a pass was put too low for.
    seed = make_take(title="Harbor", style="indie rock, male vocal", seed=7, abc=MALE_SCORE, lyrics=words)
    hers = roll(client, base_take_id=seed["id"], voice_gender="female", style="female vocal", **ask)
    assert written(hers["abc"]) == written(MALE_SCORE) + 12
    his = roll(client, base_take_id=hers["id"], seed_take_id=seed["id"], voice_gender="male", style="male vocal", **ask)
    assert written(his["abc"]) == written(MALE_SCORE)
    low = make_take(title="Harbor", style="male vocal", seed=7, abc=voices.move_octaves(MALE_SCORE, -1), lyrics=words)
    again = roll(client, base_take_id=low["id"], seed_take_id=seed["id"], voice_gender="male", style="male vocal", **ask)
    assert written(again["abc"]) == written(MALE_SCORE)
    whole = roll(client, base_take_id=low["id"], snippet=False, voice_gender="male", style="male vocal", **ask)
    assert written(whole["abc"]) == written(MALE_SCORE) - 12, "a Full Song of a pass is sung as the pass is"

    # A pass that starts at a chorus, written higher than the verse: judged by the whole tune, so it is not moved down.
    song = MALE_SCORE + voices.move_octaves(MALE_SCORE, 1).split("K:Bb\n")[1].replace("% verse", "% chorus")
    seed = make_take(title="Harbor", style="indie rock, male vocal", seed=7, abc=song, lyrics=words + "\n\n[chorus]\nOver the water\ncalling")
    ask["lyrics"] = seed["lyrics"]
    for known in ({}, {"seed_take_id": seed["id"]}):
        there = roll(client, base_take_id=seed["id"], start_section="chorus", voice_gender="male", style="male vocal", **ask, **known)
        assert written(there["abc"]) == written(MALE_SCORE) + 12

    middle = MALE_SCORE.replace('"Bb"F2 B,2 C2 D2 |', '"Bb"f2 B2 c2 d2 |').replace('"Eb"E2 D2 C2 B,2 |', '"Eb"e2 d2 c2 B2 |')
    assert voices.ALONE[voices.FEMALE][0] <= written(middle) < voices.ALONE[voices.MALE][1]
    for first, then in (("male", "female"), ("female", "male")):
        seed = make_take(title="Harbor", style=f"indie rock, {first} vocal", seed=7, abc=middle, lyrics=words)
        other = roll(client, base_take_id=seed["id"], voice_gender=then, style=f"{then} vocal, jazz-funk", **ask)
        assert written(other["abc"]) == written(middle), "where either sings, the style alone changes who it is"


def test_a_pass_plays_with_the_tune_that_is_heard(client):
    """An edit to a finished take's score is kept on the take, and its audio stays as it was.  A roll used the edited
    score, so its words fell nowhere near where the Seed sings them."""
    from app import library, voices

    words = "[verse]\nLanterns on the pier\nglowing in the rain tonight now\nsilver on the tide\ndrifting into open sea here"
    edited = MALE_SCORE.replace('"Eb"E2 D2 C2 B,2 |', '"Eb"z8 |', 1)
    audio = library.take_audio_path("5eed00000001", "Harbor")
    audio.parent.mkdir(parents=True)
    audio.write_bytes(b"fLaC")
    seed = make_take(id="5eed00000001", title="Harbor", style="indie rock, male vocal", seed=7, abc=MALE_SCORE, lyrics=words, audio_path=str(audio))
    library.write_take_note(seed, audio)
    asked = lambda: client.get(f"/api/takes/{seed['id']}/sung-score").json()["abc"]
    tune = lambda abc: [(n["pitch"], n["length"]) for n in voices.read(abc)["notes"]]
    save = lambda abc: client.put(f"/api/takes/{seed['id']}/score", json={"abc": abc})
    ask = {"lock_score": True, "instrumental": False, "voice_gender": "male", "style": "male vocal, jazz-funk", "lyrics": words,
           "base_take_id": seed["id"], "seed_take_id": seed["id"]}

    assert asked() is None
    save("\n".join(line for line in MALE_SCORE.splitlines() if not line.startswith("w:")).replace('"Bb"F4 z4', '"Bb"F2-F2 z4', 1))
    assert asked() is None, "written out another way, and with other words under it, it is the same tune"
    save(edited)
    assert tune(asked()) == tune(MALE_SCORE)
    assert tune(roll(client, **ask)["abc"]) == tune(MALE_SCORE)
    for changed in (MALE_SCORE.replace("=96", "=120"), MALE_SCORE.replace('"Eb"', '"Cm"'), MALE_SCORE.replace("% verse", "M:3/4\n% verse")):
        save(changed)
        assert asked(), "the tempo, the chords and the metre are part of it"

    # Renamed, its folder is a new one and its note is written again: with the score it was sung from.
    save(edited)
    execute("UPDATE takes SET title = 'Pier' WHERE id = ?", (seed["id"],))
    library.relayout()
    assert one("SELECT audio_path FROM takes WHERE id = ?", (seed["id"],))["audio_path"] != str(audio)
    assert tune(asked()) == tune(MALE_SCORE)
    # A recording's score was heard in it: putting it right is not another tune.
    execute("UPDATE takes SET kind = 'recording' WHERE id = ?", (seed["id"],))
    assert asked() is None


@pytest.mark.parametrize("style, voice", [("indie rock, male vocal", "male"), ("warm Female vocals, jazz", "female"),
                                          ("duet, male and female voices", None), ("synthwave, 96 BPM", None)])
def test_the_voice_a_style_names(style, voice):
    from app import voices
    assert voices.named_in(style) == voice


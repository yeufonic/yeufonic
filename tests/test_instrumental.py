"""Instrumentals: the structure, the LoRA in both graphs, and the score check."""
import pytest

from app import config, instrumental, jobs, score
from app.db import execute, one
from app.jobs import QUEUE

from conftest import make_take

TAKE = {"id": "t", "kind": "instrumental", "style": "surf rock", "lyrics": "[instrumental]", "abc": "X:1",
        "seed": 1, "mode": "melody", "max_duration": 60}
# What the LoRA writes: a Vocal voice of rests carrying the chords, the melody in Ins.
PLAN = ("X:1\nM:4/4\nL:1/16\nV: Vocal\nV: Ins\nK:Bb\n% intro\nV: Vocal\n"
        '"Gm"z16|"Eb"z16|"Bb"z16|"F"z16|\nV: Ins\nB4B4B4Bcd2|G4G4G4GAB2|F4F4F4FED2|C4C4C4C2D2|\n')
INS_ONLY = PLAN.replace("V: Vocal\n\"Gm\"z16|\"Eb\"z16|\"Bb\"z16|\"F\"z16|\n", "").replace("B4B4", '"Gm"B4B4', 1)


def drain():
    while not QUEUE.empty():
        QUEUE.get_nowait()


def test_structures_are_normalised():
    assert instrumental.normalise("") == "[instrumental]"
    assert instrumental.normalise("[Instrumental]") == "[instrumental]"
    assert instrumental.normalise("[Intro] [verse]\n[CHORUS]") == "[intro]\n[verse]\n[chorus]"
    assert instrumental.normalise("[intro 0:00-0:15]\n[verse 0:15-0:45]") == "[intro 0:00-0:15]\n[verse 0:15-0:45]"
    assert instrumental.seconds("[intro 0:00-0:15]\n[verse 0:15-1:05]") == 65


@pytest.mark.parametrize("bad", ["[solo]", "hello", "[intro 0:00-0:15]\n[verse]", "[intro 0:00-0:15]\n[verse 0:20-0:45]",
                                 "[intro 0:15-0:10]"])
def test_bad_structures_are_refused(bad):
    with pytest.raises(ValueError):
        instrumental.normalise(bad)


def test_the_lora_goes_on_the_text_side_of_both_graphs():
    plan = jobs.build_plan_graph(TAKE)
    assert plan["20"]["class_type"] == "LoraLoader" and plan["20"]["inputs"]["lora_name"] == config.INSTRUMENTAL_LORA
    assert plan["20"]["inputs"]["strength_model"] == 0.0 and plan["2"]["inputs"]["clip"] == ["20", 1]
    render = jobs.build_render_graph(TAKE)
    assert render["11"]["inputs"]["clip"] == ["20", 1] and render["14"]["inputs"]["model"] == ["10", 0]
    assert render["11"]["inputs"]["mode"] == "full"
    song = jobs.build_render_graph({**TAKE, "kind": "song"})
    assert "20" not in song and song["11"]["inputs"]["clip"] == ["10", 1]


def test_harmony_plans_get_the_lora_too():
    plan = jobs.build_plan_graph({**TAKE, "harmony": 3})
    assert plan["2"]["class_type"] == jobs.HARMONY_NODE and plan["2"]["inputs"]["clip"] == ["20", 1]


def test_instrumental_scores_pass_on_either_voice():
    assert score.problems(PLAN, instrumental=True) == []
    assert score.problems(INS_ONLY, instrumental=True) == []
    assert "no vocal part" in score.problems(INS_ONLY)
    assert "no instrument part" in score.problems("X:1\nK:C\n", instrumental=True)


def test_the_api_creates_an_instrumental(client, monkeypatch):
    monkeypatch.setitem(jobs.ENGINE.options, "instrumental", False)
    monkeypatch.setattr(jobs.ENGINE, "options_loaded", True)
    monkeypatch.setitem(jobs.ENGINE.options, "checkpoints", [config.CHECKPOINT])
    assert client.post("/api/instrumentals", json={}).status_code == 400
    monkeypatch.setitem(jobs.ENGINE.options, "instrumental", True)
    assert client.post("/api/instrumentals", json={"structure": "[solo]"}).status_code == 400
    made = client.post("/api/instrumentals", json={"style": "surf rock", "structure": "[Intro] [Verse]",
                                                   "interpretation": "wide"}).json()
    row = one("SELECT * FROM takes WHERE id = ?", (made["id"],))
    assert (row["kind"], row["lyrics"], row["title"], row["interpretation"]) == ("instrumental", "[intro]\n[verse]", "Untitled instrumental", "wide")
    assert QUEUE.get_nowait() == {"kind": "plan", "id": made["id"]}
    drain()


def test_variations_of_an_instrumental_stay_instrumental(client):
    take = make_take(kind="instrumental", title="Coastal drive", lyrics="[instrumental]", abc=PLAN)
    made = client.post(f"/api/takes/{take['id']}/variations", json={"interpretations": ["loose"]}).json()["created"]
    assert one("SELECT kind FROM takes WHERE id = ?", (made[0]["id"],))["kind"] == "instrumental"
    drain()


def test_the_lora_is_held_at_full_strength_whatever_the_take_says():
    """The Feel control is gone: any loosening let the vocal back in at real song
    lengths.  Takes saved as "varied" render like every other one."""
    assert instrumental.FEELS == {"steady": 1.0}
    for feel in (None, "steady", "varied", "nonsense"):
        assert jobs.build_plan_graph({**TAKE, "feel": feel})["20"]["inputs"]["strength_clip"] == 1.0
        assert jobs.build_render_graph({**TAKE, "feel": feel})["20"]["inputs"]["strength_clip"] == 1.0


def test_the_api_keeps_the_feel_and_variations_copy_it(client, monkeypatch):
    monkeypatch.setitem(jobs.ENGINE.options, "instrumental", True)
    monkeypatch.setattr(jobs.ENGINE, "options_loaded", True)
    monkeypatch.setitem(jobs.ENGINE.options, "checkpoints", [config.CHECKPOINT])
    assert client.post("/api/instrumentals", json={"feel": "wobbly"}).status_code == 400
    made = client.post("/api/instrumentals", json={"feel": "varied"}).json()
    assert one("SELECT feel FROM takes WHERE id = ?", (made["id"],))["feel"] == "varied"
    drain()
    take = make_take(kind="instrumental", title="Lemon", lyrics="[instrumental]", abc=PLAN)
    from app.db import execute
    execute("UPDATE takes SET feel = 'varied' WHERE id = ?", (take["id"],))
    copy = client.post(f"/api/takes/{take['id']}/variations", json={"interpretations": ["tight"]}).json()["created"][0]
    assert one("SELECT feel FROM takes WHERE id = ?", (copy["id"],))["feel"] == "varied"
    drain()


def test_an_old_take_saved_as_varied_is_still_accepted(client, monkeypatch):
    """A page loaded before the control was removed may still send it."""
    monkeypatch.setitem(jobs.ENGINE.options, "instrumental", True)
    monkeypatch.setattr(jobs.ENGINE, "options_loaded", True)
    monkeypatch.setitem(jobs.ENGINE.options, "checkpoints", [config.CHECKPOINT])
    assert client.post("/api/instrumentals", json={"feel": "varied"}).status_code == 200
    assert client.post("/api/instrumentals", json={"feel": "wobbly"}).status_code == 400
    drain()


SINGING_PLAN = PLAN.replace('"Gm"z16|"Eb"z16|"Bb"z16|"F"z16|', '"Gm"B4A4G4F4|"Eb"E8G8|"Bb"B4d4f4d4|"F"c16|')


def test_a_plan_with_a_melody_in_the_vocal_part_is_spotted():
    """Measured on seventeen takes: every plan with notes in the Vocal voice sang,
    every plan with rests alone came out clean."""
    assert instrumental.sings(PLAN) == 0
    assert instrumental.sings(SINGING_PLAN) > 0
    assert instrumental.sings(INS_ONLY) == 0
    assert instrumental.sings("") == 0


def test_chord_symbols_are_not_mistaken_for_a_melody():
    chords_only = 'X:1\nM:4/4\nL:1/16\nV: Vocal\nK:C\n% intro\nV: Vocal\n"Gm"z16|"Bbmaj7"z16|"F/A"z16|\n'
    assert instrumental.sings(chords_only) == 0


# A transcription of a recording with no vocal: the Vocal voice rests under the chords,
# the melody in Ins, and the transcriber's own section names.
RECORDED = ("X:1\nM:4/4\nL:1/16\nQ:1/4=90\nV: Vocal\nV: Ins\nK:C\n"
            '% intro\nV: Vocal\n"C"z16|"G"z16|\nV: Ins\nc4e4g4e4|B4d4g4d4|\n'
            '% verse\nV: Vocal\n"Am"z16|"F"z16|\nV: Ins\nA4c4e4c4|F4A4c4A4|\n'
            '% interlude\nV: Vocal\n"C"z16|\nV: Ins\nc16|\n'
            '% silence\nV: Vocal\nz16|\nV: Ins\nz16|\n')
SUNG = RECORDED.replace('"Am"z16|"F"z16|', '"Am"A4c4e4c4|"F"z16|')


def a_recording(abc):
    from app.db import execute
    execute("""INSERT INTO sources(id, title, filename, stored_path, sha256, created_at, abc, transcribe_state)
               VALUES('rec1', 'Harbour backing', 'harbour.flac', '/x/harbour.flac', 'sha', 1.0, ?, 'done')""", (abc,))


def engine_ready(monkeypatch):
    monkeypatch.setitem(jobs.ENGINE.options, "instrumental", True)
    monkeypatch.setattr(jobs.ENGINE, "options_loaded", True)
    monkeypatch.setitem(jobs.ENGINE.options, "checkpoints", [config.CHECKPOINT])


def test_a_score_gives_its_sections_in_the_names_the_lora_knows():
    """One tag per section of the score, since a render pairs the two: an interlude is
    a bridge, and a silence opens, closes or stands between."""
    assert instrumental.structure_of(RECORDED) == "[intro]\n[verse]\n[bridge]\n[outro]"
    assert instrumental.structure_of("% silence\n% pre-chorus\n% silence\n% chorus\n% coda") == \
        "[intro]\n[pre-chorus]\n[bridge]\n[chorus]\n[outro]"
    assert instrumental.structure_of("X:1\nK:C\nV: Vocal\nc|") == "[instrumental]"


def test_an_instrumental_from_a_recording_renders_its_score_at_once(client, monkeypatch):
    """No plan: the recording's transcription is the score, its sections the structure,
    and the render is queued straight away with the instrumental LoRA's kind."""
    engine_ready(monkeypatch)
    a_recording(RECORDED)
    made = client.post("/api/instrumentals", json={"source_id": "rec1", "style": "surf rock",
                                                   "structure": "[chorus]"}).json()
    row = one("SELECT * FROM takes WHERE id = ?", (made["id"],))
    assert (row["kind"], row["source_id"], row["title"]) == ("instrumental", "rec1", "Harbour backing")
    assert row["abc"] == RECORDED and row["lyrics"] == "[intro]\n[verse]\n[bridge]\n[outro]", \
        "the score's sections, whatever structure the page had"
    assert QUEUE.get_nowait() == {"kind": "render", "id": made["id"]}
    assert jobs.build_render_graph(row)["20"]["inputs"]["lora_name"] == config.INSTRUMENTAL_LORA
    edited = RECORDED.replace("% interlude", "% chorus")
    again = client.post("/api/instrumentals", json={"source_id": "rec1", "abc": edited}).json()
    assert one("SELECT lyrics FROM takes WHERE id = ?", (again["id"],))["lyrics"] == "[intro]\n[verse]\n[chorus]\n[outro]", \
        "the score the editor sends wins over the recording's"
    drain()


def test_a_recording_without_a_score_is_refused(client, monkeypatch):
    engine_ready(monkeypatch)
    a_recording("")
    refused = client.post("/api/instrumentals", json={"source_id": "rec1"})
    assert refused.status_code == 400 and "transcribe this recording first" in refused.json()["detail"]
    assert client.post("/api/instrumentals", json={"source_id": "nope"}).status_code == 404
    assert QUEUE.empty()


def test_a_sung_melody_is_played_by_an_instrument(client, monkeypatch):
    """A recording with a voice: its tune moves to Ins, so the take is kept and does not
    sing.  The score saved is the one rendered."""
    engine_ready(monkeypatch)
    a_recording(SUNG)
    made = client.post("/api/instrumentals", json={"source_id": "rec1"})
    assert made.status_code == 200, made.text
    row = one("SELECT abc FROM takes WHERE id = ?", (made.json()["id"],))
    assert instrumental.sings(row["abc"]) == 0 and row["abc"] == instrumental.tune_on_instrument(SUNG)
    drain()


def test_the_tune_moves_to_ins_only_where_ins_rests():
    abc = ('X:1\nM:4/4\nL:1/16\nQ:1/4=90\nV: Vocal clef=treble name="Vocal Melody" snm="Vocal"\n'
           'V: Ins clef=treble name="Ins Melody" snm="Inst."\nK:C\n'
           '% intro\nV: Vocal\nZ2|\nV: Ins\nc4e4g4e4|B4d4g4d4|\n'
           '% verse\nV: Vocal\n"Am"A4c4e4-e4|"F"F8z8|\nV: Ins\nZ|g16|\n'
           'V: Vocal\nM:2/4\n"C"c8|\nV: Ins\nM:2/4\nz8|\n')
    played = instrumental.tune_on_instrument(abc)
    verse = played.split("% verse\n")[1]
    assert verse.startswith('V: Vocal\n"Am"z16|"F"z16|\nV: Ins\nA4c4e4-e4|g16|'), \
        "the first bar's tune moves; where Ins already plays, the sung notes give way"
    assert 'V: Vocal\nM:2/4\n"C"z8|\nV: Ins\nM:2/4\nc8|' in verse, "a change of meter stays in both voices"
    assert "c4e4g4e4|B4d4g4d4|" in played, "an Ins voice that plays is left alone"
    assert instrumental.sings(played) == 0
    assert score.estimate(played) == score.estimate(abc), "the same bars, the same length"
    assert played.count('"') == abc.count('"'), "every chord kept"
    assert instrumental.structure_of(played) == instrumental.structure_of(abc)


def test_a_take_from_a_recording_is_not_replanned_and_rerenders_from_its_score(client, monkeypatch):
    """Replanning would write a score of its own over the recording's.  A render after an
    edit to the score takes its sections again."""
    engine_ready(monkeypatch)
    a_recording(RECORDED)
    take = make_take(kind="instrumental", source_id="rec1", lyrics="[intro]\n[verse]\n[bridge]\n[outro]",
                     abc=RECORDED.replace("% interlude", "% chorus"))
    refused = client.post(f"/api/takes/{take['id']}/replan", json={})
    assert refused.status_code == 400 and "no plan to write again" in refused.json()["detail"]
    assert client.post(f"/api/takes/{take['id']}/render", json={}).status_code == 200
    assert one("SELECT lyrics FROM takes WHERE id = ?", (take["id"],))["lyrics"] == "[intro]\n[verse]\n[chorus]\n[outro]"
    drain()
    # A melody typed into its Vocal voice is given to the instrument before the render.
    execute("UPDATE takes SET status = 'done', abc = ? WHERE id = ?", (SUNG, take["id"]))
    assert client.post(f"/api/takes/{take['id']}/render", json={}).status_code == 200
    assert instrumental.sings(one("SELECT abc FROM takes WHERE id = ?", (take["id"],))["abc"]) == 0
    drain()


def test_a_planned_instrumental_renders_with_tags_that_follow_its_edited_score(client, monkeypatch):
    """A plan written from a brief can have its sections rearranged in the editor. The
    render then takes its tags from the score; an untouched plan keeps the brief it was
    written from, times included."""
    engine_ready(monkeypatch)
    timed = "[intro 0:00-0:10]\n[verse 0:10-0:30]\n[bridge 0:30-0:50]\n[outro 0:50-1:10]"
    untouched = make_take(kind="instrumental", lyrics=timed, abc=RECORDED.replace("% interlude", "% bridge"))
    assert client.post(f"/api/takes/{untouched['id']}/render", json={}).status_code == 200
    assert one("SELECT lyrics FROM takes WHERE id = ?", (untouched["id"],))["lyrics"] == timed
    drain()
    edited = make_take(kind="instrumental", lyrics="[intro]\n[verse]\n[bridge]\n[outro]",
                       abc=RECORDED.replace("% interlude", "% chorus"))
    assert client.post(f"/api/takes/{edited['id']}/render", json={}).status_code == 200
    assert one("SELECT lyrics FROM takes WHERE id = ?", (edited["id"],))["lyrics"] == "[intro]\n[verse]\n[chorus]\n[outro]"
    drain()


def test_a_bare_structure_is_left_for_the_planners_own_sections():
    assert instrumental.structure_following("[instrumental]", RECORDED) is None
    assert instrumental.structure_following("", RECORDED) is None
    assert instrumental.structure_following("[intro]\n[verse]", RECORDED) == "[intro]\n[verse]\n[bridge]\n[outro]"


def test_a_rearranged_planned_instrumental_is_a_new_take_beside_the_original(client, monkeypatch):
    engine_ready(monkeypatch)
    original = make_take(kind="instrumental", title="Plan", lyrics="[intro]\n[verse]\n[bridge]\n[outro]",
                         abc=RECORDED.replace("% interlude", "% bridge"))
    edited = RECORDED.replace("% interlude", "% chorus")
    made = client.post(f"/api/takes/{original['id']}/rearrange", json={"abc": edited})
    assert made.status_code == 200, made.text
    new = one("SELECT * FROM takes WHERE id = ?", (made.json()["id"],))
    assert new["id"] != original["id"] and new["status"] == "queued"
    assert new["abc"] == edited and new["lyrics"] == "[intro]\n[verse]\n[chorus]\n[outro]"
    assert new["title"] == "Plan" and new["style"] == original["style"]
    kept = one("SELECT abc, lyrics, title FROM takes WHERE id = ?", (original["id"],))
    assert kept["abc"] == original["abc"] and kept["lyrics"] == original["lyrics"] and kept["title"] == "Plan"
    drain()
    # The score unchanged (only settings differ): still a new take, and the title is left alone.
    again = client.post(f"/api/takes/{original['id']}/rearrange", json={"abc": original["abc"], "reseed": True})
    assert again.status_code == 200 and again.json()["title"] == "Plan"
    assert one("SELECT COUNT(*) AS n FROM takes WHERE title = 'Plan'")["n"] == 3
    renamed = client.post(f"/api/takes/{original['id']}/rearrange", json={"abc": original["abc"], "title": "Mine"})
    assert renamed.json()["title"] == "Mine"
    drain()
    assert client.post(f"/api/takes/{original['id']}/rearrange", json={"abc": ""}).status_code == 400
    cover = make_take(kind="cover", source_id="rec1")
    assert client.post(f"/api/takes/{cover['id']}/rearrange", json={"abc": edited}).status_code == 400


def test_a_song_and_an_instrumental_from_a_recording_render_as_new_takes_too(client, monkeypatch):
    engine_ready(monkeypatch)
    song = make_take(kind="song", title="Tune", lyrics="[verse]\nla la", abc=RECORDED, seed=7)
    made = client.post(f"/api/takes/{song['id']}/rearrange", json={"abc": RECORDED})
    assert made.status_code == 200, made.text
    new = one("SELECT * FROM takes WHERE id = ?", (made.json()["id"],))
    assert new["id"] != song["id"] and new["kind"] == "song" and new["lyrics"] == "[verse]\nla la"
    assert new["title"] == "Tune" and new["seed"] == 7 and new["status"] == "queued"
    drain()
    from_recording = make_take(kind="instrumental", source_id="rec1", abc=RECORDED)
    assert client.post(f"/api/takes/{from_recording['id']}/rearrange", json={"abc": RECORDED}).status_code == 200


def test_the_style_loses_only_the_tags_that_describe_a_voice():
    assert instrumental.without_vocal_tags("rock, soft male vocal, electric guitar, female voices, 120 BPM") == \
        "rock, electric guitar, 120 BPM"
    assert instrumental.without_vocal_tags("jazz trio, brushed swing") == "jazz trio, brushed swing"
    assert instrumental.without_vocal_tags("") == "" and instrumental.without_vocal_tags(None) == ""


def test_an_instrumental_is_made_from_a_sung_takes_score_beside_it(client, monkeypatch):
    """The words are what make a render sing, so the new take sends only the score's section tags; the original is left alone."""
    engine_ready(monkeypatch)
    song = make_take(kind="song", title="Night drive", style="rock, soft male vocal, electric guitar",
                     lyrics="[Verse]\nla la la\n[Chorus]\nsing it back", abc=SUNG)
    made = client.post(f"/api/takes/{song['id']}/instrumental", json={})
    assert made.status_code == 200, made.text
    new = one("SELECT * FROM takes WHERE id = ?", (made.json()["id"],))
    assert new["id"] != song["id"] and new["kind"] == "instrumental" and new["status"] == "queued"
    assert new["title"] == "Night drive · instrumental" and new["style"] == "rock, electric guitar"
    assert instrumental.sings(new["abc"]) == 0 and new["abc"] == instrumental.tune_on_instrument(SUNG), "the tune is on an instrument"
    assert new["lyrics"] == instrumental.structure_of(new["abc"]) and "la la" not in new["lyrics"], "section tags, no words"
    assert new["voice_lora"] is None and new["identity_id"] is None
    kept = one("SELECT kind, abc, lyrics, style, title FROM takes WHERE id = ?", (song["id"],))
    assert kept["kind"] == "song" and kept["abc"] == SUNG and "la la la" in kept["lyrics"] and kept["title"] == "Night drive"
    assert QUEUE.get_nowait() == {"kind": "render", "id": new["id"]}


def test_the_score_in_the_editor_is_used_without_being_saved_over_the_originals(client, monkeypatch):
    engine_ready(monkeypatch)
    song = make_take(kind="song", style="pop", lyrics="[Verse]\nhello", abc=SUNG)
    edited = SUNG.replace("% verse", "% chorus")
    made = client.post(f"/api/takes/{song['id']}/instrumental", json={"abc": edited, "title": "No voice"})
    new = one("SELECT abc, lyrics, title FROM takes WHERE id = ?", (made.json()["id"],))
    assert new["title"] == "No voice" and "% chorus" in new["abc"] and "[chorus]" in new["lyrics"]
    assert one("SELECT abc FROM takes WHERE id = ?", (song["id"],))["abc"] == SUNG
    drain()


def test_an_instrumental_cannot_be_made_of_an_instrumental_or_of_nothing(client, monkeypatch):
    engine_ready(monkeypatch)
    already = make_take(kind="instrumental", abc=RECORDED)
    assert client.post(f"/api/takes/{already['id']}/instrumental", json={}).status_code == 400
    empty = make_take(kind="song", abc="")
    refused = client.post(f"/api/takes/{empty['id']}/instrumental", json={})
    assert refused.status_code == 400 and "no score" in refused.json()["detail"]
    assert client.post("/api/takes/nothere/instrumental", json={}).status_code == 404


def test_an_instrumental_is_made_from_a_covers_score_too(client, monkeypatch):
    engine_ready(monkeypatch)
    a_recording(SUNG)
    cover = make_take(kind="cover", source_id="rec1", title="Their song", style="pop, female vocal, piano", lyrics="[Verse]\nla la", abc=SUNG)
    made = client.post(f"/api/takes/{cover['id']}/instrumental", json={})
    assert made.status_code == 200, made.text
    new = one("SELECT * FROM takes WHERE id = ?", (made.json()["id"],))
    assert new["kind"] == "instrumental" and new["source_id"] == "rec1" and new["title"] == "Their song · instrumental"
    assert new["style"] == "pop, piano" and instrumental.sings(new["abc"]) == 0 and "la la" not in new["lyrics"]
    assert one("SELECT kind FROM takes WHERE id = ?", (cover["id"],))["kind"] == "cover"
    drain()


# The silence added before transcribing: the rest bars it became come off the end of the score.
PADDED = """X:1
M:4/4
L:1/16
Q:1/4=120
V: Vocal
V: Ins
K:C
% verse
V: Vocal
"C"c4d4e4f4|"F"f8e8|
V: Ins
C4E4G4c4|F8A8|
% outro
V: Vocal
"C"z16|"C"z16|"C"z16|"C"z16|
V: Ins
Z4|"""


def test_the_rest_bars_the_added_silence_became_come_off():
    # At 120 a bar of 4/4 is 2 s, so 5 s of silence fills at most three bars: three of the four go.
    trimmed = instrumental.trim_added_silence(PADDED, 5)
    assert trimmed.endswith('% outro\nV: Vocal\n"C"z16|\nV: Ins\nZ|')
    assert len(score.vocal_bars(trimmed)) == 3
    # Enough silence to cover every rest bar: the outro goes, heading and all; the bars that sound stay.
    whole = instrumental.trim_added_silence(PADDED, 20)
    assert whole.endswith("V: Ins\nC4E4G4c4|F8A8|") and "% outro" not in whole


def test_a_score_that_ends_on_notes_or_cannot_be_read_is_left_alone():
    sounding = PADDED.replace("V: Ins\nZ4|", "V: Ins\nZ3|c16|")
    assert instrumental.trim_added_silence(sounding, 5) == sounding
    assert instrumental.trim_added_silence(PADDED.replace("Q:1/4=120\n", ""), 5) == PADDED.replace("Q:1/4=120\n", "")
    uneven = PADDED.replace("V: Ins\nZ4|", "V: Ins\nZ3|")       # the voices disagree on the bars
    assert instrumental.trim_added_silence(uneven, 5) == uneven
    assert instrumental.trim_added_silence("", 5) == ""


def test_a_cover_rendered_as_a_song_is_a_new_song_beside_the_cover(client, monkeypatch):
    engine_ready(monkeypatch)
    cover = make_take(kind="cover", source_id="rec1", title="Road (cover)", lyrics="[verse]\nla la", abc=RECORDED,
                      status="done")
    made = client.post(f"/api/takes/{cover['id']}/rearrange",
                       json={"abc": RECORDED, "kind": "song", "lyrics": "[verse]\nla la", "style": "folk"})
    assert made.status_code == 200, made.text
    new = one("SELECT * FROM takes WHERE id = ?", (made.json()["id"],))
    assert new["id"] != cover["id"] and new["kind"] == "song" and new["source_id"] is None
    assert new["style"] == "folk" and new["abc"] == RECORDED and new["status"] == "queued"
    kept = one("SELECT kind, style, status, source_id FROM takes WHERE id = ?", (cover["id"],))
    assert kept == {"kind": "cover", "style": cover["style"], "status": "done", "source_id": "rec1"}
    drain()
    words = client.post(f"/api/takes/{cover['id']}/words", json={"lyrics": "[verse]\nlo lo", "kind": "song"})
    assert words.status_code == 200, words.text
    assert one("SELECT kind, source_id FROM takes WHERE id = ?", (words.json()["id"],)) == {"kind": "song", "source_id": None}
    drain()


PICKUP = """X:1
M:4/4
L:1/16
Q:1/4=100
V: Vocal
V: Ins
K:C
% intro
V: Vocal
z12"C"z4|"C"z16|"G"z16|
V: Ins
Z|c4e4g4e4|d4B4G4B4|
% verse
V: Vocal
"C"z4c2d2e4z4|"G"d4B4z8|
V: Ins
Z2|
"""


def test_trim_padded_pickup_takes_off_the_empty_opening_bar():
    out = instrumental.trim_padded_pickup(PICKUP)
    assert out != PICKUP
    assert score.problems(out) == []
    vocal = out.split("% intro\nV: Vocal\n")[1].splitlines()[0]
    assert vocal.startswith('"C"z16|"G"z16|')
    assert "\nV: Ins\nc4e4g4e4|d4B4G4B4|\n" in out
    assert "% verse" in out and '"C"z4c2d2e4z4|' in out          # the rest of the song as it was
    assert instrumental.trim_padded_pickup(out) == out              # only the one bar


KARAOKE_SAMPLE = """X:1
T:
M:4/4
L:1/16
Q:1/4=100
V: Vocal
V: Ins
K:Eb
% intro
V: Vocal
"Eb"z16|"Ab"z16|
V: Ins
G4B4e4g4|a4e4c4A4|
% verse
V: Vocal
"Eb"z4G2B2e4d4|"Bb"z16|
V: Ins
Z2|
% chorus
V: Vocal
"Ab"c4e4"Eb"B4G4|"Bb"F4D4B,4z4|
V: Ins
Z2|
% outro
V: Vocal
"Eb"z16|"Eb"z16|
V: Ins
Z2|
"""


def test_karaoke_score_modes_keep_riffs_and_thin_vocal_bars():
    # beat_1: intro riff kept, verse gets beat-1 pitch (G4z12) and key-aware chord root (B4z12), chorus gets beat-1
    b1 = instrumental.karaoke_score(KARAOKE_SAMPLE, mode="beat_1")
    assert instrumental.sings(b1) == 0
    assert score.problems(b1, instrumental=True) == []
    assert "G4B4e4g4|a4e4c4A4|" in b1
    assert "G4z12|B4z12|" in b1
    assert "c4z12|F4z12|" in b1
    assert "E4z12|E4z12|" in b1

    # chorus_lift: verse stays beat-1, chorus lifts to beat 1 + beat 3
    cl = instrumental.karaoke_score(KARAOKE_SAMPLE, mode="chorus_lift")
    assert instrumental.sings(cl) == 0
    assert score.problems(cl, instrumental=True) == []
    assert "G4z12|B4z12|" in cl
    assert "c4z4B4z4|F4z4B,4z4|" in cl
    assert "E4z12|E4z12|" in cl

    # half_bar: both verse and chorus get beat 1 + beat 3, outro stays beat 1
    hb = instrumental.karaoke_score(KARAOKE_SAMPLE, mode="half_bar")
    assert instrumental.sings(hb) == 0
    assert score.problems(hb, instrumental=True) == []
    assert "G4z4e4z4|B4z4B4z4|" in hb
    assert "c4z4B4z4|F4z4B,4z4|" in hb
    assert "E4z12|E4z12|" in hb

    # full: delegates to tune_on_instrument
    full = instrumental.karaoke_score(KARAOKE_SAMPLE, mode="full")
    assert full == instrumental.tune_on_instrument(KARAOKE_SAMPLE)
    assert instrumental.sings(full) == 0

    # full_low: keeps existing Ins intro riff untouched, drops copied vocal bars by one octave
    low = instrumental.karaoke_score(KARAOKE_SAMPLE, mode="full_low")
    assert instrumental.sings(low) == 0
    assert score.problems(low, instrumental=True) == []
    assert "G4B4e4g4|a4e4c4A4|" in low               # intro Ins riff unchanged
    assert "z4G,2B,2E4D4|Z|" in low                  # verse vocal bar shifted down 1 octave
    assert "C4E4B,4G,4|F,4D,4B,,4z4|" in low         # chorus vocal bar shifted down 1 octave
    assert instrumental._shift_bar_octave_down('[M:3/4]c\'4^f4G4B,4B,,4') == '[M:3/4]c4^F4G,4B,,4B,,4'


def test_karaoke_zero_melody_bass_and_chords_only_modes():
    assert instrumental.KARAOKE_DEFAULT == "bass_chorus"

    # chords_only: Vocal converted to chord-bearing rests; Ins riffs and empty Z2| untouched
    co = instrumental.karaoke_score(KARAOKE_SAMPLE, mode="chords_only")
    assert instrumental.sings(co) == 0
    assert score.problems(co, instrumental=True) == []
    assert "G4B4e4g4|a4e4c4A4|" in co
    assert '"Eb"z16|"Bb"z16|' in co
    assert '"Ab"z8"Eb"z8|"Bb"z16|' in co
    assert co.count("\nZ2|\n") == 3

    # bass_held: sustained octave-3 chord roots with zero rests, preserving riffs
    bh = instrumental.karaoke_score(KARAOKE_SAMPLE, mode="bass_held")
    assert instrumental.sings(bh) == 0
    assert score.problems(bh, instrumental=True) == []
    assert "G4B4e4g4|a4e4c4A4|" in bh
    assert "E,16|B,16|" in bh
    assert "A,8E,8|B,16|" in bh
    assert "E,16|E,16|" in bh

    # bass_chorus: matches bass_held in verse/outro; splits single-chord chorus bars root + fifth
    bc = instrumental.karaoke_score(KARAOKE_SAMPLE, mode="bass_chorus")
    assert instrumental.sings(bc) == 0
    assert score.problems(bc, instrumental=True) == []
    assert "G4B4e4g4|a4e4c4A4|" in bc
    assert "E,16|B,16|" in bc
    assert "A,8E,8|B,8F8|" in bc
    assert "E,16|E,16|" in bc

    # Slash chords and key-aware octave-3 root + fifth spelling in K:E and K:F
    slash_sample = """X:1
T:
M:4/4
L:1/16
Q:1/4=105
V: Vocal
V: Ins
K:E
% verse
V: Vocal
"C#m"G4z4"A"z4"A/B"z4|"F#m"A16|
V: Ins
Z2|
% chorus
V: Vocal
"F#m"A8"A"A8|"B"B16|
V: Ins
Z2|
"""
    bc_slash = instrumental.karaoke_score(slash_sample, mode="bass_chorus")
    assert instrumental.sings(bc_slash) == 0
    assert "C,8A,4B,4|F,16|" in bc_slash
    assert "F,8A,8|B,8F8|" in bc_slash


def test_karaoke_style_strips_vocalist_and_phrasing_tags():
    raw = "warm piano ballad, lush strings, emotive male vocalist, conversational phrasing, breathy female vocal"
    cleaned = instrumental.karaoke_style(raw)
    assert "vocalist" not in cleaned.lower()
    assert "phrasing" not in cleaned.lower()
    assert "breathy" not in cleaned.lower()
    assert "warm piano ballad" in cleaned and "lush strings" in cleaned
    assert "instrumental backing track" in cleaned
    # Idempotent if called again
    assert instrumental.karaoke_style(cleaned) == cleaned


def test_karaoke_cover_api_and_render_graph(client, monkeypatch):
    engine_ready(monkeypatch)
    a_recording(KARAOKE_SAMPLE)
    made = client.post("/api/takes", json={
        "source_id": "rec1",
        "title": "Sample Karaoke",
        "style": "warm acoustic piano, lush strings, emotive male vocalist",
        "lyrics": "[Verse]\nHello world\n\n[Chorus]\nSing along now",
        "abc": KARAOKE_SAMPLE,
        "karaoke": "chorus_lift",
        "max_duration": 900.0,
        "cap_typed": False,                # as the page sends a cap nobody typed
    })
    assert made.status_code == 200, made.text
    tid = made.json()["id"]
    take = one("SELECT * FROM takes WHERE id = ?", (tid,))
    assert take["kind"] == "cover"
    assert take["karaoke"] == "chorus_lift"
    assert "Hello world" in take["lyrics"]
    assert instrumental.sings(take["abc"]) > 0

    graph = jobs.build_render_graph(take)
    node = graph["11"]["inputs"]
    assert instrumental.sings(node["abc"]) == 0
    assert "c4z4B4z4|F4z4B,4z4|" in node["abc"]
    assert node["lyrics"] == "[intro]\n[verse]\n[chorus]\n[outro]"
    assert "vocalist" not in node["style"].lower()
    assert "20" in graph and graph["20"]["inputs"]["lora_name"] == config.INSTRUMENTAL_LORA
    assert node["max_duration"] < 120.0   # auto-capped near score estimate instead of 900s
    drain()

    # Re-rendering can switch guide mode or turn karaoke off
    execute("UPDATE takes SET status = 'done' WHERE id = ?", (tid,))
    r1 = client.post(f"/api/takes/{tid}/render", json={"karaoke": "half_bar"})
    assert r1.status_code == 200, r1.text
    assert one("SELECT karaoke FROM takes WHERE id = ?", (tid,))["karaoke"] == "half_bar"
    drain()

    execute("UPDATE takes SET status = 'done' WHERE id = ?", (tid,))
    r2 = client.post(f"/api/takes/{tid}/render", json={"karaoke": ""})
    assert r2.status_code == 200, r2.text
    assert one("SELECT karaoke FROM takes WHERE id = ?", (tid,))["karaoke"] is None
    drain()

    bad = client.post("/api/takes", json={"source_id": "rec1", "abc": KARAOKE_SAMPLE, "karaoke": "bogus"})
    assert bad.status_code == 400


def test_karaoke_new_modes_api_and_render_graph(client, monkeypatch):
    engine_ready(monkeypatch)
    a_recording(KARAOKE_SAMPLE)
    for mode, expected_chorus in (
        ("bass_chorus", "A,8E,8|B,8F8|"),
        ("bass_held", "A,8E,8|B,16|"),
        ("chords_only", '"Ab"z8"Eb"z8|"Bb"z16|'),
    ):
        made = client.post("/api/takes", json={
            "source_id": "rec1",
            "title": f"Sample {mode}",
            "style": "warm acoustic piano, lush strings",
            "lyrics": "[Verse]\nHello world\n\n[Chorus]\nSing along now",
            "abc": KARAOKE_SAMPLE,
            "karaoke": mode,
        })
        assert made.status_code == 200, made.text
        tid = made.json()["id"]
        take = one("SELECT * FROM takes WHERE id = ?", (tid,))
        assert take["karaoke"] == mode
        graph = jobs.build_render_graph(take)
        node = graph["11"]["inputs"]
        assert instrumental.sings(node["abc"]) == 0
        assert expected_chorus in node["abc"]
        assert graph["20"]["inputs"]["lora_name"] == config.INSTRUMENTAL_LORA
        drain()


def test_karaoke_filter_separates_karaoke_from_covers_in_space_and_globally(client):
    other = client.post("/api/spaces", json={"name": "Stage"}).json()["id"]
    make_take(title="My Song", kind="song", space_id="default")
    make_take(title="My Cover", kind="cover", space_id="default")
    make_take(title="My Inst", kind="instrumental", space_id="default")
    k1 = make_take(title="Space Karaoke", kind="cover", space_id="default")
    execute("UPDATE takes SET karaoke = 'chorus_lift' WHERE id = ?", (k1["id"],))
    k2 = make_take(title="Stage Karaoke", kind="cover", space_id=other)
    execute("UPDATE takes SET karaoke = 'full' WHERE id = ?", (k2["id"],))
    make_take(title="Stage Cover", kind="cover", space_id=other)

    titles = lambda q: sorted(t["title"] for t in client.get(f"/api/takes{q}").json())

    # Within a single space
    assert titles("?space_id=default&kinds=karaoke") == ["Space Karaoke"]
    assert titles("?space_id=default&kinds=cover") == ["My Cover"]
    assert titles("?space_id=default&kinds=cover,karaoke") == ["My Cover", "Space Karaoke"]
    assert titles("?space_id=default&kinds=song,karaoke") == ["My Song", "Space Karaoke"]

    # Globally across all spaces
    assert titles("?kinds=karaoke") == ["Space Karaoke", "Stage Karaoke"]
    assert titles("?kinds=cover") == ["My Cover", "Stage Cover"]
    assert titles("?kinds=cover,karaoke") == ["My Cover", "Space Karaoke", "Stage Cover", "Stage Karaoke"]
    assert client.get("/api/takes?kinds=karaoke").headers["x-total-count"] == "2"


def test_trim_padded_pickup_leaves_a_real_opening_bar():
    drums = PICKUP.replace('z12"C"z4|', "z16|")                     # no chord at all: maybe a bar of drums
    assert instrumental.trim_padded_pickup(drums) == drums
    sung = PICKUP.replace('z12"C"z4|', 'z12"C"G4|')                 # a sung pickup is music
    assert instrumental.trim_padded_pickup(sung) == sung

"""Hum to song: a recording's tune as the hook of a song the planner writes around it."""
from app import composer, jobs
from app.db import execute, one

# A hum as the transcriber can write it: the tune in Ins, the Vocal voice all rests, silence
# before it and after it, and a header that names the voices in its own way.
HUM = """X:1
T:
M:4/4
L:1/16
Q:1/4=104
V: Vocal clef=treble name="Vocal Melody" snm="Vocal"
V: Ins clef=treble name="Ins Melody" snm="Inst."
K:Cm
% verse
V: Vocal
Z4|
V: Ins
Z|z8z2F4F2|E8z4F4-|F2z2E4C2E2C4|
V: Vocal
Z3|
V: Ins
z4D4C4B,4|"Fm"C4z12|Z|
"""


def test_the_hook_is_the_tune_in_the_planners_layout():
    hook = composer.hook_of(HUM)
    assert hook.head == ('X:1\nT:\nM:4/4\nL:1/16\nQ:1/4=104\nV: Vocal clef=treble name="Vocal Melody" snm="Vocal"\n'
                         'V: Ins clef=treble name="Ins Melody" snm="Inst."\nK:Cm\n')
    # The bar of silence before the tune and the one after it are left out; the tune is in Vocal,
    # four bars to a block, a chord kept where the transcriber heard one, and Ins rests bar for bar.
    assert hook.body == ("V: Vocal\nz8z2F4F2|E8z4F4-|F2z2E4C2E2C4|z4D4C4B,4|\nV: Ins\nz16|z16|z16|z16|\n"
                         'V: Vocal\n"Fm"C4z12|\nV: Ins\nz16|\n')
    assert (hook.key, hook.bpm, hook.bars) == ("Cm", 104, 5)
    assert "%" not in hook.body, "the planner names the sections; the hook is only bars"


def test_a_tune_in_the_vocal_voice_is_kept_with_what_ins_plays():
    abc = 'X:1\nM:3/4\nL:1/8\nQ:1/4=90\nK:G\nV: Vocal\n"G"B2d2g2|a6|\nV: Ins\nZ2|\n'
    hook = composer.hook_of(abc)
    assert "M:3/4\nL:1/8\nQ:1/4=90" in hook.head and hook.head.endswith("K:G\n")
    assert hook.body == 'V: Vocal\n"G"B2d2g2|a6|\nV: Ins\nZ2|\n'


def test_a_score_with_no_notes_has_no_hook():
    import pytest
    with pytest.raises(composer.NoMelody):
        composer.hook_of("X:1\nM:4/4\nL:1/4\nK:C\nV: Vocal\nZ4|\nV: Ins\nZ4|\n")


def _source(sid="hum1", abc=HUM, title="Hum"):
    execute("""INSERT INTO sources(id, title, filename, stored_path, sha256, created_at, abc, transcribe_state, origin)
               VALUES(?, ?, 'melody.wav', '/tmp/melody.wav', ?, 1000.0, ?, 'done', 'recording')""",
            (sid, title, sid, abc))
    return sid


def test_a_hum_becomes_a_cover_whose_plan_follows_its_structure_with_the_hook(client):
    sid = _source()
    res = client.post("/api/composer/expand", json={"source_id": sid, "preset": "short", "role": "chorus",
                                                     "style": "folk, acoustic guitar"})
    assert res.status_code == 200, res.text
    data = res.json()
    assert (data["section"], data["bars"], data["key"], data["bpm"]) == ("chorus", 5, "Cm", 104)
    take = one("SELECT * FROM takes WHERE id = ?", (data["take_id"],))
    # A cover of the recording, whose score the planner writes: not a song from a prompt.
    assert take["kind"] == "cover" and take["source_id"] == sid and take["follow_structure"] == 1
    assert take["status"] == "queued" and take["abc"] == ""
    assert take["auto_render"] == 1, "rendered once the plan is written: the workflow ends in a cover"
    assert take["title"] == "Hum (Full Song)" and take["style"] == "folk, acoustic guitar, male vocals"
    assert take["lyrics"] == "[Verse 1]\n\n[Chorus]\n\n[Verse 2]\n\n[Chorus]\n\n[Outro]"
    hook = composer.hook_of(HUM)
    assert take["hook_abc"] == hook.head + hook.body and take["hook_section"] == "chorus"
    # The key and tempo come from the hook's header, which the plan opens with: no lock to move them.
    assert take["target_key"] is None and take["target_bpm"] is None

    node = jobs.build_plan_graph(take)["2"]
    assert node["class_type"] == jobs.HARMONY_NODE
    inputs = node["inputs"]
    assert inputs["hook_head"] == hook.head and inputs["hook_body"] == hook.body and inputs["hook_section"] == "chorus"
    assert inputs["follow_sections"] == "verse,chorus,verse,chorus,outro"


def test_the_words_in_the_lyrics_box_are_the_structure(client):
    sid = _source()
    words = "[Verse]\nA line\n\n[Chorus]\nThe hook line"
    res = client.post("/api/composer/expand", json={"source_id": sid, "role": "verse", "lyrics": words})
    assert res.status_code == 200, res.text
    take = one("SELECT lyrics, hook_section FROM takes WHERE id = ?", (res.json()["take_id"],))
    assert take["lyrics"] == words and take["hook_section"] == "verse"


def test_the_pages_settings_go_onto_the_song(client):
    """Expand sent only the style, the words and the voice: a Style LoRA chosen on the page was left out unsaid."""
    sid = _source()
    res = client.post("/api/composer/expand", json={
        "source_id": sid, "style": "mara, folk", "seed": 77, "normalise": True, "realaudio": False, "interpretation": "tight",
        "style_lora": "mara.safetensors", "style_lora_model": 0.8, "style_lora_clip": 0.6, "target_bpm": 90, "avoid": "drums",
        "target_meter": "3/4", "follow_structure": 0, "max_duration": 240})
    assert res.status_code == 200, res.text
    assert res.json()["bpm"] == 90
    take = one("SELECT * FROM takes WHERE id = ?", (res.json()["take_id"],))
    assert (take["style_lora"], take["style_lora_model"], take["style_lora_clip"]) == ("mara.safetensors", 0.8, 0.6)
    assert (take["seed"], take["normalise"], take["realaudio"], take["interpretation"]) == (77, 1, 0, "tight")
    assert (take["target_bpm"], take["avoid"], take["max_duration"], take["cap_typed"]) == (90, "drums", 240, 1)
    # The tune brings its own time signature, and the structure is always followed: the tune has a place in it.
    assert take["target_meter"] is None and take["follow_structure"] == 1
    graph = jobs.build_plan_graph(take)
    assert graph["21"]["inputs"]["lora_name"] == "mara.safetensors" and graph["2"]["inputs"]["hook_body"]


def test_a_structure_with_no_place_for_the_tune_is_refused(client):
    sid = _source()
    res = client.post("/api/composer/expand", json={"source_id": sid, "preset": "aaba", "role": "chorus"})
    assert res.status_code == 400 and "[Chorus]" in res.json()["detail"]
    two_verses = "[Verse]\nOnly a verse\n\n[Verse]\nAnd another"
    res = client.post("/api/composer/expand", json={"source_id": sid, "role": "chorus", "lyrics": two_verses})
    assert res.status_code == 400 and "lyrics" in res.json()["detail"]
    # The window is told the same before it asks.
    measured = client.post("/api/composer/measure", json={"source_id": sid, "role": "chorus", "lyrics": two_verses})
    assert measured.status_code == 200 and "lyrics" in measured.json()["problem"]


def test_a_recording_with_no_tune_is_refused(client):
    silent = _source("hum2", "X:1\nM:4/4\nL:1/4\nK:C\nV: Vocal\nZ4|\nV: Ins\nZ4|\n")
    assert client.post("/api/composer/expand", json={"source_id": silent}).status_code == 400
    untranscribed = _source("hum3", "")
    res = client.post("/api/composer/expand", json={"source_id": untranscribed})
    assert res.status_code == 400 and "Transcribe" in res.json()["detail"]
    assert client.post("/api/composer/expand", json={"source_id": "nonexistent"}).status_code == 404
    assert client.post("/api/composer/expand", json={}).status_code == 400
    assert client.post("/api/composer/expand", json={"abc": HUM}).status_code == 400, "a cover needs its recording"


def test_an_engine_that_cannot_hold_a_tune_is_told_to_be_rebuilt(client, monkeypatch):
    sid = _source()
    monkeypatch.setattr(jobs.ENGINE, "options_loaded", True)
    monkeypatch.setattr(jobs.ENGINE, "options", {**jobs.ENGINE.options, "hook": False})
    res = client.post("/api/composer/expand", json={"source_id": sid})
    assert res.status_code == 400 and "Rebuild" in res.json()["detail"]


def test_a_cover_made_from_a_hum_can_have_its_plan_written_again(client):
    sid = _source()
    take_id = client.post("/api/composer/expand", json={"source_id": sid}).json()["take_id"]
    execute("UPDATE takes SET status = 'planned', abc = 'X:1' WHERE id = ?", (take_id,))
    res = client.post(f"/api/takes/{take_id}/replan", json={})
    assert res.status_code == 200, res.text
    take = one("SELECT status, abc, hook_abc FROM takes WHERE id = ?", (take_id,))
    assert take["status"] == "queued" and take["abc"] == "" and take["hook_abc"], "the tune is held again"
    # A plain cover's score is its recording's transcription: nothing to write again.
    execute("UPDATE takes SET hook_abc = NULL, status = 'planned' WHERE id = ?", (take_id,))
    assert client.post(f"/api/takes/{take_id}/replan", json={}).status_code == 400


def test_a_plan_without_a_hook_is_unchanged(client):
    sid = _source()
    take_id = client.post("/api/composer/expand", json={"source_id": sid}).json()["take_id"]
    take = dict(one("SELECT * FROM takes WHERE id = ?", (take_id,)))
    take.update({"hook_abc": None, "hook_section": None, "follow_structure": 0})
    inputs = jobs.build_plan_graph(take)["2"]["inputs"]
    assert not any(name.startswith("hook_") for name in inputs)


def test_the_options_list_the_structures(client):
    data = client.get("/api/composer/options").json()
    assert {p["id"] for p in data["presets"]} == {"standard", "short", "aaba"}


def _score(*sections):
    """A score with these sections, (name, bars of singing), the band playing in all of them."""
    out = ["X:1", "T:", "M:4/4", "L:1/4", "Q:1/4=120", "V: Vocal", "V: Ins", "K:C"]
    for name, bars in sections:
        out += [f"% {name}", "V: Vocal", '"C"cdef|' * bars if bars else "Z4|", "V: Ins", "GGGG|" * (bars or 4)]
    return "\n".join(out) + "\n"


SONG = _score(("intro", 0), ("verse", 8), ("chorus", 2), ("verse", 8), ("chorus", 7), ("outro", 0))


def test_a_finished_songs_own_chorus_is_the_tune_rather_than_all_of_it(client):
    """The whole of a long recording went in every chorus: ten minutes, a few words spread over each."""
    tunes = composer.tunes_of(SONG)
    # The first chorus is a scrap of two bars, so it is the second; the band's intro is no part of a tune.
    assert {name: hook.bars for name, hook in tunes.items()} == {"chorus": 7, "verse": 8, "whole": 33}
    assert "GGGG" not in tunes["chorus"].body.split("V: Ins")[0]
    sid = _source("song1", SONG)
    asked = {"source_id": sid, "lyrics": "[Verse]\nOne\n\n[Chorus]\nTwo\n\n[Verse]\nThree\n\n[Chorus]\nTwo"}
    measured = client.post("/api/composer/measure", json=asked).json()
    assert (measured["tune"], measured["bars"], measured["words"], measured["problem"]) == ("chorus", 7, "song", None)
    assert measured["seconds"] == (13 + 7 + 13 + 7) * 2
    assert client.post("/api/composer/measure", json={**asked, "role": "verse"}).json()["tune"] == "verse"
    made = client.post("/api/composer/expand", json=asked).json()
    assert made["bars"] == 7
    # The whole of it is still there to choose, and a part it does not have is refused.
    assert client.post("/api/composer/expand", json={**asked, "tune": "whole"}).json()["bars"] == 33
    assert client.post("/api/composer/expand", json={**asked, "tune": "bridge"}).status_code == 400


def test_a_short_recording_is_the_tune_whole_whatever_sections_it_was_heard_in():
    assert list(composer.tunes_of(HUM)) == ["whole"]
    short = composer.tunes_of(_score(("verse", 4), ("chorus", 4)))
    assert set(short) == {"chorus", "verse", "whole"} and composer.usual_tune(short, "chorus") == "whole"


def test_a_tunes_own_words_go_where_it_does_and_are_not_the_whole_song(client):
    """The words heard in a hum are one verse, and taken as the structure they made a song of one verse: the hum."""
    sid = _source()
    heard = {"source_id": sid, "preset": "short", "lyrics": "[Verse]\nOne light\nEverybody sees one light"}
    measured = client.post("/api/composer/measure", json=heard).json()
    assert measured["words"] == "tune" and measured["sections"] == ["verse", "chorus", "verse", "chorus", "outro"]
    take = one("SELECT lyrics FROM takes WHERE id = ?", (client.post("/api/composer/expand", json=heard).json()["take_id"],))
    sung = "[Chorus]\nOne light\nEverybody sees one light"
    assert take["lyrics"] == f"[Verse]\n\n{sung}\n\n[Verse]\n\n{sung}\n\n[Outro]"
    # In a verse they are the first one's; each verse has words of its own.
    words, _ = composer.words_for(heard["lyrics"], "short", "verse")
    assert words.count("One light\n") == 1 and words.startswith("[Verse]\nOne light")
    # And they can still be all there is.
    only = client.post("/api/composer/measure", json={**heard, "role": "verse", "preset": "words"}).json()
    assert only["sections"] == ["verse"] and only["seconds"] < 60


def test_the_rest_of_a_songs_words_are_written_around_the_tunes(client):
    from app import lyrics
    given = "One light\nEverybody sees one light"
    sections = ["Verse", "Chorus", "Verse", "Chorus"]
    prompt = lyrics.build_prompt("a lighthouse", "folk", "verse-chorus", sections=sections, given=given)
    assert "The chorus is already written" in prompt and given in prompt and "Write in English" not in prompt
    assert "in this order: Verse, Verse\n" in prompt, "only the others are asked for"
    draft = lyrics.parse("Title: Lamp\n[Verse]\nFirst\n\n[Chorus]\nOne LIGHT, changed\n\n[Verse]\nSecond\n\n[Chorus]\nChanged")
    assert lyrics.with_given(draft, sections, "chorus", given)["lyrics"] == (
        f"[Verse]\nFirst\n\n[Chorus]\n{given}\n\n[Verse]\nSecond\n\n[Chorus]\n{given}")
    # A first verse the writer copied is dropped, and one it left out costs none of the others.
    for written in ("[Verse]\nOne light\nEverybody sees one light\n\n[Chorus]\nC\n\n[Verse]\nSecond",
                    "[Chorus]\nC\n\n[Verse]\nSecond"):
        out = lyrics.with_given(lyrics.parse(written), sections[:3], "verse", given)
        assert out["lyrics"] == f"[Verse]\n{given}\n\n[Chorus]\nC\n\n[Verse]\nSecond" and not out["problems"]
    assert lyrics.with_given(lyrics.parse(f"[Chorus]\n{given}"), sections, "chorus", given)["problems"]
    # The tune's words written out as the chorus as well are no chorus.
    assert lyrics.with_given(lyrics.parse(f"[Chorus]\n{given}\n\n[Verse]\nSecond"), sections[:3], "verse", given)["problems"]

    asked = {"brief": "a lighthouse", "sections": ["verse", "chorus"], "given": "[Verse]\n" + given}
    record = client.post("/api/lyrics", json=asked).json()
    assert record["given"] == given and record["given_section"] == "chorus"
    assert client.post("/api/lyrics", json={**asked, "sections": ["verse"]}).status_code == 400

"""Takes heard while they are still being made (app/early.py)."""
import asyncio
import io

import numpy as np
import pytest

from app import early

RATE = early.RATE


def tone(seconds, start=0.0, level=0.3, hz=220.0):
    t = start + np.arange(int(seconds * RATE)) / RATE
    one = (np.sin(2 * np.pi * hz * t) * level * 32767).astype(np.int16)
    return np.stack([one, one], axis=1)


@pytest.fixture(autouse=True)
def nothing_live():
    early.LIVE.clear()
    yield
    early.LIVE.clear()


async def _parts(song, start):
    return [part async for part in early.stream(song, start)]


def heard(song, start=0.0):
    import av

    with av.open(io.BytesIO(b"".join(asyncio.run(_parts(song, start))))) as f:
        return np.concatenate([frame.to_ndarray().reshape(-1, 2) for frame in f.decode(audio=0)])


def test_pieces_and_the_finished_take_are_one_recording():
    song = early.begin("a")
    song.add(tone(5), 0)
    assert early.heard("a") == pytest.approx(4.9)        # the last of it waits for what it runs into
    song.add(tone(5.1, 4.9), int(4.9 * RATE))
    song.finish(tone(20))
    whole = heard(song)
    assert len(whole) == 20 * RATE
    assert np.abs(whole.astype(int) - tone(20)).max() < 40       # the same tone throughout: no gap, no jump at a join


def test_a_finished_take_at_another_level_does_not_jump():
    song = early.begin("a")
    song.add(tone(6, level=0.2), 0)
    song.finish(tone(30, level=0.4))                     # normalised louder
    levels = [np.abs(song.sound[int(s * RATE):int((s + 0.5) * RATE)]).max() / 32767 for s in np.arange(0, 29, 0.5)]
    assert max(b / a for a, b in zip(levels, levels[1:])) < 1.1
    assert levels[0] == pytest.approx(0.2, abs=0.01) and levels[-1] == pytest.approx(0.4, abs=0.01)


def test_a_piece_after_a_gap_is_refused():
    song = early.begin("a")
    song.add(tone(5), 0)
    with pytest.raises(ValueError):
        song.add(tone(5), 6 * RATE)


def test_a_stopped_take_ends_where_it_got_to():
    song = early.begin("a")
    song.add(tone(5), 0)
    early.end("a")
    assert early.heard("a") is None
    assert len(heard(song)) == 5 * RATE


def test_a_song_still_being_made_can_be_begun_part_way():
    song = early.begin("a", expected=40)
    song.add(tone(10), 0)
    early.end("a")
    assert np.abs(heard(song, 6.5).astype(int) - tone(3.5, 6.5)).max() < 40      # from that moment of it to the end of what there is
    assert b"".join(asyncio.run(_parts(song, 99)))[:4] == b"fLaC"                # past the end: a recording with nothing in it


def test_the_waveform_covers_the_length_the_score_says_as_far_as_it_has_got():
    song = early.begin("a", expected=40)
    song.add(tone(10.1), 0)
    shape = song.peaks()
    assert (shape["seconds"], shape["length"], len(shape["peaks"])) == (10.0, 40, early.COLUMNS)
    drawn = sum(1 for p in shape["peaks"] if p > 0)
    assert drawn == pytest.approx(early.COLUMNS / 4, abs=2) and all(shape["peaks"][:drawn]) and max(shape["rms"]) == 1.0
    song.add(tone(40, 10.0), 10 * RATE)                                          # longer than the score said
    assert song.length == song.seconds == pytest.approx(49.9)
    song.finish(tone(55))
    assert song.length == 55 and early.begin("b").length == 0


def test_a_player_waits_for_what_is_not_made_yet():
    async def play():
        song, got = early.begin("a"), []
        song.add(tone(2), 0)

        async def listen():
            async for part in early.stream(song):
                got.append(part)
        listening = asyncio.create_task(listen())
        await asyncio.sleep(0.4)
        before = sum(map(len, got))
        assert before and not listening.done()
        song.finish(tone(8))
        await asyncio.wait_for(listening, 10)
        assert sum(map(len, got)) > before * 2 and song.players == 0
    asyncio.run(play())


def test_making_a_take_again_starts_it_again():
    first = early.begin("a")
    first.add(tone(5), 0)
    second = early.begin("a")
    assert first.over and second is not first and early.heard("a") is None


TAKE = {"id": "t1", "style": "indie pop", "lyrics": "[verse]\nla la", "abc": "X:1\nK:C\n", "seed": 42, "sound_seed": 7,
        "mode": "full", "max_duration": 120, "sampler_steps": 24}


def test_a_render_is_made_in_pieces_unless_that_is_off(client, monkeypatch):
    from app import jobs

    monkeypatch.setitem(jobs.ENGINE.options, "early", True)
    graph = jobs.build_render_graph(TAKE)                                      # on by default
    assert client.put("/api/settings", json={"key": "playback.early", "value": "off"}).status_code == 200
    plain = jobs.build_render_graph(TAKE)
    assert (plain["11"]["class_type"], plain["14"]["class_type"]) == ("YuE2GenerateMusic", "KSampler")
    assert client.put("/api/settings", json={"key": "playback.early", "value": "on"}).status_code == 200
    assert (graph["11"]["class_type"], graph["14"]["class_type"]) == ("Yue2GenerateMusicEarly", "Yue2KSampler")
    assert graph["14"]["inputs"] == plain["14"]["inputs"]                      # the finished take, as it always was
    assert {k: v for k, v in graph["11"]["inputs"].items() if k in plain["11"]["inputs"]} == plain["11"]["inputs"]
    assert graph["11"]["inputs"]["sound_seed"] == 7 and graph["11"]["inputs"]["steps"] == 24
    monkeypatch.setitem(jobs.ENGINE.options, "early", False)                   # an engine that cannot
    assert jobs.build_render_graph(TAKE)["11"]["class_type"] == "YuE2GenerateMusic"


def test_a_full_song_begins_as_the_jam_pass_it_is_made_from(client, monkeypatch):
    from app import jobs
    from app.db import one

    abc = "X:1\nM:4/4\nL:1/16\nQ:1/4=120\nV: Vocal\nK:C\n[V: Vocal] " + "C4 D4 E4 F4 | G4 A4 B4 c4 | " * 8 + "\n"
    seed = client.post("/api/jam/roll", json={"style": "synthwave", "lyrics": "[verse]\nla la", "instrumental": False}).json()
    jobs.execute("UPDATE takes SET abc = ? WHERE id = ?", (abc, seed["id"]))
    asked = {"style": "synthwave", "lyrics": "[verse]\nla la", "instrumental": False, "base_take_id": seed["id"], "lock_score": True, "seed": 5}
    made = client.post("/api/jam/roll", json={**asked, "max_duration": 40}).json()
    whole = client.post("/api/jam/roll", json={**asked, "base_take_id": made["id"], "snippet": False, "max_duration": 300}).json()
    take = one("SELECT * FROM takes WHERE id = ?", (whole["id"],))
    assert made["opening_seconds"] is None and take["opening_seconds"] == 40
    monkeypatch.setitem(jobs.ENGINE.options, "early", True)
    assert "opening_seconds" not in jobs.build_render_graph(take)["11"]["inputs"]        # an engine that cannot
    monkeypatch.setitem(jobs.ENGINE.options, "opening", True)
    assert jobs.build_render_graph(take)["11"]["inputs"]["opening_seconds"] == 40
    client.put("/api/settings", json={"key": "playback.early", "value": "off"})
    quiet = jobs.build_render_graph(take)
    assert quiet["11"]["inputs"]["pieces"] is False and quiet["14"]["inputs"]["opening_frames"] == 1000
    assert jobs.build_render_graph(one("SELECT * FROM takes WHERE id = ?", (made["id"],)))["14"]["class_type"] == "KSampler"

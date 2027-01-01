"""Music videos end to end, with an engine that makes plain coloured clips: made, stopped and carried on, a shot
made again or brought back, finished in high quality, set aside for a new one, and the Storyboard's own jobs."""
import asyncio
import itertools
import json
import re
import shutil
import subprocess
from pathlib import Path

import numpy as np
import pytest

from app import animation, artwork, db, dynamics, forced_align, jobs, language, llm, stems, treatments, video, voices

from conftest import make_take, tone

LINES = [("lanterns glow upon the harbour", 1.0, 5.0), ("i hear you calling me tonight", 6.0, 10.0),
         ("rain falls along the empty road", 11.0, 15.0), ("hold me until the morning", 16.0, 20.0),
         ("ships are sailing out to sea", 21.0, 25.0), ("stay with me a while", 26.0, 30.0)]
SECONDS = 36.0


class Engine:
    """What the engine was asked for, and the clips it makes."""

    def __init__(self):
        self.graphs, self.uploads, self.stop_after, self.fail_on, self.job = [], {}, None, None, None

    async def upload(self, path, name):
        self.uploads[name] = path.read_bytes()
        return name

    async def run(self, kind, ref_id, graph):
        nodes = {v["class_type"]: v["inputs"] for v in graph.values()}
        if "YeufonicSaveClip" not in nodes:
            return {"outputs": {}}
        if self.fail_on and re.search(self.fail_on, nodes["YeufonicSaveClip"]["name"]):
            raise RuntimeError("engine error: no")
        self.graphs.append(nodes)
        upgrade = "YeufonicLoadLatent" in nodes
        frames = int(self.uploads[nodes["YeufonicLoadLatent"]["name"]]) if upgrade else nodes["EmptyLTXVLatentVideo"]["length"]
        out = {"videos": [{"clip": frames}], "images": [{"still": True}]}
        if self.stop_after and len(self.graphs) >= self.stop_after:
            jobs.CANCELLED.add(ref_id)
        saves = {"latents": [{"latent": frames}]} if "YeufonicSaveLatent" in nodes else {}
        return {"clip": out, "latent": saves}

    async def download(self, item, dest):
        if "latent" in item:
            dest.write_text(str(item["latent"]))
        elif "still" in item:
            dest.write_bytes(artwork.png_bytes(np.zeros((8, 8, 4), dtype=np.uint8)))
        else:
            shade = f"0x{len(self.graphs) * 7 % 256:02x}{len(self.graphs) * 31 % 256:02x}40"
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"color=c={shade}:s=64x36:r=24:d=60",
                            "-frames:v", str(item["clip"]), "-c:v", "libx264", "-preset", "ultrafast", str(dest)], check=True)


@pytest.fixture
def engine(client, monkeypatch):
    fake = Engine()
    monkeypatch.setattr(jobs, "_run_graph", fake.run)
    monkeypatch.setattr(jobs, "_upload", fake.upload)
    monkeypatch.setattr(jobs.ENGINE, "download", fake.download)
    monkeypatch.setattr(jobs, "_outputs_of", lambda got, kinds: [got.get("latent" if "Latent" in kinds[0] else "clip") or {}])
    monkeypatch.setattr(jobs, "_drop_engine_output", lambda item: None)
    for option in ("ltx", "ltx_latent_cache", "ltx_clip_frames"):
        monkeypatch.setitem(jobs.ENGINE.options, option, True)

    async def nothing(*args, **kw):
        return None

    monkeypatch.setattr(jobs.ENGINE, "free", nothing)
    monkeypatch.setattr(animation, "FORMATS", {"square": (64, 64), "vertical": (36, 64), "landscape": (64, 36)})
    monkeypatch.setattr(video, "lead_vocal", nothing)
    monkeypatch.setattr(video, "song_beats", nothing)
    return fake


@pytest.fixture
def take(client, tmp_path):
    words = "[verse 1]\n" + "\n".join(t for t, _, _ in LINES[:3]) + "\n[chorus 1]\n" + "\n".join(t for t, _, _ in LINES[3:])
    song = tone(tmp_path / "takes" / "song.flac", SECONDS)
    made = make_take(title="Harbour lights", lyrics=words, audio_path=str(song), duration=SECONDS)
    artwork.png_path(made["id"]).parent.mkdir(parents=True, exist_ok=True)
    artwork.png_path(made["id"]).write_bytes(artwork.png_bytes(np.full((64, 64, 4), 90, dtype=np.uint8)))
    from app import library
    forced_align.save_sync(song, library.sung_words("song", words), {"lines": [
        {"text": t, "start": a, "end": b, "section": "verse 1" if n < 3 else "chorus 1", "words": []}
        for n, (t, a, b) in enumerate(LINES)]})
    return made


def run(client, take, path="render", expect="done", **body):
    got = client.post(f"/api/takes/{take['id']}/animation/{path}", json=body)
    assert got.status_code == 200, got.text
    job = got.json()["job"]
    asyncio.run(jobs.run_animation(job["id"]))
    done = animation.JOBS[job["id"]]
    assert done["state"] == expect, (done["state"], done["error"])
    return done


def settings(**kw):
    return {"ltx_quality": "draft", "ltx_pacing": "quick", "ltx_cutaways": "some", "ltx_auto_shots": False,
            "ltx_board": {"perf": "move", "place": "A harbour at night"}, "ltx_prompt": "A harbour at night.", **kw}


def shots(take, name="square-full"):
    return animation.parts_state(take["id"], name)


def test_a_video_is_made_and_its_length_is_the_songs(client, engine, take):
    run(client, take, settings=settings())
    state = shots(take)
    assert state["complete"] and state["done"] == state["total"] >= 4 and not state["resumable"]
    mp4 = animation.folder(take["id"]) / "square-full.mp4"
    assert abs(video.frames_in(mp4, 0) - SECONDS * 24) <= 8
    plan = animation.load_parts_plan(take["id"], "square-full")
    assert plan["film"] and plan["film"] == animation.film_of(take["id"], "square-full")
    assert client.get(f"/api/takes/{take['id']}/animation").json()["renders"][0]["stale_settings"] is False


def test_a_stopped_video_carries_on_with_the_settings_it_started_with(client, engine, take):
    engine.stop_after = 2
    run(client, take, expect="cancelled", settings=settings())
    state = shots(take)
    assert state["resumable"] and state["done"] == 2
    before = animation.load_parts_plan(take["id"], "square-full")["parts"]
    engine.stop_after, made = None, len(engine.graphs)
    run(client, take, resume=True, settings=settings(ltx_quality="standard", ltx_pacing="long", ltx_prompt="A desert."))
    after = animation.load_parts_plan(take["id"], "square-full")["parts"]
    assert [p["at"] for p in after] == [p["at"] for p in before]
    assert len(engine.graphs) - made == len(after) - 2 and shots(take)["quality"] == "draft"
    # and it says so where the settings chosen now differ from the ones it was made with
    assert client.get(f"/api/takes/{take['id']}/animation").json()["renders"][0]["stale_settings"] is True


def test_a_new_video_sets_the_last_aside_and_it_can_be_brought_back(client, engine, take):
    run(client, take, settings=settings())
    first = animation.load_parts_plan(take["id"], "square-full")
    engine.stop_after = len(engine.graphs) + 1
    run(client, take, expect="cancelled", settings=settings(ltx_pacing="long"))
    kept = animation.versions(take["id"])["square-full"]
    assert len(kept) == 1 and kept[0]["has_video"] and kept[0]["done"] == kept[0]["shots"]
    assert client.get(f"/api/takes/{take['id']}/animation/versions/square-full/{kept[0]['id']}.mp4").status_code == 200
    # the video on disk is still the first one, and the shots being made know it is not theirs
    assert shots(take)["complete"] is False
    back = client.post(f"/api/takes/{take['id']}/animation/versions/square-full/{kept[0]['id']}/restore")
    assert back.status_code == 200 and shots(take)["complete"]
    assert animation.load_parts_plan(take["id"], "square-full")["film"] == first["film"]
    assert len(animation.versions(take["id"])["square-full"]) == 1      # the one it replaced, one shot in


def test_a_shot_made_again_takes_the_ones_that_carry_on_from_it_and_can_go_back(client, engine, take):
    run(client, take, settings=settings(ltx_cutaways="none"))
    plan = animation.load_parts_plan(take["id"], "square-full")["parts"]
    head = next(i for i in range(len(plan) - 1) if plan[i]["new"] and not plan[i + 1]["new"])
    linked = animation.linked_after(plan, head)
    folder = animation.parts_dir(take["id"], "square-full")
    was = {i: (folder / plan[i]["clip"]).read_bytes() for i in (head, *linked)}
    made = len(engine.graphs)
    run(client, take, "shot", name="square-full", index=head)
    assert len(engine.graphs) - made == 1 + len(linked) and shots(take)["behind"]
    assert all((folder / plan[i]["clip"]).read_bytes() != was[i] for i in was)
    tried = shots(take)["parts"][head]["attempts"]
    assert len(tried) == 1 and tried[0]["with"] == 1 + len(linked)
    run(client, take, "shot", name="square-full", index=head, restore=tried[0]["n"])
    assert all((folder / plan[i]["clip"]).read_bytes() == was[i] for i in was)
    assert shots(take)["behind"] and len(shots(take)["parts"][head]["attempts"]) == 1     # and back again the same way
    assert len(engine.graphs) - made == 1 + len(linked)


def test_a_scene_made_again_as_it_is_opens_on_a_new_picture(client, engine, take, monkeypatch):
    drawn = []

    async def draw(tag, words, refs, **_):
        drawn.append(words)
        return artwork.png_bytes(np.full((40, 40, 4), 10 + len(drawn), dtype=np.uint8)), "me"

    monkeypatch.setattr(video, "draw_still", draw)
    monkeypatch.setattr(artwork, "flux2_ref_ready", lambda: True)
    run(client, take, settings=settings(ltx_treatment="party", ltx_auto_shots=True))
    plan = animation.load_parts_plan(take["id"], "square-full")["parts"]
    scene = next(i for i, p in enumerate(plan) if str(p["picture"]).startswith("part:"))
    still = animation.parts_dir(take["id"], "square-full") / f"p{scene:03d}-kf.png"
    was, before = still.read_bytes(), len(drawn)
    run(client, take, "shot", name="square-full", index=scene)
    now = animation.load_parts_plan(take["id"], "square-full")["parts"][scene]
    assert len(drawn) == before + 1 and still.read_bytes() != was and now["prompt"] == plan[scene]["prompt"]
    run(client, take, "shot", name="square-full", index=scene, restore=now["attempts"][-1]["n"])
    assert still.read_bytes() == was
    engine.fail_on = rf"-{scene}$"
    run(client, take, "shot", expect="failed", name="square-full", index=scene)
    assert still.read_bytes() == was and shots(take)["behind"]


def test_people_kept_the_same_are_not_told_of_what_they_may_not_have():
    for same in (video.SAME_PEOPLE, video.SAME_BOTH, video.SAME_PERSON, video.SAME_SINGER, video.KEPT, video.KEPT_DRESSED):
        assert not re.search("beard|glasses|\\bhat\\b|jewel", same)
        assert "hair" not in video._as_models(same) or same in (video.KEPT, video.KEPT_DRESSED)


@pytest.mark.parametrize("own_words", [False, True])
def test_a_scenes_picture_is_drawn_again_before_the_video_is_made(client, engine, take, monkeypatch, own_words):
    """With the same words, typed or not; and one that fails or is stopped leaves the picture there was."""
    drawn, failing = [], []

    async def gemma(owner, prompt, **_):
        if "SHOT" in prompt:
            return "\n".join(f"SHOT {n}: Waves number {n} against the stone harbour wall." for n in range(20))
        return "A stone harbour under lanterns.\nverse: Boats rocking at their moorings.\nchorus: The harbour mouth opening to the sea."

    async def draw(tag, words, refs, **_):
        if failing:
            raise RuntimeError(failing[0])
        drawn.append(words)
        return artwork.png_bytes(np.full((16, 16, 4), 10 + len(drawn), dtype=np.uint8)), "me"

    monkeypatch.setattr(jobs, "gemma_text", gemma)
    monkeypatch.setattr(artwork, "gemma_ready", lambda: True)
    monkeypatch.setattr(artwork, "flux2_ref_ready", lambda: True)
    monkeypatch.setattr(video, "draw_still", draw)
    run(client, take, "quick", who="cover", look="neon", format="square")
    i = next(p["index"] for p in shots(take)["parts"] if p["still"] and p["camera"] != "singer")
    folder = animation.parts_dir(take["id"], "square-full")
    still = folder / f"p{i:03d}-kf.png"
    if own_words:
        run(client, take, "shot", name="square-full", index=i, prompt="A man mending nets", still_only=True)
    text = shots(take)["parts"][i]["text"]
    assert (text == "A man mending nets") == own_words
    for _ in range(2):
        was, count = still.read_bytes(), len(drawn)
        run(client, take, "shot", name="square-full", index=i, still_only=True)
        assert len(drawn) == count + 1 and still.read_bytes() != was and shots(take)["parts"][i]["text"] == text
    was = still.read_bytes()
    for reason in ("engine error: no", "cancelled"):
        failing[:] = [reason]
        job = client.post(f"/api/takes/{take['id']}/animation/shot", json={"name": "square-full", "index": i, "still_only": True}).json()["job"]
        asyncio.run(jobs.run_animation(job["id"]))
        assert still.read_bytes() == was and shots(take)["parts"][i]["text"] == text, reason
    failing.clear()
    assert shots(take)["prepared"] and not engine.graphs and not list(folder.glob("*.was.png"))
    # one left with no picture by an earlier version gets one
    still.unlink()
    run(client, take, "shot", name="square-full", index=i, still_only=True)
    assert still.is_file()


def test_a_shot_that_could_not_be_made_again_is_left_as_it_was(client, engine, take):
    run(client, take, settings=settings())
    plan = animation.load_parts_plan(take["id"], "square-full")
    folder = animation.parts_dir(take["id"], "square-full")
    was = (folder / "p001.mp4").read_bytes()
    engine.fail_on = r"-1$"
    done = run(client, take, "shot", expect="failed", name="square-full", index=1, prompt="A lighthouse turning slowly")
    assert "engine error" in done["error"]
    now = animation.load_parts_plan(take["id"], "square-full")
    assert now["parts"][1]["prompt"] == plan["parts"][1]["prompt"] and now["parts"][1]["seed"] == plan["parts"][1]["seed"]
    assert (folder / "p001.mp4").read_bytes() == was and shots(take)["complete"]


def test_shots_changed_together_are_each_made_once_and_joined_when_asked(client, engine, take, monkeypatch):
    run(client, take, settings=settings(ltx_cutaways="none"))
    plan = animation.load_parts_plan(take["id"], "square-full")["parts"]
    head = next(i for i in range(len(plan) - 1) if plan[i]["new"] and not plan[i + 1]["new"])
    linked = animation.linked_after(plan, head)
    apart = next(i for i, p in enumerate(plan) if p["new"] and i != head)
    group = {head, *linked, apart, *animation.linked_after(plan, apart)}
    folder = animation.parts_dir(take["id"], "square-full")
    was = {i: (folder / p["clip"]).read_bytes() for i, p in enumerate(plan)}
    joins, made, join = [], len(engine.graphs), video.join_clips
    monkeypatch.setattr(video, "join_clips", lambda *a: (joins.append(1), join(*a)))
    run(client, take, "shots", name="square-full", changes=[
        {"index": apart}, {"index": linked[0], "prompt": "She turns to the window"}, {"index": head}])
    now = animation.load_parts_plan(take["id"], "square-full")["parts"]
    assert len(engine.graphs) - made == len(group) and not joins and shots(take)["behind"]
    assert {i for i in was if (folder / now[i]["clip"]).read_bytes() != was[i]} == group
    assert "She turns to the window" in now[linked[0]]["prompt"] and now[head]["prompt"] == plan[head]["prompt"]
    # one goes back while another is made again
    made = len(engine.graphs)
    run(client, take, "shots", name="square-full", changes=[
        {"index": head, "restore": now[head]["attempts"][-1]["n"]},
        {"index": linked[0], "restore": now[linked[0]]["attempts"][-1]["n"]}, {"index": apart}])
    assert all((folder / plan[i]["clip"]).read_bytes() == was[i] for i in (head, *linked))
    assert len(engine.graphs) - made == len(group) - 1 - len(linked) and shots(take)["behind"] and not joins
    old = animation.film_of(take["id"], "square-full")
    assert client.get(f"/api/takes/{take['id']}/animation").json()["renders"][0]["name"] == "square-full"    # still there to play
    made = len(engine.graphs)
    run(client, take, resume=True)
    state = shots(take)
    assert len(joins) == 1 and len(engine.graphs) == made and state["complete"] and not state["behind"]
    assert animation.film_of(take["id"], "square-full") != old
    twice = {"name": "square-full", "changes": [{"index": 0}, {"index": 0, "camera": "scene"}]}
    assert client.post(f"/api/takes/{take['id']}/animation/shots", json=twice).status_code == 400


def test_a_changed_video_set_aside_keeps_the_one_it_was_joined_into(client, engine, take):
    run(client, take, settings=settings())
    mp4 = animation.folder(take["id"]) / "square-full.mp4"
    was = mp4.read_bytes()
    run(client, take, "shot", name="square-full", index=1)
    run(client, take, settings=settings(ltx_pacing="long"))
    kept = animation.versions(take["id"])["square-full"]
    assert len(kept) == 1 and kept[0]["has_video"] and shots(take)["complete"] and mp4.read_bytes() != was
    assert client.post(f"/api/takes/{take['id']}/animation/versions/square-full/{kept[0]['id']}/restore").status_code == 200
    assert mp4.read_bytes() == was and shots(take)["behind"] and shots(take)["resumable"]


def test_putting_a_video_together_says_how_far_it_is_and_can_be_stopped(client, engine, take, monkeypatch):
    run(client, take, settings=settings())
    run(client, take, "shot", name="square-full", index=1)
    was, heard, tell = (animation.folder(take["id"]) / "square-full.mp4").read_bytes(), [], video._tell
    monkeypatch.setattr(video, "_tell", lambda job, stage, part=0.0: (tell(job, stage, part), heard.append(job["progress"]),
                                                                    jobs.CANCELLED.add(job["id"]) if stage == "Putting it together" else None))
    run(client, take, expect="cancelled", resume=True)
    assert shots(take)["behind"] and (animation.folder(take["id"]) / "square-full.mp4").read_bytes() == was
    monkeypatch.setattr(video, "_tell", lambda job, stage, part=0.0: (tell(job, stage, part), heard.append(job["progress"])))
    heard.clear()
    run(client, take, resume=True)
    assert shots(take)["complete"] and heard[0] == 0 and heard[-1] > 0.9


@pytest.mark.parametrize("how", ["failed", "cancelled"])
def test_changes_that_stop_part_way_keep_the_shots_that_were_finished(client, engine, take, how):
    run(client, take, settings=settings(ltx_cutaways="many"))
    plan = animation.load_parts_plan(take["id"], "square-full")["parts"]
    alone = [i for i, p in enumerate(plan) if p["new"] and not animation.linked_after(plan, i)]
    first, second = alone[0], alone[-1]
    assert first != second
    folder = animation.parts_dir(take["id"], "square-full")
    was = {i: (folder / plan[i]["clip"]).read_bytes() for i in (first, second)}
    if how == "failed":
        engine.fail_on = rf"-{second}$"
    else:
        engine.stop_after = len(engine.graphs) + 1
    run(client, take, "shots", expect=how, name="square-full", changes=[{"index": first}, {"index": second}])
    assert (folder / plan[first]["clip"]).read_bytes() != was[first]
    assert (folder / plan[second]["clip"]).read_bytes() == was[second]
    state = shots(take)
    assert state["done"] == state["total"] and state["resumable"] and not state["complete"]
    engine.fail_on = engine.stop_after = None
    made = len(engine.graphs)
    run(client, take, resume=True)       # Finish video: only put together
    assert len(engine.graphs) == made and shots(take)["complete"]


def test_a_shot_can_be_turned_to_a_scene_or_to_the_singer_without_moving_the_rest(client, engine, take):
    run(client, take, settings=settings(ltx_cutaways="none"))
    plan = animation.load_parts_plan(take["id"], "square-full")["parts"]
    held = next(i for i, p in enumerate(plan) if not p["new"] and p["camera"] == "singer")
    run(client, take, "shot", name="square-full", index=held, camera="scene", prompt="A lighthouse turning slowly")
    now = animation.load_parts_plan(take["id"], "square-full")["parts"]
    assert now[held]["camera"] == "away" and now[held]["new"] and now[held]["trim"] == plan[held]["overlap"]
    assert now[held]["prompt"].startswith("A lighthouse turning slowly.")
    mp4 = animation.folder(take["id"]) / "square-full.mp4"
    assert abs(video.frames_in(mp4, 0) - SECONDS * 24) <= 8
    run(client, take, "shot", name="square-full", index=held, camera="singer")
    now = animation.load_parts_plan(take["id"], "square-full")["parts"]
    assert now[held]["camera"] == "singer" and now[held]["picture"] == "singer" and now[held]["sung"] in now[held]["prompt"]
    assert abs(video.frames_in(mp4, 0) - SECONDS * 24) <= 8
    silent = next((i for i, p in enumerate(now) if not p["sung"]), None)
    if silent is not None:
        assert client.post(f"/api/takes/{take['id']}/animation/shot",
                           json={"name": "square-full", "index": silent, "camera": "singer"}).status_code == 400


def test_a_draft_is_finished_from_its_saved_first_pass(client, engine, take):
    run(client, take, settings=settings())
    assert shots(take)["can_upgrade"]
    made = len(engine.graphs)
    run(client, take, "upgrade", name="square-full")
    asked = engine.graphs[made:]
    assert len(asked) == shots(take)["total"] and all("YeufonicLoadLatent" in g for g in asked)
    assert shots(take)["quality"] == "standard" and not shots(take)["can_upgrade"] and shots(take)["complete"]
    assert client.get(f"/api/takes/{take['id']}/animation").json()["renders"][0]["stale_settings"] is False


def test_a_video_keeps_its_own_copy_of_the_pictures_it_opens_on(client, engine, take):
    singer = artwork.add_to_pool(artwork.png_bytes(np.full((40, 40, 4), 200, dtype=np.uint8)), "me", kind="upload")
    engine.stop_after = 1
    run(client, take, expect="cancelled", settings=settings(ltx_singer=f"u:{singer}", ltx_cutaways="none"))
    artwork.delete_from_pool(singer)
    engine.stop_after = None
    run(client, take, resume=True)
    plan = animation.load_parts_plan(take["id"], "square-full")
    assert not plan["notices"] and "singer:0" in plan["pictures"]
    run(client, take, settings=settings(ltx_singer=f"u:{singer}", ltx_cutaways="none"))
    assert any("deleted" in n for n in shots(take)["notices"])      # a new one has to do without, and says so


def test_changes_to_a_shot_stay_with_their_place_in_the_song(take):
    song = video.song_of(take)
    plan = video.plan_of(take["id"], animation.clean_settings(settings()), song)
    i = next(n for n, p in enumerate(plan) if p["sung"] and n)
    p = plan[i]
    edit = {animation.edit_key(p): {"camera": "away", "prompt": "Mine", "at": p["at"], "until": p["until"], "sung": p["sung"]}}
    for change in ({}, {"ltx_pacing": "long"}, {"ltx_rhythm_seed": 9}, {"ltx_cutaways": "many"}):
        now = video.plan_of(take["id"], animation.clean_settings(settings(ltx_overrides=edit, **change)), song)
        mine = [q for q in now if q["prompt"] == "Mine"]
        assert len(mine) == 1 and mine[0]["at"] < p["until"] and mine[0]["until"] > p["at"], change
        assert not animation.lost_edits({"ltx_overrides": edit}, now)
    far = {"s900000": {"camera": "auto", "prompt": "Gone", "at": 900.0, "until": 905.0, "sung": ""}}
    now = video.plan_of(take["id"], animation.clean_settings(settings(ltx_overrides=far)), song)
    assert [e["key"] for e in animation.lost_edits({"ltx_overrides": far}, now)] == ["s900000"]


def test_a_preview_shows_the_shot_the_whole_video_would_have_there(client, engine, take):
    chosen = animation.clean_settings(settings(ltx_cutaways="many"))
    whole = video.plan_of(take["id"], chosen, video.song_of(take))
    for p in whole:
        got = animation.ltx_plan(take["id"], chosen, video.song_of(take).sections, p["at"], p["until"] - p["at"],
                                 video.song_of(take).lines, total=SECONDS)
        assert len(got) == 1 and got[0]["camera"] == p["camera"] and got[0]["new"]
    clip = animation.ltx_plan(take["id"], chosen, video.song_of(take).sections, 7.0, 15.0, video.song_of(take).lines, total=SECONDS)
    inner = {round(p["at"], 2) for p in clip[1:]}
    assert inner <= {round(p["at"], 2) for p in whole} and clip[0]["at"] == 7.0 and clip[-1]["until"] == 22.0


def test_the_short_way_plans_draws_and_waits_then_is_made(client, engine, take, monkeypatch):
    png = artwork.png_bytes(np.zeros((16, 16, 4), dtype=np.uint8))
    monkeypatch.setattr(artwork, "gemma_ready", lambda: True)
    monkeypatch.setattr(artwork, "flux2_ref_ready", lambda: True)

    async def gemma(owner, prompt, **kw):
        if "music video editor" in prompt:
            return "\n".join(f"SHOT {n}: {'CUTAWAY' if n % 2 else 'SINGER'}" for n in range(12))
        if "SHOT 0" in prompt or "SHOT 1" in prompt:
            return "\n".join(f"SHOT {n}: Waves number {n} against the stone harbour wall." for n in range(20))
        return ("A stone harbour under lanterns.\nSinger: a woman in a grey coat.\nverse: Boats rocking at their moorings.\n"
                "chorus: The harbour mouth opening to the sea.")

    async def draw(tag, prompt, refs, width, height, seed):
        return png, "a painter"

    monkeypatch.setattr(jobs, "gemma_text", gemma)
    monkeypatch.setattr(video, "draw_still", draw)
    run(client, take, "quick", who="cover", look="neon", format="landscape")
    assert not engine.graphs
    state = shots(take, "landscape-full")
    assert state["prepared"] and state["resumable"] and state["quality"] == "standard"
    kept = animation.load_settings(take["id"])
    assert kept["ltx_board"]["place"] == "A stone harbour under lanterns." and kept["ltx_board"]["light"] == "neon"
    assert "verse: Boats rocking at their moorings." in kept["ltx_prompt"] and kept["ltx_quality"] == "standard"
    assert kept["ltx_director_cuts"] and all(k.startswith("s") for k in kept["ltx_director_cuts"])
    scene = next(p for p in state["parts"] if p["still"] and p["camera"] != "singer")
    where = f"/api/takes/{take['id']}/animation/parts/landscape-full/{scene['index']}/picture"
    assert client.get(where).status_code == 200
    run(client, take, "shot", name="landscape-full", index=scene["index"], prompt="A man mending nets", still_only=True)
    state = shots(take, "landscape-full")
    assert state["prepared"] and state["parts"][scene["index"]]["text"] == "A man mending nets" and not engine.graphs
    animation.save_settings(take["id"], {**animation.load_settings(take["id"]), "ltx_quality": "draft"})
    assert shots(take, "landscape-full")["quality"] == "draft"       # chosen in Full control since
    run(client, take, resume=True, format="landscape", quality="standard")       # Guided, whatever is chosen there
    assert animation.load_settings(take["id"])["ltx_quality"] == "draft"
    made = shots(take, "landscape-full")
    assert made["complete"] and made["quality"] == "standard" and not made["can_upgrade"] and len(engine.graphs) == state["total"]


def test_the_story_can_be_read_and_changed_before_its_scenes_are_drawn(client, engine, take, monkeypatch):
    async def gemma(_owner, prompt, **_):
        return "A stone harbour under lanterns.\nverse: Boats rocking at their moorings.\nchorus: The whole quay lit up."

    monkeypatch.setattr(jobs, "gemma_text", gemma)
    monkeypatch.setattr(artwork, "gemma_ready", lambda: True)
    run(client, take, "quick", who="cover", look="neon", format="landscape", stop_at="story")
    kept = animation.load_settings(take["id"])
    assert kept["ltx_look"] == "neon" and "Boats rocking" in kept["ltx_prompt"] and not shots(take, "landscape-full")
    where = f"/api/takes/{take['id']}/animation/settings"
    kept["ltx_board"]["sections"]["verse"]["text"] = "A dog steals the cake"
    saved = client.put(where + "?story=true", json=kept).json()["settings"]
    assert "verse: A dog steals the cake." in saved["ltx_prompt"] and "Boats" not in saved["ltx_prompt"]
    run(client, take, "quick", who="cover", look="keep", format="landscape")
    drawn = shots(take, "landscape-full")
    assert drawn["prepared"] and not drawn["stale"] and "dog steals" in animation.load_settings(take["id"])["ltx_prompt"]
    saved["ltx_board"]["place"] = "A village hall"
    assert client.put(where + "?story=true", json=saved).json()["stale"]["landscape-full"]["new_story"]
    assert shots(take, "landscape-full")["stale"] and shots(take, "landscape-full")["new_story"]
    by_hand = {**saved, "ltx_hand": True, "ltx_prompt": "Mine."}
    assert client.put(where + "?story=true", json=by_hand).json()["settings"]["ltx_prompt"] == "Mine."


def test_a_storys_people_are_drawn_once_and_every_scene_with_them_from_that(client, engine, take, monkeypatch):
    png, asked = artwork.png_bytes(np.zeros((16, 16, 4), dtype=np.uint8)), []

    async def gemma(_owner, prompt, **_):
        if "SHOT 0" in prompt or "SHOT 1" in prompt:
            return "\n".join(f"SHOT {n}: " + ("Medium shot of the man in a green cardigan at a stove." if n % 2 else
                                              "Close-up of a kettle, steam rising, a slow pull back.") for n in range(40))
        return ("A small kitchen.\nSinger: none\nPeople: the woman in a yellow coat; the man in a green cardigan.\n"
                "verse: The man cooks.\nchorus: The woman laughs.")

    async def draw(tag, prompt, refs, width, height, seed):
        asked.append((tag.split("-")[0], prompt, refs))
        return png, "a painter"

    monkeypatch.setattr(jobs, "gemma_text", gemma)
    monkeypatch.setattr(artwork, "gemma_ready", lambda: True)
    monkeypatch.setattr(artwork, "flux2_ref_ready", lambda: True)
    monkeypatch.setattr(video, "draw_still", draw)
    run(client, take, "quick", who="nobody", look="heartbreak", format="landscape")
    kept = animation.load_settings(take["id"])
    assert kept["ltx_board"]["people"].startswith("the woman in a yellow coat; the man") and "\nPeople: the woman" in kept["ltx_prompt"]
    assert [kind for kind, _, _ in asked].count("people") == 1
    stills = [(prompt, refs) for kind, prompt, refs in asked if kind == "still"]
    assert stills and all(bool(refs) == ("cardigan" in prompt) for prompt, refs in stills)
    assert not any("pull back" in prompt for prompt, _ in stills)


def test_a_story_has_the_singer_in_it_from_their_own_picture(client, engine, take, monkeypatch):
    png, asked, told = artwork.png_bytes(np.full((40, 80, 4), 90, dtype=np.uint8)), [], []
    scenes = ("Close-up of a brass key on a wet step", "Medium shot of the singer winding a clock",
              "Medium shot of the singer and the woman in a yellow coat lifting a lid", "Close-up of a gloved hand on a switch",
              "Medium shot of a packed crowd of guests")

    async def gemma(owner, prompt, **_):
        if prompt == video.LOOK_DRAWN:
            return "PHOTO"
        told.append(prompt)
        if "SHOT" in prompt:
            wanted = [int(n) for n in re.findall(r"^- SHOT (\d+)", prompt, re.M)]
            return "\n".join(f"SHOT {n}: {scenes[n % 5 if len(told) < 4 else 0]}" for n in wanted)
        return ("A lock keeper's cottage, blue and brown.\nSinger: a man in a grey coat.\nPeople: the woman in a yellow coat.\n"
                "verse: The singer finds a key.\nchorus: The lock opens.")

    async def draw(tag, prompt, refs, width, height, seed):
        asked.append((tag.split("-")[0], prompt, refs))
        return png, "a painter"

    monkeypatch.setattr(jobs, "gemma_text", gemma)
    monkeypatch.setattr(artwork, "gemma_ready", lambda: True)
    monkeypatch.setattr(artwork, "flux2_ref_ready", lambda: True)
    monkeypatch.setattr(video, "draw_still", draw)
    run(client, take, "quick", who="cover", look="story", format="landscape")
    assert "always called 'the singer'" in told[0] and told[0].count("\n- ") >= 3
    plan = [p for p in animation.load_parts_plan(take["id"], "landscape-full")["parts"] if p["camera"] != "singer"]
    assert plan[0]["picture"].startswith("part:")        # the first scene is the story's, not the cover
    for p in plan:
        assert "singer" not in p["prompt"] and "crowd" not in p["prompt"]
        assert ("They are busy" in p["prompt"]) == ("the singer" in p["shot_text"])
        assert ("There are no people" in p["prompt"]) == ("key" in p["shot_text"])
    stills = [(prompt, refs) for kind, prompt, refs in asked if kind == "still"]
    assert stills and all(len(refs) == ("clock" in prompt) + 2 * ("lid" in prompt) for prompt, refs in stills)


@pytest.mark.parametrize("look, place, style", [
    ("animation", "A lock keeper's cottage, drawn as a loose comic strip with rough lines", "drawn as a loose comic strip with rough lines"),
    ("anime", "A lock keeper's cottage", "anime"), ("tiny", "A town of tin", "miniature set"), ("mystery", "A cottage at night", "Black-and-white"),
    ("seventies", "A roller rink", "197")])
def test_a_look_is_in_every_picture_of_its_video(client, engine, take, monkeypatch, look, place, style):
    red = np.zeros((40, 80, 4), dtype=np.uint8)
    red[..., 0], red[..., 3] = 220, 255
    asked, told = [], []
    people = "the wooden fox in a red scarf; the tin owl in a blue hat" if look == "tiny" else "the woman in a yellow coat"

    async def gemma(owner, prompt, **_):
        if prompt == video.LOOK_DRAWN:
            return "PHOTO"
        told.append(prompt)
        if "SHOT" in prompt:
            who = "the wooden fox in a red scarf" if look == "tiny" else "the singer"
            thing = "hand-drawn clock" if "Art styles" in told[0] else "clock"      # the words of one scene do not undo the look
            return "\n".join(f"SHOT {n}: Medium shot of {who} winding a {thing}" for n in re.findall(r"^- SHOT (\d+)", prompt, re.M))
        return f"{place}.\nSinger: a man in a grey coat.\nPeople: {people}.\nverse: A key is found.\nchorus: The lock opens."

    async def draw(tag, prompt, refs, width, height, seed):
        asked.append((tag.split("-")[0], prompt, refs))
        return artwork.png_bytes(red), "a painter"

    monkeypatch.setattr(jobs, "gemma_text", gemma)
    monkeypatch.setattr(artwork, "gemma_ready", lambda: True)
    monkeypatch.setattr(artwork, "flux2_ref_ready", lambda: True)
    monkeypatch.setattr(video, "draw_still", draw)
    sent, upload = [], jobs._upload
    monkeypatch.setattr(jobs, "_upload", lambda path, name, *a, **k: sent.append((path, name)) or upload(path, name, *a, **k))
    run(client, take, "quick", who="cover", look=look, format="landscape")
    # a decade dresses the singer: every scene is drawn from how they look there, and no words give them their own clothes back
    settings = animation.load_settings(take["id"])
    worn = treatments.wear(look, video._world(take["id"], settings)["place"], "a man")
    assert bool(worn) == (look == "seventies") == ("a grey coat" not in settings["ltx_prompt"])
    assert all((f"dressed in {worn}" if worn else "clothes and accessories") in p for kind, p, _ in asked if kind == "ang")
    if worn:
        assert {p for p, name in sent if "-star" in name} == {animation.singer_angle_pictures(take["id"], settings)[0]} != {animation.singer_picture(take["id"], settings)}
    assert ("Art styles" in told[0]) == bool(treatments.TREATMENTS[look].get("styles"))
    stills = [(prompt, refs) for kind, prompt, refs in asked if kind == "still"]
    assert stills and all(style in prompt and len(refs) == 1 for prompt, refs in stills)
    styles = {treatments.drawn_as(prompt) for _, prompt, _ in asked}
    assert len(styles) == 1
    singer = [prompt for kind, prompt, _ in asked if kind == "ang"]
    assert singer and all(("redrawn in that style" in p) == bool(treatments.TREATMENTS[look].get("styles")) for p in singer)
    shot = next(animation.parts_dir(take["id"], "landscape-full").glob("p*-kf.png"))
    r, g, b = (int(x) for x in artwork.decode(shot.read_bytes())[5, 5, :3])
    assert (abs(r - g) < 3 and abs(g - b) < 3) == (look == "mystery")


def test_notes_for_the_band_are_not_sung():
    assert voices.spoken("(Soft filtered chords, tape hiss) (Whisper: Fall) into me") == "(Fall) into me"
    assert voices.spoken("Hold on (my heart skips a beat)") == "Hold on (my heart skips a beat)"
    assert '"(Fall) into me"' in animation.singer_prompt("(Tape hiss) (Whisper: Fall) into me", "")


def test_no_look_tells_every_song_the_same_story():
    for look, made in animation.LOOKS.items():
        name = made.get("ltx_treatment")
        few = [tuple(treatments.plots(name) if name else treatments.ways(look, "threads")) for _ in range(12)]
        assert len(set(few)) > 6 and all(len(set(x)) == 3 for x in few), look
        wanted = [(i, ("intro", "verse 1", "chorus 1", "verse 2", "bridge", "outro")[i // 3]) for i in range(18)]
        dealt = [tuple(treatments.kinds(name or "", wanted, seed).values()) for seed in range(6)]
        assert len(set(dealt)) == 6 and all(len(set(d)) > 6 and all(a != b for a, b in zip(d, d[1:])) for d in dealt), look


def test_every_way_of_filming_a_concert_is_a_whole_film_of_its_own():
    films = treatments.TREATMENTS["live"]["films"]
    wanted = [(i, ("intro", "chorus", "verse", "chorus", "bridge", "outro")[i // 3]) for i in range(18)]
    seen = {}
    for film, way in films.items():
        for part in "ivcbo":
            assert sum(part in parts for parts, _ in way["kinds"]) >= (5 if part == "c" else 3), (film, part)
        assert set(way["moves"]) == {"fast", "held", "quiet"} and all(way["moves"].values()), film
        for _, what in way["kinds"]:
            assert treatments.drawable(what) and what not in seen, (film, what)
            assert not treatments.UNLIT_RE.search(what) or "main person" not in what and "the singer" not in what, (film, what)
            seen[what] = film
        dealt = treatments.kinds("live", wanted, 1, stars=True, film=film)
        assert len(dealt) == 18 and {seen[k] for k in dealt.values()} == {film}
        assert treatments.move("live", 0, True, "fast", film) == way["moves"]["fast"][0]
    assert treatments.kinds("live", wanted, 1, stars=True, film="") == treatments.kinds("live", wanted, 1, stars=True)


def test_a_new_story_is_filmed_unlike_the_last_ones():
    ways = list(treatments.TREATMENTS["live"]["films"])
    recent: list[str] = []
    for _ in range(40):
        recent.insert(0, treatments.next_film("live", recent))
        assert recent[0] in ways and recent[0] not in recent[1:len(ways) - 2]
    assert treatments.next_film("love", []) == treatments.next_film("", []) == ""
    assert animation.clean_settings({"ltx_treatment": "love", "ltx_film": ways[0]})["ltx_film"] == ""
    assert animation.clean_settings({"ltx_treatment": "live", "ltx_film": "nonsense"})["ltx_film"] == ""
    before = {k: v for k, v in animation.clean_settings({"ltx_treatment": "live"}).items() if k != "ltx_film"}
    assert animation._made_from(before) == animation._made_from(animation.clean_settings(before)), "a video made before this is not out of date"


def test_a_decade_dresses_the_singer_unless_their_clothes_were_described():
    for said, left in (("a man in a grey coat", "a man"), ("a woman with short hair, brown eyes, wearing a black dress.", "a woman with short hair, brown eyes"),
                       ("a woman with red hair in a ponytail", "a woman with red hair in a ponytail"), ("a man with a top hat", "a man with a top hat"),
                       ("a man with a long beard and a red leather jacket", "a man with a long beard"), ("a tall man with a red cap and a blue denim jacket", "a tall man")):
        assert treatments.undressed(said) == left
        assert bool(treatments.wear("eighties", "A garage", said)) == (left == said), said
    for look in ("sixties", "seventies", "eighties", "nineties", "noughties"):
        for key in ("wear", "look"):        # and not every video in the same things, or filmed the same way
            assert len({treatments.one_of(treatments.TREATMENTS[look][key], p) for p in treatments.TREATMENTS[look]["places"]}) > 2, (look, key)


def test_every_voice_is_separated_for_the_lips_and_a_lead_only_one_is_made_again(client, take, monkeypatch, tmp_path):
    """The lead alone is silent where a chorus is sung in layers."""
    monkeypatch.setattr(stems, "missing_roformer_checkpoints", lambda model: [])
    monkeypatch.setattr(jobs, "_can_separate_on_engine", lambda model: True)
    monkeypatch.setattr(jobs, "_engine_can", lambda what: True)
    made, timed = [], []

    async def separate(staged, dest, model, want, fmt, work_root):
        made.append(model)
        (dest / "v.flac").write_bytes(b"all the voices")
        return {"stems": {"vocals": str(dest / "v.flac")}}

    async def align(path, words):
        timed.append(path.read_bytes())
        if len(timed) > 1:
            raise RuntimeError("no room")
        return {"lines": [{"text": "x", "start": 0, "end": 1}], "engine": "mms_fa"}

    monkeypatch.setattr(jobs, "separate_stems", separate)
    monkeypatch.setattr(jobs, "align_lyrics", align)
    row = dict(take)
    audio, folder = Path(row["audio_path"]), animation.folder(take["id"])
    folder.mkdir(parents=True, exist_ok=True)

    def lead_only():
        (folder / "vocal.flac").write_bytes(b"one voice")
        (folder / "vocal.json").write_text(json.dumps({"stamp": [audio.stat().st_size, audio.stat().st_mtime_ns], "model": "roformer_karaoke"}))

    async def ready():
        job = {"id": "j", "settings": {}}
        vocal = await video.lead_vocal(row, audio, job)
        return vocal.read_bytes(), await video.lyric_sync(row, vocal, job)

    lead_only()
    voices, first = asyncio.run(ready())
    assert voices == b"all the voices" and made == ["bs_roformer"] and timed == [voices] and first["lines"]
    assert asyncio.run(ready())[0] == voices and len(made) == len(timed) == 1       # kept from then on
    lead_only()
    assert asyncio.run(ready())[1]["lines"] == first["lines"] and len(timed) == 2     # failing that, the times it had


def test_a_song_is_measured_in_stretches_of_quiet_busy_and_held(tmp_path):
    rate, rng = 16000, np.random.default_rng(3)
    t = np.arange(16 * rate) / rate
    chord = 0.4 * np.sin(2 * np.pi * 220 * t) + 0.3 * np.sin(2 * np.pi * 330 * t)
    hits = np.repeat(np.exp(-np.linspace(0, 9, rate // 6)).reshape(1, -1), 96, 0).ravel()[:len(t)]
    hits = np.pad(hits, (0, len(t) - len(hits))) * rng.normal(0, 0.8, len(t))
    y = np.concatenate([chord * 0.1, chord + 0.3 * hits, chord, chord * 0.1])
    raw, song = tmp_path / "a.f32", tmp_path / "a.flac"
    raw.write_bytes(np.clip(y, -1, 1).astype("<f4").tobytes())
    subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(rate), "-ac", "1", "-i", str(raw), str(song)], check=True)
    got = dynamics.measured(tmp_path / "kept.json", song)
    parts = dynamics.stretches(got, [2.0 * k for k in range(1, 32)])
    assert [p["drive"] for p in parts] == ["quiet", "fast", "held", "quiet"]
    assert all(abs(p["at"] - k * 16) <= 2 for k, p in enumerate(parts)) and parts[-1]["until"] == pytest.approx(64, abs=0.2)
    assert dynamics.load(tmp_path / "kept.json", song) == got
    song.write_bytes(song.read_bytes() + b"0")
    assert dynamics.load(tmp_path / "kept.json", song) is None        # another recording under the same name


def live_plan(take, **change):
    lines = [{"text": f"line {n}", "start": 4.0 * n + 0.3, "end": 4.0 * n + 3.7} for n in range(30)]
    sections = [{"name": n, "start": s} for n, s in (("verse 1", 0.0), ("chorus 1", 40.0), ("bridge 1", 80.0), ("chorus 2", 100.0))]
    drives = [{"at": a, "until": b, "drive": d} for a, b, d in ((0, 24, "quiet"), (24, 80, "fast"), (80, 100, "held"), (100, 144, "fast"))]
    chosen = animation.clean_settings({**animation.LOOKS["live"], "ltx_board": animation.LOOKS["live"]["board"], "ltx_singer": "u:" + "a" * 16,
                                       "ltx_singer_angles": ["u:" + c * 16 for c in "bcd"], **change})
    beats = {"downbeats": [2.0 * k for k in range(73)], "beats": [0.5 * k for k in range(289)]}
    return animation.ltx_plan(take["id"], chosen, sections, 0.0, 144.0, lines, beats=beats, drives=drives)


def test_live_follows_the_music(client, take):
    plan = live_plan(take)
    sung = [p for p in plan if p["sung"]]
    length = lambda parts: sum(p["until"] - p["at"] for p in parts)
    share = length([p for p in sung if p["camera"] == "singer"]) / length(sung)
    assert 0.65 <= share <= 0.9
    assert all(p["camera"] == "singer" and "almost still" in p["prompt"] or "barely swaying" in p["prompt"] for p in sung if p["drive"] == "quiet")
    mean = {d: np.mean([p["until"] - p["at"] for p in sung if p["drive"] == d]) for d in ("quiet", "held", "fast")}
    assert mean["quiet"] > mean["fast"] and mean["held"] > mean["fast"] and mean["fast"] < 7.1
    assert any(abs(p["at"] - 24.0) < 0.3 for p in plan)          # the lift is a cut, though no section changes there
    assert not any(a["camera"] == b["camera"] == "away" for a, b in zip(sung, sung[1:]))
    assert max(p["until"] - p["at"] for p in plan if not p["sung"]) <= 5.6
    assert all(p["camera"] == "singer" for p in live_plan(take, ltx_cutaways="none") if p["sung"])


def test_mixed_cuts_but_for_the_way_into_a_section(client, take):
    plan = live_plan(take)
    ways = [(p["section_cue"] != before["section_cue"], p["transition"]) for before, p in zip(plan, plan[1:])]
    into = [w for changes, w in ways if changes]
    assert len(into) == 3 and "cut" not in into and all(a != b for a, b in zip(into, into[1:]))
    assert {w for changes, w in ways if not changes} == {"cut"}
    assert into == [p["transition"] for p in live_plan(take) if p["transition"] != "cut"]        # the same each time it is planned
    assert {p["transition"] for p in live_plan(take, ltx_transition="hblur")[1:] if p["new"]} == {"hblur"}
    assert round((plan[-1]["until"]) * 24) == pytest.approx(sum(p["frames"] - p["overlap"] for p in plan), abs=8)


@pytest.mark.parametrize("staged", ["yes", "no"])
def test_a_singer_already_on_a_stage_stays_on_it(client, engine, take, monkeypatch, staged):
    asked, told = [], []

    async def gemma(owner, prompt, **_):
        if prompt == video.LOOK_DRAWN:
            return "PHOTO"
        told.append(prompt)
        if "SHOT" in prompt:
            return "\n".join(f"SHOT {n}: Close-up of a cymbal shaking" for n in re.findall(r"^- SHOT (\d+)", prompt, re.M))
        return f"A brick stage in amber light.\nSinger: a man in a grey coat.\nOn stage: {staged}\nPeople: none.\nverse: It starts.\nchorus: It grows."

    async def draw(tag, prompt, refs, width, height, seed):
        asked.append((tag.split("-")[0], prompt))
        return artwork.png_bytes(np.full((16, 16, 4), 200, dtype=np.uint8)), "a painter"

    monkeypatch.setattr(jobs, "gemma_text", gemma)
    monkeypatch.setattr(artwork, "gemma_ready", lambda: True)
    monkeypatch.setattr(artwork, "flux2_ref_ready", lambda: True)
    monkeypatch.setattr(video, "draw_still", draw)
    run(client, take, "quick", who="cover", look="live", format="landscape")
    kept = animation.load_settings(take["id"])
    assert kept["ltx_on_stage"] == ("cover" if staged == "yes" else "") and "On stage" not in kept["ltx_prompt"]
    angles = [p for kind, p in asked if kind == "ang"]
    assert len(angles) == 3 and all(p.startswith("Reframe the exact same scene") == (staged == "yes") for p in angles)
    assert animation.placed_singer(kept) == (staged == "no")
    assert not any("PICTURE THESE WORDS:" in p for p in told) and "The music is" in told[-1] and "the music is" in told[0]
    assert (animation.folder(take["id"]) / "dynamics.json").is_file()


@pytest.mark.parametrize("look, staged, drawn", [("cover", "no", False), ("live", "yes", False), ("live", "no", True)])
@pytest.mark.parametrize("picked_in", ["ltx_singer_photos", "ltx_singer_angles"])
def test_every_picture_picked_of_the_singer_is_used(client, engine, take, monkeypatch, look, staged, drawn, picked_in):
    asked = []

    async def gemma(owner, prompt, **_):
        if "SHOT" in prompt:
            return "\n".join(f"SHOT {n}: Close-up of a rope" for n in re.findall(r"^- SHOT (\d+)", prompt, re.M))
        return f"A brick hall in amber light.\nSinger: a woman in a blue coat.\nOn stage: {staged}\nPeople: none.\nverse: It starts.\nchorus: It grows."

    async def draw(tag, prompt, refs, width, height, seed):
        if tag.startswith("ang"):
            asked.append((prompt, len(refs)))
        return artwork.png_bytes(np.full((16, 16, 4), 200 - len(asked), dtype=np.uint8)), "a painter"

    monkeypatch.setattr(jobs, "gemma_text", gemma)
    monkeypatch.setattr(artwork, "gemma_ready", lambda: True)
    monkeypatch.setattr(artwork, "flux2_ref_ready", lambda: True)
    monkeypatch.setattr(video, "draw_still", draw)
    front, left, right = ("u:" + artwork.add_to_pool(artwork.png_bytes(np.full((24, 24, 4), shade, dtype=np.uint8)), name=f"{shade}.png",
                                                     take_id=take["id"], kind="portrait") for shade in (40, 80, 120))
    animation.save_settings(take["id"], {**animation.DEFAULTS, "ltx_singer": front, picked_in: [left, right]})
    run(client, take, "quick", who="picture", singer=front, look=look, format="landscape")
    kept = animation.load_settings(take["id"])
    assert kept["ltx_singer"] == front and kept["ltx_singer_photos"] == [left, right]
    if drawn:
        assert [n for _, n in asked] == [3, 3, 3] and all(p.startswith("The 3 reference images all show one") for p, _ in asked)
        assert len(kept["ltx_singer_angles"]) == 3 and not {left, right} & set(kept["ltx_singer_angles"]) and animation.placed_singer(kept)
    else:
        assert not asked and kept["ltx_singer_angles"] == [left, right]
        assert len(animation.singer_angle_pictures(take["id"], kept)) == 3
    # the same story again draws nothing again; another singer does not have this one's pictures
    before = len(asked)
    run(client, take, "quick", who="picture", singer=front, look="keep", format="landscape")
    assert len(asked) == before
    run(client, take, "quick", who="picture", singer=left, look="cover", format="landscape")
    assert animation.load_settings(take["id"])["ltx_singer_photos"] == []


@pytest.mark.parametrize("main", ["near front", "far front"])
def test_the_singer_is_sung_from_pictures_that_show_their_face(client, engine, take, monkeypatch, main):
    drawn = []

    def pick(shade):
        return "u:" + artwork.add_to_pool(artwork.png_bytes(np.full((24, 24, 4), shade, dtype=np.uint8)), take_id=take["id"], kind="portrait")

    first, far, side = pick(40), pick(80), pick(120)
    looks = {first: main, far: "far side", side: "near side"}

    async def gemma(owner, prompt, image=None, **_):
        if "Answer with that one word" in prompt:
            how = next(v for k, v in looks.items() if artwork.pool_path(k[2:]) == image)
            return ("Feet" if "far" in how else "WAIST") if "lowest part" in prompt else how.split()[1].upper()
        shots = [int(n) for n in re.findall(r"^- SHOT (\d+)", prompt, re.M)]
        if shots:
            return "\n".join(f"SHOT {n}: A lamp turning slowly in the haze" for n in shots)
        return "A brick hall in amber light.\nSinger: a woman in a blue coat.\nOn stage: yes\nPeople: none.\nverse: It starts.\nchorus: It grows."

    async def draw(tag, prompt, refs, width, height, seed):
        if tag.startswith("ang-"):
            drawn.append((prompt, len(refs)))
        return artwork.png_bytes(np.full((16, 16, 4), 200 + len(drawn), dtype=np.uint8)), "a painter"

    monkeypatch.setattr(jobs, "gemma_text", gemma)
    monkeypatch.setattr(artwork, "gemma_ready", lambda: True)
    monkeypatch.setattr(artwork, "flux2_ref_ready", lambda: True)
    monkeypatch.setattr(video, "draw_still", draw)
    animation.save_settings(take["id"], {**animation.DEFAULTS, "ltx_singer": first, "ltx_singer_photos": [far, side], "ltx_singer_angles": [far, side]})
    run(client, take, "quick", who="picture", singer=first, look="live", format="landscape")
    kept = animation.load_settings(take["id"])
    refs, views = animation.singer_refs(kept), kept["ltx_singer_views"]
    assert far not in refs and side not in refs and (first in refs) == (main == "near front")
    assert len(refs) == 2 and {views[r] for r in refs} == {"front"}, "one straight on and one turned a little"
    assert len(drawn) == (1 if main == "near front" else 2) and all(p.startswith("The 3 reference images") and n == 3 for p, n in drawn)
    assert kept["ltx_singer_photos"] == [far, side], "the ones picked are still picked"
    plan = json.loads(next((animation.folder(take["id"]) / "parts").glob("*/plan.json")).read_text())["parts"]
    quiet = [p["singer_angle_idx"] % len(refs) for p in plan if p["camera"] == "singer" and p["new"] and p["drive"] == "quiet"]
    assert len(quiet) < 2 or len(set(quiet)) > 1, "the quiet has more than one picture to start from"
    drawn.clear()
    run(client, take, "quick", who="picture", singer=first, look="live", format="landscape")
    assert not drawn and animation.singer_refs(animation.load_settings(take["id"])) == refs, "the same pictures are not drawn from twice"
    # and one picked by itself is looked at as well
    animation.save_settings(take["id"], {**animation.DEFAULTS, "ltx_singer": first, "ltx_on_stage": first})
    run(client, take, "quick", who="picture", singer=first, look="live", format="landscape")
    kept = animation.load_settings(take["id"])
    assert len(kept["ltx_singer_angles"]) == 3 and (first in animation.singer_refs(kept)) == (main == "near front")


def test_ten_pictures_of_the_singer_are_kept_and_drawn_from_in_turn(client, engine, take, monkeypatch):
    seen = []

    async def draw(tag, prompt, refs, width, height, seed):
        seen.append([Path(r).name for r in refs])
        return artwork.png_bytes(np.full((16, 16, 4), 200 + len(seen), dtype=np.uint8)), "a painter"

    monkeypatch.setattr(artwork, "flux2_ref_ready", lambda: True)
    monkeypatch.setattr(video, "draw_still", draw)
    first, *others = ("u:" + artwork.add_to_pool(artwork.png_bytes(np.full((24, 24, 4), 20 * n, dtype=np.uint8)), name=f"{n}.png",
                                                 take_id=take["id"], kind="upload") for n in range(1, 12))
    kept = animation.save_settings(take["id"], {**animation.DEFAULTS, "ltx_treatment": "live", "ltx_singer": first,
                                                "ltx_singer_photos": others, "ltx_singer_angles": others})
    assert kept["ltx_singer_photos"] == others[:9] and client.get(f"/api/takes/{take['id']}/animation").json()["max_photos"] == 9
    assert kept["ltx_singer_angles"][:9] == others[:9], "with room for the ones drawn from them"
    run(client, take, "singer-angles")
    assert len(seen) == 3 and len({refs[0] for refs in seen}) == 1 and all(len(refs) == 3 for refs in seen), "the main one every time"
    assert len({r for refs in seen for r in refs}) == 7, "each drawing goes by two more of them"


def test_a_song_whose_words_are_not_timed_yet_is_no_instrumental(client, take):
    """No score, and not listened to yet: what is known is that it has words."""
    db.execute("UPDATE takes SET abc = '' WHERE id = ?", (take["id"],))
    for path in Path(take["audio_path"]).parent.glob("*sync*"):
        path.unlink()
    row = db.one("SELECT * FROM takes WHERE id = ?", (take["id"],))
    assert not video.song_of(row).lines and client.get(f"/api/takes/{take['id']}/animation").json()["has_words"]
    said = video.with_story_text(row, {**animation.DEFAULTS, "ltx_board": {"perf": "still", "place": "A quay"}})["ltx_prompt"]
    assert "Performance: still" in said


def test_a_singer_who_is_a_dark_shape_is_seen_from_behind():
    for said, now in (
            ("Medium shot of the singer, a dark shape, standing still.", "Medium shot of the singer, seen from behind, a dark shape, standing still."),
            ("Medium shot of the singer as a dark shape against one light.", "Medium shot of the singer, seen from behind, as a dark shape against one light."),
            ("Medium shot from behind of the singer, a dark shape.", None), ("The singer sings, dark shapes of the band behind.", None),
            ("Wide shot from the back of the hall, the crowd as dark silhouettes.", None)):
        assert treatments.turned_away(said) == (now or said)


def test_a_crowd_of_dark_shapes_is_not_told_of_skin_and_scenes_have_every_picture_of_the_singer(client, engine, take, monkeypatch):
    asked, prompts = {}, []

    async def gemma(owner, prompt, **_):
        prompts.append(prompt)
        shots = [int(n) for n in re.findall(r"^- SHOT (\d+)", prompt, re.M)]
        if shots:
            return "\n".join(f"SHOT {n}: " + ("Wide shot of the hall, the crowd as dark silhouettes against the stage" if k % 2 else
                                              "Low shot of the singer on the move, hard light on the floor") for k, n in enumerate(shots))
        return "A brick hall in amber light.\nSinger: a woman in a blue coat.\nOn stage: yes\nPeople: none.\nverse: It starts.\nchorus: It grows."

    async def draw(tag, prompt, refs, width, height, seed):
        asked[tag] = (prompt, len(refs))
        return artwork.png_bytes(np.full((16, 16, 4), 200, dtype=np.uint8)), "a painter"

    monkeypatch.setattr(jobs, "gemma_text", gemma)
    monkeypatch.setattr(artwork, "gemma_ready", lambda: True)
    monkeypatch.setattr(artwork, "flux2_ref_ready", lambda: True)
    monkeypatch.setattr(video, "draw_still", draw)
    front, side = ("u:" + artwork.add_to_pool(artwork.png_bytes(np.full((24, 24, 4), shade, dtype=np.uint8)), take_id=take["id"], kind="portrait")
                   for shade in (40, 80))
    animation.save_settings(take["id"], {**animation.DEFAULTS, "ltx_singer": front, "ltx_singer_photos": [side], "ltx_singer_angles": [side]})
    run(client, take, "quick", who="picture", singer=front, look="live", format="landscape")
    film = animation.load_settings(take["id"])["ltx_film"]
    assert film and animation.films_used(take["id"], "live") == [film]
    given = [p for p in prompts if re.search(r"^- SHOT \d+", p, re.M)]
    assert given and any(what in given[0] for _, what in treatments.filmed("live", film)["kinds"])
    crowds = [(p, n) for p, n in asked.values() if "silhouettes" in p]
    singers = [(p, n) for p, n in asked.values() if "on the move" in p]
    assert crowds and all("pores" not in p and n == 0 for p, n in crowds)
    assert singers and all("pores" in p and n == 2 and p.startswith("The 2 reference images") for p, n in singers)


def test_a_singer_made_up_for_an_empty_cover_has_the_voice_that_is_heard(client, engine, take, monkeypatch):
    asked, drawn = [], []

    async def gemma(owner, prompt, **_):
        asked.append(prompt)
        if "SHOT" in prompt:
            return "\n".join(f"SHOT {n}: Close-up of a rope" for n in re.findall(r"^- SHOT (\d+)", prompt, re.M))
        if prompt.startswith("You write prompts for an image model"):
            return "A realistic photograph of a woman with short grey hair in a blue coat."
        return "A pier in grey light.\nSinger: a woman in a blue coat.\nPeople: none.\nverse: It starts.\nchorus: It grows."

    async def draw(ref, words, **_):
        drawn.append(words)
        return artwork.png_bytes(np.full((16, 16, 4), 90, dtype=np.uint8))

    async def still(tag, prompt, refs, width, height, seed):
        return artwork.png_bytes(np.full((16, 16, 4), 200, dtype=np.uint8)), "a painter"

    monkeypatch.setattr(jobs, "gemma_text", gemma)
    monkeypatch.setattr(jobs, "_draw_on_engine", draw)
    monkeypatch.setattr(video, "draw_still", still)
    monkeypatch.setattr(artwork, "gemma_ready", lambda: True)
    monkeypatch.setattr(artwork, "describer", lambda *_: "gemma")
    monkeypatch.setattr(artwork, "resolve_drawer", lambda *_: "local")
    db.execute("UPDATE takes SET style = 'folk, female vocal' WHERE id = ?", (take["id"],))
    artwork.words_path(take["id"]).write_text("A boat on grey sand.")
    run(client, take, "quick", who="cover", look="story", format="landscape")
    kept = animation.load_settings(take["id"])
    assert kept["ltx_singer"].startswith("u:") and "woman" in drawn[0] and "a woman who sings" in asked[0]
    # somebody on the cover, or a voice nobody named, is left as it was
    for words, style in (("A man on a pier.", "folk, female vocal"), ("A boat on grey sand.", "folk")):
        artwork.words_path(take["id"]).write_text(words)
        db.execute("UPDATE takes SET style = ? WHERE id = ?", (style, take["id"]))
        run(client, take, "quick", who="cover", look="story", format="landscape")
        assert len(drawn) == 1 and animation.load_settings(take["id"])["ltx_singer"] == "", words
    # nothing here draws: the page does not offer it, and the story alone says who sings
    monkeypatch.setattr(artwork, "resolve_drawer", lambda *_: None)
    artwork.words_path(take["id"]).write_text("A boat on grey sand.")
    db.execute("UPDATE takes SET style = 'folk, female vocal' WHERE id = ?", (take["id"],))
    assert client.get(f"/api/takes/{take['id']}/animation").json()["can_draw_portrait"] is False
    assert client.post(f"/api/takes/{take['id']}/animation/quick", json={"who": "draw", "describe": "a woman", "look": "story"}).status_code == 400
    asked.clear()
    run(client, take, "quick", who="cover", look="story", format="landscape")
    assert len(drawn) == 1 and "a woman, grown up" in asked[0]


def test_the_story_is_told_the_voice_of_a_singer_with_no_picture():
    sections = [{"cue": "verse", "start": 0.0, "end": 9.0, "part": "verse"}]
    look = treatments.get("story")
    ask = lambda **kw: llm.treatment_story_request(look, ["A plot."], "Lantern", "words", [{**sections[0], "part": treatments.part_of("verse")}], stars=True, **kw)      # noqa: E731
    assert "a woman, grown up" in ask(voice="female") and "a man, grown up" in ask(voice="male") and "Singer: none" in ask()
    assert "grown up, and their" not in ask(voice="female", picture="the singer") and "grown up, and their" not in ask(voice="female", looks="a tall man")


def test_two_peoples_hands_close_up_are_not_filmed():
    people = treatments.main_people("the woman in a yellow coat; the man in a green cardigan")
    for text, good in (("Close-up on their joined hands on a cushion", False), ("Medium shot of their joined hands", True),
                       ("Close-up of the man's hand on a cup", True), ("Close-up of the woman's fingers on the man's sleeve", False)):
        assert treatments.handled_alone(text, people) is good, text


def test_the_short_way_without_an_llm_or_a_singer(client, engine, take):
    run(client, take, "quick", who="nobody", look="dreamy", format="square")
    state = shots(take)
    assert state["prepared"] and all(p["camera"] != "singer" for p in state["parts"])
    assert any("No story was written" in n for n in state["notices"])
    for bad in ({"look": "none such"}, {"who": "draw"}, {"who": "someone"}):
        assert client.post(f"/api/takes/{take['id']}/animation/quick", json=bad).status_code in (400, 422)


def test_a_video_jobs_own_drawing_is_part_of_it(monkeypatch):
    """A story or a picture asked for on the way: Stop reaches it, and a song that comes in does not push it aside."""
    seen = []

    async def submit(graph):
        return "p1"

    async def wait(kind, ref_id, prompt_id):
        seen.append((kind, ref_id))
        return "done", {"status": {"status_str": "success"}}

    monkeypatch.setattr(jobs.ENGINE, "submit", submit)
    monkeypatch.setattr(jobs, "_wait_for", wait)

    async def go():
        await jobs._run_graph("art", "take", {})
        held = jobs.LANE_JOB.set("video")
        try:
            await jobs._run_graph("art", "take", {})
            jobs.CANCELLED.add("video")
            with pytest.raises(RuntimeError, match="cancelled"):
                await jobs._run_graph("art", "take", {})
            assert "video" in jobs.CANCELLED        # the job's own end clears it, not one of its steps
        finally:
            jobs.LANE_JOB.reset(held)
            jobs.CANCELLED.discard("video")

    asyncio.run(go())
    assert seen == [("art", "take"), ("animate", "video")]


def test_scene_pictures_are_kept_as_they_are_drawn(client, engine, take, monkeypatch):
    monkeypatch.setattr(artwork, "flux2_ref_ready", lambda: True)
    drawn = []

    async def draw(tag, prompt, refs, width, height, seed):
        if drawn:
            raise RuntimeError("the engine drew no picture")
        drawn.append(prompt)
        return artwork.png_bytes(np.zeros((16, 16, 4), dtype=np.uint8)), "a painter"

    monkeypatch.setattr(video, "draw_still", draw)
    done = run(client, take, "keyframes", expect="failed",
               sections=[{"cue": "verse 1", "text": "Boats"}, {"cue": "chorus 1", "text": "The sea"}])
    assert list(done["so_far"]["section_pics"]) == ["verse 1"]
    assert list(animation.load_settings(take["id"])["ltx_section_pics"]) == ["verse 1"]
    told = client.get(f"/api/animation/jobs/{done['id']}").json()["job"]
    assert told["state"] == "failed" and "work" not in told
    assert client.get("/api/animation/jobs/none").status_code == 404


def test_the_boards_text_reads_back_as_the_same_choices():
    board = animation.clean_board({"perf": "sway", "expr": "tender", "frame": "close", "who": "people", "place": "A pier.",
                                   "light": "dusk", "weather": ["rain", "breeze"], "mood": ["dreamy"], "looks": "a tall man",
                                   "sections": {"verse 1": {"text": "Gulls.", "new": True}}})
    text = animation.board_text(board, ["verse 1", "chorus 1"])
    assert animation.performance_of(text) == ("sway", "tender", "close")
    assert animation.story_shots_of(text) == "people" and animation.singer_of(text) == "a tall man"
    base, cues = animation.parse_cues(text, [{"name": "verse 1", "start": 3.0}])
    assert base.startswith("A pier, at dusk, with a gentle breeze and rain falling.") and cues[0]["new"] and cues[0]["text"] == "Gulls."


def test_two_whole_videos_can_be_swapped_and_each_keeps_its_own_shots(client, engine, take):
    """The video set aside keeps what it says about itself when the next one is written in its place."""
    run(client, take, settings=settings())
    first = animation.film_of(take["id"], "square-full")
    run(client, take, settings=settings())
    second = animation.film_of(take["id"], "square-full")
    kept = client.get(f"/api/takes/{take['id']}/animation").json()["versions"]["square-full"]
    assert first != second and [v["current"] for v in kept] == [False]
    back = client.post(f"/api/takes/{take['id']}/animation/versions/square-full/{kept[0]['id']}/restore").json()
    assert animation.film_of(take["id"], "square-full") == first and back["parts"]["square-full"]["complete"]
    assert [v["current"] for v in back["versions"]["square-full"]] == [False]


def test_a_picture_another_take_uses_is_deleted_only_when_that_is_meant(client, take):
    other = make_take(title="Second song")
    pid = artwork.add_to_pool(artwork.png_bytes(np.full((32, 32, 4), 120, dtype=np.uint8)), name="singer", take_id=other["id"], kind="portrait")
    animation.save_settings(other["id"], {**animation.DEFAULTS, "ltx_singer": f"u:{pid}"})
    assert next(u for u in artwork.list_pool() if u["id"] == pid)["used_by"] == [other["id"]]
    assert client.delete(f"/api/art/uploads/{pid}", params={"take_id": take["id"]}).status_code == 409
    assert client.delete(f"/api/art/uploads/{pid}", params={"take_id": take["id"], "force": True}).status_code == 200


def test_words_for_a_singers_shot_reach_the_ones_that_carry_on_from_it(client, engine, take):
    run(client, take, settings=settings(ltx_cutaways="none"))
    load = lambda: animation.load_parts_plan(take["id"], "square-full")["parts"]      # noqa: E731
    plan = load()
    head = next(i for i in range(len(plan) - 1) if plan[i]["new"] and not plan[i + 1]["new"])
    after = animation.linked_after(plan, head)[0]
    line, next_line = plan[head]["sung"].rstrip(",;:"), plan[after]["sung"].rstrip(",;:")

    def change(index, text):
        run(client, take, "shots", name="square-full", changes=[{"index": index, "prompt": text}])
        return load()

    # the whole description with a sign put in it, as the editor sends it, and then with another
    for sign in ('A neon sign behind says "HARBOUR".', 'A neon sign behind says "LIGHTS".'):
        now = change(head, plan[head]["prompt"].replace("The expression", sign + " The expression"))
        assert sign in now[head]["prompt"] and line in now[head]["prompt"]
        assert sign in now[after]["prompt"] and next_line in now[after]["prompt"] and line not in now[after]["prompt"]
    # a few words of the person's own
    was, now = now, change(head, "She turns to the window")
    assert "turns to the window" in now[after]["prompt"] and next_line in now[after]["prompt"]
    # going back brings back the words of both
    run(client, take, "shot", name="square-full", index=head, restore=now[head]["attempts"][-1]["n"])
    assert [load()[i]["prompt"] for i in (head, after)] == [was[i]["prompt"] for i in (head, after)]
    # and the shot after keeps what was written for it
    change(after, "She lifts a lantern")
    now = change(head, "She sits down")
    assert "sits down" in now[head]["prompt"] and "lifts a lantern" in now[after]["prompt"] and "sits" not in now[after]["prompt"]


def test_a_job_says_which_step_of_a_video_it_is_making():
    said = lambda **job: animation.making(job)      # noqa: E731
    assert said(stage="Starting", stop_at="story", quick={"describe": ""}) == "story"
    assert said(stage="Starting", stop_at="story", quick={"describe": "a tall man"}) == "singer"
    assert said(stage="Writing the story", stop_at="story", quick={"describe": "a tall man"}) == "story"
    assert said(stage="Drawing the singer, angle 1 of 3", prepare=True) == "singer"
    assert said(stage="Finding the beats", prepare=True) == "scenes" == said(stage="Drawing scene 2 of 9", prepare=True)
    assert said(stage="Finding the beats") == "video" == said(stage="Making shot 3 of 17") == said(stage=None)
    assert said(stage="Starting", task="drawing the singer") == "singer" and said(stage="Starting", task="writing the story") == "story"


def test_a_few_words_about_a_singer_are_written_out_by_the_llm_set_for_pictures(client, engine, monkeypatch):
    full = 'A 2D cartoon in thick black ink of a lanky guitarist with a cap that says "HARBOUR" on the front, ' + "a green parka, " * 8 + "on a plain wall."
    asked = []

    async def gemma(owner, ask, **_):
        asked.append(("gemma", ask))
        return "**Prompt:** " + full

    async def external(messages, **_):
        asked.append(("external", messages[0]["content"]))
        return "Sorry."

    monkeypatch.setattr(jobs, "gemma_text", gemma)
    monkeypatch.setattr(video.llm, "chat_complete", external)
    monkeypatch.setattr(artwork, "gemma_ready", lambda: True)
    monkeypatch.setattr(artwork, "external_api_configured", lambda: False)
    path, body = "/api/art/uploads/enrich", {"prompt": "a cartoon guitarist, cap says HARBOUR"}

    def enrich(words, there=True):
        monkeypatch.setattr(artwork, "get_setting", lambda key, *_: words if key == "art.words" else "")
        monkeypatch.setattr(artwork, "external_api_configured", lambda: there)
        job = client.post(path, json=body).json()["job"]
        if animation.JOBS[job["id"]]["state"] == "queued":
            asyncio.run(jobs.run_animation(job["id"]))
        return animation.JOBS[job["id"]]

    done = enrich("auto")
    assert done["state"] == "done" and done["result"]["prompt"] == full
    assert [w for w, _ in asked] == ["gemma"] and body["prompt"] in asked[0][1]
    enrich("external", there=False)       # chosen, and not set up
    assert [w for w, _ in asked] == ["gemma", "gemma"]
    monkeypatch.setattr(artwork, "external_api_configured", lambda: True)
    assert video.enricher()["id"] == "external"
    monkeypatch.setattr(video.llm, "_SESSION_LOCAL_ONLY", True)
    assert video.enricher()["id"] == "gemma"
    monkeypatch.setattr(artwork, "get_setting", lambda *_: "take")
    assert video.enricher() is None and client.post(path, json=body).status_code == 400
    assert video.llm.tidy_singer_prompt("Sorry.") == "" and len(video.llm.tidy_singer_prompt("One more word here. " * 200)) <= 1500
    # one that fails gives way to Gemma, in the GPU lane; without Gemma it says so
    llm = video.llm
    monkeypatch.setattr(llm, "_SESSION_LOCAL_ONLY", False)
    monkeypatch.setattr(artwork, "get_setting", lambda key, *_: "external" if key == "art.words" else "")
    asked.clear()

    def failing():
        job = animation.new_job("", preview=False, fmt="square", length="full", clip_seconds=0, start=None, settings={},
                                work=lambda job: video.enrich_singer(job, full, "external"))
        asyncio.run(jobs.run_animation(job["id"]))
        return job

    try:
        job = failing()
        assert job["state"] == "queued" and job["finished"] is None and [w for w, _ in asked] == ["external"]
        assert {"kind": "animate", "id": job["id"]} in list(jobs.QUEUE._queue)
        asyncio.run(jobs.run_animation(job["id"]))
        assert job["state"] == "done" and job["result"] == {"prompt": full, "instead": True} and [w for w, _ in asked] == ["external", "gemma"]
        assert video.enricher()["id"] == "gemma"          # and for the next two minutes, as for the take pictures
        monkeypatch.setattr(artwork, "gemma_ready", lambda: False)
        assert failing()["state"] == "failed"
    finally:
        artwork.reset_external_words_failure()


def test_shots_can_be_given_another_singer(client, engine, take, monkeypatch):
    drawn = []

    async def draw(tag, words, refs, **_):
        drawn.append((words, refs))
        return artwork.png_bytes(np.full((40, 40, 4), 10 + len(drawn), dtype=np.uint8)), "me"

    monkeypatch.setattr(video, "draw_still", draw)
    monkeypatch.setattr(artwork, "flux2_ref_ready", lambda: True)
    first, guest = ("u:" + artwork.add_to_pool(artwork.png_bytes(np.full((40, 40, 4), v, dtype=np.uint8)), "p", kind="portrait")
                    for v in (200, 120))
    run(client, take, settings=settings(ltx_singer=first, ltx_cutaways="none",
                                        ltx_prompt="A harbour at night.\nSinger: a woman with red hair."))
    load = lambda: animation.load_parts_plan(take["id"], "square-full")      # noqa: E731
    plan = load()["parts"]
    folder = animation.parts_dir(take["id"], "square-full")
    head = next(i for i in range(len(plan) - 1) if plan[i]["new"] and not plan[i + 1]["new"])
    linked = animation.linked_after(plan, head)
    assert "red hair" in plan[head]["prompt"]
    # one shot, and those that carry on from it
    run(client, take, "shots", name="square-full", changes=[{"index": head, "singer": guest}])
    now = load()["parts"]
    assert {i for i, p in enumerate(now) if p.get("singer") == guest} == {head, *linked} and shots(take)["behind"]
    assert len(drawn) == 3 and all("A harbour at night" in words and refs for words, refs in drawn)
    assert now[head]["opened"].startswith("cast-") and (folder / now[head]["opened"]).is_file()
    assert all("red hair" not in now[i]["prompt"] and now[i]["sung"] in now[i]["prompt"] for i in (head, *linked))
    assert [now[i]["new"] for i in linked] == [False] * len(linked)
    # made again it keeps them, and nobody is drawn again; back it goes to the first
    run(client, take, "shots", name="square-full", changes=[{"index": head, "prompt": "She turns to the window"}])
    now = load()["parts"][head]
    assert len(drawn) == 3 and now["singer"] == guest and "turns to the window" in now["prompt"] and "red hair" not in now["prompt"]
    for _ in range(2):
        run(client, take, "shot", name="square-full", index=head, restore=load()["parts"][head]["attempts"][0]["n"])
        if not load()["parts"][head].get("singer"):
            break
    assert load()["parts"][head]["prompt"] == plan[head]["prompt"] and "singer" not in load()["parts"][head]
    # one that carried on opens afresh when only it changes; all of them keep carrying on
    run(client, take, "shots", name="square-full", changes=[{"index": linked[0], "singer": guest}])
    now = load()["parts"]
    assert now[linked[0]]["new"] and now[linked[0]]["picture"] == "singer" and "singer" not in now[head]
    news = [p["new"] for p in now]
    run(client, take, "shots", name="square-full", changes=[{"index": i, "singer": guest} for i, p in enumerate(now) if p["camera"] == "singer"])
    now = load()["parts"]
    assert all(p["singer"] == guest for p in now if p["camera"] == "singer") and [p["new"] for p in now] == news and len(drawn) == 3
    # a scene turned to the singer has the one the others have
    run(client, take, "shot", name="square-full", index=head, camera="scene")
    assert "singer" not in load()["parts"][head]
    run(client, take, "shot", name="square-full", index=head, camera="singer")
    assert load()["parts"][head]["singer"] == guest and shots(take)["behind"]
    assert abs(video.frames_in(animation.folder(take["id"]) / "square-full.mp4", 0) - SECONDS * 24) <= 8
    for wrong in ({"singer": "u:gone"}, {"singer": guest, "camera": "scene"}):
        assert client.post(f"/api/takes/{take['id']}/animation/shots",
                           json={"name": "square-full", "changes": [{"index": 0, **wrong}]}).status_code == 400


def test_a_new_singer_that_cannot_be_drawn_changes_nothing(client, engine, take, monkeypatch):
    async def draw(*_, **__):
        raise RuntimeError("engine error: no")

    guest = "u:" + artwork.add_to_pool(artwork.png_bytes(np.full((40, 40, 4), 120, dtype=np.uint8)), "p", kind="portrait")
    run(client, take, settings=settings(ltx_cutaways="none"))
    was, made = animation.load_parts_plan(take["id"], "square-full")["parts"], len(engine.graphs)
    monkeypatch.setattr(video, "draw_still", draw)
    monkeypatch.setattr(artwork, "flux2_ref_ready", lambda: True)
    run(client, take, "shots", expect="failed", name="square-full", changes=[{"index": 0, "singer": guest}])
    assert animation.load_parts_plan(take["id"], "square-full")["parts"] == was and shots(take)["complete"]
    assert len(engine.graphs) == made
    monkeypatch.setattr(artwork, "flux2_ref_ready", lambda: False)      # nothing to draw them with: their picture as it is
    run(client, take, "shots", name="square-full", changes=[{"index": 0, "singer": guest}])
    assert animation.load_parts_plan(take["id"], "square-full")["parts"][0]["opened"].startswith("cast-")


DUET = ("[verse 1]\n[male vocal]\nlanterns glow upon the harbour\ni hear you calling me tonight\n[female vocal]\nrain falls along the empty road\n"
        "[chorus 1]\n[both vocals]\nhold me until the morning\nships are sailing out to sea\n[male vocal]\nstay with me a while")


@pytest.fixture
def duet(take):
    from app import library
    from app.db import execute
    execute("UPDATE takes SET lyrics = ? WHERE id = ?", (DUET, take["id"]))
    forced_align.save_sync(Path(take["audio_path"]), library.sung_words("song", DUET), {"lines": [
        {"text": t, "start": a, "end": b, "section": "verse 1" if n < 3 else "chorus 1", "words": []} for n, (t, a, b) in enumerate(LINES)]})
    return take


def test_who_sings_each_line_is_read_from_the_lyrics():
    lines = [{"text": t, "start": a, "end": b} for t, a, b in LINES]
    assert animation.voices_in(DUET) == ("male", "female")
    assert animation.voices_in(DUET, "soul, female vocal") == ("female", "male")
    assert animation.voices_in(DUET, "male and female duet") == ("male", "female")
    assert animation.voices_in("[female vocal]\none\ntwo") == ("female", "")
    assert animation.voices_in("[male vocal]\none\n[both vocals]\ntwo") == ("male", "female")
    assert animation.voices_in("one\ntwo", "female vocal")[1] == "" and animation.voices_in(None) == ("", "")
    assert [ln["by"] for ln in animation.with_voices(lines, DUET)] == ["lead", "lead", "second", "both", "both", "lead"]
    # one heard a little differently goes with the line before it; a line under no cue is the main singer's
    odd = [{**ln, "text": "reign false" if n == 1 else ln["text"]} for n, ln in enumerate(lines)]
    assert [ln["by"] for ln in animation.with_voices(odd, DUET)][:3] == ["lead", "lead", "second"]
    alone = DUET.replace("[chorus 1]\n[both vocals]", "[chorus 1]")
    assert [ln["by"] for ln in animation.with_voices(lines, alone)][2:5] == ["second", "lead", "lead"]
    assert "by" not in animation.with_voices([{"text": "one", "start": 0, "end": 1}], "one")[0]


def test_two_singers_each_have_their_own_lines(client, engine, duet, monkeypatch):
    drawn = []

    async def draw(tag, words, refs, **_):
        drawn.extend([(words, len(refs))] if "in the reference image, with the same" in words or "second reference image" in words else [])
        return artwork.png_bytes(np.full((40, 40, 4), 10 + len(drawn), dtype=np.uint8)), "me"

    monkeypatch.setattr(video, "draw_still", draw)
    monkeypatch.setattr(artwork, "flux2_ref_ready", lambda: True)
    man, woman = ("u:" + artwork.add_to_pool(artwork.png_bytes(np.full((40, 40, 4), v, dtype=np.uint8)), "p", kind="portrait")
                  for v in (200, 120))
    told = "A harbour at night.\nSinger: a man with red hair."
    assert client.get(f"/api/takes/{duet['id']}/animation").json()["voices"] == ["male", "female"]
    run(client, duet, settings=settings(ltx_singer=man, ltx_singer_2=woman, ltx_cutaways="none", ltx_prompt=told))
    load = lambda: animation.load_parts_plan(duet["id"], "square-full")["parts"]      # noqa: E731
    plan = load()
    # each once, and the two of them together from a picture of each, in one place
    assert [refs for _, refs in drawn] == [1] * 6 + [2] * 3 and all("A harbour at night" in words for words, _ in drawn)
    singing = [p for p in plan if p["camera"] == "singer"]
    assert all(p["singer"] in (man, woman, "both") and "red hair" not in p["prompt"] for p in singing) and len(singing) >= 4
    whose = lambda n: {p["singer"] for p in singing if p["at"] < LINES[n][2] - 1 and p["until"] > LINES[n][1] + 1}      # noqa: E731
    assert whose(0) == whose(1) == {man} and whose(2) == {woman} and whose(5) == {man}
    assert whose(3) == whose(4) == {"both"}
    assert all(p["sung"] in p["prompt"] and ("both mouths" in p["prompt"]) == (p["singer"] == "both") for p in singing)
    assert all(p["opened"].startswith("cast-") for p in singing if p["new"])
    assert all(p["new"] for p, before in zip(singing[1:], singing) if p["singer"] != before["singer"])
    assert {i["sings"] for i in shots(duet)["parts"] if i["camera"] == "singer"} == {man, woman, "both"} and shots(duet)["pair"] == [man, woman]
    # a shot turned to a scene and back is whoever's lines they are; given to the other, it is theirs, and nobody is drawn again
    i = next(i for i, p in enumerate(plan) if p.get("singer") == woman)
    run(client, duet, "shot", name="square-full", index=i, camera="scene")
    run(client, duet, "shot", name="square-full", index=i, camera="singer")
    assert load()[i]["singer"] == woman
    run(client, duet, "shots", name="square-full", changes=[{"index": i, "singer": man}])
    assert load()[i]["singer"] == man and len(drawn) == 9
    run(client, duet, "shots", name="square-full", changes=[{"index": i, "singer": "both"}])
    assert load()[i]["singer"] == "both" and "both mouths" in load()[i]["prompt"] and len(drawn) == 9
    # with one singer it is as it always was
    run(client, duet, settings=settings(ltx_singer=man, ltx_cutaways="none", ltx_prompt=told))
    assert len(drawn) == 9 and not any(p.get("singer") or p.get("by") for p in load()) and shots(duet)["pair"] is None
    assert client.post(f"/api/takes/{duet['id']}/animation/shots", json={"name": "square-full", "changes": [{"index": i, "singer": "both"}]}).status_code == 400


def test_two_singers_who_cannot_be_drawn_together_take_turns(client, engine, duet, monkeypatch):
    async def draw(tag, words, refs, **_):
        if len(refs) > 1:
            raise RuntimeError("engine error: no")
        return artwork.png_bytes(np.full((40, 40, 4), 10, dtype=np.uint8)), "me"

    monkeypatch.setattr(video, "draw_still", draw)
    monkeypatch.setattr(artwork, "flux2_ref_ready", lambda: True)
    man, woman = ("u:" + artwork.add_to_pool(artwork.png_bytes(np.full((40, 40, 4), v, dtype=np.uint8)), "p", kind="portrait")
                  for v in (200, 120))
    run(client, duet, settings=settings(ltx_singer=man, ltx_singer_2=woman, ltx_cutaways="none"))
    state = animation.load_parts_plan(duet["id"], "square-full")
    singing = [p for p in state["parts"] if p["camera"] == "singer"]
    assert {p["singer"] for p in singing} == {man, woman} and not any("both mouths" in p["prompt"] for p in singing)
    assert {p["singer"] for p in singing if p["by"] == "both"} <= {man, woman} and any("take turns" in n for n in state["notices"])


def test_the_one_on_the_cover_and_a_second_singer(client, engine, duet, monkeypatch):
    """The main singer stays the cover's, or whoever the first shot of them shows; a shot goes back to them by hand."""
    monkeypatch.setattr(artwork, "flux2_ref_ready", lambda: False)
    woman = "u:" + artwork.add_to_pool(artwork.png_bytes(np.full((40, 40, 4), 120, dtype=np.uint8)), "p", kind="portrait")
    run(client, duet, settings=settings(ltx_singer_2=woman, ltx_cutaways="none"))
    plan = animation.load_parts_plan(duet["id"], "square-full")["parts"]
    singing = [p for p in plan if p["camera"] == "singer"]
    assert {p.get("singer") for p in singing} == {None, woman}
    assert all(str(p.get("opened")).startswith("cast-") == bool(p.get("singer")) for p in singing if p["new"])
    shared = [p for p in singing if p["until"] > LINES[3][1] + 1 and p["at"] < LINES[4][2] - 1]      # nothing to draw the two with: they take turns
    assert {p.get("singer") for p in shared} == {None, woman} and shots(duet)["pair"] is None
    i = plan.index(shared[0]) if shared[0].get("singer") else plan.index(shared[1])
    run(client, duet, "shots", name="square-full", changes=[{"index": i, "singer": "cover"}])
    back = animation.load_parts_plan(duet["id"], "square-full")["parts"][i]
    assert not back.get("singer") and not str(back.get("opened")).startswith("cast-")
    # a second picture that has gone leaves the main singer with the lines
    artwork.delete_from_pool(woman[2:])
    run(client, duet, settings=settings(ltx_singer_2=woman, ltx_cutaways="none", ltx_pacing="balanced"))
    state = animation.load_parts_plan(duet["id"], "square-full")
    assert not any(p.get("singer") for p in state["parts"]) and any("deleted" in n for n in state["notices"])


def test_two_can_be_seen_together_only_from_a_picture_of_each(client, take, monkeypatch):
    man, woman = ("u:" + artwork.add_to_pool(artwork.png_bytes(np.full((40, 40, 4), v, dtype=np.uint8)), "p", kind="portrait") for v in (200, 120))
    pair = lambda **kw: animation.can_pair(take["id"], animation.clean_settings(kw))      # noqa: E731
    monkeypatch.setattr(artwork, "flux2_ref_ready", lambda: True)
    assert pair(ltx_singer=man, ltx_singer_2=woman) and pair(ltx_singer_2=woman)          # the one on the cover, and her
    assert not pair(ltx_singer=man) and not pair(ltx_singer=man, ltx_singer_2=man) and not pair(ltx_singer=man, ltx_singer_2="u:deadbeef01234567")
    artwork.words_path(take["id"]).write_text("A boat on grey sand.")
    assert pair(ltx_singer=man, ltx_singer_2=woman) and not pair(ltx_singer_2=woman)
    monkeypatch.setattr(artwork, "flux2_ref_ready", lambda: False)
    assert not pair(ltx_singer=man, ltx_singer_2=woman)


def test_a_cover_with_nobody_in_it_is_known_by_its_words(client, take):
    says = {"A rusted chain on grey sand beside a boat, the silhouette of a gull above, completely devoid of text or human figures.": True,
            "A clock whose hands are frozen, on the mahogany body of a piano.": True,
            "A woman in a red coat on an empty pier.": False, "Far off, a lone silhouette stands by the water.": False,
            "A salt lake. Far off is an android in a long coat.": False, "A fox in a waistcoat, playing a small red accordion.": False,
            "A gas pump in an alien landscape, with glass angels on it and a piano playing silently.": True,
            "Uploaded image.": False, "": False}
    for words, nobody in says.items():
        artwork.words_path(take["id"]).write_text(words + "\n\n(Described by someone; drawn by a painter.)\n" if words and nobody else words)
        assert animation.cover_shows_nobody(take["id"]) is nobody, words
    artwork.words_path(take["id"]).unlink()
    assert animation.cover_shows_nobody(take["id"]) is False


def test_a_singer_is_drawn_into_an_empty_covers_world(client, engine, take, monkeypatch):
    singer = "u:" + artwork.add_to_pool(artwork.png_bytes(np.full((40, 40, 4), 120, dtype=np.uint8)), "p", kind="portrait")
    with_singer = animation.clean_settings({"ltx_singer": singer})
    assert not animation.lead_is_cast(take["id"], with_singer)
    artwork.words_path(take["id"]).write_text("A boat on grey sand.")
    assert animation.lead_is_cast(take["id"], with_singer)
    for other in ({"ltx_treatment": "party"}, {"ltx_singer_angles": ["u:deadbeef01234567"]}, {"ltx_singer": ""}):
        assert not animation.lead_is_cast(take["id"], animation.clean_settings({**with_singer, **other}))


def test_the_log_names_the_klein_that_draws_the_scenes(monkeypatch):
    """It is FLUX.2 klein where that is installed, the 9B before the 4B, whatever is chosen for take pictures."""
    monkeypatch.setattr(artwork, "klein_size", lambda: "flux3")
    monkeypatch.setattr(artwork, "resolve_drawer", lambda opts=None: "local")
    for have, name in (({"4b": ("flux-2-klein-4b.safetensors", "t"), "9b": ("flux-2-klein-9b.safetensors", "t")}, "FLUX.2 klein 9B"),
                       ({"4b": ("flux-2-klein-4b.safetensors", "t"), "flux3": ("f3", "t")}, "FLUX.2 klein 4B"),
                       ({"flux3": ("f3", "t")}, "FLUX 3 klein")):
        monkeypatch.setattr(artwork, "engine_options", lambda have=have: {"klein": have})
        assert video.still_painter() == name


def test_a_video_keeps_the_size_it_was_begun_at():
    """The best quality is a larger size, the video's own once a shot of it is made; until then the choice is open."""
    take = make_take(title="Harbour lights")
    job = {"settings": settings(ltx_treatment="party"), "format": "landscape"}

    def film(**state):
        return video.Film(dict(job), take, Path("a.wav"), Path("."), "landscape-full", state)

    new, begun = film(parts=[{"done": False}]).state, film(parts=[{"done": True}, {"done": False}]).state
    assert new["size"] == begun["size"] == [1024, 576]

    def chosen(quality, asked=None, done=False):
        animation.save_settings(take["id"], settings(ltx_quality=quality))
        data = {"prepared": True, "format": "landscape", "quality": "standard", "size": [1024, 576], "parts": [{"done": done}]}
        animation.quality_as_chosen(take["id"], data, asked)
        return data["quality"], data["size"]

    assert chosen("large") == ("standard", [1280, 704]) and chosen("standard") == ("standard", [1024, 576])
    assert chosen("draft") == ("draft", [1024, 576]) and chosen("draft", "standard") == ("standard", [1024, 576])
    assert chosen("standard", "large") == ("standard", [1280, 704])
    assert chosen("large", done=True) == ("standard", [1024, 576])


def test_the_best_quality_is_timed_apart(monkeypatch):
    known = {"avg_video_standard_seconds": "100"}
    monkeypatch.setattr(animation, "get_setting", lambda key, *_: known.get(key))
    assert animation.shot_seconds_known("standard") == 100 and 150 < animation.shot_seconds_known("large") < 160
    known["avg_video_standard_large_seconds"] = "140"
    assert animation.shot_seconds_known("large") == 140 and animation.shot_seconds_known("standard") == 100


def test_grain_is_asked_for_and_put_on_without_making_a_shot_again(client, engine, take, monkeypatch):
    asked, join = [], video.join_clips
    monkeypatch.setattr(video, "join_clips", lambda *a: (asked.append(a[6]), join(*a)))
    run(client, take, settings=settings(ltx_treatment="party"))
    assert asked == [False] and shots(take)["complete"]

    def choose(on):
        got = client.put(f"/api/takes/{take['id']}/animation/settings", json=settings(ltx_treatment="party", ltx_grain=on)).json()
        return got["stale"]["square-full"]

    assert choose(True) == {"stale": False, "new_story": False, "complete": False, "resumable": True, "behind": True}
    assert choose(False)["complete"] and choose(True)["behind"]      # changed back, there is nothing to do
    made = len(engine.graphs)
    run(client, take, resume=True)
    assert asked == [False, True] and len(engine.graphs) == made and shots(take)["complete"]
    assert choose(False)["behind"]


def test_real_skin_is_for_looks_that_are_photographs():
    world = {"place": "A harbour at night", "looks": "", "who": "place", "people": ""}
    drawn = {**world, "place": "A harbour at night, drawn as a watercolour illustration"}
    for name, real in (("party", True), ("live", True), ("nineties", True), ("animation", False), ("anime", False), ("tiny", False), ("", False)):
        if name:
            assert treatments.get(name), name
        assert video._realistic(settings(ltx_treatment=name), world) is real, name
    assert not video._realistic(settings(ltx_treatment="live"), drawn)


@pytest.mark.parametrize("cut", ["cut", "fade"])
def test_clips_of_two_sizes_join_without_being_stretched(tmp_path, cut):
    clips = []
    for n, size in enumerate(("256x144", "320x176")):
        clips.append(tmp_path / f"{n}.mp4")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"testsrc=s={size}:r=24:d=2", "-frames:v", "41",
                        "-pix_fmt", "yuv420p", str(clips[-1])], check=True)
    plan = [{"frames": 41, "new": True}, {"frames": 41, "new": True, "transition": cut, "overlap": 12 if cut == "fade" else 0}]
    frames = 82 - (12 if cut == "fade" else 0)
    for grain in (False, True):
        out = tmp_path / f"{grain}.mp4"
        video.join_clips(clips, plan, 256, 144, frames / 24, out, grain)
        said = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=width,height,sample_aspect_ratio", "-of", "csv=p=0", str(out)],
                              capture_output=True, text=True, check=True).stdout.strip()
        assert said.startswith("256,144") and "1:1" in said and video.frames_in(out, 0) == frames


def test_a_film_of_many_shots_is_joined_within_the_length_windows_allows_a_command(tmp_path, monkeypatch):
    one = tmp_path / ("a long folder name " * 5).strip() / "p000.mp4"
    one.parent.mkdir()
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc=s=64x36:r=24:d=1", "-frames:v", "24",
                    "-pix_fmt", "yuv420p", str(one)], check=True)
    clips = [one] + [one.with_name(f"p{n:03d}.mp4") for n in range(1, 120)]
    for c in clips[1:]:
        shutil.copyfile(one, c)
    plan = [{"frames": 24, "new": True, "transition": "fade" if n else "cut", "overlap": 6 if n else 0} for n in range(120)]
    frames, asked, popen = 24 * 120 - 6 * 119, [], subprocess.Popen
    monkeypatch.setattr(video.subprocess, "Popen", lambda cmd, **k: (asked.append(cmd), popen(cmd, **k))[1])
    out = tmp_path / "out.mp4"
    video.join_clips(clips, plan, 64, 36, frames / 24, out)
    assert max(len(subprocess.list2cmdline(cmd)) for cmd in asked) < 8000
    assert video.frames_in(out, 0) == frames and not list(tmp_path.glob("*.graph.txt"))


def test_every_video_is_kept_and_can_be_managed(client, engine, take):
    """A new one never takes the place of the last: not with its shots removed, nor after three of them."""
    tid, name = take["id"], "square-full"
    listed = lambda: client.get(f"/api/takes/{tid}/animation").json()["films"]  # noqa: E731
    run(client, take, settings=settings())
    first = animation.film_of(tid, name)
    assert client.delete(f"/api/takes/{tid}/animation/{name}?shots=true").status_code == 200
    only = listed()
    assert len(only) == 1 and only[0]["bytes"] and not only[0]["shot_bytes"] and only[0]["id"] == ""
    for _ in range(4):
        run(client, take, settings=settings())
    films = listed()
    assert len(films) == 5 and [f["id"] for f in films].count("") == 1 and all(f["bytes"] for f in films)
    bare = next(f for f in films if not f["shot_bytes"])
    got = client.get(f"/api/takes/{tid}/animation/versions/{name}/{bare['id']}.mp4?download=1")
    assert got.status_code == 200 and "attachment" in got.headers["content-disposition"]
    # the one without its shots can be used again, and the one it replaces stays
    assert client.post(f"/api/takes/{tid}/animation/versions/{name}/{bare['id']}/restore").status_code == 200
    assert animation.film_of(tid, name) == first and len(listed()) == 5 and not animation.parts_dir(tid, name).exists()
    # with the one in use deleted, the newest of the others takes its place
    assert client.delete(f"/api/takes/{tid}/animation/{name}").status_code == 200
    films = listed()
    assert len(films) == 4 and animation.film_of(tid, name) not in (None, first) and films[0]["id"] == ""
    assert animation.has_video(tid)


def test_a_video_stays_while_its_successor_is_being_made(client, engine, take):
    tid, name = take["id"], "square-full"
    run(client, take, settings=settings())
    engine.stop_after = len(engine.graphs) + 1
    run(client, take, expect="cancelled", settings=settings(ltx_pacing="long"))
    films = animation.films(tid)
    assert sorted(f["id"] for f in films) == ["", "new"] and all(f["shot_bytes"] for f in films)
    assert client.delete(f"/api/takes/{tid}/animation/{name}").status_code == 200
    assert [f["id"] for f in animation.films(tid)] == ["new"], "the shots of the new one are not its own"
    assert not animation.versions(tid)


def test_many_videos_are_removed_at_once(client, engine, take):
    tid, name = take["id"], "square-full"
    for _ in range(3):
        run(client, take, settings=settings())
    report = client.get("/api/storage").json()
    assert "video-versions" not in {i["id"] for i in report["items"]}, "a kept video is not a leftover"
    films = next(v for v in report["videos"] if v["id"] == tid)["films"]
    refs = [{"take": tid, "name": name, "id": f["id"]} for f in films]
    got = client.post("/api/storage/videos", json={"films": refs, "shots": True}).json()
    assert got["removed"] == 3 and got["freed"] == sum(f["shot_bytes"] for f in films)
    left = animation.films(tid)
    assert len(left) == 3 and not any(f["shot_bytes"] for f in left)
    got = client.post("/api/storage/videos", json={"films": refs + [{"take": "../../x", "name": name}]}).json()
    assert got["removed"] == 3 and got["skipped"] == 1 and not animation.films(tid) and not animation.has_video(tid)


def test_another_of_the_takes_videos_is_found_for_a_mastered_copy(client, take, monkeypatch):
    from app import main

    kept = animation.versions_dir(take["id"], "square-full") / "20261231-101010"
    kept.mkdir(parents=True)
    (kept / "video.mp4").write_bytes(b"x")
    assert main._film_file(take["id"], "square-full/20261231-101010") == kept / "video.mp4"
    assert main._film_file(take["id"], "square-full").name == "square-full.mp4"
    assert main._film_file(take["id"], "../x") is None and main._film_file(take["id"], "square-full/../../x") is None
    asked = []
    monkeypatch.setattr(main.library, "animation_copy", lambda made, src, out, title, words, start, *a, **k: (asked.append((made, start)), out.write_bytes(b"v")))
    monkeypatch.setattr(main.library, "remux_animation_audio", lambda made, src, out, *a, **k: (asked.append((made, None)), out.write_bytes(b"v")))
    clip = animation.versions_dir(take["id"], "square-clip") / "20261231-101010"
    clip.mkdir(parents=True)
    (clip / "video.mp4").write_bytes(b"x")
    (clip / "video.json").write_text(json.dumps({"start": 12.0, "seconds": 15.0}))
    for film in ("square-full/20261231-101010", "square-clip/20261231-101010"):
        got = client.post(f"/api/takes/{take['id']}/export-mastered", params={"format": "mp4", "animated": True, "film": film},
                          files={"audio_file": ("a.wav", tone(Path(take["audio_path"]).with_suffix(".wav"), 3).read_bytes())})
        assert got.status_code == 200, got.text
    assert [a[0] for a in asked] == [kept / "video.mp4", clip / "video.mp4"] and asked[1][1] == 12.0


def test_a_scene_that_names_the_singer_is_drawn_from_their_picture(client, engine, take, monkeypatch):
    """Any look, and the words as people write them: from words alone the singer was a stranger."""
    drawn, sent, upload = [], [], jobs._upload

    async def draw(tag, words, refs, **_):
        drawn.append((tag, words, len(refs)))
        return artwork.png_bytes(np.full((40, 40, 4), 10 + len(drawn), dtype=np.uint8)), "me"

    monkeypatch.setattr(video, "draw_still", draw)
    monkeypatch.setattr(artwork, "flux2_ref_ready", lambda: True)
    monkeypatch.setattr(jobs, "_upload", lambda path, name, *a, **k: sent.append((path, name)) or upload(path, name, *a, **k))
    pic = [f"u:{artwork.add_to_pool(artwork.png_bytes(np.full((64, 64, 4), 90 + n, dtype=np.uint8)), name='p', take_id=take['id'])}" for n in range(3)]
    run(client, take, settings=settings(ltx_singer=pic[0], ltx_singer_angles=[pic[1]], ltx_singer_photos=[pic[1]]))
    plan = animation.load_parts_plan(take["id"], "square-full")["parts"]
    scene = next(i for i, p in enumerate(plan) if p["camera"] != "singer" and p["new"])
    files = [animation.resolve_picture_spec(take["id"], p) for p in pic]

    def again(words, index=scene, **more):
        drawn.clear()
        sent.clear()
        run(client, take, "shot", name="square-full", index=index, prompt=words, **more)
        return [x for x in drawn if x[0].startswith("still-")], [path for path, name in sent if "-star" in name]

    (still,), used = again("Close-up of the female singer's hands on a brass rail")
    assert still[2] == 2 and set(used) == set(files[:2]) and "the woman's hands" in still[1] and "one and the same person" in still[1]
    (still,), used = again("A gull on a brass rail")
    assert still[2] == 0 and not used
    # one that carries on from the shot before gets a picture of its own to be in
    state = animation.load_parts_plan(take["id"], "square-full")
    held = next(i for i, p in enumerate(state["parts"]) if i)
    state["parts"][held].update(camera="story", new=False, picture=None, overlap=1)
    animation.save_parts_plan(take["id"], "square-full", state)
    (still,), used = again("The singer looks out over the water", index=held)
    assert still[2] == 2 and animation.load_parts_plan(take["id"], "square-full")["parts"][held]["new"]
    # whoever sings the rest of the video now is the singer of its scenes as well
    singing = [i for i, p in enumerate(animation.load_parts_plan(take["id"], "square-full")["parts"]) if p["camera"] == "singer"]
    run(client, take, "shots", name="square-full", changes=[{"index": i, "singer": pic[2]} for i in singing])
    state = animation.load_parts_plan(take["id"], "square-full")
    (still,), used = again("The singer walks along the quay")
    assert used[-1:] == [animation.parts_dir(take["id"], "square-full") / state["singers"][pic[2]][0]] and still[2] == 1


@pytest.mark.parametrize("said, means", [
    ("Close-up of the singer", "the person"), ("a shot of the female singer", "the woman"), ("male vocalist at the bar", "the man"),
    ("the lead singer's hat", "the person"), ("the backing singer", None), ("two singers", None), ("a singer", None)])
def test_how_a_scene_names_the_singer(said, means):
    assert bool(treatments.SINGER_RE.search(said)) == bool(means)
    assert (means or said) in treatments.in_person(said, "")


@pytest.mark.parametrize("said, other", [
    ("Певица читает письмо", True), ("La cantante lee una carta", True), ("Die Sängerin liest einen Brief", True), ("歌手が手紙を読む", True),
    ("The singer reads a letter", False), ("Neon rain", False), ("A road to La Paz at dusk", False), ('She sings "la vie en rose"', False),
    ('The singer sings "Я люблю тебя" to the camera', False)])
def test_words_in_another_language_are_told_from_english(said, other):
    assert language.foreign(said) == other


def test_a_shot_typed_in_another_language_is_made_from_the_english_of_it(client, engine, take, monkeypatch):
    drawn, asked = [], []

    async def draw(tag, words, refs, **_):
        drawn.append((words, len(refs)))
        return artwork.png_bytes(np.full((40, 40, 4), 10 + len(drawn), dtype=np.uint8)), "me"

    async def gemma(owner, prompt, **_):
        if not prompt.startswith("Translate"):
            return ""       # the scenes that carry on from it
        asked.append(prompt)
        return "1. The female singer reads a letter at the kitchen table"

    monkeypatch.setattr(video, "draw_still", draw)
    monkeypatch.setattr(artwork, "flux2_ref_ready", lambda: True)
    pic = f"u:{artwork.add_to_pool(artwork.png_bytes(np.full((64, 64, 4), 90, dtype=np.uint8)), name='p', take_id=take['id'])}"
    run(client, take, settings=settings(ltx_singer=pic))
    monkeypatch.setattr(artwork, "gemma_ready", lambda: True)
    monkeypatch.setattr(jobs, "gemma_text", gemma)
    plan = lambda: animation.load_parts_plan(take["id"], "square-full")["parts"]  # noqa: E731
    scene = next(i for i, p in enumerate(plan()) if p["camera"] != "singer" and p["new"])
    drawn.clear()
    typed = "Певица читает письмо за кухонным столом"
    run(client, take, "shot", name="square-full", index=scene, prompt=typed)
    assert len(asked) == 1 and typed in asked[0]
    assert len(drawn) == 1 and "the woman reads a letter" in drawn[0][0].lower() and drawn[0][1] == 1
    assert plan()[scene]["prompt"].startswith("The female singer reads a letter")
    shown = shots(take)["parts"][scene]
    assert shown["text"] == typed and shown["names_singer"]       # the box has what was typed
    run(client, take, "shot", name="square-full", index=scene)      # made again as it is: known already
    assert len(asked) == 1 and "the woman reads a letter" in drawn[-1][0].lower()
    # one that cannot be put into English is used as it was typed, and says so
    monkeypatch.setattr(artwork, "gemma_ready", lambda: False)
    run(client, take, "shot", name="square-full", index=scene, prompt="Лодка уходит в море")
    state = animation.load_parts_plan(take["id"], "square-full")
    assert state["parts"][scene]["prompt"].startswith("Лодка уходит в море") and any("translated" in n for n in state["notices"])


def test_a_story_in_another_language_is_filmed_in_english_and_kept_as_typed(client, engine, take, monkeypatch):
    english = {"Тихая гавань на закате": "A quiet harbour at sunset", "женщина в жёлтом пальто": "a woman in a yellow coat",
               "Лодка уходит в море": "A boat puts out to sea", "Певица смотрит на воду": "The singer looks at the water"}

    async def gemma(owner, prompt, **_):
        return "\n".join(f"{n}. {english[said.strip()]}" for n, said in re.findall(r"^(\d+)\. (.+)$", prompt, re.M))

    monkeypatch.setattr(artwork, "gemma_ready", lambda: True)
    monkeypatch.setattr(jobs, "gemma_text", gemma)
    board = {"perf": "move", "place": "Тихая гавань на закате", "looks": "женщина в жёлтом пальто", "light": "dusk", "who": "singer",
             "sections": {"verse 1": {"text": "Лодка уходит в море", "camera": "auto", "new": False}}}
    text = animation.board_text(board, ["verse 1"])
    assert "Певица" not in text and "Тихая гавань" in text
    given = settings(ltx_board=board, ltx_prompt=text)
    run(client, take, settings=given)
    state = animation.load_parts_plan(take["id"], "square-full")
    assert state["settings"]["ltx_prompt"] == text and state["settings"]["ltx_board"]["place"] == board["place"]
    said = " ".join(p["prompt"] for p in state["parts"])
    assert "A boat puts out to sea" in said and "a woman in a yellow coat" in said.lower() and not re.search("[а-я]", said)
    now = video._in_english(animation.clean_settings(state["settings"]), state["english"])
    assert video._world(take["id"], now)["place"] == "A quiet harbour at sunset"
    assert now["ltx_prompt"].splitlines()[0].startswith("A quiet harbour at sunset, ")
    # a shot whose words were changed in the Storyboard is shown as it was typed
    cut = next(p for p in state["parts"] if p["camera"] != "singer")
    run(client, take, settings={**given, "ltx_overrides": {animation.edit_key(cut): {"camera": "auto", "prompt": "Певица смотрит на воду", "at": cut["at"], "until": cut["until"], "sung": cut["sung"]}}})
    mine = [p for p in animation.load_parts_plan(take["id"], "square-full")["parts"] if p["custom_prompt"]]
    assert len(mine) == 1 and mine[0]["shot_text"] == "Певица смотрит на воду" and mine[0]["prompt"].startswith("The singer looks at the water")
    assert shots(take)["parts"][mine[0]["index"]]["names_singer"] and not client.get(f"/api/takes/{take['id']}/animation").json()["renders"][0]["stale_settings"]


def test_the_story_and_scenes_are_asked_for_in_english():
    cue = [{"cue": "verse 1", "start": 0, "end": 9, "sung": True, "words": "Тихая ночь", "part": "v"}]
    shot = [{"index": 0, "section_cue": "verse 1", "camera": "away", "at": 0, "until": 4, "sung": "Тихая ночь"}]
    assert llm.IN_ENGLISH in llm.storyline_request("", "x", "", "Тихая ночь", cue)
    assert llm.IN_ENGLISH in llm.shot_director_request("a harbour", "x", "", shot)
    assert llm.IN_ENGLISH in llm.treatment_shots_request(treatments.get("party"), "a harbour", "x", shot, [])


@pytest.mark.parametrize("said, voices_, means", [
    ("The male singer on the quay", ["male"], "The man on the quay"), ("The singer looks up", ["female"], "The woman looks up"),
    ("Both singers on the quay", ["female", "male"], "the woman and the man on the quay"),
    ("The two singers' hands", ["female", "male"], "the woman's and the man's hands"),
    ("The male singer hands a letter to the female singer", ["male", "female"], "The man hands a letter to the woman"),
    ("the female and the male singer dance", ["female", "male"], "the woman and the man dance"),
    ("A crowd in the rain", [], "A crowd in the rain"), ("Two backing singers", [], "Two backing singers")])
def test_which_of_two_singers_a_scene_names(said, voices_, means):
    assert treatments.singers_named(said, ("female", "male")) == voices_
    assert treatments.in_person(said, "", ("female", "male")) == means


@pytest.mark.parametrize("look", ["", "story", "party", "love"])
def test_a_scene_has_whichever_of_the_two_singers_its_words_name(client, engine, duet, monkeypatch, look):
    drawn, sent, asked, upload = [], [], [], jobs._upload

    async def draw(tag, words, refs, **_):
        drawn.append((tag, words, len(refs)))
        return artwork.png_bytes(np.full((40, 40, 4), 10 + len(drawn), dtype=np.uint8)), "me"

    async def gemma(owner, prompt, **_):
        asked.append(prompt)
        return ""

    monkeypatch.setattr(video, "draw_still", draw)
    monkeypatch.setattr(artwork, "flux2_ref_ready", lambda: True)
    monkeypatch.setattr(artwork, "gemma_ready", lambda: True)
    monkeypatch.setattr(jobs, "gemma_text", gemma)
    monkeypatch.setattr(jobs, "_upload", lambda path, name, *a, **k: sent.append((path, name)) or upload(path, name, *a, **k))
    man, woman = ("u:" + artwork.add_to_pool(artwork.png_bytes(np.full((40, 40, 4), v, dtype=np.uint8)), "p", kind="portrait") for v in (200, 120))
    board = {"perf": "move", "place": "A harbour at night", "who": "people" if look in ("party", "love") else "singer", "looks": "a man with red hair"}
    run(client, duet, settings=settings(ltx_singer=man, ltx_singer_2=woman, ltx_treatment=look, ltx_board=board, ltx_auto_shots=True))
    # who writes the scenes knows of the two, where the singer may be in them
    scenes = [a for a in asked if "SHOT" in a]
    assert scenes and all(("the female singer" in a and "the male singer" in a) == (look != "party") for a in scenes)
    if look in ("story", "love"):
        kinds = " ".join(re.findall(r"^- SHOT .*$", " \n".join(scenes), re.M))
        assert not re.search(r"\bthe singer\b|the other person|main people", kinds)
    plan = animation.load_parts_plan(duet["id"], "square-full")["parts"]
    scene = next(i for i, p in enumerate(plan) if p["camera"] != "singer" and p["new"])
    folder = animation.parts_dir(duet["id"], "square-full")

    def again(words):
        drawn.clear()
        sent.clear()
        run(client, duet, "shot", name="square-full", index=scene, prompt=words)
        (still,) = [x for x in drawn if x[0].startswith("still-")]
        cast = animation.load_parts_plan(duet["id"], "square-full")["singers"]
        who = {folder / n: "woman" for n in cast[woman]} | {folder / n: "man" for n in cast.get(man, [])}
        return still[1], [who.get(path, "man") for path, name in sent if "-star" in name]

    words, used = again("The female singer reads a letter by the window, in the warm light of one lamp")
    assert used == ["woman"] and "The woman is the person in the reference image" in words and "red hair" not in words
    words, used = again("The male singer reads a letter by the window, in the warm light of one lamp")
    assert used == ["man"] and "The man is the person in the reference image" in words
    words, used = again("Both singers dance slowly in an empty room, in the warm light of one lamp")
    assert used == ["man", "woman"] and "The man is the person in the first reference image and the woman is the person in the second" in words


def test_what_is_set_about_the_singers_is_told_wherever_they_are_drawn(client, engine, duet, monkeypatch):
    drawn, shot, encode = [], [], animation.ltx_graph

    async def draw(tag, words, refs, **_):
        drawn.append((tag, words))
        return artwork.png_bytes(np.full((40, 40, 4), 10 + len(drawn), dtype=np.uint8)), "me"

    monkeypatch.setattr(video, "draw_still", draw)
    monkeypatch.setattr(artwork, "flux2_ref_ready", lambda: True)
    monkeypatch.setattr(animation, "ltx_graph", lambda image, audio, prompt, *a, **k: shot.append(prompt) or encode(image, audio, prompt, *a, **k))
    man, woman = ("u:" + artwork.add_to_pool(artwork.png_bytes(np.full((40, 40, 4), v, dtype=np.uint8)), "p", kind="portrait") for v in (200, 120))
    board = {"perf": "move", "place": "A harbour at night", "who": "singer"}
    given = settings(ltx_singer=man, ltx_singer_2=woman, ltx_treatment="story", ltx_board=board,
                     ltx_details={man: {"beard": "clean-shaven", "clothes": "a dark suit"}, woman: {"glasses": "glasses"}, "../x": {"hair": "x"}})
    saved = client.put(f"/api/takes/{duet['id']}/animation/settings", json=given).json()["settings"]
    assert set(saved["ltx_details"]) == {man, woman}
    run(client, duet, settings=given)
    hers = [w for t, w in drawn if t.startswith("ang-") and "That person wears glasses." in w]
    assert hers and "dark suit" not in " ".join(hers)
    drawn.clear()
    asyncio.run(video.draw_angles({"id": "x", "span": (0, 1)}, duet["id"], man))
    assert len(drawn) == 3 and all("but clean-shaven and dressed in a dark suit" in w and "That person is clean-shaven and is dressed in a dark suit." in w for _, w in drawn)
    plan = animation.load_parts_plan(duet["id"], "square-full")["parts"]
    scene = next(i for i, p in enumerate(plan) if p["camera"] != "singer" and p["new"])

    def again(words, **change):
        drawn.clear()
        shot.clear()
        if change:
            client.put(f"/api/takes/{duet['id']}/animation/settings", json={**given, **change})
        run(client, duet, "shot", name="square-full", index=scene, prompt=words)
        return next(w for t, w in drawn if t.startswith("still-")), next(p for p in shot if words.split()[-1].strip(".") in p)

    still, clip = again("The male singer reads a letter by the window, in the warm light of one lamp")
    for words in (still, clip):
        assert "is clean-shaven and is dressed in a dark suit." in words and "glasses" not in words
    assert "the same face, hair and build, but clean-shaven, in a new" in still
    still, clip = again("Both singers dance slowly in an empty room, in the warm light of one lamp")
    for words in (still, clip):
        assert "is clean-shaven and is dressed in a dark suit." in words and "wears glasses." in words
    assert "the same face, hair, build and clothes" in still          # hers are as in her picture
    assert "The man is the person in the first reference image, but clean-shaven, and the woman is the person in the second, each" in still
    # a scene's own words stand, and a change counts for what is drawn next
    still, clip = again("The bearded male singer reads a letter by the window, in the warm light of one lamp")
    assert "clean-shaven" not in still + clip and "dark suit" in still and "dark suit" in clip
    still, clip = again("The male singer reads a book by the window, in the warm light of one lamp", ltx_details={man: {"beard": "a moustache"}})
    assert "has a moustache." in still and "has a moustache." in clip and "clean-shaven" not in still + clip
    assert client.get(f"/api/takes/{duet['id']}/animation").json()["parts"]["square-full"]["stale"]
    # kept with the picture, for another video
    assert artwork.pool_details(man[2:]) == {"beard": "a moustache"} and artwork.pool_details(woman[2:]) == {"glasses": "glasses"}
    assert animation.details_of(animation.clean_settings({}), man) == {"beard": "a moustache"}


def test_the_singer_sings_in_the_mood_set(client, engine, duet, monkeypatch):
    shot, graph = [], animation.ltx_graph
    monkeypatch.setattr(animation, "ltx_graph", lambda image, audio, prompt, *a, **k: shot.append(prompt) or graph(image, audio, prompt, *a, **k))

    async def draw(tag, words, refs, **_):
        return artwork.png_bytes(np.full((40, 40, 4), 10, dtype=np.uint8)), "me"

    monkeypatch.setattr(video, "draw_still", draw)
    monkeypatch.setattr(artwork, "flux2_ref_ready", lambda: True)
    man, woman = ("u:" + artwork.add_to_pool(artwork.png_bytes(np.full((40, 40, 4), v, dtype=np.uint8)), "p", kind="portrait") for v in (200, 120))
    given = settings(ltx_singer=man, ltx_singer_2=woman, ltx_cutaways="none", ltx_details={man: {"mood": "sad"}, woman: {"mood": "happy"}})
    client.put(f"/api/takes/{duet['id']}/animation/settings", json=given)
    run(client, duet, settings=given)

    def told():
        return animation.load_parts_plan(duet["id"], "square-full")["parts"]

    faces = {man: "The expression is sad and close to tears", woman: "The expression is happy and warm", animation.TOGETHER: "The man's expression is sad and close to tears"}
    plan, seen = told(), shots(duet)["parts"]
    assert {p["singer"] for p in plan if p["camera"] == "singer"} == set(faces)
    for p, view in zip(plan, seen):
        if p["camera"] != "singer":
            assert view["mood"] == ""
            continue
        assert faces[p["singer"]] in p["prompt"] and "heartfelt" not in p["prompt"] and p["prompt"] in shot
        assert view["mood"] == {man: "sad", woman: "happy", animation.TOGETHER: "each"}[p["singer"]]
        assert p["singer"] != animation.TOGETHER or "The woman's expression is happy and warm" in p["prompt"]

    # one shot is sung another way, alone: the one that carries on from it keeps its own mood
    i = next(i for i, p in enumerate(plan) if p.get("singer") == man)
    shot.clear()
    run(client, duet, "shot", name="square-full", index=i, mood="angry")
    now = told()
    assert "The expression is angry and hard" in now[i]["prompt"] and "sad" not in now[i]["prompt"] and now[i]["prompt"] in shot
    assert [p["prompt"] for n, p in enumerate(now) if n != i] == [p["prompt"] for n, p in enumerate(plan) if n != i]
    run(client, duet, "shot", name="square-full", index=i, mood="")           # as the look has it, whatever is set about him
    assert "serious and heartfelt" in told()[i]["prompt"] and shots(duet)["parts"][i]["mood"] == ""
    run(client, duet, "shot", name="square-full", index=i, restore=told()[i]["attempts"][-1]["n"])
    assert shots(duet)["parts"][i]["mood"] == "angry" and told()[i]["mood"] == "angry"
    # words of one's own for all of it say the face too, unless a mood is picked with them
    mine = told()[i]["prompt"].replace("angry and hard, the brows lowered, singing with force, and does not smile", "blank")
    run(client, duet, "shot", name="square-full", index=i, prompt=mine)
    assert told()[i]["prompt"] == mine
    run(client, duet, "shot", name="square-full", index=i, prompt=mine + " At dusk.", mood="excited")
    assert "blank" not in told()[i]["prompt"] and "excited and full of energy" in told()[i]["prompt"] and told()[i]["prompt"].endswith("At dusk.")
    # changed since, it counts for what is made next, and the shots made before say what they were made with
    client.put(f"/api/takes/{duet['id']}/animation/settings", json={**given, "ltx_details": {man: {"mood": "chilled"}}})
    other = next(n for n, p in enumerate(told()) if p.get("singer") == man and n != i and n not in animation.linked_after(told(), i))
    was = [p["mood"] for p in shots(duet)["parts"]]
    run(client, duet, "shot", name="square-full", index=other)
    after = [p["mood"] for p in shots(duet)["parts"]]
    again = {other, *animation.linked_after(told(), other)}
    assert after[other] == "chilled" and [m for n, m in enumerate(after) if n not in again] == [m for n, m in enumerate(was) if n not in again]
    assert client.post(f"/api/takes/{duet['id']}/animation/shot", json={"name": "square-full", "index": i, "mood": "bored"}).status_code == 422


def test_a_mood_is_planned_for_one_shot_and_drawn_in_no_picture(client, take):
    ref = "u:" + artwork.add_to_pool(artwork.png_bytes(np.full((40, 40, 4), 90, dtype=np.uint8)), "p", kind="portrait")
    base = settings(ltx_singer=ref, ltx_cutaways="none", ltx_details={ref: {"mood": "happy"}})
    plan = client.post(f"/api/takes/{take['id']}/animation/plan", json={"settings": base}).json()["parts"]
    sung = [i for i, p in enumerate(plan) if p["camera"] == "singer"]
    assert len(sung) > 1 and all(plan[i]["mood"] == "happy" for i in sung)
    edits = {plan[sung[0]]["edit"]: {"at": plan[sung[0]]["at"], "until": plan[sung[0]]["until"], "mood": "sad"}}
    now = client.post(f"/api/takes/{take['id']}/animation/plan", json={"settings": {**base, "ltx_overrides": edits}}).json()["parts"]
    assert now[sung[0]]["mood"] == "sad" and "close to tears" in now[sung[0]]["prompt"] and now[sung[1]]["mood"] == "happy"
    was = animation.clean_settings({"ltx_singer": ref, "ltx_treatment": "story", "ltx_singer_angles": ["u:deadbeef01234567"]})
    assert animation.angles_for({**was, "ltx_details": {ref: {"mood": "sad"}}}) == animation.angles_for(was)


def test_the_angles_are_drawn_again_for_what_was_set_since(client):
    ref = "u:" + artwork.add_to_pool(artwork.png_bytes(np.full((40, 40, 4), 90, dtype=np.uint8)), "p", kind="portrait")
    was = animation.clean_settings({"ltx_singer": ref, "ltx_treatment": "story", "ltx_singer_angles": ["u:deadbeef01234567"]})
    was["ltx_angles_for"] = animation.angles_for(was)
    now = {**was, "ltx_details": {ref: {"beard": "clean-shaven"}}}
    assert animation.angles_for(now) != was["ltx_angles_for"] and animation.placed_singer(now)
    assert animation.angles_for({**was, "ltx_details": {ref: {}}}) == was["ltx_angles_for"]


@pytest.mark.parametrize("sex, face, glasses, found", [
    ("MAN", "CLEAN-SHAVEN", "NO GLASSES", {"hair": "short dark hair", "beard": "clean-shaven"}),
    ("Man.", "SHORT BEARD", "GLASSES", {"hair": "short dark hair", "beard": "a short beard", "glasses": "glasses"}),
    ("WOMAN", "CLEAN-SHAVEN", "SUNGLASSES", {"hair": "short dark hair", "glasses": "sunglasses"})])
def test_gemma_says_what_a_singer_is_like(client, take, monkeypatch, sex, face, glasses, found):
    async def gemma(owner, prompt, **_):
        return {video.LOOK_SEX: sex, video.LOOK_BEARD: face, video.LOOK_GLASSES: glasses, video.LOOK_HAIR: '"Short dark hair."'}[prompt]

    async def nothing(*a, **k):
        return None

    monkeypatch.setattr(jobs, "gemma_text", gemma)
    monkeypatch.setattr(jobs.ENGINE, "free", nothing)
    job = {"id": "x", "span": (0, 1)}
    assert asyncio.run(video.look_at_singer(job, take["id"], ""))["details"] == found


def test_the_story_of_a_duet_is_about_the_two_of_them():
    cue = [{"cue": "verse 1", "start": 0, "end": 9, "sung": True, "words": "one", "part": "v"}]
    treatment = treatments.get("story")
    for duo in (False, True):
        for ask in (llm.treatment_story_request(treatment, ["A plot."], "x", "one", cue, stars=True, duo=duo),
                    llm.storyline_request("", "x", "", "one", cue, duo=duo)):
            assert ("'the female singer' and 'the male singer'" in ask) == duo
    assert "two singers" in language.english_request(["x"], True) and "two singers" not in language.english_request(["x"])


def test_a_look_says_who_is_in_its_scenes(client, duet):
    cast = client.get(f"/api/takes/{duet['id']}/animation").json()["look_cast"]
    assert set(cast) == set(animation.LOOKS)
    assert {cast[k] for k in ("story", "live", "roadtrip", "anime", "nineties")} == {"singer"} and cast["love"] == "pair"
    assert {cast[k] for k in ("party", "heartbreak", "home", "tiny")} == {"others"} and {cast[k] for k in ("cover", "neon")} == {"places"}
    for look, who in cast.items():      # and it is so, for one singer and for two
        made = {**settings(), **{k: v for k, v in animation.LOOKS[look].items() if k != "board"}, "ltx_board": animation.clean_board({"perf": "move", **animation.LOOKS[look]["board"]})}
        assert video._stars(made) == (who == "singer") and video._stars({**made, "ltx_singer_2": "u:deadbeef01234567"}) == (who in ("singer", "pair")), look


@pytest.mark.parametrize("answer, look, painted", [("PHOTOGRAPH", "love", False), ("Anime", "love", True), ("PAINTING", "story", True), ("", "story", False),
                                                  ("REALISTIC", "love", False), ("Photograph", "animation", False), ("SKETCH", "animation", True)])
def test_a_story_is_painted_only_when_the_singers_picture_is(client, duet, monkeypatch, answer, look, painted):
    told = []

    async def gemma(owner, prompt, **_):
        if prompt == video.LOOK_DRAWN:
            return answer
        told.append(prompt)
        return "A boatyard, blue and brown.\nSinger: none\nPeople: none\nverse 1: The male singer waits.\nchorus 1: The two row."

    monkeypatch.setattr(jobs, "gemma_text", gemma)
    monkeypatch.setattr(artwork, "gemma_ready", lambda: True)
    made = {k: v for k, v in animation.LOOKS[look].items() if k != "board"}
    board = animation.clean_board({"perf": "move", **animation.LOOKS[look]["board"]})
    asyncio.run(video.write_storyline({"id": "x"}, duet["id"], board=board,
                                      settings={**made, "ltx_look": look, "ltx_singer_2": "cover"}))
    # it is not asked to judge for itself: it called a photograph a watercolour
    assert ("art style of the picture" in told[0]) == painted and "Where the attached" not in told[0] and "Only where" not in told[0]
    assert "Sung here by both singers: " in told[0]


@pytest.mark.parametrize("look", list(animation.LOOKS))
def test_no_look_is_painted_unless_it_is_a_drawn_one_or_the_picture_is(client, duet, monkeypatch, look):
    styles, answer = bool((treatments.TREATMENTS.get(animation.LOOKS[look].get("ltx_treatment")) or {}).get("styles")), "PHOTO"

    async def gemma(owner, prompt, **_):
        if prompt == video.LOOK_DRAWN:
            return answer
        return ("A painterly boatyard, blue and brown, drawn as a watercolour painting,\nSinger: a man with inked arms in a cartoon T-shirt\nPeople: none\n"
                "verse: The male singer reads a comic book on the jetty, drawn as a pencil sketch.\nchorus: The two row.")

    monkeypatch.setattr(jobs, "gemma_text", gemma)
    monkeypatch.setattr(artwork, "gemma_ready", lambda: True)
    made = {**{k: v for k, v in animation.LOOKS[look].items() if k != "board"}, "ltx_look": look, "ltx_singer_2": "cover"}
    board = animation.clean_board({"perf": "move", **animation.LOOKS[look]["board"]})

    def written(**more):
        got = asyncio.run(video.write_storyline({"id": "x"}, duet["id"], board={**board, **more}, settings=made))
        world = {"place": got["fill"]["place"], "looks": got["fill"]["singer"]}
        return got, world, video._film_look({**made, "ltx_board": board}, world)

    got, world, film = written()
    assert "a man with inked arms" in got["text"] or (treatments.TREATMENTS.get(made.get("ltx_treatment")) or {}).get("wear")     # a decade dresses him
    assert "\nverse: " in got["text"]
    if styles:
        assert treatments.stylized(film)
    else:
        assert world["place"] == "A boatyard, blue and brown" and not treatments.stylized(film) and "art style" not in film
        assert got["fill"]["sections"]["verse"] == "The male singer reads a comic book on the jetty."
        for what in got["fill"]["sections"].values():
            assert "illustration" not in animation.still_prompt(what, world["place"], "singer", world["looks"], film=film)
            assert not film or animation.treatment_still_prompt(what, film).startswith(film)
    # asked for by the person, it stays; and so it does where a picture is a drawing
    assert "watercolour" in written(place="A harbour, drawn as a watercolour painting")[1]["place"]
    if animation.look_cast(look) != "others":
        answer = "DRAWING"
        assert "watercolour" in written()[1]["place"]


def test_a_drawing_in_the_scene_does_not_make_the_video_a_drawing():
    for real in ("a man with inked arms in a cartoon T-shirt", "A comic book shop on a wet street", "She paints a watercolour at an easel", "A framed watercolour on the wall",
                 "An illustrated map on a table", "A watercolour sky over the docks", "A bedroom with the curtains drawn as evening falls"):
        assert not treatments.stylized(real) and not treatments.drawn_as(real) and treatments.unstyled(real) == real
    for drawn in ("A watercolour of a lighthouse", "A town like a comic book", "A harbour, loose watercolour", "a cartoon fox in a hat", treatments.CARTOON + "a dog runs"):
        assert treatments.stylized(drawn) and not treatments.stylized(treatments.unstyled(drawn, whole=True))
    assert treatments.unstyled("Wide shot of the pier in watercolour style, the camera still.") == "Wide shot of the pier, the camera still."
    assert treatments.unstyled("A watercolour painting of a boatyard in amber light.", whole=True) == "A boatyard in amber light."
    stock = [x for n, t in treatments.TREATMENTS.items() if not t.get("styles") for k in ("places", "plots", "kinds", "shots") for row in t.get(k) or () for x in ([row] if isinstance(row, str) else row)]
    assert len(stock) > 300 and all(treatments.unstyled(x, whole=True) == x and not treatments.stylized(x) for x in stock)


BUTTONS = {"[male vocal]": "[male voice]", "[female vocal]": "[female voice]", "[both vocals]": "[both voices]"}      # as + Male, + Female and + Both write them


@pytest.mark.parametrize("way", ["buttons", "capitals", "round", "described"])
def test_every_way_of_saying_who_sings_reaches_the_video(client, duet, monkeypatch, way):
    from app.db import execute
    words = DUET
    for vocal, voice in BUTTONS.items():
        words = words.replace(vocal, {"buttons": voice, "capitals": voice.title(), "round": voice.replace("[", "(").replace("]", ")"),
                                      "described": voice.replace("]", ", soft and close]")}[way])
    before = video.song_of(video._take(duet["id"]))
    execute("UPDATE takes SET lyrics = ? WHERE id = ?", (words, duet["id"]))
    forced_align.save_sync(Path(duet["audio_path"]), video.library.sung_words("song", words), {"lines": [
        {"text": t, "start": a, "end": b, "section": "verse 1" if n < 3 else "chorus 1", "words": []} for n, (t, a, b) in enumerate(LINES)]})
    take = video._take(duet["id"])
    after = video.song_of(take)
    assert [ln["by"] for ln in after.lines] == [ln["by"] for ln in before.lines] == ["lead", "lead", "second", "both", "both", "lead"]
    assert animation.voices_in(words) == ("male", "female") and [c["cue"] for c in after.cues] == [c["cue"] for c in before.cues]
    told = []

    async def gemma(owner, prompt, **_):
        if prompt == video.LOOK_DRAWN:
            return "PHOTO"
        told.append(prompt)
        return "A boatyard.\nSinger: none\nPeople: none\nverse: The male singer waits.\nchorus: The two row."

    monkeypatch.setattr(jobs, "gemma_text", gemma)
    monkeypatch.setattr(artwork, "gemma_ready", lambda: True)
    board = animation.clean_board({"perf": "move", **animation.LOOKS["love"]["board"]})
    asyncio.run(video.write_storyline({"id": "x"}, take["id"], board=board, settings={"ltx_treatment": "love", "ltx_look": "love", "ltx_singer_2": "cover"}))
    listed = "\n".join(x for x in told[0].splitlines() if "Sung here" in x)
    assert "voice" not in listed and "vocal" not in listed         # a marker is not sung
    assert "Sung here by the male singer and then the female singer: " in listed


PLAIN = "[verse 1]\nthe harbour lights are low\nand the rain falls slow\nI wait for you\n[chorus]\nstay with me\nstay the night\nstay with me a while"


@pytest.fixture
def unmarked(take):
    """A song two people sing, whose lyrics do not say who sings what."""
    from app import library
    from app.db import execute
    execute("UPDATE takes SET lyrics = ? WHERE id = ?", (PLAIN, take["id"]))
    words = [ln for ln in PLAIN.splitlines() if not ln.startswith("[")]
    forced_align.save_sync(Path(take["audio_path"]), library.sung_words("song", PLAIN), {"lines": [
        {"text": t, "start": a, "end": b, "section": "verse 1" if n < 3 else "chorus", "words": []} for n, (t, (_, a, b)) in enumerate(zip(words, LINES))]})
    return take


def test_a_second_singer_makes_a_duet_of_lyrics_that_mark_nobody():
    two = {"ltx_singer_2": "u:abc"}
    voices_in = lambda lyrics, style="", **more: animation.voices_in(lyrics, style, {**two, **more})      # noqa: E731
    assert voices_in(PLAIN) == ("male", "female") and voices_in(PLAIN, "folk, female vocal") == ("female", "male")
    assert voices_in(PLAIN, ltx_voice="female") == ("female", "male") == voices_in(PLAIN, "male vocal", ltx_voice="female")
    assert voices_in("[both voices]\n" + PLAIN) == ("male", "female")
    assert animation.voices_in(PLAIN, "", {"ltx_voice": "female"}) == ("", "")       # one singer
    assert voices_in(DUET) == ("male", "female") and voices_in(DUET, ltx_voice="female") == ("female", "male")
    assert animation.clean_settings({"ltx_voice": "loud"})["ltx_voice"] == "" and animation.clean_settings({"ltx_voice": "male"})["ltx_voice"] == "male"

    lines = lambda n=6: [{"text": t, "start": float(k), "end": k + 1.0} for k, t in enumerate(x for x in PLAIN.splitlines() if x[0] != "[")][:n]      # noqa: E731
    who = lambda hz, lyrics=PLAIN, **more: [ln["by"] for ln in animation.with_voices(lines(), lyrics, "", hz and (lambda a, b: hz[int(a)]), {**two, **more})]      # noqa: E731
    assert who([130, 280, 140, 150, 260, 300]) == ["lead", "second", "lead", "lead", "second", "second"]
    assert who([130, 280, 140, 150, 260, 300], ltx_voice="female") == ["second", "lead", "second", "second", "lead", "lead"]
    # two voices that cannot be told apart, or were not listened to: by turns, and the chorus together
    turns = ["lead"] * 3 + ["both"] * 3
    assert who([200, 210, 205, 220, 215, 200]) == who(None) == who([0] * 6) == turns
    assert who(None, "\n".join(x for x in PLAIN.splitlines() if x[0] != "[")) == ["lead"] * 4 + ["second"] * 2
    # what is marked stays as it is marked
    assert who([130, 280, 140, 150, 260, 300], PLAIN.replace("[chorus]", "[chorus]\n[both voices]")) == ["lead", "second", "lead"] + ["both"] * 3
    assert "by" not in animation.with_voices(lines(), PLAIN)[0]


def test_singers_drawn_before_are_used_again(client, engine, duet, monkeypatch):
    asked, shade, place = [], itertools.count(1), ["A brick hall in amber light."]

    async def gemma(owner, prompt, **_):
        if "SHOT" in prompt:
            return "\n".join(f"SHOT {n}: Close-up of a rope" for n in re.findall(r"^- SHOT (\d+)", prompt, re.M))
        return f"{place[0]}\nSinger: a woman in a blue coat.\nOn stage: no\nPeople: none.\nverse: It starts.\nchorus: It grows."

    async def draw(tag, prompt, refs, **_):
        if tag.startswith("ang"):
            asked.append(len(refs))
        return artwork.png_bytes(np.full((16, 16, 4), next(shade), dtype=np.uint8)), "a painter"

    monkeypatch.setattr(jobs, "gemma_text", gemma)
    monkeypatch.setattr(artwork, "gemma_ready", lambda: True)
    monkeypatch.setattr(artwork, "flux2_ref_ready", lambda: True)
    monkeypatch.setattr(video, "draw_still", draw)
    man, woman = ("u:" + artwork.add_to_pool(artwork.png_bytes(np.full((24, 24, 4), v, dtype=np.uint8)), "p", kind="portrait") for v in (40, 120))
    kept = lambda: animation.load_settings(duet["id"])["ltx_singer_angles"]      # noqa: E731
    cast = lambda: {k: [(animation.parts_dir(duet["id"], "square-full") / n).read_bytes() for n in v]      # noqa: E731
                    for k, v in animation.load_parts_plan(duet["id"], "square-full")["singers"].items()}

    def make(look):
        asked.clear()
        run(client, duet, "quick", who="picture", singer=man, singer_2=woman, look=look, format="square")
        return len(asked)

    first = make("live")
    angles, theirs = kept(), cast()
    assert first >= 6 and len(angles) == 3 and woman in theirs
    assert make("live") == 0 and kept() == angles and cast() == theirs, "the same place and look"
    assert make("neon") == first and kept() != angles
    assert make("live") == 0 and kept() == angles and cast() == theirs, "back to the look before"
    place[0] = "A long pier at dawn."
    assert make("live") == first and kept() != angles
    # asked for by hand, they are new ones, and those are the ones used from then on
    asked.clear()
    run(client, duet, "singer-angles", singer=man, format="square")
    assert len(asked) == 3 and make("live") <= first - 6 and len(kept()) == 3
    # one deleted by hand is not brought back
    assert client.delete(f"/api/art/uploads/{kept()[0][2:]}?take_id={duet['id']}&force=true").status_code == 200
    animation.save_settings(duet["id"], {**animation.load_settings(duet["id"]), "ltx_singer_angles": []})
    assert make("live") >= 3
    sets = animation.folder(duet["id"]) / "singers"
    assert len(list(sets.glob("*.json"))) <= video.SINGER_SETS_KEPT and not list(sets.glob("*.part"))


def test_the_second_singer_is_not_one_of_the_first_ones_pictures():
    """Picked as another picture of the singer and then as the second one, they were blended into the first."""
    man, woman, side = "u:deadbeef01234567", "u:deadbeef01234568", "u:deadbeef01234569"
    kept = animation.clean_settings({"ltx_singer": man, "ltx_singer_2": woman, "ltx_singer_photos": [woman, side], "ltx_singer_angles": [side, woman]})
    assert kept["ltx_singer_photos"] == kept["ltx_singer_angles"] == [side] and kept["ltx_singer_2"] == woman
    alone = animation.clean_settings({"ltx_singer": man, "ltx_singer_photos": [woman, side], "ltx_singer_angles": [side, woman]})
    assert alone["ltx_singer_photos"] == [woman, side] and alone["ltx_singer_angles"] == [side, woman]


@pytest.mark.parametrize("two", [False, True])
def test_a_story_says_whether_it_was_written_for_two_singers(client, engine, unmarked, monkeypatch, two):
    """So the page can say when a second singer was added after it; and that alone does not make a video out of date."""
    async def told(*_, **__):
        return {"fill": {"place": "A quay", "people": "", "singer": "", "sections": {}}, "director_cuts": {}, "on_stage": "", "film": ""}
    monkeypatch.setattr(video, "write_storyline", told)
    monkeypatch.setattr(artwork, "gemma_ready", lambda: True)
    man, woman = ("u:" + artwork.add_to_pool(artwork.png_bytes(np.full((40, 40, 4), v, dtype=np.uint8)), "p", kind="portrait") for v in (200, 120))
    r = client.post(f"/api/takes/{unmarked['id']}/animation/quick", json={"who": "picture", "singer": man, "singer_2": woman if two else "",
                                                                         "voice": "", "look": "love", "format": "square", "stop_at": "story"})
    assert r.status_code == 200, r.text
    asyncio.run(video.jobs.run_animation(r.json()["job"]["id"]))
    now = animation.load_settings(unmarked["id"])
    assert now["ltx_told_two"] is two and now["ltx_board"]["place"] == "A quay"
    assert animation.out_of_date({"settings": {**now, "ltx_told_two": not two}}, now) == {"stale": False, "new_story": False}


def test_two_singers_of_a_song_that_marks_nobody_sing_what_is_heard(client, engine, unmarked, monkeypatch):
    """The voice is separated before the story is written, which is told who sings each part."""
    listened, told = [], []

    async def draw(tag, words, refs, **_):
        return artwork.png_bytes(np.full((40, 40, 4), 90, dtype=np.uint8)), "me"

    async def alone(take, staged, job):
        listened.append("story" if not told else "shots")
        vocal, stat = animation.folder(take["id"]) / "vocal.flac", Path(take["audio_path"]).stat()
        vocal.parent.mkdir(parents=True, exist_ok=True)
        parts = "+".join(f"0.4*sin(2*PI*{f}*t)*between(t,{a},{b})" for f, (_, a, b) in zip((130, 140, 135, 280, 262, 290), LINES))
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"aevalsrc='{parts}':s=16000:d={LINES[-1][2] + 1}", str(vocal)], check=True)
        (animation.folder(take["id"]) / "vocal.json").write_text(json.dumps({"stamp": [stat.st_size, stat.st_mtime_ns], "model": "bs_roformer"}))
        return vocal

    async def gemma(take_id, ask, **_):
        told.append(ask if isinstance(ask, str) else json.dumps(ask))
        raise RuntimeError("no story")

    monkeypatch.setattr(video, "draw_still", draw)
    monkeypatch.setattr(video, "lead_vocal", alone)
    monkeypatch.setattr(artwork, "flux2_ref_ready", lambda: True)
    monkeypatch.setattr(artwork, "gemma_ready", lambda: True)
    monkeypatch.setattr(video.jobs, "gemma_text", gemma)
    man, woman = ("u:" + artwork.add_to_pool(artwork.png_bytes(np.full((40, 40, 4), v, dtype=np.uint8)), "p", kind="portrait")
                  for v in (200, 120))
    url = f"/api/takes/{unmarked['id']}/animation"
    assert client.get(url).json()["voices"][1] == "" and client.get(url).json()["add_singer"] is True
    r = client.post(url + "/quick", json={"who": "picture", "singer": man, "singer_2": woman, "voice": "male", "look": "story", "format": "square"})
    assert r.status_code == 200, r.text
    asyncio.run(video.jobs.run_animation(r.json()["job"]["id"]))
    assert listened[0] == "story" and any("male singer" in x and "female singer" in x for x in told)
    run(client, unmarked, settings=settings(ltx_singer=man, ltx_singer_2=woman, ltx_cutaways="none"))
    singing = [p for p in animation.load_parts_plan(unmarked["id"], "square-full")["parts"] if p["camera"] == "singer"]
    whose = lambda n: {p["singer"] for p in singing if p["at"] < LINES[n][2] - 1 and p["until"] > LINES[n][1] + 1}      # noqa: E731
    assert whose(0) == whose(1) == whose(2) == {man} and whose(3) == whose(4) == whose(5) == {woman}
    # and with the second one taken out there is one singer, as before
    assert client.post(url + "/quick", json={"who": "picture", "singer": man, "singer_2": "", "voice": "", "look": "keep", "format": "square"}).status_code == 200
    assert animation.load_settings(unmarked["id"])["ltx_singer_2"] == "" and video._duo(video._take(unmarked["id"]), animation.load_settings(unmarked["id"])) == ()


def test_a_line_with_no_cue_is_given_to_the_voice_that_is_heard(client, duet):
    """A last chorus with no marker went to the main singer, though it was the other who sang it."""
    from app.db import execute
    words = DUET.replace("[both vocals]\n", "").rsplit("[male vocal]\n", 1)[0] + "stay with me a while"
    execute("UPDATE takes SET lyrics = ? WHERE id = ?", (words, duet["id"]))
    audio = Path(duet["audio_path"])
    forced_align.save_sync(audio, video.library.sung_words("song", words), {"lines": [
        {"text": t, "start": a, "end": b, "section": "verse 1" if n < 3 else "chorus 1", "words": []} for n, (t, a, b) in enumerate(LINES)]})
    who = lambda: [ln["by"] for ln in video.song_of(video._take(duet["id"])).lines]      # noqa: E731
    asyncio.run(video.hear_voices(video._take(duet["id"])))      # no voice by itself yet
    assert who() == ["lead", "lead", "second", "lead", "lead", "lead"]

    def sung(*hz):
        vocal = animation.folder(duet["id"]) / "vocal.flac"
        vocal.parent.mkdir(parents=True, exist_ok=True)
        parts = "+".join(f"0.4*sin(2*PI*{f}*t)*between(t,{a},{b})" for f, (_, a, b) in zip(hz, LINES) if f)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"aevalsrc='{parts}':s=16000:d={LINES[-1][2] + 1}", str(vocal)], check=True)
        stat = audio.stat()
        (animation.folder(duet["id"]) / "vocal.json").write_text(json.dumps({"stamp": [stat.st_size, stat.st_mtime_ns], "model": "bs_roformer"}))
        asyncio.run(video.hear_voices(video._take(duet["id"])))
        return who()

    assert sung(130, 140, 280, 262, 135, 290) == ["lead", "lead", "second", "second", "lead", "second"]
    # what the lyrics say wins over what is heard; two voices too near each other are not told apart, and nor is silence
    assert sung(290, 130, 280, 262, 135, 290)[:3] == ["lead", "lead", "second"]
    assert sung(240, 250, 262, 262, 240, 290) == sung(130, 140, 280, 0, 0, 0) == ["lead", "lead", "second", "lead", "lead", "lead"]

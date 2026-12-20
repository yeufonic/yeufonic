"""Animated covers (#86): the score's timing for the engine's node, the settings kept per take, what is queued,
and the video a Save hands over."""
import json
import subprocess
import time

from app import animation, artwork, jobs

from conftest import make_take, tone

SCORE = """X:1
T:
M:2/4
L:1/16
Q:1/4=88
V: Vocal clef=treble name="Vocal Melody" snm="Vocal"
V: Ins clef=treble name="Ins Melody" snm="Inst."
K:G
% intro
V: Vocal
"G"z8|"G"z8|"C"z8|"C"z8|
V: Ins
G2G3GGG|G2G3GG2|G2G3GGG|z2c3GG2|
% verse
V: Vocal
"G"G4d4|"G"BA3G4|"G"z8|"G"z4B2de-|
V: Ins
Z4|
% outro
V: Vocal
"G"G2z6|"G"z8|
V: Ins
Z2|
"""

PNG = bytes.fromhex("89504e470d0a1a0a0000000d4948445200000001000000010806000000"
                    "1f15c4890000000d49444154789c6360f8cfc0f01f0005000201e2f0d37a0000000049454e44ae426082")


def test_the_scores_tempo_bars_and_sections_give_the_timing():
    got = animation.timing_of(SCORE)
    bar = 2 * 60 / 88
    assert got["beats_per_bar"] == 2 and round(got["bpm"]) == 88 and got["bars"] == 10
    assert [s["name"] for s in got["sections"]] == ["intro", "verse", "outro"]
    assert [round(s["start"], 3) for s in got["sections"]] == [0, round(4 * bar, 3), round(8 * bar, 3)]
    # a multi-bar rest in the first voice counts as its bars; a take without a score has no timing
    assert animation.timing_of(SCORE.replace('"G"G2z6|"G"z8|', "Z2|"))["bars"] == 10
    assert animation.timing_of("") == {}


def test_six_eight_counts_its_bars_in_dotted_beats():
    got = animation.timing_of("X:1\nM:6/8\nL:1/8\nQ:3/8=60\nK:C\nV: Vocal\nabc def|abc def|\n")
    assert got["beats_per_bar"] == 2 and abs(got["bar_seconds"] - 2.0) < 1e-6


def test_settings_are_kept_within_their_limits(client):
    take = make_take()
    got = client.put(f"/api/takes/{take['id']}/animation/settings", json={
        "motion": 400, "camera": "spin", "story": "shots", "shot_bars": 3, "transition": "flash",
        "elements": [{"kind": "snow", "amount": 70}, {"kind": "snow", "amount": 10}, {"kind": "lasers", "amount": 90}],
        "pictures": ["ok-id", "../bad"]}).json()["settings"]
    assert got["motion"] == 100 and got["camera"] == "drift" and got["story"] == "shots"
    assert got["shot_bars"] == 0 and got["transition"] == "flash"
    assert got["elements"] == [{"kind": "snow", "amount": 70}] and got["pictures"] == ["ok-id"]
    assert client.get(f"/api/takes/{take['id']}/animation").json()["settings"] == got


def test_a_take_without_a_picture_or_an_engine_node_cannot_be_animated(client, monkeypatch):
    take = make_take(abc=SCORE)
    info = client.get(f"/api/takes/{take['id']}/animation").json()
    assert info["available"] is False and info["has_picture"] is False and info["timing"]["bars"] == 10
    assert client.post(f"/api/takes/{take['id']}/animation/render", json={}).status_code == 409
    artwork.art_dir().mkdir(parents=True, exist_ok=True)
    artwork.png_path(take["id"]).write_bytes(PNG)
    got = client.post(f"/api/takes/{take['id']}/animation/render", json={})
    assert got.status_code == 409 and "ComfyUI" in got.json()["detail"]


def test_a_render_is_queued_in_the_gpu_lane_with_the_covers_text(client, monkeypatch):
    monkeypatch.setitem(jobs.ENGINE.options, "animate", True)
    take = make_take(abc=SCORE)
    artwork.art_dir().mkdir(parents=True, exist_ok=True)
    artwork.png_path(take["id"]).write_bytes(PNG)
    got = client.post(f"/api/takes/{take['id']}/animation/render", json={
        "format": "vertical", "length": "clip", "clip_seconds": 15, "settings": {"motion": 10},
        "text_png": "data:image/png;base64," + __import__("base64").b64encode(PNG).decode(), "box": [0.1, 0.1, 0.8, 0.8]})
    assert got.status_code == 200
    job = got.json()["job"]
    assert job["state"] == "queued" and job["format"] == "vertical" and job["length"] == "clip"
    assert jobs.QUEUE.get_nowait() == {"kind": "animate", "id": job["id"]}
    assert animation.text_path(take["id"]).read_bytes() == PNG
    assert animation.load_settings(take["id"])["motion"] == 10
    # one at a time for a take
    assert client.post(f"/api/takes/{take['id']}/animation/render", json={}).status_code == 409
    # the spec the node is sent: a clip of 15 seconds, the loudest found by the node, at vertical size
    spec = animation.spec_for(animation.JOBS[job["id"]], dict(take), {"audio": "a.flac", "pictures": ["p.png"], "text": "t.png"})
    assert (spec["width"], spec["height"]) == (1080, 1920) and spec["length"] == 15.0 and spec["start"] is None
    assert spec["box"] == [0.1, 0.1, 0.8, 0.8] and spec["timing"]["bars"] == 10
    # Stop takes it out before the lane reaches it
    assert client.post(f"/api/takes/{take['id']}/animation/cancel").json()["job"]["state"] == "cancelled"


def test_the_video_save_can_hand_over_the_animation(client, tmp_path):
    take = make_take(title="Moving Picture", audio_path=str(tone(tmp_path / "take.flac", 1.0)))
    artwork.art_dir().mkdir(parents=True, exist_ok=True)
    artwork.png_path(take["id"]).write_bytes(PNG)
    body = {"format": "mp4", "animated": True}
    token = client.post(f"/api/takes/{take['id']}/prepare-download", json=body).json()["token"]
    for _ in range(100):
        state = client.get(f"/api/downloads/{token}").json()
        if state["state"] != "working":
            break
        time.sleep(0.05)
    assert state["state"] == "failed" and "no animation" in state["error"]

    # a whole-song render kept for the take is what the video becomes
    folder = animation.folder(take["id"])
    folder.mkdir(parents=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "color=s=64x64:d=1", "-c:v", "libx264",
                    "-pix_fmt", "yuv420p", str(tmp_path / "silent.mp4")], check=True)
    from app import library
    library.animation_copy(tmp_path / "silent.mp4", tmp_path / "take.flac", folder / "square-full.mp4", "Moving Picture",
                           None, 0.0, 1.0, True)
    (folder / "square-full.json").write_text(json.dumps({"format": "square", "length": "full"}))
    assert [r["name"] for r in client.get(f"/api/takes/{take['id']}/animation").json()["renders"]] == ["square-full"]
    token = client.post(f"/api/takes/{take['id']}/prepare-download", json=body).json()["token"]
    for _ in range(100):
        state = client.get(f"/api/downloads/{token}").json()
        if state["state"] != "working":
            break
        time.sleep(0.05)
    got = client.get(f"/api/downloads/{token}/file")
    assert got.content == (folder / "square-full.mp4").read_bytes()
    streams = subprocess.run(["ffprobe", "-v", "quiet", "-show_entries", "stream=codec_type", "-of", "csv=p=0",
                              str(folder / "square-full.mp4")], capture_output=True, text=True).stdout.split()
    assert sorted(streams) == ["audio", "video"]
    # and deleting the take takes its animations with it
    artwork.forget(take["id"])
    assert not folder.exists()


def test_the_storyboards_place_only_line_is_read_as_no_people():
    from app import animation
    assert animation.story_shots_of("Story shots: the place only, no people.") == "place"
    assert animation.story_shots_of("Story shots: the singer too.") == "singer"
    assert animation.story_shots_of("Story shots: other people.") == "people"


def test_a_shot_with_no_one_in_it_leaves_out_the_lines_about_someone():
    from app import animation
    what = ("Rolling hills at dusk. The singer walks along the wall as the camera follows her. "
            "A drone shot sweeps over the scene.")
    shot = animation.story_prompt(what, True)
    assert "singer" not in shot and "follows her" not in shot
    assert shot.startswith("Rolling hills at dusk. A drone shot sweeps over the scene.")
    assert "The singer walks" in animation.story_prompt(what, False, "singer")


def test_concat_ltx_clips_joins_chained_shots_and_xfade_transitions(tmp_path):
    """Chained shots (concat) before and after xfade transitions keep constant frame rate and exact duration."""
    clips = []
    colors = ["red", "blue", "green", "yellow", "purple"]
    for idx, col in enumerate(colors):
        p = tmp_path / f"p{idx:03d}.mp4"
        subprocess.run(
            ["ffmpeg", "-v", "error", "-y", "-f", "lavfi",
             "-i", f"color=c={col}:s=128x72:r=24:d=2.041667",
             "-frames:v", "49", "-c:v", "libx264", "-pix_fmt", "yuv420p", str(p)],
            check=True,
        )
        clips.append(p)
    # Scene 0: clip 0 (49f) + chained clip 1 (48f) = 97f
    # Scene 1 (fade, ov=12): clip 2 (49f) -> 97 + 49 - 12 = 134f
    # Scene 2 (fadeblack, ov=12): clip 3 (49f) + chained clip 4 (48f) = 97f -> 134 + 97 - 12 = 219f
    plan = [
        {"frames": 49, "new": True, "transition": "cut", "overlap": 0},
        {"frames": 49, "new": False, "transition": "cut", "overlap": 0},
        {"frames": 49, "new": True, "transition": "fade", "overlap": 12},
        {"frames": 49, "new": True, "transition": "fadeblack", "overlap": 12},
        {"frames": 49, "new": False, "transition": "cut", "overlap": 0},
    ]
    expected_frames = 49 + 48 + 49 - 12 + 49 - 12 + 48
    out = tmp_path / "silent.mp4"
    jobs._concat_ltx_clips(clips, plan, 128, 72, expected_frames / 24.0, out)
    assert out.is_file() and out.stat().st_size > 0
    probe = subprocess.run(
        ["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v:0",
         "-show_entries", "stream=nb_read_frames,r_frame_rate,width,height",
         "-of", "json", str(out)],
        check=True, capture_output=True, text=True,
    )
    info = json.loads(probe.stdout)["streams"][0]
    assert info["width"] == 128 and info["height"] == 72
    assert info["r_frame_rate"] == "24/1"
    assert abs(int(info["nb_read_frames"]) - expected_frames) <= 1


def test_parts_state_stays_resumable_when_all_shots_finished_without_final_mp4(client):
    take = make_take()
    pdir = animation.parts_dir(take["id"], "landscape-full")
    pdir.mkdir(parents=True)
    (pdir / "p000.mp4").write_bytes(b"mp4data")
    animation.save_parts_plan(take["id"], "landscape-full", {
        "format": "landscape", "length": "full", "seconds": 5.0,
        "parts": [{"index": 0, "at": 0.0, "until": 5.0, "frames": 121, "camera": "story", "new": True,
                   "clip": "p000.mp4", "thumb": "p000.jpg", "done": True}],
    })
    st = animation.parts_state(take["id"], "landscape-full")
    assert st["done"] == 1 and st["total"] == 1
    assert st["complete"] is False and st["resumable"] is True
    (animation.folder(take["id"]) / "landscape-full.mp4").write_bytes(b"final")
    st2 = animation.parts_state(take["id"], "landscape-full")
    assert st2["complete"] is True and st2["resumable"] is False


def test_ltx_plan_cutaways_cap_consecutive_singer_shots_and_open_chorus_on_singer(client):
    take = make_take()
    artwork.art_dir().mkdir(parents=True, exist_ok=True)
    artwork.png_path(take["id"]).write_bytes(PNG)
    sections = [{"name": "verse", "start": 0.0}, {"name": "chorus", "start": 40.0}]
    lines = [{"start": i * 6.0 + 0.5, "end": i * 6.0 + 5.2, "text": f"line {i}"} for i in range(14)]

    def max_consec(plan):
        cur = mx = 0
        for p in plan:
            if p["camera"] == "singer":
                cur += 1
                mx = max(mx, cur)
            else:
                cur = 0
        return mx

    plan_some = animation.ltx_plan(take["id"], {"ltx_cutaways": "some", "ltx_singer": "u:deadbeef01234567"},
                                   sections, 0.0, 84.0, lines)
    assert max_consec(plan_some) <= 2
    assert any(p["camera"] == "away" for p in plan_some)
    # First shot starting at/after the chorus boundary (40s) opens on the singer
    chorus_first = next(p for p in plan_some if p["at"] >= 39.0)
    assert chorus_first["camera"] == "singer" and chorus_first["new"] is True
    # Portrait-anchored singer prompt avoids camera push-ins and locks clothing/identity
    singer_prompts = [p["prompt"] for p in plan_some if p["camera"] == "singer"]
    assert all("pushes in" not in pr.lower() for pr in singer_prompts)
    assert all("clothing" in pr.lower() and "reference image" in pr.lower() for pr in singer_prompts)

    plan_many = animation.ltx_plan(take["id"], {"ltx_cutaways": "many"}, sections, 0.0, 84.0, lines)
    assert max_consec(plan_many) <= 1

    plan_none = animation.ltx_plan(take["id"], {"ltx_cutaways": "none"}, sections, 0.0, 84.0, lines)
    assert not any(p["camera"] == "away" for p in plan_none)


def test_ltx_graph_wires_latent_guide_and_crop_in_standard_draft_and_upgrade_modes():
    g_std = animation.ltx_graph("start.png", "a.wav", "prompt", 768, 768, 121, 7, "clip",
                                strength=0.85, quality="standard", guide_image="portrait.png")
    assert g_std["ga1"]["class_type"] == "LTXVAddLatentGuide"
    assert g_std["ga1"]["inputs"]["latent_idx"] == -1
    assert g_std["gc1"]["class_type"] == "LTXVCropGuides"
    assert g_std["40"]["inputs"]["samples"] == ["gc1", 2]
    assert g_std["ga2"]["class_type"] == "LTXVAddLatentGuide"
    assert g_std["ga2"]["inputs"]["latent_idx"] == -1
    assert g_std["gc2"]["class_type"] == "LTXVCropGuides"
    assert g_std["48"]["inputs"]["samples"] == ["gc2", 2]

    assert animation.ltx_sizes_for("square", "draft") == (384, 384)
    assert animation.ltx_sizes_for("landscape", "draft") == (512, 288)
    assert animation.ltx_sizes_for("vertical", "draft") == (288, 512)
    assert animation.clean_settings({"ltx_quality": "fast"})["ltx_quality"] == "draft"

    g_draft = animation.ltx_graph("start.png", "a.wav", "prompt", 384, 384, 121, 7, "clip",
                                  strength=0.85, quality="draft", guide_image="portrait.png",
                                  save_latent="ltx-tok-0-s1")
    assert g_draft["ga1"]["class_type"] == "LTXVAddLatentGuide"
    assert g_draft["gc1"]["class_type"] == "LTXVCropGuides"
    assert g_draft["48"]["inputs"]["samples"] == ["gc1", 2]
    assert g_draft["50"]["class_type"] == "YeufonicSaveLatent"
    assert g_draft["50"]["inputs"]["video_latent"] == ["gc1", 2]
    assert g_draft["50"]["inputs"]["audio_latent"] == ["38", 1]
    assert g_draft["50"]["inputs"]["name"] == "ltx-tok-0-s1"
    assert "40" not in g_draft and "ga2" not in g_draft

    g_up = animation.ltx_upgrade_graph("ltx-tok-0-s1.pt", "start.png", "prompt", 768, 768, 7, "clip-hq",
                                       cond_name="c-tok-0", guide_image="portrait.png")
    assert g_up["6"]["class_type"] == "YeufonicLoadLatent"
    assert g_up["6"]["inputs"]["name"] == "ltx-tok-0-s1.pt"
    assert g_up["20"]["class_type"] == "YeufonicLoadCond"
    assert g_up["40"]["class_type"] == "LTXVLatentUpsampler"
    assert g_up["40"]["inputs"]["samples"] == ["6", 0]
    assert g_up["41"]["inputs"]["strength"] == 1.0
    assert g_up["ga2"]["class_type"] == "LTXVAddLatentGuide"
    assert g_up["42"]["inputs"]["audio_latent"] == ["6", 1]
    assert g_up["gc2"]["class_type"] == "LTXVCropGuides"
    assert g_up["48"]["inputs"]["samples"] == ["gc2", 2]
    assert "12" not in g_up and "13" not in g_up and "30" not in g_up


def test_draft_parts_state_and_upgrade_endpoint(client, monkeypatch):
    monkeypatch.setitem(jobs.ENGINE.options, "ltx", True)
    take = make_take()
    pdir = animation.parts_dir(take["id"], "square-full")
    pdir.mkdir(parents=True)
    (pdir / "p000.mp4").write_bytes(b"draft0")
    (pdir / "p000-s1.pt").write_bytes(b"lat0")
    (pdir / "p001.mp4").write_bytes(b"draft1")
    (pdir / "p001-s1.pt").write_bytes(b"lat1")
    animation.save_parts_plan(take["id"], "square-full", {
        "format": "square", "length": "full", "quality": "draft", "seconds": 10.0,
        "parts": [
            {"index": 0, "at": 0.0, "until": 5.0, "frames": 121, "camera": "story", "new": True,
             "clip": "p000.mp4", "thumb": "p000.jpg", "latent": "p000-s1.pt", "done": True, "quality": "draft"},
            {"index": 1, "at": 5.0, "until": 10.0, "frames": 121, "camera": "singer", "new": True,
             "clip": "p001.mp4", "thumb": "p001.jpg", "latent": "p001-s1.pt", "done": False, "quality": "draft"},
        ],
    })
    st_inc = animation.parts_state(take["id"], "square-full")
    assert st_inc["can_upgrade"] is False and st_inc["resumable"] is True
    assert client.post(f"/api/takes/{take['id']}/animation/upgrade", json={"name": "square-full"}).status_code == 409

    # Mark second draft shot done + final draft mp4 written -> upgradeable
    plan = animation.load_parts_plan(take["id"], "square-full")
    plan["parts"][1]["done"] = True
    animation.save_parts_plan(take["id"], "square-full", plan)
    (animation.folder(take["id"]) / "square-full.mp4").write_bytes(b"draft-full")
    st_ready = animation.parts_state(take["id"], "square-full")
    assert st_ready["can_upgrade"] is True and st_ready["has_latents"] is True and st_ready["hq_done"] == 0

    res = client.post(f"/api/takes/{take['id']}/animation/upgrade", json={"name": "square-full"})
    assert res.status_code == 200
    job = res.json()["job"]
    assert job["upgrade_name"] == "square-full" and job["state"] == "queued"
    assert jobs.QUEUE.get_nowait() == {"kind": "animate", "id": job["id"]}
    animation.JOBS.pop(job["id"], None)

    # Partial upgrade (shot 0 HQ, shot 1 still Draft) remains upgradeable with hq_done=1
    plan["upgrading"] = True
    plan["parts"][0]["quality"] = "standard"
    animation.save_parts_plan(take["id"], "square-full", plan)
    st_mid = animation.parts_state(take["id"], "square-full")
    assert st_mid["can_upgrade"] is True and st_mid["upgrading"] is True and st_mid["hq_done"] == 1

    # All shots HQ -> no longer upgradeable
    plan["quality"] = "standard"
    plan.pop("upgrading", None)
    plan["parts"][1]["quality"] = "standard"
    animation.save_parts_plan(take["id"], "square-full", plan)
    st_hq = animation.parts_state(take["id"], "square-full")
    assert st_hq["can_upgrade"] is False and st_hq["hq_done"] == 2
    assert client.post(f"/api/takes/{take['id']}/animation/upgrade", json={"name": "square-full"}).status_code == 409


def test_storyboard_expression_options_include_neutral():
    for expr in ("neutral", "heartfelt", "tender", "wistful", "joyful", "playful", "fierce", "brooding"):
        assert expr in animation.EXPRESSIONS
        perf, got_expr, frame = animation.performance_of(f"Performance: move, {expr}, mixed framing.")
        assert (perf, got_expr, frame) == ("move", expr, "mixed")
        prompt = animation.singer_prompt("hello world", "a singer", expr=expr)
        assert animation.SINGER_FACES[expr] in prompt


def test_state_reports_running_video_job_with_take_id_even_between_shots(client):
    take = make_take(title="Neon Skyline")
    job = animation.new_job(take["id"], preview=False, fmt="landscape", length="full",
                            clip_seconds=30.0, start=None, settings={"engine": "ltx"})
    job.update(state="running", started=time.time() - 12.0, progress=0.35,
               stage="Making shot 4 of 12", parts_done=3, parts=12)
    try:
        st = client.get("/api/state").json()
        cur = st["current"]
        assert cur["kind"] == "animate"
        assert cur["take_id"] == take["id"]
        assert cur["title"] == "Neon Skyline"
        assert cur["parts"] == [3, 12]
        assert cur["progress"] == 0.35
        assert cur["label"] == "Making shot 4 of 12"
        assert st["queue"][0]["kind"] == "animate"
        assert st["queue"][0]["take_id"] == take["id"]
    finally:
        animation.JOBS.pop(job["id"], None)

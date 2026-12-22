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
    assert all("attire" in pr.lower() and "reference image" in pr.lower() for pr in singer_prompts)

    plan_many = animation.ltx_plan(take["id"], {"ltx_cutaways": "many"}, sections, 0.0, 84.0, lines)
    assert max_consec(plan_many) <= 2
    assert sum(1 for p in plan_many if p["camera"] == "away") >= 2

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


def test_chained_singer_shots_skip_conflicting_preframe_guide_and_cap_hops():
    """Chained singer shots (new=False) must NOT attach a differently-framed portrait at latent_idx=-1
    (which collides with frame 0's end-frame in 3D RoPE attention and corrupts frames 1..8), and
    long singer stretches with cutaways='none' cap chained hops to 1 before re-anchoring cleanly."""
    from pathlib import Path
    jobs_src = (Path(__file__).resolve().parent.parent / "app" / "jobs.py").read_text(encoding="utf-8")
    assert "guide_image = await _get_singer_portrait()" not in jobs_src
    assert "ltx-{token}-rr-g{idx}" not in jobs_src

    take = make_take()
    lines = [{"start": float(i * 4), "end": float(i * 4 + 3.5), "text": f"line {i}"} for i in range(10)]
    sections = [{"name": "verse 1", "start": 0.0, "end": 40.0}]
    settings = animation.clean_settings({"engine": "ltx", "ltx_cutaways": "none", "ltx_pacing": "quick",
                                         "ltx_singer": "u:fake"})
    parts = animation.ltx_plan(take["id"], settings, sections, 0.0, 40.0, lines)
    singer_parts = [p for p in parts if p["camera"] == "singer"]
    assert len(singer_parts) >= 4
    consec_chained = 0
    for p in singer_parts:
        if p["new"]:
            consec_chained = 0
        else:
            consec_chained += 1
            assert consec_chained <= 1, f"chained singer hops exceeded 1: {[(x['at'], x['new']) for x in singer_parts]}"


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


def test_flux2_reference_picture_graph_chains_refs(monkeypatch):
    from app import artwork
    monkeypatch.setitem(jobs.ENGINE.options, "flux2_ref", True)
    monkeypatch.setitem(jobs.ENGINE.options, "klein", {
        "4b": ("flux-2-klein-4b-fp8.safetensors", "qwen_3_4b.safetensors"),
        "9b": ("flux-2-klein-9b-fp8.safetensors", "qwen_3_8b.safetensors"),
    })
    assert artwork.flux2_ref_ready() is True
    assert artwork.flux2_ref_files() == ("flux-2-klein-9b-fp8.safetensors", "qwen_3_8b.safetensors")

    g1 = artwork.reference_picture_graph("close-up portrait", ["ref0.png"], seed=42, prefix="t1", width=1152, height=640)
    assert g1["1"]["inputs"]["unet_name"] == "flux-2-klein-9b-fp8.safetensors"
    assert g1["r0l"]["inputs"]["image"] == "ref0.png"
    assert g1["r0s"]["class_type"] == "ImageScaleToTotalPixels"
    assert g1["r0p"]["class_type"] == "ReferenceLatent"
    assert g1["r0p"]["inputs"]["conditioning"] == ["4", 0]
    assert g1["r0n"]["inputs"]["conditioning"] == ["5", 0]
    assert g1["10"]["inputs"]["positive"] == ["r0p", 0]
    assert g1["10"]["inputs"]["negative"] == ["r0n", 0]
    assert g1["6"]["inputs"]["width"] == 1152 and g1["6"]["inputs"]["height"] == 640

    g2 = artwork.reference_picture_graph("two refs", ["world.png", "singer.png"], seed=7, prefix="t2")
    assert g2["r1p"]["inputs"]["conditioning"] == ["r0p", 0]
    assert g2["r1n"]["inputs"]["conditioning"] == ["r0n", 0]
    assert g2["10"]["inputs"]["positive"] == ["r1p", 0]
    assert g2["10"]["inputs"]["negative"] == ["r1n", 0]


def test_multi_angle_singer_section_keyframes_and_broll_prompts():
    a1, a2, a3, a4 = (f"u:{i:016x}" for i in range(1, 5))
    a5, a6, a7, a8 = (f"u:{i:016x}" for i in range(5, 9))
    kf1, kf2 = "u:aaaaaaaaaaaaaaaa", "u:bbbbbbbbbbbbbbbb"
    s = animation.clean_settings({
        "engine": "ltx",
        "ltx_singer": a1,
        "ltx_singer_angles": [a1, a2, a3, a2, a4, a5, a6, a7, a8],
        "ltx_section_pics": {"Chorus 1": kf1, "Bridge": kf2, "bad": "invalid/../../path"},
        "ltx_cutaways": "many",
        "ltx_pacing": "quick",
    })
    assert s["ltx_singer_angles"] == [a2, a3, a4, a5, a6, a7]
    assert s["ltx_section_pics"] == {"chorus 1": kf1, "bridge": kf2}

    take = make_take()
    sections = [
        {"name": "verse 1", "start": 0.0, "end": 12.0},
        {"name": "chorus 1", "start": 12.0, "end": 26.0},
        {"name": "bridge", "start": 26.0, "end": 36.0},
    ]
    lines = [
        {"start": 0.5, "end": 5.5, "text": "walking through the quiet rain"},
        {"start": 6.0, "end": 11.5, "text": "neon signs flicker on wet stone"},
        {"start": 12.5, "end": 18.0, "text": "turn the lights up to the sky"},
        {"start": 18.5, "end": 25.0, "text": "hear the thunder rolling by"},
    ]
    parts = animation.ltx_plan(take["id"], s, sections, 0.0, 36.0, lines)
    singer_angles_used = {p.get("singer_angle_idx") for p in parts if p["camera"] == "singer"}
    assert len(singer_angles_used) >= 2, f"expected multi-angle rotation, got {singer_angles_used}"

    bridge_parts = [p for p in parts if p.get("section_cue") == "bridge"]
    assert bridge_parts and bridge_parts[0].get("picture") == kf2
    # Section keyframes must NOT be recycled onto repeated shots inside the same section
    assert all(p.get("picture") != kf2 for p in bridge_parts[1:])

    chorus_aways = [p for p in parts if p.get("section_cue") == "chorus 1" and p["camera"] == "away"]
    assert chorus_aways and chorus_aways[0].get("picture") == kf1
    assert all(p.get("picture") != kf1 for p in chorus_aways[1:])

    # Cutaway B-roll preserves human action when who != 'place', strips people when who == 'place'
    raw = "A silhouette of a woman walks across the wet bridge. Rain ripples in a puddle."
    broll_singer = animation.story_prompt(raw, sung=True, who="singer")
    assert "silhouette" in broll_singer and "never facing the camera" in broll_singer
    assert animation.WORLD_CONSISTENCY in broll_singer
    broll_place = animation.story_prompt(raw, sung=True, who="place")
    assert "woman" not in broll_place and "Rain ripples" in broll_place and "no people" in broll_place.lower()


def test_storyline_request_inlines_lyrics_and_handles_instrumentals():
    from app import llm
    vocal_sections = [
        {"cue": "intro", "start": 0.0, "end": 10.0, "sung": False, "words": ""},
        {"cue": "verse 1", "start": 10.0, "end": 30.0, "sung": True, "words": "silver train rolling through the fog"},
    ]
    req_vocal = llm.storyline_request(
        "A foggy railway station at blue hour.", "Night Train", "indie rock",
        "[verse]\nsilver train rolling through the fog", vocal_sections, board={"who": "singer"}
    )
    assert 'lyrics sung here: "silver train rolling through the fog"' in req_vocal
    assert "—" not in req_vocal
    assert "NARRATIVE & LYRIC SPIRIT" in req_vocal
    assert "Second line: 'Singer: '" in req_vocal
    assert llm.tidy_storyline("Line 1: Late summer suburbia.\nLine 2: Singer: man in denim.") == "Late summer suburbia.\nSinger: man in denim."

    inst_sections = [
        {"cue": "part 1", "start": 0.0, "end": 20.0, "sung": False, "words": ""},
        {"cue": "part 2", "start": 20.0, "end": 45.0, "sung": False, "words": ""},
    ]
    req_inst = llm.storyline_request(
        "Sunlit alpine glacier.", "Glacier Drift", "ambient instrumental", "", inst_sections, board={"who": "place"}
    )
    assert "INSTRUMENTAL track" in req_inst
    assert "Second line: Singer: none" in req_inst


def test_singer_angles_and_keyframes_endpoints(client, monkeypatch):
    from app import artwork
    take = make_take(title="Skyline Echo", lyrics="[verse]\nlanterns glow over the harbour\n[chorus]\nwe run into the tide")
    # Write a minimal valid 1x1 PNG as the take cover
    import base64
    png_1x1 = base64.b64decode(
        "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNk+A8AAQUBAScY42YAAAAASUVORK5CYII="
    )
    cover_p = artwork.png_path(take["id"])
    cover_p.parent.mkdir(parents=True, exist_ok=True)
    cover_p.write_bytes(png_1x1)

    monkeypatch.setitem(jobs.ENGINE.options, "flux2_ref", True)
    monkeypatch.setitem(jobs.ENGINE.options, "klein", {
        "9b": ("flux-2-klein-9b-fp8.safetensors", "qwen_3_8b.safetensors"),
    })

    info = client.get(f"/api/takes/{take['id']}/animation").json()
    assert info["flux2_ref"] is True

    uploaded: list[str] = []
    drawn_calls: list[tuple[str, list[str], int, int]] = []

    async def fake_upload(path, name):
        uploaded.append(name)
        return name

    async def fake_draw_refs(tag, prompt, refs, width, height, seed):
        drawn_calls.append((prompt, list(refs), width, height))
        return png_1x1, "FLUX.2 Klein"

    monkeypatch.setattr(jobs, "_upload", fake_upload)
    monkeypatch.setattr(jobs, "_draw_with_refs_on_engine", fake_draw_refs)

    res_ang = client.post(
        f"/api/takes/{take['id']}/animation/singer-angles",
        json={"singer": "", "place": "wet neon harbour", "looks": "red coat", "format": "landscape"},
    )
    assert res_ang.status_code == 200, res_ang.text
    body_ang = res_ang.json()
    assert len(body_ang["angles"]) == 3
    assert all(a.startswith("u:") for a in body_ang["angles"])
    assert body_ang["painter"] == "FLUX.2 Klein"
    assert len(drawn_calls) == 3
    assert all(w == 1152 and h == 640 and len(refs) == 1 for _, refs, w, h in drawn_calls)
    # With ReferenceLatent active, stale cover Place or Looks text must NOT override the portrait
    assert all("wet neon harbour" not in p and "red coat" not in p for p, _, _, _ in drawn_calls)

    drawn_calls.clear()
    res_kf = client.post(
        f"/api/takes/{take['id']}/animation/keyframes",
        json={
            "sections": [
                {"cue": "verse 1", "text": "Close-up of lanterns reflecting in harbour water.", "words": "lanterns glow"},
                {"cue": "chorus 1", "text": "The singer walks away toward the glowing pier in silhouette.", "words": "run into the tide"},
            ],
            "place": "wet neon harbour",
            "looks": "red coat",
            "singer": body_ang["angles"][0],
            "who": "singer",
            "format": "square",
        },
    )
    assert res_kf.status_code == 200, res_kf.text
    body_kf = res_kf.json()
    assert set(body_kf["section_pics"].keys()) == {"verse 1", "chorus 1"}
    assert len(drawn_calls) == 2
    # Section keyframes generate fresh narrative compositions (0 ReferenceLatent refs so they never clone the album cover)
    assert len(drawn_calls[0][1]) == 0 and "lanterns reflecting" in drawn_calls[0][0]
    assert len(drawn_calls[1][1]) == 0 and "glowing pier" in drawn_calls[1][0] and "red coat" in drawn_calls[1][0]


def test_singer_prompts_and_angle_templates_never_invent_hair_or_accessories():
    """Templates must stay appearance-neutral so bald, masked, or non-human singers never sprout hair, glasses, or collars."""
    forbidden = ("hair", "hairstyle", "eyewear", "collar", "skin texture")
    for perf in animation.SINGER_MOVES:
        for full in (False, True):
            for move in range(5):
                for has_p in (False, True):
                    p = animation.singer_prompt("Make the perfect sound just right.", "a bald android in worn leather",
                                                move=move, full=full, perf=perf, expr="tender", frame="waist",
                                                has_portrait=has_p).lower()
                    for word in forbidden:
                        assert word not in p, f"found {word!r} in singer_prompt ({perf}, full={full}, move={move}): {p}"
    for label, tmpl in jobs.SINGER_ANGLE_SPECS:
        low = tmpl.lower()
        for word in forbidden + ("warm rim light", "natural light", "sky"):
            assert word not in low, f"found {word!r} in SINGER_ANGLE_SPECS[{label!r}]: {tmpl}"


def test_upload_pool_metadata_backfill_and_safe_pruning(client):
    import numpy as np

    def make_png(rgb):
        arr = np.zeros((16, 16, 4), dtype=np.uint8)
        arr[..., 0], arr[..., 1], arr[..., 2], arr[..., 3] = rgb[0], rgb[1], rgb[2], 255
        return artwork.png_bytes(arr)

    t1 = make_take(title="Alpha Song")
    t2 = make_take(title="Beta Song")

    # Tagged upload & portrait (must NEVER be pruned even if unreferenced)
    up_id = artwork.add_to_pool(make_png((10, 20, 30)), name="cover.png", take_id=t1["id"], kind="upload")
    port_id = artwork.add_to_pool(make_png((40, 50, 60)), name="singer portrait", take_id=t1["id"], kind="portrait")
    # Active keyframe & angle for t1
    kf_used = artwork.add_to_pool(make_png((70, 80, 90)), name="Keyframe · chorus 1", take_id=t1["id"], kind="keyframe")
    ang_used = artwork.add_to_pool(make_png((100, 110, 120)), name="Singer · Wide angle", take_id=t1["id"], kind="angle")
    # Unused generated stills (should be pruned)
    kf_orphan = artwork.add_to_pool(make_png((130, 140, 150)), name="Keyframe · intro", take_id=t1["id"], kind="keyframe")
    ang_orphan = artwork.add_to_pool(make_png((160, 170, 180)), name="Singer · 3/4 side", take_id=t2["id"], kind="angle")

    # Simulate a legacy sidecar missing kind/take_id
    legacy_id = artwork.add_to_pool(make_png((190, 200, 210)), name="Keyframe · bridge")
    (artwork.pool_dir() / f"{legacy_id}.json").write_text(json.dumps({"name": "Keyframe · bridge", "w": 16, "h": 16}))

    # Reference port_id, kf_used, ang_used, and legacy_id in t1 settings
    animation.save_settings(t1["id"], {
        "engine": "ltx",
        "ltx_singer": f"u:{port_id}",
        "ltx_singer_angles": [f"u:{ang_used}"],
        "ltx_section_pics": {"chorus 1": f"u:{kf_used}", "bridge": f"u:{legacy_id}"},
    })

    items = {it["id"]: it for it in client.get("/api/art/uploads").json()["items"]}
    assert items[up_id]["kind"] == "upload" and items[up_id]["take_id"] == t1["id"] and items[up_id]["take_title"] == "Alpha Song"
    assert items[port_id]["kind"] == "portrait" and items[port_id]["in_use"] is True
    assert items[kf_used]["kind"] == "keyframe" and items[kf_used]["in_use"] is True
    assert items[kf_orphan]["kind"] == "keyframe" and items[kf_orphan]["in_use"] is False
    # Legacy sidecar auto-backfilled kind + take_id from settings reference
    assert items[legacy_id]["kind"] == "keyframe" and items[legacy_id]["take_id"] == t1["id"] and items[legacy_id]["in_use"] is True

    # Prune unused via endpoint -> removes ONLY kf_orphan and ang_orphan
    res = client.post("/api/art/uploads/prune", json={})
    assert res.status_code == 200
    body = res.json()
    assert body["removed"] == 2
    remaining = {it["id"] for it in body["items"]}
    assert {up_id, port_id, kf_used, ang_used, legacy_id}.issubset(remaining)
    assert kf_orphan not in remaining and ang_orphan not in remaining


def test_take_exposes_rendered_full_video_url_for_visualizer(client):
    take = make_take(title="Cinema Track")
    assert client.get(f"/api/takes/{take['id']}").json()["video"] is None
    assert client.get("/api/takes").json()[0]["video"] is None

    # A clip-only render does NOT populate whole-song visualizer video
    d = animation.folder(take["id"])
    d.mkdir(parents=True, exist_ok=True)
    (d / "landscape-clip.mp4").write_bytes(b"clip")
    assert animation.full_render_info(take["id"]) is None

    # Whole-song render populates `video` URL on both GET /api/takes/{id} and GET /api/takes
    (d / "landscape-full.mp4").write_bytes(b"full-mp4")
    url = client.get(f"/api/takes/{take['id']}").json()["video"]
    assert url and f"/api/takes/{take['id']}/animation/landscape-full.mp4?v=" in url
    list_row = next(r for r in client.get("/api/takes").json() if r["id"] == take["id"])
    assert list_row["video"] == url


def test_quick_pacing_breaks_long_instrumentals_and_auto_directs_private_stills(client, monkeypatch):
    import asyncio, numpy as np
    from app import llm
    take = make_take(title="Static Test")
    kf_intro = "u:1111111111111111"
    s = animation.clean_settings({
        "engine": "ltx", "ltx_pacing": "quick", "ltx_cutaways": "many", "ltx_auto_shots": True,
        "ltx_section_pics": {"intro": kf_intro},
        "ltx_board": {"place": "Indigo twilight city on 35mm film.", "who": "place",
                      "sections": {"intro": {"text": "Brutalist apartment facade.", "camera": "auto", "new": False, "picture": kf_intro}}},
    })
    sections = [{"name": "intro", "start": 0.0, "end": 36.0}]
    parts = animation.ltx_plan(take["id"], s, sections, 0.0, 36.0, lines=[])
    assert len(parts) >= 4
    # Quick pacing mixes fresh cuts with occasional 2-clip continuous holds (never chaining all 4 clips into 36s)
    assert sum(1 for p in parts if p["new"]) >= 2
    assert parts[0]["picture"] == kf_intro
    for p in parts[1:]:
        assert p["picture"] == ("none" if p["new"] else None)

    # Test shot_director_request + parse_shot_director + _auto_direct_ltx_shots end-to-end (mocked Gemma & FLUX.2)
    state = {"parts": [{**p, "index": i, "seed": 100 + i, "enhanced": ""} for i, p in enumerate(parts)]}
    pdir = animation.parts_dir(take["id"], "landscape-full")
    pdir.mkdir(parents=True, exist_ok=True)
    png_bytes = artwork.png_bytes(np.zeros((16, 16, 4), dtype=np.uint8))

    monkeypatch.setattr(artwork, "gemma_ready", lambda: True)
    monkeypatch.setattr(artwork, "flux2_ref_ready", lambda: True)

    async def fake_gemma(tid, prompt, **kw):
        assert "SHOT 0 [ALREADY FILMED" in prompt
        assert "SHOT 1 [" in prompt
        return "\n".join(
            f"SHOT {i}: Distinct rainy street detail number {i} under indigo neon twilight, slow dolly move."
            for i in range(1, len(parts))
        )

    drawn_tags = []
    async def fake_draw(tag, prompt, refs, width, height, seed):
        drawn_tags.append((tag, width, height, len(refs)))
        return png_bytes, "FLUX.2 Klein 9B"

    async def fake_free():
        return None

    monkeypatch.setattr(jobs, "gemma_text", fake_gemma)
    monkeypatch.setattr(jobs, "_draw_with_refs_on_engine", fake_draw)
    monkeypatch.setattr(jobs.ENGINE, "free", fake_free)

    job = {"id": "j1", "format": "landscape", "stage": "", "progress": 0.0}
    asyncio.run(jobs._auto_direct_ltx_shots(dict(take), "landscape-full", state, s, pdir, "tok", job))
    assert state["shots_directed"] is True
    assert state["parts"][0]["picture"] == kf_intro
    for i in range(1, len(parts)):
        assert state["parts"][i]["shot_directed"] is True
        assert f"detail number {i}" in state["parts"][i]["prompt"]
        if state["parts"][i]["new"]:
            assert state["parts"][i]["picture"] == f"part:p{i:03d}-kf.png"
            assert (pdir / f"p{i:03d}-kf.png").is_file()
        else:
            assert state["parts"][i]["picture"] is None
    # Private stills stay in parts/<name>/ and NEVER pollute the global uploads pool!
    assert len(artwork.list_pool()) == 0
    assert drawn_tags and all(w == 1152 and h == 640 and nrefs == 0 for _, w, h, nrefs in drawn_tags)


def test_without_people_keeps_architectural_phrases_and_prunes_person_clauses():
    for text in (
        "Medium close-up on the rain-streaked glass, a warped silhouette of the exterior gloom in deep indigo.",
        "A shallow depth-of-field shot centers on a single, heavily weathered brick face in the alley.",
        "Slow dolly zoom out from a corroded mooring bollard, revealing monolithic silhouettes of the docked vessels.",
    ):
        cleaned = animation.without_people(text)
        assert cleaned == text
        prompt = animation.story_prompt(text, True, "place")
        assert text[:30] in prompt

    # Single sentence with a real person clause keeps the setting instead of wiping to blank
    mixed = "A quiet rain-soaked avenue at dusk, as passers-by hurry past the glowing shopfronts."
    cleaned_mixed = animation.without_people(mixed)
    assert "passers-by" not in cleaned_mixed.lower()
    assert "rain-soaked avenue" in cleaned_mixed.lower()


def test_organic_rhythm_breaks_ping_pong_supports_holds_and_shuffles_seeds(client):
    take = make_take(title="Rhythm Test")
    sections = [
        {"name": "verse 1", "start": 0.0},
        {"name": "chorus 1", "start": 36.0},
        {"name": "verse 2", "start": 72.0},
        {"name": "chorus 2", "start": 108.0},
    ]
    lyrics_pool = [
        "The grey dust settles slow upon the window pane tonight",
        "A distant siren whispers through the thinning pale moonlight",
        "Shadows stretch across the floorboards buried deep",
        "Rain beats along the cold wet asphalt down the empty street",
        "I feel this quiet hum beneath my skin begin to rise",
        "Breathe in my voice before the night can fade away",
    ]
    lines = [
        {"start": i * 6.0 + 0.3, "end": i * 6.0 + 5.4, "text": lyrics_pool[i % len(lyrics_pool)]}
        for i in range(24)
    ]

    # Across a few rhythm seeds under 'many', we must see genuine 2-shot cutaway runs, continuous cutaway holds,
    # continuous 2-line singer holds, and different seeds producing different camera layouts.
    patterns = set()
    saw_two_away = False
    saw_away_hold = False
    saw_singer_hold = False
    for seed in (0, 1, 2, 3, 4, 5):
        s = animation.clean_settings({"engine": "ltx", "ltx_cutaways": "many", "ltx_pacing": "quick", "ltx_rhythm_seed": seed})
        parts = animation.ltx_plan(take["id"], s, sections, 0.0, 144.0, lines)
        cams = tuple((p["camera"], p["new"]) for p in parts)
        patterns.add(cams)
        for a, b in zip(parts, parts[1:]):
            if a["camera"] == "away" and b["camera"] == "away":
                saw_two_away = True
                if not b["new"] and b["picture"] is None:
                    saw_away_hold = True
            if a["camera"] == "singer" and b["camera"] == "singer" and not b["new"]:
                saw_singer_hold = True
    assert len(patterns) >= 3, "Shuffle cuts seeds should yield distinct edit rhythms"
    assert saw_two_away, "Organic rhythm should allow 2-line cutaway stretches instead of strict ping-pong"
    assert saw_away_hold, "Organic rhythm should produce continuous 2-line cutaway holds (new=False)"
    assert saw_singer_hold, "Organic rhythm should allow continuous 2-line singer holds (new=False)"

    # Parser also supports SINGER -> HOLD for unbroken 2-line singer takes
    from app import llm
    s_hold = llm.parse_director_cuts(
        "SHOT 0: SINGER\nSHOT 1: HOLD\nSHOT 2: CUTAWAY\nSHOT 3: HOLD\n",
        {0, 1, 2, 3}, {0: "verse 1", 1: "verse 1", 2: "verse 1", 3: "verse 1"}, cutaways="some",
    )
    assert s_hold["0"] == {"camera": "singer", "hold": False}
    assert s_hold["1"] == {"camera": "singer", "hold": True}
    assert s_hold["2"] == {"camera": "away", "hold": False}
    assert s_hold["3"] == {"camera": "away", "hold": True}


def test_director_cuts_parser_endpoint_and_two_beat_continuous_auto_direct(client, monkeypatch):
    import asyncio, numpy as np
    from app import llm

    take = make_take(title="Director Cut Test")
    sections = [{"name": "verse 1", "start": 0.0}, {"name": "chorus 1", "start": 24.0}]
    lines = [
        {"start": 0.5, "end": 5.5, "text": "Grey dust settles upon the window glass"},
        {"start": 6.5, "end": 11.5, "text": "Shadows stretch across the wooden floorboards"},
        {"start": 12.5, "end": 17.5, "text": "Distant neon flickers down the rain-slick road"},
        {"start": 18.5, "end": 23.5, "text": "I whisper softly into the night"},
        {"start": 24.5, "end": 29.5, "text": "Breathe in the cold metallic air"},
        {"start": 30.5, "end": 35.5, "text": "Steam rises from the harbour pier at dawn"},
    ]

    # Parser validates HOLD rules (allows after CUTAWAY in same section, caps consecutive HOLDs, rejects cross-section HOLD)
    reply = "\n".join([
        "SHOT 0: SINGER",
        "SHOT 1: CUTAWAY",
        "SHOT 2: HOLD",
        "SHOT 3: HOLD",       # 2nd consecutive HOLD must downgrade to fresh CUTAWAY
        "SHOT 4: HOLD",       # cross-section HOLD into chorus 1 must downgrade (or cap to SINGER)
        "SHOT 5: CUTAWAY",
    ])
    sec_of = {0: "verse 1", 1: "verse 1", 2: "verse 1", 3: "verse 1", 4: "chorus 1", 5: "chorus 1"}
    parsed = llm.parse_director_cuts(reply, {0, 1, 2, 3, 4, 5}, sec_of, cutaways="many")
    assert parsed["0"] == {"camera": "singer", "hold": False}
    assert parsed["1"] == {"camera": "away", "hold": False}
    assert parsed["2"] == {"camera": "away", "hold": True}
    assert parsed["3"] == {"camera": "away", "hold": False}
    assert parsed["4"] == {"camera": "singer", "hold": False}  # max_away=3 hit after shots 1,2,3

    # Apply director cuts to ltx_plan and verify Shot 2 is a chained continuous cutaway (new=False, picture=None)
    # while a manual override on Shot 3 wins over director cuts.
    s = animation.clean_settings({
        "engine": "ltx", "ltx_cutaways": "many", "ltx_pacing": "quick", "ltx_auto_shots": True,
        "ltx_director_cuts": parsed,
        "ltx_overrides": {"3": {"camera": "singer", "prompt": ""}},
        "ltx_board": {"place": "Indigo twilight 35mm cinema.", "who": "place",
                      "sections": {"verse 1": {"text": "Condensation on glass.", "camera": "auto", "new": False}}},
    })
    parts = animation.ltx_plan(take["id"], s, sections, 0.0, 36.0, lines)
    assert parts[0]["camera"] == "singer"
    assert parts[1]["camera"] == "away" and parts[1]["new"] is True and parts[1]["picture"] == "none"
    assert parts[2]["camera"] == "away" and parts[2]["new"] is False and parts[2]["picture"] is None
    assert parts[3]["camera"] == "singer"  # manual override beats director cut

    # _auto_direct_ltx_shots directs Shot 1 ([WRITE NEW] with lyric PRIMARY VISUAL CUE) AND Shot 2 ([CONTINUES SHOT 1]),
    # and draws a private FLUX.2 still ONLY for Shot 1 (NOT Shot 2, which continues from Shot 1's end frame).
    state = {"parts": [{**p, "index": i, "seed": 200 + i, "enhanced": ""} for i, p in enumerate(parts)]}
    pdir = animation.parts_dir(take["id"], "landscape-full")
    pdir.mkdir(parents=True, exist_ok=True)
    png_bytes = artwork.png_bytes(np.zeros((16, 16, 4), dtype=np.uint8))

    monkeypatch.setattr(artwork, "gemma_ready", lambda: True)
    monkeypatch.setattr(artwork, "flux2_ref_ready", lambda: True)
    seen_prompts = []

    async def fake_gemma(tid, prompt, **kw):
        seen_prompts.append(prompt)
        return "\n".join([
            "SHOT 1: Low angle tracking along dark wooden floorboards as pale moonlight stretches long shadows across the planks.",
            "SHOT 2: Continuing smoothly along the same wooden floorboards without cutting, distant amber and blue neon glints ripple across the dark grain.",
            "SHOT 5: Wide harbour pier veiled in drifting cold dawn steam as slow camera glides over dark water.",
        ])

    drawn_indices = []
    async def fake_draw(tag, prompt, refs, width, height, seed):
        drawn_indices.append(tag)
        return png_bytes, "FLUX.2 Klein 9B"

    async def fake_free():
        return None

    monkeypatch.setattr(jobs, "gemma_text", fake_gemma)
    monkeypatch.setattr(jobs, "_draw_with_refs_on_engine", fake_draw)
    monkeypatch.setattr(jobs.ENGINE, "free", fake_free)

    job = {"id": "j2", "format": "landscape", "stage": "", "progress": 0.0}
    asyncio.run(jobs._auto_direct_ltx_shots(dict(take), "landscape-full", state, s, pdir, "tok2", job))
    assert seen_prompts and "PRIMARY VISUAL CUE" in seen_prompts[0]
    assert "Condensation on glass" not in seen_prompts[0]  # section summary must not overpower sung cutaway lyric!
    assert "SHOT 2 [WRITE CONTINUATION OF SHOT 1]" in seen_prompts[0]
    assert "floorboards" in state["parts"][1]["prompt"]
    assert "Continuing smoothly" in state["parts"][2]["prompt"]
    assert state["parts"][1]["picture"] == "part:p001-kf.png"
    assert state["parts"][2]["picture"] is None  # continuous hold uses Shot 1's end frame, NO separate still!
    assert any(t.endswith("-1") for t in drawn_indices) and not any(t.endswith("-2") for t in drawn_indices)


def test_nine_frame_momentum_tail_plan_graph_extract_and_concat(tmp_path):
    # 1. ltx_plan with chain_overlap=9 sets overlap=9 and shifts audio_at back by 9/24s on chained holds
    take = make_take(title="Momentum Test")
    sections = [{"name": "verse 1", "start": 0.0}]
    lines = [
        {"start": 0.4, "end": 5.5, "text": "Rain falls along the empty road"},
        {"start": 6.4, "end": 11.5, "text": "A delivery van glides past the neon signs"},
    ]
    s = animation.clean_settings({
        "engine": "ltx", "ltx_cutaways": "many", "ltx_pacing": "quick",
        "ltx_director_cuts": {"0": {"camera": "away", "hold": False}, "1": {"camera": "away", "hold": True}},
        "ltx_board": {"looks": "2D illustrated cyborg", "looksFor": "u:eb3d59fb6855406d"},
    })
    assert s["ltx_board"]["looksFor"] == "u:eb3d59fb6855406d"
    assert "2d illustration" in animation.SINGER_PORTRAIT_LOCK.lower()

    parts = animation.ltx_plan(take["id"], s, sections, 0.0, 12.0, lines, chain_overlap=9)
    assert len(parts) == 2 and parts[0]["new"] is True and parts[1]["new"] is False
    assert parts[1]["overlap"] == 9
    expected_audio_at = (parts[0]["frames"] - 9) / 24.0
    assert abs(parts[1]["audio_at"] - expected_audio_at) < 1e-4

    # 2. ltx_graph & ltx_upgrade_graph wire YeufonicLoadClipFrames when tail_video is provided
    g = animation.ltx_graph(None, "a.wav", "prompt", 512, 288, 121, 7, "clip",
                            strength=0.95, quality="standard", tail_video="tail.mp4")
    assert g["10"] == {"class_type": "YeufonicLoadClipFrames", "inputs": {"name": "tail.mp4"}}
    assert g["31"]["inputs"]["strength"] == 0.95 and g["41"]["inputs"]["strength"] == 1.0
    gu = animation.ltx_upgrade_graph("s1.pt", None, "prompt", 1024, 576, 7, "clip-hq", tail_video="tail.mp4")
    assert gu["10"] == {"class_type": "YeufonicLoadClipFrames", "inputs": {"name": "tail.mp4"}}

    # 3. _extract_clip_tail extracts exactly 9 frames and _concat_ltx_clips trims start_frame=9 with exact total frames
    clips = []
    for idx, col in enumerate(("red", "blue", "green")):
        p = tmp_path / f"c{idx}.mp4"
        subprocess.run(
            ["ffmpeg", "-v", "error", "-y", "-f", "lavfi",
             "-i", f"color=c={col}:s=128x72:r=24:d=2.041667",
             "-frames:v", "49", "-c:v", "libx264", "-pix_fmt", "yuv420p", str(p)],
            check=True,
        )
        clips.append(p)
    tail_out = tmp_path / "tail9.mp4"
    assert jobs._extract_clip_tail(clips[0], 9, 128, 72, tail_out) is True
    assert jobs._probe_video_frames(tail_out, 0) == 9

    # Scene 0: clip 0 (49f) + chained clip 1 (49f, overlap=9 -> 40f new) = 89f
    # Scene 1 (fade, ov=12): clip 2 (49f) -> 89 + 49 - 12 = 126f
    plan_concat = [
        {"frames": 49, "new": True, "transition": "cut", "overlap": 0},
        {"frames": 49, "new": False, "transition": "cut", "overlap": 9},
        {"frames": 49, "new": True, "transition": "fade", "overlap": 12},
    ]
    out_mp4 = tmp_path / "joined.mp4"
    jobs._concat_ltx_clips(clips, plan_concat, 128, 72, 126 / 24.0, out_mp4)
    assert out_mp4.is_file()
    assert abs(jobs._probe_video_frames(out_mp4, 0) - 126) <= 1


def test_sanitize_signage_keeps_neon_atmosphere_and_preserves_explicit_quotes():
    raw = "A rainy drive through graffiti-covered alleyways lit by flickering neon signs, billboards, and street signs."
    clean = animation.sanitize_signage(raw)
    assert "neon light tubes" in clean.lower()
    assert "weather-stained" in clean.lower()
    assert "sign" not in clean.lower() and "graffiti" not in clean.lower() and "billboard" not in clean.lower()

    # story_prompt applies sanitization automatically
    sp = animation.story_prompt(raw, True, "place")
    assert "neon light tubes" in sp.lower() and "graffiti" not in sp.lower()

    # Explicit quoted text requested by the user is preserved untouched
    quoted = 'A quiet rain-soaked diner at dusk with a glowing neon sign reading "OPEN".'
    assert animation.sanitize_signage(quoted) == quoted








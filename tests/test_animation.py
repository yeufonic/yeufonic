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

"""Video both ways: Save offers a video of the song with its picture once the take has one, and a video dropped in as
a cover's recording comes in as its sound."""
import http.server
import re
import subprocess
import threading

import pytest

pytest.importorskip("playwright.sync_api")

from helpers import api, card, make_song, open_new  # noqa: E402


def open_save(page, take_id):
    card(page, take_id).locator('[data-act="save"]').click()
    page.wait_for_selector("#save-modal:not(.hidden)")


def test_save_offers_a_video_only_for_a_take_with_a_picture(page, app_server, tmp_path):
    made = make_song(page, app_server, style="dream pop, hazy synths")

    open_save(page, made["id"])
    assert page.locator("#save-video").is_hidden()
    page.click("#save-close")

    # A picture, as the app keeps one, and the library read again.
    art = app_server["data"] / "art"
    art.mkdir(exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "color=c=teal:s=256x256", "-frames:v", "1",
                    str(art / f"{made['id']}.png")], check=True)
    page.evaluate("() => loadTakes()")
    card(page, made["id"]).locator(".take-cover-pic, [data-act='cover-pic']").first.wait_for()

    open_save(page, made["id"])
    assert page.locator("#save-video").is_visible()
    page.click("#save-video")
    assert "video" in page.locator("#save-note").inner_text()
    with page.expect_download(timeout=60000) as got:
        page.click("#save-run")
    saved = tmp_path / got.value.suggested_filename
    got.value.save_as(saved)
    assert saved.suffix == ".mp4"
    codecs = subprocess.run(["ffprobe", "-v", "quiet", "-show_entries", "stream=codec_name", "-of", "csv=p=0", str(saved)],
                            capture_output=True, text=True).stdout.split()
    assert sorted(codecs) == ["aac", "h264"]

    # Remembered for next time, while the take still has its picture.
    open_save(page, made["id"])
    assert page.locator("#save-format button.active").get_attribute("data-format") == "mp4"
    page.click("#save-close")


def test_a_video_dropped_in_for_a_cover_comes_in_as_its_sound(page, app_server, tmp_path):
    clip = tmp_path / "Rooftop rehearsal.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc=s=160x120:d=6", "-f", "lavfi",
                    "-i", "sine=frequency=330:duration=6", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac",
                    "-shortest", str(clip)], check=True)
    before = {s["id"] for s in api(app_server, "/api/sources")}
    open_new(page, "Cover")
    page.set_input_files("#file", str(clip))
    page.wait_for_function("(before) => { const v = document.getElementById('source-select').value;"
                           " return v && !before.includes(v); }", arg=sorted(before), timeout=30000)
    assert "Rooftop rehearsal" in page.locator("#source-picker-label").inner_text()
    source_id = page.evaluate("() => document.getElementById('source-select').value")
    source = next(s for s in api(app_server, "/api/sources") if s["id"] == source_id)
    assert abs(source["duration"] - 6.0) < 0.3


@pytest.fixture
def growing(app_server, tmp_path):
    """A take's sound sent as one still being made is: a FLAC with no length, which cannot be moved about in."""
    def serve(take_id):
        song = tmp_path / "early.flac"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{app_server['url']}/api/takes/{take_id}/audio", str(song)], check=True)

        class Sound(http.server.BaseHTTPRequestHandler):
            def do_GET(self):  # noqa: N802
                self.send_response(200)
                self.send_header("Content-Type", "audio/flac")
                self.end_headers()
                try:
                    self.wfile.write(song.read_bytes())
                except OSError:
                    pass                      # the player changed over

            def log_message(self, *args):
                pass

        server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Sound)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        servers.append(server)
        return f"http://127.0.0.1:{server.server_address[1]}/early"
    servers = []
    yield serve
    for server in servers:
        server.shutdown()


def test_a_clip_plays_its_part_of_a_song_first_heard_while_it_was_made(page, app_server, tmp_path, growing):
    """The player still holds the recording that grew, which it cannot move about in; a clip has it change to the take."""
    made = make_song(page, app_server, style="slow folk, fingerpicked guitar")
    assert made["duration"] > 11, made["duration"]
    clip = tmp_path / "clip.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc=s=128x72:r=24:d=2", "-pix_fmt", "yuv420p",
                    "-movflags", "+faststart", str(clip)], check=True)
    page.route("**/clip.mp4", lambda route: route.fulfill(path=str(clip), content_type="video/mp4"))
    heard = growing(made["id"])
    page.route("**/early", lambda route: route.continue_(url=heard))
    page.evaluate("(id) => { Early.play(takeById(id)); }", made["id"])
    page.wait_for_function("() => document.getElementById('audio').currentTime > 0.3")
    page.wait_for_function("(id) => !Early.making(id)", arg=made["id"])
    assert page.evaluate("() => /early$/.test(document.getElementById('audio').src)")
    page.evaluate("""(id) => {
      document.getElementById('audio').pause();
      const v = document.createElement('video'); v.id = 'a-clip'; v.src = '/clip.mp4'; document.body.appendChild(v);
      window.clipSong = songVideo(v, { take: () => takeById(id), begins: () => 8, ends: () => 10, shown: () => true, over: () => clipSong.goto(0) });
      clipSong.start(0);
    }""", made["id"])
    page.wait_for_function("() => { const v = document.getElementById('a-clip'); return !v.paused && v.currentTime > 0.4; }", timeout=5000)      # sooner than the song would get there by itself
    at = page.evaluate("() => [document.getElementById('audio').currentTime, document.getElementById('a-clip').currentTime]")
    assert abs(at[0] - 8 - at[1]) < 0.4, at
    # Its own bar moves it too, and it goes round at its end.
    page.evaluate("() => { clipSong.media.currentTime = 1.6; }")
    page.wait_for_function("() => { const v = document.getElementById('a-clip'); return !v.paused && v.currentTime < 1 && v.currentTime > 0.1; }", timeout=5000)
    page.evaluate("() => document.getElementById('audio').pause()")


def test_a_loop_goes_back_to_its_start_in_a_song_first_heard_while_it_was_made(page, app_server, growing):
    made = make_song(page, app_server, style="slow folk, brushed drums")
    heard = growing(made["id"])
    page.route("**/early", lambda route: route.continue_(url=heard))
    page.evaluate("(id) => { Early.play(takeById(id)); }", made["id"])
    page.wait_for_function("(id) => !Early.making(id) && document.getElementById('audio').currentTime > 1.6", arg=made["id"])
    page.evaluate("() => { ABLOOP.a = 1; ABLOOP.last = 1.5; ABLOOP.b = document.getElementById('audio').currentTime + 0.4; window.loopEnd = ABLOOP.b; }")
    page.wait_for_function("() => !/early$/.test(document.getElementById('audio').src)", timeout=5000)
    page.wait_for_function("() => { const at = document.getElementById('audio').currentTime; return at >= 0.95 && at < window.loopEnd; }", timeout=5000)
    page.evaluate("() => { ABLOOP.a = ABLOOP.b = null; document.getElementById('audio').pause(); }")


def test_a_second_singer_can_be_added_before_the_first_is_chosen(page, app_server):
    """With nobody on the cover the step starts on an empty Draw someone, out of sight above the second singer's part, and
    could not be left once they had a picture."""
    made = make_song(page, app_server, style="dream pop, hazy synths")
    art = app_server["data"] / "art"
    art.mkdir(exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "color=c=teal:s=256x256", "-frames:v", "1",
                    str(art / f"{made['id']}.png")], check=True)
    portrait = {"id": "0123456789abcdef", "kind": "portrait", "take_id": "another", "take_title": "Another take",
                "url": f"/api/takes/{made['id']}/art.png", "thumb": f"/api/takes/{made['id']}/art.png"}

    def give(route):
        if route.request.method != "GET":
            route.continue_()
            return
        got = route.fetch()
        route.fulfill(response=got, json={**got.json(), "ltx": True, "voices": ["male", ""], "add_singer": True, "cover_empty": True,
                                          "can_draw_portrait": True, "is_instrumental": False, "uploads": [portrait]})

    page.route(re.compile(r"/api/takes/[^/]+/animation(\?.*)?$"), give)
    page.evaluate("() => loadTakes()")
    page.evaluate("(id) => openTakeAnimate(id)", made["id"])
    following = page.locator('[data-anim-act="go-look"]')
    following.wait_for()
    assert following.is_enabled()                  # one is made up
    page.click('[data-singer-two="1"]')
    assert following.is_disabled()
    assert "female lines" in page.locator(".anim-foot-row").locator("xpath=..").inner_text()
    page.click(f'[data-singer-n="1"] [data-quick-singer="u:{portrait["id"]}"]')
    assert following.is_enabled()
    words = page.locator('[data-singer-n="0"] [data-quick-describe]')
    words.fill("A man in a hat")
    assert following.is_disabled()                 # words that have not been drawn are not passed over
    words.fill("")
    assert following.is_enabled()
    following.click()
    page.locator("[data-quick-look]").first.wait_for()


def test_a_singers_details_are_set_once_under_their_picture(page, app_server):
    made = make_song(page, app_server, style="dream pop, hazy synths")
    art = app_server["data"] / "art"
    art.mkdir(exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "color=c=teal:s=256x256", "-frames:v", "1",
                    str(art / f"{made['id']}.png")], check=True)
    pic = f"/api/takes/{made['id']}/art.png"
    one, two = "u:0123456789abcdef", "u:fedcba9876543210"
    uploads = [{"id": x[2:], "kind": "portrait", "take_id": made["id"], "url": pic, "thumb": pic, "details": d}
               for x, d in ((one, {}), (two, {"glasses": "glasses"}))]

    def give(route):
        if route.request.method != "GET":
            route.continue_()
            return
        got = route.fetch()
        route.fulfill(response=got, json={**got.json(), "ltx": True, "voices": ["male", ""], "add_singer": True, "cover_empty": True,
                                          "can_draw_portrait": True, "is_instrumental": False, "ltx_enhancer": True, "uploads": uploads})

    page.route(re.compile(r"/api/takes/[^/]+/animation(\?.*)?$"), give)
    page.route("**/animation/singer-details", lambda route: route.fulfill(json={"details": {"hair": "short dark hair", "beard": "a full beard"}}))
    page.evaluate("() => loadTakes()")
    page.evaluate("(id) => openTakeAnimate(id)", made["id"])
    page.locator('[data-anim-seg="quick_who"] [data-v="picture"]').click()
    assert page.locator("[data-details]").count() == 0
    page.click(f'[data-quick-singer="{two}"]')
    box = page.locator("[data-details]")
    assert box.locator(".singer-details-say").inner_text() == "Glasses"           # as set in another video
    page.click(f'[data-quick-singer="{one}"]')
    box.locator("summary").click()
    box.locator('[data-detail="beard"]').select_option("clean-shaven")
    box.locator('[data-detail="clothes"]').select_option("*")
    box.locator('[data-detail-own="clothes"]').fill("a green raincoat")
    box.locator('[data-detail="mood"]').select_option("happy")
    assert box.locator(".singer-details-say").inner_text() == "Clean-shaven · a green raincoat · Happy"
    assert box.locator('[data-detail="mood"] option').all_inner_texts() == ["As in the picture", "Happy", "Sad", "Angry", "Neutral", "Excited", "Chilled"]
    box.locator('[data-detail="mood"]').select_option("")
    assert box.locator(".singer-details-say").inner_text() == "Clean-shaven · a green raincoat"

    def kept():
        return api(app_server, f"/api/takes/{made['id']}/animation")["settings"]["ltx_details"].get(one)

    page.wait_for_timeout(900)
    assert kept() == {"beard": "clean-shaven", "clothes": "a green raincoat"}
    box.locator("[data-detail-look]").click()                                      # only what was not set
    page.wait_for_function("() => /short dark hair/.test(document.querySelector('.singer-details-say').textContent)")
    page.wait_for_timeout(900)
    assert kept() == {"hair": "short dark hair", "beard": "clean-shaven", "clothes": "a green raincoat"}
    assert box.get_attribute("open") is not None
    page.screenshot(path="browser-tests/artifacts/details-guided.png")
    page.locator('[data-anim-act="go-look"]').click()
    page.locator('[data-anim-mode="full"]').click()
    page.locator("[data-anim-board]").click()
    page.locator("#storyboard-modal [data-details]").wait_for()
    side = page.locator("#storyboard-modal [data-details]")
    assert side.locator(".singer-details-say").inner_text() == "short dark hair · Clean-shaven · a green raincoat"
    side.locator("summary").click()
    side.locator('[data-detail="beard"]').select_option("")
    page.screenshot(path="browser-tests/artifacts/details-storyboard.png")
    page.wait_for_timeout(900)
    assert kept() == {"hair": "short dark hair", "clothes": "a green raincoat"}


def test_a_shot_of_the_singer_is_given_a_mood_of_its_own(page, app_server):
    made = make_song(page, app_server, style="dream pop, hazy synths")
    art = app_server["data"] / "art"
    art.mkdir(exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "color=c=teal:s=256x256", "-frames:v", "1",
                    str(art / f"{made['id']}.png")], check=True)
    pic = f"/api/takes/{made['id']}/art.png"

    def shot(i, camera, mood):
        return {"index": i, "at": i * 4.0, "until": i * 4 + 4.0, "cut": i * 4.0, "sound_at": i * 4.0, "frames": 96, "camera": camera, "new": True,
                "sung": "a line", "prompt": "The singer sings.", "text": "", "custom": False, "singer": "", "by": "", "mood": mood,
                "sings": "cover" if camera == "singer" else "", "done": True, "linked": [], "still": False, "attempts": [], "quality": "standard",
                "has_clip": True, "has_thumb": False, "has_latent": False, "v": 5}

    parts = [shot(0, "singer", "sad"), shot(1, "away", ""), shot(2, "singer", "")]
    film = {"name": "landscape-full", "format": "landscape", "length": "full", "start": 0.0, "seconds": 12.0, "done": 3, "hq_done": 3, "total": 3,
            "complete": True, "resumable": False, "behind": False, "prepared": False, "notices": [], "parts": parts, "updated": 1, "quality": "standard",
            "can_upgrade": False, "stale": False, "new_story": False}
    sent = []

    def give(route):
        if route.request.method != "GET":
            route.continue_()
            return
        got = route.fetch()
        route.fulfill(response=got, json={**got.json(), "ltx": True, "voices": ["male", ""], "is_instrumental": False, "parts": {"landscape-full": film}})

    def change(route):
        sent.append(route.request.post_data_json)
        route.fulfill(json={"job": None})

    page.route(re.compile(r"/api/takes/[^/]+/animation(\?.*)?$"), give)
    page.route("**/animation/shots", change)
    page.route("**/animation/parts/**", lambda route: route.fulfill(status=200, content_type="video/mp4", body=b""))
    page.route("**/animation/plan", lambda route: route.fulfill(json={
        "sections": [{"cue": "verse 1", "start": 0, "end": 12, "sung": True}], "sync_source": "x", "beat_locked": False, "scenes": 2, "director_cut_active": False,
        "estimate": 60, "lost_edits": [], "parts": [{**{k: p[k] for k in ("at", "until", "camera", "prompt", "sung", "new", "mood")}, "section_cue": "verse 1", "edit": f"s{i * 4000}"}
                                                    for i, p in enumerate(parts)]}))
    page.evaluate("() => loadTakes()")
    page.evaluate("(id) => openTakeAnimate(id)", made["id"])
    page.locator('[data-shot-idx="1"]').click()
    page.locator(".anim-shot-insp").wait_for()
    assert page.locator("[data-shot-mood]").count() == 0                      # a scene has none
    page.locator('[data-shot-idx="0"]').click()
    mood = page.locator("[data-shot-mood]")
    mood.wait_for()
    assert mood.input_value() == "sad"
    assert page.locator(".anim-shot-insp-acts > *").first.locator("select").count() == 1       # left of Change the singer
    mood.select_option("angry")
    page.get_by_text("This shot will have the new mood.").wait_for()
    page.screenshot(path="browser-tests/artifacts/mood-shot.png")
    mood.select_option("sad")                                                  # as it was: nothing to change
    page.get_by_text("This shot will have the new mood.").wait_for(state="detached")
    mood.select_option("")
    page.locator('[data-shot-act="make-changes"]').first.click()
    page.wait_for_timeout(300)
    assert sent and sent[0]["changes"][0]["mood"] == "" and sent[0]["changes"][0]["index"] == 0

    # and in the Storyboard, for the video made next
    page.locator('[data-anim-mode="full"]').click()
    page.locator("[data-anim-board]").click()
    page.locator('#storyboard-modal [data-shot="1"]').click()
    page.locator("#storyboard-modal .sb-shot-cam-row").wait_for()
    assert page.locator("[data-sb-shot-mood]").count() == 0
    page.locator('#storyboard-modal [data-shot="2"]').click()
    mood = page.locator("[data-sb-shot-mood]")
    mood.wait_for()
    # not the story's own Mood (dreamy, romantic...), on the same page
    assert page.locator(".shot-mood span").inner_text() == "Singer's mood"
    assert mood.input_value() == ""
    mood.select_option("excited")
    page.wait_for_timeout(900)
    page.screenshot(path="browser-tests/artifacts/mood-storyboard.png")
    kept = api(app_server, f"/api/takes/{made['id']}/animation")["settings"]["ltx_overrides"]
    assert [e["mood"] for e in kept.values()] == ["excited"]
    assert mood.input_value() == "excited"

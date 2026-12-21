"""The rest of a working session: lyric drafts, stems, a picture, playlists, spaces, the score, settings."""
import time

import pytest

pytest.importorskip("playwright.sync_api")

from helpers import api, card, confirm, make_song, open_new  # noqa: E402


def test_lyrics_are_drafted_on_this_pc(page, app_server):
    open_new(page, "Song")
    page.fill("#style", "bright indie pop")
    page.click("#lyrics-write")
    page.wait_for_selector("#write-modal:not(.hidden)")
    page.fill("#write-brief", "a ship leaving harbour at night")
    page.click("#write-go")
    page.wait_for_function("() => document.getElementById('lyrics').value.includes('Hold on')", timeout=60000)


def test_stems_are_separated_from_a_take(page, app_server):
    made = make_song(page, app_server)
    before = len(api(app_server, "/api/stem-sets"))
    card(page, made["id"]).locator('[data-act="stems"]').click()
    page.wait_for_selector("#stems-modal:not(.hidden)")
    page.click("#stems-run")
    deadline = time.time() + 60
    while len(api(app_server, "/api/stem-sets")) <= before:
        assert time.time() < deadline, "no stems were made"
        time.sleep(0.5)


# A take's picture waits behind every picture earlier tests left queued, and steps aside for song work, so it can
# come well over a minute after its take.
PICTURE_WAIT = 180000


def test_a_finished_take_gets_its_picture(page, app_server):
    made = make_song(page, app_server, style="synthwave, night drive")
    page.wait_for_function("(id) => { const c = document.querySelector(`#takes article.take[data-id='${id}'] .cover`);"
                           " return c && c.classList.contains('has-art'); }", arg=made["id"], timeout=PICTURE_WAIT)
    src = card(page, made["id"]).locator(".cover").get_attribute("data-art")
    loaded = page.evaluate("(src) => new Promise(ok => { const i = new Image(); i.onload = () => ok(i.naturalWidth);"
                           " i.onerror = () => ok(0); i.src = src; })", src)
    assert loaded > 0


def test_a_new_picture_replaces_the_whole_picture_in_place(page, app_server):
    """From the take's square: its picture, the whole picture, then Make a new picture. The whole picture stays up
    while the new one is made, saying so, and turns to the new one when it is done; Escape still puts it away."""
    made = make_song(page, app_server, style="dream pop, tape hiss")
    cover = card(page, made["id"]).locator(".cover")
    page.wait_for_function("(id) => { const c = document.querySelector(`#takes article.take[data-id='${id}'] .cover`);"
                           " return c && c.classList.contains('has-art'); }", arg=made["id"], timeout=PICTURE_WAIT)
    time.sleep(1.2)                                   # a picture's address carries its time, to the second
    cover.click()
    page.wait_for_selector("#cover-popup:not(.hidden)")
    page.click("#cover-popup .cover-popup-preview")
    page.wait_for_selector("#picture-view")
    before = page.get_attribute("#picture-view .picture-view-frame img", "src")
    page.wait_for_selector('#picture-view [data-pic="make"]:not([disabled])')
    page.click('#picture-view [data-pic="make"]')
    page.wait_for_function("() => (document.querySelector('#picture-view .picture-view-note') || {}).textContent")
    assert page.locator("#picture-view").count() == 1      # still up while the new picture is made
    page.screenshot(path="browser-tests/artifacts/picture-view-making.png")
    page.wait_for_function("(before) => { const i = document.querySelector('#picture-view .picture-view-frame img');"
                           " return i && i.getAttribute('src') !== before; }", arg=before, timeout=PICTURE_WAIT)
    page.wait_for_function("() => !document.querySelector('#picture-view .picture-view-note').textContent")
    assert page.locator('#picture-view [data-pic="make"]').is_enabled()
    page.screenshot(path="browser-tests/artifacts/picture-view-new.png")
    page.keyboard.press("Escape")
    page.wait_for_selector("#picture-view", state="detached")


def test_a_take_goes_in_a_new_playlist_and_plays_from_it(page, app_server):
    made = make_song(page, app_server)
    card(page, made["id"]).locator('[data-act="playlist"]').click()
    page.wait_for_selector("#playlist-picker-modal:not(.hidden)")
    page.fill("#playlist-picker-new-name", "Harbour mix")
    page.click("#playlist-picker-create")
    deadline = time.time() + 15
    while not any(p.get("name") == "Harbour mix" and p.get("count", p.get("track_count", 1))
                  for p in api(app_server, "/api/playlists")):
        assert time.time() < deadline, "the playlist was not made"
        time.sleep(0.3)
    page.keyboard.press("Escape")
    page.click("#view-btn-playlists")
    page.get_by_text("Harbour mix").first.click()
    page.wait_for_selector("#playlist-tracks-body tr")
    page.click("#playlist-play-hero-btn")
    page.wait_for_function("() => { const a = document.getElementById('audio'); return !a.paused && a.currentTime > 0.3; }")
    page.click("#btn-play")
    page.wait_for_function("() => document.getElementById('audio').paused")


def test_a_new_space_holds_a_take_moved_into_it(page, app_server):
    made = make_song(page, app_server)
    page.click("#space-pick")
    page.click("#space-new")
    confirm(page, "Sea songs")
    page.wait_for_function("() => document.getElementById('takes-heading').textContent === 'Sea songs'")
    page.click("#space-pick")
    page.locator("#space-list .space-row", has_text="Default").first.click()
    page.wait_for_function("() => document.getElementById('takes-heading').textContent.startsWith('Default')")
    card(page, made["id"]).locator('[data-act="move"]').click()
    page.wait_for_selector("#move-modal:not(.hidden)")
    page.locator("#move-list").get_by_text("Sea songs").first.click()
    page.wait_for_function("(id) => !document.querySelector(`#takes article.take[data-id='${id}']`)", arg=made["id"])
    space = next(s for s in api(app_server, "/api/spaces") if s["name"] == "Sea songs")
    assert api(app_server, f"/api/takes/{made['id']}")["space_id"] == space["id"]


def test_the_score_of_a_take_opens_in_the_editor(page, app_server):
    made = make_song(page, app_server)
    card(page, made["id"]).locator('[data-act="open"]').click()
    page.wait_for_selector("#editor-modal:not(.hidden)")
    page.wait_for_function("() => document.getElementById('abc').value.includes('X:1')")
    assert page.locator("#abc").is_visible()


def open_settings(page):
    page.click("#brand")
    page.click("#menu-settings")
    page.wait_for_selector("#settings-modal:not(.hidden)")
    choice = page.locator('#settings-list [data-key="art.words"]')
    group = page.locator("#settings-list details.settings-group", has=page.locator('[data-key="art.words"]'))
    if group.get_attribute("open") is None:
        group.locator("summary").click()            # its group, opened as a person would
    return choice


def test_a_setting_is_kept(page, app_server):
    """Who describes a take's picture, changed in Settings: saved at once, and there after a reload."""
    choice = open_settings(page)
    assert choice.input_value() == "auto"
    choice.select_option("take")
    deadline = time.time() + 10
    while next(x for x in api(app_server, "/api/settings")["settings"] if x["key"] == "art.words")["value"] != "take":
        assert time.time() < deadline, "the setting was not saved"
        time.sleep(0.3)
    page.reload()
    page.wait_for_function("() => window.State && State.options && Object.keys(State.options).length > 0")
    choice = open_settings(page)
    assert choice.input_value() == "take"
    choice.select_option("auto")
    # Your own prompt for pictures: a box of two lines or more that grows as it is typed into, no more than 512
    # characters, saved when it is left.
    own = page.locator('#settings-list textarea[data-key="art.prompt"]')
    assert own.get_attribute("maxlength") == "512"
    before = own.bounding_box()["height"]
    words = "salt marsh, overcast, " * 12
    own.fill(words)
    own.dispatch_event("input")
    assert own.bounding_box()["height"] > before
    page.screenshot(path="browser-tests/artifacts/settings-own-prompt.png", full_page=False)
    own.blur()
    deadline = time.time() + 10
    while next(x for x in api(app_server, "/api/settings")["settings"] if x["key"] == "art.prompt")["value"] != words.strip():
        assert time.time() < deadline, "your own prompt was not saved"
        time.sleep(0.3)
    page.click("#settings-modal .wm-btn-close")
    page.wait_for_selector("#settings-modal", state="hidden")


def test_with_pictures_off_for_new_takes_a_picture_is_made_when_asked(page, app_server):
    """Take pictures set to make none by itself: a new take has none, its square still offers to make one, and the
    settings for how pictures are made stay on show."""
    choice = open_settings(page)
    page.locator('#settings-list [data-key="art.auto"]').select_option("off")
    deadline = time.time() + 10
    while next(x for x in api(app_server, "/api/settings")["settings"] if x["key"] == "art.auto")["value"] != "off":
        assert time.time() < deadline, "the setting was not saved"
        time.sleep(0.3)
    assert choice.is_visible()                        # how pictures are made, still shown
    page.keyboard.press("Escape")
    page.wait_for_function("() => window.State && State.pictures === false && State.canDraw === true", timeout=10000)
    try:
        made = make_song(page, app_server, style="lo-fi, rainy window")
        time.sleep(2)
        assert not api(app_server, f"/api/takes/{made['id']}/art")["has"]
        square = card(page, made["id"]).locator(".cover")
        square.click()
        page.wait_for_selector("#cover-popup:not(.hidden) .cover-popup-make:not([disabled])")
        page.click("#cover-popup .cover-popup-make")
        page.wait_for_function("(id) => { const c = document.querySelector(`#takes article.take[data-id='${id}'] .cover`);"
                               " return c && c.classList.contains('has-art'); }", arg=made["id"], timeout=PICTURE_WAIT)
        # And the visualizer's own button to make a new one.
        page.keyboard.press("Escape")
        card(page, made["id"]).locator('[data-act="play"]').click()
        page.wait_for_function("() => !document.getElementById('audio').paused")
        page.keyboard.press("v")
        page.wait_for_function("() => window.Visualizer && Visualizer.isOpen")
        page.wait_for_selector("#vis-btn-picture", state="visible")
        page.evaluate("() => document.getElementById('audio').pause()")
    finally:
        urllib_put(app_server, "/api/settings", {"key": "art.auto", "value": "on"})


def urllib_put(app_server, path, body):
    import json
    import urllib.request
    request = urllib.request.Request(app_server["url"] + path, data=json.dumps(body).encode(), method="PUT",
                                     headers={"Content-Type": "application/json", "Origin": app_server["url"]})
    urllib.request.urlopen(request, timeout=10).read()


def test_a_greyed_out_lyrics_choice_shows_whisper_and_keeps_the_one_on_file(page, app_server):
    """Lyrics from a recording, left on External LLM while the LLM is local: greyed out, it shows Whisper, which is
    what is used, and saves nothing; with External LLM as the provider, the choice on file is back."""
    import json
    import urllib.request

    def put(key, value):
        req = urllib.request.Request(app_server["url"] + "/api/settings", method="PUT", data=json.dumps({"key": key, "value": value}).encode(),
                                     headers={"Content-Type": "application/json"})
        urllib.request.urlopen(req).read()

    def on_file():
        return next(x for x in api(app_server, "/api/settings")["settings"] if x["key"] == "lyrics.transcriber")["value"]
    put("lyrics.transcriber", "llm")
    put("llm.provider", "local")
    page.reload()
    page.wait_for_function("() => window.State && State.options && Object.keys(State.options).length > 0")
    open_settings(page)
    choice = page.locator('#settings-list [data-key="lyrics.transcriber"]')
    group = page.locator("#settings-list details.settings-group", has=page.locator('[data-key="lyrics.transcriber"]'))
    if group.get_attribute("open") is None:
        group.locator("summary").click()
    assert choice.is_disabled() and choice.input_value() == "whisper"
    assert "Whisper is used" in page.locator('#settings-list [data-needs="lyrics.transcriber"]').inner_text()
    assert on_file() == "llm"
    page.locator('#settings-list [data-key="llm.provider"]').select_option("external")
    page.wait_for_function("() => !document.querySelector('#settings-list [data-key=\"lyrics.transcriber\"]').disabled")
    assert choice.input_value() == "llm"
    choice.select_option("whisper")
    deadline = time.time() + 10
    while on_file() != "whisper":
        assert time.time() < deadline, "the choice was not saved"
        time.sleep(0.3)
    put("llm.provider", "local")

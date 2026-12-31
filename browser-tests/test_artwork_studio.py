"""The Artwork Studio, as a person uses it: previous covers, text on the cover, and the ways out of the studio."""
import struct
import time
import zlib

import pytest

pytest.importorskip("playwright.sync_api")

from helpers import api, confirm, make_song  # noqa: E402


def solid_png(rgb, size=64):
    """A plain square PNG of one colour, written by hand so the test needs nothing else."""
    row = b"\x00" + bytes(rgb) * size
    raw = row * size

    def chunk(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)

    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", size, size, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b""))


def upload(page, app_server, take_id, rgb):
    # A new song has its own picture made first: wait for that, as a person would.
    deadline = time.time() + 60
    while time.time() < deadline:
        now = art(app_server, take_id)
        # Before its job is queued a new song's picture reads as none: wait for the picture itself.
        if now["state"] not in ("queued", "writing", "drawing", "cutting") and (now["has"] or now["state"] == "failed"):
            break
        time.sleep(0.3)
    res = page.request.post(f"{app_server['url']}/api/takes/{take_id}/art/upload",
                            multipart={"image": {"name": "cover.png", "mimeType": "image/png", "buffer": solid_png(rgb)}})
    assert res.ok, res.text()


def art(app_server, take_id):
    return api(app_server, f"/api/takes/{take_id}/art")


def open_studio(page, take_id, history=True):
    page.evaluate("(id) => window.ArtworkStudio.openForTake({ id: id })", take_id)
    page.wait_for_selector("#artwork-modal:not(.hidden) #art-canvas")
    if history:
        # Only a take whose picture replaced another has previous covers: a new song may have none of its own.
        page.wait_for_function("() => document.querySelectorAll('.art-hist-item').length > 0")


def studio_open(page):
    return page.evaluate("() => window.ArtworkStudio.isOpen()")


def saved_text(app_server, take_id):
    ov = art(app_server, take_id)["overlay"] or {}
    return [layer.get("text") for layer in ov.get("layers") or []]


def wait_art(app_server, take_id, test, timeout=15):
    """Until the take's picture, as the server has it, passes test.  (Asked from here: a page function that returns
    a promise is truthy at once to wait_for_function, so it would not wait at all.)"""
    deadline = time.time() + timeout
    while True:
        now = art(app_server, take_id)
        if test(now):
            return now
        assert time.time() < deadline, f"the picture never got there: {now}"
        time.sleep(0.2)


def wait_saved(app_server, take_id, text):
    return wait_art(app_server, take_id,
                    lambda a: bool(a["overlay"] and any(layer.get("text") == text for layer in a["overlay"]["layers"])))


def test_text_on_the_cover_saves_itself(page, app_server):
    song = make_song(page, app_server)
    upload(page, app_server, song["id"], (200, 40, 40))
    upload(page, app_server, song["id"], (40, 40, 200))
    open_studio(page, song["id"])

    # A layout goes onto the cover by itself, and there is no button to press.
    page.click('[data-art-tab="text"]')
    page.click('[data-text-preset="classic"]')
    page.wait_for_function("() => document.getElementById('art-status-pill').textContent === 'Edited'")
    assert page.locator("#art-btn-save-overlay").is_hidden()
    assert art(app_server, song["id"])["has_base"] is True

    # Typing saves too, and the box keeps the focus while it does.
    page.fill("#art-layer-text", "Brass Lantern")
    wait_saved(app_server, song["id"], "Brass Lantern")
    assert page.evaluate("() => document.activeElement && document.activeElement.id") == "art-layer-text"

    # Moving the text saves where it was dropped.
    box = page.locator("#art-canvas").bounding_box()
    before = art(app_server, song["id"])["overlay"]["layers"][0]
    page.mouse.move(box["x"] + box["width"] * 0.5, box["y"] + box["height"] * 0.14)
    page.mouse.down()
    page.mouse.move(box["x"] + box["width"] * 0.5, box["y"] + box["height"] * 0.6, steps=8)
    page.mouse.up()
    wait_art(app_server, song["id"], lambda a: a["overlay"]["layers"][0]["y"] > before["y"] + 0.2)

    # An edit closed straight after is saved on the way out, with nothing to answer.
    page.fill("#art-layer-text", "Brass Lantern Two")
    page.keyboard.press("Escape")
    page.keyboard.press("Escape")
    page.wait_for_function("() => !window.ArtworkStudio.isOpen()")
    assert page.locator("#confirm-modal").is_hidden()
    assert saved_text(app_server, song["id"]) == ["Brass Lantern Two", ""]

    # Clear takes the text off the cover, back to the clean picture.
    open_studio(page, song["id"])
    page.click('[data-art-tab="text"]')
    page.click('[data-text-preset="clear"]')
    page.wait_for_function("() => document.getElementById('art-status-pill').textContent === 'Ready'")
    assert art(app_server, song["id"])["overlay"] is None


def test_title_and_artist_tabs_and_layouts_kept_as_left(page, app_server):
    song = make_song(page, app_server)
    upload(page, app_server, song["id"], (40, 120, 90))
    open_studio(page, song["id"], history=False)
    page.click('[data-art-tab="text"]')
    page.click('[data-text-preset="classic"]')

    # Title and Artist are always there as tabs; the artist line is typed in its own tab.
    tabs = page.locator(".art-text-tab-name").all_inner_texts()
    assert tabs == ["Title", "Artist"]
    page.locator(".art-text-tab-name", has_text="Artist").click()
    page.fill("#art-layer-text", "Mira Coastline")
    wait_saved(app_server, song["id"], "Mira Coastline")
    layers = art(app_server, song["id"])["overlay"]["layers"]
    assert [layer["role"] for layer in layers] == ["title", "artist"]
    assert layers[1]["y"] > layers[0]["y"] and layers[1]["size"] < layers[0]["size"]

    # A title moved to the foot of the cover in Classic is still there after a trip through another layout.
    page.locator(".art-text-tab-name", has_text="Title").click()
    page.click('[data-anchor="bc"]')
    page.click('[data-text-preset="minimal"]')
    page.click('[data-text-preset="classic"]')
    wait_art(app_server, song["id"],
             lambda a: bool(a["overlay"]) and a["overlay"]["layout"] == "classic" and a["overlay"]["layers"][0]["y"] > 0.8)
    now = art(app_server, song["id"])["overlay"]["layers"]
    assert now[1]["text"] == "Mira Coastline"

    # + adds a further line, which can be deleted; Title and Artist cannot.
    page.click("#art-btn-add-layer")
    assert page.locator(".art-text-tab-name").all_inner_texts() == ["Title", "Artist", "Text 3"]
    assert page.locator(".art-text-tab [data-layer-del]").count() == 1
    page.click(".art-text-tab [data-layer-del]")
    assert page.locator(".art-text-tab-name").all_inner_texts() == ["Title", "Artist"]

    # The next cover offers the artist last typed.
    page.evaluate("() => window.ArtworkStudio.close()")
    page.wait_for_function("() => !window.ArtworkStudio.isOpen()")
    other = make_song(page, app_server)
    upload(page, app_server, other["id"], (90, 40, 120))
    open_studio(page, other["id"], history=False)
    page.click('[data-art-tab="text"]')
    # A layout brings the artist last typed with the title; the empty Artist box offers it, and clicking in puts it there.
    page.click('[data-text-preset="minimal"]')
    wait_saved(app_server, other["id"], "Mira Coastline")
    page.click('[data-text-preset="clear"]')
    page.locator(".art-text-tab-name", has_text="Artist").click()
    assert page.get_attribute("#art-layer-text", "placeholder") == "Mira Coastline"
    page.click("#art-layer-text")
    assert page.input_value("#art-layer-text") == "Mira Coastline"
    page.keyboard.type("Pell Harbour")
    wait_saved(app_server, other["id"], "Pell Harbour")
    assert saved_text(app_server, other["id"])[1] == "Pell Harbour"


@pytest.mark.parametrize("wait_for_it", [True, False], ids=["after", "while-made"])
def test_a_picture_made_from_the_full_view_shows_in_the_studio(page, app_server, wait_for_it):
    song = make_song(page, app_server)
    upload(page, app_server, song["id"], (200, 40, 40))
    upload(page, app_server, song["id"], (40, 40, 200))
    open_studio(page, song["id"])
    before = art(app_server, song["id"])
    shown = "() => document.querySelectorAll('[data-hist-restore]').length"      # the uploads are listed the same way

    page.click("#art-canvas")
    page.wait_for_selector("#picture-view")
    page.click('#picture-view [data-pic="make"]')
    if wait_for_it:
        wait_art(app_server, song["id"], lambda a: a["state"] == "ready" and a["v"] != before["v"], timeout=60)
    page.keyboard.press("Escape")
    page.wait_for_selector("#picture-view", state="detached")

    # Back in the studio, it follows the new picture to the end: made and shown, the uploaded one among the previous
    # covers.  (The stand-in engine draws the same picture every time, so the count of previous covers stays put.)
    page.wait_for_function("() => document.getElementById('art-status-pill').textContent === 'Ready'"
                           " && !document.getElementById('art-btn-generate').classList.contains('is-busy')"
                           " && !document.getElementById('art-meta-bar').textContent.includes('Uploaded image')",
                           timeout=60000)
    now = art(app_server, song["id"])
    assert now["v"] != before["v"]
    page.wait_for_function(f"(n) => ({shown})() === n", arg=len(now["history"]))


def test_the_full_view_makes_the_picture_as_the_studio_is_set(page, app_server):
    song = make_song(page, app_server)
    upload(page, app_server, song["id"], (200, 40, 40))
    open_studio(page, song["id"], history=False)
    page.select_option("#art-guided-title-pos", "top left")
    page.click("#art-canvas")
    page.wait_for_selector("#picture-view")
    with page.expect_request(lambda r: r.method == "POST" and r.url.endswith(f"/api/takes/{song['id']}/art")) as req:
        page.click('#picture-view [data-pic="make"]')
    body = req.value.post_data_json
    assert body["title_on_cover"] == "top left" and body["mode"] == "guided"
    page.keyboard.press("Escape")
    page.wait_for_function("() => !document.getElementById('art-btn-generate').classList.contains('is-busy')", timeout=60000)


# The page may ask for the take's picture just as the default background takes it away: that one answers 404.
@pytest.mark.console_allows("status of 404")
def test_previous_covers_restore_remove_and_the_default_background(page, app_server):
    song = make_song(page, app_server)
    upload(page, app_server, song["id"], (10, 120, 10))
    upload(page, app_server, song["id"], (120, 10, 120))
    open_studio(page, song["id"])

    # Text saved on the current cover survives a trip through Previous covers.
    page.click('[data-art-tab="text"]')
    page.click('[data-text-preset="minimal"]')
    page.wait_for_function("() => document.getElementById('art-status-pill').textContent === 'Edited'")
    page.locator(".art-hist-item").first.click()
    page.wait_for_function("() => document.getElementById('art-status-pill').textContent === 'Ready'")
    page.wait_for_selector(".art-notice.good")
    page.locator(".art-hist-item").first.click()
    page.wait_for_function("() => document.getElementById('art-status-pill').textContent === 'Edited'")
    now = art(app_server, song["id"])
    assert now["has_base"] is True and now["overlay"]["layers"]
    # A message that says something went right goes by itself.
    page.wait_for_selector(".art-notice.good", state="hidden", timeout=8000)

    # Removing a previous cover can be undone; closing the studio carries the removal out.
    count = len(art(app_server, song["id"])["history"])
    shown = "() => document.querySelectorAll('.art-hist-item:not([data-up-use])').length"
    page.locator(".art-hist-item").first.hover()
    page.locator(".art-hist-del").first.click()
    page.wait_for_function(f"(n) => ({shown})() === n", arg=count - 1)
    page.click(".art-notice-act")
    page.wait_for_function(f"(n) => ({shown})() === n", arg=count)
    page.locator(".art-hist-item").first.hover()
    page.locator(".art-hist-del").first.click()
    page.wait_for_function(f"(n) => ({shown})() === n", arg=count - 1)
    assert len(art(app_server, song["id"])["history"]) == count
    page.click("#artwork-modal .wm-btn-close")
    page.wait_for_function("() => !window.ArtworkStudio.isOpen()")
    wait_art(app_server, song["id"], lambda a: len(a["history"]) == count - 1)

    # The default background keeps the cover it replaces among the previous covers.
    page.evaluate("(id) => window.ArtworkStudio.openForTake({ id: id })", song["id"])
    page.wait_for_selector("#artwork-modal:not(.hidden) #art-canvas")
    page.wait_for_function("() => document.getElementById('art-status-pill').textContent === 'Edited'")
    page.click("#art-btn-default")
    page.wait_for_selector("#confirm-modal:not(.hidden)")
    assert "Previous covers" in page.inner_text("#confirm-message")
    confirm(page)
    page.wait_for_function(f"(n) => ({shown})() === n", arg=count)
    after = art(app_server, song["id"])
    assert after["plain"] is True and len(after["history"]) == count
    # The picture goes from the studio at once, not when it is next opened; and stays gone.
    page.wait_for_selector("#art-blank-state:not(.hidden)")
    time.sleep(1.5)
    assert page.locator("#art-canvas").get_attribute("class") and "hidden" in page.locator("#art-canvas").get_attribute("class")


# As above: the default background takes the picture away while the page may still ask for it.
@pytest.mark.console_allows("status of 404")
def test_text_on_a_blank_cover_waits_for_a_picture(page, app_server):
    song = make_song(page, app_server)
    upload(page, app_server, song["id"], (10, 120, 10))
    open_studio(page, song["id"])
    page.click("#art-btn-default")
    confirm(page)
    page.wait_for_selector("#art-blank-state:not(.hidden)")
    count = len(wait_art(app_server, song["id"], lambda a: a["plain"])["history"])

    # Text on the blank cover is kept as a layout: no cover is made of it, and none goes among the previous covers.
    page.click('[data-art-tab="text"]')
    page.click('[data-text-preset="classic"]')
    page.fill("#art-layer-text", "Brass Lantern")
    now = wait_saved(app_server, song["id"], "Brass Lantern")
    assert now["has"] is False and now["has_base"] is False and len(now["history"]) == count
    page.evaluate("() => window.ArtworkStudio.close()")
    page.wait_for_function("() => !window.ArtworkStudio.isOpen()")

    # A picture that comes later gets the text when the studio next opens, and the blank one is not a previous cover.
    upload(page, app_server, song["id"], (40, 40, 200))
    assert art(app_server, song["id"])["overlay"]["layers"][0]["text"] == "Brass Lantern"
    open_studio(page, song["id"], history=False)
    now = wait_art(app_server, song["id"], lambda a: a["has"] and a["has_base"])
    assert now["overlay"]["layers"][0]["text"] == "Brass Lantern" and len(now["history"]) == count

    # Download saves the cover as it shows: with its text, or the clean picture under Clean base.
    with page.expect_download() as dl:
        page.click("#art-btn-download")
    assert not dl.value.suggested_filename.endswith("-clean.png")
    page.click('[data-preview-base="1"]')
    with page.expect_download() as dl:
        page.click("#art-btn-download")
    assert dl.value.suggested_filename.endswith("-clean.png")


def test_the_text_goes_onto_other_takes_with_their_own_titles(page, app_server):
    other = make_song(page, app_server)
    song = make_song(page, app_server)
    upload(page, app_server, song["id"], (200, 120, 40))
    upload(page, app_server, other["id"], (40, 120, 200))
    open_studio(page, song["id"], history=False)
    page.click('[data-art-tab="text"]')
    # There from the start, usable once the cover has text: typing turns it on without a repaint.
    assert page.locator("#art-btn-apply-open").is_disabled()
    page.fill("#art-layer-text", "Brass Lantern")
    page.wait_for_function("() => !document.getElementById('art-btn-apply-open').disabled")
    page.fill("#art-layer-text", "")
    page.wait_for_function("() => document.getElementById('art-btn-apply-open').disabled")
    page.click('[data-text-preset="classic"]')
    page.locator(".art-text-tab-name", has_text="Artist").click()
    page.fill("#art-layer-text", "Mira Coastline")
    wait_saved(app_server, song["id"], "Mira Coastline")

    # Only the take ticked gets it: each keeps its own title, with this cover's artist and lettering.
    page.click("#art-btn-apply-open")
    page.wait_for_selector(".art-apply-panel")
    for box in page.locator("[data-apply-take]").all():
        if box.get_attribute("data-apply-take") != other["id"]:
            box.uncheck()
    page.click("#art-btn-apply-go")
    # Takes from earlier tests in this space may have text, which unticked takes lose: that is asked first.
    page.wait_for_selector(".art-notice.good, #confirm-modal:not(.hidden)")
    if page.locator("#confirm-modal:not(.hidden)").count():
        confirm(page)
    page.wait_for_selector(".art-notice.good")
    got = art(app_server, other["id"])
    assert [layer["text"] for layer in got["overlay"]["layers"]] == [other["title"], "Mira Coastline"]
    assert got["has_base"] is True
    mine = art(app_server, song["id"])["overlay"]["layers"]
    assert got["overlay"]["layers"][1]["font"] == mine[1]["font"] and got["overlay"]["layout"] == "classic"

    # None, then Apply, takes the text off the takes left unticked, once that is confirmed.
    page.click("#art-btn-apply-open")
    page.click('[data-apply-all="0"]')
    assert page.locator("[data-apply-take]:checked").count() == 0
    page.click("#art-btn-apply-go")
    confirm(page)
    page.wait_for_selector(".art-notice.good")
    wait_art(app_server, other["id"], lambda a: a["overlay"] is None and a["has"])
    # All ticks them again.
    page.click("#art-btn-apply-open")
    page.click('[data-apply-all="0"]')
    page.click('[data-apply-all="1"]')
    assert page.locator("[data-apply-take]:not(:checked)").count() == 0


def test_prompt_tab_style_and_lettering(page, app_server):
    song = make_song(page, app_server)
    upload(page, app_server, song["id"], (90, 90, 30))
    open_studio(page, song["id"], history=False)
    page.wait_for_selector(".art-style-preview")

    # With the default style on, the style is shown, not an editable box that looks like the user's own.
    assert page.locator(".art-style-preview").is_visible()
    assert page.locator("#art-guided-style").count() == 0
    page.locator('[data-guided-toggle="useDefaultStyle"]').evaluate("el => el.click()")
    assert page.locator("#art-guided-style").input_value() == ""
    page.fill("#art-guided-style", "35mm film, grainy")
    payload = page.evaluate("() => { const b = document.getElementById('art-guided-style'); return b.value; }")
    assert payload == "35mm film, grainy"

    # The model's lettering is grouped, and points to the Text tab for exact text.
    assert page.locator(".art-group-head").inner_text().lower() == "lettered by the image model"
    page.click('[data-goto-tab="text"]')
    assert page.locator('[data-art-tab="text"].active').count() == 1


# A cover brought back leaves the previous ones, while the page may still ask for its small picture there.
@pytest.mark.console_allows("status of 404")
def test_a_previous_cover_shows_at_once_however_quickly_it_is_brought_back(page, app_server):
    """Two covers changed within one second have the same time on them: the second one still has to be shown."""
    song = make_song(page, app_server)
    upload(page, app_server, song["id"], (10, 120, 10))
    upload(page, app_server, song["id"], (120, 10, 120))
    open_studio(page, song["id"])
    pixel = "() => { const c = document.getElementById('art-canvas'); return c.getContext('2d').getImageData(c.width / 2, c.height / 2, 1, 1).data[1]; }"
    page.wait_for_function(f"() => ({pixel})() === 10")
    shown = art(app_server, song["id"])

    def same_second(route):
        got = route.fetch()
        route.fulfill(response=got, json={**got.json(), "v": shown["v"]})

    page.route("**/art/history/*/restore", same_second)
    green = next(h["id"] for h in shown["history"] if h["digest"] in {u["id"] for u in shown["uploads"]})
    page.click(f'[data-hist-restore="{green}"]')
    page.wait_for_function(f"() => ({pixel})() === 120")

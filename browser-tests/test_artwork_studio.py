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
    while art(app_server, take_id)["state"] in ("queued", "writing", "drawing", "cutting") and time.time() < deadline:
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


def test_unsaved_text_is_never_lost_without_asking(page, app_server):
    song = make_song(page, app_server)
    upload(page, app_server, song["id"], (200, 40, 40))
    upload(page, app_server, song["id"], (40, 40, 200))
    open_studio(page, song["id"])

    page.click('[data-art-tab="text"]')
    page.click('[data-text-preset="classic"]')
    assert page.locator("#art-btn-save-overlay.dirty").is_visible()

    # Esc in a text box only leaves the box.
    page.click("#art-layer-text")
    page.keyboard.press("Escape")
    assert studio_open(page)
    assert page.locator("#confirm-modal").is_hidden()

    # Esc again would close: it asks first, and Keep editing keeps everything.
    page.keyboard.press("Escape")
    page.wait_for_selector("#confirm-modal:not(.hidden)")
    assert "not been saved" in page.inner_text("#confirm-message")
    page.click("#confirm-cancel")
    assert studio_open(page)
    assert page.locator("#art-btn-save-overlay.dirty").is_visible()

    # Restoring a previous cover asks too.
    page.locator(".art-hist-item").first.click()
    page.wait_for_selector("#confirm-modal:not(.hidden)")
    page.click("#confirm-cancel")
    assert art(app_server, song["id"])["has_base"] is False

    # The full view shows the editor's picture, unsaved text and all.
    page.click("#art-canvas")
    page.wait_for_selector("#picture-view")
    assert page.locator("#picture-view img").get_attribute("src").startswith("blob:")
    page.keyboard.press("Escape")
    page.wait_for_selector("#picture-view", state="detached")

    page.click("#art-btn-save-overlay")
    page.wait_for_function("() => document.getElementById('art-status-pill').textContent === 'Edited'")
    page.keyboard.press("Escape")
    page.wait_for_function("() => !window.ArtworkStudio.isOpen()")
    assert page.locator("#confirm-modal").is_hidden()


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
    page.click("#art-btn-save-overlay")
    page.wait_for_function("() => document.getElementById('art-status-pill').textContent === 'Edited'")
    page.locator(".art-hist-item").first.click()
    page.wait_for_function("() => document.getElementById('art-status-pill').textContent === 'Ready'")
    assert page.locator(".art-notice.good").is_visible()
    page.locator(".art-hist-item").first.click()
    page.wait_for_function("() => document.getElementById('art-status-pill').textContent === 'Edited'")
    now = art(app_server, song["id"])
    assert now["has_base"] is True and now["overlay"]["layers"]
    # A message that says something went right goes by itself.
    page.wait_for_selector(".art-notice.good", state="hidden", timeout=8000)

    # Removing a previous cover can be undone; closing the studio carries the removal out.
    count = len(art(app_server, song["id"])["history"])
    shown = "() => document.querySelectorAll('.art-hist-item').length"
    page.locator(".art-hist-item").first.hover()
    page.locator(".art-hist-del").first.click()
    page.wait_for_function(f"(n) => ({shown})() === n", arg=count - 1)
    page.click(".art-notice-act")
    page.wait_for_function(f"(n) => ({shown})() === n", arg=count)
    page.locator(".art-hist-item").first.hover()
    page.locator(".art-hist-del").first.click()
    page.wait_for_function(f"(n) => ({shown})() === n", arg=count - 1)
    assert len(art(app_server, song["id"])["history"]) == count
    page.click("#art-btn-close")
    page.wait_for_function("() => !window.ArtworkStudio.isOpen()")
    page.wait_for_function("([id, n]) => fetch('/api/takes/' + id + '/art').then(r => r.json())"
                           ".then(a => a.history.length === n)", arg=[song["id"], count - 1])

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

"""A song heard while it is still being made: moving about in what there is of it, and what the bar shows."""
import json
import urllib.request

import pytest

from helpers import WORDS, new_take_id, open_new, take_ids, wait_take

NOW = "() => document.getElementById('audio').currentTime"
SRC = "() => document.getElementById('audio').getAttribute('src') || ''"


def tell(app_server, path, **body):
    urllib.request.urlopen(urllib.request.Request(app_server["engine"] + path, json.dumps(body).encode(), {"Content-Type": "application/json"}), timeout=10).read()


@pytest.fixture
def held(page, app_server):
    """A song being rendered, twelve seconds of which can be heard, and its player playing them."""
    tell(app_server, "/hold", on=True)
    try:
        before = take_ids(page)
        open_new(page, "Song")
        page.fill("#style", "bright indie pop, female vocal")
        page.fill("#lyrics", WORDS)
        page.click("#create-song")
        ident = new_take_id(page, before)
        wait_take(app_server, ident, status="running")
        page.wait_for_function("""async id => { const now = (await (await fetch('/api/state')).json()).current || {};
                                  return now.kind === 'render' && now.id === id; }""", arg=ident, timeout=30000)
        tell(app_server, "/piece", start=0, seconds=12)
        page.wait_for_function("() => /early$/.test(document.getElementById('audio').getAttribute('src') || '')")
        yield ident
        tell(app_server, "/hold", on=False)
        wait_take(app_server, ident)
    finally:
        tell(app_server, "/hold", on=False)


def at(page, seconds):
    """A click on the bar, at so many seconds of the song."""
    box, length = page.locator("#wave").bounding_box(), page.evaluate("() => songLength()")
    page.mouse.click(box["x"] + box["width"] * seconds / length, box["y"] + box["height"] / 2)


def filled(page):
    """How far along the bar there is a waveform, in seconds."""
    return page.evaluate("() => wave.peaks ? (1 + wave.peaks.reduce((last, p, i) => p > 0 ? i : last, -1)) / wave.peaks.length * songLength() : 0")


def test_moving_about_in_a_song_still_being_made(page, app_server, held):
    page.wait_for_function("() => document.getElementById('t-total').textContent.startsWith('~')")
    page.wait_for_function("() => wave.peaks && wave.peaks.some(p => p > 0)")
    length = page.evaluate("() => songLength()")
    assert length > 12 and filled(page) == pytest.approx(11.9, abs=0.3)                # so far, over the length its score says

    at(page, 8)
    page.wait_for_function("() => /from=/.test(document.getElementById('audio').getAttribute('src'))")
    page.wait_for_function("() => !document.getElementById('audio').paused && document.getElementById('audio').currentTime > 8.3")
    assert page.evaluate(NOW) < 10.5
    at(page, 2)
    page.wait_for_function("() => { const t = document.getElementById('audio').currentTime; return t > 2.3 && t < 5; }")
    at(page, length - 0.5)                                                             # not made yet: the last of what is
    page.wait_for_function("() => { const t = document.getElementById('audio').currentTime; return t > 9.5 && t < 12; }")

    tell(app_server, "/piece", start=11.88, seconds=8)
    page.wait_for_function("() => wave.peaks.reduce((last, p, i) => p > 0 ? i : last, -1) / wave.peaks.length * songLength() > 15")
    page.wait_for_function("() => document.getElementById('audio').currentTime > 12.5", timeout=15000)      # played on into it
    at(page, 16)
    page.wait_for_function("() => document.getElementById('audio').currentTime > 16.2")
    assert page.evaluate("() => !/~/.test(document.getElementById('t-now').textContent)")


def test_a_paused_song_still_being_made_is_moved_and_goes_on_into_the_finished_take(page, app_server, held):
    page.wait_for_function("() => Early.length() > 12")
    page.evaluate("() => document.getElementById('audio').pause()")
    at(page, 6)
    page.wait_for_function("() => /from=/.test(document.getElementById('audio').getAttribute('src'))")
    page.wait_for_timeout(500)
    assert page.evaluate("() => document.getElementById('audio').paused") and page.evaluate(NOW) == pytest.approx(6, abs=0.2)
    page.evaluate("() => nudge(-3)")
    page.wait_for_function("() => /from=(2[.]9|3[.]0)/.test(document.getElementById('audio').getAttribute('src'))")
    page.click("#btn-play")
    page.wait_for_function("() => document.getElementById('audio').currentTime > 3.4")
    tell(app_server, "/hold", on=False)
    wait_take(app_server, held)
    page.wait_for_function("() => !Early.growing() && !document.getElementById('t-total').textContent.startsWith('~')", timeout=20000)
    at(page, 10)
    page.wait_for_function("() => /audio/.test(document.getElementById('audio').getAttribute('src'))")
    page.wait_for_function("() => { const t = document.getElementById('audio').currentTime; return t > 10.1 && t < 13; }")


@pytest.mark.console_allows("404 (Not Found)")
def test_a_move_the_server_could_not_follow_lands_in_the_finished_take(page, app_server, held):
    """The song finished between two requests: what was being made is let go, and there is only the take."""
    page.wait_for_function("() => Early.length() > 12")
    page.route("**/early?from=*", lambda route: route.fulfill(status=404, json={"detail": "nothing to hear of this take yet"}))
    at(page, 7)
    page.wait_for_function("() => document.getElementById('audio').error")
    tell(app_server, "/hold", on=False)
    page.wait_for_function("() => /audio/.test(document.getElementById('audio').getAttribute('src'))", timeout=20000)
    page.wait_for_function("() => { const t = document.getElementById('audio').currentTime; return t > 7.1 && t < 12; }")

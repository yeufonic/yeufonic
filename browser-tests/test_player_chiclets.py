"""J (Jam), R (Refine) and A (Artwork studio) by the player: there once a take is chosen, lit when it has Jam passes or a picture."""
import pytest

pytest.importorskip("playwright.sync_api")

from helpers import make_song  # noqa: E402
from test_artwork_studio import upload  # noqa: E402


def test_j_and_a_follow_the_chosen_take(page, app_server):
    order = page.evaluate("() => Array.from(document.querySelectorAll('.transport > button')).slice(0, 6).map(b => b.id)")
    assert order == ["btn-hotkeys", "btn-click-take", "btn-jam-take", "btn-refine-take", "btn-art-take", "btn-fx-rack"]

    song = make_song(page, app_server)
    upload(page, app_server, song["id"], (30, 90, 160))
    page.evaluate("() => window.loadTakes && window.loadTakes()")
    page.wait_for_selector("#btn-art-take.lit")
    assert page.locator("#btn-jam-take").is_visible()
    assert page.locator("#btn-refine-take").is_visible()
    assert "lit" not in (page.get_attribute("#btn-jam-take", "class") or "")

    # A Jam with a pass of its own lights J.
    page.evaluate("""(id) => {
      const all = JSON.parse(localStorage.getItem('yue2.jam.sessions') || '{}');
      all['take:' + id] = { savedAt: Date.now(), parts: [], passes: [{ id: id, isSeed: true }, { id: 'pass-1' }] };
      localStorage.setItem('yue2.jam.sessions', JSON.stringify(all));
      paintTransport();
    }""", song["id"])
    page.wait_for_selector("#btn-jam-take.lit")

    # A opens the Artwork studio on that take, as the key does.
    page.click("#btn-art-take")
    page.wait_for_function("() => window.ArtworkStudio.isOpen()")

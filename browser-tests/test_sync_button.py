"""Sync to audio is offered for a take the visualizer first saw before it had any audio."""
import json

import pytest

pytest.importorskip("playwright.sync_api")

from helpers import make_song  # noqa: E402


def test_sync_to_audio_comes_once_the_take_is_rendered(page, app_server):
    made = make_song(page, app_server)
    page.wait_for_function("(id) => (takeById(id) || {}).has_audio", arg=made["id"])
    refused = {"has": False, "running": False, "can_sync": False}
    page.route("**/sync-lyrics", lambda route: route.fulfill(content_type="application/json", body=json.dumps(refused)))
    page.evaluate("""(id) => { const take = takeById(id); State.syncStatus = {}; Visualizer.syncCache = {};
        const real = take.has_audio; take.has_audio = false;                       // as it was while it was being made
        Visualizer.currentTake = null; Visualizer.setTake({ ...take, duration: null });
        window.wasReal = real; }""", made["id"])
    page.wait_for_function("(id) => !Visualizer.syncInFlight[id]", arg=made["id"])
    page.unroute("**/sync-lyrics")
    page.evaluate("""(id) => { const take = takeById(id); take.has_audio = window.wasReal; Visualizer.setTake(take);
        Visualizer.setMode('karaoke'); Visualizer.toggle(true); }""", made["id"])
    page.wait_for_function("(id) => (Visualizer.syncCache[id] || {}).can_sync", arg=made["id"], timeout=5000)
    button = page.locator("#vis-btn-sync-audio")
    button.wait_for(state="visible")
    assert button.inner_text() == "Sync to audio"
    page.evaluate("(id) => { selectTake(takeById(id)); }", made["id"])
    assert page.evaluate("(id) => State.syncStatus[id].can_sync", made["id"])

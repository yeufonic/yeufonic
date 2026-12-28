"""Harmony and Plan variety on an open song: changed, they lead to a new plan, since they do nothing to a score already written."""
import pytest

pytest.importorskip("playwright.sync_api")

from helpers import make_song  # noqa: E402


def shown(page):
    return page.evaluate("[document.getElementById('variety').value, document.getElementById('harmony').value]")


def choose(page, variety, harmony):
    page.evaluate("""([variety, harmony]) => { for (const [id, value] of [['variety', variety], ['harmony', harmony]]) {
        const box = document.getElementById(id); box.value = value;
        box.dispatchEvent(new Event('input', {bubbles: true})); box.dispatchEvent(new Event('change', {bubbles: true})); } }""",
                  [variety, harmony])


def test_a_changed_setting_on_an_open_song_leads_to_a_new_plan(page, app_server):
    make_song(page, app_server)
    page.evaluate("() => { selectTake(State.takes[0]); openEditor('song'); }")
    render, plan = page.locator("#foot-render"), page.locator("#create-song")
    render.wait_for(state="visible")
    choose(page, "lively", "2")
    render.wait_for(state="hidden")
    assert plan.inner_text() == "Write new score plan" and plan.is_visible()
    # The same card chosen again keeps what was set; set back to the take's own, its score leads again.
    page.evaluate("() => { selectTake(State.takes[0]); }")
    assert shown(page) == ["lively", "2"]
    with page.expect_request(lambda r: r.method == "POST" and r.url.endswith("/api/songs")) as sent:
        plan.click()
    body = sent.value.post_data_json
    assert (body["variety"], body["harmony"]) == ("lively", 2)


def test_the_takes_own_settings_put_render_this_score_back(page, app_server):
    make_song(page, app_server)
    page.evaluate("() => { selectTake(State.takes[0]); openEditor('song'); }")
    own = shown(page)
    choose(page, "wild", "4")
    page.locator("#foot-render").wait_for(state="hidden")
    choose(page, *own)
    page.locator("#foot-render").wait_for(state="visible")

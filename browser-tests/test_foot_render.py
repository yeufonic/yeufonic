"""A song opened from the library with its score: the foot offers Render this score as the main button, with Write
score plan stepping back beside its tick box, so a take can be heard again with a new voice or a new LoRA without
writing a new tune. A new song keeps the foot as it was."""
from helpers import card, make_song, new_take_id, take, take_ids, wait_take


def _edit(page, take_id):
    """Choose the take in the library, then the panel's Edit and render again."""
    card(page, take_id).locator(".take-title").click()
    page.click('button[data-sheet="edit"]')
    page.wait_for_selector("#style", state="visible")


def _foot(page):
    return page.evaluate("""() => {
        const render = document.getElementById('foot-render');
        const plan = document.getElementById('create-song');
        const shown = el => !!el && !el.classList.contains('hidden') && el.offsetParent !== null;
        return {
            rerender: document.querySelector('.ed-foot').classList.contains('foot-rerender'),
            render: shown(render), renderText: render ? render.textContent : null, renderTitle: render ? render.title : null,
            renderX: shown(render) ? render.getBoundingClientRect().left : null,
            planX: plan.getBoundingClientRect().left, planText: plan.textContent,
            planBackground: getComputedStyle(plan).backgroundImage,
        };
    }""")


def test_a_rendered_song_offers_render_this_score_first(page, app_server):
    song = make_song(page, app_server)
    _edit(page, song["id"])
    page.wait_for_selector("#foot-render:not(.hidden)", state="visible")
    foot = _foot(page)
    assert foot["rerender"] and foot["render"]
    assert foot["renderText"] == "Render this score"
    assert "new take" in foot["renderTitle"] and "seed" in foot["renderTitle"]
    # The main button is last and filled; Write score plan is an outline before it.
    assert foot["planText"] == "Write new score plan"
    assert "new take" in page.locator("#create-song").get_attribute("title")
    assert foot["renderX"] > foot["planX"]
    assert foot["planBackground"] == "none"
    # The score page's own copy is not shown twice.
    assert page.locator("#render-take").evaluate("el => el.classList.contains('hidden')")

    before = take_ids(page)
    page.click("#foot-render")
    made = wait_take(app_server, new_take_id(page, before))
    assert made["id"] != song["id"]
    assert made["abc"] == song["abc"], "the same score, rendered again"
    assert take(app_server, song["id"])["status"] == "done", "the original stays as it is"


def test_new_words_and_new_song_keep_the_usual_foot(page, app_server):
    song = make_song(page, app_server)
    _edit(page, song["id"])
    page.wait_for_selector("#foot-render:not(.hidden)", state="visible")
    # Changed words: the main button is the one that deals with them.
    page.fill("#lyrics", "[verse]\nA different line entirely\nAnd another one after it\n")
    page.wait_for_selector("#foot-render", state="hidden")
    assert not _foot(page)["rerender"]

    # New song beside the editor's title: a fresh start, with nothing to render yet.
    page.click("#start-fresh")
    page.wait_for_function("() => !document.querySelector('.ed-foot').classList.contains('foot-rerender')")
    foot = _foot(page)
    assert not foot["render"] and not foot["rerender"]
    assert foot["planText"] == "Write score plan"
    assert foot["planBackground"] != "none", "Write score plan is the filled main button again"


def test_another_voice_offers_to_move_the_tune(page, app_server):
    """A song planned for a female voice, its style now asking for a male one: a tick box beside Render this score
    moves the sung melody, an octave down unless another step is chosen."""
    song = make_song(page, app_server)
    _edit(page, song["id"])
    page.wait_for_selector("#foot-render:not(.hidden)", state="visible")
    assert page.locator("#foot-vocal-move").evaluate("el => el.classList.contains('hidden')")
    page.fill("#style", "bright indie pop, male vocal")
    page.wait_for_selector("#foot-vocal-move:not(.hidden)", state="visible")
    assert page.locator("#vocal-move").is_checked()
    assert page.locator("#vocal-move-text").text_content() == "Move the tune for a male voice"
    assert page.locator("#vocal-move-steps").input_value() == "-12"
    assert page.locator("#vocal-move-steps option").first.text_content() == "down an octave"
    # Left of Render this score, which it changes.
    box = page.locator("#foot-vocal-move").bounding_box()
    assert box["x"] < page.locator("#foot-render").bounding_box()["x"]

    before = take_ids(page)
    page.click("#foot-render")
    made = wait_take(app_server, new_take_id(page, before))
    key = lambda abc: [line for line in abc.splitlines() if line.startswith("K:")]
    assert made["abc"] != song["abc"] and key(made["abc"]) == key(song["abc"]), "the tune moved, the key kept"
    assert take(app_server, song["id"])["abc"] == song["abc"]

    # The voice back as it was: nothing to move.
    _edit(page, song["id"])
    page.fill("#style", "bright indie pop, female vocal")
    page.wait_for_selector("#foot-vocal-move", state="hidden")

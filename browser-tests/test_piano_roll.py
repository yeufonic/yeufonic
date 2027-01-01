"""The piano roll, used as a person does: reached from the Song page, edited with the mouse and the keys, and left again."""
import pytest

from helpers import make_song, new_take_id, open_new, take_ids, wait_take
from test_cover import recording, with_score  # noqa: F401 - recording: a fixture

pytestmark = pytest.mark.console_allows("Failed to load resource")       # no piano samples here

NOTES = "() => PianoRoll.model.notes.map(n => [n.id, n.voice, n.pitch, n.startTick])"


def settled(page):
    """The roll scrolls to its notes just after they are drawn."""
    page.wait_for_selector(".roll-note")
    page.wait_for_function("""() => { const top = document.querySelector('.roll-note').getBoundingClientRect().top, now = performance.now();
        if (window.noteTop !== top) { window.noteTop = top; window.noteSince = now; }
        return now - window.noteSince > 400; }""")


def another(page, kind):
    """+ Song or + Cover, which the editor's window can stand over."""
    page.evaluate("() => closeEditor()")
    open_new(page, kind)


def test_the_roll_opens_from_the_song_page_and_done_goes_back_to_it(page, app_server, recording):
    with_score(page, app_server, recording)
    page.fill("#style", "acoustic folk, warm vocal")
    row = [page.locator(name).bounding_box() for name in ("#ed-tab-score", "#song-roll", ".ed-head .wm-win-btns")]
    assert row[0]["x"] + row[0]["width"] <= row[1]["x"] and row[1]["x"] + row[1]["width"] <= row[2]["x"]      # after Score
    assert abs(row[0]["y"] - row[1]["y"]) < 2
    page.click("#song-roll")
    settled(page)
    assert page.locator("#view-roll").is_visible()
    page.click("#score-close")
    assert not page.locator("#score-modal").is_visible()
    assert page.locator("#style").is_visible() and page.input_value("#style") == "acoustic folk, warm vocal"

    page.click('#ed-tabs [data-edtab="score"]')                  # from the Score page, back to the Score page
    assert page.get_by_role("button", name="Piano roll").count() == 1          # the one in the top row, on both pages
    page.click("#song-roll")
    settled(page)
    page.click("#score-close")
    assert page.locator("#abc").is_visible()


def test_a_tune_can_be_drawn_with_no_score_to_start_from(page, app_server):
    open_new(page, "Song")
    assert not page.input_value("#abc")
    page.click("#song-roll")
    page.wait_for_selector("#roll-grid")
    page.wait_for_timeout(500)
    grid = page.locator("#roll-grid-scroll").bounding_box()
    page.mouse.click(grid["x"] + 40, grid["y"] + grid["height"] / 2)
    assert [n[1] for n in page.evaluate(NOTES)] == ["Vocal"]
    page.click("#score-close")
    assert "V: Vocal" in page.input_value("#abc") and page.locator("#style").is_visible()


def test_notes_are_moved_by_keys_and_deleted_by_a_right_click(page, app_server, recording):
    with_score(page, app_server, recording)
    page.click("#song-roll")
    settled(page)
    before = page.evaluate(NOTES)
    first = page.locator(".roll-note").first
    ident = int(first.get_attribute("data-note-id"))
    pitch = lambda: next(n[2] for n in page.evaluate(NOTES) if n[0] == ident)
    was = pitch()
    first.click(position={"x": 3, "y": 4})
    for keys, wanted in (("Shift+ArrowUp", was + 1), ("Shift+ArrowDown", was), ("Control+ArrowDown", was - 12), ("Control+ArrowUp", was)):
        page.keyboard.press(keys)
        assert pitch() == wanted, keys
    assert page.locator(".roll-note.selected").count() == 1

    # Right-click deletes that note alone, drawing and moving nothing; on empty grid it does nothing.
    page.locator(f'.roll-note[data-note-id="{ident}"]').click(button="right", position={"x": 3, "y": 4})
    left = page.evaluate(NOTES)
    assert left == [n for n in before if n[0] != ident]
    spot = page.locator(".roll-note").first.bounding_box()
    page.mouse.click(spot["x"] + 4, spot["y"] + 5 * spot["height"], button="right")
    assert page.evaluate(NOTES) == left


def test_a_new_note_joins_the_lane_of_the_note_clicked(page, app_server, recording):
    with_score(page, app_server, recording)
    page.click("#song-roll")
    settled(page)
    page.evaluate("""() => { const first = PianoRoll.model.notes[0];
        PianoRoll.model.notes.push({ id: 777, voice: 'Ins', pitch: first.pitch - 3, startTick: first.startTick, durationTicks: 4 });
        PianoRoll.commitEdit(); }""")
    assert "active" in page.locator("#roll-voice-vocal").get_attribute("class")
    page.locator('.roll-note[data-note-id="777"]').click(position={"x": 3, "y": 4})
    assert "active" in page.locator("#roll-voice-ins").get_attribute("class")
    assert [n[1] for n in page.evaluate(NOTES) if n[0] != 777].count("Ins") == 0       # the lane is picked, no note is moved to it
    page.keyboard.press("Escape")
    spot = page.locator('.roll-note[data-note-id="777"]').bounding_box()
    count = len(page.evaluate(NOTES))
    page.mouse.click(spot["x"] + 4, spot["y"] + 4 * spot["height"])
    after = page.evaluate(NOTES)
    assert len(after) == count + 1 and after[-1][1] == "Ins"


def test_keep_this_seed_stays_as_it_was_set(page, app_server):
    tick = page.locator("#seed-fixed")
    assert not tick.is_checked()                                  # a new install: random
    made = make_song(page, app_server)["id"]
    another(page, "Song")
    assert not tick.is_checked()
    opened = lambda: page.evaluate("id => { selectTake(takeById(id)); openEditor('sound'); }", made)
    opened()
    assert tick.is_checked()                                      # nothing chosen yet: an opened take is held to its seed
    page.evaluate("() => document.querySelector('#seed').closest('details') && (document.querySelector('#seed').closest('details').open = true)")
    tick.click()
    another(page, "Song")
    opened()
    assert not tick.is_checked() and page.input_value("#seed") == str(page.evaluate("id => takeById(id).seed", made))
    page.click("#dice")
    assert tick.is_checked()                                      # the dice's seed is one to use
    opened()
    assert not tick.is_checked()                                  # and only that once
    page.fill("#seed", "4242")
    tick.click()
    tick.click()
    page.reload()
    page.wait_for_function("() => window.State && State.takes && State.takes.length")
    opened()
    assert tick.is_checked()
    another(page, "Song")
    assert tick.is_checked() and page.input_value("#seed") != "4242"


def test_the_white_keys_are_white_and_the_black_ones_black(page, app_server, recording):
    with_score(page, app_server, recording)
    page.click("#song-roll")
    settled(page)
    shade = lambda kind: page.locator(f".roll-key.{kind}").first.evaluate(
        "k => getComputedStyle(k).backgroundColor.match(/[0-9]+/g).slice(0, 3).map(Number)")
    assert min(shade("white")) > 200 and max(shade("black")) < 60


@pytest.mark.parametrize("typed, kept", [("60", True), (None, False)])
def test_a_cap_typed_for_a_cover_stops_it_there(page, app_server, recording, typed, kept):
    """The score is twice as long as the cap typed, which stands; a cap nobody typed makes room for the score."""
    with_score(page, app_server, recording)
    long = ("X:1\nM:4/4\nL:1/8\nQ:1/4=100\nV: Vocal\nV: Ins\nK:C\n% verse\nV: Vocal\n"
            + '"C"c4d4|"Am"A4B4|"F"F4G4|"G"G4A4|\n' * 12)                # 48 bars, 115 seconds
    page.evaluate("abc => { const box = document.getElementById('abc'); box.value = abc; box.dispatchEvent(new Event('input')); }", long)
    page.fill("#style", "acoustic folk, warm vocal")
    page.fill("#lyrics", "[Verse]\nLanterns over water")
    if typed:
        page.fill("#max-duration", typed)
    before = take_ids(page)
    page.click("#create-cover")
    made = wait_take(app_server, new_take_id(page, before))
    assert made["cap_typed"] == int(kept)
    assert made["max_duration"] == 60 if kept else made["max_duration"] >= 115


def test_what_was_changed_in_the_roll_is_what_is_sung(page, app_server, recording):
    """One note moved by the keys, one deleted by a right-click and another brought back by Undo: the cover has that score."""
    with_score(page, app_server, recording)
    page.click("#song-roll")
    settled(page)
    notes = sorted(page.evaluate(NOTES), key=lambda n: n[3])
    at = lambda note: page.locator(f'.roll-note[data-note-id="{note[0]}"]')
    at(notes[0]).click(position={"x": 3, "y": 4})
    page.keyboard.press("Shift+ArrowUp")
    at(notes[1]).click(button="right", position={"x": 3, "y": 4})
    at(notes[2]).click(button="right", position={"x": 3, "y": 4})
    page.keyboard.press("Control+z")
    page.click("#score-close")
    page.fill("#style", "acoustic folk, warm vocal")
    page.fill("#lyrics", "[Verse]\nLanterns over water")
    before = take_ids(page)
    page.click("#create-cover")
    made = wait_take(app_server, new_take_id(page, before))
    sung = page.evaluate("abc => { PianoRoll.loadAbc(abc); return PianoRoll.model.notes.map(n => [n.startTick, n.pitch]); }", made["abc"])
    wanted = [[notes[0][3], notes[0][2] + 1]] + [[n[3], n[2]] for n in notes[2:]]
    assert sorted(sung) == wanted


@pytest.mark.parametrize("keep", [False, True])
def test_the_seed_tick_decides_the_seed_an_opened_take_is_rendered_with(page, app_server, keep):
    song = make_song(page, app_server)
    page.evaluate("() => localStorage.setItem('yeufonic_keep_seed', '0')")
    another(page, "Song")
    page.evaluate("id => { selectTake(takeById(id)); openEditor('song'); document.querySelector('#seed').closest('details').open = true; }", song["id"])
    if keep:
        page.click("#seed-fixed")
    assert page.locator("#seed-fixed").is_checked() is keep
    before = take_ids(page)
    page.click("#foot-render")
    made = wait_take(app_server, new_take_id(page, before))
    assert (made["seed"] == song["seed"]) is keep and made["abc"] == song["abc"]


def test_a_cap_typed_for_a_take_made_again_is_kept(page, app_server):
    """From the editor, from Variations and from Try more, on a song whose own cap nobody typed."""
    song = make_song(page, app_server)
    assert song["cap_typed"] == 0
    another(page, "Song")
    page.evaluate("id => { selectTake(takeById(id)); openEditor('song'); }", song["id"])
    assert page.evaluate("() => planLength(document.getElementById('abc').value).seconds") > 10
    page.fill("#max-duration", "10")
    before = take_ids(page)
    page.click("#foot-render")
    made = wait_take(app_server, new_take_id(page, before))
    assert (made["max_duration"], made["cap_typed"]) == (10, 1)

    another(page, "Song")
    for opened, box, go, path in (("openVariations", "#variations-cap", "#variations-go", "variations"), ("openTries", "#tries-cap", "#tries-go", "tries")):
        page.evaluate("([open, id]) => window[open](takeById(id))", [opened, song["id"]])
        if path == "variations":
            page.evaluate("() => document.querySelectorAll('#variations-list input').forEach((b, i) => { b.checked = i === 0; b.dispatchEvent(new Event('change', { bubbles: true })); })")
        else:
            page.fill("#tries-count", "1")
        page.fill(box, "12")
        with page.expect_response(f"**/api/takes/{song['id']}/{path}") as answer:
            page.click(go)
        again = wait_take(app_server, answer.value.json()["created"][0]["id"])
        assert (again["max_duration"], again["cap_typed"]) == (12, 1), path

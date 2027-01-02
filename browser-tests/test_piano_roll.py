"""The piano roll, used as a person does: reached from the Song page, edited with the mouse and the keys, and left again."""
import json
import shutil
import subprocess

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
    # The one in the top row, on both pages.  Exact: the Score button on every take behind the editor speaks of it too.
    assert page.get_by_role("button", name="Piano roll", exact=True).count() == 1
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


@pytest.mark.parametrize("kind", ["Song", "Instrumental"])
def test_a_tune_of_ones_own_is_rendered_as_it_is_with_no_plan_written(page, app_server, kind):
    open_new(page, kind)
    song = kind == "Song"
    page.fill("#title", "Silver water")
    page.fill("#style", "acoustic folk, warm vocal")
    if song:
        page.fill("#lyrics", "[Verse]\nSilver water under the bridge")
    main = page.locator("#create-song" if song else "#create-inst")
    assert main.text_content() == "Write score plan" and not page.locator("#foot-render").is_visible()
    page.click("#song-roll")
    page.wait_for_selector("#roll-grid")
    page.wait_for_timeout(500)
    if not song:
        page.click("#roll-voice-ins")
    grid = page.locator("#roll-grid-scroll").bounding_box()
    wide = page.evaluate("() => PianoRoll.tickWidth")
    for i in range(7):
        page.mouse.click(grid["x"] + 8 + i * 8 * wide, grid["y"] + grid["height"] / 2 - 20 * (i % 3))
    assert [n[1] for n in page.evaluate(NOTES)] == ["Vocal" if song else "Ins"] * 7
    page.click("#score-close")
    abc = page.input_value("#abc")
    assert abc.startswith("X:1\n") and ("% verse" if song else "% intro") in abc
    if song:                                                      # as for a take opened with its score: this one first, a new plan beside it
        assert page.locator("#foot-render").is_visible() and main.text_content() == "Write new score plan"
        main = page.locator("#foot-render")
    assert main.text_content() == "Render this score"
    before = take_ids(page)
    main.click()
    made = wait_take(app_server, new_take_id(page, before))
    assert (made["kind"], made["status"], made["abc"], made["title"]) == ("song" if song else "instrumental", "done", abc, "Silver water")
    another(page, kind)                                           # and the next one starts clean
    assert not page.input_value("#abc") and page.locator("#create-song" if song else "#create-inst").text_content() == "Write score plan"


def test_one_click_after_another_draws_a_note_each_as_long_as_the_last_was_made(page, app_server, recording):
    """In a score counted in thirty-seconds, as half of YuE2's are: Snap means the same in it."""
    with_score(page, app_server, recording)
    page.evaluate("abc => { const box = document.getElementById('abc'); box.value = abc; box.dispatchEvent(new Event('input')); }",
                  "X:1\nM:4/4\nL:1/32\nQ:1/4=100\nV: Vocal\nV: Ins\nK:C\n% verse\nV: Vocal\nz32|z32|z32|c32|\nV: Ins\nZ4|\n")
    page.click("#song-roll")
    settled(page)
    made = "() => PianoRoll.model.notes.filter(n => n.startTick < 96).sort((a, b) => a.startTick - b.startTick).map(n => [n.startTick, n.durationTicks])"
    wide = page.evaluate("() => PianoRoll.tickWidth")
    grid = page.locator("#roll-grid").bounding_box()
    high = page.locator(".roll-note").first.bounding_box()["y"] + 40
    click = lambda tick, y=0: page.mouse.click(grid["x"] + (tick + .5) * wide, high + y)
    for tick in (1, 8, 16):
        click(tick)
    assert page.evaluate(made) == [[0, 2], [8, 2], [16, 2]]                     # a sixteenth each, on sixteenths
    end = page.locator(".roll-note.selected .roll-note-resize").bounding_box()
    page.mouse.move(end["x"] + end["width"] / 2, end["y"] + 3)
    page.mouse.down()
    page.mouse.move(end["x"] + end["width"] / 2 + 6 * wide, end["y"] + 3, steps=4)
    page.mouse.up()
    page.keyboard.press("Escape")
    click(28)
    click(12)                                                                   # and not over the note after it
    assert page.evaluate(made) == [[0, 2], [8, 2], [12, 4], [16, 8], [28, 8]]
    page.keyboard.press("Control+a")
    many = page.evaluate("() => PianoRoll.model.notes.length")
    click(40)                                                                   # with more selected, a click lets go of them
    assert page.evaluate("() => [PianoRoll.model.notes.length, PianoRoll.selectedNoteIds.length]") == [many, 0]


@pytest.mark.parametrize("key", ["Control", "Meta"])
def test_every_editing_key_does_what_it_says(page, app_server, recording, key):
    """With Ctrl, and with Cmd as on a Mac."""
    rolled(page, app_server, recording)
    sung = "() => PianoRoll.model.notes.filter(n => n.voice === 'Vocal').map(n => [n.startTick, n.pitch]).sort((a, b) => a[0] - b[0])"
    picked = "() => PianoRoll.selectedNoteIds.length"
    was = page.evaluate(sung)
    assert was == [[0, 72], [8, 74], [16, 76], [32, 77], [48, 79], [56, 81]]
    press = page.keyboard.press
    page.click("#roll-voice-vocal")
    press(f"{key}+a")
    assert page.evaluate(picked) == 6
    press("Escape")
    assert page.evaluate(picked) == 0
    page.evaluate("() => PianoRoll.seekTick(32)")
    press(f"{key}+Shift+a")                                       # from the playhead on
    assert page.evaluate(picked) == 3
    press("Escape")
    press("Alt+a")
    assert page.evaluate(picked) == 3
    press(f"{key}+x")
    assert page.evaluate(sung) == was[:3]
    press(f"{key}+v")                                             # back where it came from, at the playhead
    assert page.evaluate(sung) == was
    press(f"{key}+z")
    press(f"{key}+z")
    assert page.evaluate(sung) == was
    page.evaluate("() => { const v = PianoRoll.model.notes.filter(n => n.voice === 'Vocal' && n.startTick >= 48); PianoRoll.selectedNoteIds = v.map(n => n.id); PianoRoll.selectedNoteId = v[0].id; PianoRoll.updateSelectionVisuals(); }")
    press(f"{key}+d")                                             # again straight after itself
    assert page.evaluate(sung) == was + [[64, 79], [72, 81]]
    press("Shift+ArrowDown")                                      # and the copy is what is picked now
    assert page.evaluate(sung) == was + [[64, 78], [72, 80]]
    press(f"{key}+ArrowDown")
    assert page.evaluate(sung) == was + [[64, 66], [72, 68]]
    press("Delete")
    assert page.evaluate(sung) == was
    press("Home")
    assert page.evaluate("() => PianoRoll.playheadTick") == 0
    wide = page.evaluate("() => PianoRoll.tickWidth")
    press("+")
    assert page.evaluate("() => PianoRoll.tickWidth") > wide
    press("-")
    assert page.evaluate("() => PianoRoll.tickWidth") == wide


def test_notes_are_moved_by_keys_and_deleted_by_a_right_click(page, app_server, recording):
    with_score(page, app_server, recording)
    page.click("#song-roll")
    settled(page)
    before = page.evaluate(NOTES)
    first = page.locator(".roll-note.vocal").first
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
    spot = page.locator(".roll-note.vocal").first.bounding_box()
    page.mouse.click(spot["x"] + 4, spot["y"] + 5 * spot["height"], button="right")
    assert page.evaluate(NOTES) == left


def test_a_new_note_joins_the_lane_of_the_note_clicked(page, app_server, recording):
    with_score(page, app_server, recording)
    page.click("#song-roll")
    settled(page)
    page.evaluate("""() => { const first = PianoRoll.model.notes[0];
        PianoRoll.model.notes.push({ id: 777, voice: 'Ins', pitch: first.pitch - 3, startTick: first.startTick, durationTicks: 4 });
        PianoRoll.commitEdit(); }""")
    assert "draws" in page.locator(".roll-layer-vocal").get_attribute("class")
    page.locator('.roll-note[data-note-id="777"]').click(position={"x": 3, "y": 4})
    assert "draws" in page.locator(".roll-layer-ins").get_attribute("class") and "draws" not in page.locator(".roll-layer-vocal").get_attribute("class")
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


CHORDED = ("X:1\nM:4/4\nL:1/16\nQ:1/4=100\nV: Vocal\nV: Ins\nK:C\n% verse\nV: Vocal\n"
           '"C"c8"Am"d8|e16|"F"f16|"G"g8"G7"a8|\nV: Ins\nC16|D16|E16|F16|\n')
CHORDS = "() => PianoRoll.model.chords.map(c => [c.barIndex * 16 + c.tickInBar, c.name]).sort((a, b) => a[0] - b[0])"
AS_WRITTEN = [[0, "C"], [8, "Am"], [32, "F"], [48, "G"], [56, "G7"]]


def rolled(page, app_server, recording):
    """A cover with CHORDED for its score, open in the roll."""
    with_score(page, app_server, recording)
    page.evaluate("abc => { const box = document.getElementById('abc'); box.value = abc; box.dispatchEvent(new Event('input')); }", CHORDED)
    page.click("#song-roll")
    settled(page)


def sung(page, app_server):
    """The cover made of it: its notes and its chords."""
    page.click("#score-close")
    return sung_from_here(page, app_server)


def sung_from_here(page, app_server):
    page.fill("#style", "acoustic folk, warm vocal")
    page.fill("#lyrics", "[Verse]\nLanterns over water")
    before = take_ids(page)
    page.click("#create-cover")
    made = wait_take(app_server, new_take_id(page, before))
    page.evaluate("abc => PianoRoll.loadAbc(abc)", made["abc"])
    return page.evaluate(NOTES), page.evaluate(CHORDS)


def opened_with_its_sound(page, app_server):
    """The cover made of it, opened in the editor.  Its beats are given: finding them takes a model that is not here."""
    sung(page, app_server)
    page.wait_for_function("() => State.takes.slice().sort((a, b) => b.created_at - a.created_at)[0].has_audio")
    page.evaluate("() => { selectTake(State.takes.slice().sort((a, b) => b.created_at - a.created_at)[0]); openEditor('cover'); }")
    page.route("**/api/takes/*/beats", lambda route: route.fulfill(json={"beats": [i * 0.6 for i in range(40)], "downbeats": [i * 2.4 for i in range(10)]}))


def listen(page):
    """Counts what is played from here on: plain tones and samples."""
    page.add_init_script("""window.sounded = { tones: 0, samples: 0 };
      [['createOscillator', 'tones'], ['createBufferSource', 'samples']].forEach(([name, kind]) => {
        const made = AudioContext.prototype[name];
        AudioContext.prototype[name] = function () { window.sounded[kind]++; return made.apply(this, arguments); }; });""")
    page.reload()
    page.wait_for_function("() => window.State && State.takes")


def play_a_little(page):
    """Plays from the start for a second, with the click off: how many plain tones and how many samples were started."""
    page.evaluate("() => { window.sounded = { tones: 0, samples: 0 }; PianoRoll.toggleMetronome(false); PianoRoll.seekTick(0); }")
    page.keyboard.press("Space")
    page.wait_for_timeout(1200)
    page.keyboard.press("Space")
    return page.evaluate("() => [sounded.tones, sounded.samples]")


def middle(page, tick):
    """Where to press on the chord that starts at this tick: its highest note."""
    box = page.locator(f'.roll-note.chord[data-chord-tick="{tick}"]').last.bounding_box()
    return box["x"] + box["width"] / 2, box["y"] + box["height"] / 2


def test_chords_are_copied_with_the_notes_and_reach_the_finished_take(page, app_server, recording):
    rolled(page, app_server, recording)
    drawn = page.locator(".roll-note.chord.ghost")
    assert drawn.count() == 4 * 4 + 5                              # four notes each and five for the seventh, behind the tune
    notes = [page.locator(".roll-note.vocal").nth(n).bounding_box() for n in (0, 1)]
    page.mouse.move(notes[0]["x"] + 2, min(n["y"] for n in notes) - 30)
    page.mouse.down()
    page.mouse.move(notes[1]["x"] + notes[1]["width"] - 4, max(n["y"] + n["height"] for n in notes) + 4, steps=6)
    page.mouse.up()
    assert page.locator(".roll-note.selected").count() == 2
    page.click("#roll-copy")
    page.evaluate("() => PianoRoll.seekTick(64)")                 # past the end: the song is carried on
    page.click("#roll-paste")
    page.keyboard.press("Control+v")
    longer = AS_WRITTEN + [[64, "C"], [72, "Am"], [80, "C"], [88, "Am"]]
    assert page.evaluate(CHORDS) == longer
    page.keyboard.press("Control+z")
    assert page.evaluate(CHORDS) == longer[:-2]
    notes, chords = sung(page, app_server)
    assert chords == longer[:-2] and sorted(n[3] for n in notes if n[1] == "Vocal")[-2:] == [64, 72]


def test_whole_chords_are_moved_and_deleted_with_the_mouse(page, app_server, recording):
    rolled(page, app_server, recording)
    tune = page.evaluate(NOTES)
    page.click("#roll-voice-chords")
    settled(page)
    assert page.locator(".roll-note.chord.ghost").count() == 0 and page.locator(".roll-note.vocal.ghost").count() == 6
    step, row = page.evaluate("() => [PianoRoll.tickWidth, PianoRoll.rowHeight]")
    x, y = middle(page, 8)
    page.mouse.click(x, y)
    assert page.locator(".roll-note.selected").count() == 4 and page.locator(".roll-chord-tag.selected").inner_text() == "Am"
    page.mouse.move(x, y)
    page.mouse.down()
    page.mouse.move(x + 4 * step, y - 2 * row, steps=8)            # a beat later and a tone up
    page.mouse.up()
    moved = [[0, "C"], [12, "Bm"]] + AS_WRITTEN[2:]
    assert page.evaluate(CHORDS) == moved
    page.mouse.click(*middle(page, 56), button="right")
    page.mouse.click(*middle(page, 48))
    page.keyboard.press("Delete")
    page.mouse.click(*middle(page, 32))
    page.keyboard.press("Shift+ArrowDown")
    assert page.evaluate(CHORDS) == [[0, "C"], [12, "Bm"], [32, "E"]]
    page.keyboard.press("Escape")
    x, y = middle(page, 0)
    page.mouse.click(x, y + 3 * row)                              # empty grid: no note is drawn while the chords are worked on
    assert page.evaluate(NOTES) == tune
    notes, chords = sung(page, app_server)
    assert chords == [[0, "C"], [12, "Bm"], [32, "E"]] and sorted(n[1:] for n in notes) == sorted(n[1:] for n in tune)


def test_one_layer_is_worked_on_at_a_time(page, app_server, recording):
    rolled(page, app_server, recording)
    lanes = lambda: sorted(n[1] for n in page.evaluate(NOTES))
    was = lanes()
    page.locator(".roll-note.vocal").first.click(position={"x": 3, "y": 4})
    page.click("#roll-voice-ins")                                 # choosing a layer moves nothing
    settled(page)
    assert lanes() == was and page.locator(".roll-note.selected").count() == 0
    assert page.locator(".roll-note.vocal.ghost").count() == 6 and page.locator(".roll-note.ins.ghost").count() == 0
    page.keyboard.press("Control+a")
    assert page.locator(".roll-note.selected").count() == page.locator(".roll-note.ins.selected").count() == 4
    assert page.locator("#roll-copy").inner_text() == "Copy (4)"
    page.click("#roll-copy")
    page.evaluate("() => PianoRoll.seekTick(64)")
    page.click("#roll-paste")
    assert lanes().count("Ins") == 8 and lanes().count("Vocal") == 6 and page.evaluate(CHORDS) == AS_WRITTEN
    page.keyboard.press("Control+z")
    assert "active" in page.locator(".roll-layer-ins").get_attribute("class")          # an Undo stays in the layer

    # Moving notes has a control of its own.
    page.click("#roll-voice-vocal")
    page.keyboard.press("Control+a")
    page.select_option("#roll-move-to", "Harmony")
    assert lanes().count("Harmony") == 6 and lanes().count("Vocal") == 0
    page.keyboard.press("Control+z")
    assert lanes() == was


def test_a_layer_can_be_hidden_and_muted(page, app_server, recording):
    listen(page)
    rolled(page, app_server, recording)
    page.click('[data-hide="Ins"]')
    assert page.locator(".roll-note.ins").count() == 0 and page.locator(".roll-note.vocal").count() == 6
    page.keyboard.press("Control+a")
    assert page.locator(".roll-note.selected").count() == 6
    page.click('[data-hide="Ins"]')
    page.click('[data-hide="Chords"]')
    assert page.locator(".roll-note.ins").count() == 4 and page.locator(".roll-note.chord").count() == 0
    played = lambda: sum(play_a_little(page))
    assert played() > 0
    for layer in ("Vocal", "Ins", "Chords"):
        page.click(f'[data-mute="{layer}"]')
    assert "active" not in page.locator("#roll-chords").get_attribute("class")         # the same thing as Chords beside Play
    assert played() == 0
    page.click('[data-mute="Ins"]')
    assert played() > 0
    assert sorted(n[1] for n in page.evaluate(NOTES)) == ["Ins"] * 4 + ["Vocal"] * 6   # seen or heard, every layer is still sung


def test_an_instruments_sounds_are_fetched_the_first_time_it_is_played(page, app_server, recording, tmp_path):
    listen(page)
    asked = []
    page.route("**/api/soundfonts/*/download", lambda route: asked.append(route))
    note = page.locator("#roll-sound-note")
    folder = app_server["data"] / "models" / "soundfonts"
    try:
        rolled(page, app_server, recording)                        # nothing pressed but Piano roll
        page.wait_for_function("() => document.getElementById('roll-sound-note').textContent === 'Getting the sounds…'")
        assert len(asked) == 1 and "/acoustic_grand_piano/" in asked[0].request.url
        tones, samples = play_a_little(page)                       # playable meanwhile
        assert tones and not samples

        tone = tmp_path / "tone.mp3"
        subprocess.run(["ffmpeg", "-loglevel", "error", "-f", "lavfi", "-i", "sine=440:duration=1", str(tone)], check=True)
        names = [f"{n}{o}" for o in range(9) for n in ("C", "Db", "D", "Eb", "E", "F", "Gb", "G", "Ab", "A", "Bb", "B")]
        (folder / "acoustic_grand_piano-mp3").mkdir(parents=True)
        for name in names:
            shutil.copy(tone, folder / "acoustic_grand_piano-mp3" / f"{name}.mp3")
        (folder / "acoustic_grand_piano.json").write_text(json.dumps({"notes": names}))
        asked[0].fulfill(json={"fetched": 88, "installed": ["acoustic_grand_piano"]})
        page.wait_for_function("() => !document.getElementById('roll-sound-note').textContent")
        page.wait_for_timeout(700)                                 # the samples themselves
        tones, samples = play_a_little(page)
        assert samples and not tones

        page.click("#score-close")                                 # opened again: they are here
        page.click("#song-roll")
        settled(page)
        assert len(asked) == 1
        top = lambda: page.locator("#roll-chords-track").bounding_box()["y"]
        where = top()
        page.select_option("#roll-sound-val", "violin")            # another is fetched when chosen, and this one cannot be
        page.wait_for_function("() => document.getElementById('roll-sound-note').textContent === 'Getting the sounds…'")
        assert note.is_visible() and top() == where                # said where it moves nothing from under the pointer
        for _ in range(50):
            if len(asked) > 1:
                break
            page.wait_for_timeout(100)
        asked[1].fulfill(status=502, json={"detail": "could not fetch the sounds"})
        page.wait_for_function("() => document.getElementById('roll-sound-note').textContent.startsWith('Plain tones')")
        assert note.is_visible() and top() == where
        assert "/violin/" in asked[1].request.url and play_a_little(page)[0]
        page.select_option("#roll-sound-val", "acoustic_grand_piano")
        assert not note.is_visible()
    finally:
        shutil.rmtree(folder / "acoustic_grand_piano-mp3", ignore_errors=True)
        (folder / "acoustic_grand_piano.json").unlink(missing_ok=True)


def along_the_top(page, row, tick):
    """A point over this tick in the row of bars or the row of chords."""
    box = page.locator(row).bounding_box()
    return box["x"] + (tick + 0.5) * page.evaluate("() => PianoRoll.tickWidth"), box["y"] + box["height"] / 2


def test_a_click_or_a_drag_along_the_top_moves_the_playhead_and_opens_nothing(page, app_server, recording):
    """Any box that came up would fail the test by itself."""
    rolled(page, app_server, recording)
    score = page.input_value("#abc")
    playhead = lambda: page.evaluate("() => PianoRoll.playheadTick")
    for row in ("#roll-ruler", "#roll-chords-track"):
        for tick in (40, 33, 1):                                   # empty bar, a chord's name, the section's label
            page.mouse.click(*along_the_top(page, row, tick))
            assert playhead() == tick, row
            page.wait_for_timeout(600)                             # or the next is a double click
        page.mouse.move(*along_the_top(page, row, 4))
        page.mouse.down()
        page.mouse.move(*along_the_top(page, row, 50), steps=8)
        assert playhead() == 50
        page.mouse.up()
        page.mouse.move(*along_the_top(page, row, 10))             # let go: it stays
        assert playhead() == 50
    assert page.locator(".roll-type").count() == 0 and page.input_value("#abc") == score

    page.keyboard.press("Space")                                   # playing goes on from where it is let go
    page.wait_for_function("() => PianoRoll.isPlaying")
    page.evaluate("() => { PianoRoll.setFollow(false); document.getElementById('roll-grid-scroll').scrollLeft = 0; }")     # the click is aimed at what is on screen
    page.mouse.click(*along_the_top(page, "#roll-ruler", 8))
    page.wait_for_function("() => PianoRoll.isPlaying && PianoRoll.playheadTick >= 8 && PianoRoll.playheadTick < 40")
    page.keyboard.press("Space")


def test_chords_sections_and_words_are_typed_where_they_go(page, app_server, recording):
    rolled(page, app_server, recording)
    box = page.locator(".roll-type")
    press = page.keyboard.press

    page.mouse.click(*along_the_top(page, "#roll-chords-track", 17), button="right")       # no chord here: one is added, on the beat
    assert box.input_value() == ""
    page.keyboard.type("Dm7")
    press("Tab")                                                   # and on to the next, F
    assert box.input_value() == "F"
    page.keyboard.type("Fmaj7")
    press("Enter")
    page.mouse.dblclick(*along_the_top(page, "#roll-chords-track", 49))                    # G, by a double click
    assert box.input_value() == "G"
    page.keyboard.type("nothing")
    press("Escape")                                                # as it was, and the roll still open
    page.mouse.click(*along_the_top(page, "#roll-chords-track", 57), button="right")
    press("Delete")
    page.mouse.click(*along_the_top(page, "#roll-ruler", 20))      # a click elsewhere keeps what was typed: nothing, so it goes
    chords = [[0, "C"], [8, "Am"], [16, "Dm7"], [32, "Fmaj7"], [48, "G"]]
    assert page.evaluate(CHORDS) == chords and box.count() == 0 and page.locator("#view-roll").is_visible()

    page.mouse.click(*along_the_top(page, "#roll-ruler", 40), button="right")
    page.keyboard.type("chorus")
    press("Enter")
    page.mouse.click(*along_the_top(page, "#roll-ruler", 4), button="right")
    assert box.input_value() == "verse"
    page.keyboard.type("intro <b>")
    press("Enter")
    assert page.locator(".roll-sec-badge").all_inner_texts() == ["INTRO <B>", "CHORUS"]

    page.locator(".roll-lyric-item").first.click()
    page.keyboard.type("Lan- terns")                               # two notes' worth, so Tab goes to the third
    press("Tab")
    page.keyboard.type("glow")
    press("Enter")
    page.locator(".roll-note.vocal").nth(3).click(position={"x": 3, "y": 4})
    press("l")
    page.keyboard.type("here")
    press("Enter")
    words = page.evaluate("() => PianoRoll.model.notes.filter(n => n.voice === 'Vocal').sort((a, b) => a.startTick - b.startTick).map(n => n.lyric || '')")
    assert words[:4] == ["Lan-", "terns", "glow", "here"]
    notes, kept = sung(page, app_server)
    assert kept == chords and len(notes) == 10


def test_match_lyrics_with_no_words_opens_the_window_they_are_typed_in(page, app_server, recording):
    rolled(page, app_server, recording)
    page.fill("#lyrics", "")
    page.evaluate("() => PianoRoll.matchSongLyrics()")
    page.wait_for_function("() => document.activeElement.id === 'lyrics-big'")
    page.keyboard.type("Lanterns over water, a harbour light")
    page.keyboard.press("Escape")
    assert page.locator("#view-roll").is_visible() and not page.locator("#lyrics-big").is_visible()
    page.evaluate("() => PianoRoll.matchSongLyrics()")
    assert page.evaluate("() => PianoRoll.model.notes.filter(n => n.lyric).length") >= 5


def test_notes_are_played_on_the_computer_keyboard_while_it_is_on(page, app_server, recording):
    listen(page)
    rolled(page, app_server, recording)
    score, keys = page.evaluate(NOTES), page.keyboard
    down = lambda: page.evaluate("() => [...document.querySelectorAll('.roll-key.pressed')].map(k => Number(k.dataset.pitch)).sort((a, b) => a - b)")
    letters = lambda: page.evaluate("() => [...document.querySelectorAll('.key-letter')].map(k => k.textContent).reverse().join('')")
    keys.press("v")
    assert "draws" in page.locator(".roll-layer-ins").get_attribute("class")              # off: V is the roll's own
    keys.press("v")

    page.click("#roll-keyboard")
    assert letters() == "AWSEDFTGYHUJKOLP;'"
    base = page.evaluate("() => PianoRoll.keyboardBase")
    page.wait_for_function("""() => { const seen = document.getElementById('roll-grid-scroll').getBoundingClientRect();
        return [...document.querySelectorAll('.key-letter')].every(k => { const r = k.getBoundingClientRect(); return r.top >= seen.top - 2 && r.bottom <= seen.bottom + 2; }); }""")
    assert base % 12 == 0
    size = page.viewport_size
    page.set_viewport_size({"width": size["width"], "height": 700})                        # too short for them all: the lowest is there
    page.click("#roll-keyboard")
    page.click("#roll-keyboard")
    page.wait_for_function("""() => { const seen = document.getElementById('roll-grid-scroll').getBoundingClientRect();
        const r = document.querySelector(`[data-pitch="${PianoRoll.keyboardBase}"] .key-letter`).getBoundingClientRect(); return r.top >= seen.top && r.bottom <= seen.bottom; }""")
    page.set_viewport_size(size)
    page.evaluate("base => { PianoRoll.keyboardBase = base; PianoRoll.moveKeyboard(0); }", base)
    page.evaluate("() => { window.sounded = { tones: 0, samples: 0 }; }")
    keys.down("a")
    keys.down("d")
    keys.down("g")
    keys.down("g")                                                # a key held down repeats: still one note
    assert down() == [base, base + 4, base + 7] and page.evaluate("() => sounded.tones + sounded.samples") == 3
    for key in "adg":
        keys.up(key)
    assert down() == []
    keys.press("z")
    keys.down("w")
    assert down() == [base - 11]
    keys.press("x")                                               # an octave up with one held: that one is let go as itself
    keys.up("w")
    assert down() == [] and page.evaluate("() => PianoRoll.keyboardBase") == base
    for key in ("v", "l", "h", "m", "r", "n"):                    # no other letter does what it does elsewhere
        keys.press(key)
    assert "draws" in page.locator(".roll-layer-vocal").get_attribute("class")
    assert page.locator(".modal:visible").count() == 2 and page.evaluate("() => PianoRoll.chordsEnabled && PianoRoll.metronomeEnabled")
    page.select_option("#roll-sound-val", "violin")               # nor does a list just chosen from take them
    keys.down("a")
    assert down() == [base]
    keys.up("a")
    page.mouse.click(*along_the_top(page, "#roll-chords-track", 17), button="right")       # typing is still typing
    keys.type("Dm")
    assert page.locator(".roll-type").input_value() == "Dm"
    keys.press("Escape")
    assert page.evaluate(NOTES) == score
    page.click("#roll-keyboard")
    assert letters() == ""
    keys.press("v")
    assert "draws" in page.locator(".roll-layer-ins").get_attribute("class")


def test_what_is_played_while_recording_is_sung(page, app_server, recording):
    rolled(page, app_server, recording)
    before = page.evaluate(NOTES)
    reach = lambda tick: page.wait_for_function("tick => PianoRoll._tickNow && PianoRoll._tickNow() >= tick", arg=tick, polling=10)
    page.evaluate("() => PianoRoll.seekTick(64)")                 # past the end
    says = lambda: page.locator("#roll-record").inner_text()
    assert says() == "● Record Vocal"                             # who will have it is said before it is played
    page.keyboard.press("v")
    assert says() == "● Record Ins"
    page.keyboard.press("v")
    page.click("#roll-record")
    assert says() == "● Count-in" and "active" in page.locator("#roll-keyboard").get_attribute("class")
    base = page.evaluate("() => PianoRoll.keyboardBase")
    for key, tick in (("a", 64), ("d", 72), ("g", 80)):
        reach(tick)
        page.keyboard.down(key)
        reach(tick + 5)
        page.keyboard.up(key)
    assert says() == "● Record Vocal"
    reach(112)                                                    # on past where the grid ended
    assert page.evaluate("() => PianoRoll.isPlaying")
    page.keyboard.press("Space")
    after = page.evaluate("() => PianoRoll.model.notes.map(n => [n.id, n.voice, n.pitch, n.startTick, n.durationTicks])")
    played = sorted(after[len(before):], key=lambda n: n[3])
    assert [n[:4] for n in after[:len(before)]] == before and [n[1:3] for n in played] == [["Vocal", base], ["Vocal", base + 4], ["Vocal", base + 7]]
    assert all(abs(n[3] - at) <= 2 and 3 <= n[4] <= 8 for n, at in zip(played, (64, 72, 80))), played
    assert page.locator(".roll-note.selected").count() == 3 and not page.evaluate("() => PianoRoll.isPlaying || PianoRoll.recording")

    page.keyboard.press("Control+z")                              # one Undo takes the whole of it back, and Redo brings it
    assert len(page.evaluate(NOTES)) == len(before)
    page.keyboard.press("Control+y")
    notes, chords = sung(page, app_server)
    assert sorted(n[3] for n in notes if n[1] == "Vocal")[-3:] == [n[3] for n in played] and chords == AS_WRITTEN


PLACES = """() => { const bar = document.querySelector('.roll-toolbar').getBoundingClientRect(), at = {};
    document.querySelectorAll('.roll-toolbar button, .roll-toolbar select, #roll-time').forEach(el => {
      const box = el.getBoundingClientRect();
      if (box.width) { at[el.id || el.title] = [Math.round(box.x - bar.x), Math.round(box.width)]; } });
    at.tall = Math.round(bar.height);
    return at; }"""


def test_the_toolbar_stays_where_it_is(page, app_server, recording):
    """What a button says used to move the ones after it, and the transport went from row to row: as the playhead moved (the
    bar Continue starts from), with the layer (what Record says), while it played, and with the kind of take."""
    rolled(page, app_server, recording)
    first = page.evaluate(PLACES)
    moved = lambda: {name: (first.get(name), at) for name, at in page.evaluate(PLACES).items() if name != "roll-continue" and first.get(name) != at}
    page.evaluate("() => PianoRoll.seekTick(1700)")                # bar 107
    assert not moved()
    for layer in ("Ins", "Harmony", "Chords", "Vocal", "All"):
        page.evaluate("name => PianoRoll.setLayer(name)", layer)
        assert not moved(), layer
    page.evaluate("() => PianoRoll.seekTick(0)")
    page.click("#roll-play")
    page.locator("#roll-play.playing").wait_for()                 # the key stays down while it plays
    assert not moved()
    page.click("#roll-play")
    page.wait_for_function("() => !document.getElementById('roll-play').classList.contains('playing')")
    assert not moved()

    transport = ("roll-rewind", "roll-prev", "roll-play", "roll-record", "roll-next", "roll-time", "roll-metronome", "roll-chords", "roll-along",
                 "roll-split", "roll-follow", "roll-undo-btn", "roll-redo-btn")
    page.click("#score-close")
    for kind, width in (("Song", 1280), ("Instrumental", 1600)):  # the same in an empty roll, and in a window of another size
        page.set_viewport_size({"width": width, "height": 900})
        another(page, kind)
        page.click("#song-roll")
        page.wait_for_selector("#roll-grid")
        places = page.evaluate(PLACES)
        assert [places[name] for name in transport] == [first[name] for name in transport], kind
        assert places["roll-play"][0] < 200
        page.click("#score-close")


def midi_keyboards(page):
    """A browser with MIDI that has already said yes, and keyboards to plug in: midi.plug(name), midi.pull(name) and
    midi.send(name, bytes), as the Web MIDI API has them."""
    page.add_init_script("""
      window.midi = { ports: new Map(), all: [], asked: 0, allow: true,
        tell() { this.all.forEach(a => a.onstatechange && a.onstatechange({})); },
        plug(name) { this.ports.set(name, { name, state: 'connected', onmidimessage: null, close() { this.closed = true; } }); this.tell(); },
        pull(name) { this.ports.get(name).state = 'disconnected'; this.ports.delete(name); this.tell(); },
        send(name, ...data) { const port = this.ports.get(name); if (port.onmidimessage) { port.onmidimessage({ data, timeStamp: performance.now() }); } } };
      midi.plug('Midi Through Port-0');
      navigator.requestMIDIAccess = async () => {
        midi.asked++;
        if (!midi.allow) { throw new DOMException('no', 'NotAllowedError'); }
        const access = { inputs: midi.ports, onstatechange: null };
        midi.all.push(access);
        return access; };
      const query = navigator.permissions.query.bind(navigator.permissions);
      navigator.permissions.query = what => what.name === 'midi' ? Promise.resolve({ state: midi.allow ? 'granted' : 'prompt' }) : query(what);""")


def test_a_midi_keyboard_plays_in_the_roll(page, app_server, recording):
    midi_keyboards(page)
    listen(page)
    rolled(page, app_server, recording)
    score, button = page.evaluate(NOTES), page.locator("#roll-midi")
    down = lambda: page.evaluate("() => [...document.querySelectorAll('.roll-key.pressed')].map(k => Number(k.dataset.pitch)).sort((a, b) => a - b)")
    send = lambda *data: page.evaluate("data => midi.send('Harbour 49', ...data)", list(data))
    lit = lambda: "active" in button.get_attribute("class")
    assert page.evaluate("() => midi.asked") == 0                 # the browser is never made to ask by opening the roll
    tall = lambda: page.locator(".roll-toolbar").bounding_box()["height"]
    with_it = tall()
    button.evaluate("b => { b.style.display = 'none'; }")
    assert tall() == with_it                                      # the button costs the grid no room
    button.evaluate("b => { b.style.display = ''; }")

    page.evaluate("() => { midi.allow = false; }")
    button.click()
    page.get_by_text("The browser did not allow a MIDI keyboard.").first.wait_for()
    page.evaluate("() => { midi.allow = true; }")
    button.click()
    page.get_by_text("No MIDI keyboard found.").first.wait_for()  # Linux's own loop is not one
    assert not lit()
    page.evaluate("() => midi.plug('Harbour 49 Control')")
    page.evaluate("() => midi.plug('Harbour 49')")                # plugged in later: taken up by itself
    page.get_by_text("Listening to Harbour 49. Play a key").first.wait_for()
    assert lit() and "Harbour 49." in button.get_attribute("title")
    page.evaluate("() => midi.send('Harbour 49 Control', 0x90, 60, 80)")                   # its buttons are not notes
    assert down() == []

    page.evaluate("() => { window.sounded = { tones: 0, samples: 0 }; }")
    for key in (60, 64, 67):
        send(0x90, key, 80)
    send(0xFE)                                                    # what many keyboards say all the time
    assert down() == [60, 64, 67] and page.evaluate("() => sounded.tones + sounded.samples") == 3
    send(0x80, 60, 0)
    send(0x90, 64, 0)                                             # a key let go, as many keyboards say it
    send(0x85, 67, 64)                                            # on any channel
    assert down() == []
    send(0xB0, 64, 127)                                           # the pedal holds what is let go
    send(0x90, 60, 80)
    send(0x80, 60, 0)
    assert down() == [60]
    send(0x90, 60, 80)                                            # and a key struck again under it sounds again
    assert down() == [60] and page.evaluate("() => sounded.tones + sounded.samples") == 5
    send(0x80, 60, 0)
    send(0xB0, 64, 0)
    assert down() == []
    page.keyboard.press("v")                                      # the computer keyboard keeps its shortcuts
    assert "draws" in page.locator(".roll-layer-ins").get_attribute("class")
    page.keyboard.press("v")
    send(0x90, 72, 80)
    page.evaluate("() => { midi.pull('Harbour 49'); midi.pull('Harbour 49 Control'); }")   # pulled out with a key down
    assert down() == [] and not lit()
    page.evaluate("() => midi.plug('Harbour 49')")
    assert lit() and page.evaluate(NOTES) == score                # played, not written

    page.click("#score-close")
    send(0x90, 60, 80)
    assert page.evaluate("() => Object.keys(PianoRoll.sounding)") == []                    # nothing is heard with the roll closed
    page.click("#song-roll")
    settled(page)
    assert lit() and page.evaluate("() => midi.asked") == 2
    button.click()                                                # let go of, for another program
    assert not lit() and page.evaluate("() => midi.ports.get('Harbour 49').closed && !midi.ports.get('Harbour 49').onmidimessage")


def test_a_midi_keyboard_is_remembered_and_what_it_records_is_sung(page, app_server, recording):
    midi_keyboards(page)
    page.add_init_script("midi.plug('Harbour 49'); localStorage.setItem('yeufonic.roll.midi', '1');")
    page.reload()
    page.wait_for_function("() => window.State && State.takesAt > 0")
    rolled(page, app_server, recording)
    page.wait_for_function("() => document.getElementById('roll-midi').classList.contains('active')")          # with nothing pressed
    before = page.evaluate(NOTES)
    reach = lambda tick: page.wait_for_function("tick => PianoRoll._tickNow && PianoRoll._tickNow() >= tick", arg=tick, polling=10)
    send = lambda *data: page.evaluate("data => midi.send('Harbour 49', ...data)", list(data))
    page.evaluate("() => PianoRoll.seekTick(64)")
    page.click("#roll-record")
    assert "active" not in page.locator("#roll-keyboard").get_attribute("class")           # no letters needed
    for key, tick in ((60, 64), (64, 72), (67, 80)):
        reach(tick)
        send(0x90, key, 80)
        reach(tick + 5)
        send(0x80, key, 0)
    page.keyboard.press("Space")
    after = page.evaluate("() => PianoRoll.model.notes.map(n => [n.id, n.voice, n.pitch, n.startTick, n.durationTicks])")
    played = sorted(after[len(before):], key=lambda n: n[3])
    assert [n[:4] for n in after[:len(before)]] == before and [n[1:3] for n in played] == [["Vocal", 60], ["Vocal", 64], ["Vocal", 67]]
    assert all(abs(n[3] - at) <= 2 and 3 <= n[4] <= 8 for n, at in zip(played, (64, 72, 80))), played
    notes, chords = sung(page, app_server)
    assert sorted(n[3] for n in notes if n[1] == "Vocal")[-3:] == [n[3] for n in played] and chords == AS_WRITTEN


def test_record_called_off_changes_nothing_and_closing_keeps_what_was_played(page, app_server, recording):
    rolled(page, app_server, recording)
    before = page.evaluate(NOTES)
    page.click("#roll-record")
    page.click("#roll-record")                                    # again in the count-in
    page.wait_for_timeout(400)
    assert not page.evaluate("() => PianoRoll.isPlaying || PianoRoll.recording") and page.evaluate(NOTES) == before
    assert page.locator("#roll-undo-btn").is_disabled()
    page.click("#roll-voice-chords")
    assert page.locator("#roll-record").is_disabled()             # chords are added by name
    page.click("#roll-voice-ins")
    page.click("#roll-record")
    page.wait_for_function("() => PianoRoll._tickNow && PianoRoll._tickNow() >= 0", polling=10)
    page.keyboard.down("a")
    page.wait_for_timeout(300)
    page.click("#score-close")                                    # with the key still down
    base = page.evaluate("() => PianoRoll.keyboardBase")
    notes, chords = sung_from_here(page, app_server)
    assert [n[2] for n in notes if n[1] == "Ins"][0] == base and [n for n in notes if n[1] == "Vocal"] == [n for n in before if n[1] == "Vocal"]
    assert chords == AS_WRITTEN


def test_the_takes_words_are_shown_as_they_are_sung_while_it_plays(page, app_server, recording):
    rolled(page, app_server, recording)
    opened_with_its_sound(page, app_server)
    asked = []
    words = [[0.2, 0.6, "Lanterns"], [0.7, 1.1, "over"], [1.2, 1.6, "water"], [1.7, 2.1, "again"]]

    def heard(route):
        asked.append(1)
        if len(asked) == 1:                                       # not listened to yet: it is, once
            route.fulfill(status=202, json={"preparing": True, "label": "Hearing the words", "progress": 0.5})
        else:
            route.fulfill(json={"words": words, "shown": words})
    page.route("**/heard-words", heard)
    page.click("#song-roll")
    settled(page)
    page.select_option("#roll-along", "take")
    label, mine = page.locator(".roll-lyrics-corner-label"), page.locator(".roll-lyric-item").first
    was = page.evaluate(NOTES)
    page.keyboard.press("Space")
    page.wait_for_function("() => PianoRoll.isPlaying && PianoRoll._alongAudio && !PianoRoll._alongAudio.paused")
    assert label.text_content() == "Lyrics" and mine.is_visible()              # the notes' own until they are here
    page.wait_for_function("() => document.querySelectorAll('.roll-sung-item').length === 4")
    assert label.text_content() == "Words as sung" and not mine.is_visible()
    page.keyboard.press("Space")
    assert label.text_content() == "Lyrics" and mine.is_visible() and page.locator(".roll-sung-item").count() == 0

    page.evaluate("() => PianoRoll.seekTick(0)")
    page.evaluate("""() => { window.lit = []; (function look() {
        const on = document.querySelector('.roll-sung-item.illuminated'), at = PianoRoll._alongAudio && PianoRoll._alongAudio.currentTime;
        if (on && PianoRoll.isPlaying && (!lit.length || lit[lit.length - 1][0] !== on.textContent)) {
          const line = document.getElementById('roll-playhead').getBoundingClientRect().left, box = on.getBoundingClientRect();
          lit.push([on.textContent, at, Math.round(line - box.left)]); }
        requestAnimationFrame(look); })(); }""")
    page.keyboard.press("Space")
    page.wait_for_function("() => lit.length >= 4")
    page.keyboard.press("Space")
    lit = page.evaluate("() => lit.slice(0, 4)")
    assert [w for w, _, _ in lit] == [w for _, _, w in words]
    assert all(-0.02 <= at - w[0] <= 0.25 for (_, at, _), w in zip(lit, words)), lit
    assert all(-26 <= off <= 30 for _, _, off in lit), lit                      # and the playhead is at it
    assert len(asked) == 2 and page.evaluate(NOTES) == was


def test_a_take_whose_words_cannot_be_heard_keeps_the_notes_own(page, app_server, recording):
    rolled(page, app_server, recording)
    opened_with_its_sound(page, app_server)
    asked = []
    page.route("**/heard-words", lambda route: (asked.append(1), route.fulfill(status=503, json={"detail": "no demucs here"})))
    page.click("#song-roll")
    settled(page)
    page.select_option("#roll-along", "take")
    for _ in range(2):
        page.keyboard.press("Space")
        page.wait_for_function("() => PianoRoll.isPlaying && PianoRoll._alongAudio && !PianoRoll._alongAudio.paused")
        page.wait_for_timeout(300)
        assert page.locator(".roll-lyrics-corner-label").text_content() == "Lyrics" and page.locator(".roll-lyric-item").first.is_visible()
        page.keyboard.press("Space")
    assert len(asked) == 1                                        # and it is not asked again each time


CONTINUED = "[Verse]\nLanterns over water tonight\n[Chorus]\nBring it home to me\n[Verse]\nEvery window holds a light"


def test_continue_keeps_what_is_before_the_playhead_and_writes_the_rest(page, app_server, recording):
    rolled(page, app_server, recording)
    page.evaluate("words => { const box = document.getElementById('lyrics'); box.value = words; box.dispatchEvent(new Event('input')); }", CONTINUED)
    button = page.locator("#roll-continue")
    was, chords = page.evaluate(NOTES), page.evaluate(CHORDS)
    assert button.text_content() == "Continue from Bar 5"                       # at the start, after all there is
    page.evaluate("() => PianoRoll.seekTick(34)")
    assert button.text_content() == "Continue from Bar 3"
    button.click()
    page.click("#confirm-cancel")                                               # it sings on the first beat: left as it is
    page.wait_for_function("() => /Stop/.test(document.getElementById('roll-continue').textContent)")
    page.wait_for_function("() => PianoRoll.model.sections.length === 3")
    now = page.evaluate(NOTES)
    start = [[n[1], n[2], n[3]] for n in was if n[3] < 32]
    assert [[n[1], n[2], n[3]] for n in now if n[3] < 32] == start
    assert [[n[1], n[2], n[3]] for n in now if 32 <= n[3] < 64] == [["Vocal", 77, 32], ["Vocal", 77, 40], ["Vocal", 79, 48], ["Vocal", 79, 56]]        # new, where there were others
    assert page.evaluate("() => PianoRoll.model.sections.map(s => [s.barIndex, s.text])") == [[0, "% verse"], [4, "% chorus"], [8, "% verse"]]
    assert "% chorus" in page.input_value("#abc") and button.text_content() == "Continue from Bar 3"
    page.click("#roll-undo-btn")
    assert [n[1:] for n in page.evaluate(NOTES)] == [n[1:] for n in was] and page.evaluate(CHORDS) == chords        # one step back


def test_continue_adds_a_lead_in_when_asked_and_can_be_stopped(page, app_server, recording):
    rolled(page, app_server, recording)
    page.evaluate("words => { const box = document.getElementById('lyrics'); box.value = words; box.dispatchEvent(new Event('input')); }", CONTINUED)
    was = page.evaluate(NOTES)
    button = page.locator("#roll-continue")
    asked = []
    page.route("**/api/score/continue/*", lambda route: route.fulfill(json={"status": "failed", "error": "cancelled"} if asked else {"status": "running"}))
    page.route("**/api/score/continue/*/cancel", lambda route: (asked.append(1), route.fulfill(json={"cancelled": True})))
    button.click()
    page.click("#confirm-ok")
    page.wait_for_function("() => PianoRoll.continuing && PianoRoll.continuing.id")
    assert button.text_content() == "Stop Writing"
    button.click()
    page.wait_for_function("() => !PianoRoll.continuing")
    assert asked and button.text_content() == "Continue from Bar 7"
    moved = page.evaluate(NOTES)
    assert [[n[1], n[2], n[3] - 32] for n in moved] == [[n[1], n[2], n[3]] for n in was]           # two bars in front, and nothing else
    page.unroute("**/api/score/continue/*")
    page.unroute("**/api/score/continue/*/cancel")
    button.click()                                                              # not asked again: it no longer starts on the beat
    page.wait_for_function("() => PianoRoll.model.sections.length === 4")
    assert page.evaluate("() => PianoRoll.model.sections.map(s => s.text)") == ["% intro", "% verse", "% chorus", "% verse"]


def held_back(page):
    """Continue pressed, and its answer kept back until the page is let have it."""
    page.evaluate("words => { const box = document.getElementById('lyrics'); box.value = words; box.dispatchEvent(new Event('input')); }", CONTINUED)
    page.evaluate("() => { const real = window.fetch; window.letIt = false; window.fetch = async (url, o) => { "
                  "if (/score\\/continue\\/[^/]+$/.test(String(url))) { while (!window.letIt) { await new Promise(r => setTimeout(r, 50)); } } return real(url, o); }; }")
    page.evaluate("() => PianoRoll.seekTick(32)")
    page.click("#roll-continue")
    page.click("#confirm-cancel")
    page.wait_for_function("() => PianoRoll.continuing && PianoRoll.continuing.id")


def test_the_rest_lands_in_a_roll_closed_meanwhile(page, app_server, recording):
    rolled(page, app_server, recording)
    held_back(page)
    page.click("#score-close")
    page.evaluate("() => { window.letIt = true; }")
    page.wait_for_function("() => /% chorus/.test(document.getElementById('abc').value)")
    page.click("#song-roll")
    settled(page)
    assert [n[2:] for n in page.evaluate(NOTES) if n[1] == "Vocal" and n[3] < 64] == [[72, 0], [74, 8], [76, 16], [77, 32], [77, 40], [79, 48], [79, 56]]


def test_the_rest_is_dropped_when_the_start_is_no_longer_what_it_was(page, app_server, recording):
    rolled(page, app_server, recording)
    held_back(page)
    page.evaluate("() => { PianoRoll.model.notes.find(n => n.voice === 'Vocal').pitch = 60; PianoRoll.commitEdit(); }")
    was = page.evaluate(NOTES)
    page.evaluate("() => { window.letIt = true; }")
    page.wait_for_function("() => !PianoRoll.continuing")
    page.wait_for_selector("text=left alone")
    assert page.evaluate(NOTES) == was and "% chorus" not in page.input_value("#abc")


@pytest.mark.parametrize("count", ["fits", "few words for its notes"])
def test_a_song_given_more_words_and_continued_is_sung_with_the_tune_it_has_now(page, app_server, count):
    song = make_song(page, app_server)
    page.evaluate("id => { selectTake(takeById(id)); openEditor('song'); }", song["id"])
    abc = CHORDED.replace('V: Vocal\n"C"c8', 'V: Vocal\n"C"z4c4')
    page.evaluate("async ([id, abc]) => { await api('/api/takes/' + id + '/score', { method: 'PUT', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ abc }) }); "
                  "const box = document.getElementById('abc'); box.value = abc; box.dispatchEvent(new Event('input')); }", [song["id"], abc])
    words = page.locator("#lyrics")
    words.fill(CONTINUED)
    main = page.locator("#create-song")
    assert main.text_content() == "Write score plan"              # three sections of words, and a tune of one
    page.click("#song-roll")
    settled(page)
    if count != "fits":
        page.evaluate("() => { window.tuneGap = () => ({ keep: 'The singer fills the rest.', fresh: 'A new plan is written.' }); }")
    page.click("#roll-continue")
    page.wait_for_function("() => PianoRoll.model.sections.length === 3 && !PianoRoll.continuing")
    page.click("#score-close")
    whole = page.input_value("#abc")
    assert main.text_content() == "Sing with new words" and page.is_checked("#keep-tune")
    before = take_ids(page)
    main.click()
    made = wait_take(app_server, new_take_id(page, before))
    notes = lambda text: [line for line in text.splitlines() if not line.startswith(("w:", "X:", "T:"))]
    assert notes(made["abc"]) == notes(whole) and made["lyrics"] == CONTINUED

    if count != "fits":
        return
    another(page, "Song")                                         # unticked by the person, it stays so
    page.evaluate("id => { selectTake(takeById(id)); openEditor('song'); }", song["id"])
    words.fill(CONTINUED)
    page.evaluate("() => { const box = document.getElementById('keep-tune'); box.checked = true; box.dispatchEvent(new Event('change')); box.checked = false; box.dispatchEvent(new Event('change')); }")
    page.evaluate("abc => { const box = document.getElementById('abc'); box.value = abc; box.dispatchEvent(new Event('input')); setScoreActions(); }", whole)
    assert not page.is_checked("#keep-tune")


def test_continue_with_no_words_opens_the_words_window(page, app_server, recording):
    rolled(page, app_server, recording)
    page.evaluate("() => { const box = document.getElementById('lyrics'); box.value = ''; box.dispatchEvent(new Event('input')); }")
    page.click("#roll-continue")
    page.wait_for_selector("#lyrics-big", state="visible")
    assert page.evaluate("() => !PianoRoll.continuing")


def test_dragging_the_end_of_one_selected_note_lengthens_them_all(page, app_server, recording):
    rolled(page, app_server, recording)
    lengths = "() => PianoRoll.model.notes.filter(n => n.voice === 'Vocal').sort((a, b) => a.startTick - b.startTick).map(n => n.durationTicks)"
    was = page.evaluate(lengths)
    page.evaluate("() => { const v = PianoRoll.model.notes.filter(n => n.voice === 'Vocal').sort((a, b) => a.startTick - b.startTick); "
                  "v.forEach(n => { n.durationTicks = 4; }); PianoRoll.selectedNoteIds = v.slice(0, 2).map(n => n.id); PianoRoll.commitEdit(); }")
    settled(page)
    ids = page.evaluate("() => PianoRoll.selectedNoteIds")
    wide = page.evaluate("() => PianoRoll.tickWidth")

    def drag(ident, ticks):
        end = page.locator(f'.roll-note[data-note-id="{ident}"] .roll-note-resize').bounding_box()
        x, y = end["x"] + end["width"] / 2, end["y"] + end["height"] / 2
        page.mouse.move(x, y)
        page.mouse.down()
        page.mouse.move(x + ticks * wide, y, steps=4)
        page.mouse.up()

    drag(ids[1], 3)
    assert page.evaluate(lengths) == [7, 7] + [4] * (len(was) - 2)
    assert page.locator(".roll-note.selected").count() == 2
    drag(ids[0], -2)
    assert page.evaluate(lengths) == [5, 5] + [4] * (len(was) - 2)
    page.click("#roll-undo-btn")
    assert page.evaluate(lengths) == [7, 7] + [4] * (len(was) - 2)
    other = page.evaluate("() => PianoRoll.model.notes.filter(n => n.voice === 'Vocal').sort((a, b) => a.startTick - b.startTick)[2].id")
    drag(other, 2)                                                              # one not selected: itself alone
    assert page.evaluate(lengths) == [7, 7, 6] + [4] * (len(was) - 3)


def test_undo_leaves_the_view_where_it_is(page, app_server, recording):
    rolled(page, app_server, recording)
    grid = page.locator("#roll-grid-scroll")
    page.wait_for_timeout(300)                                                  # it has scrolled to the tune as it opened
    grid.evaluate("el => { el.scrollTop += 120; }")
    at = grid.evaluate("el => el.scrollTop")
    page.evaluate("() => { PianoRoll.model.notes[0].durationTicks = 2; PianoRoll.commitEdit(); }")
    for key in ("Control+z", "Control+y"):
        page.keyboard.press(key)
        page.wait_for_timeout(200)
        assert grid.evaluate("el => el.scrollTop") == at, key


def test_a_chorus_pasted_at_the_end_is_sung_again_with_its_words(page, app_server):
    """Its notes, its chords, its name, and its words in the lyrics: one Undo takes them all back."""
    song = make_song(page, app_server)
    words = "[Verse]\nLanterns over water\n\n[Chorus]\n[female voice]\nBring it home to me"
    score = ("X:1\nT:\nM:4/4\nL:1/16\nQ:1/4=100\nV: Vocal\nV: Ins\nK:C\n% verse\nV: Vocal\n\"C\"z4c4d4e4|\"Am\"f8g8|\nV: Ins\nZ2|\n"
             "% chorus\nV: Vocal\n\"F\"a4a4g4f4|\"G\"g16|\nV: Ins\nZ2|\n")
    page.evaluate("id => { selectTake(takeById(id)); openEditor('song'); }", song["id"])
    page.evaluate("async ([id, abc]) => { await api('/api/takes/' + id + '/score', { method: 'PUT', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ abc }) }); "
                  "const box = document.getElementById('abc'); box.value = abc; box.dispatchEvent(new Event('input')); }", [song["id"], score])
    page.fill("#lyrics", words)
    page.click("#song-roll")
    settled(page)
    names = "() => PianoRoll.model.sections.map(s => [s.barIndex, s.text]).sort((a, b) => a[0] - b[0])"
    page.evaluate("() => PianoRoll.seekTick(32)")
    page.click("#roll-select-right")
    page.keyboard.press("Control+c")
    page.evaluate("() => PianoRoll.seekTick(64)")
    page.keyboard.press("Control+v")
    page.wait_for_selector("text=Pasted with its words")
    chorus = "[Chorus]\n[female voice]\nBring it home to me"
    assert page.evaluate(names) == [[0, "% verse"], [2, "% chorus"], [4, "% chorus"]]
    assert page.input_value("#lyrics").strip() == words + "\n\n" + chorus
    page.keyboard.press("Control+v")                              # and again
    assert page.evaluate(names)[-1] == [6, "% chorus"] and page.input_value("#lyrics").strip() == words + ("\n\n" + chorus) * 2
    page.keyboard.press("Control+z")
    page.keyboard.press("Control+z")
    assert page.evaluate(names) == [[0, "% verse"], [2, "% chorus"]] and page.input_value("#lyrics") == words
    page.keyboard.press("Control+y")
    assert page.input_value("#lyrics").strip() == words + "\n\n" + chorus
    page.click("#score-close")
    before = take_ids(page)
    page.locator("#create-song").click()
    made = wait_take(app_server, new_take_id(page, before))
    assert made["lyrics"].count("Bring it home to me") == 2 and made["abc"].count("% chorus") == 2 and '"F"' in made["abc"].split("% chorus")[2]

    another(page, "Song")                                         # words typed already for a chorus the score has yet to have
    page.evaluate("id => { selectTake(takeById(id)); openEditor('song'); }", song["id"])
    page.evaluate("abc => { const box = document.getElementById('abc'); box.value = abc; box.dispatchEvent(new Event('input')); }", score)
    page.fill("#lyrics", words + "\n\n[Chorus]\nBring me home again")
    page.click("#song-roll")
    settled(page)
    page.evaluate("() => PianoRoll.seekTick(32)")
    page.click("#roll-select-right")
    page.keyboard.press("Control+c")
    page.evaluate("() => PianoRoll.seekTick(64)")
    page.keyboard.press("Control+v")
    assert page.input_value("#lyrics") == words + "\n\n[Chorus]\nBring me home again"


def test_the_end_of_a_song_deleted_leaves_nothing_behind(page, app_server, recording):
    rolled(page, app_server, recording)
    page.evaluate("() => { PianoRoll.model.sections.push({ barIndex: 2, text: '% chorus' }); PianoRoll.commitEdit(); PianoRoll.seekTick(32); }")
    page.click("#roll-select-right")
    page.keyboard.press("Delete")
    page.wait_for_selector("text=went too")
    abc = page.input_value("#abc")
    assert "% chorus" not in abc and page.evaluate(CHORDS) == AS_WRITTEN[:2]
    page.click("#roll-undo-btn")
    assert page.evaluate(CHORDS) == AS_WRITTEN and "% chorus" in page.input_value("#abc")

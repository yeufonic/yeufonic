"""Sounds, under the style box: the library to choose from, and how strong each sound is."""
import pytest

from helpers import make_song, open_new


def style(page):
    return page.input_value("#style")


def bars(page, name, level):
    """The chip's bars, clicked at a strength from 1 to 4."""
    box = page.locator(f'#sounds-chosen [data-sound="{name}"] .jam-pips').bounding_box()
    page.mouse.click(box["x"] + box["width"] * (level - 0.5) / 4, box["y"] + box["height"] / 2)


def test_sounds_are_added_to_the_style_and_made_stronger_or_weaker(page, app_server):
    open_new(page, "Song")
    page.fill("#style", "warm folk, 96 BPM")
    assert not page.locator("#sounds-panel").is_visible()
    page.click("#style-sounds")
    assert page.locator("#sounds-chosen .sound-name").all_text_contents() == ["warm folk"]           # the tempo is not a sound
    page.click('#sounds-list [data-add="Supersaw synth"]')
    assert style(page) == "warm folk, 96 BPM, supersaw synth"
    bars(page, "supersaw synth", 4)
    assert style(page) == "warm folk, 96 BPM, lead supersaw synth focus"
    bars(page, "supersaw synth", 1)
    assert style(page) == "warm folk, 96 BPM, subtle supersaw synth"
    assert page.locator('#sounds-list [data-add="Supersaw synth"]').get_attribute("aria-pressed") == "true"

    page.click('#sounds-tabs [data-tab="play"]')
    page.click('#sounds-list [data-add="Tremolo picking"]')
    page.fill("#sounds-search", "moog")
    page.click('#sounds-list [data-add="Moog bass"]')
    page.fill("#sounds-search", "glass marimba")
    page.press("#sounds-search", "Enter")                                                             # one of your own
    assert style(page) == "warm folk, 96 BPM, subtle supersaw synth, tremolo picking, moog bass, glass marimba"
    page.click('#sounds-chosen [data-sound="warm folk"] .jam-part-x')
    assert style(page) == "96 BPM, subtle supersaw synth, tremolo picking, moog bass, glass marimba"

    page.fill("#style", "prominent harp, techno")                                                     # typed: the chips follow
    assert page.locator("#sounds-chosen .sound-name").all_text_contents() == ["harp", "techno"]
    assert page.locator('#sounds-chosen [data-sound="harp"] .jam-pip.on').count() == 3


def test_what_was_chosen_is_what_the_song_is_made_with(page, app_server):
    open_new(page, "Song")
    page.click("#style-sounds")
    page.fill("#style", "")
    page.click('#sounds-list [data-add="Pluck synth"]')
    bars(page, "pluck synth", 3)
    page.keyboard.press("Escape")
    chosen = style(page)
    take = make_song(page, app_server, style=chosen)
    assert take["style"] == "prominent pluck synth"


@pytest.mark.parametrize("kind", ["Cover", "Instrumental"])
def test_it_is_there_for_covers_and_instrumentals(page, app_server, kind):
    open_new(page, kind)
    if not page.locator("#sounds-panel").is_visible():
        page.click("#style-sounds")
    page.click('#sounds-list [data-add="Harp"]')
    assert style(page).endswith("harp")

"""A cover, as a person makes one: a recording in, its words heard, its tune transcribed, the cover rendered."""
import pytest

pytest.importorskip("playwright.sync_api")

from fake_engine import tones  # noqa: E402
from helpers import api, new_take_id, open_new, take_ids, wait_take  # noqa: E402


SEEN = []


@pytest.fixture
def recording(tmp_path):
    """A recording of its own for each test: the app keeps one copy of a file it has been given before."""
    SEEN.append(1)
    path = tmp_path / f"Harbour demo {len(SEEN)}.wav"
    path.write_bytes(tones(12.0 + len(SEEN) / 10))
    return path


def load_recording(page, app_server, recording):
    """Choose the file as the Browse button would; the app takes it in and picks it."""
    before = {s["id"] for s in api(app_server, "/api/sources")}
    open_new(page, "Cover")
    page.set_input_files("#file", str(recording))
    page.wait_for_function("(before) => { const v = document.getElementById('source-select').value;"
                           " return v && !before.includes(v); }", arg=sorted(before), timeout=30000)
    return page.evaluate("() => document.getElementById('source-select').value")


def test_a_cover_from_a_recording(page, app_server, recording):
    source_id = load_recording(page, app_server, recording)
    assert "Harbour demo" in page.locator("#source-picker-label").inner_text()

    page.click("#source-lyrics")
    page.wait_for_function("() => document.getElementById('lyrics').value.includes('harbour wall')", timeout=60000)
    assert page.locator("#lyrics-hear-job.bad").count() == 0

    page.click("#transcribe")
    # As a person waits: until the page says the recording has its score.
    page.wait_for_function("() => /score/.test(document.getElementById('source-picker-label').textContent)", timeout=60000)
    assert next(s for s in api(app_server, "/api/sources") if s["id"] == source_id)["has_score"]

    before = take_ids(page)
    page.fill("#style", "acoustic folk, warm vocal")
    page.click("#create-cover")
    take_id = new_take_id(page, before)
    done = wait_take(app_server, take_id)
    assert done["kind"] == "cover" and done["source_id"] == source_id and done["has_audio"]


@pytest.mark.console_allows("Failed to load resource: net::ERR_FAILED")
def test_getting_the_words_carries_on_while_the_app_cannot_be_reached(page, app_server, recording):
    """The page asks how the job is going every second and a half.  While the app restarts those requests fail; the
    page used to give up at the first and say 'Lost touch with the job', though the job went on."""
    load_recording(page, app_server, recording)
    asked = []

    def unreachable(route):
        # The first ask is the button's own, before it starts the job: the app is there for that one.
        asked.append(route.request.method)
        if route.request.method == "GET" and asked.count("GET") > 1:
            route.abort()
        else:
            route.continue_()
    page.route("**/api/sources/*/lyrics", unreachable)
    page.click("#source-lyrics")
    page.wait_for_function("() => /Reaching the app/.test(document.getElementById('lyrics-hear-stage').textContent)")
    page.wait_for_timeout(4000)
    assert page.locator("#lyrics-hear-job.bad").count() == 0
    page.unroute("**/api/sources/*/lyrics")
    page.wait_for_function("() => document.getElementById('lyrics').value.includes('harbour wall')", timeout=60000)
    assert "Lost touch" not in page.locator("#lyrics-hear-stage").inner_text()


def test_a_failure_to_get_the_words_goes_when_another_recording_is_chosen(page, app_server, recording, tmp_path):
    first = load_recording(page, app_server, recording)
    page.route("**/api/sources/*/lyrics",
               lambda route: route.fulfill(json={"state": "failed", "error": "a test failure"})
               if route.request.method == "GET" else route.continue_())
    page.click("#source-lyrics")
    page.wait_for_selector("#lyrics-hear-job.bad")
    assert "a test failure" in page.locator("#lyrics-hear-stage").inner_text()
    page.unroute("**/api/sources/*/lyrics")

    other = tmp_path / "Second demo.wav"
    other.write_bytes(tones(6.3))
    page.set_input_files("#file", str(other))
    page.wait_for_function("(first) => { const v = document.getElementById('source-select').value; return v && v !== first; }",
                           arg=first, timeout=30000)
    page.wait_for_selector("#lyrics-hear-job", state="hidden")


@pytest.mark.console_allows("the server responded with a status of 404")
def test_match_lyrics_puts_a_covers_words_where_the_recording_sings_them(page, app_server, recording):
    """In the piano roll, Match Lyrics on a cover's score puts each word on the note the recording sings it on, by
    the words heard there and the recording's beats; and with none to go by, fits them to the melody as before."""
    load_recording(page, app_server, recording)
    page.click("#source-lyrics")
    page.wait_for_function("() => document.getElementById('lyrics').value.includes('harbour wall')", timeout=60000)
    page.click("#transcribe")
    page.wait_for_function("() => /score/.test(document.getElementById('source-picker-label').textContent)", timeout=60000)
    page.evaluate("""() => { for (const id of ['lyrics', 'lyrics-big']) {
                               const el = document.getElementById(id); if (el) { el.value = '[Verse]\\nLights along the'; } } }""")
    page.click('#ed-tabs [data-edtab="score"]')
    page.click("#score-roll")
    page.wait_for_function("() => window.PianoRoll && PianoRoll.model && "
                           "PianoRoll.model.notes.filter(n => n.voice === 'Vocal').length >= 5", timeout=30000)
    # Single Match Lyrics split control picks the recording automatically and offers other sources in its menu.
    assert page.locator("#roll-match-lyrics").inner_text() == "Match Lyrics"
    assert "recording" in (page.locator("#roll-match-lyrics").get_attribute("title") or "").lower()
    assert page.locator("#roll-match-menu-btn").is_visible()
    # The three words heard from the second note on, one a note: the melody alone starts them on the first.
    plan = page.evaluate("""() => {
      const beats = Array.from({length: 400}, (_, k) => 0.5 * k);
      const map = PianoRoll._timeMap({beats: beats, downbeats: []}, true);
      const notes = PianoRoll.model.notes.filter(n => n.voice === 'Vocal').sort((a, b) => a.startTick - b.startTick);
      const at = i => map.toAudio(notes[i].startTick);
      return {beats: beats, heard: [[at(1), at(1) + 0.2, 'Lights'], [at(2), at(2) + 0.2, 'along'], [at(4), at(4) + 0.2, 'the']]};
    }""")
    sung = ("() => PianoRoll.model.notes.filter(n => n.voice === 'Vocal')"
            ".sort((a, b) => a.startTick - b.startTick).map(n => n.lyric || '')")
    asked = []

    def heard_words(route):
        asked.append(route.request.url)
        route.fulfill(json={"words": plan["heard"], "beats": plan["beats"], "downbeats": []})
    page.route("**/heard-words**", heard_words)
    page.click("#roll-match-lyrics")
    page.wait_for_function(f"() => ({sung})()[1] === 'Lights'", timeout=10000)
    assert page.evaluate(sung)[:5] == ["", "Lights", "a-", "long", "the"]
    assert page.locator("#roll-match-lyrics").inner_text() == "Matched to Recording"
    assert asked and "/api/sources/" in asked[0]
    page.unroute("**/heard-words**")

    # Clicking Matched to Recording restores the original placement; with nothing heard, falls back to melody.
    page.click("#roll-match-lyrics")
    page.wait_for_function(f"() => ({sung})()[0] === 'Lights'", timeout=10000)
    assert page.locator("#roll-match-lyrics").inner_text() == "Match Lyrics"
    page.route("**/heard-words**", lambda route: route.fulfill(status=404, json={"detail": "no words heard in this recording"}))
    page.click("#roll-match-lyrics")
    page.wait_for_function(
        "() => document.getElementById('roll-match-lyrics').textContent.trim() === 'Matched to Melody'",
        timeout=10000,
    )
    assert page.evaluate(sung)[0] == "Lights"


def test_the_same_recording_under_another_name_can_take_that_name(page, app_server, recording, tmp_path):
    """Added again under a better name (an 'Artist - Title' one the studio lyrics lookup can find), the recording
    already in the library is chosen, the page says under which name, and renaming it is offered."""
    source_id = load_recording(page, app_server, recording)
    again = tmp_path / "The Harbour Band - Glass Orchard.wav"
    again.write_bytes(recording.read_bytes())
    page.set_input_files("#file", str(again))
    page.wait_for_selector("#confirm-modal:not(.hidden)")
    assert recording.stem in page.locator("#confirm-modal").inner_text()
    page.click("#confirm-ok")
    page.wait_for_function("(id) => (State.sources || []).some(s => s.id === id && s.title === 'The Harbour Band - Glass Orchard')",
                           arg=source_id, timeout=10000)
    assert page.evaluate("() => document.getElementById('source-select').value") == source_id
    assert "Renamed" in page.locator("#render-status").inner_text()

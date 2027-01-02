"""A cover, as a person makes one: a recording in, its words heard, its tune transcribed, the cover rendered."""
import pytest

pytest.importorskip("playwright.sync_api")

from fake_engine import tones  # noqa: E402
from playwright.sync_api import expect  # noqa: E402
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
    page.click("#song-roll")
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


def with_score(page, app_server, recording):
    source_id = load_recording(page, app_server, recording)
    assert not page.locator("#cover-tempo-row").is_visible()      # no score yet, so no tempo
    page.click("#transcribe")
    page.wait_for_function("() => /^Q:1.4=/m.test(document.getElementById('abc').value)", timeout=60000)
    return source_id


def tempo_line(abc):
    return next(int(line.split("=")[1]) for line in abc.splitlines() if line.startswith("Q:1/4="))


def test_the_tempo_of_a_cover_is_set_on_its_page(page, app_server, recording):
    source_id = with_score(page, app_server, recording)
    own = int(page.input_value("#cover-tempo"))
    assert own == tempo_line(page.input_value("#abc"))
    cap = int(page.input_value("#max-duration"))

    page.fill("#cover-tempo", str(own // 2))
    page.press("#cover-tempo", "Enter")
    assert tempo_line(page.input_value("#abc")) == own // 2
    assert int(page.input_value("#max-duration")) >= cap          # half as fast is twice as long
    back = page.locator("#cover-tempo-back")
    assert str(own) in back.inner_text()

    page.wait_for_timeout(1500)                                   # past the score's own saving: this is the cover's alone

    page.fill("#style", "acoustic folk, warm vocal")
    before = take_ids(page)
    page.click("#create-cover")
    first = new_take_id(page, before)
    assert tempo_line(wait_take(app_server, first)["abc"]) == own // 2
    assert tempo_line(api(app_server, f"/api/sources/{source_id}")["abc"]) == own

    # The next one, at the recording's own tempo; a second take of the same name says so on its card.
    open_new(page, "Cover")
    page.wait_for_function("(own) => document.getElementById('cover-tempo').value === String(own)", arg=own)
    assert not back.is_visible()
    before = take_ids(page)
    page.click("#create-cover")
    second = new_take_id(page, before)
    assert tempo_line(wait_take(app_server, second)["abc"]) == own
    assert page.locator(f'.take[data-id="{second}"] .take-no').inner_text() == "#2"
    assert page.locator(f'.take[data-id="{first}"] .take-no').count() == 0


def test_a_tempo_read_wrong_can_be_put_right(page, app_server, recording):
    """A score that lasts twice as long as its recording is half as fast as it should be."""
    source_id = with_score(page, app_server, recording)
    source = next(s for s in api(app_server, "/api/sources") if s["id"] == source_id)
    page.evaluate("""(slow) => { const box = document.getElementById('abc');
        box.value = box.value.replace(/^Q:1.4=\\d+/m, 'Q:1/4=' + slow); box.dispatchEvent(new Event('input')); saveScore(false); }""",
                  round(source["score_bpm"] * source["score_seconds"] / source["duration"] / 2))
    page.wait_for_selector("#cover-tempo-fit", state="visible")
    assert "probably wrong" in page.locator("#source-tempo").inner_text()
    page.click("#cover-tempo-fit")
    page.wait_for_function("() => !document.getElementById('source-tempo').textContent")
    fixed = next(s for s in api(app_server, "/api/sources") if s["id"] == source_id)
    assert abs(fixed["score_seconds"] - fixed["duration"]) < 1
    assert not page.locator("#cover-tempo-fit").is_visible()


def test_the_expand_window_has_the_style_menu(page, app_server, recording):
    with_score(page, app_server, recording)
    page.fill("#style", "acoustic folk, warm vocal")
    page.click("#source-expand-song")
    page.wait_for_selector("#expand-modal:not(.hidden)")
    assert page.input_value("#expand-style") == "acoustic folk, warm vocal"
    page.click("#expand-style-picker-btn")
    page.fill("#expand-style-picker-search", "yacht")
    page.click('#expand-style-picker-menu [data-style-name="yacht rock"]')
    assert "Yacht Rock" in page.input_value("#expand-style")
    assert page.locator("#expand-style-picker-label").inner_text() == "yacht rock"
    assert page.input_value("#style") == "acoustic folk, warm vocal"

    # It is made with what the page is set to, the seed kept there included.
    page.evaluate("""() => { document.getElementById('seed').value = '4242'; document.getElementById('seed-fixed').checked = true;
        document.getElementById('normalise').checked = true; }""")
    with page.expect_response("**/api/composer/expand") as answer:
        page.click("#expand-go")
    song = wait_take(app_server, answer.value.json()["take_id"])
    assert song["kind"] == "cover" and "Yacht Rock" in song["style"]
    assert song["seed"] == 4242 and song["normalise"] and song["max_duration"] >= 60


def test_a_recording_made_from_a_take_gets_the_takes_own_words_back(page, app_server, recording):
    """Extracting wrote Whisper's hearing over the exact words, and pressing it again only brought the hearing back."""
    load_recording(page, app_server, recording)
    page.click("#transcribe")
    page.wait_for_function("() => /score/.test(document.getElementById('source-picker-label').textContent)", timeout=60000)
    exact = "[Verse]\nLanterns over water"
    before = take_ids(page)
    page.fill("#style", "acoustic folk, warm vocal")
    page.fill("#lyrics", exact)
    page.click("#create-cover")
    take_id = new_take_id(page, before)
    wait_take(app_server, take_id)

    made = page.evaluate("async (id) => await api('/api/sources/from-take/' + id, { method: 'POST' })", take_id)
    open_new(page, "Cover")
    page.evaluate("""async (id) => { await loadSources(); const s = document.getElementById('source-select');
        s.value = id; s.dispatchEvent(new Event('change')); }""", made["id"])
    page.click("#source-lyrics")
    page.wait_for_selector("#confirm-modal:not(.hidden)")
    assert "exact words are known" in page.locator("#confirm-message").inner_text()
    page.click("#confirm-ok")
    page.wait_for_function("() => document.getElementById('lyrics').value.includes('harbour wall')", timeout=60000)

    page.click("#source-lyrics")
    page.wait_for_selector("#confirm-modal:not(.hidden)")
    assert page.input_value("#lyrics") == exact
    page.click("#confirm-cancel")
    state = api(app_server, f"/api/sources/{made['id']}/lyrics")
    assert state["lyrics"] == exact and state["state"] == "done"


def test_a_score_transcribed_again_is_the_one_in_the_box(page, app_server, recording):
    """The box kept the score from before, and a cover or Expand was made from it."""
    with_score(page, app_server, recording)
    heard = page.input_value("#abc")
    page.evaluate("""(text) => { const box = document.getElementById('abc'); box.value = text; box.dispatchEvent(new Event('input')); }""",
                  heard.replace("Q:1/4=100", "Q:1/4=77"))
    page.click("#transcribe")
    page.wait_for_selector("#confirm-modal:not(.hidden)")
    page.click("#confirm-cancel")
    assert tempo_line(page.input_value("#abc")) == 77
    page.click("#transcribe")
    page.wait_for_selector("#confirm-modal:not(.hidden)")
    page.click("#confirm-ok")
    page.wait_for_function("() => /^Q:1.4=100$/m.test(document.getElementById('abc').value)", timeout=60000)
    assert page.input_value("#abc") == heard


def test_the_expand_window_fills_out_a_tunes_few_words(page, app_server, recording):
    """The words heard in a hum were taken as the whole song's, which was then as long as the hum."""
    with_score(page, app_server, recording)
    page.fill("#style", "acoustic folk")
    page.fill("#lyrics", "[Verse]\nHold on, hold on")
    page.click("#source-expand-song")
    page.wait_for_function("() => /would last about/.test(document.getElementById('expand-length').textContent)")
    assert not page.locator("#expand-tune-field").is_visible()        # a short recording of one section
    assert page.locator("#expand-preset").is_visible() and page.locator("#expand-write").is_visible()
    # Only the box's words: they have no chorus, which is said before it is asked for, and as a verse they are short.
    page.select_option("#expand-preset", "words")
    page.wait_for_function("() => /no .Chorus./.test(document.getElementById('expand-status').textContent)")
    assert page.locator("#expand-go").is_disabled()
    page.select_option("#expand-role", "verse")
    page.wait_for_function("() => /is short/.test(document.getElementById('expand-length').textContent)")
    assert page.locator("#expand-go").is_enabled() and page.locator("#expand-status").inner_text() == ""
    page.select_option("#expand-role", "chorus")
    page.select_option("#expand-preset", "short")
    page.wait_for_function("() => !/is short/.test(document.getElementById('expand-length').textContent)")

    page.click("#expand-write")
    page.wait_for_function("() => /harbour wall/.test(document.getElementById('lyrics').value)", timeout=60000)
    words = page.input_value("#lyrics")
    assert words.startswith("[Verse]\nLights along the harbour wall") and words.count("[Chorus]\nHold on, hold on\n") == 2
    # The window is still open, and the words' sections are the structure now.
    page.wait_for_selector("#expand-structure-words:not(.hidden)")
    assert page.locator("#expand-structure-words").inner_text() == "Verse, Chorus, Verse, Chorus, Outro"
    assert not page.locator("#expand-write").is_visible() and page.locator("#expand-go").is_enabled()
    with page.expect_response("**/api/composer/expand") as answer:
        page.click("#expand-go")
    song = wait_take(app_server, answer.value.json()["take_id"])
    assert song["lyrics"] == words and song["follow_structure"]


@pytest.mark.console_allows("Failed to load resource")       # no piano samples here
def test_a_box_dragged_in_the_piano_roll_selects_notes_to_copy(page, app_server, recording):
    """The selection outlasts the box, can be seen, and is what Copy and Paste work on."""
    with_score(page, app_server, recording)
    page.click('#ed-tabs [data-edtab="score"]')
    page.click("#song-roll")
    page.wait_for_selector(".roll-note")
    # the roll scrolls to its notes just after they are drawn: measured before that, the box was dragged over nothing
    page.wait_for_function("""() => { const top = document.querySelector('.roll-note[data-note-id]').getBoundingClientRect().top, now = performance.now();
        if (window.noteTop !== top) { window.noteTop = top; window.noteSince = now; }
        return now - window.noteSince > 400; }""")
    box = page.evaluate("""() => { const all = [...document.querySelectorAll('.roll-note[data-note-id]')].slice(0, 3).map(n => n.getBoundingClientRect());
        return [Math.min(...all.map(r => r.left)), Math.min(...all.map(r => r.top)),
                Math.max(...all.map(r => r.right)), Math.max(...all.map(r => r.bottom))]; }""")
    plain = page.locator(".roll-note[data-note-id]").first.evaluate("n => getComputedStyle(n).backgroundImage")
    page.mouse.move(box[2] + 3, box[3] + 8)        # from the far corner: the first note can start at the grid's edge
    page.mouse.down()
    page.mouse.move(box[0] + 2, box[1] + 2, steps=6)
    page.mouse.up()
    picked = page.locator(".roll-note.selected").count()
    assert picked >= 3 and not page.locator("#roll-selection-box").is_visible()
    assert page.locator(".roll-note.selected").first.evaluate("n => getComputedStyle(n).backgroundImage") != plain
    assert page.locator("#roll-copy").inner_text() == f"Copy ({picked})"
    page.keyboard.press("Control+c")
    assert page.locator("#roll-paste").inner_text() == f"Paste ({picked})"
    before = page.input_value("#abc")
    page.evaluate("() => PianoRoll.seekTick(PianoRoll.model.ticksPerBar)")
    page.keyboard.press("Control+v")
    page.wait_for_function("(was) => document.getElementById('abc').value !== was || "
                           "document.querySelectorAll('.roll-note.selected').length > 0", arg=before)
    assert page.locator(".roll-note.selected").count() == picked


def test_an_instrumental_names_no_recording_until_one_is_chosen(page, app_server, recording):
    """Each page keeps its own recording.  Coming from a cover, the Instrumental page still named the cover's, with
    buttons that did nothing."""
    load_recording(page, app_server, recording)
    page.locator('button.mode[data-mode="inst"]').click()
    expect(page.locator("#source-picker-label")).to_have_text("Choose a recording…")
    expect(page.locator("#transcribe")).to_be_disabled()
    page.locator('button.mode[data-mode="cover"]').click()
    expect(page.locator("#source-picker-label")).to_contain_text(recording.stem)
    expect(page.locator("#transcribe")).to_be_enabled()


def test_extract_style_puts_what_is_heard_in_the_style_box(page, app_server, recording):
    """The listening itself needs its models (tests/test_heardstyle.py has what is made of it): its answer is given here."""
    asked = []

    def heard(route):
        asked.append(route.request.post_data_json["instrumental"])
        route.fulfill(json={"style": f"folk rock, acoustic guitar, drums, {95 + len(asked)} BPM"})
    page.route("**/api/sources/*/style", heard)
    load_recording(page, app_server, recording)
    style = page.locator("#style")
    page.fill("#style", "")

    page.click("#source-style")
    expect(style).to_have_value("folk rock, acoustic guitar, drums, 96 BPM")      # an empty box: nothing to ask
    expect(page.locator("#source-style")).to_have_text("Extract style")
    page.click("#source-style")
    expect(style).to_have_value("folk rock, acoustic guitar, drums, 97 BPM")      # what it put there itself: the same

    page.fill("#style", "my own words, accordion")
    page.click("#source-style")
    page.wait_for_selector("#confirm-modal:not(.hidden)")
    assert "98 BPM" in page.locator("#confirm-message").inner_text()                    # what it would put, to judge by
    page.click("#confirm-cancel")
    expect(style).to_have_value("my own words, accordion")
    page.click("#source-style")
    page.wait_for_selector("#confirm-modal:not(.hidden)")
    page.click("#confirm-ok")
    expect(style).to_have_value("folk rock, acoustic guitar, drums, 99 BPM")

    page.locator('button.mode[data-mode="song"]').click()                               # a new song in that style
    expect(page.locator("#source-style")).to_be_hidden()
    expect(style).to_have_value("folk rock, acoustic guitar, drums, 99 BPM")
    page.locator('button.mode[data-mode="inst"]').click()                               # where no recording is chosen yet
    expect(page.locator("#source-style")).to_be_disabled()
    page.click("#source-picker-btn")
    page.locator(".source-picker-item", has_text=recording.stem).first.click()
    page.click("#source-style")
    expect(style).to_have_value("folk rock, acoustic guitar, drums, 100 BPM")
    assert asked == [False] * 4 + [True]


@pytest.mark.console_allows("status of 400")
def test_extract_style_says_why_it_could_not(page, app_server, recording):
    page.route("**/api/sources/*/style",
               lambda route: route.fulfill(status=400, json={"detail": "there is no sound in this recording"}))
    load_recording(page, app_server, recording)
    page.fill("#style", "my own words")
    page.click("#source-style")
    expect(page.locator("#render-status")).to_contain_text("there is no sound in this recording")
    expect(page.locator("#source-style")).to_be_enabled()
    expect(page.locator("#style")).to_have_value("my own words")

"""Vocal harmony carry-over and context-aware hint text across brand new vs existing takes."""
import pytest

pytest.importorskip("playwright.sync_api")

from helpers import open_new  # noqa: E402

SAMPLE_ABC = (
    "X:1\nT:Test\nM:4/4\nL:1/4\nQ:1/4=120\nK:C\n"
    "V:Vocal\n%verse\nC D E F | G A B c |\n%chorus\nG G F E | D C D E |\n"
)
SAMPLE_LYRICS = "[Verse]\nFirst line here\n[Chorus]\nSing along now"


def test_harmony_hint_and_carryover_on_new_and_edited_takes(page, app_server):
    # 1. Brand new song: hint explains harmonies apply on render, and Audition/Words unlock afterwards.
    open_new(page, "Song")
    page.fill("#lyrics", SAMPLE_LYRICS)
    page.click('#ed-tabs [data-edtab="score"]')
    page.evaluate("() => { paintVocalHarmony(true); }")
    page.click("#harmony-box > summary")
    hint = page.locator("#harmony-make-hint")
    hint.wait_for(state="visible")
    new_text = hint.inner_text()
    assert "added automatically when this take is rendered" in new_text
    assert "Audition and word-level picks" in new_text

    # 2. Existing finished take WITHOUT harmonies: distinct hint.
    page.evaluate(
        """([abc, lyrics]) => {
          const realFetch = window.fetch;
          window.fetch = (url, opts) => {
            if (String(url).endsWith('/vocal-harmony/words')) {
              return Promise.resolve(new Response(JSON.stringify({ sections: {}, unsung: [] }), {
                headers: { 'Content-Type': 'application/json' }
              }));
            }
            return realFetch(url, opts);
          };
          const plainTake = {
            id: 'heard-plain', kind: 'song', title: 'Plain Song', status: 'done', has_audio: true,
            duration: 60, abc, lyrics, style: 'indie rock', seed: 1, mode: 'full', vocal_harmony: null
          };
          State.takes = [plainTake];
          Selection.formTakeId = plainTake.id;
          Selection.boxKind = 'take';
          Selection.boxId = plainTake.id;
          $('abc').value = abc;
          $('lyrics').value = lyrics;
          scoreBaseline(abc);
          paintVocalHarmony(true);
        }""",
        [SAMPLE_ABC, SAMPLE_LYRICS],
    )
    plain_text = hint.inner_text()
    assert "adds your chosen harmonies to this rendition" in plain_text
    assert "Render this score and Write a new plan will also carry" in plain_text
    assert plain_text != new_text

    # 3. Existing finished take WITH harmonies (including word-level picks): distinct hint + carryover payloads.
    payloads = page.evaluate(
        """([abc, lyrics]) => {
          const harmTake = {
            id: 'heard-harm', kind: 'song', title: 'Harm Song', status: 'done', has_audio: true,
            duration: 60, abc, lyrics, style: 'indie rock', seed: 2, mode: 'full',
            vocal_harmony: JSON.stringify({
              sections: { '1': ['third_above', 'double'] },
              spread: { '1': 65 },
              voices: { third_above: { level_db: -6, pan: -45 }, double: { level_db: -8, pan: 0 } },
              words: { '1': { third_above: [[4.0, 6.0]] } },
              lead_db: -1.5,
              lead_pan: -10
            })
          };
          State.takes = [harmTake];
          Selection.formTakeId = harmTake.id;
          Selection.boxKind = 'take';
          Selection.boxId = harmTake.id;
          $('abc').value = abc;
          $('lyrics').value = lyrics;
          scoreBaseline(abc);
          paintVocalHarmony(true);
          return {
            hint: $('harmony-make-hint').textContent,
            forScore: vocalHarmonyWanted('score'),
            forPlan: vocalHarmonyWanted('plan'),
            forSongBody: songBody(99).vocal_harmony
          };
        }""",
        [SAMPLE_ABC, SAMPLE_LYRICS],
    )
    assert "updates the harmonies on this rendition" in payloads["hint"]
    assert "word-level picks are reset" in payloads["hint"]
    assert "Clear all" in payloads["hint"]
    assert payloads["hint"] != plain_text and payloads["hint"] != new_text

    # Render this score carries section indices, spread, mix, and lead settings without stale word timestamps.
    assert payloads["forScore"]["sections"] == {"1": ["third_above", "double"]}
    assert payloads["forScore"]["spread"] == {"1": 65}
    assert payloads["forScore"]["lead_db"] == -1.5
    assert payloads["forScore"]["lead_pan"] == -10
    assert "words" not in payloads["forScore"]

    # Write a new plan and Write score plan translate section indices into named lyric parts ("chorus 1").
    assert payloads["forPlan"]["parts"] == {"chorus 1": ["third_above", "double"]}
    assert payloads["forPlan"]["spread"] == {"chorus 1": 65}
    assert payloads["forSongBody"]["parts"] == {"chorus 1": ["third_above", "double"]}
    assert payloads["forSongBody"]["spread"] == {"chorus 1": 65}

    # Clicking Clear all drops harmonies so subsequent Render/Plan sends {}.
    page.click("#harmony-clear-all")
    after_clear = page.evaluate("() => ({ s: vocalHarmonyWanted('score'), p: vocalHarmonyWanted('plan') })")
    assert after_clear == {"s": {}, "p": {}}

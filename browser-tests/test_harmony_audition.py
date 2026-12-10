"""A vocal harmony audition follows a Level or Pan slider let go while it plays: made afresh, it carries on from where
the one playing had got to."""
import pytest

pytest.importorskip("playwright.sync_api")

SETUP = """() => {
  const rate = 8000, frames = rate * 4;                   // four seconds of silence as a WAV, for each answer
  const wav = new DataView(new ArrayBuffer(44 + frames * 2));
  const text = (at, s) => { for (let i = 0; i < s.length; i++) { wav.setUint8(at + i, s.charCodeAt(i)); } };
  text(0, 'RIFF'); wav.setUint32(4, 36 + frames * 2, true); text(8, 'WAVE'); text(12, 'fmt ');
  wav.setUint32(16, 16, true); wav.setUint16(20, 1, true); wav.setUint16(22, 1, true); wav.setUint32(24, rate, true);
  wav.setUint32(28, rate * 2, true); wav.setUint16(32, 2, true); wav.setUint16(34, 16, true);
  text(36, 'data'); wav.setUint32(40, frames * 2, true);
  window.__asked = [];
  const real = window.fetch;
  window.fetch = (url, opts) => {
    if (String(url).endsWith('/vocal-harmony/audition')) {
      window.__asked.push(JSON.parse(opts.body));
      return Promise.resolve(new Response(wav.buffer.slice(0), { headers: { 'Content-Type': 'audio/wav' } }));
    }
    return real(url, opts);
  };
  window.vocalHarmonyTake = () => ({ id: 'take-1' });
  window.vocalHarmonyChosen = () => ({ '1': ['third_above'] });
  window.vocalHarmonyUsed = () => ['third_above'];
  window.vocalHarmonyScore = () => ({ sent: false });
  $('harmony-list').innerHTML = '<li><button data-hhear="1">Audition</button></li>';
  $('harmony-mix').innerHTML = '<input type="range" min="-18" max="0" value="-8" data-hlevel="third_above">';
}"""


def test_a_slider_let_go_while_an_audition_plays_carries_it_on_with_the_new_mix(page):
    page.evaluate(SETUP)
    page.evaluate("() => auditionVocalHarmony('1')")
    page.wait_for_function("() => VocalHarmony.player && VocalHarmony.player.currentTime > 0.8")
    first = page.evaluate_handle("() => VocalHarmony.player")
    page.evaluate("""() => { const s = $('harmony-mix').querySelector('input'); s.value = '-12';
                             s.dispatchEvent(new Event('input', { bubbles: true }));
                             s.dispatchEvent(new Event('change', { bubbles: true })); }""")
    page.wait_for_function("(old) => VocalHarmony.player && VocalHarmony.player !== old", arg=first)
    asked = page.evaluate("() => window.__asked")
    assert [a["voices"]["third_above"]["level_db"] for a in asked] == [-8, -12]      # the voice's usual level, then the new one
    assert page.evaluate("(old) => old.paused", first)                                 # the old one gave way
    assert page.evaluate("() => VocalHarmony.player.currentTime") > 0.8                 # from where it had got to
    assert page.evaluate("() => VocalHarmony.hearing") == "1"
    # Back to a mix heard before: played from memory, not asked for again.
    page.evaluate("""() => { const s = $('harmony-mix').querySelector('input'); s.value = '-8';
                             s.dispatchEvent(new Event('input', { bubbles: true }));
                             s.dispatchEvent(new Event('change', { bubbles: true })); }""")
    second = page.evaluate_handle("() => VocalHarmony.player")
    page.wait_for_function("(old) => VocalHarmony.player !== old", arg=second)
    assert len(page.evaluate("() => window.__asked")) == 2
    page.evaluate("() => stopVocalHarmonyAudition()")
    assert page.evaluate("() => VocalHarmony.player") is None


def test_create_take_with_new_harmonies_goes_back_to_the_library_with_the_new_take_chosen(page):
    page.evaluate(SETUP)
    page.evaluate("""() => {
      const real = window.fetch;
      window.fetch = (url, opts) => {
        if (String(url).endsWith('/api/takes/take-1/vocal-harmony') && opts && opts.method === 'POST') {
          window.__made = JSON.parse(opts.body);
          return Promise.resolve(new Response(JSON.stringify({ id: 'new-1', title: 'Song · vocal harmony', rendered: false }),
                                              { headers: { 'Content-Type': 'application/json' } }));
        }
        return real(url, opts);
      };
      window.vocalHarmonyWords = () => ({});
      window.vocalHarmonyChosen = () => ({ '1': ['third_above'], '2': ['double'] });
      // The lead and its double spread as far as asked, and only where the double sings.
      $('harmony-list').innerHTML = '<li><input type="range" min="0" max="100" data-hspread="2">' +
        '<input type="range" min="0" max="100" data-hspread="1"></li>';
      $('harmony-list').querySelectorAll('[data-hspread]').forEach((slider) => { slider.value = '60';
        slider.dispatchEvent(new Event('input', { bubbles: true })); });
      window.followVocalHarmony = (made) => { window.__followed = made.id; };
      $('editor-modal').classList.remove('hidden');
      document.body.classList.add('editor-open');
    }""")
    assert page.evaluate("() => editorOpen()")
    page.evaluate("() => makeVocalHarmony()")
    page.wait_for_function("() => !editorOpen()")
    assert page.evaluate("() => Selection.formTakeId") == "new-1"
    assert page.evaluate("() => window.__made.spread") == {"2": 60}
    assert page.evaluate("() => window.__followed") == "new-1"          # the top bar still follows it being made
    assert "Song · vocal harmony" in page.evaluate("() => $('render-status').textContent")


def test_moving_the_spread_while_an_audition_plays_carries_it_on(page):
    page.evaluate(SETUP)
    page.evaluate("""() => { window.vocalHarmonyChosen = () => ({ '1': ['double'] });
                             window.vocalHarmonyUsed = () => ['double'];
                             $('harmony-mix').innerHTML = '';
                             $('harmony-list').innerHTML = '<li><button data-hhear="1">Audition</button>' +
                               '<input type="range" min="0" max="100" data-hspread="1"></li>'; }""")
    page.evaluate("() => auditionVocalHarmony('1')")
    page.wait_for_function("() => VocalHarmony.player && VocalHarmony.player.currentTime > 0.8")
    first = page.evaluate_handle("() => VocalHarmony.player")
    page.evaluate("""() => { const s = $('harmony-list').querySelector('[data-hspread]'); s.value = '40';
                             s.dispatchEvent(new Event('input', { bubbles: true }));
                             s.dispatchEvent(new Event('change', { bubbles: true })); }""")
    page.wait_for_function("(old) => VocalHarmony.player && VocalHarmony.player !== old", arg=first)
    assert [a.get("spread") for a in page.evaluate("() => window.__asked")] == [{}, {"1": 40}]
    assert page.evaluate("() => VocalHarmony.player.currentTime") > 0.8                 # from where it had got to
    assert page.evaluate("() => VocalHarmony.hearing") == "1"
    page.evaluate("() => stopVocalHarmonyAudition()")


def test_the_lead_vocal_level_is_sent_and_an_audition_follows_it(page):
    page.evaluate(SETUP)
    page.evaluate("""() => { VocalHarmony.lead = 0; VocalHarmony.order = []; paintVocalHarmonyMix(); }""")
    assert page.evaluate("() => Boolean($('harmony-mix').querySelector('[data-hlead]'))")
    page.evaluate("() => auditionVocalHarmony('1')")
    page.wait_for_function("() => VocalHarmony.player && VocalHarmony.player.currentTime > 0.8")
    first = page.evaluate_handle("() => VocalHarmony.player")
    page.evaluate("""() => { const s = $('harmony-mix').querySelector('[data-hlead]'); s.value = '-4';
                             s.dispatchEvent(new Event('input', { bubbles: true }));
                             s.dispatchEvent(new Event('change', { bubbles: true })); }""")
    page.wait_for_function("(old) => VocalHarmony.player && VocalHarmony.player !== old", arg=first)
    assert [a["lead_db"] for a in page.evaluate("() => window.__asked")] == [0, -4]
    assert page.evaluate("() => $('harmony-mix').querySelector('[data-hlead-word]').textContent") == "-4 dB"
    # Its place too: sent with the next audition, which carries on.
    second = page.evaluate_handle("() => VocalHarmony.player")
    page.evaluate("""() => { const s = $('harmony-mix').querySelector('[data-hleadpan]'); s.value = '30';
                             s.dispatchEvent(new Event('input', { bubbles: true }));
                             s.dispatchEvent(new Event('change', { bubbles: true })); }""")
    page.wait_for_function("(old) => VocalHarmony.player && VocalHarmony.player !== old", arg=second)
    assert page.evaluate("() => window.__asked[window.__asked.length - 1].lead_pan") == 30
    assert page.evaluate("() => $('harmony-mix').querySelector('[data-hleadpan-word]').textContent") == "30% right"
    page.evaluate("() => stopVocalHarmonyAudition()")


def test_audition_stops_when_editor_closes_or_main_transport_plays(page):
    page.evaluate(SETUP)
    # 1. Closing the editor stops a playing audition.
    page.evaluate("""() => {
      $('editor-modal').classList.remove('hidden');
      document.body.classList.add('editor-open');
      auditionVocalHarmony('1');
    }""")
    page.wait_for_function("() => VocalHarmony.player && !VocalHarmony.player.paused")
    player1 = page.evaluate_handle("() => VocalHarmony.player")
    page.evaluate("() => closeEditor()")
    assert page.evaluate("(p) => p.paused", player1)
    assert page.evaluate("() => VocalHarmony.player === null && VocalHarmony.hearing === null")

    # 2. Starting playback on the main transport stops a playing audition.
    page.evaluate("() => auditionVocalHarmony('1')")
    page.wait_for_function("() => VocalHarmony.player && !VocalHarmony.player.paused")
    player2 = page.evaluate_handle("() => VocalHarmony.player")
    page.evaluate("() => $('audio').dispatchEvent(new Event('play'))")
    assert page.evaluate("(p) => p.paused", player2)
    assert page.evaluate("() => VocalHarmony.player === null && VocalHarmony.hearing === null")

    # 3. Starting an audition pauses the main transport if it was playing.
    page.evaluate("""() => {
      const rate = 8000, frames = rate * 4;
      const wav = new DataView(new ArrayBuffer(44 + frames * 2));
      const text = (at, s) => { for (let i = 0; i < s.length; i++) { wav.setUint8(at + i, s.charCodeAt(i)); } };
      text(0, 'RIFF'); wav.setUint32(4, 36 + frames * 2, true); text(8, 'WAVE'); text(12, 'fmt ');
      wav.setUint32(16, 16, true); wav.setUint16(20, 1, true); wav.setUint16(22, 1, true); wav.setUint32(24, rate, true);
      wav.setUint32(28, rate * 2, true); wav.setUint16(32, 2, true); wav.setUint16(34, 16, true);
      text(36, 'data'); wav.setUint32(40, frames * 2, true);
      const url = URL.createObjectURL(new Blob([wav.buffer], { type: 'audio/wav' }));
      $('audio').src = url;
      return $('audio').play();
    }""")
    page.wait_for_function("() => !$('audio').paused")
    page.evaluate("() => auditionVocalHarmony('1')")
    page.wait_for_function("() => VocalHarmony.player && !VocalHarmony.player.paused")
    assert page.evaluate("() => $('audio').paused")
    page.evaluate("() => stopVocalHarmonyAudition()")

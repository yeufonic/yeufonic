from pathlib import Path

STATIC = Path(__file__).resolve().parent.parent / "app" / "static"


def test_hotkeys_modal_exists_in_index_html():
    html = (STATIC / "index.html").read_text(encoding="utf-8")
    assert 'id="hotkeys-modal"' in html
    assert 'id="hotkeys-title"' in html
    assert 'id="hotkeys-close"' in html
    assert 'class="modal hidden"' in html
    assert 'id="menu-hotkeys"' not in html
    assert 'id="menu-logs"' not in html


def test_hotkeys_css_rules():
    css = (STATIC / "styles.css").read_text(encoding="utf-8")
    assert "#hotkeys-modal { z-index: 70; }" in css
    assert ".modal-box.hotkeys-box" in css
    assert "kbd {" in css


def test_hotkeys_script_wiring_and_handler():
    app_js = (STATIC / "app.js").read_text(encoding="utf-8")
    assert "function openHotkeys()" in app_js
    assert "function closeHotkeys()" in app_js
    assert "function toggleHotkeys()" in app_js
    assert "function wireHotkeys()" in app_js
    assert "wireHotkeys();" in app_js

    # Escape handler
    assert "event.key === 'Escape' && $('hotkeys-modal')" in app_js

    # Keydown ? handler after typing guard
    guard_idx = app_js.index("/^(INPUT|TEXTAREA|SELECT)$/.test(tag)")
    hotkey_idx = app_js.index("event.key === '?' || (event.key === '/' && event.shiftKey)")
    assert guard_idx < hotkey_idx, "? must be checked after the input/textarea typing guard"
    assert "toggleHotkeys();" in app_js[hotkey_idx:hotkey_idx + 250]


def test_logs_hotkey_works_anywhere():
    app_js = (STATIC / "app.js").read_text(encoding="utf-8")
    guard_idx = app_js.index("/^(INPUT|TEXTAREA|SELECT)$/.test(tag)")
    logs_key_idx = app_js.index("event.key === 'l' || event.key === 'L'")
    modal_guard_idx = app_js.index("var rackOverEditor = ")
    assert guard_idx < logs_key_idx < modal_guard_idx, (
        "L hotkey must be placed after the typing guard but before modal/editor guards"
    )
    snippet = app_js[logs_key_idx:logs_key_idx + 400]
    assert "if (LogsState.open) { closeLogsModal(); } else { showLogs(); }" in snippet


def test_popout_logs_closes_on_escape_and_l():
    logs_html = (STATIC / "logs.html").read_text(encoding="utf-8")
    assert "event.key === 'Escape'" in logs_html
    assert "event.key === 'l' || event.key === 'L'" in logs_html


def test_guide_documents_question_mark_hotkey():
    guide = (STATIC / "guide.md").read_text(encoding="utf-8")
    assert "| ? | show or hide the hot keys; again to close |" in guide


def test_fullscreen_hotkey_works_anywhere():
    app_js = (STATIC / "app.js").read_text(encoding="utf-8")
    assert "function toggleFullscreen()" in app_js
    assert "window.toggleFullscreen = toggleFullscreen;" in app_js
    assert "function lockEscape()" in app_js
    assert "navigator.keyboard.lock(['Escape'])" in app_js
    guard_idx = app_js.index("/^(INPUT|TEXTAREA|SELECT)$/.test(tag)")
    fs_key_idx = app_js.index("event.key === 'f' || event.key === 'F'")
    modal_guard_idx = app_js.index("var rackOverEditor = ")
    assert guard_idx < fs_key_idx < modal_guard_idx, (
        "F hotkey must be placed after the typing guard but before modal/editor guards"
    )
    snippet = app_js[fs_key_idx:fs_key_idx + 200]
    assert "toggleFullscreen();" in snippet

    # Visualizer does not exit fullscreen when closed
    vis_js = (STATIC / "visualizer.js").read_text(encoding="utf-8")
    stop_full_idx = vis_js.index("this.stopFull();")
    vis_close_snippet = vis_js[stop_full_idx:stop_full_idx + 100]
    assert "document.exitFullscreen" not in vis_close_snippet


def test_popout_logs_and_guide_fullscreen_hotkey():
    logs_html = (STATIC / "logs.html").read_text(encoding="utf-8")
    assert "event.key === 'f' || event.key === 'F'" in logs_html
    assert "toggleFullscreen()" in logs_html

    guide_html = (STATIC / "guide.html").read_text(encoding="utf-8")
    assert "event.key === 'f' || event.key === 'F'" in guide_html
    assert "toggleFullscreen()" in guide_html


def test_fullscreen_hotkey_documented():
    html = (STATIC / "index.html").read_text(encoding="utf-8")
    assert '<div class="hotkey-row"><span class="hk-keys"><kbd>F</kbd></span><span class="hk-desc">Toggle fullscreen</span></div>' in html
    assert 'title="Toggle Fullscreen (F)"' in html
    guide = (STATIC / "guide.md").read_text(encoding="utf-8")
    assert "| F | toggle fullscreen |" in guide


def test_mastering_hotkey_works_in_editor_and_jam():
    app_js = (STATIC / "app.js").read_text(encoding="utf-8")
    jam_js = (STATIC / "jam.js").read_text(encoding="utf-8")

    # Editor: M toggles the Mastering Rack after typing guard and when inEditor is active
    guard_idx = app_js.index("/^(INPUT|TEXTAREA|SELECT)$/.test(tag)")
    ed_m_idx = app_js.index("if (inEditor && (event.key === 'm' || event.key === 'M')")
    assert guard_idx < ed_m_idx
    ed_snippet = app_js[ed_m_idx:app_js.index("if (event.code === 'Space')", ed_m_idx)]
    assert "window.Rack.toggle(false)" in ed_snippet
    assert "toggleEdMastering();" in ed_snippet

    # Jam: M toggles the Mastering Rack inside handleKey, handing off JamSync cleanly if active
    hk_idx = jam_js.index("function handleKey(event)")
    jam_hk = jam_js[hk_idx:hk_idx + 2600]
    assert "event.key === 'm' || event.key === 'M'" in jam_hk
    assert "window.Rack.toggle(false)" in jam_hk
    assert "window.Rack.openForTake(targetTake)" in jam_hk
    assert "JamSync.disable({ handoff: true })" in jam_hk

    # Visualizer: M opens/closes Mastering Rack above the visualizer, and Esc closes the rack before the visualizer
    css = (STATIC / "styles.css").read_text(encoding="utf-8")
    assert "body.visualizer-open > *:not(#visualizer-modal):not(#rack-panel)" in css
    assert "body.visualizer-open .rack-panel.is-open { z-index: 960; visibility: visible; }" in css
    vis_m_idx = app_js.index("// M opens/closes the Mastering Rack while the Visualizer is open.")
    assert guard_idx < vis_m_idx
    vis_snippet = app_js[vis_m_idx:app_js.index("// V is the visualizer", vis_m_idx)]
    assert "window.Visualizer.isOpen" in vis_snippet
    assert "window.Rack.toggle(false)" in vis_snippet
    assert "window.Rack.openForTake(visTake)" in vis_snippet
    vis_esc_idx = app_js.index("if (event.key === 'Escape' && window.Visualizer && window.Visualizer.isOpen)")
    vis_esc = app_js[vis_esc_idx:vis_esc_idx + 240]
    assert "if (event.rackClosed) { return; }" in vis_esc
    assert "window.Rack.toggle(false)" in vis_esc



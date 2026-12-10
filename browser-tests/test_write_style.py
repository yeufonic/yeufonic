"""Write style: expanding a brief prompt in the Style box into a rich YuE2 style prompt."""
import pytest

pytest.importorskip("playwright.sync_api")

from helpers import open_new  # noqa: E402


def test_write_style_button_expands_prompt_and_validates_empty(page, app_server):
    open_new(page, "Song")
    style = page.locator("#style")
    picker = page.locator("#style-picker-btn")
    write_btn = page.locator("#style-write")
    save_btn = page.locator("#style-save")

    write_btn.wait_for(state="visible")

    # Sits right under the Style box, on the same row as Choose a style and Save.
    sbox, pbox, wbox, svbox = style.bounding_box(), picker.bounding_box(), write_btn.bounding_box(), save_btn.bounding_box()
    assert wbox["y"] >= sbox["y"] + sbox["height"] - 1
    assert abs(wbox["y"] - pbox["y"]) < 10
    assert abs(wbox["y"] - svbox["y"]) < 10
    assert pbox["x"] + pbox["width"] <= wbox["x"] + 1
    assert wbox["x"] + wbox["width"] <= svbox["x"] + 1

    # Inactive when the Style box is empty or whitespace-only.
    style.fill("")
    assert write_btn.is_disabled()
    style.fill("   ")
    assert write_btn.is_disabled()

    # Typing a brief seed enables Write style and expands it via the backend LLM/Gemma pipeline.
    style.fill("moody 80s synthwave")
    assert not write_btn.is_disabled()
    write_btn.click()
    page.wait_for_function(
        "() => document.getElementById('style').value.includes('Juno-106')",
        timeout=15000,
    )
    expanded = style.input_value()
    assert "Late 80s Dark Synthwave" in expanded
    assert "118 BPM" in expanded
    assert not write_btn.is_disabled()
    assert not save_btn.is_disabled()
    # Vocal chips picked up "female" and "breathy" from the expanded style.
    assert page.locator("#vocal-sex .chip.active[data-sex='female']").count() == 1
    assert page.locator("#vocal-tone .chip.active[data-tone='breathy']").count() == 1

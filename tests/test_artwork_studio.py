"""Artwork Studio: fine-grained prompt controls, provider overrides, prompt drafting,
non-destructive text overlay compositing, image uploads, history, and frontend hotkey A wiring."""
import asyncio
import time
from pathlib import Path

import numpy as np
import pytest

from app import artwork, jobs, llm
from app.db import set_setting
from conftest import make_take


@pytest.fixture(autouse=True)
def clean_art_state():
    artwork.STATE.clear()
    artwork.OPTIONS_FOR.clear()
    artwork.STYLE_FOR.clear()
    artwork.DIRECT_FOR.clear()
    artwork._EXTERNAL.clear()
    artwork.clear_failures()
    jobs.ART_WAITING.clear()
    yield
    artwork.STATE.clear()
    artwork.OPTIONS_FOR.clear()
    artwork.STYLE_FOR.clear()
    artwork.DIRECT_FOR.clear()
    artwork._EXTERNAL.clear()
    artwork.clear_failures()
    jobs.ART_WAITING.clear()


def _solid_png(rgb=(40, 90, 140), size=16) -> bytes:
    rgba = np.zeros((size, size, 4), np.uint8)
    rgba[..., :3] = rgb
    rgba[..., 3] = 255
    return artwork.png_bytes(rgba)


def _white_framed_png(size=40) -> bytes:
    rgba = np.full((size, size, 4), 255, np.uint8)
    rgba[14:26, 14:26, :3] = (20, 40, 120)
    return artwork.png_bytes(rgba)


def _take():
    return make_take(
        title="Copper Lantern",
        style="indie folk, warm acoustic, 90 bpm",
        lyrics="[verse]\nFog along the harbour stone\n[chorus]\nHold the lantern high",
        seed=42,
    )


# ------------------------------------------------------------------ prompt controls
def test_default_style_off_and_field_toggles_in_description_and_take_scene():
    take = _take()

    # Turning off default style removes Hipgnosis from both LLM prompt and take scene
    req = artwork.description_request(take, opts={
        "use_default_style": False,
        "include_title": False,
        "include_song_style": False,
        "include_lyrics": False,
        "prompt": "brutalist concrete tower in mist",
    })
    assert "Hipgnosis" not in req
    assert artwork.PROMPT_BRIEF not in req
    assert "Song title:" not in req
    assert "Song style:" not in req
    assert "Lyrics:" not in req
    assert "Additional visual direction: brutalist concrete tower in mist" in req

    # Custom style with default style off preserves only custom style
    req_style = artwork.description_request(take, opts={
        "use_default_style": False,
        "include_title": True,
        "include_song_style": True,
        "include_lyrics": True,
        "style": "bold woodcut print",
    })
    assert "Album art style: bold woodcut print" in req_style
    assert "Song title: Copper Lantern" in req_style
    assert "Song style: indie folk, warm acoustic, 90 bpm" in req_style
    assert "Hold the lantern high" in req_style
    assert "Hipgnosis" not in req_style

    # No-LLM take_description with use_default_style=False omits Hipgnosis prefix
    scene_only = artwork.take_description(take, scene="a brass bell in rain", opts={
        "use_default_style": False,
        "include_title": False,
        "include_song_style": False,
        "include_lyrics": False,
        "style": "monochrome lithograph",
        "prompt": "high contrast",
    })
    assert "Hipgnosis" not in scene_only
    assert "high contrast" in scene_only
    assert "monochrome lithograph" in scene_only
    assert "a brass bell in rain" in scene_only

    # klein_request with use_default_style=False drops KLEIN_LOOK
    klein_prompt = artwork.klein_request("a brass bell in rain", take=take, opts={
        "use_default_style": False,
        "include_title": False,
        "sleeve_wear": "off",
    })
    assert artwork.KLEIN_LOOK not in klein_prompt
    assert artwork.KLEIN_WORN not in klein_prompt
    assert "a brass bell in rain" in klein_prompt


def test_direct_mode_title_wear_and_skip_cut_out(client, monkeypatch):
    take = _take()
    monkeypatch.setattr(artwork, "engine_options", lambda: {"pictures": True, "klein": {"4b": ["m4", "t4"]}})
    drawn = []

    async def fake_draw_engine(take_id, description, title="", as_given=False,
                               seed=None, klein_override=None, opts=None):
        drawn.append((description, as_given, seed, klein_override))
        return _white_framed_png()

    monkeypatch.setattr(jobs, "_draw_on_engine", fake_draw_engine)
    monkeypatch.setattr(jobs, "songs_in_flight", lambda: False)

    resp = client.post(f"/api/takes/{take['id']}/art", json={
        "mode": "direct",
        "prompt": "An iron lighthouse in copper twilight",
        "title_on_cover": "bottom band",
        "title_text": "HARBOUR LIGHT",
        "sleeve_wear": "on",
        "cut_out": False,
        "drawer": "local",
        "klein_model": "4b",
        "seed": 123456,
    })
    assert resp.status_code == 200
    jobs.ART_WAITING.clear()
    asyncio.run(jobs.run_art(take["id"], on_gpu=True))

    assert len(drawn) == 1
    desc, as_given, used_seed, klein_ov = drawn[0]
    assert as_given is True
    assert used_seed == 123456
    assert klein_ov == "4b"
    assert desc.startswith("An iron lighthouse in copper twilight")
    assert "harbour light" in desc.lower()
    assert artwork.KLEIN_WORN in desc

    # cut_out=False keeps original white-bordered dimensions instead of trimming
    out = artwork.decode(artwork.png_path(take["id"]).read_bytes())
    assert out.shape[:2] == (40, 40)
    assert out[0, 0, 3] == 255

    info = client.get(f"/api/takes/{take['id']}/art").json()
    assert info["meta"]["seed"] == 123456
    assert info["meta"]["drawer"] == "local"
    assert info["meta"]["prompt_used"] == desc


def test_provider_overrides_for_external_llm_and_image_model(client, monkeypatch):
    take = _take()
    set_setting("llm.provider", "local")  # even when Settings say local, explicit studio choice works
    set_setting("llm.api_url", "https://api.example.test/v1")
    set_setting("llm.api_key", "secret-test-key")

    seen_llm = []
    seen_draw = []

    async def fake_chat(messages, **kwargs):
        seen_llm.append((messages[0]["content"], kwargs.get("config_override")))
        return "A solitary buoy on glass water."

    async def fake_draw(description, as_given=False, image_model_override=None):
        seen_draw.append((description, as_given, image_model_override))
        return _solid_png((100, 120, 140))

    monkeypatch.setattr(llm, "chat_complete", fake_chat)
    monkeypatch.setattr(artwork, "draw", fake_draw)

    resp = client.post(f"/api/takes/{take['id']}/art", json={
        "mode": "guided",
        "use_default_style": False,
        "describer": "external",
        "llm_model": "custom-writer-model",
        "drawer": "external",
        "image_model": "custom-image-model",
    })
    assert resp.status_code == 200
    info = {}
    for _ in range(50):
        info = client.get(f"/api/takes/{take['id']}/art").json()
        if info["state"] in ("ready", "failed"):
            break
        time.sleep(0.02)

    assert len(seen_llm) == 1
    assert seen_llm[0][1] == {"model": "custom-writer-model"}
    assert "Hipgnosis" not in seen_llm[0][0]
    assert len(seen_draw) == 1
    assert seen_draw[0][2] == "custom-image-model"

    assert info["state"] == "ready"
    assert "custom-writer-model" in (info["words"] or "")
    assert "custom-image-model" in (info["words"] or "")


def test_validation_rejects_invalid_title_position_and_blank_direct_prompt(client, monkeypatch):
    take = _take()
    monkeypatch.setattr(artwork, "engine_options", lambda: {"pictures": True, "klein": {"4b": ["m", "t"]}})

    bad_pos = client.post(f"/api/takes/{take['id']}/art", json={
        "mode": "guided",
        "title_on_cover": "floating upside down",
        "drawer": "local",
    })
    assert bad_pos.status_code == 400

    blank_direct = client.post(f"/api/takes/{take['id']}/art", json={
        "mode": "direct",
        "prompt": "   ",
        "drawer": "local",
    })
    assert blank_direct.status_code == 400


# ------------------------------------------------------------------ prompt drafting
def test_draft_prompt_take_and_external(client, monkeypatch):
    take = _take()

    res_take = client.post(f"/api/takes/{take['id']}/art/draft-prompt", json={
        "mode": "guided",
        "describer": "take",
        "use_default_style": False,
        "include_title": False,
        "include_lyrics": False,
        "prompt": "velvet fog",
    })
    assert res_take.status_code == 200
    data = res_take.json()
    assert data["writer"] == "from the take itself"
    assert "velvet fog" in data["prompt"]
    assert "Hipgnosis" not in data["prompt"]

    set_setting("llm.api_url", "https://api.example.test/v1")
    set_setting("llm.api_key", "secret-test-key")

    async def fake_chat(messages, **kwargs):
        assert kwargs.get("config_override") == {"model": "draft-model-x"}
        return "A brass compass submerged in clear harbour water."

    monkeypatch.setattr(llm, "chat_complete", fake_chat)
    res_ext = client.post(f"/api/takes/{take['id']}/art/draft-prompt", json={
        "mode": "guided",
        "describer": "external",
        "llm_model": "draft-model-x",
        "use_default_style": False,
    })
    assert res_ext.status_code == 200
    assert res_ext.json() == {
        "prompt": "A brass compass submerged in clear harbour water.",
        "writer": "draft-model-x",
    }


# ------------------------------------------------------------------ non-destructive overlay & upload
def test_compose_overlay_preserves_base_and_reverts_cleanly(client):
    take = _take()
    base_png = _solid_png((20, 30, 40), size=12)
    composed_png = _solid_png((220, 200, 120), size=12)

    artwork.art_dir().mkdir(parents=True, exist_ok=True)
    artwork.png_path(take["id"]).write_bytes(base_png)

    overlay_json = '{"border":"offwhite","layers":[{"id":"l1","text":"COPPER LANTERN","x":0.5,"y":0.14}]}'
    comp = client.post(
        f"/api/takes/{take['id']}/art/compose",
        files={"image": ("artwork.png", composed_png, "image/png")},
        data={"overlay": overlay_json},
    )
    assert comp.status_code == 200
    info = comp.json()
    assert info["has"] is True
    assert info["has_base"] is True
    assert info["overlay"]["border"] == "offwhite"
    assert info["overlay"]["layers"][0]["text"] == "COPPER LANTERN"

    # Active art.png serves composed, ?base=1 serves clean original
    assert client.get(f"/api/takes/{take['id']}/art.png").content == composed_png
    assert client.get(f"/api/takes/{take['id']}/art.png?base=1").content == base_png

    # Invalid image bytes or invalid overlay JSON rejected cleanly
    assert client.post(
        f"/api/takes/{take['id']}/art/compose",
        files={"image": ("bad.png", b"not-an-image", "image/png")},
    ).status_code == 400
    assert client.post(
        f"/api/takes/{take['id']}/art/compose",
        files={"image": ("artwork.png", composed_png, "image/png")},
        data={"overlay": "{bad"},
    ).status_code == 400

    # Revert restores base image and drops overlay state
    rev = client.delete(f"/api/takes/{take['id']}/art/overlay")
    assert rev.status_code == 200
    rev_info = rev.json()
    assert rev_info["has_base"] is False
    assert rev_info["overlay"] is None
    assert client.get(f"/api/takes/{take['id']}/art.png").content == base_png


def test_compose_on_a_take_with_no_picture_keeps_the_picture_it_was_put_on(client):
    # A blank take, or one showing the cover of the take it is inside, has no clean image of its own: the page sends
    # the one under the text, so saving again does not letter over the text already saved.
    take = _take()
    under = _solid_png((60, 90, 120), size=12)
    first = _solid_png((200, 180, 90), size=12)
    second = _solid_png((90, 180, 200), size=12)
    comp = client.post(
        f"/api/takes/{take['id']}/art/compose",
        files={"image": ("artwork.png", first, "image/png"), "base": ("base.png", under, "image/png")},
        data={"overlay": '{"border":"none","layers":[{"id":"l1","text":"TIN HARBOUR"}]}'},
    )
    assert comp.status_code == 200 and comp.json()["has_base"] is True
    assert client.get(f"/api/takes/{take['id']}/art.png?base=1").content == under
    # Once the take has a clean image, a later save keeps it whatever is sent.
    again = client.post(
        f"/api/takes/{take['id']}/art/compose",
        files={"image": ("artwork.png", second, "image/png"), "base": ("base.png", first, "image/png")},
        data={"overlay": '{"border":"none","layers":[{"id":"l1","text":"TIN HARBOUR 2"}]}'},
    )
    assert again.status_code == 200
    assert client.get(f"/api/takes/{take['id']}/art.png").content == second
    assert client.get(f"/api/takes/{take['id']}/art.png?base=1").content == under
    assert client.post(
        f"/api/takes/{take['id']}/art/compose",
        files={"image": ("artwork.png", second, "image/png"), "base": ("base.png", b"not-an-image", "image/png")},
    ).status_code == 400


def test_text_on_a_take_with_no_picture_is_a_layout_until_one_comes(client):
    take = _take()
    layout = {"border": "none", "layers": [{"id": "l1", "role": "title", "text": "TIN HARBOUR"}]}
    got = client.put(f"/api/takes/{take['id']}/art/layout", json={"overlay": layout})
    assert got.status_code == 200
    now = got.json()
    assert now["has"] is False and now["overlay"]["layers"][0]["text"] == "TIN HARBOUR" and now["history"] == []

    # An upload keeps the layout for the studio to put on, and nothing goes among the previous covers.
    up = client.post(f"/api/takes/{take['id']}/art/upload",
                     files={"image": ("cover.png", _solid_png((40, 60, 200), size=12), "image/png")})
    assert up.status_code == 200
    now = client.get(f"/api/takes/{take['id']}/art").json()
    assert now["has"] is True and now["has_base"] is False and now["history"] == []
    assert now["overlay"]["layers"][0]["text"] == "TIN HARBOUR"
    # With a picture there, a layout alone is refused: its text goes onto the picture.
    assert client.put(f"/api/takes/{take['id']}/art/layout", json={"overlay": layout}).status_code == 409

    # A picture made over a cover's own text (not a waiting layout) starts plain, as before.
    artwork.save_composed(take["id"], _solid_png((1, 2, 3), size=12), layout)
    artwork.save_upload(take["id"], _solid_png((9, 9, 9), size=12))
    assert client.get(f"/api/takes/{take['id']}/art").json()["overlay"] is None


def test_upload_replaces_cover_and_archives_previous(client):
    take = _take()
    first = _solid_png((10, 20, 30), size=10)
    second = _solid_png((200, 50, 60), size=10)

    artwork.art_dir().mkdir(parents=True, exist_ok=True)
    artwork.png_path(take["id"]).write_bytes(first)

    up = client.post(
        f"/api/takes/{take['id']}/art/upload",
        files={"image": ("cover.png", second, "image/png")},
    )
    assert up.status_code == 200
    info = up.json()
    assert info["has"] is True
    assert len(info["history"]) == 1
    assert artwork.decode(client.get(f"/api/takes/{take['id']}/art.png").content)[0, 0, 0] == 200

    # Bad upload rejected without losing current cover
    bad = client.post(
        f"/api/takes/{take['id']}/art/upload",
        files={"image": ("bad.bin", b"not-an-image", "application/octet-stream")},
    )
    assert bad.status_code == 400


# ------------------------------------------------------------------ history
def test_history_archive_serve_restore_delete_and_cleanup(client):
    take = _take()
    first = _solid_png((11, 22, 33), size=10)
    second = _solid_png((44, 55, 66), size=10)
    raw = _solid_png((1, 2, 3), size=10)

    artwork.keep(take["id"], "First scene", raw, first, "model-a", "writer-a")
    artwork.keep(take["id"], "Second scene", raw, second, "model-b", "writer-b")

    info = client.get(f"/api/takes/{take['id']}/art").json()
    assert len(info["history"]) == 1
    hist_id = info["history"][0]["id"]
    assert "First scene" in (info["history"][0]["words"] or "")

    hist_img = client.get(f"/api/takes/{take['id']}/art/history/{hist_id}.png")
    assert hist_img.status_code == 200
    assert hist_img.content == first

    # Traversal / bad id rejected
    assert client.get(f"/api/takes/{take['id']}/art/history/..%2Fsecret.png").status_code == 404
    assert client.post(f"/api/takes/{take['id']}/art/history/missing-id/restore").status_code == 404

    # Restore brings back first and swaps second into history (no duplicate active cover in history)
    res = client.post(f"/api/takes/{take['id']}/art/history/{hist_id}/restore")
    assert res.status_code == 200
    assert client.get(f"/api/takes/{take['id']}/art.png").content == first
    res_info = res.json()
    assert len(res_info["history"]) == 1
    assert "Second scene" in (res_info["history"][0]["words"] or "")
    assert "First scene" in (res_info["words"] or "")

    # Restoring back and forth 6 times never creates duplicates
    for step in range(6):
        cur_hist = client.get(f"/api/takes/{take['id']}/art").json()["history"]
        assert len(cur_hist) == 1
        flip = client.post(f"/api/takes/{take['id']}/art/history/{cur_hist[0]['id']}/restore")
        assert flip.status_code == 200
        flip_info = flip.json()
        assert len(flip_info["history"]) == 1
        expected_active = second if step % 2 == 0 else first
        assert client.get(f"/api/takes/{take['id']}/art.png").content == expected_active

    # Delete remaining history item leaves history empty
    rem_id = client.get(f"/api/takes/{take['id']}/art").json()["history"][0]["id"]
    del_res = client.delete(f"/api/takes/{take['id']}/art/history/{rem_id}")
    assert del_res.status_code == 200
    assert del_res.json()["history"] == []

    # Forget removes history folder completely
    artwork.forget(take["id"])
    assert not artwork.history_dir(take["id"]).exists()


def test_default_background_keeps_previous_covers_and_the_current_one(client):
    take = _take()
    first = _solid_png((12, 24, 36), size=10)
    second = _solid_png((48, 60, 72), size=10)
    raw = _solid_png((1, 2, 3), size=10)
    artwork.keep(take["id"], "First scene", raw, first, "model-a", "writer-a")
    artwork.keep(take["id"], "Second scene", raw, second, "model-b", "writer-b")
    assert len(client.get(f"/api/takes/{take['id']}/art").json()["history"]) == 1

    res = client.delete(f"/api/takes/{take['id']}/art")
    assert res.status_code == 200
    info = res.json()
    assert info["has"] is False and info["plain"] is True
    # The cover it had joins the one already there: both can be brought back.
    assert len(info["history"]) == 2
    assert "Second scene" in (info["history"][0]["words"] or "")

    back = client.post(f"/api/takes/{take['id']}/art/history/{info['history'][0]['id']}/restore")
    assert back.status_code == 200
    assert back.json()["plain"] is False
    assert client.get(f"/api/takes/{take['id']}/art.png").content == second


def test_restored_cover_keeps_its_editable_text(client):
    take = _take()
    clean = _solid_png((20, 30, 40), size=12)
    composed = _solid_png((220, 200, 120), size=12)
    other = _solid_png((90, 10, 10), size=12)
    raw = _solid_png((1, 2, 3), size=12)
    artwork.keep(take["id"], "Clean scene", raw, clean, "model-a", "writer-a")
    overlay_json = '{"border":"none","layers":[{"id":"l1","text":"COPPER LANTERN","x":0.5,"y":0.14}]}'
    assert client.post(
        f"/api/takes/{take['id']}/art/compose",
        files={"image": ("artwork.png", composed, "image/png")},
        data={"overlay": overlay_json},
    ).status_code == 200

    # A new picture moves the cover with text into history, its clean image and layout with it.
    artwork.keep(take["id"], "Another scene", raw, other, "model-b", "writer-b")
    hist = client.get(f"/api/takes/{take['id']}/art").json()["history"]
    assert len(hist) == 1  # the side files are not entries of their own

    res = client.post(f"/api/takes/{take['id']}/art/history/{hist[0]['id']}/restore")
    assert res.status_code == 200
    info = res.json()
    assert info["has_base"] is True
    assert info["overlay"]["layers"][0]["text"] == "COPPER LANTERN"
    assert client.get(f"/api/takes/{take['id']}/art.png").content == composed
    assert client.get(f"/api/takes/{take['id']}/art.png?base=1").content == clean

    # Removing the entry takes its side files too.
    back = client.get(f"/api/takes/{take['id']}/art").json()["history"][0]["id"]
    assert client.delete(f"/api/takes/{take['id']}/art/history/{back}").status_code == 200
    assert not any(artwork.history_dir(take["id"]).iterdir())


def test_history_deduplicates_preexisting_duplicates_and_preserves_three_unique_covers(client):
    take = _take()
    c1 = _solid_png((10, 10, 10), size=10)
    c2 = _solid_png((20, 80, 160), size=10)
    c3 = _solid_png((200, 120, 30), size=10)
    raw = _solid_png((1, 2, 3), size=10)

    artwork.keep(take["id"], "Cover one", raw, c1, "model", "writer")
    artwork.keep(take["id"], "Cover two", raw, c2, "model", "writer")
    artwork.keep(take["id"], "Cover three", raw, c3, "model", "writer")

    info = client.get(f"/api/takes/{take['id']}/art").json()
    assert len(info["history"]) == 2
    hist_bytes = {
        client.get(item["url"]).content for item in info["history"]
    }
    assert hist_bytes == {c1, c2}

    # Simulate pre-fix duplicate files in history directory (duplicates of c2 and active c3)
    hdir = artwork.history_dir(take["id"])
    (hdir / "dup-c2-a.png").write_bytes(c2)
    (hdir / "dup-c2-b.png").write_bytes(c2)
    (hdir / "dup-active-c3.png").write_bytes(c3)

    # list_history filters out active cover and duplicates immediately
    deduped = client.get(f"/api/takes/{take['id']}/art").json()["history"]
    assert len(deduped) == 2
    assert {client.get(item["url"]).content for item in deduped} == {c1, c2}

    # Restoring c1 removes all duplicate copies of c1/c2/c3 from disk as well
    c1_item = next(item for item in deduped if client.get(item["url"]).content == c1)
    res = client.post(f"/api/takes/{take['id']}/art/history/{c1_item['id']}/restore")
    assert res.status_code == 200
    after_restore = res.json()["history"]
    assert len(after_restore) == 2
    assert {client.get(item["url"]).content for item in after_restore} == {c2, c3}
    assert len(list(hdir.glob("*.png"))) == 2

    # Deleting c2 removes it cleanly even if extra duplicates existed on disk
    (hdir / "extra-dup-c2.png").write_bytes(c2)
    c2_item = next(item for item in after_restore if client.get(item["url"]).content == c2)
    del_res = client.delete(f"/api/takes/{take['id']}/art/history/{c2_item['id']}")
    assert del_res.status_code == 200
    assert len(del_res.json()["history"]) == 1
    assert len(list(hdir.glob("*.png"))) == 1


# ------------------------------------------------------------------ frontend wiring
def test_frontend_artwork_studio_modal_hotkey_and_module():
    static = Path(__file__).resolve().parent.parent / "app" / "static"
    html = (static / "index.html").read_text(encoding="utf-8")
    app_js = (static / "app.js").read_text(encoding="utf-8")
    art_js = (static / "artwork.js").read_text(encoding="utf-8")

    # HTML modal, script tag, and hotkey documentation
    assert 'id="artwork-modal"' in html
    assert 'id="artwork-shell"' in html
    assert '/static/artwork.js?v={{VERSION}}' in html
    assert '<kbd>A</kbd>' in html

    # app.js hotkey A, Escape order, and studio entry points
    assert "'meivntsdjacr'.indexOf(key)" in app_js
    assert "window.ArtworkStudio.toggleForTake(take)" in app_js
    assert "window.ArtworkStudio.openForTake(edTake)" in app_js
    esc_settings = app_js.index("event.key === 'Escape' && !$('settings-modal').classList.contains('hidden')")
    esc_artwork = app_js.index("event.key === 'Escape' && window.ArtworkStudio && window.ArtworkStudio.isOpen()")
    esc_editor = app_js.index("event.key === 'Escape' && typeof editorOpen === 'function' && editorOpen()")
    assert esc_settings < esc_artwork < esc_editor
    assert 'data-pic="studio"' in app_js
    assert "cover-popup-studio" in app_js

    # artwork.js exports & core features
    assert "window.ArtworkStudio = {" in art_js
    assert "openForTake: openForTake" in art_js
    assert "toggleForTake: toggleForTake" in art_js
    assert "No artwork yet" in art_js
    assert "useDefaultStyle" in art_js
    assert "includeTitle" in art_js
    assert "art-canvas" in art_js
    assert "/art/compose" in art_js
    assert "/art/draft-prompt" in art_js
    assert "/api/settings/llm-models" in art_js

    # Single pulsating generation indicator (lower-left button only; no top badges)
    css = (static / "styles.css").read_text(encoding="utf-8")
    assert "art-live-badge" not in art_js
    assert "pill.className = 'art-status-pill hidden';" in art_js
    assert ".art-generate-btn.is-busy" in css
    assert "@keyframes art-gen-pulse" in css
    assert ".art-hist-item:hover" in css
    assert ".art-hist-peek" in css
    assert "showHistPeek" in art_js

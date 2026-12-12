"""Installing a LoRA: the file a trainer returns, put where the engine looks."""
import json
import struct
from pathlib import Path

import pytest

from app import loras


def fake_lora(path: Path, halves: str = "decoder") -> Path:
    """A safetensors file with a header, which is all the app reads."""
    names = []
    if halves in ("planner", "both"):
        names.append("text_encoders.0.weight")
    if halves in ("decoder", "both"):
        names.append("diffusion_model.0.weight")
    header = {name: {"dtype": "F16", "shape": [1], "data_offsets": [0, 2]} for name in names}
    blob = json.dumps(header).encode("utf-8")
    path.write_bytes(struct.pack("<Q", len(blob)) + blob + b"\x00\x00")
    return path


def test_install_puts_the_file_and_a_note_beside_it(tmp_path):
    source = fake_lora(tmp_path / "returned.safetensors", halves="both")
    root = tmp_path / "loras"
    root.mkdir()

    done = loras.install(source, "Alicia", "alicia", "Alicia", root=root)

    assert done["name"] == "alicia.safetensors"
    assert done["kind"] == "both"
    assert (root / "alicia.safetensors").exists()
    note = (root / "alicia.txt").read_text(encoding="utf-8").split("\n")
    assert note[0] == "Alicia"
    assert "Trigger: alicia" in note
    assert any("corpus Alicia" in line for line in note)
    assert done["kind"] == "both", "what it holds is reported to the picker, which states it"


def test_install_groups_it_with_the_other_corpora(tmp_path):
    root = tmp_path / "loras"
    root.mkdir()
    (root / "families.txt").write_text("chnsn = Chanson\n", encoding="utf-8")

    loras.install(fake_lora(tmp_path / "a.safetensors"), "Alicia", "alicia", "Alicia", root=root)

    text = (root / "families.txt").read_text(encoding="utf-8")
    assert f"alicia = {loras.CORPUS_FAMILY}" in text
    assert "chnsn = Chanson" in text, "what was there stays"


def test_two_corpora_that_share_a_first_word_are_not_mixed_up(tmp_path, monkeypatch):
    """The group is keyed on the whole file name. Keyed on the word in front of it,
    jane_doe_lora would claim jane_smith_lora and anything else starting jane."""
    root = tmp_path / "loras"
    root.mkdir()
    monkeypatch.setattr(loras, "folder", lambda: root)
    loras.install(fake_lora(tmp_path / "a.safetensors"), "Jane Doe", "janedoe", "Jane Doe", root=root)
    fake_lora(root / "jane_other.safetensors")

    entries = {entry["name"]: entry for entry in loras.catalogue(["jane_doe.safetensors", "jane_other.safetensors"])}
    assert entries["jane_doe.safetensors"]["family"] == loras.CORPUS_FAMILY
    assert entries["jane_doe.safetensors"]["title"] == "Jane Doe"
    assert "family" not in entries["jane_other.safetensors"]


def test_install_refuses_a_file_that_is_not_a_lora(tmp_path):
    root = tmp_path / "loras"
    root.mkdir()
    junk = tmp_path / "not-a-lora.safetensors"
    junk.write_bytes(b"this is not a safetensors file")

    with pytest.raises(ValueError):
        loras.install(junk, "Nope", "", "Nope", root=root)
    assert list(root.iterdir()) == [], "nothing is written when the file is wrong"


def test_install_will_not_overwrite_one_already_there(tmp_path):
    root = tmp_path / "loras"
    root.mkdir()
    source = fake_lora(tmp_path / "a.safetensors")

    loras.install(source, "Alicia", "alicia", "Alicia", root=root)
    with pytest.raises(ValueError, match="already"):
        loras.install(source, "Alicia", "alicia", "Alicia", root=root)


def test_install_says_so_when_there_is_no_model_folder():
    with pytest.raises(ValueError, match="model folder"):
        loras.install(Path("whatever.safetensors"), "Alicia", "", "Alicia", root=None)


# ------------------------------------------------------------- sharing a LoRA

STYLES = [{"title": "Jet", "prompt": "pop, synth, male vocal, key of A major", "tempo": 136},
          {"title": "My Love", "prompt": "soul, piano | drums, male vocal", "tempo": None}]


def test_learned_styles_travel_in_the_note_and_come_back_as_chips(tmp_path):
    lora = fake_lora(tmp_path / "jane_doe_lora.safetensors", "both")
    (tmp_path / "jane_doe_lora.txt").write_text(
        "Jane Doe\nTrigger: janedoe\n\nWorks up to 0.70.\nStyle: Old | stale | 99\n", encoding="utf-8")

    text = loras.note_with_styles(lora, STYLES)
    assert "Style: Old" not in text, "styles already in the note are replaced, not repeated"
    (tmp_path / "jane_doe_lora.txt").write_text(text, encoding="utf-8")
    note = loras.note_for(lora)

    assert note["title"] == "Jane Doe" and note["trigger"] == "janedoe"
    assert "Style:" not in note["note"], "the lines are chips, not prose under the picker"
    assert [s["title"] for s in note["styles"]] == ["Jet", "My Love"]
    assert note["styles"][0]["prompt"] == "pop, synth, male vocal, key of A major" and note["styles"][0]["tempo"] == 136
    assert note["styles"][1]["tempo"] is None and "|" not in note["styles"][1]["prompt"]


def test_a_bundle_installs_on_another_machine_with_its_note(tmp_path):
    mine, theirs = tmp_path / "mine", tmp_path / "theirs"
    mine.mkdir(), theirs.mkdir()
    lora = fake_lora(mine / "jane_doe_lora.safetensors", "both")
    (mine / "jane_doe_lora.txt").write_text("Jane Doe\nTrigger: janedoe\n", encoding="utf-8")
    zipped = loras.bundle(lora, STYLES, tmp_path / "shared.zip")

    done = loras.install_shared(zipped, "shared.zip", root=theirs)

    assert done == {"name": "jane_doe_lora.safetensors", "kind": "both", "styles": 2}
    assert (theirs / "jane_doe_lora.safetensors").read_bytes() == lora.read_bytes()
    assert loras.note_for(theirs / "jane_doe_lora.safetensors")["trigger"] == "janedoe"
    assert loras.families(theirs)["jane_doe_lora"] == loras.INSTALLED_FAMILY
    assert zipped.exists(), "the upload is the caller's to remove"


def test_a_bare_safetensors_file_installs_too(tmp_path):
    root = tmp_path / "loras"
    root.mkdir()
    done = loras.install_shared(fake_lora(tmp_path / "upload.tmp"), "someones_lora.safetensors", root=root)
    assert done["name"] == "someones_lora.safetensors" and done["styles"] == 0
    assert (root / "someones_lora.txt").read_text(encoding="utf-8").strip() == "someones_lora"


def test_a_shared_lora_does_not_replace_one_already_there(tmp_path):
    root = tmp_path / "loras"
    root.mkdir()
    fake_lora(root / "taken.safetensors")
    with pytest.raises(ValueError):
        loras.install_shared(fake_lora(tmp_path / "upload.tmp"), "taken.safetensors", root=root)


def test_a_zip_without_a_lora_is_refused(tmp_path):
    import zipfile
    junk = tmp_path / "junk.zip"
    with zipfile.ZipFile(junk, "w") as archive:
        archive.writestr("notes.txt", "hello")
    with pytest.raises(ValueError):
        loras.install_shared(junk, "junk.zip", root=tmp_path)


def test_download_and_install_through_the_app(client, tmp_path, monkeypatch):
    import io
    import zipfile
    root = tmp_path / "loras"
    root.mkdir()
    monkeypatch.setattr(loras, "folder", lambda: root)
    fake_lora(root / "shared_lora.safetensors", "both")
    (root / "shared_lora.txt").write_text("Shared\nTrigger: sharedword\n", encoding="utf-8")

    got = client.get("/api/loras/shared_lora.safetensors/download")
    assert got.status_code == 200
    assert sorted(zipfile.ZipFile(io.BytesIO(got.content)).namelist()) == ["shared_lora.safetensors", "shared_lora.txt"]
    assert client.get("/api/loras/..%2Fsecret.safetensors/download").status_code == 404

    (root / "shared_lora.safetensors").rename(root / "moved.bin")
    (root / "shared_lora.txt").unlink()
    put = client.post("/api/loras/install", files={"file": ("shared_lora.zip", got.content, "application/zip")})
    assert put.status_code == 200 and put.json()["name"] == "shared_lora.safetensors"
    assert loras.note_for(root / "shared_lora.safetensors")["trigger"] == "sharedword"


def test_deleting_a_lora_takes_its_note_log_and_group_line_with_it(tmp_path):
    root = tmp_path / "loras"
    root.mkdir()
    fake_lora(root / "jane_test.safetensors")
    (root / "jane_test.txt").write_text("Jane Doe\n", encoding="utf-8")
    (root / "jane_test_log.json").write_text("[]", encoding="utf-8")
    fake_lora(root / "mltnt_roots.safetensors")
    (root / "families.txt").write_text("# groups\nmltnt = MLTNT\n\njane_test = Installed\n\nother_lora = Your corpora\n",
                                       encoding="utf-8")

    gone = loras.remove("jane_test.safetensors", root=root)

    assert sorted(p.name for p in root.iterdir()) == ["families.txt", "mltnt_roots.safetensors"]
    assert "its line in families.txt" in gone
    families = loras.families(root)
    assert "jane_test" not in families
    assert families["mltnt"] == "MLTNT", "a set's prefix line stays: other files share it"
    assert families["other_lora"] == "Your corpora"


def test_the_app_deletes_a_lora_and_forgets_it_on_the_corpus(client, tmp_path, monkeypatch):
    import time
    from app.db import execute, one
    root = tmp_path / "loras"
    root.mkdir()
    monkeypatch.setattr(loras, "folder", lambda: root)
    fake_lora(root / "alicia_lora.safetensors")
    execute("""INSERT INTO identities(id, name, trigger_word, description, voice, folder, consent, created_at, lora)
               VALUES('c1', 'Alicia', 'alicia', '', 'female', '/m', 1, ?, 'alicia_lora.safetensors')""", (time.time(),))

    assert client.delete("/api/loras/alicia_lora.safetensors").status_code == 200
    assert not (root / "alicia_lora.safetensors").exists()
    assert one("SELECT lora FROM identities WHERE id = 'c1'")["lora"] is None
    assert client.delete("/api/loras/alicia_lora.safetensors").status_code == 404
    assert client.delete("/api/loras/..%2Fsecret.safetensors").status_code == 404


# ------------------------------------------------------ a LoRA's own strengths

def test_strengths_are_written_under_the_trigger_and_read_back(tmp_path):
    lora = fake_lora(tmp_path / "june_lora.safetensors", "both")
    (tmp_path / "june_lora.txt").write_text("june\nTrigger: june\n\nTrained from the corpus june.\n", encoding="utf-8")

    loras.set_strengths(lora, 0.8, 0.6)
    lines = (tmp_path / "june_lora.txt").read_text(encoding="utf-8").split("\n")
    assert lines[:3] == ["june", "Trigger: june", "Strengths: Planner 0.80, Sound 0.60"]
    note = loras.note_for(lora)
    assert note["strengths"] == {"planner": 0.8, "sound": 0.6}
    assert "Strengths" not in note["note"], "a setting, not prose under the picker"

    loras.set_strengths(lora, 0.7, 0.5)
    assert (tmp_path / "june_lora.txt").read_text(encoding="utf-8").count("Strengths:") == 1, "replaced, not added"
    loras.set_strengths(lora, None, None)
    assert "strengths" not in loras.note_for(lora), "both empty clears them"


def test_a_lora_without_a_note_gets_one_for_its_strengths(tmp_path):
    lora = fake_lora(tmp_path / "bare.safetensors")
    loras.set_strengths(lora, 1.0, 0.5)
    assert (tmp_path / "bare.txt").read_text(encoding="utf-8").split("\n")[:2] == ["bare", "Strengths: Planner 1.00, Sound 0.50"]


def test_strengths_travel_in_a_download(tmp_path):
    import zipfile
    lora = fake_lora(tmp_path / "june_lora.safetensors", "both")
    (tmp_path / "june_lora.txt").write_text("june\nTrigger: june\n", encoding="utf-8")
    loras.set_strengths(lora, 0.8, 0.6)
    note = zipfile.ZipFile(loras.bundle(lora, [], tmp_path / "out.zip")).read("june_lora.txt").decode()
    assert "Strengths: Planner 0.80, Sound 0.60" in note


def test_the_app_saves_a_loras_strengths(client, tmp_path, monkeypatch):
    root = tmp_path / "loras"
    root.mkdir()
    monkeypatch.setattr(loras, "folder", lambda: root)
    fake_lora(root / "june_lora.safetensors", "both")
    saved = client.put("/api/loras/june_lora.safetensors/strengths", json={"planner": 0.8, "sound": 0.6})
    assert saved.status_code == 200 and saved.json()["strengths"] == {"planner": 0.8, "sound": 0.6}
    assert client.put("/api/loras/june_lora.safetensors/strengths", json={"planner": 0.8}).status_code == 400
    assert client.put("/api/loras/june_lora.safetensors/strengths", json={"planner": 9, "sound": 0.6}).status_code == 422
    assert client.put("/api/loras/nope.safetensors/strengths", json={"planner": 0.8, "sound": 0.6}).status_code == 404


# ----------------------------------------- upstream YuE2 LoRA conversion & rejection

def _write_raw_safetensors(path: Path, arrays: dict[str, "np.ndarray"]) -> Path:
    import numpy as np
    header = {}
    offset = 0
    chunks = []
    for name, arr in arrays.items():
        f32 = np.ascontiguousarray(arr, dtype="<f4")
        raw = f32.tobytes()
        header[name] = {"dtype": "F32", "shape": list(f32.shape), "data_offsets": [offset, offset + len(raw)]}
        chunks.append(raw)
        offset += len(raw)
    hbytes = json.dumps(header, separators=(",", ":")).encode("utf-8")
    with path.open("wb") as handle:
        handle.write(struct.pack("<Q", len(hbytes)))
        handle.write(hbytes)
        for chunk in chunks:
            handle.write(chunk)
    return path


def test_upstream_yue2_decoder_lora_is_converted_losslessly_on_install(tmp_path):
    import numpy as np
    rng = np.random.default_rng(7)
    r = 4
    ag, bg = rng.standard_normal((r, 2048)).astype(np.float32) * 0.05, rng.standard_normal((6144, r)).astype(np.float32) * 0.05
    au, bu = rng.standard_normal((r, 2048)).astype(np.float32) * 0.05, rng.standard_normal((6144, r)).astype(np.float32) * 0.05
    aq, bq = rng.standard_normal((r, 2048)).astype(np.float32) * 0.05, rng.standard_normal((2048, r)).astype(np.float32) * 0.05
    ak, bk = rng.standard_normal((r, 2048)).astype(np.float32) * 0.05, rng.standard_normal((1024, r)).astype(np.float32) * 0.05
    av, bv = rng.standard_normal((r, 2048)).astype(np.float32) * 0.05, rng.standard_normal((1024, r)).astype(np.float32) * 0.05
    ad, bd = rng.standard_normal((r, 6144)).astype(np.float32) * 0.05, rng.standard_normal((2048, r)).astype(np.float32) * 0.05
    ao, bo = rng.standard_normal((r, 2048)).astype(np.float32) * 0.05, rng.standard_normal((2048, r)).astype(np.float32) * 0.05
    al, bl = rng.standard_normal((r, 2048)).astype(np.float32) * 0.05, rng.standard_normal((64, r)).astype(np.float32) * 0.05
    src = _write_raw_safetensors(tmp_path / "upstream_dec.safetensors", {
        "llm2vae.lora_A": al, "llm2vae.lora_B": bl,
        "model.layers.0.nar_mlp.gate_proj.lora_A": ag, "model.layers.0.nar_mlp.gate_proj.lora_B": bg,
        "model.layers.0.nar_mlp.up_proj.lora_A": au, "model.layers.0.nar_mlp.up_proj.lora_B": bu,
        "model.layers.0.nar_mlp.down_proj.lora_A": ad, "model.layers.0.nar_mlp.down_proj.lora_B": bd,
        "model.layers.0.nar_self_attn.q_proj.lora_A": aq, "model.layers.0.nar_self_attn.q_proj.lora_B": bq,
        "model.layers.0.nar_self_attn.k_proj.lora_A": ak, "model.layers.0.nar_self_attn.k_proj.lora_B": bk,
        "model.layers.0.nar_self_attn.v_proj.lora_A": av, "model.layers.0.nar_self_attn.v_proj.lora_B": bv,
        "model.layers.0.nar_self_attn.o_proj.lora_A": ao, "model.layers.0.nar_self_attn.o_proj.lora_B": bo,
    })
    root = tmp_path / "loras"
    root.mkdir()

    done = loras.install_shared(src, "synth_style.safetensors", root=root)
    assert done == {"name": "synth_style.safetensors", "kind": "decoder", "styles": 0, "converted": True}

    out_path = root / "synth_style.safetensors"
    dh, d0 = loras._read_header(out_path)
    assert loras.kind_of(loras.names_in(out_path)) == "decoder"
    assert loras.usable(loras.describe("synth_style.safetensors", root))
    assert dh["__metadata__"]["yeufonic_converted"] == "upstream_yue2"

    x = rng.standard_normal(2048).astype(np.float32)
    with out_path.open("rb") as fh:
        a_gu = loras._read_f32_tensor(fh, d0, dh["diffusion_model.model.layers.0.mlp.gate_up_proj.lora_down.weight"])
        b_gu = loras._read_f32_tensor(fh, d0, dh["diffusion_model.model.layers.0.mlp.gate_up_proj.lora_up.weight"])
        a_qkv = loras._read_f32_tensor(fh, d0, dh["diffusion_model.model.layers.0.self_attn.qkv_proj.lora_down.weight"])
        b_qkv = loras._read_f32_tensor(fh, d0, dh["diffusion_model.model.layers.0.self_attn.qkv_proj.lora_up.weight"])
    want_gu = np.concatenate([bg @ (ag @ x), bu @ (au @ x)])
    got_gu = b_gu @ (a_gu @ x)
    assert np.linalg.norm(want_gu - got_gu) / np.linalg.norm(want_gu) < 0.01
    want_qkv = np.concatenate([bq @ (aq @ x), bk @ (ak @ x), bv @ (av @ x)])
    got_qkv = b_qkv @ (a_qkv @ x)
    assert np.linalg.norm(want_qkv - got_qkv) / np.linalg.norm(want_qkv) < 0.01


def test_unusable_safetensors_lora_is_rejected_with_clear_error(client, tmp_path, monkeypatch):
    import numpy as np
    root = tmp_path / "loras"
    root.mkdir()
    monkeypatch.setattr(loras, "folder", lambda: root)
    # Non-YuE2 (e.g. image/diffusion) LoRA keys:
    wrong_keys = _write_raw_safetensors(tmp_path / "flux_style.safetensors", {
        "lora_unet_down_blocks_0.lora_down.weight": np.zeros((4, 64), dtype=np.float32),
        "lora_unet_down_blocks_0.lora_up.weight": np.zeros((64, 4), dtype=np.float32),
    })
    # Wrong-dimension LLM LoRA (not YuE2's hidden=2048):
    wrong_shape = _write_raw_safetensors(tmp_path / "llama8b.safetensors", {
        "model.layers.0.self_attn.q_proj.lora_A": np.zeros((4, 4096), dtype=np.float32),
        "model.layers.0.self_attn.q_proj.lora_B": np.zeros((4096, 4), dtype=np.float32),
    })

    for bad in (wrong_keys, wrong_shape):
        with pytest.raises(ValueError, match="not a YuE2 LoRA"):
            loras.install_shared(bad, bad.name, root=root)
        with pytest.raises(ValueError, match="not a YuE2 LoRA"):
            loras.install(bad, "Bad", "", "Bad", root=root)
    assert list(root.iterdir()) == [], "rejected LoRAs leave nothing in models/loras"

    resp = client.post("/api/loras/install", files={"file": ("flux_style.safetensors", wrong_keys.read_bytes(), "application/octet-stream")})
    assert resp.status_code == 400 and "not a YuE2 LoRA" in resp.json()["detail"]


# ----------------------------------------- split audio.cpp LoRAs (layers.N.* & AR+NAR)

def _audiocpp_half_arrays(rng, prefix: str, r: int = 4) -> tuple[dict[str, "np.ndarray"], dict[str, "np.ndarray"]]:
    """Build synthetic audio.cpp layer-0 tensors (``layers.0.<prefix>...``) and return (arrays, parts)."""
    import numpy as np
    parts = {
        "ag": rng.standard_normal((r, 2048)).astype(np.float32) * 0.05,
        "bg": rng.standard_normal((6144, r)).astype(np.float32) * 0.05,
        "au": rng.standard_normal((r, 2048)).astype(np.float32) * 0.05,
        "bu": rng.standard_normal((6144, r)).astype(np.float32) * 0.05,
        "ad": rng.standard_normal((r, 6144)).astype(np.float32) * 0.05,
        "bd": rng.standard_normal((2048, r)).astype(np.float32) * 0.05,
        "aq": rng.standard_normal((r, 2048)).astype(np.float32) * 0.05,
        "bq": rng.standard_normal((2048, r)).astype(np.float32) * 0.05,
        "ak": rng.standard_normal((r, 2048)).astype(np.float32) * 0.05,
        "bk": rng.standard_normal((1024, r)).astype(np.float32) * 0.05,
        "av": rng.standard_normal((r, 2048)).astype(np.float32) * 0.05,
        "bv": rng.standard_normal((1024, r)).astype(np.float32) * 0.05,
        "ao": rng.standard_normal((r, 2048)).astype(np.float32) * 0.05,
        "bo": rng.standard_normal((2048, r)).astype(np.float32) * 0.05,
    }
    arrays = {
        f"layers.0.{prefix}mlp.gate_proj.lora_A": parts["ag"],
        f"layers.0.{prefix}mlp.gate_proj.lora_B": parts["bg"],
        f"layers.0.{prefix}mlp.up_proj.lora_A": parts["au"],
        f"layers.0.{prefix}mlp.up_proj.lora_B": parts["bu"],
        f"layers.0.{prefix}mlp.down_proj.lora_A": parts["ad"],
        f"layers.0.{prefix}mlp.down_proj.lora_B": parts["bd"],
        f"layers.0.{prefix}self_attn.q_proj.lora_A": parts["aq"],
        f"layers.0.{prefix}self_attn.q_proj.lora_B": parts["bq"],
        f"layers.0.{prefix}self_attn.k_proj.lora_A": parts["ak"],
        f"layers.0.{prefix}self_attn.k_proj.lora_B": parts["bk"],
        f"layers.0.{prefix}self_attn.v_proj.lora_A": parts["av"],
        f"layers.0.{prefix}self_attn.v_proj.lora_B": parts["bv"],
        f"layers.0.{prefix}self_attn.o_proj.lora_A": parts["ao"],
        f"layers.0.{prefix}self_attn.o_proj.lora_B": parts["bo"],
    }
    return arrays, parts


def _assert_fused_half_matches(out_path: Path, comfy_prefix: str, parts: dict, rng, alpha_scale: float = 1.0) -> None:
    import numpy as np
    dh, d0 = loras._read_header(out_path)
    x = rng.standard_normal(2048).astype(np.float32)
    with out_path.open("rb") as fh:
        a_gu = loras._read_f32_tensor(fh, d0, dh[f"{comfy_prefix}.model.layers.0.mlp.gate_up_proj.lora_down.weight"])
        b_gu = loras._read_f32_tensor(fh, d0, dh[f"{comfy_prefix}.model.layers.0.mlp.gate_up_proj.lora_up.weight"])
        a_qkv = loras._read_f32_tensor(fh, d0, dh[f"{comfy_prefix}.model.layers.0.self_attn.qkv_proj.lora_down.weight"])
        b_qkv = loras._read_f32_tensor(fh, d0, dh[f"{comfy_prefix}.model.layers.0.self_attn.qkv_proj.lora_up.weight"])
    want_gu = alpha_scale * np.concatenate([parts["bg"] @ (parts["ag"] @ x), parts["bu"] @ (parts["au"] @ x)])
    got_gu = b_gu @ (a_gu @ x)
    assert np.linalg.norm(want_gu - got_gu) / np.linalg.norm(want_gu) < 0.01
    want_qkv = alpha_scale * np.concatenate([
        parts["bq"] @ (parts["aq"] @ x), parts["bk"] @ (parts["ak"] @ x), parts["bv"] @ (parts["av"] @ x),
    ])
    got_qkv = b_qkv @ (a_qkv @ x)
    assert np.linalg.norm(want_qkv - got_qkv) / np.linalg.norm(want_qkv) < 0.01


def test_audiocpp_single_ar_and_nar_files_convert_individually(tmp_path):
    import numpy as np
    rng = np.random.default_rng(11)
    ar_arrays, ar_parts = _audiocpp_half_arrays(rng, "")
    nar_arrays, nar_parts = _audiocpp_half_arrays(rng, "nar_")
    ar_src = _write_raw_safetensors(tmp_path / "solo-ar.safetensors", ar_arrays)
    nar_src = _write_raw_safetensors(tmp_path / "solo-nar.safetensors", nar_arrays)

    root_ar = tmp_path / "root_ar"
    root_nar = tmp_path / "root_nar"
    root_ar.mkdir()
    root_nar.mkdir()

    done_ar = loras.install_shared(ar_src, "solo-ar.safetensors", root=root_ar)
    assert done_ar == {"name": "solo-ar.safetensors", "kind": "planner", "styles": 0, "converted": True, "split_half": True}
    assert loras.kind_of(loras.names_in(root_ar / "solo-ar.safetensors")) == "planner"
    _assert_fused_half_matches(root_ar / "solo-ar.safetensors", "text_encoders", ar_parts, rng)

    done_nar = loras.install_shared(nar_src, "solo-nar.safetensors", root=root_nar)
    assert done_nar == {"name": "solo-nar.safetensors", "kind": "decoder", "styles": 0, "converted": True, "split_half": True}
    assert loras.kind_of(loras.names_in(root_nar / "solo-nar.safetensors")) == "decoder"
    _assert_fused_half_matches(root_nar / "solo-nar.safetensors", "diffusion_model", nar_parts, rng)


def test_split_audiocpp_pair_merges_via_multifile_api(client, tmp_path, monkeypatch):
    import numpy as np
    root = tmp_path / "loras"
    root.mkdir()
    monkeypatch.setattr(loras, "folder", lambda: root)
    rng = np.random.default_rng(19)
    ar_arrays, ar_parts = _audiocpp_half_arrays(rng, "")
    nar_arrays, nar_parts = _audiocpp_half_arrays(rng, "nar_")
    ar_src = _write_raw_safetensors(tmp_path / "arabmaqamrock-v3-ar.safetensors", ar_arrays)
    nar_src = _write_raw_safetensors(tmp_path / "arabmaqamrock-v3-nar.safetensors", nar_arrays)

    resp = client.post(
        "/api/loras/install",
        files=[
            ("file", ("arabmaqamrock-v3-ar.safetensors", ar_src.read_bytes(), "application/octet-stream")),
            ("file", ("arabmaqamrock-v3-nar.safetensors", nar_src.read_bytes(), "application/octet-stream")),
        ],
    )
    assert resp.status_code == 200, resp.text
    assert resp.json() == {
        "name": "arabmaqamrock-v3.safetensors",
        "kind": "both",
        "styles": 0,
        "merged": True,
        "converted": True,
    }
    merged_path = root / "arabmaqamrock-v3.safetensors"
    assert merged_path.is_file()
    assert loras.kind_of(loras.names_in(merged_path)) == "both"
    assert loras.usable(loras.describe("arabmaqamrock-v3.safetensors", root))
    assert loras.families(root)["arabmaqamrock-v3"] == loras.INSTALLED_FAMILY
    _assert_fused_half_matches(merged_path, "text_encoders", ar_parts, rng)
    _assert_fused_half_matches(merged_path, "diffusion_model", nar_parts, rng)


def test_split_audiocpp_zip_merges_with_adapter_config_alpha_and_note(tmp_path):
    import zipfile
    import numpy as np
    root = tmp_path / "loras"
    root.mkdir()
    rng = np.random.default_rng(23)
    ar_arrays, ar_parts = _audiocpp_half_arrays(rng, "", r=4)
    nar_arrays, nar_parts = _audiocpp_half_arrays(rng, "nar_", r=4)
    ar_src = _write_raw_safetensors(tmp_path / "v3instr_a0.1_ar.safetensors", ar_arrays)
    nar_src = _write_raw_safetensors(tmp_path / "v3instr_a0.1_nar.safetensors", nar_arrays)

    zpath = tmp_path / "bundle.zip"
    with zipfile.ZipFile(zpath, "w") as zf:
        zf.write(ar_src, "nested/v3instr_a0.1_ar.safetensors")
        zf.write(nar_src, "nested/v3instr_a0.1_nar.safetensors")
        zf.writestr("adapter_config.json", json.dumps({"r": 4, "lora_alpha": 8}))
        zf.writestr("v3instr_a0.1.txt", "Arabic Blend\nTrigger: arabmaqamrock\n\nBlended LoRA.\n")

    done = loras.install_shared(zpath, "bundle.zip", root=root)
    assert done == {"name": "v3instr_a0.1.safetensors", "kind": "both", "styles": 0, "merged": True, "converted": True}
    merged_path = root / "v3instr_a0.1.safetensors"
    note = loras.note_for(merged_path)
    assert note["title"] == "Arabic Blend" and note["trigger"] == "arabmaqamrock"
    _assert_fused_half_matches(merged_path, "text_encoders", ar_parts, rng, alpha_scale=2.0)
    _assert_fused_half_matches(merged_path, "diffusion_model", nar_parts, rng, alpha_scale=2.0)


def test_sequential_split_uploads_merge_in_either_order_and_clean_up_sibling(tmp_path):
    import numpy as np
    root = tmp_path / "loras"
    root.mkdir()
    rng = np.random.default_rng(31)

    # AR first, then NAR:
    ar_arrays, ar_parts = _audiocpp_half_arrays(rng, "")
    nar_arrays, nar_parts = _audiocpp_half_arrays(rng, "nar_")
    first = loras.install_shared(_write_raw_safetensors(tmp_path / "foo-ar.safetensors", ar_arrays), "foo-ar.safetensors", root=root)
    assert first["split_half"] is True and first["kind"] == "planner"
    second = loras.install_shared(_write_raw_safetensors(tmp_path / "foo-nar.safetensors", nar_arrays), "foo-nar.safetensors", root=root)
    assert second == {"name": "foo.safetensors", "kind": "both", "styles": 0, "merged": True, "merged_with": "foo-ar.safetensors", "converted": True}
    assert (root / "foo.safetensors").is_file()
    assert not (root / "foo-ar.safetensors").exists()
    assert not (root / "foo-ar.txt").exists()
    assert "foo-ar" not in loras.families(root)
    assert loras.families(root)["foo"] == loras.INSTALLED_FAMILY
    _assert_fused_half_matches(root / "foo.safetensors", "text_encoders", ar_parts, rng)
    _assert_fused_half_matches(root / "foo.safetensors", "diffusion_model", nar_parts, rng)

    # NAR first, then AR (preserving a custom note written on the sibling):
    bar_nar = _write_raw_safetensors(tmp_path / "bar-nar.safetensors", nar_arrays)
    bar_ar = _write_raw_safetensors(tmp_path / "bar-ar.safetensors", ar_arrays)
    loras.install_shared(bar_nar, "bar-nar.safetensors", root=root)
    (root / "bar-nar.txt").write_text("Bar Style\nTrigger: barword\n", encoding="utf-8")
    merged = loras.install_shared(bar_ar, "bar-ar.safetensors", root=root)
    assert merged["name"] == "bar.safetensors" and merged["merged"] is True and merged["merged_with"] == "bar-nar.safetensors"
    assert not (root / "bar-nar.safetensors").exists()
    assert loras.note_for(root / "bar.safetensors")["trigger"] == "barword"


def test_corpus_install_merges_split_audiocpp_pair(client, tmp_path, monkeypatch):
    import time
    import numpy as np
    from app.db import execute, one
    root = tmp_path / "loras"
    root.mkdir()
    monkeypatch.setattr(loras, "folder", lambda: root)
    execute(
        "INSERT INTO identities(id, name, trigger_word, description, voice, folder, consent, created_at) "
        "VALUES('c_split', 'Hijaz', 'hijaz', '', 'female', '/m', 1, ?)",
        (time.time(),),
    )
    rng = np.random.default_rng(41)
    ar_arrays, _ = _audiocpp_half_arrays(rng, "")
    nar_arrays, _ = _audiocpp_half_arrays(rng, "nar_")
    ar_src = _write_raw_safetensors(tmp_path / "hijaz-ar.safetensors", ar_arrays)
    nar_src = _write_raw_safetensors(tmp_path / "hijaz-nar.safetensors", nar_arrays)

    resp = client.post(
        "/api/identities/c_split/lora",
        files=[
            ("file", ("hijaz-ar.safetensors", ar_src.read_bytes(), "application/octet-stream")),
            ("file", ("hijaz-nar.safetensors", nar_src.read_bytes(), "application/octet-stream")),
        ],
    )
    assert resp.status_code == 200, resp.text
    data = resp.json()
    assert data["name"] == "hijaz.safetensors" and data["kind"] == "both"
    assert data["merged"] is True and data["converted"] is True
    assert one("SELECT lora FROM identities WHERE id = 'c_split'")["lora"] == "hijaz.safetensors"


def test_split_lora_merge_error_cases_leave_folder_clean(client, tmp_path, monkeypatch):
    import zipfile
    import numpy as np
    root = tmp_path / "loras"
    root.mkdir()
    monkeypatch.setattr(loras, "folder", lambda: root)
    rng = np.random.default_rng(53)
    ar_arrays, _ = _audiocpp_half_arrays(rng, "")
    nar_arrays, _ = _audiocpp_half_arrays(rng, "nar_")
    ar_a = _write_raw_safetensors(tmp_path / "a-ar.safetensors", ar_arrays).read_bytes()
    ar_b = _write_raw_safetensors(tmp_path / "b-ar.safetensors", ar_arrays).read_bytes()
    nar_a = _write_raw_safetensors(tmp_path / "a-nar.safetensors", nar_arrays).read_bytes()
    nar_b = _write_raw_safetensors(tmp_path / "b-nar.safetensors", nar_arrays).read_bytes()
    full_a = fake_lora(tmp_path / "full_a.safetensors", "both").read_bytes()
    full_b = fake_lora(tmp_path / "full_b.safetensors", "both").read_bytes()
    z_a = tmp_path / "one.zip"
    with zipfile.ZipFile(z_a, "w") as zf:
        zf.writestr("notes.txt", "hello")
    wrong_dim = _write_raw_safetensors(tmp_path / "llama.safetensors", {
        "layers.0.self_attn.q_proj.lora_A": np.zeros((4, 4096), dtype=np.float32),
        "layers.0.self_attn.q_proj.lora_B": np.zeros((4096, 4), dtype=np.float32),
    }).read_bytes()

    bad_uploads = [
        [("file", ("a-ar.safetensors", ar_a, "application/octet-stream")), ("file", ("b-ar.safetensors", ar_b, "application/octet-stream"))],
        [("file", ("a-nar.safetensors", nar_a, "application/octet-stream")), ("file", ("b-nar.safetensors", nar_b, "application/octet-stream"))],
        [("file", ("full_a.safetensors", full_a, "application/octet-stream")), ("file", ("full_b.safetensors", full_b, "application/octet-stream"))],
        [("file", ("1.safetensors", ar_a, "application/octet-stream")), ("file", ("2.safetensors", nar_a, "application/octet-stream")), ("file", ("3.safetensors", full_a, "application/octet-stream"))],
        [("file", ("one.zip", z_a.read_bytes(), "application/zip")), ("file", ("a-nar.safetensors", nar_a, "application/octet-stream"))],
        [("file", ("llama.safetensors", wrong_dim, "application/octet-stream"))],
    ]
    for files in bad_uploads:
        resp = client.post("/api/loras/install", files=files)
        assert resp.status_code == 400, (files[0][1][0], resp.status_code, resp.text)
    assert list(root.iterdir()) == [], "failed uploads leave nothing in models/loras"

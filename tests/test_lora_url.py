"""Offline tests for URL-based LoRA discovery, SSRF protection, and auto-merge installation."""
import asyncio
import io
import json
import socket
import struct
import time
import zipfile
from pathlib import Path

import httpx
import numpy as np
import pytest

from app import lora_url, loras


def _safetensors_bytes(arrays: dict[str, "np.ndarray"], metadata: dict | None = None) -> bytes:
    header: dict = {}
    if metadata:
        header["__metadata__"] = {str(k): str(v) for k, v in metadata.items()}
    offset = 0
    chunks = []
    for name, arr in arrays.items():
        f32 = np.ascontiguousarray(arr, dtype="<f4")
        raw = f32.tobytes()
        header[name] = {"dtype": "F32", "shape": list(f32.shape), "data_offsets": [offset, offset + len(raw)]}
        chunks.append(raw)
        offset += len(raw)
    hbytes = json.dumps(header, separators=(",", ":")).encode("utf-8")
    return struct.pack("<Q", len(hbytes)) + hbytes + b"".join(chunks)


def _audiocpp_half_bytes(rng, prefix: str, r: int = 2, meta: dict | None = None) -> tuple[bytes, dict]:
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
    return _safetensors_bytes(arrays, metadata=meta), parts


def _mock_public_dns(monkeypatch):
    def fake_getaddrinfo(host, port, type=0, **kwargs):
        return [(socket.AF_INET, socket.SOCK_STREAM, 6, "", ("93.184.216.34", int(port or 443)))]
    monkeypatch.setattr(socket, "getaddrinfo", fake_getaddrinfo)


# --------------------------------------------------------- URL parsing & SSRF

def test_parse_source_url_variants():
    assert lora_url.parse_source_url("akbargherbal/arabmaqamrock-yue2-lora") == {
        "kind": "hf_repo",
        "repo": "akbargherbal/arabmaqamrock-yue2-lora",
        "revision": "main",
        "subpath": "",
    }
    assert lora_url.parse_source_url("https://huggingface.co/akbargherbal/arabmaqamrock-yue2-lora") == {
        "kind": "hf_repo",
        "repo": "akbargherbal/arabmaqamrock-yue2-lora",
        "revision": "main",
        "subpath": "",
    }
    assert lora_url.parse_source_url("https://huggingface.co/akbargherbal/arabmaqamrock-blend-yue2-lora/tree/main/a0.1") == {
        "kind": "hf_repo",
        "repo": "akbargherbal/arabmaqamrock-blend-yue2-lora",
        "revision": "main",
        "subpath": "a0.1",
    }
    assert lora_url.parse_source_url("https://hf.co/akbargherbal/arabmaqamrock-yue2-lora/blob/main/arabmaqamrock-v3-ar.safetensors") == {
        "kind": "hf_file",
        "repo": "akbargherbal/arabmaqamrock-yue2-lora",
        "revision": "main",
        "file_path": "arabmaqamrock-v3-ar.safetensors",
    }
    assert lora_url.parse_source_url("https://huggingface.co/akbargherbal/arabmaqamrock-yue2-lora/resolve/dev/sub/x.zip?download=true") == {
        "kind": "hf_file",
        "repo": "akbargherbal/arabmaqamrock-yue2-lora",
        "revision": "dev",
        "file_path": "sub/x.zip",
    }
    assert lora_url.parse_source_url("https://media.yeufonic.com/samples/issue-95/arabic_instrumental.zip") == {
        "kind": "direct",
        "url": "https://media.yeufonic.com/samples/issue-95/arabic_instrumental.zip",
        "filename": "arabic_instrumental.zip",
    }

    for bad in (
        "",
        "ftp://example.com/lora.safetensors",
        "file:///etc/passwd",
        "https://example.com/page.html",
        "https://huggingface.co/datasets/someone/audio",
        "datasets/someone",
        "https://huggingface.co/akbargherbal/arabmaqamrock-yue2-lora/blob/main/README.md",
    ):
        with pytest.raises(ValueError):
            lora_url.parse_source_url(bad)


def test_validate_public_url_blocks_private_and_local_addresses(monkeypatch):
    for bad_ip in ("127.0.0.1", "10.0.0.5", "192.168.1.20", "172.16.0.1", "169.254.169.254", "::1", "fc00::1"):
        family = socket.AF_INET6 if ":" in bad_ip else socket.AF_INET
        monkeypatch.setattr(
            socket, "getaddrinfo",
            lambda host, port, type=0, _ip=bad_ip, _fam=family: [(_fam, socket.SOCK_STREAM, 6, "", (_ip, 80))],
        )
        with pytest.raises(ValueError, match="local or private"):
            lora_url.validate_public_url("https://internal.example/model.safetensors")

    with pytest.raises(ValueError):
        lora_url.validate_public_url("ftp://example.com/model.safetensors")

    # Redirects onto a private address must be blocked before fetching the redirect target:
    def dns_by_host(host, port, type=0):
        ip = "127.0.0.1" if host == "127.0.0.1" or host == "evil.local" else "93.184.216.34"
        return [(socket.AF_INET, socket.SOCK_STREAM, 6, "", (ip, int(port or 80)))]

    monkeypatch.setattr(socket, "getaddrinfo", dns_by_host)

    async def hit_redirect():
        def handler(request: httpx.Request) -> httpx.Response:
            if request.url.host == "public.example":
                return httpx.Response(302, headers={"location": "http://evil.local/secret.safetensors"})
            raise AssertionError("redirect to private host should never have been requested")

        async with httpx.AsyncClient(transport=httpx.MockTransport(handler), follow_redirects=False) as client:
            return await lora_url._send_following_public_redirects(client, "GET", "https://public.example/a.safetensors")

    with pytest.raises(ValueError, match="local or private"):
        asyncio.run(hit_redirect())


# --------------------------------------------------------- HF discovery & grouping

def test_discover_groups_split_pairs_subfolders_and_singles(tmp_path, monkeypatch):
    _mock_public_dns(monkeypatch)
    root = tmp_path / "loras"
    root.mkdir()
    (root / "blgr_rhodope.safetensors").write_bytes(b"installed")

    readme_single = (
        "---\nlicense: cc-by-nc-4.0\n---\n\n"
        "# ArabMaqamRock v3 — Arabic maqam rock **with vocals** (YuE2 LoRA)\n\n"
        "Prompt with the trigger **`arabmaqamrock`**.\n"
    )
    trees = {
        "akbargherbal/arabmaqamrock-yue2-lora": [
            {"type": "file", "path": "README.md", "size": len(readme_single)},
            {"type": "file", "path": "arabmaqamrock-v3-ar.safetensors", "size": 69771144},
            {"type": "file", "path": "arabmaqamrock-v3-nar.safetensors", "size": 69772712},
        ],
        "akbargherbal/arabmaqamrock-blend-yue2-lora": [
            {"type": "file", "path": "README.md", "size": 20},
            {"type": "file", "path": "a0.1/v3instr_a0.1_ar.safetensors", "size": 100},
            {"type": "file", "path": "a0.1/v3instr_a0.1_nar.safetensors", "size": 200},
            {"type": "file", "path": "a0.1/adapter_config.json", "size": 30},
            {"type": "file", "path": "a0.15/v3instr_a0.15_ar.safetensors", "size": 300},
            {"type": "file", "path": "a0.15/v3instr_a0.15_nar.safetensors", "size": 400},
        ],
        "becausereasons/yue2-blgr-bulgarian-voices": [
            {"type": "file", "path": "README.md", "size": 20},
            {"type": "file", "path": "blgr_kargyraa.safetensors", "size": 177},
            {"type": "file", "path": "blgr_rhodope.safetensors", "size": 177},
            {"type": "file", "path": "blgr_steppe.safetensors", "size": 177},
        ],
    }

    def handler(request: httpx.Request) -> httpx.Response:
        url = str(request.url)
        for repo, entries in trees.items():
            if f"/api/models/{repo}/tree/" in url:
                return httpx.Response(200, json=entries)
            if f"/{repo}/resolve/main/README.md" in url:
                text = readme_single if "arabmaqamrock-yue2-lora" in repo else "# Multi\n"
                return httpx.Response(200, text=text)
        if request.method == "HEAD" and url == "https://media.yeufonic.com/pack.zip":
            return httpx.Response(200, headers={"content-length": "12345"})
        return httpx.Response(404)

    async def run_checks():
        async with httpx.AsyncClient(transport=httpx.MockTransport(handler), follow_redirects=False) as client:
            d1 = await lora_url.discover("https://huggingface.co/akbargherbal/arabmaqamrock-yue2-lora/tree/main", root=root, client=client)
            assert d1["license"] == "cc-by-nc-4.0"
            assert len(d1["items"]) == 1
            it = d1["items"][0]
            assert it["kind"] == "pair" and it["name"] == "arabmaqamrock-v3.safetensors"
            assert it["total_bytes"] == 69771144 + 69772712
            assert it["trigger"] == "arabmaqamrock"
            assert "Trigger: arabmaqamrock" in it["note"]
            assert [f["name"] for f in it["files"]] == ["arabmaqamrock-v3-ar.safetensors", "arabmaqamrock-v3-nar.safetensors"]

            # Clicking a single -ar blob URL auto-discovers its -nar sibling in the same directory:
            d1_blob = await lora_url.discover(
                "https://huggingface.co/akbargherbal/arabmaqamrock-yue2-lora/blob/main/arabmaqamrock-v3-ar.safetensors",
                root=root, client=client,
            )
            assert len(d1_blob["items"]) == 1 and d1_blob["items"][0]["kind"] == "pair"

            # Multi-subfolder blend repo + subpath filter:
            d2 = await lora_url.discover("akbargherbal/arabmaqamrock-blend-yue2-lora", root=root, client=client)
            assert [(x["subpath"], x["name"], x["kind"]) for x in d2["items"]] == [
                ("a0.1", "v3instr_a0.1.safetensors", "pair"),
                ("a0.15", "v3instr_a0.15.safetensors", "pair"),
            ]
            assert d2["items"][0]["adapter_config_url"].endswith("/a0.1/adapter_config.json")
            assert "trigger" not in d2["items"][0]

            d2_sub = await lora_url.discover(
                "https://huggingface.co/akbargherbal/arabmaqamrock-blend-yue2-lora/tree/main/a0.1",
                root=root, client=client,
            )
            assert len(d2_sub["items"]) == 1 and d2_sub["items"][0]["name"] == "v3instr_a0.1.safetensors"

            # Multi-file standalone repo with one already installed:
            d3 = await lora_url.discover("https://huggingface.co/becausereasons/yue2-blgr-bulgarian-voices", root=root, client=client)
            assert [(x["name"], x["kind"], x["installed"]) for x in d3["items"]] == [
                ("blgr_kargyraa.safetensors", "single", False),
                ("blgr_rhodope.safetensors", "single", True),
                ("blgr_steppe.safetensors", "single", False),
            ]

            # Direct zip URL:
            d4 = await lora_url.discover("https://media.yeufonic.com/pack.zip", root=root, client=client)
            assert d4["items"][0]["kind"] == "zip" and d4["items"][0]["total_bytes"] == 12345

    asyncio.run(run_checks())


# --------------------------------------------------------- End-to-end API flow

def test_api_inspect_and_install_split_pair_and_direct_zip(client, tmp_path, monkeypatch):
    _mock_public_dns(monkeypatch)
    root = tmp_path / "loras"
    root.mkdir()
    monkeypatch.setattr(loras, "folder", lambda: root)

    rng = np.random.default_rng(77)
    ar_bytes, ar_parts = _audiocpp_half_bytes(rng, "")
    nar_bytes, nar_parts = _audiocpp_half_bytes(rng, "nar_")
    readme_text = "---\nlicense: cc-by-nc-4.0\n---\n\n# ArabMaqamRock v3\n\nPrompt with the trigger **`arabmaqamrock`**.\n"

    # Also prepare a direct .zip bundle holding a minimal ComfyUI LoRA + note:
    comfy_bytes = _safetensors_bytes({"diffusion_model.0.weight": np.ones((2, 2), dtype=np.float32)})
    zbuf = io.BytesIO()
    with zipfile.ZipFile(zbuf, "w") as zf:
        zf.writestr("direct_style.safetensors", comfy_bytes)
        zf.writestr("direct_style.txt", "Direct Style\nTrigger: directword\n\nFrom zip.\n")
    zip_bytes = zbuf.getvalue()

    def handler(request: httpx.Request) -> httpx.Response:
        url = str(request.url)
        if "/api/models/akbargherbal/arabmaqamrock-yue2-lora/tree/main" in url:
            return httpx.Response(200, json=[
                {"type": "file", "path": "README.md", "size": len(readme_text)},
                {"type": "file", "path": "arabmaqamrock-v3-ar.safetensors", "size": len(ar_bytes)},
                {"type": "file", "path": "arabmaqamrock-v3-nar.safetensors", "size": len(nar_bytes)},
            ])
        if url.endswith("/resolve/main/README.md"):
            return httpx.Response(200, text=readme_text)
        if url.endswith("/resolve/main/arabmaqamrock-v3-ar.safetensors"):
            return httpx.Response(200, content=ar_bytes, headers={"content-length": str(len(ar_bytes))})
        if url.endswith("/resolve/main/arabmaqamrock-v3-nar.safetensors"):
            return httpx.Response(200, content=nar_bytes, headers={"content-length": str(len(nar_bytes))})
        if url == "https://media.yeufonic.com/direct_style.zip":
            if request.method == "HEAD":
                return httpx.Response(200, headers={"content-length": str(len(zip_bytes))})
            return httpx.Response(200, content=zip_bytes, headers={"content-length": str(len(zip_bytes))})
        if url == "https://media.yeufonic.com/not_a_lora.safetensors":
            bad = _safetensors_bytes({"lora_unet_0.lora_down.weight": np.zeros((2, 4), dtype=np.float32)})
            return httpx.Response(200, content=bad, headers={"content-length": str(len(bad))})
        return httpx.Response(404)

    real_async_client = httpx.AsyncClient
    monkeypatch.setattr(
        lora_url.httpx, "AsyncClient",
        lambda *a, **kw: real_async_client(transport=httpx.MockTransport(handler), follow_redirects=False),
    )

    # 1. Inspect HF split repo and install the pair:
    insp = client.post("/api/loras/inspect-url", json={"url": "https://huggingface.co/akbargherbal/arabmaqamrock-yue2-lora"})
    assert insp.status_code == 200, insp.text
    item = insp.json()["items"][0]
    assert item["kind"] == "pair" and item["name"] == "arabmaqamrock-v3.safetensors"

    start = client.post("/api/loras/install-url", json={"files": item["files"], "note": item["note"]})
    assert start.status_code == 200, start.text
    token = start.json()["token"]

    deadline = time.time() + 5.0
    job = None
    while time.time() < deadline:
        poll = client.get(f"/api/loras/install-url/{token}")
        assert poll.status_code == 200
        job = poll.json()
        if job["state"] in ("done", "failed"):
            break
        time.sleep(0.02)
    assert job and job["state"] == "done", job
    assert job["result"] == {"name": "arabmaqamrock-v3.safetensors", "kind": "both", "styles": 0, "merged": True, "converted": True}

    out_path = root / "arabmaqamrock-v3.safetensors"
    assert loras.kind_of(loras.names_in(out_path)) == "both"
    note = loras.note_for(out_path)
    assert note["trigger"] == "arabmaqamrock" and "cc-by-nc-4.0" in note["note"]

    # Numerical check on fused AR + NAR matrices:
    dh, d0 = loras._read_header(out_path)
    x = rng.standard_normal(2048).astype(np.float32)
    with out_path.open("rb") as fh:
        for prefix, parts in (("text_encoders", ar_parts), ("diffusion_model", nar_parts)):
            a_gu = loras._read_f32_tensor(fh, d0, dh[f"{prefix}.model.layers.0.mlp.gate_up_proj.lora_down.weight"])
            b_gu = loras._read_f32_tensor(fh, d0, dh[f"{prefix}.model.layers.0.mlp.gate_up_proj.lora_up.weight"])
            want = np.concatenate([parts["bg"] @ (parts["ag"] @ x), parts["bu"] @ (parts["au"] @ x)])
            got = b_gu @ (a_gu @ x)
            assert np.linalg.norm(want - got) / np.linalg.norm(want) < 0.01

    # 2. Direct .zip URL install:
    z_insp = client.post("/api/loras/inspect-url", json={"url": "https://media.yeufonic.com/direct_style.zip"})
    assert z_insp.status_code == 200
    z_start = client.post("/api/loras/install-url", json={"files": z_insp.json()["items"][0]["files"]})
    assert z_start.status_code == 200
    z_tok = z_start.json()["token"]
    for _ in range(100):
        z_job = client.get(f"/api/loras/install-url/{z_tok}").json()
        if z_job["state"] in ("done", "failed"):
            break
        time.sleep(0.02)
    assert z_job["state"] == "done" and z_job["result"]["name"] == "direct_style.safetensors"
    assert loras.note_for(root / "direct_style.safetensors")["trigger"] == "directword"

    # 3. Private URL rejected synchronously with HTTP 400; non-YuE2 file fails cleanly without leaving files:
    monkeypatch.setattr(
        socket, "getaddrinfo",
        lambda host, port, type=0: [(socket.AF_INET, socket.SOCK_STREAM, 6, "", ("127.0.0.1", 443))],
    )
    bad_priv = client.post("/api/loras/install-url", json={"files": [{"url": "https://127.0.0.1/evil.safetensors"}]})
    assert bad_priv.status_code == 400 and "local or private" in bad_priv.json()["detail"]

    _mock_public_dns(monkeypatch)
    bad_start = client.post("/api/loras/install-url", json={"files": [{"url": "https://media.yeufonic.com/not_a_lora.safetensors"}]})
    assert bad_start.status_code == 200
    bad_tok = bad_start.json()["token"]
    for _ in range(100):
        bad_job = client.get(f"/api/loras/install-url/{bad_tok}").json()
        if bad_job["state"] in ("done", "failed"):
            break
        time.sleep(0.02)
    assert bad_job["state"] == "failed" and "not a YuE2 LoRA" in bad_job["error"]
    assert not (root / "not_a_lora.safetensors").exists()

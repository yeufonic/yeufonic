"""Discover and install shared YuE2 LoRAs from Hugging Face repositories or direct file URLs."""
from __future__ import annotations

import asyncio
import ipaddress
import logging
import os
import re
import socket
import tempfile
import uuid
from pathlib import Path
from typing import Callable
from urllib.parse import quote, unquote, urljoin, urlsplit

import httpx

from . import config, loras

log = logging.getLogger("yue2.lora_url")

_HF_HOSTS = {"huggingface.co", "www.huggingface.co", "hf.co"}
_RESERVED_OWNERS = {"datasets", "spaces", "models", "docs", "settings"}
_SHORTHAND_RE = re.compile(r"^([A-Za-z0-9_.-]+)/([A-Za-z0-9_.-]+)$")
_MAX_REDIRECTS = 5
_META_MAX_BYTES = 64 * 1024
_CHUNK_BYTES = 256 * 1024


def parse_source_url(raw: str) -> dict:
    """Parse a Hugging Face repository/file URL, owner/repo shorthand, or direct .safetensors/.zip URL."""
    text = (raw or "").strip()
    if not text:
        raise ValueError("Enter a Hugging Face repository URL, or a direct link to a .safetensors or .zip LoRA file.")

    shorthand = _SHORTHAND_RE.fullmatch(text)
    if shorthand and shorthand.group(1).lower() not in _RESERVED_OWNERS:
        return {
            "kind": "hf_repo",
            "repo": f"{shorthand.group(1)}/{shorthand.group(2)}",
            "revision": "main",
            "subpath": "",
        }

    parts = urlsplit(text)
    scheme = parts.scheme.lower()
    host = (parts.hostname or "").lower()
    if scheme not in ("http", "https") or not host:
        raise ValueError("Enter a Hugging Face repository URL, or a direct link to a .safetensors or .zip LoRA file.")

    if host in _HF_HOSTS:
        segs = [unquote(seg) for seg in parts.path.strip("/").split("/") if seg]
        if len(segs) < 2 or segs[0].lower() in _RESERVED_OWNERS:
            raise ValueError("Enter a Hugging Face repository URL, or a direct link to a .safetensors or .zip LoRA file.")
        repo = f"{segs[0]}/{segs[1]}"
        if len(segs) == 2:
            return {"kind": "hf_repo", "repo": repo, "revision": "main", "subpath": ""}
        action = segs[2].lower()
        if action == "tree" and len(segs) >= 4:
            return {
                "kind": "hf_repo",
                "repo": repo,
                "revision": segs[3],
                "subpath": "/".join(segs[4:]),
            }
        if action in ("blob", "resolve", "raw") and len(segs) >= 5:
            file_path = "/".join(segs[4:])
            if not file_path.lower().endswith((".safetensors", ".zip")):
                raise ValueError("Enter a Hugging Face repository URL, or a direct link to a .safetensors or .zip LoRA file.")
            return {
                "kind": "hf_file",
                "repo": repo,
                "revision": segs[3],
                "file_path": file_path,
            }
        raise ValueError("Enter a Hugging Face repository URL, or a direct link to a .safetensors or .zip LoRA file.")

    if not unquote(parts.path).lower().endswith((".safetensors", ".zip")):
        raise ValueError("Enter a Hugging Face repository URL, or a direct link to a .safetensors or .zip LoRA file.")
    filename = Path(unquote(parts.path)).name or "lora.safetensors"
    return {"kind": "direct", "url": text, "filename": filename}


def validate_public_url(url: str) -> str:
    """Verify that ``url`` is HTTP(S) and resolves only to public IP addresses."""
    parts = urlsplit(url)
    scheme = parts.scheme.lower()
    host = parts.hostname
    if scheme not in ("http", "https") or not host:
        raise ValueError("Enter a Hugging Face repository URL, or a direct link to a .safetensors or .zip LoRA file.")
    port = parts.port or (443 if scheme == "https" else 80)
    try:
        infos = socket.getaddrinfo(host, port, type=socket.SOCK_STREAM)
    except OSError as exc:
        raise ValueError("Could not resolve that host name.") from exc
    if not infos:
        raise ValueError("Could not resolve that host name.")
    for _, _, _, _, sockaddr in infos:
        ip_str = sockaddr[0].split("%", 1)[0]
        ip = ipaddress.ip_address(ip_str)
        if ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_multicast or ip.is_reserved or ip.is_unspecified:
            raise ValueError("That URL points to a local or private network address and cannot be fetched.")
    return url


def _is_hf_host(url: str) -> bool:
    return (urlsplit(url).hostname or "").lower() in _HF_HOSTS


def _hf_auth_headers(url: str) -> dict[str, str]:
    token = os.environ.get("HF_TOKEN", "").strip()
    if token and _is_hf_host(url):
        return {"Authorization": f"Bearer {token}"}
    return {}


async def _send_following_public_redirects(
    client: httpx.AsyncClient, method: str, url: str, *, stream: bool = False, timeout: float | httpx.Timeout | None = None,
) -> httpx.Response:
    """Perform an HTTP request following up to ``_MAX_REDIRECTS`` public-only redirects."""
    current = url
    for _ in range(_MAX_REDIRECTS + 1):
        validate_public_url(current)
        headers = _hf_auth_headers(current)
        req_kwargs: dict = {"headers": headers}
        if timeout is not None:
            req_kwargs["timeout"] = timeout
        if stream:
            req = client.build_request(method, current, **req_kwargs)
            resp = await client.send(req, stream=True)
        else:
            resp = await client.request(method, current, **req_kwargs)
        if resp.status_code in (301, 302, 303, 307, 308) and resp.headers.get("location"):
            location = resp.headers["location"]
            await resp.aclose()
            current = urljoin(current, location)
            continue
        return resp
    raise ValueError("Too many redirects while fetching that URL.")


async def _fetch_limited_bytes(
    client: httpx.AsyncClient, url: str, *, max_bytes: int = _META_MAX_BYTES, timeout: float = 10.0,
) -> tuple[int, bytes]:
    resp = await _send_following_public_redirects(client, "GET", url, stream=True, timeout=timeout)
    try:
        if resp.status_code != 200:
            return resp.status_code, b""
        buf = bytearray()
        async for chunk in resp.aiter_bytes(_CHUNK_BYTES):
            buf.extend(chunk)
            if len(buf) >= max_bytes:
                del buf[max_bytes:]
                break
        return resp.status_code, bytes(buf)
    finally:
        await resp.aclose()


def _clean_markdown_title(raw: str) -> str:
    text = re.sub(r"!\[([^\]]*)\]\([^)]*\)", r"\1", raw)
    text = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", text)
    text = text.replace("`", "")
    text = re.sub(r"\*\*|\*|__", "", text)
    return re.sub(r"\s+", " ", text).strip()


def parse_hf_readme(text: str, single_item: bool) -> dict:
    """Extract optional license, title, and (for single-LoRA repos) trigger word from a Hugging Face README."""
    out: dict[str, str] = {}
    body = text or ""
    if body.startswith("---"):
        fm_match = re.match(r"^---\s*\n(.*?)\n---\s*(?:\n|$)", body, re.S)
        if fm_match:
            fm = fm_match.group(1)
            body = body[fm_match.end():]
            lic_match = re.search(r"(?m)^license:\s*(.+?)\s*$", fm)
            if lic_match:
                val = lic_match.group(1).strip().strip("\"'")
                if val:
                    out["license"] = val
            else:
                list_match = re.search(r"(?m)^license:\s*\n\s*-\s*(.+?)\s*$", fm)
                if list_match:
                    val = list_match.group(1).strip().strip("\"'")
                    if val:
                        out["license"] = val

    heading = re.search(r"(?m)^#\s+(.+?)\s*$", body)
    if heading:
        title = _clean_markdown_title(heading.group(1))
        if title:
            out["title"] = title

    if single_item:
        trigger = None
        m = re.search(r"prompt\s+with\s+the\s+trigger(?:\s+word)?\s+[`*'\"]+([A-Za-z0-9_-]{2,40})[`*'\"]+", body, re.I)
        if m:
            trigger = m.group(1).strip()
        else:
            m = re.search(r"(?m)^\s*trigger(?:\s+word)?\s*:\s*[`*'\"]?([A-Za-z0-9_-]{2,40})[`*'\"]?\s*$", body, re.I)
            if m:
                trigger = m.group(1).strip()
        if trigger:
            out["trigger"] = trigger.lower()
    return out


def _hf_resolve_url(repo: str, revision: str, path: str) -> str:
    return f"https://huggingface.co/{repo}/resolve/{quote(revision, safe='')}/{quote(path, safe='/')}"


def _dir_of(path: str) -> str:
    parent = Path(path).parent.as_posix()
    return "" if parent == "." else parent


def group_repo_files(
    entries: list[dict],
    repo: str,
    revision: str,
    root: Path | None,
    *,
    subpath: str = "",
    target_file: str = "",
) -> list[dict]:
    """Discover installable LoRA candidates (AR+NAR pairs, single .safetensors, or .zip bundles) in a repo tree."""
    files_by_path: dict[str, dict] = {}
    for entry in entries:
        if entry.get("type") != "file":
            continue
        path = str(entry.get("path") or "").strip("/")
        if not path:
            continue
        parts = Path(path).parts
        if Path(path).name.startswith("._") or "__MACOSX" in parts:
            continue
        files_by_path[path] = entry

    clean_sub = subpath.strip("/")
    clean_target = target_file.strip("/")
    candidate_paths = sorted(files_by_path)
    if clean_sub:
        prefix = clean_sub + "/"
        candidate_paths = [p for p in candidate_paths if p == clean_sub or p.startswith(prefix)]
    if clean_target:
        if clean_target.lower().endswith(".zip"):
            candidate_paths = [p for p in candidate_paths if p == clean_target]
        else:
            target_dir = _dir_of(clean_target)
            candidate_paths = [p for p in candidate_paths if _dir_of(p) == target_dir]

    st_paths = [p for p in candidate_paths if p.lower().endswith(".safetensors")]
    zip_paths = [p for p in candidate_paths if p.lower().endswith(".zip")]

    items: list[dict] = []
    if st_paths:
        by_dir: dict[str, list[str]] = {}
        for p in st_paths:
            by_dir.setdefault(_dir_of(p), []).append(p)
        ordered_dirs = sorted(by_dir, key=lambda d: (d != "", d))
        for d in ordered_dirs:
            dir_paths = sorted(by_dir[d])
            halves_by_base: dict[str, dict[str, list[str]]] = {}
            for p in dir_paths:
                base, half = loras._split_half_stem(Path(p).stem)
                if half in ("planner", "decoder") and base:
                    halves_by_base.setdefault(base.lower(), {"planner": [], "decoder": [], "raw_base": base})[half].append(p)
            paired_paths: set[str] = set()
            for info in halves_by_base.values():
                if len(info["planner"]) == 1 and len(info["decoder"]) == 1:
                    ar_p = info["planner"][0]
                    nar_p = info["decoder"][0]
                    paired_paths.add(ar_p)
                    paired_paths.add(nar_p)
                    stem = loras._sanitize_stem(info["raw_base"])
                    items.append({
                        "kind": "pair",
                        "name": f"{stem}.safetensors",
                        "label": stem,
                        "subpath": d,
                        "files": [
                            {
                                "name": Path(ar_p).name,
                                "path": ar_p,
                                "url": _hf_resolve_url(repo, revision, ar_p),
                                "bytes": int(files_by_path[ar_p].get("size") or 0),
                            },
                            {
                                "name": Path(nar_p).name,
                                "path": nar_p,
                                "url": _hf_resolve_url(repo, revision, nar_p),
                                "bytes": int(files_by_path[nar_p].get("size") or 0),
                            },
                        ],
                    })
            for p in dir_paths:
                if p in paired_paths:
                    continue
                stem = loras._sanitize_stem(Path(p).stem)
                items.append({
                    "kind": "single",
                    "name": f"{stem}.safetensors",
                    "label": Path(p).stem,
                    "subpath": d,
                    "files": [
                        {
                            "name": Path(p).name,
                            "path": p,
                            "url": _hf_resolve_url(repo, revision, p),
                            "bytes": int(files_by_path[p].get("size") or 0),
                        }
                    ],
                })
    elif zip_paths:
        for p in sorted(zip_paths):
            items.append({
                "kind": "zip",
                "name": Path(p).name,
                "label": Path(p).stem,
                "subpath": _dir_of(p),
                "files": [
                    {
                        "name": Path(p).name,
                        "path": p,
                        "url": _hf_resolve_url(repo, revision, p),
                        "bytes": int(files_by_path[p].get("size") or 0),
                    }
                ],
            })

    if clean_target and not clean_target.lower().endswith(".zip"):
        items = [item for item in items if any(f["path"] == clean_target for f in item["files"])]

    lower_lookup = {p.lower(): p for p in files_by_path}
    for item in items:
        item["total_bytes"] = sum(f["bytes"] for f in item["files"])
        item["installed"] = bool(root and item["name"].lower().endswith(".safetensors") and (root / item["name"]).is_file())
        d = item["subpath"]
        stem = Path(item["name"]).stem
        note_candidates = [
            f"{d}/{stem}.txt" if d else f"{stem}.txt",
            f"{stem}.txt",
        ]
        if item["kind"] == "single":
            orig_txt = str(Path(item["files"][0]["path"]).with_suffix(".txt"))
            note_candidates.insert(0, orig_txt)
        note_path = next((lower_lookup[c.lower()] for c in note_candidates if c.lower() in lower_lookup), None)
        if note_path:
            item["note_url"] = _hf_resolve_url(repo, revision, note_path)
        cfg_candidates = [f"{d}/adapter_config.json" if d else "adapter_config.json", "adapter_config.json"]
        cfg_path = next((lower_lookup[c.lower()] for c in cfg_candidates if c.lower() in lower_lookup), None)
        if cfg_path:
            item["adapter_config_url"] = _hf_resolve_url(repo, revision, cfg_path)
    return items


def _build_default_note(item: dict, readme_info: dict, source_url: str, single_item: bool) -> str:
    title = readme_info.get("title") if (single_item and readme_info.get("title")) else item["label"]
    lines = [title]
    trigger = item.get("trigger")
    if trigger:
        lines.append(f"Trigger: {trigger}")
    lines.append("")
    lic = readme_info.get("license")
    lines.append(f"Imported from {source_url} ({lic})." if lic else f"Imported from {source_url}.")
    return "\n".join(lines) + "\n"


async def discover(raw_url: str, root: Path | None = None, *, client: httpx.AsyncClient | None = None) -> dict:
    """Inspect a Hugging Face repository/file URL or direct LoRA URL and return installable items."""
    parsed = parse_source_url(raw_url)
    owns_client = client is None
    if owns_client:
        client = httpx.AsyncClient(follow_redirects=False, timeout=httpx.Timeout(15.0, read=30.0))
    assert client is not None
    try:
        if parsed["kind"] == "direct":
            url = validate_public_url(parsed["url"])
            total = 0
            try:
                head_resp = await _send_following_public_redirects(client, "HEAD", url, timeout=10.0)
                if head_resp.status_code == 200:
                    cl = head_resp.headers.get("content-length")
                    if cl and cl.isdigit():
                        total = int(cl)
                elif head_resp.status_code in (401, 403):
                    raise ValueError("That URL requires authentication or access permission.")
                elif head_resp.status_code == 404:
                    raise ValueError("No file was found at that URL.")
            except httpx.HTTPError:
                pass
            limit_bytes = config.MAX_UPLOAD_MB * 1024 * 1024
            if total > limit_bytes:
                raise ValueError(f"That file is larger than {config.MAX_UPLOAD_MB} MB.")
            filename = parsed["filename"]
            kind = "zip" if filename.lower().endswith(".zip") else "single"
            name = filename if kind == "zip" else f"{loras._sanitize_stem(Path(filename).stem)}.safetensors"
            installed = bool(root and kind == "single" and (root / name).is_file())
            item = {
                "kind": kind,
                "name": name,
                "label": Path(filename).stem,
                "subpath": "",
                "files": [{"name": filename, "path": filename, "url": url, "bytes": total}],
                "total_bytes": total,
                "installed": installed,
            }
            item["note"] = _build_default_note(item, {}, url, True)
            return {"source": url, "repo": None, "items": [item]}

        repo = parsed["repo"]
        revision = parsed["revision"]
        api_url = f"https://huggingface.co/api/models/{repo}/tree/{quote(revision, safe='')}?recursive=true"
        resp = await _send_following_public_redirects(client, "GET", api_url, timeout=15.0)
        if resp.status_code == 404:
            raise ValueError("Could not find that Hugging Face repository or branch.")
        if resp.status_code in (401, 403):
            raise ValueError("That Hugging Face repository is private or requires access approval.")
        resp.raise_for_status()
        entries = resp.json()
        if not isinstance(entries, list):
            raise ValueError("No .safetensors or .zip LoRA files were found at that URL.")

        items = group_repo_files(
            entries,
            repo,
            revision,
            root,
            subpath=parsed.get("subpath", ""),
            target_file=parsed.get("file_path", ""),
        )
        if not items:
            raise ValueError("No .safetensors or .zip LoRA files were found at that URL.")

        readme_info: dict[str, str] = {}
        readme_entry = next((e for e in entries if str(e.get("path") or "").lower() == "readme.md"), None)
        if readme_entry:
            try:
                status, raw_readme = await _fetch_limited_bytes(
                    client, _hf_resolve_url(repo, revision, str(readme_entry["path"])), timeout=5.0,
                )
                if status == 200 and raw_readme:
                    readme_info = parse_hf_readme(raw_readme.decode("utf-8", errors="replace"), len(items) == 1)
            except (httpx.HTTPError, ValueError):
                pass

        source_url = f"https://huggingface.co/{repo}"
        single_item = len(items) == 1
        for item in items:
            if readme_info.get("license"):
                item["license"] = readme_info["license"]
            if single_item and readme_info.get("trigger"):
                item["trigger"] = readme_info["trigger"]
            item["note"] = _build_default_note(item, readme_info, source_url, single_item)

        out: dict = {"source": source_url, "repo": repo, "items": items}
        if readme_info.get("title"):
            out["title"] = readme_info["title"]
        if readme_info.get("license"):
            out["license"] = readme_info["license"]
        return out
    finally:
        if owns_client:
            await client.aclose()


async def _stream_to_temp(
    client: httpx.AsyncClient, url: str, dest: Path, limit_bytes: int, on_chunk: Callable[[int, int], None],
) -> int:
    resp = await _send_following_public_redirects(
        client, "GET", url, stream=True, timeout=httpx.Timeout(15.0, read=60.0),
    )
    try:
        if resp.status_code == 404:
            raise ValueError("No file was found at that URL.")
        if resp.status_code in (401, 403):
            raise ValueError("That URL requires authentication or access permission.")
        resp.raise_for_status()
        cl = resp.headers.get("content-length")
        header_len = int(cl) if cl and cl.isdigit() else 0
        if header_len > limit_bytes:
            raise ValueError(f"That file is larger than {config.MAX_UPLOAD_MB} MB.")
        written = 0
        with dest.open("wb") as out:
            async for chunk in resp.aiter_bytes(_CHUNK_BYTES):
                written += len(chunk)
                if written > limit_bytes:
                    raise ValueError(f"That file is larger than {config.MAX_UPLOAD_MB} MB.")
                out.write(chunk)
                on_chunk(written, header_len)
        return written
    finally:
        await resp.aclose()


async def download_and_install(
    files: list[dict],
    root: Path | None = None,
    *,
    note: str | None = None,
    note_url: str | None = None,
    adapter_config_url: str | None = None,
    progress: Callable[[str, int, int, int, int], None] | None = None,
    client: httpx.AsyncClient | None = None,
) -> dict:
    """Download 1 or 2 LoRA files (plus optional metadata) and install/merge them via ``loras.install_shared_files``."""
    if not files or len(files) > 2:
        raise ValueError("Select one LoRA file (or zip), or one AR (planner) and one NAR (sound) .safetensors file to merge.")
    validated: list[dict] = []
    for entry in files:
        url = str(entry.get("url") or "").strip()
        validate_public_url(url)
        name = str(entry.get("name") or Path(unquote(urlsplit(url).path)).name or "lora.safetensors")
        if not name.lower().endswith((".safetensors", ".zip")):
            raise ValueError("Enter a Hugging Face repository URL, or a direct link to a .safetensors or .zip LoRA file.")
        validated.append({"url": url, "name": name, "bytes": int(entry.get("bytes") or 0)})
    if len(validated) == 2 and any(f["name"].lower().endswith(".zip") for f in validated):
        raise ValueError("Select one LoRA file (or zip), or one AR (planner) and one NAR (sound) .safetensors file to merge.")
    if note_url:
        validate_public_url(note_url)
    if adapter_config_url:
        validate_public_url(adapter_config_url)

    config.WORK_DIR.mkdir(parents=True, exist_ok=True)
    limit_bytes = config.MAX_UPLOAD_MB * 1024 * 1024
    total_known = sum(f["bytes"] for f in validated)
    staged: list[tuple[Path, str]] = []
    owns_client = client is None
    if owns_client:
        client = httpx.AsyncClient(follow_redirects=False, timeout=httpx.Timeout(15.0, read=60.0))
    assert client is not None

    try:
        completed = 0
        for idx, entry in enumerate(validated, start=1):
            fd, tmp_name = tempfile.mkstemp(dir=config.WORK_DIR, prefix="lora-url-")
            os.close(fd)
            tmp_path = Path(tmp_name)
            staged.append((tmp_path, entry["name"]))

            def _on_chunk(written: int, header_len: int, _idx=idx, _done=completed) -> None:
                if progress is None:
                    return
                total = max(total_known, _done + (header_len if len(validated) == 1 else written))
                progress("downloading", _idx, len(validated), _done + written, total)

            if progress is not None:
                progress("downloading", idx, len(validated), completed, total_known)
            written = await _stream_to_temp(client, entry["url"], tmp_path, limit_bytes, _on_chunk)
            if not written:
                raise ValueError("empty upload")
            completed += written

        resolved_note = note
        if note_url:
            try:
                status, raw_note = await _fetch_limited_bytes(client, note_url, timeout=5.0)
                if status == 200 and raw_note.strip():
                    resolved_note = raw_note.decode("utf-8", errors="replace")
            except (httpx.HTTPError, ValueError):
                pass

        fallback_alpha = None
        if adapter_config_url:
            try:
                status, raw_cfg = await _fetch_limited_bytes(client, adapter_config_url, timeout=5.0)
                if status == 200 and raw_cfg:
                    fallback_alpha = loras._read_adapter_config_alpha(raw_cfg)
            except (httpx.HTTPError, ValueError):
                pass

        if progress is not None:
            progress("converting", len(validated), len(validated), completed, total_known or completed)

        return await asyncio.to_thread(
            loras.install_shared_files,
            staged,
            root=root,
            note=resolved_note,
            fallback_alpha=fallback_alpha,
        )
    finally:
        for tmp_path, _ in staged:
            tmp_path.unlink(missing_ok=True)
        if owns_client:
            await client.aclose()

"""A picture for a take: a well-worn vinyl album cover in the style of Hipgnosis.

Prompted from the song's title and style, and drawn by the external image model or local FLUX.2 klein on the engine."""
from __future__ import annotations

import base64
import hashlib
import io
import json
import os
import random
import logging
import re
import shutil
import struct
import threading
import time
import uuid
import zlib
from pathlib import Path
from typing import Any

import httpx
import numpy as np

from . import artscene, config, llm, singer_details
from .db import get_setting
from .winfiles import replace_file

log = logging.getLogger("yue2.artwork")

DEFAULT_GEMINI_MODEL = "gemini-3.1-flash-image"
DEFAULT_OPENAI_MODEL = "gpt-image-1"
ASPECT = "1:1"                  # square album cover
OPENAI_SIZE = "1024x1024"       # square 1:1 album cover
DRAW_TIMEOUT = 180.0

# FLUX.2 [klein] on this PC cannot spell, and letters what it is led to: the words "album cover", the
# design group's name, a "Song title:" label, a sign "reading" something.  So the picture drawn here is
# described as a photograph in the house style, named as a style only, with no branding asked for (the
# name alone, as an "album cover in the style of", was what got lettered), and the scene loses any quoted
# words and signage, while an external image model, which renders lettering reliably, keeps the prompts
# as they were.  It is sampled as it was distilled to be, at cfg 1 with no negative: a weighted negative at
# cfg 3 kept the odd sign blank but burnt every picture (hard contrast, oversaturated, plastic), and
# spelling out "no text" in the prompt only put text in mind.
# What the scene is drawn as, after the scene: klein weighs the start of a prompt most, and a long fixed
# opening ("a vast and quiet real place", "generous empty space", "muted colour") drew the same bleak
# landscape under every scene.  So the scene leads, and this asks only for the craft: staged for real,
# sharp and detailed to the corners (an "old print" and "vintage film" brought a vignette and lost detail).
KLEIN_LOOK = (
    "Photographed for real, Hipgnosis style, no Hipgnosis branding, in camera, in the manner of classic "
    "British surrealist record-sleeve photography: a bold, precise composition, sharp focus and rich detail "
    "from edge to edge, clean and "
    "evenly exposed, true colour."
)
KLEIN_WORN = "The print shows light ring-wear and creased corners; its colour is still strong."
KLEIN_WORDLESS = "A wordless image."
# Words that put lettering in a scene, and the words after them: "a sign reading ...", "a boat named ...".
SIGNAGE_RE = re.compile(
    r"\s*,?\s*\b(?:reading|that reads|which reads|saying|labell?ed|inscribed(?: with)?|bearing the words|"
    r"with the words|emblazoned with|spelling(?: out)?|named|called|titled|entitled)\s+"
    r"(?:[\"\u201c\u2018'][^\"\u201d\u2019']*[\"\u201d\u2019']|[A-Z][\w']*(?:\s+[A-Z][\w']*)*)",
)
QUOTED_RE = re.compile(r"[\"\u201c][^\"\u201d]*[\"\u201d]")
# Music tags that are no help to a picture, or draw the wrong one: a tempo, a key, who sings.
NOT_FOR_PICTURE_RE = re.compile(r"\d|\bbpm\b|\bkey\b|\btempo\b|vocal|voice|singer|\bmale\b|\bfemale\b|\bduet\b",
                                re.IGNORECASE)

# What the engine reports it has (set by the job lanes, which hold the engine).
engine_options = lambda: {}  # noqa: E731
# Gemma is on the engine but slow there: ComfyUI on a Mac, where its INT8 file's fast kernels (NVIDIA's) are missing and
# it runs on the CPU, minutes for a picture's description, with every job behind it waiting.  Set by jobs.
gemma_slow = lambda: False  # noqa: E731

# Whether the external provider has the image model asked for: (url, model, key's tail) -> (yes, when asked).
_EXTERNAL: dict[tuple, tuple[bool, float]] = {}
EXTERNAL_RECHECK = 6 * 3600

# Where a take's picture is being made: take id -> {state, error, started}.  States: queued,
# writing (the description), drawing, cutting (the background), failed.  A finished picture
# is on disk and needs no entry.
STATE: dict[str, dict[str, Any]] = {}

EXTERNAL_FAILURE_COOLDOWN = 120.0  # seconds to prefer fallback before trying external again
_EXTERNAL_DRAW_FAILED_AT: float = 0.0
_EXTERNAL_WORDS_FAILED_AT: float = 0.0


def record_external_draw_failure(reason: str = "") -> None:
    global _EXTERNAL_DRAW_FAILED_AT
    _EXTERNAL_DRAW_FAILED_AT = time.time()
    log.info("Recorded external draw failure (cooldown %.0fs): %s", EXTERNAL_FAILURE_COOLDOWN, reason)


def reset_external_draw_failure() -> None:
    global _EXTERNAL_DRAW_FAILED_AT
    _EXTERNAL_DRAW_FAILED_AT = 0.0


def external_draw_failed() -> bool:
    return bool(_EXTERNAL_DRAW_FAILED_AT and (time.time() - _EXTERNAL_DRAW_FAILED_AT < EXTERNAL_FAILURE_COOLDOWN))


def record_external_words_failure(reason: str = "") -> None:
    global _EXTERNAL_WORDS_FAILED_AT
    _EXTERNAL_WORDS_FAILED_AT = time.time()
    log.info("Recorded external words failure (cooldown %.0fs): %s", EXTERNAL_FAILURE_COOLDOWN, reason)


def reset_external_words_failure() -> None:
    global _EXTERNAL_WORDS_FAILED_AT
    _EXTERNAL_WORDS_FAILED_AT = 0.0


def clear_failures() -> None:
    reset_external_draw_failure()
    reset_external_words_failure()


def external_words_failed() -> bool:
    return bool(_EXTERNAL_WORDS_FAILED_AT and (time.time() - _EXTERNAL_WORDS_FAILED_AT < EXTERNAL_FAILURE_COOLDOWN))


def art_dir() -> Path:
    return config.DATA_DIR / "art"


MAX_HISTORY = 12
MAX_IMAGE_BYTES = 20 * 1024 * 1024
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
HISTORY_ID_RE = re.compile(r"^[A-Za-z0-9_-]{1,64}$")


def png_path(take_id: str) -> Path:
    return art_dir() / f"{take_id}.png"


def base_path(take_id: str) -> Path:
    """Clean image preserved before a text overlay is baked onto the cover."""
    return art_dir() / f"{take_id}-base.png"


def overlay_path(take_id: str) -> Path:
    """JSON layout of text overlay layers and sleeve border for non-destructive editing."""
    return art_dir() / f"{take_id}.overlay.json"


def meta_path(take_id: str) -> Path:
    """JSON metadata of the prompt, writer, drawer, seed, and fine-tune options used."""
    return art_dir() / f"{take_id}.meta.json"


def history_dir(take_id: str) -> Path:
    return art_dir() / "history" / take_id


def drawn_path(take_id: str) -> Path:
    """The picture as the image model drew it, before the background came out (kept while it is tried)."""
    return art_dir() / f"{take_id}-drawn.png"


def thumb_path(take_id: str) -> Path:
    """A small copy of the picture, for the faint backgrounds of the cards, the take sheet and the editor."""
    return art_dir() / f"{take_id}.thumb"


def words_path(take_id: str) -> Path:
    return art_dir() / f"{take_id}.txt"


def plain_path(take_id: str) -> Path:
    """Its mark that the take was put back to the default background: no picture is shown or made for it."""
    return art_dir() / f"{take_id}.plain"


def copy_picture(src_id: str, dest_id: str) -> bool:
    """The picture `src_id` shows, with what it was made from (its clean image, text layout, words and details), or its
    mark that it is on the default background, given to `dest_id` as its own: for a new take of the same song.  Its
    history stays with `src_id`.  Whether there was anything to copy."""
    paths = (png_path, base_path, overlay_path, meta_path, drawn_path, thumb_path, words_path, plain_path)
    copied = False
    for path in paths:
        src = path(src_id)
        if src.is_file():
            dest = path(dest_id)
            tmp = dest.with_name(dest.name + ".tmp")
            shutil.copyfile(src, tmp)
            replace_file(tmp, dest)
            copied = True
    return copied


def _atomic_write_bytes(path: Path, data: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    part = path.with_name(f"{path.name}.{os.getpid()}.{threading.get_ident()}.part")
    part.write_bytes(data)
    replace_file(part, path)


def _atomic_write_text(path: Path, text: str) -> None:
    _atomic_write_bytes(path, text.encode("utf-8"))


def _read_json(path: Path) -> dict[str, Any] | None:
    try:
        if path.is_file():
            data = json.loads(path.read_text(encoding="utf-8"))
            return data if isinstance(data, dict) else None
    except (OSError, ValueError):
        return None
    return None


def _sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _sha256_file(path: Path) -> str | None:
    try:
        if path.is_file():
            return hashlib.sha256(path.read_bytes()).hexdigest()
    except OSError:
        return None
    return None


def _history_base(png_file: Path) -> Path:
    """A history entry's clean image, kept when the cover had a text overlay saved on it."""
    return png_file.with_name(f"{png_file.stem}.base.png")


def _history_overlay(png_file: Path) -> Path:
    """A history entry's text overlay layout, so a restored cover's text can still be edited."""
    return png_file.with_name(f"{png_file.stem}.overlay.json")


def _unlink_history_entry(png_file: Path) -> None:
    png_file.unlink(missing_ok=True)
    png_file.with_suffix(".txt").unlink(missing_ok=True)
    png_file.with_name(f"{png_file.stem}.meta.json").unlink(missing_ok=True)
    _history_base(png_file).unlink(missing_ok=True)
    _history_overlay(png_file).unlink(missing_ok=True)


def _history_entries(take_id: str) -> list[Path]:
    hdir = history_dir(take_id)
    if not hdir.is_dir():
        return []
    # An entry is <id>.png; its clean image (<id>.base.png) is a side file of it, not an entry of its own.
    items = [p for p in hdir.iterdir() if p.is_file() and p.suffix == ".png" and "." not in p.stem]
    items.sort(key=lambda p: (p.stat().st_mtime_ns, p.stem), reverse=True)
    return items


def _prune_history(take_id: str) -> None:
    seen: set[str] = set()
    kept = 0
    for entry in _history_entries(take_id):
        digest = _sha256_file(entry)
        if digest and digest in seen:
            _unlink_history_entry(entry)
            continue
        if kept >= MAX_HISTORY:
            _unlink_history_entry(entry)
            continue
        if digest:
            seen.add(digest)
        kept += 1


def archive_current(take_id: str) -> str | None:
    """Keep the current cover in this take's history strip before replacing it, without duplicates."""
    png = png_path(take_id)
    if not png.is_file():
        return None
    hdir = history_dir(take_id)
    hdir.mkdir(parents=True, exist_ok=True)
    cur_bytes = png.read_bytes()
    cur_digest = _sha256_bytes(cur_bytes)

    for existing in _history_entries(take_id):
        if _sha256_file(existing) == cur_digest:
            _write_history_sidecars(take_id, existing)
            os.utime(existing, None)
            _prune_history(take_id)
            return existing.stem

    item_id = f"{int(time.time() * 1000)}-{uuid.uuid4().hex[:6]}"
    entry = hdir / f"{item_id}.png"
    _atomic_write_bytes(entry, cur_bytes)
    _write_history_sidecars(take_id, entry)
    _prune_history(take_id)
    return item_id


def _write_history_sidecars(take_id: str, entry: Path) -> None:
    """The current cover's words, metadata, clean image and text layout, next to its history entry."""
    pairs = (
        (words_path(take_id), entry.with_suffix(".txt")),
        (meta_path(take_id), entry.with_name(f"{entry.stem}.meta.json")),
        (overlay_path(take_id), _history_overlay(entry)),
    )
    for src, dst in pairs:
        if src.is_file():
            _atomic_write_text(dst, src.read_text(encoding="utf-8"))
        else:
            dst.unlink(missing_ok=True)
    if base_path(take_id).is_file():
        _atomic_write_bytes(_history_base(entry), base_path(take_id).read_bytes())
    else:
        _history_base(entry).unlink(missing_ok=True)


def list_history(take_id: str) -> list[dict[str, Any]]:
    """Saved previous covers for this take, newest first, deduplicated and excluding the active cover."""
    out: list[dict[str, Any]] = []
    active_digest = _sha256_file(png_path(take_id))
    seen: set[str] = set()
    for p in _history_entries(take_id):
        digest = _sha256_file(p)
        if digest:
            if digest == active_digest or digest in seen:
                continue
            seen.add(digest)
        try:
            st = p.stat()
        except OSError:
            continue
        txt_file = p.with_suffix(".txt")
        words = None
        try:
            if txt_file.is_file():
                words = txt_file.read_text(encoding="utf-8")
        except OSError:
            words = None
        v = int(st.st_mtime)
        out.append({
            "id": p.stem,
            "v": v,
            "url": f"/api/takes/{take_id}/art/history/{p.stem}.png?v={v}",
            "words": words,
            "digest": (digest or "")[:16],       # an uploaded picture's pool id when it is one (add_to_pool)
        })
    return out


def history_png_path(take_id: str, item_id: str) -> Path | None:
    if not HISTORY_ID_RE.match(item_id or ""):
        return None
    hdir = history_dir(take_id).resolve()
    target = (hdir / f"{item_id}.png").resolve()
    if target.parent != hdir or not target.is_file():
        return None
    return target


def restore_history(take_id: str, item_id: str) -> bool:
    src = history_png_path(take_id, item_id)
    if not src:
        return False
    new_bytes = src.read_bytes()
    new_digest = _sha256_bytes(new_bytes)
    txt_src = src.with_suffix(".txt")
    txt_content = txt_src.read_text(encoding="utf-8") if txt_src.is_file() else None
    meta_src = src.with_name(f"{item_id}.meta.json")
    meta_content = meta_src.read_text(encoding="utf-8") if meta_src.is_file() else None
    base_src, overlay_src = _history_base(src), _history_overlay(src)
    base_content = base_src.read_bytes() if base_src.is_file() else None
    overlay_content = overlay_src.read_text(encoding="utf-8") if overlay_src.is_file() else None

    _unlink_history_entry(src)
    for entry in _history_entries(take_id):
        if _sha256_file(entry) == new_digest:
            _unlink_history_entry(entry)

    cur_png = png_path(take_id)
    if cur_png.is_file() and _sha256_bytes(cur_png.read_bytes()) != new_digest:
        archive_current(take_id)

    _atomic_write_bytes(cur_png, new_bytes)
    if txt_content is not None:
        _atomic_write_text(words_path(take_id), txt_content)
    else:
        words_path(take_id).unlink(missing_ok=True)
    if meta_content is not None:
        _atomic_write_text(meta_path(take_id), meta_content)
    else:
        meta_path(take_id).unlink(missing_ok=True)
    for path in (base_path(take_id), overlay_path(take_id), drawn_path(take_id), thumb_path(take_id), plain_path(take_id)):
        path.unlink(missing_ok=True)
    # A cover saved with text on it comes back with its clean image and layout, so the text is still editable.
    if base_content is not None:
        _atomic_write_bytes(base_path(take_id), base_content)
    if overlay_content is not None:
        _atomic_write_text(overlay_path(take_id), overlay_content)
    _prune_history(take_id)
    return True


def delete_history(take_id: str, item_id: str) -> bool:
    src = history_png_path(take_id, item_id)
    if not src:
        return False
    target_digest = _sha256_file(src)
    _unlink_history_entry(src)
    if target_digest:
        for entry in _history_entries(take_id):
            if _sha256_file(entry) == target_digest:
                _unlink_history_entry(entry)
    return True


def save_composed(take_id: str, png_data: bytes, overlay: dict[str, Any] | None,
                  base_data: bytes | None = None) -> None:
    """Save a composed cover (with text overlay) while keeping the clean base image for revert.

    The clean image is the cover as it was before any text; a take with no cover of its own has none, so the page
    sends `base_data`, the picture it put the text on.  Without one, the next save's clean image would be this
    composed cover, text and all."""
    if not png_data or len(png_data) > MAX_IMAGE_BYTES:
        raise ValueError("invalid image size")
    try:
        rgba = decode(png_data)
    except Exception as exc:  # noqa: BLE001
        raise ValueError("invalid image data") from exc
    base_png = None
    if base_data:
        if len(base_data) > MAX_IMAGE_BYTES:
            raise ValueError("invalid image size")
        try:
            base_rgba = decode(base_data)
        except Exception as exc:  # noqa: BLE001
            raise ValueError("invalid image data") from exc
        base_png = base_data if base_data.startswith(PNG_MAGIC) else png_bytes(base_rgba)
    art_dir().mkdir(parents=True, exist_ok=True)
    cur_png = png_path(take_id)
    cur_base = base_path(take_id)
    if not cur_base.is_file():
        if cur_png.is_file():
            _atomic_write_bytes(cur_base, cur_png.read_bytes())
        elif base_png is not None:
            _atomic_write_bytes(cur_base, base_png)
    out = png_data if png_data.startswith(PNG_MAGIC) else png_bytes(rgba)
    _atomic_write_bytes(cur_png, out)
    plain_path(take_id).unlink(missing_ok=True)
    thumb_path(take_id).unlink(missing_ok=True)
    if isinstance(overlay, dict) and overlay:
        _atomic_write_text(overlay_path(take_id), json.dumps(overlay, ensure_ascii=False))
    else:
        overlay_path(take_id).unlink(missing_ok=True)


def revert_overlay(take_id: str) -> bool:
    """Restore the clean pre-overlay image and drop the saved text overlay."""
    cur_base = base_path(take_id)
    cur_overlay = overlay_path(take_id)
    if cur_base.is_file():
        _atomic_write_bytes(png_path(take_id), cur_base.read_bytes())
        cur_base.unlink(missing_ok=True)
        cur_overlay.unlink(missing_ok=True)
        thumb_path(take_id).unlink(missing_ok=True)
        return True
    if cur_overlay.is_file():
        cur_overlay.unlink(missing_ok=True)
        return True
    return False


def save_upload(take_id: str, data: bytes) -> None:
    """Save a user-uploaded image as this take's cover, archiving any existing cover."""
    if not data or len(data) > MAX_IMAGE_BYTES:
        raise ValueError("invalid image size")
    try:
        rgba = decode(data)
        encoded = png_bytes(rgba)
    except Exception as exc:  # noqa: BLE001
        raise ValueError("invalid image file") from exc
    waiting = layout_waiting(take_id)       # text laid out before there was a picture stays, for the studio to put on
    archive_current(take_id)
    art_dir().mkdir(parents=True, exist_ok=True)
    for path in (base_path(take_id), drawn_path(take_id), thumb_path(take_id), plain_path(take_id),
                 meta_path(take_id)) + (() if waiting else (overlay_path(take_id),)):
        path.unlink(missing_ok=True)
    _atomic_write_bytes(png_path(take_id), encoded)
    _atomic_write_text(words_path(take_id), "Uploaded image.\n")


# ------------------------------------------------------------------------------------------------ uploaded pictures

POOL_ID_RE = re.compile(r"^[0-9a-f]{16}$")


def pool_dir() -> Path:
    """Every picture uploaded, kept for any take: a cover in the Artwork studio, a singer in the Storyboard."""
    return art_dir() / "uploads"


def pool_path(pool_id: str) -> Path | None:
    if not POOL_ID_RE.match(pool_id or ""):
        return None
    p = pool_dir() / f"{pool_id}.png"
    return p if p.is_file() else None


POOL_KINDS = ("upload", "portrait", "angle", "keyframe")


def _infer_pool_kind(name: str, meta_kind: str = "", is_singer: bool = False) -> str:
    if meta_kind in POOL_KINDS:
        return meta_kind
    low = (name or "").strip().lower()
    if low.startswith("keyframe ·") or low.startswith("keyframe -"):
        return "keyframe"
    if low.startswith("singer ·") or low.startswith("singer -"):
        return "angle"
    if is_singer:
        return "portrait"
    return "upload"


def _referenced_pool_map() -> tuple[dict[str, set[str]], set[str]]:
    """Scan animation settings across all takes to find every referenced `u:<pool_id>` (for safe pruning and backfill)."""
    refs: dict[str, set[str]] = {}
    singers: set[str] = set()
    anim_root = art_dir() / "anim"
    if not anim_root.is_dir():
        return refs, singers

    def mark(spec: Any, take_id: str, as_singer: bool = False) -> None:
        if isinstance(spec, str) and spec.startswith("u:"):
            pid = spec[2:].strip()
            if POOL_ID_RE.match(pid):
                refs.setdefault(pid, set()).add(take_id)
                if as_singer:
                    singers.add(pid)

    for sfile in anim_root.glob("*/settings.json"):
        tid = sfile.parent.name
        data = _read_json(sfile)
        if not isinstance(data, dict):
            continue
        for key in ("ltx_singer", "ltx_singer_2"):
            mark(data.get(key), tid, as_singer=True)
        for item in (data.get("ltx_singer_angles") or []) + (data.get("ltx_singer_photos") or []):
            mark(item, tid)
        for val in (data.get("ltx_section_pics") or {}).values():
            mark(val, tid)
        board_secs = (data.get("ltx_board") or {}).get("sections") or {}
        if isinstance(board_secs, dict):
            for sec in board_secs.values():
                if isinstance(sec, dict):
                    mark(sec.get("picture"), tid)
    # Also scan cover history metadata digests so legacy uploaded covers backfill their owning take_id.
    hist_root = art_dir() / "history"
    if hist_root.is_dir():
        for hfile in hist_root.glob("*/*.json"):
            tid = hfile.parent.name
            meta = _read_json(hfile)
            if isinstance(meta, dict):
                dig = str(meta.get("digest") or "")[:16]
                if POOL_ID_RE.match(dig):
                    refs.setdefault(dig, set()).add(tid)
    return refs, singers


def pool_users(pool_id: str) -> set[str]:
    """The takes whose video or earlier covers use this picture."""
    return _referenced_pool_map()[0].get(pool_id) or set()


def _take_title_map() -> dict[str, str]:
    try:
        from . import db
        return {str(r["id"]): str(r["title"] or "") for r in db.rows("SELECT id, title FROM takes")}
    except Exception:  # noqa: BLE001 - unit tests without DB initialized
        return {}


def add_to_pool(data: bytes, name: str = "", *, take_id: str = "", kind: str = "upload") -> str:
    """An uploaded or generated picture kept in the pool (as PNG + webp thumb + metadata sidecar); the same picture
    twice is kept once.  Returns its id."""
    if not data or len(data) > MAX_IMAGE_BYTES:
        raise ValueError("invalid image size")
    try:
        rgba = decode(data)
        encoded = png_bytes(rgba)
    except Exception as exc:  # noqa: BLE001
        raise ValueError("invalid image file") from exc
    pool_id = _sha256_bytes(encoded)[:16]
    clean_kind = kind if kind in POOL_KINDS else "upload"
    clean_tid = str(take_id or "").strip()[:64]
    d = pool_dir()
    d.mkdir(parents=True, exist_ok=True)
    png = d / f"{pool_id}.png"
    meta_p = d / f"{pool_id}.json"
    if not png.is_file():
        _atomic_write_bytes(png, encoded)
        small = shrink(rgba)
        try:
            thumb = webp_bytes(small)
        except Exception:  # noqa: BLE001 - no libwebp: a small PNG
            thumb = b""
        _atomic_write_bytes(d / f"{pool_id}.thumb", thumb or png_bytes(small))
        _atomic_write_text(meta_p, json.dumps({
            "name": (name or "")[:200], "w": int(rgba.shape[1]), "h": int(rgba.shape[0]),
            "kind": clean_kind, "take_id": clean_tid,
        }))
    else:
        os.utime(png)       # uploaded again: to the front
        meta = _read_json(meta_p) or {}
        changed = False
        if clean_tid and not meta.get("take_id"):
            meta["take_id"] = clean_tid
            changed = True
        if clean_kind != "upload" and meta.get("kind") in (None, "", "upload"):
            meta["kind"] = clean_kind
            changed = True
        if changed:
            _atomic_write_text(meta_p, json.dumps(meta))
    return pool_id


def pool_kind(pool_id: str) -> str:
    """What a picture of the pool is (POOL_KINDS); "" for one that is gone."""
    if not pool_path(pool_id):
        return ""
    meta = _read_json(pool_dir() / f"{pool_id}.json") or {}
    return _infer_pool_kind(str(meta.get("name") or ""), str(meta.get("kind") or ""))


def pool_details(pool_id: str) -> dict[str, str]:
    """What was last set about the singer in a picture of the pool (singer_details.py)."""
    return singer_details.clean((_read_json(pool_dir() / f"{pool_id}.json") or {}).get("details")) if pool_path(pool_id) else {}


def set_pool_details(pool_id: str, details: dict[str, str]) -> None:
    """Kept with the picture, for the next video the same singer is in."""
    if pool_path(pool_id):
        meta_p = pool_dir() / f"{pool_id}.json"
        _atomic_write_text(meta_p, json.dumps({**(_read_json(meta_p) or {}), "details": singer_details.clean(details)}))


def list_pool(take_titles: dict[str, str] | None = None) -> list[dict[str, Any]]:
    """The pool pictures, newest first, enriched with take_id, take_title, kind, and in_use (backfilling legacy sidecars)."""
    out = []
    if not pool_dir().is_dir():
        return out
    refs, singer_ids = _referenced_pool_map()
    titles = take_titles if take_titles is not None else _take_title_map()
    for p in sorted(pool_dir().glob("*.png"), key=lambda q: q.stat().st_mtime, reverse=True):
        if not POOL_ID_RE.match(p.stem):
            continue
        meta_p = p.with_suffix(".json")
        meta = _read_json(meta_p) or {}
        name = meta.get("name") or ""
        kind = _infer_pool_kind(name, str(meta.get("kind") or ""), is_singer=p.stem in singer_ids)
        tid = str(meta.get("take_id") or "")
        ref_tids = sorted(refs.get(p.stem) or ())
        if not tid and ref_tids:
            tid = ref_tids[0]
        if meta.get("kind") != kind or (tid and meta.get("take_id") != tid):
            meta["kind"] = kind
            if tid:
                meta["take_id"] = tid
            try:
                _atomic_write_text(meta_p, json.dumps(meta))
            except OSError:
                pass
        v = int(p.stat().st_mtime)
        out.append({
            "id": p.stem, "v": v, "name": name, "w": meta.get("w"), "h": meta.get("h"),
            "kind": kind, "take_id": tid, "take_title": titles.get(tid, "") if tid else "",
            "in_use": bool(ref_tids), "used_by": ref_tids, "details": singer_details.clean(meta.get("details")),
            "url": f"/api/art/uploads/{p.stem}.png?v={v}", "thumb": f"/api/art/uploads/{p.stem}.thumb?v={v}",
        })
    return out


def list_unused_pool_paths(*, take_id: str = "", kinds: tuple[str, ...] = ("keyframe", "angle"),
                           exclude: set[str] | None = None) -> list[Path]:
    """Return all files (.png, .thumb, .json) of unreferenced auto-generated stills (`keyframe` / `angle`) in the pool."""
    if not pool_dir().is_dir():
        return []
    allowed = {k for k in kinds if k in POOL_KINDS}
    if not allowed:
        return []
    refs, singer_ids = _referenced_pool_map()
    skip = set(exclude or ())
    found: list[Path] = []
    for p in sorted(pool_dir().glob("*.png")):
        pid = p.stem
        if not POOL_ID_RE.match(pid) or pid in refs or pid in skip:
            continue
        meta = _read_json(p.with_suffix(".json")) or {}
        kind = _infer_pool_kind(meta.get("name") or "", str(meta.get("kind") or ""), is_singer=pid in singer_ids)
        if kind not in allowed:
            continue
        if take_id and str(meta.get("take_id") or "") != take_id:
            continue
        for suffix in (".png", ".thumb", ".json"):
            cand = pool_dir() / f"{pid}{suffix}"
            if cand.is_file():
                found.append(cand)
    return found


def prune_pool_unused(*, take_id: str = "", kinds: tuple[str, ...] = ("keyframe", "angle"),
                      exclude: set[str] | None = None) -> int:
    """Remove unreferenced auto-generated stills (`keyframe` / `angle`) from the pool. Never deletes images still
    referenced by any take's animation settings, and never touches user `upload` / `portrait` images by default."""
    if not pool_dir().is_dir():
        return 0
    allowed = {k for k in kinds if k in POOL_KINDS}
    if not allowed:
        return 0
    refs, singer_ids = _referenced_pool_map()
    skip = set(exclude or ())
    removed = 0
    for p in list(pool_dir().glob("*.png")):
        pid = p.stem
        if not POOL_ID_RE.match(pid) or pid in refs or pid in skip:
            continue
        meta = _read_json(p.with_suffix(".json")) or {}
        kind = _infer_pool_kind(meta.get("name") or "", str(meta.get("kind") or ""), is_singer=pid in singer_ids)
        if kind not in allowed:
            continue
        if take_id and str(meta.get("take_id") or "") != take_id:
            continue
        if delete_from_pool(pid):
            removed += 1
    return removed


def delete_from_pool(pool_id: str) -> bool:
    if not pool_path(pool_id):
        return False
    for suffix in (".png", ".thumb", ".json"):
        (pool_dir() / f"{pool_id}{suffix}").unlink(missing_ok=True)
    return True


def info(take_id: str) -> dict[str, Any]:
    png, words = png_path(take_id), words_path(take_id)
    held = STATE.get(take_id) or {}
    cfg = llm.get_config()
    return {
        "state": held.get("state") or ("ready" if png.exists() else "none"),
        "error": held.get("error"),
        "has": png.exists(),
        "plain": plain_path(take_id).exists(),
        "has_drawn": drawn_path(take_id).exists(),
        "has_base": base_path(take_id).exists(),
        "v": int(png.stat().st_mtime) if png.exists() else None,
        "words": words.read_text(encoding="utf-8") if words.exists() else None,
        # What a picture made now starts from: this take's own art style while one is being made with it, else
        # Settings' (the page fills its "with a new prompt" box with it).
        "style": STYLE_FOR.get(take_id) or art_style(),
        "prompt": DIRECT_FOR.get(take_id) or "",
        "overlay": _read_json(overlay_path(take_id)),
        "meta": _read_json(meta_path(take_id)),
        "history": list_history(take_id),
        "history_max": MAX_HISTORY,
        "uploads": list_pool(),
        "options": OPTIONS_FOR.get(take_id),
        "capabilities": {
            "local_ready": local_ready(),
            "gemma_ready": gemma_ready(),
            "external_configured": external_api_configured(),
            "external_image_ready": external_ready(),
            "default_art_style": DEFAULT_ART_STYLE,
            # The style a picture is drawn in when nothing else is typed: Settings' art style, else the default.
            "settings_art_style": art_style(),
            "default_image_model": image_model(),
            "active_llm_model": cfg.get("model") or "",
            "active_api_url": cfg.get("api_url") or "",
            "session_local_only": llm.is_session_local_only(),
        },
    }


def shown_path(take_id: str, parent_id: str | None = None) -> tuple[str, Path] | None:
    """The picture shown for a take, and whose it is: its own, or, for a take kept inside another, always that
    take's (one made for it before this rule stays on disk, for if it is taken out again, but is not shown)."""
    owner = parent_id or take_id
    if plain_path(owner).exists():
        return None
    png = png_path(owner)
    return (owner, png) if png.exists() else None


def artist_of(take_id: str, parent_id: str | None = None) -> str:
    """The artist line on the cover a take shows (its Artwork studio text), for the tags of a file saved from it."""
    shown = shown_path(take_id, parent_id)
    owners = [shown[0]] if shown else [take_id]
    for owner in owners:
        overlay = _read_json(overlay_path(owner)) or {}
        for layer in overlay.get("layers") or []:
            if isinstance(layer, dict) and layer.get("role") == "artist" and layer.get("visible", True) is not False:
                text = " ".join(str(layer.get("text") or "").split())
                if text:
                    return text[:200]
    return ""


def url_for(take_id: str, parent_id: str | None = None) -> str | None:
    """Where the page finds the picture shown for a take: as shown_path, in two looks at the disk rather than
    four, since the take lists ask it of every card on every poll."""
    folder = os.fspath(art_dir())
    owner = parent_id or take_id       # a take kept inside another shows that take's picture, always
    if os.path.exists(os.path.join(folder, f"{owner}.plain")):
        return None
    try:
        made = os.stat(os.path.join(folder, f"{owner}.png")).st_mtime
    except OSError:
        return None
    return f"/api/takes/{owner}/art.png?v={int(made)}"


def busy(take_id: str) -> bool:
    return (STATE.get(take_id) or {}).get("state") in ("queued", "writing", "drawing", "cutting")


def forget(take_id: str) -> None:
    """A deleted take's picture goes with it."""
    STATE.pop(take_id, None)
    OPTIONS_FOR.pop(take_id, None)
    for path in (png_path(take_id), base_path(take_id), overlay_path(take_id), meta_path(take_id),
                 drawn_path(take_id), words_path(take_id), plain_path(take_id), thumb_path(take_id)):
        path.unlink(missing_ok=True)
    shutil.rmtree(history_dir(take_id), ignore_errors=True)
    shutil.rmtree(art_dir() / "anim" / take_id, ignore_errors=True)   # its music videos (animation.py)


def to_default(take_id: str) -> None:
    """Back to the default background: the picture goes, and stays gone (the take inside another shows none either).
    The picture it had moves into the take's previous covers, and those are kept, so it can be brought back."""
    archive_current(take_id)
    STATE.pop(take_id, None)
    OPTIONS_FOR.pop(take_id, None)
    for path in (png_path(take_id), base_path(take_id), overlay_path(take_id), meta_path(take_id),
                 drawn_path(take_id), words_path(take_id), plain_path(take_id), thumb_path(take_id)):
        path.unlink(missing_ok=True)
    art_dir().mkdir(parents=True, exist_ok=True)
    plain_path(take_id).touch()


# ------------------------------------------------------------------ who does what
def gemma_ready() -> bool:
    """Gemma is on the engine (the Lyric drafts install option), with the node that runs it."""
    return bool((engine_options() or {}).get("lyrics"))


def external_api_configured() -> bool:
    """Whether an external LLM/image endpoint is configured (API URL + key, or a local server URL)."""
    cfg = llm.get_config()
    url = (cfg.get("api_url") or "").strip().lower()
    if not url:
        return False
    if (cfg.get("api_key") or "").strip():
        return True
    return any(host in url for host in ("localhost", "127.0.0.1", "host.docker.internal"))


def external_describes() -> bool:
    """Whether the external LLM can be asked for an image prompt: it is set up, and not paused for this session.  Which
    LLM writes the lyrics (llm.provider) has no say in it, as it has none in who draws."""
    return not llm.is_session_local_only() and (llm.is_external_enabled() or external_api_configured())


def describer() -> str:
    """Who writes the image prompt: "gemma" (Gemma on the engine), "external" (the external LLM) or "take" (no LLM:
    a description made from the take itself).  The default, "auto", is Gemma where it is installed (and quick: not
    ComfyUI's on a Mac, see gemma_slow) and the take otherwise; so is anything else on file ("same", an earlier name).  The external LLM chosen but not there (not
    set up, local for this session, or failed in the last two minutes) falls back to Gemma where it is installed,
    else the take.  Gemma chosen but not there falls back to the take."""
    chosen = (get_setting("art.words", "auto") or "auto").strip().lower()
    if chosen == "take":
        return "take"
    if chosen == "external":
        if external_describes() and not external_words_failed():
            return "external"
    if chosen != "local" and gemma_slow():
        return "take"
    return "gemma" if gemma_ready() else "take"


def resolve_describer(opts: dict[str, Any] | None = None) -> str:
    """Per-request describer override (Artwork Studio), falling back to Settings' describer() when unset."""
    chosen = ((opts or {}).get("describer") or "").strip().lower()
    if not chosen or chosen == "auto":
        return describer()
    if chosen == "take":
        return "take"
    if chosen == "local":
        return "gemma" if gemma_ready() else "take"
    if chosen == "external":
        if external_api_configured():
            return "external"
        return "gemma" if gemma_ready() else "take"
    return describer()


# ------------------------------------------------------------------ the image prompt
# Gemma (or the external LLM) is asked for the image prompt as a person would ask Gemini for one: the song's title,
# an album art style, the song's style and its words, and "create an image prompt" from them.  Its reply is drawn
# as it is: the model has turned the song into things to see, which klein can draw, where klein given the song
# itself letters the title and the words onto a printed sleeve and puts its singers in it.
DEFAULT_ART_STYLE = ("Abstract surrealistic design reminiscent of Hipgnosis album covers from the 1970s/1980s. "
                     "No text or people to be rendered")
# Asked only for the image prompt, Gemma took "abstract" in the art style at its word and wrote of swirling shapes and
# stylised forms, which klein drew as a flat, illustrated sleeve.  Asked for a staged photograph of real objects it
# named the song's things and their light, and klein drew them for real, but as a barbershop still life; asked as
# well for one impossible idea standing for the song, it made a surreal scene of them.
# Asked for one impossible idea, it made Dali's kind of picture (objects floating in a dream sky, glowing foam): Hipgnosis
# is plainer, real things in a strange place or arrangement, photographed as if it really happened.
PROMPT_BRIEF = ("Build the picture around one unexpected twist on an everyday scene that stands for the song, as "
                "Hipgnosis covers do: real things in a strange place or arrangement, photographed plainly as if it "
                "really happened. "
                "Describe a staged photograph of real objects: name each object, what it is made of, where it stands, "
                "the sky and the light, and how it is photographed.")
# Used in place of PROMPT_BRIEF whenever the user enters a custom art style (in Settings or per-take) so the
# hidden Hipgnosis everyday-object brief never overrides what they asked for.
CUSTOM_STYLE_BRIEF = ("Follow the album art style above faithfully. Describe a vivid, concrete visual scene — "
                      "the subjects, setting, lighting, composition, and mood — without forcing unrelated objects.")
PROMPT_LINES = 50               # the most lines of the words given: enough for a song, not a whole libretto


def own_words() -> str:
    """The words Settings put at the start of every image prompt an LLM writes ("salt marsh, overcast"), tidied: no
    spaces or punctuation left trailing."""
    text = re.sub(r"\s+", " ", get_setting("art.prompt", "") or "").strip()
    return text.rstrip(" ,.;:-\u2013\u2014").strip()


def own_prompt_mode() -> str:
    """How Settings' `art.prompt` is applied: "prefix" (starts the LLM's image prompt) or "replace" (drawn directly
    in place of `art.style` and the LLM)."""
    mode = (get_setting("art.prompt_mode", "prefix") or "prefix").strip().lower()
    return "replace" if mode == "replace" else "prefix"


def own_prompt_replaces() -> bool:
    """Whether Settings' `art.prompt` replaces the LLM and `art.style` directly."""
    return own_prompt_mode() == "replace" and bool(own_words())


def with_own_words(prompt: str) -> str:
    """The image prompt led by the words from Settings, joined as one list: "salt marsh, overcast, a barber chair
    ...".  A capital starting the prompt's first word is lowered to run on; an acronym ("NASA") keeps its capitals."""
    words = own_words()
    if not words:
        return prompt
    rest = prompt.lstrip()
    if len(rest) > 1 and rest[0].isupper() and (rest[1].islower() or rest[1] == " ") and not rest.startswith("I "):
        rest = rest[0].lower() + rest[1:]
    return f"{words}, {rest}"


TITLE_OVER = 0.2               # how often the title goes over the picture instead of in a border
TITLE_BANDS = ("top band", "bottom band")
TITLE_CORNERS = ("top left", "top centre", "top right", "bottom left", "bottom centre", "bottom right")
VALID_TITLE_POSITIONS = frozenset({"off", "auto", *TITLE_BANDS, *TITLE_CORNERS})
# The sleeve: the photograph framed by a thin dark line inside a wide off-white border, deeper on one side, where the
# title is set, as on many 1970s sleeves.  The 9B tended to box the title in a panel of its own inside the band; told
# the band is plain it did so less often.
TITLE_BAND = ('The photograph is printed inside a wide off-white border, as on a 1970s album sleeve, with a thin dark '
              'line framing the photograph: an even margin on three sides and a deeper band along the {side}. In that '
              'band, centred, the title "{text}" in bold sans-serif letters, in a dark colour taken from the '
              'photograph. The band is plain, with no box or line around the title.')
# FIBO 2.0 turned the thin dark line into heavy bars, and still boxed the title however plainly the band was said to
# be plain; with a hairline edge it lettered the title twice.  With no line at all, and the title said to be printed
# on the paper, it set the title once, on the side asked, with no box (in all of a test of ten).
TITLE_BAND_FIBO = ('The photograph is printed inside a wide off-white border, as on a 1970s album sleeve: an even margin '
                   'on three sides and a deeper margin along the {side}. On that off-white margin, centred, the title '
                   '"{text}" is printed directly on the paper in bold sans-serif letters, in a dark colour taken from '
                   'the photograph.')
# Over the picture: asked for nothing about its colour klein lettered in clean, pure white, which sat on the picture
# like a caption, so a muted colour from the picture, worn as print on an old sleeve is.
TITLE_ON_PICTURE = ('{where}, the title "{text}" in bold sans-serif letters, in a muted colour taken from the picture, '
                    'with the slightly worn look of print on an old sleeve.')


def title_at(take: dict, opts: dict[str, Any] | None = None) -> str | None:
    """Where the song's title is lettered, when Settings or request options ask for it: mostly in a band of an
    off-white border at the top or the bottom ("top band", "bottom band"), and about one in five (TITLE_OVER) over
    the picture itself, at a corner or centred along the top or the bottom ("top left" ... "bottom right")."""
    if opts and opts.get("title_on_cover") is not None:
        pos = str(opts["title_on_cover"]).strip().lower()
        title_str = (opts.get("title_text") or "").strip() or lettered_title(take)
        if pos == "off" or not title_str:
            return None
        if pos == "auto":
            return random.choice(TITLE_CORNERS if random.random() < TITLE_OVER else TITLE_BANDS)
        if pos in TITLE_BANDS or pos in TITLE_CORNERS:
            return pos
        return None
    if (get_setting("art.title", "off") or "off").strip().lower() != "on" or not lettered_title(take):
        return None
    return random.choice(TITLE_CORNERS if random.random() < TITLE_OVER else TITLE_BANDS)


def lettered_title(take: dict) -> str:
    """The title lettered on the cover: the song's title as the user wrote it, an artist's or a corpus's name in it
    included, since that is their choice.  The description and the scene still leave those names out
    (clean_cover_title), so nothing is drawn after a real band.  Nothing for an untitled take."""
    title = song_title(take.get("title") or "")
    return "" if title.lower() == "untitled" else title


def title_clear_space(at: str | None) -> str:
    """The part of the picture the LLM is asked to keep clear for a title lettered over it ("the top left corner",
    "the bottom"); nothing for a title in the border's band, which is off the picture."""
    if not at or at.endswith(" band"):
        return ""
    side, _, across = at.partition(" ")
    return f"the {side}" if across == "centre" else f"the {at} corner"


def with_title(prompt: str, title: str, at: str, opts: dict[str, Any] | None = None) -> str:
    """The image prompt with the song's title lettered on the cover, bold as Hipgnosis lettered theirs, in capitals or
    in small letters, either at random: in the border's band (at "top band" or "bottom band"), or over the picture
    (at "top left" and the like).  klein copies the case of what it is given in quotes rather than a "capital
    letters" asked for, so the title is given in the case wanted."""
    text = title.upper() if random.random() < 0.5 else title.lower()
    if at.endswith(" band"):
        use_fibo = draws_with_fibo(opts) if opts else draws_with_fibo()
        band = TITLE_BAND_FIBO if use_fibo else TITLE_BAND
        line = band.format(side=at.removesuffix(" band"), text=text)
    else:
        side, _, across = at.partition(" ")
        where = f"At the {side} of the picture, centred" if across == "centre" else f"At the {at} of the picture"
        line = TITLE_ON_PICTURE.format(where=where, text=text)
    return f"{prompt.rstrip()}\n\n{line}"


def draws_with_fibo(opts: dict[str, Any] | None = None) -> bool:
    """The picture is to be drawn by FIBO 2.0 on this PC, so its prompt is worded for FIBO."""
    if opts:
        return resolve_drawer(opts) == "local" and resolve_klein_size(opts) == "fibo2"
    return drawer() == "local" and klein_size() == "fibo2"


def with_wear(prompt: str) -> str:
    """An image prompt for a sleeve that has been played: about three in ten (is_well_worn) get a little wear."""
    return f"{prompt.rstrip()}\n\n{KLEIN_WORN}"


# An art style typed for one picture (Make a new picture with a new prompt -> art style mode), by take: used in
# place of Settings' for that picture only, and dropped when the take's next picture starts without one.
STYLE_FOR: dict[str, str] = {}
# A literal image prompt typed for one picture (Make a new picture with a new prompt -> direct mode), by take:
# sent straight to the image model as written, skipping the LLM, art style, Settings' own prompt, and sleeve wear.
DIRECT_FOR: dict[str, str] = {}
# Fine-tune options held for a take's picture request (Artwork Studio).
OPTIONS_FOR: dict[str, dict[str, Any]] = {}
STYLE_MAX = 4000


def art_style(take_id: str | None = None) -> str:
    """The album art style: the one typed for this take's picture, else Settings', else the default."""
    own = STYLE_FOR.get(take_id or "")
    if own:
        return own
    return (get_setting("art.style", "") or "").strip() or DEFAULT_ART_STYLE


def is_default_style(take_id: str | None = None) -> bool:
    """Whether this take's picture is using the built-in Hipgnosis default art style."""
    return art_style(take_id) == DEFAULT_ART_STYLE


def song_words(lyrics: str, limit: int = PROMPT_LINES) -> str:
    """The words as written, section headings and the blank lines between sections kept, up to `limit` lines that
    are not blank.  Cue lines (starting %) are left out."""
    out: list[str] = []
    kept = 0
    for line in (lyrics or "").splitlines():
        line = line.rstrip()
        if line.lstrip().startswith("%"):
            continue
        if not line.strip():
            if out and out[-1]:
                out.append("")
            continue
        if kept >= limit:
            break
        out.append(line.strip())
        kept += 1
    return "\n".join(out).strip()


def description_request(take: dict, title_at: str | None = None, opts: dict[str, Any] | None = None) -> str:
    """What Gemma or the external LLM is asked: an image prompt from the title, the art style, the song's style and
    its words.  title_at: where the title is to be lettered (title_at()); over the picture, that part is kept clear.
    opts: optional Artwork Studio overrides for style, direction, and which take fields to include."""
    parts = ["create an image prompt for an album cover based on the following criteria:"]
    if opts is None:
        title = clean_cover_title(take)
        if title:
            parts.append(f"Song title: {title}")
        parts.append(f"Album art style: {art_style(take.get('id'))}")
        style = clean_cover_style(take.get("style") or "", take)
        if style:
            parts.append(f"Song style: {style}")
        words = song_words(take.get("lyrics") or "")
        if words:
            parts.append(f"Lyrics:\n\n{words}")
        parts.append(PROMPT_BRIEF if is_default_style(take.get("id")) else CUSTOM_STYLE_BRIEF)
    else:
        use_default = opts.get("use_default_style") is not False
        include_title = opts.get("include_title") is not False
        include_song_style = opts.get("include_song_style") is not False
        include_lyrics = opts.get("include_lyrics") is not False
        custom_style = (opts.get("style") or "").strip()
        extra_prompt = (opts.get("prompt") or "").strip()

        if include_title:
            title = clean_cover_title(take)
            if title:
                parts.append(f"Song title: {title}")
        if custom_style:
            parts.append(f"Album art style: {custom_style}")
            brief = PROMPT_BRIEF if (use_default and custom_style == DEFAULT_ART_STYLE) else CUSTOM_STYLE_BRIEF
        elif use_default:
            resolved_style = art_style(take.get("id"))
            parts.append(f"Album art style: {resolved_style}")
            brief = PROMPT_BRIEF if resolved_style == DEFAULT_ART_STYLE else CUSTOM_STYLE_BRIEF
        else:
            brief = CUSTOM_STYLE_BRIEF
        if include_song_style:
            style = clean_cover_style(take.get("style") or "", take)
            if style:
                parts.append(f"Song style: {style}")
        if include_lyrics:
            words = song_words(take.get("lyrics") or "")
            if words:
                parts.append(f"Lyrics:\n\n{words}")
        if extra_prompt:
            parts.append(f"Additional visual direction: {extra_prompt}")
        parts.append(brief)
    clear = title_clear_space(title_at)
    if clear:
        parts.append(f"Keep {clear} of the picture clear and uncluttered for the song's title, which is the only "
                     "lettering on the cover.")
    parts.append("Reply with the image prompt only.")
    return "\n\n".join(parts)


def words_by_engine() -> bool:
    """Whether the description needs the engine (Gemma)."""
    return describer() == "gemma"


COMMON_TERMS = {
    "a", "an", "and", "or", "in", "on", "at", "to", "for", "with", "by", "from", "of", "is", "it",
    "pop", "rock", "folk", "jazz", "soul", "blues", "punk", "disco", "metal", "country", "rap",
    "r&b", "ambient", "indie", "electronic", "dance", "classical", "acoustic", "electric", "vocal",
    "vocals", "male", "female", "slow", "fast", "song", "music", "style", "track", "sound", "band",
    "artist", "album", "cover", "voice", "lead", "guitar", "bass", "drums", "piano", "synth", "strings",
    "tempo", "key", "bpm", "major", "minor", "groove", "beat", "harmonies", "harmony", "rhythm",
}


def song_title(title: str) -> str:
    """The song's own title: a take made from another carries what was done after a dot ("· sung again")."""
    return (title or "").split(" \u00b7 ")[0].strip() or "Untitled"


def take_triggers(take: dict | None = None) -> set[str]:
    """All known corpus/identity trigger words and artist names that should be kept out of image prompts."""
    triggers: set[str] = set()

    # 1. Triggers and names from all registered identities/corpora in the database
    try:
        from . import db
        for r in db.rows("SELECT name, trigger_word FROM identities"):
            if r.get("trigger_word"):
                w = r["trigger_word"].strip()
                if w:
                    triggers.add(w)
            if r.get("name"):
                n = r["name"].strip()
                if n:
                    triggers.add(n)
    except Exception:
        pass

    # 2. Triggers and titles from installed LoRAs on disk
    try:
        from . import loras
        folder = loras.folder()
        if folder and folder.is_dir():
            for txt_file in folder.glob("*.txt"):
                try:
                    note = loras.note_for(txt_file.with_suffix(".safetensors"))
                    if note.get("trigger"):
                        w = note["trigger"].strip()
                        if w:
                            triggers.add(w)
                    if note.get("title"):
                        t = note["title"].strip()
                        if t:
                            triggers.add(t)
                except Exception:
                    pass
    except Exception:
        pass

    # 3. From the given take specifically
    if take:
        for key in ("style_lora", "voice_lora"):
            val = take.get(key)
            if val and isinstance(val, str):
                stem = val.removesuffix(".safetensors").strip()
                if stem:
                    triggers.add(stem)
        for key in ("identity_id", "persona_id"):
            val = take.get(key)
            if val and isinstance(val, str):
                try:
                    from . import db
                    row = db.one("SELECT name, trigger_word FROM identities WHERE id = ?", (val,))
                    if row:
                        if row.get("trigger_word"):
                            triggers.add(row["trigger_word"].strip())
                        if row.get("name"):
                            triggers.add(row["name"].strip())
                except Exception:
                    pass
        if take.get("lora_trigger"):
            triggers.add(str(take["lora_trigger"]).strip())

    return {t for t in triggers if len(t) >= 2 and t.lower() not in COMMON_TERMS}


def clean_cover_style(style: str, take: dict | None = None) -> str:
    """Strip known corpus trigger words and artist names from the style description."""
    if not style:
        return ""
    triggers = take_triggers(take)
    if not triggers:
        return style.strip()

    lower_triggers = {t.lower() for t in triggers}
    tags = [t.strip() for t in style.split(",") if t.strip()]
    filtered_tags = []

    for tag in tags:
        if tag.lower() in lower_triggers:
            continue
        cleaned_tag = tag
        for trig in sorted(triggers, key=len, reverse=True):
            cleaned_tag = re.sub(rf"\b{re.escape(trig)}\b", "", cleaned_tag, flags=re.IGNORECASE).strip()
        cleaned_tag = re.sub(r"\(\s*\)|\[\s*\]", "", cleaned_tag).strip()
        cleaned_tag = re.sub(r"\s+", " ", cleaned_tag).strip(" -:–—")
        if cleaned_tag and cleaned_tag.lower() not in lower_triggers:
            filtered_tags.append(cleaned_tag)

    result = ", ".join(filtered_tags)
    result = re.sub(r"\s*,\s*", ", ", result)
    result = re.sub(r",(\s*,)+", ", ", result)
    return result.strip(" ,")


def clean_cover_title(take: dict) -> str:
    """The song's title for the cover, with corpus trigger words and artist names stripped out."""
    title = song_title(take.get("title") or "")
    if not title or title.lower() == "untitled":
        return ""
    triggers = take_triggers(take)
    if not triggers:
        return title

    lower_triggers = {t.lower() for t in triggers}
    if title.lower() in lower_triggers:
        return ""

    cleaned = title
    for trig in sorted(triggers, key=len, reverse=True):
        cleaned = re.sub(rf"^{re.escape(trig)}\s*[-:–—]\s*", "", cleaned, flags=re.IGNORECASE).strip()
        cleaned = re.sub(rf"\b{re.escape(trig)}\b", "", cleaned, flags=re.IGNORECASE).strip()

    cleaned = re.sub(r"\(\s*\)|\[\s*\]", "", cleaned).strip()
    cleaned = re.sub(r"\s+", " ", cleaned).strip(" -:–—")
    if not cleaned or cleaned.lower() == "untitled" or cleaned.lower() in lower_triggers:
        return ""
    return cleaned


def clean_prompt_text(text: str, take: dict | None = None) -> str:
    """Strip known corpus trigger words and artist names from prompt or description prose."""
    if not text:
        return ""
    triggers = take_triggers(take)
    if not triggers:
        return text
    cleaned = text
    for trig in sorted(triggers, key=len, reverse=True):
        cleaned = re.sub(rf"\b{re.escape(trig)}\b", "", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"\(\s*\)|\[\s*\]", "", cleaned)
    cleaned = re.sub(r"  +", " ", cleaned)
    cleaned = re.sub(r",\s*,+", ", ", cleaned)
    return cleaned.strip()


HIPGNOSIS_PREFIX_RE = re.compile(
    r"^Create an image in the shape of (?:a well[- ]worn |an )?album cover in the style of Hipgnosis "
    r"\(the UK art design group\) that uses the following as its inspiration.*?:",
    re.IGNORECASE | re.DOTALL
)


def is_well_worn(take: dict | None = None) -> bool:
    """Around 30% of covers are given vintage well-worn sleeve textures; the rest stay pristine."""
    if take and isinstance(take.get("seed"), (int, float)):
        try:
            return (int(take["seed"]) % 10) < 3
        except (ValueError, TypeError):
            pass
    import random
    return random.random() < 0.30


def album_cover_prefix(well_worn: bool = False, style: str | None = None) -> str:
    qualifier = "a well worn " if well_worn else "an "
    if style:
        # An art style typed for this picture takes the place of the house style.
        return (f"Create an image in the shape of {qualifier}album cover in this style: {style.strip()}\n"
                "Use the following as its inspiration:")
    return (
        f"Create an image in the shape of {qualifier}album cover in the style of Hipgnosis "
        "(the UK art design group) that uses the following as its inspiration. "
        "Do not use the name Hipgnosis in the image; "
        "the image should only be influenced by that design group, not made to look like it was created by them:"
    )


def take_description(take: dict, scene: str | None = None, well_worn: bool | None = None,
                     opts: dict[str, Any] | None = None) -> str:
    """An album cover prompt in the style of Hipgnosis, built from the song's title, style and a visual scene.
    With no scene given (nothing wrote one), the scene is made from the take itself (`artscene`): a title and
    style tags alone gave klein nothing to draw but a landscape."""
    if opts is None:
        title = clean_cover_title(take)
        style = clean_cover_style(take.get("style") or "", take) or config.DEFAULT_STYLE
        if scene is None:
            scene = artscene.take_scene(title, style, take.get("lyrics") or "")
        worn = is_well_worn(take) if well_worn is None else well_worn
        parts = [
            f"{album_cover_prefix(worn, STYLE_FOR.get(take.get('id') or ''))}\n"
        ]
        if title:
            parts.append(f"Song title: {title}\n")
        parts.append(f'cover style:\n"{style}"')
        if scene:
            clean_scene = clean_prompt_text(scene.strip(), take)
            clean_scene = re.sub(r",?\s*(?:designed by|created by|in the style of|by)?\s*(?:hipgnosis|hignosis)\b", "", clean_scene, flags=re.IGNORECASE)
            clean_scene = re.sub(r"  +", " ", clean_scene).strip()
            if clean_scene:
                parts.append(f'\nvisual scene:\n"{clean_scene}"')
        return "\n".join(parts)

    use_default = opts.get("use_default_style") is not False
    include_title = opts.get("include_title") is not False
    include_song_style = opts.get("include_song_style") is not False
    include_lyrics = opts.get("include_lyrics") is not False
    custom_style = (opts.get("style") or "").strip()
    extra_prompt = (opts.get("prompt") or "").strip()

    title = clean_cover_title(take) if include_title else ""
    raw_style = clean_cover_style(take.get("style") or "", take) if include_song_style else ""
    style = raw_style or (config.DEFAULT_STYLE if include_song_style else "")
    lyrics = (take.get("lyrics") or "") if include_lyrics else ""
    if scene is None:
        scene = artscene.take_scene(title, style, lyrics)
    clean_scene = clean_prompt_text((scene or "").strip(), take)
    clean_scene = re.sub(r",?\s*(?:designed by|created by|in the style of|by)?\s*(?:hipgnosis|hignosis)\b", "",
                         clean_scene, flags=re.IGNORECASE)
    clean_scene = re.sub(r"  +", " ", clean_scene).strip()

    if not use_default:
        direct_parts = [p for p in (extra_prompt, custom_style, clean_scene) if p]
        return ". ".join(p.rstrip(".") for p in direct_parts if p) + ("." if direct_parts else "")

    worn = is_well_worn(take) if well_worn is None else well_worn
    style_for_prefix = custom_style or STYLE_FOR.get(take.get("id") or "")
    parts = [f"{album_cover_prefix(worn, style_for_prefix)}\n"]
    if title:
        parts.append(f"Song title: {title}\n")
    if style:
        parts.append(f'cover style:\n"{style}"')
    if extra_prompt:
        parts.append(f'\nvisual direction:\n"{clean_prompt_text(extra_prompt, take)}"')
    if clean_scene:
        parts.append(f'\nvisual scene:\n"{clean_scene}"')
    return "\n".join(parts)


def image_model() -> str:
    chosen = (get_setting("art.model", "") or "").strip()
    if chosen:
        return chosen
    return DEFAULT_GEMINI_MODEL if _is_gemini(llm.get_config()["api_url"]) else DEFAULT_OPENAI_MODEL


def resolve_image_model(opts: dict[str, Any] | None = None) -> str:
    chosen = ((opts or {}).get("image_model") or "").strip()
    return chosen or image_model()


def klein_size() -> str | None:
    """Which klein draws here: "4b" (the default), "9b", "flux3" (FLUX 3 Image Klein) or "fibo2" (FIBO 2.0, not a
    klein but drawn in its place), as Settings ask where
    that one is installed, else another, the 9B first; "auto" takes the 9B where its files are there.  The 4B is
    the default, so the others draw only once chosen, even where their files are in place.  None when the engine
    has not said."""
    have = (engine_options() or {}).get("klein") or {}
    chosen = (get_setting("art.klein", "4b") or "4b").strip().lower()
    if chosen in have:
        return chosen
    return next((size for size in ("9b", "4b", "flux3", "fibo2") if size in have), None)


def resolve_klein_size(opts: dict[str, Any] | None = None) -> str | None:
    chosen = ((opts or {}).get("klein_model") or "").strip().lower()
    if not chosen:
        return klein_size()
    have = (engine_options() or {}).get("klein") or {}
    if chosen in have:
        return chosen
    return next((size for size in ("9b", "4b", "flux3", "fibo2") if size in have), None)


def klein_files() -> tuple[str, str]:
    """The klein model and text encoder the picture is drawn with."""
    size = klein_size()
    if size:
        model, encoder = (engine_options() or {})["klein"][size]
        return model, encoder
    return config.PICTURE_MODEL, config.PICTURE_TEXT


def flux2_ref_ready() -> bool:
    """Whether FLUX.2 Klein (9B or 4B) with ComfyUI ReferenceLatent is available for consistent angle/keyframe edits."""
    opts = engine_options() or {}
    if opts.get("flux2_ref"):
        return True
    have = opts.get("klein") or {}
    return any(k in have for k in ("9b", "4b"))


def flux2_ref_files() -> tuple[str, str] | None:
    """Return (unet, text_encoder) for FLUX.2 Klein reference-guided generation, preferring 9B over 4B."""
    have = (engine_options() or {}).get("klein") or {}
    for size in ("9b", "4b"):
        if size in have:
            return tuple(have[size])
    return None


def reference_picture_graph(description: str, ref_images: list[str], seed: int, prefix: str,
                            width: int = 1024, height: int = 1024) -> dict:
    """FLUX.2 Klein (9B preferred, else 4B) with chained ReferenceLatent conditioning so generated camera angles
    and section keyframes strictly preserve the singer's likeness/attire and/or the cover's surroundings and style."""
    pair = flux2_ref_files()
    if not pair:
        raise RuntimeError("FLUX.2 Klein (4B or 9B) is required for reference-anchored image generation")
    model, encoder = pair
    w = max(512, min(1280, (int(width) // 16) * 16))
    h = max(512, min(1280, (int(height) // 16) * 16))
    g: dict[str, dict[str, Any]] = {
        "1": {"class_type": "UNETLoader", "inputs": {"unet_name": model, "weight_dtype": "default"}},
        "2": {"class_type": "CLIPLoader", "inputs": {"clip_name": encoder, "type": "flux2"}},
        "3": {"class_type": "VAELoader", "inputs": {"vae_name": config.PICTURE_VAE}},
        "4": {"class_type": "CLIPTextEncode", "inputs": {"clip": ["2", 0], "text": description}},
        "5": {"class_type": "ConditioningZeroOut", "inputs": {"conditioning": ["4", 0]}},
    }
    pos_ref: list[Any] = ["4", 0]
    neg_ref: list[Any] = ["5", 0]
    for idx, img_name in enumerate(ref_images[:3]):
        if not img_name:
            continue
        li, sc, enc, rp, rn = f"r{idx}l", f"r{idx}s", f"r{idx}e", f"r{idx}p", f"r{idx}n"
        g[li] = {"class_type": "LoadImage", "inputs": {"image": img_name}}
        g[sc] = {"class_type": "ImageScaleToTotalPixels", "inputs": {
            "image": [li, 0], "upscale_method": "lanczos", "megapixels": 1.0, "resolution_steps": 16,
        }}
        g[enc] = {"class_type": "VAEEncode", "inputs": {"pixels": [sc, 0], "vae": ["3", 0]}}
        g[rp] = {"class_type": "ReferenceLatent", "inputs": {"conditioning": pos_ref, "latent": [enc, 0]}}
        g[rn] = {"class_type": "ReferenceLatent", "inputs": {"conditioning": neg_ref, "latent": [enc, 0]}}
        pos_ref = [rp, 0]
        neg_ref = [rn, 0]
    g["6"] = {"class_type": "EmptyFlux2LatentImage", "inputs": {"width": w, "height": h, "batch_size": 1}}
    g["7"] = {"class_type": "Flux2Scheduler", "inputs": {"steps": LOCAL_STEPS, "width": w, "height": h}}
    g["8"] = {"class_type": "KSamplerSelect", "inputs": {"sampler_name": "euler"}}
    g["9"] = {"class_type": "RandomNoise", "inputs": {"noise_seed": int(seed)}}
    g["10"] = {"class_type": "CFGGuider", "inputs": {"model": ["1", 0], "positive": pos_ref, "negative": neg_ref, "cfg": 1.0}}
    g["11"] = {"class_type": "SamplerCustomAdvanced", "inputs": {"noise": ["9", 0], "guider": ["10", 0],
                                                                 "sampler": ["8", 0], "sigmas": ["7", 0],
                                                                 "latent_image": ["6", 0]}}
    g["12"] = {"class_type": "VAEDecode", "inputs": {"samples": ["11", 0], "vae": ["3", 0]}}
    g["13"] = {"class_type": "SaveImage", "inputs": {"images": ["12", 0], "filename_prefix": prefix}}
    return g


def resolve_klein_files(opts: dict[str, Any] | None = None) -> tuple[str, str]:
    if not ((opts or {}).get("klein_model") or "").strip():
        return klein_files()
    size = resolve_klein_size(opts)
    if size:
        model, encoder = (engine_options() or {})["klein"][size]
        return model, encoder
    return config.PICTURE_MODEL, config.PICTURE_TEXT


def klein_name() -> str:
    size = klein_size()
    if size == "flux3":
        return "FLUX 3 klein"
    if size == "fibo2":
        return "FIBO 2.0"
    return f"FLUX.2 klein {size.upper()}" if size else "FLUX.2 klein"


def resolve_klein_name(opts: dict[str, Any] | None = None) -> str:
    if not ((opts or {}).get("klein_model") or "").strip():
        return klein_name()
    size = resolve_klein_size(opts)
    if size == "flux3":
        return "FLUX 3 klein"
    if size == "fibo2":
        return "FIBO 2.0"
    return f"FLUX.2 klein {size.upper()}" if size else "FLUX.2 klein"


def local_ready() -> bool:
    """FLUX.2 klein is on the engine (chosen at install), with the nodes to run it."""
    return bool((engine_options() or {}).get("pictures"))


def _external_key() -> tuple:
    cfg = llm.get_config()
    return (cfg.get("api_url") or "", image_model(), (cfg.get("api_key") or "")[-6:])


def external_ready() -> bool:
    """The external provider is set up, with a key, and lists the image model asked for (checked now and then,
    in the background: until it has been, it counts as not there)."""
    if llm.is_session_local_only():
        return False
    cfg = llm.get_config()
    if not (cfg.get("api_key") or "").strip() or not (cfg.get("api_url") or "").strip():
        return False
    held = _EXTERNAL.get(_external_key())
    return bool(held and held[0])


async def check_external(force: bool = False) -> bool:
    """Ask the provider's model list whether it has the image model; remembered for some hours."""
    cfg = llm.get_config()
    key = _external_key()
    held = _EXTERNAL.get(key)
    if held and not force and time.time() - held[1] < EXTERNAL_RECHECK:
        return held[0]
    if not (cfg.get("api_key") or "").strip() or not (cfg.get("api_url") or "").strip():
        _EXTERNAL[key] = (False, time.time())
        return False
    model = image_model()
    try:
        async with httpx.AsyncClient(timeout=20) as client:
            if _is_gemini(cfg["api_url"]):
                resp = await client.get("https://generativelanguage.googleapis.com/v1beta/models",
                                        params={"pageSize": 1000}, headers={"x-goog-api-key": cfg["api_key"]})
                names = [m.get("name", "").split("/")[-1] for m in resp.json().get("models", [])] if resp.status_code == 200 else []
            else:
                url = cfg["api_url"].strip().rstrip("/")
                url = url[: -len("/chat/completions")] if url.endswith("/chat/completions") else url
                resp = await client.get(url + "/models", headers={"Authorization": f"Bearer {cfg['api_key']}"})
                names = [m.get("id", "") for m in (resp.json().get("data") or [])] if resp.status_code == 200 else []
        found = model in names
    except Exception as exc:  # noqa: BLE001
        log.info("could not ask the provider for its image models: %s", exc)
        held = _EXTERNAL.get(key)
        return bool(held and held[0])
    if (not held) or held[0] != found:
        log.info("The external provider %s the image model %s", "has" if found else "does not list", model)
    _EXTERNAL[key] = (found, time.time())
    return found


def drawer() -> str | None:
    """Who draws: "local" (FLUX.2 klein on the engine), "external" (the provider's image model), or None when
    neither is there.  Settings can ask for one; left to choose, this PC is preferred, as it costs nothing.
    If external drawing fails or is not ready, falls back to local FLUX.2 klein if available."""
    chosen = (get_setting("art.drawer", "auto") or "auto").strip().lower()
    if chosen in ("local", "auto") and local_ready():
        return "local"
    if chosen in ("external", "auto"):
        if external_draw_failed() and local_ready():
            return "local"
        if external_ready():
            return "external"
        if chosen == "external" and local_ready():
            return "local"
    return None


def resolve_drawer(opts: dict[str, Any] | None = None) -> str | None:
    """Per-request drawer override (Artwork Studio), falling back to Settings' drawer() when unset."""
    chosen = ((opts or {}).get("drawer") or "").strip().lower()
    if not chosen or chosen == "auto":
        return drawer()
    if chosen == "local":
        return "local" if local_ready() else None
    if chosen == "external":
        return "external" if external_api_configured() else None
    return drawer()


def words_passed_over() -> str | None:
    """Why the external LLM, chosen in Settings to describe pictures, is not asked this time; None when it is
    asked or was not chosen."""
    if (get_setting("art.words", "auto") or "auto").strip().lower() != "external":
        return None
    if llm.is_session_local_only():
        return "the external LLM is paused for this session (Resume in Settings)"
    if not external_describes():
        return "the external LLM is not set up"
    if external_words_failed():
        return (f"it failed {time.time() - _EXTERNAL_WORDS_FAILED_AT:.0f} s ago and is not asked again for "
                f"{EXTERNAL_FAILURE_COOLDOWN:.0f} s")
    return None


def drawing_passed_over() -> str | None:
    """Why the image model, chosen in Settings to draw, is not asked this time; None when it is asked or was not
    chosen."""
    if (get_setting("art.drawer", "auto") or "auto").strip().lower() != "external":
        return None
    if external_draw_failed():
        return (f"it failed {time.time() - _EXTERNAL_DRAW_FAILED_AT:.0f} s ago and is not asked again for "
                f"{EXTERNAL_FAILURE_COOLDOWN:.0f} s")
    if llm.is_session_local_only():
        return "the external LLM is paused for this session (Resume in Settings)"
    if not external_ready():
        return f"the provider is not set up, or does not list {image_model()}"
    return None


def possible() -> bool:
    """Pictures can be made here at all: what the Settings for them need."""
    return local_ready() or external_ready()


def automatic() -> bool:
    """Each new take gets a picture by itself: Settings say so (on unless turned off), and something can draw it."""
    if (get_setting("art.auto", "on") or "on").strip().lower() == "off":
        return False
    return drawer() is not None


def drawing_problem() -> str | None:
    """Why a picture cannot be drawn now, in words, or None."""
    if drawer() is None:
        return ("nothing here can draw a picture: FLUX.2 klein was not installed, and the external LLM has no image "
                "model (or it is not set up)")
    return None


def resolve_drawing_problem(opts: dict[str, Any] | None = None) -> str | None:
    """Why a picture cannot be drawn with the given options, or None."""
    chosen = ((opts or {}).get("drawer") or "").strip().lower()
    if not chosen or chosen == "auto":
        return drawing_problem()
    if chosen == "local" and not local_ready():
        return "FLUX.2 klein is not installed on this PC"
    if chosen == "external" and not external_api_configured():
        return "the external LLM is not set up (configure its API URL and key in Settings)"
    return None


def _is_gemini(url: str) -> bool:
    return "generativelanguage.googleapis.com" in (url or "")


# ------------------------------------------------------------------ the description
def without_title(text: str, title: str) -> str:
    """The text without the song's title, wherever it appears in it, as whole words in any case."""
    if not text or not title:
        return text
    pattern = re.compile(r"(?<!\w)" + re.escape(title) + r"(?!\w)", re.IGNORECASE)
    return re.sub(r"  +", " ", pattern.sub("", text)).strip(" ,.;:-")


def tidy_description(reply: str) -> str:
    text = (reply or "").strip()
    text = re.sub(r"^```[a-z]*\s*|\s*```$", "", text)
    text = re.sub(r"^(here is|here's)[^:\n]*:\s*", "", text, flags=re.I)
    text = re.sub(r"^\W*(?:prompt|image prompt)\W*:\W*", "", text, flags=re.I)
    text = re.sub(r"^(?:in the style of )?(?:hipgnosis|hignosis)\s*[:\-]\s*", "", text, flags=re.I)
    return text.strip().strip('"').strip()


async def describe_external(take: dict, title_at: str | None = None, opts: dict[str, Any] | None = None) -> str:
    prompt = description_request(take, title_at, opts=opts) if opts is not None else description_request(take, title_at)
    llm_model = ((opts or {}).get("llm_model") or "").strip()
    kwargs: dict[str, Any] = {"temperature": 0.9, "max_tokens": 2048, "timeout": 120}
    if llm_model:
        kwargs["config_override"] = {"model": llm_model}
    reply = await llm.chat_complete([{"role": "user", "content": prompt}], **kwargs)
    return tidy_description(reply)


def describe_graph(take: dict, seed: int, title_at: str | None = None, opts: dict[str, Any] | None = None) -> dict:
    """Gemma on the engine writes the image prompt, through the same nodes as the lyrics."""
    prompt = description_request(take, title_at, opts=opts) if opts is not None else description_request(take, title_at)
    return {
        "1": {"class_type": "CLIPLoader", "inputs": {"clip_name": config.LYRICS_MODEL, "type": "stable_diffusion"}},
        "2": {"class_type": "TextGenerate", "inputs": {
            "clip": ["1", 0], "prompt": prompt,
            "max_length": 1024, "thinking": False,
            "sampling_mode": "on", "sampling_mode.temperature": 0.9, "sampling_mode.top_k": 64,
            "sampling_mode.top_p": 0.95, "sampling_mode.min_p": 0.05, "sampling_mode.repetition_penalty": 1.05,
            "sampling_mode.seed": int(seed)}},
        "3": {"class_type": "PreviewAny", "inputs": {"source": ["2", 0]}},
    }


def drawing_request(description: str, take: dict | None = None, well_worn: bool | None = None) -> str:
    """The prompt for an external image model, which renders lettering reliably: an album cover in
    the style of Hipgnosis, named, with the scene inside it."""
    text = clean_prompt_text(description.strip(), take)
    if HIPGNOSIS_PREFIX_RE.match(text):
        return text
    if take:
        return take_description(take, scene=text, well_worn=well_worn)
    worn = is_well_worn(take) if well_worn is None else well_worn
    prefix = album_cover_prefix(worn)
    clean_text = re.sub(r",?\s*(?:designed by|created by|in the style of|by)?\s*(?:hipgnosis|hignosis)\b", "", text, flags=re.IGNORECASE)
    clean_text = re.sub(r"  +", " ", clean_text).strip()
    return f"{prefix}\n\n{clean_text or text}"


def description_parts(text: str) -> tuple[bool, str, str]:
    """An album-cover prompt (take_description's) taken apart: whether the sleeve is well worn, its
    style, and its scene.  Anything else is all scene."""
    head = HIPGNOSIS_PREFIX_RE.match(text)
    if not head:
        return False, "", text.strip()
    worn = bool(re.search(r"well[- ]worn", head.group(0), re.IGNORECASE))
    style = re.search(r'cover style:\s*"(.*?)"\s*(?:visual scene:|\Z)', text, re.DOTALL)
    scene = re.search(r'visual scene:\s*"(.*)"\s*\Z', text, re.DOTALL)
    return worn, (style.group(1).strip() if style else ""), (scene.group(1).strip() if scene else "")


def picture_mood(style: str) -> str:
    """The take's style tags that say something a picture can show: no tempo, key or voice."""
    tags = [t.strip() for t in (style or "").split(",") if t.strip()]
    return ", ".join(t for t in tags if not NOT_FOR_PICTURE_RE.search(t))


def wordless_scene(scene: str, title: str) -> str:
    """The scene without the words klein would letter: signs reading something, quoted words, and the
    title where it is used as a name ("Night Fishing floats ...", in its own capitals).  The title's words used as things
    stay ("a paper moon on a string" for Paper Moon): they are the cover's visual pun, and taking them
    out left "holding a on a string"."""
    text = SIGNAGE_RE.sub("", scene)
    text = QUOTED_RE.sub("", text)
    if title and len(title.split()) > 1:
        text = re.sub(r"(?<!\w)" + re.escape(title) + r"(?!\w)", "", text)
    text = re.sub(r"\s+([,.;:])", r"\1", text)
    return re.sub(r"  +", " ", text).strip(" ,;:-")


def klein_request(description: str, take: dict | None = None, title: str = "",
                  opts: dict[str, Any] | None = None) -> str:
    """The prompt for FLUX.2 [klein] on this PC, which cannot spell.

    The scene first, then the house look described rather than named (naming the design group, or
    "album cover", is what made it letter the sleeve: "HIPGNOS?" as a signature), with the take's mood
    where there is no scene to carry it.  None of take_description's labels reach it: an empty "Song title:"
    asks for a title, and "72 bpm" for numbers.  Nor do the style's tags when there is a scene: guitars,
    drums and a male vocal made it draw the band, and its people are where its drawing goes wrong (a leg
    or an arm too few or too many); the scene was made with the style in mind already.
    """
    text = clean_prompt_text(description.strip(), take)
    worn, style, scene = description_parts(text)
    scene = re.sub(r",?\s*(?:designed by|created by|in the style of|by)?\s*(?:hipgnosis|hignosis)\b", "",
                   scene, flags=re.IGNORECASE)
    include_title = not opts or opts.get("include_title") is not False
    title = (title or clean_cover_title(take or {})) if include_title else ""
    scene = wordless_scene(scene, title)
    custom_style = ((opts or {}).get("style") or "").strip() or STYLE_FOR.get((take or {}).get("id") or "")
    use_default = not opts or opts.get("use_default_style") is not False

    if not use_default:
        parts = []
        if scene:
            parts.append(scene)
        if custom_style and custom_style not in scene:
            parts.append(custom_style)
        if not parts:
            mood = picture_mood(without_title(style, title))
            if mood:
                parts.append(f"Its mood: {mood}.")
        if opts and opts.get("sleeve_wear") == "on":
            parts.append(KLEIN_WORN)
        parts.append(KLEIN_WORDLESS)
        return "\n\n".join(parts)

    look = custom_style or KLEIN_LOOK
    parts = []
    if scene:
        parts += [scene, look]
    else:
        parts.append(look)
        mood = picture_mood(without_title(style, title))
        if mood:
            parts.append(f"Its mood: {mood}.")
    wear_opt = (opts or {}).get("sleeve_wear")
    want_wear = (wear_opt == "on") or (wear_opt != "off" and worn and not custom_style)
    if want_wear:
        parts.append(KLEIN_WORN)
    parts.append(KLEIN_WORDLESS)
    return "\n\n".join(parts)


# ------------------------------------------------------------------ the drawing
WIDTH, HEIGHT = 1024, 1024     # square 1:1 album cover
LOCAL_STEPS = 4               # klein is distilled for four
FLUX3_STEPS = 16              # FLUX 3 klein for sixteen, with its shift built into the model
# FIBO 2.0 Dev with its turbo add-on: eight steps, no guidance (four were a touch less fine and hardly quicker).
# Without the add-on Dev draws at Bria's own settings, fifty steps at a guidance of five: about eight times as long.
FIBO2_TURBO_STEPS, FIBO2_TURBO_CFG = 8, 1.0
FIBO2_STEPS, FIBO2_CFG = 50, 5.0


def picture_graph(description: str, seed: int, prefix: str, title: str = "", as_given: bool = False,
                  klein_override: str | None = None, opts: dict[str, Any] | None = None) -> dict:
    """FLUX.2 klein on the engine, as ComfyUI's own workflow for it runs it: no guidance, four steps.  The 4B
    and the 9B are both distilled for that, so they share it; only the files differ.  as_given: the prompt is
    drawn as it is (an LLM's image prompt), not made into klein's own (klein_request)."""
    if (klein_override or "").strip():
        size_opts = {"klein_model": klein_override}
        size = resolve_klein_size(size_opts)
        model, encoder = resolve_klein_files(size_opts)
    else:
        size = klein_size()
        model, encoder = klein_files()
    if as_given:
        text = description
    elif opts is not None:
        text = klein_request(description, title=title, opts=opts)
    else:
        text = klein_request(description, title=title)
    if size == "flux3":
        return flux3_graph(model, encoder, text, seed, prefix)
    if size == "fibo2":
        return fibo2_graph(model, encoder, text, seed, prefix, turbo=bool((engine_options() or {}).get("fibo2_turbo")))
    return {
        "1": {"class_type": "UNETLoader", "inputs": {"unet_name": model, "weight_dtype": "default"}},
        "2": {"class_type": "CLIPLoader", "inputs": {"clip_name": encoder, "type": "flux2"}},
        "3": {"class_type": "VAELoader", "inputs": {"vae_name": config.PICTURE_VAE}},
        "4": {"class_type": "CLIPTextEncode", "inputs": {"clip": ["2", 0],
                                                           "text": text}},
        "5": {"class_type": "ConditioningZeroOut", "inputs": {"conditioning": ["4", 0]}},
        "6": {"class_type": "EmptyFlux2LatentImage", "inputs": {"width": WIDTH, "height": HEIGHT, "batch_size": 1}},
        "7": {"class_type": "Flux2Scheduler", "inputs": {"steps": LOCAL_STEPS, "width": WIDTH, "height": HEIGHT}},
        "8": {"class_type": "KSamplerSelect", "inputs": {"sampler_name": "euler"}},
        "9": {"class_type": "RandomNoise", "inputs": {"noise_seed": int(seed)}},
        "10": {"class_type": "CFGGuider", "inputs": {"model": ["1", 0], "positive": ["4", 0], "negative": ["5", 0],
                                                     "cfg": 1.0}},
        "11": {"class_type": "SamplerCustomAdvanced", "inputs": {"noise": ["9", 0], "guider": ["10", 0], "sampler": ["8", 0],
                                                                 "sigmas": ["7", 0], "latent_image": ["6", 0]}},
        "12": {"class_type": "VAEDecode", "inputs": {"samples": ["11", 0], "vae": ["3", 0]}},
        "13": {"class_type": "SaveImage", "inputs": {"images": ["12", 0], "filename_prefix": prefix}},
    }


def flux3_graph(model: str, encoder: str, text: str, seed: int, prefix: str) -> dict:
    """FLUX 3 Image Klein on the engine, as ComfyUI runs it: its Qwen3-VL encoder, the FLUX.2 VAE, and the plain
    sampler with euler, sixteen steps and no guidance (the step-distilled model takes its timing from the
    sampler's sigmas, with the shift built in)."""
    return {
        "1": {"class_type": "UNETLoader", "inputs": {"unet_name": model, "weight_dtype": "default"}},
        "2": {"class_type": "CLIPLoader", "inputs": {"clip_name": encoder, "type": "flux3"}},
        "3": {"class_type": "VAELoader", "inputs": {"vae_name": config.PICTURE_VAE}},
        "4": {"class_type": "CLIPTextEncode", "inputs": {"clip": ["2", 0], "text": text}},
        "5": {"class_type": "ConditioningZeroOut", "inputs": {"conditioning": ["4", 0]}},
        "6": {"class_type": "EmptyFlux2LatentImage", "inputs": {"width": WIDTH, "height": HEIGHT, "batch_size": 1}},
        "7": {"class_type": "KSampler", "inputs": {"model": ["1", 0], "positive": ["4", 0], "negative": ["5", 0],
                                                   "latent_image": ["6", 0], "seed": int(seed), "steps": FLUX3_STEPS,
                                                   "cfg": 1.0, "sampler_name": "euler", "scheduler": "simple",
                                                   "denoise": 1.0}},
        "8": {"class_type": "VAEDecode", "inputs": {"samples": ["7", 0], "vae": ["3", 0]}},
        "9": {"class_type": "SaveImage", "inputs": {"images": ["8", 0], "filename_prefix": prefix}},
    }


def fibo2_graph(model: str, encoder: str, text: str, seed: int, prefix: str, turbo: bool = True) -> dict:
    """FIBO 2.0 Dev on the engine, as ComfyUI's own workflow runs it: Qwen3-VL read through FIBO's prompt node (which
    makes the latent too, 1024 square), the FLUX.2 VAE, euler on the simple schedule.  With the turbo add-on, a LoRA on
    the model, it draws in a few steps without guidance; without it, at Dev's own settings."""
    graph = {
        "1": {"class_type": "UNETLoader", "inputs": {"unet_name": model, "weight_dtype": "default"}},
        "2": {"class_type": "CLIPLoader", "inputs": {"clip_name": encoder, "type": "fibo2"}},
        "3": {"class_type": "VAELoader", "inputs": {"vae_name": config.PICTURE_VAE}},
        "4": {"class_type": "TextEncodeFibo2", "inputs": {"clip": ["2", 0], "prompt": text, "negative_prompt": "",
                                                          "width": WIDTH, "height": HEIGHT, "batch_size": 1}},
        "7": {"class_type": "KSampler", "inputs": {"model": ["1", 0], "positive": ["4", 0], "negative": ["4", 1],
                                                   "latent_image": ["4", 2], "seed": int(seed),
                                                   "steps": FIBO2_TURBO_STEPS if turbo else FIBO2_STEPS,
                                                   "cfg": FIBO2_TURBO_CFG if turbo else FIBO2_CFG,
                                                   "sampler_name": "euler", "scheduler": "simple", "denoise": 1.0}},
        "8": {"class_type": "VAEDecode", "inputs": {"samples": ["7", 0], "vae": ["3", 0]}},
        "9": {"class_type": "SaveImage", "inputs": {"images": ["8", 0], "filename_prefix": prefix}},
    }
    if turbo:
        graph["5"] = {"class_type": "LoraLoaderModelOnly", "inputs": {"model": ["1", 0], "strength_model": 1.0,
                                                                      "lora_name": config.PICTURE_FIBO2_TURBO}}
        graph["7"]["inputs"]["model"] = ["5", 0]
    return graph


async def draw(description: str, as_given: bool = False, image_model_override: str | None = None) -> bytes:
    """The external image model's picture, as the bytes of an image file.  as_given: the prompt is sent as it is."""
    cfg = llm.get_config()
    model = (image_model_override or "").strip() or image_model()
    prompt = description if as_given else drawing_request(description)
    started = time.time()
    async with httpx.AsyncClient(timeout=DRAW_TIMEOUT) as client:
        if _is_gemini(cfg["api_url"]):
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
            body = {"contents": [{"parts": [{"text": prompt}]}],
                    "generationConfig": {"responseModalities": ["IMAGE"], "imageConfig": {"aspectRatio": ASPECT}}}
            resp = await client.post(url, json=body, headers={"x-goog-api-key": cfg["api_key"]})
            data = _reply_json(resp, model)
            image = _gemini_image(data)
        else:
            url = cfg["api_url"].strip().rstrip("/")
            url = url[: -len("/chat/completions")] if url.endswith("/chat/completions") else url
            headers = {"Authorization": f"Bearer {cfg['api_key']}"} if cfg.get("api_key") else {}
            body = {"model": model, "prompt": prompt, "size": OPENAI_SIZE, "n": 1}
            resp = await client.post(url + "/images/generations", json=body, headers=headers)
            data = _reply_json(resp, model)
            item = (data.get("data") or [{}])[0]
            if item.get("b64_json"):
                image = base64.b64decode(item["b64_json"])
            elif item.get("url"):
                image = (await client.get(item["url"])).content
            else:
                raise RuntimeError("the image model sent no picture")
    log.info("Image model %s drew a picture in %.1fs (%d bytes)", model, time.time() - started, len(image))
    return image


def _reply_json(resp: httpx.Response, model: str) -> dict:
    if resp.status_code != 200:
        try:
            err = resp.json().get("error") or {}
            message = err.get("message") if isinstance(err, dict) else str(err)
        except ValueError:
            message = resp.text[:200]
        raise RuntimeError(f"the image model ({model}) said {resp.status_code}: {message or 'no reason given'}")
    return resp.json()


def _gemini_image(data: dict) -> bytes:
    for candidate in data.get("candidates") or []:
        for part in ((candidate.get("content") or {}).get("parts") or []):
            inline = part.get("inlineData") or part.get("inline_data")
            if inline and inline.get("data"):
                return base64.b64decode(inline["data"])
    blocked = (data.get("promptFeedback") or {}).get("blockReason")
    finish = ((data.get("candidates") or [{}])[0]).get("finishReason")
    if finish in ("IMAGE_OTHER", "IMAGE_SAFETY", "IMAGE_PROHIBITED_CONTENT", "IMAGE_RECITATION") or blocked:
        # It says no more than this.  The commonest cause met: a real band's or person's name in the description.
        raise RuntimeError(f"the image model would not draw this description ({blocked or finish}). "
                           "A real band's or person's name in it is the usual cause: make the picture again")
    raise RuntimeError("the image model sent no picture" + (f" ({finish})" if finish else ""))


# ------------------------------------------------------------------ the background
WHITE_GONE = 0.05     # this close to white (largest channel shortfall, 0..1) is background, fully clear
WHITE_NEAR = 0.16     # up to this, still background where it joins it, but only partly clear
OUTLINE = 0.85        # how far from white a drawing's outline is taken to be, for unmixing its softened edge
EDGE = 2              # pixels of the drawing's outline unmixed from the white they were softened into
MARGIN = 12           # pixels of clear space kept round the drawing when the picture is trimmed


def decode(data: bytes) -> np.ndarray:
    """An image file's pixels, height x width x 4 (RGBA)."""
    try:
        import av
        with av.open(io.BytesIO(data)) as container:
            frame = next(container.decode(video=0))
            return frame.to_ndarray(format="rgba")
    except ImportError:
        from PIL import Image
        with Image.open(io.BytesIO(data)) as im:
            return np.array(im.convert("RGBA"))


def _grow(mask: np.ndarray) -> np.ndarray:
    """The mask and its eight neighbours."""
    padded = np.pad(mask, 1)
    out = mask.copy()
    h, w = mask.shape
    for dy in (0, 1, 2):
        for dx in (0, 1, 2):
            if dy == 1 and dx == 1:
                continue
            out |= padded[dy:dy + h, dx:dx + w]
    return out


def background(rgb: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """The near-white that reaches the edges (as a mask), and every pixel's distance from white."""
    distance = (255.0 - rgb.astype(np.float32)).max(axis=2) / 255.0
    near = distance < WHITE_NEAR
    reached = np.zeros_like(near)
    reached[0, :], reached[-1, :], reached[:, 0], reached[:, -1] = near[0, :], near[-1, :], near[:, 0], near[:, -1]
    while True:
        before = int(reached.sum())
        for _ in range(16):
            reached = _grow(reached) & near
        if int(reached.sum()) == before:
            return reached, distance


def cut_out(data: bytes) -> bytes:
    """The picture with its white background taken out, as a PNG trimmed to the drawing."""
    rgba = decode(data)
    if (rgba[..., 3] < 250).mean() > 0.05:      # drawn transparent already (an OpenAI model can)
        return png_bytes(trim(rgba))
    bg, distance = background(rgba[..., :3])
    # White background removal is only applied if there is a dominant white margin around the artwork (>15%),
    # preserving full-bleed album covers with their aged sleeve borders and paper textures intact.
    corners_pure_white = (distance[0, 0] < 0.03 and distance[0, -1] < 0.03 and
                          distance[-1, 0] < 0.03 and distance[-1, -1] < 0.03)
    if corners_pure_white and (bg.mean() > 0.15 or (rgba[..., :3] > 250).all(axis=2).mean() > 0.3):
        alpha = np.ones(distance.shape, np.float32)
        alpha[bg] = np.clip((distance[bg] - WHITE_GONE) / (WHITE_NEAR - WHITE_GONE), 0.0, 1.0)
        band = bg.copy()
        for _ in range(EDGE):
            band = _grow(band)
        band &= ~bg
        alpha[band] = np.minimum(1.0, distance[band] / OUTLINE)
        unmix = (alpha > 0) & (bg | band)
        a = alpha[unmix][:, None]
        rgb = rgba[..., :3].astype(np.float32)
        rgb[unmix] = np.clip(255.0 - (255.0 - rgb[unmix]) / a, 0.0, 255.0)
        out = np.dstack([rgb, alpha * 255.0]).round().astype(np.uint8)
        return png_bytes(trim(out))
    return png_bytes(rgba)


def trim(rgba: np.ndarray) -> np.ndarray:
    seen = rgba[..., 3] > 8
    if not seen.any():
        return rgba
    ys, xs = np.nonzero(seen)
    top, bottom = max(0, ys.min() - MARGIN), min(rgba.shape[0], ys.max() + 1 + MARGIN)
    left, right = max(0, xs.min() - MARGIN), min(rgba.shape[1], xs.max() + 1 + MARGIN)
    return rgba[top:bottom, left:right]


def png_bytes(rgba: np.ndarray) -> bytes:
    """An RGBA PNG, written directly: the app has no imaging library, and this is all it needs."""
    h, w = rgba.shape[:2]
    rows = np.concatenate([np.zeros((h, 1), np.uint8), np.ascontiguousarray(rgba, np.uint8).reshape(h, w * 4)], axis=1)

    def chunk(kind: bytes, body: bytes) -> bytes:
        return struct.pack(">I", len(body)) + kind + body + struct.pack(">I", zlib.crc32(kind + body) & 0xFFFFFFFF)

    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(rows.tobytes(), 6)) + chunk(b"IEND", b""))


THUMB_SIZE = 256      # pixels, the longer side: the cards show the picture at a few percent opacity, cropped to fit


def shrink(rgba: np.ndarray, size: int = THUMB_SIZE) -> np.ndarray:
    """The picture made smaller by a whole factor, each new pixel the average of the ones it covers.  Weighted by
    their alpha, so the clear background round a drawing does not darken its edge."""
    h, w = rgba.shape[:2]
    f = max(1, -(-max(h, w) // size))
    hh, ww = h // f * f, w // f * f
    if f == 1 or not hh or not ww:
        return rgba
    x = rgba[:hh, :ww].astype(np.float32).reshape(hh // f, f, ww // f, f, 4)
    a = x[..., 3:4] / 255.0
    weight = a.sum(axis=(1, 3))
    rgb = np.where(weight > 0, (x[..., :3] * a).sum(axis=(1, 3)) / np.maximum(weight, 1e-6), 0.0)
    return np.dstack([rgb, weight / (f * f) * 255.0]).round().clip(0, 255).astype(np.uint8)


def webp_bytes(rgba: np.ndarray, quality: int = 80) -> bytes:
    """A WebP of the pixels (alpha kept), through PyAV's libwebp; empty when that gave none."""
    import av
    h, w = rgba.shape[:2]
    ctx = av.codec.CodecContext.create("libwebp", "w")
    ctx.width, ctx.height, ctx.pix_fmt = w, h, "yuva420p"
    ctx.options = {"quality": str(quality), "compression_level": "4"}
    frame = av.VideoFrame.from_ndarray(np.ascontiguousarray(rgba, np.uint8), format="rgba").reformat(format="yuva420p")
    data = b"".join(bytes(p) for p in ctx.encode(frame)) + b"".join(bytes(p) for p in ctx.encode(None))
    return data if data[:4] == b"RIFF" and data[8:12] == b"WEBP" else b""


def thumbnail(take_id: str) -> tuple[Path, str] | None:
    """The small copy of a take's picture and its type, made when first asked for and again when the picture
    changes.  A WebP of a few kilobytes where the picture is megabytes: a page of cards fetched the pictures
    whole, more than a hundred megabytes, to show each at a few percent opacity.  A PNG when there is no WebP."""
    png, thumb = png_path(take_id), thumb_path(take_id)
    try:
        made = png.stat().st_mtime_ns
    except OSError:
        return None
    try:
        if thumb.stat().st_mtime_ns >= made:
            head = thumb.read_bytes()[:4]
            return thumb, "image/webp" if head == b"RIFF" else "image/png"
    except OSError:
        pass
    try:
        small = shrink(decode(png.read_bytes()))
        try:
            data, kind = webp_bytes(small), "image/webp"
        except Exception as exc:  # noqa: BLE001 - no libwebp in this PyAV, or no PyAV: a small PNG instead
            log.warning("Picture thumbnail for %s as PNG (no WebP: %s)", take_id, exc)
            data = b""
        if not data:
            data, kind = png_bytes(small), "image/png"
        part = thumb.with_name(thumb.name + f".{os.getpid()}.{threading.get_ident()}.part")   # two asking at once
        part.write_bytes(data)
        replace_file(part, thumb)
        return thumb, kind
    except Exception as exc:  # noqa: BLE001 - the whole picture still serves
        log.warning("Could not make a thumbnail of %s's picture: %s", take_id, exc)
        return None


def layout_waiting(take_id: str) -> bool:
    """Text laid out in the Artwork studio for a take with no picture: kept until one arrives, for the studio to put
    on it (its overlay with no clean image under it)."""
    return overlay_path(take_id).is_file() and not png_path(take_id).is_file()


def save_layout(take_id: str, overlay: dict[str, Any]) -> None:
    """The studio's text for a take with no picture yet: the layout alone, no cover made from it.  A text-only
    cover would only be a see-through square, and would go among the previous covers when a picture came."""
    if png_path(take_id).is_file():
        raise ValueError("this take has a picture: its text goes onto it")
    art_dir().mkdir(parents=True, exist_ok=True)
    _atomic_write_text(overlay_path(take_id), json.dumps(overlay, ensure_ascii=False))


def keep(take_id: str, description: str, drawn: bytes, picture: bytes, model: str, writer: str,
         *, meta: dict[str, Any] | None = None) -> None:
    waiting = layout_waiting(take_id)
    archive_current(take_id)
    art_dir().mkdir(parents=True, exist_ok=True)
    for path in (plain_path(take_id), base_path(take_id), thumb_path(take_id)) + (() if waiting else (overlay_path(take_id),)):
        path.unlink(missing_ok=True)
    _atomic_write_bytes(drawn_path(take_id), png_bytes(decode(drawn)))
    _atomic_write_bytes(png_path(take_id), picture)
    _atomic_write_text(words_path(take_id), f"{description}\n\n(Described by {writer}; drawn by {model}.)\n")
    if meta is not None:
        _atomic_write_text(meta_path(take_id), json.dumps(meta, ensure_ascii=False))
    else:
        meta_path(take_id).unlink(missing_ok=True)

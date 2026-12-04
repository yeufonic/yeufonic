"""A take's cover set moving in time with the take (#86): the settings, the renders kept, and what the engine's
YeufonicAnimate node is asked for.  The engine draws the frames on the GPU (engine/custom_nodes/yue2_harmony/
animate.py); the app adds the take's audio and keeps the video.

Kept per take in data/art/anim/<take id>/: settings.json, the renders (<format>-<length>.mp4, each with a .json
saying what it was made from), and the browser's picture of the cover's text (text.png, with the box the picture
sits in when the cover has a border)."""
from __future__ import annotations

import hashlib
import json
import re
import time
import uuid
from pathlib import Path
from typing import Any

from . import artwork, config

NODE = "YeufonicAnimate"
FORMATS = {"square": (1080, 1080), "vertical": (1080, 1920), "landscape": (1920, 1080)}
PREVIEW_SCALE = 0.5
PREVIEW_SECONDS = 8.0
CLIP_SECONDS = (15, 30, 60)
CAMERAS = ("drift", "push", "orbit", "still")
STORIES = ("one", "shots", "pictures")
TRANSITIONS = ("fade", "cut", "flash", "zoom")
BACKGROUNDS = ("blur", "dark", "colour")
WINDS = ("right", "left", "up", "down", "swirl")
ELEMENTS = ("dust", "snow", "rain", "embers", "fireflies", "bokeh", "leaks", "grain", "vignette")
MAX_PICTURES = 8

DEFAULTS: dict[str, Any] = {
    "camera": "drift",
    "motion": 15,        # how far the camera moves
    "speed": 30,         # how quickly: a slow cycle of 32 bars at 0, 4 bars at 100
    "pulse": 40,         # the push and light on each beat
    "depth": 50,         # how much nearer things move than far ones
    "story": "one",      # one picture and one move; shots framed from it; or a picture per shot
    "shot_bars": 0,      # 0: a new shot at each section; else every so many bars as well
    "transition": "fade",
    "pictures": [],      # for "pictures": the history items, in order, after the cover
    "elements": [],      # [{"kind": "dust", "amount": 50}, ...]
    "react": 60,         # how much the elements follow the beat
    "scale": 0,          # the cover's size in a vertical or landscape frame: 0 fits the short side, 100 fills
    "position": 50,      # and where it sits along the long side
    "background": "blur",
    # The living picture: parts of it moving by themselves (the far distance flowing, the middle swaying, cloud
    # shadows crossing what is near), surging on the beat.
    "life_sky": 60,
    "life_sway": 30,
    "life_shadows": 30,
    "life_beat": 50,
    "wind": "right",
}

# Jobs asked for, by id: {take_id, preview, format, length, start, state, progress, error, ...}.  Kept in memory; a
# restart forgets one that had not finished, and the page asks again.
JOBS: dict[str, dict[str, Any]] = {}
JOB_KEEP = 3600


def folder(take_id: str) -> Path:
    return artwork.art_dir() / "anim" / take_id


def _num(value, lo: float, hi: float, default: float) -> float:
    try:
        v = float(value)
    except (TypeError, ValueError):
        return default
    return max(lo, min(hi, v))


def clean_settings(raw: dict | None) -> dict[str, Any]:
    raw = raw or {}
    out = dict(DEFAULTS)
    for key in ("motion", "speed", "pulse", "depth", "react", "scale", "position", "life_sky", "life_sway", "life_shadows",
                "life_beat"):
        out[key] = round(_num(raw.get(key), 0, 100, DEFAULTS[key]))
    out["camera"] = raw.get("camera") if raw.get("camera") in CAMERAS else DEFAULTS["camera"]
    out["story"] = raw.get("story") if raw.get("story") in STORIES else DEFAULTS["story"]
    out["transition"] = raw.get("transition") if raw.get("transition") in TRANSITIONS else DEFAULTS["transition"]
    out["background"] = raw.get("background") if raw.get("background") in BACKGROUNDS else DEFAULTS["background"]
    out["wind"] = raw.get("wind") if raw.get("wind") in WINDS else DEFAULTS["wind"]
    out["shot_bars"] = int(raw.get("shot_bars")) if str(raw.get("shot_bars")) in ("0", "2", "4", "8", "16") else 0
    pics = raw.get("pictures") if isinstance(raw.get("pictures"), list) else []
    out["pictures"] = [p for p in pics if isinstance(p, str) and artwork.HISTORY_ID_RE.match(p)][:MAX_PICTURES - 1]
    elements = []
    for item in raw.get("elements") if isinstance(raw.get("elements"), list) else []:
        if isinstance(item, dict) and item.get("kind") in ELEMENTS and item["kind"] not in {e["kind"] for e in elements}:
            elements.append({"kind": item["kind"], "amount": round(_num(item.get("amount"), 0, 100, 50))})
    out["elements"] = elements
    return out


def load_settings(take_id: str) -> dict[str, Any]:
    try:
        return clean_settings(json.loads((folder(take_id) / "settings.json").read_text(encoding="utf-8")))
    except (OSError, ValueError):
        return dict(DEFAULTS)


def save_settings(take_id: str, raw: dict | None) -> dict[str, Any]:
    settings = clean_settings(raw)
    path = folder(take_id) / "settings.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(settings, indent=1), encoding="utf-8")
    tmp.replace(path)
    return settings


# ------------------------------------------------------------------------------------------------ time

def timing_of(abc: str | None) -> dict[str, Any]:
    """The score's tempo, beats a bar and sections (name and start in seconds), for the node to line up with the
    beats it finds in the audio.  Nothing for a take without a score: the node finds the tempo itself."""
    if not abc:
        return {}
    tempo = re.search(r"^Q:\s*(\d+)/(\d+)\s*=\s*(\d+)", abc, re.M)
    meter = re.search(r"^M:\s*(\d+)/(\d+)", abc, re.M)
    if not tempo or not meter:
        return {}
    num, den = int(meter.group(1)), int(meter.group(2))
    # Q: names the note that gets the count; the beat here is the metre's own note (a 6/8 bar counts six eighths).
    q_note = int(tempo.group(1)) / int(tempo.group(2))
    bpm_q = int(tempo.group(3))
    bar_seconds = (num / den) / q_note * 60.0 / bpm_q
    beats_per_bar = num if den == 4 or num in (2, 3, 4) else (num // 3 if num % 3 == 0 else num)
    bpm = beats_per_bar * 60.0 / bar_seconds
    sections: list[dict[str, Any]] = []
    bar = 0
    voice = None
    first_voice = None
    for line in abc.splitlines():
        line = line.strip()
        if line.startswith("%"):
            name = line[1:].strip()
            if name and not name.startswith("%"):
                sections.append({"name": name, "start": bar * bar_seconds})
            continue
        if line.startswith("V:"):
            voice = line[2:].split()[0] if line[2:].split() else None
            first_voice = first_voice or voice
            continue
        if re.match(r"^[A-Za-z]:", line) or not line or voice != first_voice:
            continue
        # bars on this line of the first voice: a multi-bar rest (Z4) counts as its bars
        for bar_text in [b for b in line.split("|") if b.strip(" :]\t")]:
            rest = re.fullmatch(r"\s*Z(\d*)\s*", bar_text)
            bar += int(rest.group(1) or 1) if rest else 1
    return {"bpm": round(bpm, 3), "beats_per_bar": beats_per_bar, "bar_seconds": round(bar_seconds, 4),
            "bars": bar, "sections": sections}


# ------------------------------------------------------------------------------------------------ pictures

def picture_paths(take_id: str, settings: dict) -> list[Path]:
    """The clean cover first, then the history pictures a storyboard asked for (each one's clean copy if it has
    one)."""
    first = artwork.base_path(take_id) if artwork.base_path(take_id).exists() else artwork.png_path(take_id)
    out = [first]
    if settings.get("story") == "pictures":
        for item in settings.get("pictures") or []:
            p = artwork.history_dir(take_id) / f"{item}.png"
            clean = p.with_name(f"{item}.base.png")
            if clean.is_file():
                out.append(clean)
            elif p.is_file():
                out.append(p)
    return out


def picture_stamp(take_id: str) -> str:
    """What a render was made from, to tell when the cover has changed since."""
    parts = []
    for p in (artwork.png_path(take_id), artwork.base_path(take_id), artwork.overlay_path(take_id)):
        try:
            st = p.stat()
            parts.append(f"{p.name}:{st.st_mtime_ns}:{st.st_size}")
        except OSError:
            parts.append(f"{p.name}:-")
    return hashlib.sha1("|".join(parts).encode()).hexdigest()[:12]


# ------------------------------------------------------------------------------------------------ renders

RENDER_NAME_RE = re.compile(r"^(square|vertical|landscape)-(full|clip|preview)$")


def render_name(fmt: str, length: str) -> str:
    return f"{fmt}-{length}"


def renders(take_id: str) -> list[dict[str, Any]]:
    """The videos kept for this take, newest first, each with what it was made from."""
    out = []
    stamp = picture_stamp(take_id)
    current = load_settings(take_id)
    d = folder(take_id)
    if not d.is_dir():
        return out
    for mp4 in d.glob("*.mp4"):
        if not RENDER_NAME_RE.match(mp4.stem) or mp4.stem.endswith("-preview"):
            continue
        try:
            meta = json.loads(mp4.with_suffix(".json").read_text(encoding="utf-8"))
        except (OSError, ValueError):
            meta = {}
        st = mp4.stat()
        out.append({"name": mp4.stem, "format": meta.get("format"), "length": meta.get("length"),
                    "seconds": meta.get("seconds"), "start": meta.get("start"), "bytes": st.st_size,
                    "made": int(st.st_mtime), "v": st.st_mtime_ns,
                    "stale_picture": meta.get("stamp") != stamp, "stale_settings": meta.get("settings") != current})
    out.sort(key=lambda r: r["made"], reverse=True)
    return out


def full_render(take_id: str) -> Path | None:
    """The newest whole-song animation, for the take's video download."""
    for r in renders(take_id):
        if r["length"] == "full":
            return folder(take_id) / f"{r['name']}.mp4"
    return None


def delete_render(take_id: str, name: str) -> bool:
    if not RENDER_NAME_RE.match(name):
        return False
    gone = False
    for suffix in (".mp4", ".json"):
        p = folder(take_id) / f"{name}{suffix}"
        if p.exists():
            p.unlink()
            gone = True
    return gone


def forget_take(take_id: str) -> None:
    """A take deleted for good takes its animations with it."""
    import shutil
    shutil.rmtree(folder(take_id), ignore_errors=True)


# ------------------------------------------------------------------------------------------------ jobs

def new_job(take_id: str, *, preview: bool, fmt: str, length: str, clip_seconds: float, start: float | None,
            settings: dict) -> dict[str, Any]:
    now = time.time()
    for jid, old in list(JOBS.items()):
        if old.get("finished") and now - old["finished"] > JOB_KEEP:
            JOBS.pop(jid, None)
    job = {"id": uuid.uuid4().hex[:12], "take_id": take_id, "preview": preview, "format": fmt, "length": length,
           "clip_seconds": clip_seconds, "start": start, "settings": settings, "state": "queued", "progress": 0.0,
           "error": None, "created": now, "finished": None, "result": None}
    JOBS[job["id"]] = job
    return job


def job_for(take_id: str) -> dict[str, Any] | None:
    """The take's newest job that is waiting or running, else its newest finished one."""
    mine = [j for j in JOBS.values() if j["take_id"] == take_id]
    if not mine:
        return None
    live = [j for j in mine if j["state"] in ("queued", "running")]
    pick = max(live or mine, key=lambda j: j["created"])
    return {k: v for k, v in pick.items() if k != "settings"}


def busy(take_id: str) -> bool:
    return any(j["take_id"] == take_id and j["state"] in ("queued", "running") for j in JOBS.values())


def fail(job_id: str, message: str) -> None:
    job = JOBS.get(job_id)
    if job:
        job.update(state="failed", error=message, finished=time.time())


def spec_for(job: dict, take: dict, uploaded: dict) -> dict[str, Any]:
    """What the node is asked for."""
    w, h = FORMATS[job["format"]]
    if job["preview"]:
        w, h = int(w * PREVIEW_SCALE) // 2 * 2, int(h * PREVIEW_SCALE) // 2 * 2
    if job["preview"]:
        length = PREVIEW_SECONDS
    elif job["length"] == "clip":
        length = float(job["clip_seconds"])
    else:
        length = None
    text = load_text_meta(job["take_id"])
    return {"audio": uploaded["audio"], "pictures": uploaded["pictures"], "text": uploaded.get("text"),
            "box": text.get("box") or [0, 0, 1, 1], "start": job["start"] if job["length"] != "full" or job["preview"] else 0.0,
            "length": length, "width": w, "height": h, "fps": 30, "preview": job["preview"],
            "name": f"anim-{job['id']}", "timing": timing_of(take.get("abc")), "settings": job["settings"]}


def text_path(take_id: str) -> Path:
    return folder(take_id) / "text.png"


def load_text_meta(take_id: str) -> dict[str, Any]:
    try:
        return json.loads((folder(take_id) / "text.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def save_text(take_id: str, png: bytes | None, box: list[float] | None) -> None:
    """The cover's text (and border) as the studio draws it, transparent where the picture shows; or none."""
    d = folder(take_id)
    d.mkdir(parents=True, exist_ok=True)
    if png:
        if not png.startswith(artwork.PNG_MAGIC) or len(png) > artwork.MAX_IMAGE_BYTES:
            raise ValueError("the text picture is not a PNG")
        text_path(take_id).write_bytes(png)
    else:
        text_path(take_id).unlink(missing_ok=True)
    safe_box = [0.0, 0.0, 1.0, 1.0]
    if box and len(box) == 4:
        safe_box = [max(0.0, min(1.0, float(v))) for v in box]
    (d / "text.json").write_text(json.dumps({"box": safe_box}), encoding="utf-8")

"""A take's cover set moving in time with the take (#86): the settings, the renders kept, and what the engine's
YeufonicAnimate node is asked for.  The engine draws the frames on the GPU (engine/custom_nodes/yue2_harmony/
animate.py); the app adds the take's audio and keeps the video.

Kept per take in data/art/anim/<take id>/: settings.json, the renders (<format>-<length>.mp4, each with a .json
saying what it was made from), and the browser's picture of the cover's text (text.png, with the box the picture
sits in when the cover has a border)."""
from __future__ import annotations

import hashlib
import json
import math
import random
import re
import time
import uuid
from pathlib import Path
from typing import Any

from . import aligner, artwork, clicktrack, config, forced_align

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
ENGINES = ("picture", "ltx")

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
    # How it is made: "picture" moves the cover itself (the node above); "ltx" has a video model (LTX-2.5) make a
    # video from the cover and the take's audio, from what ltx_prompt says happens.
    "engine": "picture",
    "ltx_prompt": "",
    # LTX's prompt enhancer (on trial): Gemma rewrites each part's words in LTX's caption style, seeing its first frame.
    "ltx_enhance": False,
    # Auto-direct every repeated cutaway and multi-shot instrumental cut into its own unique visual beat + FLUX.2 still.
    "ltx_auto_shots": True,
    # Each part's prompt says what is sung in it, word for word, for the singer's lips to follow (on trial).
    "ltx_words": True,
    # Feed the isolated vocal stem into LTX on singer shots so drums/guitars do not blur lip-sync (full mix is
    # still muxed into the finished video).
    "ltx_vocal_audio": True,
    # Render quality ("standard": 768p 2-stage with latent upscaler; "draft": 384p Stage 1 only with saved latents
    # for 1-click upgrade to High Quality).
    "ltx_quality": "standard",
    # Cut pacing ("quick": per-line cuts; "balanced": 2-line musical phrases; "long": sustained takes).
    "ltx_pacing": "balanced",
    # Transition between scenes ("cut", "fade" dissolve, "fadeblack", "fadewhite" flash, "smoothleft" wipe, "hblur").
    "ltx_transition": "cut",
    # Per-shot overrides set in Storyboard: {"3": {"camera": "away", "prompt": "...", "hold": True}}.
    "ltx_overrides": {},
    # Seed for organic cut rhythm (0 derives a stable seed from take_id; Shuffle cuts bumps it).
    "ltx_rhythm_seed": 0,
    # Optional Gemma Director's Cut per-shot camera/hold choices: {"4": {"camera": "away", "hold": False}, ...}.
    "ltx_director_cuts": {},
    # Cutaways from the singer to the place over sung lines: "none", "some", or "many"; and the picture the singer's
    # shots start from: an earlier cover's id, or "" for the cover.
    "ltx_cutaways": "some",
    "ltx_singer": "",
    # Additional consistent singer camera-angle pictures (pool "u:<id>" or history ids) cycled across verses/choruses.
    "ltx_singer_angles": [],
    # Optional per-section world-consistent keyframe pictures: {"intro": "u:<id>", "chorus 1": "cover", ...}.
    "ltx_section_pics": {},
    # The storyboard's choices (the Storyboard window), which write ltx_prompt; ltx_hand: the text was edited by hand
    # since, so the choices no longer rewrite it.
    "ltx_board": {},
    "ltx_hand": False,
}

# The storyboard's words: what the window offers, and what the plan reads from the text's "Performance:" and
# "Story shots:" lines (so the text alone says it all, for anyone who writes it by hand).
PERFORMANCES = ("still", "sway", "move", "dance")
EXPRESSIONS = ("neutral", "heartfelt", "tender", "wistful", "joyful", "playful", "fierce", "brooding")
FRAMINGS = ("close", "waist", "mixed")
STORY_WHO = ("place", "singer", "people")
CUTAWAYS = ("none", "some", "many")
LTX_QUALITIES = ("draft", "standard")
LTX_PACINGS = ("quick", "balanced", "long")
LTX_PACING_BOUNDS = {"quick": (4.0, 10.0), "balanced": (7.0, 12.0), "long": (10.0, 14.0)}
LTX_TRANSITIONS = ("cut", "fade", "fadeblack", "fadewhite", "smoothleft", "hblur")
LTX_TRANS_FRAMES = {"cut": 0, "fade": 12, "fadeblack": 12, "fadewhite": 8, "smoothleft": 12, "hblur": 12}
LTX_DRAFT_SIZES = {"square": (384, 384), "vertical": (288, 512), "landscape": (512, 288)}
BOARD_MOODS = ("dreamy", "euphoric", "peaceful", "melancholy", "tense", "epic", "romantic", "mysterious")
BOARD_LIGHTS = ("golden", "day", "dawn", "dusk", "night", "neon")
BOARD_WEATHER = ("clear", "breeze", "mist", "rain", "snow", "storm")
BOARD_CAMERAS = ("auto", "in", "out", "pan", "orbit", "crane", "drone", "hand", "still")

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
    out["engine"] = raw.get("engine") if raw.get("engine") in ENGINES else DEFAULTS["engine"]
    out["ltx_prompt"] = str(raw.get("ltx_prompt") or "")[:8000]    # a storyline over a dozen sections runs to 4,000
    out["ltx_enhance"] = raw.get("ltx_enhance") is True
    out["ltx_auto_shots"] = raw.get("ltx_auto_shots") is not False
    out["ltx_words"] = raw.get("ltx_words") is not False
    out["ltx_vocal_audio"] = raw.get("ltx_vocal_audio") is not False
    q = raw.get("ltx_quality")
    if q == "fast":
        q = "draft"
    out["ltx_quality"] = q if q in LTX_QUALITIES else DEFAULTS["ltx_quality"]
    out["ltx_pacing"] = raw.get("ltx_pacing") if raw.get("ltx_pacing") in LTX_PACINGS else DEFAULTS["ltx_pacing"]
    out["ltx_transition"] = raw.get("ltx_transition") if raw.get("ltx_transition") in LTX_TRANSITIONS else DEFAULTS["ltx_transition"]
    overrides: dict[str, dict[str, Any]] = {}
    raw_ov = raw.get("ltx_overrides") if isinstance(raw.get("ltx_overrides"), dict) else {}
    for k, v in raw_ov.items():
        if len(overrides) >= 120 or not isinstance(v, dict):
            continue
        ks = str(k).strip()
        if not ks.isdigit():
            continue
        cam = v.get("camera") if v.get("camera") in ("auto", "singer", "story", "away") else "auto"
        pr = " ".join(str(v.get("prompt") or "").split())[:1200]
        hold = v.get("hold") if isinstance(v.get("hold"), bool) else None
        if cam != "auto" or pr or hold is not None:
            entry: dict[str, Any] = {"camera": cam, "prompt": pr}
            if hold is not None:
                entry["hold"] = hold
            overrides[ks] = entry
    out["ltx_overrides"] = overrides
    try:
        rseed = int(raw.get("ltx_rhythm_seed") or 0)
    except (TypeError, ValueError):
        rseed = 0
    out["ltx_rhythm_seed"] = max(0, min(2_147_483_647, rseed))
    dcuts: dict[str, dict[str, Any]] = {}
    raw_dc = raw.get("ltx_director_cuts") if isinstance(raw.get("ltx_director_cuts"), dict) else {}
    for k, v in raw_dc.items():
        if len(dcuts) >= 160 or not isinstance(v, dict):
            continue
        ks = str(k).strip()
        if not ks.isdigit():
            continue
        cam = v.get("camera")
        if cam in ("singer", "away", "story"):
            dcuts[ks] = {"camera": cam, "hold": bool(v.get("hold"))}
    out["ltx_director_cuts"] = dcuts
    cut = raw.get("ltx_cutaways")
    out["ltx_cutaways"] = cut if cut in CUTAWAYS else "none" if cut is False else "some"    # it was a switch
    out["ltx_board"] = clean_board(raw.get("ltx_board"))
    out["ltx_hand"] = raw.get("ltx_hand") is True
    out["ltx_singer"] = _clean_pic_ref(raw.get("ltx_singer"))
    raw_angles = raw.get("ltx_singer_angles") if isinstance(raw.get("ltx_singer_angles"), list) else []
    angles: list[str] = []
    for item in raw_angles:
        ref = _clean_pic_ref(item)
        if ref and ref != out["ltx_singer"] and ref not in angles and len(angles) < 6:
            angles.append(ref)
    out["ltx_singer_angles"] = angles
    raw_spics = raw.get("ltx_section_pics") if isinstance(raw.get("ltx_section_pics"), dict) else {}
    sec_pics: dict[str, str] = {}
    for k, v in raw_spics.items():
        if isinstance(k, str) and len(k) <= 40 and len(sec_pics) < 40:
            ref = _clean_pic_ref(v, allow_cover=True)
            if ref:
                sec_pics[k.strip().lower()] = ref
    out["ltx_section_pics"] = sec_pics
    return out


def _clean_pic_ref(value: Any, *, allow_cover: bool = False) -> str:
    if not isinstance(value, str):
        return ""
    s = value.strip()
    if allow_cover and s == "cover":
        return "cover"
    if artwork.HISTORY_ID_RE.match(s):
        return s
    if s.startswith("u:") and artwork.POOL_ID_RE.match(s[2:]):
        return s
    return ""


def clean_board(raw: Any) -> dict[str, Any]:
    """The storyboard's choices as the window keeps them, each checked; {} for none yet."""
    if not isinstance(raw, dict) or not raw:
        return {}

    def one(key: str, allowed: tuple, default: str) -> str:
        return raw.get(key) if raw.get(key) in allowed else default

    def some(key: str, allowed: tuple) -> list[str]:
        items = raw.get(key) if isinstance(raw.get(key), list) else []
        return [x for x in allowed if x in items]

    def text(value: Any, cap: int) -> str:
        return " ".join(str(value or "").split())[:cap]

    things = raw.get("things") if isinstance(raw.get("things"), list) else []
    sections = {}
    for cue, sec in (raw.get("sections") if isinstance(raw.get("sections"), dict) else {}).items():
        if isinstance(cue, str) and len(cue) <= 40 and isinstance(sec, dict) and len(sections) < 40:
            entry: dict[str, Any] = {
                "text": text(sec.get("text"), 600),
                "camera": sec.get("camera") if sec.get("camera") in BOARD_CAMERAS else "auto",
                "new": sec.get("new") is True,
            }
            pic_ref = _clean_pic_ref(sec.get("picture"), allow_cover=True)
            if pic_ref:
                entry["picture"] = pic_ref
            sections[cue] = entry
    return {"perf": one("perf", PERFORMANCES, "move"), "expr": one("expr", EXPRESSIONS, "heartfelt"),
            "frame": one("frame", FRAMINGS, "mixed"), "who": one("who", STORY_WHO, "place"),
            "looks": text(raw.get("looks"), 300), "looksFor": _clean_pic_ref(raw.get("looksFor")),
            "place": text(raw.get("place"), 600),
            "mood": some("mood", BOARD_MOODS), "light": one("light", BOARD_LIGHTS, ""),
            "weather": some("weather", BOARD_WEATHER),
            "things": [text(x, 40) for x in things if isinstance(x, str) and x.strip()][:8],
            "sections": sections}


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
    beats it finds in the audio.  Tracks mid-song meter changes (M: or [M:]).  Nothing for a take without a score:
    the node finds the tempo itself."""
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
    elapsed = 0.0
    cur_bar_sec = bar_seconds
    voice = None
    first_voice = None
    for line in abc.splitlines():
        line = line.strip()
        if line.startswith("%"):
            name = line[1:].strip()
            if name and not name.startswith("%"):
                sections.append({"name": name, "start": elapsed})
            continue
        if line.startswith("V:"):
            voice = line[2:].split()[0] if line[2:].split() else None
            first_voice = first_voice or voice
            continue
        if voice == first_voice and line.startswith("M:"):
            m_chg = re.match(r"^M:\s*(\d+)/(\d+)", line)
            if m_chg:
                cur_bar_sec = (int(m_chg.group(1)) / int(m_chg.group(2))) / q_note * 60.0 / bpm_q
            continue
        if re.match(r"^[A-Za-z]:", line) or not line or voice != first_voice:
            continue
        # bars on this line of the first voice: a multi-bar rest (Z4) counts as its bars; inline [M:n/d] updates meter
        for bar_text in [b for b in line.split("|") if b.strip(" :]\t")]:
            m_inline = re.search(r"\[M:\s*(\d+)/(\d+)\]", bar_text)
            if m_inline:
                cur_bar_sec = (int(m_inline.group(1)) / int(m_inline.group(2))) / q_note * 60.0 / bpm_q
            rest = re.fullmatch(r"\s*Z(\d*)\s*", bar_text)
            count = int(rest.group(1) or 1) if rest else 1
            bar += count
            elapsed += count * cur_bar_sec
    return {"bpm": round(bpm, 3), "beats_per_bar": beats_per_bar, "bar_seconds": round(bar_seconds, 4),
            "bars": bar, "sections": sections}


def load_cached_beats(audio_path: str | Path | None, abc: str | None = None) -> dict[str, Any] | None:
    """Read Beat This! cached beats/downbeats (.beats.json) without running inference (returns None if uncached)."""
    if not audio_path:
        return None
    p = Path(audio_path)
    if not p.is_file():
        return None
    cache = clicktrack.beats_cache_path(p)
    if not cache.is_file():
        return None
    try:
        saved = json.loads(cache.read_text(encoding="utf-8"))
        if (saved.get("version") != clicktrack.CACHE_VERSION
                or saved.get("stamp") != clicktrack._audio_stamp(p)
                or not isinstance(saved.get("beats"), list)):
            return None
        return clicktrack._with_hint({
            "bpm": float(saved.get("bpm") or 0.0),
            "beats": saved["beats"],
            "downbeats": saved.get("downbeats") or [],
            "duration": float(saved.get("duration") or 0.0),
        }, clicktrack.parse_abc_bpm(abc))
    except (OSError, ValueError):
        return None


def _snap_to_grid(t: float, lo: float, hi: float, downbeats: list[float], beats: list[float] | None = None) -> float:
    """Snap timestamp `t` to the nearest bar downbeat (beat 1) inside [lo, hi], falling back to the nearest beat."""
    if lo > hi:
        return t
    if downbeats:
        cand = [d for d in downbeats if lo <= d <= hi]
        if cand:
            return round(min(cand, key=lambda d: abs(d - t)), 3)
    if beats:
        cand = [b for b in beats if lo <= b <= hi]
        if cand:
            return round(min(cand, key=lambda b: abs(b - t)), 3)
    return round(t, 3)


def _sync_section_starts(sync: dict[str, Any] | None) -> list[tuple[str, float]]:
    """Extract ordered (section_base_name, first_line_start) transitions from MMS-FA .sync.json lines."""
    if not isinstance(sync, dict):
        return []
    out: list[tuple[str, float]] = []
    prev_key = None
    for ln in sync.get("lines") or []:
        if not isinstance(ln, dict):
            continue
        sec = re.sub(r"\s+\d+$", "", str(ln.get("section") or "").strip().lower())
        try:
            st = float(ln.get("start"))
        except (TypeError, ValueError):
            continue
        if sec and sec != prev_key:
            out.append((sec, st))
            prev_key = sec
    return out


def sections_for_take(abc: str | None, total: float, lines: list[dict[str, Any]] | None = None, *,
                      beats: dict[str, Any] | None = None,
                      sync: dict[str, Any] | None = None) -> list[dict[str, Any]]:
    """The score's sections aligned to real audio downbeats (via MMS-FA .sync.json section headers + Beat This!
    downbeats), or synthetic ~28 s beat-snapped parts for takes without an ABC score."""
    downbeats = [float(d) for d in ((beats or {}).get("downbeats") or [])]
    all_beats = [float(b) for b in ((beats or {}).get("beats") or [])]
    bpm = float((beats or {}).get("bpm") or 0.0)
    bar_est = (4.0 * 60.0 / bpm) if bpm > 20 else 2.2

    raw_sections = (timing_of(abc) or {}).get("sections") or []
    named = [{"name": sc["name"], "start": float(sc["start"])}
             for sc in raw_sections if sc.get("name") and sc["name"] != "silence"]
    if named:
        sync_secs = _sync_section_starts(sync)
        sync_pos = 0
        aligned: list[dict[str, Any]] = []
        for idx, sc in enumerate(named):
            st = float(sc["start"])
            base_name = re.sub(r"\s+\d+$", "", str(sc["name"]).strip().lower())
            matched_sync = False
            # Match ABC sung sections in order against real .sync.json vocal section onsets.
            for j in range(sync_pos, min(len(sync_secs), sync_pos + 3)):
                if sync_secs[j][0] == base_name:
                    vocal_at = sync_secs[j][1]
                    sync_pos = j + 1
                    matched_sync = True
                    # Snap to beat 1 of the bar right at or just before the vocal entrance.
                    if downbeats:
                        st = _snap_to_grid(vocal_at - 0.15, max(0.0, vocal_at - bar_est * 1.1),
                                           vocal_at + 0.35, downbeats, all_beats)
                    else:
                        st = max(0.0, round(vocal_at - 0.15, 3))
                    break
            if not matched_sync and idx > 0 and downbeats:
                st = _snap_to_grid(st, max(0.0, st - 1.8), st + 1.8, downbeats, all_beats)
            if idx == 0 and st < 1.5:
                st = 0.0
            if aligned and st <= aligned[-1]["start"] + 1.5:
                st = round(aligned[-1]["start"] + 2.0, 3)
            aligned.append({"name": sc["name"], "start": round(st, 3)})
        return aligned

    total = max(0.0, float(total or 0.0))
    if total <= 0:
        return []
    # If No-score take has labeled sections in .sync.json, build real musical sections from them!
    sync_secs = _sync_section_starts(sync)
    if len(sync_secs) >= 2:
        out: list[dict[str, Any]] = []
        if sync_secs[0][1] > 4.0:
            out.append({"name": "intro", "start": 0.0})
        for sec_name, vocal_at in sync_secs:
            st = _snap_to_grid(vocal_at - 0.15, max(0.0, vocal_at - bar_est * 1.1),
                               vocal_at + 0.35, downbeats, all_beats) if downbeats else max(0.0, vocal_at - 0.15)
            if not out and st < 2.0:
                st = 0.0
            if out and st <= out[-1]["start"] + 2.0:
                continue
            out.append({"name": sec_name, "start": round(st, 3)})
        if out:
            return out

    target_len = 28.0
    n = max(1, min(12, round(total / target_len)))
    if n == 1:
        return [{"name": "part 1", "start": 0.0}]
    step = total / n
    out = [{"name": "part 1", "start": 0.0}]
    for i in range(1, n):
        at = step * i
        if lines:
            at = _between_lines(at, lines, max(out[-1]["start"] + 8.0, at - 4.0), min(total - 6.0, at + 4.0))
        if downbeats:
            at = _snap_to_grid(at, max(out[-1]["start"] + 6.0, at - 2.5), min(total - 4.0, at + 2.5), downbeats, all_beats)
        out.append({"name": f"part {i + 1}", "start": round(at, 2)})
    return out


def _lines_from_sync(sync: dict[str, Any] | None) -> list[dict[str, Any]]:
    """Convert MMS-FA forced_align (.sync.json) line objects into animation sung_lines entries."""
    if not isinstance(sync, dict):
        return []
    out: list[dict[str, Any]] = []
    for ln in sync.get("lines") or []:
        if not isinstance(ln, dict):
            continue
        text = " ".join(str(ln.get("text") or "").split()).strip()
        try:
            st = float(ln.get("start"))
            en = float(ln.get("end"))
        except (TypeError, ValueError):
            continue
        if text and en > st + 0.02:
            out.append({"start": round(st, 3), "end": round(en, 3), "text": text})
    return out


def sung_lines_with_source(abc: str | None, lyrics: str | None, *,
                           audio_path: str | Path | None = None,
                           sync: dict[str, Any] | None = None) -> tuple[list[dict[str, Any]], str]:
    """When each line of the words is sung, and where those times came from ('sync', 'score', or 'none').
    Prefers waveform-accurate MMS-FA forced alignment (.sync.json) when available, falling back to the ABC score clock."""
    if sync is not None:
        synced = _lines_from_sync(sync)
        if synced:
            return synced, "sync"
    if audio_path and lyrics and lyrics.strip():
        cached = forced_align.load_sync(Path(audio_path), lyrics)
        if cached:
            synced = _lines_from_sync(cached)
            if synced:
                return synced, "sync"
    timing = timing_of(abc)
    if not timing or not lyrics or not lyrics.strip():
        return [], "none"
    notes: list[dict[str, Any]] = []
    try:
        aligner.align_lyrics_to_abc(abc, lyrics, notes_out=notes)
    except Exception:  # noqa: BLE001 -- a score the aligner cannot read has no lines to time
        return [], "none"
    meter = re.search(r"^M:\s*(\d+)/(\d+)", abc, re.M)
    num, den = int(meter.group(1)), int(meter.group(2))
    ticks_per_bar = num * (16 // den) if den in (1, 2, 4, 8, 16) else 16    # as the aligner counts: sixteenths
    tick = timing["bar_seconds"] / ticks_per_bar
    lines: list[dict[str, Any]] = []
    cur: dict[str, Any] | None = None
    for n in sorted(notes, key=lambda x: x["start_tick"]):
        lyric = n.get("lyric") or ""
        at, end = n["start_tick"] * tick, (n["start_tick"] + n["dur"]) * tick
        if lyric and lyric != "_":
            if cur is None or n.get("line_start") or cur["closed"]:
                cur = {"start": at, "end": end, "sylls": [], "closed": False}
                lines.append(cur)
            cur["sylls"].append(lyric)
            cur["end"] = end
            cur["closed"] = bool(n.get("line_end"))
        elif lyric == "_" and cur is not None and at - cur["end"] < 0.05:
            cur["end"] = end      # the syllable held on
    out = []
    for ln in lines:
        text = "".join(t[:-1] if t.endswith("-") else t + " " for t in ln["sylls"]).strip()
        if text:
            out.append({"start": round(ln["start"], 3), "end": round(ln["end"], 3), "text": text})
    return out, ("score" if out else "none")


def sung_lines(abc: str | None, lyrics: str | None, *,
               audio_path: str | Path | None = None,
               sync: dict[str, Any] | None = None) -> list[dict[str, Any]]:
    """When each line of the words is sung: waveform-synced (.sync.json) when available, else ABC score time."""
    return sung_lines_with_source(abc, lyrics, audio_path=audio_path, sync=sync)[0]


def _inside_line(t: float, lines: list[dict[str, Any]]) -> int | None:
    for i, ln in enumerate(lines):
        if ln["start"] < t < ln["end"]:
            return i
    return None


def _between_lines(t: float, lines: list[dict[str, Any]], lo: float, hi: float) -> float:
    """A cut near t that falls between two sung lines rather than in one (a part starting on an open mouth has to
    pick the singing up again): the middle of the gap before or after the line t is in, whichever is nearer and
    between lo and hi; t itself if it is in no line or neither gap will do."""
    i = _inside_line(t, lines)
    if i is None:
        return t
    before = (lines[i - 1]["end"] + lines[i]["start"]) / 2 if i else lines[i]["start"] - 0.1
    after = (lines[i]["end"] + lines[i + 1]["start"]) / 2 if i + 1 < len(lines) else lines[i]["end"] + 0.1
    options = [c for c in (before, after) if lo <= c <= hi]
    return min(options, key=lambda c: abs(c - t)) if options else t


def sung_in(at: float, until: float, lines: list[dict[str, Any]]) -> str:
    """The words sung between two times: each line whose larger share falls there."""
    words = []
    for ln in lines:
        inside = min(until, ln["end"]) - max(at, ln["start"])
        if inside > 0 and inside >= (ln["end"] - ln["start"]) / 2:
            words.append(ln["text"])
    return " ".join(words)


def performance_of(text: str) -> tuple[str, str, str]:
    """How the singer performs, from the text's "Performance:" line ("move, heartfelt, mixed"): the performance, the
    expression and the framing, each the default where it says none."""
    perf, expr, frame = "move", "heartfelt", "mixed"
    for line in (text or "").splitlines():
        m = PERFORMANCE_RE.match(line)
        if m:
            words = re.findall(r"[a-z]+", m.group(1).lower())
            perf = next((w for w in words if w in PERFORMANCES), perf)
            expr = next((w for w in words if w in EXPRESSIONS), expr)
            frame = next((w for w in words if w in FRAMINGS), frame)
    return perf, expr, frame


def story_shots_of(text: str) -> str:
    """Who the instrumental story shots show, from the text's "Story shots:" line: "place" (no one), "singer",
    "people"; "" where it says nothing."""
    for line in (text or "").splitlines():
        m = STORY_SHOTS_RE.match(line)
        if m:
            said = m.group(1).lower()
            if "singer" in said:
                return "singer"
            if re.search(r"\bno (?:people|one)\b|\bplace only\b|\bno-one\b|\bnobody\b", said):
                return "place"      # the Storyboard writes "the place only, no people": not "people"
            return "people" if "people" in said else "place" if "place" in said else ""
    return ""


def singer_of(text: str) -> str:
    """The singer as the storyline describes them ("Singer: ..."), to go into every sung part; "" for none."""
    for line in (text or "").splitlines():
        m = SINGER_RE.match(line)
        if m:
            who = m.group(1).strip().rstrip(".")
            return "" if who.lower() in ("none", "no one", "nobody", "n/a") else who
    return ""


# How the singer performs, a different way each shot: the face always large and turned to the camera (where it was
# small, in profile or turned away, LTX made no singing and let the face change), the body, hands and camera moving.
# By the performance asked for (still, sway, move, dance), calm for verses and fuller for choruses and bridges.  Told
# nothing, LTX keeps a singer standing still, smiling.
SINGER_MOVES = {
    "still": {
        "calm": ["standing still, only the head and shoulders moving naturally with the music. The camera holds steady at the same distance",
                 "standing still, blinking and breathing naturally between phrases, tilting the head gently with the melody. The camera holds steady without zooming in"],
        "full": ["standing still, singing out with feeling, the head lifting gently on the long notes. The camera holds steady at the same distance",
                 "standing still, one hand rising softly with the music, eyes engaged with the lens. The camera holds steady without zooming in"],
    },
    "sway": {
        "calm": ["swaying gently to the music, the head tilting subtly. The camera drifts slowly sideways at the same distance",
                 "glancing slightly aside and back into the lens, the shoulders swaying with the beat. The camera drifts gently sideways without zooming in"],
        "full": ["swaying with the beat, the shoulders and arms moving naturally. The camera arcs slowly at the same distance",
                 "turning slightly to one side and back with the music. The camera sways gently, handheld, keeping the same distance"],
    },
    "move": {
        "calm": ["swaying gently to the music, the head tilting and the shoulders moving naturally. The camera drifts slowly round in a small arc at the same distance",
                 "leaning gently with the phrasing, shoulders and head moving naturally. The camera eases back very slightly",
                 "one hand rising slowly and falling again, the head turning a little from side to side. The camera holds steady at the same distance",
                 "glancing slightly aside and back into the lens, the body swaying with the beat. The camera drifts gently sideways without zooming in"],
        "full": ["moving with the beat, the shoulders and arms swaying, one hand gesturing softly with the music. The camera arcs slowly at the same distance",
                 "singing out expressively with the rhythm, shoulders and head moving freely. The camera eases back gently",
                 "the head lifting on the long notes and coming back to the camera, shoulders opening with the melody. The camera holds steady at the same distance",
                 "turning slightly to one side and back with the music. The camera sways gently, handheld, keeping the same distance"],
    },
    "dance": {
        "calm": ["moving softly to the rhythm, the shoulders swaying, the hands drifting. The camera drifts steadily alongside at the same distance",
                 "stepping gently from side to side with the beat, the arms loose. The camera glides alongside without zooming in"],
        "full": ["dancing freely to the beat, the shoulders and arms moving with the groove, facing the camera. The camera moves with the dance at a steady distance",
                 "moving energetically with the rhythm, shoulders and arms lifting with the hook. The camera tracks back slightly",
                 "turning slightly with the beat and landing facing the camera, singing out. The camera arcs smoothly at the same distance"],
    },
}
SINGER_FRAMES = {"close": ("head-and-shoulders", "head-and-shoulders"), "waist": ("waist-up", "waist-up"),
                 "mixed": ("head-and-shoulders", "waist-up")}
SINGER_FACES = {
    "neutral": "The expression is calm and neutral, relaxed and composed, singing naturally without exaggerated emotion.",
    "heartfelt": "The expression is serious and heartfelt, lost in the song, and does not smile.",
    "tender": "The expression is tender and soft, eyes engaged with the camera, and does not smile.",
    "wistful": "The expression is wistful and reflective, a distant gaze softened by memory, and does not smile.",
    "joyful": "The expression is joyful and bright, smiling between the lines.",
    "playful": "The expression is playful and teasing, with a slight smirk and lively eyes.",
    "fierce": "The expression is fierce and intense, singing with force.",
    "brooding": "The expression is dark and brooding, intense quiet stare, and does not smile.",
}


def singer_prompt(words: str, singer: str, move: int = 0, full: bool = False, perf: str = "move",
                  expr: str = "heartfelt", frame: str = "mixed", has_portrait: bool = False) -> str:
    """A singer's shot: facing the camera, the face large enough for the lips to be seen, performing the move'th way
    of the performance and the section's energy (SINGER_MOVES); the words in quotes as LTX reads speech ("" leaves
    them out). When `has_portrait` is True, respect the reference portrait's framing, identity and attire."""
    who = f"The singer, {singer[0].lower() + singer[1:]}," if singer else "The singer"
    sings = f'sings "{words.strip().rstrip(",;:")}"' if words else "sings"
    ways = SINGER_MOVES.get(perf, SINGER_MOVES["move"])["full" if full else "calm"]
    how = ways[move % len(ways)]
    if has_portrait:
        opening = {
            "close": "Keeping the close framing of the reference image without zooming closer, the singer faces the camera.",
            "waist": "Keeping the medium framing of the reference image without zooming in, the singer faces the camera.",
        }.get(frame, "Keeping the framing of the reference image without zooming in, the singer faces the camera.")
        lock = SINGER_PORTRAIT_LOCK
    else:
        shot = SINGER_FRAMES.get(frame, SINGER_FRAMES["mixed"])[1 if full else 0]
        opening = f"A {shot} shot of the singer facing the camera."
        lock = SINGER_SKIN
    return (f"{opening} {who} {sings}, the mouth moving clearly with every word, "
            f"{how}, the face always in view. {SINGER_FACES.get(expr, SINGER_FACES['heartfelt'])} {lock}")


# LTX drifts identity and attire shot by shot: lock it strictly to the reference frame using appearance-neutral
# wording (never naming hair, eyewear, collars, or human skin so bald, masked, or non-human singers keep their look).
SINGER_SKIN = ("Keep the exact same visual medium and art style, subject, appearance, facial features, surface "
               "details and attire of the first frame completely unchanged throughout the shot, adding no new features, "
               "without zooming closer.")
SINGER_PORTRAIT_LOCK = ("Keep the exact same visual medium and art style (such as 2D illustration, animation, or "
                        "live-action photography), subject, appearance, facial features, surface details, attire, "
                        "lighting and background of the reference image completely unchanged throughout the "
                        "shot, adding no new features, without zooming closer.")


STORY_PEOPLE = {
    "place": "There are no people in the shot.",
    "singer": "The singer may appear from a distance, from behind, or in silhouette, always moving naturally and never facing the camera or speaking.",
    "people": "Background figures or hands/silhouettes go about their movement naturally, seen from behind or at a distance, never looking at the camera and never speaking.",
    # said nothing: keep any visible figures natural and non-facing so LTX never freezes them into a posed smile
    "": "Anyone visible moves naturally in silhouette, from behind, or at a distance, never looking at the camera and never speaking.",
}
WORLD_CONSISTENCY = "Keep the same visual style, colour palette, lighting and film look of the first frame throughout the shot."


# Rewrite text-bearing sign-bait into sign-free neon/light/architectural visuals (keeps neon tubes and urban
# atmosphere while preventing CFG=1.0 models like FLUX.2 Klein and LTX-2.5 from inventing garbled lettering).
_SIGNAGE_RULES: tuple[tuple[re.Pattern[str], str], ...] = (
    (re.compile(r"\bneon\s+sign(?:s|age)?\b", re.I), "glowing neon light tubes"),
    (re.compile(r"\b(?:shopfront|storefront|shop|store)\s+signs?\b", re.I), "illuminated dark glass windows"),
    (re.compile(r"\b(?:street|road|traffic|highway|exit|alley)\s+signs?\b", re.I), "weathered streetlamps"),
    (re.compile(r"\bbillboards?\b", re.I), "towering dark facades"),
    (re.compile(r"\bgraffiti[- ]covered\b", re.I), "weather-stained"),
    (re.compile(r"\bgraffiti(?:\s+tags?)?\b", re.I), "peeling weathered paint"),
    (re.compile(r"\b(?:wall\s+|torn\s+|faded\s+)?posters?\b", re.I), "weathered wall patches"),
    (re.compile(r"\blicense\s+plates?\b", re.I), "blank dark bumpers"),
    (re.compile(r"\bsignage\b", re.I), "glowing light fixtures"),
    (re.compile(r"\b(flickering|glowing|hanging|rusted|faded|lit|illuminated|broken|old)\s+signs?\b", re.I),
     r"\1 light fixtures"),
)


def sanitize_signage(text: str) -> str:
    """Replace unspecified sign/graffiti/billboard phrases with sign-free light and architectural descriptors so
    FLUX.2 Klein and LTX-2.5 do not invent garbled text. Preserves prompts that intentionally include quoted text."""
    s = (text or "").strip()
    if not s or '"' in s:
        return s
    for pat, repl in _SIGNAGE_RULES:
        s = pat.sub(repl, s)
    return s


def story_prompt(what: str, sung: bool, who: str = "") -> str:
    """A story/B-roll shot: uses the storyline's concrete visual imagery while strictly maintaining world/lighting
    consistency. Strips people when 'place' ('The place only') is chosen or on unspecified sung cutaways; when
    'singer' or 'people' is chosen, allows cinematic non-facing B-roll (silhouettes, hands, walking away, wide
    figures) without triggering bystander lip-sync."""
    who_clean = who if who in STORY_PEOPLE else ""
    what = sanitize_signage(what)
    if who_clean == "place" or (sung and not who_clean):
        what = without_people(what)
        tail = STORY_PEOPLE["place"]
    elif sung:
        what = what.strip()
        tail = ("Any person visible is seen from behind, in silhouette, at a distance, or as close-up hands/feet, "
                "never facing the camera and never speaking or singing.")
    else:
        what = what.strip()
        tail = STORY_PEOPLE[who_clean]
    end = what if not what or what[-1] in ".!?" else what + "."
    return f"{end} {tail} {WORLD_CONSISTENCY}".strip()


# Match actual human/character references while avoiding false positives on architectural/atmospheric words
# like "brick face", "clock face", "silhouette of the docked vessels", or "warped silhouette of the exterior gloom".
PEOPLE_RE = re.compile(
    r"\b(?:singers?|she|her|hers|herself|he|him|his|himself|people|persons?|"
    r"wom[ae]n|m[ae]n|girls?|boys?|crowds?|dancers?|musicians?|someone|somebody|villagers?|"
    r"couples?|child(?:ren)?|strangers?|walkers?|passers?-?by|locals|inhabitants|"
    r"(?:human|shadowy|dark|lone|distant|hooded|walking|standing)\s+(?:figures?|silhouettes?)|"
    r"(?:human|expressive|weathered|smiling|crying|singer'?s)\s+faces?)\b",
    re.I,
)


def without_people(what: str) -> str:
    """The storyline's words for a shot with no one in it, leaving out sentences about people so LTX never draws
    stray bystanders on 'place only' shots. If a single-sentence description contains a person clause, drop only
    that clause instead of wiping the entire shot prompt to blank."""
    text = (what or "").strip()
    if not text:
        return ""
    sentences = re.split(r"(?<=[.!?])\s+", text)
    kept = [x for x in sentences if x and not PEOPLE_RE.search(x)]
    if kept:
        return " ".join(kept)
    # Single-sentence (or all-sentence) fallback: prune only clauses mentioning a person so the visual setting survives.
    clauses = re.split(r"\s*[,;]\s*", text)
    clean_clauses = [c.strip() for c in clauses if c.strip() and not PEOPLE_RE.search(c)]
    if clean_clauses:
        joined = ", ".join(clean_clauses)
        return joined if joined[-1] in ".!?" else joined + "."
    return ""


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


# ------------------------------------------------------------------------------------------------ the video model

LTX_FILES = {
    "unet": "ltx-2.5-22b-distilled-transformer-comfy-int8-convrot.safetensors",
    "vae": "ltx-2.5-video-vae-bf16.safetensors",
    "text": "gemma4-12b-with-proj-ltx-2.5-comfy-int8-convrot.safetensors",   # Gemma 4 12B with LTX's projection
    "audio_vae": "ltx-2.5-audio-vae-bf16.safetensors",
    "upscaler": "ltx-2.5-latent-spatial-upscaler-x2-bf16-1.0.safetensors",
}
# What LTX draws for each format (a half-size pass, then the x2 upscaler), scaled up to FORMATS afterwards.
LTX_SIZES = {"square": (768, 768), "vertical": (576, 1024), "landscape": (1024, 576)}
LTX_FPS = 24
LTX_CHAIN_OVERLAP = 9     # 1 + 8 frames (2 causal VAE latent chunks = 0.375 s) to preserve velocity across chained holds
LTX_SEGMENT = 10.0        # seconds per run; a longer stretch is several, each starting from the last one's end
LTX_NEGATIVE = "pc game, console game, video game, cartoon, childish, ugly"   # not "text": a cover's title is wanted


def ltx_prompt(take_id: str, settings: dict, sections: list | None = None) -> str:
    """What the video model is told happens: the person's words (less any cue lines), else the picture's own
    description and movement."""
    typed = (settings.get("ltx_prompt") or "").strip()
    if typed:
        base, _ = parse_cues(typed, sections or [])
        if base:
            return base
    try:
        words = artwork.words_path(take_id).read_text(encoding="utf-8").strip()
    except OSError:
        words = ""
    # the scene only: the picture's own prompt goes on to its sleeve and border in a later paragraph
    words = words.split("\n\n")[0].strip()
    if not words or words.lower().startswith("uploaded"):
        words = "The scene in the picture."
    return (f"{words} The scene comes alive with the music: everything in it moves naturally and gently, "
            "subtle ambient motion in a soft breeze, light and haze drifting. The camera drifts slowly and steadily, film look.")


CUE_TIME_RE = re.compile(r"^\s*(\d{1,2}):(\d{2}(?:\.\d+)?)\s*[-–:]?\s*(?:(new)(?:\s+picture\s+(\d+))?\s*[:\-–]?\s*)?(.*)$", re.I)
SINGER_RE = re.compile(r"^\s*singer\s*:\s*(.+)$", re.I)
PERFORMANCE_RE = re.compile(r"^\s*performance\s*:\s*(.+)$", re.I)
STORY_SHOTS_RE = re.compile(r"^\s*story shots\s*:\s*(.+)$", re.I)
CUE_SECTION_RE = re.compile(r"^\s*([A-Za-z][A-Za-z0-9 \-]{0,30}?)\s*(?:(new)(?:\s+picture\s+(\d+))?)?\s*:\s*(.+)$", re.I)
CUE_NEW_AFTER_RE = re.compile(r"^new(?:\s+picture\s+(\d+))?\s*[:\-–]\s*(.+)$", re.I)
LTX_MIN_PART = 2.0        # seconds: a cue closer than this to the one before moves on to it
LTX_MAX_PART = 12.0
LTX_MIN_SHOT = 4.0        # seconds: the shortest shot of singing; a line shorter goes with the next


def _section_times(label: str, sections: list) -> list[float]:
    """Where a cue named by a section starts: every section of that name ("chorus"), or the nth ("chorus 2")."""
    key = label.strip().lower()
    exact = [float(sc["start"]) for sc in sections if str(sc.get("name", "")).strip().lower() == key]
    if exact:
        return exact
    m = re.fullmatch(r"(.*?)\s*(\d+)", key)
    word, nth = (m.group(1), int(m.group(2))) if m else (key, None)
    if not word:
        return []
    # sections named exactly so ("chorus"), else any with it in the name ("chorus" in "big chorus")
    hits = [float(sc["start"]) for sc in sections if str(sc.get("name", "")).strip().lower() == word] or \
        [float(sc["start"]) for sc in sections if word in str(sc.get("name", "")).lower()]
    if nth is not None:
        return hits[nth - 1:nth] if 0 < nth <= len(hits) else []
    return hits


def cue_sections(sections: list, total: float) -> list[dict[str, Any]]:
    """The score's sections as the Animate tab offers them for cues: a name that comes more than once is numbered
    ("chorus 2"), with where each starts and ends."""
    named = [sc for sc in sections if sc.get("name") and sc["name"] != "silence"]
    count: dict[str, int] = {}
    for sc in named:
        count[sc["name"]] = count.get(sc["name"], 0) + 1
    seen: dict[str, int] = {}
    out = []
    for i, sc in enumerate(named):
        seen[sc["name"]] = seen.get(sc["name"], 0) + 1
        cue = f"{sc['name']} {seen[sc['name']]}" if count[sc["name"]] > 1 else sc["name"]
        end = float(named[i + 1]["start"]) if i + 1 < len(named) else total
        out.append({"cue": cue, "start": float(sc["start"]), "end": max(end, float(sc["start"]))})
    return out


def parse_cues(text: str, sections: list) -> tuple[str, list[dict[str, Any]]]:
    """The description with its cues taken out, and the cues: lines that start with a time in the song ("1:05 they
    begin to dance"), or with a section of the score ("chorus: the camera rises"); "new" after either starts a new
    scene ("1:05 new: a wide shot of the city"), and "new picture 2" starts it from the second earlier cover."""
    base, cues = [], []
    for line in (text or "").splitlines():
        if SINGER_RE.match(line) and not _section_times("singer", sections):
            continue      # the singer goes into the sung parts' prompts (singer_of)
        if PERFORMANCE_RE.match(line) or STORY_SHOTS_RE.match(line):
            continue      # read by the plan (performance_of, story_shots_of)
        m = CUE_TIME_RE.match(line)
        if m and (m.group(5) or m.group(3)):
            cues.append({"at": int(m.group(1)) * 60 + float(m.group(2)), "new": bool(m.group(3)), "specific": True,
                         "picture": int(m.group(4)) if m.group(4) else None, "text": m.group(5).strip()})
            continue
        m = CUE_SECTION_RE.match(line)
        times = _section_times(m.group(1), sections) if m else []
        if times:
            # "chorus 2" (or a section named exactly so) wins over "chorus" where both land
            specific = len(times) == 1 or any(str(sc.get("name", "")).strip().lower() == m.group(1).strip().lower()
                                              for sc in sections)
            new, pic, said = bool(m.group(2)), m.group(3), m.group(4).strip()
            late = CUE_NEW_AFTER_RE.match(said)      # "interlude: new: ..." as well as "interlude new: ..."
            if not new and late:
                new, pic, said = True, late.group(1), late.group(2).strip()
            for at in times:
                cues.append({"at": at, "new": new, "specific": specific and len(times) == 1,
                             "picture": int(pic) if pic else None, "text": said})
            continue
        base.append(line)
    cues.sort(key=lambda c: c["at"])
    return "\n".join(base).strip(), cues


# Lightweight visual-imagery vs intimate-performance lyric lexicon to bias organic cut placement.
_VISUAL_WORDS_RE = re.compile(
    r"\b(?:rain|storm|clouds?|sky|skies|moon|moonlight|sun|sunlight|stars?|night|dawn|dusk|twilight|shadow|shadows|"
    r"window|windowpane|glass|condensation|street|streetlights?|road|highway|alley|city|town|bridge|tower|walls?|"
    r"floor|floorboards?|roof|door|room|hall|corridor|stairs?|neon|lights?|lamp|lamps|glow|glowing|sparks?|fire|"
    r"flames?|smoke|haze|mist|fog|dust|ash|wind|breeze|snow|ice|water|river|sea|ocean|waves?|harbour|harbor|raindrop|"
    r"puddle|asphalt|concrete|brick|iron|steel|metal|wire|wires|cables?|train|car|cars|vehicle|traffic|wheels?|"
    r"forest|trees?|leaves?|field|hills?|mountain|desert|beach|shore|sand|horizon|clock|mirror|reflection|siren|"
    r"curtain|lantern|candle|skyline|factory|ships?|vessels?|boats?|birds?|wings?|gold|silver|crimson|indigo)\b",
    re.I,
)
_PERSONAL_WORDS_RE = re.compile(
    r"\b(?:i|i'm|i've|i'll|i'd|me|my|mine|myself|you|you're|you've|your|yours|we|we're|our|us|"
    r"heart|soul|mind|skin|eyes|lips|voice|breathe|breath|feel|feeling|love|hate|cry|scream|whisper|sing|call|"
    r"hear|listen|know|want|need|remember|forget|hold|touch|kiss|stay|leave|miss|ache|pain|hurt)\b",
    re.I,
)


def _lyric_imagery_score(text: str) -> float:
    """Score in [-1.0, +1.0]: positive when a sung line paints concrete visual/environmental imagery (favours cutaway),
    negative when it is an intimate personal or vocal-hook line (favours singer)."""
    words = (text or "").strip()
    if not words:
        return 0.0
    vis = len(_VISUAL_WORDS_RE.findall(words))
    per = len(_PERSONAL_WORDS_RE.findall(words))
    raw = (vis * 0.42) - (per * 0.24)
    return max(-1.0, min(1.0, raw))


def _plan_sung_rhythm(
    take_id: str,
    pieces: list[dict[str, Any]],
    full_sections: set[int],
    cutaways: str,
    pacing: str = "balanced",
    rhythm_seed: int = 0,
    director_cuts: dict[str, dict[str, Any]] | None = None,
) -> tuple[set[int], set[int], set[int]]:
    """Choose which sung pieces are cutaways (`away`), which consecutive cutaways hold the same continuous scene
    (`away_hold`, new=False), and which consecutive singer shots hold continuously without cutting (`singer_hold`,
    new=False).

    Breaks the rigid every-x-bars cut metronome by combining:
      1. Gemma Director's Cut decisions when present (`director_cuts`), supporting HOLD after SINGER or CUTAWAY, or
      2. A deterministic seeded organic run-length rhythm biased by each sung line's visual imagery and `pacing`:
         - Continuous 2-line (14-18s / 8-bar) unbroken takes on BOTH cutaways and singer shots.
         - Occasional 3-line cutaway arcs under balanced/long pacing.
         - Punchy 1-line single cuts interspersed so clip durations contrast noticeably across every section.
    """
    if cutaways not in ("some", "many"):
        return set(), set(), set()

    away: set[int] = set()
    away_hold: set[int] = set()
    singer_hold: set[int] = set()
    sung_indices = [idx for idx, pc in enumerate(pieces) if pc["sung"]]
    if not sung_indices:
        return away, away_hold, singer_hold

    chorus_first_sung: list[int] = []
    for sec in sorted(full_sections):
        first_i = next((idx for idx, pc in enumerate(pieces) if pc["section"] == sec and pc["sung"]), None)
        if first_i is not None:
            chorus_first_sung.append(first_i)
    chorus_first_set = set(chorus_first_sung)
    first_full_shot = chorus_first_sung[0] if chorus_first_sung else None

    dcuts = director_cuts if isinstance(director_cuts, dict) else {}
    if dcuts:
        away_chain_len = 0
        singer_chain_len = 0
        for idx, pc in enumerate(pieces):
            if not pc["sung"]:
                away_chain_len = 0
                singer_chain_len = 0
                continue
            entry = dcuts.get(str(idx))
            same_sec = idx > 0 and pieces[idx]["section"] == pieces[idx - 1]["section"]
            if entry and entry.get("camera") == "away":
                away.add(idx)
                singer_chain_len = 0
                can_hold = bool(entry.get("hold") and idx > 0 and (idx - 1) in away and same_sec and away_chain_len < 2)
                if can_hold:
                    away_hold.add(idx)
                    away_chain_len += 1
                else:
                    away_chain_len = 0
            else:
                away_chain_len = 0
                can_hold_s = bool(
                    entry and entry.get("hold") and idx > 0 and pieces[idx - 1]["sung"]
                    and (idx - 1) not in away and same_sec and singer_chain_len < 1
                )
                if can_hold_s:
                    singer_hold.add(idx)
                    singer_chain_len += 1
                else:
                    singer_chain_len = 0
        if all(str(idx) in dcuts for idx in sung_indices):
            return away, away_hold, singer_hold

    seed_key = f"{take_id}:rhythm:{int(rhythm_seed or 0)}"
    rng = random.Random(int(hashlib.sha1(seed_key.encode()).hexdigest()[:12], 16))
    # Allow 2-line singer holds even under 'many' (weighted lower than 'some') so singer clips can also stretch
    # across 2 sung lines (14-16s / 8 bars) instead of always flashing for 1 line.
    max_singer = 2
    max_away = 3 if (cutaways == "many" and pacing in ("balanced", "long")) else 2
    # Continuous unbroken hold rates scale with Pacing so consecutive same-camera lines genuinely hold without cutting.
    p_away_hold = {"quick": 0.72, "balanced": 0.82, "long": 0.88}.get(pacing, 0.80)
    p_singer_hold = {"quick": 0.68, "balanced": 0.78, "long": 0.86}.get(pacing, 0.76)

    norm_counts: dict[str, int] = {}
    for idx in sung_indices:
        key = " ".join(pieces[idx]["sung"].lower().split())[:40]
        if key:
            norm_counts[key] = norm_counts.get(key, 0) + 1

    consec_singer = 0
    consec_away = 0
    last_sec: int | None = None

    for idx, pc in enumerate(pieces):
        if not pc["sung"]:
            consec_singer = 0
            consec_away = 0
            last_sec = pc["section"]
            continue

        if str(idx) in dcuts:
            if idx in away:
                consec_away += 1
                consec_singer = 0
            else:
                consec_singer += 1
                consec_away = 0
            last_sec = pc["section"]
            continue

        is_sec_start = last_sec is not None and pc["section"] != last_sec
        norm_key = " ".join(pc["sung"].lower().split())[:40]
        img = _lyric_imagery_score(pc["sung"])
        if norm_counts.get(norm_key, 0) >= 2:
            img -= 0.25

        choose_away = False
        if idx == first_full_shot:
            if consec_singer >= max_singer and idx > 0 and pieces[idx - 1]["sung"] and (idx - 1) not in away:
                away.add(idx - 1)
                singer_hold.discard(idx - 1)
                consec_singer = 0
            choose_away = False
        elif consec_singer >= max_singer:
            choose_away = True
        elif consec_away >= max_away:
            choose_away = False
        elif idx in chorus_first_set:
            p_away = max(0.08, min(0.45, 0.22 + 0.14 * img))
            choose_away = rng.random() < p_away
        elif consec_away == 1:
            base_stay = (
                {"quick": 0.58, "balanced": 0.66, "long": 0.74}.get(pacing, 0.64)
                if cutaways == "many"
                else {"quick": 0.44, "balanced": 0.54, "long": 0.64}.get(pacing, 0.52)
            )
            if is_sec_start:
                base_stay -= 0.18
            p_stay = max(0.18, min(0.86, base_stay + 0.20 * img))
            choose_away = rng.random() < p_stay
        elif consec_away == 2:
            # Occasional 3-line sustained visual stretch under balanced/long when imagery is vivid (same section only).
            p_third = (0.34 if pacing == "long" else 0.22) + 0.18 * img
            choose_away = (not is_sec_start) and (rng.random() < max(0.05, min(0.55, p_third)))
        elif consec_singer == 1:
            # Stay on the singer for a 2nd consecutive sung line occasionally under 'many' and regularly under 'some'.
            base_stay_s = (
                {"quick": 0.30, "balanced": 0.38, "long": 0.48}.get(pacing, 0.36)
                if cutaways == "many"
                else {"quick": 0.52, "balanced": 0.62, "long": 0.72}.get(pacing, 0.60)
            )
            if is_sec_start:
                base_stay_s -= 0.20
            p_stay_s = max(0.12, min(0.82, base_stay_s - 0.22 * img))
            choose_away = not (rng.random() < p_stay_s)
        else:
            base_open = 0.38 if cutaways == "many" else 0.24
            p_open = max(0.10, min(0.65, base_open + 0.18 * img))
            choose_away = rng.random() < p_open

        if choose_away:
            away.add(idx)
            if not is_sec_start and idx > 0 and (idx - 1) in away:
                prev_held = (idx - 1) in away_hold
                # Allow 1 chained hop (2-line continuous hold, ~14-16s) frequently, and a 2nd hop (~21s) rarely on long
                allow_hop = (not prev_held) or (pacing == "long" and (idx - 2) not in away_hold)
                if allow_hop and rng.random() < (p_away_hold if not prev_held else 0.55):
                    away_hold.add(idx)
            consec_away += 1
            consec_singer = 0
        else:
            if (consec_singer == 1 and not is_sec_start and idx > 0
                    and pieces[idx - 1]["sung"] and (idx - 1) not in away and (idx - 1) not in singer_hold):
                if rng.random() < p_singer_hold:
                    singer_hold.add(idx)
            consec_singer += 1
            consec_away = 0
        last_sec = pc["section"]

    if not away and len(sung_indices) >= 3:
        candidates = [idx for idx in sung_indices[1:] if idx != first_full_shot]
        if candidates:
            best = max(candidates, key=lambda idx: _lyric_imagery_score(pieces[idx]["sung"]))
            away.add(best)
            singer_hold.discard(best)
            singer_hold.discard(best + 1)

    min_singers = 2 if len(sung_indices) >= 4 else 1
    fresh_singers = {idx for idx in sung_indices if idx not in away and idx not in singer_hold}
    if len(fresh_singers) < min_singers:
        need = min_singers - len(fresh_singers)
        for _ in range(need):
            candidates = [idx for idx in sung_indices if idx in away]
            if not candidates:
                break
            best = min(
                candidates,
                key=lambda idx: (
                    (idx - 1 in fresh_singers) or (idx + 1 in fresh_singers),
                    idx in away_hold,
                    _lyric_imagery_score(pieces[idx]["sung"]),
                ),
            )
            away.discard(best)
            away_hold.discard(best)
            away_hold.discard(best + 1)
            singer_hold.discard(best)
            fresh_singers.add(best)

    return away, away_hold, singer_hold


def ltx_plan(take_id: str, settings: dict, sections: list, start: float, length: float,
             lines: list[dict[str, Any]] | None = None,
             beats: dict[str, Any] | None = None,
             chain_overlap: int = 1) -> list[dict[str, Any]]:
    """The parts a video is made in: beat-locked cuts aligned to section downbeats (chorus, bridge, verse, solo,
    outro) and vocal phrase gaps, governed by `ltx_pacing` (quick/balanced/long), `ltx_transition` (zero-drift xfade
    overlaps), and optional per-shot `ltx_overrides`."""
    base = ltx_prompt(take_id, settings, sections)
    _, cues = parse_cues(settings.get("ltx_prompt") or "", sections)
    lines = lines or []
    downbeats = [float(d) for d in ((beats or {}).get("downbeats") or [])]
    all_beats = [float(b) for b in ((beats or {}).get("beats") or [])]
    singer = singer_of(settings.get("ltx_prompt") or "")
    perf, expr, frame = performance_of(settings.get("ltx_prompt") or "")
    who = story_shots_of(settings.get("ltx_prompt") or "")
    cutaways = settings.get("ltx_cutaways")
    cutaways = cutaways if cutaways in CUTAWAYS else "none" if cutaways is False else "some"
    pacing = settings.get("ltx_pacing") if settings.get("ltx_pacing") in LTX_PACINGS else DEFAULTS["ltx_pacing"]
    min_shot, max_part = LTX_PACING_BOUNDS[pacing]
    trans = settings.get("ltx_transition") if settings.get("ltx_transition") in LTX_TRANSITIONS else "cut"
    trans_frames = LTX_TRANS_FRAMES.get(trans, 0)
    overrides = settings.get("ltx_overrides") if isinstance(settings.get("ltx_overrides"), dict) else {}
    end = start + length

    # Section boundaries act as musical cut candidates on beat 1 (major shifts always, softer sections under quick/balanced).
    major_words = ("chorus", "bridge", "hook", "drop", "solo", "outro", "interlude")
    sec_marks: list[dict[str, Any]] = []
    for sc in sorted(sections, key=lambda s: float(s["start"])):
        at = float(sc["start"])
        if not (start + LTX_MIN_PART <= at <= end - LTX_MIN_PART):
            continue
        nm = str(sc.get("name", "")).lower()
        is_major = any(w in nm for w in major_words)
        if pacing == "long" and not is_major:
            continue
        snapped = _snap_to_grid(at, at - 0.8, at + 0.8, downbeats, all_beats) if downbeats else at
        # Only dodge out of a lyric word if one is actively spanning this beat; prefer the downbeat just before it.
        if _inside_line(snapped, lines) is not None:
            gap = _between_lines(snapped, lines, snapped - 1.5, snapped + 1.5)
            snapped = _snap_to_grid(gap, gap - 0.45, gap + 0.45, downbeats, all_beats) if downbeats else gap
        sec_marks.append({"at": snapped, "new": False, "specific": False, "picture": None, "text": "",
                          "section_cut": True, "major": is_major})

    # The stretch's own cues; one at or before its start sets how it begins.
    begin = {"at": start, "new": True, "picture": None, "text": ""}
    for c in cues:
        if c["at"] <= start + 0.05:
            begin = {**c, "at": start, "new": True, "scene": c["new"]}
    # Snap explicit cues to beat 1 when near a downbeat, without cutting through the middle of a sung word.
    snapped_cues = []
    for c in cues:
        at = _between_lines(c["at"], lines, c["at"] - 1.5, c["at"] + 1.5)
        if downbeats:
            beat_at = _snap_to_grid(at, at - 0.75, at + 0.75, downbeats, all_beats)
            if _inside_line(beat_at, lines) is None:
                at = beat_at
        snapped_cues.append({**c, "at": at})

    # Merge explicit cues + musical section boundaries, preserving cue text wherever both fall near the same downbeat.
    raw_marks = sorted(
        [c for c in snapped_cues if start + LTX_MIN_PART <= c["at"] <= end - LTX_MIN_PART] + sec_marks,
        key=lambda m: (m["at"], 0 if not m.get("section_cut") else 1),
    )
    kept = [begin]
    for c in raw_marks:
        min_gap = LTX_MIN_PART if (not c.get("section_cut") or c.get("major")) else min_shot * 0.7
        if c["at"] - kept[-1]["at"] >= min_gap:
            kept.append(c)
        elif len(kept) > 1 and not c.get("section_cut") and (
            kept[-1].get("section_cut") or c.get("specific") or not kept[-1].get("specific")
        ):
            kept[-1] = {**c, "at": kept[-1]["at"]}

    # pieces: each section/cue stretch divided on bar downbeats & lyric phrase gaps according to pacing.
    base_clean = re.sub(r"^\s*Line\s+\d+\s*:\s*", "", base, flags=re.I).strip()
    pieces: list[dict[str, Any]] = []
    last_what = base_clean
    for i, c in enumerate(kept):
        until = kept[i + 1]["at"] if i + 1 < len(kept) else end
        if c.get("section_cut"):
            what = last_what
        elif c.get("scene", c["new"]):
            what = c["text"] or base_clean
            last_what = what
        elif c["text"]:
            # Lead with this section's own narrative scene first, followed concisely by the shared visual style.
            cue_end = c["text"] if c["text"][-1] in ".!?" else c["text"] + "."
            what = f"{cue_end} Visual style: {base_clean}" if base_clean else cue_end
            last_what = what
        else:
            what = base_clean
            last_what = what
        bounds = _bounds(c["at"], until, lines, downbeats, all_beats, min_shot=min_shot, max_part=max_part)
        for j in range(len(bounds) - 1):
            pieces.append({"at": bounds[j], "until": bounds[j + 1], "what": what,
                           "cue_new": c["new"] and j == 0, "picture": c["picture"] if j == 0 else None,
                           "cue_only": c["text"] if (not c.get("section_cut") and c["text"]) else ""})

    by_start = sorted(sections, key=lambda sc: float(sc["start"]))
    cue_list = cue_sections(by_start, max(end, (by_start[-1]["start"] + 10.0) if by_start else end))
    section_starts = [float(sc["start"]) for sc in by_start] or [0.0]
    section_cues = [str(c["cue"]).strip().lower() for c in cue_list]
    sec_pics: dict[str, str] = {}
    for k, v in (settings.get("ltx_section_pics") or {}).items():
        if isinstance(k, str) and isinstance(v, str) and v:
            sec_pics[k.strip().lower()] = v
    for k, sec in ((settings.get("ltx_board") or {}).get("sections") or {}).items():
        if isinstance(k, str) and isinstance(sec, dict) and sec.get("picture"):
            sec_pics[k.strip().lower()] = str(sec["picture"])
    singer_angle_count = 1 + len(settings.get("ltx_singer_angles") or [])
    full_sections = {i for i, sc in enumerate(by_start)
                     if any(w in str(sc.get("name", "")).lower() for w in ("chorus", "bridge", "hook", "drop"))}
    for pc in pieces:
        pc["sung"] = sung_in(pc["at"], pc["until"], lines) if lines else ""
        mid = (pc["at"] + pc["until"]) / 2
        pc["section"] = max([i for i, t in enumerate(section_starts) if t <= mid + 0.01] or [0])
        pc["section_cue"] = section_cues[pc["section"]] if pc["section"] < len(section_cues) else ""
    dcuts = settings.get("ltx_director_cuts") if isinstance(settings.get("ltx_director_cuts"), dict) else {}
    rhythm_seed = int(settings.get("ltx_rhythm_seed") or 0)
    away, away_hold, singer_hold = _plan_sung_rhythm(
        take_id, pieces, full_sections, cutaways,
        pacing=pacing,
        rhythm_seed=rhythm_seed,
        director_cuts=dcuts,
    )
    story_rng = random.Random(int(hashlib.sha1(f"{take_id}:story:{rhythm_seed}".encode()).hexdigest()[:12], 16))
    has_portrait = bool(settings.get("ltx_singer"))
    parts: list[dict[str, Any]] = []
    started = {"singer": False, "story": False}
    story_new: dict[str, Any] | None = None
    last_section, singer_fresh, singer_chain, story_chain, away_chain = None, True, 0, 0, 0
    max_story_chain = {"quick": 2, "balanced": 3, "long": 3}.get(pacing, 3)
    used_sec_pics: set[str] = set()
    singer_fresh_idx = 0
    moves = {"calm": 0, "full": 0}
    for i, pc in enumerate(pieces):
        sung = pc["sung"]
        if pc["section"] != last_section:
            last_section, singer_fresh = pc["section"], True
        if pc["cue_new"]:
            story_new = {"picture": pc["picture"]}
        camera = "away" if i in away else "singer" if sung else "story"
        ov = overrides.get(str(i)) or {}
        if ov.get("camera") in ("singer", "story", "away"):
            camera = ov["camera"]
        prev_camera = parts[-1]["camera"] if parts else None
        sec_cue = pc.get("section_cue") or ""
        sec_pic = sec_pics.get(sec_cue, "")
        singer_angle_idx = 0
        if camera == "singer":
            # Cap chained singer hops to 1 (prevents multi-hop likeness drift even with cutaways="none"
            # without needing a latent_idx=-1 guide that collides with frame 0 and corrupts frames 1..8).
            can_hold_singer = bool(not singer_fresh and prev_camera == "singer" and singer_chain < 1)
            if isinstance(ov.get("hold"), bool):
                new = not (ov["hold"] and can_hold_singer)
            elif can_hold_singer:
                want_s_hold = (i in singer_hold) or (cutaways == "none") or (singer_angle_count <= 1)
                new = not want_s_hold
            else:
                new = True
            singer_fresh = False
            singer_chain = 0 if new else (singer_chain + 1)
            story_chain = 0
            away_chain = 0
            full = pc["section"] in full_sections
            energy = "full" if full else "calm"
            if new:
                if singer_angle_count > 1:
                    singer_angle_idx = singer_fresh_idx % singer_angle_count
                singer_fresh_idx += 1
            prompt = singer_prompt(sung if settings.get("ltx_words", True) else "", singer, moves[energy], full,
                                   perf, expr, frame, has_portrait=has_portrait)
            moves[energy] += 1
            picture: Any = "singer"
        elif camera == "away":
            want_hold = ov["hold"] if isinstance(ov.get("hold"), bool) else (i in away_hold)
            max_away_hops = 2 if pacing == "long" else 1
            can_hold = bool(want_hold and prev_camera in ("away", "story") and away_chain < max_away_hops and not pc["cue_new"])
            new = not can_hold
            singer_chain = 0
            story_chain = 0
            away_chain = 0 if new else (away_chain + 1)
            if new:
                # Use a section's keyframe ONLY on its first fresh story/cutaway shot so repeated cutaways never
                # restart from the exact same still image 3-4 times inside a section.
                if sec_pic and sec_cue not in used_sec_pics:
                    picture = sec_pic
                    used_sec_pics.add(sec_cue)
                else:
                    picture = "none"
            else:
                picture = None
            prompt = story_prompt(pc["what"], True, who)
        else:
            fresh_sec_pic = bool(sec_pic and sec_cue not in used_sec_pics)
            if isinstance(ov.get("hold"), bool):
                can_hold = bool(ov["hold"] and prev_camera in ("story", "away") and story_chain < max_story_chain + 1)
                new = not can_hold
            elif story_new is not None or prev_camera != "story" or fresh_sec_pic or story_chain >= max_story_chain:
                new = True
            else:
                # Organic instrumental shot lengths: mix 1-clip cuts with 2-to-3-clip unbroken continuous sweeps
                # so intros, interludes and solos never feel like a fixed every-x-bars metronome.
                if story_chain == 1:
                    p_hold = {"quick": 0.48, "balanced": 0.66, "long": 0.82}.get(pacing, 0.66)
                else:
                    p_hold = {"quick": 0.0, "balanced": 0.28, "long": 0.52}.get(pacing, 0.28)
                new = not (story_rng.random() < p_hold)
            singer_chain = 0
            away_chain = 0
            story_chain = 1 if new else (story_chain + 1)
            if new:
                if fresh_sec_pic:
                    picture = sec_pic
                    used_sec_pics.add(sec_cue)
                elif story_new and story_new.get("picture"):
                    picture = story_new["picture"]
                elif len(parts) == 0 and who != "place" and not sec_pic:
                    picture = None
                else:
                    picture = "none"
            else:
                picture = None
            story_new = None
            prompt = story_prompt(pc["what"], False, who)
        custom_prompt = False
        if ov.get("prompt"):
            prompt = ov["prompt"]
            custom_prompt = True
        started[camera] = True
        parts.append({"at": pc["at"], "until": pc["until"], "prompt": prompt, "camera": camera, "new": new,
                      "picture": picture if new else None, "sung": sung, "custom_prompt": custom_prompt,
                      "section_cue": sec_cue, "singer_angle_idx": singer_angle_idx,
                      "director_cut": bool(str(i) in dcuts and cutaways in ("some", "many")),
                      "custom_hold": ov.get("hold") if isinstance(ov.get("hold"), bool) else None,
                      "custom_camera": ov.get("camera") if ov.get("camera") in ("singer", "story", "away") else "auto"})

    # Zero-drift frame math: every shot ends on the song's exact timeline. Scene cuts with xfade transitions render
    # `overlap` extra frames ahead of the cut, and chained continuations (new=False) render `chain_overlap` (9 frames
    # = 1+8 = 2 causal VAE latents) overlapping the previous clip's tail so LTX inherits exact object/camera velocity.
    chain_ov = LTX_CHAIN_OVERLAP if int(chain_overlap or 1) >= LTX_CHAIN_OVERLAP else 1
    made = 0
    for idx, p in enumerate(parts):
        target = round((p["until"] - start) * LTX_FPS)
        fresh = p["new"] or not made
        if idx == 0:
            overlap = 0
        elif fresh:
            prev_f = parts[idx - 1]["frames"]
            overlap = min(trans_frames, max(0, prev_f - 12))
        else:
            prev_f = parts[idx - 1]["frames"]
            overlap = chain_ov if (chain_ov > 1 and prev_f >= chain_ov + 12) else 1
        want = target - made + overlap - 1
        k = max(1, round(want / 8))
        frames = 8 * k + 1
        if overlap > frames - 12:
            overlap = max(0, frames - 12) if fresh else 1
        p["frames"] = frames
        p["overlap"] = overlap
        p["transition"] = trans if (idx > 0 and fresh and overlap > 1) else "cut"
        p["audio_at"] = start + max(0, made - overlap) / LTX_FPS
        made += p["frames"] - overlap
        p["new"] = fresh
    return parts


def _bounds(a: float, until: float, lines: list[dict[str, Any]],
            downbeats: list[float] | None = None, beats: list[float] | None = None, *,
            min_shot: float = LTX_MIN_SHOT, max_part: float = LTX_MAX_PART) -> list[float]:
    """Where a stretch is cut: snapped onto bar downbeats (beat 1) inside gaps between sung lines according to
    `min_shot` and `max_part`; instrumental stretches split cleanly onto bar downbeats."""
    downbeats = downbeats or []
    beats = beats or []
    inside = [ln for ln in lines if a < (ln["start"] + ln["end"]) / 2 < until]
    cuts: list[tuple[float, float]] = []
    if inside:
        # Before the first sung line: snap to beat 1 right before the vocal enters.
        pre = inside[0]["start"] - 0.1
        if downbeats and pre - a >= LTX_MIN_PART:
            pre = _snap_to_grid(pre, max(a + LTX_MIN_PART, pre - 1.5), inside[0]["start"] + 0.05, downbeats, beats)
        cuts.append((pre, max(LTX_MIN_PART, min_shot * 0.55)))
        # Between sung lines: prefer a bar downbeat inside the quiet gap, else nearest beat, else midpoint.
        for x, y in zip(inside, inside[1:]):
            mid = (x["end"] + y["start"]) / 2
            if downbeats or beats:
                c_at = _snap_to_grid(mid, x["end"] - 0.12, y["start"] + 0.08, downbeats, beats)
            else:
                c_at = mid
            cuts.append((c_at, min_shot))
        # After the last sung line: snap to the downbeat right after the final phrase finishes.
        post = inside[-1]["end"] + 0.1
        if downbeats and until - post >= LTX_MIN_PART:
            post = _snap_to_grid(post, inside[-1]["end"] - 0.05, min(until - LTX_MIN_PART, post + 1.5), downbeats, beats)
        cuts.append((post, max(LTX_MIN_PART, min_shot * 0.55)))

    bounds = [a]
    for cut, shortest in sorted(cuts):
        if cut - bounds[-1] >= shortest and until - cut >= max(LTX_MIN_PART, min_shot * 0.55):
            bounds.append(cut)
    bounds.append(until)

    out = [a]
    for lo, hi in zip(bounds, bounds[1:]):
        at = lo
        while hi - at > max_part:
            pieces = math.ceil((hi - at) / max_part)
            target = at + (hi - at) / pieces
            win_lo = at + max(LTX_MIN_PART, min_shot * 0.6)
            win_hi = min(at + max_part, hi - max(LTX_MIN_PART, min_shot * 0.55))
            if win_lo > win_hi:
                break
            cand = _between_lines(target, lines, win_lo, win_hi)
            if downbeats or beats:
                # Snap instrumental/phrase splits onto bar downbeats (without jumping into a sung word).
                b_lo = max(win_lo, cand - 1.8)
                b_hi = min(win_hi, cand + 1.8)
                beat_cand = _snap_to_grid(cand, b_lo, b_hi, downbeats, beats)
                if _inside_line(beat_cand, lines) is None:
                    cand = beat_cand
            at = cand
            out.append(at)
        out.append(hi)
    return out


def resolve_picture_spec(take_id: str, spec: Any) -> Path:
    """Resolve a picture spec ('cover', 'u:<pool_id>', history id, or 1-based history index) to its file Path."""
    if isinstance(spec, int):
        return picture_for_cue(take_id, spec)
    s = str(spec or "").strip()
    if s.startswith("u:"):
        up = artwork.pool_path(s[2:])
        if up:
            return up
    if s and artwork.HISTORY_ID_RE.match(s):
        p = artwork.history_dir(take_id) / f"{s}.png"
        clean = p.with_name(f"{s}.base.png")
        if clean.is_file():
            return clean
        if p.is_file():
            return p
    return picture_paths(take_id, {})[0]


def singer_angle_pictures(take_id: str, settings: dict) -> list[Path]:
    """Return the primary singer portrait followed by any configured companion singer angles."""
    out = [singer_picture(take_id, settings)]
    seen = {str(out[0])}
    for ref in settings.get("ltx_singer_angles") or []:
        p = resolve_picture_spec(take_id, ref)
        if p.is_file() and str(p) not in seen:
            out.append(p)
            seen.add(str(p))
    return out


def singer_picture(take_id: str, settings: dict) -> Path:
    """The picture the singer's shots start from: an uploaded picture or the earlier cover chosen for it (its clean
    copy if it has one), else the cover."""
    hid = settings.get("ltx_singer") or ""
    return resolve_picture_spec(take_id, hid) if hid else picture_paths(take_id, {})[0]


def picture_for_cue(take_id: str, n: int | None) -> Path:
    """The picture a new scene starts from: the cover, or the nth earlier cover (as the Storyboard lists them)."""
    if n:
        hist = artwork.list_history(take_id)
        if 0 < n <= len(hist):
            p = artwork.history_dir(take_id) / f"{hist[n - 1]['id']}.png"
            clean = p.with_name(f"{hist[n - 1]['id']}.base.png")
            if clean.is_file():
                return clean
            if p.is_file():
                return p
    return picture_paths(take_id, {})[0]


def ltx_enhance_graph(prompt: str, seed: int, image: str | None = None) -> dict[str, Any]:
    """Standalone Gemma prompt enhancement pass (run once upfront before loading LTX-2.5 so the engine never holds
    both Gemma 4 E4B and Gemma 4 12B + LTX 22B in memory at the same time)."""
    g: dict[str, tuple[str, dict[str, Any]]] = {
        "6": ("CLIPLoader", {"clip_name": config.LYRICS_MODEL, "type": "ltxv", "device": "default"}),
        "7": ("TextGenerateLTX2Prompt", {
            "clip": ["6", 0], "max_length": 600, "thinking": False, "use_default_template": True,
            "prompt": prompt.strip() + " Any lettering in the picture stays exactly as it is written.",
            "sampling_mode": "on", "sampling_mode.temperature": 0.7, "sampling_mode.top_k": 64,
            "sampling_mode.top_p": 0.95, "sampling_mode.min_p": 0.05, "sampling_mode.repetition_penalty": 1.15,
            "sampling_mode.seed": seed}),
        "8": ("PreviewAny", {"source": ["7", 0]}),
    }
    if image:
        g["10"] = ("LoadImage", {"image": image})
        g["11"] = ("LTXVPreprocess", {"image": ["10", 0], "img_compression": 18})
        g["7"][1]["image"] = ["11", 0]
    return {k: {"class_type": c, "inputs": i} for k, (c, i) in g.items()}


def ltx_batch_encode_graph(items: list[tuple[str, str]]) -> dict[str, Any]:
    """Load Gemma 4 12B ONCE and encode every shot prompt into cached .pt files via YeufonicSaveCond, eliminating
    repeated 14.6 GB text-encoder reloads across multi-shot LTX renders."""
    g: dict[str, tuple[str, dict[str, Any]]] = {
        "3": ("CLIPLoader", {"clip_name": LTX_FILES["text"], "type": "ltxv", "device": "default"}),
    }
    for idx, (cond_name, prompt_text) in enumerate(items):
        g[f"e{idx}"] = ("CLIPTextEncode", {"text": prompt_text, "clip": ["3", 0]})
        g[f"s{idx}"] = ("YeufonicSaveCond", {"conditioning": [f"e{idx}", 0], "name": cond_name})
    return {k: {"class_type": c, "inputs": i} for k, (c, i) in g.items()}


def ltx_sizes_for(fmt: str, quality: str = "standard") -> tuple[int, int]:
    """Internal LTX diffusion resolution for (format, quality)."""
    if quality in ("draft", "fast") and fmt in LTX_DRAFT_SIZES:
        return LTX_DRAFT_SIZES[fmt]
    return LTX_SIZES[fmt]


def ltx_graph(image: str | None, audio: str, prompt: str, width: int, height: int, frames: int, seed: int, name: str,
              strength: float = 0.68, enhance: bool = False, words_only: bool = False,
              quality: str = "standard", cond_name: str | None = None,
              guide_image: str | None = None, guide_strength: float = 0.85,
              save_latent: str | None = None, tail_video: str | None = None) -> dict[str, Any]:
    """LTX-2.5 from a picture (or multi-frame clip tail) and a stretch of audio.
    - `quality="standard"`: half-size Stage 1 + x2 latent upscaler + 3-step high-res Stage 2.
    - `quality="draft"`: Stage 1 only at (width, height) = half of LTX_SIZES (~3-4x faster, lowest GPU load);
      when `save_latent` is given, also writes the Stage-1 video + audio latents via YeufonicSaveLatent so the
      approved Draft can be upgraded 1-to-1 to High Quality with `ltx_upgrade_graph`.
    - `cond_name`: loads pre-encoded prompt conditioning via YeufonicLoadCond (zero text-encoder VRAM!).
    - `tail_video`: loads a 9-frame mp4 tail via YeufonicLoadClipFrames so chained continuations inherit exact
      3D velocity and motion direction from the preceding clip instead of reversing from a single still frame.
    - `guide_image`: attaches a clean visual reference latent at `latent_idx=-1` (before frame 0) via
      LTXVAddLatentGuide and strips it with LTXVCropGuides."""
    f = LTX_FILES
    use_img = bool((image or tail_video) and not words_only)
    use_guide = bool(use_img and guide_image)
    draft = quality in ("draft", "fast")
    s1_w, s1_h = (width, height) if draft else (width // 2, height // 2)
    g: dict[str, tuple[str, dict[str, Any]]] = {
        "1": ("UNETLoader", {"unet_name": f["unet"], "weight_dtype": "default"}),
        "2": ("VAELoader", {"vae_name": f["vae"]}),
        "4": ("VAELoader", {"vae_name": f["audio_vae"]}),
        "12": ("LoadAudio", {"audio": audio}),
        "13": ("LTXVAudioVAEEncode", {"audio": ["12", 0], "audio_vae": ["4", 0]}),
        "14": ("SolidMask", {"value": 0.0, "width": s1_w, "height": s1_h}),
        "15": ("SetLatentNoiseMask", {"samples": ["13", 0], "mask": ["14", 0]}),
        "21": ("ConditioningZeroOut", {"conditioning": ["20", 0]}),
        "22": ("LTXVConditioning", {"positive": ["20", 0], "negative": ["21", 0], "frame_rate": float(LTX_FPS)}),
        "30": ("EmptyLTXVLatentVideo", {"width": s1_w, "height": s1_h, "length": frames, "batch_size": 1}),
        "34": ("RandomNoise", {"noise_seed": seed}),
        "35": ("KSamplerSelect", {"sampler_name": "euler_ancestral"}),
        "36": ("ManualSigmas", {"sigmas": "1.0, 0.99375, 0.9875, 0.98125, 0.975, 0.909375, 0.725, 0.421875, 0.0"}),
        "37": ("SamplerCustomAdvanced", {"noise": ["34", 0], "guider": ["33", 0], "sampler": ["35", 0],
                                         "sigmas": ["36", 0], "latent_image": ["32", 0]}),
        "38": ("LTXVSeparateAVLatent", {"av_latent": ["37", 0]}),
        "49": ("YeufonicSaveClip", {"images": ["48", 0], "fps": float(LTX_FPS), "name": name}),
    }
    if cond_name:
        g["20"] = ("YeufonicLoadCond", {"name": cond_name})
    else:
        g["3"] = ("CLIPLoader", {"clip_name": f["text"], "type": "ltxv", "device": "default"})
        g["20"] = ("CLIPTextEncode", {"text": prompt, "clip": ["3", 0]})

    if use_img:
        if tail_video:
            g["10"] = ("YeufonicLoadClipFrames", {"name": tail_video})
        else:
            g["10"] = ("LoadImage", {"image": image})
        g["11"] = ("LTXVPreprocess", {"image": ["10", 0], "img_compression": 18})
        g["31"] = ("LTXVImgToVideoInplace", {"vae": ["2", 0], "image": ["11", 0], "latent": ["30", 0],
                                             "strength": strength, "bypass": False})

    if use_guide:
        g["g0"] = ("LoadImage", {"image": guide_image})
        g["g1"] = ("ImageScale", {"image": ["g0", 0], "upscale_method": "lanczos", "width": s1_w, "height": s1_h, "crop": "center"})
        g["g2"] = ("LTXVPreprocess", {"image": ["g1", 0], "img_compression": 18})
        g["g3"] = ("VAEEncode", {"pixels": ["g2", 0], "vae": ["2", 0]})
        g["ga1"] = ("LTXVAddLatentGuide", {
            "positive": ["22", 0], "negative": ["22", 1], "vae": ["2", 0],
            "latent": ["31", 0], "guiding_latent": ["g3", 0],
            "latent_idx": -1, "strength": float(guide_strength),
        })
        g["32"] = ("LTXVConcatAVLatent", {"video_latent": ["ga1", 2], "audio_latent": ["15", 0]})
        g["33"] = ("LTXVDualCFGGuider", {"model": ["1", 0], "positive": ["ga1", 0], "negative": ["ga1", 1],
                                         "video_cfg": 1.0, "audio_cfg": 1.0})
        g["gc1"] = ("LTXVCropGuides", {"positive": ["ga1", 0], "negative": ["ga1", 1], "latent": ["38", 0]})
        s1_video_out = ["gc1", 2]
    else:
        g["32"] = ("LTXVConcatAVLatent", {"video_latent": ["31", 0] if use_img else ["30", 0], "audio_latent": ["15", 0]})
        g["33"] = ("LTXVDualCFGGuider", {"model": ["1", 0], "positive": ["22", 0], "negative": ["22", 1],
                                         "video_cfg": 1.0, "audio_cfg": 1.0})
        s1_video_out = ["38", 0]

    if draft:
        if save_latent:
            g["50"] = ("YeufonicSaveLatent", {
                "video_latent": s1_video_out,
                "audio_latent": ["38", 1],
                "name": save_latent,
            })
        g["48"] = ("VAEDecodeTiled", {"samples": s1_video_out, "vae": ["2", 0], "tile_size": 512, "overlap": 64,
                                      "temporal_size": 64, "temporal_overlap": 16})
    else:
        g["5"] = ("LatentUpscaleModelLoader", {"model_name": f["upscaler"]})
        g["40"] = ("LTXVLatentUpsampler", {"samples": s1_video_out, "upscale_model": ["5", 0], "vae": ["2", 0]})
        if use_img:
            g["41"] = ("LTXVImgToVideoInplace", {"vae": ["2", 0], "image": ["11", 0], "latent": ["40", 0],
                                                 "strength": 1.0, "bypass": False})
        if use_guide:
            g["g4"] = ("ImageScale", {"image": ["g0", 0], "upscale_method": "lanczos", "width": width, "height": height, "crop": "center"})
            g["g5"] = ("LTXVPreprocess", {"image": ["g4", 0], "img_compression": 18})
            g["g6"] = ("VAEEncode", {"pixels": ["g5", 0], "vae": ["2", 0]})
            g["ga2"] = ("LTXVAddLatentGuide", {
                "positive": ["22", 0], "negative": ["22", 1], "vae": ["2", 0],
                "latent": ["41", 0], "guiding_latent": ["g6", 0],
                "latent_idx": -1, "strength": min(0.80, float(guide_strength)),
            })
            g["42"] = ("LTXVConcatAVLatent", {"video_latent": ["ga2", 2], "audio_latent": ["38", 1]})
            g["43"] = ("LTXVDualCFGGuider", {"model": ["1", 0], "positive": ["ga2", 0], "negative": ["ga2", 1],
                                             "video_cfg": 1.0, "audio_cfg": 1.0})
            g["gc2"] = ("LTXVCropGuides", {"positive": ["ga2", 0], "negative": ["ga2", 1], "latent": ["47", 0]})
            s2_video_out = ["gc2", 2]
        else:
            g["42"] = ("LTXVConcatAVLatent", {"video_latent": ["41", 0] if use_img else ["40", 0], "audio_latent": ["38", 1]})
            g["43"] = ("LTXVDualCFGGuider", {"model": ["1", 0], "positive": ["22", 0], "negative": ["22", 1],
                                             "video_cfg": 1.0, "audio_cfg": 1.0})
            s2_video_out = ["47", 0]
        g["44"] = ("RandomNoise", {"noise_seed": seed + 1})
        g["45"] = ("ManualSigmas", {"sigmas": "0.85, 0.7250, 0.4219, 0.0"})
        g["46"] = ("SamplerCustomAdvanced", {"noise": ["44", 0], "guider": ["43", 0], "sampler": ["35", 0],
                                             "sigmas": ["45", 0], "latent_image": ["42", 0]})
        g["47"] = ("LTXVSeparateAVLatent", {"av_latent": ["46", 0]})
        g["48"] = ("VAEDecodeTiled", {"samples": s2_video_out, "vae": ["2", 0], "tile_size": 512, "overlap": 64,
                                      "temporal_size": 64, "temporal_overlap": 16})
    return {k: {"class_type": c, "inputs": i} for k, (c, i) in g.items()}


def ltx_upgrade_graph(latent_file: str, image: str | None, prompt: str, width: int, height: int, seed: int, name: str,
                      words_only: bool = False, cond_name: str | None = None,
                      guide_image: str | None = None, guide_strength: float = 0.85,
                      tail_video: str | None = None) -> dict[str, Any]:
    """Stage-2-only LTX-2.5 upgrade graph: loads a shot's saved Stage-1 video + audio latents from `latent_file`,
    applies the x2 spatial latent upscaler, anchors the crisp full-resolution starting frame (or 9-frame tail) and
    optional portrait guide, runs the 3 high-res refining steps, and decodes the 768p clip without re-running Stage 1."""
    f = LTX_FILES
    use_img = bool((image or tail_video) and not words_only)
    use_guide = bool(use_img and guide_image)
    g: dict[str, tuple[str, dict[str, Any]]] = {
        "1": ("UNETLoader", {"unet_name": f["unet"], "weight_dtype": "default"}),
        "2": ("VAELoader", {"vae_name": f["vae"]}),
        "5": ("LatentUpscaleModelLoader", {"model_name": f["upscaler"]}),
        "6": ("YeufonicLoadLatent", {"name": latent_file}),
        "21": ("ConditioningZeroOut", {"conditioning": ["20", 0]}),
        "22": ("LTXVConditioning", {"positive": ["20", 0], "negative": ["21", 0], "frame_rate": float(LTX_FPS)}),
        "35": ("KSamplerSelect", {"sampler_name": "euler_ancestral"}),
        "40": ("LTXVLatentUpsampler", {"samples": ["6", 0], "upscale_model": ["5", 0], "vae": ["2", 0]}),
        "44": ("RandomNoise", {"noise_seed": seed + 1}),
        "45": ("ManualSigmas", {"sigmas": "0.85, 0.7250, 0.4219, 0.0"}),
        "46": ("SamplerCustomAdvanced", {"noise": ["44", 0], "guider": ["43", 0], "sampler": ["35", 0],
                                         "sigmas": ["45", 0], "latent_image": ["42", 0]}),
        "47": ("LTXVSeparateAVLatent", {"av_latent": ["46", 0]}),
        "49": ("YeufonicSaveClip", {"images": ["48", 0], "fps": float(LTX_FPS), "name": name}),
    }
    if cond_name:
        g["20"] = ("YeufonicLoadCond", {"name": cond_name})
    else:
        g["3"] = ("CLIPLoader", {"clip_name": f["text"], "type": "ltxv", "device": "default"})
        g["20"] = ("CLIPTextEncode", {"text": prompt, "clip": ["3", 0]})

    if use_img:
        if tail_video:
            g["10"] = ("YeufonicLoadClipFrames", {"name": tail_video})
        else:
            g["10"] = ("LoadImage", {"image": image})
        g["11"] = ("LTXVPreprocess", {"image": ["10", 0], "img_compression": 18})
        g["41"] = ("LTXVImgToVideoInplace", {"vae": ["2", 0], "image": ["11", 0], "latent": ["40", 0],
                                             "strength": 1.0, "bypass": False})

    if use_guide:
        g["g0"] = ("LoadImage", {"image": guide_image})
        g["g4"] = ("ImageScale", {"image": ["g0", 0], "upscale_method": "lanczos", "width": width, "height": height, "crop": "center"})
        g["g5"] = ("LTXVPreprocess", {"image": ["g4", 0], "img_compression": 18})
        g["g6"] = ("VAEEncode", {"pixels": ["g5", 0], "vae": ["2", 0]})
        g["ga2"] = ("LTXVAddLatentGuide", {
            "positive": ["22", 0], "negative": ["22", 1], "vae": ["2", 0],
            "latent": ["41", 0], "guiding_latent": ["g6", 0],
            "latent_idx": -1, "strength": min(0.80, float(guide_strength)),
        })
        g["42"] = ("LTXVConcatAVLatent", {"video_latent": ["ga2", 2], "audio_latent": ["6", 1]})
        g["43"] = ("LTXVDualCFGGuider", {"model": ["1", 0], "positive": ["ga2", 0], "negative": ["ga2", 1],
                                         "video_cfg": 1.0, "audio_cfg": 1.0})
        g["gc2"] = ("LTXVCropGuides", {"positive": ["ga2", 0], "negative": ["ga2", 1], "latent": ["47", 0]})
        s2_video_out = ["gc2", 2]
    else:
        g["42"] = ("LTXVConcatAVLatent", {"video_latent": ["41", 0] if use_img else ["40", 0], "audio_latent": ["6", 1]})
        g["43"] = ("LTXVDualCFGGuider", {"model": ["1", 0], "positive": ["22", 0], "negative": ["22", 1],
                                         "video_cfg": 1.0, "audio_cfg": 1.0})
        s2_video_out = ["47", 0]
    g["48"] = ("VAEDecodeTiled", {"samples": s2_video_out, "vae": ["2", 0], "tile_size": 512, "overlap": 64,
                                  "temporal_size": 64, "temporal_overlap": 16})
    return {k: {"class_type": c, "inputs": i} for k, (c, i) in g.items()}


def ltx_start(take: dict, job: dict, total: float, lines: list[dict[str, Any]] | None = None,
              sections: list[dict[str, Any]] | None = None) -> float:
    """Where a clip or preview starts: where asked, else beat 1 of the first chorus, else the first sung line
    (for No score takes), else the start."""
    if job.get("start") is not None:
        return max(0.0, float(job["start"]))
    if job["length"] == "full" and not job["preview"]:
        return 0.0
    secs = sections if sections is not None else ((timing_of(take.get("abc")) or {}).get("sections") or [])
    for sec in secs:
        if "chorus" in str(sec.get("name", "")).lower() and float(sec.get("start") or 0) < total - 5:
            return float(sec["start"])
    if lines:
        for ln in lines:
            at = float(ln.get("start") or 0.0)
            if 0.0 <= at < total - 5:
                return max(0.0, at - 0.15)
    return 0.0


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
        eng_q = (meta.get("engine") or {}).get("quality")
        render_q = "draft" if eng_q in ("draft", "fast") else eng_q
        cur_cmp = {k: v for k, v in current.items() if k != "ltx_quality"}
        meta_s = meta.get("settings")
        meta_cmp = {k: v for k, v in meta_s.items() if k != "ltx_quality"} if isinstance(meta_s, dict) else meta_s
        out.append({"name": mp4.stem, "format": meta.get("format"), "length": meta.get("length"),
                    "seconds": meta.get("seconds"), "start": meta.get("start"), "bytes": st.st_size,
                    "made": int(st.st_mtime), "v": st.st_mtime_ns, "quality": render_q,
                    "stale_picture": meta.get("stamp") != stamp, "stale_settings": meta_cmp != cur_cmp})
    out.sort(key=lambda r: r["made"], reverse=True)
    return out


def full_render(take_id: str) -> Path | None:
    """The newest whole-song animation, for the take's video download."""
    for r in renders(take_id):
        if r["length"] == "full":
            return folder(take_id) / f"{r['name']}.mp4"
    return None


def full_render_info(take_id: str) -> dict[str, Any] | None:
    """Fast lookup of the newest whole-song rendered video for a take (stat-only, zero JSON/hash reads)."""
    d = folder(take_id)
    if not d.is_dir():
        return None
    best: tuple[int, str] | None = None
    for fmt in ("landscape", "square", "vertical"):
        p = d / f"{fmt}-full.mp4"
        try:
            st = p.stat()
        except OSError:
            continue
        if best is None or st.st_mtime_ns > best[0]:
            best = (st.st_mtime_ns, f"{fmt}-full")
    if not best:
        return None
    v, name = best
    return {"name": name, "url": f"/api/takes/{take_id}/animation/{name}.mp4?v={v}", "v": v}


def delete_render(take_id: str, name: str) -> bool:
    if not RENDER_NAME_RE.match(name):
        return False
    gone = False
    for suffix in (".mp4", ".json"):
        p = folder(take_id) / f"{name}{suffix}"
        if p.exists():
            p.unlink()
            gone = True
    if delete_parts(take_id, name):
        gone = True
    return gone


# ------------------------------------------------------------------------------------------------ LTX checkpoints / parts

def parts_dir(take_id: str, name: str) -> Path:
    return folder(take_id) / "parts" / name


def load_parts_plan(take_id: str, name: str) -> dict[str, Any] | None:
    if not RENDER_NAME_RE.match(name):
        return None
    p = parts_dir(take_id, name) / "plan.json"
    if not p.is_file():
        return None
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) and isinstance(data.get("parts"), list) else None
    except (OSError, ValueError):
        return None


def save_parts_plan(take_id: str, name: str, data: dict[str, Any]) -> Path:
    d = parts_dir(take_id, name)
    d.mkdir(parents=True, exist_ok=True)
    data = {**data, "name": name, "updated": time.time()}
    dest = d / "plan.json"
    tmp = d / "plan.tmp"
    tmp.write_text(json.dumps(data, indent=1), encoding="utf-8")
    tmp.replace(dest)
    return dest


def delete_parts(take_id: str, name: str) -> bool:
    if not RENDER_NAME_RE.match(name):
        return False
    import shutil
    d = parts_dir(take_id, name)
    if d.is_dir():
        shutil.rmtree(d, ignore_errors=True)
        return True
    return False


def parts_state(take_id: str, name: str) -> dict[str, Any] | None:
    """Public summary of saved LTX checkpointed parts for one render target (for live strip, resume and re-roll)."""
    data = load_parts_plan(take_id, name)
    if not data:
        return None
    d = parts_dir(take_id, name)
    plan_q = "draft" if data.get("quality") in ("draft", "fast") else "standard"
    upgrading = bool(data.get("upgrading"))
    items = []
    done_count = 0
    hq_done = 0
    latents_ready = 0
    for idx, p in enumerate(data.get("parts") or []):
        clip_path = d / (p.get("clip") or f"p{idx:03d}.mp4")
        thumb_path = d / (p.get("thumb") or f"p{idx:03d}.jpg")
        latent_path = d / (p.get("latent") or f"p{idx:03d}-s1.pt")
        has_clip = clip_path.is_file() and clip_path.stat().st_size > 0
        has_thumb = thumb_path.is_file() and thumb_path.stat().st_size > 0
        has_latent = latent_path.is_file() and latent_path.stat().st_size > 0
        is_done = bool(p.get("done")) and has_clip
        raw_pq = p.get("quality")
        part_q = "draft" if raw_pq in ("draft", "fast") else (raw_pq or plan_q)
        if is_done:
            done_count += 1
            if part_q == "standard":
                hq_done += 1
            if has_latent:
                latents_ready += 1
        items.append({
            "index": idx,
            "at": p.get("at", 0.0),
            "until": p.get("until", 0.0),
            "frames": p.get("frames", 0),
            "camera": p.get("camera", "story"),
            "new": bool(p.get("new")),
            "sung": p.get("sung") or "",
            "prompt": p.get("prompt") or "",
            "enhanced": p.get("enhanced") or "",
            "done": is_done,
            "quality": part_q,
            "has_clip": has_clip,
            "has_thumb": has_thumb,
            "has_latent": has_latent,
            "v": clip_path.stat().st_mtime_ns if has_clip else 0,
        })
    total = len(items)
    mp4_exists = (folder(take_id) / f"{name}.mp4").is_file()
    can_upgrade = total > 0 and done_count == total and (plan_q == "draft" or upgrading) and hq_done < total
    return {
        "name": name,
        "format": data.get("format"),
        "length": data.get("length"),
        "start": data.get("start", 0.0),
        "seconds": data.get("seconds", 0.0),
        "done": done_count,
        "hq_done": hq_done,
        "total": total,
        "complete": total > 0 and done_count == total and mp4_exists,
        "resumable": total > 0 and done_count > 0 and not (done_count == total and mp4_exists),
        "can_upgrade": can_upgrade,
        "upgrading": upgrading,
        "has_latents": total > 0 and latents_ready == total,
        "vocal_isolated": bool(data.get("vocal_isolated")),
        "beat_locked": bool(data.get("beat_locked")),
        "quality": plan_q,
        "transition": data.get("transition") or "cut",
        "sync_source": data.get("sync_source") or "none",
        "updated": data.get("updated") or 0,
        "parts": items,
    }


def all_parts_states(take_id: str) -> dict[str, dict[str, Any]]:
    root = folder(take_id) / "parts"
    if not root.is_dir():
        return {}
    out: dict[str, dict[str, Any]] = {}
    for sub in sorted(root.iterdir()):
        if sub.is_dir() and RENDER_NAME_RE.match(sub.name):
            st = parts_state(take_id, sub.name)
            if st:
                out[sub.name] = st
    return out


def estimate_ltx(parts_count: int, quality: str = "standard", enhance: bool = False,
                 cond_cached: bool = False) -> dict[str, int]:
    """Rough render-time estimate in seconds calibrated for a 16 GB GPU."""
    n = max(0, int(parts_count))
    if quality in ("draft", "fast"):
        lo_per, hi_per = (15, 22) if cond_cached else (28, 38)
    elif quality == "upgrade":
        lo_per, hi_per = (32, 44) if cond_cached else (45, 58)
    else:
        lo_per, hi_per = (46, 62) if cond_cached else (65, 82)
    extra = (20 if cond_cached and n > 1 else 0) + (n * 3 if enhance else 0)
    return {"parts": n, "seconds_low": n * lo_per + extra, "seconds_high": n * hi_per + extra}


def forget_take(take_id: str) -> None:
    """A take deleted for good takes its animations with it."""
    import shutil
    shutil.rmtree(folder(take_id), ignore_errors=True)


# ------------------------------------------------------------------------------------------------ jobs

def new_job(take_id: str, *, preview: bool, fmt: str, length: str, clip_seconds: float, start: float | None,
            settings: dict, resume: bool = False, reroll_name: str | None = None,
            reroll_index: int | None = None, reroll_prompt: str | None = None,
            shot_seconds: float | None = None, upgrade_name: str | None = None) -> dict[str, Any]:
    now = time.time()
    for jid, old in list(JOBS.items()):
        if old.get("finished") and now - old["finished"] > JOB_KEEP:
            JOBS.pop(jid, None)
    job = {"id": uuid.uuid4().hex[:12], "take_id": take_id, "preview": preview, "format": fmt, "length": length,
           "clip_seconds": clip_seconds, "shot_seconds": shot_seconds, "start": start, "settings": settings,
           "resume": bool(resume), "reroll_name": reroll_name, "reroll_index": reroll_index,
           "reroll_prompt": reroll_prompt, "upgrade_name": upgrade_name, "state": "queued", "progress": 0.0,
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

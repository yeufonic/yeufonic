"""A take's music video (#86): the settings, the plan of its shots, what the video model (LTX-2.5) is asked for, and the
videos kept.  video.py makes them; the engine draws the frames on the GPU and the app adds the take's audio.

Kept per take in data/art/anim/<take id>/: settings.json, the videos (<format>-<length>.mp4, each with a .json saying
what it was made from), the shots of each (parts/), and the videos set aside for a newer one (versions/)."""
from __future__ import annotations

import difflib
import hashlib
import json
import logging
import math
import os
import random
import re
import shutil
import statistics
import threading
import time
import uuid
from collections.abc import Callable
from pathlib import Path
from typing import Any

from . import aligner, artwork, clicktrack, config, dynamics, forced_align, singer_details, treatments, voices
from .db import get_setting
from .winfiles import move_folder, replace_file

log = logging.getLogger("yue2.animation")

FORMATS = {"square": (1080, 1080), "vertical": (1080, 1920), "landscape": (1920, 1080)}
CLIP_SECONDS = (15, 30, 60)

SINGER_VIEWS = ("front", "side", "far")
MAX_PHOTOS = 9      # of the singer, beside the main one
MAX_DETAILS = 24    # singers of a take with something set about them
MAX_ANGLES = MAX_PHOTOS + 3     # those, and the ones drawn from them

DEFAULTS: dict[str, Any] = {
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
    # Render quality ("standard": 2-stage with latent upscaler; "large": the same with more pixels; "draft": Stage 1
    # only, at half the size, with saved latents for 1-click upgrade to High Quality).
    "ltx_quality": "standard",
    # Film grain over the finished video: put on when its shots are joined, so it can be changed after they are made.
    "ltx_grain": False,
    # Cut pacing ("quick": per-line cuts; "balanced": 2-line musical phrases; "long": sustained takes).
    "ltx_pacing": "balanced",
    # Transition between scenes ("cut", "mixed": cuts, and one of the others into a new section; "fade" dissolve, "fadeblack", "fadewhite" flash, "smoothleft" wipe, "hblur").
    "ltx_transition": "cut",
    # Changes to single shots, made in the Storyboard: {"s68900": {"camera": "away", "prompt": "...", "hold": True,
    # "at": 68.9, "until": 80.1, "sung": "..."}}.  Each keeps the place in the song it was made at (place_edits),
    # so it stays with that moment when the cuts move.
    "ltx_overrides": {},
    # Seed for organic cut rhythm (0 derives a stable seed from take_id; Shuffle cuts bumps it).
    "ltx_rhythm_seed": 0,
    # Optional Gemma Director's Cut per-shot camera/hold choices, kept to their place in the same way.
    "ltx_director_cuts": {},
    # Cutaways from the singer to the place over sung lines: "none", "some", "many", or "all" (the singer is never
    # shown); and the picture the singer's
    # shots start from: an earlier cover's id, or "" for the cover.
    "ltx_cutaways": "some",
    "ltx_singer": "",
    # A second singer's picture, for a song whose lyrics cue a man's lines and a woman's: they sing the lines the main one
    # does not (with_voices).  "" for one singer throughout.  Lyrics that mark no voices are a duet once there is one.
    "ltx_singer_2": "",
    # The main singer's voice where there are two, "male" or "female": "" as the style or the lyrics say (voices_in).
    "ltx_voice": "",
    # Additional consistent singer camera-angle pictures (pool "u:<id>" or history ids) cycled across verses/choruses.
    "ltx_singer_angles": [],
    # More pictures of the singer picked by hand, beside ltx_singer.  They are the angles as they are, unless a treatment
    # draws the singer into its own world: then its angles are drawn from all of them, and these stay to draw from again.
    "ltx_singer_photos": [],
    # Which treatment and singer the angles were drawn for ("party:u:<id>"): the singer placed in its world, so the
    # shots use only those and not the picture they came from (placed_singer).
    "ltx_angles_for": "",
    # How the singer is seen in their own pictures, by picture: "front", near and facing the camera, or "side" or "far",
    # which their shots do not start from (video.look_at_photos).
    "ltx_singer_views": {},
    # What was set about a singer, by their picture ("cover" for the cover): {"u:<id>": {"beard": "clean-shaven", ...}}
    # (singer_details.py).  A picture with nothing here has what was last set for it in any video (details_of).
    "ltx_details": {},
    # The singer's picture ("cover" for the cover) where the story found them on a stage in it, for a look that is set on
    # one: they stay there, and are not drawn into another place.
    "ltx_on_stage": "",
    # Which of a treatment's ways of being filmed its story took (concerts.py), or "" for a look with only one.
    "ltx_film": "",
    # The kind of video (treatments.TREATMENTS), or "": its stock of shots, its rhythm and its look.
    "ltx_treatment": "",
    # The look the story was written for (LOOKS), "" where it was not written from one.
    "ltx_look": "",
    # Whether the story was written when there were two singers to put in it.
    "ltx_told_two": False,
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
CUTAWAYS = ("none", "some", "many", "all")
LTX_QUALITIES = ("draft", "standard", "large")
LTX_PACINGS = ("quick", "balanced", "long")
LTX_PACING_BOUNDS = {"quick": (4.0, 10.0), "balanced": (7.0, 12.0), "long": (10.0, 14.0)}
LTX_TRANSITIONS = ("cut", "mixed", "fade", "fadeblack", "fadewhite", "smoothleft", "hblur")
LTX_TRANS_FRAMES = {"cut": 0, "fade": 12, "fadeblack": 12, "fadewhite": 8, "smoothleft": 12, "hblur": 12}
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
    out["ltx_prompt"] = str(raw.get("ltx_prompt") or "")[:8000]    # a storyline over a dozen sections runs to 4,000
    out["ltx_enhance"] = raw.get("ltx_enhance") is True
    out["ltx_grain"] = raw.get("ltx_grain") is True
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
        if not EDIT_KEY_RE.match(ks):
            continue
        cam = v.get("camera") if v.get("camera") in ("auto", "singer", "story", "away") else "auto"
        pr = " ".join(str(v.get("prompt") or "").split())[:1200]
        hold = v.get("hold") if isinstance(v.get("hold"), bool) else None
        mood = v.get("mood") if v.get("mood") == "" or v.get("mood") in singer_details.MOODS else None
        if cam != "auto" or pr or hold is not None or mood is not None:
            entry: dict[str, Any] = {"camera": cam, "prompt": pr, **_clean_place(v)}
            if mood is not None:
                entry["mood"] = mood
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
        if not EDIT_KEY_RE.match(ks):
            continue
        cam = v.get("camera")
        if cam in ("singer", "away", "story"):
            dcuts[ks] = {"camera": cam, "hold": bool(v.get("hold")), **_clean_place(v)}
    out["ltx_director_cuts"] = dcuts
    cut = raw.get("ltx_cutaways")
    out["ltx_cutaways"] = cut if cut in CUTAWAYS else "none" if cut is False else "some"    # it was a switch
    out["ltx_board"] = clean_board(raw.get("ltx_board"))
    out["ltx_hand"] = raw.get("ltx_hand") is True
    out["ltx_singer"] = clean_picture(raw.get("ltx_singer"))
    second = clean_picture(raw.get("ltx_singer_2"))
    out["ltx_singer_2"] = second if second != out["ltx_singer"] else ""
    out["ltx_voice"] = raw.get("ltx_voice") if raw.get("ltx_voice") in (voices.MALE, voices.FEMALE) else ""
    raw_angles = raw.get("ltx_singer_angles") if isinstance(raw.get("ltx_singer_angles"), list) else []
    angles: list[str] = []
    for item in raw_angles:
        ref = clean_picture(item)
        if ref and ref not in (out["ltx_singer"], out["ltx_singer_2"], *angles) and len(angles) < MAX_ANGLES:
            angles.append(ref)
    out["ltx_singer_angles"] = angles
    raw_photos = raw.get("ltx_singer_photos") if isinstance(raw.get("ltx_singer_photos"), list) else []
    # nor the second singer's: the main one would be drawn from the two of them
    out["ltx_singer_photos"] = list(dict.fromkeys(p for p in map(clean_picture, raw_photos) if p and p not in (out["ltx_singer"], out["ltx_singer_2"])))[:MAX_PHOTOS]
    out["ltx_treatment"] = raw.get("ltx_treatment") if treatments.get(raw.get("ltx_treatment")) else ""
    out["ltx_look"] = raw.get("ltx_look") if raw.get("ltx_look") in LOOKS else ""
    out["ltx_told_two"] = raw.get("ltx_told_two") is True
    views = raw.get("ltx_singer_views") if isinstance(raw.get("ltx_singer_views"), dict) else {}
    out["ltx_singer_views"] = {k: v for k, v in views.items() if v in SINGER_VIEWS and (k == "cover" or clean_picture(k) == k)}
    details = raw.get("ltx_details") if isinstance(raw.get("ltx_details"), dict) else {}
    out["ltx_details"] = dict([(k, singer_details.clean(v)) for k, v in details.items() if k == "cover" or clean_picture(k) == k and k][-MAX_DETAILS:])
    out["ltx_angles_for"] = str(raw.get("ltx_angles_for") or "")[:80] if angles else ""
    out["ltx_film"] = raw.get("ltx_film") if raw.get("ltx_film") in ((treatments.get(out["ltx_treatment"]) or {}).get("films") or ()) else ""
    out["ltx_on_stage"] = clean_picture(raw.get("ltx_on_stage"), allow_cover=True)
    raw_spics = raw.get("ltx_section_pics") if isinstance(raw.get("ltx_section_pics"), dict) else {}
    sec_pics: dict[str, str] = {}
    for k, v in raw_spics.items():
        if isinstance(k, str) and len(k) <= 40 and len(sec_pics) < 40:
            ref = clean_picture(v, allow_cover=True)
            if ref:
                sec_pics[k.strip().lower()] = ref
    out["ltx_section_pics"] = sec_pics
    return out


EDIT_KEY_RE = re.compile(r"^s?\d{1,9}$")


def _clean_place(value: dict[str, Any]) -> dict[str, Any]:
    """The place in the song a change to a shot was made at, as it is kept; {} for one from before places were kept."""
    try:
        at, until = float(value["at"]), float(value["until"])
    except (KeyError, TypeError, ValueError):
        return {}
    if not (0 <= at < until < 36000):
        return {}
    return {"at": round(at, 3), "until": round(until, 3), "sung": " ".join(str(value.get("sung") or "").split())[:300]}


def edit_key(shot: dict[str, Any]) -> str:
    """The name a change to this shot is kept under."""
    return f"s{round(float(shot['at']) * 1000)}"


def place_edits(edits: dict[str, Any], shots: list[dict[str, Any]]) -> dict[int, str]:
    """Which shot each kept change belongs to: {shot index: the change's key}.

    A change belongs to a moment of the song, not to a number in a list: the shot it covers most of, or, where the
    line sung has moved a little (the words timed against the voice since), the shot that sings the same words.  Of
    two that would land on one shot the closer has it, and the other is left out (lost_edits tells the page).  A
    change from before places were kept has only its number."""
    found: list[tuple[float, int, str]] = []
    for key, entry in edits.items():
        if not isinstance(entry, dict):
            continue
        if "at" not in entry:
            if key.isdigit() and int(key) < len(shots):
                found.append((1e6, int(key), key))
            continue
        sung = str(entry.get("sung") or "").lower()
        middle = (entry["at"] + entry["until"]) / 2
        best: tuple[float, int] | None = None
        for i, shot in enumerate(shots):
            over = min(entry["until"], shot["until"]) - max(entry["at"], shot["at"])
            near = abs((shot["at"] + shot["until"]) / 2 - middle)
            score = max(0.0, over)
            if sung and near < 12 and " ".join(str(shot.get("sung") or "").split())[:300].lower() == sung:
                score += 100 - near
            if score > 0.25 and (best is None or score > best[0]):
                best = (score, i)
        if best:
            found.append((best[0], best[1], key))
    placed: dict[int, str] = {}
    for _, i, key in sorted(found, key=lambda f: (-f[0], f[1], f[2])):
        placed.setdefault(i, key)
    return placed


def lost_edits(settings: dict[str, Any], plan: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """The changes no shot of a whole-song plan took, for the page to say so."""
    used = {p.get("edit") for p in plan}
    return [{"key": k, "at": v.get("at"), "prompt": v.get("prompt") or "", "camera": v.get("camera") or "auto"}
            for k, v in (settings.get("ltx_overrides") or {}).items() if k not in used]


def clean_picture(value: Any, *, allow_cover: bool = False) -> str:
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
            pic_ref = clean_picture(sec.get("picture"), allow_cover=True)
            if pic_ref:
                entry["picture"] = pic_ref
            sections[cue] = entry
    return {"perf": one("perf", PERFORMANCES, "move"), "expr": one("expr", EXPRESSIONS, "heartfelt"),
            "frame": one("frame", FRAMINGS, "mixed"), "who": one("who", STORY_WHO, "place"),
            "looks": text(raw.get("looks"), 300), "looksFor": clean_picture(raw.get("looksFor")),
            "place": text(raw.get("place"), 600), "people": text(raw.get("people"), 400),
            "mood": some("mood", BOARD_MOODS), "light": one("light", BOARD_LIGHTS, ""),
            "weather": some("weather", BOARD_WEATHER),
            "things": [text(x, 40) for x in things if isinstance(x, str) and x.strip()][:8],
            "sections": sections}


# The looks Guided offers: what each sets in the Storyboard, where it can be changed afterwards.
LOOKS: dict[str, dict[str, Any]] = {
    "cover": {"board": {}, "ltx_cutaways": "some", "ltx_pacing": "balanced", "ltx_transition": "cut"},
    "performance": {"board": {"perf": "move", "who": "place"}, "ltx_cutaways": "some", "ltx_pacing": "balanced",
                    "ltx_transition": "cut"},
    "live": {"board": {"perf": "move", "expr": "heartfelt", "who": "singer"}, "ltx_cutaways": "some", "ltx_pacing": "quick",
             "ltx_transition": "mixed", "ltx_treatment": "live"},
    "story": {"board": {"perf": "move", "who": "singer"}, "ltx_cutaways": "many", "ltx_pacing": "balanced", "ltx_transition": "cut",
              "ltx_treatment": "story"},
    "dreamy": {"board": {"perf": "sway", "expr": "tender", "mood": ["dreamy"], "light": "golden", "weather": ["mist"]},
               "ltx_cutaways": "some", "ltx_pacing": "long", "ltx_transition": "fade"},
    "neon": {"board": {"expr": "brooding", "light": "neon", "weather": ["rain"],
                       "place": "A city at night, wet streets, neon light reflected everywhere"},
             "ltx_cutaways": "some", "ltx_pacing": "quick", "ltx_transition": "cut"},
    "country": {"board": {"mood": ["peaceful"], "light": "golden", "weather": ["breeze"],
                          "place": "Open countryside, fields and hills under a wide sky"},
                "ltx_cutaways": "some", "ltx_pacing": "balanced", "ltx_transition": "fade"},
    "party": {"board": {"perf": "dance", "expr": "joyful", "who": "people", "place": treatments.TREATMENTS["party"]["world"]},
              "ltx_cutaways": "many", "ltx_pacing": "quick", "ltx_transition": "cut", "ltx_treatment": "party"},
    "heartbreak": {"board": {"perf": "still", "expr": "wistful", "who": "singer",
                             "place": treatments.TREATMENTS["heartbreak"]["world"]},
                   "ltx_cutaways": "many", "ltx_pacing": "long", "ltx_transition": "cut", "ltx_treatment": "heartbreak"},
    **{name: {"board": {"perf": perf, "expr": expr, "who": who}, "ltx_cutaways": cutaways, "ltx_pacing": pacing,
              "ltx_transition": transition, "ltx_treatment": name}
       for name, perf, expr, who, cutaways, pacing, transition in (
           ("animation", "move", "playful", "singer", "many", "balanced", "cut"),
           ("anime", "move", "heartfelt", "singer", "many", "balanced", "cut"),
           ("storybook", "sway", "tender", "singer", "many", "balanced", "fade"),
           ("tiny", "sway", "playful", "people", "many", "balanced", "cut"),
           ("love", "sway", "joyful", "people", "many", "balanced", "cut"),
           ("roadtrip", "move", "joyful", "singer", "many", "balanced", "cut"),
           ("home", "sway", "heartfelt", "people", "many", "balanced", "cut"),
           ("mystery", "still", "brooding", "singer", "many", "long", "cut"),
           ("sixties", "sway", "playful", "singer", "many", "balanced", "fade"),
           ("seventies", "dance", "joyful", "singer", "many", "quick", "cut"),
           ("eighties", "move", "brooding", "singer", "many", "balanced", "cut"),
           ("nineties", "dance", "joyful", "singer", "many", "quick", "cut"),
           ("noughties", "move", "playful", "singer", "many", "balanced", "cut"))},
}

# What the Storyboard's choices write, in the words the video model reads (storyboard.js writes the same).
_LIGHT_TEXT = {"golden": "in warm golden-hour light", "day": "in clear daylight", "dawn": "in the soft light of dawn",
               "dusk": "at dusk", "night": "at night, under moonlight", "neon": "lit by neon"}
_WEATHER_TEXT = {"clear": "a clear sky", "breeze": "a gentle breeze", "mist": "drifting mist", "rain": "rain falling",
                 "snow": "snow falling", "storm": "storm clouds gathering"}
_FRAME_TEXT = {"close": "close framing", "waist": "waist-up framing", "mixed": "mixed framing"}
_WHO_TEXT = {"place": "the place only, no people", "singer": "the singer too", "people": "other people"}


def _listed(items: list[str]) -> str:
    return "".join(items) if len(items) < 2 else ", ".join(items[:-1]) + " and " + items[-1]


def board_text(board: dict[str, Any], cues: list[str], instrumental: bool = False) -> str:
    """The storyline text the Storyboard's choices write."""
    b = clean_board(board or {"perf": "move"})
    out = []
    scene = b["place"].strip().rstrip(" .,;")
    if b["light"]:
        scene = f"{scene}, {_LIGHT_TEXT[b['light']]}" if scene else _LIGHT_TEXT[b["light"]].capitalize()
    if b["weather"]:
        falls = _listed([_WEATHER_TEXT[w] for w in b["weather"]])
        scene = f"{scene}, with {falls}" if scene else f"With {falls}"
    bits = [scene + "."] if scene else []
    if b["mood"]:
        bits.append(f"The mood is {_listed(b['mood'])}.")
    if b["things"]:
        bits.append(f"In the scene: {_listed(b['things'])}.")
    if bits:
        out.append(" ".join(bits))
    if not instrumental:
        if b["looks"].strip():
            out.append(f"Singer: {b['looks'].strip().rstrip('.')}.")
        out.append(f"Performance: {b['perf']}, {b['expr']}, {_FRAME_TEXT[b['frame']]}.")
    if b["people"].strip():
        out.append(f"People: {b['people'].strip().rstrip('.')}.")
    out.append(f"Story shots: {_WHO_TEXT[b['who']]}.")
    for cue in cues:
        sec = b["sections"].get(cue) or {}
        said = (sec.get("text") or "").strip().rstrip(". ")
        if said:
            out.append(f"{cue}{' new' if sec.get('new') else ''}: {said}.")
    return "\n".join(out)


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
    replace_file(tmp, path)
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


# ---- who sings what

def voices_in(lyrics: str | None, style: str | None = "", settings: dict | None = None) -> tuple[str, str]:
    """The main singer's voice, "male" or "female", and the second's where the lyrics cue both ("" where it is not said).
    The main one is whoever the style names, if it names one, else the first the lyrics do.  With a video's `settings`, a
    song whose lyrics mark nobody has two as well once a second singer was added, and the main one's voice may be chosen."""
    cued = [ln["cue"] for ln in voices.sung_lines(lyrics or "") if ln["cue"] in (voices.MALE, voices.FEMALE)]
    named = [v for v, words in ((voices.MALE, voices._MALE_STRONG), (voices.FEMALE, voices._FEMALE_STRONG))
             if voices._word(words, style or "")]
    lead = named[0] if len(named) == 1 and (not cued or named[0] in cued) else cued[0] if cued else ""
    second = next((v for v in cued if v != lead), "")
    if lead and not second and any(ln["cue"] == voices.BOTH for ln in voices.sung_lines(lyrics or "")):
        second = voices.FEMALE if lead == voices.MALE else voices.MALE      # "both" with one of them named
    if settings and settings.get("ltx_singer_2") and not second:
        lead = lead or voices.MALE
        second = voices.FEMALE if lead == voices.MALE else voices.MALE
    if settings and second and settings.get("ltx_voice") == second:
        lead, second = second, lead
    return lead, second


APART = 1.25        # how much higher one voice is sung than the other, about four semitones, for its pitch to tell them apart


def _two_heights(heard: list[float]) -> tuple[float, float] | None:
    """The lower and the higher of the two voices these pitches are sung in, where they do fall into two."""
    low, high = min(heard, default=0.0), max(heard, default=0.0)
    if not low or high < APART * low:
        return None
    for _ in range(12):
        above = [hz for hz in heard if hz * hz > low * high]
        below = [hz for hz in heard if hz * hz <= low * high]
        low, high = statistics.geometric_mean(below), statistics.geometric_mean(above)
    # a line or two of a whole song on their own are a slip of the listening, and not somebody else
    return (low, high) if high >= APART * low and min(len(above), len(below)) >= max(1, round(len(heard) / 10)) else None


def _by_turns(lines: list[dict[str, Any]], parts: list[str]) -> None:
    """Two singers with nothing to tell their lines apart: a section each in turn, and the choruses together."""
    turn, chorus, single = -1, False, len(set(parts)) < 2
    for i, ln in enumerate(lines):
        if i == 0 or parts[i] != parts[i - 1] or (single and i % 4 == 0):
            chorus = "chorus" in parts[i].lower() and not single
            turn += not chorus
        ln["by"] = "both" if chorus else ("lead", "second")[turn % 2]


def with_voices(lines: list[dict[str, Any]], lyrics: str | None, style: str | None = "",
                pitch: Callable[[float, float], float] | None = None, settings: dict | None = None) -> list[dict[str, Any]]:
    """The sung lines, each saying who sings it ("by": "lead", "second" or "both") in a song that cues two voices, or was
    given two singers.  A line with no cue is the voice's that is heard in it, where `pitch` (the Hz sung between two times,
    0 for none) tells the two apart, by the lines that have one if each has; else the main singer's, or by turns where
    the lyrics mark nobody."""
    lead, second = voices_in(lyrics, style, settings)
    if not second or not lines:
        return lines
    said = voices.sung_lines(lyrics or "")
    who = {lead: "lead", second: "second", voices.BOTH: "both", None: "lead"}
    plain = lambda text: re.sub(r"[\W_]+", "", str(text).lower())      # noqa: E731
    same = difflib.SequenceMatcher(None, [plain(ln["text"]) for ln in lines], [plain(ln["text"]) for ln in said], autojunk=False)
    at = {a + k: b + k for a, b, n in same.get_matching_blocks() for k in range(n)}
    last, open_at = 0, {}
    for i, ln in enumerate(lines):      # one that does not match its words goes with the line before it
        last = open_at[id(ln)] = at.get(i, last)
        ln["by"], ln["cued"] = who[said[last]["cue"]], bool(said[last]["cue"])
    open_ = [ln for ln in lines if not ln.pop("cued")]
    if not open_:
        return lines
    marked, ours, theirs = bool(voices_in(lyrics, style)[1]), 0.0, 0.0
    if pitch:
        sung = {by: [hz for ln in lines if ln["by"] == by and not any(ln is x for x in open_) and (hz := pitch(ln["start"], ln["end"]))] for by in ("lead", "second")}
        if all(sung.values()):
            ours, theirs = statistics.median(sung["lead"]), statistics.median(sung["second"])
        elif not marked and (two := _two_heights([hz for ln in lines if ln["by"] != "both" and (hz := pitch(ln["start"], ln["end"]))])):
            ours, theirs = two if lead == voices.MALE else two[::-1]
    if ours and max(ours, theirs) >= APART * min(ours, theirs):
        for ln in open_:
            hz = pitch(ln["start"], ln["end"])
            if hz and abs(math.log(hz / theirs)) < abs(math.log(hz / ours)):
                ln["by"] = "second"
    elif not marked:
        _by_turns(open_, [str(said[open_at[id(ln)]].get("section") or "") for ln in open_])
    return lines


def voice_in(at: float, until: float, lines: list[dict[str, Any]]) -> str:
    """Who sings most of what is sung between two times: "lead", "second" or "both"."""
    heard: dict[str, float] = {}
    for ln in lines:
        inside = min(until, ln["end"]) - max(at, ln["start"])
        if inside > 0:
            by = ln.get("by") or "lead"
            heard[by] = heard.get(by, 0.0) + inside
    return max(heard, key=lambda by: heard[by]) if heard else "lead"


def taking_turns(at: float, until: float, lines: list[dict[str, Any]]) -> list[str]:
    """The two voices in the order they are first heard between two times, where each has lines of its own there; else []."""
    alone = [ln for ln in lines if ln.get("by") in ("lead", "second") and at <= (ln["start"] + ln["end"]) / 2 < until]
    order = list(dict.fromkeys(ln["by"] for ln in alone))
    return order if len(order) > 1 else []


def lead_is_cast(take_id: str, settings: dict) -> bool:
    """Whether the main singer is drawn into the video's own world, as a second one is, and not left where their picture
    has them: with two they have to be in one place, and on a cover with nobody in it that place is the cover's.  A
    treatment draws its singer into its world by itself, and pictures of them chosen by hand are used as they are."""
    return bool(settings.get("ltx_singer") and not settings.get("ltx_treatment") and not settings.get("ltx_singer_angles")
                and (settings.get("ltx_singer_2") or cover_shows_nobody(take_id)))


TOGETHER = "both"       # a shot's singer, where it is the two of them in one picture (video.Film.cast)


def can_pair(take_id: str, settings: dict) -> bool:
    """Whether the two singers can be drawn into one picture: only from a picture of each, by FLUX.2 klein.  Someone made
    up for a cover with nobody in it has none until the video is being made."""
    lead, second = settings.get("ltx_singer") or "", settings.get("ltx_singer_2") or ""
    return bool(second and artwork.flux2_ref_ready() and not picture_missing(take_id, second)
                and not (picture_missing(take_id, lead) if lead else cover_shows_nobody(take_id)))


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


def main_people_of(text: str) -> str:
    """The story's two main people as it describes them ("People: ...; ..."); "" for none."""
    found = next((m for line in (text or "").splitlines() if (m := MAIN_PEOPLE_RE.match(line))), None)
    who = found.group(1).strip().rstrip(".") if found else ""
    return "" if who.lower() in ("none", "no one", "nobody", "n/a") else who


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


MOOD_FACES = {mood: f"The expression is {face}." for mood, (_, face) in singer_details.MOODS.items()}
_FACE_RE = re.compile(r"(?:(?:(?:The|One singer's|The other singer's|The man's|The woman's) expression is|Both expressions are) [^.]*\.\s*)+")
_MOOD_RE = re.compile(r"\bexpressions? (?:is|are) (" + "|".join(re.escape(face.split(",")[0]) for _, face in singer_details.MOODS.values()) + r")\b")


def _faces_of_both(face: str) -> str:
    return face.replace("The expression is", "Both expressions are").replace("does not smile", "neither smiles")


def own_words(part: dict[str, Any]) -> bool:
    """Whether the whole of what the video model is told of a singer's shot was written by the person, the face as well."""
    said = str(part.get("shot_text") or "")
    return bool(part.get("custom_prompt")) and (not said or "Keep the exact same visual medium" in said)


def in_mood(text: str, part: dict[str, Any], settings: dict, duo: tuple[str, ...] = ()) -> str:
    """A singer's shot sung in the mood picked for that shot, or else the one set about the singer; with neither, as the
    look or the Storyboard has it.  `duo`: the voices of two singers, who may feel differently where they sing together."""
    together = part.get("singer") == TOGETHER
    if "mood" in part:
        moods = [part["mood"]]
    else:
        who = [settings.get("ltx_singer") or "", settings.get("ltx_singer_2") or ""] if together else [part.get("singer") or settings.get("ltx_singer") or ""]
        moods = [details_of(settings, spec).get("mood") or "" for spec in who]
    if not any(moods) and not _MOOD_RE.search(text):
        return text
    usual = SINGER_FACES.get(drive_face(settings, performance_of(settings.get("ltx_prompt") or "")[1], str(part.get("drive") or "")), SINGER_FACES["heartfelt"])
    faces = [MOOD_FACES.get(mood, usual) for mood in moods]
    if len(set(faces)) > 1:
        whose = [{"male": "The man's", "female": "The woman's"}[v] for v in duo] or ["One singer's", "The other singer's"]
        face = " ".join(f.replace("The expression", f"{w} expression", 1) for w, f in zip(whose, faces))
    else:
        face = _faces_of_both(faces[0]) if together else faces[0]
    found = _FACE_RE.search(text)
    return f"{text[:found.start()]}{face} {text[found.end():]}".rstrip() if found else f"{text.rstrip()} {face}"


def mood_told(text: str) -> str:
    """The mood a singer's shot is told to be sung in: "" for the look's own expression, "each" for two who differ."""
    found = _FACE_RE.search(text or "")
    told = _MOOD_RE.findall(found.group(0)) if found else []
    if not told:
        return ""
    return "each" if "'s expression" in found.group(0) else next(m for m, (_, face) in singer_details.MOODS.items() if face.startswith(told[0]))


# Two singing together keep facing the camera: a face turned to the other one stops singing, as one in profile does.
PAIR_MOVES = {
    "still": ["standing close together, almost still, only their heads and shoulders moving naturally with the music. The camera holds steady at the same distance"],
    "dance": ["dancing side by side to the beat, facing the camera. The camera moves with them at a steady distance",
              "stepping from side to side together with the beat, their shoulders and arms loose. The camera arcs smoothly at the same distance"],
    "calm": ["swaying gently together with the music, their shoulders moving naturally. The camera drifts slowly sideways at the same distance",
             "standing close together, their heads tilting a little with the melody. The camera holds steady at the same distance"],
    "full": ["moving together with the beat, their shoulders and arms swaying. The camera arcs slowly at the same distance",
             "singing out together, their heads lifting on the long notes. The camera holds steady at the same distance"],
}


def pair_prompt(words: str, move: int = 0, full: bool = False, perf: str = "move", expr: str = "heartfelt", how: str = "") -> str:
    """A shot of the two singers together, from the picture drawn of them, singing the same words at once."""
    words = voices.spoken(words)
    sing = f'sing "{words.strip().rstrip(",;:")}"' if words else "sing"
    ways = PAIR_MOVES.get(perf) or PAIR_MOVES["full" if full else "calm"]
    face = _faces_of_both(SINGER_FACES.get(expr, SINGER_FACES["heartfelt"]))
    return (f"Keeping the framing of the reference image without zooming in, the two singers face the camera side by side. They {sing} "
            f"together, both mouths moving clearly with every word at the same time, {how.strip().rstrip('.') or ways[move % len(ways)]}, both faces "
            f"always in view. {face} Both people stay in the shot throughout. {SINGER_PORTRAIT_LOCK}")


def singer_prompt(words: str, singer: str, move: int = 0, full: bool = False, perf: str = "move",
                  expr: str = "heartfelt", frame: str = "mixed", has_portrait: bool = False, how: str = "") -> str:
    """A singer's shot: facing the camera, the face large enough for the lips to be seen, performing the move'th way
    of the performance and the section's energy (SINGER_MOVES); or as `how` says; the words in quotes as LTX
    reads speech ("" leaves them out). When `has_portrait` is True, respect the reference portrait's framing, identity and attire."""
    who, words = f"The singer, {singer[0].lower() + singer[1:]}," if singer else "The singer", voices.spoken(words)
    sings = f'sings "{words.strip().rstrip(",;:")}"' if words else "sings"
    ways = SINGER_MOVES.get(perf, SINGER_MOVES["move"])["full" if full else "calm"]
    how = how.strip().rstrip(".") or ways[move % len(ways)]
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
    # Faces are welcome where they are busy: it is a face looking into the lens with nothing to do that LTX makes sing.
    "singer": "They are busy with what they are doing, looking at that and never at the camera, not singing.",
    "people": "Everyone is busy with what they are doing and with each other, looking at that and never at the camera, not singing.",
    "": "Anyone visible is busy with what they are doing, looking at that and never at the camera, not singing.",
}
# A scene whose own words have somebody look into the lens, which wins over telling them not to.
LENS_RE = re.compile(r"(?<!not )(?<!never )(?<!nobody )(?<!without )\b(?:look|grin|smil|wink|glanc|star|wav|pos)\w*(?: \w+){0,3} "
                     r"(?:into|at|for|to) the (?:lens|camera)\b", re.I)
WORLD_CONSISTENCY = "Keep the same visual style, colour palette, lighting and film look of the first frame throughout the shot."


# Rewrite text-bearing sign-bait into sign-free neon/light/architectural visuals (keeps neon tubes and urban
# atmosphere while preventing CFG=1.0 models like FLUX.2 Klein and LTX-2.5 from inventing garbled lettering).
_SIGNAGE_RULES: tuple[tuple[re.Pattern[str], str], ...] = (
    (re.compile(r"\bneon\s+sign(?:s|age)?\b", re.I), "glowing neon light tubes"),
    (re.compile(r"\b(?:shopfront|storefront|shop|store)\s+signs?\b", re.I), "illuminated dark glass windows"),
    (re.compile(r"\b(?:street|road|traffic|highway|exit|alley)\s+signs?\b", re.I), "streetlamps"),
    (re.compile(r"\bbillboards?\b", re.I), "plain facades"),
    (re.compile(r"\bgraffiti[- ]covered\b", re.I), "painted"),
    (re.compile(r"\bgraffiti(?:\s+tags?)?\b", re.I), "bright plain paint"),
    (re.compile(r"\b(?:wall\s+|torn\s+|faded\s+)?posters?\b", re.I), "patches of plain wall"),
    (re.compile(r"\blicense\s+plates?\b", re.I), "plain bumpers"),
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
    'singer' or 'people' is chosen, people may be seen from any side as long as they are busy with something, which
    is what keeps a bystander from mouthing the words."""
    who_clean = who if who in STORY_PEOPLE else ""
    what = sanitize_signage(what)
    if who_clean == "place" or (sung and not who_clean):
        what = without_people(what)
        tail = STORY_PEOPLE["place"]
    else:
        what = what.strip()
        tail = "Nobody sings or talks." if LENS_RE.search(what) else STORY_PEOPLE[who_clean]
        if who_clean == "singer" and not SOMEBODY_RE.search(what):
            # told of somebody who is not in it, LTX brought a stranger in: he came with the hand that was on a switch
            tail = "The framing stays on the hand, with nobody else in the shot." if treatments.HANDS_RE.search(what) else STORY_PEOPLE["place"]
    end = what if not what or what[-1] in ".!?" else what + "."
    return f"{end} {tail} {WORLD_CONSISTENCY}".strip()


STILL_PEOPLE = {
    "place": "There are no people in the frame.",
    "singer": "Anyone in the picture is caught in the middle of what they are doing, looking at that and not at the camera.",
    "people": "Everyone is caught in the middle of what they are doing, looking at that or at each other and not at the camera.",
}


NO_WRITING = "Nothing in the picture has writing on it."


def treatment_still_prompt(what: str, film: str) -> str:
    """The picture a treatment's scene opens on.  Its words say their own place and light: with the video's whole world
    after them every shot was drawn as that, a close-up as much as the rest."""
    what = sanitize_signage(what)
    return " ".join(x for x in ["" if treatments.stylized(what) and not treatments.stylized(film) else film, what if what.endswith((".", "!", "?")) else what + ".",
                                "Nobody is looking at the camera." if PEOPLE_RE.search(what) and not LENS_RE.search(what) else "", NO_WRITING] if x)


def still_prompt(what: str, world: str = "", who: str = "", looks: str = "", mood: str = "", film: str = "") -> str:
    """What the picture a scene opens on is drawn from: what it shows, in the video's shared world (its style, its
    colours, who may be in it).  `mood`: the words sung there, where nothing says what the scene shows; `film`: how a
    treatment's pictures look, in place of the usual film still."""
    world, body = sanitize_signage(world), sanitize_signage(what)
    parts = ["Visual keyframe matching the exact illustration or animation art style of the shared world."
             if treatments.stylized(f"{world}. {body}") and not treatments.stylized(film) else
             film or "Film still, realistic unretouched photography, natural depth of field.",
             body if body.endswith((".", "!", "?")) else body + "."]
    if world and world.lower() not in body.lower():
        parts.append(f"Shared film look, palette and atmosphere: {world}.")
    if mood:
        parts.append(f'Visual mood inspired by the lyric: "{mood}".')
    if who == "singer" and looks and PEOPLE_RE.search(body):
        parts.append(f"If the singer appears, they look like this: {looks}.")
    if not LENS_RE.search(body):
        parts.append(STILL_PEOPLE.get(who, "There are no people facing the camera."))
    # Lettering comes out as nonsense.  Not said by naming what would carry it: "packets and vehicles are plain" put
    # cereal boxes and parked cars in every room.
    parts.append(NO_WRITING)
    return " ".join(parts)


# Match actual human/character references while avoiding false positives on architectural/atmospheric words
# like "brick face", "clock face", "silhouette of the docked vessels", or "warped silhouette of the exterior gloom".
PEOPLE_RE = re.compile(
    r"\b(?:singers?|she|her|hers|herself|he|him|his|himself|people|persons?|"
    r"wom[ae]n|m[ae]n|girls?|boys?|crowds?|dancers?|musicians?|someone|somebody|villagers?|"
    r"couples?|friends?|child(?:ren)?|strangers?|walkers?|passers?-?by|locals|inhabitants|"
    r"(?:human|shadowy|dark|lone|distant|hooded|walking|standing)\s+(?:figures?|silhouettes?)|"
    r"(?:human|expressive|weathered|smiling|crying|singer'?s)\s+faces?)\b",
    re.I,
)


# Anybody at all, for whether a scene has someone in it: wider than the words that are cut out of a scene for no one.
SOMEBODY_RE = re.compile(
    PEOPLE_RE.pattern + r"|\b(?:(?:grand)?(?:mother|father|parent|son|daughter|child)s?|brothers?|sisters?|neighbours?|neighbors?|"
    r"workers?|drivers?|riders?|sailors?|farmers?|soldiers?|nurses?|doctors?|guests?|lad(?:y|ies)|gentlem[ae]n|kids?|bab(?:y|ies)|"
    r"teenagers?|lovers?|figures?|silhouettes?|androids?|robots?|cyborgs?|faces?|eyes|shoulders?|hair|wearing|dressed)\b", re.I)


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

def cover_picture(take_id: str) -> Path:
    """The clean cover: without the text and border the studio put on it, when it has a copy like that."""
    clean = artwork.base_path(take_id)
    return clean if clean.exists() else artwork.png_path(take_id)


# Somebody to be seen, in the words a cover was drawn from: a clock's hands and a piano's body are not
_SHOWN_RE = re.compile(
    r"\b(?:singers?|she|her|hers|herself|he|him|his|himself|people|persons?|wom[ae]n|(?:business|fisher|work|police|gentle|sales)?m[ae]n|"
    r"girls?|boys?|crowds?|dancers?|musicians?|performers?|guitarists?|pianists?|someone|somebody|couples?|child(?:ren)?|strangers?|"
    r"walkers?|travell?ers?|lad(?:y|ies)|lovers?|figures?|portraits?|protagonists?|cowboys?|sailors?|brides?|silhouettes?(?! of)|"
    # not only people, but not "alien", "angel" or "ghost" either: on a cover those are more often a place, or an ornament
    r"androids?|robots?|cyborgs?|humanoids?|astronauts?|vocalists?|rappers?|drummers?|bassists?|violinists?|teenagers?|"
    # and whoever has an instrument in their hands, whatever they are
    r"(?:holding|playing|strumming|clutching|carrying) (?:an?|the|his|her|their|its) (?:[\w-]+ ){0,3}"
    r"(?:guitars?|bass|microphones?|mics?|violins?|cellos?|saxophones?|trumpets?|banjos?|ukuleles?|accordions?|pianos?))\b(?!['’]s?\b)", re.I)
_NOT_SHOWN_RE = re.compile(r"\b(?:no|not|nobody|without|devoid of|free (?:of|from)|absen(?:t|ce) of|empty of|lack(?:s|ing)|nor|never)\b[^.;:,]*", re.I)


def cover_shows_nobody(take_id: str) -> bool:
    """Whether the cover was drawn from words that have nobody in them.  Of one with no words, such as a photo from the
    person, nothing is known, and it is taken to show the singer."""
    try:
        words = artwork.words_path(take_id).read_text(encoding="utf-8")
    except OSError:
        return False
    words = re.sub(r"\n\s*\(Described by.*", "", words, flags=re.S).strip()
    return bool(words) and not words.lower().startswith("uploaded") and not _SHOWN_RE.search(_NOT_SHOWN_RE.sub(" ", words))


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
# What LTX draws for each format (a half-size pass, then the x2 upscaler), scaled up and cut to FORMATS afterwards.
LTX_SIZES = {"square": (768, 768), "vertical": (576, 1024), "landscape": (1024, 576)}
# ...and in the best quality.  Each half has to divide by 32, so 1280 goes with 704.
LTX_SIZES_LARGE = {"square": (960, 960), "vertical": (704, 1280), "landscape": (1280, 704)}
LTX_FPS = 24
LTX_CHAIN_OVERLAP = 9     # 1 + 8 frames (2 causal VAE latent chunks = 0.375 s) to preserve velocity across chained holds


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
    return (f"{words} The scene comes alive with the music: everything in it moves naturally, and the camera moves "
            "with it.")


CUE_TIME_RE = re.compile(r"^\s*(\d{1,2}):(\d{2}(?:\.\d+)?)\s*[-–:]?\s*(?:(new)(?:\s+picture\s+(\d+))?\s*[:\-–]?\s*)?(.*)$", re.I)
SINGER_RE = re.compile(r"^\s*singer\s*:\s*(.+)$", re.I)
MAIN_PEOPLE_RE = re.compile(r"^\s*people\s*:\s*(.+)$", re.I)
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
    """The score's sections as the Video tab offers them for cues: a name that comes more than once is numbered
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
        if PERFORMANCE_RE.match(line) or STORY_SHOTS_RE.match(line) or MAIN_PEOPLE_RE.match(line):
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


def _all_away(take_id: str, pieces: list[dict[str, Any]], pacing: str,
              rhythm_seed: int) -> tuple[set[int], set[int], set[int]]:
    """A song with no singer shown: every sung shot is a scene, some of them carrying on from the one before."""
    rng = random.Random(int(hashlib.sha1(f"{take_id}:all:{rhythm_seed}".encode()).hexdigest()[:12], 16))
    chance = {"quick": 0.25, "balanced": 0.4, "long": 0.55}.get(pacing, 0.4)
    away = {i for i, pc in enumerate(pieces) if pc["sung"]}
    hold: set[int] = set()
    for i in sorted(away):
        if (i - 1) in away and (i - 1) not in hold and pieces[i]["section"] == pieces[i - 1]["section"] \
                and rng.random() < chance:
            hold.add(i)
    return away, hold, set()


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
    if cutaways == "all":
        return _all_away(take_id, pieces, pacing, rhythm_seed)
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
             chain_overlap: int = 1, total: float | None = None,
             drives: list[dict[str, Any]] | None = None) -> list[dict[str, Any]]:
    """The parts a video is made in: beat-locked cuts aligned to section downbeats (chorus, bridge, verse, solo,
    outro) and vocal phrase gaps, governed by `ltx_pacing` (quick/balanced/long), `ltx_transition` (zero-drift xfade
    overlaps), and optional per-shot `ltx_overrides`.

    With `total` (the song's length) a stretch of it, a clip or a preview, is cut out of the whole song's plan, so it
    shows the shots the whole video would have there rather than ones planned for the stretch by itself."""
    if total and (start > 0.01 or length < total - 0.01):
        whole = ltx_plan(take_id, settings, sections, 0.0, total, lines, beats, chain_overlap, drives=drives)
        return _stretch_of(whole, settings, start, length, lines or [], chain_overlap)
    base = ltx_prompt(take_id, settings, sections)
    _, cues = parse_cues(settings.get("ltx_prompt") or "", sections)
    lines = lines or []
    downbeats = [float(d) for d in ((beats or {}).get("downbeats") or [])]
    all_beats = [float(b) for b in ((beats or {}).get("beats") or [])]
    treatment = treatments.get(settings.get("ltx_treatment"))
    follows = bool(treatment and treatment.get("follows"))
    if follows:
        drives = drives or _drives_by_name(sections, end=max(start + length, total or 0.0))
    singer = singer_details.looks(singer_of(settings.get("ltx_prompt") or ""), details_of(settings, settings.get("ltx_singer") or ""))
    perf, expr, frame = performance_of(settings.get("ltx_prompt") or "")
    who = story_shots_of(settings.get("ltx_prompt") or "")
    cutaways = settings.get("ltx_cutaways")
    cutaways = cutaways if cutaways in CUTAWAYS else "none" if cutaways is False else "some"
    pacing = settings.get("ltx_pacing") if settings.get("ltx_pacing") in LTX_PACINGS else DEFAULTS["ltx_pacing"]
    min_shot, max_part = LTX_PACING_BOUNDS[pacing]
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

    for before, d in zip(drives or [], (drives or [])[1:]) if follows else ():     # a drop or a lift is a cut
        at = d["at"]
        if _inside_line(at, lines) is not None:
            at = _between_lines(at, lines, at - 1.5, at + 1.5)
        if start + LTX_MIN_PART <= at <= end - LTX_MIN_PART and _inside_line(at, lines) is None:
            sec_marks.append({"at": at, "new": False, "specific": False, "picture": None, "text": "", "section_cut": True, "major": True})

    second = settings.get("ltx_singer_2") if cutaways != "all" else ""
    for x, y in zip(lines, lines[1:]) if second else ():     # another singer is another shot, where theirs is long enough
        at = (x["end"] + y["start"]) / 2
        if (x.get("by") or "lead") != (y.get("by") or "lead") and start + LTX_MIN_PART <= at <= end - LTX_MIN_PART:
            sec_marks.append({"at": _snap_to_grid(at, x["end"], y["start"], downbeats, all_beats) if downbeats and y["start"] > x["end"] else at,
                              "new": False, "specific": False, "picture": None, "text": "", "section_cut": True, "major": False})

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
        held = treatments.holds(settings["ltx_treatment"], dynamics.drive_of(drives, c["at"], until), pacing) if follows else None
        bounds = _bounds(c["at"], until, lines, downbeats, all_beats, min_shot=held[0] if held else min_shot, max_part=held[1] if held else max_part)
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
    singer_angle_count = singer_angles(settings)
    full_sections = {i for i, sc in enumerate(by_start)
                     if any(w in str(sc.get("name", "")).lower() for w in ("chorus", "bridge", "hook", "drop"))}
    for pc in pieces:
        pc["sung"] = sung_in(pc["at"], pc["until"], lines) if lines else ""
        mid = (pc["at"] + pc["until"]) / 2
        pc["section"] = max([i for i, t in enumerate(section_starts) if t <= mid + 0.01] or [0])
        pc["section_cue"] = section_cues[pc["section"]] if pc["section"] < len(section_cues) else ""
        pc["drive"] = dynamics.drive_of(drives, pc["at"], pc["until"]) if follows else ""
    overrides = settings.get("ltx_overrides") if isinstance(settings.get("ltx_overrides"), dict) else {}
    edits = place_edits(overrides, pieces)
    chosen = settings.get("ltx_director_cuts") if isinstance(settings.get("ltx_director_cuts"), dict) else {}
    dcuts = {str(i): chosen[k] for i, k in place_edits(chosen, pieces).items()}
    rhythm_seed = int(settings.get("ltx_rhythm_seed") or 0)
    away, away_hold, singer_hold = _follow_the_music(pieces, cutaways, rhythm_seed) \
        if follows and cutaways in ("some", "many") and not dcuts else _plan_sung_rhythm(
        take_id, pieces, full_sections, cutaways,
        pacing=pacing,
        rhythm_seed=rhythm_seed,
        director_cuts=dcuts,
    )
    for i, pc in enumerate(pieces):
        pc.update(away=i in away, away_hold=i in away_hold, singer_hold=i in singer_hold, chosen=str(i) in dcuts)
    if treatment:
        pieces = _cut_scenes(pieces, settings["ltx_treatment"], pacing, {i: (overrides.get(k) or {}).get("camera")
                                                                        for i, k in edits.items()}, lines, downbeats, all_beats)
        edits = place_edits(overrides, pieces)
    story_rng = random.Random(int(hashlib.sha1(f"{take_id}:story:{rhythm_seed}".encode()).hexdigest()[:12], 16))
    has_portrait = bool(settings.get("ltx_singer")) or placed_singer(settings) or on_stage(settings)
    refs, views = singer_refs(settings), settings.get("ltx_singer_views") or {}
    # which of the singer's pictures are for the quiet: the closest of the ones drawn, or their own that face the camera
    near = [k for k, ref in enumerate(refs) if views.get(ref) == "front"] or [0 if placed_singer(settings) or own_photos(settings) else 1]
    quiet_idx = 0
    lead = settings["ltx_singer"] if lead_is_cast(take_id, settings) else ""
    cast_count = 3 if artwork.flux2_ref_ready() else 1      # pictures drawn of a singer who is cast (video.PLACED_FRAMINGS)
    pair = bool(second) and can_pair(take_id, settings)
    cast_idx: dict[str, int] = {}
    last_whose = ""
    parts: list[dict[str, Any]] = []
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
        camera = "away" if pc["away"] else "singer" if sung else "story"
        ov = overrides.get(edits.get(i, "")) or {}
        if ov.get("camera") in ("singer", "story", "away"):
            camera = ov["camera"]
        prev_camera = parts[-1]["camera"] if parts else None
        sec_cue = pc.get("section_cue") or ""
        sec_pic = sec_pics.get(sec_cue, "")
        singer_angle_idx = 0
        own = ""
        by = voice_in(pc["at"], pc["until"], lines) if second and sung else ""
        if camera == "singer":
            whose = (last_whose or "lead" if not pair else TOGETHER) if by == "both" else by or "lead"
            # Cap chained singer hops to 1 (prevents multi-hop likeness drift even with cutaways="none"
            # without needing a latent_idx=-1 guide that collides with frame 0 and corrupts frames 1..8).
            can_hold_singer = bool(not singer_fresh and prev_camera == "singer" and singer_chain < 1 and (by != "both" or pair)
                                   and whose == (last_whose or whose))
            if isinstance(ov.get("hold"), bool):
                new = not (ov["hold"] and can_hold_singer)
            elif can_hold_singer:
                want_s_hold = pc["singer_hold"] or (cutaways == "none") or \
                    (cast_count if whose != "lead" or lead else singer_angle_count) <= 1
                new = not want_s_hold
            else:
                new = True
            if new and by == "both" and not pair:      # sung together with no picture of the two, they take turns
                whose = "second" if last_whose == "lead" else "lead"
            last_whose = whose
            by = whose if by else ""
            own = {"second": second, TOGETHER: TOGETHER}.get(whose, lead)
            singer_fresh = False
            singer_chain = 0 if new else (singer_chain + 1)
            story_chain = 0
            away_chain = 0
            full = pc["drive"] != "quiet" if pc["drive"] else pc["section"] in full_sections
            energy = "full" if full else "calm"
            if own:
                cast_idx[own] = cast_idx.get(own, -1) + bool(new)
                singer_angle_idx = cast_idx[own] % cast_count
            elif new:
                if singer_angle_count > 1:
                    singer_angle_idx = singer_fresh_idx % singer_angle_count
                    if pc["drive"] and singer_angle_count > 2:      # close where it is quiet, the others in turn elsewhere
                        others = [k for k in range(singer_angle_count) if k != near[0]]
                        singer_angle_idx = near[quiet_idx % len(near)] if pc["drive"] == "quiet" else others[singer_fresh_idx % len(others)]
                        quiet_idx += pc["drive"] == "quiet"
                singer_fresh_idx += not (pc["drive"] == "quiet")
            said = sung if settings.get("ltx_words", True) else ""
            prompt = pair_prompt(said, moves[energy], full, perf, drive_face(settings, expr, pc["drive"])) if own == TOGETHER else \
                singer_prompt(said, "" if own else singer, moves[energy], full, perf, drive_face(settings, expr, pc["drive"]), frame,
                              has_portrait=has_portrait or bool(own), how=treatment_move(settings, perf, moves[energy], full, pc["drive"]))
            moves[energy] += 1
            picture: Any = "singer"
        elif camera == "away":
            # a treatment's scenes each open on a picture of their own: carried on into another framing, LTX made up
            # whoever the last one had not shown
            want_hold = ov["hold"] if isinstance(ov.get("hold"), bool) else pc["away_hold"] and not treatment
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
            elif story_new is not None or prev_camera != "story" or fresh_sec_pic or story_chain >= max_story_chain \
                    or treatment:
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
                elif len(parts) == 0 and who != "place" and not sec_pic and not treatment:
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
        parts.append({"at": pc["at"], "until": pc["until"], "prompt": prompt, "camera": camera, "new": new,
                      "picture": picture if new else None, "sung": sung, "custom_prompt": custom_prompt,
                      "section_cue": sec_cue, "drive": pc["drive"], "singer_angle_idx": singer_angle_idx, "edit": edits.get(i),
                      "director_cut": bool(pc["chosen"] and cutaways in ("some", "many")),
                      "custom_hold": ov.get("hold") if isinstance(ov.get("hold"), bool) else None,
                      "custom_camera": ov.get("camera") if ov.get("camera") in ("singer", "story", "away") else "auto",
                      **({"singer": own} if own else {}), **({"by": by} if by else {}),
                      **({"mood": ov["mood"]} if camera == "singer" and "mood" in ov else {})})

    if settings.get("ltx_transition") == "mixed":
        _mix_transitions(parts, take_id, rhythm_seed)
    return _fit_frames(parts, settings, start, chain_overlap)


def _mix_transitions(parts: list[dict[str, Any]], take_id: str, rhythm_seed: int) -> None:
    """Cuts all the way, but for the first shot of each new section: that comes in one of the other ways, picked at
    random and never the same one twice running."""
    rng, last = random.Random(int(hashlib.sha1(f"{take_id}:mix:{rhythm_seed}".encode()).hexdigest()[:12], 16)), ""
    for before, p in zip(parts, parts[1:]):
        p["way_in"] = "cut"
        if p["new"] and p["section_cue"] != before["section_cue"]:
            p["way_in"] = last = rng.choice([w for w in LTX_TRANSITIONS if w not in ("cut", "mixed", last)])


def _drives_by_name(sections: list, end: float) -> list[dict[str, Any]]:
    """How hard a song drives by the names of its sections, where it has not been measured."""
    out = []
    for sc, after in zip(sections, [*sections[1:], None]):
        name = str(sc.get("name", "")).lower()
        out.append({"at": float(sc["start"]), "until": float(after["start"]) if after else max(end, float(sc["start"]) + 1), "drive":
                    "fast" if any(w in name for w in ("chorus", "hook", "drop", "solo")) and "pre" not in name else
                    "quiet" if any(w in name for w in ("intro", "outro", "bridge", "interlude")) else "held"})
    return out


def _follow_the_music(pieces: list[dict[str, Any]], cutaways: str, rhythm_seed: int) -> tuple[set[int], set[int], set[int]]:
    """Which sung pieces are scenes and which of the singer's carry on with no cut, for a look that follows the music.
    The singer has about three in four ("some"), or every other ("many"): always where it is quiet, where a section
    opens and where the music has just changed.  Off a fast stretch, two of their pieces are one long shot."""
    every, since, away, held = 2 if cutaways == "many" else 4, 1 + int(rhythm_seed or 0) % 2, set(), set()
    for i, pc in enumerate(pieces):
        if not pc["sung"]:
            continue
        before = pieces[i - 1] if i else None
        opens = not before or before["section"] != pc["section"] or before["drive"] != pc["drive"]
        since += 1
        if since >= every and pc["drive"] != "quiet" and not opens:
            away.add(i)
            since = 0
        elif before and before["sung"] and i - 1 not in away and i - 1 not in held and not opens and pc["drive"] != "fast" \
                and pc["until"] - before["at"] <= 20:
            held.add(i)
    return away, set(), held


def _cut_scenes(pieces: list[dict[str, Any]], treatment: str, pacing: str, cameras: dict[int, str | None],
                lines: list[dict[str, Any]], downbeats: list[float], beats: list[float]) -> list[dict[str, Any]]:
    """The scenes cut to a treatment's own rhythm, on the beat.  Nobody sings in one, so a cut need not wait for the
    end of a line; the singer's shots stay whole."""
    out: list[dict[str, Any]] = []
    for i, pc in enumerate(pieces):
        held = treatments.rhythm(treatment, pacing, pc["section_cue"], pc.get("drive") or "")
        camera = cameras.get(i) if cameras.get(i) in ("singer", "away", "story") else \
            "away" if pc["away"] else "singer" if pc["sung"] else "story"
        length = pc["until"] - pc["at"]
        n = min(max(round(length / (sum(held) / 2)), math.ceil(length / held[1])), int((length + 0.01) / LTX_MIN_PART)) \
            if held and camera != "singer" else 1
        if n < 2:
            out.append(pc)
            continue
        at = [pc["at"]]
        for k in range(1, n):
            lo, hi = at[-1] + LTX_MIN_PART, pc["until"] - LTX_MIN_PART * (n - k)
            aim = max(lo, min(hi, at[-1] + (pc["until"] - at[-1]) / (n - k + 1)))
            at.append(_snap_to_grid(aim, max(lo, aim - 0.6), min(hi, aim + 0.6), [], beats or downbeats))
        for k, (a, b) in enumerate(zip(at, at[1:] + [pc["until"]])):
            out.append({**pc, "at": a, "until": b, "sung": sung_in(a, b, lines) if lines else "", "cut": True,
                        "away": pc["away"] or (camera != "singer" and bool(pc["sung"])), "away_hold": False, "cue_new": pc["cue_new"] and not k, "picture": None if k else pc["picture"]})
    return out


def _stretch_of(whole: list[dict[str, Any]], settings: dict, start: float, length: float,
                lines: list[dict[str, Any]], chain_overlap: int) -> list[dict[str, Any]]:
    """A stretch of a whole song's plan as a plan of its own: its first shot opens afresh, on what the scene it
    belongs to opened on, and a sliver of a shot at either end goes to its neighbour."""
    end = start + length
    inside = [i for i, p in enumerate(whole) if min(end, p["until"]) - max(start, p["at"]) > 0.01]
    while len(inside) > 1 and min(end, whole[inside[0]]["until"]) - start < LTX_MIN_PART:
        inside.pop(0)
    while len(inside) > 1 and end - whole[inside[-1]]["at"] < LTX_MIN_PART:
        inside.pop()
    out = []
    for i in inside:
        p = dict(whole[i])
        if not out:
            head = i
            while head > 0 and not whole[head]["new"]:
                head -= 1
            p.update(at=start, new=True, picture=whole[head]["picture"], singer_angle_idx=whole[head]["singer_angle_idx"])
        if i == inside[-1]:
            p["until"] = end
        heard = sung_in(p["at"], p["until"], lines) if lines else ""
        if heard and p["sung"] and heard != p["sung"] and not p["custom_prompt"]:
            p["prompt"] = p["prompt"].replace(p["sung"], heard)
            p["sung"] = heard
        out.append(p)
    return _fit_frames(out, settings, start, chain_overlap)


def _fit_frames(parts: list[dict[str, Any]], settings: dict, start: float, chain_overlap: int) -> list[dict[str, Any]]:
    """How many frames each shot is, and where it starts hearing the song."""
    trans = settings.get("ltx_transition") if settings.get("ltx_transition") in LTX_TRANSITIONS else "cut"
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
            way = p.get("way_in", "cut") if trans == "mixed" else trans
            overlap = min(LTX_TRANS_FRAMES.get(way, 0), max(0, prev_f - 12))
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
        p["transition"] = way if (idx > 0 and fresh and overlap > 1) else "cut"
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


def picture_missing(take_id: str, spec: Any) -> bool:
    """Whether a picture chosen for a video is gone (deleted since), so that the cover stands in for it."""
    s = str(spec or "").strip()
    if s.startswith("u:"):
        return artwork.pool_path(s[2:]) is None
    return bool(artwork.HISTORY_ID_RE.match(s)) and not (artwork.history_dir(take_id) / f"{s}.png").is_file()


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
    return cover_picture(take_id)


def look_cast(look: str) -> str:
    """Who the scenes of a look have in them: the "singer", the two singers of a duet ("pair", else its own characters), its
    own characters ("others"), or nobody ("places")."""
    made = LOOKS[look]
    treatment = treatments.get(made.get("ltx_treatment")) or {}
    return "singer" if treatment.get("stars") else "pair" if treatment.get("pair") else "others" if treatment else "places"


def on_stage(settings: dict) -> bool:
    """Whether the singer's picture shows them on a stage already, for a look that is set on one."""
    return bool((treatments.get(settings.get("ltx_treatment")) or {}).get("stage") and settings.get("ltx_on_stage")
                and settings["ltx_on_stage"] == (settings.get("ltx_singer") or "cover"))


def drive_face(settings: dict, expr: str, drive: str) -> str:
    """The singer's expression where a look follows the music, unless another was chosen in the Storyboard."""
    name = settings.get("ltx_treatment") or ""
    faces = (treatments.get(name) or {}).get("faces") or {}
    return faces.get(drive, expr) if name and expr == LOOKS[name]["board"].get("expr") else expr


def treatment_move(settings: dict, perf: str, k: int, full: bool, drive: str = "") -> str:
    """The treatment's own way to perform, unless another was chosen in the Storyboard."""
    name = settings.get("ltx_treatment") or ""
    return treatments.move(name, k, full, drive, settings.get("ltx_film") or "") if name and perf == LOOKS[name]["board"].get("perf") else ""


def details_of(settings: dict, spec: str) -> dict[str, str]:
    """What was set about the singer in this picture ("" for the cover), here or else in the last video they were in."""
    spec = spec or "cover"
    here = (settings.get("ltx_details") or {}).get(spec)
    return here if here is not None else artwork.pool_details(spec[2:]) if spec.startswith("u:") else {}


def details_now(take_id: str, settings: dict) -> dict[str, dict[str, str]]:
    """Those of this video's singers as they are set now: a scene drawn again goes by them, whenever it was planned."""
    now = load_settings(take_id)
    return {spec: details_of(now, spec) for spec in (settings.get("ltx_singer") or "cover", settings.get("ltx_singer_2")) if spec}


def own_photos(settings: dict) -> list[str]:
    """The other pictures of the singer picked by hand.  Settings saved before they had a name of their own have them
    among the angles, where the ones drawn say so."""
    return settings.get("ltx_singer_photos") or [
        a for a in settings.get("ltx_singer_angles") or [] if a.startswith("u:") and artwork.pool_kind(a[2:]) in ("upload", "portrait")][:MAX_PHOTOS]


def singer_photo_files(take_id: str, settings: dict) -> list[Path]:
    """The files of those pictures, but for any deleted since."""
    views = settings.get("ltx_singer_views") or {}
    refs = sorted(own_photos(settings), key=lambda ref: ("front", "side", "far", None).index(views.get(ref)))       # the best of their face first
    return [resolve_picture_spec(take_id, ref) for ref in refs if not picture_missing(take_id, ref)]


def films_used(take_id: str, name: str) -> list[str]:
    """How the last videos of this look were filmed, this take's own first."""
    mine = load_settings(take_id)
    found = [mine["ltx_film"]] if mine["ltx_treatment"] == name else []
    others = []
    for path in folder(take_id).parent.glob("*/settings.json"):
        try:
            if path.parent.name != folder(take_id).name:
                others.append((path.stat().st_mtime, json.loads(path.read_text(encoding="utf-8"))))
        except (OSError, ValueError):
            continue
    others.sort(key=lambda x: -x[0])
    return [f for f in found + [s.get("ltx_film") for _, s in others if isinstance(s, dict) and s.get("ltx_treatment") == name] if f]


def angles_for(settings: dict) -> str:
    """What a treatment's angles of the singer are drawn for: the treatment, the singer (from every picture of them) and
    the story's place."""
    if not settings.get("ltx_treatment"):
        return ""
    place = str((settings.get("ltx_board") or {}).get("place") or "")
    photos = settings.get("ltx_singer_photos") or []
    more = "+" + hashlib.sha1(" ".join(photos).encode()).hexdigest()[:6] if photos else ""
    if details := singer_details.lasting(details_of(settings, settings.get("ltx_singer") or "")):       # with the place: changed, the ones drawn are still of them
        place += json.dumps(details, sort_keys=True)
    return f"{settings['ltx_treatment']}{'@stage' if on_stage(settings) else ''}:{settings.get('ltx_singer') or ''}{more}:{hashlib.sha1(place.encode()).hexdigest()[:8]}"


def placed_singer(settings: dict) -> bool:
    """Whether the angles show this singer in this treatment's own world.  In an earlier place of its story they still
    do: only a new story draws them again."""
    if not (settings.get("ltx_treatment") and settings.get("ltx_singer_angles")) or on_stage(settings):
        return False
    drawn, now = str(settings.get("ltx_angles_for") or ""), angles_for(settings).rsplit(":", 1)[0]
    return now in (drawn, drawn.rsplit(":", 1)[0])


def singer_refs(settings: dict) -> list[str]:
    """The pictures the singer's shots go round: theirs and the other angles, or only the angles where they place the
    singer in the video's world.  Not one they are far off in or side-on: as they turn to sing, the video model makes up
    the face it was not shown."""
    own = [] if placed_singer(settings) else [settings.get("ltx_singer") or "cover"]
    refs, views = own + [a for a in settings.get("ltx_singer_angles") or [] if a not in own], settings.get("ltx_singer_views") or {}
    return [r for r in refs if views.get(r) not in ("side", "far")] or refs


def singer_angles(settings: dict) -> int:
    """How many pictures of the singer the shots go round."""
    return len(singer_refs(settings))


def singer_angle_pictures(take_id: str, settings: dict) -> list[Path]:
    """The singer's picture and the other angles; only the angles where they place the singer in the video's world."""
    first, main = singer_picture(take_id, settings), settings.get("ltx_singer") or "cover"
    out: list[Path] = []
    for ref in singer_refs(settings):
        p = first if ref == main else resolve_picture_spec(take_id, ref)
        if (ref == main or p.is_file()) and p not in out:
            out.append(p)
    return out or [first]


def singer_picture(take_id: str, settings: dict) -> Path:
    """The picture the singer's shots start from: an uploaded picture or the earlier cover chosen for it (its clean
    copy if it has one), else the cover."""
    hid = settings.get("ltx_singer") or ""
    return resolve_picture_spec(take_id, hid) if hid else cover_picture(take_id)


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
    return cover_picture(take_id)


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


def ltx_sizes_for(fmt: str, quality: str = "standard", size: Any = None) -> tuple[int, int]:
    """What LTX draws at: the video's own `size`, else the one for this quality; a draft is half of that, its first pass
    alone."""
    w, h = size or (LTX_SIZES_LARGE if quality == "large" else LTX_SIZES)[fmt]
    return (w // 2, h // 2) if quality in ("draft", "fast") else (w, h)


def _ltx_common(g: dict, prompt: str, cond_name: str | None, image: str | None, tail_video: str | None) -> None:
    """What both graphs start with: the prompt (encoded before, or here) and the picture or clip a shot opens on."""
    if cond_name:
        g["20"] = ("YeufonicLoadCond", {"name": cond_name})
    else:
        g["3"] = ("CLIPLoader", {"clip_name": LTX_FILES["text"], "type": "ltxv", "device": "default"})
        g["20"] = ("CLIPTextEncode", {"text": prompt, "clip": ["3", 0]})
    g["21"] = ("ConditioningZeroOut", {"conditioning": ["20", 0]})
    g["22"] = ("LTXVConditioning", {"positive": ["20", 0], "negative": ["21", 0], "frame_rate": float(LTX_FPS)})
    if tail_video or image:
        g["10"] = ("YeufonicLoadClipFrames", {"name": tail_video}) if tail_video else ("LoadImage", {"image": image})
        g["11"] = ("LTXVPreprocess", {"image": ["10", 0], "img_compression": 18})


def _ltx_guider(video: list, audio: list) -> tuple[tuple[str, dict], tuple[str, dict]]:
    """The joined picture and sound a pass works on, and its guider (at cfg 1, as the distilled model wants)."""
    return (("LTXVConcatAVLatent", {"video_latent": video, "audio_latent": audio}),
            ("LTXVDualCFGGuider", {"model": ["1", 0], "positive": ["22", 0], "negative": ["22", 1],
                                   "video_cfg": 1.0, "audio_cfg": 1.0}))


def _ltx_second_pass(g: dict, video: list, audio: list, opens_on_picture: bool, seed: int) -> list:
    """The high-quality pass: the first pass's picture doubled in size, its first frames set to the picture again at
    full size, and three refining steps.  Gives the finished latent."""
    g["5"] = ("LatentUpscaleModelLoader", {"model_name": LTX_FILES["upscaler"]})
    g["40"] = ("LTXVLatentUpsampler", {"samples": video, "upscale_model": ["5", 0], "vae": ["2", 0]})
    if opens_on_picture:
        g["41"] = ("LTXVImgToVideoInplace", {"vae": ["2", 0], "image": ["11", 0], "latent": ["40", 0],
                                             "strength": 1.0, "bypass": False})
    g["42"], g["43"] = _ltx_guider(["41", 0] if opens_on_picture else ["40", 0], audio)
    g["44"] = ("RandomNoise", {"noise_seed": seed + 1})
    g["45"] = ("ManualSigmas", {"sigmas": "0.85, 0.7250, 0.4219, 0.0"})
    g["46"] = ("SamplerCustomAdvanced", {"noise": ["44", 0], "guider": ["43", 0], "sampler": ["35", 0],
                                         "sigmas": ["45", 0], "latent_image": ["42", 0]})
    g["47"] = ("LTXVSeparateAVLatent", {"av_latent": ["46", 0]})
    return ["47", 0]


def _ltx_finish(g: dict, video: list, name: str) -> dict[str, Any]:
    g["48"] = ("VAEDecodeTiled", {"samples": video, "vae": ["2", 0], "tile_size": 512, "overlap": 64,
                                  "temporal_size": 64, "temporal_overlap": 16})
    g["49"] = ("YeufonicSaveClip", {"images": ["48", 0], "fps": float(LTX_FPS), "name": name})
    return {k: {"class_type": c, "inputs": i} for k, (c, i) in g.items()}


def ltx_graph(image: str | None, audio: str, prompt: str, width: int, height: int, frames: int, seed: int, name: str,
              strength: float = 0.68, quality: str = "standard", cond_name: str | None = None,
              save_latent: str | None = None, tail_video: str | None = None) -> dict[str, Any]:
    """LTX-2.5 from a picture (or multi-frame clip tail) and a stretch of audio; from the words alone with neither.
    - `quality="standard"`: half-size Stage 1 + x2 latent upscaler + 3-step high-res Stage 2.
    - `quality="draft"`: Stage 1 only at (width, height) = half of LTX_SIZES (~3-4x faster, lowest GPU load);
      when `save_latent` is given, also writes the Stage-1 video + audio latents via YeufonicSaveLatent so the
      approved Draft can be upgraded 1-to-1 to High Quality with `ltx_upgrade_graph`.
    - `cond_name`: loads pre-encoded prompt conditioning via YeufonicLoadCond (zero text-encoder VRAM!).
    - `tail_video`: loads a 9-frame mp4 tail via YeufonicLoadClipFrames so chained continuations inherit exact
      3D velocity and motion direction from the preceding clip instead of reversing from a single still frame."""
    on_picture = bool(image or tail_video)
    draft = quality in ("draft", "fast")
    s1_w, s1_h = (width, height) if draft else (width // 2, height // 2)
    g: dict[str, tuple[str, dict[str, Any]]] = {
        "1": ("UNETLoader", {"unet_name": LTX_FILES["unet"], "weight_dtype": "default"}),
        "2": ("VAELoader", {"vae_name": LTX_FILES["vae"]}),
        "4": ("VAELoader", {"vae_name": LTX_FILES["audio_vae"]}),
        "12": ("LoadAudio", {"audio": audio}),
        "13": ("LTXVAudioVAEEncode", {"audio": ["12", 0], "audio_vae": ["4", 0]}),
        "14": ("SolidMask", {"value": 0.0, "width": s1_w, "height": s1_h}),
        "15": ("SetLatentNoiseMask", {"samples": ["13", 0], "mask": ["14", 0]}),
        "30": ("EmptyLTXVLatentVideo", {"width": s1_w, "height": s1_h, "length": frames, "batch_size": 1}),
        "34": ("RandomNoise", {"noise_seed": seed}),
        "35": ("KSamplerSelect", {"sampler_name": "euler_ancestral"}),
        "36": ("ManualSigmas", {"sigmas": "1.0, 0.99375, 0.9875, 0.98125, 0.975, 0.909375, 0.725, 0.421875, 0.0"}),
        "37": ("SamplerCustomAdvanced", {"noise": ["34", 0], "guider": ["33", 0], "sampler": ["35", 0],
                                         "sigmas": ["36", 0], "latent_image": ["32", 0]}),
        "38": ("LTXVSeparateAVLatent", {"av_latent": ["37", 0]}),
    }
    _ltx_common(g, prompt, cond_name, image, tail_video)
    if on_picture:
        g["31"] = ("LTXVImgToVideoInplace", {"vae": ["2", 0], "image": ["11", 0], "latent": ["30", 0],
                                             "strength": strength, "bypass": False})
    g["32"], g["33"] = _ltx_guider(["31", 0] if on_picture else ["30", 0], ["15", 0])
    if not draft:
        return _ltx_finish(g, _ltx_second_pass(g, ["38", 0], ["38", 1], on_picture, seed), name)
    if save_latent:
        g["50"] = ("YeufonicSaveLatent", {"video_latent": ["38", 0], "audio_latent": ["38", 1], "name": save_latent})
    return _ltx_finish(g, ["38", 0], name)


def ltx_upgrade_graph(latent_file: str, image: str | None, prompt: str, seed: int, name: str,
                      cond_name: str | None = None, tail_video: str | None = None) -> dict[str, Any]:
    """Stage-2-only LTX-2.5 upgrade graph: loads a shot's saved Stage-1 video + audio latents from `latent_file` and
    runs the high-quality pass on them, without re-running Stage 1."""
    g: dict[str, tuple[str, dict[str, Any]]] = {
        "1": ("UNETLoader", {"unet_name": LTX_FILES["unet"], "weight_dtype": "default"}),
        "2": ("VAELoader", {"vae_name": LTX_FILES["vae"]}),
        "6": ("YeufonicLoadLatent", {"name": latent_file}),
        "35": ("KSamplerSelect", {"sampler_name": "euler_ancestral"}),
    }
    _ltx_common(g, prompt, cond_name, image, tail_video)
    return _ltx_finish(g, _ltx_second_pass(g, ["6", 0], ["6", 1], bool(image or tail_video), seed), name)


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


def _made_from(settings: dict[str, Any] | None) -> dict[str, Any]:
    """The settings a video's shots are made from: its quality (an upgrade changes it), its grain (put on when they are
    joined) and how the storyline came to be written do not make it out of date."""
    apart = {"ltx_quality", "ltx_grain", "ltx_hand", "ltx_board", "ltx_look", "ltx_told_two"}
    made = {k: v for k, v in clean_settings(settings).items() if k not in apart}
    seen = (made["ltx_singer"] or "cover", made["ltx_singer_2"])
    made["ltx_details"] = {k: v for k, v in made["ltx_details"].items() if v and k in seen}
    return made


def out_of_date(data: dict[str, Any], current: dict[str, Any]) -> dict[str, bool]:
    """Whether the settings have changed since these shots were planned, and whether the story itself has."""
    was, now = _made_from(data.get("settings")), _made_from(current)
    return {"stale": was != now, "new_story": was["ltx_prompt"] != now["ltx_prompt"]}


def stale(take_id: str) -> dict[str, dict[str, bool]]:
    """What the settings as they are now say of each video of the take with its shots kept, by name: whether it is out of
    date, or has to be put together again."""
    says = ("stale", "new_story", "complete", "resumable", "behind")
    return {name: {k: st[k] for k in says} for name, st in all_parts_states(take_id).items()}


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
        made_with = meta.get("settings")
        same = isinstance(made_with, dict) and _made_from(made_with) == _made_from(current)
        out.append({"name": mp4.stem, "format": meta.get("format"), "length": meta.get("length"),
                    "seconds": meta.get("seconds"), "start": meta.get("start"), "bytes": st.st_size,
                    "made": int(st.st_mtime), "v": st.st_mtime_ns, "quality": render_q,
                    "stale_picture": meta.get("stamp") != stamp, "stale_settings": not same})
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


def has_video(take_id: str) -> bool:
    """Whether the take has a finished video of any length, for the library's card."""
    d = folder(take_id)
    return d.is_dir() and any(RENDER_NAME_RE.match(p.stem) and not p.stem.endswith("-preview") for p in d.glob("*.mp4"))


def best_video(take_id: str) -> dict[str, Any] | None:
    """The video the Videos playlist plays for a take: the newest of the whole song, else the newest there is."""
    best = full_render_info(take_id)
    if not best:
        d = folder(take_id)
        found = [(p.stat().st_mtime_ns, p.stem) for p in d.glob("*.mp4")
                 if RENDER_NAME_RE.match(p.stem) and not p.stem.endswith("-preview")] if d.is_dir() else []
        if not found:
            return None
        v, name = max(found)
        best = {"name": name, "url": f"/api/takes/{take_id}/animation/{name}.mp4?v={v}", "v": v}
    try:
        meta = json.loads((folder(take_id) / f"{best['name']}.json").read_text(encoding="utf-8"))
        seconds, start = float(meta.get("seconds") or 0) or None, float(meta.get("start") or 0)
    except (OSError, ValueError, TypeError, AttributeError):
        seconds, start = None, 0.0
    return {**best, "seconds": seconds, "start": start, "made": best["v"] / 1e9}


def takes_with_videos() -> dict[str, dict[str, Any]]:
    """Every take that has a finished video, with the one to play."""
    root = artwork.art_dir() / "anim"
    if not root.is_dir():
        return {}
    return {d.name: best for d in root.iterdir() if d.is_dir() and (best := best_video(d.name))}


# ------------------------------------------------------------------------------------------------ LTX checkpoints / parts

def parts_dir(take_id: str, name: str) -> Path:
    return folder(take_id) / "parts" / name


_PLAN_LOCK = threading.Lock()      # the page asks for a plan while its job saves it


def load_parts_plan(take_id: str, name: str) -> dict[str, Any] | None:
    if not RENDER_NAME_RE.match(name):
        return None
    p = parts_dir(take_id, name) / "plan.json"
    try:
        with _PLAN_LOCK:
            if not p.is_file():
                return None
            text = p.read_text(encoding="utf-8")
        data = json.loads(text)
        return data if isinstance(data, dict) and isinstance(data.get("parts"), list) else None
    except (OSError, ValueError):
        return None


def save_parts_plan(take_id: str, name: str, data: dict[str, Any]) -> Path:
    d = parts_dir(take_id, name)
    d.mkdir(parents=True, exist_ok=True)
    data = {**data, "name": name, "updated": time.time()}
    dest = d / "plan.json"
    tmp = d / "plan.tmp"
    text = json.dumps(data, indent=1)
    with _PLAN_LOCK:
        tmp.write_text(text, encoding="utf-8")
        replace_file(tmp, dest)
    return dest


def delete_parts(take_id: str, name: str) -> bool:
    if not RENDER_NAME_RE.match(name):
        return False
    d = parts_dir(take_id, name)
    if d.is_dir():
        shutil.rmtree(d, ignore_errors=True)
        return True
    return False


# ---- earlier versions: a new video sets the last one of its shape aside whole, shots and all

KEEP_VERSIONS = 3      # of the ones never finished; a finished video goes only when it is deleted
VERSION_ID_RE = re.compile(r"^\d{8}-\d{6}(?:-\d{1,3})?$")


def versions_dir(take_id: str, name: str) -> Path:
    return folder(take_id) / "versions" / name


def film_of(take_id: str, name: str) -> str | None:
    """Which set of shots the video on disk was joined from (join gives each its own mark); None for a moving
    picture or a video from before the marks."""
    try:
        meta = json.loads((folder(take_id) / f"{name}.json").read_text(encoding="utf-8"))
        return (meta.get("engine") or {}).get("film") or None
    except (OSError, ValueError, AttributeError):
        return None


def is_joined(take_id: str, name: str, plan: dict[str, Any]) -> bool:
    """Whether the video on disk is these shots, joined."""
    mp4 = folder(take_id) / f"{name}.mp4"
    if not mp4.is_file():
        return False
    if "film" in plan:
        return bool(plan["film"]) and plan["film"] == film_of(take_id, name)
    return True     # both from before the marks


def is_behind(take_id: str, name: str, plan: dict[str, Any]) -> bool:
    """Whether the video on disk was joined from these shots before some of them were changed."""
    return bool(plan.get("film_was")) and not plan.get("film") and plan["film_was"] == film_of(take_id, name)


def _new_version(root: Path) -> Path:
    stamp = time.strftime("%Y%m%d-%H%M%S")
    vid, n = stamp, 1
    while (root / vid).exists():
        n += 1
        vid = f"{stamp}-{n}"
    (root / vid).mkdir(parents=True)
    return root / vid


def _copy_video(take_id: str, name: str, dest: Path) -> None:
    for suffix in (".mp4", ".json"):
        src = folder(take_id) / f"{name}{suffix}"
        if not src.is_file():
            continue
        try:
            if suffix == ".json":      # written over in place by the next video, so never shared with it
                raise OSError
            os.link(src, dest / f"video{suffix}")
        except OSError:
            shutil.copy2(src, dest / f"video{suffix}")


def _same_video(a: Path, b: Path) -> bool:
    """Whether these are one video: a link to it, or a copy with its time kept."""
    try:
        x, y = a.stat(), b.stat()
    except OSError:
        return False
    return (x.st_size, x.st_mtime_ns) == (y.st_size, y.st_mtime_ns)


def keep_version(take_id: str, name: str, spare: str | None = None) -> str | None:
    """Set the video there is and its shots aside to make room for a new one.  A video whose shots were removed to save
    space is kept as well, by itself; shots of which none was made are let go.  A finished video is never let go here:
    of the ones that were not finished the oldest beyond KEEP_VERSIONS are, but never `spare`."""
    plan = load_parts_plan(take_id, name)
    d, root, mp4 = parts_dir(take_id, name), versions_dir(take_id, name), folder(take_id) / f"{name}.mp4"
    made = bool(plan and any(p.get("done") and (d / (p.get("clip") or "")).is_file() for p in plan["parts"]))
    its = bool(plan and made and (is_joined(take_id, name, plan) or is_behind(take_id, name, plan)))
    if mp4.is_file() and not its and not any(_same_video(mp4, p) for p in root.glob("*/video.mp4")):
        _copy_video(take_id, name, _new_version(root))
    if not made:
        delete_parts(take_id, name)
        return None
    dest = _new_version(root)
    if its:
        _copy_video(take_id, name, dest)
    with _PLAN_LOCK:
        move_folder(d, dest / "parts")
    vid = dest.name
    kept = sorted((p for p in root.iterdir() if p.is_dir() and VERSION_ID_RE.match(p.name) and not (p / "video.mp4").is_file()),
                  key=lambda p: p.name)
    for old in [p for p in kept if p.name not in (spare, vid)][:max(0, len(kept) - KEEP_VERSIONS)]:
        log.warning("Take %s's %s video of %s was never finished, and its shots make room: %d of those are kept", take_id, name,
                    old.name, KEEP_VERSIONS)
        shutil.rmtree(old, ignore_errors=True)
    return vid


def versions(take_id: str) -> dict[str, list[dict[str, Any]]]:
    """The videos set aside, by shape and length, newest first."""
    out: dict[str, list[dict[str, Any]]] = {}
    root = folder(take_id) / "versions"
    if not root.is_dir():
        return out
    for sub in sorted(root.iterdir()):
        if not sub.is_dir() or not RENDER_NAME_RE.match(sub.name):
            continue
        for d in sorted((p for p in sub.iterdir() if p.is_dir() and VERSION_ID_RE.match(p.name)),
                        key=lambda p: p.name, reverse=True):
            video = d / "video.mp4"
            try:
                plan = json.loads((d / "parts" / "plan.json").read_text(encoding="utf-8"))
            except (OSError, ValueError):
                if not video.is_file():
                    continue
                try:        # its shots were removed: what it says about itself
                    said = json.loads((d / "video.json").read_text(encoding="utf-8"))
                except (OSError, ValueError):
                    said = {}
                plan = {"start": said.get("start"), "seconds": said.get("seconds"), "updated": video.stat().st_mtime,
                        "quality": (said.get("engine") or {}).get("quality"), "film": (said.get("engine") or {}).get("film")}
            shots = plan.get("parts") or []
            out.setdefault(sub.name, []).append({
                "id": d.name, "made": int(plan.get("updated") or d.stat().st_mtime), "shots": len(shots),
                "done": sum(1 for p in shots if p.get("done")), "quality": plan.get("quality") or "standard",
                "start": plan.get("start") or 0.0, "seconds": plan.get("seconds"),
                # still the video the take has, until the new shots are joined into theirs
                "current": bool(mark := plan.get("film") or plan.get("film_was")) and mark == film_of(take_id, sub.name)
                or _same_video(video, folder(take_id) / f"{sub.name}.mp4"),
                "has_video": video.is_file(), "v": video.stat().st_mtime_ns if video.is_file() else 0})
    return out


def version_video(take_id: str, name: str, vid: str) -> Path | None:
    if not RENDER_NAME_RE.match(name) or not VERSION_ID_RE.match(vid):
        return None
    p = versions_dir(take_id, name) / vid / "video.mp4"
    return p if p.is_file() else None


def restore_version(take_id: str, name: str, vid: str) -> bool:
    """Bring an earlier version back; the one it replaces is set aside in its turn."""
    if not RENDER_NAME_RE.match(name) or not VERSION_ID_RE.match(vid):
        return False
    src = versions_dir(take_id, name) / vid
    shots = (src / "parts" / "plan.json").is_file()
    if not shots and not (src / "video.mp4").is_file():
        return False
    keep_version(take_id, name, spare=vid)
    if shots:
        parts_dir(take_id, name).parent.mkdir(parents=True, exist_ok=True)
        with _PLAN_LOCK:
            move_folder(src / "parts", parts_dir(take_id, name))
    for suffix in (".mp4", ".json"):
        if (src / f"video{suffix}").is_file():
            replace_file(src / f"video{suffix}", folder(take_id) / f"{name}{suffix}")
    shutil.rmtree(src, ignore_errors=True)
    return True


def delete_version(take_id: str, name: str, vid: str) -> bool:
    if not RENDER_NAME_RE.match(name) or not VERSION_ID_RE.match(vid):
        return False
    d = versions_dir(take_id, name) / vid
    if not d.is_dir():
        return False
    shutil.rmtree(d, ignore_errors=True)
    return True


# ---- all of them, to look after: the finished videos, and the shots each was made from

def _bytes_in(*paths: Path) -> int:
    total = 0
    for root in paths:
        for p in root.rglob("*") if root.is_dir() else ():
            try:
                total += p.stat().st_size if p.is_file() else 0
            except OSError:
                continue
    return total


def _shots_of_video(take_id: str, name: str) -> Path | None:
    """Where the shots of the video in use are: beside it, or set aside already for new ones that are being made."""
    plan = load_parts_plan(take_id, name)
    if plan and (is_joined(take_id, name, plan) or is_behind(take_id, name, plan)):
        return parts_dir(take_id, name)
    its = next((v for v in versions(take_id).get(name, []) if v["current"]), None)
    return versions_dir(take_id, name) / its["id"] if its else None


def films(take_id: str) -> list[dict[str, Any]]:
    """Every video of the take, newest first, and what each takes up.  `id` is "" for the one in use (the card's, the
    Visualizer's), "new" for shots not joined into a video yet, else the version's."""
    d = folder(take_id)
    if not d.is_dir():
        return []
    out: list[dict[str, Any]] = []
    kept, now = versions(take_id), {r["name"]: r for r in renders(take_id)}
    planned = {p.name for p in (d / "parts").iterdir() if p.is_dir()} if (d / "parts").is_dir() else set()

    def add(name: str, vid: str, **what: Any) -> None:
        shape, length = name.split("-", 1)
        out.append({"name": name, "id": vid, "format": shape, "length": length, "shots": 0, "done": 0, "shot_bytes": 0, **what})

    for name in sorted(n for n in {*now, *kept, *planned} if RENDER_NAME_RE.match(n) and not n.endswith("-preview")):
        video, state = now.get(name), parts_state(take_id, name) if name in planned else None
        where = _shots_of_video(take_id, name) if video else None
        its = next((v for v in kept.get(name, []) if v["current"]), None) if video else None
        if video:
            beside = where == parts_dir(take_id, name)
            count = state if beside else {"total": its["shots"], "done": its["done"]} if its else None
            add(name, "", made=video["made"], v=video["v"], bytes=video["bytes"], seconds=video["seconds"], start=video["start"],
                quality=video["quality"],
                shot_bytes=_bytes_in(where if beside else where / "parts") if where else 0,
                **({"shots": count["total"], "done": count["done"]} if count else {}))
        if state and where != parts_dir(take_id, name):
            add(name, "new", made=int((load_parts_plan(take_id, name) or {}).get("updated") or 0), v=0, bytes=0, seconds=state.get("seconds"),
                quality=state.get("quality"), shots=state["total"], done=state["done"], shot_bytes=_bytes_in(parts_dir(take_id, name)))
        for v in kept.get(name, []):
            if not (video and v["current"]):
                at = versions_dir(take_id, name) / v["id"]
                size = (at / "video.mp4").stat() if v["has_video"] else None
                add(name, v["id"], made=int(size.st_mtime) if size else v["made"], v=v["v"], bytes=size.st_size if size else 0,
                    seconds=v["seconds"], start=v["start"], quality=v["quality"], shots=v["shots"], done=v["done"],
                    shot_bytes=_bytes_in(at / "parts"))
    return sorted(out, key=lambda f: -f["made"])


def delete_film(take_id: str, name: str, vid: str = "", shots_only: bool = False) -> bool:
    """Delete one of them (`id` as `films` gives it), or only its shots.  With the one in use gone, the newest finished
    one of its shape takes its place."""
    if not RENDER_NAME_RE.match(name):
        return False
    mp4 = folder(take_id) / f"{name}.mp4"
    if vid == "new" or (not vid and not mp4.is_file()):
        return delete_parts(take_id, name)
    if vid:
        if not shots_only or not version_video(take_id, name, vid):
            return delete_version(take_id, name, vid)
        shutil.rmtree(versions_dir(take_id, name) / vid / "parts", ignore_errors=True)
        return True
    where = _shots_of_video(take_id, name)
    if where:
        shutil.rmtree(where, ignore_errors=True)
    if shots_only:
        return bool(where)
    for suffix in (".mp4", ".json"):
        (folder(take_id) / f"{name}{suffix}").unlink(missing_ok=True)
    left = [v for v in versions(take_id).get(name, []) if v["has_video"]]
    if left and not parts_dir(take_id, name).is_dir():        # not in the way of new ones being made
        restore_version(take_id, name, left[0]["id"])
    return True


# ---- attempts: a shot made again keeps what it was, to go back to

KEEP_ATTEMPTS = 4
_ATTEMPT_WORDS = ("prompt", "shot_text", "enhanced", "custom_prompt", "shot_directed", "seed", "quality", "camera",
                  "picture", "new", "trim", "singer", "mood", "singer_angle_idx", "transition", "opened")


def _shot_files(part: dict[str, Any], idx: int) -> dict[str, str]:
    """A shot's files, by what each is."""
    out = {"clip": part.get("clip") or f"p{idx:03d}.mp4", "end_frame": part.get("end_frame") or f"p{idx:03d}-end.png",
           "thumb": part.get("thumb") or f"p{idx:03d}.jpg", "latent": part.get("latent") or f"p{idx:03d}-s1.pt",
           "play": f"p{idx:03d}-play.mp4", "still": f"p{idx:03d}-kf.png"}
    return out


def set_aside(d: Path, part: dict[str, Any], idx: int, batch: str) -> None:
    """Move a finished shot out of the way as an attempt.  `batch` names the attempts set aside together: shots that
    carry on from one another go back together."""
    n = part["tries"] = int(part.get("tries") or 0) + 1
    held = {}
    for what, name in _shot_files(part, idx).items():
        src = d / name
        if src.is_file():
            held[what] = f"p{idx:03d}-a{n}{src.suffix if what in ('clip', 'latent', 'thumb') else '-' + what + src.suffix}"
            if what == "still":
                shutil.copy2(src, d / held[what])      # the shot made next may open on the same still
            else:
                replace_file(src, d / held[what])
    part["attempts"] = [*(part.get("attempts") or []), {
        "n": n, "batch": batch, "made": time.time(), "files": held,
        "was": {k: part[k] for k in _ATTEMPT_WORDS if k in part}}]
    part["done"] = False
    while len(part["attempts"]) > KEEP_ATTEMPTS:
        for name in part["attempts"].pop(0)["files"].values():
            (d / name).unlink(missing_ok=True)


def bring_back(d: Path, part: dict[str, Any], idx: int, n: int, batch: str | None = None) -> bool:
    """Put attempt n back as the shot, taking it off the list.  With `batch`, the shot it replaces is set aside in its
    turn; without, that is let go."""
    hit = next((a for a in part.get("attempts") or [] if a["n"] == n), None)
    if not hit or not (d / (hit["files"].get("clip") or "?")).is_file():
        return False
    part["attempts"] = [a for a in part["attempts"] if a["n"] != n]
    if batch and part.get("done"):
        set_aside(d, part, idx, batch)
    names = _shot_files(part, idx)
    for what, name in names.items():
        held = hit["files"].get(what)
        if held and (d / held).is_file():
            replace_file(d / held, d / name)
        elif what != "still":
            (d / name).unlink(missing_ok=True)      # nothing of the shot it replaces is left behind
    for k in _ATTEMPT_WORDS:
        part.pop(k, None)
    part.update(hit["was"])
    part["done"] = True
    return True


def linked_after(plan: list[dict[str, Any]], idx: int) -> list[int]:
    """The shots that carry straight on from this one, which a new version of it would leave behind."""
    out = []
    for j in range(idx + 1, len(plan)):
        if plan[j].get("new", True):
            break
        out.append(j)
    return out


def shot_picture(take_id: str, name: str, idx: int) -> Path | None:
    """The picture a shot opens on, for the page to show before the shot is made; None where it has none of its own
    (it carries on from the shot before, or is made from its words)."""
    data = load_parts_plan(take_id, name)
    if not data or not 0 <= idx < len(data["parts"]):
        return None
    part = data["parts"][idx]
    return picture_of(take_id, data, part) if part.get("new", True) else None


def picture_of(take_id: str, plan: dict[str, Any], part: dict[str, Any]) -> Path | None:
    spec = part.get("picture")
    if spec == "none":
        return None
    d = parts_dir(take_id, plan.get("name") or "")
    if isinstance(spec, str) and spec.startswith("part:"):
        p = d / Path(spec[5:]).name
        return p if p.is_file() else None
    if part.get("singer"):
        return cast_picture(d, plan, part)
    kept = (plan.get("pictures") or {}).get(picture_key(part))
    if kept and (d / Path(kept).name).is_file():
        return d / Path(kept).name
    return None


def cast_picture(d: Path, plan: dict[str, Any], part: dict[str, Any]) -> Path | None:
    """The picture a shot given a singer of its own opens on: one of those drawn of them for this video."""
    names = (plan.get("singers") or {}).get(part.get("singer") or "") or []
    p = d / Path(names[int(part.get("singer_angle_idx") or 0) % len(names)]).name if names else None
    return p if p and p.is_file() else None


def picture_key(part: dict[str, Any]) -> str:
    """The name a plan keeps a shot's opening picture under."""
    spec = part.get("picture")
    if spec == "singer":
        return f"singer:{int(part.get('singer_angle_idx') or 0)}"
    return "cover" if spec in (None, "") else str(spec)


def quality_as_chosen(take_id: str, data: dict[str, Any], quality: str | None = None) -> None:
    """Scenes drawn and waiting are made in the quality asked for with them (Guided's is never a draft), else the one
    chosen now, not the one there was when they were planned."""
    if data.get("prepared") and not any(p.get("done") for p in data.get("parts") or []):
        chosen = quality or load_settings(take_id)["ltx_quality"]
        # the best quality is the high one with more pixels: its size is the video's, its shots are "standard"
        data["quality"] = "draft" if chosen == "draft" else "standard"
        data["size"] = list(ltx_sizes_for(data.get("format") or "landscape", "large" if chosen == "large" else "standard"))
        for p in data["parts"]:
            p["quality"] = data["quality"]


def parts_state(take_id: str, name: str) -> dict[str, Any] | None:
    """Public summary of saved LTX checkpointed parts for one render target (for live strip, resume and re-roll)."""
    data = load_parts_plan(take_id, name)
    if not data:
        return None
    quality_as_chosen(take_id, data, next((j.get("quality") for j in JOBS.values() if j["take_id"] == take_id
                                           and j["state"] in ("queued", "running")), None))
    d = parts_dir(take_id, name)
    cast = clean_settings(data.get("settings"))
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
            # where it is first seen in the joined video, to the frame: what overlaps the last shot is cut off
            "cut": round(float(p.get("audio_at") or 0.0) + max(int(p.get("overlap") or 0), int(p.get("trim") or 0)) / LTX_FPS
                         - float(data.get("start") or 0.0), 3) if idx else 0.0,
            "sound_at": p.get("audio_at", p.get("at", 0.0)),      # where in the song its own clip begins
            "frames": p.get("frames", 0),
            "camera": p.get("camera", "story"),
            "new": bool(p.get("new")),
            "sung": p.get("sung") or "",
            "prompt": p.get("prompt") or "",
            "text": p.get("shot_text") or "",
            # typed in another language, it is the English of it that is drawn
            "names_singer": bool(treatments.singers_named((data.get("english") or {}).get(p.get("shot_text") or "") or p.get("shot_text") or p.get("prompt") or "",
                                                          ("female", "male") if cast.get("ltx_singer_2") else ())),
            "custom": bool(p.get("custom_prompt")),
            "singer": p.get("singer") or "",
            "by": p.get("by") or "",
            "sings": (p.get("singer") or cast["ltx_singer"] or "cover") if p.get("camera") == "singer" else "",
            "mood": mood_told(p.get("prompt") or "") if p.get("camera") == "singer" else "",
            "done": is_done,
            "linked": linked_after(data["parts"], idx),
            "still": bool(p.get("new", True) and picture_of(take_id, {**data, "name": name}, p)),
            "attempts": [{"n": a["n"], "batch": a["batch"], "made": int(a.get("made") or 0), "camera": (a.get("was") or {}).get("camera"),
                          "with": sum(1 for q in data["parts"] for b in q.get("attempts") or []
                                      if b["batch"] == a["batch"])}
                         for a in p.get("attempts") or []],
            "quality": part_q,
            "has_clip": has_clip,
            "has_thumb": has_thumb,
            "has_latent": has_latent,
            "v": clip_path.stat().st_mtime_ns if has_clip else 0,
        })
    total = len(items)
    joined = is_joined(take_id, name, data)
    regrain = joined and bool(data.get("grained")) != load_settings(take_id)["ltx_grain"]
    joined = joined and not regrain
    prepared = bool(data.get("prepared"))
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
        "complete": total > 0 and done_count == total and joined,
        "resumable": total > 0 and not (done_count == total and joined),
        # shots were changed since the video was put together, or its grain was
        "behind": total > 0 and done_count == total and (regrain or is_behind(take_id, name, data)),
        # planned, its scenes drawn, waiting to be looked over before any of it is made
        "prepared": prepared and done_count == 0,
        "notices": data.get("notices") or [],
        "can_upgrade": can_upgrade,
        "left": estimate_ltx([p for p, it in zip(data["parts"], items) if not it["done"]],
                             "large" if plan_q == "standard" and is_large(data) else plan_q),
        # before any of it is made the quality can still be changed
        "left_at": {q: estimate_ltx(data["parts"], q) for q in LTX_QUALITIES} if prepared and done_count == 0 else None,
        "upgrade_left": estimate_ltx([p for p, it in zip(data["parts"], items) if it["quality"] != "standard"], "upgrade")
        if can_upgrade else None,
        "upgrading": upgrading,
        "has_latents": total > 0 and latents_ready == total,
        "vocal_isolated": bool(data.get("vocal_isolated")),
        "beat_locked": bool(data.get("beat_locked")),
        "quality": plan_q,
        "transition": data.get("transition") or "cut",
        "sync_source": data.get("sync_source") or "none",
        # whose pictures the two singers' shots can be made from, where they can be seen together
        "pair": [cast["ltx_singer"] or "cover", cast["ltx_singer_2"]] if can_pair(take_id, cast) else None,
        "updated": data.get("updated") or 0,
        **out_of_date(data, load_settings(take_id)),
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


def is_large(data: dict[str, Any]) -> bool:
    """Whether a video is made at the best quality's size."""
    return tuple(data.get("size") or ()) == LTX_SIZES_LARGE.get(data.get("format") or "")


def shot_seconds_known(quality: str) -> float | None:
    """How long this computer takes to make ten seconds of video at this quality ("draft", "standard", "large" or
    "upgrade"), from the shots made so far; None before the first.  Until one has been made in the best quality, from
    the high-quality ones by how many more pixels it has."""
    def kept(key: str) -> float:
        try:
            return float(get_setting(f"avg_video_{key}_seconds") or 0)
        except (TypeError, ValueError):
            return 0.0

    if quality == "large":
        (w, h), (w0, h0) = LTX_SIZES_LARGE["landscape"], LTX_SIZES["landscape"]
        return kept("standard_large") or kept("standard") * (w * h) / (w0 * h0) or None
    return kept(quality) or None


def estimate_ltx(plan: list[dict[str, Any]], quality: str = "standard") -> dict[str, Any]:
    """How many shots, and about how long they take here, learnt from the shots made before; no time until one has
    been."""
    known = shot_seconds_known("draft" if quality in ("draft", "fast") else quality)
    out: dict[str, Any] = {"parts": len(plan)}
    if known and plan:
        whole = sum(int(p.get("frames") or 0) for p in plan) / LTX_FPS / 10 * known
        out.update(seconds_low=round(whole * 0.85), seconds_high=round(whole * 1.25))
    return out


def forget_take(take_id: str) -> None:
    """A take deleted for good takes its animations with it."""
    shutil.rmtree(folder(take_id), ignore_errors=True)


# ------------------------------------------------------------------------------------------------ jobs

def new_job(take_id: str, *, preview: bool, fmt: str, length: str, clip_seconds: float, start: float | None,
            settings: dict, resume: bool = False, shot_seconds: float | None = None, upgrade_name: str | None = None, **more: Any) -> dict[str, Any]:
    """A job for the GPU lane.  `more`: `prepare` (plan a video and draw its scenes, but make none of it), `quick`
    (write the story first), `edit` (changes to shots of a saved plan), and `work`, for a job that is not a video:
    what to run, given the job."""
    now = time.time()
    for jid, old in list(JOBS.items()):
        if old.get("finished") and now - old["finished"] > JOB_KEEP:
            JOBS.pop(jid, None)
    job = {"id": uuid.uuid4().hex[:12], "take_id": take_id, "preview": preview, "format": fmt, "length": length,
           "clip_seconds": clip_seconds, "shot_seconds": shot_seconds, "start": start, "settings": settings,
           "resume": bool(resume), "upgrade_name": upgrade_name, "state": "queued", "progress": 0.0,
           "error": None, "created": now, "finished": None, "result": None, **more}
    JOBS[job["id"]] = job
    return job


def job_for(take_id: str) -> dict[str, Any] | None:
    """The take's job that is running, else its newest waiting one, else its newest finished one."""
    mine = [j for j in JOBS.values() if j["take_id"] == take_id]
    if not mine:
        return None
    live = [j for j in mine if j["state"] in ("queued", "running")]
    pick = max(live or mine, key=lambda j: (j["state"] == "running", j["created"]))
    return public_job(pick)


# What a job is making while it says one of these, in Guided's own steps (a look is only picked, never made).
_MAKING = (("singer", ("Drawing the singer", "Writing the description")),
           ("story", ("Writing the story", "Choosing the cuts")),
           ("scenes", ("Writing the scenes", "Drawing scene", "Drawing the scenes", "Drawing the picture")),
           ("video", ("Polishing", "Making", "Finishing", "Putting it together")))


def making(job: dict[str, Any]) -> str:
    """What the job is making now: "singer", "story", "scenes" or "video".  Where its stage does not say (starting,
    finding the beats), what it was asked for does."""
    for said in (job.get("stage"), job.get("task")):
        for step, starts in _MAKING:
            if str(said or "").lower().startswith(tuple(s.lower() for s in starts)):
                return step
    if job.get("stop_at") == "story":
        return "singer" if (job.get("quick") or {}).get("describe") else "story"
    return "scenes" if job.get("prepare") else "video"


def public_job(job: dict[str, Any]) -> dict[str, Any]:
    return {k: v for k, v in job.items() if k not in ("settings", "work", "quick", "span", "spans", "notices")}


def busy(take_id: str) -> bool:
    return any(j["take_id"] == take_id and j["state"] in ("queued", "running") for j in JOBS.values())


def fail(job_id: str, message: str) -> None:
    job = JOBS.get(job_id)
    if job:
        job.update(state="failed", error=message, finished=time.time())

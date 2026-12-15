"""Vocal harmony: harmony voices made from a take's own vocal, on the sections asked for.

YuE2 sings one line, so a harmony cannot come out of the render.  It is made afterwards: the take's vocal is separated,
a copy of it is retuned note by note to a harmony part, and the copy is mixed under the take.  It is the same voice,
so it blends.  The steps:

* the sung pitch is tracked (YIN, every 10 ms), and the song's key is the score's, checked against what is sung;
* each note of the lead is moved by an interval counted in the key's own scale (a third above is three or four
  semitones, as the key has it), decided on a smoothed pitch and held over a note, then applied to the pitch as
  sung, so the lead's vibrato and slides carry into the harmony;
* the copy is retuned by Signalsmith Stretch (streaming per-frame pitch and formant shifting when the compiled
  wrapper is present, else python-stretch or TD-PSOLA), with smooth portamento glides and subtle pitch wander so
  transitions sound sung rather than stepped;
* only the sung phrases of the chosen sections keep a harmony, and only where the lead holds a pitch: consonants
  and breaths stay single;
* each voice is set slightly apart from the lead (a few milliseconds late, a few cents off), at the level and the
  place left to right the user chose, and the harmonies get a little room, so they sit back as another part rather
  than a copy.

numpy, with one small compiled library for the shifter (app/native/signalsmith_stream.cpp, built into every install);
without it, python-stretch, then the PSOLA shifter.  Audio is read and written by ffmpeg.
"""
from __future__ import annotations

import collections
import ctypes
import hashlib
import logging
import math
import os
import re
import subprocess
import threading
import time
import warnings
from pathlib import Path

import numpy as np

try:            # Signalsmith Stretch (MIT): the offline Python binding (fallback when the streaming wrapper is absent).
    import python_stretch as _stretch
except ImportError:          # pragma: no cover - installed everywhere the app runs
    _stretch = None


_stream_from = ""             # where the streaming shifter was loaded from, or why it was not, for the log


def _load_stream():
    """Load the compiled streaming Signalsmith Stretch wrapper (libsignalsmith_stream), or None if absent."""
    global _stream_from
    here = Path(__file__).resolve().parent / "native"
    candidates = [
        os.environ.get("SIGNALSMITH_STREAM_LIB"),
        "/usr/local/lib/libsignalsmith_stream.so",
        str(here / "libsignalsmith_stream.so"),
        str(here / "libsignalsmith_stream.dylib"),
        str(here / "signalsmith_stream.dll"),
    ]
    for path in candidates:
        if not path or not Path(path).is_file():
            continue
        try:
            lib = ctypes.CDLL(path)
            lib.signalsmith_shift_curve.argtypes = [
                ctypes.POINTER(ctypes.c_float), ctypes.c_int, ctypes.c_int,
                ctypes.POINTER(ctypes.c_float), ctypes.POINTER(ctypes.c_float),
                ctypes.c_int, ctypes.c_int,
                ctypes.c_float, ctypes.c_int, ctypes.c_float, ctypes.c_long,
                ctypes.POINTER(ctypes.c_float),
            ]
            lib.signalsmith_shift_curve.restype = ctypes.c_int
            _stream_from = path
            return lib
        except (OSError, AttributeError) as exc:
            _stream_from = f"{path} would not load: {exc}"
            continue
    return None


_stream = _load_stream()


def log_shifter() -> None:
    """Say in the log, once at start, which shifter vocal harmony uses: the streaming one, or a fallback (a warning)."""
    if _stream is not None:
        log.info("Vocal harmony: the streaming Signalsmith shifter (%s)", _stream_from)
    elif _stretch is not None:
        log.warning("Vocal harmony: the streaming shifter is missing (%s), so harmonies use python-stretch and step "
                    "between intervals rather than gliding", _stream_from or "no library found")
    else:
        log.warning("Vocal harmony: neither Signalsmith shifter is installed (%s), so harmonies use the older PSOLA "
                    "shifter, which sounds rougher", _stream_from or "no library found")

from . import score, transpose, writtenharmony

log = logging.getLogger("yue2.vocalharmony")

# The harmony voices a section can have: an interval counted in the key's scale (degrees), whole octaves on top, a
# formant move (a voice above a little brighter, one below a little darker), and where it starts in the mix: a level
# (dB) and a place left to right (-100 to 100).  The user can move both; these place the usual pairs apart (the
# voices above leaning one way, those below the other) and keep a lower or a thicker voice a little quieter.  The
# levels start well under the lead (8 dB for a third above): a retuned copy's flaws show more the louder it is.
VOICES: dict[str, dict] = {
    "third_above": {"steps": 2, "octaves": 0, "formant": 1.04, "level_db": -8.0, "pan": -40},
    "third_below": {"steps": -2, "octaves": 0, "formant": 0.97, "level_db": -9.0, "pan": 40, "low": True},
    "sixth_below": {"steps": 2, "octaves": -1, "formant": 0.95, "level_db": -9.0, "pan": 40, "low": True, "keep_tone": "low"},
    "fifth_above": {"steps": 4, "octaves": 0, "formant": 1.04, "level_db": -10.0, "pan": 25, "keep_tone": True},
    "octave_below": {"steps": 0, "octaves": -1, "formant": 0.94, "level_db": -10.0, "pan": 0, "low": True, "keep_tone": "low"},
    "double": {"steps": 0, "octaves": 0, "formant": 0.99, "level_db": -3.0, "pan": 20},
}
DOUBLE = "double"
# Extra gain (dB) given to the double as it spreads away from the lead (0 at Spread 0%, +3 dB at Spread 100%): at the
# default -3 dB level, centre ADT sits neatly under the lead while Spread 100% puts lead and double at equal power left
# and right, and moving the Double slider up to 0 dB still gives +3 dB on the delayed side to counter the Haas pull.
DOUBLE_SPREAD_DB = 3.0
# The double is not retuned: it is the lead itself, set back by a delay that drifts as a tape copy's did (ADT), which
# moves it in time and, as the delay grows and shrinks, a few cents in pitch, so it is heard as a second voice rather
# than fusing with the lead.  ADT_MS around its middle by up to ADT_DEPTH_MS: two slow sways, a slow random wander
# and a quicker one (ADT_FLUTTER of the whole), from ADT_SEED, so the same take always drifts the same way.
ADT_MS, ADT_DEPTH_MS, ADT_FLUTTER, ADT_SEED = 30.0, 10.0, 0.5, 3
# How far apart the lead and its double are in a section ("spread", 0-100%): from both in the middle to the lead hard
# left and the double hard right, as double-tracked records often have them.  Each moves over SPREAD_GLIDE seconds
# at the edges of the section.
SPREAD_GLIDE = 0.5
# How many voices one section may have: a setting (harmony.max_voices), 3 unless changed, 1 to every voice there is.
# Each is a retuned copy of the same lead, so a big stack blurs together and is turned down further to avoid clipping.
DEFAULT_VOICES = 3
LEVEL_MIN, LEVEL_MAX = -18.0, 0.0
# The lead itself, turned up or down in the harmony take (`lead_db`), its harmonies with it: the separated lead taken
# out of the take in part, or added again.  A few dB either way; far down, what the separation missed is heard.
LEAD_MIN, LEAD_MAX = -6.0, 3.0
PAN_MIN, PAN_MAX = -100, 100
# How each voice of a stack is set apart in time and tune from the lead, by its place in the stack: a delay (ms) and
# a detune (cents), so two voices never land together.
_OFFSETS = [(18, 6), (28, -7), (36, 4), (44, -5), (24, -3), (52, 8)]
SPREAD = {size: _OFFSETS[:size] for size in range(1, len(_OFFSETS) + 1)}
# None by default: the harmonies are dry, like the lead YuE2 sings, and a room is the mastering rack's or the DAW's.
# 0.1 is as loud, in the band the room keeps, as the old unfiltered one at 0.22.
ROOM_SECONDS, ROOM_WET = 1.4, 0.0
# The room's reflections start this late after the voice, and hold only this band: a room, not a wash of hiss.
ROOM_PREDELAY = 0.02
ROOM_BAND = (250.0, 4500.0)
# Each harmony voice is cleared of sub-bass mud: higher voices below VOICE_LOW_CUT, lower voices (thirds/sixths/octaves
# below) only below VOICE_LOW_CUT_LOW so their fundamental frequency (~100-180 Hz) stays intact.  Upward wide voices
# whose tone is kept are also gently shelved at the top.
VOICE_LOW_CUT = 180.0
VOICE_LOW_CUT_LOW = 80.0
VOICE_SHELF_HZ, VOICE_SHELF_DB = 6500.0, -3.0
# Signalsmith Stretch tonality limit (Hz): shifts vocal harmonics cleanly while keeping high-frequency air and
# unvoiced consonants crisp instead of pitch-shifting noise up to Nyquist.
SHIFT_TONALITY_HZ = 7000.0
HOP = 0.01                      # pitch frames, seconds
FMIN, FMAX = 80.0, 1000.0       # the sung range the tracker looks in
PHRASE_GAP = 0.25               # a breath shorter than this does not end a phrase
FADE = 0.04                     # in and out of a harmony, seconds
SECTION_MARK = re.compile(r"^%[ \t]*([A-Za-z][\w -]*?)[ \t]*$", re.M)   # as the page reads them (scoreSectionSpans)
MAJOR = (0, 2, 4, 5, 7, 9, 11)


class HarmonyError(RuntimeError):
    pass


# ----------------------------------------------------------------- the request
def _voices_of(voices, limit: int = DEFAULT_VOICES) -> list[str]:
    chosen = []
    for name in voices or []:
        if name not in VOICES:
            raise ValueError(f"there is no harmony voice called {name}")
        if name not in chosen:
            chosen.append(name)
    if len(chosen) > limit:
        raise ValueError(f"a section can have up to {limit} harmony voices")
    return chosen


# The notes written in the piano roll's Harmony lane (writtenharmony) are one more voice in the mix: its level and place
# are those of the first written line; a second is set as far the other way, a third in the middle.
WRITTEN = "written"
WRITTEN_MIX = {"level_db": -8.0, "pan": -30}
MIXED = {**{name: spec for name, spec in VOICES.items()}, WRITTEN: WRITTEN_MIX}


def _mix_of(raw: dict, used: list[str]) -> dict:
    """A level and a place for every voice used: its own where none was given."""
    asked = raw.get("voices") or {}
    if not isinstance(asked, dict):
        raise ValueError("the voices' levels and places are given by voice")
    for name in asked:
        if name not in MIXED:
            raise ValueError(f"there is no harmony voice called {name}")
    mix = {}
    for name in sorted(used, key=list(MIXED).index):
        given = asked.get(name) or {}
        try:
            level = float(given.get("level_db", MIXED[name]["level_db"]))
            where = float(given.get("pan", MIXED[name]["pan"]))
        except (TypeError, ValueError, AttributeError):
            raise ValueError("a voice's level and place must be numbers") from None
        if not LEVEL_MIN <= level <= LEVEL_MAX:
            raise ValueError(f"a harmony voice's level must be between {LEVEL_MIN:g} and {LEVEL_MAX:g} dB")
        if not PAN_MIN <= where <= PAN_MAX:
            raise ValueError(f"a harmony voice's place must be between {PAN_MIN} (left) and {PAN_MAX} (right)")
        mix[name] = {"level_db": round(level, 1), "pan": int(round(where))}
    return mix


# Who sings the harmony on a take sung in a recorded voice: the voice the take is sung in (the default), or YuE2's
# own, from the render before it was sung again (a different singer behind the lead).
SUNG_BY = ("take", "yue2")


def _sung_by(raw: dict) -> dict:
    sung_by = raw.get("sung_by") or "take"
    if sung_by not in SUNG_BY:
        raise ValueError("a harmony is sung in the take's voice or in YuE2's own")
    return {"sung_by": sung_by} if sung_by != "take" else {}


def clean_request(raw: dict | None, sections: int, limit: int = DEFAULT_VOICES, written: bool = False,
                  allow_empty: bool = False) -> dict:
    """The sections and voices asked for, checked: {"sections": {index: [voice, ...]}, "voices": {voice: {"level_db":
    float, "pan": int}}}, with a level and a place for every voice used (its default where none was given), and
    "sung_by": "yue2" when asked.  Indexes are the score's sections in order (-1, the whole song, for a score without
    any).  With `written` (the score's Harmony lane has notes) or `allow_empty` (for dry section auditions), no section
    need be chosen, and the mix has a level and place for the written notes too.  Raises ValueError."""
    raw = raw or {}
    picked: dict[int, list[str]] = {}
    for key, voices in (raw.get("sections") or {}).items():
        try:
            index = int(key)
        except (TypeError, ValueError):
            raise ValueError("a section is named by its number") from None
        if not (index == -1 and sections == 0) and not 0 <= index < sections:
            raise ValueError("there is no such section in this take's score")
        chosen = _voices_of(voices, limit)
        if chosen:
            picked[index] = chosen
    if not picked and not written and not allow_empty:
        raise ValueError("choose a harmony voice for at least one section")
    used = sorted({name for voices in picked.values() for name in voices} | ({WRITTEN} if written else set()),
                  key=list(MIXED).index)
    out = {"sections": {str(k): v for k, v in sorted(picked.items())}, "voices": _mix_of(raw, used), **_sung_by(raw)}
    words = _words_of(raw.get("words"), picked)
    if words:
        out["words"] = words
    return {**out, **_spread_of(raw, {str(k): v for k, v in picked.items()}), **_lead_of(raw)}


def _lead_of(raw: dict) -> dict:
    """The lead's level in the harmony take, in dB, and its place, -100 (left) to 100 (right): {"lead_db": ...,
    "lead_pan": ...}, each left out where the lead is left as it is.  Raises ValueError."""
    try:
        where = float(raw.get("lead_pan") or 0.0)
    except (TypeError, ValueError):
        where = math.nan
    if not PAN_MIN <= where <= PAN_MAX:
        raise ValueError(f"the lead's place must be between {PAN_MIN} (left) and {PAN_MAX} (right)")
    placed = {"lead_pan": int(round(where))} if round(where) else {}
    try:
        level = float(raw.get("lead_db") or 0.0)
    except (TypeError, ValueError):
        level = math.nan
    if not LEAD_MIN <= level <= LEAD_MAX:
        raise ValueError(f"the lead's level must be between {LEAD_MIN:g} and {LEAD_MAX:g} dB")
    return {**({"lead_db": round(level, 1)} if level else {}), **placed}


def _spread_of(raw: dict, picked: dict[str, list[str]]) -> dict:
    """How far apart the lead and its double are in each section that has the double (by the keys `picked` has them
    under), in %: {"spread": {key: 0-100}}, those at 0 (both in the middle) left out.  ("split", a list of sections
    with them all the way apart, as the branch's first takes asked for it, is read as 100.)  Raises ValueError."""
    asked = raw.get("spread") if isinstance(raw.get("spread"), dict) else {}
    asked = {**{str(k): 100 for k in raw.get("split") or [] if isinstance(raw.get("split"), list)},
             **{str(k): v for k, v in asked.items()}}
    out = {}
    for key, value in asked.items():
        if key not in picked or DOUBLE not in picked[key]:
            continue
        try:
            value = float(value)
        except (TypeError, ValueError):
            value = math.nan
        if not 0 <= value <= 100:
            raise ValueError("the lead and its double are spread from 0 to 100%")
        if value:
            out[key] = int(round(value))
    return {"spread": out} if out else {}


MOST_WORD_RUNS = 400


def _words_of(raw, picked: dict[int, list[str]]) -> dict:
    """The words each voice sings in a section, where it does not sing all of them (#91): {section: {voice: [[start,
    end], ...]}}, each run of chosen words as the seconds of the take it is sung over; an empty list, none of them.
    Raises ValueError."""
    if not raw:
        return {}
    if not isinstance(raw, dict):
        raise ValueError("the words are given by section")
    out: dict[str, dict[str, list[list[int]]]] = {}
    runs = 0
    for key, by_voice in raw.items():
        try:
            index = int(key)
        except (TypeError, ValueError):
            raise ValueError("a section is named by its number") from None
        if index not in picked or not isinstance(by_voice, dict):
            continue                           # words for a section or voice no longer chosen are let go
        for name, ranges in by_voice.items():
            if name not in picked[index] or not isinstance(ranges, list):
                continue
            kept = []
            for item in ranges:
                if (not isinstance(item, (list, tuple)) or len(item) != 2
                        or not all(isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)
                                   for v in item)
                        or not 0 <= item[0] < item[1]):
                    raise ValueError("each run of words is the seconds it starts and ends at")
                kept.append([round(float(item[0]), 3), round(float(item[1]), 3)])
            runs += len(kept)
            if runs > MOST_WORD_RUNS:
                raise ValueError("too many runs of words")
            out.setdefault(str(index), {})[name] = sorted(kept)
    return out


KIND = re.compile(r"^[a-z][a-z -]{0,39}$")
# A section of the words by its kind and its place among those of that kind: "chorus 2" is the words' second chorus.
PART = re.compile(r"^([a-z][a-z -]{0,39}?) ([1-9]\d?)$")


def kind_of(name: str) -> str:
    """A section's kind, as a score or the words name it: "Chorus 2" and "chorus" are both "chorus"."""
    return re.sub(r"[\s\d]+$", "", (name or "").strip().lower())


def numbered(names: list[str]) -> list[str]:
    """Each section named by its kind and its place among those of that kind: verse, chorus, verse, chorus are
    "verse 1", "chorus 1", "verse 2", "chorus 2"."""
    seen: dict[str, int] = {}
    out = []
    for name in names:
        kind = kind_of(name)
        seen[kind] = seen.get(kind, 0) + 1
        out.append(f"{kind} {seen[kind]}")
    return out


def clean_pending(raw: dict | None, abc: str | None, limit: int = DEFAULT_VOICES) -> dict | None:
    """Harmony asked for before a take has its audio, to be added when it is rendered: by section of the score where
    there is one ({"sections": ...}, as clean_request), or by section of the words where the plan is still to be
    written ({"parts": {"chorus 2": [voice, ...]}}: the plan's second chorus, once the plan names it).  A request by
    kind ({"kinds": {"chorus": [...]}}, every chorus), as takes were asked for before, is still taken.  None for none.
    Raises ValueError."""
    raw = raw or {}
    if raw.get("parts"):
        parts: dict[str, list[str]] = {}
        for name, voices in raw["parts"].items():
            found = PART.match(re.sub(r"\s+", " ", str(name).strip().lower()))
            if not found or not KIND.match(kind_of(found.group(1))):
                raise ValueError("a section of the words is named by its kind and number, such as chorus 2")
            chosen = _voices_of(voices, limit)
            if chosen:
                parts[f"{kind_of(found.group(1))} {int(found.group(2))}"] = chosen
        if not parts:
            return None
        used = sorted({name for voices in parts.values() for name in voices}, key=list(VOICES).index)
        return {"parts": parts, "voices": _mix_of(raw, used), **_sung_by(raw), **_spread_of(raw, parts), **_lead_of(raw)}
    if raw.get("kinds"):
        kinds: dict[str, list[str]] = {}
        for name, voices in raw["kinds"].items():
            kind = kind_of(str(name))
            if not KIND.match(kind):
                raise ValueError("a kind of section is named by a word, such as chorus")
            chosen = _voices_of(voices, limit)
            if chosen:
                kinds[kind] = chosen
        if not kinds:
            return None
        used = sorted({name for voices in kinds.values() for name in voices}, key=list(VOICES).index)
        return {"kinds": kinds, "voices": _mix_of(raw, used), **_sung_by(raw), **_spread_of(raw, kinds), **_lead_of(raw)}
    written = writtenharmony.has_written(abc)
    if not any((raw.get("sections") or {}).values()) and not written:
        return None
    return clean_request(raw, len(section_spans(abc)), limit, written)


def resolve(request: dict, abc: str | None) -> tuple[dict | None, list[str]]:
    """A request by section of the words (or by kind) made into one by section of this score: the plan's second
    chorus gets what the words' second chorus was given (every chorus, what "chorus" was).  (The request by section,
    or None when the score has none of the sections asked for; those it has none of.)  A request by section comes
    back as it is."""
    wanted = request.get("parts") or request.get("kinds")
    if not wanted:
        return request, []
    written = writtenharmony.has_written(abc)
    spans = section_spans(abc)
    names = [name for name, _, _ in spans]
    keys = numbered(names) if request.get("parts") else [kind_of(name) for name in names]
    sections: dict[str, list[str]] = {}
    spread: dict[str, int] = {}
    found = set()
    for index, key in enumerate(keys):
        voices = wanted.get(key)
        if voices:
            sections[str(index)] = list(voices)
            found.add(key)
            if (request.get("spread") or {}).get(key):
                spread[str(index)] = request["spread"][key]
    missing = [key for key in wanted if key not in found]
    if not sections and not written:
        return None, missing
    used = {name for voices in sections.values() for name in voices} | ({WRITTEN} if written else set())
    mix = {name: value for name, value in (request.get("voices") or {}).items() if name in used}
    return {"sections": sections, "voices": mix, **({"sung_by": request["sung_by"]} if request.get("sung_by") else {}),
            **({"spread": spread} if spread else {}),
            **{key: request[key] for key in ("lead_db", "lead_pan") if request.get(key)}}, missing


def section_spans(abc: str | None) -> list[tuple[str, float, float]]:
    """(name, start, end) in seconds of the score for each of its marked sections, in order."""
    text = abc or ""
    marks = list(SECTION_MARK.finditer(text))
    if not marks:
        return []
    whole = score.estimate(text)
    total = whole["seconds"] if whole else 0.0
    starts = []
    for index, mark in enumerate(marks):
        if index == 0:
            starts.append(0.0)
            continue
        before = score.estimate(text[:mark.start()])
        starts.append(before["seconds"] if before else starts[-1])
    ends = starts[1:] + [max(total, starts[-1])]
    return [(m.group(1).strip().lower(), s, e) for m, s, e in zip(marks, starts, ends)]


def section_lead(abc: str | None) -> float:
    """How far a render's sections run ahead of the score's clock: a beat and a half, between 0.3 and 0.9 s (as the
    page has it, sectionLead)."""
    found = re.search(r"^Q:\s*(?:\d+/\d+\s*=\s*)?(\d+(?:\.\d+)?)", abc or "", re.M)
    tempo = float(found.group(1)) if found else 120.0
    beat = 60.0 / tempo if tempo > 0 else 0.5
    return min(0.9, max(0.3, beat * 1.5))


def section_windows(abc: str | None, duration: float) -> list[tuple[int, float, float]]:
    """Each of the score's sections as (index, start, end) in seconds of the take, the first from the start and the last
    to the end (as wanted_spans places them)."""
    spans = section_spans(abc)
    lead = section_lead(abc)
    return [(i, 0.0 if i == 0 else max(0.0, start - lead), end - lead if i < len(spans) - 1 else duration + 1.0)
            for i, (_, start, end) in enumerate(spans)]


# A section sung for less than this, seconds, has nothing to harmonise: a breath or the edge of the next section.
SUNG_LEAST = 3.0


def sung_phrases(vocal: Path, rate: int) -> list[list[float]]:
    """Where a separated vocal sings, [[start, end], ...] in seconds (phrases of its followed pitch, kept as
    pitch_track keeps it)."""
    voc = read_audio_kept(vocal, rate)
    times, tracked = pitch_track(voc.mean(axis=1), rate, vocal)
    f0, _, _, _ = clean_pitch(tracked)
    return [[round(float(a), 2), round(float(b), 2)] for a, b in phrases(times, f0)]


def unsung_sections(windows: list[tuple[int, float, float]], sung: list[list[float]]) -> list[int]:
    """The sections (of section_windows) sung for less than SUNG_LEAST."""
    return [index for index, start, end in windows
            if sum(max(0.0, min(end, b) - max(start, a)) for a, b in sung) < SUNG_LEAST]


def _snapped(changes: np.ndarray, start: float, end: float) -> tuple[float, float]:
    """A run of chosen words' edges moved to where the sung pitch changes, when that is close."""
    def snap(value: float) -> float:
        if len(changes):
            near = float(changes[np.argmin(np.abs(changes - value))])
            if abs(near - value) <= writtenharmony.SNAP:
                return near
        return value
    at, to = snap(start), snap(end)
    return at, max(at, to)


def wanted_spans(abc: str | None, sections: dict[str, list[str]], duration: float,
                 windows: list[tuple[int, float, float]] | None = None) -> list[tuple[float, float, list[str]]]:
    """Where in the audio each chosen section is, with its voices: pre-snapped `windows` when given
    (aligned to where the lyrics' sections are actually sung), else the score's times moved by the lead."""
    by_index = {int(idx): (float(s), float(e)) for idx, s, e in windows} if windows is not None else None
    spans = None if by_index is not None else section_spans(abc)
    lead = 0.0 if by_index is not None else section_lead(abc)
    out = []
    for key, voices in sections.items():
        index = int(key)
        if index == -1:
            out.append((0.0, duration + 1.0, voices))
        elif by_index is not None:
            if index in by_index:
                start, end = by_index[index]
                if index == len(windows) - 1:
                    end = max(end, duration + 1.0)
                out.append((start, end, voices))
        elif 0 <= index < len(spans):
            _, start, end = spans[index]
            out.append((0.0 if index == 0 else max(0.0, start - lead), end - lead if index < len(spans) - 1 else duration + 1.0, voices))
    return out


# ------------------------------------------------------------------- audio io
# A voice as auditioned, before its level and pan, kept for the next audition (Sung._sound): a few sections' worth.
SHIFTED_KEPT = 16
_SHIFTED: "collections.OrderedDict[tuple, np.ndarray]" = collections.OrderedDict()
# The last takes auditioned, decoded, so the next audition does not read them again.
DECODED_KEPT = 4
_DECODED: "collections.OrderedDict[tuple, np.ndarray]" = collections.OrderedDict()
_KEPT_LOCK = threading.Lock()     # auditions run in threads of their own


def _file_key(path: Path) -> tuple | None:
    try:
        st = Path(path).stat()
    except OSError:
        return None
    return (str(path), st.st_size, st.st_mtime_ns)


def read_audio_kept(path: Path, rate: int) -> np.ndarray:
    """read_audio, remembered for the last few files (auditions read the same take again and again).  The array is
    shared: copy it before changing it."""
    key = _file_key(path)
    key = key and (*key, rate)
    if key:
        with _KEPT_LOCK:
            data = _DECODED.get(key)
            if data is not None:
                _DECODED.move_to_end(key)
                return data
    data = read_audio(path, rate)
    if key:
        _remember(_DECODED, key, data, DECODED_KEPT)
    return data


def _remember(store: collections.OrderedDict, key: tuple, value: np.ndarray, most: int) -> None:
    with _KEPT_LOCK:
        store[key] = value
        while len(store) > most:
            store.popitem(last=False)


def read_audio(path: Path, rate: int, channels: int = 2) -> np.ndarray:
    """A file as float32 samples (n, channels) at `rate`, through ffmpeg."""
    cmd = ["ffmpeg", "-v", "error", "-i", str(path), "-f", "f32le", "-acodec", "pcm_f32le",
           "-ac", str(channels), "-ar", str(rate), "-"]
    done = subprocess.run(cmd, capture_output=True, timeout=600)
    if done.returncode != 0:
        raise HarmonyError("could not read " + path.name + ": " + done.stderr.decode("utf-8", "replace")[-300:])
    return np.frombuffer(done.stdout, dtype=np.float32).reshape(-1, channels).copy()


def write_audio(path: Path, data: np.ndarray, rate: int, bits: int = 16, compression: int | None = None) -> None:
    """Stereo float32 samples to a FLAC file, at 16 bits or 24."""
    fmt = ["-sample_fmt", "s16"] if bits <= 16 else ["-sample_fmt", "s32", "-bits_per_raw_sample", "24"]
    comp = ["-compression_level", str(int(compression))] if compression is not None else []
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(rate), "-ac", str(data.shape[1]), "-i", "-",
           "-c:a", "flac", *comp, *fmt, str(path)]
    done = subprocess.run(cmd, input=np.ascontiguousarray(data, dtype=np.float32).tobytes(), capture_output=True, timeout=600)
    if done.returncode != 0:
        raise HarmonyError("could not write " + path.name + ": " + done.stderr.decode("utf-8", "replace")[-300:])


# --------------------------------------------------------------- pitch tracking
def track_pitch(x: np.ndarray, rate: int, threshold: float = 0.15, quiet_db: float = -45.0) -> tuple[np.ndarray, np.ndarray]:
    """YIN: (frame times in seconds, f0 in Hz, 0 where no pitch is held), a frame every HOP seconds."""
    hop = max(1, int(round(rate * HOP)))
    tau_min, tau_max = int(rate / FMAX), int(math.ceil(rate / FMIN))
    width = max(tau_max, int(0.025 * rate))
    span = width + tau_max
    frames = 1 + len(x) // hop
    padded = np.concatenate([np.zeros(width // 2, np.float32), x.astype(np.float32), np.zeros(span + hop, np.float32)])
    nfft = 1 << int(math.ceil(math.log2(span + width)))
    f0 = np.zeros(frames, np.float64)
    power = np.zeros(frames, np.float64)
    taus = np.arange(1, tau_max + 1)
    for c0 in range(0, frames, 512):
        c1 = min(frames, c0 + 512)
        idx = (np.arange(c0, c1) * hop)[:, None] + np.arange(span)[None, :]
        block = padded[idx].astype(np.float64)
        head = block[:, :width]
        corr = np.fft.irfft(np.conj(np.fft.rfft(head, nfft)) * np.fft.rfft(block, nfft), nfft)[:, :tau_max + 1]
        cs = np.concatenate([np.zeros((len(block), 1)), np.cumsum(block ** 2, axis=1)], axis=1)
        e0 = cs[:, width]
        etau = cs[:, width:width + tau_max + 1] - cs[:, :tau_max + 1]
        diff = np.maximum(e0[:, None] + etau - 2.0 * corr, 0.0)
        cum = np.cumsum(diff[:, 1:], axis=1)
        cmnd = diff[:, 1:] * taus / np.maximum(cum, 1e-12)            # index i is tau i + 1
        seg = cmnd[:, tau_min - 1:tau_max - 1]
        power[c0:c1] = e0 / width
        below = seg < threshold
        found = below.any(axis=1)
        first = np.argmax(below, axis=1)
        for row in np.nonzero(found)[0]:
            j = first[row]
            line = seg[row]
            while j + 1 < len(line) and line[j + 1] < line[j]:
                j += 1
            delta = 0.0
            if 0 < j < len(line) - 1:
                a, b, c = line[j - 1], line[j], line[j + 1]
                bend = a - 2 * b + c
                if bend > 0:
                    delta = 0.5 * (a - c) / bend
            f0[c0 + row] = rate / (tau_min + j + delta)
    loud = power > 0
    if loud.any():
        floor = power.max() * 10 ** (quiet_db / 10)
        f0[power < floor] = 0.0
    times = np.arange(frames) * hop / rate
    return times, f0


def _sliding(values: np.ndarray, size: int) -> np.ndarray:
    pad = size // 2
    return np.lib.stride_tricks.sliding_window_view(np.pad(values, (pad, size - 1 - pad), mode="edge"), size)


def smooth_midi(f0: np.ndarray, size: int = 9) -> np.ndarray:
    """The sung pitch in MIDI numbers, median-smoothed over `size` frames (NaN where nothing is sung)."""
    midi = np.full(len(f0), np.nan)
    voiced = f0 > 0
    midi[voiced] = 69 + 12 * np.log2(f0[voiced] / 440.0)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        return np.nanmedian(_sliding(midi, size), axis=1)


# A pitch frame this far off the line sung around it (the median of a quarter of a second) is not sung: a step of a
# fifth or more that is back within an eighth of a second.  Where it is a whole octave, or another harmonic, off the
# line, the tracker caught an overtone or an undertone and it is put back; anything else takes the pitch either side of
# it, carried across.  Where the line is lost again and again (in a stretch of a second, a third of what is sung), the
# vocal is not one voice the tracker can follow (a doubled or stacked part, a breathy or rough take): the harmony is
# left out of that stretch, whole (one of a second or more, those less than LEFT_OUT_JOIN apart joined), never in bits.
GLITCH_SEMITONES = 4.5
GLITCH_FRAMES = 25
HARMONICS = (2, 3, 4, 5)
TROUBLE_FRAMES, TROUBLE_SHARE = 100, 0.3
LEFT_OUT_LEAST, LEFT_OUT_JOIN = 100, 150        # frames
# A gap in the held pitch this short, inside a line, is a consonant or a moment the tracker let go, not a breath: the
# harmony carries on through it rather than dropping out (heard as a stutter when a rough vocal had several a second).
BRIDGE_FRAMES = 15


def _runs(mask: np.ndarray) -> list[tuple[int, int]]:
    """(start, end) of each run of True."""
    edges = np.diff(np.concatenate([[0], mask.astype(np.int8), [0]]))
    return list(zip(np.flatnonzero(edges == 1), np.flatnonzero(edges == -1)))


def clean_pitch(f0: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray, int]:
    """The pitch track with the tracker's slips taken out: (f0 to retune by, where the harmony is held (the pitch, and
    the short gaps it carries across), where it is left out, frames put back an octave or a harmonic).  See
    GLITCH_SEMITONES and BRIDGE_FRAMES."""
    voiced = f0 > 0
    midi = np.full(len(f0), np.nan)
    midi[voiced] = 69 + 12 * np.log2(f0[voiced] / 440.0)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        line = np.nanmedian(_sliding(midi, GLITCH_FRAMES), axis=1)
    off = np.where(voiced & ~np.isnan(line), midi - line, 0.0)
    odd = np.abs(off) > GLITCH_SEMITONES
    out = f0.copy()
    fixed = np.zeros(len(f0), bool)
    for k in HARMONICS:
        step = 12 * math.log2(k)
        for sign in (1, -1):
            hit = odd & ~fixed & (np.abs(off - sign * step) <= 1.0)
            out[hit] = f0[hit] / k if sign > 0 else f0[hit] * k
            fixed |= hit
    # A slip that is no harmonic: the pitch either side of it, carried across (in semitones, a straight line).
    slipped = odd & ~fixed
    good = voiced & ~slipped
    if slipped.any() and good.sum() >= 2:
        idx = np.arange(len(f0))
        tone = np.interp(idx[slipped], idx[good], 12 * np.log2(out[good]))
        out[slipped] = 2.0 ** (tone / 12)
    # Stretches where the line keeps being lost: left out whole.
    lost = _moving_average(odd.astype(np.float32), TROUBLE_FRAMES)
    sung = _moving_average(voiced.astype(np.float32), TROUBLE_FRAMES)
    trouble = voiced & (lost > TROUBLE_SHARE * np.maximum(sung, 1e-6))
    left_out = np.zeros(len(f0), bool)
    joined: list[list[int]] = []
    for a, b in _runs(trouble):
        if joined and a - joined[-1][1] < LEFT_OUT_JOIN:
            joined[-1][1] = b
        else:
            joined.append([a, b])
    for a, b in joined:
        if b - a >= LEFT_OUT_LEAST:
            left_out[a:b] = True
    # Short gaps inside a line held: the retuning passes them as they are (a consonant has no pitch to move), and the
    # harmony does not drop out.
    held = voiced.copy()
    for a, b in _runs(~voiced):
        if a > 0 and b < len(f0) and b - a <= BRIDGE_FRAMES:
            held[a:b] = True
    out[left_out] = 0.0
    held &= ~left_out
    return out, held, left_out, int((fixed & ~left_out).sum())


def lost_spans(times: np.ndarray, dropped: np.ndarray, within: list[tuple[float, float]], least: float = 0.5) -> list[tuple[float, float]]:
    """The stretches of at least `least` seconds inside `within` (the phrases a harmony was asked on) where the pitch
    was dropped, joined across short gaps: where the harmony is silent because the line could not be followed."""
    out: list[list[float]] = []
    for t in times[dropped]:
        if not any(a <= t < b for a, b in within):
            continue
        if out and t - out[-1][1] <= PHRASE_GAP:
            out[-1][1] = t + HOP
        else:
            out.append([t, t + HOP])
    return [(a, b) for a, b in out if b - a >= least]


# ---------------------------------------------------------------------- the key
def scale_of(abc: str | None, midi: np.ndarray) -> tuple[list[int], str]:
    """The pitch classes of the song's key: the score's when what is sung keeps to it, else the major scale (or its
    relative minor, the same notes) that holds the most of what is sung."""
    sung = midi[~np.isnan(midi)]
    hist = np.bincount((np.round(sung).astype(int) % 12), minlength=12) if len(sung) else np.zeros(12)

    def share(tonic: int) -> float:
        return float(sum(hist[(tonic + s) % 12] for s in MAJOR) / max(1, hist.sum()))

    key = transpose.plan_key(abc or "")
    if key:
        tonic, minor, _ = key
        major_tonic = (tonic + 3) % 12 if minor else tonic
        if not len(sung) or share(major_tonic) >= 0.7:
            return sorted((major_tonic + s) % 12 for s in MAJOR), "score"
    best = max(range(12), key=share)
    return sorted((best + s) % 12 for s in MAJOR), "sung"


# Hysteresis (semitones) keeps vibrato and brief inflections from flipping between adjacent scale degrees (such as D and
# Eb in Eb major, whose thirds are 3 and 4 semitones).  MIN_NOTE_FRAMES (180 ms) absorbs short vocal ornaments so the
# harmony holds steady rather than double-jumping on a quick turn.
DEGREE_HYSTERESIS = 0.35
MIN_NOTE_FRAMES = 18


def degree_shift(midi: np.ndarray, scale: list[int], steps: int, hysteresis: float = DEGREE_HYSTERESIS) -> np.ndarray:
    """Semitones from each frame's scale note to the one `steps` degrees away (0 where nothing is sung).  Inside a
    voiced run, a frame stays on the previous scale note until the pitch moves at least `hysteresis` semitones closer
    to another, so vibrato near a midpoint does not flicker between a minor and a major interval."""
    out = np.zeros(len(midi))
    have = ~np.isnan(midi)
    if steps == 0 or not have.any():
        return out
    sc = list(scale)
    shift_of: dict[int, int] = {}
    for index, pc in enumerate(sc):
        octave, t_index = divmod(index + steps, 7)
        shift_of[pc] = (sc[t_index] + 12 * octave) - pc
    prev: int | None = None
    for i, m in enumerate(midi):
        if np.isnan(m):
            prev = None
            continue
        mf = float(m)
        base = int(round(mf))
        best = base
        best_dist = math.inf
        for d in (-2, -1, 0, 1, 2):
            cand = base + d
            if (cand % 12) in shift_of:
                dist = abs(cand - mf)
                if dist < best_dist:
                    best_dist = dist
                    best = cand
        if prev is not None and abs(prev - mf) <= best_dist + hysteresis:
            chosen = prev
        else:
            chosen = best
            prev = best
        out[i] = shift_of[chosen % 12]
    return out


def hold_notes(shift: np.ndarray, size: int = 21, midi: np.ndarray | None = None,
               min_dwell: int = MIN_NOTE_FRAMES) -> np.ndarray:
    """Smooth a per-frame interval sequence so a voice changes interval only on genuine note changes: ignores unvoiced
    (0) frames when taking the local mode, absorbs brief excursions shorter than `min_dwell` frames (such as vocal
    ornaments), and — when `midi` is given — nudges each transition onto a nearby consonant gap or the steepest lead
    pitch movement rather than letting it fire mid-vowel."""
    out = shift.copy()
    nz = shift != 0
    if not nz.any():
        return out
    n = len(shift)
    phrase_gap = max(1, int(round(PHRASE_GAP / HOP)))
    phrase = nz.copy()
    for a, b in _runs(~nz):
        if a > 0 and b < n and b - a <= phrase_gap:
            phrase[a:b] = True
    for p0, p1 in _runs(phrase):
        seg = shift[p0:p1]
        seg_nz = seg != 0
        if not seg_nz.any():
            continue
        idx = np.where(seg_nz, np.arange(len(seg)), -1)
        np.maximum.accumulate(idx, out=idx)
        idx[idx < 0] = int(np.argmax(seg_nz))
        filled = seg[idx]
        values = np.unique(filled)
        if len(values) >= 2:
            win = min(size, len(filled))
            if win >= 3:
                windows = _sliding(filled, win)
                counts = np.stack([(windows == v).sum(axis=1) for v in values], axis=1)
                filled = values[np.argmax(counts, axis=1)]
            # Absorb brief excursions shorter than min_dwell (shortest first).
            while min_dwell > 1:
                edges = np.flatnonzero(np.diff(filled) != 0) + 1
                starts = np.concatenate([[0], edges])
                ends = np.concatenate([edges, [len(filled)]])
                if len(starts) < 2:
                    break
                lens = ends - starts
                k = int(np.argmin(lens))
                if lens[k] >= min_dwell:
                    break
                a, b = int(starts[k]), int(ends[k])
                if k == 0:
                    fill_v = filled[b]
                elif k == len(starts) - 1:
                    fill_v = filled[a - 1]
                elif filled[a - 1] == filled[b]:
                    fill_v = filled[a - 1]
                else:
                    fill_v = filled[a - 1] if lens[k - 1] >= lens[k + 1] else filled[b]
                filled[a:b] = fill_v
            # Align remaining transitions to nearby consonant gaps or steepest pitch transitions in the lead.
            if midi is not None:
                mseg = midi[p0:p1]
                edges = np.flatnonzero(np.diff(filled) != 0) + 1
                starts = list(np.concatenate([[0], edges]))
                ends = list(np.concatenate([edges, [len(filled)]]))
                for idx_e in range(len(edges)):
                    c = int(edges[idx_e])
                    lo = max(int(starts[idx_e]) + 2, c - 8)
                    hi = min(int(ends[idx_e + 1]) - 2, c + 9)
                    if hi <= lo:
                        continue
                    win_m = mseg[lo:hi]
                    nans = np.flatnonzero(np.isnan(win_m))
                    if len(nans):
                        new_c = lo + int(nans[len(nans) // 2])
                    else:
                        dm = np.abs(np.diff(win_m))
                        if len(dm) and np.isfinite(dm).any() and float(np.nanmax(dm)) >= 0.15:
                            new_c = lo + int(np.nanargmax(dm)) + 1
                        else:
                            new_c = c
                    if new_c > c:
                        filled[c:new_c] = filled[c - 1]
                    elif new_c < c:
                        filled[new_c:c] = filled[c]
        out[p0:p1] = np.where(seg_nz, filled, 0.0)
    return out


# ------------------------------------------------------------------- retuning
def _marks(x: np.ndarray, rate: int, times: np.ndarray, f0: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Analysis marks for PSOLA: one per period where a pitch is held, on the waveform's peak each period (so the
    grains line up), and every 10 ms elsewhere.  (sample, period in samples, voiced?)"""
    n = len(x)
    hop = rate * HOP
    k = max(1, int(0.001 * rate))
    smooth = np.convolve(x, np.ones(k) / k, mode="same")
    marks, periods, voiced = [], [], []
    plain = int(0.01 * rate)
    i = 0
    last_voiced = False
    while i < n:
        frame = min(len(f0) - 1, int(i / hop))
        f = f0[frame]
        if f > 0:
            p = rate / f
            if last_voiced:
                lo, hi = int(i - 0.25 * p), int(i + 0.25 * p) + 1
            else:
                lo, hi = i, int(i + p) + 1
            lo, hi = max(0, lo), min(n, hi)
            at = lo + int(np.argmax(smooth[lo:hi])) if hi > lo else i
            marks.append(at)
            periods.append(p)
            voiced.append(True)
            i = max(at + 1, int(round(at + p)))
            last_voiced = True
        else:
            marks.append(i)
            periods.append(plain)
            voiced.append(False)
            i += plain
            last_voiced = False
    return np.asarray(marks, np.int64), np.asarray(periods, np.float64), np.asarray(voiced, bool)


# Around each active span, this much of the vocal either side is shifted with it, so the shifter has settled before
# the span starts.  SHIFT_GLIDE is the smooth portamento glide across interval changes (seconds); HUMANISE_CENTS is a
# gentle slow pitch wander (±cents) so each harmony voice breathes independently of the lead.
SHIFT_CONTEXT = 0.12
SHIFT_JOIN = 0.03
SHIFT_GLIDE = 0.055
HUMANISE_CENTS = 4.5
_warned_psola = False

# A voice taken well up (a fifth: "keep_tone" in VOICES, or a written note more than KEEP_TONE_ABOVE semitones up)
# keeps the lead's tone (its formants, which the shifter moves with the pitch: a voice taken up sounds small and
# bright, a chipmunk, the more so the higher it goes).  Nothing else is corrected: on a third, or any voice taken
# down, the correction cost more than it gave, dulling the words and making each one swell and fade, and a voice
# taken down sounded no better for it.  Each moment's spectral envelope is
# taken by cepstral smoothing (FORMANT_LIFTER seconds of quefrency, well under a sung pitch's period) and the
# voice's is set back to the lead's, by at most FORMANT_LIMIT_DB either way.
FORMANT_FFT, FORMANT_HOP = 2048, 256
FORMANT_LIFTER = 0.00083
FORMANT_LIMIT_DB = 12.0
FORMANT_GAP = 0.25       # runs of a voice closer than this are corrected together
KEEP_TONE_ABOVE = 4.5


def _frames(x: np.ndarray, n: int, hop: int, window: np.ndarray) -> np.ndarray:
    xp = np.concatenate([np.zeros(n, np.float32), x.astype(np.float32), np.zeros(n + hop, np.float32)])
    count = (len(xp) - n) // hop + 1
    return np.fft.rfft(np.lib.stride_tricks.sliding_window_view(xp, n)[::hop][:count] * window, axis=1)


def _envelope(spectrum: np.ndarray, lifter: int) -> np.ndarray:
    """The log spectral envelope of each frame (rows), by keeping the cepstrum's first `lifter` coefficients."""
    n = 2 * (spectrum.shape[1] - 1)
    cep = np.fft.irfft(np.log(np.maximum(np.abs(spectrum), 1e-7)), n=n, axis=1)
    cep[:, lifter:n - lifter + 1] = 0.0
    return np.fft.rfft(cep, axis=1).real


def keep_formants(lead: np.ndarray, voice: np.ndarray, rate: int,
                  strength: float = 1.0, limit_db: float = FORMANT_LIMIT_DB) -> np.ndarray:
    """`voice` (a retuned copy of `lead`, mono, in step with it) nudged toward the lead's spectral envelope: its pitch,
    with `strength` (0-1) of the lead's formant shape clamped to ±`limit_db`.  Only where the voice sounds; silent
    stretches stay silent."""
    if not np.any(voice) or strength <= 0:
        return voice
    n, hop = FORMANT_FFT, FORMANT_HOP
    lifter = max(8, int(round(FORMANT_LIFTER * rate)))
    limit = limit_db / 20.0 * math.log(10.0)
    window = np.hanning(n).astype(np.float32)
    out = voice.astype(np.float32, copy=True)
    # The runs where the voice sounds, joined across short gaps, each corrected on its own.
    on = np.flatnonzero(np.abs(voice) > 0)
    breaks = np.flatnonzero(np.diff(on) > FORMANT_GAP * rate)
    starts = np.concatenate([[on[0]], on[breaks + 1]])
    ends = np.concatenate([on[breaks], [on[-1]]]) + 1
    for a, b in zip(starts, ends):
        lo, hi = max(0, a - n), min(len(voice), b + n)
        L = _frames(lead[lo:hi], n, hop, window)
        V = _frames(voice[lo:hi], n, hop, window)
        gain = np.clip((_envelope(L, lifter) - _envelope(V, lifter)) * strength, -limit, limit)
        fixed = V * np.exp(gain)
        # The tone moves, not the level: each frame keeps its own energy.
        before, after = np.sum(np.abs(V) ** 2, axis=1), np.sum(np.abs(fixed) ** 2, axis=1)
        fixed *= np.sqrt(before / np.maximum(after, 1e-20))[:, None]
        frames = np.fft.irfft(fixed, n=n, axis=1).astype(np.float32) * window
        # Overlap-add, in blocks of a hop, and the windows' sum taken out.
        per = n // hop
        blocks = np.zeros((len(frames) + per, hop), np.float32)
        parts = frames.reshape(len(frames), per, hop)
        for j in range(per):
            blocks[j:j + len(frames)] += parts[:, j]
        # The squared window summed at each sample (constant away from the ends for a Hann window at n/8 hops).
        wsum = np.zeros((len(frames) + per, hop), np.float32)
        wparts = np.broadcast_to((window * window).reshape(per, hop), (len(frames), per, hop))
        for j in range(per):
            wsum[j:j + len(frames)] += wparts[:, j]
        y = (blocks / np.maximum(wsum, 1e-6)).reshape(-1)[n:n + (hi - lo)]
        keep = slice(a - lo, b - lo)
        out[a:b] = y[keep]
    return out


def _smooth_semis(ratio: np.ndarray, f0: np.ndarray, glide: float = SHIFT_GLIDE,
                  humanise_cents: float = HUMANISE_CENTS) -> np.ndarray:
    """Build a continuous per-frame semitone shift curve for streaming Signalsmith Stretch: holds intervals across
    short consonants/dropouts, glides smoothly over `glide` seconds at intra-phrase interval changes, resets cleanly
    mid-breath between phrases, and adds a subtle slow pitch wander (`humanise_cents`)."""
    n = len(ratio)
    have = f0[:n] > 0
    if not np.any(have):
        return np.zeros(n, np.float32)
    raw = 12.0 * np.log2(np.asarray(ratio, np.float64))
    phrase_gap = max(1, int(round(PHRASE_GAP / HOP)))
    phrase = have.copy()
    for a, b in _runs(~have):
        if a > 0 and b < n and b - a <= phrase_gap:
            phrase[a:b] = True
    runs = _runs(phrase)
    glide_frames = max(0, int(round(glide / HOP)))
    if glide_frames >= 3:
        kern = np.hanning(glide_frames + 2)[1:-1]
        kern /= kern.sum()
    else:
        kern = None
    semis = np.zeros(n, np.float64)
    bounds: list[tuple[int, int, float, float]] = []
    for a, b in runs:
        seg_h = have[a:b]
        idx = np.where(seg_h, np.arange(b - a), -1)
        np.maximum.accumulate(idx, out=idx)
        idx[idx < 0] = int(np.argmax(seg_h))
        s = raw[a:b][idx]
        if kern is not None and len(s) > 1:
            pad = len(kern) // 2
            sp = np.pad(s, (pad, len(kern) - 1 - pad), mode="edge")
            s = np.convolve(sp, kern, mode="valid")[:len(s)]
        semis[a:b] = s
        bounds.append((a, b, float(s[0]), float(s[-1])))
    if bounds:
        semis[:bounds[0][0]] = bounds[0][2]
        semis[bounds[-1][1]:] = bounds[-1][3]
        for (_, b0, _, end_v), (a1, _, start_v, _) in zip(bounds, bounds[1:]):
            mid = (b0 + a1) // 2
            semis[b0:mid] = end_v
            semis[mid:a1] = start_v
    if humanise_cents > 0:
        # Deterministic per-voice phase derived from the voice's mean interval so stacked voices wander independently.
        seed = round(float(np.mean(raw[have])) * 100.0)
        t = np.arange(n, dtype=np.float64) * HOP
        ph1 = (seed * 1.6180339) % (2.0 * math.pi)
        ph2 = (seed * 2.7182818) % (2.0 * math.pi)
        wander = 0.6 * np.sin(2.0 * math.pi * 0.37 * t + ph1) + 0.4 * np.sin(2.0 * math.pi * 0.61 * t + ph2)
        semis += (humanise_cents / 100.0) * wander
    return semis.astype(np.float32)


def _merge_spans(active: list[tuple[float, float]] | None, n: int, rate: int, margin: int) -> list[list[int]]:
    wanted = [(0.0, n / rate)] if active is None else sorted(active)
    spans: list[list[int]] = []
    for lo, hi in wanted:
        s0, s1 = max(0, int(lo * rate) - margin), min(n, int(math.ceil(hi * rate)) + margin)
        if s1 <= s0:
            continue
        if spans and s0 <= spans[-1][1]:
            spans[-1][1] = max(spans[-1][1], s1)
        else:
            spans.append([s0, s1])
    return spans


def retune(x: np.ndarray, rate: int, times: np.ndarray, f0: np.ndarray, ratio: np.ndarray, formant: float = 1.0,
           active: list[tuple[float, float]] | None = None, humanise: bool = True) -> np.ndarray:
    """`x` (mono) with its pitch multiplied by `ratio` (per pitch frame) where a pitch is held, over the `active` spans
    (seconds; all of it by default) and silent elsewhere.

    Uses the streaming Signalsmith Stretch wrapper (`_stream`) when available: shifts each active span in a single pass
    with smooth per-frame pitch glides and native formant preservation, avoiding crossfade clashes and abrupt steps.
    Falls back to `python-stretch` (offline per-interval crossfade) and then TD-PSOLA where the wrapper is absent."""
    global _warned_psola
    if _stream is None and _stretch is None:
        if not _warned_psola:
            log.warning("Vocal harmony: Signalsmith Stretch is not installed, so the harmony is retuned with the older "
                        "PSOLA shifter, which sounds rougher")
            _warned_psola = True
        return _psola(x, rate, times, f0, ratio, formant)
    n = len(x)
    out = np.zeros(n, np.float32)
    if not n or not len(ratio):
        return out
    have = f0[:len(ratio)] > 0
    if not np.any(have):
        return x.astype(np.float32, copy=True) if active is None else out
    hop = rate * HOP
    pad, join = int(SHIFT_CONTEXT * rate), int(SHIFT_JOIN * rate)
    spans = _merge_spans(active, n, rate, join)
    xp = np.concatenate([np.zeros(pad, np.float32), x.astype(np.float32), np.zeros(pad, np.float32)])

    stream_failed = False
    if _stream is not None:
        semis = _smooth_semis(ratio, f0, humanise_cents=HUMANISE_CENTS if humanise else 0.0)
        f0_arr = np.asarray(f0[:len(semis)], np.float32)
        hop_samples = max(1, int(round(hop)))
        for s0, s1 in spans:
            seg_in = np.ascontiguousarray(xp[s0:s1 + 2 * pad], np.float32)
            seg_len = len(seg_in)
            n_ctrl = max(1, int(math.ceil(seg_len / hop_samples)))
            sample_pos = (s0 - pad) + np.arange(n_ctrl, dtype=np.float64) * hop_samples
            p_idx = np.clip(np.round(sample_pos / hop).astype(np.int64), 0, len(semis) - 1)
            span_semis = np.ascontiguousarray(semis[p_idx], np.float32)
            span_f0 = np.ascontiguousarray(f0_arr[p_idx], np.float32)
            # Bypass Signalsmith's built-in formant warp (comp=0, formant=1.0): its unclamped targetE/inputE bin scaling
            # amplifies quiet valleys into harsh vocoder distortion on downward shifts.  Wide intervals get our clamped
            # cepstral keep_formants() afterwards instead, and tonality_hz keeps high-frequency air and consonants crisp.
            seg_out = np.zeros(seg_len, np.float32)
            rc = _stream.signalsmith_shift_curve(
                seg_in.ctypes.data_as(ctypes.POINTER(ctypes.c_float)), seg_len, int(rate),
                span_semis.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
                span_f0.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
                n_ctrl, hop_samples, 1.0, 0, float(SHIFT_TONALITY_HZ), 7,
                seg_out.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
            )
            if rc != 0:
                # Only bad arguments fail it: shift with python-stretch instead, rather than lose the harmony.
                log.warning("Vocal harmony: the streaming shifter refused a span (code %s); using python-stretch", rc)
                stream_failed = True
                break
            out[s0:s1] = seg_out[pad:pad + (s1 - s0)]
        if not stream_failed:
            return out
        if _stretch is None:
            return _psola(x, rate, times, f0, ratio, formant)
        out[:] = 0.0

    # Fallback: offline python-stretch (one pass per unique semitone value, equal-power crossfade).
    idx = np.where(have, np.arange(len(ratio)), -1)
    np.maximum.accumulate(idx, out=idx)
    idx[idx < 0] = int(np.argmax(have))
    semis = np.round(12 * np.log2(np.asarray(ratio, np.float64)[idx]), 2)
    box = np.ones(2 * join, np.float32) / (2 * join) if join else None
    for s0, s1 in spans:
        frames = np.minimum(len(semis) - 1, (np.arange(s0, s1) / hop).astype(np.int64))
        each = semis[frames]
        kinds = np.unique(each)
        mixed = np.zeros(s1 - s0, np.float32)
        for value in kinds:
            if value == 0:              # unshifted: the vocal as it is
                y = x[s0:s1].astype(np.float32)
            else:
                shifter = _stretch.Signalsmith.Stretch()
                shifter.preset(1, rate)
                shifter.setTransposeSemitones(float(value))
                y = np.asarray(shifter.process(xp[s0:s1 + 2 * pad][None, :]))[0][pad:pad + (s1 - s0)]
            if len(kinds) == 1:
                mixed = y
                break
            share = (each == value).astype(np.float32)
            if box is not None:
                edge = np.concatenate([np.full(join, share[0]), share, np.full(join, share[-1])])
                share = np.convolve(edge, box, mode="same")[join:join + len(share)]
            mixed += y * np.sqrt(np.clip(share, 0.0, 1.0))
        out[s0:s1] = mixed
    return out


def _psola(x: np.ndarray, rate: int, times: np.ndarray, f0: np.ndarray, ratio: np.ndarray, formant: float = 1.0) -> np.ndarray:
    """`x` (mono) with its pitch multiplied by `ratio` (per pitch frame) where a pitch is held: TD-PSOLA.  The grains
    are resampled by `formant` to move the formants (above 1 brighter).  Rougher than Signalsmith, which `retune`
    uses: kept for an install without it."""
    n = len(x)
    marks, periods, voiced = _marks(x, rate, times, f0)
    hop = rate * HOP
    frame_of = np.minimum(len(ratio) - 1, (marks / hop).astype(int))
    mark_ratio = np.where(voiced, ratio[frame_of], 1.0)
    out = np.zeros(n + 4 * rate // 10, np.float32)     # float32: a long song's buffers stay a few hundred MB
    weight = np.zeros_like(out)
    pad = 2 * rate // 10
    xp = np.concatenate([np.zeros(pad, np.float32), x, np.zeros(pad, np.float32)])
    s = float(marks[0]) if len(marks) else 0.0
    k = 0
    windows: dict[int, np.ndarray] = {}
    while s < n and len(marks):
        while k + 1 < len(marks) and abs(marks[k + 1] - s) <= abs(marks[k] - s):
            k += 1
        p = periods[k]
        half = int(round(p))
        grain = xp[pad + marks[k] - half: pad + marks[k] + half].astype(np.float64)
        if voiced[k] and formant != 1.0 and len(grain) > 4:
            size = max(4, int(round(len(grain) / formant)))
            grain = np.interp(np.linspace(0, len(grain) - 1, size), np.arange(len(grain)), grain)
        size = len(grain)
        window = windows.get(size)
        if window is None:
            window = windows[size] = np.hanning(size + 2)[1:-1]
        start = int(round(s)) - size // 2 + pad
        if start >= 0 and start + size <= len(out):
            out[start:start + size] += grain * window
            weight[start:start + size] += window
        s += p / mark_ratio[k]
    body = slice(pad, pad + n)
    w = weight[body]
    y = np.where(w > 1e-3, out[body] / np.maximum(w, np.float32(1e-3)), np.float32(0.0))
    return y.astype(np.float32, copy=False)


# ------------------------------------------------------------- phrases and mix
def phrases(times: np.ndarray, f0: np.ndarray) -> list[tuple[float, float]]:
    """Sung phrases: runs of held pitch, joined across breaths shorter than PHRASE_GAP."""
    out: list[list[float]] = []
    gap = PHRASE_GAP
    for t, f in zip(times, f0):
        if f <= 0:
            continue
        if out and t - out[-1][1] <= gap:
            out[-1][1] = t
        else:
            out.append([t, t])
    return [(a, b + HOP) for a, b in out]


def kept_phrases(sung: list[tuple[float, float]], spans: list[tuple[float, float]]) -> list[tuple[float, float]]:
    """The phrases a voice sings in: one whose middle is in a chosen span is kept whole when it runs at most a second
    past the span's edges (a line is not cut for starting a little early), and otherwise only its part inside the
    span, if that part is a second or more (singing that carries on across a section's edge without a breath)."""
    kept = []
    for start, end in sung:
        for a, b in spans:
            lo, hi = max(start, a), min(end, b)
            if hi <= lo:
                continue
            if a <= (start + end) / 2 < b and (end - start) - (hi - lo) <= 1.0:
                kept.append((start, end))
                break
            if hi - lo >= 1.0:
                kept.append((lo, hi))
    return kept


WORD_PAD = 0.04      # a chosen word's stretch reaches this far past its placed edges, seconds
WORD_JOIN = 0.2      # chosen words closer than this are sung through, seconds


def on_words(sung: list[tuple[float, float]], spans: list[tuple[float, float]]) -> list[tuple[float, float]]:
    """The singing inside chosen words' stretches (a little wider, and joined where they nearly meet)."""
    joined: list[list[float]] = []
    for a, b in sorted(spans):
        a, b = a - WORD_PAD, b + WORD_PAD
        if joined and a - joined[-1][1] < WORD_JOIN:
            joined[-1][1] = max(joined[-1][1], b)
        else:
            joined.append([a, b])
    out = []
    for start, end in sung:
        for a, b in joined:
            lo, hi = max(start, a), min(end, b)
            if hi > lo:
                out.append((lo, hi))
    return out


def _moving_average(values: np.ndarray, size: int) -> np.ndarray:
    if size < 2:
        return values
    cs = np.concatenate([[0.0], np.cumsum(values, dtype=np.float64)])
    pad = size // 2
    idx = np.arange(len(values))
    lo = np.clip(idx - pad, 0, len(values))
    hi = np.clip(idx - pad + size, 0, len(values))
    return ((cs[hi] - cs[lo]) / size).astype(np.float32)


def _reach(kept: list[tuple[float, float]]) -> list[tuple[float, float]]:
    """The spans a voice is shifted over: its kept phrases, with room for mask_for's fades either side."""
    return [(a - 0.1, b + 0.1) for a, b in kept]


def mask_for(kept: list[tuple[float, float]], times: np.ndarray, held: np.ndarray, n: int, rate: int) -> np.ndarray:
    """1 where the kept phrases hold a pitch (`held`, per pitch frame: clean_pitch's), 0 elsewhere, with short fades,
    at the sample rate."""
    m = np.zeros(n, np.float32)
    for a, b in kept:
        m[int(a * rate):int(b * rate)] = 1.0
    on = np.interp(np.arange(n) / rate, times, np.asarray(held, np.float32)).astype(np.float32)
    return _moving_average(m * on, int(FADE * rate))


def phrase_mask(kept: list[tuple[float, float]], n: int, rate: int) -> np.ndarray:
    """1 inside the kept phrases, 0 elsewhere, with short fades: keeps unvoiced consonants and breaths for an unretuned
    double so they do not stay only in the lead's channel when spread apart."""
    m = np.zeros(n, np.float32)
    for a, b in kept:
        m[max(0, int(a * rate)):min(n, int(b * rate))] = 1.0
    return _moving_average(m, int(FADE * rate))


def delay(y: np.ndarray, ms: float, rate: int) -> np.ndarray:
    d = int(ms / 1000 * rate)
    return np.concatenate([np.zeros(d, y.dtype), y[:len(y) - d]]) if d else y


def adt(y: np.ndarray, rate: int, start: float = 0.0) -> np.ndarray:
    """`y` set back by the drifting delay of the double (adt_ms), `start` seconds into the song."""
    n = len(y)
    if not n:
        return y
    at = np.arange(n) - adt_ms(n, rate, start) / 1000.0 * rate
    return np.interp(at, np.arange(n), y, left=0.0, right=0.0).astype(y.dtype)


def adt_ms(n: int, rate: int, start: float = 0.0) -> np.ndarray:
    """The double's delay in ms at each of `n` samples from `start` seconds into the song (ADT_MS): the same drift
    for the same moment of a take, whether the whole song is made or a section auditioned."""
    t = start + np.arange(n) / rate
    rng = np.random.default_rng(ADT_SEED)
    phases = rng.uniform(0.0, 2 * math.pi, 3)
    # The wander: noise at 20 points a second from the start of the song, smoothed to about a second.
    points = int((start + n / rate + 2.0) * 20) + 21
    kernel = np.hanning(21)
    walk = np.convolve(rng.standard_normal(points), kernel / kernel.sum(), "same")
    walk = np.clip(walk / (3.0 * np.sqrt(np.sum(np.square(kernel / kernel.sum())))), -1.0, 1.0)
    walk = np.interp(t, np.arange(points) / 20.0, walk)
    shape = (0.45 * np.sin(2 * math.pi * 0.11 * t + phases[0]) + 0.25 * np.sin(2 * math.pi * 0.23 * t + phases[1])
             + 0.30 * walk + ADT_FLUTTER * np.sin(2 * math.pi * 0.7 * t + phases[2]))
    return ADT_MS + ADT_DEPTH_MS * shape / (1.0 + ADT_FLUTTER)


def pan(y: np.ndarray, where) -> np.ndarray:
    """Mono to stereo, `where` from -1 (left) to 1 (right): one place, or one for each sample."""
    a = (np.asarray(where, np.float32) + 1) * np.float32(math.pi / 4)
    return np.stack([y * np.cos(a), y * np.sin(a)], axis=1)


def _fir(rate: int, gain, taps: int = 2047) -> np.ndarray:
    """A linear-phase FIR (odd length, delay taps // 2) with the magnitude `gain(frequency in Hz)`."""
    freqs = np.fft.rfftfreq(taps - 1, 1.0 / rate)
    h = np.fft.irfft(gain(np.maximum(freqs, 1e-3)), taps - 1)
    h = np.roll(h, (taps - 1) // 2)
    h = np.append(h, 0.0) * np.hanning(taps)
    return h


def _convolve(signal: np.ndarray, ir: np.ndarray, block: int = 1 << 16) -> np.ndarray:
    """`signal` (mono) convolved with `ir`, block by block in the frequency domain: as long as the signal plus the ir."""
    nfft = 1 << int(math.ceil(math.log2(block + len(ir) - 1)))
    spectrum = np.fft.rfft(ir, nfft)
    tail = np.zeros(len(signal) + nfft, np.float64)
    for start in range(0, len(signal), block):
        piece = signal[start:start + block]
        if not np.any(piece):
            continue
        tail[start:start + nfft] += np.fft.irfft(np.fft.rfft(piece, nfft) * spectrum, nfft)
    return tail[:len(signal) + len(ir) - 1]


def _low_cut(f: np.ndarray, at: float) -> np.ndarray:
    return 1.0 / np.sqrt(1.0 + (at / f) ** 4)


def _high_cut(f: np.ndarray, at: float) -> np.ndarray:
    return 1.0 / np.sqrt(1.0 + (f / at) ** 4)


_EQ: dict[tuple[int, bool, float], np.ndarray] = {}


def voice_eq(mono: np.ndarray, rate: int, shelf: bool = False, low_cut: float = VOICE_LOW_CUT) -> np.ndarray:
    """A harmony voice (mono) cleared of its low end (`low_cut`) and, with `shelf`, a little darker at the top
    (VOICE_SHELF_*), in step with the lead (the filter's delay taken out)."""
    h = _EQ.get((rate, shelf, low_cut))
    if h is None:
        def gain(f):
            top = 10 ** (VOICE_SHELF_DB / 20 / (1.0 + (VOICE_SHELF_HZ / f) ** 2)) if shelf else 1.0
            return _low_cut(f, low_cut) * top
        h = _EQ[(rate, shelf, low_cut)] = _fir(rate, gain)
    if not np.any(mono):
        return mono.astype(np.float32, copy=True)
    lag = len(h) // 2
    return _convolve(mono, h)[lag:lag + len(mono)].astype(np.float32)


def room(stereo: np.ndarray, rate: int, seconds: float = ROOM_SECONDS, wet: float | None = None) -> np.ndarray:
    """A plain room added to the harmonies: decaying noise, a different one each side, ROOM_PREDELAY after the voice
    and held to ROOM_BAND."""
    wet = ROOM_WET if wet is None else wet
    if wet <= 0:
        return stereo.astype(np.float32, copy=True)
    rng = np.random.default_rng(7)
    length = int(seconds * rate)
    env = np.exp(-6.9 * np.arange(length) / length)
    band = _fir(rate, lambda f: _low_cut(f, ROOM_BAND[0]) * _high_cut(f, ROOM_BAND[1]), 1023)
    out = stereo.astype(np.float32).copy()
    for ch in range(stereo.shape[1]):
        ir = _convolve(rng.standard_normal(length) * env, band)[len(band) // 2:len(band) // 2 + length]
        ir = np.concatenate([np.zeros(int(ROOM_PREDELAY * rate)), ir])
        ir /= np.sqrt(np.sum(ir ** 2))
        out[:, ch] += (wet * _convolve(stereo[:, ch], ir)[:len(stereo)]).astype(np.float32)
    return out


def pitch_track(lead: np.ndarray, rate: int, vocal: Path | None = None) -> tuple[np.ndarray, np.ndarray]:
    """track_pitch of a separated vocal, kept beside it (<vocal>.pitch-<rate>.npz) so the next harmony or audition
    from the same vocal need not follow it again.  Made afresh when the vocal file changes."""
    cache = vocal.with_name(f"{vocal.stem}.pitch-{rate}.npz") if vocal else None
    stamp = None
    if cache:
        try:
            info = vocal.stat()
            stamp = np.array([info.st_size, info.st_mtime_ns, len(lead)], np.int64)
            with np.load(cache) as saved:
                if np.array_equal(saved["stamp"], stamp):
                    return saved["times"], saved["f0"]
        except (OSError, ValueError, KeyError):
            pass
    times, f0 = track_pitch(lead, rate)
    if cache and stamp is not None:
        try:
            # Replaced, never written through: the parts folder is linked into the harmony takes made from it.
            tmp = cache.with_name(cache.name + ".tmp")
            with open(tmp, "wb") as fh:
                np.savez(fh, stamp=stamp, times=times, f0=f0)
            tmp.replace(cache)
        except OSError as exc:
            log.warning("Could not keep the pitch of %s: %s", vocal, exc)
    return times, f0


def _spread_edges_for_phrases(a: float, b: float, sung: list[tuple[float, float]], duration: float) -> tuple[float, float]:
    """Extend a Double section's spread span to cover any kept phrase that starts early or runs past
    the nominal boundary, so the stereo glide finishes in the silence before the first syllable
    instead of ramping in mid-line."""
    kept = kept_phrases(sung, [(a, b)])
    if not kept:
        return a, b
    half_s = SPREAD_GLIDE / 2.0
    first_start, last_end = kept[0][0], kept[-1][1]
    if first_start < a + half_s:
        prev_end = max((pe for _, pe in sung if pe <= first_start - 1e-6), default=None)
        target_a = max(0.0, first_start - half_s)
        if prev_end is not None:
            target_a = max(prev_end, target_a)
        a = min(a, target_a)
    if last_end > b - half_s:
        next_start = min((ps for ps, _ in sung if ps >= last_end + 1e-6), default=None)
        target_b = min(duration, last_end + half_s)
        if next_start is not None:
            target_b = min(next_start, target_b)
        b = max(b, target_b)
    return a, b


def spread_curves(abc: str | None, request: dict, n: int, rate: int, *,
                  sung: list[tuple[float, float]] | None = None,
                  windows: list[tuple[int, float, float]] | None = None):
    """Where the double sings and how far apart it and the lead are (request["spread"]), sample by sample: (`double`,
    1 in a section with the double; `lead`, 1 in one with the two apart at all; `apart`, 0-1, how far), each gliding
    over SPREAD_GLIDE at the edges of a section (or over its chosen words when Words limits the double).  None where
    the double sings nowhere."""
    sections = {key: voices for key, voices in (request.get("sections") or {}).items() if DOUBLE in voices}
    if not sections:
        return None
    spread = request.get("spread") or {key: 100 for key in request.get("split") or []}     # split: the first takes
    words = request.get("words") or {}
    double, lead, apart = (np.zeros(n, np.float32) for _ in range(3))
    sec_half = int(SPREAD_GLIDE * rate / 2)
    word_half = min(sec_half, int(0.12 * rate))
    duration = n / rate
    for key in sections:
        chosen_words = (words.get(key) or {}).get(DOUBLE)
        if chosen_words is not None:
            ranges = [(float(a), float(b)) for a, b in chosen_words]
            half = word_half
        else:
            ranges = [(a, b) for a, b, _ in wanted_spans(abc, {key: [DOUBLE]}, duration, windows=windows)]
            if sung:
                ranges = [_spread_edges_for_phrases(a, b, sung, duration) for a, b in ranges]
            half = sec_half
        for a, b in ranges:
            lo, hi = max(0, int(a * rate) - half), min(n, int(b * rate) + half)
            if hi <= lo:
                continue
            # Linear at each edge, so a section's glide out and the next one's in add up to 1.
            span = np.ones(hi - lo, np.float32)
            edge = min(2 * half, (hi - lo) // 2)
            if edge and lo > 0:
                span[:edge] = np.linspace(0.0, 1.0, edge, dtype=np.float32)
            if edge and hi < n:
                span[-edge:] = np.minimum(span[-edge:], np.linspace(1.0, 0.0, edge, dtype=np.float32))
            far = float(spread.get(key) or 0) / 100.0
            double[lo:hi] += span
            apart[lo:hi] += far * span
            if far:
                lead[lo:hi] += span
    return np.minimum(double, 1.0), np.minimum(lead, 1.0), np.minimum(apart, 1.0)


class _Sung:
    """A separated vocal, read and followed once: what every voice is made from."""

    def __init__(self, song: np.ndarray, voc: np.ndarray, rate: int, abc: str | None, request: dict, vocal: Path | None,
                 windows: list[tuple[int, float, float]] | None = None):
        n = min(len(song), len(voc))
        self.song, self.rate, self.n = song[:n], rate, n
        self.vocal_key = None     # set for an audition, whose voices are remembered (_sound)
        self.lead = voc[:n].mean(axis=1)
        self.times, tracked = pitch_track(self.lead, rate, vocal)
        # The tracker's slips taken out before anything is retuned to them (clean_pitch).
        self.f0, self.held, self.dropped, self.fixed = clean_pitch(tracked)
        self.midi = smooth_midi(self.f0)
        self.sung = phrases(self.times, self.f0)
        # The lead turned up or down (lead_db): the separated lead added to the take, or taken out of it, in part (a
        # new array: an audition's song is kept for the next).
        self.lead_gain = np.float32(10 ** (float(request.get("lead_db") or 0.0) / 20))
        if self.lead_gain != 1.0:
            self.song = self.song + (self.lead_gain - np.float32(1.0)) * voc[:n]
        # The lead moved (lead_pan), and where it and its double are spread apart, as far left of that as the double
        # goes right: the separated lead taken out of the middle and put back there, as loud as it was (constant
        # power: in the middle it is in both sides at once, √2 of each when it is in one).  Left alone elsewhere.
        self.lead_pan = float(request.get("lead_pan") or 0) / 100.0
        self.spread = spread_curves(abc, request, n, rate, sung=self.sung, windows=windows)
        lead_in, apart = (self.spread[1], self.spread[2]) if self.spread is not None else (None, None)
        if self.lead_pan:
            lead_in = np.ones(n, np.float32)
        if lead_in is not None and np.any(lead_in):
            where = np.clip(self.lead_pan - (apart if apart is not None else 0.0), -1.0, 1.0)
            moved = pan(self.lead * np.float32(math.sqrt(2.0)), where) - voc[:n]
            self.song = self.song + lead_in[:, None] * self.lead_gain * moved
        self.scale, self.key_from = scale_of(abc, self.midi)
        # Notes written in the Harmony lane take the place of the voices chosen for their sections.
        sung_midi = np.where(self.f0 > 0, self.midi, np.nan)
        self.written, _ = writtenharmony.place(abc, sung_midi, section_lead(abc))
        self.written_sections = writtenharmony.written_sections(abc) if self.written else set()
        chosen = {k: v for k, v in request["sections"].items() if int(k) not in self.written_sections}
        # A voice given words in a section (#91) sings just those there, not the whole section.
        self.word_spans: dict[str, list[tuple[float, float]]] = {}
        self.word_stacks: dict[str, list[list[str]]] = {}        # the voices of the sections it has words in
        painted = {k: v for k, v in (request.get("words") or {}).items() if k in chosen}
        if painted:
            changes = writtenharmony.sung_changes(sung_midi)
            for k, by_voice in painted.items():
                for name, ranges in by_voice.items():
                    if name not in chosen[k]:
                        continue
                    self.word_stacks.setdefault(name, []).append(list(chosen[k]))
                    chosen[k] = [v for v in chosen[k] if v != name]
                    self.word_spans.setdefault(name, []).extend(_snapped(changes, lo, hi) for lo, hi in ranges)
            chosen = {k: v for k, v in chosen.items() if v}
        self.spans = wanted_spans(abc, chosen, n / rate, windows=windows)
        self.sung_midi = sung_midi
        self.request = request
        # Each voice that is wanted anywhere; each section keeps its own voices.
        self.names = sorted({name for _, _, voices in self.spans for name in voices} | set(self.word_spans),
                            key=list(VOICES).index)

    def voices(self, first: int = 0, last: int | None = None, say=None, keep=None) -> tuple[np.ndarray, int]:
        """The harmony voices, stereo, over pitch frames first..last (all of the song by default), and the most
        phrases a voice sang in.  `keep(name, stereo)`, if given, is handed each voice as it goes into the mix: a
        chosen voice by its name, a line of the Harmony lane as "lane-<n>"."""
        rate, hop = self.rate, int(round(self.rate * HOP))
        last = len(self.f0) if last is None else min(last, len(self.f0))
        lo, hi = first * hop, min(self.n, last * hop)
        offset = first * HOP
        lead, times, f0, midi = self.lead[lo:hi], self.times[first:last] - offset, self.f0[first:last], self.midi[first:last]
        held = self.held[first:last]
        n = hi - lo
        bus = np.zeros((n, 2), np.float32)
        used = 0
        for number, name in enumerate(self.names):
            if say:
                say(0.2 + 0.6 * number / max(1, len(self.names)), "Singing the harmony")
            spec = VOICES[name]
            kept = kept_phrases(self.sung, [(a, b) for a, b, voices in self.spans if name in voices])
            kept = sorted(kept + on_words(self.sung, self.word_spans.get(name, [])))
            used = max(used, len(kept))
            kept = [(a - offset, b - offset) for a, b in kept if b > offset and a < offset + n / rate]
            if not kept:
                continue
            # Where this voice sits in its stack decides how late and how far off tune it is; a voice in stacks of
            # different sizes takes the spread of the largest.  Its level and place are the user's.
            stack = max([voices for _, _, voices in self.spans if name in voices] + self.word_stacks.get(name, []),
                        key=len)
            ms, cents = SPREAD[len(stack)][stack.index(name)]
            mix = self.request.get("voices", {}).get(name) or {}
            level = float(mix.get("level_db", spec["level_db"]))
            where = float(mix.get("pan", spec["pan"])) / 100.0
            if name == DOUBLE:
                # The lead itself through the drifting delay (adt), not retuned: masked by whole phrases so unvoiced
                # consonants and breaths stay in both sides, blended from low-cut (when stacked in the middle) to
                # full-range as it spreads apart, given the same √2 constant-power reference as the lead, and lifted
                # by DOUBLE_SPREAD_DB with Spread so wide double-tracking balances left and right.
                raw = adt(lead * phrase_mask(kept, n, rate), rate, offset)
                eqd = voice_eq(raw, rate)
                if self.spread is not None:
                    sings, _, apart = (curve[lo:hi] for curve in self.spread)
                    sound = (eqd * (1.0 - apart) + raw * apart) * np.float32(math.sqrt(2.0))
                    where = where * (1.0 - sings) + np.clip(self.lead_pan * sings + apart, -1.0, 1.0)
                    gain = np.float32(10.0) ** ((level + DOUBLE_SPREAD_DB * apart) / np.float32(20.0))
                    part = pan(sound, where) * gain[:, None] * self.lead_gain
                else:
                    sound = eqd * np.float32(math.sqrt(2.0))
                    part = pan(sound, where) * np.float32(10 ** (level / 20)) * self.lead_gain
            else:
                shift = np.where(f0 > 0,
                                 hold_notes(degree_shift(midi, self.scale, spec["steps"]), midi=midi) + 12 * spec["octaves"],
                                 0.0)
                ratio = 2.0 ** ((shift + cents / 100.0) / 12.0)
                sound = self._sound(ratio, spec["formant"], kept, ms, first, last, lead, times, f0, held,
                                    spec.get("keep_tone", False), low=bool(spec.get("low")))
                part = pan(sound, where) * np.float32(10 ** (level / 20)) * self.lead_gain
            bus += part
            if keep:
                keep(name, part)
        # The written lines: each note sung at its written pitch, set apart like a stack of chosen voices.
        lines = sorted({note["voice"] for note in self.written})
        mix = self.request.get("voices", {}).get(WRITTEN) or {}
        level = float(mix.get("level_db", WRITTEN_MIX["level_db"]))
        where = float(mix.get("pan", WRITTEN_MIX["pan"])) / 100.0
        for number, line in enumerate(lines):
            if say:
                say(0.8, "Singing the harmony")
            moved, kept = writtenharmony.shifts(self.written, line, self.sung_midi)
            used = max(used, len(kept))
            kept = [(a - offset, b - offset) for a, b in kept if b > offset and a < offset + n / rate]
            if not kept:
                continue
            ms, cents = SPREAD[len(lines)][number]
            ratio = 2.0 ** ((moved[first:last] + cents / 100.0) / 12.0)
            up = float(np.mean(moved[moved != 0])) if np.any(moved) else 0.0
            tone = True if up > KEEP_TONE_ABOVE else ("low" if up < -KEEP_TONE_ABOVE else False)
            sound = self._sound(ratio, 1.04 if up > 0 else 0.96, kept, ms, first, last, lead, times, f0, held,
                                tone, low=up < 0)
            factor, under = (1.0, -1.0, 0.0)[number], (1.0 if number == 2 else 0.0)
            part = pan(sound, where * factor) * np.float32(10 ** ((level - under) / 20)) * self.lead_gain
            bus += part
            if keep:
                keep(f"lane-{number + 1}", part)
        return bus, used


    def _sound(self, ratio, formant, kept, ms, first, last, lead, times, f0, held, tone=False,
               low: bool = False) -> np.ndarray:
        """One voice, before its level and pan: the lead retuned by `ratio` over its kept phrases, with clamped
        cepstral tone correction on wide intervals (`tone`: True for wide upward, 'low' for wide downward), shaped
        (voice_eq, with a lower cutoff for downward voices) and set back `ms`.  Remembered by what it is made from
        (SHIFTED), so an audition asked for again with another level, pan or voice beside it does not retune it again."""
        n, rate = len(lead), self.rate
        key = None
        if self.vocal_key:
            key = (self.vocal_key, rate, first, last, hashlib.sha1(np.ascontiguousarray(ratio).tobytes()).hexdigest(),
                   tuple(kept), formant, ms, tone, low)
            with _KEPT_LOCK:
                hit = _SHIFTED.get(key)
                if hit is not None:
                    _SHIFTED.move_to_end(key)
                    return hit
        copy = retune(lead, rate, times, f0, ratio, formant, active=_reach(kept))
        uses_signalsmith = _stream is not None or _stretch is not None
        if uses_signalsmith:
            if tone is True:
                copy = keep_formants(lead, copy, rate, strength=0.8, limit_db=9.0)
            elif tone == "low":
                copy = keep_formants(lead, copy, rate, strength=0.5, limit_db=6.0)
            mask = phrase_mask(kept, n, rate)
        else:
            mask = mask_for(kept, times, held, n, rate)
        low_cut = VOICE_LOW_CUT_LOW if low else VOICE_LOW_CUT
        sound = delay(voice_eq(copy * mask, rate, shelf=(tone is True), low_cut=low_cut), ms, rate)
        if key:
            _remember(_SHIFTED, key, sound, SHIFTED_KEPT)
        return sound

def _guarded(mix: np.ndarray, what: str) -> np.ndarray:
    peak = float(np.max(np.abs(mix))) if len(mix) else 0.0
    if peak > 0.999:
        mix *= np.float32(0.999 / peak)
        log.warning("Vocal harmony for %s would clip: the mix is %.1f dB quieter", what, 20 * math.log10(peak / 0.999))
    return mix


def make(dry: Path, vocal: Path, dest: Path, abc: str | None, request: dict, rate: int, bits: int = 16,
         progress=None, windows: list[tuple[int, float, float]] | None = None) -> dict:
    """The take `dry` with harmony voices made from its separated `vocal`, written to `dest`.  Returns what was
    done, for the log."""
    started = time.time()

    def say(frac: float, label: str) -> None:
        if progress:
            progress(frac, label)

    say(0.05, label="Reading the take")
    song, voc = read_audio(dry, rate), read_audio(vocal, rate)
    say(0.15, label="Following the sung pitch")
    sung = _Sung(song, voc, rate, abc, request, vocal, windows=windows)
    bus, used = sung.voices(say=say)
    if not (sung.names or sung.written) or not np.any(bus):
        raise HarmonyError("nothing is sung in the sections chosen, so there is nothing to harmonise")
    say(0.85, label="Mixing")
    write_audio(dest, _guarded(sung.song + room(bus, rate), dest.name), rate, bits)
    say(1.0, label="Done")
    lost = lost_spans(sung.times, sung.dropped, [(a, b) for a, b, _ in sung.spans]
                      + [(note["start"], note["end"]) for note in sung.written])
    return {"voices": sung.names + ([WRITTEN] if sung.written else []), "phrases": used, "key": sung.key_from,
            "seconds": round(time.time() - started, 1),
            "lost": lost, "fixed": sung.fixed}


def stems(dry: Path, vocal: Path, played: Path, abc: str | None, request: dict, rate: int, work: Path,
          say=None, windows: list[tuple[int, float, float]] | None = None) -> tuple[list[tuple[str, Path]], Path | None]:
    """A harmony take as stems (#90): each harmony voice on its own, dry, and the take before its harmony, so the
    lead can be separated with none of the harmony in it; where the harmonies have a room (ROOM_WET), the room of all
    of them as one more, "room".  Each is made as `make` made it, then given the one gain that turns their mix into
    the take as it plays (`played`: kept from clipping, and normalised if it was).  Written to `work` as 32-bit float
    WAVs: the voices by name ("third_above", "lane-1"), in the order they are mixed, and the take before harmony as
    "before.wav", which is None where there is no harmony to take out."""
    def step(frac: float) -> None:
        if say:
            say(frac, "Singing the harmony")

    song, voc = read_audio(dry, rate), read_audio(vocal, rate)
    sung = _Sung(song, voc, rate, abc, request, vocal, windows=windows)
    raw: list[tuple[str, Path]] = []

    def keep(name: str, part: np.ndarray) -> None:
        if np.any(part):
            path = work / f"raw-{len(raw)}.npy"
            np.save(path, part)
            raw.append((name, path))

    bus, _ = sung.voices(say=lambda frac, label: step(frac * 0.8), keep=keep)
    if not raw:
        return [], None
    wet = room(bus, rate)
    mix = sung.song + wet
    take = read_audio(played, rate)
    n = min(len(take), len(mix))
    loud = float(np.sqrt(np.mean(np.square(mix[:n], dtype=np.float64))))
    gain = float(np.sqrt(np.mean(np.square(take[:n], dtype=np.float64)))) / loud if loud > 0 else 1.0
    wet -= bus
    out: list[tuple[str, Path]] = []
    for number, (name, path) in enumerate(raw + ([("room", None)] if np.any(wet) else [])):
        step(0.8 + 0.15 * number / (len(raw) + 1))
        part = np.zeros_like(song)
        voice = (wet if path is None else np.load(path)) * np.float32(gain)
        part[:len(voice)] = voice[:len(part)]
        if path is not None:
            path.unlink(missing_ok=True)
        dest = work / f"{name}.wav"
        _write_float(dest, part, rate)
        out.append((name, dest))
    before = work / "before.wav"
    _write_float(before, sung.song * np.float32(gain), rate)
    step(1.0)
    return out, before


def _write_float(path: Path, data: np.ndarray, rate: int) -> None:
    """Stereo float32 samples to a 32-bit float WAV, which nothing louder than full scale is clipped in."""
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(rate), "-ac", str(data.shape[1]), "-i", "-",
           "-c:a", "pcm_f32le", str(path)]
    done = subprocess.run(cmd, input=np.ascontiguousarray(data, dtype=np.float32).tobytes(), capture_output=True, timeout=600)
    if done.returncode != 0:
        raise HarmonyError("could not write " + path.name + ": " + done.stderr.decode("utf-8", "replace")[-300:])


def lost_where(lost: list[tuple[float, float]]) -> str | None:
    """Where the harmony was left out, the line not followed there, for the take's card: "0:35, 0:40"."""
    if not lost:
        return None
    marks = [f"{int(a // 60)}:{int(a % 60):02d}" for a, _ in lost[:8]]
    return ", ".join(marks) + (", …" if len(lost) > 8 else "")


def lost_words(stats: dict) -> str:
    """For the log: how much of the pitch was put right, and how much left out."""
    seconds = sum(b - a for a, b in stats.get("lost") or [])
    return f"; pitch slips put right on {stats.get('fixed', 0)} frames, harmony left out for {seconds:.1f} s where the line was lost"


AUDITION_BEFORE, AUDITION_AFTER = 1.0, 1.5     # seconds of the take heard around an auditioned section


def _audition_window(dry: Path, vocal: Path, abc: str | None, request: dict, section: str, rate: int,
                     windows: list[tuple[int, float, float]] | None = None):
    song, voc = read_audio_kept(dry, rate), read_audio_kept(vocal, rate)
    sung = _Sung(song, voc, rate, abc, request, vocal, windows=windows)
    sung.vocal_key = _file_key(vocal)
    written = int(section) in sung.written_sections
    span_voices = request["sections"].get(section) or ([WRITTEN] if written else ["_dry"])
    picked = wanted_spans(abc, {section: span_voices}, sung.n / rate, windows=windows)
    if not picked:
        raise HarmonyError("there is no such section in this take's score")
    a, b, _ = picked[0]
    kept = kept_phrases(sung.sung, [(a, b)])
    if kept:
        start_ref, end_ref = kept[0][0], kept[-1][1]
        lead_start = max(0.0, min(a, start_ref) - AUDITION_BEFORE)
        prev_end = max((pe for _, pe in sung.sung if pe < start_ref - 1e-6), default=None)
        if prev_end is not None and prev_end < start_ref - 0.15:
            lead_start = max(lead_start, min(start_ref - 0.1, prev_end + 0.1))
        next_start = min((ps for ps, _ in sung.sung if ps > end_ref + 1e-6), default=None)
        if next_start is not None:
            tail_end = min(end_ref + AUDITION_AFTER, max(end_ref + 0.15, next_start - 0.1))
        else:
            tail_end = max(b, end_ref) + AUDITION_AFTER
    else:
        lead_start = max(0.0, a - AUDITION_BEFORE)
        tail_end = b + AUDITION_AFTER
    first = max(0, int(lead_start / HOP))
    last = int(math.ceil(min(sung.n / rate, tail_end) / HOP))
    return sung, first, last


def _edges(n: int, rate: int) -> np.ndarray:
    """An audition faded in and out over its first and last 50 ms."""
    gain = np.ones(n, np.float32)
    edge = min(n // 2, int(0.05 * rate))
    if edge:
        ramp = np.linspace(0.0, 1.0, edge, dtype=np.float32)
        gain[:edge], gain[-edge:] = ramp, ramp[::-1]
    return gain


def audition_dry(dry: Path, abc: str | None, section: str, rate: int) -> tuple[np.ndarray, float]:
    """One section of the original take without harmony, when the vocal has not been separated yet."""
    song = read_audio_kept(dry, rate)
    picked = wanted_spans(abc, {section: ["_dry"]}, len(song) / rate)
    if not picked:
        raise HarmonyError("there is no such section in this take's score")
    a, b, _ = picked[0]
    hop = int(round(rate * HOP))
    first = max(0, int(max(0.0, a - AUDITION_BEFORE) / HOP))
    last = int(math.ceil(min(len(song) / rate, b + AUDITION_AFTER) / HOP))
    mix = song[first * hop:min(len(song), last * hop)].copy()
    if len(mix) == 0:
        raise HarmonyError("nothing to play in this section")
    mix *= _edges(len(mix), rate)[:, None]
    return _guarded(mix, "an audition"), first * HOP


def audition(dry: Path, vocal: Path, abc: str | None, request: dict, section: str, rate: int,
             windows: list[tuple[int, float, float]] | None = None) -> tuple[np.ndarray, float]:
    """One section of the take with its harmony, as `make` would mix it (the whole request is given, so each voice is
    set apart as it will be), or dry without harmony when none is chosen on this section, a little of the take either
    side: (stereo samples, where they start in seconds)."""
    sung, first, last = _audition_window(dry, vocal, abc, request, section, rate, windows=windows)
    hop = int(round(rate * HOP))
    has_harmony = bool(request["sections"].get(section) or int(section) in sung.written_sections)
    if has_harmony:
        bus, _ = sung.voices(first, last)
        if not np.any(bus):
            raise HarmonyError("nothing is sung in this section, so there is nothing to harmonise")
        mix = sung.song[first * hop:first * hop + len(bus)] + room(bus, rate)
    else:
        raw_song = read_audio_kept(dry, rate)
        mix = raw_song[first * hop:min(sung.n, last * hop)].copy()
        if len(mix) == 0:
            raise HarmonyError("nothing to play in this section")
    mix *= _edges(len(mix), rate)[:, None]
    return _guarded(mix, "an audition"), first * HOP

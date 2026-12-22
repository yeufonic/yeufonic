"""The two job lanes: the GPU lane (transcribe, plan, render) driven through the
engine, and the CPU lane for stems.  Both run in this process."""
from __future__ import annotations

import asyncio
import collections
import contextlib
import json
import logging
import math
import os
import re
import shutil
import subprocess
import tempfile
import threading
import time
import uuid
from pathlib import Path

import httpx

from . import animation, artwork, clicktrack, config, engine_cpp, forced_align, harmonywords, identities, instrumental, library, llm, loras, lyrics, persona, score, stems, storage, trainsize, transpose, vocalharmony, voices, writtenharmony
from .db import JAM_SPACE, bump_average, execute, get_setting, one, rows
from .engine import OUT_OF_MEMORY, Engine, load_template
from .library import (audio_duration, ensure_peaks, fade_out_end, loudness, inside, normal_target, normalise, normalised_path, original_path,
                      read_flac_streaminfo, remove_tree, rendered_path, take_audio_path, vocal_path, write_take_note)

personas = identities

log = logging.getLogger("yue2.jobs")

ENGINE = engine_cpp.make_engine(config.ENGINE_URL, config.ENGINE_KIND)
QUEUE: "asyncio.Queue[dict]" = asyncio.Queue()
# Stems get their own lane.  Renders run on the GPU and stems on the CPU, so a
# three minute separation must never sit in front of a render.
STEM_QUEUE: "asyncio.Queue[dict]" = asyncio.Queue()
CURRENT: dict = {}
CURRENT_STEMS: dict = {}
# Ids whose running job was cancelled.  The job notices and stops.
CANCELLED: set[str] = set()
# Renders tried once more because they ended well before their score (in memory:
# a restart forgets, and at worst a take gets a second retry).
RETRIED_EARLY: set[str] = set()
# Plans written once more because the first came out unreadable or runaway (in memory,
# as above).
RETRIED_PLANS: set[str] = set()
# Identity songs being copied in and having their vocal separated, on the CPU.
IDENTITY_QUEUE: "asyncio.Queue[dict]" = asyncio.Queue()
# Corpus songs whose running GPU step was stopped: it goes back to not started, not failed.
STOPPED_SONGS: set[str] = set()
CURRENT_IDENTITY: dict = {}
# GPU steps for an identity song.  Copying in, the vocal and the lyrics run on the CPU.
IDENTITY_FIELDS = {
    "identity_score": "score_state", "identity_style": "style_state",
    "persona_score": "score_state", "persona_style": "style_state",
}
PERSONA_QUEUE = IDENTITY_QUEUE
CURRENT_PERSONA = CURRENT_IDENTITY
PERSONA_FIELDS = IDENTITY_FIELDS
# Lyric drafts, by id.  Kept in memory only: a draft is copied into the form as soon
# as it lands, so nothing is lost when the app restarts.
LYRICS: dict[str, dict] = {}
LYRICS_KEEP = 3600   # seconds a finished draft stays readable
# Style drafts, by id.  Kept in memory only, like lyric drafts.
STYLE_DRAFTS: dict[str, dict] = {}
# External LLM style expansions run beside the GPU lane so a render never holds them up.
_STYLE_TASKS: dict[str, asyncio.Task] = {}


# ------------------------------------------------------------------- templates
def build_transcribe_graph(engine_file: str, mode: str = "full") -> dict:
    graph = load_template("transcribe.json")
    graph["1"]["inputs"]["audio"] = engine_file
    graph["3"]["inputs"]["mode"] = mode
    return graph


def transcribe_mode(source: dict) -> str:
    """How a recording is transcribed.  A tune recorded here (hummed, sung or played a note at a
    time) has no accompaniment, so the chords "full" writes for it are guesses, and a song made
    from it would hold them in every chorus: melody only leaves the harmony to the planner."""
    return "melody" if source.get("origin") == "recording" else "full"


# The ABC sampler settings behind the "plan variety" control.
# The vendor default is temperature 0.7 with a repetition penalty of 1.005, which
# lets a four-bar loop repeat for a whole song. A higher penalty pushes back on that.
# The penalty hits every token, bar lines and voice headers included, so too much of
# it breaks the score: wild used to be 1.25 / 1.18 and broke 6 of 6 test plans.
# 1.15 / 1.08 kept every test plan readable and still varies more than bold.
# How freely the planner writes.  The repetition penalty is the lever: it pushes against
# every recently used token, chords and melody notes alike, so a strong one keeps the plan
# moving to new chords and new registers.  Temperature matters little between 0.55 and 1.0.
# Measured on plans alone, 8 per step: from calm to bold the chord vocabulary grows about
# threefold while the melody stays within two octaves; at 1.08 it spans five and jumps
# register between sections, and wild changes key.
PLAN_VARIETY = {
    "calm": {"temperature": 0.55, "repetition_penalty": 1.0},
    "normal": {"temperature": 0.7, "repetition_penalty": 1.005},
    "lively": {"temperature": 0.85, "repetition_penalty": 1.02},
    "bold": {"temperature": 1.0, "repetition_penalty": 1.03},
    "quirky": {"temperature": 1.0, "repetition_penalty": 1.08},
    "wild": {"temperature": 1.15, "repetition_penalty": 1.08},
}


# The Harmony control.  Each step is a setting of the yue2_harmony node, measured
# against the stock planner on the same lyrics and seeds, on indie pop and on
# minor-key rock (see the README).  Every step caps a held root at 8 bars: without
# the cap, Colourful sat on one chord for 30 bars on rock.
#   Familiar     the stock planner: often one four-chord loop for the whole song
#   Varied       recently used chords are discouraged by their exact spelling
#   Colourful    the same, harder: verse and chorus part ways, richer chords
#   Adventurous  recently used roots are discouraged, so the harmony has to move;
#                borrowed chords appear
#   Outside      adventurous, plus a pull towards roots outside the key
# A song sung with no score: no plan is written, and the music stage composes as it sings.  Stored as the take's
# mode beside "full" and "melody"; a song only (a cover is its recording's score, an instrumental needs one).
NO_SCORE = "off"

HARMONY_NODE = "YuE2GenerateABCHarmony"
METERS = ("4/4", "2/4", "3/4", "6/8")   # what a plan can be held to (Advanced → Time signature); 5/4, 7/4, 9/8, 12/8 never held
HARMONY_STEPS = ["Familiar", "Varied", "Colourful", "Adventurous", "Outside"]
HARMONY_OFF = {"chord_identity": "root", "chord_strength": 0.0, "chord_window": 16, "hold_limit": 8,
               "outside_bonus": 0.0, "outside_limit": 0.25, "section_strength": 0.0, "section_open": 4}
# From Colourful up, a section may not open the way the one before it did (see the node).
SECTION_STRENGTH = 8.0
HARMONY = {
    1: {"chord_identity": "spelling", "chord_strength": 8.0},
    2: {"chord_identity": "spelling", "chord_strength": 16.0, "section_strength": SECTION_STRENGTH},
    3: {"chord_identity": "root", "chord_strength": 32.0, "section_strength": SECTION_STRENGTH},
    4: {"chord_identity": "root", "chord_strength": 32.0, "outside_bonus": 3.0, "section_strength": SECTION_STRENGTH},
}


# How the render reads the score: the music sampler's settings, one named set each.
# Standard is YuE2's own default.  The names describe the result, not the numbers.
INTERPRETATIONS = {
    "standard": {"temperature": 1.0, "top_p": 0.95, "top_k": 100, "repetition_penalty": 1.2},
    "tight": {"temperature": 0.8},
    "loose": {"temperature": 1.2},
    "settled": {"repetition_penalty": 1.0},
    "restless": {"repetition_penalty": 1.35},
    "wide": {"top_k": 250, "top_p": 0.99},
}
INTERPRETATION_NAMES = {
    "standard": "Standard", "tight": "Tight", "loose": "Loose",
    "settled": "Settled", "restless": "Restless", "wide": "Wide",
}


def interpretation_sampling(name: str | None) -> dict:
    return {**INTERPRETATIONS["standard"], **INTERPRETATIONS.get(name or "standard", {})}


# Sampling values set by hand (Advanced → Sampling, #72): each one given replaces the same value from Plan variety (the
# planner, "plan") or the Interpretation (the music stage, "render"); the rest still come from those.  SAMPLING_LIMITS
# are the usual ranges, which the page flags a value outside of but lets through, for anyone who wants to experiment;
# only what the engine cannot take at all is refused: SAMPLING_HARD, the ComfyUI nodes' own limits (it refuses a
# prompt past them before anything runs; a top_p is a share of the probability, so past 1 it would only mean 1).  A
# value is never changed: it is used as typed, or refused with the reason.
SAMPLING_LIMITS = {"temperature": (0.1, 2.0, float), "top_p": (0.1, 1.0, float), "top_k": (1, 500, int),
                   "repetition_penalty": (1.0, 2.0, float)}
SAMPLING_HARD = {"temperature": (0.01, 5.0), "top_p": (0.01, 1.0), "top_k": (1, 32768), "repetition_penalty": (0.01, 10.0)}
SAMPLING_STAGES = ("plan", "render")
# What every plan takes besides Plan variety's two (templates/song_plan.json).
PLAN_SAMPLING_BASE = {"top_p": 0.9, "top_k": 30}


def sampling_presets() -> dict:
    """Each preset's four values, and the limits, for the page: the Sampling boxes show the preset's value greyed."""
    return {
        "plan": {name: {**PLAN_SAMPLING_BASE, **values} for name, values in PLAN_VARIETY.items()},
        "render": {name: interpretation_sampling(name) for name in INTERPRETATIONS},
        "limits": {key: [low, high] for key, (low, high, _kind) in SAMPLING_LIMITS.items()},
        "hard": {key: [low, high] for key, (low, high) in SAMPLING_HARD.items()},
    }


def clean_sampling(value) -> dict | None:
    """A take's sampling values as kept, from the page's object or the column's JSON: only the stages and values
    given, each checked.  None when nothing is set.  Raises ValueError, in words for the person, for a value the
    sampler cannot take; one merely outside the usual range is kept as it is."""
    if value is None or value == "" or value == {}:
        return None
    if isinstance(value, str):
        try:
            value = json.loads(value)
        except ValueError:
            raise ValueError("the sampling values are not readable") from None
    if not isinstance(value, dict):
        raise ValueError("the sampling values are not readable")
    out = {}
    for stage in SAMPLING_STAGES:
        given = value.get(stage)
        if given is None:
            continue
        if not isinstance(given, dict):
            raise ValueError("the sampling values are not readable")
        kept = {}
        for key, (low, high, kind) in SAMPLING_LIMITS.items():
            raw = given.get(key)
            if raw is None or raw == "":
                continue
            if isinstance(raw, bool):
                raise ValueError(f"{key} must be a number")
            try:
                number = float(raw)
            except (TypeError, ValueError):
                raise ValueError(f"{key} must be a number") from None
            if kind is int:
                if number != int(number):
                    raise ValueError(f"{key} must be a whole number")
                number = int(number)
            low, high = SAMPLING_HARD[key]
            if not low <= number <= high:
                raise ValueError(f"{key} must be between {low:g} and {high:g}")
            kept[key] = number
        if kept:
            out[stage] = kept
    return out or None


def sampling_of(take: dict, stage: str) -> dict:
    """The values set by hand for one stage of a take, {} for none."""
    try:
        return (clean_sampling(take.get("sampling")) or {}).get(stage, {})
    except ValueError:
        return {}


# The Advanced settings a log line names when a take has them changed: (column, label, default).  Diffusion steps,
# Follow the style/CFG and Sampling have places of their own in the lines.
_CUSTOM = (("avoid", "avoid", None), ("target_key", "key lock", None), ("target_bpm", "tempo lock", None),
           ("target_meter", "time signature", None), ("max_abc_tokens", "score token cap", 8192),
           ("chord_hold_limit", "chord hold limit", 8), ("chord_outside_bonus", "outside harmony bonus", 0.0),
           ("chord_sections", "sections open differently", None), ("follow_structure", "follow the structure", None),
           ("voice_cues", "voice cues", 1), ("target_lufs", "target loudness", None), ("fade_out_seconds", "outro fade", 3.0))


def custom_said(take: dict) -> str:
    """Every Advanced setting the take has away from its default, for the log line that starts its plan or render, so
    the log says what a take was made with beyond the presets."""
    said = []
    for column, label, default in _CUSTOM:
        value = take.get(column)
        if value is None or value == "" or value == default:
            continue
        if column == "follow_structure" and not value:
            continue
        if column == "chord_sections":
            value = "always" if value else "never"
        elif column == "voice_cues":
            value = "off"
        elif column == "target_lufs" and float(value) == -14.0:
            continue
        said.append(f"{label}={value}")
    return ", custom: " + "; ".join(said) if said else ""


def sampling_said(take: dict, stage: str) -> str:
    """The values set by hand, as a log line gives them.  A render's line also names planner values a cover was given,
    which do nothing there: a cover plays its recording's score, and nothing is planned."""
    given = sampling_of(take, stage)
    said = ", sampling " + " ".join(f"{k}={v:g}" for k, v in given.items()) if given else ""
    if stage == "render" and take.get("kind") == "cover" and sampling_of(take, "plan"):
        said += ", planner sampling set but not used (a cover plays its recording's score)"
    return said


def feel_strength(take: dict) -> float:
    return instrumental.FEELS.get(take.get("feel") or "steady", instrumental.FEELS["steady"])


KEY_IN_STYLE = re.compile(r"(?i)\bkey of\s+[A-G][#b]?(?:\s*(?:major|minor|maj|min)|m)?(?![a-z#])")
BPM_IN_STYLE = re.compile(r"(?i)\b\d{2,3}\s*bpm\b")


def key_phrase(key: str) -> str:
    """A key as the planner's training captions say it: 'key of C# minor', not 'Cm'.  A key lock names only the
    note (the planner cannot be asked for a mode, so the plan keeps its own), and so does the phrase: 'key of C#'."""
    found = re.fullmatch(r"\s*([A-Ga-g][#b]?)\s*(m|min|minor|maj|major)?\s*", str(key))
    if not found:
        return f"key of {str(key).strip()}"
    root = found.group(1)[0].upper() + found.group(1)[1:]
    mode = (found.group(2) or "").lower()
    if not mode:
        return f"key of {root}"
    return f"key of {root} {'minor' if mode in ('m', 'min', 'minor') else 'major'}"


def effective_style(style: str, target_key: str | None = None, target_bpm: int | None = None, avoid: str | None = None) -> str:
    """The style the planner and the render read, with the locks said once.  A key or a tempo the
    style already names is replaced, not added to: 'a 104 BPM groove' and '80 BPM' together are
    two instructions, and the planner followed neither."""
    text = (style or "").strip()
    if target_key and str(target_key).strip():
        phrase = key_phrase(target_key)
        text = KEY_IN_STYLE.sub(phrase, text) if KEY_IN_STYLE.search(text) else ", ".join(p for p in (text, phrase) if p)
    if target_bpm:
        phrase = f"{int(target_bpm)} BPM"
        text = BPM_IN_STYLE.sub(phrase, text) if BPM_IN_STYLE.search(text) else ", ".join(p for p in (text, phrase) if p)
    if avoid and str(avoid).strip():
        wanted = str(avoid).strip()
        if wanted.lower() not in text.lower():
            text = ", ".join(p for p in (text, wanted if wanted.lower().startswith("avoid") else f"avoid: {wanted}") if p)
    return text


_NOTE_LENGTH = re.compile(r"(\[[^\]]*\]|[_=^]*[A-Ga-gz][,']*)(\d*)(/*)(\d*)")


def _bar_length(bar: str) -> float | None:
    """A bar's length in the score's unit notes (L:), or None for a bar of rests standing for several (Z4)."""
    bar = re.sub(r'"[^"]*"|![^!]*!', "", bar)
    if re.fullmatch(r"\s*Z\d*\s*", bar):
        return None
    total = 0.0
    for found in _NOTE_LENGTH.finditer(bar):
        top = int(found.group(2)) if found.group(2) else 1
        slashes, under = found.group(3), found.group(4)
        total += top / ((int(under) if under else 2 ** len(slashes)) if slashes else 1)
    return total


def bars_fit(abc: str, meter: str) -> float:
    """The share of the sung voice's bars that are as long as the meter says (1.0 when there are none to count).
    A header can say 5/4 while the planner goes on writing bars of four."""
    unit = re.search(r"^L:\s*1/(\d+)", abc or "", re.M)
    top, under = (int(part) for part in meter.split("/"))
    want = top * (int(unit.group(1)) if unit else 8) / under
    voice, lengths = None, []
    for line in (abc or "").splitlines():
        named = re.match(r"^V:\s*(\S+)", line.strip())
        if named:
            voice = named.group(1)
            continue
        if voice == "Vocal" and line.strip() and not re.match(r"^[A-Za-z]:|%", line.strip()):
            lengths += [n for n in (_bar_length(bar) for bar in re.split(r"\|+", line) if bar.strip()) if n]
    return sum(1 for n in lengths if abs(n - want) < 0.01) / len(lengths) if lengths else 1.0


def meter_written(abc: str) -> str | None:
    """The time signature the sung voice's bars actually make, from their commonest length: '4/4', '7/8'."""
    unit = re.search(r"^L:\s*1/(\d+)", abc or "", re.M)
    per = int(unit.group(1)) if unit else 8
    voice, lengths = None, []
    for line in (abc or "").splitlines():
        named = re.match(r"^V:\s*(\S+)", line.strip())
        if named:
            voice = named.group(1)
            continue
        if voice == "Vocal" and line.strip() and not re.match(r"^[A-Za-z]:|%", line.strip()):
            lengths += [round(n, 3) for n in (_bar_length(bar) for bar in re.split(r"\|+", line) if bar.strip()) if n]
    if not lengths:
        return None
    common = max(set(lengths), key=lengths.count)
    quarters, eighths = common * 4 / per, common * 8 / per
    if abs(quarters - round(quarters)) < 0.01:
        return f"{round(quarters)}/4"
    return f"{round(eighths)}/8" if abs(eighths - round(eighths)) < 0.01 else None


def meter_left(abc: str, meter: str | None) -> bool:
    """Whether a plan held to a time signature left it: an M: line or an inline [M: naming another, or bars that
    for the most part are not the meter's length."""
    if not meter:
        return False
    if any(found != meter for found in re.findall(r"(?:^|\[)M:\s*(\d+/\d+)", abc or "", re.M)):
        return True
    return bars_fit(abc, meter) < 0.6


def build_plan_graph(take: dict) -> dict:
    """Write a score plan from the style and lyrics alone. No recording involved."""
    graph = load_template("song_plan.json")
    graph["1"]["inputs"]["ckpt_name"] = config.CHECKPOINT
    node = graph["2"]["inputs"]
    node["style"] = effective_style(take["style"], target_key=take.get("target_key"),
                                    target_bpm=take.get("target_bpm"), avoid=take.get("avoid"))
    node["lyrics"] = take["lyrics"]
    node["seed"] = int(take["seed"])
    node["mode"] = "full"
    node["max_abc_tokens"] = int(take.get("max_abc_tokens") or 8192)
    variety = PLAN_VARIETY.get(take.get("variety") or "normal", PLAN_VARIETY["normal"])
    node["temperature"] = variety["temperature"]
    node["repetition_penalty"] = variety["repetition_penalty"]
    node.update(sampling_of(take, "plan"))
    step = int(take.get("harmony") or 0)
    hold_limit = int(take["chord_hold_limit"]) if take.get("chord_hold_limit") is not None else 8
    outside_bonus = float(take["chord_outside_bonus"]) if take.get("chord_outside_bonus") is not None else 0.0
    sections = take.get("chord_sections")      # None follows the step; 1 forces sections to open differently, 0 does not
    hook = take.get("hook_abc") or ""
    follow = lyrics.plan_names(take.get("lyrics") or "") if take.get("follow_structure") and (take.get("kind") == "song" or hook) else []
    # An instrumental's structure is its own choice of sections (Sections or Timed sections), not words: the plan writes
    # those sections, in that order and no others, as a song's does with Follow this structure exactly.  Left to
    # itself the planner wrote its own shape, often a fraction of a long structure (6 sections of 23).
    if not follow and take.get("kind") == "instrumental" and not hook and not take.get("source_id"):
        follow = lyrics.structure_names(take.get("lyrics") or "")
        follow = follow if len(follow) >= 2 else []
    # A time signature asked for (Advanced → Time): the score is made to open with its M: line, which the planner
    # then keeps to.  It knows 4/4, 3/4 and 6/8 well enough for that; a recorded tune brings a header of its own.
    meter = take.get("target_meter") if take.get("target_meter") in METERS else None
    if step in HARMONY or hold_limit != 8 or outside_bonus != 0.0 or sections or follow or hook or meter:
        graph["2"]["class_type"] = HARMONY_NODE
        node.update({**HARMONY_OFF, **HARMONY.get(step, {})})
        if sections is not None:
            node["section_strength"] = SECTION_STRENGTH if sections else 0.0
        if follow:
            node["follow_sections"] = ",".join(follow)
        if meter and not hook:
            node["hook_head"] = f"X:1\nT:\nM:{meter}\n"
            # Held to the head alone, the planner often wrote M:4/4 at the top of the body; an engine whose node
            # can keep the time signature is told to.  Any other is caught after the plan (meter_left).
            if (getattr(ENGINE, "options", None) or {}).get("hold_meter"):
                node["hold_meter"] = True
        if hook:
            # A tune recorded for this song, held in every section of its name (composer.py): the
            # plan opens with the tune's header, through its K: line, and those sections hold its bars.
            split = re.search(r"^K:.*\n", hook, re.M)
            if split:
                node.update({"hook_head": hook[:split.end()], "hook_body": hook[split.end():],
                             "hook_section": take.get("hook_section") or "chorus"})
        if take.get("chord_hold_limit") is not None:
            node["hold_limit"] = hold_limit
        if take.get("chord_outside_bonus") is not None and (step != 4 or outside_bonus != 0.0):
            node["outside_bonus"] = outside_bonus
    if take.get("kind") == "instrumental":
        instrumental.with_lora(graph, "1", config.INSTRUMENTAL_LORA, ("2",), feel_strength(take))
    style_lora = take.get("style_lora")
    if style_lora:
        with_plan_lora(graph, "1", style_lora, ("2",), float(take.get("style_lora_clip") or 0.0))
    voice_lora = take.get("voice_lora")
    voice_clip = float(take.get("voice_lora_clip") or 0.0)
    if voice_lora and voice_clip and voice_lora != style_lora:
        with_plan_lora(graph, "1", voice_lora, ("2",), voice_clip, node_id="22")
    return graph


def with_plan_lora(graph: dict, loader: str, lora: str, text_nodes: tuple[str, ...],
                   strength_clip: float = 1.0, node_id: str = "21") -> dict:
    """Put a style LoRA in front of the planner, where its planner half does its
    work: the plan is written in its own run, before any audio exists.

    It chains onto whatever already feeds those text nodes rather than replacing
    it, so an instrumental keeps its own LoRA and gains this one."""
    upstream = graph[text_nodes[0]]["inputs"].get("clip") or [loader, 1]
    graph[node_id] = {"class_type": "LoraLoader", "inputs": {
        "model": [loader, 0], "clip": upstream, "lora_name": lora,
        "strength_model": 0.0, "strength_clip": strength_clip}}
    for node in text_nodes:
        graph[node]["inputs"]["clip"] = [node_id, 1]
    return graph


def with_render_lora(graph: dict, node_id: str, lora: str, loader: str = "10", strength_model: float = 1.0, strength_clip: float = 0.0) -> dict:
    """Put a LoRA into the render: its sound half before KSampler, and, when
    strength_clip is above 0, its planner half before YuE2GenerateMusic.

    A render has two language-model steps, not one.  The plan writes the score;
    then YuE2GenerateMusic reads that score and writes the music tokens the
    decoder turns into audio.  A LoRA's planner half belongs in both.  It used to
    reach only the first, because strength_clip was set here and its output was
    never connected, so the render wrote its music tokens without it.  Measured on
    one take, same score and seed: adding it changed the render almost entirely
    (correlation 0.145, against 1.000 for the same render run twice).

    Both halves chain onto what is already there, as the model side always has,
    so an instrumental keeps its own LoRA and gains this one.  At strength_clip 0
    the text side is left exactly as it was."""
    current_model = graph["14"]["inputs"]["model"]
    wire_clip = strength_clip > 0
    graph[node_id] = {
        "class_type": "LoraLoader",
        "inputs": {
            "model": current_model,
            "clip": (graph["11"]["inputs"].get("clip") or [loader, 1]) if wire_clip else [loader, 1],
            "lora_name": lora,
            "strength_model": strength_model,
            "strength_clip": strength_clip,
        },
    }
    graph["14"]["inputs"]["model"] = [node_id, 0]
    if wire_clip:
        graph["11"]["inputs"]["clip"] = [node_id, 1]
    return graph


def with_realaudio_lora(graph: dict, loader: str = "10", lora: str | None = None, strength: float = 1.0) -> dict:
    """Put the Realaudio decoder LoRA between the checkpoint and KSampler. The text/CLIP
    side is left alone (strength 0.0), so the ABC planner and language model are untouched."""
    lora_name = lora or config.REAL_AUDIO_LORA
    return with_render_lora(graph, "25", lora_name, loader=loader, strength_model=strength, strength_clip=0.0)


def with_style_lora(graph: dict, lora: str, loader: str = "10",
                    strength_model: float = 1.0, strength_clip: float = 1.0) -> dict:
    """Put a style LoRA from elsewhere between the checkpoint and KSampler.

    Unlike the app's own two, both strengths are the caller's to set.  A style
    LoRA usually holds both halves, and the planner half is the one that changes
    what is written, so switching it off quietly is the wrong default."""
    return with_render_lora(graph, "27", lora, loader=loader,
                            strength_model=strength_model, strength_clip=strength_clip)


def with_identity_lora(graph: dict, lora: str, loader: str = "10", strength: float = 1.0,
                       strength_clip: float = 0.0) -> dict:
    """Put the Identity voice LoRA between the checkpoint (or upstream LoRA) and KSampler.

    The voice lives in the decoder half, which is what `strength` sets and what
    this has always applied.  An Identity trained by the FS_Audio pipeline also
    holds a planner half — how that singer writes, not how they sound — and
    `strength_clip` is that, off unless asked for."""
    return with_render_lora(graph, "26", lora, loader=loader, strength_model=strength,
                            strength_clip=strength_clip)


with_persona_lora = with_identity_lora


def with_peak_guard(graph: dict, ceiling_db: float | None = None) -> dict:
    """The engine's peak guard between the decode and the save.  It works on the floating
    point audio, turns it down around any peak that would clip and leaves the rest alone,
    where the 16-bit save would flatten those peaks."""
    graph["30"] = {"class_type": "Yue2PeakGuard", "inputs": {
        "audio": ["15", 0], "ceiling_db": config.PEAK_CEILING_DB if ceiling_db is None else ceiling_db,
        "window_ms": 8.0}}
    graph["16"]["inputs"]["audio"] = ["30", 0]
    return graph


def lock_tempo(abc: str, bpm) -> str:
    """The score at a locked tempo: every Q: header and inline [Q:...] change says
    `bpm`, and a score with none gets one after its L: line.  No lock, no change."""
    if not bpm or not abc or not abc.strip():
        return abc
    bpm = int(bpm)
    out = re.sub(r"^Q:.*$", f"Q:1/4={bpm}", abc, flags=re.M)
    out = re.sub(r"\[Q:[^\]]*\]", f"[Q:1/4={bpm}]", out)
    if not re.search(r"^Q:", out, re.M):
        lines = out.split("\n")
        at = next((i for i, l in enumerate(lines) if l.strip().startswith("L:")), -1)
        lines.insert(at + 1 if at >= 0 else 1, f"Q:1/4={bpm}")
        out = "\n".join(lines)
    return out


LONG_LYRICS_SECTIONS = 12   # lyrics with this many sections can ask for a song longer than any cap


def _minutes(seconds: float) -> str:
    """A length cap in words: 540 is "9 minutes", 500 is "8 minutes 20 seconds"."""
    whole, rest = divmod(int(round(seconds)), 60)
    return f"{whole} minute{'s' if whole != 1 else ''}" + (f" {rest} seconds" if rest else "")


def cap_for_plan(abc: str, cap: float, typed) -> float | None:
    """The length cap a newly written plan needs, when it is longer than the cap the take has and
    nobody set that cap by hand: the plan's length and ten seconds, rounded up to ten, and never
    over the 900 the engine allows.  The same sum a recording's score sets its cap by.  None when
    the cap stands: it is only ever raised, since a cap is a limit and not a target."""
    if typed:
        return None
    planned = score.estimate(abc)
    if not planned or not planned.get("seconds"):
        return None
    need = min(900.0, float(math.ceil((planned["seconds"] + 10) / 10) * 10))
    return need if need > float(cap or 0) else None


def voiced(take: dict) -> str:
    """The take's score with its vocal line where the lyrics' voice cues ask, when the take keeps
    to them: a man's lines written low, a woman's an octave higher, both as octave pairs.  Done
    again before every render, since the words or the score may have changed since the plan; a
    score already as cued comes back as it is."""
    abc = take.get("abc") or ""
    if not take.get("voice_cues") or take.get("kind") == "instrumental" or take.get("karaoke") or not abc.strip():
        return abc
    try:
        fitted, summary = voices.fit(abc, take.get("lyrics") or "")
    except Exception as exc:  # noqa: BLE001  a score it cannot read is sung as it stands
        log.warning("Voice cues for '%s': the score could not be fitted (%s)", take.get("title") or take.get("id"), exc)
        return abc
    if summary and summary.get("changed"):
        log.info("Voice cues for '%s': %s", take.get("title") or take.get("id"), voices.describe(summary))
    return fitted


def cfg_said(take: dict) -> str:
    """Follow the style as a render's log line gives it: the value sent, or the engine's own (1.0 with a score, 1.01
    with none), which neither engine logs for ComfyUI."""
    own = "1.01" if take.get("mode") == NO_SCORE else "1.0"
    cfg = take.get("cfg_scale")
    if cfg is None:
        return f"cfg={own} (the engine's own)"
    if not (getattr(ENGINE, "options", None) or {}).get("cfg"):
        return f"cfg={own} (the engine's own: {cfg:g} was asked for, and this engine has no such input)"
    return f"cfg={cfg:g}"


def context_room(take: dict, planned: dict | None = None) -> float | None:
    """On yue2.cpp with a context too small for this take's song (a compact or low-VRAM model), the seconds of music
    it has room for; None when the song fits, or on ComfyUI, whose context is not shared with the score this way.
    The song is the score's length, or the length cap when that is shorter."""
    context = getattr(ENGINE, "context", None)
    abc = take.get("abc") or ""
    if not callable(context) or not abc.strip() or take.get("mode") == NO_SCORE or context() >= engine_cpp.CONTEXT:
        return None
    if planned is None:
        planned = score.estimate(abc)
    if not planned:
        return None
    cap = float(take.get("max_duration") or 0)
    wanted = min(planned["seconds"], cap) if cap else planned["seconds"]
    style = effective_style(take.get("style") or "", target_key=take.get("target_key"), target_bpm=take.get("target_bpm"),
                            avoid=take.get("avoid"))
    room = engine_cpp.music_room_seconds(style, take.get("lyrics") or "", abc, context=context())
    return round(room) if room < wanted - 5 else None


def build_render_graph(take: dict) -> dict:
    graph = load_template("render.json")
    graph["10"]["inputs"]["ckpt_name"] = config.CHECKPOINT
    node = graph["11"]["inputs"]
    node.update(interpretation_sampling(take.get("interpretation")))
    node.update(sampling_of(take, "render"))
    node["style"] = effective_style(take["style"], target_key=take.get("target_key"),
                                    target_bpm=take.get("target_bpm"), avoid=take.get("avoid"))
    node["lyrics"] = take["lyrics"]
    # Strip embedded w: lyric lines from ABC before sending to YuE2.
    # The UI uses w: lines for piano roll display, but YuE2's language model
    # expects standard score notation and gets token pollution from w: lines.
    abc_raw = take["abc"] or ""
    abc_clean = "\n".join(
        line for line in abc_raw.splitlines()
        if not line.strip().startswith(("w:", "W:"))
    )
    # The Harmony lane is sung afterwards, from the take's own vocal (writtenharmony): the engine never sees it.
    abc_clean = writtenharmony.without(abc_clean)
    node["abc"] = lock_tempo(abc_clean, take.get("target_bpm"))
    node["seed"] = int(take["seed"])
    node["mode"] = take["mode"]
    if take["mode"] == NO_SCORE:
        # Sung with no score: YuE2 composes as it sings.  Both engines take an empty score as that (ComfyUI's
        # node calls it "off"); its own mode stays one the node lists.  A score the take still holds is kept,
        # unsent, for when it is rendered with one again.
        node["abc"] = ""
        node["mode"] = "full"
    if take.get("cfg_scale") is not None and (getattr(ENGINE, "options", None) or {}).get("cfg"):
        node["cfg_scale"] = float(take["cfg_scale"])
    node["max_duration"] = float(take.get("max_duration") or 360)
    # The notes come from the seed on node 11; the noise the decoder shapes into sound
    # comes from this one.  A sound seed of its own draws a new voice over the same notes.
    graph["14"]["inputs"]["seed"] = int(take.get("sound_seed") or take["seed"])
    graph["14"]["inputs"]["steps"] = int(take.get("sampler_steps") or 32)
    # A prefix unique to this run.  ComfyUI caches an output node whose inputs have
    # not changed and answers with the file it saved last time, which the app has
    # already taken and deleted.  With a new prefix only the save runs again.
    graph["16"]["inputs"]["filename_prefix"] = f"yeufonic/{take['id']}-{int(time.time() * 1000)}"
    # First, because it takes the text side straight from the checkpoint rather than
    # chaining.  Anything added after it chains onto it, the same order the plan
    # graph uses; added last, it silently dropped a style LoRA's planner half.
    karaoke_mode = (take.get("karaoke") or "").strip()
    if karaoke_mode in instrumental.KARAOKE_MODES and node["abc"].strip():
        karaoke_abc = instrumental.karaoke_score(node["abc"], mode=karaoke_mode)
        node["abc"] = karaoke_abc
        node["lyrics"] = instrumental.structure_of(karaoke_abc)
        node["style"] = instrumental.karaoke_style(node["style"])
        node["mode"] = "full"
        if not take.get("cap_typed"):
            est = score.estimate(karaoke_abc)
            if est and est.get("seconds"):
                node["max_duration"] = min(node["max_duration"], max(60.0, round(est["seconds"] + 30.0)))
        instrumental.with_lora(graph, "10", config.INSTRUMENTAL_LORA, ("11",), feel_strength(take))
    elif take.get("kind") == "instrumental":
        node["mode"] = "full"
        instrumental.with_lora(graph, "10", config.INSTRUMENTAL_LORA, ("11",), feel_strength(take))
    if take.get("realaudio"):
        with_realaudio_lora(graph, "10", config.REAL_AUDIO_LORA)
    voice_lora = take.get("voice_lora")
    style_lora = take.get("style_lora")
    # The same file can be reached two ways: as an Identity's voice, which is
    # applied model-side only, and as a style LoRA, which is applied on both.
    # Chaining it twice would double it, so the style picker wins: it is the
    # more explicit of the two, and it carries both strengths.
    if voice_lora and voice_lora != style_lora:
        strength = float(take.get("voice_lora_strength") or 1.0)
        with_identity_lora(graph, voice_lora, loader="10", strength=strength,
                           strength_clip=float(take.get("voice_lora_clip") or 0.0))
    if style_lora:
        with_style_lora(graph, style_lora, loader="10",
                        strength_model=float(take.get("style_lora_model") or 0.0),
                        strength_clip=float(take.get("style_lora_clip") or 0.0))
    if config.PEAK_GUARD and (getattr(ENGINE, "options", None) or {}).get("peak_guard"):
        with_peak_guard(graph)
    # The same decode, the same audio, without ComfyUI's per-sample mask loop, which took longer than the decoding
    # (engine/custom_nodes/yue2_harmony/vae.py).  An engine without the node decodes as before.
    if (getattr(ENGINE, "options", None) or {}).get("quick_vae"):
        graph["15"]["class_type"] = "Yue2VAEDecodeAudioTiled"
    # A persona stands in for the music node: the AR continues from the persona's own tokens and the
    # decoder renders that continuation, so the take comes out in that voice with nothing trained.
    # The persona's own inputs are a superset of the template's, so nothing else changes.
    return graph


def build_lyrics_graph(record: dict) -> dict:
    """Gemma through ComfyUI's own text nodes.  Built here rather than from a
    template, so an engine without them still passes the compatibility check."""
    prompt = lyrics.build_prompt(record["brief"], record["style"], record["structure"],
                                 lines=record.get("lines") or lyrics.DEFAULT_LINES, sections=record.get("sections"),
                                 feel=record.get("feel") or lyrics.DEFAULT_FEEL)
    return {
        "1": {"class_type": "CLIPLoader", "inputs": {"clip_name": config.LYRICS_MODEL, "type": "stable_diffusion"}},
        "2": {"class_type": "TextGenerate", "inputs": {
            "clip": ["1", 0], "prompt": prompt, "max_length": 900, "thinking": False,
            "sampling_mode": "on", "sampling_mode.temperature": 0.8, "sampling_mode.top_k": 64,
            "sampling_mode.top_p": 0.95, "sampling_mode.min_p": 0.05, "sampling_mode.repetition_penalty": 1.05,
            "sampling_mode.seed": int(record["seed"])}},
        "3": {"class_type": "PreviewAny", "inputs": {"source": ["2", 0]}},
    }


def build_style_graph(record: dict) -> dict:
    """Gemma expanding a style prompt through ComfyUI's own text nodes (or Ollama beside yue2.cpp)."""
    prompt = llm.build_style_prompt(record["prompt"], instrumental=bool(record.get("instrumental")))
    return {
        "1": {"class_type": "CLIPLoader", "inputs": {"clip_name": config.LYRICS_MODEL, "type": "stable_diffusion"}},
        "2": {"class_type": "TextGenerate", "inputs": {
            "clip": ["1", 0], "prompt": prompt, "max_length": 360, "thinking": False,
            "sampling_mode": "on", "sampling_mode.temperature": 0.75, "sampling_mode.top_k": 64,
            "sampling_mode.top_p": 0.95, "sampling_mode.min_p": 0.05, "sampling_mode.repetition_penalty": 1.05,
            "sampling_mode.seed": int(record["seed"])}},
        "3": {"class_type": "PreviewAny", "inputs": {"source": ["2", 0]}},
    }


async def gemma_text(owner: str, prompt: str, max_length: int = 1024, temperature: float = 0.8,
                     image: Path | None = None) -> str:
    """Gemma on the engine answers a prompt (the Lyric drafts model, through ComfyUI's own text nodes), looking at a
    picture if it is given one."""
    graph = {
        "1": {"class_type": "CLIPLoader", "inputs": {"clip_name": config.LYRICS_MODEL, "type": "stable_diffusion"}},
        "2": {"class_type": "TextGenerate", "inputs": {
            "clip": ["1", 0], "prompt": prompt, "max_length": max_length, "thinking": False,
            "sampling_mode": "on", "sampling_mode.temperature": temperature, "sampling_mode.top_k": 64,
            "sampling_mode.top_p": 0.95, "sampling_mode.min_p": 0.05, "sampling_mode.repetition_penalty": 1.05,
            "sampling_mode.seed": int(time.time()) % 2 ** 31}},
        "3": {"class_type": "PreviewAny", "inputs": {"source": ["2", 0]}},
    }
    uploaded_img = ""
    if image is not None:
        uploaded_img = await _upload(image, f"gemma-{owner}-{uuid.uuid4().hex[:8]}.png")
        graph["4"] = {"class_type": "LoadImage", "inputs": {"image": uploaded_img}}
        graph["2"]["inputs"]["image"] = ["4", 0]
    try:
        job = await _run_graph("art", owner, graph)
        return extract_text_output(job, "TextGenerate", "PreviewAny") or ""
    finally:
        if uploaded_img:
            _drop_engine_inputs(uploaded_img)


# The pictures read what the engine has (FLUX.2 klein or not) from the engine client held here.
artwork.engine_options = lambda: getattr(ENGINE, "options", None) or {}
artwork.gemma_slow = lambda: getattr(ENGINE, "kind", "comfyui") == "comfyui" and bool(getattr(ENGINE, "shares_memory", False))

# Pictures described by the external LLM run beside the GPU lane; each task is held here until it ends.
_ART_TASKS: dict[str, asyncio.Task] = {}
_ART_CHECK: list = []
_ART_DRAWER_FALLBACK: set[str] = set()
# Pictures whose external description failed, to be described by Gemma when the GPU lane reaches them.
_ART_WORDS_FALLBACK: set[str] = set()


# Pictures that need the GPU (Gemma describing, FLUX.2 klein drawing) wait here, apart from the song work: the
# worker turns to them only when nothing for a song is queued or running, so a picture never holds up a plan or
# a render, nor pushes YuE2 off the card between them.
ART_WAITING: "collections.deque[str]" = collections.deque()


class ArtYielded(Exception):
    """A picture stopped on the engine because song work came in; it goes back to wait."""


def songs_in_flight() -> bool:
    """Whether any take is waiting for or in the middle of its plan or render."""
    return bool(one("SELECT 1 FROM takes WHERE status IN ('queued', 'running') LIMIT 1"))


def start_art(take_id: str, style: str | None = None, direct: bool = False,
              options: dict[str, Any] | None = None) -> None:
    """Make the take's picture in the background.  Described by Gemma or drawn by FLUX.2 klein it waits until the
    GPU has no song work (ART_WAITING); described and drawn by the external provider it runs beside the render.
    `style`: an art style typed for this one picture, in place of Settings' — or, when `direct` is True, a
    literal image prompt sent straight to the image model without running an LLM.
    `options`: optional Artwork Studio fine-tune settings for this take's picture."""
    if options:
        artwork.OPTIONS_FOR[take_id] = dict(options)
    else:
        artwork.OPTIONS_FOR.pop(take_id, None)

    direct_text = (style or "").strip() if direct else ((options or {}).get("prompt") or "").strip() if (options and options.get("mode") == "direct") else ""
    if (direct or (options and options.get("mode") == "direct")) and direct_text:
        artwork.DIRECT_FOR[take_id] = direct_text[:artwork.STYLE_MAX]
        artwork.STYLE_FOR.pop(take_id, None)
    else:
        artwork.DIRECT_FOR.pop(take_id, None)
        style_text = (style or ((options or {}).get("style") if options else None) or "").strip()
        if style_text:
            artwork.STYLE_FOR[take_id] = style_text[:artwork.STYLE_MAX]
        else:
            artwork.STYLE_FOR.pop(take_id, None)
    artwork.STATE[take_id] = {"state": "queued", "error": None, "started": time.time()}
    is_direct = bool(artwork.DIRECT_FOR.get(take_id) or (options and options.get("mode") == "direct"))
    skip_llm = bool(is_direct or (not options and not artwork.STYLE_FOR.get(take_id) and artwork.own_prompt_replaces()))
    if options and (options.get("describer") or "").strip() not in ("", "auto"):
        writes_by_engine = artwork.resolve_describer(options) == "gemma"
    else:
        writes_by_engine = artwork.words_by_engine()
    if options and (options.get("drawer") or "").strip() not in ("", "auto"):
        draws_local = artwork.resolve_drawer(options) == "local"
    else:
        draws_local = artwork.drawer() == "local"
    if (not skip_llm and writes_by_engine) or draws_local:
        if take_id not in ART_WAITING:
            ART_WAITING.append(take_id)
    else:
        task = asyncio.create_task(run_art(take_id))
        _ART_TASKS[take_id] = task
        task.add_done_callback(lambda _t: _ART_TASKS.pop(take_id, None))


def art_for_new_take(take_id: str) -> None:
    """A take's picture, started beside its render (for external providers) or once audio is done (for local GPU
    models), where pictures are made by themselves.  A take made inside another shows that one's: it is the same
    song.  Never fails the take."""
    try:
        if not artwork.automatic():
            return
        take = one("SELECT parent_id, space_id FROM takes WHERE id = ?", (take_id,))
        # A Jam pass is a sketch: a picture would cost the GPU (and a model swap) on every roll.  One kept
        # from Jam gets its picture then (move_take).
        if (not take or take["parent_id"] or take["space_id"] == JAM_SPACE or artwork.png_path(take_id).exists()
                or artwork.plain_path(take_id).exists() or artwork.busy(take_id)):
            return
        start_art(take_id)
    except Exception as exc:  # noqa: BLE001
        log.warning("could not start the picture for %s: %s", take_id, exc)


def _art_waits_for_gpu(take_id: str) -> None:
    """The picture goes to wait for the GPU lane, which takes it once no song is being made."""
    artwork.STATE[take_id] = {"state": "queued", "error": None, "started": time.time()}
    if take_id not in ART_WAITING:
        ART_WAITING.append(take_id)


def took(seconds: float) -> str:
    """A job's time for the log: "8 seconds", "1 minute 36 seconds"."""
    whole = max(0, round(seconds))
    if whole < 60:
        return f"{whole} second{'' if whole == 1 else 's'}"
    minutes, rest = divmod(whole, 60)
    return f"{minutes} minute{'' if minutes == 1 else 's'}" + (f" {rest} second{'' if rest == 1 else 's'}" if rest else "")


def _forget_art_fallbacks(take_id: str) -> None:
    _ART_DRAWER_FALLBACK.discard(take_id)
    _ART_WORDS_FALLBACK.discard(take_id)


async def draft_art_prompt(take: dict, opts: dict[str, Any]) -> dict[str, str]:
    """Run only the prompt-writing stage for Artwork Studio so the user can inspect and edit before drawing."""
    writes = artwork.resolve_describer(opts)
    wear_opt = opts.get("sleeve_wear")
    worn = True if wear_opt == "on" else (False if wear_opt == "off" else artwork.is_well_worn(take))
    lettered = artwork.title_at(take, opts) if opts.get("title_on_cover") is not None else artwork.title_at(take)
    title_for_cover = (opts.get("title_text") or "").strip() or artwork.lettered_title(take)

    if writes == "take":
        prompt_text = artwork.take_description(take, well_worn=worn, opts=opts)
        writer = "from the take itself"
    elif writes == "external":
        if not artwork.external_api_configured():
            raise RuntimeError("External LLM is not configured in Settings")
        prompt_text = await artwork.describe_external(take, lettered, opts=opts)
        writer = (opts.get("llm_model") or "").strip() or llm.get_config()["model"]
    else:
        if songs_in_flight():
            raise RuntimeError("A song is being made right now — wait for it to finish, or choose From the take itself / External LLM")
        job = await _run_graph("art", take["id"], artwork.describe_graph(take, int(time.time()) % 2**31,
                                                                        lettered, opts=opts))
        prompt_text = artwork.tidy_description(extract_text_output(job, "TextGenerate", "PreviewAny") or "")
        writer = "Gemma on this PC"

    if not prompt_text:
        prompt_text = artwork.take_description(take, well_worn=worn, opts=opts)
        writer = "from the take itself"

    if writes != "take":
        if lettered and title_for_cover:
            prompt_text = artwork.with_title(prompt_text, title_for_cover, lettered, opts)
        want_wear = (wear_opt == "on") or (
            wear_opt != "off" and worn and opts.get("use_default_style") is not False and not (opts.get("style") or "").strip()
        )
        if want_wear:
            prompt_text = artwork.with_wear(prompt_text)
    else:
        if lettered and title_for_cover and opts.get("title_on_cover") not in (None, "off"):
            prompt_text = artwork.with_title(prompt_text, title_for_cover, lettered, opts)
        if wear_opt == "on" and opts.get("use_default_style") is False:
            prompt_text = artwork.with_wear(prompt_text)
    return {"prompt": prompt_text, "writer": writer}


async def run_art(take_id: str, on_gpu: bool = False) -> None:
    """A take's picture: the description (made from the take, written by Gemma on the engine, or by the external
    LLM), the drawing (FLUX.2 klein on the engine or the external image model), then the white background taken out.
    If the external LLM or image model fails (429, unavailable, quota reached), gracefully falls back to local models:
    Gemma describes where it is installed, else the take's own description.  on_gpu says the GPU lane is running it;
    anything else that needs Gemma goes to wait for that lane."""
    take = one("SELECT * FROM takes WHERE id = ?", (take_id,))
    if not take:
        artwork.STATE.pop(take_id, None)
        return
    try:
        began = time.time()
        artwork.STATE[take_id] = {"state": "writing", "error": None, "started": began}
        opts = artwork.OPTIONS_FOR.get(take_id) or None
        direct_prompt = artwork.DIRECT_FOR.get(take_id)
        if opts and opts.get("mode") == "direct":
            direct_prompt = (opts.get("prompt") or direct_prompt or "").strip()
        settings_direct = None if (direct_prompt or opts or artwork.STYLE_FOR.get(take_id) or not artwork.own_prompt_replaces()) else artwork.own_words()
        if direct_prompt or settings_direct:
            full_prompt = direct_prompt or settings_direct
            if opts:
                lettered = artwork.title_at(take, opts) if opts.get("title_on_cover") not in (None, "off") else None
                title_for_cover = (opts.get("title_text") or "").strip() or artwork.lettered_title(take)
                if lettered and title_for_cover:
                    full_prompt = artwork.with_title(full_prompt, title_for_cover, lettered, opts)
                if opts.get("sleeve_wear") == "on":
                    full_prompt = artwork.with_wear(full_prompt)
            description = full_prompt
            as_given = True
            writer = "your prompt" if direct_prompt else "your own prompt"
            log.info("Picture for '%s' (%s) draws %s directly without LLM",
                     take.get("title") or take_id, take_id, writer)
        else:
            if artwork.STYLE_FOR.get(take_id):
                log.info("Picture for '%s' (%s) uses an art style typed for it: %s", take.get("title") or take_id, take_id,
                         artwork.STYLE_FOR[take_id])
            writes = artwork.resolve_describer(opts)
            explicit_external_words = bool(opts and (opts.get("describer") or "").lower() == "external")
            failed_words = ""
            if writes == "external" and take_id in _ART_WORDS_FALLBACK and artwork.gemma_ready():
                writes = "gemma"
            if take_id in _ART_WORDS_FALLBACK:
                failed_words = f" ({llm.get_config().get('model', 'external LLM')} failed)"
            if writes == "gemma" and not on_gpu:
                _art_waits_for_gpu(take_id)
                return
            passed_over = None if opts else artwork.words_passed_over()
            if passed_over and take_id not in _ART_WORDS_FALLBACK:
                log.warning("Picture for '%s' (%s): not described by the external LLM, as %s; %s instead",
                            take.get("title") or take_id, take_id, passed_over,
                            "Gemma on this PC" if writes == "gemma" else "the take's own scene")
            wear_opt = (opts or {}).get("sleeve_wear")
            worn = True if wear_opt == "on" else (False if wear_opt == "off" else artwork.is_well_worn(take))
            # An LLM's image prompt is drawn as it is; the take's own description is made into the drawer's prompt.
            as_given = False
            if opts and opts.get("title_on_cover") is not None:
                lettered = artwork.title_at(take, opts)
            else:
                lettered = artwork.title_at(take) if writes in ("gemma", "external") else None
            title_for_cover = ((opts or {}).get("title_text") or "").strip() or artwork.lettered_title(take)
            if writes == "take":
                description = (artwork.take_description(take, well_worn=worn, opts=opts)
                               if opts else artwork.take_description(take, well_worn=worn))
                if opts and opts.get("use_default_style") is False:
                    as_given = True
                writer = "its own title, style and words"
            elif writes == "gemma":
                try:
                    graph = (artwork.describe_graph(take, int(time.time()) % 2**31, lettered, opts=opts)
                             if opts else artwork.describe_graph(take, int(time.time()) % 2**31, lettered))
                    job = await _run_graph("art", take_id, graph)
                    description = artwork.tidy_description(extract_text_output(job, "TextGenerate", "PreviewAny") or "")
                    as_given = bool(description)
                    writer = f"Gemma on this PC{failed_words}"
                except ArtYielded:
                    raise
                except Exception as exc:
                    log.warning("Gemma failed to describe picture for '%s' (%s): %s; falling back to take description",
                                take.get("title"), take_id, exc)
                    description = (artwork.take_description(take, well_worn=worn, opts=opts)
                                   if opts else artwork.take_description(take, well_worn=worn))
                    writer = "its own title, style and words (Gemma failed)"
            else:
                try:
                    description = (await artwork.describe_external(take, lettered, opts=opts)
                                   if opts else await artwork.describe_external(take, lettered))
                    as_given = bool(description)
                    writer = ((opts or {}).get("llm_model") or "").strip() or llm.get_config()["model"]
                except Exception as exc:
                    if explicit_external_words:
                        raise
                    llm.record_alert_from_exception(exc)
                    log.warning("External LLM failed to describe picture for '%s' (%s): %s; falling back to %s",
                                take.get("title"), take_id, exc,
                                "Gemma on this PC" if artwork.gemma_ready() else "take description")
                    artwork.record_external_words_failure(str(exc))
                    if artwork.gemma_ready():
                        # Gemma writes it instead, on the engine: in the GPU lane, which this may not be.
                        _ART_WORDS_FALLBACK.add(take_id)
                        if on_gpu:
                            await run_art(take_id, on_gpu=True)
                        else:
                            _art_waits_for_gpu(take_id)
                        return
                    description = (artwork.take_description(take, well_worn=worn, opts=opts)
                                   if opts else artwork.take_description(take, well_worn=worn))
                    writer = f"its own title, style and words ({llm.get_config().get('model', 'external LLM')} failed)"
            if not description:
                description = (artwork.take_description(take, well_worn=worn, opts=opts)
                               if opts else artwork.take_description(take, well_worn=worn))
                writer = "its own title, style and words"
            if as_given:
                full_prompt = description if (opts or artwork.STYLE_FOR.get(take_id)) else artwork.with_own_words(description)
                if lettered and title_for_cover:
                    full_prompt = (artwork.with_title(full_prompt, title_for_cover, lettered, opts)
                                   if opts else artwork.with_title(full_prompt, title_for_cover, lettered))
                want_wear = (
                    wear_opt == "on"
                    or (wear_opt != "off" and worn and not (opts and opts.get("use_default_style") is False)
                        and not ((opts or {}).get("style") or "").strip() and artwork.is_default_style(take_id))
                )
                if want_wear:
                    full_prompt = artwork.with_wear(full_prompt)
            else:
                full_prompt = artwork.drawing_request(description, take, well_worn=worn)
                if opts and lettered and title_for_cover and opts.get("title_on_cover") not in (None, "off"):
                    full_prompt = artwork.with_title(full_prompt, title_for_cover, lettered, opts)
            description = full_prompt
        described = time.time()
        drawer = artwork.resolve_drawer(opts)
        explicit_external_draw = bool(opts and (opts.get("drawer") or "").lower() == "external")
        if drawer == "external" and take_id in _ART_DRAWER_FALLBACK and not explicit_external_draw:
            drawer = "local"
        klein_override = ((opts or {}).get("klein_model") or "").strip() or None
        img_model_override = ((opts or {}).get("image_model") or "").strip() or None
        seed_val = (opts or {}).get("seed")
        used_seed = int(seed_val) if seed_val is not None else int(time.time() * 1000) % 2**31
        drawer_name = artwork.resolve_image_model(opts) if drawer == "external" else artwork.resolve_klein_name(opts)
        passed_over = None if opts else artwork.drawing_passed_over()
        if drawer == "local" and passed_over and take_id not in _ART_DRAWER_FALLBACK:
            log.warning("Picture for '%s' (%s): not drawn by %s, as %s; FLUX.2 klein on this PC instead",
                        take.get("title") or take_id, take_id, artwork.image_model(), passed_over)
        log.info("Picture for '%s' (%s) [writer=%s, drawer=%s] prompt:\n%s",
                 take.get("title") or take_id, take_id, writer, drawer_name, full_prompt)
        artwork.STATE[take_id]["state"] = "drawing"
        if drawer == "local":
            if songs_in_flight():
                log.info("Picture for '%s' (%s) waits for song work to finish before drawing on engine", take.get("title"), take_id)
                artwork.STATE[take_id] = {"state": "queued", "error": None, "started": time.time()}
                if take_id not in ART_WAITING:
                    ART_WAITING.append(take_id)
                return
            if opts:
                drawn = await _draw_on_engine(take_id, description, title=artwork.clean_cover_title(take),
                                              as_given=as_given, seed=used_seed,
                                              klein_override=klein_override, opts=opts)
            else:
                drawn = await _draw_on_engine(take_id, description, title=artwork.clean_cover_title(take),
                                              as_given=as_given)
            painter = f"{artwork.resolve_klein_name(opts)} on this PC"
        elif drawer == "external":
            try:
                if img_model_override:
                    drawn = await artwork.draw(description, as_given=as_given, image_model_override=img_model_override)
                else:
                    drawn = await artwork.draw(description, as_given=as_given)
                painter = artwork.resolve_image_model(opts)
            except Exception as exc:
                if artwork.local_ready() and not explicit_external_draw:
                    log.warning("External image model (%s) failed to draw picture for '%s' (%s): %s; falling back to FLUX.2 klein on this PC",
                                artwork.image_model(), take.get("title"), take_id, exc)
                    artwork.record_external_draw_failure(str(exc))
                    _ART_DRAWER_FALLBACK.add(take_id)
                    if songs_in_flight():
                        log.info("Picture for '%s' (%s) waits for song work to finish before drawing on engine", take.get("title"), take_id)
                        artwork.STATE[take_id] = {"state": "queued", "error": None, "started": time.time()}
                        if take_id not in ART_WAITING:
                            ART_WAITING.append(take_id)
                        return
                    if opts:
                        drawn = await _draw_on_engine(take_id, description, title=artwork.clean_cover_title(take),
                                                      as_given=as_given, seed=used_seed,
                                                      klein_override=klein_override, opts=opts)
                    else:
                        drawn = await _draw_on_engine(take_id, description, title=artwork.clean_cover_title(take),
                                                      as_given=as_given)
                    painter = f"{artwork.resolve_klein_name(opts)} on this PC ({artwork.resolve_image_model(opts)} failed)"
                else:
                    raise
        else:
            raise RuntimeError(artwork.resolve_drawing_problem(opts) or "nothing here can draw a picture")
        artwork.STATE[take_id]["state"] = "cutting"
        if opts and opts.get("cut_out") is False:
            picture = await asyncio.to_thread(lambda d: artwork.png_bytes(artwork.decode(d)), drawn)
        else:
            picture = await asyncio.to_thread(artwork.cut_out, drawn)
        if take_id in CANCELLED or not one("SELECT id FROM takes WHERE id = ?", (take_id,)):
            artwork.STATE.pop(take_id, None)
            _forget_art_fallbacks(take_id)
            return
        meta = {
            "prompt_used": description,
            "writer": writer,
            "drawer": drawer,
            "model": painter,
            "seed": used_seed if drawer == "local" else None,
            "options": opts,
        }
        await asyncio.to_thread(artwork.keep, take_id, description, drawn, picture, painter, writer, meta=meta)
        artwork.STATE.pop(take_id, None)
        _forget_art_fallbacks(take_id)
        done = time.time()
        log.info("Picture for '%s' (%s) is ready. Method: described %s, drawn by %s. Duration: %s (describing %s, "
                 "drawing %s).", take.get("title"), take_id,
                 "from " + writer if writer.startswith("its own") else "by " + writer, painter,
                 took(done - began), took(described - began), took(done - described))
    except ArtYielded:
        # Song work came in while it was being made: back to the front of the line, to start again once the
        # GPU is free.  Nothing is lost but the seconds it had run.
        log.info("Picture for '%s' (%s) stepped aside for song work; it waits again", take.get("title"), take_id)
        artwork.STATE[take_id] = {"state": "queued", "error": None, "started": time.time()}
        if take_id not in ART_WAITING:
            ART_WAITING.appendleft(take_id)
    except asyncio.CancelledError:
        _forget_art_fallbacks(take_id)
        artwork.STATE.pop(take_id, None)
        log.info("Picture task for %s was cancelled", take_id)
        raise
    except Exception as exc:  # noqa: BLE001
        _forget_art_fallbacks(take_id)
        log.warning("Picture for %s failed: %s", take_id, exc)
        artwork.STATE[take_id] = {"state": "failed", "error": str(exc)}


async def _draw_on_engine(take_id: str, description: str, title: str = "", as_given: bool = False,
                          seed: int | None = None, klein_override: str | None = None,
                          opts: dict[str, Any] | None = None) -> bytes:
    """FLUX.2 klein draws the picture on the engine; the app takes its copy and the engine's goes."""
    used_seed = int(seed) if seed is not None else int(time.time() * 1000) % 2**31
    if klein_override or opts is not None:
        graph = artwork.picture_graph(description, used_seed, f"yeufonic/picture-{take_id}",
                                      title=title, as_given=as_given,
                                      klein_override=klein_override, opts=opts)
    else:
        graph = artwork.picture_graph(description, used_seed, f"yeufonic/picture-{take_id}",
                                      title=title, as_given=as_given)
    job = await _run_graph("art", take_id, graph)
    item = next((out["images"][0] for out in _outputs_of(job, ("SaveImage",)) if out.get("images")), None)
    if not item:
        raise RuntimeError("the engine drew no picture")
    config.WORK_DIR.mkdir(parents=True, exist_ok=True)
    dest = config.WORK_DIR / f"picture-{take_id}.png"
    try:
        await ENGINE.download(item, dest)
        return await asyncio.to_thread(dest.read_bytes)
    finally:
        dest.unlink(missing_ok=True)
        _drop_engine_output(item)


def forget_old_lyrics(now: float | None = None) -> None:
    now = now or time.time()
    for key in [k for k, r in LYRICS.items() if r["status"] in ("done", "failed") and now - r["created_at"] > LYRICS_KEEP]:
        del LYRICS[key]


def forget_old_styles(now: float | None = None) -> None:
    now = now or time.time()
    for key in [k for k, r in STYLE_DRAFTS.items() if r["status"] in ("done", "failed") and now - r["created_at"] > LYRICS_KEEP]:
        del STYLE_DRAFTS[key]


def start_style_external(record: dict) -> asyncio.Task:
    """Run an external LLM style expansion immediately, without waiting behind GPU jobs.
    If the external LLM fails and local Gemma is ready, fall back to the GPU queue."""
    ref_id = record["id"]

    async def _run() -> None:
        started = time.time()
        record["status"] = "running"
        log.info("Starting external LLM style expansion for draft %s (seed='%s')", ref_id, (record.get("prompt") or "")[:40])
        try:
            expanded = await llm.expand_style(record["prompt"], instrumental=bool(record.get("instrumental")))
            if ref_id in CANCELLED:
                fail("style", ref_id, "cancelled")
                return
            record.update({"status": "done", "style": expanded, "finished_at": time.time(), "error": None})
            log.info("Style draft (%s) is ready. Method: external LLM (%s). Duration: %s.",
                     ref_id, llm.get_config().get("model") or "external", took(time.time() - started))
        except asyncio.CancelledError:
            if record.get("status") in ("queued", "running"):
                fail("style", ref_id, "cancelled")
        except Exception as exc:  # noqa: BLE001
            if ref_id in CANCELLED:
                fail("style", ref_id, "cancelled")
                return
            llm.record_alert_from_exception(exc)
            log.exception("External LLM style expansion failed for draft %s: %s", ref_id, exc)
            if ENGINE.options_loaded and ENGINE.options.get("lyrics"):
                warn_msg = f"External LLM failed ({exc}); writing with local Gemma instead"
                log.warning("Falling back to local Gemma for style draft %s: %s", ref_id, warn_msg)
                record["warning"] = warn_msg
                record["status"] = "queued"
                await QUEUE.put({"kind": "style", "id": ref_id})
            else:
                fail("style", ref_id, f"external LLM failed: {exc}")
        finally:
            _STYLE_TASKS.pop(ref_id, None)
            CANCELLED.discard(ref_id)

    task = asyncio.create_task(_run())
    _STYLE_TASKS[ref_id] = task
    return task


def _outputs_of(job: dict, class_types: tuple[str, ...]) -> list[dict]:
    prompt = (job or {}).get("prompt") or []
    graph = prompt[2] if len(prompt) > 2 else {}
    wanted = {nid for nid, node in graph.items() if node.get("class_type") in class_types}
    return [out for nid, out in ((job or {}).get("outputs") or {}).items() if nid in wanted]


def extract_text_output(job: dict, *class_types: str) -> str | None:
    """Pull a node's text output out of a finished history record."""
    for out in _outputs_of(job, class_types):
        text = out.get("text")
        if isinstance(text, list) and text and isinstance(text[0], str):
            return text[0]
    return None


def extract_audio_item(job: dict, class_type: str) -> dict | None:
    for out in _outputs_of(job, (class_type,)):
        audio = out.get("audio")
        if isinstance(audio, list) and audio:
            return audio[0]
    return None


# ----------------------------------------------------------------------- GPU lane
def fail(kind: str, ref_id: str, message: str) -> None:
    title = None
    custom = ""
    if kind in ("plan", "render"):
        row = one("SELECT * FROM takes WHERE id = ?", (ref_id,))
        title = row["title"] if row else None
        # Values set by hand far from the presets are a likely cause, so a failure says which ones it ran with.
        if row:
            custom = sampling_said(dict(row), kind) + custom_said(dict(row))
    elif kind in ("transcribe", "lyrics"):
        row = one("SELECT title FROM sources WHERE id = ?", (ref_id,))
        title = row["title"] if row else None
    title_str = f" for '{title}'" if title else ""
    log.warning("%s %s%s failed: %s%s", kind, ref_id, title_str, message,
                f" (made with {custom.lstrip(', ').replace(', custom:', '; custom:')})" if custom else "")
    if kind == "art":
        artwork.STATE[ref_id] = {"state": "failed", "error": message}
    elif kind == "animate":
        animation.fail(ref_id, message)
    elif kind == "lyrics":
        if ref_id in LYRICS:
            LYRICS[ref_id].update({"status": "failed", "error": message})
    elif kind == "style":
        if ref_id in STYLE_DRAFTS:
            STYLE_DRAFTS[ref_id].update({"status": "failed", "error": message})
    elif kind == "transcribe":
        execute("UPDATE sources SET transcribe_state = 'failed', transcribe_error = ? WHERE id = ?", (message, ref_id))
    else:
        execute("UPDATE takes SET status = 'failed', error = ?, stage = NULL WHERE id = ?", (message, ref_id))


async def _ensure_engine_file(source: dict) -> str:
    """Upload the recording now.  Doing it at transcribe time, not at upload time,
    means a failed or lost upload is simply retried, and an engine that was
    replaced or wiped still gets the file."""
    path = Path(source["stored_path"])
    # Ended cleanly (see _ended_copy): a song whose last chord is still ringing as the
    # file ends is otherwise refused whole.  This copy is only ever transcribed.
    config.WORK_DIR.mkdir(parents=True, exist_ok=True)
    ended = config.WORK_DIR / f"transcribe-{source['id']}.flac"
    try:
        await asyncio.to_thread(_ended_copy, path, ended)
        data = await asyncio.to_thread(ended.read_bytes)
    finally:
        ended.unlink(missing_ok=True)
    result = await ENGINE.upload(f"{source['id']}.flac", data)
    name = result.get("name")
    if not name:
        raise RuntimeError("the engine did not accept the recording")
    execute("UPDATE sources SET engine_file = ? WHERE id = ?", (name, source["id"]))
    return name


async def _wait_for(kind: str, ref_id: str, prompt_id: str) -> tuple[str, dict | None]:
    """Poll until the prompt finishes.  Returns ('done', job), ('cancelled', None),
    ('timeout', None) or ('lost', None).  The time limit starts when the engine
    starts executing, so a wait in the engine's own queue does not count."""
    limit = config.TIMEOUTS[kind]
    deadline = None
    last_queue_check = 0.0
    while True:
        await asyncio.sleep(1.5)
        if ref_id in CANCELLED:
            return "cancelled", None
        if kind == "art" and not QUEUE.empty():
            return "yield", None        # song work has come in: a picture steps aside for it
        job = None
        try:
            job = await ENGINE.history(prompt_id)
        except Exception as exc:  # noqa: BLE001
            log.debug("history poll failed: %s", exc)
        if job and job.get("status", {}).get("completed") is not None and job.get("status", {}).get("status_str"):
            return "done", job
        now = time.time()
        if now - ENGINE.last_contact > config.ENGINE_LOST_AFTER:
            return "lost", None
        if deadline is None and limit and ENGINE.has_started(prompt_id):
            deadline = now + limit
        if deadline is not None and now > deadline:
            return "timeout", None
        # The queue is asked even once the job runs: an engine that restarts mid-job
        # comes back without it, and waiting out the time limit (hours, for training)
        # would leave the job looking frozen.
        if now - last_queue_check > 6:
            last_queue_check = now
            state = await ENGINE.prompt_state(prompt_id)
            if state == "running" and deadline is None and limit:
                deadline = now + limit
            elif state == "running" and _engine_fault(prompt_id):
                # Its thread died and the engine stayed up, still listing the job as
                # running: nothing more will happen to it, or to anything after it.
                ENGINE.stuck_on = prompt_id
                log.warning("the engine's job thread died on %s; the engine needs a restart", prompt_id)
                return "dead", None
            elif state == "gone":
                # Finished between the two calls, or the engine restarted.
                try:
                    job = await ENGINE.history(prompt_id)
                except Exception:  # noqa: BLE001
                    job = None
                if job:
                    continue
                return "lost", None


def _plan_failure_hints(record: dict, ref_id: str) -> str:
    """What a failed plan's message adds, from a fact about the take alone: another take with these words that already
    has a score, which Sing again keeps.  (Nothing about the words themselves: neither their length nor their repeats
    told a plan that would fail from one that would not, measured on the words that prompted this.)"""
    if record.get("kind") == "instrumental":
        return ""
    hints = []
    words = (record.get("lyrics") or "").strip()
    if words:
        # SQLite's TRIM takes only spaces unless told, and stored words often end in a newline.
        scored = one("SELECT title FROM takes WHERE id != ? AND kind != 'instrumental' "
                     "AND TRIM(lyrics, ' ' || char(9, 10, 13)) = ? AND status = 'done' "
                     "AND COALESCE(abc, '') != '' ORDER BY created_at DESC LIMIT 1", (ref_id, words))
        if scored:
            hints.append(f"\u201c{scored['title']}\u201d already has a score for these words: Sing again on it keeps "
                         f"that score and sings it anew.")
    return "".join(" " + hint for hint in hints)


async def run_job(kind: str, ref_id: str) -> None:
    started = time.time()
    record = None
    if kind in IDENTITY_FIELDS:
        await run_identity_job(kind, ref_id)
        return
    if kind == "train":
        # A run queued before training was switched off must not start when the app
        # comes back up without it.
        if not config.TRAINING_ENABLED:
            _run_state(ref_id, state="failed", error="training is switched off",
                       finished_at=time.time())
            return
        await run_lora_train(ref_id)
        return
    if kind == "art":
        await run_art(ref_id, on_gpu=True)
        return
    if kind == "animate":
        await run_animation(ref_id)
        return
    if kind == "voice":
        await run_voice_train(ref_id)
        return
    if kind == "lyrics":
        record = LYRICS.get(ref_id)
        if not record or record["status"] != "queued":
            return   # cancelled while it waited
        record["status"] = "running"
        if llm.is_external_enabled():
            log.info("Starting external LLM lyrics generation for draft %s (structure=%s, brief='%s')",
                     ref_id, ", ".join(record.get("sections") or []) or record.get("structure"), (record.get("brief") or "")[:40])
            CURRENT.clear()
            CURRENT.update({"kind": kind, "id": ref_id, "prompt_id": None, "started": started})
            try:
                result = await llm.generate_lyrics(
                    brief=record["brief"],
                    style=record["style"],
                    structure=record["structure"],
                    lines=record.get("lines") or lyrics.DEFAULT_LINES,
                    sections=record.get("sections"),
                    feel=record.get("feel") or lyrics.DEFAULT_FEEL,
                )
                if ref_id in CANCELLED:
                    fail(kind, ref_id, "cancelled")
                    return
                record["title"] = result["title"]
                record["lyrics"] = result["lyrics"]
                record["status"] = "done"
                record["error"] = None
                log.info("Lyrics draft for '%s' (%s) is ready. Method: external LLM (%s). Duration: %s.",
                         record["title"] or "untitled", ref_id, llm.get_config().get("model") or "external",
                         took(time.time() - started))
                return
            except Exception as exc:
                llm.record_alert_from_exception(exc)
                log.exception("External LLM lyrics generation failed for draft %s: %s", ref_id, exc)
                if ENGINE.options_loaded and ENGINE.options.get("lyrics"):
                    warn_msg = f"External LLM failed ({exc}); drafting with local Gemma instead"
                    log.warning("Falling back to local Gemma for lyrics draft %s: %s", ref_id, warn_msg)
                    record["warning"] = warn_msg
                else:
                    fail(kind, ref_id, f"external LLM failed: {exc}")
                    return
            finally:
                CURRENT.clear()
                CANCELLED.discard(ref_id)
        if ref_id in CANCELLED:
            fail(kind, ref_id, "cancelled")
            return
        if llm.is_session_local_only() and llm.get_config()["provider"] == "external":
            log.warning("Lyrics draft %s: the external LLM is paused for this session (Resume in Settings); "
                        "drafting with local Gemma instead", ref_id)
        log.info("Starting lyrics generation for draft %s (structure=%s)", ref_id, record.get("structure"))
        graph = build_lyrics_graph(record)
    elif kind == "style":
        record = STYLE_DRAFTS.get(ref_id)
        if not record or record["status"] != "queued":
            return   # cancelled while it waited
        record["status"] = "running"
        if llm.is_external_enabled() and not record.get("warning"):
            log.info("Starting external LLM style expansion for draft %s (seed='%s')", ref_id, (record.get("prompt") or "")[:40])
            CURRENT.clear()
            CURRENT.update({"kind": kind, "id": ref_id, "prompt_id": None, "started": started})
            try:
                expanded = await llm.expand_style(record["prompt"], instrumental=bool(record.get("instrumental")))
                if ref_id in CANCELLED:
                    fail(kind, ref_id, "cancelled")
                    return
                record.update({"status": "done", "style": expanded, "finished_at": time.time(), "error": None})
                log.info("Style draft (%s) is ready. Method: external LLM (%s). Duration: %s.",
                         ref_id, llm.get_config().get("model") or "external", took(time.time() - started))
                return
            except Exception as exc:  # noqa: BLE001
                llm.record_alert_from_exception(exc)
                log.exception("External LLM style expansion failed for draft %s: %s", ref_id, exc)
                if ENGINE.options_loaded and ENGINE.options.get("lyrics"):
                    warn_msg = f"External LLM failed ({exc}); writing with local Gemma instead"
                    log.warning("Falling back to local Gemma for style draft %s: %s", ref_id, warn_msg)
                    record["warning"] = warn_msg
                else:
                    fail(kind, ref_id, f"external LLM failed: {exc}")
                    return
            finally:
                CURRENT.clear()
                CANCELLED.discard(ref_id)
        if ref_id in CANCELLED:
            fail(kind, ref_id, "cancelled")
            return
        if llm.is_session_local_only() and llm.get_config()["provider"] == "external":
            log.warning("Style draft %s: the external LLM is paused for this session (Resume in Settings); "
                        "writing with local Gemma instead", ref_id)
        log.info("Starting local Gemma style expansion for draft %s (seed='%s')", ref_id, (record.get("prompt") or "")[:40])
        graph = build_style_graph(record)
    elif kind == "transcribe":
        record = one("SELECT * FROM sources WHERE id = ?", (ref_id,))
        if not record or record["transcribe_state"] != "queued":
            return   # deleted or cancelled while it waited
        execute("UPDATE sources SET transcribe_state = 'running', transcribe_error = NULL WHERE id = ?", (ref_id,))
        log.info("Starting audio transcription for source '%s' (%s)", record.get("title") or ref_id, ref_id)
        try:
            graph = build_transcribe_graph(await _ensure_engine_file(record), transcribe_mode(record))
        except Exception as exc:  # noqa: BLE001
            fail(kind, ref_id, f"could not send the recording to the engine: {exc}")
            return
    else:
        record = one("SELECT * FROM takes WHERE id = ?", (ref_id,))
        if not record or record["status"] != "queued":
            return   # deleted or cancelled while it waited
        if kind == "render":
            # The score the person reads is the one that is sung, so the fitted score is kept.
            fitted = voiced(record)
            if fitted != (record.get("abc") or ""):
                execute("UPDATE takes SET abc = ? WHERE id = ?", (fitted, ref_id))
                record["abc"] = fitted
            # A score longer than the cap would be cut short by it, whoever wrote the score: one written or pasted
            # by hand, or edited longer since its plan, makes room as a plan does, unless the cap was typed.
            raised = cap_for_plan(record.get("abc") or "", float(record.get("max_duration") or 0), record.get("cap_typed"))
            if raised:
                execute("UPDATE takes SET max_duration = ? WHERE id = ?", (raised, ref_id))
                log.warning("Render of '%s': its score is longer than its length cap of %.0f s, so the cap was raised "
                            "to %.0f s to fit it", record.get("title") or ref_id, float(record.get("max_duration") or 0),
                            raised)
                record["max_duration"] = raised
        graph = build_plan_graph(record) if kind == "plan" else build_render_graph(record)
        execute("UPDATE takes SET status = 'running', error = NULL, stage = NULL WHERE id = ?", (ref_id,))
        title = record.get("title") or ref_id
        if kind == "plan":
            log.info("Starting score plan for '%s' (%s, %s, variety=%s, harmony=%s%s%s)",
                     title, ref_id, record.get("kind", "song"),
                     record.get("variety", "normal"), record.get("harmony", "familiar"), sampling_said(record, "plan"),
                     custom_said(record))
        else:
            style_info = f", style_lora={record.get('style_lora')}" if record.get("style_lora") else ""
            voice_info = f", voice_lora={record.get('voice_lora')}" if record.get("voice_lora") else ""
            sung_by = persona.one(record["voice_id"]) if record.get("voice_id") else None
            if persona.usable(sung_by):
                with contextlib.suppress(ValueError, TypeError):   # the take's own settings, as it will be sung
                    sung_by = {**sung_by, **json.loads(record.get("voice_mix") or "{}")}
                voice_info += f", then sung by the recorded voice {persona.describe(sung_by)}"
            log.info("Starting audio render for '%s' (%s, mode=%s, steps=%s, interpretation=%s%s, %s%s%s%s)",
                     title, ref_id, record.get("mode", "full"), record.get("sampler_steps") or 32,
                     record.get("interpretation") or "standard", sampling_said(record, "render"), cfg_said(record),
                     style_info, voice_info, custom_said(record))

    try:
        prompt_id = await ENGINE.submit(graph)
    except Exception as exc:  # noqa: BLE001
        fail(kind, ref_id, str(exc))
        return

    CURRENT.clear()
    CURRENT.update({"kind": kind, "id": ref_id, "prompt_id": prompt_id, "started": started})
    if kind in ("plan", "render"):
        execute("UPDATE takes SET prompt_id = ? WHERE id = ?", (prompt_id, ref_id))
    if kind == "render" and artwork.automatic() and artwork.drawer() == "external" and not artwork.words_by_engine():
        art_for_new_take(ref_id)
    try:
        outcome, job = await _wait_for(kind, ref_id, prompt_id)
        if outcome != "done":
            if outcome in ("cancelled", "timeout"):
                await ENGINE.cancel(prompt_id)
            messages = {"cancelled": "cancelled", "timeout": "timed out while the engine was working",
                        "lost": _lost(kind, started, prompt_id) or "the engine lost this job, or stopped answering",
                        "dead": (_lost(kind, started, prompt_id) or "the engine stopped running jobs.") + RESTART}
            fail(kind, ref_id, messages[outcome])
            return
        await _finish(kind, ref_id, record, job, started)
    finally:
        ENGINE.forget(prompt_id)
        CURRENT.clear()
        CANCELLED.discard(ref_id)


async def _finish(kind: str, ref_id: str, record: dict, job: dict, started: float) -> None:
    status_str = job.get("status", {}).get("status_str")
    if ref_id in CANCELLED:
        fail(kind, ref_id, "cancelled")
        return
    if status_str != "success":
        detail = json.dumps(job.get("status", {}).get("messages") or [])[-500:]
        fail(kind, ref_id, _engine_failure(kind, job) or f"engine reported {status_str}: {detail}")
        return

    if kind == "lyrics":
        text = extract_text_output(job, "TextGenerate", "PreviewAny")
        draft = lyrics.parse(text or "")
        if draft["problems"]:
            fail(kind, ref_id, "the draft came out without song sections. Write again.")
            return
        record.update({"status": "done", "title": draft["title"], "lyrics": draft["lyrics"],
                       "finished_at": time.time(), "error": None})
        log.info("Lyrics draft for '%s' (%s) is ready. Method: Local Gemma%s. Duration: %s.",
                 draft["title"] or "untitled", ref_id,
                 " (after the external LLM failed)" if record.get("warning") else "", took(time.time() - started))
        # Unload the local Gemma LLM (~8 GB) so VRAM returns to normal for music planning and rendering
        with contextlib.suppress(Exception):
            await ENGINE.free()
        return

    if kind == "style":
        text = extract_text_output(job, "TextGenerate", "PreviewAny")
        cleaned = llm.clean_rich_style(text or "")
        if not re.search(r"[A-Za-z]{3}", cleaned):
            fail(kind, ref_id, "the model returned no usable style. Try again.")
            with contextlib.suppress(Exception):
                await ENGINE.free()
            return
        record.update({"status": "done", "style": cleaned, "finished_at": time.time(), "error": None})
        log.info("Style draft (%s) is ready (%d chars). Method: Local Gemma%s. Duration: %s.",
                 ref_id, len(cleaned),
                 " (after the external LLM failed)" if record.get("warning") else "", took(time.time() - started))
        # Unload the local Gemma LLM (~8 GB) so VRAM returns to normal for music planning and rendering
        with contextlib.suppress(Exception):
            await ENGINE.free()
        return

    if kind == "transcribe":
        abc = extract_text_output(job, "SheetSage2AudioToABC", "PreviewAny")
        if not abc:
            fail(kind, ref_id, "the engine returned no score")
            return
        trimmed = instrumental.trim_added_silence(abc, PAD_SECONDS)
        if trimmed != abc:
            log.info("Transcription of '%s': took off the rest bars at the end that the added silence became",
                     record.get("title") or ref_id)
            abc = trimmed
        opened = instrumental.trim_padded_pickup(abc)
        if opened != abc:
            log.warning("Transcription of '%s': took off the empty bar it opened with, which put the score a bar "
                        "behind the recording", record.get("title") or ref_id)
            abc = opened
        if record.get("origin") == "recording":
            sung = instrumental.tune_on_voice(abc)
            if sung != abc:
                log.info("Transcription of '%s' put the tune in Ins; moved it to the Vocal voice", record.get("title") or ref_id)
                abc = sung
        execute(
            "UPDATE sources SET abc = ?, abc_updated_at = ?, transcribe_state = 'done', transcribe_error = NULL WHERE id = ?",
            (abc, time.time(), ref_id),
        )
        log.info("Audio transcription finished for source '%s' in %.1fs", record.get("title") or ref_id, time.time() - started)
        return

    if kind == "plan":
        abc = extract_text_output(job, "YuE2GenerateABC", "PreviewAny")
        if not abc:
            fail(kind, ref_id, "the engine returned no score plan")
            return
        # The planner reads "80 BPM" in the style as a hint and may write its own Q:.
        # A tempo lock is a lock: the score is made to say it, before the checks
        # below measure its length at that tempo.
        abc = lock_tempo(abc, record.get("target_bpm"))
        # The planner ignores a key in the style (measured), so the key is a lock on the finished plan.
        if record.get("target_key"):
            moved = transpose.to_key(abc, record["target_key"])
            if moved is None:
                log.warning("Plan for '%s': could not move it to %s (not one key it can read), keeping the planner's key",
                            record.get("title") or ref_id, record["target_key"])
            else:
                abc = moved
        is_inst = record.get("kind") == "instrumental"
        # Words to sing: lines that are not section tags.  A song of tags alone has no vocal to miss.
        has_words = any(line.strip() and not line.strip().startswith("[") for line in (record.get("lyrics") or "").splitlines())
        issues = score.problems(abc, instrumental=is_inst) or score.runaway(
            abc, instrumental=is_inst, cap=float(record.get("max_duration") or 0), vocal=has_words)
        # A plan asked for a time signature that wandered off it is written once more too; a second is kept,
        # and the log says so, rather than failing a song over its metre.
        wandered = meter_left(abc, record.get("target_meter"))
        if wandered and not issues and ref_id not in RETRIED_PLANS:
            RETRIED_PLANS.add(ref_id)
            seed = int.from_bytes(os.urandom(4), "big")
            execute("UPDATE takes SET status = 'queued', stage = NULL, seed = ?, sound_seed = NULL WHERE id = ?", (seed, ref_id))
            log.warning("Plan for '%s' left %s for another time signature; writing it once more with seed %d",
                     record.get("title") or ref_id, record.get("target_meter"), seed)
            await QUEUE.put({"kind": "plan", "id": ref_id})
            return
        if wandered and not issues:
            # Kept as written, and saying what it is: a header still naming the meter asked for over bars of
            # another would mislabel the song.
            actual = meter_written(abc) if bars_fit(abc, record["target_meter"]) < 0.6 else None
            if actual and actual != record["target_meter"]:
                abc = re.sub(r"^M:\s*\S+", f"M:{actual}", abc, count=1, flags=re.M)
            log.warning("Plan for '%s' left %s again: kept as written%s", record.get("title") or ref_id,
                        record.get("target_meter"), f", in {actual}" if actual else "")
        # A plan that lost its thread is written once more with a new seed before anyone
        # is told; a second in a row fails, with advice on the settings (#5).
        if issues and ref_id not in RETRIED_PLANS:
            RETRIED_PLANS.add(ref_id)
            seed = int.from_bytes(os.urandom(4), "big")
            execute("UPDATE takes SET status = 'queued', stage = NULL, seed = ?, sound_seed = NULL WHERE id = ?", (seed, ref_id))
            log.warning("Plan for '%s' came out unreadable (%s); writing it once more with seed %d",
                     record.get("title") or ref_id, ", ".join(issues), seed)
            await QUEUE.put({"kind": "plan", "id": ref_id})
            return
        RETRIED_PLANS.discard(ref_id)
        too_long = next((issue for issue in issues if issue.startswith("a plan ") and issue.endswith("minutes long")), None)
        # A plan can be long because the planner looped past the words, or because the words ask for that much song.
        # Many sections in the lyrics, and a plan of about as many: the second.
        asked = len(re.findall(r"^\s*\[[^\]]+\]\s*$", record.get("lyrics") or "", re.M))
        written = len(re.findall(r"^%\s*\S", abc or "", re.M))
        if too_long and asked >= LONG_LYRICS_SECTIONS and written <= asked + 2:
            # Long lyrics make a long plan, and one far past the cap is turned away: that is what to say, not that the
            # plan was garbled (Harmony and the rest do not shorten it).
            planned = score.estimate(abc) or {}
            cap = float(record.get("max_duration") or 0)
            others = [issue for issue in issues if issue != too_long]
            fail(kind, ref_id,
                 f"the plan came out {planned.get('seconds', 0) / 60:.0f} minutes long twice, more than "
                 f"{'the length cap of ' + _minutes(cap) if cap else 'a song'} allows"
                 + (f" (and {', '.join(others)})" if others else "")
                 + ". Lyrics with this many sections make a song this long: use fewer sections, or raise the Length cap"
                   " (up to 15 minutes); the longer a plan, the more the planner loses its way."
                 + _plan_failure_hints(record, ref_id))
            return
        if issues:
            advice_parts = []
            clip_val = float(record.get("style_lora_clip") or 0.0)
            harmony_val = int(record.get("harmony") or 0)
            variety_val = record.get("variety")
            if is_inst and record.get("style_lora") and clip_val > 0.6:      # a take with no LoRA still stores a strength
                advice_parts.append(f"lower style LoRA Planner strength ({clip_val:.2f}) to ~0.50–0.60")
            if harmony_val > 0:
                advice_parts.append("set Harmony to Familiar")
            if variety_val in ("bold", "quirky", "wild"):
                advice_parts.append("choose a calmer Plan variety")
            if len([tag for tag in (record.get("style") or "").split(",") if tag.strip()]) <= 3:
                advice_parts.append("describe the style in more detail: genre, instruments and feel")
            if variety_val == "calm" and record.get("style_lora"):
                advice_parts.append("choose Normal Plan variety, which loops less with a style LoRA")
            advice = f". Try to {', or '.join(advice_parts)}" if advice_parts else ""
            # A style LoRA's later checkpoints can collapse where an earlier one writes a readable plan.
            again = "Write a new plan or try a different checkpoint" if record.get("style_lora") else "Write a new plan"
            fail(kind, ref_id, f"the plan came out unreadable twice ({', '.join(issues)}). {again}{advice}."
                               + _plan_failure_hints(record, ref_id))
            return
        # A readable plan is set to the voices the lyrics cue before anyone sees it.
        abc = voiced({**record, "abc": abc})
        elapsed = time.time() - started
        # A plan longer than the cap would be cut short by it, so a cap nobody typed makes room.
        cap = float(record.get("max_duration") or 0)
        raised = cap_for_plan(abc, cap, record.get("cap_typed"))
        changed = execute(
            "UPDATE takes SET abc = ?, status = 'planned', stage = NULL, error = NULL, elapsed = ?, max_duration = ? WHERE id = ? AND status = 'running'",
            (abc, elapsed, raised or record.get("max_duration"), ref_id),
        )
        if changed and raised:
            log.info("Plan for '%s' is longer than its cap of %.0f s: the cap is now %.0f s", record.get("title") or ref_id, cap, raised)
        bump_average("plan", elapsed)
        log.info("Score plan finished for '%s' in %.1fs", record.get("title") or ref_id, elapsed)
        # An instrumental whose plan has a melody in the Vocal voice will sing.
        # That is knowable now, before the render is paid for, so the take waits
        # to be looked at rather than being rendered automatically.
        if changed and record.get("kind") == "instrumental" and instrumental.sings(abc):
            execute("UPDATE takes SET error = ? WHERE id = ?",
                    ("the plan has a melody in the vocal part: this may sing", ref_id))
            log.info("instrumental %s planned a vocal line; not auto-rendering", ref_id)
            return
        if changed and record.get("auto_render"):
            execute("UPDATE takes SET status = 'queued' WHERE id = ?", (ref_id,))
            await QUEUE.put({"kind": "render", "id": ref_id})
            log.info("auto-render queued for '%s' (%s)", record.get("title") or ref_id, ref_id)
        return

    item = extract_audio_item(job, "SaveAudioAdvanced")
    if not item:
        fail(kind, ref_id, "the engine returned no audio file")
        return
    dest = take_audio_path(ref_id, record.get("title") or ref_id)
    try:
        await ENGINE.download(item, dest)
    except Exception as exc:  # noqa: BLE001
        fail(kind, ref_id, f"could not fetch the audio: {exc}")
        return
    _drop_engine_output(item)
    # The take may have been deleted or cancelled while the file came down.
    if ref_id in CANCELLED or not one("SELECT id FROM takes WHERE id = ?", (ref_id,)):
        remove_tree(dest.parent)
        return
    # A new render replaces any level set before, and the louder copy made from the
    # last one.  One still open somewhere is overwritten when this take is next normalised.
    for stale in (normalised_path(dest), original_path(dest)):
        with contextlib.suppress(OSError):
            stale.unlink(missing_ok=True)
    # Ended long before its score: the model wrote its end early (about one render in
    # eighty, most of them instrumentals). Tried once more with a new seed before
    # anyone is told it's ready; a second early end is kept, and its card says so.
    rendered_for = None
    if kind == "render" and ref_id not in RETRIED_EARLY:
        rendered_for = await asyncio.to_thread(audio_duration, dest)
        sung_score = "" if record.get("mode") == NO_SCORE else record.get("abc")   # no score, no early end to judge
        # Stopped where the engine's context ran out (a compact or low-VRAM model): another seed would stop there too.
        if score.stopped_early(rendered_for, sung_score, float(record.get("max_duration") or 0)) and not context_room(record):
            RETRIED_EARLY.add(ref_id)
            with contextlib.suppress(OSError):
                dest.unlink(missing_ok=True)
            seed = int.from_bytes(os.urandom(4), "big")
            execute("UPDATE takes SET status = 'queued', stage = NULL, seed = ?, sound_seed = NULL WHERE id = ?", (seed, ref_id))
            log.warning("Render of '%s' stopped at %.0fs, well before its score; trying once more with seed %d",
                     record.get("title") or ref_id, rendered_for or 0, seed)
            await QUEUE.put({"kind": "render", "id": ref_id})
            return
    RETRIED_EARLY.discard(ref_id)
    # Stopped by the length cap, not by its own ending: fade it out rather than leave
    # it cut off mid-bar, before its level is read or a louder copy is made (#24).
    cap = float(record.get("max_duration") or 0)
    if cap:
        if rendered_for is None:
            rendered_for = await asyncio.to_thread(audio_duration, dest)
        if rendered_for and rendered_for >= cap - 0.5:
            fade_seconds = float(record.get("fade_out_seconds") or 3.0)
            try:
                await asyncio.to_thread(fade_out_end, dest, fade_seconds, rendered_for)
            except Exception as exc:  # noqa: BLE001
                log.warning("Could not fade out '%s' at its length cap: %s", record.get("title") or ref_id, exc)
    # Whatever was kept for harmony or voice belonged to the audio this render replaces.
    shutil.rmtree(harmony_parts(dest), ignore_errors=True)
    shutil.rmtree(voice_parts_folder(dest), ignore_errors=True)
    # A recorded voice sings the vocal again, before the level is read: what is measured and normalised is what plays.
    if kind == "render" and record.get("voice_id") and record.get("kind") != "instrumental" and not record.get("karaoke"):   # no vocal to sing
        # The render as YuE2 sang it is kept (a second name for the file the voice replaces), so a harmony can be
        # sung in YuE2's own voice behind the recorded one.
        with contextlib.suppress(OSError):
            harmony_parts(dest).mkdir(parents=True, exist_ok=True)
            os.link(dest, harmony_parts(dest) / "yue2.flac")
        await _sing_in_voice(ref_id, record, dest)
        kept = harmony_parts(dest) / "yue2.flac"
        with contextlib.suppress(OSError):
            if os.path.samefile(kept, dest):       # not sung again (no voice ready, or it failed): nothing to keep
                kept.unlink()
    # Harmony asked for before the render is added to it now, before the level is read, as the voice was.
    wanted = record.get("vocal_harmony") or writtenharmony.has_written(
        (one("SELECT abc FROM takes WHERE id = ?", (ref_id,)) or {}).get("abc"))
    if kind == "render" and wanted and not record.get("vocal_harmony_from") and record.get("kind") != "instrumental" and not record.get("karaoke"):
        await _harmony_at_render(ref_id, record, dest)
    else:
        execute("UPDATE takes SET vocal_harmony_note = NULL WHERE id = ?", (ref_id,))
    # The level as rendered, before any normalising: a render far quieter than usual
    # has often gone wrong, and a louder copy of it has not been put right.
    level = await asyncio.to_thread(loudness, dest)
    normalised, normalised_to = 0, None
    playing = dest
    if record.get("normalise"):
        try:
            target = float(record["target_lufs"]) if record.get("target_lufs") is not None else normal_target()
            playing = await asyncio.to_thread(normalise, dest, target)
            normalised, normalised_to = 1, target
        except Exception as exc:  # noqa: BLE001
            log.warning("Could not normalise '%s'; it keeps the level it was rendered at: %s",
                        record.get("title") or ref_id, exc)
    duration = rendered_for if rendered_for is not None else await asyncio.to_thread(audio_duration, dest)
    elapsed = time.time() - started
    execute(
        "UPDATE takes SET status = 'done', stage = NULL, audio_path = ?, duration = ?, finished_at = ?, elapsed = ?, error = NULL, loudness = ?, normalised = ?, normalised_to = ?, weak_dismissed = 0, engine = ? WHERE id = ?",
        # engine: which one rendered it (comfyui or yue2cpp), which the card shows.
        (str(playing), duration, time.time(), elapsed, level, normalised, normalised_to,
         getattr(ENGINE, "kind", "comfyui"), ref_id),
    )
    fresh = one("SELECT * FROM takes WHERE id = ?", (ref_id,))
    if fresh:
        await asyncio.to_thread(write_take_note, fresh, dest)
    await asyncio.to_thread(ensure_peaks, playing)
    bump_average("render", elapsed)
    log.info("Audio render finished for '%s' (duration=%.1fs, elapsed=%.1fs)",
             record.get("title") or ref_id, duration or 0.0, elapsed)
    art_for_new_take(ref_id)


async def _harmony_at_render(take_id: str, record: dict, dest: Path) -> None:
    """Harmony asked for with a new take, added to it as it is rendered: the voices on the sections asked for (by
    section of the words, they go on that section as the plan wrote it: its second chorus for the words' second), from
    the take's own vocal.  The take as
    rendered is kept as its dry.flac, so a harmony made from it later starts from that.  What could not be done as
    asked is said on the take's card; a failure keeps the take as rendered."""
    title = record.get("title") or take_id
    notes: list[dict] = []
    try:
        request = json.loads(record.get("vocal_harmony") or "{}")
        request.setdefault("sections", {})          # only the notes written in the Harmony lane
        abc = (one("SELECT abc FROM takes WHERE id = ?", (take_id,)) or {}).get("abc") or ""
        resolved, missing = vocalharmony.resolve(request, abc)
        if missing:
            kinds = ", ".join(missing)
            notes.append(dict(note=f"The plan has no {kinds}, so no harmony was added there."))
        if not resolved:
            raise vocalharmony.HarmonyError("none of the sections asked for are in the plan")
        execute("UPDATE takes SET stage = 'harmony' WHERE id = ?", (take_id,))
        CURRENT.update({"prompt_id": None, "label": "Adding vocal harmony", "progress": None})
        parts = harmony_parts(dest)
        parts.mkdir(parents=True, exist_ok=True)
        dry = parts / "dry.flac"
        dry.unlink(missing_ok=True)
        os.link(dest, dry)        # the take as rendered: dest is replaced below, never written through
        src = harmony_source({"audio_path": str(dest)}, resolved.get("sung_by") or "take")

        def step(frac: float, label: str) -> None:
            CURRENT.update(label=label)
        if not src["fresh"]:
            await separate_for_harmony(src, step)
        info = read_flac_streaminfo(dry)
        rate, bits = (info.sample_rate, info.bits_per_sample) if info else (48000, 16)
        made = dest.with_name(dest.stem + ".harmony" + dest.suffix)
        win = harmony_windows(record, src["vocal"], abc, float(record.get("duration") or 0.0))
        stats = await asyncio.to_thread(vocalharmony.make, dry, src["vocal"], made, abc, resolved, rate, bits, step, win)
        made.replace(dest)
        # Ended well short of its score: the later sections may not be where the score puts them.
        whole = score.estimate(abc) if abc else None
        length = await asyncio.to_thread(audio_duration, dest)
        if whole and length and whole["seconds"] - length >= 6 and length <= whole["seconds"] * 0.95:
            gap = round(whole["seconds"] - length)
            notes.append(dict(note=f"This take ended {gap} s short of its score, so the harmony on later sections may be out of place."))
        where = vocalharmony.lost_where(stats["lost"])
        if where:
            notes.append(dict(note=f"The sung pitch could not be followed at {where}, so the harmony was left out there."))
        execute("UPDATE takes SET vocal_harmony = ? WHERE id = ?", (json.dumps(resolved), take_id))
        log.info("Vocal harmony added to '%s' (%s) as it was rendered: %s on %d phrases, key from the %s%s",
                 title, take_id, ", ".join(stats["voices"]), stats["phrases"], stats["key"], vocalharmony.lost_words(stats))
    except Exception as exc:  # noqa: BLE001
        dest.with_name(dest.stem + ".harmony" + dest.suffix).unlink(missing_ok=True)
        # The take as rendered is still its own before-harmony: kept as its dry.flac, so a take whose harmony is
        # asked for but has no dry.flac is one whose audio holds its harmony (imported with its audio).
        dry = harmony_parts(dest) / "dry.flac"
        with contextlib.suppress(OSError):
            if not dry.is_file():
                dry.parent.mkdir(parents=True, exist_ok=True)
                os.link(dest, dry)
        notes.append(dict(note=f"No harmony was added: {exc}"))
        log.warning("Could not add vocal harmony to '%s' (%s); it keeps its audio as rendered: %s", title, take_id, exc)
    # Each note a line of its own, so the page translates each on its own.
    execute("UPDATE takes SET vocal_harmony_note = ?, note_dismissed = 0 WHERE id = ?",
            ("\n".join(n["note"] for n in notes) or None, take_id))


def _drop_engine_output(item: dict) -> None:
    """The engine keeps every render it saves.  Once the app has its copy, the
    engine's is a duplicate.  Only possible when the folder is mounted here."""
    root = config.ENGINE_OUTPUT_DIR
    if not root or item.get("type", "output") != "output":
        return
    path = root / (item.get("subfolder") or "") / item["filename"]
    if inside(path, root) and path.is_file():
        try:
            path.unlink()
        except OSError as exc:
            log.warning("could not remove the engine's copy %s: %s", path, exc)


def _drop_engine_inputs(*patterns: str) -> None:
    """Remove temporary files uploaded to ENGINE_INPUT_DIR once a job no longer needs them."""
    root = config.ENGINE_INPUT_DIR
    if not root or not root.is_dir():
        return
    for pat in patterns:
        if not pat:
            continue
        for p in root.glob(pat):
            if inside(p, root) and p.is_file():
                with contextlib.suppress(OSError):
                    p.unlink()


async def cancel_take(take: dict) -> None:
    """Stop a take's job, queued or running.  A queued job is skipped when the
    worker reaches it, because its status is no longer 'queued'."""
    cid = take["id"]
    log.info("Cancelling take '%s' (%s, status=%s)", take.get("title") or cid, cid, take["status"])
    if take["status"] == "queued":
        execute("UPDATE takes SET status = 'failed', error = 'cancelled' WHERE id = ? AND status = 'queued'", (cid,))
    elif take["status"] == "running":
        CANCELLED.add(cid)
        if CURRENT.get("id") == cid and CURRENT.get("prompt_id"):
            await ENGINE.cancel(CURRENT["prompt_id"])
        if CURRENT_STEMS.get("id") == cid and CURRENT_STEMS.get("task"):   # a harmony, on the CPU lane
            CURRENT_STEMS["task"].cancel()
    art_task = _ART_TASKS.pop(cid, None)
    if art_task and not art_task.done():
        art_task.cancel()
    if cid in ART_WAITING:
        ART_WAITING.remove(cid)
    artwork.STATE.pop(cid, None)


async def cancel_current() -> dict | None:
    # Training is cancelled by its own id: it is not a take, and its state lives in
    # its own table.
    if CURRENT.get("kind") == "train":
        run_id = CURRENT.get("id")
        log.info("Cancelling LoRA training run %s", run_id)
        await cancel_train(run_id)
        return {"kind": "train", "id": run_id}

    if not CURRENT:
        running_anim = next((j for j in animation.JOBS.values() if j.get("state") == "running"), None)
        if running_anim:
            log.info("Cancelling running animation job %s", running_anim["id"])
            CANCELLED.add(running_anim["id"])
            return {"kind": "animate", "id": running_anim["id"]}
        if CURRENT_IDENTITY.get("id"):
            cid = CURRENT_IDENTITY["id"]
            log.info("Cancelling current corpus prep %s", cid)
            await stop_song_analysis(cid)
            return {"kind": "identity_prep", "id": cid}
        active_train = one("SELECT id FROM lora_runs WHERE state IN ('queued', 'running') ORDER BY started_at IS NULL, started_at DESC LIMIT 1")
        if active_train:
            run_id = active_train["id"]
            log.info("Cancelling LoRA training run %s", run_id)
            await cancel_train(run_id)
            return {"kind": "train", "id": run_id}
        return None
    ckind = CURRENT.get("kind")
    cid = CURRENT.get("id")
    log.info("Cancelling current %s job %s", ckind, cid)
    CANCELLED.add(cid)
    if CURRENT.get("prompt_id"):
        await ENGINE.cancel(CURRENT["prompt_id"])
    # A corpus song's analysis is one thing to the user: stopping its GPU step stops
    # its vocal separation and lyrics too, instead of leaving them running unseen.
    if ckind in IDENTITY_FIELDS or ckind in ("identity_prep", "persona_prep"):
        await stop_song_analysis(cid)
    CURRENT.clear()
    return {"kind": ckind, "id": cid}


# ---------------------------------------------------------------------- identities
def identity_song(song_id: str) -> dict | None:
    return one("SELECT * FROM identity_songs WHERE id = ?", (song_id,))


persona_song = identity_song


def set_song(song_id: str, **fields) -> None:
    if fields:
        execute(f"UPDATE identity_songs SET {', '.join(f'{k} = ?' for k in fields)} WHERE id = ?", (*fields.values(), song_id))


set_identity_song = set_song


async def identity_worker() -> None:
    """Copies each song into the library and separates its vocal, one at a time,
    then hands the song to the GPU lane for key, tempo, lyrics and style."""
    while True:
        job = await IDENTITY_QUEUE.get()
        CURRENT_IDENTITY.clear()
        # The task, so Stop can cancel it (which kills demucs), and a flag Whisper
        # checks between lines, since a thread cannot be cancelled.
        stop = threading.Event()
        task = asyncio.create_task(prepare_song(job["id"]))
        CURRENT_IDENTITY.update({"id": job["id"], "started": time.time(), "task": task, "stop": stop,
                                 "stage": None, "progress": None})
        try:
            await asyncio.wait({task})
            if task.cancelled():
                _stopped(job["id"])
            elif task.exception():
                exc = task.exception()
                log.error("identity song %s failed", job["id"], exc_info=exc)
                set_song(job["id"], vocals_state="failed", error=f"could not prepare the song: {exc}"[:400])
        except asyncio.CancelledError:
            task.cancel()
            raise
        finally:
            CURRENT_IDENTITY.clear()
            IDENTITY_QUEUE.task_done()


def _stopped(song_id: str) -> None:
    """Whatever the CPU lane had not finished goes back to not started."""
    song = identity_song(song_id)
    if not song:
        return
    reset = {f: "none" for f in ("vocals_state", "lyrics_state") if song[f] in ("queued", "running")}
    set_song(song_id, **reset, error="stopped")


async def stop_song_analysis(song_id: str) -> bool:
    """Stop every step of one song's analysis, waiting or running, on both lanes."""
    song = identity_song(song_id)
    if not song:
        return False
    stopped = False
    if CURRENT_IDENTITY.get("id") == song_id:
        if CURRENT_IDENTITY.get("stop"):
            CURRENT_IDENTITY["stop"].set()
        if CURRENT_IDENTITY.get("task"):
            CURRENT_IDENTITY["task"].cancel()
        CURRENT_IDENTITY.clear()
        stopped = True
    # Waiting on the CPU lane: the worker skips a song whose steps are no longer queued.
    waiting = {f: "none" for f in ("vocals_state", "lyrics_state") if song[f] == "queued"}
    # A lyrics step marked running while nothing works on it is only waiting.
    if song["lyrics_state"] == "running" and CURRENT_IDENTITY.get("id") != song_id:
        waiting["lyrics_state"] = "none"
    if waiting:
        set_song(song_id, **waiting, error="stopped")
        stopped = True
    for kind, field in IDENTITY_FIELDS.items():
        if not kind.startswith("identity_"):
            continue
        if song[field] == "queued":
            stopped = await cancel_waiting(kind, song_id, whole_song=False) or stopped
        elif song[field] == "running" and CURRENT.get("id") == song_id and CURRENT.get("kind") in (kind, kind.replace("identity", "persona")):
            STOPPED_SONGS.add(song_id)
            CANCELLED.add(song_id)
            if CURRENT.get("prompt_id"):
                await ENGINE.cancel(CURRENT["prompt_id"])
            CURRENT.clear()
            stopped = True
    if stopped:
        log.info("Stopped the analysis of corpus song '%s'", song.get("title") or song_id)
    return stopped


async def stop_identity_analysis(identity_id: str) -> int:
    songs = rows("SELECT id FROM identity_songs WHERE identity_id = ?", (identity_id,))
    return sum([await stop_song_analysis(song["id"]) for song in songs])


def identity_working(song_ids: set[str]) -> dict | None:
    """What the analysis of these songs is doing right now, for the corpus window."""
    if CURRENT_IDENTITY.get("id") in song_ids:
        song = identity_song(CURRENT_IDENTITY["id"]) or {}
        return {"song": song.get("title") or song.get("file"), "stage": CURRENT_IDENTITY.get("stage"),
                "progress": CURRENT_IDENTITY.get("progress"), "since": CURRENT_IDENTITY.get("started")}
    if CURRENT.get("kind") in IDENTITY_FIELDS and CURRENT.get("id") in song_ids:
        song = identity_song(CURRENT["id"]) or {}
        stage = "Finding key and tempo" if CURRENT["kind"].endswith("_score") else "Describing its style"
        return {"song": song.get("title") or song.get("file"), "stage": stage + " on the GPU",
                "progress": CURRENT.get("progress"), "since": CURRENT.get("started")}
    return None


persona_worker = identity_worker


def _store_original(source: Path, stored: Path) -> None:
    """The song's own copy, so the corpus survives its folder changing.  A track the
    app cut from an album already lives in the corpus's own folder, so it is linked
    instead: the same file under a second name, taking no more space."""
    if identities.is_track(source):
        try:
            os.link(source, stored)
            return
        except OSError:
            pass    # a filesystem without links: copy after all
    shutil.copy2(source, stored)


async def prepare_song(song_id: str) -> None:
    """Copy in, separate the vocal, and transcribe it with Whisper, skipping whatever
    is already done.  Key and tempo, and the style hint, go to the GPU lane."""
    song = identity_song(song_id)
    if not song or "queued" not in (song["vocals_state"], song["lyrics_state"]):
        return
    if not song["include"]:
        # Unticked while it waited: leave it for later rather than spend the time.
        set_song(song_id, **{f: "none" for f in ("vocals_state", "lyrics_state") if song[f] == "queued"})
        return
    if identities.too_long(song["duration"]):
        set_song(song_id, **{f: "none" for f in ("vocals_state", "lyrics_state") if song[f] == "queued"},
                 error=f"{identities.TOO_LONG}: split it into tracks first")
        return
    id_val = song.get("identity_id") or song.get("persona_id")
    identity = one("SELECT * FROM identities WHERE id = ?", (id_val,))
    # A track cut from an album is stored by its full path, in the corpus's own folder.
    source = Path(identity["folder"]) / song["file"]
    folder = identities.song_dir(identity["id"], song)
    folder.mkdir(parents=True, exist_ok=True)
    stored = folder / f"original{source.suffix.lower()}"
    if not stored.exists():
        if not (identities.allowed(source) or identities.is_track(source)) or not source.is_file():
            raise RuntimeError("the song is no longer in its folder")
        await asyncio.to_thread(_store_original, source, stored)
    set_song(song_id, vocals_state="running", error=None, stored_path=str(stored))
    song_title = song.get("title") or song.get("file")
    log.info("Preparing corpus song '%s' for '%s' (separating vocals, transcribing)", song_title, identity["name"])
    # Key and tempo only need the recording, so the GPU can start while demucs runs.
    if song["score_state"] in ("none", "failed"):
        set_song(song_id, score_state="queued")
        await QUEUE.put({"kind": "identity_score", "id": song_id})
    def stage(name: str, progress: float | None = None) -> None:
        if CURRENT_IDENTITY.get("id") == song_id:
            CURRENT_IDENTITY.update(stage=name, progress=progress)

    if identities.vocalless(identity["voice"]):
        # No vocals to separate and no words to hear: the lyrics are the score's section tags.
        set_song(song_id, vocals_state="done")
        if identity_song(song_id)["style_state"] in ("none", "failed"):
            set_song(song_id, style_state="queued")
            await QUEUE.put({"kind": "identity_style", "id": song_id})
        log.info("Finished preparing corpus song '%s' (no vocals)", song_title)
        maybe_draft(song_id)
        return
    if not identities.vocals_file(folder):
        stage("Separating the vocal (demucs)", 0.0)
        # FLAC: the same audio exactly, in about half the room of the WAV it used to be written as.
        await separate_stems(stored, folder, "htdemucs", ["vocals"], "flac", work_root=config.WORK_DIR,
                             on_progress=lambda frac, _: stage("Separating the vocal (demucs)", frac))
    set_song(song_id, vocals_state="done")
    if identity_song(song_id)["style_state"] in ("none", "failed"):
        set_song(song_id, style_state="queued")
        await QUEUE.put({"kind": "identity_style", "id": song_id})
    if not (folder / "whisper.json").exists():
        set_song(song_id, lyrics_state="running")
        stage("Hearing the lyrics (Whisper)", 0.0)
        stop = CURRENT_IDENTITY.get("stop")
        try:
            found = await hear_all(identities.vocals_file(folder) or folder / "vocals.flac", seconds=song["duration"] or 0.0, title=song_title,
                                   on_progress=lambda frac: stage("Hearing the lyrics (Whisper)", frac),
                                   on_download=lambda text: stage(text, 0.0),
                                   should_stop=stop.is_set if stop else None,
                                   source_path=source)
            lines, method = found["lines"], found["method"]
            log.info("Corpus song '%s': lyrics heard by %s", song_title, method)
        except Exception as exc:  # noqa: BLE001
            set_song(song_id, lyrics_state="failed", error=f"lyrics: {exc}"[:400])
            return
        (folder / "whisper.json").write_text(json.dumps(lines, indent=1), encoding="utf-8")
        keep_lyric_versions(song_id, folder, found)
    log.info("Finished preparing corpus song '%s'", song_title)
    maybe_draft(song_id)


def keep_lyric_versions(song_id: str, folder: Path, found: dict) -> None:
    """Both versions of the words, each in a file of its own, and which one `whisper.json`
    (the lines in use) holds.  The file keeps its old name: everything that reads the lines
    reads it."""
    words = lambda lines: sum(len(line["text"].split()) for line in lines)
    versions = {"active": "llm" if found.get("llm") else "whisper", "whisper": {"words": words(found["whisper"])}}
    (folder / "lyrics-whisper.json").write_text(json.dumps(found["whisper"], indent=1), encoding="utf-8")
    if found.get("llm"):
        (folder / "lyrics-llm.json").write_text(json.dumps(found["llm"], indent=1), encoding="utf-8")
        versions["llm"] = {"model": found["model"], "words": words(found["llm"])}
    else:
        (folder / "lyrics-llm.json").unlink(missing_ok=True)
    if found.get("lrclib"):
        (folder / "lyrics-lrclib.txt").write_text(found["lrclib"], encoding="utf-8")
    else:
        (folder / "lyrics-lrclib.txt").unlink(missing_ok=True)
    set_song(song_id, lyrics_versions=json.dumps(versions))


def _text_file(song: dict, source: str) -> Path | None:
    """Where a version's finished words are kept, beside the lines they were drafted from."""
    if not song.get("stored_path") or source not in ("llm", "whisper"):
        return None
    return Path(song["stored_path"]).parent / f"lyrics-text-{source}.txt"


def remember_words(song: dict, source: str, text: str) -> None:
    """Keep a version's finished words (its sections marked, and any edits), so choosing it again is a swap, not a new
    draft and another call to the model."""
    path = _text_file(song, source)
    if path is None:
        return
    try:
        path.write_text(text or "", encoding="utf-8")
    except OSError as exc:
        # An optimisation, not the job: a folder that cannot be written costs the next switch a draft, nothing more.
        log.warning("Could not keep the words of '%s' (%s): %s", song.get("title") or song.get("id"), source, exc)


def remembered_words(song: dict, source: str) -> str | None:
    path = _text_file(song, source)
    if path is None or not path.is_file():
        return None
    text = path.read_text(encoding="utf-8")
    return text if text.strip() else None


def remember_in_use(song_id: str, text: str) -> None:
    """The words just drafted or saved belong to the version in use."""
    song = identity_song(song_id)
    if not song:
        return
    try:
        active = (json.loads(song.get("lyrics_versions") or "null") or {}).get("active")
    except ValueError:
        return
    if active:
        remember_words(song, active, text)


def maybe_draft(song_id: str) -> None:
    """Tag Whisper's lines with the score's sections once both are in.  A score that
    failed still gets a draft, under one verse."""
    song = identity_song(song_id)
    if not song or not song["stored_path"]:
        return
    folder = Path(song["stored_path"]).parent
    vocalless = identities.vocalless((one("SELECT voice FROM identities WHERE id = ?", (song.get("identity_id") or song.get("persona_id"),)) or {}).get("voice"))
    # Whisper not finished: the CPU lane owns the lyrics step until it is, and a
    # stopped song must not be left looking busy.  A corpus without vocals has no words to wait for.
    if not vocalless and not (folder / "whisper.json").exists():
        return
    if song["score_state"] not in ("done", "failed"):
        set_song(song_id, lyrics_state="running")   # heard; waiting for the sections
        return
    lines = [] if vocalless else json.loads((folder / "whisper.json").read_text(encoding="utf-8"))
    abc = (folder / "score.abc").read_text(encoding="utf-8") if (folder / "score.abc").exists() else ""
    sections = identities.score_sections(abc)
    lrclib_file = folder / "lyrics-lrclib.txt"
    try:
        ver_info = json.loads(song.get("lyrics_versions") or "null") or {}
    except ValueError:
        ver_info = {}
    lrclib_active = (ver_info.get("active") == "llm" and (ver_info.get("llm") or {}).get("model") == "LRCLIB"
                     and lrclib_file.is_file())
    if lrclib_active and not sections:
        draft = identities.plain_to_sections(lrclib_file.read_text(encoding="utf-8"))
    else:
        draft = identities.tag_lyrics(lines, sections, song["duration"] or 0)
    if not draft.strip():
        if sections:
            draft = "\n\n".join(f"[{identities.SECTION_TAGS[name]}]" for name, _ in sections)
        else:
            draft = "[instrumental]"
    if vocalless:
        # Section tags are all there is: nothing to review, so the song counts as checked and a
        # later analysis does not replace tags edited by hand.
        if not (song["lyrics_checked"] and (song["lyrics"] or "").strip()):
            set_song(song_id, lyrics=draft, lyrics_state="done", lyrics_checked=1)
        else:
            set_song(song_id, lyrics_state="done")
        return
    # Words the user has already checked are theirs: a new draft never replaces them.
    if song["lyrics_checked"]:
        set_song(song_id, lyrics_state="done")
        return
    # With an external LLM, the sections are marked from the words as well (see
    # llm.tag_sections), off the lane that got here, since it waits on the network.
    if lines and llm.is_external_enabled():
        try:
            loop = asyncio.get_running_loop()
        except RuntimeError:
            loop = None
        if loop:
            set_song(song_id, lyrics_state="running")
            task = loop.create_task(_llm_sections(song_id, lines, draft))
            _DRAFTING.add(task)
            task.add_done_callback(_DRAFTING.discard)
            return
    set_song(song_id, lyrics=draft, lyrics_state="done")
    remember_in_use(song_id, draft)


_DRAFTING: set = set()     # held, so a running task is not collected


async def _llm_sections(song_id: str, lines: list[dict], fallback: str) -> None:
    """The draft with its sections marked by the external LLM; the music analysis's
    draft when the model cannot, or its reply does not hold every line in order."""
    song = identity_song(song_id) or {}
    title = song.get("title") or song.get("file") or ""
    model = llm.get_config().get("model") or "the external LLM"
    draft = fallback
    try:
        blocks = await llm.tag_sections(lines)
        draft = identities.lyrics_text(blocks)
        log.info("Lyrics for '%s': sections marked by %s", title, model)
    except Exception as exc:  # noqa: BLE001
        llm.record_alert_from_exception(exc)
        log.warning("Lyrics for '%s': %s could not mark the sections, keeping the music analysis's: %s",
                    title, model, str(exc)[:200])
    # Only if nothing changed meanwhile: stopped, re-analysed, or checked by hand.
    now = identity_song(song_id)
    if now and now["lyrics_state"] == "running" and not now["lyrics_checked"]:
        set_song(song_id, lyrics=draft, lyrics_state="done")
        remember_in_use(song_id, draft)


def _gemma_graph(prompt: str, audio_files: list[str], max_length: int) -> dict:
    """Gemma on the engine: one CLIPLoader, then one TextGenerate per audio file (or
    one with no audio).  Greedy, so a transcription does not invent words."""
    graph = {"1": {"class_type": "CLIPLoader", "inputs": {"clip_name": config.LYRICS_MODEL, "type": "stable_diffusion"}}}
    for index, name in enumerate(audio_files or [None]):
        base = 10 + index * 3
        inputs = {"clip": ["1", 0], "prompt": prompt, "max_length": max_length, "thinking": False, "sampling_mode": "off"}
        if name:
            graph[str(base)] = {"class_type": "LoadAudio", "inputs": {"audio": name}}
            inputs["audio"] = [str(base), 0]
        graph[str(base + 1)] = {"class_type": "TextGenerate", "inputs": inputs}
        graph[str(base + 2)] = {"class_type": "PreviewAny", "inputs": {"source": [str(base + 1), 0]}}
    return graph


# What to try when the GPU runs out, by job.
OOM_HINTS = {
    "train": "Close anything else using the GPU, or set TRAIN_MAX_MINUTES to a lower number (see the README), and train again.",
    "render": "Close anything else using the GPU, or lower the length cap, and render again.",
    "plan": "Close anything else using the GPU, or lower the length cap, and plan again.",
}


def out_of_memory(kind: str) -> str:
    return "the GPU ran out of memory. " + OOM_HINTS.get(kind, "Close anything else using the GPU and try again.")


def _engine_failure(kind: str, job: dict) -> str | None:
    """A failure the engine reported, in plain words when there are some for it."""
    return out_of_memory(kind) if OUT_OF_MEMORY.search(_engine_error(job)) else None


# Written by the engine as its job thread dies (engine/custom_nodes/yue2_harmony/watch.py).
ENGINE_FAULT = "yeufonic/engine-fault.json"


def _engine_fault(prompt_id: str, since: float = 0.0) -> dict | None:
    """The engine's note of the error that killed its job thread, if it is about
    this job: the job it was running, written after this one was sent. A note with
    no job id is taken on its time alone."""
    if not config.ENGINE_OUTPUT_DIR:
        return None
    try:
        fault = json.loads((config.ENGINE_OUTPUT_DIR / ENGINE_FAULT).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    if not isinstance(fault, dict) or float(fault.get("at") or 0) < since:
        return None
    if fault.get("prompt_id") and fault["prompt_id"] != prompt_id:
        return None
    if not fault.get("prompt_id") and not since:
        return None
    return fault


RESTART = " The engine can't run anything else until it is restarted."


def _lost(kind: str, since: float, prompt_id: str) -> str | None:
    """Why the engine came back without a job, from the surest word first: the error
    it sent for the job, then its note as the job thread died, then, from an engine
    built before that note, its log, and last that it stopped answering."""
    sent = ENGINE.failure(prompt_id) if hasattr(ENGINE, "failure") else None
    if sent:
        return out_of_memory(kind) if OUT_OF_MEMORY.search(sent) else "engine error: " + sent
    fault = _engine_fault(prompt_id, since)
    if fault:
        if fault.get("out_of_memory"):
            return out_of_memory(kind)
        return f"the engine stopped during this job: {fault.get('type')}: {fault.get('message')}"
    if getattr(ENGINE, "oom_at", 0) >= since:
        return out_of_memory(kind)
    if getattr(ENGINE, "offline_at", 0) >= since:
        if kind == "train":
            return ("the engine stopped during this job and came back without it (often caused by running out of "
                    "system RAM — 32 GB+ RAM is recommended for LoRA training; on WSL2 set memory=32GB in "
                    ".wslconfig). The log may say why.")
        return "the engine stopped during this job and came back without it. The log may say why."
    return None


def _engine_error(job: dict) -> str:
    """What went wrong, from the engine's own report: the node and its exception.
    The report also carries the node's inputs, which for audio is the waveform as
    numbers, so its tail says nothing useful."""
    messages = (job or {}).get("status", {}).get("messages") or []
    for item in messages:
        if isinstance(item, (list, tuple)) and len(item) == 2 and item[0] == "execution_error" and isinstance(item[1], dict):
            data = item[1]
            kind = str(data.get("exception_type") or "error").rsplit(".", 1)[-1]
            text = " ".join(str(data.get("exception_message") or "").split())
            node = data.get("node_type") or ""
            return (f"{node}: " if node else "") + f"{kind}: {text}"[:300]
    return json.dumps(messages)[-300:]


# The transcriber refuses a whole song when a note is still sounding at the very end
# of the audio: its beat grid stops short of the end, and a note there fits no cell.
# A song ending on a long held chord failed at 315.51 s of 315.53, and cut at four
# minutes, again at 239.94 s of 240.  So what it is given always ends cleanly -- a short fade
# and a few seconds of silence -- which costs nothing the score needs.  A corpus song
# that still fails is tried melody-only, then on its first four minutes, as the
# trainer does.  (A cover gets the clean ending but no shortening: its score is the
# whole song.)
FADE_SECONDS = 2
PAD_SECONDS = 5
TRANSCRIBE_TRIES = (("full", None), ("melody", None), ("full", 240), ("melody", 240))


def _ended_copy(src: Path, dest: Path, seconds: float | None = None) -> Path:
    """The recording as the transcriber should hear it: faded over its last seconds
    and followed by silence, shortened first when asked.  FLAC, with no tags."""
    length = identities.probe(src).get("duration") or 0.0
    end = min(length, seconds) if seconds else length
    chain = (f"atrim=0:{end:.3f},afade=t=out:st={max(0.0, end - FADE_SECONDS):.3f}:d={FADE_SECONDS},"
             f"apad=pad_dur={PAD_SECONDS}")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-map_metadata", "-1", "-af", chain,
                    "-c:a", "flac", str(dest)], check=True, capture_output=True, timeout=300)
    return dest


async def _transcribe_corpus_song(kind: str, song_id: str, staged: Path, folder: Path) -> tuple[str, str]:
    """The score, and how it was got: "" the first way, else what it took."""
    failed: Exception | None = None
    for mode, seconds in TRANSCRIBE_TRIES:
        path = await asyncio.to_thread(_ended_copy, staged, folder / f"engine-copy-ended{f'-{seconds}s' if seconds else ''}.flac",
                                       seconds)
        name = await _upload(path, f"identity-{song_id}-{path.stem}{path.suffix}")
        graph = build_transcribe_graph(name, mode)
        try:
            job = await _run_graph(kind, song_id, graph)
        except RuntimeError as exc:
            # A stop, a timeout or a lost engine is not the song's fault: no retry.
            # Running out of memory is worth them too: melody only, or the first
            # four minutes, asks less of the card.
            if not str(exc).startswith(("engine error", "the GPU ran out of memory")) or song_id in STOPPED_SONGS:
                raise
            failed = exc
            log.warning("Transcription of corpus song %s failed (%s%s), trying another way: %s", song_id, mode,
                     f", first {seconds}s" if seconds else "", str(exc)[:160])
            continue
        # Without the rest bars the silence after the song became (see _ended_copy).
        abc = instrumental.trim_added_silence(extract_text_output(job, "SheetSage2AudioToABC", "PreviewAny") or "",
                                              PAD_SECONDS)
        if abc.count("|") >= 4:
            if (mode, seconds) == TRANSCRIBE_TRIES[0]:
                return abc, ""
            return abc, ("melody only" if mode == "melody" else "melody and chords") + \
                (f", first {seconds // 60} minutes" if seconds else "")
    raise failed or RuntimeError("the transcription came back empty")


def _texts_in_order(job: dict) -> list[str]:
    outputs = (job or {}).get("outputs") or {}
    return [outputs[nid]["text"][0] for nid in sorted(outputs, key=int) if outputs[nid].get("text")]


async def _run_graph(kind: str, ref_id: str, graph: dict) -> dict:
    since = time.time()
    prompt_id = await ENGINE.submit(graph)
    CURRENT.clear()
    CURRENT.update({"kind": kind, "id": ref_id, "prompt_id": prompt_id, "started": time.time()})
    try:
        outcome, job = await _wait_for(kind, ref_id, prompt_id)
        if outcome != "done":
            if outcome in ("cancelled", "timeout", "yield"):
                await ENGINE.cancel(prompt_id)
            if outcome == "yield":
                raise ArtYielded()
            if outcome == "dead":
                raise RuntimeError((_lost(kind, since, prompt_id) or "the engine stopped running jobs.") + RESTART)
            raise RuntimeError({"cancelled": "cancelled", "timeout": "timed out"}.get(outcome)
                               or _lost(kind, since, prompt_id) or "the engine lost the job")
        if job.get("status", {}).get("status_str") != "success":
            raise RuntimeError(_engine_failure(kind, job) or "engine error: " + _engine_error(job))
        return job
    finally:
        ENGINE.forget(prompt_id)
        CURRENT.clear()
        CANCELLED.discard(ref_id)


def _without_tags(src: Path, folder: Path) -> Path:
    """A copy of the audio with its tags dropped, or the original if that fails.

    The engine reads audio with PyAV, and a tag it cannot decode raises inside it:
    an mp3 carrying a mangled lyrics frame failed the whole score step with
    "UnicodeDecodeError: 'utf-8' codec can't decode byte 0xfe".  ffmpeg reads the
    same file happily, and nothing here wants the tags, so they go before the
    upload."""
    dest = folder / ("engine-copy" + src.suffix)
    try:
        subprocess.run(
            ["ffmpeg", "-v", "error", "-y", "-i", str(src), "-map_metadata", "-1",
             "-c", "copy", str(dest)],
            check=True, capture_output=True, timeout=120,
        )
        if dest.exists() and dest.stat().st_size > 0:
            return dest
    except (subprocess.SubprocessError, OSError) as exc:
        log.warning("could not strip the tags from %s: %s", src.name, exc)
    return src


async def _upload(path: Path, name: str) -> str:
    data = await asyncio.to_thread(path.read_bytes)
    result = await ENGINE.upload(name, data)
    if not result.get("name"):
        raise RuntimeError("the engine did not accept the audio")
    return result["name"]


# ------------------------------------------------------------ animated covers (#86)
def can_animate() -> bool:
    """Whether the engine has the animated-cover node (a ComfyUI engine built with it)."""
    return bool((getattr(ENGINE, "options", None) or {}).get("animate"))


def can_ltx() -> bool:
    """Whether the engine can make an animated cover with the video model (all 5 LTX-2.5 files and nodes installed)."""
    return bool((getattr(ENGINE, "options", None) or {}).get("ltx"))


def ltx_missing() -> list[str]:
    """Which of the 5 LTX-2.5 model files are missing from the engine, if any."""
    return list((getattr(ENGINE, "options", None) or {}).get("ltx_missing") or [])


def can_ltx_cond_cache() -> bool:
    """Whether the engine supports YeufonicSaveCond/YeufonicLoadCond batch prompt encoding."""
    return bool((getattr(ENGINE, "options", None) or {}).get("cond_cache"))


def can_ltx_guide() -> bool:
    """Whether the engine supports LTXVAddLatentGuide/LTXVCropGuides for pre-frame singer portrait anchoring."""
    return bool((getattr(ENGINE, "options", None) or {}).get("ltx_guide"))


def can_ltx_latent_cache() -> bool:
    """Whether the engine supports YeufonicSaveLatent/YeufonicLoadLatent for Draft -> High Quality Stage-2 upgrade."""
    return bool((getattr(ENGINE, "options", None) or {}).get("ltx_latent_cache"))


def can_ltx_clip_frames() -> bool:
    """Whether the engine supports YeufonicLoadClipFrames for 9-frame momentum-preserving chained continuations."""
    return bool((getattr(ENGINE, "options", None) or {}).get("ltx_clip_frames"))


def _norm_ltx_quality(q: str | None) -> str:
    if q in ("draft", "fast"):
        return "draft"
    return "standard"


FLUX2_REF_SIZES = {"square": (1024, 1024), "landscape": (1152, 640), "vertical": (640, 1152)}


async def _draw_with_refs_on_engine(tag: str, description: str, uploaded_refs: list[str],
                                    width: int = 1024, height: int = 1024,
                                    seed: int | None = None) -> tuple[bytes, str]:
    """Draw a reference-anchored still via FLUX.2 Klein ReferenceLatent when available (preserving face/attire
    and/or surroundings across shots), falling back to the standard local or external drawer otherwise."""
    used_seed = int(seed) if seed is not None else int(time.time() * 1000) % 2**31
    if artwork.flux2_ref_ready():
        graph = artwork.reference_picture_graph(
            description, uploaded_refs, used_seed, f"yeufonic/ref-{tag}", width=width, height=height
        )
        job = await _run_graph("art", tag, graph)
        item = next((out["images"][0] for out in _outputs_of(job, ("SaveImage",)) if out.get("images")), None)
        if not item:
            raise RuntimeError("the engine drew no picture")
        config.WORK_DIR.mkdir(parents=True, exist_ok=True)
        dest = config.WORK_DIR / f"ref-{tag}.png"
        try:
            await ENGINE.download(item, dest)
            data = await asyncio.to_thread(dest.read_bytes)
        finally:
            dest.unlink(missing_ok=True)
            _drop_engine_output(item)
        pair = artwork.flux2_ref_files()
        painter = "FLUX.2 Klein 9B" if (pair and "9b" in pair[0].lower()) else "FLUX.2 Klein 4B"
        return data, painter
    drawer = artwork.resolve_drawer(None)
    if drawer == "local":
        return await _draw_on_engine(tag, description, as_given=True, seed=used_seed), artwork.resolve_klein_name(None)
    if drawer == "external":
        return await artwork.draw(description, as_given=True), artwork.resolve_image_model(None)
    raise RuntimeError("no image generator is set up yet")


SINGER_ANGLE_SPECS = (
    ("Medium-close",
     "Reframe the exact same scene and subject from the reference image as a comfortable chest-up medium-close "
     "camera shot with generous headroom above the head (not a tight extreme close-up). Keep the exact same person, "
     "face, eyes, head, surface details, attire or bare skin, props, expression, colour grading, lighting, and exact "
     "background environment from the reference image completely unchanged, adding no new features or accessories. "
     "Only move the camera moderately closer with shallow depth of field."),
    ("3/4 side",
     "Reframe the exact same scene and subject from the reference image from a distinct three-quarter side camera "
     "angle, waist-up framing with generous headroom, subject angled 30 degrees to the side while glancing toward "
     "the camera. Keep the exact same person, face, eyes, head, surface details, attire or bare skin, props, "
     "expression, colour grading, lighting, and exact background environment from the reference image completely "
     "unchanged, adding no new features or accessories. Only move the camera to a side three-quarter angle."),
    ("Wide angle",
     "Reframe the exact same scene and subject from the reference image from a much wider environmental camera "
     "distance showing full upper body and noticeably more of the exact same room or surroundings on both sides and "
     "above. Keep the exact same person, face, eyes, head, surface details, attire or bare skin, props, expression, "
     "colour grading, lighting, and exact background environment from the reference image completely unchanged, "
     "adding no new features or accessories. Only pull the camera well back."),
)


async def generate_singer_angles(take_id: str, singer_spec: str = "", place_hint: str = "",
                                 looks_hint: str = "", fmt: str = "square") -> tuple[list[str], str]:
    """Generate 3 consistent companion camera angles anchored purely to the selected singer portrait via FLUX.2 Klein
    ReferenceLatent so verses, choruses and bridges cut between real camera setups without changing the singer or
    overriding their actual portrait with stale cover/place text."""
    if songs_in_flight() or any(j.get("state") == "running" for j in animation.JOBS.values()):
        raise RuntimeError("the GPU is busy right now: wait until the current job finishes")
    drawer = artwork.resolve_drawer(None)
    if drawer == "none" and not artwork.flux2_ref_ready():
        raise RuntimeError("no image generator is set up yet")
    settings = animation.load_settings(take_id)
    if singer_spec:
        settings = animation.clean_settings({**settings, "ltx_singer": singer_spec})
    src = animation.singer_picture(take_id, settings)
    if not src.is_file():
        raise RuntimeError("pick or draw a singer portrait first")
    w, h = FLUX2_REF_SIZES.get(fmt, (1024, 1024))
    token = os.urandom(4).hex()
    uploaded_refs: list[str] = []
    if artwork.flux2_ref_ready():
        uploaded_refs.append(await _upload(src, f"ang-{token}-ref.png"))
    # Only fall back to text hints when ReferenceLatent is unavailable; with a reference latent, stale Looks or
    # cover-derived Place text contradicts the portrait (e.g. moving an indoor portrait into a desert or adding clothes).
    fallback_tail = ""
    if not uploaded_refs:
        if looks_hint and looks_hint.strip():
            fallback_tail += f" Subject details: {looks_hint.strip()[:260]}."
        if place_hint and place_hint.strip():
            fallback_tail += f" Same surroundings: {place_hint.strip()[:260]}."
    angles: list[str] = []
    painter = "FLUX.2 Klein"
    base_seed = int(time.time() * 1000) % 2**30
    try:
        for idx, (label, tmpl) in enumerate(SINGER_ANGLE_SPECS):
            prompt = f"{tmpl}{fallback_tail}"
            png, painter = await _draw_with_refs_on_engine(
                f"ang-{token}-{idx}", prompt, uploaded_refs, width=w, height=h, seed=base_seed + idx * 17
            )
            pool_id = artwork.add_to_pool(png, name=f"Singer · {label}", take_id=take_id, kind="angle")
            angles.append(f"u:{pool_id}")
    finally:
        _drop_engine_inputs(f"ang-{token}-*")
    # Persist new angles immediately so replaced orphan angles for this take can be pruned cleanly.
    cur_settings = animation.load_settings(take_id)
    if singer_spec:
        cur_settings["ltx_singer"] = singer_spec
    cur_settings["ltx_singer_angles"] = angles
    animation.save_settings(take_id, cur_settings)
    pruned = artwork.prune_pool_unused(take_id=take_id, kinds=("angle",),
                                       exclude={a[2:] for a in angles if a.startswith("u:")})
    log.info("Generated %d consistent singer angles for take %s with %s (pruned %d replaced)",
             len(angles), take_id, painter, pruned)
    return angles, painter


async def generate_section_keyframes(take_id: str, sections_list: list[dict[str, Any]],
                                     place_hint: str = "", looks_hint: str = "", singer_spec: str = "",
                                     who: str = "place", fmt: str = "square") -> tuple[dict[str, str], str]:
    """Generate fresh, distinct narrative keyframe stills for one or more storyboard sections via FLUX.2 Klein
    text-to-image unified by Line 1's shared visual style/palette/lighting (never spatial-cloning the album cover)."""
    if songs_in_flight() or any(j.get("state") == "running" for j in animation.JOBS.values()):
        raise RuntimeError("the GPU is busy right now: wait until the current job finishes")
    drawer = artwork.resolve_drawer(None)
    if drawer == "none" and not artwork.flux2_ref_ready():
        raise RuntimeError("no image generator is set up yet")
    if not sections_list:
        raise RuntimeError("no sections provided for keyframe generation")
    w, h = FLUX2_REF_SIZES.get(fmt, (1024, 1024))
    token = os.urandom(4).hex()

    style_clean = animation.sanitize_signage(
        re.sub(r"^\s*Line\s+\d+\s*:\s*", "", " ".join(str(place_hint or "").split()), flags=re.I)[:360]
    )
    looks_clean = " ".join(str(looks_hint or "").split())[:220]
    who_rule = {
        "place": "There are no people in the frame.",
        "singer": "If the singer appears in the shot, show them from behind, in silhouette, or from a wide distance "
                  "within the scene, never looking at the camera.",
        "people": "Any people visible are seen from behind, in silhouette, at a distance, or close-up hands/feet, "
                  "never facing the camera.",
    }.get(who, "There are no people facing the camera.")

    out: dict[str, str] = {}
    painter = "FLUX.2 Klein"
    base_seed = int(time.time() * 1000) % 2**30
    for idx, item in enumerate(sections_list[:20]):
        cue = str(item.get("cue") or "").strip().lower()
        if not cue:
            continue
        sec_text = animation.sanitize_signage(" ".join(str(item.get("text") or "").split())[:520])
        words = " ".join(str(item.get("words") or "").split())[:180]
        body = sec_text or (f'Atmospheric cinematic scene capturing the spirit of: "{words}".' if words else style_clean)
        if not body:
            body = "A cinematic narrative film still."
        is_stylized = bool(re.search(
            r"\b(?:illustrat|animat|cartoon|comic|anime|cel[- ]shad|hand[- ]drawn|graphic novel|paint(?:ing|erly)|watercolor|inked)\b",
            f"{style_clean} {body}", re.I,
        ))
        opener = (
            "Visual keyframe matching the exact illustration or animation art style of the shared world."
            if is_stylized else
            "Cinematic 35mm film still, realistic unretouched photography, natural depth of field."
        )
        parts = [
            opener,
            body if body.endswith((".", "!", "?")) else body + ".",
        ]
        if style_clean and style_clean.lower() not in body.lower():
            parts.append(f"Shared film look, palette and atmosphere: {style_clean}.")
        if words and not sec_text:
            parts.append(f'Visual mood inspired by the lyric: "{words}".')
        if who == "singer" and looks_clean and animation.PEOPLE_RE.search(body):
            parts.append(f"If the singer appears, match their appearance and attire ({looks_clean}) seen from behind or at a distance.")
        parts.append(who_rule)
        parts.append("Bare unlabeled architectural surfaces, plain unbranded walls and vehicles, abstract glowing light fixtures with clean blank surfaces and softly out-of-focus background.")
        prompt = " ".join(parts)
        png, painter = await _draw_with_refs_on_engine(
            f"kf-{token}-{idx}", prompt, [], width=w, height=h, seed=base_seed + idx * 29
        )
        pool_id = artwork.add_to_pool(png, name=f"Keyframe · {cue}", take_id=take_id, kind="keyframe")
        out[cue] = f"u:{pool_id}"
    if out:
        cur_settings = animation.load_settings(take_id)
        merged_pics = {**(cur_settings.get("ltx_section_pics") or {}), **out}
        cur_settings["ltx_section_pics"] = merged_pics
        board = dict(cur_settings.get("ltx_board") or {})
        if board:
            secs = dict(board.get("sections") or {})
            for cue, ref in out.items():
                sec_entry = dict(secs.get(cue) or {"text": "", "camera": "auto", "new": False})
                sec_entry["picture"] = ref
                secs[cue] = sec_entry
            board["sections"] = secs
            cur_settings["ltx_board"] = board
        animation.save_settings(take_id, cur_settings)
        pruned = artwork.prune_pool_unused(take_id=take_id, kinds=("keyframe",),
                                           exclude={v[2:] for v in out.values() if v.startswith("u:")})
    else:
        pruned = 0
    log.info("Generated %d narrative section keyframe(s) for take %s with %s (pruned %d replaced)",
             len(out), take_id, painter, pruned)
    return out, painter


async def generate_portrait_to_pool(prompt: str, *, take_id: str = "", kind: str = "portrait") -> tuple[str, str]:
    """Draw a singer portrait or scene still directly into the shared uploads pool (never touching any take's cover).
    Uses the configured local FLUX/FIBO drawer or external image drawer."""
    clean_prompt = " ".join(str(prompt or "").split())[:1500]
    if not clean_prompt:
        raise RuntimeError("a portrait description is required")
    drawer = artwork.resolve_drawer(None)
    if drawer == "none":
        raise RuntimeError("no image generator is set up yet")
    if drawer == "local":
        if songs_in_flight() or any(j.get("state") == "running" for j in animation.JOBS.values()):
            raise RuntimeError("the GPU is busy right now: wait until the current job finishes")
        tag = f"portrait-{os.urandom(4).hex()}"
        drawn = await _draw_on_engine(tag, clean_prompt, as_given=True)
        painter = artwork.resolve_klein_name(None)
    else:
        drawn = await artwork.draw(clean_prompt, as_given=True)
        painter = artwork.resolve_image_model(None)
    pool_id = artwork.add_to_pool(drawn, name=clean_prompt[:60], take_id=take_id, kind=kind)
    log.info("Generated pool image %s (%s) with %s", pool_id, kind, painter)
    return pool_id, painter


def start_animation(job: dict) -> None:
    """Queue an animation behind the song work, in the GPU lane: it never runs beside a render."""
    QUEUE.put_nowait({"kind": "animate", "id": job["id"]})


async def cancel_animation(job_id: str) -> bool:
    """Stop an animation: one still waiting is dropped when the lane reaches it, one running is cancelled on the
    engine."""
    job = animation.JOBS.get(job_id)
    if not job or job["state"] not in ("queued", "running"):
        return False
    if job["state"] == "queued":
        job.update(state="cancelled", finished=time.time())
        return True
    CANCELLED.add(job_id)
    if CURRENT.get("id") == job_id and CURRENT.get("prompt_id"):
        await ENGINE.cancel(CURRENT["prompt_id"])
    return True


SINGER_FRAME_AT = (1.5, 3.0, 4.5)     # seconds into a singer shot made from the picture: the next sections' starts


def _find_cached_vocal(take_id: str, audio_path: Path) -> Path | None:
    """Return an existing isolated vocal file for this take if one is already on disk, avoiding redundant separation."""
    vp = voice_parts_folder(audio_path) / "vocal.flac"
    if vp.is_file() and vp.stat().st_size > 0:
        return vp
    hp = harmony_parts(audio_path) / "vocal.flac"
    if hp.is_file() and hp.stat().st_size > 0:
        return hp
    lp = library.vocal_path(audio_path)
    if lp.is_file() and lp.stat().st_size > 0:
        return lp
    cached = animation.folder(take_id) / "vocal.flac"
    stamp_file = animation.folder(take_id) / "vocal.json"
    if cached.is_file() and stamp_file.is_file():
        try:
            st = audio_path.stat()
            saved = json.loads(stamp_file.read_text(encoding="utf-8"))
            if saved.get("stamp") == [int(st.st_size), int(st.st_mtime_ns)]:
                return cached
        except (OSError, ValueError):
            pass
    return None


def _pick_ltx_vocal_model() -> str:
    """Prefer RoFormer Karaoke (lead vocal only) -> BS-RoFormer -> Demucs for isolating vocals for lip-sync."""
    for candidate in ("roformer_karaoke", "bs_roformer"):
        if not stems.missing_roformer_checkpoints(candidate) and _can_separate_on_engine(candidate):
            return candidate
    return "htdemucs"


async def _resolve_ltx_vocal(take: dict, staged: Path, job: dict) -> Path | None:
    """Ensure a clean isolated vocal stem exists for LTX lip-sync conditioning on singer shots.
    Reuses recorded-voice or cached stems when present, else separates once on the GPU and caches beside animations."""
    if take.get("kind") == "instrumental" or not job["settings"].get("ltx_vocal_audio", True):
        return None
    take_id, job_id = take["id"], job["id"]
    audio_path = Path(take["audio_path"])
    existing = _find_cached_vocal(take_id, audio_path)
    if existing:
        log.info("animation %s: reusing isolated vocal %s for lip-sync", job_id, existing.name)
        return existing
    if job_id in CANCELLED:
        raise RuntimeError("cancelled")
    model = _pick_ltx_vocal_model()
    job["stage"] = "Separating the vocal for lip-sync"
    job["progress"] = 0.02
    dest_dir = animation.folder(take_id) / ".vocal-tmp"
    dest_dir.mkdir(parents=True, exist_ok=True)
    try:
        done = await separate_stems(staged, dest_dir, model, ["vocals"], "flac", work_root=config.WORK_DIR)
        got = Path((done.get("stems") or {}).get("vocals") or "")
        if got.is_file() and got.stat().st_size > 0:
            final_vocal = animation.folder(take_id) / "vocal.flac"
            got.replace(final_vocal)
            st = audio_path.stat()
            (animation.folder(take_id) / "vocal.json").write_text(
                json.dumps({"stamp": [int(st.st_size), int(st.st_mtime_ns)], "model": model}),
                encoding="utf-8",
            )
            log.info("animation %s: isolated vocal with %s (%s)", job_id, model, done.get("device"))
            return final_vocal
    except asyncio.CancelledError:
        raise
    except Exception as exc:  # noqa: BLE001
        log.warning("animation %s: vocal separation failed (%s), using full mix", job_id, exc)
    finally:
        shutil.rmtree(dest_dir, ignore_errors=True)
    return None


async def _ensure_ltx_sync(take: dict, vocal_path: Path | None, job: dict) -> dict | None:
    """Return cached MMS-FA lyric alignment (.sync.json), or run it on GPU once when lyrics and a vocal stem exist."""
    words = library.sung_words(take.get("kind"), take.get("lyrics"))
    if not words:
        return None
    audio_path = Path(take["audio_path"])
    cached = forced_align.load_sync(audio_path, words)
    if cached:
        return cached
    if not vocal_path or not vocal_path.is_file():
        return None
    if not (_engine_can("align") or forced_align.model_downloaded()):
        return None
    if job["id"] in CANCELLED:
        raise RuntimeError("cancelled")
    job["stage"] = "Syncing lyrics to the vocal"
    job["progress"] = 0.03
    try:
        res = await align_lyrics(vocal_path, words)
        if res and res.get("lines"):
            forced_align.save_sync(audio_path, words, res)
            log.info("animation %s: synced %d lyric lines via %s", job["id"], len(res["lines"]), res.get("engine"))
            return res
    except asyncio.CancelledError:
        raise
    except Exception as exc:  # noqa: BLE001
        log.warning("animation %s: lyric sync failed (%s), falling back to score timing", job["id"], exc)
    return None


def _make_shot_thumb(clip: Path, dest: Path) -> None:
    """Save a small JPEG thumbnail from a finished LTX shot clip for the live shots strip."""
    tmp = dest.with_suffix(".tmp.jpg")
    for at in ("0.5", "0.0"):
        res = subprocess.run(
            ["ffmpeg", "-v", "error", "-y", "-ss", at, "-i", str(clip), "-frames:v", "1",
             "-vf", "scale=320:-2", "-q:v", "4", str(tmp)],
            capture_output=True, timeout=30,
        )
        if res.returncode == 0 and tmp.is_file() and tmp.stat().st_size > 0:
            tmp.replace(dest)
            return
    tmp.unlink(missing_ok=True)


async def _ensure_ltx_beats(take: dict, job: dict) -> dict | None:
    """Return cached or freshly detected Beat This! beats/downbeats so shot cuts lock onto beat 1 of sections."""
    audio_path = Path(take["audio_path"])
    cached = animation.load_cached_beats(audio_path, take.get("abc"))
    if cached:
        return cached
    if job["id"] in CANCELLED:
        raise RuntimeError("cancelled")
    job["stage"] = "Finding the beats"
    job["progress"] = 0.035
    try:
        hint = clicktrack.parse_abc_bpm(take.get("abc"))
        beats = await asyncio.to_thread(clicktrack.detect_beats, audio_path, None, hint)
        log.info("animation %s: beat-tracked %.1f BPM (%d downbeats)", job["id"],
                 float(beats.get("bpm") or 0), len(beats.get("downbeats") or []))
        return beats
    except asyncio.CancelledError:
        raise
    except Exception as exc:  # noqa: BLE001
        log.warning("animation %s: beat detection failed (%s), falling back to phrase timing", job["id"], exc)
    return None


def _probe_video_frames(clip: Path, fallback: int) -> int:
    try:
        out = subprocess.run(
            ["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_packets",
             "-show_entries", "stream=nb_read_packets", "-of", "default=nw=1:nk=1", str(clip)],
            capture_output=True, text=True, timeout=30,
        ).stdout.strip()
        n = int(out or 0)
        return n if n > 0 else fallback
    except Exception:  # noqa: BLE001
        return fallback


def _cleanup_cond_cache(token: str) -> None:
    """Remove temporary pre-encoded conditioning .pt files from the shared engine output folder."""
    if not config.ENGINE_OUTPUT_DIR:
        return
    cond_dir = config.ENGINE_OUTPUT_DIR / "yeufonic" / "cond"
    if not cond_dir.is_dir():
        return
    for p in cond_dir.glob(f"c-{token}-*.pt"):
        with contextlib.suppress(OSError):
            p.unlink()


async def _batch_encode_ltx_conds(plan: list[dict], todo_indices: list[int], token: str, job: dict) -> dict[int, str]:
    """Encode all pending shot prompts in ONE Gemma 4 12B pass and evict the 14.6 GB text encoder before LTX diffusion."""
    if not can_ltx_cond_cache() or len(todo_indices) < 2:
        return {}
    job_id = job["id"]
    if job_id in CANCELLED:
        raise RuntimeError("cancelled")
    items = []
    mapping: dict[int, str] = {}
    for idx in todo_indices:
        cname = f"c-{token}-{idx}"
        prompt_text = (plan[idx].get("enhanced") or "").strip() or plan[idx]["prompt"]
        items.append((cname, prompt_text))
        mapping[idx] = cname
    job["stage"] = f"Encoding {len(items)} shot prompts"
    job["progress"] = 0.04
    try:
        graph = animation.ltx_batch_encode_graph(items)
        await _run_graph("animate", job_id, graph)
        log.info("animation %s: batch-encoded %d prompts with Gemma 4 12B upfront", job_id, len(items))
        with contextlib.suppress(Exception):
            await ENGINE.free()
        return mapping
    except asyncio.CancelledError:
        raise
    except Exception as exc:  # noqa: BLE001
        if job_id in CANCELLED or "cancelled" in str(exc).lower():
            raise
        log.warning("animation %s: batch prompt encoding failed (%s), encoding per shot instead", job_id, exc)
        _cleanup_cond_cache(token)
        return {}


def _extract_clip_tail(clip_path: Path, count: int, w: int, h: int, dest: Path) -> bool:
    """Extract the exact last `count` frames of `clip_path` into a short high-quality mp4 so the next chained LTX
    shot inherits true 3D velocity and direction instead of reversing motion from a single static end frame."""
    if count <= 1 or not clip_path.is_file():
        return False
    total = _probe_video_frames(clip_path, 0)
    if total < count:
        return False
    start_idx = max(0, total - count)
    res = subprocess.run(
        ["ffmpeg", "-v", "error", "-y", "-i", str(clip_path),
         "-vf", f"trim=start_frame={start_idx},setpts=PTS-STARTPTS,"
                f"scale={w}:{h}:force_original_aspect_ratio=increase:flags=lanczos,"
                f"crop={w}:{h}:(iw-ow)/2:(ih-oh)/2",
         "-frames:v", str(count), "-c:v", "libx264", "-preset", "ultrafast", "-crf", "10",
         "-pix_fmt", "yuv420p", "-an", str(dest)],
        capture_output=True, timeout=60,
    )
    return res.returncode == 0 and dest.is_file() and dest.stat().st_size > 0


def _concat_ltx_clips(clips: list[Path], plan: list[dict], out_w: int, out_h: int, length: float, silent: Path) -> None:
    """Join completed LTX part clips (with exact xfade transitions on scene cuts when requested, or fast concat for
    hard cuts) and scale to target output size with zero A/V drift."""
    cmd = ["ffmpeg", "-v", "error", "-y"]
    for c in clips:
        cmd += ["-i", str(c)]

    has_xfade = any(
        i > 0 and plan[i].get("new", True) and (plan[i].get("transition") or "cut") != "cut"
        and int(plan[i].get("overlap") or 0) >= 2
        for i in range(len(clips))
    )
    fps = animation.LTX_FPS

    if not has_xfade or len(clips) == 1:
        chains = []
        for i in range(len(clips)):
            trim_n = 0 if plan[i].get("new", True) else max(1, int(plan[i].get("overlap") or 1))
            trim = f"trim=start_frame={trim_n}," if trim_n > 0 else ""
            chains.append(f"[{i}:v]{trim}setpts=PTS-STARTPTS[v{i}]")
        joined = "".join(f"[v{i}]" for i in range(len(clips)))
        graph_txt = ";".join(chains) + f";{joined}concat=n={len(clips)}:v=1:a=0," \
            f"tpad=stop_mode=clone:stop_duration=2,scale={out_w}:{out_h}:flags=lanczos,setsar=1,fps={fps}[out]"
    else:
        chains = []
        frame_counts = [_probe_video_frames(c, int(plan[i].get("frames") or 1)) for i, c in enumerate(clips)]
        for i in range(len(clips)):
            trim_n = 0 if plan[i].get("new", True) else max(1, int(plan[i].get("overlap") or 1))
            trim = f"trim=start_frame={trim_n}," if trim_n > 0 else ""
            chains.append(
                f"[{i}:v]{trim}setpts=PTS-STARTPTS,scale={out_w}:{out_h}:flags=lanczos,setsar=1,"
                f"fps={fps},format=yuv420p,settb=1/{fps}[v{i}]"
            )
        # Group consecutive hard-cut shots into scenes so each concat restores CFR (fps=24) before xfade
        # (ffmpeg's concat filter drops stream frame rate to 1/0, which xfade rejects).
        scenes: list[dict] = [{"indices": [0], "frames": frame_counts[0], "transition": "cut", "overlap": 0}]
        for i in range(1, len(clips)):
            trim_n = 0 if plan[i].get("new", True) else max(1, int(plan[i].get("overlap") or 1))
            clip_f = frame_counts[i] - trim_n
            ov = int(plan[i].get("overlap") or 0)
            tr = plan[i].get("transition") or "cut"
            if plan[i].get("new", True) and tr != "cut" and ov >= 2 and clip_f > ov + 2:
                scenes.append({"indices": [i], "frames": clip_f, "transition": tr, "overlap": ov})
            else:
                scenes[-1]["indices"].append(i)
                scenes[-1]["frames"] += clip_f
        scene_labels: list[str] = []
        for s_idx, sc in enumerate(scenes):
            if len(sc["indices"]) == 1:
                scene_labels.append(f"v{sc['indices'][0]}")
            else:
                ins = "".join(f"[v{j}]" for j in sc["indices"])
                lbl = f"s{s_idx}"
                chains.append(
                    f"{ins}concat=n={len(sc['indices'])}:v=1:a=0,setpts=PTS-STARTPTS,setsar=1,"
                    f"fps={fps},settb=1/{fps}[{lbl}]"
                )
                scene_labels.append(lbl)
        cur_label = scene_labels[0]
        cur_frames = scenes[0]["frames"]
        for k in range(1, len(scenes)):
            sc = scenes[k]
            ov = sc["overlap"]
            tr = sc["transition"]
            nxt = f"x{k}"
            if tr != "cut" and ov >= 2 and cur_frames > ov + 2 and sc["frames"] > ov + 2:
                dur = ov / float(fps)
                offset = (cur_frames - ov) / float(fps)
                chains.append(
                    f"[{cur_label}][{scene_labels[k]}]xfade=transition={tr}:"
                    f"duration={dur:.6f}:offset={offset:.6f},fps={fps},settb=1/{fps}[{nxt}]"
                )
                cur_frames = cur_frames + sc["frames"] - ov
            else:
                chains.append(
                    f"[{cur_label}][{scene_labels[k]}]concat=n=2:v=1:a=0,fps={fps},setsar=1,settb=1/{fps}[{nxt}]"
                )
                cur_frames = cur_frames + sc["frames"]
            cur_label = nxt
        chains.append(f"[{cur_label}]tpad=stop_mode=clone:stop_duration=2,fps={fps}[out]")
        graph_txt = ";".join(chains)

    cmd += ["-filter_complex", graph_txt, "-map", "[out]", "-t", f"{length:.3f}", "-c:v", "libx264", "-preset", "fast",
            "-crf", "18", "-pix_fmt", "yuv420p", "-an", str(silent)]
    proc = subprocess.run(cmd, capture_output=True, text=True, timeout=1800)
    if proc.returncode != 0:
        err_lines = [ln.strip() for ln in (proc.stderr or "").splitlines() if ln.strip()]
        head = "; ".join(err_lines[:2]) if err_lines else f"exit status {proc.returncode}"
        log.error("ffmpeg concat failed (rc=%d): %s", proc.returncode, " | ".join(err_lines[:6]))
        raise RuntimeError(f"could not join the video clips ({head})")


async def _crop_upload_picture(take_id: str, settings: dict, pic_spec, w: int, h: int, work: Path, tag: str,
                               pdir: Path | None = None) -> str:
    """Crop a singer portrait/angle, section keyframe, private per-shot still, earlier cover, or the cover to (w, h)
    and upload to the engine."""
    out = work / f"{tag}.png"
    is_singer = False
    if pic_spec == "singer":
        src = animation.singer_picture(take_id, settings)
        is_singer = True
    elif isinstance(pic_spec, str) and pic_spec.startswith("singer:"):
        angles = animation.singer_angle_pictures(take_id, settings)
        try:
            aidx = int(pic_spec.split(":", 1)[1])
        except ValueError:
            aidx = 0
        src = angles[aidx % len(angles)] if angles else animation.singer_picture(take_id, settings)
        is_singer = True
    elif isinstance(pic_spec, str) and pic_spec.startswith("part:") and pdir is not None:
        cand = pdir / Path(pic_spec[5:]).name
        src = cand if cand.is_file() else animation.picture_for_cue(take_id, None)
    elif isinstance(pic_spec, str) and (pic_spec == "cover" or pic_spec.startswith("u:") or artwork.HISTORY_ID_RE.match(pic_spec)):
        src = animation.resolve_picture_spec(take_id, pic_spec)
    else:
        src = animation.picture_for_cue(take_id, None if pic_spec == "none" else pic_spec)
    top = "(ih-oh)/5" if is_singer else "(ih-oh)/2"
    await asyncio.to_thread(subprocess.run, ["ffmpeg", "-v", "error", "-y", "-i", str(src), "-vf",
                                             f"scale={w}:{h}:force_original_aspect_ratio=increase:flags=lanczos,"
                                             f"crop={w}:{h}:(iw-ow)/2:{top}",
                                             str(out)], check=True, capture_output=True, timeout=60)
    return await _upload(out, f"{tag}.png")


async def direct_ltx_cuts(take_id: str, settings: dict, plan: list[dict[str, Any]],
                          title: str = "", style: str = "") -> tuple[dict[str, dict[str, Any]], str]:
    """Ask Gemma (or external LLM) to choose SINGER / CUTAWAY / HOLD for every sung shot in `plan` based on the
    lyrics and narrative flow. Returns (director_cuts_map, writer_name)."""
    cutaways = settings.get("ltx_cutaways")
    if cutaways not in ("some", "many"):
        return {}, ""
    sung_indices = {i for i, p in enumerate(plan) if p.get("sung")}
    if len(sung_indices) < 2:
        return {}, ""
    gemma_ok = artwork.gemma_ready()
    ext_ok = llm.is_external_enabled()
    if not gemma_ok and not ext_ok:
        raise RuntimeError("Gemma (Lyric drafts install option) or an external LLM is required to direct cuts")
    board = settings.get("ltx_board") or {}
    style_world = re.sub(r"^\s*Line\s+\d+\s*:\s*", "", " ".join(str(board.get("place") or "").split()), flags=re.I)[:260]
    shots = [{
        "index": i,
        "section_cue": p.get("section_cue") or "",
        "at": p.get("at", 0.0),
        "until": p.get("until", 0.0),
        "sung": p.get("sung") or "",
    } for i, p in enumerate(plan)]
    section_of = {i: str(p.get("section_cue") or "") for i, p in enumerate(plan)}
    req = llm.director_cuts_request(title, style, shots, cutaways=cutaways, style_world=style_world)
    if gemma_ok:
        if songs_in_flight():
            raise RuntimeError("a song is being made right now: wait for it to finish")
        reply = await gemma_text(take_id, req, max_length=1024, temperature=0.85)
        writer = "Gemma"
    else:
        reply = await llm.video_storyline(req)
        writer = "external LLM"
    parsed = llm.parse_director_cuts(reply, sung_indices, section_of, cutaways=cutaways)
    if not parsed:
        raise RuntimeError("the editor reply did not produce a usable cut list; try again")
    return parsed, writer


async def _auto_direct_ltx_shots(take: dict, name: str, state: dict, settings: dict, pdir: Path,
                                 token: str, job: dict) -> None:
    """Expand cutaways, 2-line continuous scene holds, and multi-shot instrumental stretches into unique,
    lyric-grounded per-shot visual beats via Gemma (or external LLM), then auto-draw private FLUX.2 Klein stills
    for fresh shots stored in `pdir` (never cluttering uploads) before LTX-2.5 loads."""
    take_id, job_id = take["id"], job["id"]
    plan = state["parts"]
    board = settings.get("ltx_board") or {}
    board_secs = board.get("sections") if isinstance(board.get("sections"), dict) else {}
    raw_place = (board.get("place") or "").strip()
    if not raw_place:
        raw_place = (animation.parse_cues(settings.get("ltx_prompt") or "", [])[0] or "").splitlines()[0].strip() if (settings.get("ltx_prompt") or "").strip() else ""
    if not raw_place:
        raw_place = animation.ltx_prompt(take_id, {}).split("\n")[0].strip()
    style_world = re.sub(r"^\s*Line\s+\d+\s*:\s*", "", " ".join(raw_place.split()), flags=re.I)[:360]
    who = animation.story_shots_of(settings.get("ltx_prompt") or "") or (board.get("who") if board.get("who") in animation.STORY_WHO else "") or "place"
    looks = " ".join(str((board.get("looks") or animation.singer_of(settings.get("ltx_prompt") or "") or "")).split())[:220]

    # Classify every story/cutaway shot:
    # - Fresh fixed shots (already have a dedicated keyframe or custom prompt): context only ([ALREADY FILMED]).
    # - Fresh open shots: need their own unique lyric-grounded visual beat + private FLUX.2 still ([WRITE NEW]).
    # - Chained holds (away OR story with new=False): need a continuous evolution prompt ([CONTINUES SHOT N])
    #   so multi-clip unbroken takes keep evolving smoothly without drawing a redundant still.
    shot_specs: list[dict[str, Any]] = []
    target_indices: list[int] = []
    for p in plan:
        cam = p.get("camera")
        if cam not in ("story", "away"):
            continue
        idx = int(p["index"])
        is_cont = (not p.get("new") and idx > 0 and plan[idx - 1].get("camera") in ("away", "story"))
        if not p.get("new") and not is_cont:
            continue
        sec_cue = str(p.get("section_cue") or "").strip().lower()
        sec_idea = str((board_secs.get(sec_cue) or {}).get("text") or "").strip() if isinstance(board_secs.get(sec_cue), dict) else ""
        pic = p.get("picture")
        has_fixed_pic = isinstance(pic, str) and pic not in ("", "none", "singer") and not pic.startswith("part:")
        is_fixed = bool(p.get("custom_prompt") or (not is_cont and (has_fixed_pic or (idx == 0 and pic is None))))
        shot_specs.append({
            "index": idx,
            "section_cue": sec_cue,
            "camera": cam,
            "at": p["at"],
            "until": p["until"],
            "sung": p.get("sung") or "",
            "seed_idea": sec_idea or p.get("prompt") or "",
            "fixed": is_fixed,
            "continues": (idx - 1) if (is_cont and not is_fixed) else None,
        })
        if not is_fixed:
            target_indices.append(idx)

    if not target_indices:
        state["shots_directed"] = True
        animation.save_parts_plan(take_id, name, state)
        return

    # Phase 1: Per-shot LLM directing (batches of up to 18 open shots; never split a [CONTINUES SHOT N] from N).
    undirected = [i for i in target_indices if not plan[i].get("shot_directed")]
    gemma_ok = artwork.gemma_ready()
    ext_ok = llm.is_external_enabled()
    if undirected and (gemma_ok or ext_ok):
        job["stage"] = f"Directing {len(undirected)} unique shots"
        job["progress"] = 0.02
        prior_context: list[str] = []
        directed_total = 0
        chunk: list[dict[str, Any]] = []
        chunk_new = 0
        chunks: list[list[dict[str, Any]]] = []
        for sp_pos, sp in enumerate(shot_specs):
            if not sp["fixed"] and sp["index"] not in undirected:
                prior_context.append(f"SHOT {sp['index']}: {plan[sp['index']].get('shot_text') or plan[sp['index']]['prompt'][:140]}")
                continue
            chunk.append(sp)
            if not sp["fixed"]:
                chunk_new += 1
                next_continues_here = (
                    sp_pos + 1 < len(shot_specs)
                    and shot_specs[sp_pos + 1].get("continues") == sp["index"]
                )
                if chunk_new >= 18 and not next_continues_here:
                    chunks.append(chunk)
                    chunk = []
                    chunk_new = 0
        if chunk and any(not x["fixed"] for x in chunk):
            chunks.append(chunk)

        for b_idx, batch in enumerate(chunks):
            if job_id in CANCELLED:
                raise RuntimeError("cancelled")
            allowed = {int(x["index"]) for x in batch if not x["fixed"]}
            req = llm.shot_director_request(
                style_world, take.get("title") or "", take.get("style") or "",
                batch, who=who, looks=looks, prior_context=prior_context,
            )
            try:
                if gemma_ok:
                    reply = await gemma_text(take_id, req, max_length=2400, temperature=0.82)
                else:
                    reply = await llm.video_storyline(req)
                parsed = llm.parse_shot_director(reply, allowed)
            except Exception as exc:  # noqa: BLE001
                if job_id in CANCELLED or "cancelled" in str(exc).lower():
                    raise
                log.warning("animation %s: per-shot director batch %d failed (%s), continuing", job_id, b_idx + 1, exc)
                parsed = {}
            for idx, desc in parsed.items():
                plan[idx]["shot_text"] = desc
                plan[idx]["shot_directed"] = True
                plan[idx]["prompt"] = animation.story_prompt(desc, plan[idx]["camera"] == "away", who)
                plan[idx]["enhanced"] = ""
                prior_context.append(f"SHOT {idx}: {desc[:160]}")
                directed_total += 1
            animation.save_parts_plan(take_id, name, state)
        # Propagate each previous shot's prompt to any undirected immediately chained continuation (story or away),
        # adding an explicit forward-motion continuation cue so LTX keeps momentum instead of restarting or reversing.
        cont_prefix = "Continuing smoothly from the previous moment in the exact same direction of motion without cutting or reversing. "
        for i in range(1, len(plan)):
            if (not plan[i].get("new") and not plan[i].get("custom_prompt")
                    and not plan[i].get("shot_directed")
                    and plan[i].get("camera") in ("story", "away")):
                base_p = plan[i - 1]["prompt"] if plan[i - 1].get("shot_directed") else plan[i]["prompt"]
                if not base_p.startswith(cont_prefix):
                    plan[i]["prompt"] = cont_prefix + base_p
                else:
                    plan[i]["prompt"] = base_p
                plan[i]["enhanced"] = ""
        animation.save_parts_plan(take_id, name, state)
        log.info("animation %s: directed %d/%d unique story/cutaway shots", job_id, directed_total, len(undirected))
        if gemma_ok:
            with contextlib.suppress(Exception):
                await ENGINE.free()

    # Phase 2 (Option A): Auto-draw private FLUX.2 Klein stills ONLY for fresh open shots (new=True) inside `pdir`.
    # Chained continuous holds (new=False) start directly from the previous clip's rendered end frame.
    still_targets = [
        i for i in target_indices
        if plan[i].get("new") and (
            plan[i].get("picture") == "none" or (
                isinstance(plan[i].get("picture"), str) and plan[i]["picture"].startswith("part:")
                and not (pdir / Path(plan[i]["picture"][5:]).name).is_file()
            )
        )
    ]
    if still_targets and artwork.flux2_ref_ready():
        pdir.mkdir(parents=True, exist_ok=True)
        w_kf, h_kf = FLUX2_REF_SIZES.get(job["format"], (1024, 1024))
        who_rule = {
            "place": "There are no people in the frame.",
            "singer": "If the singer appears in the shot, show them from behind, in silhouette, or from a wide distance "
                      "within the scene, never looking at the camera.",
            "people": "Any people visible are seen from behind, in silhouette, at a distance, or close-up hands/feet, "
                      "never facing the camera.",
        }.get(who, "There are no people facing the camera.")
        drawn_count = 0
        for pos, idx in enumerate(still_targets):
            if job_id in CANCELLED:
                raise RuntimeError("cancelled")
            part = plan[idx]
            job["stage"] = f"Drawing shot still {pos + 1} of {len(still_targets)}"
            job["progress"] = round(0.02 + 0.03 * (pos / max(1, len(still_targets))), 3)
            body = animation.sanitize_signage((part.get("shot_text") or "").strip() or (part.get("prompt") or "").strip())
            clean_world = animation.sanitize_signage(style_world)
            is_stylized = bool(re.search(
                r"\b(?:illustrat|animat|cartoon|comic|anime|cel[- ]shad|hand[- ]drawn|graphic novel|paint(?:ing|erly)|watercolor|inked)\b",
                f"{clean_world} {body}", re.I,
            ))
            opener = (
                "Visual keyframe matching the exact illustration or animation art style of the shared world."
                if is_stylized else
                "Cinematic 35mm film still, realistic unretouched photography, natural depth of field."
            )
            parts_p = [
                opener,
                body if body.endswith((".", "!", "?")) else body + ".",
            ]
            if clean_world and clean_world.lower() not in body.lower():
                parts_p.append(f"Shared film look, palette and atmosphere: {clean_world}.")
            if who == "singer" and looks and animation.PEOPLE_RE.search(body):
                parts_p.append(f"If the singer appears, match their appearance and attire ({looks}) seen from behind or at a distance.")
            parts_p.append(who_rule)
            parts_p.append("Bare unlabeled architectural surfaces, plain unbranded walls and vehicles, abstract glowing light fixtures with clean blank surfaces and softly out-of-focus background.")
            kf_prompt = " ".join(parts_p)
            try:
                png, _ = await _draw_with_refs_on_engine(
                    f"autokf-{token}-{idx}", kf_prompt, [], width=w_kf, height=h_kf,
                    seed=int(part.get("seed") or (idx + 1)) % 2**30,
                )
                kf_name = f"p{idx:03d}-kf.png"
                kf_dest = pdir / kf_name
                kf_tmp = kf_dest.with_suffix(".part.png")
                await asyncio.to_thread(kf_tmp.write_bytes, png)
                kf_tmp.replace(kf_dest)
                part["picture"] = f"part:{kf_name}"
                drawn_count += 1
                animation.save_parts_plan(take_id, name, state)
            except Exception as exc:  # noqa: BLE001
                if job_id in CANCELLED or "cancelled" in str(exc).lower():
                    raise
                log.warning("animation %s: auto-still for shot %d failed (%s), falling back to T2V", job_id, idx + 1, exc)
        log.info("animation %s: drew %d/%d private per-shot stills in %s", job_id, drawn_count, len(still_targets), pdir.name)
        with contextlib.suppress(Exception):
            await ENGINE.free()

    state["shots_directed"] = True
    animation.save_parts_plan(take_id, name, state)


async def _enhance_ltx_prompts(take_id: str, name: str, state: dict, settings: dict, w: int, h: int,
                               work: Path, token: str, job: dict, indices: list[int] | None = None,
                               pdir: Path | None = None) -> None:
    """Run Gemma prompt enhancement once upfront in a standalone 7.6 GB pass for story/cutaway shots, persist results
    to plan.json, and free Gemma from VRAM before loading LTX-2.5.  Singer shots intentionally skip Gemma rewriting:
    their hand-tuned lip-sync prompt stays sharper and avoids Gemma inventing conflicting ages/hair or cover text."""
    job_id = job["id"]
    plan = state["parts"]
    cand = indices if indices is not None else [i for i, p in enumerate(plan) if not (p.get("enhanced") or "").strip()]
    targets = [i for i in cand if plan[i].get("camera") != "singer"]
    if not targets:
        return
    pic_cache: dict[str, str] = {}
    ran = 0
    for pos, i in enumerate(targets):
        if job_id in CANCELLED:
            raise RuntimeError("cancelled")
        part = plan[i]
        img_name = None
        if part.get("new") and part.get("picture") != "none":
            pic_key = str(part.get("picture") or "cover")
            if pic_key not in pic_cache:
                pic_spec = None if pic_key == "cover" else part.get("picture")
                pic_cache[pic_key] = await _crop_upload_picture(
                    take_id, settings, pic_spec, w, h, work, f"ltx-{token}-enh-{len(pic_cache)}", pdir=pdir
                )
            img_name = pic_cache[pic_key]
        job["stage"] = f"Enhancing prompt {pos + 1} of {len(targets)}" if len(targets) > 1 else "Enhancing prompt"
        graph = animation.ltx_enhance_graph(part["prompt"], int(part["seed"]), image=img_name)
        result = await _run_graph("animate", job_id, graph)
        enhanced = (extract_text_output(result, "PreviewAny") or "").strip()
        if enhanced:
            part["enhanced"] = enhanced
            log.info("animation %s part %d: enhanced prompt: %s", job_id, i + 1, enhanced)
            animation.save_parts_plan(take_id, name, state)
        ran += 1
    if ran:
        with contextlib.suppress(Exception):
            await ENGINE.free()


async def _run_ltx_part_with_retry(job_id: str, graph: dict) -> dict:
    """Run one LTX-2.5 shot graph; if a transient GPU OOM hits, free engine cache and retry that shot once."""
    try:
        return await _run_graph("animate", job_id, graph)
    except RuntimeError as exc:
        msg = str(exc).lower()
        if job_id in CANCELLED or "cancelled" in msg:
            raise
        if "out of memory" in msg or "oom" in msg:
            log.warning("animation %s hit GPU OOM, freeing engine cache and retrying shot once", job_id)
            with contextlib.suppress(Exception):
                await ENGINE.free()
            await asyncio.sleep(1.5)
            return await _run_graph("animate", job_id, graph)
        raise


async def _render_single_ltx_part(take_id: str, name: str, state: dict, idx: int, settings: dict,
                                  staged: Path, vocal_path: Path | None, pdir: Path, work: Path, token: str,
                                  w: int, h: int, job: dict, image_name: str | None,
                                  total_work: int, work_pos: int,
                                  quality: str = "standard", cond_name: str | None = None,
                                  guide_image: str | None = None, tail_video: str | None = None) -> Path:
    """Render one LTX shot clip, persist its exact raw mp4 + playable preview + end-frame + thumbnail, and update plan.json."""
    job_id = job["id"]
    part = state["parts"][idx]
    seconds = part["frames"] / animation.LTX_FPS
    use_vocal = bool(vocal_path and part.get("camera") == "singer" and settings.get("ltx_vocal_audio", True))
    audio_src = vocal_path if use_vocal else staged
    wav = work / f"a{idx}.wav"
    await asyncio.to_thread(subprocess.run, ["ffmpeg", "-v", "error", "-y", "-ss", f"{part['audio_at']:.3f}",
                                             "-i", str(audio_src), "-t", f"{seconds:.3f}", "-ac", "2", "-ar", "48000",
                                             "-af", "apad", str(wav)], check=True, capture_output=True, timeout=120)
    audio = await _upload(wav, f"ltx-{token}-{idx}.wav")
    use_prompt = (part.get("enhanced") or "").strip() or part["prompt"]
    words_only = part.get("picture") == "none" or (not image_name and not tail_video)
    has_singer_pic = bool(settings.get("ltx_singer"))
    if tail_video:
        # Multi-frame motion-momentum tail: lock both prefix latent chunks tightly so moving objects/camera keep velocity.
        img_strength = 0.95
    elif part.get("camera") == "singer":
        if has_singer_pic:
            img_strength = 0.90 if part.get("new", True) else 0.85
        else:
            img_strength = 0.82 if not part.get("new", True) else 0.72
    elif isinstance(part.get("picture"), str) and part.get("picture") not in ("", "none", "singer"):
        # Per-section keyframe image: hold scene/world strongly at frame 0 while leaving headroom for lively LTX motion.
        img_strength = 0.78
    else:
        img_strength = 0.72
    quality = _norm_ltx_quality(quality)
    save_lat = f"ltx-{token}-{idx}-s1" if (quality == "draft" and can_ltx_latent_cache()) else None
    active_guide = guide_image if (guide_image and can_ltx_guide()) else None
    if active_guide:
        log.info("animation %s part %d: anchoring chained singer shot to portrait guide (strength=%.2f)",
                 job_id, idx + 1, img_strength)
    graph = animation.ltx_graph(image_name, audio, use_prompt, w, h, int(part["frames"]), int(part["seed"]),
                                f"ltx-{token}-{idx}", strength=img_strength, words_only=words_only,
                                quality=quality, cond_name=cond_name, guide_image=active_guide,
                                save_latent=save_lat, tail_video=tail_video)
    job["stage"] = f"Making shot {idx + 1} of {len(state['parts'])}" if len(state["parts"]) > 1 else "Making the video"
    job["parts_done"], job["parts"], job["active_part"] = idx, len(state["parts"]), idx
    job["target_name"] = name

    async def watch() -> None:
        while True:
            await asyncio.sleep(0.7)
            rec = ENGINE.progress.get(CURRENT.get("prompt_id") or "") or {}
            frac = rec.get("frac") or 0.0
            job["progress"] = round(0.05 + 0.89 * (work_pos + min(frac, 1.0)) / max(1, total_work), 3)

    watcher = asyncio.create_task(watch())
    try:
        result = await _run_ltx_part_with_retry(job_id, graph)
    finally:
        watcher.cancel()
    outs = _outputs_of(result, ("YeufonicSaveClip",))
    video = next((o["videos"][0] for o in outs if o.get("videos")), None)
    end_frame = next((o["images"][0] for o in outs if o.get("images")), None)
    if not video or not end_frame:
        raise RuntimeError("the engine made no video")
    pdir.mkdir(parents=True, exist_ok=True)
    clip_dest = pdir / part["clip"]
    clip_tmp = clip_dest.with_suffix(".part.mp4")
    end_dest = pdir / part["end_frame"]
    end_tmp = end_dest.with_suffix(".part.png")
    await ENGINE.download(video, clip_tmp)
    await ENGINE.download(end_frame, end_tmp)
    # Keep p{idx:03d}.mp4 as the exact untouched video stream from ComfyUI (0 dropped frames -> 0 ms concat drift!).
    clip_tmp.replace(clip_dest)
    end_tmp.replace(end_dest)
    _drop_engine_output(video)
    _drop_engine_output(end_frame)
    if save_lat:
        lat_outs = _outputs_of(result, ("YeufonicSaveLatent",))
        lat_item = next((o["latents"][0] for o in lat_outs if o.get("latents")), None)
        if lat_item:
            lat_name = part.get("latent") or f"p{idx:03d}-s1.pt"
            lat_dest = pdir / lat_name
            lat_tmp = lat_dest.with_suffix(".part.pt")
            await ENGINE.download(lat_item, lat_tmp)
            lat_tmp.replace(lat_dest)
            _drop_engine_output(lat_item)
            part["latent"] = lat_name
    # Sanity-check frame count against plan so any unexpected drift is immediately visible in logs.
    try:
        probe = await asyncio.to_thread(
            subprocess.run,
            ["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_packets",
             "-show_entries", "stream=nb_read_packets", "-of", "default=nw=1:nk=1", str(clip_dest)],
            capture_output=True, text=True, timeout=30,
        )
        got_frames = int((probe.stdout or "").strip() or 0)
        if got_frames and got_frames != int(part["frames"]):
            log.warning("animation %s part %d frame count mismatch: expected %d, got %d",
                        job_id, idx + 1, int(part["frames"]), got_frames)
    except Exception:  # noqa: BLE001
        pass
    # Write a separate playable preview clip with synced audio for the live Shots Strip (never read by _concat_ltx_clips).
    # Audio is padded past the video duration so -shortest trims audio rather than truncating video B-frames.
    play_dest = pdir / f"p{idx:03d}-play.mp4"
    play_tmp = pdir / f"p{idx:03d}-play.part.mp4"
    mux = await asyncio.to_thread(
        subprocess.run,
        ["ffmpeg", "-v", "error", "-y", "-i", str(clip_dest), "-ss", f"{part['audio_at']:.3f}",
         "-t", f"{seconds + 0.25:.3f}", "-i", str(staged), "-map", "0:v:0", "-map", "1:a:0",
         "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", str(play_tmp)],
        capture_output=True, timeout=60,
    )
    if mux.returncode == 0 and play_tmp.is_file() and play_tmp.stat().st_size > 0:
        play_tmp.replace(play_dest)
    else:
        play_tmp.unlink(missing_ok=True)
    await asyncio.to_thread(_make_shot_thumb, clip_dest, pdir / part["thumb"])
    part["done"] = True
    part["quality"] = quality
    part["vocal_isolated"] = use_vocal
    animation.save_parts_plan(take_id, name, state)
    return clip_dest


async def _upgrade_single_ltx_part(take_id: str, name: str, state: dict, idx: int, settings: dict,
                                   staged: Path, vocal_path: Path | None, pdir: Path, work: Path, token: str,
                                   w: int, h: int, job: dict, image_name: str | None,
                                   total_work: int, work_pos: int, cond_name: str | None = None,
                                   guide_image: str | None = None, tail_video: str | None = None) -> Path:
    """Upgrade one Draft shot to High Quality (768p) using its saved Stage-1 latent (Stage 2 only).
    Falls back cleanly to a full Standard render with the exact same seed/prompt if no Stage-1 latent exists."""
    job_id = job["id"]
    part = state["parts"][idx]
    latent_path = pdir / (part.get("latent") or f"p{idx:03d}-s1.pt")
    if not (latent_path.is_file() and latent_path.stat().st_size > 0 and can_ltx_latent_cache()):
        log.info("animation %s part %d: no Stage-1 latent available, rendering full High Quality with same seed",
                 job_id, idx + 1)
        return await _render_single_ltx_part(
            take_id, name, state, idx, settings, staged, vocal_path, pdir, work, token,
            w, h, job, image_name, total_work, work_pos,
            quality="standard", cond_name=cond_name, guide_image=guide_image, tail_video=tail_video,
        )

    seconds = part["frames"] / animation.LTX_FPS
    latent_file = await _upload(latent_path, f"ltx-{token}-{idx}-s1.pt")
    use_prompt = (part.get("enhanced") or "").strip() or part["prompt"]
    words_only = part.get("picture") == "none" or (not image_name and not tail_video)
    active_guide = guide_image if (guide_image and can_ltx_guide()) else None
    graph = animation.ltx_upgrade_graph(
        latent_file, image_name, use_prompt, w, h, int(part["seed"]), f"ltx-{token}-hq-{idx}",
        words_only=words_only, cond_name=cond_name, guide_image=active_guide, tail_video=tail_video,
    )
    job["stage"] = f"Upgrading shot {idx + 1} of {len(state['parts'])}" if len(state["parts"]) > 1 else "Upgrading to High Quality"
    job["parts_done"], job["parts"], job["active_part"] = idx, len(state["parts"]), idx
    job["target_name"] = name

    async def watch() -> None:
        while True:
            await asyncio.sleep(0.7)
            rec = ENGINE.progress.get(CURRENT.get("prompt_id") or "") or {}
            frac = rec.get("frac") or 0.0
            job["progress"] = round(0.05 + 0.89 * (work_pos + min(frac, 1.0)) / max(1, total_work), 3)

    watcher = asyncio.create_task(watch())
    try:
        result = await _run_ltx_part_with_retry(job_id, graph)
    finally:
        watcher.cancel()
    outs = _outputs_of(result, ("YeufonicSaveClip",))
    video = next((o["videos"][0] for o in outs if o.get("videos")), None)
    end_frame = next((o["images"][0] for o in outs if o.get("images")), None)
    if not video or not end_frame:
        raise RuntimeError("the engine made no video")
    pdir.mkdir(parents=True, exist_ok=True)
    clip_dest = pdir / part["clip"]
    clip_tmp = clip_dest.with_suffix(".part.mp4")
    end_dest = pdir / part["end_frame"]
    end_tmp = end_dest.with_suffix(".part.png")
    await ENGINE.download(video, clip_tmp)
    await ENGINE.download(end_frame, end_tmp)
    clip_tmp.replace(clip_dest)
    end_tmp.replace(end_dest)
    _drop_engine_output(video)
    _drop_engine_output(end_frame)
    play_dest = pdir / f"p{idx:03d}-play.mp4"
    play_tmp = pdir / f"p{idx:03d}-play.part.mp4"
    mux = await asyncio.to_thread(
        subprocess.run,
        ["ffmpeg", "-v", "error", "-y", "-i", str(clip_dest), "-ss", f"{part['audio_at']:.3f}",
         "-t", f"{seconds + 0.25:.3f}", "-i", str(staged), "-map", "0:v:0", "-map", "1:a:0",
         "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", str(play_tmp)],
        capture_output=True, timeout=60,
    )
    if mux.returncode == 0 and play_tmp.is_file() and play_tmp.stat().st_size > 0:
        play_tmp.replace(play_dest)
    else:
        play_tmp.unlink(missing_ok=True)
    await asyncio.to_thread(_make_shot_thumb, clip_dest, pdir / part["thumb"])
    part["done"] = True
    part["quality"] = "standard"
    animation.save_parts_plan(take_id, name, state)
    return clip_dest


async def _ltx_video(job: dict, take: dict, staged: Path, work: Path, token: str) -> tuple[Path, dict]:
    """A video model's take on the cover (LTX-2.5), with Beat This! beat-locked section cutting, isolated vocal
    lip-sync conditioning, MMS-FA lyric timing, upfront Gemma enhancement + 12B batch conditioning cache, quality &
    pacing presets, xfade scene transitions, and persistent per-shot checkpointing for resume and re-roll."""
    import random
    take_id, job_id = take["id"], job["id"]
    settings = job["settings"]
    name = animation.render_name(job["format"], "preview" if job["preview"] else job["length"])
    pdir = animation.parts_dir(take_id, name)
    quality = _norm_ltx_quality(settings.get("ltx_quality"))
    transition = settings.get("ltx_transition") if settings.get("ltx_transition") in animation.LTX_TRANSITIONS else "cut"
    out_w, out_h = animation.FORMATS[job["format"]]
    enhance = bool(settings.get("ltx_enhance")) and artwork.gemma_ready()

    total = float(take.get("duration") or 0.0)
    if total <= 0:
        probe = await asyncio.to_thread(subprocess.run, ["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                                         "-of", "default=nw=1:nk=1", str(staged)],
                                        capture_output=True, text=True, timeout=60)
        total = float(probe.stdout.strip() or 0)

    resumed = None
    if job.get("resume"):
        saved = animation.load_parts_plan(take_id, name)
        if saved and saved.get("format") == job["format"] and saved.get("parts"):
            resumed = saved

    if resumed is not None:
        state = resumed
        quality = _norm_ltx_quality(state.get("quality") or quality)
        transition = state.get("transition") or transition
        start = float(state.get("start") or 0.0)
        length = float(state.get("seconds") or 0.0)
        seed = int(state.get("seed") or random.randint(1, 2 ** 31))
        sync_source = state.get("sync_source") or "none"
        beat_locked = bool(state.get("beat_locked"))
        plan = state["parts"]
        done_now = sum(1 for p in plan if p.get("done") and (pdir / p["clip"]).is_file())
        vocal_path = await _resolve_ltx_vocal(take, staged, job) if done_now < len(plan) else None
        vocal_isolated = bool(vocal_path) or bool(state.get("vocal_isolated"))
        log.info("animation %s: resuming %s (%d/%d shots already saved, quality=%s)", job_id, name,
                 done_now, len(plan), quality)
    else:
        vocal_path = await _resolve_ltx_vocal(take, staged, job)
        vocal_isolated = bool(vocal_path)
        sync_data = await _ensure_ltx_sync(take, vocal_path, job)
        beats = await _ensure_ltx_beats(take, job)
        beat_locked = bool(beats and (beats.get("downbeats") or beats.get("beats")))
        # Clear any separation/alignment weights from VRAM before loading LTX-2.5.
        with contextlib.suppress(Exception):
            await ENGINE.free()
        words = library.sung_words(take.get("kind"), take.get("lyrics"))
        lines, sync_source = animation.sung_lines_with_source(
            take.get("abc"), words, audio_path=take["audio_path"], sync=sync_data
        )
        sections = animation.sections_for_take(take.get("abc"), total, lines, beats=beats, sync=sync_data)
        start = min(animation.ltx_start(take, job, total, lines=lines, sections=sections), max(0.0, total - 2.0))
        if job["preview"]:
            length = float(job.get("shot_seconds") or 5.0)
        elif job["length"] == "clip":
            length = float(job["clip_seconds"])
        else:
            length = total - start
        length = max(2.0, min(length, total - start))
        chain_ov = animation.LTX_CHAIN_OVERLAP if can_ltx_clip_frames() else 1
        raw_plan = animation.ltx_plan(take_id, settings, sections, start, length, lines, beats=beats,
                                      chain_overlap=chain_ov)
        seed = random.randint(1, 2 ** 31)
        plan = []
        for i, p in enumerate(raw_plan):
            plan.append({
                **p,
                "index": i,
                "seed": seed + i,
                "done": False,
                "quality": quality,
                "enhanced": "",
                "clip": f"p{i:03d}.mp4",
                "end_frame": f"p{i:03d}-end.png",
                "thumb": f"p{i:03d}.jpg",
                "latent": f"p{i:03d}-s1.pt",
            })
        animation.delete_parts(take_id, name)
        state = {
            "version": 1,
            "name": name,
            "format": job["format"],
            "length": "preview" if job["preview"] else job["length"],
            "quality": quality,
            "transition": transition,
            "pacing": settings.get("ltx_pacing") or "balanced",
            "start": start,
            "seconds": length,
            "seed": seed,
            "stamp": animation.picture_stamp(take_id),
            "vocal_isolated": bool(vocal_path),
            "beat_locked": beat_locked,
            "sync_source": sync_source,
            "enhanced": enhance,
            "parts": plan,
        }
        animation.save_parts_plan(take_id, name, state)

    w, h = animation.ltx_sizes_for(job["format"], quality)
    parts = len(plan)
    for i, p in enumerate(plan):
        log.info("animation %s part %d: %.2f-%.2f s, %d frames, %s shot%s%s%s", job_id, i + 1, p["at"], p["until"],
                 p["frames"], p["camera"], ", afresh" if p["new"] else "",
                 f", {p.get('transition')}" if (p.get("transition") or "cut") != "cut" else "",
                 f', sung: "{p["sung"]}"' if p.get("sung") else "")

    todo_indices = [i for i, p in enumerate(plan) if not (p.get("done") and (pdir / p["clip"]).is_file())]
    if settings.get("ltx_auto_shots", True) and not state.get("shots_directed") and not job.get("preview") and todo_indices:
        await _auto_direct_ltx_shots(take, name, state, settings, pdir, token, job)
    if enhance and todo_indices:
        await _enhance_ltx_prompts(take_id, name, state, settings, w, h, work, token, job, indices=todo_indices, pdir=pdir)

    cond_map = await _batch_encode_ltx_conds(plan, todo_indices, token, job)
    total_work = max(1, len(todo_indices))
    work_pos = 0
    clips: list[Path] = []
    # Persistent singer identity anchor:
    # - With an explicit singer portrait (ltx_singer): ALWAYS start fresh singer shots directly from the crisp original
    #   portrait (never from drifted generated frames). Chained singer shots (new=False, capped to 1 hop in ltx_plan)
    #   anchor Frame 0 cleanly to the previous clip's end frame without a conflicting latent_idx=-1 portrait guide
    #   (which collides with frame 0's framing in 3D RoPE attention and corrupts frames 1..8 into monochrome ghosts).
    # - Without a singer portrait (cover fallback, often personless): capture settled frames from the second half of
    #   the first singer shot and reuse those so LTX never resets to an empty cover and invents new people.
    has_singer_pic = bool(settings.get("ltx_singer") or settings.get("ltx_singer_angles"))
    singer_refs: list[Path] = sorted(pdir.glob("singer-ref-*.png")) if (not has_singer_pic and pdir.is_dir()) else []
    singer_cycle = int(state.get("singer_cycle") or 0)
    uploaded_pics: dict[str, str] = {}

    async def _get_singer_portrait(angle_idx: int = 0) -> str:
        key = f"singer:{angle_idx}"
        if key not in uploaded_pics:
            uploaded_pics[key] = await _crop_upload_picture(
                take_id, settings, key, w, h, work, f"ltx-{token}-singer-{angle_idx}"
            )
        return uploaded_pics[key]

    try:
        for i, part in enumerate(plan):
            if job_id in CANCELLED:
                raise RuntimeError("cancelled")
            clip_path = pdir / part["clip"]
            if part.get("done") and clip_path.is_file() and clip_path.stat().st_size > 0:
                clips.append(clip_path)
                continue

            capture_singer_refs = False
            image_name: str | None = None
            tail_video: str | None = None
            guide_image: str | None = None
            if part.get("picture") == "none":
                image_name = None
            elif part["new"] and part.get("picture") == "singer":
                if has_singer_pic:
                    image_name = await _get_singer_portrait(int(part.get("singer_angle_idx") or 0))
                elif singer_refs:
                    ref_file = singer_refs[singer_cycle % len(singer_refs)]
                    singer_cycle += 1
                    state["singer_cycle"] = singer_cycle
                    rkey = f"ref:{ref_file.name}"
                    if rkey not in uploaded_pics:
                        uploaded_pics[rkey] = await _upload(ref_file, f"ltx-{token}-{ref_file.name}")
                    image_name = uploaded_pics[rkey]
                    log.info("animation %s part %d: singer locked to %s", job_id, i + 1, ref_file.name)
                else:
                    image_name = await _get_singer_portrait(0)
                    capture_singer_refs = True
            elif not part["new"] and i > 0:
                ov_n = int(part.get("overlap") or 1)
                prev_clip = pdir / plan[i - 1]["clip"]
                if ov_n > 1 and can_ltx_clip_frames() and prev_clip.is_file():
                    tail_local = work / f"tail-{i}.mp4"
                    if await asyncio.to_thread(_extract_clip_tail, prev_clip, ov_n, w, h, tail_local):
                        tail_video = await _upload(tail_local, f"ltx-{token}-tail{i}.mp4")
                if not tail_video and (pdir / plan[i - 1]["end_frame"]).is_file():
                    image_name = await _upload(pdir / plan[i - 1]["end_frame"], f"ltx-{token}-l{i}.png")
            else:
                pic_spec = part.get("picture") if part["new"] else None
                cache_key = f"{pic_spec}"
                if cache_key not in uploaded_pics:
                    uploaded_pics[cache_key] = await _crop_upload_picture(
                        take_id, settings, pic_spec, w, h, work, f"ltx-{token}-s{len(uploaded_pics)}", pdir=pdir
                    )
                image_name = uploaded_pics[cache_key]

            clip_dest = await _render_single_ltx_part(
                take_id, name, state, i, settings, staged, vocal_path, pdir, work, token,
                w, h, job, image_name, total_work, work_pos,
                quality=quality, cond_name=cond_map.get(i), guide_image=guide_image, tail_video=tail_video,
            )
            work_pos += 1
            clips.append(clip_dest)
            if capture_singer_refs:
                seconds_made = part["frames"] / animation.LTX_FPS
                sample_at = [max(1.5, seconds_made * frac) for frac in (0.60, 0.78, 0.92) if seconds_made * frac < seconds_made - 0.15]
                for k, at in enumerate(sample_at):
                    grab = pdir / f"singer-ref-{k}.png"
                    done = await asyncio.to_thread(subprocess.run, ["ffmpeg", "-v", "error", "-y", "-ss", f"{at:.2f}",
                                                                    "-i", str(clip_dest), "-frames:v", "1", str(grab)],
                                                   capture_output=True, timeout=60)
                    if done.returncode == 0 and grab.is_file() and grab.stat().st_size > 0:
                        singer_refs.append(grab)
                if not singer_refs and (pdir / part["end_frame"]).is_file():
                    fallback_ref = pdir / "singer-ref-0.png"
                    shutil.copyfile(pdir / part["end_frame"], fallback_ref)
                    singer_refs.append(fallback_ref)
                if singer_refs:
                    singer_cycle = 0
                    state["singer_cycle"] = singer_cycle
                    animation.save_parts_plan(take_id, name, state)
                    log.info("animation %s: locked %d singer reference frame(s) from part %d", job_id, len(singer_refs), i + 1)
    finally:
        if cond_map:
            _cleanup_cond_cache(token)

    job["stage"] = "Adding the sound"
    job["active_part"] = None
    silent = work / "silent.mp4"
    await asyncio.to_thread(_concat_ltx_clips, clips, plan, out_w, out_h, length, silent)
    return silent, {"start": start, "length": length, "parts": parts, "seed": seed, "model": "ltx-2.5",
                    "quality": quality, "transition": transition, "beat_locked": beat_locked,
                    "enhanced": enhance, "vocal_isolated": vocal_isolated, "sync_source": sync_source,
                    "plan": [{k: p[k] for k in ("at", "audio_at", "frames", "overlap", "transition", "camera", "new", "prompt", "sung", "enhanced") if k in p}
                             for p in plan]}


async def _ltx_reroll(job: dict, take: dict, staged: Path, work: Path, token: str) -> tuple[Path, dict]:
    """Re-render a single shot inside a saved LTX video with a fresh seed (and optional edited prompt), then
    re-assemble the full video without regenerating the remaining shots."""
    import random
    take_id, job_id = take["id"], job["id"]
    name = job["reroll_name"]
    idx = int(job["reroll_index"])
    state = animation.load_parts_plan(take_id, name)
    if not state or not (0 <= idx < len(state["parts"])):
        raise RuntimeError("saved shots for this video were not found")
    pdir = animation.parts_dir(take_id, name)
    plan = state["parts"]
    for j, p in enumerate(plan):
        if j != idx and not (pdir / p["clip"]).is_file():
            raise RuntimeError("some shots are missing: resume the video instead of re-rolling one shot")

    settings = job["settings"]
    fmt = state.get("format") or job["format"]
    part = plan[idx]
    quality = _norm_ltx_quality(part.get("quality") or state.get("quality") or settings.get("ltx_quality"))
    job["format"] = fmt
    job["length"] = "clip" if state.get("length") == "clip" else "full"
    job["preview"] = state.get("length") == "preview"
    w, h = animation.ltx_sizes_for(fmt, quality)
    out_w, out_h = animation.FORMATS[fmt]
    if job.get("reroll_prompt") is not None:
        cleaned = " ".join(str(job["reroll_prompt"]).split())[:2000]
        if cleaned:
            part["prompt"] = cleaned
            part["shot_text"] = cleaned
            part["enhanced"] = ""
            # If this shot used a private auto-drawn still and the user rewrote its prompt, redraw the private still too.
            if isinstance(part.get("picture"), str) and part["picture"].startswith("part:") and artwork.flux2_ref_ready():
                w_kf, h_kf = FLUX2_REF_SIZES.get(fmt, (1024, 1024))
                try:
                    rr_body = animation.sanitize_signage(cleaned)
                    png, _ = await _draw_with_refs_on_engine(
                        f"autokf-rr-{token}-{idx}",
                        f"Cinematic 35mm film still, realistic photography. {rr_body} Bare unlabeled architectural surfaces and clean blank walls.",
                        [], width=w_kf, height=h_kf, seed=int(part["seed"]) % 2**30,
                    )
                    kf_dest = pdir / Path(part["picture"][5:]).name
                    await asyncio.to_thread(kf_dest.write_bytes, png)
                    with contextlib.suppress(Exception):
                        await ENGINE.free()
                except Exception as exc:  # noqa: BLE001
                    log.warning("animation %s reroll shot %d still redraw failed: %s", job_id, idx + 1, exc)
    part["seed"] = random.randint(1, 2 ** 31)
    enhance = bool(settings.get("ltx_enhance")) and artwork.gemma_ready() and not (part.get("enhanced") or "").strip()

    vocal_path = await _resolve_ltx_vocal(take, staged, job) if part.get("camera") == "singer" else None
    if enhance:
        await _enhance_ltx_prompts(take_id, name, state, settings, w, h, work, token, job, indices=[idx], pdir=pdir)
    if job_id in CANCELLED:
        raise RuntimeError("cancelled")

    image_name: str | None = None
    tail_video: str | None = None
    guide_image: str | None = None
    has_singer_pic = bool(settings.get("ltx_singer") or settings.get("ltx_singer_angles"))
    singer_refs = sorted(pdir.glob("singer-ref-*.png")) if (not has_singer_pic and pdir.is_dir()) else []
    if part.get("picture") == "none":
        image_name = None
    elif not part.get("new", True) and idx > 0:
        ov_n = int(part.get("overlap") or 1)
        prev_clip = pdir / plan[idx - 1]["clip"]
        if ov_n > 1 and can_ltx_clip_frames() and prev_clip.is_file():
            tail_local = work / f"rr-tail-{idx}.mp4"
            if await asyncio.to_thread(_extract_clip_tail, prev_clip, ov_n, w, h, tail_local):
                tail_video = await _upload(tail_local, f"ltx-{token}-rr-tail{idx}.mp4")
        if not tail_video and (pdir / plan[idx - 1]["end_frame"]).is_file():
            image_name = await _upload(pdir / plan[idx - 1]["end_frame"], f"ltx-{token}-rr-l{idx}.png")
    elif part.get("picture") == "singer" and has_singer_pic:
        aidx = int(part.get("singer_angle_idx") or 0)
        image_name = await _crop_upload_picture(take_id, settings, f"singer:{aidx}", w, h, work, f"ltx-{token}-rr-s{idx}")
    elif part.get("picture") == "singer" and singer_refs and not has_singer_pic:
        ref_file = singer_refs[idx % len(singer_refs)]
        image_name = await _upload(ref_file, f"ltx-{token}-rr-{ref_file.name}")
    else:
        pic_spec = part.get("picture") if part.get("new", True) else None
        image_name = await _crop_upload_picture(take_id, settings, pic_spec, w, h, work, f"ltx-{token}-rr-s{idx}", pdir=pdir)

    await _render_single_ltx_part(
        take_id, name, state, idx, settings, staged, vocal_path, pdir, work, token,
        w, h, job, image_name, total_work=1, work_pos=0, quality=quality, guide_image=guide_image, tail_video=tail_video,
    )
    job["stage"] = "Adding the sound"
    job["active_part"] = None
    clips = [pdir / p["clip"] for p in plan]
    start = float(state.get("start") or 0.0)
    length = float(state.get("seconds") or 0.0)
    silent = work / "silent.mp4"
    await asyncio.to_thread(_concat_ltx_clips, clips, plan, out_w, out_h, length, silent)
    return silent, {"start": start, "length": length, "parts": len(plan), "seed": state.get("seed"),
                    "model": "ltx-2.5", "quality": quality, "transition": state.get("transition") or "cut",
                    "beat_locked": bool(state.get("beat_locked")), "enhanced": bool(state.get("enhanced")),
                    "vocal_isolated": bool(state.get("vocal_isolated") or vocal_path),
                    "sync_source": state.get("sync_source") or "none",
                    "plan": [{k: p[k] for k in ("at", "audio_at", "frames", "overlap", "transition", "camera", "new", "prompt", "sung", "enhanced") if k in p}
                             for p in plan]}


async def _ltx_upgrade(job: dict, take: dict, staged: Path, work: Path, token: str) -> tuple[Path, dict]:
    """Upgrade a completed Draft LTX video to High Quality (768p) using each shot's saved Stage-1 latent
    (Stage 2 only: x2 upscaler + 3-step high-res refine).  Resumes cleanly if interrupted mid-upgrade."""
    take_id, job_id = take["id"], job["id"]
    name = job["upgrade_name"]
    state = animation.load_parts_plan(take_id, name)
    if not state or not state.get("parts"):
        raise RuntimeError("saved draft shots for this video were not found")
    pdir = animation.parts_dir(take_id, name)
    plan = state["parts"]
    for idx, p in enumerate(plan):
        if not (p.get("done") and (pdir / p["clip"]).is_file()):
            raise RuntimeError("finish all draft shots before upgrading to high quality")

    settings = job["settings"]
    fmt = state.get("format") or job["format"]
    job["format"] = fmt
    job["length"] = "clip" if state.get("length") == "clip" else "full"
    job["preview"] = state.get("length") == "preview"
    w, h = animation.ltx_sizes_for(fmt, "standard")
    out_w, out_h = animation.FORMATS[fmt]

    state["upgrading"] = True
    animation.save_parts_plan(take_id, name, state)

    todo_indices = [
        i for i, p in enumerate(plan)
        if not (p.get("quality") == "standard" and (pdir / p["clip"]).is_file())
    ]
    needs_fallback_vocal = any(
        plan[i].get("camera") == "singer"
        and not (
            (pdir / (plan[i].get("latent") or f"p{i:03d}-s1.pt")).is_file()
            and can_ltx_latent_cache()
        )
        for i in todo_indices
    )
    vocal_path = await _resolve_ltx_vocal(take, staged, job) if needs_fallback_vocal else None
    cond_map = await _batch_encode_ltx_conds(plan, todo_indices, token, job)

    has_singer_pic = bool(settings.get("ltx_singer") or settings.get("ltx_singer_angles"))
    first_singer_idx = next((idx for idx, p in enumerate(plan) if p.get("picture") == "singer"), None)
    singer_refs: list[Path] = sorted(pdir.glob("singer-ref-*.png")) if (not has_singer_pic and pdir.is_dir()) else []
    singer_cycle = 0
    uploaded_pics: dict[str, str] = {}

    async def _get_singer_portrait(angle_idx: int = 0) -> str:
        key = f"singer:{angle_idx}"
        if key not in uploaded_pics:
            uploaded_pics[key] = await _crop_upload_picture(
                take_id, settings, key, w, h, work, f"ltx-{token}-hq-singer-{angle_idx}"
            )
        return uploaded_pics[key]

    todo_set = set(todo_indices)
    total_work = max(1, len(todo_indices))
    work_pos = 0
    clips: list[Path] = []

    try:
        for i, part in enumerate(plan):
            if job_id in CANCELLED:
                raise RuntimeError("cancelled")
            clip_path = pdir / part["clip"]
            if i not in todo_set:
                if not has_singer_pic and part.get("new") and part.get("picture") == "singer" and i != first_singer_idx:
                    singer_cycle += 1
                clips.append(clip_path)
                continue

            recapture_singer_refs = False
            image_name: str | None = None
            tail_video: str | None = None
            guide_image: str | None = None
            if part.get("picture") == "none":
                image_name = None
            elif part.get("new", True) and part.get("picture") == "singer":
                if has_singer_pic:
                    image_name = await _get_singer_portrait(int(part.get("singer_angle_idx") or 0))
                elif i == first_singer_idx or not singer_refs:
                    image_name = await _get_singer_portrait(0)
                    recapture_singer_refs = True
                else:
                    ref_file = singer_refs[singer_cycle % len(singer_refs)]
                    singer_cycle += 1
                    rkey = f"ref:{ref_file.name}"
                    if rkey not in uploaded_pics:
                        uploaded_pics[rkey] = await _upload(ref_file, f"ltx-{token}-hq-{ref_file.name}")
                    image_name = uploaded_pics[rkey]
            elif not part.get("new", True) and i > 0:
                ov_n = int(part.get("overlap") or 1)
                prev_clip = pdir / plan[i - 1]["clip"]
                if ov_n > 1 and can_ltx_clip_frames() and prev_clip.is_file():
                    tail_local = work / f"hq-tail-{i}.mp4"
                    if await asyncio.to_thread(_extract_clip_tail, prev_clip, ov_n, w, h, tail_local):
                        tail_video = await _upload(tail_local, f"ltx-{token}-hq-tail{i}.mp4")
                if not tail_video and (pdir / plan[i - 1]["end_frame"]).is_file():
                    image_name = await _upload(pdir / plan[i - 1]["end_frame"], f"ltx-{token}-hq-l{i}.png")
            else:
                pic_spec = part.get("picture") if part.get("new", True) else None
                cache_key = f"{pic_spec}"
                if cache_key not in uploaded_pics:
                    uploaded_pics[cache_key] = await _crop_upload_picture(
                        take_id, settings, pic_spec, w, h, work, f"ltx-{token}-hq-s{len(uploaded_pics)}", pdir=pdir
                    )
                image_name = uploaded_pics[cache_key]

            clip_dest = await _upgrade_single_ltx_part(
                take_id, name, state, i, settings, staged, vocal_path, pdir, work, token,
                w, h, job, image_name, total_work, work_pos,
                cond_name=cond_map.get(i), guide_image=guide_image, tail_video=tail_video,
            )
            work_pos += 1
            clips.append(clip_dest)
            if recapture_singer_refs:
                seconds_made = part["frames"] / animation.LTX_FPS
                sample_at = [max(1.5, seconds_made * frac) for frac in (0.60, 0.78, 0.92) if seconds_made * frac < seconds_made - 0.15]
                new_refs: list[Path] = []
                for k, at in enumerate(sample_at):
                    grab = pdir / f"singer-ref-{k}.png"
                    done = await asyncio.to_thread(subprocess.run, ["ffmpeg", "-v", "error", "-y", "-ss", f"{at:.2f}",
                                                                    "-i", str(clip_dest), "-frames:v", "1", str(grab)],
                                                   capture_output=True, timeout=60)
                    if done.returncode == 0 and grab.is_file() and grab.stat().st_size > 0:
                        new_refs.append(grab)
                if new_refs:
                    singer_refs = new_refs
                    for rk in [k for k in uploaded_pics if k.startswith("ref:")]:
                        uploaded_pics.pop(rk, None)
                    log.info("animation %s: refreshed %d high-res singer reference frame(s) from upgraded part %d",
                             job_id, len(singer_refs), i + 1)
    finally:
        if cond_map:
            _cleanup_cond_cache(token)

    state["quality"] = "standard"
    state.pop("upgrading", None)
    animation.save_parts_plan(take_id, name, state)

    job["stage"] = "Adding the sound"
    job["active_part"] = None
    start = float(state.get("start") or 0.0)
    length = float(state.get("seconds") or 0.0)
    silent = work / "silent.mp4"
    await asyncio.to_thread(_concat_ltx_clips, clips, plan, out_w, out_h, length, silent)
    return silent, {"start": start, "length": length, "parts": len(plan), "seed": state.get("seed"),
                    "model": "ltx-2.5", "quality": "standard", "upgraded": True,
                    "transition": state.get("transition") or "cut",
                    "beat_locked": bool(state.get("beat_locked")), "enhanced": bool(state.get("enhanced")),
                    "vocal_isolated": bool(state.get("vocal_isolated") or vocal_path),
                    "sync_source": state.get("sync_source") or "none",
                    "plan": [{k: p[k] for k in ("at", "audio_at", "frames", "overlap", "transition", "camera", "new", "prompt", "sung", "enhanced") if k in p}
                             for p in plan]}


async def _picture_video(job: dict, take: dict, staged: Path, work: Path, token: str) -> tuple[Path, dict, dict]:
    """The cover moved by the animation node: its silent video, what it made (start, length) and the engine's item."""
    take_id, job_id = take["id"], job["id"]
    uploaded = {"audio": await _upload(staged, f"anim-{token}.flac"), "pictures": []}
    for i, pic in enumerate(animation.picture_paths(take_id, job["settings"])):
        uploaded["pictures"].append(await _upload(pic, f"anim-{token}-{i}.png"))
    if animation.text_path(take_id).is_file():
        uploaded["text"] = await _upload(animation.text_path(take_id), f"anim-{token}-text.png")
    spec = animation.spec_for(job, dict(take), uploaded)
    graph = {"1": {"class_type": animation.NODE, "inputs": {"spec": json.dumps(spec)}}}
    job["stage"] = "Waiting for the GPU"

    async def watch() -> None:
        while True:
            await asyncio.sleep(0.7)
            rec = ENGINE.progress.get(CURRENT.get("prompt_id") or "") or {}
            if rec.get("value") is not None:
                job["progress"] = round(0.03 + 0.9 * (rec.get("frac") or 0.0), 3)
                job["stage"] = "Drawing the frames"
            elif CURRENT.get("prompt_id"):
                job["stage"] = "Reading the beat and the depth"

    watcher = asyncio.create_task(watch())
    try:
        result = await _run_graph("animate", job_id, graph)
    finally:
        watcher.cancel()
    outs = _outputs_of(result, (animation.NODE,))
    item = next((o["videos"][0] for o in outs if o.get("videos")), None)
    made = next((json.loads(o["animation"][0]) for o in outs if o.get("animation")), {})
    if not item:
        raise RuntimeError("the engine made no video")
    job["stage"] = "Adding the sound"
    silent = work / "silent.mp4"
    await ENGINE.download(item, silent)
    return silent, made, item


async def run_animation(job_id: str) -> None:
    job = animation.JOBS.get(job_id)
    if not job or job["state"] != "queued":
        return   # cancelled while it waited
    take_id = job["take_id"]
    take = one("SELECT id, title, kind, lyrics, abc, audio_path, end_fade, duration FROM takes WHERE id = ?", (take_id,))
    if not take or not take["audio_path"] or not Path(take["audio_path"]).exists():
        animation.fail(job_id, "the take has no audio")
        return
    job.update(state="running", started=time.time(), progress=0.01, stage="Sending it to the engine")
    token = job_id
    config.WORK_DIR.mkdir(parents=True, exist_ok=True)
    work = Path(tempfile.mkdtemp(prefix="anim-", dir=config.WORK_DIR))
    item = None
    try:
        staged = work / "audio.flac"
        await asyncio.to_thread(subprocess.run, ["ffmpeg", "-v", "error", "-y", "-i", take["audio_path"], "-vn",
                                                 "-map_metadata", "-1", "-c:a", "flac", str(staged)],
                                check=True, capture_output=True, timeout=600)
        if job.get("upgrade_name"):
            silent, made = await _ltx_upgrade(job, dict(take), staged, work, token)
            name = job["upgrade_name"]
        elif job.get("reroll_name") and job.get("reroll_index") is not None:
            silent, made = await _ltx_reroll(job, dict(take), staged, work, token)
            name = job["reroll_name"]
        elif job["settings"].get("engine") == "ltx":
            silent, made = await _ltx_video(job, dict(take), staged, work, token)
            name = animation.render_name(job["format"], "preview" if job["preview"] else job["length"])
        else:
            silent, made, item = await _picture_video(job, dict(take), staged, work, token)
            name = animation.render_name(job["format"], "preview" if job["preview"] else job["length"])
        dest_dir = animation.folder(take_id)
        dest_dir.mkdir(parents=True, exist_ok=True)
        dest = dest_dir / f"{name}.mp4"
        partial = dest_dir / f"{name}.part.mp4"
        start, length = float(made.get("start") or 0.0), float(made.get("length") or 0.0)
        whole = job["length"] == "full" and not job["preview"]
        await asyncio.to_thread(library.animation_copy, silent, Path(take["audio_path"]), partial, take["title"] or "",
                                library.sung_words(take["kind"], take["lyrics"]), start, length, whole,
                                float(take["end_fade"]) if take["end_fade"] else None)
        partial.replace(dest)
        (dest_dir / f"{name}.json").write_text(json.dumps({
            "format": job["format"], "length": "preview" if job["preview"] else job["length"], "start": start,
            "seconds": length, "stamp": animation.picture_stamp(take_id), "settings": job["settings"],
            "made": time.time(), "engine": made}), encoding="utf-8")
        if (get_setting("storage.video_checkpoints", "keep") == "remove"
                and made.get("model") == "ltx-2.5" and made.get("quality") == "standard"
                and not job["preview"]):
            animation.delete_parts(take_id, name)
        job.update(state="done", progress=1.0, finished=time.time(), stage=None, active_part=None,
                   result={"name": name, "start": start, "seconds": length})
        log.info("Animated '%s' (%s, %s) in %s", take["title"] or take_id, job["format"],
                 "preview" if job["preview"] else job["length"], took(time.time() - job["started"]))
    except asyncio.CancelledError:
        raise
    except Exception as exc:  # noqa: BLE001
        message = "cancelled" if str(exc) == "cancelled" else str(exc)
        log.warning("Animating take %s failed: %s", take_id, message)
        job.update(state="cancelled" if message == "cancelled" else "failed", error=None if message == "cancelled" else message,
                   finished=time.time(), stage=None, active_part=None)
    finally:
        CANCELLED.discard(job_id)
        if item:
            _drop_engine_output(item)
        _drop_engine_inputs(f"ltx-{token}-*", f"anim-{token}-*")
        shutil.rmtree(work, ignore_errors=True)


# ------------------------------------------------------------ stems on the GPU
# The engine's node orders its outputs like this; the app's names for them are the same.
SEPARATE_OUTPUTS = ("vocals", "drums", "bass", "other", "guitar", "piano", "instruments", "backing_vocals")


def gpu_wanted() -> bool:
    """Stems and lyric hearing on the GPU: Settings says so (on unless turned off), and STEMS_ON_GPU=0 overrides it."""
    return bool(config.STEMS_ON_GPU and get_setting("processing.gpu", "on") != "off")


def _engine_can(node: str) -> bool:
    """Asked for, the engine is up and has the node, and it is not held by training: a job would wait in its
    queue for the whole run."""
    return bool(gpu_wanted() and ENGINE.online and ENGINE.options.get(node) and CURRENT.get("kind") != "train")


def _can_separate_on_engine(model: str | None = None) -> bool:
    if not _engine_can("separate"):
        return False
    if model and stems.is_roformer_model(model):
        return model in (ENGINE.options.get("separate_models") or [])
    return True


def _engine_has_whisper() -> bool:
    """The engine's copy of the Whisper model is on disk, so a hearing starts at once.  Where this machine cannot see the
    engine's models it is assumed to be (nothing to say)."""
    root = Path(config.MODELS_DIR) / "whisper"
    if not (Path(config.MODELS_DIR)).is_dir():
        return True
    return (root / identities.WHISPER_MODEL / "model.bin").is_file() or any(root.glob("models--*/snapshots/*/model.bin"))


async def hear_lines(vocal: Path, on_progress=None, duration: float = 0.0, should_stop=None, on_stage=None,
                     words: list | None = None) -> list[dict]:
    """The sung lines of a separated vocal, with their times: Whisper on the engine's GPU when it can, as a job in the
    engine's queue, and Whisper on the CPU here otherwise or when the engine fails it.  Either way the segments
    become lines the same way (identities.lines_from_segments), and `words`, when given, gets each word's own times."""
    if _engine_can("hear"):
        try:
            if on_stage and not _engine_has_whisper():
                on_stage("Downloading the Whisper model, first time only")
            raw = await _hear_on_engine(vocal, on_progress, should_stop, raw=True)
            if words is not None:
                for seg in raw:
                    words.extend(identities.word_times(seg))
            segments = [identities.Segment(float(s["start"]), float(s["end"]), s["text"]) for s in raw]
            return identities.lines_from_segments(segments, on_progress, duration, should_stop)
        except (asyncio.CancelledError, identities.Stopped):
            raise
        except Exception as exc:  # noqa: BLE001
            log.warning("Hearing '%s' on the GPU failed, using the CPU: %s", vocal.name, exc)
            if words is not None:
                words.clear()
    if words is None:
        return await asyncio.to_thread(identities.transcribe, vocal, on_progress, duration, should_stop)
    return await asyncio.to_thread(identities.transcribe, vocal, on_progress, duration, should_stop, words)


async def hear_words(vocal: Path) -> list[dict]:
    """Whisper's segments of a separated vocal with each word's own times ({"start", "end", "text", "words": [[start,
    end, word], ...]}), for harmony on chosen words (#91): on the engine's GPU when it can, the CPU otherwise.  An
    engine from before words were kept gives its segments without them."""
    if _engine_can("hear"):
        try:
            return await _hear_on_engine(vocal, None, None, raw=True)
        except asyncio.CancelledError:
            raise
        except Exception as exc:  # noqa: BLE001
            log.warning("Hearing the words of '%s' on the GPU failed, using the CPU: %s", vocal.name, exc)
    return await asyncio.to_thread(identities.hear_words, vocal)


def _gpu_hearing_progress(rec: dict) -> float | None:
    """How far Whisper is, from the engine's last word.  None until it starts on the audio: the model loads first, and
    saying 0% over and over would overwrite whatever the page was told about that wait."""
    if rec.get("stage") == "Yue2Hear" and rec.get("value") is not None:
        return rec.get("frac") or 0.0
    return None


async def _hear_on_engine(vocal: Path, on_progress, should_stop, raw: bool = False) -> list:
    """Whisper on the engine's GPU: its segments as identities.Segment, or (`raw`) as the node wrote them, each with
    its words' own times where the node gives them."""
    token = os.urandom(4).hex()
    started = time.time()
    name = await _upload(vocal, f"hear-{token}{vocal.suffix}")
    graph = {"1": {"class_type": "LoadAudio", "inputs": {"audio": name}},
             "2": {"class_type": "Yue2Hear", "inputs": {"audio": ["1", 0], "model": identities.WHISPER_MODEL, "language": ""}},
             "3": {"class_type": "PreviewAny", "inputs": {"source": ["2", 0]}}}
    prompt_id = await ENGINE.submit(graph)
    stopped = False

    async def watch() -> None:
        nonlocal stopped
        while True:
            await asyncio.sleep(0.7)
            if should_stop and should_stop() and not stopped:
                stopped = True
                CANCELLED.add(token)           # _wait_for returns "cancelled"
            frac = _gpu_hearing_progress(ENGINE.progress.get(prompt_id) or {})
            if frac is not None and on_progress:
                on_progress(max(0.0, min(1.0, frac)))

    watcher = asyncio.create_task(watch())
    try:
        outcome, job = await _wait_for("hear", token, prompt_id)
    except asyncio.CancelledError:
        with contextlib.suppress(Exception):
            await ENGINE.cancel(prompt_id)
        raise
    finally:
        watcher.cancel()
        CANCELLED.discard(token)
        ENGINE.forget(prompt_id)
    if stopped:
        with contextlib.suppress(Exception):
            await ENGINE.cancel(prompt_id)
        raise identities.Stopped()
    if outcome != "done":
        raise RuntimeError(outcome)
    if job.get("status", {}).get("status_str") != "success":
        raise RuntimeError(_engine_error(job))
    texts = _texts_in_order(job)
    if not texts:
        raise RuntimeError("the engine returned no words")
    log.info("Heard '%s' on the GPU in %.1fs", vocal.name, time.time() - started)
    if raw:
        return json.loads(texts[0])
    return [identities.Segment(float(s["start"]), float(s["end"]), s["text"]) for s in json.loads(texts[0])]


# Active lyric forced-alignment jobs, keyed by take_id.
CURRENT_SYNC: dict[str, dict] = {}


def _gpu_align_progress(rec: dict) -> float | None:
    if rec.get("stage") == "Yue2Align" and rec.get("value") is not None:
        return rec.get("frac") or 0.0
    return None


async def _align_on_engine(vocal: Path, lyrics_text: str, on_progress, should_stop) -> dict:
    """Force-align lyrics directly against a separated vocal stem on the engine's GPU."""
    token = os.urandom(4).hex()
    started = time.time()
    name = await _upload(vocal, f"align-{token}{vocal.suffix}")
    graph = {
        "1": {"class_type": "LoadAudio", "inputs": {"audio": name}},
        "2": {"class_type": "Yue2Align", "inputs": {"audio": ["1", 0], "lyrics": lyrics_text}},
        "3": {"class_type": "PreviewAny", "inputs": {"source": ["2", 0]}},
    }
    prompt_id = await ENGINE.submit(graph)
    stopped = False

    async def watch() -> None:
        nonlocal stopped
        while True:
            await asyncio.sleep(0.5)
            if should_stop and should_stop() and not stopped:
                stopped = True
                CANCELLED.add(token)
            frac = _gpu_align_progress(ENGINE.progress.get(prompt_id) or {})
            if frac is not None and on_progress:
                on_progress(max(0.0, min(1.0, frac)), "Aligning lyrics (GPU)")

    watcher = asyncio.create_task(watch())
    try:
        outcome, job = await _wait_for("align", token, prompt_id)
    except asyncio.CancelledError:
        with contextlib.suppress(Exception):
            await ENGINE.cancel(prompt_id)
        raise
    finally:
        watcher.cancel()
        CANCELLED.discard(token)
        ENGINE.forget(prompt_id)
    if stopped:
        with contextlib.suppress(Exception):
            await ENGINE.cancel(prompt_id)
        raise forced_align.ForcedAlignError("Cancelled")
    if outcome != "done":
        raise RuntimeError(outcome)
    if job.get("status", {}).get("status_str") != "success":
        raise RuntimeError(_engine_error(job))
    texts = _texts_in_order(job)
    if not texts:
        raise RuntimeError("the engine returned no alignment")
    log.info("Force-aligned '%s' on the GPU in %.1fs", vocal.name, time.time() - started)
    return json.loads(texts[0])


async def align_lyrics(vocal: Path, lyrics_text: str, on_progress=None, stop_event: threading.Event | None = None) -> dict:
    """Force-align `lyrics_text` against `vocal`: runs on the engine GPU when available, else on CPU."""
    should_stop = (lambda: bool(stop_event and stop_event.is_set()))
    if _engine_can("align"):
        if not forced_align.model_downloaded():
            models_ckpt = Path(config.MODELS_DIR) / "align" / "hub" / "checkpoints"
            if forced_align._dir_writable(models_ckpt):
                # Native installs share a writable MODELS_DIR with ComfyUI: stream with live % progress once.
                await asyncio.to_thread(
                    forced_align.ensure_model_downloaded,
                    (lambda frac, stg: on_progress(0.02 + 0.45 * frac, stg)) if on_progress else None,
                    stop_event,
                )
            elif on_progress:
                # Docker: MODELS_DIR is mounted read-only in app, so the GPU engine fetches into shared models/align.
                on_progress(0.05, f"Downloading lyric sync model ({forced_align.MODEL_SIZE_LABEL})")
        try:
            return await _align_on_engine(vocal, lyrics_text, on_progress, should_stop)
        except asyncio.CancelledError:
            raise
        except forced_align.ForcedAlignError:
            raise
        except Exception as exc:  # noqa: BLE001
            log.warning("Forced alignment of '%s' on the GPU failed, using the CPU: %s", vocal.name, exc)
    return await asyncio.to_thread(forced_align.align_vocal_audio, vocal, lyrics_text, on_progress, stop_event)


def _gpu_separation_progress(rec: dict) -> tuple[float, str] | None:
    """Where an engine separation is, from what the engine last said: reading the recording, loading the model (the
    node says nothing until it starts on the audio), separating, then saving.  The separating itself is the quick part."""
    stage = rec.get("stage")
    if stage == "LoadAudio":
        return 0.05, "Reading the recording (GPU)"
    if stage == "Yue2Separate":
        if rec.get("value") is None:
            return 0.10, "Loading the model (GPU)"
        return 0.15 + 0.55 * (rec.get("frac") or 0.0), "Separating (GPU)"
    if stage == "SaveAudio":
        return 0.75, "Saving the stems (GPU)"
    return None


async def separate_stems(src: Path, dest_dir: Path, model: str, wanted: list[str], fmt: str,
                         on_progress=None, work_root: Path | None = None) -> dict:
    """stems.separate, on the engine's GPU when it can, as a job in the engine's own queue beside the plans and
    renders; on the CPU when it cannot, or when the engine fails it."""
    if _can_separate_on_engine(model):
        try:
            done = await _separate_on_engine(src, dest_dir, model, wanted, fmt, on_progress, work_root)
            log.info("Separated '%s' on the GPU in %.1fs (%s)", src.name, done["seconds"], model)
            return done
        except asyncio.CancelledError:
            raise
        except Exception as exc:  # noqa: BLE001
            log.warning("Separating on the GPU failed, using the CPU: %s", exc)
            if on_progress:
                on_progress(0.02, "Using the CPU")
    return await stems.separate(src, dest_dir, model, wanted, fmt, on_progress, work_root=work_root)


async def _separate_on_engine(src: Path, dest_dir: Path, model: str, wanted: list[str], fmt: str,
                              on_progress, work_root: Path | None) -> dict:
    spec = stems.MODELS[model]
    keep = [s for s in wanted if s in spec["stems"]] or list(spec["stems"])
    fmt = fmt if fmt in stems.FORMATS else "wav"
    started = time.time()
    token = os.urandom(4).hex()

    def report(frac: float, stage: str) -> None:
        if on_progress:
            on_progress(max(0.0, min(1.0, frac)), stage)

    if work_root:
        work_root.mkdir(parents=True, exist_ok=True)
    work = Path(tempfile.mkdtemp(prefix="stems-gpu-", dir=work_root))
    prompt_id = None
    try:
        report(0.02, "Sending it to the engine")
        # The engine reads audio with PyAV, which can stumble on tags: a lossless copy without them.
        staged = work / "engine-copy.flac"
        await asyncio.to_thread(subprocess.run, ["ffmpeg", "-v", "error", "-y", "-i", str(src), "-vn", "-map_metadata", "-1",
                                                 "-c:a", "flac", str(staged)], check=True, capture_output=True, timeout=600)
        name = await _upload(staged, f"stems-{token}.flac")
        engine_model = model if stems.is_roformer_model(model) else spec.get("demucs", model)
        graph = {"1": {"class_type": "LoadAudio", "inputs": {"audio": name}},
                 "2": {"class_type": "Yue2Separate",
                       "inputs": {"audio": ["1", 0], "model": engine_model, "shifts": 1, "overlap": 0.25}}}
        saves = {}
        for index, stem in enumerate(keep):
            node = str(3 + index)
            saves[node] = stem
            graph[node] = {"class_type": "SaveAudio",
                           "inputs": {"audio": ["2", SEPARATE_OUTPUTS.index(stem)], "filename_prefix": f"yeufonic/stems-{token}/{stem}"}}
        prompt_id = await ENGINE.submit(graph)

        async def watch() -> None:
            while True:
                await asyncio.sleep(0.7)
                step = _gpu_separation_progress(ENGINE.progress.get(prompt_id) or {})
                if step:
                    report(*step)

        watcher = asyncio.create_task(watch())
        try:
            outcome, job = await _wait_for("separate", token, prompt_id)
        finally:
            watcher.cancel()
        if outcome != "done":
            raise RuntimeError(outcome)
        if job.get("status", {}).get("status_str") != "success":
            raise RuntimeError(_engine_error(job))

        report(0.92, "Collecting the stems")
        dest_dir.mkdir(parents=True, exist_ok=True)
        out: dict[str, str] = {}
        for node, stem in saves.items():
            item = ((job.get("outputs") or {}).get(node) or {}).get("audio", [None])[0]
            if not item:
                raise RuntimeError(f"the engine returned no {stem}")
            got = await ENGINE.download(item, work / f"{stem}.flac")
            target = dest_dir / f"{stem}.{fmt}"
            if fmt == "flac":
                shutil.move(str(got), str(target))
            else:
                codec = ["-c:a", "pcm_s16le"] if fmt == "wav" else ["-c:a", "libmp3lame", "-b:a", "320k"]
                await asyncio.to_thread(subprocess.run, ["ffmpeg", "-v", "error", "-y", "-i", str(got), *codec, str(target)],
                                        check=True, capture_output=True, timeout=600)
            out[stem] = str(target)
        report(1.0, "Done")
        return {"stems": out, "model": model, "format": fmt, "seconds": round(time.time() - started, 1), "device": "gpu"}
    except asyncio.CancelledError:
        if prompt_id:
            with contextlib.suppress(Exception):
                await ENGINE.cancel(prompt_id)
        raise
    finally:
        if prompt_id:
            ENGINE.forget(prompt_id)
        _drop_engine_inputs(f"stems-{token}.*")
        if config.ENGINE_OUTPUT_DIR:
            out_dir = config.ENGINE_OUTPUT_DIR / "yeufonic" / f"stems-{token}"
            if inside(out_dir, config.ENGINE_OUTPUT_DIR / "yeufonic") and out_dir.is_dir():
                shutil.rmtree(out_dir, ignore_errors=True)
        shutil.rmtree(work, ignore_errors=True)


async def run_identity_job(kind: str, song_id: str) -> None:
    field = IDENTITY_FIELDS[kind]
    song = identity_song(song_id)
    if not song or song[field] != "queued":
        return
    if not song["include"]:
        set_song(song_id, **{field: "none"})
        return
    set_song(song_id, **{field: "running"})
    folder = Path(song["stored_path"]).parent if song.get("stored_path") else None
    song_title = song.get("title") or song.get("file")
    log.info("Starting %s for corpus song '%s'", kind, song_title)
    CURRENT.clear()
    CURRENT.update({
        "kind": kind,
        "id": song_id,
        "prompt_id": None,
        "started": time.time(),
        "label": "External LLM" if kind in ("identity_style", "persona_style") and llm.is_external_enabled() else "Analysing",
    })
    try:
        if kind in ("identity_score", "persona_score"):
            CURRENT["label"] = "Finding key and tempo"
            source = Path(song["stored_path"])
            staged = await asyncio.to_thread(_without_tags, source, folder)
            abc, how = await _transcribe_corpus_song(kind, song_id, staged, folder)
            (folder / "score.abc").write_text(abc, encoding="utf-8")
            key, tempo = await asyncio.to_thread(identities.key_and_tempo, abc, source)
            set_song(song_id, key=key, tempo=tempo, score_state="done")
            log.info("Finished score analysis for corpus song '%s' (key=%s, tempo=%s%s)", song_title, key or "unknown",
                     tempo or "unknown", f"; transcribed {how}, after the full transcription failed" if how else "")
            maybe_draft(song_id)
        elif kind in ("identity_style", "persona_style"):
            # With no words, the external model has only a title; the local one listens to the music.
            owner = one("SELECT name, voice FROM identities WHERE id = ?", (song.get("identity_id") or song.get("persona_id"),)) or {}
            listens = identities.vocalless(owner.get("voice")) and bool(ENGINE.options.get("lyrics"))
            hint = None
            title = song.get("title") or song_title
            lyrics_text = song.get("lyrics") or ""
            artist = (owner.get("name") or "").strip()
            if llm.is_external_enabled() and not listens:
                CURRENT["label"] = "External LLM"
                log.info("Starting external LLM style analysis for corpus song '%s'%s (%s)",
                         title, f" by '{artist}'" if artist else "", song_id)
                try:
                    hint = await llm.describe_song_style(title=title, lyrics_text=lyrics_text, artist=artist)
                    set_song(song_id, style_hint=hint, style_state="done")
                    log.info("Finished external LLM style analysis for corpus song '%s': %s", song_title, hint[:60] + "..." if len(hint) > 60 else hint)
                except Exception as exc:
                    llm.record_alert_from_exception(exc)
                    log.warning("External LLM style analysis failed for corpus song '%s' (%s): %s", title, song_id, exc)
                    if ENGINE.options_loaded and ENGINE.options.get("lyrics"):
                        log.warning("Falling back to local Gemma style analysis for corpus song '%s'", song_title)
                    else:
                        raise
            if hint is None:
                CURRENT["label"] = "Local Gemma"
                # Gemma is optional (the Windows installer can leave it out).  Without it
                # the engine cannot run this, and says so only in its own terms.
                if ENGINE.options_loaded and not ENGINE.options.get("lyrics"):
                    raise RuntimeError("needs Gemma 4 on this PC, or an external LLM set in Settings")
                samples = await asyncio.to_thread(identities.read_mono, Path(song["stored_path"]))
                middle = len(samples) / identities.CHUNK_RATE * 0.4
                clip = identities.write_chunk(samples, (middle, middle + 30), folder / "style-clip.wav")
                name = await _upload(clip, f"identity-{song_id}-style.wav")
                prompt = identities.gemma_style_prompt(title=title, artist=artist, lyrics_text=lyrics_text)
                job = await _run_graph(kind, song_id, _gemma_graph(prompt, [name], 180))
                raw_text = " ".join((_texts_in_order(job) or [""])[0].split())
                hint = llm.clean_style_tags(raw_text, title=title) or raw_text[:300]
                set_song(song_id, style_hint=hint, style_state="done")
                log.info("Finished style analysis for corpus song '%s': %s", song_title, hint[:60] + "..." if len(hint) > 60 else hint)
    except Exception as exc:  # noqa: BLE001
        if song_id in STOPPED_SONGS or song_id in CANCELLED:
            STOPPED_SONGS.discard(song_id)
            CANCELLED.discard(song_id)
            log.info("%s for '%s' (%s) stopped", kind, song_title, song_id)
            set_song(song_id, **{field: "none"}, error="stopped")
            return
        log.warning("%s for '%s' (%s) failed: %s", kind, song_title, song_id, exc)
        set_song(song_id, **{field: "failed"}, error=f"{kind.split('_')[1]}: {exc}"[:400])
        if kind in ("identity_score", "persona_score"):
            if song.get("stored_path") and (not song.get("key") or not song.get("tempo")):
                with contextlib.suppress(Exception):
                    fb_key, fb_tempo = await asyncio.to_thread(identities.audio_key_and_tempo, Path(song["stored_path"]))
                    if fb_key or fb_tempo:
                        set_song(song_id, key=song.get("key") or fb_key, tempo=song.get("tempo") or fb_tempo)
            maybe_draft(song_id)
    finally:
        CURRENT.clear()
        CANCELLED.discard(song_id)
        STOPPED_SONGS.discard(song_id)
        # The copies made for the engine are not read again; Settings > Storage can keep them.
        if get_setting("storage.working_copies", "remove") != "keep":
            freed = await asyncio.to_thread(storage.drop_working_copies, folder, song_id)
            if freed:
                log.debug("Removed %d bytes of working copies for corpus song %s", freed, song_id)


run_persona_job = run_identity_job


# --------------------------------------------------------------- training a LoRA
#
# Everything from here to cancel_train is reached only when config.TRAINING_ENABLED is
# set and the engine image carries the trainer (WITH_TRAINER=1), both the defaults.
#
# The trainer is a ComfyUI node pack inside the engine image.  It reads a folder of
# audio with a caption beside each file and writes a LoRA into the engine's
# models/loras.  It holds the GPU for the better part of an hour — measured: 5000
# steps, 44 minutes, 12.5 GB — so nothing else that needs the card may start while it
# runs, and the routes refuse to start it while something else is using the card.

def _sample_regularization_prompts(dataset_dir: Path, regularization: str) -> tuple[str, str]:
    """When ``regularization`` is a percentage (e.g. '50%', '25%', '10%') or numeric cap, sample
    evenly spaced style lines and a representative lyric excerpt across the exported corpus."""
    spec = (regularization or "").strip()
    if not spec or spec in ("on", "all", "100%", "off") or not dataset_dir.is_dir():
        return "", ""
    entries: list[tuple[str, Path]] = []
    for style_path in sorted(dataset_dir.glob("*.style.txt")):
        with contextlib.suppress(OSError):
            line = " ".join(style_path.read_text(encoding="utf-8").split()).strip()
            if line:
                entries.append((line, style_path))
    if not entries:
        return "", ""
    try:
        if spec.endswith("%"):
            pct = float(spec[:-1].strip())
            if pct <= 0 or pct >= 100:
                return "", ""
            limit = max(1, round(len(entries) * pct / 100.0))
        else:
            limit = int(spec)
    except (TypeError, ValueError):
        return "", ""
    if limit <= 0 or len(entries) <= limit:
        return "", ""
    if limit == 1:
        indices = [0]
    else:
        indices = [round(i * (len(entries) - 1) / (limit - 1)) for i in range(limit)]
    chosen = [entries[idx] for idx in dict.fromkeys(indices)]
    reg_styles = "\n".join(style for style, _ in chosen)
    reg_lyrics = ""
    for _, style_path in chosen:
        stem = style_path.name[:-len(".style.txt")]
        lyrics_path = dataset_dir / f"{stem}.lyrics.txt"
        with contextlib.suppress(OSError):
            if lyrics_path.is_file():
                lines = [ln.rstrip() for ln in lyrics_path.read_text(encoding="utf-8").splitlines()]
                non_empty = [ln for ln in lines if ln.strip() and ln.strip().lower() != "[instrumental]"]
                if non_empty:
                    reg_lyrics = "\n".join(lines[:16]).strip()
                    break
    log.info("Regularization: sampling %d of %d corpus style prompts (%s) for base-model reference scores",
             len(chosen), len(entries), spec)
    return reg_styles, reg_lyrics


def full_quality_installed() -> bool:
    """Whether the full-quality (BF16) model is installed: what the engine lists once it has said, before that the
    models folder when it is in use."""
    if ENGINE.options_loaded:
        return config.TRAIN_CHECKPOINT in (ENGINE.options.get("checkpoints") or [])
    if config.CHECKPOINT == config.CHECKPOINT_BF16:
        ckpt_dir = config.MODELS_DIR / "checkpoints"
        if ckpt_dir.is_dir():
            return (ckpt_dir / config.TRAIN_CHECKPOINT).is_file()
        return True
    return False


def training_checkpoint() -> str:
    """The model a LoRA learns from.  The full-quality one wherever it is installed, unless low-memory training is on
    (the default where it is not installed): then the model in use, so a low-memory model chosen with YUE2_CHECKPOINT
    trains as it renders.  Renders follow YUE2_CHECKPOINT alone, so with both models installed the setting is what
    keeps training on full quality."""
    full = full_quality_installed()
    allowed = get_setting("training.allow_int8", None) or ("off" if full else "on")
    return config.CHECKPOINT_BF16 if full and allowed != "on" else config.CHECKPOINT


def train_graph(audio_folder: str, dataset_name: str, lora_name: str, steps: int,
                rank_planner: int = 64, rank_decoder: int = 32,
                max_minutes: float = 6.0, max_tokens: int | None = None,
                *,
                branches: str = "both",
                regularization: str = "on",
                semantic_tokens: str = "off",
                keep_strategy: str = "best_eval",
                targets: str = "attention+mlp",
                conditioning: str = "compact",
                reg_styles: str = "",
                reg_lyrics: str = "") -> dict:
    """The dual-branch YuE2 training graph in ComfyUI prompt API format.

    Encodes dataset latents and transcribes scores, optionally generates base-model
    regularization class priors, trains planner LoRA (composition/harmony) and/or
    acoustic LoRA (timbre/production), and saves the trained branches.
    """
    decoder_steps = config.TRAIN_DECODER_STEPS if config.TRAIN_DECODER_STEPS else steps
    train_planner = branches in ("both", "planner")
    train_acoustic = branches in ("both", "acoustic")
    use_reg = train_planner and (regularization != "off")
    use_sem = semantic_tokens == "on"
    keep_eval = keep_strategy != "final"
    target_mods = targets if targets in ("attention+mlp", "attention") else "attention+mlp"

    graph: dict = {
        "1": {
            "class_type": "CheckpointLoaderSimple",
            "inputs": {
                "ckpt_name": training_checkpoint(),
            },
        },
        "2": {
            "class_type": "AudioEncoderLoader",
            "inputs": {
                "audio_encoder_name": "sheetsage2_bf16.safetensors",
            },
        },
        "3": {
            "class_type": "YuE2TrainerDatasetFolder",
            "inputs": {
                "folder": audio_folder,
                "default_style": "",
                "default_lyrics": "[instrumental]",
                "recursive": True,
            },
        },
        "4": {
            "class_type": "YuE2TrainerEncodeDataset",
            "inputs": {
                "dataset": ["3", 0],
                "vae": ["1", 2],
                "audio_encoder": ["2", 0],
                "transcribe": "full",
                "max_seconds": float(max_minutes * 60) if max_minutes and max_minutes > 0 else 0.0,
                "window_seconds": 60,
                "cache_dir": "yue2_trainer_cache",
                "force_reencode": False,
                "vae_precision": "fp32",
            },
        },
    }

    if use_reg:
        graph["5"] = {
            "class_type": "YuE2TrainerRegularizationScores",
            "inputs": {
                "clip": ["1", 1],
                "styles": reg_styles,
                "lyrics": reg_lyrics,
                "scores_per_prompt": 1,
                "mode": "full",
                "music_seconds": 0.0,
                "seed": 0,
                "max_abc_tokens": 2048,
                "temperature": 0.7,
                "top_p": 0.9,
                "top_k": 30,
                "repetition_penalty": 1.005,
                "folder": "yue2_regularization",
                "dataset": ["4", 0],
            },
        }

    if train_planner:
        planner_inputs = {
            "clip": ["1", 1],
            "dataset": ["4", 0],
            "train_abc": True,
            "train_semantic": use_sem,
            "abc_mode": "full",
            "max_tokens": max_tokens or config.TRAIN_MAX_TOKENS,
            "steps": max(50, steps),
            "learning_rate": 5e-5,
            "rank": rank_planner,
            "alpha": float(rank_planner),
            "targets": target_mods,
            "batch_size": 1,
            "grad_accumulation": 1,
            "warmup_steps": 10,
            "seed": 0,
            "optimizer": "AdamW",
            "lora_dtype": "fp32",
            "gradient_checkpointing": True,
            "max_grad_norm": 1.0,
            "existing_lora": "[None]",
            "save_every": config.TRAIN_CHECKPOINT_EVERY,
            "save_name": f"{lora_name}_planner",
            "devices": "auto",
            "log_every": 1,
            "tensorboard": False,
            "tensorboard_dir": "yue2_tensorboard",
            "lr_schedule": "cosine",
            "eval_every": 25 if keep_eval else 0,
            "eval_samples": 8,
            "eval_holdout": 1 if keep_eval else 0,
            "resume_state": False,
            "regularization_fraction": (config.TRAIN_ARTIST_FRACTION if hasattr(config, "TRAIN_ARTIST_FRACTION") else 0.5) if use_reg else 0.0,
            "kl_weight": 0.0 if use_reg else 0.5,
            "abc_dropout": 0.0,
            "probe_every": 0,
            "probe_style": "",
            "probe_lyrics": "",
            "probe_max_tokens": 8192,
            "probe_seed": 0,
            "probe_abc": "",
            "sample_every": 0,
            "sample_seconds": 30.0,
            "sample_seed": 0,
            "sample_device": "auto",
            "keep": "final",
            "ema_decay": 0.0,
        }
        if use_reg:
            planner_inputs["regularization"] = ["5", 0]
        graph["6"] = {
            "class_type": "YuE2TrainerPlannerLoRA",
            "inputs": planner_inputs,
        }
        graph["8"] = {
            "class_type": "YuE2TrainerSaveLoRA",
            "inputs": {
                "lora": ["6", 0],
                "name": f"{lora_name}_planner",
                "add_timestamp": False,
                "loss_map": ["6", 1],
            },
        }

    if train_acoustic:
        graph["7"] = {
            "class_type": "YuE2TrainerAcousticLoRA",
            "inputs": {
                "model": ["1", 0],
                "clip": ["1", 1],
                "dataset": ["4", 0],
                "segment_seconds": 30.0,
                "prefix_mode": "full",
                "use_semantic_tokens": use_sem,
                "train_acoustic_head": use_sem,
                "timestep_sampling": "uniform",
                "shift": 1.0,
                "sample_every": 0,
                "sample_tokens": "",
                "sample_seconds": 30.0,
                "sample_seed": 0,
                "steps": decoder_steps,
                "learning_rate": 1e-4,
                "rank": rank_decoder,
                "alpha": float(rank_decoder),
                "targets": target_mods,
                "batch_size": 1,
                "grad_accumulation": 1,
                "warmup_steps": 10,
                "seed": 0,
                "optimizer": "AdamW",
                "lora_dtype": "fp32",
                "gradient_checkpointing": True,
                "max_grad_norm": 1.0,
                "existing_lora": "[None]",
                "save_every": config.TRAIN_CHECKPOINT_EVERY,
                "save_name": f"{lora_name}_acoustic",
                "devices": "auto",
                "log_every": 1,
                "tensorboard": False,
                "tensorboard_dir": "yue2_tensorboard",
                "lr_schedule": "cosine",
                "caption_dropout": 0.1,
                "conditioning": conditioning if conditioning in ("compact", "inference_like") else "compact",
                "eval_every": 25 if keep_eval else 0,
                "eval_samples": 8,
                "eval_holdout": 1 if keep_eval else 0,
                "resume_state": False,
                "keep": "best_eval" if keep_eval else "final",
                "ema_decay": 0.99 if keep_eval else 0.0,
                "vae": ["1", 2],
            },
        }
        graph["9"] = {
            "class_type": "YuE2TrainerSaveLoRA",
            "inputs": {
                "lora": ["7", 0],
                "name": f"{lora_name}_acoustic",
                "add_timestamp": False,
                "loss_map": ["7", 1],
            },
        }

    return graph


def _run_state(run_id: str, **changes) -> None:
    sets = ", ".join(f"{key} = ?" for key in changes)
    execute(f"UPDATE lora_runs SET {sets} WHERE id = ?", (*changes.values(), run_id))


async def run_lora_train(run_id: str) -> None:
    run = one("SELECT * FROM lora_runs WHERE id = ?", (run_id,))
    if not run or run["state"] != "queued":
        return   # cancelled or deleted while it waited
    identity = one("SELECT * FROM identities WHERE id = ?", (run["identity_id"],))
    if not identity:
        _run_state(run_id, state="failed", error="the corpus is gone", finished_at=time.time())
        return
    dataset = config.DATA_DIR / "identities" / run["identity_id"] / "dataset"
    if not dataset.is_dir() or not any(dataset.glob("*.flac")):
        _run_state(run_id, state="failed", error="export the training set first", finished_at=time.time())
        return
    if not config.ENGINE_INPUT_DIR:
        _run_state(run_id, state="failed", error="the app cannot see the engine's input folder",
                   finished_at=time.time())
        return

    # The node reads a folder, and the engine can only read its own, so the set is
    # copied in.
    staged = config.ENGINE_INPUT_DIR / f"lora-{run_id}"
    try:
        await asyncio.to_thread(remove_tree, staged)
        await asyncio.to_thread(shutil.copytree, dataset, staged)
    except OSError as exc:
        _run_state(run_id, state="failed", error=f"could not stage the training set: {exc}",
                   finished_at=time.time())
        return

    started = time.time()
    _run_state(run_id, state="running", stage="Building dataset & tokens", progress=0.0,
               started_at=started, error=None)
    try:
        steps = max(50, int(run["steps"]))
        rank_planner = int(run.get("rank") or config.TRAIN_RANK_PLANNER)
        rank_decoder = config.TRAIN_RANK_DECODER
        branches = get_setting("training.branches", "both") or "both"
        regularization = get_setting("training.regularization", "off") or "off"
        semantic_tokens = get_setting("training.semantic_tokens", "off") or "off"
        keep_strategy = get_setting("training.keep_strategy", "best_eval") or "best_eval"
        targets = get_setting("training.targets", "attention+mlp") or "attention+mlp"
        conditioning = get_setting("training.conditioning", "compact") or "compact"
        max_min_setting = get_setting("training.max_minutes", "auto") or "auto"
        log.info("Starting LoRA training run %s for corpus '%s' (%d steps, rank=%d, branches=%s, conditioning=%s, name=%s)",
                 run_id, identity["name"], steps, rank_planner, branches, conditioning, run["lora_name"])
        # Whatever analysis or renders left loaded would share the card with the trainer,
        # and preparing long songs already takes most of a 16 GB card.
        await ENGINE.free()
        # How much of each song, and how large a context, from the card as it is now (the
        # engine has just let go of what it held, and that is counted as free).
        sizing = trainsize.for_corpus(
            [r["duration"] for r in rows("SELECT duration FROM identity_songs WHERE identity_id = ? AND include = 1",
                                         (identity["id"],))], ENGINE.gpu())
        minutes = sizing["minutes"]
        if max_min_setting != "auto":
            with contextlib.suppress(ValueError):
                minutes = float(max_min_setting)
        log.info("Training on %s. %s", sizing["reason"],
                 "" if not config.TRAIN_MINUTES_AUTO else "Set TRAIN_MAX_MINUTES to change it.")
        if sizing["tight"]:
            log.warning("This card is short of memory for training: preparing the songs may run out at %s",
                        trainsize.clock(sizing["minutes"]))
        if sizing.get("ram_tight") and sizing.get("ram_gb") is not None:
            log.warning("System RAM visible to the engine is %.1f GB; LoRA training recommends at least 32 GB, "
                        "or the OS may stop the engine mid-run", sizing["ram_gb"])
        reg_styles, reg_lyrics = _sample_regularization_prompts(dataset, regularization)
        graph = train_graph(f"lora-{run_id}", f"dataset_{run_id}",
                            run["lora_name"], steps, rank_planner, rank_decoder,
                            minutes, sizing["tokens"],
                            branches=branches,
                            regularization=regularization,
                            semantic_tokens=semantic_tokens,
                            keep_strategy=keep_strategy,
                            targets=targets,
                            conditioning=conditioning,
                            reg_styles=reg_styles,
                            reg_lyrics=reg_lyrics)
        await _run_graph("train", run_id, graph)
        produced = await finish_training(run, identity)
        _run_state(run_id, state="done", stage=None, progress=1.0, finished_at=time.time(),
                   elapsed=round(time.time() - started, 1))
        log.info("LoRA training run %s for corpus '%s' finished in %.1fs -> %s",
                 run_id, identity["name"], time.time() - started, produced)
    except Exception as exc:  # noqa: BLE001
        log.warning("training %s failed: %s", run_id, exc)
        _run_state(run_id, state="failed", error=str(exc)[:300], finished_at=time.time(),
                   elapsed=round(time.time() - started, 1))
    finally:
        await asyncio.to_thread(remove_tree, staged)


def _merge_lora_files(paths: list[Path], out_path: Path) -> dict:
    """Merge disjoint LoRA files (e.g. acoustic diffusion_model.* and planner text_encoders.*)
    into a single canonical safetensors file with metadata."""
    import safetensors.torch
    merged = {}
    parts = []
    for path in paths:
        if not path.is_file():
            continue
        with contextlib.suppress(OSError):
            os.chmod(path, 0o644)
        try:
            sd = safetensors.torch.load_file(str(path), device="cpu")
            merged.update(sd)
            meta = {}
            with contextlib.suppress(Exception):
                with safetensors.safe_open(str(path), "pt") as handle:
                    raw_meta = handle.metadata() or {}
                    meta = json.loads(raw_meta.get("yue2_trainer", "{}"))
            parts.append({"file": path.name, "keys": len(sd), **{k: meta.get(k) for k in ("kind", "steps", "rank", "alpha", "save_name", "kept_step") if k in meta}})
        except Exception as exc:
            log.warning("Could not load LoRA file %s for merge: %s", path, exc)
    if not merged:
        return {}
    metadata = {
        "kind": "merged",
        "parts": parts,
        "model_keys": sum(1 for k in merged if k.startswith("diffusion_model.")),
        "clip_keys": sum(1 for k in merged if k.startswith("text_encoders.")),
    }
    out_path.parent.mkdir(parents=True, exist_ok=True)
    safetensors.torch.save_file(merged, str(out_path), metadata={"yue2_trainer": json.dumps(metadata)})
    with contextlib.suppress(OSError):
        os.chmod(out_path, 0o644)
    return metadata


def run_checkpoints(name: str, root: Path) -> list[Path]:
    """A run's checkpoints (name_stepN), in step order."""
    return sorted(root.glob(f"{name}_step*.safetensors"),
                  key=lambda path: int(re.sub(r"\D", "", path.stem.rsplit("_step", 1)[1]) or 0))


async def finish_training(run: dict, identity: dict, stopped: bool = False) -> str:
    """What a run does once the engine has written its files: merges planner and
    acoustic LoRAs into the canonical corpus LoRA; checkpoints are kept or deleted
    as Settings says, and noted under it; the corpus remembers it.

    Also for a run that stopped short (stopped=True): the same from what it saved, its
    best copy, or failing that its last checkpoint, which then stays a checkpoint too.
    Returns the LoRA's file name."""
    root = loras.folder()
    if not root:
        raise RuntimeError("the app cannot see the LoRA folder")
    name = run["lora_name"]

    # If the trainer produced separate planner and acoustic weights, merge them into the canonical LoRA.
    planner_file = root / f"{name}_planner.safetensors"
    acoustic_file = root / f"{name}_acoustic.safetensors"
    if not acoustic_file.is_file():
        raw_ac = root / f"{name}_acoustic_raw.safetensors"
        if raw_ac.is_file():
            acoustic_file = raw_ac
    canonical = root / f"{name}.safetensors"

    for f in (acoustic_file, planner_file, canonical):
        if f and f.exists():
            with contextlib.suppress(OSError):
                os.chmod(f, 0o644)

    if planner_file.is_file() and acoustic_file.is_file():
        log.info("Merging planner and acoustic LoRAs into %s", canonical.name)
        merged_meta = _merge_lora_files([acoustic_file, planner_file], canonical)
        if len(merged_meta.get("parts", [])) == 2:
            planner_file.unlink(missing_ok=True)
            acoustic_file.unlink(missing_ok=True)
    elif acoustic_file.is_file() and not canonical.is_file():
        shutil.copyfile(acoustic_file, canonical)
        acoustic_file.unlink(missing_ok=True)
    elif planner_file.is_file() and not canonical.is_file():
        shutil.copyfile(planner_file, canonical)
        planner_file.unlink(missing_ok=True)

    # Merge step checkpoints if planner/acoustic split checkpoints exist
    planner_steps: dict[int, list[Path]] = collections.defaultdict(list)
    for p in root.glob(f"{name}_planner_*.safetensors"):
        if p.name.endswith("_raw.safetensors"):
            continue
        with contextlib.suppress(Exception):
            match = re.search(r"_(?:step)?(\d+)\.safetensors$", p.name)
            if match:
                planner_steps[int(match.group(1))].append(p)
    acoustic_steps: dict[int, list[Path]] = collections.defaultdict(list)
    for p in root.glob(f"{name}_acoustic_*.safetensors"):
        if p.name.endswith("_raw.safetensors"):
            continue
        with contextlib.suppress(Exception):
            match = re.search(r"_(?:step)?(\d+)\.safetensors$", p.name)
            if match:
                acoustic_steps[int(match.group(1))].append(p)
    for step_num in sorted(set(planner_steps) | set(acoustic_steps)):
        step_canonical = root / f"{name}_step{step_num}.safetensors"
        ac_list = [p for p in acoustic_steps.get(step_num, []) if p.is_file()]
        pl_list = [p for p in planner_steps.get(step_num, []) if p.is_file()]
        to_merge = []
        if ac_list:
            to_merge.append(ac_list[0])
        if pl_list:
            to_merge.append(pl_list[0])
        if len(to_merge) > 1:
            _merge_lora_files(to_merge, step_canonical)
        elif len(to_merge) == 1 and not step_canonical.is_file():
            shutil.copyfile(to_merge[0], step_canonical)
            with contextlib.suppress(OSError):
                os.chmod(step_canonical, 0o644)
        for p in ac_list + pl_list:
            p.unlink(missing_ok=True)
            p.with_suffix(".resume").unlink(missing_ok=True)

    produced = None
    for cand_name in (f"{name}.safetensors", f"{name}_best.safetensors"):
        cand = root / cand_name
        if cand.exists():
            produced = cand
            break
    snapshots = run_checkpoints(name, root)
    if produced is None and stopped and snapshots:
        produced = snapshots[-1]
    if not produced or not produced.exists():
        raise RuntimeError("the engine wrote no LoRA file" if not stopped else "the run saved nothing to finish from")
    # The engine writes as root.  Its trainer is patched to leave the files readable;
    # an engine image built before that patch leaves them to root alone, and nothing
    # after this point can work.  Say so rather than finish half the job.
    if not os.access(produced, os.R_OK):
        raise RuntimeError(f"the engine wrote {produced.name} but this app cannot read it (it is readable "
                           "by root only). Rebuild the engine image (docker compose build engine), and make "
                           "the files readable: docker compose exec engine chmod 644 /app/models/loras/*.safetensors")

    # Ensure all produced checkpoints and logs are readable by non-root processes
    for p in root.glob(f"{name}*"):
        with contextlib.suppress(OSError):
            os.chmod(p, 0o644)

    was_best = produced.name == f"{name}_best.safetensors"
    if produced != canonical:
        with contextlib.suppress(OSError):
            shutil.copyfile(produced, canonical)
            with contextlib.suppress(OSError):
                os.chmod(canonical, 0o644)
            produced = canonical
    # The best is now the file above, so its copy goes.  The snapshots go too unless
    # Settings keeps them, in a group of their own: the published LoRAs were each a
    # checkpoint picked by ear, often well before the last, and the trainer's own
    # "best" only follows the planner's loss.
    if produced == canonical and was_best:
        with contextlib.suppress(OSError):
            (root / f"{name}_best.safetensors").unlink(missing_ok=True)

    # Clean up single-branch intermediate files, raw un-averaged weights, and optimizer resume states
    for pat in (f"{name}_acoustic*", f"{name}_planner*", f"{name}*.resume", f"{name}*.tmp"):
        for p in root.glob(pat):
            with contextlib.suppress(OSError):
                p.unlink()

    # Parse training log if present to check loss progression against reference targets
    # (blgr_rhodope: artist ~4.635, regularizer ~3.576, decoder ~1.069).
    log_file = root / f"{name}_log.json"
    if log_file.exists():
        try:
            log_data = json.loads(log_file.read_text(encoding="utf-8"))
            if log_data and isinstance(log_data, list):
                last = log_data[-1]
                log.info("LoRA %s training finished. Final losses: artist=%s (target ~4.635), "
                         "regularizer=%s (target ~3.576), decoder=%s (target ~1.069)",
                         name, last.get("artist"), last.get("regularizer"), last.get("decoder"))
        except Exception as e:
            log.debug("Could not parse training log %s: %s", log_file, e)

    # Name it, group it, and remember it on the corpus.
    await asyncio.to_thread(loras.write_note, produced, identity["trigger_word"], identity["name"],
                            title=identity["name"])
    # Kept unless Settings says otherwise: each is as big as the LoRA itself.
    if get_setting("training.checkpoints", "keep") == "delete":
        for snapshot in snapshots:
            with contextlib.suppress(OSError, ValueError):
                loras.remove(snapshot.name, root)
        snapshots = []
    for snapshot in snapshots:
        step = snapshot.stem.rsplit("_step", 1)[1].lstrip("0") or "0"
        await asyncio.to_thread(loras.write_note, snapshot, identity["trigger_word"], identity["name"],
                                title=f"{identity['name']} · step {step}", family=loras.CHECKPOINT_FAMILY)
    execute("UPDATE identities SET lora = ? WHERE id = ?", (produced.name, identity["id"]))
    # A finished run no longer needs its training set, if Settings says to let it go.  A run that
    # stopped short keeps it: the person may want to try again.
    if not stopped and get_setting("storage.training_set", "keep") == "delete":
        freed = await asyncio.to_thread(storage.drop_training_set, identity["id"], run["id"])
        log.info("Removed the training set of corpus '%s' (%.1f GB); Export writes it again", identity["name"], freed / 1e9)
    with contextlib.suppress(Exception):
        await ENGINE.refresh_options()
    return produced.name


async def cancel_train(run_id: str) -> None:
    run = one("SELECT * FROM lora_runs WHERE id = ?", (run_id,))
    if not run:
        return
    if run["state"] == "queued":
        _run_state(run_id, state="cancelled", finished_at=time.time(), error="cancelled")
        return
    if run["state"] == "running":
        CANCELLED.add(run_id)
        if CURRENT.get("id") == run_id and CURRENT.get("prompt_id"):
            await ENGINE.cancel(CURRENT["prompt_id"])
        _run_state(run_id, state="cancelled", finished_at=time.time(), error="cancelled")


async def cancel_lyrics(record: dict) -> None:
    if record["status"] == "queued":
        record.update({"status": "failed", "error": "cancelled"})
    elif record["status"] == "running":
        CANCELLED.add(record["id"])
        if CURRENT.get("id") == record["id"] and CURRENT.get("prompt_id"):
            await ENGINE.cancel(CURRENT["prompt_id"])


async def cancel_style(record: dict) -> None:
    if record["status"] == "queued":
        record.update({"status": "failed", "error": "cancelled"})
    elif record["status"] == "running":
        CANCELLED.add(record["id"])
        task = _STYLE_TASKS.get(record["id"])
        if task and not task.done():
            task.cancel()
        if CURRENT.get("id") == record["id"] and CURRENT.get("prompt_id"):
            await ENGINE.cancel(CURRENT["prompt_id"])


async def cancel_waiting(kind: str, ref_id: str, whole_song: bool = True) -> bool:
    """Take back a job still waiting for the GPU.  The worker skips anything no longer
    'queued', so this only changes the state.  An analysis or a transcription goes back
    to what it was before, so cancelling a re-run keeps the earlier result; a take is
    cancelled as it is from its own card."""
    if kind in IDENTITY_FIELDS:
        field = IDENTITY_FIELDS[kind]
        song = identity_song(ref_id)
        if not song or song[field] != "queued":
            return False
        had = (song.get("key") or song.get("tempo")) if field == "score_state" else song.get("style_hint")
        set_song(ref_id, **{field: "done" if had else "none"})
        log.info("Cancelled waiting %s for corpus song '%s'", kind, song.get("title") or ref_id)
        if whole_song:
            await stop_song_analysis(ref_id)
        return True
    if kind in ("identity_prep", "persona_prep"):
        song = identity_song(ref_id)
        if not song or "queued" not in (song.get("vocals_state"), song.get("lyrics_state")):
            return False
        await stop_song_analysis(ref_id)
        log.info("Cancelled waiting corpus prep for '%s'", song.get("title") or ref_id)
        return True
    if kind == "lyrics":
        record = LYRICS.get(ref_id)
        if not record or record["status"] != "queued":
            return False
        await cancel_lyrics(record)
        return True
    if kind == "style":
        record = STYLE_DRAFTS.get(ref_id)
        if not record or record["status"] != "queued":
            return False
        await cancel_style(record)
        return True
    if kind == "transcribe":
        source = one("SELECT title, abc FROM sources WHERE id = ? AND transcribe_state = 'queued'", (ref_id,))
        if not source:
            return False
        state = "done" if (source["abc"] or "").strip() else "none"
        execute("UPDATE sources SET transcribe_state = ?, transcribe_error = NULL WHERE id = ? AND transcribe_state = 'queued'",
                (state, ref_id))
        log.info("Cancelled waiting transcription for source '%s'", source["title"] or ref_id)
        return True
    if kind in ("render", "plan"):
        take = one("SELECT * FROM takes WHERE id = ?", (ref_id,))
        if not take or take["status"] != "queued":
            return False
        await cancel_take(take)
        return True
    if kind == "art":
        if ref_id not in ART_WAITING:
            return False
        ART_WAITING.remove(ref_id)
        artwork.STATE.pop(ref_id, None)
        log.info("Cancelled a waiting picture for take %s", ref_id)
        return True
    return False


def waiting_jobs() -> list[dict]:
    """App jobs not yet sent to the engine, in the order the worker will take them."""
    prep = [{"kind": "identity_prep", "id": item["id"]} for item in IDENTITY_QUEUE._queue]
    return prep + list(QUEUE._queue) + [{"kind": "art", "id": take_id} for take_id in ART_WAITING]


async def wait_for_engine() -> None:
    """A job asked for while the engine is still starting waits for it rather than
    failing.  Once it answers, a moment more for its node list, which the keeper reads
    next; an engine that stays offline is left to fail the job as before."""
    while ENGINE.starting:
        await asyncio.sleep(1)
    # An engine whose job thread died would take the job and never run it: wait for
    # the restart instead, which the keeper notices.
    while getattr(ENGINE, "stuck_on", None):
        await asyncio.sleep(2)
    for _ in range(15):
        if not ENGINE.online or ENGINE.options_loaded:
            return
        await asyncio.sleep(1)


async def next_gpu_job() -> tuple[dict, bool]:
    """The worker's next job, and whether it came from QUEUE: the song work and everything else first, a waiting
    picture only once no take is queued or running (so not between a plan and the render it leads to)."""
    while True:
        if not QUEUE.empty():
            return QUEUE.get_nowait(), True
        if ART_WAITING and not songs_in_flight():
            return {"kind": "art", "id": ART_WAITING.popleft()}, False
        try:   # wait for work, looking again every two seconds: a picture may have joined its line meanwhile, or
            # the take holding pictures back may have finished
            return await asyncio.wait_for(QUEUE.get(), timeout=2), True
        except asyncio.TimeoutError:
            continue


def unload_when_idle(kind: str = "") -> bool:
    """Whether to ask the engine to unload once a job ends, as UNLOAD_WHEN_IDLE says.

    After a picture, on any GPU unless it says "0", even when songs are waiting: none of them uses
    klein's models (a picture steps aside for song work), and left loaded they hold most of a 16 GB card
    with the 9B, out of reach of the app's own GPU work (stems, hearing) and of other programs.  Not when
    another picture is next, which would only load them again.  After other work, where it says so
    ("auto": where the GPU shares the computer's memory) and only when nothing else is waiting (a plan's
    own render is queued before the plan's job ends)."""
    setting = config.UNLOAD_WHEN_IDLE
    if setting in ("0", "false", "no", "off"):
        return False
    if kind == "art":   # the next picture goes only when no song is waiting or under way (next_gpu_job)
        return not (ART_WAITING and QUEUE.empty() and not songs_in_flight())
    if kind == "animate":   # the video model (LTX-2.5) is larger than the card: left loaded, it holds the card idle
        return QUEUE.empty()
    wanted = ENGINE.shares_memory if setting == "auto" else setting in ("1", "true", "yes", "on")
    return wanted and QUEUE.empty() and not ART_WAITING


# An audition (the editor's Hear it) keeps a voice loaded on the voice service, about a gigabyte of the card: it is
# let go before any other GPU work starts here, and the editor does not audition while such work runs.
AUDITION_HELD = {"at": 0.0}


async def release_audition() -> None:
    if not AUDITION_HELD["at"] or not config.VOICE_URL:
        return
    AUDITION_HELD["at"] = 0.0
    with contextlib.suppress(Exception):
        async with httpx.AsyncClient(timeout=15.0) as client:
            await client.post(config.VOICE_URL + "/audition/free")


def gpu_busy() -> bool:
    """Whether GPU work is under way here (a render, a plan, training), which an audition must not share the card with."""
    return bool(CURRENT)


async def worker() -> None:
    while True:
        job, queued = await next_gpu_job()
        await release_audition()
        try:
            await wait_for_engine()
            await run_job(job["kind"], job["id"])
        except asyncio.CancelledError:
            raise
        except Exception as exc:  # noqa: BLE001
            log.exception("job crashed")
            fail(job["kind"], job["id"], f"internal error: {exc}")
        finally:
            if queued:
                QUEUE.task_done()
        if unload_when_idle(job["kind"]):
            await ENGINE.free()


async def keeper() -> None:
    """Keep the engine status fresh for the page, and read the node schemas again
    when the engine comes back or every few minutes."""
    last_options = time.time() if ENGINE.options_loaded else 0.0
    was_online = ENGINE.online
    while True:
        await ENGINE.refresh_status()
        now = time.time()
        if ENGINE.online and (not was_online or not ENGINE.options_loaded or now - last_options > 300):
            try:
                await ENGINE.refresh_options()
                last_options = now
            except Exception as exc:  # noqa: BLE001
                log.warning("option refresh failed: %s", exc)
        if ENGINE.online != was_online:
            log.info("engine %s", "online" if ENGINE.online else f"offline: {ENGINE.last_error}")
        was_online = ENGINE.online
        # Whether the external provider can draw take pictures: asked now and then (remembered for hours).
        if not _ART_CHECK or _ART_CHECK[0].done():
            _ART_CHECK[:] = [asyncio.create_task(artwork.check_external())]
        await asyncio.sleep(2)


# ---------------------------------------------------------------------- stem lane
def fail_stem(set_id: str, message: str) -> None:
    log.warning("stems %s failed: %s", set_id, message)
    execute("UPDATE stem_sets SET status = 'failed', error = ?, stage = NULL WHERE id = ?", (message, set_id))


async def run_stems_job(set_id: str) -> None:
    job = one("SELECT * FROM stem_sets WHERE id = ?", (set_id,))
    if not job or job["status"] != "queued":
        return
    started = time.time()
    execute("UPDATE stem_sets SET status = 'running', stage = 'Starting', progress = 0 WHERE id = ?", (set_id,))

    input_path = None
    if job["take_id"]:
        row = one("SELECT audio_path FROM takes WHERE id = ?", (job["take_id"],))
        input_path = row["audio_path"] if row else None
    elif job["source_id"]:
        row = one("SELECT stored_path FROM sources WHERE id = ?", (job["source_id"],))
        input_path = row["stored_path"] if row else None
    if not input_path or not Path(input_path).exists():
        fail_stem(set_id, "the audio for this item is missing")
        return

    last_write = {"at": 0.0}

    def progress(frac: float, stage: str) -> None:
        now = time.time()
        if now - last_write["at"] < 1.0 and frac < 1.0:
            return
        last_write["at"] = now
        execute("UPDATE stem_sets SET progress = ?, stage = ? WHERE id = ?", (round(frac, 3), stage, set_id))

    wanted = [s for s in (job["wanted"] or "").split(",") if s]
    dest = Path(job["folder"]) if job.get("folder") else (config.STEMS_DIR / set_id)
    target_type = "take" if job.get("take_id") else "source"
    target_id = job.get("take_id") or job.get("source_id") or set_id
    log.info("Starting stem separation for %s %s (model=%s, wanted=%s)", target_type, target_id, job["model"], job["wanted"])
    if HARMONY_STEMS in wanted:
        wanted.remove(HARMONY_STEMS)
        await _stems_with_harmony(job, Path(input_path), dest, wanted, progress)
    else:
        await separate_stems(Path(input_path), dest, job["model"], wanted, job["fmt"], progress, work_root=config.WORK_DIR)

    elapsed = time.time() - started
    changed = execute(
        """UPDATE stem_sets SET status = 'done', stage = NULL, progress = 1,
                  finished_at = ?, elapsed = ?, error = NULL WHERE id = ?""",
        (time.time(), elapsed, set_id),
    )
    if not changed:
        remove_tree(dest)   # deleted while it ran
        return
    bump_average("stems", elapsed)
    log.info("Stem separation %s for %s %s finished in %.1fs -> %s", set_id, target_type, target_id, elapsed, dest)


# Asked for beside a separator's stems: a harmony take's voices, each a stem of its own (#90).
HARMONY_STEMS = "harmonies"
# demucs writes its stems at the rate its models work at; a harmony stem is written at the same, to line up with them.
STEM_RATE = 44100
STEM_CODECS = {"wav": ["-c:a", "pcm_s16le"], "flac": ["-c:a", "flac", "-sample_fmt", "s16"],
               "mp3": ["-c:a", "libmp3lame", "-b:a", "320k"]}


def harmony_stems_ready(take: dict) -> bool:
    """Whether a take's audio holds a vocal harmony made here, with the take before it kept (its dry.flac, a file of
    its own: where the harmony could not be added, dry.flac is the take's own audio, linked)."""
    if not take.get("vocal_harmony") or not take.get("audio_path") or take.get("status", "done") != "done":
        return False
    audio = Path(take["audio_path"])
    dry = harmony_parts(audio) / "dry.flac"
    try:
        return dry.is_file() and not dry.samefile(rendered_path(audio))
    except OSError:
        return False


def harmony_stem_name(name: str) -> str:
    return "harmony-" + name.replace("_", "-")


async def _stems_with_harmony(job: dict, audio: Path, dest: Path, wanted: list[str], progress) -> None:
    """A harmony take's stems: the separator's, from the take before its harmony, so the vocal is the lead alone, and
    each harmony voice beside them.  Together they make the take.  A take whose harmony cannot be taken apart again
    (its take before harmony or its vocal gone) gets the separator's stems of the take as it plays, with a warning."""
    take = one("SELECT * FROM takes WHERE id = ?", (job.get("take_id") or "",)) or {}
    title = take.get("title") or job.get("take_id")
    work = Path(tempfile.mkdtemp(prefix="harmony-stems-", dir=_work_root()))

    def part(low: float, high: float):
        def step(frac: float, stage: str) -> None:
            progress(low + (high - low) * max(0.0, min(1.0, frac)), stage)
        return step
    try:
        voiced: list[tuple[str, Path]] = []
        before = None
        if harmony_stems_ready(take):
            try:
                request = json.loads(take.get("vocal_harmony") or "{}")
                request.setdefault("sections", {})
                if request.get("parts") or request.get("kinds"):
                    request, _ = vocalharmony.resolve(request, take.get("abc"))
                src = harmony_source(take, (request or {}).get("sung_by") or "take")
                if not src["fresh"]:
                    await separate_for_harmony(src, part(0.0, 0.15))
                info = read_flac_streaminfo(src["dry"])
                rate = info.sample_rate if info else 48000
                win = harmony_windows(take, src["vocal"], take.get("abc"), float(take.get("duration") or 0.0))
                voiced, before = await asyncio.to_thread(
                    vocalharmony.stems, src["dry"], src["vocal"], audio, take.get("abc"), request or {"sections": {}},
                    rate, work, part(0.15, 0.3), win)
            except (vocalharmony.HarmonyError, OSError, ValueError) as exc:
                log.warning("Stems for '%s': its harmony could not be taken apart, so the stems are of the take as it "
                            "plays: %s", title, exc)
                voiced, before = [], None
        else:
            log.warning("Stems for '%s': harmonies were asked for, but it has no harmony made here to take apart",
                        title)
        if wanted:
            await separate_stems(before or audio, dest, job["model"], wanted, job["fmt"], part(0.3, 0.95),
                                 work_root=config.WORK_DIR)
        dest.mkdir(parents=True, exist_ok=True)
        for number, (name, path) in enumerate(voiced):
            progress(0.95 + 0.05 * number / len(voiced), "Singing the harmony")
            target = dest / f"{harmony_stem_name(name)}.{job['fmt']}"
            done = await asyncio.to_thread(
                subprocess.run, ["ffmpeg", "-v", "error", "-y", "-i", str(path), "-ar", str(STEM_RATE),
                                 *STEM_CODECS.get(job["fmt"], STEM_CODECS["wav"]), str(target)],
                capture_output=True, timeout=600)
            if done.returncode != 0:
                raise RuntimeError("could not write " + target.name + ": "
                                   + done.stderr.decode("utf-8", "replace")[-300:])
        if voiced:
            log.info("Stems for '%s': the lead separated from the take before its harmony, and %d harmony stems (%s)",
                     title, len(voiced), ", ".join(name for name, _ in voiced))
    finally:
        shutil.rmtree(work, ignore_errors=True)


def fail_cover_lyrics(source_id: str, message: str) -> None:
    row = one("SELECT title FROM sources WHERE id = ?", (source_id,))
    title_str = f" for '{row['title']}'" if row and row.get("title") else ""
    log.warning("cover lyrics extraction %s%s failed: %s", source_id, title_str, message)
    execute("UPDATE sources SET lyrics_state = 'failed', lyrics_error = ?, lyrics_stage = NULL WHERE id = ?",
            (message, source_id))


# An LLM that heard the whole song writes about as many words as Whisper, or more.  Well
# under that, it left something out.
# A reply with fewer words than this is not a song's lyrics, whatever it says.
MIN_HEARD_WORDS = 8


async def hear_all(vocal: Path, seconds: float = 0.0, on_progress=None, on_stage=None,
                   title: str = "", should_stop=None, on_download=None,
                   source_path: Path | None = None, artist: str | None = None, words: list | None = None,
                   vocal_onsets: list[float] | None = None) -> dict:
    """What was heard in a separated vocal, by each method that ran, and which one is in use.

    Whisper always runs: it times the lines.  When Settings asks for the external LLM to
    listen, and an external LLM is the provider, the vocal is sent to it too.  A reply that
    looks like lyrics always wins over Whisper's: Whisper can miss a vocal buried in a mix, where
    the model that was asked for the words has no such trouble.  A reply that does not look like
    lyrics (a refusal, a notice, cut-off lines, almost nothing) or no reply at all comes back to
    Whisper's lines, with the reason in the method, so the lyrics always arrive and it is always
    clear who heard them.  Both versions come back, for whoever wants the other.

    The result: `lines` and `method` (what was chosen), `whisper` (Whisper's own lines),
    `llm` (the model's lines, timed, or None) and `model`.

    The method is decided, and logged, before anything runs.  Whisper's own log
    lines appear in both methods, so without this a reader of the log cannot tell
    whether the external LLM is in use until the job has finished.
    """
    name = title or vocal.name
    wanted = get_setting("lyrics.transcriber", "whisper") == "llm"
    external = llm.is_external_enabled()
    model = llm.get_config().get("model") or "the external LLM"
    if wanted and external:
        log.info("Lyrics for '%s': the external LLM (%s) will hear the words; Whisper runs first "
                 "to time the lines", name, model)
    elif wanted:
        log.info("Lyrics for '%s': Whisper. The setting asks for the external LLM, but the "
                 "provider is not External LLM", name)
    else:
        log.info("Lyrics for '%s': Whisper, as set in Settings", name)

    lines = await hear_lines(vocal, on_progress, seconds, should_stop, on_download, words)
    if get_setting("lyrics.lrclib", "on") == "on" and (source_path is not None or artist is not None):
        meta = (await asyncio.to_thread(identities.file_metadata, source_path, title)
                if source_path is not None else {"artist": artist, "title": title, "duration": seconds or None})
        lookup_title = meta.get("title") or title
        lookup_artist = meta.get("artist") or artist
        lookup_dur = meta.get("duration") or seconds or None
        if lookup_title:
            log.info("Lyrics for '%s': querying LRCLIB (artist=%s, title=%s, duration=%s)",
                     name, lookup_artist or "any", lookup_title,
                     f"{lookup_dur:.0f}s" if lookup_dur else "unknown")
            found_lrc = await asyncio.to_thread(identities.fetch_lrclib, lookup_artist, lookup_title, lookup_dur)
            if found_lrc and len(found_lrc.get("lyrics") or "") >= 40:
                whisper_text = " ".join(l["text"] for l in lines)
                score = identities.lyrics_match_transcript(found_lrc["lyrics"], whisper_text) if lines else 1.0
                if score >= 0.35:
                    if found_lrc.get("lines"):
                        lrc_timed = found_lrc["lines"]
                        lrc_method = "LRCLIB (synced studio lyrics), verified against Whisper"
                    else:
                        raw_lines = [
                            l.strip() for l in found_lrc["lyrics"].splitlines()
                            if l.strip() and not l.strip().startswith("[")
                        ]
                        unheard: list[str] | None = [] if found_lrc.get("other_length") else None
                        lrc_timed = identities.time_lines(
                            lines, raw_lines, unheard=unheard, words=words,
                            duration=seconds, vocal_onsets=vocal_onsets)
                        if unheard:
                            log.warning("Lyrics for '%s': left out %d studio lyric line(s) this recording does not "
                                        "have (neither heard nor backed by time or singing): %s", name,
                                        len(unheard), " / ".join(unheard))
                        if lrc_timed is None:
                            start, end = (lines[0]["start"], lines[-1]["end"]) if lines else (0.0, seconds)
                            lrc_timed = identities.spread_lines(raw_lines, start, end if end > start else seconds)
                        if found_lrc.get("other_length"):
                            note = (f", {len(unheard)} unheard line{'s' if len(unheard) != 1 else ''} left out"
                                    if unheard else "")
                            lrc_method = f"LRCLIB (another length's studio lyrics{note}), timed by Whisper"
                        else:
                            lrc_method = "LRCLIB, timed by Whisper"
                    if vocal_onsets and (words or lines):
                        lrc_timed, added = identities.fill_omitted_lines(
                            lrc_timed, lines, words=words, vocal_onsets=vocal_onsets)
                        if added:
                            log.info("Lyrics for '%s': added %d sung line(s) from Whisper that LRCLIB left out: %s",
                                     name, len(added), " / ".join(added))
                    log.info("Lyrics for '%s': LRCLIB matched transcript %.0f%% (%d lines)",
                             name, score * 100, len(lrc_timed))
                    return {
                        "lines": lrc_timed,
                        "method": lrc_method,
                        "whisper": lines,
                        "llm": lrc_timed,
                        "model": "LRCLIB",
                        "lrclib": found_lrc["lyrics"],
                        "lrclib_artist": (found_lrc.get("artist") or lookup_artist or "").strip(),
                        "lrclib_title": (found_lrc.get("title") or lookup_title or "").strip(),
                    }
                log.info("Lyrics for '%s': LRCLIB hit '%s - %s' matched transcript only %.0f%% -> rejected",
                         name, found_lrc.get("artist") or "?", found_lrc.get("title") or lookup_title, score * 100)
            else:
                log.info("Lyrics for '%s': no match on LRCLIB, keeping Whisper's lines", name)

    only_whisper = {"lines": lines, "method": "Whisper", "whisper": lines, "llm": None, "model": model}
    if not (wanted and external):
        return only_whisper
    if on_stage:
        on_stage(f"Listening with {model}")
    log.info("Lyrics for '%s': Whisper timed %d lines; sending the vocal to %s", name, len(lines), model)
    try:
        heard = await llm.hear_lyrics(vocal)
    except Exception as exc:  # noqa: BLE001
        llm.record_alert_from_exception(exc)
        log.warning("Lyrics for '%s': %s could not hear the vocal, keeping Whisper's lines: %s",
                    name, model, exc)
        return {**only_whisper, "method": f"Whisper ({model} could not take the audio: {str(exc)[:160]})"}
    heard_words = sum(len(line.split()) for line in heard)
    reason = llm.held_back(heard)
    if reason is None and (heard_words < MIN_HEARD_WORDS or len(heard) < 2):
        reason = f"returned only {heard_words} word{'s' if heard_words != 1 else ''}"
    if reason:
        log.warning("Lyrics for '%s': %s %s, keeping Whisper's lines", name, model, reason)
        return {**only_whisper, "method": f"Whisper ({model} {reason})"}
    whisper_words = sum(len(line["text"].split()) for line in lines)
    timed = identities.time_lines(lines, heard, words=words, duration=seconds)
    method = f"{model}, timed by Whisper"
    if timed is None:
        # Its words are not Whisper's, so there is nothing to match the times to: spread them
        # over the stretch Whisper heard singing (or the whole song, if it heard none).
        start, end = (lines[0]["start"], lines[-1]["end"]) if lines else (0.0, seconds)
        timed = identities.spread_lines(heard, start, end if end > start else seconds)
        method = f"{model}, spread over the song (its words differ from Whisper's)"
        log.info("Lyrics for '%s': %s's %d words agree little with Whisper's %d, so its lines are spread "
                 "over the song and kept", name, model, heard_words, whisper_words)
    log.info("Lyrics for '%s': %s heard %d lines, where Whisper heard %d", name, model, len(timed), len(lines))
    return {"lines": timed, "method": method, "whisper": lines, "llm": timed, "model": model}


async def hear(vocal: Path, seconds: float = 0.0, on_progress=None, on_stage=None,
               title: str = "", should_stop=None, source_path: Path | None = None,
               artist: str | None = None, words: list | None = None,
               vocal_onsets: list[float] | None = None,
               match: dict | None = None) -> tuple[list[dict], str]:
    """The lines chosen by `hear_all`, and which method heard them (and in `words`, Whisper's words with their times)."""
    found = await hear_all(vocal, seconds, on_progress, on_stage, title, should_stop,
                           source_path=source_path, artist=artist, words=words, vocal_onsets=vocal_onsets)
    if match is not None and found.get("model") == "LRCLIB":
        match.clear()
        match.update({
            "source": "LRCLIB",
            "artist": found.get("lrclib_artist") or "",
            "title": found.get("lrclib_title") or "",
        })
    return found["lines"], found["method"]


async def run_cover_lyrics(source_id: str) -> None:
    """Hear the words in a recording: separate its vocal, transcribe it, and lay
    the lines under the sections of the score already transcribed from it."""
    source = one("SELECT * FROM sources WHERE id = ?", (source_id,))
    if not source or source["lyrics_state"] != "queued":
        return
    path = Path(source["stored_path"])
    if not path.exists():
        fail_cover_lyrics(source_id, "the recording is missing")
        return

    started = time.time()
    source_title = source.get("title") or source_id
    log.info("Starting lyrics extraction for source '%s' (%s)", source_title, source_id)
    last = {"at": 0.0}

    def progress(frac: float, stage: str) -> None:
        now = time.time()
        if now - last["at"] < 1.0 and frac < 1.0:
            return
        last["at"] = now
        execute("UPDATE sources SET lyrics_progress = ?, lyrics_stage = ? WHERE id = ?",
                (round(frac, 3), stage, source_id))

    execute("UPDATE sources SET lyrics_state = 'running', lyrics_error = NULL,"
            " lyrics_stage = 'Starting', lyrics_progress = 0 WHERE id = ?", (source_id,))

    work = config.WORK_DIR / f"lyrics-{source_id}"
    vocal = vocal_path(path)
    if vocal.exists():
        # Separated on an earlier run: the same recording and model give the same
        # vocal, and separating is most of the job's time.
        log.info("Lyrics for '%s': reusing the vocal separated earlier", source_title)
        progress(0.60, "Using the vocal separated earlier")
    else:
        # Separation is most of the wait, so it owns most of the bar.
        await separate_stems(path, work, "htdemucs", ["vocals"], "flac",
                             lambda frac, stage: progress(0.02 + 0.58 * frac, "Separating the vocal"),
                             work_root=config.WORK_DIR)
        separated = next(iter(work.glob("vocals.*")), None)
        if not separated:
            fail_cover_lyrics(source_id, "the vocal could not be separated")
            return
        # Moved in only once it is whole, so a run stopped halfway never leaves a
        # partial file to be reused as if it were the vocal.
        os.replace(separated, vocal)

    try:
        seconds = await asyncio.to_thread(instrumental.duration_of, vocal)
        source_abc = source["abc"] or ""
        beats_data = None
        try:
            beats_data = await asyncio.to_thread(clicktrack.detect_beats, path)
        except Exception as exc:  # noqa: BLE001
            log.warning("Lyrics for '%s': the beats could not be found: %s", source_title, exc)
        onsets = identities.vocal_onsets(source_abc, beats=beats_data) if source_abc else None
        progress(0.62, "Listening for words")
        words: list = []
        lrc_match: dict = {}
        lines, method = await hear(
            vocal, seconds,
            lambda frac: progress(0.62 + 0.30 * frac, "Listening for words"),
            lambda stage: progress(0.93, stage), title=source_title, source_path=path,
            words=words, vocal_onsets=onsets or None, match=lrc_match)
        if not lines:
            fail_cover_lyrics(source_id, "no words were heard in this recording")
            return
        if words:
            # Kept for a cover's score: each word goes on the note the recording sings it on
            # (aligner.place_heard_words), with the recording's beats.
            try:
                await asyncio.to_thread(library.save_heard_words, path, words)
            except Exception as exc:  # noqa: BLE001
                log.warning("Lyrics for '%s': the words' times could not be kept: %s", source_title, exc)
        progress(0.97, "Laying the words out")
        sections = identities.score_sections(source_abc)
        lines, spoken = identities.mark_spoken(lines, source_abc, beats=beats_data)
        if spoken:
            log.warning("Lyrics for '%s': %d heard line(s) with no singing in the score under them were put in "
                        "brackets as spoken, so they are not matched to the notes", source_title, spoken)
        text = await asyncio.to_thread(identities.tag_lyrics, lines, sections, seconds,
                                       beats=beats_data, abc=source_abc)
        match_json = (
            json.dumps(
                {
                    "source": lrc_match["source"],
                    "artist": lrc_match.get("artist") or "",
                    "title": lrc_match.get("title") or "",
                },
                ensure_ascii=False,
            )
            if lrc_match.get("source") == "LRCLIB" and (lrc_match.get("artist") or lrc_match.get("title"))
            else None
        )
        execute("UPDATE sources SET lyrics = ?, lyrics_state = 'done', lyrics_stage = NULL,"
                " lyrics_progress = 1, lyrics_method = ?, lyrics_match = ? WHERE id = ?",
                (text, method, match_json, source_id))
        log.info("Lyrics extraction finished for source '%s' in %.1fs (%d lines, heard by %s)",
                 source_title, time.time() - started, len(lines), method)
    finally:
        shutil.rmtree(work, ignore_errors=True)


async def stems_worker() -> None:
    while True:
        job = await STEM_QUEUE.get()
        kind = job.get("kind")
        table, fail, run = {"lyrics": ("sources", fail_cover_lyrics, run_cover_lyrics),
                            "harmony": ("takes", fail_harmony, run_harmony_job),
                            "harmony-prep": ("takes", fail_harmony_prep, run_harmony_prep)}.get(kind, ("stem_sets", fail_stem, run_stems_job))
        row = one(f"SELECT title FROM {table} WHERE id = ?", (job["id"],))
        task = asyncio.create_task(run(job["id"]))
        CURRENT_STEMS.clear()
        CURRENT_STEMS.update({"id": job["id"], "kind": kind or "stems", "started": time.time(), "task": task,
                              "title": row["title"] if row else ""})
        try:
            try:
                await asyncio.wait({task})
            except asyncio.CancelledError:
                # The app is shutting down: stop demucs with it.
                task.cancel()
                with contextlib.suppress(BaseException):
                    await task
                raise
            if task.cancelled():
                fail(job["id"], "cancelled")
            elif task.exception():
                log.error("a CPU job crashed", exc_info=task.exception())
                fail(job["id"], str(task.exception())[:400])
        finally:
            CURRENT_STEMS.clear()
            STEM_QUEUE.task_done()


# ---------------------------------------------------------------------- vocal harmony
# A harmony take's progress while it is made (its card reads it as a render's), by take id.
HARMONY_LIVE: dict[str, dict] = {}
# Beside a take's audio: the take as it was before harmony (dry.flac), its separated vocal (vocal.flac) and what the
# vocal was separated from (source.json), so another harmony from the same take need not separate it again.
HARMONY_PARTS = "harmony"
# The separator a harmony's vocal comes from where there is no cleaner one: the fine-tuned demucs, four passes.  It
# takes longer than the single pass, a small wait beside a render; what it leaves of the instruments in the vocal is
# retuned with it and heard as grit in the harmony, more of it the louder the harmony is.
HARMONY_STEM_MODEL = "htdemucs_ft_2s"
# Where a harmony's vocal came from, in its stamp: the recorded voice's own, as it was mixed into the take, needs no
# separating at all.
FROM_VOICE = "voice"


def harmony_parts(audio: Path) -> Path:
    return audio.parent / HARMONY_PARTS


# What a take's harmony folder may hold: the take before harmony (dry.flac, when harmony was added to it as it was
# rendered, or for a harmony take), the render before it was sung again in a recorded voice (yue2.flac), and the
# vocal separated from each, with what it was separated from (vocal*.flac, source*.json).
HARMONY_FILES = ("dry.flac", "yue2.flac", "vocal.flac", "source.json", "vocal-yue2.flac", "source-yue2.json")


def harmony_source(take: dict, sung_by: str = "take") -> dict:
    """What a harmony made from `take` starts from: the take before any harmony (`dry`: its kept dry.flac, so voices
    never stack on voices, or else the take's rendered audio), the vocal to retune (separated from the take as it is
    sung, or for "yue2" from the render before a recorded voice sang it), and whether that vocal is still current
    (`fresh`)."""
    have = Path(take["audio_path"]) if take.get("audio_path") else None
    if not have or not have.exists():
        raise vocalharmony.HarmonyError("the take this harmony was made from has no audio any more")
    parts = harmony_parts(have)
    dry = parts / "dry.flac" if (parts / "dry.flac").is_file() else rendered_path(have)
    if sung_by == "yue2":
        start = parts / "yue2.flac"
        if not start.is_file():
            raise vocalharmony.HarmonyError("this take's render before its recorded voice was not kept, so YuE2's own "
                                            "voice cannot sing the harmony")
        vocal, stamp = parts / "vocal-yue2.flac", parts / "source-yue2.json"
    else:
        start, vocal, stamp = dry, parts / "vocal.flac", parts / "source.json"
    key = {"size": start.stat().st_size, "mtime": int(start.stat().st_mtime)}
    try:
        was = json.loads(stamp.read_text(encoding="utf-8")) if vocal.is_file() else {}
    except (OSError, ValueError):
        was = {}
    same = bool(was) and {k: was.get(k) for k in key} == key
    # The recorded voice's own vocal, kept beside the take (VOICE_KEEP_PARTS): taken up in place of a separated one.
    sung = voice_parts_folder(have) / "vocal.flac"
    if sung_by != "yue2" and sung.is_file() and not (same and was.get("from") == FROM_VOICE):
        with contextlib.suppress(OSError):
            keep_voice_vocal(sung, parts, key)
            same, was = True, {"from": FROM_VOICE}
    # A vocal separated by an earlier, rougher separator is separated again.
    fresh = same and was.get("from") in (FROM_VOICE, HARMONY_STEM_MODEL)
    return {"parts": parts, "dry": dry, "start": start, "vocal": vocal, "stamp": stamp, "key": key, "fresh": fresh}


def keep_voice_vocal(sung: Path, parts: Path, key: dict, move: bool = False) -> None:
    """The vocal a recorded voice sang, as it was mixed into the take, kept as the vocal its harmonies are made from:
    the lead itself, with nothing of the instruments, where a separated one carries some."""
    parts.mkdir(parents=True, exist_ok=True)
    fresh = parts / "vocal.tmp.flac"
    fresh.unlink(missing_ok=True)
    if move:
        shutil.move(str(sung), str(fresh))
    else:
        _link_or_copy(sung, fresh)
    # Replaced, never written through: the vocal before may be linked into harmony takes made from it.
    os.replace(fresh, parts / "vocal.flac")
    stamp = parts / "source.tmp"
    stamp.write_text(json.dumps({**key, "from": FROM_VOICE}), encoding="utf-8")
    os.replace(stamp, parts / "source.json")


async def separate_for_harmony(src: dict, progress) -> None:
    """The vocal of src["start"], separated and kept in the take's harmony folder (vocalharmony's starting point)."""
    work = Path(tempfile.mkdtemp(prefix="harmony-", dir=_work_root()))
    try:
        done = await separate_stems(src["start"], work / "stems", HARMONY_STEM_MODEL, ["vocals"], "flac",
                                    progress, work_root=_work_root())
        separated = Path(done["stems"]["vocals"])
        src["parts"].mkdir(parents=True, exist_ok=True)
        # Replaced, never written through: these files are linked into the harmony takes made before.
        shutil.move(str(separated), str(src["vocal"]))
        fresh_stamp = src["stamp"].with_suffix(".tmp")
        fresh_stamp.write_text(json.dumps({**src["key"], "from": HARMONY_STEM_MODEL}), encoding="utf-8")
        os.replace(fresh_stamp, src["stamp"])
        src["fresh"] = True
    finally:
        shutil.rmtree(work, ignore_errors=True)


# An audition waiting on its take's vocal to be separated, by "<take id>|<sung_by>": progress, or the error it failed with.
HARMONY_PREP: dict[str, dict] = {}


def fail_harmony_prep(key: str, message: str) -> None:
    log.warning("Separating the vocal of %s for an audition failed: %s", key.split("|")[0], message)
    HARMONY_PREP[key] = {"error": message}


async def run_harmony_prep(key: str) -> None:
    """The vocal of a take separated ahead of any harmony, so its sections can be auditioned."""
    take_id, _, sung_by = key.partition("|")
    entry = HARMONY_PREP.setdefault(key, {})
    entry.update(label="Separating the vocal", progress=0.0)
    take = one("SELECT * FROM takes WHERE id = ?", (take_id,))
    try:
        if not take:
            raise vocalharmony.HarmonyError("no such take")
        src = harmony_source(take, sung_by or "take")
        if not src["fresh"]:
            def step(frac: float, label: str) -> None:
                entry.update(progress=round(max(0.0, min(1.0, frac)), 3), label=label)
            await separate_for_harmony(src, step)
            log.info("Separated the vocal of '%s' (%s) for vocal harmony", take.get("title") or take_id, take_id)
        HARMONY_PREP.pop(key, None)
    except vocalharmony.HarmonyError as exc:
        fail_harmony_prep(key, str(exc))


# Whisper hearing a take's vocal for harmony on chosen words (#91), by take id: running, or the error it failed with.
HARMONY_HEARING: dict[str, dict] = {}


def _words_file(vocal: Path) -> Path:
    return vocal.with_name(f"{vocal.stem}.words.json")


def words_heard(vocal: Path) -> dict | None:
    """What was heard in a separated vocal (run_hear_words), kept beside it: {"segments": Whisper's, with each word's
    times, "phrases": [[start, end], ...] where it sings}; None until both are there for this vocal."""
    try:
        saved = json.loads(_words_file(vocal).read_text(encoding="utf-8"))
        info = vocal.stat()
    except (OSError, ValueError):
        return None
    if saved.get("stamp") != [info.st_size, info.st_mtime_ns] or "phrases" not in saved:
        return None
    return saved


def harmony_windows(take: dict, vocal: Path, abc: str | None, duration: float) -> list[tuple[int, float, float]] | None:
    """Section windows snapped onto where the lyrics' sections are actually sung (using the cached
    Whisper word times beside `vocal`), or None when words have not been heard yet."""
    if not take.get("lyrics"):
        return None
    heard = words_heard(vocal)
    if not heard:
        return None
    windows = vocalharmony.section_windows(abc, float(duration or take.get("duration") or 0.0))
    return harmonywords.snapped_windows(take.get("lyrics"), heard.get("segments") or [], windows, heard.get("phrases"))


async def run_hear_words(take_id: str, vocal: Path, rate: int) -> None:
    """A take's vocal heard word by word, and where it sings (its pitch followed at `rate`, the take's), kept beside it
    (words_heard), for the harmony panel's words.  Kept only with each word's own times: an engine that gives lines
    alone is asked again next time."""
    entry = HARMONY_HEARING.setdefault(take_id, {})
    try:
        info = vocal.stat()
        try:
            had = json.loads(_words_file(vocal).read_text(encoding="utf-8"))
        except (OSError, ValueError):
            had = {}
        segments = had.get("segments") if had.get("stamp") == [info.st_size, info.st_mtime_ns] else None
        if segments is None:
            started = time.time()
            segments = await hear_words(vocal)
            log.info("Heard the words of %s for vocal harmony in %.1fs", take_id, time.time() - started)
        sung = await asyncio.to_thread(vocalharmony.sung_phrases, vocal, rate)
        saved = {"stamp": [info.st_size, info.st_mtime_ns], "segments": segments, "phrases": sung}
        if any(seg.get("words") for seg in segments):
            file = _words_file(vocal)
            tmp = file.with_name(file.name + ".tmp")
            tmp.write_text(json.dumps(saved), encoding="utf-8")
            os.replace(tmp, file)
            HARMONY_HEARING.pop(take_id, None)
        else:
            log.warning("The engine gave the words of %s without their own times; they are spread over its lines "
                        "until it is rebuilt", take_id)
            entry.update(saved=saved, done=True)
    except Exception as exc:  # noqa: BLE001
        log.warning("Hearing the words of %s for vocal harmony failed: %s", take_id, exc)
        entry["error"] = f"the words could not be heard: {exc}"


def fail_harmony(take_id: str, message: str) -> None:
    row = one("SELECT title FROM takes WHERE id = ?", (take_id,))
    log.warning("vocal harmony %s%s failed: %s", take_id, f" for '{row['title']}'" if row else "", message)
    execute("UPDATE takes SET status = 'failed', error = ?, stage = 'harmony' WHERE id = ?", (message, take_id))


def _link_or_copy(src: Path, dest: Path) -> None:
    """A second name for a file in the library (the same filesystem), or a copy where links are refused."""
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.unlink(missing_ok=True)
    try:
        os.link(src, dest)
    except OSError:
        shutil.copy2(src, dest)


async def run_harmony_job(take_id: str) -> None:
    """A harmony take: the take it was made from, with harmony voices made from that take's own vocal
    (vocalharmony.make).  The vocal is separated once per take and kept beside it."""
    take = one("SELECT * FROM takes WHERE id = ?", (take_id,))
    if not take or take["status"] != "queued":
        return
    source = one("SELECT * FROM takes WHERE id = ?", (take.get("vocal_harmony_from") or "",))
    have = Path(source["audio_path"]) if source and source.get("audio_path") else None
    if not have or not have.exists():
        fail_harmony(take_id, "the take this harmony was made from has no audio any more")
        return
    started = time.time()
    execute("UPDATE takes SET status = 'running', stage = 'harmony', error = NULL WHERE id = ?", (take_id,))
    live = HARMONY_LIVE[take_id] = {"label": "Separating the vocal", "progress": 0.0}

    def report(low: float, high: float):
        def step(frac: float, label: str) -> None:
            live.update(progress=round(low + (high - low) * max(0.0, min(1.0, frac)), 3), label=label)
        return step

    try:
        request = json.loads(take.get("vocal_harmony") or "{}")
        src = harmony_source(source, request.get("sung_by") or "take")
        fresh = src["fresh"]
        if not fresh:
            await separate_for_harmony(src, report(0.0, 0.6))
        dry, vocal, stamp = src["dry"], src["vocal"], src["stamp"]
        live.update(progress=0.6, label="Singing the harmony")
        if ref_gone(take_id):
            return
        dest = take_audio_path(take_id, take.get("title") or take_id)
        dest.parent.mkdir(parents=True, exist_ok=True)
        parts = harmony_parts(dest)
        # The take before harmony, and whatever else was kept beside the source (the other singer's render and
        # vocal), so a harmony made from this one finds them as it would on the source.
        _link_or_copy(dry, parts / "dry.flac")
        for name in HARMONY_FILES[1:]:
            if (src["parts"] / name).is_file():
                _link_or_copy(src["parts"] / name, parts / name)
        src_vp = voice_parts_folder(have)
        if (src_vp / "vocal.flac").is_file() and (src_vp / "backing.flac").is_file():
            dst_vp = voice_parts_folder(dest)
            _link_or_copy(src_vp / "vocal.flac", dst_vp / "vocal.flac")
            _link_or_copy(src_vp / "backing.flac", dst_vp / "backing.flac")
        info = read_flac_streaminfo(dry)
        rate, bits = (info.sample_rate, info.bits_per_sample) if info else (48000, 16)
        # The vocal read from where it was separated, so the pitch kept beside it (by an audition, say) is found.
        win = harmony_windows(take, vocal, take.get("abc"), float(source.get("duration") or take.get("duration") or 0.0))
        stats = await asyncio.to_thread(vocalharmony.make, parts / "dry.flac", vocal, dest,
                                        take.get("abc"), request, rate, bits, report(0.6, 0.97), win)
        if ref_gone(take_id):
            remove_tree(dest.parent)
            return
        # What was learnt from those vocals too (their words as heard, their pitch, which making this one may have
        # just followed): the same audio, so the harmony panel on the new take does not hear or follow it again.
        # Each checks its vocal's size and date, which a link keeps.
        for kept in [*src["parts"].glob("*.words.json"), *src["parts"].glob("*.pitch-*.npz")]:
            _link_or_copy(kept, parts / kept.name)
        level = await asyncio.to_thread(loudness, dest)
        normalised, normalised_to, playing = 0, None, dest
        if take.get("normalise"):
            try:
                target = float(take["target_lufs"]) if take.get("target_lufs") is not None else normal_target()
                playing = await asyncio.to_thread(normalise, dest, target)
                normalised, normalised_to = 1, target
            except Exception as exc:  # noqa: BLE001
                log.warning("Could not normalise '%s'; it keeps its level: %s", take.get("title") or take_id, exc)
        duration = await asyncio.to_thread(audio_duration, dest)
        elapsed = time.time() - started
        # Where the line could not be followed and the harmony was left out, the card says so.
        where = vocalharmony.lost_where(stats["lost"])
        lost = [dict(note=f"The sung pitch could not be followed at {where}, so the harmony was left out there.")] if where else []
        execute("UPDATE takes SET status = 'done', stage = NULL, audio_path = ?, duration = ?, finished_at = ?, elapsed = ?, "
                "error = NULL, loudness = ?, normalised = ?, normalised_to = ?, vocal_harmony_note = ?, note_dismissed = 0 "
                "WHERE id = ?",
                (str(playing), duration, time.time(), elapsed, level, normalised, normalised_to,
                 "\n".join(n["note"] for n in lost) or None, take_id))
        fresh_take = one("SELECT * FROM takes WHERE id = ?", (take_id,))
        if fresh_take:
            await asyncio.to_thread(write_take_note, fresh_take, dest)
        await asyncio.to_thread(ensure_peaks, playing)
        # It came with its take's picture; where that take had none, it gets one as any new take does.
        art_for_new_take(take_id)
        log.info("Vocal harmony for '%s' (%s from %s) made in %.1fs: %s on %d phrases, key from the %s%s%s",
                 take.get("title") or take_id, take_id, source["id"], elapsed, ", ".join(stats["voices"]),
                 stats["phrases"], stats["key"], "" if fresh else ", vocal separated", vocalharmony.lost_words(stats))
    except vocalharmony.HarmonyError as exc:
        fail_harmony(take_id, str(exc))
    finally:
        HARMONY_LIVE.pop(take_id, None)
        CANCELLED.discard(take_id)


def _work_root() -> Path:
    config.WORK_DIR.mkdir(parents=True, exist_ok=True)
    return config.WORK_DIR


def ref_gone(take_id: str) -> bool:
    """Deleted or cancelled while it was being made."""
    row = one("SELECT status FROM takes WHERE id = ?", (take_id,))
    return not row or row["status"] != "running"


def cancel_stems(item: dict) -> None:
    if item["status"] == "queued":
        execute("UPDATE stem_sets SET status = 'failed', error = 'cancelled' WHERE id = ? AND status = 'queued'", (item["id"],))
    elif item["status"] == "running" and CURRENT_STEMS.get("id") == item["id"]:
        CURRENT_STEMS["task"].cancel()

# ---------------------------------------------------------------------- vocal personas


VOICE_POLL_SECONDS = 5.0
VOICE_CONVERT_TIMEOUT = 900
VOICE_TRAIN_STALL_TIMEOUT = 60 * 60
VOICE_TRAIN_TIMEOUT = 48 * 3600


async def voice_service() -> dict:
    """What the voice service says about itself: {"ok": bool, "models": {...}}, or not running."""
    if not config.VOICE_URL:
        return {"ok": False, "running": False, "models": {}, "configured": False}   # none here: the page stops asking
    try:
        async with httpx.AsyncClient(timeout=3.0) as client:
            got = (await client.get(config.VOICE_URL + "/health")).json()
        return {"running": True, **got}
    except Exception:  # noqa: BLE001 - not running is an answer, not an error
        return {"ok": False, "running": False, "models": {}}


def voice_sources(record: dict) -> list[dict]:
    """What a voice trains on, each with whether the service separates it first: a corpus's included songs (their full
    mixes, unless the voice says they are vocals only), or the voice's recordings, each saying for itself.  A library
    recording since deleted is left out."""
    if record.get("origin_identity"):
        songs = rows("SELECT * FROM identity_songs WHERE identity_id = ? AND include = 1 ORDER BY position, title",
                     (record["origin_identity"],))
        found = []
        for song in songs:
            path = _corpus_original(record["origin_identity"], song)
            if path:
                found.append({"path": str(path), "separate": not record.get("vocals_only")})
            if len(found) >= persona.CORPUS_SONGS:
                break
        return found
    if not record.get("id"):
        return []
    return [{"path": item["file"], "separate": not item["vocals_only"]}
            for item in persona.recordings(record["id"]) if item["file"]]


def _corpus_original(identity_id: str, song: dict) -> Path | None:
    folder = identities.song_dir(identity_id, song)
    for path in sorted(folder.glob("original.*")) if folder.is_dir() else []:
        if path.suffix.lower() in identities.AUDIO_TYPES:
            return path
    return None


def voice_minutes() -> float:
    """Settings → Recorded voice: minutes of singing; 0 is all of it."""
    try:
        return max(0.0, float(get_setting("voice.minutes", None) or 10))
    except ValueError:
        return 10.0


VOICE_TRAIN_OPTS: dict[str, dict] = {}


def voice_passes() -> int:
    """Settings → Voice training: training passes."""
    try:
        return max(1, int(get_setting("voice.passes", None) or persona.TRAIN_EPOCHS))
    except ValueError:
        return persona.TRAIN_EPOCHS


def voice_trainer() -> str:
    """Settings -> Voice training: model architecture (hifigan or refinegan)."""
    return persona.clamp_trainer(get_setting("voice.trainer", None))


async def queue_voice_training(persona_id: str, trainer: str | None = None, download_ok: bool = False) -> None:
    VOICE_TRAIN_OPTS[persona_id] = {
        "trainer": persona.clamp_trainer(trainer or voice_trainer()),
        "download_ok": bool(download_ok),
    }
    persona.training(persona_id, 0.0)
    await QUEUE.put({"kind": "voice", "id": persona_id})


async def run_voice_train(persona_id: str) -> None:
    """Train a recorded voice on the voice service, holding the GPU line while it does: the engine is freed first."""
    record = persona.one(persona_id)
    if not record or record["state"] != "training":
        VOICE_TRAIN_OPTS.pop(persona_id, None)
        return   # deleted while it waited
    opts = VOICE_TRAIN_OPTS.pop(persona_id, None) or {}
    trainer = persona.clamp_trainer(opts.get("trainer") or voice_trainer())
    download_ok = bool(opts.get("download_ok", False))
    sources = voice_sources(record)
    if not sources:
        persona.failed(persona_id, "there is nothing to train this voice on")
        return
    if not (await voice_service()).get("ok"):
        persona.failed(persona_id, "the voice service is not running, or is missing its models")
        return
    started = time.time()
    CURRENT.clear()
    CURRENT.update({"kind": "voice", "id": persona_id, "prompt_id": None, "started": started,
                    "label": "Training a voice"})
    origin = f"the corpus {record['origin_identity']}" if record.get("origin_identity") else "its recordings"
    minutes = voice_minutes()
    log.info("Training the recorded voice '%s' (%s, %s) on %s of singing from %d recording(s) from %s, %d passes%s",
             record["name"], persona_id, trainer, f"{minutes:g} minutes" if minutes else "all", len(sources), origin,
             voice_passes(), ", vocals only (not separated)" if record.get("vocals_only") else "")
    said = {"stage": None, "quarter": 0}
    try:
        with contextlib.suppress(Exception):
            await ENGINE.free()
        async with httpx.AsyncClient(timeout=30.0) as client:
            res = await client.post(config.VOICE_URL + "/train", json={
                "id": persona_id, "sources": sources, "epochs": voice_passes(),
                "minutes": voice_minutes(), "trainer": trainer, "download_ok": download_ok})
            if res.status_code != 200:
                detail = ""
                with contextlib.suppress(Exception):
                    detail = res.json().get("error") or ""
                raise RuntimeError(detail or f"voice service answered {res.status_code}")
            job = res.json()["job"]
            last_activity = started
            last_marker = None
            while True:
                now = time.time()
                if now - last_activity >= VOICE_TRAIN_STALL_TIMEOUT or now - started >= VOICE_TRAIN_TIMEOUT:
                    with contextlib.suppress(Exception):
                        await client.post(f"{config.VOICE_URL}/jobs/{job}/stop")
                    raise TimeoutError("training took too long")
                await asyncio.sleep(VOICE_POLL_SECONDS)
                stopped = persona_id in CANCELLED or CURRENT.get("id") != persona_id
                if stopped or not persona.one(persona_id):
                    # Stopped from the job card, or the voice deleted: the service ends the run and tidies it.
                    with contextlib.suppress(Exception):
                        await client.post(f"{config.VOICE_URL}/jobs/{job}/stop")
                    if persona.one(persona_id):
                        persona.failed(persona_id, "training was stopped")
                    log.info("Training the recorded voice '%s' was stopped", record["name"])
                    return
                state = (await client.get(f"{config.VOICE_URL}/jobs/{job}")).json()
                marker = (state.get("stage"), state.get("progress"), state.get("activity"))
                if marker != last_marker:
                    last_marker = marker
                    last_activity = time.time()
                CURRENT["progress"] = state.get("progress")
                _log_voice_step(record["name"], state, said)
                persona.training(persona_id, float(state.get("progress") or 0.0))
                if state.get("state") == "failed":
                    raise RuntimeError(state.get("error") or "training failed")
                if state.get("state") == "done":
                    break
        model = persona.model_file(persona_id)
        if not model.is_file():
            raise RuntimeError("training finished without a model")
        persona.ready(persona_id, str(model))
        log.info("Recorded voice '%s' trained on %d recording(s) in %.0f s", record["name"], len(sources),
                 time.time() - started)
        if get_setting("storage.voice_heard", "keep") == "delete":   # Settings → Storage: not kept to listen to
            for part in ("vocals", "excerpts"):
                shutil.rmtree(persona.folder(persona_id) / part, ignore_errors=True)
    except Exception as err:  # noqa: BLE001
        log.error("Training the recorded voice '%s' failed: %s", record["name"], err)
        persona.failed(persona_id, str(err))
    finally:
        CANCELLED.discard(persona_id)
        if CURRENT.get("id") == persona_id:
            CURRENT.clear()


VOICE_STAGES = {"downloading": "downloading trainer weights", "separating": "separating the vocals",
                "preparing": "preparing the recordings", "analysing": "reading pitch and features",
                "training": "training", "indexing": "building its index"}


def _log_voice_step(name: str, state: dict, said: dict) -> None:
    """A line in the log when a voice's training moves to a new step, and at each quarter of the training itself."""
    stage = state.get("stage")
    if stage and stage != said["stage"]:
        said["stage"] = stage
        clips = f" ({state['clips']} clips of singing)" if stage == "training" and state.get("clips") else ""
        if stage == "analysing" and state.get("singing_seconds") is not None:
            clips = (f" ({state['singing_seconds'] / 60:.1f} of {state.get('available_seconds', 0) / 60:.1f} "
                     "minutes of singing)")
        log.info("Recorded voice '%s': %s%s", name, VOICE_STAGES.get(stage, stage), clips)
    if stage == "training":
        # Training is 15% to 95% of the job's progress: report it as its own 0-100%.
        part = max(0.0, min(1.0, ((state.get("progress") or 0.0) - 0.15) / 0.8))
        quarter = int(part * 4)
        if 0 < quarter < 4 and quarter > said["quarter"]:
            said["quarter"] = quarter
            log.info("Recorded voice '%s': training %d%% done", name, quarter * 25)


def voice_parts_folder(audio: Path) -> Path:
    """Where a voiced take's two halves are kept when VOICE_KEEP_PARTS is set: beside its audio."""
    return audio.parent / "voice"


def _raw_mix_for(audio: Path) -> Path:
    return audio.with_name(audio.name.replace(".normalised.", ".")) if ".normalised." in audio.name else audio


def has_harmony_vocal_part_inputs(audio: Path) -> bool:
    """Whether a recorded-voice + vocal-harmony take can supply vocal-with-harmony + backing without re-separation."""
    vp = voice_parts_folder(audio)
    if (vp / "vocal-harmony.flac").is_file() and (vp / "backing.flac").is_file():
        return True
    dry = harmony_parts(audio) / "dry.flac"
    raw = _raw_mix_for(audio)
    return (
        (vp / "vocal.flac").is_file()
        and (vp / "backing.flac").is_file()
        and dry.is_file()
        and raw.is_file()
    )


def ensure_harmony_vocal_part(audio: Path) -> Path | None:
    """Build (or reuse) voice/vocal-harmony.flac = lead vocal + harmony voices from kept pre/post-harmony files."""
    vp = voice_parts_folder(audio)
    vocal_file, backing_file = vp / "vocal.flac", vp / "backing.flac"
    out_file = vp / "vocal-harmony.flac"
    dry_file = harmony_parts(audio) / "dry.flac"
    raw_mix = _raw_mix_for(audio)
    if not (vocal_file.is_file() and backing_file.is_file()):
        return out_file if out_file.is_file() else None
    if not (dry_file.is_file() and raw_mix.is_file()):
        return out_file if out_file.is_file() else None
    newest = max(vocal_file.stat().st_mtime, dry_file.stat().st_mtime, raw_mix.stat().st_mtime)
    if out_file.is_file() and out_file.stat().st_mtime >= newest:
        return out_file
    import uuid  # noqa: PLC0415
    import numpy as np  # noqa: PLC0415

    info = read_flac_streaminfo(raw_mix)
    rate, bits = (info.sample_rate, info.bits_per_sample) if info else (48000, 16)
    mix = vocalharmony.read_audio(raw_mix, rate)
    dry = vocalharmony.read_audio(dry_file, rate)
    voc = vocalharmony.read_audio(vocal_file, rate)
    n = min(len(mix), len(dry), len(voc))
    if n <= 0:
        return None
    combined = np.clip(voc[:n] + (mix[:n] - dry[:n]), -1.0, 1.0)
    tmp = vp / f".vocal-harmony.{uuid.uuid4().hex[:8]}.flac"
    try:
        vocalharmony.write_audio(tmp, combined, rate, bits)
        tmp.replace(out_file)
    finally:
        tmp.unlink(missing_ok=True)
    return out_file


async def _sing_in_voice(take_id: str, record: dict, dest: Path) -> None:
    """The take's vocal sung again in its recorded voice, in place.  A failure keeps the take as rendered, and says so."""
    voice = persona.one(record["voice_id"])
    if not persona.usable(voice):
        log.warning("Take '%s' names a recorded voice that is not ready; it keeps the vocal it was rendered with",
                    record.get("title") or take_id)
        return
    with contextlib.suppress(ValueError, TypeError):   # the take's own octave, levels and likeness over the voice's
        voice = {**voice, **json.loads(record.get("voice_mix") or "{}")}
    execute("UPDATE takes SET stage = 'voice' WHERE id = ?", (take_id,))
    CURRENT.update({"prompt_id": None, "label": "Singing in a recorded voice", "progress": None})
    sung = dest.with_name(dest.stem + ".voice" + dest.suffix)
    # The halves kept from an earlier singing of this take no longer match it (VOICE_KEEP_PARTS).  They are always
    # asked for: the sung vocal is what the take's harmonies are made from, and the rest goes unless they are kept.
    parts = voice_parts_folder(dest)
    shutil.rmtree(parts, ignore_errors=True)
    try:
        with contextlib.suppress(Exception):
            await ENGINE.free()
        async with httpx.AsyncClient(timeout=VOICE_CONVERT_TIMEOUT) as client:
            answer = await client.post(config.VOICE_URL + "/convert", json={
                "id": voice["id"], "input": str(dest), "output": str(sung), "octave": voice["octave"],
                "level_db": voice["level_db"], "likeness": voice["likeness"],
                "backing_db": voice["backing_db"], "room": persona.clamp_room(voice.get("room")),
                "brightness": persona.clamp_brightness(voice.get("brightness")),
                "protect": persona.clamp_protect(voice.get("protect")), "dynamics": persona.clamp_dynamics(voice.get("dynamics")),
                "formant": persona.clamp_formant(voice.get("formant")), "wet": persona.clamp_wet(voice.get("wet")),
                "tail_gate": persona.clamp_tail_gate(voice.get("tail_gate")),
                "rmvpe_thred": persona.clamp_rmvpe_thred(voice.get("rmvpe_thred")),
                "f0_floor": persona.clamp_f0_floor(voice.get("f0_floor")),
                "f0_method": persona.clamp_f0_method(voice.get("f0_method")),
                "parts": str(parts)})
        if answer.status_code != 200 or not sung.is_file():
            raise RuntimeError((answer.json() or {}).get("error") or f"answered {answer.status_code}")
        sung.replace(dest)
        log.info("Take '%s' sung by the recorded voice %s", record.get("title") or take_id, persona.describe(voice))
        if (parts / "vocal.flac").is_file():
            with contextlib.suppress(OSError):
                keep_voice_vocal(parts / "vocal.flac", harmony_parts(dest),
                                 {"size": dest.stat().st_size, "mtime": int(dest.stat().st_mtime)},
                                 move=not config.VOICE_KEEP_PARTS)
        if not config.VOICE_KEEP_PARTS:
            shutil.rmtree(parts, ignore_errors=True)
        elif (parts / "vocal.flac").is_file():
            log.info("Kept the sung vocal and the backing it was mixed onto in %s", parts)
        else:
            log.warning("VOICE_KEEP_PARTS is set but the voice service kept nothing for '%s': it is older than the "
                        "setting (with Docker: docker compose build voice)", record.get("title") or take_id)
    except asyncio.CancelledError:
        sung.unlink(missing_ok=True)
        if not config.VOICE_KEEP_PARTS:
            shutil.rmtree(parts, ignore_errors=True)
        raise
    except Exception as err:  # noqa: BLE001
        sung.unlink(missing_ok=True)
        if not config.VOICE_KEEP_PARTS:
            shutil.rmtree(parts, ignore_errors=True)
        log.warning("Could not sing '%s' in the recorded voice %s; it keeps the vocal it was rendered with: %s",
                    record.get("title") or take_id, voice["name"], err)

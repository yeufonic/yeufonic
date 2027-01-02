"""The yue2.cpp engine: yue2.cpp's server in place of ComfyUI, for smaller GPUs and Macs.

The app builds the same ComfyUI graphs whichever engine runs, and this client reads them:
a render, a plan or a transcription becomes the yue2.cpp request that does the same, and
its answer comes back shaped like ComfyUI's history, so the job code above it does not
know which engine it talks to.  What yue2.cpp cannot do (training, Gemma, pictures, the
harmony control, stems and hearing on the GPU) is reported as absent in `options`, the
same way a ComfyUI engine built without a node pack reports it, and the page offers
those features only where they are there.

yue2.cpp runs one job at a time and holds nothing on the GPU between jobs.  It reports
progress only in its log, so the log stream is read for the lines of the job it is on.
"""
from __future__ import annotations

import asyncio
import base64
import json
import logging
import math
import os
import re
import shutil
import subprocess
import tempfile
import time
import uuid
from pathlib import Path
from typing import Any

import httpx
import numpy as np

from . import config, forced_align, logging_setup, stems
from .engine import OUT_OF_MEMORY, Engine

log = logging.getLogger("yue2.engine")

KIND = "yue2cpp"
NAME = "yue2.cpp"

# The nodes of the app's graphs this engine can run, by what they do.
RENDER_NODE = ("YuE2GenerateMusic", "Yue2GenerateMusicEarly")
PLAN_NODES = ("YuE2GenerateABC", "YuE2GenerateABCHarmony")
TRANSCRIBE_NODE = "SheetSage2AudioToABC"
SAMPLER_NODE = ("KSampler", "Yue2KSampler")
LORA_NODE = "LoraLoader"

# The music stage writes 25 tokens a second of song; its own cap is 9000 (six minutes), and
# the context of the model is 24576 with the prompt and the score in it too.
FRAME_RATE = 25
SEMANTIC_MAX = 9000
SEMANTIC_CEILING = 22000
CONTEXT = 24576
# The server refuses a render whose prompt, budget and end token do not fit the context ("prefix 3016 + budget
# 22000 + end exceeds context 24576"), so the budget leaves room for the prompt.  The prompt is not tokenised here:
# its words and score in bytes are an upper bound on their tokens (a token is at least a byte), and PROMPT_FRAME
# allows for the template around them.
PROMPT_FRAME = 512


def plan_budget(requested: int, *texts: str, context: int = CONTEXT) -> int:
    """The plan stage's token budget: what the graph asked for, capped to what the context leaves after the prompt."""
    room = context - PROMPT_FRAME - sum(len((t or "").encode("utf-8")) for t in texts) - 1
    return max(1, min(requested, room))


def music_budget(duration: float, *texts: str, context: int = CONTEXT) -> int:
    """The music stage's token budget: the length cap's worth, at least SEMANTIC_MAX, never more than the context
    leaves once the prompt is in it."""
    room = context - PROMPT_FRAME - sum(len((t or "").encode("utf-8")) for t in texts) - 1
    return max(1, min(SEMANTIC_CEILING, room, max(SEMANTIC_MAX, int(math.ceil(duration * FRAME_RATE)))))

def music_room_seconds(*texts: str, context: int = CONTEXT) -> float:
    """How much music the context has room for once the prompt (style, words, score) is in it, in seconds.  On a
    smaller context (the compact and low-VRAM models' --max-seq) a long song's score and words leave room for less
    music than the song lasts, and the render stops when the room runs out."""
    room = context - PROMPT_FRAME - sum(len((t or "").encode("utf-8")) for t in texts) - 1
    return max(0.0, min(room, SEMANTIC_CEILING) / FRAME_RATE)


# The stages of each kind of job as the progress bar has them: the names are the ComfyUI
# nodes they stand for, so the labels and weights in engine.py serve both engines.
STAGES = {
    "render": ["CheckpointLoaderSimple", "YuE2GenerateMusic", "KSampler", "VAEDecodeAudioTiled", "SaveAudioAdvanced"],
    "plan": ["CheckpointLoaderSimple", "YuE2GenerateABC"],
    "transcribe": ["AudioEncoderLoader", "SheetSage2AudioToABC"],
    "text": ["CLIPLoader", "TextGenerate"],
    "picture": ["UNETLoader", "SamplerCustomAdvanced", "SaveImage"],
    "separate": ["LoadAudio", "Yue2Separate", "SaveAudio"],
    "align": ["LoadAudio", "Yue2Align"],
}

# What yue2.cpp's server listens to a recording with, as the names of GGUFs in the folder it is given (--listeners).
ALIGNER = "aligner"
STEMS_RATE = 44100

# Pictures: ComfyUI draws FLUX.2 klein and FLUX 3 klein from the graphs artwork.picture_graph builds.  Beside
# yue2.cpp, stable-diffusion.cpp's server (compose.cpp.yml's pictures service) draws them from the models folder,
# loading them for each picture and letting go of them after it, as Ollama does Gemma.  Its loader cannot read the
# 4-bit block-scaled encoders ComfyUI is given, nor ComfyUI's fused-QKV FLUX 3 checkpoints, so it reads Qwen 3 /
# Qwen3-VL as GGUF and FLUX 3 from GGUF (or upstream unfused safetensors).
PICTURE_MODELS = {
    "4b": tuple(dict.fromkeys(m for m, _ in config.PICTURE_PAIRS)),
    "9b": tuple(dict.fromkeys(m for m, _ in config.PICTURE_PAIRS_9B)),
    "flux3": (
        "flux3-image-klein-Q8_0.gguf",
        "flux3-image-klein-Q6_K.gguf",
        "flux3-image-klein-Q5_K.gguf",
        "flux3-image-klein-Q4_K.gguf",
        "flux3-image-klein-Q4_0.gguf",
        "flux3-image-klein-Q3_K.gguf",
        "flux3-image-klein-Q2_K.gguf",
        "flux-3-image-klein.safetensors",
    ),
}
PICTURE_ENCODERS = {
    "4b": ("Qwen3-4B-Q8_0.gguf", "Qwen3-4B-Q6_K.gguf", "Qwen3-4B-Q4_K_M.gguf", "qwen_3_4b.safetensors"),
    "9b": ("Qwen3-8B-Q8_0.gguf", "Qwen3-8B-Q6_K.gguf", "Qwen3-8B-Q4_K_M.gguf", "qwen_3_8b.safetensors"),
    "flux3": (
        "Qwen3VL-4B-Instruct-Q8_0.gguf",
        "Qwen3-VL-4B-Instruct-Q8_0.gguf",
        "Qwen3-VL-4B-Instruct-Q6_K.gguf",
        "Qwen3VL-4B-Instruct-Q4_K_M.gguf",
        "Qwen3-VL-4B-Instruct-Q4_K_M.gguf",
        "Qwen3VL-4B-Instruct-F16.gguf",
        "Qwen3-VL-4B-Instruct-BF16.gguf",
        "qwen3vl_4b_int8_convrot.safetensors",
        "qwen3vl_4b_bf16.safetensors",
    ),
}
PICTURE_RECIPES = {"4b": "flux2-klein-4b", "9b": "flux2-klein-9b", "flux3": "flux3-klein"}

# Gemma: ComfyUI runs it in its TextGenerate node.  Beside yue2.cpp it runs in Ollama
# (compose.cpp.yml's gemma service), which unloads it as soon as it has answered, so it never
# holds video memory a render needs; the app's queue runs one GPU job at a time either way.
TEXT_NODE = "TextGenerate"
# TextGenerate's sampling inputs, as Ollama's options name them.
OLLAMA_OPTIONS = {"temperature": "temperature", "top_k": "top_k", "top_p": "top_p", "min_p": "min_p",
                  "repetition_penalty": "repeat_penalty", "seed": "seed"}

# The log lines that say where a job is.  "[Server] Job <id>", "[Server] Plan job <id>" and
# "[Server] Transcribe job <id>" open a job; the rest are its steps.
JOB_START = re.compile(r"^\[Server\] (?:Plan |Transcribe |Tokenize |VAE \w+ )?[Jj]ob ([0-9a-f]+)")
STEP_LINES = [
    (re.compile(r"^\[AR\] Score (\d+)/(\d+)"), "YuE2GenerateABC"),
    (re.compile(r"^\[AR\] Semantic (\d+)/(\d+)"), "YuE2GenerateMusic"),
    (re.compile(r"^\[NAR\] Step (\d+)/(\d+)"), "KSampler"),
    (re.compile(r"^\[VAE\] Track (\d+)/(\d+)"), "VAEDecodeAudioTiled"),
]
FATAL = re.compile(r"FATAL: (.+)$")
# Lines worth leaving out of the app's log: one per hundred tokens, one per solver step.
NOISY = re.compile(r"^\[(?:AR\] (?:Score|Semantic) \d+/|NAR\] Step \d+/|Adapter\] Skip )")


def _input(graph: dict, link: Any) -> dict | None:
    """The node a link [node id, output] points at."""
    if isinstance(link, list) and link and str(link[0]) in graph:
        return graph[str(link[0])]
    return None


def _chain(graph: dict, link: Any, strength_field: str) -> list[tuple[str, float]]:
    """The LoRAs a link passes through on its way back to the checkpoint, with the strength
    each one gives that half: a model link carries the acoustic half, a clip link the planner's."""
    out = []
    output = 0 if strength_field == "strength_model" else 1
    node = _input(graph, link)
    seen = 0
    while node and node.get("class_type") == LORA_NODE and seen < 32:
        inputs = node.get("inputs") or {}
        out.append((str(inputs.get("lora_name") or ""), float(inputs.get(strength_field) or 0.0)))
        node = _input(graph, inputs.get("model" if output == 0 else "clip"))
        seen += 1
    return out


def adapters_for(graph: dict, clip_link: Any, model_link: Any) -> list[dict]:
    """The request's adapters: every LoRA on the text side's chain and the sampler's chain, with
    each half's strength as the graph gives it (a half the graph does not reach is 0)."""
    halves: dict[str, dict[str, float]] = {}
    for name, strength in _chain(graph, clip_link, "strength_clip"):
        halves.setdefault(name, {"ar": 0.0, "nar": 0.0})["ar"] += strength
    for name, strength in _chain(graph, model_link, "strength_model"):
        halves.setdefault(name, {"ar": 0.0, "nar": 0.0})["nar"] += strength
    return [{"name": name, "scale": 0.0, "scale_ar": h["ar"], "scale_nar": h["nar"]}
            for name, h in halves.items() if name and (h["ar"] or h["nar"])]


def _find(graph: dict, class_types: tuple[str, ...] | str) -> tuple[str, dict] | tuple[None, None]:
    wanted = (class_types,) if isinstance(class_types, str) else class_types
    for nid, node in graph.items():
        if node.get("class_type") in wanted:
            return nid, node
    return None, None


def _output_node(graph: dict, *class_types: str) -> str | None:
    nid, _ = _find(graph, class_types)
    return nid


# The harmony node's inputs, as yue2.cpp's harmony object (its patch 0002 ports the node).
HARMONY_FIELDS = {"chord_identity": str, "chord_strength": float, "chord_window": int, "hold_limit": int,
                  "outside_bonus": float, "outside_limit": float, "section_strength": float, "section_open": int,
                  "hook_head": str, "hook_body": str, "hook_section": str}


def harmony_of(inputs: dict) -> dict:
    out = {name: kind(inputs[name]) for name, kind in HARMONY_FIELDS.items() if inputs.get(name) is not None}
    follow = [part.strip() for part in str(inputs.get("follow_sections") or "").split(",") if part.strip()]
    if follow:
        out["follow_sections"] = follow
    return out


def translate(graph: dict, context: int = CONTEXT) -> dict:
    """What a graph asks for, as a yue2.cpp request: {"kind", "path", "body"} plus, for the
    answer, the id of the node ComfyUI would have put it on.  Raises for a graph this engine
    cannot run."""
    nid, render = _find(graph, RENDER_NODE)
    if render:
        inputs = render["inputs"]
        _, sampler = _find(graph, SAMPLER_NODE)
        sampler_inputs = (sampler or {}).get("inputs") or {}
        duration = float(inputs.get("max_duration") or 360)
        max_tokens = music_budget(duration, inputs.get("style"), inputs.get("lyrics"), inputs.get("abc"),
                                  context=context)
        body = {
            "style": inputs.get("style") or "",
            "lyrics": inputs.get("lyrics") or "",
            "abc": inputs.get("abc") or "",
            # No score is the model composing as it sings ("off"); an empty score in full or melody would have the
            # server write a plan first.
            "cot": "off" if not (inputs.get("abc") or "").strip()
            else inputs.get("mode") if inputs.get("mode") in ("full", "melody") else "full",
            "duration": duration,
            "lm_seed": int(inputs.get("seed") or 0),
            "seed": int(sampler_inputs.get("seed") if sampler_inputs.get("seed") is not None else inputs.get("seed") or 0),
            "steps": int(sampler_inputs.get("steps") or 32),
            # Float audio, as ComfyUI's decoder hands it on: the app levels and saves it.
            "output_format": "wav32",
            "semantic_sampling": {
                "temperature": float(inputs.get("temperature", 1.0)),
                "top_p": float(inputs.get("top_p", 0.95)),
                "top_k": int(inputs.get("top_k", 100)),
                "repetition_penalty": float(inputs.get("repetition_penalty", 1.2)),
                "penalty_window": 50,
                "min_tokens": min(200, max_tokens),
                "max_tokens": max_tokens,
            },
            "adapters": adapters_for(graph, inputs.get("clip"), sampler_inputs.get("model")),
        }
        if inputs.get("cfg_scale") is not None:
            body["cfg_scale"] = float(inputs["cfg_scale"])
        if inputs.get("early_steps"):          # heard while it is written (jobs.with_early, patch 0004)
            body["early"] = {"steps": int(inputs["early_steps"]), "first": float(inputs["first_seconds"]),
                             "expected": float(inputs["expected_seconds"]), "tail": float(inputs["tail_seconds"])}
        guard = next((n for n in graph.values() if n.get("class_type") == "Yue2PeakGuard"), None)
        return {"kind": "render", "path": "/synth", "body": body,
                "output": _output_node(graph, "SaveAudioAdvanced", "SaveAudio") or "16",
                "ceiling_db": float((guard or {}).get("inputs", {}).get("ceiling_db", config.PEAK_CEILING_DB))}
    nid, plan = _find(graph, PLAN_NODES)
    if plan:
        inputs = plan["inputs"]
        max_tokens = plan_budget(int(inputs.get("max_abc_tokens") or 8192),
                                 inputs.get("style"), inputs.get("lyrics"), context=context)
        body = {
            "style": inputs.get("style") or "",
            "lyrics": inputs.get("lyrics") or "",
            "cot": inputs.get("mode") if inputs.get("mode") in ("full", "melody") else "full",
            "lm_seed": int(inputs.get("seed") or 0),
            "abc_sampling": {
                "temperature": float(inputs.get("temperature", 0.7)),
                "top_p": float(inputs.get("top_p", 0.9)),
                "top_k": int(inputs.get("top_k", 30)),
                "repetition_penalty": float(inputs.get("repetition_penalty", 1.005)),
                "penalty_window": max(1, min(100, int(inputs.get("penalty_window", 100)))),
                "min_tokens": min(32, max_tokens),
                "max_tokens": max_tokens,
            },
            "adapters": adapters_for(graph, inputs.get("clip"), None),
        }
        if plan.get("class_type") == "YuE2GenerateABCHarmony":
            body["harmony"] = harmony_of(inputs)
        return {"kind": "plan", "path": "/plan", "body": body,
                "output": _output_node(graph, "PreviewAny") or nid}
    _, unet = _find(graph, "UNETLoader")
    save_id, _ = _find(graph, "SaveImage")
    _, encode = _find(graph, "CLIPTextEncode")
    if unet and save_id and encode:
        def first(class_type: str) -> dict:
            return (_find(graph, class_type)[1] or {}).get("inputs") or {}
        model = str(unet["inputs"].get("unet_name") or "")
        clip = first("CLIPLoader")
        clip_type = str(clip.get("type") or "").lower()
        latent = first("EmptyFlux2LatentImage")
        ksampler = first("KSampler")
        is_flux3 = clip_type == "flux3" or "flux3" in model.lower() or "flux-3" in model.lower()
        size = "flux3" if is_flux3 else ("9b" if "9b" in model.lower() else "4b")
        seed = ksampler.get("seed") if ksampler else first("RandomNoise").get("noise_seed")
        sampler_name = ksampler.get("sampler_name") if ksampler else first("KSamplerSelect").get("sampler_name")
        steps = ksampler.get("steps") if ksampler else first("Flux2Scheduler").get("steps")
        cfg = ksampler.get("cfg") if ksampler else first("CFGGuider").get("cfg")
        body = {
            "prompt": str((encode.get("inputs") or {}).get("text") or ""),
            "negative_prompt": "",
            "width": int(latent.get("width") or 1024),
            "height": int(latent.get("height") or 1024),
            "seed": int(seed if seed is not None else 0),
            "batch_count": 1,
            "output_format": "png",
            "sample_params": {"sample_method": str(sampler_name or "euler"),
                              "sample_steps": int(steps or (16 if is_flux3 else 4)),
                              "guidance": {"txt_cfg": float(cfg if cfg is not None else 1.0)}},
        }
        return {"kind": "picture", "body": body, "output": save_id,
                "recipe": PICTURE_RECIPES[size],
                "files": {"diffusion_model": f"diffusion_models/{model}",
                          "llm": f"text_encoders/{clip.get('clip_name') or ''}",
                          "vae": f"vae/{first('VAELoader').get('vae_name') or config.PICTURE_VAE}"}}
    nid, transcribe = _find(graph, TRANSCRIBE_NODE)
    if transcribe:
        audio = _input(graph, transcribe["inputs"].get("audio")) or {}
        return {"kind": "transcribe", "path": "/transcribe",
                "audio": (audio.get("inputs") or {}).get("audio"),
                "melody_only": transcribe["inputs"].get("mode") == "melody",
                "output": _output_node(graph, "PreviewAny") or nid}
    nid, separate = _find(graph, "Yue2Separate")
    if separate:
        audio = _input(graph, separate["inputs"].get("audio")) or {}
        model = str(separate["inputs"].get("model") or "")
        saved = {node_id: stems.ENGINE_OUTPUTS[int(node["inputs"]["audio"][1])]
                 for node_id, node in graph.items() if node.get("class_type") == "SaveAudio"}
        made = stems.MODELS[model]["stems"]
        sources = [name for name in made if name in saved.values() or (name != "vocals" and "instruments" in saved.values())]
        return {"kind": "separate", "path": "/separate", "audio": (audio.get("inputs") or {}).get("audio"), "model": model,
                "sources": sources, "stems": saved}
    nid, align = _find(graph, "Yue2Align")
    if align:
        audio = _input(graph, align["inputs"].get("audio")) or {}
        return {"kind": "align", "path": "/align", "audio": (audio.get("inputs") or {}).get("audio"), "model": ALIGNER,
                "lyrics": str(align["inputs"].get("lyrics") or ""), "output": _output_node(graph, "PreviewAny") or nid}
    texts = [(nid, node) for nid, node in graph.items() if node.get("class_type") == TEXT_NODE]
    if texts:
        if any((node.get("inputs") or {}).get("audio") for _, node in texts):
            raise RuntimeError("listening to a recording with Gemma needs the ComfyUI engine")
        previews = {str((n.get("inputs") or {}).get("source", [None])[0]): nid
                    for nid, n in graph.items() if n.get("class_type") == "PreviewAny"}
        asks = []
        for nid, node in texts:
            inputs = node.get("inputs") or {}
            options: dict[str, Any] = {"num_predict": int(inputs.get("max_length") or 400)}
            if inputs.get("sampling_mode") == "on":
                for name, ollama_name in OLLAMA_OPTIONS.items():
                    if f"sampling_mode.{name}" in inputs:
                        options[ollama_name] = inputs[f"sampling_mode.{name}"]
            else:
                options.update({"temperature": 0.0, "top_k": 1})   # greedy, as ComfyUI's "off"
            asks.append({"prompt": str(inputs.get("prompt") or ""), "options": options,
                         "output": previews.get(nid, nid)})
        return {"kind": "text", "asks": asks}
    names = sorted({node.get("class_type", "?") for node in graph.values()})
    raise RuntimeError("the yue2.cpp engine cannot run this job (" + ", ".join(names[:4]) + "): it needs the ComfyUI engine")


def level_to_flac(src: Path, dest: Path, ceiling_db: float) -> None:
    """The float audio yue2.cpp wrote, saved the way the app keeps a render: peaks above the
    ceiling turned down where they happen (a limiter, as the ComfyUI engine's peak guard
    does), the rest left as it is, then 16-bit FLAC at the song's own rate."""
    limit = max(0.0625, min(1.0, 10 ** (ceiling_db / 20)))
    filters = [] if not config.PEAK_GUARD else [f"alimiter=limit={limit:.4f}:attack=5:release=50:level=disabled"]
    cmd = ["ffmpeg", "-v", "error", "-y", "-i", str(src)]
    if filters:
        cmd += ["-af", ",".join(filters)]
    if dest.suffix.lower() == ".flac":
        cmd += ["-c:a", "flac", "-sample_fmt", "s16"]
    cmd.append(str(dest))
    subprocess.run(cmd, check=True, capture_output=True, timeout=600)


def as_wav(data: bytes) -> bytes:
    """Audio in any format ffmpeg reads, as a 16-bit WAV at its own rate and channels."""
    done = subprocess.run(["ffmpeg", "-v", "error", "-i", "pipe:0", "-map", "0:a:0", "-map_metadata", "-1",
                           "-c:a", "pcm_s16le", "-f", "wav", "pipe:1"],
                          input=data, capture_output=True, timeout=600)
    if done.returncode or not done.stdout:
        raise RuntimeError("the recording could not be read: " + done.stderr.decode(errors="replace")[:200])
    return done.stdout


def samples_of(data: bytes, rate: int, channels: int) -> np.ndarray:
    """Audio in any format ffmpeg reads, as float samples at this rate, its channels interleaved."""
    done = subprocess.run(["ffmpeg", "-v", "error", "-i", "pipe:0", "-map", "0:a:0", "-f", "f32le", "-ac", str(channels),
                           "-ar", str(rate), "pipe:1"], input=data, capture_output=True, timeout=600)
    if done.returncode or not done.stdout:
        raise RuntimeError("the recording could not be read: " + done.stderr.decode(errors="replace")[:200])
    return np.frombuffer(done.stdout, dtype="<f4")


def stems_from(sources: dict[str, np.ndarray], wanted: list[str]) -> dict[str, np.ndarray]:
    """The stems asked for, out of the sources a separation gave: the instruments are all of it but the voice."""
    out = {}
    for stem in wanted:
        if stem == "instruments":
            out[stem] = sum(samples for name, samples in sources.items() if name != "vocals")
        else:
            out[stem] = sources[stem]
    return out


def write_stem(samples: np.ndarray, dest: Path) -> None:
    """A stem as the app keeps one: 16-bit FLAC, the whole of it turned down where it would clip, as demucs does."""
    peak = float(np.abs(samples).max()) if samples.size else 0.0
    data = (samples / max(1.01 * peak, 1.0)).astype("<f4").tobytes()
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ac", "2", "-ar", str(STEMS_RATE), "-i", "pipe:0",
                    "-c:a", "flac", "-sample_fmt", "s16", str(dest)], input=data, check=True, capture_output=True, timeout=600)


def split_tracks(body: bytes, content_type: str) -> list[dict[str, Any]]:
    """The parts of a /synth result (multipart/mixed, per track: the replay request, the
    audio, the latents), as dicts of content type and bytes, in order."""
    found = re.search(r'boundary="?([^";]+)"?', content_type or "")
    if not found:
        raise RuntimeError("the engine's answer had no parts")
    boundary = b"--" + found.group(1).encode()
    parts = []
    for chunk in body.split(boundary)[1:]:
        if chunk.startswith(b"--"):
            break
        head, _, data = chunk.lstrip(b"\r\n").partition(b"\r\n\r\n")
        if data.endswith(b"\r\n"):
            data = data[:-2]
        kind = ""
        for line in head.decode("latin-1").split("\r\n"):
            if line.lower().startswith("content-type:"):
                kind = line.split(":", 1)[1].strip().lower()
        parts.append({"type": kind, "data": data})
    return parts


def lora_folder_state() -> dict[str, tuple] | None:
    """What the server would read in the LoRA folder, as it reads it: each .safetensors file, and each folder holding
    one, by name with its size and time.  None when this app cannot see the folder."""
    folder = Path(config.MODELS_DIR) / "loras"
    try:
        state: dict[str, tuple] = {}
        for entry in os.scandir(folder):
            if entry.is_dir():
                inner = sorted((e.name, e.stat().st_size, e.stat().st_mtime_ns) for e in os.scandir(entry.path)
                               if e.is_file() and e.name.endswith(".safetensors"))
                if inner:
                    state[entry.name] = tuple(inner)
            elif entry.name.endswith(".safetensors"):
                st = entry.stat()
                state[entry.name] = (st.st_size, st.st_mtime_ns)
        return state
    except OSError:
        return None


class CppEngine(Engine):
    """The Engine interface, spoken to yue2.cpp's server."""

    kind = KIND
    name = NAME
    POLL = 0.75
    POLL_EARLY = 0.25         # a song being listened to as it is written
    # How long a picture waits for the picture server to finish one it was asked to cancel: tries, seconds apart.
    BUSY_TRIES, BUSY_WAIT = 60, 3.0

    def __init__(self, url: str, llm_url: str = "", llm_model: str = "", pictures_url: str = "") -> None:
        super().__init__(url)
        # FLUX.2 klein, when this install has it (the pictures service): the server's address, and the
        # sizes whose files it can see, as the picture code asks for them ({"4b": [model, encoder]}).
        self.pictures_url = (pictures_url or "").rstrip("/")
        self.pictures: httpx.AsyncClient | None = None
        self.klein: dict[str, list[str]] = {}
        # Gemma, when this install has it (compose.cpp.yml's gemma service): Ollama's address and the model.
        self.llm_url = (llm_url or "").rstrip("/")
        self.llm_model = llm_model
        self.llm: httpx.AsyncClient | None = None
        self.gemma = False
        self.client_id = f"yeufonic-{uuid.uuid4().hex[:8]}"
        self.uploads: dict[str, bytes] = {}
        self.results: dict[str, dict[str, Any]] = {}
        self.files: dict[str, Path] = {}
        self.server_ids: dict[str, str] = {}
        self._tasks: dict[str, asyncio.Task] = {}
        self._order: list[str] = []
        self._log_task: asyncio.Task | None = None
        self._current_server_job: str | None = None
        self._lock = asyncio.Lock()
        # One picture at a time on the picture server.  A picture that steps aside for a song is cancelled, but the server
        # may finish drawing it anyway, and until it has (and let go of its model) it refuses the next one's load as
        # "model_busy": the next waits here instead.
        self._picture_lock = asyncio.Lock()
        self.props: dict[str, Any] = {}
        # The LoRA folder as last seen (lora_folder_state), so the server is asked to read it again only when it changed.
        self._loras_seen: dict[str, tuple] | None = None
        self._scratch = Path(tempfile.mkdtemp(prefix="yeufonic-cpp-"))

    # ---------- lifecycle ----------
    async def start(self) -> None:
        self.client = httpx.AsyncClient(base_url=self.url, timeout=httpx.Timeout(60.0, connect=4.0))
        if self.llm_url:
            self.llm = httpx.AsyncClient(base_url=self.llm_url, timeout=httpx.Timeout(600.0, connect=4.0))
        if self.pictures_url:
            self.pictures = httpx.AsyncClient(base_url=self.pictures_url, timeout=httpx.Timeout(600.0, connect=4.0))
        self._log_task = asyncio.create_task(self._log_loop())
        self._options_task = asyncio.create_task(self._options_loop())
        await self.refresh_status()
        if self.online:
            try:
                await self.refresh_options()
            except Exception as exc:  # noqa: BLE001
                log.warning("engine options not read at startup: %s", exc)

    async def close(self) -> None:
        for task in (self._log_task, self._options_task, *self._tasks.values()):
            if task:
                task.cancel()
        if self.client:
            await self.client.aclose()
        if self.llm:
            await self.llm.aclose()
        if self.pictures:
            await self.pictures.aclose()
        shutil.rmtree(self._scratch, ignore_errors=True)

    # ---------- status ----------
    async def refresh_status(self) -> None:
        assert self.client
        try:
            r = await self.client.get("/props", timeout=4.0)
            r.raise_for_status()
            props = r.json()
        except Exception as exc:  # noqa: BLE001
            if (isinstance(exc, httpx.ReadTimeout) and self.online
                    and time.time() - self.last_contact < self.SLOW_GRACE):
                return
            if self.online:
                self.offline_at = time.time()
            self.online = False
            self.last_error = str(exc) or exc.__class__.__name__
            self.stats = None
            self.queue = []
            return
        self._contact()
        self.props = props
        if self.llm and (not self.gemma or time.time() - getattr(self, "_gemma_checked", 0) > 60):
            self._gemma_checked = time.time()
            await self.refresh_gemma()
        if self.pictures and (not self.klein or time.time() - getattr(self, "_pictures_checked", 0) > 60):
            self._pictures_checked = time.time()
            await self.refresh_pictures()
        device = props.get("device") or {}
        total = int(device.get("memory_total") or 0)
        free = int(device.get("memory_free") or 0)
        # Shaped like ComfyUI's /system_stats, which the GPU panel reads.  yue2.cpp holds
        # nothing between jobs, so what it holds is only known to be the card's use during one.
        name = device.get("description") or device.get("name") or "GPU"
        if str(device.get("name") or "").upper().startswith("MTL"):
            name = "mps"
        self.stats = {"devices": [{"name": name, "vram_total": total, "vram_free": free,
                                   "torch_vram_total": 0}], "system": {}}
        running = [pid for pid in self._order if pid in self._tasks and self.progress.get(pid, {}).get("executing")]
        pending = [pid for pid in self._order if pid in self._tasks and pid not in running]
        self.queue_counts = {"running": len(running), "pending": len(pending)}
        now = time.time()
        self.queue = [{"prompt_id": pid, "state": "running" if pid in running else "pending",
                       "kind": (self.progress.get(pid) or {}).get("kind", "other"), "client": self.client_id,
                       "mine": True, "queued_at": (self.progress.get(pid) or {}).get("queued"),
                       "running_since": (self.progress.get(pid) or {}).get("started") if pid in running else None}
                      for pid in running + pending]
        for pid in list(self._running_since):
            if pid not in running:
                del self._running_since[pid]
        for pid in running:
            self._running_since.setdefault(pid, now)

    @property
    def shares_memory(self) -> bool:
        return str((self.props.get("device") or {}).get("name") or "").upper().startswith("MTL")

    async def refresh_gemma(self) -> bool:
        """Whether Ollama answers and has the model: Gemma's features are offered only then.
        It may start after the app, or have its model fetched later, so this is asked again."""
        had = self.gemma
        if not self.llm:
            self.gemma = False
            return False
        try:
            r = await self.llm.get("/api/tags", timeout=4.0)
            r.raise_for_status()
            names = {m.get("name") for m in r.json().get("models") or []} | {m.get("model") for m in r.json().get("models") or []}
            self.gemma = self.llm_model in names or f"{self.llm_model}:latest" in names
        except Exception:  # noqa: BLE001
            self.gemma = False
        if self.gemma != had:
            log.info("Gemma (%s) on this PC: %s", self.llm_model, "ready" if self.gemma else "not available")
        if self.options_loaded:
            self.options["lyrics"] = self.gemma
        return self.gemma

    async def refresh_pictures(self) -> bool:
        """Which sizes of klein the picture server can draw: its model, an encoder it can read and the VAE
        all in the models folder.  Asked again now and then, as Gemma is."""
        had = dict(self.klein)
        klein: dict[str, list[str]] = {}
        if self.pictures:
            try:
                # Its list of files is read when it starts: asked again, for a model put in since.
                await self.pictures.post("/sdcpp/v1/models/refresh", timeout=10.0)
                r = await self.pictures.get("/sdcpp/v1/model-files", timeout=6.0)
                r.raise_for_status()
                files = {f.get("id") for f in r.json().get("files") or []}
                recipes: set[str] | None = None
                try:
                    rr = await self.pictures.get("/sdcpp/v1/recipes", timeout=6.0)
                    if rr.status_code == 200:
                        recipes = {item.get("id") for item in rr.json().get("recipes") or [] if item.get("id")}
                except Exception:  # noqa: BLE001
                    recipes = None
                if f"vae/{config.PICTURE_VAE}" in files:
                    for size in ("4b", "9b", "flux3"):
                        if recipes is not None and PICTURE_RECIPES[size] not in recipes:
                            continue
                        model = next((m for m in PICTURE_MODELS[size] if f"diffusion_models/{m}" in files), None)
                        encoder = next((e for e in PICTURE_ENCODERS[size] if f"text_encoders/{e}" in files), None)
                        if model and encoder:
                            klein[size] = [model, encoder]
            except Exception:  # noqa: BLE001
                klein = {}
        self.klein = klein
        if klein != had:
            log.info("FLUX.2 klein on this PC: %s", ", ".join(sorted(klein)) or "not available")
        if self.options_loaded:
            self.options["pictures"] = bool(klein)
            self.options["klein"] = dict(klein)
        return bool(klein)

    async def _rescan_adapters(self) -> None:
        assert self.client
        try:
            await self.client.post("/adapters/rescan", timeout=4.0)
            await asyncio.sleep(0.3)
        except Exception:  # noqa: BLE001  an older build has no rescan; the start-up list stands
            pass

    async def refresh_options(self) -> None:
        assert self.client
        await self.refresh_gemma()
        await self.refresh_pictures()
        # A LoRA put into the folder since the start is read once the jobs ahead have run.  The server logs every
        # LoRA as it reads them, and this runs every few minutes, so it is asked only when the folder has changed.
        seen = lora_folder_state()
        if seen is None or (self._loras_seen is not None and seen != self._loras_seen):
            await self._rescan_adapters()
        r = await self.client.get("/props", timeout=10.0)
        r.raise_for_status()
        props = r.json()
        if seen is not None and self._loras_seen is None:
            # The first look: the server read the folder when it started, which may be before a file came.
            if not set(seen) <= {a.get("name") for a in props.get("adapters") or []}:
                await self._rescan_adapters()
                r = await self.client.get("/props", timeout=10.0)
                r.raise_for_status()
                props = r.json()
        self._loras_seen = seen
        self.props = props
        loras = [a["name"] for a in props.get("adapters") or [] if a.get("name")]
        # The harmony control, and the hook it holds, are in this build when it says so (patch 0002).
        steering = "harmony" in (props.get("features") or [])
        # What it listens to a recording with (patch 0006): the models in its folder of them, as they are now.
        listeners = [str(name) for name in props.get("listeners") or []]
        separators = [name for name in listeners if stems.MODELS.get(name, {}).get("engine") == "demucs"]
        model = Path(str(props.get("model") or "")).name or "yue2.cpp"
        config.CHECKPOINT = model
        config.CHECKPOINT_LABELS.setdefault(model, cpp_model_label(model))
        self.options = {
            "engine": KIND,
            "checkpoints": [model],
            "audio_encoders": [],
            # Not on this engine: hearing lyrics (the app's CPU does it) and training.
            # Gemma and pictures are there when their services are; the harmony control when the build has it.
            "harmony": steering,
            "hook": steering,
            "early": "early" in (props.get("features") or []),      # the pieces of a song being written (patch 0004)
            "cfg": True,              # the music stage's guidance, cfg_scale on /synth
            "peak_guard": True,       # done by the app as the audio comes down (level_to_flac)
            "separate": bool(separators),
            "separate_demucs": separators,
            "hear": False,
            "align": ALIGNER in listeners,
            "align_own_model": True,
            "lyrics": self.gemma,
            "instrumental": config.INSTRUMENTAL_LORA in loras,
            "realaudio": config.REAL_AUDIO_LORA in loras,
            "trainer": False,
            "pictures": bool(self.klein),
            "klein": dict(self.klein),
            "loras": loras,
        }
        self.compat = {"ok": True, "missing": [], "notes": []}
        self.options_loaded = True

    # ---------- jobs ----------
    async def upload(self, filename: str, data: bytes) -> dict[str, Any]:
        """Kept here until the job that reads it is sent: yue2.cpp takes the audio with the job.
        It reads WAV and MP3 only, so anything else (FLAC, an m4a) is made a WAV first."""
        if Path(filename).suffix.lower() not in (".wav", ".mp3"):
            data = await asyncio.to_thread(as_wav, data)
        self.uploads[filename] = data
        # Only the latest few: a transcription reads its upload once.
        while len(self.uploads) > 8:
            self.uploads.pop(next(iter(self.uploads)))
        return {"name": filename, "subfolder": "", "type": "input"}

    def context(self) -> int:
        return self._context()

    def _context(self) -> int:
        """Active KV context window: the smaller of YUE2CPP_MAX_SEQ (when configured) and /props's context,
        falling back to CONTEXT.  Prebuilt yue-server binaries report the compile-time default in /props even
        when launched with --max-seq, so YUE2CPP_MAX_SEQ takes precedence when smaller."""
        limits = [CONTEXT]
        props_ctx = int(self.props.get("context") or 0)
        if props_ctx > 0:
            limits.append(props_ctx)
        if config.YUE2CPP_MAX_SEQ > 0:
            limits.append(config.YUE2CPP_MAX_SEQ)
        return min(limits)

    async def submit(self, graph: dict[str, Any]) -> str:
        assert self.client
        job = translate(graph, context=self._context())
        pid = uuid.uuid4().hex
        self.graphs[pid] = {nid: node["class_type"] for nid, node in graph.items()}
        self.progress[pid] = {"stage": None, "frac": 0.0, "value": None, "max": None, "kind": job["kind"],
                              "started": time.time(), "queued": time.time(), "executing": False,
                              "stages": list(STAGES[job["kind"]])}
        self._order.append(pid)
        self._tasks[pid] = asyncio.create_task(self._run(pid, graph, job))
        return pid

    async def _send(self, job: dict) -> str:
        assert self.client
        if job["kind"] == "transcribe":
            data = self.uploads.pop(job.get("audio") or "", None)
            if data is None:
                raise RuntimeError("the recording was not sent to the engine")
            form = {"melody_only": "1"} if job.get("melody_only") else {}
            r = await self.client.post("/transcribe", files={"audio": (job["audio"], data)}, data=form, timeout=120.0)
        elif job["kind"] in ("separate", "align"):
            data = self.uploads.pop(job.get("audio") or "", None)
            if data is None:
                raise RuntimeError("the recording was not sent to the engine")
            if job["kind"] == "separate":
                samples = await asyncio.to_thread(samples_of, data, STEMS_RATE, 2)
                form = {"model": job["model"], "sources": ",".join(job["sources"])}
            else:
                samples = await asyncio.to_thread(samples_of, data, forced_align._SAMPLE_RATE, 1)
                job["samples"], job["windows"] = samples, forced_align.windows_of(len(samples))
                form = {"model": job["model"], "windows": ",".join(f"{a}:{b}" for a, b in job["windows"])}
            r = await self.client.post(job["path"], files={"samples": ("samples", samples.tobytes())}, data=form, timeout=120.0)
        else:
            r = await self.client.post(job["path"], json=job["body"], timeout=30.0)
        if r.status_code >= 400:
            try:
                message = r.json().get("error") or r.text
            except ValueError:
                message = r.text
            raise RuntimeError(f"engine rejected the job: {message[:300]}")
        self._contact()
        return r.json()["id"]

    async def _run(self, pid: str, graph: dict, job: dict) -> None:
        rec = self.progress[pid]
        outputs: dict[str, Any] = {}
        status = "error"
        error = None
        try:
            if job["kind"] == "text":
                outputs = await self._text(pid, job)
                status = "success"
            elif job["kind"] == "picture":
                outputs = await self._picture(pid, job)
                status = "success"
            else:
                outputs, status, error = await self._server_job(pid, job)
        except asyncio.CancelledError:
            raise
        except Exception as exc:  # noqa: BLE001
            error = str(exc) or exc.__class__.__name__
            log.warning("yue2.cpp job %s failed: %s", pid, error)
        finally:
            self._tasks.pop(pid, None)
            if pid in self._order:
                self._order.remove(pid)
        if error and not rec.get("error"):
            rec["error"] = error[:300]
        rec["stage"] = rec["stages"][-1] if status == "success" else rec.get("stage")
        rec["frac"] = 1.0 if status == "success" else rec.get("frac", 0.0)
        self.results[pid] = {
            "prompt": [0, pid, graph, {}, []],
            "outputs": outputs,
            "status": {"status_str": status, "completed": status == "success",
                       "messages": [] if status == "success" else
                       [["execution_error", {"exception_message": error or "error", "node_type": "yue2.cpp"}]]},
        }

    async def _server_job(self, pid: str, job: dict) -> tuple[dict[str, Any], str, str | None]:
        """A job on yue2.cpp's server, sent and polled until it ends: (outputs, status, error)."""
        rec = self.progress[pid]
        server_id = await self._send(job)
        self.server_ids[pid] = server_id
        while True:
            await asyncio.sleep(self.POLL if "early" not in (job.get("body") or {}) else self.POLL_EARLY)
            r = await self.client.get("/job", params={"id": server_id}, timeout=10.0)
            if r.status_code == 404:
                raise RuntimeError("the engine lost the job")
            answer = r.json()
            state = answer.get("status")
            rec["pieces"] = [{**piece, "n": n} for n, piece in enumerate(answer.get("pieces") or [])]
            self._contact()
            if state == "running":
                continue
            if state == "cancelled":
                return {}, "error", "cancelled"
            if state == "failed":
                return {}, "error", rec.get("error") or "the engine could not finish the job"
            if state == "done":
                res = await self.client.get("/job", params={"id": server_id, "result": "1"}, timeout=120.0)
                res.raise_for_status()
                return await self._outputs(pid, job, res), "success", None

    async def _text(self, pid: str, job: dict) -> dict[str, Any]:
        """Gemma's answer to each prompt, from Ollama, unloaded again as soon as it has answered."""
        if not self.llm:
            raise RuntimeError("Gemma is not set up beside the yue2.cpp engine")
        rec = self.progress[pid]
        rec.update({"executing": True, "started": time.time(), "stage": "CLIPLoader"})
        outputs: dict[str, Any] = {}
        for ask in job["asks"]:
            body = {"model": self.llm_model, "stream": False, "think": False, "keep_alive": 0,
                    "messages": [{"role": "user", "content": ask["prompt"]}], "options": ask["options"]}
            rec["stage"] = "TextGenerate"
            r = await self.llm.post("/api/chat", json=body)
            if r.status_code >= 400:
                raise RuntimeError(f"Gemma could not answer: {r.text[:200]}")
            text = ((r.json().get("message") or {}).get("content") or "").strip()
            outputs[str(ask["output"])] = {"text": [text]}
        return outputs

    async def _picture(self, pid: str, job: dict) -> dict[str, Any]:
        """klein's picture from the picture server: its files loaded, the picture drawn, and the files let go
        of again whatever happened, so the card is free for the next song."""
        if not self.pictures:
            raise RuntimeError("pictures are not set up beside the yue2.cpp engine")
        rec = self.progress[pid]
        async with self._picture_lock:
            rec.update({"executing": True, "started": time.time(), "stage": "UNETLoader"})
            return await self._draw(pid, job, rec)

    async def _draw(self, pid: str, job: dict, rec: dict) -> dict[str, Any]:
        try:
            load = {"recipe": job["recipe"], "models": job["files"]}
            r = await self.pictures.post("/sdcpp/v1/models/load", json=load)
            if r.status_code == 400 and "unknown model" in r.text:
                # A file put in since the server last looked: it looks again, once.
                await self.pictures.post("/sdcpp/v1/models/refresh", timeout=10.0)
                r = await self.pictures.post("/sdcpp/v1/models/load", json=load)
            for _ in range(self.BUSY_TRIES):
                # Still drawing a picture this app no longer waits for (one cancelled before its id came back).
                if r.status_code < 400 or "model_busy" not in r.text:
                    break
                await asyncio.sleep(self.BUSY_WAIT)
                r = await self.pictures.post("/sdcpp/v1/models/load", json=load)
            if r.status_code >= 400:
                raise RuntimeError(f"the picture model did not load: {r.text[:200]}")
            r = await self.pictures.post("/sdcpp/v1/img_gen", json=job["body"])
            if r.status_code >= 400:
                raise RuntimeError(f"the picture was refused: {r.text[:200]}")
            job_id = r.json()["id"]
            self.server_ids[pid] = "picture:" + job_id
            rec["stage"] = "SamplerCustomAdvanced"
            while True:
                await asyncio.sleep(self.POLL)
                state = (await self.pictures.get(f"/sdcpp/v1/jobs/{job_id}", timeout=10.0)).json()
                preview = state.get("preview") or {}
                if preview.get("total_steps"):
                    rec.update({"value": preview.get("step"), "max": preview["total_steps"],
                                "frac": float(preview.get("step") or 0) / float(preview["total_steps"])})
                status = state.get("status")
                if status == "completed":
                    images = ((state.get("result") or {}).get("images") or [])
                    if not images:
                        raise RuntimeError("the picture server drew nothing")
                    path = self._scratch / f"{pid}.png"
                    path.write_bytes(base64.b64decode(images[0]["b64_json"]))
                    self.files[path.name] = path
                    rec["stage"] = "SaveImage"
                    return {str(job["output"]): {"images": [{"filename": path.name, "subfolder": "", "type": KIND}]}}
                if status in ("failed", "cancelled"):
                    raise RuntimeError(str(((state.get("error") or {}).get("message")) or status))
        finally:
            try:
                await self.pictures.post("/sdcpp/v1/models/unload", timeout=30.0)
            except Exception as exc:  # noqa: BLE001
                log.warning("the picture server did not let go of its model: %s", exc)

    async def _outputs(self, pid: str, job: dict, res: httpx.Response) -> dict[str, Any]:
        if job["kind"] in ("plan", "transcribe"):
            abc = (res.json() or {}).get("abc") or ""
            if job["kind"] == "plan" and (res.json() or {}).get("truncated"):
                log.info("yue2.cpp: the plan reached its token limit")
            return {str(job["output"]): {"text": [abc]}}
        if job["kind"] == "align":
            heard = forced_align.split_windows(np.frombuffer(res.content, dtype="<f4"), job["windows"])
            emission = forced_align.blend_windows(len(job["samples"]), job["windows"], heard)
            result = await asyncio.to_thread(forced_align.match_lyrics, job["samples"], emission, job["lyrics"])
            return {str(job["output"]): {"text": [json.dumps(result)]}}
        if job["kind"] == "separate":
            sources = dict(zip(job["sources"], np.split(np.frombuffer(res.content, dtype="<f4"), len(job["sources"]))))
            outputs = {}
            made = stems_from(sources, list(job["stems"].values()))
            for nid, stem in job["stems"].items():
                name, samples = f"{pid}-{stem}.flac", made[stem]
                await asyncio.to_thread(write_stem, samples, self._scratch / name)
                self.files[name] = self._scratch / name
                outputs[nid] = {"audio": [{"filename": name, "subfolder": "", "type": KIND}]}
            return outputs
        parts = split_tracks(res.content, res.headers.get("content-type", ""))
        audio = next((p for p in parts if p["type"].startswith("audio/")), None)
        if not audio:
            raise RuntimeError("the engine returned no audio")
        raw = self._scratch / f"{pid}.wav"
        raw.write_bytes(audio["data"])
        name = f"{pid}.wav"
        self.files[name] = raw
        self.progress[pid]["ceiling_db"] = job.get("ceiling_db", config.PEAK_CEILING_DB)
        return {str(job["output"]): {"audio": [{"filename": name, "subfolder": "", "type": KIND}]}}

    async def history(self, prompt_id: str) -> dict[str, Any] | None:
        return self.results.get(prompt_id)

    async def prompt_state(self, prompt_id: str) -> str | None:
        if prompt_id in self._tasks:
            return "running" if self.progress.get(prompt_id, {}).get("executing") else "pending"
        return "gone"

    async def cancel(self, prompt_id: str) -> None:
        server_id = self.server_ids.get(prompt_id)
        if server_id and server_id.startswith("picture:") and self.pictures:
            try:
                await self.pictures.post(f"/sdcpp/v1/jobs/{server_id.split(':', 1)[1]}/cancel", timeout=4.0)
            except Exception as exc:  # noqa: BLE001
                log.warning("could not cancel the picture %s: %s", prompt_id, exc)
            return
        if server_id and self.client:
            try:
                await self.client.post("/job", params={"id": server_id, "cancel": "1"}, timeout=4.0)
            except Exception as exc:  # noqa: BLE001
                log.warning("could not cancel %s on the engine: %s", prompt_id, exc)
        task = self._tasks.get(prompt_id)
        if task and not server_id:
            task.cancel()

    async def free(self) -> None:
        """Nothing to do: yue2.cpp lets go of the GPU after every job."""
        return

    async def interrupt(self) -> None:
        for pid in list(self._tasks):
            await self.cancel(pid)

    async def download(self, item: dict[str, Any], dest: Path) -> Path:
        src = self.files.pop(item.get("filename") or "", None)
        if not src or not src.is_file():
            raise RuntimeError("the render is no longer held for the app")
        if src.suffix in (".png", ".flac"):      # a picture or a stem: kept as it was made
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(src), str(dest))
            return dest
        pid = Path(item["filename"]).stem
        ceiling = float((self.progress.get(pid) or {}).get("ceiling_db", config.PEAK_CEILING_DB))
        dest.parent.mkdir(parents=True, exist_ok=True)
        partial = dest.with_name(dest.name + ".part" + dest.suffix)
        try:
            await asyncio.to_thread(level_to_flac, src, partial, ceiling)
            partial.replace(dest)
        except BaseException:
            partial.unlink(missing_ok=True)
            raise
        finally:
            src.unlink(missing_ok=True)
        return dest

    async def piece(self, prompt_id: str, item: dict[str, Any]) -> bytes:
        """A piece of a song being written, its peaks turned down as the finished take's are."""
        assert self.client
        r = await self.client.get("/job", params={"id": self.server_ids[prompt_id], "piece": item["n"]})
        r.raise_for_status()
        ceiling = float((self.progress.get(prompt_id) or {}).get("ceiling_db", config.PEAK_CEILING_DB))

        def levelled() -> bytes:
            src, dest = (self._scratch / f"{prompt_id}-{item['n']}.{end}" for end in ("piece", "wav"))
            try:
                src.write_bytes(r.content)
                level_to_flac(src, dest, ceiling)
                return dest.read_bytes()
            finally:
                src.unlink(missing_ok=True)
                dest.unlink(missing_ok=True)

        return await asyncio.to_thread(levelled)

    def forget(self, prompt_id: str) -> None:
        super().forget(prompt_id)
        self.results.pop(prompt_id, None)
        self.server_ids.pop(prompt_id, None)

    # ---------- the log ----------
    async def _log_loop(self) -> None:
        """Read the server's log as it is written: progress for the job it is on, its errors,
        out-of-memory, and the lines worth keeping in the app's log."""
        while True:
            try:
                assert self.client
                async with self.client.stream("GET", "/logs", timeout=httpx.Timeout(None, connect=4.0)) as r:
                    r.raise_for_status()
                    async for line in r.aiter_lines():
                        if line.startswith("data: "):
                            self._handle_log(line[6:])
            except asyncio.CancelledError:
                raise
            except Exception as exc:  # noqa: BLE001
                log.debug("engine log stream unavailable: %s", exc)
            await asyncio.sleep(3)

    def _active(self) -> dict[str, Any] | None:
        """The progress record of the job the server says it is on."""
        if not self._current_server_job:
            return None
        for pid, server_id in self.server_ids.items():
            if server_id == self._current_server_job and pid in self._tasks:
                return self.progress.get(pid)
        return None

    def _handle_log(self, text: str) -> None:
        line = text.strip()
        if not line:
            return
        started = JOB_START.match(line)
        if started:
            self._current_server_job = started.group(1)
            rec = self._active()
            if rec is not None:
                rec["executing"] = True
                rec["started"] = time.time()
                rec["stage"] = rec["stages"][0]
        rec = self._active()
        if rec is not None:
            for pattern, stage in STEP_LINES:
                step = pattern.match(line)
                if step and stage in rec["stages"]:
                    value, total = int(step.group(1)), int(step.group(2))
                    rec.update({"stage": stage, "value": value, "max": total,
                                "frac": value / total if total else 0.0})
                    break
            fatal = FATAL.search(line)
            if fatal:
                rec["error"] = fatal.group(1)[:300]
        if OUT_OF_MEMORY.search(line) or "out of memory" in line.lower():
            self.oom_at = time.time()
        if not NOISY.match(line):
            logging_setup.log_engine_entry(line)


def cpp_model_label(model: str) -> str:
    """How the model file reads in About: its precision."""
    found = re.search(r"-(BF16|F16|Q8_0|Q6_K|Q5_K_M|Q4_K_M)\.gguf$", model, re.I)
    quant = found.group(1).upper() if found else model
    return {"BF16": "Full quality (BF16)", "Q8_0": "Near full quality (Q8)", "Q6_K": "Smaller (Q6)",
            "Q5_K_M": "Smallest (Q5)"}.get(quant, quant) + ", yue2.cpp"


def make_engine(url: str, kind: str) -> Engine:
    """The client for the engine this install runs."""
    return CppEngine(url, config.GEMMA_URL, config.GEMMA_MODEL, config.PICTURES_URL) if kind == KIND else Engine(url)


def describe(engine: Engine) -> dict[str, Any]:
    """Which engine, for the page: its kind and name, so it can say what needs the other one."""
    kind = getattr(engine, "kind", "comfyui")
    return {"kind": kind, "name": getattr(engine, "name", "ComfyUI")}


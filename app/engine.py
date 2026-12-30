"""ComfyUI engine client for Yeufonic.

The engine owns the GPU. This module only speaks HTTP and WebSocket to it.
"""
from __future__ import annotations

import asyncio
import copy
import json
import logging
import re
import time
import uuid
import collections
from pathlib import Path
from typing import Any

import httpx

from . import config, logging_setup
from .winfiles import replace_file

# The engine's own words when the GPU runs out: CUDA's error, Metal's on a Mac, torch's
# exception, and ComfyUI's note as it gives up. Not its "Ran out of memory when regular VAE
# encoding, retrying with tiled VAE encoding", which it recovers from by itself.
OUT_OF_MEMORY = re.compile(r"CUDA error: out of memory|CUDA out of memory|MPS backend out of memory"
                           r"|OutOfMemoryError|Got an OOM")

log = logging.getLogger("yue2.engine")

# How often the engine's checkpoints and LoRAs are read again. A model file added or
# removed by hand is otherwise invisible until the app restarts.
OPTIONS_EVERY = 300

STAGE_LABELS = {
    "LoadAudio": "Loading source",
    "AudioEncoderLoader": "Loading transcriber",
    "SheetSage2AudioToABC": "Transcribing melody and chords",
    "CheckpointLoaderSimple": "Loading model",
    "YuE2GenerateABC": "Writing the score plan",
    "YuE2GenerateABCHarmony": "Writing the score plan",
    "YuE2GenerateMusic": "Writing the song",
    "Yue2GenerateMusicEarly": "Writing the song",
    "EmptyYuE2LatentAudio": "Preparing the render",
    "ConditioningZeroOut": "Preparing the render",
    "KSampler": "Rendering audio",
    "Yue2KSampler": "Rendering audio",
    "VAEDecodeAudio": "Decoding audio",
    "VAEDecodeAudioTiled": "Decoding audio",
    "Yue2VAEDecodeAudioTiled": "Decoding audio",
    "Yue2PeakGuard": "Levelling",
    "SaveAudioAdvanced": "Saving",
    "CLIPLoader": "Loading the lyric writer",
    "TextGenerate": "Writing lyrics",
    "LoraLoader": "Loading the instrumental adapter",
    "YuE2TrainerDatasetFolder": "Scanning training songs",
    "YuE2TrainerEncodeDataset": "Encoding latents & transcribing",
    "YuE2TrainerRegularizationScores": "Generating regularization scores",
    "YuE2TrainerPlannerLoRA": "Training planner LoRA (composition)",
    "YuE2TrainerAcousticLoRA": "Training acoustic LoRA (timbre)",
    "YuE2TrainerSaveLoRA": "Saving trained LoRA",
    "YuE2TrainerMergeLoRA": "Merging LoRA adapters",
    "FSAudioDatasetBuilder": "Building dataset & tokens",
    "FSAudioArtistTrainer": "Training artist LoRA (dual-branch)",
    "YuE2TrainingDataset": "Reading the songs",
    "YuE2LoRATrainer": "Training the LoRA",
}

# Weights drive the progress bar.
STAGE_WEIGHT = {
    "LoadAudio": 1,
    "AudioEncoderLoader": 1,
    "SheetSage2AudioToABC": 12,
    "CheckpointLoaderSimple": 3,
    "YuE2GenerateABC": 16,
    "YuE2GenerateABCHarmony": 16,
    "YuE2GenerateMusic": 22,
    "Yue2GenerateMusicEarly": 22,
    # Training: dataset scanning and encoding, regularization, planner AR and acoustic flow.
    "YuE2TrainerDatasetFolder": 1,
    "YuE2TrainerEncodeDataset": 15,
    "YuE2TrainerRegularizationScores": 5,
    "YuE2TrainerPlannerLoRA": 40,
    "YuE2TrainerAcousticLoRA": 40,
    "YuE2TrainerSaveLoRA": 1,
    "YuE2TrainerMergeLoRA": 1,
    "FSAudioDatasetBuilder": 5,
    "FSAudioArtistTrainer": 95,
    "YuE2TrainingDataset": 1,
    "YuE2LoRATrainer": 99,
    "EmptyYuE2LatentAudio": 1,
    "ConditioningZeroOut": 1,
    "KSampler": 48,
    "Yue2KSampler": 48,
    "VAEDecodeAudio": 8,
    "VAEDecodeAudioTiled": 8,
    "Yue2VAEDecodeAudioTiled": 8,
    "SaveAudioAdvanced": 3,
    "CLIPLoader": 2,
    "TextGenerate": 20,
    "LoraLoader": 1,
}

TEMPLATE_DIR = Path(__file__).parent / "templates"
TEMPLATE_NAMES = ("transcribe.json", "render.json", "song_plan.json")
_TEMPLATES = {name: json.loads((TEMPLATE_DIR / name).read_text(encoding="utf-8")) for name in TEMPLATE_NAMES}


# Written by the engine image's start script when the driver is too old for its PyTorch (engine/start.py), and taken
# away again when it starts.
START_NOTE = "yeufonic/engine-start.json"


def start_problem() -> dict[str, Any] | None:
    """Why the engine's container did not start ComfyUI, from its start script's note: asked only while the engine
    is offline, since a note left behind by an engine that has since started means nothing."""
    if not config.ENGINE_OUTPUT_DIR:
        return None
    try:
        note = json.loads((config.ENGINE_OUTPUT_DIR / START_NOTE).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    return note if isinstance(note, dict) and note.get("message") else None


def engine_build(stats: dict[str, Any] | None) -> dict[str, Any] | None:
    """The engine's PyTorch and the CUDA it was built for, from /system_stats ("2.9.1+cu130" is 2.9.1 and CUDA 13.0).
    A build with no CUDA (a Mac's) has cuda None."""
    version = str(((stats or {}).get("system") or {}).get("pytorch_version") or "")
    if not version:
        return None
    torch, _, local = version.partition("+")
    cuda = re.fullmatch(r"cu(\d+)(\d)", local)
    return {"torch": torch, "cuda": f"{cuda.group(1)}.{cuda.group(2)}" if cuda else None}


def model_slow(built: dict[str, Any] | None) -> bool:
    """The low-memory model on an engine built for CUDA 12, where ComfyUI has no fast kernels for it."""
    cuda = (built or {}).get("cuda")
    return bool(cuda) and int(cuda.split(".")[0]) < 13 and config.CHECKPOINT == config.CHECKPOINT_INT8


def load_template(name: str) -> dict[str, Any]:
    """A fresh copy of a graph template, read from disk once at import."""
    return copy.deepcopy(_TEMPLATES[name])


def combo_options(info: dict[str, Any], node: str, field: str) -> list[str]:
    """ComfyUI lists combo choices in two shapes. Accept both."""
    spec = info.get(node, {}).get("input", {}).get("required", {}).get(field)
    if not isinstance(spec, list) or not spec:
        return []
    if len(spec) > 1 and isinstance(spec[1], dict) and "options" in spec[1]:
        return list(spec[1]["options"])
    first = spec[0]
    if isinstance(first, (list, tuple)):
        return list(first)
    return []


# What a queued graph is, from the nodes in it.  First match wins.
JOB_KINDS = [
    ("YuE2TrainerAcousticLoRA", "train"),
    ("YuE2TrainerPlannerLoRA", "train"),
    ("FSAudioArtistTrainer", "train"),
    ("YuE2GenerateMusic", "render"),
    ("Yue2GenerateMusicEarly", "render"),
    ("YuE2GenerateABCHarmony", "plan"),
    ("YuE2GenerateABC", "plan"),
    ("SheetSage2AudioToABC", "transcribe"),
    ("Yue2Separate", "separate"),
    ("Yue2Hear", "hear"),
    ("Yue2Align", "align"),
    ("YeufonicSaveClip", "animate"),
    ("TextGenerate", "text"),
]
APP_CLIENT_PREFIX = "yeufonic-"


def job_kind(classes: set[str] | list[str]) -> str:
    for class_type, kind in JOB_KINDS:
        if class_type in classes:
            return kind
    return "other"


def queue_items(raw: dict[str, Any], running_since: dict[str, float], now: float) -> list[dict[str, Any]]:
    """The engine's queue, running first, then waiting in the order it will run.
    `running_since` remembers when each prompt was first seen running; the engine does
    not say, and a prompt that is gone from the queue is dropped from it."""
    items = []
    for state, key in (("running", "queue_running"), ("pending", "queue_pending")):
        for entry in sorted(raw.get(key, []), key=lambda e: e[0]):
            prompt_id = entry[1]
            graph = entry[2] if len(entry) > 2 and isinstance(entry[2], dict) else {}
            extra = entry[3] if len(entry) > 3 and isinstance(entry[3], dict) else {}
            client = str(extra.get("client_id") or "")
            created = extra.get("create_time")
            if state == "running":
                running_since.setdefault(prompt_id, now)
            items.append({
                "prompt_id": prompt_id,
                "state": state,
                "kind": job_kind({node.get("class_type") for node in graph.values() if isinstance(node, dict)}),
                "client": client[:40],
                "mine": client.startswith(APP_CLIENT_PREFIX),
                "queued_at": created / 1000 if isinstance(created, (int, float)) else None,
                "running_since": running_since.get(prompt_id) if state == "running" else None,
            })
    live = {item["prompt_id"] for item in items}
    for prompt_id in list(running_since):
        if prompt_id not in live:
            del running_since[prompt_id]
    return items


def stage_label(class_type: str) -> str:
    return STAGE_LABELS.get(class_type, class_type)


def _progress_for(stages: list[str], done_class: str | None, frac: float) -> float:
    total = sum(STAGE_WEIGHT.get(s, 1) for s in stages) or 1
    acc = 0.0
    for name in stages:
        w = STAGE_WEIGHT.get(name, 1)
        if name == done_class:
            acc += w * max(0.0, min(1.0, frac))
            break
        acc += w
    return max(0.0, min(1.0, acc / total))


# The trainer's own messages that are worth keeping in the log.  Its per-song
# "Tokenizing" and "Transcribing score" stages would add two lines a song.
_QUIET_STAGES = {"Tokenizing", "Transcribing score"}
TRAIN_LOG_EVERY = 25


def _log_training(rec: dict[str, Any], data: dict[str, Any]) -> None:
    """Write the trainer's progress to the app log: its stages, how many songs reached
    the Planner, the evaluations, and the loss and KL every TRAIN_LOG_EVERY steps."""
    stage, detail = data.get("stage"), data.get("detail") or ""
    if stage and stage not in _QUIET_STAGES and (stage, detail) != rec.get("train_logged"):
        rec["train_logged"] = (stage, detail)
        log.info("Training: %s%s", stage, f": {detail}" if detail else "")
        songs = re.match(r"(\d+) songs", detail)
        if stage == "Done" and songs:
            rec["train_songs"] = int(songs.group(1))
        kept = re.match(r"(\d+) artist /", detail)
        if kept and rec.get("train_songs") and int(kept.group(1)) < rec["train_songs"]:
            left = rec["train_songs"] - int(kept.group(1))
            log.warning("Training: %d of %d songs were too long for the Planner's context and were "
                        "left out of its training (see TRAIN_MAX_TOKENS and TRAIN_MAX_MINUTES)",
                        left, rec["train_songs"])
    step = data.get("step")
    if step is None:
        return
    evals = data.get("evals")
    if evals:
        log.info("Training step %s evaluation: %s", step,
                 ", ".join(f"{name} {value:.3f}" for name, value in evals.items()))
    elif "loss" in data and step % TRAIN_LOG_EVERY == 0:
        log.info("Training step %s/%s: loss %.3f, KL %.4f, decoder loss %.3f", step, data.get("total"),
                 data["loss"], data.get("kl") or 0.0, data.get("decoder_loss") or 0.0)


class Engine:
    # Which engine this is: ComfyUI here, yue2.cpp in engine_cpp.py.
    kind = "comfyui"
    name = "ComfyUI"

    def __init__(self, url: str) -> None:
        self.url = url.rstrip("/")
        self.client: httpx.AsyncClient | None = None
        # Unique per process: ComfyUI sends progress only to the client that
        # submitted, so two apps on one engine must not share an id.
        self.client_id = f"yeufonic-{uuid.uuid4().hex[:8]}"
        self._ws_task: asyncio.Task | None = None
        # prompt_id -> progress record
        self.progress: dict[str, dict[str, Any]] = {}
        # graph node id -> class_type, per prompt
        self.graphs: dict[str, dict[str, str]] = {}
        self.online = False
        self.last_error: str | None = None
        self.last_contact = 0.0
        self.created = time.time()
        # When the engine last logged running out of GPU memory, and last stopped
        # answering: a job it lost since then was lost to that.
        self.oom_at = 0.0
        self.offline_at = 0.0
        # A job whose thread died while the engine stayed up: it still lists the job as
        # running, and runs nothing else, until it is restarted.
        self.stuck_on: str | None = None
        self.options: dict[str, Any] = {"checkpoints": [], "audio_encoders": [], "harmony": False, "lyrics": False,
                                        "instrumental": False, "trainer": False}
        self.options_loaded = False
        self._options_task: asyncio.Task[None] | None = None
        self.compat: dict[str, Any] = {"ok": False, "missing": [], "notes": []}
        # Refreshed by the keeper, so page polls never wait on the engine.
        self.stats: dict[str, Any] | None = None
        self.gpu_utilization: int | None = None
        self.queue_counts = {"running": 0, "pending": 0}
        self.queue: list[dict[str, Any]] = []
        self._running_since: dict[str, float] = {}
        self._seen_engine_logs: collections.deque[tuple[Any, Any]] = collections.deque(maxlen=2000)
        self._seen_engine_logs_set: set[tuple[Any, Any]] = set()
        self._ws_connected = False

    # How long an engine that has not answered yet counts as starting rather than
    # offline.  The Windows launcher gives ComfyUI as long before it gives up.
    START_GRACE = 600.0
    # How long an engine that takes the connection but is too slow to answer still counts
    # as online: loading several gigabytes of models holds its web server up for many
    # seconds (longer on a Mac), and that is a busy engine, not a stopped one.
    SLOW_GRACE = 90.0

    @property
    def starting(self) -> bool:
        """Not answered once since the app started, and still within the time an
        engine takes to start.  The app can be up first: the Windows launcher opens the
        page as soon as the app answers, and Docker starts both together."""
        return not self.online and not self.last_contact and time.time() - self.created < self.START_GRACE

    # ---------- lifecycle ----------
    async def start(self) -> None:
        """Never raises.  An engine that is still starting, or asleep in the split
        setup, is picked up by the keeper when it answers."""
        self.client = httpx.AsyncClient(base_url=self.url, timeout=httpx.Timeout(30.0, connect=4.0))
        self._ws_task = asyncio.create_task(self._ws_loop())
        self._options_task = asyncio.create_task(self._options_loop())
        await self.refresh_status()
        if self.online:
            try:
                await self.refresh_options()
            except Exception as exc:  # noqa: BLE001
                log.warning("engine options not read at startup: %s", exc)

    async def close(self) -> None:
        if self._options_task:
            self._options_task.cancel()
        if self._ws_task:
            self._ws_task.cancel()
        if self.client:
            await self.client.aclose()

    # ---------- status ----------
    def _contact(self) -> None:
        self.online = True
        self.last_error = None
        self.last_contact = time.time()

    async def refresh_status(self) -> None:
        assert self.client
        try:
            stats = await self.client.get("/system_stats", timeout=4.0)
            stats.raise_for_status()
            queue = await self.client.get("/queue", timeout=4.0)
            queue.raise_for_status()
        except Exception as exc:  # noqa: BLE001
            if (isinstance(exc, httpx.ReadTimeout) and self.online
                    and time.time() - self.last_contact < self.SLOW_GRACE):
                return  # busy: the last answer and the queue stand until it answers again
            if self.online:
                self.offline_at = time.time()
            self.online = False
            self.last_error = str(exc) or exc.__class__.__name__
            self.stats = None
            self.queue = []
            return
        self._contact()
        self.stats = stats.json()
        try:
            gpu_res = await self.client.get("/yeufonic/gpu_stats", timeout=2.0)
            if gpu_res.status_code == 200:
                self.gpu_utilization = gpu_res.json().get("utilization")
        except Exception:
            pass
        raw = queue.json()
        # Restarted: the dead job is no longer listed, and the engine runs jobs again.
        if self.stuck_on and self.stuck_on not in {item[1] for item in raw.get("queue_running", []) if len(item) > 1}:
            log.info("the engine no longer lists job %s, so it has been restarted", self.stuck_on)
            self.stuck_on = None
        self.queue_counts = {"running": len(raw.get("queue_running", [])), "pending": len(raw.get("queue_pending", []))}
        self.queue = queue_items(raw, self._running_since, time.time())
        if not self._ws_connected:
            try:
                raw_logs = await self.client.get("/internal/logs/raw", timeout=2.0)
                if raw_logs.status_code == 200:
                    self._ingest_engine_entries(raw_logs.json().get("entries") or [])
            except Exception:
                pass

    def _ingest_engine_entries(self, entries: list[dict[str, Any]]) -> None:
        for entry in entries:
            t = entry.get("t")
            m = entry.get("m")
            if not m:
                continue
            key = (t, m)
            if key in self._seen_engine_logs_set:
                continue
            if len(self._seen_engine_logs) >= 2000:
                old = self._seen_engine_logs.popleft()
                self._seen_engine_logs_set.discard(old)
            self._seen_engine_logs.append(key)
            self._seen_engine_logs_set.add(key)
            if OUT_OF_MEMORY.search(str(m)):
                self.oom_at = time.time()
            logging_setup.log_engine_entry(m, timestamp=t)

    async def _subscribe_logs(self) -> None:
        if not self.client:
            return
        try:
            r = await self.client.get("/internal/logs/raw", timeout=4.0)
            if r.status_code == 200:
                self._ingest_engine_entries(r.json().get("entries") or [])
            await self.client.patch("/internal/logs/subscribe", json={"clientId": self.client_id, "enabled": True}, timeout=4.0)
        except Exception as exc:  # noqa: BLE001
            log.debug("engine log subscription: %s", exc)

    @property
    def shares_memory(self) -> bool:
        """The engine's GPU is the computer's own memory: Apple silicon, through Metal."""
        return ((self.gpu() or {}).get("name") or "").lower() == "mps"

    def gpu(self) -> dict[str, Any] | None:
        try:
            device = (self.stats or {})["devices"][0]
        except (KeyError, IndexError, TypeError):
            return None
        # torch_vram_total is what the engine itself holds, which it lets go of before
        # training: the rest of what is not free is someone else's.
        system = (self.stats or {}).get("system") or {}
        out: dict[str, Any] = {
            "name": device.get("name"),
            "vram_total": device.get("vram_total"),
            "vram_free": device.get("vram_free"),
            "engine_vram": device.get("torch_vram_total") or 0,
            "utilization": self.gpu_utilization,
        }
        if system.get("ram_total") is not None:
            out["ram_total"] = system.get("ram_total")
        if system.get("ram_free") is not None:
            out["ram_free"] = system.get("ram_free")
        return out

    async def refresh_options(self) -> None:
        """Read node schemas, then check every node our templates need.  The schema
        document is large, so this runs at startup and when the engine comes back."""
        assert self.client
        r = await self.client.get("/object_info")
        r.raise_for_status()
        info = r.json()
        checkpoints = combo_options(info, "CheckpointLoaderSimple", "ckpt_name")
        encoders = combo_options(info, "AudioEncoderLoader", "audio_encoder_name")
        # The harmony node is optional: plans without it use the stock planner.
        text_models = combo_options(info, "CLIPLoader", "clip_name")
        unets = combo_options(info, "UNETLoader", "unet_name")
        vaes = combo_options(info, "VAELoader", "vae_name")
        upscalers = combo_options(info, "LatentUpscaleModelLoader", "model_name")
        picture_pair = config.choose_picture_files(unets, text_models)
        klein_parts = (config.PICTURE_VAE in vaes
                       and all(n in info for n in ("EmptyFlux2LatentImage", "Flux2Scheduler",
                                                   "SamplerCustomAdvanced", "CFGGuider")))
        # Each klein whose model and text encoder are both here: the 4B chosen at install, the 9B and FLUX 3 put in by
        # hand.  FLUX 3 needs a ComfyUI that knows it (its text encoder type) and the plain sampler it is drawn with.
        flux3_parts = klein_parts and "flux3" in combo_options(info, "CLIPLoader", "type") and "KSampler" in info
        # FIBO 2.0 the same way, with its own prompt node; its turbo add-on is looked for beside the style LoRAs.
        fibo2_parts = (klein_parts and "fibo2" in combo_options(info, "CLIPLoader", "type")
                       and all(n in info for n in ("KSampler", "TextEncodeFibo2", "LoraLoaderModelOnly")))
        klein = {size: list(pair) for size, pair, parts in (
            ("4b", config.installed_picture_pair(config.PICTURE_PAIRS, unets, text_models), klein_parts),
            ("9b", config.installed_picture_pair(config.PICTURE_PAIRS_9B, unets, text_models), klein_parts),
            ("flux3", config.installed_picture_pair(config.PICTURE_PAIRS_FLUX3, unets, text_models), flux3_parts),
            ("fibo2", config.installed_picture_pair(config.PICTURE_PAIRS_FIBO2, unets, text_models), fibo2_parts))
            if pair and parts}
        loras = combo_options(info, "LoraLoader", "lora_name")
        # All 5 LTX-2.5 files and required ComfyUI nodes must be present so a partial install never crashes mid-render.
        ltx_required_files = [
            ("ltx-2.5-22b-distilled-transformer-comfy-int8-convrot.safetensors", unets),
            ("gemma4-12b-with-proj-ltx-2.5-comfy-int8-convrot.safetensors", text_models),
            ("ltx-2.5-video-vae-bf16.safetensors", vaes),
            ("ltx-2.5-audio-vae-bf16.safetensors", vaes),
            ("ltx-2.5-latent-spatial-upscaler-x2-bf16-1.0.safetensors", upscalers),
        ]
        ltx_missing = [fname for fname, pool in ltx_required_files if fname not in pool]
        ltx_nodes_ok = all(n in info for n in ("LTXVAudioVAEEncode", "LTXVDualCFGGuider",
                                               "LTXVLatentUpsampler", "YeufonicSaveClip"))
        self.options = {"checkpoints": checkpoints, "audio_encoders": encoders,
                        "harmony": "YuE2GenerateABCHarmony" in info,
                        # A harmony node from before it could hold a recorded tune in the plan ignores the tune.
                        "hook": "hook_body" in (((info.get("YuE2GenerateABCHarmony") or {}).get("input") or {}).get("optional") or {}),
                        # And one from before it could keep a time signature lets the planner change it.
                        "hold_meter": "hold_meter" in (((info.get("YuE2GenerateABCHarmony") or {}).get("input") or {}).get("optional") or {}),
                        "guard": "guard" in (((info.get("YuE2GenerateABCHarmony") or {}).get("input") or {}).get("optional") or {}),
                        # A ComfyUI from before 2026-10 has no guidance input on its music node (Follow the style).
                        "cfg": "cfg_scale" in (((info.get("YuE2GenerateMusic") or {}).get("input") or {}).get("optional") or {}),
                        # Optional too: an engine from before it saves renders as they were.
                        "peak_guard": "Yue2PeakGuard" in info,
                        # The tiled audio decode without ComfyUI's slow tile blending; without it, ComfyUI's own.
                        "quick_vae": "Yue2VAEDecodeAudioTiled" in info,
                        # A song's opening sent as sound while the rest is written ("Play while rendering").
                        "early": "Yue2GenerateMusicEarly" in info and "Yue2KSampler" in info,
                        # And a whole song made to begin as the short pass it is made from did.
                        "opening": "opening_seconds" in (((info.get("Yue2GenerateMusicEarly") or {}).get("input") or {}).get("optional") or {}),
                        # And this one: an engine built without Demucs leaves separation to the app's CPU.
                        "separate": "Yue2Separate" in info,
                        "separate_models": list(combo_options(info, "Yue2Separate", "model")),
                        "hear": "Yue2Hear" in info,
                        "align": "Yue2Align" in info,
                        "save_clip": "YeufonicSaveClip" in info,
                        "cond_cache": "YeufonicSaveCond" in info and "YeufonicLoadCond" in info,
                        "ltx_latent_cache": "YeufonicSaveLatent" in info and "YeufonicLoadLatent" in info,
                        "ltx_clip_frames": "YeufonicLoadClipFrames" in info,
                        "ltx_guide": "LTXVAddLatentGuide" in info and "LTXVCropGuides" in info,
                        # The video model (LTX-2.5) for music videos: all 5 model files and nodes are ready.
                        "ltx": (not ltx_missing and ltx_nodes_ok),
                        "ltx_missing": ltx_missing,
                        # Lyrics are optional: without Gemma or the node, the button is greyed out.
                        "lyrics": "TextGenerate" in info and config.LYRICS_MODEL in text_models,
                        "instrumental": config.INSTRUMENTAL_LORA in loras,
                        "realaudio": config.REAL_AUDIO_LORA in loras,
                        # An engine built with WITH_TRAINER=0 has no trainer, so the
                        # app can tell whether training is there to offer at all.
                        "trainer": any(n in info for n in ("YuE2TrainerAcousticLoRA", "YuE2TrainerPlannerLoRA")),
                        # Take pictures drawn here: klein (FLUX.2 4B or 9B, FLUX 3, FIBO 2.0) and its parts, and the nodes for them.
                        "pictures": bool(klein),
                        "klein": klein,
                        "flux2_ref": ("ReferenceLatent" in info) and any(k in klein for k in ("9b", "4b")),
                        # FIBO 2.0's turbo add-on: with it FIBO draws in a few steps, without it at Dev's own fifty.
                        "fibo2_turbo": config.PICTURE_FIBO2_TURBO in combo_options(info, "LoraLoaderModelOnly", "lora_name"),
                        "loras": loras}

        # Which size of the model is installed decides which one the graphs ask for, and the same for klein.
        config.CHECKPOINT = config.choose_checkpoint(checkpoints)
        config.PICTURE_MODEL, config.PICTURE_TEXT = picture_pair

        needed = set()
        for graph in _TEMPLATES.values():
            needed |= {node["class_type"] for node in graph.values()}
        missing = sorted(n for n in needed if n not in info)
        notes = []
        if "sheetsage2_bf16.safetensors" not in encoders:
            notes.append("SheetSage2 audio encoder is not visible to ComfyUI.")
        if config.CHECKPOINT not in checkpoints:
            notes.append(f"The YuE2 model {config.CHECKPOINT} is not visible to ComfyUI. Run scripts/fetch-models.sh "
                         "(or, for the smaller model, scripts/fetch-models.sh --int8).")
        self.compat = {"ok": not missing and not notes, "missing": missing, "notes": notes}
        self.options_loaded = True

    # ---------- jobs ----------
    async def upload(self, filename: str, data: bytes) -> dict[str, Any]:
        assert self.client
        files = {"image": (filename, data, "application/octet-stream")}
        form = {"type": "input", "overwrite": "true", "subfolder": ""}
        r = await self.client.post("/upload/image", files=files, data=form)
        r.raise_for_status()
        self._contact()
        return r.json()

    async def submit(self, graph: dict[str, Any]) -> str:
        assert self.client
        payload = {"prompt": graph, "client_id": self.client_id}
        r = await self.client.post("/prompt", json=payload)
        if r.status_code >= 400:
            if "missing_node_type" in r.text and "YuE2Trainer" in r.text:
                raise RuntimeError(
                    "the engine image does not have the YuE2 Trainer node pack yet. "
                    "Rebuild the engine image (docker compose build engine) and restart."
                )
            raise RuntimeError(f"engine rejected the job: {r.text[:400]}")
        self._contact()
        pid = r.json()["prompt_id"]
        self.graphs[pid] = {nid: node["class_type"] for nid, node in graph.items()}
        self.progress[pid] = {"stage": None, "frac": 0.0, "value": None, "max": None,
                              "started": time.time(), "executing": False}
        return pid

    async def history(self, prompt_id: str) -> dict[str, Any] | None:
        assert self.client
        r = await self.client.get(f"/history/{prompt_id}")
        r.raise_for_status()
        self._contact()
        return r.json().get(prompt_id)

    async def prompt_state(self, prompt_id: str) -> str | None:
        """'running', 'pending' or 'gone' from the engine's queue; None if it did not answer."""
        assert self.client
        try:
            r = await self.client.get("/queue", timeout=4.0)
            r.raise_for_status()
        except Exception:  # noqa: BLE001
            return None
        self._contact()
        raw = r.json()
        if any(item[1] == prompt_id for item in raw.get("queue_running", [])):
            return "running"
        if any(item[1] == prompt_id for item in raw.get("queue_pending", [])):
            return "pending"
        return "gone"

    def pieces(self, prompt_id: str) -> list[dict[str, Any]]:
        """The parts of a song the engine has made into sound while still writing it (early.py), in order."""
        return list((self.progress.get(prompt_id) or {}).get("pieces") or [])

    async def piece(self, prompt_id: str, item: dict[str, Any]) -> bytes:
        """One of them, as a WAV."""
        assert self.client
        r = await self.client.get("/view", params={k: item.get(k, "") for k in ("filename", "subfolder", "type")})
        r.raise_for_status()
        return r.content

    def has_started(self, prompt_id: str) -> bool:
        return bool((self.progress.get(prompt_id) or {}).get("executing"))

    async def cancel(self, prompt_id: str) -> None:
        """Take a prompt out of the engine's queue, or stop it if it is running."""
        assert self.client
        try:
            await self.client.post("/queue", json={"delete": [prompt_id]}, timeout=4.0)
            await self.client.post("/interrupt", json={"prompt_id": prompt_id}, timeout=4.0)
        except Exception as exc:  # noqa: BLE001
            log.warning("could not cancel %s on the engine: %s", prompt_id, exc)

    async def free(self) -> None:
        """Unload every model the engine holds, so a job that needs the whole card, such
        as training, starts with it.  Best effort: the job runs whether this worked or not."""
        if not self.client:
            return
        try:
            await self.client.post("/free", json={"unload_models": True, "free_memory": True}, timeout=10.0)
            await asyncio.sleep(0.3)
            await self.refresh_status()
            log.info("asked the engine to unload its models")
        except Exception as exc:  # noqa: BLE001
            log.warning("could not ask the engine to unload its models: %s", exc)

    async def interrupt(self) -> None:
        assert self.client
        await self.client.post("/interrupt")

    async def download(self, item: dict[str, Any], dest: Path) -> Path:
        assert self.client
        params = {"filename": item["filename"], "subfolder": item.get("subfolder", ""), "type": item.get("type", "output")}
        dest.parent.mkdir(parents=True, exist_ok=True)
        partial = dest.with_name(dest.name + ".part")
        try:
            async with self.client.stream("GET", "/view", params=params) as r:
                r.raise_for_status()
                with partial.open("wb") as fh:
                    async for chunk in r.aiter_bytes(1 << 16):
                        fh.write(chunk)
            replace_file(partial, dest)
        except BaseException:
            partial.unlink(missing_ok=True)
            raise
        return dest

    # ---------- progress ----------
    def snapshot(self, prompt_id: str | None) -> dict[str, Any]:
        rec = self.progress.get(prompt_id or "")
        if not rec:
            return {"stage": None, "label": None, "progress": 0.0, "value": None, "max": None, "elapsed": 0}
        stages = list(rec.get("stages") or [])
        frac = rec.get("frac") or 0.0
        overall = _progress_for(stages, rec.get("stage"), frac) if stages else 0.0
        # Starting the last node means the work is done — unless that node counts its
        # own way through, as the trainer does for an hour.  Then it is followed.
        if rec.get("stage") and stages and rec["stage"] == stages[-1] and not rec.get("max"):
            overall = 1.0
        return {
            "stage": rec.get("stage"),
            "label": stage_label(rec["stage"]) if rec.get("stage") else None,
            "progress": round(overall, 4),
            "value": rec.get("value"),
            "max": rec.get("max"),
            "elapsed": round(time.time() - rec.get("started", time.time()), 1),
        }

    def failure(self, prompt_id: str) -> str | None:
        """The error the engine sent for this job, if it sent one."""
        return (self.progress.get(prompt_id) or {}).get("error")

    def forget(self, prompt_id: str) -> None:
        self.progress.pop(prompt_id, None)
        self.graphs.pop(prompt_id, None)

    async def _options_loop(self) -> None:
        """Look at the engine's lists again, now and then.

        They are read once at start-up: a LoRA put into models/loras, or taken out,
        went unnoticed until the app was restarted.  Five minutes is often enough
        for a model file that changes by hand, and one request costs nothing."""
        while True:
            await asyncio.sleep(OPTIONS_EVERY)
            if not self.online:
                continue
            try:
                await self.refresh_options()
            except Exception as exc:  # noqa: BLE001
                log.debug("engine options not re-read: %s", exc)

    async def _ws_loop(self) -> None:
        import websockets

        ws_url = self.url.replace("http://", "ws://").replace("https://", "wss://") + f"/ws?clientId={self.client_id}"
        while True:
            try:
                # Liveness comes from the protocol pings.  An idle engine sends
                # nothing, and that is not a dropped connection.
                async with websockets.connect(ws_url, open_timeout=10, ping_interval=20, ping_timeout=20, max_size=None) as ws:
                    log.info("engine websocket connected")
                    self._ws_connected = True
                    await self._subscribe_logs()
                    async for raw in ws:
                        if isinstance(raw, bytes):
                            continue
                        self._handle_ws(json.loads(raw))
            except asyncio.CancelledError:
                self._ws_connected = False
                raise
            except Exception as exc:  # noqa: BLE001
                self._ws_connected = False
                log.debug("engine websocket unavailable: %s", exc)
            else:
                self._ws_connected = False
            await asyncio.sleep(3)

    def _handle_ws(self, msg: dict[str, Any]) -> None:
        kind = msg.get("type")
        data = msg.get("data") or {}
        if kind == "logs":
            self._ingest_engine_entries(data.get("entries") or [])
            return
        pid = data.get("prompt_id")
        rec = self.progress.get(pid or "")
        if rec is None and kind == "fsaudio.train":
            for candidate_rec in self.progress.values():
                if candidate_rec.get("executing") and candidate_rec.get("stage") in (
                    "YuE2TrainerAcousticLoRA", "YuE2TrainerPlannerLoRA", "YuE2TrainerEncodeDataset",
                    "FSAudioArtistTrainer", "FSAudioDatasetBuilder"
                ):
                    rec = candidate_rec
                    break
        if rec is None:
            return
        if kind == "execution_start":
            rec["stages"] = list(self.graphs.get(pid or "", {}).values())
            rec["started"] = time.time()
            rec["executing"] = True
        elif kind == "executing":
            rec["executing"] = True
            node = data.get("node")
            if node is None:
                rec["stage"] = (rec.get("stages") or [None])[-1]
                rec["frac"] = 1.0
                return
            class_type = self.graphs.get(pid or "", {}).get(str(node))
            if class_type:
                rec["stage"] = class_type
                rec["frac"] = 0.0
                rec["value"] = None
                rec["max"] = None
        elif kind == "progress":
            rec["value"] = data.get("value")
            rec["max"] = data.get("max")
            if rec.get("max"):
                rec["frac"] = float(rec["value"] or 0) / float(rec["max"])
        elif kind == "yeufonic.piece":
            rec.setdefault("pieces", []).append(data)
        elif kind == "fsaudio.train":
            step = data.get("step")
            total = data.get("total")
            if step is not None and total:
                rec["value"] = step
                rec["max"] = total
                rec["frac"] = float(step) / float(total)
            _log_training(rec, data)
        elif kind in ("execution_error", "execution_interrupted"):
            rec["frac"] = 0.0
            if kind == "execution_error":
                # Sent the moment the engine catches the error, so it is kept even
                # when the job's history is lost to a restart.
                node = data.get("node_type") or ""
                kind_name = str(data.get("exception_type") or "error").rsplit(".", 1)[-1]
                text = " ".join(str(data.get("exception_message") or "").split())
                rec["error"] = ((f"{node}: " if node else "") + f"{kind_name}: {text}")[:300]

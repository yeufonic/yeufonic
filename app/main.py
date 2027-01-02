"""Yeufonic: a browser front end for YuE2 running in ComfyUI.

The heavy lifting happens in the engine.  This service keeps the library, drives
the engine, separates stems, and serves one page.

  config.py   environment settings
  db.py       SQLite: connections, schema, migrations, settings
  library.py  files in the data folder: names, sidecars, durations, peaks
  engine.py   the ComfyUI client
  jobs.py     the GPU and stem job lanes
  main.py     this file: the HTTP API
"""
from __future__ import annotations

import asyncio
import collections
import contextlib
import hashlib
import httpx
import io
import json
import logging
import mimetypes
import os
import re
import shutil
import subprocess
import tempfile
import threading
import time
import uuid
import zipfile
from concurrent.futures import ThreadPoolExecutor
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any, Literal
from urllib.parse import quote, urlsplit

from fastapi import FastAPI, File, Form, HTTPException, Query, Request, UploadFile
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse, PlainTextResponse, Response, StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from fastapi.exception_handlers import http_exception_handler, request_validation_exception_handler
from fastapi.exceptions import RequestValidationError
from starlette.background import BackgroundTask
from starlette.exceptions import HTTPException as StarletteHTTPException

from . import recipe as recipes
from . import aligner, animation, artwork, clicktrack, composer, config, daw, early, forced_align, harmonywords, heardstyle, identities, instrumental, jobs, library, llm, locales, logging_setup, lora_url, loras, lyrics, mcp, midi, persona, refine, score, singer_details, soundfonts, starter_pack, stems, storage, system_stats, themes, trainsize, transpose, update, video, vocalharmony, voices, writtenharmony
from . import db as db_module
from .db import DEFAULT_SPACE, JAM_SPACE, TRASH_SPACE, delete_setting, execute, get_setting, migrate, one, rows, set_setting, transaction
from . import winaccept, winfiles

winaccept.install()      # Windows: a client dropping a connection must not stop the app listening
winfiles.install()       # Windows: a file being shown can be replaced or deleted meanwhile

# Windows registry overrides can map .js to text/plain or omit .wasm entirely,
# which causes browsers to reject AudioWorklet modules and WebAssembly fetches.
mimetypes.add_type("text/javascript", ".js")
mimetypes.add_type("text/javascript", ".mjs")
mimetypes.add_type("application/wasm", ".wasm")

personas = identities
from .engine import engine_build, model_slow, stage_label, start_problem
from .jobs import (CURRENT, CURRENT_STEMS, ENGINE, HARMONY_STEPS, INTERPRETATION_NAMES, INTERPRETATIONS, LYRICS, NO_SCORE,
                   PLAN_VARIETY, QUEUE, STEM_QUEUE, STYLE_DRAFTS, clean_sampling, sampling_presets)
from .library import (audio_duration, ensure_peaks, fill_loudness, inside, kept_beside, relayout, remove_tree,
                      slugify, source_path, take_folder, vocal_path)

logging_setup.setup_logging(config.DATA_DIR / "logs")
log = logging.getLogger("yue2")

STATIC_DIR = Path(__file__).parent / "static"
ACTIVE = ("queued", "running")
MAX_SEED = 2**64 - 1


# --------------------------------------------------------------------- settings
# Everything the Settings panel can change.  The panel renders this spec, so a
# new setting is a server-side change only.
JAM_PASS_SECONDS = 40      # how much of the song a short Jam pass renders, unless Settings says otherwise

SETTINGS_SPEC: list[dict] = [
    {
        "key": "stems.format",
        "group": "audio",
        "label": "Output audio format",
        "type": "select",
        # FLAC by default: lossless like WAV at about half the size, and what takes are
        # saved as.  WAV stays for software that cannot open FLAC.
        "default": "flac",
        "options": [
            {"value": "flac", "label": "FLAC, lossless"},
            {"value": "wav", "label": "WAV, uncompressed"},
            {"value": "mp3", "label": "MP3, 320 kbps"},
        ],
        "help": "The format for saving stems, and takes saved without choosing one. The Save window starts with what it saved last.",
    },
    {
        "key": "normalise.level",
        "group": "audio",
        "label": "Normalise to",
        "type": "select",
        # What streaming services play at, and where a render that went well lands.
        "default": "-14",
        "options": [
            {"value": "-16", "label": "\u221216 LUFS, quieter"},
            {"value": "-14", "label": "\u221214 LUFS, the usual"},
            {"value": "-11", "label": "\u221211 LUFS, loud"},
        ],
        "help": "How loud a normalised take is made. Louder squeezes its peaks harder.",
    },
    {
        "key": "takes.cap",
        "group": "audio",
        "label": "Length cap for a new take",
        "type": "select",
        # The built-in default, or DEFAULT_CAP from the environment, which joins the list when it is none of these.
        "default": str(config.DEFAULT_CAP),
        "options": [{"value": str(seconds), "label": label} for seconds, label in sorted({
            240: "4 minutes", 360: "6 minutes", 480: "8 minutes", 600: "10 minutes", 900: "15 minutes, the most",
            **({} if config.DEFAULT_CAP in (240, 360, 480, 600, 900) else {config.DEFAULT_CAP: f"{config.DEFAULT_CAP} seconds"}),
        }.items())],
        "help": "How long a take may run when you have not set its cap yourself. A render usually ends by itself, "
                "and a song or instrumental whose plan is longer has its cap raised to fit, so this is mostly how "
                "long a render that will not stop is let run. Each take's own cap is in the editor.",
    },
    {
        "key": "playback.end_fade",
        "group": "audio",
        "label": "End fade length",
        "type": "select",
        "default": "5",
        "options": [{"value": str(seconds), "label": f"{seconds} seconds"} for seconds in (2, 3, 5, 8, 10, 15, 20)],
        "help": "How long the fade-out is when you turn it on for a take in the player, to soften an ending that stops "
                "abruptly. Each take's own length can be changed there.",
    },
    {
        "key": "playback.early",
        "group": "audio",
        "label": "Play while rendering",
        "type": "select",
        "default": "on",
        "options": [{"value": "on", "label": "On"}, {"value": "off", "label": "Off"}],
        "help": "A song or a Jam pass starts to play while the rest of it is still being made, so you can stop one you "
                "do not like. The render takes a little longer.",
    },
    {
        "key": "audio.click_volume",
        "group": "audio",
        "label": "Click track volume",
        "type": "select",
        "default": "100",
        "options": [{"value": str(pct), "label": f"{pct}%"} for pct in (20, 40, 60, 80, 100, 125, 150, 175, 200)],
        "help": "How loud the beat-tracked click plays over a take when the C button in the player is on.",
    },
    {
        "key": "audio.click_accents",
        "group": "audio",
        "label": "Click track accents",
        "type": "select",
        "default": "off",
        "options": [{"value": "off", "label": "Off: every click the same"},
                    {"value": "on", "label": "On: a higher click on each bar's first beat"}],
        "help": "Whether the click marks the first beat of each bar. Bars are found from the audio without knowing the "
                "time signature, so they can fall in the wrong place; off, every click sounds the same. Applies to the "
                "C button and to a saved click track.",
    },
    {
        "key": "audio.click_subdivide",
        "group": "audio",
        "label": "Clicks per beat",
        "type": "select",
        "default": "1",
        "options": [{"value": "1", "label": "One: on the beat"},
                    {"value": "2", "label": "Two: an extra click between beats"}],
        "help": "Two adds a click halfway between each pair of beats, for a slow song or a beat found at half speed. "
                "Applies to the C button and to a saved click track.",
    },
    {
        "key": "jam.pass_seconds",
        "group": "audio",
        "label": "Length of a Jam pass",
        "type": "select",
        "default": str(JAM_PASS_SECONDS),
        "options": [{"value": str(seconds), "label": f"{seconds} seconds"} for seconds in (20, 30, 40, 60, 90)],
        "help": "How much of the song a short pass in Jam renders. Shorter comes back sooner, longer hears more of "
                "the song. Full Song renders the whole song.",
    },
    {
        "key": "harmony.max_voices",
        "group": "audio",
        "label": "Harmony voices per section",
        "type": "select",
        "default": str(vocalharmony.DEFAULT_VOICES),
        "options": [{"value": str(n), "label": str(n)} for n in range(1, len(vocalharmony.VOICES) + 1)],
        "help": "The most vocal harmony voices one section can have. Each is a copy of the same lead retuned, so a "
                "bigger stack tends to blur together, and the mix is turned down further to keep it from clipping.",
    },
    {
        "key": "stems.engine",
        "group": "audio",
        "label": "Stem separation engine",
        "type": "select",
        "default": "demucs",
        "options": [
            {"value": "demucs", "label": "Demucs (classic)"},
            {"value": "roformer", "label": "RoFormer (BS-RoFormer + Mel-Band Karaoke)"},
        ],
        "help": "Demucs is the built-in multi-stem separator. RoFormer uses BS-RoFormer for cleaner vocals and "
                "instruments, plus Mel-Band RoFormer Karaoke to keep backing vocals (asks before downloading weights).",
    },
    {
        "key": "stems.model",
        "group": "audio",
        "label": "Stem separation model",
        "type": "select",
        "default": "htdemucs",
        "options": [{"value": key, "label": spec["label"], "engine": spec["engine"]} for key, spec in stems.MODELS.items()],
        "help": "The model new runs start with.",
    },
    {
        "key": "stems.folder",
        "group": "audio",
        "label": "Stem save folder",
        "type": "text",
        "default": str(config.STEMS_DIR),
        "help": f"Where stems are written. It must sit inside {config.DATA_DIR}.",
    },
    {
        "key": "processing.gpu",
        "group": "audio",
        "label": "Use the GPU for stems and lyrics",
        "type": "select",
        "default": "on",
        "options": [
            {"value": "on", "label": "On"},
            {"value": "off", "label": "Off"},
        ],
        "help": "Separating a vocal and hearing its words run on the engine's GPU when it has what they need, as jobs in its "
                "queue beside plans and renders. Off, or while a LoRA is training, the CPU does them: slower, and never in a "
                "render's way.",
    },
    {
        "key": "midi.soundfont",
        "group": "audio",
        "label": "MIDI SoundFont (.sf2)",
        "type": "select",
        "default": "Arachno_SoundFont_Version_1.0.sf2",
        "options": [
            {"value": "Arachno_SoundFont_Version_1.0.sf2", "label": "Arachno SoundFont 1.0 (148.2 MB)"},
            {"value": "Musyng_Kite.sf2", "label": "Musyng Kite (1020.6 MB)"},
            {"value": "DSoundFontV4.sf2", "label": "DSoundFont V4 (553.3 MB)"},
            {"value": "github_Jnsgm2.sf2", "label": "Jnsgm2 GM (31.7 MB)"},
        ],
        "help": "SoundFont used for high-fidelity MIDI audio rendering and audition in data/models/soundfonts/sf2.",
    },
    {
        "key": "training.branches",
        "group": "training",
        "label": "What to train",
        "type": "select",
        "default": "both",
        "options": [
            {"value": "both", "label": "Full style & sound (Planner + Acoustic)"},
            {"value": "acoustic", "label": "Voice & sound only (Acoustic decoder only)"},
            {"value": "planner", "label": "Songwriting & structure only (Score planner only)"},
        ],
        "help": "Planner learns song structure, chord progressions and melody (text_encoders); Acoustic learns vocal "
                "timbre, instruments and mix (diffusion_model). Training both merges them into a single LoRA; choosing "
                "one skips the other and cuts training time roughly in half.",
    },
    {
        "key": "training.regularization",
        "group": "training",
        "label": "Base-model prior preservation",
        "type": "select",
        "default": "off",
        "options": [
            {"value": "off", "label": "Off (Default) \u2014 pure corpus fitting (no reference score generation)"},
            {"value": "on", "label": "On (100% of songs) \u2014 protect structure & endings across every prompt"},
            {"value": "75%", "label": "Sample 75% of corpus prompts"},
            {"value": "50%", "label": "Sample 50% of corpus prompts \u2014 halves pre-generation time"},
            {"value": "25%", "label": "Sample 25% of corpus prompts \u2014 fast startup on large corpora"},
            {"value": "10%", "label": "Sample 10% of corpus prompts \u2014 quick prior anchor"},
        ],
        "requires": {"training.branches": ["both", "planner"]},
        "requires_note": "Only used when training the Planner (Full style & sound, or Songwriting & structure only).",
        "help": "Generates reference scores from the frozen base model before planner training (cached on disk for "
                "reuse) and mixes them into training steps so the LoRA keeps natural song endings and phrasing. "
                "Sampling a percentage of prompts scales naturally with any corpus size, or choose Off to skip.",
    },
    {
        "key": "voice.minutes",
        "group": "voice",
        "label": "Minutes of singing",
        "type": "select",
        "default": "10",
        "options": [
            {"value": "5", "label": "5 minutes"},
            {"value": "10", "label": "10 minutes"},
            {"value": "20", "label": "20 minutes"},
            {"value": "30", "label": "30 minutes"},
            {"value": "0", "label": "All of it"},
        ],
        "help": "How much singing a recorded voice is trained on, shared equally across a corpus's songs (a song with "
                "less gives all it has, and the others make up the rest). About ten minutes is plenty; more takes "
                "longer to train and adds little.",
    },
    {
        "key": "voice.passes",
        "group": "voice",
        "label": "Training passes",
        "type": "select",
        "default": "100",
        "options": [{"value": str(n), "label": f"{n} passes"} for n in persona.PASSES],
        "help": "How many times a voice goes over its singing while it trains. Fewer is quicker; more can sharpen a "
                "voice trained on little singing.",
    },
    {
        "key": "voice.trainer",
        "group": "voice",
        "label": "Voice training model",
        "type": "select",
        "default": "refinegan",
        "options": [
            {"value": "refinegan", "label": "RefineGAN 32k + Spin-v2 (default)"},
            {"value": "hifigan", "label": "HiFi-GAN 48k + ContentVec (portable RVC v2)"},
        ],
        "help": "RefineGAN 32k + Spin-v2 (default) improves vocal definition and phrasing on harder sections "
                "(asks before downloading ~674 MB if skipped at install). HiFi-GAN 48k + ContentVec produces "
                "portable 48 kHz RVC v2 voices using the built-in weights.",
    },
    {
        "key": "training.semantic_tokens",
        "group": "training",
        "label": "Semantic audio tokens",
        "type": "select",
        "default": "off",
        "options": [
            {"value": "off", "label": "Off \u2014 ABC score, lyrics & style only"},
            {"value": "on", "label": "On \u2014 include SheetSage semantic audio tokens"},
        ],
        "help": "When on, trains the planner and acoustic decoder on continuous SheetSage semantic audio tokens "
                "alongside ABC notation to capture micro-timing, vocal inflection and performance nuances that sheet "
                "music cannot write down. Uses more VRAM and takes longer per step.",
    },
    {
        "key": "training.keep_strategy",
        "group": "training",
        "label": "Final weights & overfitting guard",
        "type": "select",
        "default": "best_eval",
        "options": [
            {"value": "best_eval", "label": "Best validation loss with EMA smoothing"},
            {"value": "final", "label": "Final step weights (no holdout, 100% of segments)"},
        ],
        "help": "Best validation loss holds out validation segments, maintains an Exponential Moving Average (EMA) "
                "of weights, and saves the lowest-loss snapshot to prevent late-step overfitting on small corpora. "
                "Final step weights trains on every segment with no holdout and keeps the exact last step.",
    },
    {
        "key": "training.targets",
        "group": "training",
        "label": "LoRA target layers",
        "type": "select",
        "default": "attention+mlp",
        "options": [
            {"value": "attention+mlp", "label": "Attention + MLP layers (full capacity)"},
            {"value": "attention", "label": "Attention layers only (faster, half file size)"},
        ],
        "help": "Attention + MLP adapts both attention routing and feed-forward projections for deeper timbral and "
                "harmonic learning. Attention only adapts q/k/v/o projections, cutting LoRA file size in half and "
                "resisting overfitting on very small corpora (1\u20133 songs).",
    },
    {
        "key": "training.conditioning",
        "group": "training",
        "label": "Acoustic conditioning mode",
        "type": "select",
        "default": "compact",
        "options": [
            {"value": "compact", "label": "Compact (Recommended) \u2014 fast style-prefix conditioning (< 8 GB RAM)"},
            {"value": "inference_like", "label": "Inference-like \u2014 full ABC + lyrics prefix conditioning (high RAM)"},
        ],
        "requires": {"training.branches": ["both", "acoustic"]},
        "requires_note": "Only used when training Acoustic (Voice & sound).",
        "help": "Compact conditions the acoustic diffusion model on the style prompt prefix (< 8 GB RAM, tested identical "
                "in audio quality). Inference-like conditions on full ABC and lyrics, pre-computing large KV caches per song "
                "which requires significant host RAM (64 GB+ recommended for corpora over 30 songs).",
    },
    {
        "key": "training.max_minutes",
        "group": "training",
        "label": "Song length limit for training",
        "type": "select",
        "default": "auto",
        "options": [
            {"value": "auto", "label": "Auto by GPU memory"},
            {"value": "4", "label": "4 minutes per song"},
            {"value": "6", "label": "6 minutes per song"},
            {"value": "8", "label": "8 minutes per song"},
            {"value": "0", "label": "Full song (no length cut)"},
        ],
        "help": "How much of each song is exported, encoded and transcribed for training. Because the trainer encodes "
                "in 60-second windows and trains on 30-second crops, longer songs no longer run out of VRAM during "
                "training \u2014 they only take longer to encode the first time.",
    },
    {
        "key": "training.allow_int8",
        "group": "training",
        "label": "Low-memory (int8) model training",
        "type": "select",
        "default": "off",
        "options": [
            {"value": "off", "label": "Off \u2014 train on the full-quality (bf16) model"},
            {"value": "on", "label": "On \u2014 train on the model in use, low-memory (int8) included"},
        ],
        "help": "Off, training always uses the full-quality model and needs it installed. On, it uses the model the app "
                "renders with, so the low-memory model can train on a card with little video memory. The base model "
                "stays int8 while the LoRA adapters train in fp32.",
    },
    {
        "key": "training.checkpoints",
        "section": "storage",
        "label": "Training checkpoints",
        "type": "select",
        # Kept by default: each sounds about as good as the finished LoRA but reads the
        # style its own way, so they are worth trying by ear.
        "default": "keep",
        "options": [
            {"value": "keep", "label": "Keep them"},
            {"value": "delete", "label": "Delete when training ends"},
        ],
        "help": "A training run saves a checkpoint every 50 steps, folded under its LoRA in the Style LoRA list. "
                "Each gives its own take on the style. Each is as big as the LoRA itself.",
    },
    {
        "key": "storage.working_copies",
        "section": "storage",
        "label": "Working copies of corpus songs",
        "type": "select",
        # Removed by default: nothing reads them once a song has been analysed, and a corpus makes about
        # 40 MB of them per song.
        "default": "remove",
        "options": [
            {"value": "remove", "label": "Remove when a song's analysis ends"},
            {"value": "keep", "label": "Keep them"},
        ],
        "help": "Analysing a corpus song makes copies for the engine to read: the song with its tags stripped, "
                "a padded copy for the transcriber and a short clip for its style. Nothing reads them again. "
                "If a song is analysed again they are made again.",
    },
    {
        "key": "storage.training_set",
        "section": "storage",
        "label": "Training sets",
        "type": "select",
        # Kept by default: removing one means pressing Export again before the corpus can train again.
        "default": "keep",
        "options": [
            {"value": "keep", "label": "Keep them"},
            {"value": "delete", "label": "Remove when training ends"},
        ],
        "help": "A corpus's training set is its songs written again as lossless FLAC, larger than the originals. "
                "Once a LoRA is trained it is not used again. Removed, it is written again with Export before "
                "the corpus can train again, which takes a few minutes. LoRAs already trained are not affected.",
    },
    {
        "key": "storage.video_checkpoints",
        "section": "storage",
        "label": "Video shot checkpoints",
        "type": "select",
        "default": "keep",
        "options": [
            {"value": "keep", "label": "Keep them (allows re-rolling single shots)"},
            {"value": "remove", "label": "Remove once a full-quality video finishes"},
        ],
        "help": "LTX videos keep raw per-shot clips, previews and private stills beside the finished MP4 so you can "
                "re-roll one shot without re-rendering the whole video. Removing them automatically after a finished "
                "High Quality render saves 200 to 600 MB per video. Draft latents are always kept until upgraded.",
    },
    {
        "key": "storage.voice_heard",
        "section": "storage",
        "label": "What a voice learned from",
        "type": "select",
        "default": "keep",
        "options": [
            {"value": "keep", "label": "Keep it"},
            {"value": "delete", "label": "Remove when training ends"},
        ],
        "help": "Training a voice keeps each song's separated vocal and the excerpts it trained on, to listen to on "
                "the Voices page. The voice does not need them. Training it again makes them again.",
    },
    {
        "key": "llm.provider",
        "group": "llm",
        "label": "LLM for writing lyrics & style tags",
        "type": "select",
        "default": "local",
        "options": [
            {"value": "local", "label": "Local Gemma (engine ComfyUI node)"},
            {"value": "external", "label": "External LLM (OpenAI-compatible API)"},
        ],
        "help": "Choose whether to run local Gemma on GPU or connect to an external LLM (OpenAI, Anthropic, Gemini, Groq, OpenRouter, Ollama, LM Studio). Using an external LLM avoids loading Gemma into GPU memory and produces significantly richer lyrics and style descriptions. We recommend choosing a provider without billing applied to the API if available (such as Google Gemini).",
    },
    {
        "key": "llm.api_url",
        "group": "llm",
        "label": "External LLM API URL",
        "type": "text",
        "default": "https://api.openai.com/v1",
        "help": "Base URL for OpenAI-compatible completions (e.g. https://api.openai.com/v1, http://localhost:11434/v1 for Ollama, https://openrouter.ai/api/v1, or https://generativelanguage.googleapis.com/v1beta/openai/ for Gemini).",
    },
    {
        "key": "llm.api_key",
        "group": "llm",
        "label": "External LLM API Key",
        "type": "password",
        "default": "",
        "help": "API authentication key (leave empty or use 'ollama' for local servers without authentication).",
    },
    {
        "key": "llm.model",
        "group": "llm",
        "label": "External LLM Model",
        "type": "text",
        "default": "gpt-4o-mini",
        "help": "Model identifier to query (e.g. gpt-4o-mini, claude-3-5-sonnet-20241022, gemini-1.5-flash, llama3.2, mistral-large).",
    },
    {
        "key": "lyrics.transcriber",
        "group": "llm",
        "label": "Lyrics from a recording",
        "type": "select",
        "default": "whisper",
        "options": [
            {"value": "whisper", "label": "Whisper, on this machine"},
            {"value": "llm", "label": "External LLM"},
        ],
        # Only meaningful with an external provider.  The sheet greys it out
        # otherwise, and the job ignores it, so a stale "llm" can do no harm.
        "requires": {"llm.provider": "external"},
        "requires_note": "Whisper is used until External LLM is the provider.",
        # What the greyed-out choice shows: what is used.  The choice on file is kept, and shows again with the provider.
        "unmet_shows": "whisper",
        "help": "The LLM must accept audio, as Gemini does. Whisper still times the lines, and is used instead if the LLM can't hear it.",
    },
    {
        "key": "lyrics.lrclib",
        "group": "llm",
        "label": "Studio lyrics lookup (LRCLIB)",
        "type": "select",
        "default": "on",
        "options": [
            {"value": "on", "label": "Look up studio lyrics on LRCLIB first, Whisper as fallback"},
            {"value": "off", "label": "Off \u2014 always transcribe from audio"},
        ],
        "help": "Queries lrclib.net by song title, artist tag (or 'Artist - Title' filename) and duration to fetch "
                "verified studio lyrics and timestamps before falling back to Whisper.",
    },
    {
        "key": "art.auto",
        "group": "art",
        "label": "Take pictures",
        "type": "select",
        "default": "on",
        "options": [
            {"value": "on", "label": "Make one for each new take"},
            {"value": "off", "label": "Only when asked: the default background until one is made"},
        ],
        "help": "Each new take gets a picture of the song, made while it renders and shown behind its card and the "
                "editor. Takes made inside another show that one's. It is drawn on this PC by klein, where FLUX.2 "
                "klein was chosen when installing, or by the external LLM's image model, one request each, which may be "
                "charged. Either way a picture can be made for any take from its square or the editor's Picture "
                "button, with the settings below.",
    },
    {
        "key": "art.drawer",
        "group": "art",
        "label": "Take pictures: drawn by",
        "type": "select",
        "default": "auto",
        "options": [
            {"value": "auto", "label": "This PC if klein is installed, else the external LLM"},
            {"value": "local", "label": "This PC (the model below)"},
            {"value": "external", "label": "The external LLM's image model"},
        ],
        "help": "klein draws on this PC once no song is being made, at no cost: FLUX.2 klein 4B, 9B, FLUX 3 klein or "
                "FIBO 2.0, as chosen under Take pictures: model. The external LLM's image model draws beside them, one request a "
                "picture.",
        "requires": {"pictures": "possible"},
        "requires_note": "Needs FLUX.2 klein, chosen when installing, or an external LLM with an image model.",
    },
    {
        "key": "art.klein",
        "group": "art",
        "label": "Take pictures: model",
        "type": "select",
        "default": "4b",
        "options": [
            {"value": "4b", "label": "FLUX.2 klein 4B (installed with Yeufonic)"},
            {"value": "9b", "label": "FLUX.2 klein 9B (added by hand: see the guide)"},
            {"value": "flux3", "label": "FLUX 3 klein (added by hand: see the guide)"},
            {"value": "fibo2", "label": "FIBO 2.0 (install option, non-commercial)"},
            {"value": "auto", "label": "9B where its files are installed, else 4B"},
        ],
        "help": "Which model draws on this PC. The FLUX.2 9B is higher quality, for graphics cards with more video "
                "memory; FLUX 3 klein letters well and suits a 12 GB card or larger (both added by hand: see the "
                "guide); FIBO 2.0 draws closest to a photograph, needs a 16 GB card and is an install option for "
                "non-commercial use only. Music videos draw the singer and the scenes with FLUX.2 klein where it is "
                "installed, the 9B before the 4B, whichever is chosen here.",
        "requires": {"pictures": "possible", "art.drawer": ["auto", "local"]},
        "requires_note": "Only for pictures drawn on this PC: choose This PC under Take pictures: drawn by.",
    },
    {
        "key": "art.words",
        "group": "art",
        "label": "Take pictures: described by",
        "type": "select",
        "default": "auto",
        "options": [
            {"value": "auto", "label": "Local Gemma if installed, else the take itself"},
            {"value": "local", "label": "Local Gemma (needs Lyric drafts)"},
            {"value": "take", "label": "From the take itself (no LLM, quickest)"},
            {"value": "external", "label": "External LLM"},
        ],
        "help": "A take's picture is made in two steps: an LLM writes an image prompt from the take's title, the art "
                "style below, its style and its words (up to 50 lines), then the prompt is drawn, and the app takes "
                "out its white background. This chooses who writes the prompt: by default Gemma, on this PC, where it "
                "is installed, or the external LLM (a request each). From the take itself needs no LLM: it is quick, "
                "and nothing is sent out for it. The external LLM chosen and not there (or local for this session) "
                "falls back to Gemma when it is installed; otherwise the take's own description is used.",
        "requires": {"pictures": "possible"},
        "requires_note": "Needs FLUX.2 klein, chosen when installing, or an external LLM with an image model.",
    },
    {
        "key": "art.style",
        "group": "art",
        "label": "Take pictures: art style",
        "type": "textarea",
        "default": artwork.DEFAULT_ART_STYLE,
        "help": "How the picture should look, given to the LLM that writes its image prompt. Emptied, it goes back "
                "to this default.",
        "requires": {"pictures": "possible", "art.words": ["auto", "local", "external"]},
        "requires_note": "Only when an LLM writes the image prompt: choose it under Take pictures: described by.",
    },
    {
        "key": "art.title",
        "group": "art",
        "label": "Take pictures: song title on the picture",
        "type": "select",
        "default": "off",
        "options": [
            {"value": "off", "label": "Off"},
            {"value": "on", "label": "On: in a border, or now and then over the picture"},
        ],
        "help": "Letters the song's title on the cover in bold: mostly in a band of an off-white border, as on a 1970s "
                "sleeve, and sometimes over the picture itself. The drawing on this PC may spell it imperfectly.",
        "requires": {"pictures": "possible", "art.words": ["auto", "local", "external"]},
        "requires_note": "Only when an LLM writes the image prompt: choose it under Take pictures: described by.",
    },
    {
        "key": "art.prompt",
        "group": "art",
        "label": "Take pictures: your own prompt",
        "type": "textarea",
        "default": "",
        "max_length": 512,
        "help": "Words or a full image prompt (up to 512 characters). By default, these start the LLM's image prompt; "
                "switch the mode below to draw this prompt directly instead of art style and the LLM. Empty: none.",
        "requires": {"pictures": "possible", "art.words": ["auto", "local", "external"]},
        "requires_note": "Only when an LLM writes the image prompt: choose it under Take pictures: described by.",
    },
    {
        "key": "art.prompt_mode",
        "group": "art",
        "label": "Take pictures: how your own prompt is used",
        "type": "select",
        "default": "prefix",
        "options": [
            {"value": "prefix", "label": "Start the LLM's prompt with it (combined)"},
            {"value": "replace", "label": "Draw it directly instead of art style & LLM"},
        ],
        "help": "Combined puts your prompt at the start of the scene the LLM writes from the song. Draw directly "
                "skips the art style and LLM altogether whenever your own prompt is filled in.",
        "requires": {"pictures": "possible", "art.words": ["auto", "local", "external"]},
        "requires_note": "Only when an LLM writes the image prompt: choose it under Take pictures: described by.",
    },
    {
        "key": "art.model",
        "group": "art",
        "label": "Take pictures: image model",
        "type": "text",
        "default": "",
        "help": "The external provider's model that draws a take's picture, when the external LLM draws them (e.g. "
                "gemini-3.1-flash-image, "
                "gemini-3-pro-image, gpt-image-1). Empty: gemini-3.1-flash-image with Gemini, gpt-image-1 "
                "otherwise. Each picture is one image request to the provider, which may be charged.",
        "requires": {"art.drawer": "external"},
        "requires_note": "Only for pictures drawn by the external LLM: choose it under Take pictures: drawn by.",
    },
    {
        # The app's own words; what the user writes, and what is sung, stay as written (app/locales.py).
        "key": "ui.language",
        "group": "system",
        "label": "Language",
        "type": "select",
        "default": "auto",
        "options": [{"value": "auto", "label": "The browser's language"}]
                   + [{"value": code, "label": name} for code, name in locales.LOCALES.items()],
        "help": "The language of the app's words, and of the guide where it has been translated. Your titles, styles "
                "and lyrics stay as you wrote them. The page reloads to change it.",
    },
    {
        "key": "appearance.theme",
        "group": "system",
        "label": "Theme",
        "type": "select",
        "default": "studio",
        "options": [
            {"value": "studio", "label": "Studio (warm, dark)"},
            {"value": "dark", "label": "Dark"},
            {"value": "light", "label": "Light"},
            {"value": "system", "label": "Match the computer (dark or light)"},
            {"value": "contrast", "label": "High contrast"},
        ],
        "help": "How the app looks.",
    },
    {
        # The page behind the takes in a hue of the user's choosing.  Drawn by the page with sliders of its own
        # (app.js, paintBackdropRow); kept as "on:<hue>:<strength>", or "off:..." to keep the choice while the
        # tint is off, and empty for none.
        "key": "appearance.backdrop",
        "group": "system",
        "label": "Backdrop colour",
        "type": "backdrop",
        "default": "",
        "help": "A tint for the page behind the takes. The cards keep their own colours; the high contrast theme stays black.",
    },
    {
        "key": "appearance.ui_style",
        "group": "system",
        "label": "UI style",
        "type": "select",
        "default": "slate",
        "options": [
            {"value": "slate", "label": "Studio Slate"},
            {"value": "default", "label": "Classic"},
        ],
        "help": "Visual layout and colour treatment across the editor, Corpora, Voices, and cards. Works alongside any theme.",
    },
    {
        "key": "appearance.mini_visualizer",
        "group": "system",
        "label": "Mini player visualizer",
        "type": "select",
        "default": "on",
        "options": [
            {"value": "on", "label": "On (ambient wave backdrop in player)"},
            {"value": "off", "label": "Off"},
        ],
        "help": "An ambient audio-reactive wave backdrop rendered behind the player controls at the bottom of the page.",
    },
    {
        "key": "appearance.visualizer_art",
        "group": "system",
        "label": "Full visualizer album artwork",
        "type": "select",
        "default": "sleeve",
        "options": [
            {"value": "sleeve", "label": "3D pulsing vinyl sleeve"},
            {"value": "aura", "label": "Ambient chromatic glow aura"},
            {"value": "off", "label": "Do not show album cover"},
        ],
        "help": "How the take's album cover is incorporated into the full-screen audio visualizer.",
    },
    {
        "key": "appearance.visualizer_mode",
        "group": "system",
        "label": "Visualizer style",
        "type": "select",
        # The brand scene is what a fresh install opens on; a saved choice is kept.
        "default": "yeufonic",
        "options": [
            {"value": "yeufonic", "label": "Yeufonic"},
            {"value": "wave", "label": "Wave Ribbon"},
            {"value": "aurora", "label": "Chromatic Aurora Spectrum"},
            {"value": "cosmic", "label": "Cosmic Hyperspace"},
            {"value": "kaleidoscope", "label": "Mandala Kaleidoscope"},
            {"value": "grid", "label": "Neon Synthwave Grid"},
            {"value": "liquid", "label": "Liquid Warp"},
            {"value": "swarm", "label": "Particle Swarm Nebula"},
            {"value": "bars", "label": "Hi-Fi Studio Bars"},
            {"value": "karaoke", "label": "Karaoke (sing-along lyrics)"},
            {"value": "artwork", "label": "Artwork (the take's picture)"},
            {"value": "video", "label": "Video (the take's music video)"},
            {"value": "none", "label": "None (the take's picture, still)"},
        ],
        "help": "The default visualizer scene for the full-screen visualizer.",
    },
    {
        "key": "app.update_check",
        "group": "system",
        "label": "Check for a new version",
        "type": "select",
        "default": "on",
        "options": [
            {"value": "on", "label": "Every 4 hours"},
            {"value": "off", "label": "Do not check"},
        ],
        # One small request to our own site, and nothing else: worth saying plainly in a
        # tool whose selling point is that it runs on your own machine.
        "help": "One request every four hours to yeufonic.com, to see whether a newer release is out. "
                "Nothing else leaves the computer, and Check for updates in the menu works either way.",
    },
    {
        "key": "mcp.enabled",
        "group": "system",
        "label": "MCP server",
        "type": "select",
        "default": "off",
        "options": [
            {"value": "off", "label": "Off"},
            {"value": "on", "label": "On"},
        ],
        "help": "Lets an AI agent on this computer (Claude Code, Cursor and others) make songs and read the library, at "
                "/mcp. A request can start work on the GPU, so it is off until you turn it on.",
    },
]

SETTINGS_BY_KEY = {item["key"]: item for item in SETTINGS_SPEC}


def setting_value(key: str) -> str:
    # The stems folder follows the data folder, read now rather than when this module
    # was first imported.
    return get_setting(key, None) or setting_default(key)


def settings_payload() -> list[dict]:
    """Every setting with its value.  A key is reported only as saved or not: the
    page never needs it back, since the server uses the one on file."""
    out = []
    for spec in SETTINGS_SPEC:
        if spec["key"] == "midi.soundfont":
            sf_list = soundfonts.available_sf2()
            if sf_list:
                spec = {
                    **spec,
                    "options": [
                        {"value": sf["id"], "label": f"{sf['name']} ({sf['size_mb']} MB)"}
                        for sf in sf_list
                    ],
                }
        if spec["key"] == "appearance.theme":
            custom = themes.list_themes()
            spec = {
                **spec,
                "options": list(spec["options"]) + [
                    {"value": f"custom:{item['id']}", "label": item["name"], "custom": True}
                    for item in custom
                ],
                "custom_themes": custom,
            }
        value = setting_value(spec["key"])
        if spec["key"] == "appearance.theme" and value.startswith("custom:"):
            if not themes.get_theme(value[len("custom:"):]):
                value = spec["default"]
        if spec["key"] == "art.auto" and not artwork.possible():
            # Nothing here can draw: no pictures, said plainly, and the way to have them, rather than a greyed-out row.
            value = "off"
            spec = {**spec,
                    "options": [{**option, "disabled": True, "label": option["label"] + " (nothing here can draw them yet)"}
                                if option["value"] == "on" else {**option, "label": "No pictures: the default background"}
                                for option in spec["options"]],
                    "help": "Nothing here can draw a take's picture yet, so takes keep the default background. To have "
                            "pictures, choose FLUX.2 [klein] when installing or updating (a large download, which draws "
                            "them on this PC), or set up an external LLM whose provider has an image model (Gemini has)."}
        if spec["type"] == "password":
            out.append({**spec, "value": "", "saved": bool(value)})
        else:
            out.append({**spec, "value": value})
    return out


def save_setting(key: str, value: str) -> None:
    spec = SETTINGS_BY_KEY.get(key)
    if not spec:
        raise HTTPException(400, f"unknown setting {key}")
    value = (value or "").strip()
    if spec["type"] == "select":
        allowed = [option["value"] for option in spec["options"]]
        if key == "midi.soundfont":
            sf_list = soundfonts.available_sf2()
            if sf_list:
                allowed = [sf["id"] for sf in sf_list]
        elif key == "appearance.theme":
            allowed = allowed + [f"custom:{item['id']}" for item in themes.list_themes()]
        if value not in allowed:
            raise HTTPException(400, f"{key} must be one of {', '.join(allowed)}")
    if spec["type"] == "backdrop" and value:
        on, _, rest = value.partition(":")
        hue, _, strength = rest.partition(":")
        try:
            good = on in ("on", "off") and 0 <= int(hue) <= 359 and 0.1 <= float(strength) <= 1
        except ValueError:
            good = False
        if not good:
            raise HTTPException(400, f"{key} must be on or off, a hue from 0 to 359 and a strength from 0.1 to 1")
    if key == "stems.folder":
        if not value:
            raise HTTPException(400, "the stem folder cannot be empty")
        if not inside(Path(value), config.DATA_DIR):
            raise HTTPException(400, f"the stem folder must be inside {config.DATA_DIR}")
    # The panel saves every field, not only the one changed.  A value that is just the
    # default is not stored, so a better default reaches everyone who never chose.
    secret = spec["type"] == "password"
    if not secret and value == setting_default(key):
        delete_setting(key)
    else:
        set_setting(key, value)
    masked = "***" if any(w in key.lower() for w in ("key", "secret", "password", "token")) else value
    log.info("Setting updated: %s = %s", key, masked)


def default_cap() -> float:
    """The length cap of a take whose cap nobody gave: the one in Settings."""
    try:
        return max(10.0, min(900.0, float(setting_value("takes.cap"))))
    except (TypeError, ValueError):
        return float(config.DEFAULT_CAP)


def _is_bf16_available() -> bool:
    """Whether the full-quality (BF16) model is installed and available to the engine."""
    return jobs.full_quality_installed()


def setting_default(key: str) -> str:
    if key == "stems.folder":
        return str(config.STEMS_DIR)
    if key == "training.allow_int8":
        # On by default when only the low-memory (int8) model is installed,
        # and Off when the full-quality (bf16) model is available.
        return "off" if _is_bf16_available() else "on"
    return SETTINGS_BY_KEY[key]["default"]


def _check_training_model_allowed() -> None:
    allow_int8 = setting_value("training.allow_int8") == "on"
    if not allow_int8 and not _is_bf16_available():
        raise HTTPException(400, "Training learns from the full-quality model, and this install has the "
                                 "low-memory one. Turn on low-memory model training in Settings, or run "
                                 "the installer again and choose full quality, or "
                                 "scripts/fetch-models.sh for Docker.")


def forget_frozen_defaults() -> int:
    """Settings saved before only real choices were stored hold every default as it was
    then.  Those go, so today's defaults apply.  A WAV stem format is one: WAV was the
    default until FLAC, and a saved WAV cannot be told from one saved by accident."""
    gone = 0
    for spec in SETTINGS_SPEC:
        key = spec["key"]
        if spec["type"] == "password":
            continue
        stored = get_setting(key, None)
        if stored is not None and (stored == setting_default(key) or (key == "stems.format" and stored == "wav")):
            delete_setting(key)
            gone += 1
    if gone:
        log.info("Forgot %d saved settings that only repeated a default", gone)
    return gone


from app.lyrics import guess_title


def remove_folders(folders: list[tuple[Path | None, Path]]) -> None:
    """Delete each folder that sits strictly inside its root.  The check stops a bad
    path in the database from ever taking the library with it."""
    for folder, root in folders:
        if folder and inside(folder, root) and folder.resolve() != root.resolve():
            remove_tree(folder)


# --------------------------------------------------------------------- lifecycle
@asynccontextmanager
async def lifespan(app: FastAPI):
    migrate()
    vocalharmony.log_shifter()
    remove_tree(config.WORK_DIR)
    config.WORK_DIR.mkdir(parents=True, exist_ok=True)
    # Songs to build a corpus from go here, so nobody has to mount a folder or know
    # a path: copy the files in, and the corpus screen offers them.
    await asyncio.to_thread(config.CORPUS_INBOX.mkdir, parents=True, exist_ok=True)
    await asyncio.to_thread(sweep_engine_input)
    with transaction():
        # A job that was running when the app stopped cannot be picked up again.  One
        # that was only waiting can, so it goes back in the queue.
        execute("UPDATE takes SET status = 'failed', error = 'interrupted by a restart' WHERE status = 'running'")
        execute("UPDATE sources SET transcribe_state = 'failed', transcribe_error = 'interrupted by a restart' WHERE transcribe_state = 'running'")
        execute("UPDATE stem_sets SET status = 'failed', error = 'interrupted by a restart' WHERE status = 'running'")
        execute("UPDATE lora_runs SET state = 'failed', error = 'interrupted by a restart', finished_at = ? WHERE state IN ('queued', 'running')", (time.time(),))
        forget_frozen_defaults()
        # Identity analysis is not queued again after a restart: its states go back to
        # none, and Analyse picks up whatever is left.
        execute("""UPDATE identity_songs SET vocals_state = 'none' WHERE vocals_state IN ('queued', 'running')""")
        for field in ("score_state", "lyrics_state", "style_state"):
            execute(f"UPDATE identity_songs SET {field} = 'none' WHERE {field} IN ('queued', 'running')")
    await requeue_waiting()
    try:
        sp = await asyncio.to_thread(starter_pack.install_pending)
        if sp.get("installed"):
            log.info(
                "Starter Pack installed into '%s': %d takes, %d voices, %d sources",
                sp["space_name"], sp["takes_added"], sp["voices_added"], sp["sources_added"],
            )
    except Exception:
        log.exception("Starter Pack import failed")
    # Before relayout, which names each take's file, and before the levels are read.
    await asyncio.to_thread(library.convert_old_normalised)
    await asyncio.to_thread(relayout)
    await asyncio.to_thread(fill_source_durations)
    if config.ENGINE_OUTPUT_DIR:
        # Renders are saved here.  Created by the app, so the app may delete the
        # engine's copy once it has its own, though the engine writes as root.
        try:
            (config.ENGINE_OUTPUT_DIR / "yeufonic").mkdir(parents=True, exist_ok=True)
        except OSError as exc:
            log.warning("engine output folder not usable, renders stay in the engine: %s", exc)
    await ENGINE.start()
    tasks = [asyncio.create_task(jobs.worker()), asyncio.create_task(jobs.stems_worker()), asyncio.create_task(jobs.keeper()),
             asyncio.create_task(jobs.identity_worker()),
             # One request a day to our own site, on this loop rather than in a job lane:
             # it must never stand in front of a render, a training run or a corpus.
             asyncio.create_task(update.watcher(lambda: setting_value("app.update_check") == "on")),
             # A fifth of a second a take, so off the start path.
             asyncio.create_task(asyncio.to_thread(fill_loudness))]
    log.info("Yeufonic %s up. engine=%s (%s) data=%s", config.VERSION, config.ENGINE_URL,
             "online" if ENGINE.online else "offline", config.DATA_DIR)
    try:
        yield
    finally:
        for task in tasks:
            task.cancel()
        await asyncio.gather(*tasks, return_exceptions=True)
        await ENGINE.close()


async def requeue_waiting() -> None:
    """Put jobs that were waiting at shutdown back in their queues, oldest first."""
    waiting = [(row["created_at"], "take", row) for row in rows("SELECT id, abc, mode, created_at, vocal_harmony_from FROM takes WHERE status = 'queued'")]
    waiting += [(row["created_at"], "source", row) for row in rows("SELECT id, created_at FROM sources WHERE transcribe_state = 'queued'")]
    for _, kind, row in sorted(waiting, key=lambda item: item[0]):
        if kind == "source":
            await QUEUE.put({"kind": "transcribe", "id": row["id"]})
        elif row.get("vocal_harmony_from"):          # a harmony is mixed on the CPU lane, not rendered
            await STEM_QUEUE.put({"kind": "harmony", "id": row["id"]})
        else:
            sings = (row["abc"] or "").strip() or row["mode"] == NO_SCORE   # a take with no score is rendered as it is
            await QUEUE.put({"kind": "render" if sings else "plan", "id": row["id"]})
    # A voice whose training was cut off by the restart trains again from the start: the service keeps nothing.
    for row in rows("SELECT id FROM voices WHERE state = 'training' ORDER BY created_at"):
        await jobs.queue_voice_training(row["id"])
    for row in rows("SELECT id FROM stem_sets WHERE status = 'queued' ORDER BY created_at"):
        await STEM_QUEUE.put({"id": row["id"]})
    for row in rows("SELECT id FROM sources WHERE lyrics_state IN ('queued', 'running') ORDER BY created_at"):
        execute("UPDATE sources SET lyrics_state = 'queued' WHERE id = ?", (row["id"],))
        await STEM_QUEUE.put({"kind": "lyrics", "id": row["id"]})
    if waiting:
        log.info("%d waiting jobs queued again after the restart", len(waiting))


async def queue_take(kind: str, take_id: str) -> None:
    """A new take into the GPU lane."""
    await QUEUE.put({"kind": kind, "id": take_id})


app = FastAPI(title="Yeufonic", lifespan=lifespan)


# A refusal shows once in the page's status line and was gone after that.  Each one that
# answers an action is logged, so a report of "it would not render" has a line to read.
# The page's polls (GET) are left out: a missing waveform while a take renders is normal.
@app.exception_handler(StarletteHTTPException)
async def logged_refusal(request: Request, exc: StarletteHTTPException):
    if request.method != "GET" and 400 <= exc.status_code < 500:
        log.info("Refused %s %s (%d): %s", request.method, request.url.path, exc.status_code, str(exc.detail)[:300])
    return await http_exception_handler(request, exc)


@app.exception_handler(RequestValidationError)
async def logged_invalid(request: Request, exc: RequestValidationError):
    # Where and why, never the values sent: a settings request carries a key.
    problems = "; ".join(f"{'.'.join(str(p) for p in e.get('loc', ()))}: {e.get('msg')}" for e in exc.errors()[:5])
    log.warning("Rejected %s %s: %s", request.method, request.url.path, problems[:300])
    return await request_validation_exception_handler(request, exc)


def host_allowed(host_header: str) -> bool:
    if "*" in config.ALLOWED_HOSTS:
        return True
    hostname = (urlsplit("//" + host_header).hostname or "").lower()
    return hostname in config.ALLOWED_HOSTS


# Every path the corpus and training workflow answers on.  One tuple in one place,
# because the workflow has twenty-odd route decorators and a guard repeated that many
# times is a guard that will be forgotten on the next one added.
TRAINING_PATHS = ("/api/identities", "/api/personas", "/api/lora-runs", "/api/import/")


@app.middleware("http")
async def training_off(request: Request, call_next):
    """Corpora and training, when TRAINING_ENABLED=0 has switched them off.

    The whole workflow is behind this, not only the training step: preparing a corpus
    costs real CPU — a vocal separation and a transcription for every song — and with
    no way to train at the end of it, that work buys nothing.  Any corpus already on
    disk is untouched; only the way in is closed."""
    if not config.TRAINING_ENABLED and request.url.path.startswith(TRAINING_PATHS):
        # JSON with a detail key, like every other refusal here, so the page shows the
        # reason rather than a wall of plain text.
        return JSONResponse(
            {"detail": "Corpora and LoRA training are switched off. Set TRAINING_ENABLED=1 "
                       "for the app, with the engine built with WITH_TRAINER=1."},
            status_code=501,
        )
    return await call_next(request)


@app.middleware("http")
async def guard(request: Request, call_next):
    """Refuse unknown Host names (DNS rebinding) and cross-site writes (a page on
    another site posting to this one).  Then set cache headers on the page."""
    if not host_allowed(request.headers.get("host", "")):
        return PlainTextResponse("This host name is not allowed. Add it to ALLOWED_HOSTS.", status_code=421)
    if request.method not in ("GET", "HEAD", "OPTIONS"):
        origin = request.headers.get("origin")
        if origin is not None and urlsplit(origin).netloc.lower() != request.headers.get("host", "").lower():
            return PlainTextResponse("Cross-site request refused.", status_code=403)
        if request.headers.get("sec-fetch-site") == "cross-site":
            return PlainTextResponse("Cross-site request refused.", status_code=403)
    if request.method == "POST" and request.url.path == "/api/sources":
        length = request.headers.get("content-length")
        if length and length.isdigit() and int(length) > config.MAX_UPLOAD_MB * 1024 * 1024 + 65536:
            return PlainTextResponse(f"That file is larger than {config.MAX_UPLOAD_MB} MB.", status_code=413)
    response = await call_next(request)
    # Revalidate the page and its assets on every load, so a new app.js is never
    # hidden behind a stale copy, but an unchanged file costs a 304, not a download.
    if request.url.path == "/" or request.url.path.startswith("/static/"):
        response.headers["Cache-Control"] = "no-cache"
    return response




app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


# ------------------------------------------------------------------- api models
class ScoreIn(BaseModel):
    abc: str = Field(max_length=200_000)


class RetrackIn(BaseModel):
    vocal_track: int
    ins_track: int | None = None
    octave_shift: int | None = None
    bar_offset: int | None = None


ADVANCED_KEYS = (
    "sampler_steps", "avoid", "target_key", "target_bpm", "max_abc_tokens",
    "chord_hold_limit", "chord_outside_bonus", "chord_sections", "follow_structure", "voice_cues", "target_lufs", "fade_out_seconds",
    "cfg_scale", "target_meter", "sampling",
)
ADVANCED_DEFAULTS = {
    "sampler_steps": 32,
    "avoid": None,
    "target_key": None,
    "target_bpm": None,
    "max_abc_tokens": 8192,
    "chord_hold_limit": 8,
    "chord_outside_bonus": 0.0,
    # None follows the Harmony step (sections open differently from Colourful up); 1 forces it on, 0 off.
    "chord_sections": None,
    # 1 makes the plan write exactly the sections the lyrics name, in order; None and 0 leave the planner its own shape.
    "follow_structure": None,
    # 1 keeps the score's vocal line in the register of the voice the lyrics cue for each line (see voices.py),
    # and is how a new take starts: it does nothing to lyrics with no cues.  0 is the tick taken off; null is
    # a take from before there was one, which is left as it was made.
    "voice_cues": 1,
    "target_lufs": None,
    "fade_out_seconds": 3.0,
    # The music stage's guidance towards the style and words; None is the engine's own (1.0 with a score, 1.01 without).
    "cfg_scale": None,
    # A time signature the plan is held to: its score opens with that M: line.  None is Auto, the planner's own.
    "target_meter": None,
    # Sampling values set by hand over Plan variety and the Interpretation (jobs.clean_sampling); None follows them.
    "sampling": None,
}


def _advanced_of(body, fallback: dict | None = None) -> dict:
    """Extract advanced take settings from an input model, falling back to an
    existing take dict or defaults."""
    res = {}
    fb = fallback or {}
    sent = getattr(body, "model_fields_set", set()) if body is not None else set()
    for key in ADVANCED_KEYS:
        val = getattr(body, key, None) if body is not None else None
        if key in sent:
            # Asked for, so a null or an empty text is the page saying "back to the default" (Reset),
            # not "I said nothing": the take's old value must not come back.
            res[key] = ADVANCED_DEFAULTS[key] if val is None or (isinstance(val, str) and not val.strip()) else val
        elif key in fb and fb[key] is not None:
            res[key] = fb[key]
        else:
            res[key] = ADVANCED_DEFAULTS[key]
    # Kept as JSON, checked: the page sends an object, a take holds the text.
    try:
        given = clean_sampling(res["sampling"])
    except ValueError as exc:
        raise HTTPException(400, str(exc)) from exc
    res["sampling"] = json.dumps(given, sort_keys=True) if given else None
    return res


class LoraSettingsMixin(BaseModel):
    identity_id: str | None = Field(None, max_length=64)
    persona_id: str | None = Field(None, max_length=64)
    # A recorded voice: the take is rendered, then its vocal sung again in it (VOICE-PERSONA.md).
    voice_id: str | None = Field(None, max_length=64)
    voice_mix: dict | None = None   # the take's own octave, levels and likeness over the voice's defaults
    voice_lora: str | None = Field(None, max_length=200)
    voice_lora_strength: float = 1.0
    voice_lora_clip: float = Field(0.0, ge=0.0, le=3.0)
    style_lora: str | None = Field(None, max_length=200)
    style_lora_model: float = Field(1.0, ge=0.0, le=3.0)
    style_lora_clip: float = Field(1.0, ge=0.0, le=3.0)


# The hard limits on the Advanced settings: what the engine or the file cannot take.  The page shows each one's usual
# range, flags a value outside it, and sends it as typed: only these are refused.
class AdvancedRenderSettingsMixin(BaseModel):
    sampler_steps: int | None = Field(32, ge=1, le=10000)
    avoid: str | None = Field(None, max_length=1000)
    target_key: str | None = Field(None, max_length=50)
    target_bpm: int | None = Field(None, ge=1, le=999)
    max_abc_tokens: int | None = Field(8192, ge=1, le=8192)
    chord_hold_limit: int | None = Field(8, ge=0, le=64)
    chord_outside_bonus: float | None = Field(0.0, ge=0.0, le=20.0)
    chord_sections: int | None = Field(None, ge=0, le=1)
    follow_structure: int | None = Field(None, ge=0, le=1)
    voice_cues: int | None = Field(None, ge=0, le=1)
    target_lufs: float | None = Field(None, ge=-70.0, le=0.0)
    fade_out_seconds: float | None = Field(3.0, ge=0.1, le=60.0)
    cfg_scale: float | None = Field(None, ge=0.0)   # ComfyUI's node takes up to 100 and refuses more; yue2.cpp takes any
    target_meter: str | None = Field(None, pattern=r"^(4/4|2/4|3/4|6/8)?$")
    sampling: dict | None = None
    vocal_harmony: dict | None = None


class SongIn(LoraSettingsMixin, AdvancedRenderSettingsMixin):
    # Harmony to add as it is rendered (vocalharmony.clean_pending): by section of the score, or by kind of section.
    vocal_harmony: dict | None = None
    title: str | None = Field(None, max_length=200)
    # The take this one is kept inside (Checkpoints makes its takes that way); omitted, a take of its own.
    parent_id: str | None = Field(None, max_length=64)
    # What the lyrics were asked to be about, kept with the take so Write lyrics can show it again.
    brief: str | None = Field(None, max_length=1000)
    style: str = Field(config.DEFAULT_STYLE, max_length=2000)
    lyrics: str = Field("", max_length=20_000)
    seed: int | None = Field(None, ge=0, le=MAX_SEED)
    # Left out, the cap is the one in Settings.
    max_duration: float | None = Field(None, ge=10, le=900)
    # Whether the person set the cap by hand.  Left out, a cap that was sent counts as set.  A cap nobody
    # set rises to fit the plan once it is written.
    cap_typed: bool | None = None
    auto_render: bool = False
    interpretation: str = "standard"
    variety: str = "normal"
    harmony: int = Field(0, ge=0, le=len(HARMONY_STEPS) - 1)
    space_id: str = Field(DEFAULT_SPACE, max_length=64)
    realaudio: bool = True
    normalise: bool = False
    # "off": no score.  The song is rendered at once, YuE2 composing as it sings.  Anything else writes a plan first.
    mode: str | None = None
    # A score of the person's own, drawn in the piano roll or typed: it is sung as it is, and no plan is written.
    abc: str | None = Field(None, max_length=200_000)


class CarryOnIn(SongIn):
    """The start of a score, as the piano roll holds it, for the planner to write the rest of.  The rest of the fields
    are the page's, as for a new song."""
    abc: str = Field(max_length=200_000)
    kind: Literal["song", "instrumental"] = "song"
    section_over: bool = False      # the kept part ends where a section does
    unnamed: bool = False           # nobody has named a section in it


class ComposerExpandIn(LoraSettingsMixin, AdvancedRenderSettingsMixin):
    source_id: str | None = None
    abc: str | None = Field(None, max_length=200_000)
    preset: str = Field("standard", max_length=64)
    role: str = Field("chorus", pattern="^(chorus|verse)$")
    # Which part of the recording is the tune (composer.tunes_of): its chorus, say, or "whole".  Left out, the usual one.
    tune: str | None = Field(None, max_length=20)
    voice: str = Field("male", pattern="^(male|female)$")
    style: str = Field("", max_length=2000)
    title: str | None = Field(None, max_length=200)
    lyrics: str = Field("", max_length=20_000)
    space_id: str = Field(DEFAULT_SPACE, max_length=64)
    # What the Cover page is set to, as a cover from it is made with; each left out is a new song's own.
    seed: int | None = Field(None, ge=0, le=MAX_SEED)
    max_duration: float | None = Field(None, ge=10, le=900)
    interpretation: str = "standard"
    realaudio: bool = True
    normalise: bool = False


# Taken from Expand's request onto the song it makes.  Not the time signature: the tune brings its own.
_EXPAND_KEEPS = (set(LoraSettingsMixin.model_fields) | set(AdvancedRenderSettingsMixin.model_fields)
                 | {"seed", "max_duration", "interpretation", "realaudio", "normalise"}) - {"target_meter"}


class JamRollIn(LoraSettingsMixin, AdvancedRenderSettingsMixin):
    title: str | None = Field(None, max_length=200)
    space_id: str = Field(DEFAULT_SPACE, max_length=64)
    base_take_id: str | None = Field(None, max_length=64)
    seed_take_id: str | None = Field(None, max_length=64)    # the take the Jam started from, when its own singer sings the pass
    # A short pass of a kept score can start at one of its sections (intro, verse, chorus…) rather than the top.
    start_section: str | None = Field(None, max_length=40)
    snippet: bool = True
    lock_score: bool = False
    instrumental: bool = True
    voice_gender: Literal["male", "female"] | None = None
    style: str = Field(config.DEFAULT_STYLE, max_length=2000)
    lyrics: str = Field("", max_length=20_000)
    brief: str | None = Field(None, max_length=1000)
    structure: str = Field("", max_length=4000)
    seed: int | None = Field(None, ge=0, le=MAX_SEED)
    max_duration: float = Field(40.0, ge=10, le=900)
    interpretation: str = "standard"
    variety: str = "normal"
    harmony: int = Field(1, ge=0, le=len(HARMONY_STEPS) - 1)
    realaudio: bool = True
    normalise: bool = True


def _style_lora_of(body) -> dict:
    """The style LoRA a create request asked for.  Both strengths are kept even
    when the name is empty, so an interrupted choice does not leave a take
    claiming a strength it never used."""
    name = (getattr(body, "style_lora", None) or "").strip() or None
    return {
        "style_lora": name,
        "style_lora_model": float(getattr(body, "style_lora_model", 1.0) or 0.0) if name else 1.0,
        "style_lora_clip": float(getattr(body, "style_lora_clip", 1.0) or 0.0) if name else 1.0,
    }


class ReplanIn(BaseModel):
    # Both optional: an omitted field keeps what the take already has.
    variety: str | None = None
    harmony: int | None = Field(None, ge=0, le=len(HARMONY_STEPS) - 1)
    sampler_steps: int | None = Field(None, ge=1, le=10000)
    avoid: str | None = Field(None, max_length=1000)
    target_key: str | None = Field(None, max_length=50)
    target_bpm: int | None = Field(None, ge=1, le=999)
    max_abc_tokens: int | None = Field(None, ge=1, le=8192)
    chord_hold_limit: int | None = Field(None, ge=0, le=64)
    chord_outside_bonus: float | None = Field(None, ge=0.0, le=20.0)
    chord_sections: int | None = Field(None, ge=0, le=1)
    follow_structure: int | None = Field(None, ge=0, le=1)
    voice_cues: int | None = Field(None, ge=0, le=1)
    target_lufs: float | None = Field(None, ge=-70.0, le=0.0)
    fade_out_seconds: float | None = Field(None, ge=0.1, le=60.0)
    cfg_scale: float | None = Field(None, ge=0.0)   # ComfyUI's node takes up to 100 and refuses more; yue2.cpp takes any
    target_meter: str | None = Field(None, pattern=r"^(4/4|2/4|3/4|6/8)?$")
    sampling: dict | None = None
    vocal_harmony: dict | None = None


class TakeIn(LoraSettingsMixin, AdvancedRenderSettingsMixin):
    # Harmony to add as it is rendered (vocalharmony.clean_pending): by section of the score, or by kind of section.
    vocal_harmony: dict | None = None
    source_id: str = Field(max_length=64)
    title: str | None = Field(None, max_length=200)
    # The take this one is kept inside (Checkpoints makes its takes that way); omitted, a take of its own.
    parent_id: str | None = Field(None, max_length=64)
    style: str = Field(config.DEFAULT_STYLE, max_length=2000)
    lyrics: str = Field("", max_length=20_000)
    abc: str | None = Field(None, max_length=200_000)
    mode: str = "full"
    seed: int | None = Field(None, ge=0, le=MAX_SEED)
    # Left out, the cap is the one in Settings.
    max_duration: float | None = Field(None, ge=10, le=900)
    cap_typed: bool | None = None
    space_id: str = Field(DEFAULT_SPACE, max_length=64)
    interpretation: str = "standard"
    realaudio: bool = True
    normalise: bool = False
    # Karaoke backing guide mode (chorus_lift, beat_1, half_bar, full, full_low), or None for a normal sung cover.
    karaoke: str | None = Field(None, max_length=32)


class InstrumentalIn(LoraSettingsMixin, AdvancedRenderSettingsMixin):
    title: str | None = Field(None, max_length=200)
    # The take this one is kept inside (Checkpoints makes its takes that way); omitted, a take of its own.
    parent_id: str | None = Field(None, max_length=64)
    style: str = Field(config.DEFAULT_STYLE, max_length=2000)
    structure: str = Field(instrumental.BARE, max_length=4000)
    # From a recording: its transcription is the score, as a cover's is, and its
    # sections the structure.  The score as the editor holds it, when sent.  With no recording, a score
    # of the person's own, played as it is.
    source_id: str | None = Field(None, max_length=64)
    abc: str | None = Field(None, max_length=200_000)
    seed: int | None = Field(None, ge=0, le=MAX_SEED)
    # Left out, the cap is the one in Settings.
    max_duration: float | None = Field(None, ge=10, le=900)
    cap_typed: bool | None = None
    auto_render: bool = False
    variety: str = "normal"
    harmony: int = Field(0, ge=0, le=len(HARMONY_STEPS) - 1)
    space_id: str = Field(DEFAULT_SPACE, max_length=64)
    interpretation: str = "standard"
    feel: str = "steady"
    realaudio: bool = True
    normalise: bool = False


class IdentityIn(BaseModel):
    name: str = Field(min_length=1, max_length=80)
    trigger_word: str = Field(min_length=2, max_length=40)
    description: str = Field("", max_length=400)
    voice: str = Field("", max_length=20)
    folder: str = Field(min_length=1, max_length=1000)
    consent: bool = False
    lora: str | None = Field(None, max_length=200)


PersonaIn = IdentityIn


class IdentityEdit(BaseModel):
    name: str | None = Field(None, min_length=1, max_length=80)
    trigger_word: str | None = Field(None, min_length=2, max_length=40)
    description: str | None = Field(None, max_length=400)
    voice: str | None = Field(None, max_length=20)
    lora: str | None = Field(None, max_length=200)


PersonaEdit = IdentityEdit


class IdentitySongEdit(BaseModel):
    include: bool | None = None
    # This song's sound, when it differs from the identity's. Empty means the identity's.
    description: str | None = Field(None, max_length=400)
    lyrics: str | None = Field(None, max_length=20_000)
    lyrics_checked: bool | None = None
    style_hint: str | None = Field(None, max_length=500)


PersonaSongEdit = IdentitySongEdit


class LLMTestIn(BaseModel):
    api_url: str | None = None
    api_key: str | None = None
    model: str | None = None


class RenderIn(BaseModel):
    # Optional: an omitted interpretation keeps the take's own.
    interpretation: str | None = None
    # A fresh seed for the same score: what to reach for when a take came out
    # wrong in a way the settings do not explain, such as an instrumental that
    # sang. The plan is kept; only the rendering of it changes.
    reseed: bool = False
    realaudio: bool | None = None
    normalise: bool | None = None
    # The score to render, for a Jam pass opened in the editor: written onto the new take made from the pass, never
    # onto the pass, which stays as it sounds in Roll History.
    abc: str | None = Field(None, max_length=200_000)
    identity_id: str | None = Field(None, max_length=64)
    persona_id: str | None = Field(None, max_length=64)
    voice_lora: str | None = Field(None, max_length=200)
    voice_lora_strength: float | None = None
    seed: int | None = Field(None, ge=0, le=MAX_SEED)
    # Semitones to move the sung melody before rendering: a tune written for one voice sung by another (a male
    # voice an octave below a female one).  The backing moves only as far as the key must (transpose.move_vocal).
    vocal_shift: int | None = Field(None, ge=-24, le=24)
    # What the editor shows, so a render is made from that rather than from what
    # the take last had. Each omitted field keeps the take's own.
    style: str | None = Field(None, max_length=2000)
    max_duration: float | None = Field(None, ge=10, le=900)
    cap_typed: bool | None = None      # typed by hand, so it is not raised to fit the score
    mode: str | None = None
    style_lora: str | None = Field(None, max_length=200)
    style_lora_model: float | None = Field(None, ge=0.0, le=3.0)
    style_lora_clip: float | None = Field(None, ge=0.0, le=3.0)
    sampler_steps: int | None = Field(None, ge=1, le=10000)
    avoid: str | None = Field(None, max_length=1000)
    target_key: str | None = Field(None, max_length=50)
    target_bpm: int | None = Field(None, ge=1, le=999)
    max_abc_tokens: int | None = Field(None, ge=1, le=8192)
    chord_hold_limit: int | None = Field(None, ge=0, le=64)
    chord_outside_bonus: float | None = Field(None, ge=0.0, le=20.0)
    chord_sections: int | None = Field(None, ge=0, le=1)
    follow_structure: int | None = Field(None, ge=0, le=1)
    voice_cues: int | None = Field(None, ge=0, le=1)
    target_lufs: float | None = Field(None, ge=-70.0, le=0.0)
    fade_out_seconds: float | None = Field(None, ge=0.1, le=60.0)
    cfg_scale: float | None = Field(None, ge=0.0)   # ComfyUI's node takes up to 100 and refuses more; yue2.cpp takes any
    target_meter: str | None = Field(None, pattern=r"^(4/4|2/4|3/4|6/8)?$")
    sampling: dict | None = None
    vocal_harmony: dict | None = None
    # The recorded voice the editor shows: "" for none, omitted to keep the take's own.
    voice_id: str | None = Field(None, max_length=64)
    voice_mix: dict | None = None
    # Harmony to add as it is rendered (vocalharmony.clean_pending): {} for none, omitted to keep the take's own.
    vocal_harmony: dict | None = None
    # Karaoke backing guide mode: "" or None to render sung again, omitted to keep the take's own.
    karaoke: str | None = Field(None, max_length=32)


class WordsIn(RenderIn):
    lyrics: str = Field(max_length=20_000)
    brief: str | None = Field(None, max_length=1000)
    # The score as the editor holds it, so an edit to it goes with the words and the
    # original keeps its own. Omitted, the take's score is used.
    abc: str | None = Field(None, max_length=200_000)
    title: str | None = Field(None, max_length=200)
    # "song": a cover's score made into a song from a prompt (the editor switched to Song), not another cover.
    kind: Literal["song"] | None = None


class RearrangeIn(RenderIn):
    # The score as the editor holds it, with its sections changed.
    abc: str = Field(max_length=200_000)
    title: str | None = Field(None, max_length=200)
    kind: Literal["song"] | None = None     # as for WordsIn
    lyrics: str | None = Field(None, max_length=20_000)   # with kind: the words as the editor holds them


class VariationsIn(BaseModel):
    interpretations: list[str] = Field(min_length=1, max_length=len(INTERPRETATIONS))
    # The music stage's sampling values set by hand, kept on every variation over its interpretation's own.  Off,
    # each is heard as its interpretation alone.
    keep_sampling: bool = False
    # For these takes only; omitted, each keeps the original's.
    max_duration: float | None = Field(None, ge=10, le=900)
    cap_typed: bool | None = None
    realaudio: bool | None = None
    normalise: bool | None = None
    identity_id: str | None = Field(None, max_length=64)
    persona_id: str | None = Field(None, max_length=64)
    voice_lora: str | None = Field(None, max_length=200)
    voice_lora_strength: float | None = None


class LyricsIn(BaseModel):
    brief: str = Field(min_length=1, max_length=1000)
    style: str = Field("", max_length=2000)
    structure: str = lyrics.DEFAULT_STRUCTURE
    # The sections as built in the editor; when given, they are the structure.
    sections: list[str] | None = Field(None, min_length=1, max_length=40)
    lines: int = Field(lyrics.DEFAULT_LINES, ge=2, le=12)
    feel: str = lyrics.DEFAULT_FEEL
    seed: int | None = Field(None, ge=0, le=2**32 - 1)
    # Words there already, for one section of the structure: kept as they are, with the others written to go with them.
    given: str | None = Field(None, max_length=4000)
    given_section: Literal["chorus", "verse"] = "chorus"


class SpaceIn(BaseModel):
    name: str = Field(min_length=1, max_length=60)


class StyleIn(BaseModel):
    name: str = Field(min_length=1, max_length=60)
    prompt: str = Field(min_length=1, max_length=2000)


class StyleWriteIn(BaseModel):
    prompt: str = Field(min_length=1, max_length=2000)
    instrumental: bool = False
    seed: int | None = Field(None, ge=0, le=2**32 - 1)


class MoveIn(BaseModel):
    space_id: str = Field(max_length=64)


class StemsIn(BaseModel):
    # All optional: an omitted field means "use what Settings says", not a hard
    # coded default, which is why these are None rather than "wav" and friends.
    model: str | None = None
    stems: list[str] = []
    format: str | None = None
    save_dir: str | None = Field(None, max_length=1000)
    download_ok: bool = False


class SettingIn(BaseModel):
    key: str
    value: str = Field(max_length=1000)


# ------------------------------------------------------------------ page, state
def _asset_version() -> str:
    """Asset version query string for static cache busting. Includes mtime of core assets
    so browsers automatically fetch updated scripts without needing manual hard-reloads."""
    try:
        # Every script and the style sheet: one changed alone (the visualizer's, say) must still reach the browser.
        # The string tables as well: a page holding an old one would keep the old words.
        stamp = max(int(p.stat().st_mtime) for p in [*STATIC_DIR.glob("*.js"), STATIC_DIR / "styles.css",
                                                      *STATIC_DIR.glob("locales/*.json")] if p.exists())
        return f"{config.VERSION}.{stamp}"
    except (OSError, ValueError):
        return config.VERSION


def _page(name: str, request: Request) -> HTMLResponse:
    """A page with its asset versions and its language (app/locales.py)."""
    content = (STATIC_DIR / name).read_text(encoding="utf-8").replace("{{VERSION}}", _asset_version())
    chosen = setting_value("ui.language")
    code = locales.resolve(chosen, request.headers.get("accept-language"))
    return HTMLResponse(locales.localise_page(content, code, chosen in locales.LOCALES))


@app.get("/")
def index(request: Request) -> HTMLResponse:
    return _page("index.html", request)


@app.get("/guide")
def guide(request: Request) -> HTMLResponse:
    """The user guide, which is markdown on disk and rendered in the browser.

    It is served from a tidy path rather than /static/guide.html because it is a
    page people are sent to, and because the markdown itself stays readable in
    the repository and on GitHub.  In the app's language where the guide has
    been translated (``static/guides/<code>.md``), else the English as written."""
    chosen = setting_value("ui.language")
    code = locales.resolve(chosen, request.headers.get("accept-language"))
    translated = STATIC_DIR / "guides" / f"{code}.md"
    source = f"/static/guides/{code}.md" if translated.is_file() else "/static/guide.md"
    content = (STATIC_DIR / "guide.html").read_text(encoding="utf-8").replace("{{VERSION}}", _asset_version())
    return HTMLResponse(locales.localise_page(content.replace("{{GUIDE}}", source), code, chosen in locales.LOCALES))


@app.get("/logs")
def logs_page(request: Request) -> HTMLResponse:
    """Standalone live logs viewer in its own window or tab."""
    return _page("logs.html", request)


@app.get("/api/health")
def health() -> dict:
    return {"ok": True, "engine": ENGINE.online, "version": config.VERSION, "branch": config.get_branch()}


@app.get("/api/logs")
def get_logs(
    level: str | None = None,
    search: str | None = None,
    source: str | None = None,
    limit: int = 200,
    since_id: int | None = None,
) -> dict:
    return logging_setup.get_recent_logs(level=level, search=search, source=source, limit=limit, since_id=since_id)


class ClientErrorIn(BaseModel):
    message: str = Field("", max_length=2000)
    source: str = Field("", max_length=300)
    line: int = 0
    column: int = 0
    stack: str = Field("", max_length=4000)
    page: str = Field("", max_length=300)


_CLIENT_ERRORS: collections.deque[float] = collections.deque(maxlen=30)


@app.post("/api/logs/client")
def client_error(body: ClientErrorIn) -> dict:
    """A script error in the browser, which otherwise lives only in its console.  The page
    sends at most twenty a load; this takes at most thirty a minute from all of them."""
    now = time.time()
    if len(_CLIENT_ERRORS) == _CLIENT_ERRORS.maxlen and now - _CLIENT_ERRORS[0] < 60:
        return {"logged": False}
    _CLIENT_ERRORS.append(now)
    where = f" ({body.source}:{body.line}:{body.column})" if body.source else ""
    first = " | ".join(line.strip() for line in body.stack.splitlines()[1:3] if line.strip())
    log.warning("Browser error on %s: %s%s%s", body.page or "/", body.message[:300], where,
                f" | {first[:300]}" if first else "")
    return {"logged": True}


@app.get("/api/logs/download")
def download_logs():
    if not logging_setup.LOG_FILE_PATH or not logging_setup.LOG_FILE_PATH.exists():
        raise HTTPException(404, "No log file found")
    return FileResponse(
        logging_setup.LOG_FILE_PATH,
        media_type="text/plain",
        filename="yeufonic.log",
    )


def _shorten(text: str, limit: int) -> str:
    """Cut at the last whole word that fits, and say it was cut.  A line that
    stops mid-word reads like something went wrong with the prompt."""
    text = " ".join((text or "").split())
    if len(text) <= limit:
        return text
    cut = text[:limit].rsplit(" ", 1)[0] or text[:limit]
    return cut + "\u2026"


def _job_title(kind: str, ref_id: str) -> str | None:
    if kind in jobs.IDENTITY_FIELDS or kind in ("identity_prep", "persona_prep"):
        row = one("SELECT title, file FROM identity_songs WHERE id = ?", (ref_id,))
        label = {"identity_score": "key and tempo", "identity_style": "style",
                 "persona_score": "key and tempo", "persona_style": "style",
                 "identity_prep": "vocal & lyrics", "persona_prep": "vocal & lyrics"}.get(kind, "analysis")
        title = (row["title"] or row["file"]) if row else None
        return f"{label.capitalize()}: {title}" if title else None
    if kind == "lyrics":
        record = LYRICS.get(ref_id)
        return ("Lyrics: " + _shorten(record["brief"], 60)) if record else None
    if kind == "style":
        record = STYLE_DRAFTS.get(ref_id)
        return ("Style: " + _shorten(record["prompt"], 60)) if record else None
    if kind == "carry":
        record = jobs.CARRIES.get(ref_id)
        return record["title"] if record else None
    if kind == "art":
        row = one("SELECT title FROM takes WHERE id = ?", (ref_id,))
        return f"Picture: {row['title']}" if row else None
    if kind == "animate":
        job = animation.JOBS.get(ref_id)
        row = one("SELECT title FROM takes WHERE id = ?", (job["take_id"],)) if job else None
        return row["title"] if row else None
    if kind == "voice":
        voice = persona.one(ref_id)
        return voice["name"] if voice else None   # the job's own label says it is a voice
    if kind == "transcribe":
        row = one("SELECT title FROM sources WHERE id = ?", (ref_id,))
    else:
        row = one("SELECT title FROM takes WHERE id = ?", (ref_id,))
    return row["title"] if row else None


def _stage_label_for(kind: str | None, stage: str | None) -> str | None:
    if not stage:
        return None
    if kind == "style":
        if stage == "CLIPLoader":
            return "Loading the style writer"
        if stage == "TextGenerate":
            return "Writing style"
    return stage_label(stage)


def queue_view() -> list[dict]:
    """Everything ahead of and behind the GPU: the engine's own queue, running first,
    then the app's jobs that have not been sent yet.  Jobs sent to the engine by
    something else are listed too, without a title, since only their kind is known."""
    now = time.time()
    running = dict(CURRENT)   # as it stands: the job can end while this is put together
    items = []
    for entry in ENGINE.queue:
        item = {"state": entry["state"], "kind": entry["kind"], "outside": not entry["mine"],
                "client": None if entry["mine"] else (entry["client"] or "unknown"),
                "since": entry["running_since"] if entry["state"] == "running" else entry["queued_at"]}
        if entry["mine"] and running.get("prompt_id") == entry["prompt_id"]:
            item.update({"id": running["id"], "kind": running["kind"], "title": _job_title(running["kind"], running["id"])})
            if entry["state"] == "running":
                snap = ENGINE.snapshot(entry["prompt_id"])
                item.update({"progress": snap.get("progress"),
                             "label": _stage_label_for(running["kind"], snap.get("stage"))})
            if running["kind"] == "animate":
                anim = animation.JOBS.get(running["id"]) or {}
                if anim.get("take_id"):
                    item["take_id"] = anim["take_id"]
                if anim.get("progress") is not None:
                    item["progress"] = anim["progress"]
                if anim.get("stage"):
                    item["label"] = anim["stage"]
                if (anim.get("parts") or 0) > 1:
                    item["parts"] = [anim.get("parts_done") or 0, anim["parts"]]
        elif entry["mine"] and entry["kind"] == "separate" and CURRENT_STEMS.get("kind") == "stems":
            stem_view = _current_stems_view()
            if stem_view and stem_view.get("kind") == "stems":
                item.update({
                    "id": stem_view["id"],
                    "title": stem_view["title"],
                    "take_id": stem_view.get("take_id"),
                    "progress": stem_view.get("progress"),
                    "note": stem_view.get("stage") or "Separating (GPU)",
                })
        elif entry["mine"] and entry["kind"] == "align":
            sync_view = _current_sync_view()
            if sync_view:
                item.update({
                    "id": sync_view["take_id"],
                    "title": sync_view["title"],
                    "take_id": sync_view["take_id"],
                    "progress": sync_view.get("progress"),
                    "note": sync_view.get("stage") or "Aligning lyrics to vocal",
                })
        elif entry["mine"] and not entry["client"].startswith(ENGINE.client_id):
            item["note"] = "sent before the app restarted"
        items.append(item)
    running_anim = next((j for j in list(animation.JOBS.values()) if j.get("state") == "running"), None)
    if running.get("id") and running.get("kind") and not running.get("prompt_id"):
        cur_item = {
            "state": "running",
            "kind": running["kind"],
            "outside": False,
            "client": None,
            "since": running.get("started", now),
            "id": running["id"],
            "title": _job_title(running["kind"], running["id"]),
            "label": running.get("label") or "External LLM",
            "progress": running.get("progress"),
        }
        if running["kind"] == "animate":
            anim = animation.JOBS.get(running["id"]) or {}
            if anim.get("take_id"):
                cur_item["take_id"] = anim["take_id"]
            cur_item["making"] = animation.making(anim)
            if anim.get("stage"):
                cur_item["label"] = anim["stage"]
            if anim.get("progress") is not None:
                cur_item["progress"] = anim["progress"]
            if (anim.get("parts") or 0) > 1:
                cur_item["parts"] = [anim.get("parts_done") or 0, anim["parts"]]
        items.append(cur_item)
    elif not running.get("id") and running_anim:
        anim_item = {
            "state": "running",
            "kind": "animate",
            "outside": False,
            "client": None,
            "since": running_anim.get("started") or running_anim.get("created") or now,
            "id": running_anim["id"],
            "take_id": running_anim.get("take_id"),
            "title": _job_title("animate", running_anim["id"]),
            "label": running_anim.get("stage") or "Making the video",
            "progress": running_anim.get("progress"),
            "making": animation.making(running_anim),
        }
        if (running_anim.get("parts") or 0) > 1:
            anim_item["parts"] = [running_anim.get("parts_done") or 0, running_anim["parts"]]
        items.append(anim_item)
    elif not running.get("id") and jobs.CURRENT_IDENTITY.get("id"):
        cid = jobs.CURRENT_IDENTITY["id"]
        items.append({
            "state": "running",
            "kind": "identity_prep",
            "outside": False,
            "client": None,
            "since": jobs.CURRENT_IDENTITY.get("started", now),
            "id": cid,
            "title": _job_title("identity_prep", cid),
            "label": jobs.CURRENT_IDENTITY.get("stage") or "Preparing recording",
            "progress": jobs.CURRENT_IDENTITY.get("progress"),
        })
    for job in jobs.waiting_jobs():
        if job["kind"] in jobs.IDENTITY_FIELDS:
            song = one(f"SELECT {jobs.IDENTITY_FIELDS[job['kind']]} AS status FROM identity_songs WHERE id = ?", (job["id"],))
            row = {"title": _job_title(job["kind"], job["id"]), "status": song["status"]} if song else None
        elif job["kind"] in ("identity_prep", "persona_prep"):
            song = one("SELECT vocals_state, lyrics_state FROM identity_songs WHERE id = ?", (job["id"],))
            status = "queued" if song and ("queued" in (song["vocals_state"], song["lyrics_state"])) else "done"
            row = {"title": _job_title(job["kind"], job["id"]), "status": status} if song else None
        elif job["kind"] == "lyrics":
            draft = LYRICS.get(job["id"])
            row = {"title": _job_title("lyrics", job["id"]), "status": draft["status"]} if draft else None
        elif job["kind"] == "style":
            draft = STYLE_DRAFTS.get(job["id"])
            row = {"title": _job_title("style", job["id"]), "status": draft["status"]} if draft else None
        elif job["kind"] == "carry":
            draft = jobs.CARRIES.get(job["id"])
            row = {"title": draft["title"], "status": draft["status"]} if draft else None
        elif job["kind"] == "transcribe":
            row = one("SELECT title, transcribe_state AS status FROM sources WHERE id = ?", (job["id"],))
        elif job["kind"] == "art":
            row = {"title": _job_title("art", job["id"]), "status": artwork.info(job["id"])["state"]}
        elif job["kind"] == "animate":
            anim = animation.JOBS.get(job["id"])
            row = {"title": _job_title("animate", job["id"]), "status": anim["state"],
                   "take_id": anim.get("take_id")} if anim else None
        elif job["kind"] == "voice":
            voice = persona.one(job["id"])
            row = {"title": _job_title("voice", job["id"]),
                   "status": "queued" if voice and voice["state"] == "training" else "done"} if voice else None
        else:
            row = one("SELECT title, status FROM takes WHERE id = ?", (job["id"],))
        if not row or row["status"] != "queued":
            continue   # deleted or cancelled while it waited; the worker will skip it
        title = row["title"]
        q_item = {"state": "waiting", "kind": job["kind"], "id": job["id"], "title": title,
                  "outside": False, "client": None, "since": None}
        if row.get("take_id"):
            q_item["take_id"] = row["take_id"]
        items.append(q_item)
    for item in items:
        item["seconds"] = round(now - item["since"], 1) if item.get("since") else None
        item.pop("since", None)
    return items


def _learned_style(song: dict, corpus: dict) -> str:
    """A corpus song's training caption, less the trigger word and the tempo the page
    adds: the same parts, and the same override, as the export in _identity_view."""
    return identities.caption("", song["description"] or corpus["description"] or "", corpus["voice"] or "",
                              song["key"], None, song["style_hint"] or "")


def _lora_corpus_styles() -> dict[str, list[dict]]:
    """Map each identity's LoRA filename to its included songs' learned styles.

    Each one is the song's training caption, less the trigger word the page puts in
    front and the tempo it puts after.  A LoRA learns the sound together with the
    words it was captioned with, so a style that drops the corpus's description or
    the voice asks it for something it never saw, and it falls back to stock."""
    try:
        identity_rows = rows("SELECT id, lora, description, voice FROM identities WHERE lora IS NOT NULL AND lora != ''")
        if not identity_rows:
            return {}
        iden_map = {r["id"]: r for r in identity_rows}
        placeholders = ",".join("?" * len(iden_map))
        all_songs = rows(
            f"SELECT identity_id, title, style_hint, tempo, key, description FROM identity_songs "
            f"WHERE identity_id IN ({placeholders}) AND include = 1 ORDER BY position, id",
            tuple(iden_map.keys()),
        )
        out: dict[str, list[dict]] = {}
        seen_per_lora: dict[str, set] = {}
        for s in all_songs:
            iden = iden_map.get(s["identity_id"])
            if not iden:
                continue
            lora_name = iden["lora"]
            prompt = _learned_style(s, iden)
            if not prompt:
                continue
            seen = seen_per_lora.setdefault(lora_name, set())
            if (prompt, s["tempo"]) in seen:
                continue
            seen.add((prompt, s["tempo"]))
            out.setdefault(lora_name, []).append({
                "title": s["title"], "prompt": prompt, "hint": s["style_hint"] or "",
                "tempo": s["tempo"], "key": s["key"]
            })
        return out
    except Exception as err:
        log.warning("could not query corpus styles for loras: %s", err)
        return {}


_CORPUS_STYLES: dict = {"generation": None, "styles": {}, "tag": ""}


def _corpus_styles_kept() -> tuple[dict[str, list[dict]], str]:
    """The learned styles, worked out again only when the database has changed, and a tag that changes with them.
    The state poll carries them every two seconds, and rebuilding them was most of what it cost."""
    generation = db_module.generation()
    if _CORPUS_STYLES["generation"] != generation:
        styles = _lora_corpus_styles()
        _CORPUS_STYLES.update(generation=generation, styles=styles,
                              tag=hashlib.sha1(json.dumps(styles, sort_keys=True).encode()).hexdigest()[:16])
    return _CORPUS_STYLES["styles"], _CORPUS_STYLES["tag"]


def _catalogue_with_styles(tagged: list | None = None) -> list[dict]:
    """The LoRA catalogue with each one's learned styles.  `tagged`, when given, gets a short summary that changes
    whenever the catalogue does, without its styles written out (see state())."""
    items = loras.catalogue(ENGINE.options.get("loras", []))
    corpus_styles, styles_tag = _corpus_styles_kept()
    if tagged is not None:
        tagged.append(styles_tag)
        tagged.append(json.dumps(items, sort_keys=True, default=str))
    for item in items:
        # A checkpoint was trained on the same captions as its LoRA, so it takes the same chips.
        styles = corpus_styles.get(item["name"]) or corpus_styles.get(loras.run_lora(item["name"]))
        if styles:
            item["styles"] = styles
    return items


class UpdateSeenIn(BaseModel):
    version: str | None = None


class UpdateOpenIn(BaseModel):
    url: str


@app.post("/api/update/check")
async def update_check() -> dict:
    """Ask now, whatever the daily setting says: this is the menu's Check for updates.
    The answer is in the reply, so the page can say it where the click happened."""
    return await update.check(force=True)


@app.post("/api/update/seen")
def update_seen(body: UpdateSeenIn) -> dict:
    """The notice has been read, so it is not shown again for this release."""
    return update.mark_seen(body.version)


@app.post("/api/update/open")
def update_open(body: UpdateOpenIn) -> dict:
    """Open an update link in the default desktop browser rather than inside the
    application's tile-less window, so downloads and SmartScreen prompts are handled
    by the user's primary browser and detached from the launcher."""
    url = body.url.strip()
    if not (url.startswith("http://") or url.startswith("https://")):
        raise HTTPException(status_code=400, detail="Invalid URL")
    if hasattr(os, "startfile"):
        try:
            update.open_link(url)
            return {"opened": True}
        except Exception as exc:
            log.warning("Could not open update URL via system shell: %s", exc)
    return {"opened": False}


@app.post("/api/update/download")
async def update_download() -> dict:
    """Start downloading the update installer directly in the background."""
    try:
        return await update.start_download()
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except Exception as exc:
        log.warning("Could not start update download: %s", exc)
        raise HTTPException(status_code=500, detail=str(exc))


@app.get("/api/update/download")
def update_download_status() -> dict:
    """Current state of the in-app update installer download."""
    return update.download_state()


@app.post("/api/update/download/cancel")
def update_download_cancel() -> dict:
    """Cancel an ongoing update download."""
    return update.cancel_download()


@app.post("/api/update/launch")
def update_launch() -> dict:
    """Launch the downloaded installer."""
    try:
        launched = update.launch_installer()
        return {"launched": launched}
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@app.post("/api/update/reveal")
def update_reveal() -> dict:
    """Reveal the downloaded installer in Windows Explorer."""
    try:
        revealed = update.reveal_installer()
        return {"revealed": revealed}
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))



def _current_stems_view() -> dict | None:
    """Running or queued stem separation job for the header progress pill."""
    queued = int((one("SELECT COUNT(*) AS n FROM stem_sets WHERE status = 'queued'") or {}).get("n") or 0)
    if CURRENT_STEMS:
        kind = CURRENT_STEMS.get("kind") or "stems"
        set_id = CURRENT_STEMS.get("id")
        elapsed = round(time.time() - CURRENT_STEMS.get("started", time.time()), 1)
        if kind == "stems" and set_id:
            row = one(
                "SELECT id, take_id, source_id, title, model, status, stage, progress FROM stem_sets WHERE id = ?",
                (set_id,),
            )
            if row:
                return {
                    "id": row["id"],
                    "kind": "stems",
                    "title": row["title"] or CURRENT_STEMS.get("title") or "",
                    "take_id": row["take_id"],
                    "model": row["model"],
                    "stage": row["stage"] or row["status"],
                    "progress": float(row["progress"] or 0.0),
                    "elapsed": elapsed,
                    "queued": queued,
                }
        return {
            "id": set_id,
            "kind": kind,
            "title": CURRENT_STEMS.get("title") or "",
            "elapsed": elapsed,
            "queued": queued,
        }
    if queued > 0:
        row = one(
            "SELECT id, take_id, source_id, title, model, status, stage, progress "
            "FROM stem_sets WHERE status = 'queued' ORDER BY created_at ASC LIMIT 1"
        )
        if row:
            return {
                "id": row["id"],
                "kind": "stems",
                "title": row["title"] or "",
                "take_id": row["take_id"],
                "model": row["model"],
                "stage": row["stage"] or "Queued",
                "progress": float(row["progress"] or 0.0),
                "elapsed": 0.0,
                "queued": max(0, queued - 1),
            }
    return None


def _current_sync_view() -> dict | None:
    """Running forced lyric-alignment job for the header progress pill."""
    for take_id, st in list(jobs.CURRENT_SYNC.items()):
        if st and not st.get("done"):
            return {
                "take_id": take_id,
                "title": st.get("title") or take_id,
                "stage": st.get("stage") or "Aligning lyrics to vocal",
                "progress": float(st.get("progress") or 0.0),
                "elapsed": round(time.time() - float(st.get("started_at") or time.time()), 1),
            }
    return None


@app.get("/api/state")
def state(options_tag: str = Query("", max_length=40), settings_tag: str = Query("", max_length=40)) -> Response:
    """Served from what the keeper last saw, so a page poll never waits on the engine.

    `options` (the LoRA catalogue with every learned style: hundreds of kilobytes) and `settings` change rarely, and
    the page asks every two seconds: each comes with a tag, and a page that sends back the tag it holds is told
    `"options": null` (or settings) while nothing in it has changed.  A page that sends none gets everything."""
    payload = _state_payload()
    lora_tag: list = []
    options = payload["options"]
    options["loras"] = _catalogue_with_styles(lora_tag)
    rest = {k: v for k, v in options.items() if k != "loras"}
    payload["options_tag"] = hashlib.sha1(("\n".join(lora_tag) + json.dumps(rest, sort_keys=True, default=str)).encode()).hexdigest()[:20]
    payload["settings_tag"] = hashlib.sha1(json.dumps(payload["settings"], sort_keys=True, default=str).encode()).hexdigest()[:20]
    if options_tag and options_tag == payload["options_tag"]:
        payload["options"] = None
    if settings_tag and settings_tag == payload["settings_tag"]:
        payload["settings"] = None
    # Written out here rather than walked by FastAPI's encoder, which took as long as building it.
    return Response(json.dumps(payload, separators=(",", ":"), default=str), media_type="application/json")


def _state_payload() -> dict:
    training = _training_run()
    current = None
    running = dict(CURRENT)   # as it stands: the job can end while this is put together
    if running.get("kind") and running.get("id"):   # a job half-cleared by a stop is no job, not a failed poll
        current = {
            **ENGINE.snapshot(running.get("prompt_id")),
            "kind": running["kind"],
            "id": running["id"],
        }
        # A job the engine is not running (a voice training, an external LLM) has no snapshot of its own: its time
        # and progress are the app's, and the empty snapshot's 0 must not stand in for them.
        if not running.get("prompt_id"):
            current["elapsed"] = round(time.time() - running.get("started", time.time()), 1)
            if running.get("progress") is not None:
                current["progress"] = running["progress"]
        current["early"] = early.heard(running["id"]) if running["kind"] == "render" else None
        if running.get("label"):
            current["label"] = running["label"]
        elif current.get("stage"):
            current["label"] = _stage_label_for(running.get("kind"), current["stage"])
        current["title"] = _job_title(running["kind"], running["id"])
        if running["kind"] == "animate":      # the video model's parts, each its own engine job: how many are made
            anim = animation.JOBS.get(running["id"]) or {}
            if anim.get("take_id"):
                current["take_id"] = anim["take_id"]
            current["making"] = animation.making(anim)
            if (anim.get("parts") or 0) > 1:
                current["parts"] = [anim.get("parts_done") or 0, anim["parts"]]
            if anim.get("progress") is not None:
                current["progress"] = anim["progress"]
            if anim.get("stage"):
                current["label"] = anim["stage"]
            if anim.get("started"):
                current["elapsed"] = round(time.time() - anim["started"], 1)
    elif (running_anim := next((j for j in list(animation.JOBS.values()) if j.get("state") == "running"), None)):
        # Keep the top-bar video pill continuous between shots, during vocal/beat prep, and during final ffmpeg mux.
        current = {
            "kind": "animate",
            "id": running_anim["id"],
            "take_id": running_anim.get("take_id"),
            "title": _job_title("animate", running_anim["id"]),
            "elapsed": round(time.time() - (running_anim.get("started") or running_anim.get("created") or time.time()), 1),
            "label": running_anim.get("stage") or "Making the video",
            "stage": running_anim.get("stage") or "Making the video",
            "progress": running_anim.get("progress") or 0.0,
            "making": animation.making(running_anim),
        }
        if (running_anim.get("parts") or 0) > 1:
            current["parts"] = [running_anim.get("parts_done") or 0, running_anim["parts"]]
    elif jobs.CURRENT_IDENTITY.get("id"):
        cid = jobs.CURRENT_IDENTITY["id"]
        stg = jobs.CURRENT_IDENTITY.get("stage") or "Preparing recording"
        current = {
            "kind": "identity_prep",
            "id": cid,
            "title": _job_title("identity_prep", cid),
            "elapsed": round(time.time() - jobs.CURRENT_IDENTITY.get("started", time.time()), 1),
            "label": stg,
            "stage": stg,
            "progress": jobs.CURRENT_IDENTITY.get("progress"),
        }

    engine_gpu = ENGINE.gpu() if ENGINE.online else None
    built = engine_build(ENGINE.stats) if ENGINE.online else None
    return {
        "version": config.VERSION,
        "build": config.BUILD,
        "branch": config.get_branch(),
        # Which scripts a page loaded now would get: a page still open from before an update compares
        # this with its own and asks to be reloaded.
        "assets": _asset_version(),
        "pictures": artwork.automatic(),
        "pictures_possible": artwork.possible(),
        # Whether a picture can be made now when asked for, with pictures for new takes on or off.
        "pictures_drawable": artwork.drawing_problem() is None,
        # Which sizes of FLUX.2 klein this PC can draw with, and the one that draws: Settings say when the size
        # chosen is not there and the other draws instead.
        "klein": {"installed": sorted((ENGINE.options or {}).get("klein") or {}), "drawing": artwork.klein_size(),
                  "engine": ENGINE.kind},
        "model": config.CHECKPOINT_LABELS.get(config.CHECKPOINT, config.CHECKPOINT),
        # The model a LoRA would learn from, which the Train window's memory note goes by.
        "train_model": config.CHECKPOINT_LABELS.get(jobs.training_checkpoint(), jobs.training_checkpoint()),
        # The engine's PyTorch and CUDA, for About, which also says when the low-memory model is slow on it.
        "engine_build": built,
        "model_slow": model_slow(built),
        # Whether a newer release is out, and what to do about it: a background task keeps
        # this current, and this route only ever reads it.
        "update": update.state(),
        "llm_status": llm.alert_state(),
        "settings": settings_payload(),
        "system": {
            "cpu": system_stats.get_cpu_percent(),
            "gpu": system_stats.get_gpu_percent(engine_gpu=engine_gpu),
        },
        "engine": {
            "url": config.ENGINE_URL,
            # ComfyUI, or yue2.cpp: the page says what needs the other one.
            "kind": ENGINE.kind,
            "name": ENGINE.name,
            "version": (getattr(ENGINE, "props", None) or {}).get("version"),
            "online": ENGINE.online,
            "starting": ENGINE.starting,
            "stuck": bool(ENGINE.stuck_on),
            "error": ENGINE.last_error,
            "compat": ENGINE.compat,
            "queue": ENGINE.queue_counts,
            "gpu": engine_gpu,
            # Why it would not start, when its start script said (a driver too old for its PyTorch).
            "problem": None if ENGINE.online else start_problem(),
        },
        "current": current,
        # A LoRA being trained holds the card, so the page disables the rest while it
        # reports: a training run, how far along, and what it has cost so far.
        "training": None if not training else {
            "id": training["id"],
            "identity_id": training["identity_id"],
            "lora_name": training["lora_name"],
            "state": training["state"],
            "steps": training["steps"],
            "rank": training["rank"],
            "stage": training["stage"],
            "progress": training["progress"],
            "elapsed": round(time.time() - training["started_at"], 1) if training["started_at"] else 0,
        },
        "queue": queue_view(),
        "stems": {
            "available": stems.installed(),
            "engine": setting_value("stems.engine"),
            "models": [{"id": k, "label": v["label"], "stems": v["stems"], "engine": v["engine"]} for k, v in stems.MODELS.items()],
            "formats": stems.FORMATS,
            "gpu_roformer": jobs._can_separate_on_engine("bs_roformer"),
            "avg_seconds": float(get_setting("avg_stems_seconds", "0") or 0),
            "current": _current_stems_view(),
        },
        "sync_current": _current_sync_view(),
        "options": {
            "default_style": config.DEFAULT_STYLE,
            "avg_render_seconds": float(get_setting("avg_render_seconds", "0") or 0),
            "interpretations": [{"id": key, "name": INTERPRETATION_NAMES[key]} for key in INTERPRETATIONS],
            "lyric_structures": [{"id": key, "sections": value, "hint": lyrics.HINTS.get(key, "")} for key, value in lyrics.STRUCTURES.items()],
            "lyric_sections": sorted(lyrics.TAGS, key=["intro", "verse", "pre-chorus", "chorus", "bridge", "interlude", "outro"].index),
            "lyric_lines": lyrics.DEFAULT_LINES,
            "lyric_feels": [{"id": key, "label": f"{value[0]} ({lyrics.FEEL_SYLLABLES[key]} syllables)", "hint": value[2]}
                            for key, value in lyrics.FEELS.items()],
            "lyrics_available": bool(llm.is_external_enabled() or ENGINE.options.get("lyrics", False)),
            "llm_provider": llm.get_config()["provider"],
            "instrumental_available": ENGINE.options.get("instrumental", False),
            "music_video": jobs.can_ltx(),
            "realaudio": ENGINE.options.get("realaudio", False),
            "loras": None,      # filled in by state(), with its tag
            "harmony_steps": HARMONY_STEPS,
            # Unknown until the engine has been read, so only a confirmed absence disables it.
            "harmony_available": ENGINE.options.get("harmony", False) or not ENGINE.options_loaded,
            # Follow the style (the music stage's guidance): yue2.cpp, and a ComfyUI from 2026-10 on.
            "cfg_available": bool(ENGINE.options.get("cfg")),
            "sampling": sampling_presets(),
            # A recorded tune held in a plan: the harmony node's newer inputs.
            "hook_available": ENGINE.options.get("hook", False) or not ENGINE.options_loaded,
            # Both switches and the engine's node, so the page never offers a button
            # that would answer 501.  See config.TRAINING_ENABLED.
            "training_available": config.TRAINING_ENABLED and ENGINE.options.get("trainer", False),
            "engine_kind": ENGINE.kind,
            "weak_render_db": config.WEAK_RENDER_DB,
        },
    }


# ----------------------------------------------------------------------- sources
@app.get("/api/sources")
def list_sources(origin: str | None = None) -> list[dict]:
    where = "WHERE origin = ?" if origin else ""
    args = (origin,) if origin else ()
    got = rows(
        f"""SELECT id, title, filename, created_at, transcribe_state, transcribe_error, duration,
                  abc, abc_updated_at, lyrics_state, origin, instrument, take_id, (lyrics IS NOT NULL AND lyrics != '') AS has_lyrics,
                  (abc IS NOT NULL AND abc != '') AS has_score,
                  (SELECT COUNT(*) FROM takes t WHERE t.source_id = sources.id) AS take_count
           FROM sources {where} ORDER BY created_at DESC""",
        args
    )
    for item in got:
        # What the score says the music lasts, so the page can weigh it against the
        # recording without asking for the whole score.
        found = score.estimate(item.pop("abc") or "")
        item["score_seconds"] = found["seconds"] if found else None
        item["score_bpm"] = found["bpm"] if found else None
    return got


@app.get("/api/sources/{source_id}")
def get_source(source_id: str) -> dict:
    source = one("SELECT * FROM sources WHERE id = ?", (source_id,))
    if not source:
        raise HTTPException(404, "no such source")
    return source


class TooLarge(Exception):
    pass


def _store_upload(fileobj) -> tuple[str, Path, int]:
    """Copy an upload into the work folder while hashing it, a megabyte at a time."""
    config.WORK_DIR.mkdir(parents=True, exist_ok=True)
    limit = config.MAX_UPLOAD_MB * 1024 * 1024
    digest = hashlib.sha256()
    size = 0
    fd, name = tempfile.mkstemp(dir=config.WORK_DIR, prefix="upload-")
    tmp = Path(name)
    try:
        with os.fdopen(fd, "wb") as out:
            fileobj.seek(0)
            while chunk := fileobj.read(1 << 20):
                size += len(chunk)
                if size > limit:
                    raise TooLarge()
                digest.update(chunk)
                out.write(chunk)
    except BaseException:
        tmp.unlink(missing_ok=True)
        raise
    return digest.hexdigest(), tmp, size


@app.post("/api/sources")
async def upload_source(
    file: UploadFile = File(...),
    title: str = Form("", max_length=200),
    origin: str = Form("upload", max_length=30),
    instrument: int = Form(0, ge=0, le=1),
) -> dict:
    try:
        digest, tmp, size = await asyncio.to_thread(_store_upload, file.file)
    except TooLarge:
        raise HTTPException(413, f"That file is larger than {config.MAX_UPLOAD_MB} MB.")
    if not size:
        tmp.unlink(missing_ok=True)
        raise HTTPException(400, "empty upload")
    existing = one("SELECT * FROM sources WHERE sha256 = ?", (digest,))
    if existing:
        tmp.unlink(missing_ok=True)
        _link_waiting_takes(existing)
        return {**existing, "duplicate": True}

    ext = Path(file.filename or "source.mp3").suffix.lower() or ".mp3"
    if len(ext) > 6 or not ext[1:].isalnum():
        ext = ".audio"
    source_id = uuid.uuid4().hex[:12]
    folder = "recordings" if origin == "recording" else None
    video = ext in library.VIDEO_TYPES
    dest = source_path(digest, file.filename or "", title or "source", ".flac" if video else ext, folder=folder)
    dest.parent.mkdir(parents=True, exist_ok=True)
    if video:   # only its sound is kept, as a FLAC: the video itself is not needed for a cover or an instrumental
        try:
            has_sound = await asyncio.to_thread(library.audio_from_video, tmp, dest)
        except (subprocess.SubprocessError, OSError) as exc:
            dest.unlink(missing_ok=True)
            log.warning("Could not take the sound from the video %s: %s", file.filename, exc)
            raise HTTPException(400, "Could not read the sound in that video.") from exc
        finally:
            tmp.unlink(missing_ok=True)
        if not has_sound:
            raise HTTPException(400, "That video has no sound.")
    else:
        tmp.replace(dest)

    # Detect MIDI uploads by extension or binary header
    is_midi = ext in (".mid", ".midi")
    if not is_midi:
        try:
            with dest.open("rb") as f_check:
                is_midi = f_check.read(4) == b"MThd"
        except OSError:
            is_midi = False

    if is_midi:
        midi_data = None
        try:
            raw_midi = dest.read_bytes()
            midi_data = await asyncio.to_thread(midi.parse_midi, raw_midi, title or Path(file.filename or "Untitled").stem)
        except Exception as exc:
            log.warning("Could not parse MIDI file %s: %s", file.filename, exc)

        if midi_data:
            duration = midi_data["duration"]
            abc = midi_data["abc"]
            lyrics_text = midi_data.get("lyrics")
            record = {
                "id": source_id,
                "title": title or midi_data["title"] or Path(file.filename or "Untitled").stem,
                "filename": file.filename or dest.name,
                "stored_path": str(dest),
                "engine_file": None,
                "sha256": digest,
                "created_at": time.time(),
                "duration": duration,
                "abc": abc,
                "abc_updated_at": time.time(),
                "transcribe_state": "done",
                "lyrics": lyrics_text or None,
                "lyrics_state": "done" if lyrics_text else "none",
                "lyrics_method": "midi" if lyrics_text else None,
                "origin": origin,
            }
            execute(
                """INSERT INTO sources(id, title, filename, stored_path, engine_file, sha256, created_at, duration,
                                       abc, abc_updated_at, transcribe_state, lyrics, lyrics_state, lyrics_method, origin)
                   VALUES(:id, :title, :filename, :stored_path, :engine_file, :sha256, :created_at, :duration,
                          :abc, :abc_updated_at, :transcribe_state, :lyrics, :lyrics_state, :lyrics_method, :origin)""",
                record,
            )
            # Render audio preview with active SoundFont
            try:
                flac_p = dest.with_suffix(".flac")
                await asyncio.to_thread(soundfonts.render_midi_to_audio, dest, flac_p)
            except Exception as exc:
                log.warning("Could not pre-render MIDI audio %s: %s", dest.name, exc)
            dur_str = f", {record['duration']:.1f}s" if record.get("duration") else ""
            log.info("Uploaded MIDI source '%s' (%s%s, converted to ABC)", record["title"], record["id"], dur_str)
            _link_waiting_takes(record)
            return {**record, "duplicate": False}

    record = {
        "id": source_id,
        "title": title or Path(file.filename or "Untitled").stem,
        "filename": file.filename or dest.name,
        "stored_path": str(dest),
        "engine_file": None,   # sent to the engine when it is transcribed
        "sha256": digest,
        "created_at": time.time(),
        # Read once here, so a score transcribed from it can be checked against it.
        "duration": await asyncio.to_thread(audio_duration, dest),
        "origin": origin,
        # Played rather than sung: only the recorder says so.
        "instrument": instrument if origin == "recording" else 0,
    }
    execute(
        """INSERT INTO sources(id, title, filename, stored_path, engine_file, sha256, created_at, duration, origin, instrument)
           VALUES(:id, :title, :filename, :stored_path, :engine_file, :sha256, :created_at, :duration, :origin, :instrument)""",
        record,
    )
    dur_str = f", {record['duration']:.1f}s" if record.get("duration") else ""
    log.info("Uploaded source recording '%s' (%s%s, origin=%s%s)", record["title"], record["id"], dur_str, origin,
             ", an instrument" if record["instrument"] else "")
    _link_waiting_takes(record)
    return {**record, "transcribe_state": "none", "abc": None, "duplicate": False}


@app.post("/api/recorder/autotune")
async def recorder_autotune(
    audio_file: UploadFile = File(...),
    scale: str = Form("chromatic"),
    root: str = Form("C"),
    strength: float = Form(0.85),
) -> FileResponse:
    """Tune a vocal recording and return the tuned audio as WAV."""
    config.WORK_DIR.mkdir(parents=True, exist_ok=True)
    in_tmp = config.WORK_DIR / f"tune-in-{uuid.uuid4().hex[:8]}.wav"
    out_tmp = config.WORK_DIR / f"tune-out-{uuid.uuid4().hex[:8]}.wav"
    try:
        content = await audio_file.read()
        in_tmp.write_bytes(content)
        # Imported here: it brings in PyTorch, slow to import and large in memory, on every start for a
        # button most sessions never press.
        from . import autotune
        stats = await asyncio.to_thread(autotune.tune_file, in_tmp, out_tmp, scale=scale, root=root, strength=strength)
        headers = {
            "Cache-Control": "no-cache, no-store, must-revalidate",
            "Access-Control-Expose-Headers": "X-Tuned, X-Notes-Detected, X-Notes-Adjusted, X-Scale, X-Root",
            "X-Tuned": "1" if stats.get("tuned") else "0",
            "X-Notes-Detected": str(stats.get("notes_detected", 0)),
            "X-Notes-Adjusted": str(stats.get("notes_adjusted", 0)),
            "X-Scale": str(stats.get("scale", scale)),
            "X-Root": str(stats.get("root", root)),
        }
        return FileResponse(
            out_tmp,
            media_type="audio/wav",
            filename="tuned.wav",
            headers=headers,
            background=BackgroundTask(lambda: (in_tmp.unlink(missing_ok=True), out_tmp.unlink(missing_ok=True))),
        )
    except Exception as exc:
        in_tmp.unlink(missing_ok=True)
        out_tmp.unlink(missing_ok=True)
        log.warning("Autotune processing failed: %s", exc)
        raise HTTPException(500, f"autotune processing failed: {exc}") from exc


# ------------------------------------------------------ hum to song
# A short recorded tune made into a whole song: the planner writes the song with the tune
# held in every chorus (or verse), in the tune's own key, metre and tempo (composer.py).
@app.get("/api/composer/options")
def get_composer_options() -> dict:
    """The song structures a hum can become, as lyric tags."""
    return {"presets": [{"id": key, "sections": sections} for key, sections in composer.PRESETS.items()]}


def _expand_song(body: ComposerExpandIn) -> dict:
    """What Expand to full song would make: the recording, the part of it that is the tune, the words, and the length."""
    if not body.source_id:
        raise HTTPException(400, "Choose a recording to make a song from.")
    if ENGINE.options_loaded and not ENGINE.options.get("hook"):
        raise HTTPException(400, "The engine cannot hold a tune in a plan yet. Rebuild it: docker compose build "
                                 + ("engine-cpp" if ENGINE.kind != "comfyui" else "engine") + ", then restart.")
    source = one("SELECT * FROM sources WHERE id = ?", (body.source_id,))
    if not source:
        raise HTTPException(404, "no such source")
    if source.get("instrument") and not body.lyrics.strip():
        raise HTTPException(400, "A tune played on an instrument needs words to sing. Write lyrics first.")
    input_abc = (body.abc or "").strip() or (source["abc"] or "").strip()
    if not input_abc:
        raise HTTPException(400, "This recording has no score yet. Transcribe it first.")
    try:
        tunes = composer.tunes_of(input_abc)
    except composer.NoMelody as exc:
        raise HTTPException(400, str(exc)) from exc
    section = composer.section_name(body.role)
    tune = body.tune or composer.usual_tune(tunes, section)
    if tune not in tunes:
        raise HTTPException(400, "The recording's score has no such section. Choose another part of it.")
    words, kind = composer.words_for(body.lyrics, body.preset, section)
    seconds = composer.about_seconds(tunes[tune], section, words, body.target_bpm)
    return {"source": source, "section": section, "tunes": tunes, "tune": tune, "hook": tunes[tune], "words": words,
            "kind": kind, "seconds": seconds}


def _tune_has_a_place(song: dict) -> None:
    section = song["section"]
    if section not in lyrics.plan_names(song["words"]):
        # Two whole sentences rather than one with a part put in, so the page can show either in its language.
        if song["kind"] == "song":
            raise HTTPException(400, f"The lyrics have no [{section.title()}] for the tune to be. "
                                     "Choose another structure or melody role, or add one.")
        raise HTTPException(400, f"The structure has no [{section.title()}] for the tune to be. "
                                 "Choose another structure or melody role, or add one.")


@app.post("/api/composer/measure")
def measure_expanded_song(body: ComposerExpandIn) -> dict:
    """What Expand to full song would make, before it is asked to: which parts of the recording can be the tune, and
    roughly how long the song would be."""
    song = _expand_song(body)
    try:
        _tune_has_a_place(song)
        problem = None
    except HTTPException as exc:
        problem = exc.detail
    return {"tunes": [{"name": name, "bars": hook.bars} for name, hook in song["tunes"].items()], "tune": song["tune"],
            "bars": song["hook"].bars, "words": song["kind"], "sections": lyrics.plan_names(song["words"]),
            "seconds": round(song["seconds"]), "problem": problem}


@app.post("/api/composer/expand")
async def expand_melody_to_song(body: ComposerExpandIn) -> dict:
    """Queue a cover of the recording whose score the planner writes, with the recording's tune
    held in every chorus (or verse): a whole song made from a hummed or sung few bars, or from
    one section of a longer recording."""
    song_of = _expand_song(body)
    _tune_has_a_place(song_of)
    source, section, words = song_of["source"], song_of["section"], song_of["words"]
    hook, octaves = composer.fit_to_voice(song_of["hook"], body.voice)
    title = (body.title or "").strip() or f"{source['title']} (Full Song)"
    # Rendered as soon as the plan is written and passes its checks: the cover workflow ends in a cover.
    song = SongIn(**{**body.model_dump(include=_EXPAND_KEEPS, exclude_unset=True),
                     "title": title, "style": composer.style_for_voice(body.style.strip() or "melodic pop arrangement", body.voice),
                     "lyrics": words, "follow_structure": 1, "auto_render": True, "space_id": body.space_id})
    record = _new_take_record("cover", title, words, song)
    record.update({"source_id": source["id"], "hook_abc": hook.head + hook.body, "hook_section": section})
    _insert_new_take(record)
    await queue_take("plan", record["id"])
    log.info("Queued cover plan for '%s' (%s) from recording '%s', with %s (%d bars) in every %s (%s, %d BPM), "
             "for a %s voice%s, about %d s long", title, record["id"], source["title"],
             "the whole of it" if song_of["tune"] == composer.WHOLE else f"its {song_of['tune']}", hook.bars, section, hook.key,
             hook.bpm, body.voice, f", moved {octaves:+d} octave(s)" if octaves else "", song_of["seconds"])
    return {"take_id": record["id"], "status": "queued", "section": section, "bars": hook.bars,
            "key": record["target_key"] or hook.key, "bpm": record["target_bpm"] or hook.bpm, "voice": body.voice, "octaves": octaves}


# ------------------------------------------------------ the rest of a score
@app.post("/api/score/continue")
async def continue_score(body: CarryOnIn) -> dict:
    """Queue the rest of a score the piano roll holds the start of.  The page polls GET /api/score/continue/{id} for
    the whole score, which opens with the part that was sent, note for note."""
    _gpu_free_for_rendering()
    if ENGINE.options_loaded and not ENGINE.options.get("hook"):
        raise HTTPException(400, "The engine cannot hold a tune in a plan yet. Rebuild it: docker compose build "
                                 + ("engine-cpp" if ENGINE.kind != "comfyui" else "engine") + ", then restart.")
    words = body.lyrics.replace("\r\n", "\n")
    try:
        opening = composer.opening_of(body.abc, words, body.kind == "instrumental", body.section_over, body.unnamed)
    except ValueError as exc:
        raise HTTPException(400, str(exc)) from exc
    jobs.forget_old_carries()
    title = (body.title or "").strip() or "Untitled"
    record = _new_take_record(body.kind, title, words, body)
    # Key, tempo and metre are the start's own.  At Normal the planner mostly wrote the start out again, where
    # Lively made a song of it, so Normal is Lively here; a variety chosen on purpose is kept.
    record.update({"opening": opening.text, "opening_sections": opening.sections, "wanted": opening.wanted, "target_key": None, "target_meter": None,
                   "target_bpm": opening.bpm, "variety": "lively" if record["variety"] == "normal" else record["variety"],
                   "status": "queued", "error": None, "abc": None})
    jobs.CARRIES[record["id"]] = record
    await QUEUE.put({"kind": "carry", "id": record["id"]})
    log.info("Queued the rest of a score for '%s' (%s): %s", title, record["id"], ", ".join(opening.sections))
    return {"id": record["id"], "status": "queued"}


@app.get("/api/score/continue/{draft_id}")
def get_continued_score(draft_id: str) -> dict:
    record = jobs.CARRIES.get(draft_id)
    if not record:
        raise HTTPException(404, "no such draft. It may have expired, or the app restarted.")
    return {key: record.get(key) for key in ("id", "status", "error", "abc", "seed")}


@app.post("/api/score/continue/{draft_id}/cancel")
async def cancel_continued_score(draft_id: str) -> dict:
    record = jobs.CARRIES.get(draft_id)
    if not record:
        raise HTTPException(404, "no such draft")
    if record["status"] not in ACTIVE:
        return {"cancelled": False, "status": record["status"]}
    await jobs.cancel_style(record)
    return {"cancelled": True}


# ------------------------------------------------------ a corpus song as a recording
# A corpus's analysis already did what a cover needs from a recording: SheetSage's
# score, and the words heard by Whisper, with the vocal separated.  So an analysed
# corpus song can become a recording in one step, with nothing run again.
def _corpus_song_files(song: dict) -> tuple[Path, Path] | None:
    """The song's stored copy and its score, if both are there."""
    stored = Path(song["stored_path"]) if song.get("stored_path") else None
    if not stored or not stored.is_file():
        return None
    abc = stored.parent / "score.abc"
    return (stored, abc) if abc.is_file() else None


def _score_caveat(abc: str, duration: float | None) -> str | None:
    """A corpus score that was a fallback: made without chords, or from the first
    minutes only, when the whole song would not transcribe.  Fine for training, less
    so for a cover, so the picker says so."""
    if not re.search(r'"[A-G][#b]?[^"\n]{0,10}"', abc):
        return "melody only"
    found = score.estimate(abc)
    if found and duration and found["seconds"] < 0.8 * duration:
        return f"first {round(found['seconds'] / 60)} min"
    return None


@app.get("/api/corpus-songs")
def corpus_songs() -> list[dict]:
    """Every analysed corpus song that could become a recording, corpus by corpus."""
    # A recording made from a corpus song says which, and is a hard link to its file:
    # found either way without hashing hundreds of songs on every look at the list.
    made = {}
    known = {}
    for row in rows("SELECT id, stored_path, corpus_song_id FROM sources"):
        if row["corpus_song_id"]:
            made[row["corpus_song_id"]] = row["id"]
        with contextlib.suppress(OSError):
            found = os.stat(row["stored_path"])
            known[(found.st_dev, found.st_ino)] = row["id"]
    groups: dict[str, dict] = {}
    for song in rows("""SELECT s.*, i.name AS corpus, i.description AS corpus_description, i.voice AS corpus_voice
                        FROM identity_songs s JOIN identities i ON i.id = s.identity_id
                        WHERE s.score_state = 'done' ORDER BY lower(i.name), s.position"""):
        files = _corpus_song_files(song)
        if not files:
            continue
        abc = files[1].read_text(encoding="utf-8", errors="replace")
        on_disk = files[0].stat()
        group = groups.setdefault(song["identity_id"], {"id": song["identity_id"], "name": song["corpus"], "songs": []})
        group["songs"].append({
            "id": song["id"], "title": song["title"] or Path(song["file"]).stem, "duration": song["duration"],
            "key": song["key"], "tempo": song["tempo"], "caveat": _score_caveat(abc, song["duration"]),
            "source_id": made.get(song["id"]) or known.get((on_disk.st_dev, on_disk.st_ino)),
            # What a cover of it starts from, as its learned-style chip has it.
            "style": _learned_style(song, {"description": song["corpus_description"], "voice": song["corpus_voice"]}),
        })
    return list(groups.values())


@app.post("/api/sources/from-corpus/{song_id}")
async def source_from_corpus(song_id: str) -> dict:
    """Make an analysed corpus song a recording: its file linked in, not copied, so it
    takes no more space and outlives the corpus; its score as the transcription; its
    heard words laid under the score's sections, as Extract lyrics does, or its words
    as they stand when someone has checked them; and its separated vocal, so Extract
    lyrics has no separating to do."""
    song = one("SELECT * FROM identity_songs WHERE id = ?", (song_id,))
    if not song:
        raise HTTPException(404, "no such corpus song")
    files = _corpus_song_files(song)
    if not files or song["score_state"] != "done":
        raise HTTPException(400, "this song has not been analysed yet")
    stored, abc_file = files
    existing = one("SELECT * FROM sources WHERE corpus_song_id = ?", (song_id,))
    if existing:
        return {**existing, "duplicate": True}
    digest = await asyncio.to_thread(_sha256_of, stored)
    existing = one("SELECT * FROM sources WHERE sha256 = ?", (digest,))
    if existing:
        return {**existing, "duplicate": True}
    title = song["title"] or Path(song["file"]).stem
    dest = source_path(digest, title, "source", stored.suffix.lower() or ".flac")
    dest.parent.mkdir(parents=True, exist_ok=True)
    try:
        os.link(stored, dest)
    except OSError:
        await asyncio.to_thread(shutil.copyfile, stored, dest)
    abc = abc_file.read_text(encoding="utf-8", errors="replace")
    duration = song["duration"] or await asyncio.to_thread(audio_duration, dest)
    lyrics_text, method = await asyncio.to_thread(_corpus_song_lyrics, song, stored.parent, abc, duration)
    vocals = identities.vocals_file(stored.parent)
    if vocals:
        await asyncio.to_thread(_flac_copy, vocals, vocal_path(dest))
    record = {
        "id": uuid.uuid4().hex[:12], "title": title, "filename": Path(song["file"]).name,
        "stored_path": str(dest), "engine_file": None, "sha256": digest, "created_at": time.time(),
        "duration": duration, "abc": abc, "abc_updated_at": time.time(), "transcribe_state": "done",
        "lyrics": lyrics_text or None, "lyrics_state": "done" if lyrics_text else "none", "lyrics_method": method,
        "corpus_song_id": song_id,
    }
    execute(
        """INSERT INTO sources(id, title, filename, stored_path, engine_file, sha256, created_at, duration,
                               abc, abc_updated_at, transcribe_state, lyrics, lyrics_state, lyrics_method, corpus_song_id)
           VALUES(:id, :title, :filename, :stored_path, :engine_file, :sha256, :created_at, :duration,
                  :abc, :abc_updated_at, :transcribe_state, :lyrics, :lyrics_state, :lyrics_method, :corpus_song_id)""",
        record,
    )
    log.info("Made corpus song '%s' a recording (%s), with its score%s", title, record["id"],
             " and words" if lyrics_text else "")
    return {**record, "duplicate": False}


# ------------------------------------------------------ a take as a recording
FROM_ITS_TAKE = "the take it was made from"      # sources.lyrics_method, for words nobody had to hear


def _words_of_take(take: dict | None) -> str:
    """A song's or a cover's words; an instrumental keeps only section tags where a song keeps its lyrics."""
    return (take.get("lyrics") or "").strip() if take and take.get("kind") != "instrumental" else ""


def _own_words(source: dict) -> str:
    """The words the take a recording was made from was made with.  Empty for any other recording, or with the take gone."""
    if not source.get("take_id"):
        return ""
    return _words_of_take(one("SELECT kind, lyrics FROM takes WHERE id = ?", (source["take_id"],)))


@app.post("/api/sources/from-take/{take_id}")
async def source_from_take(take_id: str) -> dict:
    """Make a take a recording, to cover or play as an instrumental: its audio as it plays, linked in rather than
    copied, so it takes no more space and outlives the take (as a corpus song's does); its score as the
    transcription and its words as the lyrics, so nothing has to be run again.  A take sung with no score
    arrives as an upload does, to be transcribed."""
    take = one("SELECT * FROM takes WHERE id = ?", (take_id,))
    if not take:
        raise HTTPException(404, "no such take")
    playing = Path(take["audio_path"]) if take.get("audio_path") else None
    if take.get("status") != "done" or not playing or not playing.is_file():
        raise HTTPException(400, "this take has no audio yet")
    if take.get("kind") == "recording" and take.get("source_id"):
        existing_src = one("SELECT * FROM sources WHERE id = ?", (take["source_id"],))
        if existing_src and Path(existing_src["stored_path"]).is_file():
            return {**existing_src, "duplicate": True}
    existing = one("SELECT * FROM sources WHERE take_id = ?", (take_id,))
    if existing and Path(existing["stored_path"]).is_file():
        return {**existing, "duplicate": True}
    digest = await asyncio.to_thread(_sha256_of, playing)
    existing = one("SELECT * FROM sources WHERE sha256 = ?", (digest,))
    if existing:
        return {**existing, "duplicate": True}
    title = take["title"] or "Untitled take"
    dest = source_path(digest, title, "source", playing.suffix.lower() or ".flac")
    dest.parent.mkdir(parents=True, exist_ok=True)
    try:
        os.link(playing, dest)
    except OSError:
        await asyncio.to_thread(shutil.copyfile, playing, dest)
    clicktrack.copy_beats_cache(playing, dest)
    forced_align.copy_sync_cache(playing, dest)
    abc = "" if take.get("mode") == NO_SCORE else (take.get("abc") or "")
    words = _words_of_take(take)
    now = time.time()
    record = {
        "id": uuid.uuid4().hex[:12], "title": title, "filename": f"{title}{dest.suffix}",
        "stored_path": str(dest), "engine_file": None, "sha256": digest, "created_at": now,
        "duration": take.get("duration") or await asyncio.to_thread(audio_duration, dest),
        "abc": abc or None, "abc_updated_at": now if abc else None, "transcribe_state": "done" if abc else "none",
        "lyrics": words or None, "lyrics_state": "done" if words else "none",
        "lyrics_method": FROM_ITS_TAKE if words else None,
        "origin": "take", "take_id": take_id,
    }
    execute(
        """INSERT INTO sources(id, title, filename, stored_path, engine_file, sha256, created_at, duration,
                               abc, abc_updated_at, transcribe_state, lyrics, lyrics_state, lyrics_method, origin, take_id)
           VALUES(:id, :title, :filename, :stored_path, :engine_file, :sha256, :created_at, :duration,
                  :abc, :abc_updated_at, :transcribe_state, :lyrics, :lyrics_state, :lyrics_method, :origin, :take_id)""",
        record,
    )
    log.info("Made take '%s' (%s) a recording (%s), %s%s", title, take_id, record["id"],
             "with its score" if abc else "to be transcribed", " and words" if words else "")
    return {**record, "duplicate": False}


class TakeFromSourceIn(BaseModel):
    space_id: str | None = None


def _transcode_to_flac(src: Path, dest: Path) -> None:
    """Losslessly convert an uploaded source audio file to FLAC for use as an Original take."""
    result = subprocess.run(
        ["ffmpeg", "-v", "error", "-y", "-i", str(src), "-vn", "-map_metadata", "-1", "-c:a", "flac", str(dest)],
        capture_output=True, text=True, timeout=600,
    )
    if result.returncode != 0:
        msg = (result.stderr or "").strip().splitlines()
        raise RuntimeError(msg[-1] if msg else f"ffmpeg exited with code {result.returncode}")


@app.post("/api/takes/from-source/{source_id}")
async def take_from_source(source_id: str, body: TakeFromSourceIn | None = None) -> dict:
    """Bring an uploaded source recording into the library as an Original take (kind='recording') so it can be
    mastered in the Mastering Rack, refined, separated into stems, given artwork, and added to playlists."""
    source = one("SELECT * FROM sources WHERE id = ?", (source_id,))
    if not source:
        raise HTTPException(404, "no such source")
    stored = Path(source["stored_path"]) if source.get("stored_path") else None
    if not stored or not stored.is_file():
        raise HTTPException(404, "no audio for this source")

    existing = one(
        "SELECT id, audio_path FROM takes WHERE kind = 'recording' AND source_id = ? AND space_id NOT IN (?, ?) ORDER BY created_at DESC LIMIT 1",
        (source_id, TRASH_SPACE, JAM_SPACE),
    )
    if existing and existing.get("audio_path") and Path(existing["audio_path"]).is_file():
        return {**get_take(existing["id"]), "duplicate": True}

    wanted_space = body.space_id if body and body.space_id else DEFAULT_SPACE
    if wanted_space in (TRASH_SPACE, JAM_SPACE) or not one("SELECT 1 FROM spaces WHERE id = ?", (wanted_space,)):
        wanted_space = DEFAULT_SPACE

    take_id = uuid.uuid4().hex[:12]
    title = (source.get("title") or Path(source.get("filename") or "Original").stem).strip() or "Original"
    dest = library.take_audio_path(take_id, title)
    dest.parent.mkdir(parents=True, exist_ok=True)

    ext = stored.suffix.lower()
    if ext in (".mid", ".midi"):
        active_sf2 = soundfonts.get_active_sf2()
        if not active_sf2 or not (soundfonts.sf2_folder() / active_sf2).is_file():
            shutil.rmtree(dest.parent, ignore_errors=True)
            raise HTTPException(400, "MIDI recordings need a SoundFont to be added to the library as audio.")
        rendered = stored.parent / f"{stored.stem}-{active_sf2}.flac"
        try:
            if not rendered.is_file():
                await _ensure_source_midi_rendered(stored, rendered, active_sf2)
            try:
                os.link(rendered, dest)
            except OSError:
                await asyncio.to_thread(shutil.copyfile, rendered, dest)
        except Exception as exc:
            shutil.rmtree(dest.parent, ignore_errors=True)
            raise HTTPException(500, f"Could not render MIDI recording: {exc}")
    elif ext == ".flac":
        try:
            os.link(stored, dest)
        except OSError:
            await asyncio.to_thread(shutil.copyfile, stored, dest)
    else:
        part = dest.with_suffix(".part.flac")
        try:
            await asyncio.to_thread(_transcode_to_flac, stored, part)
            part.replace(dest)
        except Exception as exc:
            part.unlink(missing_ok=True)
            shutil.rmtree(dest.parent, ignore_errors=True)
            raise HTTPException(500, f"Could not convert recording to FLAC: {exc}")

    clicktrack.copy_beats_cache(stored, dest)
    forced_align.copy_sync_cache(stored, dest)
    await asyncio.to_thread(ensure_peaks, dest)
    duration = source.get("duration") or await asyncio.to_thread(audio_duration, dest)
    now = time.time()
    record = {
        "id": take_id,
        "kind": "recording",
        "source_id": source_id,
        "title": title,
        "style": "",
        "lyrics": source.get("lyrics") or "",
        "abc": source.get("abc") or "",
        "mode": "full",
        "seed": 0,
        "checkpoint": "",
        "max_duration": max(360.0, float(duration or 0)),
        "status": "done",
        "audio_path": str(dest),
        "duration": duration,
        "created_at": now,
        "finished_at": now,
        "elapsed": 0.0,
        "space_id": wanted_space,
        "engine": "original",
    }
    columns = list(record)
    execute(f"INSERT INTO takes({', '.join(columns)}) VALUES({', '.join(':' + c for c in columns)})", record)
    library.write_take_note(record, dest)
    log.info("Added source recording '%s' (%s) to library as Original take (%s)", title, source_id, take_id)
    return {**get_take(take_id), "duplicate": False}


def _sha256_of(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def _corpus_song_lyrics(song: dict, folder: Path, abc: str, duration: float | None) -> tuple[str, str | None]:
    """Words someone has checked are kept as they are.  Otherwise the lines Whisper
    heard are laid under the score's sections, as Extract lyrics lays them, so the
    sections match the score the cover follows."""
    if song["lyrics_checked"] and (song["lyrics"] or "").strip():
        return song["lyrics"], "the corpus, as checked there"
    heard = folder / "whisper.json"
    try:
        lines = json.loads(heard.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        lines = None
    if lines:
        method = "Whisper, in the corpus analysis"
        versions = song.get("lyrics_versions")
        if isinstance(versions, str):
            try:
                versions = json.loads(versions)
            except ValueError:
                versions = None
        if isinstance(versions, dict) and versions.get("active") == "llm":
            model = (versions.get("llm") or {}).get("model") or "the external LLM"
            method = f"{model}, in the corpus analysis"
        return identities.tag_lyrics(lines, identities.score_sections(abc), duration or 0.0), method
    return (song["lyrics"] or ""), ("the corpus" if song["lyrics"] else None)


def _flac_copy(src: Path, dest: Path) -> None:
    """A recording keeps its vocal as FLAC beside itself (the corpus keeps it as FLAC too, WAV for older songs)."""
    try:
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-c:a", "flac", str(dest)],
                       check=True, capture_output=True, timeout=300)
    except (OSError, subprocess.SubprocessError) as exc:
        log.warning("could not keep the corpus vocal beside the recording: %s", exc)
        dest.unlink(missing_ok=True)


@app.post("/api/sources/{source_id}/transcribe")
async def transcribe(source_id: str) -> dict:
    _gpu_free_for_rendering()
    source = one("SELECT * FROM sources WHERE id = ?", (source_id,))
    if not source:
        raise HTTPException(404, "no such source")
    if (source.get("filename") or "").lower().endswith((".mid", ".midi")):
        if source.get("abc"):
            return {"queued": False, "transcribe_state": "done"}
        p = Path(source["stored_path"])
        if p.exists():
            midi_info = await asyncio.to_thread(midi.parse_midi, p.read_bytes(), source.get("title") or "")
            execute("UPDATE sources SET abc = ?, abc_updated_at = ?, transcribe_state = 'done', duration = ? WHERE id = ?",
                    (midi_info["abc"], time.time(), midi_info["duration"], source_id))
            return {"queued": False, "transcribe_state": "done"}
    if source["transcribe_state"] in ACTIVE:
        raise HTTPException(409, "this recording is already being transcribed")
    if not Path(source["stored_path"]).exists():
        raise HTTPException(400, "the file for this recording is missing")
    execute("UPDATE sources SET transcribe_state = 'queued', transcribe_error = NULL WHERE id = ?", (source_id,))
    await QUEUE.put({"kind": "transcribe", "id": source_id})
    log.info("Queued transcription for source '%s' (%s)", source.get("title") or source_id, source_id)
    return {"queued": True}


class SourceTitleIn(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)


@app.put("/api/sources/{source_id}/title")
def rename_source(source_id: str, body: SourceTitleIn) -> dict:
    """A recording's name, changed: offered when the same recording is added again under another name, as the studio
    lyrics lookup goes by its artist and title (identities.file_metadata)."""
    source = one("SELECT id, title FROM sources WHERE id = ?", (source_id,))
    if not source:
        raise HTTPException(404, "no such source")
    title = body.title.strip()
    if not title:
        raise HTTPException(400, "a recording needs a name")
    execute("UPDATE sources SET title = ? WHERE id = ?", (title, source_id))
    log.info("Renamed recording '%s' to '%s' (%s)", source["title"], title, source_id)
    return {"id": source_id, "title": title}


@app.put("/api/sources/{source_id}/score")
def save_score(source_id: str, body: ScoreIn) -> dict:
    before = one("SELECT title, abc FROM sources WHERE id = ?", (source_id,))
    if not execute("UPDATE sources SET abc = ?, abc_updated_at = ? WHERE id = ?", (body.abc, time.time(), source_id)):
        raise HTTPException(404, "no such source")
    if before and (before["abc"] or "") != (body.abc or ""):
        log.info("Score of recording '%s' (%s) edited by hand (%d characters)", before["title"], source_id, len(body.abc or ""))
    return {"saved": True, "chars": len(body.abc)}


@app.get("/api/sources/{source_id}/tracks")
def get_source_tracks(source_id: str) -> dict:
    """Inspect and return detected tracks and roles for a MIDI source."""
    source = one("SELECT * FROM sources WHERE id = ?", (source_id,))
    if not source:
        raise HTTPException(404, "no such source")
    stored_path = Path(source["stored_path"])
    if not stored_path.exists():
        raise HTTPException(400, "the file for this recording is missing")
    if not (source.get("filename") or "").lower().endswith((".mid", ".midi")):
        return {"tracks": []}
    try:
        data = stored_path.read_bytes()
        tracks = midi.extract_midi_tracks(data)
        return {"tracks": tracks}
    except Exception as exc:
        log.warning("Could not extract tracks from MIDI source %s: %s", source_id, exc)
        return {"tracks": []}


@app.post("/api/sources/{source_id}/retrack")
def retrack_source(source_id: str, body: RetrackIn) -> dict:
    """Reparse a MIDI source with specified Vocal and Accompaniment tracks."""
    source = one("SELECT * FROM sources WHERE id = ?", (source_id,))
    if not source:
        raise HTTPException(404, "no such source")
    stored_path = Path(source["stored_path"])
    if not stored_path.exists():
        raise HTTPException(400, "the file for this recording is missing")
    if not (source.get("filename") or "").lower().endswith((".mid", ".midi")):
        raise HTTPException(400, "Retracking requires a MIDI recording")
    try:
        data = stored_path.read_bytes()
        title = source.get("title") or stored_path.stem
        parsed = midi.parse_midi(
            data,
            title=title,
            vocal_track=body.vocal_track,
            ins_track=body.ins_track,
            octave_shift=body.octave_shift,
            bar_offset=body.bar_offset,
        )
        new_abc = parsed["abc"]
        if source.get("lyrics"):
            try:
                new_abc = aligner.align_lyrics_to_abc(new_abc, source["lyrics"], name_sections=True)   # MIDI only
            except Exception as exc:
                log.warning("Could not auto-align lyrics during retracking of %s: %s", source_id, exc)
        execute(
            "UPDATE sources SET abc = ?, abc_updated_at = ? WHERE id = ?",
            (new_abc, time.time(), source_id),
        )
        log.info("Retracked source '%s' (%s) with vocal track %d", source.get("title") or source_id, source_id, body.vocal_track)
        return {"id": source_id, "abc": new_abc, "tracks": parsed.get("tracks", [])}
    except Exception as exc:
        log.error("Retracking failed for source %s: %s", source_id, exc)
        raise HTTPException(500, f"Could not retrack MIDI: {exc}")


@app.delete("/api/sources/{source_id}")
async def delete_source(source_id: str) -> dict:
    """Delete an uploaded recording and its stems.  Covers made from it keep their
    audio and score, but cannot be rendered again from the recording."""
    source = one("SELECT * FROM sources WHERE id = ?", (source_id,))
    if not source:
        raise HTTPException(404, "no such source")
    if source["transcribe_state"] in ACTIVE:
        raise HTTPException(409, "this recording is being transcribed. Wait for it to finish.")
    sets = rows("SELECT * FROM stem_sets WHERE source_id = ?", (source_id,))
    for item in sets:
        jobs.cancel_stems(item)
    execute("DELETE FROM stem_sets WHERE source_id = ?", (source_id,))
    execute("DELETE FROM sources WHERE id = ?", (source_id,))
    log.info("Deleted source recording '%s' (%s)", source.get("title") or source_id, source_id)
    folders = [(Path(source["stored_path"]), config.SOURCES_DIR)]
    # Its waveform cache and separated vocal sit beside it and would outlive it.
    folders += [(kept, config.SOURCES_DIR) for kept in kept_beside(Path(source["stored_path"]))]
    folders += [(Path(item["folder"]), config.DATA_DIR) for item in sets if item["folder"]]
    await asyncio.to_thread(remove_folders, folders)
    if source.get("engine_file") and config.ENGINE_INPUT_DIR:
        ef = config.ENGINE_INPUT_DIR / source["engine_file"]
        if inside(ef, config.ENGINE_INPUT_DIR):
            ef.unlink(missing_ok=True)
    return {"deleted": True}


# ------------------------------------------------------------------------- takes
def _attach_stem_sets(takes: list[dict]) -> None:
    by_take: dict[str, list[dict]] = {take["id"]: [] for take in takes}
    if by_take:
        marks = ",".join("?" * len(by_take))
        for item in rows(
            f"""SELECT id, take_id, status, stage, progress, wanted, model, fmt, elapsed, error, folder
                FROM stem_sets WHERE take_id IN ({marks}) ORDER BY created_at DESC""",
            tuple(by_take),
        ):
            item["files"] = stem_files(item) if item["status"] == "done" else []
            by_take[item.pop("take_id")].append(item)
    for take in takes:
        take["stem_sets"] = by_take[take["id"]]
        take["harmony_stems"] = jobs.harmony_stems_ready(take)
        has_gv, gv_ready = _guide_vocal_flags(take)
        take["has_guide_vocal"] = has_gv
        take["guide_vocal_ready"] = gv_ready
        take["vocal_parts_ready"] = _vocal_parts_info(take, by_take[take["id"]])["available"]
        vid = animation.full_render_info(take["id"])
        take["video"] = vid["url"] if vid else None
        take["has_video"] = bool(vid) or animation.has_video(take["id"])


def ran_to_cap(take: dict, planned: dict | None = None) -> bool:
    """A render that was still going at its Length cap and was cut there, though its
    score ended well before: the model never wrote its end, and the take stops
    mid-stream.  A take capped short on purpose, shorter than its score, is not this."""
    if take.get("kind") == "recording":
        return False
    duration, cap = take.get("duration"), take.get("max_duration")
    if not duration or not cap or duration < cap - 0.5:
        return False
    if planned is None:
        planned = score.estimate(take.get("abc") or "")
    return bool(planned and planned["seconds"] < cap - 10)


# What a search of the library looks through.
SEARCHED = ("title", "style", "lyrics", "style_lora", "voice_lora", "take_note")


@app.get("/api/takes")
def list_takes(
    request: Request,
    source_id: str | None = None,
    space_id: str | None = None,
    favourite: bool = False,
    kinds: str = Query("", max_length=60),
    q: str = Query("", max_length=200),
    limit: int = Query(300, ge=1, le=5000),
    inside: str | None = Query(None, max_length=64),
    keep: str | None = Query(None, max_length=64),
) -> Response:
    """The library, newest first.  Carries an ETag, so a poll that finds nothing
    new costs a 304 instead of the whole list.  `q` keeps the takes where every
    word of it appears in the title, style, lyrics or a LoRA's name.

    A take made from another is kept inside it and is not in the list: `inside` asks for
    the takes inside one, those that are finished, and each take in the list says how many
    it holds and how many more are still being made.  A search finds takes wherever they
    are.  `keep` names a take the list holds whatever the starred and kind filters say, so
    the take whose insides are on show does not leave the page when one is pressed."""
    where, args = [], []
    for word in q.split():
        like = "%" + word.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_") + "%"
        where.append("(" + " OR ".join(f"{col} LIKE ? ESCAPE '\\'" for col in SEARCHED) + ")")
        args.extend([like] * len(SEARCHED))
    if source_id:
        where.append("source_id = ?")
        args.append(source_id)
    if space_id:
        where.append("space_id = ?")
        args.append(space_id)
    elif not inside:
        where.append("space_id NOT IN (?, ?)")
        args.extend([TRASH_SPACE, JAM_SPACE])
    if favourite:
        where.append("favourite = 1")
    wanted = [k for k in kinds.split(",") if k in ("song", "cover", "instrumental", "karaoke", "recording")]
    if wanted:
        kind_clauses = []
        for k in wanted:
            if k == "song":
                kind_clauses.append("(kind = 'song' AND (karaoke IS NULL OR karaoke = ''))")
            elif k == "cover":
                kind_clauses.append("(kind = 'cover' AND (karaoke IS NULL OR karaoke = ''))")
            elif k == "karaoke":
                kind_clauses.append("(karaoke IS NOT NULL AND karaoke != '')")
            else:
                kind_clauses.append("kind = ?")
                args.append(k)
        where.append("(" + " OR ".join(kind_clauses) + ")")
    if inside:
        where.append("parent_id = ?")
        args.append(inside)
        where.append("status NOT IN (" + ",".join("?" * len(ACTIVE)) + ")")
        args.extend(ACTIVE)
    elif not q.split() and not source_id:
        where.append("parent_id IS NULL")
    clause = ("WHERE " + " AND ".join(where)) if where else ""
    if keep and not inside and where:
        clause = f"WHERE (({' AND '.join(where)}) OR (id = ? AND parent_id IS NULL))"
        args.append(keep)
    total = one(f"SELECT COUNT(*) AS n FROM takes {clause}", tuple(args))["n"]
    got = rows(f"SELECT * FROM takes {clause} ORDER BY created_at DESC LIMIT ?", (*args, limit))
    _attach_family(got)
    for take in got:
        take["has_audio"] = bool(take["audio_path"] and os.path.exists(take["audio_path"]))
        take["harmony_yue2"] = _harmony_yue2(take)
        est = score.estimate(take.get("abc") or "") if take.get("abc") and take.get("kind") != "recording" else None
        take["ran_to_cap"] = ran_to_cap(take, planned=est)
        take["context_room"] = None if take.get("kind") == "recording" else jobs.context_room(take, planned=est)
        take["stopped_early"] = take.get("kind") != "recording" and not take["context_room"] and score.stopped_early(
            take.get("duration"), take.get("abc"), take.get("max_duration"), planned=est)
        take["art"] = artwork.url_for(take["id"], take.get("parent_id"))
        if take.get("prompt_id") and take["status"] == "running":
            take["live"] = {**ENGINE.snapshot(take["prompt_id"]), "early": early.heard(take["id"])}
        elif take["status"] == "running" and take["id"] in jobs.HARMONY_LIVE:
            take["live"] = dict(jobs.HARMONY_LIVE[take["id"]])
    _attach_stem_sets(got)
    body = json.dumps(got, separators=(",", ":"))
    etag = '"' + hashlib.sha1(body.encode()).hexdigest()[:24] + f'-{total}"'
    headers = {"ETag": etag, "Cache-Control": "no-cache", "X-Total-Count": str(total)}
    if request.headers.get("if-none-match") == etag:
        return Response(status_code=304, headers=headers)
    return Response(body, media_type="application/json", headers=headers)


def _attach_family(takes: list[dict]) -> None:
    """Each take's `children` (finished takes inside it) and `children_pending` (still being
    made), and for a take inside another the title of the one it is in."""
    ids = [take["id"] for take in takes]
    held: dict[str, dict[str, int]] = {}
    for start in range(0, len(ids), 500):
        part = ids[start:start + 500]
        marks = ",".join("?" * len(part))
        for row in rows(f"SELECT parent_id, status, COUNT(*) AS n FROM takes WHERE parent_id IN ({marks}) GROUP BY parent_id, status",
                        tuple(part)):
            counts = held.setdefault(row["parent_id"], {"children": 0, "children_pending": 0})
            counts["children_pending" if row["status"] in ACTIVE else "children"] += row["n"]
    mothers = sorted({take["parent_id"] for take in takes if take.get("parent_id")})
    titles: dict[str, str] = {}
    for start in range(0, len(mothers), 500):
        part = mothers[start:start + 500]
        for row in rows(f"SELECT id, title FROM takes WHERE id IN ({','.join('?' * len(part))})", tuple(part)):
            titles[row["id"]] = row["title"]
    for take in takes:
        take.update(held.get(take["id"], {"children": 0, "children_pending": 0}))
        if take.get("parent_id"):
            take["parent_title"] = titles.get(take["parent_id"])


def _mother(take: dict) -> str:
    """The take that takes made from this one are kept inside: this one.  There is one level
    only, so a take that is itself inside another holds none."""
    if take.get("parent_id"):
        raise HTTPException(400, "this take is inside another, and a take inside another holds none of its own. Take it out first.")
    return take["id"]


def _jam_home(space_id: str | None) -> str:
    """The library space a Jam belongs to: the one asked for when it is a real space, or Default."""
    if space_id and space_id not in (TRASH_SPACE, JAM_SPACE) and one("SELECT 1 FROM spaces WHERE id = ?", (space_id,)):
        return space_id
    return DEFAULT_SPACE


def _home_of(take: dict) -> str:
    """The space takes made from this one go in: its own, or for a Jam scratch pass (hidden, and
    deleted for good) the space its Jam was opened from, which the pass keeps in `trashed_from`."""
    if take.get("space_id") != JAM_SPACE:
        return take["space_id"]
    return _jam_home(take.get("trashed_from"))


def _holder_of(take: dict) -> str | None:
    """The take that takes made from this one are kept inside.  A Jam scratch pass holds none:
    they would be hidden with it, so they go in its Jam's space as takes of their own."""
    if take.get("space_id") == JAM_SPACE:
        return None
    return _mother(take)


def _parent_for(parent_id: str | None, space_id: str) -> str | None:
    """The take a new take asks to be made inside, checked: it exists, it is a take of its own
    and it is in the space the new take is for."""
    if not parent_id:
        return None
    parent = one("SELECT id, parent_id, space_id FROM takes WHERE id = ?", (parent_id,))
    if not parent:
        raise HTTPException(404, "no such take to put this one inside")
    if parent["space_id"] != space_id:
        raise HTTPException(400, "a take is kept in the space of the take it is inside")
    return _mother(parent)


def _harmony_yue2(take: dict) -> bool:
    """Whether a take sung in a recorded voice kept its render as YuE2 sang it, so YuE2 can sing its harmony."""
    return bool(take.get("voice_id") and take.get("audio_path")
                and (jobs.harmony_parts(Path(take["audio_path"])) / "yue2.flac").is_file())


@app.get("/api/takes/{take_id}")
def get_take(take_id: str) -> dict:
    take = one("SELECT * FROM takes WHERE id = ?", (take_id,))
    if not take:
        raise HTTPException(404, "no such take")
    take["has_audio"] = bool(take["audio_path"] and Path(take["audio_path"]).exists())
    take["harmony_yue2"] = _harmony_yue2(take)
    take["harmony_stems"] = jobs.harmony_stems_ready(take)
    has_gv, gv_ready = _guide_vocal_flags(take)
    take["has_guide_vocal"] = has_gv
    take["guide_vocal_ready"] = gv_ready
    take["vocal_parts_ready"] = _vocal_parts_info(take)["available"]
    vid = animation.full_render_info(take_id)
    take["video"] = vid["url"] if vid else None
    take["has_video"] = bool(vid) or animation.has_video(take["id"])
    take["ran_to_cap"] = ran_to_cap(take)
    take["context_room"] = None if take.get("kind") == "recording" else jobs.context_room(take)
    take["stopped_early"] = take.get("kind") != "recording" and not take["context_room"] and score.stopped_early(
        take.get("duration"), take.get("abc"), take.get("max_duration"))
    if take.get("prompt_id") and take["status"] == "running":
        take["live"] = {**ENGINE.snapshot(take["prompt_id"]), "early": early.heard(take_id)}
    elif take["status"] == "running" and take_id in jobs.HARMONY_LIVE:
        take["live"] = dict(jobs.HARMONY_LIVE[take_id])
    _attach_family([take])
    return take


@app.get("/api/takes/{take_id}/fx")
def get_take_fx(take_id: str) -> dict:
    take = one("SELECT fx_chain FROM takes WHERE id = ?", (take_id,))
    if not take:
        raise HTTPException(404, "no such take")
    raw = take.get("fx_chain")
    if raw:
        try:
            return json.loads(raw)
        except Exception:
            pass
    return {}


@app.put("/api/takes/{take_id}/fx")
async def update_take_fx(take_id: str, request: Request) -> dict:
    if not one("SELECT id FROM takes WHERE id = ?", (take_id,)):
        raise HTTPException(404, "no such take")
    try:
        data = await request.json()
    except Exception:
        raise HTTPException(400, "invalid json")
    execute("UPDATE takes SET fx_chain = ? WHERE id = ?", (json.dumps(data), take_id))
    return {"status": "ok", "fx_chain": data}


def _vocal_parts_info(take: dict, stem_sets: list[dict] | None = None) -> dict:
    """Return vocal and backing stream sources for a take, if available without extra separation."""
    empty = {
        "available": False, "can_separate": False, "source": None,
        "vocal_url": None, "backing_urls": [], "gain_db": 0.0,
    }
    if not take or not take.get("audio_path") or take.get("kind") == "instrumental" or take.get("karaoke"):
        return empty
    audio = Path(take["audio_path"])
    if not audio.exists():
        return empty

    vp = jobs.voice_parts_folder(audio)
    vocal_file, backing_file = vp / "vocal.flac", vp / "backing.flac"
    harmony_baked = bool(take.get("vocal_harmony") or (jobs.harmony_parts(audio) / "dry.flac").is_file())
    if vocal_file.is_file() and backing_file.is_file():
        gain_db = 0.0
        if take.get("normalised") and take.get("loudness") is not None and take.get("normalised_to") is not None:
            gain_db = max(-12.0, min(12.0, round(float(take["normalised_to"]) - float(take["loudness"]), 2)))
        if not harmony_baked:
            return {
                "available": True,
                "can_separate": False,
                "source": "voice",
                "vocal_url": f"/api/takes/{take['id']}/voice-parts/vocal",
                "backing_urls": [f"/api/takes/{take['id']}/voice-parts/backing"],
                "gain_db": gain_db,
            }
        if jobs.has_harmony_vocal_part_inputs(audio):
            return {
                "available": True,
                "can_separate": False,
                "source": "voice",
                "vocal_url": f"/api/takes/{take['id']}/voice-parts/vocal-harmony",
                "backing_urls": [f"/api/takes/{take['id']}/voice-parts/backing"],
                "gain_db": gain_db,
            }

    sets = list(
        stem_sets
        if stem_sets is not None
        else rows(
            "SELECT id, model, fmt, status, folder FROM stem_sets WHERE take_id = ? AND status = 'done' ORDER BY created_at DESC",
            (take["id"],),
        )
    )
    if take.get("kind") == "recording" and take.get("source_id"):
        sets.extend(
            rows(
                "SELECT id, model, fmt, status, folder FROM stem_sets WHERE source_id = ? AND status = 'done' ORDER BY created_at DESC",
                (take["source_id"],),
            )
        )
    for item in sets:
        if item.get("status") != "done":
            continue
        files = item.get("files") if "files" in item else stem_files(item)
        by_name = {f["name"]: f["file"] for f in files}
        if "vocals" not in by_name:
            continue
        # roformer_karaoke's instruments stem already includes backing_vocals; do not mix backing_vocals in twice.
        if "instruments" in by_name:
            backing_files = [by_name["instruments"]]
        else:
            backing_files = [f["file"] for f in files if f["name"] != "vocals"]
        if backing_files:
            return {
                "available": True,
                "can_separate": False,
                "source": "stems",
                "vocal_url": f"/api/stem-sets/{item['id']}/{quote(by_name['vocals'])}",
                "backing_urls": [f"/api/stem-sets/{item['id']}/{quote(fn)}" for fn in backing_files],
                "gain_db": 0.0,
            }

    return {**empty, "can_separate": True}


@app.get("/api/takes/{take_id}/vocal-parts")
def get_vocal_parts(take_id: str) -> dict:
    take = one("SELECT * FROM takes WHERE id = ?", (take_id,))
    if not take:
        raise HTTPException(404, "no such take")
    return _vocal_parts_info(take)


@app.get("/api/takes/{take_id}/voice-parts/{part}")
def get_voice_part(take_id: str, part: str) -> FileResponse:
    if part not in ("vocal", "backing", "vocal-harmony"):
        raise HTTPException(400, "part must be 'vocal' or 'backing'")
    take = one("SELECT audio_path FROM takes WHERE id = ?", (take_id,))
    if not take or not take.get("audio_path") or not Path(take["audio_path"]).exists():
        raise HTTPException(404, "no audio for this take")
    audio = Path(take["audio_path"])
    if part == "vocal-harmony":
        path = jobs.ensure_harmony_vocal_part(audio)
    else:
        path = jobs.voice_parts_folder(audio) / f"{part}.flac"
    if not path or not inside(path, config.TAKES_DIR) or not path.is_file():
        raise HTTPException(404, f"no kept voice {part} for this take")
    return FileResponse(path, media_type="audio/flac", filename=f"{part}.flac", content_disposition_type="inline")


@app.post("/api/takes/{take_id}/favourite")
def favourite(take_id: str, value: bool = True) -> dict:
    if not execute("UPDATE takes SET favourite = ? WHERE id = ?", (1 if value else 0, take_id)):
        raise HTTPException(404, "no such take")
    if value:
        execute(
            "INSERT OR IGNORE INTO playlist_items (playlist_id, take_id, position, added_at) VALUES ('liked', ?, 0, ?)",
            (take_id, time.time()),
        )
    else:
        execute("DELETE FROM playlist_items WHERE playlist_id = 'liked' AND take_id = ?", (take_id,))
    return {"favourite": value}


NOTE_MAX = 20_000


class TakeNoteIn(BaseModel):
    note: str = Field("", max_length=NOTE_MAX)


@app.post("/api/takes/{take_id}/note")
async def take_note(take_id: str, body: TakeNoteIn) -> dict:
    """The person's own note on a take (#71).  An empty one removes it.  It belongs to this take alone: a take
    made from it starts with none, and the take's recipe file carries it."""
    if not one("SELECT id FROM takes WHERE id = ?", (take_id,)):
        raise HTTPException(404, "no such take")
    note = body.note.strip() or None
    execute("UPDATE takes SET take_note = ? WHERE id = ?", (note, take_id))
    return {"id": take_id, "take_note": note}


class RenameTakeIn(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)


@app.post("/api/takes/{take_id}/rename")
@app.patch("/api/takes/{take_id}")
async def rename_take(take_id: str, body: RenameTakeIn) -> dict:
    take = one("SELECT id, title FROM takes WHERE id = ?", (take_id,))
    if not take:
        raise HTTPException(404, "no such take")
    title = body.title.strip()
    if not title:
        raise HTTPException(400, "title cannot be empty")
    execute("UPDATE takes SET title = ? WHERE id = ?", (title, take_id))
    return {"id": take_id, "title": title}


async def _cancel_take_work(take: dict) -> None:
    """Stop any running render or stem separation on a take before trashing or deleting it."""
    if take["status"] in ACTIVE:
        await jobs.cancel_take(take)
    for item in rows("SELECT * FROM stem_sets WHERE take_id = ?", (take["id"],)):
        jobs.cancel_stems(item)


@app.delete("/api/takes/{take_id}")
async def delete_take(take_id: str, permanent: bool = False) -> dict:
    """Move a take (and any takes inside it) to Trash; if it is already in Trash (or permanent=true),
    delete its rows and files permanently."""
    take = one("SELECT * FROM takes WHERE id = ?", (take_id,))
    if not take:
        raise HTTPException(404, "no such take")
    inside = rows("SELECT * FROM takes WHERE parent_id = ?", (take_id,))
    if take["space_id"] in (TRASH_SPACE, JAM_SPACE) or permanent:
        for child in inside:
            await _delete_one(child)
        await _delete_one(take)
        return {"deleted": True, "permanent": True, "inside": len(inside)}
    for child in inside:
        await _cancel_take_work(child)
    await _cancel_take_work(take)
    origin = take["space_id"]
    if take.get("parent_id"):
        execute("UPDATE takes SET space_id = ?, trashed_from = ?, parent_id = NULL WHERE id = ?",
                (TRASH_SPACE, origin, take_id))
    else:
        execute("UPDATE takes SET space_id = ?, trashed_from = ? WHERE id = ? OR parent_id = ?",
                (TRASH_SPACE, origin, take_id, take_id))
    log.info("Moved take '%s' (%s) to Trash", take.get("title") or take_id, take_id)
    return {"deleted": True, "trashed": True, "permanent": False, "inside": len(inside)}


@app.post("/api/takes/{take_id}/restore")
def restore_take(take_id: str) -> dict:
    """Restore a take (and any takes inside it) from Trash back to its original space, or Default."""
    take = one("SELECT id, parent_id, space_id, trashed_from FROM takes WHERE id = ?", (take_id,))
    if not take:
        raise HTTPException(404, "no such take")
    dest_id = take.get("trashed_from") or DEFAULT_SPACE
    dest = one("SELECT * FROM spaces WHERE id = ?", (dest_id,)) if dest_id != TRASH_SPACE else None
    if not dest:
        dest = _space(DEFAULT_SPACE)
    if take.get("parent_id"):
        execute("UPDATE takes SET space_id = ?, trashed_from = NULL, parent_id = NULL WHERE id = ?",
                (dest["id"], take_id))
    else:
        execute("UPDATE takes SET space_id = ?, trashed_from = NULL WHERE id = ? OR parent_id = ?",
                (dest["id"], take_id, take_id))
    return {"space_id": dest["id"], "name": dest["name"]}


def _own_picture(take_id: str) -> None:
    """A take whose picture can be made or changed: one kept inside another always shows that take's picture."""
    take = one("SELECT parent_id FROM takes WHERE id = ?", (take_id,))
    if not take:
        raise HTTPException(404, "no such take")
    if take["parent_id"]:
        raise HTTPException(400, "This take shows the picture of the take it is inside: change it there.")


@app.get("/api/takes/{take_id}/art")
def take_art(take_id: str) -> dict:
    """Where the take's picture is: none, being made (queued, writing, drawing, cutting), failed, or ready."""
    if not one("SELECT id FROM takes WHERE id = ?", (take_id,)):
        raise HTTPException(404, "no such take")
    return artwork.info(take_id)


class TakeArtIn(BaseModel):
    # An art style for this picture only, in place of Settings' — or, with direct=True, a literal image prompt
    # sent straight to the image model (Make a new picture with a new prompt) — plus optional fine-tune controls
    # from Artwork Studio.
    style: str | None = Field(None, max_length=artwork.STYLE_MAX)
    direct: bool = False
    mode: str | None = Field(None, pattern="^(guided|direct)$")
    prompt: str | None = Field(None, max_length=artwork.STYLE_MAX)
    use_default_style: bool | None = None
    include_title: bool | None = None
    include_song_style: bool | None = None
    include_lyrics: bool | None = None
    title_on_cover: str | None = None
    title_text: str | None = Field(None, max_length=200)
    sleeve_wear: str | None = Field(None, pattern="^(auto|on|off)$")
    cut_out: bool | None = None
    describer: str | None = Field(None, pattern="^(auto|local|take|external)$")
    llm_model: str | None = Field(None, max_length=200)
    drawer: str | None = Field(None, pattern="^(auto|local|external)$")
    klein_model: str | None = Field(None, pattern="^(4b|9b|flux3|fibo2|auto)$")
    image_model: str | None = Field(None, max_length=200)
    seed: int | None = Field(None, ge=0, le=2147483647)


_FINE_TUNE_FIELDS = (
    "mode", "prompt", "use_default_style", "include_title", "include_song_style", "include_lyrics",
    "title_on_cover", "title_text", "sleeve_wear", "cut_out", "describer", "llm_model",
    "drawer", "klein_model", "image_model", "seed",
)


def _extract_art_options(body: TakeArtIn | None) -> dict[str, Any] | None:
    if not body:
        return None
    opts: dict[str, Any] = {}
    for key in _FINE_TUNE_FIELDS:
        val = getattr(body, key, None)
        if val is not None:
            opts[key] = val
    if not opts:
        return None
    if "title_on_cover" in opts:
        pos = str(opts["title_on_cover"]).strip().lower()
        if pos not in artwork.VALID_TITLE_POSITIONS:
            raise HTTPException(400, f"invalid title_on_cover value: {opts['title_on_cover']}")
        opts["title_on_cover"] = pos
    if body.style is not None:
        opts["style"] = body.style
    return opts


@app.post("/api/takes/{take_id}/art")
async def make_take_art(take_id: str, body: TakeArtIn | None = None) -> dict:
    """Make the take's picture again, in the background, replacing any it has (the editor's Make a new picture).
    Needing the GPU (Gemma or FLUX.2 klein), it waits until no song is being made; otherwise it runs beside them."""
    _own_picture(take_id)
    if artwork.busy(take_id):
        raise HTTPException(409, "this take's picture is being made")
    opts = _extract_art_options(body)
    problem = artwork.resolve_drawing_problem(opts) if opts else artwork.drawing_problem()
    if problem:
        raise HTTPException(400, problem)
    if opts:
        is_direct = bool((body and body.direct) or opts.get("mode") == "direct")
        if is_direct and not (opts.get("prompt") or (body.style if body else "") or "").strip():
            raise HTTPException(400, "Enter a prompt to draw.")
        jobs.start_art(take_id, (body.style if body else None), direct=is_direct, options=opts)
    elif body and body.direct:
        jobs.start_art(take_id, body.style, direct=True)
    else:
        jobs.start_art(take_id, (body.style if body else None))
    return artwork.info(take_id)


@app.post("/api/takes/{take_id}/art/draft-prompt")
async def draft_take_art_prompt(take_id: str, body: TakeArtIn | None = None) -> dict:
    """Draft the image prompt for a take without drawing yet, so Artwork Studio can edit it."""
    take = one("SELECT * FROM takes WHERE id = ?", (take_id,))
    if not take:
        raise HTTPException(404, "no such take")
    opts = _extract_art_options(body) or {}
    if body and body.style is not None and "style" not in opts:
        opts["style"] = body.style
    try:
        return await jobs.draft_art_prompt(take, opts)
    except RuntimeError as exc:
        msg = str(exc)
        status = 409 if "song is being made" in msg else 400
        raise HTTPException(status, msg) from exc


@app.post("/api/takes/{take_id}/art/compose")
async def compose_take_art(
    take_id: str,
    image: UploadFile = File(...),
    overlay: str | None = Form(None),
    base: UploadFile | None = File(None),
) -> dict:
    """Save a client-composited artwork PNG with its non-destructive text overlay state.  `base` is the picture
    under the text, for a take with no picture of its own yet (blank, or showing another take's cover)."""
    _own_picture(take_id)
    if artwork.busy(take_id):
        raise HTTPException(409, "this take's picture is being made")
    overlay_obj: dict[str, Any] | None = None
    if overlay is not None and overlay.strip():
        try:
            parsed = json.loads(overlay)
        except ValueError as exc:
            raise HTTPException(400, "invalid overlay JSON") from exc
        if not isinstance(parsed, dict):
            raise HTTPException(400, "overlay must be a JSON object")
        overlay_obj = parsed
    data = await image.read()
    base_data = await base.read() if base is not None else None
    try:
        await asyncio.to_thread(artwork.save_composed, take_id, data, overlay_obj, base_data)
    except ValueError as exc:
        raise HTTPException(400, str(exc)) from exc
    return artwork.info(take_id)


class ArtLayoutIn(BaseModel):
    overlay: dict[str, Any]


@app.put("/api/takes/{take_id}/art/layout")
def put_take_art_layout(take_id: str, body: ArtLayoutIn) -> dict:
    """The Artwork studio's text for a take with no picture yet, kept until one arrives rather than made a cover."""
    _own_picture(take_id)
    if artwork.busy(take_id):
        raise HTTPException(409, "this take's picture is being made")
    try:
        artwork.save_layout(take_id, body.overlay)
    except ValueError as exc:
        raise HTTPException(409, str(exc)) from exc
    return artwork.info(take_id)


@app.delete("/api/takes/{take_id}/art/overlay")
def delete_take_art_overlay(take_id: str) -> dict:
    """Revert a composed text overlay back to the clean pre-overlay image."""
    _own_picture(take_id)
    if artwork.busy(take_id):
        raise HTTPException(409, "this take's picture is being made")
    artwork.revert_overlay(take_id)
    return artwork.info(take_id)


@app.post("/api/takes/{take_id}/art/upload")
async def upload_take_art(take_id: str, image: UploadFile = File(...)) -> dict:
    """Upload a custom image file to replace this take's cover, archiving the previous one."""
    _own_picture(take_id)
    if artwork.busy(take_id):
        raise HTTPException(409, "this take's picture is being made")
    data = await image.read()
    try:
        await asyncio.to_thread(artwork.save_upload, take_id, data)
        await asyncio.to_thread(artwork.add_to_pool, data, image.filename or "", take_id=take_id, kind="upload")
    except ValueError as exc:
        raise HTTPException(400, str(exc)) from exc
    return artwork.info(take_id)


@app.get("/api/art/uploads")
def art_uploads() -> dict:
    """Every picture uploaded, for any take."""
    return {"items": artwork.list_pool()}


class PortraitGenerateIn(BaseModel):
    prompt: str = Field(..., min_length=2, max_length=1500)
    take_id: str = ""
    kind: str = "portrait"


@app.post("/api/art/uploads/generate")
async def generate_art_upload(body: PortraitGenerateIn) -> dict:
    """Draw a singer portrait or still straight into the shared uploads, without touching any take's cover: a job, whose
    result names the picture."""
    drawer = artwork.resolve_drawer(None)
    if drawer == "none":
        raise HTTPException(400, "no image generator is set up yet")
    kind = body.kind if body.kind in artwork.POOL_KINDS else "portrait"
    return _video_task(body.take_id, "drawing the singer" if kind == "portrait" else "drawing the picture", drawer == "local",
                       lambda job: video.draw_portrait(job, body.prompt, body.take_id, kind))


class SingerEnrichIn(BaseModel):
    prompt: str = Field(..., min_length=2, max_length=1500)
    take_id: str = ""


@app.post("/api/art/uploads/enrich")
async def enrich_singer_prompt(body: SingerEnrichIn) -> dict:
    """An LLM writes a few words about a singer out in full: a job, whose result is the prompt.  Nothing is drawn."""
    who = video.enricher()
    if not who:
        raise HTTPException(400, "no LLM is set to describe take pictures (Settings)")
    return _video_task(body.take_id, "writing the description", who["id"] == "gemma",
                       lambda job: video.enrich_singer(job, body.prompt, who["id"]))


@app.post("/api/art/uploads")
async def add_art_upload(image: UploadFile = File(...), take_id: str = Form(""), kind: str = Form("upload")) -> dict:
    """A picture added to the uploads without changing any cover (the Storyboard's singer or scene still)."""
    data = await image.read()
    try:
        pool_id = await asyncio.to_thread(
            artwork.add_to_pool, data, image.filename or "", take_id=take_id, kind=kind
        )
    except ValueError as exc:
        raise HTTPException(400, str(exc)) from exc
    return {"id": pool_id, "items": artwork.list_pool()}


class PoolPruneIn(BaseModel):
    take_id: str = ""


@app.post("/api/art/uploads/prune")
def prune_art_uploads(body: PoolPruneIn | None = None) -> dict:
    """Remove unreferenced auto-generated video stills (keyframes & singer angles) from the uploads pool."""
    tid = (body.take_id if body else "") or ""
    removed = artwork.prune_pool_unused(take_id=tid, kinds=("keyframe", "angle"))
    return {"removed": removed, "items": artwork.list_pool()}


@app.get("/api/art/uploads/{pool_id}.png")
def art_upload_png(pool_id: str, v: str | None = None) -> FileResponse:
    path = artwork.pool_path(pool_id)
    if not path:
        raise HTTPException(404, "no such upload")
    return FileResponse(path, media_type="image/png", headers={"Cache-Control": "max-age=31536000, immutable" if v else "no-cache"})


@app.get("/api/art/uploads/{pool_id}.thumb")
def art_upload_thumb(pool_id: str, v: str | None = None) -> FileResponse:
    path = artwork.pool_path(pool_id)
    thumb = path.with_suffix(".thumb") if path else None
    if not thumb or not thumb.is_file():
        raise HTTPException(404, "no such upload")
    kind = "image/webp" if thumb.read_bytes()[:4] == b"RIFF" else "image/png"
    return FileResponse(thumb, media_type=kind, headers={"Cache-Control": "max-age=31536000, immutable" if v else "no-cache"})


@app.delete("/api/art/uploads/{pool_id}")
def delete_art_upload(pool_id: str, take_id: str = "", force: bool = False) -> dict:
    """Delete an uploaded or drawn picture.  One that other takes' videos use goes only when that is meant (`force`)."""
    others = artwork.pool_users(pool_id) - {take_id}
    if others and not force:
        raise HTTPException(409, "other takes use this picture")
    if not artwork.delete_from_pool(pool_id):
        raise HTTPException(404, "no such upload")
    video.forget_singer_picture(pool_id)
    return {"items": artwork.list_pool()}


@app.post("/api/takes/{take_id}/art/uploads/{pool_id}")
async def use_art_upload(take_id: str, pool_id: str) -> dict:
    """An uploaded picture as this take's cover, the previous one kept in its history."""
    if not one("SELECT id FROM takes WHERE id = ?", (take_id,)):
        raise HTTPException(404, "no such take")
    if artwork.busy(take_id):
        raise HTTPException(409, "this take's picture is being made")
    path = artwork.pool_path(pool_id)
    if not path:
        raise HTTPException(404, "no such upload")
    await asyncio.to_thread(artwork.save_upload, take_id, path.read_bytes())
    os.utime(path)          # used: to the front
    return artwork.info(take_id)


@app.get("/api/takes/{take_id}/art/history/{item_id}.png")
def take_art_history_png(take_id: str, item_id: str, v: str | None = None) -> FileResponse:
    if not one("SELECT id FROM takes WHERE id = ?", (take_id,)):
        raise HTTPException(404, "no such take")
    path = artwork.history_png_path(take_id, item_id)
    if not path:
        raise HTTPException(404, "no such artwork history item")
    caching = "public, max-age=31536000, immutable" if v else "no-cache"
    return FileResponse(path, media_type="image/png", headers={"Cache-Control": caching})


@app.post("/api/takes/{take_id}/art/history/{item_id}/restore")
def restore_take_art_history(take_id: str, item_id: str) -> dict:
    _own_picture(take_id)
    if artwork.busy(take_id):
        raise HTTPException(409, "this take's picture is being made")
    if not artwork.restore_history(take_id, item_id):
        raise HTTPException(404, "no such artwork history item")
    return artwork.info(take_id)


@app.delete("/api/takes/{take_id}/art/history/{item_id}")
def delete_take_art_history(take_id: str, item_id: str) -> dict:
    _own_picture(take_id)
    if not artwork.delete_history(take_id, item_id):
        raise HTTPException(404, "no such artwork history item")
    return artwork.info(take_id)


@app.get("/api/takes/{take_id}/art.png")
def take_art_png(take_id: str, drawn: bool = False, thumb: bool = False,
                 base: bool = False, v: str | None = None) -> Response:
    """The picture, or with `drawn` the image model's own before its background was taken out, or with `thumb` a
    small copy for the faint backgrounds behind cards, or with `base` the clean image prior to text overlay.
    An address with `v` (the picture's time, which the take lists give) never changes what it holds, so the
    browser keeps it rather than asking again on every load."""
    caching = "public, max-age=31536000, immutable" if v else "no-cache"
    if thumb and not drawn and not base:
        made = artwork.thumbnail(take_id)
        if made:
            try:    # its bytes, not the file: a new picture takes the old thumbnail away, even between here and sending it
                return Response(made[0].read_bytes(), media_type=made[1], headers={"Cache-Control": caching})
            except OSError as exc:
                log.warning("The thumbnail of %s went as it was read, so the whole picture is sent: %s", take_id, exc)
    if base:
        bpath = artwork.base_path(take_id)
        path = bpath if bpath.exists() else artwork.png_path(take_id)
    else:
        path = artwork.drawn_path(take_id) if drawn else artwork.png_path(take_id)
    if not path.exists():
        raise HTTPException(404, "no picture")
    return FileResponse(path, media_type="image/png", headers={"Cache-Control": caching})


# ---------------------------------------------------------------- animated covers (#86)

class AnimationRenderIn(BaseModel):
    preview: bool = False
    format: str = Field("square", pattern="^(square|vertical|landscape)$")
    length: str = Field("full", pattern="^(full|clip)$")
    clip_seconds: int = Field(30, ge=5, le=180)
    start: float | None = Field(None, ge=0)
    settings: dict[str, Any] | None = None
    resume: bool = False
    quality: str | None = Field(None, pattern="^(draft|standard|large)$")     # for scenes drawn and waiting: not the one in the settings
    shot_seconds: float | None = Field(None, ge=2.0, le=30.0)


class ShotChange(BaseModel):
    """A change to one shot of a saved video."""
    index: int = Field(..., ge=0, le=500)
    prompt: str | None = Field(None, max_length=2000)
    camera: str | None = Field(None, pattern="^(singer|scene)$")
    # who sings it instead: an upload or an earlier cover, "cover" for whoever is on it, "both" for the two singers together
    singer: str | None = Field(None, max_length=60)
    mood: str | None = Field(None, pattern="^(|" + "|".join(singer_details.MOODS) + ")$")     # how it is sung; "" as the look has it
    restore: int | None = Field(None, ge=1)       # one of the shot's earlier versions, brought back


class AnimationShotIn(ShotChange):
    name: str = Field(..., max_length=32)
    still_only: bool = False                      # only its picture: the video is not made yet


class AnimationShotsIn(BaseModel):
    name: str = Field(..., max_length=32)
    changes: list[ShotChange] = Field(..., min_length=1, max_length=500)


class QuickVideoIn(BaseModel):
    who: str = Field("cover", pattern="^(picture|draw|cover|nobody)$")
    singer: str = Field("", max_length=60)        # for "picture": an upload or an earlier cover
    singer_2: str | None = Field(None, max_length=60)     # who sings the other voice's lines; "" for the same singer
    voice: str | None = Field(None, pattern="^(male|female|)$")     # the main singer's, of two; "" as the song says
    describe: str = Field("", max_length=1500)    # for "draw"
    look: str = Field("cover", max_length=20)     # one of animation.LOOKS, or "keep" for the Storyboard as it is
    format: str = Field("landscape", pattern="^(square|vertical|landscape)$")
    stop_at: str = Field("scenes", pattern="^(story|scenes)$")     # what to look over next: the story, or its scenes drawn


class AnimationUpgradeIn(BaseModel):
    name: str = Field(..., max_length=32)


def _video_task(take_id: str, what: str, gpu: bool, work: Any) -> dict:
    """Start one of the Storyboard's jobs: it waits its turn in the GPU lane, or starts at once if it needs no GPU."""
    job = animation.new_job(take_id, preview=False, fmt="square", length="full", clip_seconds=0, start=None, settings={},
                            task=what, work=work)
    jobs.start_animation(job, gpu)
    return {"job": animation.public_job(job)}


@app.get("/api/animation/jobs/{job_id}")
def animation_job(job_id: str) -> dict:
    job = animation.JOBS.get(job_id)
    if not job:
        raise HTTPException(404, "no such job")
    return {"job": animation.public_job(job)}


@app.post("/api/animation/jobs/{job_id}/cancel")
async def cancel_animation_job(job_id: str) -> dict:
    if not await jobs.cancel_animation(job_id):
        raise HTTPException(409, "it is not running")
    return {"job": animation.public_job(animation.JOBS[job_id])}


def _animation_take(take_id: str):
    take = one("SELECT id, title, style, kind, lyrics, abc, audio_path, duration, parent_id FROM takes WHERE id = ?", (take_id,))
    if not take:
        raise HTTPException(404, "no such take")
    return take


@app.get("/api/takes/{take_id}/animation")
def take_animation(take_id: str) -> dict:
    """The take's music video: whether one can be made here, its settings, the videos kept, checkpointed shots and any job."""
    take = _animation_take(take_id)
    has_picture = artwork.png_path(take_id).exists()
    timing = animation.timing_of(take["abc"])
    settings = animation.load_settings(take_id)
    history = [{"id": h["id"], "v": h.get("v"), "digest": h.get("digest")} for h in artwork.list_history(take_id)] \
        if has_picture else []
    audio_path = Path(take["audio_path"]) if take["audio_path"] else None
    vocal_ready = bool(audio_path and audio_path.is_file() and video.cached_vocal(take_id, audio_path))
    song = video.song_of(take, settings)
    return {"engine_kind": getattr(ENGINE, "kind", "comfyui"),
            "has_picture": has_picture, "settings": settings, "defaults": animation.DEFAULTS,
            "renders": animation.renders(take_id), "job": animation.job_for(take_id),
            "parts": animation.all_parts_states(take_id), "versions": animation.versions(take_id), "films": animation.films(take_id),
            "looks": list(animation.LOOKS), "look_cast": {k: animation.look_cast(k) for k in animation.LOOKS},
            "look_settings": {k: {x: v[x] for x in ("ltx_pacing", "ltx_cutaways", "ltx_transition")} for k, v in animation.LOOKS.items()},
            "cues": [c["cue"] for c in song.cues], "ltx": jobs.can_ltx(), "ltx_missing": jobs.ltx_missing(),
            "cond_cache": jobs.can_ltx_cond_cache(), "shot_lists": True, "shot_singer": True, "shot_mood": True, "render_quality": True,
            "pairs": artwork.flux2_ref_ready(),        # two singers can be drawn together
            # a song that marks nobody's lines, or not all of them, can be given a second singer
            "add_singer": take["kind"] != "instrumental" and any(not ln["cue"] for ln in voices.sung_lines(song.words or "")),
            # the main singer's voice, and the second's where the lyrics mark lines for each
            "voices": list(animation.voices_in(song.words, take["style"])), "cover_empty": has_picture and animation.cover_shows_nobody(take_id),
            "best_quality": True, "best_fits": video.fits_large(),
            "ltx_latent_cache": jobs.can_ltx_latent_cache(),
            "can_draw_portrait": artwork.resolve_drawer(None) in ("local", "external"),
            "max_photos": animation.MAX_PHOTOS, "flux2_ref": artwork.flux2_ref_ready(), "enricher": video.enricher(),
            "ltx_prompt_default": animation.ltx_prompt(take_id, {}),
            "ltx_enhancer": artwork.gemma_ready(),
            "ltx_estimate": animation.estimate_ltx(video.plan_of(take_id, settings, song), settings["ltx_quality"]),
            "vocal_ready": vocal_ready, "beats_ready": bool(song.beats), "sync_source": song.sync_source,
            "is_instrumental": take["kind"] == "instrumental", "has_words": bool(song.words),
            "storyline": "gemma" if artwork.gemma_ready() else ("external" if llm.is_external_enabled() else None),
            "preview": _preview_info(take_id), "history": history, "uploads": artwork.list_pool(),
            "cover_digest": (artwork._sha256_file(artwork.png_path(take_id)) or "")[:16] if has_picture else "",
            "duration": take["duration"],
            "timing": {k: timing.get(k) for k in ("bpm", "beats_per_bar", "bars", "sections")} if timing else None,
            "formats": {k: list(v) for k, v in animation.FORMATS.items()}, "clip_seconds": list(animation.CLIP_SECONDS)}


def _preview_info(take_id: str) -> dict | None:
    """The newest preview made, of any shape."""
    made = [(p.stat().st_mtime_ns, fmt, p) for fmt in animation.FORMATS
            if (p := animation.folder(take_id) / f"{fmt}-preview.mp4").is_file()]
    if not made:
        return None
    v, fmt, p = max(made)
    try:
        meta = json.loads(p.with_suffix(".json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        meta = {}
    made_from = meta.get("stamp")
    return {"name": f"{fmt}-preview", "format": fmt, "v": v, "start": meta.get("start") or 0.0, "seconds": meta.get("seconds"),
            "stale_picture": made_from != animation.picture_stamp(take_id)}


@app.get("/api/takes/{take_id}/animation/progress")
def take_animation_progress(take_id: str) -> dict:
    """What the page asks for while a job runs: the job, and the shots of the video it is making."""
    job = animation.job_for(take_id)
    name = (job or {}).get("target_name")
    return {"job": job, "parts": {name: animation.parts_state(take_id, name)} if name else {}}


@app.put("/api/takes/{take_id}/animation/settings")
def put_animation_settings(take_id: str, body: dict[str, Any], story: bool = False) -> dict:
    """`story`: the story's pieces (ltx_board) were changed, so the text the video follows is written again from them."""
    take = _animation_take(take_id)
    before = animation.load_settings(take_id)["ltx_details"]
    saved = animation.save_settings(take_id, video.with_story_text(take, body) if story else body)
    for spec, details in saved["ltx_details"].items():
        if spec.startswith("u:") and before.get(spec) != details:
            artwork.set_pool_details(spec[2:], details)
    return {"settings": saved, "stale": animation.stale(take_id)}


class StorylineIn(BaseModel):
    text: str = ""
    singer: str | None = None      # the singer picture chosen on the page, which may not be saved yet
    board: dict[str, Any] | None = None     # the Storyboard window's choices, for the storyline to follow
    settings: dict[str, Any] | None = None  # live pacing/cutaways so Director's Cut matches the visible timeline


class AnimationPlanIn(BaseModel):
    settings: dict[str, Any] = {}


@app.post("/api/takes/{take_id}/animation/plan")
def animation_plan(take_id: str, body: AnimationPlanIn) -> dict:
    """The shots a whole-song video from the video model would be made in, for these (perhaps unsaved) settings: the
    sections (each sung or not) and each shot's time, camera and what the video model is told.  Nothing is made."""
    take = _animation_take(take_id)
    settings = animation.clean_settings(body.settings)
    song = video.song_of(take, settings)
    plan = video.plan_of(take_id, settings, song)
    return {"sections": song.cues, "sync_source": song.sync_source, "beat_locked": bool(song.beats),
            "scenes": sum(1 for p in plan if p.get("new")),
            "director_cut_active": bool(settings.get("ltx_director_cuts") and settings.get("ltx_cutaways") in ("some", "many")),
            "estimate": animation.estimate_ltx(plan, settings["ltx_quality"]),
            "lost_edits": animation.lost_edits(settings, plan),
            "parts": [{**{k: p[k] for k in ("at", "until", "camera", "prompt", "sung", "new", "transition",
                                            "section_cue", "singer_angle_idx", "picture", "director_cut",
                                            "custom_hold", "custom_prompt", "custom_camera") if k in p},
                       "mood": animation.mood_told(p["prompt"]) if p["camera"] == "singer" else "", "custom_mood": "mood" in p,
                       # the name a change to this shot is kept under: the one it has, or the one a first change takes
                       "edit": p.get("edit") or animation.edit_key(p)} for p in plan]}


def _llm_needed() -> bool:
    """Whether the LLM that writes for the videos needs the GPU; refused where there is none."""
    if artwork.gemma_ready():
        return True
    if llm.is_external_enabled():
        return False
    raise HTTPException(400, "this needs Gemma (the Lyric drafts install option) or an external LLM, and neither is set up")


@app.post("/api/takes/{take_id}/animation/direct-cuts")
async def animation_direct_cuts(take_id: str, body: AnimationPlanIn) -> dict:
    """The LLM chooses the singer, a scene or staying on the last shot for every line sung: a job, with the cuts as
    its result."""
    take = _animation_take(take_id)
    settings = animation.clean_settings({**animation.load_settings(take_id), **(body.settings or {})})
    if settings.get("ltx_cutaways") not in ("some", "many"):
        raise HTTPException(400, "set Scenes without the singer to Some or Many first")
    if not video.song_of(take).lines:
        raise HTTPException(400, "this take has no sung lyrics to cut between singer and story")
    return _video_task(take_id, "choosing the cuts", _llm_needed(), lambda job: video.choose_cuts(job, take_id, settings))


class SingerAnglesIn(BaseModel):
    singer: str = ""
    place: str = ""
    looks: str = ""
    format: str = "square"


def _drawer_needed() -> bool:
    """Whether drawing a scene or an angle needs the GPU; refused where nothing can draw."""
    drawer = artwork.resolve_drawer(None)
    if artwork.flux2_ref_ready() or drawer == "local":
        return True
    if drawer == "none":
        raise HTTPException(400, "no image generator is set up yet")
    return False


@app.post("/api/takes/{take_id}/animation/singer-angles")
async def animation_singer_angles(take_id: str, body: SingerAnglesIn) -> dict:
    """Draw the singer's picture from three more camera positions: a job, with the angles as its result."""
    _animation_take(take_id)
    fmt = body.format if body.format in animation.FORMATS else "square"
    return _video_task(take_id, "drawing the singer", _drawer_needed(), lambda job: video.draw_angles(
        job, take_id, body.singer, place=body.place, looks=body.looks, fmt=fmt, again=True))


class SingerLookIn(BaseModel):
    singer: str = ""


@app.post("/api/takes/{take_id}/animation/singer-details")
async def animation_singer_details(take_id: str, body: SingerLookIn) -> dict:
    """Gemma looks at a singer's picture and says what their hair, facial hair and glasses are: a job, with them as its result."""
    _animation_take(take_id)
    if not artwork.gemma_ready():
        raise HTTPException(400, "this needs Gemma (the Lyric drafts install option)")
    if body.singer and animation.picture_missing(take_id, body.singer):
        raise HTTPException(404, "that picture was not found")
    return _video_task(take_id, "looking at the singer", True, lambda job: video.look_at_singer(job, take_id, body.singer))


class KeyframesIn(BaseModel):
    sections: list[dict[str, Any]] = Field(default_factory=list)
    place: str = ""
    looks: str = ""
    singer: str = ""
    who: str = "place"
    format: str = "square"


@app.post("/api/takes/{take_id}/animation/keyframes")
async def animation_keyframes(take_id: str, body: KeyframesIn) -> dict:
    """Draw a picture for each of these sections' scenes: a job, with them as its result (and, as each is drawn, so far)."""
    _animation_take(take_id)
    if not body.sections:
        raise HTTPException(400, "no sections were given to draw")
    fmt = body.format if body.format in animation.FORMATS else "square"
    who = body.who if body.who in animation.STORY_WHO else "place"
    return _video_task(take_id, "drawing the scenes", _drawer_needed(), lambda job: video.draw_scenes(
        job, take_id, body.sections, place=body.place, looks=body.looks, who=who, fmt=fmt))


@app.post("/api/takes/{take_id}/animation/storyline")
async def animation_storyline(take_id: str, body: StorylineIn) -> dict:
    """An LLM writes the video's story: the scene, then a line for each section of the song.  A job, with the text and
    its pieces as the result."""
    take = _animation_take(take_id)
    gpu = _llm_needed()
    if not video.song_of(take).cues:
        raise HTTPException(400, "this take has no sections or duration to write a storyline over")
    settings = {**(body.settings or {}), **({"ltx_singer": body.singer} if body.singer is not None else {})}
    return _video_task(take_id, "writing the story", gpu, lambda job: video.write_storyline(
        job, take_id, text=body.text or "", board=body.board, settings=settings))


@app.post("/api/takes/{take_id}/animation/render")
def render_animation(take_id: str, body: AnimationRenderIn) -> dict:
    """Queue a preview (a few seconds, small) or the take's music video, in the GPU lane."""
    _animation_take(take_id)
    if not artwork.png_path(take_id).exists():
        raise HTTPException(409, "this take has no picture to start from")
    _needs_video_model()
    _not_busy(take_id)
    settings = animation.save_settings(take_id, body.settings) if body.settings is not None else animation.load_settings(take_id)
    # A preview starts where asked, else where the clip would (the first chorus).
    job = animation.new_job(take_id, preview=body.preview, fmt=body.format, length=body.length,
                            clip_seconds=float(body.clip_seconds), start=body.start, settings=settings,
                            resume=body.resume, shot_seconds=body.shot_seconds, quality=body.quality)
    jobs.start_animation(job)
    return {"job": animation.job_for(take_id)}


def _not_busy(take_id: str) -> None:
    job = animation.job_for(take_id) if animation.busy(take_id) else None
    if job:
        raise HTTPException(409, f"wait for the Storyboard to finish {job['task']}" if job.get("task")
                            else "this take's video is already being made")


def _needs_video_model() -> None:
    if jobs.can_ltx():
        return
    missing = jobs.ltx_missing()
    if missing:
        raise HTTPException(409, f"the video model (LTX-2.5) is missing files in the engine: {', '.join(missing)}")
    raise HTTPException(409, "the video model (LTX-2.5) is not installed in the ComfyUI engine")


def _saved_video_job(take_id: str, name: str, **what: Any) -> dict:
    """Start a job on a video whose shots are kept."""
    state = animation.load_parts_plan(take_id, name)
    job = animation.new_job(
        take_id, preview=state.get("length") == "preview", fmt=state.get("format") or "square",
        length="clip" if state.get("length") == "clip" else "full", clip_seconds=float(state.get("seconds") or 30.0),
        start=state.get("start"), settings=animation.load_settings(take_id), **what)
    jobs.start_animation(job)
    return {"job": animation.job_for(take_id)}


@app.post("/api/takes/{take_id}/animation/quick")
def quick_video(take_id: str, body: QuickVideoIn) -> dict:
    """A music video, a step at a time (Guided): who is in it, a look and a shape.  The story is written, the scenes planned and
    their pictures drawn; then it waits to be looked over before any of the video is made.  With `stop_at` "story" it
    waits as soon as the story is written."""
    _animation_take(take_id)
    if not artwork.png_path(take_id).exists():
        raise HTTPException(409, "this take has no picture to start from")
    _needs_video_model()
    _not_busy(take_id)
    if body.look != "keep" and body.look not in animation.LOOKS:
        raise HTTPException(400, "no such look")
    if body.who == "draw" and not body.describe.strip():
        raise HTTPException(400, "say what the singer looks like")
    if body.who == "draw" and artwork.resolve_drawer(None) not in ("local", "external"):
        raise HTTPException(400, "no image generator is set up yet")
    now = animation.load_settings(take_id)
    settings = dict(now)
    if body.look != "keep":
        look = {"ltx_treatment": "", "ltx_look": body.look, **animation.LOOKS[body.look]}
        # a new story: changes made to single shots of the last one have nothing to belong to
        settings.update({k: v for k, v in look.items() if k != "board"}, ltx_board=animation.clean_board({"perf": "move", **look["board"]}),
                        ltx_overrides={}, ltx_director_cuts={}, ltx_section_pics={})
    elif not settings["ltx_treatment"]:       # a story written before its look had one: its scenes are drawn by it now
        settings["ltx_treatment"] = (animation.LOOKS.get(settings["ltx_look"]) or {}).get("ltx_treatment", "")
    if body.who == "nobody":
        settings["ltx_cutaways"] = "all"
        if settings.get("ltx_board"):
            # a treatment is about its people, whether or not one of them sings
            settings["ltx_board"] = {**settings["ltx_board"], "who": "people" if settings["ltx_treatment"] else "place", "looks": ""}
    elif settings.get("ltx_cutaways") == "all":
        settings["ltx_cutaways"] = "some"
    if body.who in ("picture", "cover"):
        singer = body.singer if body.who == "picture" else ""
        if singer != now["ltx_singer"]:
            settings.update(ltx_singer=singer, ltx_singer_angles=[], ltx_singer_photos=[])
            if body.look == "keep" and settings.get("ltx_board"):     # it says what the last singer looks like
                settings["ltx_board"] = {**settings["ltx_board"], "looks": ""}
    if body.singer_2 is not None and body.singer_2 != now["ltx_singer_2"]:
        settings["ltx_singer_2"] = body.singer_2
        if not settings["ltx_treatment"]:         # the two are drawn into one place, so not in the main one's own picture
            settings["ltx_singer_angles"] = []
    if body.voice is not None:
        settings["ltx_voice"] = body.voice
    settings = animation.save_settings(take_id, settings)
    job = animation.new_job(take_id, preview=False, fmt=body.format, length="full", clip_seconds=30.0, start=None,
                            settings=settings, prepare=True, stop_at=body.stop_at,
                            quick={"describe": body.describe.strip() if body.who == "draw" else "", "from_cover": body.who == "cover",
                                   "keep_story": body.look == "keep"})
    jobs.start_animation(job)
    return {"job": animation.job_for(take_id)}


@app.post("/api/takes/{take_id}/animation/shot")
def change_animation_shot(take_id: str, body: AnimationShotIn) -> dict:
    """Make one shot of a saved video again (as it is, in other words, or turned to the singer or to a scene), or
    bring back an earlier version of it."""
    return _change_shots(take_id, body.name, [body], body.still_only)


@app.post("/api/takes/{take_id}/animation/shots")
def change_animation_shots(take_id: str, body: AnimationShotsIn) -> dict:
    """Change several shots of a saved video in one go.  The video is put together again when it is asked for (resume)."""
    return _change_shots(take_id, body.name, body.changes)


def _change_shots(take_id: str, name: str, changes: list[ShotChange], still_only: bool = False) -> dict:
    _animation_take(take_id)
    state = animation.load_parts_plan(take_id, name)
    if not state or any(c.index >= len(state["parts"]) for c in changes):
        raise HTTPException(404, "no saved shot found to change")
    if len({c.index for c in changes}) < len(changes):
        raise HTTPException(400, "a shot can only be changed one way at a time")
    if any(c.restore is None for c in changes):
        _needs_video_model()
    _not_busy(take_id)
    if any(c.camera == "singer" and c.restore is None and not state["parts"][c.index].get("sung") for c in changes):
        raise HTTPException(400, "no one sings in this shot")
    for c in changes:
        if c.mood is not None and c.restore is None and (c.camera or state["parts"][c.index].get("camera")) != "singer":
            raise HTTPException(400, "only a shot of the singer can have a mood")
        if c.singer and c.restore is None:
            if c.camera == "scene" or (not c.camera and state["parts"][c.index].get("camera") != "singer"):
                raise HTTPException(400, "only a shot of the singer can have another singer")
            made_with = animation.clean_settings(state.get("settings"))
            if c.singer == animation.TOGETHER:
                if not animation.can_pair(take_id, made_with):
                    raise HTTPException(400, "there are not two singers in this video")
            elif c.singer == "cover" and not made_with["ltx_singer"]:
                pass                    # back to whoever is on it
            elif not animation.clean_picture(c.singer) or animation.picture_missing(take_id, c.singer):
                raise HTTPException(400, "that picture was not found")
    return _saved_video_job(take_id, name, edit={"name": name, "still_only": still_only, "changes": [
        c.model_dump(include={"index", "prompt", "camera", "singer", "mood", "restore"}) for c in changes]})


@app.post("/api/takes/{take_id}/animation/upgrade")
def upgrade_animation(take_id: str, body: AnimationUpgradeIn) -> dict:
    """Upgrade a completed Draft LTX video to High Quality (768p) via Stage-2 latent refinement."""
    _animation_take(take_id)
    if not animation.RENDER_NAME_RE.match(body.name):
        raise HTTPException(404, "no such video")
    _needs_video_model()
    _not_busy(take_id)
    state = animation.load_parts_plan(take_id, body.name)
    if not state or not state.get("parts"):
        raise HTTPException(404, "no saved draft shots found to upgrade")
    st = animation.parts_state(take_id, body.name)
    if not st or st["done"] < st["total"]:
        raise HTTPException(409, "finish all draft shots before upgrading to high quality")
    if not st["can_upgrade"]:
        raise HTTPException(409, "this video is already high quality")
    return _saved_video_job(take_id, body.name, upgrade_name=body.name)


@app.post("/api/takes/{take_id}/animation/versions/{name}/{version}/restore")
def restore_animation_version(take_id: str, name: str, version: str) -> dict:
    """Bring back an earlier video, setting aside the one it replaces."""
    _animation_take(take_id)
    if animation.busy(take_id):
        raise HTTPException(409, "this take's video is being made")
    if not animation.restore_version(take_id, name, version):
        raise HTTPException(404, "no such version")
    return take_animation(take_id)


@app.delete("/api/takes/{take_id}/animation/versions/{name}/{version}")
def delete_animation_version(take_id: str, name: str, version: str, shots: bool = False) -> dict:
    """Delete an earlier video, or with `shots` only the shots it was made from."""
    _animation_take(take_id)
    if animation.busy(take_id):
        raise HTTPException(409, "this take's video is being made")
    if not animation.VERSION_ID_RE.match(version) or not animation.delete_film(take_id, name, version, shots):
        raise HTTPException(404, "no such version")
    return {"versions": animation.versions(take_id), "films": animation.films(take_id)}


@app.get("/api/takes/{take_id}/animation/versions/{name}/{version}.mp4")
def animation_version_file(take_id: str, name: str, version: str, download: bool = False) -> FileResponse:
    path = animation.version_video(take_id, name, version)
    if not path:
        raise HTTPException(404, "no such version")
    return FileResponse(path, media_type="video/mp4", filename=f"{_video_title(_animation_take(take_id))} ({name} {version}).mp4",
                        content_disposition_type="attachment" if download else "inline",
                        headers={"Cache-Control": "no-cache"})


def _film_file(take_id: str, film: str) -> Path | None:
    """The file of one of the take's videos: "landscape-full" for the one in use, "landscape-full/<version>" for another."""
    name, _, version = film.partition("/")
    if version:
        return animation.version_video(take_id, name, version)
    return animation.folder(take_id) / f"{name}.mp4" if animation.RENDER_NAME_RE.match(name) else None


def _video_title(take: dict) -> str:
    return "".join(ch for ch in (take["title"] or "take") if ch.isalnum() or ch in " -_")[:60].strip() or "take"


@app.delete("/api/takes/{take_id}/animation/parts/{name}")
def delete_animation_parts(take_id: str, name: str) -> dict:
    """Discard saved checkpointed LTX shots for one render target."""
    _animation_take(take_id)
    if not animation.RENDER_NAME_RE.match(name):
        raise HTTPException(404, "no such saved shots")
    if animation.busy(take_id):
        raise HTTPException(409, "cannot discard shots while a video is being made")
    animation.delete_parts(take_id, name)
    return {"parts": animation.all_parts_states(take_id)}


@app.get("/api/takes/{take_id}/animation/parts/{name}/{index}.mp4")
def animation_part_clip(take_id: str, name: str, index: int) -> FileResponse:
    if not animation.RENDER_NAME_RE.match(name) or index < 0 or index > 500:
        raise HTTPException(404, "no such shot")
    pdir = animation.parts_dir(take_id, name)
    play = pdir / f"p{index:03d}-play.mp4"
    path = play if play.is_file() else (pdir / f"p{index:03d}.mp4")
    if not path.is_file():
        raise HTTPException(404, "no such shot")
    _animation_take(take_id)
    return FileResponse(path, media_type="video/mp4", headers={"Cache-Control": "no-cache"})


@app.get("/api/takes/{take_id}/animation/parts/{name}/{index}/picture")
def animation_part_picture(take_id: str, name: str, index: int) -> FileResponse:
    """The picture a shot opens on, to look over before the shot is made."""
    path = animation.shot_picture(take_id, name, index)
    if not path:
        raise HTTPException(404, "this shot has no picture of its own")
    return FileResponse(path, headers={"Cache-Control": "no-cache"})


@app.get("/api/takes/{take_id}/animation/parts/{name}/{index}.jpg")
def animation_part_thumb(take_id: str, name: str, index: int) -> FileResponse:
    if not animation.RENDER_NAME_RE.match(name) or index < 0 or index > 500:
        raise HTTPException(404, "no such thumbnail")
    path = animation.parts_dir(take_id, name) / f"p{index:03d}.jpg"
    if not path.is_file():
        raise HTTPException(404, "no such thumbnail")
    _animation_take(take_id)
    return FileResponse(path, media_type="image/jpeg", headers={"Cache-Control": "no-cache"})


@app.post("/api/takes/{take_id}/animation/cancel")
async def cancel_animation(take_id: str) -> dict:
    job = animation.job_for(take_id)
    if not job or not await jobs.cancel_animation(job["id"]):
        raise HTTPException(409, "nothing is being made for this take")
    return {"job": animation.job_for(take_id)}


@app.get("/api/takes/{take_id}/animation/{name}.mp4")
def animation_file(take_id: str, name: str, download: bool = False) -> FileResponse:
    if not animation.RENDER_NAME_RE.match(name):
        raise HTTPException(404, "no such video")
    path = animation.folder(take_id) / f"{name}.mp4"
    if not path.is_file():
        raise HTTPException(404, "no such video")
    return FileResponse(path, media_type="video/mp4", filename=f"{_video_title(_animation_take(take_id))} ({name}).mp4",
                        content_disposition_type="attachment" if download else "inline",
                        headers={"Cache-Control": "no-cache"})


@app.delete("/api/takes/{take_id}/animation/{name}")
def delete_animation(take_id: str, name: str, shots: bool = False) -> dict:
    """Delete the video in use, or with `shots` only the shots it was made from."""
    _animation_take(take_id)
    if animation.busy(take_id):
        raise HTTPException(409, "this take's video is being made")
    if not animation.delete_film(take_id, name, shots_only=shots):
        raise HTTPException(404, "no such video")
    return {"renders": animation.renders(take_id), "films": animation.films(take_id)}


@app.delete("/api/takes/{take_id}/art")
def delete_take_art(take_id: str) -> dict:
    """Back to the default background, for good: no picture is made for the take again unless asked for."""
    _own_picture(take_id)
    if artwork.busy(take_id):
        raise HTTPException(409, "this take's picture is being made")
    artwork.to_default(take_id)
    return artwork.info(take_id)


@app.post("/api/takes/{take_id}/promote")
def promote_take(take_id: str) -> dict:
    """Take a take out of the take it is inside: it becomes a take of its own, in the same space."""
    take = one("SELECT id, parent_id, space_id FROM takes WHERE id = ?", (take_id,))
    if not take:
        raise HTTPException(404, "no such take")
    if not take["parent_id"]:
        raise HTTPException(400, "this take is not inside another")
    execute("UPDATE takes SET parent_id = NULL WHERE id = ?", (take_id,))
    log.info("Took take %s out of %s", take_id, take["parent_id"])
    return {"id": take_id, "parent_id": None, "was_inside": take["parent_id"]}


async def _delete_one(take: dict) -> None:
    take_id = take["id"]
    if take["status"] in ACTIVE:
        await jobs.cancel_take(take)
    sets = rows("SELECT * FROM stem_sets WHERE take_id = ?", (take_id,))
    for item in sets:
        jobs.cancel_stems(item)
    # Rows first: a file that fails to delete leaves clutter, never a row that
    # points at nothing.
    execute("DELETE FROM stem_sets WHERE take_id = ?", (take_id,))
    execute("DELETE FROM playlist_items WHERE take_id = ?", (take_id,))
    execute("DELETE FROM takes WHERE id = ?", (take_id,))
    log.info("Deleted take '%s' (%s)", take.get("title") or take_id, take_id)
    artwork.forget(take_id)
    folder = Path(take["audio_path"]).parent if take.get("audio_path") else take_folder(take_id, take["title"])
    folders = [(folder, config.TAKES_DIR)] + [(Path(item["folder"]), config.DATA_DIR) for item in sets if item["folder"]]
    await asyncio.to_thread(remove_folders, folders)


def _locked_score(abc: str, adv: dict) -> str:
    """The score with the take's tempo and key locks applied, so the Score the person reads is
    the one that is sung.  A key it cannot move leaves the score in the key it has."""
    locked = jobs.lock_tempo(abc or "", adv.get("target_bpm"))
    if adv.get("target_key"):
        locked = transpose.to_key(locked, adv["target_key"]) or locked
    return locked


def _vocal_moved(abc: str, steps: int | None, adv: dict) -> str:
    """The score with its sung melody moved `steps` semitones (`vocal_shift`), and a key lock moved with the key, so
    a later render does not move it back.  A score it cannot read is refused rather than rendered unmoved: the person
    asked for another voice's range."""
    if not steps or not (abc or "").strip():
        return abc
    moved = transpose.move_vocal(abc, steps)
    if moved is None:
        raise HTTPException(400, "this score has a key change or a mode, so its tune cannot be moved. "
                                 "Render it without moving the tune, or move it on the Score page.")
    if adv.get("target_key") and transpose.key_steps(steps):
        found = transpose.plan_key(moved)
        if found:
            adv["target_key"] = transpose.key_name(found[0], found[1], found[2] < 0)
    return moved


def _check_score(abc: str | None, kind: str | None = None) -> None:
    """Refuse to render a score that cannot be the song.  An empty score is allowed:
    the engine then writes its own."""
    if abc and abc.strip():
        issues = score.problems(abc, need_chords=False, instrumental=kind == "instrumental")
        if issues:
            raise HTTPException(400, f"This score cannot be rendered ({', '.join(issues)}). "
                                     "Write a new plan, or fix the score.")


def _checkpoint() -> str:
    """The one checkpoint the app uses.  Refused only once the engine has been read
    and does not have it; before that the job waits for the engine like any other."""
    if ENGINE.options_loaded and config.CHECKPOINT not in (ENGINE.options.get("checkpoints") or []):
        raise HTTPException(400, f"The engine does not have {config.CHECKPOINT}. Run scripts/fetch-models.sh.")
    return config.CHECKPOINT


def _interpretation(name: str | None) -> str:
    if name not in INTERPRETATIONS:
        raise HTTPException(400, f"unknown interpretation: {name}")
    return name


class VoicesIn(BaseModel):
    abc: str = Field(max_length=200_000)
    lyrics: str = Field("", max_length=50_000)


@app.post("/api/voices/fit")
def fit_voices(body: VoicesIn) -> dict:
    """A score with its vocal line set to the voices the lyrics cue, for the Score window: the
    score comes back to be looked at, and nothing is kept until it is saved or rendered."""
    try:
        fitted, summary = voices.fit(body.abc, body.lyrics)
    except Exception as exc:  # noqa: BLE001
        log.warning("Voice cues: a score could not be fitted (%s)", exc)
        raise HTTPException(400, "this score could not be read") from exc
    return {"abc": fitted, "changed": bool(summary and summary.get("changed")), "cues": summary is not None,
            "message": voices.describe(summary)}


def _recording_heard(source: dict) -> dict | None:
    """What was heard in a recording when its lyrics were (library.heard_words), with its beats: for a cover's words
    to go on the notes the recording sings them on (aligner.align_lyrics_to_abc's `heard`).  None for a recording
    whose words were not kept, or a MIDI file."""
    path = Path(source.get("stored_path") or "")
    if (source.get("filename") or "").lower().endswith((".mid", ".midi")) or not path.is_file():
        return None
    words = library.heard_words(path)
    if not words:
        return None
    try:
        found = clicktrack.detect_beats(path)
    except clicktrack.ClickTrackError as exc:
        log.warning("The beats of '%s' could not be found, so its words are fitted to the melody alone: %s",
                    source.get("title") or source.get("id"), exc)
        return None
    return {"words": words, "beats": found.get("beats") or [], "downbeats": found.get("downbeats") or []}


def _clean_karaoke(value: str | None) -> str | None:
    """Validate a karaoke guide mode and confirm the engine has the instrumental adapter."""
    mode = (value or "").strip()
    if not mode:
        return None
    if mode not in instrumental.KARAOKE_MODES:
        raise HTTPException(400, f"unknown karaoke mode: {mode!r}")
    if ENGINE.options_loaded and not ENGINE.options.get("instrumental"):
        raise HTTPException(
            400,
            f"The engine cannot make karaoke backing tracks: it needs {config.INSTRUMENTAL_LORA} "
            "in models/loras. Run scripts/fetch-models.sh.",
        )
    return mode


@app.post("/api/takes")
async def create_take(body: TakeIn) -> dict:
    source = one("SELECT * FROM sources WHERE id = ?", (body.source_id,))
    if not source:
        raise HTTPException(404, "no such source")
    karaoke_mode = _clean_karaoke(body.karaoke)
    abc_to_use = body.abc if body.abc is not None else (source["abc"] or "")
    if body.lyrics and abc_to_use and ("V: Vocal" in abc_to_use or "V:Vocal" in abc_to_use) \
            and not aligner.score_has_words_for(abc_to_use, body.lyrics):
        # A score that already sings these words keeps them where they are (as arranged in the piano roll): fitted
        # again, every word moved with any note added to the Vocal lane, from the first verse on.
        try:
            # A MIDI score's sections have no names of their own, and a hum's are the transcriber's guess at a tune
            # with no song around it: both take the lyrics' names.  A song's transcription, or a take's score, keeps
            # its own, which name the music even when the words are out of step with it.
            guessed = ((source.get("filename") or "").lower().endswith((".mid", ".midi"))
                       or source.get("origin") == "recording")
            heard = await asyncio.to_thread(_recording_heard, source)
            abc_to_use = await asyncio.to_thread(aligner.align_lyrics_to_abc, abc_to_use, body.lyrics, guessed, heard)
        except Exception as exc:
            log.warning("Could not auto-align lyrics to ABC for take: %s", exc)
    _check_score(abc_to_use)
    _writable_space(body.space_id)
    pending = None if karaoke_mode else _pending_harmony(body.vocal_harmony, abc_to_use)
    take_id = uuid.uuid4().hex[:12]
    seed = body.seed if body.seed is not None else int.from_bytes(os.urandom(4), "big")
    adv = _advanced_of(body)
    record = {
        "id": take_id,
        "source_id": body.source_id,
        "title": body.title or source["title"],
        "style": body.style.strip() or config.DEFAULT_STYLE,
        "lyrics": body.lyrics,
        "abc": _locked_score(abc_to_use, adv),
        "mode": "full" if karaoke_mode else (body.mode if body.mode in ("full", "melody") else "full"),
        "seed": seed,
        "checkpoint": _checkpoint(),
        "max_duration": body.max_duration or default_cap(),
        # A cap someone typed stays; one nobody did rises to fit the score, as a song's does.
        "cap_typed": 1 if (body.cap_typed if body.cap_typed is not None else body.max_duration is not None) else 0,
        "created_at": time.time(),
        "space_id": body.space_id,
        "parent_id": _parent_for(body.parent_id, body.space_id),
        "interpretation": _interpretation(body.interpretation),
        "realaudio": 1 if body.realaudio else 0,
        "normalise": 1 if body.normalise else 0,
        "identity_id": None if karaoke_mode else (body.identity_id or body.persona_id),
        "persona_id": None if karaoke_mode else (body.identity_id or body.persona_id),
        "voice_id": None if karaoke_mode else body.voice_id,
        "voice_mix": None if karaoke_mode else _voice_mix(body.voice_mix),
        "voice_lora": None if karaoke_mode else body.voice_lora,
        "voice_lora_strength": body.voice_lora_strength,
        "voice_lora_clip": body.voice_lora_clip,
        **_style_lora_of(body),
        **adv,
        "vocal_harmony": pending,
        "karaoke": karaoke_mode,
    }
    execute(
        """INSERT INTO takes(id, source_id, title, style, lyrics, abc, mode, seed, checkpoint, max_duration, cap_typed, status, created_at,
                             space_id, parent_id, interpretation, realaudio, normalise, identity_id, persona_id, voice_id, voice_mix, voice_lora, voice_lora_strength, voice_lora_clip,
                             style_lora, style_lora_model, style_lora_clip,
                             sampler_steps, avoid, target_key, target_bpm, max_abc_tokens,
                             chord_hold_limit, chord_outside_bonus, chord_sections, follow_structure, voice_cues, target_lufs, fade_out_seconds, cfg_scale, target_meter, sampling, vocal_harmony, karaoke)
           VALUES(:id, :source_id, :title, :style, :lyrics, :abc, :mode, :seed, :checkpoint, :max_duration, :cap_typed, 'queued', :created_at,
                  :space_id, :parent_id, :interpretation, :realaudio, :normalise, :identity_id, :persona_id, :voice_id, :voice_mix, :voice_lora, :voice_lora_strength, :voice_lora_clip,
                  :style_lora, :style_lora_model, :style_lora_clip,
                  :sampler_steps, :avoid, :target_key, :target_bpm, :max_abc_tokens,
                  :chord_hold_limit, :chord_outside_bonus, :chord_sections, :follow_structure, :voice_cues, :target_lufs, :fade_out_seconds, :cfg_scale, :target_meter, :sampling, :vocal_harmony, :karaoke)""",
        record,
    )
    if record["mode"] == "full" and not record["abc"]:
        log.info("render queued with an empty score; the engine will write its own chords")
    await queue_take("render", take_id)
    log.info("Queued cover render for '%s' (%s, mode=%s, seed=%d)", record["title"], take_id, record["mode"], record["seed"])
    return {**record, "status": "queued"}


def _scoreless(take: dict) -> bool:
    """A take sung with no score: there is no plan to need, check or render (jobs.NO_SCORE)."""
    return take.get("mode") == NO_SCORE


def _no_score_wanted(mode: str | None, take: dict | None = None) -> bool:
    """Whether a request asks for no score, and may have it: songs only.  A cover is its recording's score, and an
    instrumental needs a score to keep its voice out."""
    if mode != NO_SCORE:
        return False
    if take is not None and (take.get("kind") != "song" or take.get("source_id")):
        raise HTTPException(400, "only a song from a prompt can be sung with no score")
    return True


@app.post("/api/songs")
async def create_song(body: SongIn) -> dict:
    _gpu_free_for_rendering()
    """Plan a song from style and lyrics alone. The take lands in the planned state.  With no score asked for,
    there is no plan: the song is rendered at once."""
    if not body.lyrics.strip():
        raise HTTPException(400, "write some lyrics first. The planner needs words to shape the melody.")
    title = (body.title or "").strip() or guess_title(body.lyrics) or "Untitled song"
    if _no_score_wanted(body.mode):
        record = _new_take_record("song", title, body.lyrics, body)
        record.update(mode=NO_SCORE, auto_render=0)
        _insert_new_take(record)
        await queue_take("render", record["id"])
        log.info("Queued song with no score '%s' (%s)", title, record["id"])
        return {**record, "status": "queued"}
    if (body.abc or "").strip():
        return await _render_own_score("song", title, body.lyrics, body.abc, body)
    return await _plan_new_take("song", title, body.lyrics, body)


@app.post("/api/instrumentals")
async def create_instrumental(body: InstrumentalIn) -> dict:
    """Plan an instrumental from style and structure.  Its structure is kept where a
    song keeps its lyrics, so replan, render and Variations work unchanged."""
    if ENGINE.options_loaded and not ENGINE.options.get("instrumental"):
        raise HTTPException(400, f"The engine cannot make instrumentals: it needs {config.INSTRUMENTAL_LORA} "
                                 "in models/loras. Run scripts/fetch-models.sh.")
    try:
        structure = instrumental.normalise(body.structure)
    except ValueError as exc:
        raise HTTPException(400, f"That structure will not work: {exc}") from exc
    # "varied" was a setting once, and an old page may still send it. It is
    # taken as steady rather than refused, because that is what it renders as.
    if body.feel not in instrumental.FEELS and body.feel != "varied":
        raise HTTPException(400, f"unknown feel: {body.feel}")
    if body.source_id:
        return await _instrumental_from_recording(body)
    title = (body.title or "").strip() or "Untitled instrumental"
    if (body.abc or "").strip():
        abc = _unsung(body.abc)
        return await _render_own_score("instrumental", title, instrumental.structure_of(abc), abc, body)
    return await _plan_new_take("instrumental", title, structure, body)


def _score_from_section(abc: str, name: str) -> str:
    """The score from the first section called `name` (its `% name` line) to the end, its header kept: a Jam pass
    that starts at the chorus.  A score with no such section is returned as it is."""
    lines = abc.splitlines()
    marks = [i for i, line in enumerate(lines) if line.startswith("% ")]
    wanted = name.strip().lower()
    at = next((i for i in marks if lines[i][2:].strip().lower() == wanted), None)
    if not marks or at is None or at == marks[0]:
        return abc
    return "\n".join(lines[:marks[0]] + lines[at:]) + ("\n" if abc.endswith("\n") else "")


def _words_from_section(words: str, name: str) -> str:
    """The lyrics from their first [section] of that name, so a pass started at the chorus sings the chorus."""
    wanted = name.strip().lower()
    for match in re.finditer(r"^\s*\[([^\]]+)\]", words or "", re.M):
        tag = re.sub(r"\s*\d+$", "", match.group(1).strip().lower())
        if tag == wanted:
            return words[match.start():].lstrip("\n")
    return words


@app.get("/api/takes/{take_id}/sung-score")
def sung_score(take_id: str) -> dict:
    """The score a take was sung from, where the one it holds has been edited into another tune since; else null."""
    take = one("SELECT * FROM takes WHERE id = ?", (take_id,))
    if not take:
        raise HTTPException(404, "no such take")
    return {"abc": library.sung_score(take)}


def _as_heard(take_id: str | None) -> dict | None:
    """A take as a Jam rolls it: what is heard, so with the score it was sung from and not one edited since."""
    take = one("SELECT * FROM takes WHERE id = ?", (take_id,)) if take_id else None
    sung = library.sung_score(take) if take else None
    if sung:
        log.info("Jam: '%s' has had its score edited since it was sung; the roll goes by the one it was sung from", take["title"])
    return {**take, "abc": sung} if sung else take


def _octaves_for(voice: str | None, base: dict, seed: dict | None) -> int:
    """How many octaves a Jam pass's tune moves from where its base has it, to be sung where its singer sings it.  The
    Seed's singer sings the Seed's tune where the Seed does, whatever the passes between tried.  The base's own singer
    has it left alone, and another has it moved only from outside their range.  It is judged on the whole tune, as a
    pass may start at a chorus written higher than the rest."""
    under = voices.octaves_between(base["abc"], seed["abc"]) if seed else None
    if under is not None:
        return under
    if not voice or voices.named_in(base["style"]) == voice:
        return 0
    return voices.octaves_to_fit(base["abc"], voice)


@app.post("/api/jam/roll")
async def jam_roll(body: JamRollIn) -> dict:
    """Create and queue a new Jam pass — snippets live in the hidden JAM_SPACE so they never
    clutter library spaces or nest inside takes; Full Songs land directly in the user's space."""
    _gpu_free_for_rendering()
    home = None
    if body.snippet:
        execute("INSERT OR IGNORE INTO spaces(id, name, created_at) VALUES(?, 'Jam Scratch', 0)", (JAM_SPACE,))
        space_id = JAM_SPACE
        home = _jam_home(body.space_id)     # where takes made from the pass go (see _home_of)
    else:
        space_id = body.space_id
        _writable_space(space_id)
    _check_harmony(body.harmony)
    kind = "instrumental" if body.instrumental else "song"
    if kind == "instrumental" and ENGINE.options_loaded and not ENGINE.options.get("instrumental"):
        raise HTTPException(400, f"The engine cannot make instrumentals: it needs {config.INSTRUMENTAL_LORA} "
                                 "in models/loras. Run scripts/fetch-models.sh.")

    base_take = await asyncio.to_thread(_as_heard, body.base_take_id)
    seed_take = base_take if body.seed_take_id == body.base_take_id else await asyncio.to_thread(_as_heard, body.seed_take_id)
    locked_abc = ""
    if body.lock_score and base_take and (base_take.get("abc") or "").strip():
        locked_abc = base_take["abc"]
        if kind == "song" and not instrumental.sings(locked_abc):
            # An instrumental base score has no sung vocal melody to align words onto;
            # let the planner write a vocal score for these lyrics instead.
            locked_abc = ""
        else:
            if body.start_section:
                cut = _score_from_section(locked_abc, body.start_section)
                if cut != locked_abc:
                    locked_abc = cut
                    body.lyrics = _words_from_section(body.lyrics, body.start_section)
            if kind == "instrumental":
                locked_abc = _unsung(locked_abc)
            elif body.lyrics.strip() and ("V: Vocal" in locked_abc or "V:Vocal" in locked_abc) \
                    and not aligner.score_has_words_for(locked_abc, body.lyrics):
                try:
                    locked_abc = aligner.align_lyrics_to_abc(locked_abc, body.lyrics)
                except Exception as exc:
                    log.warning("Jam: could not align lyrics to locked score: %s", exc)
            _check_score(locked_abc, kind)

    if kind == "song" and not body.lyrics.strip():
        raise HTTPException(400, "Add lyrics first, or choose Instrumental.")

    if kind == "instrumental":
        if locked_abc:
            words = instrumental.structure_of(locked_abc)
        else:
            short = "[intro]\n[verse]" if body.snippet else ""
            raw_struct = body.structure.strip() or short
            try:
                words = instrumental.normalise(raw_struct)
            except ValueError as exc:
                # The structure is the Seed's, sent by Jam rather than typed: one the planner cannot follow
                # (a transcribed take's interlude, say) is planned freely instead of refusing the roll.
                log.warning("Jam: planning without the Seed's structure (%s)", exc)
                words = instrumental.normalise(short)
        title = (body.title or "").strip() or "Jam Pass"
    else:
        words = body.lyrics.strip()
        title = (body.title or "").strip() or guess_title(words) or "Jam Pass"

    adv = _advanced_of(body)
    final_abc = _locked_score(locked_abc, adv) if locked_abc else ""
    if final_abc and kind == "song" and not voices.has_cues(words):
        moved = _octaves_for(body.voice_gender, base_take, seed_take)
        if moved:
            final_abc = voices.move_octaves(final_abc, moved)
            log.info("Jam: moved the tune %+d octave(s) for its singer (%s) on '%s'", moved, body.voice_gender or "the Seed's", title)
    seed = body.seed if body.seed is not None else int.from_bytes(os.urandom(4), "big")
    record = {
        "id": uuid.uuid4().hex[:12],
        "kind": kind,
        "source_id": base_take.get("source_id") if (locked_abc and base_take) else None,
        "abc": final_abc,
        "title": title,
        "style": body.style.strip() or config.DEFAULT_STYLE,
        "lyrics": words,
        "brief": (body.brief or "").strip() or None,
        "mode": "full",
        "seed": seed,
        "checkpoint": _checkpoint(),
        "max_duration": body.max_duration,
        # A pass's length is Jam's to say; a Full Song's cap is Settings' and rises to fit a longer plan.
        "cap_typed": 1 if body.snippet else 0,
        "opening_seconds": None if body.snippet else _opening_of(base_take, final_abc),
        "created_at": time.time(),
        "auto_render": 0 if locked_abc else 1,
        "variety": body.variety if body.variety in PLAN_VARIETY else "normal",
        "harmony": body.harmony,
        "space_id": space_id,
        "parent_id": None,                  # a pass is never kept inside another take
        "trashed_from": home,
        "interpretation": _interpretation(body.interpretation),
        "feel": "steady",
        "realaudio": 1 if body.realaudio else 0,
        "normalise": 1 if body.normalise else 0,
        "identity_id": body.identity_id or body.persona_id,
        "persona_id": body.identity_id or body.persona_id,
        "voice_id": None if kind == "instrumental" else body.voice_id,
        "voice_mix": _voice_mix(body.voice_mix),
        "voice_lora": body.voice_lora,
        "voice_lora_strength": body.voice_lora_strength,
        "voice_lora_clip": body.voice_lora_clip,
        **_style_lora_of(body),
        **adv,
        "hook_abc": None,
        "hook_section": None,
    }
    _insert_new_take(record)
    stage = "render" if locked_abc else "plan"
    await queue_take(stage, record["id"])
    log.info("Queued Jam %s (%s, kind=%s, locked=%s, cap=%.0fs)", stage, record["id"], kind, bool(locked_abc), body.max_duration)
    return {**record, "status": "queued"}


def _opening_of(base: dict | None, abc: str) -> float | None:
    """The length of the Jam pass a Full Song is made from, so that it begins as the pass did: the engine writes another
    performance of the same score when it is given room for another length.  None for a take, which has no such start,
    and for a pass that played another part of the score."""
    if not base or base.get("space_id") != JAM_SPACE or (base.get("abc") or "") != abc:
        return None
    return float(base.get("max_duration") or 0) or None


def _unsung(abc: str) -> str:
    """A score with a sung melody, as an instrumental plays it: the tune on an instrument."""
    if not instrumental.sings(abc):
        return abc
    played = instrumental.tune_on_instrument(abc)
    sung = instrumental.sings(played)
    if sung:
        raise HTTPException(400, f"this score's sung melody could not be given to an instrument ({sung} notes are "
                                 "left in its Vocal voice), so the instrumental would sing.")
    return played


async def _instrumental_from_recording(body: InstrumentalIn) -> dict:
    """An instrumental played from a recording's score, rendered at once: the score is
    already there, so there is no plan to write.  Its structure is the score's own
    sections, so the render covers the whole score."""
    _gpu_free_for_rendering()
    source = one("SELECT * FROM sources WHERE id = ?", (body.source_id,))
    if not source:
        raise HTTPException(404, "no such recording")
    abc = body.abc if (body.abc or "").strip() else (source["abc"] or "")
    if not abc.strip():
        raise HTTPException(400, "transcribe this recording first. Its score is what the instrumental plays.")
    abc = _unsung(abc)
    _check_score(abc, "instrumental")
    title = (body.title or "").strip() or source["title"] or "Untitled instrumental"
    record = _new_take_record("instrumental", title, instrumental.structure_of(abc), body)
    record.update(source_id=source["id"], abc=abc, auto_render=0)
    _insert_new_take(record)
    await queue_take("render", record["id"])
    log.info("Queued instrumental of recording '%s' for '%s' (%s)", source["title"], title, record["id"])
    return {**record, "status": "queued"}


async def _plan_new_take(kind: str, title: str, words: str, body: SongIn | InstrumentalIn) -> dict:
    record = _new_take_record(kind, title, words, body)
    _insert_new_take(record)
    await queue_take("plan", record["id"])
    log.info("Queued %s plan for '%s' (%s, variety=%s, auto_render=%s)",
             kind, title, record["id"], record["variety"], bool(record["auto_render"]))
    return {**record, "status": "queued"}


async def _render_own_score(kind: str, title: str, words: str, abc: str, body: SongIn | InstrumentalIn) -> dict:
    """A new take of a score the person wrote: rendered at once, with no plan to wait for."""
    _gpu_free_for_rendering()
    _check_score(abc, kind)
    record = _new_take_record(kind, title, words, body)
    record.update(abc=_locked_score(abc, record), auto_render=0)
    if kind == "song":
        record["vocal_harmony"] = _pending_harmony(body.vocal_harmony, record["abc"])
    _insert_new_take(record)
    await queue_take("render", record["id"])
    log.info("Queued %s '%s' from a score of its own (%s, %d characters)", kind, title, record["id"], len(record["abc"]))
    return {**record, "status": "queued"}


def _new_take_record(kind: str, title: str, words: str, body: SongIn | InstrumentalIn) -> dict:
    """A song or an instrumental as it starts out: no score yet, and no recording."""
    _check_harmony(body.harmony)
    _writable_space(body.space_id)
    seed = body.seed if body.seed is not None else int.from_bytes(os.urandom(4), "big")
    return {
        "id": uuid.uuid4().hex[:12],
        "kind": kind,
        "source_id": None,
        "abc": "",
        "title": title,
        "style": body.style.strip() or config.DEFAULT_STYLE,
        "lyrics": words,
        "brief": (getattr(body, "brief", None) or "").strip() or None,
        "mode": "full",
        "seed": seed,
        "checkpoint": _checkpoint(),
        "max_duration": body.max_duration or default_cap(),
        "cap_typed": 1 if (body.cap_typed if body.cap_typed is not None else body.max_duration is not None) else 0,
        "created_at": time.time(),
        "auto_render": 1 if body.auto_render else 0,
        "variety": body.variety if body.variety in PLAN_VARIETY else "normal",
        "harmony": body.harmony,
        "space_id": body.space_id,
        "parent_id": _parent_for(getattr(body, "parent_id", None), body.space_id),
        "interpretation": _interpretation(body.interpretation),
        "feel": getattr(body, "feel", "steady"),
        "realaudio": 1 if getattr(body, "realaudio", True) else 0,
        "normalise": 1 if getattr(body, "normalise", False) else 0,
        "identity_id": getattr(body, "identity_id", None) or getattr(body, "persona_id", None),
        "persona_id": getattr(body, "identity_id", None) or getattr(body, "persona_id", None),
        "voice_id": getattr(body, "voice_id", None),
        "voice_mix": _voice_mix(getattr(body, "voice_mix", None)),
        "voice_lora": getattr(body, "voice_lora", None),
        "voice_lora_strength": getattr(body, "voice_lora_strength", 1.0),
        "voice_lora_clip": getattr(body, "voice_lora_clip", 0.0),
        **_style_lora_of(body),
        **_advanced_of(body),
        "hook_abc": None,
        "hook_section": None,
        "vocal_harmony": _pending_harmony(getattr(body, "vocal_harmony", None), None) if kind == "song" else None,
    }


def _harmony_limit() -> int:
    """How many harmony voices one section may have (Settings, harmony.max_voices)."""
    try:
        return min(len(vocalharmony.VOICES), max(1, int(setting_value("harmony.max_voices"))))
    except ValueError:
        return vocalharmony.DEFAULT_VOICES


def _pending_harmony(raw: dict | None, abc: str | None) -> str | None:
    """Harmony asked for with a take that has no audio yet, checked and stored, to be added as it is rendered."""
    try:
        pending = vocalharmony.clean_pending(raw, abc, _harmony_limit())
    except ValueError as exc:
        raise HTTPException(400, str(exc)) from None
    return json.dumps(pending) if pending else None


def _insert_new_take(record: dict) -> None:
    execute(
        """INSERT INTO takes(id, kind, source_id, title, style, lyrics, brief, abc, mode, seed, checkpoint,
                             max_duration, cap_typed, opening_seconds, status, created_at, auto_render, variety, harmony, space_id, parent_id, interpretation, feel, realaudio,
                             normalise, identity_id, persona_id, voice_id, voice_mix, voice_lora, voice_lora_strength, voice_lora_clip,
                             style_lora, style_lora_model, style_lora_clip,
                             sampler_steps, avoid, target_key, target_bpm, max_abc_tokens,
                             chord_hold_limit, chord_outside_bonus, chord_sections, follow_structure, voice_cues, target_lufs, fade_out_seconds, cfg_scale, target_meter, sampling,
                             hook_abc, hook_section, trashed_from, vocal_harmony)
           VALUES(:id, :kind, :source_id, :title, :style, :lyrics, :brief, :abc, :mode, :seed, :checkpoint,
                  :max_duration, :cap_typed, :opening_seconds, 'queued', :created_at, :auto_render, :variety, :harmony, :space_id, :parent_id, :interpretation, :feel, :realaudio,
                  :normalise, :identity_id, :persona_id, :voice_id, :voice_mix, :voice_lora, :voice_lora_strength, :voice_lora_clip,
                  :style_lora, :style_lora_model, :style_lora_clip,
                  :sampler_steps, :avoid, :target_key, :target_bpm, :max_abc_tokens,
                  :chord_hold_limit, :chord_outside_bonus, :chord_sections, :follow_structure, :voice_cues, :target_lufs, :fade_out_seconds, :cfg_scale, :target_meter, :sampling,
                  :hook_abc, :hook_section, :trashed_from, :vocal_harmony)""",
        {"hook_abc": None, "hook_section": None, "voice_id": None, "voice_mix": None, "trashed_from": None,
         "vocal_harmony": None, "opening_seconds": None, **record},
    )


# ------------------------------------------------------------------------ spaces
def _space(space_id: str) -> dict:
    space = one("SELECT * FROM spaces WHERE id = ?", (space_id,))
    if not space:
        raise HTTPException(404, "that space no longer exists. Choose another.")
    return space


def _writable_space(space_id: str) -> dict:
    space = _space(space_id)
    if space["id"] == TRASH_SPACE:
        raise HTTPException(400, "new takes cannot be created in Trash")
    if space["id"] == JAM_SPACE:
        raise HTTPException(400, "new takes cannot be created in Jam's scratch space")
    return space


def _space_name(name: str, keep: str | None = None) -> str:
    """A trimmed name no other space already has, ignoring case."""
    name = " ".join(name.split())
    if not name:
        raise HTTPException(400, "give the space a name")
    clash = one("SELECT id FROM spaces WHERE lower(name) = lower(?) AND id IS NOT ? AND id != ?", (name, keep, JAM_SPACE))
    if clash:
        raise HTTPException(409, f"there is already a space called {name}")
    return name


@app.post("/mcp")
async def mcp_endpoint(request: Request) -> Response:
    """Yeufonic as an MCP server (app/mcp.py), over the app's own routes."""
    if get_setting("mcp.enabled", "off") != "on":
        return JSONResponse({"jsonrpc": "2.0", "id": None, "error": {
            "code": -32000, "message": "The MCP server is off. Turn it on in Settings, under MCP server."}}, status_code=503)
    try:
        message = await request.json()
    except ValueError:
        return JSONResponse(mcp.error_reply(None, -32700, "not JSON"), status_code=400)

    async def api(method: str, path: str, json: dict | None = None, params: dict | None = None):
        # In-process, with this app's own host name, so every route's checks apply as they do for the page.
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://localhost") as client:
            reply = await client.request(method, path, json=json, params=params)
        if reply.status_code >= 400:
            try:
                detail = reply.json().get("detail", reply.text)
            except ValueError:
                detail = reply.text
            raise mcp.ApiRefused(detail if isinstance(detail, str) else str(detail))
        return reply.json() if reply.content else {}

    base = str(request.base_url).rstrip("/")          # how this client reached the app, for links it can open
    batch = message if isinstance(message, list) else [message]
    replies = [r for r in [await mcp.handle(item, api, config.VERSION, base) for item in batch] if r is not None]
    if not replies:
        return Response(status_code=202)
    return JSONResponse(replies if isinstance(message, list) else replies[0])


@app.get("/mcp")
def mcp_stream() -> Response:
    """No server-initiated stream: a client that asks for one is told so, as the protocol allows."""
    return Response(status_code=405, headers={"Allow": "POST"})


@app.get("/api/spaces")
def list_spaces() -> list[dict]:
    """Default first, then custom spaces by name, then Trash last, each with how many takes it holds."""
    return rows(
        """SELECT s.id, s.name, s.created_at, COUNT(t.id) AS takes, MAX(t.created_at) AS last_take_at
           FROM spaces s LEFT JOIN takes t ON t.space_id = s.id AND t.parent_id IS NULL
           WHERE s.id != ?
           GROUP BY s.id
           ORDER BY CASE WHEN s.id = ? THEN 0 WHEN s.id = ? THEN 2 ELSE 1 END, lower(s.name)""",
        (JAM_SPACE, DEFAULT_SPACE, TRASH_SPACE),
    )


@app.post("/api/spaces")
def create_space(body: SpaceIn) -> dict:
    space = {"id": uuid.uuid4().hex[:12], "name": _space_name(body.name), "created_at": time.time()}
    execute("INSERT INTO spaces(id, name, created_at) VALUES(:id, :name, :created_at)", space)
    return {**space, "takes": 0, "last_take_at": None}


@app.put("/api/spaces/{space_id}")
def rename_space(space_id: str, body: SpaceIn) -> dict:
    if space_id == TRASH_SPACE:
        raise HTTPException(400, "the Trash space cannot be renamed")
    if space_id == JAM_SPACE:
        raise HTTPException(400, "Jam's scratch space cannot be renamed")
    _space(space_id)
    name = _space_name(body.name, keep=space_id)
    execute("UPDATE spaces SET name = ? WHERE id = ?", (name, space_id))
    return {"id": space_id, "name": name}


@app.delete("/api/spaces/{space_id}")
async def delete_space(space_id: str) -> dict:
    """Deleting a space moves its takes to Trash so nothing is lost immediately."""
    if space_id == DEFAULT_SPACE:
        raise HTTPException(400, "the Default space cannot be deleted")
    if space_id == TRASH_SPACE:
        raise HTTPException(400, "the Trash space cannot be deleted")
    if space_id == JAM_SPACE:
        raise HTTPException(400, "Jam's scratch space cannot be deleted")
    _space(space_id)
    for active in rows("SELECT * FROM takes WHERE space_id = ?", (space_id,)):
        await _cancel_take_work(active)
    moved = execute("UPDATE takes SET space_id = ?, trashed_from = NULL WHERE space_id = ?", (TRASH_SPACE, space_id))
    execute("DELETE FROM spaces WHERE id = ?", (space_id,))
    return {"deleted": True, "moved": moved}


@app.post("/api/spaces/trash/empty")
async def empty_trash() -> dict:
    """Permanently delete every take currently in Trash, along with its files and stems."""
    trashed = rows("SELECT * FROM takes WHERE space_id = ? ORDER BY parent_id IS NULL, created_at ASC", (TRASH_SPACE,))
    for take in trashed:
        await _delete_one(take)
    return {"deleted": len(trashed)}


# ------------------------------------------------------------------ saved styles
# A style someone wrote and wants again: a name and the text of the Style box, kept beside the
# canned ones in the style menu.  The text is kept as given, without a LoRA's trigger word, which
# the page takes out before saving and puts back for whichever LoRA is chosen when it is used.
@app.get("/api/styles")
def list_styles() -> list[dict]:
    return rows("SELECT id, name, prompt, created_at FROM saved_styles ORDER BY lower(name)")


@app.post("/api/styles")
def save_style(body: StyleIn) -> dict:
    """Keep a style under a name.  A name already there, ignoring case, is written over: saving
    again under the same name is how a kept style is changed."""
    name, prompt = " ".join(body.name.split()), " ".join(body.prompt.split())
    if not name or not prompt:
        raise HTTPException(400, "a saved style needs a name and some text")
    kept = one("SELECT id FROM saved_styles WHERE lower(name) = lower(?)", (name,))
    if kept:
        execute("UPDATE saved_styles SET name = ?, prompt = ? WHERE id = ?", (name, prompt, kept["id"]))
        return {"id": kept["id"], "name": name, "prompt": prompt, "replaced": True}
    style = {"id": uuid.uuid4().hex[:12], "name": name, "prompt": prompt, "created_at": time.time()}
    execute("INSERT INTO saved_styles(id, name, prompt, created_at) VALUES(:id, :name, :prompt, :created_at)", style)
    return {**style, "replaced": False}


@app.delete("/api/styles/{style_id}")
def delete_style(style_id: str) -> dict:
    if not execute("DELETE FROM saved_styles WHERE id = ?", (style_id,)):
        raise HTTPException(404, "no such saved style")
    return {"deleted": True}


# ------------------------------------------------------------------- playlists
class PlaylistIn(BaseModel):
    name: str = Field(..., min_length=1, max_length=120)
    description: str = Field(default="", max_length=500)


class PlaylistUpdateIn(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=120)
    description: str | None = Field(default=None, max_length=500)


class PlaylistItemIn(BaseModel):
    take_id: str = Field(..., min_length=1, max_length=64)


# The Videos playlist has no row and no items of its own: it is whichever takes have a music video at the time.
VIDEOS_PLAYLIST = "videos"


def _videos_playlist(items: list[dict]) -> dict:
    newest = sorted(items, key=lambda take: take["added_at"], reverse=True)
    return {"id": VIDEOS_PLAYLIST, "name": "Videos", "description": "", "created_at": 0, "updated_at": 0, "is_system": True,
            "count": len(items), "total_duration": sum(take["video_seconds"] or 0 for take in items),
            "cover_art": next((art for take in newest if (art := artwork.url_for(take["id"], take.get("parent_id")))), None)}


def _video_takes(q: str = "", columns: str = "id, parent_id, title, duration") -> list[dict]:
    """The takes that have a music video, each with the one to play."""
    videos = animation.takes_with_videos()
    if not videos:
        return []
    where, args = _playlist_search(q)
    found = rows(f"SELECT {columns} FROM takes t WHERE " + " AND ".join(
        [f"t.id IN ({','.join('?' * len(videos))})", "t.space_id != ?", *where]), (*videos, TRASH_SPACE, *args))
    for take in found:
        video = videos[take["id"]]
        take["added_at"] = video["made"]
        take["video_url"] = video["url"]
        take["video_start"] = video["start"]        # where in the song it begins
        take["video_seconds"] = video["seconds"] or take["duration"]
    return found


def _playlist_search(q: str) -> tuple[list[str], list[str]]:
    where, args = [], []
    for word in q.split():
        like = "%" + word.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_") + "%"
        where.append("(" + " OR ".join(f"t.{col} LIKE ? ESCAPE '\\'" for col in SEARCHED) + ")")
        args.extend([like] * len(SEARCHED))
    return where, args


def _not_videos(playlist_id: str) -> None:
    if playlist_id == VIDEOS_PLAYLIST:
        raise HTTPException(400, "the Videos playlist lists the takes that have a music video, and cannot be changed by hand")


def _playlist_cover(playlist_id: str) -> str | None:
    """Cover art for a playlist: the artwork of the newest take in the playlist that has artwork."""
    item_rows = rows(
        """SELECT t.id, t.parent_id
           FROM playlist_items pi
           JOIN takes t ON pi.take_id = t.id
           WHERE pi.playlist_id = ? AND t.space_id != ?
           ORDER BY pi.added_at DESC, pi.rowid DESC LIMIT 50""",
        (playlist_id, TRASH_SPACE),
    )
    for r in item_rows:
        art = artwork.url_for(r["id"], r.get("parent_id"))
        if art:
            return art
    return None


@app.get("/api/playlists")
def list_playlists() -> list[dict]:
    """All playlists. The system playlists first (Liked, then Videos), then custom playlists in chronological order."""
    all_playlists = rows(
        """SELECT p.id, p.name, p.description, p.created_at, p.updated_at, p.is_system,
                  COUNT(t.id) AS count,
                  COALESCE(SUM(t.duration), 0) AS total_duration
           FROM playlists p
           LEFT JOIN playlist_items pi ON p.id = pi.playlist_id
           LEFT JOIN takes t ON pi.take_id = t.id AND t.space_id != ?
           GROUP BY p.id
           ORDER BY p.is_system DESC, p.created_at ASC""",
        (TRASH_SPACE,),
    )
    for p in all_playlists:
        p["is_system"] = bool(p["is_system"])
        p["cover_art"] = _playlist_cover(p["id"])
    videos = _video_takes()
    if videos or jobs.can_ltx():        # not where no video can be made and there are none
        all_playlists.insert(sum(p["is_system"] for p in all_playlists), _videos_playlist(videos))
    return all_playlists


@app.post("/api/playlists")
def create_playlist(body: PlaylistIn) -> dict:
    name = " ".join(body.name.split())
    if not name:
        raise HTTPException(400, "playlist name cannot be blank")
    now = time.time()
    pid = "pl_" + uuid.uuid4().hex[:12]
    execute(
        "INSERT INTO playlists (id, name, description, created_at, updated_at, is_system) VALUES (?, ?, ?, ?, ?, 0)",
        (pid, name, body.description.strip(), now, now),
    )
    return {
        "id": pid,
        "name": name,
        "description": body.description.strip(),
        "created_at": now,
        "updated_at": now,
        "is_system": False,
        "count": 0,
        "total_duration": 0.0,
        "cover_art": None,
    }


def _dress_playlist_items(items: list[dict]) -> list[dict]:
    """What the page shows of each take in a playlist."""
    _attach_family(items)
    for take in items:
        take["has_audio"] = bool(take["audio_path"] and os.path.exists(take["audio_path"]))
        take["harmony_yue2"] = _harmony_yue2(take)
        est = score.estimate(take.get("abc") or "") if take.get("abc") and take.get("kind") != "recording" else None
        take["ran_to_cap"] = ran_to_cap(take, planned=est)
        take["context_room"] = None if take.get("kind") == "recording" else jobs.context_room(take, planned=est)
        take["stopped_early"] = take.get("kind") != "recording" and not take["context_room"] and score.stopped_early(
            take.get("duration"), take.get("abc"), take.get("max_duration"), planned=est)
        take["art"] = artwork.url_for(take["id"], take.get("parent_id"))
    _attach_stem_sets(items)
    return items


@app.get("/api/playlists/{playlist_id}")
def get_playlist(
    playlist_id: str,
    sort: Literal["added_desc", "added_asc", "title_asc", "title_desc", "duration_desc", "duration_asc"] = "added_desc",
    q: str = Query("", max_length=200),
) -> dict:
    if playlist_id == VIDEOS_PLAYLIST:
        items = _video_takes(q, "t.*")
        by, way = sort.rsplit("_", 1)
        items.sort(key=lambda take: take["added_at"], reverse=True)
        items.sort(key={"added": lambda take: take["added_at"], "title": lambda take: (take["title"] or "").lower(),
                        "duration": lambda take: take["video_seconds"] or 0}[by], reverse=way == "desc")
        return {**_videos_playlist(_video_takes() if q.strip() else items), "items": _dress_playlist_items(items)}

    pl = one("SELECT id, name, description, created_at, updated_at, is_system FROM playlists WHERE id = ?", (playlist_id,))
    if not pl:
        raise HTTPException(404, "no such playlist")
    pl["is_system"] = bool(pl["is_system"])

    searched, search_args = _playlist_search(q)
    where = ["pi.playlist_id = ?", "t.space_id != ?", *searched]
    args: list[object] = [playlist_id, TRASH_SPACE, *search_args]

    order_by = {
        "added_desc": "pi.added_at DESC, pi.rowid DESC",
        "added_asc": "pi.added_at ASC, pi.rowid ASC",
        "title_asc": "t.title COLLATE NOCASE ASC, pi.added_at DESC",
        "title_desc": "t.title COLLATE NOCASE DESC, pi.added_at DESC",
        "duration_desc": "COALESCE(t.duration, 0) DESC, t.title COLLATE NOCASE ASC",
        "duration_asc": "COALESCE(t.duration, 0) ASC, t.title COLLATE NOCASE ASC",
    }.get(sort, "pi.added_at DESC, pi.rowid DESC")

    where_clause = "WHERE " + " AND ".join(where)
    sql = f"""SELECT t.*, pi.added_at AS item_added_at, pi.position AS item_position
              FROM playlist_items pi
              JOIN takes t ON pi.take_id = t.id
              {where_clause}
              ORDER BY {order_by}"""
    items = rows(sql, tuple(args))
    for take in items:
        take["added_at"] = take.get("item_added_at")
    _dress_playlist_items(items)

    total_count = one(
        """SELECT COUNT(*) AS n
           FROM playlist_items pi
           JOIN takes t ON pi.take_id = t.id
           WHERE pi.playlist_id = ? AND t.space_id != ?""",
        (playlist_id, TRASH_SPACE),
    )["n"]
    total_duration = one(
        """SELECT COALESCE(SUM(t.duration), 0) AS d
           FROM playlist_items pi
           JOIN takes t ON pi.take_id = t.id
           WHERE pi.playlist_id = ? AND t.space_id != ?""",
        (playlist_id, TRASH_SPACE),
    )["d"]

    cover_art = _playlist_cover(playlist_id)
    return {
        **pl,
        "count": total_count,
        "total_duration": total_duration,
        "cover_art": cover_art,
        "items": items,
    }


@app.patch("/api/playlists/{playlist_id}")
def update_playlist(playlist_id: str, body: PlaylistUpdateIn) -> dict:
    _not_videos(playlist_id)
    pl = one("SELECT id, name, description, created_at, updated_at, is_system FROM playlists WHERE id = ?", (playlist_id,))
    if not pl:
        raise HTTPException(404, "no such playlist")
    now = time.time()
    name = pl["name"]
    desc = pl["description"]
    if body.name is not None:
        clean_name = " ".join(body.name.split())
        if not clean_name:
            raise HTTPException(400, "playlist name cannot be blank")
        if pl["is_system"] and clean_name != pl["name"]:
            raise HTTPException(400, "the system playlist cannot be renamed")
        name = clean_name
    if body.description is not None:
        desc = body.description.strip()
    execute("UPDATE playlists SET name = ?, description = ?, updated_at = ? WHERE id = ?", (name, desc, now, playlist_id))
    return {"id": playlist_id, "name": name, "description": desc, "updated_at": now, "is_system": bool(pl["is_system"])}


@app.delete("/api/playlists/{playlist_id}")
def delete_playlist(playlist_id: str) -> dict:
    _not_videos(playlist_id)
    pl = one("SELECT id, is_system FROM playlists WHERE id = ?", (playlist_id,))
    if not pl:
        raise HTTPException(404, "no such playlist")
    if pl["is_system"]:
        raise HTTPException(400, "the system playlist cannot be deleted")
    execute("DELETE FROM playlist_items WHERE playlist_id = ?", (playlist_id,))
    execute("DELETE FROM playlists WHERE id = ?", (playlist_id,))
    return {"deleted": True, "id": playlist_id}


@app.post("/api/playlists/{playlist_id}/items")
def add_playlist_item(playlist_id: str, body: PlaylistItemIn) -> dict:
    _not_videos(playlist_id)
    pl = one("SELECT id FROM playlists WHERE id = ?", (playlist_id,))
    if not pl:
        raise HTTPException(404, "no such playlist")
    take = one("SELECT id, favourite FROM takes WHERE id = ?", (body.take_id,))
    if not take:
        raise HTTPException(404, "no such take")
    now = time.time()
    execute(
        """INSERT OR IGNORE INTO playlist_items (playlist_id, take_id, position, added_at)
           VALUES (?, ?, (SELECT COALESCE(MAX(position), 0) + 1 FROM playlist_items WHERE playlist_id = ?), ?)""",
        (playlist_id, body.take_id, playlist_id, now),
    )
    if playlist_id == "liked":
        execute("UPDATE takes SET favourite = 1 WHERE id = ?", (body.take_id,))
    execute("UPDATE playlists SET updated_at = ? WHERE id = ?", (now, playlist_id))
    return {"status": "ok", "playlist_id": playlist_id, "take_id": body.take_id}


@app.delete("/api/playlists/{playlist_id}/items/{take_id}")
def remove_playlist_item(playlist_id: str, take_id: str) -> dict:
    _not_videos(playlist_id)
    pl = one("SELECT id FROM playlists WHERE id = ?", (playlist_id,))
    if not pl:
        raise HTTPException(404, "no such playlist")
    execute("DELETE FROM playlist_items WHERE playlist_id = ? AND take_id = ?", (playlist_id, take_id))
    if playlist_id == "liked":
        execute("UPDATE takes SET favourite = 0 WHERE id = ?", (take_id,))
    now = time.time()
    execute("UPDATE playlists SET updated_at = ? WHERE id = ?", (now, playlist_id))
    return {"status": "ok", "playlist_id": playlist_id, "take_id": take_id}


@app.get("/api/takes/{take_id}/playlists")
def get_take_playlists(take_id: str) -> dict:
    take = one("SELECT id FROM takes WHERE id = ?", (take_id,))
    if not take:
        raise HTTPException(404, "no such take")
    pids = [r["playlist_id"] for r in rows("SELECT playlist_id FROM playlist_items WHERE take_id = ?", (take_id,))]
    return {"take_id": take_id, "playlists": pids}


@app.post("/api/takes/{take_id}/move")
async def move_take(take_id: str, body: MoveIn) -> dict:
    space = _space(body.space_id)
    take = one("SELECT * FROM takes WHERE id = ?", (take_id,))
    if not take:
        raise HTTPException(404, "no such take")
    if take["parent_id"]:
        raise HTTPException(400, "this take is inside another and goes where that one goes. Take it out first to move it by itself.")
    if space["id"] == JAM_SPACE and take["space_id"] != JAM_SPACE:
        raise HTTPException(400, "a take cannot be moved into Jam's scratch space")
    if space["id"] == TRASH_SPACE:
        for child in rows("SELECT * FROM takes WHERE parent_id = ?", (take_id,)):
            await _cancel_take_work(child)
        await _cancel_take_work(take)
        # A Jam scratch pass keeps its Jam's space in trashed_from, and Restore takes it there.
        origin = take["space_id"] if take["space_id"] not in (TRASH_SPACE, JAM_SPACE) else take.get("trashed_from")
        execute("UPDATE takes SET space_id = ?, trashed_from = ? WHERE id = ? OR parent_id = ?",
                (TRASH_SPACE, origin, take_id, take_id))
    else:
        execute("UPDATE takes SET space_id = ?, trashed_from = NULL WHERE id = ? OR parent_id = ?",
                (space["id"], take_id, take_id))
        if take["space_id"] == JAM_SPACE and take["status"] == "done":
            jobs.art_for_new_take(take_id)      # a pass kept from Jam gets the picture it went without
    return {"space_id": space["id"], "name": space["name"]}


def _needs_comfyui(feature: str) -> str | None:
    """What to say when a feature is not on this install's engine because it is yue2.cpp,
    or None on a ComfyUI engine (whose own message says what to rebuild or fetch)."""
    if ENGINE.kind == "comfyui":
        return None
    return f"{feature} needs the ComfyUI engine: this install renders with {ENGINE.name}."


def _check_harmony(step: int | None) -> None:
    if step and ENGINE.options_loaded and not ENGINE.options.get("harmony"):
        raise HTTPException(400, "The engine has no harmony control, so Harmony must stay at Familiar. "
                                 "Rebuild the engine: docker compose up -d --build "
                                 + ("engine-cpp" if ENGINE.kind != "comfyui" else "engine"))


def _idle_take(take_id: str) -> dict:
    take = one("SELECT * FROM takes WHERE id = ?", (take_id,))
    if not take:
        raise HTTPException(404, "no such take")
    if take["status"] in ACTIVE:
        raise HTTPException(409, "this take is already queued or running. Cancel it first.")
    return take


def _out_of_jam(take: dict) -> dict:
    """A take to plan or render again in place, or, for a Jam scratch pass opened in the editor, a new take
    made from it in its Jam's space: what the editor makes is a take, and the pass stays in Roll History as
    it was.  The copy's length cap is Settings', not the pass's few seconds, and rises to fit its score."""
    if take.get("space_id") != JAM_SPACE:
        return take
    record = _copy_of(take)
    record.update(id=uuid.uuid4().hex[:12], title=take["title"], status="planned",
                  created_at=time.time(), checkpoint=config.CHECKPOINT, parent_id=None,
                  max_duration=max(10.0, min(900.0, float(setting_value("takes.cap")))), cap_typed=0,
                  opening_seconds=float(take.get("max_duration") or 0) or None)
    columns = list(record)
    execute(f"INSERT INTO takes({', '.join(columns)}) VALUES({', '.join(':' + c for c in columns)})", record)
    log.info("Jam pass '%s' (%s) made again in the editor: a new take %s in its Jam's space", take.get("title"), take["id"], record["id"])
    return one("SELECT * FROM takes WHERE id = ?", (record["id"],))


def _beside_if_heard(take: dict) -> dict:
    """A take to write a new plan for: one with audio keeps its score and audio, and the new plan goes into a new
    take beside it (a plan that fails then fails there, not on the take that was fine); one without is planned again
    in place."""
    if not take.get("audio_path"):
        return take
    record = _copy_of(take)
    record.update(id=uuid.uuid4().hex[:12], title=f"{_base_title(take['title'])} \u00b7 new plan", status="planned",
                  created_at=time.time(), checkpoint=config.CHECKPOINT)
    columns = list(record)
    execute(f"INSERT INTO takes({', '.join(columns)}) VALUES({', '.join(':' + c for c in columns)})", record)
    log.info("New plan for '%s' (%s): written into a new take %s beside it", take.get("title"), take["id"], record["id"])
    return one("SELECT * FROM takes WHERE id = ?", (record["id"],))


def _render_settings(take: dict, body: RenderIn | None) -> dict:
    """The style, length cap, mode, style LoRA and recorded voice a render asks for, each falling
    back to the take's own when the request leaves it out."""
    got = {
        "voice_id": take.get("voice_id"),
        "voice_mix": take.get("voice_mix"),
        "style": take["style"],
        "max_duration": take["max_duration"],
        "cap_typed": take.get("cap_typed"),
        "mode": take["mode"],
        "style_lora": take.get("style_lora"),
        "style_lora_model": take.get("style_lora_model", 1.0),
        "style_lora_clip": take.get("style_lora_clip", 1.0),
    }
    if body is None:
        return got
    if body.style is not None:
        got["style"] = body.style.strip() or config.DEFAULT_STYLE
    if body.max_duration is not None:
        got["max_duration"] = body.max_duration
    if body.cap_typed is not None:
        got["cap_typed"] = 1 if body.cap_typed else 0
    if body.mode is not None:
        got["mode"] = body.mode if body.mode in ("full", "melody") or _no_score_wanted(body.mode, take) else "full"
    if body.style_lora is not None:
        got.update(_style_lora_of(body))
    if body.voice_id is not None:
        got["voice_id"] = body.voice_id or None
    if body.voice_mix is not None:
        got["voice_mix"] = _voice_mix(body.voice_mix)
    return got


def _voice_mix(wanted: dict | None) -> str | None:
    """A take's own settings for its recorded voice, each kept in the voice's steps; JSON, or None for the voice's."""
    if not wanted:
        return None
    clamps = {"octave": persona.clamp_octave, "level_db": persona.clamp_level, "backing_db": persona.clamp_backing,
              "likeness": persona.clamp_likeness, "room": persona.clamp_room, "brightness": persona.clamp_brightness,
              "protect": persona.clamp_protect, "dynamics": persona.clamp_dynamics,
              "formant": persona.clamp_formant, "wet": persona.clamp_wet,
              "tail_gate": persona.clamp_tail_gate, "rmvpe_thred": persona.clamp_rmvpe_thred,
              "f0_floor": persona.clamp_f0_floor, "f0_method": persona.clamp_f0_method}
    kept = {key: clamp(wanted[key]) for key, clamp in clamps.items() if wanted.get(key) is not None}
    return json.dumps(kept) if kept else None


def _refuse_original(take: dict) -> None:
    """Original recordings brought into the library are not AI-rendered in place."""
    if take.get("kind") == "recording":
        raise HTTPException(400, "Original recordings cannot be rendered or replanned in place. Make a cover from the recording instead.")


@app.post("/api/takes/{take_id}/render")
async def render_take(take_id: str, body: RenderIn | None = None) -> dict:
    """Render a take that already has a score, optionally in another interpretation."""
    take = _idle_take(take_id)
    _refuse_original(take)
    if take.get("vocal_harmony_from") and not (take.get("audio_path") and Path(take["audio_path"]).exists()):
        return await _harmony_again(take)
    _gpu_free_for_rendering()
    edited = body.abc if body is not None and body.abc is not None and take.get("space_id") == JAM_SPACE else None
    if edited is not None:
        take = {**take, "abc": edited}
    scoreless = _render_settings(take, body)["mode"] == NO_SCORE
    if not scoreless and not (take["abc"] or "").strip():
        raise HTTPException(400, "this take has no score yet. Write a plan first.")
    if not scoreless:
        _check_score(take["abc"], take["kind"])
        _vocal_moved(take["abc"], body.vocal_shift if body is not None else None, {})   # refused before anything changes
    if body is not None and body.vocal_harmony is not None:
        _pending_harmony(body.vocal_harmony, take["abc"])      # likewise
    take = _out_of_jam(take)
    take_id = take["id"]
    if edited is not None:
        execute("UPDATE takes SET abc = ? WHERE id = ?", (edited, take_id))
        take = {**take, "abc": edited}
    if take["kind"] == "instrumental" and take.get("source_id"):
        # An edit to the score may have given it a sung melody, or changed its sections.
        abc = _unsung(take["abc"])
        execute("UPDATE takes SET abc = ?, lyrics = ? WHERE id = ?", (abc, instrumental.structure_of(abc), take_id))
    elif take["kind"] == "instrumental":
        # A planned instrumental whose sections were rearranged in the editor: the tags follow the score.
        following = instrumental.structure_following(take["lyrics"], take["abc"])
        if following:
            execute("UPDATE takes SET lyrics = ? WHERE id = ?", (following, take_id))
    _checkpoint()
    interpretation = take["interpretation"] if body is None or body.interpretation is None else _interpretation(body.interpretation)
    realaudio = take["realaudio"] if body is None or body.realaudio is None else (1 if body.realaudio else 0)
    normalise = take.get("normalise", 0) if body is None or body.normalise is None else (1 if body.normalise else 0)
    identity_val = None
    if body is not None:
        identity_val = body.identity_id or body.persona_id
    if identity_val is None:
        identity_val = take.get("identity_id") or take.get("persona_id")
    voice_lora = take.get("voice_lora") if body is None or body.voice_lora is None else (body.voice_lora or None)
    voice_lora_strength = take.get("voice_lora_strength", 1.0) if body is None or body.voice_lora_strength is None else body.voice_lora_strength
    sl = _render_settings(take, body)
    adv = _advanced_of(body, fallback=take)
    # The locks are on the score itself, so the Score the person reads is the one that is sung.
    stored = one("SELECT abc FROM takes WHERE id = ?", (take_id,))["abc"] or ""
    locked = _vocal_moved(_locked_score(stored, adv), body.vocal_shift if body is not None else None, adv)
    if locked != stored:
        execute("UPDATE takes SET abc = ? WHERE id = ?", (locked, take_id))
    karaoke_mode = (
        _clean_karaoke(body.karaoke)
        if body is not None and "karaoke" in body.model_fields_set
        else (_clean_karaoke(take.get("karaoke")) if take.get("karaoke") in instrumental.KARAOKE_MODES else None)
    )
    if body is not None and body.seed is not None:
        seed = body.seed
    elif body is not None and body.reseed:
        seed = int.from_bytes(os.urandom(4), "big")
    else:
        seed = take["seed"]
    execute("UPDATE takes SET status = 'queued', error = NULL, stage = NULL, checkpoint = ?, interpretation = ?, realaudio = ?, normalise = ?, identity_id = ?, persona_id = ?, voice_id = ?, voice_mix = ?, voice_lora = ?, voice_lora_strength = ?, style_lora = ?, style_lora_model = ?, style_lora_clip = ?, style = ?, max_duration = ?, mode = ?, seed = ?, sound_seed = ?, vocal_check = NULL, loudness = NULL, sampler_steps = ?, avoid = ?, target_key = ?, target_bpm = ?, max_abc_tokens = ?, chord_hold_limit = ?, chord_outside_bonus = ?, chord_sections = ?, follow_structure = ?, voice_cues = ?, target_lufs = ?, fade_out_seconds = ?, cfg_scale = ?, target_meter = ?, sampling = ?, karaoke = ?, cap_typed = ? WHERE id = ?",
            (config.CHECKPOINT, interpretation, realaudio, normalise,
             None if karaoke_mode else identity_val, None if karaoke_mode else identity_val,
             None if karaoke_mode else sl["voice_id"], None if karaoke_mode else sl["voice_mix"],
             None if karaoke_mode else voice_lora, voice_lora_strength,
             sl["style_lora"], sl["style_lora_model"], sl["style_lora_clip"],
             sl["style"], sl["max_duration"], "full" if karaoke_mode else sl["mode"], seed,
             take.get("sound_seed") if seed == take["seed"] else None,
             adv["sampler_steps"], adv["avoid"], adv["target_key"], adv["target_bpm"], adv["max_abc_tokens"],
             adv["chord_hold_limit"], adv["chord_outside_bonus"], adv["chord_sections"], adv["follow_structure"], adv["voice_cues"], adv["target_lufs"], adv["fade_out_seconds"], adv["cfg_scale"], adv["target_meter"], adv["sampling"], karaoke_mode, sl["cap_typed"], take_id))
    if take.get("vocal_harmony_from") or karaoke_mode:     # rendered again from its score: a take like any other now
        execute("UPDATE takes SET vocal_harmony = NULL, vocal_harmony_from = NULL WHERE id = ?", (take_id,))
    if not karaoke_mode and body is not None and body.vocal_harmony is not None:      # the harmony to add as it is rendered ({}: none)
        execute("UPDATE takes SET vocal_harmony = ?, vocal_harmony_from = NULL, vocal_harmony_note = NULL WHERE id = ?",
                (_pending_harmony(body.vocal_harmony, take["abc"]), take_id))
    await queue_take("render", take_id)
    log.info("Queued audio render for take '%s' (%s, seed=%d)", take.get("title") or take_id, take_id, seed)
    return {"queued": True, "seed": seed, "id": take_id}


@app.post("/api/takes/{take_id}/clear")
def clear_take(take_id: str) -> dict:
    """Drop a stale failure.  A take interrupted by a restart keeps its audio and its
    score, so it can go back to the state it already reached without another job."""
    take = one("SELECT * FROM takes WHERE id = ?", (take_id,))
    if not take:
        raise HTTPException(404, "no such take")
    if take["status"] != "failed":
        raise HTTPException(409, "this take has not failed")
    audio = take["audio_path"]
    if audio and Path(audio).exists():
        status = "done"
    elif (take["abc"] or "").strip():
        status = "planned"
    else:
        raise HTTPException(400, "this take has nothing to keep. Delete it, or write a plan.")
    execute("UPDATE takes SET status = ?, error = NULL, stage = NULL WHERE id = ?", (status, take_id))
    return {"status": status}


@app.post("/api/takes/{take_id}/replan")
async def replan_take(take_id: str, body: ReplanIn | None = None) -> dict:
    """Write a fresh score plan for the same lyrics and style, optionally with a
    different plan variety or harmony."""
    take = _idle_take(take_id)
    _refuse_original(take)
    # A cover's score is its recording's transcription, unless the planner wrote it around the recording's tune.
    if take.get("source_id") and not take.get("hook_abc"):
        raise HTTPException(400, "this take's score is its recording's transcription, so there is no plan to write again.")
    body = body or ReplanIn()
    _check_harmony(body.harmony)
    pending_harmony = None
    if body.vocal_harmony is not None and take.get("kind") != "instrumental":
        pending_harmony = _pending_harmony(body.vocal_harmony, None)
    take = _out_of_jam(take)
    take = _beside_if_heard(take)
    take_id = take["id"]
    variety = body.variety if body.variety in PLAN_VARIETY else take["variety"]
    harmony = take["harmony"] if body.harmony is None else body.harmony
    adv = _advanced_of(body, fallback=take)
    seed = int.from_bytes(os.urandom(4), "big")
    execute(
        """UPDATE takes SET seed = ?, sound_seed = NULL, abc = '', status = 'queued', error = NULL, stage = NULL,
                            mode = CASE WHEN mode = 'off' THEN 'full' ELSE mode END,
                            variety = ?, harmony = ?, checkpoint = ?,
                            sampler_steps = ?, avoid = ?, target_key = ?, target_bpm = ?, max_abc_tokens = ?,
                            chord_hold_limit = ?, chord_outside_bonus = ?, chord_sections = ?, follow_structure = ?, voice_cues = ?, target_lufs = ?, fade_out_seconds = ?, cfg_scale = ?, target_meter = ?, sampling = ?
           WHERE id = ?""",
        (seed, variety, harmony, config.CHECKPOINT,
         adv["sampler_steps"], adv["avoid"], adv["target_key"], adv["target_bpm"], adv["max_abc_tokens"],
         adv["chord_hold_limit"], adv["chord_outside_bonus"], adv["chord_sections"], adv["follow_structure"], adv["voice_cues"], adv["target_lufs"], adv["fade_out_seconds"], adv["cfg_scale"], adv["target_meter"], adv["sampling"], take_id),
    )
    if body.vocal_harmony is not None and take.get("kind") != "instrumental":
        execute("UPDATE takes SET vocal_harmony = ?, vocal_harmony_from = NULL, vocal_harmony_note = NULL WHERE id = ?",
                (pending_harmony, take_id))
    await queue_take("plan", take_id)
    log.info("Queued replan for take '%s' (%s, variety=%s, harmony=%s, seed=%d)",
             take.get("title") or take_id, take_id, variety, harmony, seed)
    return {"queued": True, "seed": seed, "id": take_id}


TRY_TAIL = re.compile(r"try \d+|planner \d+\.\d\d")


def _base_title(title: str) -> str:
    """'Night drive · Tight' -> 'Night drive', so a variation of a variation is not 'X · Tight · Loose'."""
    head, sep, tail = title.rpartition(" \u00b7 ")
    known = tail in INTERPRETATION_NAMES.values() or tail in ("new voice", "sung again", "new words", "instrumental", "new plan",
                                                              "vocal harmony", "refined", "karaoke")
    return head if sep and (known or TRY_TAIL.fullmatch(tail)) else title


# What Sing again leaves behind: the copy is a new take with its own audio and state.
_REVOICE_FRESH = {"id", "title", "status", "stage", "error", "audio_path", "duration", "prompt_id", "created_at",
                  "finished_at", "elapsed", "favourite", "vocal_check", "loudness", "sound_seed", "normalised",
                  "normalised_to", "weak_dismissed", "note_dismissed", "parent_id", "take_note", "trashed_from",
                  "vocal_harmony", "vocal_harmony_from", "vocal_harmony_note", "refined"}


def _as_song() -> dict:
    """What turns a copy of a cover into a song from a prompt: its score and words stay, its recording goes."""
    return {"kind": "song", "source_id": None}


def _copy_of(take: dict) -> dict:
    """A new take's record made from this one: its settings, in the space its copies belong in."""
    record = {key: value for key, value in take.items() if key not in _REVOICE_FRESH}
    record["space_id"] = _home_of(take)
    return record


@app.post("/api/takes/{take_id}/revoice")
async def revoice(take_id: str) -> dict:
    """The same score sung again: a new take beside the original with a new seed.

    The voice lives in what the note stage writes, not in the decoder's noise: a copy
    that kept the seed and drew only new noise came back sounding the same.  A new seed
    sings the same score with a different voice and slightly different phrasing."""
    _gpu_free_for_rendering()
    take = one("SELECT * FROM takes WHERE id = ?", (take_id,))
    if not take:
        raise HTTPException(404, "no such take")
    _refuse_original(take)
    if not _scoreless(take):
        if not (take["abc"] or "").strip():
            raise HTTPException(400, "this take has no score to render again. Write a plan first.")
        _check_score(take["abc"], take["kind"])
    _checkpoint()
    record = _copy_of(take)
    seed = int.from_bytes(os.urandom(4), "big")
    record.update(id=uuid.uuid4().hex[:12], title=f"{_base_title(take['title'])} \u00b7 sung again",
                  status="queued", created_at=time.time(), checkpoint=config.CHECKPOINT, seed=seed, sound_seed=None)
    columns = list(record)
    execute(f"INSERT INTO takes({', '.join(columns)}) VALUES({', '.join(':' + c for c in columns)})", record)
    await queue_take("render", record["id"])
    log.info("Queued Sing again for take '%s' (%s -> %s, seed %d)", take.get("title") or take_id,
             take_id, record["id"], seed)
    return {"id": record["id"], "title": record["title"], "seed": seed}


# ------------------------------------------------------------------ refine (spike: feature/refine)
# A take's audio cleaned of decoder artefacts (refine.py), heard against the original and what was taken out, and
# kept as a new take.  The results live beside the take, in refine/, by the strengths that made them.
REFINE_LOCK = asyncio.Lock()
REFINE_KEPT = 6


class RefineIn(BaseModel):
    strengths: dict[str, float] = Field(default_factory=dict)
    spots: list[dict] = Field(default_factory=list)
    # The person chose these settings (not the ones Refine opens with): kept on the take, as the rack keeps its own.
    keep_settings: bool = False


def _refine_take(take_id: str) -> tuple[dict, Path]:
    take = one("SELECT * FROM takes WHERE id = ?", (take_id,))
    if not take or not take.get("audio_path") or not Path(take["audio_path"]).exists():
        raise HTTPException(404, "this take has no sound to refine")
    return take, library.rendered_path(Path(take["audio_path"]))


def _refine_dir(take: dict) -> Path:
    return Path(take["audio_path"]).parent / "refine"


def _refine_key(strengths: dict[str, float], spots: list[dict] | None = None) -> str:
    payload: dict[str, Any] = {k: round(v, 2) for k, v in sorted(strengths.items())}
    active = [sp for sp in refine.clean_spots(spots) if sp["on"] and sp["depth"] > 0]
    if active:
        payload["_spots"] = active
    said = json.dumps(payload, sort_keys=True)
    return hashlib.sha1(said.encode()).hexdigest()[:12]


def _refine_stored(strengths: dict[str, float], spots: list[dict] | None = None) -> str | None:
    cleaned_spots = refine.clean_spots(spots)
    if not any(strengths.values()) and not cleaned_spots:
        return None
    if cleaned_spots:
        return json.dumps({**strengths, "spots": cleaned_spots})
    return json.dumps(strengths)


@app.get("/api/refine/options")
def refine_options() -> dict:
    return {"fixes": list(refine.FIXES), "presets": refine.PRESETS, "most": refine.MOST}


@app.put("/api/takes/{take_id}/refine/settings")
def refine_save_settings(take_id: str, body: RefineIn) -> dict:
    """Persist a take's Refine slider strengths and target spots without running a whole-song server render."""
    _refine_take(take_id)
    strengths = refine.clean_strengths(body.strengths)
    spots = refine.clean_spots(body.spots)
    stored = _refine_stored(strengths, spots)
    execute("UPDATE takes SET refined = ? WHERE id = ?", (stored, take_id))
    return {"strengths": strengths, "spots": spots, "saved": bool(stored)}


class RefineLoopIn(BaseModel):
    strengths: dict[str, float] = Field(default_factory=dict)
    spots: list[dict] = Field(default_factory=list)
    start: float = Field(0.0, ge=0.0)
    end: float = Field(..., gt=0.0)


REFINE_SONGS: "collections.OrderedDict[tuple, dict]" = collections.OrderedDict()
REFINE_SONGS_LOCK = threading.Lock()


def _refine_song(source: Path) -> tuple:
    """The take decoded and what the fixes measure across it, both kept between calls: a loop and every whole-song
    pass of the same take start from them rather than decoding and measuring the song again."""
    audio = vocalharmony.read_audio_kept(source, refine.RATE)
    stat = source.stat()
    key = (str(source), stat.st_size, stat.st_mtime_ns)
    with REFINE_SONGS_LOCK:
        song = REFINE_SONGS.get(key)
        if song is not None:
            REFINE_SONGS.move_to_end(key)
            return audio, song
    measured = refine.measure_audio(audio)
    with REFINE_SONGS_LOCK:
        song = REFINE_SONGS.get(key)
        if song is None:
            song = REFINE_SONGS[key] = measured
            while len(REFINE_SONGS) > 4:
                REFINE_SONGS.popitem(last=False)
    return audio, song


@app.post("/api/takes/{take_id}/refine/loop")
async def refine_loop(take_id: str, body: RefineLoopIn) -> Response:
    """A stretch of the take refined while the settings are being tried: raw 16-bit samples, six channels (original,
    refined and removed, left and right), at the rate in the headers.  The take is decoded once and kept (as the
    harmony auditions keep it), and what the fixes measure against comes from the whole song, so a loop sounds as it
    will in the refined take."""
    take, source = _refine_take(take_id)
    if body.end <= body.start:
        raise HTTPException(400, "the loop ends before it starts")

    def work() -> bytes:
        audio, song = _refine_song(source)
        return refine.refine_loop(audio, song, body.start, body.end, body.strengths, spots=body.spots).tobytes()

    data = await asyncio.to_thread(work)
    return Response(data, media_type="application/octet-stream",
                    headers={"X-Rate": str(refine.RATE), "X-Channels": "6", "X-Start": f"{body.start:.4f}"})


@app.post("/api/takes/{take_id}/refine")
async def refine_take(take_id: str, body: RefineIn) -> dict:
    """The take refined with these strengths: made once, then kept (the last few) beside the take."""
    take, source = _refine_take(take_id)
    strengths = refine.clean_strengths(body.strengths)
    spots = refine.clean_spots(body.spots)
    key = _refine_key(strengths, spots)
    folder = _refine_dir(take)
    meta = folder / f"{key}.json"
    def _cached() -> bool:
        return meta.is_file() and (folder / f"{key}.flac").is_file() and (folder / f"{key}.removed.flac").is_file()

    if not _cached():
        async with REFINE_LOCK:
            if _cached():
                info = json.loads(meta.read_text(encoding="utf-8"))
                meta.touch()
            else:
                started = time.time()

                def work() -> dict:
                    audio, song = _refine_song(source)
                    refined, removed = refine.refine(audio, strengths, song=song, spots=spots)
                    folder.mkdir(parents=True, exist_ok=True)
                    with ThreadPoolExecutor(max_workers=2) as pool:
                        f1 = pool.submit(refine.write, folder / f"{key}.flac", refined, 24, 1)
                        f2 = pool.submit(refine.write, folder / f"{key}.removed.flac", removed, 24, 1)
                        f1.result()
                        f2.result()
                    info = {"key": key, "strengths": strengths, "spots": spots, "marks": refine.removed_marks(audio, removed),
                            "levels": {name: refine.level_db(x) for name, x in
                                       (("original", audio), ("refined", refined), ("removed", removed))},
                            "seconds": round(time.time() - started, 1)}
                    meta.write_text(json.dumps(info), encoding="utf-8")
                    # The oldest results go, so a take keeps a few.
                    kept = sorted(folder.glob("*.json"), key=lambda f: f.stat().st_mtime, reverse=True)
                    for old in kept[REFINE_KEPT:]:
                        for gone in folder.glob(old.stem + ".*"):
                            gone.unlink(missing_ok=True)
                    return info

                info = await asyncio.to_thread(work)
                log.info("Refined '%s' (%s) in %.1fs: %s", take.get("title") or take_id, take_id, info["seconds"],
                         ", ".join(f"{k} {v:g}" for k, v in strengths.items() if v) or (f"{len(spots)} target(s)" if spots else "nothing asked"))
    else:
        info = json.loads(meta.read_text(encoding="utf-8"))
        meta.touch()
    if body.keep_settings:
        # A take's Refine settings, as its mastering is kept: none when every fix and target is off.
        execute("UPDATE takes SET refined = ? WHERE id = ?", (_refine_stored(strengths, spots), take_id))
    return info


def _refine_file(take: dict, source: Path, key: str, which: str) -> Path:
    if which == "original":
        return source
    if not re.fullmatch(r"[0-9a-f]{12}", key or ""):
        raise HTTPException(400, "no such refine")
    path = _refine_dir(take) / (f"{key}.flac" if which == "refined" else f"{key}.removed.flac")
    if which not in ("refined", "removed") or not path.is_file():
        raise HTTPException(404, "no such refine")
    return path


@app.get("/api/takes/{take_id}/refine/audio")
def refine_audio(take_id: str, which: str = "original", key: str = "") -> FileResponse:
    take, source = _refine_take(take_id)
    return FileResponse(_refine_file(take, source, key, which), media_type="audio/flac")


@app.get("/api/takes/{take_id}/refine/spectrogram")
async def refine_spectrogram(take_id: str, which: str = "original", key: str = "", channel: str = "stereo",
                             columns: int = 1600) -> Response:
    """A spectrogram of the original, refined or removed audio: bytes, a row of columns for each frequency band from
    the lowest, each 0 (-120 dBFS) to 255 (0 dBFS); its size and span in the headers."""
    take, source = _refine_take(take_id)
    path = _refine_file(take, source, key, which)
    if channel not in ("stereo", "left", "right", "mid", "side"):
        raise HTTPException(400, "no such channel")
    # Keep recently decoded audio in memory so switching spectrogram channels does not re-decode the FLAC each time.
    picture = await asyncio.to_thread(lambda: refine.spectrogram(vocalharmony.read_audio_kept(path, refine.RATE), channel, columns))
    return Response(picture["data"], media_type="application/octet-stream", headers={
        "X-Columns": str(picture["columns"]), "X-Rows": str(picture["rows"]),
        "X-Seconds": f"{picture['seconds']:.3f}", "X-Top-Hz": f"{picture['top_hz']:.1f}"})


@app.post("/api/takes/{take_id}/refine/{key}/keep")
async def refine_keep(take_id: str, key: str) -> dict:
    """The refined audio as a new take beside this one, with its settings, words and picture."""
    take, source = _refine_take(take_id)
    path = _refine_file(take, source, key, "refined")
    record = _copy_of(take)
    record.update(id=uuid.uuid4().hex[:12], title=f"{_base_title(take['title'])} \u00b7 refined", status="done",
                  created_at=time.time(), finished_at=time.time(), sound_seed=take.get("sound_seed"))
    dest = library.take_audio_path(record["id"], record["title"])

    def work() -> None:
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(path, dest)
        playing = dest
        level = library.loudness(dest)
        normalised, normalised_to = 0, None
        if take.get("normalised"):
            target = float(take.get("normalised_to") or library.normal_target())
            playing, normalised, normalised_to = library.normalise(dest, target), 1, target
        record.update(audio_path=str(playing), duration=audio_duration(dest), loudness=level, normalised=normalised,
                      normalised_to=normalised_to)
        columns = list(record)
        execute(f"INSERT INTO takes({', '.join(columns)}) VALUES({', '.join(':' + c for c in columns)})", record)
        fresh = one("SELECT * FROM takes WHERE id = ?", (record["id"],))
        library.write_take_note(fresh, dest)
        ensure_peaks(playing)

    await asyncio.to_thread(work)
    try:
        artwork.copy_picture(take.get("parent_id") or take["id"], record["id"])
    except OSError as exc:
        log.warning("Could not give the refined take '%s' its take's picture: %s", record["title"], exc)
    log.info("Kept refine %s of '%s' (%s) as '%s' (%s)", key, take.get("title") or take_id, take_id, record["title"],
             record["id"])
    return {"id": record["id"], "title": record["title"]}


class VocalHarmonyIn(BaseModel):
    # The score's sections by number ("-1" for the whole of a take whose score has none), each with its voices.
    sections: dict[str, list[str]] = Field(default_factory=dict)
    # Each voice's level (dB) and place left to right (-100 to 100); a voice left out starts where it usually does.
    voices: dict[str, dict[str, float]] = Field(default_factory=dict)
    # On a take sung in a recorded voice: "yue2" has YuE2's own voice sing the harmony, from the render it kept.
    sung_by: Literal["take", "yue2"] = "take"
    # A voice that sings only some words of a section: {section: {voice: [[start, end], ...]}}, seconds (#91).
    words: dict[str, dict[str, list[list[float]]]] = Field(default_factory=dict)
    # How far apart the lead and its double are, by section, 0 (both in the middle) to 100% (hard left and right).
    spread: dict[str, float] = Field(default_factory=dict)
    # The lead's level in the harmony take, dB (vocalharmony.LEAD_MIN to LEAD_MAX); its harmonies follow it.
    lead_db: float = 0.0
    # Its place, -100 (left) to 100 (right); a double is spread either side of it.
    lead_pan: float = 0.0
    # The score as the editor has it, when its Harmony lane has been written there: it may differ from the take's
    # only in that lane, and the harmony take keeps it.
    abc: str | None = Field(None, max_length=200_000)


def _harmony_take(take_id: str) -> dict:
    """A take a harmony can be made from, or the HTTPException that says why not."""
    take = one("SELECT * FROM takes WHERE id = ?", (take_id,))
    if not take:
        raise HTTPException(404, "no such take")
    if take["kind"] == "instrumental":
        raise HTTPException(400, "an instrumental has no vocal to harmonise")
    if take["status"] != "done" or not take.get("audio_path") or not Path(take["audio_path"]).exists():
        raise HTTPException(400, "this take has no audio yet")
    if take.get("space_id") == TRASH_SPACE:
        raise HTTPException(400, "this take is in Trash: restore it first")
    if take.get("space_id") == JAM_SPACE:
        raise HTTPException(400, "a Jam pass is a sketch: make it a Full Song first")
    if not stems.installed() and not jobs._can_separate_on_engine():
        raise HTTPException(503, "separating the vocal needs demucs, which is not installed here")
    return take


def _harmony_in_audio(take: dict) -> bool:
    """Whether a take's audio already holds its vocal harmony with nothing kept from before it: one imported from a
    take file with its audio.  (A harmony added here keeps the take before it as its dry.flac.)  A harmony made from
    its audio would go on top of the one in it, so the take is rendered again instead."""
    if not take.get("vocal_harmony") or not take.get("audio_path"):
        return False
    return not (jobs.harmony_parts(Path(take["audio_path"])) / "dry.flac").is_file()


@app.get("/api/takes/{take_id}/vocal-harmony/words")
async def vocal_harmony_words(take_id: str):
    """The take's words in their lyric lines, by the section each line is sung in, with the seconds each word is sung
    over, to choose which a harmony voice sings (#91); and the sections where nothing is sung (`unsung`).  Its vocal is separated first and then heard by Whisper, once
    each: until then the answer is 202 with what is being done."""
    take = _harmony_take(take_id)
    try:
        src = jobs.harmony_source(take, "take")
    except vocalharmony.HarmonyError as exc:
        raise HTTPException(400, str(exc)) from None
    if not src["fresh"]:
        return await _harmony_prep_answer(take, f"{take_id}|take")
    heard = jobs.words_heard(src["vocal"])
    if heard is None:
        state = jobs.HARMONY_HEARING.get(take_id)
        if state and state.get("error"):
            jobs.HARMONY_HEARING.pop(take_id, None)
            raise HTTPException(500, state["error"])
        if state and state.get("done"):
            heard = jobs.HARMONY_HEARING.pop(take_id).get("saved") or {}
        else:
            if state is None:
                info = jobs.read_flac_streaminfo(src["dry"])
                jobs.HARMONY_HEARING[take_id] = {}
                asyncio.create_task(jobs.run_hear_words(take_id, src["vocal"], info.sample_rate if info else 48000))
            return JSONResponse({"preparing": True, "label": "Hearing the words", "progress": 0.0}, status_code=202)
    spans = vocalharmony.section_spans(take.get("abc"))
    windows = vocalharmony.section_windows(take.get("abc"), float(take.get("duration") or 0.0))
    snapped = harmonywords.snapped_windows(take.get("lyrics"), heard.get("segments") or [], windows, heard.get("phrases"))
    unsung = vocalharmony.unsung_sections(snapped, heard.get("phrases") or [])
    return {
        "sections": harmonywords.lines(take.get("lyrics"), heard.get("segments") or [], windows, heard.get("phrases")),
        "unsung": unsung,
        "names": harmonywords.section_names(
            take.get("lyrics"), heard.get("segments") or [], windows, heard.get("phrases"),
            abc_names=[name for name, _, _ in spans], unsung=unsung,
        ),
    }


@app.get("/api/takes/{take_id}/heard-words")
async def take_heard_words(take_id: str):
    """Every word heard or force-aligned in the take's vocal, with the seconds it is sung over:
    [[start, end, word], ...], for the piano roll to put the lyrics on the notes they are sung on.  `shown` is the same
    for showing them as the take plays: spelled as the lyrics are."""
    take = _harmony_take(take_id)
    # Prefer waveform-accurate forced-aligned words when .sync.json already exists for this take & lyrics.
    if take.get("audio_path") and take.get("lyrics"):
        synced = forced_align.load_sync(Path(take["audio_path"]), take.get("lyrics"))
        if synced:
            fwords = forced_align.sync_to_heard_words(synced)
            if fwords:
                return {"words": fwords, "shown": fwords, "source": "forced_align"}
    # For recorded-voice takes, hear the pre-RVC full vocal (yue2.flac) so backing lines and crisp
    # diction are preserved instead of a lead-only or tail-gated RVC stem.
    use_yue2 = _take_has_yue2_render(take)
    sung_by = "yue2" if use_yue2 else "take"
    hear_key = f"{take_id}|yue2" if use_yue2 else take_id
    try:
        src = jobs.harmony_source(take, sung_by)
    except vocalharmony.HarmonyError as exc:
        raise HTTPException(400, str(exc)) from None
    if not src["fresh"]:
        return await _harmony_prep_answer(take, f"{take_id}|{sung_by}")
    heard = jobs.words_heard(src["vocal"])
    if heard is None:
        state = jobs.HARMONY_HEARING.get(hear_key)
        if state and state.get("error"):
            jobs.HARMONY_HEARING.pop(hear_key, None)
            raise HTTPException(500, state["error"])
        if state and state.get("done"):
            heard = jobs.HARMONY_HEARING.pop(hear_key).get("saved") or {}
        else:
            if state is None:
                info = jobs.read_flac_streaminfo(src["dry"])
                jobs.HARMONY_HEARING[hear_key] = {}
                asyncio.create_task(jobs.run_hear_words(hear_key, src["vocal"], info.sample_rate if info else 48000))
            return JSONResponse({"preparing": True, "label": "Hearing the words", "progress": 0.0}, status_code=202)
    words = []
    for seg in heard.get("segments") or []:
        for w in seg.get("words") or []:
            if isinstance(w, dict):
                words.append([w.get("start"), w.get("end"), w.get("word") or w.get("text") or ""])
            elif isinstance(w, (list, tuple)) and len(w) >= 3:
                words.append([w[0], w[1], w[2]])
    words = [w for w in words if w[0] is not None and str(w[2]).strip()]
    return {"words": words, "shown": aligner.words_as_written(take.get("lyrics"), words, heard.get("phrases"))}


async def _harmony_prep_answer(take: dict, key: str) -> JSONResponse:
    """The vocal of a take separated (on the CPU lane, as a harmony's is) before it can be auditioned or heard: queued
    the first time, and 202 with how far that has got; the error it failed with, once."""
    prep = jobs.HARMONY_PREP.get(key)
    if prep and prep.get("error"):
        jobs.HARMONY_PREP.pop(key, None)
        raise HTTPException(500, prep["error"])
    if prep is None:
        jobs.HARMONY_PREP[key] = {"label": "Waiting to separate the vocal", "progress": 0.0}
        await STEM_QUEUE.put({"kind": "harmony-prep", "id": key})
        log.info("Queued separating the vocal of '%s' (%s) for an audition", take.get("title") or take["id"], take["id"])
    prep = jobs.HARMONY_PREP.get(key) or {}
    return JSONResponse({"preparing": True, "label": prep.get("label") or "Separating the vocal",
                         "progress": prep.get("progress") or 0.0}, status_code=202)


def _harmony_score(take: dict, body: "VocalHarmonyIn") -> str | None:
    """The score a harmony is made with: the take's, or the editor's when only its Harmony lane is different."""
    if body.abc is None:
        return take.get("abc")
    if not writtenharmony.same_but_written(body.abc, take.get("abc")):
        raise HTTPException(400, "this score has changes besides its Harmony lane: render it to hear them")
    return body.abc


def _harmony_request(take: dict, body: "VocalHarmonyIn", allow_empty: bool = False) -> tuple[dict, list]:
    abc = _harmony_score(take, body)
    spans = vocalharmony.section_spans(abc)
    try:
        request = vocalharmony.clean_request(body.model_dump(exclude={"abc"}), len(spans), _harmony_limit(),
                                             writtenharmony.has_written(abc), allow_empty=allow_empty)
    except ValueError as exc:
        raise HTTPException(400, str(exc)) from None
    # Rendered again, a take in a recorded voice keeps YuE2's render as it is sung.
    yue2 = _harmony_yue2(take) or (_harmony_in_audio(take) and bool(take.get("voice_id")))
    if request.get("sung_by") == "yue2" and not yue2:
        raise HTTPException(400, "this take's render before its recorded voice was not kept, so YuE2's own voice "
                                 "cannot sing the harmony")
    return request, spans


@app.post("/api/takes/{take_id}/vocal-harmony")
async def add_vocal_harmony(take_id: str, body: VocalHarmonyIn) -> dict:
    """Harmony voices on chosen sections, made from the take's own vocal: a new take of its own, in the same space, and
    the take it is made from is left as it was.  (It was once put inside that take; a new take is simpler to find and
    to change again.)  It starts with the picture that take shows.  Nothing is rendered: the vocal is separated (once
    per take) and retuned on the CPU lane."""
    take = _harmony_take(take_id)
    request, spans = _harmony_request(take, body)
    again = _harmony_in_audio(take)
    if again:            # its harmony is in its audio: rendered again from its score, with this harmony added
        _gpu_free_for_rendering()
        if not _scoreless(take):
            if not (take["abc"] or "").strip():
                raise HTTPException(400, "this take's harmony is in its audio and it has no score to render again")
            _check_score(take["abc"], take["kind"])
        _checkpoint()
    record = _copy_of(take)
    record.update(id=uuid.uuid4().hex[:12], title=f"{_base_title(take['title'])} \u00b7 vocal harmony",
                  status="queued", stage=None if again else "harmony", created_at=time.time(),
                  vocal_harmony=json.dumps(request), vocal_harmony_from=None if again else take["id"],
                  abc=_harmony_score(take, body))
    if again:
        record.update(checkpoint=config.CHECKPOINT, sound_seed=take.get("sound_seed"))
    columns = list(record)
    execute(f"INSERT INTO takes({', '.join(columns)}) VALUES({', '.join(':' + c for c in columns)})", record)
    # The same song: the picture its take shows (that take's own, or the one it is inside), not a new one.
    try:
        artwork.copy_picture(take.get("parent_id") or take["id"], record["id"])
    except OSError as exc:
        log.warning("Could not give the harmony take '%s' its take's picture: %s", record["title"], exc)
    if again:
        await queue_take("render", record["id"])
    else:
        await STEM_QUEUE.put({"kind": "harmony", "id": record["id"]})
    asked = "; ".join([f"{spans[int(k)][0] if int(k) >= 0 else 'whole song'}: {', '.join(v)}" for k, v in request["sections"].items()]
                      + (["notes written in the Harmony lane"] if writtenharmony.has_written(record["abc"]) else []))
    mix = ", ".join(f"{k} {v['level_db']:g} dB pan {v['pan']}" for k, v in request["voices"].items())
    if request.get("lead_db"):
        mix += f"; lead {request['lead_db']:+g} dB"
    if request.get("lead_pan"):
        mix += f"; lead pan {request['lead_pan']}"
    if request.get("spread"):
        mix += "; lead and double spread " + ", ".join(
            f"{spans[int(k)][0] if int(k) >= 0 else 'whole song'} {v}%" for k, v in request["spread"].items())
    log.info("Queued vocal harmony for '%s' (%s -> %s)%s: %s (%s)", take.get("title") or take_id, take_id,
             record["id"], ", rendered again: its harmony is in its audio" if again else "", asked, mix)
    return {"id": record["id"], "title": record["title"], "rendered": again}


class VocalHarmonyAuditionIn(VocalHarmonyIn):
    section: str          # the one to hear, of `sections`


@app.post("/api/takes/{take_id}/vocal-harmony/audition", response_model=None)
async def audition_vocal_harmony(take_id: str, body: VocalHarmonyAuditionIn):
    """One section of the take with its harmony, to hear before making the take: FLAC, not kept.  The whole choice is
    sent, so each voice is set apart as it will be in the take.  The first audition of a take waits on its vocal being
    separated (on the CPU lane, as a harmony's is): until then the answer is 202 with how far that has got."""
    take = _harmony_take(take_id)
    if _harmony_in_audio(take):
        raise HTTPException(400, "this take's harmony is in its audio, so it cannot be heard with another: "
                                 "Create take with new harmonies renders it again with the new one")
    request, spans = _harmony_request(take, body, allow_empty=True)
    abc = _harmony_score(take, body)
    try:
        sec_i = int(body.section)
    except (TypeError, ValueError):
        raise HTTPException(400, "a section is named by its number") from None
    if not (sec_i == -1 and len(spans) == 0) and not 0 <= sec_i < len(spans):
        raise HTTPException(400, "there is no such section in this take's score")
    has_harmony = body.section in request["sections"] or sec_i in writtenharmony.written_sections(abc)
    sung_by = request.get("sung_by") or "take"
    try:
        src = jobs.harmony_source(take, sung_by)
    except vocalharmony.HarmonyError as exc:
        raise HTTPException(400, str(exc)) from None
    if has_harmony and not src["fresh"]:
        return await _harmony_prep_answer(take, f"{take_id}|{sung_by}")
    info = jobs.read_flac_streaminfo(src["dry"])
    rate = info.sample_rate if info else 48000
    title = take.get("title") or take_id
    where = f"{spans[sec_i][0]} #{sec_i + 1}" if 0 <= sec_i < len(spans) else "whole song"
    voices = ", ".join(request["sections"].get(body.section) or (["written"] if sec_i in writtenharmony.written_sections(abc) else ["dry"]))
    started = time.monotonic()
    log.info("Auditioning vocal harmony for '%s' (%s), %s: %s", title, take_id, where, voices)

    win = jobs.harmony_windows(take, src["vocal"], abc, float(take.get("duration") or 0.0)) if src["fresh"] else None

    def hear() -> bytes:
        if has_harmony or src["fresh"]:
            mix, _ = vocalharmony.audition(src["dry"], src["vocal"], abc, request, body.section, rate, windows=win)
        else:
            mix, _ = vocalharmony.audition_dry(src["dry"], abc, body.section, rate)
        out = Path(tempfile.mkdtemp(prefix="audition-", dir=jobs._work_root()))
        try:
            vocalharmony.write_audio(out / "audition.flac", mix, rate)
            return (out / "audition.flac").read_bytes()
        finally:
            shutil.rmtree(out, ignore_errors=True)

    try:
        audio = await asyncio.to_thread(hear)
    except vocalharmony.HarmonyError as exc:
        log.warning("Vocal harmony audition for '%s' (%s), %s failed: %s", title, take_id, where, exc)
        raise HTTPException(400, str(exc)) from None
    log.info("Vocal harmony audition for '%s' (%s), %s ready in %.1fs (%.1f MB)",
             title, take_id, where, time.monotonic() - started, len(audio) / (1024 * 1024))
    return Response(audio, media_type="audio/flac", headers={"Cache-Control": "no-store"})


async def _harmony_again(take: dict) -> dict:
    """A harmony take that failed, made again from the take it came from (Render on its card)."""
    if not one("SELECT id FROM takes WHERE id = ?", (take["vocal_harmony_from"],)):
        raise HTTPException(400, "the take this harmony was made from has been deleted")
    execute("UPDATE takes SET status = 'queued', stage = 'harmony', error = NULL WHERE id = ?", (take["id"],))
    await STEM_QUEUE.put({"kind": "harmony", "id": take["id"]})
    log.info("Vocal harmony for '%s' (%s) queued again", take.get("title") or take["id"], take["id"])
    return {"queued": True, "id": take["id"], "seed": take.get("seed")}


class InstrumentalOfIn(BaseModel):
    title: str | None = Field(None, max_length=200)
    # The score as the editor holds it, so an edit goes into the instrumental and the original keeps its own.
    abc: str | None = Field(None, max_length=200_000)


@app.post("/api/takes/{take_id}/instrumental")
async def instrumental_of_take(take_id: str, body: InstrumentalOfIn | None = None) -> dict:
    """The same score as an instrumental: a new take beside the original, which is left as it was.

    Emptying a song's Vocal voice by hand is not enough, because the render still sings the words it is given.  What
    works is the instrumental path: the sung melody moved to an instrument (as for a recording), the score's section
    tags in place of words, the instrumental LoRA, and a style without its vocal descriptions."""
    _gpu_free_for_rendering()
    if ENGINE.options_loaded and not ENGINE.options.get("instrumental"):
        raise HTTPException(400, f"The engine cannot make instrumentals: it needs {config.INSTRUMENTAL_LORA} "
                                 "in models/loras. Run scripts/fetch-models.sh.")
    take = one("SELECT * FROM takes WHERE id = ?", (take_id,))
    if not take:
        raise HTTPException(404, "no such take")
    _refuse_original(take)
    if take["kind"] == "instrumental":
        raise HTTPException(400, "this take is an instrumental already")
    given = body.abc if body is not None and (body.abc or "").strip() else None
    abc = given or take["abc"] or ""
    if not abc.strip():
        raise HTTPException(400, "this take has no score yet. Write a plan first.")
    abc = _unsung(abc)
    _check_score(abc, "instrumental")
    _checkpoint()
    record = _copy_of(take)
    title = " ".join(((body.title if body else "") or "").split()) or f"{_base_title(take['title'])} \u00b7 instrumental"
    record.update(id=uuid.uuid4().hex[:12], kind="instrumental", title=title, abc=abc, lyrics=instrumental.structure_of(abc),
                  style=instrumental.without_vocal_tags(take["style"]) or take["style"], status="queued", created_at=time.time(),
                  checkpoint=config.CHECKPOINT, sound_seed=None, auto_render=0, mode="full",
                  identity_id=None, persona_id=None, voice_lora=None, voice_lora_strength=1.0, voice_lora_clip=0.0)
    columns = list(record)
    execute(f"INSERT INTO takes({', '.join(columns)}) VALUES({', '.join(':' + c for c in columns)})", record)
    await queue_take("render", record["id"])
    log.info("Queued an instrumental of take '%s' (%s -> %s)", take.get("title") or take_id, take_id, record["id"])
    return {"id": record["id"], "title": title, "seed": record["seed"]}


@app.post("/api/takes/{take_id}/words")
async def new_words(take_id: str, body: WordsIn) -> dict:
    """The same score sung with other words: a new take beside the original, with its seed.

    The planner reads every word before it writes a note, so a plan for changed words
    is a new tune, even with the same seed.  The render takes the score and the words
    separately, so a score already liked keeps its melody, key and tempo this way."""
    _gpu_free_for_rendering()
    take = one("SELECT * FROM takes WHERE id = ?", (take_id,))
    if not take:
        raise HTTPException(404, "no such take")
    _refuse_original(take)
    if take["kind"] == "instrumental":
        raise HTTPException(400, "an instrumental has no words to change")
    words = body.lyrics.replace("\r\n", "\n")
    if not words.strip():
        raise HTTPException(400, "write some lyrics first")
    abc = take["abc"] if body.abc is None else body.abc
    scoreless = _render_settings(take, body)["mode"] == NO_SCORE
    if scoreless:
        abc = ""   # the new words are sung as the old were: with no score
    elif not (abc or "").strip():
        raise HTTPException(400, "this take has no score to sing. Write a plan first.")
    if not scoreless and body.abc is None and words and abc and ("\nw: " in abc or "\nw:" in abc or "\nW: " in abc) and ("V: Vocal" in abc or "V:Vocal" in abc):
        try:
            abc = aligner.align_lyrics_to_abc(abc, words)
        except Exception as exc:
            log.warning("Could not auto-align lyrics to ABC for new words: %s", exc)
    if not scoreless:
        _check_score(abc, take["kind"])
    _checkpoint()
    record = _copy_of(take)
    if take["kind"] == "cover" and body.kind == "song":
        record.update(_as_song())
    if body.brief is not None:
        record["brief"] = body.brief.strip() or None
    title = " ".join((body.title or "").split())
    if not title or title == take["title"]:
        title = f"{_base_title(take['title'])} \u00b7 new words"
    if body.seed is not None:
        seed = body.seed
    elif body.reseed:
        seed = int.from_bytes(os.urandom(4), "big")
    else:
        seed = take["seed"]
    record.update(id=uuid.uuid4().hex[:12], title=title, lyrics=words, abc=abc, status="queued",
                  created_at=time.time(), checkpoint=config.CHECKPOINT, seed=seed,
                  sound_seed=take.get("sound_seed") if seed == take["seed"] else None)
    record.update(_render_settings(take, body))
    record.update(_advanced_of(body, fallback=take))
    if body.interpretation is not None:
        record["interpretation"] = _interpretation(body.interpretation)
    if body.realaudio is not None:
        record["realaudio"] = 1 if body.realaudio else 0
    if body.normalise is not None:
        record["normalise"] = 1 if body.normalise else 0
    if body.vocal_harmony is not None:     # harmony to add as the new take is rendered
        record["vocal_harmony"] = _pending_harmony(body.vocal_harmony, record["abc"])
    columns = list(record)
    execute(f"INSERT INTO takes({', '.join(columns)}) VALUES({', '.join(':' + c for c in columns)})", record)
    await queue_take("render", record["id"])
    log.info("Queued new words for take '%s' (%s -> %s, seed %d)", take.get("title") or take_id,
             take_id, record["id"], seed)
    return {"id": record["id"], "title": record["title"], "seed": seed}


@app.post("/api/takes/{take_id}/rearrange")
async def rearrange(take_id: str, body: RearrangeIn) -> dict:
    """Render a take's score as a new take beside it, which leaves the original with its own score
    and audio.  An instrumental's section tags follow the score."""
    _gpu_free_for_rendering()
    take = one("SELECT * FROM takes WHERE id = ?", (take_id,))
    if not take:
        raise HTTPException(404, "no such take")
    _refuse_original(take)
    as_song = take["kind"] == "cover" and body.kind == "song"
    if take["kind"] == "cover" and not as_song:
        raise HTTPException(400, "a cover is made again from its recording, not from a score")
    scoreless = _render_settings(take, body)["mode"] == NO_SCORE
    if scoreless:
        body.abc = ""   # a new take with no score: none to keep
    elif not (body.abc or "").strip():
        raise HTTPException(400, "this take has no score to render. Write a plan first.")
    else:
        _check_score(body.abc, take["kind"])
    _checkpoint()
    record = _copy_of(take)
    # The title is the person's: a new render of a take keeps it.
    title = " ".join((body.title or "").split()) or take["title"]
    if body.seed is not None:
        seed = body.seed
    elif body.reseed:
        seed = int.from_bytes(os.urandom(4), "big")
    else:
        seed = take["seed"]
    abc, lyrics = body.abc, take["lyrics"]
    if as_song:
        lyrics = (body.lyrics or "").replace("\r\n", "\n") or take["lyrics"]
    if take["kind"] == "instrumental" and take.get("source_id"):
        # An edit to a recording's score may have given it a sung melody, or changed its sections.
        abc = _unsung(abc)
        lyrics = instrumental.structure_of(abc)
    elif take["kind"] == "instrumental":
        lyrics = instrumental.structure_following(take["lyrics"], abc) or take["lyrics"]
    record.update(id=uuid.uuid4().hex[:12], title=title, abc=abc, status="queued", created_at=time.time(),
                  lyrics=lyrics, checkpoint=config.CHECKPOINT, seed=seed,
                  sound_seed=take.get("sound_seed") if seed == take["seed"] else None)
    if as_song:
        record.update(_as_song())
    record.update(_render_settings(take, body))
    record.update(_advanced_of(body, fallback=take))
    # The locks are on the score itself, as for a take rendered in place.
    record["abc"] = _vocal_moved(_locked_score(record["abc"], record), body.vocal_shift, record)
    if body.vocal_harmony is not None:     # harmony to add as the new take is rendered
        record["vocal_harmony"] = _pending_harmony(body.vocal_harmony, record["abc"])
    if body.interpretation is not None:
        record["interpretation"] = _interpretation(body.interpretation)
    if body.realaudio is not None:
        record["realaudio"] = 1 if body.realaudio else 0
    if body.normalise is not None:
        record["normalise"] = 1 if body.normalise else 0
    columns = list(record)
    execute(f"INSERT INTO takes({', '.join(columns)}) VALUES({', '.join(':' + c for c in columns)})", record)
    await queue_take("render", record["id"])
    log.info("Queued a rearranged score for take '%s' (%s -> %s, seed %d)", take.get("title") or take_id,
             take_id, record["id"], seed)
    return {"id": record["id"], "title": record["title"], "seed": seed}


@app.post("/api/takes/{take_id}/variations")
async def variations(take_id: str, body: VariationsIn) -> dict:
    _gpu_free_for_rendering()
    """Render the same score and seed once in each chosen interpretation.  Each is a
    new take beside the original, titled with its interpretation."""
    take = one("SELECT * FROM takes WHERE id = ?", (take_id,))
    if not take:
        raise HTTPException(404, "no such take")
    _refuse_original(take)
    if not _scoreless(take):
        if not (take["abc"] or "").strip():
            raise HTTPException(400, "this take has no score to render again. Write a plan first.")
        _check_score(take["abc"], take["kind"])
    _checkpoint()
    mother = _holder_of(take)
    home = _home_of(take)
    wanted = list(dict.fromkeys(_interpretation(name) for name in body.interpretations))
    base = _base_title(take["title"])
    now = time.time()
    created = []
    realaudio = take.get("realaudio", 0) if body.realaudio is None else (1 if body.realaudio else 0)
    normalise = take.get("normalise", 0) if body.normalise is None else (1 if body.normalise else 0)
    identity_val = (body.identity_id or body.persona_id) if (body.identity_id is not None or body.persona_id is not None) else (take.get("identity_id") or take.get("persona_id"))
    voice_lora = take.get("voice_lora") if body.voice_lora is None else (body.voice_lora or None)
    voice_lora_strength = take.get("voice_lora_strength", 1.0) if body.voice_lora_strength is None else body.voice_lora_strength
    try:
        sampling = clean_sampling(take.get("sampling")) or {}
    except ValueError:
        sampling = {}
    if not body.keep_sampling:
        sampling.pop("render", None)
    sampling_kept = json.dumps(sampling, sort_keys=True) if sampling else None
    for offset, name in enumerate(wanted):
        record = {
            "id": uuid.uuid4().hex[:12], "kind": take["kind"], "source_id": take["source_id"], "parent_id": mother,
            "title": f"{base} \u00b7 {INTERPRETATION_NAMES[name]}", "style": take["style"], "lyrics": take["lyrics"],
            "abc": take["abc"], "mode": take["mode"], "seed": take["seed"], "checkpoint": config.CHECKPOINT,
            "max_duration": body.max_duration or take["max_duration"], "created_at": now + offset * 0.001,
            "cap_typed": take.get("cap_typed") if body.cap_typed is None else (1 if body.cap_typed else 0),
            "variety": take["variety"],
            "harmony": take["harmony"], "space_id": home, "interpretation": name, "feel": take["feel"],
            "realaudio": realaudio, "normalise": normalise, "identity_id": identity_val, "persona_id": identity_val,
            "voice_id": take.get("voice_id"), "voice_mix": take.get("voice_mix"), "voice_lora": voice_lora, "voice_lora_strength": voice_lora_strength,
            "voice_lora_clip": take.get("voice_lora_clip", 0.0),
            "style_lora": take.get("style_lora"),
            "style_lora_model": take.get("style_lora_model", 1.0),
            "style_lora_clip": take.get("style_lora_clip", 1.0),
            "sound_seed": take.get("sound_seed"),
            "sampler_steps": take.get("sampler_steps", 32),
            "avoid": take.get("avoid"),
            "target_key": take.get("target_key"),
            "target_bpm": take.get("target_bpm"),
            "max_abc_tokens": take.get("max_abc_tokens", 8192),
            "chord_hold_limit": take.get("chord_hold_limit", 8),
            "chord_outside_bonus": take.get("chord_outside_bonus", 0.0),
            "chord_sections": take.get("chord_sections"),
            "follow_structure": take.get("follow_structure"),
            "voice_cues": take.get("voice_cues"),
            "target_lufs": take.get("target_lufs", -14.0),
            "fade_out_seconds": take.get("fade_out_seconds", 3.0),
            "cfg_scale": take.get("cfg_scale"),
            "target_meter": take.get("target_meter"),
            "sampling": sampling_kept,
            "karaoke": take.get("karaoke"),
        }
        execute(
            """INSERT INTO takes(id, kind, source_id, parent_id, title, style, lyrics, abc, mode, seed, checkpoint, max_duration, cap_typed,
                                 status, created_at, variety, harmony, space_id, interpretation, feel, realaudio, normalise,
                                 identity_id, persona_id, voice_id, voice_mix, voice_lora, voice_lora_strength, voice_lora_clip,
                                 style_lora, style_lora_model, style_lora_clip, sound_seed,
                                 sampler_steps, avoid, target_key, target_bpm, max_abc_tokens,
                                 chord_hold_limit, chord_outside_bonus, chord_sections, follow_structure, voice_cues, target_lufs, fade_out_seconds, cfg_scale, target_meter, sampling, karaoke)
               VALUES(:id, :kind, :source_id, :parent_id, :title, :style, :lyrics, :abc, :mode, :seed, :checkpoint, :max_duration, :cap_typed,
                      'queued', :created_at, :variety, :harmony, :space_id, :interpretation, :feel, :realaudio, :normalise,
                      :identity_id, :persona_id, :voice_id, :voice_mix, :voice_lora, :voice_lora_strength, :voice_lora_clip,
                      :style_lora, :style_lora_model, :style_lora_clip, :sound_seed,
                      :sampler_steps, :avoid, :target_key, :target_bpm, :max_abc_tokens,
                      :chord_hold_limit, :chord_outside_bonus, :chord_sections, :follow_structure, :voice_cues, :target_lufs, :fade_out_seconds, :cfg_scale, :target_meter, :sampling, :karaoke)""",
            record,
        )
        await queue_take("render", record["id"])
        created.append({"id": record["id"], "title": record["title"], "interpretation": name})
    log.info("Queued %d variations for take '%s' (%s)", len(created), take.get("title") or take_id, take_id)
    return {"created": created}


# ---------------------------------------------------------------- sounds for the score preview
@app.get("/soundfonts/{instrument}-mp3/{note}.mp3")
def soundfont_note(instrument: str, note: str) -> Response:
    """One note sample, for abcjs.  404 when the sounds have not been fetched."""
    path = soundfonts.sample(instrument, note)
    if not path:
        raise HTTPException(404, "no such sample")
    return FileResponse(path, media_type="audio/mpeg", headers={"Cache-Control": "public, max-age=31536000, immutable"})


@app.get("/api/soundfonts")
def soundfonts_status() -> dict:
    have = soundfonts.installed()
    return {"installed": have, "available": [{"id": key, "name": name} for key, name in soundfonts.SETS.items()],
            # How far each set that is here can play, so the preview can shift a score
            # into it: the sets are not all the same size.
            "ranges": {name: soundfonts.range_of(name) for name in have},
            "megabytes": 7, "ready": bool(have)}


@app.post("/api/soundfonts/{instrument}/download")
async def soundfonts_download(instrument: str) -> dict:
    """Fetch an instrument's samples from their upstream home.  Only when asked."""
    if instrument not in soundfonts.SETS:
        raise HTTPException(404, "no such instrument")
    try:
        fetched = await asyncio.to_thread(soundfonts.download, instrument)
    except Exception as exc:  # noqa: BLE001
        log.warning("Could not fetch the %s samples: %s", instrument, exc)
        raise HTTPException(502, f"could not fetch the sounds ({exc.__class__.__name__}). Check the connection and try again.") from exc
    return {"fetched": fetched, "installed": soundfonts.installed()}


class SoundFontSelectIn(BaseModel):
    filename: str


@app.get("/api/soundfonts/sf2")
def list_soundfonts_sf2() -> dict:
    available = soundfonts.available_sf2()
    selected = soundfonts.get_active_sf2()
    return {
        "soundfonts": available,
        "selected": selected,
        "available": len(available) > 0,
    }


@app.post("/api/soundfonts/sf2/select")
def select_soundfont_sf2(body: SoundFontSelectIn) -> dict:
    soundfonts.set_active_sf2(body.filename)
    return {
        "status": "ok",
        "selected": soundfonts.get_active_sf2(),
    }


class ScoreRenderIn(BaseModel):
    midi_base64: str | None = None
    sf2: str | None = None
    title: str = "score"


@app.post("/api/score/render-sf2")
async def render_score_sf2(body: ScoreRenderIn) -> dict:
    available = soundfonts.available_sf2()
    if not available:
        return {
            "status": "unavailable",
            "detail": "No SoundFont (.sf2) files found in data/models/soundfonts/sf2.",
            "available": [],
        }

    active_sf2 = body.sf2 or soundfonts.get_active_sf2()
    if not active_sf2 or not (soundfonts.sf2_folder() / active_sf2).is_file():
        return {
            "status": "unavailable",
            "detail": f"SoundFont '{active_sf2}' is not available.",
            "available": [s["filename"] for s in available],
        }

    if not body.midi_base64:
        raise HTTPException(400, "No MIDI data provided")

    import base64, hashlib
    try:
        midi_bytes = base64.b64decode(body.midi_base64)
    except Exception as exc:
        raise HTTPException(400, f"Invalid base64 MIDI: {exc}")

    if not midi_bytes:
        raise HTTPException(400, "Empty MIDI data provided")

    content_hash = hashlib.sha256(midi_bytes + active_sf2.encode("utf-8")).hexdigest()[:16]
    out_dir = config.WORK_DIR / "score_renders"
    out_dir.mkdir(parents=True, exist_ok=True)
    flac_path = out_dir / f"{content_hash}.flac"
    midi_path = out_dir / f"{content_hash}.mid"

    if not flac_path.exists() or flac_path.stat().st_size == 0:
        midi_path.write_bytes(midi_bytes)
        try:
            await asyncio.to_thread(soundfonts.render_midi_to_audio, midi_path, flac_path, active_sf2)
        except Exception as exc:
            log.exception("Failed to render score audio with SF2 %s", active_sf2)
            raise HTTPException(500, f"SoundFont synthesis failed: {exc}")

    peaks = library.ensure_peaks(flac_path)
    return {
        "status": "ok",
        "audio_url": f"/api/score/rendered-audio/{content_hash}",
        "peaks_url": f"/api/score/rendered-audio/{content_hash}/peaks",
        "soundfont": active_sf2,
        "key": content_hash,
        "has_peaks": peaks is not None,
    }


@app.get("/api/score/rendered-audio/{key}")
def score_rendered_audio_file(key: str) -> FileResponse:
    if not re.fullmatch(r"[a-f0-9]{16}", key):
        raise HTTPException(400, "invalid key")
    flac_path = config.WORK_DIR / "score_renders" / f"{key}.flac"
    if not flac_path.exists():
        raise HTTPException(404, "rendered audio not found")
    return FileResponse(flac_path, filename=f"score-{key}.flac", media_type="audio/flac")


@app.get("/api/score/rendered-audio/{key}/peaks")
def score_rendered_audio_peaks(key: str) -> dict:
    if not re.fullmatch(r"[a-f0-9]{16}", key):
        raise HTTPException(400, "invalid key")
    flac_path = config.WORK_DIR / "score_renders" / f"{key}.flac"
    if not flac_path.exists():
        raise HTTPException(404, "rendered audio not found")
    peaks = library.ensure_peaks(flac_path)
    if not peaks:
        return {"columns": 128, "peaks": [0.0] * 128, "rms": [0.0] * 128}
    return peaks



class TriesIn(BaseModel):
    mode: Literal["seeds", "planner"] = "seeds"
    count: int = Field(4, ge=1, le=8)                                   # new seeds
    planner: list[float] = Field(default_factory=list, max_length=8)   # planner strengths to try
    max_duration: float | None = Field(None, ge=10, le=900)
    cap_typed: bool | None = None


def _next_try(base: str, space_id: str) -> int:
    """The number after the highest 'try N' this take's title has in its space."""
    pattern = re.compile(re.escape(base) + r" \u00b7 try (\d+)")
    seen = [int(m.group(1)) for r in rows("SELECT title FROM takes WHERE space_id = ? AND title LIKE ?",
                                          (space_id, base.replace("%", "").replace("_", "") + "%"))
            if (m := pattern.fullmatch(r["title"]))]
    return max(seen, default=0) + 1


@app.post("/api/takes/{take_id}/tries")
async def tries(take_id: str, body: TriesIn) -> dict:
    """The same score and words rendered again as several new takes: with new seeds, or,
    for a take with a style LoRA that has a planner half, at other planner strengths with
    its own seed.  Which roll suits a song is heard, not predicted (a seed does not carry
    from one set of words to another, and the best planner strength differs per seed), so
    the takes are made together to be listened to together."""
    _gpu_free_for_rendering()
    take = one("SELECT * FROM takes WHERE id = ?", (take_id,))
    if not take:
        raise HTTPException(404, "no such take")
    _refuse_original(take)
    if not _scoreless(take):
        if not (take["abc"] or "").strip():
            raise HTTPException(400, "this take has no score to render again. Write a plan first.")
        _check_score(take["abc"], take["kind"])
    _checkpoint()
    mother = _holder_of(take)
    base = _base_title(take["title"])
    specs: list[dict] = []
    if body.mode == "planner":
        if not take.get("style_lora"):
            raise HTTPException(400, "this take has no style LoRA, so it has no planner strength to try.")
        if loras.describe(take["style_lora"], loras.folder())["kind"] in ("decoder", "other"):
            raise HTTPException(400, "this LoRA has no planner half, so there is no planner strength to try.")
        own = float(take.get("style_lora_clip") if take.get("style_lora_clip") is not None else 1.0)
        for value in dict.fromkeys(round(float(v), 2) for v in body.planner):
            if not 0.0 <= value <= 3.0:
                raise HTTPException(400, "a planner strength is between 0 and 3.")
            if abs(value - own) >= 0.005:      # the take's own would repeat it exactly
                specs.append({"title": f"{base} \u00b7 planner {value:.2f}", "seed": take["seed"],
                              "sound_seed": take.get("sound_seed"), "style_lora_clip": value})
        if not specs:
            raise HTTPException(400, "pick at least one planner strength other than this take's own.")
    else:
        first = _next_try(base, _home_of(take))
        for n in range(body.count):
            specs.append({"title": f"{base} \u00b7 try {first + n}", "seed": int.from_bytes(os.urandom(4), "big"),
                          "sound_seed": None})
    now = time.time()
    created = []
    for offset, spec in enumerate(specs):
        record = _copy_of(take)
        record.update(id=uuid.uuid4().hex[:12], status="queued", created_at=now + offset * 0.001, parent_id=mother,
                      checkpoint=config.CHECKPOINT, max_duration=body.max_duration or take["max_duration"], **spec)
        if body.cap_typed is not None:
            record["cap_typed"] = 1 if body.cap_typed else 0
        columns = list(record)
        execute(f"INSERT INTO takes({', '.join(columns)}) VALUES({', '.join(':' + c for c in columns)})", record)
        await queue_take("render", record["id"])
        created.append({"id": record["id"], "title": record["title"], "seed": record["seed"],
                        "style_lora_clip": record.get("style_lora_clip")})
    log.info("Queued %d tries (%s) for take '%s' (%s)", len(created), body.mode, take.get("title") or take_id, take_id)
    return {"created": created}


# ---------------------------------------------------------------------- identities
IDENTITY_STEPS = ("vocals_state", "score_state", "lyrics_state", "style_state")
PERSONA_STEPS = IDENTITY_STEPS


def _identity(identity_id: str) -> dict:
    identity = one("SELECT * FROM identities WHERE id = ?", (identity_id,))
    if not identity:
        raise HTTPException(404, "no such identity")
    return identity


_persona = _identity


def _train_sizing(identity_id: str) -> dict:
    """How much of each song a corpus trains on, from the card as it is now (or Settings)."""
    durations = [r["duration"] for r in rows(
        "SELECT duration FROM identity_songs WHERE identity_id = ? AND include = 1", (identity_id,))]
    base = trainsize.for_corpus(durations, ENGINE.gpu())
    chosen = setting_value("training.max_minutes")
    if chosen and chosen != "auto":
        try:
            mins = float(chosen)
            if mins <= 0:
                return {**base, "minutes": 60.0, "reason": "full songs (no length cut, from Settings)"}
            return {**base, "minutes": mins, "reason": f"up to {mins:g} minutes per song (from Settings)"}
        except ValueError:
            pass
    return base


_TRAINING_CUTS: dict[tuple, dict | None] = {}


def _training_cut(song: dict, limit: float) -> dict | None:
    """Where the trainer's length limit (seconds) cuts this song, and the words that stay (#7).  Kept until the
    song's words, score or transcript change: the corpus screen asks it of every song on every poll."""
    if not song.get("stored_path") or not song.get("duration") or song["duration"] <= limit + 1:
        return None
    folder = Path(song["stored_path"]).parent
    marks = []
    for name in ("whisper.json", "score.abc"):
        try:
            marks.append((folder / name).stat().st_mtime_ns)
        except OSError:
            marks.append(None)
    key = (str(folder), *marks, song["duration"], limit, song["lyrics"] or "")
    if key in _TRAINING_CUTS:
        cut = _TRAINING_CUTS[key]
        return dict(cut) if cut else None
    cut = _training_cut_now(folder, song, limit)
    if len(_TRAINING_CUTS) > 4000:
        _TRAINING_CUTS.clear()
    _TRAINING_CUTS[key] = cut
    return dict(cut) if cut else None


def _training_cut_now(folder: Path, song: dict, limit: float) -> dict | None:
    try:
        lines = json.loads((folder / "whisper.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        lines = []
    try:
        abc = (folder / "score.abc").read_text(encoding="utf-8")
    except OSError:
        abc = ""
    return identities.training_cut(lines, identities.score_sections(abc), song["duration"], limit, song["lyrics"] or "")


def _identity_view(identity: dict) -> dict:
    songs = rows("SELECT * FROM identity_songs WHERE identity_id = ? ORDER BY position", (identity["id"],))
    limit = _train_sizing(identity["id"])["minutes"] * 60
    for song in songs:
        try:
            song["lyrics_versions"] = json.loads(song.get("lyrics_versions") or "null")
        except ValueError:
            song["lyrics_versions"] = None
        cut = _training_cut(song, limit) if song["include"] else None
        song["trained_to"] = cut["seconds"] if cut else None
        song["caption"] = identities.caption(identity["trigger_word"], song["description"] or identity["description"],
                                             identity["voice"], song["key"], song["tempo"],
                                             style_hint=song.get("style_hint") or "")
        # Too long to analyse: most likely a whole album, which a cue sheet can split.
        song["too_long"] = identities.too_long(song["duration"])
        if song["too_long"]:
            song["flag"] = song["flag"] or identities.TOO_LONG
            found = identities.cue_for(_song_source(identity, song))
            song["cue"] = {"file": found["cue"], "tracks": len(found["tracks"])} if found else None
        elif song.get("flag") and "longer than" in song["flag"]:
            song["flag"] = None
    chosen = [s for s in songs if s["include"]]
    busy = any(s[f] in ("queued", "running") for s in songs for f in IDENTITY_STEPS)
    return {**identity, "vocalless": identities.vocalless(identity["voice"]), "songs": songs, "busy": busy,
            "working": jobs.identity_working({s["id"] for s in songs}) if busy else None,
            "exporting": EXPORTING.get(identity["id"]),
            "run_all": _run_all_view(identity["id"]),
            "last_run": _last_run(identity),
            # A LoRA already trained under this corpus's name, for the Train window to ask about.
            "previous_lora": _previous_lora(identity),
            # Redraft marks the sections from the words, which needs the external LLM.
            "external_llm": llm.is_external_enabled(),
            "summary": {"songs": len(songs), "included": len(chosen),
                        "minutes": round(sum(s["duration"] or 0 for s in chosen) / 60, 1),
                        "analysed": sum(1 for s in chosen if all(s[f] == "done" for f in IDENTITY_STEPS)),
                        "checked": sum(1 for s in chosen if s["lyrics_checked"])}}


_persona_view = _identity_view


class CheckpointsDeleteIn(BaseModel):
    names: list[str] = Field(min_length=1, max_length=1000)


def _run_label(run: str, base: str, root: Path | None) -> str:
    """This run, with the day it was trained, or a previous one by its date."""
    if not run:
        path = root / f"{base}.safetensors" if root else None
        if path and path.is_file():
            when = time.localtime(path.stat().st_mtime)
            return f"This run · trained {when.tm_mday} {time.strftime('%b', when)}"
        return "This run"
    when = time.strptime(run[:8], "%Y%m%d")
    return f"Previous run · {when.tm_mday} {time.strftime('%b', when)} {when.tm_year}"


@app.get("/api/identities/{identity_id}/checkpoints")
def identity_checkpoints(identity_id: str) -> dict:
    """The checkpoints this corpus's training runs kept, run by run, with their sizes."""
    identity = one("SELECT * FROM identities WHERE id = ?", (identity_id,))
    if not identity:
        raise HTTPException(404, "no such corpus")
    base, root = _checkpoint_base(identity), loras.folder()
    runs: dict[str, dict] = {}
    for item in loras.checkpoints(base, root):
        run = runs.setdefault(item["run"], {"run": item["run"], "label": _run_label(item["run"], base, root),
                                            "checkpoints": []})
        run["checkpoints"].append(item)
    return {"base": base, "visible": root is not None, "runs": list(runs.values())}


@app.post("/api/identities/{identity_id}/checkpoints/delete")
async def delete_identity_checkpoints(identity_id: str, body: CheckpointsDeleteIn) -> dict:
    """Delete some of this corpus's checkpoints.  Only its own step files: never a
    finished LoRA, and never another corpus's, whatever names are sent."""
    identity = one("SELECT * FROM identities WHERE id = ?", (identity_id,))
    if not identity:
        raise HTTPException(404, "no such corpus")
    active = _training_run()
    if active and active["identity_id"] == identity_id:
        raise HTTPException(409, "this corpus is training. Delete its checkpoints when it has finished.")
    root = loras.folder()
    own = {item["name"]: item for item in loras.checkpoints(_checkpoint_base(identity), root)}
    unknown = [name for name in body.names if name not in own]
    if unknown:
        raise HTTPException(400, f"not a checkpoint of this corpus: {unknown[0]}")
    freed = 0
    try:
        for name in dict.fromkeys(body.names):
            await asyncio.to_thread(loras.remove, name, root)
            freed += own[name]["bytes"]
    except (OSError, ValueError) as exc:
        raise HTTPException(500, f"could not delete a checkpoint: {exc}")
    finally:
        try:
            await ENGINE.refresh_options()
        except Exception as exc:  # noqa: BLE001
            log.warning("the engine's list was not re-read: %s", exc)
    log.info("deleted %d checkpoints of corpus '%s' (%.1f GB)", len(set(body.names)), identity["name"], freed / 1e9)
    return {"deleted": len(set(body.names)), "bytes": freed}


def _previous_lora(identity: dict) -> dict | None:
    base = _lora_base(identity)
    found = loras.previous_run(base, loras.folder())
    return {**found, "name": base, "keep_as": f"{identity['name']} · {found['day']} (previous)"} if found else None


def _song_source(identity: dict, song: dict) -> Path:
    """Where a corpus song is read from: its folder, or the corpus's own tracks folder
    for a track cut from an album (stored by its full path)."""
    return Path(identity["folder"]) / song["file"]


def _clean_trigger(word: str) -> str:
    word = re.sub(r"[^a-z0-9]", "", word.lower())
    if len(word) < 2:
        raise HTTPException(400, "the trigger word needs at least two letters or digits")
    return word


@app.get("/api/import/browse")
def import_browse(path: str | None = None) -> dict:
    try:
        return identities.browse(path)
    except ValueError as exc:
        raise HTTPException(400, str(exc)) from exc


class ReclaimIn(BaseModel):
    ids: list[str] = Field(max_length=200)


def _storage_busy() -> storage.Busy:
    return storage.Busy(exporting=set(EXPORTING))


@app.get("/api/storage")
async def storage_report() -> dict:
    """Where the space is and what can be given back, measured now.  A big library takes a few seconds."""
    return await asyncio.to_thread(storage.scan, _storage_busy(), _checkpoint_base)


@app.post("/api/storage/reclaim")
async def storage_reclaim(body: ReclaimIn) -> dict:
    """Remove the named items from the Storage window, and say how much came back."""
    result = await asyncio.to_thread(storage.reclaim, body.ids, _storage_busy(), _checkpoint_base)
    if any(r["id"].startswith("checkpoints:") for r in result["removed"]):
        try:
            await ENGINE.refresh_options()     # the Style LoRA list follows the files
        except Exception as exc:  # noqa: BLE001
            log.warning("the engine's list was not re-read: %s", exc)
    return result


class FilmRef(BaseModel):
    take: str
    name: str
    id: str = ""


class FilmsIn(BaseModel):
    films: list[FilmRef] = Field(max_length=2000)
    shots: bool = False          # only the shots they were made from


@app.post("/api/storage/videos")
async def storage_remove_videos(body: FilmsIn) -> dict:
    """Remove these music videos, or only their shots, and say how much came back."""
    return await asyncio.to_thread(storage.remove_videos, [f.model_dump() for f in body.films], body.shots)


@app.get("/api/storage/compress-vocals")
def storage_compress_state() -> dict:
    return storage.compress_state()


@app.post("/api/storage/compress-vocals")
async def storage_compress_start() -> dict:
    """Convert the corpus vocals that are still WAV to FLAC, in the background."""
    why = _storage_busy().anywhere()
    if why:
        raise HTTPException(409, f"Not now: {why}.")
    if storage.begin_compress():
        asyncio.create_task(asyncio.to_thread(storage.compress_vocals))
    return storage.compress_state()


@app.post("/api/storage/compress-vocals/stop")
def storage_compress_stop() -> dict:
    storage.stop_compress()
    return storage.compress_state()


@app.post("/api/engine/reload-options")
async def reload_engine_options() -> dict:
    """Read the engine's lists again, for a model file that changed by hand."""
    try:
        await ENGINE.refresh_options()
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(503, f"the engine did not answer: {exc}")
    options = ENGINE.options or {}
    return {"checkpoints": len(options.get("checkpoints") or []),
            "loras": len(options.get("loras") or [])}


@app.post("/api/engine/free")
async def free_engine() -> dict:
    """Unload every model the engine holds, returning refreshed GPU stats."""
    if CURRENT.get("kind"):
        return {"ok": False, "busy": True, "gpu": ENGINE.gpu() if ENGINE.online else None}
    await ENGINE.free()
    return {"ok": True, "busy": False, "gpu": ENGINE.gpu() if ENGINE.online else None}


@app.get("/api/identities")
@app.get("/api/personas", include_in_schema=False)
def list_identities() -> list[dict]:
    """The corpora, each with how far its preparation has got (`progress`), so the top bar's badge and the corpus
    cards need this one call: they used to fetch every corpus whole, all its songs, every half minute."""
    steps = IDENTITY_STEPS
    settled = " AND ".join(f"s.{f} IN ('done', 'failed')" for f in steps)
    failed = " OR ".join(f"s.{f} = 'failed'" for f in steps)
    started = " OR ".join(f"COALESCE(s.{f}, 'none') != 'none'" for f in steps)
    active = " OR ".join(f"s.{f} IN ('queued', 'running')" for f in steps)
    found = rows(f"""SELECT i.id, i.name, i.trigger_word, i.voice, i.lora, i.created_at, i.exported_at,
                          COUNT(s.id) AS songs, SUM(s.include) AS included,
                          SUM(CASE WHEN s.include = 1 AND {settled} THEN 1 ELSE 0 END) AS p_done,
                          SUM(CASE WHEN s.include = 1 AND ({settled}) AND ({failed}) THEN 1 ELSE 0 END) AS p_failed,
                          MAX(CASE WHEN s.include = 1 AND ({started}) THEN 1 ELSE 0 END) AS p_started,
                          MAX(CASE WHEN {active} THEN 1 ELSE 0 END) AS p_busy
                   FROM identities i LEFT JOIN identity_songs s ON s.identity_id = i.id
                   GROUP BY i.id ORDER BY i.created_at DESC""")
    for item in found:
        item["progress"] = {"done": item.pop("p_done") or 0, "total": item["included"] or 0,
                            "failed": item.pop("p_failed") or 0, "started": bool(item.pop("p_started")),
                            "busy": bool(item.pop("p_busy"))}
    return found


list_personas = list_identities


@app.post("/api/identities")
@app.post("/api/personas", include_in_schema=False)
async def create_identity(body: IdentityIn) -> dict:
    """Scan a folder of one singer's songs.  The folder is only read."""
    if not body.consent:
        raise HTTPException(400, "confirm that the voice is yours, or that the singer has given permission")
    folder = Path(body.folder)
    try:
        found = await asyncio.to_thread(identities.scan, folder)
    except ValueError as exc:
        raise HTTPException(400, str(exc)) from exc
    if not found:
        raise HTTPException(400, "there are no songs in that folder")
    identity_id = uuid.uuid4().hex[:12]
    execute("""INSERT INTO identities(id, name, trigger_word, description, voice, folder, consent, created_at, lora)
               VALUES(?, ?, ?, ?, ?, ?, 1, ?, ?)""",
            (identity_id, body.name.strip(), _clean_trigger(body.trigger_word), body.description.strip(),
             body.voice.strip().lower(), str(folder), time.time(), (body.lora or "").strip() or None))
    for position, song in enumerate(found):
        execute("""INSERT INTO identity_songs(id, identity_id, file, title, sha256, duration, bit_rate, include, flag, position)
                   VALUES(?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (uuid.uuid4().hex[:12], identity_id, song["file"], song["title"], song["sha256"], song["duration"],
                 song["bit_rate"], 1 if song["include"] else 0, song["flag"], position))
    if ENGINE.online and not CURRENT.get("kind"):
        with contextlib.suppress(Exception):
            await ENGINE.free()
    return _identity_view(_identity(identity_id))


create_persona = create_identity


@app.get("/api/identities/{identity_id}")
@app.get("/api/personas/{identity_id}", include_in_schema=False)
def get_identity(identity_id: str) -> dict:
    return _identity_view(_identity(identity_id))


get_persona = get_identity


@app.put("/api/identities/{identity_id}")
@app.put("/api/personas/{identity_id}", include_in_schema=False)
def edit_identity(identity_id: str, body: IdentityEdit) -> dict:
    _identity(identity_id)
    changes = {k: v.strip() for k, v in body.model_dump().items() if v is not None}
    if "trigger_word" in changes:
        changes["trigger_word"] = _clean_trigger(changes["trigger_word"])
    if "voice" in changes:
        changes["voice"] = changes["voice"].lower()
    was = identities.vocalless(_identity(identity_id)["voice"])
    if changes:
        execute(f"UPDATE identities SET {', '.join(f'{k} = ?' for k in changes)} WHERE id = ?", (*changes.values(), identity_id))
    if "voice" in changes and identities.vocalless(changes["voice"]) != was:
        _voice_kind_changed(identity_id, now_vocalless=not was)
    return _identity_view(_identity(identity_id))


def _voice_kind_changed(identity_id: str, now_vocalless: bool) -> None:
    """Songs analysed under the other kind of corpus: to no vocals, their lyrics become the score's
    section tags; from it, they have no words yet and the next analysis hears them."""
    for song in rows("SELECT * FROM identity_songs WHERE identity_id = ?", (identity_id,)):
        if song["lyrics_state"] in ("queued", "running"):
            continue
        if now_vocalless:
            if song["stored_path"] and song["score_state"] in ("done", "failed"):
                jobs.set_song(song["id"], lyrics_checked=0)
                jobs.maybe_draft(song["id"])
        else:
            folder = Path(song["stored_path"]).parent if song["stored_path"] else None
            if not folder or not (folder / "whisper.json").exists():
                jobs.set_song(song["id"], lyrics="", lyrics_checked=0, lyrics_state="none",
                              **({"vocals_state": "none"} if not (folder and identities.vocals_file(folder)) else {}))


edit_persona = edit_identity


@app.delete("/api/identities/{identity_id}")
@app.delete("/api/personas/{identity_id}", include_in_schema=False)
async def delete_identity(identity_id: str) -> dict:
    """Removes the identity and its copies in the library.  The original folder is untouched."""
    _identity(identity_id)
    await jobs.stop_identity_analysis(identity_id)
    execute("DELETE FROM identity_songs WHERE identity_id = ?", (identity_id,))
    execute("DELETE FROM identities WHERE id = ?", (identity_id,))
    await asyncio.to_thread(remove_tree, config.DATA_DIR / "identities" / identity_id)
    return {"deleted": True}


delete_persona = delete_identity


@app.put("/api/identities/{identity_id}/songs/{song_id}")
@app.put("/api/personas/{identity_id}/songs/{song_id}", include_in_schema=False)
def edit_identity_song(identity_id: str, song_id: str, body: IdentitySongEdit) -> dict:
    song = one("SELECT * FROM identity_songs WHERE id = ? AND identity_id = ?", (song_id, identity_id))
    if not song:
        raise HTTPException(404, "no such song")
    changes = {}
    if body.include and identities.too_long(song["duration"]):
        raise HTTPException(400, f"this recording is {identities.TOO_LONG}: split it into tracks first")
    if body.include is not None:
        changes["include"] = 1 if body.include else 0
    if body.lyrics is not None:
        changes["lyrics"] = body.lyrics.replace("\r\n", "\n")
    if body.lyrics_checked is not None:
        changes["lyrics_checked"] = 1 if body.lyrics_checked else 0
    if body.description is not None:
        changes["description"] = " ".join(body.description.split())
    if body.style_hint is not None:
        changes["style_hint"] = " ".join(body.style_hint.split())[:300]
    if changes:
        jobs.set_song(song_id, **changes)
        if "lyrics" in changes:
            jobs.remember_in_use(song_id, changes["lyrics"])
    return one("SELECT * FROM identity_songs WHERE id = ?", (song_id,))


edit_persona_song = edit_identity_song


@app.post("/api/identities/{identity_id}/songs/{song_id}/style")
@app.post("/api/personas/{identity_id}/songs/{song_id}/style", include_in_schema=False)
async def regenerate_song_style(identity_id: str, song_id: str) -> dict:
    """Queue or run style analysis for a single song."""
    song = one("SELECT * FROM identity_songs WHERE id = ? AND identity_id = ?", (song_id, identity_id))
    if not song:
        raise HTTPException(404, "no such song")
    jobs.set_song(song_id, style_state="queued", error=None)
    await QUEUE.put({"kind": "identity_style", "id": song_id})
    log.info("Queued style analysis for corpus song '%s' (%s)", song.get("title") or song_id, song_id)
    return {"queued": True, "song_id": song_id}


@app.post("/api/identities/{identity_id}/analyse")
@app.post("/api/personas/{identity_id}/analyse", include_in_schema=False)
async def analyse_identity(identity_id: str, step: str | None = None, force: bool = False) -> dict:
    """Queue every step not yet done for each included song.  Safe to press again:
    finished steps are kept, failed ones are tried again.

    - step="style": re-queues style analysis for all included songs with the latest prompts.
    - step="all" or force=True: re-queues all steps from scratch.
    """
    identity = _identity(identity_id)
    queued = 0
    songs = rows("SELECT * FROM identity_songs WHERE identity_id = ? AND include = 1 ORDER BY position", (identity_id,))

    if step == "style":
        for song in songs:
            if identities.too_long(song["duration"]):
                continue
            jobs.set_song(song["id"], style_state="queued", error=None)
            await QUEUE.put({"kind": "identity_style", "id": song["id"]})
            queued += 1
        log.info("Queued style analysis for corpus '%s' (%d jobs queued)", identity.get("name") or identity_id, queued)
        return {"queued": queued}

    if step == "all" or force:
        for song in songs:
            if identities.too_long(song["duration"]):
                continue
            jobs.set_song(song["id"], vocals_state="queued", lyrics_state="queued",
                          score_state="queued", style_state="queued", error=None)
            await jobs.IDENTITY_QUEUE.put({"id": song["id"]})
            queued += 1
            await QUEUE.put({"kind": "identity_score", "id": song["id"]})
            queued += 1
            await QUEUE.put({"kind": "identity_style", "id": song["id"]})
            queued += 1
        log.info("Queued full re-analysis for corpus '%s' (%d jobs queued)", identity.get("name") or identity_id, queued)
        return {"queued": queued}

    for song in songs:
        if identities.too_long(song["duration"]):
            continue
        cpu = {f: "queued" for f in ("vocals_state", "lyrics_state") if song[f] in ("none", "failed")}
        if cpu:
            jobs.set_song(song["id"], **cpu, error=None)
            await jobs.IDENTITY_QUEUE.put({"id": song["id"]})
            queued += 1
        if song["vocals_state"] == "done":
            for kind, field in jobs.IDENTITY_FIELDS.items():
                if song[field] in ("none", "failed") and kind.startswith("identity_"):
                    jobs.set_song(song["id"], **{field: "queued"}, error=None)
                    await QUEUE.put({"kind": kind, "id": song["id"]})
                    queued += 1
    if queued == 0 and songs and all(all(s[f] == "done" for f in IDENTITY_STEPS) for s in songs):
        for song in songs:
            if identities.too_long(song["duration"]):
                continue
            jobs.set_song(song["id"], style_state="queued", error=None)
            await QUEUE.put({"kind": "identity_style", "id": song["id"]})
            queued += 1
        log.info("Corpus '%s' was already fully analysed: queued style re-analysis (%d jobs queued)",
                 identity.get("name") or identity_id, queued)
        return {"queued": queued}
    log.info("Queued analysis for corpus '%s' (%d jobs queued)", identity.get("name") or identity_id, queued)
    return {"queued": queued}


analyse_persona = analyse_identity


@app.post("/api/identities/{identity_id}/songs/{song_id}/lyrics/redraft")
async def redraft_identity_lyrics(identity_id: str, song_id: str) -> dict:
    """Draft a song's lyrics again from the lines already heard, with the sections
    marked by the external LLM: the same words, without running Whisper again.
    Replaces what is there, checked or not: it is asked for by hand."""
    song = one("SELECT * FROM identity_songs WHERE id = ? AND identity_id = ?", (song_id, identity_id))
    if not song:
        raise HTTPException(404, "no such song")
    heard = Path(song["stored_path"]).parent / "whisper.json" if song["stored_path"] else None
    if not heard or not heard.exists():
        raise HTTPException(400, "the lyrics have not been heard yet. Press Analyse.")
    if not llm.is_external_enabled():
        raise HTTPException(400, "redrafting marks the sections with the external LLM, which is not set in Settings")
    if song["lyrics_state"] in ("queued", "running"):
        raise HTTPException(409, "the lyrics are being drafted already")
    jobs.set_song(song_id, lyrics_checked=0, error=None)
    jobs.maybe_draft(song_id)
    log.info("Redrafting the lyrics of corpus song '%s'", song.get("title") or song_id)
    return {"lyrics_state": one("SELECT lyrics_state FROM identity_songs WHERE id = ?", (song_id,))["lyrics_state"]}


class LyricsSourceIn(BaseModel):
    source: Literal["llm", "whisper"]


@app.post("/api/identities/{identity_id}/songs/{song_id}/lyrics/source")
async def choose_lyrics_source(identity_id: str, song_id: str, body: LyricsSourceIn) -> dict:
    """Make one version of a song's words the one in use: the external model's, or Whisper's.
    Both were kept when the song was analysed.  The words in the box are drafted again from the
    chosen lines, replacing what is there, checked or not: it is asked for by hand."""
    song = one("SELECT * FROM identity_songs WHERE id = ? AND identity_id = ?", (song_id, identity_id))
    if not song:
        raise HTTPException(404, "no such song")
    if not song["stored_path"]:
        raise HTTPException(400, "the lyrics have not been heard yet. Press Analyse.")
    folder = Path(song["stored_path"]).parent
    chosen = folder / ("lyrics-llm.json" if body.source == "llm" else "lyrics-whisper.json")
    if not chosen.exists():
        raise HTTPException(400, "that version of the words was not kept for this song")
    if song["lyrics_state"] in ("queued", "running"):
        raise HTTPException(409, "the lyrics are being drafted already")
    try:
        versions = json.loads(song.get("lyrics_versions") or "null") or {}
    except ValueError:
        versions = {}
    # What is in the box belongs to the version being left, with its checked tick: coming back to it restores both.
    leaving = versions.get("active")
    if leaving in ("llm", "whisper") and isinstance(versions.get(leaving), dict) and (song["lyrics"] or "").strip():
        jobs.remember_words(song, leaving, song["lyrics"])
        versions[leaving]["checked"] = 1 if song["lyrics_checked"] else 0
    kept = jobs.remembered_words(song, body.source)
    versions["active"] = body.source
    await asyncio.to_thread(shutil.copyfile, chosen, folder / "whisper.json")
    name = "external model's" if body.source == "llm" else "Whisper"
    if kept is not None:
        # Drafted before: its words come straight back, with no new draft and no call to the model.
        checked = 1 if (versions.get(body.source) or {}).get("checked") else 0
        jobs.set_song(song_id, lyrics_versions=json.dumps(versions), lyrics=kept, lyrics_state="done",
                      lyrics_checked=checked, error=None)
        log.info("Corpus song '%s': the %s version of the words is back in use, as it was left", song.get("title") or song_id, name)
        return {"active": body.source, "lyrics_state": "done", "restored": True, "lyrics": kept, "checked": bool(checked)}
    jobs.set_song(song_id, lyrics_versions=json.dumps(versions), lyrics_checked=0, error=None)
    jobs.maybe_draft(song_id)
    log.info("Corpus song '%s': the %s version of the words is in use", song.get("title") or song_id, name)
    return {"active": body.source, "restored": False,
            "lyrics_state": one("SELECT lyrics_state FROM identity_songs WHERE id = ?", (song_id,))["lyrics_state"]}


@app.post("/api/identities/{identity_id}/stop")
async def stop_identity(identity_id: str) -> dict:
    """Stop the corpus's analysis, waiting and running, on both lanes.  Finished
    steps are kept, so Analyse carries on from where it stopped."""
    identity = _identity(identity_id)
    # Run all would otherwise take the stop for the end of the analysis, and export.
    await _end_run_all(identity_id, "stopped")
    stopped = await jobs.stop_identity_analysis(identity_id)
    log.info("Stopped the analysis of corpus '%s' (%d songs)", identity.get("name") or identity_id, stopped)
    return {"stopped": stopped}


@app.post("/api/identities/{identity_id}/songs/{song_id}/split")
async def split_identity_song(identity_id: str, song_id: str) -> dict:
    """Cut an album in one file into its tracks, by the cue sheet beside it, and put
    the tracks in the corpus in its place.  The corpus folder is only read: the tracks
    go in the corpus's own folder, and the album's copy in the library is removed."""
    identity = _identity(identity_id)
    song = one("SELECT * FROM identity_songs WHERE id = ? AND identity_id = ?", (song_id, identity_id))
    if not song:
        raise HTTPException(404, "no such song")
    source = _song_source(identity, song)
    if not identities.allowed(source) or not source.is_file():
        raise HTTPException(400, "the recording is no longer in its folder")
    found = identities.cue_for(source)
    if not found:
        raise HTTPException(400, "there is no cue sheet beside this recording that lists its tracks")
    await jobs.stop_song_analysis(song_id)
    dest = identities.tracks_dir(identity_id) / f"{slugify(song['title'])}-{song_id}"
    log.info("Splitting '%s' into %d tracks by %s", song["file"], len(found["tracks"]), found["cue"])
    try:
        tracks = await asyncio.to_thread(identities.split_album, source, found["tracks"], dest)
        described = await asyncio.to_thread(lambda: [
            {**t, **identities.probe(t["path"]), "sha256": identities.sha256(t["path"])} for t in tracks])
    except (subprocess.SubprocessError, OSError) as exc:
        await asyncio.to_thread(remove_tree, dest)
        raise HTTPException(500, f"could not split the recording: {exc}") from exc
    new_rows = []
    for track in described:
        flag = None
        if identities.OTHER_SINGER.search(track["title"]):
            flag = "the title names another singer"
        elif track["duration"] and track["duration"] < identities.MIN_SECONDS:
            flag = f"shorter than {identities.MIN_SECONDS} seconds"
        elif identities.too_long(track["duration"]):
            flag = identities.TOO_LONG
        new_rows.append({"id": uuid.uuid4().hex[:12], "file": str(track["path"]), "title": track["title"],
                         "sha256": track["sha256"], "duration": round(track["duration"], 1),
                         "bit_rate": track["bit_rate"], "include": 0 if flag else 1, "flag": flag})
    # The tracks take the album's place in the list.
    order = []
    for other in rows("SELECT id FROM identity_songs WHERE identity_id = ? ORDER BY position", (identity_id,)):
        order.extend([r["id"] for r in new_rows] if other["id"] == song_id else [other["id"]])
    for row in new_rows:
        execute("""INSERT INTO identity_songs(id, identity_id, file, title, sha256, duration, bit_rate, include, flag, position)
                   VALUES(:id, :identity_id, :file, :title, :sha256, :duration, :bit_rate, :include, :flag, 0)""",
                {**row, "identity_id": identity_id})
    execute("DELETE FROM identity_songs WHERE id = ?", (song_id,))
    for position, sid in enumerate(order):
        execute("UPDATE identity_songs SET position = ? WHERE id = ?", (position, sid))
    await asyncio.to_thread(remove_tree, identities.song_dir(identity_id, song))
    log.info("Split '%s' into %d tracks for corpus '%s'", song["file"], len(new_rows), identity.get("name") or identity_id)
    return _identity_view(_identity(identity_id))


@app.get("/api/identities/{identity_id}/songs/{song_id}/audio")
@app.get("/api/personas/{identity_id}/songs/{song_id}/audio", include_in_schema=False)
def identity_song_audio(identity_id: str, song_id: str, which: str = "original") -> FileResponse:
    song = one("SELECT * FROM identity_songs WHERE id = ? AND identity_id = ?", (song_id, identity_id))
    if not song or not song["stored_path"]:
        raise HTTPException(404, "this song has not been copied in yet. Press Analyse.")
    path = Path(song["stored_path"]) if which == "original" else identities.vocals_file(Path(song["stored_path"]).parent)
    if not path or not path.is_file() or not inside(path, config.DATA_DIR):
        raise HTTPException(404, "not there yet")
    return FileResponse(path)


persona_song_audio = identity_song_audio


async def _stage_lora_uploads(files: list[UploadFile]) -> list[tuple[Path, str]]:
    """Save 1 or 2 uploaded LoRA files to WORK_DIR, cleaning up on any failure."""
    if not files:
        raise HTTPException(400, "empty upload")
    if len(files) > 2:
        raise HTTPException(400, "Select one LoRA file (or zip), or one AR (planner) and one NAR (sound) .safetensors file to merge.")
    staged: list[tuple[Path, str]] = []
    try:
        for upload in files:
            try:
                _digest, tmp, size = await asyncio.to_thread(_store_upload, upload.file)
            except TooLarge:
                raise HTTPException(413, f"That file is larger than {config.MAX_UPLOAD_MB} MB.")
            if not size:
                tmp.unlink(missing_ok=True)
                raise HTTPException(400, "empty upload")
            staged.append((tmp, upload.filename or "lora.safetensors"))
    except BaseException:
        for tmp, _ in staged:
            tmp.unlink(missing_ok=True)
        raise
    return staged


@app.post("/api/identities/{identity_id}/lora")
async def install_identity_lora(
    identity_id: str,
    file: list[UploadFile] = File(...),
    name: str = Form("", max_length=80),
    trigger: str = Form("", max_length=40),
) -> dict:
    """Take a LoRA trained from this corpus (or a split AR + NAR pair) and put it where the engine will find it.

    The app prepares the training set and cannot train, so the file arrives from a
    trainer: here, in ComfyUI, or anywhere else.  It is placed in models/loras with a
    note beside it, the corpus records it, and the engine is asked to look again so
    the picker offers it at once."""
    identity = _identity(identity_id)
    staged = await _stage_lora_uploads(file)
    wanted = name.strip() or (
        loras._merged_stem(staged[0][1], staged[1][1]) if len(staged) == 2 else Path(staged[0][1]).stem
    )
    try:
        result = await asyncio.to_thread(
            loras.install_files, staged, wanted, (trigger.strip() or identity["trigger_word"]), identity["name"]
        )
    except ValueError as exc:
        raise HTTPException(400, str(exc))
    except OSError as exc:
        raise HTTPException(500, f"could not write the LoRA: {exc}")
    finally:
        for tmp, _ in staged:
            tmp.unlink(missing_ok=True)
    execute("UPDATE identities SET lora = ? WHERE id = ?", (result["name"], identity_id))
    try:
        await ENGINE.refresh_options()
    except Exception as exc:  # noqa: BLE001
        log.warning("the engine's list was not re-read: %s", exc)
    return result


def _lora_file(name: str) -> Path:
    """A LoRA in the engine's folder, by its file name and nothing else."""
    root = loras.folder()
    if not root or Path(name).name != name or not name.endswith(".safetensors"):
        raise HTTPException(404, "no such LoRA")
    path = root / name
    if not path.is_file():
        raise HTTPException(404, "no such LoRA")
    return path


@app.get("/api/loras/{name}/download")
async def download_lora(name: str) -> FileResponse:
    """The LoRA and its note in one zip, for someone else's app.  A LoRA trained from a
    corpus has its learned styles written into the note, so its chips travel with it."""
    path = _lora_file(name)
    corpus_styles = _lora_corpus_styles()
    styles = corpus_styles.get(name) or corpus_styles.get(loras.run_lora(name)) or loras.note_for(path).get("styles") or []
    config.WORK_DIR.mkdir(parents=True, exist_ok=True)
    archive = config.WORK_DIR / f"lora-{uuid.uuid4().hex[:8]}.zip"
    await asyncio.to_thread(loras.bundle, path, styles, archive)
    return FileResponse(archive, media_type="application/zip", filename=f"{path.stem}.zip",
                        background=BackgroundTask(archive.unlink, missing_ok=True))


@app.delete("/api/loras/{name}")
async def delete_lora(name: str) -> dict:
    """Remove a LoRA from the engine's folder, with its note and its group line."""
    path = _lora_file(name)
    try:
        gone = await asyncio.to_thread(loras.remove, path.name)
    except (OSError, ValueError) as exc:
        raise HTTPException(500, f"could not delete the LoRA: {exc}")
    # A corpus that made it no longer has a file to point at.
    execute("UPDATE identities SET lora = NULL WHERE lora = ?", (name,))
    try:
        await ENGINE.refresh_options()
    except Exception as exc:  # noqa: BLE001
        log.warning("the engine's list was not re-read: %s", exc)
    return {"deleted": gone}


class StrengthsIn(BaseModel):
    planner: float | None = Field(None, ge=0.0, le=3.0)
    sound: float | None = Field(None, ge=0.0, le=3.0)


@app.put("/api/loras/{name}/strengths")
def lora_strengths(name: str, body: StrengthsIn) -> dict:
    """The strengths this LoRA starts at when chosen.  Both empty clears them."""
    path = _lora_file(name)
    if (body.planner is None) != (body.sound is None):
        raise HTTPException(400, "give both strengths, or neither to clear them")
    try:
        loras.set_strengths(path, body.planner, body.sound)
    except OSError as exc:
        raise HTTPException(500, f"could not write the LoRA's note: {exc}")
    return {"name": name, "strengths": loras.note_for(path).get("strengths")}


@app.post("/api/loras/install")
async def install_shared_lora(file: list[UploadFile] = File(...)) -> dict:
    """A LoRA from someone else: a Download zip, a bare .safetensors file, or a split AR + NAR pair."""
    staged = await _stage_lora_uploads(file)
    try:
        result = await asyncio.to_thread(loras.install_shared_files, staged)
    except ValueError as exc:
        raise HTTPException(400, str(exc))
    except OSError as exc:
        raise HTTPException(500, f"could not write the LoRA: {exc}")
    finally:
        for tmp, _ in staged:
            tmp.unlink(missing_ok=True)
    try:
        await ENGINE.refresh_options()
    except Exception as exc:  # noqa: BLE001
        log.warning("the engine's list was not re-read: %s", exc)
    return result


_LORA_URL_JOBS: dict[str, dict] = {}


class LoraUrlIn(BaseModel):
    url: str = Field(..., min_length=1, max_length=2000)


class LoraUrlFileIn(BaseModel):
    url: str = Field(..., min_length=1, max_length=2000)
    name: str | None = Field(None, max_length=200)
    bytes: int = Field(0, ge=0)


class LoraUrlInstallIn(BaseModel):
    files: list[LoraUrlFileIn] = Field(..., min_length=1, max_length=2)
    note: str | None = Field(None, max_length=20_000)
    note_url: str | None = Field(None, max_length=2000)
    adapter_config_url: str | None = Field(None, max_length=2000)


@app.post("/api/loras/inspect-url")
async def inspect_lora_url(body: LoraUrlIn) -> dict:
    """Inspect a Hugging Face repository/file URL or direct LoRA URL for installable LoRA items."""
    try:
        return await lora_url.discover(body.url, root=loras.folder())
    except ValueError as exc:
        raise HTTPException(400, str(exc))
    except httpx.HTTPError as exc:
        raise HTTPException(502, f"Could not reach that URL: {exc}")


@app.post("/api/loras/install-url")
async def install_lora_from_url(body: LoraUrlInstallIn) -> dict:
    """Download, convert, and (for split AR + NAR pairs) merge a LoRA from a public URL in the background."""
    file_dicts = [{"url": f.url.strip(), "name": f.name, "bytes": f.bytes} for f in body.files]
    try:
        for f in file_dicts:
            lora_url.validate_public_url(f["url"])
            target_name = str(f.get("name") or Path(urlsplit(f["url"]).path).name or "")
            if not target_name.lower().endswith((".safetensors", ".zip")):
                raise ValueError("Enter a Hugging Face repository URL, or a direct link to a .safetensors or .zip LoRA file.")
        if len(file_dicts) == 2 and any(str(f.get("name") or f["url"]).lower().endswith(".zip") for f in file_dicts):
            raise ValueError("Select one LoRA file (or zip), or one AR (planner) and one NAR (sound) .safetensors file to merge.")
        if body.note_url:
            lora_url.validate_public_url(body.note_url.strip())
        if body.adapter_config_url:
            lora_url.validate_public_url(body.adapter_config_url.strip())
    except ValueError as exc:
        raise HTTPException(400, str(exc))

    now = time.time()
    for old_token, old in list(_LORA_URL_JOBS.items()):
        if now - old["created"] > DOWNLOAD_KEEP:
            _LORA_URL_JOBS.pop(old_token, None)

    token = uuid.uuid4().hex
    entry: dict[str, Any] = {
        "state": "downloading",
        "file_index": 1,
        "file_count": len(file_dicts),
        "downloaded": 0,
        "total": sum(f["bytes"] for f in file_dicts),
        "result": None,
        "error": None,
        "created": now,
    }
    _LORA_URL_JOBS[token] = entry

    def progress(state: str, idx: int, count: int, downloaded: int, total: int) -> None:
        entry.update(state=state, file_index=idx, file_count=count, downloaded=downloaded, total=total)

    async def run() -> None:
        try:
            result = await lora_url.download_and_install(
                file_dicts,
                note=body.note,
                note_url=body.note_url.strip() if body.note_url else None,
                adapter_config_url=body.adapter_config_url.strip() if body.adapter_config_url else None,
                progress=progress,
            )
            try:
                await ENGINE.refresh_options()
            except Exception as exc:  # noqa: BLE001
                log.warning("the engine's list was not re-read: %s", exc)
            entry.update(state="done", result=result)
        except ValueError as exc:
            entry.update(state="failed", error=str(exc))
        except httpx.HTTPError as exc:
            entry.update(state="failed", error=f"Could not reach that URL: {exc}")
        except OSError as exc:
            entry.update(state="failed", error=f"could not write the LoRA: {exc}")

    asyncio.create_task(run())
    return {"token": token}


@app.get("/api/loras/install-url/{token}")
def lora_url_install_state(token: str) -> dict:
    """Progress and outcome of a background URL LoRA install."""
    entry = _LORA_URL_JOBS.get(token)
    if not entry:
        raise HTTPException(404, "no such download")
    return {
        "state": entry["state"],
        "file_index": entry["file_index"],
        "file_count": entry["file_count"],
        "downloaded": entry["downloaded"],
        "total": entry["total"],
        "result": entry["result"],
        "error": entry["error"],
    }


def _training_run() -> dict | None:
    """The LoRA being trained, if there is one: it holds the whole GPU."""
    return one("SELECT * FROM lora_runs WHERE state IN ('queued', 'running') ORDER BY started_at IS NULL, started_at DESC LIMIT 1")


def _engine_free_for_training() -> None:
    """Refuse to start training when the card is already in use."""
    busy = CURRENT.get("kind")
    if busy:
        raise HTTPException(409, f"The engine is busy with a {busy}. Wait for it to finish.")
    waiting = one("SELECT COUNT(*) AS n FROM takes WHERE status IN ('queued', 'running')")["n"]
    if waiting:
        raise HTTPException(409, "Something is already queued for the engine. Wait for it, or stop it.")


def _gpu_free_for_rendering() -> None:
    """Refuse to start a render while a LoRA is training.  The two cannot share the
    card: training was measured at 12.5 GB of 16, and a render on top would fail."""
    run = _training_run()
    if run:
        raise HTTPException(409, "A LoRA is training, and it has the GPU until it finishes. "
                                 "Stop it first if you need the engine.")


class TrainIn(BaseModel):
    steps: int | None = Field(None, ge=50, le=50000)
    rank: int | None = Field(None, ge=4, le=128)
    # What to do with the LoRA a previous run left under the same name.
    previous: Literal["keep", "delete"] | None = None


def _lora_base(identity: dict) -> str:
    """The name a corpus's LoRA is trained under: the corpus name, made safe."""
    name = re.sub(r"[^a-z0-9]+", "_", (identity["name"] or "corpus").lower()).strip("_")[:40] or "corpus"
    return f"{name}_lora"


def _checkpoint_base(identity: dict) -> str:
    """The name a corpus's checkpoints are filed under: its LoRA's own, where it has one. A LoRA trained before a
    corpus was renamed, or named for its trigger, keeps the name it was trained under (floyd_lora for a corpus now
    called something else), and its checkpoints with it; the corpus name made safe is only the name of the next run."""
    lora = (identity.get("lora") or "").strip()
    return lora.removesuffix(".safetensors") if lora else _lora_base(identity)


def _training_built_in() -> None:
    """Training, when TRAINING_ENABLED=0 has switched it off.  A caller gets the
    reason rather than a 404 that looks like a bug."""
    if not config.TRAINING_ENABLED:
        raise HTTPException(
            501,
            "Training a LoRA is switched off. Set TRAINING_ENABLED=1 for the app, with "
            "the engine built with WITH_TRAINER=1, or export the training set and train "
            "it elsewhere.",
        )


@app.post("/api/identities/{identity_id}/train")
async def train_identity(identity_id: str, body: TrainIn | None = None) -> dict:
    """Train a LoRA from this corpus's set.

    It takes the better part of an hour and the whole GPU, so the app refuses to start
    it while the engine is busy, refuses to start anything else on the engine while it
    runs, and shows it on the main screen with a stop button."""
    _training_built_in()
    _check_training_model_allowed()
    identity = _identity(identity_id)
    if _training_run():
        raise HTTPException(409, "A LoRA is already training.")
    _engine_free_for_training()
    dataset = config.DATA_DIR / "identities" / identity_id / "dataset"
    songs = sorted(dataset.glob("*.flac")) if dataset.is_dir() else []
    if not songs:
        raise HTTPException(400, "Export the training set first: there is nothing to train on.")
    if not config.ENGINE_INPUT_DIR:
        raise HTTPException(503, "The app cannot see the engine's input folder, so it cannot hand it the set.")

    base = _lora_base(identity)
    root = loras.folder()
    if loras.previous_run(base, root):
        choice = body.previous if body else None
        if choice not in ("keep", "delete"):
            raise HTTPException(409, f"{base} already exists: say whether to keep it or delete it")
        if choice == "keep":
            kept = await asyncio.to_thread(loras.set_aside, base, root, identity["name"])
            log.info("Kept the previous LoRA of corpus '%s' as %s", identity["name"], kept)
        else:
            await asyncio.to_thread(loras.delete_run, base, root)
            log.info("Deleted the previous LoRA of corpus '%s' before training again", identity["name"])
        with contextlib.suppress(Exception):
            await ENGINE.refresh_options()

    run_id = uuid.uuid4().hex[:12]
    run = {
        "id": run_id,
        "identity_id": identity_id,
        "lora_name": base,
        "steps": (body.steps if body and body.steps else config.train_steps(len(songs))),
        "rank": (body.rank if body and body.rank else config.TRAIN_RANK),
    }
    execute(
        """INSERT INTO lora_runs(id, identity_id, lora_name, steps, rank, state)
           VALUES(:id, :identity_id, :lora_name, :steps, :rank, 'queued')""",
        run,
    )
    await jobs.QUEUE.put({"kind": "train", "id": run_id})
    log.info("Queued LoRA training run %s for corpus '%s' (%d steps, rank=%d)", run_id, identity["name"], run["steps"], run["rank"])
    return {**run, "state": "queued", "songs": len(songs)}


@app.post("/api/lora-runs/{run_id}/finish")
async def finish_lora_run(run_id: str) -> dict:
    """Finish a run that stopped short, from what it saved, as a finished run would:
    its best copy, or its last checkpoint, becomes the LoRA, with its checkpoints under
    it.  No GPU time: for a run stopped by Stop, a crash or a limit, whose files are
    still there."""
    run = one("SELECT * FROM lora_runs WHERE id = ?", (run_id,))
    if not run:
        raise HTTPException(404, "no such training run")
    if run["state"] not in ("failed", "cancelled"):
        raise HTTPException(409, "this run did not stop short")
    if _training_run():
        raise HTTPException(409, "A LoRA is training. Finish this one when it has finished.")
    identity = one("SELECT * FROM identities WHERE id = ?", (run["identity_id"],))
    if not identity:
        raise HTTPException(404, "the corpus is gone")
    root = loras.folder()
    saved = _run_saved(run, root)
    if not saved or not saved["finishable"]:
        raise HTTPException(400, "this run saved nothing to finish from")
    try:
        name = await jobs.finish_training(run, identity, stopped=True)
    except RuntimeError as exc:
        raise HTTPException(400, str(exc)) from exc
    after = f", after step {saved['last_step']} of {run['steps']}" if saved["last_step"] else ""
    jobs._run_state(run_id, state="done", stage=f"finished from what it saved{after}", progress=1.0, error=None,
                    finished_at=time.time())
    log.info("Finished the stopped training run %s of corpus '%s' from what it saved%s -> %s",
             run_id, identity["name"], after, name)
    return {"lora": name, "last_step": saved["last_step"]}


def _run_saved(run: dict, root: Path | None) -> dict | None:
    """What a run that stopped short left behind: the trainer's best copy, its last
    checkpoint, and whether that is enough to finish it (it is not, once a LoRA of that
    name exists again)."""
    if not root:
        return None
    name = run["lora_name"]
    steps = jobs.run_checkpoints(name, root)
    last = int(re.sub(r"\D", "", steps[-1].stem.rsplit("_step", 1)[1]) or 0) if steps else None
    best = (root / f"{name}_best.safetensors").is_file()
    finished = (root / f"{name}.safetensors").is_file()
    return {"best": best, "last_step": last, "finishable": (best or bool(steps)) and not finished}


def _last_run(identity: dict) -> dict | None:
    """The corpus's latest training run, and for one that stopped short, what it saved."""
    run = one("SELECT * FROM lora_runs WHERE identity_id = ? ORDER BY started_at IS NULL, started_at DESC LIMIT 1",
              (identity["id"],))
    if not run:
        return None
    view = {key: run[key] for key in ("id", "state", "stage", "error", "steps", "started_at", "finished_at")}
    if run["state"] in ("failed", "cancelled"):
        view["saved"] = _run_saved(run, loras.folder())
    return view


@app.post("/api/lora-runs/{run_id}/cancel")
async def cancel_lora_run(run_id: str) -> dict:
    """Stop a training run."""
    run = one("SELECT * FROM lora_runs WHERE id = ?", (run_id,))
    if not run:
        raise HTTPException(404, "no such training run")
    await jobs.cancel_train(run_id)
    return {"cancelled": True}


@app.post("/api/identities/{identity_id}/export")
@app.post("/api/personas/{identity_id}/export", include_in_schema=False)
async def export_identity(identity_id: str) -> dict:
    """Write the training set: per included song, the audio as FLAC, its lyrics and
    its style caption.  Songs without a copy yet are skipped and listed.  How far it
    has got shows in the corpus window while it runs."""
    identity = _identity(identity_id)
    if identity_id in EXPORTING:
        raise HTTPException(409, "the training set is being written already")
    view = _identity_view(identity)
    chosen = [s for s in view["songs"] if s["include"]]
    EXPORTING[identity_id] = {"done": 0, "total": len(chosen), "song": None, "since": time.time()}
    try:
        return await _export(identity, view, chosen)
    finally:
        EXPORTING.pop(identity_id, None)


# The corpora whose training set is being written, and how far each has got.
EXPORTING: dict[str, dict] = {}


async def _export(identity: dict, view: dict, chosen: list[dict]) -> dict:
    identity_id = identity["id"]
    dest = config.DATA_DIR / "identities" / identity_id / "dataset"
    await asyncio.to_thread(remove_tree, dest)
    dest.mkdir(parents=True, exist_ok=True)
    written, skipped, unchecked, cut_short = [], [], [], []
    sizing = _train_sizing(identity_id)
    log.info("Exporting corpus '%s' for training on %s", identity["name"], sizing["reason"])
    for number, song in enumerate(chosen):
        EXPORTING[identity_id].update(done=number, song=song["title"])
        if not song["stored_path"] or not Path(song["stored_path"]).is_file():
            skipped.append(song["title"])
            continue
        lyrics_content = (song["lyrics"] or "").strip() or "[instrumental]"
        name = identities.export_name(song)
        # A song longer than the trainer's limit is cut at the end of a section, faded out,
        # and keeps only the words still sung (#7).
        cut = await asyncio.to_thread(_training_cut, song, sizing["minutes"] * 60)
        command = ["ffmpeg", "-v", "error", "-y", "-i", song["stored_path"]]
        if cut:
            fade_from = max(0.0, cut["seconds"] - identities.TRAIN_FADE)
            command += ["-t", f"{cut['seconds']:.2f}", "-af", f"afade=t=out:st={fade_from:.2f}:d={identities.TRAIN_FADE}"]
            lyrics_content = cut["lyrics"].strip() or lyrics_content
            cut_short.append({"title": song["title"], "seconds": cut["seconds"], "at_section": cut["at_section"]})
            log.info("Corpus song '%s' is cut for training at %.0fs%s", song["title"], cut["seconds"],
                     " (the end of a section)" if cut["at_section"] else "")
        await asyncio.to_thread(subprocess.run, [*command, str(dest / f"{name}.flac")], check=True, timeout=600)
        (dest / f"{name}.lyrics.txt").write_text(lyrics_content + "\n", encoding="utf-8")
        (dest / f"{name}.style.txt").write_text(song["caption"] + "\n", encoding="utf-8")
        (dest / f"{name}.txt").write_text(song["caption"] + "\n", encoding="utf-8")
        meta = {
            "title": song["title"],
            "style": song["caption"],
            "lyrics": lyrics_content,
            "key": song.get("key"),
            "tempo": song.get("tempo"),
        }
        (dest / f"{name}.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
        score_file = Path(song["stored_path"]).parent / "score.abc"
        if score_file.is_file():
            with contextlib.suppress(Exception):
                shutil.copyfile(score_file, dest / f"{name}.abc")
        written.append(song["title"])
        if not song["lyrics_checked"] and not identities.vocalless(identity["voice"]):
            unchecked.append(song["title"])
    manifest = {"identity": identity["name"], "trigger_word": identity["trigger_word"], "consent": True,
                "songs": written, "unchecked_lyrics": unchecked, "cut_for_training": cut_short, "train_minutes": sizing["minutes"],
                "exported_at": time.time(), "app": config.VERSION}
    (dest / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    execute("UPDATE identities SET exported_at = ?, export_dir = ? WHERE id = ?", (time.time(), str(dest), identity_id))
    log.info("Exported training dataset for corpus '%s' (%d songs) -> %s", identity["name"], len(written), dest)
    return {"folder": _host_path(dest), "written": written, "skipped": skipped, "unchecked": unchecked,
            "cut": cut_short}


export_persona = export_identity


# ------------------------------------------------------------------------ run all
# Analyse, export and train, one after the other, for someone who would rather not
# wait for each: a corpus of many songs takes hours to analyse.  It runs here, so the
# page can be closed.  Kept in memory: a restart ends it, and the steps it finished
# are kept, as a restart keeps them anyway.
RUN_ALL: dict[str, dict] = {}


class RunAllIn(BaseModel):
    # What to do with the LoRA a previous run left under the same name.
    previous: Literal["keep", "delete"] | None = None


def _analysed(song: dict) -> bool:
    return all(song[field] == "done" for field in IDENTITY_STEPS)


@app.post("/api/identities/{identity_id}/run-all")
async def run_all_identity(identity_id: str, body: RunAllIn | None = None) -> dict:
    """Start the chain.  Everything it will need to ask is asked now, so it never
    stops halfway to wait for an answer."""
    _training_built_in()
    _check_training_model_allowed()
    identity = _identity(identity_id)
    if (RUN_ALL.get(identity_id) or {}).get("stage") in ("analysing", "exporting", "waiting"):
        raise HTTPException(409, "Run all is already going for this corpus.")
    if _training_run():
        raise HTTPException(409, "A LoRA is already training. Run all when it has finished.")
    if identity_id in EXPORTING:
        raise HTTPException(409, "The training set is being written. Run all when it has finished.")
    if not rows("SELECT id FROM identity_songs WHERE identity_id = ? AND include = 1", (identity_id,)):
        raise HTTPException(400, "Include some songs first.")
    if not config.ENGINE_INPUT_DIR:
        raise HTTPException(503, "The app cannot see the engine's input folder, so it cannot hand it the set.")
    previous = body.previous if body else None
    if loras.previous_run(_lora_base(identity), loras.folder()) and previous not in ("keep", "delete"):
        raise HTTPException(409, f"{_lora_base(identity)} already exists: say whether to keep it or delete it")
    RUN_ALL[identity_id] = {"stage": "analysing", "since": time.time(), "left_out": [], "error": None}
    RUN_ALL[identity_id]["task"] = asyncio.create_task(_run_all(identity, previous))
    log.info("Run all started for corpus '%s'", identity["name"])
    return _run_all_view(identity_id)


@app.post("/api/identities/{identity_id}/run-all/stop")
async def stop_run_all(identity_id: str) -> dict:
    """Stop the chain, and the analysis if that is where it is.  Finished steps are
    kept; a training run it has already started has its own Stop."""
    _identity(identity_id)
    await _end_run_all(identity_id, "stopped")
    return {"stopped": True}


async def _end_run_all(identity_id: str, stage: str) -> None:
    run = RUN_ALL.get(identity_id)
    if not run or run.get("stage") not in ("analysing", "exporting", "waiting"):
        return
    if run["stage"] == "analysing":
        await jobs.stop_identity_analysis(identity_id)
    if run["stage"] == "exporting":
        # Cut short, the training set would be half written: it finishes, then stops.
        run["stopping"] = True
        return
    run.update(stage=stage)
    task = run.get("task")
    if task and not task.done() and task is not asyncio.current_task():
        task.cancel()
    log.info("Run all %s for corpus %s", stage, identity_id)


def _run_all_view(identity_id: str) -> dict | None:
    run = RUN_ALL.get(identity_id)
    if not run:
        return None
    view = {key: value for key, value in run.items() if key not in ("task", "stopping")}
    # Handed over, it ends with the training, which the corpus window reports itself.
    if view["stage"] == "training":
        latest = one("SELECT state FROM lora_runs WHERE identity_id = ? AND started_at >= ? "
                     "ORDER BY started_at DESC LIMIT 1", (identity_id, run["since"]))
        if latest and latest["state"] in ("done", "failed", "cancelled"):
            view["stage"] = "ended"
    return view


async def _run_all(identity: dict, previous: str | None) -> None:
    identity_id = identity["id"]
    run = RUN_ALL[identity_id]
    try:
        await analyse_identity(identity_id)
        # The queue fills and empties song by song; a moment first, so a song queued
        # a breath ago is seen as waiting rather than the whole thing as done.
        await asyncio.sleep(3)
        while _identity_view(_identity(identity_id))["busy"]:
            await asyncio.sleep(3)
        view = _identity_view(_identity(identity_id))
        chosen = [song for song in view["songs"] if song["include"]]
        ready = [song for song in chosen if _analysed(song)]
        run["left_out"] = [song["title"] or song["file"] for song in chosen if not _analysed(song)]
        if not ready:
            raise RuntimeError("no song could be analysed, so there is nothing to train on")

        run["stage"] = "exporting"
        EXPORTING[identity_id] = {"done": 0, "total": len(ready), "song": None, "since": time.time()}
        try:
            await _export(identity, view, ready)
        finally:
            EXPORTING.pop(identity_id, None)
        if run.get("stopping"):
            run["stage"] = "stopped"
            log.info("Run all stopped for corpus '%s' after the export", identity["name"])
            return

        # Whatever else is using the engine finishes first, as it would if Train
        # had been pressed by hand and pressed again.
        run["stage"] = "waiting"
        while True:
            try:
                await train_identity(identity_id, TrainIn(previous=previous))
                break
            except HTTPException as exc:
                if exc.status_code != 409 or "busy" not in exc.detail and "queued" not in exc.detail:
                    raise RuntimeError(exc.detail) from exc
                await asyncio.sleep(10)
        run["stage"] = "training"
        log.info("Run all for corpus '%s' handed over to training%s", identity["name"],
                 f", {len(run['left_out'])} songs left out" if run["left_out"] else "")
    except asyncio.CancelledError:
        raise
    except Exception as exc:  # noqa: BLE001
        run.update(stage="failed", error=str(exc))
        log.warning("Run all for corpus '%s' failed: %s", identity["name"], exc)


def _host_path(path: Path) -> str:
    """A path under the data folder as the user sees it on the host, when known."""
    if config.DATA_DIR_HOST:
        try:
            return config.DATA_DIR_HOST + "/" + str(path.relative_to(config.DATA_DIR))
        except ValueError:
            pass
    return str(path)


# ------------------------------------------------------------------------ lyrics
@app.post("/api/lyrics")
async def write_lyrics(body: LyricsIn) -> dict:
    """Queue a lyric draft.  The page polls GET /api/lyrics/{id} for the words."""
    if not llm.is_external_enabled():
        if ENGINE.options_loaded and not ENGINE.options.get("lyrics"):
            raise HTTPException(400, "Drafting lyrics on this PC needs Gemma beside the yue2.cpp engine "
                                     "(sh scripts/fetch-models.sh --cpp --gemma), or an external LLM set up in Settings."
                                if ENGINE.kind != "comfyui" else
                                f"The engine cannot write lyrics: it needs {config.LYRICS_MODEL} "
                                "in models/text_encoders. Run scripts/fetch-models.sh.")
    sections = None
    if body.sections:
        try:
            sections = lyrics.clean_sections(body.sections)
        except ValueError as exc:
            raise HTTPException(400, str(exc)) from exc
    elif body.structure not in lyrics.STRUCTURES:
        raise HTTPException(400, f"unknown structure: {body.structure}")
    if body.feel not in lyrics.FEELS:
        raise HTTPException(400, f"unknown lyric feel: {body.feel}")
    given = "\n".join(lyrics.sung_lines(body.given or ""))
    if given and body.given_section not in [name.lower() for name in sections or []]:
        raise HTTPException(400, f"The structure has no [{body.given_section.title()}] for the words to be in.")
    jobs.forget_old_lyrics()
    record = {
        "id": uuid.uuid4().hex[:12], "status": "queued", "brief": body.brief.strip(),
        "style": body.style.strip(), "structure": body.structure,
        "sections": sections, "lines": body.lines, "feel": body.feel,
        "given": given or None, "given_section": body.given_section,
        "seed": body.seed if body.seed is not None else int.from_bytes(os.urandom(4), "big"),
        "created_at": time.time(), "title": None, "lyrics": None, "error": None,
    }
    LYRICS[record["id"]] = record
    await QUEUE.put({"kind": "lyrics", "id": record["id"]})
    log.info("Queued lyrics draft (%s, structure=%s, brief='%s')", record["id"], record["structure"], record["brief"][:40])
    return record


@app.get("/api/lyrics/{draft_id}")
def get_lyrics(draft_id: str) -> dict:
    record = LYRICS.get(draft_id)
    if not record:
        raise HTTPException(404, "no such draft. It may have expired, or the app restarted.")
    return record


@app.post("/api/lyrics/{draft_id}/cancel")
async def cancel_lyrics(draft_id: str) -> dict:
    record = LYRICS.get(draft_id)
    if not record:
        raise HTTPException(404, "no such draft")
    if record["status"] not in ACTIVE:
        return {"cancelled": False, "status": record["status"]}
    await jobs.cancel_lyrics(record)
    return {"cancelled": True}


# ------------------------------------------------------------------ write style
@app.post("/api/style/write")
async def write_style(body: StyleWriteIn) -> dict:
    """Expand a brief style prompt into a rich YuE2 musical style using the configured LLM
    (external LLM immediately, or local Gemma via the GPU queue)."""
    if not llm.is_external_enabled():
        if ENGINE.options_loaded and not ENGINE.options.get("lyrics"):
            raise HTTPException(400, "Writing styles on this PC needs Gemma beside the yue2.cpp engine "
                                     "(sh scripts/fetch-models.sh --cpp --gemma), or an external LLM set up in Settings."
                                if ENGINE.kind != "comfyui" else
                                f"The engine cannot write styles: it needs {config.LYRICS_MODEL} "
                                "in models/text_encoders. Run scripts/fetch-models.sh.")
    prompt = " ".join(body.prompt.split())
    if not prompt:
        raise HTTPException(400, "Type a few words about the style first.")
    jobs.forget_old_styles()
    record = {
        "id": uuid.uuid4().hex[:12],
        "status": "queued",
        "prompt": prompt,
        "instrumental": bool(body.instrumental),
        "seed": body.seed if body.seed is not None else int.from_bytes(os.urandom(4), "big"),
        "created_at": time.time(),
        "style": None,
        "error": None,
        "warning": None,
    }
    STYLE_DRAFTS[record["id"]] = record
    if llm.is_external_enabled():
        jobs.start_style_external(record)
        log.info("Started external LLM style draft (%s, seed='%s')", record["id"], prompt[:40])
    else:
        await QUEUE.put({"kind": "style", "id": record["id"]})
        log.info("Queued style draft (%s, seed='%s')", record["id"], prompt[:40])
    return record


@app.get("/api/style/write/{draft_id}")
def get_style_draft(draft_id: str) -> dict:
    record = STYLE_DRAFTS.get(draft_id)
    if not record:
        raise HTTPException(404, "no such draft. It may have expired, or the app restarted.")
    return record


@app.post("/api/style/write/{draft_id}/cancel")
async def cancel_style_draft(draft_id: str) -> dict:
    record = STYLE_DRAFTS.get(draft_id)
    if not record:
        raise HTTPException(404, "no such draft")
    if record["status"] not in ACTIVE:
        return {"cancelled": False, "status": record["status"]}
    await jobs.cancel_style(record)
    return {"cancelled": True}


@app.post("/api/takes/{take_id}/cancel")
async def cancel_take(take_id: str) -> dict:
    take = one("SELECT * FROM takes WHERE id = ?", (take_id,))
    if not take:
        raise HTTPException(404, "no such take")
    if take["status"] not in ACTIVE:
        return {"cancelled": False, "status": take["status"]}
    await jobs.cancel_take(take)
    return {"cancelled": True}


@app.put("/api/takes/{take_id}/score")
def save_take_score(take_id: str, body: ScoreIn) -> dict:
    before = one("SELECT title, abc FROM takes WHERE id = ?", (take_id,))
    if not execute("UPDATE takes SET abc = ? WHERE id = ?", (body.abc, take_id)):
        raise HTTPException(404, "no such take")
    # The page saves the score before every render; only a real change is worth a line.
    if before and (before["abc"] or "") != (body.abc or ""):
        log.info("Score of take '%s' (%s) edited by hand (%d characters)", before["title"], take_id, len(body.abc or ""))
    return {"saved": True, "chars": len(body.abc)}


# What Save hands over, in the output format chosen in Settings.  Takes are kept as FLAC.
SAVE_FORMATS = {
    "flac": ("audio/flac", None),
    "wav": ("audio/wav", ["-c:a", "pcm_s16le"]),
    "mp3": ("audio/mpeg", ["-c:a", "libmp3lame", "-b:a", "320k"]),
}
# And as a video: the take's picture for the length of the song, to send where a video travels better than audio.
VIDEO_FORMAT = "mp4"
# And a beat-tracked click track (MP3) following the take's exact timing, for DAWs and backing-track players.
CLICK_FORMAT = "click"


def _click_style() -> dict:
    """How a saved click track sounds, from Settings: accents on the downbeats, and clicks per beat."""
    try:
        subdivide = max(1, min(4, int(setting_value("audio.click_subdivide") or "1")))
    except ValueError:
        subdivide = 1
    return {"accents": setting_value("audio.click_accents") == "on", "subdivide": subdivide}


def _save_copy(take_id: str, take, src: Path, out: Path, fmt: str, deep: bool = False, progress=None,
               animated: bool = False, film: str | None = None) -> None:
    """The file a Save hands over: the audio in an audio format with its tags, the video with the take's
    picture (or animated cover), or a beat-tracked click track MP3.  `deep` is a 24-bit source (the rack's mastered
    render), which a WAV keeps rather than being cut to 16 bits; a FLAC follows its source's depth by itself.  Raises
    HTTPException 409 for a video of a take with no picture."""
    if fmt == CLICK_FORMAT:
        try:
            hint = clicktrack.parse_abc_bpm(take["abc"]) if "abc" in take.keys() else None
            clicktrack.write_click_mp3(src, out, title=take["title"] or "", progress=progress, hint_bpm=hint, **_click_style())
        except clicktrack.ClickTrackError as exc:
            raise HTTPException(400, str(exc)) from None
        return
    words = library.sung_words(take["kind"], take["lyrics"])
    if fmt == VIDEO_FORMAT and animated:
        made = _film_file(take_id, film) if film else animation.full_render(take_id)
        if not made or not made.is_file():
            raise HTTPException(409, "this take has no video yet: make one in the Artwork studio's Video tab")
        end_fade = _end_fade_of(take)
        name, _, version = (film or "").partition("/")
        if film and not name.endswith("-full"):      # a clip: its own stretch of the song
            info = next((f for f in animation.films(take_id) if (f["name"], f["id"]) == (name, version)), {})
            library.animation_copy(made, src, out, take["title"] or "", words, float(info.get("start") or 0.0),
                                   float(info.get("seconds") or 0.0) or library.audio_duration(made) or 0.0, False)
            return
        if deep or end_fade:
            library.remux_animation_audio(made, src, out, take["title"] or "", words, end_fade=end_fade)
        else:
            shutil.copyfile(made, out)
        return
    if fmt == VIDEO_FORMAT:
        shown = artwork.shown_path(take_id, take["parent_id"])   # the picture its card shows
        if not shown:
            raise HTTPException(409, "this take has no picture, so there is no video to make")
        library.video_copy(src, shown[1], out, take["title"] or "", words, progress=progress, end_fade=_end_fade_of(take))
        return
    codec = ["-c:a", "pcm_s24le"] if deep and fmt == "wav" else SAVE_FORMATS[fmt][1]
    # The cover's artist line and its picture go in with the title, so a music player shows all three.
    shown = artwork.shown_path(take_id, take["parent_id"])
    cover = library.cover_jpeg(shown[1]) if shown and fmt in ("mp3", "flac") else None
    library.tagged_copy(src, out, fmt, codec, take["title"] or "", words, library.music_tags(take["abc"]),
                        progress=progress, end_fade=_end_fade_of(take),
                        artist=artwork.artist_of(take_id, take["parent_id"]), cover=cover)


def _end_fade_of(take) -> float | None:
    """The end fade chosen in the player for this take, written into a file only as it is saved."""
    try:
        return float(take["end_fade"]) if take["end_fade"] else None
    except (KeyError, IndexError, TypeError, ValueError):
        return None


def _save_format(format: str | None) -> str | None:
    if format and format not in SAVE_FORMATS and format not in (VIDEO_FORMAT, CLICK_FORMAT):
        raise HTTPException(400, "the format must be flac, wav, mp3, mp4 or click")
    return format


@app.post("/api/takes/{take_id}/karaoke-video")
async def take_karaoke_video(
    take_id: str,
    request: Request,
    fps: int = Query(30, ge=15, le=60),
    codec: str = Query("h264"),
) -> FileResponse:
    """Mux a browser-rendered karaoke video stream (Annex-B H.264 or MJPEG) with the
    take's audio (or an uploaded mastered WAV when the Mastering Rack is active) into
    a downloadable MP4 with +faststart and metadata tags."""
    if codec not in ("h264", "mjpeg"):
        raise HTTPException(400, "codec must be h264 or mjpeg")
    take = one("SELECT * FROM takes WHERE id = ?", (take_id,))
    if not take:
        raise HTTPException(404, "no such take")
    stored_audio = Path(take["audio_path"]) if take.get("audio_path") else None
    if not stored_audio or not stored_audio.is_file():
        raise HTTPException(404, "this take has no audio yet")

    config.WORK_DIR.mkdir(parents=True, exist_ok=True)
    token = uuid.uuid4().hex[:10]
    vid_in = config.WORK_DIR / f"karaoke-in-{token}.{codec}"
    aud_in: Path | None = None
    mp4_out = config.WORK_DIR / f"karaoke-out-{token}.mp4"
    content_type = (request.headers.get("content-type") or "").lower()
    total = 0
    try:
        if "multipart/form-data" in content_type:
            form = await request.form()
            v_part = form.get("video_file")
            if not v_part or not hasattr(v_part, "read"):
                raise HTTPException(400, "missing video_file")
            with vid_in.open("wb") as fh:
                while True:
                    chunk = await v_part.read(1024 * 1024)
                    if not chunk:
                        break
                    total += len(chunk)
                    if total > 512 * 1024 * 1024:
                        raise HTTPException(413, "uploaded video stream is too large")
                    fh.write(chunk)
            a_part = form.get("audio_file")
            if a_part and hasattr(a_part, "read"):
                aud_in = config.WORK_DIR / f"karaoke-aud-{token}.wav"
                a_total = 0
                with aud_in.open("wb") as afh:
                    while True:
                        chunk = await a_part.read(1024 * 1024)
                        if not chunk:
                            break
                        a_total += len(chunk)
                        if a_total > 512 * 1024 * 1024:
                            raise HTTPException(413, "uploaded audio is too large")
                        afh.write(chunk)
                if a_total < 64:
                    aud_in.unlink(missing_ok=True)
                    aud_in = None
        else:
            with vid_in.open("wb") as fh:
                async for chunk in request.stream():
                    if chunk:
                        total += len(chunk)
                        if total > 512 * 1024 * 1024:
                            raise HTTPException(413, "uploaded video stream is too large")
                        fh.write(chunk)
        if total < 64:
            raise HTTPException(400, "uploaded video stream is empty")
        words = library.sung_words(take["kind"], take["lyrics"])
        await asyncio.to_thread(
            library.karaoke_video_mux,
            vid_in,
            aud_in or stored_audio,
            mp4_out,
            codec,
            fps,
            take["title"] or "",
            words,
            _end_fade_of(take),
        )
    except Exception:
        vid_in.unlink(missing_ok=True)
        if aud_in:
            aud_in.unlink(missing_ok=True)
        mp4_out.unlink(missing_ok=True)
        raise

    vid_in.unlink(missing_ok=True)
    if aud_in:
        aud_in.unlink(missing_ok=True)
    safe = "".join(ch for ch in (take["title"] or "karaoke") if ch.isalnum() or ch in " -_")[:80].strip() or "karaoke"
    return FileResponse(
        mp4_out,
        media_type="video/mp4",
        filename=f"{safe} - karaoke.mp4",
        background=BackgroundTask(mp4_out.unlink, missing_ok=True),
    )


@app.get("/api/early")
async def early_now() -> dict:
    """The take being made that can already be heard, and how much of it: small enough to ask for often."""
    ref = CURRENT.get("id") if CURRENT.get("kind") == "render" else None
    seconds = early.heard(ref) if ref else None
    return {"id": ref, "seconds": seconds, "length": early.LIVE[ref].length if seconds is not None else None}


@app.get("/api/takes/{take_id}/early")
async def take_early(take_id: str, now: bool = False, start: float = Query(0.0, alias="from", ge=0)) -> Response:
    """An unfinished take as it is made: one recording that goes on into the finished take, waiting where the sound
    is not there yet, and beginning `from` seconds into it.  `now` is what there is of it so far, as a file, for Jam."""
    song = early.LIVE.get(take_id)
    if not song or not song.pieces or (song.over and not song.whole):
        raise HTTPException(404, "nothing to hear of this take yet")
    if now:
        return Response(await asyncio.to_thread(early.wav, song), media_type="audio/wav", headers={"Cache-Control": "no-store"})
    return StreamingResponse(early.stream(song, start), media_type="audio/flac", headers={"Cache-Control": "no-store"})


@app.get("/api/takes/{take_id}/early/peaks")
async def take_early_peaks(take_id: str) -> dict:
    """The waveform of an unfinished take so far, over the length it is expected to have."""
    song = early.LIVE.get(take_id)
    if not song or not song.pieces:
        raise HTTPException(404, "nothing to hear of this take yet")
    return await asyncio.to_thread(song.peaks)


@app.get("/api/takes/{take_id}/audio")
def take_audio(
    take_id: str,
    download: bool = False,
    format: str | None = None,
    raw: bool = False,
    fx: str | None = None,
    recipe: bool = False,
    recording: bool = False,
) -> FileResponse:
    """The take's audio: inline to play, or as a file to save.  It is always the take as it is kept.  Mastering is
    never applied here: the rack renders a mastered file in the browser, with the chain that plays it, and sends it
    to `export-mastered`.  `raw` is accepted for pages that still send it.

    `fx` is how a page from before that asked for mastering here.  Such a page is still open from before an
    update, and handing it the take without the mastering it asked for would look like a save that worked, so
    it is refused."""
    _save_format(format)
    if download and fx:
        raise HTTPException(409, "this page is from before an update: reload it, then save again")
    take = one("SELECT audio_path, title, kind, lyrics, parent_id, abc, end_fade FROM takes WHERE id = ?", (take_id,))
    if not take or not take["audio_path"] or not Path(take["audio_path"]).exists():
        raise HTTPException(404, "no audio for this take")
    safe = "".join(ch for ch in (take["title"] or "take") if ch.isalnum() or ch in " -_")[:60].strip() or "take"
    if not download:   # playing: the FLAC as kept, inline, so a link to it plays in a browser and does not save
        return FileResponse(take["audio_path"], media_type="audio/flac", filename=f"{safe}.flac",
                            content_disposition_type="inline")
    # A download is in the format asked for, else the one set in Settings.
    fmt = format or setting_value("stems.format")
    fmt = fmt if fmt in SAVE_FORMATS or fmt == VIDEO_FORMAT else "flac"
    media = "video/mp4" if fmt == VIDEO_FORMAT else SAVE_FORMATS[fmt][0]
    # Made for this download only, with its tags, and removed once it has been sent.
    config.WORK_DIR.mkdir(parents=True, exist_ok=True)
    out = config.WORK_DIR / f"save-{take_id}-{uuid.uuid4().hex[:8]}.{fmt}"
    try:
        _save_copy(take_id, take, Path(take["audio_path"]), out, fmt)
    except (subprocess.SubprocessError, OSError) as exc:
        out.unlink(missing_ok=True)
        log.warning("Could not convert take '%s' to %s: %s", take["title"] or take_id, fmt, exc)
        raise HTTPException(500, f"could not convert this take to {fmt.upper()}") from exc
    if recipe:   # with the take's recipe beside it, in one zip, and its recording when asked for (#60)
        return _with_recipe(take_id, out, f"{safe}.{fmt}", recording=recording)
    return FileResponse(out, media_type=media, filename=f"{safe}.{fmt}",
                        headers={"Cache-Control": "no-cache, no-store, must-revalidate"},
                        background=BackgroundTask(out.unlink, missing_ok=True))


# A download made in the background, so the page can show how far it has got (as it does for a render) rather than
# waiting on a request that says nothing until the file arrives: prepare it, ask how it is going, then fetch it.
_DOWNLOADS: dict[str, dict] = {}
DOWNLOAD_KEEP = 3600


class PrepareDownloadIn(BaseModel):
    format: str = Field(..., max_length=10)
    recipe: bool = False
    recording: bool = False
    click: bool = False
    animated: bool = False   # a video: the take's animated cover (its newest whole-song one) in place of the still


@app.post("/api/takes/{take_id}/prepare-download")
async def prepare_download(take_id: str, body: PrepareDownloadIn) -> dict:
    """Start making the file a Save hands over; answers a token to ask after it with."""
    fmt = _save_format(body.format)
    take = one("SELECT audio_path, title, kind, lyrics, parent_id, abc, duration, end_fade FROM takes WHERE id = ?", (take_id,))
    if not take or not take["audio_path"] or not Path(take["audio_path"]).exists():
        raise HTTPException(404, "no audio for this take")
    if fmt == VIDEO_FORMAT and not artwork.shown_path(take_id, take["parent_id"]) and not body.animated:
        raise HTTPException(409, "this take has no picture, so there is no video to make")
    now = time.time()
    for token, old in list(_DOWNLOADS.items()):        # ones never fetched go after an hour
        if now - old["created"] > DOWNLOAD_KEEP:
            Path(old.get("path") or "/nonexistent").unlink(missing_ok=True)
            Path(old.get("click_path") or "/nonexistent").unlink(missing_ok=True)
            _DOWNLOADS.pop(token, None)
    token = uuid.uuid4().hex
    safe = "".join(ch for ch in (take["title"] or "take") if ch.isalnum() or ch in " -_")[:60].strip() or "take"
    config.WORK_DIR.mkdir(parents=True, exist_ok=True)
    ext = "mp3" if fmt == CLICK_FORMAT else fmt
    out = config.WORK_DIR / f"save-{take_id}-{token[:8]}.{ext}"
    name = f"{safe} - click.mp3" if fmt == CLICK_FORMAT else f"{safe}.{fmt}"
    want_click = bool(body.click) and fmt != CLICK_FORMAT
    click_out = config.WORK_DIR / f"save-click-{take_id}-{token[:8]}.mp3" if want_click else None
    entry = {"take_id": take_id, "format": fmt, "state": "working", "progress": 0.0, "error": None, "created": now,
             "path": str(out), "name": name, "recipe": body.recipe, "recording": body.recording,
             "click_path": str(click_out) if click_out else None,
             "click_name": f"{safe} - click.mp3" if click_out else None}
    _DOWNLOADS[token] = entry

    def progress(fraction: float) -> None:
        entry["progress"] = round(fraction, 3)

    async def make() -> None:
        try:
            use_anim = bool(body.animated and fmt == VIDEO_FORMAT)
            if click_out is not None:
                await asyncio.to_thread(_save_copy, take_id, take, Path(take["audio_path"]), out, fmt, False,
                                        lambda f: progress(0.55 * f), use_anim)
                hint = clicktrack.parse_abc_bpm(take["abc"]) if "abc" in take.keys() else None
                try:
                    await asyncio.to_thread(clicktrack.write_click_mp3, Path(take["audio_path"]), click_out,
                                            title=take["title"] or "",
                                            progress=lambda f: progress(0.55 + 0.45 * f), hint_bpm=hint, **_click_style())
                except clicktrack.ClickTrackError as exc:
                    raise HTTPException(400, str(exc)) from None
            else:
                await asyncio.to_thread(_save_copy, take_id, take, Path(take["audio_path"]), out, fmt, False, progress,
                                        use_anim)
            entry.update(state="done", progress=1.0)
        except HTTPException as exc:
            out.unlink(missing_ok=True)
            if click_out is not None:
                click_out.unlink(missing_ok=True)
            entry.update(state="failed", error=str(exc.detail))
        except (subprocess.SubprocessError, OSError) as exc:
            out.unlink(missing_ok=True)
            if click_out is not None:
                click_out.unlink(missing_ok=True)
            log.warning("Could not convert take '%s' to %s: %s", take["title"] or take_id, fmt, exc)
            entry.update(state="failed", error=f"could not convert this take to {fmt.upper()}")

    asyncio.create_task(make())
    return {"token": token}


@app.get("/api/downloads/{token}")
def download_state(token: str) -> dict:
    """How a prepared download is going: working (with progress, 0 to 1), done or failed."""
    entry = _DOWNLOADS.get(token)
    if not entry:
        raise HTTPException(404, "no such download")
    return {"state": entry["state"], "progress": entry["progress"], "error": entry["error"], "format": entry["format"]}


@app.get("/api/downloads/{token}/file")
def download_file(token: str) -> FileResponse:
    """The prepared file, once: with the take's recipe, recording, and/or click track in a zip when asked for."""
    entry = _DOWNLOADS.get(token)
    if not entry or entry["state"] != "done" or not Path(entry["path"]).exists():
        raise HTTPException(404, "this download is not ready, or has gone")
    _DOWNLOADS.pop(token, None)
    out = Path(entry["path"])
    click_path = Path(entry["click_path"]) if entry.get("click_path") and Path(entry["click_path"]).exists() else None
    if entry["recipe"] or click_path is not None:
        return _with_recipe(entry["take_id"], out, entry["name"], recording=entry["recording"],
                            include_recipe=bool(entry["recipe"]),
                            click_path=click_path, click_name=entry.get("click_name"))
    media = ("video/mp4" if entry["format"] == VIDEO_FORMAT
             else "audio/mpeg" if entry["format"] == CLICK_FORMAT
             else SAVE_FORMATS[entry["format"]][0])
    return FileResponse(out, media_type=media, filename=entry["name"],
                        headers={"Cache-Control": "no-cache, no-store, must-revalidate"},
                        background=BackgroundTask(out.unlink, missing_ok=True))


# Recordings whose kept vocal is being heard for its words' times (source_heard_words), by id: {} while it runs, or
# {"error": ...} once, when it failed.
SOURCE_HEARING: dict[str, dict] = {}


async def _hear_recording(source_id: str, path: Path) -> None:
    try:
        segments = await jobs.hear_words(library.vocal_path(path))
        words = [w for seg in segments for w in identities.word_times(seg)]
        if not words:
            raise RuntimeError("no words were heard in this recording")
        await asyncio.to_thread(library.save_heard_words, path, words)
        SOURCE_HEARING.pop(source_id, None)
    except Exception as exc:  # noqa: BLE001
        log.warning("Hearing the words of recording %s failed: %s", source_id, exc)
        SOURCE_HEARING[source_id] = {"error": f"the words could not be heard: {exc}"}


@app.get("/api/sources/{source_id}/heard-words")
async def source_heard_words(source_id: str, hear: int = 0):
    """Every word heard in a recording's vocal with the seconds it is sung at ([[start, end, word], ...]), and the
    recording's beats: for the piano roll to put a cover's words on the notes the recording sings them on.  Kept
    when its lyrics are heard; for a recording heard before they were, `hear=1` hears its kept vocal again (202
    until done).  404 when there is nothing to go by (no lyrics heard, or a MIDI file)."""
    source = one("SELECT * FROM sources WHERE id = ?", (source_id,))
    if not source:
        raise HTTPException(404, "no such source")
    path = Path(source.get("stored_path") or "")
    found = await asyncio.to_thread(_recording_heard, source)
    if found:
        return found
    if path.is_file() and await asyncio.to_thread(library.heard_words, path):
        raise HTTPException(404, "the recording's beats could not be found")
    state = SOURCE_HEARING.get(source_id)
    if state is not None:
        if state.get("error"):
            SOURCE_HEARING.pop(source_id, None)
            raise HTTPException(500, state["error"])
        return JSONResponse({"preparing": True, "label": "Hearing the words"}, status_code=202)
    if hear and path.is_file() and library.vocal_path(path).is_file() \
            and not (source.get("filename") or "").lower().endswith((".mid", ".midi")):
        SOURCE_HEARING[source_id] = {}
        asyncio.create_task(_hear_recording(source_id, path))
        return JSONResponse({"preparing": True, "label": "Hearing the words"}, status_code=202)
    raise HTTPException(404, "no words heard in this recording")


@app.get("/api/sources/{source_id}/beats")
async def source_beats(source_id: str) -> dict:
    """Detected beat and downbeat times (seconds) for a recording, cached beside it: the piano roll lines a cover's
    score up with the recording it came from by them."""
    source = one("SELECT stored_path, filename, abc, lyrics FROM sources WHERE id = ?", (source_id,))
    if not source or not Path(source["stored_path"]).exists():
        raise HTTPException(404, "no audio for this source")
    if (source.get("filename") or "").lower().endswith((".mid", ".midi")):
        raise HTTPException(400, "a MIDI file has no audio to find beats in")
    try:
        data = dict(await asyncio.to_thread(clicktrack.detect_beats, Path(source["stored_path"])))
    except clicktrack.ClickTrackError as exc:
        raise HTTPException(400, str(exc)) from None
    words = library.heard_words(Path(source["stored_path"]))
    if words and source.get("abc") and source.get("lyrics"):
        anchors = aligner.solve_score_anchors(source["abc"], source["lyrics"], words,
                                              data.get("beats") or [], data.get("downbeats"))
        if anchors:
            data["anchor"] = int(round(anchors[0][1]))
            if len(anchors) > 1:
                data["anchors"] = anchors
    return data


def _checked_by_words(take: dict, data: dict, anchors: list | None) -> list | None:
    """Where the take has been listened to, the way of lining its score up with it that puts the words where they are
    heard: the one found, the default, or the words' own."""
    heard = jobs.words_heard(jobs.harmony_parts(Path(take["audio_path"])) / "vocal.flac")
    words = [w for seg in (heard or {}).get("segments") or [] for w in seg.get("words") or []]
    if not words:
        return anchors
    beats, downbeats = data.get("beats") or [], data.get("downbeats")
    by_words = aligner.solve_score_anchors(take["abc"], take["lyrics"], words, beats, downbeats)
    return aligner.anchors_by_words(take["abc"], take["lyrics"], words, beats, downbeats, [anchors, None, by_words or None])


@app.get("/api/takes/{take_id}/beats")
async def take_beats(take_id: str) -> dict:
    """Detected beat and downbeat times (seconds) for a take, cached beside the audio."""
    take = one("SELECT audio_path, abc, lyrics, source_id FROM takes WHERE id = ?", (take_id,))
    if not take or not take["audio_path"] or not Path(take["audio_path"]).exists():
        raise HTTPException(404, "no audio for this take")
    hint = clicktrack.parse_abc_bpm(take["abc"])
    try:
        data = dict(await asyncio.to_thread(clicktrack.detect_beats, Path(take["audio_path"]), hint_bpm=hint))
    except clicktrack.ClickTrackError as exc:
        raise HTTPException(400, str(exc)) from None
    anchors = None
    if take.get("abc"):
        anchors = await asyncio.to_thread(
            aligner.solve_chroma_anchors,
            Path(take["audio_path"]),
            take["abc"],
            data.get("beats") or [],
            data.get("downbeats"),
        )
    if anchors is None and take.get("abc") and take.get("lyrics"):
        synced = forced_align.load_sync(Path(take["audio_path"]), take["lyrics"])
        if synced:
            f_words = forced_align.sync_to_heard_words(synced)
            if f_words:
                anchors = aligner.solve_score_anchors(take["abc"], take["lyrics"], f_words,
                                                      data.get("beats") or [], data.get("downbeats"))
        if anchors is None:
            vocal = jobs.harmony_parts(Path(take["audio_path"])) / "vocal.flac"
            heard = jobs.words_heard(vocal)
            if heard:
                t_words = [w for seg in (heard.get("segments") or []) for w in (seg.get("words") or [])]
                if t_words:
                    anchors = aligner.solve_score_anchors(take["abc"], take["lyrics"], t_words,
                                                          data.get("beats") or [], data.get("downbeats"))
        if anchors is None and take.get("source_id"):
            src = one("SELECT stored_path, abc, lyrics FROM sources WHERE id = ?", (take["source_id"],))
            if src and src.get("stored_path"):
                sp = Path(src["stored_path"])
                s_words = library.heard_words(sp)
                sb_file = clicktrack.beats_cache_path(sp)
                if s_words and sb_file.is_file():
                    try:
                        sb = json.loads(sb_file.read_text(encoding="utf-8"))
                    except (OSError, ValueError):
                        sb = None
                    if sb and sb.get("beats"):
                        anchors = aligner.solve_score_anchors(src.get("abc") or take["abc"],
                                                              src.get("lyrics") or take["lyrics"],
                                                              s_words, sb["beats"], sb.get("downbeats"))
    if take.get("abc") and take.get("lyrics"):
        anchors = await asyncio.to_thread(_checked_by_words, take, data, anchors)
    if anchors:
        data["anchor"] = int(round(anchors[0][1]))
        if len(anchors) > 1:
            data["anchors"] = anchors
    return data


# ------------------------------------------------------------------ a take's recipe (#58)
def _recipe_of(take_id: str) -> dict:
    take = one("SELECT * FROM takes WHERE id = ?", (take_id,))
    if not take:
        raise HTTPException(404, "no such take")
    voice = persona.one(take["voice_id"]) if take.get("voice_id") else None
    source = one("SELECT * FROM sources WHERE id = ?", (take["source_id"],)) if take.get("source_id") else None
    return recipes.export(take, config.VERSION, voice=voice["name"] if voice else None,
                          recording=recipes.recording_of(source))


def _recording_file(take_id: str) -> tuple[Path, str] | None:
    """The take's recording as uploaded, and the name it travels under in a zip (recording/<name>), or None."""
    take = one("SELECT source_id FROM takes WHERE id = ?", (take_id,))
    source = one("SELECT * FROM sources WHERE id = ?", (take["source_id"],)) if take and take["source_id"] else None
    if not source or not Path(source["stored_path"]).exists():
        return None
    stored = Path(source["stored_path"])
    name = Path(source.get("filename") or stored.name).name or stored.name
    if not Path(name).suffix:
        name += stored.suffix
    return stored, name


@app.get("/api/takes/{take_id}/recipe")
def take_recipe(take_id: str, recording: bool = False) -> Response:
    """The take's recipe as a file to save: what made it, without its audio (app/recipe.py).  With `recording`, for a
    take made from one, a zip of the recipe and the recording as uploaded, under recording/ (#60)."""
    data = _recipe_of(take_id)
    if recording and _recording_file(take_id):
        return _with_recipe(take_id, None, recipes.filename(data["take"]["title"])[:-len(recipes.SUFFIX)], recording=True)
    return Response(json.dumps(data, indent=2, ensure_ascii=False), media_type="application/json",
                    headers={"Content-Disposition": f'attachment; filename="{recipes.filename(data["take"]["title"])}"',
                             "Cache-Control": "no-cache, no-store, must-revalidate"})


def _with_recipe(
    take_id: str,
    audio: Path | None,
    audio_name: str,
    recording: bool = False,
    include_recipe: bool = True,
    click_path: Path | None = None,
    click_name: str | None = None,
) -> FileResponse:
    """A zip bundling the saved asset with any optional extras: the take's recipe, its uploaded recording under
    recording/ (#60), and/or a beat-tracked click track MP3.  Temporary audio/click files are removed once zipped."""
    data = _recipe_of(take_id) if include_recipe else None
    stem = audio_name.rsplit(".", 1)[0] if audio is not None else audio_name
    if stem.endswith(" - click"):
        stem = stem[:-len(" - click")] or stem
    kept = _recording_file(take_id) if (include_recipe and recording) else None
    config.WORK_DIR.mkdir(parents=True, exist_ok=True)
    out = config.WORK_DIR / f"save-{take_id}-{uuid.uuid4().hex[:8]}.zip"
    try:
        with zipfile.ZipFile(out, "w", zipfile.ZIP_STORED) as zf:
            if audio is not None:
                zf.write(audio, audio_name)
            if click_path is not None and click_path.is_file():
                zf.write(click_path, click_name or f"{stem} - click.mp3")
            if data is not None:
                zf.writestr(recipes.filename(stem), json.dumps(data, indent=2, ensure_ascii=False))
            if kept:
                zf.write(kept[0], f"recording/{kept[1]}")
    finally:
        if audio is not None:
            audio.unlink(missing_ok=True)
        if click_path is not None:
            click_path.unlink(missing_ok=True)
    return FileResponse(out, media_type="application/zip", filename=f"{stem}.zip",
                        headers={"Cache-Control": "no-cache, no-store, must-revalidate"},
                        background=BackgroundTask(out.unlink, missing_ok=True))


class ImportTakeIn(BaseModel):
    recipe: dict
    space_id: str = Field(DEFAULT_SPACE, max_length=64)
    # Karaoke backing guide mode (chorus_lift, beat_1, half_bar, full, full_low), or None for a normal sung song.
    karaoke: str | None = Field(None, max_length=32)


class RecipeTakeIn(LoraSettingsMixin, AdvancedRenderSettingsMixin):
    """What an imported take may hold: the same limits as a take made in the page."""
    title: str | None = Field(None, max_length=200)
    kind: Literal["song", "instrumental", "cover"] = "song"
    style: str = Field(config.DEFAULT_STYLE, max_length=2000)
    lyrics: str = Field("", max_length=20_000)
    brief: str | None = Field(None, max_length=1000)
    abc: str = Field("", max_length=200_000)
    mode: Literal["full", "melody", "off"] = "full"
    seed: int = Field(..., ge=0, le=MAX_SEED)
    sound_seed: int | None = Field(None, ge=0, le=MAX_SEED)
    max_duration: float | None = Field(None, ge=10, le=900)
    cap_typed: int = Field(0, ge=0, le=1)
    variety: str = "normal"
    harmony: int = Field(0, ge=0, le=len(HARMONY_STEPS) - 1)
    interpretation: str = "standard"
    feel: str | None = Field("steady", max_length=40)
    realaudio: int = Field(1, ge=0, le=1)
    normalise: int = Field(0, ge=0, le=1)
    hook_abc: str | None = Field(None, max_length=200_000)
    hook_section: str | None = Field(None, max_length=200)
    fx_chain: str | None = Field(None, max_length=200_000)
    take_note: str | None = Field(None, max_length=NOTE_MAX)
    sampling: dict | None = None


@app.post("/api/takes/import")
async def import_take(body: ImportTakeIn) -> dict:
    """A take made from a recipe file: a new take holding the plan, ready to render, in the space asked for.  A LoRA
    it names that is not installed is named in the answer, and the take is made anyway."""
    return _import_recipe(body.recipe, body.space_id)


def _imported_harmony(harmony: dict | None, take: "RecipeTakeIn") -> str | None:
    """The vocal harmony a take file holds, as the take keeps it: on the sections of its score where the score has
    every section it names, else as it was asked for, to be put on the plan's sections as it is rendered.  Its voices
    are taken as many to a section as the file has: the setting for how many is a limit on what the page offers."""
    if not harmony or take.kind == "instrumental":
        return None
    try:
        pending = vocalharmony.clean_pending(harmony, take.abc, len(vocalharmony.VOICES))
    except ValueError as exc:
        raise HTTPException(400, f"this take file has a setting Yeufonic cannot use: {exc}") from None
    if pending and (pending.get("parts") or pending.get("kinds")):
        resolved, missing = vocalharmony.resolve(pending, take.abc)
        if resolved and not missing:
            pending = resolved
    return json.dumps(pending) if pending else None


def _import_recipe(recipe: dict, space_id: str, source_id: str | None = None) -> dict:
    """The take a recipe describes, made in the space asked for, as the kind it was saved as (#60): nothing is
    converted, and every setting is kept, so it renders as the original did.  A take made from a recording is linked
    to it: to `source_id` when its recording came with it, else to the one in the library with the same
    fingerprint; without either it keeps what the recipe says of it (recording_ref), to be linked when that
    recording is imported."""
    if len(json.dumps(recipe)) > recipes.MAX_BYTES:
        raise HTTPException(413, "this take file is too large")
    try:
        columns = recipes.read(recipe)
    except recipes.RecipeError as exc:
        raise HTTPException(400, str(exc)) from exc
    if not (columns.get("abc") or "").strip() and columns.get("mode") != NO_SCORE:
        raise HTTPException(400, "this take file has no score to render")
    named = columns.pop("recording_ref", None)
    harmony = columns.pop("vocal_harmony", None)
    try:
        take = RecipeTakeIn(**{k: v for k, v in columns.items() if v is not None})
    except ValueError as exc:
        raise HTTPException(400, f"this take file has a setting Yeufonic cannot use: {exc}") from exc
    _writable_space(space_id)
    if take.mode == NO_SCORE:
        _no_score_wanted(take.mode, {"kind": take.kind})
    else:
        _check_score(take.abc, take.kind)
    record = take.model_dump()
    record.update(
        id=uuid.uuid4().hex[:12],
        title=(take.title or "").strip() or "Imported take",
        style=take.style.strip() or config.DEFAULT_STYLE,
        variety=take.variety if take.variety in PLAN_VARIETY else "normal",
        interpretation=_interpretation(take.interpretation if take.interpretation in INTERPRETATIONS else "standard"),
        **_style_lora_of(take),
        status="planned", created_at=time.time(), checkpoint=config.CHECKPOINT,
        space_id=space_id, source_id=None, parent_id=None, auto_render=0,
        identity_id=None, persona_id=None,
        max_duration=take.max_duration or default_cap(),
    )
    try:
        sampling = clean_sampling(record.get("sampling"))
    except ValueError as exc:
        raise HTTPException(400, f"this take file has a setting Yeufonic cannot use: {exc}") from exc
    record["sampling"] = json.dumps(sampling, sort_keys=True) if sampling else None
    record["vocal_harmony"] = _imported_harmony(harmony, take)
    # Its recording: the one that came with it, else the one in the library with its fingerprint, else named only.
    linked = None
    if source_id:
        linked = one("SELECT id, title FROM sources WHERE id = ?", (source_id,))
    elif isinstance(named, dict) and named.get("sha256"):
        linked = one("SELECT id, title FROM sources WHERE sha256 = ?", (str(named["sha256"]),))
    record["source_id"] = linked["id"] if linked else None
    record["recording_ref"] = json.dumps(named) if named and not linked else None
    # A recorded voice travels by name (app/recipe.py): matched against this install's voices, and named in the
    # answer when there is none of that name, as a LoRA that is not installed is.
    voice_name = str((recipe.get("take") or {}).get("voice") or "").strip()
    voice = next((v for v in persona.all() if v["name"] == voice_name), None) if voice_name else None
    record["voice_id"] = voice["id"] if voice else None
    settings = (recipe.get("take") or {}).get("voice_settings")
    record["voice_mix"] = _voice_mix(settings) if voice and isinstance(settings, dict) else None
    columns_out = list(record)
    execute(f"INSERT INTO takes({', '.join(columns_out)}) VALUES({', '.join(':' + c for c in columns_out)})", record)
    installed = set(ENGINE.options.get("loras") or []) if ENGINE.options_loaded else set()
    folder = loras.folder()
    if folder and folder.is_dir():
        installed |= {p.name for p in folder.iterdir() if p.is_file()}
    missing = [name for name in recipes.loras_named(record) if name not in installed]
    recording = "linked" if linked else ("missing" if named else None)
    log.info("Imported take '%s' (%s, %s) from a take file%s%s", record["title"], record["id"], record["kind"],
             {"linked": f", linked to the recording '{linked['title'] if linked else ''}'",
              "missing": ", its recording not on this PC"}.get(recording or "", ""),
             f"; not installed: {', '.join(missing)}" if missing else "")
    return {"id": record["id"], "title": record["title"], "kind": record["kind"], "missing_loras": missing,
            "missing_voice": voice_name if voice_name and not voice else None, "recording": recording}


AUDIO_SUFFIXES = {".flac", ".wav", ".mp3", ".ogg", ".m4a", ".aac", ".opus", ".aif", ".aiff", ".wma", ".mp4", ".webm",
                  ".mov", ".mkv", ".mid", ".midi"}


def _take_file_parts(files: list[tuple[str, bytes]]) -> tuple[dict, tuple[str, bytes] | None, tuple[str, bytes] | None]:
    """What an import holds: the recipe, the recording and the rendition, from a zip (the recipe, the rendition beside
    it, the recording under recording/) or loose files (a recipe and an audio file: the recording when the recipe
    names one, else the rendition; a file with the named recording's fingerprint is always the recording)."""
    entries: list[tuple[str, bytes]] = []
    for name, data in files:
        if name.lower().endswith(".zip"):
            try:
                with zipfile.ZipFile(io.BytesIO(data)) as zf:
                    for info in zf.infolist():
                        if info.is_dir() or info.file_size > config.MAX_UPLOAD_MB * 1024 * 1024:
                            continue
                        entries.append((info.filename, zf.read(info)))
            except zipfile.BadZipFile as exc:
                raise HTTPException(400, f"“{name}” is not a zip Yeufonic can read") from exc
        else:
            entries.append((name, data))
    recipe = None
    for name, data in entries:
        if name.lower().endswith(".json") and "/" not in name.strip("/").replace("\\", "/"):
            try:
                parsed = json.loads(data.decode("utf-8"))
            except (UnicodeDecodeError, ValueError):
                continue
            if isinstance(parsed, dict) and parsed.get("format") == recipes.FORMAT:
                recipe = parsed
                break
    if recipe is None:
        raise HTTPException(400, "there is no Yeufonic take file in this import")
    named = (recipe.get("take") or {}).get("recording")
    named_sha = named.get("sha256") if isinstance(named, dict) else None
    audio = [(n, d) for n, d in entries if Path(n).suffix.lower() in AUDIO_SUFFIXES]
    recording = rendition = None
    for name, data in audio:
        under = name.replace("\\", "/").startswith("recording/")
        fingerprint = named_sha and hashlib.sha256(data).hexdigest() == named_sha
        if (under or fingerprint) and recording is None:
            recording = (Path(name).name, data)
        elif "/" in name.replace("\\", "/"):
            continue            # a DAW zip's stems and the like: not the take itself
        elif rendition is None:
            rendition = (Path(name).name, data)
    loose = not any(n.lower().endswith(".zip") for n, _ in files)
    if loose and recording is None and rendition is not None and isinstance(named, dict):
        recording, rendition = rendition, None
    return recipe, recording, rendition


async def _attach_rendition(take_id: str, name: str, data: bytes) -> None:
    """The audio that came with an imported take, made its own: kept as a FLAC in the take's folder, the take done."""
    take = one("SELECT * FROM takes WHERE id = ?", (take_id,))
    config.WORK_DIR.mkdir(parents=True, exist_ok=True)
    tmp = config.WORK_DIR / f"import-{take_id}-{uuid.uuid4().hex[:8]}{Path(name).suffix.lower() or '.audio'}"
    dest = library.take_audio_path(take_id, take["title"])
    dest.parent.mkdir(parents=True, exist_ok=True)
    try:
        tmp.write_bytes(data)
        if tmp.suffix == ".flac":
            shutil.copyfile(tmp, dest)
        else:
            await asyncio.to_thread(subprocess.run, ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(tmp),
                                                     "-vn", "-c:a", "flac", str(dest)],
                                    check=True, capture_output=True, timeout=600)
    except (subprocess.SubprocessError, OSError) as exc:
        dest.unlink(missing_ok=True)
        raise HTTPException(400, f"could not read the audio “{name}” that came with the take") from exc
    finally:
        tmp.unlink(missing_ok=True)
    duration = await asyncio.to_thread(audio_duration, dest)
    level = await asyncio.to_thread(library.loudness, dest)
    execute("UPDATE takes SET status = 'done', audio_path = ?, duration = ?, finished_at = ?, loudness = ?, error = NULL "
            "WHERE id = ?", (str(dest), duration, time.time(), level, take_id))
    library.write_take_note(one("SELECT * FROM takes WHERE id = ?", (take_id,)), dest)


@app.post("/api/takes/import-file")
async def import_take_file(files: list[UploadFile] = File(...), space_id: str = Form(DEFAULT_SPACE, max_length=64)) -> dict:
    """Import take from files (#60): a zip from Save (the recipe, the rendition, the recording under recording/), or
    a recipe chosen with its recording.  The recording joins the library (or the one already there with its
    fingerprint is used) and the take is linked to it; a rendition makes the take done with that audio."""
    got: list[tuple[str, bytes]] = []
    limit = config.MAX_UPLOAD_MB * 1024 * 1024
    for upload in files:
        data = await upload.read()
        if len(data) > limit:
            raise HTTPException(413, f"That file is larger than {config.MAX_UPLOAD_MB} MB.")
        got.append((upload.filename or "file", data))
    recipe, recording, rendition = _take_file_parts(got)
    source_id = None
    if recording:
        named = (recipe.get("take") or {}).get("recording")
        title = (named.get("title") if isinstance(named, dict) else None) or Path(recording[0]).stem
        stored = await upload_source(file=UploadFile(io.BytesIO(recording[1]), filename=recording[0]),
                                     title=title[:200], origin="upload", instrument=0)
        source_id = stored["id"]
    answer = _import_recipe(recipe, space_id, source_id=source_id)
    if rendition:
        await _attach_rendition(answer["id"], rendition[0], rendition[1])
    answer["rendition"] = bool(rendition)
    return answer


def _link_waiting_takes(source: dict) -> int:
    """Takes imported without their recording (recording_ref) that name this one, by its fingerprint, linked to it."""
    waiting = [row for row in rows("SELECT id, recording_ref FROM takes WHERE source_id IS NULL AND recording_ref IS NOT NULL")
               if (lambda ref: isinstance(ref, dict) and ref.get("sha256") == source["sha256"])(_json_or_none(row["recording_ref"]))]
    for row in waiting:
        execute("UPDATE takes SET source_id = ?, recording_ref = NULL WHERE id = ?", (source["id"], row["id"]))
    if waiting:
        log.info("Linked %d imported take(s) to the recording '%s' (%s)", len(waiting), source.get("title"), source["id"])
    return len(waiting)


def _json_or_none(text: str | None):
    try:
        return json.loads(text) if text else None
    except (TypeError, ValueError):
        return None


class TakeRecordingIn(BaseModel):
    source_id: str = Field(..., max_length=64)


@app.post("/api/takes/{take_id}/recording")
def link_take_recording(take_id: str, body: TakeRecordingIn) -> dict:
    """Give a take imported without its recording one from the library (#60)."""
    take = one("SELECT id, kind FROM takes WHERE id = ?", (take_id,))
    source = one("SELECT id, title FROM sources WHERE id = ?", (body.source_id,))
    if not take or not source:
        raise HTTPException(404, "no such take or recording")
    execute("UPDATE takes SET source_id = ?, recording_ref = NULL WHERE id = ?", (source["id"], take_id))
    log.info("Linked take %s to the recording '%s' (%s)", take_id, source["title"], source["id"])
    return {"id": take_id, "source_id": source["id"]}


_PENDING_EXPORTS: dict[str, dict] = {}


@app.post("/api/takes/{take_id}/export-mastered")
async def export_mastered_take(
    take_id: str,
    format: str = Query("flac"),
    prepare: bool = Query(False),
    click: bool = Query(False),
    animated: bool = Query(False),
    film: str | None = Query(None),
    audio_file: UploadFile = File(...)
):
    """Export take with exact mastering DSP rendered in browser via OfflineAudioContext,
    tagging and encoding to the requested format (FLAC, MP3, WAV, or MP4 with optional animated video).
    `film` is which of the take's music videos, rather than the newest of the whole song.
    If prepare=True, returns JSON {"download_url": ...} so browser triggers a native HTTP download prompt."""
    fmt = _save_format(format.lower())
    if film and not _film_file(take_id, film):
        raise HTTPException(404, "no such video")
    take = one("SELECT audio_path, title, kind, lyrics, parent_id, abc, end_fade FROM takes WHERE id = ?", (take_id,))
    if not take or not take["audio_path"] or not Path(take["audio_path"]).exists():
        raise HTTPException(404, "no audio for this take")

    media = "video/mp4" if fmt == VIDEO_FORMAT else SAVE_FORMATS[fmt][0]
    safe = "".join(ch for ch in (take["title"] or "take") if ch.isalnum() or ch in " -_")[:60].strip() or "take"
    if film:
        safe = f"{safe} ({film.replace('/', ' ')})"

    config.WORK_DIR.mkdir(parents=True, exist_ok=True)
    temp_wav = config.WORK_DIR / f"upload-master-{take_id}-{uuid.uuid4().hex[:8]}.wav"
    out = config.WORK_DIR / f"save-master-{take_id}-{uuid.uuid4().hex[:8]}.{fmt}"
    click_out = config.WORK_DIR / f"save-master-click-{take_id}-{uuid.uuid4().hex[:8]}.mp3" if click else None

    try:
        content = await audio_file.read()
        temp_wav.write_bytes(content)
        # The upload was rendered by the rack's own chain, as a 24-bit WAV: tagged, encoded or remuxed onto the video.
        _save_copy(take_id, take, temp_wav, out, fmt, deep=True, animated=bool(animated and fmt == VIDEO_FORMAT), film=film)
        if click_out is not None:
            hint = clicktrack.parse_abc_bpm(take["abc"]) if "abc" in take.keys() else None
            try:
                await asyncio.to_thread(clicktrack.write_click_mp3, Path(take["audio_path"]), click_out,
                                        title=take["title"] or "", hint_bpm=hint, **_click_style())
            except clicktrack.ClickTrackError as exc:
                raise HTTPException(400, str(exc)) from None
    except HTTPException:
        out.unlink(missing_ok=True)
        if click_out is not None:
            click_out.unlink(missing_ok=True)
        raise
    except (subprocess.SubprocessError, OSError) as exc:
        out.unlink(missing_ok=True)
        if click_out is not None:
            click_out.unlink(missing_ok=True)
        log.warning("Could not convert uploaded mastered audio for take '%s' to %s: %s", take["title"] or take_id, fmt, exc)
        raise HTTPException(500, f"could not convert mastered take to {fmt.upper()}") from exc
    finally:
        temp_wav.unlink(missing_ok=True)

    if prepare:
        now = time.time()
        for old_tok, old_entry in list(_PENDING_EXPORTS.items()):
            if now - old_entry.get("time", 0) > 300:
                _PENDING_EXPORTS.pop(old_tok, None)
                try:
                    Path(old_entry["path"]).unlink(missing_ok=True)
                    if old_entry.get("click_path"):
                        Path(old_entry["click_path"]).unlink(missing_ok=True)
                except OSError:
                    pass
        token = uuid.uuid4().hex
        _PENDING_EXPORTS[token] = {
            "path": out,
            "media": media,
            "safe": safe,
            "fmt": fmt,
            "click_path": click_out,
            "click_name": f"{safe} - click.mp3" if click_out else None,
            "time": now,
        }
        return {"download_url": f"/api/takes/{take_id}/download-mastered?token={token}"}

    if click_out is not None:
        return _with_recipe(take_id, out, f"{safe}.{fmt}", include_recipe=False,
                            click_path=click_out, click_name=f"{safe} - click.mp3")
    return FileResponse(out, media_type=media, filename=f"{safe}.{fmt}",
                        headers={"Cache-Control": "no-cache, no-store, must-revalidate"},
                        background=BackgroundTask(out.unlink, missing_ok=True))


# 5.1 as written by the rack's Space module: six channels in WAV order (front left, front right, centre, LFE, back left,
# back right), encoded here as six-channel FLAC (players) or AC-3 at 640 kbps (TVs, soundbars, receivers).
SURROUND_FORMATS = {"flac": ("audio/flac", ["-c:a", "flac", "-compression_level", "8"]),
                    "ac3": ("audio/ac3", ["-c:a", "ac3", "-b:a", "640k"])}


@app.post("/api/takes/{take_id}/export-surround")
async def export_surround_take(take_id: str, format: str = Query("flac"), audio_file: UploadFile = File(...)) -> dict:
    """A take in 5.1, rendered in the browser by the rack (Space), encoded here.  Answers where to download it, as
    export-mastered does."""
    fmt = format.lower()
    if fmt not in SURROUND_FORMATS:
        raise HTTPException(400, f"format must be one of {', '.join(SURROUND_FORMATS)}")
    take = one("SELECT title FROM takes WHERE id = ?", (take_id,))
    if not take:
        raise HTTPException(404, "no such take")
    media, codec = SURROUND_FORMATS[fmt]
    safe = "".join(ch for ch in (take["title"] or "take") if ch.isalnum() or ch in " -_.")[:60].strip() or "take"
    safe = f"{safe} (5.1)"
    config.WORK_DIR.mkdir(parents=True, exist_ok=True)
    temp_wav = config.WORK_DIR / f"upload-surround-{take_id}-{uuid.uuid4().hex[:8]}.wav"
    out = config.WORK_DIR / f"surround-{take_id}-{uuid.uuid4().hex[:8]}.{fmt}"
    try:
        temp_wav.write_bytes(await audio_file.read())
        # The channels are taken in the order written, whatever layout the WAV header would suggest.
        await asyncio.to_thread(subprocess.run, [
            "ffmpeg", "-v", "error", "-y", "-i", str(temp_wav), "-map_metadata", "-1",
            "-af", "channelmap=map=0|1|2|3|4|5:channel_layout=5.1", *codec,
            "-metadata", f"title={take['title'] or ''}", str(out)], capture_output=True, timeout=900, check=True)
    except (subprocess.SubprocessError, OSError) as exc:
        out.unlink(missing_ok=True)
        log.warning("Could not encode the 5.1 of '%s' as %s: %s", take["title"] or take_id, fmt, exc)
        raise HTTPException(500, f"could not encode the 5.1 as {fmt.upper()}") from exc
    finally:
        temp_wav.unlink(missing_ok=True)
    token = uuid.uuid4().hex
    _PENDING_EXPORTS[token] = {"path": out, "media": media, "safe": safe, "fmt": fmt, "time": time.time()}
    return {"download_url": f"/api/takes/{take_id}/download-mastered?token={token}"}


DAW_MOST_BYTES = 64 * 1024 * 1024    # a MIDI file, or a mastered WAV the rack rendered: far below this


@app.post("/api/takes/{take_id}/daw-bundle")
async def daw_bundle(take_id: str, midi_file: UploadFile | None = File(None),
                     master_file: UploadFile | None = File(None),
                     click: bool = Form(False)) -> dict:
    """One zip for a DAW (app/daw.py): the take as a 24-bit WAV, its newest finished stems, the score as ABC and as
    the MIDI file the page wrote from it, a chord chart, the take's recipe, and optionally a beat-tracked click MP3.
    `master_file` is the take as the mastering rack renders it, when the rack changes it; without it the take goes in
    as it is kept.  Answers where to download it, as export-mastered does."""
    take = one("SELECT * FROM takes WHERE id = ?", (take_id,))
    if not take or not take["audio_path"] or not Path(take["audio_path"]).exists():
        raise HTTPException(404, "no audio for this take")
    take = dict(take)
    safe = "".join(ch for ch in (take["title"] or "take") if ch.isalnum() or ch in " -_")[:60].strip() or "take"
    config.WORK_DIR.mkdir(parents=True, exist_ok=True)
    tag = uuid.uuid4().hex[:8]
    wav = config.WORK_DIR / f"daw-{take_id}-{tag}.wav"
    upload = config.WORK_DIR / f"daw-in-{take_id}-{tag}.wav"
    click_mp3 = config.WORK_DIR / f"daw-click-{take_id}-{tag}.mp3" if click else None
    out = config.WORK_DIR / f"daw-{take_id}-{tag}.zip"
    try:
        source = Path(take["audio_path"])
        if master_file is not None:
            data = await master_file.read()
            if len(data) > 4 * DAW_MOST_BYTES:
                raise HTTPException(413, "the mastered audio is too large")
            upload.write_bytes(data)
            source = upload
        await asyncio.to_thread(library.tagged_copy, source, wav, "wav", ["-c:a", "pcm_s24le"], take["title"] or "",
                                None, library.music_tags(take["abc"]), None, _end_fade_of(take))
        if click_mp3 is not None:
            hint = clicktrack.parse_abc_bpm(take.get("abc"))
            try:
                await asyncio.to_thread(clicktrack.write_click_mp3, Path(take["audio_path"]), click_mp3,
                                        title=take["title"] or "", hint_bpm=hint, **_click_style())
            except clicktrack.ClickTrackError as exc:
                raise HTTPException(400, str(exc)) from None
        midi_bytes = None
        if midi_file is not None:
            midi_bytes = await midi_file.read()
            if len(midi_bytes) > DAW_MOST_BYTES or midi_bytes[:4] != b"MThd":
                raise HTTPException(400, "that is not a MIDI file")
        stem_set = one("SELECT * FROM stem_sets WHERE take_id = ? AND status = 'done' ORDER BY created_at DESC LIMIT 1",
                       (take_id,))
        stems_in = [Path(stem_set["folder"]) / f["file"] for f in stem_files(dict(stem_set))] if stem_set else []
        recipe = _recipe_of(take_id)

        def write() -> None:
            with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as zf:
                zf.write(wav, f"{safe}.wav", compress_type=zipfile.ZIP_STORED)
                if click_mp3 is not None and click_mp3.is_file():
                    zf.write(click_mp3, f"{safe} - click.mp3", compress_type=zipfile.ZIP_STORED)
                for path in stems_in:
                    zf.write(path, f"stems/{path.name}", compress_type=zipfile.ZIP_STORED)
                if midi_bytes:
                    zf.writestr(f"{safe}.mid", midi_bytes)
                if (take["abc"] or "").strip():
                    zf.writestr(f"{safe}.abc", take["abc"])
                zf.writestr(f"{safe} - chart.txt", daw.chart(take))
                zf.writestr(recipes.filename(safe), json.dumps(recipe, indent=2, ensure_ascii=False))
        await asyncio.to_thread(write)
    except HTTPException:
        out.unlink(missing_ok=True)
        raise
    except (subprocess.SubprocessError, OSError) as exc:
        out.unlink(missing_ok=True)
        log.warning("Could not make the DAW bundle for '%s': %s", take["title"] or take_id, exc)
        raise HTTPException(500, "could not make the DAW bundle") from exc
    finally:
        wav.unlink(missing_ok=True)
        upload.unlink(missing_ok=True)
        if click_mp3 is not None:
            click_mp3.unlink(missing_ok=True)
    token = uuid.uuid4().hex
    _PENDING_EXPORTS[token] = {"path": out, "media": "application/zip", "safe": f"{safe} - DAW", "fmt": "zip",
                               "time": time.time()}
    return {"download_url": f"/api/takes/{take_id}/download-mastered?token={token}"}


@app.get("/api/takes/{take_id}/download-mastered")
def download_mastered_take(take_id: str, token: str = Query(...), recipe: bool = False,
                           recording: bool = False) -> FileResponse:
    """Serve prepared mastered export via direct HTTP GET, preserving native browser Save As prompts.  With
    `recipe` or a prepared click track, bundled in one zip."""
    entry = _PENDING_EXPORTS.pop(token, None)
    if not entry or not Path(entry["path"]).exists():
        raise HTTPException(404, "Export expired or not found")
    out_path = Path(entry["path"])
    click_path = Path(entry["click_path"]) if entry.get("click_path") and Path(entry["click_path"]).exists() else None
    if recipe or click_path is not None:
        return _with_recipe(take_id, out_path, f"{entry['safe']}.{entry['fmt']}", recording=recording,
                            include_recipe=bool(recipe),
                            click_path=click_path, click_name=entry.get("click_name"))
    return FileResponse(
        out_path,
        media_type=entry["media"],
        filename=f"{entry['safe']}.{entry['fmt']}",
        headers={"Cache-Control": "no-cache, no-store, must-revalidate"},
        background=BackgroundTask(out_path.unlink, missing_ok=True)
    )


class EndFadeIn(BaseModel):
    seconds: float | None = Field(None, ge=0.5, le=60.0)


@app.put("/api/takes/{take_id}/end-fade")
def set_end_fade(take_id: str, body: EndFadeIn) -> dict:
    """The fade over the take's last seconds, chosen in the player; empty for none.  Nothing is written to its audio:
    the player plays it, and a saved file has it."""
    if not execute("UPDATE takes SET end_fade = ? WHERE id = ?", (body.seconds, take_id)):
        raise HTTPException(404, "no such take")
    return {"id": take_id, "end_fade": body.seconds}


@app.post("/api/takes/{take_id}/normalise")
async def normalise_take(take_id: str, undo: bool = False) -> dict:
    """Bring a quiet take up to the usual loudness, or put back the level it was
    rendered at.  Only when asked: a take's audio is otherwise left as it came."""
    take = one("SELECT * FROM takes WHERE id = ?", (take_id,))
    if not take or not take["audio_path"] or not Path(take["audio_path"]).exists():
        raise HTTPException(404, "no audio for this take")
    if take["status"] != "done":
        raise HTTPException(409, "this take is busy")
    rendered = library.rendered_path(Path(take["audio_path"]))
    if not rendered.exists():
        raise HTTPException(404, "the file as rendered is missing")
    try:
        if undo:
            if not take["normalised"]:
                raise HTTPException(409, "this take has not been normalised")
            playing, target = rendered, None
        else:
            target = float(take["target_lufs"]) if take.get("target_lufs") is not None else library.normal_target()
            playing = await asyncio.to_thread(library.normalise, rendered, target)
    except PermissionError as exc:
        log.warning("Could not normalise take '%s': its file is open in another program (%s)", take["title"] or take_id, exc)
        raise HTTPException(409, "its audio file is open in another program; close it and try again") from exc
    except (subprocess.SubprocessError, OSError, RuntimeError) as exc:
        log.warning("Could not normalise take '%s': %s", take["title"] or take_id, exc)
        raise HTTPException(500, "could not normalise this take") from exc
    # The recorded level stays the one it was rendered at: that is what says whether
    # the render went wrong, and normalising does not change that.
    execute("UPDATE takes SET normalised = ?, normalised_to = ?, audio_path = ? WHERE id = ?",
            (0 if undo else 1, target, str(playing), take_id))
    if undo:
        # Gone if nothing has it open; a later render clears it otherwise.
        with contextlib.suppress(OSError):
            library.normalised_path(rendered).unlink(missing_ok=True)
    await asyncio.to_thread(ensure_peaks, playing)
    log.info("%s take '%s'", "Restored the rendered level of" if undo else "Normalised", take["title"] or take_id)
    return {"normalised": not undo}


@app.post("/api/takes/{take_id}/weak/dismiss")
def dismiss_weak(take_id: str) -> dict:
    """Listened to, and fine: the weak-render note on a normalised take goes."""
    if not execute("UPDATE takes SET weak_dismissed = 1 WHERE id = ?", (take_id,)):
        raise HTTPException(404, "no such take")
    return {"dismissed": True}


@app.post("/api/takes/{take_id}/note/dismiss")
def dismiss_note(take_id: str) -> dict:
    """Listened to, and the end is fine: the note that a take ran to the length cap, or stopped before its
    last section, goes."""
    if not execute("UPDATE takes SET note_dismissed = 1 WHERE id = ?", (take_id,)):
        raise HTTPException(404, "no such take")
    return {"dismissed": True}


@app.get("/api/takes/{take_id}/peaks")
def take_peaks(take_id: str) -> dict:
    take = one("SELECT audio_path FROM takes WHERE id = ?", (take_id,))
    if not take or not take["audio_path"] or not Path(take["audio_path"]).exists():
        raise HTTPException(404, "no audio for this take")
    result = ensure_peaks(Path(take["audio_path"]))
    if not result:
        raise HTTPException(500, "could not read the waveform")
    return result


def sweep_engine_input(max_age_hours: float = 24) -> None:
    """Let go of the copies the app has sent the engine and finished with.

    Everything the app uploads is written into the engine's input folder and, until
    now, nothing ever removed it: 634 MB had collected.  It is only ever a copy of
    something the app still holds, so anything a day old goes.  Directories are left
    alone — a training run caches its encoded latents in one, and rebuilding that
    costs twenty five seconds per corpus."""
    root = config.ENGINE_INPUT_DIR
    if not root or not root.is_dir():
        return
    cutoff = time.time() - max_age_hours * 3600
    removed = 0
    for entry in root.iterdir():
        try:
            if not entry.is_file() or entry.stat().st_mtime > cutoff:
                continue
            entry.unlink()
            removed += 1
        except OSError as exc:  # noqa: BLE001
            log.debug("could not remove %s: %s", entry, exc)
    if removed:
        log.info("removed %d finished uploads from the engine's input folder", removed)


def fill_source_durations() -> None:
    """Recordings added before the column existed: read each one's length once."""
    for source in rows("SELECT id, stored_path FROM sources WHERE duration IS NULL"):
        path = Path(source["stored_path"])
        if not path.exists():
            continue
        seconds = audio_duration(path)
        if seconds:
            execute("UPDATE sources SET duration = ? WHERE id = ?", (seconds, source["id"]))


_active_sf2_renders: dict[str, asyncio.Task] = {}
_sf2_render_lock = asyncio.Lock()


async def _ensure_source_midi_rendered(stored_p: Path, flac_p: Path, active_sf2: str) -> None:
    if flac_p.exists() and flac_p.stat().st_size > 0:
        return
    key = str(flac_p)
    async with _sf2_render_lock:
        if flac_p.exists() and flac_p.stat().st_size > 0:
            return
        task = _active_sf2_renders.get(key)
        if not task:
            task = asyncio.create_task(
                asyncio.to_thread(soundfonts.render_midi_to_audio, stored_p, flac_p, active_sf2)
            )
            _active_sf2_renders[key] = task
    try:
        await task
    finally:
        async with _sf2_render_lock:
            if _active_sf2_renders.get(key) is task:
                _active_sf2_renders.pop(key, None)


@app.get("/api/sources/{source_id}/peaks")
async def source_peaks(source_id: str, sf2: str | None = None) -> dict:
    """The waveform for a recording, cached beside it the way a take's is."""
    source = one("SELECT stored_path, filename FROM sources WHERE id = ?", (source_id,))
    if not source or not Path(source["stored_path"]).exists():
        raise HTTPException(404, "no audio for this recording")
    stored_p = Path(source["stored_path"])
    if (source.get("filename") or "").lower().endswith((".mid", ".midi")):
        active_sf2 = sf2 or soundfonts.get_active_sf2()
        if not active_sf2 or not (soundfonts.sf2_folder() / active_sf2).is_file():
            return {"columns": 128, "peaks": [0.0] * 128, "rms": [0.0] * 128}
        flac_p = stored_p.parent / f"{stored_p.stem}-{active_sf2}.flac"
        if not flac_p.exists() or flac_p.stat().st_size == 0:
            legacy_p = stored_p.with_suffix(".flac")
            if legacy_p.exists() and legacy_p.stat().st_size > 0 and sf2 is None:
                flac_p = legacy_p
        if flac_p.exists():
            peaks = ensure_peaks(flac_p)
            if peaks:
                return peaks
        try:
            await _ensure_source_midi_rendered(stored_p, flac_p, active_sf2)
            peaks = ensure_peaks(flac_p)
            if peaks:
                return peaks
        except Exception as exc:
            log.warning("Could not render peaks for MIDI %s: %s", source_id, exc)
        return {"columns": 128, "peaks": [0.0] * 128, "rms": [0.0] * 128}
    result = ensure_peaks(stored_p)
    if not result:
        raise HTTPException(500, "could not read the waveform")
    return result


@app.get("/api/sources/{source_id}/audio")
def source_audio(source_id: str, format: str | None = None) -> FileResponse:
    source = one("SELECT stored_path, filename FROM sources WHERE id = ?", (source_id,))
    if not source or not Path(source["stored_path"]).exists():
        raise HTTPException(404, "no audio for this source")
    stored_p = Path(source["stored_path"])
    is_midi = (source.get("filename") or "").lower().endswith((".mid", ".midi"))
    if is_midi and format == "audio":
        active_sf2 = soundfonts.get_active_sf2()
        if not active_sf2 or not (soundfonts.sf2_folder() / active_sf2).is_file():
            raise HTTPException(503, "No .sf2 SoundFont available to render MIDI. Place .sf2 files in data/models/soundfonts/sf2.")
        flac_p = stored_p.parent / f"{stored_p.stem}-{active_sf2}.flac"
        if not flac_p.exists() or flac_p.stat().st_size == 0:
            soundfonts.render_midi_to_audio(stored_p, flac_p, sf2_filename=active_sf2)
        return FileResponse(flac_p, filename=Path(source["filename"]).stem + ".flac", media_type="audio/flac")
    media_type = "audio/midi" if is_midi else None
    return FileResponse(stored_p, filename=source["filename"], media_type=media_type)


@app.get("/api/sources/{source_id}/rendered-audio")
async def source_rendered_audio(source_id: str, sf2: str | None = None) -> FileResponse:
    """The high-fidelity SoundFont-rendered audio for a MIDI source, or native audio for non-MIDI."""
    source = one("SELECT stored_path, filename FROM sources WHERE id = ?", (source_id,))
    if not source or not Path(source["stored_path"]).exists():
        raise HTTPException(404, "no audio for this source")
    stored_p = Path(source["stored_path"])
    if not (source.get("filename") or "").lower().endswith((".mid", ".midi")):
        return FileResponse(stored_p, filename=source["filename"])

    active_sf2 = sf2 or soundfonts.get_active_sf2()
    if not active_sf2 or not (soundfonts.sf2_folder() / active_sf2).is_file():
        raise HTTPException(503, "No .sf2 SoundFont available to render MIDI. Place .sf2 files in data/models/soundfonts/sf2.")

    flac_p = stored_p.parent / f"{stored_p.stem}-{active_sf2}.flac"
    if not flac_p.exists() or flac_p.stat().st_size == 0:
        try:
            await _ensure_source_midi_rendered(stored_p, flac_p, active_sf2)
        except Exception as exc:
            log.exception("Failed to render MIDI audio for %s with %s", source_id, active_sf2)
            raise HTTPException(500, f"Failed to render MIDI audio: {exc}")
    rendered_filename = f"{Path(source['filename']).stem}-{active_sf2}.flac"
    return FileResponse(flac_p, filename=rendered_filename, media_type="audio/flac")


@app.post("/api/sources/{source_id}/render-audio")
async def render_source_audio(source_id: str, sf2: str | None = None) -> dict:
    source = one("SELECT stored_path, filename FROM sources WHERE id = ?", (source_id,))
    if not source or not Path(source["stored_path"]).exists():
        raise HTTPException(404, "no audio for this source")
    stored_p = Path(source["stored_path"])
    if not (source.get("filename") or "").lower().endswith((".mid", ".midi")):
        raise HTTPException(400, "source is not a MIDI file")
    active_sf2 = sf2 or soundfonts.get_active_sf2()
    if not active_sf2 or not (soundfonts.sf2_folder() / active_sf2).is_file():
        raise HTTPException(503, "No .sf2 SoundFont available to render MIDI. Place .sf2 files in data/models/soundfonts/sf2.")
    flac_p = stored_p.parent / f"{stored_p.stem}-{active_sf2}.flac"
    await asyncio.to_thread(soundfonts.render_midi_to_audio, stored_p, flac_p, active_sf2)
    peaks = library.ensure_peaks(flac_p)
    return {"status": "ok", "audio_path": str(flac_p), "soundfont": active_sf2, "has_peaks": peaks is not None}



# ---------------------------------------------------------------------- jobs
@app.post("/api/queue/{kind}/{job_id}/cancel")
async def cancel_waiting_job(kind: str, job_id: str) -> dict:
    """Take a job out of Up next before it starts.  One already running is stopped
    from the job card instead."""
    return {"cancelled": await jobs.cancel_waiting(kind, job_id)}


@app.post("/api/jobs/current/cancel")
async def cancel_current_job() -> dict:
    stopped = await jobs.cancel_current()
    return {"cancelled": bool(stopped), "job": stopped}


@app.post("/api/engine/interrupt")
async def interrupt() -> dict:
    """Stops whatever the engine is running, including work this app did not send."""
    await ENGINE.interrupt()
    return {"interrupted": True}


# ------------------------------------------------------------------- settings
@app.get("/api/settings")
def get_settings() -> dict:
    return {"settings": settings_payload()}


# Asking the provider whether it can draw take pictures, after its settings change: held until it ends.
_ART_RECHECK: set = set()


@app.put("/api/settings")
async def put_setting(body: SettingIn) -> dict:
    spec = next((item for item in SETTINGS_SPEC if item["key"] == body.key), None)
    if spec and spec.get("max_length") and len(body.value) > spec["max_length"]:
        raise HTTPException(400, f"{spec['label']}: at most {spec['max_length']} characters")
    save_setting(body.key, body.value)
    if body.key.startswith("llm."):
        llm.reset_session_state()
    if body.key.startswith(("llm.", "art.")):
        artwork.clear_failures()
        task = asyncio.create_task(artwork.check_external(force=True))   # can the provider now draw pictures
        _ART_RECHECK.add(task)
        task.add_done_callback(_ART_RECHECK.discard)
    return {"settings": settings_payload(), "llm_status": llm.alert_state()}


class CustomThemeIn(BaseModel):
    name: str
    base: str = "studio"
    colors: dict[str, str] = Field(default_factory=dict)
    gradients: dict[str, dict[str, str]] = Field(default_factory=dict)
    apply: bool = False


class CustomThemeUpdateIn(BaseModel):
    name: str | None = None
    base: str | None = None
    colors: dict[str, str] | None = None
    gradients: dict[str, dict[str, str]] | None = None
    apply: bool = False


@app.get("/api/themes")
def get_custom_themes() -> dict:
    return {
        "themes": themes.list_themes(),
        "tokens": list(themes.COLOR_TOKENS),
        "gradient_tokens": list(themes.GRADIENT_TOKENS),
    }


@app.post("/api/themes")
def create_custom_theme(body: CustomThemeIn) -> dict:
    try:
        created = themes.create_theme(body.name, body.base, body.colors, body.gradients)
    except ValueError as err:
        raise HTTPException(400, str(err)) from err
    if body.apply:
        save_setting("appearance.theme", f"custom:{created['id']}")
    return {"theme": created, "themes": themes.list_themes(), "settings": settings_payload()}


@app.post("/api/themes/import")
async def import_custom_theme(request: Request) -> dict:
    try:
        raw = await request.json()
    except Exception as err:
        raise HTTPException(400, "Invalid theme JSON file.") from err
    if not isinstance(raw, dict):
        raise HTTPException(400, "Invalid theme JSON file.")
    apply_now = bool(raw.get("apply"))
    payload = raw["theme"] if isinstance(raw.get("theme"), dict) else raw
    try:
        created = themes.import_theme(payload)
    except ValueError as err:
        raise HTTPException(400, str(err)) from err
    if apply_now:
        save_setting("appearance.theme", f"custom:{created['id']}")
    return {"theme": created, "themes": themes.list_themes(), "settings": settings_payload()}


@app.get("/api/themes/{theme_id}/export")
def export_custom_theme(theme_id: str) -> Response:
    try:
        exported = themes.export_theme(theme_id)
    except KeyError as err:
        raise HTTPException(404, "Custom theme not found") from err
    filename = themes.theme_filename(exported["name"])
    return Response(
        content=json.dumps(exported, indent=2, ensure_ascii=False) + "\n",
        media_type="application/json",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@app.put("/api/themes/{theme_id}")
def update_custom_theme(theme_id: str, body: CustomThemeUpdateIn) -> dict:
    try:
        updated = themes.update_theme(
            theme_id,
            name=body.name,
            base=body.base,
            colors=body.colors,
            gradients=body.gradients,
        )
    except KeyError as err:
        raise HTTPException(404, "Custom theme not found") from err
    except ValueError as err:
        raise HTTPException(400, str(err)) from err
    if body.apply:
        save_setting("appearance.theme", f"custom:{updated['id']}")
    return {"theme": updated, "themes": themes.list_themes(), "settings": settings_payload()}


@app.delete("/api/themes/{theme_id}")
def delete_custom_theme(theme_id: str) -> dict:
    if not themes.delete_theme(theme_id):
        raise HTTPException(404, "Custom theme not found")
    if setting_value("appearance.theme") == f"custom:{theme_id}":
        save_setting("appearance.theme", "studio")
    return {"deleted": theme_id, "themes": themes.list_themes(), "settings": settings_payload()}


class LLMSessionActionIn(BaseModel):
    action: str = Field(..., pattern="^(local_session|resume_external|dismiss)$")


@app.post("/api/llm/session-fallback")
def llm_session_fallback(body: LLMSessionActionIn) -> dict:
    """Switch to local LLMs for the rest of this session, resume external LLM, or dismiss the alert."""
    if body.action == "local_session":
        return llm.set_session_local_only(True)
    if body.action == "resume_external":
        artwork.clear_failures()
        return llm.set_session_local_only(False)
    return llm.dismiss_alert()


@app.post("/api/settings/test-llm")
async def test_llm_settings(body: LLMTestIn | None = None) -> dict:
    """Test connection to the external LLM provider using current or provided settings."""
    override = None
    if body:
        override = {}
        if body.api_url is not None:
            override["api_url"] = body.api_url
        if body.api_key:   # empty means the saved key, which the page never sees
            override["api_key"] = body.api_key
        if body.model is not None:
            override["model"] = body.model
        if override:
            current = llm.get_config()
            current.update(override)
            override = current
    log.info("Testing external LLM connection via settings")
    try:
        res = await llm.test_connection(config_override=override)
        llm.reset_session_state()
        artwork.clear_failures()
        return res
    except Exception as exc:
        log.warning("External LLM connection test failed: %s", exc)
        raise HTTPException(400, f"Connection test failed: {exc}")


class LLMModelsIn(BaseModel):
    api_url: str | None = None
    api_key: str | None = None


@app.post("/api/settings/llm-models")
@app.get("/api/settings/llm-models")
async def list_llm_models(body: LLMModelsIn | None = None) -> dict:
    """Fetch available models from the external LLM provider."""
    override = None
    if body:
        override = {}
        if body.api_url is not None:
            override["api_url"] = body.api_url
        if body.api_key:   # empty means the saved key, which the page never sees
            override["api_key"] = body.api_key
        if override:
            current = llm.get_config()
            current.update(override)
            override = current
    try:
        models = await llm.fetch_models(config_override=override)
        return {"models": models}
    except Exception as exc:
        log.warning("Could not list LLM models: %s", exc)
        raise HTTPException(400, f"Could not list models: {exc}")


# ----------------------------------------------------------------------- stems
def _effective_stem_model(requested: str | None = None) -> str:
    if requested and requested in stems.MODELS:
        return requested
    engine = setting_value("stems.engine")
    configured = setting_value("stems.model")
    if configured in stems.MODELS and stems.MODELS[configured].get("engine") == engine:
        return configured
    return stems.default_model_for_engine(engine)


@app.get("/api/stems/options")
def stems_options() -> dict:
    engine = setting_value("stems.engine")
    model_rows = []
    for key, spec in stems.MODELS.items():
        missing = stems.missing_roformer_checkpoints(key)
        missing_mb = sum(m["size_mb"] for m in missing)
        model_rows.append({
            "id": key,
            "label": spec["label"],
            "stems": spec["stems"],
            "engine": spec["engine"],
            "missing_mb": missing_mb,
            "missing_label": stems.format_download_size(missing_mb) if missing_mb else "",
            "missing_models": [m["label"] for m in missing],
        })
    return {
        "available": stems.installed(),
        "engine": engine,
        "models": model_rows,
        "formats": stems.FORMATS,
        "default_dir": setting_value("stems.folder"),
        "default_format": setting_value("stems.format"),
        "default_model": _effective_stem_model(),
        "gpu_roformer": jobs._can_separate_on_engine("bs_roformer"),
        "threads": stems.DEFAULT_THREADS,
        "avg_seconds": float(get_setting("avg_stems_seconds", "0") or 0),
    }


def _roformer_download_needed(model: str, wanted: list[str]) -> dict | None:
    if not any(s != jobs.HARMONY_STEMS for s in wanted):
        return None
    missing = stems.missing_roformer_checkpoints(model)
    if not missing:
        return None
    total_mb = sum(m["size_mb"] for m in missing)
    size_label = stems.format_download_size(total_mb)
    names = " + ".join(m["label"] for m in missing)
    return {
        "detail": f"This preset requires downloading {names} ({size_label}, one-time download).",
        "needs_download": True,
        "models": missing,
        "size_mb": total_mb,
        "size_label": size_label,
    }


def queue_stems(kind: str, ref_id: str, body: StemsIn) -> dict | JSONResponse:
    if kind == "take":
        item = one("SELECT id, title, audio_path, status, vocal_harmony FROM takes WHERE id = ?", (ref_id,))
        if not item:
            raise HTTPException(404, "no such take")
        if not item["audio_path"] or not Path(item["audio_path"]).exists():
            raise HTTPException(400, "this take has no audio yet")
        take_id, source_id = item["id"], None
    else:
        item = one("SELECT id, title, filename, stored_path FROM sources WHERE id = ?", (ref_id,))
        if not item:
            raise HTTPException(404, "no such source")
        if (item.get("filename") or "").lower().endswith((".mid", ".midi")):
            raise HTTPException(400, "Stem separation requires an audio recording, not a MIDI file.")
        if not Path(item["stored_path"]).exists():
            raise HTTPException(400, "the file for this recording is missing")
        take_id, source_id = None, item["id"]
    if not stems.installed():
        raise HTTPException(503, "demucs is not installed in this container")
    # An explicit choice wins; otherwise the Settings panel decides.
    model = _effective_stem_model(body.model)
    allowed = stems.MODELS[model]["stems"]
    # Its harmony voices too, each a stem (#90), for a take whose harmony was made here; alone, or beside some of
    # the separator's.
    harmonies = kind == "take" and jobs.HARMONY_STEMS in body.stems and jobs.harmony_stems_ready(item)
    wanted = [s for s in body.stems if s in allowed] or ([] if harmonies else list(allowed))
    if harmonies:
        wanted.append(jobs.HARMONY_STEMS)
    if not body.download_ok:
        gate = _roformer_download_needed(model, wanted)
        if gate:
            return JSONResponse(gate, status_code=409)
    fmt = body.format if body.format in stems.FORMATS else setting_value("stems.format")
    if fmt not in stems.FORMATS:
        fmt = "wav"
    set_id = uuid.uuid4().hex[:12]
    # Default destination, or an override that must stay inside the data folder so
    # it survives a container rebuild and lands in the backup.
    wanted_dir = (body.save_dir or "").strip() or setting_value("stems.folder")
    dest = Path(wanted_dir) / f"{slugify(item['title'])}-{set_id}"
    if not inside(dest, config.DATA_DIR):
        raise HTTPException(400, f"the save folder must be inside {config.DATA_DIR}")
    execute(
        """INSERT INTO stem_sets(id, take_id, source_id, title, model, wanted, fmt, status, created_at, folder)
           VALUES(?, ?, ?, ?, ?, ?, ?, 'queued', ?, ?)""",
        (set_id, take_id, source_id, item["title"], model, ",".join(wanted), fmt, time.time(), str(dest)),
    )
    return {"id": set_id, "model": model, "stems": wanted, "format": fmt, "status": "queued"}


@app.post("/api/takes/{take_id}/stems")
async def take_stems(take_id: str, body: StemsIn):
    result = queue_stems("take", take_id, body)
    if isinstance(result, JSONResponse):
        return result
    await STEM_QUEUE.put({"id": result["id"]})
    log.info("Queued stem separation for take %s (%s, model=%s, wanted=%s)", take_id, result["id"], body.model, body.stems or "all")
    return result


@app.post("/api/sources/{source_id}/stems")
async def source_stems(source_id: str, body: StemsIn):
    result = queue_stems("source", source_id, body)
    if isinstance(result, JSONResponse):
        return result
    await STEM_QUEUE.put({"id": result["id"]})
    log.info("Queued stem separation for source %s (%s, model=%s, wanted=%s)", source_id, result["id"], body.model, body.stems or "all")
    return result


@app.post("/api/sources/{source_id}/lyrics")
async def source_lyrics(source_id: str) -> dict:
    """Hear the words in a recording.  Separating the vocal and listening to it
    takes minutes, so it is asked for rather than done with every transcription,
    and it runs in the CPU lane beside stems, leaving the GPU free."""
    source = one("SELECT * FROM sources WHERE id = ?", (source_id,))
    if not source:
        raise HTTPException(404, "no such recording")
    if (source.get("filename") or "").lower().endswith((".mid", ".midi")):
        raise HTTPException(400, "Lyrics extraction with Whisper requires an audio recording, not a MIDI file.")
    if source.get("instrument"):
        raise HTTPException(400, "This recording was played on an instrument, so it has no words to hear. Use Write lyrics.")
    if not Path(source["stored_path"]).exists():
        raise HTTPException(400, "the file for this recording is missing")
    if source["lyrics_state"] in ("queued", "running"):
        return {"state": source["lyrics_state"], "progress": source["lyrics_progress"]}
    execute("UPDATE sources SET lyrics_state = 'queued', lyrics_error = NULL, lyrics_progress = 0,"
            " lyrics_stage = 'Waiting' WHERE id = ?", (source_id,))
    await STEM_QUEUE.put({"kind": "lyrics", "id": source_id})
    log.info("Queued lyrics extraction for source '%s' (%s)", source.get("title") or source_id, source_id)
    return {"state": "queued", "progress": 0.0}


class SourceStyleIn(BaseModel):
    instrumental: bool = False


@app.post("/api/sources/{source_id}/style")
async def source_style(source_id: str, body: SourceStyleIn) -> dict:
    """What a recording sounds like, as a style.  Heard on the processor in a few seconds, so it is answered here
    rather than queued.  The tempo is the recording's score's where it has one, and otherwise found from its beats."""
    source = one("SELECT title, stored_path, filename, abc FROM sources WHERE id = ?", (source_id,))
    if not source:
        raise HTTPException(404, "no such recording")
    path = Path(source["stored_path"])
    if (source.get("filename") or "").lower().endswith((".mid", ".midi")):
        raise HTTPException(400, "a MIDI file has no sound to hear a style in")
    if not path.exists():
        raise HTTPException(400, "the file for this recording is missing")
    try:
        heard = await asyncio.to_thread(heardstyle.listen, path)
    except heardstyle.HeardStyleError as exc:
        log.warning("The style of '%s' could not be heard: %s", source["title"] or source_id, exc)
        raise HTTPException(400, str(exc)) from None
    bpm = identities.key_and_tempo(source["abc"] or "")[1]
    if not bpm:
        try:
            bpm = (await asyncio.to_thread(clicktrack.detect_beats, path)).get("bpm")
        except clicktrack.ClickTrackError as exc:
            log.warning("The tempo of '%s' could not be found, so its style goes without one: %s", source["title"] or source_id, exc)
    style = heardstyle.style_of(heard, bpm, sung=not body.instrumental)
    log.info("Heard the style of '%s': %s", source["title"] or source_id, style)
    return {"style": style}


@app.post("/api/sources/{source_id}/lyrics/own")
def source_own_lyrics(source_id: str) -> dict:
    """Give a recording made from a take that take's own words again, in place of any heard in it since."""
    source = one("SELECT * FROM sources WHERE id = ?", (source_id,))
    if not source:
        raise HTTPException(404, "no such recording")
    words = _own_words(source)
    if not words:
        raise HTTPException(400, "This recording was not made from a take whose words are known.")
    if source["lyrics_state"] in ("queued", "running"):
        raise HTTPException(409, "The words are being extracted. Stop that first.")
    execute("UPDATE sources SET lyrics = ?, lyrics_state = 'done', lyrics_error = NULL, lyrics_stage = NULL,"
            " lyrics_method = ?, lyrics_match = NULL WHERE id = ?", (words, FROM_ITS_TAKE, source_id))
    log.info("Lyrics for '%s': the words of the take it was made from, put back", source.get("title") or source_id)
    return source_lyrics_state(source_id)


@app.get("/api/sources/{source_id}/lyrics")
def source_lyrics_state(source_id: str) -> dict:
    """What the job is doing, and the words once it has them."""
    source = one("SELECT * FROM sources WHERE id = ?", (source_id,))
    if not source:
        raise HTTPException(404, "no such recording")
    # The words last used for a cover of this recording, for one whose words were typed or pasted and
    # never heard: the recording has none of its own, and the next cover is likely to want the same.
    last_used = one(
        "SELECT lyrics FROM takes WHERE source_id = ? AND kind = 'cover' AND TRIM(COALESCE(lyrics, '')) != ''"
        " ORDER BY created_at DESC LIMIT 1", (source_id,))
    raw_match = source.get("lyrics_match")
    try:
        lyrics_match = json.loads(raw_match) if raw_match else None
    except (TypeError, ValueError):
        lyrics_match = None
    return {
        "state": source["lyrics_state"],
        "progress": source["lyrics_progress"],
        "stage": source["lyrics_stage"],
        "error": source["lyrics_error"],
        "lyrics": source["lyrics"],
        "last_used": last_used["lyrics"] if last_used else None,
        # Exact, where anything heard is a guess: the words of the take this recording was made from.
        "own": _own_words(source) or None,
        # Whisper, or the external LLM timed by Whisper, or Whisper with the reason
        # the LLM was not used.  None for lyrics heard before this was recorded.
        "method": source["lyrics_method"],
        "match": lyrics_match,
    }


@app.delete("/api/sources/{source_id}/lyrics")
def stop_source_lyrics(source_id: str) -> dict:
    """Stop a running job.  A queued one never starts; a running one is the task
    the CPU lane is holding."""
    source = one("SELECT * FROM sources WHERE id = ?", (source_id,))
    if not source:
        raise HTTPException(404, "no such recording")
    if source["lyrics_state"] == "running" and CURRENT_STEMS.get("id") == source_id:
        CURRENT_STEMS["task"].cancel()
    elif source["lyrics_state"] == "queued":
        execute("UPDATE sources SET lyrics_state = 'failed', lyrics_error = 'cancelled',"
                " lyrics_stage = NULL WHERE id = ?", (source_id,))
    return {"state": "cancelled"}


def stem_files(item: dict) -> list[dict]:
    if not item.get("folder"):
        return []
    folder = Path(item["folder"])
    if not folder.is_dir():
        return []
    return [
        {"name": path.stem, "file": path.name, "bytes": path.stat().st_size}
        for path in sorted(folder.glob(f"*.{item['fmt']}"))
    ]


@app.get("/api/stem-sets")
def list_stem_sets(take_id: str | None = None, source_id: str | None = None) -> list[dict]:
    if take_id:
        sets = rows("SELECT * FROM stem_sets WHERE take_id = ? ORDER BY created_at DESC", (take_id,))
    elif source_id:
        sets = rows("SELECT * FROM stem_sets WHERE source_id = ? ORDER BY created_at DESC", (source_id,))
    else:
        sets = rows("SELECT * FROM stem_sets ORDER BY created_at DESC LIMIT 100")
    for item in sets:
        item["files"] = stem_files(item) if item["status"] == "done" else []
    return sets


def _build_zip(files: list[Path]) -> Path:
    config.WORK_DIR.mkdir(parents=True, exist_ok=True)
    fd, name = tempfile.mkstemp(dir=config.WORK_DIR, prefix="zip-", suffix=".zip")
    os.close(fd)
    with zipfile.ZipFile(name, "w", zipfile.ZIP_STORED) as archive:
        for path in files:
            archive.write(path, arcname=path.name)
    return Path(name)


@app.get("/api/stem-sets/{set_id}/zip")
def stem_zip(set_id: str) -> FileResponse:
    item = one("SELECT * FROM stem_sets WHERE id = ?", (set_id,))
    if not item or not item["folder"]:
        raise HTTPException(404, "no such stem set")
    files = [Path(item["folder"]) / f["file"] for f in stem_files(item)]
    if not files:
        raise HTTPException(404, "this stem set has no files")
    archive = _build_zip(files)
    safe = "".join(ch for ch in (item["title"] or "stems") if ch.isalnum() or ch in " -_")[:60].strip() or "stems"
    return FileResponse(archive, media_type="application/zip", filename=f"{safe} stems.zip",
                        background=BackgroundTask(archive.unlink, missing_ok=True))


def _stem_path(set_id: str, name: str) -> Path:
    """Only names the set actually holds.  Nothing built from the request is trusted."""
    item = one("SELECT * FROM stem_sets WHERE id = ?", (set_id,))
    if not item or not item["folder"]:
        raise HTTPException(404, "no such stem set")
    if name not in {f["file"] for f in stem_files(item)}:
        raise HTTPException(404, "no such stem")
    return Path(item["folder"]) / name


@app.get("/api/stem-sets/{set_id}/{name}/peaks")
def stem_peaks(set_id: str, name: str) -> dict:
    result = ensure_peaks(_stem_path(set_id, name))
    if not result:
        raise HTTPException(500, "could not read the waveform")
    return result


@app.get("/api/stem-sets/{set_id}/{name}")
def stem_file(set_id: str, name: str) -> FileResponse:
    return FileResponse(_stem_path(set_id, name), filename=name)


def _guide_vocal_info(take: dict | None, _seen: set[str] | None = None) -> tuple[Path, str] | None:
    """Return (vocal_path, mode) for a karaoke take.
    mode is 'exact' for sample-aligned stem-promoted takes (guide-vocal.flac beside the
    take or its parent stem set's vocals stem) and 'source' when falling back to a cover's
    extracted source vocal (<source>.vocals.flac or a source created via Use as a recording),
    which is beat-synced in the browser."""
    if not take or not take.get("karaoke"):
        return None
    seen = set(_seen) if _seen else set()
    tid = take.get("id") or ""
    if tid in seen:
        return None
    if tid:
        seen.add(tid)
    audio = Path(take["audio_path"]) if take.get("audio_path") else None
    if audio:
        folder = audio.parent
        for ext in ("flac", "wav", "mp3"):
            cand = folder / f"guide-vocal.{ext}"
            if cand.is_file():
                return cand, "exact"
    if take.get("karaoke") == "stem":
        raw_title = (take.get("title") or "").strip()
        while raw_title.endswith(" \u00b7 karaoke"):
            raw_title = raw_title[: -len(" \u00b7 karaoke")]
        base = _base_title(raw_title) if raw_title else ""
        candidates = [c for c in dict.fromkeys((raw_title, base)) if c]
        for cand_title in candidates:
            sets = rows(
                "SELECT * FROM stem_sets WHERE status = 'done' AND title = ? "
                "AND (take_id IS NULL OR take_id != ?) ORDER BY created_at DESC LIMIT 5",
                (cand_title, tid),
            )
            for s in sets:
                for f in stem_files(s):
                    if f["name"] == "vocals":
                        p = Path(s["folder"]) / f["file"]
                        if p.is_file():
                            return p, "exact"
    if take.get("source_id"):
        src = one("SELECT stored_path, take_id FROM sources WHERE id = ?", (take["source_id"],))
        if src and src.get("stored_path"):
            sp = Path(src["stored_path"])
            for ext in ("flac", "wav", "mp3"):
                cand = sp.with_suffix(f".vocals.{ext}")
                if cand.is_file():
                    return cand, "source"
        if src and src.get("take_id") and src["take_id"] not in seen:
            parent_take = one("SELECT * FROM takes WHERE id = ?", (src["take_id"],))
            if parent_take:
                if parent_take.get("karaoke"):
                    pinfo = _guide_vocal_info(parent_take, seen)
                    if pinfo:
                        return pinfo[0], "source"
                else:
                    pvoc = _find_existing_take_vocal(parent_take)
                    if pvoc:
                        return pvoc, "source"
    return None


def _guide_vocal_path(take: dict | None) -> Path | None:
    info = _guide_vocal_info(take)
    return info[0] if info else None


def _karaoke_separable_source(take: dict | None, _seen: set[str] | None = None) -> Path | None:
    """Return a vocal-bearing source audio file for a karaoke cover whose .vocals.flac has not
    yet been extracted, or None when the source is instrumental/MIDI or missing."""
    if not take or not take.get("karaoke") or not take.get("source_id"):
        return None
    seen = set(_seen) if _seen else set()
    tid = take.get("id") or ""
    if tid in seen:
        return None
    if tid:
        seen.add(tid)
    src = one(
        "SELECT id, stored_path, filename, instrument, take_id FROM sources WHERE id = ?",
        (take["source_id"],),
    )
    if not src or src.get("instrument") or (src.get("filename") or "").lower().endswith((".mid", ".midi")):
        return None
    if not src.get("stored_path"):
        return None
    if src.get("take_id"):
        pt = one("SELECT * FROM takes WHERE id = ?", (src["take_id"],))
        if not pt or pt.get("kind") == "instrumental":
            return None
        if pt.get("karaoke"):
            return _karaoke_separable_source(pt, seen)
        sp = Path(src["stored_path"])
        return sp if sp.is_file() else None
    sp = Path(src["stored_path"])
    return sp if sp.is_file() else None


def _guide_vocal_flags(take: dict | None) -> tuple[bool, bool]:
    """Return (has_guide_vocal, guide_vocal_ready) for a take."""
    ready = bool(_guide_vocal_path(take))
    if ready:
        return True, True
    return bool(_karaoke_separable_source(take)), False


async def _separate_source_vocal(
    src_audio: Path,
    on_progress=None,
    stop_event: threading.Event | None = None,
) -> Path:
    """Separate and cache `<stem>.vocals.flac` beside a recording for on-demand guide vocal and sync."""
    dest = vocal_path(src_audio)
    if dest.is_file():
        return dest
    work = config.WORK_DIR / f"guide-vocal-{uuid.uuid4().hex[:8]}"
    work.mkdir(parents=True, exist_ok=True)
    try:
        await jobs.separate_stems(
            src_audio,
            work,
            "htdemucs",
            ["vocals"],
            "flac",
            on_progress=on_progress,
            work_root=config.WORK_DIR,
        )
        if stop_event and stop_event.is_set():
            raise forced_align.ForcedAlignError("Cancelled")
        separated = next(iter(work.glob("vocals.*")), None)
        if not separated or not separated.is_file():
            raise forced_align.ForcedAlignError("The source vocal could not be separated")
        dest.parent.mkdir(parents=True, exist_ok=True)
        tmp = dest.with_suffix(".vocals.tmp")
        await asyncio.to_thread(shutil.copyfile, separated, tmp)
        tmp.replace(dest)
        return dest
    finally:
        shutil.rmtree(work, ignore_errors=True)


_GUIDE_PREP: dict[str, dict] = {}


def _build_beat_sync_pairs(take_beats: list[float], source_beats: list[float]) -> list[list[float]]:
    """Build piecewise-linear [take_t, source_t] anchors sampled every 4 beats so a cover's
    original source vocal stays aligned to the cover's tempo and intro offset."""
    return aligner.build_beat_sync_pairs(take_beats, source_beats)


@app.get("/api/takes/{take_id}/guide-vocal")
def take_guide_vocal(take_id: str) -> FileResponse:
    take = one("SELECT * FROM takes WHERE id = ?", (take_id,))
    if not take:
        raise HTTPException(404, "no such take")
    path = _guide_vocal_path(take)
    if not path:
        raise HTTPException(404, "no guide vocal for this take")
    return FileResponse(path, filename=path.name)


@app.get("/api/takes/{take_id}/guide-vocal/sync")
async def take_guide_vocal_sync(take_id: str) -> dict:
    """Return timing map for the take's guide vocal ('exact' for stem-promoted takes, or
    bar-level [take_t, source_t] pairs for cover source vocals)."""
    take = one("SELECT * FROM takes WHERE id = ?", (take_id,))
    if not take:
        raise HTTPException(404, "no such take")
    info = _guide_vocal_info(take)
    if not info:
        raise HTTPException(404, "no guide vocal for this take")
    _path, mode = info
    if mode == "exact" or not take.get("audio_path") or not take.get("source_id"):
        return {"mode": "exact"}
    src = one("SELECT stored_path, abc FROM sources WHERE id = ?", (take["source_id"],))
    if not src or not src.get("stored_path"):
        return {"mode": "exact"}
    take_audio = Path(take["audio_path"])
    src_audio = Path(src["stored_path"])
    if not take_audio.is_file() or not src_audio.is_file():
        return {"mode": "exact"}
    hint = clicktrack.parse_abc_bpm(take.get("abc") or src.get("abc"))
    bpb = aligner.abc_beats_per_bar(take.get("abc") or src.get("abc"))
    try:
        t_data = await asyncio.to_thread(clicktrack.detect_beats, take_audio, hint_bpm=hint)
        s_data = await asyncio.to_thread(clicktrack.detect_beats, src_audio, hint_bpm=hint)
    except clicktrack.ClickTrackError:
        return {"mode": "exact"}
    pairs = await asyncio.to_thread(
        aligner.solve_audio_beat_pairs,
        take_audio,
        t_data.get("beats") or [],
        src_audio,
        s_data.get("beats") or [],
        bpb,
    )
    if len(pairs) < 2:
        return {"mode": "exact"}
    return {"mode": "beats", "pairs": pairs}


async def _run_guide_vocal_prepare(take_id: str, sep_audio: Path) -> None:
    state = _GUIDE_PREP.get(take_id)
    if not state:
        return
    try:
        def on_progress(frac: float, stage: str = "Separating vocal") -> None:
            state["progress"] = max(0.05, min(0.99, float(frac)))
            state["stage"] = stage

        await _separate_source_vocal(sep_audio, on_progress=on_progress)
        state["progress"] = 1.0
        state["ready"] = True
        state["done"] = True
    except Exception as exc:  # noqa: BLE001
        log.warning("Guide vocal preparation failed for take %s: %s", take_id, exc)
        state["error"] = str(exc)
        state["done"] = True


@app.get("/api/takes/{take_id}/guide-vocal/prepare")
def get_take_guide_vocal_prepare(take_id: str) -> dict:
    take = one("SELECT * FROM takes WHERE id = ?", (take_id,))
    if not take:
        raise HTTPException(404, "no such take")
    if _guide_vocal_path(take):
        _GUIDE_PREP.pop(take_id, None)
        return {"ready": True, "running": False, "progress": 1.0}
    state = _GUIDE_PREP.get(take_id)
    if state and not state.get("done"):
        return {
            "ready": False,
            "running": True,
            "progress": state.get("progress") or 0.05,
            "stage": state.get("stage") or "Separating vocal",
        }
    if state and state.get("done"):
        err = state.get("error")
        _GUIDE_PREP.pop(take_id, None)
        if err:
            return {"ready": False, "running": False, "error": err}
        return {"ready": bool(_guide_vocal_path(take)), "running": False}
    return {"ready": False, "running": False}


@app.post("/api/takes/{take_id}/guide-vocal/prepare")
async def start_take_guide_vocal_prepare(take_id: str):
    take = one("SELECT * FROM takes WHERE id = ?", (take_id,))
    if not take:
        raise HTTPException(404, "no such take")
    if _guide_vocal_path(take):
        _GUIDE_PREP.pop(take_id, None)
        return {"ready": True, "running": False, "progress": 1.0}
    state = _GUIDE_PREP.get(take_id)
    if state and not state.get("done"):
        return JSONResponse(
            {"ready": False, "running": True, "progress": state.get("progress") or 0.05},
            status_code=202,
        )
    sep_audio = _karaoke_separable_source(take)
    if not sep_audio:
        raise HTTPException(404, "no guide vocal for this take")
    _GUIDE_PREP[take_id] = {"progress": 0.05, "stage": "Separating vocal", "ready": False, "done": False, "error": None}
    asyncio.create_task(_run_guide_vocal_prepare(take_id, sep_audio))
    return JSONResponse({"ready": False, "running": True, "progress": 0.05}, status_code=202)


def _find_existing_take_vocal(take: dict) -> Path | None:
    """Return an existing separated vocal stem for a sung take (harmony/vocal.flac or any done stem set)."""
    if take.get("audio_path"):
        try:
            src = jobs.harmony_source(take, "take")
            if src["fresh"] and src["vocal"].is_file():
                return src["vocal"]
        except vocalharmony.HarmonyError:
            pass
    sets = rows(
        "SELECT * FROM stem_sets WHERE status = 'done' AND take_id = ? ORDER BY created_at DESC LIMIT 5",
        (take["id"],),
    )
    for s in sets:
        for f in stem_files(s):
            if f["name"] == "vocals":
                p = Path(s["folder"]) / f["file"]
                if p.is_file():
                    return p
    return None


def _take_has_yue2_render(take: dict | None) -> bool:
    """True when the pre-RVC YuE2 render (`harmony/yue2.flac`) exists beside a take."""
    return bool(
        take
        and take.get("audio_path")
        and (jobs.harmony_parts(Path(take["audio_path"])) / "yue2.flac").is_file()
    )


def _harmony_vocal_is_from_voice(src: dict) -> bool:
    """True when `src["vocal"]` came from a recorded-voice conversion rather than full-mix separation."""
    try:
        was = json.loads(src["stamp"].read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return False
    return was.get("from") == jobs.FROM_VOICE


def _sync_fallback_source(take: dict) -> dict:
    """Harmony-style source descriptor writing to `vocal-sync.flac` so `harmony/vocal.flac` is preserved."""
    base = jobs.harmony_source(take, "take")
    start = base["dry"]
    parts = base["parts"]
    vocal = parts / "vocal-sync.flac"
    stamp = parts / "source-sync.json"
    key = {"size": start.stat().st_size, "mtime": int(start.stat().st_mtime)}
    try:
        was = json.loads(stamp.read_text(encoding="utf-8")) if vocal.is_file() else {}
    except (OSError, ValueError):
        was = {}
    fresh = bool(was) and {k: was.get(k) for k in key} == key and was.get("from") == jobs.HARMONY_STEM_MODEL
    return {"parts": parts, "dry": start, "start": start, "vocal": vocal, "stamp": stamp, "key": key, "fresh": fresh}


def _find_full_vocal_stem_set(take_id: str) -> Path | None:
    """Return a full-vocal `vocals` stem from done stem sets, skipping lead-only `roformer_karaoke`."""
    sets = rows(
        "SELECT * FROM stem_sets WHERE status = 'done' AND take_id = ? ORDER BY created_at DESC LIMIT 5",
        (take_id,),
    )
    for s in sets:
        if s.get("model") == "roformer_karaoke":
            continue
        for f in stem_files(s):
            if f["name"] == "vocals":
                p = Path(s["folder"]) / f["file"]
                if p.is_file():
                    return p
    return None


async def _resolve_take_sync_vocal(
    take: dict,
    on_progress,
    stop_event: threading.Event | None = None,
) -> tuple[Path, bool]:
    """Resolve a full-vocal stem for lyric alignment of a sung non-karaoke take, separating if needed."""
    def sep_progress(p: float, stage: str = "Separating vocal") -> None:
        on_progress(0.05 + 0.35 * max(0.0, min(1.0, float(p))), stage)

    if _take_has_yue2_render(take):
        target = jobs.harmony_source(take, "yue2")
    else:
        src = jobs.harmony_source(take, "take")
        from_voice = _harmony_vocal_is_from_voice(src)
        if not from_voice and src["fresh"] and src["vocal"].is_file():
            return src["vocal"], False
        stem_voc = _find_full_vocal_stem_set(take["id"])
        if stem_voc:
            return stem_voc, False
        target = _sync_fallback_source(take) if from_voice else src

    if target["fresh"] and target["vocal"].is_file():
        return target["vocal"], False
    on_progress(0.05, "Separating vocal for alignment")
    await jobs.separate_for_harmony(target, sep_progress)
    if stop_event and stop_event.is_set():
        raise forced_align.ForcedAlignError("Cancelled")
    return target["vocal"], True


def _can_sync_take(take: dict) -> bool:
    if not take or not take.get("audio_path") or not Path(take["audio_path"]).is_file():
        return False
    if not forced_align.parse_lyric_lines(take.get("lyrics") or ""):
        return False
    if take.get("karaoke"):
        return bool(_guide_vocal_info(take) or _karaoke_separable_source(take))
    return take.get("kind") != "instrumental"


async def _run_take_sync_job(take_id: str) -> None:
    state = jobs.CURRENT_SYNC.get(take_id)
    if not state:
        return
    stop_event: threading.Event = state["stop_event"]

    def on_progress(frac: float, stage: str = "Aligning lyrics to vocal") -> None:
        state["progress"] = max(0.0, min(1.0, float(frac)))
        state["stage"] = stage

    try:
        take = one("SELECT * FROM takes WHERE id = ?", (take_id,))
        if not take or not take.get("audio_path"):
            raise forced_align.ForcedAlignError("No audio for this take")
        take_audio = Path(take["audio_path"])
        lyrics_text = take.get("lyrics") or ""
        if not forced_align.parse_lyric_lines(lyrics_text):
            raise forced_align.ForcedAlignError("No lyrics to align")

        if take.get("karaoke"):
            info = _guide_vocal_info(take)
            if info:
                vocal_path_found, mode = info
                align_base, align_span = 0.0, 0.93
            else:
                sep_audio = _karaoke_separable_source(take)
                if not sep_audio:
                    raise forced_align.ForcedAlignError("No original vocal available for this karaoke take")
                on_progress(0.05, "Separating vocal for alignment")
                vocal_path_found = await _separate_source_vocal(
                    sep_audio,
                    on_progress=lambda p, stage="Separating vocal": on_progress(
                        0.05 + 0.35 * max(0.0, min(1.0, float(p))), stage
                    ),
                    stop_event=stop_event,
                )
                if stop_event.is_set():
                    raise forced_align.ForcedAlignError("Cancelled")
                mode = "source"
                align_base, align_span = 0.40, 0.53
            if mode == "exact":
                result = await jobs.align_lyrics(vocal_path_found, lyrics_text, on_progress=on_progress, stop_event=stop_event)
            else:
                src = one("SELECT stored_path, abc, take_id FROM sources WHERE id = ?", (take["source_id"],))
                if not src or not src.get("stored_path"):
                    raise forced_align.ForcedAlignError("Source recording is missing")
                src_audio = Path(src["stored_path"])
                src_sync = forced_align.load_sync(src_audio, lyrics_text)
                if not src_sync and src.get("take_id"):
                    pt = one("SELECT * FROM takes WHERE id = ?", (src["take_id"],))
                    if pt and pt.get("audio_path"):
                        src_sync = forced_align.load_sync(Path(pt["audio_path"]), lyrics_text)
                        if not src_sync and not pt.get("karaoke"):
                            is_voiced = _take_has_yue2_render(pt)
                            if not is_voiced:
                                try:
                                    is_voiced = _harmony_vocal_is_from_voice(jobs.harmony_source(pt, "take"))
                                except vocalharmony.HarmonyError:
                                    is_voiced = False
                            if is_voiced:
                                vocal_path_found, did_sep = await _resolve_take_sync_vocal(pt, on_progress, stop_event)
                                if did_sep:
                                    align_base, align_span = 0.40, 0.53
                if not src_sync:
                    src_sync = await jobs.align_lyrics(
                        vocal_path_found,
                        lyrics_text,
                        on_progress=lambda p, stage="Aligning lyrics to vocal": on_progress(
                            align_base + align_span * float(p), stage
                        ),
                        stop_event=stop_event,
                    )
                    forced_align.save_sync(src_audio, lyrics_text, src_sync)
                on_progress(0.95, "Mapping lyric timing to cover beats")
                hint = clicktrack.parse_abc_bpm(take.get("abc") or src.get("abc"))
                bpb = aligner.abc_beats_per_bar(take.get("abc") or src.get("abc"))
                t_data = await asyncio.to_thread(clicktrack.detect_beats, take_audio, hint_bpm=hint)
                s_data = await asyncio.to_thread(clicktrack.detect_beats, src_audio, hint_bpm=hint)
                pairs = await asyncio.to_thread(
                    aligner.solve_audio_beat_pairs,
                    take_audio,
                    t_data.get("beats") or [],
                    src_audio,
                    s_data.get("beats") or [],
                    bpb,
                )
                result = forced_align.map_sync_with_pairs(src_sync, pairs)
        else:
            vocal_path, did_separate = await _resolve_take_sync_vocal(take, on_progress, stop_event)
            if did_separate:
                result = await jobs.align_lyrics(
                    vocal_path,
                    lyrics_text,
                    on_progress=lambda p, stage="Aligning lyrics to vocal": on_progress(0.40 + 0.58 * float(p), stage),
                    stop_event=stop_event,
                )
            else:
                result = await jobs.align_lyrics(vocal_path, lyrics_text, on_progress=on_progress, stop_event=stop_event)

        if stop_event.is_set():
            raise forced_align.ForcedAlignError("Cancelled")
        forced_align.save_sync(take_audio, lyrics_text, result)
        state["progress"] = 1.0
        state["stage"] = "Synced"
        state["result"] = result
        state["done"] = True
    except Exception as exc:  # noqa: BLE001
        log.warning("Forced lyric alignment failed for take %s: %s", take_id, exc)
        state["error"] = str(exc)
        state["done"] = True


def _sync_needs_model_download(take: dict) -> bool:
    """True if syncing this take requires downloading the 1.2 GB MMS_FA model first."""
    if forced_align.model_downloaded():
        return False
    if take.get("karaoke"):
        info = _guide_vocal_info(take)
        if info and info[1] != "exact" and take.get("source_id"):
            lyrics_text = take.get("lyrics") or ""
            src = one("SELECT stored_path, take_id FROM sources WHERE id = ?", (take["source_id"],))
            if src and src.get("stored_path"):
                if forced_align.load_sync(Path(src["stored_path"]), lyrics_text):
                    return False
                if src.get("take_id"):
                    pt = one("SELECT audio_path FROM takes WHERE id = ?", (src["take_id"],))
                    if pt and pt.get("audio_path") and forced_align.load_sync(Path(pt["audio_path"]), lyrics_text):
                        return False
    return True


@app.get("/api/takes/{take_id}/sync-lyrics")
def get_take_sync_lyrics(take_id: str) -> dict:
    """Return cached waveform-aligned lyrics (.sync.json) for a take, plus live job status if running."""
    take = one("SELECT * FROM takes WHERE id = ?", (take_id,))
    if not take:
        raise HTTPException(404, "no such take")
    audio = Path(take["audio_path"]) if take.get("audio_path") else None
    lyrics_text = take.get("lyrics") or ""
    can_sync = _can_sync_take(take)
    model_ready = not _sync_needs_model_download(take)
    has_gv, gv_ready = _guide_vocal_flags(take)

    state = jobs.CURRENT_SYNC.get(take_id)
    if state and not state.get("done"):
        return {
            "has": False,
            "running": True,
            "can_sync": can_sync,
            "model_ready": model_ready,
            "model_size": forced_align.MODEL_SIZE_LABEL,
            "has_guide_vocal": has_gv,
            "guide_vocal_ready": gv_ready,
            "stage": state.get("stage") or "Aligning lyrics to vocal",
            "progress": state.get("progress") or 0.0,
        }
    if state and state.get("done"):
        err = state.get("error")
        jobs.CURRENT_SYNC.pop(take_id, None)
        if err:
            return {
                "has": False,
                "running": False,
                "can_sync": can_sync,
                "model_ready": model_ready,
                "model_size": forced_align.MODEL_SIZE_LABEL,
                "has_guide_vocal": has_gv,
                "guide_vocal_ready": gv_ready,
                "error": err,
            }

    if audio and audio.is_file():
        saved = forced_align.load_sync(audio, lyrics_text)
        if saved:
            return {
                "has": True,
                "running": False,
                "can_sync": can_sync,
                "model_ready": model_ready,
                "model_size": forced_align.MODEL_SIZE_LABEL,
                "has_guide_vocal": has_gv,
                "guide_vocal_ready": gv_ready,
                "engine": saved.get("engine") or "mms_fa",
                "lines": saved.get("lines") or [],
            }
    return {
        "has": False,
        "running": False,
        "can_sync": can_sync,
        "model_ready": model_ready,
        "model_size": forced_align.MODEL_SIZE_LABEL,
        "has_guide_vocal": has_gv,
        "guide_vocal_ready": gv_ready,
    }


@app.post("/api/takes/{take_id}/sync-lyrics")
async def start_take_sync_lyrics(take_id: str, force: int = 0, download_ok: int = 0):
    """Force-align the take's lyrics directly to its vocal waveform using MMS_FA."""
    take = one("SELECT * FROM takes WHERE id = ?", (take_id,))
    if not take:
        raise HTTPException(404, "no such take")
    if not _can_sync_take(take):
        raise HTTPException(400, "this take needs audio, lyrics, and an available vocal to sync")
    audio = Path(take["audio_path"])
    lyrics_text = take.get("lyrics") or ""

    if not force:
        saved = forced_align.load_sync(audio, lyrics_text)
        if saved:
            return {
                "has": True,
                "running": False,
                "engine": saved.get("engine") or "mms_fa",
                "lines": saved.get("lines") or [],
            }

    state = jobs.CURRENT_SYNC.get(take_id)
    if state and not state.get("done"):
        return JSONResponse(
            {"has": False, "running": True, "stage": state.get("stage") or "Aligning lyrics to vocal", "progress": state.get("progress") or 0.0},
            status_code=202,
        )

    if _sync_needs_model_download(take) and not download_ok:
        return JSONResponse(
            {
                "detail": f"Lyric sync requires a one-time {forced_align.MODEL_SIZE_LABEL} model download.",
                "needs_download": True,
                "size_bytes": forced_align.MODEL_SIZE_BYTES,
                "size_label": forced_align.MODEL_SIZE_LABEL,
            },
            status_code=409,
        )

    jobs.CURRENT_SYNC[take_id] = {
        "take_id": take_id,
        "title": take.get("title") or take_id,
        "stage": "Starting alignment",
        "progress": 0.02,
        "started_at": time.time(),
        "done": False,
        "error": None,
        "result": None,
        "stop_event": threading.Event(),
    }
    asyncio.create_task(_run_take_sync_job(take_id))
    return JSONResponse({"has": False, "running": True, "stage": "Starting alignment", "progress": 0.02}, status_code=202)


@app.post("/api/takes/{take_id}/sync-lyrics/cancel")
def cancel_take_sync_lyrics(take_id: str) -> dict:
    state = jobs.CURRENT_SYNC.get(take_id)
    if state and not state.get("done"):
        state["stop_event"].set()
        return {"cancelled": True}
    return {"cancelled": False}


@app.post("/api/stem-sets/{set_id}/karaoke")
async def promote_stem_to_karaoke(set_id: str, space_id: str | None = None) -> dict:
    """Promote a stem set's instruments stem into a standalone Karaoke take, keeping
    the parent take's (or recording's) lyrics, ABC score, artwork, and beat map so
    the Karaoke visualiser stays locked in step with the backing track."""
    item = one("SELECT * FROM stem_sets WHERE id = ?", (set_id,))
    if not item or not item.get("folder"):
        raise HTTPException(404, "no such stem set")
    if item["status"] != "done":
        raise HTTPException(400, "this stem set is not finished yet")
    files = stem_files(item)
    inst = next((f for f in files if f["name"] == "instruments"), None)
    if not inst:
        raise HTTPException(400, "this stem set has no instruments stem")
    inst_path = Path(item["folder"]) / inst["file"]
    if not inst_path.is_file():
        raise HTTPException(404, "the instruments stem file is missing")
    vocal_entry = next((f for f in files if f["name"] == "vocals"), None)
    vocal_path = (Path(item["folder"]) / vocal_entry["file"]) if vocal_entry else None
    if vocal_path and not vocal_path.is_file():
        vocal_path = None

    take = one("SELECT * FROM takes WHERE id = ?", (item["take_id"],)) if item.get("take_id") else None
    source = one("SELECT * FROM sources WHERE id = ?", (item["source_id"],)) if item.get("source_id") else None
    if not take and not source:
        raise HTTPException(404, "the take or recording for this stem set is missing")

    new_id = uuid.uuid4().hex[:12]
    now = time.time()
    sidecar_sources: list[Path] = []
    if take:
        record = _copy_of(take)
        record.update(
            id=new_id,
            title=f"{_base_title(take['title'])} \u00b7 karaoke",
            karaoke="stem",
            status="done",
            created_at=now,
            finished_at=now,
            sound_seed=take.get("sound_seed"),
        )
        if take.get("audio_path"):
            p = Path(take["audio_path"])
            sidecar_sources.append(p)
            raw_p = jobs.rendered_path(p)
            if raw_p != p:
                sidecar_sources.append(raw_p)
    else:
        assert source is not None
        target_space = space_id if (space_id and one("SELECT 1 FROM spaces WHERE id = ?", (space_id,))) else DEFAULT_SPACE
        record = {
            "id": new_id,
            "kind": "cover",
            "title": f"{_base_title(source['title'])} \u00b7 karaoke",
            "style": config.DEFAULT_STYLE,
            "lyrics": source.get("lyrics") or "",
            "abc": source.get("abc") or "",
            "mode": "full",
            "seed": 0,
            "checkpoint": config.CHECKPOINT or "",
            "source_id": source["id"],
            "space_id": target_space,
            "karaoke": "stem",
            "status": "done",
            "created_at": now,
            "finished_at": now,
        }
        if source.get("stored_path"):
            sidecar_sources.append(Path(source["stored_path"]))

    dest = library.take_audio_path(record["id"], record["title"])

    def work() -> None:
        dest.parent.mkdir(parents=True, exist_ok=True)
        if inst_path.suffix.lower() == ".flac":
            shutil.copyfile(inst_path, dest)
        else:
            subprocess.run(
                ["ffmpeg", "-v", "error", "-y", "-i", str(inst_path), "-c:a", "flac", str(dest)],
                check=True,
                capture_output=True,
                timeout=600,
            )
        # Keep the matching original vocal stem beside the karaoke take as an optional guide vocal.
        if vocal_path:
            guide_dest = dest.parent / "guide-vocal.flac"
            try:
                if vocal_path.suffix.lower() == ".flac":
                    try:
                        os.link(vocal_path, guide_dest)
                    except OSError:
                        shutil.copyfile(vocal_path, guide_dest)
                else:
                    subprocess.run(
                        ["ffmpeg", "-v", "error", "-y", "-i", str(vocal_path), "-c:a", "flac", str(guide_dest)],
                        check=True,
                        capture_output=True,
                        timeout=600,
                    )
            except Exception as exc:  # noqa: BLE001
                log.warning("Could not keep guide vocal for karaoke take '%s': %s", record["title"], exc)
        playing = dest
        level = library.loudness(dest)
        normalised, normalised_to = 0, None
        if take and take.get("normalised"):
            target = float(take.get("normalised_to") or library.normal_target())
            playing, normalised, normalised_to = library.normalise(dest, target), 1, target
        record.update(
            audio_path=str(playing),
            duration=audio_duration(dest),
            loudness=level,
            normalised=normalised,
            normalised_to=normalised_to,
        )
        # Preserve the parent take's beat map and forced-aligned lyric sync so the Karaoke visualiser
        # and click track stay sample-locked to the backing track.
        for src_audio in sidecar_sources:
            if clicktrack.copy_beats_cache(src_audio, playing):
                if playing != dest:
                    clicktrack.copy_beats_cache(src_audio, dest)
                break
        for src_audio in sidecar_sources:
            if forced_align.copy_sync_cache(src_audio, playing):
                if playing != dest:
                    forced_align.copy_sync_cache(src_audio, dest)
                break
        columns = list(record)
        execute(f"INSERT INTO takes({', '.join(columns)}) VALUES({', '.join(':' + c for c in columns)})", record)
        fresh = one("SELECT * FROM takes WHERE id = ?", (record["id"],))
        library.write_take_note(fresh, dest)
        ensure_peaks(playing)

    await asyncio.to_thread(work)
    if take:
        try:
            artwork.copy_picture(take.get("parent_id") or take["id"], record["id"])
        except OSError as exc:
            log.warning("Could not give the karaoke take '%s' its take's picture: %s", record["title"], exc)
    log.info("Promoted instruments stem of set %s (%s) to karaoke take '%s' (%s)",
             set_id, item.get("model"), record["title"], record["id"])
    return {"id": record["id"], "title": record["title"]}


@app.post("/api/stem-sets/{set_id}/cancel")
async def cancel_stem_set(set_id: str) -> dict:
    item = one("SELECT * FROM stem_sets WHERE id = ?", (set_id,))
    if not item:
        raise HTTPException(404, "no such stem set")
    jobs.cancel_stems(item)
    return {"cancelled": item["status"] in ACTIVE}


@app.delete("/api/stem-sets/{set_id}")
async def delete_stem_set(set_id: str) -> dict:
    item = one("SELECT * FROM stem_sets WHERE id = ?", (set_id,))
    if not item:
        raise HTTPException(404, "no such stem set")
    jobs.cancel_stems(item)
    execute("DELETE FROM stem_sets WHERE id = ?", (set_id,))
    if item["folder"]:
        await asyncio.to_thread(remove_folders, [(Path(item["folder"]), config.DATA_DIR)])
    return {"deleted": True}

# ---------------------------------------------------------------------- recorded voices


@app.get("/api/voices")
async def list_personas() -> list[dict]:
    """Recorded voices, for the editor's Recorded voice picker."""
    return persona.all()


@app.get("/api/voices/service")
async def voice_service_state() -> dict:
    """Whether recorded voices can be made and used here: the voice service running, with its models."""
    return await jobs.voice_service()


async def _voice_trainer_download_needed(trainer: str) -> dict | None:
    if trainer != "refinegan":
        return None
    svc = await jobs.voice_service()
    missing = svc.get("refinegan_missing") or []
    if not missing:
        return None
    total_mb = int(svc.get("refinegan_missing_mb") or sum(int(m.get("size_mb") or 0) for m in missing))
    size_label = stems.format_download_size(total_mb)
    names = " + ".join(str(m.get("label") or "") for m in missing if m.get("label")) or "RefineGAN 32k + Spin-v2"
    return {
        "detail": f"This voice trainer requires downloading {names} ({size_label}, one-time download).",
        "needs_download": True,
        "models": missing,
        "size_mb": total_mb,
        "size_label": size_label,
    }


@app.post("/api/voices", response_model=None)
async def make_persona(
    file: UploadFile = File(...),
    name: str = Form("", max_length=80),
    octave: int = Form(0),
    vocals_only: bool = Form(False),
    download_ok: bool = Form(False),
) -> dict | Response:
    """One recording of a voice becomes a trained voice; training waits its turn on the GPU."""
    suffix = Path(file.filename or "voice.wav").suffix.lower() or ".wav"
    if suffix not in identities.AUDIO_TYPES:
        raise HTTPException(400, "That is not an audio file the app can read.")
    trainer = jobs.voice_trainer()
    need = await _voice_trainer_download_needed(trainer)
    if need and not download_ok:
        return JSONResponse(status_code=409, content=need)
    config.WORK_DIR.mkdir(parents=True, exist_ok=True)
    temp = config.WORK_DIR / f"persona-source-{uuid.uuid4().hex[:8]}{suffix}"
    with temp.open("wb") as out:
        shutil.copyfileobj(file.file, out)
    if not temp.stat().st_size:
        temp.unlink(missing_ok=True)
        raise HTTPException(400, "That recording is empty.")
    try:
        made = persona.create(name or Path(file.filename or "voice").stem, source=temp, octave=octave,
                              vocals_only=vocals_only)
    finally:
        temp.unlink(missing_ok=True)
    await jobs.queue_voice_training(made["id"], trainer=trainer, download_ok=download_ok)
    return persona.one(made["id"])


@app.patch("/api/voices/{persona_id}")
async def edit_persona(persona_id: str, name: str | None = Form(None), octave: int | None = Form(None),
                       level_db: float | None = Form(None), likeness: float | None = Form(None),
                       backing_db: float | None = Form(None), room: float | None = Form(None),
                       brightness: str | None = Form(None), protect: float | None = Form(None),
                       dynamics: float | None = Form(None), formant: float | None = Form(None),
                       wet: float | None = Form(None), tail_gate: str | None = Form(None),
                       rmvpe_thred: float | None = Form(None), f0_floor: float | None = Form(None),
                       f0_method: str | None = Form(None)) -> dict:
    """Rename a voice, move it up or down an octave, set its vocal and backing levels in the mix, how closely it keeps
    to its singer's own sounds, the room under it, whether its upper range is lifted, how far its breaths and
    consonants are protected, whose loudness contour it follows, its formants, how much of the vocal it sings, and its
    phrase-end cleanup and pitch tracker options."""
    record = persona.update(persona_id, **{k: v for k, v in (("name", name), ("octave", octave), ("level_db", level_db),
                                                             ("likeness", likeness), ("backing_db", backing_db),
                                                             ("room", room), ("brightness", brightness),
                                                             ("protect", protect), ("dynamics", dynamics),
                                                             ("formant", formant), ("wet", wet),
                                                             ("tail_gate", tail_gate), ("rmvpe_thred", rmvpe_thred),
                                                             ("f0_floor", f0_floor), ("f0_method", f0_method))
                                           if v is not None})
    if record is None:
        raise HTTPException(404, "no such persona")
    return record


# Hearing a voice before a take is made with it: a short sung loop, shipped with the app (app/voice_loops), or one of
# the user's own, put in the library's voice-loops folder; sung in the voice with the editor's settings by the voice
# service, which keeps the voice loaded so a change is heard in under a second.  The page plays the loop itself as the
# dry half of Blend.
VOICE_LOOPS = {"male": "A man singing", "female": "A woman singing"}
VOICE_LOOP_DIR = Path(__file__).parent / "voice_loops"
OWN_LOOP_TYPES = {".flac", ".wav", ".mp3", ".m4a", ".ogg", ".opus"}   # what the page can play as well


def _own_loops_dir() -> Path:
    return config.DATA_DIR / "voice-loops"


def _own_loop(name: str) -> Path | None:
    """One of the user's loops, by its file name, or None: only a plain name, in that folder, of a type both sides read."""
    if not name or name != Path(name).name or name.startswith("."):
        return None
    found = _own_loops_dir() / name
    return found if found.suffix.lower() in OWN_LOOP_TYPES and found.is_file() else None


class AuditionIn(BaseModel):
    loop: str = "male"
    octave: int = 0
    likeness: float = 0.75
    protect: float = 0.33
    dynamics: float = 0.25
    room: float = 0.14
    brightness: int = 1
    formant: float = 1.0
    tail_gate: str = "standard"
    rmvpe_thred: float = 0.08
    f0_floor: float = 75.0
    f0_method: str = "fcpe"
    download_ok: bool = False


class VoiceCopyIn(BaseModel):
    name: str = Field("", max_length=80)
    settings: dict = Field(default_factory=dict)


@app.get("/api/voices/loops")
def voice_loops() -> list[dict]:
    """The shipped loops, then the user's own from the library's voice-loops folder, by name."""
    shipped = [{"id": key, "name": name, "url": f"/api/voices/loops/{key}.flac"} for key, name in VOICE_LOOPS.items()
               if (VOICE_LOOP_DIR / f"{key}.flac").is_file()]
    folder = _own_loops_dir()
    own = sorted((f for f in folder.iterdir() if _own_loop(f.name)), key=lambda f: f.name.lower()) if folder.is_dir() else []
    return shipped + [{"id": f"own:{f.name}", "name": f.stem, "own": True,
                       "url": f"/api/voices/loops/own/{quote(f.name)}"} for f in own]


@app.get("/api/voices/loops/own/{name}")
def own_loop_audio(name: str) -> FileResponse:
    found = _own_loop(name)
    if found is None:
        raise HTTPException(404, "no such loop")
    return FileResponse(found)


@app.get("/api/voices/loops/{key}.flac")
def voice_loop_audio(key: str) -> FileResponse:
    if key not in VOICE_LOOPS or not (VOICE_LOOP_DIR / f"{key}.flac").is_file():
        raise HTTPException(404, "no such loop")
    return FileResponse(VOICE_LOOP_DIR / f"{key}.flac", media_type="audio/flac")


def _loop_for_service(key: str) -> Path:
    """The loop where the voice service can read it: the library's folder, which it shares.  A user's own is there
    already; a shipped one is copied beside them, in a folder of the app's own that the list leaves out."""
    if key.startswith("own:"):
        return _own_loop(key[4:])
    shipped = VOICE_LOOP_DIR / f"{key}.flac"
    here = _own_loops_dir() / ".app" / shipped.name
    if not here.is_file() or here.stat().st_size != shipped.stat().st_size:
        here.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(shipped, here)
    return here


@app.post("/api/voices/{persona_id}/audition")
async def audition_voice(persona_id: str, body: AuditionIn) -> Response:
    """The loop sung in this voice with these settings, as WAV: the converted half of what the editor plays."""
    record = persona.one(persona_id)
    if not persona.usable(record):
        raise HTTPException(400, "This voice has no trained model to hear.")
    own = body.loop.startswith("own:")
    if (own and _own_loop(body.loop[4:]) is None) or (
            not own and (body.loop not in VOICE_LOOPS or not (VOICE_LOOP_DIR / f"{body.loop}.flac").is_file())):
        raise HTTPException(400, "There is no such loop.")
    if not config.VOICE_URL:
        raise HTTPException(503, "The voice service is not running.")
    if jobs.gpu_busy():
        raise HTTPException(409, "The GPU is busy: listen again when the job under way is done.")
    loop = await asyncio.to_thread(_loop_for_service, body.loop)
    config.WORK_DIR.mkdir(parents=True, exist_ok=True)
    out = config.WORK_DIR / f"audition-{uuid.uuid4().hex[:8]}.wav"
    jobs.AUDITION_HELD["at"] = time.time()
    try:
        async with httpx.AsyncClient(timeout=180.0) as client:
            answer = await client.post(config.VOICE_URL + "/audition", json={
                "id": persona_id, "loop": str(loop), "output": str(out), "octave": persona.clamp_octave(body.octave),
                "likeness": persona.clamp_likeness(body.likeness), "protect": persona.clamp_protect(body.protect),
                "dynamics": persona.clamp_dynamics(body.dynamics), "room": persona.clamp_room(body.room),
                "brightness": persona.clamp_brightness(body.brightness), "formant": persona.clamp_formant(body.formant),
                "tail_gate": persona.clamp_tail_gate(body.tail_gate),
                "rmvpe_thred": persona.clamp_rmvpe_thred(body.rmvpe_thred),
                "f0_floor": persona.clamp_f0_floor(body.f0_floor),
                "f0_method": persona.clamp_f0_method(body.f0_method),
                "download_ok": bool(body.download_ok)})
    except httpx.HTTPError as err:
        raise HTTPException(503, "The voice service did not answer.") from err
    if answer.status_code == 404:
        raise HTTPException(503, "The voice service is older than this app: rebuild it to hear voices.")
    if answer.status_code == 409:
        payload = None
        with contextlib.suppress(Exception):
            payload = answer.json()
        if isinstance(payload, dict) and payload.get("needs_download"):
            out.unlink(missing_ok=True)
            return JSONResponse(status_code=409, content=payload)
        raise HTTPException(409, "The voice service is busy: listen again when its job is done.")
    if answer.status_code != 200 or not out.is_file():
        out.unlink(missing_ok=True)
        detail = ""
        with contextlib.suppress(Exception):
            detail = answer.json().get("error") or ""
        raise HTTPException(502, f"The voice could not be heard: {detail[-200:]}" if detail else "The voice could not be heard.")
    return FileResponse(out, media_type="audio/wav", headers={"Cache-Control": "no-store"},
                        background=BackgroundTask(out.unlink, missing_ok=True))


@app.post("/api/voices/{persona_id}/copy")
async def copy_voice(persona_id: str, body: VoiceCopyIn) -> dict:
    """A new voice with this one's model and these settings as its own: what was heard, kept as a voice."""
    made = persona.copy(persona_id, body.name, body.settings)
    if made is None:
        raise HTTPException(400, "This voice has no trained model to copy.")
    return made


@app.delete("/api/voices/{persona_id}")
async def remove_persona(persona_id: str) -> dict:
    if persona.one(persona_id) is None:
        raise HTTPException(404, "no such persona")
    persona.delete(persona_id)
    return {"deleted": persona_id}


@app.post("/api/voices/own")
async def make_own_voice(name: str = Form("", max_length=80)) -> dict:
    """A voice of recordings, empty to begin with: recordings are added on its page, and it trains when asked."""
    return persona.create(name or "My voice", state="new")


def _voice_or_404(persona_id: str) -> dict:
    record = persona.one(persona_id)
    if record is None:
        raise HTTPException(404, "no such persona")
    return record


def _recording_view(persona_id: str, item: dict) -> dict:
    out = {k: v for k, v in item.items() if k not in ("path", "file")}
    out["url"] = f"/api/voices/{persona_id}/recordings/{item['id']}/audio" if item["file"] else None
    return out


@app.get("/api/voices/{persona_id}/recordings")
def voice_recordings(persona_id: str) -> list[dict]:
    _voice_or_404(persona_id)
    return [_recording_view(persona_id, item) for item in persona.recordings(persona_id)]


@app.post("/api/voices/{persona_id}/recordings")
async def add_voice_recordings(persona_id: str, files: list[UploadFile] = File(...), kind: str = Form("uploaded"),
                               vocals_only: bool = Form(False)) -> list[dict]:
    """Recordings made with the recorder (vocals only) or uploaded, copied into the voice's folder."""
    _voice_or_404(persona_id)
    kind = "recorded" if kind == "recorded" else "uploaded"
    added = []
    config.WORK_DIR.mkdir(parents=True, exist_ok=True)
    for upload in files:
        suffix = Path(upload.filename or "voice.wav").suffix.lower() or ".wav"
        if suffix not in identities.AUDIO_TYPES:
            raise HTTPException(400, f"{upload.filename} is not an audio file the app can read.")
        temp = config.WORK_DIR / f"voice-recording-{uuid.uuid4().hex[:8]}{suffix}"
        with temp.open("wb") as out:
            shutil.copyfileobj(upload.file, out)
        try:
            if temp.stat().st_size:
                title = Path(upload.filename or "").stem or ("Recorded" if kind == "recorded" else "Recording")
                added.append(persona.add_file(persona_id, temp, kind, title, vocals_only or kind == "recorded"))
        finally:
            temp.unlink(missing_ok=True)
    return [_recording_view(persona_id, item) for item in added]


class VoiceLibraryIn(BaseModel):
    source_id: str = Field(..., max_length=64)


@app.post("/api/voices/{persona_id}/recordings/library")
def add_voice_library_recording(persona_id: str, body: VoiceLibraryIn) -> dict:
    _voice_or_404(persona_id)
    source = one("SELECT * FROM sources WHERE id = ?", (body.source_id,))
    if not source:
        raise HTTPException(404, "no such recording")
    if any(item["source_id"] == source["id"] for item in persona.recordings(persona_id)):
        raise HTTPException(400, "That recording is already in this voice.")
    # One made with the recorder is a voice alone; anything else is taken to be a song, and separated.
    sung_here = source.get("origin") == "recording" and not source.get("instrument")
    return _recording_view(persona_id, persona.add_library(persona_id, source, sung_here))


@app.patch("/api/voices/{persona_id}/recordings/{rid}")
def edit_voice_recording(persona_id: str, rid: str, vocals_only: bool = Form(...)) -> dict:
    found = persona.set_vocals_only(persona_id, rid, vocals_only)
    if not found:
        raise HTTPException(404, "no such recording")
    return _recording_view(persona_id, found)


@app.delete("/api/voices/{persona_id}/recordings/{rid}")
def remove_voice_recording(persona_id: str, rid: str) -> dict:
    persona.remove_recording(persona_id, rid)
    return {"removed": rid}


@app.get("/api/voices/{persona_id}/recordings/{rid}/audio")
def voice_recording_audio(persona_id: str, rid: str) -> FileResponse:
    found = persona.recording(persona_id, rid)
    if not found or not found["file"]:
        raise HTTPException(404, "no such recording")
    return FileResponse(found["file"])


@app.post("/api/voices/from-identity", response_model=None)
async def make_voice_from_corpus(
    identity_id: str = Form(..., max_length=64),
    name: str = Form("", max_length=80),
    octave: int = Form(0),
    vocals_only: bool = Form(False),
    download_ok: bool = Form(False),
) -> dict | Response:
    """A voice trained on a corpus's songs, each separated again with a cleaner separator than analysis uses, unless
    they are vocals alone."""
    corpus = one("SELECT id, name FROM identities WHERE id = ?", (identity_id,))
    if not corpus:
        raise HTTPException(404, "no such corpus")
    if not jobs.voice_sources({"origin_identity": identity_id}):
        raise HTTPException(400, "this corpus has no songs to make a voice from")
    trainer = jobs.voice_trainer()
    need = await _voice_trainer_download_needed(trainer)
    if need and not download_ok:
        return JSONResponse(status_code=409, content=need)
    made = persona.create(name or f"{corpus['name']} (corpus)", octave=octave, origin_identity=identity_id,
                          vocals_only=vocals_only)
    await jobs.queue_voice_training(made["id"], trainer=trainer, download_ok=download_ok)
    return persona.one(made["id"])


@app.post("/api/voices/{persona_id}/regenerate", response_model=None)
async def regenerate_voice(persona_id: str, request: Request) -> dict | Response:
    """Train the voice again: a corpus voice from the corpus's songs as they are now, a recording from itself."""
    record = persona.one(persona_id)
    if record is None:
        raise HTTPException(404, "no such persona")
    if not jobs.voice_sources(record):
        raise HTTPException(400, "There is no recording left to train on.")
    download_ok = request.query_params.get("download_ok", "").lower() in ("1", "true", "yes")
    if not download_ok:
        raw = await request.body()
        if raw:
            with contextlib.suppress(ValueError, TypeError, AttributeError):
                download_ok = bool(json.loads(raw).get("download_ok", False))
    trainer = jobs.voice_trainer()
    need = await _voice_trainer_download_needed(trainer)
    if need and not download_ok:
        return JSONResponse(status_code=409, content=need)
    await jobs.queue_voice_training(persona_id, trainer=trainer, download_ok=download_ok)
    return {"queued": True}


VOICE_HEARD = ("vocals", "excerpts")   # what a voice learned from: each song's vocal whole, and the stretches trained on


@app.get("/api/voices/{persona_id}/heard")
def voice_heard(persona_id: str) -> dict:
    if persona.one(persona_id) is None:
        raise HTTPException(404, "no such persona")
    folder = persona.folder(persona_id)
    return {part: sorted(p.name for p in (folder / part).glob("*") if p.is_file()) for part in VOICE_HEARD}


@app.get("/api/voices/{persona_id}/heard/{part}/{name}")
def voice_heard_file(persona_id: str, part: str, name: str) -> FileResponse:
    root = persona.folder(persona_id) / part
    path = root / name
    if part not in VOICE_HEARD or not inside(path, root) or not path.is_file():
        raise HTTPException(404, "no such file")
    return FileResponse(path)


# A voice to give to someone, or one someone gave: its model and index in a zip, with its name and octave.  An RVC
# model from elsewhere (a .pth, or a zip holding one and its .index) imports the same way.
VOICE_IMPORT_MAX_BYTES = 1536 * 1024 * 1024


@app.get("/api/voices/{persona_id}/export")
def export_voice(persona_id: str) -> Response:
    record = persona.one(persona_id)
    if not persona.usable(record):
        raise HTTPException(400, "This voice has no trained model to export.")
    folder = persona.folder(persona_id)
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_STORED) as archive:
        archive.write(folder / "model.pth", "model.pth")
        if (folder / "model.index").is_file():
            archive.write(folder / "model.index", "model.index")
        archive.writestr("voice.json", json.dumps({"name": record["name"], "octave": record["octave"],
                                                   "made_with": f"Yeufonic {config.VERSION}"}, indent=2))
    safe = "".join(ch for ch in record["name"] if ch.isalnum() or ch in " -_").strip() or "voice"
    return Response(buffer.getvalue(), media_type="application/zip",
                    headers={"Content-Disposition": f'attachment; filename="{safe}.voice.zip"'})


def _is_index(data: bytes) -> bool:
    """An RVC index is a faiss index, which starts with a four-character tag beginning with I (IwFl for the IVF-Flat
    RVC writes).  Enough to turn away a file picked by mistake."""
    return len(data) > 8 and data[:1] == b"I" and data[:4].isalnum()


def _is_bsdtar(cmd: str) -> bool:
    try:
        out = subprocess.run([cmd, "--version"], capture_output=True, text=True, timeout=5)
        return "bsdtar" in (out.stdout + out.stderr).lower()
    except Exception:
        return False


def _rar_extractor() -> tuple[str, str] | None:
    """Locate an available RAR4/RAR5 extractor across Docker/Linux (bsdtar, unrar, unar, 7z), Windows (built-in
    bsdtar tar.exe, WinRAR UnRAR.exe, 7-Zip), and macOS (built-in bsdtar tar)."""
    if path := shutil.which("bsdtar"):
        return ("bsdtar", path)
    if (path := shutil.which("tar")) and _is_bsdtar(path):
        return ("bsdtar", path)
    win_candidates = [
        ("unrar", r"C:\Program Files\WinRAR\UnRAR.exe"),
        ("unrar", r"C:\Program Files (x86)\WinRAR\UnRAR.exe"),
        ("7z", r"C:\Program Files\7-Zip\7z.exe"),
        ("7z", r"C:\Program Files (x86)\7-Zip\7z.exe"),
    ]
    for kind, exe in (("unrar", "unrar"), ("unar", "unar"), ("7z", "7z"), ("7z", "7zz")):
        if path := shutil.which(exe):
            return (kind, path)
    if os.name == "nt":
        for kind, candidate in win_candidates:
            if Path(candidate).is_file():
                return (kind, candidate)
    return None


def _extract_rar(archive_path: Path, dest_dir: Path) -> None:
    """Extract a .rar (RAR4 or RAR5) archive into `dest_dir`, raising HTTPException(400) on invalid archives or
    missing system extractor."""
    with archive_path.open("rb") as fh:
        head = fh.read(8)
    if not head.startswith(b"Rar!\x1a\x07"):
        raise HTTPException(400, "That .rar could not be read.")
    found = _rar_extractor()
    if not found:
        raise HTTPException(
            400,
            "Cannot unpack .rar files here yet (needs bsdtar, unrar, unar, or 7z): rebuild/update the app, "
            "or unpack it and import the .pth and .index.",
        )
    kind, exe = found
    if kind == "bsdtar":
        cmd = [exe, "-xf", str(archive_path), "-C", str(dest_dir)]
    elif kind == "unrar":
        cmd = [exe, "x", "-o+", "-p-", "-inul", str(archive_path), str(dest_dir) + os.sep]
    elif kind == "unar":
        cmd = [exe, "-f", "-o", str(dest_dir), "-p", "", str(archive_path)]
    else:
        cmd = [exe, "x", "-y", "-p", f"-o{dest_dir}", str(archive_path)]
    try:
        res = subprocess.run(cmd, stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=120)
    except subprocess.TimeoutExpired as err:
        raise HTTPException(400, "That .rar took too long to unpack.") from err
    if res.returncode != 0:
        log.warning("RAR extraction failed (%s): %s", kind, (res.stderr or res.stdout or "").strip()[:300])
        raise HTTPException(400, "That .rar could not be read (it may be damaged or password-protected).")


def _read_extracted_voice(dest_dir: Path, title: str, octave: int) -> tuple[str, int, bytes, bytes | None]:
    root = dest_dir.resolve()
    files: list[Path] = []
    total = 0
    for dirpath, _dirnames, filenames in os.walk(root, followlinks=False):
        for fname in filenames:
            p = Path(dirpath) / fname
            if p.is_symlink():
                continue
            try:
                resolved = p.resolve()
                resolved.relative_to(root)
            except (OSError, ValueError):
                continue
            if resolved.is_file():
                total += resolved.stat().st_size
                if total > VOICE_IMPORT_MAX_BYTES:
                    raise HTTPException(400, "That file is too large to be a voice.")
                files.append(resolved)
    pth = sorted((p for p in files if p.name.lower().endswith(".pth")), key=lambda p: -p.stat().st_size)
    idx = sorted((p for p in files if p.name.lower().endswith(".index")),
                 key=lambda p: ("added" not in p.name.lower(), -p.stat().st_size))
    if not pth:
        raise HTTPException(400, "That .rar holds no voice model (.pth).")
    model = pth[0].read_bytes()
    index = idx[0].read_bytes() if idx else None
    about = next((p for p in files if p.name == "voice.json"), None)
    if about:
        with contextlib.suppress(ValueError, KeyError, TypeError, OSError):
            meta = json.loads(about.read_text(encoding="utf-8"))
            title = str(meta.get("name") or title)[:80]
            octave = persona.clamp_octave(meta.get("octave"))
    return title, octave, model, index


async def _upload_to_work(file: UploadFile, suffix: str) -> Path:
    config.WORK_DIR.mkdir(parents=True, exist_ok=True)
    temp = config.WORK_DIR / f"voice-import-{uuid.uuid4().hex[:8]}{suffix}"
    with temp.open("wb") as out:
        shutil.copyfileobj(file.file, out)
    if temp.stat().st_size > VOICE_IMPORT_MAX_BYTES:
        temp.unlink(missing_ok=True)
        raise HTTPException(400, "That file is too large to be a voice.")
    return temp


@app.post("/api/voices/import")
async def import_voice(file: list[UploadFile] = File(...)) -> dict:
    """A voice from a zip or rar (Yeufonic's export, or an RVC model with its index), or an RVC .pth on its own or
    with its .index, chosen together."""
    names = [Path(item.filename or "voice").name for item in file]
    lowers = [name.lower() for name in names]
    archives = [i for i, low in enumerate(lowers) if low.endswith((".zip", ".rar"))]
    pths = [i for i, low in enumerate(lowers) if low.endswith(".pth")]
    idxs = [i for i, low in enumerate(lowers) if low.endswith(".index")]
    if len(archives) + len(pths) + len(idxs) != len(file) or not (archives or pths):
        raise HTTPException(400, "That is not a voice: a .zip or .rar, or an RVC .pth with its .index if it has one.")
    if archives and len(file) > 1:
        raise HTTPException(400, "Import a .zip or .rar on its own.")
    if len(pths) > 1 or len(idxs) > 1:
        raise HTTPException(400, "Choose one .pth, and its .index if it has one.")
    first = archives[0] if archives else pths[0]
    name, lower = names[first], lowers[first]
    temps: list[Path] = []
    extract_dir: Path | None = None
    try:
        temps.append(temp := await _upload_to_work(file[first], Path(lower).suffix))
        title, octave, model, index = Path(name).stem.removesuffix(".voice"), 0, None, None
        if lower.endswith(".pth"):
            model = temp.read_bytes()
            if idxs:
                temps.append(loose := await _upload_to_work(file[idxs[0]], ".index"))
                index = loose.read_bytes()
                if not _is_index(index):
                    raise HTTPException(400, "That .index is not a voice index.")
        elif lower.endswith(".rar"):
            config.WORK_DIR.mkdir(parents=True, exist_ok=True)
            extract_dir = Path(tempfile.mkdtemp(dir=config.WORK_DIR, prefix="voice-rar-"))
            await asyncio.to_thread(_extract_rar, temp, extract_dir)
            title, octave, model, index = await asyncio.to_thread(_read_extracted_voice, extract_dir, title, octave)
        else:
            try:
                archive = zipfile.ZipFile(temp)
            except zipfile.BadZipFile as err:
                raise HTTPException(400, "That zip could not be read.") from err
            with archive:
                members = [m for m in archive.infolist() if not m.is_dir()]
                if sum(m.file_size for m in members) > VOICE_IMPORT_MAX_BYTES:
                    raise HTTPException(400, "That file is too large to be a voice.")
                pth = sorted((m for m in members if m.filename.lower().endswith(".pth")), key=lambda m: -m.file_size)
                idx = sorted((m for m in members if m.filename.lower().endswith(".index")),
                             key=lambda m: ("added" not in m.filename.lower(), -m.file_size))
                if not pth:
                    raise HTTPException(400, "That zip holds no voice model (.pth).")
                model = archive.read(pth[0])
                index = archive.read(idx[0]) if idx else None
                about = next((m for m in members if Path(m.filename).name == "voice.json"), None)
                if about:
                    with contextlib.suppress(ValueError, KeyError, TypeError):
                        meta = json.loads(archive.read(about))
                        title = str(meta.get("name") or title)[:80]
                        octave = persona.clamp_octave(meta.get("octave"))
        if not model or model[:2] != b"PK":       # torch.save writes a zip: anything else is not a model
            raise HTTPException(400, "That file is not a voice model.")
        made = persona.create(title, octave=octave)
        folder = persona.folder(made["id"])
        (folder / "model.pth").write_bytes(model)
        if index:
            (folder / "model.index").write_bytes(index)
        persona.ready(made["id"], str(folder / "model.pth"))
        log.info("Imported the recorded voice '%s' (%s) from %s", title, made["id"], ", ".join(names))
        return persona.one(made["id"])
    finally:
        for temp in temps:
            temp.unlink(missing_ok=True)
        if extract_dir:
            shutil.rmtree(extract_dir, ignore_errors=True)


@app.post("/api/voices/{persona_id}/index")
async def add_voice_index(persona_id: str, file: UploadFile = File(...)) -> dict:
    """An RVC index for a voice that has a model: what Likeness draws on, for a voice imported from a .pth alone."""
    record = persona.one(persona_id)
    if not persona.usable(record):
        raise HTTPException(400, "This voice has no trained model to add an index to.")
    if not (file.filename or "").lower().endswith(".index"):
        raise HTTPException(400, "That is not a voice index (.index).")
    temp = await _upload_to_work(file, ".index")
    try:
        with temp.open("rb") as head:
            if not _is_index(head.read(16)):
                raise HTTPException(400, "That .index is not a voice index.")
        shutil.move(str(temp), persona.folder(persona_id) / "model.index")
    finally:
        temp.unlink(missing_ok=True)
    log.info("Added an index to the recorded voice '%s' (%s)", record["name"], persona_id)
    return persona.one(persona_id)


@app.get("/api/starter-pack")
def starter_pack_status() -> dict:
    """Whether a Starter Pack is staged for import or already installed."""
    return starter_pack.status()


@app.post("/api/starter-pack/install")
async def starter_pack_install() -> dict:
    """Import a staged Starter Pack from DATA_DIR/starter-pack/ without restarting the app."""
    result = await asyncio.to_thread(starter_pack.install_pending)
    if result.get("installed"):
        log.info(
            "Starter Pack installed into '%s': %d takes, %d voices, %d sources",
            result["space_name"], result["takes_added"], result["voices_added"], result["sources_added"],
        )
    return result



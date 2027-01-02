"""Stem separation with Demucs or RoFormer, on CPU inside the app container.

htdemucs runs at roughly 1.3 seconds of audio per second of wall clock on four
CPU threads, so a four-minute song takes about three minutes.  That is why stems
do not use the GPU here: they would fight YuE2 for VRAM unless sent through the
engine's own queue (see jobs.separate_stems).

When the RoFormer engine is selected in Settings -> Audio, vocal/instrument
separation uses BS-RoFormer (clean vocals + instruments) and optionally
Mel-Band RoFormer Karaoke (lead vocals vs backing vocals, mixing backing vocals
back into the instruments track).
"""
from __future__ import annotations

import asyncio
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path
from typing import Callable

from . import config

ENGINES = ("demucs", "roformer")

# Model -> the stems it produces, which engine owns it, and how many passes it runs.
# htdemucs_ft is a bag of four fine-tuned models, and each draws its own progress
# bar.  htdemucs_6s adds guitar and piano, which are noticeably weaker.
#
# The two-stem Demucs ones are demucs's two-stem split of the model named: the same
# separation, written as the vocal and the sum of everything else, so the
# instruments stem is as clean as the four stems added together.
MODELS: dict[str, dict] = {
    "htdemucs": {
        "engine": "demucs",
        "label": "Fast, four stems",
        "stems": ["vocals", "drums", "bass", "other"],
        "passes": 1,
    },
    "htdemucs_ft": {
        "engine": "demucs",
        "label": "Fine tuned, four stems, slower",
        "stems": ["vocals", "drums", "bass", "other"],
        "passes": 4,
    },
    "htdemucs_6s": {
        "engine": "demucs",
        "label": "Six stems (adds guitar and piano)",
        "stems": ["vocals", "drums", "bass", "other", "guitar", "piano"],
        "passes": 1,
    },
    "htdemucs_2s": {
        "engine": "demucs",
        "label": "Vocals and instruments, two stems",
        "stems": ["vocals", "instruments"],
        "passes": 1,
        "demucs": "htdemucs",
        "two_stems": "vocals",
    },
    "htdemucs_ft_2s": {
        "engine": "demucs",
        "label": "Vocals and instruments, fine tuned, slower",
        "stems": ["vocals", "instruments"],
        "passes": 4,
        "demucs": "htdemucs_ft",
        "two_stems": "vocals",
    },
    "bs_roformer": {
        "engine": "roformer",
        "label": "BS-RoFormer: vocals and instruments (clean)",
        "stems": ["vocals", "instruments"],
        "passes": 1,
        "roformer": "bs_roformer",
    },
    "roformer_karaoke": {
        "engine": "roformer",
        "label": "BS-RoFormer + Mel-Band Karaoke (keeps backing vocals)",
        "stems": ["vocals", "instruments", "backing_vocals"],
        "passes": 2,
        "roformer": "karaoke",
    },
    "roformer_4s": {
        "engine": "roformer",
        "label": "BS-RoFormer + Demucs, four stems",
        "stems": ["vocals", "instruments", "drums", "bass", "other"],
        "passes": 2,
        "roformer": "bs_roformer",
        "demucs": "htdemucs",
    },
    "roformer_6s": {
        "engine": "roformer",
        "label": "BS-RoFormer + Demucs, six stems (adds guitar and piano)",
        "stems": ["vocals", "instruments", "drums", "bass", "other", "guitar", "piano"],
        "passes": 2,
        "roformer": "bs_roformer",
        "demucs": "htdemucs_6s",
    },
}

DEFAULT_MODEL = {
    "demucs": "htdemucs",
    "roformer": "bs_roformer",
}

# What demucs calls a stem, where it is not what the app calls it.
RENAMED = {"no_vocals": "instruments"}

# The bag with a model of its own for each source: the others need not run when theirs is not asked for.
ONE_EACH = {"htdemucs_ft": ("drums", "bass", "other", "vocals")}


def sources_for(demucs_model: str, wanted: list[str]) -> list[str] | None:
    """The sources a bag's models have to make for the stems wanted, or None when that is all of them."""
    sources = ONE_EACH.get(demucs_model, ())
    needed = {source for stem in wanted for source in ([s for s in sources if s != "vocals"] if stem == "instruments" else [stem])}
    some = [source for source in sources if source in needed]
    return some if some and len(some) < len(sources) else None

# What the engine's separating node gives, in its order: a stem's place here is the output it is read from.
ENGINE_OUTPUTS = ("vocals", "drums", "bass", "other", "guitar", "piano", "instruments", "backing_vocals")

FORMATS = ["wav", "flac", "mp3"]

# demucs encodes these itself.  MP3 is the only lossy choice, so it is pinned to
# 320 kbps rather than left to the encoder's default.
FORMAT_FLAGS = {
    "wav": [],
    "flac": ["--flac"],
    "mp3": ["--mp3", "--mp3-bitrate", "320"],
}

# Half the machine by default, so separation never starves the rest of it. This is
# the ceiling on torch's own threads, and it does real work: measured on a 3:45
# recording, the default already averages 6.5 cores.
DEFAULT_THREADS = int(os.environ.get("STEMS_THREADS") or max(1, (os.cpu_count() or 2) // 2))

# demucs applies its 8 second segments one at a time unless it is given -j, which
# defaults to 0. Four is the knee; the default scales with the machine.
DEFAULT_JOBS = int(os.environ.get("STEMS_JOBS") or min(4, max(1, (os.cpu_count() or 2) // 4)))

PROGRESS_RE = re.compile(rb"(\d{1,3})%\|")


def models_for_engine(engine: str) -> dict[str, dict]:
    eng = engine if engine in ENGINES else "demucs"
    return {k: v for k, v in MODELS.items() if v.get("engine") == eng}


def default_model_for_engine(engine: str) -> str:
    return DEFAULT_MODEL.get(engine, "htdemucs")


def is_roformer_model(model: str) -> bool:
    return MODELS.get(model, {}).get("engine") == "roformer"


def _env() -> dict:
    env = dict(os.environ)
    for key in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
        env[key] = str(DEFAULT_THREADS)
    env["TORCH_HOME"] = env.get("TORCH_HOME", "/data/models/torch")
    hf_cache = Path(env.get("HF_HOME", "/data/models/whisper")) / "hub"
    if hf_cache.exists() and any(hf_cache.glob("models--adefossez--*")):
        env.setdefault("HF_HUB_OFFLINE", "1")
    return env


class Progress:
    """Turns the percentages demucs prints into one rising figure.  A bag of models
    draws a bar per model; after the last model, demucs draws more bars while it
    writes each stem.  A bar that starts again means the next model, or, after the
    last one, the writing.  Separation maps onto 5-95 per cent, and writing is 96."""

    def __init__(self, passes: int) -> None:
        self.passes = max(1, passes)
        self.pass_index = 0
        self.last = -1
        self.writing = False

    def feed(self, pct: int) -> tuple[float, str] | None:
        if pct == self.last:
            return None
        if pct < self.last:
            if self.pass_index < self.passes - 1:
                self.pass_index += 1
            elif not self.writing:
                self.writing = True
                self.last = pct
                return 0.96, "Writing the stems"
        self.last = pct
        if self.writing:
            return None   # one bar per stem; nothing worth reporting
        done = (self.pass_index + pct / 100.0) / self.passes
        # The percentage belongs to the caller, which already has one from the
        # figure returned here.  A label that carries its own is shown twice.
        label = "Separating" if self.passes == 1 else f"Separating (model {self.pass_index + 1} of {self.passes})"
        return round(0.05 + 0.90 * max(0.0, min(1.0, done)), 4), label


def _decode_stereo_f32(src: Path, sample_rate: int = 44100):
    """Decode any audio file to float32 stereo tensor (2, samples) at ``sample_rate`` via ffmpeg."""
    import numpy as np
    import torch

    proc = subprocess.run(
        [
            "ffmpeg", "-v", "error", "-i", str(src), "-vn",
            "-ac", "2", "-ar", str(sample_rate), "-f", "f32le", "pipe:1",
        ],
        capture_output=True,
        check=True,
        timeout=600,
    )
    arr = np.frombuffer(proc.stdout, dtype=np.float32).copy()
    if arr.size == 0:
        raise RuntimeError(f"could not decode audio from {src.name}")
    frames = arr.size // 2
    arr = arr[: frames * 2].reshape(frames, 2).T
    return torch.from_numpy(arr)


def _prevent_clip(wave):
    """Pull back peak slightly below 0 dBFS only if it exceeds full scale."""
    peak = float(wave.abs().max().item()) if wave.numel() else 0.0
    if peak > 0.999:
        wave = wave * (0.999 / peak)
    return wave


def _encode_stem(wave, sample_rate: int, target: Path, fmt: str) -> None:
    """Encode stereo float32 tensor (2, samples) to FLAC, WAV, or 320k MP3 via ffmpeg."""
    import numpy as np

    w = _prevent_clip(wave.detach().float().cpu())
    pcm = np.ascontiguousarray(w.numpy().T, dtype="<f4").tobytes()
    codec = {
        "flac": ["-c:a", "flac", "-compression_level", "5"],
        "wav": ["-c:a", "pcm_s16le"],
        "mp3": ["-c:a", "libmp3lame", "-b:a", "320k"],
    }[fmt]
    subprocess.run(
        [
            "ffmpeg", "-v", "error", "-y",
            "-f", "f32le", "-ar", str(sample_rate), "-ac", "2", "-i", "pipe:0",
            *codec, str(target),
        ],
        input=pcm,
        capture_output=True,
        check=True,
        timeout=600,
    )


def _roformer_search_dirs() -> list[Path]:
    return [
        Path(config.DATA_DIR) / "models",
        Path(config.MODELS_DIR),
    ]


def _roformer_download_dir() -> Path:
    models_dir = Path(config.MODELS_DIR) / "roformer"
    try:
        models_dir.mkdir(parents=True, exist_ok=True)
        probe = models_dir / ".write_probe"
        probe.write_bytes(b"")
        probe.unlink(missing_ok=True)
        return models_dir
    except OSError:
        return Path(config.DATA_DIR) / "models" / "roformer"


def roformer_required_checkpoints(model: str) -> tuple[str, ...]:
    """Return the RoFormer checkpoint keys required by `model` (empty tuple for Demucs models)."""
    spec = MODELS.get(model) or {}
    kind = spec.get("roformer")
    if kind == "karaoke":
        return ("bs_roformer", "mel_band_karaoke")
    if kind == "bs_roformer":
        return ("bs_roformer",)
    return ()


def format_download_size(size_mb: int) -> str:
    if size_mb >= 1000:
        return f"{size_mb / 1024.0:.1f} GB"
    return f"{int(size_mb)} MB"


def missing_roformer_checkpoints(model: str) -> list[dict]:
    """Return metadata dicts for any RoFormer checkpoints required by `model` that are not yet on disk."""
    req = roformer_required_checkpoints(model)
    if not req:
        return []
    from . import roformer

    search = _roformer_search_dirs()
    missing: list[dict] = []
    for key in req:
        if roformer.find_checkpoint(key, search) is None:
            spec = roformer.CHECKPOINTS[key]
            missing.append({
                "key": key,
                "label": spec["label"],
                "size_mb": int(spec["size_mb"]),
            })
    return missing


async def _run_demucs_cli(
    src: Path,
    work: Path,
    demucs_model: str,
    fmt: str,
    passes: int,
    two_stems: str | None,
    report: Callable[[float, str], None],
    frac_start: float = 0.05,
    frac_end: float = 0.95,
    only: list[str] | None = None,
) -> dict[str, Path]:
    program = [sys.executable, str(Path(__file__).with_name("demucs_some.py")), ",".join(only)] if only else ["demucs"]
    cmd = [*program, "-n", demucs_model, "-o", str(work), "--filename", "{stem}.{ext}", *FORMAT_FLAGS[fmt]]
    if two_stems:
        cmd += ["--two-stems", two_stems]
    if DEFAULT_JOBS > 0:
        cmd += ["-j", str(DEFAULT_JOBS)]
    cmd.append(str(src))
    proc = await asyncio.create_subprocess_exec(
        *cmd, stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.STDOUT, env=_env()
    )
    assert proc.stdout is not None
    parser = Progress(passes)
    recent = b""
    try:
        while True:
            chunk = await proc.stdout.read(1024)
            if not chunk:
                break
            recent = (recent + chunk)[-4096:]
            for match in PROGRESS_RE.finditer(chunk):
                step = parser.feed(int(match.group(1)))
                if step:
                    frac, label = step
                    # Map demucs's 0.05..0.96 range into [frac_start, frac_end]
                    norm = max(0.0, min(1.0, (frac - 0.05) / 0.91))
                    report(round(frac_start + (frac_end - frac_start) * norm, 4), label)
        tail = recent.decode("utf-8", "replace").replace("\r", "\n").splitlines()[-10:]
        code = await proc.wait()
        if code != 0:
            raise RuntimeError("demucs failed: " + " / ".join(tail[-4:]))
    except asyncio.CancelledError:
        if proc.returncode is None:
            proc.kill()
            await proc.wait()
        raise
    return {RENAMED.get(path.stem, path.stem): path for path in work.rglob(f"*.{fmt}")}


async def _separate_roformer(
    src: Path,
    dest_dir: Path,
    model: str,
    wanted: list[str],
    fmt: str,
    on_progress: Callable[[float, str], None] | None = None,
    work_root: Path | None = None,
) -> dict:
    from . import roformer

    spec = MODELS[model]
    available = spec["stems"]
    keep = [s for s in wanted if s in available] or list(available)
    fmt = fmt if fmt in FORMATS else "wav"
    if work_root:
        work_root.mkdir(parents=True, exist_ok=True)
    work = Path(tempfile.mkdtemp(prefix="stems-roformer-", dir=work_root))
    started = time.time()
    cancel_ev = threading.Event()

    def report(frac: float, stage: str) -> None:
        if on_progress:
            on_progress(max(0.0, min(1.0, frac)), stage)

    def check_cancelled() -> None:
        if cancel_ev.is_set():
            raise asyncio.CancelledError()

    def run_stage1_and_stage2() -> dict[str, Path]:
        import torch

        torch.set_num_threads(DEFAULT_THREADS)
        search_dirs = _roformer_search_dirs()
        dl_dir = _roformer_download_dir()

        report(0.02, "Preparing BS-RoFormer")
        bs_ckpt = roformer.ensure_checkpoint("bs_roformer", search_dirs, dl_dir, on_progress=report)
        check_cancelled()

        report(0.10, "Reading the recording")
        mix = _decode_stereo_f32(src, roformer.SAMPLE_RATE)
        check_cancelled()

        mode = spec["roformer"]
        need_demucs = bool(spec.get("demucs")) and any(s in keep for s in ("drums", "bass", "other", "guitar", "piano"))
        s1_end = 0.52 if (mode == "karaoke" or need_demucs) else 0.92

        report(0.12, "Separating vocals (BS-RoFormer, CPU)")
        vocals, instruments, sr = roformer.separate_target(
            mix,
            roformer.SAMPLE_RATE,
            "bs_roformer",
            bs_ckpt,
            device="cpu",
            on_progress=lambda f: report(0.12 + (s1_end - 0.12) * f, "Separating vocals (BS-RoFormer, CPU)"),
            check_cancelled=check_cancelled,
        )
        check_cancelled()

        tensors: dict[str, torch.Tensor] = {
            "vocals": vocals,
            "instruments": instruments,
        }

        if mode == "karaoke":
            report(0.54, "Preparing Mel-Band RoFormer Karaoke")
            mel_ckpt = roformer.ensure_checkpoint("mel_band_karaoke", search_dirs, dl_dir, on_progress=report)
            check_cancelled()
            report(0.56, "Separating backing vocals (Mel-Band Karaoke, CPU)")
            lead_vocals, backing_vocals, _ = roformer.separate_target(
                vocals,
                sr,
                "mel_band_karaoke",
                mel_ckpt,
                device="cpu",
                on_progress=lambda f: report(0.56 + 0.36 * f, "Separating backing vocals (Mel-Band Karaoke, CPU)"),
                check_cancelled=check_cancelled,
            )
            check_cancelled()
            tensors["vocals"] = lead_vocals
            tensors["backing_vocals"] = backing_vocals
            tensors["instruments"] = instruments + backing_vocals

        produced: dict[str, Path] = {}
        report(0.93 if not need_demucs else 0.56, "Writing the stems")
        for name, wave in tensors.items():
            if name in keep or (need_demucs and name == "instruments"):
                stem_fmt = fmt if name in keep else "flac"
                out_path = work / f"{name}.{stem_fmt}"
                _encode_stem(wave, sr, out_path, stem_fmt)
                produced[name] = out_path
        return produced

    try:
        produced = await asyncio.to_thread(run_stage1_and_stage2)
        need_demucs = bool(spec.get("demucs")) and any(s in keep for s in ("drums", "bass", "other", "guitar", "piano"))
        if need_demucs:
            inst_path = produced["instruments"]
            demucs_dir = work / "demucs"
            demucs_dir.mkdir(parents=True, exist_ok=True)
            sub = await _run_demucs_cli(
                inst_path, demucs_dir, spec["demucs"], fmt, 1, None, report, frac_start=0.58, frac_end=0.96
            )
            for name in ("drums", "bass", "other", "guitar", "piano"):
                if name in sub:
                    produced[name] = sub[name]
            # If instruments was written as flac only for Demucs input and user wanted another fmt, re-encode or skip
            if "instruments" not in keep:
                produced.pop("instruments", None)

        report(0.98, "Collecting the stems")
        dest_dir.mkdir(parents=True, exist_ok=True)
        out: dict[str, str] = {}
        for name in keep:
            source = produced.get(name)
            if source and source.is_file():
                target = dest_dir / f"{name}.{fmt}"
                shutil.move(str(source), str(target))
                out[name] = str(target)
        if not out:
            raise RuntimeError("RoFormer produced no stems")
        report(1.0, "Done")
        return {"stems": out, "model": model, "format": fmt, "seconds": round(time.time() - started, 1)}
    except asyncio.CancelledError:
        cancel_ev.set()
        raise
    finally:
        shutil.rmtree(work, ignore_errors=True)


async def separate(
    src: Path,
    dest_dir: Path,
    model: str,
    wanted: list[str],
    fmt: str,
    on_progress: Callable[[float, str], None] | None = None,
    work_root: Path | None = None,
) -> dict:
    """Run Demucs or RoFormer and keep only the requested stems.  Cancelling the task
    stops separation cleanly.  work_root should share a filesystem with dest_dir, so
    the finished stems are moved into place with a rename."""
    if model not in MODELS:
        raise ValueError(f"unknown model {model!r}")
    spec = MODELS[model]
    if spec.get("engine") == "roformer":
        return await _separate_roformer(src, dest_dir, model, wanted, fmt, on_progress=on_progress, work_root=work_root)

    available = spec["stems"]
    passes = spec["passes"]
    keep = [s for s in wanted if s in available] or available
    fmt = fmt if fmt in FORMATS else "wav"

    if work_root:
        work_root.mkdir(parents=True, exist_ok=True)
    work = Path(tempfile.mkdtemp(prefix="stems-", dir=work_root))
    started = time.time()

    def report(frac: float, stage: str) -> None:
        if on_progress:
            on_progress(max(0.0, min(1.0, frac)), stage)

    try:
        report(0.02, "Loading the model")
        demucs_model = spec.get("demucs", model)
        only = sources_for(demucs_model, keep)
        named = await _run_demucs_cli(
            src, work, demucs_model, fmt, len(only) if only else passes, spec.get("two_stems"), report, only=only
        )
        produced = {name: path for name, path in named.items() if name in available}
        if not produced:
            raise RuntimeError("demucs produced no stems")

        report(0.98, "Collecting the stems")
        dest_dir.mkdir(parents=True, exist_ok=True)
        out: dict[str, str] = {}
        for name in keep:
            source = produced.get(name)
            if source:
                target = dest_dir / f"{name}.{fmt}"
                shutil.move(str(source), str(target))
                out[name] = str(target)
        report(1.0, "Done")
        return {"stems": out, "model": model, "format": fmt, "seconds": round(time.time() - started, 1)}
    finally:
        shutil.rmtree(work, ignore_errors=True)


def installed() -> bool:
    return shutil.which("demucs") is not None

"""The voice service: train a recorded voice (Applio RVC v2), and sing a take's vocal in it.

A small HTTP server in front of Applio (MIT) and a BS-Roformer separator, run one job at a time.  The app owns the
GPU schedule: it frees the engine before it asks for anything here, so this never shares the card with a render.

    GET  /health                    {"ok": true, "engine": "applio", "models": {...}, "refinegan_ready": bool, ...}
    POST /train    {"id", "sources": [paths], "separate": bool, "epochs": int, "trainer": str, "download_ok": bool}
    GET  /jobs/<id>                 {"state": queued|running|done|failed, "progress": 0..1, "stage", "error"}
    POST /jobs/<id>/stop            ends a training run: the step under way is terminated, its files removed
    POST /convert  {"id", "input", "output", "octave": int, "f0_method": str, ...} -> {"ok": true} when written
    POST /audition {"id", "loop", "output", "octave", "likeness", "f0_method", ...} -> {"ok": true, "seconds"}
    POST /audition/free             lets go of the voice an audition holds on the card

Paths are the app's own (/data/...): this container mounts the same data folder.  A voice's files go to
/data/voices/<id>/: model.pth and model.index, vocals/ (each song separated) and excerpts/ (what was trained on), and a
work folder that is removed once training succeeds.
"""
from __future__ import annotations

import glob
import hashlib
import json
import math
import os
import random
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import threading
import time
import traceback
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

# Where Applio lives: /opt/rvc in the container; native installs set RVC_DIR to their copy.  Model weights live under
# VOICE_MODELS_DIR (linked from RVC/rvc/models), and Applio writes per-voice training runs under APPLIO_LOGS_DIR
# while reading mute assets from APPLIO_CODE_ROOT/logs.
RVC = Path(os.environ.get("RVC_DIR", "/opt/rvc"))
ASSETS = Path(os.environ.get("VOICE_MODELS_DIR", str(RVC / "rvc" / "models")))
LOGS = Path(os.environ.get("APPLIO_LOGS_DIR", str(RVC / "logs")))
VOICES = Path(os.environ.get("VOICES_DIR", "/data/voices"))
SEPARATOR = "model_bs_roformer_ep_317_sdr_12.9755.ckpt"
PY = sys.executable                      # Applio's steps run in this service's own Python
HOST = os.environ.get("VOICE_HOST", "0.0.0.0")
PORT = int(os.environ.get("VOICE_PORT", "8190"))
_DEFAULT_PYTHONPATH = os.pathsep.join((str(RVC), str(RVC / "rvc" / "train")))
_DEFAULT_CFG_DIR = str(Path(tempfile.gettempdir()) / "applio-config")
for key, value in (
    ("PYTHONPATH", _DEFAULT_PYTHONPATH),
    ("PYTHONSAFEPATH", "1"),
    ("RVC_CUDA_GRAPH", "0"),
    ("PYTHONUNBUFFERED", "1"),
    ("PYTHONUTF8", "1"),
    ("APPLIO_CODE_ROOT", str(RVC)),
    ("APPLIO_LOGS_DIR", str(LOGS)),
    ("APPLIO_CONFIG_DIR", _DEFAULT_CFG_DIR),
):
    os.environ.setdefault(key, value)

# Where the GPU's steps run: an NVIDIA card (the container, Windows, Linux), or Apple's GPU (VOICE_DEVICE=mps).
DEVICE = os.environ.get("VOICE_DEVICE", "").strip().lower() or "cuda"
if DEVICE == "mps":
    os.environ.setdefault("PYTORCH_ENABLE_MPS_FALLBACK", "1")
if sys.platform == "darwin":
    # faiss and torch each bring their own OpenMP on a Mac, and a conversion using both crashes outright unless it keeps
    # to one thread.
    os.environ.setdefault("OMP_NUM_THREADS", "1")

# Conversions run in this process (see sing_here); VOICE_WARM=0 runs them as scripts, as before.
WARM_CONVERT = os.environ.get("VOICE_WARM", "1").strip().lower() not in ("0", "no", "off", "false")
JOBS: dict[str, dict] = {}
LOCK = threading.Lock()                  # one GPU job at a time: a training run or a conversion
RUNNING: dict = {}                       # the step under way, so a stop can end it: {"job": id, "proc": Popen}

APPLIO_HF = "https://huggingface.co/IAHispano/Applio/resolve/main/Resources"
VOICE_MIRROR_HF = "https://huggingface.co/pshields/yeufonic-voice-models/resolve/main"
REFINEGAN_FILES = (
    ("embedders/spin-v2/config.json", "embedders/spin-v2/config.json", 1492,
     "8d3fbf68edffae2afafaa9083002fdb53a8ccc5fe1c0b6af5f0db1bd9f7fad61", "Spin-v2 embedder", "spin-v2"),
    ("embedders/spin-v2/pytorch_model.bin", "embedders/spin-v2/pytorch_model.bin", 378356791,
     "9a9ac0be326057b17607a988be497793817f8274e987cf691a1b61192510f823", "Spin-v2 embedder", "spin-v2"),
    ("pretraineds/refinegan/f0G32k.pth", "refinegan/f0G32k.pth", 140604497,
     "daad0a22ade3a1f206a65432ffe1705d090631b856d46781a8703e4ce0203484", "RefineGAN 32k pretrained", "refinegan"),
    ("pretraineds/refinegan/f0D32k.pth", "refinegan/f0D32k.pth", 188166756,
     "3156102c0578a5c4a426a00e454abff274f287f4146c9db757546d36544296f7", "RefineGAN 32k pretrained", "refinegan"),
)


def batch_size() -> int:
    """Clips trained on at once, by the card's memory (the engine is unloaded while a voice trains)."""
    try:
        got = subprocess.run([PY, "-c", "import torch; print(torch.cuda.get_device_properties(0).total_memory)"],
                             capture_output=True, text=True, timeout=60)
        gib = int(got.stdout.strip()) / 2**30
    except Exception:  # noqa: BLE001 - no card to ask: the cautious size
        return 4
    return 2 if gib < 7 else 4 if gib < 11 else 8 if gib < 20 else 12


BATCH = 4


class Stopped(Exception):
    pass


class NeedsDownloadError(RuntimeError):
    """Raised when an optional model set (Spin-v2 / RefineGAN) is missing and download_ok was not approved."""

    def __init__(self, missing_files: list[dict], action: str = "run this step") -> None:
        groups, total_mb, size_label = _optional_groups(missing_files)
        names = " + ".join(g["label"] for g in groups) or "RefineGAN + Spin-v2"
        detail = f"{names} weights ({size_label}, one-time download) are needed to {action}."
        super().__init__(detail)
        self.missing_files = missing_files
        self.payload = {
            "error": detail,
            "detail": detail,
            "needs_download": True,
            "models": groups,
            "files": [m["path"] for m in missing_files],
            "size_mb": total_mb,
            "size_label": size_label,
        }


def remove_tree(path: Path) -> None:
    """A folder and what is in it.  On Windows a file a step has just closed can stay locked for a moment (a child
    process still exiting, a virus scanner reading it), so a refusal is tried again before it is left for the next run."""
    for attempt in range(6):
        shutil.rmtree(path, ignore_errors=True)
        if not path.exists():
            return
        time.sleep(1 + attempt)


def _migrate_legacy_models() -> None:
    """Link or copy matching weights from the older RVC layout into Applio's layout on upgrades."""
    moves = (
        (ASSETS / "rmvpe" / "rmvpe.pt", ASSETS / "predictors" / "rmvpe.pt"),
        (ASSETS / "pretrained_v2" / "f0G48k.pth", ASSETS / "pretraineds" / "hifi-gan" / "f0G48k.pth"),
        (ASSETS / "pretrained_v2" / "f0D48k.pth", ASSETS / "pretraineds" / "hifi-gan" / "f0D48k.pth"),
    )
    for src, dst in moves:
        if dst.exists() or not src.is_file():
            continue
        try:
            dst.parent.mkdir(parents=True, exist_ok=True)
            try:
                os.link(src, dst)
            except OSError:
                shutil.copy2(src, dst)
        except OSError:
            pass


def _format_size_mb(size_mb: int) -> str:
    return f"{size_mb / 1024.0:.1f} GB" if size_mb >= 1000 else f"{int(size_mb)} MB"


def _optional_groups(missing_files: list[dict]) -> tuple[list[dict], int, str]:
    by_group: dict[str, dict] = {}
    total_bytes = 0
    for item in missing_files:
        total_bytes += int(item["size_bytes"])
        grp = item["group"]
        if grp not in by_group:
            by_group[grp] = {"key": grp, "label": item["label"], "bytes": 0}
        by_group[grp]["bytes"] += int(item["size_bytes"])
    groups = [
        {"key": g["key"], "label": g["label"], "size_mb": max(1, int(round(g["bytes"] / (1024 * 1024))))}
        for g in by_group.values()
    ]
    total_mb = max(1, int(round(total_bytes / (1024 * 1024)))) if total_bytes else 0
    return groups, total_mb, _format_size_mb(total_mb) if total_mb else "0 MB"


def missing_optional_models(trainer: str = "hifigan", embedder: str | None = None) -> list[dict]:
    """Return file entries for missing RefineGAN / Spin-v2 weights required by `trainer` or `embedder`."""
    want_groups: set[str] = set()
    if str(embedder or "").strip().lower() == "spin-v2":
        want_groups.add("spin-v2")
    elif str(trainer or "hifigan").strip().lower() == "refinegan":
        want_groups.update(("spin-v2", "refinegan"))
    if not want_groups:
        return []
    missing: list[dict] = []
    for local_rel, remote_rel, size, sha, label, group in REFINEGAN_FILES:
        if group not in want_groups:
            continue
        dest = ASSETS / local_rel
        if not dest.is_file():
            urls = [f"{VOICE_MIRROR_HF}/{remote_rel}", f"{APPLIO_HF}/{remote_rel}"]
            missing.append({
                "path": local_rel,
                "size_bytes": size,
                "size_mb": max(1, int(round(size / (1024 * 1024)))) if size >= 512 * 1024 else 0,
                "sha256": sha,
                "label": label,
                "group": group,
                "url": urls[0],
                "urls": urls,
            })
    return missing


def download_optional_models(items: list[dict], job: dict | None = None) -> None:
    """Download approved optional Applio weights with SHA-256 verification and atomic replacement."""
    total_bytes = sum(max(1, int(item["size_bytes"])) for item in items)
    done_bytes = 0
    for item in items:
        if job is not None and job.get("stop"):
            raise Stopped()
        dest = ASSETS / item["path"]
        if dest.is_file():
            done_bytes += int(item["size_bytes"])
            continue
        dest.parent.mkdir(parents=True, exist_ok=True)
        part = dest.with_name(dest.name + ".part")
        urls = [u for u in (item.get("urls") or [item["url"]]) if u]
        file_start = done_bytes
        last_err: Exception | None = None
        for idx, url in enumerate(urls):
            part.unlink(missing_ok=True)
            done_bytes = file_start
            digest = hashlib.sha256()
            if job is not None:
                job.update(stage="downloading", progress=0.08 * min(1.0, done_bytes / max(1, total_bytes)))
            print(f"[voice] downloading {item['path']} from {url}", flush=True)
            try:
                req = urllib.request.Request(url, headers={"User-Agent": "Yeufonic/1.0"})
                with urllib.request.urlopen(req, timeout=120) as resp, part.open("wb") as out:
                    while True:
                        if job is not None and job.get("stop"):
                            raise Stopped()
                        chunk = resp.read(1024 * 1024)
                        if not chunk:
                            break
                        out.write(chunk)
                        digest.update(chunk)
                        done_bytes += len(chunk)
                        if job is not None:
                            job["progress"] = 0.08 * min(1.0, done_bytes / max(1, total_bytes))
                got = digest.hexdigest()
                if got.lower() != item["sha256"].lower():
                    raise RuntimeError(f"Checksum mismatch for {item['path']} (expected {item['sha256']}, got {got})")
                part.replace(dest)
                last_err = None
                break
            except Stopped:
                part.unlink(missing_ok=True)
                raise
            except Exception as exc:  # noqa: BLE001 - fall back to next mirror URL
                part.unlink(missing_ok=True)
                last_err = exc
                if idx + 1 < len(urls):
                    print(f"[voice] mirror failed for {item['path']} ({exc}), trying fallback", flush=True)
        if last_err is not None:
            raise last_err


def needed() -> dict:
    """The core model files this service cannot work without, and whether each is there."""
    _migrate_legacy_models()
    files = {
        "content encoder": ASSETS / "embedders" / "contentvec" / "pytorch_model.bin",
        "content config": ASSETS / "embedders" / "contentvec" / "config.json",
        "pitch tracker (RMVPE)": ASSETS / "predictors" / "rmvpe.pt",
        "pitch tracker (FCPE)": ASSETS / "predictors" / "fcpe.pt",
        "base generator": ASSETS / "pretraineds" / "hifi-gan" / "f0G48k.pth",
        "base discriminator": ASSETS / "pretraineds" / "hifi-gan" / "f0D48k.pth",
        "separator": ASSETS / "pymss" / "vocal" / "vocal_extraction" / SEPARATOR,
    }
    return {name: path.exists() for name, path in files.items()}


def _terminate_proc(proc: subprocess.Popen, force: bool = False) -> None:
    """Terminate a voice subprocess and all of its child processes (Applio core.py spawns train.py / extract.py)."""
    if proc.poll() is not None:
        return
    if os.name == "nt":
        try:
            subprocess.run(["taskkill", "/F", "/T", "/PID", str(proc.pid)],
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=10)
            return
        except Exception:  # noqa: BLE001
            pass
    else:
        try:
            os.killpg(os.getpgid(proc.pid), signal.SIGKILL if force else signal.SIGTERM)
            return
        except Exception:  # noqa: BLE001
            pass
    try:
        proc.kill() if force else proc.terminate()
    except OSError:
        pass


def run(args: list[str], job: dict | None = None, log: Path | None = None) -> None:
    """One voice-service subprocess step.  Its output goes to the job's log, which training reads its epoch from."""
    if job is not None and job.get("stop"):
        raise Stopped()
    env = os.environ.copy()
    py_paths = [str(RVC), str(RVC / "rvc" / "train")]
    if env.get("PYTHONPATH"):
        py_paths.append(env["PYTHONPATH"])
    env["PYTHONPATH"] = os.pathsep.join(py_paths)
    env["APPLIO_CODE_ROOT"] = str(RVC)
    env["APPLIO_LOGS_DIR"] = str(LOGS)
    env.setdefault("APPLIO_CONFIG_DIR", _DEFAULT_CFG_DIR)
    out = open(log, "a", encoding="utf-8") if log else subprocess.DEVNULL
    popen_kw = {"start_new_session": True} if os.name != "nt" else {}
    try:
        proc = subprocess.Popen([PY, *args], cwd=RVC, env=env, stdout=out, stderr=subprocess.STDOUT, **popen_kw)
        RUNNING.update(job=job, proc=proc)
        stopped_at: float | None = None
        while True:
            try:
                proc.wait(timeout=5)
                break
            except subprocess.TimeoutExpired:
                if job is not None and log is not None:
                    try:
                        job["activity"] = int(log.stat().st_size)
                    except OSError:
                        pass
                if job is not None and job.get("stop"):
                    if stopped_at is None:
                        stopped_at = time.monotonic()
                        _terminate_proc(proc, force=False)
                    elif time.monotonic() - stopped_at >= 5.0:
                        _terminate_proc(proc, force=True)
    finally:
        RUNNING.clear()
        if log:
            out.close()
    if job is not None and job.get("stop"):
        raise Stopped()
    if proc.returncode != 0:
        raise RuntimeError(f"{Path(args[0]).name} failed: {_reason(log)}")


def _dump_log_tail(log: Path | None, label: str, max_lines: int = 60) -> None:
    if not log or not log.exists():
        return
    try:
        lines = log.read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError:
        return
    tail = [line for line in lines[-max_lines:] if line.strip()]
    if tail:
        print(f"[{label}] last {len(tail)} lines of {log.name}:\n" + "\n".join(tail), flush=True)


def _reason(log: Path | None) -> str:
    """The last error line of a step's log, rather than a traceback's tail: what the app shows and logs."""
    if not log or not log.exists():
        return "no log"
    lines = [line.strip() for line in log.read_text(encoding="utf-8", errors="replace").splitlines()]
    errors = [
        line for line in lines
        if (re.match(r"^[\w.]*(Error|Exception)\b", line) or line.startswith(("ERROR:", "Error:")))
        and "Warning" not in line
    ]
    return (errors[-1] if errors else next((line for line in reversed(lines) if line), "no output"))[:300]


def separate(source: Path, out_dir: Path) -> tuple[Path, Path]:
    """A recording split into its vocal and the rest, with BS-Roformer."""
    out_dir.mkdir(parents=True, exist_ok=True)
    run(["-m", "pymss.cli", "infer", "--model-dir", str(ASSETS / "pymss"), "-i", str(source), "-o", str(out_dir),
         "--device", DEVICE, "--format", "flac", "--flac-bit-depth", "PCM_24", SEPARATOR])
    return _separated(source, out_dir)


def _separated(source: Path, out_dir: Path) -> tuple[Path, Path]:
    """The vocal and the rest the separator wrote for `source`."""
    stem = source.stem
    vocals = next(iter(glob.glob(str(out_dir / f"{glob.escape(stem)}_Vocals.flac"))), None)
    rest = next(iter(glob.glob(str(out_dir / f"{glob.escape(stem)}_Instrumental.flac"))), None)
    if not vocals or not rest:
        raise RuntimeError(f"the separator wrote nothing for {source.name}")
    return Path(vocals), Path(rest)


def mono(source: Path, dest: Path) -> None:
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(source), "-ac", "1", "-ar", "44100", str(dest)], check=True)


FRAME_SECONDS = 0.05
SINGING_BELOW_LOUD_DB = 25.0      # a frame counts as singing within this many dB of the vocal's loud passages


def singing_frames(samples, rate: int):
    """Which 50 ms frames of a separated vocal hold singing: within 25 dB of its loud passages (95th percentile)."""
    import numpy as np  # noqa: PLC0415 - only the training path needs it

    hop = max(1, int(rate * FRAME_SECONDS))
    count = len(samples) // hop
    if count == 0:
        return np.zeros(0, dtype=bool)
    frames = samples[: count * hop].reshape(count, hop)
    rms = np.sqrt((frames.astype("float64") ** 2).mean(axis=1)) + 1e-9
    loud = np.percentile(rms, 95)
    return rms > loud * 10 ** (-SINGING_BELOW_LOUD_DB / 20)


def share_out(singing: list[float], total: float) -> list[float]:
    """How many seconds of singing to take from each song: an equal share of the total, and what a song lacks of its
    share goes to the others."""
    shares = [0.0] * len(singing)
    open_ = [i for i, have in enumerate(singing) if have > 0]
    left = total
    while open_ and left > 1e-6:
        each = left / len(open_)
        short = [i for i in open_ if singing[i] - shares[i] <= each]
        if not short:
            for i in open_:
                shares[i] += each
            break
        for i in short:
            left -= singing[i] - shares[i]
            shares[i] = singing[i]
        open_ = [i for i in open_ if i not in short]
    return shares


def excerpt_with(mask, need_frames: int) -> tuple[int, int]:
    """The frames [a, b) around the middle of a vocal that hold `need_frames` of singing (all of it if it has less)."""
    a = b = len(mask) // 2
    have = 0
    while have < need_frames and (a > 0 or b < len(mask)):
        if b < len(mask):
            have += int(mask[b])
            b += 1
        if have < need_frames and a > 0:
            a -= 1
            have += int(mask[a])
    return a, b


def _normalize_trainer(trainer: str | None) -> str:
    return "refinegan" if str(trainer or "hifigan").strip().lower() == "refinegan" else "hifigan"


def _prune_bad_clips(sliced_dir: Path) -> list[Path]:
    """Drop empty, silent, or non-finite (NaN/Inf) preprocessed clips before feature extraction.

    Applio's post-normalization divides by a chunk's peak amplitude without guarding against pure
    silence (0 / 0 -> NaN), which later crashes librosa during embedding extraction.
    """
    if not sliced_dir.is_dir():
        return []
    import numpy as np  # noqa: PLC0415
    import soundfile  # noqa: PLC0415

    kept: list[Path] = []
    removed = 0
    for wav in sorted(sliced_dir.glob("*.wav")):
        try:
            data, _ = soundfile.read(str(wav), dtype="float32")
            ok = data.size > 0 and bool(np.isfinite(data).all()) and float(np.max(np.abs(data))) >= 1e-5
        except Exception:  # noqa: BLE001
            ok = False
        if ok:
            kept.append(wav)
        else:
            wav.unlink(missing_ok=True)
            removed += 1
    if removed:
        print(f"[voice] dropped {removed} silent or non-finite preprocessed clip(s)", flush=True)
    return kept


def train(job: dict, voice: str, sources: list, default_split: bool, epochs: int, minutes: float = 0.0,
          trainer: str = "hifigan", download_ok: bool = False) -> None:
    use_trainer = _normalize_trainer(trainer)
    missing = missing_optional_models(trainer=use_trainer)
    if missing:
        if not download_ok:
            raise NeedsDownloadError(missing, action="train with RefineGAN + Spin-v2")
        download_optional_models(missing, job=job)

    folder = VOICES / voice
    work = folder / "work"
    shutil.rmtree(work, ignore_errors=True)
    trainset = work / "trainset"
    trainset.mkdir(parents=True)
    log = work / "train.log"
    kept = work / "vocals"   # each song's separated vocal, kept with the voice once it has trained
    kept.mkdir()
    vocals = []
    for index, item in enumerate(sources):
        # Each source says whether it is separated first (a full song) or used as it is (vocals alone); a plain path
        # follows the request's own "separate".
        name, split = (item["path"], bool(item.get("separate", True))) if isinstance(item, dict) else (item, default_split)
        job.update(stage="separating" if split else "preparing", progress=0.1 * index / max(1, len(sources)))
        source = Path(name)
        print(f"[{voice}] {job['stage']} {index + 1}/{len(sources)}: {source.name}", flush=True)
        if job.get("stop"):
            raise Stopped()
        vocal = separate(source, work / "sep")[0] if split else source
        if split:   # corpus songs are all "original.*", so the song's folder names it
            label = source.parent.name if source.stem == "original" else source.stem
            shutil.move(str(vocal), kept / f"{index:03d} {label}.flac")
            vocal = kept / f"{index:03d} {label}.flac"
        staged = work / "mono" / f"{index:03d}.wav"
        staged.parent.mkdir(parents=True, exist_ok=True)
        mono(vocal, staged)
        vocals.append(staged)
    # The singing asked for, shared across the songs: each gives the stretch around its middle that holds its share.
    import soundfile  # noqa: PLC0415 - only training needs it, and only from here on

    loaded = [soundfile.read(str(path), dtype="float32") for path in vocals]
    masks = [singing_frames(samples, rate) for samples, rate in loaded]
    singing = [float(mask.sum()) * FRAME_SECONDS for mask in masks]
    shares = share_out(singing, minutes * 60) if minutes > 0 else singing
    for index, ((samples, rate), mask, share) in enumerate(zip(loaded, masks, shares)):
        if share <= 0:
            continue
        a, b = excerpt_with(mask, int(round(share / FRAME_SECONDS)))
        hop = max(1, int(rate * FRAME_SECONDS))
        soundfile.write(str(trainset / f"{index:03d}.wav"), samples[a * hop: b * hop], rate)
    job.update(singing_seconds=round(sum(shares)), available_seconds=round(sum(singing)))
    print(f"[{voice}] {sum(shares) / 60:.1f} of {sum(singing) / 60:.1f} minutes of singing, from {len(vocals)} "
          f"recording(s)", flush=True)
    shutil.rmtree(work / "mono", ignore_errors=True)
    if not any(trainset.iterdir()):
        raise RuntimeError("no singing was found in these recordings")

    sr_hz, vocoder, embedder = ("32000", "RefineGAN", "spin-v2") if use_trainer == "refinegan" else ("48000", "HiFi-GAN", "contentvec")
    exp = f"v-{voice}"
    logs = LOGS / exp
    shutil.rmtree(logs, ignore_errors=True)
    logs.mkdir(parents=True)
    workers = str(max(1, (os.cpu_count() or 4) // 2))
    gpu_arg = "0" if DEVICE in ("cuda", "mps") else "-"

    job.update(stage="analysing", progress=0.1)
    run(["core.py", "preprocess", "--model-name", exp, "--dataset-path", str(trainset), "--sample-rate", sr_hz,
         "--cpu-cores", workers, "--cut-preprocess", "Automatic", "--normalization-mode", "post"],
        job=job, log=log)
    clips = _prune_bad_clips(logs / "sliced_audios")
    if len(clips) < 3:
        shutil.rmtree(logs, ignore_errors=True)
        logs.mkdir(parents=True)
        run(["core.py", "preprocess", "--model-name", exp, "--dataset-path", str(trainset), "--sample-rate", sr_hz,
             "--cpu-cores", workers, "--cut-preprocess", "Simple", "--chunk-len", "1.5", "--overlap-len", "0.3",
             "--normalization-mode", "pre"], job=job, log=log)
        clips = _prune_bad_clips(logs / "sliced_audios")
    if not clips:
        raise RuntimeError("no singing was found in these recordings")

    run(["core.py", "extract", "--model-name", exp, "--f0-method", "rmvpe", "--cpu-cores", workers,
         "--gpu", gpu_arg, "--sample-rate", sr_hz, "--embedder-model", embedder, "--include-mutes", "2"],
        job=job, log=log)
    if not ((logs / "config.json").is_file() and (logs / "filelist.txt").is_file()):
        _dump_log_tail(log, voice)
        raise RuntimeError(f"feature extraction failed: {_reason(log)}")

    use_batch = min(BATCH, max(1, len(clips) // 4))
    save_every = next((d for d in range(min(max(1, int(epochs)), 100), 0, -1) if epochs % d == 0), 1)
    job.update(stage="training", progress=0.15, clips=len(clips))
    print(f"[{voice}] training ({vocoder} / {embedder}, {sr_hz} Hz) on {len(clips)} clips, {epochs} passes", flush=True)
    watcher = threading.Thread(target=_follow_epochs, args=(job, log, epochs), daemon=True)
    watcher.start()
    run(["core.py", "train", "--model-name", exp, "--vocoder", vocoder, "--save-every-epoch", str(save_every),
         "--save-only-latest", "--save-every-weights", "--total-epoch", str(epochs), "--sample-rate", sr_hz,
         "--batch-size", str(use_batch), "--gpu", gpu_arg, "--pretrained", "--index-algorithm", "Auto"],
        job=job, log=log)
    job["epochs_done"] = epochs

    pths = sorted(logs.glob(f"{exp}_*.pth"), key=lambda p: p.stat().st_mtime)
    index = next(iter(sorted(logs.glob(f"{exp}.index"))), None) or next(iter(sorted(logs.glob("*.index"))), None)
    if not pths or index is None:
        _dump_log_tail(log, voice)
        raise RuntimeError(f"training finished without a model: {_reason(log)}")
    shutil.move(str(pths[-1]), folder / "model.pth")
    shutil.copy(index, folder / "model.index")
    for name, made in (("vocals", kept), ("excerpts", trainset)):   # what it learned from: whole, and as trained
        shutil.rmtree(folder / name, ignore_errors=True)
        if any(made.iterdir()):
            shutil.move(str(made), folder / name)
    remove_tree(logs)                                # the checkpoints are half a gigabyte; the model is all that is used
    remove_tree(work)


def _follow_epochs(job: dict, log: Path, epochs: int) -> None:
    while job.get("state") == "running" and not job.get("epochs_done"):
        try:
            text = log.read_text(encoding="utf-8", errors="replace")
            found = [int(x) for x in re.findall(r"[Ee]poch[:=]\s*(\d+)", text)]
            if found:
                job["progress"] = 0.15 + 0.8 * min(1.0, max(found) / epochs)
        except OSError:
            pass
        time.sleep(5)


MAX_LEVEL_DB = 12.0       # the most the converted vocal is moved to meet the original's level
MAX_PRESENCE_DB = 6.0     # the most its presence (2 kHz and up) is lifted to meet the original's
ROOM_WET = 0.14           # how much of a short synthetic room goes under the converted vocal
ROOM_SECONDS = 1.2
# RVC pitch-tracking & tail cleanup: BS-Roformer's separated vocal keeps reverb tails and faint bleed at the end
# of sung lines; RMVPE's stock 0.03 threshold and 50 Hz floor pitch-track those quiet tails as plunging low notes,
# which RVC's vocoder turns into an end-of-line groan.
RMVPE_THRED = 0.08
F0_FLOOR_HZ = 75.0
VOCAL_HP_HZ = 80.0
TAIL_GATES: dict[str, tuple[float, float] | None] = {
    "off": None,
    "gentle": (-34.0, -48.0),
    "standard": (-28.0, -42.0),
    "firm": (-22.0, -34.0),
    "tight": (-18.0, -28.0),
}


def _tail_gate_levels(mode: str | None) -> tuple[float, float] | None:
    key = str(mode or "standard").strip().lower()
    return TAIL_GATES.get(key, TAIL_GATES["standard"])


def _normalize_f0_method(value: str | None) -> str:
    return "rmvpe" if str(value or "fcpe").strip().lower() == "rmvpe" else "fcpe"


def clean_f0(f0, floor_hz: float = F0_FLOOR_HZ):
    """Remove sub-vocal F0 drops, isolated short blips, and phrase-end pitch plunges that make RVC groan."""
    import numpy as np  # noqa: PLC0415

    arr = np.asarray(f0)
    out = arr.astype("float64", copy=True)
    if out.size == 0:
        return arr.copy()
    out[~np.isfinite(out) | (out < floor_hz)] = 0.0

    # Walk voiced runs: drop isolated <=30 ms blips, and trim sharp downward plunges (>7 semitones) right at run ends.
    n = len(out)
    i = 0
    while i < n:
        if out[i] <= 0.0:
            i += 1
            continue
        start = i
        while i < n and out[i] > 0.0:
            i += 1
        end = i
        if end - start <= 3:
            out[start:end] = 0.0
            continue
        if end - start >= 6:
            anchor_slice = out[max(start, end - 8): max(start + 1, end - 4)]
            anchor = float(np.median(anchor_slice)) if anchor_slice.size else 0.0
            if anchor > 0.0:
                trimmed = 0
                while end - start > 3 and trimmed < 5:
                    tail = out[end - 1]
                    if tail < anchor * 0.67 or tail > anchor * 1.6:
                        out[end - 1] = 0.0
                        end -= 1
                        trimmed += 1
                    else:
                        break

    # Light 3-frame median filter on interior voiced frames to remove single-frame octave glitches.
    if n >= 3:
        prev_v = out[:-2]
        curr_v = out[1:-1]
        next_v = out[2:]
        interior = (prev_v > 0.0) & (curr_v > 0.0) & (next_v > 0.0)
        if np.any(interior):
            tri = np.stack([prev_v[interior], curr_v[interior], next_v[interior]], axis=0)
            out[1:-1][interior] = np.median(tri, axis=0)
    return out.astype(arr.dtype, copy=False)


def _vocal_gate_envelope(mono, rate: int, open_db: float = -32.0, close_db: float = -48.0, release_ms: float = 70.0):
    """Smooth click-free 0..1 gain envelope keyed off the vocal's singing level (attenuates quiet reverb/bleed tails)."""
    import numpy as np  # noqa: PLC0415

    x = np.asarray(mono, dtype="float64")
    n = len(x)
    if n == 0:
        return np.zeros(0, dtype="float64")
    peak = float(np.max(np.abs(x)))
    if peak < 1e-6:
        return np.zeros(n, dtype="float64")

    hop = max(1, int(round(rate * 0.010)))      # 10 ms frame step
    win = max(hop, int(round(rate * 0.020)))    # 20 ms RMS window
    csum = np.concatenate(([0.0], np.cumsum(x * x)))
    starts = np.arange(0, n, hop)
    ends = np.minimum(n, starts + win)
    rms = np.sqrt(np.maximum(0.0, (csum[ends] - csum[starts]) / np.maximum(1, ends - starts))) + 1e-12

    active = rms[rms > peak * 1e-3]
    ref_rms = float(np.percentile(active, 95)) if active.size else peak * 0.1
    rel_db = 20.0 * np.log10(rms / max(ref_rms, 1e-9))

    span = max(1.0, open_db - close_db)
    t = np.clip((rel_db - close_db) / span, 0.0, 1.0)
    target = 0.5 * (1.0 - np.cos(np.pi * t))

    # 10 ms lookahead keeps vocal onsets and consonants crisp; smooth exponential release avoids choppy word endings.
    if len(target) > 1:
        target[:-1] = np.maximum(target[:-1], target[1:])
    alpha = math.exp(-10.0 / max(10.0, release_ms))
    env_frames = np.empty_like(target)
    cur = float(target[0])
    for idx in range(len(target)):
        val = float(target[idx])
        cur = val if val >= cur else (alpha * cur + (1.0 - alpha) * val)
        env_frames[idx] = cur

    centres = np.minimum(n - 1, starts + hop // 2).astype("float64")
    return np.interp(np.arange(n, dtype="float64"), centres, env_frames)


def prepare_for_rvc(vocals: Path, dest: Path, tail_gate: str = "standard") -> None:
    """High-pass sub-80 Hz bleed and softly gate quiet reverb tails before RVC sees the separated vocal."""
    import soundfile  # noqa: PLC0415
    from scipy.signal import lfilter  # noqa: PLC0415

    samples, rate = soundfile.read(str(vocals), dtype="float32")
    x = _mono(samples).astype("float64")
    levels = _tail_gate_levels(tail_gate)
    if levels is not None:
        x = lfilter(*_biquad("highpass", VOCAL_HP_HZ, rate, 0.7071), x)
        env = _vocal_gate_envelope(x, rate, open_db=levels[0], close_db=levels[1], release_ms=65.0)
        x = x * env
    soundfile.write(str(dest), x.astype("float32"), rate, subtype="FLOAT")


def gate_to_source(source_vocals: Path, sung: Path, tail_gate: str = "standard") -> None:
    """Attenuate residual RVC hum/groan wherever the separated source vocal has fallen to silence."""
    levels = _tail_gate_levels(tail_gate)
    if levels is None:
        return
    import numpy as np  # noqa: PLC0415
    import soundfile  # noqa: PLC0415
    from scipy.signal import lfilter  # noqa: PLC0415

    src, src_rate = soundfile.read(str(source_vocals), dtype="float32")
    out, out_rate = soundfile.read(str(sung), dtype="float32")
    if src.size == 0 or out.size == 0:
        return
    src_hp = lfilter(*_biquad("highpass", VOCAL_HP_HZ, src_rate, 0.7071), _mono(src).astype("float64"))
    env = _vocal_gate_envelope(src_hp, src_rate, open_db=levels[0], close_db=levels[1], release_ms=75.0)
    if len(env) != len(out):
        env = np.interp(np.linspace(0.0, max(0, len(env) - 1), len(out)), np.arange(len(env)), env)
    gated = (out.astype("float64") * (env[:, None] if out.ndim > 1 else env)).astype("float32")
    soundfile.write(str(sung), gated, out_rate, subtype="FLOAT")


def _biquad(kind: str, f0: float, rate: int, q: float, gain_db: float = 0.0):
    """RBJ cookbook coefficients (b, a) for a high shelf or a high pass."""
    import numpy as np  # noqa: PLC0415

    amp = 10 ** (gain_db / 40)
    w0 = 2 * np.pi * f0 / rate
    alpha = np.sin(w0) / (2 * q)
    cos = np.cos(w0)
    if kind == "highshelf":
        sq = 2 * np.sqrt(amp) * alpha
        b = [amp * ((amp + 1) + (amp - 1) * cos + sq), -2 * amp * ((amp - 1) + (amp + 1) * cos),
             amp * ((amp + 1) + (amp - 1) * cos - sq)]
        a = [(amp + 1) - (amp - 1) * cos + sq, 2 * ((amp - 1) - (amp + 1) * cos), (amp + 1) - (amp - 1) * cos - sq]
    else:
        b = [(1 + cos) / 2, -(1 + cos), (1 + cos) / 2]
        a = [1 + alpha, -2 * cos, 1 - alpha]
    return np.array(b) / a[0], np.array(a) / a[0]


def _mono(samples):
    return samples.mean(axis=1) if samples.ndim > 1 else samples


def _loudness(samples, rate: int) -> float:
    """The vocal's loudness over its singing as the ear weighs it (BS.1770's K-weighting), not its plain RMS: a
    converted vocal with less presence sounds quieter at the same RMS."""
    from scipy.signal import lfilter  # noqa: PLC0415

    x = _mono(samples).astype("float64")
    x = lfilter(*_biquad("highshelf", 1681.97, rate, 0.7072, 4.0), x)
    x = lfilter(*_biquad("highpass", 38.135, rate, 0.5003), x)
    return _singing_rms(x, rate, _mono(samples))


def _singing_rms(samples, rate: int, gate=None) -> float:
    import numpy as np  # noqa: PLC0415

    mono = _mono(samples)
    mask = singing_frames(_mono(gate) if gate is not None else mono, rate)
    hop = max(1, int(rate * FRAME_SECONDS))
    count = min(len(mask), len(mono) // hop)
    frames = mono[: count * hop].reshape(count, hop)[mask[:count]] if mask[:count].any() else mono[None, :]
    return float(np.sqrt((frames.astype("float64") ** 2).mean()) + 1e-9)


def _presence(samples, rate: int) -> float:
    """How much of the vocal's energy lies at 2-8 kHz against 300 Hz-2 kHz, in dB: where its words and edge are."""
    import numpy as np  # noqa: PLC0415

    x = _mono(samples)[: rate * 90]
    spectrum = np.abs(np.fft.rfft(x)) ** 2
    freqs = np.fft.rfftfreq(len(x), 1 / rate)
    high = spectrum[(freqs >= 2000) & (freqs < 8000)].sum()
    body = spectrum[(freqs >= 300) & (freqs < 2000)].sum()
    return float(10 * np.log10((high + 1e-12) / (body + 1e-12)))


def settle(original: Path, sung: Path, voice: str = "", level_db: float = 0.0, room: float = ROOM_WET,
           brightness: bool = True) -> None:
    """Put the converted vocal where the rendered one sat: its presence, its loudness, and a little room."""
    import numpy as np  # noqa: PLC0415
    import soundfile  # noqa: PLC0415
    from scipy.signal import fftconvolve, lfilter  # noqa: PLC0415

    before, before_rate = soundfile.read(str(original), dtype="float32")
    after, rate = soundfile.read(str(sung), dtype="float32")
    dry = _mono(after).astype("float64")
    lift = float(np.clip(_presence(before, before_rate) - _presence(dry, rate), 0.0, MAX_PRESENCE_DB)) if brightness else 0.0
    if lift > 0.5:
        dry = lfilter(*_biquad("highshelf", 2500.0, rate, 0.7, lift), dry)
    gain_db = 20 * np.log10(_loudness(before, before_rate) / _loudness(dry, rate))
    gain_db = float(np.clip(gain_db, -MAX_LEVEL_DB, MAX_LEVEL_DB)) + float(level_db)
    dry = dry * 10 ** (gain_db / 20)
    rng = np.random.default_rng(7)
    length = int(rate * ROOM_SECONDS)
    tail = rng.standard_normal(length) * np.exp(-np.arange(length) / (rate * ROOM_SECONDS / 6))
    tail[: int(rate * 0.012)] = 0
    tail /= np.sqrt((tail ** 2).sum())
    mixed = dry + max(0.0, float(room)) * fftconvolve(dry, tail)[: len(dry)] if room else dry
    soundfile.write(str(sung), mixed.astype("float32"), rate, subtype="FLOAT")
    print(f"[{voice}] converted vocal: presence {lift:+.1f} dB" + ("" if brightness else " (brightness off)")
          + f", level {gain_db:+.1f} dB to the rendered vocal's, room {float(room):.2f}", flush=True)


FORMANT_FLOOR, FORMANT_CEILING = 75.0, 600.0    # the pitch range Praat looks for the voice in


def shift_formants(sung: Path, ratio: float) -> None:
    """The converted vocal with its formants moved by `ratio`, its pitch and timing kept."""
    if not ratio or abs(ratio - 1.0) < 0.005:
        return
    import parselmouth  # noqa: PLC0415
    import soundfile  # noqa: PLC0415
    from parselmouth.praat import call  # noqa: PLC0415

    samples, rate = soundfile.read(str(sung), dtype="float64")
    sound = parselmouth.Sound(_mono(samples), sampling_frequency=rate)
    moved = call(sound, "Change gender", FORMANT_FLOOR, FORMANT_CEILING, float(ratio), 0.0, 1.0, 1.0)
    out = moved.values[0][: len(samples)]
    soundfile.write(str(sung), out.astype("float32"), rate, subtype="FLOAT")


def blend(original: Path, sung: Path, wet: float) -> None:
    """The converted vocal mixed with the rendered vocal it was made from: `wet` of the one, the rest of the other."""
    if wet >= 0.995:
        return
    import numpy as np  # noqa: PLC0415
    import soundfile  # noqa: PLC0415
    from scipy.signal import resample_poly  # noqa: PLC0415

    dry, dry_rate = soundfile.read(str(original), dtype="float64")
    wet_part, rate = soundfile.read(str(sung), dtype="float64")
    dry = _mono(dry)
    if dry_rate != rate:
        g = math.gcd(int(rate), int(dry_rate))
        dry = resample_poly(dry, int(rate) // g, int(dry_rate) // g)
    dry = np.pad(dry, (0, max(0, len(wet_part) - len(dry))))[: len(wet_part)]
    mixed = max(0.0, float(wet)) * _mono(wet_part) + (1 - max(0.0, float(wet))) * dry
    soundfile.write(str(sung), mixed.astype("float32"), rate, subtype="FLOAT")


def detect_vocal_islands(
    prepared_wav: Path,
    threshold_db: float = -45.0,
    min_gap_s: float = 2.0,
    pad_s: float = 0.35,
):
    """Split a vocal into active singing islands so long silent instrumental breaks are not normalized with singing."""
    import numpy as np  # noqa: PLC0415
    import soundfile  # noqa: PLC0415

    data, sr = soundfile.read(str(prepared_wav), dtype="float64", always_2d=True)
    x = data.mean(axis=1)
    n = len(x)
    if n == 0:
        return x, sr, []

    win = max(1, int(round(sr * 0.020)))
    hop = max(1, int(round(sr * 0.010)))
    csum = np.concatenate(([0.0], np.cumsum(x * x)))
    starts = np.arange(0, n, hop)
    ends = np.minimum(n, starts + win)
    rms = np.sqrt(np.maximum(0.0, (csum[ends] - csum[starts]) / np.maximum(1, ends - starts))) + 1e-12

    active_rms = rms[rms > 1e-5]
    if not active_rms.size:
        return x, sr, []
    ref = float(np.percentile(active_rms, 95))
    mask = rms > ref * (10.0 ** (threshold_db / 20.0))

    runs: list[tuple[int, int]] = []
    in_run = False
    run_s = 0
    for idx, val in enumerate(mask):
        if val and not in_run:
            in_run = True
            run_s = idx
        elif not val and in_run:
            in_run = False
            runs.append((run_s, idx))
    if in_run:
        runs.append((run_s, len(mask)))

    min_gap_frames = int(round(min_gap_s * sr / hop))
    bridged: list[tuple[int, int]] = []
    for r_s, r_e in runs:
        if bridged and (r_s - bridged[-1][1]) < min_gap_frames:
            bridged[-1] = (bridged[-1][0], r_e)
        else:
            bridged.append((r_s, r_e))

    pad_samp = int(round(pad_s * sr))
    islands: list[tuple[int, int]] = []
    for r_s, r_e in bridged:
        s_samp = max(0, r_s * hop - pad_samp)
        e_samp = min(n, r_e * hop + win + pad_samp)
        if islands and s_samp <= islands[-1][1]:
            islands[-1] = (islands[-1][0], max(islands[-1][1], e_samp))
        else:
            islands.append((s_samp, e_samp))
    return x, sr, islands


# ---------------------------------------------------------------- auditions & Applio runtime
AUDITION_IDLE = 120
AUDITION: dict = {}          # "vc": Applio VoiceConverter, "voice": id, "embedder": str, "used": time
_CACHE: dict = {}            # input digest -> result, for pitch tracking in repeated auditions
_META_CACHE: dict = {}       # (path, mtime_ns, size) -> (vocoder, embedder_model)


def _digest(array) -> str:
    data = array.detach().float().cpu().numpy().tobytes() if hasattr(array, "detach") else array.tobytes()
    return hashlib.blake2b(data, digest_size=16).hexdigest() + str(len(data))


def _cached(kind: str, key: str, make):
    found = _CACHE.get((kind, key))
    if found is None:
        found = make()
        if len(_CACHE) > 8:
            _CACHE.pop(next(iter(_CACHE)))
        _CACHE[(kind, key)] = found
    return found


def _checkpoint_meta(model_path: Path) -> tuple[str, str]:
    """Read (vocoder, embedder_model) stored in an Applio .pth checkpoint; older RVC v2 checkpoints default cleanly."""
    try:
        st = model_path.stat()
        key = (str(model_path), st.st_mtime_ns, st.st_size)
    except OSError:
        return ("HiFi-GAN", "contentvec")
    cached = _META_CACHE.get(key)
    if cached is not None:
        return cached
    vocoder, embedder = "HiFi-GAN", "contentvec"
    try:
        import torch  # noqa: PLC0415

        cpt = torch.load(str(model_path), map_location="cpu", weights_only=True)
        if isinstance(cpt, dict):
            vocoder = str(cpt.get("vocoder") or "HiFi-GAN")
            raw_emb = str(cpt.get("embedder_model") or "contentvec").strip().lower()
            embedder = raw_emb if raw_emb in ("contentvec", "spin", "spin-v2") else "contentvec"
    except Exception:  # noqa: BLE001 - test dummies or older headers fall back cleanly
        pass
    _META_CACHE[key] = (vocoder, embedder)
    return vocoder, embedder


def _audition_setup() -> None:
    """Applio importable in this process with clean_f0 + voicing threshold wrapping RMVPE and FCPE pitch extractors."""
    if AUDITION.get("ready"):
        return
    for entry in (str(RVC), str(RVC / "rvc" / "train")):
        if entry not in sys.path:
            sys.path.insert(0, entry)
    os.chdir(RVC)
    import rvc.lib.predictors.f0 as f0_mod  # noqa: PLC0415

    if not getattr(f0_mod.RMVPE.get_f0, "_yeufonic_wrapped", False):
        orig_rmvpe = f0_mod.RMVPE.get_f0

        def _rmvpe_get_f0(self, x, filter_radius=0.03):
            use_thred = float(AUDITION.get("rmvpe_thred", RMVPE_THRED))
            use_floor = float(AUDITION.get("f0_floor", F0_FLOOR_HZ))
            key = f"rmvpe:{_digest(x)}:{use_thred:.3f}:{use_floor:.1f}"
            return _cached(
                "f0",
                key,
                lambda: clean_f0(orig_rmvpe(self, x, filter_radius=use_thred), floor_hz=use_floor),
            ).copy()

        _rmvpe_get_f0._yeufonic_wrapped = True
        f0_mod.RMVPE.get_f0 = _rmvpe_get_f0

    if not getattr(f0_mod.FCPE.get_f0, "_yeufonic_wrapped", False):
        orig_fcpe = f0_mod.FCPE.get_f0

        def _fcpe_get_f0(self, x, p_len=None, filter_radius=0.006):
            use_thred = float(AUDITION.get("rmvpe_thred", RMVPE_THRED))
            use_floor = float(AUDITION.get("f0_floor", F0_FLOOR_HZ))
            fcpe_thred = min(0.05, max(0.001, round(0.006 * (use_thred / 0.08), 5)))
            key = f"fcpe:{_digest(x)}:{fcpe_thred:.5f}:{use_floor:.1f}:{p_len}"
            return _cached(
                "f0",
                key,
                lambda: clean_f0(orig_fcpe(self, x, p_len=p_len, filter_radius=fcpe_thred), floor_hz=use_floor),
            ).copy()

        _fcpe_get_f0._yeufonic_wrapped = True
        f0_mod.FCPE.get_f0 = _fcpe_get_f0

    AUDITION["ready"] = True


def audition_free() -> None:
    """Let go of the auditioned voice and Applio models, and the card's memory with them."""
    vc = AUDITION.pop("vc", None)
    AUDITION.pop("voice", None)
    AUDITION.pop("embedder", None)
    _CACHE.clear()
    if vc is not None:
        try:
            vc.cleanup_model()
        except Exception:  # noqa: BLE001
            pass
        del vc
        import gc  # noqa: PLC0415

        gc.collect()
        try:
            import torch  # noqa: PLC0415

            torch.cuda.empty_cache()
        except Exception:  # noqa: BLE001 - nothing to free without a card
            pass
        print("audition: let go of the voice", flush=True)


def _audition_idle() -> None:
    while True:
        time.sleep(15)
        if AUDITION.get("vc") is not None and time.time() - AUDITION.get("used", 0) > AUDITION_IDLE and LOCK.acquire(False):
            try:
                audition_free()
            finally:
                LOCK.release()


def _voice_loaded(voice: str, download_ok: bool = False) -> bool:
    """`voice` loaded in Applio in this process; True when loaded fresh."""
    _audition_setup()
    folder = VOICES / voice
    model_path = folder / "model.pth"
    _, embedder = _checkpoint_meta(model_path)
    missing = missing_optional_models(embedder=embedder)
    if missing:
        if not download_ok:
            raise NeedsDownloadError(missing, action=f"use this {embedder} voice")
        download_optional_models(missing)

    if AUDITION.get("voice") == voice and AUDITION.get("vc") is not None:
        vc = AUDITION["vc"]
        if not vc.hubert_model or vc.last_embedder_model != embedder:
            vc.load_hubert(embedder)
            vc.last_embedder_model = embedder
        AUDITION["embedder"] = embedder
        return False

    audition_free()
    from rvc.configs.config import Config  # noqa: PLC0415
    from rvc.infer.infer import VoiceConverter  # noqa: PLC0415

    argv, sys.argv = sys.argv, [sys.argv[0]]
    try:
        vc = VoiceConverter(Config())
    finally:
        sys.argv = argv
    vc.get_vc(str(model_path), 0)
    vc.load_hubert(embedder)
    vc.last_embedder_model = embedder
    AUDITION.update(vc=vc, voice=voice, embedder=embedder)
    return True


def _applio_convert_array(vc, audio_16k, index_path: str, pitch: int, f0_method: str, index_rate: float,
                          protect: float, dynamics: float):
    import numpy as np  # noqa: PLC0415

    audio = np.asarray(audio_16k, dtype="float32").flatten()
    audio_max = float(np.abs(audio).max()) / 0.95 if audio.size else 0.0
    if audio_max > 1.0:
        audio = audio / audio_max
    out = vc.vc.pipeline(
        model=vc.hubert_model,
        net_g=vc.net_g,
        sid=0,
        audio=audio,
        pitch=pitch,
        f0_method=f0_method,
        file_index=index_path,
        index_rate=index_rate,
        pitch_guidance=vc.use_f0,
        volume_envelope=dynamics,
        version=vc.version,
        protect=protect,
        f0_autotune=False,
        f0_autotune_strength=1.0,
        proposed_pitch=False,
        proposed_pitch_threshold=155.0,
    )
    return np.asarray(out, dtype="float32"), int(vc.tgt_sr)


def _convert_by_islands(vc, prepared_wav: Path, sung_wav: Path, index_path: Path | None, octave: int,
                        f0_method: str, likeness: float, protect: float, dynamics: float) -> None:
    """Convert `prepared_wav` in active singing islands so long silent breaks do not distort embedder normalization."""
    import librosa  # noqa: PLC0415
    import numpy as np  # noqa: PLC0415
    import soundfile  # noqa: PLC0415

    x, sr, islands = detect_vocal_islands(prepared_wav)
    tgt_sr = int(vc.tgt_sr)
    full_len = int(round(len(x) * tgt_sr / sr)) if sr > 0 else 0
    full = np.zeros(full_len, dtype="float32")

    rate = round(min(1.0, max(0.0, likeness)), 2)
    idx_str = str(index_path) if index_path is not None and index_path.is_file() and rate > 0 else ""
    pitch = 12 * int(octave)
    method = _normalize_f0_method(f0_method)
    prot = round(min(0.5, max(0.0, protect)), 2)
    dyn = round(min(1.0, max(0.0, dynamics)), 2)

    for s_samp, e_samp in islands:
        seg_in = x[s_samp:e_samp].astype("float32")
        if sr != 16000 and seg_in.size:
            seg_16k = librosa.resample(seg_in, orig_sr=sr, target_sr=16000, res_type="soxr_vhq")
        else:
            seg_16k = seg_in
        conv, out_sr = _applio_convert_array(vc, seg_16k, idx_str, pitch, method, rate, prot, dyn)
        dst_s = int(round(s_samp * out_sr / sr))
        expected_len = min(len(full) - dst_s, int(round((e_samp - s_samp) * out_sr / sr)))
        if expected_len <= 0:
            continue
        if len(conv) < expected_len:
            seg = np.pad(conv, (0, expected_len - len(conv)), mode="constant")
        else:
            seg = conv[:expected_len].copy()
        fade = min(int(round(0.015 * out_sr)), len(seg) // 2)
        if fade > 0:
            ramp = 0.5 * (1.0 - np.cos(np.linspace(0.0, np.pi, fade, dtype="float32")))
            seg[:fade] *= ramp
            seg[-fade:] *= ramp[::-1]
        full[dst_s : dst_s + expected_len] += seg

    soundfile.write(str(sung_wav), full, tgt_sr, subtype="FLOAT")


def audition(voice: str, loop: Path, output: Path, octave: int = 0, likeness: float = 0.75, protect: float = 0.33,
             dynamics: float = 0.25, room: float = ROOM_WET, brightness: bool = True, formant: float = 1.0,
             tail_gate: str = "standard", rmvpe_thred: float = RMVPE_THRED, f0_floor: float = F0_FLOOR_HZ,
             f0_method: str = "fcpe", download_ok: bool = False) -> float:
    """`loop` sung in `voice` with these settings, finished as a take's vocal is and written to `output` as WAV."""
    started = time.time()
    folder = VOICES / voice
    model, index = folder / "model.pth", folder / "model.index"
    if not model.exists():
        raise RuntimeError("this voice has no trained model")
    AUDITION["rmvpe_thred"] = max(0.01, min(0.5, float(rmvpe_thred)))
    AUDITION["f0_floor"] = max(40.0, min(300.0, float(f0_floor)))
    if _voice_loaded(voice, download_ok=download_ok):
        print(f"[{voice}] audition: voice loaded in {time.time() - started:.1f} s", flush=True)
    vc = AUDITION["vc"]
    work = Path(tempfile.mkdtemp(prefix="audition-", dir=str(VOICES)))
    try:
        sung = work / "sung.wav"
        _convert_by_islands(vc, loop, sung, index, octave, f0_method, likeness, protect, dynamics)
        converted = time.time()
        gate_to_source(loop, sung, tail_gate=tail_gate)
        shift_formants(sung, formant)
        shifted = time.time()
        settle(loop, sung, voice, 0.0, room, brightness)
        shutil.move(str(sung), output)
    finally:
        shutil.rmtree(work, ignore_errors=True)
    AUDITION["used"] = time.time()
    print(f"[{voice}] audition ({_normalize_f0_method(f0_method)}): converted in {converted - started:.2f} s, "
          f"formants {shifted - converted:.2f} s, finished {time.time() - shifted:.2f} s", flush=True)
    return time.time() - started


# ---------------------------------------------------------------- conversions, warm
WARM: dict = {}              # "separator": pymss's MSSeparator, its model on the CPU between takes


def _separator():
    found = WARM.get("separator")
    if found is None:
        os.chdir(RVC)
        from pymss.logger import get_separation_logger  # noqa: PLC0415
        from pymss.model_registry import create_separator  # noqa: PLC0415

        found = create_separator(SEPARATOR, model_dir=str(ASSETS / "pymss"), device=DEVICE, device_ids=[0],
                                 output_format="flac",
                                 audio_params={"wav_bit_depth": "FLOAT", "flac_bit_depth": "PCM_24", "mp3_bit_rate": "320k",
                                               "m4a_bit_rate": "512k", "m4a_aac_at_quality": 2},
                                 use_tta=False, store_dirs="results", save_as_folder=False,
                                 logger=get_separation_logger(), debug=False, progress_callback=None, inference_params={})
        found.model.to("cpu")
        found._restore_cudnn_benchmark()
        WARM["separator"] = found
    return found


def _warm_up() -> None:
    """Applio and separator imported as the service starts rather than waiting until the first take."""
    try:
        _audition_setup()
        from rvc.configs.config import Config  # noqa: F401,PLC0415
        from rvc.infer.infer import VoiceConverter  # noqa: F401,PLC0415
        from pymss.model_registry import create_separator  # noqa: F401,PLC0415
    except Exception as exc:  # noqa: BLE001 - the first take imports them instead
        print(f"warming up: {exc}", flush=True)


def separate_here(source: Path, out_dir: Path) -> tuple[Path, Path]:
    """separate(), in this process: the separator's model to the card, the recording split, the model back."""
    import torch  # noqa: PLC0415

    out_dir.mkdir(parents=True, exist_ok=True)
    found = _separator()
    found.store_dirs = {name: str(out_dir) for name in found.config.training.instruments}
    benchmark = torch.backends.cudnn.benchmark
    try:
        found.model.to(found.device)
        torch.backends.cudnn.benchmark = True            # as the separator runs itself
        found.process_folder(str(source))
    finally:
        torch.backends.cudnn.benchmark = benchmark       # not left on for Applio, whose shapes vary
        found.model.to("cpu")
        _drop_device_caches(found.model)
        found.del_cache()
    return _separated(source, out_dir)


def _drop_device_caches(model) -> None:
    """Empty per-device caches on the separator model so CUDA memory stays free between takes."""
    for module in model.modules():
        for name, value in list(vars(module).items()):
            if name.endswith("_cache") and isinstance(value, dict):
                value.clear()
            elif name.endswith("_cache") and value is not None and not callable(value):
                setattr(module, name, None)


def sing_here(voice: str, vocals: Path, sung: Path, octave: int, likeness: float, protect: float, dynamics: float,
              rmvpe_thred: float, f0_floor: float, f0_method: str = "fcpe", download_ok: bool = False) -> None:
    """Applio vocal conversion in this process with silence-island chunking."""
    folder = VOICES / voice
    index = folder / "model.index"
    _voice_loaded(voice, download_ok=download_ok)
    AUDITION["rmvpe_thred"] = round(max(0.01, min(0.5, float(rmvpe_thred))), 3)
    AUDITION["f0_floor"] = round(max(40.0, min(300.0, float(f0_floor))), 1)
    _convert_by_islands(AUDITION["vc"], vocals, sung, index, octave, f0_method, likeness, protect, dynamics)


def convert(voice: str, source: Path, output: Path, octave: int, level_db: float = 0.0, likeness: float = 0.75,
            backing_db: float = 0.0, parts: Path | None = None, room: float = ROOM_WET, brightness: bool = True,
            protect: float = 0.33, dynamics: float = 0.25, formant: float = 1.0, wet: float = 1.0,
            tail_gate: str = "standard", rmvpe_thred: float = RMVPE_THRED, f0_floor: float = F0_FLOOR_HZ,
            f0_method: str = "fcpe", download_ok: bool = False) -> None:
    """The take at `source` with its vocal sung in `voice`, written to `output`."""
    folder = VOICES / voice
    model, index = folder / "model.pth", folder / "model.index"
    if not model.exists():
        raise RuntimeError("this voice has no trained model")
    use_thred = max(0.01, min(0.5, float(rmvpe_thred)))
    use_floor = max(40.0, min(300.0, float(f0_floor)))
    use_f0 = _normalize_f0_method(f0_method)
    work = Path(tempfile.mkdtemp(prefix="convert-", dir=str(VOICES)))
    started = time.time()
    try:
        try:
            vocals, rest = separate_here(source, work / "sep") if WARM_CONVERT else separate(source, work / "sep")
        except Exception as exc:  # noqa: BLE001 - the script, as before
            print(f"[{voice}] separating here failed ({exc}); running the separator as a script", flush=True)
            shutil.rmtree(work / "sep", ignore_errors=True)
            vocals, rest = separate(source, work / "sep")
        separated = time.time()
        clean_vocals = work / "vocals_clean.wav"
        prepare_for_rvc(vocals, clean_vocals, tail_gate=tail_gate)
        sung = work / "sung.wav"
        try:
            if not WARM_CONVERT:
                raise RuntimeError("off")
            sing_here(voice, clean_vocals, sung, octave, likeness, protect, dynamics, use_thred, use_floor,
                      use_f0, download_ok)
        except NeedsDownloadError:
            raise
        except Exception as exc:  # noqa: BLE001 - subprocess fallback
            if WARM_CONVERT:
                print(f"[{voice}] singing here failed ({exc}); running Applio in a subprocess", flush=True)
            sung.unlink(missing_ok=True)
            run([str(Path(__file__).resolve()), "--rvc-infer",
                 "--rmvpe-thred", f"{use_thred:.3f}", "--f0-floor", f"{use_floor:.1f}",
                 "--model", str(model), "--input", str(clean_vocals),
                 "--output", str(sung), "--f0-method", use_f0, "--pitch", str(int(octave)),
                 *(["--index", str(index)] if index.exists() else []),
                 "--index-rate", f"{min(1.0, max(0.0, likeness)):.2f}", "--protect", f"{min(0.5, max(0.0, protect)):.2f}",
                 "--rms-mix-rate", f"{min(1.0, max(0.0, dynamics)):.2f}"])
        finally:
            audition_free()      # the voice off the card: the app's next job is the engine's
        if not sung.exists():
            raise RuntimeError("the conversion wrote nothing")
        print(f"[{voice}] separated in {separated - started:.1f} s, sung ({use_f0}) in {time.time() - separated:.1f} s", flush=True)
        gate_to_source(vocals, sung, tail_gate=tail_gate)
        print(f"[{voice}] cleanup: f0={use_f0}, gate={tail_gate}, voicing={use_thred:.2f}, f0_floor={use_floor:.0f} Hz", flush=True)
        shift_formants(sung, formant)
        settle(vocals, sung, voice, level_db, room, brightness)
        blend(vocals, sung, wet)
        mixed = work / "mixed.wav"
        halves = [work / "vocal.wav", work / "backing.wav"]
        import soundfile  # noqa: PLC0415

        # Preserve unity gain for mono vocals (ffmpeg's default stereo upmix drops mono by -3.01 dB) and keep stereo stems intact.
        sung_channels = soundfile.info(str(sung)).channels
        vocal_layout = "pan=stereo|c0=c0|c1=c0,aformat=sample_fmts=flt" if sung_channels == 1 else "aformat=sample_fmts=flt:channel_layouts=stereo"
        split = parts is not None
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(rest), "-i", str(sung), "-filter_complex",
                        f"[1:a]aresample=44100,{vocal_layout}" + (",asplit=2[v][vk];" if split else "[v];")
                        + f"[0:a]aresample=44100,aformat=sample_fmts=flt,volume={float(backing_db):.1f}dB"
                        + (",asplit=2[i][ik];" if split else "[i];")
                        + "[i][v]amix=inputs=2:normalize=0[m]", "-map", "[m]", "-c:a", "pcm_f32le", str(mixed),
                        *(["-map", "[vk]", "-c:a", "pcm_f32le", str(halves[0]),
                           "-map", "[ik]", "-c:a", "pcm_f32le", str(halves[1])] if split else [])], check=True)

        samples, rate = soundfile.read(str(mixed), dtype="float32")
        peak = float(abs(samples).max()) if samples.size else 0.0
        scale = 0.98 / peak if peak > 0.98 else 1.0
        if peak > 0.98:     # the whole mix down, vocal and backing together, so the balance set holds
            samples *= scale
        final = work / f"final{output.suffix or '.flac'}"
        soundfile.write(str(final), samples, rate)
        print(f"[{voice}] mixed: vocal {level_db:+.0f} dB, backing {backing_db:+.0f} dB"
              + (f", whole mix {20 * math.log10(0.98 / peak):+.1f} dB to stay under full scale" if peak > 0.98 else ""),
              flush=True)
        if split:
            parts.mkdir(parents=True, exist_ok=True)
            for half, name in zip(halves, ("vocal.flac", "backing.flac")):
                part, part_rate = soundfile.read(str(half), dtype="float32")
                soundfile.write(str(parts / name), part * scale, part_rate, subtype="PCM_24")
            print(f"[{voice}] kept the vocal and the backing as mixed in {parts}", flush=True)
        shutil.move(str(final), output)
    finally:
        shutil.rmtree(work, ignore_errors=True)


def _train_job(job_id: str, body: dict) -> None:
    job = JOBS[job_id]
    with LOCK:
        audition_free()
        if job.get("stop"):
            job["state"] = "stopped"
            return
        job["state"] = "running"
        try:
            train(job, body["id"], list(body.get("sources") or []), bool(body.get("separate", True)),
                  int(body.get("epochs") or 100), float(body.get("minutes") or 0),
                  trainer=str(body.get("trainer") or "hifigan"),
                  download_ok=bool(body.get("download_ok", False)))
            job.update(state="done", progress=1.0, stage=None)
            print(f"[{body['id']}] trained", flush=True)
        except Stopped:
            job.update(state="stopped", stage=None)
            shutil.rmtree(VOICES / body["id"] / "work", ignore_errors=True)
            shutil.rmtree(LOGS / f"v-{body['id']}", ignore_errors=True)
        except Exception as err:  # noqa: BLE001 - every failure is reported to the app
            traceback.print_exc()
            job.update(state="failed", error=str(err)[-800:])
            work_log = VOICES / body["id"] / "work" / "train.log"
            if work_log.is_file():
                try:
                    shutil.copyfile(work_log, VOICES / body["id"] / "last_train.log")
                except OSError:
                    pass
            shutil.rmtree(VOICES / body["id"] / "work", ignore_errors=True)
            shutil.rmtree(LOGS / f"v-{body['id']}", ignore_errors=True)


class Handler(BaseHTTPRequestHandler):
    def _send(self, code: int, data: dict) -> None:
        body = json.dumps(data).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, fmt, *args):  # noqa: D102 - quiet: the app logs what matters
        pass

    def do_GET(self):  # noqa: N802
        if self.path == "/health":
            models = needed()
            missing = missing_optional_models("refinegan")
            groups, miss_mb, _ = _optional_groups(missing)
            return self._send(200, {
                "ok": all(models.values()),
                "engine": "applio",
                "models": models,
                "refinegan_ready": not missing,
                "refinegan_missing": groups,
                "refinegan_missing_mb": miss_mb,
                "batch": BATCH,
            })
        if self.path.startswith("/jobs/"):
            job = JOBS.get(self.path.split("/", 2)[2])
            return self._send(200, job) if job else self._send(404, {"error": "no such job"})
        self._send(404, {"error": "not found"})

    def do_POST(self):  # noqa: N802
        try:
            body = json.loads(self.rfile.read(int(self.headers.get("Content-Length") or 0)) or b"{}")
        except ValueError:
            return self._send(400, {"error": "not JSON"})
        if self.path == "/train":
            trainer = _normalize_trainer(body.get("trainer"))
            download_ok = bool(body.get("download_ok", False))
            missing = missing_optional_models(trainer=trainer)
            if missing and not download_ok:
                return self._send(409, NeedsDownloadError(missing, action="train with RefineGAN + Spin-v2").payload)
            job_id = f"train-{body.get('id')}-{int(time.time())}"
            JOBS[job_id] = {"state": "queued", "progress": 0.0, "stage": None, "error": None}
            threading.Thread(target=_train_job, args=(job_id, body), daemon=True).start()
            return self._send(200, {"job": job_id})
        if self.path.startswith("/jobs/") and self.path.endswith("/stop"):
            job = JOBS.get(self.path.split("/")[2])
            if not job:
                return self._send(404, {"error": "no such job"})
            job["stop"] = True
            if job.get("state") == "queued":
                job["state"] = "stopped"
            proc = RUNNING.get("proc") if RUNNING.get("job") is job else None
            if proc is not None:
                _terminate_proc(proc, force=False)
            return self._send(200, {"stopping": True})
        if self.path == "/audition/free":
            with LOCK:
                audition_free()
            return self._send(200, {"ok": True})
        if self.path == "/audition":
            if not LOCK.acquire(timeout=1.0):        # training or a take's conversion has the card
                return self._send(409, {"error": "the voice service is busy"})
            try:
                seconds = audition(body["id"], Path(body["loop"]), Path(body["output"]), int(body.get("octave") or 0),
                                   float(body.get("likeness", 0.75)), float(body.get("protect", 0.33)),
                                   float(body.get("dynamics", 0.25)),
                                   float(body["room"]) if body.get("room") is not None else ROOM_WET,
                                   bool(int(body.get("brightness", 1))), float(body.get("formant", 1.0)),
                                   str(body.get("tail_gate") or "standard"),
                                   float(body.get("rmvpe_thred", RMVPE_THRED)),
                                   float(body.get("f0_floor", F0_FLOOR_HZ)),
                                   _normalize_f0_method(body.get("f0_method")),
                                   bool(body.get("download_ok", False)))
            except NeedsDownloadError as err:
                return self._send(409, err.payload)
            except Exception as err:  # noqa: BLE001
                traceback.print_exc()
                return self._send(500, {"error": str(err)[-800:]})
            finally:
                LOCK.release()
            return self._send(200, {"ok": True, "seconds": round(seconds, 3)})
        if self.path == "/convert":
            with LOCK:
                audition_free()
                try:
                    convert(body["id"], Path(body["input"]), Path(body["output"]), int(body.get("octave") or 0),
                            float(body.get("level_db") or 0), float(body.get("likeness", 0.75)),
                            float(body.get("backing_db") or 0), Path(body["parts"]) if body.get("parts") else None,
                            float(body["room"]) if body.get("room") is not None else ROOM_WET,
                            bool(int(body.get("brightness", 1))),
                            float(body.get("protect", 0.33)), float(body.get("dynamics", 0.25)),
                            float(body.get("formant", 1.0)), float(body.get("wet", 1.0)),
                            str(body.get("tail_gate") or "standard"),
                            float(body.get("rmvpe_thred", RMVPE_THRED)),
                            float(body.get("f0_floor", F0_FLOOR_HZ)),
                            _normalize_f0_method(body.get("f0_method")),
                            bool(body.get("download_ok", False)))
                except NeedsDownloadError as err:
                    return self._send(409, err.payload)
                except Exception as err:  # noqa: BLE001
                    traceback.print_exc()
                    return self._send(500, {"error": str(err)[-800:]})
            return self._send(200, {"ok": True})
        self._send(404, {"error": "not found"})


def _run_rvc_infer(argv: list[str]) -> int:
    """Run Applio island conversion in an isolated child process with clean_f0 + voicing threshold."""
    import argparse  # noqa: PLC0415

    parser = argparse.ArgumentParser()
    parser.add_argument("--model", required=True)
    parser.add_argument("--input", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--index", default="")
    parser.add_argument("--f0-method", default="fcpe")
    parser.add_argument("--pitch", type=int, default=0)
    parser.add_argument("--index-rate", type=float, default=0.75)
    parser.add_argument("--protect", type=float, default=0.33)
    parser.add_argument("--rms-mix-rate", type=float, default=0.25)
    parser.add_argument("--rmvpe-thred", type=float, default=RMVPE_THRED)
    parser.add_argument("--f0-floor", type=float, default=F0_FLOOR_HZ)
    args = parser.parse_args(argv)

    _audition_setup()
    AUDITION["rmvpe_thred"] = max(0.01, min(0.5, float(args.rmvpe_thred)))
    AUDITION["f0_floor"] = max(40.0, min(300.0, float(args.f0_floor)))
    model_path = Path(args.model)
    _, embedder = _checkpoint_meta(model_path)

    from rvc.configs.config import Config  # noqa: PLC0415
    from rvc.infer.infer import VoiceConverter  # noqa: PLC0415

    saved_argv, sys.argv = sys.argv, [sys.argv[0]]
    try:
        vc = VoiceConverter(Config())
    finally:
        sys.argv = saved_argv
    vc.get_vc(str(model_path), 0)
    vc.load_hubert(embedder)
    vc.last_embedder_model = embedder
    idx_path = Path(args.index) if args.index else None
    _convert_by_islands(vc, Path(args.input), Path(args.output), idx_path, args.pitch,
                        args.f0_method, args.index_rate, args.protect, args.rms_mix_rate)
    vc.cleanup_model()
    return 0


if __name__ == "__main__":
    if len(sys.argv) >= 2 and sys.argv[1] == "--rvc-infer":
        raise SystemExit(_run_rvc_infer(sys.argv[2:]))
    VOICES.mkdir(parents=True, exist_ok=True)
    _migrate_legacy_models()
    BATCH = batch_size()
    threading.Thread(target=_audition_idle, daemon=True).start()
    if WARM_CONVERT:
        threading.Thread(target=_warm_up, daemon=True).start()
    print(f"voice service on {HOST}:{PORT}; engine=applio; batch {BATCH}; models:", needed(), flush=True)
    ThreadingHTTPServer((HOST, PORT), Handler).serve_forever()

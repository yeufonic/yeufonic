"""The voice service: train a recorded voice, and sing a take's vocal in it.

A small HTTP server in front of RVC (MIT) and a BS-Roformer separator, run one job at a time.  The app owns the
GPU schedule: it frees the engine before it asks for anything here, so this never shares the card with a render.

    GET  /health                    {"ok": true, "models": {...}}
    POST /train    {"id", "sources": [paths], "separate": bool, "epochs": int}    -> {"job": id}
    GET  /jobs/<id>                 {"state": queued|running|done|failed, "progress": 0..1, "stage", "error"}
    POST /jobs/<id>/stop            ends a training run: the step under way is terminated, its files removed
    POST /convert  {"id", "input", "output", "octave": int}                        -> {"ok": true} when written
    POST /audition {"id", "loop", "output", "octave", "likeness", ...}             -> {"ok": true, "seconds"}
    POST /audition/free             lets go of the voice an audition holds on the card

Paths are the app's own (/data/...): this container mounts the same data folder.  A voice's files go to
/data/voices/<id>/: model.pth and model.index, vocals/ (each song separated) and excerpts/ (what was trained on), and a
work folder that is removed once training succeeds.
"""
from __future__ import annotations

import glob
import json
import math
import os
import random
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import traceback
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

# Where RVC is: /opt/rvc in the container; the Windows install sets RVC_DIR to its own copy.  Its scripts read their
# models from assets/ and write to logs/ beside them, relative to where they run.
RVC = Path(os.environ.get("RVC_DIR", "/opt/rvc"))
ASSETS = RVC / "assets"                  # in the container, mounted from models/voice/assets
LOGS = RVC / "logs"                      # in the container, mounted from models/voice/logs (holds RVC's "mute" samples)
VOICES = Path(os.environ.get("VOICES_DIR", "/data/voices"))
SEPARATOR = "model_bs_roformer_ep_317_sdr_12.9755.ckpt"
SR, HZ = "48k", "48000"
PY = sys.executable                      # RVC's steps run in this service's own Python
HOST = os.environ.get("VOICE_HOST", "0.0.0.0")
PORT = int(os.environ.get("VOICE_PORT", "8190"))
# What RVC's scripts need wherever they run: their imports from the repository root, without this file's folder
# shadowing RVC's own "train" package, and no CUDA graphs (they failed in the container's first runs).
for key, value in (("PYTHONPATH", str(RVC)), ("PYTHONSAFEPATH", "1"), ("RVC_CUDA_GRAPH", "0"), ("PYTHONUNBUFFERED", "1"),
                   ("PYTHONUTF8", "1")):
    os.environ.setdefault(key, value)
# Where the GPU's steps run: an NVIDIA card (the container, Windows), or Apple's GPU, which the Mac launcher asks for with
# VOICE_DEVICE=mps.  There the separator runs on the GPU with Metal's missing operations on the CPU, the pitch and
# content steps run on the CPU (RVC's own path without CUDA, and its pitch tracker is quicker there than on Metal), and
# training and singing run on the GPU through voice/rvc-mps.patch, which the Mac setup applies to RVC.
DEVICE = os.environ.get("VOICE_DEVICE", "").strip().lower() or "cuda"
if DEVICE == "mps":
    for key, value in (("RVC_TRAIN_DEVICE", "mps"), ("RVC_INFER_DEVICE", "mps"), ("PYTORCH_ENABLE_MPS_FALLBACK", "1")):
        os.environ.setdefault(key, value)
if sys.platform == "darwin":
    # faiss and torch each bring their own OpenMP on a Mac, and a conversion using both crashes outright unless it keeps
    # to one thread.
    os.environ.setdefault("OMP_NUM_THREADS", "1")

# Conversions run in this process (see sing_here); VOICE_WARM=0 runs them as scripts, as before.
WARM_CONVERT = os.environ.get("VOICE_WARM", "1").strip().lower() not in ("0", "no", "off", "false")
JOBS: dict[str, dict] = {}
LOCK = threading.Lock()                  # one GPU job at a time: a training run or a conversion
RUNNING: dict = {}                       # the step under way, so a stop can end it: {"job": id, "proc": Popen}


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


def remove_tree(path: Path) -> None:
    """A folder and what is in it.  On Windows a file a step has just closed can stay locked for a moment (a child
    process still exiting, a virus scanner reading it), so a refusal is tried again before it is left for the next run."""
    for attempt in range(6):
        shutil.rmtree(path, ignore_errors=True)
        if not path.exists():
            return
        time.sleep(1 + attempt)


def needed() -> dict:
    """The model files this service cannot work without, and whether each is there."""
    files = {
        "content encoder": ASSETS / "hubert_base" / "pytorch_model.bin",
        "pitch tracker": ASSETS / "rmvpe" / "rmvpe.pt",
        "base generator": ASSETS / "pretrained_v2" / f"f0G{SR}.pth",
        "base discriminator": ASSETS / "pretrained_v2" / f"f0D{SR}.pth",
        "separator": ASSETS / "pymss" / "vocal" / "vocal_extraction" / SEPARATOR,
        "silence samples": LOGS / "mute" / "0_gt_wavs" / f"mute{SR}.wav",
    }
    return {name: path.exists() for name, path in files.items()}


def run(args: list[str], job: dict | None = None, log: Path | None = None) -> None:
    """One RVC step.  Its output goes to the job's log, which training reads its epoch from."""
    if job is not None and job.get("stop"):
        raise Stopped()
    out = open(log, "a", encoding="utf-8") if log else subprocess.DEVNULL
    try:
        proc = subprocess.Popen([PY, *args], cwd=RVC, stdout=out, stderr=subprocess.STDOUT)
        RUNNING.update(job=job, proc=proc)
        proc.wait()
    finally:
        RUNNING.clear()
        if log:
            out.close()
    if job is not None and job.get("stop"):
        raise Stopped()
    if proc.returncode != 0:
        raise RuntimeError(f"{Path(args[0]).name} failed: {_reason(log)}")


def _reason(log: Path | None) -> str:
    """The last error line of a step's log, rather than a traceback's tail: what the app shows and logs."""
    if not log or not log.exists():
        return "no log"
    lines = [line.strip() for line in log.read_text(encoding="utf-8", errors="replace").splitlines()]
    errors = [line for line in lines if re.match(r"^[\w.]*(Error|Exception)\b", line) and "Warning" not in line]
    return (errors[-1] if errors else next((line for line in reversed(lines) if line), "no output"))[:300]


def separate(source: Path, out_dir: Path) -> tuple[Path, Path]:
    """A recording split into its vocal and the rest, with BS-Roformer."""
    out_dir.mkdir(parents=True, exist_ok=True)
    run(["-m", "tools.pymss.cli", "infer", "--model-dir", str(ASSETS / "pymss"), "-i", str(source), "-o", str(out_dir),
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


def train(job: dict, voice: str, sources: list, default_split: bool, epochs: int, minutes: float = 0.0) -> None:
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
    exp = f"v-{voice}"
    logs = LOGS / exp
    shutil.rmtree(logs, ignore_errors=True)
    logs.mkdir(parents=True)
    job.update(stage="analysing", progress=0.1)
    run(["train/preprocess.py", str(trainset), HZ, str(max(1, (os.cpu_count() or 4) // 2)), str(logs), "False", "3.7"],
        job=job, log=log)
    workers = str(max(1, (os.cpu_count() or 4) // 2))
    run(["train/dataset/extract_f0.py", *(["cuda", "1", "0", "0", str(logs), "True"] if DEVICE == "cuda" else
                                          ["cpu", str(logs), workers, "rmvpe"])], job=job, log=log)
    run(["train/dataset/extract_hubert_feature.py", "cuda:0" if DEVICE == "cuda" else "cpu", "1", "0", "0", str(logs),
         "v2", "True"], job=job, log=log)
    gt, fea, f0, f0n = (logs / d for d in ("0_gt_wavs", "3_feature768", "2a_f0", "2b-f0nsf"))
    stems = lambda d: {n.split(".")[0] for n in os.listdir(d)}  # noqa: E731
    names = stems(gt) & stems(fea) & stems(f0) & stems(f0n)
    if not names:
        raise RuntimeError("no singing was found in these recordings")
    lines = [f"{gt}/{n}.wav|{fea}/{n}.npy|{f0}/{n}.wav.npy|{f0n}/{n}.wav.npy|0" for n in sorted(names)]
    m = LOGS / "mute"
    lines += [f"{m}/0_gt_wavs/mute{SR}.wav|{m}/3_feature768/mute.npy|{m}/2a_f0/mute.wav.npy|{m}/2b-f0nsf/mute.wav.npy|0"] * 2
    random.shuffle(lines)
    (logs / "filelist.txt").write_text("\n".join(lines), encoding="utf-8")
    shutil.copy(RVC / "configs" / "v2" / f"{SR}.json", logs / "config.json")
    (ASSETS / "weights").mkdir(parents=True, exist_ok=True)
    job.update(stage="training", progress=0.15, clips=len(names))
    print(f"[{voice}] training on {len(names)} clips, {epochs} passes", flush=True)
    watcher = threading.Thread(target=_follow_epochs, args=(job, log, epochs), daemon=True)
    watcher.start()
    # The batch follows the card's memory (batch_size): the engine is freed first, so the card is the voice's.
    run(["train/train.py", "-e", exp, "-sr", SR, "-f0", "1", "-bs", str(BATCH), "-g", "0", "-te", str(epochs),
         "-se", str(epochs), "-pg", f"assets/pretrained_v2/f0G{SR}.pth", "-pd", f"assets/pretrained_v2/f0D{SR}.pth",
         "-l", "1", "-c", "0", "-sw", "0", "-v", "v2"], job=job, log=log)
    job["epochs_done"] = epochs
    small = ASSETS / "weights" / f"{exp}.pth"
    if not small.exists():   # RVC's final save can fail on its own; the last checkpoint holds the same weights
        # Paths as Python literals (repr): a Windows path's backslashes would be read as escapes.
        run(["-c", "from train.process_ckpt import extract_small_model as x; import sys; "
                   f"print(x({str(logs / 'G_2333333.pth')!r}, {exp!r}, {SR!r}, 1, 'Yeufonic voice', 'v2'))"], log=log)
    job.update(stage="indexing", progress=0.97)
    print(f"[{voice}] building the index", flush=True)
    run(["train/train_index.py", exp, "v2", str(ASSETS / "indices"), str(max(1, (os.cpu_count() or 4) // 2)), "single"],
        log=log)
    index = next(iter(sorted(logs.glob("added_*.index"))), None)
    if not small.exists() or index is None:
        raise RuntimeError("training finished without a model")
    shutil.move(str(small), folder / "model.pth")
    shutil.copy(index, folder / "model.index")
    for name, made in (("vocals", kept), ("excerpts", trainset)):   # what it learned from: whole, and as trained
        shutil.rmtree(folder / name, ignore_errors=True)
        if any(made.iterdir()):
            shutil.move(str(made), folder / name)
    remove_tree(logs)                                # the checkpoints are half a gigabyte; the model is all that is used
    for linked in (ASSETS / "indices").glob(f"*{exp}*"):
        linked.unlink(missing_ok=True)
    remove_tree(work)


def _follow_epochs(job: dict, log: Path, epochs: int) -> None:
    while job.get("state") == "running" and not job.get("epochs_done"):
        try:
            text = log.read_text(encoding="utf-8", errors="replace")
            found = [int(x) for x in __import__("re").findall(r"Epoch: ?(\d+)", text)]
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
    """Put the converted vocal where the rendered one sat: its presence, its loudness, and a little room.

    RVC returns a vocal with less presence than the one it was given, and dry, so it sounded low and apart from the
    backing even at the same level. Its 2 kHz-and-up is lifted towards the original's balance (up to 6 dB, never
    cut), its loudness over the singing matched to the original's as the ear weighs it, and a short decaying room
    mixed under it so it shares a space with the mix rather than lying on top of it.  The voice's Room sets how much
    of that room (none at 0), and Brightness off leaves its upper range as converted.
    """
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
    gain_db = float(np.clip(gain_db, -MAX_LEVEL_DB, MAX_LEVEL_DB)) + float(level_db)   # then the voice's own setting
    dry = dry * 10 ** (gain_db / 20)
    rng = np.random.default_rng(7)                       # the same room every time
    length = int(rate * ROOM_SECONDS)
    tail = rng.standard_normal(length) * np.exp(-np.arange(length) / (rate * ROOM_SECONDS / 6))
    tail[: int(rate * 0.012)] = 0                        # a short gap before the room answers
    tail /= np.sqrt((tail ** 2).sum())
    mixed = dry + max(0.0, float(room)) * fftconvolve(dry, tail)[: len(dry)] if room else dry
    # Kept in float, peaks and all: scaling the vocal alone to stop it clipping undid the level set above.  The
    # finished mix is brought under full scale as a whole instead (convert), which keeps the balance.
    soundfile.write(str(sung), mixed.astype("float32"), rate, subtype="FLOAT")
    print(f"[{voice}] converted vocal: presence {lift:+.1f} dB" + ("" if brightness else " (brightness off)")
          + f", level {gain_db:+.1f} dB to the rendered vocal's, room {float(room):.2f}", flush=True)


FORMANT_FLOOR, FORMANT_CEILING = 75.0, 600.0    # the pitch range Praat looks for the voice in


def shift_formants(sung: Path, ratio: float) -> None:
    """The converted vocal with its formants moved by `ratio`, its pitch and timing kept: below 1 a larger, deeper
    voice, above 1 a smaller, brighter one.  Praat's Change gender, through parselmouth (installed with RVC)."""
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
    """The converted vocal mixed with the rendered vocal it was made from: `wet` of the one, the rest of the other.
    The two are at the same level by now (settle matched them), so the blend keeps the vocal's level."""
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


# ---------------------------------------------------------------- auditions
# A voice heard on a short loop while its settings change.  RVC and its models are loaded here, in this process
# (as a take's conversion now loads them too, see sing_here), and an audition keeps them loaded, and keeps what does not depend on the settings: the
# loop's pitch (RMVPE) and its sound features (HuBERT) are worked out once and reused, so a change of octave,
# likeness or protect runs only the index blend and the synthesis.  It holds about a gigabyte of the card, so it
# is let go when the app starts other GPU work (/audition/free), when this service trains or converts, and after
# AUDITION_IDLE seconds unused.
AUDITION_IDLE = 120
AUDITION: dict = {}          # "vc": RVC's VC, "voice": its id, "used": time
_CACHE: dict = {}            # input digest -> result, for the two analyses (a few loops' worth)


def _digest(array) -> str:
    import hashlib  # noqa: PLC0415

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


def _patch_rvc_chunk_timing(pipeline_cls) -> None:
    """Eliminate RVC's 60-second chunk HuBERT frame-drop drift so converted vocals stay sample-locked to source vocals."""
    orig_vc = getattr(pipeline_cls, "vc", None)
    if orig_vc is None or getattr(orig_vc, "_yeufonic_timing_patched", False):
        return

    def _aligned_vc(self, model, net_g, sid, audio0, pitch, pitchf, *args, **kwargs):
        import numpy as np  # noqa: PLC0415

        pitch_frames = int(pitch.shape[1]) if pitch is not None else None
        audio1 = orig_vc(self, model, net_g, sid, audio0, pitch, pitchf, *args, **kwargs)
        x_pad = getattr(self, "x_pad", 0)
        t_pad_tgt = getattr(self, "t_pad_tgt", 0)
        sr = getattr(self, "sr", 0)
        window = getattr(self, "window", 160)
        if pitch_frames is not None and x_pad > 0 and t_pad_tgt > 0 and sr > 0:
            tgt_sr = t_pad_tgt // x_pad
            extra = window if (len(audio0) // window) > pitch_frames else 0
            expected = int(round((len(audio0) - extra) * tgt_sr / sr))
            diff = expected - len(audio1)
            if 0 < diff < t_pad_tgt:
                audio1 = np.pad(audio1, (0, diff), mode="constant")
        return audio1

    _aligned_vc._yeufonic_timing_patched = True
    pipeline_cls.vc = _aligned_vc


def _audition_setup() -> None:
    """RVC importable in this process, as its scripts find it, with the two analyses remembered by their input."""
    if AUDITION.get("ready"):
        return
    if str(RVC) not in sys.path:
        sys.path.insert(0, str(RVC))
    os.chdir(RVC)                      # RVC reads its assets by relative path; the service already runs here
    for key, value in (("weight_root", str(ASSETS / "weights")), ("index_root", str(LOGS)),
                       ("outside_index_root", str(ASSETS / "indices")), ("rmvpe_root", str(ASSETS / "rmvpe"))):
        os.environ.setdefault(key, value)
    import infer.rmvpe as rmvpe  # noqa: PLC0415
    import infer.vc.pipeline as pipeline  # noqa: PLC0415

    infer_f0 = rmvpe.RMVPE.infer_from_audio

    def _audition_f0(self, audio, thred=0.03):
        use_thred = float(AUDITION.get("rmvpe_thred", RMVPE_THRED))
        use_floor = float(AUDITION.get("f0_floor", F0_FLOOR_HZ))
        key = f"{_digest(audio)}:{use_thred:.3f}:{use_floor:.1f}"
        return _cached("f0", key, lambda: clean_f0(infer_f0(self, audio, thred=use_thred), floor_hz=use_floor)).copy()

    rmvpe.RMVPE.infer_from_audio = _audition_f0
    features = pipeline.extract_hubert_features
    pipeline.extract_hubert_features = lambda model, feats, version, padding_mask=None: _cached(
        "hubert", _digest(feats) + version, lambda: features(model, feats, version, padding_mask=padding_mask)).clone()
    _patch_rvc_chunk_timing(pipeline.Pipeline)
    AUDITION["ready"] = True


def audition_free() -> None:
    """Let go of the auditioned voice and RVC's models, and the card's memory with them."""
    vc = AUDITION.pop("vc", None)
    AUDITION.pop("voice", None)
    _CACHE.clear()
    if vc is not None:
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


def _voice_loaded(voice: str) -> bool:
    """`voice` loaded in RVC in this process, with the two analyses remembered (see _audition_setup); True when it had
    to be loaded now."""
    _audition_setup()
    if AUDITION.get("voice") == voice and AUDITION.get("vc") is not None:
        return False
    audition_free()
    from configs.config import Config  # noqa: PLC0415
    from infer.vc.modules import VC  # noqa: PLC0415

    argv, sys.argv = sys.argv, [sys.argv[0]]     # RVC's Config reads the command line
    try:
        vc = VC(Config())
    finally:
        sys.argv = argv
    folder = VOICES / voice
    os.environ["weight_root"] = str(folder)
    vc.get_vc("model.pth")
    AUDITION.update(vc=vc, voice=voice)
    return True


def audition(voice: str, loop: Path, output: Path, octave: int = 0, likeness: float = 0.75, protect: float = 0.33,
             dynamics: float = 0.25, room: float = ROOM_WET, brightness: bool = True, formant: float = 1.0,
             tail_gate: str = "standard", rmvpe_thred: float = RMVPE_THRED, f0_floor: float = F0_FLOOR_HZ) -> float:
    """`loop` sung in `voice` with these settings, finished as a take's vocal is (formants, presence, level, room)
    and written to `output` as WAV; the seconds it took.  The blend with the dry loop is left to the page, which
    plays both."""
    started = time.time()
    folder = VOICES / voice
    model, index = folder / "model.pth", folder / "model.index"
    if not model.exists():
        raise RuntimeError("this voice has no trained model")
    AUDITION["rmvpe_thred"] = max(0.01, min(0.5, float(rmvpe_thred)))
    AUDITION["f0_floor"] = max(40.0, min(300.0, float(f0_floor)))
    if _voice_loaded(voice):
        print(f"[{voice}] audition: voice loaded in {time.time() - started:.1f} s", flush=True)
    vc = AUDITION["vc"]
    status, result = vc.vc_single(0, str(loop), 12 * int(octave), "rmvpe", str(index) if index.exists() else "",
                                  min(1.0, max(0.0, likeness)), 0, min(1.0, max(0.0, dynamics)),
                                  min(0.5, max(0.0, protect)))
    if not result or result[1] is None:
        raise RuntimeError(f"the audition failed: {status[-300:]}")
    import soundfile  # noqa: PLC0415

    rate, samples = result
    converted = time.time()
    work = Path(tempfile.mkdtemp(prefix="audition-", dir=str(VOICES)))
    try:
        sung = work / "sung.wav"
        soundfile.write(str(sung), samples, rate)
        gate_to_source(loop, sung, tail_gate=tail_gate)
        shift_formants(sung, formant)
        shifted = time.time()
        settle(loop, sung, voice, 0.0, room, brightness)
        shutil.move(str(sung), output)
    finally:
        shutil.rmtree(work, ignore_errors=True)
    AUDITION["used"] = time.time()
    times = re.findall(r"(\d+\.\d+)s", status)
    print(f"[{voice}] audition: converted in {converted - started:.2f} s (" + "/".join(times) + "), formants "
          f"{shifted - converted:.2f} s, finished {time.time() - shifted:.2f} s", flush=True)
    return time.time() - started


# ---------------------------------------------------------------- conversions, warm
# A take's conversion separates its vocal and sings it in the voice.  Each of the two used to run as a script of its
# own, a new Python that imported PyTorch, started CUDA and loaded its model every time: about ten seconds of every
# take before any audio was worked on.  They run here now, in this process, which stays warm between takes: the
# separator's model waits on the CPU (so the card is the engine's between takes, as it was) and moves to the card for
# the separation; the voice is loaded as an audition loads it and let go afterwards, as before.  A failure here falls
# back to the scripts, which were the only way until now.
WARM: dict = {}              # "separator": pymss's MSSeparator, its model on the CPU between takes


def _separator():
    found = WARM.get("separator")
    if found is None:
        if str(RVC) not in sys.path:
            sys.path.insert(0, str(RVC))
        os.chdir(RVC)
        from tools.pymss.logger import get_separation_logger  # noqa: PLC0415
        from tools.pymss.model_registry import create_separator  # noqa: PLC0415

        # What `tools.pymss.cli infer ... --format flac --flac-bit-depth PCM_24` builds (separate()'s command line).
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
    """RVC's and the separator's code imported as the service starts, rather than in the first take's conversion: most
    of a quarter of a minute, once.  Nothing is loaded on the card; importing RVC's settings does start CUDA, which a
    conversion or an audition would do anyway."""
    try:
        _audition_setup()
        from configs.config import Config  # noqa: F401,PLC0415
        from infer.vc.modules import VC  # noqa: F401,PLC0415
        from tools.pymss.model_registry import create_separator  # noqa: F401,PLC0415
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
        torch.backends.cudnn.benchmark = benchmark       # not left on for RVC, whose shapes vary
        found.model.to("cpu")
        _drop_device_caches(found.model)
        found.del_cache()
    return _separated(source, out_dir)


def _drop_device_caches(model) -> None:
    """The separator's model keeps copies of its weights made for the card (packed per device and type, in dicts
    named *_cache) that moving it to the CPU does not move: emptied, so the card holds none of it between takes.
    They are made again, quickly, on the next separation."""
    for module in model.modules():
        for name, value in list(vars(module).items()):
            if name.endswith("_cache") and isinstance(value, dict):
                value.clear()
            elif name.endswith("_cache") and value is not None and not callable(value):
                setattr(module, name, None)


def sing_here(voice: str, vocals: Path, sung: Path, octave: int, likeness: float, protect: float, dynamics: float,
              rmvpe_thred: float, f0_floor: float) -> None:
    """RVC's command line (_run_rvc_infer), in this process: the same model, index, pitch tracker and settings,
    rounded as the command line passed them."""
    import soundfile  # noqa: PLC0415

    folder = VOICES / voice
    index = folder / "model.index"
    rate = round(min(1.0, max(0.0, likeness)), 2)
    _voice_loaded(voice)
    AUDITION["rmvpe_thred"] = round(max(0.01, min(0.5, float(rmvpe_thred))), 3)
    AUDITION["f0_floor"] = round(max(40.0, min(300.0, float(f0_floor))), 1)
    status, result = AUDITION["vc"].vc_single(0, str(vocals), 12 * int(octave), "rmvpe",
                                              str(index) if index.exists() and rate > 0 else "", rate, 0,
                                              round(min(1.0, max(0.0, dynamics)), 2),
                                              round(min(0.5, max(0.0, protect)), 2))
    if not result or result[0] is None or result[1] is None:
        raise RuntimeError(f"the conversion failed: {status[-300:]}")
    soundfile.write(str(sung), result[1], result[0])


def convert(voice: str, source: Path, output: Path, octave: int, level_db: float = 0.0, likeness: float = 0.75,
            backing_db: float = 0.0, parts: Path | None = None, room: float = ROOM_WET, brightness: bool = True,
            protect: float = 0.33, dynamics: float = 0.25, formant: float = 1.0, wet: float = 1.0,
            tail_gate: str = "standard", rmvpe_thred: float = RMVPE_THRED, f0_floor: float = F0_FLOOR_HZ) -> None:
    """The take at `source` with its vocal sung in `voice`, written to `output`.  With `parts`, the two halves as they
    were mixed are kept there too: vocal.flac (the sung vocal at its level) and backing.flac (the rest at its level),
    both brought down with the mix where it would clip, so together they are the finished take."""
    folder = VOICES / voice
    model, index = folder / "model.pth", folder / "model.index"
    if not model.exists():
        raise RuntimeError("this voice has no trained model")
    use_thred = max(0.01, min(0.5, float(rmvpe_thred)))
    use_floor = max(40.0, min(300.0, float(f0_floor)))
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
            sing_here(voice, clean_vocals, sung, octave, likeness, protect, dynamics, use_thred, use_floor)
        except Exception as exc:  # noqa: BLE001 - the script, as before
            if WARM_CONVERT:
                print(f"[{voice}] singing here failed ({exc}); running RVC as a script", flush=True)
            sung.unlink(missing_ok=True)
            run([str(Path(__file__).resolve()), "--rvc-infer",
                 "--rmvpe-thred", f"{use_thred:.3f}", "--f0-floor", f"{use_floor:.1f}",
                 "--model", str(model), "--input", str(clean_vocals),
                 "--output", str(sung), "--format", "wav", "--f0-method", "rmvpe", "--pitch", str(12 * int(octave)),
                 *(["--index", str(index)] if index.exists() else []),
                 "--index-rate", f"{min(1.0, max(0.0, likeness)):.2f}", "--protect", f"{min(0.5, max(0.0, protect)):.2f}",
                 "--rms-mix-rate", f"{min(1.0, max(0.0, dynamics)):.2f}", "--overwrite"])
        finally:
            audition_free()      # the voice off the card: the app's next job is the engine's
        if not sung.exists():
            raise RuntimeError("the conversion wrote nothing")
        print(f"[{voice}] separated in {separated - started:.1f} s, sung in {time.time() - separated:.1f} s", flush=True)
        gate_to_source(vocals, sung, tail_gate=tail_gate)
        print(f"[{voice}] cleanup: gate={tail_gate}, rmvpe_thred={use_thred:.2f}, f0_floor={use_floor:.0f} Hz", flush=True)
        shift_formants(sung, formant)
        settle(vocals, sung, voice, level_db, room, brightness)
        blend(vocals, sung, wet)
        mixed = work / "mixed.wav"
        halves = [work / "vocal.wav", work / "backing.wav"]
        import soundfile  # noqa: PLC0415

        # Preserve unity gain for mono vocals (ffmpeg's default stereo upmix drops mono by -3.01 dB) and keep stereo stems intact.
        sung_channels = soundfile.info(str(sung)).channels
        vocal_layout = "pan=stereo|c0=c0|c1=c0,aformat=sample_fmts=flt" if sung_channels == 1 else "aformat=sample_fmts=flt:channel_layouts=stereo"
        # The same two streams the mix sums, written out as they go into it when the halves are to be kept.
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
                  int(body.get("epochs") or 100), float(body.get("minutes") or 0))
            job.update(state="done", progress=1.0, stage=None)
            print(f"[{body['id']}] trained", flush=True)
        except Stopped:
            job.update(state="stopped", stage=None)
            shutil.rmtree(VOICES / body["id"] / "work", ignore_errors=True)
            shutil.rmtree(LOGS / f"v-{body['id']}", ignore_errors=True)
        except Exception as err:  # noqa: BLE001 - every failure is reported to the app
            traceback.print_exc()
            job.update(state="failed", error=str(err)[-800:])
            # The reason is in the job; what a failed run left (half a gigabyte of checkpoints) is not kept.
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
            return self._send(200, {"ok": all(models.values()), "models": models, "batch": BATCH})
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
                proc.terminate()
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
                                   float(body.get("f0_floor", F0_FLOOR_HZ)))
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
                            float(body.get("f0_floor", F0_FLOOR_HZ)))
                except Exception as err:  # noqa: BLE001
                    traceback.print_exc()
                    return self._send(500, {"error": str(err)[-800:]})
            return self._send(200, {"ok": True})
        self._send(404, {"error": "not found"})


def _run_rvc_infer(argv: list[str]) -> int:
    """Run RVC's CLI in a fresh child process with cleaner RMVPE F0 thresholding and plunge removal."""
    use_thred = RMVPE_THRED
    use_floor = F0_FLOOR_HZ
    pass_args: list[str] = []
    idx = 0
    while idx < len(argv):
        if argv[idx] == "--rmvpe-thred" and idx + 1 < len(argv):
            use_thred = max(0.01, min(0.5, float(argv[idx + 1])))
            idx += 2
        elif argv[idx] == "--f0-floor" and idx + 1 < len(argv):
            use_floor = max(40.0, min(300.0, float(argv[idx + 1])))
            idx += 2
        else:
            pass_args.append(argv[idx])
            idx += 1

    if str(RVC) not in sys.path:
        sys.path.insert(0, str(RVC))
    os.chdir(RVC)
    import infer.cli as rvc_cli  # noqa: PLC0415
    import infer.rmvpe as rmvpe  # noqa: PLC0415
    import infer.vc.pipeline as pipeline  # noqa: PLC0415

    orig_infer = rmvpe.RMVPE.infer_from_audio

    def _clean_infer(self, audio, thred=0.03):
        return clean_f0(orig_infer(self, audio, thred=use_thred), floor_hz=use_floor)

    rmvpe.RMVPE.infer_from_audio = _clean_infer
    _patch_rvc_chunk_timing(pipeline.Pipeline)
    sys.argv = ["infer/cli.py", *pass_args]
    return int(rvc_cli.main() or 0)


if __name__ == "__main__":
    if len(sys.argv) >= 2 and sys.argv[1] == "--rvc-infer":
        raise SystemExit(_run_rvc_infer(sys.argv[2:]))
    VOICES.mkdir(parents=True, exist_ok=True)
    BATCH = batch_size()
    threading.Thread(target=_audition_idle, daemon=True).start()
    if WARM_CONVERT:
        threading.Thread(target=_warm_up, daemon=True).start()
    print(f"voice service on {HOST}:{PORT}; batch {BATCH}; models:", needed(), flush=True)
    ThreadingHTTPServer((HOST, PORT), Handler).serve_forever()

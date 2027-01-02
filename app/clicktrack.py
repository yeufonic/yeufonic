"""Beat-tracked click track generation using Beat This! (MIT).

Detects musical beats and bar downbeats from a take's audio using the Beat This!
transformer model (CPJKU, JKU Linz, MIT License; RoFormer attention adapted from
lucidrains/BS-RoFormer, MIT License), runs dynamic programming postprocessing
over the neural beat probabilities for smooth, double-click-free timing, caches
the beat map beside the audio as ``<audio>.beats.json``, and synthesises a
studio woodblock click track MP3 aligned from 0:00 to the take's exact duration.

No extra Python packages are required beyond torch, torchaudio, einops, numpy
and ffmpeg (all already part of every Yeufonic install).  The 78 MB MIT model
checkpoint is downloaded on first use into ``<DATA_DIR>/models/beat_this/``.
"""
from __future__ import annotations

import contextlib
import hashlib
import inspect
import json
import logging
import math
import os
import re
import subprocess
import threading
import urllib.request
from collections import OrderedDict
from pathlib import Path
from typing import Any, Callable

import numpy as np

from . import config

log = logging.getLogger("yue2.clicktrack")

MODEL_HF_REPO = "pshields/yeufonic-beat-this"
MODEL_UPSTREAM_URL = "https://cloud.cp.jku.at/public.php/dav/files/7ik4RrBKTS273gp/final0.ckpt"
MODEL_SHA256 = "8c328b45f59d8dd3dff219253ff6a8d6482be57d0133a29140e2febbf8eb8331"
MODEL_FILENAME = "final0.ckpt"
CACHE_VERSION = 1
ANALYSIS_SR = 22050
CLICK_SR = 48000
MODEL_FPS = 50.0

_DOWNLOAD_LOCK = threading.Lock()
_MODEL_LOCK = threading.Lock()
_MODEL_SINGLETON: Any = None
_SPECT_SINGLETON: Any = None
_COMPUTE_LOCKS_GUARD = threading.Lock()
_COMPUTE_LOCKS: dict[str, threading.Lock] = {}


class ClickTrackError(RuntimeError):
    """Raised when beat detection or click synthesis cannot complete."""


def model_path() -> Path:
    return config.DATA_DIR / "models" / "beat_this" / MODEL_FILENAME


def model_urls() -> list[str]:
    """Candidate URLs for final0.ckpt in priority order: HF mirror first (honouring HF_ENDPOINT),
    then CPJKU upstream as fallback.  BEAT_THIS_URL overrides with a single custom URL."""
    override = (os.environ.get("BEAT_THIS_URL") or "").strip()
    if override:
        return [override]
    hf = (os.environ.get("HF_ENDPOINT") or "https://huggingface.co").strip().rstrip("/")
    return [f"{hf}/{MODEL_HF_REPO}/resolve/main/{MODEL_FILENAME}", MODEL_UPSTREAM_URL]


def beats_cache_path(audio_path: Path) -> Path:
    return audio_path.with_suffix(".beats.json")


def copy_beats_cache(src_audio: Path, dst_audio: Path) -> bool:
    """Copy a cached beat map to another sample-aligned audio file (such as an instrument
    stem promoted to a karaoke take), updating the file stamp so the cache hits."""
    src_cache = beats_cache_path(Path(src_audio))
    dst_audio = Path(dst_audio)
    if not src_cache.is_file() or not dst_audio.is_file():
        return False
    try:
        saved = json.loads(src_cache.read_text(encoding="utf-8"))
        if saved.get("version") != CACHE_VERSION or not isinstance(saved.get("beats"), list):
            return False
        saved["stamp"] = _audio_stamp(dst_audio)
        dst_cache = beats_cache_path(dst_audio)
        tmp = dst_cache.with_suffix(".beats.tmp")
        tmp.write_text(json.dumps(saved), encoding="utf-8")
        tmp.replace(dst_cache)
        return True
    except (OSError, ValueError):
        return False


def _audio_stamp(audio_path: Path) -> list[int]:
    st = audio_path.stat()
    return [int(st.st_size), int(st.st_mtime_ns)]


def _path_lock(path: Path) -> threading.Lock:
    key = str(path.resolve())
    with _COMPUTE_LOCKS_GUARD:
        lock = _COMPUTE_LOCKS.get(key)
        if lock is None:
            lock = threading.Lock()
            _COMPUTE_LOCKS[key] = lock
        return lock


def _download_one(url: str, tmp: Path, expected_sha: str, progress: Callable[[float], None] | None,
                  what: str = "beat tracker checkpoint") -> None:
    h = hashlib.sha256()
    req = urllib.request.Request(url, headers={"User-Agent": "Yeufonic"})
    with urllib.request.urlopen(req, timeout=60) as resp, tmp.open("wb") as fh:
        total = int(resp.headers.get("Content-Length") or 0)
        got = 0
        while True:
            chunk = resp.read(256 * 1024)
            if not chunk:
                break
            fh.write(chunk)
            h.update(chunk)
            got += len(chunk)
            if progress and total > 0:
                progress(min(1.0, got / total))
    digest = h.hexdigest()
    if expected_sha and digest != expected_sha:
        raise ClickTrackError(f"{what} checksum mismatch ({digest[:12]})")


def ensure_model(progress: Callable[[float], None] | None = None) -> Path:
    """Return the local Beat This! checkpoint path, downloading and SHA-256 verifying it once on first use.

    Tries the Hugging Face mirror first and falls back to CPJKU upstream if the primary mirror is unreachable.
    """
    dest = model_path()
    if dest.is_file() and dest.stat().st_size > 1_000_000:
        return dest
    with _DOWNLOAD_LOCK:
        if dest.is_file() and dest.stat().st_size > 1_000_000:
            return dest
        dest.parent.mkdir(parents=True, exist_ok=True)
        tmp = dest.with_suffix(".ckpt.tmp")
        urls = model_urls()
        expected = "" if os.environ.get("BEAT_THIS_URL") else (os.environ.get("BEAT_THIS_SHA256") or MODEL_SHA256)
        exc: Exception | None = None
        for idx, url in enumerate(urls):
            log.info("Downloading Beat This! beat tracker checkpoint (~78 MB) from %s", url)
            try:
                _download_one(url, tmp, expected, progress)
                tmp.replace(dest)
                log.info("Beat This! checkpoint ready at %s", dest)
                return dest
            except Exception as err:
                tmp.unlink(missing_ok=True)
                exc = err
                if idx + 1 < len(urls):
                    log.warning("Beat This! download from %s failed (%s); trying fallback mirror", url, err)
        if isinstance(exc, ClickTrackError):
            raise exc
        raise ClickTrackError(f"could not download the beat tracker model: {exc}") from exc


# ---------------------------------------------------------------------------
# Beat This! PyTorch architecture (MIT License, CPJKU / JKU Linz & Phil Wang)
# ---------------------------------------------------------------------------

def _build_model_classes():
    """Define Beat This! nn.Module classes lazily so importing app.clicktrack stays fast without torch."""
    import torch
    import torch.nn.functional as F
    import torchaudio
    from einops import rearrange, repeat
    from einops.layers.torch import Rearrange
    from torch import nn

    class RotaryEmbedding(nn.Module):
        def __init__(self, dim: int, theta: float = 10000.0):
            super().__init__()
            freqs = 1.0 / (theta ** (torch.arange(0, dim, 2).float() / dim))
            self.register_buffer("freqs", freqs, persistent=True)

        def rotate_queries_or_keys(self, t: torch.Tensor) -> torch.Tensor:
            seq_len = t.shape[-2]
            seq = torch.arange(seq_len, device=t.device, dtype=self.freqs.dtype)
            freqs = torch.einsum("n,f->nf", seq, self.freqs)
            freqs = repeat(freqs, "n f -> n (f r)", r=2)
            rot_dim = freqs.shape[-1]
            t_rot, t_pass = t[..., :rot_dim], t[..., rot_dim:]
            x = rearrange(t_rot, "... (d r) -> ... d r", r=2)
            x1, x2 = x.unbind(dim=-1)
            rot_half = rearrange(torch.stack((-x2, x1), dim=-1), "... d r -> ... (d r)")
            t_rot = (t_rot * freqs.cos()) + (rot_half * freqs.sin())
            return torch.cat((t_rot, t_pass), dim=-1) if t_pass.shape[-1] else t_rot

    class RMSNorm(nn.Module):
        def __init__(self, size: int, dim: int = -1):
            super().__init__()
            self.scale = size ** 0.5
            self.gamma = nn.Parameter(torch.ones((size,) + (1,) * (abs(dim) - 1)))
            self.dim = dim

        def forward(self, x):
            return F.normalize(x, dim=self.dim) * self.scale * self.gamma

    class FeedForward(nn.Module):
        def __init__(self, dim: int, mult: int = 4, dropout: float = 0.0, dim_out: int | None = None):
            super().__init__()
            dim_out = dim if dim_out is None else dim_out
            dim_inner = int(dim * mult)
            self.activation = nn.GELU()
            self.net = nn.Sequential(
                RMSNorm(dim),
                nn.Linear(dim, dim_inner),
                self.activation,
                nn.Dropout(dropout),
                nn.Linear(dim_inner, dim_out),
                nn.Dropout(dropout),
            )

        def forward(self, x):
            return self.net(x)

    class Attend(nn.Module):
        def __init__(self, dropout: float = 0.0, scale: float | None = None):
            super().__init__()
            self.dropout = dropout
            self.scale = scale

        def forward(self, q, k, v):
            if self.scale is not None:
                q = q * (self.scale / (q.shape[-1] ** -0.5))
            return F.scaled_dot_product_attention(q, k, v, dropout_p=self.dropout if self.training else 0.0)

    class Attention(nn.Module):
        def __init__(self, dim: int, heads: int = 8, dim_head: int = 64, dropout: float = 0.0,
                     rotary_embed: RotaryEmbedding | None = None, gating: bool = True):
            super().__init__()
            self.heads = heads
            self.scale = dim_head ** -0.5
            dim_inner = heads * dim_head
            self.rotary_embed = rotary_embed
            self.attend = Attend(dropout=dropout)
            self.norm = RMSNorm(dim)
            self.to_qkv = nn.Linear(dim, dim_inner * 3, bias=False)
            self.to_gates = nn.Linear(dim, heads) if gating else None
            self.to_out = nn.Sequential(nn.Linear(dim_inner, dim, bias=False), nn.Dropout(dropout))

        def forward(self, x):
            x = self.norm(x)
            q, k, v = rearrange(self.to_qkv(x), "b n (qkv h d) -> qkv b h n d", qkv=3, h=self.heads)
            if self.rotary_embed is not None:
                q = self.rotary_embed.rotate_queries_or_keys(q)
                k = self.rotary_embed.rotate_queries_or_keys(k)
            out = self.attend(q, k, v)
            if self.to_gates is not None:
                out = out * rearrange(self.to_gates(x), "b n h -> b h n 1").sigmoid()
            return self.to_out(rearrange(out, "b h n d -> b n (h d)"))

    class Transformer(nn.Module):
        def __init__(self, *, dim: int, depth: int, dim_head: int = 32, heads: int = 16,
                     attn_dropout: float = 0.1, ff_dropout: float = 0.1, ff_mult: int = 4,
                     norm_output: bool = True, rotary_embed: RotaryEmbedding | None = None, gating: bool = True):
            super().__init__()
            self.layers = nn.ModuleList([
                nn.ModuleList([
                    Attention(dim=dim, dim_head=dim_head, heads=heads, dropout=attn_dropout,
                              rotary_embed=rotary_embed, gating=gating),
                    FeedForward(dim=dim, mult=ff_mult, dropout=ff_dropout),
                ])
                for _ in range(depth)
            ])
            self.norm = RMSNorm(dim) if norm_output else nn.Identity()

        def forward(self, x):
            for attn, ff in self.layers:
                x = attn(x) + x
                x = ff(x) + x
            return self.norm(x)

    class PartialFTTransformer(nn.Module):
        def __init__(self, dim: int, dim_head: int, n_head: int, rotary_embed: RotaryEmbedding, dropout: float):
            super().__init__()
            self.attnF = Attention(dim, heads=n_head, dim_head=dim_head, dropout=dropout, rotary_embed=rotary_embed)
            self.ffF = FeedForward(dim, dropout=dropout)
            self.attnT = Attention(dim, heads=n_head, dim_head=dim_head, dropout=dropout, rotary_embed=rotary_embed)
            self.ffT = FeedForward(dim, dropout=dropout)

        def forward(self, x):
            b = len(x)
            x = rearrange(x, "b c f t -> (b t) f c")
            x = x + self.attnF(x)
            x = x + self.ffF(x)
            x = rearrange(x, "(b t) f c -> (b f) t c", b=b)
            x = x + self.attnT(x)
            x = x + self.ffT(x)
            return rearrange(x, "(b f) t c -> b c f t", b=b)

    class SumHead(nn.Module):
        def __init__(self, input_dim: int):
            super().__init__()
            self.beat_downbeat_lin = nn.Linear(input_dim, 2)

        def forward(self, x):
            beat, downbeat = rearrange(self.beat_downbeat_lin(x), "b t c -> c b t", c=2)
            ctx = (contextlib.nullcontext()
                   if hasattr(torch.amp, "is_autocast_available") and not torch.amp.is_autocast_available(beat.device.type)
                   else torch.autocast(beat.device.type, enabled=False))
            with ctx:
                beat = beat.float() + downbeat.float()
            return {"beat": beat, "downbeat": downbeat}

    class Head(nn.Module):
        def __init__(self, input_dim: int):
            super().__init__()
            self.beat_downbeat_lin = nn.Linear(input_dim, 2)

        def forward(self, x):
            beat, downbeat = rearrange(self.beat_downbeat_lin(x), "b t c -> c b t", c=2)
            return {"beat": beat, "downbeat": downbeat}

    class BeatThis(nn.Module):
        def __init__(self, spect_dim: int = 128, transformer_dim: int = 512, ff_mult: int = 4,
                     n_layers: int = 6, head_dim: int = 32, stem_dim: int = 32,
                     dropout: dict | None = None, sum_head: bool = True, partial_transformers: bool = True):
            super().__init__()
            dropout = dropout or {"frontend": 0.1, "transformer": 0.2}
            rotary_embed = RotaryEmbedding(head_dim)
            stem = nn.Sequential(OrderedDict(
                rearrange_tf=Rearrange("b t f -> b f t"),
                bn1d=nn.BatchNorm1d(spect_dim),
                add_channel=Rearrange("b f t -> b 1 f t"),
                conv2d=nn.Conv2d(1, stem_dim, kernel_size=(4, 3), stride=(4, 1), padding=(0, 1), bias=False),
                bn2d=nn.BatchNorm2d(stem_dim),
                activation=nn.GELU(),
            ))
            spect_dim //= 4
            blocks = []
            dim = stem_dim
            for _ in range(3):
                blocks.append(nn.Sequential(OrderedDict(
                    partial=(PartialFTTransformer(dim, head_dim, dim // head_dim, rotary_embed, dropout["frontend"])
                             if partial_transformers else nn.Identity()),
                    conv2d=nn.Conv2d(dim, dim * 2, kernel_size=(2, 3), stride=(2, 1), padding=(0, 1), bias=False),
                    norm=nn.BatchNorm2d(dim * 2),
                    activation=nn.GELU(),
                )))
                dim *= 2
                spect_dim //= 2
            self.frontend = nn.Sequential(OrderedDict(
                stem=stem,
                blocks=nn.Sequential(*blocks),
                concat=Rearrange("b c f t -> b t (c f)"),
                linear=nn.Linear(dim * spect_dim, transformer_dim),
            ))
            self.transformer_blocks = Transformer(
                dim=transformer_dim, depth=n_layers, heads=transformer_dim // head_dim,
                attn_dropout=dropout["transformer"], ff_dropout=dropout["transformer"],
                rotary_embed=rotary_embed, ff_mult=ff_mult, dim_head=head_dim, norm_output=True,
            )
            self.task_heads = SumHead(transformer_dim) if sum_head else Head(transformer_dim)

        def forward(self, x):
            return self.task_heads(self.transformer_blocks(self.frontend(x)))

    class LogMelSpect(nn.Module):
        def __init__(self):
            super().__init__()
            self.spect_class = torchaudio.transforms.MelSpectrogram(
                sample_rate=ANALYSIS_SR, n_fft=1024, hop_length=441,
                f_min=30, f_max=11000, n_mels=128, mel_scale="slaney",
                normalized="frame_length", power=1,
            )

        def forward(self, x):
            return torch.log1p(1000.0 * self.spect_class(x).T)

    return BeatThis, LogMelSpect


def _get_model(progress: Callable[[float], None] | None = None):
    global _MODEL_SINGLETON, _SPECT_SINGLETON
    if _MODEL_SINGLETON is not None:
        return _MODEL_SINGLETON, _SPECT_SINGLETON
    ckpt = ensure_model(progress=progress)
    with _MODEL_LOCK:
        if _MODEL_SINGLETON is not None:
            return _MODEL_SINGLETON, _SPECT_SINGLETON
        import torch
        torch.set_num_threads(min(4, os.cpu_count() or 4))
        BeatThis, LogMelSpect = _build_model_classes()
        data = torch.load(str(ckpt), map_location="cpu", weights_only=True)
        valid_params = set(inspect.signature(BeatThis).parameters)
        hparams = {k: v for k, v in (data.get("hyper_parameters") or {}).items() if k in valid_params}
        model = BeatThis(**hparams)
        state = {
            k.removeprefix("model.").replace("_orig_mod.", ""): v
            for k, v in data["state_dict"].items()
        }
        model.load_state_dict(state, strict=True)
        model.eval()
        _MODEL_SINGLETON = model
        _SPECT_SINGLETON = LogMelSpect()
        return _MODEL_SINGLETON, _SPECT_SINGLETON


def _predict_logits(y_mono: np.ndarray, progress: Callable[[float], None] | None = None) -> tuple[np.ndarray, np.ndarray]:
    """Run Beat This! chunked inference on mono 22050 Hz float32 audio, returning (beat_logit, downbeat_logit)."""
    import torch
    import torch.nn.functional as F

    model, spect = _get_model(progress=lambda f: progress(0.35 * f) if progress else None)
    chunk_size, border_size = 1500, 6
    with torch.inference_mode():
        mel = spect(torch.from_numpy(np.ascontiguousarray(y_mono, dtype=np.float32)))
        full_size = int(mel.shape[0])
        starts = np.arange(-border_size, full_size - border_size, chunk_size - 2 * border_size)
        if full_size > chunk_size - 2 * border_size and len(starts) > 0:
            starts[-1] = full_size - (chunk_size - border_size)
        pred_chunks = []
        n_chunks = max(1, len(starts))
        for idx, start in enumerate(starts):
            lo, hi = max(int(start), 0), min(int(start) + chunk_size, full_size)
            chunk = mel[lo:hi]
            left, right = max(0, -int(start)), max(0, min(border_size, int(start) + chunk_size - full_size))
            if left or right:
                chunk = F.pad(chunk, (0, 0, left, right), "constant", 0.0)
            out = model(chunk.unsqueeze(0))
            pred_chunks.append({
                "beat": out["beat"][0, border_size:-border_size],
                "downbeat": out["downbeat"][0, border_size:-border_size],
            })
            if progress:
                progress(0.35 + 0.55 * (idx + 1) / n_chunks)
        beat_full = torch.full((full_size,), -1000.0)
        db_full = torch.full((full_size,), -1000.0)
        for start, pchunk in zip(reversed(list(starts)), reversed(pred_chunks)):
            s = int(start) + border_size
            e = int(start) + chunk_size - border_size
            b_slice = pchunk["beat"]
            db_slice = pchunk["downbeat"]
            span = min(e, full_size) - s
            if span > 0:
                beat_full[s:s + span] = b_slice[:span]
                db_full[s:s + span] = db_slice[:span]
    return beat_full.float().numpy(), db_full.float().numpy()


# ---------------------------------------------------------------------------
# DP postprocessing & audio synthesis
# ---------------------------------------------------------------------------

def dp_postprocess(
    beat_logit: np.ndarray,
    downbeat_logit: np.ndarray,
    fps: float = MODEL_FPS,
    tightness: float = 60.0,
) -> tuple[np.ndarray, np.ndarray, float]:
    """Dynamic programming over neural beat probabilities: eliminates double-clicks and bridges quiet gaps
    while keeping natural rubato and odd bars, with sub-frame parabolic peak refinement."""
    prob = 1.0 / (1.0 + np.exp(-np.clip(beat_logit.astype(np.float64), -20.0, 20.0)))
    db_prob = 1.0 / (1.0 + np.exp(-np.clip(downbeat_logit.astype(np.float64), -20.0, 20.0)))
    n = len(prob)
    if n < 16 or not np.any(prob > 0.25):
        return np.array([], dtype=np.float64), np.array([], dtype=np.float64), 0.0

    # Estimate dominant beat period from Beat This!'s own confident beat peaks (avoids half/double-time
    # octave flips in raw autocorrelation), then refine sub-frame around that lag with autocorrelation.
    peak_frames: list[int] = []
    for f in range(n):
        if prob[f] <= 0.5:
            continue
        w_lo, w_hi = max(0, f - 3), min(n, f + 4)
        if prob[f] >= float(np.max(prob[w_lo:w_hi])):
            if not peak_frames or f - peak_frames[-1] > 3:
                peak_frames.append(f)

    x = prob - float(np.mean(prob))
    fft_n = 1 << int(math.ceil(math.log2(2 * n)))
    ac = np.fft.irfft(np.abs(np.fft.rfft(x, n=fft_n)) ** 2, n=fft_n)[:n]

    lo_lag = max(2, int(math.floor(fps * 60.0 / 210.0)))
    hi_lag = min(n - 2, int(math.ceil(fps * 60.0 / 50.0)))
    if len(peak_frames) >= 4:
        med_peak_lag = float(np.median(np.diff(peak_frames)))
        if lo_lag <= med_peak_lag <= hi_lag:
            lo_lag = max(lo_lag, int(math.floor(med_peak_lag * 0.85)))
            hi_lag = min(hi_lag, int(math.ceil(med_peak_lag * 1.15)))
    if hi_lag <= lo_lag:
        return np.array([], dtype=np.float64), np.array([], dtype=np.float64), 0.0
    lags = np.arange(lo_lag, hi_lag + 1)
    scores = ac[lags]
    best_i = int(np.argmax(scores))
    period = float(lags[best_i])
    if 0 < best_i < len(scores) - 1:
        y0, y1, y2 = float(scores[best_i - 1]), float(scores[best_i]), float(scores[best_i + 1])
        denom = y0 - 2.0 * y1 + y2
        if abs(denom) > 1e-12:
            period += float(np.clip(0.5 * (y0 - y2) / denom, -0.5, 0.5))

    d_min = max(2, int(round(0.68 * period)))
    d_max = min(n - 1, int(round(1.45 * period)))
    offsets = np.arange(d_min, d_max + 1, dtype=np.float32)
    penalties = (-tightness * (np.log(offsets / period) ** 2)).astype(np.float32)

    score = prob.astype(np.float32)
    cum = np.zeros(n, dtype=np.float32)
    back = np.full(n, -1, dtype=np.int32)
    for t in range(n):
        hi = t - d_min
        if hi < 0:
            cum[t] = score[t]
            continue
        lo = max(0, t - d_max)
        count = hi - lo + 1
        cand = cum[lo:hi + 1] + penalties[count - 1::-1]
        best_rel = int(np.argmax(cand))
        best_val = float(cand[best_rel])
        if best_val > 0.0:
            cum[t] = score[t] + best_val
            back[t] = lo + best_rel
        else:
            cum[t] = score[t]

    active = np.where(prob > 0.25)[0]
    last_active = int(active[-1])
    tail_lo = max(0, last_active - int(round(1.5 * period)))
    tail_hi = min(n, last_active + int(round(0.5 * period)) + 1)
    end_t = tail_lo + int(np.argmax(cum[tail_lo:tail_hi]))

    frames: list[int] = []
    t = end_t
    while t >= 0:
        frames.append(t)
        t = int(back[t])
    frames.reverse()
    first_active = int(active[0])
    frames = [f for f in frames if f >= max(0, first_active - int(round(0.5 * period)))]
    frames_arr = np.array(frames, dtype=np.int32)

    # Sub-frame parabolic refinement on beat_logit within +-1 frame
    times = frames_arr.astype(np.float64)
    for idx, f in enumerate(frames_arr):
        if 0 < f < n - 1:
            y0, y1, y2 = float(beat_logit[f - 1]), float(beat_logit[f]), float(beat_logit[f + 1])
            if y1 >= y0 and y1 >= y2:
                denom = y0 - 2.0 * y1 + y2
                if abs(denom) > 1e-9:
                    times[idx] = f + float(np.clip(0.5 * (y0 - y2) / denom, -0.5, 0.5))
    beats = times / fps

    downbeats: list[float] = []
    last_db_i = -10
    for i, f in enumerate(frames_arr):
        p_db = float(np.max(db_prob[max(0, f - 2):min(n, f + 3)]))
        if p_db >= 0.45 and i - last_db_i >= 2:
            downbeats.append(float(beats[i]))
            last_db_i = i

    bpm = round(fps * 60.0 / period, 2) if period > 0 else 0.0
    return beats, np.array(downbeats, dtype=np.float64), bpm


def _decode_mono(audio_path: Path, sr: int = ANALYSIS_SR) -> np.ndarray:
    cmd = ["ffmpeg", "-v", "error", "-i", str(audio_path), "-f", "f32le", "-ac", "1", "-ar", str(sr), "-"]
    proc = subprocess.run(cmd, capture_output=True, timeout=120)
    if proc.returncode != 0:
        raise ClickTrackError("could not decode take audio: " + proc.stderr.decode("utf-8", "replace")[-200:])
    return np.frombuffer(proc.stdout, dtype=np.float32).copy()


def _probe_duration(audio_path: Path) -> float:
    cmd = [
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", str(audio_path),
    ]
    proc = subprocess.run(cmd, capture_output=True, timeout=30)
    if proc.returncode == 0:
        try:
            dur = float(proc.stdout.decode("utf-8", "replace").strip())
            if dur > 0:
                return dur
        except ValueError:
            pass
    return len(_decode_mono(audio_path, ANALYSIS_SR)) / float(ANALYSIS_SR)


def parse_abc_bpm(abc: str | None) -> float | None:
    """Extract the beat BPM from an ABC score's Q: header (e.g. ``Q:1/4=66`` -> 66.0)."""
    if not abc:
        return None
    found = re.search(r"^Q:\s*(?:(\d+)/(\d+)\s*=\s*)?(\d+(?:\.\d+)?)", abc, re.M)
    if not found:
        return None
    bpm = float(found.group(3))
    return bpm if 20.0 <= bpm <= 300.0 else None


def align_beats_to_hint(
    beats: list[float],
    downbeats: list[float],
    bpm: float,
    hint_bpm: float | None,
) -> tuple[list[float], list[float], float]:
    """Resolve 2x / 0.5x metrical octave ambiguity against a score's written BPM.

    Beat trackers listening to audio alone can lock onto double-time (e.g. 132 BPM on a
    2/4 score notated at 66 BPM) or half-time.  When the detected tempo sits within +/-12.5%
    of 2x or 0.5x of ``hint_bpm``, fold or subdivide the beat list while keeping every
    beat locked to the detected audio timing and preserving downbeat alignment.  Other
    ratios are left untouched so genuine tempo differences are never overridden.
    """
    if not hint_bpm or hint_bpm <= 0 or bpm <= 0 or len(beats) < 2:
        return list(beats), list(downbeats), float(bpm)
    ratio = bpm / float(hint_bpm)
    if 1.75 <= ratio <= 2.25:
        db_ms = {round(float(d) * 1000) for d in downbeats}
        even_hits = sum(1 for i in range(0, len(beats), 2) if round(float(beats[i]) * 1000) in db_ms)
        odd_hits = sum(1 for i in range(1, len(beats), 2) if round(float(beats[i]) * 1000) in db_ms)
        phase = 1 if odd_hits > even_hits else 0
        kept = [round(float(b), 4) for b in beats[phase::2]]
        kept_ms = {round(b * 1000) for b in kept}
        kept_db = [round(float(d), 4) for d in downbeats if round(float(d) * 1000) in kept_ms]
        return kept, kept_db, round(float(bpm) / 2.0, 2)
    if 0.44 <= ratio <= 0.57:
        doubled: list[float] = []
        for i, b in enumerate(beats):
            doubled.append(round(float(b), 4))
            if i + 1 < len(beats):
                doubled.append(round(0.5 * (float(b) + float(beats[i + 1])), 4))
        return doubled, [round(float(d), 4) for d in downbeats], round(float(bpm) * 2.0, 2)
    return list(beats), list(downbeats), float(bpm)


def _with_hint(result: dict[str, Any], hint_bpm: float | None) -> dict[str, Any]:
    beats, downbeats, bpm = align_beats_to_hint(result["beats"], result["downbeats"], result["bpm"], hint_bpm)
    return {
        "bpm": bpm,
        "beats": beats,
        "downbeats": downbeats,
        "duration": result["duration"],
    }


def detect_beats(
    audio_path: Path,
    progress: Callable[[float], None] | None = None,
    hint_bpm: float | None = None,
) -> dict[str, Any]:
    """Return cached or freshly detected {"bpm", "beats", "downbeats", "duration"} for `audio_path`."""
    audio_path = Path(audio_path)
    if not audio_path.is_file():
        raise ClickTrackError("no audio for this take")
    cache = beats_cache_path(audio_path)
    stamp = _audio_stamp(audio_path)
    try:
        saved = json.loads(cache.read_text(encoding="utf-8"))
        if saved.get("version") == CACHE_VERSION and saved.get("stamp") == stamp and isinstance(saved.get("beats"), list):
            if progress:
                progress(1.0)
            return _with_hint({
                "bpm": float(saved.get("bpm") or 0.0),
                "beats": saved["beats"],
                "downbeats": saved.get("downbeats") or [],
                "duration": float(saved.get("duration") or 0.0),
            }, hint_bpm)
    except (OSError, ValueError):
        pass

    with _path_lock(audio_path):
        try:
            saved = json.loads(cache.read_text(encoding="utf-8"))
            if saved.get("version") == CACHE_VERSION and saved.get("stamp") == stamp and isinstance(saved.get("beats"), list):
                if progress:
                    progress(1.0)
                return _with_hint({
                    "bpm": float(saved.get("bpm") or 0.0),
                    "beats": saved["beats"],
                    "downbeats": saved.get("downbeats") or [],
                    "duration": float(saved.get("duration") or 0.0),
                }, hint_bpm)
        except (OSError, ValueError):
            pass

        y = _decode_mono(audio_path, ANALYSIS_SR)
        duration = round(len(y) / float(ANALYSIS_SR), 4)
        beat_logit, db_logit = _predict_logits(y, progress=progress)
        beats, downbeats, bpm = dp_postprocess(beat_logit, db_logit)
        result = {
            "bpm": float(bpm),
            "beats": [round(float(t), 4) for t in beats],
            "downbeats": [round(float(t), 4) for t in downbeats],
            "duration": duration,
        }
        payload = {"version": CACHE_VERSION, "stamp": stamp, **result}
        try:
            tmp = cache.with_suffix(".beats.tmp")
            tmp.write_text(json.dumps(payload), encoding="utf-8")
            tmp.replace(cache)
        except OSError as exc:
            log.warning("Could not cache beats for %s: %s", audio_path.name, exc)
        if progress:
            progress(1.0)
        return _with_hint(result, hint_bpm)


def make_woodblock(sr: int, freq1: float, freq2: float, tau_ms: float, amp: float) -> np.ndarray:
    """Crisp studio woodblock click sample (matches the live Web Audio preview sound)."""
    n = int(round(0.045 * sr))
    t = np.arange(n, dtype=np.float32) / sr
    env = np.exp(-t / (tau_ms / 1000.0))
    att = max(1, int(round(0.0012 * sr)))
    env[:att] *= np.linspace(0.0, 1.0, att, dtype=np.float32)
    tone = 0.72 * np.sin(2.0 * np.pi * freq1 * t) + 0.28 * np.sin(2.0 * np.pi * freq2 * t)
    knock = np.exp(-t / 0.0015) * np.sin(2.0 * np.pi * (freq2 * 1.4) * t)
    return ((tone * env + 0.25 * knock) * amp).astype(np.float32)


def expand_beats(beats: list[float] | np.ndarray, subdivide: int = 1) -> list[float]:
    """The beats with `subdivide - 1` evenly spaced clicks added between each pair of neighbours (2 doubles them).
    The last beat gets its extras at the spacing of the beat before it."""
    times = [float(b) for b in beats]
    if subdivide <= 1 or len(times) < 2:
        return times
    out: list[float] = []
    for i, b in enumerate(times):
        gap = (times[i + 1] - b) if i + 1 < len(times) else (b - times[i - 1])
        out.append(b)
        for k in range(1, subdivide):
            out.append(round(b + gap * k / subdivide, 4))
    return out


def synth_click(beats: list[float] | np.ndarray, downbeats: list[float] | np.ndarray,
                duration: float, sr: int = CLICK_SR, accents: bool = False, subdivide: int = 1) -> np.ndarray:
    """Synthesise a mono float32 click track of exact `duration` seconds aligned from 0:00.

    Every click sounds the same unless `accents` is on, which marks the detected downbeats with a higher click.
    The model finds downbeats without knowing the metre, so a plain click is the default.  `subdivide` adds clicks
    between the beats (2: one between each), in the plain click's sound."""
    n_samples = max(1, int(round(duration * sr)))
    out = np.zeros(n_samples, dtype=np.float32)
    hi = make_woodblock(sr, freq1=1600.0, freq2=2550.0, tau_ms=11.0, amp=0.80)
    lo = make_woodblock(sr, freq1=1050.0, freq2=1680.0, tau_ms=9.0, amp=0.48)
    plain = make_woodblock(sr, freq1=1320.0, freq2=2100.0, tau_ms=10.0, amp=0.62)
    db_set = {round(float(d), 3) for d in downbeats} if accents else set()
    on_beat = {round(float(b), 3) for b in beats}
    for t in expand_beats(beats, subdivide):
        pos = int(round(float(t) * sr))
        if pos < 0 or pos >= n_samples:
            continue
        key = round(float(t), 3)
        if not accents:
            tick = plain
        elif key in db_set:
            tick = hi
        else:
            tick = lo
        if key not in on_beat and accents:
            tick = lo * 0.7
        end = min(n_samples, pos + len(tick))
        out[pos:end] += tick[:end - pos]
    return np.clip(out, -0.99, 0.99)


def write_click_mp3(
    audio_path: Path,
    out_path: Path,
    title: str = "",
    progress: Callable[[float], None] | None = None,
    hint_bpm: float | None = None,
    accents: bool = False,
    subdivide: int = 1,
) -> dict[str, Any]:
    """Detect beats (using cache when fresh) and write a 192 kbps MP3 click track to `out_path`."""
    info = detect_beats(audio_path, progress=lambda f: progress(0.8 * f) if progress else None, hint_bpm=hint_bpm)
    if not info["beats"]:
        raise ClickTrackError("no steady beat was found in this take")
    duration = _probe_duration(audio_path)
    click = synth_click(info["beats"], info["downbeats"], duration, sr=CLICK_SR,
                        accents=accents, subdivide=subdivide)
    if progress:
        progress(0.88)
    cmd = [
        "ffmpeg", "-v", "error", "-y",
        "-f", "f32le", "-ar", str(CLICK_SR), "-ac", "1", "-i", "-",
        "-c:a", "libmp3lame", "-b:a", "192k",
    ]
    if title:
        cmd += ["-metadata", f"title={title} (Click)"]
    if info["bpm"]:
        cmd += ["-metadata", f"TBPM={round(info['bpm'] * max(1, subdivide))}"]
    cmd.append(str(out_path))
    raw = np.ascontiguousarray(click, dtype=np.float32).tobytes()
    proc = subprocess.run(cmd, input=raw, capture_output=True, timeout=120)
    if proc.returncode != 0:
        raise ClickTrackError("could not encode click track: " + proc.stderr.decode("utf-8", "replace")[-200:])
    if progress:
        progress(1.0)
    return info

"""Refine: cleaning a rendered take of the artefacts a neural decoder can leave in it.

A first spike, all signal processing (numpy, no model), on the take's own stereo audio.  The audio is split into mid
and side, turned into a spectrogram (STFT), given a gain for every moment and frequency by the fixes asked for, and
turned back.  What was taken out is the original less the refined audio, so it can be heard on its own.

The fixes, each with a strength from 0 to 1:

- squeaks: short, narrow, loud tones above 2-3 kHz (squeaks, squeals, chirps): a moment and frequency well above both
  its own average over a third of a second and its neighbours' over a few hundred hertz.
- tones: steady whistles, a narrow peak in the song's long-term spectrum that is there almost all the time.
- shimmer: the glassy, swirling top end: high frequencies that flicker up from moment to moment on their own, where a
  drum hit lifts them all together (and is left alone).
- haze: the hiss and wash under the music in the highs, near each frequency's own floor; stronger in the side, where
  a decoder's haze sits wide and the music less so.
- sibilance: s and sh sounds louder than the voice around them (mid only).
- harsh: an upper-mid band (2.5-6 kHz) pushed above where the song usually has it.

The whole song is read once, coarsely, for what each fix measures against (each frequency's floor and usual level,
the usual balance of the bands), then worked through in blocks, so memory stays bounded on a long take.
"""
from __future__ import annotations

import math
from pathlib import Path

import numpy as np

from . import vocalharmony

RATE = 48000
FFT = 2048
HOP = 512
BLOCK_SECONDS = 20.0
PAD_SECONDS = 1.0

MOST = 2.0          # a strength above 1 pushes a fix past where it is meant to work, to hear what it takes
FIXES = ("squeaks", "tones", "shimmer", "haze", "sibilance", "harsh")

# Whole-song presets: how strongly each fix works.
PRESETS = {
    "light": {"squeaks": 0.4, "tones": 0.4, "shimmer": 0.3, "haze": 0.25, "sibilance": 0.2, "harsh": 0.2},
    "balanced": {"squeaks": 0.7, "tones": 0.6, "shimmer": 0.55, "haze": 0.5, "sibilance": 0.4, "harsh": 0.35},
    "firm": {"squeaks": 1.0, "tones": 0.9, "shimmer": 0.85, "haze": 0.8, "sibilance": 0.65, "harsh": 0.6},
    "extreme": {name: 1.75 for name in FIXES},
}


def clean_strengths(raw: dict | None) -> dict[str, float]:
    raw = raw or {}
    return {name: max(0.0, min(MOST, float(raw.get(name) or 0.0))) for name in FIXES}


# ------------------------------------------------------------------ STFT
_WINDOW = np.hanning(FFT + 1)[:FFT].astype(np.float32)


def _stft(x: np.ndarray, hop: int = HOP) -> np.ndarray:
    """Frames (rows) of the windowed spectrum of mono `x`, the first centred on sample 0."""
    pad = FFT // 2
    xp = np.concatenate([np.zeros(pad, np.float32), x.astype(np.float32), np.zeros(pad + hop, np.float32)])
    count = max(1, (len(xp) - FFT) // hop + 1)
    frames = np.lib.stride_tricks.sliding_window_view(xp, FFT)[::hop][:count]
    return np.fft.rfft(frames * _WINDOW, axis=1).astype(np.complex64)


def _istft(spec: np.ndarray, n: int) -> np.ndarray:
    """Overlap-add back to `n` samples, the window's sum taken out (the inverse of _stft at HOP)."""
    frames = np.fft.irfft(spec, n=FFT, axis=1).astype(np.float32) * _WINDOW
    pad = FFT // 2
    total = (len(frames) - 1) * HOP + FFT
    out = np.zeros(total, np.float32)
    wsum = np.zeros(total, np.float32)
    w2 = _WINDOW * _WINDOW
    for i in range(len(frames)):
        at = i * HOP
        out[at:at + FFT] += frames[i]
        wsum[at:at + FFT] += w2
    out /= np.maximum(wsum, 1e-6)
    return out[pad:pad + n]


def _db(spec: np.ndarray) -> np.ndarray:
    return (20.0 * np.log10(np.maximum(np.abs(spec), 1e-7))).astype(np.float32)


def _box(values: np.ndarray, half: int, axis: int) -> np.ndarray:
    """The mean over `half` either side along `axis`, the edges averaging what they have."""
    if half <= 0:
        return values
    values = np.moveaxis(values, axis, 0)
    c = np.cumsum(np.concatenate([np.zeros((1,) + values.shape[1:], values.dtype), values]), axis=0, dtype=np.float64)
    n = values.shape[0]
    lo = np.clip(np.arange(n) - half, 0, n)
    hi = np.clip(np.arange(n) + half + 1, 0, n)
    shape = (-1,) + (1,) * (values.ndim - 1)
    out = (c[hi] - c[lo]) / (hi - lo).reshape(shape)
    return np.moveaxis(out.astype(np.float32), 0, axis)


FREQS = np.fft.rfftfreq(FFT, 1.0 / RATE).astype(np.float32)


def _ramp(lo: float, hi: float) -> np.ndarray:
    """0 below `lo` Hz, 1 above `hi`, a straight line between."""
    return np.clip((FREQS - lo) / max(1.0, hi - lo), 0.0, 1.0).astype(np.float32)


def _band(lo: float, hi: float) -> np.ndarray:
    return (FREQS >= lo) & (FREQS < hi)


SIB = _band(5000, 10000)
VOICE = _band(300, 5000)
HARSH = _band(2500, 6000)
ALL = _band(60, 16000)


def _band_db(db: np.ndarray, band: np.ndarray) -> np.ndarray:
    """Each frame's energy in `band`, dB."""
    power = np.mean(10.0 ** (db[:, band] / 10.0), axis=1)
    return (10.0 * np.log10(np.maximum(power, 1e-14))).astype(np.float32)


# ------------------------------------------------------------------ song-wide measures
def measure(mid: np.ndarray, side: np.ndarray) -> dict:
    """What the fixes measure against, from the whole song read coarsely (a frame every 4 hops)."""
    out = {}
    for name, x in (("mid", mid), ("side", side)):
        db = _db(_stft(x, HOP * 4))
        loud = _band_db(db, ALL) > np.max(_band_db(db, ALL)) - 50.0          # leave the silences out
        sel = db[loud] if np.any(loud) else db
        floor = np.percentile(sel, 10, axis=0).astype(np.float32)
        usual = np.median(sel, axis=0).astype(np.float32)
        # A steady tone: a narrow peak in the usual spectrum, there in nearly every frame.
        around = _box(usual[None, :], 15, 1)[0]
        peak = usual - around
        present = np.mean(sel > (around + 6.0)[None, :], axis=0)
        tone = np.where((peak > 8.0) & (present > 0.8) & (FREQS > 2000), peak - 6.0, 0.0).astype(np.float32)
        out[name] = {"floor": floor, "tone": tone}
        if name == "mid":
            out["sib_usual"] = float(np.median(_band_db(sel, SIB) - _band_db(sel, VOICE)))
            out["harsh_usual"] = float(np.median(_band_db(sel, HARSH) - _band_db(sel, ALL)))
    return out


# ------------------------------------------------------------------ the fixes
def _gains(db: np.ndarray, which: str, song: dict, s: dict[str, float]) -> np.ndarray:
    """The reduction in dB (<= 0) for each frame and frequency of one channel's block."""
    cut = np.zeros_like(db)
    if s["squeaks"]:
        k = s["squeaks"]
        over_time = _box(db, 30, 0)
        over_freq = _box(db, 12, 1)
        excess = db - np.maximum(over_time, over_freq) - (15.0 - 6.0 * k)
        narrow = (db - over_freq) > 9.0
        cut -= np.where(narrow, np.clip(excess, 0.0, 24.0 * k), 0.0) * _ramp(2000, 3000)
    if s["tones"]:
        cut -= song[which]["tone"][None, :] * s["tones"]
    if s["shimmer"]:
        k = s["shimmer"]
        around = _box(db, 3, 0)
        excess = db - around
        # A drum hit lifts every high frequency at once: take the frame's own lift away, keep what flickers alone.
        hf = _band(4000, 16000)
        common = np.median(excess[:, hf], axis=1, keepdims=True)
        alone = excess - np.maximum(common, 0.0)
        cut -= np.clip((alone - 1.5) * (0.6 + 0.6 * k), 0.0, 10.0 * k) * _ramp(3000, 6000)
    if s["haze"]:
        k = s["haze"] * (1.6 if which == "side" else 1.0)
        snr = db - song[which]["floor"][None, :]
        near = (6.0 + 6.0 * min(k, 2.0)) - snr
        cut -= np.clip(near * 0.8 * min(k, 1.5), 0.0, 14.0 * k) * _ramp(2500, 5000)
    if which == "mid" and s["sibilance"]:
        k = s["sibilance"]
        ratio = _band_db(db, SIB) - _band_db(db, VOICE)
        over = np.clip(ratio - (song["sib_usual"] + 8.0 - 4.0 * k), 0.0, None)
        cut -= np.minimum(over * k, 10.0 * k)[:, None] * _ramp(4500, 6000) * (FREQS < 11000)
    if which == "mid" and s["harsh"]:
        k = s["harsh"]
        level = _band_db(db, HARSH) - _band_db(db, ALL)
        over = np.clip(level - (song["harsh_usual"] + 3.0), 0.0, None)
        cut -= np.minimum(over * 0.6 * k, 6.0 * k)[:, None] * HARSH
    # Smoothed a little over time and frequency, so the gains do not flicker into artefacts of their own.
    return _box(_box(cut, 1, 0), 1, 1)


def _mid_side(audio: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    if audio.ndim == 1:
        audio = np.stack([audio, audio], axis=1)
    return (audio[:, 0] + audio[:, 1]) * 0.5, (audio[:, 0] - audio[:, 1]) * 0.5


def measure_audio(audio: np.ndarray) -> dict:
    return measure(*_mid_side(audio))


def refine(audio: np.ndarray, strengths: dict[str, float], progress=None, song: dict | None = None
           ) -> tuple[np.ndarray, np.ndarray]:
    """(refined, removed) stereo float32 for stereo float32 `audio` at RATE.  `song`: measure_audio of the whole
    song, when `audio` is only part of it (a loop being tried)."""
    s = clean_strengths(strengths)
    if audio.ndim == 1:
        audio = np.stack([audio, audio], axis=1)
    if not any(s.values()):
        return audio.copy(), np.zeros_like(audio)
    mid, side = _mid_side(audio)
    song = song or measure(mid, side)
    n = len(mid)
    block, pad = int(BLOCK_SECONDS * RATE), int(PAD_SECONDS * RATE)
    out_mid, out_side = np.zeros(n, np.float32), np.zeros(n, np.float32)
    starts = list(range(0, n, block))
    for number, start in enumerate(starts):
        if progress:
            progress(number / max(1, len(starts)))
        lo, hi = max(0, start - pad), min(n, start + block + pad)
        for which, x, dest in (("mid", mid, out_mid), ("side", side, out_side)):
            spec = _stft(x[lo:hi])
            db = _db(spec)
            gain = (10.0 ** (_gains(db, which, song, s) / 20.0)).astype(np.float32)
            y = _istft(spec * gain, hi - lo)
            keep = min(n, start + block)
            dest[start:keep] = y[start - lo:keep - lo]
    refined = np.stack([out_mid + out_side, out_mid - out_side], axis=1).astype(np.float32)
    return refined, (audio - refined).astype(np.float32)


LOOP_MOST = 30.0


def refine_loop(audio: np.ndarray, song: dict, start: float, end: float, strengths: dict[str, float]) -> np.ndarray:
    """A stretch of the song, start to end seconds (at most LOOP_MOST), as int16 samples, six to a frame: the
    original, the refined and the removed, left and right of each.  Refined with a second either side, so its edges
    are as they are in the whole song."""
    n = len(audio)
    a = max(0, min(n, int(start * RATE)))
    b = max(a, min(n, int(min(end, start + LOOP_MOST) * RATE)))
    pad = int(PAD_SECONDS * RATE)
    lo, hi = max(0, a - pad), min(n, b + pad)
    refined, removed = refine(audio[lo:hi], strengths, song=song)
    part = slice(a - lo, b - lo)
    frames = np.concatenate([audio[a:b], refined[part], removed[part]], axis=1)
    return (np.clip(frames, -1.0, 1.0) * 32767.0).astype("<i2")


# ------------------------------------------------------------------ spectrograms
SPEC_ROWS = 512
DB_FLOOR = -120.0


def spectrogram(audio: np.ndarray, channel: str = "stereo", columns: int = 1600) -> dict:
    """A picture's worth of a spectrogram: {"columns", "rows", "seconds", "data": bytes (rows of columns, 0 = -120 dBFS
    or quieter, 255 = 0 dBFS), low frequencies first}.  `channel`: stereo (the louder side), left, right, mid, side."""
    if audio.ndim == 1:
        audio = np.stack([audio, audio], axis=1)
    left, right = audio[:, 0], audio[:, 1]
    if channel == "left":
        parts = [left]
    elif channel == "right":
        parts = [right]
    elif channel == "mid":
        parts = [(left + right) * 0.5]
    elif channel == "side":
        parts = [(left - right) * 0.5]
    else:
        parts = [left, right]
    n = len(left)
    columns = max(64, min(4000, int(columns)))
    hop = max(64, int(math.ceil(n / columns)))
    ref = float(np.sum(_WINDOW)) / 2.0               # a full-scale sine reads 0 dBFS
    level = None
    for x in parts:
        db = _db(_stft(x, hop)) - 20.0 * math.log10(ref)
        level = db if level is None else np.maximum(level, db)
    # 1025 bins down to SPEC_ROWS rows, each the loudest of its bins.
    bins = level.shape[1] - 1
    per = bins // SPEC_ROWS
    rows = level[:, :per * SPEC_ROWS].reshape(level.shape[0], SPEC_ROWS, per).max(axis=2)
    scaled = np.clip((rows - DB_FLOOR) / -DB_FLOOR * 255.0, 0, 255).astype(np.uint8)
    return {"columns": int(scaled.shape[0]), "rows": SPEC_ROWS, "seconds": n / RATE,
            "top_hz": RATE / 2 * (per * SPEC_ROWS) / bins, "data": np.ascontiguousarray(scaled.T).tobytes()}


def removed_marks(audio: np.ndarray, removed: np.ndarray, columns: int = 400) -> list[float]:
    """For each of `columns` stretches of the song, how much was taken out there, in dB under the original (0 where
    nothing was): the moments the refine worked hardest show the highest."""
    n = len(audio)
    step = max(1, n // columns)
    out = []
    for i in range(columns):
        a, b = i * step, min(n, (i + 1) * step)
        if a >= n:
            break
        orig = float(np.mean(audio[a:b] ** 2)) + 1e-12
        gone = float(np.mean(removed[a:b] ** 2)) + 1e-14
        out.append(round(max(0.0, 60.0 + 10.0 * math.log10(gone / orig)), 1))
    return out


def level_db(audio: np.ndarray) -> float:
    """The average level (RMS) in dB, for playing two versions at the same loudness."""
    return round(10.0 * math.log10(float(np.mean(np.square(audio, dtype=np.float64))) + 1e-12), 2)


def read(path: Path) -> np.ndarray:
    return vocalharmony.read_audio(path, RATE)


def write(path: Path, audio: np.ndarray, bits: int = 24) -> None:
    vocalharmony.write_audio(path, audio, RATE, bits)

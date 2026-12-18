"""Refine: cleaning a rendered take of the artefacts a neural decoder can leave in it.

All signal processing (numpy, no model), on the take's own stereo audio. The audio is split into mid
and side, turned into a spectrogram (STFT), given a gain for every moment and frequency by the fixes asked for, and
turned back. What was taken out is the original less the refined audio, so it can be heard on its own.

The fixes, each with a strength from 0 to 1 (up to 2 to hear what a fix removes):

- squeaks: short, narrow, loud tones above 2-3 kHz (squeaks, squeals, chirps): a moment and frequency well above both
  its own average over a third of a second and its neighbours' over a few hundred hertz.
- tones: steady whistles, a narrow peak that stands out from its local neighbours across almost every active frame.
- shimmer: the glassy, swirling top end: high frequencies that flicker up from moment to moment on their own, where a
  drum hit lifts them all together (and is left alone).
- haze: the hiss and wash under the music in the highs, near each frequency's own floor; slightly stronger in the side,
  where a decoder's haze sits wide and the music less so.
- sibilance: s and sh sounds louder than the voice around them (mid only), with smooth band edges and attack/release.
- harsh: an upper-mid band (2.5-6 kHz) pushed above where the song usually has it, with smooth band edges.

The whole song is read once, coarsely, for what each fix measures against (each frequency's floor and usual level,
the usual balance of the bands), then worked through in blocks across worker threads so memory stays bounded.
"""
from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
import math
import os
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
MAX_SPOTS = 16
MAX_SPOT_DEPTH = 36.0

# Whole-song presets: how strongly each fix works.
PRESETS = {
    "light": {"squeaks": 0.4, "tones": 0.4, "shimmer": 0.3, "haze": 0.25, "sibilance": 0.2, "harsh": 0.2},
    "balanced": {"squeaks": 0.7, "tones": 0.6, "shimmer": 0.55, "haze": 0.5, "sibilance": 0.4, "harsh": 0.35},
    "firm": {"squeaks": 1.0, "tones": 0.9, "shimmer": 0.85, "haze": 0.8, "sibilance": 0.65, "harsh": 0.6},
    "extreme": {name: 1.75 for name in FIXES},
}

_LN10_OVER_20 = np.float32(math.log(10.0) / 20.0)


def clean_strengths(raw: dict | None) -> dict[str, float]:
    raw = raw or {}
    return {name: max(0.0, min(MOST, float(raw.get(name) or 0.0))) for name in FIXES}


def clean_spots(raw: list[dict] | None) -> list[dict]:
    """Sanitize user-drawn spectrogram target boxes (time x frequency spectral cuts)."""
    out: list[dict] = []
    for item in (raw or [])[:MAX_SPOTS]:
        if not isinstance(item, dict):
            continue
        try:
            start = max(0.0, float(item.get("start", 0.0)))
            end = max(start, float(item.get("end", start)))
            lo_hz = max(30.0, min(23500.0, float(item.get("lo_hz", 1000.0))))
            hi_hz = max(lo_hz + 20.0, min(24000.0, float(item.get("hi_hz", lo_hz + 500.0))))
            depth = max(0.0, min(MAX_SPOT_DEPTH, float(item.get("depth", 18.0))))
            whole = bool(item.get("whole", False))
            on = bool(item.get("on", True))
        except (TypeError, ValueError):
            continue
        if not whole and end - start < 0.02:
            continue
        out.append({
            "start": round(start, 3),
            "end": round(end, 3),
            "lo_hz": round(lo_hz, 1),
            "hi_hz": round(hi_hz, 1),
            "depth": round(depth, 1),
            "whole": whole,
            "on": on,
        })
    return out


def _active_spots(spots: list[dict] | None) -> list[dict]:
    return [sp for sp in clean_spots(spots) if sp["on"] and sp["depth"] > 0.0]


def _spot_cut_matrix(n_frames: int, lo_sample: int, spots: list[dict], hop: int = HOP) -> np.ndarray:
    """Smooth raised-cosine time x frequency attenuation matrix (<= 0 dB) for targeted spots."""
    cut = np.zeros((n_frames, len(FREQS)), dtype=np.float32)
    if not spots or n_frames <= 0:
        return cut
    times = (np.float32(lo_sample) + np.arange(n_frames, dtype=np.float32) * np.float32(hop)) / np.float32(RATE)
    pi = np.float32(math.pi)
    for sp in spots:
        lo_hz = float(sp["lo_hz"])
        hi_hz = float(sp["hi_hz"])
        taper = max(45.0, min(250.0, 0.15 * (hi_hz - lo_hz)))
        u_lo = np.clip((FREQS - np.float32(lo_hz - taper)) / np.float32(2.0 * taper), np.float32(0.0), np.float32(1.0))
        u_hi = np.clip((np.float32(hi_hz + taper) - FREQS) / np.float32(2.0 * taper), np.float32(0.0), np.float32(1.0))
        f_mask = (np.float32(0.5) - np.float32(0.5) * np.cos(pi * u_lo)) * (np.float32(0.5) - np.float32(0.5) * np.cos(pi * u_hi))
        depth = np.float32(sp["depth"])
        if sp["whole"]:
            cut -= depth * f_mask[None, :]
        else:
            start = float(sp["start"])
            end = float(sp["end"])
            fade = min(0.06, 0.2 * max(0.01, end - start))
            v_lo = np.clip((times - np.float32(start - fade)) / np.float32(2.0 * fade), np.float32(0.0), np.float32(1.0))
            v_hi = np.clip((np.float32(end + fade) - times) / np.float32(2.0 * fade), np.float32(0.0), np.float32(1.0))
            t_mask = (np.float32(0.5) - np.float32(0.5) * np.cos(pi * v_lo)) * (np.float32(0.5) - np.float32(0.5) * np.cos(pi * v_hi))
            cut -= depth * (t_mask[:, None] * f_mask[None, :])
    return cut


# ------------------------------------------------------------------ STFT
_WINDOW = np.hanning(FFT + 1)[:FFT].astype(np.float32)
_W2 = (_WINDOW * _WINDOW).astype(np.float32)


def _stft(x: np.ndarray, hop: int = HOP) -> np.ndarray:
    """Frames (rows) of the windowed spectrum of mono `x`, the first centred on sample 0."""
    pad = FFT // 2
    xp = np.concatenate([np.zeros(pad, np.float32), x.astype(np.float32, copy=False), np.zeros(pad + hop, np.float32)])
    count = max(1, (len(xp) - FFT) // hop + 1)
    frames = np.lib.stride_tricks.sliding_window_view(xp, FFT)[::hop][:count]
    return np.fft.rfft(frames * _WINDOW, axis=1).astype(np.complex64)


def _istft(spec: np.ndarray, n: int) -> np.ndarray:
    """Vectorized overlap-add back to `n` samples (exact inverse of _stft at HOP)."""
    frames = np.fft.irfft(spec, n=FFT, axis=1).astype(np.float32) * _WINDOW
    pad = FFT // 2
    m = len(frames)
    total = (m - 1) * HOP + FFT
    out = np.zeros(total, np.float32)
    wsum = np.zeros(total, np.float32)
    lanes = FFT // HOP  # 4 contiguous non-overlapping lanes at FFT=2048, HOP=512
    for lane in range(lanes):
        sub = frames[lane::lanes]
        count = len(sub)
        if count:
            start = lane * HOP
            end = start + count * FFT
            out[start:end].reshape(count, FFT)[:] += sub
            wsum[start:end].reshape(count, FFT)[:] += _W2
    out /= np.maximum(wsum, np.float32(1e-6))
    return out[pad:pad + n]


def _power(spec: np.ndarray) -> np.ndarray:
    """Linear power |spec|^2 in float32 (avoids sqrt and log->pow roundtrips)."""
    return spec.real * spec.real + spec.imag * spec.imag


def _db_from_power(power: np.ndarray) -> np.ndarray:
    return (np.float32(10.0) * np.log10(np.maximum(power, np.float32(1e-14)))).astype(np.float32, copy=False)


def _db(spec: np.ndarray) -> np.ndarray:
    return _db_from_power(_power(spec))


def _box(values: np.ndarray, half: int, axis: int) -> np.ndarray:
    """The mean over `half` either side along `axis`, the edges averaging what they have."""
    if half <= 0:
        return values
    ndim = values.ndim
    ax = axis if axis >= 0 else ndim + axis
    n = values.shape[ax]
    if n <= 1:
        return values

    # Fast float32 path for 3-tap smoothing (half == 1) without cumsum or float64 copies.
    if half == 1 and ndim == 2:
        out = np.empty_like(values)
        third = np.float32(1.0 / 3.0)
        half_w = np.float32(0.5)
        if ax == 0:
            out[0] = (values[0] + values[1]) * half_w
            if n > 2:
                out[1:-1] = (values[:-2] + values[1:-1] + values[2:]) * third
            out[-1] = (values[-2] + values[-1]) * half_w
        else:
            out[:, 0] = (values[:, 0] + values[:, 1]) * half_w
            if n > 2:
                out[:, 1:-1] = (values[:, :-2] + values[:, 1:-1] + values[:, 2:]) * third
            out[:, -1] = (values[:, -2] + values[:, -1]) * half_w
        return out

    v = values if ax == 0 else np.moveaxis(values, ax, 0)
    acc_dtype = np.float32 if n <= 4096 else np.float64
    c = np.empty((n + 1,) + v.shape[1:], dtype=acc_dtype)
    c[0] = 0
    np.cumsum(v, axis=0, dtype=acc_dtype, out=c[1:])
    idx = np.arange(n)
    lo = np.maximum(idx - half, 0)
    hi = np.minimum(idx + half + 1, n)
    inv = (np.float32(1.0) / (hi - lo).astype(np.float32)).reshape((-1,) + (1,) * (ndim - 1))
    out = (c[hi] - c[lo]).astype(np.float32, copy=False) * inv
    return out if ax == 0 else np.moveaxis(out, 0, ax)


def _envelope_cut(curve: np.ndarray, attack: float = 0.75, release: float = 0.22) -> np.ndarray:
    """Fast-attack, smooth-release envelope follower for 1D gain reduction curves (<= 0 dB)."""
    n = len(curve)
    if n <= 1:
        return curve
    out = np.empty(n, dtype=np.float32)
    cur = float(curve[0])
    out[0] = cur
    for i in range(1, n):
        target = float(curve[i])
        coeff = attack if target < cur else release
        cur += (target - cur) * coeff
        out[i] = cur
    return out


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
_HF = _band(4000, 16000)

# Precomputed smooth spectral masks (avoiding brick-wall cutoffs and per-block allocations).
_SQUEAK_RAMP = _ramp(2000, 3000)
_SHIMMER_RAMP = _ramp(3000, 6000)
_HAZE_RAMP = _ramp(2500, 5000)
_SIB_MASK = (_ramp(4500, 5800) * (np.float32(1.0) - _ramp(9500, 11500))).astype(np.float32)
_HARSH_MASK = (_ramp(2000, 2600) * (np.float32(1.0) - _ramp(5500, 6500))).astype(np.float32)


def _band_db_power(power: np.ndarray, band: np.ndarray) -> np.ndarray:
    """Each frame's energy in `band` (dB) computed directly from linear power."""
    return (np.float32(10.0) * np.log10(np.maximum(np.mean(power[:, band], axis=1), np.float32(1e-14)))).astype(np.float32)


def _band_db(db: np.ndarray, band: np.ndarray) -> np.ndarray:
    """Each frame's energy in `band`, dB."""
    power = np.mean(10.0 ** (db[:, band] / 10.0), axis=1)
    return (10.0 * np.log10(np.maximum(power, 1e-14))).astype(np.float32)


# ------------------------------------------------------------------ song-wide measures
def measure(mid: np.ndarray, side: np.ndarray) -> dict:
    """What the fixes measure against, from the whole song read coarsely (a frame every 4 hops)."""
    out = {}
    for name, x in (("mid", mid), ("side", side)):
        pwr = _power(_stft(x, HOP * 4))
        db = _db_from_power(pwr)
        all_db = _band_db_power(pwr, ALL)
        loud = all_db > np.max(all_db) - np.float32(50.0)          # leave the silences out
        sel = db[loud] if np.any(loud) else db
        sel_pwr = pwr[loud] if np.any(loud) else pwr
        floor = np.percentile(sel, 10, axis=0).astype(np.float32)
        usual = np.median(sel, axis=0).astype(np.float32)
        # A steady whistle: narrow peak in the median spectrum AND locally prominent in nearly every active frame.
        around = _box(usual[None, :], 15, 1)[0]
        peak = usual - around
        local_prom = sel - _box(sel, 15, 1)
        present = np.mean(local_prom > np.float32(6.0), axis=0)
        tone = np.where((peak > 8.0) & (present > 0.8) & (FREQS > 2000), peak - 6.0, 0.0).astype(np.float32)
        out[name] = {"floor": floor, "tone": tone}
        if name == "mid":
            out["sib_usual"] = float(np.median(_band_db_power(sel_pwr, SIB) - _band_db_power(sel_pwr, VOICE)))
            out["harsh_usual"] = float(np.median(_band_db_power(sel_pwr, HARSH) - _band_db_power(sel_pwr, ALL)))
    return out


# ------------------------------------------------------------------ the fixes
def _gains(db: np.ndarray, which: str, song: dict, s: dict[str, float], power: np.ndarray | None = None) -> np.ndarray:
    """The reduction in dB (<= 0) for each frame and frequency of one channel's block."""
    cut = np.zeros_like(db)
    if s["squeaks"]:
        k = np.float32(s["squeaks"])
        over_time = _box(db, 30, 0)
        over_freq = _box(db, 12, 1)
        excess = db - np.maximum(over_time, over_freq) - np.float32(15.0 - 6.0 * float(k))
        narrow = (db - over_freq) > np.float32(9.0)
        cut -= np.where(narrow, np.clip(excess, np.float32(0.0), np.float32(24.0 * float(k))), np.float32(0.0)) * _SQUEAK_RAMP
    if s["tones"]:
        tone = song[which]["tone"]
        if np.any(tone):
            cut -= tone[None, :] * np.float32(s["tones"])
    if s["shimmer"]:
        k = np.float32(s["shimmer"])
        around = _box(db, 3, 0)
        excess = db - around
        # A drum hit lifts every high frequency at once: take the frame's own lift away, keep what flickers alone.
        common = np.median(excess[:, _HF], axis=1, keepdims=True)
        alone = excess - np.maximum(common, np.float32(0.0))
        cut -= np.clip((alone - np.float32(1.5)) * np.float32(0.6 + 0.6 * float(k)), np.float32(0.0), np.float32(10.0 * float(k))) * _SHIMMER_RAMP
    if s["haze"]:
        base_k = float(s["haze"])
        # Slightly stronger on Side where decoder haze sits wide, capped to avoid collapsing stereo width.
        k = base_k * (1.45 if which == "side" else 1.0)
        max_cut = min(14.0 * k, 22.0 if which == "side" else 28.0)
        snr = db - song[which]["floor"][None, :]
        near = np.float32(6.0 + 6.0 * min(k, 2.0)) - snr
        cut -= np.clip(near * np.float32(0.8 * min(k, 1.5)), np.float32(0.0), np.float32(max_cut)) * _HAZE_RAMP

    # Smooth the 2D spectral fixes before adding envelope-smoothed broadband cuts.
    if s["squeaks"] or s["tones"] or s["shimmer"] or s["haze"]:
        cut = _box(_box(cut, 1, 0), 1, 1)

    if which == "mid" and (s["sibilance"] or s["harsh"]):
        band_fn = (lambda b: _band_db_power(power, b)) if power is not None else (lambda b: _band_db(db, b))
        if s["sibilance"]:
            k = float(s["sibilance"])
            ratio = band_fn(SIB) - band_fn(VOICE)
            over = np.clip(ratio - np.float32(song["sib_usual"] + 8.0 - 4.0 * k), np.float32(0.0), None)
            sib_cut = _envelope_cut(-np.minimum(over * np.float32(k), np.float32(10.0 * k)), attack=0.80, release=0.25)
            cut += sib_cut[:, None] * _SIB_MASK
        if s["harsh"]:
            k = float(s["harsh"])
            level = band_fn(HARSH) - band_fn(ALL)
            over = np.clip(level - np.float32(song["harsh_usual"] + 3.0), np.float32(0.0), None)
            harsh_cut = _envelope_cut(-np.minimum(over * np.float32(0.6 * k), np.float32(6.0 * k)), attack=0.65, release=0.20)
            cut += harsh_cut[:, None] * _HARSH_MASK
    return cut


def _mid_side(audio: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    if audio.ndim == 1:
        audio = np.stack([audio, audio], axis=1)
    return (audio[:, 0] + audio[:, 1]) * np.float32(0.5), (audio[:, 0] - audio[:, 1]) * np.float32(0.5)


def measure_audio(audio: np.ndarray) -> dict:
    return measure(*_mid_side(audio))


def _refine_block(mid: np.ndarray, side: np.ndarray, out_mid: np.ndarray, out_side: np.ndarray,
                  start: int, block: int, pad: int, n: int, song: dict, s: dict[str, float],
                  spots: list[dict] | None = None, base_sample: int = 0) -> None:
    lo, hi = max(0, start - pad), min(n, start + block + pad)
    keep = min(n, start + block)
    sl = slice(start - lo, keep - lo)
    spot_cut = None
    for which, x, dest in (("mid", mid, out_mid), ("side", side, out_side)):
        spec = _stft(x[lo:hi])
        pwr = _power(spec)
        db = _db_from_power(pwr)
        cut = _gains(db, which, song, s, power=pwr)
        if spots:
            if spot_cut is None:
                spot_cut = _spot_cut_matrix(len(spec), base_sample + lo, spots)
            cut = np.maximum(cut + spot_cut, np.float32(-48.0))
        gain = np.exp(cut * _LN10_OVER_20)
        y = _istft(spec * gain, hi - lo)
        dest[start:keep] = y[sl]


def refine(audio: np.ndarray, strengths: dict[str, float], progress=None, song: dict | None = None,
           spots: list[dict] | None = None, base_sample: int = 0
           ) -> tuple[np.ndarray, np.ndarray]:
    """(refined, removed) stereo float32 for stereo float32 `audio` at RATE.  `song`: measure_audio of the whole
    song, when `audio` is only part of it (a loop being tried)."""
    s = clean_strengths(strengths)
    active_sp = _active_spots(spots)
    if audio.ndim == 1:
        audio = np.stack([audio, audio], axis=1)
    if not any(s.values()) and not active_sp:
        return audio.copy(), np.zeros_like(audio)
    mid, side = _mid_side(audio)
    song = song or measure(mid, side)
    n = len(mid)
    block, pad = int(BLOCK_SECONDS * RATE), int(PAD_SECONDS * RATE)
    out_mid, out_side = np.zeros(n, np.float32), np.zeros(n, np.float32)
    starts = list(range(0, n, block))
    workers = min(4, len(starts), max(1, (os.cpu_count() or 2) // 2))
    if workers > 1 and progress is None:
        with ThreadPoolExecutor(max_workers=workers) as pool:
            futs = [pool.submit(_refine_block, mid, side, out_mid, out_side, start, block, pad, n, song, s, active_sp, base_sample)
                    for start in starts]
            for fut in futs:
                fut.result()
    else:
        for number, start in enumerate(starts):
            if progress:
                progress(number / max(1, len(starts)))
            _refine_block(mid, side, out_mid, out_side, start, block, pad, n, song, s, active_sp, base_sample)
    refined = np.stack([out_mid + out_side, out_mid - out_side], axis=1).astype(np.float32)
    # Spectral attenuation can shift phase and push a mastered peak slightly over full scale: keep peaks safe.
    peak = float(np.max(np.abs(refined))) if len(refined) else 0.0
    cap = max(0.995, float(np.max(np.abs(audio)))) if len(audio) else 0.995
    if peak > cap:
        refined *= np.float32(cap / peak)
    return refined, (audio - refined).astype(np.float32)


LOOP_MOST = 30.0


def refine_loop(audio: np.ndarray, song: dict, start: float, end: float, strengths: dict[str, float],
                spots: list[dict] | None = None) -> np.ndarray:
    """A stretch of the song, start to end seconds (at most LOOP_MOST), as int16 samples, six to a frame: the
    original, the refined and the removed, left and right of each.  Refined with a second either side, so its edges
    are as they are in the whole song."""
    n = len(audio)
    a = max(0, min(n, int(start * RATE)))
    b = max(a, min(n, int(min(end, start + LOOP_MOST) * RATE)))
    pad = int(PAD_SECONDS * RATE)
    lo, hi = max(0, a - pad), min(n, b + pad)
    refined, removed = refine(audio[lo:hi], strengths, song=song, spots=spots, base_sample=lo)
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
        parts = [(left + right) * np.float32(0.5)]
    elif channel == "side":
        parts = [(left - right) * np.float32(0.5)]
    else:
        parts = [left, right]
    n = len(left)
    columns = max(64, min(4000, int(columns)))
    hop = max(64, int(math.ceil(n / columns)))
    ref_db = np.float32(20.0 * math.log10(float(np.sum(_WINDOW)) / 2.0))   # a full-scale sine reads 0 dBFS
    level = None
    for x in parts:
        db = _db(_stft(x, hop)) - ref_db
        level = db if level is None else np.maximum(level, db)
    # 1025 bins down to SPEC_ROWS rows, each the loudest of its bins.
    bins = level.shape[1] - 1
    per = bins // SPEC_ROWS
    rows = level[:, :per * SPEC_ROWS].reshape(level.shape[0], SPEC_ROWS, per).max(axis=2)
    scaled = np.clip((rows - np.float32(DB_FLOOR)) / np.float32(-DB_FLOOR) * np.float32(255.0), 0, 255).astype(np.uint8)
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


def write(path: Path, audio: np.ndarray, bits: int = 24, compression: int | None = None) -> None:
    vocalharmony.write_audio(path, audio, RATE, bits, compression=compression)

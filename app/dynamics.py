"""How hard a song is driving, a few bars at a time, for a video that follows it (treatments with "follows").

Two things are measured from the finished audio: how loud each bar is, and how many notes and hits start in it.  Both
are judged against the rest of the same song, for one song's quiet part is another's loudest.  A stretch is:
  fast   loud, with a lot going on
  held   loud, on long notes
  quiet  well below the song's loud parts"""
from __future__ import annotations

import json
import logging
import subprocess
from pathlib import Path
from typing import Any

import numpy as np

log = logging.getLogger("yue2.dynamics")

DRIVES = ("fast", "held", "quiet")
VERSION = 1
RATE, WINDOW, HOP = 16000, 1024, 512
BLOCK = 2.0                                          # seconds, where no bars are known
SHORTEST = {"quiet": 4.0, "fast": 7.0, "held": 7.0}  # seconds: a stretch shorter than this goes with its neighbour


def _decode(audio: Path) -> np.ndarray:
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(audio), "-ac", "1", "-ar", str(RATE), "-f", "f32le", "-"],
                         capture_output=True, check=True, timeout=300).stdout
    return np.frombuffer(raw, np.float32)


def measure(audio: Path) -> dict[str, Any]:
    """The song's power ten times a second, and when its notes and hits start."""
    y = _decode(audio)
    tenth = RATE // 10
    n = len(y) // tenth
    if n < 20:
        raise RuntimeError("too short to measure")
    power = (y[:n * tenth].reshape(n, tenth) ** 2).mean(1)
    frames, shape, last, flux = (len(y) - WINDOW) // HOP + 1, np.hanning(WINDOW).astype(np.float32), None, []
    for at in range(0, frames, 2048):         # a piece at a time: a long song whole is a gigabyte
        idx = np.arange(at, min(at + 2048, frames))[:, None] * HOP + np.arange(WINDOW)[None, :]
        spec = np.log1p(20 * np.abs(np.fft.rfft(y[idx] * shape, axis=1))).astype(np.float32)
        flux.append(np.maximum(np.diff(spec, axis=0, prepend=spec[:1] if last is None else last), 0).mean(1))
        last = spec[-1:]
    f = np.concatenate(flux)
    peak = (f[1:-1] > f[:-2]) & (f[1:-1] >= f[2:]) & (f[1:-1] > f.mean() + 0.5 * f.std())
    return {"power": [float(f"{p:.3g}") for p in power], "starts": [round((int(i) + 1) * HOP / RATE, 2) for i in np.flatnonzero(peak)]}


def _stamp(audio: Path) -> list[int]:
    st = audio.stat()
    return [int(st.st_size), int(st.st_mtime_ns)]


def load(cache: Path, audio: Path) -> dict[str, Any] | None:
    try:
        saved = json.loads(cache.read_text(encoding="utf-8"))
        return saved if saved.get("version") == VERSION and saved.get("stamp") == _stamp(audio) else None
    except (OSError, ValueError, AttributeError):
        return None


def measured(cache: Path, audio: Path) -> dict[str, Any]:
    """What was measured of this audio, kept in `cache`."""
    got = load(cache, audio)
    if not got:
        got = {"version": VERSION, "stamp": _stamp(audio), **measure(audio)}
        cache.parent.mkdir(parents=True, exist_ok=True)
        tmp = cache.with_suffix(".tmp")
        tmp.write_text(json.dumps(got), encoding="utf-8")
        tmp.replace(cache)
    return got


def stretches(got: dict[str, Any], downbeats: list[float] | None = None) -> list[dict[str, Any]]:
    """The song as stretches of one drive each, from its start to its end, changing on the first beat of a bar."""
    power, starts = np.asarray(got["power"], dtype=float), np.asarray(got["starts"], dtype=float)
    total = len(power) / 10
    marks = [d for d in (downbeats or []) if 0.5 < d < total - 0.5] or list(np.arange(BLOCK, total - 0.5, BLOCK))
    edges = [0.0] + [m for k, m in enumerate(marks) if not k or m - marks[k - 1] > 0.4] + [total]
    loud, busy = [], []
    for a, b in zip(edges, edges[1:]):
        loud.append(10 * np.log10(power[int(a * 10):max(int(a * 10) + 1, int(b * 10))].mean() + 1e-10))
        busy.append(((starts >= a) & (starts < b)).sum() / (b - a))

    def smooth(v: list[float]) -> np.ndarray:
        w = np.pad(np.asarray(v, dtype=float), 1, mode="edge")
        return np.median(np.stack([w[:-2], w[1:-1], w[2:]]), axis=0)

    loud_, busy_ = smooth(loud), smooth(busy)
    low, top = np.percentile(loud_, [10, 90])
    quiet = top - loud_ > max(2.0, min(6.0, 0.4 * (top - low)))
    usual = busy_[~quiet] if (~quiet).any() else busy_
    # where it is much the same all through, only how much is going on in itself says anything
    line = float(np.median(usual)) if np.percentile(usual, 75) - np.percentile(usual, 25) > 0.2 * max(0.1, np.median(usual)) else 3.5
    out: list[dict[str, Any]] = []
    for a, b, q, n in zip(edges, edges[1:], quiet, busy_):
        drive = "quiet" if q else "fast" if n >= line else "held"
        if out and out[-1]["drive"] == drive:
            out[-1]["until"] = b
        else:
            out.append({"at": a, "until": b, "drive": drive})
    while len(out) > 1:
        short = [s for s in out if s["until"] - s["at"] < SHORTEST[s["drive"]]]
        if not short:
            break
        k = out.index(min(short, key=lambda s: s["until"] - s["at"]))
        near = [j for j in (k - 1, k + 1) if 0 <= j < len(out)]
        # loud goes with loud where it can
        into = min(near, key=lambda j: ((out[j]["drive"] == "quiet") != (out[k]["drive"] == "quiet"), j))
        out[k]["drive"] = out[into]["drive"]
        joined: list[dict[str, Any]] = []
        for s in out:
            if joined and joined[-1]["drive"] == s["drive"]:
                joined[-1]["until"] = s["until"]
            else:
                joined.append(s)
        out = joined
    return [{"at": round(float(s["at"]), 3), "until": round(float(s["until"]), 3), "drive": s["drive"]} for s in out]


def drive_of(parts: list[dict[str, Any]] | None, at: float, until: float) -> str:
    """The drive of most of a stretch of the song, or "" where nothing was measured."""
    share: dict[str, float] = {}
    for s in parts or []:
        share[s["drive"]] = share.get(s["drive"], 0.0) + max(0.0, min(until, s["until"]) - max(at, s["at"]))
    return max(share, key=lambda d: share[d]) if share and max(share.values()) > 0 else ""

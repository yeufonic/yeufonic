"""Yeufonic: a take's cover set moving in time with the take (#86).

One node, YeufonicAnimate, renders a video (no sound: the app adds the take's audio) from a JSON spec the app
writes.  Everything it reads is in ComfyUI's input folder, and it writes the video to the output folder.

- Depth.  Depth Anything V2 Small estimates what is near and far in each picture, so a slight camera move looks
  three-dimensional: near things shift and grow more than far ones.  The model (about 100 MB) is fetched on first
  use into models/depth.
- Time.  The beats come from the audio (librosa); the tempo, bar and sections from the take's score when it has one,
  each section start moved to the beat nearest it.  The camera pulses on the beat, sways over a number of bars and
  changes shot on a section (or every few bars).
- Shots.  One picture with one slow move; shots framed from the picture (wide, close on what is nearest, on what is
  furthest, either side); or a picture per shot from those the app sends, with a cut, a fade, a flash or a zoom
  between them on the downbeat.
- Elements.  Dust, snow, rain, embers, fireflies and bokeh as particles at depths of their own, so a particle
  behind something near is hidden by it; light leaks that swell at a new section; film grain and a vignette.
- Framing.  Square, vertical or landscape: the cover from fitting the width to filling the frame, placed along the
  long side, over a blurred copy of itself, black, or a dark colour from the picture.

The text the Artwork studio put on the cover comes as a picture of its own, with the cover's border when it has
one, laid over the moving picture unmoved.
"""
from __future__ import annotations

import json
import logging
import math
import os
import subprocess
import time
import urllib.request
from pathlib import Path

import numpy as np
import torch
import torch.nn.functional as F
from PIL import Image

import comfy.model_management as mm
import comfy.utils
import folder_paths

log = logging.getLogger("yeufonic.animate")

DEPTH_REPO = "depth-anything/Depth-Anything-V2-Small-hf"
DEPTH_FILES = ("config.json", "preprocessor_config.json", "model.safetensors")
_DEPTH: dict = {}
_DEPTH_CACHE: dict = {}
_ENCODER: dict = {}


# ------------------------------------------------------------------------------------------------ depth

def depth_dir() -> Path:
    return Path(folder_paths.models_dir) / "depth" / "Depth-Anything-V2-Small-hf"


def fetch_depth_model() -> Path:
    """The depth model's three files, fetched once over plain HTTPS (Hugging Face's own client has stalled on its
    newer transfer method here)."""
    folder = depth_dir()
    for name in DEPTH_FILES:
        path = folder / name
        if path.is_file() and path.stat().st_size > 0:
            continue
        folder.mkdir(parents=True, exist_ok=True)
        part = path.with_name(path.name + ".part")
        log.info("Fetching the depth model's %s", name)
        req = urllib.request.Request(f"https://huggingface.co/{DEPTH_REPO}/resolve/main/{name}",
                                     headers={"User-Agent": "yeufonic"})
        with urllib.request.urlopen(req, timeout=60) as resp, open(part, "wb") as fh:
            while True:
                chunk = resp.read(1 << 20)
                if not chunk:
                    break
                fh.write(chunk)
        part.replace(path)
    return folder


def depth_of(rgb: np.ndarray, key: str, device) -> np.ndarray:
    """Depth of a picture (H, W, 3 floats), 1 nearest and 0 furthest, at the picture's size."""
    if key in _DEPTH_CACHE:
        return _DEPTH_CACHE[key]
    from transformers import AutoImageProcessor, AutoModelForDepthEstimation
    if "model" not in _DEPTH:
        folder = fetch_depth_model()
        _DEPTH["proc"] = AutoImageProcessor.from_pretrained(folder)
        _DEPTH["model"] = AutoModelForDepthEstimation.from_pretrained(folder).eval()
    model = _DEPTH["model"].to(device)
    img = Image.fromarray((rgb * 255).clip(0, 255).astype(np.uint8))
    inputs = _DEPTH["proc"](images=img, return_tensors="pt").to(device)
    with torch.no_grad():
        pred = model(**inputs).predicted_depth
    pred = F.interpolate(pred.reshape(1, 1, *pred.shape[-2:]).float(), size=rgb.shape[:2], mode="bicubic",
                         align_corners=False)[0, 0]
    pred = (pred - pred.min()) / (pred.max() - pred.min()).clamp(min=1e-6)
    out = pred.clamp(0, 1).cpu().numpy().astype(np.float32)
    if len(_DEPTH_CACHE) > 24:
        _DEPTH_CACHE.clear()
    _DEPTH_CACHE[key] = out
    return out


def release_depth() -> None:
    if "model" in _DEPTH:
        _DEPTH["model"].to("cpu")
    if torch.cuda.is_available():
        torch.cuda.empty_cache()


# ------------------------------------------------------------------------------------------------ time

def analyse(audio: str, timing: dict) -> dict:
    """Beats (times and strengths 0..1.5), the bar's length, the sections' starts and the song's loudness by time."""
    import librosa
    y, sr = librosa.load(audio, sr=22050, mono=True)
    onset = librosa.onset.onset_strength(y=y, sr=sr)
    bpm = float(timing.get("bpm") or 0)
    per_bar = int(timing.get("beats_per_bar") or 4)
    tempo, frames = librosa.beat.beat_track(onset_envelope=onset, sr=sr, start_bpm=bpm or 120.0, units="frames")
    beats = librosa.frames_to_time(frames, sr=sr)
    if len(frames):
        level = onset[frames]
        strength = np.clip(level / max(1e-6, float(np.percentile(level, 90))), 0, 1.5)
    else:
        strength = np.zeros(0)
    if not bpm:
        bpm = float(np.atleast_1d(tempo)[0]) or 120.0
    bar = per_bar * 60.0 / bpm
    total = len(y) / sr
    sections = []
    for sec in timing.get("sections") or []:
        start = float(sec.get("start") or 0)
        if len(beats) and start > 0:
            start = float(beats[np.argmin(np.abs(beats - start))])
        sections.append({"name": sec.get("name") or "", "start": start})
    if not sections:   # no score: a "section" every eight bars from the first beat
        first = float(beats[0]) if len(beats) else 0.0
        sections = [{"name": "", "start": 0.0}] + [{"name": "", "start": first + k * 8 * bar}
                                                    for k in range(1, int((total - first) / (8 * bar)) + 1)]
    sections = sorted({round(s["start"], 3): s for s in sections if s["start"] < total}.values(), key=lambda s: s["start"])
    if not sections or sections[0]["start"] > 0.01:
        sections.insert(0, {"name": "", "start": 0.0})
    rms = librosa.feature.rms(y=y)[0]
    rms_t = librosa.frames_to_time(np.arange(len(rms)), sr=sr)
    return {"beats": beats, "strength": strength, "bar": bar, "bpm": bpm, "per_bar": per_bar, "total": total,
            "sections": sections, "rms": rms, "rms_t": rms_t}


def loudest_start(info: dict, length: float) -> float:
    """Where a clip of this length is loudest, on a bar line, after the first section (an intro) where it can be."""
    bar, rms, rt, total = info["bar"], info["rms"], info["rms_t"], info["total"]
    if total <= length:
        return 0.0
    first = info["sections"][1]["start"] if len(info["sections"]) > 1 and info["sections"][1]["start"] + length <= total else 0.0
    best, at = -1.0, first
    s = first
    while s + length <= total + 0.01:
        m = (rt >= s) & (rt < s + length)
        v = float(np.mean(rms[m])) if m.any() else 0.0
        if v > best:
            best, at = v, s
        s += bar
    return float(at)


def pulse_at(t: np.ndarray, beats: np.ndarray, strength: np.ndarray, decay: float = 0.22, attack: float = 0.03) -> np.ndarray:
    p = np.zeros_like(t)
    for tb, s in zip(beats, strength):
        dt = t - tb
        rise = np.where((dt < 0) & (dt > -attack), (dt + attack) / attack, 0.0)
        fall = np.where(dt >= 0, np.exp(-np.maximum(dt, 0) / decay), 0.0)
        p = np.maximum(p, s * np.maximum(rise, fall))
    return p


def smoothstep(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


# ------------------------------------------------------------------------------------------------ shots

def shot_frames(depth: np.ndarray) -> list[tuple[float, float, float]]:
    """Framings of one picture as (centre x, centre y, zoom), from its depth: wide, close on what is nearest, on what
    is furthest, and either side."""
    h, w = depth.shape
    ys, xs = np.mgrid[0:h, 0:w]
    near = depth >= np.quantile(depth, 0.9)
    far = depth <= np.quantile(depth, 0.15)

    def centre(mask):
        if not mask.any():
            return 0.5, 0.5
        return float(xs[mask].mean() / w), float(ys[mask].mean() / h)

    nx, ny = centre(near)
    fx, fy = centre(far)
    return [(0.5, 0.5, 1.0), (nx, ny, 1.7), (fx, fy, 1.45), (0.38, 0.46, 1.32), (0.62, 0.54, 1.32)]


def clamp_frame(cx: float, cy: float, zoom: float) -> tuple[float, float, float]:
    zoom = max(1.0, zoom)
    room = 0.5 - 0.5 / zoom
    return min(0.5 + room, max(0.5 - room, cx)), min(0.5 + room, max(0.5 - room, cy)), zoom


def build_shots(info: dict, story: str, shot_bars: int, n_pictures: int, frames_of: list) -> list[dict]:
    """The shots in order: each a start time, a picture and a framing."""
    total, bar = info["total"], info["bar"]
    cuts = []
    for k, sec in enumerate(info["sections"]):
        end = info["sections"][k + 1]["start"] if k + 1 < len(info["sections"]) else total
        cuts.append(sec["start"])
        if shot_bars and story != "one":
            t = sec["start"] + shot_bars * bar
            while t < end - bar * 0.5:
                cuts.append(t)
                t += shot_bars * bar
    cuts = sorted(set(round(c, 3) for c in cuts))
    if story == "one":
        cuts = [0.0]
    order = [0, 1, 3, 2, 4, 1]   # wide, near, left, far, right, near
    shots = []
    for i, start in enumerate(cuts):
        if story == "pictures" and n_pictures > 1:
            pic = i % n_pictures
            framing = frames_of[pic][0 if (i // n_pictures) % 2 == 0 else 1]
        elif story == "shots":
            pic = 0
            framing = frames_of[0][order[i % len(order)]]
        else:
            pic = 0
            framing = frames_of[0][0]
        shots.append({"start": float(start), "picture": pic, "frame": framing, "index": i})
    for i, shot in enumerate(shots):
        shot["end"] = shots[i + 1]["start"] if i + 1 < len(shots) else total
    return shots


def shot_at(shots: list[dict], t: float) -> int:
    k = 0
    for i, s in enumerate(shots):
        if s["start"] <= t:
            k = i
    return k


# ------------------------------------------------------------------------------------------------ elements

PARTICLES = {
    #          count, size range,      speed (x, y per second),       colour,              alpha
    "dust":     (90,  (0.0025, 0.006), ((-0.012, 0.012), (-0.010, 0.006)), (1.0, 0.94, 0.82), 0.55),
    "snow":     (260, (0.0025, 0.008), ((-0.010, 0.010), (0.035, 0.085)),  (1.0, 1.0, 1.0),    0.75),
    "rain":     (380, (0.0009, 0.0016), ((0.10, 0.16), (0.85, 1.35)),      (0.82, 0.88, 1.0),  0.32),
    "embers":   (70,  (0.0022, 0.005), ((-0.015, 0.015), (-0.13, -0.05)),  (1.0, 0.55, 0.16),  0.85),
    "fireflies": (40, (0.0025, 0.005), ((-0.02, 0.02), (-0.02, 0.02)),     (0.85, 1.0, 0.45),  0.85),
    "bokeh":    (22,  (0.022, 0.06),   ((-0.008, 0.008), (-0.006, 0.006)), (1.0, 0.86, 0.62),  0.16),
}


class Particles:
    def __init__(self, kind: str, amount: float, seed: int, device):
        count, size, speed, colour, alpha = PARTICLES[kind]
        rng = np.random.default_rng(seed)
        n = max(1, int(round(count * amount / 50.0)))
        self.kind = kind
        self.n = n
        self.alpha = alpha * min(1.5, 0.5 + amount / 100.0)
        self.x0 = rng.random(n)
        self.y0 = rng.random(n)
        self.z = rng.random(n) ** 0.8
        scale = 0.5 + self.z
        self.size = (size[0] + rng.random(n) * (size[1] - size[0])) * scale
        self.vx = (speed[0][0] + rng.random(n) * (speed[0][1] - speed[0][0])) * scale
        self.vy = (speed[1][0] + rng.random(n) * (speed[1][1] - speed[1][0])) * scale
        self.phase = rng.random(n) * 2 * math.pi
        self.freq = 0.2 + rng.random(n) * 0.6
        tint = np.array(colour)[None, :] * (0.85 + 0.15 * rng.random((n, 1)))
        if kind == "bokeh":
            tint = np.where(rng.random((n, 1)) < 0.35, np.array([[0.62, 0.78, 1.0]]), tint)
        self.colour = torch.tensor(tint, dtype=torch.float32, device=device)
        self.device = device

    def positions(self, t: float):
        sway = 0.0
        if self.kind in ("snow", "embers", "dust", "fireflies"):
            sway = 0.012 * np.sin(2 * math.pi * self.freq * t + self.phase)
        x = (self.x0 + self.vx * t + sway) % 1.2 - 0.1
        y = (self.y0 + self.vy * t + (0.01 * np.cos(2 * math.pi * self.freq * t + self.phase) if self.kind == "fireflies" else 0)) % 1.2 - 0.1
        return x, y

    def draw(self, t: float, depth_low: torch.Tensor, beat: float, react: float) -> torch.Tensor:
        """An additive light layer (3, h, w) at the low resolution of depth_low (h, w)."""
        h, w = depth_low.shape
        x, y = self.positions(t)
        px = torch.tensor(x, dtype=torch.float32, device=self.device)
        py = torch.tensor(y, dtype=torch.float32, device=self.device)
        size = torch.tensor(self.size, dtype=torch.float32, device=self.device)
        z = torch.tensor(self.z, dtype=torch.float32, device=self.device)
        # hidden behind what is nearer than the particle
        gx = (px.clamp(0, 1) * (w - 1)).long()
        gy = (py.clamp(0, 1) * (h - 1)).long()
        scene = depth_low[gy, gx]
        visible = torch.sigmoid((z - scene + 0.04) * 14)
        bright = self.alpha * visible
        if self.kind in ("fireflies", "embers"):
            flicker = 0.6 + 0.4 * torch.sin(torch.tensor(2 * math.pi * 1.7 * t + self.phase, dtype=torch.float32, device=self.device))
            bright = bright * flicker
        if self.kind != "rain":
            bright = bright * (1 + react * 0.9 * beat)
        ys = torch.linspace(0, 1, h, device=self.device)[None, :, None]
        xs = torch.linspace(0, 1, w, device=self.device)[None, None, :]
        out = torch.zeros(3, h, w, device=self.device)
        step = 64
        for a in range(0, self.n, step):
            sl = slice(a, a + step)
            dx = xs - px[sl, None, None]
            dy = ys - py[sl, None, None]
            s = size[sl, None, None]
            if self.kind == "rain":
                vx, vy = float(np.mean(self.vx)), float(np.mean(self.vy))
                norm = math.hypot(vx, vy)
                ux, uy = vx / norm, vy / norm
                along = dx * ux + dy * uy
                across = dx * uy - dy * ux
                length = 0.05 * (0.5 + z[sl, None, None])
                g = torch.exp(-(across / s) ** 2) * torch.exp(-(along / length) ** 2)
            elif self.kind == "bokeh":
                r = torch.sqrt(dx * dx + dy * dy) / s
                g = torch.sigmoid((1 - r) * 10) * (0.75 + 0.25 * r.clamp(max=1))
            else:
                g = torch.exp(-(dx * dx + dy * dy) / (s * s))
            out += torch.einsum("nhw,nc->chw", g * bright[sl, None, None], self.colour[sl])
        return out


def light_leak(t: float, h: int, w: int, swell: float, amount: float, device) -> torch.Tensor:
    ys = torch.linspace(0, 1, h, device=device)[:, None]
    xs = torch.linspace(0, 1, w, device=device)[None, :]
    out = torch.zeros(3, h, w, device=device)
    blobs = [((0.15, 0.2), (0.9, 0.45, 0.2), 0.07, 0.0), ((0.85, 0.75), (0.95, 0.3, 0.45), 0.05, 2.1),
             ((0.6, 0.1), (1.0, 0.75, 0.35), 0.09, 4.2)]
    for (bx, by), colour, speed, ph in blobs:
        cx = bx + 0.25 * math.sin(speed * 2 * math.pi * t + ph)
        cy = by + 0.2 * math.cos(speed * 1.3 * 2 * math.pi * t + ph)
        g = torch.exp(-((xs - cx) ** 2 + (ys - cy) ** 2) / 0.09)
        out += g[None] * torch.tensor(colour, device=device)[:, None, None]
    return out * (amount / 100.0) * (0.25 + 0.75 * swell) * 0.55


# ------------------------------------------------------------------------------------------------ living picture

WINDS = {"right": (1.0, 0.0), "left": (-1.0, 0.0), "up": (0.0, -1.0), "down": (0.0, 1.0), "swirl": (0.0, 0.0)}
LIFE_RES = 160
# The depth model puts the sky at (nearly) its furthest, and a thing standing against it only a few hundredths nearer:
# the sky is what lies within SKY_MARGIN of the picture's furthest twentieth, fading out over SKY_RAMP.
SKY_MARGIN = 0.025
SKY_RAMP = 0.012


def _waves(seed: int, count: int, lo: float, hi: float):
    rng = np.random.default_rng(seed)
    angle = rng.random(count) * 2 * math.pi
    k = (lo + rng.random(count) * (hi - lo)) * 2 * math.pi
    return (k * np.cos(angle), k * np.sin(angle), rng.random(count) * 2 * math.pi,
            (rng.random(count) - 0.5) * 0.25, 1.0 / (1 + np.arange(count) * 0.35))


class Life:
    """Parts of a picture moving by themselves, in loops that never stretch: the distance (sky, sea) flows along the
    wind with a billowing curl, the middle distance sways, and soft cloud shadows cross what is near.  Which part is
    which comes from the depth.  Fields are made small (LIFE_RES) in the picture's own space and sampled where the
    camera looks.

    The flow is a flow map: two copies of the picture slide along the flow half a cycle apart, each fading out as it
    reaches the end of its slide, so the motion runs on without the picture tearing."""

    def __init__(self, depth: torch.Tensor, far_below: float, sky: float, sway: float, shadows: float, wind: str, device):
        self.device = device
        # the nearest depth in each cell, so a thin thing against the sky keeps its cell still
        d = -F.adaptive_max_pool2d(-depth, (LIFE_RES, LIFE_RES))[0, 0]
        self.far = ((far_below - d) / SKY_RAMP).clamp(0, 1)
        self.mid = (((d - 0.28) / 0.14).clamp(0, 1) * ((0.88 - d) / 0.14).clamp(0, 1))
        self.sky, self.sway, self.shadows = sky, sway, shadows
        self.wind = WINDS.get(wind, WINDS["right"])
        self.swirl = wind == "swirl"
        ys, xs = torch.meshgrid(torch.linspace(0, 1, LIFE_RES, device=device), torch.linspace(0, 1, LIFE_RES, device=device),
                                indexing="ij")
        self.xs, self.ys = xs, ys
        self.curl_w = _waves(5, 7, 1.0, 3.2)
        self.sway_w = _waves(11, 4, 0.8, 2.0)
        self.shadow_w = _waves(23, 6, 0.8, 2.2)

    def _sum(self, waves, t: float, shift=(0.0, 0.0)):
        kx, ky, ph, om, amp = waves
        val = torch.zeros_like(self.xs)
        gx = torch.zeros_like(self.xs)
        gy = torch.zeros_like(self.xs)
        for i in range(len(kx)):
            arg = kx[i] * (self.xs - shift[0]) + ky[i] * (self.ys - shift[1]) + ph[i] + om[i] * t
            val += amp[i] * torch.sin(arg)
            c = amp[i] * torch.cos(arg)
            gx += c * kx[i]
            gy += c * ky[i]
        return val, gx, gy

    def field(self, t: float, bar: float) -> torch.Tensor:
        """(1, 5, R, R): the flow's direction (2, per unit of slide), the sway (2) and the shadow (1), in grid units."""
        _, gx, gy = self._sum(self.curl_w, t)
        cx, cy = gy, -gx                          # curl of a smooth field: it billows without bunching up
        norm = torch.sqrt(cx * cx + cy * cy).amax().clamp(min=1e-6)
        cx, cy = cx / norm, cy / norm
        wx, wy = self.wind
        curl = 1.0 if self.swirl else 0.55
        fx = (wx * 0.85 + cx * curl) * self.far
        fy = (wy * 0.85 + cy * curl) * self.far
        n, _, _ = self._sum(self.sway_w, 0.0)
        phase = 2 * math.pi * (t / (2 * bar)) + n * 2.5
        sx = 0.007 * self.sway * self.mid * torch.sin(phase)
        sy = 0.0025 * self.sway * self.mid * torch.cos(phase * 0.7)
        if self.shadows:
            drift = (t * 0.018 * (wx or 0.7), t * 0.018 * wy)
            sh, _, _ = self._sum(self.shadow_w, t * 0.2, drift)
            sh = sh / 2.5
            shade = ((sh - 0.15) / 0.5).clamp(0, 1) * (1 - self.far) * self.shadows
        else:
            shade = torch.zeros_like(fx)
        return torch.stack([fx, fy, sx, sy, shade])[None]


# ------------------------------------------------------------------------------------------------ the render

def load_rgb(path: Path) -> np.ndarray:
    a = np.asarray(Image.open(path).convert("RGBA")).astype(np.float32) / 255
    return a[..., :3] * a[..., 3:4]


def to_tensor(rgb: np.ndarray, size: int, device) -> torch.Tensor:
    t = torch.from_numpy(rgb).permute(2, 0, 1)[None].to(device)
    return F.interpolate(t, size=(size, size), mode="bicubic", align_corners=False).clamp(0, 1)


def blur(img: torch.Tensor, k: int) -> torch.Tensor:
    small = F.interpolate(img, scale_factor=1 / k, mode="area")
    small = F.avg_pool2d(F.pad(small, (2, 2, 2, 2), mode="replicate"), 5, 1)
    return F.interpolate(small, size=img.shape[-2:], mode="bilinear", align_corners=False)


def encoder_args() -> list[str]:
    """NVENC when the container can reach it, libx264 otherwise: found once."""
    if "args" not in _ENCODER:
        try:
            subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "color=s=256x256:d=0.2", "-c:v", "h264_nvenc",
                            "-f", "null", "-"], check=True, capture_output=True, timeout=30)
            _ENCODER["args"] = ["-c:v", "h264_nvenc", "-preset", "p5", "-cq", "21"]
        except Exception:  # noqa: BLE001
            log.warning("NVENC is not available to the engine; encoding the animation with libx264")
            _ENCODER["args"] = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "20"]
    return _ENCODER["args"]


def render(spec: dict) -> dict:
    device = mm.get_torch_device()
    inputs = Path(folder_paths.get_input_directory())
    settings = spec.get("settings") or {}
    started = time.time()

    info = analyse(str(inputs / spec["audio"]), spec.get("timing") or {})
    length = float(spec.get("length") or info["total"])
    if spec.get("start") is None:
        start = loudest_start(info, length) if length < info["total"] else 0.0
    else:
        start = float(spec["start"])
    length = max(0.5, min(length, info["total"] - start))

    W, H = int(spec["width"]), int(spec["height"])
    fps = int(spec.get("fps") or 30)
    preview = bool(spec.get("preview"))

    # The cover: its side between fitting the short side and filling the long one, placed along the long side.
    fit, fill = min(W, H), max(W, H)
    side = int(round(fit + (fill - fit) * float(settings.get("scale", 0)) / 100.0)) // 2 * 2
    pos = float(settings.get("position", 50)) / 100.0
    if H >= W:
        cx0 = (W - side) // 2
        cy0 = int(round((H - side) * pos))
    else:
        cy0 = (H - side) // 2
        cx0 = int(round((W - side) * pos))

    # The picture's box inside the cover (a border puts it in from the edges) and the text over it.
    bx, by, bw, bh = [float(v) for v in (spec.get("box") or [0, 0, 1, 1])]
    pic_side = max(16, int(round(side * min(bw, bh))) // 2 * 2)
    text = None
    if spec.get("text"):
        tl = np.asarray(Image.open(inputs / spec["text"]).convert("RGBA")).astype(np.float32) / 255
        tt = torch.from_numpy(tl).permute(2, 0, 1)[None].to(device)
        tt = F.interpolate(tt, size=(side, side), mode="bilinear", align_corners=False).clamp(0, 1)
        text = (tt[:, :3] * tt[:, 3:4], tt[:, 3:4])   # premultiplied colour, alpha

    # Pictures and their depth.
    pictures, depths, sharp, frames_of = [], [], [], []
    for name in spec["pictures"]:
        rgb = load_rgb(inputs / name)
        key = f"{name}:{os.path.getmtime(inputs / name)}"
        d = depth_of(rgb, key, device)
        frames_of.append(shot_frames(d))
        pictures.append(to_tensor(rgb, pic_side, device))
        dt = torch.from_numpy(d)[None, None].to(device)
        dt = F.interpolate(dt, size=(pic_side, pic_side), mode="bilinear", align_corners=False)
        depths.append(blur(dt, 8))
        sharp.append(dt)
    release_depth()
    # 5 channels, warped together: colour, the depth softened (for the camera's parallax) and as it is (to tell the
    # sky from a thin thing standing against it)
    sources = [torch.cat([p, d, sd], 1) for p, d, sd in zip(pictures, depths, sharp)]
    # The far distance of each picture (SKY_MARGIN), so the sky moves and a chair standing in it does not.
    far_below = [float(torch.quantile(sd.flatten()[::7], 0.05)) + SKY_MARGIN for sd in sharp]

    story = settings.get("story", "one")
    shots = build_shots(info, story, int(settings.get("shot_bars", 0) or 0), len(pictures), frames_of)

    motion = float(settings.get("motion", 25)) / 100.0
    speed = float(settings.get("speed", 30)) / 100.0
    pulse_amt = float(settings.get("pulse", 40)) / 100.0
    parallax = float(settings.get("depth", 50)) / 100.0
    camera = settings.get("camera", "drift")
    transition = settings.get("transition", "fade")
    bar = info["bar"]
    beat_len = bar / max(1, info["per_bar"])
    period = bar * (32 - 28 * speed)          # one slow cycle: 32 bars at the slowest, 4 at the quickest
    reach = 0.035 * motion                    # the widest move, as a share of the picture
    base_zoom = 1.0 + 2.6 * reach * (1 + parallax) + 0.025 + 0.03 * pulse_amt

    elements = [e for e in (settings.get("elements") or []) if isinstance(e, dict) and float(e.get("amount", 0)) > 0]
    react = float(settings.get("react", 60)) / 100.0
    low = max(96, pic_side // 3)
    particles = [Particles(e["kind"], float(e["amount"]), 17 + i * 31, device)
                 for i, e in enumerate(elements) if e.get("kind") in PARTICLES]
    leak = next((float(e["amount"]) for e in elements if e.get("kind") == "leaks"), 0.0)
    grain = next((float(e["amount"]) for e in elements if e.get("kind") == "grain"), 0.0)
    vignette = next((float(e["amount"]) for e in elements if e.get("kind") == "vignette"), 0.0)

    ys, xs = torch.meshgrid(torch.linspace(-1, 1, pic_side, device=device), torch.linspace(-1, 1, pic_side, device=device),
                            indexing="ij")
    rr = (xs ** 2 + ys ** 2) / 2
    vig = (1 - (vignette / 100.0) * 0.75 * rr.clamp(0, 1) ** 1.3)[None, None] if vignette else None

    # The background behind a cover that does not fill the frame.
    background = settings.get("background", "blur")
    mean_colour = (pictures[0].mean(dim=(2, 3), keepdim=True) * 0.3)

    n = int(round(length * fps))
    times = start + np.arange(n) / fps
    pulse = pulse_at(times, info["beats"], info["strength"])
    starts = np.array([s["start"] for s in info["sections"]])

    # The living picture: its clock runs a little faster on each beat, so the flow surges with the music.
    sky = float(settings.get("life_sky", 0)) / 100.0
    sway = float(settings.get("life_sway", 0)) / 100.0
    shadows = float(settings.get("life_shadows", 0)) / 100.0
    life_beat = float(settings.get("life_beat", 50)) / 100.0
    lives = ([Life(d, fb, sky, sway, shadows, settings.get("wind", "right"), device) for d, fb in zip(sharp, far_below)]
             if (sky or sway or shadows) else [])
    taus = times + life_beat * 0.8 * np.cumsum(pulse) / fps
    flow_period = 4 * info["bar"]             # one slide of the flow map
    slide = 0.10 * sky                        # how far a slide goes, in grid units (2 across)
    life_now = {"tau": 0.0}

    out_dir = Path(folder_paths.get_output_directory()) / "yeufonic"
    out_dir.mkdir(parents=True, exist_ok=True)
    name = f"{spec.get('name') or 'animation'}.mp4"
    dest = out_dir / name
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(fps), "-i", "-",
           *encoder_args(), "-pix_fmt", "yuv420p", "-an", "-movflags", "+faststart", str(dest)]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    bar_progress = comfy.utils.ProgressBar(n)

    def view(shot: dict, t: float, extra_zoom: float = 1.0) -> torch.Tensor:
        """One shot at time t: the picture moved by the camera, with depth (4 channels)."""
        cx, cy, fz = shot["frame"]
        ts = t - shot["start"]
        u = smoothstep((t - shot["start"]) / max(0.5, shot["end"] - shot["start"]))
        ph = shot["index"] * 1.7
        if camera == "still":
            ox = oy = 0.0
            zoom = 0.0
        elif camera == "push":
            ox = reach * 0.4 * math.sin(2 * math.pi * ts / period + ph)
            oy = reach * 0.25 * math.sin(2 * math.pi * ts / (1.6 * period) + ph)
            zoom = 0.10 * motion * u
        elif camera == "orbit":
            ox = reach * math.sin(2 * math.pi * ts / period + ph)
            oy = reach * 0.8 * math.cos(2 * math.pi * ts / period + ph)
            zoom = 0.0
        else:   # drift
            ox = reach * math.sin(2 * math.pi * ts / period + ph)
            oy = reach * 0.6 * math.sin(2 * math.pi * ts / (1.7 * period) + ph * 0.5)
            zoom = 0.04 * motion * u
        z = base_zoom * fz * (1 + zoom) * extra_zoom
        ccx, ccy, z = clamp_frame(cx, cy, z)
        src = sources[shot["picture"]]
        d = src[:, 3:4]
        dd = d[0, 0]
        z_px = z * (1 + 0.10 * parallax * (dd - 0.5))
        gx = (ccx - 0.5) * 2 + xs / z_px - 2 * ox * (0.3 + parallax * dd)
        gy = (ccy - 0.5) * 2 + ys / z_px - 2 * oy * (0.3 + parallax * dd)
        grid = torch.stack([gx, gy], -1)[None]
        if not lives:
            return F.grid_sample(src, grid, mode="bilinear", padding_mode="reflection", align_corners=False)
        life = lives[shot["picture"]]
        tau = life_now["tau"]
        fld = F.grid_sample(life.field(tau, info["bar"]), grid, mode="bilinear", padding_mode="border", align_corners=False)
        flow, swayed, shade = fld[:, 0:2], fld[:, 2:4], fld[:, 4:5]
        base = grid + swayed.permute(0, 2, 3, 1)
        fa = (tau / flow_period) % 1.0
        fb = (fa + 0.5) % 1.0
        wa = 1 - abs(2 * fa - 1)
        f = flow.permute(0, 2, 3, 1) * slide
        still = F.grid_sample(src, base, mode="bilinear", padding_mode="reflection", align_corners=False)
        if slide:
            a = F.grid_sample(src, base - f * (fa - 0.5), mode="bilinear", padding_mode="reflection", align_corners=False)
            b = F.grid_sample(src, base - f * (fb - 0.5), mode="bilinear", padding_mode="reflection", align_corners=False)
            # Only sky is slid, and only sky is pulled in: a sample that lands on something nearer (a chair against
            # the clouds) gives its share back to the picture as it stands, so nothing leaves a ghost behind it.
            fb_ = far_below[shot["picture"]]
            sky_of = lambda x: ((fb_ - x[:, 4:5]) / SKY_RAMP).clamp(0, 1)   # noqa: E731
            w_a = wa * sky_of(a)
            w_b = (1 - wa) * sky_of(b)
            moved = a * w_a + b * w_b + still * (1 - w_a - w_b)
            here = sky_of(still)
            moved = moved * here + still * (1 - here)
        else:
            moved = still
        if shadows:
            moved = torch.cat([moved[:, :3] * (1 - 0.38 * shade), moved[:, 3:]], 1)
        return moved

    try:
        for i in range(n):
            if i % 10 == 0:
                mm.throw_exception_if_processing_interrupted()
            t = float(times[i])
            p = float(pulse[i])
            life_now["tau"] = float(taus[i])
            k = shot_at(shots, t)
            beat_zoom = 1 + 0.03 * pulse_amt * p
            frame4 = view(shots[k], t, beat_zoom)
            flash = 0.0
            if len(shots) > 1:
                since = t - shots[k]["start"]
                until = (shots[k + 1]["start"] - t) if k + 1 < len(shots) else 1e9
                half = beat_len / 2
                if transition == "fade" and k > 0 and since < half:
                    w_new = 0.5 + 0.5 * since / half
                    frame4 = frame4 * w_new + view(shots[k - 1], t, beat_zoom) * (1 - w_new)
                elif transition == "fade" and until < half:
                    w_new = 0.5 - 0.5 * until / half
                    frame4 = frame4 * (1 - w_new) + view(shots[k + 1], t, beat_zoom) * w_new
                elif transition == "flash" and k > 0 and since < 0.35:
                    flash = 0.7 * math.exp(-since / 0.09)
                elif transition == "zoom":
                    if until < half:
                        frame4 = view(shots[k], t, beat_zoom * (1 + 0.35 * (1 - until / half) ** 2))
                    elif k > 0 and since < half:
                        frame4 = view(shots[k], t, beat_zoom * (1 + 0.35 * (1 - since / half) ** 2))
            frame = frame4[:, :3]
            depth_now = frame4[:, 3:4]

            # elements, in the picture
            if particles or leak:
                d_low = F.interpolate(depth_now, size=(low, low), mode="bilinear", align_corners=False)[0, 0]
                light = torch.zeros(3, low, low, device=device)
                for part in particles:
                    light += part.draw(t, d_low, p, react)
                if leak:
                    last = starts[starts <= t].max() if (starts <= t).any() else 0.0
                    swell = math.exp(-(t - last) / (2 * bar)) * 0.8 + 0.2 * p * react
                    light += light_leak(t, low, low, swell, leak, device)
                light = F.interpolate(light[None], size=(pic_side, pic_side), mode="bilinear", align_corners=False)
                frame = 1 - (1 - frame) * (1 - light.clamp(0, 1))
            frame = frame * (1 + 0.05 * pulse_amt * p) + flash
            if vig is not None:
                frame = frame * vig
            if grain:
                noise = torch.randn(1, 1, pic_side // 2, pic_side // 2, device=device)
                noise = F.interpolate(noise, size=(pic_side, pic_side), mode="bilinear", align_corners=False)
                frame = frame + noise * (grain / 100.0) * 0.06
            frame = frame.clamp(0, 1)

            # the cover: the picture in its box, the text and border over it
            if pic_side != side or bx or by:
                cover = torch.zeros(1, 3, side, side, device=device)
                x0, y0 = int(round(bx * side)), int(round(by * side))
                hh = min(pic_side, side - y0)
                ww = min(pic_side, side - x0)
                cover[..., y0:y0 + hh, x0:x0 + ww] = frame[..., :hh, :ww]
            else:
                cover = frame
            if text is not None:
                cover = cover * (1 - text[1]) + text[0]

            # the frame
            if side == W and side == H:
                canvas = cover
            else:
                if background == "blur":
                    big = max(W, H)
                    bg = F.interpolate(cover, size=(big, big), mode="bilinear", align_corners=False)
                    oy0, ox0 = (big - H) // 2, (big - W) // 2
                    canvas = blur(bg[..., oy0:oy0 + H, ox0:ox0 + W], 24 if not preview else 12) * 0.45
                elif background == "colour":
                    canvas = mean_colour.expand(1, 3, H, W).clone()
                else:
                    canvas = torch.zeros(1, 3, H, W, device=device)
                sy0, sx0 = max(0, -cy0), max(0, -cx0)
                dy0, dx0 = max(0, cy0), max(0, cx0)
                hh = min(side - sy0, H - dy0)
                ww = min(side - sx0, W - dx0)
                canvas[..., dy0:dy0 + hh, dx0:dx0 + ww] = cover[..., sy0:sy0 + hh, sx0:sx0 + ww]
            proc.stdin.write((canvas[0].permute(1, 2, 0) * 255).round().byte().cpu().numpy().tobytes())
            bar_progress.update(1)
        proc.stdin.close()
        err = proc.stderr.read().decode("utf-8", "replace")
        if proc.wait() != 0:
            raise RuntimeError(f"the video encoder failed: {err.strip()[-300:]}")
    except BaseException:
        proc.kill()
        dest.unlink(missing_ok=True)
        raise
    finally:
        if torch.cuda.is_available():
            torch.cuda.empty_cache()
    took = time.time() - started
    log.info("Animated %d frames (%dx%d) in %.1fs", n, W, H, took)
    return {"item": {"filename": name, "subfolder": "yeufonic", "type": "output"}, "start": start, "length": length,
            "bpm": info["bpm"], "beats": int(len(info["beats"])), "shots": len(shots), "seconds": took}


class YeufonicAnimate:
    """Renders a take's cover moving in time with the take, as a video without sound."""

    @classmethod
    def INPUT_TYPES(cls):
        return {"required": {"spec": ("STRING", {"multiline": True, "default": "{}"})}}

    RETURN_TYPES = ()
    FUNCTION = "run"
    OUTPUT_NODE = True
    CATEGORY = "Yeufonic"

    def run(self, spec):
        result = render(json.loads(spec))
        return {"ui": {"videos": [result["item"]], "animation": [json.dumps({k: v for k, v in result.items() if k != "item"})]}}

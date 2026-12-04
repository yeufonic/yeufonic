"""Prototype for #86: a cover set moving in time with its take.

Depth (Depth Anything V2 Small) makes a slight camera move look three-dimensional; the take's beats (from the
audio) and bars and sections (from the score) drive the move.  Rendered on the GPU, encoded with NVENC.
Run in the engine image:  python animate_proto.py --base B --cover C --audio A --abc F --out DIR
"""
import argparse, json, math, re, subprocess, time
from pathlib import Path

import librosa
import numpy as np
import torch
import torch.nn.functional as F
from PIL import Image

FPS = 30
DEV = "cuda" if torch.cuda.is_available() else "cpu"


def rgb_over_black(img: Image.Image) -> np.ndarray:
    a = np.asarray(img.convert("RGBA")).astype(np.float32) / 255
    return a[..., :3] * a[..., 3:4]


def depth_map(img: Image.Image, cache: str) -> np.ndarray:
    from transformers import pipeline
    pipe = pipeline("depth-estimation", model="depth-anything/Depth-Anything-V2-Small-hf", device=0 if DEV == "cuda" else -1,
                    model_kwargs={"cache_dir": cache})
    d = np.asarray(pipe(img.convert("RGB"))["predicted_depth"].squeeze().float().cpu().numpy())
    d = (d - d.min()) / max(1e-6, d.max() - d.min())            # 1 is near
    return d


def score_timing(abc: str):
    """Tempo, beats per bar and each section's first bar, from the score."""
    bpm = int(re.search(r"^Q:\s*1/4\s*=\s*(\d+)", abc, re.M).group(1))
    num, den = map(int, re.search(r"^M:\s*(\d+)/(\d+)", abc, re.M).group(1, 2))
    sections, bar = [], 0
    voice = None
    for line in abc.splitlines():
        if line.startswith("%"):
            sections.append((line[1:].strip(), bar))
        elif line.startswith("V:"):
            voice = line[2:].split()[0]
        elif voice == "Vocal" and "|" in line and not line.startswith(("X:", "M:", "L:", "Q:", "K:", "T:")):
            bar += line.count("|")
    beat = 60 / bpm * (4 / den)
    return bpm, num, beat * num, sections, bar


def beat_track(audio: str, sr=22050):
    y, sr = librosa.load(audio, sr=sr, mono=True)
    onset = librosa.onset.onset_strength(y=y, sr=sr)
    tempo, frames = librosa.beat.beat_track(onset_envelope=onset, sr=sr, units="frames")
    times = librosa.frames_to_time(frames, sr=sr)
    strength = onset[frames] / max(1e-6, np.percentile(onset[frames], 90))
    rms = librosa.feature.rms(y=y)[0]
    return y, sr, times, np.clip(strength, 0, 1.5), rms, librosa.frames_to_time(np.arange(len(rms)), sr=sr)


def pulse_curve(t: np.ndarray, beats: np.ndarray, strength: np.ndarray, decay=0.22, attack=0.03):
    p = np.zeros_like(t)
    for tb, s in zip(beats, strength):
        dt = t - tb
        rise = np.clip((dt + attack) / attack, 0, 1)
        p = np.maximum(p, s * np.where(dt < 0, rise * (dt > -attack), np.exp(-np.maximum(dt, 0) / decay)))
    return p


def smooth(x):
    return x * x * (3 - 2 * x)


def camera(t, total, bar, section_starts, pulse, intensity=1.0):
    """Zoom, x and y offset (in picture fractions) per frame."""
    zoom = np.empty_like(t); ox = np.empty_like(t); oy = np.empty_like(t)
    starts = sorted(set(section_starts + [total]))
    for i, ti in enumerate(t):
        k = max(j for j, s in enumerate(starts[:-1]) if s <= ti) if ti >= starts[0] else 0
        s0, s1 = starts[k], starts[k + 1]
        u = smooth(np.clip((ti - s0) / max(1e-3, s1 - s0), 0, 1))
        # each section a different slow move: a push in, then drifts left/right and up
        direction = [(0.0, 0.0), (1.0, -0.4), (-1.0, 0.3), (0.6, 0.6)][k % 4]
        zoom[i] = 1.08 + 0.06 * u
        # a sway of one cycle every two bars
        sway = math.sin(2 * math.pi * ti / (2 * bar))
        ox[i] = intensity * (0.025 * direction[0] * (u - 0.5) + 0.010 * sway)
        oy[i] = intensity * (0.025 * direction[1] * (u - 0.5) + 0.006 * math.cos(2 * math.pi * ti / (4 * bar)))
    zoom = zoom + intensity * 0.035 * pulse
    return zoom, ox, oy


def make_grid(h, w, depth_t, zoom, ox, oy, depth_push):
    ys, xs = torch.meshgrid(torch.linspace(-1, 1, h, device=DEV), torch.linspace(-1, 1, w, device=DEV), indexing="ij")
    d = depth_t
    # nearer things move further and grow more: parallax
    z = zoom * (1 + depth_push * (d - 0.5))
    gx = xs / z - 2 * ox * (0.3 + d)
    gy = ys / z - 2 * oy * (0.3 + d)
    return torch.stack([gx, gy], -1)[None]


def blur(img, k):
    small = F.interpolate(img, scale_factor=1 / k, mode="area")
    small = F.avg_pool2d(F.pad(small, (2, 2, 2, 2), mode="replicate"), 5, 1)
    return F.interpolate(small, size=img.shape[-2:], mode="bilinear", align_corners=False)


def encode(path, w, h, audio, start, length, fade_in, fade_out):
    af = []
    if fade_in: af.append(f"afade=t=in:d={fade_in}")
    if fade_out: af.append(f"afade=t=out:st={max(0, length - fade_out):.3f}:d={fade_out}")
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", str(FPS),
           "-i", "-", "-ss", f"{start:.3f}", "-t", f"{length:.3f}", "-i", audio, "-map", "0:v", "-map", "1:a",
           "-c:v", "h264_nvenc", "-preset", "p5", "-cq", "21", "-pix_fmt", "yuv420p",
           *(["-af", ",".join(af)] if af else []), "-c:a", "aac", "-b:a", "192k", "-shortest",
           "-movflags", "+faststart", str(path)]
    return subprocess.Popen(cmd, stdin=subprocess.PIPE)


def render(name, out, base, text_rgb, text_a, depth, audio, t0, t1, bar, sections, beats, strength, vertical,
           intensity, fade_in=0.0, fade_out=0.0, song_len=None):
    size = 1080
    W, H = (1080, 1920) if vertical else (size, size)
    src = torch.from_numpy(base).permute(2, 0, 1)[None].to(DEV)
    src = F.interpolate(src, size=(size, size), mode="bicubic", align_corners=False).clamp(0, 1)
    dep = torch.from_numpy(depth)[None, None].float().to(DEV)
    dep = F.interpolate(dep, size=(size, size), mode="bilinear", align_corners=False)
    dep = blur(dep, 8)[0, 0]
    trgb = F.interpolate(torch.from_numpy(text_rgb).permute(2, 0, 1)[None].to(DEV), size=(size, size), mode="bicubic").clamp(0, 1)
    ta = F.interpolate(torch.from_numpy(text_a)[None, None].to(DEV), size=(size, size), mode="bilinear").clamp(0, 1)
    n = int(round((t1 - t0) * FPS))
    t = t0 + np.arange(n) / FPS
    pulse = pulse_curve(t, beats, strength)
    zoom, ox, oy = camera(t, song_len or t1, bar, [s for _, s in sections], pulse, intensity)
    proc = encode(out / f"{name}.mp4", W, H, audio, t0, t1 - t0, fade_in, fade_out)
    started = time.time()
    for i in range(n):
        grid = make_grid(size, size, dep, float(zoom[i]), float(ox[i]), float(oy[i]), 0.10 * intensity)
        frame = F.grid_sample(src, grid, mode="bilinear", padding_mode="reflection", align_corners=False)
        frame = frame * (1 - ta) + trgb * ta
        # a little light on the beat
        frame = (frame * (1 + 0.06 * intensity * float(pulse[i]))).clamp(0, 1)
        if vertical:
            bg = F.interpolate(frame, size=(H, H), mode="bilinear", align_corners=False)[..., (H - W) // 2:(H - W) // 2 + W]
            bg = blur(bg, 24) * 0.45
            y0 = (H - size) // 2
            bg[..., y0:y0 + size, :] = frame
            frame = bg
        proc.stdin.write((frame[0].permute(1, 2, 0) * 255).byte().cpu().numpy().tobytes())
    proc.stdin.close(); proc.wait()
    took = time.time() - started
    print(f"{name}: {n} frames in {took:.1f}s ({n / took:.0f} fps)")


def loudest_window(rms, rt, length, bar, first):
    best, at = -1, 0.0
    for s in np.arange(first, rt[-1] - length, bar):
        m = (rt >= s) & (rt < s + length)
        v = float(np.mean(rms[m]))
        if v > best: best, at = v, float(s)
    return at


def main():
    ap = argparse.ArgumentParser()
    for a in ("base", "cover", "audio", "abc", "out", "cache"):
        ap.add_argument("--" + a, required=True)
    ap.add_argument("--intensity", type=float, default=1.0)
    ap.add_argument("--clip", type=float, default=30.0)
    args = ap.parse_args()
    out = Path(args.out); out.mkdir(parents=True, exist_ok=True)

    t = time.time()
    base_img = Image.open(args.base)
    base = rgb_over_black(base_img)
    cover = rgb_over_black(Image.open(args.cover))
    # the text as the studio drew it: what the cover has that the clean picture does not
    diff = np.abs(cover - base).max(-1)
    text_a = np.clip((diff - 0.03) / 0.12, 0, 1).astype(np.float32)
    depth = depth_map(base_img, args.cache)
    Image.fromarray((depth * 255).astype(np.uint8)).save(out / "depth.png")
    print(f"depth {time.time() - t:.1f}s")

    bpm, per_bar, bar, sections, bars = score_timing(Path(args.abc).read_text())
    y, sr, beats, strength, rms, rt = beat_track(args.audio)
    total = len(y) / sr
    sections = [(nm, b * bar) for nm, b in sections]
    print(f"score {bpm} bpm, {per_bar} beats a bar ({bar:.3f}s), {bars} bars = {bars * bar:.1f}s; audio {total:.1f}s; "
          f"{len(beats)} beats found; sections {[(nm, round(s, 1)) for nm, s in sections]}")
    json.dump({"beats": beats.tolist(), "sections": sections}, open(out / "timing.json", "w"))

    render("square-full", out, base, cover, text_a, depth, args.audio, 0.0, total, bar, sections, beats, strength,
           False, args.intensity)
    render("vertical-full", out, base, cover, text_a, depth, args.audio, 0.0, total, bar, sections, beats, strength,
           True, args.intensity)
    first = sections[1][1] if len(sections) > 1 else 0.0
    start = loudest_window(rms, rt, args.clip, bar, first)
    print(f"clip from {start:.1f}s")
    render("vertical-clip", out, base, cover, text_a, depth, args.audio, start, start + args.clip, bar, sections, beats,
           strength, True, args.intensity, fade_in=0.3, fade_out=1.5, song_len=total)


if __name__ == "__main__":
    main()

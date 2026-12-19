"""Yeufonic: frames from a video model saved as a clip, with its last frame (#86).

YeufonicSaveClip takes the frames LTX-2.5 decoded and writes them as an mp4 (no sound) and the last frame as a PNG,
so the app can start the next stretch of the song from where this one ended.
"""
from __future__ import annotations

import logging
import re
import subprocess
from pathlib import Path

import numpy as np
import torch
from PIL import Image

import folder_paths

log = logging.getLogger(__name__)
_CLIP_ENCODER: dict[str, list[str]] = {}
_SAFE_NAME_RE = re.compile(r"^[A-Za-z0-9._-]{1,120}$")


def _clip_encoder_args() -> list[str]:
    """High-quality intermediate clip encoder (NVENC when reachable, else libx264), without depending on animate.py's
    librosa/transformers imports so WITH_TRAINER=0 builds still work."""
    if "args" not in _CLIP_ENCODER:
        try:
            subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "color=s=256x256:d=0.2", "-c:v", "h264_nvenc",
                            "-f", "null", "-"], check=True, capture_output=True, timeout=30)
            _CLIP_ENCODER["args"] = ["-c:v", "h264_nvenc", "-preset", "p5", "-cq", "16"]
        except Exception:  # noqa: BLE001
            log.warning("NVENC is not available to the engine; encoding video clips with libx264")
            _CLIP_ENCODER["args"] = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "16"]
    return _CLIP_ENCODER["args"]


def _cond_dir() -> Path:
    d = Path(folder_paths.get_output_directory()) / "yeufonic" / "cond"
    d.mkdir(parents=True, exist_ok=True)
    return d


def _to_cpu(obj):
    if isinstance(obj, torch.Tensor):
        return obj.detach().cpu()
    if isinstance(obj, dict):
        return {k: _to_cpu(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [_to_cpu(v) for v in obj]
    if isinstance(obj, tuple):
        return tuple(_to_cpu(v) for v in obj)
    return obj


class YeufonicSaveCond:
    """Save an encoded ComfyUI CONDITIONING tensor list to disk so all shot prompts can be batch-encoded once with
    Gemma 4 12B upfront and loaded without reloading the 14.6 GB text encoder on every LTX shot."""
    @classmethod
    def INPUT_TYPES(cls):
        return {"required": {"conditioning": ("CONDITIONING",), "name": ("STRING", {"default": "cond"})}}

    RETURN_TYPES = ()
    FUNCTION = "run"
    OUTPUT_NODE = True
    CATEGORY = "Yeufonic"

    def run(self, conditioning, name):
        if not _SAFE_NAME_RE.match(name or ""):
            raise ValueError(f"invalid conditioning cache name: {name!r}")
        dest = _cond_dir() / f"{name}.pt"
        tmp = dest.with_suffix(".pt.tmp")
        torch.save(_to_cpu(conditioning), tmp)
        tmp.replace(dest)
        return {"ui": {"cond": [name]}}


class YeufonicLoadCond:
    """Load a pre-encoded ComfyUI CONDITIONING tensor list saved by YeufonicSaveCond."""
    @classmethod
    def INPUT_TYPES(cls):
        return {"required": {"name": ("STRING", {"default": "cond"})}}

    RETURN_TYPES = ("CONDITIONING",)
    FUNCTION = "run"
    CATEGORY = "Yeufonic"

    def run(self, name):
        if not _SAFE_NAME_RE.match(name or ""):
            raise ValueError(f"invalid conditioning cache name: {name!r}")
        src = _cond_dir() / f"{name}.pt"
        if not src.is_file():
            raise FileNotFoundError(f"cached conditioning not found: {src.name}")
        return (torch.load(src, map_location="cpu", weights_only=False),)


class YeufonicSaveClip:
    @classmethod
    def INPUT_TYPES(cls):
        return {"required": {"images": ("IMAGE",), "fps": ("FLOAT", {"default": 24.0}),
                             "name": ("STRING", {"default": "clip"})}}

    RETURN_TYPES = ()
    FUNCTION = "run"
    OUTPUT_NODE = True
    CATEGORY = "Yeufonic"

    def run(self, images, fps, name):
        out_dir = Path(folder_paths.get_output_directory()) / "yeufonic"
        out_dir.mkdir(parents=True, exist_ok=True)
        frames = (images.clamp(0, 1) * 255).round().byte().cpu().numpy()
        n, h, w = frames.shape[:3]
        video = out_dir / f"{name}.mp4"
        proc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}",
                                 "-r", str(fps), "-i", "-", *_clip_encoder_args(), "-pix_fmt", "yuv420p", "-an", str(video)],
                                stdin=subprocess.PIPE, stderr=subprocess.PIPE)
        _, err = proc.communicate(np.ascontiguousarray(frames).tobytes())
        if proc.returncode:
            raise RuntimeError(f"could not encode the clip: {err.decode(errors='replace')[-300:]}")
        last = out_dir / f"{name}-last.png"
        Image.fromarray(frames[-1]).save(last)
        return {"ui": {"videos": [{"filename": video.name, "subfolder": "yeufonic", "type": "output"}],
                       "images": [{"filename": last.name, "subfolder": "yeufonic", "type": "output"}],
                       "clip": [f"{n}"]}}

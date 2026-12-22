"""Yeufonic: frames from a video model saved as a clip, with its last frame (#86).

YeufonicSaveClip takes the frames LTX-2.5 decoded and writes them as an mp4 (no sound) and the last frame as a PNG,
so the app can start the next stretch of the song from where this one ended.
"""
from __future__ import annotations

import contextlib
import logging
import os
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
    if os.name == "posix":
        with contextlib.suppress(OSError):
            os.chmod(d.parent, 0o777)
        with contextlib.suppress(OSError):
            os.chmod(d, 0o777)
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
        if os.name == "posix":
            with contextlib.suppress(OSError):
                os.chmod(tmp, 0o666)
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


class YeufonicSaveLatent:
    """Save Stage-1 LTX video + audio LATENT dicts to the output folder so a completed Draft can be upgraded to
    High Quality (Stage 2 only) with a 1-to-1 match and no repeated Stage-1 compute."""
    @classmethod
    def INPUT_TYPES(cls):
        return {"required": {
            "video_latent": ("LATENT",),
            "audio_latent": ("LATENT",),
            "name": ("STRING", {"default": "latent"}),
        }}

    RETURN_TYPES = ()
    FUNCTION = "run"
    OUTPUT_NODE = True
    CATEGORY = "Yeufonic"

    def run(self, video_latent, audio_latent, name):
        if not _SAFE_NAME_RE.match(name or ""):
            raise ValueError(f"invalid latent cache name: {name!r}")
        out_dir = Path(folder_paths.get_output_directory()) / "yeufonic"
        out_dir.mkdir(parents=True, exist_ok=True)
        fname = name if name.endswith(".pt") else f"{name}.pt"
        dest = out_dir / fname
        tmp = dest.with_suffix(".pt.tmp")
        torch.save({"video": _to_cpu(video_latent), "audio": _to_cpu(audio_latent)}, tmp)
        if os.name == "posix":
            with contextlib.suppress(OSError):
                os.chmod(tmp, 0o666)
        tmp.replace(dest)
        return {"ui": {"latents": [{"filename": dest.name, "subfolder": "yeufonic", "type": "output"}]}}


class YeufonicLoadLatent:
    """Load Stage-1 LTX video + audio LATENT dicts uploaded to the ComfyUI input folder for Stage-2 HQ upgrade."""
    @classmethod
    def INPUT_TYPES(cls):
        return {"required": {"name": ("STRING", {"default": "latent.pt"})}}

    RETURN_TYPES = ("LATENT", "LATENT")
    RETURN_NAMES = ("video_latent", "audio_latent")
    FUNCTION = "run"
    CATEGORY = "Yeufonic"

    def run(self, name):
        if not _SAFE_NAME_RE.match(name or "") or ".." in name:
            raise ValueError(f"invalid latent file name: {name!r}")
        in_dir = Path(folder_paths.get_input_directory())
        src = in_dir / name
        if not src.is_file() and not name.endswith(".pt"):
            src = in_dir / f"{name}.pt"
        if not src.is_file():
            raise FileNotFoundError(f"cached latent not found: {src.name}")
        payload = torch.load(src, map_location="cpu", weights_only=False)
        if not isinstance(payload, dict) or "video" not in payload or "audio" not in payload:
            raise ValueError(f"malformed latent file: {src.name}")
        return (payload["video"], payload["audio"])


class YeufonicLoadClipFrames:
    """Load a short multi-frame clip tail uploaded to ComfyUI's input folder as an IMAGE batch [N, H, W, 3].
    Passing the last 9 frames (1 + 8, two causal VAE latent chunks = 0.375 s) of the preceding shot into
    LTXVImgToVideoInplace carries exact 3D velocity and motion direction across chained holds so moving
    vehicles and camera pans continue forward instead of reversing from a single static frame."""
    @classmethod
    def INPUT_TYPES(cls):
        return {"required": {"name": ("STRING", {"default": "tail.mp4"})}}

    RETURN_TYPES = ("IMAGE",)
    RETURN_NAMES = ("images",)
    FUNCTION = "run"
    CATEGORY = "Yeufonic"

    def run(self, name):
        if not _SAFE_NAME_RE.match(name or "") or ".." in name:
            raise ValueError(f"invalid clip tail file name: {name!r}")
        src = Path(folder_paths.get_input_directory()) / name
        if not src.is_file():
            raise FileNotFoundError(f"clip tail not found: {src.name}")
        probe = subprocess.run(
            ["ffprobe", "-v", "error", "-select_streams", "v:0",
             "-show_entries", "stream=width,height", "-of", "csv=p=0:s=x", str(src)],
            capture_output=True, text=True, timeout=30, check=True,
        )
        wh = probe.stdout.strip().splitlines()[0].split("x")
        w, h = int(wh[0]), int(wh[1])
        dec = subprocess.run(
            ["ffmpeg", "-v", "error", "-i", str(src), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
            capture_output=True, timeout=60, check=True,
        )
        frame_bytes = w * h * 3
        n = len(dec.stdout) // frame_bytes
        if n <= 0:
            raise RuntimeError(f"decoded zero frames from {src.name}")
        arr = np.frombuffer(dec.stdout[:n * frame_bytes], dtype=np.uint8).reshape(n, h, w, 3).copy()
        return (torch.from_numpy(arr).float() / 255.0,)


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
        if os.name == "posix":
            for p in (video, last):
                with contextlib.suppress(OSError):
                    os.chmod(p, 0o666)
        return {"ui": {"videos": [{"filename": video.name, "subfolder": "yeufonic", "type": "output"}],
                       "images": [{"filename": last.name, "subfolder": "yeufonic", "type": "output"}],
                       "clip": [f"{n}"]}}

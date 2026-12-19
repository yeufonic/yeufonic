"""Yeufonic: frames from a video model saved as a clip, with its last frame (#86).

YeufonicSaveClip takes the frames LTX-2.5 decoded and writes them as an mp4 (no sound) and the last frame as a PNG,
so the app can start the next stretch of the song from where this one ended.
"""
from __future__ import annotations

import subprocess
from pathlib import Path

import numpy as np
from PIL import Image

import folder_paths

from .animate import encoder_args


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
                                 "-r", str(fps), "-i", "-", *encoder_args(), "-pix_fmt", "yuv420p", "-an", str(video)],
                                stdin=subprocess.PIPE, stderr=subprocess.PIPE)
        _, err = proc.communicate(np.ascontiguousarray(frames).tobytes())
        if proc.returncode:
            raise RuntimeError(f"could not encode the clip: {err.decode(errors='replace')[-300:]}")
        last = out_dir / f"{name}-last.png"
        Image.fromarray(frames[-1]).save(last)
        return {"ui": {"videos": [{"filename": video.name, "subfolder": "yeufonic", "type": "output"}],
                       "images": [{"filename": last.name, "subfolder": "yeufonic", "type": "output"}],
                       "clip": [f"{n}"]}}

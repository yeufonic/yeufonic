"""Stem separation on the GPU, with Demucs or RoFormer, as a node.

The app separates a song's vocal (for stems, and for each song of a corpus) with the demucs
command or RoFormer on the CPU when the GPU is off or busy.  The engine already has
CUDA/MPS PyTorch and a queue that runs one job at a time, so a separation here waits for a
render instead of competing with it, and shows in the queue like any other job.

Supports both classic Demucs models (htdemucs, htdemucs_ft, htdemucs_6s) and RoFormer
models (bs_roformer, roformer_karaoke, roformer_4s, roformer_6s).
"""
from __future__ import annotations

import contextlib
from pathlib import Path

import torch

# What the node can run, and the stems each model has.  htdemucs_ft is a bag of four models.
MODELS = (
    "htdemucs",
    "htdemucs_ft",
    "htdemucs_6s",
    "bs_roformer",
    "roformer_karaoke",
    "roformer_4s",
    "roformer_6s",
)
STEMS = ("vocals", "drums", "bass", "other", "guitar", "piano")
OUTPUTS = STEMS + ("instruments", "backing_vocals")

_CACHE: dict = {}


def _weights_dir() -> str:
    import folder_paths

    return str(Path(folder_paths.models_dir) / "demucs")


def _roformer_dirs() -> tuple[list[Path], Path]:
    import folder_paths

    models_root = Path(folder_paths.models_dir)
    dl_dir = models_root / "roformer"
    return [dl_dir, models_root], dl_dir


@contextlib.contextmanager
def _hub_in(directory: str):
    """demucs 4.1 looks a model up on the Hugging Face hub first and falls back to torch.hub; keep what
    either fetches with the engine's models, so it is found again after the engine is rebuilt."""
    before = torch.hub.get_dir()
    torch.hub.set_dir(directory)
    constants = None
    cache = None
    try:
        from huggingface_hub import constants

        cache = constants.HF_HUB_CACHE
        constants.HF_HUB_CACHE = str(Path(directory) / "hub")
    except Exception:  # noqa: BLE001
        constants = None
    try:
        yield
    finally:
        torch.hub.set_dir(before)
        if constants is not None:
            constants.HF_HUB_CACHE = cache


def load(name: str):
    """The model, on the CPU, kept between jobs: it is small and loading it is the slow part."""
    if name not in _CACHE:
        from demucs.pretrained import get_model

        with _hub_in(_weights_dir()):
            model = get_model(name)
        from .perms import open_up

        open_up(_weights_dir())    # fetched here, as root: leave it deletable by whoever owns the models folder
        model.eval()
        _CACHE.clear()
        _CACHE[name] = model
    return _CACHE[name]


def clear_cache() -> None:
    """Release any cached Demucs or RoFormer model from CPU RAM."""
    _CACHE.clear()
    try:
        from . import roformer

        roformer.clear_cache()
    except Exception:  # noqa: BLE001
        pass


def silence(rate: int, channels: int = 2) -> dict:
    """What an output the model has no stem for carries, so nothing downstream gets a None."""
    return {"waveform": torch.zeros(1, channels, 1), "sample_rate": rate}


def _prevent_clip(wave: torch.Tensor) -> torch.Tensor:
    peak = float(wave.abs().max().item()) if wave.numel() else 0.0
    if peak > 0.999:
        wave = wave * (0.999 / peak)
    return wave


def bag_for(model, wanted):
    """The bag with only the models that have a say in the sources wanted (app/demucs_some.py has the same): htdemucs_ft is
    four, each the only one heard in one source.  What it gives for the other sources means nothing."""
    from demucs.apply import BagOfModels

    if not isinstance(model, BagOfModels):
        return model
    wanted = [i for i, source in enumerate(model.sources) if source in wanted]
    keep = [n for n, weights in enumerate(model.weights) if any(weights[i] for i in wanted)]
    if not keep or len(keep) == len(model.models):
        return model
    weights = [list(model.weights[n]) for n in keep]
    for i in range(len(model.sources)):
        if not any(row[i] for row in weights):
            weights[0][i] = 1.0                    # demucs divides by the sum
    return BagOfModels([model.models[n] for n in keep], weights)


def _separate_demucs(wave: torch.Tensor, rate: int, name: str, shifts: int, overlap: float, device,
                     on_progress=None, only: list[str] | None = None) -> tuple[dict, int]:
    """`wave` is (channels, samples).  Returns {stem: (channels, samples)} at the model's rate,
    with an "instruments" stem that is everything but the vocal.  `only`: the sources wanted, where not all are."""
    from demucs.apply import apply_model
    from demucs.audio import convert_audio, prevent_clip

    model = bag_for(load(name), only) if only else load(name)
    wav = convert_audio(wave.float(), rate, model.samplerate, model.audio_channels)
    ref = wav.mean(0)
    wav = wav - ref.mean()
    spread = ref.std().clamp_min(1e-8)
    wav = wav / spread

    models = len(model.models) if hasattr(model, "models") else 1
    steps = max(1, models * max(1, shifts))
    length = wav.shape[-1]

    def callback(info: dict) -> None:
        import comfy.model_management

        comfy.model_management.throw_exception_if_processing_interrupted()
        if on_progress and info.get("state") == "end":
            done = (info["model_idx_in_bag"] * max(1, shifts) + info["shift_idx"]) * length + info["segment_offset"]
            on_progress(min(1.0, done / (steps * length)))

    model.to(device)
    try:
        with torch.no_grad():
            sources = apply_model(model, wav[None].to(device), device=device, shifts=shifts, split=True,
                                  overlap=overlap, progress=False, num_workers=0, callback=callback)[0]
    finally:
        model.to("cpu")
        if torch.cuda.is_available():
            torch.cuda.empty_cache()
    sources = (sources.cpu() * spread + ref.mean()).float()

    out = {stem: sources[i] for i, stem in enumerate(model.sources)}
    out["instruments"] = sum(t for stem, t in out.items() if stem != "vocals")
    return {stem: prevent_clip(t, mode="rescale") for stem, t in out.items()}, model.samplerate


def _separate_roformer(wave: torch.Tensor, rate: int, name: str, shifts: int, overlap: float, device,
                       on_progress=None) -> tuple[dict, int]:
    import comfy.model_management
    from . import roformer
    from .perms import open_up

    search_dirs, dl_dir = _roformer_dirs()
    check_cancel = comfy.model_management.throw_exception_if_processing_interrupted
    bs_ckpt = roformer.ensure_checkpoint("bs_roformer", search_dirs, dl_dir)
    open_up(str(dl_dir))

    two_stage = name in ("roformer_karaoke", "roformer_4s", "roformer_6s")
    s1_scale = 0.55 if two_stage else 1.0
    vocals, instruments, sr = roformer.separate_target(
        wave,
        rate,
        "bs_roformer",
        bs_ckpt,
        device=device,
        on_progress=(lambda f: on_progress(f * s1_scale)) if on_progress else None,
        check_cancelled=check_cancel,
    )
    out: dict[str, torch.Tensor] = {
        "vocals": _prevent_clip(vocals),
        "instruments": _prevent_clip(instruments),
    }

    if name == "roformer_karaoke":
        mel_ckpt = roformer.ensure_checkpoint("mel_band_karaoke", search_dirs, dl_dir)
        open_up(str(dl_dir))
        lead_vocals, backing_vocals, _ = roformer.separate_target(
            vocals,
            sr,
            "mel_band_karaoke",
            mel_ckpt,
            device=device,
            on_progress=(lambda f: on_progress(s1_scale + (1.0 - s1_scale) * f)) if on_progress else None,
            check_cancelled=check_cancel,
        )
        out["vocals"] = _prevent_clip(lead_vocals)
        out["backing_vocals"] = _prevent_clip(backing_vocals)
        out["instruments"] = _prevent_clip(instruments + backing_vocals)
    elif name in ("roformer_4s", "roformer_6s"):
        demucs_name = "htdemucs_6s" if name == "roformer_6s" else "htdemucs"
        sub, _ = _separate_demucs(
            instruments,
            sr,
            demucs_name,
            shifts,
            overlap,
            device,
            on_progress=(lambda f: on_progress(s1_scale + (1.0 - s1_scale) * f)) if on_progress else None,
        )
        for stem in ("drums", "bass", "other", "guitar", "piano"):
            if stem in sub:
                out[stem] = sub[stem]

    return out, sr


def separate(wave: torch.Tensor, rate: int, name: str, shifts: int, overlap: float, device, on_progress=None,
             only: list[str] | None = None) -> tuple[dict, int]:
    if name in ("bs_roformer", "roformer_karaoke", "roformer_4s", "roformer_6s"):
        return _separate_roformer(wave, rate, name, shifts, overlap, device, on_progress=on_progress)
    return _separate_demucs(wave, rate, name, shifts, overlap, device, on_progress=on_progress, only=only)


class Yue2Separate:
    """Splits a recording into its vocal and instruments, or into drums, bass and the rest,
    on the GPU.  Outputs a stem the model does not have as a moment of silence."""

    CATEGORY = "audio"
    RETURN_TYPES = ("AUDIO",) * len(OUTPUTS)
    RETURN_NAMES = OUTPUTS
    FUNCTION = "execute"

    @classmethod
    def INPUT_TYPES(cls):
        return {"required": {
            "audio": ("AUDIO",),
            "model": (list(MODELS), {"default": "htdemucs",
                                     "tooltip": "Demucs (htdemucs, htdemucs_ft, htdemucs_6s) or RoFormer (bs_roformer, roformer_karaoke, roformer_4s, roformer_6s)."}),
            "shifts": ("INT", {"default": 1, "min": 0, "max": 5, "tooltip": "Random shifts averaged: more is slower and a little cleaner; 0 gives the same result every time."}),
            "overlap": ("FLOAT", {"default": 0.25, "min": 0.05, "max": 0.5, "step": 0.05,
                                  "tooltip": "How much neighbouring segments overlap."}),
        }, "optional": {
            "only": ("STRING", {"default": "", "tooltip": "The sources wanted, with commas between (vocals, drums, bass, other): "
                                                          "htdemucs_ft then runs only their models. Empty for all. The other outputs mean nothing."}),
        }}

    def execute(self, audio, model, shifts, overlap, only=""):
        import comfy.model_management
        import comfy.utils

        wave = audio["waveform"][0]
        bar = comfy.utils.ProgressBar(100)
        stems, rate = separate(wave, audio["sample_rate"], model, int(shifts), float(overlap),
                               comfy.model_management.get_torch_device(),
                               on_progress=lambda frac: bar.update_absolute(int(frac * 100), 100),
                               only=[s.strip() for s in only.split(",") if s.strip()])
        bar.update_absolute(100, 100)
        return tuple({"waveform": stems[name][None], "sample_rate": rate} if name in stems else silence(rate)
                     for name in OUTPUTS)

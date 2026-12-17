"""Pure-PyTorch BS-RoFormer and Mel-Band RoFormer vocal/karaoke separation.

Adapted from lucidrains/BS-RoFormer and ZFTurbo/Music-Source-Separation-Training
(MIT License) with zero extra dependencies beyond torch, einops, and numpy
(all already present in every Yeufonic install).

Supported checkpoints (downloaded on first use into models/roformer, or reused
directly from models/voice/assets/pymss/vocal/vocal_extraction when Recorded
Voices is already installed):

- ``bs_roformer``: ``model_bs_roformer_ep_317_sdr_12.9755.ckpt`` (639 MB)
  Clean separation into Vocals and Instruments.
- ``mel_band_karaoke``: ``mel_band_roformer_karaoke_aufr33_viperx_sdr_10.1956.ckpt`` (913 MB)
  Splits vocals into Lead Vocals and Backing Vocals so karaoke backing tracks
  can keep backing vocals while removing the lead singer.
"""
from __future__ import annotations

import hashlib
import logging
import os
import threading
import urllib.request
from pathlib import Path
from typing import Callable

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F
from einops import pack, rearrange, repeat, unpack

log = logging.getLogger("yue2.roformer")

SAMPLE_RATE = 44100

BS_FREQS_PER_BANDS = (
    2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2,
    4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4,
    12, 12, 12, 12, 12, 12, 12, 12,
    24, 24, 24, 24, 24, 24, 24, 24,
    48, 48, 48, 48, 48, 48, 48, 48,
    128, 129,
)

CHECKPOINTS: dict[str, dict] = {
    "bs_roformer": {
        "filename": "model_bs_roformer_ep_317_sdr_12.9755.ckpt",
        "sha256": "5b84f37e8d444c8cb30c79d77f613a41c05868ff9c9ac6c7049c00aefae115aa",
        "size_mb": 610,
        "label": "BS-RoFormer",
        "arch": "bs",
        "chunk_size": 352800,
        "num_overlap": 2,
        "urls": (
            "https://huggingface.co/pshields/yeufonic-voice-models/resolve/main/pymss/vocal/vocal_extraction/model_bs_roformer_ep_317_sdr_12.9755.ckpt",
            "https://github.com/TRvlvr/model_repo/releases/download/all_public_uvr_models/model_bs_roformer_ep_317_sdr_12.9755.ckpt",
            "https://huggingface.co/baicai1145/pymss/resolve/main/vocal/vocal_extraction/model_bs_roformer_ep_317_sdr_12.9755.ckpt",
        ),
    },
    "mel_band_karaoke": {
        "filename": "mel_band_roformer_karaoke_aufr33_viperx_sdr_10.1956.ckpt",
        "sha256": "1de20d459332fe8869aeb01327a31df0032262706e1365114e852dc271779813",
        "size_mb": 871,
        "label": "Mel-Band RoFormer Karaoke",
        "arch": "mel_band",
        "chunk_size": 352800,
        "num_overlap": 2,
        "urls": (
            "https://huggingface.co/pshields/yeufonic-voice-models/resolve/main/roformer/mel_band_roformer_karaoke_aufr33_viperx_sdr_10.1956.ckpt",
            "https://github.com/TRvlvr/model_repo/releases/download/all_public_uvr_models/mel_band_roformer_karaoke_aufr33_viperx_sdr_10.1956.ckpt",
        ),
    },
}

_DOWNLOAD_LOCK = threading.Lock()
_MODEL_CACHE: dict[str, nn.Module] = {}


# ------------------------------------------------------------------ building blocks


def _rotate_half(x: torch.Tensor) -> torch.Tensor:
    x = rearrange(x, "... (d r) -> ... d r", r=2)
    x1, x2 = x.unbind(dim=-1)
    x = torch.stack((-x2, x1), dim=-1)
    return rearrange(x, "... d r -> ... (d r)")


class RotaryEmbedding(nn.Module):
    """Interleaved 1D rotary embedding matching rotary-embedding-torch."""

    def __init__(self, dim: int, theta: float = 10000.0) -> None:
        super().__init__()
        freqs = 1.0 / (theta ** (torch.arange(0, dim, 2)[: (dim // 2)].float() / dim))
        self.register_buffer("freqs", freqs, persistent=True)

    def rotate_queries_or_keys(self, t: torch.Tensor) -> torch.Tensor:
        seq_len = t.shape[-2]
        positions = torch.arange(seq_len, device=t.device, dtype=self.freqs.dtype)
        freqs = torch.einsum("..., f -> ... f", positions, self.freqs)
        freqs = repeat(freqs, "... n -> ... (n r)", r=2)
        rot_dim = freqs.shape[-1]
        t_rot, t_pass = t[..., :rot_dim], t[..., rot_dim:]
        cos = freqs.cos().to(t.dtype)
        sin = freqs.sin().to(t.dtype)
        t_rot = (t_rot * cos) + (_rotate_half(t_rot) * sin)
        if t_pass.shape[-1] == 0:
            return t_rot
        return torch.cat((t_rot, t_pass), dim=-1)


class RMSNorm(nn.Module):
    def __init__(self, dim: int) -> None:
        super().__init__()
        self.scale = dim ** 0.5
        self.gamma = nn.Parameter(torch.ones(dim))

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return F.normalize(x, dim=-1) * self.scale * self.gamma


class FeedForward(nn.Module):
    def __init__(self, dim: int, mult: int = 4, dropout: float = 0.0) -> None:
        super().__init__()
        dim_inner = int(dim * mult)
        self.net = nn.Sequential(
            RMSNorm(dim),
            nn.Linear(dim, dim_inner),
            nn.GELU(),
            nn.Dropout(dropout),
            nn.Linear(dim_inner, dim),
            nn.Dropout(dropout),
        )

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return self.net(x)


class Attention(nn.Module):
    def __init__(
        self,
        dim: int,
        heads: int = 8,
        dim_head: int = 64,
        dropout: float = 0.0,
        rotary_embed: RotaryEmbedding | None = None,
    ) -> None:
        super().__init__()
        self.heads = heads
        self.rotary_embed = rotary_embed
        dim_inner = heads * dim_head
        self.norm = RMSNorm(dim)
        self.to_qkv = nn.Linear(dim, dim_inner * 3, bias=False)
        self.to_gates = nn.Linear(dim, heads)
        self.to_out = nn.Sequential(
            nn.Linear(dim_inner, dim, bias=False),
            nn.Dropout(dropout),
        )

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        x = self.norm(x)
        q, k, v = rearrange(self.to_qkv(x), "b n (qkv h d) -> qkv b h n d", qkv=3, h=self.heads)
        if self.rotary_embed is not None:
            q = self.rotary_embed.rotate_queries_or_keys(q)
            k = self.rotary_embed.rotate_queries_or_keys(k)
        out = F.scaled_dot_product_attention(q, k, v)
        gates = self.to_gates(x)
        out = out * rearrange(gates, "b n h -> b h n 1").sigmoid()
        out = rearrange(out, "b h n d -> b n (h d)")
        return self.to_out(out)


class Transformer(nn.Module):
    def __init__(
        self,
        dim: int,
        depth: int,
        dim_head: int = 64,
        heads: int = 8,
        attn_dropout: float = 0.0,
        ff_dropout: float = 0.0,
        ff_mult: int = 4,
        norm_output: bool = False,
        rotary_embed: RotaryEmbedding | None = None,
    ) -> None:
        super().__init__()
        self.layers = nn.ModuleList([
            nn.ModuleList([
                Attention(dim=dim, heads=heads, dim_head=dim_head, dropout=attn_dropout, rotary_embed=rotary_embed),
                FeedForward(dim=dim, mult=ff_mult, dropout=ff_dropout),
            ])
            for _ in range(depth)
        ])
        self.norm = RMSNorm(dim) if norm_output else None

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        for attn, ff in self.layers:
            x = attn(x) + x
            x = ff(x) + x
        if self.norm is not None:
            x = self.norm(x)
        return x


class BandSplit(nn.Module):
    def __init__(self, dim: int, dim_inputs: tuple[int, ...]) -> None:
        super().__init__()
        self.dim_inputs = dim_inputs
        self.to_features = nn.ModuleList([
            nn.Sequential(RMSNorm(dim_in), nn.Linear(dim_in, dim))
            for dim_in in dim_inputs
        ])

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        parts = x.split(self.dim_inputs, dim=-1)
        outs = [proj(part) for part, proj in zip(parts, self.to_features)]
        return torch.stack(outs, dim=-2)


def _mlp(dim_in: int, dim_out: int, dim_hidden: int, num_hidden: int) -> nn.Sequential:
    dims = [dim_in] + [dim_hidden] * num_hidden + [dim_out]
    layers: list[nn.Module] = []
    for i, (a, b) in enumerate(zip(dims[:-1], dims[1:])):
        layers.append(nn.Linear(a, b))
        if i < len(dims) - 2:
            layers.append(nn.Tanh())
    return nn.Sequential(*layers)


class MaskEstimator(nn.Module):
    def __init__(
        self,
        dim: int,
        dim_inputs: tuple[int, ...],
        num_hidden: int = 1,
        mlp_expansion_factor: int = 4,
    ) -> None:
        super().__init__()
        self.dim_inputs = dim_inputs
        dim_hidden = dim * mlp_expansion_factor
        self.to_freqs = nn.ModuleList([
            nn.Sequential(_mlp(dim, dim_in * 2, dim_hidden, num_hidden), nn.GLU(dim=-1))
            for dim_in in dim_inputs
        ])

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        bands = x.unbind(dim=-2)
        outs = [proj(band) for band, proj in zip(bands, self.to_freqs)]
        return torch.cat(outs, dim=-1)


# ------------------------------------------------------------------ models


def _slaney_mel_band_indices(sr: int = SAMPLE_RATE, n_fft: int = 2048, n_mels: int = 60) -> tuple[list[np.ndarray], np.ndarray]:
    """Exact Slaney mel filterbank non-zero frequency bin indices matching librosa.filters.mel."""
    f_min, f_sp = 0.0, 200.0 / 3.0
    min_log_hz = 1000.0
    min_log_mel = (min_log_hz - f_min) / f_sp
    logstep = np.log(6.4) / 27.0

    def hz_to_mel(f: np.ndarray | float) -> np.ndarray:
        arr = np.asarray(f, dtype=np.float64)
        return np.where(arr >= min_log_hz, min_log_mel + np.log(np.maximum(arr, 1e-12) / min_log_hz) / logstep, (arr - f_min) / f_sp)

    def mel_to_hz(m: np.ndarray) -> np.ndarray:
        arr = np.asarray(m, dtype=np.float64)
        return np.where(arr >= min_log_mel, min_log_hz * np.exp(logstep * (arr - min_log_mel)), f_min + f_sp * arr)

    num_freqs = n_fft // 2 + 1
    fftfreqs = np.linspace(0.0, sr / 2.0, num_freqs)
    mel_f = mel_to_hz(np.linspace(float(hz_to_mel(0.0)), float(hz_to_mel(sr / 2.0)), n_mels + 2))
    fdiff = np.diff(mel_f)
    ramps = np.subtract.outer(mel_f, fftfreqs)
    weights = np.zeros((n_mels, num_freqs), dtype=np.float32)
    for i in range(n_mels):
        lower = -ramps[i] / fdiff[i]
        upper = ramps[i + 2] / fdiff[i + 1]
        weights[i] = np.maximum(0.0, np.minimum(lower, upper))
    weights[0, 0] = 1.0
    weights[-1, -1] = 1.0
    mask = weights > 0.0
    indices = [np.flatnonzero(mask[i]) for i in range(n_mels)]
    counts = mask.sum(axis=0).astype(np.float32)
    return indices, counts


class BSRoformer(nn.Module):
    """Band-Split RoFormer (matches model_bs_roformer_ep_317_sdr_12.9755.ckpt)."""

    def __init__(
        self,
        dim: int = 512,
        depth: int = 12,
        stereo: bool = True,
        num_stems: int = 1,
        time_transformer_depth: int = 1,
        freq_transformer_depth: int = 1,
        freqs_per_bands: tuple[int, ...] = BS_FREQS_PER_BANDS,
        dim_head: int = 64,
        heads: int = 8,
        stft_n_fft: int = 2048,
        stft_hop_length: int = 441,
        stft_win_length: int = 2048,
        stft_normalized: bool = False,
    ) -> None:
        super().__init__()
        self.stereo = stereo
        self.audio_channels = 2 if stereo else 1
        self.num_stems = num_stems
        self.stft_kwargs = dict(
            n_fft=stft_n_fft,
            hop_length=stft_hop_length,
            win_length=stft_win_length,
            normalized=stft_normalized,
        )
        self.register_buffer("stft_window", torch.hann_window(stft_win_length), persistent=False)

        self.layers = nn.ModuleList([])
        for _ in range(depth):
            time_rot = RotaryEmbedding(dim=dim_head)
            freq_rot = RotaryEmbedding(dim=dim_head)
            self.layers.append(nn.ModuleList([
                Transformer(dim=dim, depth=time_transformer_depth, dim_head=dim_head, heads=heads,
                            norm_output=False, rotary_embed=time_rot),
                Transformer(dim=dim, depth=freq_transformer_depth, dim_head=dim_head, heads=heads,
                            norm_output=False, rotary_embed=freq_rot),
            ]))

        self.final_norm = RMSNorm(dim)
        freqs_per_bands_complex = tuple(2 * f * self.audio_channels for f in freqs_per_bands)
        self.band_split = BandSplit(dim=dim, dim_inputs=freqs_per_bands_complex)
        self.mask_estimators = nn.ModuleList([
            MaskEstimator(dim=dim, dim_inputs=freqs_per_bands_complex, num_hidden=1)
            for _ in range(num_stems)
        ])

    def forward(self, raw_audio: torch.Tensor) -> torch.Tensor:
        if raw_audio.ndim == 2:
            raw_audio = rearrange(raw_audio, "b t -> b 1 t")
        batch, channels, raw_len = raw_audio.shape
        x = rearrange(raw_audio, "b s t -> (b s) t")
        window = self.stft_window.to(device=x.device, dtype=torch.float32)
        stft_repr = torch.stft(x.float(), **self.stft_kwargs, window=window, return_complex=True)
        stft_repr = torch.view_as_real(stft_repr)
        stft_repr = rearrange(stft_repr, "(b s) f t c -> b (f s) t c", b=batch, s=channels)

        x_in = rearrange(stft_repr, "b f t c -> b t (f c)")
        x_in = self.band_split(x_in)

        for time_tf, freq_tf in self.layers:
            x_in = rearrange(x_in, "b t f d -> b f t d")
            x_in, ps = pack([x_in], "* t d")
            x_in = time_tf(x_in)
            (x_in,) = unpack(x_in, ps, "* t d")
            x_in = rearrange(x_in, "b f t d -> b t f d")
            x_in, ps = pack([x_in], "* f d")
            x_in = freq_tf(x_in)
            (x_in,) = unpack(x_in, ps, "* f d")

        x_in = self.final_norm(x_in)
        masks = torch.stack([fn(x_in) for fn in self.mask_estimators], dim=1)
        masks = rearrange(masks, "b n t (f c) -> b n f t c", c=2)

        stft_c = rearrange(stft_repr, "b f t c -> b 1 f t c")
        stft_c = torch.view_as_complex(stft_c.float())
        masks_c = torch.view_as_complex(masks.float())
        out_stft = stft_c * masks_c
        out_stft = rearrange(out_stft, "b n (f s) t -> (b n s) f t", s=self.audio_channels)
        recon = torch.istft(out_stft, **self.stft_kwargs, window=window, return_complex=False, length=raw_len)
        recon = rearrange(recon, "(b n s) t -> b n s t", b=batch, n=self.num_stems, s=self.audio_channels)
        if self.num_stems == 1:
            recon = recon[:, 0]
        return recon


class MelBandRoformer(nn.Module):
    """Mel-Band RoFormer (matches mel_band_roformer_karaoke_aufr33_viperx_sdr_10.1956.ckpt)."""

    def __init__(
        self,
        dim: int = 384,
        depth: int = 6,
        stereo: bool = True,
        num_stems: int = 1,
        time_transformer_depth: int = 1,
        freq_transformer_depth: int = 1,
        num_bands: int = 60,
        dim_head: int = 64,
        heads: int = 8,
        sample_rate: int = SAMPLE_RATE,
        stft_n_fft: int = 2048,
        stft_hop_length: int = 441,
        stft_win_length: int = 2048,
        stft_normalized: bool = False,
    ) -> None:
        super().__init__()
        self.stereo = stereo
        self.audio_channels = 2 if stereo else 1
        self.num_stems = num_stems
        self.num_freqs = stft_n_fft // 2 + 1
        self.stft_kwargs = dict(
            n_fft=stft_n_fft,
            hop_length=stft_hop_length,
            win_length=stft_win_length,
            normalized=stft_normalized,
        )
        self.register_buffer("stft_window", torch.hann_window(stft_win_length), persistent=False)

        band_indices, bin_counts = _slaney_mel_band_indices(sr=sample_rate, n_fft=stft_n_fft, n_mels=num_bands)
        flat_indices = np.concatenate(band_indices).astype(np.int64)
        self.register_buffer("freq_indices", torch.from_numpy(flat_indices), persistent=False)
        self.register_buffer("num_bands_per_freq", torch.from_numpy(bin_counts).clamp_min(1.0), persistent=False)
        freqs_per_band = tuple(len(idx) for idx in band_indices)
        freqs_per_bands_complex = tuple(2 * f * self.audio_channels for f in freqs_per_band)

        self.layers = nn.ModuleList([])
        for _ in range(depth):
            time_rot = RotaryEmbedding(dim=dim_head)
            freq_rot = RotaryEmbedding(dim=dim_head)
            self.layers.append(nn.ModuleList([
                Transformer(dim=dim, depth=time_transformer_depth, dim_head=dim_head, heads=heads,
                            norm_output=True, rotary_embed=time_rot),
                Transformer(dim=dim, depth=freq_transformer_depth, dim_head=dim_head, heads=heads,
                            norm_output=True, rotary_embed=freq_rot),
            ]))

        self.band_split = BandSplit(dim=dim, dim_inputs=freqs_per_bands_complex)
        self.mask_estimators = nn.ModuleList([
            MaskEstimator(dim=dim, dim_inputs=freqs_per_bands_complex, num_hidden=2)
            for _ in range(num_stems)
        ])

    def forward(self, raw_audio: torch.Tensor) -> torch.Tensor:
        if raw_audio.ndim == 2:
            raw_audio = rearrange(raw_audio, "b t -> b 1 t")
        batch, channels, raw_len = raw_audio.shape
        x = rearrange(raw_audio, "b s t -> (b s) t")
        window = self.stft_window.to(device=x.device, dtype=torch.float32)
        stft_repr = torch.stft(x.float(), **self.stft_kwargs, window=window, return_complex=True)
        stft_repr = torch.view_as_real(stft_repr)
        stft_repr = rearrange(stft_repr, "(b s) f t c -> b s f t c", b=batch, s=channels)
        # Shape: (b, s, f, t, c) -> gather mel-band bins along f -> (b, f_gathered, s, t, c)
        idx = self.freq_indices.to(stft_repr.device)
        gathered = stft_repr[:, :, idx, :, :]  # (b, s, f_total, t, c)
        x_in = rearrange(gathered, "b s f t c -> b t (f s c)")
        x_in = self.band_split(x_in)

        for time_tf, freq_tf in self.layers:
            x_in = rearrange(x_in, "b t f d -> b f t d")
            x_in, ps = pack([x_in], "* t d")
            x_in = time_tf(x_in)
            (x_in,) = unpack(x_in, ps, "* t d")
            x_in = rearrange(x_in, "b f t d -> b t f d")
            x_in, ps = pack([x_in], "* f d")
            x_in = freq_tf(x_in)
            (x_in,) = unpack(x_in, ps, "* f d")

        masks = torch.stack([fn(x_in) for fn in self.mask_estimators], dim=1)
        # masks: (b, n, t, f_total * s * 2) -> (b, n, s, f_total, t, 2)
        masks = rearrange(masks, "b n t (f s c) -> b n s f t c", s=self.audio_channels, c=2)

        # Scatter-add overlapping mel-band masks back to linear STFT bins and average by band count
        t_frames = stft_repr.shape[3]
        freq_masks = torch.zeros(
            (batch, self.num_stems, self.audio_channels, self.num_freqs, t_frames, 2),
            device=masks.device,
            dtype=masks.dtype,
        )
        scatter_idx = idx.view(1, 1, 1, -1, 1, 1).expand_as(masks)
        freq_masks.scatter_add_(3, scatter_idx, masks)
        freq_masks = freq_masks / self.num_bands_per_freq.to(freq_masks.device).view(1, 1, 1, -1, 1, 1)

        stft_c = torch.view_as_complex(stft_repr.float()).unsqueeze(1)  # (b, 1, s, f, t)
        masks_c = torch.view_as_complex(freq_masks.float())             # (b, n, s, f, t)
        out_stft = stft_c * masks_c
        out_stft = rearrange(out_stft, "b n s f t -> (b n s) f t")
        recon = torch.istft(out_stft, **self.stft_kwargs, window=window, return_complex=False, length=raw_len)
        recon = rearrange(recon, "(b n s) t -> b n s t", b=batch, n=self.num_stems, s=self.audio_channels)
        if self.num_stems == 1:
            recon = recon[:, 0]
        return recon


# ------------------------------------------------------------------ checkpoint resolution & download


def find_checkpoint(key: str, search_dirs: list[Path]) -> Path | None:
    """Locate an existing checkpoint on disk across the candidate model folders."""
    spec = CHECKPOINTS[key]
    fname = spec["filename"]
    for root in search_dirs:
        if not root:
            continue
        direct = root / fname
        if direct.is_file() and direct.stat().st_size > 1_000_000:
            return direct
        # Reuse BS-RoFormer already downloaded by the Recorded Voices add-on.
        voice_copy = root / "voice" / "assets" / "pymss" / "vocal" / "vocal_extraction" / fname
        if voice_copy.is_file() and voice_copy.stat().st_size > 1_000_000:
            return voice_copy
        roformer_sub = root / "roformer" / fname
        if roformer_sub.is_file() and roformer_sub.stat().st_size > 1_000_000:
            return roformer_sub
    return None


def ensure_checkpoint(
    key: str,
    search_dirs: list[Path],
    download_dir: Path,
    on_progress: Callable[[float, str], None] | None = None,
) -> Path:
    """Return path to the requested RoFormer checkpoint, downloading it once if missing."""
    found = find_checkpoint(key, search_dirs)
    if found is not None:
        return found
    spec = CHECKPOINTS[key]
    fname = spec["filename"]
    expected_sha = spec["sha256"]
    with _DOWNLOAD_LOCK:
        found = find_checkpoint(key, search_dirs)
        if found is not None:
            return found
        download_dir.mkdir(parents=True, exist_ok=True)
        dest = download_dir / fname
        if dest.is_file() and dest.stat().st_size > 1_000_000:
            return dest
        tmp = dest.with_suffix(dest.suffix + ".tmp")
        last_err: Exception | None = None
        for url in spec["urls"]:
            try:
                if on_progress:
                    on_progress(0.01, f"Downloading {spec['label']} ({spec['size_mb']} MB, first time only)")
                req = urllib.request.Request(url, headers={"User-Agent": "Yeufonic"})
                h = hashlib.sha256()
                with urllib.request.urlopen(req, timeout=120) as resp, open(tmp, "wb") as out:
                    total = int(resp.headers.get("Content-Length") or 0)
                    done = 0
                    last_pct = -1
                    while True:
                        buf = resp.read(1024 * 1024)
                        if not buf:
                            break
                        out.write(buf)
                        h.update(buf)
                        done += len(buf)
                        if total > 0 and on_progress:
                            pct = int(done * 100 / total)
                            if pct != last_pct:
                                last_pct = pct
                                on_progress(
                                    0.01 + 0.08 * (done / total),
                                    f"Downloading {spec['label']} ({pct}%)",
                                )
                digest = h.hexdigest()
                if expected_sha and digest != expected_sha:
                    tmp.unlink(missing_ok=True)
                    raise RuntimeError(f"checksum mismatch for {fname}: got {digest[:16]}")
                os.replace(tmp, dest)
                try:
                    os.chmod(dest, 0o644)
                except OSError:
                    pass
                log.info("Downloaded %s to %s", fname, dest)
                return dest
            except Exception as exc:  # noqa: BLE001
                last_err = exc
                tmp.unlink(missing_ok=True)
                log.warning("Could not fetch %s from %s: %s", fname, url, exc)
        raise RuntimeError(f"Could not download {spec['label']} checkpoint: {last_err}")


def load_model(key: str, ckpt_path: Path) -> nn.Module:
    """Load and cache a RoFormer model on CPU RAM."""
    cache_key = f"{key}:{ckpt_path}"
    cached = _MODEL_CACHE.get(cache_key)
    if cached is not None:
        return cached
    spec = CHECKPOINTS[key]
    model: nn.Module = BSRoformer() if spec["arch"] == "bs" else MelBandRoformer()
    sd = torch.load(str(ckpt_path), map_location="cpu", weights_only=True)
    if isinstance(sd, dict) and "state_dict" in sd:
        sd = sd["state_dict"]
    model.load_state_dict(sd, strict=True)
    model.eval()
    # Keep at most 1 model cached on CPU RAM (~600-900 MB) to stay memory-friendly.
    _MODEL_CACHE.clear()
    _MODEL_CACHE[cache_key] = model
    return model


def clear_cache() -> None:
    _MODEL_CACHE.clear()


# ------------------------------------------------------------------ overlap-add inference


def _windowing_array(chunk_size: int, fade_size: int) -> torch.Tensor:
    fadein = torch.linspace(0.0, 1.0, fade_size)
    fadeout = torch.linspace(1.0, 0.0, fade_size)
    window = torch.ones(chunk_size, dtype=torch.float32)
    window[:fade_size] = fadein
    window[-fade_size:] = fadeout
    return window


def _resample_stereo(wave: torch.Tensor, rate: int, target_rate: int = SAMPLE_RATE) -> torch.Tensor:
    """Ensure shape (2, samples) float32 at target_rate."""
    w = wave.float()
    if w.ndim == 1:
        w = w.unsqueeze(0)
    if w.shape[0] == 1:
        w = w.repeat(2, 1)
    elif w.shape[0] > 2:
        w = w[:2]
    if rate != target_rate:
        import torchaudio.functional as TAF

        w = TAF.resample(w, rate, target_rate)
    return w


def separate_target(
    wave: torch.Tensor,
    rate: int,
    key: str,
    ckpt_path: Path,
    device: torch.device | str,
    num_overlap: int | None = None,
    on_progress: Callable[[float], None] | None = None,
    check_cancelled: Callable[[], None] | None = None,
) -> tuple[torch.Tensor, torch.Tensor, int]:
    """Run one RoFormer model over ``wave`` (channels, samples).

    Returns ``(target, residual, sample_rate)`` where ``target`` is the model's
    predicted stem (Vocals for ``bs_roformer``, Lead Vocals for ``mel_band_karaoke``)
    and ``residual = mix - target`` (Instruments / Backing Vocals).
    """
    spec = CHECKPOINTS[key]
    dev = torch.device(device)
    mix = _resample_stereo(wave, rate, SAMPLE_RATE)
    orig_len = mix.shape[-1]

    chunk_size = int(spec["chunk_size"])
    overlap = int(num_overlap if num_overlap is not None else spec["num_overlap"])
    overlap = max(1, overlap)
    step = max(1, chunk_size // overlap)
    fade_size = chunk_size // 10
    border = chunk_size - step

    # Reflect-pad both ends so the start and end get full overlap-add coverage.
    if orig_len > 2 * border and border > 0:
        padded = F.pad(mix.unsqueeze(0), (border, border), mode="reflect").squeeze(0)
    else:
        border = 0
        padded = mix
    pad_len = padded.shape[-1]

    window = _windowing_array(chunk_size, fade_size)
    result = torch.zeros((2, pad_len), dtype=torch.float32)
    counter = torch.zeros((2, pad_len), dtype=torch.float32)

    offsets = list(range(0, pad_len, step))
    total_chunks = max(1, len(offsets))

    model = load_model(key, ckpt_path)
    model.to(dev)
    use_amp = dev.type == "cuda"
    try:
        with torch.no_grad():
            for idx, start in enumerate(offsets):
                if check_cancelled:
                    check_cancelled()
                part = padded[:, start : start + chunk_size]
                part_len = part.shape[-1]
                if part_len < chunk_size:
                    pad_mode = "reflect" if part_len > chunk_size // 2 + 1 else "constant"
                    part = F.pad(part.unsqueeze(0), (0, chunk_size - part_len), mode=pad_mode).squeeze(0)
                inp = part.unsqueeze(0).to(dev)
                if use_amp:
                    with torch.amp.autocast("cuda", dtype=torch.float16):
                        est = model(inp)
                else:
                    est = model(inp)
                est_cpu = est[0, :, :part_len].float().cpu()

                w = window.clone()
                if start == 0:
                    w[:fade_size] = 1.0
                if start + chunk_size >= pad_len:
                    w[-fade_size:] = 1.0
                w_part = w[:part_len]
                result[:, start : start + part_len] += est_cpu * w_part
                counter[:, start : start + part_len] += w_part
                if on_progress:
                    on_progress(min(1.0, (idx + 1) / total_chunks))
    finally:
        model.to("cpu")
        if dev.type == "cuda" and torch.cuda.is_available():
            torch.cuda.empty_cache()

    target = result / counter.clamp_min(1e-8)
    if border > 0:
        target = target[:, border : border + orig_len]
    else:
        target = target[:, :orig_len]

    residual = mix - target
    return target, residual, SAMPLE_RATE

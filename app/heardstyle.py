"""What a recording sounds like, as a style to put in the Style box: genres, instruments, mood, singer and tempo.

A small music tagger (Discogs-EffNet and four classifiers on top of it, by the Music Technology Group of Universitat
Pompeu Fabra, CC BY-NC-SA 4.0) listens to the recording on the processor, so nothing waits for the GPU and it works
with every engine.  Gemma was tried first and is not used: it takes audio, but it is built for speech, and with no
title to guess from it described most songs in the same few words.

Only what is heard goes in, never the recording's name.  A guess the tagger is not sure of is left out, since a style
with a wrong instrument in it is worse than a shorter one.

No Python package is needed beyond numpy and onnxruntime (which faster-whisper brings) and ffmpeg.  The models, 25 MB
in all, are downloaded on first use into ``<DATA_DIR>/models/music_tags/``.
"""
from __future__ import annotations

import json
import logging
import os
import re
import subprocess
import threading
from pathlib import Path

import numpy as np

from . import clicktrack, config

log = logging.getLogger("yue2.heardstyle")

COPY_REPO = "pshields/yeufonic-music-tagger"          # an unchanged copy, with the publisher's own folders
MODELS_URL = "https://essentia.upf.edu/models"        # the publisher, asked when the copy cannot be reached
MODELS = {   # the file's name here: where it is on either server, and its SHA-256
    "listener.onnx": ("feature-extractors/discogs-effnet/discogs-effnet-bsdynamic-1.onnx",
                      "a280825b334797cf677939db8cd5762c0392aedd0ca6415dbc1cd083f045e43c"),
    "genres.json": ("feature-extractors/discogs-effnet/discogs-effnet-bs64-1.json",
                    "a35003202384735c33154e20264267f9941705218a7b93202b655a1d408d4ff6"),
    "instruments.onnx": ("classification-heads/mtg_jamendo_instrument/mtg_jamendo_instrument-discogs-effnet-1.onnx",
                         "9ae2d9e763d66bd8eed654d1ac3aa171e6539cb8a0e11f3dcd53df1428980802"),
    "moods.onnx": ("classification-heads/mtg_jamendo_moodtheme/mtg_jamendo_moodtheme-discogs-effnet-1.onnx",
                   "7d6270acaa5f4bba4b115a0d6849aca05ed6bd153dcb6d9da4f6ab9f99ef10ff"),
    "voice.onnx": ("classification-heads/voice_instrumental/voice_instrumental-discogs-effnet-1.onnx",
                   "20155e4c439714b0c45c08644b73c8e12d9dccb173bd4ab9934bf1e5aee837ca"),
    "singer.onnx": ("classification-heads/gender/gender-discogs-effnet-1.onnx",
                    "e3e865d4bf36d4817f32ddab9452b2729f9e33a4d068d1c44ea44972a7999e91"),
}

# The models' own outputs, in order, each with the words a style uses for it; None for one that says nothing to a band.
INSTRUMENTS = (
    "accordion", "acoustic bass", "acoustic guitar", "bass", None, "bells", "bongos", "brass", "cello", "clarinet",
    "classical guitar", None, "double bass", "drum machine", "drums", "electric guitar", "electric piano", "flute",
    "guitar", "harmonica", "harp", "horns", "keyboards", "oboe", "orchestra", "organ", "synth pads", "percussion",
    "piano", "pipe organ", "Fender Rhodes", None, "saxophone", "strings", "synthesizer", "trombone", "trumpet",
    "viola", "violin", None)
# Left out: what a track is for (advertising, a trailer), and love and melodic, which the model hears in everything.
MOODS = (
    None, "adventurous", None, None, "ballad", "calm", "playful", None, None, None, None, "dark", None, None,
    "dramatic", "dramatic", "dreamy", "emotional", "energetic", "epic", "fast", None, "fun", "playful", None, "groovy",
    "happy", "heavy", None, "hopeful", "inspiring", None, "meditative", "melancholic", None, "motivational", None, None,
    "party", "positive", "powerful", "relaxed", "retro", "romantic", "sad", "sensual", "slow", "soft", "atmospheric",
    "spacey", None, "summery", None, None, "upbeat", "uplifting")
GENRE_WORDS = {"RnB/Swing": "R&B", "Contemporary R&B": "contemporary R&B", "Rhythm & Blues": "rhythm and blues",
               "P.Funk": "P-Funk", "Drum n Bass": "drum and bass", "Bossanova": "bossa nova", "Ragga HipHop": "ragga hip-hop",
               "Cut-up/DJ": "turntablism", "Glam": "glam rock", "Beat": "1960s beat", "Mod": "mod rock", "Surf": "surf rock",
               "Theme": "cinematic", "Score": "cinematic", "Soundtrack": "cinematic", "Musical": "musical theatre",
               "Contemporary": "contemporary classical", "Modern": "modern classical", "Romantic": "romantic classical",
               "Story": "children's song", "Educational": "children's song", "Nursery Rhymes": "nursery rhyme"}
NOT_A_STYLE = {"Instrumental", "Vocal", "Parody", "Novelty", "Experimental", "DJ Battle Tool"}
# A plainer word beside one that says more.
COVERED_BY = {"guitar": ("acoustic guitar", "electric guitar", "classical guitar"), "percussion": ("drums", "drum machine"),
              "keyboards": ("piano", "electric piano", "Fender Rhodes", "synthesizer", "organ"),
              "electric piano": ("Fender Rhodes",), "bass": ("acoustic bass", "double bass")}

RATE, FRAME, HOP, BANDS, PATCH, STEP = 16000, 512, 256, 96, 128, 64
LONGEST = 600            # seconds heard of a long recording
_LOCK = threading.Lock()


class HeardStyleError(RuntimeError):
    """Raised, in words for the page, when a recording's style could not be heard."""


def folder() -> Path:
    return config.DATA_DIR / "models" / "music_tags"


def sources() -> list[str]:
    """Where the models are fetched from, in order: the copy on Hugging Face (honouring HF_ENDPOINT), then the
    publisher.  MUSIC_TAGS_URL is used instead of both."""
    own = (os.environ.get("MUSIC_TAGS_URL") or "").strip().rstrip("/")
    if own:
        return [own]
    hf = (os.environ.get("HF_ENDPOINT") or "https://huggingface.co").strip().rstrip("/")
    return [f"{hf}/{COPY_REPO}/resolve/main", MODELS_URL]


def ensure_models() -> Path:
    """The models' folder, with any that are missing downloaded and checked."""
    with _LOCK:
        missing = [name for name in MODELS if not (folder() / name).is_file()]
        bases = sources()
        if missing:
            log.info("Downloading the music tagger (25 MB) from %s", bases[0])
            folder().mkdir(parents=True, exist_ok=True)
        for name in missing:
            path, sha = MODELS[name]
            tmp = folder() / f"{name}.tmp"
            exc: Exception | None = None
            for base in list(bases):
                try:
                    clicktrack._download_one(f"{base}/{path}", tmp, sha, None, what="music tagger")
                    tmp.replace(folder() / name)
                    break
                except Exception as err:
                    exc = err
                    tmp.unlink(missing_ok=True)
                    log.warning("The music tagger's %s could not be fetched from %s: %s", name, base, err)
                    bases.append(bases.pop(bases.index(base)))      # asked last for the files still to come
            else:
                raise HeardStyleError(f"could not download the music tagger: {exc}") from exc
    return folder()


def _mel_filters() -> np.ndarray:
    """96 triangles on Slaney's mel scale from 0 to 8 kHz, each of the same area: what the tagger was trained on."""
    def to_mel(hz): return np.where(hz >= 1000, 15 + np.log(np.maximum(hz, 1e-9) / 1000) * 27 / np.log(6.4), hz * 3 / 200)
    def to_hz(mel): return np.where(mel >= 15, 1000 * np.exp((mel - 15) * np.log(6.4) / 27), mel * 200 / 3)
    edges = to_hz(np.linspace(to_mel(np.array(0.0)), to_mel(np.array(RATE / 2)), BANDS + 2))
    bins = np.fft.rfftfreq(FRAME, 1 / RATE)
    low, mid, high = edges[:-2, None], edges[1:-1, None], edges[2:, None]
    return (np.clip(np.minimum((bins - low) / (mid - low), (high - bins) / (high - mid)), 0, None) * 2 / (high - low)).astype(np.float32)


def patches(samples: np.ndarray) -> np.ndarray:
    """The recording as the two-second pictures of its sound the tagger looks at."""
    need = FRAME + HOP * (PATCH - 1)
    if len(samples) < need:
        samples = np.pad(samples, (0, need - len(samples)))
    frames = np.lib.stride_tricks.sliding_window_view(samples, FRAME)[::HOP]
    window = np.hanning(FRAME + 1)[:-1].astype(np.float32)
    power = np.abs(np.fft.rfft(frames * window, axis=1)).astype(np.float32) ** 2
    mel = np.log10(1 + 10000 * (power @ _mel_filters().T)).astype(np.float32)
    return np.stack([mel[i:i + PATCH] for i in range(0, len(mel) - PATCH + 1, STEP)])


def _decode(path: Path) -> np.ndarray:
    done = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-t", str(LONGEST), "-vn", "-ac", "1", "-ar", str(RATE),
                           "-f", "f32le", "-"], capture_output=True, timeout=300)
    samples = np.frombuffer(done.stdout[:len(done.stdout) // 4 * 4], np.float32)
    if done.returncode or not len(samples):
        raise HeardStyleError("this recording could not be read")
    return samples


def listen(path: Path) -> dict:
    """The tagger's scores for a recording: {genres: {name: score}, instruments, moods, voice, male}."""
    samples = _decode(path)
    if float(np.abs(samples).max()) < 1e-3:
        raise HeardStyleError("there is no sound in this recording")
    import onnxruntime
    where = ensure_models()

    def run(name: str, given: np.ndarray, outputs: list | None = None) -> list:
        session = onnxruntime.InferenceSession(str(where / name), providers=["CPUExecutionProvider"])
        feed = session.get_inputs()[0].name
        parts = [session.run(outputs, {feed: given[i:i + 64]}) for i in range(0, len(given), 64)]
        return [np.concatenate(column) for column in zip(*parts)]

    genre, sound = run("listener.onnx", patches(samples), ["activations", "embeddings"])
    names = json.loads((where / "genres.json").read_text(encoding="utf-8"))["classes"]
    sung = run("voice.onnx", sound)[0][:, 1]
    male = run("singer.onnx", sound)[0][:, 1]
    return {
        "genres": dict(zip(names, genre.mean(0).tolist())),
        "instruments": _named(INSTRUMENTS, run("instruments.onnx", sound)[0].mean(0)),
        "moods": _named(MOODS, run("moods.onnx", sound)[0].mean(0)),
        "voice": float(sung.mean()),
        "male": float((male * sung).sum() / max(float(sung.sum()), 1e-6)),     # judged where somebody sings
    }


def _named(words: tuple, scores: np.ndarray) -> dict:
    out: dict[str, float] = {}
    for word, score in zip(words, scores.tolist()):
        if word:
            out[word] = max(score, out.get(word, 0.0))
    return out


def _likeliest(scores: dict, most: int, least: float, share: float) -> list[str]:
    """The best few, leaving out any under `least` or far behind the first."""
    ranked = sorted(scores.items(), key=lambda kv: -kv[1])
    return [word for word, score in ranked[:most] if score >= max(least, share * ranked[0][1])]


def genre_words(label: str) -> str:
    """"Rock---Hard Rock" as a style says it: "hard rock"."""
    name = label.split("---")[-1]
    if name in GENRE_WORDS:
        return GENRE_WORDS[name]
    return " ".join(word if re.search(r"[A-Z]{2}|^[A-Z]-", word) else word.lower() for word in name.split())


def style_of(heard: dict, bpm: float | None = None, sung: bool = True) -> str:
    """What was heard as one line for the Style box, the surest of each kind first.  `sung` False is for an
    instrumental made from the recording: its singer is not wanted."""
    genres: dict[str, float] = {}
    for label, score in heard["genres"].items():
        if label.split("---")[-1] not in NOT_A_STYLE and not label.startswith("Non-Music"):
            word = genre_words(label)
            genres[word] = max(score, genres.get(word, 0.0))
    tags = _likeliest(genres, 3, 0.1, 0.35) or _likeliest(genres, 1, 0.0, 0.0)
    if not sung:
        pass
    elif heard["voice"] >= 0.65:
        tags.append("male vocal" if heard["male"] >= 0.65 else "female vocal" if heard["male"] <= 0.3 else "vocals")
    elif heard["voice"] <= 0.3:
        tags.append("instrumental")
    played = _likeliest(heard["instruments"], 7, 0.15, 0.25)
    tags += [word for word in played if not any(other in played for other in COVERED_BY.get(word, ()))][:5]
    tags += _likeliest(heard["moods"], 2, 0.08, 0.5)
    if bpm:
        tags.append(f"{round(bpm)} BPM")
    return ", ".join(dict.fromkeys(tags))

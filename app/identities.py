"""Identities: a folder of one singer's songs, prepared as a training set.

Scanning reads the folder and never writes to it.  Analysis copies each included
song into the library, separates the vocal, measures key and tempo, and drafts
the lyrics.  Export writes the files a trainer expects, one set per song:

    <song>.flac          the recording
    <song>.lyrics.txt    full lyrics with [Verse] / [Chorus] style section tags
    <song>.txt           a style caption that starts with the identity's trigger word
"""
from __future__ import annotations

import hashlib
import json
import logging
import platform
import re
import subprocess
import sys
from pathlib import Path
from typing import NamedTuple

import numpy as np

from . import config
from .library import slugify

log = logging.getLogger("yue2.identities")

AUDIO_TYPES = {".mp3", ".wav", ".flac", ".m4a", ".ogg", ".opus", ".aac", ".aif", ".aiff", ".wma"}
MIN_SECONDS = 90
# Longer than any song: most likely a whole album or a side in one file.  Analysing one
# takes a very long time and a great deal of memory, and it would train as one song.
MAX_SECONDS = 1500
# A filename that credits someone else ("Ft. Alan Williams on vocals") is not one voice.
OTHER_SINGER = re.compile(r"\b(ft\.?|feat\.?|featuring|duet|with .+ on vocals)\b", re.I)
CHUNK_RATE = 16000          # what Gemma's audio encoder takes
CHUNK_MAX = 28.0            # seconds; Gemma listens to about 30 at a time
CHUNK_MIN = 14.0


# ------------------------------------------------------------------- the folder
def import_roots() -> list[Path]:
    """Folders a corpus may be built from: the one the user drops songs into, then
    whatever else this machine is allowed to read."""
    roots = [config.CORPUS_INBOX]
    roots.extend(Path(p) for p in config.IMPORT_ROOTS if Path(p) != config.CORPUS_INBOX)
    return roots


def allowed(path: Path) -> bool:
    """Only folders under an import root may be read."""
    resolved = path.resolve()
    for root in import_roots():
        try:
            resolved.relative_to(root.resolve())
            return True
        except ValueError:
            continue
    return False


def browse(path: str | None) -> dict:
    """Folders and audio files at a path under an import root, for the picker."""
    if not path:
        return {"path": None, "parent": None, "folders": [str(r) for r in import_roots() if r.is_dir()], "songs": 0}
    folder = Path(path)
    if not allowed(folder) or not folder.is_dir():
        raise ValueError("that folder is not available to the app")
    parent = str(folder.parent) if allowed(folder.parent) and folder.resolve() not in [r.resolve() for r in import_roots()] else None
    entries = sorted(folder.iterdir(), key=lambda p: p.name.lower())
    return {"path": str(folder), "parent": parent,
            "folders": [str(p) for p in entries if p.is_dir() and not p.name.startswith(".")],
            "songs": sum(1 for p in entries if p.is_file() and p.suffix.lower() in AUDIO_TYPES)}


def probe(path: Path) -> dict:
    """Duration, bit rate and the title tag, from ffprobe.  Ogg and Opus files keep
    their tags on the audio stream rather than the file, so both are read."""
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                          "format=duration,bit_rate:format_tags=title,artist:stream_tags=title,artist",
                          "-select_streams", "a:0", "-of", "json", str(path)],
                         capture_output=True, text=True, timeout=60)
    parsed = json.loads(out.stdout or "{}")
    data = parsed.get("format", {})
    stream = (parsed.get("streams") or [{}])[0]
    tags = {k.lower(): v for k, v in (stream.get("tags") or {}).items()}
    tags.update({k.lower(): v for k, v in (data.get("tags") or {}).items()})
    return {"duration": float(data.get("duration") or 0), "bit_rate": int(data.get("bit_rate") or 0),
            "title": tags.get("title"), "artist": tags.get("artist")}


def title_from_name(name: str) -> str:
    """'03 Paper Boat.mp3' -> 'Paper Boat'; 'a_man_like_you.mp3' -> 'A Man Like You'."""
    stem = Path(name).stem.replace("_", " ")
    stem = re.sub(r"^\s*\d+\s*[.\-_)]?\s*", "", stem).strip()
    return stem[:1].upper() + stem[1:] if stem else name


def parse_stem(stem: str) -> tuple[str | None, str]:
    """Extract (artist, title) from '01 Artist - Title [Official Audio]' file stems, and from a downloaded video's
    name, 'Artist - Title (Official HD Video) [dQw4w9WgXcQ]': the bracketed id and the remaster note go too."""
    stem = re.sub(r"^\s*\d{1,3}\s*[.\-_)]?\s*", "", stem)
    stem = re.sub(r"\[(?=[^\]]*\d)[A-Za-z0-9_-]{8,}\]", "", stem)
    stem = re.sub(r"\[(official|lyrics?|audio|video|hd|4k|remaster)[^\]]*\]", "", stem, flags=re.I)
    stem = re.sub(r"\((official|lyrics?|audio|video|hd|4k|remaster|\d{4} remaster)[^)]*\)", "", stem, flags=re.I)
    parts = re.split(r"\s+-\s+|\s+\u2013\s+|_-_", stem, maxsplit=1)
    if len(parts) == 2:
        return parts[0].strip() or None, parts[1].strip()
    return None, stem.replace("_", " ").strip()


def file_metadata(path: Path | None, fallback_title: str = "") -> dict:
    """Artist, title and duration from audio tags or an 'Artist - Title' file name."""
    meta: dict = {"artist": None, "title": None, "duration": None}
    if path and path.is_file():
        try:
            info = probe(path)
            meta["artist"] = info.get("artist")
            meta["title"] = info.get("title")
            meta["duration"] = info.get("duration") or None
        except Exception as exc:  # noqa: BLE001
            log.debug("probe failed on %s: %s", path, exc)
    # The name the recording came in with is read first: the stored file's name starts with a hash, so an
    # 'Artist - Title' name was never found in it, and the lookup asked for a downloaded video's whole name.
    named_artist, named_title = parse_stem(fallback_title) if (fallback_title or "").strip() else (None, "")
    stem_artist, stem_title = parse_stem(path.stem) if path else (None, "")
    if not meta["artist"]:
        meta["artist"] = named_artist or stem_artist
    if not meta["title"]:
        meta["title"] = named_title or (fallback_title or "").strip() or stem_title
    return meta


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def _same_song(title: str) -> str:
    """A key that matches two versions of one song: 'It's Only Love' and 'Its Only Love'."""
    text = re.sub(r"\(.*?\)|\[.*?\]| - .*$", "", title.lower())
    return re.sub(r"[^a-z0-9]", "", text)


TOO_LONG = f"longer than {MAX_SECONDS // 60} minutes"


def too_long(seconds: float | None) -> bool:
    return bool(seconds) and seconds > MAX_SECONDS


def scan(folder: Path) -> list[dict]:
    """Every audio file in the folder, with a suggestion to include it or not and why.
    Exact copies are left out, a second version of a song is offered but not ticked,
    and a filename naming another singer, or a very short file, is flagged."""
    if not allowed(folder) or not folder.is_dir():
        raise ValueError("that folder is not available to the app")
    songs, by_hash, by_title = [], {}, {}
    files = sorted((p for p in folder.iterdir() if p.is_file() and p.suffix.lower() in AUDIO_TYPES),
                   key=lambda p: p.name.lower())
    for path in files:
        info = probe(path)
        title = (info["title"] or title_from_name(path.name)).strip()
        digest = sha256(path)
        song = {"file": path.name, "title": title, "duration": round(info["duration"], 1), "bit_rate": info["bit_rate"],
                "sha256": digest, "include": True, "flag": None}
        if digest in by_hash:
            song.update(include=False, flag=f"an exact copy of {by_hash[digest]['file']}")
        elif OTHER_SINGER.search(path.name):
            song.update(include=False, flag="the filename names another singer")
        elif info["duration"] and info["duration"] < MIN_SECONDS:
            song.update(include=False, flag=f"shorter than {MIN_SECONDS} seconds")
        elif too_long(info["duration"]):
            song.update(include=False, flag=TOO_LONG)
        else:
            key = _same_song(title)
            if key in by_title:
                song.update(include=False, flag=f"another version of {by_title[key]['file']}")
            else:
                by_title[key] = song
        by_hash.setdefault(digest, song)
        songs.append(song)
    # A song one of whose versions names another singer is left out in every version:
    # 'did_it_ever.mp3' is the same duet as 'Did It Ever (Ft. Alan Williams on vocals)'.
    duets = {_same_song(s["title"]): s["file"] for s in songs if OTHER_SINGER.search(s["file"])}
    for song in songs:
        other = duets.get(_same_song(song["title"]))
        if other and other != song["file"] and song["include"]:
            song.update(include=False, flag=f"another version of {other}, which names another singer")
    return songs


# --------------------------------------------------------------- vocal chunks
def read_mono(path: Path) -> np.ndarray:
    """16 kHz mono floats via ffmpeg, whatever the file."""
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-ac", "1", "-ar", str(CHUNK_RATE),
                          "-f", "s16le", "-"], capture_output=True, check=True, timeout=600).stdout
    return np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0


def sung_chunks(samples: np.ndarray, rate: int = CHUNK_RATE) -> list[tuple[float, float]]:
    """Stretches of singing no longer than CHUNK_MAX, cut at the quietest moment,
    so a line is rarely split.  Stretches with no voice in them are dropped."""
    hop = rate // 20                                       # 50 ms frames
    frames = len(samples) // hop
    if not frames:
        return []
    rms = np.sqrt(np.mean(samples[: frames * hop].reshape(frames, hop) ** 2, axis=1) + 1e-12)
    db = 20 * np.log10(rms / (rms.max() + 1e-12) + 1e-12)
    voiced = db > -35
    fps = rate / hop
    chunks, start = [], 0
    while start < frames:
        while start < frames and not voiced[start]:
            start += 1                                     # skip silence before the next phrase
        if start >= frames:
            break
        end = int(start + CHUNK_MAX * fps)
        if end >= frames:
            end = frames
        else:
            lo = int(start + CHUNK_MIN * fps)
            end = lo + int(np.argmin(db[lo:end]))          # the quietest point in the window
        if voiced[start:end].mean() > 0.1:
            chunks.append((round(start / fps, 2), round(end / fps, 2)))
        start = end
    return chunks


def write_chunk(samples: np.ndarray, span: tuple[float, float], dest: Path) -> Path:
    import wave
    a, b = int(span[0] * CHUNK_RATE), int(span[1] * CHUNK_RATE)
    pcm = (np.clip(samples[a:b], -1, 1) * 32767).astype(np.int16).tobytes()
    with wave.open(str(dest), "wb") as fh:
        fh.setnchannels(1)
        fh.setsampwidth(2)
        fh.setframerate(CHUNK_RATE)
        fh.writeframes(pcm)
    return dest


# ------------------------------------------------------------------ lyrics
WHISPER_MODEL = "large-v3-turbo"
_whisper = None


# Whisper's stock inventions: text it produces over music or silence, learned from
# the endings of videos.  A whole line that is exactly one of these is dropped.  Its
# own confidence scores cannot tell them from sung lines -- measured, "Thank you."
# scored as well as real lyrics did -- so they are matched by what they say.
STOCK_PHRASES = re.compile(
    r"^(thank you( (so much|very much))?( for watching)?|thanks for watching|please subscribe"
    r"|subscribe( to my channel)?|subtitles by .*|see you (next time|in the next video))[.!]*$",
    re.IGNORECASE)


class Stopped(Exception):
    """The analysis was stopped while Whisper was listening."""


def transcribe(vocals: Path, on_progress=None, duration: float = 0.0, should_stop=None,
               words: list | None = None) -> list[dict]:
    """The sung lines of a separated vocal, with their times, from Whisper on the CPU (on a Mac, its GPU).

    Whisper hears the whole vocal.  Its voice detector is off: built for speech, it
    judged most singing to be silence and threw it away before listening -- 4 min 21 s
    of a 5 min 55 s vocal, 1 min 33 s of a 3.5 minute one -- and that, not Whisper's
    ear, was most of its error: against the real words of two songs, turning it off
    cut the share Whisper got wrong several times over, most where lead and backing
    vocals overlap.

    Without the detector Whisper invents text over the instrumental stretches -- here
    "Thank you." and a line of French.  hallucination_silence_threshold drops what it
    writes over long silences, which needs word timestamps, and STOCK_PHRASES drops the
    stock lines that survive it.  The cost is time: the whole track is listened to."""
    global _whisper
    if _whisper is None:
        _whisper = _load_whisper(WHISPER_DEVICES[0])
    try:
        return lines_from_segments(_hear(vocals), on_progress, duration, should_stop, words)
    except Stopped:
        raise
    except Exception as exc:  # noqa: BLE001
        if getattr(_whisper, "yeufonic_device", "cpu") == "cpu":
            raise
        # Metal is ctranslate2's experimental backend: if it fails, the CPU hears it, now and from then on.
        log.warning("Whisper on %s failed (%s); hearing it on the CPU instead", _whisper.yeufonic_device, exc)
        _whisper = _load_whisper("cpu")
        if words is not None:
            words.clear()
        return lines_from_segments(_hear(vocals), on_progress, duration, should_stop, words)


def hear_words(vocals: Path) -> list[dict]:
    """Whisper's segments of a separated vocal with each word's own times, as the engine's node gives them
    ({"start", "end", "text", "words": [[start, end, word], ...]}): Whisper on the CPU (on a Mac, its GPU)."""
    global _whisper
    if _whisper is None:
        _whisper = _load_whisper(WHISPER_DEVICES[0])
    return [{"start": round(float(seg.start), 2), "end": round(float(seg.end), 2), "text": seg.text,
             "words": [[round(float(w.start), 2), round(float(w.end), 2), w.word] for w in (seg.words or [])]}
            for seg in _hear(vocals)]


# Where Whisper runs: on a Mac with Apple silicon, its GPU through ctranslate2's Metal backend (several times faster
# than the CPU, the same lines and timings), with the CPU to fall back on; the CPU everywhere else, since the GPU is
# the engine's.
WHISPER_DEVICES = ("mps", "cpu") if sys.platform == "darwin" and platform.machine() == "arm64" else ("cpu",)


def _load_whisper(device: str):
    from faster_whisper import WhisperModel
    root = config.DATA_DIR / "models" / "whisper"
    root.mkdir(parents=True, exist_ok=True)
    compute = "int8" if device == "cpu" else "default"
    model = None
    for local in (True, False):
        try:
            model = WhisperModel(WHISPER_MODEL, device=device, compute_type=compute, download_root=str(root),
                                 local_files_only=local)
            break
        except Exception as exc:  # noqa: BLE001
            if device != "cpu" and local is False:
                log.warning("Whisper could not start on %s (%s); using the CPU", device, exc)
                return _load_whisper("cpu")
            if local is False:
                raise
    model.yeufonic_device = device
    return model


def _hear(vocals: Path):
    # The language is Whisper's to find, so a song sung in another one is written in it, not turned into
    # English.  It is judged over the first four stretches rather than the first, which in a vocal is often
    # the silent intro.
    segments, _ = _whisper.transcribe(str(vocals), language=None, language_detection_segments=4,
                                      vad_filter=False, beam_size=5,
                                      condition_on_previous_text=False, word_timestamps=True,
                                      hallucination_silence_threshold=2.0)
    return segments


class Segment(NamedTuple):
    """What Whisper heard between two times: the same three things whichever machine heard it."""
    start: float
    end: float
    text: str


def word_times(seg) -> list[list]:
    """A segment's words with their own times, [[start, end, word], ...], however it came: faster-whisper's Word
    objects, or the engine node's lists or dicts.  Empty where the segment has none."""
    out = []
    for w in (seg.get("words") if isinstance(seg, dict) else getattr(seg, "words", None)) or []:
        if isinstance(w, dict):
            start, end, text = w.get("start"), w.get("end"), w.get("word") or w.get("text") or ""
        elif isinstance(w, (list, tuple)) and len(w) >= 3:
            start, end, text = w[0], w[1], w[2]
        else:
            start, end, text = getattr(w, "start", None), getattr(w, "end", None), getattr(w, "word", "")
        if start is None or end is None or not str(text).strip():
            continue
        out.append([round(float(start), 2), round(float(end), 2), str(text)])
    return out


def lines_from_segments(segments, on_progress=None, duration: float = 0.0, should_stop=None,
                        words: list | None = None) -> list[dict]:
    """Whisper's segments as the app's lines: split at sentence ends, its stock inventions dropped,
    runs of one word cut.  The same whether the CPU or the engine's GPU heard them.  With `words`, each word Whisper
    heard is added to it with its own times (word_times), for the piano roll to put the lyrics on the notes they are
    sung on: Whisper times them anyway, to drop what it invents over silence."""
    lines = []
    for seg in segments:
        if words is not None:
            words.extend(word_times(seg))
        # Checked between lines: a thread cannot be cancelled, so Stop asks it to end.
        if should_stop and should_stop():
            raise Stopped()
        # Segments arrive as they are decoded, and each carries its time, so the
        # caller can be told how far through the song this is.
        if on_progress and duration > 0:
            on_progress(max(0.0, min(1.0, seg.end / duration)))
        # Whisper runs sung lines together; split at sentence ends, sharing out the time.
        parts = [p.strip() for p in re.split(r"(?<=[.?!])\s+", seg.text.strip()) if p.strip()]
        total = sum(len(p) for p in parts) or 1
        at = seg.start
        for part in parts:
            share = (seg.end - seg.start) * len(part) / total
            if not STOCK_PHRASES.match(part):
                lines.append({"start": round(at, 2), "end": round(at + share, 2), "text": collapse_runs(part.rstrip("."))})
            at += share
    return lines


def _word(token: str) -> str:
    return re.sub(r"[^a-z']", "", token.lower().replace("\u2019", "'"))


# Below this share of its words agreeing with what Whisper heard, `time_lines` cannot
# lay a reply over Whisper's times: the words are not matched to anything, so the caller
# spreads them over the song instead (`spread_lines`).  The words are kept either way.
AGREEMENT_FLOOR = 0.3

# Whisper can loop on a held or repeated syllable and write it hundreds of times ("la" 237
# times for 26 seconds of vocalise).  A run longer than this is cut to this many.
MAX_REPEAT = 8


def collapse_runs(text: str, limit: int = MAX_REPEAT) -> str:
    """The same word more than `limit` times in a row, cut to `limit`.  Only Whisper's lines
    go through this: a model that was asked for the words writes the syllables it heard."""
    kept, run, last = [], 0, None
    for token in text.split():
        word = _word(token)
        run = run + 1 if word and word == last else 1
        last = word
        if run <= limit:
            kept.append(token)
    return " ".join(kept)


def spread_lines(lines: list[str], start: float, end: float) -> list[dict]:
    """Lines with no times to match, laid between `start` and `end` in proportion to their
    words.  Rough, and enough to put each line under the section it falls in."""
    weights = [max(1, len(line.split())) for line in lines]
    total, span, at, out = sum(weights) or 1, max(0.0, end - start), start, []
    for line, weight in zip(lines, weights):
        length = span * weight / total
        out.append({"start": round(at, 2), "end": round(at + length, 2), "text": line.strip()})
        at += length
    return out


# Studio lyrics of another version (an edit, a radio cut) can include lines the recording does not have.
# A run of studio lines with few matched words is left out only when it is not a repeated refrain, Whisper heard
# fewer than UNHEARD_WORDS of its length in that gap, the gap is shorter than UNHEARD_SECONDS per word (or an
# instrumental intro before singing starts), and the transcribed score has few vocal notes there.
UNHEARD_WORDS = 1 / 3
UNHEARD_SECONDS = 0.22


def time_lines(timed: list[dict], lines: list[str], unheard: list[str] | None = None,
               words: list | None = None, duration: float = 0.0,
               vocal_onsets: list[float] | None = None) -> list[dict] | None:
    """Give lines from studio lyrics or another model the times Whisper found.

    Uses Whisper's per-word timestamps (`words`: [[start, end, word], ...]) when given, otherwise splits each
    Whisper segment's time across its words.  Matches with a phrase-contiguous full alignment so repeated choruses
    are timed at each place they are heard.  A line Whisper missed is interpolated between its neighbours.

    With `unheard` (a list filled with left-out lines), a non-refrain run of studio lines from another-length
    version is left out when the recording has neither misheard words, enough time (`duration`), nor vocal notes
    (`vocal_onsets`) for it.

    Returns None when the two barely agree, so the caller keeps Whisper's own lines."""
    from . import aligner

    ww: list[str] = []
    wt_start: list[float] = []
    wt_end: list[float] = []
    if words:
        for h in words:
            try:
                st, en, tok = float(h[0]), float(h[1]), str(h[2])
            except (TypeError, ValueError, IndexError):
                continue
            w = _word(tok)
            if w:
                ww.append(w)
                wt_start.append(st)
                wt_end.append(max(st, en))
    if not ww:
        for line in timed:
            tokens = [w for w in (_word(t) for t in line["text"].split()) if w]
            span = max(0.0, line["end"] - line["start"])
            for k, w in enumerate(tokens):
                ww.append(w)
                wt_start.append(line["start"] + span * k / len(tokens))
                wt_end.append(line["start"] + span * (k + 1) / len(tokens))
    lw: list[str] = []
    li: list[int] = []
    for i, line in enumerate(lines):
        for t in line.split():
            w = _word(t)
            if w:
                lw.append(w)
                li.append(i)
    if not ww or not lw:
        return None
    pairs = aligner.align_word_keys(lw, ww)
    matched = {a: (wt_start[b], wt_end[b]) for a, b in pairs}
    if len(matched) < AGREEMENT_FLOOR * len(lw):
        return None
    keep = [True] * len(lines)
    if unheard is not None:
        heard_at = {a: b for a, b in pairs}
        size = [0] * len(lines)
        found = [0] * len(lines)
        for j, idx in enumerate(li):
            size[idx] += 1
            found[idx] += j in heard_at
        normed = [_norm_line(l) for l in lines]
        norm_counts: dict[str, int] = {}
        for nl in normed:
            if nl:
                norm_counts[nl] = norm_counts.get(nl, 0) + 1
        well_matched_norms = [normed[idx] for idx in range(len(lines))
                              if size[idx] > 0 and found[idx] * 2 >= size[idx] and normed[idx]]

        def is_refrain(idx: int) -> bool:
            nl = normed[idx]
            if not nl:
                return False
            if norm_counts.get(nl, 0) >= 3:
                return True
            return any(_similar_line(nl, wm) for wm in well_matched_norms)

        weak = [size[idx] > 0 and found[idx] * 2 < size[idx] for idx in range(len(lines))]
        audio_end = max(duration, wt_end[-1] if wt_end else 0.0, timed[-1]["end"] if timed else 0.0)
        i = 0
        while i < len(lines):
            if not weak[i]:
                i += 1
                continue
            k = i
            while k + 1 < len(lines) and weak[k + 1]:
                k += 1
            run_words = sum(size[i:k + 1])
            run_found = sum(found[i:k + 1])
            if run_words > 0 and run_found < 0.35 * run_words and not any(is_refrain(m) for m in range(i, k + 1)):
                first = next(j for j in range(len(li)) if li[j] == i)
                last = max(j for j in range(len(li)) if li[j] == k)
                before = max((heard_at[j] for j in heard_at if j < first), default=-1)
                after = min((heard_at[j] for j in heard_at if j > last), default=len(ww))
                between = after - before - 1
                t_before = wt_end[before] if before >= 0 else 0.0
                t_after = wt_start[after] if after < len(ww) else audio_end
                gap = max(0.0, t_after - t_before)
                notes_ok = True
                notes_in_gap = 0
                if vocal_onsets is not None:
                    notes_in_gap = sum(1 for t in vocal_onsets if t_before - 0.25 <= t <= t_after + 0.25)
                    notes_ok = notes_in_gap < 0.25 * run_words
                no_time = gap < UNHEARD_SECONDS * run_words
                empty_intro = before < 0 and vocal_onsets is not None and notes_in_gap == 0 and between == 0
                if between < UNHEARD_WORDS * run_words and notes_ok and (no_time or empty_intro):
                    for m in range(i, k + 1):
                        keep[m] = False
                        unheard.append(lines[m])
            i = k + 1
    starts_lists: list[list[float]] = [[] for _ in lines]
    ends_lists: list[list[float]] = [[] for _ in lines]
    for j, (st, en) in matched.items():
        starts_lists[li[j]].append(st)
        ends_lists[li[j]].append(en)
    starts = [min(ts) if ts else None for ts in starts_lists]
    ends = [max(ts) if ts else None for ts in ends_lists]
    known = [i for i, t in enumerate(starts) if t is not None and keep[i]]
    for i in range(len(lines)):
        if starts[i] is not None or not keep[i]:
            continue
        before = max((k for k in known if k < i), default=None)
        after = min((k for k in known if k > i), default=None)
        if before is not None and after is not None:
            at = ends[before] + (starts[after] - ends[before]) * (i - before) / (after - before)
        elif before is not None:
            at = ends[before]
        elif after is not None:
            at = starts[after]
        else:
            at = 0.0
        starts[i] = ends[i] = at
    return [{"start": round(a, 2), "end": round(b, 2), "text": text.strip()}
            for a, b, text, kept in zip(starts, ends, lines, keep) if kept]


LRC_LINE = re.compile(r"^\[(\d+):(\d+(?:\.\d+)?)\]\s*(.*)$")


def parse_lrc(synced: str, duration: float = 0.0) -> list[dict]:
    """Convert synced LRC [mm:ss.xx] lines into timed {'start', 'end', 'text'} dicts."""
    raw = []
    for line in (synced or "").splitlines():
        m = LRC_LINE.match(line.strip())
        if m:
            at = int(m.group(1)) * 60 + float(m.group(2))
            text = m.group(3).strip()
            raw.append((at, text))
    out = []
    for idx, (start, text) in enumerate(raw):
        if not text:
            continue
        next_at = raw[idx + 1][0] if idx + 1 < len(raw) else (max(start + 3.0, duration) if duration else start + 3.0)
        end = max(start + 0.5, min(next_at, start + 12.0))
        out.append({"start": round(start, 2), "end": round(end, 2), "text": text})
    return out


def _letters_only(text: str | None) -> str:
    return re.sub(r"[^a-z0-9]", "", (text or "").lower())


def fetch_lrclib(artist: str | None, title: str, duration: float | None = None,
                 timeout: float = 10.0, tolerance: float = 8.0) -> dict | None:
    """Query LRCLIB (lrclib.net) for verified studio lyrics by artist, title and duration.

    Tries an exact artist+title+duration lookup first, then falls back to search where the
    best duration match must be within `tolerance` seconds (or requires an artist match
    when duration is unknown).  Past that, the same artist and song give their words alone
    (`other_length`, no times).
    """
    import httpx
    if not (title or "").strip():
        return None
    headers = {"User-Agent": f"Yeufonic/{config.VERSION} (https://yeufonic.com)"}

    def pack(c: dict) -> dict:
        plain = (c.get("plainLyrics") or "").strip()
        synced = (c.get("syncedLyrics") or "").strip()
        lines = parse_lrc(synced, float(c.get("duration") or duration or 0.0)) if synced else None
        if not plain and lines:
            plain = "\n".join(l["text"] for l in lines)
        return {
            "lyrics": plain,
            "synced": synced or None,
            "lines": lines or None,
            "artist": c.get("artistName"),
            "title": c.get("trackName"),
            "duration": c.get("duration"),
        }

    try:
        with httpx.Client(timeout=timeout, headers=headers) as client:
            if artist and duration:
                r = client.get("https://lrclib.net/api/get", params={
                    "artist_name": artist,
                    "track_name": title,
                    "duration": int(round(duration)),
                })
                if r.status_code == 200:
                    data = r.json()
                    if data.get("plainLyrics") or data.get("syncedLyrics"):
                        return pack(data)
            params = {"track_name": title}
            if artist:
                params["artist_name"] = artist
            r = client.get("https://lrclib.net/api/search", params=params)
            if r.status_code != 200:
                return None
            candidates = [c for c in (r.json() or []) if c.get("plainLyrics") or c.get("syncedLyrics")]
            if not candidates:
                return None
            if duration:
                candidates.sort(key=lambda c: abs(float(c.get("duration") or 0) - duration))
                best = candidates[0]
                if abs(float(best.get("duration") or 0) - duration) <= tolerance:
                    return pack(best)
                # Another length (a video with a spoken intro, an edit): the same artist and song still give its
                # words, but not their times, which are another recording's.  The caller times them by Whisper.
                same = [c for c in candidates if artist and _letters_only(c.get("artistName")) == _letters_only(artist)
                        and _same_song(c.get("trackName") or "") == _same_song(title)]
                if same:
                    found = pack(same[0])
                    found.update(lines=None, synced=None, other_length=True)
                    return found
                return None
            return pack(candidates[0]) if artist else None
    except Exception as exc:  # noqa: BLE001
        log.warning("LRCLIB lookup failed for %s - %s: %s", artist or "?", title, exc)
        return None


def lyrics_match_transcript(lyrics: str, transcript: str) -> float:
    """Fraction of distinct transcript words (or CJK characters) that occur in the lyrics."""
    def tokens(text: str) -> set[str]:
        text = (text or "").lower()
        words = set(re.findall(r"[a-z0-9']{3,}", text))
        cjk = set(re.findall(r"[\u3040-\u30ff\u3400-\u9fff\uac00-\ud7af]", text))
        return words | cjk
    have, want = tokens(lyrics), tokens(transcript)
    if not want:
        return 0.0
    return len(want & have) / len(want)


def fill_omitted_lines(
    lrc_lines: list[dict],
    whisper_lines: list[dict],
    words: list | None = None,
    vocal_onsets: list[float] | None = None,
) -> tuple[list[dict], list[str]]:
    """Splice sung phrases that studio lyrics (LRCLIB) omitted, such as call-and-response hooks or
    backing-vocal refrains, when both Whisper and the transcribed vocal score confirm singing in a
    clean gap between studio lines.

    Requires `vocal_onsets` so silence hallucinations and spoken intros over rests are never added.
    Returns `(updated_lines, added_texts)`.
    """
    if not lrc_lines or not vocal_onsets:
        return lrc_lines, []
    from . import aligner
    lw: list[str] = []
    li: list[int] = []
    for idx, line in enumerate(lrc_lines):
        for tok in (line.get("text") or "").split():
            k = aligner._heard_key(tok)
            if k:
                lw.append(k)
                li.append(idx)
    w_meta: list[tuple[float, float, str, str]] = []
    for h in words or []:
        try:
            st, en, raw = float(h[0]), max(float(h[0]), float(h[1])), str(h[2]).strip()
        except (TypeError, ValueError, IndexError):
            continue
        k = aligner._heard_key(raw)
        if k:
            w_meta.append((st, en, raw, k))
    if not w_meta:
        for seg in whisper_lines or []:
            toks = [t.strip() for t in (seg.get("text") or "").split() if aligner._heard_key(t)]
            if not toks:
                continue
            s0 = float(seg.get("start") or 0.0)
            s1 = max(s0, float(seg.get("end") or s0))
            span = max(0.0, s1 - s0)
            for idx, raw in enumerate(toks):
                st = s0 + span * idx / len(toks)
                en = s0 + span * (idx + 1) / len(toks)
                w_meta.append((st, en, raw, aligner._heard_key(raw)))
    if not lw or not w_meta:
        return lrc_lines, []
    pairs = aligner.align_word_keys(lw, [w[3] for w in w_meta])
    if len(pairs) < max(4, int(0.35 * len(lw))):
        return lrc_lines, []

    gaps: list[tuple[int, int, int, float, float]] = []
    if pairs[0][0] == 0 and pairs[0][1] > 0:
        gaps.append((-1, 0, pairs[0][1], 0.0, w_meta[pairs[0][1]][0]))
    for i in range(len(pairs) - 1):
        a0, b0 = pairs[i]
        a1, b1 = pairs[i + 1]
        if a1 - a0 == 1 and b1 - b0 > 1 and li[a0] != li[a1]:
            gaps.append((li[a0], b0 + 1, b1, w_meta[b0][1], w_meta[b1][0]))
    if pairs[-1][0] == len(lw) - 1 and pairs[-1][1] < len(w_meta) - 1:
        gaps.append((li[pairs[-1][0]], pairs[-1][1] + 1, len(w_meta), w_meta[pairs[-1][1]][1], float("inf")))

    by_slot: dict[int, list[dict]] = {}
    added: list[str] = []
    for after_line, b_lo, b_hi, prev_end, next_start in gaps:
        cand = list(w_meta[b_lo:b_hi])
        # A trailing 1-word pickup/interjection (e.g. "Oh,") abutting the next studio line belongs
        # with that next line rather than the omitted phrase before it.
        if cand and next_start < float("inf") and (next_start - cand[-1][1]) <= 0.25 and cand[-1][2].endswith(","):
            cand.pop()
        chunks: list[list[tuple[float, float, str, str]]] = []
        cur: list[tuple[float, float, str, str]] = []
        for w in cand:
            if cur and w[0] - cur[-1][1] >= 0.8:
                chunks.append(cur)
                cur = []
            cur.append(w)
        if cur:
            chunks.append(cur)
        for ch in chunks:
            if len(ch) < 3 or (ch[-1][1] - ch[0][0]) < 0.6:
                continue
            lo_t = max(prev_end, ch[0][0] - 0.35)
            hi_t = min(next_start, ch[-1][1] + 0.35)
            if hi_t <= lo_t:
                continue
            n_onsets = sum(1 for o in vocal_onsets if lo_t <= o <= hi_t)
            if n_onsets >= max(3, int(len(ch) * 0.6)):
                txt = " ".join(w[2] for w in ch).rstrip(",;:").strip()
                if txt and txt[0].islower():
                    txt = txt[0].upper() + txt[1:]
                if txt:
                    by_slot.setdefault(after_line, []).append({
                        "start": ch[0][0],
                        "end": ch[-1][1],
                        "text": txt,
                    })
                    added.append(txt)
    if not added:
        return lrc_lines, []
    out: list[dict] = []
    if -1 in by_slot:
        out.extend(by_slot[-1])
    for idx, line in enumerate(lrc_lines):
        out.append(line)
        if idx in by_slot:
            out.extend(by_slot[idx])
    return out, added


def _norm_line(line: str) -> str:
    return re.sub(r"[^\w\s]", "", (line or "").lower()).strip()


def _similar_line(a: str, b: str) -> bool:
    if a == b:
        return True
    if min(len(a), len(b)) < 10 or abs(len(a) - len(b)) > max(3, len(a) // 3):
        return False
    import difflib
    return difflib.SequenceMatcher(None, a, b).ratio() >= 0.85


def _block_overlap(lines: list[str], other: list[str]) -> float:
    """Fraction of `lines` that (fuzzily) occur in `other`, tolerant to ASR spelling variance."""
    if not lines or not other:
        return 0.0
    return sum(any(_similar_line(l, o) for o in other) for l in lines) / len(lines)


def _group_line_blocks(lines: list[dict] | list[tuple[float, float, str]],
                       gap_seconds: float = 2.5, max_lines: int = 6) -> tuple[list[list[str]], list[str], float]:
    """Group timed lines into stanza blocks and classify each block as 'Chorus' or 'Verse'."""
    if not lines:
        return [], [], 0.0
    items = [
        (float(item["start"]), float(item["end"]), str(item["text"]))
        if isinstance(item, dict) else (float(item[0]), float(item[1]), str(item[2]))
        for item in lines
    ]
    blocks: list[list[str]] = []
    current: list[str] = []
    last_end: float | None = None
    for start, end, text in items:
        if current and ((last_end is not None and start - last_end > gap_seconds) or len(current) >= max_lines):
            blocks.append(current)
            current = []
        current.append(text)
        last_end = end
    if current:
        blocks.append(current)
    normed = [[_norm_line(l) for l in b if _norm_line(l)] for b in blocks]
    kinds = [
        "Chorus" if any(i != j and _block_overlap(ns, other) >= 0.6 for j, other in enumerate(normed))
        else "Verse"
        for i, ns in enumerate(normed)
    ]
    return blocks, kinds, items[0][0]


def heuristic_sections(lines: list[dict] | list[tuple[float, float, str]],
                       gap_seconds: float = 2.5, max_lines: int = 6) -> str:
    """Group transcribed lines into blocks; blocks that repeat elsewhere become [Chorus]."""
    blocks, kinds, first_start = _group_line_blocks(lines, gap_seconds=gap_seconds, max_lines=max_lines)
    if not blocks:
        return ""
    out: list[str] = []
    if first_start > 8.0:
        out.append("[Intro]\n")
    previous = None
    for kind, block in zip(kinds, blocks):
        if kind != previous or kind == "Verse":
            out.append(f"[{kind}]")
        out.extend(block)
        out.append("")
        previous = kind
    return "\n".join(out).strip()


def plain_to_sections(text: str) -> str:
    """Format plain stanza-separated lyrics (e.g. from LRCLIB) with [Verse] and [Chorus] tags."""
    if re.search(r"(?m)^\[(Intro|Verse|Pre-Chorus|Chorus|Bridge|Outro)", text or "", re.I):
        return (text or "").strip()
    stanzas = [s.strip().splitlines() for s in re.split(r"\n\s*\n", (text or "").strip()) if s.strip()]
    if not stanzas:
        return ""
    normed = [[_norm_line(l) for l in s if _norm_line(l)] for s in stanzas]
    out: list[str] = []
    for i, stanza in enumerate(stanzas):
        repeated = any(i != j and _block_overlap(normed[i], normed[j]) >= 0.6 for j in range(len(stanzas)))
        out.append("[Chorus]" if repeated else "[Verse]")
        out.extend(l.strip() for l in stanza)
        out.append("")
    return "\n".join(out).strip()


SECTION_TAGS = {"intro": "Intro", "verse": "Verse", "pre-chorus": "Pre-Chorus", "prechorus": "Pre-Chorus",
                "chorus": "Chorus", "bridge": "Bridge", "outro": "Outro", "interlude": "Interlude", "solo": "Interlude"}
# A silent stretch this long (seconds) inside a score's % interlude / % solo section gets its own empty [Interlude]
# tag so a render plays it instrumentally instead of pulling the next section's lyrics forward over the solo.
INTERLUDE_GAP = 12.0


def score_sections(abc: str) -> list[tuple[str, float]]:
    """The sections SheetSage marked in a score, in order, with their length in whole
    notes, from each bar's time signature.  Only the first voice's bars are counted."""
    sections, meter, voice, first_voice = [], 1.0, None, None
    for raw in (abc or "").splitlines():
        line = raw.strip()
        if line.startswith("%"):
            name = line[1:].strip().lower()
            if name in SECTION_TAGS:
                sections.append([name, 0.0])
            continue
        m = re.match(r"^M:\s*(\d+)/(\d+)", line)
        if m:
            meter = int(m.group(1)) / int(m.group(2))
            continue
        v = re.match(r"^V:\s*(\S+)", line)
        if v:
            voice = v.group(1)
            first_voice = first_voice or voice
            continue
        if not line or re.match(r"^[A-Za-z]:", line) or not sections or voice not in (None, first_voice):
            continue
        sections[-1][1] += meter * sum(1 for bar in line.split("|") if bar.strip())
    return [(name, length) for name, length in sections if length > 0]


# How far a section boundary may move to reach a pause in the singing.  More room
# before than after: singers start a line on a pickup, ahead of the bar the section
# begins on, so the estimate is usually late, not early.
SNAP_BEFORE = 4.0
SNAP_AFTER = 2.0


def _snap(boundary: float, lines: list[dict], low: float, high: float) -> float:
    """Move a section boundary to the longest pause between sung lines near it.  A
    section almost always begins after a pause, and the proportional estimate lands
    a second or three late: on 104 corpus songs, half put the first line of the first
    verse under [Intro].  Stays where it is when it already sits in the longest pause."""
    lo, hi = max(low, boundary - SNAP_BEFORE), min(high, boundary + SNAP_AFTER)
    if lo >= hi:
        return boundary
    gaps, sung_until = [], 0.0
    for line in sorted(lines, key=lambda l: l["start"]):
        if line["start"] > sung_until:
            gaps.append((sung_until, line["start"]))
        sung_until = max(sung_until, line["end"])
    gaps.append((sung_until, float("inf")))
    best, here = None, None
    for start, end in gaps:
        if end <= lo or start >= hi:
            continue
        if start <= boundary <= end:
            here = (start, end)
        if best is None or end - start > best[1] - best[0]:
            best = (start, end)
    if best is None or (here and here[1] - here[0] >= 0.8 * (best[1] - best[0])):
        return boundary
    # The point of that pause nearest the estimate, inside the window.
    return min(max(boundary, max(best[0], lo)), min(best[1], hi))


def _score_beat_clock(abc: str, beats_data: dict | None):
    """Build a beat clock for `abc` from detected `beats_data` ({'beats', 'downbeats'}), or None."""
    if not abc or not beats_data or not beats_data.get("beats"):
        return None
    from . import aligner
    lines = abc.splitlines()
    ticks_per_bar = 16
    for l in lines:
        if l.startswith("M:"):
            m = re.match(r"M:\s*(\d+)/(\d+)", l)
            if m:
                num, den = int(m.group(1)), int(m.group(2))
                ticks_per_bar = num * (16 // den) if den in (1, 2, 4, 8, 16) else 16
                break
    unit = 16.0 / 8
    for l in lines:
        m = re.match(r"L:\s*(\d+)\s*/\s*(\d+)", l)
        if m and int(m.group(2)):
            unit = 16.0 * int(m.group(1)) / int(m.group(2))
            break
    tok_re = re.compile(
        r'\"([^\"]*)\"|([zZ])([\d/]*)|\[([^\]]+)\]([\d/]*)(-?)|([_^=]*[A-Ga-g][,\']*)([\d/]*)(-?)'
    )
    first = aligner._first_sound(lines, ticks_per_bar, unit, tok_re)
    return aligner.beat_clock(first, ticks_per_bar, beats_data.get("beats") or [],
                              beats_data.get("downbeats"), aligner._score_bpm(lines))


def section_spans(lines: list[dict], sections: list[tuple[str, float]], duration: float,
                  beats: dict | None = None, abc: str = "") -> list[tuple[str, float, float]]:
    """SheetSage's sections as (tag, start, end) in seconds: timed by the recording's detected beats when available,
    or laid over the song in proportion to their length otherwise, then each boundary snapped to the nearest pause in
    the singing."""
    if not sections or not duration:
        return []
    clock = _score_beat_clock(abc, beats) if (beats and abc) else None
    total = sum(length for _, length in sections)
    if clock and len(beats.get("beats") or []) >= total * 2:
        edges = []
        at_ticks = 0.0
        for _, length in sections:
            edges.append(max(0.0, clock(at_ticks)))
            at_ticks += length * 16.0
        edges.append(max(duration, clock(at_ticks)))
        # Start the first section at 0.0 so spoken intros before beat 0 stay in it.
        edges[0] = 0.0
    else:
        edges, at = [0.0], 0.0
        for _, length in sections:
            at += duration * length / total
            edges.append(at)
    for i in range(1, len(edges) - 1):
        edges[i] = _snap(edges[i], lines, edges[i - 1], edges[i + 1])
    return [(SECTION_TAGS[name], edges[i], edges[i + 1]) for i, (name, _) in enumerate(sections)]


def lyrics_text(blocks: list[tuple[str, list[str]]]) -> str:
    return "\n\n".join(f"[{tag}]" + ("\n" + "\n".join(sung) if sung else "") for tag, sung in blocks)


def merged_spans(bounds: list[tuple[str, float, float]]) -> list[tuple[str, float, float]]:
    """The sections as the lyrics are written: a section beside another of the same
    name is one, except a chorus, which comes round again."""
    merged: list[tuple[str, float, float]] = []
    for tag, start, end in bounds:
        if merged and merged[-1][0] == tag and tag != "Chorus":
            merged[-1] = (tag, merged[-1][1], end)
        else:
            merged.append((tag, start, end))
    return merged


# A heard line counts as spoken when the score has no sung note from this long before it starts to this long after it
# ends.  Sung lines are dense with notes, so the margin only has to cover the score drifting from the recording (a
# tempo that wanders, the transcriber's first beat) without calling a line beside the singing spoken.
SPOKEN_MARGIN = 2.0
_ABC_EVENT = re.compile(r'"[^"]*"|![^!]*!|\[[A-Za-z]:[^\]]*\]|(?P<acc>[\^_=]*)(?P<pitch>[A-Ga-gzxZ])(?P<oct>[,\']*)'
                        r'(?P<len>\d*(?:/+\d*)*)')


def vocal_onsets(abc: str, voice_name: str = "Vocal", beats: dict | None = None) -> list[float]:
    """When each note of the score's sung voice starts, in seconds from the score's start (by the recording's beat
    clock when `beats` is given, otherwise at the score's Q: tempo)."""
    from . import music
    text = abc or ""
    clock = _score_beat_clock(text, beats) if beats else None
    tempo = re.search(r"^Q:\s*(\d+)/(\d+)\s*=\s*(\d+(?:\.\d+)?)", text, re.M)
    if not clock and not tempo:
        return []
    unit = re.search(r"^L:\s*(\d+)/(\d+)", text, re.M)
    meter = re.search(r"^M:\s*(\d+)/(\d+)", text, re.M)
    seconds_per_whole = 0.0
    if tempo:
        beat = int(tempo.group(1)) / int(tempo.group(2))            # the beat in whole notes
        seconds_per_whole = 60.0 / float(tempo.group(3)) / beat
    length = int(unit.group(1)) / int(unit.group(2)) if unit else 1 / 8
    bar = int(meter.group(1)) / int(meter.group(2)) if meter else 1.0
    out, at, voice, started = [], 0.0, None, False
    for raw in text.splitlines():
        line = raw.strip()
        v = re.match(r"^V:\s*(\S+)", line)
        if v:
            voice = v.group(1)
            started = True
            continue
        if started and voice == voice_name and line.startswith("M:"):
            mm = re.match(r"^M:\s*(\d+)/(\d+)", line)
            if mm and int(mm.group(2)):
                bar = int(mm.group(1)) / int(mm.group(2))
            elif re.match(r"^M:\s*C\|?$", line):
                bar = 1.0
            continue
        if not started or voice != voice_name or not line or line.startswith("%") or re.match(r"^[A-Za-z]:", line):
            continue
        for found in _ABC_EVENT.finditer(line):
            tok = found.group(0)
            if tok.startswith("[M:"):
                mm = re.match(r"^\[M:\s*(\d+)/(\d+)\]", tok)
                if mm and int(mm.group(2)):
                    bar = int(mm.group(1)) / int(mm.group(2))
                continue
            pitch = found.group("pitch")
            if not pitch:
                continue
            if pitch == "Z":
                at += bar * int(found.group("len") or 1)
                continue
            if pitch not in "zx":
                out.append(clock(at * 16.0) if clock else at * seconds_per_whole)
            at += length * music.parse_abc_length(found.group("len"))
    return out


def mark_spoken(lines: list[dict], abc: str, beats: dict | None = None) -> tuple[list[dict], int]:
    """The heard lines, with each one the score has no singing under put in brackets, and how many.

    Whisper writes down speech as readily as singing: a spoken introduction, or talk in a music video, lands in the
    lyrics and is then matched to the sung notes, pushing every later word out of place.  The transcriber writes
    notes only where it hears a melody, so a line with no sung note near it was most likely spoken.  Brackets keep
    it in the lyrics for the person to judge, and the score's word matching (here and in the piano roll) passes over
    bracketed words."""
    onsets = vocal_onsets(abc, beats=beats)
    if not onsets:
        return lines, 0
    out, count = [], 0
    for line in lines:
        text = (line.get("text") or "").strip()
        start, end = line.get("start"), line.get("end")
        if (text and start is not None and end is not None and not text.startswith("(")
                and len(text.split()) >= 2
                and not any(start - SPOKEN_MARGIN <= t <= end + SPOKEN_MARGIN for t in onsets)):
            line = {**line, "text": f"({text})", "spoken": True}
            count += 1
        out.append(line)
    return out, count


def tag_lyrics(lines: list[dict], sections: list[tuple[str, float]], duration: float,
               beats: dict | None = None, abc: str = "") -> str:
    """Each sung line under the section playing when it starts, by SheetSage's
    sections (see section_spans).  Without sections (or when SheetSage only marks
    verses), repeated stanzas are promoted to [Chorus] via the repetition heuristic."""
    if not lines:
        return ""
    if not sections or not duration:
        _, kinds, _ = _group_line_blocks(lines)
        if "Chorus" in kinds:
            return heuristic_sections(lines)
        return "[Verse]\n" + "\n".join(l["text"] for l in lines)
    spans = merged_spans(section_spans(lines, sections, duration, beats=beats, abc=abc))
    blocks: list[tuple[str, list[str]]] = []
    for idx, (tag, start, end) in enumerate(spans):
        in_span = [l for l in lines if start <= (l["start"] + l["end"]) / 2 < end]
        # Lines past the last boundary (a rounding matter) join the last section.
        if idx == len(spans) - 1:
            in_span.extend(l for l in lines if (l["start"] + l["end"]) / 2 >= end)
        if tag == "Interlude":
            if not in_span:
                blocks.append(("Interlude", []))
                continue
            # [Interlude] carries no lines: split out any long instrumental stretches (>= INTERLUDE_GAP) as empty
            # [Interlude] blocks and put sung lines under [Bridge] so the render keeps the solo instrumental.
            runs: list[list[dict]] = [[in_span[0]]]
            for ln in in_span[1:]:
                if ln["start"] - runs[-1][-1]["end"] >= INTERLUDE_GAP:
                    runs.append([ln])
                else:
                    runs[-1].append(ln)
            if runs[0][0]["start"] - start >= INTERLUDE_GAP:
                blocks.append(("Interlude", []))
            for r_idx, run in enumerate(runs):
                if r_idx > 0:
                    blocks.append(("Interlude", []))
                blocks.append(("Bridge", [l["text"] for l in run]))
            if end - runs[-1][-1]["end"] >= INTERLUDE_GAP:
                blocks.append(("Interlude", []))
        else:
            blocks.append((tag, [l["text"] for l in in_span]))
    sung_tags = {tag for tag, sung in blocks if sung}
    if sung_tags == {"Verse"}:
        normed = [[_norm_line(l) for l in sung if _norm_line(l)] for _, sung in blocks]
        blocks = [
            ("Chorus" if sung and any(i != j and _block_overlap(normed[i], normed[j]) >= 0.6 for j in range(len(blocks)))
             else tag, sung)
            for i, (tag, sung) in enumerate(blocks)
        ]
    return lyrics_text(blocks)


# The trainer learns a song whole, so a song longer than its limit is cut for it (#7).
TRAIN_FADE = 3.0      # seconds a cut song fades out over, so it ends rather than stops
CUT_FLOOR = 0.6       # a section end earlier than this share of the limit keeps too little
LYRIC_HEAD = re.compile(r"(?m)^(?=\[[^\]\n]+\][ \t]*$)")


def training_cut(lines: list[dict], sections: list[tuple[str, float]], duration: float, limit: float,
                 lyrics: str = "") -> dict | None:
    """Where a song longer than `limit` seconds is cut for training, and what is sung
    up to there.  None when it fits.

    The cut is the end of the last section before the limit, so the song ends where a
    part of it does, and the words of the sections that are no longer heard go.
    Without a section end near enough, it is cut at the limit, as the trainer would."""
    if not duration or not limit or duration <= limit + 1:
        return None
    spans = merged_spans(section_spans(lines, sections, duration)) if sections else []
    ends = [end for _, _, end in spans if CUT_FLOOR * limit <= end <= limit]
    cut = max(ends) if ends else limit
    blocks = [b for b in LYRIC_HEAD.split(lyrics or "") if b.strip()]
    if len(blocks) < 2 or not lyrics.lstrip().startswith("["):
        return {"seconds": round(cut, 2), "lyrics": lyrics, "at_section": bool(ends)}
    # Each block of words starts where its section does; a draft the user has since
    # reshaped no longer matches, and its blocks are spread evenly over the song.
    starts = [start for _, start, _ in spans] if len(spans) == len(blocks) \
        else [duration * i / len(blocks) for i in range(len(blocks))]
    kept = [block for block, start in zip(blocks, starts) if start < cut - 0.05] or blocks[:1]
    return {"seconds": round(cut, 2), "lyrics": "".join(kept).rstrip() if len(kept) < len(blocks) else lyrics,
            "at_section": bool(ends)}


DEFAULT_DESCRIBE_INSTRUCTION = (
    "Describe this music for a music generator as one line of rich, comma-separated tags.\n"
    "Include specific details across each of these dimensions:\n"
    "- Specific subgenre and era (avoid generic labels like 'pop' or 'rock')\n"
    "- Exact lead instruments and playing techniques (e.g. pedal steel, electric piano, acoustic textures, specific synth/guitar timbres)\n"
    "- Rhythm, drum feel and bass groove (e.g. slow atmospheric groove, punchy acoustic drums, walking bass)\n"
    "- Vocal delivery and harmonies if present (or state instrumental)\n"
    "- Production aesthetics and mix character (e.g. analog tape warmth, vintage stereo panning, lush reverb, spacious production)\n"
    "- Mood and atmosphere\n"
    "Output ONLY the comma-separated tags on a single line."
)

DESCRIBE = DEFAULT_DESCRIBE_INSTRUCTION


def gemma_style_prompt(title: str = "", artist: str = "", lyrics_text: str = "") -> str:
    """Build a detailed prompt for Gemma audio-language analysis combining metadata with audio cues."""
    context = []
    if title and title.strip():
        context.append(f"Track: '{title.strip()}'" + (f" by {artist.strip()}" if artist and artist.strip() else ""))
    elif artist and artist.strip():
        context.append(f"Artist/Corpus: {artist.strip()}")
    if lyrics_text and lyrics_text.strip():
        # First 200 characters of lyrics give strong hints about genre, mood, and era
        context.append(f"Lyrics snippet:\n{lyrics_text.strip()[:200]}")
    header = ("\n".join(context) + "\n\n") if context else ""
    return f"{header}{DEFAULT_DESCRIBE_INSTRUCTION}"


# --------------------------------------------------------------- style and export
KEYS = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
MAJOR_PROFILE = np.array([6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19, 2.39, 3.66, 2.29, 2.88])
MINOR_PROFILE = np.array([6.33, 2.68, 3.52, 5.38, 2.60, 3.53, 2.54, 4.75, 3.98, 2.69, 3.34, 3.17])


def _krumhansl_key(chroma: np.ndarray) -> str | None:
    """Match a 12-bin pitch-class energy vector (C..B) against Krumhansl-Schmuckler profiles."""
    if chroma.shape != (12,) or float(np.std(chroma)) < 1e-9:
        return None
    best, best_score = None, -2.0
    for i in range(12):
        for mode, profile in (("major", MAJOR_PROFILE), ("minor", MINOR_PROFILE)):
            score = float(np.corrcoef(np.roll(profile, i), chroma)[0, 1])
            if np.isfinite(score) and score > best_score:
                best, best_score = f"{KEYS[i]} {mode}", score
    return best


def _numpy_chroma_and_bpm(y: np.ndarray, sr: int) -> tuple[np.ndarray, int | None]:
    """Fallback 12-bin STFT chroma and onset-autocorrelation BPM when librosa is not installed."""
    n_fft = 4096
    hop = max(1, sr // 20)
    chroma = np.zeros(12, dtype=np.float64)
    if len(y) >= n_fft:
        frames = (len(y) - n_fft) // hop + 1
        window = np.hanning(n_fft).astype(np.float32)
        freqs = np.fft.rfftfreq(n_fft, d=1.0 / sr)
        valid = (freqs >= 65.0) & (freqs <= 2093.0)
        pitches = np.round(69.0 + 12.0 * np.log2(np.maximum(freqs[valid], 1e-6) / 440.0)).astype(int) % 12
        mag_sum = np.zeros(int(valid.sum()), dtype=np.float64)
        step = max(1, frames // 200)
        for idx in range(0, frames, step):
            frame = y[idx * hop: idx * hop + n_fft] * window
            spec = np.abs(np.fft.rfft(frame))[valid]
            mag_sum += spec
        for pc in range(12):
            chroma[pc] = mag_sum[pitches == pc].sum()

    bpm = None
    env_hop = max(1, sr // 100)
    n_frames = len(y) // env_hop
    if n_frames > 400:
        rms = np.sqrt(np.mean(y[: n_frames * env_hop].reshape(n_frames, env_hop) ** 2, axis=1) + 1e-12)
        onset = np.maximum(0.0, np.diff(rms))
        onset = onset - onset.mean()
        if float(np.std(onset)) > 1e-7:
            fps = sr / env_hop
            ac = np.correlate(onset, onset, mode="full")[len(onset) - 1:]
            lo_lag = max(1, int(round(fps * 60.0 / 180.0)))
            hi_lag = min(len(ac) - 1, int(round(fps * 60.0 / 60.0)))
            if hi_lag > lo_lag:
                lags = np.arange(lo_lag, hi_lag + 1)
                bpms = 60.0 * fps / lags
                prior = np.exp(-0.5 * ((np.log2(bpms / 120.0)) / 0.5) ** 2)
                best_idx = int(np.argmax(ac[lags] * prior))
                bpm = int(round(float(bpms[best_idx])))
    return chroma, bpm


def audio_key_and_tempo(audio: Path | np.ndarray, sr: int = CHUNK_RATE) -> tuple[str | None, int | None]:
    """Detect musical key (Krumhansl-Schmuckler chroma profile) and BPM from an audio file or waveform.

    Uses librosa (`beat_track` + `chroma_cqt`) when available, with a pure-numpy STFT chroma and
    onset autocorrelation fallback when librosa is not installed.
    """
    try:
        if isinstance(audio, Path):
            if not audio.is_file():
                return None, None
            y = read_mono(audio)
            sr = CHUNK_RATE
        else:
            y = np.asarray(audio, dtype=np.float32).reshape(-1)
        if y.size == 0:
            return None, None
        y = y[: sr * 120]
        try:
            import librosa
            y22 = librosa.resample(y.astype(np.float32), orig_sr=sr, target_sr=22050) if sr != 22050 else y.astype(np.float32)
            tempo_val, _ = librosa.beat.beat_track(y=y22, sr=22050)
            tempo_num = float(np.atleast_1d(tempo_val)[0])
            bpm = int(round(tempo_num)) if tempo_num > 0 else None
            chroma = librosa.feature.chroma_cqt(y=y22, sr=22050).mean(axis=1)
            return _krumhansl_key(chroma), bpm
        except ImportError:
            chroma, bpm = _numpy_chroma_and_bpm(y, sr)
            return _krumhansl_key(chroma), bpm
    except Exception as exc:  # noqa: BLE001
        log.debug("audio key/tempo detection failed: %s", exc)
        return None, None


def key_and_tempo(abc: str, audio: Path | np.ndarray | None = None) -> tuple[str | None, int | None]:
    key = re.search(r"^K:\s*([A-G][#b]?m?)\b", abc or "", re.M)
    tempo = re.search(r"^Q:\s*\d+/\d+\s*=\s*(\d+)", abc or "", re.M)
    name = key.group(1) if key else None
    if name:
        name = name[:-1] + " minor" if name.endswith("m") else name + " major"
    bpm = int(tempo.group(1)) if tempo else None
    if audio is not None and (name is None or bpm is None):
        audio_key, audio_bpm = audio_key_and_tempo(audio)
        name = name or audio_key
        bpm = bpm or audio_bpm
    return name, bpm


NO_VOICE = "none"     # a corpus without vocals: the Voice menu's entry for it


def vocalless(voice: str | None) -> bool:
    return (voice or "").strip().lower() == NO_VOICE


def caption(trigger: str, description: str, voice: str, key: str | None, tempo: int | None,
            style_hint: str = "") -> str:
    """The style caption a trainer reads: the trigger word first, then the sound."""
    # "key of X" and "N BPM" are the forms the FS_Audio dataset builder looks for; with
    # them present it does not append its own, so the key is not stated twice.
    parts = [trigger.strip(), (style_hint or "").strip(), description.strip(),
             f"{voice} vocal" if voice and not vocalless(voice) else "", f"key of {key}" if key else "",
             f"{tempo} BPM" if tempo else ""]
    return ", ".join(p for p in parts if p)


def vocals_file(folder: Path) -> Path | None:
    """A corpus song's separated vocal: FLAC for songs separated now, WAV for those done before that."""
    for name in ("vocals.flac", "vocals.wav"):
        path = folder / name
        if path.is_file():
            return path
    return None


def song_dir(identity_id: str, song: dict) -> Path:
    return config.DATA_DIR / "identities" / identity_id / "songs" / f"{slugify(song['title'])}-{song['id']}"


# ------------------------------------------------------------------ cue sheets
# An album ripped to one file often comes with a .cue sheet that says where each
# track starts.  The tracks are cut into the app's own folder, never beside the album:
# the corpus folder is only ever read.
CUE_TIME = re.compile(r"^(\d+):(\d{1,2}):(\d{1,2})$")


def tracks_dir(identity_id: str) -> Path:
    return config.DATA_DIR / "identities" / identity_id / "tracks"


def is_track(path: Path) -> bool:
    """A track cut from an album by the app, in some corpus's own folder."""
    try:
        rel = path.resolve().relative_to((config.DATA_DIR / "identities").resolve())
    except ValueError:
        return False
    return len(rel.parts) >= 3 and rel.parts[1] == "tracks"


def _cue_text(path: Path) -> str:
    raw = path.read_bytes()
    for encoding in ("utf-8-sig", "cp1252"):
        try:
            return raw.decode(encoding)
        except UnicodeDecodeError:
            continue
    return raw.decode("latin-1")


def _unquote(value: str) -> str:
    value = value.strip()
    return value[1:-1] if len(value) >= 2 and value[0] == value[-1] == '"' else value


def parse_cue(text: str) -> list[dict]:
    """The files a cue sheet names, each with its tracks: number, title, performer
    and start in seconds (INDEX 01; a cue frame is 1/75 s)."""
    files, album_performer, current, track = [], "", None, None
    for raw in text.splitlines():
        line = raw.strip()
        word, _, rest = line.partition(" ")
        word = word.upper()
        if word == "FILE":
            name = rest.rsplit(" ", 1)[0] if rest.rstrip().endswith(('WAVE', 'MP3', 'AIFF', 'BINARY', 'MOTOROLA')) else rest
            current = {"file": _unquote(name), "tracks": []}
            files.append(current)
            track = None
        elif word == "TRACK" and current is not None:
            number = rest.split()[0] if rest.split() else "0"
            track = {"number": int(number) if number.isdigit() else len(current["tracks"]) + 1,
                     "title": "", "performer": album_performer, "start": None}
            current["tracks"].append(track)
        elif word == "TITLE" and track is not None:
            track["title"] = _unquote(rest)
        elif word == "PERFORMER":
            if track is not None:
                track["performer"] = _unquote(rest)
            else:
                album_performer = _unquote(rest)
        elif word == "INDEX" and track is not None:
            parts = rest.split()
            found = CUE_TIME.match(parts[1]) if len(parts) == 2 else None
            if found and parts[0] == "01":
                minutes, seconds, frames = (int(g) for g in found.groups())
                track["start"] = minutes * 60 + seconds + frames / 75
    for entry in files:
        entry["tracks"] = [t for t in entry["tracks"] if t["start"] is not None]
    return [entry for entry in files if entry["tracks"]]


def cue_for(audio: Path) -> dict | None:
    """The cue sheet beside an album file that splits it into tracks, if there is one.
    A sheet often names the file it was made for with another extension (a .wav
    later converted to .flac), so the name is matched without it."""
    try:
        sheets = sorted(p for p in audio.parent.iterdir() if p.is_file() and p.suffix.lower() == ".cue")
    except OSError:
        return None
    for sheet in sheets:
        try:
            entries = parse_cue(_cue_text(sheet))
        except (OSError, ValueError):
            continue
        for entry in entries:
            named = Path(entry["file"].replace("\\", "/")).name
            if named.lower() == audio.name.lower() or Path(named).stem.lower() == audio.stem.lower():
                if len(entry["tracks"]) >= 2:
                    return {"cue": sheet.name, "tracks": entry["tracks"]}
    return None


def split_album(audio: Path, tracks: list[dict], dest: Path) -> list[dict]:
    """Cut each track out of the album into dest as FLAC, named and tagged with its
    title.  Returns each track with its file."""
    dest.mkdir(parents=True, exist_ok=True)
    made = []
    for index, track in enumerate(tracks):
        end = tracks[index + 1]["start"] if index + 1 < len(tracks) else None
        title = track["title"] or f"Track {track['number']:02d}"
        name = f"{track['number']:02d} {re.sub(r'[^A-Za-z0-9 ._()-]+', '', title).strip()[:80] or 'Track'}.flac"
        out = dest / name
        cmd = ["ffmpeg", "-v", "error", "-y", "-ss", f"{track['start']:.3f}", "-i", str(audio)]
        if end is not None:
            cmd += ["-t", f"{end - track['start']:.3f}"]
        # The performer the sheet names goes with it, so the file says who it is.
        cmd += ["-map", "0:a:0", "-map_metadata", "-1", "-metadata", f"title={title}",
                *(["-metadata", f"artist={track['performer']}"] if track.get("performer") else []),
                "-c:a", "flac", str(out)]
        subprocess.run(cmd, capture_output=True, check=True, timeout=900)
        made.append({**track, "title": title, "path": out})
    return made


persona_dir = song_dir


def export_name(song: dict) -> str:
    return f"{slugify(song['title'])}-{song['id']}"

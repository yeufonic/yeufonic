"""Where files live in the data folder, and what the app reads from them: names,
the take.json sidecar, durations and waveform peaks."""
from __future__ import annotations

import itertools
import json
import logging
import math
import os
import re
import shutil
import struct
import subprocess
import tempfile
import time
from pathlib import Path

from . import config, writtenharmony
from .db import execute, get_setting, rows
from .winfiles import replace_file

log = logging.getLogger("yue2.library")


def slugify(text: str, limit: int = 40) -> str:
    """A short name a person can read, for use in a folder or file name."""
    text = re.sub(r"[^a-z0-9]+", "-", (text or "").strip().lower())
    return re.sub(r"-{2,}", "-", text).strip("-")[:limit].strip("-") or "untitled"


def take_folder(take_id: str, title: str) -> Path:
    """takes/<title>-<id>/ so the folder says what it holds and stays unique."""
    return config.TAKES_DIR / f"{slugify(title)}-{take_id}"


def take_audio_path(take_id: str, title: str) -> Path:
    return take_folder(take_id, title) / f"{slugify(title)}.flac"


def source_path(digest: str, filename: str, fallback: str, ext: str, folder: str | None = None) -> Path:
    """sources/<hash>-<original name><ext>, so the file still says what it was.
    If folder is specified, saves in sources/<folder>/."""
    name = slugify(Path(filename).stem if filename else fallback, 40)
    base = config.SOURCES_DIR / folder if folder else config.SOURCES_DIR
    return base / f"{digest[:16]}-{name}{ext}"



# A video brought in as a recording: only its sound is kept (`audio_from_video`).
VIDEO_TYPES = {".mp4", ".m4v", ".mov", ".mkv", ".webm", ".avi", ".wmv", ".mpg", ".mpeg", ".3gp"}


def audio_from_video(src: Path, dest: Path) -> bool:
    """The first sound track of the video at src, as a FLAC at dest: the sound as the video carries it, without
    being made worse by a second lossy encode.  False when the video has no sound."""
    probe = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=index",
                            "-of", "csv=p=0", str(src)], capture_output=True, text=True, timeout=60)
    if not probe.stdout.strip():
        return False
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-map", "0:a:0", "-vn", "-c:a", "flac",
                    "-map_metadata", "-1", str(dest)], capture_output=True, timeout=900, check=True)
    return True

def remove_tree(path: Path | None) -> None:
    """Delete a folder and everything in it.  A folder that is already gone is fine."""
    if path is None:
        return
    if path.is_dir():
        shutil.rmtree(path, ignore_errors=True)
    else:
        path.unlink(missing_ok=True)


def inside(path: Path, root: Path) -> bool:
    try:
        path.resolve().relative_to(root.resolve())
        return True
    except ValueError:
        return False


def _tune(abc: str) -> tuple:
    """What a score has played and sung, however it is written out: its notes in quarter notes, its chords and metres in
    order, and its tempo.  The words under it and its Harmony lane, which the engine is not given, are not part of it."""
    abc = writtenharmony.without(abc)
    score = writtenharmony.read(abc)
    quarter = score.beat / score.seconds_per_tick
    notes = sorted((n["voice"], round(n["start"] / quarter, 3), round(n["length"] / quarter, 3), n["pitch"]) for n in score.notes)
    chords, metres = ([name for name, _ in itertools.groupby(re.findall(mark, abc, re.M))]
                      for mark in (r'"([^"^_<>@][^"]*)"', r"^M:\s*(\S+)"))
    return notes, chords, metres, round(60 / score.beat)


def sung_score(take: dict) -> str | None:
    """The score a take's audio was made from, where the one it holds now plays or sings something else: an edit to a
    finished take's score is kept on the take, and its audio stays as it was.  None where they are the same, and for a
    recording, whose score was heard in it."""
    if not take.get("audio_path") or take.get("status") != "done" or take.get("kind") not in ("song", "cover", "instrumental"):
        return None
    try:
        sung = json.loads((Path(take["audio_path"]).parent / "take.json").read_text(encoding="utf-8")).get("score") or ""
    except (OSError, ValueError, AttributeError):
        return None
    return sung if sung.strip() and _tune(sung) != _tune(take.get("abc") or "") else None


def write_take_note(take: dict, audio: Path) -> None:
    """A sidecar, so a folder copied out of the library explains itself.  Its score is the one the audio was made from."""
    note = {
        "id": take["id"],
        "title": take["title"],
        "kind": take["kind"],
        "style": take.get("style"),
        "lyrics": take.get("lyrics"),
        "seed": take.get("seed"),
        "mode": take.get("mode"),
        "variety": take.get("variety"),
        "harmony": take.get("harmony"),
        "interpretation": take.get("interpretation"),
        "feel": take.get("feel") if take.get("kind") == "instrumental" else None,
        "checkpoint": take.get("checkpoint"),
        "engine": take.get("engine"),
        "duration": take.get("duration"),
        "created_at": take.get("created_at"),
        "source_id": take.get("source_id"),
        "audio": audio.name,
        "score": take.get("abc"),
        "app": "Yeufonic",
        "version": config.VERSION,
    }
    try:
        (audio.parent / "take.json").write_text(json.dumps(note, indent=2), encoding="utf-8")
    except OSError as exc:
        log.warning("could not write the take note: %s", exc)


# What a take's folder holds besides its audio, all made again when missing.
_REMADE = ("take.json", "*.peaks.json")
TAKE_FOLDER = re.compile(r"^(?:.+-)?([0-9a-f]{12})$")


def _clear_remade(folder: Path) -> None:
    """Drop the files a take's old folder can do without, and the folder if that
    empties it.  Audio is never removed here."""
    for pattern in _REMADE:
        for path in folder.glob(pattern):
            path.unlink(missing_ok=True)
    try:
        folder.rmdir()
    except OSError:
        pass


def _bring_along(have: Path, want: Path) -> None:
    """A renamed take's other audio moves with it: the file as rendered, when the take
    plays its normalised copy, and the as-rendered copy the first version of normalising kept.  Left
    behind, Normalise could not be undone."""
    for old, new in ((rendered_path(have), rendered_path(want)), (original_path(have), original_path(want))):
        if old != have and old.exists() and not new.exists():
            shutil.move(str(old), str(new))
    # The halves of a voiced take, where they were kept (jobs.voice_parts_folder, VOICE_KEEP_PARTS), and what a vocal
    # harmony was made from (jobs.harmony_parts).
    for folder in ("voice", "harmony"):
        parts, moved_to = have.parent / folder, want.parent / folder
        if have.parent != want.parent and parts.is_dir() and not moved_to.exists():
            shutil.move(str(parts), str(moved_to))
    _clear_remade(have.parent)


def rescue_stranded() -> int:
    """Put back a normalised take's file as rendered where a rename left it behind, in
    the take's old folder, before the rename brought it along.  Then tidy the old
    folders of takes, and of takes deleted, of what is made again when missing.
    Audio with no take to go to is left where it is."""
    takes = {take["id"]: take for take in rows("SELECT id, audio_path, normalised FROM takes")}
    moved = converted = 0
    if not config.TAKES_DIR.is_dir():
        return 0
    for folder in sorted(config.TAKES_DIR.iterdir()):
        found = TAKE_FOLDER.match(folder.name) if folder.is_dir() else None
        if not found:
            continue
        take = takes.get(found.group(1))
        audio = Path(take["audio_path"]) if take and take["audio_path"] else None
        if audio and audio.parent == folder:
            continue
        if audio and audio.exists():
            left = [path for path in folder.glob("*.flac")]
            wanted = None
            if is_normalised_file(audio):
                wanted = rendered_path(audio)
                left = [path for path in left if not is_normalised_file(path) and not path.stem.endswith(".original")]
            elif take["normalised"]:
                wanted = original_path(audio)      # normalised in place: converted below
                left = [path for path in left if path.stem.endswith(".original")]
            if wanted and not wanted.exists() and len(left) == 1:
                try:
                    shutil.move(str(left[0]), str(wanted))
                    moved += 1
                    converted += wanted == original_path(audio)
                    log.info("put back the file as rendered of take %s from %s", take["id"], folder.name)
                except OSError as exc:
                    log.warning("could not put back the file as rendered of take %s: %s", take["id"], exc)
        _clear_remade(folder)
    if converted:
        convert_old_normalised()
    return moved


def relayout() -> None:
    """Rename stored files after the thing they hold.  Runs on every start and does
    nothing once the names are right.  A renamed take moves to a folder named after
    its new title, and its file as rendered goes with it.  A take.json is only
    written when missing."""
    moved = 0

    for take in rows("SELECT * FROM takes"):
        have = Path(take["audio_path"]) if take["audio_path"] else None
        if not have or not have.exists():
            continue
        want = take_audio_path(take["id"], take["title"])
        if is_normalised_file(have):
            want = normalised_path(want)
        if have != want:
            take["abc"] = sung_score(take) or take["abc"]     # its note is written again in the new folder
            try:
                want.parent.mkdir(parents=True, exist_ok=True)
                if not want.exists():
                    shutil.move(str(have), str(want))
                    moved += 1
                    if have.parent != want.parent:
                        _bring_along(have, want)
                execute("UPDATE takes SET audio_path = ? WHERE id = ?", (str(want), take["id"]))
            except OSError as exc:
                log.warning("could not rename take %s: %s", take["id"], exc)
                continue
        if want.exists() and not (want.parent / "take.json").exists():
            take["audio_path"] = str(want)
            write_take_note(take, want)

    moved += rescue_stranded()

    for source in rows("SELECT * FROM sources"):
        have = Path(source["stored_path"])
        if not have.exists():
            continue
        want = source_path(source["sha256"], source["filename"], source["title"], have.suffix)
        if have == want:
            continue
        try:
            want.parent.mkdir(parents=True, exist_ok=True)
            if not want.exists():
                shutil.move(str(have), str(want))
                moved += 1
            execute("UPDATE sources SET stored_path = ? WHERE id = ?", (str(want), source["id"]))
        except OSError as exc:
            log.warning("could not rename source %s: %s", source["id"], exc)

    for item in rows("SELECT * FROM stem_sets WHERE folder IS NOT NULL"):
        have = Path(item["folder"])
        if not have.exists():
            continue
        want = have.parent / f"{slugify(item['title'])}-{item['id']}"
        if have == want:
            continue
        try:
            if not want.exists():
                shutil.move(str(have), str(want))
                moved += 1
            execute("UPDATE stem_sets SET folder = ? WHERE id = ?", (str(want), item["id"]))
        except OSError as exc:
            log.warning("could not rename stem set %s: %s", item["id"], exc)

    if moved:
        log.info("library relaid out, %d items renamed", moved)


# ------------------------------------------------------------------- audio info
def loudness(path: Path) -> float | None:
    """The average level of a file in dB, from ffmpeg's volumedetect.  A fifth of a
    second for a two minute take."""
    try:
        out = subprocess.run(["ffmpeg", "-v", "info", "-nostats", "-i", str(path), "-af", "volumedetect",
                              "-f", "null", "-"], capture_output=True, text=True, timeout=120).stderr
    except (subprocess.SubprocessError, OSError) as exc:
        log.warning("could not read the level of %s: %s", path.name, exc)
        return None
    found = re.search(r"mean_volume:\s*(-?[\d.]+|-inf) dB", out)
    if not found:
        return None
    return -120.0 if found.group(1) == "-inf" else round(float(found.group(1)), 1)


def fill_loudness() -> int:
    """Read the level of finished takes made before it was recorded.  It is the level
    as rendered, so a normalised take is read from the file kept from before."""
    done = 0
    for row in rows("SELECT id, audio_path FROM takes WHERE status = 'done' AND loudness IS NULL AND audio_path IS NOT NULL"):
        path = rendered_path(Path(row["audio_path"]))
        level = loudness(path) if path.exists() else None
        if level is not None:
            execute("UPDATE takes SET loudness = ? WHERE id = ?", (level, row["id"]))
            done += 1
    return done


# What a quiet take is brought up to.  Streaming services play at -14 LUFS, and a
# render that has not lost its footing lands about there.  The peak ceiling keeps
# the raised take from clipping.
NORMAL_LUFS = -14.0
NORMAL_PEAK = -1.0
# The levels Settings offers, as the setting stores them.
NORMAL_LEVELS = ("-16", "-14", "-11")


def normal_target() -> float:
    """The loudness Settings asks a normalised take to be, else the usual."""
    value = get_setting("normalise.level", None)
    return float(value) if value in NORMAL_LEVELS else NORMAL_LUFS


# A normalised take points at a louder copy beside the file as rendered, which is never
# changed.  Nothing is replaced while it may be open: Windows refuses to replace a file
# that a player, another tab or an editor is reading.
NORMALISED = ".normalised"


CAP_FADE = 4.0   # seconds faded at the end of a render the length cap stopped


def fade_out_end(rendered: Path, seconds: float = CAP_FADE, duration: float | None = None) -> None:
    """Fade out the end of a render the length cap cut off, in place.  The model does
    not always stop at the end of its score, and a take stopped by the cap otherwise
    ends mid-bar at full level."""
    flac_info = read_flac_streaminfo(rendered)
    if flac_info and (duration or flac_info.duration):
        dur = duration or flac_info.duration
        sample_fmt = "s16" if flac_info.bits_per_sample <= 16 else "s32"
    else:
        probe = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a:0", "-show_entries",
                                "stream=sample_fmt:format=duration", "-of", "json", str(rendered)],
                               capture_output=True, text=True, timeout=60, check=True)
        info = json.loads(probe.stdout)
        dur = duration or float(info["format"]["duration"])
        sample_fmt = (info.get("streams") or [{}])[0].get("sample_fmt", "s16")
    staged = rendered.with_name(f"{rendered.stem}.fading{rendered.suffix}")
    try:
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(rendered), "-af",
                        f"afade=t=out:st={max(0.0, dur - seconds):.3f}:d={seconds}",
                        "-sample_fmt", "s16" if sample_fmt.startswith("s16") else "s32", "-c:a", "flac", str(staged)],
                       capture_output=True, text=True, timeout=300, check=True)
        replace_file(staged, rendered)
    finally:
        staged.unlink(missing_ok=True)


def normalised_path(rendered: Path) -> Path:
    return rendered.with_name(f"{rendered.stem}{NORMALISED}{rendered.suffix}")


def is_normalised_file(audio: Path) -> bool:
    return audio.stem.endswith(NORMALISED)


def rendered_path(audio: Path) -> Path:
    """The file as rendered, whichever of the two a take points at."""
    return audio.with_name(audio.stem[:-len(NORMALISED)] + audio.suffix) if is_normalised_file(audio) else audio


def original_path(audio: Path) -> Path:
    """Where the first version of normalising kept the file as rendered, when it
    normalised a take in place.  Read only to convert such takes."""
    return audio.with_name(f"{audio.stem}.original{audio.suffix}")


def convert_old_normalised() -> int:
    """Takes normalised in place (song.flac louder, song.original.flac as rendered) get
    the present layout (song.flac as rendered, song.normalised.flac louder).  Runs at
    start, when nothing has the files open."""
    done = 0
    for take in rows("SELECT id, audio_path FROM takes WHERE normalised = 1 AND audio_path IS NOT NULL"):
        audio = Path(take["audio_path"])
        kept = original_path(audio)
        if is_normalised_file(audio) or not kept.exists() or not audio.exists():
            continue
        try:
            os.replace(audio, normalised_path(audio))
            os.replace(kept, audio)
        except OSError as exc:
            log.warning("could not convert normalised take %s: %s", take["id"], exc)
            continue
        execute("UPDATE takes SET audio_path = ? WHERE id = ?", (str(normalised_path(audio)), take["id"]))
        done += 1
    return done


class FlacStreamInfo:
    def __init__(
        self,
        sample_rate: int,
        channels: int,
        bits_per_sample: int,
        total_samples: int,
        pcm_md5: bytes | None = None,
    ):
        self.sample_rate = sample_rate
        self.channels = channels
        self.bits_per_sample = bits_per_sample
        self.total_samples = total_samples
        self.pcm_md5 = pcm_md5

    @property
    def duration(self) -> float | None:
        if self.sample_rate and self.total_samples:
            return round(self.total_samples / self.sample_rate, 2)
        return None


def read_flac_streaminfo(path: Path) -> FlacStreamInfo | None:
    """Read the 34-byte STREAMINFO metadata block from a FLAC header.
    Extracts sample_rate, channels, bits_per_sample, total_samples, and pcm_md5.
    Returns None if the file cannot be opened or is not a FLAC file."""
    try:
        with path.open("rb") as fh:
            head = fh.read(42)
        if len(head) >= 26 and head[:4] == b"fLaC":
            packed = int.from_bytes(head[18:26], "big")
            sample_rate = packed >> 44
            channels = ((packed >> 41) & 0x07) + 1
            bits = ((packed >> 36) & 0x1F) + 1
            total_samples = packed & ((1 << 36) - 1)
            md5 = head[26:42] if len(head) >= 42 else None
            return FlacStreamInfo(
                sample_rate=sample_rate or 48000,
                channels=channels,
                bits_per_sample=bits,
                total_samples=total_samples,
                pcm_md5=md5,
            )
    except OSError:
        pass
    return None


def measure_r128(path: Path) -> tuple[float, float, float] | None:
    """A take's integrated loudness (LUFS) and true peak (dBTP), from ffmpeg's ebur128 filter, and how far either
    may be off: it prints them to a tenth.  The same measures as loudnorm's first pass, in a fraction of the time,
    since loudnorm resamples the whole take to 192 kHz to find them.  None when ffmpeg says nothing readable."""
    try:
        out = subprocess.run(["ffmpeg", "-v", "info", "-nostats", "-i", str(path), "-af", "ebur128=peak=true:framelog=quiet",
                              "-f", "null", "-"], capture_output=True, text=True, timeout=300).stderr
    except (subprocess.SubprocessError, OSError):
        return None
    summary = out[out.rfind("Summary:"):] if "Summary:" in out else ""
    level = re.search(r"I:\s*(-?[\d.]+|-inf) LUFS", summary)
    peak = re.search(r"Peak:\s*(-?[\d.]+|-inf) dBFS", summary)
    if not level or not peak:
        return None
    # ebur128 gates at -70 LUFS and calls a silent take that rather than -inf, as loudnorm does: silence is silence.
    loud = float(level.group(1))
    return (loud if loud > -70.0 else float("-inf")), float(peak.group(1)), 0.1


def measure_loudnorm(path: Path, target: float) -> tuple[float, float, float] | None:
    """The same from loudnorm's first pass, which the normalising used alone before (an ffmpeg without ebur128)."""
    first = subprocess.run(["ffmpeg", "-v", "info", "-nostats", "-i", str(path), "-af",
                            f"loudnorm=I={target}:TP={NORMAL_PEAK}:print_format=json", "-f", "null", "-"],
                           capture_output=True, text=True, timeout=300).stderr
    found = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", first)
    if not found:
        return None
    measured = json.loads(found.group(0))
    return float(measured["input_i"]), float(measured["input_tp"]), 0.0


def normalise(rendered: Path, target: float = NORMAL_LUFS) -> Path:
    """Write a copy of a take at the target loudness beside the file as rendered, and
    return it.  The rendered file is only read, so doing it twice gives the same result.

    One gain for the whole take, so its quiet and loud parts keep their distance, then
    a fast limiter for any peaks that gain would push past the ceiling.  Not loudnorm's
    own second pass: where the gain would clip, it falls back to riding the level as the
    song plays, and on a take whose peaks are already high that swung the gain by 10 dB,
    heard as sudden dips."""
    measured = measure_r128(rendered) or measure_loudnorm(rendered, target)
    if not measured:
        raise RuntimeError("ffmpeg could not measure the take's loudness")
    loudness, peak, margin = measured
    if not math.isfinite(loudness):
        raise RuntimeError("the take is silent")
    gain = target - loudness
    chain = f"volume={gain:.2f}dB"
    if peak + gain > NORMAL_PEAK - margin:
        # Four times oversampled, so the peaks between samples are caught too, and a
        # tenth of a dB under the ceiling for what the resampling back adds.
        ceiling = 10 ** ((NORMAL_PEAK - 0.1) / 20)
        chain += f",aresample=192000,alimiter=limit={ceiling:.4f}:attack=5:release=50:level=0"
    flac_info = read_flac_streaminfo(rendered)
    rate = flac_info.sample_rate if flac_info else 48000
    bits = flac_info.bits_per_sample if flac_info else 16
    audio = normalised_path(rendered)
    staged = rendered.with_name(f"{rendered.stem}.normalising{rendered.suffix}")
    try:
        # Back at the rendered file's rate and depth: the filters work in floating
        # point, which FLAC would otherwise keep at 32 bits, twice the size.
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(rendered), "-af", chain,
                        "-ar", str(rate), "-sample_fmt", "s16" if bits <= 16 else "s32",
                        "-c:a", "flac", str(staged)],
                       capture_output=True, text=True, timeout=300, check=True)
        replace_file(staged, audio)
    finally:
        staged.unlink(missing_ok=True)
    return audio


def audio_duration(path: Path) -> float | None:
    """FLAC carries its length in the header, which is instant.  Anything else, or a
    FLAC that does not say, goes to ffprobe."""
    flac_info = read_flac_streaminfo(path)
    if flac_info and flac_info.duration is not None:
        return flac_info.duration
    try:
        out = subprocess.run(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
            capture_output=True, text=True, timeout=30, check=True,
        ).stdout.strip()
        return round(float(out), 2)
    except (OSError, subprocess.SubprocessError, ValueError) as exc:
        log.warning("ffprobe could not read %s: %s", path, exc)
        return None


# ---------- a saved take's tags ----------
# A take handed over by Save says what it is and what made it.  ComfyUI's own tags
# (the job's graph, as 'prompt') ride along, as they always have.
MADE_WITH = "Made with Yeufonic"


def sung_words(kind: str | None, lyrics: str | None) -> str | None:
    """The lyrics as the take has them, section tags and all.  None when nothing is
    sung: an instrumental, or a structure of section tags alone."""
    text = (lyrics or "").strip()
    if kind == "instrumental":
        return None
    words = [line for line in text.splitlines() if line.strip() and not re.fullmatch(r"\s*\[[^\]]*\]\s*", line)]
    return text if words else None


def file_tags(path: Path) -> dict[str, str]:
    try:
        out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format_tags", "-of", "json", str(path)],
                             capture_output=True, text=True, timeout=30, check=True).stdout
        return json.loads(out).get("format", {}).get("tags", {}) or {}
    except (OSError, subprocess.SubprocessError, ValueError):
        return {}


def _id3_frame(frame_id: str, body: bytes) -> bytes:
    return frame_id.encode("ascii") + len(body).to_bytes(4, "big") + b"\0\0" + body


def _utf16(text: str) -> bytes:
    return text.encode("utf-16")   # with its byte order mark, as ID3v2.3 wants


def id3_tag(title: str, lyrics: str | None, extra: dict[str, str], music: dict[str, str] | None = None,
            artist: str = "", cover: bytes | None = None) -> bytes:
    """An ID3v2.3 tag, written here because ffmpeg can only put a comment or lyrics in
    a custom TXXX frame, which players do not show.  v2.3 rather than v2.4 because it
    is the one every player reads.  Lyrics are marked 'XXX', language unknown.  `music`
    is the tempo and key a DAW or DJ program reads (music_tags)."""
    software = f"Yeufonic {config.VERSION}"
    frames = [_id3_frame("TIT2", b"\x01" + _utf16(title)),
              *([_id3_frame("TPE1", b"\x01" + _utf16(artist))] if artist else []),
              _id3_frame("TENC", b"\x01" + _utf16(software)),
              _id3_frame("TSSE", b"\x01" + _utf16(software)),
              _id3_frame("COMM", b"\x01eng" + _utf16("") + b"\0\0" + _utf16(MADE_WITH))]
    music = music or {}
    if music.get("bpm"):
        frames.append(_id3_frame("TBPM", b"\x00" + music["bpm"].encode("ascii")))
    if music.get("key"):
        frames.append(_id3_frame("TKEY", b"\x00" + music["key"].encode("ascii")))
    if lyrics:
        frames.append(_id3_frame("USLT", b"\x01XXX" + _utf16("") + b"\0\0" + _utf16(lyrics)))
    for key, value in extra.items():
        frames.append(_id3_frame("TXXX", b"\x01" + _utf16(key) + b"\0\0" + _utf16(value)))
    if cover:   # the front cover: encoding, MIME type, picture type 3, no description
        frames.append(_id3_frame("APIC", b"\x00image/jpeg\0\x03\0" + cover))
    body = b"".join(frames)
    size = bytes((len(body) >> shift) & 0x7F for shift in (21, 14, 7, 0))
    return b"ID3\x03\x00\x00" + size + body


def vorbis_comments(fields: list[tuple[str, str]]) -> bytes:
    """A FLAC's tag block, written here because ffmpeg renames COMMENT to DESCRIPTION,
    a field players rarely show.  The vendor string is what reads as the encoder."""
    vendor = f"Yeufonic {config.VERSION}".encode()
    body = len(vendor).to_bytes(4, "little") + vendor + len(fields).to_bytes(4, "little")
    for key, value in fields:
        entry = f"{key}={value}".encode()
        body += len(entry).to_bytes(4, "little") + entry
    return body


def flac_picture(jpeg: bytes) -> bytes:
    """A FLAC PICTURE block's body: the front cover (type 3), a JPEG, its size read from the file."""
    width = height = 0
    at = 2
    while at + 9 < len(jpeg):           # the size is in the first start-of-frame marker
        if jpeg[at] != 0xFF:
            break
        marker, size = jpeg[at + 1], int.from_bytes(jpeg[at + 2:at + 4], "big")
        if marker in (0xC0, 0xC1, 0xC2):
            height, width = int.from_bytes(jpeg[at + 5:at + 7], "big"), int.from_bytes(jpeg[at + 7:at + 9], "big")
            break
        at += 2 + size
    mime = b"image/jpeg"
    return (struct.pack(">II", 3, len(mime)) + mime + struct.pack(">I", 0)
            + struct.pack(">IIIII", width, height, 24, 0, len(jpeg)) + jpeg)


def cover_jpeg(picture: Path, size: int = 1000) -> bytes | None:
    """The take's picture as a JPEG for a file's tags, no larger than size: what players show as the cover.  A
    picture's clear parts come out black, as in the video."""
    try:
        done = subprocess.run(["ffmpeg", "-v", "error", "-i", str(picture), "-frames:v", "1",
                               "-vf", f"premultiply=inplace=1,scale='min({size},iw)':-2,format=yuvj420p",
                               "-q:v", "3", "-f", "image2pipe", "-c:v", "mjpeg", "pipe:1"],
                              capture_output=True, timeout=60, check=True)
    except (subprocess.SubprocessError, OSError) as exc:
        log.warning("Could not make the cover for a saved file from %s: %s", picture.name, exc)
        return None
    return done.stdout if done.stdout[:2] == b"\xff\xd8" else None


def set_flac_comments(path: Path, fields: list[tuple[str, str]], picture: bytes | None = None) -> None:
    """Swap a FLAC's tag block for one holding fields, and with picture, its pictures for that one.  The other
    blocks, and the audio after them, are left as they are."""
    data = path.read_bytes()
    if data[:4] != b"fLaC":
        raise OSError(f"{path.name} is not a FLAC")
    blocks, at, last = [], 4, False
    while not last:
        last, kind = bool(data[at] & 0x80), data[at] & 0x7F
        size = int.from_bytes(data[at + 1:at + 4], "big")
        if kind != 4 and not (picture and kind == 6):   # 4 is VORBIS_COMMENT, the tag block; 6 is PICTURE
            blocks.append((kind, data[at + 4:at + 4 + size]))
        at += 4 + size
    blocks.insert(1, (4, vorbis_comments(fields)))   # STREAMINFO stays first
    if picture:
        blocks.insert(2, (6, picture))
    head = b"".join(bytes([kind | (0x80 if i == len(blocks) - 1 else 0)]) + len(body).to_bytes(3, "big") + body
                    for i, (kind, body) in enumerate(blocks))
    path.write_bytes(b"fLaC" + head + data[at:])


# Tags a DAW or DJ program reads for tempo and key, set from the score; a source file's own are dropped for them.
MUSIC_TAG_NAMES = {"bpm", "tbpm", "initialkey", "tkey", "key"}


def music_tags(abc: str | None) -> dict[str, str]:
    """The tempo and key a score states, as tags: {"bpm": "92", "key": "F#m"}.  Either is left out when the
    score has none, more than one key, or a mode other than major or minor."""
    from . import transpose        # here, not at the top: transpose is only needed when a file is handed over
    tags: dict[str, str] = {}
    if not abc:
        return tags
    tempo = re.search(r"^Q:\s*1/4\s*=\s*(\d+)", abc, re.M)
    if tempo:
        tags["bpm"] = tempo.group(1)
    key = transpose.plan_key(abc)
    if key:
        tonic, minor, sharps = key
        tags["key"] = transpose.key_name(tonic, minor, sharps < 0)
    return tags


def run_ffmpeg(cmd: list[str], timeout: float, progress=None, seconds: float | None = None) -> None:
    """ffmpeg, as subprocess.run(check=True) would run it; with `progress` (a callable taking 0..1) and the length
    being written, it is told how far the file has got, from ffmpeg's own -progress lines."""
    if progress is None or not seconds:
        subprocess.run(cmd, capture_output=True, timeout=timeout, check=True)
        return
    full = [cmd[0], "-progress", "pipe:1", "-nostats", *cmd[1:]]
    proc = subprocess.Popen(full, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    started = time.monotonic()
    try:
        for line in proc.stdout:
            if line.startswith(("out_time_us=", "out_time_ms=")):
                try:
                    done = int(line.split("=", 1)[1]) / 1e6
                except ValueError:
                    continue
                progress(max(0.0, min(1.0, done / seconds)))
            if time.monotonic() - started > timeout:
                proc.kill()
                raise subprocess.TimeoutExpired(full, timeout)
        err = proc.stderr.read()
        if proc.wait() != 0:
            raise subprocess.CalledProcessError(proc.returncode, full, stderr=err)
    finally:
        if proc.poll() is None:
            proc.kill()


def end_fade_filter(src: Path, seconds: float | None) -> list[str]:
    """ffmpeg's arguments for a take's end fade (chosen in the player): its last `seconds` brought down to silence, as the
    player plays it.  None when there is none, or the take is too short to say where it ends."""
    if not seconds or seconds <= 0:
        return []
    total = audio_duration(src)
    if not total:
        return []
    seconds = min(float(seconds), total)
    return ["-af", f"afade=t=out:st={max(0.0, total - seconds):.3f}:d={seconds:.3f}"]


def tagged_copy(src: Path, dest: Path, fmt: str, codec: list[str] | None, title: str,
                lyrics: str | None, music: dict[str, str] | None = None, progress=None,
                end_fade: float | None = None, artist: str = "", cover: bytes | None = None) -> None:
    """The take at src as a file to hand over, in fmt, with its tags.  A FLAC is copied
    rather than encoded again.  WAV has nowhere for lyrics, and ffmpeg's own tags suit it.
    `music` is the tempo and key from the score (music_tags), for a DAW or DJ program.
    Nothing here changes the sound: a mastered file is rendered by the rack in the browser,
    the same chain that plays it, and arrives here already processed."""
    music = music or {}
    fade = end_fade_filter(src, end_fade)
    carried = {k: v for k, v in file_tags(src).items()
               if k.lower() != "encoder" and not (music and k.lower() in MUSIC_TAG_NAMES)
               and not (artist and k.lower() == "artist")}

    if fmt == "wav":     # (no room for a picture in a WAV's tags)
        run_ffmpeg(["ffmpeg", "-v", "error", "-y", "-i", str(src), *fade, *(codec or []),
                    "-metadata", f"title={title}", "-metadata", f"comment={MADE_WITH}",
                    *(["-metadata", f"artist={artist}"] if artist else []),
                    "-metadata", f"encoded_by=Yeufonic {config.VERSION}", str(dest)],
                   300, progress, audio_duration(src) if progress else None)
        return

    # No tags from ffmpeg: the app writes them.  For an MP3, -write_id3v2 0 still
    # leaves a v2.4 tag naming ffmpeg; -id3v2_version 0 leaves none.
    untagged = ["-map_metadata", "-1"] + (["-id3v2_version", "0"] if fmt == "mp3" else [])

    if fmt == "flac":
        info = read_flac_streaminfo(src)
        if info:
            chosen_codec = codec or ["-c", "copy"]
        else:
            chosen_codec = codec or ["-c:a", "flac"]
    else:
        chosen_codec = codec or ["-c", "copy"]
    if fade and chosen_codec == ["-c", "copy"]:      # a fade is a new encode: FLAC again, which loses nothing
        chosen_codec = ["-c:a", "flac"]

    run_ffmpeg(["ffmpeg", "-v", "error", "-y", "-i", str(src), *fade, *chosen_codec, *untagged, str(dest)],
               300, progress, audio_duration(src) if progress else None)
    if fmt == "mp3":
        dest.write_bytes(id3_tag(title, lyrics, carried, music, artist=artist, cover=cover) + dest.read_bytes())
        return
    fields = [("TITLE", title), ("COMMENT", MADE_WITH)]
    if artist:
        fields.append(("ARTIST", artist))
    if music.get("bpm"):
        fields.append(("BPM", music["bpm"]))
    if music.get("key"):
        fields.append(("INITIALKEY", music["key"]))
    if lyrics:
        fields.append(("LYRICS", lyrics))
    set_flac_comments(dest, fields + list(carried.items()), picture=flac_picture(cover) if cover else None)



def video_copy(src: Path, picture: Path, dest: Path, title: str, lyrics: str | None, progress=None,
               end_fade: float | None = None) -> None:
    """The take at src as an MP4 that shows its picture for the length of the song: a file that messaging apps
    such as WhatsApp send and play as a video, where an audio file goes as a document.  H.264 and AAC, which
    phones play everywhere.  The picture is one frame a second, with a keyframe every ten minutes: it never
    changes, so the picture costs about as much as a cover image.  Transparent parts of an older picture (cut
    out from its background) come out black."""
    seconds = audio_duration(src)
    fade = end_fade_filter(src, end_fade)
    length = ["-t", f"{seconds:.3f}"] if seconds else ["-shortest"]
    tags = ["-metadata", f"title={title}", "-metadata", f"comment={MADE_WITH}"]
    if lyrics:
        tags += ["-metadata", f"lyrics={lyrics}"]
    run_ffmpeg(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-framerate", "1", "-i", str(picture),
                "-i", str(src), "-map", "0:v", "-map", "1:a", *length,
                "-vf", "premultiply=inplace=1,scale=trunc(iw/2)*2:trunc(ih/2)*2,format=yuv420p",
                "-c:v", "libx264", "-preset", "veryfast", "-tune", "stillimage", "-crf", "20", "-g", "600",
                *fade,
                "-c:a", "aac", "-b:a", "192k", "-map_metadata", "-1", *tags, "-movflags", "+faststart",
                str(dest)],
               900, progress, seconds)

def karaoke_video_mux(
    video_in: Path,
    audio_in: Path,
    dest: Path,
    codec: str,
    fps: int,
    title: str,
    lyrics: str | None,
    end_fade: float | None = None,
) -> None:
    """Mux a rendered karaoke video stream (raw Annex-B H.264 or MJPEG) with the take's audio
    into a faststart MP4 with AAC audio and metadata tags."""
    seconds = audio_duration(audio_in)
    fade = end_fade_filter(audio_in, end_fade)
    length = ["-t", f"{seconds:.3f}"] if seconds else []
    tags = ["-metadata", f"title={title}", "-metadata", f"comment={MADE_WITH}"]
    if lyrics:
        tags += ["-metadata", f"lyrics={lyrics}"]
    if codec == "h264":
        v_in = ["-fflags", "+genpts", "-r", str(fps), "-f", "h264", "-i", str(video_in)]
        v_enc = ["-c:v", "copy"]
    else:
        v_in = ["-framerate", str(fps), "-f", "mjpeg", "-i", str(video_in)]
        v_enc = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p"]
    run_ffmpeg(
        [
            "ffmpeg", "-v", "error", "-y",
            *v_in,
            "-i", str(audio_in),
            "-map", "0:v:0", "-map", "1:a:0",
            *length,
            *v_enc,
            *fade,
            "-c:a", "aac", "-b:a", "256k",
            "-map_metadata", "-1",
            *tags,
            "-movflags", "+faststart",
            str(dest),
        ],
        900,
    )


def animation_copy(video: Path, src: Path, dest: Path, title: str, lyrics: str | None, start: float, length: float,
                   whole: bool, end_fade: float | None = None) -> None:
    """A music video (one without sound, from the engine) with the take's audio from `start` for `length`
    seconds: the whole take with its end fade as the player plays it, or a clip faded in and out.  H.264 is copied
    as the engine wrote it; the audio is AAC."""
    tags = ["-metadata", f"title={title}", "-metadata", f"comment={MADE_WITH}"]
    if lyrics and whole:
        tags += ["-metadata", f"lyrics={lyrics}"]
    if whole:
        fade = end_fade_filter(src, end_fade)
    else:
        fade = ["-af", f"afade=t=in:d=0.3,afade=t=out:st={max(0.0, length - 1.5):.3f}:d=1.5"]
    run_ffmpeg(["ffmpeg", "-v", "error", "-y", "-i", str(video), "-ss", f"{start:.3f}", "-t", f"{length:.3f}",
                "-i", str(src), "-map", "0:v", "-map", "1:a", "-c:v", "copy", *fade, "-c:a", "aac", "-b:a", "192k",
                "-shortest", "-map_metadata", "-1", *tags, "-movflags", "+faststart", str(dest)], 600)


def remux_animation_audio(video: Path, src: Path, dest: Path, title: str, lyrics: str | None,
                          end_fade: float | None = None) -> None:
    """Replace an animated MP4's audio stream with `src` (e.g. a Mastering Rack 24-bit WAV) while copying H.264
    frames untouched (-c:v copy)."""
    tags = ["-metadata", f"title={title}", "-metadata", f"comment={MADE_WITH}"]
    if lyrics:
        tags += ["-metadata", f"lyrics={lyrics}"]
    fade = end_fade_filter(src, end_fade)
    run_ffmpeg(["ffmpeg", "-v", "error", "-y", "-i", str(video), "-i", str(src),
                "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy", *fade, "-c:a", "aac", "-b:a", "256k",
                "-shortest", "-map_metadata", "-1", *tags, "-movflags", "+faststart", str(dest)], 600)

# The waveform the player draws.  Computed once on the server from an 8 kHz mono
# decode, instead of the browser decoding the whole file to float PCM on every play.
PEAK_COLUMNS = 1024
PEAK_RATE = 8000


def peaks_path(audio: Path) -> Path:
    return audio.with_name(audio.stem + ".peaks.json")


def vocal_path(recording: Path) -> Path:
    """A recording's separated vocal, kept beside it once lyrics have been heard.

    The vocal depends only on the recording, which never changes, and the
    separation model, which the lyrics job fixes, so separating it a second time
    gives the same file and costs most of the job's time.  FLAC: lossless, as the
    listening needs, and about half the size of the WAV the separator writes."""
    return recording.with_name(recording.stem + ".vocals.flac")


def words_path(recording: Path) -> Path:
    """Every word Whisper heard in a recording's separated vocal, with its times, kept when its lyrics are heard
    (save_heard_words): a cover's words are put on the notes they are sung on by them."""
    return recording.with_name(recording.stem + ".vocals.words.json")


def save_heard_words(recording: Path, words: list) -> None:
    """The words heard in a recording's vocal ([[start, end, word], ...], seconds), stamped with the vocal they were
    heard in, so a vocal separated again is not read with another's times."""
    vocal = vocal_path(recording)
    info = vocal.stat()
    file = words_path(recording)
    tmp = file.with_name(file.name + ".tmp")
    tmp.write_text(json.dumps({"stamp": [info.st_size, info.st_mtime_ns], "words": words}), encoding="utf-8")
    os.replace(tmp, file)


def heard_words(recording: Path) -> list | None:
    """The words kept by save_heard_words, or None when there are none for the vocal beside the recording now."""
    try:
        saved = json.loads(words_path(recording).read_text(encoding="utf-8"))
        info = vocal_path(recording).stat()
    except (OSError, ValueError):
        return None
    if saved.get("stamp") != [info.st_size, info.st_mtime_ns] or not isinstance(saved.get("words"), list):
        return None
    return saved["words"]


def kept_beside(recording: Path) -> list[Path]:
    """What the app keeps beside a recording, to go when the recording does."""
    return [peaks_path(recording), vocal_path(recording), words_path(recording)]


def compute_peaks(audio: Path) -> dict:
    import numpy as np

    raw = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", str(audio), "-ac", "1", "-ar", str(PEAK_RATE), "-f", "f32le", "-"],
        capture_output=True, timeout=300, check=True,
    ).stdout
    data = np.abs(np.frombuffer(raw, dtype=np.float32))
    if data.size < PEAK_COLUMNS:
        data = np.pad(data, (0, PEAK_COLUMNS - data.size))
    per = data.size // PEAK_COLUMNS
    frames = data[: per * PEAK_COLUMNS].reshape(PEAK_COLUMNS, per)
    peaks = frames.max(axis=1)
    rms = np.sqrt((frames.astype(np.float64) ** 2).mean(axis=1))

    def norm(values):
        top = float(values.max()) or 1.0
        return [round(float(v) / top, 3) for v in values]

    return {"columns": PEAK_COLUMNS, "peaks": norm(peaks), "rms": norm(rms)}


def ensure_peaks(audio: Path) -> dict | None:
    """Read the cached peaks for a file, computing them the first time."""
    cache = peaks_path(audio)
    try:
        if cache.exists() and cache.stat().st_mtime >= audio.stat().st_mtime:
            try:
                return json.loads(cache.read_text(encoding="utf-8"))
            except (OSError, ValueError):
                # Corrupt or truncated cache: recompute and replace it cleanly.
                pass
        result = compute_peaks(audio)
        payload = json.dumps(result, separators=(",", ":"))
        fd, tmp_name = tempfile.mkstemp(dir=cache.parent, prefix=f".{cache.name}.", suffix=".tmp")
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as handle:
                handle.write(payload)
            os.replace(tmp_name, cache)
        except OSError:
            try:
                os.unlink(tmp_name)
            except OSError:
                pass
        return result
    except (OSError, subprocess.SubprocessError, ValueError) as exc:
        log.warning("peaks failed for %s: %s", audio, exc)
        return None

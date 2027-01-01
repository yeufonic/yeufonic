"""Music videos: a take's video made by the video model (LTX-2.5), run in the GPU lane.

A video is planned as shots (animation.ltx_plan), each kept on disk as it is made, with a plan.json that says how it
was made: the settings and pictures it started from are kept there too, so a shot made again, a video carried on or
finished in high quality later looks like the rest of it, whatever has been changed in the Storyboard since.

`make` runs a video job: a new one, one carried on, one finished in high quality, or changes to its shots.  The other
jobs here (`draw_angles`, `draw_scenes`, `draw_portrait`, `write_storyline`, `choose_cuts`) are what the Storyboard
asks for; they run in the same lane, so they wait their turn behind a song rather than being refused."""
from __future__ import annotations

import asyncio
import contextlib
import hashlib
import json
import logging
import os
import random
import re
import shutil
import statistics
import subprocess
import tempfile
import threading
import time
import uuid
from collections import Counter
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np

from . import animation, artwork, clicktrack, config, dynamics, forced_align, jobs, language, library, llm, singer_details, stems, treatments, vocalharmony, voices
from .db import bump_average
from .winfiles import replace_file

log = logging.getLogger("yue2.video")


# ------------------------------------------------------------------------------------------------ the song

@dataclass
class Song:
    """When things happen in a take: what a video is cut to."""
    words: str
    lines: list[dict[str, Any]]
    sync_source: str
    beats: dict[str, Any] | None
    total: float
    sections: list[dict[str, Any]]
    cues: list[dict[str, Any]]      # the sections as the Storyboard names them, each with the words sung in it
    drives: list[dict[str, Any]] | None = None      # how hard it drives, stretch by stretch (dynamics.py), once measured


def song_of(take: Any, settings: dict | None = None, *, sync: dict | None = None, beats: dict | None = None, total: float | None = None) -> Song:
    """What is known of the take's timing now (nothing is worked out: `sync` and `beats` where they just were).  Who sings
    what is by the lyrics alone, unless the video's `settings` are given: they may have added a second singer."""
    audio = Path(take["audio_path"]) if take["audio_path"] else None
    audio = audio if audio and audio.is_file() else None
    words = library.sung_words(take["kind"], take["lyrics"])
    sync = sync or (forced_align.load_sync(audio, words) if audio and words else None)
    lines, source = animation.sung_lines_with_source(take["abc"], words, audio_path=audio, sync=sync)
    lines = animation.with_voices(lines, words, take["style"], _pitch_heard(take["id"], audio) if audio else None, settings)
    beats = beats or (animation.load_cached_beats(audio, take["abc"]) if audio else None)
    scored = (animation.timing_of(take["abc"]) or {}).get("sections") or []
    total = float(total or take["duration"] or 0) or (scored[-1]["start"] + 30.0 if scored else 0.0)
    sections = animation.sections_for_take(take["abc"], total, lines, beats=beats, sync=sync) if total else []
    cues = animation.cue_sections(sections, total)
    for c in cues:
        sung = animation.sung_in(c["start"], c["end"], lines) if lines else ""
        c["sung"], c["words"] = bool(sung), sung[:220]
    got = dynamics.load(_measured_at(take["id"]), audio) if audio else None
    return Song(words, lines, source, beats, total, sections, cues,
                dynamics.stretches(got, (beats or {}).get("downbeats")) if got else None)


VOICE_STEP = 0.05      # seconds between the pitches kept of a song's voice


def _voice_stamp(vocal: Path) -> list[int]:
    return [int(vocal.stat().st_size), int(vocal.stat().st_mtime_ns)]


def _pitch_heard(take_id: str, audio: Path) -> Callable[[float, float], float] | None:
    """The pitch sung between two times of a take, in Hz (0 where there is hardly any), once its voice was listened to."""
    vocal, kept = cached_vocal(take_id, audio), animation.folder(take_id) / "voices.json"
    try:
        saved = json.loads(kept.read_text(encoding="utf-8")) if vocal else {}
        if not vocal or saved.get("stamp") != _voice_stamp(vocal):
            return None
        track = [float(hz) for hz in saved["hz"]]
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        return None

    def pitch(at: float, until: float) -> float:
        held = [hz for hz in track[max(0, int(at / VOICE_STEP)):max(0, int(until / VOICE_STEP)) + 1] if hz]
        return statistics.median(held) if len(held) >= 5 else 0.0
    return pitch


def _voices_unsaid(take: dict, settings: dict | None) -> bool:
    """Whether a song has two singers and lines that nothing says the singer of."""
    words = library.sung_words(take["kind"], take["lyrics"]) or ""
    return bool(animation.voices_in(words, take["style"], settings)[1]) and not all(ln["cue"] for ln in voices.sung_lines(words))


async def hear_voices(take: dict, settings: dict | None = None) -> None:
    """Listen to the pitch of a song's voice, once, where it has two singers but its lyrics do not say who sings every
    line: whoever sings the others is heard.  Needs the voice by itself; without it they are not told apart."""
    audio = Path(take["audio_path"] or "")
    if not audio.is_file() or not _voices_unsaid(take, settings):
        return
    vocal = cached_vocal(take["id"], audio)
    if not vocal or _pitch_heard(take["id"], audio):
        return

    def listen() -> None:
        rate = 16000
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(vocal), "-ac", "1", "-ar", str(rate), "-f", "f32le", "-"],
                             check=True, capture_output=True, timeout=300).stdout
        _, hz = vocalharmony.track_pitch(np.frombuffer(raw, np.float32), rate)
        step = int(round(VOICE_STEP / vocalharmony.HOP))
        kept = animation.folder(take["id"]) / "voices.json"
        kept.parent.mkdir(parents=True, exist_ok=True)
        kept.write_text(json.dumps({"stamp": _voice_stamp(vocal), "hz": [round(float(x)) for x in hz[::step]]}), encoding="utf-8")

    try:
        await asyncio.to_thread(listen)
    except Exception as exc:  # noqa: BLE001
        log.warning("The voices of take %s could not be told apart (%s), so who sings a line with no cue is not known", take["id"], exc)


def _measured_at(take_id: str) -> Path:
    return animation.folder(take_id) / "dynamics.json"


async def measure_song(take: dict, settings: dict) -> None:
    """Measure how loud and busy the song is all through, once, for a look that follows it."""
    audio = Path(take["audio_path"] or "")
    if not (treatments.get(settings.get("ltx_treatment")) or {}).get("follows") or not audio.is_file():
        return
    try:
        await asyncio.to_thread(dynamics.measured, _measured_at(take["id"]), audio)
    except Exception as exc:  # noqa: BLE001
        log.warning("The loudness of take %s could not be measured (%s), so its video goes by the names of its sections", take["id"], exc)


def plan_of(take_id: str, settings: dict, song: Song) -> list[dict[str, Any]]:
    """The whole song's shots, for these settings."""
    if song.total <= 0:
        return []
    plan = animation.ltx_plan(take_id, settings, song.sections, 0.0, song.total, song.lines, beats=song.beats, drives=song.drives)
    _set_moods(plan, settings, _duo(_take(take_id), settings) if settings.get("ltx_singer_2") else ())
    return plan


def _set_moods(parts: list[dict[str, Any]], settings: dict, duo: tuple[str, ...]) -> None:
    """Have the singer's shots sung in the moods set.  One the person wrote every word of is left to say its own, but
    where a mood was picked for that shot."""
    for part in parts:
        if part["camera"] == "singer" and ("mood" in part or not animation.own_words(part)):
            part["prompt"] = animation.in_mood(part["prompt"], part, settings, duo)


# ------------------------------------------------------------------------------------------------ telling how it goes

def _tell(job: dict, stage: str, part: float = 0.0) -> None:
    """What the job is doing, and how far through this stretch of it (job["span"]: from where to where)."""
    lo, hi = job.get("span") or (0.0, 1.0)
    job["stage"] = stage
    job["progress"] = round(lo + (hi - lo) * max(0.0, min(1.0, part)), 3)


def _notice(job: dict, text: str) -> None:
    """Something for the person to know, before there is a film to keep it (Film.notice)."""
    job.setdefault("notices", []).append(text)


def _check(job: dict) -> None:
    if job["id"] in jobs.CANCELLED:
        raise RuntimeError("cancelled")


def _stopped(job: dict, exc: Exception) -> bool:
    return job["id"] in jobs.CANCELLED or str(exc) == "cancelled"


async def _free() -> None:
    """Let the last model go before the next is loaded: two of them do not fit."""
    with contextlib.suppress(Exception):
        await jobs.ENGINE.free()


# ------------------------------------------------------------------------------------------------ getting ready

def cached_vocal(take_id: str, audio_path: Path) -> Path | None:
    """Return an existing isolated vocal file for this take if one is already on disk, avoiding redundant separation."""
    vp = jobs.voice_parts_folder(audio_path) / "vocal.flac"
    if vp.is_file() and vp.stat().st_size > 0:
        return vp
    hp = jobs.harmony_parts(audio_path) / "vocal.flac"
    if hp.is_file() and hp.stat().st_size > 0:
        return hp
    lp = library.vocal_path(audio_path)
    if lp.is_file() and lp.stat().st_size > 0:
        return lp
    cached = animation.folder(take_id) / "vocal.flac"
    stamp_file = animation.folder(take_id) / "vocal.json"
    if cached.is_file() and stamp_file.is_file():
        try:
            st = audio_path.stat()
            saved = json.loads(stamp_file.read_text(encoding="utf-8"))
            if saved.get("stamp") == [int(st.st_size), int(st.st_mtime_ns)] and saved.get("model") != LEAD_ONLY:
                return cached
        except (OSError, ValueError):
            pass
    return None


# The karaoke separator keeps one lead voice.  A chorus sung in layers has none: it came out silent, so the singer's
# lips stopped while the song sang on, and its lines were timed to somewhere else.
LEAD_ONLY = "roformer_karaoke"


def _vocal_model() -> str:
    """What separates the voices for lip-sync, all of them: BS-RoFormer, or Demucs without it."""
    ready = not stems.missing_roformer_checkpoints("bs_roformer") and jobs._can_separate_on_engine("bs_roformer")
    return "bs_roformer" if ready else "htdemucs"


def _had_lead_only(take_id: str) -> bool:
    """Whether the vocal kept for this take is one an earlier version made, with the lead voice alone."""
    try:
        return json.loads((animation.folder(take_id) / "vocal.json").read_text(encoding="utf-8")).get("model") == LEAD_ONLY
    except (OSError, ValueError, AttributeError):
        return False


async def lead_vocal(take: dict, staged: Path, job: dict) -> Path | None:
    """Ensure a clean isolated vocal stem exists for LTX lip-sync conditioning on singer shots.
    Reuses recorded-voice or cached stems when present, else separates once on the GPU and caches beside animations."""
    if take.get("kind") == "instrumental" or not job["settings"].get("ltx_vocal_audio", True):
        return None
    take_id, job_id = take["id"], job["id"]
    audio_path = Path(take["audio_path"])
    existing = cached_vocal(take_id, audio_path)
    if existing:
        log.info("animation %s: reusing isolated vocal %s for lip-sync", job_id, existing.name)
        return existing
    if job_id in jobs.CANCELLED:
        raise RuntimeError("cancelled")
    model, again = _vocal_model(), _had_lead_only(take_id)
    if again:
        log.warning("animation %s: the vocal kept for take %s has the lead voice alone, so it is separated again", job_id, take_id)
    _tell(job, "Separating the vocal", 0.1)
    dest_dir = animation.folder(take_id) / ".vocal-tmp"
    dest_dir.mkdir(parents=True, exist_ok=True)
    try:
        done = await jobs.separate_stems(staged, dest_dir, model, ["vocals"], "flac", work_root=config.WORK_DIR)
        got = Path((done.get("stems") or {}).get("vocals") or "")
        if got.is_file() and got.stat().st_size > 0:
            final_vocal = animation.folder(take_id) / "vocal.flac"
            replace_file(got, final_vocal)
            st = audio_path.stat()
            (animation.folder(take_id) / "vocal.json").write_text(
                json.dumps({"stamp": [int(st.st_size), int(st.st_mtime_ns)], "model": model}),
                encoding="utf-8",
            )
            if again:       # its words were timed to that one
                job["time_again"] = True
            log.info("animation %s: isolated vocal with %s (%s)", job_id, model, done.get("device"))
            return final_vocal
    except asyncio.CancelledError:
        raise
    except Exception as exc:  # noqa: BLE001
        log.warning("animation %s: vocal separation failed (%s), using full mix", job_id, exc)
    finally:
        shutil.rmtree(dest_dir, ignore_errors=True)
    return None


async def lyric_sync(take: dict, vocal_path: Path | None, job: dict) -> dict | None:
    """Return cached MMS-FA lyric alignment (.sync.json), or run it on GPU once when lyrics and a vocal stem exist."""
    words = library.sung_words(take.get("kind"), take.get("lyrics"))
    if not words:
        return None
    audio_path = Path(take["audio_path"])
    cached = forced_align.load_sync(audio_path, words)
    if cached and not job.get("time_again"):
        return cached
    if not vocal_path or not vocal_path.is_file():
        return cached
    if not (jobs._engine_can("align") or forced_align.model_downloaded()):
        return cached
    if job["id"] in jobs.CANCELLED:
        raise RuntimeError("cancelled")
    _tell(job, "Timing the words to the voice", 0.5)
    try:
        res = await jobs.align_lyrics(vocal_path, words)
        if res and res.get("lines"):
            forced_align.save_sync(audio_path, words, res)
            log.info("animation %s: synced %d lyric lines via %s", job["id"], len(res["lines"]), res.get("engine"))
            return res
    except asyncio.CancelledError:
        raise
    except Exception as exc:  # noqa: BLE001
        log.warning("animation %s: lyric sync failed (%s), falling back to %s", job["id"], exc,
                    "the times it had" if cached else "score timing")
    return cached


async def song_beats(take: dict, job: dict) -> dict | None:
    """Return cached or freshly detected Beat This! beats/downbeats so shot cuts lock onto beat 1 of sections."""
    audio_path = Path(take["audio_path"])
    cached = animation.load_cached_beats(audio_path, take.get("abc"))
    if cached:
        return cached
    if job["id"] in jobs.CANCELLED:
        raise RuntimeError("cancelled")
    _tell(job, "Finding the beats", 0.8)
    try:
        hint = clicktrack.parse_abc_bpm(take.get("abc"))
        beats = await asyncio.to_thread(clicktrack.detect_beats, audio_path, None, hint)
        log.info("animation %s: beat-tracked %.1f BPM (%d downbeats)", job["id"],
                 float(beats.get("bpm") or 0), len(beats.get("downbeats") or []))
        return beats
    except asyncio.CancelledError:
        raise
    except Exception as exc:  # noqa: BLE001
        log.warning("animation %s: beat detection failed (%s), falling back to phrase timing", job["id"], exc)
    return None


def shot_thumb(clip: Path, dest: Path) -> None:
    """Save a small JPEG thumbnail from a finished LTX shot clip for the live shots strip."""
    tmp = dest.with_suffix(".tmp.jpg")
    for at in ("0.5", "0.0"):
        res = subprocess.run(
            ["ffmpeg", "-v", "error", "-y", "-ss", at, "-i", str(clip), "-frames:v", "1",
             "-vf", "scale=320:-2", "-q:v", "4", str(tmp)],
            capture_output=True, timeout=30,
        )
        if res.returncode == 0 and tmp.is_file() and tmp.stat().st_size > 0:
            replace_file(tmp, dest)
            return
    tmp.unlink(missing_ok=True)


def frames_in(clip: Path, fallback: int) -> int:
    try:
        out = subprocess.run(
            ["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_packets",
             "-show_entries", "stream=nb_read_packets", "-of", "default=nw=1:nk=1", str(clip)],
            capture_output=True, text=True, timeout=30,
        ).stdout.strip()
        n = int(out or 0)
        return n if n > 0 else fallback
    except Exception:  # noqa: BLE001
        return fallback


def drop_encoded(token: str) -> None:
    """Remove temporary pre-encoded conditioning .pt files from the shared engine output folder."""
    if not config.ENGINE_OUTPUT_DIR:
        return
    cond_dir = config.ENGINE_OUTPUT_DIR / "yeufonic" / "cond"
    if not cond_dir.is_dir():
        return
    for p in cond_dir.glob(f"c-{token}-*.pt"):
        with contextlib.suppress(OSError):
            p.unlink()


async def encode_prompts(plan: list[dict], todo_indices: list[int], token: str, job: dict) -> dict[int, str]:
    """Encode all pending shot prompts in ONE Gemma 4 12B pass and evict the 14.6 GB text encoder before LTX diffusion."""
    if not jobs.can_ltx_cond_cache() or len(todo_indices) < 2:
        return {}
    job_id = job["id"]
    if job_id in jobs.CANCELLED:
        raise RuntimeError("cancelled")
    items = []
    mapping: dict[int, str] = {}
    for idx in todo_indices:
        cname = f"c-{token}-{idx}"
        prompt_text = (plan[idx].get("enhanced") or "").strip() or plan[idx]["prompt"]
        items.append((cname, prompt_text))
        mapping[idx] = cname
    _tell(job, "Reading the shots")
    try:
        graph = animation.ltx_batch_encode_graph(items)
        await jobs._run_graph("animate", job_id, graph)
        log.info("animation %s: batch-encoded %d prompts with Gemma 4 12B upfront", job_id, len(items))
        with contextlib.suppress(Exception):
            await jobs.ENGINE.free()
        return mapping
    except asyncio.CancelledError:
        raise
    except Exception as exc:  # noqa: BLE001
        if job_id in jobs.CANCELLED or "cancelled" in str(exc).lower():
            raise
        log.warning("animation %s: batch prompt encoding failed (%s), encoding per shot instead", job_id, exc)
        drop_encoded(token)
        return {}


def clip_tail(clip_path: Path, count: int, w: int, h: int, dest: Path) -> bool:
    """Extract the exact last `count` frames of `clip_path` into a short high-quality mp4 so the next chained LTX
    shot inherits true 3D velocity and direction instead of reversing motion from a single static end frame."""
    if count <= 1 or not clip_path.is_file():
        return False
    total = frames_in(clip_path, 0)
    if total < count:
        return False
    start_idx = max(0, total - count)
    res = subprocess.run(
        ["ffmpeg", "-v", "error", "-y", "-i", str(clip_path),
         "-vf", f"trim=start_frame={start_idx},setpts=PTS-STARTPTS,"
                f"scale={w}:{h}:force_original_aspect_ratio=increase:flags=lanczos,"
                f"crop={w}:{h}:(iw-ow)/2:(ih-oh)/2",
         "-frames:v", str(count), "-c:v", "libx264", "-preset", "ultrafast", "-crf", "10",
         "-pix_fmt", "yuv420p", "-an", str(dest)],
        capture_output=True, timeout=60,
    )
    return res.returncode == 0 and dest.is_file() and dest.stat().st_size > 0


def _lead_in(part: dict) -> int:
    """How many of a clip's first frames repeat the end of the shot before, and are cut off."""
    if part.get("trim"):
        return int(part["trim"])
    return 0 if part.get("new", True) else max(1, int(part.get("overlap") or 1))


# A little film grain over the finished picture, brightness only and new in every frame.
GRAIN = "noise=c0s=7:c0f=t"


LONG_GRAPH = 8000      # characters


def join_clips(clips: list[Path], plan: list[dict], out_w: int, out_h: int, length: float, silent: Path,
               grain: bool = False, tell: Callable[[float], None] | None = None) -> None:
    """Join completed LTX part clips (with exact xfade transitions on scene cuts when requested, or fast concat for
    hard cuts) and scale to target output size with zero A/V drift.  `tell` hears how far it is, and stops it by
    raising."""
    fit = f"scale={out_w}:{out_h}:force_original_aspect_ratio=increase:flags=lanczos,crop={out_w}:{out_h},setsar=1"
    cmd = ["ffmpeg", "-v", "error", "-y"]
    # A film of many shots makes a long command, and Windows allows 32,767 characters: the shots go by name, from
    # their folder, and a long filter graph goes in a file.
    home = clips[0].parent if all(c.parent == clips[0].parent for c in clips) else None
    for c in clips:
        cmd += ["-i", c.name if home else str(c)]

    has_xfade = any(
        i > 0 and plan[i].get("new", True) and (plan[i].get("transition") or "cut") != "cut"
        and int(plan[i].get("overlap") or 0) >= 2
        for i in range(len(clips))
    )
    fps = animation.LTX_FPS

    if not has_xfade or len(clips) == 1:
        chains = []
        for i in range(len(clips)):
            trim_n = _lead_in(plan[i])
            trim = f"trim=start_frame={trim_n}," if trim_n > 0 else ""
            chains.append(f"[{i}:v]{trim}setpts=PTS-STARTPTS,{fit}[v{i}]")
        joined = "".join(f"[v{i}]" for i in range(len(clips)))
        graph_txt = ";".join(chains) + f";{joined}concat=n={len(clips)}:v=1:a=0," \
            f"tpad=stop_mode=clone:stop_duration=2,fps={fps}[out]"
    else:
        chains = []
        frame_counts = [frames_in(c, int(plan[i].get("frames") or 1)) for i, c in enumerate(clips)]
        for i in range(len(clips)):
            trim_n = _lead_in(plan[i])
            trim = f"trim=start_frame={trim_n}," if trim_n > 0 else ""
            chains.append(
                f"[{i}:v]{trim}setpts=PTS-STARTPTS,{fit},"
                f"fps={fps},format=yuv420p,settb=1/{fps}[v{i}]"
            )
        # Group consecutive hard-cut shots into scenes so each concat restores CFR (fps=24) before xfade
        # (ffmpeg's concat filter drops stream frame rate to 1/0, which xfade rejects).
        scenes: list[dict] = [{"indices": [0], "frames": frame_counts[0], "transition": "cut", "overlap": 0}]
        for i in range(1, len(clips)):
            trim_n = _lead_in(plan[i])
            clip_f = frame_counts[i] - trim_n
            ov = int(plan[i].get("overlap") or 0)
            tr = plan[i].get("transition") or "cut"
            if plan[i].get("new", True) and tr != "cut" and ov >= 2 and clip_f > ov + 2:
                scenes.append({"indices": [i], "frames": clip_f, "transition": tr, "overlap": ov})
            else:
                scenes[-1]["indices"].append(i)
                scenes[-1]["frames"] += clip_f
        scene_labels: list[str] = []
        for s_idx, sc in enumerate(scenes):
            if len(sc["indices"]) == 1:
                scene_labels.append(f"v{sc['indices'][0]}")
            else:
                ins = "".join(f"[v{j}]" for j in sc["indices"])
                lbl = f"s{s_idx}"
                chains.append(
                    f"{ins}concat=n={len(sc['indices'])}:v=1:a=0,setpts=PTS-STARTPTS,setsar=1,"
                    f"fps={fps},settb=1/{fps}[{lbl}]"
                )
                scene_labels.append(lbl)
        cur_label = scene_labels[0]
        cur_frames = scenes[0]["frames"]
        for k in range(1, len(scenes)):
            sc = scenes[k]
            ov = sc["overlap"]
            tr = sc["transition"]
            nxt = f"x{k}"
            if tr != "cut" and ov >= 2 and cur_frames > ov + 2 and sc["frames"] > ov + 2:
                dur = ov / float(fps)
                offset = (cur_frames - ov) / float(fps)
                chains.append(
                    f"[{cur_label}][{scene_labels[k]}]xfade=transition={tr}:"
                    f"duration={dur:.6f}:offset={offset:.6f},fps={fps},settb=1/{fps}[{nxt}]"
                )
                cur_frames = cur_frames + sc["frames"] - ov
            else:
                chains.append(
                    f"[{cur_label}][{scene_labels[k]}]concat=n=2:v=1:a=0,fps={fps},setsar=1,settb=1/{fps}[{nxt}]"
                )
                cur_frames = cur_frames + sc["frames"]
            cur_label = nxt
        chains.append(f"[{cur_label}]tpad=stop_mode=clone:stop_duration=2,fps={fps}[out]")
        graph_txt = ";".join(chains)
    if grain:
        graph_txt = graph_txt.removesuffix("[out]") + f",format=yuv420p,{GRAIN}[out]"

    graph_file = silent.with_suffix(".graph.txt") if len(graph_txt) > LONG_GRAPH else None
    if graph_file:
        graph_file.write_text(graph_txt, encoding="utf-8")
    cmd += [*(["-/filter_complex", str(graph_file.absolute())] if graph_file else ["-filter_complex", graph_txt]), "-map", "[out]", "-t", f"{length:.3f}", "-c:v", "libx264", "-preset", "fast",
            # grain is new in every frame: at 18 it made the file five times the size
            "-crf", "21" if grain else "18", "-pix_fmt", "yuv420p", "-an", str(silent.absolute())]
    cmd[1:1] = ["-progress", "pipe:1", "-nostats"]
    with tempfile.TemporaryFile("w+", errors="replace") as said, \
            subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=said, stdin=subprocess.DEVNULL, text=True, cwd=home) as proc:
        late = threading.Timer(1800, proc.kill)
        late.start()
        try:
            for line in proc.stdout:
                if tell and line.startswith("out_time_us=") and line[12:].strip().isdigit():
                    tell(int(line[12:]) / 1e6 / length)
            proc.wait()
        finally:
            late.cancel()
            if proc.poll() is None:
                proc.kill()
            if graph_file:
                graph_file.unlink(missing_ok=True)
        said.seek(0)
        errors = said.read()
    if proc.returncode != 0:
        err_lines = [ln.strip() for ln in errors.splitlines() if ln.strip()]
        head = "; ".join(err_lines[:2]) if err_lines else f"exit status {proc.returncode}"
        log.error("ffmpeg concat failed (rc=%d): %s", proc.returncode, " | ".join(err_lines[:6]))
        raise RuntimeError(f"could not join the video clips ({head})")


STILL_SIZES = {"square": (1024, 1024), "landscape": (1280, 704), "vertical": (704, 1280)}


def still_painter() -> str:
    """Which model `draw_still` draws with, by name: FLUX.2 klein where it is installed, whatever is chosen for take
    pictures, as only it draws from a reference here."""
    if artwork.flux2_ref_ready():
        pair = artwork.flux2_ref_files()
        return f"FLUX.2 klein {'9B' if pair and '9b' in pair[0].lower() else '4B'}"
    return artwork.resolve_image_model(None) if artwork.resolve_drawer(None) == "external" else artwork.resolve_klein_name(None)


async def draw_still(tag: str, description: str, uploaded_refs: list[str],
                                    width: int = 1024, height: int = 1024,
                                    seed: int | None = None) -> tuple[bytes, str]:
    """Draw a reference-anchored still via FLUX.2 Klein ReferenceLatent when available (preserving face/attire
    and/or surroundings across shots), falling back to the standard local or external drawer otherwise."""
    used_seed = int(seed) if seed is not None else int(time.time() * 1000) % 2**31
    if artwork.flux2_ref_ready():
        graph = artwork.reference_picture_graph(
            description, uploaded_refs, used_seed, f"yeufonic/ref-{tag}", width=width, height=height
        )
        job = await jobs._run_graph("art", tag, graph)
        item = next((out["images"][0] for out in jobs._outputs_of(job, ("SaveImage",)) if out.get("images")), None)
        if not item:
            raise RuntimeError("the engine drew no picture")
        config.WORK_DIR.mkdir(parents=True, exist_ok=True)
        dest = config.WORK_DIR / f"ref-{tag}.png"
        try:
            await jobs.ENGINE.download(item, dest)
            data = await asyncio.to_thread(dest.read_bytes)
        finally:
            dest.unlink(missing_ok=True)
            jobs._drop_engine_output(item)
        return data, still_painter()
    drawer = artwork.resolve_drawer(None)
    if drawer == "local":
        return await jobs._draw_on_engine(tag, description, as_given=True, seed=used_seed), artwork.resolve_klein_name(None)
    if drawer == "external":
        return await artwork.draw(description, as_given=True), artwork.resolve_image_model(None)
    raise RuntimeError("no image generator is set up yet")


SINGER_ANGLES = (
    ("Medium-close",
     "Reframe the exact same scene and subject from the reference image as a comfortable chest-up medium-close "
     "camera shot with generous headroom above the head (not a tight extreme close-up). Keep the exact same person, "
     "face, eyes, head, surface details, attire or bare skin, props, expression, colour grading, lighting, and exact "
     "background environment from the reference image completely unchanged, adding no new features or accessories. "
     "Only move the camera moderately closer with shallow depth of field."),
    ("3/4 side",
     "Reframe the exact same scene and subject from the reference image from a distinct three-quarter side camera "
     "angle, waist-up framing with generous headroom, subject angled 30 degrees to the side while glancing toward "
     "the camera. Keep the exact same person, face, eyes, head, surface details, attire or bare skin, props, "
     "expression, colour grading, lighting, and exact background environment from the reference image completely "
     "unchanged, adding no new features or accessories. Only move the camera to a side three-quarter angle."),
    ("Wide angle",
     "Reframe the exact same scene and subject from the reference image from a much wider environmental camera "
     "distance showing full upper body and noticeably more of the exact same room or surroundings on both sides and "
     "above. Keep the exact same person, face, eyes, head, surface details, attire or bare skin, props, expression, "
     "colour grading, lighting, and exact background environment from the reference image completely unchanged, "
     "adding no new features or accessories. Only pull the camera well back."),
)

# The same person somewhere else: a treatment's singer, drawn from their picture into its world.
PLACED_SINGER = ("The exact same person as in the reference image, with the same {kept}, now {where}, in this place: {place}. {framing}, facing the camera, lips closed and relaxed, with room above the "
                 "head. The lighting on them is that of the new place. {look} " + animation.NO_WRITING)
KEPT = "face, hair, build, clothes and accessories"
# Two singers in one picture, from one of each.  Neither far off nor turned aside: both faces have to be seen singing.
PLACED_PAIR = ("The person in the first reference image and the person in the second reference image together, side by side and close to each "
               "other, each with the same " + KEPT + ", {where}, in this place: {place}. {framing} of the two of them, both facing the camera, both "
               "faces clearly seen and the same size, lips closed and relaxed, with room above their heads. Nobody else is in the picture. The "
               "lighting on them is that of the new place. {look} " + animation.NO_WRITING)
REFS_AT_ONCE = 3        # pictures one drawing goes by (artwork.reference_picture_graph)
# Several pictures of the one singer to go by: said first, or a picture of each is taken for a person of their own
SAME_SINGER = ("The {n} reference images all show one and the same person, seen from different sides. Draw that person once: nobody else in "
               "the picture has their face. ")
PAIR_FRAMINGS = ("Chest-up shot", "Waist-up shot from a slight angle", "Waist-up shot, more of the place around them")
# Names nothing they may not have: it said "any hat, glasses or jewellery of theirs", and people without were drawn in glasses.
KEPT_DRESSED = "face, hair, build and accessories, but dressed in {wear}"
PLACED_ANYWHERE = (("Close", "standing there"), ("Leaning", "leaning on something that belongs there"),
                   ("Wide", "standing with the place opening out behind them"))
PLACED_FRAMINGS = ("Chest-up shot", "Waist-up shot from a slight angle", "Wider shot from the thighs up, more of the place around them")


# ------------------------------------------------------------------------------------------------ what the shots share

CONTINUES = ("Continuing smoothly from the previous moment in the exact same direction of motion without cutting or "
             "reversing. ")


# Names nothing they may not have: it said "beard or none", and people without one were sometimes drawn with a beard.
SAME_PEOPLE = ("The people are the two in the reference image, with the same faces, hair, build and clothes, in a "
               "new place, pose, expression and light. ")
# The singer in a scene of their story, from their own picture, alone or with the story's other person.
SAME_BOTH = ("{who} is the person in the first reference image and {other} is the person in the second, each with the same face, "
             "hair, build and clothes, in a new place, pose, expression and light. ")
SAME_PERSON = ("{who} is the person in the reference image, with the same face, hair, build and clothes, in a new "
               "place, pose, expression and light. ")


def _plain_line(text: str, cap: int) -> str:
    return re.sub(r"^\s*Line\s+\d+\s*:\s*", "", " ".join(str(text or "").split()), flags=re.I)[:cap]


def _world(take_id: str, settings: dict) -> dict[str, str]:
    """The world every scene of a video shares: where it is set and how it looks, who may be seen, the singer's looks."""
    board = settings.get("ltx_board") or {}
    typed = (settings.get("ltx_prompt") or "").strip()
    place = (board.get("place") or "").strip()
    if not place and typed:
        place = (animation.parse_cues(typed, [])[0].splitlines() or [""])[0]
    place = place or animation.ltx_prompt(take_id, {}).split("\n")[0]
    who = animation.story_shots_of(typed) or board.get("who")
    return {"place": _plain_line(place, 360), "who": who if who in animation.STORY_WHO else "place",
            "looks": singer_details.looks(_plain_line(board.get("looks") or animation.singer_of(typed), 220),
                                          animation.details_of(settings, settings.get("ltx_singer") or "")),
            "people": _plain_line(board.get("people") or animation.main_people_of(typed), 400)}


def _stars(settings: dict) -> bool:
    """Whether the singer is the main person of the video's story, as well as who sings it."""
    treatment = treatments.get(settings.get("ltx_treatment")) or {}
    if treatment.get("pair") and settings.get("ltx_singer_2") and settings.get("ltx_cutaways") != "all":
        return True         # made for a couple: with two singers, it is them
    return bool(treatment.get("stars")) and settings.get("ltx_cutaways") != "all" \
        and ((settings.get("ltx_board") or {}).get("who") or "singer") == "singer"


def _duo(take: dict, settings: dict) -> tuple[str, ...]:
    """The main singer's voice and the other's, in a video with a picture of each; () for one singer."""
    if not settings.get("ltx_singer_2") or settings.get("ltx_cutaways") == "all":
        return ()
    lead, second = animation.voices_in(take.get("lyrics"), take.get("style"), settings)
    return (lead, second) if lead and second else ()


def _film_look(settings: dict, world: dict[str, str]) -> str:
    """How a treatment's pictures look: as it says, unless a story of any world at all is set in a drawn one."""
    treatment = treatments.get(settings.get("ltx_treatment")) or {}
    if (treatment.get("stars") or treatment.get("pair") and _stars(settings)) and not treatment.get("styles") and not treatments.drawn_as(world["place"]) and treatments.stylized(f"{world['place']}. {world['looks']}"):
        return f"In exactly the art style of this world: {world['place'].rstrip('.')}."
    return treatments.film_look(settings.get("ltx_treatment"), world["place"])


def _realistic(settings: dict, world: dict[str, str]) -> bool:
    """Whether a look says its pictures are photographs.  With no look nothing says so: the singer may be a drawing."""
    treatment, film = treatments.get(settings.get("ltx_treatment")) or {}, _film_look(settings, world)
    return bool(not treatment.get("models") and re.search(r"\b(?:photograph|film still|home movie)\b", film, re.I)
                and not re.search("not a photograph", film, re.I)
                and not treatments.stylized(f"{film}. {world['place']}. {world['looks']}"))


# Said of the people in a photograph: "natural skin" alone came out as smooth as a doll's.
REAL_SKIN = ("Unretouched matte skin with visible pores, faint natural lines and slightly uneven tone, fine stray hairs, "
             "sharp natural detail. ")


def _toned(png: bytes, settings: dict) -> bytes:
    """A drawn picture in black and white, where the look is: asked for in words, a red coat stays red."""
    if not (treatments.get(settings.get("ltx_treatment")) or {}).get("grey"):
        return png
    made = subprocess.run(["ffmpeg", "-v", "error", "-f", "image2pipe", "-i", "-", "-vf", "format=gray,format=rgb24", "-frames:v", "1",
                           "-c:v", "png", "-f", "image2pipe", "-"], input=png, capture_output=True, timeout=60)
    if made.returncode or not made.stdout:
        log.warning("A picture could not be made black and white, so it keeps its colour: %s", made.stderr.decode(errors="replace")[-200:])
        return png
    return made.stdout


def _as_models(text: str) -> str:
    """The words for a scene's people, where its characters are little models."""
    return text.replace("the same faces, hair, build and clothes", "the same shapes, materials, colours and clothes") \
        .replace("the same face, hair, build and clothes", "the same shape, materials, colours and clothes") \
        .replace("is the person in", "is the model in").replace("The people are the two", "The models are the two")


def _live_picture(take_id: str, settings: dict, part: dict) -> tuple[Path, bool]:
    """The picture a shot opens on as it is now, and whether the one chosen for it is gone."""
    spec = part.get("picture")
    if spec == "singer":
        angles = animation.singer_angle_pictures(take_id, settings)
        return (angles[int(part.get("singer_angle_idx") or 0) % len(angles)],
                animation.picture_missing(take_id, settings.get("ltx_singer")))
    if isinstance(spec, str) and (spec == "cover" or spec.startswith("u:") or artwork.HISTORY_ID_RE.match(spec)):
        return animation.resolve_picture_spec(take_id, spec), animation.picture_missing(take_id, spec)
    return animation.picture_for_cue(take_id, spec if isinstance(spec, int) else None), False


# ------------------------------------------------------------------------------------------------ one video

def fits_large() -> bool:
    """Whether the graphics card has the memory for the best quality, as far as is known: 16 GB does."""
    total = (jobs.ENGINE.gpu() or {}).get("vram_total")
    return not jobs.ENGINE.shares_memory and (not total or total >= 15 * 10 ** 9)


class Film:
    """A video being made: its plan, and how each of its shots is."""

    def __init__(self, job: dict, take: dict, staged: Path, work: Path, name: str, state: dict[str, Any]):
        self.job, self.take, self.staged, self.work, self.name, self.state = job, take, staged, work, name, state
        self.take_id = take["id"]
        self.dir = animation.parts_dir(self.take_id, name)
        # A plan from before settings were kept in it is made with the ones there are now.
        job["settings"] = animation.clean_settings(state.get("settings") or job["settings"])
        self.settings = _in_english(job["settings"], state.get("english") or {})
        self.settings = {**self.settings, "ltx_details": _details_in_english(animation.details_now(self.take_id, self.settings))}
        job["target_name"] = name
        self.format = state.get("format") or job["format"]
        self.vocal: Path | None = None
        self._sent: dict[str, str] = {}
        self._n = 0
        # A video keeps the size it was begun at.
        state.setdefault("size", list(animation.LTX_SIZES[self.format]))

    @property
    def plan(self) -> list[dict[str, Any]]:
        return self.state["parts"]

    def save(self) -> None:
        animation.save_parts_plan(self.take_id, self.name, self.state)

    def words(self, part: dict) -> str:
        """What a shot shows, in English where it was typed in another language."""
        typed = str(part.get("shot_text") or "")
        return (self.state.get("english") or {}).get(typed, typed)

    def notice(self, text: str) -> None:
        """Something the person should know about how this video was made: logged, and kept for the page."""
        log.warning("Video of take %s (%s): %s", self.take_id, self.name, text)
        kept = self.state.setdefault("notices", [])
        if text not in kept:
            kept.append(text)

    def made(self, i: int) -> bool:
        clip = self.dir / self.plan[i]["clip"]
        return bool(self.plan[i].get("done") and clip.is_file() and clip.stat().st_size > 0)

    def missing(self) -> list[int]:
        return [i for i in range(len(self.plan)) if not self.made(i)]

    def quality_of(self, i: int) -> str:
        return jobs.video_quality(self.plan[i].get("quality") or self.state.get("quality"))

    # ---- pictures

    @property
    def duo(self) -> tuple[str, ...]:
        return _duo(self.take, self.settings)

    @property
    def has_singer(self) -> bool:
        return bool(self.settings.get("ltx_singer") or self.settings.get("ltx_singer_angles"))

    def keep_picture(self, part: dict) -> Path:
        """This video's own copy of the picture a shot opens on."""
        if part.get("singer"):
            if shown := animation.cast_picture(self.dir, self.state, part):
                return shown
            self.notice("The pictures of a shot's own singer are gone, so it has the singer of the rest.")
            part.pop("singer")
        kept = self.state.setdefault("pictures", {})
        key = animation.picture_key(part)
        have = self.dir / kept[key] if kept.get(key) else None
        if have and have.is_file():
            return have
        src, gone = _live_picture(self.take_id, self.settings, part)
        if gone:
            self.notice("A picture chosen for this video has been deleted, so the cover was used in its place.")
        self.dir.mkdir(parents=True, exist_ok=True)
        dest = self.dir / f"pic-{len(kept)}{src.suffix or '.png'}"
        shutil.copyfile(src, dest)
        kept[key] = dest.name
        return dest

    def keep_pictures(self) -> None:
        for part in self.plan:
            spec = part.get("picture")
            if part.get("new", True) and spec != "none" and not str(spec).startswith("part:"):
                self.keep_picture(part)

    def _singer_shots(self) -> list[int]:
        return [i for i, p in enumerate(self.plan) if p.get("new", True) and p.get("picture") == "singer"]

    def _lead_shots(self) -> list[int]:
        return [i for i in self._singer_shots() if not self.plan[i].get("singer")]

    def _singer_frames(self) -> list[Path]:
        return sorted(self.dir.glob("singer-ref-*.png"))

    def opens_on(self, i: int) -> Path | None:
        """The picture a fresh shot opens on; None where it is made from its words alone."""
        part = self.plan[i]
        spec = part.get("picture")
        if spec == "none":
            return None
        if isinstance(spec, str) and spec.startswith("part:"):
            still = self.dir / Path(spec[5:]).name
            if still.is_file():
                return still
            log.warning("Video of take %s: the still of shot %d is gone, so it is made from its words", self.take_id, i + 1)
            return None
        if spec == "singer" and not part.get("singer") and not self.has_singer:
            # No picture of the singer: whoever the first singing shot shows is the singer from then on.
            before = part.get("opened")
            if before and (self.dir / before).is_file():
                return self.dir / before
            frames = self._singer_frames()
            if frames:
                return frames[max(0, self._lead_shots().index(i) - 1) % len(frames)]
        return self.keep_picture(part)

    async def _send(self, src: Path, w: int, h: int, singer: bool) -> str:
        """A picture on the engine, cut to the shot's shape (a singer's from nearer the top, to keep the head)."""
        key = f"{src.name}:{src.stat().st_mtime_ns}:{w}x{h}:{singer}"
        if key not in self._sent:
            self._n += 1
            out = self.work / f"open-{self._n}.png"
            top = "(ih-oh)/5" if singer else "(ih-oh)/2"
            await asyncio.to_thread(subprocess.run, [
                "ffmpeg", "-v", "error", "-y", "-i", str(src), "-vf",
                f"scale={w}:{h}:force_original_aspect_ratio=increase:flags=lanczos,crop={w}:{h}:(iw-ow)/2:{top}",
                str(out)], check=True, capture_output=True, timeout=60)
            self._sent[key] = await jobs._upload(out, f"ltx-{self.job['id']}-open{self._n}.png")
        return self._sent[key]

    async def opening(self, i: int, w: int, h: int) -> tuple[str | None, str | None]:
        """What a shot opens on, on the engine: a picture, or the end of the shot it carries on from."""
        part = self.plan[i]
        if part.get("new", True) or i == 0:
            src = self.opens_on(i)
            if not src:
                return None, None
            part["opened"] = src.name
            return await self._send(src, w, h, part.get("picture") == "singer"), None
        before = self.plan[i - 1]
        clip, overlap = self.dir / before["clip"], int(part.get("overlap") or 1)
        if overlap > 1 and jobs.can_ltx_clip_frames() and clip.is_file():
            tail = self.work / f"tail-{i}.mp4"
            if await asyncio.to_thread(clip_tail, clip, overlap, w, h, tail):
                return None, await jobs._upload(tail, f"ltx-{self.job['id']}-tail{i}.mp4")
        end = self.dir / before["end_frame"]
        if end.is_file():
            return await jobs._upload(end, f"ltx-{self.job['id']}-end{i}.png"), None
        return None, None

    # ---- the words

    async def direct(self, only: set[int] | None = None) -> None:
        """Give every scene its own picture of the words sung there: a line for each from the LLM, and a still for
        each fresh one to open on, drawn before the video model is loaded.  A scene that carries on from the last gets
        a line that carries on, and no still.  Scenes with a picture or words of their own are left alone."""
        plan, settings = self.plan, self.settings
        world = _world(self.take_id, settings)
        sections = (settings.get("ltx_board") or {}).get("sections") or {}
        shots, open_ = [], []
        for i, p in enumerate(plan):
            if p.get("camera") not in ("story", "away"):
                continue
            carries_on = not p.get("new") and i > 0 and plan[i - 1].get("camera") in ("away", "story")
            if not p.get("new") and not carries_on:
                continue
            cue = str(p.get("section_cue") or "").strip().lower()
            pic = p.get("picture")
            own_picture = isinstance(pic, (str, int)) and pic not in ("", "none", "singer") and not str(pic).startswith("part:")
            fixed = bool(p.get("custom_prompt") or (only is not None and i not in only)
                         or (not carries_on and (own_picture or (i == 0 and pic is None))))
            idea = str((sections.get(cue) or {}).get("text") or "").strip()
            shots.append({"index": i, "section_cue": cue, "camera": p["camera"], "at": p["at"], "until": p["until"],
                          "sung": p.get("sung") or "", "fixed": fixed,
                          "stock": p.get("stock"), "seed_idea": idea or self.words(p) or p.get("prompt") or "",
                          "continues": (i - 1) if (carries_on and not fixed) else None})
            if not fixed:
                open_.append(i)
        undirected = [i for i in open_ if not plan[i].get("shot_directed")]
        treatment = treatments.get(settings.get("ltx_treatment"))
        if treatment:
            fresh = [i for i in undirected if plan[i].get("new", True)]
            wanted = [(i, str(plan[i].get("section_cue") or "")) for i in fresh]
            if treatment.get("follows"):        # the kinds of shot go by the music, but for the way in and the way out
                wanted = [(i, cue if treatments.part_of(cue) in "io" else treatments.DRIVE_PARTS.get(plan[i].get("drive"), cue)) for i, cue in wanted]
            used = self.state.setdefault("dealt", [])
            dealt = treatments.deal(settings["ltx_treatment"], wanted, used, int(self.state.get("seed") or 0)) if treatment.get("shots") else {}
            self.state["dealt"] += dealt.values()
            for i, k in dealt.items():
                plan[i]["stock"] = k
            # what an LLM is asked for: a kind of shot for each, and about every other sung one to picture its words
            self._deal_kinds(shots, wanted, settings["ltx_treatment"], stars=_stars(settings), alone=_stars(settings) and not world["people"] and not self.duo)
            if treatment.get("cartoon") and len(fresh) >= 12:
                drawn_one = random.Random(int(self.state.get("seed") or 0)).choice(fresh[3:-2])
                plan[drawn_one]["cartoon"] = True
        elif settings.get("ltx_look") in treatments.WAYS and world["who"] == "place":
            self._deal_kinds(shots, [(i, str(plan[i].get("section_cue") or "")) for i in undirected if plan[i].get("new", True)], "")
        if undirected and (artwork.gemma_ready() or llm.is_external_enabled()):
            await self._write_scenes(shots, set(undirected), world)
        for i in [i for i in undirected if treatment and isinstance(plan[i].get("stock"), int) and not plan[i].get("shot_directed")]:
            text = treatments.words(settings["ltx_treatment"], plan[i]["stock"])       # as it is in the stock
            text = treatments.CARTOON + text if plan[i].get("cartoon") else text
            plan[i].update(shot_text=text, shot_directed=True, enhanced="",
                           prompt=animation.story_prompt(text, plan[i]["camera"] == "away", world["who"]))
        dice = random.Random(int(self.state.get("seed") or 0) + 1)
        if treatment and treatment.get("glance") and world["who"] != "place" and len(fresh) >= 12 and dice.random() < 0.5:
            could = [i for i in fresh[3:-2] if not plan[i].get("cartoon") and treatments.can_glance(plan[i].get("shot_text") or "")]
            if could:
                p = plan[dice.choice(could)]
                p["shot_text"] += treatments.GLANCE
                p["prompt"] = animation.story_prompt(p["shot_text"], p["camera"] == "away", world["who"])
        for i in open_:
            p = plan[i]
            if i and not p.get("new") and not p.get("shot_directed"):
                told = plan[i - 1].get("shot_directed") or plan[i - 1].get("custom_prompt")
                base = plan[i - 1]["prompt"] if told else p["prompt"]
                p["prompt"] = base if base.startswith(CONTINUES) else CONTINUES + base
                p["enhanced"] = ""
        self.save()
        want = [i for i in open_ if plan[i].get("new") and (
            plan[i].get("picture") == "none"
            or (str(plan[i].get("picture")).startswith("part:") and not self.opens_on(i)))]
        if want and artwork.flux2_ref_ready():
            await self._draw_stills(want, world)

    def _deal_kinds(self, shots: list[dict], wanted: list[tuple[int, str]], name: str, **cast: bool) -> None:
        """A kind of shot for each of these scenes, and about every other sung one to picture its words instead."""
        film = self.settings.get("ltx_film") or ""
        kinds = treatments.kinds(name, wanted, film=film, seed=int(self.state.get("seed") or 0) + len(self.state.get("dealt") or []), **cast)
        turn = 0
        sung, look = [i for i, _ in wanted if self.plan[i].get("sung")], treatments.filmed(name, film) or {}
        for shot in shots:
            kind, drive = kinds.get(shot["index"]), self.plan[shot["index"]].get("drive")
            if kind and self.duo and cast.get("stars"):       # whoever sings there, or one and then the other
                by, turn = self.plan[shot["index"]].get("by"), turn + 1
                one, other = self.duo if by == "lead" or (by != "second" and turn % 2) else self.duo[::-1]
                for was, now in ((r"the singer|one of the two(?: main people)?", f"the {one} singer"), (r"the two main people", f"the {one} singer and the {other} singer"),
                                 (r"the other person", f"the {other} singer")):
                    kind = re.sub(rf"\b(?:{was})\b", now, kind)
            shot.update(kind=f"{kind}. The music is {look['drives'][drive]}" if kind and drive in (look.get("drives") or {}) else kind,
                        pictures_words=look.get("literal", True) and (len(sung) < 3 or shot["index"] in sung[::2]))

    async def _write_scenes(self, shots: list[dict], undirected: set[int], world: dict[str, str]) -> None:
        """A line for each scene, up to eighteen asked for at once (a scene and one that carries on from it together)."""
        job, plan = self.job, self.plan
        job["span"] = job["spans"]["direct"]
        told, batches, batch, new = [], [], [], 0
        for n, shot in enumerate(shots):
            i = shot["index"]
            if not shot["fixed"] and i not in undirected:
                told.append(f"SHOT {i}: {self.words(plan[i]) or plan[i]['prompt'][:140]}")
                continue
            batch.append(shot)
            if not shot["fixed"]:
                new += 1
                followed = n + 1 < len(shots) and shots[n + 1].get("continues") == i
                if new >= 18 and not followed:
                    batches.append(batch)
                    batch, new = [], 0
        if new:
            batches.append(batch)
        done, gemma, left, again = 0, artwork.gemma_ready(), set(undirected), False
        title, style, name = self.take.get("title") or "", self.take.get("style") or "", self.settings.get("ltx_treatment")
        stars = _stars(self.settings)
        cast = ([f"the {v} singer" for v in self.duo] or ["the singer"] if stars else []) + treatments.main_people(world["people"])
        stock = bool((treatments.get(name) or {}).get("shots"))
        drawn = bool((treatments.get(name) or {}).get("styles")) or treatments.drawn_world(world["place"], world["looks"])
        for k, batch in enumerate(batches):
            _check(job)
            _tell(job, "Writing the scenes", k / len(batches))
            ask = llm.treatment_shots_request(
                treatments.filmed(name, self.settings.get("ltx_film")), world["place"], title, batch,
                [(cue, str(sec.get("text") or "")) for cue, sec in (self.settings.get("ltx_board") or {}).get("sections", {}).items()
                 if cue in {s["section_cue"] for s in batch}], prior=told, people=world["people"], stars=stars, duo=bool(self.duo)) if name else \
                llm.shot_director_request(world["place"], title, style, batch, who=world["who"], looks=world["looks"],
                                          prior_context=told, duo=bool(self.duo))
            try:
                reply = await (jobs.gemma_text(self.take_id, ask, max_length=2400, temperature=0.82) if gemma
                               else llm.video_storyline(ask))
                written = llm.parse_shot_director(reply, {s["index"] for s in batch if not s["fixed"]})
            except Exception as exc:  # noqa: BLE001
                if _stopped(job, exc):
                    raise
                log.warning("Video of take %s: writing scenes %d of %d failed (%s), so they keep the words they had",
                            self.take_id, k + 1, len(batches), exc)
                written = {}
            for i, text in written.items():
                if name and not (treatments.drawable(text) and treatments.handled_alone(text, cast)):
                    log.warning("Video of take %s: scene %d has a crowd or two people's hands in it, so it is %s: %r",
                                self.take_id, i + 1, "one from the look's own stock" if stock else "not used", text[:120])
                    continue
                text = treatments.turned_away(treatments.steady(text))
                if not drawn and (plain := treatments.unstyled(text)) != text:
                    log.warning("Video of take %s: scene %d was given an art style, which is taken out: %r", self.take_id, i + 1, text[:200])
                    text = plain
                if plan[i].get("cartoon"):
                    text = treatments.CARTOON + text
                plan[i].update(shot_text=text, shot_directed=True, enhanced="",
                               prompt=animation.story_prompt(self._in_person(text, world), plan[i]["camera"] == "away", world["who"]))
                told.append(f"SHOT {i}: {text[:160]}")
                left.discard(i)
                done += 1
            self.save()
            if left and written and not stock and not again and k == len(batches) - 1:
                again = True
                log.warning("Video of take %s: asking again for %d scenes that were left out or could not be drawn", self.take_id, len(left))
                batches.append([s for s in shots if s["index"] in left])
        log.info("Video of take %s: wrote %d of %d scenes", self.take_id, done, len(undirected))
        if done < len(undirected) and self.settings.get("ltx_treatment"):
            log.warning("Video of take %s: %d scenes are as the treatment has them", self.take_id, len(undirected) - done)
        elif done < len(undirected):
            self.notice("Some scenes could not be written one by one, so they share their section's description.")
        if gemma:
            await _free()

    def _told(self, said: str) -> str:
        """What was set about the singers a scene names, but for what the scene's own words say of them."""
        if self.settings["ltx_cutaways"] == "all":
            return ""
        return " ".join(x for x in (singer_details.sentence(f"the {voice} singer" if voice else treatments.SINGER_RE.search(said).group(0).lower(),
                                                            self._details(voice, said)) for voice in treatments.singers_named(said, self.duo)) if x)

    def _details(self, voice: str, said: str = "") -> dict[str, str]:
        """What was set about the singer with this voice, of two ("" for the one there is), but for what a scene says itself."""
        spec = self.settings["ltx_singer"] if not voice and _stars(self.settings) else self._spec_of(voice)
        return singer_details.unsaid(animation.details_of(self.settings, spec or self.settings["ltx_singer"]), said)

    def says(self, i: int) -> str:
        """What the video model is told for a shot: its words, and in a scene what the singers in it are like, as set now."""
        part = self.plan[i]
        text, said = (part.get("enhanced") or "").strip() or part["prompt"], self.words(part)
        if part.get("camera") == "singer":
            _set_moods([part], self.settings, self.duo)     # the mood may have been set since the shots were planned
            return part["prompt"]
        if not (told := self._told(said)) or animation.STORY_PEOPLE["place"] in text:
            return text
        if not treatments.SINGER_RE.search(text):       # called a man or a woman there
            told = treatments.in_person(told, _world(self.take_id, self.settings)["looks"], self.duo)
        return f"{text} {told}"

    def _in_person(self, text: str, world: dict[str, str]) -> str:
        return treatments.in_person(text, world["looks"], self.duo) if _stars(self.settings) or self.duo else text

    async def _likeness(self, people: list[str], shown: list[str], place: str, film: str) -> str:
        """The story's main people drawn once, for every scene they are in to be drawn from: from words alone they were
        somebody else in each.  Kept with the shots, so one made again has the same people.  On the engine: both, or the
        half with the one a scene shows (sent both, it drew the other as well, or the same one twice)."""
        told, kept = "; ".join([*people, place]), self.dir / "people.png"
        if not kept.is_file() or self.state.get("people") != told:
            models = (treatments.get(self.settings.get("ltx_treatment")) or {}).get("models")
            ask = f"{film} " + (f"On the left {people[0]}, on the right {people[1]}, standing side by side with a clear gap between them"
                                if len(people) > 1 else f"{people[0]}, standing") \
                  + (", each seen whole" if models else ", seen from the waist up, heads turned a little to one side, looking past the camera, relaxed, lips closed") + ". " + (REAL_SKIN if _realistic(self.settings, _world(self.take_id, self.settings)) else "") \
                  + f"Behind them, out of focus: {place} " + animation.NO_WRITING
            png, _ = await draw_still(f"people-{self.job['id']}", ask, [], width=1280, height=720,
                                      seed=int(self.state.get("seed") or 1) % 2 ** 30)
            png = await asyncio.to_thread(_toned, png, self.settings)
            self.dir.mkdir(parents=True, exist_ok=True)
            await asyncio.to_thread(kept.write_bytes, png)
            self.state["people"] = told
            self.save()
        if len(shown) == len(people):
            return await jobs._upload(kept, f"ltx-{self.job['id']}-people.png")
        n = people.index(shown[0])
        half = self.work / f"person-{n}.png"
        await asyncio.to_thread(subprocess.run, ["ffmpeg", "-v", "error", "-y", "-i", str(kept), "-vf", f"crop=iw/2:ih:{n}*iw/2:0", str(half)],
                                check=True, capture_output=True, timeout=60)
        return await jobs._upload(half, f"ltx-{self.job['id']}-person{n}.png")

    def _main_singer(self, film: str) -> Path:
        """The picture of the main singer that a scene is drawn from.  In a drawn world, how they were drawn into it: from
        the photo they came out another drawing each time.  Dressed for the look, from there as well: their own picture
        has their own clothes."""
        dressed = treatments.stylized(film) or self._details("").get("clothes") or (treatments.get(self.settings.get("ltx_treatment")) or {}).get("wear")
        return animation.singer_angle_pictures(self.take_id, self.settings)[0] if dressed and animation.placed_singer(self.settings) \
            else animation.singer_picture(self.take_id, self.settings)

    def _singers_named(self, said: str, film: str) -> list[tuple[str, Path]]:
        """The singers a scene's words name ("the singer", "the female singer", "both singers"), each by voice ("" for the one
        there is) and with a picture of them, in any look: from words alone they were strangers, a man in one scene and a
        woman in the next.  Left out where nobody is known to look like them."""
        if self.settings["ltx_cutaways"] == "all":
            return []
        duo = self.duo
        found = [(v, self._main_singer(film) if not duo and _stars(self.settings) else self._picture_of(v if duo else "", film))
                 for v in treatments.singers_named(said, duo)]
        return [(v, p) for v, p in found if p and p.is_file()]

    def _spec_of(self, voice: str) -> str:
        """Whose picture that is, "" for the main singer."""
        main, second = self.settings["ltx_singer"], self.settings["ltx_singer_2"]
        singing = Counter(p.get("singer") or "" for p in self.plan if p["camera"] == "singer" and p.get("singer") != animation.TOGETHER)
        if voice:
            return second if voice == self.duo[1] else main
        return singing.most_common(1)[0][0] if singing and not second else ""

    def _picture_of(self, voice: str, film: str) -> Path | None:
        """A picture of the singer with this voice, of two; of one, of whoever sings the rest of the video."""
        main, spec = self.settings["ltx_singer"], self._spec_of(voice)
        if drawn := animation.cast_picture(self.dir, self.state, {"singer": spec}):
            return drawn
        if spec and spec != main and not animation.picture_missing(self.take_id, spec):
            return animation.resolve_picture_spec(self.take_id, spec)
        if self.has_singer or not animation.cover_shows_nobody(self.take_id):
            return self._main_singer(film)
        return next(iter(self._singer_frames()), None)

    async def _draw_stills(self, want: list[int], world: dict[str, str]) -> None:
        job, drawn, painter = self.job, 0, still_painter()
        log.info("Video of take %s: drawing %d scene stills with %s", self.take_id, len(want), painter)
        job["span"] = job["spans"]["stills"]
        w, h = STILL_SIZES.get(self.format, (1024, 1024))
        film = _film_look(self.settings, world)
        skin = REAL_SKIN if _realistic(self.settings, world) else ""
        models = bool((treatments.get(self.settings.get("ltx_treatment")) or {}).get("models"))
        stars, by_picture, duo = _stars(self.settings), artwork.flux2_ref_ready(), self.duo
        people: list[str] = treatments.main_people(world["people"]) if film else []
        likeness: dict[str, str] = {}
        await self.know_details()
        world = {**world, "looks": _world(self.take_id, self.settings)["looks"]}
        for n, i in enumerate(want):
            _check(job)
            scene, total = n + 1, len(want)
            _tell(job, f"Drawing scene {scene} of {total}", n / total)
            part = self.plan[i]
            said = (self.words(part) or part.get("prompt") or "").strip()
            faces = self._singers_named(said, film) if by_picture else []
            face = faces[0][1] if faces else None
            # the other pictures picked of them, where it is their own that the scene is drawn from
            more = [p for p in animation.singer_photo_files(self.take_id, self.settings) if p != face][:REFS_AT_ONCE - 1] \
                if len(faces) == 1 and face == animation.singer_picture(self.take_id, self.settings) else []
            what = shows = treatments.in_person(said, world["looks"], duo) if stars or face else said
            if told := self._told(said):
                what = f"{shows if shows[-1] in '.!?' else shows + '.'} {treatments.in_person(told, world['looks'], duo) if stars or face else told}"
            # words typed for this one shot win over who the storyline lets into the scenes
            who = "people" if part.get("custom_prompt") and world["who"] == "place" and animation.PEOPLE_RE.search(what) \
                else world["who"]
            try:
                # a few typed words need the video's place added; a whole description has its own
                ask = animation.treatment_still_prompt(what, film) \
                    if film and not (part.get("custom_prompt") and len(said.split()) < 12) else \
                    animation.still_prompt(what, world["place"], who, "" if duo else world["looks"], film=film)
                refs, same = [], ""
                shown = treatments.seen_in(people, shows) if not part.get("cartoon") and len(faces) < 2 else []
                if shown:
                    key = "; ".join(shown)
                    if key not in likeness:
                        likeness[key] = await self._likeness(people, shown, world["place"], film)
                    refs = [likeness[key]]
                    same = SAME_PEOPLE if len(shown) > 1 else SAME_PERSON.format(who=shown[0][0].upper() + shown[0][1:])
                set_for = [*(self._details(v, said) for v, _ in faces), *([{}] if shown else [])]
                if len(faces) > 1:
                    one, other = (f"the {treatments.PERSON_OF[v]}" for v, _ in faces)
                    same = SAME_BOTH.format(who=one[0].upper() + one[1:], other=other)
                    refs = [await jobs._upload(p, f"ltx-{job['id']}-star{v}.png") for v, p in faces]
                elif face:
                    who_is = treatments.in_person(treatments.SINGER_RE.search(said).group(0) if not duo else f"the {faces[0][0]} singer", world["looks"], duo)
                    who_is = who_is[0].upper() + who_is[1:]
                    same = SAME_BOTH.format(who=who_is, other=shown[0]) if shown else SAME_PERSON.format(who=who_is)
                    if more and not shown:
                        same = SAME_SINGER.format(n=len(more) + 1) + same.replace("in the reference image", "in the reference images")
                        refs = [await jobs._upload(p, f"ltx-{job['id']}-star{n}.png") for n, p in enumerate(more, 1)]
                    refs = [await jobs._upload(face, f"ltx-{job['id']}-star.png"), *refs]
                if len(set_for) == 1:
                    same = singer_details.kept(same, set_for[0])
                elif set_for:       # what is set for both is not as in either picture
                    same = singer_details.kept(same, {k: v for k, v in set_for[0].items() if k != "beard" and all(k in d for d in set_for)})
                    for which, d in zip(("the person in the first reference image", "the person in the second"), set_for):
                        if of_face := singer_details.face(d):
                            same = same.replace(which, f"{which}, but {of_face},", 1).replace(",,", ",")
                # told of pores where people are only dark shapes, it put a stranger's face in front of the crowd
                if (same or animation.PEOPLE_RE.search(what)) and not treatments.UNLIT_RE.search(what):
                    same += skin
                ask = (_as_models(same) if models else same) + ask
                png, _ = await draw_still(f"still-{job['id']}-{i}", ask, refs,
                                          width=w, height=h, seed=int(part.get("seed") or i + 1) % 2 ** 30)
                png = await asyncio.to_thread(_toned, png, self.settings)
            except Exception as exc:  # noqa: BLE001
                if _stopped(job, exc):
                    raise
                log.warning("Video of take %s: the still of shot %d could not be drawn (%s), so it is made from its words",
                            self.take_id, i + 1, exc)
                continue
            dest = self.dir / f"p{i:03d}-kf.png"
            part_file = dest.with_suffix(".part.png")
            self.dir.mkdir(parents=True, exist_ok=True)
            await asyncio.to_thread(part_file.write_bytes, png)
            replace_file(part_file, dest)
            part["picture"] = f"part:{dest.name}"
            drawn += 1
            self.save()
        log.info("Video of take %s: drew %d of %d scene stills with %s", self.take_id, drawn, len(want), painter)
        if drawn < len(want):
            self.notice("Some scene pictures could not be drawn, so those shots were made from their words alone.")
        await _free()

    async def know_details(self) -> None:
        """Have what was typed about the singers in English."""
        await _learn_details(self.job, self.take_id, self.settings["ltx_details"].values())
        self.settings["ltx_details"] = _details_in_english(self.settings["ltx_details"])

    async def enhance(self, indices: list[int]) -> None:
        """Gemma rewrites the scenes' words in the video model's caption style.  Not the singer's: that wording is
        tuned for the lips, and rewriting it invents ages and hair."""
        if not (self.settings.get("ltx_enhance") and artwork.gemma_ready()):
            return
        todo = [i for i in indices if self.plan[i].get("camera") != "singer" and not self.plan[i].get("enhanced")]
        w, h = animation.ltx_sizes_for(self.format, "standard", self.state.get("size"))
        for n, i in enumerate(todo):
            _check(self.job)
            _tell(self.job, "Polishing the scenes", n / len(todo))
            part, image = self.plan[i], None
            if part.get("new", True):
                image, _ = await self.opening(i, w, h)
            got = await jobs._run_graph("animate", self.job["id"],
                                        animation.ltx_enhance_graph(part["prompt"], int(part["seed"]), image=image))
            part["enhanced"] = (jobs.extract_text_output(got, "PreviewAny") or "").strip()
            self.save()
        if todo:
            await _free()

    # ---- the shots

    def _from_draft(self, i: int) -> Path | None:
        """A draft shot's saved first pass, which its high-quality version is made from."""
        p = self.dir / (self.plan[i].get("latent") or f"p{i:03d}-s1.pt")
        return p if jobs.can_ltx_latent_cache() and p.is_file() and p.stat().st_size > 0 else None

    async def shoot_all(self, indices: list[int], upgrade: bool = False) -> None:
        """Make these shots, in order."""
        if any(self.plan[i].get("camera") == "singer" and not (upgrade and self._from_draft(i)) for i in indices) \
                and self.vocal is None:
            self.vocal = await lead_vocal(self.take, self.staged, self.job)
        self.job["span"] = self.job["spans"]["encode"]
        await self.know_details()
        encoded = await encode_prompts([{**p, "enhanced": "", "prompt": self.says(i) if i in indices else p["prompt"]} for i, p in enumerate(self.plan)], indices, self.job["id"], self.job)
        try:
            for n, i in enumerate(indices):
                _check(self.job)
                await self.shoot(i, n, len(indices), encoded.get(i), upgrade)
        finally:
            if encoded:
                drop_encoded(self.job["id"])

    async def shoot(self, i: int, n: int, of: int, encoded: str | None, upgrade: bool) -> None:
        """Make one shot, and keep it: the clip exactly as the engine wrote it (not a frame lost, so the joined video
        stays in time), its last frame, a small picture and a copy with the sound to play."""
        job, part, began = self.job, self.plan[i], time.time()
        token = f"ltx-{job['id']}-{i}"
        quality = "standard" if upgrade else self.quality_of(i)
        w, h = animation.ltx_sizes_for(self.format, quality, self.state.get("size"))
        seconds = part["frames"] / animation.LTX_FPS
        singer = part.get("camera") == "singer"
        no_singer_yet = singer and part.get("new", True) and not part.get("singer") and not self.has_singer \
            and (not self._singer_frames() or (upgrade and i == self._lead_shots()[0]))
        image, tail = await self.opening(i, w, h)
        said = self.says(i)
        latent = self._from_draft(i) if upgrade else None
        keeps_latent = quality == "draft" and jobs.can_ltx_latent_cache()
        if latent:
            graph = animation.ltx_upgrade_graph(await jobs._upload(latent, f"{token}-s1.pt"), image, said,
                                                int(part["seed"]), token, cond_name=encoded, tail_video=tail)
        else:
            alone = bool(self.vocal and singer and self.settings.get("ltx_vocal_audio", True))
            wav = self.work / f"a{i}.wav"
            await asyncio.to_thread(subprocess.run, [
                "ffmpeg", "-v", "error", "-y", "-ss", f"{part['audio_at']:.3f}", "-i",
                str(self.vocal if alone else self.staged), "-t", f"{seconds:.3f}", "-ac", "2", "-ar", "48000",
                "-af", "apad", str(wav)], check=True, capture_output=True, timeout=120)
            graph = animation.ltx_graph(image, await jobs._upload(wav, f"{token}.wav"), said, w, h, int(part["frames"]),
                                        int(part["seed"]), token, strength=self._hold(part, bool(tail)),
                                        quality=quality, cond_name=encoded,
                                        save_latent=f"{token}-s1" if keeps_latent else None, tail_video=tail)
            part["vocal_isolated"] = alone
        job["span"] = job["spans"]["shoot"]
        shot, total, far = i + 1, len(self.plan), n / of
        if total == 1:
            _tell(job, "Finishing the video" if upgrade else "Making the video", far)
        elif upgrade:
            _tell(job, f"Finishing shot {shot} of {total}", far)
        else:
            _tell(job, f"Making shot {shot} of {total}", far)
        job.update(parts_done=n, parts=of, active_part=i)
        result = await self._run(graph, n, of)
        await self._keep(i, result, quality, seconds, keeps_latent and not latent)
        kind = "upgrade" if latent else "large" if quality == "standard" and animation.is_large(self.state) else quality
        if n or animation.shot_seconds_known(kind) is None:   # the first loads the model
            bump_average(f"video_{'standard_large' if kind == 'large' else kind}", (time.time() - began) * 10 / seconds)
        if no_singer_yet:
            await self._keep_singer(i, seconds)

    def _hold(self, part: dict, on_tail: bool) -> float:
        """How closely a shot holds to the picture it opens on: a carried-on one tightly, to keep things moving as they
        were; the singer's own picture closely; a scene's still loosely, to leave it room to move."""
        fresh = part.get("new", True)
        if on_tail:
            return 0.95
        if part.get("camera") == "singer":
            return (0.90 if fresh else 0.85) if part.get("singer") or self.has_singer else (0.72 if fresh else 0.82)
        return 0.78 if isinstance(part.get("picture"), str) and part["picture"] not in ("", "none") else 0.72

    async def _run(self, graph: dict, n: int, of: int) -> dict:
        """The engine makes a shot; one that ran out of memory is tried once more with the engine cleared."""
        job = self.job

        async def watch() -> None:
            while True:
                await asyncio.sleep(0.7)
                frac = (jobs.ENGINE.progress.get(jobs.CURRENT.get("prompt_id") or "") or {}).get("frac") or 0.0
                _tell(job, job["stage"], (n + min(frac, 1.0)) / of)

        watcher = asyncio.create_task(watch())
        try:
            try:
                return await jobs._run_graph("animate", job["id"], graph)
            except RuntimeError as exc:
                if _stopped(job, exc) or not re.search(r"out of memory|\boom\b", str(exc), re.I):
                    raise
                log.warning("Video of take %s: out of GPU memory, so the engine is cleared and the shot tried again", self.take_id)
                await _free()
                await asyncio.sleep(1.5)
                return await jobs._run_graph("animate", job["id"], graph)
        finally:
            watcher.cancel()

    async def _fetch(self, item: dict, dest: Path) -> None:
        part_file = dest.with_name(f"{dest.stem}.part{dest.suffix}")
        await jobs.ENGINE.download(item, part_file)
        replace_file(part_file, dest)
        jobs._drop_engine_output(item)

    async def _keep(self, i: int, result: dict, quality: str, seconds: float, latent: bool) -> None:
        part = self.plan[i]
        outs = jobs._outputs_of(result, ("YeufonicSaveClip",))
        video = next((o["videos"][0] for o in outs if o.get("videos")), None)
        end = next((o["images"][0] for o in outs if o.get("images")), None)
        if not video or not end:
            raise RuntimeError("the engine made no video")
        self.dir.mkdir(parents=True, exist_ok=True)
        clip = self.dir / part["clip"]
        await self._fetch(end, self.dir / part["end_frame"])
        await self._fetch(video, clip)
        if latent:
            item = next((o["latents"][0] for o in jobs._outputs_of(result, ("YeufonicSaveLatent",)) if o.get("latents")), None)
            if item:
                part["latent"] = part.get("latent") or f"p{i:03d}-s1.pt"
                await self._fetch(item, self.dir / part["latent"])
        got = await asyncio.to_thread(frames_in, clip, 0)
        if got and got != int(part["frames"]):
            log.warning("Video of take %s: shot %d has %d frames where %d were asked for", self.take_id, i + 1, got, part["frames"])
        play = self.dir / f"p{i:03d}-play.mp4"
        part_file = play.with_suffix(".part.mp4")
        # the sound runs past the picture, so -shortest cuts the sound and not the last frames
        mux = await asyncio.to_thread(subprocess.run, [
            "ffmpeg", "-v", "error", "-y", "-i", str(clip), "-ss", f"{part['audio_at']:.3f}", "-t", f"{seconds + 0.25:.3f}",
            "-i", str(self.staged), "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
            "-shortest", "-movflags", "+faststart", str(part_file)], capture_output=True, timeout=60)
        if mux.returncode == 0 and part_file.is_file() and part_file.stat().st_size > 0:
            replace_file(part_file, play)
        else:
            part_file.unlink(missing_ok=True)
        await asyncio.to_thread(shot_thumb, clip, self.dir / part["thumb"])
        part.update(done=True, quality=quality)
        self.save()

    async def cast_singers(self) -> None:
        """Pictures of everyone the plan has singing who has none in this video yet."""
        wanted = list(dict.fromkeys(p["singer"] for p in self.plan if p.get("singer")))
        if animation.TOGETHER in wanted:
            wanted = [w for w in wanted if w != animation.TOGETHER] + [animation.TOGETHER]      # drawn from the pictures of each
        lo, hi = self.job["spans"]["ready"]
        for n, spec in enumerate(wanted):
            drawn = (self.state.get("singers") or {}).get(spec)
            if spec == animation.TOGETHER:
                if not drawn and not animation.can_pair(self.take_id, self.settings):
                    await self._take_turns()
                    return
            elif not drawn and animation.picture_missing(self.take_id, spec):
                self.notice("A singer's picture has been deleted, so the main singer has their shots.")
                for p in self.plan:
                    if p.get("singer") == spec:
                        p.pop("singer")
                continue
            try:
                await self.cast(spec, span=(lo + (hi - lo) * n / len(wanted), lo + (hi - lo) * (n + 1) / len(wanted)))
            except Exception as exc:  # noqa: BLE001
                if _stopped(self.job, exc):
                    raise
                if spec == animation.TOGETHER:
                    log.warning("Video of take %s: the two singers could not be drawn together (%s), so they take turns", self.take_id, exc)
                    self.notice("The two singers could not be drawn together, so they take turns.")
                    await self._take_turns()
                    return
                log.warning("Video of take %s: a singer could not be drawn into it (%s), so their picture is used as it is", self.take_id, exc)
                name = f"cast-{uuid.uuid4().hex[:8]}-0.png"
                (self.dir / name).write_bytes(animation.resolve_picture_spec(self.take_id, spec).read_bytes())
                self.state["singers"][spec] = [name]
                self.save()

    async def _take_turns(self) -> None:
        """The shots of the two singers together, given to one and then the other."""
        lead = self.settings["ltx_singer"] if animation.lead_is_cast(self.take_id, self.settings) else ""
        second, n = self.settings["ltx_singer_2"], 0
        for i, part in enumerate(self.plan):
            if part.get("singer") == animation.TOGETHER:      # those that carry on go with the first of them
                _recast(self, [i, *animation.linked_after(self.plan, i)], second if n % 2 and second else lead)
                n += 1
        await self.cast_singers()

    async def cast(self, spec: str, again: bool = False, span: tuple[float, float] | None = None) -> None:
        """Pictures of someone else to sing in this video, drawn from theirs into its setting and kept with it.  They
        are drawn once, so every shot given to them shows the same person, unless they are asked for `again`."""
        singers = self.state.setdefault("singers", {})
        if singers.get(spec) and not again and all((self.dir / n).is_file() for n in singers[spec]):
            return
        if spec == animation.TOGETHER:
            if not animation.can_pair(self.take_id, self.settings):
                raise RuntimeError("there are not two singers in this video")
            srcs = [await self._shown(who) for who in (self.settings["ltx_singer"], self.settings["ltx_singer_2"])]
        elif animation.picture_missing(self.take_id, spec):
            raise RuntimeError("that picture was not found")
        else:
            srcs = [animation.resolve_picture_spec(self.take_id, spec)]
        tag, names = uuid.uuid4().hex[:8], []

        def keep(_label: str, png: bytes) -> None:
            names.append(f"cast-{tag}-{len(names)}.png")
            (self.dir / names[-1]).write_bytes(png)

        if artwork.flux2_ref_ready():
            self.job["span"] = span or self.job["spans"]["singer"]
            await _draw_singer(self.job, self.take_id, self.settings, srcs, self.format, keep, place=True, again=again,
                               who=[self.settings["ltx_singer"], self.settings["ltx_singer_2"]] if spec == animation.TOGETHER else [spec])
            await _free()
        else:
            log.warning("Video of take %s: there is no FLUX.2 klein to draw the new singer into its setting, so their "
                        "picture is used as it is", self.take_id)
            keep("", srcs[0].read_bytes())
        singers[spec] = names
        self.save()

    async def _shown(self, spec: str) -> Path:
        """What one of the two singers looks like in this video."""
        if spec == self.settings["ltx_singer"] and not animation.lead_is_cast(self.take_id, self.settings):
            return self.keep_picture({"picture": "singer", "singer_angle_idx": 0})
        await self.cast(spec)
        return self.dir / self.state["singers"][spec][0]

    async def _keep_singer(self, i: int, seconds: float) -> None:
        """Frames of whoever the first singing shot shows, from late in it once they have settled, for the later ones
        to open on."""
        clip, got = self.dir / self.plan[i]["clip"], 0
        for k, at in enumerate(max(1.5, seconds * f) for f in (0.60, 0.78, 0.92) if seconds * f < seconds - 0.15):
            made = await asyncio.to_thread(subprocess.run, [
                "ffmpeg", "-v", "error", "-y", "-ss", f"{at:.2f}", "-i", str(clip), "-frames:v", "1",
                str(self.dir / f"singer-ref-{k}.png")], capture_output=True, timeout=60)
            got += made.returncode == 0
        if not got and not self._singer_frames() and (self.dir / self.plan[i]["end_frame"]).is_file():
            shutil.copyfile(self.dir / self.plan[i]["end_frame"], self.dir / "singer-ref-0.png")

    # ---- the video

    async def join(self) -> tuple[Path, dict[str, Any]]:
        """The shots as one silent video, and what it was made from."""
        job, state = self.job, self.state
        job["span"] = (0.95, 1.0) if job.get("parts") else (0.0, 1.0)      # all there is to do, where no shot was made

        def tell(part: float) -> None:
            _check(job)
            _tell(job, "Putting it together", part)

        tell(0.0)
        job["active_part"] = None
        out = self.work / "silent.mp4"
        length = float(state["seconds"])
        grain = animation.load_settings(self.take_id)["ltx_grain"]      # as chosen now, not when its shots were planned
        await asyncio.to_thread(join_clips, [self.dir / p["clip"] for p in self.plan], self.plan,
                                *animation.FORMATS[self.format], length, out, grain, tell)
        keys = ("at", "audio_at", "frames", "overlap", "transition", "camera", "new", "prompt", "sung", "enhanced")
        return out, {"start": float(state.get("start") or 0.0), "length": length, "parts": len(self.plan),
                     "film": uuid.uuid4().hex[:12], "seed": state.get("seed"), "model": "ltx-2.5", "grain": grain,
                     "quality": jobs.video_quality(state.get("quality")), "transition": state.get("transition") or "cut",
                     "beat_locked": bool(state.get("beat_locked")), "enhanced": bool(self.settings.get("ltx_enhance")),
                     "vocal_isolated": bool(state.get("vocal_isolated")), "sync_source": state.get("sync_source") or "none",
                     "plan": [{k: p[k] for k in keys if k in p} for p in self.plan]}


# ------------------------------------------------------------------------------------------------ a video job

# How much of the bar each stretch of a job has: a video spends nearly all of it on the shots, one only planned on
# the scenes and their pictures.
MAKING = {"story": (0.0, 0.01), "singer": (0.01, 0.02), "ready": (0.0, 0.02), "direct": (0.02, 0.03),
          "stills": (0.03, 0.05), "encode": (0.05, 0.055), "shoot": (0.055, 0.95)}
PLANNING = {**MAKING, "story": (0.0, 0.2), "singer": (0.2, 0.4), "ready": (0.4, 0.5), "direct": (0.5, 0.65),
            "stills": (0.65, 1.0)}


async def make(job: dict, take: dict, staged: Path, work: Path) -> tuple[str, Path | None, dict[str, Any]]:
    """Run a video job: the video's name, the silent video (None where nothing was joined) and what it was made from."""
    job["spans"] = PLANNING if job.get("prepare") else MAKING
    saved = job.get("upgrade_name") or (job.get("edit") or {}).get("name")
    name = saved or animation.render_name(job["format"], "preview" if job["preview"] else job["length"])
    state = animation.load_parts_plan(take["id"], name) if (saved or job.get("resume")) else None
    if saved and not state:
        raise RuntimeError("the shots of this video were not found")
    if job.get("quick") and job.get("stop_at") == "story":
        job["spans"] = {**PLANNING, "singer": (0.0, 0.3), "story": (0.3, 1.0)}
        await _quick_start(job, take)
        return "", None, {}
    if state:
        if "film" not in state and animation.is_joined(take["id"], name, state):
            _mark_joined(take["id"], name, state)
        if job.get("resume"):
            animation.quality_as_chosen(take["id"], state, job.get("quality"))
        job["format"] = state.get("format") or job["format"]
        job["length"] = "clip" if state.get("length") == "clip" else "full"
        job["preview"] = state.get("length") == "preview"
        film = Film(job, take, staged, work, name, state)
    else:
        film = await _plan_film(job, take, staged, work, name)
    if job.get("edit"):
        await _change_shots(film, job["edit"])
        if len(film.plan) > 1:      # put together when asked: it takes a while, and there may be more to change
            return name, None, {}
    elif job.get("upgrade_name"):
        if film.missing():
            raise RuntimeError("finish all of the shots before making it in high quality")
        film.state["upgrading"] = True
        film.save()
        await film.shoot_all([i for i in range(len(film.plan)) if film.quality_of(i) != "standard"], upgrade=True)
        film.state["quality"] = "standard"
        film.state.pop("upgrading", None)
        film.save()
    else:
        todo = film.missing()
        if todo:
            await film.cast_singers()       # stopped before they were all drawn, the rest are now
        if todo and not film.state.get("shots_directed"):
            if film.settings.get("ltx_auto_shots", True) and (not job["preview"] or job.get("shot_seconds")):
                await film.direct()
            film.state.update(shots_directed=True, prepared=True)
            film.save()
        if job.get("prepare"):
            return name, None, {}
        await film.enhance(todo)
        await film.shoot_all(todo)
    if film.missing():
        return name, None, {}
    silent, made = await film.join()
    return name, silent, made


async def _plan_film(job: dict, take: dict, staged: Path, work: Path, name: str) -> Film:
    """A new video, planned to the song: the words timed to the voice, the beats found, the shots cut to both.  The
    last video of this shape is set aside only once the new plan is ready to take its place."""
    take_id = take["id"]
    if job.get("quick"):
        await _quick_start(job, take)
    settings = job["settings"]
    job["span"] = job["spans"]["ready"]
    total = float(take.get("duration") or 0.0) or float(library.audio_duration(staged) or 0.0)
    if total <= 0:
        raise RuntimeError("the take's length could not be read")
    english = await _to_english(job, take_id, _typed(settings), {}, _duo(take, settings))
    asked, settings = settings, _in_english(settings, english)
    vocal = await lead_vocal(take, staged, job)
    sync = await lyric_sync(take, vocal, job)
    beats = await song_beats(take, job)
    await _free()
    await measure_song(take, settings)
    await hear_voices(take, settings)
    song = song_of(take, settings, sync=sync, beats=beats, total=total)
    start = min(animation.ltx_start(take, job, total, lines=song.lines, sections=song.sections), max(0.0, total - 2.0))
    length = float(job.get("shot_seconds") or 5.0) if job["preview"] else \
        float(job["clip_seconds"]) if job["length"] == "clip" else total - start
    length = max(2.0, min(length, total - start))
    quality, seed = jobs.video_quality(settings.get("ltx_quality")), random.randint(1, 2 ** 31 - 1000)
    plan = animation.ltx_plan(take_id, settings, song.sections, start, length, song.lines, beats=song.beats,
                              chain_overlap=animation.LTX_CHAIN_OVERLAP if jobs.can_ltx_clip_frames() else 1, total=total,
                              drives=song.drives)
    state = {
        "version": 2, "name": name, "format": job["format"], "length": "preview" if job["preview"] else job["length"],
        "quality": quality, "size": list(animation.ltx_sizes_for(
            job["format"], "large" if settings.get("ltx_quality") == "large" else "standard")),
        "transition": settings.get("ltx_transition") or "cut", "pacing": settings.get("ltx_pacing"),
        "start": start, "seconds": length, "seed": seed, "stamp": animation.picture_stamp(take_id), "film": None,
        "vocal_isolated": bool(vocal), "beat_locked": bool(beats and (beats.get("downbeats") or beats.get("beats"))),
        "sync_source": song.sync_source, "settings": asked, "english": english, "notices": list(job.get("notices") or []),
        "parts": [{**p, "index": i, "seed": seed + i, "done": False, "quality": quality, "enhanced": "",
                   "clip": f"p{i:03d}.mp4", "end_frame": f"p{i:03d}-end.png", "thumb": f"p{i:03d}.jpg",
                   "latent": f"p{i:03d}-s1.pt"} for i, p in enumerate(plan)]}
    if job["preview"]:
        animation.delete_parts(take_id, name)
    else:
        animation.keep_version(take_id, name)
    typed = {e["prompt"]: asked["ltx_overrides"][k]["prompt"] for k, e in settings["ltx_overrides"].items() if e.get("prompt")}
    for p in state["parts"]:      # a shot whose words were changed before is shown with them as they were typed
        if p.get("custom_prompt") and typed.get(p["prompt"], p["prompt"]) != p["prompt"]:
            p["shot_text"] = typed[p["prompt"]]
    _set_moods(state["parts"], settings, _duo(take, settings))
    film = Film(job, take, staged, work, name, state)
    film.vocal = vocal
    lost = animation.lost_edits(settings, plan) if job["length"] == "full" and not job["preview"] else []
    if lost:
        film.notice("Some changes made to single shots no longer match any shot, so they were left out.")
    film.save()
    await film.cast_singers()
    film.keep_pictures()
    film.save()
    log.info("Video of take %s (%s): %d shots over %.1f s, %d of them the singer", take_id, name, len(plan), length,
             sum(1 for p in plan if p["camera"] == "singer"))
    if (treatments.get(settings.get("ltx_treatment")) or {}).get("follows"):
        log.info("Video of take %s follows the music: %s", take_id, ", ".join(
            f"{d['at']:.0f}-{d['until']:.0f} s {d['drive']}" for d in song.drives or []) or "by its sections, for it was not measured")
    return film


def _mark_joined(take_id: str, name: str, state: dict[str, Any]) -> None:
    """A video joined before shots and video said which belonged to which: say so now, before its shots change."""
    about = animation.folder(take_id) / f"{name}.json"
    try:
        meta = json.loads(about.read_text(encoding="utf-8"))
        state["film"] = uuid.uuid4().hex[:12]
        meta["engine"] = {**(meta.get("engine") or {}), "film": state["film"]}
        about.write_text(json.dumps(meta), encoding="utf-8")
    except (OSError, ValueError):
        state.pop("film", None)


def joined(take_id: str, name: str, made: dict[str, Any]) -> None:
    """The video on disk is these shots: said in the plan once the file is in place, so a stop before that joins again."""
    state = animation.load_parts_plan(take_id, name)
    if state:
        state.update(film=made["film"], grained=bool(made.get("grain")))
        state.pop("film_was", None)
        animation.save_parts_plan(take_id, name, state)


# ------------------------------------------------------------------------------------------------ changing one shot

def _tuned_for_singing(text: str) -> bool:
    return "Keep the exact same visual medium" in text


def _reword(film: Film, part: dict, text: str) -> None:
    """The person's own words for a shot.  What keeps the shot like the rest of the video is added to them, unless
    they are the whole description with that already in it."""
    typed, text = text, (film.state.get("english") or {}).get(text, text)
    if part["camera"] == "singer":
        prompt = text if _tuned_for_singing(text) else _singer_words(film, part, how=text)
    else:
        prompt = text if animation.WORLD_CONSISTENCY in text else \
            f"{text if text[-1] in '.!?' else text + '.'} {animation.WORLD_CONSISTENCY}"
    part.update(prompt=prompt, shot_text=typed, enhanced="", custom_prompt=True, shot_directed=False)


def _sung_instead(text: str, before: dict, part: dict) -> str:
    """The words of one of the singer's shots for the shot that carries on from it: the same but for the line sung."""
    sung, new = ((p.get("sung") or "").strip().rstrip(",;:") for p in (before, part))
    if sung and sung in text:
        return text.replace(sung, new)
    return re.sub(r'\b(sings?) "[^"]*"', lambda m: f'{m.group(1)} "{new}"', text)


def _carry_words(film: Film, group: list[int], text: str, was: str) -> None:
    """The person's own words for a singer's shot, for those that carry on from it too.  They open on its last moment,
    and with a sign in the picture that their words did not mention, the video model wrote the line they sing on it.
    One that has other words of its own keeps them.  `was`: the person's words for the first shot before these."""
    plan, first = film.plan, film.plan[group[0]]
    if first["camera"] != "singer":
        return
    for j in group[1:]:
        part = plan[j]
        if part["camera"] != "singer":
            break
        if part.get("custom_prompt") and not (was and part.get("shot_text") == _sung_instead(was, first, part)):
            log.warning("Video of take %s: shot %d keeps its own words, though the shot it carries on from has new ones",
                        film.take_id, j + 1)
            continue
        said, english = _sung_instead(text, first, part), film.state.get("english") or {}
        if text in english:
            english.setdefault(said, _sung_instead(english[text], first, part))
        _reword(film, part, said)


def _singer_words(film: Film, part: dict, how: str = "") -> str:
    typed = film.settings.get("ltx_prompt") or ""
    perf, expr, frame = animation.performance_of(typed)
    drive = str(part.get("drive") or "")
    full = drive != "quiet" if drive else "chorus" in str(part.get("section_cue") or "")
    if part.get("singer") == animation.TOGETHER:
        said = animation.pair_prompt(part.get("sung") or "" if film.settings.get("ltx_words", True) else "", int(part.get("index") or 0),
                                     full, perf, animation.drive_face(film.settings, expr, drive), how)
        return animation.in_mood(said, part, film.settings, film.duo)
    own = bool(part.get("singer"))       # the story's words are about the singer of the rest
    said = animation.singer_prompt(part.get("sung") or "" if film.settings.get("ltx_words", True) else "",
                                   "" if own else singer_details.looks(animation.singer_of(typed), film._details("")), int(part.get("index") or 0),
                                   full, perf, animation.drive_face(film.settings, expr, drive), frame,
                                   has_portrait=own or bool(film.settings.get("ltx_singer")) or animation.placed_singer(film.settings)
                                   or animation.on_stage(film.settings),
                                   how=how or animation.treatment_move(film.settings, perf, int(part.get("index") or 0), full, drive))
    return animation.in_mood(said, part, film.settings)


def _open_afresh(part: dict) -> None:
    """A shot that carried on from the last becomes one of its own.  It keeps its length: the frames that would have
    overlapped the last shot are cut off when the video is joined."""
    if not part.get("new", True):
        part["trim"] = max(1, int(part.get("overlap") or 1))
        part.update(new=True, transition="cut")


def _angle(film: Film, j: int) -> int:
    """Which picture of its singer a shot opens on: the next after the shot of them before it."""
    who = film.plan[j].get("singer") or ""
    before = sum(1 for k in film._singer_shots() if k < j and (film.plan[k].get("singer") or "") == who)
    return before if who else before % animation.singer_angles(film.settings)


def _recast(film: Film, group: list[int], singer: str) -> None:
    """Give a shot, and those that carry on from it, to another singer ("": the main one).  One that carried on from
    someone else opens afresh, on a picture of the new one."""
    plan, i = film.plan, group[0]
    if not plan[i].get("new", True) and (plan[i - 1].get("singer") or "") != singer:
        _open_afresh(plan[i])
        plan[i]["picture"] = "singer"
    for j in group:
        part = plan[j]
        if part["camera"] != "singer":
            break
        part.update(singer=singer, enhanced="")
        part["singer_angle_idx"] = _angle(film, j)
        typed = film.words(part) if part.get("custom_prompt") else ""
        if typed and not _tuned_for_singing(typed):
            part["prompt"] = _singer_words(film, part, how=typed)
        elif not part.get("custom_prompt"):
            part["prompt"] = _singer_words(film, part)


def _show(film: Film, group: list[int], camera: str) -> None:
    """Turn a shot, and those that carry on from it, to the singer or to a scene.  The singer is whoever sings most of
    the other shots, or, with two, whoever sings those lines."""
    plan, hops = film.plan, 0
    singing = Counter(p.get("singer") or "" for j, p in enumerate(plan) if p["camera"] == "singer" and j not in group)
    usual = singing.most_common(1)[0][0] if singing else ""
    for j in group:
        part = plan[j]
        sings = camera == "singer" and bool(part.get("sung"))
        if j == group[0] or (camera == "singer" and (not sings or hops >= 1 or plan[j - 1]["camera"] != "singer")):
            _open_afresh(part)
        part.pop("opened", None)
        part.pop("stock", None)
        part.pop("cartoon", None)
        part.pop("singer", None)
        part.pop("mood", None)
        part.update(custom_prompt=False, shot_directed=False, enhanced="")
        if sings:
            hops = 0 if part["new"] else hops + 1
            part.update(camera="singer", picture="singer" if part["new"] else None)
            lead = film.settings["ltx_singer"] if film.settings["ltx_singer"] in (film.state.get("singers") or {}) else ""
            together = animation.TOGETHER if animation.can_pair(film.take_id, film.settings) else usual
            whose = {"second": film.settings["ltx_singer_2"], "lead": lead, "both": together}.get(part.get("by") or "", usual)
            if whose:
                part["singer"] = whose
            part["singer_angle_idx"] = _angle(film, j)
            part.pop("shot_text", None)
            part["prompt"] = _singer_words(film, part)
        else:
            sections = (film.settings.get("ltx_board") or {}).get("sections") or {}
            idea = (sections.get(str(part.get("section_cue") or "").lower()) or {}).get("text") \
                or animation.ltx_prompt(film.take_id, film.settings)
            part.update(camera="away" if part.get("sung") else "story", picture="none" if part["new"] else None,
                        prompt=animation.story_prompt(idea, bool(part.get("sung")), _world(film.take_id, film.settings)["who"]))
            part.pop("shot_text", None)


def _bring_back_shots(film: Film, changes: list[dict[str, Any]]) -> None:
    """Bring back how these shots were, each with the ones that were made with it."""
    def kept(c: dict[str, Any]) -> dict[str, Any]:
        hit = next((a for a in film.plan[c["index"]].get("attempts") or [] if a["n"] == int(c["restore"])), None)
        if not hit:
            raise RuntimeError("that version of the shot is no longer kept")
        return hit

    came_back: set[str] = set()
    for c, was in [(c, kept(c)["batch"]) for c in changes]:
        if was in came_back:       # it came back with a shot before it
            continue
        kept(c)
        batch = uuid.uuid4().hex[:8]
        for j, part in enumerate(film.plan):
            old = next((a for a in part.get("attempts") or [] if a["batch"] == was), None)
            if old and not animation.bring_back(film.dir, part, j, old["n"], batch):
                raise RuntimeError("that version of the shot is no longer kept")
        came_back.add(was)
        _unjoin(film)
        film.save()


def _unjoin(film: Film) -> None:
    """The video on disk is not these shots until they are joined again; which it was joined from is remembered."""
    if film.state.get("film"):
        film.state["film_was"] = film.state["film"]
    film.state["film"] = None


async def _change_shots(film: Film, edit: dict[str, Any]) -> None:
    """Make shots again, or bring back how they were, all in one go.  The shots that carry straight on from one are
    made again too, since they start from its last moment.  If it fails or is stopped, the shots finished by then are
    kept and the rest go back as they were."""
    plan, still_only = film.plan, bool(edit.get("still_only"))
    changes = sorted(edit["changes"], key=lambda c: c["index"])
    if any(not 0 <= c["index"] < len(plan) for c in changes):
        raise RuntimeError("that shot was not found")
    for c in changes:
        # given back to the main singer: the pictures of them the rest of the video has, not new ones
        if c.get("singer") == "cover" or (c.get("singer") and c["singer"] == film.settings["ltx_singer"] and plan[c["index"]].get("singer")
                                          and c["singer"] not in (film.state.get("singers") or {})):
            c["singer"] = ""
        else:
            c["singer"] = c.get("singer") or None
    asked = [c for c in changes if c["singer"] and c.get("restore") is None]
    for singer in dict.fromkeys(c["singer"] for c in asked):
        # asked for again on shots that are all theirs already, they are drawn anew
        await film.cast(singer, again=all(plan[c["index"]].get("singer") == singer for c in asked if c["singer"] == singer))
    _bring_back_shots(film, [c for c in changes if c.get("restore") is not None])
    changes = [{"index": c["index"], "camera": c.get("camera"), "singer": c.get("singer"), "mood": c.get("mood"), "text": " ".join(str(c.get("prompt") or "").split())[:2000],
                "group": [c["index"], *animation.linked_after(plan, c["index"])]} for c in changes if c.get("restore") is None]
    if any(c["camera"] == "singer" and not plan[c["index"]].get("sung") for c in changes):
        raise RuntimeError("no one sings in this shot")
    english = film.state.setdefault("english", {})
    told = len(film.job.get("notices") or [])
    english.update(await _to_english(film.job, film.take_id, [c["text"] for c in changes], english, film.duo))
    for said in (film.job.get("notices") or [])[told:]:
        film.notice(said)
    runs: list[dict[str, Any]] = []       # shots that carry on from one another, which are kept or go back together
    for c in changes:
        if not runs or c["index"] not in runs[-1]["shots"]:
            runs.append({"shots": c["group"], "batch": uuid.uuid4().hex[:8], "todo": {j for j in c["group"] if film.made(j)}})
        runs[-1]["todo"].add(c["index"])
    before = {j: json.loads(json.dumps(plan[j])) for r in runs for j in r["shots"]}
    taken: dict[Path, Path] = {}      # pictures to be drawn again, put aside until they are
    try:
        for r in runs:
            for j in r["shots"]:
                if film.made(j) and not still_only:
                    animation.set_aside(film.dir, plan[j], j, r["batch"])
        rewrite: set[int] = set()
        for c in changes:
            i, part, camera, text = c["index"], plan[c["index"]], c["camera"], c["text"]
            if camera:
                _show(film, c["group"], camera)
            if c["singer"] is not None:
                _recast(film, c["group"], c["singer"])
            elif text and not camera:
                for j in c["group"][1:]:
                    if plan[j]["camera"] != "singer":
                        plan[j].update(shot_directed=False, custom_prompt=False)
            part["seed"] = random.randint(1, 2 ** 31 - 1000)
            part.pop("opened", None)
            if text:
                if part["camera"] != "singer" and not part.get("new", True) and treatments.singers_named(english.get(text, text), film.duo):
                    _open_afresh(part)      # on a picture with the singer in it: the last shot's end may not have them
                    part["picture"] = "none"
                was = str(part.get("shot_text") or "") if part.get("custom_prompt") else ""
                _reword(film, part, text)
                _carry_words(film, c["group"], text, was)
                if "mood" in part and animation.own_words(part) and animation.mood_told(part["prompt"]) != part["mood"]:
                    part.pop("mood")        # the face was written over as well
            if c["mood"] is not None and part["camera"] == "singer":
                part["mood"] = c["mood"]        # of this shot alone: those that carry on from it have moods of their own
                part["prompt"] = animation.in_mood(part["prompt"], part, film.settings, film.duo)
                if part.get("shot_text") and animation.own_words(part):
                    part["shot_text"] = part["prompt"]
            if camera or text or still_only:
                if str(part.get("picture")).startswith("part:") and (still := film.dir / Path(part["picture"][5:]).name).is_file():
                    taken[still] = still.with_suffix(".was.png")
                    replace_file(still, taken[still])
                rewrite |= set(c["group"])
        await film.cast_singers()
        typed = {c["index"] for c in changes if c["text"]}
        # one with words of its own, and not given others, is only drawn again: nobody writes it anew
        rewrite = {j for j in rewrite - typed if plan[j]["camera"] != "singer" and not plan[j].get("custom_prompt")}
        film.save()
        if rewrite:
            await film.direct(only=rewrite)
        draw = []
        for c in changes:
            part, pic = plan[c["index"]], str(plan[c["index"]].get("picture") or "none")
            if part.get("new", True) and part["camera"] != "singer" and c["index"] not in rewrite \
                    and pic.startswith(("none", "part:") if c["text"] else "part:"):
                # made again as it is, it still gets a new picture: a third arm is in the picture, so every clip
                # opened on it has one
                draw.append(c["index"])
        if draw and artwork.flux2_ref_ready():
            await film._draw_stills(draw, _world(film.take_id, film.settings))
        for c in changes:
            still = film.dir / f"p{c['index']:03d}-kf.png"
            if still in taken and not still.is_file() and not (c["text"] or c["camera"]):
                replace_file(taken[still], still)       # it could not be drawn: the same words keep the picture they had
        film.save()
        if not still_only:
            todo = sorted(j for r in runs for j in r["todo"])
            await film.enhance(todo)
            await film.shoot_all(todo)
            if todo:
                _unjoin(film)
                film.save()
    except BaseException as exc:
        for r in runs:
            if not still_only and all(film.made(j) for j in r["todo"]):
                _unjoin(film)       # finished before it stopped: kept, for the video to be joined with
                continue
            for j in r["shots"]:
                tried = next((a for a in plan[j].get("attempts") or [] if a["batch"] == r["batch"]), None)
                if tried:
                    animation.bring_back(film.dir, plan[j], j, tried["n"])
                else:
                    plan[j].clear()
                    plan[j].update(before[j])
                    still = film.dir / f"p{j:03d}-kf.png"
                    if taken.get(still) and taken[still].is_file():
                        replace_file(taken[still], still)
            if not isinstance(exc, asyncio.CancelledError):
                log.warning("Video of take %s: shot %d was not made again (%s), so it is back as it was", film.take_id,
                            r["shots"][0] + 1, exc)
        film.save()
        raise
    finally:
        for was in taken.values():
            was.unlink(missing_ok=True)


# ------------------------------------------------------------------------------------------------ Guided

def with_story_text(take: Any, settings: dict[str, Any]) -> dict[str, Any]:
    """The settings with the story's text written from its pieces, unless the text was edited by hand."""
    settings = animation.clean_settings(settings)
    if settings["ltx_board"] and not settings["ltx_hand"]:
        song = song_of(take)
        cues = [c["cue"] for c in song.cues]
        cues += [cue for cue in settings["ltx_board"]["sections"] if cue not in cues]
        settings["ltx_prompt"] = animation.board_text(settings["ltx_board"], cues, not song.words)
    return settings


def _voice_to_make_up(take: dict, quick: dict, settings: dict) -> str:
    """Whether a "male" or a "female" singer is to be drawn for a cover with nobody on it: left to the pictures, a
    woman's song was sung by a man.  "" for none: nobody sings, no voice is named, or nothing here draws."""
    if not quick.get("from_cover") or quick.get("keep_story") or not animation.cover_shows_nobody(take["id"]) \
            or artwork.resolve_drawer(None) not in ("local", "external"):
        return ""
    song = song_of(take)
    return animation.voices_in(song.words, take["style"], settings)[0] if song.words else ""


async def _made_up_singer(job: dict, take: dict, voice: str) -> str:
    """Words to draw a singer from where nobody is on the cover: a man or a woman, as is heard, who suits the music."""
    who = {"male": "man", "female": "woman"}[voice]
    words = f"A realistic photograph of a {who} who sings this kind of music: {take['style']}. No instrument and no microphone."
    helper = enricher()
    for _ in range(2 if helper else 0):
        try:
            return (await enrich_singer(job, words, helper["id"]))["prompt"]
        except jobs.NeedsGpu:       # the external LLM could not: this job has the GPU, so Gemma is asked at once
            continue
        except Exception as exc:  # noqa: BLE001
            if _stopped(job, exc):
                raise
            log.warning("The made-up singer of take %s is drawn from a few words, as no description was written (%s)", take["id"], exc)
            break
    return f"Realistic photograph of a {who} in their thirties, a singer, from the waist up, facing the viewer, the whole face clear, plain background."


async def _quick_start(job: dict, take: dict) -> None:
    """What Guided asks for: from who is in it and a look, write the story and draw the singer's angles, into the
    same Storyboard a person would fill in by hand."""
    quick, take_id = job["quick"], take["id"]
    settings = animation.clean_settings(job["settings"])
    if quick.get("describe"):
        job["span"] = job["spans"]["singer"]
        _tell(job, "Drawing the singer")
        made = await draw_portrait(job, quick["describe"], take_id)
        settings.update(ltx_singer=f"u:{made['id']}", ltx_singer_angles=[], ltx_singer_photos=[])
    elif voice := _voice_to_make_up(take, quick, settings):
        job["span"] = job["spans"]["singer"]
        try:
            words = await _made_up_singer(job, take, voice)
            await _free()
            _tell(job, "Drawing the singer")
            made = await draw_portrait(job, words, take_id)
            settings.update(ltx_singer=f"u:{made['id']}", ltx_singer_angles=[], ltx_singer_photos=[])
        except Exception as exc:  # noqa: BLE001
            if _stopped(job, exc):
                raise
            log.warning("Video of take %s: its made-up singer could not be drawn (%s), so the video model makes them up", take_id, exc)
        await _free()
    job["span"] = job["spans"]["story"]
    if not quick.get("keep_story"):
        board = dict(settings.get("ltx_board") or animation.clean_board({"perf": "move"}))
        _tell(job, "Writing the story")
        song = song_of(take)
        cues = [c["cue"] for c in song.cues]
        looks_own = lambda: bool((treatments.get(settings["ltx_treatment"]) or {}).get("shots"))  # noqa: E731
        try:
            if not (artwork.gemma_ready() or llm.is_external_enabled()):
                raise LookupError
            told = await write_storyline(job, take_id, board=board, settings=settings)
            fill = told["fill"]
            board.update(place=fill["place"] or board.get("place") or "")
            board["people"] = fill["people"]
            if settings["ltx_treatment"] and not fill["people"] and not _stars(settings):
                log.warning("The story for take %s does not say what its people look like: they may change from scene to scene", take_id)
            if fill["singer"] and not board.get("looks"):
                board["looks"] = fill["singer"]
            board["sections"] = {c: {"text": fill["sections"].get(c, ""), "camera": "auto", "new": False} for c in cues}
            settings["ltx_director_cuts"], settings["ltx_on_stage"], settings["ltx_film"] = told["director_cuts"], told["on_stage"], told["film"]
            settings["ltx_told_two"] = bool(settings["ltx_singer_2"])
        except LookupError:
            if looks_own():
                _notice(job, "No story was written: that needs the Lyric drafts model or an external LLM. The scenes are the look's own.")
            else:
                _notice(job, "No story was written: that needs the Lyric drafts model or an external LLM. The scenes follow the cover instead.")
        except Exception as exc:  # noqa: BLE001
            if _stopped(job, exc):
                raise
            log.warning("Video of take %s: the story could not be written (%s)", take_id, exc)
            if looks_own():
                _notice(job, "The story could not be written, so the scenes are the look's own.")
            else:
                _notice(job, "The story could not be written, so the scenes follow the cover instead.")
        settings.update(ltx_board=board, ltx_prompt=animation.board_text(board, cues, not song.words), ltx_hand=False)
        await _free()
    else:
        settings = with_story_text(take, settings)
    settings = animation.clean_settings(settings)
    if job.get("stop_at") == "story":
        job["settings"] = animation.save_settings(take_id, settings)
        return
    settings["ltx_singer_photos"] = photos = animation.own_photos(settings)
    placed = animation.angles_for(settings)
    if photos and (not settings["ltx_treatment"] or animation.on_stage(settings)):
        # Pictures of them picked by hand, where they are to be seen already: used as they are.  Two singers without a
        # treatment are drawn into one place, and one's pictures of another place would not be in it.
        if not settings["ltx_singer_2"] or settings["ltx_treatment"]:
            settings.update(await _own_angles(job, take_id, settings, photos))
    elif settings["ltx_angles_for"] != placed and settings["ltx_cutaways"] != "all" and artwork.flux2_ref_ready():      # the singer belongs in another world now
        settings["ltx_singer_angles"] = []
    settings = animation.save_settings(take_id, settings)
    if (settings["ltx_singer"] or placed) and not settings["ltx_singer_angles"] and settings["ltx_cutaways"] != "all" \
            and artwork.flux2_ref_ready() and not animation.lead_is_cast(take_id, settings):
        job["span"] = job["spans"]["singer"]
        try:
            made = await draw_angles(job, take_id, settings["ltx_singer"], fmt=job["format"])
            settings.update(ltx_singer_angles=made["angles"], ltx_angles_for=made["angles_for"])
            if settings["ltx_singer"] and not animation.placed_singer(settings):       # their picture is one the shots start from too
                main = settings["ltx_singer"]
                for near, way in (await look_at_photos(job, take_id, settings, [main])).values():
                    settings["ltx_singer_views"] = {main: _view(near, way),
                                                    **{a: "front" for a in settings["ltx_singer_angles"]}}
                settings = animation.save_settings(take_id, settings)
        except Exception as exc:  # noqa: BLE001
            if _stopped(job, exc):
                raise
            log.warning("Video of take %s: the singer's other angles could not be drawn (%s)", take_id, exc)
        await _free()
    job["settings"] = animation.clean_settings(settings)


# ------------------------------------------------------------------------------------------------ what the Storyboard asks for

async def draw_portrait(job: dict, prompt: str, take_id: str = "", kind: str = "portrait") -> dict[str, Any]:
    """Draw a singer or a scene from a description, into the uploads (never onto a take's cover)."""
    words = " ".join(str(prompt or "").split())[:1500]
    drawer = artwork.resolve_drawer(None)
    if drawer == "local":
        png = await jobs._draw_on_engine(f"portrait-{job['id']}", words, as_given=True)
        painter = artwork.resolve_klein_name(None)
    elif drawer == "external":
        png, painter = await artwork.draw(words, as_given=True), artwork.resolve_image_model(None)
    else:
        raise RuntimeError("no image generator is set up yet")
    pool_id = artwork.add_to_pool(png, name=words[:60], take_id=take_id, kind=kind)
    log.info("Drew %s %s with %s", kind, pool_id, painter)
    return {"id": pool_id, "painter": painter}


def enricher() -> dict[str, str] | None:
    """Who writes out a few words about a singer in full: whoever Settings has describing the take pictures, or None
    where that is no LLM.  The external one chosen but not there falls back to Gemma, as it does for those."""
    who = artwork.describer()
    return {"id": who, "name": llm.get_config()["model"] if who == "external" else "Gemma"} if who != "take" else None


async def enrich_singer(job: dict, prompt: str, who: str) -> dict[str, Any]:
    """A few words about a singer written out as a full prompt, for the person to read and change before it is drawn."""
    _tell(job, "Writing the description")
    ask, passed_over = llm.singer_prompt_request(" ".join(prompt.split())[:1500]), artwork.words_passed_over()
    if who == "external" and not job.get("external_failed"):
        try:
            # an override, though empty, keeps the pop-up away: what happened is said beside the button
            words = llm.tidy_singer_prompt(await llm.chat_complete([{"role": "user", "content": ask}], temperature=0.7,
                                                                   max_tokens=4096, timeout=120, config_override={}))
            if words:
                return {"prompt": words}
            raise RuntimeError("the reply was not a description")
        except Exception as exc:  # noqa: BLE001
            _check(job)
            if not artwork.gemma_ready():
                raise
            log.warning("The external LLM did not write the singer's description (%s), so Gemma writes it instead", exc)
            artwork.record_external_words_failure(str(exc))
            job["external_failed"] = True
            raise jobs.NeedsGpu from exc
    if passed_over and not job.get("external_failed"):
        log.warning("The singer's description is not written by the external LLM, as %s; Gemma writes it instead", passed_over)
    words = llm.tidy_singer_prompt(await jobs.gemma_text(f"singer-{job['id']}", ask, max_length=500, temperature=0.7))
    if not words:
        raise RuntimeError("the reply was not a description; try again")
    return {"prompt": words, "instead": bool(passed_over or job.get("external_failed"))}


SINGER_SETS_KEPT = 8        # of a take, the ones used last


def _singer_set(take_id: str, key: str) -> list[bytes]:
    """The pictures of a singer drawn before from the same picture of them, for the same place and look."""
    about = animation.folder(take_id) / "singers" / f"{key}.json"
    try:
        count = int(json.loads(about.read_text(encoding="utf-8"))["pictures"])
        found = [(about.parent / f"{key}-{n}.png").read_bytes() for n in range(count)]
        os.utime(about)
        return found
    except (OSError, ValueError, KeyError, TypeError):
        return []


def _keep_singer_set(take_id: str, key: str, pictures: list[bytes], ids: list[str]) -> None:
    """`ids`: what they are among the uploads, where they are."""
    where = animation.folder(take_id) / "singers"
    try:
        where.mkdir(parents=True, exist_ok=True)
        for n, png in enumerate(pictures):
            (where / f"{key}-{n}.png").write_bytes(png)
        part = where / f"{key}.part"
        part.write_text(json.dumps({"pictures": len(pictures), "ids": ids}), encoding="utf-8")
        replace_file(part, where / f"{key}.json")
        for old in sorted(where.glob("*.json"), key=lambda p: p.stat().st_mtime, reverse=True)[SINGER_SETS_KEPT:]:
            _drop_singer_set(old)
    except OSError as exc:
        log.warning("The singer's pictures of take %s could not be kept for another video: %s", take_id, exc)


def _drop_singer_set(about: Path) -> None:
    about.unlink(missing_ok=True)
    for png in about.parent.glob(f"{about.stem}-*.png"):
        png.unlink(missing_ok=True)


def forget_singer_picture(pool_id: str) -> None:
    """A drawn picture deleted by hand was not wanted, so the set it is from is not used again."""
    for about in animation.folder("x").parent.glob("*/singers/*.json"):
        try:
            if pool_id in json.loads(about.read_text(encoding="utf-8")).get("ids", []):
                _drop_singer_set(about)
        except (OSError, ValueError, AttributeError):
            continue


async def _draw_singer(job: dict, take_id: str, settings: dict, srcs: list[Path], fmt: str, keep: Any, told: str = "",
                       place: bool = False, one: bool = False, ways: tuple[tuple[str, str], ...] = SINGER_ANGLES,
                       again: bool = False, who: list[str] | None = None) -> str:
    """Draw a singer from their picture, a way at a time, each handed to `keep`: in a treatment's world, or with `place`
    in the world of any other video; else as in the picture, from other camera positions.  From two pictures, the two of
    them together, or with `one` the same singer seen from different sides.  `ways`: the camera positions.  Those drawn
    before from the same pictures and words are used again, unless new ones are asked for (`again`).  `who`: whose pictures
    these are, where it is not the main singer.  Who drew them."""
    w, h = STILL_SIZES.get(fmt, (1024, 1024))
    refs: list = list(srcs) if artwork.flux2_ref_ready() else []
    # already on a stage in their own picture, they stay there: the camera moves, not they
    treatment = treatments.get(settings.get("ltx_treatment")) if refs and not animation.on_stage(settings) else None
    wanted, painter, seed = ways, "", int(time.time() * 1000) % 2 ** 30
    skin = REAL_SKIN if _realistic(settings, _world(take_id, settings)) else ""
    now = animation.load_settings(take_id)
    set_for = [singer_details.lasting(animation.details_of(now, spec)) for spec in who or [settings.get("ltx_singer") or ""]]
    await _learn_details(job, take_id, set_for)
    set_for = list(_details_in_english(dict(enumerate(set_for))).values())
    if treatment or (place and refs):
        world = _world(take_id, settings)
        where_all, look = world["place"].rstrip("."), (treatment or {}).get("singer_look") or _film_look(settings, world)
        dressed = set_for[0].get("clothes") or treatments.wear(settings.get("ltx_treatment"), world["place"], world["looks"])
        kept = singer_details.kept(KEPT_DRESSED.format(wear=dressed) if dressed else KEPT, {**set_for[0], "clothes": ""})
        redrawn = f"{look} The person in the reference image redrawn in that style, still clearly themselves. " if treatments.stylized(look) else ""
        wanted = tuple((label, redrawn + PLACED_SINGER.format(kept=kept, framing=framing, where=where, place=where_all, look="" if redrawn else look))
                       for (label, where), framing in zip((treatment or {}).get("singer") or PLACED_ANYWHERE, PLACED_FRAMINGS))
        if len(refs) > 1 and one:
            wanted = tuple((label, SAME_SINGER.format(n=min(len(refs), REFS_AT_ONCE)) + how.replace("in the reference image", "in the reference images"))
                           for label, how in wanted)
        elif len(refs) > 1:       # each is dressed and drawn for the look already
            wanted = tuple((label, PLACED_PAIR.format(framing=framing, where=where, place=where_all, look=look))
                           for (label, where), framing in zip(PLACED_ANYWHERE, PAIR_FRAMINGS))
    elif len(refs) > 1 and one:
        wanted = tuple((label, SAME_SINGER.format(n=min(len(refs), REFS_AT_ONCE)) + how.replace("the reference image", "the reference images")
                        + " The singer faces the camera.") for label, how in wanted)
    for d, them in zip(set_for, ("The person in the first reference image", "The person in the second reference image") if len(set_for) > 1 else ("That person",)):
        told += f" {said}" if (said := singer_details.sentence(them, d)) else ""
    asks, key, made, ids = [f"{how} {skin}".rstrip() + told for _, how in wanted], "", [], []
    if refs:
        drawn_from = [hashlib.sha1(await asyncio.to_thread(src.read_bytes)).hexdigest() for src in srcs]
        key = hashlib.sha1(json.dumps([still_painter(), w, h, asks, drawn_from]).encode()).hexdigest()[:16]
        before = [] if again else await asyncio.to_thread(_singer_set, take_id, key)
        if before and len(before) == len(wanted):
            for (label, _), png in zip(wanted, before):
                keep(label, await asyncio.to_thread(_toned, png, settings))
            log.info("The %d angles of the singer drawn before for take %s are used again", len(before), take_id)
            return still_painter()
        refs = [await jobs._upload(src, f"ang-{job['id']}-ref{n or ''}.png") for n, src in enumerate(srcs)]
    log.info("Drawing %d angles of the singer for take %s with %s", len(wanted), take_id, still_painter())
    try:
        for n, (label, _) in enumerate(wanted):
            _check(job)
            angle, total = n + 1, len(wanted)
            if len(refs) > 1 and not one:
                _tell(job, f"Drawing the two singers, angle {angle} of {total}", n / total)
            else:
                _tell(job, "Drawing another close-up from your pictures" if ways is not SINGER_ANGLES else f"Drawing the singer, angle {angle} of {total}", n / total)
            more = refs[1:]
            if len(refs) > REFS_AT_ONCE:
                # the main one every time, and the others in turn: into a look, two new ones for each drawing.  Else they
                # come best first, and move on by one, so as not to pass over the best for some they are far off in
                at = n * (REFS_AT_ONCE - 1 if treatment else 1) % len(more)
                more = (more[at:] + more[:at])[:REFS_AT_ONCE - 1]
            png, painter = await draw_still(f"ang-{job['id']}-{n}", asks[n], refs[:1] + more, width=w, height=h, seed=seed + n * 17)
            made.append(png)
            ids.append(keep(label, await asyncio.to_thread(_toned, png, settings)) or "")
    finally:
        jobs._drop_engine_inputs(f"ang-{job['id']}-*")
    if key:
        await asyncio.to_thread(_keep_singer_set, take_id, key, made, [i for i in ids if i])
    return painter


# Beside the close one, for their own pictures: from one side, but with the whole face shown, which "3/4 side" may not
TURNED = ("Turned a little",
          "Reframe the exact same scene and subject from the reference image as a waist-up camera shot from slightly to one side, with generous "
          "headroom. The body is turned a little to that side and the head faces the camera, with both eyes and both cheeks clearly seen and "
          "nothing in front of the face but the microphone, if there is one. Keep the exact same person, face, eyes, head, surface details, "
          "attire, props, colour grading, lighting, and exact background environment from the reference image completely unchanged, adding no "
          "new features or accessories. Only move the camera a little to the side.")
LOOK_FRAME = ("Look at the singer in this picture. What is the lowest part of their body that can be seen: CHEST, WAIST, HIPS, KNEES or FEET? "
              "Answer with that one word.")
LOOK_FACE = ("Look at the singer in this picture. Which way is their face turned: FRONT (both eyes are seen), SIDE (a profile, only one eye is seen) "
             "or BACK (the face is not seen)? Answer with that one word.")


# Asked only whether it is a photo or a drawing, it took smooth, computer-made portraits that look real for drawings.
LOOK_DRAWN = ("Which of these is this picture most like: a PHOTOGRAPH, a REALISTIC computer image that looks like a photograph, a CARTOON, "
              "an ANIME, a PAINTING or a SKETCH? Answer with that one word.")


async def _is_drawing(job: dict, take_id: str, path: Path) -> bool:
    """Whether a picture of the singer is a drawing and not a photograph, as Gemma sees it, asked nothing else."""
    try:
        said = (await jobs.gemma_text(take_id, LOOK_DRAWN, max_length=12, temperature=0.1, image=path)).upper()
    except Exception as exc:  # noqa: BLE001
        if _stopped(job, exc):
            raise
        log.warning("Video of take %s: the singer's picture could not be looked at (%s), so it is taken for a photograph", take_id, exc)
        return False
    return bool(re.search(r"CARTOON|ANIME|PAINT|SKETCH|DRAW|ILLUSTRAT|WATERCOL", said)) and not re.search(r"PHOTO|REALIS", said)


async def look_at_photos(job: dict, take_id: str, settings: dict, refs: list[str]) -> dict[str, tuple[bool, str]]:
    """Of each of these pictures of the singer, whether they are near enough to be sung from and which way they face, as
    Gemma sees it (asked one thing at a time: of both together it got the distance wrong).  Without Gemma, nothing."""
    seen: dict[str, tuple[bool, str]] = {}
    if not artwork.gemma_ready():
        return seen
    for n, ref in enumerate(refs):
        _check(job)
        _tell(job, "Looking at the singer's pictures", n / len(refs))
        path = animation.singer_picture(take_id, settings) if ref == (settings["ltx_singer"] or "cover") else animation.resolve_picture_spec(take_id, ref)
        try:
            low, turned = [(await jobs.gemma_text(take_id, ask, max_length=12, temperature=0.1, image=path)).upper() for ask in (LOOK_FRAME, LOOK_FACE)]
        except Exception as exc:  # noqa: BLE001
            if _stopped(job, exc):
                raise
            log.warning("Video of take %s: a picture of the singer could not be looked at (%s), so it is used as it is", take_id, exc)
            continue
        way = re.search(r"FRONT|SIDE|BACK", turned)
        if way and re.search(r"CHEST|WAIST|HIPS|KNEES|FEET", low):
            seen[ref] = (not re.search(r"KNEES|FEET", low), way.group(0).lower())
    log.info("The singer's pictures for take %s: %s", take_id, ", ".join(f"{'near' if near else 'far'} {way}" for near, way in seen.values()) or "not looked at")
    return seen


LOOK_SEX = "Is the singer in this picture a MAN or a WOMAN? Answer with that one word."
LOOK_BEARD = ("Look at the singer's chin, cheeks and upper lip in this picture. Which is it: CLEAN-SHAVEN, STUBBLE, MOUSTACHE, GOATEE, SHORT BEARD or "
              "FULL BEARD? Answer with that alone.")
LOOK_GLASSES = "Is the singer in this picture wearing NO GLASSES, GLASSES or SUNGLASSES? Answer with that alone."
LOOK_HAIR = ("Say what the singer's hair is like in this picture, in two to five words: its length, style and colour, such as \"short curly "
             "black hair\" or \"shaved head\". Answer with those words alone.")
# What is answered, first one found, and what it is in the list on the page (animate.js)
_BEARDS = (("FULL", "a full beard"), ("SHORT BEARD", "a short beard"), ("GOATEE", "a goatee"), ("MOUSTACHE", "a moustache"), ("MUSTACHE", "a moustache"),
           ("STUBBLE", "light stubble"), ("SHAVEN", "clean-shaven"))


async def look_at_singer(job: dict, take_id: str, spec: str) -> dict[str, Any]:
    """What Gemma sees of a singer's hair, facial hair and glasses in their picture, asked one thing at a time.  Of a woman's
    face nothing is said: named at all, a beard has been drawn."""
    path = animation.resolve_picture_spec(take_id, spec) if spec else animation.cover_picture(take_id)
    _tell(job, "Looking at the singer's pictures")

    async def see(ask: str) -> str:
        _check(job)
        return (await jobs.gemma_text(take_id, ask, max_length=24, temperature=0.1, image=path)).strip()

    found: dict[str, str] = {}
    hair = re.sub(r"[^\w ,'-]", "", ((await see(LOOK_HAIR)).splitlines() or [""])[0]).strip(" .").lower()
    if hair and len(hair.split()) <= 8:
        found["hair"] = hair if re.search(r"hair|bald|head|braid|locks|afro|ponytail", hair) else f"{hair} hair"
    if not re.search(r"\bWOMAN\b", (await see(LOOK_SEX)).upper()):
        said = (await see(LOOK_BEARD)).upper()
        found["beard"] = next((ours for theirs, ours in _BEARDS if theirs in said), "")
    said = (await see(LOOK_GLASSES)).upper()
    found["glasses"] = "sunglasses" if "SUNGLASSES" in said else "" if "NO " in said or "GLASSES" not in said else "glasses"
    await _free()
    found = singer_details.clean(found)
    log.info("The singer in %s of take %s: %s", spec or "the cover", take_id, found or "nothing could be said of them")
    return {"singer": spec, "details": found}


def _view(near: bool, way: str) -> str:
    return way if near and way != "back" else "far"


async def _own_angles(job: dict, take_id: str, settings: dict, photos: list[str]) -> dict[str, Any]:
    """Pictures of the singer picked by hand, for their shots to start from.  Those with them near and facing the camera
    are used as they are.  One full length or in profile is not, since the video model makes up the face it was not shown:
    the singer is drawn from all of them instead, near and facing the camera, where there are not three to start from: only
    turned a little if there is one straight on, since another of those came out the same picture again."""
    refs = [settings["ltx_singer"] or "cover", *photos]
    key = "own:" + hashlib.sha1(" ".join(refs).encode()).hexdigest()[:12]
    if settings["ltx_angles_for"] == key and settings["ltx_singer_views"] and settings["ltx_singer_angles"]:
        return {}
    job["span"] = job["spans"]["singer"]
    seen = await look_at_photos(job, take_id, settings, refs)
    views = {ref: _view(near, way) for ref, (near, way) in seen.items()}
    angles = list(photos)
    fronts = [r for r in refs if views.get(r) == "front"]
    if views and len(fronts) < 3 and artwork.flux2_ref_ready():
        best = sorted(refs, key=lambda r: (views.get(r) != "front", seen.get(r, (False, ""))[1] != "front", views.get(r) == "far"))
        srcs = [animation.singer_picture(take_id, settings) if r == refs[0] else animation.resolve_picture_spec(take_id, r) for r in best]
        if not any(way == "front" for _, way in seen.values()):
            _notice(job, "None of the singer's pictures shows their face from the front, so it had to be made up. Add one that does.")

        def keep(label: str, png: bytes) -> str:
            ref = "u:" + artwork.add_to_pool(png, name=f"Singer · {label}", take_id=take_id, kind="angle")
            angles.append(ref)
            views[ref] = "front"
            return ref[2:]

        await _free()
        try:
            await _draw_singer(job, take_id, settings, srcs, job["format"], keep, one=True, ways=(TURNED,) if fronts else (SINGER_ANGLES[0], TURNED))
        except Exception as exc:  # noqa: BLE001
            if _stopped(job, exc):
                raise
            log.warning("Video of take %s: the singer could not be drawn closer to (%s), so only their own pictures are used", take_id, exc)
    await _free()
    return {"ltx_singer_angles": angles, "ltx_singer_views": views, "ltx_angles_for": key if views else ""}


async def draw_angles(job: dict, take_id: str, singer: str = "", place: str = "", looks: str = "",
                      fmt: str = "square", again: bool = False) -> dict[str, Any]:
    """The singer's picture from three more camera positions, for the shots to cut between.  With FLUX.2 klein they are
    drawn from the picture itself; another drawer has only the words to go by.  `again`: new ones, not those drawn before."""
    settings = animation.clean_settings({**animation.load_settings(take_id), **({"ltx_singer": singer} if singer else {})})
    src = animation.singer_picture(take_id, settings)
    if not src.is_file():
        raise RuntimeError("pick or draw a singer portrait first")
    told = ""
    if not artwork.flux2_ref_ready():       # with the picture to go by, words about the place or the clothes would only contradict it
        told = (f" Subject details: {looks.strip()[:260]}." if looks.strip() else "") + \
            (f" Same surroundings: {place.strip()[:260]}." if place.strip() else "")
    placed = animation.angles_for(settings) if artwork.flux2_ref_ready() else ""
    photos = animation.own_photos(settings)
    # In another world they are drawn from every picture of them; where they are, the new angles join the ones picked
    into = bool(placed) and not animation.on_stage(settings)
    srcs = [src] + [p for p in animation.singer_photo_files(take_id, settings) if p != src] if into else [src]
    angles: list[str] = [] if into else list(photos)

    def keep(label: str, png: bytes) -> str:
        angles.append("u:" + artwork.add_to_pool(png, name=f"Singer · {label}", take_id=take_id, kind="angle"))
        return angles[-1][2:]

    try:
        painter = await _draw_singer(job, take_id, settings, srcs, fmt, keep, told, one=True, again=again)
    except Exception:
        # what was drawn is worth having where there was nothing before; a full set is not swapped for part of one
        if len(angles) > (0 if into else len(photos)) and not animation.load_settings(take_id).get("ltx_singer_angles"):
            _save_angles(take_id, singer, angles, placed)
        raise
    _save_angles(take_id, singer, angles, placed)
    log.info("Drew %d angles of the singer for take %s with %s, from %d of their pictures", len(angles) - (0 if into else len(photos)),
             take_id, painter, len(srcs))
    return {"angles": angles, "painter": painter, "singer": singer, "angles_for": placed}


def _save_angles(take_id: str, singer: str, angles: list[str], placed: str = "") -> None:
    now = animation.load_settings(take_id)
    if singer and now["ltx_singer"] not in ("", singer):
        log.warning("Take %s has another singer picture now, so the angles drawn stay in the uploads", take_id)
        return
    animation.save_settings(take_id, {**now, "ltx_singer": singer or now["ltx_singer"], "ltx_singer_angles": angles,
                                      "ltx_angles_for": placed})
    artwork.prune_pool_unused(take_id=take_id, kinds=("angle",), exclude={a[2:] for a in angles})


async def draw_scenes(job: dict, take_id: str, sections: list[dict[str, Any]], place: str = "", looks: str = "",
                      who: str = "place", fmt: str = "square") -> dict[str, Any]:
    """A picture for each of these sections' scenes, in the video's shared world.  Each is kept as it is drawn."""
    w, h = STILL_SIZES.get(fmt, (1024, 1024))
    world, looks = _plain_line(place, 360), _plain_line(looks, 220)
    todo = [s for s in sections[:20] if str(s.get("cue") or "").strip()]
    drawn: dict[str, str] = {}
    painter, seed = "", int(time.time() * 1000) % 2 ** 30
    settings = animation.load_settings(take_id)
    film = _film_look(settings, {"place": world, "looks": looks}) if (treatments.get(settings["ltx_treatment"]) or {}).get("styles") else ""
    job["so_far"] = {"section_pics": drawn}
    known = await _to_english(job, take_id, [world, looks, *(" ".join(str(s.get("text") or "").split())[:520] for s in todo)], {}, _duo(_take(take_id), settings))
    world, looks = known.get(world, world), known.get(looks, looks)
    log.info("Drawing %d scene pictures for take %s with %s", len(todo), take_id, still_painter())
    for n, item in enumerate(todo):
        _check(job)
        scene, total = n + 1, len(todo)
        _tell(job, f"Drawing scene {scene} of {total}", n / total)
        cue = str(item["cue"]).strip().lower()
        text = " ".join(str(item.get("text") or "").split())[:520]
        text = known.get(text, text)
        sung = " ".join(str(item.get("words") or "").split())[:180]
        what = text or (f'Atmospheric cinematic scene capturing the spirit of: "{sung}".' if sung else world) \
            or "A cinematic narrative film still."
        png, painter = await draw_still(f"kf-{job['id']}-{n}",
                                        animation.still_prompt(what, world, who, looks, mood="" if text else sung, film=film), [],
                                        width=w, height=h, seed=seed + n * 29)
        png = await asyncio.to_thread(_toned, png, settings)
        ref = "u:" + artwork.add_to_pool(png, name=f"Keyframe · {cue}", take_id=take_id, kind="keyframe")
        drawn[cue] = ref
        now = animation.load_settings(take_id)
        now["ltx_section_pics"] = {**now["ltx_section_pics"], cue: ref}
        if now["ltx_board"]:
            kept = now["ltx_board"].setdefault("sections", {})
            kept[cue] = {**(kept.get(cue) or {"text": "", "camera": "auto", "new": False}), "picture": ref}
        animation.save_settings(take_id, now)
    artwork.prune_pool_unused(take_id=take_id, kinds=("keyframe",), exclude={v[2:] for v in drawn.values()})
    log.info("Drew %d scene pictures for take %s with %s", len(drawn), take_id, painter)
    return {"section_pics": drawn, "painter": painter}


_DETAILS_ENGLISH: dict[str, str] = {}      # of what was typed about the singers in another language


async def _learn_details(job: dict, take_id: str, details: Any) -> None:
    _DETAILS_ENGLISH.update(await _to_english(job, take_id, [v for d in details for v in d.values()], _DETAILS_ENGLISH))


def _details_in_english(details: dict[Any, dict[str, str]]) -> dict[Any, dict[str, str]]:
    return {spec: {k: _DETAILS_ENGLISH.get(v, v).strip(" .") for k, v in d.items()} for spec, d in details.items()}


async def _ask(owner: str, prompt: str, **gemma: Any) -> tuple[str, str]:
    """The LLM's answer and who gave it: Gemma on the engine where it is installed, else the external one."""
    if artwork.gemma_ready():
        return await jobs.gemma_text(owner, prompt, **gemma), "Gemma"
    if not llm.is_external_enabled():
        raise RuntimeError("this needs Gemma (the Lyric drafts install option) or an external LLM, and neither is set up")
    try:
        return await llm.video_storyline(prompt), "external LLM"
    except Exception as exc:  # noqa: BLE001
        llm.record_alert_from_exception(exc)
        raise


# The start of a line of the story's text, which says what the rest of it is for
_LINE_IS_RE = re.compile(r"^\s*(?:(?:singer|people)\s*:|\d{1,2}:\d{2}(?:\.\d+)?\s*[-–:]?|[A-Za-z][A-Za-z0-9 \-]{0,45}:)\s*(?:new(?:\s+picture\s+\d+)?\s*[:\-–]?\s)?\s*", re.I)


def _pieces(settings: dict) -> list[str]:
    """What was typed into the Storyboard, as the story's text has it."""
    board = settings.get("ltx_board") or {}
    said = [board.get("place"), board.get("looks"), board.get("people"), *(board.get("things") or []),
            *(s.get("text") for s in (board.get("sections") or {}).values())]
    return [x for x in (str(x or "").strip().rstrip(" .,;") for x in said) if x]


def _typed(settings: dict) -> list[str]:
    """Every piece of a video's words that may be in another language."""
    pieces = [x for x in _pieces(settings) if language.foreign(x)]
    lines = []
    for line in (settings.get("ltx_prompt") or "").splitlines():
        for x in sorted(pieces, key=len, reverse=True):
            line = line.replace(x, " ")
        lines.append(_LINE_IS_RE.sub("", line).strip())
    return [*pieces, *lines, *(str(e.get("prompt") or "") for e in (settings.get("ltx_overrides") or {}).values())]


def _in_english(settings: dict, known: dict[str, str]) -> dict:
    """A video's settings with the words that were typed in another language in English."""
    if not known:
        return settings
    pieces = sorted((x for x in _pieces(settings) if x in known), key=len, reverse=True)

    def put(text: Any) -> str:
        said = str(text or "")
        bare = said.strip().rstrip(" .,;")
        return known.get(said) or (known[bare].rstrip(" .") if bare in known else said)

    def line(text: str) -> str:
        for x in pieces:
            text = text.replace(x, known[x].rstrip(" ."))
        head = _LINE_IS_RE.match(text)
        at = head.end() if head else 0
        return text[:at] + known.get(text[at:].strip(), text[at:])

    out = {**settings, "ltx_prompt": "\n".join(line(x) for x in (settings.get("ltx_prompt") or "").splitlines()),
           "ltx_overrides": {k: {**e, "prompt": put(e.get("prompt"))} for k, e in (settings.get("ltx_overrides") or {}).items()}}
    if board := settings.get("ltx_board"):
        out["ltx_board"] = {**board, **{k: put(board.get(k)) for k in ("place", "looks", "people")},
                            "things": [put(x) for x in board.get("things") or []],
                            "sections": {c: {**s, "text": put(s.get("text"))} for c, s in (board.get("sections") or {}).items()}}
    return out


async def _to_english(job: dict, take_id: str, texts: list[str], known: dict[str, str], duo: tuple[str, ...] = ()) -> dict[str, str]:
    """The English of those of these words that are in another language, by what was typed.  What cannot be had is left out,
    and used as it was typed."""
    todo = [x for x in dict.fromkeys(texts) if x and x not in known and language.foreign(x)]
    if not todo:
        return {}
    got: dict[str, str] = {}
    if artwork.gemma_ready() or llm.is_external_enabled():
        _tell(job, "Writing the scenes")
        for batch in (todo[n:n + 10] for n in range(0, len(todo), 10)):
            _check(job)
            try:
                reply, _ = await _ask(take_id, language.english_request(batch, bool(duo)), max_length=1600, temperature=0.2)
                got.update(language.parse(reply, batch))
            except Exception as exc:  # noqa: BLE001
                if _stopped(job, exc):
                    raise
                log.warning("Video of take %s: %d descriptions could not be put into English (%s)", take_id, len(batch), exc)
        await _free()
    log.info("Video of take %s: %d of %d descriptions put into English", take_id, len(got), len(todo))
    if len(got) < len(todo):
        log.warning("Video of take %s: %d descriptions are used in the language they were typed in", take_id, len(todo) - len(got))
        _notice(job, "Some descriptions could not be translated into English, so the singer or other people in them may look wrong.")
    return got


async def choose_cuts(job: dict, take_id: str, settings: dict[str, Any]) -> dict[str, Any]:
    """The LLM chooses, line by line, the singer, a scene, or to stay on the shot before."""
    take = _take(take_id)
    # the cuts are chosen phrase by phrase, so a treatment's quicker ones are left to the plan
    settings = animation.clean_settings({**settings, "ltx_director_cuts": {}, "ltx_treatment": ""})
    plan = plan_of(take_id, settings, song_of(take, settings))
    sung = {i for i, p in enumerate(plan) if p.get("sung")}
    if len(sung) < 2 or settings["ltx_cutaways"] not in ("some", "many"):
        return {"director_cuts": {}, "writer": "", "count": 0, "holds": 0}
    _tell(job, "Choosing the cuts", 0.1)
    ask = llm.director_cuts_request(
        take["title"] or "", take["style"] or "",
        [{"index": i, **{k: p.get(k) or "" for k in ("section_cue", "sung")}, "at": p["at"], "until": p["until"]}
         for i, p in enumerate(plan)],
        cutaways=settings["ltx_cutaways"], style_world=_plain_line((settings["ltx_board"] or {}).get("place") or "", 260))
    reply, writer = await _ask(take_id, ask, max_length=1024, temperature=0.85)
    chosen = llm.parse_director_cuts(reply, sung, {i: str(p.get("section_cue") or "") for i, p in enumerate(plan)},
                                     cutaways=settings["ltx_cutaways"])
    if not chosen:
        raise RuntimeError("the reply had no cuts in it; try again")
    cuts = {animation.edit_key(plan[int(i)]): {**v, **{k: plan[int(i)][k] for k in ("at", "until", "sung")}}
            for i, v in chosen.items()}
    holds = sum(1 for v in cuts.values() if v.get("hold"))
    log.info("Cuts for take %s chosen by %s: %d sung shots, %d carrying on", take_id, writer, len(cuts), holds)
    return {"director_cuts": cuts, "writer": writer, "count": len(cuts), "holds": holds}


def _take(take_id: str) -> dict[str, Any]:
    take = jobs.one("SELECT id, title, style, kind, lyrics, abc, audio_path, duration FROM takes WHERE id = ?", (take_id,))
    if not take:
        raise RuntimeError("the take is gone")
    return dict(take)


async def write_storyline(job: dict, take_id: str, text: str = "", board: dict[str, Any] | None = None,
                          settings: dict[str, Any] | None = None) -> dict[str, Any]:
    """The LLM writes the video's story: where it is set, the singer, and a line for each section of the song.  Gemma
    looks at the singer's picture for it, or at the cover for an instrumental."""
    take = _take(take_id)
    settings = animation.clean_settings({**animation.load_settings(take_id), **(settings or {})})
    audio = Path(take["audio_path"] or "")
    if settings["ltx_singer_2"] and _voices_unsaid(take, settings) and audio.is_file() and not _pitch_heard(take_id, audio) \
            and (job.get("quick") or artwork.gemma_ready()):
        # who sings each part is told in the story, so the voice is needed now and not only for the shots; the job has
        # the GPU here (main._llm_needed)
        if vocal := await lead_vocal(take, audio, job):
            await lyric_sync(take, vocal, job)
            job.pop("time_again", None)
        await _free()
    await hear_voices(take, settings)
    song = song_of(take, settings)
    if not song.cues:
        raise RuntimeError("this take has no sections or length to write a story over")
    base, _ = animation.parse_cues(text, song.sections)
    # from the Storyboard the place comes apart, with the other choices: the scene is the picture's own
    scene = (base if not board else "") or animation.ltx_prompt(take_id, {})
    shown, seen = None, ""
    singer = bool(song.lines) and settings["ltx_cutaways"] != "all"
    # a cover with nobody in it says where they are, not what they look like: said to show them, they were made up from it
    unseen = singer and not settings["ltx_singer"] and animation.cover_shows_nobody(take_id)
    voice = animation.voices_in(song.words, take["style"], settings)[0]
    if artwork.gemma_ready():
        shown = animation.singer_picture(take_id, settings) if singer else animation.cover_picture(take_id)
        seen = "the cover picture showing the surroundings and visual world" if not singer or unseen else \
            "the singer" if settings["ltx_singer"] else "the cover, showing the singer"
        shown = shown if shown.is_file() and not (unseen and settings["ltx_treatment"]) else None
    _tell(job, "Writing the story", 0.05)
    film = treatments.next_film(settings["ltx_treatment"], [settings["ltx_film"], *animation.films_used(take_id, settings["ltx_treatment"])])
    treatment = treatments.filmed(settings["ltx_treatment"], film)
    if film:
        log.info("Story for take %s: the %s look, filmed as %r", take_id, settings["ltx_treatment"], film)
    cues = [{**c, "part": treatments.part_of(c["cue"])} for c in song.cues]
    if treatment and treatment.get("follows"):
        await measure_song(take, settings)
        drives = song_of(take).drives
        cues = [{**c, "drive": dynamics.drive_of(drives, c["start"], c["end"])} for c in cues]
    own_place = (board or {}).get("place") or ""
    duo = _duo(take, settings)
    lead, second = duo or ("", "")
    named = {"lead": lead, "second": second}
    cues = [{**c, "by": " ".join(named[v] for v in animation.taking_turns(c["start"], c["end"], song.lines))
             or named.get(who := animation.voice_in(c["start"], c["end"], song.lines), who)} for c in cues] if duo else cues
    stars = bool(treatment) and _stars({**settings, "ltx_board": board or settings["ltx_board"]})
    look = settings["ltx_look"]
    drawing = bool(shown) and (not treatment or singer and bool(stars or treatment.get("styles"))) and await _is_drawing(job, take_id, shown)
    if not treatment and shown and not drawing and look == "cover" and singer and settings["ltx_singer"]:       # this look is the cover's own world
        cover = animation.cover_picture(take_id)
        drawing = cover.is_file() and await _is_drawing(job, take_id, cover)
    # Filmed, unless a picture is a drawing, the look is one or the person has asked for it
    filmed = not drawing and not (treatment or {}).get("styles") and bool(treatment or shown) and not treatments.drawn_world(own_place, text, (board or {}).get("looks") or "")
    # a look's own place is only where an earlier version of it always was: the song takes one of a few
    places = treatments.ways(settings["ltx_treatment"] or look, "places") if own_place in ("", ((animation.LOOKS.get(look) or {}).get("board") or {}).get("place")) else []
    said = treatments.drawn_as(own_place)
    styles = [said] if said and treatment and treatment.get("styles") else treatments.ways(settings["ltx_treatment"], "styles")
    ask = llm.treatment_story_request(
        treatment, treatments.plots(settings["ltx_treatment"]), take["title"] or "", song.words, cues,
        place="" if own_place == treatment["world"] else own_place,
        looks=(board or {}).get("looks") or "", picture=seen if song.lines and not unseen else "", stars=stars,
        places=places, styles=styles, voice=voice if unseen else "", duo=bool(duo), drawing=drawing) \
        if treatment else llm.storyline_request(
            scene, take["title"] or "", take["style"] or "", song.words, song.cues, text, seen,
            animation.clean_board({**board, "place": "" if places else own_place}) if board else None,
            places=places, threads=treatments.ways(look, "threads") if not text.strip() else [], shows_singer=not unseen,
            voice=voice, duo=bool(duo))
    reply, writer = await _ask(take_id, ask, max_length=2048, temperature=0.8, image=shown)
    told = llm.tidy_storyline(reply)
    staged = llm.ON_STAGE_RE.search(told)
    told = llm.ON_STAGE_RE.sub("", told)
    on_stage = settings["ltx_on_stage"] if own_place else (settings["ltx_singer"] or "cover") if staged and shown and staged.group(1).lower() == "yes" else ""
    if filmed:
        said_so, first = told, next((n for n, x in enumerate(told.splitlines()) if x.strip()), 0)
        told = "\n".join(x if re.match(r"\s*(?:singer|people)\s*:", x, re.I) else treatments.unstyled(x, whole=n == first) for n, x in enumerate(told.splitlines()))
        if told != said_so:
            log.warning("The story for take %s was given an art style, though the singer's picture is not a drawing: it is taken out of %r", take_id,
                        next((x for x, y in zip(said_so.splitlines(), told.splitlines()) if x != y), "")[:240])
    base, found = animation.parse_cues(told, song.sections)
    if not found:
        log.warning("The story for take %s by %s had no sections in it: %r", take_id, writer, told[:200])
        raise RuntimeError("the reply had no story for the sections in it; try again")
    named = {c["cue"] for c in song.cues}
    lines = {}
    for line in told.splitlines():
        m = animation.CUE_SECTION_RE.match(line)
        if m and m.group(1).strip().lower() in named:
            late = animation.CUE_NEW_AFTER_RE.match(m.group(4).strip())
            lines[m.group(1).strip().lower()] = (late.group(2) if late else m.group(4)).strip()
    log.info("Story for take %s written by %s (%d sections)", take_id, writer, len(found))
    singer = animation.singer_of(told)
    if singer and treatment and treatment.get("wear") and not (board or {}).get("looks"):      # the look dresses them
        told = told.replace(singer, treatments.undressed(singer) or "a singer", 1)
        singer = animation.singer_of(told)
    out = {"text": told, "cues": len(found), "writer": writer, "director_cuts": {}, "on_stage": on_stage, "film": film,
           "fill": {"place": base.splitlines()[0].strip() if base.strip() else "", "singer": singer,
                    "people": animation.main_people_of(told) if treatment else "",
                    "sections": lines}}
    if song.lines and settings["ltx_cutaways"] in ("some", "many") and not (treatment or {}).get("follows"):     # the LLM is loaded: have it choose the cuts too
        try:
            out["director_cuts"] = (await choose_cuts(job, take_id, settings))["director_cuts"]
        except Exception as exc:  # noqa: BLE001
            if _stopped(job, exc):
                raise
            log.warning("The cuts for take %s were not chosen by the LLM (%s): they follow the song", take_id, exc)
    return out

"""What is taking room on disk, and what can be given back.

The Storage window in Settings is built on this.  Two kinds of answer:

* **Areas**: where the space is, all of it, for reading only.
* **Reclaimable items**: files the app made along the way and can make again, each with what it is
  and what removing it costs, so the person decides.  Nothing here is removed until it is asked for by
  name, and a thing that is in use at that moment (a corpus being analysed, exported or trained) is
  listed but refused.

Only files this app made are ever removed, and only inside the folders it owns.
"""
from __future__ import annotations

import logging
import os
import re
import shutil
import subprocess
import threading
import time
from pathlib import Path
from typing import Callable

import httpx

from . import animation, artwork, config, loras
from .db import JAM_SPACE, TRASH_SPACE, execute, one, rows
from .library import inside, remove_tree, take_folder

log = logging.getLogger("yue2.storage")

# A file younger than this may still be being written or read, so it is left alone.
MIN_AGE = 600

# The working copies a corpus song gets while it is analysed (see jobs.py), and nothing else.
WORKING_COPY = re.compile(r"^(engine-copy.*|style-clip\.wav)$")
# Temporary files the app uploads to the engine's input folder (corpus analysis, stems, LTX, Gemma, angles, align).
UPLOAD = re.compile(
    r"^(?:identity|ltx|gemma|ang|kf|autokf|align|stems|persona|ref)-[0-9a-zA-Z_-]+\.[a-z0-9]{2,5}$"
)
# The folder a training run stages its set in, inside the engine's input folder.
STAGED = re.compile(r"^lora-([0-9a-f]{12})$")


def human(size: int) -> str:
    value = float(size)
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if value < 1024 or unit == "TB":
            return f"{value:.0f} {unit}" if unit in ("B", "KB") else f"{value:.1f} {unit}"
        value /= 1024
    return f"{size} B"


def tree(path: Path | None) -> tuple[int, int]:
    """(bytes, files) under a path, not following links; a path that is not there is nothing."""
    if path is None or not path.exists():
        return 0, 0
    if path.is_file():
        return path.stat().st_size, 1
    total = files = 0
    stack = [path]
    while stack:
        try:
            with os.scandir(stack.pop()) as entries:
                for entry in entries:
                    try:
                        if entry.is_dir(follow_symlinks=False):
                            stack.append(Path(entry.path))
                        elif entry.is_file(follow_symlinks=False):
                            total += entry.stat(follow_symlinks=False).st_size
                            files += 1
                    except OSError:
                        continue
        except OSError:
            continue
    return total, files


def _sum(paths: list[Path]) -> tuple[int, int]:
    size = 0
    for path in paths:
        try:
            size += path.stat().st_size
        except OSError:
            pass
    return size, len(paths)


class Busy:
    """What is running right now that a removal must not pull the files out from under."""

    def __init__(self, exporting: set[str] | None = None) -> None:
        self.exporting = set(exporting or ())
        self.training = {r["identity_id"] for r in rows(
            "SELECT identity_id FROM lora_runs WHERE state IN ('queued', 'running')")}
        self.analysing = bool(rows(
            """SELECT 1 FROM identity_songs WHERE score_state IN ('queued', 'running')
               OR style_state IN ('queued', 'running') OR vocals_state IN ('queued', 'running')
               OR lyrics_state IN ('queued', 'running') LIMIT 1"""))
        self.animating = any(j.get("state") in ("queued", "running") for j in animation.JOBS.values())

    def corpus(self, identity_id: str) -> str | None:
        if identity_id in self.training:
            return "it is training now"
        if identity_id in self.exporting:
            return "its training set is being written now"
        return None

    def anywhere(self) -> str | None:
        if self.training:
            return "a LoRA is training"
        if self.analysing:
            return "songs are being analysed"
        if self.animating:
            return "a video is being made"
        return None


def _corpus_dir(identity_id: str) -> Path:
    return config.DATA_DIR / "identities" / identity_id


def _working_copy_paths() -> list[Path]:
    found: list[Path] = []
    root = config.DATA_DIR / "identities"
    if not root.is_dir():
        return found
    for identity in root.iterdir():
        songs = identity / "songs"
        if not songs.is_dir():
            continue
        for song in songs.iterdir():
            if not song.is_dir():
                continue
            found.extend(p for p in song.iterdir() if p.is_file() and WORKING_COPY.match(p.name))
    return found


def _vocal_wavs() -> list[Path]:
    found: list[Path] = []
    root = config.DATA_DIR / "identities"
    if not root.is_dir():
        return found
    for identity in root.iterdir():
        songs = identity / "songs"
        if songs.is_dir():
            found.extend(p for p in (s / "vocals.wav" for s in songs.iterdir() if s.is_dir()) if p.is_file())
    return found


def _old_enough(path: Path) -> bool:
    try:
        return time.time() - path.stat().st_mtime > MIN_AGE
    except OSError:
        return False


def _engine_uploads() -> list[Path]:
    root = config.ENGINE_INPUT_DIR
    if not root or not root.is_dir():
        return []
    return [p for p in root.iterdir() if p.is_file() and UPLOAD.match(p.name) and _old_enough(p)]


def _tree_old_enough(path: Path) -> bool:
    if path.is_file():
        return _old_enough(path)
    if path.is_dir():
        has_files = False
        try:
            for entry in path.rglob("*"):
                if entry.is_file():
                    has_files = True
                    if not _old_enough(entry):
                        return False
        except OSError:
            return False
        return has_files or _old_enough(path)
    return False


def _engine_output_leftovers() -> list[Path]:
    """Stale files & folders Yeufonic wrote into ENGINE_OUTPUT_DIR/yeufonic (stems duplicates, LTX cond caches,
    finished render copies). Strictly scoped to the `yeufonic/` subfolder and older than MIN_AGE."""
    root = config.ENGINE_OUTPUT_DIR
    if not root or not root.is_dir():
        return []
    own = root / "yeufonic"
    if not own.is_dir():
        return []
    found: list[Path] = []
    for p in own.iterdir():
        if p.name in ("engine-fault.json", "engine-start.json"):
            continue
        if p.is_dir() and p.name == "cond":
            for cf in p.iterdir():
                if cf.is_file() and _old_enough(cf):
                    found.append(cf)
        elif p.is_dir() and p.name.startswith("stems-"):
            if _tree_old_enough(p):
                found.append(p)
        elif p.is_file() and _old_enough(p):
            found.append(p)
    return found


def _video_parts_paths() -> tuple[list[Path], list[Path]]:
    """Split LTX per-shot `parts/<name>/` directories into (finished_hq_parts, draft_or_incomplete_parts)."""
    finished: list[Path] = []
    draft_or_partial: list[Path] = []
    anim_root = artwork.art_dir() / "anim"
    if not anim_root.is_dir():
        return finished, draft_or_partial
    for take_dir in sorted(anim_root.iterdir()):
        if not take_dir.is_dir():
            continue
        parts_root = take_dir / "parts"
        tid = take_dir.name
        for pdir in sorted(parts_root.iterdir()) if parts_root.is_dir() else ():
            if not pdir.is_dir():
                continue
            rname = pdir.name
            final_mp4 = take_dir / f"{rname}.mp4"
            st = animation.parts_state(tid, rname)
            is_finished_hq = bool(
                final_mp4.is_file()
                and st
                and not st.get("can_upgrade")
                and not st.get("resumable")
                and st.get("quality") != "draft"
            )
            if is_finished_hq:
                finished.append(pdir)
            else:
                draft_or_partial.append(pdir)
        # the other videos of the take: their shots, and never the videos themselves
        for name, kept in animation.versions(tid).items():
            for v in kept:
                vdir = animation.versions_dir(tid, name) / v["id"]
                if not v["has_video"]:
                    draft_or_partial.append(vdir)
                elif (vdir / "parts").is_dir():
                    (draft_or_partial if v["quality"] in ("draft", "fast") else finished).append(vdir / "parts")
    return finished, draft_or_partial


def _staged_training_copies() -> list[Path]:
    """The engine's copies of training sets for runs that have ended."""
    root = config.ENGINE_INPUT_DIR
    if not root or not root.is_dir():
        return []
    ended = {r["id"] for r in rows("SELECT id FROM lora_runs WHERE state NOT IN ('queued', 'running')")}
    found = []
    for p in root.iterdir():
        match = STAGED.match(p.name)
        if p.is_dir() and match and match.group(1) in ended and _old_enough(p):
            found.append(p)
    return found


def _trash_paths(space_id: str = TRASH_SPACE) -> tuple[int, list[Path]]:
    """(take_count, paths) owned by takes sitting in Trash, or in Jam's scratch space (audio
    folders, stem folders, artwork)."""
    trashed = rows("SELECT id, title, audio_path FROM takes WHERE space_id = ?", (space_id,))
    if not trashed:
        return 0, []
    seen: set[Path] = set()
    paths: list[Path] = []
    for take in trashed:
        folder = Path(take["audio_path"]).parent if take.get("audio_path") else take_folder(take["id"], take["title"])
        if folder.exists() and inside(folder, config.TAKES_DIR) and folder not in seen:
            seen.add(folder)
            paths.append(folder)
        for art_path in (artwork.png_path(take["id"]), artwork.drawn_path(take["id"]),
                         artwork.history_dir(take["id"]), animation.folder(take["id"])):
            if art_path.exists() and inside(art_path, config.DATA_DIR) and art_path not in seen:
                seen.add(art_path)
                paths.append(art_path)
    ids = [t["id"] for t in trashed]
    for start in range(0, len(ids), 500):
        part = ids[start:start + 500]
        marks = ",".join("?" * len(part))
        for item in rows(f"SELECT folder FROM stem_sets WHERE take_id IN ({marks})", tuple(part)):
            if item["folder"]:
                p = Path(item["folder"])
                if p.exists() and inside(p, config.DATA_DIR) and p not in seen:
                    seen.add(p)
                    paths.append(p)
    return len(trashed), paths


def _voice_parts_paths() -> list[Path]:
    """Kept voice/ folders beside live non-trash, non-jam takes."""
    seen: set[Path] = set()
    out: list[Path] = []
    for take in rows("SELECT audio_path FROM takes WHERE audio_path IS NOT NULL AND space_id NOT IN (?, ?)",
                     (TRASH_SPACE, JAM_SPACE)):
        audio = Path(take["audio_path"])
        vp = audio.parent / "voice"
        try:
            resolved = vp.resolve()
        except OSError:
            resolved = vp
        if vp.is_dir() and inside(vp, config.TAKES_DIR) and resolved not in seen:
            seen.add(resolved)
            out.append(vp)
    return out


def items(busy: Busy, lora_base: Callable[[dict], str]) -> list[dict]:
    """Everything that could be given back, with what it is and what it costs.  Each carries its
    paths (under "_paths") for the removal; the page never sees those."""
    out: list[dict] = []

    trash_count, trash_paths = _trash_paths()
    if trash_count:
        trash_bytes = sum(tree(p)[0] for p in trash_paths)
        trash_files = sum(tree(p)[1] for p in trash_paths)
        out.append({
            "id": "trash", "title": "Takes in Trash",
            "bytes": trash_bytes, "files": trash_files, "_paths": trash_paths, "_trash": True, "blocked": None,
            "what": "Deleted takes and takes from deleted spaces, waiting in the Trash space with their audio, "
                    "stems and artwork.",
            "consequence": "Every take in Trash is permanently deleted, along with its audio, stems and artwork. "
                           "This cannot be undone.",
        })

    jam_count, jam_paths = _trash_paths(JAM_SPACE)
    if jam_count:
        cooking = one("SELECT 1 FROM takes WHERE space_id = ? AND status IN ('queued', 'running')", (JAM_SPACE,))
        out.append({
            "id": "jam", "title": "Jam passes",
            "bytes": sum(tree(p)[0] for p in jam_paths), "files": sum(tree(p)[1] for p in jam_paths),
            "_paths": jam_paths, "_space": JAM_SPACE, "blocked": "a Jam pass is being made" if cooking else None,
            "what": "The short passes rolled in Jam. They are kept out of your spaces and stay until deleted "
                    "from Roll History, even once the Jam is closed. Full Songs, and takes made from a pass in "
                    "the editor, are in your spaces and are not counted here.",
            "consequence": "Every Jam pass is permanently deleted, and Roll History forgets them. "
                           "This cannot be undone.",
        })

    paths = _working_copy_paths()
    size, count = _sum(paths)
    if count:
        out.append({
            "id": "working-copies", "title": "Working copies made while analysing songs",
            "bytes": size, "files": count, "_paths": paths, "blocked": busy.anywhere(),
            "what": "To analyse a song, Yeufonic makes copies for the engine to read: the song with its tags "
                    "stripped, a padded copy for the transcriber, and a short clip for describing its style. "
                    "Nothing reads them again once the analysis has finished.",
            "consequence": "Nothing you will notice. If a song is analysed again, they are made again.",
        })

    paths = _engine_uploads()
    size, count = _sum(paths)
    if count:
        out.append({
            "id": "engine-uploads", "title": "Copies already uploaded to the engine",
            "bytes": size, "files": count, "_paths": paths, "blocked": busy.anywhere(),
            "what": "The engine keeps whatever the app uploads to it in its own input folder: corpus songs, "
                    "stems, LTX audio/frame clips, Gemma images, and portrait references.",
            "consequence": "Nothing you will notice. The app uploads again whenever it needs to.",
        })

    paths = _engine_output_leftovers()
    if paths:
        out.append({
            "id": "engine-outputs", "title": "Engine output leftovers and LTX caches",
            "bytes": sum(tree(p)[0] for p in paths), "files": sum(tree(p)[1] for p in paths),
            "_paths": paths, "blocked": busy.anywhere(),
            "what": "Temporary copies left inside the engine's output/yeufonic folder: separated stem folders "
                    "already copied back to your library, orphaned LTX prompt caches, and old render copies.",
            "consequence": "Nothing you will notice. Your takes, stems, artwork and rendered videos in Yeufonic are untouched.",
        })

    unused_stills = artwork.list_unused_pool_paths(kinds=("keyframe", "angle"))
    if unused_stills:
        size, count = _sum(unused_stills)
        out.append({
            "id": "unused-video-stills", "title": "Unused generated video stills in Uploads",
            "bytes": size, "files": count, "_paths": unused_stills,
            "blocked": "a video is being made" if busy.animating else None,
            "what": "Auto-generated Storyboard keyframes and singer angles that are no longer referenced by any take.",
            "consequence": "Nothing you will notice. Your uploaded photos, drawn portraits, and stills used by any take are untouched.",
        })

    fin_parts, draft_parts = _video_parts_paths()
    if fin_parts:
        out.append({
            "id": "video-checkpoints", "title": "Video shot checkpoints (finished videos)",
            "bytes": sum(tree(p)[0] for p in fin_parts), "files": sum(tree(p)[1] for p in fin_parts),
            "_paths": fin_parts, "blocked": "a video is being made" if busy.animating else None,
            "what": "Per-shot clips, audio-muxed shot previews, end frames and private stills kept beside finished "
                    "high-quality videos so individual shots can be re-rolled.",
            "consequence": "Your finished full videos stay completely intact and keep playing in the Video tab and the Visualizer. "
                           "You can no longer re-roll single shots inside those finished videos without rendering fresh.",
        })
    if draft_parts:
        out.append({
            "id": "video-draft-parts", "title": "Draft upgrade latents and incomplete video parts",
            "bytes": sum(tree(p)[0] for p in draft_parts), "files": sum(tree(p)[1] for p in draft_parts),
            "_paths": draft_parts, "blocked": "a video is being made" if busy.animating else None,
            "what": "Saved Stage-1 Draft latents (used to upgrade a Draft video to High Quality) and partial clips "
                    "from paused or cancelled renders.",
            "consequence": "Draft videos can no longer be upgraded directly to High Quality (you will need to render "
                           "a new High Quality video), and incomplete renders will start over instead of resuming.",
        })

    paths = _staged_training_copies()
    size = sum(tree(p)[0] for p in paths)
    if paths:
        out.append({
            "id": "engine-training-copies", "title": "The engine's copies of training sets",
            "bytes": size, "files": sum(tree(p)[1] for p in paths), "_paths": paths, "blocked": busy.anywhere(),
            "what": "Each training run puts a copy of its training set in the engine's input folder for the "
                    "trainer to read. These belong to runs that have ended.",
            "consequence": "None for a finished run. A run that stopped short can still be finished from what "
                           "it saved, which does not need them.",
        })

    wavs = _vocal_wavs()
    size, count = _sum(wavs)
    if count:
        out.append({
            "id": "vocals-flac", "kind": "compress", "title": "Separated vocals saved as WAV",
            "bytes": size, "files": count, "_paths": wavs, "blocked": busy.anywhere(),
            "saves": size // 2,                      # FLAC of these is about half; counted as the saving
            "what": "Each corpus song's separated vocal was written as an uncompressed WAV. Songs analysed from now on "
                    "are written as FLAC, which holds exactly the same audio in about half the room. This converts the "
                    "WAVs you already have.",
            "consequence": "Nothing is lost: each file is converted, then checked to decode to the very same audio "
                           "before the WAV is removed (one that does not match is left as it was). It takes a few "
                           "minutes for every hundred songs, and runs in the background.",
        })

    for voice in rows("SELECT id, name, state FROM voices ORDER BY name"):
        base = config.DATA_DIR / "voices" / voice["id"]
        heard = [p for p in (base / "vocals", base / "excerpts") if p.exists()]
        size = sum(tree(p)[0] for p in heard)
        if size:
            out.append({
                "id": f"voice-heard:{voice['id']}", "title": f"What a voice learned from: {voice['name']}",
                "bytes": size, "files": sum(tree(p)[1] for p in heard), "_paths": heard,
                "blocked": "it is training now" if voice["state"] == "training" else None,
                "what": "Each song's separated vocal and the excerpts the voice trained on, kept to listen to on the "
                        "Voices page. The voice does not use them.",
                "consequence": "The voice keeps working. You can no longer listen to what it learned from until it "
                               "is trained again. Its own recordings are not touched.",
            })

    voice_parts = _voice_parts_paths()
    if voice_parts:
        out.append({
            "id": "voice-parts",
            "title": "Separated voice halves kept for the Vocal Rack",
            "bytes": sum(tree(p)[0] for p in voice_parts),
            "files": sum(tree(p)[1] for p in voice_parts),
            "_paths": voice_parts,
            "blocked": busy.anywhere(),
            "what": "Each recorded-voice take keeps its vocal and backing halves beside the take so the Mastering Rack can adjust vocal volume and effects live.",
            "consequence": "The finished takes keep playing as before. Any Vocal Rack tweaks on those takes will need stems separated again to be heard or exported.",
        })

    claimed: set[str] = set()
    for identity in rows("SELECT id, name, lora FROM identities ORDER BY name"):
        name = identity["name"] or "corpus"
        dataset = _corpus_dir(identity["id"]) / "dataset"
        size, count = tree(dataset)
        if count:
            out.append({
                "id": f"training-set:{identity['id']}", "title": f"Training set: {name}", "corpus": identity["id"],
                "bytes": size, "files": count, "_paths": [dataset], "blocked": busy.corpus(identity["id"]),
                "what": "This corpus's songs as the trainer reads them: each one written again as lossless FLAC "
                        "(larger than the original, whatever the original was), cut where the training limit "
                        "applies, with its lyrics and caption beside it.",
                "consequence": "The LoRA trained from it stays in the Style LoRA list and works for new takes as before. "
                               "Only training this corpus again needs the set: press Export first to write it again, "
                               "which takes a few minutes.",
            })
        root = loras.folder()
        marks = loras.checkpoints(lora_base(identity), root) if root else []
        claimed.update(m["name"] for m in marks)
        if marks:
            out.append({
                "id": f"checkpoints:{identity['id']}", "title": f"Training checkpoints (earlier stages in the LoRA list): {name}", "corpus": identity["id"],
                "bytes": sum(m["bytes"] for m in marks), "files": len(marks), "_names": [m["name"] for m in marks],
                "blocked": busy.corpus(identity["id"]),
                "what": "A training run saves a checkpoint every 50 steps, each as large as the LoRA itself. Each one is "
                        "an entry in the Style LoRA list, folded under the finished LoRA, and can be chosen for new "
                        "takes: an earlier stage often sounds different, and sometimes better.",
                "consequence": "These entries disappear from the Style LoRA list and can no longer be chosen for new "
                               "takes. The finished LoRA stays and keeps working.",
            })

    # Checkpoints whose corpus is gone (deleted, or a LoRA trained elsewhere under another name): nothing above
    # claims them, so they are listed by the LoRA they belong to.
    root = loras.folder()
    orphans: dict[str, list[Path]] = {}
    for path in sorted(root.glob("*_step*.safetensors")) if root else []:
        found = re.fullmatch(r"(.+?)(?:_\d{8}(?:_\d{4})?)?_step\d+", path.stem)
        if found and path.is_file() and path.name not in claimed:
            orphans.setdefault(found.group(1), []).append(path)
    for base, paths in sorted(orphans.items()):
        out.append({
            "id": f"orphan-checkpoints:{base}", "title": f"Training checkpoints with no corpus: {base}",
            "bytes": _sum(paths)[0], "files": len(paths), "_names": [p.name for p in paths], "blocked": None,
            "what": "Checkpoints a training run saved for this LoRA, whose corpus no longer exists. Each is an entry "
                    "in the Style LoRA list, folded under the LoRA.",
            "consequence": "These entries disappear from the Style LoRA list and can no longer be chosen for new "
                           "takes. The LoRA itself stays and keeps working.",
        })
    return out


def areas() -> list[dict]:
    """Where all the space is, for reading only."""
    data = config.DATA_DIR
    models = Path(config.MODELS_DIR)
    lora_dir = loras.folder()
    mark_bytes = mark_files = 0
    if lora_dir:
        marks = [p for p in lora_dir.glob("*_step*.safetensors") if p.is_file()]
        mark_bytes, mark_files = _sum(marks)
    lora_total, lora_files = tree(lora_dir)
    models_total, models_files = tree(models)
    out = [
        ("Takes", "The audio, score and notes of every take you have made. Delete takes from the main screen.",
         tree(config.TAKES_DIR)),
        ("Corpora", "Each corpus's copy of its songs, their separated vocals, scores, and the training set. "
                    "Delete a corpus, or songs in it, from the Corpora window.", tree(data / "identities")),
        ("Recordings", "Recordings you loaded to cover or transcribe. A voice that uses one points at it here "
                       "rather than keeping a copy.", tree(config.SOURCES_DIR)),
        ("Stems", "Stems you have separated and kept.", tree(config.STEMS_DIR)),
        ("Artwork & Videos", "Album covers, cover history, uploaded portraits, rendered music videos and their "
                             "per-shot checkpoints.", tree(artwork.art_dir())),
        ("Voices", "Each recorded voice's model, the recordings made or uploaded for it, and what it learned from "
                   "(listed above). Delete a voice, or its recordings, on the Voices page.", tree(data / "voices")),
        ("LoRAs", "Finished LoRAs, and the checkpoints training saved along the way (listed above). Remove "
                  "a LoRA from the Style LoRA list.", (lora_total, lora_files)),
        ("Models", "The models Yeufonic runs on, which it needs: the YuE2 model, Gemma, the transcriber, and the "
                   "rest. Not for removing here.", (max(0, models_total - lora_total), max(0, models_files - lora_files))),
    ]
    inbox, outbox = tree(config.ENGINE_INPUT_DIR), tree(config.ENGINE_OUTPUT_DIR)
    out.append(("The engine's working folders", "What the engine was sent and what it wrote on the way. Mostly "
                "copies the app has taken back.", (inbox[0] + outbox[0], inbox[1] + outbox[1])))
    counted = sum(tree(p)[0] for p in (config.TAKES_DIR, data / "identities", config.SOURCES_DIR, config.STEMS_DIR,
                                       artwork.art_dir(), data / "voices"))
    whole = tree(data)
    out.append(("Everything else here", "The database, logs and temporary files.",
                (max(0, whole[0] - counted), max(0, whole[1]))))
    result = [{"name": n, "note": note, "bytes": b, "files": f} for n, note, (b, f) in out]
    for entry in result:
        if entry["name"] == "LoRAs":
            entry["checkpoint_bytes"] = mark_bytes
            break
    return result


def videos() -> list[dict]:
    """Per take with music videos or their shots: where the video space is, and each of them (`films`)."""
    anim_root = artwork.art_dir() / "anim"
    if not anim_root.is_dir():
        return []
    titles = {str(r["id"]): str(r["title"] or "") for r in rows("SELECT id, title FROM takes")}
    out: list[dict] = []
    for take_dir in anim_root.iterdir():
        if not take_dir.is_dir():
            continue
        tid = take_dir.name
        films = animation.films(tid)
        if not films:
            continue
        out.append({
            "id": tid,
            "title": titles.get(tid) or tid,
            "renders": sum(f["bytes"] for f in films),
            "checkpoints": sum(f["shot_bytes"] for f in films),
            "videos": sum(1 for f in films if f["bytes"]),
            "busy": animation.busy(tid),
            "films": films,
        })
    out.sort(key=lambda v: v["renders"] + v["checkpoints"], reverse=True)
    return out


def remove_videos(wanted: list[dict], shots_only: bool = False) -> dict:
    """Remove these videos, or only the shots they were made from: each {take, name, id}, as `videos` lists them."""
    freed, removed, skipped = 0, 0, 0
    # the ones in use last: with one gone, another of its shape takes its place, and that may be one to go too
    for film in sorted(wanted, key=lambda f: not f["id"]):
        take, name, vid = film["take"], film["name"], film["id"]
        have = next((f for f in animation.films(take) if (f["name"], f["id"]) == (name, vid)), None) \
            if re.fullmatch(r"[0-9a-f]{12}", take) and not animation.busy(take) else None
        if not have or not animation.delete_film(take, name, vid, shots_only):
            skipped += 1
            continue
        removed += 1
        freed += have["shot_bytes"] + (0 if shots_only else have["bytes"])
    log.info("Storage: removed %s of %d music videos (%s)", "the shots" if shots_only else "all", removed, human(freed))
    return {"freed": freed, "removed": removed, "skipped": skipped}


def corpora(lora_base: Callable[[dict], str]) -> list[dict]:
    """Per corpus: where its space is, so the biggest can be seen at a glance."""
    out = []
    root = loras.folder()
    all_working = _working_copy_paths()
    for identity in rows("SELECT id, name, lora FROM identities ORDER BY name"):
        base = _corpus_dir(identity["id"])
        songs = tree(base / "songs")
        working = _sum([p for p in all_working if base in p.parents]) if songs[1] else (0, 0)
        marks = loras.checkpoints(lora_base(identity), root) if root else []
        out.append({"id": identity["id"], "name": identity["name"] or "corpus",
                    "songs": songs[0] - working[0], "working_copies": working[0],
                    "training_set": tree(base / "dataset")[0],
                    "checkpoints": sum(m["bytes"] for m in marks)})
    out.sort(key=lambda c: c["songs"] + c["working_copies"] + c["training_set"] + c["checkpoints"], reverse=True)
    return out


def scan(busy: Busy, lora_base: Callable[[dict], str]) -> dict:
    found = items(busy, lora_base)
    try:
        disk = shutil.disk_usage(config.DATA_DIR)
        free = {"free": disk.free, "total": disk.total}
    except OSError:
        free = {"free": None, "total": None}
    return {
        "measured_at": time.time(),
        "disk": free,
        "areas": areas(),
        "corpora": corpora(lora_base),
        "videos": videos(),
        "items": [{k: v for k, v in item.items() if not k.startswith("_")} for item in found],
        "reclaimable": sum(i.get("saves", i["bytes"]) for i in found if not i["blocked"]),
    }


def _engine_cleanup(scope: str, rel_paths: list[str]) -> bool:
    """Ask the engine container to remove paths inside its own output/yeufonic or input folder when the
    app container lacks filesystem write permission (e.g. legacy root-owned subfolders)."""
    if not rel_paths or not config.ENGINE_URL:
        return False
    try:
        resp = httpx.post(
            f"{config.ENGINE_URL.rstrip('/')}/yeufonic/cleanup",
            json={"scope": scope, "paths": rel_paths},
            timeout=60.0,
        )
        return resp.status_code == 200
    except Exception as exc:  # noqa: BLE001
        log.warning("could not ask the engine to tidy %s (%d path(s)): %s", scope, len(rel_paths), exc)
        return False


def _remove_local(path: Path) -> None:
    """Best-effort local removal without raising OSError."""
    try:
        if path.is_dir() and not path.is_symlink():
            shutil.rmtree(path, ignore_errors=True)
        else:
            path.unlink(missing_ok=True)
    except OSError:
        pass


def _remove_item(item: dict) -> tuple[int, list[Path]]:
    """Remove one item's files; return (bytes_actually_freed, paths_that_could_not_be_removed)."""
    freed = 0
    failed: list[Path] = []
    if "_names" in item:
        root = loras.folder()
        if not root:
            return 0, []
        for name in item["_names"]:
            try:
                size = (root / name).stat().st_size
                loras.remove(name, root)
                freed += size
            except (OSError, ValueError) as exc:
                log.warning("could not remove checkpoint %s: %s", name, exc)
                failed.append(root / name)
        return freed, failed

    eng_out = (config.ENGINE_OUTPUT_DIR / "yeufonic") if config.ENGINE_OUTPUT_DIR else None
    eng_in = config.ENGINE_INPUT_DIR
    allowed = [config.DATA_DIR]
    if eng_in:
        allowed.append(eng_in)
    if eng_out:
        allowed.append(eng_out)

    retry_engine: dict[str, list[tuple[Path, str, int]]] = {"output": [], "input": []}
    for path in item["_paths"]:
        if not any(inside(path, root) for root in allowed):
            log.warning("refusing to remove %s: not in a folder this app owns", path)
            continue
        before = tree(path)[0]
        _remove_local(path)
        after = tree(path)[0] if path.exists() else 0
        freed += max(0, before - after)
        if not path.exists():
            continue
        if eng_out and inside(path, eng_out):
            rel = path.resolve().relative_to(eng_out.resolve()).as_posix()
            retry_engine["output"].append((path, rel, after))
        elif eng_in and inside(path, eng_in):
            rel = path.resolve().relative_to(eng_in.resolve()).as_posix()
            retry_engine["input"].append((path, rel, after))
        else:
            log.warning("could not remove %s: permission denied or file in use", path)
            failed.append(path)

    for scope, pending in retry_engine.items():
        if not pending:
            continue
        _engine_cleanup(scope, [rel for _, rel, _ in pending])
        for path, _, before_retry in pending:
            after_retry = tree(path)[0] if path.exists() else 0
            freed += max(0, before_retry - after_retry)
            if path.exists():
                failed.append(path)

    if failed:
        log.warning("Storage: %d path(s) in %s could not be removed (first: %s)",
                    len(failed), item.get("id"), failed[0])
    return freed, failed


def reclaim(ids: list[str], busy: Busy, lora_base: Callable[[dict], str]) -> dict:
    """Remove the named items.  One that is unknown, in use or already gone is reported, not an error."""
    by_id = {item["id"]: item for item in items(busy, lora_base)}
    freed, removed, skipped = 0, [], []
    for item_id in dict.fromkeys(ids):
        item = by_id.get(item_id)
        if not item:
            skipped.append({"id": item_id, "reason": "nothing there to remove"})
            continue
        if item.get("kind") == "compress":
            skipped.append({"id": item_id, "reason": "converting the vocals has its own button"})
            continue
        if item["blocked"]:
            skipped.append({"id": item_id, "reason": f"{item['blocked']}, so it was left alone"})
            continue
        if item.get("_trash") or item.get("_space"):
            space_id = item.get("_space") or TRASH_SPACE
            trashed_ids = [r["id"] for r in rows("SELECT id FROM takes WHERE space_id = ?", (space_id,))]
            for start in range(0, len(trashed_ids), 500):
                part = trashed_ids[start:start + 500]
                marks = ",".join("?" * len(part))
                execute(f"DELETE FROM stem_sets WHERE take_id IN ({marks})", tuple(part))
                execute(f"DELETE FROM playlist_items WHERE take_id IN ({marks})", tuple(part))
            execute("DELETE FROM takes WHERE space_id = ?", (space_id,))
            got, failed = _remove_item(item)
            for tid in trashed_ids:
                artwork.forget(tid)
        else:
            got, failed = _remove_item(item)
        freed += got
        if got > 0 or not failed:
            removed.append({"id": item_id, "bytes": got})
        if failed:
            if item_id in ("engine-outputs", "engine-uploads", "engine-training-copies"):
                reason = (f"{item['title']}: {len(failed)} item(s) are owned by the engine container and could not "
                          f"be removed (rebuild and restart the engine to update folder permissions)")
            else:
                reason = f"{item['title']}: {len(failed)} item(s) could not be removed due to permissions"
            skipped.append({"id": item_id, "reason": reason})
        if item_id.startswith("training-set:") and not failed:
            # The corpus no longer has a set written: the window says so, and Export is offered.
            execute("UPDATE identities SET exported_at = NULL, export_dir = NULL WHERE id = ?", (item["corpus"],))
        log.info("Storage: removed %s (%s)", item["title"], human(got))
    return {"freed": freed, "removed": removed, "skipped": skipped}


# ------------------------------------------------------------------- automatic tidying
# Called by the jobs, which decide from Settings whether to.

def drop_working_copies(song_folder: Path | None, song_id: str) -> int:
    """Remove a corpus song's working copies and what was uploaded for it, once its job has ended."""
    freed = 0
    paths: list[Path] = []
    if song_folder and song_folder.is_dir():
        paths += [p for p in song_folder.iterdir() if p.is_file() and WORKING_COPY.match(p.name)]
    if config.ENGINE_INPUT_DIR and config.ENGINE_INPUT_DIR.is_dir():
        paths += [p for p in config.ENGINE_INPUT_DIR.glob(f"identity-{song_id}-*") if p.is_file()]
    for path in paths:
        try:
            size = path.stat().st_size
            path.unlink()
            freed += size
        except OSError:
            pass
    return freed


def drop_training_set(identity_id: str, run_id: str) -> int:
    """Remove a corpus's training set, and the engine's copy of it for this run, once training has ended."""
    freed = 0
    dataset = _corpus_dir(identity_id) / "dataset"
    freed += tree(dataset)[0]
    remove_tree(dataset)
    execute("UPDATE identities SET exported_at = NULL, export_dir = NULL WHERE id = ?", (identity_id,))
    if config.ENGINE_INPUT_DIR:
        staged = config.ENGINE_INPUT_DIR / f"lora-{run_id}"
        if staged.is_dir() and inside(staged, config.ENGINE_INPUT_DIR):
            freed += tree(staged)[0]
            remove_tree(staged)
    return freed


# ------------------------------------------------------------ vocals: WAV to FLAC
# Run in a thread, one at a time, with its progress here for the page to ask about.

COMPRESS: dict = {"state": "idle", "done": 0, "total": 0, "saved": 0, "kept": 0, "current": None, "error": None}
_compress_lock = threading.Lock()
_compress_stop = threading.Event()


def compress_state() -> dict:
    return dict(COMPRESS)


def stop_compress() -> None:
    _compress_stop.set()


def begin_compress() -> bool:
    """Mark a conversion as started; False if one is running already."""
    with _compress_lock:
        if COMPRESS["state"] == "running":
            return False
        _compress_stop.clear()
        COMPRESS.update(state="running", done=0, total=len(_vocal_wavs()), saved=0, kept=0, current=None, error=None)
        return True


def _decoded_md5(path: Path) -> str | None:
    """A fingerprint of the audio a file decodes to, so a WAV and its FLAC can be compared exactly."""
    result = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-vn", "-c:a", "pcm_s16le", "-f", "md5", "-"],
                            capture_output=True, text=True, timeout=600)
    match = re.search(r"MD5=([0-9a-f]{32})", result.stdout)
    return match.group(1) if result.returncode == 0 and match else None


def _convert_vocal(wav: Path) -> int | None:
    """WAV to FLAC beside it.  The WAV goes only once the FLAC decodes to exactly the same audio.
    Returns the bytes saved, or None if the WAV was kept."""
    flac = wav.with_name("vocals.flac")
    part = wav.with_name("vocals.flac.part")
    try:
        if not flac.is_file():
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(wav), "-vn", "-map_metadata", "-1",
                            "-c:a", "flac", "-compression_level", "8", "-f", "flac", str(part)],
                           check=True, capture_output=True, timeout=600)
            target = part
        else:
            target = flac                       # one is already there: only check it, then drop the WAV
        mine, theirs = _decoded_md5(wav), _decoded_md5(target)
        if not mine or mine != theirs:
            log.warning("Storage: %s does not decode to the same audio as its WAV, so the WAV was kept", target.name)
            part.unlink(missing_ok=True)
            return None
        if target is part:
            os.replace(part, flac)
        saved = wav.stat().st_size - flac.stat().st_size
        wav.unlink()
        return saved
    except (OSError, subprocess.SubprocessError) as exc:
        log.warning("Storage: could not convert %s: %s", wav, exc)
        part.unlink(missing_ok=True)
        return None


def compress_vocals() -> None:
    """Convert every corpus vocal that is still a WAV.  Stoppable between files; a failure keeps the WAV."""
    try:
        for wav in _vocal_wavs():
            if _compress_stop.is_set():
                break
            COMPRESS["current"] = wav.parent.name
            saved = _convert_vocal(wav)
            if saved is None:
                COMPRESS["kept"] += 1
            else:
                COMPRESS["saved"] += saved
            COMPRESS["done"] += 1
        COMPRESS["state"] = "stopped" if _compress_stop.is_set() else "done"
    except Exception as exc:  # noqa: BLE001
        log.exception("Storage: converting the vocals failed")
        COMPRESS.update(state="failed", error=str(exc)[:200])
    finally:
        COMPRESS["current"] = None
        log.info("Storage: vocals converted: %d of %d, %s saved, %d kept as WAV (%s)", COMPRESS["done"],
                 COMPRESS["total"], human(COMPRESS["saved"]), COMPRESS["kept"], COMPRESS["state"])

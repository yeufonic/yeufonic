"""Changing a file while something is reading it, which Windows does not allow and the others do.

On Windows a file that is open cannot be replaced, moved or deleted, nor can a folder holding it be renamed.  The page
reads the very files a job is writing: it asks how a video is getting on while its plan is saved, and shows a shot
while that shot is made again.  So files served to the page are opened in the way that lets them be moved and deleted
meanwhile (install), one being read is stepped round rather than written over (replace_file), and for a program that
opens them the usual way there is a short wait.
"""
from __future__ import annotations

import logging
import os
import shutil
import sys
import time
import uuid
from pathlib import Path

log = logging.getLogger("yue2")

WAITS = (0.02, 0.05, 0.1, 0.2, 0.3)      # the last one again, until the tries are used up


def _wait(attempt: int) -> None:
    time.sleep(WAITS[min(attempt, len(WAITS) - 1)])


def _step_round(src: Path, dest: Path) -> bool:
    """Put `src` in the place of a file that is being read, by moving that one aside first.  Its reader goes on
    reading it; it is gone once they stop."""
    aside = dest.with_name(f".{dest.name}.{uuid.uuid4().hex[:8]}.old")
    try:
        os.replace(dest, aside)
    except OSError:
        return False
    try:
        os.replace(src, dest)
    except OSError:
        os.replace(aside, dest)
        return False
    try:
        os.unlink(aside)
    except OSError as exc:
        log.warning("Could not remove %s: %s", aside, exc)
    return True


def replace_file(src: Path | str, dest: Path | str, tries: int = 12) -> None:
    """os.replace, for a file that something may be reading."""
    src, dest = Path(src), Path(dest)
    for attempt in range(tries):
        try:
            os.replace(src, dest)
        except PermissionError:
            if not _step_round(src, dest):
                if attempt == tries - 1:
                    raise
                _wait(attempt)
                continue
        if attempt:
            log.warning("%s was in use, so replacing it took %d tries", dest.name, attempt + 1)
        return


def move_folder(src: Path, dest: Path, tries: int = 6) -> None:
    """Rename a folder; one with a file in use is emptied into the new one instead."""
    for attempt in range(tries):
        try:
            os.replace(src, dest)
            return
        except PermissionError:
            _wait(attempt)
    log.warning("A file in %s is in use, so its files are moved one by one", src)
    for path in sorted(src.rglob("*")):
        to = dest / path.relative_to(src)
        if path.is_dir():
            to.mkdir(parents=True, exist_ok=True)
        else:
            to.parent.mkdir(parents=True, exist_ok=True)
            replace_file(path, to)
    shutil.rmtree(src, ignore_errors=True)


def _open_shared(path: str, flags: int) -> int:
    """An opener for open(): for reading, letting others write, move and delete the file meanwhile."""
    import ctypes
    import msvcrt
    from ctypes import wintypes

    create = ctypes.WinDLL("kernel32", use_last_error=True).CreateFileW
    create.restype = wintypes.HANDLE
    create.argtypes = [wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD, wintypes.LPVOID, wintypes.DWORD,
                       wintypes.DWORD, wintypes.HANDLE]
    # GENERIC_READ; FILE_SHARE_READ | WRITE | DELETE; OPEN_EXISTING; FILE_ATTRIBUTE_NORMAL
    handle = create(os.fspath(path), 0x80000000, 7, None, 3, 0x80, None)
    if handle == wintypes.HANDLE(-1).value:
        raise ctypes.WinError(ctypes.get_last_error())
    return msvcrt.open_osfhandle(handle, flags)


class _Anyio:
    """anyio, as the file responses use it, with files opened by _open_shared."""

    def __init__(self, real):
        self._real = real

    def __getattr__(self, name):
        return getattr(self._real, name)

    async def open_file(self, file, mode="r", *args, **kwargs):
        if mode == "rb" and not args and not kwargs:
            kwargs["opener"] = _open_shared
        return await self._real.open_file(file, mode, *args, **kwargs)


def install() -> None:
    if sys.platform != "win32":
        return
    from starlette import responses

    if not isinstance(responses.anyio, _Anyio):
        responses.anyio = _Anyio(responses.anyio)

"""Windows refuses to replace, move or delete a file that is open; the page reads what a job is writing."""
import os
import threading
import types

import anyio
import pytest

from app import winfiles


@pytest.fixture
def busy(monkeypatch):
    """os.replace as Windows has it: files in `held` cannot be written over, and those in `stuck` cannot move either."""
    real, held, stuck = os.replace, set(), set()

    def replace(a, b):
        a, b = str(a), str(b)
        if b in held or b in stuck or a in stuck or any(h.startswith(a + os.sep) for h in held | stuck):
            raise PermissionError(13, "Access is denied")
        real(a, b)
        held.discard(a)
    monkeypatch.setattr(winfiles.os, "replace", replace)
    monkeypatch.setattr(winfiles.time, "sleep", lambda s: None)
    return types.SimpleNamespace(held=held, stuck=stuck)


def test_a_file_being_shown_is_stepped_round(tmp_path, busy):
    old, new = tmp_path / "shot.mp4", tmp_path / "shot.part.mp4"
    old.write_bytes(b"old")
    new.write_bytes(b"new")
    busy.held.add(str(old))
    winfiles.replace_file(new, old)
    assert old.read_bytes() == b"new" and not list(tmp_path.glob("*shot*.old")) and not new.exists()


def test_a_file_that_cannot_move_is_waited_for_and_kept(tmp_path, busy, monkeypatch):
    old, new, waits = tmp_path / "plan.json", tmp_path / "plan.tmp", []
    old.write_bytes(b"old")
    new.write_bytes(b"new")
    busy.stuck.add(str(old))
    with pytest.raises(PermissionError):
        winfiles.replace_file(new, old, tries=3)
    assert old.read_bytes() == b"old" and new.read_bytes() == b"new"

    monkeypatch.setattr(winfiles.time, "sleep", lambda s: (waits.append(s), busy.stuck.clear()))
    winfiles.replace_file(new, old)
    assert old.read_bytes() == b"new" and len(waits) == 1


def test_a_folder_with_a_file_in_use_still_moves(tmp_path, busy):
    src, dest = tmp_path / "parts", tmp_path / "kept" / "parts"
    (src / "sub").mkdir(parents=True)
    dest.parent.mkdir()
    (src / "a.mp4").write_bytes(b"a")
    (src / "sub" / "b.jpg").write_bytes(b"b")
    busy.held.add(str(src / "a.mp4"))
    winfiles.move_folder(src, dest)
    assert (dest / "a.mp4").read_bytes() == b"a" and (dest / "sub" / "b.jpg").read_bytes() == b"b" and not src.exists()


def test_served_files_are_opened_to_be_changed_meanwhile(tmp_path, monkeypatch):
    from starlette import responses

    opened = []
    monkeypatch.setattr(winfiles.sys, "platform", "win32")
    monkeypatch.setattr(winfiles, "_open_shared", lambda path, flags: (opened.append(str(path)), os.open(path, flags))[1])
    monkeypatch.setattr(responses, "anyio", responses.anyio)
    winfiles.install()
    winfiles.install()      # once is enough
    (tmp_path / "v.mp4").write_bytes(b"0123456789")
    sent = []

    async def go(headers):
        async def send(message):
            sent.append(message)

        async def receive():
            await anyio.sleep_forever()
        scope = {"type": "http", "method": "GET", "headers": headers}
        await responses.FileResponse(tmp_path / "v.mp4")(scope, receive, send)
    anyio.run(go, [])
    anyio.run(go, [(b"range", b"bytes=2-4")])
    assert [m["body"] for m in sent if m.get("body")] == [b"0123456789", b"234"]
    assert opened == [str(tmp_path / "v.mp4")] * 2


def test_a_plan_can_be_read_while_it_is_saved(tmp_path, monkeypatch):
    from app import animation

    monkeypatch.setattr(animation, "folder", lambda take_id: tmp_path / take_id)
    animation.save_parts_plan("t", "landscape-full", {"parts": []})
    stop, missed = threading.Event(), []

    def ask():
        while not stop.is_set():
            if animation.load_parts_plan("t", "landscape-full") is None:
                missed.append(1)
    asking = [threading.Thread(target=ask) for _ in range(3)]
    for t in asking:
        t.start()
    for n in range(100):
        animation.save_parts_plan("t", "landscape-full", {"parts": [{"n": n}] * 20})
    stop.set()
    for t in asking:
        t.join()
    assert not missed and animation.load_parts_plan("t", "landscape-full")["parts"][0] == {"n": 99}

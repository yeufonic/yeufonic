"""Harmony stems (#90): a harmony take's voices, each a stem of its own, beside the separator's stems of the take
before its harmony, so that together they make the take."""
import asyncio
import shutil
from pathlib import Path

import numpy as np

import app.jobs as jobs
from app import vocalharmony as vh
from app.db import one
from tests.test_vocal_harmony import heard_take, pause_stems_worker  # noqa: F401  (the fixture)


def fake_separator(calls):
    async def separate(src, dest_dir, model, wanted, fmt, on_progress=None, work_root=None):
        calls.append((Path(src).name, model, list(wanted)))
        dest_dir.mkdir(parents=True, exist_ok=True)
        out = {}
        for name in wanted:            # a take that is all voice: every stem asked for is the whole of it
            target = dest_dir / f"{name}.{fmt}"
            shutil.copy(src, target)
            out[name] = str(target)
        return {"stems": out, "model": model, "format": fmt, "seconds": 0}
    return separate


def harmony_take(client, sections) -> dict:
    take = heard_take()
    made = client.post(f"/api/takes/{take['id']}/vocal-harmony", json={"sections": sections}).json()
    jobs.STEM_QUEUE.get_nowait()
    asyncio.run(jobs.run_harmony_job(made["id"]))
    done = one("SELECT * FROM takes WHERE id = ?", (made["id"],))
    assert done["status"] == "done", done["error"]
    return take, done


def stems_of(client, take_id, stems, fmt="wav") -> tuple[dict, dict]:
    asked = client.post(f"/api/takes/{take_id}/stems", json={"stems": stems, "format": fmt}).json()
    jobs.STEM_QUEUE.get_nowait()
    asyncio.run(jobs.run_stems_job(asked["id"]))
    made = one("SELECT * FROM stem_sets WHERE id = ?", (asked["id"],))
    assert made["status"] == "done", made["error"]
    return asked, made


def test_a_harmony_takes_stems_hold_each_voice_and_make_the_take(client, monkeypatch):
    calls = []
    monkeypatch.setattr(jobs, "separate_stems", fake_separator(calls))
    source, take = harmony_take(client, {"0": ["third_above"], "1": ["double"]})
    listed = client.get(f"/api/takes/{take['id']}").json()
    assert listed["harmony_stems"] is True
    assert client.get(f"/api/takes/{source['id']}").json()["harmony_stems"] is False

    asked, made = stems_of(client, take["id"], ["vocals", "harmonies"])
    assert asked["stems"] == ["vocals", "harmonies"]
    # The lead is separated from the take before its harmony, not from the take as it plays.
    assert calls[-1] == ("before.wav", made["model"], ["vocals"])
    folder = Path(made["folder"])
    assert {p.name for p in folder.iterdir()} == {"vocals.wav", "harmony-third-above.wav", "harmony-double.wav"}
    files = client.get(f"/api/stem-sets?take_id={take['id']}").json()[0]["files"]
    assert {f["name"] for f in files} == {"vocals", "harmony-third-above", "harmony-double"}

    rate = jobs.STEM_RATE
    whole = vh.read_audio(Path(take["audio_path"]), rate)
    parts = [vh.read_audio(folder / name, rate) for name in ("vocals.wav", "harmony-third-above.wav", "harmony-double.wav")]
    n = min(len(whole), *(len(p) for p in parts))
    together = sum(p[:n] for p in parts)
    rms = lambda x: float(np.sqrt(np.mean(np.square(x, dtype=np.float64))))     # noqa: E731
    assert rms(together - whole[:n]) < 0.05 * rms(whole[:n])
    # Each voice sings only in its own section: the third above in the first, the double in the second.
    third = vh.read_audio(folder / "harmony-third-above.wav", rate)
    half = len(third) // 2
    assert rms(third[:half]) > 10 * rms(third[half + rate:])


def test_harmonies_alone_and_a_take_without_any(client, monkeypatch):
    calls = []
    monkeypatch.setattr(jobs, "separate_stems", fake_separator(calls))
    source, take = harmony_take(client, {"1": ["fifth_above"]})
    asked, made = stems_of(client, take["id"], ["harmonies"])
    assert asked["stems"] == ["harmonies"] and not [c for c in calls if c[0] == "before.wav"]
    assert {p.name for p in Path(made["folder"]).iterdir()} == {"harmony-fifth-above.wav"}
    # A take with no harmony: the choice is not taken up, and it gets the separator's stems as ever.
    asked, _ = stems_of(client, source["id"], ["vocals", "harmonies"])
    assert asked["stems"] == ["vocals"]


def test_a_room_on_the_harmonies_is_a_stem_of_its_own(client, monkeypatch):
    monkeypatch.setattr(vh, "ROOM_WET", 0.1)
    calls = []
    monkeypatch.setattr(jobs, "separate_stems", fake_separator(calls))
    _, take = harmony_take(client, {"0": ["third_above"]})
    _, made = stems_of(client, take["id"], ["vocals", "harmonies"])
    folder = Path(made["folder"])
    assert {p.name for p in folder.iterdir()} == {"vocals.wav", "harmony-third-above.wav", "harmony-room.wav"}
    rate = jobs.STEM_RATE
    whole = vh.read_audio(Path(take["audio_path"]), rate)
    parts = [vh.read_audio(p, rate) for p in sorted(folder.iterdir())]
    n = min(len(whole), *(len(p) for p in parts))
    rms = lambda x: float(np.sqrt(np.mean(np.square(x, dtype=np.float64))))     # noqa: E731
    assert rms(sum(p[:n] for p in parts) - whole[:n]) < 0.05 * rms(whole[:n])

"""The end fade chosen in the player: kept per take, never written to its audio, written into a saved file."""
import array
import subprocess
from pathlib import Path

from app import config, library
from conftest import make_take


def _loud(path: Path, seconds: float = 6.0) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"sine=f=330:d={seconds}:sample_rate=44100",
                    "-ac", "2", "-c:a", "flac", str(path)], check=True)
    return path


def _tail_level(path: Path, seconds: float = 0.1) -> float:
    raw = subprocess.run(["ffmpeg", "-v", "error", "-sseof", f"-{seconds}", "-i", str(path), "-f", "s16le", "-ac", "1", "-"],
                         check=True, capture_output=True).stdout
    samples = array.array("h", raw)
    return max((abs(s) for s in samples), default=0)


def test_a_saved_file_fades_and_the_take_does_not(tmp_path):
    src = _loud(tmp_path / "take.flac")
    for fmt, codec in (("flac", None), ("wav", ["-c:a", "pcm_s16le"]), ("mp3", ["-c:a", "libmp3lame", "-b:a", "320k"])):
        out = tmp_path / f"faded.{fmt}"
        library.tagged_copy(src, out, fmt, codec, "Test", None, end_fade=3.0)
        assert _tail_level(out) < 400, fmt                        # the last tenth of a second is near silence (an unfaded tone, mixed to mono, peaks near 2900)
    plain = tmp_path / "plain.flac"
    library.tagged_copy(src, plain, "flac", None, "Test", None)
    assert _tail_level(plain) > 2000 and _tail_level(src) > 2000      # no fade asked for, and the take untouched


def test_the_fade_is_kept_per_take(client):
    take = make_take()
    assert client.put(f"/api/takes/{take['id']}/end-fade", json={"seconds": 4.5}).json()["end_fade"] == 4.5
    assert client.get(f"/api/takes/{take['id']}").json()["end_fade"] == 4.5
    assert client.put(f"/api/takes/{take['id']}/end-fade", json={"seconds": None}).status_code == 200
    assert client.get(f"/api/takes/{take['id']}").json()["end_fade"] is None
    assert client.put(f"/api/takes/{take['id']}/end-fade", json={"seconds": 600}).status_code == 422
    assert client.put("/api/takes/nosuchtake/end-fade", json={"seconds": 3}).status_code == 404


def test_a_download_has_the_fade(client):
    audio = _loud(Path(config.DATA_DIR) / "takes" / "fade-test" / "take.flac")
    take = make_take(audio_path=str(audio), duration=6.0, end_fade=3.0)
    r = client.get(f"/api/takes/{take['id']}/audio", params={"download": True, "format": "wav"})
    assert r.status_code == 200
    saved = Path(config.DATA_DIR) / "saved.wav"
    saved.write_bytes(r.content)
    assert _tail_level(saved) < 400 and _tail_level(audio) > 2000

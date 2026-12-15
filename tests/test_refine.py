"""Refine (spike): the signal path gives back what it was given where nothing is cut, and the fixes take out what
they are for."""
import numpy as np

from app import refine


def _tone(freq, seconds, rate=refine.RATE, level=0.1):
    t = np.arange(int(seconds * rate)) / rate
    return (level * np.sin(2 * np.pi * freq * t)).astype(np.float32)


def test_the_transform_gives_back_what_it_was_given():
    x = np.random.default_rng(1).standard_normal(refine.RATE * 3).astype(np.float32) * 0.1
    y = refine._istft(refine._stft(x), len(x))
    assert np.max(np.abs(y - x)) < 1e-4


def test_nothing_asked_changes_nothing():
    audio = np.stack([_tone(440, 2), _tone(660, 2)], axis=1)
    out, removed = refine.refine(audio, {})
    assert np.array_equal(out, audio) and not np.any(removed)


def test_a_short_squeak_is_taken_out_and_the_music_kept():
    rng = np.random.default_rng(2)
    seconds = 6
    music = _tone(220, seconds, level=0.2) + _tone(330, seconds, level=0.1) + rng.standard_normal(refine.RATE * seconds).astype(np.float32) * 0.002
    squeak = np.zeros_like(music)
    at = refine.RATE * 3
    squeak[at:at + refine.RATE // 8] = _tone(5200, 0.125, level=0.05)
    audio = np.stack([music + squeak, music + squeak], axis=1)
    out, removed = refine.refine(audio, {"squeaks": 1.0})

    def energy_at(x, freq):
        spec = np.abs(np.fft.rfft(x[at:at + refine.RATE // 8, 0]))
        bins = np.fft.rfftfreq(refine.RATE // 8, 1 / refine.RATE)
        return float(np.sum(spec[(bins > freq - 100) & (bins < freq + 100)] ** 2))

    assert energy_at(out, 5200) < 0.25 * energy_at(audio, 5200)       # at least 6 dB less squeak
    assert energy_at(out, 220) > 0.9 * energy_at(audio, 220)           # the music below it untouched
    assert np.allclose(out + removed, audio, atol=1e-5)


def test_a_spectrogram_has_the_shape_it_says():
    audio = np.stack([_tone(1000, 2), _tone(1000, 2)], axis=1)
    pic = refine.spectrogram(audio, "mid", 300)
    assert len(pic["data"]) == pic["columns"] * pic["rows"]
    row = int(1000 / pic["top_hz"] * pic["rows"])
    column = np.frombuffer(pic["data"], np.uint8).reshape(pic["rows"], pic["columns"])[:, pic["columns"] // 2]
    assert abs(int(np.argmax(column)) - row) <= 1


# ---- the routes


def _take_with_sound(tmp_path):
    import subprocess

    from conftest import make_take
    audio = tmp_path / "takes" / "r1" / "song.flac"
    audio.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "quiet", "-f", "lavfi", "-i", "sine=frequency=440:duration=3",
                    "-ac", "2", "-ar", "48000", str(audio)], check=True)
    return make_take(audio_path=str(audio))


def test_settings_chosen_are_kept_on_the_take_and_a_kept_copy_starts_without(client, tmp_path):
    from app.db import one
    take = _take_with_sound(tmp_path)
    opened = client.post(f"/api/takes/{take['id']}/refine", json={"strengths": {"haze": 0.5}}).json()
    assert one("SELECT refined FROM takes WHERE id = ?", (take["id"],))["refined"] is None, "opening keeps nothing"

    chosen = client.post(f"/api/takes/{take['id']}/refine", json={"strengths": {"haze": 0.5}, "keep_settings": True}).json()
    assert chosen["key"] == opened["key"], "the same settings come back from what was kept"
    kept = one("SELECT refined FROM takes WHERE id = ?", (take["id"],))["refined"]
    assert kept and '"haze": 0.5' in kept

    copy = client.post(f"/api/takes/{take['id']}/refine/{chosen['key']}/keep").json()
    row = one("SELECT refined, audio_path, title FROM takes WHERE id = ?", (copy["id"],))
    assert row["refined"] is None and row["title"].endswith("refined")
    assert client.get(f"/api/takes/{take['id']}/refine/audio", params={"which": "removed", "key": chosen["key"]}).status_code == 200

    client.post(f"/api/takes/{take['id']}/refine", json={"strengths": {}, "keep_settings": True})
    assert one("SELECT refined FROM takes WHERE id = ?", (take["id"],))["refined"] is None, "every fix off clears them"


def test_a_loop_comes_back_as_six_channels_of_the_stretch_asked_for(client, tmp_path):
    take = _take_with_sound(tmp_path)
    r = client.post(f"/api/takes/{take['id']}/refine/loop", json={"strengths": {"squeaks": 1}, "start": 1.0, "end": 2.0})
    assert r.status_code == 200 and r.headers["x-channels"] == "6"
    assert len(r.content) == refine.RATE * 6 * 2
    assert client.post(f"/api/takes/{take['id']}/refine/loop", json={"start": 2.0, "end": 1.0}).status_code == 400


def test_new_settings_refine_from_the_take_decoded_and_measured_once(client, tmp_path, monkeypatch):
    from app import main, vocalharmony
    take = _take_with_sound(tmp_path)
    decoded, measured = [], []
    read, measure = vocalharmony.read_audio, refine.measure_audio
    monkeypatch.setattr(vocalharmony, "read_audio", lambda *a, **k: decoded.append(1) or read(*a, **k))
    monkeypatch.setattr(refine, "measure_audio", lambda *a, **k: measured.append(1) or measure(*a, **k))
    main.REFINE_SONGS.clear()
    for strengths in ({"haze": 0.5}, {"haze": 0.5, "harsh": 1.0}, {"harsh": 1.0}):
        assert client.post(f"/api/takes/{take['id']}/refine", json={"strengths": strengths}).status_code == 200
    client.post(f"/api/takes/{take['id']}/refine/loop", json={"strengths": {"tones": 1}, "start": 0.5, "end": 1.5})
    assert len(decoded) == 1 and len(measured) == 1


def test_extreme_sets_every_fix_far_past_firm():
    assert set(refine.PRESETS["extreme"]) == set(refine.FIXES)
    assert all(refine.PRESETS["extreme"][f] > refine.PRESETS["firm"][f] for f in refine.FIXES)
    assert all(v <= refine.MOST for v in refine.PRESETS["extreme"].values())


def test_tones_catches_steady_whistle_and_ignores_loud_broadband_chorus():
    rng = np.random.default_rng(7)
    seconds = 6
    n = refine.RATE * seconds
    noise = rng.standard_normal(n).astype(np.float32) * 0.015
    # Loud broadband chorus in the second half (10 dB louder, no narrow whistle)
    chorus = noise.copy()
    chorus[n // 2:] *= 3.2
    song_clean = refine.measure_audio(np.stack([chorus, chorus], axis=1))
    assert float(np.max(song_clean["mid"]["tone"])) == 0.0

    # Add a genuine steady narrow whistle at 6.5 kHz
    whistle = chorus + _tone(6500, seconds, level=0.04)
    song_whistle = refine.measure_audio(np.stack([whistle, whistle], axis=1))
    peak_bin = int(np.argmax(song_whistle["mid"]["tone"]))
    assert song_whistle["mid"]["tone"][peak_bin] > 4.0
    assert abs(float(refine.FREQS[peak_bin]) - 6500.0) < 60.0


def test_harsh_and_sibilance_masks_taper_smoothly_at_edges():
    # No brick-wall 0 -> 1 jumps between adjacent FFT bins
    assert float(np.max(np.abs(np.diff(refine._HARSH_MASK)))) < 0.08
    assert float(np.max(np.abs(np.diff(refine._SIB_MASK)))) < 0.05


def test_refine_peak_guard_prevents_new_clipping_and_preserves_removed_sum():
    rng = np.random.default_rng(9)
    n = refine.RATE * 3
    # Build a near-0 dBFS signal with a sharp 5.5 kHz transient so spectral subtraction could push peaks up
    base = (_tone(300, 3, level=0.6) + _tone(5500, 3, level=0.35) + rng.standard_normal(n).astype(np.float32) * 0.02).astype(np.float32)
    base *= 0.99 / float(np.max(np.abs(base)))
    audio = np.stack([base, base], axis=1)
    out, removed = refine.refine(audio, refine.PRESETS["firm"])
    assert float(np.max(np.abs(out))) <= 0.996
    assert np.allclose(out + removed, audio, atol=1e-5)


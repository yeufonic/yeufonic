"""Vocal harmony: harmony voices on chosen sections, made from a take's own vocal (vocalharmony.py), as a new take."""
import asyncio
import json
import shutil
from pathlib import Path

import numpy as np
import pytest

import app.jobs as jobs
from app import library, stems, vocalharmony as vh
from app.db import execute, one
from tests.conftest import make_take

RATE = 24000
# Two sections of four bars at 120 bpm in 4/4: eight seconds each.
ABC = "X:1\nT:Paper boat\nM:4/4\nL:1/4\nQ:1/4=120\nK:C\n%verse\nV:Vocal\nC D E F|G A B c|C D E F|G A B c|\n%chorus\nC D E F|G A B c|C D E F|G A B c|\n"
NOTES = [60, 64, 67, 64, 60, 62, 65, 69]          # a tune in C major


def sung(notes=NOTES, seconds=0.5, gap=0.1, rate=RATE) -> np.ndarray:
    """A voice-like tone: each note a stack of harmonics with a little vibrato, with a breath between."""
    out = []
    for note in notes:
        f = 440.0 * 2 ** ((note - 69) / 12)
        t = np.arange(int(seconds * rate)) / rate
        phase = 2 * np.pi * np.cumsum(f * (1 + 0.004 * np.sin(2 * np.pi * 5.5 * t))) / rate
        tone = sum(np.sin(k * phase) / k for k in range(1, 8)) * np.hanning(len(t)) ** 0.25
        out.append(0.3 * tone)
        out.append(np.zeros(int(gap * rate)))
    return np.concatenate(out).astype(np.float32)


def median_note(x: np.ndarray, start: float, end: float, rate=RATE) -> float:
    times, f0 = vh.track_pitch(x, rate)
    keep = (times >= start) & (times < end) & (f0 > 0)
    return float(np.median(69 + 12 * np.log2(f0[keep] / 440.0)))


def test_the_tracker_hears_the_notes_sung():
    voice = sung()
    for index, note in enumerate(NOTES):
        start = index * 0.6 + 0.1
        assert abs(median_note(voice, start, start + 0.3) - note) < 0.2


def test_a_third_above_is_counted_in_the_key():
    """C to E is four semitones, E to G three: the interval is the key's, not a fixed one."""
    midi = np.array([60.0, 64.0, 67.0, 62.0, np.nan])
    scale, _ = vh.scale_of(ABC, midi)
    assert list(vh.degree_shift(midi, scale, 2)) == [4, 3, 4, 3, 0]          # C-E, E-G, G-B, D-F
    assert list(vh.degree_shift(midi, scale, -2)) == [-3, -4, -3, -3, 0]     # C-A, E-C, G-E, D-B


def test_the_key_is_what_is_sung_when_the_score_says_otherwise():
    midi = np.array([float(n) for n in [62, 66, 69, 71, 73, 74] * 20])        # D major, sung
    scale, came_from = vh.scale_of(ABC, midi)                               # the score says C
    assert came_from == "sung"
    assert 6 in scale and 1 in scale                                         # F sharp and C sharp


def test_a_retuned_copy_sings_the_harmony_and_keeps_the_rhythm():
    voice = sung()
    times, f0 = vh.track_pitch(voice, RATE)
    midi = vh.smooth_midi(f0)
    scale, _ = vh.scale_of(ABC, midi)
    shift = vh.hold_notes(vh.degree_shift(midi, scale, 2))
    up = vh.retune(voice, RATE, times, f0, 2.0 ** (shift / 12), vh.VOICES["third_above"]["formant"])
    assert len(up) == len(voice)
    wanted = [64, 67, 71, 67, 64, 65, 69, 72]                                # a third above each, in C
    for index, note in enumerate(wanted):
        start = index * 0.6 + 0.12
        assert abs(median_note(up, start, start + 0.26) - note) < 0.35, index


@pytest.mark.skipif(vh._stream is None and vh._stretch is None, reason="Signalsmith Stretch is not installed")
def test_where_the_tracker_loses_the_pitch_the_harmony_keeps_its_interval():
    voice = sung([60], seconds=1.2, gap=0.0)
    times, f0 = vh.track_pitch(voice, RATE)
    lost = f0.copy()
    lost[50:60] = 0.0                     # 100 ms of a held vowel the tracker lost
    up = vh.retune(voice, RATE, times, lost, np.full(len(f0), 2.0 ** (4 / 12)))
    assert abs(median_note(up, 0.5, 0.6) - 64) < 0.35                        # still a third above, not the lead's own


@pytest.mark.skipif(vh._stream is None and vh._stretch is None, reason="Signalsmith Stretch is not installed")
def test_only_the_spans_asked_for_are_shifted_and_a_change_of_interval_keeps_its_level():
    voice = sung([60], seconds=2.0, gap=0.0)
    times, f0 = vh.track_pitch(voice, RATE)
    ratio = np.where(np.arange(len(f0)) < len(f0) // 2, 2.0 ** (3 / 12), 2.0 ** (4 / 12))
    up = vh.retune(voice, RATE, times, f0, ratio, active=[(0.3, 1.7)])
    assert not np.any(up[:int(0.2 * RATE)]) and not np.any(up[int(1.8 * RATE):])
    assert abs(median_note(up, 0.5, 0.8) - 63) < 0.35 and abs(median_note(up, 1.2, 1.5) - 64) < 0.35
    level = lambda a, b: float(np.sqrt(np.mean(np.square(up[int(a * RATE):int(b * RATE)]))))   # noqa: E731
    middle = len(f0) // 2 * vh.HOP
    assert level(middle - 0.01, middle + 0.01) > 0.8 * level(middle - 0.3, middle - 0.1)


def test_a_retuned_voice_keeps_the_leads_tone_and_level():
    # A voice with a fixed resonance (a formant) at 1 kHz: shifted up, the shifter moves it to 1.26 kHz; kept, it stays.
    t = np.arange(RATE * 2) / RATE
    tone = sum(np.sin(2 * np.pi * 220 * k * t) / (1 + ((220 * k - 1000) / 150) ** 2) for k in range(1, 20))
    lead = (0.3 * tone / np.max(np.abs(tone))).astype(np.float32)
    up = sum(np.sin(2 * np.pi * 277.18 * k * t) / (1 + ((277.18 * k - 1260) / 190) ** 2) for k in range(1, 16))
    up = (0.3 * up / np.max(np.abs(up))).astype(np.float32)
    kept = vh.keep_formants(lead, up, RATE)
    def centre(x):                  # where the sound's weight sits: the formant, for these
        m = np.abs(np.fft.rfft(x[RATE // 2:RATE // 2 + 8192] * np.hanning(8192)))
        f = np.fft.rfftfreq(8192, 1 / RATE)
        return float(np.sum(m * f) / np.sum(m))
    assert centre(up) - centre(lead) > 150                                      # the chipmunk
    assert abs(centre(kept) - centre(lead)) < 0.4 * (centre(up) - centre(lead))  # mostly put back
    level = lambda x: float(np.sqrt(np.mean(x[RATE // 4:-RATE // 4] ** 2)))      # noqa: E731
    assert abs(20 * np.log10(level(kept) / level(up))) < 0.5
    assert not np.any(vh.keep_formants(lead, np.zeros_like(lead), RATE))


@pytest.mark.skipif(vh._stream is None and vh._stretch is None, reason="Signalsmith Stretch is not installed")
def test_only_wide_intervals_apply_cepstral_tone_correction(tmp_path, monkeypatch):
    # Close thirds and double need no formant warping; wide intervals (fifth up, sixth/octave below) use clamped
    # cepstral keep_formants instead of Signalsmith's unclamped built-in formant warp.
    voice = 0.5 * sung(NOTES * 4, seconds=0.4, gap=0.1)
    vh.write_audio(tmp_path / "vocal.flac", np.stack([voice, voice], axis=1), RATE)
    vh.write_audio(tmp_path / "dry.flac", np.stack([voice, voice], axis=1), RATE)
    corrected = []
    real = vh.keep_formants
    monkeypatch.setattr(vh, "keep_formants", lambda lead, v, rate, **kw: corrected.append(kw) or real(lead, v, rate, **kw))
    for name, kept in (("third_above", False), ("third_below", False), ("double", False),
                       ("fifth_above", True), ("sixth_below", True), ("octave_below", True)):
        corrected.clear()
        request = vh.clean_request({"sections": {"1": [name]}}, 2)
        vh.make(tmp_path / "dry.flac", tmp_path / "vocal.flac", tmp_path / "out.flac", ABC, request, RATE)
        assert bool(corrected) is kept, name


def test_hysteresis_and_hold_notes_ignore_vibrato_and_short_ornaments():
    # Eb major: G (55) has a minor third (+3 -> Bb) while Ab (56) has a major third (+4 -> C).
    scale = [0, 2, 3, 5, 7, 8, 10]
    # Vibrato on G3 grazing 55.60 stays at +3 thanks to hysteresis (deadband past the 55.50 midpoint).
    vibrato = 55.1 + 0.50 * np.sin(2 * np.pi * 5.5 * np.arange(100) * vh.HOP)
    assert np.all(vh.degree_shift(vibrato, scale, 2) == 3.0)
    # A genuine 80 ms ornament up to Ab3 (56.0) inside a held G3 is absorbed by hold_notes (min_dwell=180 ms).
    ornament = np.full(100, 55.0)
    ornament[40:48] = 56.0
    raw = vh.degree_shift(ornament, scale, 2)
    assert np.any(raw == 4.0)
    assert np.all(vh.hold_notes(raw, midi=ornament) == 3.0)


@pytest.mark.skipif(vh._stream is None, reason="streaming Signalsmith wrapper is not built")
def test_streaming_retune_glides_smoothly_without_stepping():
    # Held C4 switching from +3 to +4 at 1.0 s: streaming Signalsmith glides continuously with zero untrackable clash.
    voice = sung([60], seconds=2.0, gap=0.0)
    times, f0 = vh.track_pitch(voice, RATE)
    ratio = np.where(np.arange(len(f0)) < 100, 2.0 ** (3 / 12), 2.0 ** (4 / 12))
    up = vh.retune(voice, RATE, times, f0, ratio, formant=1.04, humanise=False)
    _, uf0 = vh.track_pitch(up, RATE)
    # Every frame across the 0.85..1.15 s transition holds a single clean pitch (no two-pitch crossfade clash).
    window = uf0[85:115]
    assert np.all(window > 0)
    midi = 69 + 12 * np.log2(window / 440.0)
    assert abs(midi[0] - 63.0) < 0.25 and abs(midi[-1] - 64.0) < 0.25
    assert float(np.max(np.abs(np.diff(midi)))) < 0.45      # smooth glide, never an instant 1-semitone cliff


@pytest.mark.skipif(vh._stretch is None, reason="python-stretch is not installed")
def test_a_shifter_library_that_refuses_a_span_falls_back_rather_than_losing_the_harmony(monkeypatch):
    class Refuses:
        @staticmethod
        def signalsmith_shift_curve(*args):
            return 1
    monkeypatch.setattr(vh, "_stream", Refuses())
    voice = sung([60], seconds=1.2, gap=0.0)
    times, f0 = vh.track_pitch(voice, RATE)
    up = vh.retune(voice, RATE, times, f0, np.full(len(f0), 2.0 ** (4 / 12)))
    assert abs(median_note(up, 0.4, 0.8) - 64) < 0.35


def test_the_score_sections_and_where_they_are_heard():
    spans = vh.section_spans(ABC)
    assert [(name, round(a, 1), round(b, 1)) for name, a, b in spans] == [("verse", 0.0, 8.0), ("chorus", 8.0, 16.0)]
    lead = vh.section_lead(ABC)
    assert lead == pytest.approx(0.75)
    wanted = vh.wanted_spans(ABC, {"1": ["double"]}, 16.0)
    assert wanted == [(pytest.approx(8.0 - lead), 17.0, ["double"])]


def test_a_request_is_checked():
    # Every voice used gets a level and a place: its own where none is given, and only the voices used are kept.
    assert vh.clean_request({"sections": {"1": ["third_above", "third_above", "sixth_below"]},
                             "voices": {"sixth_below": {"level_db": -12, "pan": 70}, "double": {"pan": 10}}}, 2) == \
        {"sections": {"1": ["third_above", "sixth_below"]},
         "voices": {"third_above": {"level_db": -8.0, "pan": -40}, "sixth_below": {"level_db": -12.0, "pan": 70}}}
    assert vh.clean_request({"sections": {"-1": ["double"]}}, 0)["sections"] == {"-1": ["double"]}
    for bad in ({"sections": {}}, {"sections": {"5": ["double"]}}, {"sections": {"0": ["choir"]}},
                {"sections": {"0": ["double"]}, "voices": {"double": {"level_db": 6}}},
                {"sections": {"0": ["double"]}, "voices": {"double": {"pan": -120}}},
                {"sections": {"0": ["double"]}, "voices": {"double": {"pan": "left"}}},
                {"sections": {"0": ["double"]}, "voices": {"choir": {"pan": 0}}},
                {"sections": {"0": ["double", "third_above", "third_below", "fifth_above"]}},
                {"sections": {"-1": ["double"]}}):
        with pytest.raises(ValueError):
            vh.clean_request(bad, 2)


def test_only_the_chosen_sections_are_harmonised(tmp_path):
    voice = 0.5 * sung(NOTES * 4, seconds=0.4, gap=0.1)                      # 16 seconds of singing, room to spare
    band = 0.1 * np.sin(2 * np.pi * 110 * np.arange(len(voice)) / RATE).astype(np.float32)
    vh.write_audio(tmp_path / "vocal.flac", np.stack([voice, voice], axis=1), RATE)
    vh.write_audio(tmp_path / "dry.flac", np.stack([voice + band, voice + band], axis=1), RATE)
    request = vh.clean_request({"sections": {"1": ["third_above"]}, "voices": {"third_above": {"level_db": 0, "pan": 0}}}, 2)
    stats = vh.make(tmp_path / "dry.flac", tmp_path / "vocal.flac", tmp_path / "out.flac", ABC, request, RATE)
    assert stats["voices"] == ["third_above"] and stats["key"] == "score"
    dry = vh.read_audio(tmp_path / "dry.flac", RATE)
    out = vh.read_audio(tmp_path / "out.flac", RATE)
    added = (out - dry).mean(axis=1)
    lead = vh.section_lead(ABC)
    verse = added[:int((8.0 - lead - 0.5) * RATE)]
    chorus = added[int((8.0 - lead + 1.6) * RATE):int(15.0 * RATE)]
    assert np.sqrt(np.mean(verse ** 2)) < 0.01                               # 16-bit noise, no voice
    assert np.sqrt(np.mean(chorus ** 2)) > 0.03


def test_each_voice_sits_where_it_is_put(tmp_path):
    voice = 0.5 * sung(NOTES * 4, seconds=0.4, gap=0.1)
    vh.write_audio(tmp_path / "vocal.flac", np.stack([voice, voice], axis=1), RATE)
    vh.write_audio(tmp_path / "dry.flac", np.zeros((len(voice), 2), np.float32), RATE)
    request = vh.clean_request({"sections": {"1": ["third_above", "octave_below"]},
                                "voices": {"third_above": {"level_db": -3, "pan": -100},
                                           "octave_below": {"level_db": -18, "pan": -100}}}, 2)
    vh.make(tmp_path / "dry.flac", tmp_path / "vocal.flac", tmp_path / "loud.flac", ABC, request, RATE)
    out = vh.read_audio(tmp_path / "loud.flac", RATE)
    left, right = np.sqrt(np.mean(out ** 2, axis=0))
    assert left > 0.02 and right < 1e-3                                       # both hard left: nothing on the right
    request["voices"]["third_above"].update(level_db=-18, pan=100)
    vh.make(tmp_path / "dry.flac", tmp_path / "vocal.flac", tmp_path / "quiet.flac", ABC, request, RATE)
    quiet = vh.read_audio(tmp_path / "quiet.flac", RATE)
    assert np.sqrt(np.mean(quiet[:, 1] ** 2)) < np.sqrt(np.mean(out[:, 0] ** 2)) / 3   # 15 dB down, on the right now
    assert np.sqrt(np.mean(quiet[:, 1] ** 2)) > 1e-3


def test_nothing_sung_in_the_sections_is_an_error(tmp_path):
    quiet = np.zeros((RATE * 16, 2), np.float32)
    vh.write_audio(tmp_path / "vocal.flac", quiet, RATE)
    vh.write_audio(tmp_path / "dry.flac", quiet, RATE)
    with pytest.raises(vh.HarmonyError):
        vh.make(tmp_path / "dry.flac", tmp_path / "vocal.flac", tmp_path / "out.flac", ABC,
                vh.clean_request({"sections": {"0": ["double"]}}, 2), RATE)


def test_the_double_is_the_lead_itself_set_back_by_a_drifting_delay(tmp_path, monkeypatch):
    voice = 0.5 * sung(NOTES * 4, seconds=0.4, gap=0.1)
    vh.write_audio(tmp_path / "vocal.flac", np.stack([voice, voice], axis=1), RATE)
    vh.write_audio(tmp_path / "dry.flac", np.zeros((len(voice), 2), np.float32), RATE)
    monkeypatch.setattr(vh, "_SHIFTED", vh.collections.OrderedDict())
    monkeypatch.setattr(vh, "retune", lambda *a, **k: pytest.fail("the double is not retuned"))
    request = vh.clean_request({"sections": {"1": ["double"]}, "voices": {"double": {"level_db": 0, "pan": 0}}}, 2)
    vh.make(tmp_path / "dry.flac", tmp_path / "vocal.flac", tmp_path / "out.flac", ABC, request, RATE)
    assert np.sqrt(np.mean(vh.read_audio(tmp_path / "out.flac", RATE) ** 2)) > 0.02           # it is there
    # The delay: between 20 and 40 ms over a long song, never still, and moving no faster than a tape copy's would
    # (its pitch a fraction of a semitone off at most).
    ms = vh.adt_ms(RATE * 600, RATE)
    assert 20.0 <= ms.min() < 23.0 and 37.0 < ms.max() <= 40.0
    cents = 1200 * np.log2(1 + np.abs(np.diff(ms)).max() / 1000 * RATE)
    assert 10 < cents < 60
    # The same moment of the song drifts the same way, whether all of it is made or a section heard.
    pulse = np.random.default_rng(0).standard_normal(RATE * 4).astype(np.float32)
    assert np.allclose(vh.adt(pulse, RATE, 0.0)[RATE * 2:], vh.adt(pulse[RATE:], RATE, 1.0)[RATE:], atol=1e-5)


def test_the_lead_and_its_double_are_spread_apart_as_far_as_asked(tmp_path):
    voice = 0.5 * sung(NOTES * 4, seconds=0.4, gap=0.1)
    vh.write_audio(tmp_path / "vocal.flac", np.stack([voice, voice], axis=1), RATE)
    vh.write_audio(tmp_path / "dry.flac", np.stack([voice, voice], axis=1), RATE)       # the take is its vocal alone
    # Only a section with the double is spread; 0, both in the middle, is left out; the first takes' split is 100%.
    ask = lambda raw: vh.clean_request({"sections": {"0": ["third_above"], "1": ["double"]}, **raw}, 2)   # noqa: E731
    assert ask({"spread": {"0": 50, "1": 60}})["spread"] == {"1": 60}
    assert "spread" not in ask({"spread": {"1": 0}})
    assert ask({"split": ["1"]})["spread"] == {"1": 100}
    for bad in (101, -5, "wide"):
        with pytest.raises(ValueError):
            ask({"spread": {"1": bad}})
    lead = vh.section_lead(ABC)
    loud = lambda x: np.sqrt(np.mean(x ** 2, axis=0))                                    # noqa: E731
    taken = vh.read_audio(tmp_path / "vocal.flac", RATE)[int((8.0 - lead + 0.5) * RATE):int(15.0 * RATE), 0]
    made = {}
    for far in (0, 50, 100):
        request = vh.clean_request({"sections": {"1": ["double"]}, "voices": {"double": {"pan": -100}},
                                    "spread": {"1": far}}, 2)
        vh.make(tmp_path / "dry.flac", tmp_path / "vocal.flac", tmp_path / f"{far}.flac", ABC, request, RATE)
        out = vh.read_audio(tmp_path / f"{far}.flac", RATE)
        verse = out[int(1.0 * RATE):int((8.0 - lead - 0.5) * RATE)]
        made[far] = (loud(verse), out[int((8.0 - lead + 0.5) * RATE):int(15.0 * RATE)])
    verse, chorus = made[0]
    assert np.allclose(*verse, rtol=0.05) and np.allclose(*loud(chorus), rtol=0.05)  # 0%: both in the middle
    _, half = made[50]
    # 50%: lead leans left, double leans right (still blended across both channels)
    assert np.corrcoef(half[:, 0], taken)[0, 1] > np.corrcoef(half[:, 1], taken)[0, 1] + 0.2
    _, apart = made[100]
    left, right = loud(apart)
    assert left > 0.05 and right > 0.05                                                  # 100%: lead left, double right
    # The lead as loud on the left alone as it was in the middle, and the default double matches it on the right.
    assert np.isclose(left, np.sqrt(2) * verse[0], rtol=0.1)
    assert np.isclose(right, left, rtol=0.15)
    # The double's own Pan gives way to the spread: the lead is all that is on the left.
    assert np.corrcoef(apart[:, 0], taken)[0, 1] > 0.99
    assert np.corrcoef(apart[:, 1], taken)[0, 1] < 0.9


def test_the_lead_can_be_turned_down_and_its_harmonies_follow(tmp_path):
    voice = 0.5 * sung(NOTES * 4, seconds=0.4, gap=0.1)
    band = 0.1 * np.sin(2 * np.pi * 110 * np.arange(len(voice)) / RATE).astype(np.float32)
    vh.write_audio(tmp_path / "vocal.flac", np.stack([voice, voice], axis=1), RATE)
    vh.write_audio(tmp_path / "dry.flac", np.stack([voice + band, voice + band], axis=1), RATE)
    assert "lead_db" not in vh.clean_request({"sections": {"1": ["third_above"]}, "lead_db": 0}, 2)
    for bad in (-7, 3.5, "loud"):
        with pytest.raises(ValueError):
            vh.clean_request({"sections": {"1": ["third_above"]}, "lead_db": bad}, 2)
    made = {}
    for lead in (0, -6):
        request = vh.clean_request({"sections": {"1": ["third_above"]}, "lead_db": lead,
                                    "voices": {"third_above": {"level_db": 0, "pan": 0}}}, 2)
        vh.make(tmp_path / "dry.flac", tmp_path / "vocal.flac", tmp_path / f"{lead}.flac", ABC, request, RATE)
        made[lead] = vh.read_audio(tmp_path / f"{lead}.flac", RATE)[:, 0] - band[:len(voice)]
    lead_at = vh.section_lead(ABC)
    loud = lambda x: float(np.sqrt(np.mean(x ** 2)))                                     # noqa: E731
    verse = slice(RATE, int((8.0 - lead_at - 0.5) * RATE))
    chorus = slice(int((8.0 - lead_at + 0.5) * RATE), int(15.0 * RATE))
    # The lead alone (the verse), and the lead with its harmony (the chorus): both 6 dB down, the band as it was.
    assert np.isclose(loud(made[-6][verse]) / loud(made[0][verse]), 10 ** (-6 / 20), rtol=0.05)
    assert np.isclose(loud(made[-6][chorus]) / loud(made[0][chorus]), 10 ** (-6 / 20), rtol=0.05)
    pending = vh.clean_pending({"parts": {"chorus 1": ["double"]}, "lead_db": -3}, None)
    assert pending["lead_db"] == -3.0 and vh.resolve(pending, ABC)[0]["lead_db"] == -3.0


def test_the_lead_can_be_moved_and_a_double_is_spread_either_side_of_it(tmp_path):
    voice = 0.5 * sung(NOTES * 4, seconds=0.4, gap=0.1)
    vh.write_audio(tmp_path / "vocal.flac", np.stack([voice, voice], axis=1), RATE)
    vh.write_audio(tmp_path / "dry.flac", np.stack([voice, voice], axis=1), RATE)       # the take is its vocal alone
    assert "lead_pan" not in vh.clean_request({"sections": {"1": ["double"]}, "lead_pan": 0}, 2)
    for bad in (-120, 101, "left"):
        with pytest.raises(ValueError):
            vh.clean_request({"sections": {"1": ["double"]}, "lead_pan": bad}, 2)
    lead = vh.section_lead(ABC)
    loud = lambda x: np.sqrt(np.mean(x ** 2, axis=0))                                    # noqa: E731
    verse = slice(int(1.0 * RATE), int((8.0 - lead - 0.5) * RATE))
    chorus = slice(int((8.0 - lead + 0.5) * RATE), int(15.0 * RATE))
    request = vh.clean_request({"sections": {"1": ["double"]}, "voices": {"double": {"level_db": 0}},
                                "lead_pan": 100, "spread": {"1": 50}}, 2)
    vh.make(tmp_path / "dry.flac", tmp_path / "vocal.flac", tmp_path / "out.flac", ABC, request, RATE)
    out = vh.read_audio(tmp_path / "out.flac", RATE)
    left, right = loud(out[verse])
    assert left < 0.01 * right                                                          # hard right, everywhere
    assert np.isclose(right, np.sqrt(2) * loud(np.stack([voice, voice], axis=1)[verse])[0], rtol=0.1)   # as loud
    # Spread 50% about a lead hard right: the lead halfway back towards the middle, the double still hard right.
    left, right = loud(out[chorus])
    assert 0.2 * right < left < right


def test_spread_follows_chosen_words_for_double():
    n = RATE * 16
    req = vh.clean_request({
        "sections": {"1": ["double"]},
        "spread": {"1": 100},
        "words": {"1": {"double": [[12.0, 14.0]]}},
    }, 2)
    double, lead_in, apart = vh.spread_curves(ABC, req, n, RATE)
    # Before the chosen words (e.g. 9.0 s, still inside section 1), the lead stays centred.
    assert float(apart[int(9.0 * RATE)]) == 0.0
    assert float(lead_in[int(9.0 * RATE)]) == 0.0
    # During the chosen words (13.0 s), the lead and double spread fully apart.
    assert float(apart[int(13.0 * RATE)]) == 1.0
    assert float(double[int(13.0 * RATE)]) == 1.0
    # When None of the words are chosen for double, nothing spreads in that section.
    empty = vh.clean_request({
        "sections": {"1": ["double"]},
        "spread": {"1": 100},
        "words": {"1": {"double": []}},
    }, 2)
    _, lead_empty, apart_empty = vh.spread_curves(ABC, empty, n, RATE)
    assert not np.any(lead_empty) and not np.any(apart_empty)


# ------------------------------------------------------------------ the route and the job
@pytest.fixture(autouse=True)
def pause_stems_worker(monkeypatch):
    event = asyncio.Event()

    async def idle():
        await event.wait()
    monkeypatch.setattr(jobs, "stems_worker", idle)
    monkeypatch.setattr(stems, "installed", lambda: True)
    while not jobs.STEM_QUEUE.empty():
        jobs.STEM_QUEUE.get_nowait()
    yield
    event.set()
    while not jobs.STEM_QUEUE.empty():
        jobs.STEM_QUEUE.get_nowait()


def heard_take(**fields) -> dict:
    voice = sung(NOTES * 4, seconds=0.4, gap=0.1)
    take = make_take(abc=ABC, **fields)
    path = library.take_audio_path(take["id"], take["title"])
    path.parent.mkdir(parents=True, exist_ok=True)
    vh.write_audio(path, np.stack([voice, voice], axis=1), RATE)
    execute("UPDATE takes SET audio_path = ? WHERE id = ?", (str(path), take["id"]))
    return {**take, "audio_path": str(path)}


def test_harmony_is_a_new_take_of_its_own_with_its_takes_picture(client):
    from app import artwork
    take = heard_take()
    artwork.png_path(take["id"]).parent.mkdir(parents=True, exist_ok=True)
    artwork.png_path(take["id"]).write_bytes(b"the take's picture")
    artwork.overlay_path(take["id"]).write_text("{}")
    made = client.post(f"/api/takes/{take['id']}/vocal-harmony",
                       json={"sections": {"1": ["third_above", "sixth_below"]},
                             "voices": {"third_above": {"level_db": -6, "pan": -55}}}).json()
    child = one("SELECT * FROM takes WHERE id = ?", (made["id"],))
    assert child["parent_id"] is None and child["vocal_harmony_from"] == take["id"]
    assert child["space_id"] == one("SELECT space_id FROM takes WHERE id = ?", (take["id"],))["space_id"]
    assert artwork.png_path(made["id"]).read_bytes() == b"the take's picture" and artwork.overlay_path(made["id"]).exists()
    assert child["status"] == "queued" and not child["audio_path"]
    assert child["title"] == "Test song · vocal harmony"
    assert json.loads(child["vocal_harmony"]) == {"sections": {"1": ["third_above", "sixth_below"]},
                                                  "voices": {"third_above": {"level_db": -6.0, "pan": -55},
                                                             "sixth_below": {"level_db": -9.0, "pan": 40}}}
    assert jobs.STEM_QUEUE.get_nowait() == {"kind": "harmony", "id": made["id"]}
    source = one("SELECT * FROM takes WHERE id = ?", (take["id"],))
    assert source["audio_path"] == take["audio_path"] and source["vocal_harmony"] is None
    # One made from a harmony take is a take of its own too, and its title does not grow.  (A harmony take keeps the
    # take before its harmony beside it, as dry.flac.)
    execute("UPDATE takes SET status = 'done', audio_path = ? WHERE id = ?", (take["audio_path"], made["id"]))
    jobs.harmony_parts(Path(take["audio_path"])).mkdir(parents=True, exist_ok=True)
    shutil.copy(take["audio_path"], jobs.harmony_parts(Path(take["audio_path"])) / "dry.flac")
    again = client.post(f"/api/takes/{made['id']}/vocal-harmony", json={"sections": {"0": ["double"]}}).json()
    second = one("SELECT * FROM takes WHERE id = ?", (again["id"],))
    assert second["parent_id"] is None and second["vocal_harmony_from"] == made["id"]
    # One made from a take inside another starts with the picture that take shows: the one it is inside.
    inner = heard_take(parent_id=take["id"])
    third = client.post(f"/api/takes/{inner['id']}/vocal-harmony", json={"sections": {"0": ["double"]}}).json()
    assert one("SELECT parent_id FROM takes WHERE id = ?", (third["id"],))["parent_id"] is None
    assert artwork.png_path(third["id"]).read_bytes() == b"the take's picture"
    assert second["title"] == "Test song · vocal harmony"


@pytest.mark.parametrize("fields, body, says", [
    ({"kind": "instrumental"}, {"sections": {"0": ["double"]}}, "instrumental"),
    ({"status": "planned"}, {"sections": {"0": ["double"]}}, "no audio"),
    ({}, {"sections": {"0": ["choir"]}}, "no harmony voice"),
    ({}, {"sections": {"9": ["double"]}}, "no such section"),
    ({}, {"sections": {}}, "at least one section"),
])
def test_a_harmony_that_cannot_be_made_is_refused(client, fields, body, says):
    take = heard_take(**fields)
    response = client.post(f"/api/takes/{take['id']}/vocal-harmony", json=body)
    assert response.status_code == 400 and says in response.json()["detail"]
    assert jobs.STEM_QUEUE.empty()


def test_the_job_separates_once_and_mixes_the_harmony(client, monkeypatch):
    take = heard_take()
    separations = []

    async def separate(src, dest_dir, model, wanted, fmt, on_progress=None, work_root=None):
        separations.append((Path(src).name, model))
        dest_dir.mkdir(parents=True, exist_ok=True)
        shutil.copy(src, dest_dir / "vocals.flac")                          # the take is all voice
        return {"stems": {"vocals": str(dest_dir / "vocals.flac")}, "model": model, "format": fmt, "seconds": 0}
    monkeypatch.setattr(jobs, "separate_stems", separate)

    def make(sections):
        made = client.post(f"/api/takes/{take['id']}/vocal-harmony", json={"sections": sections}).json()
        jobs.STEM_QUEUE.get_nowait()
        asyncio.run(jobs.run_harmony_job(made["id"]))
        return one("SELECT * FROM takes WHERE id = ?", (made["id"],))

    first = make({"1": ["third_above"]})
    assert first["status"] == "done", first["error"]
    audio = Path(first["audio_path"])
    assert audio.exists() and first["duration"] > 15
    parts = audio.parent / "harmony"
    # The vocal's pitch, followed while making it, comes too, so the new take's panel does not follow it again.
    pitch = {p.name for p in parts.glob("vocal.pitch-*.npz")}
    assert {p.name for p in parts.iterdir()} == {"dry.flac", "vocal.flac", "source.json"} | pitch and pitch
    assert separations == [(Path(take["audio_path"]).name, "htdemucs_ft_2s")]
    assert (Path(take["audio_path"]).parent / "harmony" / "vocal.flac").exists()   # kept beside the source
    # The words heard on the source's vocal come with the next harmony made from it, still matching its vocal.
    kept_words = Path(take["audio_path"]).parent / "harmony" / "vocal.words.json"
    vocal = Path(take["audio_path"]).parent / "harmony" / "vocal.flac"
    kept_words.write_text(json.dumps({"stamp": [vocal.stat().st_size, vocal.stat().st_mtime_ns],
                                      "segments": [{"start": 0.0, "end": 1.0, "text": "hi", "words": [[0.0, 1.0, "hi"]]}],
                                      "phrases": [[0.0, 1.0]]}))
    second = make({"0": ["double"]})
    assert second["status"] == "done" and len(separations) == 1               # the kept vocal was used
    second_vocal = Path(second["audio_path"]).parent / "harmony" / "vocal.flac"
    assert jobs.words_heard(second_vocal)["segments"][0]["text"] == "hi"
    # A harmony made from a harmony take starts from the take before any harmony.
    made = client.post(f"/api/takes/{first['id']}/vocal-harmony", json={"sections": {"0": ["double"]}}).json()
    jobs.STEM_QUEUE.get_nowait()
    asyncio.run(jobs.run_harmony_job(made["id"]))
    third = one("SELECT * FROM takes WHERE id = ?", (made["id"],))
    assert third["status"] == "done" and len(separations) == 1
    dry = Path(third["audio_path"]).parent / "harmony" / "dry.flac"
    assert dry.read_bytes() == Path(take["audio_path"]).read_bytes()


def test_the_trackers_slips_are_taken_out_before_anything_is_retuned():
    hz = lambda midi: 440.0 * 2 ** ((midi - 69) / 12)
    line = np.concatenate([np.full(100, hz(60)), np.full(100, hz(72))])         # a held note, then a real octave leap
    f0 = line.copy()
    f0[30:34] = hz(72)              # caught the octave above: put back
    f0[50:53] = hz(79)              # an overtone, an octave and a fifth up: put back
    f0[70:73] = hz(66)              # a tritone off for 30 ms: the note either side carried across
    f0[80:86] = 0.0                 # a consonant, 60 ms: the harmony holds through it, the copy not retuned there
    clean, held, left_out, fixed = vh.clean_pitch(f0)
    assert np.allclose(clean[30:34], hz(60)) and np.allclose(clean[50:53], hz(60), rtol=0.01) and fixed == 7
    assert np.allclose(clean[70:73], hz(60))
    assert held[80:86].all() and not clean[80:86].any()
    assert np.allclose(clean[100:], hz(72)) and not left_out.any()            # the leap itself is kept
    gap = f0.copy()
    gap[120:160] = 0.0                                                          # a breath, 400 ms: not carried across
    assert not vh.clean_pitch(gap)[1][120:160].any()
    # A stretch where the line is lost again and again: left out whole, and said, but not the clean singing beside it.
    rough = np.full(600, hz(64))
    rough[200:400:4] = hz(70)
    rough[201:400:4] = hz(57)
    clean, held, left_out, _ = vh.clean_pitch(rough)
    assert left_out[220:380].all() and not left_out[:150].any() and not left_out[450:].any()
    assert len(vh._runs(left_out)) == 1 and not held[left_out].any() and not clean[left_out].any()
    times = np.arange(600) * vh.HOP
    lost = vh.lost_spans(times, left_out, [(0.0, 6.0)])
    assert len(lost) == 1 and 1.5 < lost[0][0] < 2.4 and 3.6 < lost[0][1] < 4.5
    assert vh.lost_where(lost) == "0:01" or vh.lost_where(lost) == "0:02"
    assert vh.lost_where([]) is None
    assert vh.lost_spans(times, left_out, [(5.0, 6.0)]) == []                  # not where a harmony was asked for


def test_where_the_line_is_lost_the_harmony_is_left_out_and_the_card_says_so(client, monkeypatch):
    take = heard_take()
    real = vh.pitch_track

    def rough(lead, rate, vocal=None):                 # the chorus (8-16 s) sung by something no tracker can follow
        times, f0 = real(lead, rate, vocal)
        f0 = f0.copy()
        wild = (times > 9.5) & (times < 12.5) & (f0 > 0)
        f0[wild] *= np.where(np.arange(wild.sum()) % 2, 1.5, 0.7)
        return times, f0
    monkeypatch.setattr(vh, "pitch_track", rough)

    async def separate(src, dest_dir, model, wanted, fmt, on_progress=None, work_root=None):
        dest_dir.mkdir(parents=True, exist_ok=True)
        shutil.copy(src, dest_dir / "vocals.flac")
        return {"stems": {"vocals": str(dest_dir / "vocals.flac")}, "model": model, "format": fmt, "seconds": 0}
    monkeypatch.setattr(jobs, "separate_stems", separate)
    made = client.post(f"/api/takes/{take['id']}/vocal-harmony", json={"sections": {"1": ["third_above"]}}).json()
    jobs.STEM_QUEUE.get_nowait()
    asyncio.run(jobs.run_harmony_job(made["id"]))
    done = one("SELECT * FROM takes WHERE id = ?", (made["id"],))
    assert done["status"] == "done", done["error"]
    assert done["vocal_harmony_note"].startswith("The sung pitch could not be followed at 0:")
    added = vh.read_audio(Path(done["audio_path"]), RATE) - vh.read_audio(Path(take["audio_path"]), RATE)
    level = lambda a, b: np.sqrt(np.mean(added[int(a * RATE):int(b * RATE)] ** 2))
    assert level(10.0, 12.0) < 0.2 * level(13.5, 15.5)                         # silent where the line was lost


def test_a_failed_harmony_is_made_again_from_its_card(client):
    take = heard_take()
    made = client.post(f"/api/takes/{take['id']}/vocal-harmony", json={"sections": {"0": ["double"]}}).json()
    jobs.STEM_QUEUE.get_nowait()
    execute("UPDATE takes SET status = 'failed', error = 'interrupted by a restart' WHERE id = ?", (made["id"],))
    again = client.post(f"/api/takes/{made['id']}/render", json={})
    assert again.status_code == 200, again.text
    assert jobs.STEM_QUEUE.get_nowait() == {"kind": "harmony", "id": made["id"]}
    assert jobs.QUEUE.empty()                                                 # never rendered from its score
    assert one("SELECT status FROM takes WHERE id = ?", (made["id"],))["status"] == "queued"


def test_a_section_is_auditioned_once_the_vocal_is_separated(client, monkeypatch):
    take = heard_take()

    async def separate(src, dest_dir, model, wanted, fmt, on_progress=None, work_root=None):
        dest_dir.mkdir(parents=True, exist_ok=True)
        shutil.copy(src, dest_dir / "vocals.flac")
        return {"stems": {"vocals": str(dest_dir / "vocals.flac")}, "model": model, "format": fmt, "seconds": 0}
    monkeypatch.setattr(jobs, "separate_stems", separate)
    body = {"sections": {"0": ["double"], "1": ["third_above"]}, "section": "1"}
    url = f"/api/takes/{take['id']}/vocal-harmony/audition"
    # A dry section (no harmony chosen on it) plays immediately without waiting for vocal separation.
    early_dry = client.post(url, json={"sections": {}, "section": "0"})
    assert early_dry.status_code == 200 and early_dry.headers["content-type"] == "audio/flac"
    assert len(early_dry.content) > 1000
    assert jobs.STEM_QUEUE.empty()
    # The first asks for the vocal to be separated, once, and says so while it waits.
    first = client.post(url, json=body)
    assert first.status_code == 202 and first.json()["preparing"]
    assert jobs.STEM_QUEUE.get_nowait() == {"kind": "harmony-prep", "id": take["id"] + "|take"}
    assert client.post(url, json=body).status_code == 202 and jobs.STEM_QUEUE.empty()
    asyncio.run(jobs.run_harmony_prep(take["id"] + "|take"))
    assert take["id"] + "|take" not in jobs.HARMONY_PREP
    heard = client.post(url, json=body)
    assert heard.status_code == 200 and heard.headers["content-type"] == "audio/flac"
    clip = Path(library.take_audio_path(take["id"], take["title"])).parent / "clip.flac"
    clip.write_bytes(heard.content)
    audio = vh.read_audio(clip, RATE)
    lead = vh.section_lead(ABC)
    assert len(audio) / RATE == pytest.approx(16.0 - (8.0 - lead - vh.AUDITION_BEFORE), abs=0.1)   # the chorus to the end
    assert one("SELECT COUNT(*) AS n FROM takes")["n"] == 1                                         # nothing kept
    # A dry section (no harmony chosen on it, or no harmonies at all) can be auditioned for A/B comparison.
    dry_heard = client.post(url, json={"sections": {}, "section": "0"})
    assert dry_heard.status_code == 200 and dry_heard.headers["content-type"] == "audio/flac"
    assert len(dry_heard.content) > 1000
    # An out-of-range section is refused.
    assert client.post(url, json={**body, "section": "5"}).status_code == 400


def test_an_audition_heard_again_with_another_level_is_not_retuned_again(tmp_path, monkeypatch):
    voice = 0.5 * sung(NOTES * 4, seconds=0.4, gap=0.1)
    vh.write_audio(tmp_path / "vocal.flac", np.stack([voice, voice], axis=1), RATE)
    vh.write_audio(tmp_path / "dry.flac", np.zeros((len(voice), 2), np.float32), RATE)
    monkeypatch.setattr(vh, "_SHIFTED", vh.collections.OrderedDict())
    monkeypatch.setattr(vh, "_DECODED", vh.collections.OrderedDict())
    shifted = []
    real = vh.retune
    monkeypatch.setattr(vh, "retune", lambda *a, **k: shifted.append(1) or real(*a, **k))
    ask = lambda level: vh.clean_request(                                                  # noqa: E731
        {"sections": {"1": ["third_above"]}, "voices": {"third_above": {"level_db": level, "pan": 0}}}, 2)
    first, _ = vh.audition(tmp_path / "dry.flac", tmp_path / "vocal.flac", ABC, ask(-6), "1", RATE)
    made = len(shifted)
    quieter, _ = vh.audition(tmp_path / "dry.flac", tmp_path / "vocal.flac", ABC, ask(-12), "1", RATE)
    assert made and len(shifted) == made                                  # the voice was remembered, not retuned
    assert np.allclose(quieter, first * 10 ** (-6 / 20), atol=1e-4)       # and only its level moved
    # A vocal written again is a new vocal: its voices are made afresh.
    vh.write_audio(tmp_path / "vocal.flac", np.stack([voice, voice], axis=1) * 0.9, RATE)
    vh.audition(tmp_path / "dry.flac", tmp_path / "vocal.flac", ABC, ask(-12), "1", RATE)
    assert len(shifted) > made


def test_an_audition_mixes_as_the_take_would(tmp_path):
    voice = 0.5 * sung(NOTES * 4, seconds=0.4, gap=0.1)
    vh.write_audio(tmp_path / "vocal.flac", np.stack([voice, voice], axis=1), RATE)
    vh.write_audio(tmp_path / "dry.flac", np.zeros((len(voice), 2), np.float32), RATE)
    request = vh.clean_request({"sections": {"1": ["third_above"]}, "voices": {"third_above": {"pan": -100}}}, 2)
    vh.make(tmp_path / "dry.flac", tmp_path / "vocal.flac", tmp_path / "take.flac", ABC, request, RATE)
    assert (tmp_path / f"vocal.pitch-{RATE}.npz").exists()                                     # the pitch is kept
    clip, start = vh.audition(tmp_path / "dry.flac", tmp_path / "vocal.flac", ABC, request, "1", RATE)
    whole = vh.read_audio(tmp_path / "take.flac", RATE)
    at = int(round(start * RATE))
    # The same voice at the same level and time (the grains of a retuned copy fall a little differently from a cut
    # start, so it is the loudness of each 100 ms that is compared, away from the fades and the cut).
    def loudness(x):
        frames = x[RATE * 2:RATE * 5, 0].reshape(-1, RATE // 10)
        return np.sqrt(np.mean(frames ** 2, axis=1))
    assert np.allclose(loudness(clip), loudness(whole[at:]), rtol=0.15, atol=2e-3)
    assert np.sqrt(np.mean(clip[:, 1] ** 2)) < 1e-3                                     # hard left, as asked
    # Auditioning a section with no harmony returns the dry audio for that section; out-of-range raises.
    dry_clip, dry_start = vh.audition(tmp_path / "dry.flac", tmp_path / "vocal.flac", ABC, request, "0", RATE)
    assert len(dry_clip) > 0 and dry_start >= 0.0
    assert np.allclose(dry_clip, 0.0, atol=1e-5)
    with pytest.raises(vh.HarmonyError):
        vh.audition(tmp_path / "dry.flac", tmp_path / "vocal.flac", ABC, request, "5", RATE)


# ------------------------------------------------------------------ harmony asked for before the render
def test_harmony_is_asked_for_by_section_of_the_score_or_of_the_words():
    assert vh.clean_pending(None, ABC) is None and vh.clean_pending({"sections": {}}, ABC) is None
    # By section of the words: its kind and its place among those of that kind.
    assert vh.clean_pending({"parts": {"Chorus  2": ["third_above"], "verse 1": []}}, None) == \
        {"parts": {"chorus 2": ["third_above"]}, "voices": {"third_above": {"level_db": -8.0, "pan": -40}}}
    for bad in ({"parts": {"chorus": ["double"]}}, {"parts": {"chorus 0": ["double"]}}, {"parts": {"chorus! 1": ["double"]}}):
        with pytest.raises(ValueError):
            vh.clean_pending(bad, None)
    assert vh.numbered(["verse", "chorus", "Verse 2", "chorus", "bridge"]) == \
        ["verse 1", "chorus 1", "verse 2", "chorus 2", "bridge 1"]
    # By kind, as takes were asked for before, still taken.
    assert vh.clean_pending({"kinds": {"Chorus 2": ["third_above"], "verse": []}}, None) == \
        {"kinds": {"chorus": ["third_above"]}, "voices": {"third_above": {"level_db": -8.0, "pan": -40}}}
    assert vh.clean_pending({"sections": {"1": ["double"]}, "sung_by": "yue2"}, ABC)["sung_by"] == "yue2"
    for bad in ({"kinds": {"chorus!": ["double"]}}, {"kinds": {"chorus": ["choir"]}},
                {"sections": {"7": ["double"]}}, {"sections": {"0": ["double"]}, "sung_by": "someone"}):
        with pytest.raises(ValueError):
            vh.clean_pending(bad, ABC)
    # Every section of a kind asked for, as the plan names them; the kinds the plan has none of are said.
    two_choruses = ABC + "%chorus\nC D E F|\n%bridge\nG A B c|\n"
    resolved, missing = vh.resolve({"kinds": {"chorus": ["double"], "middle": ["third_above"]},
                                    "voices": {"double": {"level_db": -9.0, "pan": 20}, "third_above": {"level_db": -7.0, "pan": -40}}},
                                   two_choruses)
    assert resolved == {"sections": {"1": ["double"], "2": ["double"]}, "voices": {"double": {"level_db": -9.0, "pan": 20}}}
    assert missing == ["middle"]
    assert vh.resolve({"kinds": {"middle": ["double"]}, "voices": {}}, two_choruses) == (None, ["middle"])
    # By section of the words: the plan's second chorus, and only that; a third the plan did not write is said.
    resolved, missing = vh.resolve({"parts": {"chorus 2": ["double"], "chorus 3": ["third_above"]},
                                    "voices": {"double": {"level_db": -9.0, "pan": 20}, "third_above": {"level_db": -8.0, "pan": -40}}},
                                   two_choruses)
    assert resolved == {"sections": {"2": ["double"]}, "voices": {"double": {"level_db": -9.0, "pan": 20}}}
    assert missing == ["chorus 3"]
    # The lead and its double spread in the second chorus of the words: in the plan's second chorus.
    pending = vh.clean_pending({"parts": {"chorus 2": ["double"], "verse 1": ["third_above"]},
                                "spread": {"chorus 2": 70, "verse 1": 40}}, None)
    assert pending["spread"] == {"chorus 2": 70}
    assert vh.resolve(pending, two_choruses)[0]["spread"] == {"2": 70}


def test_a_new_take_carries_its_harmony_to_the_render(client):
    song = client.post("/api/songs", json={"title": "S", "style": "rock", "lyrics": "[verse]\nla la\n[chorus]\nla la",
                                           "vocal_harmony": {"parts": {"chorus 1": ["third_above"]}}}).json()
    stored = json.loads(one("SELECT vocal_harmony FROM takes WHERE id = ?", (song["id"],))["vocal_harmony"])
    assert stored["parts"] == {"chorus 1": ["third_above"]}
    assert client.post("/api/songs", json={"title": "S", "style": "rock", "lyrics": "[verse]\nla",
                                           "vocal_harmony": {"parts": {"chorus 1": ["choir"]}}}).status_code == 400
    # A planned take: Render this score says what to add ({} for none) and keeps it otherwise.
    planned = make_take(status="planned", abc=ABC)
    url = f"/api/takes/{planned['id']}/render"
    assert client.post(url, json={"vocal_harmony": {"sections": {"1": ["double"]}}}).status_code == 200
    assert json.loads(one("SELECT vocal_harmony FROM takes WHERE id = ?", (planned["id"],))["vocal_harmony"])["sections"] == {"1": ["double"]}
    execute("UPDATE takes SET status = 'planned' WHERE id = ?", (planned["id"],))
    assert client.post(url, json={}).status_code == 200
    assert one("SELECT vocal_harmony FROM takes WHERE id = ?", (planned["id"],))["vocal_harmony"]
    execute("UPDATE takes SET status = 'planned' WHERE id = ?", (planned["id"],))
    assert client.post(url, json={"vocal_harmony": {}}).status_code == 200
    assert one("SELECT vocal_harmony FROM takes WHERE id = ?", (planned["id"],))["vocal_harmony"] is None


def rendered(monkeypatch, tmp_path, voice=None, **fields):
    """A render job run to its end with a fake engine whose audio is the sung test tune (all voice), and a fake
    separator that hands the audio back as its vocal."""
    from test_jobs import FakeEngine, render_history, use
    sung_audio = tmp_path / "engine" / "yeufonic" / "take_00001_.flac"
    sung_audio.parent.mkdir(parents=True)
    tune = 0.5 * sung(NOTES * 4, seconds=0.4, gap=0.1)
    vh.write_audio(sung_audio, np.stack([tune, tune], axis=1), RATE)
    separated = []

    async def separate(src, dest_dir, model, wanted, fmt, on_progress=None, work_root=None):
        separated.append(Path(src).name)
        dest_dir.mkdir(parents=True, exist_ok=True)
        shutil.copy(src, dest_dir / "vocals.flac")
        return {"stems": {"vocals": str(dest_dir / "vocals.flac")}, "model": model, "format": fmt, "seconds": 0}
    monkeypatch.setattr(jobs, "separate_stems", separate)
    monkeypatch.setattr(jobs, "art_for_new_take", lambda take_id: None)
    if voice:
        monkeypatch.setattr(jobs, "_sing_in_voice", voice)
    take = make_take(status="queued", abc=ABC, lyrics="[verse]\nla\n[chorus]\nla", **fields)
    use(monkeypatch, FakeEngine([render_history()], audio=sung_audio))
    asyncio.run(jobs.run_job("render", take["id"]))
    return one("SELECT * FROM takes WHERE id = ?", (take["id"],)), separated, tune


def test_harmony_asked_for_is_added_as_the_take_is_rendered(client, monkeypatch, tmp_path):
    asked = {"parts": {"chorus 1": ["third_above"], "bridge 1": ["double"]}, "voices": {"third_above": {"level_db": 0, "pan": -100}}}
    take, separated, tune = rendered(monkeypatch, tmp_path, vocal_harmony=json.dumps(asked))
    assert take["status"] == "done", take["error"]
    audio = vh.read_audio(Path(take["audio_path"]), RATE)
    parts = Path(take["audio_path"]).parent / "harmony"
    dry = vh.read_audio(parts / "dry.flac", RATE)                 # the take as rendered, kept
    added = audio - dry
    lead = vh.section_lead(ABC)
    assert np.sqrt(np.mean(added[:int((8.0 - lead - 0.5) * RATE)] ** 2)) < 0.01       # nothing on the verse
    assert np.sqrt(np.mean(added[int((8.0 - lead + 1.6) * RATE):int(15 * RATE), 0] ** 2)) > 0.03
    assert np.sqrt(np.mean(added[:, 1] ** 2)) < 0.01                                    # hard left, as asked
    assert json.loads(take["vocal_harmony"])["sections"] == {"1": ["third_above"]}    # what the plan made of it
    assert "no bridge 1" in take["vocal_harmony_note"]
    assert separated == ["dry.flac"]
    # Another harmony made from it starts from the take as rendered, not from the one with harmony.
    src = jobs.harmony_source(take)
    assert src["dry"] == parts / "dry.flac" and src["fresh"]


def test_a_recorded_voice_take_can_have_its_harmony_sung_by_yue2(client, monkeypatch, tmp_path):
    async def voice(take_id, record, dest):          # the recorded voice: the same tune, quieter, in a new file
        sung_again = vh.read_audio(dest, RATE) * 0.5
        out = dest.with_name("sung.flac")
        vh.write_audio(out, sung_again, RATE)
        out.replace(dest)
    asked = {"sections": {"1": ["double"]}, "sung_by": "yue2"}
    take, separated, tune = rendered(monkeypatch, tmp_path, voice=voice, voice_id="v1", vocal_harmony=json.dumps(asked))
    assert take["status"] == "done", take["error"]
    assert not take["vocal_harmony_note"], take["vocal_harmony_note"]
    parts = Path(take["audio_path"]).parent / "harmony"
    assert (parts / "yue2.flac").is_file() and separated == ["yue2.flac"]
    # The render as YuE2 sang it is louder than the recorded voice's: the harmony is YuE2's.
    yue2 = vh.read_audio(parts / "vocal-yue2.flac", RATE)
    dry = vh.read_audio(parts / "dry.flac", RATE)
    assert np.sqrt(np.mean(yue2 ** 2)) > 1.8 * np.sqrt(np.mean(dry ** 2))
    # Without a kept render, a harmony in YuE2's voice is refused up front.
    plain = heard_take()
    refused = client.post(f"/api/takes/{plain['id']}/vocal-harmony", json={"sections": {"1": ["double"]}, "sung_by": "yue2"})
    assert refused.status_code == 400 and "YuE2" in refused.json()["detail"]


def test_a_recorded_voice_take_harmonises_the_vocal_the_voice_sang_without_separating(client, monkeypatch, tmp_path):
    async def voice(take_id, record, dest):          # the recorded voice: the same tune, quieter, its vocal kept
        sung_again = vh.read_audio(dest, RATE) * 0.5
        out = dest.with_name("sung.flac")
        vh.write_audio(out, sung_again, RATE)
        out.replace(dest)
        kept = tmp_path / "sung-vocal.flac"
        vh.write_audio(kept, sung_again, RATE)
        jobs.keep_voice_vocal(kept, jobs.harmony_parts(dest), {"size": dest.stat().st_size, "mtime": int(dest.stat().st_mtime)},
                              move=True)
    take, separated, _ = rendered(monkeypatch, tmp_path, voice=voice, voice_id="v1",
                                  vocal_harmony=json.dumps({"sections": {"1": ["double"]}}))
    assert take["status"] == "done", take["error"]
    assert separated == []                                     # the voice's own vocal, not one separated from the mix
    src = jobs.harmony_source(take)
    assert src["fresh"] and src["vocal"] == Path(take["audio_path"]).parent / "harmony" / "vocal.flac"


def test_a_vocal_separated_by_the_rougher_separator_is_separated_again(client, monkeypatch, tmp_path):
    take = heard_take()
    src = jobs.harmony_source(take)
    src["parts"].mkdir(parents=True, exist_ok=True)
    shutil.copy(src["dry"], src["vocal"])
    src["stamp"].write_text(json.dumps(src["key"]))                    # as stamps were written before
    assert not jobs.harmony_source(take)["fresh"]
    src["stamp"].write_text(json.dumps({**src["key"], "from": jobs.HARMONY_STEM_MODEL}))
    assert jobs.harmony_source(take)["fresh"]
    # The voice's own vocal kept beside the take (VOICE_KEEP_PARTS) is taken up in its place, at once.
    kept = Path(take["audio_path"]).parent / "voice" / "vocal.flac"
    kept.parent.mkdir()
    shutil.copy(src["dry"], kept)
    now = jobs.harmony_source(take)
    assert now["fresh"] and now["vocal"].samefile(kept)
    assert json.loads(now["stamp"].read_text())["from"] == "voice"


def test_new_words_carry_the_harmony_asked_for(client):
    take = make_take(status="planned", abc=ABC)
    made = client.post(f"/api/takes/{take['id']}/words", json={"lyrics": "[verse]\nnew words",
                                                               "vocal_harmony": {"sections": {"1": ["octave_below"]}}}).json()
    stored = json.loads(one("SELECT vocal_harmony FROM takes WHERE id = ?", (made["id"],))["vocal_harmony"])
    assert stored["sections"] == {"1": ["octave_below"]}


def test_the_page_sends_the_harmony_with_a_take_still_to_be_rendered():
    app_js = (Path(__file__).parent.parent / "app" / "static" / "app.js").read_text(encoding="utf-8")
    assert "vocal_harmony: vocalHarmonyWanted()," in app_js                     # a new song
    assert "vocal_harmony: karaoke ? null : vocalHarmonyWanted()," in app_js    # a new cover (omitted for karaoke)
    assert "if (harmony !== undefined) { data.vocal_harmony = harmony; }" in app_js   # Render this score


def test_how_many_voices_a_section_may_have_is_a_setting(client):
    take = make_take(status="planned", abc=ABC)
    four = {"sections": {"0": ["third_above", "third_below", "fifth_above", "double"]}}
    url = f"/api/takes/{take['id']}/render"
    refused = client.post(url, json={"vocal_harmony": four})
    assert refused.status_code == 400 and "up to 3" in refused.json()["detail"]
    assert client.put("/api/settings", json={"key": "harmony.max_voices", "value": "6"}).status_code == 200
    assert client.post(url, json={"vocal_harmony": four}).status_code == 200
    assert client.put("/api/settings", json={"key": "harmony.max_voices", "value": "7"}).status_code == 400
    # Every stack size has its own spread, each voice set apart from the others.
    for size in range(1, len(vh.VOICES) + 1):
        assert len(set(vh.SPREAD[size])) == size


LYRICS = "[verse]\nPaper on the water\n[chorus]\nSail away"
MIX = {"third_above": {"level_db": -6.0, "pan": -55}}


def test_a_take_file_keeps_the_harmony_by_section_of_the_words(client):
    take = heard_take(lyrics=LYRICS)
    made = client.post(f"/api/takes/{take['id']}/vocal-harmony",
                       json={"sections": {"1": ["third_above"]}, "voices": MIX}).json()
    data = client.get(f"/api/takes/{made['id']}/recipe").json()
    assert data["take"]["vocal_harmony"] == {"parts": {"chorus 1": ["third_above"]}, "voices": MIX}
    got = client.post("/api/takes/import", json={"recipe": data})
    assert got.status_code == 200, got.text
    row = one("SELECT * FROM takes WHERE id = ?", (got.json()["id"],))
    # Imported without its audio: on its score's sections, added as it is rendered.
    assert row["status"] == "planned" and row["vocal_harmony_from"] is None
    assert json.loads(row["vocal_harmony"]) == {"sections": {"1": ["third_above"]}, "voices": MIX}
    # A score without that section keeps it by section of the words, for the plan written for it.
    other = {**data, "take": {**data["take"], "score": ABC.replace("%chorus", "%bridge")}}
    row = one("SELECT vocal_harmony FROM takes WHERE id = ?",
              (client.post("/api/takes/import", json={"recipe": other}).json()["id"],))
    assert json.loads(row["vocal_harmony"]) == {"parts": {"chorus 1": ["third_above"]}, "voices": MIX}
    bad = {**data, "take": {**data["take"], "vocal_harmony": {"parts": {"chorus 1": ["a choir"]}}}}
    refused = client.post("/api/takes/import", json={"recipe": bad})
    assert refused.status_code == 400 and "a choir" in refused.json()["detail"]
    # A take without harmony says nothing of it.
    assert "vocal_harmony" not in client.get(f"/api/takes/{take['id']}/recipe").json()["take"]


def test_a_take_whose_harmony_is_in_its_audio_is_rendered_again_for_another(client, monkeypatch):
    monkeypatch.setitem(jobs.ENGINE.options, "checkpoints", ["yue2_3b_bf16.safetensors"])
    monkeypatch.setattr(jobs.ENGINE, "options_loaded", True)
    # Imported with its audio: its harmony is asked for, and nothing from before it is kept.
    take = heard_take(lyrics=LYRICS, vocal_harmony=json.dumps({"sections": {"1": ["double"]}}))
    made = client.post(f"/api/takes/{take['id']}/vocal-harmony",
                       json={"sections": {"1": ["third_above"]}, "voices": MIX}).json()
    assert made["rendered"] is True
    row = one("SELECT * FROM takes WHERE id = ?", (made["id"],))
    assert row["status"] == "queued" and row["vocal_harmony_from"] is None and row["parent_id"] is None
    assert json.loads(row["vocal_harmony"]) == {"sections": {"1": ["third_above"]}, "voices": MIX}
    assert row["seed"] == take["seed"]
    assert jobs.STEM_QUEUE.empty()
    assert any(item.get("kind") == "render" and item.get("id") == made["id"] for item in list(jobs.QUEUE._queue))
    heard = client.post(f"/api/takes/{take['id']}/vocal-harmony/audition",
                        json={"sections": {"1": ["third_above"]}, "section": "1"})
    assert heard.status_code == 400 and "in its audio" in heard.json()["detail"]


def mcp_call(client, tool, **arguments):
    from app.db import set_setting
    set_setting("mcp.enabled", "on")
    reply = client.post("/mcp", json={"jsonrpc": "2.0", "id": 1, "method": "tools/call",
                                      "params": {"name": tool, "arguments": arguments}}).json()["result"]
    text = reply["content"][0]["text"]
    return reply["isError"], (text if reply["isError"] else json.loads(text))


def test_an_agent_names_sections_as_the_words_do(client, monkeypatch):
    monkeypatch.setitem(jobs.ENGINE.options, "checkpoints", ["yue2_3b_bf16.safetensors"])
    monkeypatch.setattr(jobs.ENGINE, "options_loaded", True)
    words = "[Verse]\nOne\n[Chorus]\nTwo\n[Verse]\nThree\n[Chorus]\nFour"
    error, made = mcp_call(client, "make_song", style="folk", lyrics=words, vocal_harmony={
        "sections": {"chorus": ["third above"], "chorus 2": ["third_above", "double"], "verse 2": "octave_below"},
        "voices": {"double": {"level_db": -12, "pan": 10}}})
    assert not error, made
    row = one("SELECT vocal_harmony FROM takes WHERE id = ?", (made["id"],))
    assert json.loads(row["vocal_harmony"]) == {
        "parts": {"chorus 1": ["third_above"], "chorus 2": ["third_above", "double"], "verse 2": ["octave_below"]},
        "voices": {"third_above": {"level_db": -8.0, "pan": -40}, "double": {"level_db": -12.0, "pan": 10},
                   "octave_below": {"level_db": -10.0, "pan": 0}}}
    error, said = mcp_call(client, "make_song", style="folk", lyrics=words, vocal_harmony={"sections": {"bridge": ["double"]}})
    assert error and "verse 1, chorus 1, verse 2, chorus 2" in said


def test_an_agent_adds_harmony_to_a_finished_take(client):
    take = heard_take(lyrics=LYRICS)
    error, seen = mcp_call(client, "get_take", take_id=take["id"])
    assert not error and seen["sections"] == ["verse 1", "chorus 1"] and "vocal_harmony" not in seen
    error, made = mcp_call(client, "add_vocal_harmony", take_id=take["id"][:6],
                           sections={"chorus": ["third_above"]}, voices=MIX)
    assert not error, made
    row = one("SELECT * FROM takes WHERE id = ?", (made["id"],))
    assert row["vocal_harmony_from"] == take["id"] and row["parent_id"] is None
    assert json.loads(row["vocal_harmony"]) == {"sections": {"1": ["third_above"]}, "voices": MIX}
    error, seen = mcp_call(client, "get_take", take_id=made["id"])
    assert seen["vocal_harmony"] == {"sections": {"chorus 1": ["third_above"]}, "voices": MIX}
    assert seen["harmony_made_from"] == take["id"]
    error, said = mcp_call(client, "add_vocal_harmony", take_id=take["id"], sections={"bridge": ["double"]})
    assert error and "verse 1, chorus 1" in said


def test_the_log_says_which_shifter_harmony_uses(monkeypatch, caplog):
    caplog.set_level("INFO", logger="yue2.vocalharmony")
    monkeypatch.setattr(vh, "_stream", object())
    monkeypatch.setattr(vh, "_stream_from", "/lib/libsignalsmith_stream.so")
    vh.log_shifter()
    assert "streaming Signalsmith shifter (/lib/libsignalsmith_stream.so)" in caplog.text
    caplog.clear()
    monkeypatch.setattr(vh, "_stream", None)
    monkeypatch.setattr(vh, "_stretch", object())
    monkeypatch.setattr(vh, "_stream_from", "")
    vh.log_shifter()
    assert [r.levelname for r in caplog.records] == ["WARNING"] and "python-stretch" in caplog.text


def test_replan_and_rearrange_carry_vocal_harmony_from_an_edited_take(client):
    take = heard_take(lyrics=LYRICS, vocal_harmony=json.dumps({"sections": {"1": ["third_above"]}, "voices": MIX}))
    # Replanning a finished take makes a new take beside it and stores the carried-over parts.
    replanned = client.post(f"/api/takes/{take['id']}/replan", json={
        "vocal_harmony": {"parts": {"chorus 1": ["third_above"]}, "voices": MIX, "lead_db": -1.5},
    })
    assert replanned.status_code == 200, replanned.text
    new_plan = one("SELECT * FROM takes WHERE id = ?", (replanned.json()["id"],))
    assert new_plan["id"] != take["id"]
    assert new_plan["vocal_harmony_from"] is None
    assert json.loads(new_plan["vocal_harmony"]) == {
        "parts": {"chorus 1": ["third_above"]}, "voices": MIX, "lead_db": -1.5,
    }

    # Invalid harmony on replan is rejected before creating a copy.
    bad = client.post(f"/api/takes/{take['id']}/replan", json={"vocal_harmony": {"parts": {"chorus 1": ["choir"]}}})
    assert bad.status_code == 400

    # Rearranging (Render this score) carries section harmonies onto the new rendered take.
    rearranged = client.post(f"/api/takes/{take['id']}/rearrange", json={
        "abc": ABC,
        "vocal_harmony": {"sections": {"1": ["third_above", "double"]}, "spread": {"1": 60}, "voices": MIX},
    })
    assert rearranged.status_code == 200, rearranged.text
    new_take = one("SELECT * FROM takes WHERE id = ?", (rearranged.json()["id"],))
    assert new_take["id"] != take["id"]
    stored = json.loads(new_take["vocal_harmony"])
    assert stored["sections"] == {"1": ["third_above", "double"]}
    assert stored["spread"] == {"1": 60}

    # Clearing harmonies ({}) leaves the new take without harmonies.
    cleared = client.post(f"/api/takes/{take['id']}/rearrange", json={"abc": ABC, "vocal_harmony": {}})
    assert cleared.status_code == 200, cleared.text
    assert one("SELECT vocal_harmony FROM takes WHERE id = ?", (cleared.json()["id"],))["vocal_harmony"] is None


def test_double_spread_reaches_full_before_an_early_starting_phrase():
    """When a section's first phrase starts earlier than the score's nominal boundary (kept whole by
    kept_phrases), spread_curves pulls the glide earlier so stereo doubling is at 100% from the first syllable."""
    rate = 1000
    n = 20 * rate
    # Section 1 nominal window starts around ~7.3s in ABC, while the singer begins that line at 6.5s.
    windows = [(0, 0.0, 7.5), (1, 7.5, 20.0)]
    sung = [(1.0, 4.0), (6.6, 9.6), (10.2, 13.0)]
    req = {"sections": {"1": ["double"]}, "spread": {"1": 100}}
    dbl, lead_in, apart = vh.spread_curves(ABC, req, n, rate, sung=sung, windows=windows)
    # Already at 100% by the very start of the early phrase (6.6s), and 0% during the earlier phrase (4.0s).
    assert apart[int(4.0 * rate)] == 0.0
    assert dbl[int(6.6 * rate)] >= 0.99
    assert lead_in[int(6.6 * rate)] >= 0.99
    assert apart[int(6.6 * rate)] >= 0.99


def test_wanted_spans_uses_snapped_section_windows():
    """Snapped windows (aligned to where each lyric section is actually sung) take precedence over
    the score's nominal clock in wanted_spans."""
    windows = [(0, 0.0, 5.2), (1, 5.2, 12.4)]
    spans = vh.wanted_spans(ABC, {"1": ["third_above", "double"]}, 14.0, windows=windows)
    assert spans == [(5.2, 15.0, ["third_above", "double"])]


def test_audition_window_stops_before_next_section_singing(tmp_path):
    """Auditioning a section keeps its tail out of the next section's singing when there is a pause between them."""
    # Section 0 sings 1.0..4.0 s, silence 4.0..5.8 s, Section 1 sings 5.8..9.0 s
    total = int(10.0 * RATE)
    voc = np.zeros(total, np.float32)
    p0 = 0.5 * sung(NOTES[:6], seconds=0.5, gap=0.0)
    p1 = 0.5 * sung(NOTES[:6], seconds=0.5, gap=0.0)
    voc[int(1.0 * RATE):int(1.0 * RATE) + len(p0)] = p0
    voc[int(5.8 * RATE):int(5.8 * RATE) + len(p1)] = p1
    vh.write_audio(tmp_path / "vocal.flac", np.stack([voc, voc], axis=1), RATE)
    vh.write_audio(tmp_path / "dry.flac", np.zeros((total, 2), np.float32), RATE)
    windows = [(0, 0.0, 5.0), (1, 5.0, 10.0)]
    req = vh.clean_request({"sections": {"0": ["third_above"], "1": ["double"]}}, 2)

    _, first0, last0 = vh._audition_window(tmp_path / "dry.flac", tmp_path / "vocal.flac", ABC, req, "0", RATE, windows=windows)
    assert last0 * vh.HOP < 5.8

    _, first1, last1 = vh._audition_window(tmp_path / "dry.flac", tmp_path / "vocal.flac", ABC, req, "1", RATE, windows=windows)
    assert first1 * vh.HOP > 4.0

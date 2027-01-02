"""Written harmony: notes a person writes in the piano roll's Harmony lane, sung by retuned copies of the take's lead.

The lane is kept in the score as voices of their own, `V: Harmony`, `V: Harmony2` and `V: Harmony3` (one line of
notes each, so a held note under a moving one keeps its length), and never goes to the engine (`without`).

A render does not keep to the score's clock: the sung song runs ahead of it or behind it by up to a few seconds, by a
different amount in each take, and drifts a little within a section.  So each written note is placed by the sung
notes around it (`place`): every section of the score is moved by the offset that best lines its Vocal notes up with
the pitch that was sung, each phrase of the Vocal line is moved again by a little (rigid within it, never stretched),
and a written note takes the offset of the phrase it falls in.  Its ends then move to where the sung pitch changes,
when that is close.  A copy of the lead is retuned to the written pitch, note by note, keeping the singer's own
vibrato and slides, and it is heard only while the lead is singing: the words and rhythm are the lead's.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

import numpy as np

HOP = 0.01                                  # the pitch track's frame, seconds (vocalharmony.HOP)
VOICE_LINE = re.compile(r"^V:\s*(\S+)")
WRITTEN = re.compile(r"^Harmony\d*$")       # the lane's voices: Harmony, Harmony2, Harmony3
MOST_VOICES = 3
SECTION_MARK = re.compile(r"^%[ \t]*([A-Za-z][\w -]*?)[ \t]*$")     # as vocalharmony.SECTION_MARK
SECTION_SEARCH = 3.0          # how far a section may be from the score's clock, seconds either way
SECTION_STEP = 0.05
PHRASE_SEARCH = 0.6           # how far a phrase may be from its section, seconds either way
PHRASE_STEP = 0.03
SNAP = 0.15                   # a written note's end moves to a sung pitch change this close, seconds
SHORTEST = 0.12               # notes shorter than this do not count in lining the score up
MOST_MOVE = 12.0              # a written note further than this from what is sung there is not sung, semitones

STEP = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}
KEYS = {"C": 0, "G": 1, "D": 2, "A": 3, "E": 4, "B": 5, "F#": 6, "C#": 7, "F": -1, "Bb": -2, "Eb": -3, "Ab": -4,
        "Db": -5, "Gb": -6, "Cb": -7}
MODES = {"": 0, "maj": 0, "ion": 0, "m": -3, "min": -3, "aeo": -3, "dor": -2, "mix": -1, "lyd": 1, "phr": -4,
         "loc": -5}
TOKEN = re.compile(r'"[^"]*"|([zZx])(\d*)|\[([A-Ga-g,=_^\'\d\s]+)\](\d*)(-?)|([_^=]*)([A-Ga-g])([,\']*)(\d*)(-?)'
                   r'|(\|)|\[K:\s*([^\]]+)\]')
CHORD_NOTE = re.compile(r"([_^=]*)([A-Ga-g])([,']*)(\d*)")


def key_accidentals(key: str) -> dict[str, int]:
    """The sharps (1) and flats (-1) of a key, by letter: "Eb" has B, E and A flat, "Dm" B flat."""
    found = re.match(r"\s*([A-Ga-g])([#b]?)\s*([A-Za-z]*)", key or "")
    if not found:
        return {}
    mode = found.group(3).lower()
    fifths = KEYS.get(found.group(1).upper() + found.group(2), 0) + MODES.get("m" if mode == "m" else mode[:3], 0)
    out = {}
    for letter in "FCGDAEB"[:max(0, fifths)]:
        out[letter] = 1
    for letter in "BEADGCF"[:max(0, -fifths)]:
        out[letter] = -1
    return out


def _pitch(acc: str, letter: str, octs: str, keyacc: dict, baracc: dict) -> int:
    up = letter.upper()
    if acc:
        baracc[up] = {"^": 1, "^^": 2, "_": -1, "__": -2, "=": 0}.get(acc, 0)
    semis = baracc.get(up, keyacc.get(up, 0))
    midi = 60 + STEP[up] + semis + (12 if letter.islower() else 0)
    return midi + 12 * octs.count("'") - 12 * octs.count(",")


@dataclass
class Score:
    """A score read as the piano roll reads it: every bar `ticks_per_bar` long, each voice's notes by tick."""
    ticks_per_bar: int = 16
    seconds_per_tick: float = 0.125
    beat: float = 0.5                                       # seconds
    notes: list[dict] = field(default_factory=list)       # voice, start, length (ticks), pitch
    sections: list[tuple[int, str]] = field(default_factory=list)    # (bar, name), the marks vocalharmony counts

    def seconds(self, tick: float) -> float:
        return tick * self.seconds_per_tick

    def of(self, voice: str) -> list[dict]:
        return [n for n in self.notes if n["voice"] == voice]

    def written(self) -> list[dict]:
        return [n for n in self.notes if WRITTEN.match(n["voice"])]


def read(abc: str | None) -> Score:
    """The score's notes, voice by voice, with ties joined, as the piano roll lays them out (pianoroll.js parseAbc)."""
    text = abc or ""
    unit, num, den, bpm = 16, 4, 4, 120.0
    found = re.search(r"^L:\s*1/(\d+)", text, re.M)
    if found:
        unit = int(found.group(1))
    found = re.search(r"^M:\s*(\d+)/(\d+)", text, re.M)
    if found:
        num, den = int(found.group(1)), int(found.group(2))
    elif re.search(r"^M:\s*C\|", text, re.M):
        num, den = 2, 2
    found = re.search(r"^Q:\s*(?:(\d+)/(\d+)\s*=\s*)?(\d+(?:\.\d+)?)", text, re.M)
    if found:
        bpm = float(found.group(3)) * ((int(found.group(1)) * 4 / int(found.group(2))) if found.group(1) else 1)
    key = re.search(r"^K:\s*(.+)$", text, re.M)
    score = Score(ticks_per_bar=max(1, round(num * unit / den)), seconds_per_tick=(60.0 / max(1.0, bpm)) * 4 / unit,
                  beat=60.0 / max(1.0, bpm))
    keyacc_all = key_accidentals(key.group(1) if key else "C")
    voice = "Vocal"
    bar: dict[str, int] = {}
    keyacc: dict[str, dict] = {}
    raw_notes = []
    header = True
    for line in (raw.strip() for raw in text.split("\n")):
        if not line:
            continue
        if line.startswith("%"):
            header = False
            mark = SECTION_MARK.match(line)
            if mark:
                score.sections.append((bar.get("Vocal", 0), mark.group(1).strip().lower()))
            continue
        voice_line = VOICE_LINE.match(line)
        if voice_line:
            voice = voice_line.group(1)
            bar.setdefault(voice, 0)
            continue
        if re.match(r"^[A-Za-z]:", line):
            if line.startswith("K:") and not header:
                keyacc[voice] = key_accidentals(line[2:])
            if line.startswith("K:"):
                header = False
            continue
        header = False
        bar.setdefault(voice, 0)
        tick, baracc, after_rest_bar = 0, {}, False
        accs = keyacc.get(voice, keyacc_all)
        for token in TOKEN.finditer(line):
            rest, rest_n, chord, chord_n, chord_tie, acc, letter, octs, dur, tie, barline, inline_key = token.groups()
            if rest:
                if rest == "Z":
                    bar[voice] += int(rest_n or 1)
                    tick, after_rest_bar = 0, True
                else:
                    tick += int(rest_n or 1)
                    after_rest_bar = False
            elif chord is not None:
                length = int(chord_n or 1)
                for part in CHORD_NOTE.finditer(chord):
                    if not part.group(2):
                        continue
                    raw_notes.append({"voice": voice, "start": bar[voice] * score.ticks_per_bar + tick,
                                      "length": int(part.group(4)) if part.group(4) else length,
                                      "pitch": _pitch(part.group(1), part.group(2), part.group(3), accs, baracc),
                                      "tie": bool(chord_tie)})
                tick += length
                after_rest_bar = False
            elif letter:
                length = int(dur or 1)
                raw_notes.append({"voice": voice, "start": bar[voice] * score.ticks_per_bar + tick, "length": length,
                                  "pitch": _pitch(acc, letter, octs, accs, baracc), "tie": bool(tie)})
                tick += length
                after_rest_bar = False
            elif barline:
                if not after_rest_bar:
                    bar[voice] += 1
                tick, baracc, after_rest_bar = 0, {}, False
            elif inline_key:
                accs = keyacc[voice] = key_accidentals(inline_key)
    raw_notes.sort(key=lambda n: (n["voice"], n["start"], n["pitch"]))
    for note in raw_notes:
        last = next((n for n in reversed(score.notes) if n["voice"] == note["voice"] and n["pitch"] == note["pitch"]
                     and n.get("tie") and n["start"] + n["length"] == note["start"]), None)
        if last is not None:
            last["length"] += note["length"]
            last["tie"] = note["tie"]
            continue
        score.notes.append(dict(note))
    for note in score.notes:
        note.pop("tie", None)
    return score


def has_written(abc: str | None) -> bool:
    """Whether the score's Harmony lane has any notes."""
    if not abc or not re.search(r"^V:\s*Harmony\d*\b", abc, re.M):
        return False
    return bool(read(abc).written())


def without(abc: str | None) -> str:
    """The score without its Harmony lane: what the engine is given, and what two scores are compared by.  The lane
    runs from its V: line to the next V: line or section mark."""
    out, skip = [], False
    for raw in (abc or "").split("\n"):
        line = raw.strip()
        voice = VOICE_LINE.match(line)
        if voice:
            skip = bool(WRITTEN.match(voice.group(1)))
        elif line.startswith("%"):
            skip = False
        if not skip or not line:
            out.append(raw)
    return "\n".join(out)


def same_but_written(a: str | None, b: str | None) -> bool:
    """Whether two scores differ only in their Harmony lane (spacing aside)."""
    def norm(text: str) -> str:
        return "\n".join(re.sub(r"\s+", "", line) for line in without(text).split("\n") if line.strip())
    return norm(a or "") == norm(b or "")


def section_of(score: Score, tick: int) -> int:
    """The index of the section a tick is in (-1 before the first mark, or for a score with none)."""
    index = -1
    for k, (bar, _) in enumerate(score.sections):
        if bar * score.ticks_per_bar <= tick:
            index = k
    return index


def written_sections(abc: str | None) -> set[int]:
    """The sections (by index, as vocalharmony.section_spans counts them) that have notes in the Harmony lane."""
    score = read(abc)
    return {section_of(score, n["start"]) for n in score.written()}


# ------------------------------------------------------------------- placing
def _matched(notes: list[tuple[float, float, int]], shift: float, midi: np.ndarray) -> float:
    """How well the notes, moved by `shift` seconds, are sung at their pitch: the share of their time the pitch sung
    is within a semitone of the written one (an octave either way is the same), over all the notes."""
    on = total = 0
    for start, end, pitch in notes:
        if end - start < SHORTEST:
            continue
        lo, hi = int(round((start + shift) / HOP)), int(round((end + shift) / HOP))
        if hi <= 0 or lo >= len(midi):
            continue
        seg = midi[max(0, lo):hi]
        total += hi - lo
        on += int(np.sum(np.abs((seg[~np.isnan(seg)] - pitch + 6) % 12 - 6) <= 1.0))
    return on / total if total else 0.0


def _best(notes, around: float, search: float, step: float, midi: np.ndarray) -> tuple[float, float]:
    """The shift within `search` of `around` that lines the notes up best.  Where a run of shifts do equally well
    (a sung note shorter than its written one fits anywhere in it), the middle of the run nearest `around`."""
    shifts = np.arange(around - search, around + search + step / 2, step)
    scores = np.array([_matched(notes, float(shift), midi) for shift in shifts])
    top = float(scores.max()) if len(scores) else 0.0
    if top <= 0:
        return around, 0.0
    good = np.flatnonzero(scores >= top - 0.02)
    runs = np.split(good, np.flatnonzero(np.diff(good) > 1) + 1)
    best = min(runs, key=lambda run: min(abs(shifts[run] - around)))
    return float(shifts[best].mean()), top


def sung_changes(midi: np.ndarray) -> np.ndarray:
    """Where a sung note starts, in seconds: the voice coming in, or the pitch stepping a semitone or more and
    holding for 80 ms."""
    out = []
    last = None
    for i, value in enumerate(midi):
        if np.isnan(value):
            last = None
            continue
        if last is None:
            out.append(i)
            last = value
            continue
        ahead = midi[i:i + 8]
        if abs(value - last) >= 1.0 and not np.isnan(ahead).any() and np.all(np.abs(ahead - value) < 0.7):
            out.append(i)
            last = value
        elif abs(value - last) < 1.0:
            last = 0.9 * last + 0.1 * value
    return np.array(out, float) * HOP


def lines(notes: list[dict]) -> list[tuple[dict, int]]:
    """Each written note with the line it is sung in: the first line takes every note it can (one starting after its
    last ends, the highest of notes starting together), the next line the rest, and so on, whatever V: line of the
    lane the note was written in (as the piano roll writes them, pianoroll.js harmonyLines).  A note written twice
    is sung once."""
    ends: list[int] = []
    out = []
    kept: dict[tuple[int, int], dict] = {}          # two notes at one pitch and time are one note, the longer
    for note in notes:
        have = kept.setdefault((note["start"], note["pitch"]), note)
        if have is not note and note["length"] > have["length"]:
            kept[(note["start"], note["pitch"])] = note
    for note in sorted(kept.values(), key=lambda n: (n["start"], -n["pitch"])):
        line = 0
        while line < len(ends) and ends[line] > note["start"]:
            line += 1
        if line == len(ends):
            ends.append(0)
        ends[line] = note["start"] + note["length"]
        out.append((note, line))
    return out


def lined_up(score: Score, midi: np.ndarray, lead: float) -> tuple[dict[int, float], list[tuple[float, float, float]]]:
    """How far the sung song is from the score's clock: each section's offset, and each phrase's (score start, score
    end, offset), all in seconds on the score's clock less `lead`.  A phrase is a run of Vocal notes between rests of a
    beat or more."""
    secs = score.seconds
    vocal = sorted(score.of("Vocal"), key=lambda n: n["start"])
    beat = score.beat
    sections: dict[int, float] = {}
    phrases: list[tuple[float, float, float]] = []            # (score start, score end, offset)
    by_section: dict[int, list[dict]] = {}
    for note in vocal:
        by_section.setdefault(section_of(score, note["start"]), []).append(note)
    for index, notes in by_section.items():
        timed = [(secs(n["start"]) - lead, secs(n["start"] + n["length"]) - lead, n["pitch"]) for n in notes]
        sections[index], _ = _best(timed, 0.0, SECTION_SEARCH, SECTION_STEP, midi)
        group: list[tuple[float, float, int]] = []
        for k, item in enumerate(timed):
            if group and item[0] - group[-1][1] >= beat * 0.99:
                shift, _ = _best(group, sections[index], PHRASE_SEARCH, PHRASE_STEP, midi)
                phrases.append((group[0][0], group[-1][1], shift))
                group = []
            group.append(item)
        if group:
            shift, _ = _best(group, sections[index], PHRASE_SEARCH, PHRASE_STEP, midi)
            phrases.append((group[0][0], group[-1][1], shift))
    return sections, phrases


def shift_at(score: Score, sections: dict[int, float], phrases: list[tuple[float, float, float]], tick: int,
             at: float) -> float:
    """The offset for a moment of the score (`at`, seconds on the score's clock less the lead, at `tick`): its
    phrase's, or the nearest phrase's within a beat, or its section's (the nearest section with sung notes)."""
    beat = score.beat
    inside = [p for p in phrases if p[0] - beat <= at < p[1] + beat]
    if inside:
        return min(inside, key=lambda p: 0 if p[0] <= at < p[1] else min(abs(at - p[0]), abs(at - p[1])))[2]
    here = section_of(score, tick)
    return sections[min(sections, key=lambda k: abs(k - here))] if sections else 0.0


def place(abc: str | None, midi: np.ndarray, lead: float) -> tuple[list[dict], int]:
    """Each written note where it is sung: {voice (0-2), start, end (s), pitch (in the singer's octave)}, and how
    many octaves the singer is from the score.  `midi` is the sung pitch per frame (nan where nothing is sung), `lead`
    how far a render's sections run ahead of the score's clock (vocalharmony.section_lead)."""
    score = read(abc)
    written = score.written()
    if not written:
        return [], 0
    secs = score.seconds
    vocal = sorted(score.of("Vocal"), key=lambda n: n["start"])
    beat = score.beat
    sections, phrases = lined_up(score, midi, lead)
    # The singer's octave against the score's: the Vocal notes as placed.
    gaps = []
    for start, end, shift in phrases:
        for note in vocal:
            a = secs(note["start"]) - lead
            if start <= a < end:
                lo, hi = int((a + shift) / HOP), int((secs(note["start"] + note["length"]) - lead + shift) / HOP)
                seg = midi[max(0, lo):max(0, hi)]
                seg = seg[~np.isnan(seg)]
                if len(seg):
                    gaps.append(float(np.median(seg)) - note["pitch"])
    octaves = int(round(np.median(gaps) / 12)) if gaps else 0
    changes = sung_changes(midi)
    placed = []
    for note, line in lines(written):
        if line >= MOST_VOICES:
            continue
        start, end = secs(note["start"]) - lead, secs(note["start"] + note["length"]) - lead
        shift = shift_at(score, sections, phrases, note["start"], start)
        start, end = max(0.0, start + shift), max(0.0, end + shift)
        if len(changes):
            first, last = (changes[np.argmin(np.abs(changes - at))] for at in (start, end))
            moved = (first if abs(first - start) <= SNAP else start, last if abs(last - end) <= SNAP else end)
            if moved[0] == moved[1]:
                # A short note, both of its ends near the same change: it moves whole, by the nearer of them.
                by = min(first - start, last - end, key=abs)
                moved = (start + by, end + by)
            start, end = moved
        if end - start < HOP * 3:
            continue
        placed.append({"voice": line, "start": start, "end": end,
                       "pitch": note["pitch"] + 12 * octaves})
    return placed, octaves


def shifts(placed: list[dict], voice: int, midi: np.ndarray) -> tuple[np.ndarray, list[tuple[float, float]]]:
    """For one written voice: the semitones each pitch frame is moved by (one amount over each note, so the singer's
    vibrato and slides stay), and the stretches it sings.  A note the singer is more than MOST_MOVE from is left out."""
    shift = np.zeros(len(midi))
    kept = []
    for note in placed:
        if note["voice"] != voice:
            continue
        lo, hi = int(note["start"] / HOP), int(note["end"] / HOP)
        seg = midi[max(0, lo):max(0, hi)]
        seg = seg[~np.isnan(seg)]
        if len(seg) < 3:
            continue
        move = note["pitch"] - float(np.median(seg))
        if abs(move) > MOST_MOVE:
            continue
        shift[max(0, lo):max(0, hi)] = move
        kept.append((note["start"], note["end"]))
    return shift, kept

"""Harmony on chosen words (#91): the words of a score's Vocal line, and where each is sung in the take.

A score carries its words in `w:` lines under the Vocal line, one token for each note of a bar: a syllable ("sud-"
runs on into the next), "_" for a note that holds the syllable before, "*" for a note with none.  A word is its
syllables together, from its first note's start to its last note's end.  It is placed on the singing as the notes of
the piano roll's Harmony lane are (writtenharmony.lined_up): by the offset of the phrase it is sung in.
"""
from __future__ import annotations

import re

import numpy as np

from . import writtenharmony as wh

BAR_TOKEN = re.compile(r'"[^"]*"|([zZx])(\d*)|\[([A-Ga-g,=_^\'\d\s]+)\](\d*)(-?)|([_^=]*)([A-Ga-g])([,\']*)(\d*)(-?)'
                       r'|(\|)|\[K:\s*([^\]]+)\]')


def _vocal_bars(text: str, score: wh.Score) -> list[tuple[list[list[tuple[int, int]]], str | None]]:
    """Each line of the Vocal voice as its bars' notes ((start tick, length) each, a chord as one note), with the
    w: line under it, if any."""
    voice, bar = "Vocal", {}
    out: list[tuple[list[list[tuple[int, int]]], str | None]] = []
    header = True
    for raw in text.split("\n"):
        line = raw.strip()
        if not line:
            continue
        if line.startswith("w:"):
            if voice == "Vocal" and out and out[-1][1] is None:
                out[-1] = (out[-1][0], line[2:])
            continue
        if line.startswith("%"):
            header = False
            continue
        match = wh.VOICE_LINE.match(line)
        if match:
            voice = match.group(1)
            bar.setdefault(voice, 0)
            continue
        if re.match(r"^[A-Za-z]:", line):
            if line.startswith("K:"):
                header = False
            continue
        if header:
            continue
        bar.setdefault(voice, 0)
        bars: list[list[tuple[int, int]]] = [[]]
        tick, after_rest_bar = 0, False
        for token in BAR_TOKEN.finditer(line):
            rest, rest_n, chord, chord_n, _, _, letter, _, dur, _, barline, _ = token.groups()
            if rest:
                if rest == "Z":
                    bar[voice] += int(rest_n or 1)
                    tick, after_rest_bar = 0, True
                else:
                    tick += int(rest_n or 1)
                    after_rest_bar = False
            elif chord is not None or letter:
                length = int((chord_n if chord is not None else dur) or 1)
                bars[-1].append((bar[voice] * score.ticks_per_bar + tick, length))
                tick += length
                after_rest_bar = False
            elif barline:
                if not after_rest_bar:
                    bar[voice] += 1
                    bars.append([])
                tick, after_rest_bar = 0, False
        if bars and not bars[-1]:
            bars.pop()
        if voice == "Vocal":
            out.append((bars, None))
    return out


def words(abc: str | None) -> list[dict]:
    """The score's sung words in order: {section (index, as vocalharmony counts them), index (within the section),
    text, start, end (ticks)}."""
    text = abc or ""
    score = wh.read(text)
    found: list[dict] = []
    open_word: dict | None = None
    for bars, lyric in _vocal_bars(text, score):
        if lyric is None:
            open_word = None
            continue
        for notes, tokens in zip(bars, lyric.split("|")):
            syllables = [t for t in re.split(r"\s+|(?<=-)(?=\S)", tokens.strip()) if t]
            for (start, length), token in zip(notes, syllables):
                if token == "*":
                    continue
                if token == "_":
                    if found:
                        found[-1]["end"] = max(found[-1]["end"], start + length)
                    continue
                piece = token.replace("~", " ")
                if open_word is not None:
                    open_word["text"] += piece.rstrip("-")
                    open_word["end"] = start + length
                else:
                    open_word = {"section": wh.section_of(score, start), "text": piece.rstrip("-"),
                                 "start": start, "end": start + length}
                    found.append(open_word)
                if not piece.endswith("-"):
                    open_word = None
    counts: dict[int, int] = {}
    for word in found:
        word["index"] = counts.get(word["section"], 0)
        counts[word["section"]] = word["index"] + 1
    return found


class Placer:
    """Where moments of the score are sung in the take: the score lined up with the singing once
    (writtenharmony.lined_up), then any tick placed by the offset of the phrase it falls in."""

    def __init__(self, abc: str | None, midi: np.ndarray, lead: float):
        self.score = wh.read(abc)
        self.lead = lead
        self.sections, self.phrases = wh.lined_up(self.score, midi, lead)
        self.changes = wh.sung_changes(midi)

    def at(self, tick: int, of: int | None = None) -> float:
        """Seconds into the take of a tick; `of` is the tick whose phrase decides (the start of the word it ends)."""
        base = self.score.seconds(of if of is not None else tick) - self.lead
        shift = wh.shift_at(self.score, self.sections, self.phrases, of if of is not None else tick, base)
        return max(0.0, self.score.seconds(tick) - self.lead + shift)

    def snap(self, value: float) -> float:
        """To where the sung pitch changes, when that is close."""
        if len(self.changes):
            near = float(self.changes[np.argmin(np.abs(self.changes - value))])
            if abs(near - value) <= wh.SNAP:
                return near
        return value

    def span(self, first: int, last: int) -> tuple[float, float]:
        """Where a run of words (its first and last tick) is sung, its edges snapped."""
        at = self.snap(self.at(first))
        to = self.snap(self.at(last, of=max(first, last - 1)))
        return at, max(at, to)


def placed(abc: str | None, midi: np.ndarray, lead: float) -> list[dict]:
    """words(), each with where it is sung: start and end in seconds of the take."""
    where = Placer(abc, midi, lead)
    return [{**word, "at": where.span(word["start"], word["end"])[0], "to": where.span(word["start"], word["end"])[1]}
            for word in words(abc)]


def with_words(abc: str | None, lyrics: str | None) -> str:
    """The score with its words: its own w: lines, or the lyrics fitted to its Vocal notes as a render fits them."""
    text = abc or ""
    if "\nw:" in "\n" + text or not (lyrics or "").strip():
        return text
    try:
        from . import aligner
        return aligner.align_lyrics_to_abc(text, lyrics)
    except Exception:          # the words cannot be fitted: no words to choose from
        return text


def lines(abc: str | None) -> dict[str, list[list[dict]]]:
    """The words of each section in lines, for choosing them: {section: [[{text, from, to}, ...], ...]}, from and to
    the word's ticks.  A line ends where the singing rests for a beat or more."""
    score = wh.read(abc)
    beat = max(1, round(score.beat / score.seconds_per_tick))
    out: dict[str, list[list[dict]]] = {}
    last: dict | None = None
    for word in words(abc):
        rows = out.setdefault(str(word["section"]), [])
        starts_line = (word["text"][:1].isupper() and not re.match(r"^I\b", word["text"]) and rows
                       and len(rows[-1]) >= 3)
        if (not rows or last is None or last["section"] != word["section"] or word["start"] - last["end"] >= beat
                or starts_line):
            rows.append([])
        rows[-1].append({"text": word["text"], "from": word["start"], "to": word["end"]})
        last = word
    return out

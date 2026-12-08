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


def placed(abc: str | None, midi: np.ndarray, lead: float) -> list[dict]:
    """words(), each with where it is sung: start and end in seconds of the take."""
    score = wh.read(abc)
    sections, phrases = wh.lined_up(score, midi, lead)
    changes = wh.sung_changes(midi)
    out = []
    for word in words(abc):
        start = score.seconds(word["start"]) - lead
        shift = wh.shift_at(score, sections, phrases, word["start"], start)
        at, to = max(0.0, start + shift), max(0.0, score.seconds(word["end"]) - lead + shift)
        if len(changes):          # its edges to where the sung pitch changes, when that is close
            near = changes[np.argmin(np.abs(changes - at))]
            at = near if abs(near - at) <= wh.SNAP else at
            near = changes[np.argmin(np.abs(changes - to))]
            to = near if abs(near - to) <= wh.SNAP and near > at else to
        out.append({**word, "at": at, "to": to})
    return out

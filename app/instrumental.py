"""Instrumentals: YuE2 with a LoRA that plans and plays a song with no vocal.

Where a song has lyrics, an instrumental has a structure, in one of three forms
the LoRA was trained on:

    [instrumental]                         YuE2 chooses the sections
    [intro] [verse] [chorus] ...           you choose the sections, YuE2 the lengths
    [intro 0:00-0:15] [verse 0:15-0:45]    you choose both

The LoRA adapts the language model only, so it is loaded on the CLIP side, for
the plan and for the render alike."""
from __future__ import annotations

import re
from fractions import Fraction
import subprocess
from pathlib import Path

from . import music, score

SECTIONS = ("intro", "verse", "pre-chorus", "chorus", "bridge", "outro")
# The LoRA is always held at full strength.
#
# There was a Feel control that loosened it to 0.8, then 0.9, for more movement
# between sections. Measured at real song lengths, any loosening lets the vocal
# back in: at two minutes, 0.90 sang through 94%, 94% and 66% of three renders,
# and 0.95 through 15% of one, while full strength was clean on every seed and
# every length tried. An earlier sweep that looked clean had used one-minute
# renders, which are too short to fail this way.
#
# So the control is gone rather than retuned: its only safe setting was the
# default. Movement is still available through Plan variety, Harmony,
# Interpretation and choosing the sections, none of which risk a vocal.
FEELS = {"steady": 1.0}

BARE = "[instrumental]"
_TAG = re.compile(r"^\[\s*([a-z-]+)(?:\s+(\d{1,2}):(\d{2})\s*-\s*(\d{1,2}):(\d{2}))?\s*\]$")


def normalise(text: str) -> str:
    """The structure as the LoRA expects it, one tag per line, lower case.  Raises
    ValueError with a reason a person can act on."""
    tags = [part for part in re.split(r"\s*\n\s*|(?<=\])\s+(?=\[)", (text or "").strip().lower()) if part]
    if not tags or tags == [BARE]:
        return BARE
    lines, timed, clock = [], None, 0
    for tag in tags:
        match = _TAG.match(tag)
        if not match or match.group(1) not in SECTIONS:
            raise ValueError(f"{tag!r} is not a section. Use {', '.join(SECTIONS)}.")
        has_time = match.group(2) is not None
        if timed is None:
            timed = has_time
        elif timed != has_time:
            raise ValueError("give every section a time, or none of them")
        if has_time:
            start = int(match.group(2)) * 60 + int(match.group(3))
            end = int(match.group(4)) * 60 + int(match.group(5))
            if end <= start or start != clock:
                raise ValueError(f"{tag} does not follow on from the section before it")
            clock = end
            lines.append(f"[{match.group(1)} {match.group(2)}:{match.group(3)}-{match.group(4)}:{match.group(5)}]")
        else:
            lines.append(f"[{match.group(1)}]")
    if len(lines) > 40:
        raise ValueError("a structure can have 40 sections at most")
    return "\n".join(lines)


def seconds(structure: str) -> int | None:
    """The total length of a timed structure, or None when it has no times."""
    ends = re.findall(r"-(\d{1,2}):(\d{2})\]", structure or "")
    return int(ends[-1][0]) * 60 + int(ends[-1][1]) if ends else None


def with_lora(graph: dict, loader: str, lora: str, text_nodes: tuple[str, ...], strength: float = 1.0) -> dict:
    """Put the LoRA between the checkpoint and the YuE2 text nodes.  The model side
    is left alone (strength 0), so the audio sampler is unchanged."""
    graph["20"] = {"class_type": "LoraLoader", "inputs": {
        "model": [loader, 0], "clip": [loader, 1], "lora_name": lora,
        "strength_model": 0.0, "strength_clip": strength}}
    for node in text_nodes:
        graph[node]["inputs"]["clip"] = ["20", 1]
    return graph


def sings(abc: str | None) -> int:
    """How many notes the plan puts in the Vocal voice.

    The instrumental LoRA writes that voice as rests carrying the chords and puts
    the melody in Ins. When it slips and writes an actual melody there, the
    render sings — every time, in everything measured: two plans with notes in
    that voice sang through two thirds of themselves, and fifteen with rests
    alone came out clean. The plan exists before the render, so this is known
    before any of it is generated.
    """
    voice, notes = None, 0
    for raw in (abc or "").split("\n"):
        line = raw.strip()
        if line.startswith("V:"):
            voice = line[2:].strip().split()[0] if line[2:].strip() else None
            continue
        if not line or line[0] == "%" or re.match(r"^[A-Za-z]:", line):
            continue
        if voice != "Vocal":
            continue
        notes += len(re.findall(r"[A-Ga-g]", re.sub(r'"[^"]*"', "", line)))
    return notes


# A transcribed score names its sections in "% name" lines.  The transcriber uses the
# LoRA's six and two more: an interlude, which plays the part a bridge does, and a
# silence, which opens or closes the piece, or else stands between two sections.
_SCORE_SECTION = re.compile(r"^%[ \t]*([A-Za-z][\w -]*?)[ \t]*$", re.M)
_AS_SECTION = {"interlude": "bridge", "prechorus": "pre-chorus", "pre chorus": "pre-chorus",
               "solo": "bridge", "break": "bridge", "breakdown": "bridge", "coda": "outro", "ending": "outro"}


# A style tag that describes a voice: an instrumental has none.
_VOCAL_TAG = re.compile(
    r"\b(vocals?|vocalists?|voices?|singers?|singing|choir|lyrics?|phrasing|breathy|croon\w*|falsetto|belting|a\s+cappella|spoken\s+word)\b",
    re.I,
)


def without_vocal_tags(style: str | None) -> str:
    """A style with the tags that describe a voice taken out ("soft male vocal", "female voices"), for an instrumental made
    from a sung take's score; every other tag, and the order, stay."""
    tags = [tag.strip() for tag in (style or "").split(",") if tag.strip()]
    return ", ".join(tag for tag in tags if not _VOCAL_TAG.search(tag))


def structure_of(abc: str | None) -> str:
    """The structure an instrumental of this score is rendered with: one tag per section
    of the score, in the names the LoRA knows.  A render pairs the tags with the score's
    sections, so a tag short and it stops a section early."""
    names = [name.strip().lower() for name in _SCORE_SECTION.findall(abc or "")]
    tags = []
    for index, name in enumerate(names):
        if name in SECTIONS:
            tags.append(name)
        elif name == "silence":
            tags.append("intro" if index == 0 else "outro" if index == len(names) - 1 else "bridge")
        else:
            tags.append(_AS_SECTION.get(name, "verse"))
    return "\n".join(f"[{tag}]" for tag in tags) or BARE


_TAG_NAME = re.compile(r"\[([a-z-]+)")


def structure_following(lyrics: str | None, abc: str | None) -> str | None:
    """The structure for a planned instrumental whose score has had its sections changed,
    or None when the tags already match the score's sections (a timed structure keeps its
    times) or are the bare '[instrumental]', which the planner's own sections suit."""
    tags = _TAG_NAME.findall(lyrics or "")
    if not tags or tags == ["instrumental"]:
        return None
    wanted = structure_of(abc)
    return None if _TAG_NAME.findall(wanted) == tags else wanted


# ------------------------------------------------ the tune played by an instrument
# A recording with a voice transcribes with the sung melody in the Vocal voice, and
# a render of that sings.  Emptying the voice is not enough: where the Ins voice rests
# too, the LoRA fills the gap with humming (measured: 14% of a take).  So the tune
# moves to Ins wherever Ins rests, and the Vocal voice keeps its chords over rests,
# one rest per chord as the LoRA writes its own plans (measured: no voice at all).
_NOTE = re.compile(r"(?:\^{1,2}|_{1,2}|=)?[A-Ga-g][,']*(\d*/?\d*)")
_RESTS = re.compile(r"(?:z\d*(?:/\d*)?)+")
_REST = re.compile(r"z(\d*)(/(\d*))?")
_QUOTED = re.compile(r'("[^"]*")')


def _has_notes(bar: str) -> bool:
    return bool(re.search(r"[A-Ga-g]", _QUOTED.sub("", bar)))


def _one_rest(run: re.Match) -> str:
    total = Fraction(0)
    for rest in _REST.finditer(run.group(0)):
        count = int(rest.group(1) or 1)
        total += Fraction(count, int(rest.group(3) or 2)) if rest.group(2) else Fraction(count)
    return "z" + (str(total.numerator) if total.denominator == 1 else f"{total.numerator}/{total.denominator}")


def _as_rests(bar: str) -> str:
    """The bar's notes as rests of the same length, its chords kept, a run of rests
    as one."""
    parts = _QUOTED.split(bar)
    return "".join(part if part.startswith('"') else
                   _RESTS.sub(_one_rest, _NOTE.sub(lambda m: "z" + m.group(1), part).replace("-", ""))
                   for part in parts)


def _voice_blocks(lines: list[str]) -> list:
    """The body of a score as a field or section line, or [voice, its V: line, its lines]."""
    blocks: list = []
    for line in lines:
        if line.startswith("V:"):
            name = line[2:].strip().split()
            blocks.append([name[0] if name else "", line, []])
        elif line.startswith("%") or not blocks or not isinstance(blocks[-1], list):
            blocks.append(line)
        else:
            blocks[-1][2].append(line)
    return blocks


def _tokens(lines: list[str]) -> list[tuple[str, str]]:
    """A voice's lines as bars and the field lines between them (M: and the like).
    Z4 is four bars of rest, so it counts as four."""
    out: list[tuple[str, str]] = []
    for line in lines:
        text = line.strip()
        if not text or re.match(r"^[A-Za-z]:", text):
            out.append(("field", line))
            continue
        for bar in text.split("|"):
            if not bar.strip():
                continue
            many = re.fullmatch(r"\s*Z(\d*)\s*", bar)
            out += [("bar", "Z")] * int(many.group(1) or 1) if many else [("bar", bar)]
    return out


def _lines(tokens: list[tuple[str, str]]) -> list[str]:
    out, bars = [], []
    for kind, text in tokens:
        if kind == "field":
            if bars:
                out.append("|".join(bars) + "|")
                bars = []
            out.append(text)
            continue
        bars.append(text)
        if len(bars) == 4:
            out.append("|".join(bars) + "|")
            bars = []
    if bars:
        out.append("|".join(bars) + "|")
    return out


def tune_on_instrument(abc: str, *, octave_down: bool = False) -> str:
    """The score with its sung melody played by an instrument.  The transcriber writes
    a stretch of music as a Vocal block and then an Ins block of the same bars; in each
    bar where Ins rests and Vocal has notes, the notes move to Ins, chords left behind.
    Where Ins already plays, the sung notes give way.  Every Vocal bar ends as rests
    under its chords, so the score keeps its length, its chords and its sections.  When
    `octave_down` is set, vocal bars copied into Ins are shifted down one octave while
    existing Ins riffs stay at their original pitch."""
    lines = (abc or "").split("\n")
    body = next((i + 1 for i, line in enumerate(lines) if line.startswith("K:")), None)
    if body is None:
        return abc
    out = lines[:body]
    blocks = _voice_blocks(lines[body:])
    index = 0
    while index < len(blocks):
        block = blocks[index]
        if not isinstance(block, list):
            out.append(block)
            index += 1
            continue
        tokens = _tokens(block[2])
        after = blocks[index + 1] if index + 1 < len(blocks) else None
        if block[0] == "Vocal" and isinstance(after, list) and after[0] == "Ins":
            played = _tokens(after[2])
            sung = [i for i, token in enumerate(tokens) if token[0] == "bar"]
            ins = [i for i, token in enumerate(played) if token[0] == "bar"]
            if len(sung) == len(ins):
                for s, i in zip(sung, ins):
                    if _has_notes(tokens[s][1]) and not _has_notes(played[i][1]):
                        moved = _QUOTED.sub("", tokens[s][1])
                        if octave_down:
                            moved = _shift_bar_octave_down(moved)
                        played[i] = ("bar", moved)
            tokens = [(kind, _as_rests(text) if kind == "bar" else text) for kind, text in tokens]
            out += [block[1], *_lines(tokens), after[1], *_lines(played)]
            index += 2
            continue
        if block[0] == "Vocal":
            tokens = [(kind, _as_rests(text) if kind == "bar" else text) for kind, text in tokens]
        out += [block[1], *_lines(tokens)]
        index += 1
    return "\n".join(out)


# ------------------------------------------------ a recorded tune given to the voice
# A recording from the microphone is a voice, but the transcriber decides for itself, note by
# note, whether a line sounds sung or played: a short wordless hum can come back with every
# note in Ins and the Vocal voice all rests, or with its first bars in Ins and the rest in Vocal.
# A cover sings the Vocal voice (and refuses a score with none there), so the tune moves there,
# bar by bar.  The reverse of tune_on_instrument.

def _voice_has_notes(abc: str, voice: str) -> bool:
    return any(_has_notes(bar) for bar in score.vocal_bars(abc, voice))


def tune_on_voice(abc: str) -> str:
    """The score with the notes the transcriber wrote in Ins moved into the Vocal voice, in
    every bar where the voice rests.  Where a Vocal block and the Ins block after it have the
    same bars, such a Vocal bar keeps its chords and takes the Ins bar's notes, and Ins is left
    as rests of the same length; a bar where both have notes is left as it is.  Where the bars
    do not line up and the Vocal block has no notes, the two blocks trade places whole.  Either
    way the score keeps its length and its sections."""
    if not _voice_has_notes(abc, "Ins"):
        return abc
    lines = abc.split("\n")
    body = next((i + 1 for i, line in enumerate(lines) if line.startswith("K:")), None)
    if body is None:
        return abc
    out = lines[:body]
    blocks = _voice_blocks(lines[body:])
    index = 0
    while index < len(blocks):
        block = blocks[index]
        after = blocks[index + 1] if index + 1 < len(blocks) else None
        if not (isinstance(block, list) and block[0] == "Vocal" and isinstance(after, list) and after[0] == "Ins"):
            out += [block[1], *block[2]] if isinstance(block, list) else [block]
            index += 1
            continue
        sung, played = _tokens(block[2]), _tokens(after[2])
        bars_sung = [i for i, token in enumerate(sung) if token[0] == "bar"]
        bars_played = [i for i, token in enumerate(played) if token[0] == "bar"]
        if len(bars_sung) == len(bars_played):
            for s, p in zip(bars_sung, bars_played):
                notes = played[p][1]
                if not _has_notes(notes) or _has_notes(sung[s][1]):
                    continue
                chords = _QUOTED.findall(sung[s][1])
                sung[s] = ("bar", "".join(chords) + _QUOTED.sub("", notes) if chords else notes)
                played[p] = ("bar", _as_rests(_QUOTED.sub("", notes)))
            out += [block[1], *_lines(sung), after[1], *_lines(played)]
        elif not any(_has_notes(text) for kind, text in sung if kind == "bar"):
            out += [block[1], *after[2], after[1], *block[2]]
        else:
            out += [block[1], *block[2], after[1], *after[2]]
        index += 2
    return "\n".join(out)


# ------------------------------------------------ the silence added before transcribing
# A recording is transcribed with silence after its end (jobs._ended_copy), and the transcriber writes that
# silence as bars of rest at the end of the score: bars the song does not have, which a render would play.

def _bar_seconds(abc: str) -> float | None:
    """A bar's length from the score's last metre and its tempo, or None where they cannot be read."""
    meters = re.findall(r"^M:\s*(\d+)/(\d+)\s*$", abc, re.M)
    tempo = re.search(r"^Q:\s*(?:(\d+)/(\d+)\s*=\s*)?(\d+(?:\.\d+)?)\s*$", abc, re.M)
    if not meters or not tempo or not float(tempo.group(3)):
        return None
    beat = Fraction(int(tempo.group(1)), int(tempo.group(2))) if tempo.group(1) else Fraction(1, 4)
    bar = Fraction(int(meters[-1][0]), int(meters[-1][1]))
    return float(bar / beat) * 60 / float(tempo.group(3))


def trim_added_silence(abc: str, seconds: float) -> str:
    """The score without the bars of rest at its end that the added silence became: bars where every voice
    rests, at most as many as `seconds` of silence fill.  Bars that sound, or that the voices do not agree on,
    are left as they are, and so is every block the cut does not reach."""
    lines = (abc or "").split("\n")
    body = next((i + 1 for i, line in enumerate(lines) if line.startswith("K:")), None)
    bar = _bar_seconds(abc or "")
    if body is None or not bar or seconds <= 0:
        return abc
    blocks = _voice_blocks(lines[body:])
    bars: dict[str, list[str]] = {}
    for block in blocks:
        if isinstance(block, list):
            bars.setdefault(block[0], []).extend(text for kind, text in _tokens(block[2]) if kind == "bar")
    counts = {len(found) for found in bars.values()}
    if len(counts) != 1:
        return abc
    total = counts.pop()
    limit = int(-(-seconds // bar))      # whole bars, rounded up
    cut = 0
    while cut < min(limit, total - 1) and not any(_has_notes(found[total - 1 - cut]) for found in bars.values()):
        cut += 1
    if not cut:
        return abc
    keep, seen, out = total - cut, {name: 0 for name in bars}, lines[:body]
    for block in blocks:
        if not isinstance(block, list):
            out.append(block)
            continue
        tokens = _tokens(block[2])
        count = sum(1 for kind, _ in tokens if kind == "bar")
        start = seen[block[0]]
        seen[block[0]] += count
        if start + count <= keep:
            out += [block[1], *block[2]]
        elif start < keep:
            kept, index = [], start
            for kind, text in tokens:
                if kind == "bar":
                    if index >= keep:
                        continue
                    index += 1
                kept.append((kind, text))
            out += [block[1], *_lines(kept)]
    while len(out) > body and (out[-1].startswith("%") or not out[-1].strip()):
        out.pop()                         # a section heading left with nothing under it
    return "\n".join(out) + ("\n" if abc.endswith("\n") else "")


def trim_padded_pickup(abc: str) -> str:
    """The score without the bar of rest a transcription can open with.

    The transcriber starts the score at the first beat it hears.  When it takes that beat for the last beat of a bar
    (a pickup), it fills the bar out with rests before it, so the score opens with a bar the recording does not have
    and everything after it sits a bar later than it is heard: the piano roll's words trail the singing, and a DAW's
    MIDI starts late.  Such a bar has no notes in any voice and a chord only after its first rest.  A first bar with
    no chord at all is left alone: that can be a real bar of drums before the harmony comes in."""
    lines = (abc or "").split("\n")
    body = next((i + 1 for i, line in enumerate(lines) if line.startswith("K:")), None)
    if body is None:
        return abc
    blocks = _voice_blocks(lines[body:])
    bars: dict[str, list[str]] = {}
    for block in blocks:
        if isinstance(block, list):
            bars.setdefault(block[0], []).extend(text for kind, text in _tokens(block[2]) if kind == "bar")
    if not bars or any(len(found) < 2 for found in bars.values()):
        return abc
    firsts = [found[0] for found in bars.values()]
    if any(_has_notes(bar) for bar in firsts):
        return abc
    if not any(re.match(r"\s*z", bar) and '"' in bar for bar in firsts):
        return abc
    out, cut = lines[:body], set()
    for block in blocks:
        if not isinstance(block, list):
            out.append(block)
            continue
        if block[0] in cut:
            out += [block[1], *block[2]]
            continue
        tokens = _tokens(block[2])
        at = next((i for i, (kind, _) in enumerate(tokens) if kind == "bar"), None)
        if at is None:
            out += [block[1], *block[2]]
            continue
        cut.add(block[0])
        kept = tokens[:at] + tokens[at + 1:]
        if any(kind == "bar" for kind, _ in kept):
            out += [block[1], *_lines(kept)]
    while len(out) > body and not out[-1].strip():
        out.pop()
    return "\n".join(out) + ("\n" if abc.endswith("\n") else "")


# ------------------------------------------------ karaoke backing from a vocal score
KARAOKE_MODES = (
    "bass_chorus",
    "bass_held",
    "chords_only",
    "chorus_lift",
    "full",
    "full_low",
    "beat_1",
    "half_bar",
)
KARAOKE_DEFAULT = "bass_chorus"
_KARAOKE_STYLE_CUE = "full dynamic arrangement, rich expressive chords, lush swelling choruses, instrumental backing track"
_SHIFT_TOK = re.compile(r'("[^"]*"|\[[A-Za-z]:[^\]]*\])|([_^=]*)([A-Ga-g])([,\']*)')


def _shift_bar_octave_down(bar: str) -> str:
    """Drop every pitched note in an ABC bar by one octave, floored at octave 2 (,,),
    leaving chord symbols, inline fields, rests, ties and durations untouched."""
    def _drop(match: re.Match) -> str:
        if match.group(1):
            return match.group(1)
        acc, letter, oct_str = match.group(2) or "", match.group(3), match.group(4) or ""
        if oct_str.startswith("'"):
            return acc + letter + oct_str[1:]
        if letter.islower():
            return acc + letter.upper() + oct_str
        if len(oct_str) >= 2 and oct_str.startswith(",,"):
            return acc + letter + oct_str
        return acc + letter + oct_str + ","
    return _SHIFT_TOK.sub(_drop, bar)

_MAJOR_FIFTHS = {
    "C": 0, "G": 1, "D": 2, "A": 3, "E": 4, "B": 5, "F#": 6, "C#": 7,
    "F": -1, "Bb": -2, "Eb": -3, "Ab": -4, "Db": -5, "Gb": -6, "Cb": -7,
}
_MINOR_FIFTHS = {
    "Am": 0, "Em": 1, "Bm": 2, "F#m": 3, "C#m": 4, "G#m": 5, "D#m": 6, "A#m": 7,
    "Dm": -1, "Gm": -2, "Cm": -3, "Fm": -4, "Bbm": -5, "Ebm": -6, "Abm": -7,
}
_SHARP_ORDER = ("F", "C", "G", "D", "A", "E", "B")
_FLAT_ORDER = ("B", "E", "A", "D", "G", "C", "F")
_BAR_EVENT = re.compile(r"((?:\^{1,2}|_{1,2}|=)?[A-Ga-g][,']*|z)(\d*(?:/\d*)?)")
_METER_FIELD = re.compile(r"M:\s*(\d+)/(\d+)")
_UNIT_FIELD = re.compile(r"L:\s*(\d+)/(\d+)")
_INLINE_METER = re.compile(r"\[M:\s*(\d+)/(\d+)\]")


def _key_accidentals(key_str: str) -> dict[str, int]:
    """Semitone accidental (+1 sharp, -1 flat, 0 natural) implied by an ABC K: key."""
    token = (key_str or "").strip().split()[0] if (key_str or "").strip() else "C"
    token = re.sub(r"(?:maj(?:or)?|ion(?:ian)?)$", "", token, flags=re.I)
    token = re.sub(r"(?:min(?:or)?|aeo(?:lian)?)$", "m", token, flags=re.I)
    fifths = _MINOR_FIFTHS.get(token, _MAJOR_FIFTHS.get(token, 0))
    acc = {letter: 0 for letter in "ABCDEFG"}
    if fifths > 0:
        for letter in _SHARP_ORDER[:fifths]:
            acc[letter] = 1
    elif fifths < 0:
        for letter in _FLAT_ORDER[:-fifths]:
            acc[letter] = -1
    return acc


def _chord_root_abc(chord: str, key_acc: dict[str, int]) -> str | None:
    """Spell a chord symbol's root as an octave-4 ABC pitch relative to the active K: key."""
    match = re.match(r"^([A-G])([#b]?)", (chord or "").strip())
    if not match:
        return None
    letter, sym = match.group(1), match.group(2)
    want = 1 if sym == "#" else -1 if sym == "b" else 0
    have = key_acc.get(letter, 0)
    if want == have:
        return letter
    return ("^" if want == 1 else "_" if want == -1 else "=") + letter


def _parse_abc_dur(text: str) -> Fraction:
    if not text:
        return Fraction(1)
    if "/" in text:
        num, den = text.split("/", 1)
        return Fraction(int(num) if num else 1, int(den) if den else 2)
    return Fraction(int(text))


def _fmt_abc_dur(value: Fraction) -> str:
    if value.denominator == 1:
        return "" if value.numerator == 1 else str(value.numerator)
    return f"{value.numerator}/{value.denominator}"


def _first_pitch_in(bar: str, start_u: Fraction, end_u: Fraction) -> str | None:
    """First pitched note token whose onset falls in [start_u, end_u) of a bar."""
    clean = _QUOTED.sub("", bar).replace("-", "")
    pos = Fraction(0)
    for match in _BAR_EVENT.finditer(clean):
        tok, dstr = match.group(1), match.group(2)
        dur = _parse_abc_dur(dstr)
        if tok != "z" and start_u <= pos < end_u:
            return tok
        pos += dur
    return None


def karaoke_style(style: str | None) -> str:
    """Clean a cover's style for karaoke rendering: strip vocal descriptors and cue a
    full dynamic instrumental backing without mutating what the user saved."""
    cleaned = without_vocal_tags(style)
    if "instrumental backing track" in cleaned.lower():
        return cleaned
    return f"{cleaned}, {_KARAOKE_STYLE_CUE}" if cleaned else _KARAOKE_STYLE_CUE


_DIATONIC = "CDEFGAB"
_INV_ACC = {2: "^^", 1: "^", 0: "=", -1: "_", -2: "__"}
_CHORD_BASS_RE = re.compile(r"^([A-G][#b]?)(?:[^/]*)(?:/([A-G][#b]?))?")
_BAR_SCAN = re.compile(
    r'("[^"]*")|(\[[A-Za-z]:[^\]]*\])|(\(\d+(?::\d+:\d+)?)|((?:\^{1,2}|_{1,2}|=)?[A-Ga-g][,\']*|[zx])(\d*(?:/\d*)?)'
)


def _key_tonic_note(key_str: str) -> str:
    """Return the tonic pitch letter (and accidental, if any) from an ABC K: header."""
    m = re.match(r"^\s*([A-G][#b]?)", key_str or "C")
    return m.group(1) if m else "C"


def _parse_bass_note(chord: str, fallback: str) -> str:
    """Extract the bass note after '/' for slash chords (e.g. 'A/B' -> 'B'), else the root."""
    m = _CHORD_BASS_RE.match((chord or "").strip())
    if not m:
        return fallback
    return m.group(2) if m.group(2) else m.group(1)


def _spell_oct3(note: str, key_acc: dict[str, int]) -> str:
    """Spell note relative to active K: in octave 3 (single comma)."""
    spelled = _chord_root_abc(note, key_acc) or note[0]
    return spelled + ","


def _spell_fifth_above_oct3(note: str, key_acc: dict[str, int]) -> str:
    """Spell the perfect fifth (+7 semitones) above an octave-3 root relative to active K:."""
    m = re.match(r"^([A-G])([#b]?)$", note)
    if not m:
        return _spell_oct3(note, key_acc)
    letter, sym = m.group(1), m.group(2)
    acc_delta = 1 if sym == "#" else (-1 if sym == "b" else 0)
    root_midi = 48 + music.PITCH_CLASS[letter] + acc_delta
    fifth_midi = root_midi + 7

    fifth_idx = _DIATONIC.index(letter) + 4
    fifth_letter = _DIATONIC[fifth_idx % 7]
    base_oct_midi = 48 if fifth_idx < 7 else 60
    want = fifth_midi - (base_oct_midi + music.PITCH_CLASS[fifth_letter])
    if abs(want) > 2:
        base_oct_midi = 60 if want > 2 else 48
        want = fifth_midi - (base_oct_midi + music.PITCH_CLASS[fifth_letter])

    have = key_acc.get(fifth_letter, 0)
    prefix = "" if want == have else _INV_ACC.get(want, "")
    suffix = "," if base_oct_midi == 48 else ""
    return f"{prefix}{fifth_letter}{suffix}"


def _extract_bar_chords(
    vbar: str,
    total: Fraction,
    last_chord: str | None,
    key_tonic: str,
) -> tuple[list[tuple[Fraction, Fraction, str]], str | None]:
    """Walk vbar and return continuous [(start, end, chord), ...] spans across [0, total]."""
    raw_events: list[tuple[Fraction, str]] = []
    pos = Fraction(0)
    for m in _BAR_SCAN.finditer(vbar):
        quoted, _inline, _tup, pitch, dstr = m.groups()
        if quoted is not None:
            text = quoted.strip('"').strip()
            if _CHORD_BASS_RE.match(text):
                raw_events.append((pos, text))
        elif pitch is not None:
            pos += _parse_abc_dur(dstr)

    if not raw_events:
        active = last_chord or key_tonic
        return [(Fraction(0), total, active)], active

    by_pos: dict[Fraction, str] = {}
    for off, ch in raw_events:
        clamped = max(Fraction(0), min(total, off))
        by_pos[clamped] = ch
    ordered = sorted(by_pos.items(), key=lambda x: x[0])

    if ordered[0][0] > 0:
        lead_ch = last_chord or ordered[0][1]
        ordered.insert(0, (Fraction(0), lead_ch))

    spans: list[tuple[Fraction, Fraction, str]] = []
    for i, (s0, ch) in enumerate(ordered):
        s1 = ordered[i + 1][0] if i + 1 < len(ordered) else total
        if s1 > s0:
            spans.append((s0, s1, ch))
    if not spans:
        spans = [(Fraction(0), total, ordered[-1][1])]
    return spans, ordered[-1][1]


def _chords_only_score(abc: str) -> str:
    """Convert Vocal bars to chord-bearing rests while keeping Ins blocks completely untouched."""
    lines = (abc or "").split("\n")
    body = next((i + 1 for i, line in enumerate(lines) if line.startswith("K:")), None)
    if body is None:
        return abc
    blocks = _voice_blocks(lines[body:])
    out = list(lines[:body])
    for block in blocks:
        if not isinstance(block, list):
            out.append(block)
            continue
        if block[0] == "Vocal":
            tokens = [(kind, _as_rests(text) if kind == "bar" else text) for kind, text in _tokens(block[2])]
            out += [block[1], *_lines(tokens)]
        else:
            out += [block[1], *block[2]]
    return "\n".join(out) + ("\n" if abc.endswith("\n") else "")


def _header_state(header_lines: list[str]) -> tuple[tuple[int, int], Fraction, str, dict[str, int]]:
    """Read M:, L:, K: state from ABC header lines."""
    meter = (4, 4)
    unit = Fraction(1, 16)
    key_str = "C"
    key_acc = _key_accidentals("C")
    for line in header_lines:
        s = line.strip()
        if s.startswith("M:"):
            m = _METER_FIELD.match(s)
            if m:
                meter = (int(m.group(1)), int(m.group(2)))
        elif s.startswith("L:"):
            u = _UNIT_FIELD.match(s)
            if u:
                unit = Fraction(int(u.group(1)), int(u.group(2)))
        elif s.startswith("K:"):
            key_str = s[2:].strip() or "C"
            key_acc = _key_accidentals(key_str)
    return meter, unit, key_str, key_acc


def _block_bar_meters(tokens: list[tuple[str, str]], meter: tuple[int, int]) -> tuple[dict[int, tuple[int, int]], tuple[int, int]]:
    """Map each bar token index to its active meter, returning the trailing meter."""
    cur_meter = meter
    bar_meters: dict[int, tuple[int, int]] = {}
    for k, (kind, text) in enumerate(tokens):
        if kind == "field":
            m = _METER_FIELD.match(text.strip())
            if m:
                cur_meter = (int(m.group(1)), int(m.group(2)))
        else:
            im = _INLINE_METER.search(text)
            if im:
                cur_meter = (int(im.group(1)), int(im.group(2)))
            bar_meters[k] = cur_meter
    return bar_meters, cur_meter


def _bass_karaoke_score(abc: str, *, pulse_chorus: bool) -> str:
    """Fill empty Ins bars with sustained octave-3 chord bass roots (optionally pulsing in choruses)."""
    lines = (abc or "").split("\n")
    body = next((i + 1 for i, line in enumerate(lines) if line.startswith("K:")), None)
    if body is None:
        return abc

    meter, unit, key_str, key_acc = _header_state(lines[:body])
    blocks = _voice_blocks(lines[body:])
    out = list(lines[:body])
    section = ""
    last_chord: str | None = None
    index = 0

    while index < len(blocks):
        block = blocks[index]
        if not isinstance(block, list):
            s = block.strip()
            if s.startswith("%"):
                section = s[1:].strip().lower()
            elif s.startswith("M:"):
                m = _METER_FIELD.match(s)
                if m:
                    meter = (int(m.group(1)), int(m.group(2)))
            elif s.startswith("L:"):
                u = _UNIT_FIELD.match(s)
                if u:
                    unit = Fraction(int(u.group(1)), int(u.group(2)))
            elif s.startswith("K:"):
                key_str = s[2:].strip() or "C"
                key_acc = _key_accidentals(key_str)
            out.append(block)
            index += 1
            continue

        if block[0] != "Vocal":
            out += [block[1], *block[2]]
            index += 1
            continue

        vocal = _tokens(block[2])
        after = blocks[index + 1] if index + 1 < len(blocks) else None
        has_ins = isinstance(after, list) and after[0] == "Ins"
        ins = _tokens(after[2]) if has_ins else []
        v_bars = [k for k, (kind, _) in enumerate(vocal) if kind == "bar"]
        i_bars = [k for k, (kind, _) in enumerate(ins) if kind == "bar"]

        bar_meters, meter = _block_bar_meters(vocal, meter)
        key_tonic = _key_tonic_note(key_str)
        in_chorus = "chorus" in section

        if has_ins and len(v_bars) == len(i_bars):
            for vk, ik in zip(v_bars, i_bars):
                vbar = vocal[vk][1]
                ibar = ins[ik][1]
                bm = bar_meters[vk]
                total = Fraction(bm[0], bm[1]) / unit
                beat = min(total, Fraction(1, bm[1]) / unit)

                spans, last_chord = _extract_bar_chords(vbar, total, last_chord, key_tonic)
                if _has_notes(ibar):
                    continue

                chords_present = bool(_QUOTED.findall(vbar))
                if not _has_notes(vbar) and not chords_present:
                    continue

                pitch_spans: list[tuple[Fraction, Fraction, str, str]] = []
                for s0, s1, ch in spans:
                    bass_note = _parse_bass_note(ch, key_tonic)
                    p = _spell_oct3(bass_note, key_acc)
                    if pitch_spans and pitch_spans[-1][2] == p:
                        prev0, _, prev_p, prev_note = pitch_spans[-1]
                        pitch_spans[-1] = (prev0, s1, prev_p, prev_note)
                    else:
                        pitch_spans.append((s0, s1, p, bass_note))

                if pulse_chorus and in_chorus and len(pitch_spans) == 1 and total >= 2 * beat:
                    s0, s1, p_root, bass_note = pitch_spans[0]
                    half = (s1 - s0) / 2
                    p_fifth = _spell_fifth_above_oct3(bass_note, key_acc)
                    ins[ik] = ("bar", f"{p_root}{_fmt_abc_dur(half)}{p_fifth}{_fmt_abc_dur((s1 - s0) - half)}")
                else:
                    parts = [f"{p}{_fmt_abc_dur(s1 - s0)}" for s0, s1, p, _ in pitch_spans]
                    ins[ik] = ("bar", "".join(parts))

        vocal = [(kind, _as_rests(text) if kind == "bar" else text) for kind, text in vocal]
        out += [block[1], *_lines(vocal)]
        if has_ins:
            out += [after[1], *_lines(ins)]
            index += 2
        else:
            index += 1

    return "\n".join(out) + ("\n" if abc.endswith("\n") else "")


def karaoke_score(abc: str, mode: str = KARAOKE_DEFAULT) -> str:
    """Prepare a vocal cover score for rendering a karaoke backing track with the
    instrumental LoRA.

    Modes:
    - "bass_chorus": sustained octave-3 chord roots in empty Ins bars, splitting
      single-chord chorus bars into octave-3 root + fifth with no rests.
    - "bass_held": sustained octave-3 chord roots across all chord changes in empty Ins bars.
    - "chords_only": convert Vocal bars to chord-bearing rests while keeping Ins untouched.
    - "chorus_lift": beat-1 anchors in verses/bridges/outros, and beat-1 + mid-bar
      anchors in choruses to lift dynamics without playing the vocal melody.
    - "full": move the full vocal melody onto Ins (same as tune_on_instrument).
    - "full_low": move the full vocal melody onto Ins shifted down one octave.
    - "beat_1": place one beat-1 anchor note in every empty Ins bar (first vocal pitch
      of the bar, or chord root on silent turnaround bars).
    - "half_bar": beat-1 + mid-bar anchors (beats 1 & 3 in 4/4, 1 & 2 in 2/4) across
      all non-outro bars, dropping to beat-1 in the outro.

    Existing Ins riffs (intros, interludes, solos) are always left untouched, and every
    Vocal bar ends as rests under its chords so the render never sings.
    """
    if mode not in KARAOKE_MODES:
        raise ValueError(f"unknown karaoke mode: {mode!r}")
    if mode == "full":
        return tune_on_instrument(abc)
    if mode == "full_low":
        return tune_on_instrument(abc, octave_down=True)
    if mode == "chords_only":
        return _chords_only_score(abc)
    if mode == "bass_held":
        return _bass_karaoke_score(abc, pulse_chorus=False)
    if mode == "bass_chorus":
        return _bass_karaoke_score(abc, pulse_chorus=True)

    lines = (abc or "").split("\n")
    body = next((i + 1 for i, line in enumerate(lines) if line.startswith("K:")), None)
    if body is None:
        return abc

    meter, unit, _, key_acc = _header_state(lines[:body])

    blocks = _voice_blocks(lines[body:])
    out = list(lines[:body])
    section = ""
    index = 0
    while index < len(blocks):
        block = blocks[index]
        if not isinstance(block, list):
            s = block.strip()
            if s.startswith("%"):
                section = s[1:].strip().lower()
            elif s.startswith("M:"):
                m = _METER_FIELD.match(s)
                if m:
                    meter = (int(m.group(1)), int(m.group(2)))
            elif s.startswith("L:"):
                u = _UNIT_FIELD.match(s)
                if u:
                    unit = Fraction(int(u.group(1)), int(u.group(2)))
            elif s.startswith("K:"):
                key_acc = _key_accidentals(s[2:])
            out.append(block)
            index += 1
            continue

        if block[0] != "Vocal":
            out += [block[1], *block[2]]
            index += 1
            continue

        vocal = _tokens(block[2])
        after = blocks[index + 1] if index + 1 < len(blocks) else None
        has_ins = isinstance(after, list) and after[0] == "Ins"
        ins = _tokens(after[2]) if has_ins else []
        v_bars = [k for k, (kind, _) in enumerate(vocal) if kind == "bar"]
        i_bars = [k for k, (kind, _) in enumerate(ins) if kind == "bar"]

        bar_meters, meter = _block_bar_meters(vocal, meter)

        double_bar = (
            (mode == "chorus_lift" and "chorus" in section)
            or (mode == "half_bar" and "outro" not in section)
        )
        if has_ins and len(v_bars) == len(i_bars):
            for vk, ik in zip(v_bars, i_bars):
                vbar = vocal[vk][1]
                ibar = ins[ik][1]
                if _has_notes(ibar):
                    continue
                chords = [c.strip('"') for c in _QUOTED.findall(vbar)]
                if not _has_notes(vbar) and not chords:
                    continue
                bm = bar_meters[vk]
                total = Fraction(bm[0], bm[1]) / unit
                beat = min(total, Fraction(1, bm[1]) / unit)
                half = total / 2

                p1 = _first_pitch_in(vbar, Fraction(0), half) or _first_pitch_in(vbar, Fraction(0), total)
                if not p1 and chords:
                    p1 = _chord_root_abc(chords[0], key_acc)
                if not p1:
                    continue

                if double_bar and half >= beat and (total - half) >= beat:
                    p2 = _first_pitch_in(vbar, half, total)
                    if not p2 and len(chords) >= 2:
                        p2 = _chord_root_abc(chords[-1], key_acc)
                    if not p2 and chords:
                        p2 = _chord_root_abc(chords[0], key_acc)
                    if not p2:
                        p2 = p1
                    r1 = half - beat
                    r2 = (total - half) - beat
                    seg1 = f"{p1}{_fmt_abc_dur(beat)}" + (f"z{_fmt_abc_dur(r1)}" if r1 > 0 else "")
                    seg2 = f"{p2}{_fmt_abc_dur(beat)}" + (f"z{_fmt_abc_dur(r2)}" if r2 > 0 else "")
                    ins[ik] = ("bar", seg1 + seg2)
                else:
                    rest = total - beat
                    ins[ik] = ("bar", f"{p1}{_fmt_abc_dur(beat)}" + (f"z{_fmt_abc_dur(rest)}" if rest > 0 else ""))

        vocal = [(kind, _as_rests(text) if kind == "bar" else text) for kind, text in vocal]
        out += [block[1], *_lines(vocal)]
        if has_ins:
            out += [after[1], *_lines(ins)]
            index += 2
        else:
            index += 1

    return "\n".join(out) + ("\n" if abc.endswith("\n") else "")


def duration_of(src: Path) -> float:
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(src)],
        check=True, capture_output=True, timeout=60).stdout
    try:
        return float(out.decode().strip())
    except ValueError:
        return 0.0

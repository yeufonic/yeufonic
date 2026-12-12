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

from . import score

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
_VOCAL_TAG = re.compile(r"\b(vocals?|voices?|singers?|singing|choir|lyrics?)\b", re.I)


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


def tune_on_instrument(abc: str) -> str:
    """The score with its sung melody played by an instrument.  The transcriber writes
    a stretch of music as a Vocal block and then an Ins block of the same bars; in each
    bar where Ins rests and Vocal has notes, the notes move to Ins, chords left behind.
    Where Ins already plays, the sung notes give way.  Every Vocal bar ends as rests
    under its chords, so the score keeps its length, its chords and its sections."""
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
                        played[i] = ("bar", _QUOTED.sub("", tokens[s][1]))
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


def duration_of(src: Path) -> float:
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(src)],
        check=True, capture_output=True, timeout=60).stdout
    try:
        return float(out.decode().strip())
    except ValueError:
        return 0.0

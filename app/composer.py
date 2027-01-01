"""Hum to song: a short recorded tune made into a whole song by the planner.

The tune is the hook.  The plan is written with it held in place: the plan opens with the
hook's own header, so it is in the hook's key, metre, note length and tempo, and every
section of the hook's name (the chorus, usually) holds the hook's bars.  The planner writes
everything else around it, with the hook in what it has already written (the engine's
yue2_harmony node does the holding, as it holds a plan to a structure).

The hook is given to the planner in the planner's own layout, which is also the
transcriber's: blocks of up to four bars, V: Vocal then V: Ins, the two voices bar for bar.
"""
from __future__ import annotations

import re
from dataclasses import dataclass

from . import instrumental, lyrics, score, transpose, voices

# Song structures, as the lyric tags of a plan with no words of its own
PRESETS: dict[str, list[str]] = {
    "standard": ["Intro", "Verse 1", "Pre-Chorus", "Chorus", "Verse 2", "Pre-Chorus", "Chorus", "Bridge", "Chorus", "Outro"],
    "short": ["Verse 1", "Chorus", "Verse 2", "Chorus", "Outro"],
    "aaba": ["Verse 1", "Verse 2", "Bridge", "Verse 3", "Outro"],
}

VOCAL_LINE = 'V: Vocal clef=treble name="Vocal Melody" snm="Vocal"'
INS_LINE = 'V: Ins clef=treble name="Ins Melody" snm="Inst."'


class NoMelody(ValueError):
    """The score has no notes to make a song from."""


@dataclass
class Hook:
    head: str       # the plan's header, through its K: line and the newline after it
    body: str       # the hook's bars as V: Vocal and V: Ins blocks, ending with a newline
    key: str        # as the K: line writes it ("Cm")
    bpm: int
    bars: int


def _field(abc: str, name: str, default: str) -> str:
    found = re.search(rf"^{name}:\s*(\S+)", abc, re.M)
    return found.group(1) if found else default


def _voice_bars(abc: str, voice: str) -> list[str]:
    """A voice's bars in order across all its blocks, Z4 written out as four."""
    body = abc.split("\n")
    start = next((i + 1 for i, line in enumerate(body) if line.startswith("K:")), len(body))
    lines = [line for block in instrumental._voice_blocks(body[start:])
             if isinstance(block, list) and block[0] == voice for line in block[2]]
    return [text for kind, text in instrumental._tokens(lines) if kind == "bar"]


def _rests_only(bar: str) -> bool:
    return not instrumental._has_notes(bar)


def _block(bars: list[str]) -> str:
    """Up to four bars on a line, as the planner writes them: a block of whole-bar rests as Zn."""
    if all(bar.strip() == "Z" for bar in bars):
        return f"Z{len(bars)}|" if len(bars) > 1 else "Z|"
    return "|".join(bars) + "|"


# A tune with no chords is given some from its own notes: the diatonic triads of its key, by the
# share of each bar's sounding time that is a chord tone.  Degrees from the tonic, and the quality.
_MAJOR_TRIADS = ((0, ""), (5, ""), (7, ""), (9, "m"), (2, "m"), (4, "m"))
_MINOR_TRIADS = ((0, "m"), (5, "m"), (7, ""), (3, ""), (8, ""), (10, ""), (7, "m"))
_NOTE = re.compile(r'"[^"]*"|!(?:[^!\n])*!|(?P<acc>\^\^|\^|__|_|=)?(?P<letter>[A-Ga-g])(?P<marks>[,\']*)(?P<len>\d*(?:/\d*)?)'
                   r"|(?P<rest>[zx])(?P<rlen>\d*(?:/\d*)?)")


def _length(text: str) -> float:
    if not text:
        return 1.0
    top, _, bottom = text.partition("/")
    return (float(top) if top else 1.0) / ((float(bottom) if bottom else 2.0) if _ else 1.0)


def _sounding(bar: str, signature: dict[str, int]) -> list[tuple[int, float, bool]]:
    """(pitch class, length, on the downbeat) of each note in a bar, accidentals as written or carried."""
    out, said, at = [], {}, 0.0
    for found in _NOTE.finditer(bar):
        if found.group("rest"):
            at += _length(found.group("rlen"))
            continue
        if not found.group("letter"):
            continue
        letter = found.group("letter")
        place = (letter.upper(), letter.islower(), found.group("marks"))
        acc = found.group("acc")
        if acc:
            said[place] = {"^^": 2, "^": 1, "=": 0, "__": -2, "_": -1}[acc]
        shift = said.get(place, signature.get(letter.upper(), 0))
        length = _length(found.group("len"))
        out.append(((transpose.BASE[letter.upper()] + shift) % 12, length, at == 0.0))
        at += length
    return out


def _chord_for(notes: list[tuple[int, float, bool]], tonic: int, minor: bool, before: str | None,
               flats: bool) -> str | None:
    total = sum(length for _, length, _ in notes)
    if not total:
        return None
    names = transpose.NAME_FLAT if flats else transpose.NAME_SHARP
    best, best_score = None, -9.0
    for rank, (degree, quality) in enumerate(_MINOR_TRIADS if minor else _MAJOR_TRIADS):
        root = (tonic + degree) % 12
        tones = {root, (root + (3 if quality == "m" else 4)) % 12, (root + 7) % 12}
        held = sum(length * (1.5 if first else 1.0) for pc, length, first in notes if pc in tones)
        score = held / total - 0.03 * rank       # the common chords first, when it is close
        name = names[root] + quality
        if name == before:
            score += 0.05                        # and the chord already sounding, rather than a change
        if score > best_score:
            best, best_score = name, score
    return best


def with_chords(abc: str) -> str:
    """The score with a chord symbol at the start of every Vocal bar, chosen from the tune's own
    notes, when the transcriber wrote none (a lone tune, played or hummed, often has none).  A plan
    held to a hook with no chords can be written with no chords at all, which no render can use.
    A score that has chords, or whose key cannot be read, comes back as it is."""
    if re.search(r'"[A-G][#b]?[^"\n]{0,10}"', abc or ""):
        return abc
    key = transpose.plan_key(abc or "")
    if not key:
        return abc
    tonic, minor, sharps = key
    signature, flats = transpose.signature(sharps), sharps < 0
    lines = abc.split("\n")
    start = next((i + 1 for i, line in enumerate(lines) if line.startswith("K:")), len(lines))
    voice, before = "", None
    for index in range(start, len(lines)):
        line = lines[index]
        if line.startswith("V:"):
            voice = line[2:].split()[0] if line[2:].split() else ""
            continue
        if voice != "Vocal" or line.startswith(("%", "w:")) or not line.strip():
            continue
        bars = line.split("|")
        for at, bar in enumerate(bars):
            if not bar.strip() or bar.lstrip().startswith("Z"):
                continue
            chord = _chord_for(_sounding(bar, signature), tonic, minor, before, flats) or before
            if chord:
                bars[at] = f'"{chord}"' + bar
                before = chord
        lines[index] = "|".join(bars)
    return "\n".join(lines)


def hook_of(abc: str, as_sung: bool = False) -> Hook:
    """The hook a recording's score makes: its header and its bars.  The tune is read from the
    Vocal voice, or from Ins where the transcriber heard the voice as an instrument (`as_sung` leaves
    Ins alone: it is the band's); silence before the first note and after the last is left out.
    NoMelody when it has no notes."""
    abc = with_chords((abc or "") if as_sung else instrumental.tune_on_voice(abc or ""))
    vocal, ins = _voice_bars(abc, "Vocal"), _voice_bars(abc, "Ins")
    if not any(instrumental._has_notes(bar) for bar in vocal):
        raise NoMelody("This score has no melody notes to make a song from.")
    length = max(len(vocal), len(ins))
    vocal += ["Z"] * (length - len(vocal))
    ins += ["Z"] * (length - len(ins))
    sounding = [i for i in range(length) if not (_rests_only(vocal[i]) and _rests_only(ins[i]))]
    first, last = sounding[0], sounding[-1] + 1
    vocal, ins = vocal[first:last], ins[first:last]

    key = _field(abc, "K", "C")
    tempo = re.search(r"^Q:\s*1/4\s*=\s*(\d+)", abc, re.M)
    bpm = int(tempo.group(1)) if tempo else 120
    head = "\n".join(["X:1", "T:", f"M:{_field(abc, 'M', '4/4')}", f"L:{_field(abc, 'L', '1/8')}",
                      f"Q:1/4={bpm}", VOCAL_LINE, INS_LINE, f"K:{key}"]) + "\n"
    lines = []
    for i in range(0, len(vocal), 4):
        lines += ["V: Vocal", _block(vocal[i:i + 4]), "V: Ins", _block(ins[i:i + 4])]
    return Hook(head=head, body="\n".join(lines) + "\n", key=key, bpm=bpm, bars=len(vocal))


# ------------------------------------------------ which part of a recording is the tune
WHOLE = "whole"
SUNG = ("chorus", "verse", "pre-chorus", "bridge")     # the sections a tune can be, the likeliest first
SHORT_TUNE = 16                                        # bars: a hum, whatever sections it was heard in
FEW_BARS = 4                                           # a section with fewer sung bars than this is a scrap of one


def _marked(abc: str) -> tuple[str, list[tuple[str, str]]]:
    """A score's header, and its marked sections in order, each with its lines."""
    lines = (abc or "").split("\n")
    start = next((i + 1 for i, line in enumerate(lines) if line.startswith("K:")), len(lines))
    out: list[tuple[str, list[str]]] = []
    for line in lines[start:]:
        if line.startswith("%"):
            out.append((line[1:].strip().lower(), []))
        elif out:
            out[-1][1].append(line)
    return "\n".join(lines[:start]) + "\n", [(name, "\n".join(body)) for name, body in out]


def tunes_of(abc: str) -> dict[str, Hook]:
    """The tunes a recording's score can give: one for each kind of section it marks (its chorus, its verse…), and the
    whole of it, which is all a hum of one section has.  A finished song held whole in every chorus made a song of ten
    minutes, with a chorus's few words spread over all of it.  NoMelody when there are no notes at all."""
    whole = hook_of(abc)
    # Where the singing was heard as an instrument the tune is in Ins; otherwise Ins is the band, and no part of a tune.
    sung = instrumental._voice_has_notes(abc, "Vocal")
    head, sections = _marked(abc if sung else instrumental.tune_on_voice(abc))
    found: dict[str, tuple[int, str]] = {}
    tuneful = 0
    for name, body in sections:
        bars = sum(not _rests_only(bar) for bar in _voice_bars(head + body, "Vocal"))
        tuneful += bool(bars)
        if name in SUNG and bars and (name not in found or found[name][0] < min(FEW_BARS, bars)):
            found[name] = (bars, head + body)
    if tuneful < 2:
        return {WHOLE: whole}
    return {**{name: hook_of(found[name][1], as_sung=True) for name in SUNG if name in found}, WHOLE: whole}


def usual_tune(tunes: dict[str, Hook], role: str) -> str:
    """The one to begin with: a short recording whole, and of a longer one the section the tune is to be, or its likeliest."""
    if tunes[WHOLE].bars <= SHORT_TUNE:
        return WHOLE
    return role if role in tunes else next(iter(tunes))


# ------------------------------------------------ the words, and how long it comes to
ONLY_WORDS = "words"        # the structure that is the lyrics box as it stands, however little is in it


def words_for(text: str, preset: str, section: str) -> tuple[str, str]:
    """The words the plan is given, and what they are: a "song" (the box's own sections are the structure), "none" (the
    structure chosen, wordless), or the "tune"'s own: words of one section at most, which is what a hummed or sung bit
    gives when its words are heard.  Those go where the tune does, in the structure chosen: taken as the structure they
    made a whole song of one verse, 16 seconds of it."""
    text = (text or "").strip()
    tags = PRESETS.get(preset, PRESETS["standard"])
    if not text:
        return "\n\n".join(f"[{name}]" for name in tags), "none"
    if preset == ONLY_WORDS or sum(name in SUNG for name in lyrics.plan_names(text)) > 1:
        return text, "song"
    return lyrics.fill([re.sub(r" \d+$", "", name) for name in tags], {}, section, lyrics.sung_lines(text)), "tune"


# Bars the planner gives a section, the middle of what it has written for songs.
USUAL_BARS = {"intro": 9, "verse": 13, "pre-chorus": 8, "chorus": 12, "bridge": 9, "interlude": 8, "outro": 9}


def about_seconds(hook: Hook, section: str, words: str, bpm: int | None = None) -> float:
    """Roughly how long the song will be: the tune's bars wherever it goes, and the planner's usual number elsewhere."""
    bars = sum(hook.bars if name == section else USUAL_BARS.get(name, 8) for name in lyrics.plan_names(words))
    top, _, bottom = _field(hook.head, "M", "4/4").partition("/")
    quarters = 4.0 * int(top) / int(bottom) if top.isdigit() and bottom.isdigit() and int(bottom) else 4.0
    return bars * quarters * 60.0 / (bpm or hook.bpm or 120)


def section_name(role: str) -> str:
    """The section the hook fills, as the planner names it."""
    return "verse" if role == "verse" else "chorus"



VOICES = (voices.MALE, voices.FEMALE)


def _shift_octaves(line: str, octaves: int) -> str:
    """A line of music with every note written `octaves` higher (or lower).  Every note moves by
    the same amount, so an accidental still holds for the notes it held for, and chord symbols,
    decorations and inline fields are left as they are."""
    def move(found: re.Match) -> str:
        if not found.group("note"):
            return found.group(0)
        letter, marks = found.group("letter"), found.group("marks")
        height = (4 if letter.isupper() else 5) + marks.count("'") - marks.count(",") + octaves
        text = letter.lower() + "'" * (height - 5) if height >= 5 else letter.upper() + "," * (4 - height)
        return (found.group("acc") or "") + text
    return transpose.TOKEN.sub(move, line)


def fit_to_voice(hook: Hook, voice: str) -> tuple[Hook, int]:
    """The hook with its tune moved by whole octaves to where the chosen voice is sung, and by how
    many.  The render takes the singer from the octave the vocal line is written in (voices.py),
    so a man's tune hummed, or a guitar line played, between the two registers or below them
    would otherwise be sung by whoever the model chose."""
    notes = voices.read(hook.head + hook.body)["notes"]
    total = sum(note["length"] for note in notes)
    if not total:
        return hook, 0
    mean = sum(note["pitch"] * note["length"] for note in notes) / total
    octaves = voices._octaves(mean, voice)
    if not octaves:
        return hook, 0
    lines, voice_now = hook.body.split("\n"), ""
    for index, line in enumerate(lines):
        if line.startswith("V:"):
            voice_now = line[2:].split()[0] if line[2:].split() else ""
        elif voice_now == "Vocal":
            lines[index] = _shift_octaves(line, octaves)
    return Hook(head=hook.head, body="\n".join(lines), key=hook.key, bpm=hook.bpm, bars=hook.bars), octaves


def style_for_voice(style: str, voice: str) -> str:
    """The style with the chosen voice named, unless it names a singer already: the style's own
    words are the user's and win."""
    if any(voices._word(pattern, style) for pattern in
           (voices._MALE_STRONG, voices._FEMALE_STRONG, voices._MALE_WEAK, voices._FEMALE_WEAK)):
        return style
    return f"{style}, {voice} vocals" if style else f"{voice} vocals"


# ------------------------------------------------ a score written part of the way, carried on
# The piano roll's Continue: what is written so far is held note for note, as a tune's header is, and the planner
# writes on from it (the harmony node's hook_head, with no hook after it).
WORDLESS = {"intro", "interlude", "outro", "solo", "instrumental", "break", "silence"}


class NothingToWrite(ValueError):
    """Every section the words have is written already."""


class NoChords(ValueError):
    """No chord is named and none can be chosen: a plan held to that ran on for hundreds of bars."""


@dataclass
class Opening:
    text: str                # what the planner is held to, ending at a bar line or at the next section's name
    sections: list[str]      # every section of the finished score, the written ones first
    wanted: list[int]        # the syllables each of them has to be sung to; 0 for one already written, or not sung
    key: str
    bpm: int


def _sections_of(words: str, tune_only: bool) -> list[tuple[str, int]]:
    """The sections the words ask for, in order, each with about how many notes its lines want."""
    if tune_only:
        return [(name, 0) for name in lyrics.structure_names(words)]
    found = []
    for part in re.split(r"^(?=[ \t]*\[)", words or "", flags=re.M):
        names = lyrics.plan_names(part)
        if names:
            found.append((names[0], sum(voices.syllables(line) for line in lyrics.sung_lines(part))))
        elif found:                          # a tag that is no section ([male voice]): its lines are the section's
            found[-1] = (found[-1][0], found[-1][1] + sum(voices.syllables(line) for line in lyrics.sung_lines(part)))
    return found


def opening_of(abc: str, words: str, tune_only: bool = False, section_over: bool = False, unnamed: bool = False) -> Opening:
    """The start of a score as the planner is held to it, and the sections it is to end up with.

    `abc` is the part that is kept, as the roll writes it: the lines of words and the harmony lanes, which the
    planner has never seen, are left out.  `unnamed` is a score nobody has named the sections of: its first is the
    first the words have.  `section_over` says the section it ends in is finished, as does a tune with a note for
    every syllable of it; the next one's name is then written too, or the planner sings the same one again."""
    asked = _sections_of(words, tune_only)
    if not asked:
        raise ValueError("Write the lyrics first, with their section tags: the rest is written for them.")
    lines = (abc or "").split("\n")
    start = next((i + 1 for i, line in enumerate(lines) if line.startswith("K:")), len(lines))
    key = _field(abc, "K", "C")
    tempo = re.search(r"^Q:\s*(?:1/4\s*=\s*)?(\d+)", abc or "", re.M)
    bpm = int(tempo.group(1)) if tempo else 120
    head = ["X:1", "T:", f"M:{_field(abc, 'M', '4/4')}", f"L:{_field(abc, 'L', '1/16')}", f"Q:1/4={bpm}", VOCAL_LINE, INS_LINE, f"K:{key}"]
    body, names, lane = [], [], ""
    for line in lines[start:]:
        if line.startswith("%"):
            name = re.sub(r"\s*\d+$", "", line.lstrip("% ").strip().lower()) or "verse"
            if unnamed and not names:
                name = asked[0][0]
            names.append(name)
            body.append(f"% {name}")
            lane = ""
        elif line.startswith("V:"):
            lane = (line[2:].split() or [""])[0]
            if lane in ("Vocal", "Ins"):
                body.append(f"V: {lane}")
        elif lane in ("Vocal", "Ins") and line.strip() and not line.startswith("w:"):
            body.append(line)
    # Which of the words' sections are written: in order, past an intro or a break the words have no tag for.
    done = 0
    for name in names:
        if done < len(asked) and name == asked[done][0]:
            done += 1
        elif name not in WORDLESS and done < len(asked):
            done += 1
    text = "\n".join(head + body) + "\n"
    last = names[-1] if names else ""
    if not section_over and not tune_only and last and last not in WORDLESS and done:
        wanted = asked[done - 1][1]
        tail = text[text.rindex(f"% {last}\n"):]
        section_over = bool(wanted) and score.sung_notes("\n".join(head) + "\n" + tail) >= wanted
    coming = [name for name, _ in asked[done:]]
    if section_over and not coming:
        raise NothingToWrite("Every section of the lyrics is written already. Move the playhead to where the rest should be written again.")
    text = with_chords(text)
    if not re.search(r'"[A-G][#b]?[^"\n]{0,10}"', text):
        raise NoChords("Name a chord above the first bar, then press Continue again.")
    if section_over:
        text += f"% {coming[0]}\n"
    wanted = [0] * len(names) + [count for _, count in asked[done:]]
    if names and not section_over and last not in WORDLESS and done:
        wanted[len(names) - 1] = asked[done - 1][1]
    return Opening(text=text, sections=names + coming, wanted=wanted, key=key, bpm=bpm)


PLENTY = 2.0             # notes to a syllable: a melisma has more now and then, a whole section seldom
ROOM = 40                # and this many are never too many: one short line sung over and over is a chorus too


def fullness(abc: str, wanted: list[int]) -> float:
    """How well the worst section written for words holds them, 1 at best: its notes to a syllable where it has too
    few (YuE2 now and then gives a verse two bars, and its words are then lost), and as much below 1 where it has far
    more than they need (or writes the rest of a song as one chorus, sung on with no words)."""
    head, *parts = re.split(r"^%.*\n", abc, flags=re.M)
    held = [(score.sung_notes(head + part), count) for part, count in zip(parts, wanted) if count]
    return min((min(1.0, notes / count, max(PLENTY * count, ROOM) / max(notes, 1)) for notes, count in held), default=1.0)
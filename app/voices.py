"""Who sings: a man, a woman or both, as cue lines in the lyrics ask.

The render does not take the singer from a cue line.  It sings the plan's vocal line an
octave below where it is written, and the register decides the voice: a phrase written low
comes out as a man, one written an octave higher as a woman.  The planner, left alone, writes
a verse in two octaves and changes about every four lines, whatever the cues say.

So the cues are kept on the plan itself.  Each phrase of the vocal line (a run of notes
between rests) is matched to the lyric lines it carries, and moved by whole octaves into the
register of the voice cued for them.  Nothing else in the plan changes: the notes, their
lengths, the chords and the other voice are as the planner wrote them.

Where both voices are cued the line is put where a woman sings, and the model is left to bring
the second voice in, as it often does in a chorus.  Writing the notes as octave pairs was tried
and does bring both voices, but the model takes each pair for two notes: it runs through the
words too soon and makes up lines to fill the rest.  Doubling only the held notes spared the
words in one song and not in another.  A pair found in a cued phrase, from a score fitted that
way, is put back to its upper note.

Who sings a line stays partly chance: the same fitted score, rendered again with another seed,
has given a line to the other voice."""
from __future__ import annotations

import re
from typing import Any

from . import lyrics
from . import music
from . import transpose

MALE, FEMALE, BOTH = "male", "female", "both"

# A stretch of melody is judged by the mean pitch it is written at, weighted by length (MIDI numbers,
# C4 = 60).  The planner writes in two clusters, around C4 to G4 and an octave above; the lower is sung
# by a man and the upper by a woman.  Between them, around A4 to B4, the same notes have been sung by
# either (measured: a woman's lines left there were a man's in three renders of five), so a cued
# stretch found there is moved out: down for a man, up for a woman.  Written well above the staff a
# woman still sings it, lower than written.
MALE_TOP = 69.0
MALE_FLOOR = 53.0
FEMALE_FLOOR = 72.0
FEMALE_TOP = 86.0
# Phrases whose means are within this many semitones of each other are one stretch of tune and move
# together, so a melody is never broken in the middle to make a point about a single phrase.
LEAP = 7.0

# A song one person sings is another matter: there the style decides who it is, and the planner writes for either in
# much the same place.  Of a library's songs with "male vocal" in the style, nine in ten are written between 64 and 77,
# and those for a woman between 69 and 86, each sung an octave lower.  A tune is moved only from outside these, so that
# one already sung well by a man is not put an octave under him.
ALONE = {MALE: (57.0, 77.0), FEMALE: (69.0, 86.0)}

# ------------------------------------------------------------------ the cues in the lyrics
_MALE_STRONG = r"male|masculine?|masculin[eo]?|m[aä]nnlich"
_FEMALE_STRONG = r"female|feminine?|f[eé]minine?|femenin[ao]|weiblich"
_MALE_WEAK = r"man|men|boy|boys|him|he|baritone|tenor|homme|hombre|mann"
_FEMALE_WEAK = r"woman|women|girl|girls|her|she|soprano|alto|femme|mujer|frau"
_BOTH = r"both|duet|duo|together|unison|ensemble|tous les deux"
_SINGING = r"voice|voices|vocal|vocals|sing|sings|singer|singers|singing|voix|voz|stimme"
_SECTION = re.compile(r"(?i)\b(pre[- ]?chorus|chorus|refrain|hook|verse|bridge|intro|outro|coda|interlude|solo|break|instrumental)\b")
_WHOLE = re.compile(r"^\s*(?:\[(?P<square>[^\]]*)\]|\((?P<round>[^)]*)\))\s*$")


def _word(pattern: str, text: str) -> bool:
    return re.search(rf"(?i)(?<![\w]){'(?:' + pattern + ')'}(?![\w])", text) is not None


def cue_of(line: str) -> str | None:
    """The voice a line of the lyrics asks for, when the line is a cue: a whole line in square
    brackets or in parentheses that names a voice.  A sung line never is one, and a line in
    parentheses has to say so plainly ("male voice", "the woman sings"), since backing words are
    written that way too."""
    found = _WHOLE.match(line or "")
    if not found:
        return None
    square = found.group("square") is not None
    text = found.group("square") if square else found.group("round")
    # In square brackets, or beside a word for singing, the everyday words count too: "[Him]", "(the woman sings)".
    plain = square or _word(_SINGING, text)
    male = _word(_MALE_STRONG, text) or (plain and _word(_MALE_WEAK, text))
    female = _word(_FEMALE_STRONG, text) or (plain and _word(_FEMALE_WEAK, text))
    if (male and female) or (plain and _word(_BOTH, text)):
        return BOTH
    return MALE if male else FEMALE if female else None


def section_of(line: str) -> str | None:
    """The kind of section a bracketed line opens ("[Verse 2]" is a verse), or None."""
    found = _WHOLE.match(line or "")
    if not found or found.group("square") is None:
        return None
    named = _SECTION.search(found.group("square"))
    if not named:
        return None
    return lyrics.canonical_tag(named.group(1))


_VOWELS = re.compile(r"[aeiouyàâäáãåæéèêëíìîïóòôöõœúùûüÿ]+", re.I)
_CJK = re.compile("[\u3040-\u30ff\u3400-\u9fff\uac00-\ud7af]")   # kana, Han, Hangul


def syllables(line: str) -> int:
    """About how many notes a line wants: one for each run of vowels, or each character of a
    script that writes a syllable to a character."""
    count = 0
    for word in re.findall(r"[^\s\-—–]+", line or ""):
        cjk = len(_CJK.findall(word))
        count += cjk if cjk else max(1, len(_VOWELS.findall(word)))
    return count


def sung_lines(lyrics: str) -> list[dict[str, Any]]:
    """The lines that are sung, in order, each with the voice cued for it and the section it is in.
    A cue holds until the next cue or the next section: a section that says nothing is left to the plan."""
    out: list[dict[str, Any]] = []
    cue, section = None, None
    for raw in (lyrics or "").splitlines():
        line = raw.strip()
        if not line:
            continue
        opened, asked = section_of(line), cue_of(line)
        if opened:
            section, cue = opened, asked
            continue
        if asked:
            cue = asked
            continue
        if _WHOLE.match(line) and _WHOLE.match(line).group("square") is not None:
            continue   # another direction in brackets: "[strings]"
        out.append({"text": line, "cue": cue, "section": section, "syllables": syllables(line)})
    return out


def has_cues(lyrics: str) -> bool:
    return any(cue_of(line) for line in (lyrics or "").splitlines())


# ------------------------------------------------------------------ the plan's vocal line
_TOKEN = re.compile(
    r'(?P<quote>"(?:[^"\\]|\\.)*")|(?P<deco>![^!\n]*!)|(?P<inline>\[[A-Za-z]:[^\]]*\])'
    r"|(?P<comment>%.*$)"
    r"|(?P<chord>\[(?P<inside>[^\]\n|:]*)\])"
    r"|(?P<note>(?P<acc>\^\^|\^|__|_|=)?(?P<letter>[A-Ga-g])(?P<marks>[,']*))"
    r"|(?P<rest>[zx])|(?P<bars>Z)|(?P<bar>\|)"
)
_MEMBER = re.compile(r"(?P<acc>\^\^|\^|__|_|=)?(?P<letter>[A-Ga-g])(?P<marks>[,']*)(?P<len>[\d/]*)")
_LENGTH = re.compile(r"(\d*)((?:/\d*)*)")
_FIELD = re.compile(r"^[A-Za-z]:")
_ACC = music.ACCIDENTAL_DELTA
_units = music.parse_abc_length
_height = music.abc_note_octave
_spelled = music.midi_to_abc_spelling


def _fraction(text: str, default: float) -> float:
    found = re.match(r"\s*(\d+)\s*/\s*(\d+)", text or "")
    return int(found.group(1)) / int(found.group(2)) if found and int(found.group(2)) else default


def read(abc: str) -> dict[str, Any]:
    """The vocal line as its notes in order.  Each note knows where it is written in the text,
    how long it is, how long the rest before it was, and which section it is in."""
    lines = (abc or "").split("\n")
    unit, meter, voice, section = 1 / 8, 1.0, "", None
    notes: list[dict[str, Any]] = []
    rest = 0.0
    for index, raw in enumerate(lines):
        line = raw.rstrip("\r")
        stripped = line.strip()
        if stripped.startswith("%"):
            section = stripped.lstrip("%").strip().lower() or section
            continue
        if stripped.startswith("V:"):
            voice = stripped[2:].split()[0] if stripped[2:].split() else ""
            continue
        if _FIELD.match(stripped):
            if stripped.startswith("L:"):
                unit = _fraction(stripped[2:], unit)
            elif stripped.startswith("M:"):
                meter = _fraction(stripped[2:], meter)
            continue
        if voice != "Vocal":
            continue
        for found in _TOKEN.finditer(line):
            if found.group("inline"):
                field = found.group("inline")[1:-1]
                if field.startswith("M:"):
                    meter = _fraction(field[2:], meter)
                elif field.startswith("L:"):
                    unit = _fraction(field[2:], unit)
                continue
            if found.group("rest"):
                rest += _units(line[found.end():]) * unit
            elif found.group("bars"):
                rest += _units(line[found.end():]) * meter
            elif found.group("chord") or found.group("note"):
                if found.group("chord"):
                    members = [m for m in _MEMBER.finditer(found.group("inside")) if m.group("letter")]
                    if not members:
                        continue
                    parts = [{"acc": m.group("acc") or "", "letter": m.group("letter"), "marks": m.group("marks"),
                              "len": m.group("len")} for m in members]
                    inner = _units(parts[0]["len"]) if parts[0]["len"] else 1.0
                    length = inner * _units(line[found.end():]) * unit
                else:
                    parts = [{"acc": found.group("acc") or "", "letter": found.group("letter"),
                              "marks": found.group("marks"), "len": ""}]
                    length = _units(line[found.end():]) * unit
                top = max(parts, key=lambda p: (_height(p["letter"], p["marks"]), transpose.BASE[p["letter"].upper()]))
                tail = line[found.end():]
                notes.append({
                    "line": index, "start": found.start(), "end": found.end(), "parts": parts, "top": top,
                    "chord": bool(found.group("chord")),
                    "pitch": 12 * (_height(top["letter"], top["marks"]) + 1) + transpose.BASE[top["letter"].upper()],
                    "length": length, "rest_before": rest, "section": section,
                    "tied": bool(transpose.TIE_AFTER.match(tail)),
                })
                rest = 0.0
    return {"lines": lines, "notes": notes, "quarter": 0.25}


def phrases(notes: list[dict[str, Any]], gap: float) -> list[list[dict[str, Any]]]:
    """The notes as phrases: a new one wherever the rests before a note come to `gap` or more."""
    out: list[list[dict[str, Any]]] = []
    for note in notes:
        if not out or note["rest_before"] >= gap:
            out.append([])
        out[-1].append(note)
    return out


def _mean(phrase: list[dict[str, Any]]) -> float:
    total = sum(n["length"] for n in phrase) or 1.0
    return sum(n["pitch"] * n["length"] for n in phrase) / total


def _onsets(phrase: list[dict[str, Any]]) -> int:
    """The notes a phrase gives words to: one tied on from the note before carries none."""
    count, tied = 0, False
    for note in phrase:
        count += 0 if tied else 1
        tied = note["tied"]
    return max(count, 1)


def _section(phrase: list[dict[str, Any]]) -> str | None:
    """The section most of a phrase is in: one often starts with a pickup in the bar before."""
    seen: dict[str | None, int] = {}
    for note in phrase:
        seen[note["section"]] = seen.get(note["section"], 0) + 1
    name = max(seen, key=lambda key: seen[key])
    if not name:
        return None
    found = _SECTION.search(name)
    if not found:
        return name
    return lyrics.canonical_tag(found.group(1))


# ------------------------------------------------------------------ which phrase carries which line
SPLIT = 2.0          # a line sung as two phrases, or two lines in one
SKIP = 8.0           # a line never sung, or a phrase with no line of its own
ELSEWHERE = 8.0      # a line in a section of another name than the lyrics give it


def match(lines: list[dict[str, Any]], groups: list[list[dict[str, Any]]]) -> tuple[list[list[int]], list[bool], float]:
    """For each phrase, the lyric lines it carries (usually one), found for the whole song at once:
    the lines in order, the phrases in order, each line where its syllables fit the notes best.
    Also, for each phrase, whether it is one line sung as one phrase, which is as sure as this gets."""
    n, m = len(lines), len(groups)
    size = [_onsets(g) for g in groups]
    place = [_section(g) for g in groups]
    want = [line["syllables"] for line in lines]

    def away(i: int, j: int) -> float:
        """A plan may name a section otherwise than the lyrics do, but lines the plan never reached
        are left unsung rather than pushed onto the phrases of another section."""
        a, b = lines[i]["section"], place[j]
        return ELSEWHERE if a and b and a != b else 0.0

    best = [[float("inf")] * (m + 1) for _ in range(n + 1)]
    back: list[list[tuple[int, int] | None]] = [[None] * (m + 1) for _ in range(n + 1)]
    best[0][0] = 0.0
    for i in range(n + 1):
        for j in range(m + 1):
            here = best[i][j]
            if here == float("inf"):
                continue
            steps = []
            if i < n and j < m:
                steps.append((1, 1, abs(want[i] - size[j]) + away(i, j)))
            if i < n and j + 1 < m:
                steps.append((1, 2, abs(want[i] - size[j] - size[j + 1]) + SPLIT + away(i, j)))
            if i + 1 < n and j < m:
                steps.append((2, 1, abs(want[i] + want[i + 1] - size[j]) + SPLIT + away(i, j)))
            if i < n:
                steps.append((1, 0, SKIP))
            if j < m:
                steps.append((0, 1, SKIP))
            for di, dj, cost in steps:
                if here + cost < best[i + di][j + dj]:
                    best[i + di][j + dj] = here + cost
                    back[i + di][j + dj] = (di, dj)
    carried: list[list[int]] = [[] for _ in range(m)]
    plain = [False] * m
    i, j = n, m
    while (i, j) != (0, 0):
        di, dj = back[i][j]
        if di and dj:
            for phrase in range(j - dj, j):
                carried[phrase] = list(range(i - di, i))
                plain[phrase] = (di, dj) == (1, 1)
        i, j = i - di, j - dj
    return carried, plain, best[n][m]


def voices_of(abc: str, lyrics: str) -> tuple[dict[str, Any], list[list[dict[str, Any]]], list[str | None]]:
    """The plan read, its vocal line in phrases, and the voice cued for each phrase (None where
    no cue reaches it).  The length of rest that parts two phrases is whichever fits the lines best."""
    plan = read(abc)
    lines = sung_lines(lyrics)
    notes = plan["notes"]
    if not notes or not lines:
        return plan, [], []
    chosen: tuple[float, list[list[dict[str, Any]]], list[list[int]], list[bool]] | None = None
    for quarters in (0.5, 0.75, 1.0, 1.5, 2.0):
        groups = phrases(notes, quarters * plan["quarter"])
        carried, plain, cost = match(lines, groups)
        if chosen is None or cost < chosen[0]:
            chosen = (cost, groups, carried, plain)
    _, groups, carried, plain = chosen
    cues: list[str | None] = []
    for held in carried:
        asked = [lines[i]["cue"] for i in held if lines[i]["cue"]]
        cues.append(asked[0] if asked else None)
    return plan, groups, _settled(groups, cues, plain)


def _settled(groups: list[list[dict[str, Any]]], cues: list[str | None], plain: list[bool]) -> list[str | None]:
    """The cues with a change of voice set on the plan's own change of register when that is one
    phrase away and the count is not to be trusted there.  Where lines are sung in halves, or two
    to a phrase, syllables place a line only to within a phrase; the melody says exactly where one
    voice stops and the next begins, and a phrase left on the wrong side would be torn from its
    tune.  Where each line is plainly one phrase, the count stands."""
    out = list(cues)
    height = [_mean(g) for g in groups]

    def leap(k: int) -> bool:      # between phrase k - 1 and phrase k
        return 0 < k < len(groups) and abs(height[k] - height[k - 1]) >= LEAP

    for k in range(1, len(out)):
        if not out[k] or not out[k - 1] or out[k] == out[k - 1] or leap(k) or (plain[k] and plain[k - 1]):
            continue
        later = leap(k + 1) and k + 1 < len(out) and cues[k + 1] == cues[k]
        earlier = leap(k - 1) and k >= 2 and cues[k - 2] == cues[k - 1]
        if later and not earlier:
            out[k] = out[k - 1]
        elif earlier and not later:
            out[k - 1] = out[k]
    return out


# ------------------------------------------------------------------ moving the phrases
def _octaves(mean: float, cue: str) -> int:
    """How many octaves to move a stretch of tune written at `mean` so it sits where its voice is sung."""
    moved = 0
    if cue == MALE:
        while mean + 12 * moved > MALE_TOP:
            moved -= 1
        while mean + 12 * moved < MALE_FLOOR and mean + 12 * (moved + 1) <= MALE_TOP:
            moved += 1
    else:   # a woman, or both: she leads
        while mean + 12 * moved < FEMALE_FLOOR:
            moved += 1
        while mean + 12 * moved > FEMALE_TOP and mean + 12 * (moved - 1) >= FEMALE_FLOOR:
            moved -= 1
    return moved


def octaves_alone(mean: float, voice: str) -> int:
    """How many octaves to move a whole tune written at `mean` for one man or one woman to sing (see ALONE)."""
    low, high = ALONE[voice]
    moved = 0
    while mean + 12 * moved >= high:
        moved -= 1
    while mean + 12 * moved < low:
        moved += 1
    return moved


def moves(groups: list[list[dict[str, Any]]], cues: list[str | None]) -> list[int]:
    """The octaves each phrase moves by.  Neighbouring phrases of one voice that sit together are a
    stretch of tune and are judged, and moved, as one: the planner's habit is a whole run of lines
    an octave up, and that run comes down as it went up."""
    out = [0] * len(groups)
    start = 0
    while start < len(groups):
        end = start + 1
        if cues[start]:
            while (end < len(groups) and cues[end] == cues[start]
                   and abs(_mean(groups[end]) - _mean(groups[end - 1])) < LEAP):
                end += 1
            notes = [note for group in groups[start:end] for note in group]
            out[start:end] = [_octaves(_mean(notes), cues[start])] * (end - start)
        start = end
    return out


def _key_at(lines: list[str]) -> dict[int, dict[str, int]]:
    """The key signature in force on each line of the text."""
    out, key = {}, transpose.signature(0)
    for index, raw in enumerate(lines):
        stripped = raw.strip()
        if stripped.startswith("K:"):
            found, _ = transpose._key_and_rest(stripped)
            if found:
                key = transpose.signature(found[2])
        out[index] = key
    return out


def fit(abc: str, lyrics: str) -> tuple[str, dict[str, Any] | None]:
    """The plan with every cued phrase of its vocal line in the register of its voice, and what
    was done.  A plan already as cued comes back unchanged, so this can be run again at any time;
    lyrics with no cues leave the plan alone and return no summary."""
    if not has_cues(lyrics) or not (abc or "").strip():
        return abc, None
    plan, groups, cues = voices_of(abc, lyrics)
    summary = {"phrases": 0, "moved": 0, "singled": 0, MALE: 0, FEMALE: 0, BOTH: 0}
    wanted: dict[int, int] = {}     # id(note) -> octaves to move it by
    for group, cue, moved in zip(groups, cues, moves(groups, cues)):
        if not cue:
            continue
        summary["phrases"] += 1
        summary[cue] += 1
        if moved:
            summary["moved"] += 1
        for note in group:
            summary["singled"] += 1 if len(note["parts"]) > 1 else 0
            wanted[id(note)] = moved
    if not wanted:
        return abc, summary
    lines = list(plan["lines"])
    keys = _key_at(lines)
    by_line: dict[int, list[dict[str, Any]]] = {}
    for note in plan["notes"]:
        by_line.setdefault(note["line"], []).append(note)
    changed = False
    for index, notes in by_line.items():
        new = _rewrite(lines[index], notes, wanted, keys[index])
        if new != lines[index]:
            lines[index], changed = new, True
    summary["changed"] = changed
    return ("\n".join(lines) if changed else abc), summary


def register_of(abc: str) -> str | None:
    """Which voice register (`male` or `female`) a score's vocal line sits in, or None when it has no vocal notes."""
    notes = read(abc or "")["notes"]
    if not notes:
        return None
    mean = _mean(notes)
    if mean <= MALE_TOP:
        return MALE
    if mean >= FEMALE_FLOOR:
        return FEMALE
    return MALE if mean < (MALE_TOP + FEMALE_FLOOR) / 2.0 else FEMALE


def named_in(style: str) -> str | None:
    """The one voice a style names, `male` or `female`; None for neither, and for both."""
    man, woman = _word(_MALE_STRONG, style or ""), _word(_FEMALE_STRONG, style or "")
    return None if man == woman else MALE if man else FEMALE


def octaves_to_fit(abc: str, voice: str) -> int:
    """How many octaves a score's Vocal line has to move for one `voice` (`male` or `female`) to sing it: none where
    they sing it already (ALONE)."""
    notes = read(abc or "")["notes"]
    return octaves_alone(_mean(notes), voice) if notes else 0


def octaves_between(abc: str, other: str) -> int | None:
    """How many octaves a score's Vocal line is under another's, when both are one tune (in any key); else None."""
    here, there = ([note["pitch"] for note in read(text or "")["notes"]] for text in (abc, other))
    apart = {b - a for a, b in zip(here, there)}
    return round(apart.pop() / 12) if len(here) == len(there) and len(apart) == 1 else None


def move_octaves(abc: str, moved: int) -> str:
    """The whole Vocal line moved by octaves.  Preserves chords, bar-local accidentals, key signatures, lyric
    alignment lines (`w:`), and accompaniment voices."""
    if not moved:
        return abc
    plan = read(abc)
    notes = plan["notes"]
    wanted = {id(note): moved for note in notes}
    lines = list(plan["lines"])
    keys = _key_at(lines)
    by_line: dict[int, list[dict[str, Any]]] = {}
    for note in notes:
        by_line.setdefault(note["line"], []).append(note)
    changed = False
    for index, line_notes in by_line.items():
        new = _rewrite(lines[index], line_notes, wanted, keys[index], keep_chords=True)
        if new != lines[index]:
            lines[index], changed = new, True
    return "\n".join(lines) if changed else abc


def _members(note: dict[str, Any], octaves: int | None, keep_chords: bool = False) -> list[tuple[dict[str, Any], int]]:
    """The pitches a note is written as, each as (the part it comes from, its octave): as it
    stands, or, in a cued phrase, its top note alone, moved (or every chord member when `keep_chords`)."""
    if octaves is None:
        return [(part, _height(part["letter"], part["marks"])) for part in note["parts"]]
    if keep_chords:
        return [(part, _height(part["letter"], part["marks"]) + octaves) for part in note["parts"]]
    return [(note["top"], _height(note["top"]["letter"], note["top"]["marks"]) + octaves)]


def _rewrite(line: str, notes: list[dict[str, Any]], wanted: dict[int, int], key: dict[str, int],
             keep_chords: bool = False) -> str:
    """One line of the vocal part with its notes moved.  An accidental holds for a pitch in its
    own octave to the end of the bar, so in a bar where anything moves every note is written to
    mean what it meant before; a bar where nothing moves is left exactly as it was."""
    at = {note["start"]: note for note in notes}
    pieces: list[tuple[int, int, str]] = []
    bar: list[dict[str, Any]] = []
    heard: dict[tuple[str, int], int] = {}

    def spelling(members: list[tuple[dict[str, Any], int]]) -> list[tuple[str, int]]:
        return sorted((part["letter"].upper(), octave) for part, octave in members)

    def close() -> None:
        if any(spelling(_members(n, None)) != spelling(_members(n, wanted.get(id(n)), keep_chords)) for n in bar):
            shown: dict[tuple[str, int], int] = {}
            for note in bar:
                out = []
                for part, octave in _members(note, wanted.get(id(note)), keep_chords):
                    letter, means = part["letter"].upper(), part["meant"]
                    sign = transpose.SYMBOL[means] if means != shown.get((letter, octave), key.get(letter, 0)) else ""
                    shown[(letter, octave)] = means
                    out.append(sign + _spelled(letter, octave) + part["len"])
                pieces.append((note["start"], note["end"], "[" + "".join(out) + "]" if len(out) > 1 else out[0]))
        bar.clear()
        heard.clear()

    for found in _TOKEN.finditer(line):
        if found.group("bar"):
            close()
        elif found.start() in at and (found.group("note") or found.group("chord")):
            note = at[found.start()]
            for part in note["parts"]:
                letter, octave = part["letter"].upper(), _height(part["letter"], part["marks"])
                # No sign written: the note means what the key, or a sign earlier in the bar, makes it.
                # ACCIDENTAL_DELTA reads "" as 0, a natural, which would mark every moved C of F# minor =C.
                said = _ACC.get(part["acc"]) if part["acc"] else None
                part["meant"] = said if said is not None else heard.get((letter, octave), key.get(letter, 0))
                if said is not None:
                    heard[(letter, octave)] = said
            bar.append(note)
    close()
    for start, end, text in sorted(pieces, reverse=True):
        line = line[:start] + text + line[end:]
    return line


def describe(summary: dict[str, Any] | None) -> str:
    """What fitting did, in a line for the page."""
    if summary is None:
        return "The lyrics have no voice cues."
    if not summary["phrases"]:
        return "No sung phrase could be matched to a cued line."
    if not summary.get("changed"):
        return "The voices are already as cued."
    done = []
    if summary["moved"]:
        done.append(f"{summary['moved']} phrase{'s' if summary['moved'] != 1 else ''} moved by an octave")
    if summary["singled"]:
        done.append(f"{summary['singled']} doubled note{'s' if summary['singled'] != 1 else ''} back to one")
    return "Voices fitted to the cues: " + ", ".join(done) + "."


# Notes for the band that are written among the words in brackets: nobody sings them.
_PLAYED_RE = re.compile(r"\b(?:chords?|synths?|synthesi[sz]ers?|rhodes|riff|instrumental|reverb|tape|vocal run|dry vocals?|ad.?libs?|half.time|double.time|build.?up|key change)\b", re.I)
# ...and words a singer may well sing, which are only notes where two come together
_MAYBE_RE = re.compile(r"\b(?:beat|drop|drums?|bass|guitars?|piano|strings|horns?|solo|delay|filter(?:ed)?|vocals?|harmon(?:y|ies)|tempo|fades?|fading|intro|outro|crackle|hiss)\b", re.I)
_LABEL_RE = re.compile(r"\b(?:whisper(?:ed|s|ing)?|spoken|shout(?:ed)?|softly|backing|both|all|male|female)\s*:\s*", re.I)


def spoken(words: str | None) -> str:
    """The words as they are sung, for a picture or a pair of lips: without the notes for the band in brackets, and
    without what says how a bracketed line is sung ("(Whisper: Stay)")."""
    text = re.sub(r"[(\[][^)\]]*(?:[)\]]|$)", lambda m: " " if _PLAYED_RE.search(m.group(0)) or len(_MAYBE_RE.findall(m.group(0))) > 1 else _LABEL_RE.sub("", m.group(0)), words or "")
    return " ".join(text.split())

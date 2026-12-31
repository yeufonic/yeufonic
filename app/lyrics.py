"""Lyric drafts from a short brief, written by a language model on the engine.

The prompt asks for YuE2's own layout: a title line, then sections tagged
[Verse], [Chorus] and so on.  parse() tidies what comes back, since a model can
still add a stray note or bold a heading, and says what is missing."""
from __future__ import annotations

import re

STRUCTURES = {
    "verse-chorus-bridge": ["Verse", "Chorus", "Verse", "Chorus", "Bridge", "Chorus"],
    "verse-chorus": ["Verse", "Chorus", "Verse", "Chorus"],
    "intro-outro": ["Intro", "Verse", "Chorus", "Verse", "Chorus", "Outro"],
    "story": ["Verse", "Verse", "Chorus", "Verse", "Chorus", "Outro"],
    "pop-pre-chorus": ["Verse", "Pre-Chorus", "Chorus", "Verse", "Pre-Chorus", "Chorus", "Bridge", "Chorus"],
    "hook-first": ["Chorus", "Verse", "Chorus", "Verse", "Chorus", "Bridge", "Chorus"],
    "short": ["Verse", "Chorus", "Verse", "Chorus", "Chorus"],
    "hip-hop": ["Intro", "Verse", "Chorus", "Verse", "Chorus", "Verse", "Outro"],
    "double-bridge": ["Verse", "Chorus", "Verse", "Chorus", "Bridge", "Bridge", "Chorus", "Chorus"],
    "interlude": ["Verse", "Chorus", "Interlude", "Verse", "Chorus", "Bridge", "Chorus"],
    "full-pop": ["Intro", "Verse", "Pre-Chorus", "Chorus", "Interlude", "Verse", "Pre-Chorus", "Chorus", "Outro"],
}
# What each shape suits, for the tooltip in the page.
HINTS = {
    "verse-chorus-bridge": "The classic song shape. Pop, rock, country and most radio songs.",
    "verse-chorus": "Short and direct. Folk, punk, country and early rock and roll.",
    "intro-outro": "Framed by an intro and an outro. Ballads, soft rock and singer-songwriter songs.",
    "story": "Two verses before the first hook. Story songs, folk, country and ballads.",
    "pop-pre-chorus": "Builds into each chorus. Modern pop, dance-pop, pop rock and K-pop.",
    "hook-first": "Opens on the hook. Streaming-era pop, indie pop and hip-hop hooks.",
    "short": "A tight, no-frills song. Punk, garage rock, rockabilly and folk.",
    "hip-hop": "Three verses with the hook between them. Rap, hip-hop, trap and R&B.",
    "double-bridge": "A long, building shape. Power ballads, progressive and symphonic rock, epic metal and musical theatre.",
    "interlude": "An instrumental break after the first chorus. Rock, pop rock and indie.",
    "full-pop": "Every part: intro, pre-choruses, an instrumental break and an outro. Pop and dance-pop.",
}
DEFAULT_STRUCTURE = "verse-chorus-bridge"
TAGS = {"verse", "chorus", "bridge", "intro", "outro", "pre-chorus", "interlude"}
# A section the planner plays as music alone: its tag stands by itself, with no lines under it.
INSTRUMENTAL = {"interlude"}
DEFAULT_LINES = 6

# How the lines should sound.  A model told "6 to 10 syllables, with rhymes" writes rhymed couplets of eight, which is
# iambic tetrameter, every time, so the default asks for the opposite and the choices change that one rule.
FEELS = {
    "natural": ("Natural", "Mix short and long lines in every verse: some of 3 to 6 syllables, some of 9 to 13, and let the stress "
                "fall as it would in speech. Rhyme some line ends, not every pair, and do not settle into a regular beat.",
                "Short and long lines mixed, with some rhymes and no steady beat."),
    "regular": ("Regular rhyme", "Keep lines singable: roughly 6 to 10 syllables, with rhymes at the ends of lines.",
                "Even lines that rhyme in pairs, the traditional shape."),
    "spoken": ("Spoken rhythm", "Write the way people talk and rap: conversational, with uneven lines of 5 to 14 syllables, "
               "internal rhymes and a steady groove of stressed words, not a regular da-DUM metre.",
               "Conversational and rhythmic, like speech or rap."),
    "loose": ("Loose rhyme", "Rhyme only some lines, and differently in each section: an ABCB pattern here, slant rhymes there, "
              "an unrhymed verse where it suits. Let line lengths differ a lot, from 4 to 13 syllables.",
              "Some rhymes, some slant rhymes, some none, and lines of very different length."),
    "punchy": ("Short and punchy", "Use short lines of 3 to 6 syllables, repeated phrases and hook-like turns. Rhyme is optional.",
               "Short lines and repeated phrases."),
    "flowing": ("Long and flowing", "Use long, flowing lines of 10 to 14 syllables that run on like a thought, "
                "with rhyme only now and then.",
                "Long lines that run on."),
}
DEFAULT_FEEL = "natural"
# The syllables a line aims for under each feel, shown beside its name in the page's list.
FEEL_SYLLABLES = {"natural": "3-13", "regular": "6-10", "spoken": "5-14", "loose": "4-13", "punchy": "3-6", "flowing": "10-14"}

PROMPT = """You are a songwriter. Write original lyrics for a song.

What it is about: {brief}
The music: {style}
Structure, in this order: {structure}

Rules:
- The first line is: Title: <the song title>
- Then each section starts with its tag alone on a line, in square brackets, exactly as listed: {tags}
- Put one blank line between sections.
- Verses and choruses have {lines} lines each. A bridge, intro or outro has 2 to 4 lines.{interlude}
- Every chorus uses the same words.
- {feel}
- The music description is for the sound only. Do not name instruments, genres or production in the lyrics.
- Use concrete images and plain words. Avoid cliches.
- Do not reuse lines from existing songs.
- Write in English unless the brief asks for another language.
- Output only the title and the lyrics. No notes, no explanations, no markdown."""


def plan_names(text: str) -> list[str]:
    """The section names a plan should follow, from a song's lyric tags in order: the planner writes an interlude
    where the lyrics say instrumental or name a solo with no words under it ([guitar solo]), and other tags (a verse
    number, a note) are not sections."""
    names = []
    lines = [line for line in (text or "").splitlines() if line.strip()]
    for i, line in enumerate(lines):
        found = re.fullmatch(r"\[\s*([A-Za-z -]+?)\s*(?:\d+)?\s*\]", line.strip())
        if not found:
            continue
        name = found.group(1).strip().lower()
        wordless = i + 1 == len(lines) or lines[i + 1].strip().startswith("[")
        if name == "instrumental" or (wordless and re.search(r"\bsolo$", name) and not re.search(r"\b(vocal|voice)\b", name)):
            name = "interlude"
        if name in TAGS:
            names.append(name)
    return names


def structure_names(text: str) -> list[str]:
    """The section names of an instrumental's structure, in order, whether one tag a line ([verse]) or timed tags on a
    line ([intro 0:00-0:15] [verse 0:15-0:45]); as plan_names, only names a plan can write."""
    names = []
    for found in re.finditer(r"\[\s*([A-Za-z -]+?)\s*(?:\d+)?\s*(?:\d+:\d+\s*-\s*\d+:\d+)?\s*\]", text or ""):
        name = found.group(1).strip().lower()
        name = "interlude" if name == "instrumental" else name
        if name in TAGS:
            names.append(name)
    return names


def sung_lines(text: str) -> list[str]:
    """The lines of a song's words, without its section tags."""
    return [line.strip() for line in (text or "").splitlines()
            if line.strip() and not re.fullmatch(r"\[[^\]]*\]", line.strip())]


def fill(sections: list[str], written: dict[str, list[list[str]]], given: str, lines: list[str]) -> str:
    """Words for these sections in order: `lines` in every chorus, or in the first verse, whichever `given` names, and
    what was `written` for the others.  A chorus written once is every chorus's; any other section nothing was written
    for keeps its tag alone."""
    left = {name: list(bodies) for name, bodies in written.items()}
    out, placed = [], False
    for name in sections:
        key = name.lower()
        if key == given and (key == "chorus" or not placed):
            body, placed = lines, True
        else:
            rest = left.get(key) or []
            body = rest.pop(0) if len(rest) > (key == "chorus") else rest[0] if rest else []
        out.append("\n".join([f"[{name}]", *body]))
    return "\n\n".join(out)


def to_write(sections: list[str], given: str | None) -> list[str]:
    """The sections still to be written when the chorus, or the first verse, is there already."""
    if given == "chorus":
        return [name for name in sections if name.lower() != "chorus"]
    first = next((i for i, name in enumerate(sections) if name.lower() == given), None)
    return [name for i, name in enumerate(sections) if i != first]


def with_given(draft: dict, sections: list[str], given: str, words: str) -> dict:
    """A draft with the words that were there already put back as they were, whatever the writer made of them."""
    lines = sung_lines(words)
    written: dict[str, list[list[str]]] = {}
    for part in draft["lyrics"].split("\n\n"):
        tag, *body = part.split("\n")
        written.setdefault(tag.strip("[]").lower(), []).append(body)
    # It was asked for the other sections alone.  A copy of the given words goes, wherever it put one, and so does a
    # first verse of its own where there is already one.
    told = [line.lower().strip(" .,!?") for line in lines]
    written = {name: [body for body in bodies if [line.lower().strip(" .,!?") for line in body] != told]
               for name, bodies in written.items()}
    if given == "chorus":
        written.pop(given, None)
    elif len(written.get(given) or []) >= sum(name.lower() == given for name in sections):
        written[given].pop(0)
    problems = list(draft["problems"])
    if any(not written.get(name.lower()) for name in to_write(sections, given) if name.lower() in ("verse", "chorus")):
        problems.append("a section was left without words")
    return {**draft, "lyrics": fill(sections, written, given, lines), "sections": list(sections), "problems": problems}


def clean_sections(sections: list[str]) -> list[str]:
    """The names a person put in the builder, as the tags the writer and the planner know; ValueError for any other."""
    out = []
    for name in sections:
        key = str(name).strip().lower()
        if key not in TAGS:
            raise ValueError(f"unknown section: {name}")
        out.append("Pre-Chorus" if key == "pre-chorus" else key.title())
    return out


def build_prompt(brief: str, style: str, structure: str, lines: int = DEFAULT_LINES,
                 sections: list[str] | None = None, feel: str = DEFAULT_FEEL,
                 given: str | None = None, given_section: str = "chorus") -> str:
    """The writer's prompt for a structure by name, or for a list of sections the person built.  With `given`, the
    chorus (or the first verse) is written already, and the rest is to go with it."""
    sections = clean_sections(sections) if sections else STRUCTURES.get(structure, STRUCTURES[DEFAULT_STRUCTURE])
    if given:
        # Only the others are asked for: told to copy the words out as well, Gemma wrote them as the chorus too.
        sections = to_write(sections, given_section)
    interlude = ""
    if any(name.lower() in INSTRUMENTAL for name in sections):
        interlude = ("\n- An Interlude is an instrumental passage: write its tag on a line of its own and no lines under it.")
    prompt = PROMPT.format(brief=" ".join(brief.split()), style=" ".join(style.split()) or "any",
                           structure=", ".join(sections), lines=lines, interlude=interlude,
                           feel=FEELS.get(feel, FEELS[DEFAULT_FEEL])[1],
                           tags=" ".join(f"[{name}]" for name in dict.fromkeys(sections)))
    if given:
        which = "chorus" if given_section == "chorus" else "first verse"
        prompt = prompt.replace("\n\nRules:\n", f"\n\nThe {which} is already written:\n" + "\n".join(sung_lines(given))
                                + f"\n\nDo not write the {which} again. Write only the sections in the structure above, to go with "
                                "it: the same subject, the same person singing, and new words that do not repeat its lines."
                                "\n\nRules:\n", 1)
        if given_section == "verse":
            # "The same words" was read as the verse's, which became the chorus.
            prompt = prompt.replace("- Every chorus uses the same words.", "- The chorus is not written yet. Write a new one, none of "
                                    "whose lines are in the first verse, and repeat it each time.", 1)
        prompt = prompt.replace("- Write in English unless the brief asks for another language.",
                                f"- Write in the language the {which} above is in.", 1)
    return prompt


def _tag(line: str) -> str | None:
    """'[Verse]', '**[verse 2]**' or 'Chorus:' as a section name; None for a lyric line."""
    bare = line.strip().strip("*_#").strip()
    match = re.fullmatch(r"\[([A-Za-z -]+?)(?:\s*\d+)?\]|([A-Za-z -]+?)(?:\s*\d+)?:", bare)
    if not match:
        return None
    name = (match.group(1) or match.group(2)).strip().lower()
    if name not in TAGS:
        return None
    return "Pre-Chorus" if name == "pre-chorus" else name.title()


def parse(text: str) -> dict:
    """{'title', 'lyrics', 'sections', 'problems'} from a model's reply."""
    title = None
    sections: list[tuple[str, list[str]]] = []
    for raw in (text or "").replace("\r", "").split("\n"):
        line = raw.strip()
        if not line or line.startswith("```"):
            continue
        if title is None and not sections and re.match(r"^\**\s*title\s*:", line, re.I):
            title = re.sub(r"^\**\s*title\s*:\s*", "", line, flags=re.I).strip("* \"'") or None
            continue
        tag = _tag(line)
        if tag:
            sections.append((tag, []))
        elif sections:
            sections[-1][1].append(line.strip("*_").strip())
        # Anything before the first section that is not the title is a preamble: dropped.
    # An interlude is music alone: its tag with no lines is a section, not an empty one.
    sections = [(name, lines) for name, lines in sections if lines or name.lower() in INSTRUMENTAL]
    problems = []
    if not sections:
        problems.append("no song sections")
    lyrics = "\n\n".join(f"[{name}]" + ("\n" + "\n".join(lines) if lines else "") for name, lines in sections)
    return {"title": title, "lyrics": lyrics, "sections": [name for name, _ in sections], "problems": problems}


_CANONICAL_SYNONYMS = {
    "prechorus": "pre-chorus",
    "pre chorus": "pre-chorus",
    "pre-chorus": "pre-chorus",
    "refrain": "chorus",
    "hook": "chorus",
    "coda": "outro",
    "ending": "outro",
    "solo": "bridge",
    "break": "bridge",
    "breakdown": "bridge",
    "interlude": "interlude",
}


def canonical_tag(name: str, keep: str | None = None) -> str:
    """Normalize any lyric section header name to a canonical lower-case tag."""
    low = (name or "").strip().lower()
    if not low:
        return keep or "verse"
    if low in _CANONICAL_SYNONYMS:
        return _CANONICAL_SYNONYMS[low]
    if low in TAGS:
        return low
    for tag in ("pre-chorus", "chorus", "bridge", "intro", "outro", "interlude", "verse"):
        if tag in low:
            return tag
    if "hook" in low or "refrain" in low:
        return "chorus"
    if "coda" in low:
        return "outro"
    return keep or "verse"


def guess_title(lyrics: str) -> str:
    """First real lyric line. Section and genre tags do not make a title."""
    for line in (lyrics or "").splitlines():
        text = line.strip()
        if not text or text[0] in "[#({":
            continue
        return text[:60]
    return ""


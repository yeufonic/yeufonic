"""Robust syllable splitting, phrase alignment, and ABC lyric embedding.

Aligns human lyrics to vocal melody notes within an ABC score so that YuE2
synthesizes sung vocals with syllable timing and pitch accuracy.
"""
from __future__ import annotations

import bisect
import hashlib
import json
import logging
import re
import subprocess
from pathlib import Path
from typing import Any

import numpy as np

from . import lyrics
from . import music
from . import voices

log = logging.getLogger("yeufonic.aligner")

def split_word_syllables(word: str) -> list[str]:
    """Split an English word into hyphenated syllables for singing notes.

    Preserves existing hyphens, trailing hyphens, leading/trailing punctuation,
    silent 'e' stems before suffixes (-ment, -ful, -less, -ly, -ness), and
    consonant-le patterns.
    """
    if not word:
        return []
    if "-" in word:
        parts = [p for p in word.split("-") if p]
        if not parts:
            return []
        ends_with_hyphen = word.endswith("-")
        return [p + "-" if i < len(parts) - 1 or ends_with_hyphen else p for i, p in enumerate(parts)]

    m = re.match(r"^([^a-zA-Z]*)([a-zA-Z\x27\u2019]+)([^a-zA-Z]*)$", word)
    if not m:
        return [word]
    prefix, core, suffix = m.group(1), m.group(2), m.group(3)
    if len(core) <= 3:
        return [word]

    # Syllabic -n't contractions (isn't, didn't, doesn't, wasn't, couldn't, would't, haven't, mustn't): two syllables,
    # while one-syllable contractions (don't, can't, won't, aren't, weren't, ain't) stay intact.
    nt_m = re.match(r"^(.+(?:[dsvz]|ve|st|ght))(n['\u2019]t)$", core, re.IGNORECASE)
    if nt_m:
        head = split_word_syllables(nt_m.group(1))
        head[0] = prefix + head[0]
        head[-1] = head[-1] + "-"
        return head + [nt_m.group(2) + suffix]

    vowels = list(re.finditer(r"[aeiouy]+", core, re.IGNORECASE))
    if len(vowels) <= 1:
        return [word]

    indices = [{"start": vm.start(), "end": vm.end(), "str": vm.group(0)} for vm in vowels]
    forced_cut = None
    lower_core = core.lower()

    if len(indices) > 1:
        last_v = indices[-1]
        # Silent trailing 'e' (e.g. dance, love, alone, life, take, Jude)
        if last_v["end"] == len(core) and last_v["str"].lower() == "e":
            is_cons_le = len(core) >= 3 and lower_core[-2] == "l" and not re.search(r"[aeiouy]", lower_core[-3])
            if not is_cons_le:
                indices.pop()
        # Silent 'e' in '-ed' unless preceded by 't' or 'd' (e.g. walked vs waited)
        elif last_v["end"] == len(core) - 1 and lower_core.endswith("ed"):
            before_e = lower_core[-3] if len(lower_core) >= 3 else ""
            if before_e and before_e not in ("t", "d"):
                indices.pop()
        # Silent 'e' before a final s or 's (e.g. wakes, times, there's), but sounded after s, x, z, c, g, ch or sh
        # (dances, boxes, pages, wishes) and in a consonant-le (tables)
        elif last_v["str"].lower() == "e" and re.search(r"[^aeiouy]e(s|'s|\u2019s)$", lower_core) \
                and last_v["end"] == len(core) - len(re.search(r"(s|'s|\u2019s)$", lower_core).group(0)):
            before = lower_core[last_v["start"] - 1]
            two = lower_core[max(0, last_v["start"] - 2):last_v["start"]]
            cons_le = before == "l" and last_v["start"] >= 2 and not re.match(r"[aeiouy]", lower_core[last_v["start"] - 2])
            if before not in "sxzcg" and two not in ("ch", "sh") and not cons_le:
                indices.pop()
        # Silent 'e' before suffixes -ment, -ful, -less, -ly, -ness (e.g. movement, lovely, careful)
        else:
            suf_m = re.match(r"^([a-z]+[aeiouy][a-z]*e)(ment|ful|less|ly|ness)$", lower_core)
            if suf_m:
                e_pos = len(suf_m.group(1)) - 1
                for vi, idx_item in enumerate(indices):
                    if idx_item["start"] == e_pos and idx_item["str"].lower() == "e":
                        indices.pop(vi)
                        forced_cut = e_pos + 1
                        break

    if len(indices) <= 1:
        return [word]

    cuts = []
    if forced_cut is not None:
        cuts.append(forced_cut)
    else:
        for i in range(len(indices) - 1):
            v1_end = indices[i]["end"]
            v2_start = indices[i + 1]["start"]
            num_cons = v2_start - v1_end
            if num_cons <= 1:
                cuts.append(v1_end)
            elif num_cons == 2:
                pair = lower_core[v1_end:v2_start]
                if pair in ("th", "ch", "sh", "ph", "wh", "ck", "qu"):
                    cuts.append(v1_end)
                else:
                    cuts.append(v1_end + 1)
            else:
                cuts.append(v1_end + 1)

    syllables = []
    last_idx = 0
    for c in cuts:
        if 0 < c < len(core):
            syllables.append(core[last_idx:c] + "-")
            last_idx = c
    if last_idx < len(core):
        syllables.append(core[last_idx:])

    if not syllables:
        return [word]
    syllables[0] = prefix + syllables[0]
    syllables[-1] = syllables[-1] + suffix
    return syllables


def extract_lyrics_sections(lyrics_text: str) -> list[dict[str, Any]]:
    """Partition lyrics into tagged sections (verse, chorus, bridge, etc.).

    Filters scraper artifacts and stitches dangling connector clauses across section headers.
    """
    sections: list[dict[str, Any]] = []
    current_sec: dict[str, Any] = {"name": "", "lines": []}
    raw_lines = (lyrics_text or "").splitlines()
    skipping_scraper = False

    for r in raw_lines:
        line = r.strip()
        if not line:
            if skipping_scraper:
                skipping_scraper = False
            continue
        tag_match = re.match(
            r"^(?:(?:\*{1,2}\s*)?\[([^\]]+)\](?:\s*\*{1,2})?|(?:#{1,6}|\*{1,2})\s*([A-Za-z]+(?:\s+[A-Za-z0-9_-]+)*)\s*(?:\*{1,2})?)$",
            line,
        )
        if tag_match:
            skipping_scraper = False
            sec_name = (tag_match.group(1) or tag_match.group(2)).strip()
            pending_dangling = None
            if current_sec["lines"]:
                last_line = current_sec["lines"][-1]
                if re.search(r"\b(?:the|a|an|and|to|it|of|in|that|with|for|or|as|by|on|at|so)\s*$", last_line, re.I):
                    pending_dangling = current_sec["lines"].pop()
            if current_sec["name"] or current_sec["lines"]:
                sections.append(current_sec)
            current_sec = {"name": sec_name, "lines": []}
            if pending_dangling:
                current_sec["pending_prefix"] = pending_dangling
        else:
            if re.match(r"^(\d+\s+Contributors?|Embed|\d+\s+Translations?)$", line, re.I):
                continue
            if re.match(r"^You might also like", line, re.I):
                skipping_scraper = True
                continue
            if skipping_scraper:
                continue
            if "pending_prefix" in current_sec:
                prefix = current_sec.pop("pending_prefix")
                if re.match(r"^[a-z]", line):
                    line = prefix + " " + line
                else:
                    current_sec["lines"].append(prefix)
            current_sec["lines"].append(line)

    if "pending_prefix" in current_sec:
        current_sec["lines"].insert(0, current_sec.pop("pending_prefix"))
    if current_sec["name"] or current_sec["lines"]:
        sections.append(current_sec)
    return sections


def tokenize_lyric_lines(lines: list[str]) -> list[str]:
    """Break a list of lyric lines into individual syllable tokens."""
    tokens = []
    for l in lines:
        cleaned = re.sub(r"\([^)]*\)", "", l).strip()
        if not cleaned:
            continue
        for m in re.finditer(r"([^\s-]+-?)", cleaned):
            raw_tok = m.group(1).strip()
            if raw_tok and raw_tok != "-":
                sylls = split_word_syllables(raw_tok)
                tokens.extend(sylls)
    return tokens


def align_lines_to_notes(
    lines_tokens: list[list[str]], notes: list[dict[str, Any]], ticks_per_bar: int = 16
) -> list[dict[str, int]]:
    """Monotonic boundary-aware sequence alignment via dynamic programming.

    Aligns multiple lyric lines to a sequence of vocal notes while respecting
    musical phrase boundaries (rests, bar lines, downbeats).
    """
    L = len(lines_tokens)
    N = len(notes)
    if L == 0 or N == 0:
        return []
    if L == 1:
        return [{"line_idx": 0, "start_idx": 0, "end_idx": N}]

    b_score = [0.0] * N
    for i in range(1, N):
        prev = notes[i - 1]
        curr = notes[i]
        rest = curr["start_tick"] - (prev["start_tick"] + prev["dur"])
        s = 0.0
        if rest >= 16:
            s += 80
        elif rest >= 8:
            s += 50
        elif rest >= 4:
            s += 30
        elif rest >= 2:
            s += 20
        elif rest > 0:
            s += 8

        # In vocal melody, a breath/rest after a sustained note (dur >= 6) is the strongest phrase boundary
        if prev["dur"] >= 6 and rest >= 2:
            s += 45
        elif prev["dur"] >= 6:
            s += 15

        prev_bar = prev["start_tick"] // ticks_per_bar
        curr_bar = curr["start_tick"] // ticks_per_bar
        if curr_bar > prev_bar and (curr["start_tick"] % ticks_per_bar) == 0:
            s += 10
        b_score[i] = s

    def seg_cost(l: int, j: int, i: int) -> float:
        T = len(lines_tokens[l])
        M = i - j
        if M <= 0:
            return 10000.0
        if M == T:
            diff_cost = 0.0
        elif M > T:
            diff_cost = (M - T) * 12.0  # Penalize extra empty notes to avoid eating pickup phrases
        else:
            diff_cost = (T - M) * 40.0  # High penalty against dropping lyric words
        boundary_bonus = b_score[j] if j > 0 else 0.0
        return diff_cost - boundary_bonus

    dp = [[1e9] * (N + 1) for _ in range(L + 1)]
    parent = [[-1] * (N + 1) for _ in range(L + 1)]

    for b_idx in range(1, N + 1):
        dp[1][b_idx] = seg_cost(0, 0, b_idx)

    for l in range(2, L + 1):
        for ni in range(l, N + 1):
            for pj in range(l - 1, ni):
                c = dp[l - 1][pj] + seg_cost(l - 1, pj, ni)
                if c < dp[l][ni]:
                    dp[l][ni] = c
                    parent[l][ni] = pj

    splits = []
    curr_i = N
    for bl in range(L, 0, -1):
        prev_j = 0 if bl == 1 else parent[bl][curr_i]
        if prev_j < 0:
            prev_j = 0
        splits.insert(0, {"line_idx": bl - 1, "start_idx": prev_j, "end_idx": curr_i})
        curr_i = prev_j

    return splits


def flag_lyric_tokens(lines: list[str], owners: list[int] | None = None) -> list[dict[str, Any]]:
    """Syllable tokens of the lines, each knowing whether it opens or closes its line, whether
    punctuation follows it, and which lyric section its line belongs to."""
    out: list[dict[str, Any]] = []
    for li, line in enumerate(lines):
        toks = tokenize_lyric_lines([line])
        for ti, tok in enumerate(toks):
            out.append({
                "tok": tok,
                "line_start": ti == 0,
                "line_end": ti == len(toks) - 1,
                "comma": tok.rstrip("-")[-1:] in (",", ".", ";", ":", "!", "?"),
                "joins": tok.endswith("-"),
                "owner": owners[li] if owners else None,
            })
    return out


def _note_groups(notes: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """A sung note with the notes tied on from it, so a held syllable is one unit."""
    groups: list[dict[str, Any]] = []
    for n in sorted(notes, key=lambda x: x["start_tick"]):
        if n.get("tied_from_prev") and groups:
            groups[-1]["members"].append(n)
            groups[-1]["end"] = n["start_tick"] + n["dur"]
            continue
        groups.append({
            "members": [n],
            "start": n["start_tick"],
            "end": n["start_tick"] + n["dur"],
            "starts_bar": (n["tick_in_bar"] == 0) if "tick_in_bar" in n else None,
        })
    for i, g in enumerate(groups):
        g["rest_before"] = g["start"] - groups[i - 1]["end"] if i else 99
        g["rest_after"] = groups[i + 1]["start"] - g["end"] if i + 1 < len(groups) else 99
        g["dur"] = g["end"] - g["start"]
    return groups


FILL_RATIO = 0.92   # most syllables to a note that the melody is expected to carry
DROP_COST = 12.0   # leaving a trailing syllable out, against holding a phrase-start note


def _skip_cost(g: dict[str, Any]) -> float:
    """What it costs to leave a note without a syllable (it is held or slurred from the one
    before).  Cheap inside a run of short notes, dear at the start of a phrase."""
    if g["rest_before"] >= 4:
        return 10.0
    if g["rest_before"] >= 2:
        return 6.0
    return 1.5 if g["dur"] <= 3 else 3.0


def _token_cost(t: dict[str, Any], g: dict[str, Any], ticks_per_bar: int, joined: bool) -> float:
    """How well a syllable sits on a note: a line should end where the melody rests, begin where
    a phrase begins, and a word's second half should not follow a rest."""
    cost = 0.0
    if t["line_end"]:
        cost += 0.0 if g["rest_after"] >= 3 else (3.0 if g["rest_after"] >= 1 else 8.0)
    elif t["comma"]:
        cost += 0.0 if g["rest_after"] >= 2 else 1.5
    if t["line_start"]:
        starts_bar = g["starts_bar"] if g.get("starts_bar") is not None else (g["start"] % ticks_per_bar == 0)
        cost += 0.0 if (g["rest_before"] >= 2 or starts_bar) else 4.0
    elif g["rest_before"] >= 4:
        cost += 2.0
    if joined and g["rest_before"] >= 2:
        cost += 6.0
    return cost


def align_tokens_to_notes(tokens: list[dict[str, Any]], groups: list[dict[str, Any]],
                          ticks_per_bar: int = 16) -> list[int | None]:
    """The note each syllable is sung on: in order, one syllable to a note, the notes left over
    held on the syllable before.  Chosen over the whole stretch at once, so a line the melody
    does not split the way the words do cannot push every later line out of place.

    Returns, for each token, the index of its group, or None for a token that does not fit
    (more syllables than notes: the last ones are the ones left out)."""
    T, N = len(tokens), len(groups)
    reach = min(T, N)
    if reach == 0:
        return [None] * T
    skip = [_skip_cost(g) for g in groups]
    prefix = [0.0] * (N + 1)
    for k in range(N):
        prefix[k + 1] = prefix[k] + skip[k]
    INF = 1e12
    prev = [prefix[i] + _token_cost(tokens[0], groups[i], ticks_per_bar, False) for i in range(N)]
    back: list[list[int]] = [[-1] * N]
    rows = [prev]
    for j in range(1, reach):
        cur = [INF] * N
        arg = [-1] * N
        best, best_i = INF, -1
        for i in range(1, N):
            cand = prev[i - 1] - prefix[i]       # the notes between the two are skipped
            if cand < best:
                best, best_i = cand, i - 1
            cur[i] = best + prefix[i] + _token_cost(
                tokens[j], groups[i], ticks_per_bar, tokens[j - 1]["joins"])
            arg[i] = best_i
        prev = cur
        rows.append(cur)
        back.append(arg)
    # More syllables than notes: the last ones are left out, at a price, rather than squeezing
    # every earlier line to make room for them.
    end_j = min(range(reach), key=lambda j: min(rows[j]) + DROP_COST * (T - 1 - j))
    i = min(range(N), key=lambda k: rows[end_j][k])
    out: list[int | None] = [None] * T
    for j in range(end_j, -1, -1):
        out[j] = i
        i = back[j][i]
    # The second half of a split word follows the first at once: it is the word's end that is
    # held (bet-ter...), not the gap in the middle of it.
    for j in range(1, end_j + 1):
        before, here = out[j - 1], out[j]
        if tokens[j - 1]["joins"] and before is not None and here is not None and here > before + 1:
            nxt = out[j + 1] if j + 1 <= end_j else N
            if nxt is not None and before + 1 < nxt:
                out[j] = before + 1
    return out


def own_section_name(score_line: str) -> str | None:
    """The name a score already gives a section, from its "% name" line."""
    name = (score_line or "").lstrip("%").strip().lower()
    return name or None


def clean_section_tag(name: str, keep: str | None = None) -> str:
    """Normalize lyric section header name to clean ABC section comment tag."""
    return lyrics.canonical_tag(name, keep=keep)


def assign_lyrics_to_vocal_notes(
    lines: list[str], sec_vocal_notes: list[dict[str, Any]], ticks_per_bar: int = 16,
    owners: list[int] | None = None,
) -> int:
    """Assign lyric syllables from lines to a run of vocal notes.  Every note ends up with a
    syllable or `_` (held from the one before).  With `owners`, each note a syllable lands on
    is marked with the lyric section its line came from."""
    if not lines or not sec_vocal_notes:
        return 0
    groups = _note_groups(sec_vocal_notes)
    tokens = flag_lyric_tokens(lines, owners)
    # Words longer than the melody can carry leave no note to hold, and every line is then
    # squeezed early.  Whole lines are left out from the end until some notes can be held.
    keep = len(lines)
    limit = FILL_RATIO * len(groups) if len(tokens) > len(groups) else len(tokens)
    while keep > 1 and len(tokens) > limit:
        keep -= 1
        tokens = flag_lyric_tokens(lines[:keep], owners[:keep] if owners else None)
    if not tokens:
        return 0
    where = align_tokens_to_notes(tokens, groups, ticks_per_bar)
    for g in groups:
        for n in g["members"]:
            n["lyric"] = "_"
    count = 0
    for tok, gi in zip(tokens, where):
        if gi is None:
            continue
        first = groups[gi]["members"][0]
        first["lyric"] = tok["tok"]
        first["lyric_section"] = tok["owner"]
        first["line_start"], first["line_end"] = tok["line_start"], tok["line_end"]
        count += 1
    return count


_written_length = music.parse_abc_length


def sung_sections(lyrics_text: str) -> list[dict[str, Any]]:
    """The lyrics as the sections that are sung.  A line that only says who sings ("[male voice]")
    is a cue inside a section and not a section of its own: its lines stay with the section they
    are in.  Counted as sections, a song's cues outnumber the score's sections, and a heading
    followed at once by a cue is a section with no words that takes a section of the score."""
    out: list[dict[str, Any]] = []
    for section in extract_lyrics_sections(lyrics_text):
        heading = f"[{section.get('name') or ''}]"
        cue_only = bool(voices.cue_of(heading)) and not voices.section_of(heading)
        if cue_only and out:
            out[-1]["lines"].extend(section["lines"])
        elif cue_only:
            out.append({"name": "", "lines": list(section["lines"])})
        else:
            out.append(section)
    return [s for s in out if tokenize_lyric_lines(s["lines"])]


def _letters(text: str) -> str:
    """Only the letters, lower-cased: words compared whatever their syllables, hyphens, holds or punctuation."""
    return "".join(re.findall(r"[^\W\d_]", (text or "").lower()))


def score_words(abc_text: str) -> str:
    """The words a score's Vocal voice already carries (its w: lines), as letters only; empty for a score with none."""
    words: list[str] = []
    voice = None
    for line in (abc_text or "").splitlines():
        raw = line.strip()
        if raw.startswith("V:"):
            voice = (raw[2:].split() or [""])[0]
            continue
        if raw.startswith("w:") and voice in (None, "Vocal"):
            # "*" skips a note, "_" holds one: neither is a letter, so the syllables join up as written
            words.append(raw[2:])
    return _letters(" ".join(words))


def score_has_words_for(abc_text: str, lyrics_text: str) -> bool:
    """Whether a score's own w: lines already sing these lyrics: the same words in the same order (ignoring section
    headings, cues, syllable breaks and punctuation).  A score arranged in the piano roll then keeps its words where
    they were placed rather than being fitted again; one with no words, or words since changed in the lyrics, is
    fitted."""
    have = score_words(abc_text)
    if not have:
        return False
    want = _letters(" ".join(line for sec in sung_sections(lyrics_text) for line in sec["lines"]))
    return bool(want) and have == want


# A section whose Vocal voice has fewer notes than this is not sung: a stray note or two a transcription left in an
# intro or an interlude.  It is given no words, so the words meant for the next sung section are not started there.
MIN_SUNG_NOTES = 4


# Words put by when they are heard (a cover's, from the recording its score was transcribed from): how far from its
# heard time a syllable may be charged for (one misheard word cannot pull a line out of place), and what it costs to
# leave a note without a syllable inside a line, and inside a word.  As the piano roll's Match to Take (matchToHeard).
HEARD_CAP = 1.5
HEARD_LINE_GAP = 0.01
HEARD_WORD_GAP = 0.25
# Leaving a word off the notes, a syllable at a time, which the lyrics have and the recording does not sing (a spoken
# part cut from this recording): only where putting it on the notes would push the words heard after it away from
# their times.  Held high enough that a single missed note in a transcription does not drop a sung word; a word that
# was heard costs more to leave out than any distance it can be charged.
HEARD_DROP = 0.9
# Past this, in seconds, the heard words' middle distance from the notes they were put on says the score and the
# audio do not keep the same time, and the timed placement is not used.
HEARD_FAR = 0.6


def _heard_key(word: str) -> str:
    return re.sub(r"[^\w']|[\d_]", "", (word or "").lower().replace("\u2019", "'")).strip("'")


def _same_word(a: str, b: str) -> bool:
    """The same word, or a near spelling of one (Whisper's "gonna" for "going", "-in'" for "-ing", a dropped or
    swapped letter on a longer word)."""
    if a == b:
        return True
    if not a or not b:
        return False
    if (a.endswith("in") and b == a + "g") or (b.endswith("in") and a == b + "g"):
        return True
    if len(a) < 3 or len(b) < 3:
        return False
    if (a.endswith("y") and b == a[:-1] + "ied") or (b.endswith("y") and a == b[:-1] + "ied"):
        return True
    if len(a) < 4 or len(b) < 4:
        return False
    n = 0
    while n < len(a) and n < len(b) and a[n] == b[n]:
        n += 1
    if n >= min(len(a), len(b)) - 1:
        return True
    if abs(len(a) - len(b)) <= 1:
        if len(a) == len(b):
            return sum(x != y for x, y in zip(a, b)) == 1
        short, long = (a, b) if len(a) < len(b) else (b, a)
        i = j = diffs = 0
        while i < len(short) and j < len(long):
            if short[i] == long[j]:
                i += 1
                j += 1
            else:
                diffs += 1
                j += 1
                if diffs > 1:
                    return False
        return diffs <= 1
    return False


def align_word_keys(lkeys: list[str], hkeys: list[str]) -> list[tuple[int, int]]:
    """Monotonic word alignment rewarding exact matches and contiguous phrase runs, so repeated choruses and verses
    lock onto their own phrases instead of letting stray common words jump across sections."""
    W, H = len(lkeys), len(hkeys)
    if not W or not H:
        return []
    NEG = -10**9
    M = [[NEG] * (H + 1) for _ in range(W + 1)]
    S = [[0] * (H + 1) for _ in range(W + 1)]
    for a in range(W - 1, -1, -1):
        wk = lkeys[a]
        Ma, Sa, Ma1, Sa1 = M[a], S[a], M[a + 1], S[a + 1]
        for b in range(H - 1, -1, -1):
            hk = hkeys[b]
            best = Sa1[b] if Sa1[b] >= Sa[b + 1] else Sa[b + 1]
            if wk == hk or _same_word(wk, hk):
                base = 20 if wk == hk else 14
                cont = Ma1[b + 1] + 8 if Ma1[b + 1] > NEG // 2 else NEG
                after = cont if cont > Sa1[b + 1] else Sa1[b + 1]
                mv = base + after
                Ma[b] = mv
                if mv > best:
                    best = mv
            Sa[b] = best
    pairs: list[tuple[int, int]] = []
    a = b = 0
    in_run = False
    while a < W and b < H:
        take = False
        if M[a][b] > NEG // 2:
            if in_run and M[a][b] + 8 >= S[a][b]:
                take = True
            elif not in_run and M[a][b] == S[a][b]:
                take = True
        if take:
            pairs.append((a, b))
            in_run = (a + 1 < W and b + 1 < H and M[a + 1][b + 1] > NEG // 2
                      and M[a + 1][b + 1] + 8 >= S[a + 1][b + 1])
            a += 1
            b += 1
        elif S[a + 1][b] >= S[a][b + 1]:
            in_run = False
            a += 1
        else:
            in_run = False
            b += 1
    return pairs


def words_as_written(lyrics_text: str | None, heard: list, phrases: list | None = None) -> list[list[Any]]:
    """The words heard in a take ([[start, end, word], ...]), to be shown as they are sung: spelled as the lyrics have
    them where they are the lyrics' words, a misheard few between two known ones included, and as heard where they are
    not (an ad-lib).  Lines sung a second time are known too.  A word heard where nothing is sung (`phrases`, [[start,
    end], ...]) and that the lyrics do not have there is left out: a hearing makes some up over silence.  It also has a
    line's first word begin where the line before it ended: such a word starts where the singing does."""
    lines = [[w for w in re.findall(r"[^\s()]+", line) if _heard_key(w)] for s in sung_sections(lyrics_text or "") for line in s["lines"]]
    written = [w for line in lines for w in line]
    opens = {sum(len(line) for line in lines[:i]) for i, line in enumerate(lines) if len(line) > 1}
    said = [[float(h[0]), float(h[1]), str(h[2]).strip()] for h in heard if h[0] is not None and h[1] is not None and str(h[2]).strip()]
    lkeys, hkeys = [_heard_key(w) for w in written], [_heard_key(h[2]) for h in said]
    known: dict[int, str] = {}
    firsts: set[int] = set()

    def spell(first: int, last: int) -> None:
        pairs = [(a, b + first) for a, b in align_word_keys(lkeys, hkeys[first:last])]
        for (a, b), (a2, b2) in zip(pairs, pairs[1:] + [(None, None)]):
            known[b] = written[a]
            if a in opens:
                firsts.add(b)
            if a2 is not None and 1 < a2 - a == b2 - b <= 4:
                known.update({b + i: written[a + i] for i in range(1, a2 - a)})
                firsts.update(b + i for i in range(1, a2 - a) if a + i in opens)

    if lkeys and hkeys:
        spell(0, len(said))
        run = 0
        for i in range(len(said) + 1):                       # what is left is looked for in the whole of the lyrics again
            if i < len(said) and i not in known:
                run += 1
                continue
            if run >= 4:
                spell(i - run, i)
            run = 0
    sung = lambda st, en: not phrases or any(a - 0.3 < en and st < b + 0.3 for a, b in phrases)
    held = [(a, b) for a, b in phrases or [] if b - a >= 0.1]                       # shorter ones are breaths
    rests = [(b, a) for (_, b), (a, _) in zip([(0.0, 0.0)] + held, held) if a - b >= 0.5]

    def begins(i: int, st: float, en: float) -> float:
        return max([st] + [to for frm, to in rests if st < to < en - 0.05 and (st >= frm or i in firsts)])

    return [[begins(i, st, en), en, known.get(i, w)] for i, (st, en, w) in enumerate(said) if sung(st, en)]


def _meter_ticks(meter_str: str, default: float = 16.0) -> float:
    """Bar length in sixteenths for an ABC M: value (e.g. '4/4' -> 16, '2/4' -> 8, 'C|' -> 16)."""
    s = (meter_str or "").strip()
    m = re.match(r"(\d+)\s*/\s*(\d+)", s)
    if m and int(m.group(2)):
        return int(m.group(1)) * (16.0 / int(m.group(2)))
    if s in ("C", "C|"):
        return 16.0
    return default


def _score_bpm(lines: list[str]) -> float | None:
    """The score's quarter-note tempo from its Q: header, or None."""
    for l in lines:
        m = re.match(r"Q:\s*(?:(\d+)\s*/\s*(\d+)\s*=\s*)?(\d+(?:\.\d+)?)", l.strip())
        if m:
            val = float(m.group(3))
            if val <= 0:
                return None
            if m.group(1) and m.group(2) and int(m.group(2)):
                return val * (int(m.group(1)) * 4.0 / int(m.group(2)))
            return val
    return None


def normalize_beats(beats: list[float], downbeats: list[float] | None = None,
                    score_bpm: float | None = None) -> list[float]:
    """Scale detected beats to match the score's beat rate when the beat tracker ran at double time or half time
    relative to the score's tempo (for example 132 BPM beats for a 66 BPM score)."""
    if not beats or len(beats) < 4 or not score_bpm or score_bpm <= 0:
        return list(beats or [])
    diffs = sorted(beats[i + 1] - beats[i] for i in range(len(beats) - 1))
    med = diffs[len(diffs) // 2]
    if med <= 0:
        return list(beats)
    ratio = (60.0 / med) / score_bpm
    if 1.75 <= ratio <= 2.25:
        phase = 0
        if downbeats:
            d0 = min(range(len(beats)), key=lambda i: abs(beats[i] - downbeats[0]))
            phase = d0 % 2
        return list(beats[phase::2])
    if 0.44 <= ratio <= 0.57:
        out: list[float] = []
        for i in range(len(beats) - 1):
            out.append(beats[i])
            out.append(0.5 * (beats[i] + beats[i + 1]))
        out.append(beats[-1])
        return out
    return list(beats)


def _default_beat_anchor(first_tick: float, ticks_per_bar: int, beats: list[float],
                         downbeats: list[float] | None = None) -> int:
    per_beat = 4
    beats_per_bar = max(1, round(ticks_per_bar / per_beat))
    anchor = round(first_tick / per_beat)
    next_bar = -(-first_tick // ticks_per_bar) * beats_per_bar
    if downbeats and beats:
        d0 = min(range(len(beats)), key=lambda i: abs(beats[i] - downbeats[0]))
        if d0 < beats_per_bar and (d0 > 0 or anchor % beats_per_bar != 0):
            cand = next_bar - d0
            if abs(cand - anchor) <= 2:
                anchor = cand
    return int(anchor)


def _anchor_at(score_beat: float, anchors: list[list[float]]) -> float:
    if len(anchors) == 1 or score_beat <= anchors[0][0]:
        return float(anchors[0][1])
    if score_beat >= anchors[-1][0]:
        return float(anchors[-1][1])
    for i in range(len(anchors) - 1):
        b0, a0 = anchors[i]
        b1, a1 = anchors[i + 1]
        if b0 <= score_beat <= b1:
            if b1 <= b0:
                return float(a1)
            return float(a0 + (a1 - a0) * (score_beat - b0) / (b1 - b0))
    return float(anchors[-1][1])


def beat_clock(first_tick: float, ticks_per_bar: int, beats: list[float], downbeats: list[float] | None = None,
               score_bpm: float | None = None, anchor_override: float | None = None,
               anchors: list[list[float]] | None = None):
    """A score's ticks (sixteenths) as seconds in the audio whose beats are `beats`: the score's first sounding beat
    is lined up with the audio's beats (and its first downbeat on a pickup), as the piano roll's Play with lines them
    up (pianoroll.js _timeMap).  Double-time and half-time beat tracks are normalized to `score_bpm`.  Optional
    piecewise `anchors` ([[score_beat, anchor], ...]) keep the clock locked when a render adds or drops bars during a
    long instrumental interlude.  None without two beats to go by."""
    beats = normalize_beats(beats, downbeats, score_bpm)
    if not beats or len(beats) < 2:
        return None
    per_beat = 4
    anchor = float(anchor_override) if anchor_override is not None else float(
        _default_beat_anchor(first_tick, ticks_per_bar, beats, downbeats)
    )
    knots = list(anchors) if anchors else None
    n = len(beats)

    def seconds(tick: float) -> float:
        sb = tick / per_beat
        k = sb - (_anchor_at(sb, knots) if knots else anchor)
        if k <= 0:
            return beats[0] + k * (beats[1] - beats[0])
        if k >= n - 1:
            return beats[-1] + (k - (n - 1)) * (beats[-1] - beats[-2])
        i = int(k)
        return beats[i] + (k - i) * (beats[i + 1] - beats[i])
    return seconds


def solve_beat_anchor(groups: list[dict[str, Any]], lines: list[str], heard: list, first_tick: float,
                      ticks_per_bar: int, beats: list[float], downbeats: list[float] | None = None,
                      score_bpm: float | None = None) -> int | None:
    """When a score opens with one or more empty bars before its first transcribed note (`first_tick >= ticks_per_bar`),
    recordings and renders may still play some or all of those intro bars (drums, ambient pad, count-in) ahead of that
    note.  Tests bar-aligned anchors in `[0 .. default_anchor]` against the matched heard words and returns the winning
    beat anchor when it clearly beats `default_anchor`, or None to keep `default_anchor`."""
    norm_beats = normalize_beats(beats, downbeats, score_bpm)
    if not groups or not lines or not heard or len(norm_beats) < 2:
        return None
    beats_per_bar = max(1, round(ticks_per_bar / 4))
    default_anchor = _default_beat_anchor(first_tick, ticks_per_bar, norm_beats, downbeats)
    if default_anchor < beats_per_bar:
        return None
    wkeys: list[str] = []
    for line in lines:
        cur = ""
        for tok in tokenize_lyric_lines([line]):
            cur += tok.rstrip("-")
            if not tok.endswith("-"):
                k = _heard_key(cur)
                if k:
                    wkeys.append(k)
                cur = ""
        if cur:
            k = _heard_key(cur)
            if k:
                wkeys.append(k)
    said: list[tuple[float, float, str]] = []
    for h in heard:
        try:
            st, en, key = float(h[0]), float(h[1]), _heard_key(str(h[2]))
        except (TypeError, ValueError, IndexError):
            continue
        if key:
            said.append((st, max(st + 0.15, en), key))
    if not wkeys or not said:
        return None
    pairs = align_word_keys(wkeys, [s[2] for s in said])
    if len(pairs) < 3:
        return None
    matched_w = [(said[b][0], said[b][1]) for _, b in pairs]
    # Candidate anchors: bar-aligned steps downward from default_anchor, plus 0..default_anchor by beats_per_bar.
    cand_set = {0, default_anchor}
    for step in range(0, default_anchor + 1, beats_per_bar):
        cand_set.add(step)
    a_down = default_anchor - beats_per_bar
    while a_down > 0:
        cand_set.add(a_down)
        a_down -= beats_per_bar
    cands = sorted(cand_set)
    first_groups = groups[:min(5, len(groups))]

    def score_cand(anc: int) -> float:
        clk = beat_clock(first_tick, ticks_per_bar, norm_beats, downbeats, anchor_override=anc)
        if not clk:
            return -1e9
        g_times = [(clk(g["start"]), max(clk(g["start"]) + 0.15, clk(g["end"]))) for g in groups]
        t0 = min(g_times[0][0], matched_w[0][0])
        t1 = max(g_times[-1][1], matched_w[-1][1])
        nb = max(1, int((t1 - t0) / 0.2) + 2)
        if nb > 25000:
            return -1e9
        g_bin = bytearray(nb)
        w_bin = bytearray(nb)
        for a, b in g_times:
            lo = max(0, int((a - 0.15 - t0) / 0.2))
            hi = min(nb, int((b + 0.15 - t0) / 0.2) + 1)
            for idx in range(lo, hi):
                g_bin[idx] = 1
        for a, b in matched_w:
            lo = max(0, int((a - 0.15 - t0) / 0.2))
            hi = min(nb, int((b + 0.15 - t0) / 0.2) + 1)
            for idx in range(lo, hi):
                w_bin[idx] = 1
        inter = sum(1 for x, y in zip(g_bin, w_bin) if x and y)
        union = sum(1 for x, y in zip(g_bin, w_bin) if x or y)
        iou = (inter / union) if union else 0.0
        first_err = sum(
            min(abs(clk(g["start"]) - wt) for wt, _ in matched_w) for g in first_groups
        ) / len(first_groups)
        return iou - 0.15 * min(3.0, first_err)

    default_score = score_cand(default_anchor)
    best_anc, best_score = default_anchor, default_score
    for anc in cands:
        if anc == default_anchor:
            continue
        sc = score_cand(anc)
        if sc > best_score:
            best_score = sc
            best_anc = anc
    if best_anc != default_anchor and best_score > default_score + 0.05:
        log.info("Adjusted opening beat anchor from %d to %d (score %.3f vs %.3f)",
                 default_anchor, best_anc, best_score, default_score)
        return best_anc
    return None


def solve_beat_anchors(groups: list[dict[str, Any]], lines: list[str], heard: list, first_tick: float,
                       ticks_per_bar: int, beats: list[float], downbeats: list[float] | None = None,
                       score_bpm: float | None = None) -> list[list[float]] | None:
    """Solve opening and post-interlude beat anchors ([[score_beat, anchor], ...]) against matched heard words.
    Handles both empty opening bars (where the audio plays an intro ahead of the first transcribed note) and long
    instrumental interludes (>= 16 beats) where a generative render adds or drops a bar or two.  Returns None when
    the default single anchor already fits."""
    norm_beats = normalize_beats(beats, downbeats, score_bpm)
    if not groups or not lines or not heard or len(norm_beats) < 2:
        return None
    beats_per_bar = max(1, round(ticks_per_bar / 4))
    def_anc = _default_beat_anchor(first_tick, ticks_per_bar, norm_beats, downbeats)
    base_anc = solve_beat_anchor(groups, lines, heard, first_tick, ticks_per_bar, beats, downbeats, score_bpm)
    if base_anc is None:
        base_anc = def_anc

    # Partition vocal groups into islands separated by long instrumental breaks (>= 16 beats = 64 sixteenths).
    islands = [[groups[0]]]
    for g in groups[1:]:
        if g["start"] - islands[-1][-1]["end"] >= 64.0:
            islands.append([g])
        else:
            islands[-1].append(g)
    islands = [isl for isl in islands if len(isl) >= 8]
    if len(islands) < 2:
        return None if base_anc == def_anc else [[0.0, float(base_anc)]]

    wkeys: list[str] = []
    for line in lines:
        cur = ""
        for tok in tokenize_lyric_lines([line]):
            cur += tok.rstrip("-")
            if not tok.endswith("-"):
                k = _heard_key(cur)
                if k:
                    wkeys.append(k)
                cur = ""
        if cur:
            k = _heard_key(cur)
            if k:
                wkeys.append(k)
    said: list[tuple[float, float, str]] = []
    for h in heard:
        try:
            st, en, key = float(h[0]), float(h[1]), _heard_key(str(h[2]))
        except (TypeError, ValueError, IndexError):
            continue
        if key:
            said.append((st, max(st + 0.15, en), key))
    if not wkeys or not said:
        return None if base_anc == def_anc else [[0.0, float(base_anc)]]
    pairs = align_word_keys(wkeys, [s[2] for s in said])
    if len(pairs) < 6:
        return None if base_anc == def_anc else [[0.0, float(base_anc)]]
    matched_w = [(said[b][0], said[b][1]) for _, b in pairs]

    def score_island(isl: list[dict[str, Any]], anc: int) -> tuple[float, float]:
        clk = beat_clock(first_tick, ticks_per_bar, norm_beats, downbeats, anchor_override=anc)
        if not clk:
            return -1e9, 0.0
        g_times = [(clk(g["start"]), max(clk(g["start"]) + 0.15, clk(g["end"]))) for g in isl]
        t0, t1 = g_times[0][0] - 2.0, g_times[-1][1] + 2.0
        sub_w = [(a, b) for a, b in matched_w if b >= t0 and a <= t1]
        if len(sub_w) < 4:
            return -1e9, 0.0
        nb = max(1, int((t1 - t0) / 0.2) + 2)
        if nb > 15000:
            return -1e9, 0.0
        gb = bytearray(nb)
        wb = bytearray(nb)
        for a, b in g_times:
            lo = max(0, int((a - 0.15 - t0) / 0.2))
            hi = min(nb, int((b + 0.15 - t0) / 0.2) + 1)
            for idx in range(lo, hi):
                gb[idx] = 1
        for a, b in sub_w:
            lo = max(0, int((a - 0.15 - t0) / 0.2))
            hi = min(nb, int((b + 0.15 - t0) / 0.2) + 1)
            for idx in range(lo, hi):
                wb[idx] = 1
        inter = sum(1 for x, y in zip(gb, wb) if x and y)
        union = sum(1 for x, y in zip(gb, wb) if x or y)
        iou = (inter / union) if union else 0.0
        first5 = isl[:min(5, len(isl))]
        ferr = sum(min(abs(clk(g["start"]) - wt) for wt, _ in sub_w) for g in first5) / len(first5)
        return iou - 0.15 * min(3.0, ferr), iou

    cur_anc = base_anc
    knots: list[list[float]] = []
    warped = False
    max_shift = min(8, max(4, 4 * beats_per_bar))
    for idx, isl in enumerate(islands):
        s0 = round(isl[0]["start"] / 4.0, 2)
        s1 = round(isl[-1]["end"] / 4.0, 2)
        if idx == 0:
            knots.append([s1, float(cur_anc)])
            continue
        cur_sc, cur_iou = score_island(isl, cur_anc)
        best_anc, best_sc, best_iou = cur_anc, cur_sc, cur_iou
        for delta in range(-max_shift, max_shift + 1, beats_per_bar):
            if delta == 0:
                continue
            cand = cur_anc + delta
            sc, iou = score_island(isl, cand)
            if sc > best_sc:
                best_sc, best_anc, best_iou = sc, cand, iou
        if best_anc != cur_anc and best_sc > cur_sc + 0.12 and best_iou > cur_iou + 0.12:
            log.info("Adjusted post-interlude beat anchor at beat %.1f from %d to %d (IoU %.3f -> %.3f)",
                     s0, cur_anc, best_anc, cur_iou, best_iou)
            cur_anc = best_anc
            warped = True
            knots.append([s0, float(cur_anc)])
            knots.append([s1, float(cur_anc)])
        else:
            knots[-1][0] = s1
    if not warped:
        return None if base_anc == def_anc else [[0.0, float(base_anc)]]
    return knots


def solve_score_anchors(abc_text: str, lyrics_text: str, heard: list, beats: list[float],
                        downbeats: list[float] | None = None) -> list[list[float]] | None:
    """Solve opening and post-interlude beat anchors for an ABC score against cached heard words and beats, or None
    when the default first-sound anchor already fits everywhere."""
    if not abc_text or not lyrics_text or not heard or not beats or len(beats) < 2:
        return None
    lyric_sections = sung_sections(lyrics_text)
    if not lyric_sections:
        return None
    lines = abc_text.splitlines()
    ticks_per_bar = 16
    for l in lines:
        if l.startswith("M:"):
            ticks_per_bar = max(1, round(_meter_ticks(l[2:], 16.0)))
            break
    unit = 16.0 / 8
    for l in lines:
        m = re.match(r"L:\s*(\d+)\s*/\s*(\d+)", l)
        if m and int(m.group(2)):
            unit = 16.0 * int(m.group(1)) / int(m.group(2))
            break
    tok_re = re.compile(
        r'\"([^\"]*)\"|([zZ])([\d/]*)|\[([^\]]+)\]([\d/]*)(-?)|([_^=]*[A-Ga-g][,\']*)([\d/]*)(-?)'
    )
    first_tick = _first_sound(lines, ticks_per_bar, unit, tok_re)
    curr_voice, curr_tick, vocal_tpb = None, 0.0, float(ticks_per_bar)
    vocal_notes: list[dict[str, Any]] = []
    for l in lines:
        raw = l.strip()
        if not raw or raw.startswith(("%", "w:", "W:")):
            continue
        if raw.startswith("V:"):
            vm = re.match(r"^V:\s*(\S+)", raw)
            if vm:
                curr_voice = vm.group(1)
            continue
        if re.match(r"^[A-Za-z]:", raw):
            if raw.startswith("M:") and curr_voice in (None, "Vocal"):
                vocal_tpb = _meter_ticks(raw[2:], vocal_tpb)
            continue
        if curr_voice != "Vocal":
            continue
        for b_str in [b.strip() for b in raw.split("|") if b.strip()]:
            b_start = curr_tick
            b_tpb = vocal_tpb
            cur_t = 0.0
            saw_z = False
            for tm in tok_re.finditer(b_str):
                if tm.group(1):
                    pass
                elif tm.group(2):
                    if tm.group(2) == "Z":
                        cur_t += _written_length(tm.group(3)) * b_tpb
                        saw_z = True
                    else:
                        cur_t += _written_length(tm.group(3)) * unit
                elif tm.group(4):
                    if re.match(r"[A-Za-z]:", tm.group(4)):
                        if tm.group(4).startswith("M:"):
                            b_tpb = _meter_ticks(tm.group(4)[2:], b_tpb)
                            vocal_tpb = b_tpb
                        continue
                    inner = re.search(r"[A-Ga-g][,\']*([\d/]+)", tm.group(4))
                    c_dur = _written_length(tm.group(5)) * (_written_length(inner.group(1)) if inner else 1.0) * unit
                    vocal_notes.append({"start_tick": b_start + cur_t, "dur": c_dur, "tied": tm.group(6) == "-"})
                    cur_t += c_dur
                elif tm.group(7):
                    n_dur = _written_length(tm.group(8)) * unit
                    vocal_notes.append({"start_tick": b_start + cur_t, "dur": n_dur, "tied": tm.group(9) == "-"})
                    cur_t += n_dur
            curr_tick = b_start + (cur_t if saw_z else b_tpb)
    if not vocal_notes:
        return None
    vocal_notes.sort(key=lambda n: n["start_tick"])
    for ni in range(1, len(vocal_notes)):
        prev_n, curr_n = vocal_notes[ni - 1], vocal_notes[ni]
        if prev_n.get("tied") and abs(curr_n["start_tick"] - (prev_n["start_tick"] + prev_n["dur"])) < 1e-6:
            curr_n["tied_from_prev"] = True
    timed_lines = [ln for sec in lyric_sections for ln in sec["lines"]]
    return solve_beat_anchors(_note_groups(vocal_notes), timed_lines, heard, first_tick, ticks_per_bar,
                              beats, downbeats, _score_bpm(lines))


# a chord's name, a rest, several notes at once, one note
_ABC_TOKEN = re.compile(
    r'\"([^\"]*)\"|([zZ])([\d/]*)|\[([^\]]+)\]([\d/]*)(-?)|([_^=]*[A-Ga-g][,\']*)([\d/]*)(-?)')
ON_TIME = 0.6           # seconds: a word shown this near to when it is heard is in time


def anchors_by_words(abc_text: str, lyrics_text: str, heard: list, beats: list[float], downbeats: list[float] | None,
                     candidates: list[list[list[float]] | None]) -> list[list[float]] | None:
    """Of several ways of lining a score up with its take (None is the default), the one that puts the most of its
    words where those same words are heard, or the first when there is nothing between them.  Where singing starts and
    stops fits a bar early nearly as well as it does in place, and so can the chords; the words themselves do not.
    The default, when it wins, is given as an anchor of its own, so that nobody solves for another."""
    notes: list[dict[str, Any]] = []
    align_lyrics_to_abc(abc_text, lyrics_text, notes_out=notes)
    shown: list[tuple[str, float]] = []
    word, at, going_on = "", 0.0, False
    for n in sorted(notes, key=lambda n: n["start_tick"]):
        syllable = (n.get("lyric") or "").strip()
        if not syllable.strip("_*"):
            continue
        if not going_on:
            word, at = "", n["start_tick"]
        word += syllable.rstrip("-")
        going_on = syllable.endswith("-")
        if not going_on and _heard_key(word):
            shown.append((_heard_key(word), at))
    said = [(float(h[0]), _heard_key(str(h[2]))) for h in heard if _heard_key(str(h[2]))]
    pairs = align_word_keys([w[0] for w in shown], [s[1] for s in said])
    if len(pairs) < 8:
        return candidates[0]
    lines = abc_text.splitlines()
    ticks_per_bar = next((max(1, round(_meter_ticks(line[2:], 16.0))) for line in lines if line.startswith("M:")), 16)
    length = next((m for m in (re.match(r"L:\s*(\d+)\s*/\s*(\d+)", line) for line in lines) if m and int(m.group(2))), None)
    unit = 16.0 * int(length.group(1)) / int(length.group(2)) if length else 2.0
    first_tick = _first_sound(lines, ticks_per_bar, unit, _ABC_TOKEN)
    bpm = _score_bpm(lines)
    default = [[0.0, float(_default_beat_anchor(first_tick, ticks_per_bar, normalize_beats(beats, downbeats, bpm), downbeats))]]
    best, best_share = candidates[0], -1.0
    for anchors in candidates:
        clock = beat_clock(first_tick, ticks_per_bar, beats, downbeats, bpm, anchors=anchors or default)
        if clock is None:
            return candidates[0]
        share = sum(abs(clock(shown[a][1]) - said[b][0]) <= ON_TIME for a, b in pairs) / len(pairs)
        if share > best_share + 0.05:           # a word or two is chance
            best, best_share = anchors or default, share
    return best


def solve_score_anchor(abc_text: str, lyrics_text: str, heard: list, beats: list[float],
                       downbeats: list[float] | None = None) -> int | None:
    """Solve the opening beat anchor for an ABC score against cached heard words and beats, or None when the default
    first-sound anchor already fits."""
    anchors = solve_score_anchors(abc_text, lyrics_text, heard, beats, downbeats)
    return int(round(anchors[0][1])) if anchors else None


# ------------------------------------------------------------------ bar-chroma score-to-audio alignment
_CHROMA_CACHE_VERSION = 2
_CHROMA_SR = 16000
_NOTE_BASE_PC = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}
_CHORD_ROOT_PC = {
    "C": 0, "C#": 1, "Db": 1, "D": 2, "D#": 3, "Eb": 3, "E": 4, "Fb": 4, "E#": 5,
    "F": 5, "F#": 6, "Gb": 6, "G": 7, "G#": 8, "Ab": 8, "A": 9, "A#": 10, "Bb": 10, "B": 11, "Cb": 11,
}
_SHARP_ORDER = ("F", "C", "G", "D", "A", "E", "B")
_FLAT_ORDER = ("B", "E", "A", "D", "G", "C", "F")
_MAJOR_SIG = {
    "C": 0, "G": 1, "D": 2, "A": 3, "E": 4, "B": 5, "F#": 6, "C#": 7,
    "F": -1, "Bb": -2, "Eb": -3, "Ab": -4, "Db": -5, "Gb": -6, "Cb": -7,
}
_MINOR_SIG = {
    "A": 0, "E": 1, "B": 2, "F#": 3, "C#": 4, "G#": 5, "D#": 6, "A#": 7,
    "D": -1, "G": -2, "C": -3, "F": -4, "Bb": -5, "Eb": -6, "Ab": -7,
}


def _key_signature_map(key_str: str) -> dict[str, int]:
    """Return default accidental semitone offsets per letter C..B for an ABC K: header."""
    m = re.match(r"^\s*([A-G][#b]?)\s*(m(?:in)?|maj|dor|mix|lyd|phr|loc)?", key_str or "", re.IGNORECASE)
    if not m:
        return {}
    tonic = m.group(1)[0].upper() + (m.group(1)[1:] if len(m.group(1)) > 1 else "")
    mode = (m.group(2) or "").lower()
    is_minor = mode in ("m", "min")
    n = _MINOR_SIG.get(tonic, 0) if is_minor else _MAJOR_SIG.get(tonic, 0)
    if n > 0:
        return {ltr: 1 for ltr in _SHARP_ORDER[:n]}
    if n < 0:
        return {ltr: -1 for ltr in _FLAT_ORDER[:-n]}
    return {}


def _abc_note_pc(token: str, key_acc: dict[str, int], bar_acc: dict[str, int]) -> int | None:
    """Convert an ABC pitch token (e.g. `_d`, `^F`, `=c`, `e`) to pitch class 0..11."""
    m = re.match(r"^([_^=]*)([A-Ga-g])", token)
    if not m:
        return None
    acc_str, letter = m.group(1), m.group(2)
    upper = letter.upper()
    if acc_str:
        if "=" in acc_str:
            off = 0
        else:
            off = acc_str.count("^") - acc_str.count("_")
        bar_acc[upper] = off
    else:
        off = bar_acc.get(upper, key_acc.get(upper, 0))
    return (_NOTE_BASE_PC[upper] + off) % 12


def _abc_bar_chromas(abc_text: str) -> tuple[np.ndarray, float, int, float | None]:
    """Extract normalized 12-bin harmonic chroma per bar from all voices and chord symbols in an ABC score."""
    lines = abc_text.splitlines()
    ticks_per_bar = 16
    for l in lines:
        if l.startswith("M:"):
            ticks_per_bar = max(1, round(_meter_ticks(l[2:], 16.0)))
            break
    unit = 16.0 / 8
    for l in lines:
        m = re.match(r"L:\s*(\d+)\s*/\s*(\d+)", l)
        if m and int(m.group(2)):
            unit = 16.0 * int(m.group(1)) / int(m.group(2))
            break
    key_acc: dict[str, int] = {}
    for l in lines:
        if l.startswith("K:"):
            key_acc = _key_signature_map(l[2:])
            break

    tok_re = re.compile(
        r'\"([^\"]*)\"|([zZ])([\d/]*)|\[([^\]]+)\]([\d/]*)(-?)|([_^=]*[A-Ga-g][,\']*)([\d/]*)(-?)'
    )
    first_tick = _first_sound(lines, ticks_per_bar, unit, tok_re)
    score_bpm = _score_bpm(lines)

    voice_ticks: dict[str, float] = {}
    voice_tpb: dict[str, float] = {}
    curr_voice = "default"
    bar_vecs: dict[int, list[float]] = {}

    def _add(bi: int, pc: int, weight: float) -> None:
        if bi < 0 or weight <= 0:
            return
        vec = bar_vecs.get(bi)
        if vec is None:
            vec = [0.0] * 12
            bar_vecs[bi] = vec
        vec[pc] += weight

    for l in lines:
        raw = l.strip()
        if not raw or raw.startswith(("%", "w:", "W:")):
            continue
        if raw.startswith("V:"):
            vm = re.match(r"^V:\s*(\S+)", raw)
            if vm:
                curr_voice = vm.group(1)
            continue
        if re.match(r"^[A-Za-z]:", raw):
            if raw.startswith("K:"):
                key_acc = _key_signature_map(raw[2:])
            elif raw.startswith("M:"):
                voice_tpb[curr_voice] = _meter_ticks(raw[2:], voice_tpb.get(curr_voice, float(ticks_per_bar)))
            continue

        curr_tick = voice_ticks.get(curr_voice, 0.0)
        v_tpb = voice_tpb.get(curr_voice, float(ticks_per_bar))
        for b_str in [b.strip() for b in raw.split("|") if b.strip()]:
            b_start = curr_tick
            b_tpb = v_tpb
            cur_t = 0.0
            saw_z = False
            bar_acc: dict[str, int] = {}
            for tm in tok_re.finditer(b_str):
                if tm.group(1):
                    # Chord annotation like "Eb", "Bbm", "Gbmaj7", "Fm7/Ab"
                    cm = re.match(r"^([A-G][#b]?)(m(?!aj))?(?:maj7|7)?", tm.group(1).strip())
                    if cm and cm.group(1) in _CHORD_ROOT_PC:
                        root = _CHORD_ROOT_PC[cm.group(1)]
                        triad = (0, 3, 7) if cm.group(2) else (0, 4, 7)
                        bi = int((b_start + cur_t) // ticks_per_bar)
                        for iv in triad:
                            _add(bi, (root + iv) % 12, 16.0)
                elif tm.group(2):
                    if tm.group(2) == "Z":
                        cur_t += _written_length(tm.group(3)) * b_tpb
                        saw_z = True
                    else:
                        cur_t += _written_length(tm.group(3)) * unit
                elif tm.group(4):
                    if re.match(r"[A-Za-z]:", tm.group(4)):
                        if tm.group(4).startswith("M:"):
                            b_tpb = _meter_ticks(tm.group(4)[2:], b_tpb)
                            v_tpb = b_tpb
                        continue
                    inner = re.search(r"[A-Ga-g][,\']*([\d/]+)", tm.group(4))
                    c_dur = _written_length(tm.group(5)) * (_written_length(inner.group(1)) if inner else 1.0) * unit
                    t0, t1 = b_start + cur_t, b_start + cur_t + c_dur
                    for nm in re.finditer(r"[_^=]*[A-Ga-g][,']*", tm.group(4)):
                        pc = _abc_note_pc(nm.group(0), key_acc, bar_acc)
                        if pc is not None:
                            b0 = int(t0 // ticks_per_bar)
                            b1 = int(max(t0, t1 - 1e-4) // ticks_per_bar)
                            for bi in range(b0, b1 + 1):
                                ov = min((bi + 1) * ticks_per_bar, t1) - max(bi * ticks_per_bar, t0)
                                _add(bi, pc, ov)
                    cur_t += c_dur
                elif tm.group(7):
                    n_dur = _written_length(tm.group(8)) * unit
                    t0, t1 = b_start + cur_t, b_start + cur_t + n_dur
                    pc = _abc_note_pc(tm.group(7), key_acc, bar_acc)
                    if pc is not None:
                        b0 = int(t0 // ticks_per_bar)
                        b1 = int(max(t0, t1 - 1e-4) // ticks_per_bar)
                        for bi in range(b0, b1 + 1):
                            ov = min((bi + 1) * ticks_per_bar, t1) - max(bi * ticks_per_bar, t0)
                            _add(bi, pc, ov)
                    cur_t += n_dur
            curr_tick = b_start + (cur_t if saw_z else b_tpb)
        voice_ticks[curr_voice] = curr_tick
        voice_tpb[curr_voice] = v_tpb

    n_bars = (max(bar_vecs.keys()) + 1) if bar_vecs else 0
    chroma = np.zeros((n_bars, 12), dtype=np.float32)
    for bi, vec in bar_vecs.items():
        chroma[bi] = vec
    norms = np.linalg.norm(chroma, axis=1, keepdims=True)
    chroma = np.where(norms > 1e-6, chroma / np.maximum(norms, 1e-6), 0.0)
    return chroma, first_tick, ticks_per_bar, score_bpm


def _audio_bar_chromas(audio_path: Path, norm_beats: list[float], d0: int, beats_per_bar: int) -> np.ndarray:
    """Decode audio to 16 kHz mono and compute normalized 12-bin harmonic chroma per bar."""
    n_ab = (len(norm_beats) - d0) // beats_per_bar
    if n_ab <= 0:
        return np.zeros((0, 12), dtype=np.float32)
    proc = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", str(audio_path), "-ac", "1", "-ar", str(_CHROMA_SR), "-f", "f32le", "-"],
        capture_output=True,
        check=True,
    )
    wav = np.frombuffer(proc.stdout, dtype=np.float32)
    if len(wav) < 512:
        return np.zeros((0, 12), dtype=np.float32)

    n_fft = 16384
    freqs = np.fft.rfftfreq(n_fft, 1.0 / _CHROMA_SR)
    valid = (freqs >= 65.0) & (freqs <= 2100.0)
    midi_bins = np.round(69.0 + 12.0 * np.log2(freqs[valid] / 440.0)).astype(np.int32) % 12
    pc_masks = [midi_bins == pc for pc in range(12)]

    aud = np.zeros((n_ab, 12), dtype=np.float32)
    n_wav = len(wav)
    for b in range(n_ab):
        i0 = d0 + b * beats_per_bar
        i1 = min(len(norm_beats) - 1, d0 + (b + 1) * beats_per_bar)
        s0 = max(0, int(norm_beats[i0] * _CHROMA_SR))
        s1 = min(n_wav, int(norm_beats[i1] * _CHROMA_SR))
        if s1 - s0 < 256:
            continue
        mag = np.abs(np.fft.rfft(wav[s0:s1], n=n_fft))[valid]
        for pc in range(12):
            aud[b, pc] = float(mag[pc_masks[pc]].sum())
    aud = np.maximum(0.0, aud - aud.mean(axis=1, keepdims=True) * 0.7)
    norms = np.linalg.norm(aud, axis=1, keepdims=True)
    return np.where(norms > 1e-6, aud / np.maximum(norms, 1e-6), 0.0)


def solve_bar_shift_plateaus(
    abc_chroma: np.ndarray,
    aud_chroma: np.ndarray,
    def_shift: int,
    max_shift: int = 8,
    jump_pen: float = 1.8,
) -> tuple[list[list[int]], float]:
    """Find piecewise-constant bar-shift plateaus [[start_bar, end_bar, shift], ...] via Viterbi DP.

    Out-of-bounds bars receive the median in-bounds cosine similarity of the default shift so
    periodic loops never gain false points by sliding past the end of a shorter audio render.
    """
    n_score, n_audio = len(abc_chroma), len(aud_chroma)
    if n_score < 8 or n_audio < 8:
        return [[0, max(0, n_score - 1), def_shift]], 0.0

    shifts = list(range(def_shift - max_shift, def_shift + max_shift + 1))
    n_states = len(shifts)
    def_k = shifts.index(def_shift)

    emit = np.full((n_score, n_states), np.nan, dtype=np.float64)
    for k, sh in enumerate(shifts):
        for s in range(n_score):
            a = s - sh
            if 0 <= a < n_audio:
                emit[s, k] = float(abc_chroma[s] @ aud_chroma[a])
    valid_def = emit[~np.isnan(emit[:, def_k]), def_k]
    oob_val = float(np.median(valid_def)) if len(valid_def) else 0.5
    emit = np.where(np.isnan(emit), oob_val, emit)

    sh_arr = np.asarray(shifts, dtype=np.float64)
    # Tiny per-bar preference for def_shift breaks exact ties on periodic repeating chord loops
    # so Viterbi holds def_shift until the bar where harmony actually shifts.
    emit -= 0.003 * np.abs(sh_arr - float(def_shift))[None, :]
    trans = -np.where(
        sh_arr[:, None] == sh_arr[None, :],
        0.0,
        jump_pen + 0.12 * np.abs(sh_arr[:, None] - sh_arr[None, :]),
    )

    dp = np.full((n_score, n_states), -1e9, dtype=np.float64)
    bp = np.zeros((n_score, n_states), dtype=np.int32)
    for k in range(n_states):
        dp[0, k] = emit[0, k] - (0.0 if k == def_k else (jump_pen + 1.0 + 0.15 * abs(shifts[k] - def_shift)))

    idx_range = np.arange(n_states)
    for s in range(1, n_score):
        scores = dp[s - 1][:, None] + trans
        best_prev = np.argmax(scores, axis=0)
        dp[s] = scores[best_prev, idx_range] + emit[s]
        bp[s] = best_prev

    k = int(np.argmax(dp[n_score - 1]))
    path = [0] * n_score
    for s in range(n_score - 1, -1, -1):
        path[s] = shifts[k]
        k = int(bp[s, k])

    plateaus: list[list[int]] = []
    for s, sh in enumerate(path):
        if not plateaus or plateaus[-1][2] != sh:
            plateaus.append([s, s, sh])
        else:
            plateaus[-1][1] = s

    const_score = float(emit[:, def_k].sum())
    best_score = float(dp[n_score - 1].max())
    return plateaus, best_score - const_score


def _plateaus_to_anchors(
    plateaus: list[list[int]],
    def_shift: int,
    def_anc: int,
    d0: int,
    beats_per_bar: int,
) -> list[list[float]] | None:
    """Convert bar-shift plateaus into strictly monotone PianoRoll [[score_beat, anchor], ...] knots."""
    if not plateaus:
        return None
    if len(plateaus) == 1 and plateaus[0][2] == def_shift:
        return None

    def _anc_for(sh: int) -> float:
        return float(def_anc) if sh == def_shift else float(sh * beats_per_bar - d0)

    if len(plateaus) == 1:
        return [[0.0, _anc_for(plateaus[0][2])]]

    knots: list[list[float]] = []
    prev_anc = _anc_for(plateaus[0][2])
    for idx in range(1, len(plateaus)):
        s_start = plateaus[idx][0]
        cur_anc = _anc_for(plateaus[idx][2])
        b_start = float(s_start * beats_per_bar)
        # Keep ka = score_beat - anchor strictly increasing across the transition ramp.
        delta_anc = cur_anc - prev_anc
        ramp_beats = max(float(beats_per_bar), abs(delta_anc) + float(beats_per_bar))
        b_prev_end = max(0.0, b_start - ramp_beats)
        if knots and b_prev_end <= knots[-1][0]:
            b_prev_end = knots[-1][0] + 0.5
        if b_prev_end < b_start:
            knots.append([round(b_prev_end, 2), prev_anc])
        knots.append([round(b_start, 2), cur_anc])
        prev_anc = cur_anc
    return knots or None


def chroma_anchors_cache_path(audio_path: Path) -> Path:
    return Path(audio_path).with_suffix(".chroma-anchors.json")


def solve_chroma_anchors(
    audio_path: Path,
    abc_text: str,
    beats: list[float],
    downbeats: list[float] | None = None,
) -> list[list[float]] | None:
    """Align an ABC score bar-by-bar to take audio via harmonic chroma Viterbi and return
    PianoRoll beat anchors when a real bar shift is detected (cached beside the audio)."""
    audio_path = Path(audio_path)
    if not abc_text or not audio_path.is_file() or not beats or len(beats) < 16:
        return None

    try:
        st = audio_path.stat()
        stamp = [int(st.st_size), int(st.st_mtime_ns)]
    except OSError:
        return None
    abc_sha = hashlib.sha1(abc_text.encode("utf-8")).hexdigest()[:16]
    cache_path = chroma_anchors_cache_path(audio_path)
    if cache_path.is_file():
        try:
            saved = json.loads(cache_path.read_text(encoding="utf-8"))
            if (
                saved.get("version") == _CHROMA_CACHE_VERSION
                and saved.get("stamp") == stamp
                and saved.get("abc_sha") == abc_sha
                and saved.get("n_beats") == len(beats)
            ):
                return saved.get("anchors")
        except (OSError, ValueError):
            pass

    abc_chroma, first_tick, ticks_per_bar, score_bpm = _abc_bar_chromas(abc_text)
    if len(abc_chroma) < 8:
        return None

    norm_beats = normalize_beats(beats, downbeats, score_bpm)
    if len(norm_beats) < 16:
        return None
    beats_per_bar = max(1, round(ticks_per_bar / 4))
    def_anc = _default_beat_anchor(first_tick, ticks_per_bar, norm_beats, downbeats)
    d0 = 0
    if downbeats:
        d0 = min(range(len(norm_beats)), key=lambda i: abs(norm_beats[i] - downbeats[0]))
        if d0 >= beats_per_bar:
            d0 = d0 % beats_per_bar
    def_shift = int(round((def_anc + d0) / beats_per_bar))

    try:
        aud_chroma = _audio_bar_chromas(audio_path, norm_beats, d0, beats_per_bar)
    except Exception as exc:  # noqa: BLE001
        log.debug("Chroma bar alignment skipped for %s: %s", audio_path.name, exc)
        return None
    if len(aud_chroma) < 8:
        return None

    plateaus, gain = solve_bar_shift_plateaus(abc_chroma, aud_chroma, def_shift)
    shifted_bars = sum((b1 - b0 + 1) for b0, b1, sh in plateaus if sh != def_shift)
    anchors: list[list[float]] | None = None
    if shifted_bars > 0 and gain >= 3.0 and (gain / shifted_bars) >= 0.08:
        anchors = _plateaus_to_anchors(plateaus, def_shift, def_anc, d0, beats_per_bar)
        if anchors:
            log.info(
                "Chroma bar alignment adjusted '%s' (gain=+%.2f, %.3f/bar, def_shift=%+d, plateaus=%s)",
                audio_path.name, gain, gain / shifted_bars, def_shift, plateaus,
            )

    try:
        tmp = cache_path.with_suffix(".chroma-anchors.tmp")
        tmp.write_text(
            json.dumps({
                "version": _CHROMA_CACHE_VERSION,
                "stamp": stamp,
                "abc_sha": abc_sha,
                "n_beats": len(beats),
                "anchors": anchors,
            }),
            encoding="utf-8",
        )
        tmp.replace(cache_path)
    except OSError:
        pass
    return anchors


# ------------------------------------------------------------------ audio-to-audio beat/bar alignment for covers
_COVER_SYNC_CACHE_VERSION = 2
_COVER_BAND_EDGES = ((40.0, 100.0), (100.0, 250.0), (250.0, 600.0), (600.0, 1500.0), (1500.0, 3500.0), (3500.0, 7500.0))


def cover_sync_cache_path(audio_path: Path) -> Path:
    return Path(audio_path).with_suffix(".cover-sync.json")


def abc_beats_per_bar(abc_text: str | None) -> int:
    """Return quarter-note beats per bar from an ABC score's M: header (default 4)."""
    if abc_text:
        for line in abc_text.splitlines():
            if line.startswith("M:"):
                return max(1, round(_meter_ticks(line[2:], 16.0) / 4.0))
    return 4


def _match_beat_rate_candidates(
    take_beats: list[float],
    source_beats: list[float],
) -> list[tuple[list[float], list[float], int]]:
    """Return candidate (take_beats, source_beats, parity) pairs handling 2x/0.5x tracker rates
    for both even [0::2] and odd [1::2] beat phase."""
    tb = list(take_beats)
    sb = list(source_beats)
    if len(tb) < 4 or len(sb) < 4:
        return [(tb, sb, 0)]
    t_diffs = sorted(tb[i + 1] - tb[i] for i in range(len(tb) - 1) if tb[i + 1] > tb[i])
    s_diffs = sorted(sb[i + 1] - sb[i] for i in range(len(sb) - 1) if sb[i + 1] > sb[i])
    if not t_diffs or not s_diffs:
        return [(tb, sb, 0)]
    t_med = t_diffs[len(t_diffs) // 2]
    s_med = s_diffs[len(s_diffs) // 2]
    ratio = s_med / t_med if t_med > 0 else 1.0
    if 1.75 <= ratio <= 2.35 and len(tb) >= 8:
        return [(tb[0::2], sb, 0), (tb[1::2], sb, 1)]
    if 0.42 <= ratio <= 0.58 and len(sb) >= 8:
        return [(tb, sb[0::2], 0), (tb, sb[1::2], 1)]
    return [(tb, sb, 0)]


def _match_beat_rates(take_beats: list[float], source_beats: list[float]) -> tuple[list[float], list[float]]:
    """Normalize 2x / 0.5x beat-rate ratios between two beat tracks."""
    tb, sb, _parity = _match_beat_rate_candidates(take_beats, source_beats)[0]
    return tb, sb


def _decode_audio_mono_16k(audio_path: Path) -> np.ndarray:
    """Decode an audio file via ffmpeg to 16 kHz mono float32 samples (empty if shorter than 512 samples)."""
    proc = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", str(audio_path), "-ac", "1", "-ar", str(_CHROMA_SR), "-f", "f32le", "-"],
        capture_output=True,
        check=True,
    )
    wav = np.frombuffer(proc.stdout, dtype=np.float32)
    return wav if len(wav) >= 512 else np.zeros(0, dtype=np.float32)


def _extract_interval_features(
    wav: np.ndarray,
    intervals: list[tuple[float, float]],
    n_fft: int,
) -> tuple[np.ndarray, np.ndarray]:
    """Compute normalized 12-bin harmonic chroma and 6-band z-scored contour per [t0, t1] interval."""
    n = len(intervals)
    if n <= 0 or len(wav) < 512:
        return np.zeros((0, 12), dtype=np.float32), np.zeros((0, len(_COVER_BAND_EDGES)), dtype=np.float32)

    freqs = np.fft.rfftfreq(n_fft, 1.0 / _CHROMA_SR)
    valid = (freqs >= 65.0) & (freqs <= 2100.0)
    midi_bins = np.round(69.0 + 12.0 * np.log2(freqs[valid] / 440.0)).astype(np.int32) % 12
    pc_masks = [midi_bins == pc for pc in range(12)]
    band_masks = [(freqs >= lo) & (freqs < hi) for lo, hi in _COVER_BAND_EDGES]

    ch = np.zeros((n, 12), dtype=np.float32)
    bd = np.zeros((n, len(_COVER_BAND_EDGES)), dtype=np.float32)
    n_wav = len(wav)
    for i, (t0, t1) in enumerate(intervals):
        s0 = max(0, int(t0 * _CHROMA_SR))
        s1 = min(n_wav, int(t1 * _CHROMA_SR))
        if s1 - s0 < 256:
            continue
        spec = np.abs(np.fft.rfft(wav[s0:s1], n=n_fft))
        mag_v = spec[valid]
        for pc in range(12):
            ch[i, pc] = float(mag_v[pc_masks[pc]].sum())
        for bi, bm in enumerate(band_masks):
            bd[i, bi] = float(np.log1p(spec[bm].mean()))

    ch = np.maximum(0.0, ch - ch.mean(axis=1, keepdims=True) * 0.7)
    cn = np.linalg.norm(ch, axis=1, keepdims=True)
    ch = np.where(cn > 1e-6, ch / np.maximum(cn, 1e-6), 0.0)

    bd = (bd - bd.mean(axis=0, keepdims=True)) / (bd.std(axis=0, keepdims=True) + 1e-6)
    bd = np.clip(bd, -2.5, 2.5) / 2.5
    return ch, bd


def _audio_bar_features(audio_path: Path, beats: list[float], beats_per_bar: int = 4) -> tuple[np.ndarray, np.ndarray]:
    """Decode audio to 16 kHz mono and extract per-bar 12-bin harmonic chroma and track-standardized
    6-band log-spectrum dynamic contour."""
    bpb = max(1, int(beats_per_bar))
    n_bars = (len(beats) - 1) // bpb
    if n_bars <= 0:
        return np.zeros((0, 12), dtype=np.float32), np.zeros((0, len(_COVER_BAND_EDGES)), dtype=np.float32)
    wav = _decode_audio_mono_16k(audio_path)
    if len(wav) < 512:
        return np.zeros((0, 12), dtype=np.float32), np.zeros((0, len(_COVER_BAND_EDGES)), dtype=np.float32)
    intervals = [(beats[b * bpb], beats[(b + 1) * bpb]) for b in range(n_bars)]
    return _extract_interval_features(wav, intervals, n_fft=16384)


def _audio_beat_features(wav: np.ndarray, beats: list[float]) -> tuple[np.ndarray, np.ndarray]:
    """Extract per-beat 12-bin harmonic chroma and 6-band contour from pre-decoded 16 kHz mono audio."""
    if len(wav) < 512 or len(beats) < 2:
        return np.zeros((0, 12), dtype=np.float32), np.zeros((0, len(_COVER_BAND_EDGES)), dtype=np.float32)
    intervals = [(beats[i], beats[i + 1]) for i in range(len(beats) - 1)]
    return _extract_interval_features(wav, intervals, n_fft=8192)


def solve_audio_bar_plateaus(
    take_chroma: np.ndarray,
    take_bands: np.ndarray,
    src_chroma: np.ndarray,
    src_bands: np.ndarray,
    max_shift: int = 16,
    w_dyn: float = 0.15,
    jump_pen: float = 2.0,
) -> tuple[list[list[int]], float]:
    """Find piecewise-constant bar-shift plateaus [[start_bar, end_bar, shift], ...] between a cover
    take and its source recording via Viterbi DP, where shift = take_bar - src_bar."""
    n_t, n_s = len(take_chroma), len(src_chroma)
    if n_t < 8 or n_s < 8:
        return [[0, max(0, n_t - 1), 0]], 0.0

    shifts = list(range(-max_shift, max_shift + 1))
    n_states = len(shifts)
    def_k = shifts.index(0)

    emit = np.full((n_t, n_states), np.nan, dtype=np.float64)
    for k, sh in enumerate(shifts):
        for t in range(n_t):
            s = t - sh
            if 0 <= s < n_s:
                csim = float(take_chroma[t] @ src_chroma[s])
                if w_dyn > 0.0 and len(take_bands) == n_t and len(src_bands) == n_s:
                    dsim = float(1.0 - 0.5 * np.mean(np.abs(take_bands[t] - src_bands[s])))
                    emit[t, k] = (1.0 - w_dyn) * csim + w_dyn * dsim
                else:
                    emit[t, k] = csim
    valid_def = emit[~np.isnan(emit[:, def_k]), def_k]
    oob_val = float(np.median(valid_def)) if len(valid_def) else 0.5
    emit = np.where(np.isnan(emit), oob_val, emit)

    sh_arr = np.asarray(shifts, dtype=np.float64)
    emit -= 0.002 * np.abs(sh_arr)[None, :]
    trans = -np.where(
        sh_arr[:, None] == sh_arr[None, :],
        0.0,
        jump_pen + 0.12 * np.abs(sh_arr[:, None] - sh_arr[None, :]),
    )

    dp = np.full((n_t, n_states), -1e9, dtype=np.float64)
    bp = np.zeros((n_t, n_states), dtype=np.int32)
    for k in range(n_states):
        dp[0, k] = emit[0, k] - (0.0 if k == def_k else (0.4 + 0.08 * abs(shifts[k])))

    idx_range = np.arange(n_states)
    for t in range(1, n_t):
        scores = dp[t - 1][:, None] + trans
        best_prev = np.argmax(scores, axis=0)
        dp[t] = scores[best_prev, idx_range] + emit[t]
        bp[t] = best_prev

    k = int(np.argmax(dp[n_t - 1]))
    path = [0] * n_t
    for t in range(n_t - 1, -1, -1):
        path[t] = shifts[k]
        k = int(bp[t, k])

    plateaus: list[list[int]] = []
    for t, sh in enumerate(path):
        if not plateaus or plateaus[-1][2] != sh:
            plateaus.append([t, t, sh])
        else:
            plateaus[-1][1] = t

    const_score = float(emit[:, def_k].sum())
    best_score = float(dp[n_t - 1].max())
    return plateaus, best_score - const_score


def solve_audio_beat_plateaus(
    take_chroma: np.ndarray,
    take_bands: np.ndarray,
    src_chroma: np.ndarray,
    src_bands: np.ndarray,
    beats_per_bar: int = 4,
    max_bar_shift: int = 16,
    w_dyn: float = 0.15,
    jump_pen: float = 6.0,
) -> tuple[list[list[int]], float, float]:
    """Find piecewise-constant beat-shift plateaus [[start_beat, end_beat, shift], ...] between
    a cover take and its source recording via Viterbi DP, capturing both bar-level shifts and
    sub-bar beat-phase offsets (shift = take_beat - src_beat)."""
    n_t, n_s = len(take_chroma), len(src_chroma)
    if n_t < 16 or n_s < 16:
        return [[0, max(0, n_t - 1), 0]], 0.0, 0.0

    bpb = max(1, int(beats_per_bar))
    max_sh = max(1, int(max_bar_shift)) * bpb
    shifts = list(range(-max_sh, max_sh + 1))
    n_states = len(shifts)
    def_k = shifts.index(0)

    emit = np.full((n_t, n_states), np.nan, dtype=np.float64)
    has_dyn = w_dyn > 0.0 and len(take_bands) == n_t and len(src_bands) == n_s
    for k, sh in enumerate(shifts):
        t0 = max(0, sh)
        t1 = min(n_t, n_s + sh)
        if t1 <= t0:
            continue
        s0 = t0 - sh
        s1 = t1 - sh
        csim = np.sum(take_chroma[t0:t1] * src_chroma[s0:s1], axis=1)
        if has_dyn:
            dsim = 1.0 - 0.5 * np.mean(np.abs(take_bands[t0:t1] - src_bands[s0:s1]), axis=1)
            emit[t0:t1, k] = (1.0 - w_dyn) * csim + w_dyn * dsim
        else:
            emit[t0:t1, k] = csim

    valid_def = emit[~np.isnan(emit[:, def_k]), def_k]
    oob_val = min(0.55, float(np.percentile(valid_def, 25))) if len(valid_def) else 0.5
    emit = np.where(np.isnan(emit), oob_val, emit)

    sh_arr = np.asarray(shifts, dtype=np.float64)
    emit_reg = emit - 0.0015 * np.abs(sh_arr)[None, :]
    diff_sh = np.abs(sh_arr[:, None] - sh_arr[None, :])
    trans = -np.where(sh_arr[:, None] == sh_arr[None, :], 0.0, jump_pen + 0.15 * diff_sh)

    dp = np.full((n_t, n_states), -1e9, dtype=np.float64)
    bp = np.zeros((n_t, n_states), dtype=np.int32)
    for k, sh in enumerate(shifts):
        if sh == 0:
            init_pen = 0.0
        elif abs(sh) < bpb:
            init_pen = 0.8 + 0.1 * abs(sh)
        else:
            init_pen = 1.6 + 0.08 * abs(sh)
        dp[0, k] = emit_reg[0, k] - init_pen

    idx_range = np.arange(n_states)
    for t in range(1, n_t):
        scores = dp[t - 1][:, None] + trans
        best_prev = np.argmax(scores, axis=0)
        dp[t] = scores[best_prev, idx_range] + emit_reg[t]
        bp[t] = best_prev

    k = int(np.argmax(dp[n_t - 1]))
    path = [0] * n_t
    raw_sum = 0.0
    for t in range(n_t - 1, -1, -1):
        path[t] = shifts[k]
        raw_sum += float(emit[t, k])
        k = int(bp[t, k])

    plateaus: list[list[int]] = []
    for t, sh in enumerate(path):
        if not plateaus or plateaus[-1][2] != sh:
            plateaus.append([t, t, sh])
        else:
            plateaus[-1][1] = t

    const_score = float(emit_reg[:, def_k].sum())
    best_score = float(dp[n_t - 1].max())
    mean_sim = raw_sum / max(1, n_t)
    return plateaus, best_score - const_score, mean_sim


def build_beat_sync_pairs(
    take_beats: list[float],
    source_beats: list[float],
    plateaus: list[list[int]] | None = None,
    beats_per_bar: int = 4,
    *,
    unit: str = "bars",
) -> list[list[float]]:
    """Build strictly monotone piecewise-linear [take_t, source_t] anchors between a cover take
    and its source recording, applying bar or beat shift plateaus when present."""
    tb, sb = _match_beat_rates(take_beats, source_beats)
    step = max(1, int(beats_per_bar))
    if len(tb) < 4 or len(sb) < 4:
        return []

    has_shift = bool(plateaus) and any(p[2] != 0 for p in plateaus)
    if not has_shift:
        n = min(len(tb), len(sb))
        pairs: list[list[float]] = []
        if tb[0] > 0.05 and sb[0] > tb[0] + 1e-3:
            pairs.append([0.0, round(sb[0] - tb[0], 3)])
        for i in range(0, n, step):
            pairs.append([round(float(tb[i]), 3), round(float(sb[i]), 3)])
        if (n - 1) % step != 0:
            pairs.append([round(float(tb[n - 1]), 3), round(float(sb[n - 1]), 3)])
        return pairs

    if unit == "beats":
        pairs = []
        last_ti = -1
        last_si = -1
        last_t = -1.0
        last_s = -1.0
        for idx_p, (b0, b1, sh) in enumerate(plateaus or []):
            end_idx = int(b1)
            if idx_p == len(plateaus) - 1:
                end_idx = min(len(tb) - 1, max(end_idx, len(tb) - 1))
            else:
                end_idx = min(len(tb) - 1, end_idx)
            sh_i = int(sh)
            t_lo = max(0, int(b0), sh_i, last_ti + 1, last_si + 1 + sh_i)
            t_hi = min(len(tb) - 1, end_idx, len(sb) - 1 + sh_i)
            if t_lo > t_hi:
                continue
            indices = list(range(t_lo, t_hi + 1, step))
            if indices[-1] != t_hi:
                indices.append(t_hi)
            for ti in indices:
                si = ti - sh_i
                t_val = round(float(tb[ti]), 3)
                s_val = round(float(sb[si]), 3)
                if pairs and (t_val <= last_t + 1e-4 or s_val <= last_s + 1e-4):
                    continue
                pairs.append([t_val, s_val])
                last_ti, last_si, last_t, last_s = ti, si, t_val, s_val
        if len(pairs) < 2:
            return build_beat_sync_pairs(tb, sb, plateaus=None, beats_per_bar=step)
        return pairs

    bar_shift: dict[int, int] = {}
    for b0, b1, sh in plateaus or []:
        for bi in range(b0, b1 + 1):
            bar_shift[bi] = int(sh)
    default_tail = int(plateaus[-1][2]) if plateaus else 0

    n_tb = (len(tb) + step - 1) // step
    n_sb = (len(sb) + step - 1) // step
    pairs = []
    last_sb = -1
    for t_bar in range(n_tb):
        t_idx = t_bar * step
        if t_idx >= len(tb):
            break
        sh = bar_shift.get(t_bar, default_tail)
        s_bar = t_bar - sh
        s_idx = s_bar * step
        if 0 <= s_bar < n_sb and s_idx < len(sb) and s_bar > last_sb:
            pairs.append([round(float(tb[t_idx]), 3), round(float(sb[s_idx]), 3)])
            last_sb = s_bar
    if len(pairs) < 2:
        return build_beat_sync_pairs(take_beats, source_beats, plateaus=None, beats_per_bar=step)
    return pairs


def solve_audio_beat_pairs(
    take_audio: Path,
    take_beats: list[float],
    src_audio: Path,
    src_beats: list[float],
    beats_per_bar: int = 4,
) -> list[list[float]]:
    """Align a cover take's beats to its source recording via harmonic chroma + band-energy Viterbi
    and return strictly monotone [take_t, source_t] pairs (cached beside the take audio)."""
    take_audio = Path(take_audio)
    src_audio = Path(src_audio)
    bpb = max(1, int(beats_per_bar))
    cands = _match_beat_rate_candidates(take_beats, src_beats)
    best_tb, best_sb, best_parity = cands[0]
    if len(best_tb) < 4 or len(best_sb) < 4:
        return []
    if not take_audio.is_file() or not src_audio.is_file():
        return build_beat_sync_pairs(best_tb, best_sb, plateaus=None, beats_per_bar=bpb, unit="beats")

    try:
        tst = take_audio.stat()
        sst = src_audio.stat()
        t_stamp = [int(tst.st_size), int(tst.st_mtime_ns)]
        s_stamp = [int(sst.st_size), int(sst.st_mtime_ns)]
    except OSError:
        return build_beat_sync_pairs(best_tb, best_sb, plateaus=None, beats_per_bar=bpb, unit="beats")

    cache_path = cover_sync_cache_path(take_audio)
    if cache_path.is_file():
        try:
            saved = json.loads(cache_path.read_text(encoding="utf-8"))
            if (
                saved.get("version") == _COVER_SYNC_CACHE_VERSION
                and saved.get("take_stamp") == t_stamp
                and saved.get("src_stamp") == s_stamp
                and saved.get("src_name") == src_audio.name
                and saved.get("n_take_beats") == len(take_beats)
                and saved.get("n_src_beats") == len(src_beats)
                and saved.get("bpb") == bpb
                and isinstance(saved.get("pairs"), list)
            ):
                return saved["pairs"]
        except (OSError, ValueError):
            pass

    plateaus: list[list[int]] | None = None
    if any(len(ctb) >= 24 and len(csb) >= 24 for ctb, csb, _ in cands):
        try:
            tw = _decode_audio_mono_16k(take_audio)
            sw = _decode_audio_mono_16k(src_audio)
            if len(tw) >= 512 and len(sw) >= 512:
                best: tuple[float, list[float], list[float], int, list[list[int]], float, float] | None = None
                take_cache: dict[tuple[int, int], tuple[np.ndarray, np.ndarray]] = {}
                src_cache: dict[tuple[int, int], tuple[np.ndarray, np.ndarray]] = {}
                for ctb, csb, parity in cands:
                    if len(ctb) < 24 or len(csb) < 24:
                        continue
                    t_key = (id(ctb), len(ctb))
                    s_key = (id(csb), len(csb))
                    if t_key not in take_cache:
                        take_cache[t_key] = _audio_beat_features(tw, ctb)
                    if s_key not in src_cache:
                        src_cache[s_key] = _audio_beat_features(sw, csb)
                    tc, tbd = take_cache[t_key]
                    sc, sbd = src_cache[s_key]
                    if len(tc) < 16 or len(sc) < 16:
                        continue
                    cand_plats, gain, mean_sim = solve_audio_beat_plateaus(tc, tbd, sc, sbd, beats_per_bar=bpb)
                    rank = mean_sim + (0.005 if parity == 0 else 0.0)
                    if best is None or rank > best[0]:
                        best = (rank, ctb, csb, parity, cand_plats, gain, mean_sim)
                if best is not None:
                    _, best_tb, best_sb, best_parity, cand_plats, gain, _mean_sim = best
                    shifted_beats = sum((b1 - b0 + 1) for b0, b1, sh in cand_plats if sh != 0)
                    if shifted_beats > 0 and gain >= 4.5 and (gain / shifted_beats) >= 0.035:
                        plateaus = cand_plats
                        log.info(
                            "Cover beat alignment adjusted '%s' vs '%s' (parity=%d, gain=+%.2f, %.3f/beat, plateaus=%s)",
                            take_audio.name, src_audio.name, best_parity, gain, gain / shifted_beats, plateaus,
                        )
        except Exception as exc:  # noqa: BLE001
            log.debug("Cover beat alignment fell back to 1-to-1 beats for %s: %s", take_audio.name, exc)

    pairs = build_beat_sync_pairs(best_tb, best_sb, plateaus=plateaus, beats_per_bar=bpb, unit="beats")
    try:
        tmp = cache_path.with_suffix(".cover-sync.tmp")
        tmp.write_text(
            json.dumps({
                "version": _COVER_SYNC_CACHE_VERSION,
                "unit": "beats",
                "parity": best_parity,
                "take_stamp": t_stamp,
                "src_stamp": s_stamp,
                "src_name": src_audio.name,
                "n_take_beats": len(take_beats),
                "n_src_beats": len(src_beats),
                "bpb": bpb,
                "plateaus": plateaus,
                "pairs": pairs,
            }),
            encoding="utf-8",
        )
        tmp.replace(cache_path)
    except OSError:
        pass
    return pairs


def _words_from_line_with_parens(line: str, line_idx: int) -> list[dict[str, Any]]:
    """Split a lyric line into word dicts for timed matching, keeping parenthesized spans marked with a span id
    (`paren_span`) so placed echoes render wrapped in balanced parentheses while spoken lines over rests drop."""
    out: list[dict[str, Any]] = []
    span_seq = 0
    for seg in re.split(r"(\([^)]*\))", line or ""):
        if not seg:
            continue
        in_paren = seg.startswith("(") and seg.endswith(")")
        body = seg[1:-1] if in_paren else seg
        span_id = (line_idx, span_seq) if in_paren else None
        if in_paren:
            span_seq += 1
        for m in re.finditer(r"([^\s-]+-?)", body):
            raw_tok = m.group(1).strip()
            if not raw_tok or raw_tok == "-":
                continue
            sylls = split_word_syllables(raw_tok)
            if not sylls:
                continue
            out.append({
                "sylls": list(sylls),
                "line": line_idx,
                "in_paren": in_paren,
                "paren_span": span_id,
                "line_start": False,
                "line_end": False,
            })
    if out:
        out[0]["line_start"] = True
        out[-1]["line_end"] = True
    return out


def place_heard_words(groups: list[dict[str, Any]], lines: list[str], heard: list, seconds,
                      owners: list[int] | None = None, ticks_per_bar: int = 16) -> int:
    """Each syllable of `lines` on the note group it is heard sung on.  The lyric words are lined up with the heard
    ones ([[start, end, word], ...]) in order with phrase contiguity; misheard words sandwiched between matched
    anchors inherit the heard word times in that gap, multi-syllable words follow their [start, end] span, and a
    gentle phrasing tie-breaker snaps missed words and small timing jitter to rests and barlines.  Parenthesized
    backing/echo phrases are optional: placed in parentheses when heard on free transcribed notes, and cleanly left
    off when spoken over rests.  A word the recording does not sing at all (a spoken part cut from it) is left off
    where putting it on would push the heard words after it out of place (HEARD_DROP).  Groups sung to something the
    lyrics do not have (an ad-lib) are held from the syllable before.  Returns the number of syllables placed; nothing
    is changed when too few of the words are heard, or they are heard too far from the notes they would go on
    (HEARD_FAR)."""
    words: list[dict[str, Any]] = []
    for li, line in enumerate(lines):
        words.extend(_words_from_line_with_parens(line, li))
    for w in words:
        w["key"] = _heard_key("".join(t.rstrip("-") for t in w["sylls"]))
        w["punct"] = w["sylls"][-1].rstrip("-)")[-1:] in (",", ".", ";", ":", "!", "?")
    said = []
    for h in heard or []:
        try:
            st, en, key = float(h[0]), float(h[1]), _heard_key(str(h[2]))
        except (TypeError, ValueError, IndexError):
            continue
        if key:
            said.append((st, max(st, en), key))
    if not words or not said or not groups:
        return 0
    pairs = align_word_keys([w["key"] for w in words], [s[2] for s in said])
    if not pairs:
        return 0
    times = [seconds(g["start"]) for g in groups]
    # Discard isolated one-word matches that fall well away from every vocal note (such as a stray ad-lib
    # past the end of the score, or a Whisper silence hallucination in an instrumental break).
    filtered = []
    for idx, (a, b) in enumerate(pairs):
        st = said[b][0]
        pos = bisect.bisect_left(times, st)
        nearest = min(
            abs(st - times[pos]) if pos < len(times) else float("inf"),
            abs(st - times[pos - 1]) if pos > 0 else float("inf"),
        )
        if nearest > 4.0:
            near_prev = idx > 0 and (a - pairs[idx - 1][0] <= 2 and b - pairs[idx - 1][1] <= 2)
            near_next = idx + 1 < len(pairs) and (pairs[idx + 1][0] - a <= 2 and pairs[idx + 1][1] - b <= 2)
            if not (near_prev or near_next):
                continue
        filtered.append((a, b))
    pairs = filtered
    # Drop spurious isolated single-word anchors: fuzzy 1-word matches without a contiguous neighbor
    # on either side, or isolated islands sitting across large skipped gaps.
    changed = True
    while changed:
        changed = False
        kept = []
        npairs = len(pairs)
        for idx, (a, b) in enumerate(pairs):
            exact = words[a]["key"] == said[b][2]
            adj_prev = (idx > 0 and a - pairs[idx - 1][0] == 1 and b - pairs[idx - 1][1] == 1
                        and words[a]["line"] == words[pairs[idx - 1][0]]["line"])
            adj_next = (idx + 1 < npairs and pairs[idx + 1][0] - a == 1 and pairs[idx + 1][1] - b == 1
                        and words[a]["line"] == words[pairs[idx + 1][0]]["line"])
            near_prev = idx > 0 and (a - pairs[idx - 1][0] <= 2 and b - pairs[idx - 1][1] <= 2)
            near_next = idx + 1 < npairs and (pairs[idx + 1][0] - a <= 2 and pairs[idx + 1][1] - b <= 2)
            if not exact and not (adj_prev or adj_next):
                changed = True
                continue
            if not near_prev and not near_next:
                da_p = a - pairs[idx - 1][0] - 1 if idx > 0 else a
                db_p = b - pairs[idx - 1][1] - 1 if idx > 0 else b
                da_n = pairs[idx + 1][0] - a - 1 if idx + 1 < npairs else len(words) - 1 - a
                db_n = pairs[idx + 1][1] - b - 1 if idx + 1 < npairs else len(said) - 1 - b
                if (max(da_p, db_p) >= 5 and max(da_n, db_n) >= 5) or (
                    (da_p >= 6 or da_n >= 6) and len(words[a]["key"]) <= 4
                ):
                    changed = True
                    continue
            kept.append((a, b))
        pairs = kept
    for a, b in pairs:
        words[a]["at"] = said[b][0]
        words[a]["end"] = said[b][1]
        words[a]["conf"] = 1.0
    # Misheard leading words before the first anchor (for example "Ah," for a held "I'm" opening a song) when
    # their count and timing match an actual vocal note rather than an instrumental intro.
    if pairs:
        a1, b1 = pairs[0]
        if (0 < a1 <= 4 and b1 > 0
                and (said[b1][0] - said[0][1]) <= max(8.0, 2.5 * a1)
                and (a1 == b1 or (a1 >= 2 and abs(a1 - b1) <= 1 and b1 >= 0.6 * a1))):
            pos = bisect.bisect_left(times, said[0][0])
            nearest = min(
                abs(said[0][0] - times[pos]) if pos < len(times) else float("inf"),
                abs(said[0][0] - times[pos - 1]) if pos > 0 else float("inf"),
            )
            if nearest <= 1.5:
                for k in range(a1):
                    h_idx = min(b1 - 1, int(round(k * b1 / a1)))
                    words[k]["at"] = said[h_idx][0]
                    words[k]["end"] = said[h_idx][1]
                    words[k]["conf"] = 0.75
    # Misheard words sandwiched between two matched anchors: when the gap has the same (or nearly the same) number
    # of heard words as lyric words, those heard words carry the real timing even when Whisper spelled them wrong.
    for idx in range(len(pairs) - 1):
        a0, b0 = pairs[idx]
        a1, b1 = pairs[idx + 1]
        da = a1 - a0 - 1
        db = b1 - b0 - 1
        if (da > 0 and db > 0 and (said[b1][0] - said[b0][1]) <= max(8.0, 2.5 * da)
                and (da == db or (da >= 2 and abs(da - db) <= 1 and db >= 0.6 * da))):
            for k in range(da):
                h_idx = b0 + 1 + min(db - 1, int(round(k * db / da)))
                words[a0 + 1 + k]["at"] = said[h_idx][0]
                words[a0 + 1 + k]["end"] = said[h_idx][1]
                words[a0 + 1 + k]["conf"] = 0.75
    if not any("at" in w for w in words):
        return 0
    # Lines with zero heard words (non-paren, >= 3 words) are kept or dropped whole so unsung
    # stretches are never shredded into random isolated words and cannot displace heard words.
    # Multi-line skipped blocks (>= 2 consecutive unheard lines, >= 10 words) are dropped cleanly.
    line_stats: dict[int, list] = {}
    for w in words:
        li = w["line"]
        st = line_stats.setdefault(li, [0, 0, False])
        st[0] += 1
        if w.get("conf", 0.0) > 0:
            st[1] += 1
        if w.get("in_paren"):
            st[2] = True
    unheard_lines = {li for li, (cnt, hrd, inp) in line_stats.items() if hrd == 0 and cnt >= 3 and not inp}
    skipped_block_lines: set[int] = set()
    run_lines: list[tuple[int, int]] = []
    for li in sorted(line_stats):
        cnt, hrd, inp = line_stats[li]
        if hrd == 0 and not inp and cnt >= 2:
            run_lines.append((li, cnt))
        else:
            if len(run_lines) >= 2 and sum(c for _, c in run_lines) >= 10:
                skipped_block_lines.update(rli for rli, _ in run_lines)
            run_lines = []
    if len(run_lines) >= 2 and sum(c for _, c in run_lines) >= 10:
        skipped_block_lines.update(rli for rli, _ in run_lines)
    whole_unheard = unheard_lines | skipped_block_lines

    flat = []
    line_first_flat: dict[int, int] = {}
    line_last_word_idx: dict[int, int] = {}
    for wi, w in enumerate(words):
        line_last_word_idx[w["line"]] = wi
    for wi, w in enumerate(words):
        first = len(flat)
        li = w["line"]
        if li not in line_first_flat:
            line_first_flat[li] = first
        conf = w.get("conf", 0.0)
        in_paren = bool(w.get("in_paren"))
        m = len(w["sylls"])
        is_whole_unheard = li in whole_unheard
        is_skipped_block = li in skipped_block_lines
        # Left out whole or not at all: parenthesized phrases are optional (placed only when heard right on free
        # vocal notes); regular heard words are dearer to drop than any distance they can be charged.
        if in_paren:
            out_cost = 0.55 * m if conf > 0 else 0.0
        elif is_whole_unheard:
            out_cost = None
        else:
            out_cost = HEARD_DROP * m + (HEARD_CAP if conf >= 1.0 else (0.6 if conf > 0 else 0.0))
        # Whisper stretches a word's start backward across a preceding silent rest inside a segment.  When a word's
        # span is unusually long for its syllables, treat [start, end] as a soft window so the onset is not pulled
        # early across a rest onto the previous phrase.
        dur = (w["end"] - w["at"]) if conf > 0 else 0.0
        win_end = max(w["at"], w["end"] - 0.12 * (m - 1)) if (conf > 0 and dur > 0.35 + 0.25 * m) else None
        for k, tok in enumerate(w["sylls"]):
            if conf > 0:
                if k == 0:
                    at, weight, we = w["at"], conf, win_end
                else:
                    at = w["at"] + (w["end"] - w["at"]) * k / m
                    weight, we = 0.35 * conf, None
            else:
                at, weight, we = None, 0.0, None
            if is_whole_unheard:
                w_from = line_first_flat[li]
                is_line_end_syll = wi == line_last_word_idx[li] and k == m - 1
                line_sylls = len(flat) + 1 - w_from
                s_out = (0.0 if is_skipped_block else min(1.5, 0.20 * line_sylls)) if is_line_end_syll else None
            else:
                w_from = first
                s_out = out_cost if k == m - 1 else None
            flat.append({
                "tok": tok, "at": at, "we": we, "weight": weight, "dur": dur, "line": li,
                "in_paren": in_paren, "paren_span": w.get("paren_span"),
                "skipped_block": is_skipped_block,
                "line_start": w["line_start"] and k == 0,
                "line_end": w["line_end"] and k == m - 1,
                "punct": w["punct"] and k == m - 1,
                "joins_prev": k > 0,
                "word_from": w_from, "out": s_out,
            })
    # Gently interpolate a target time for unheard syllables between nearby timed anchors so missed phrases space
    # naturally, without interpolating across long breaks (> 12s), impossible densities, or skipped/paren lines.
    known = [i for i, s in enumerate(flat) if s["at"] is not None]
    for i, s in enumerate(flat):
        if s["at"] is not None or s["in_paren"] or s["skipped_block"]:
            continue
        bef = max((k for k in known if k < i), default=None)
        aft = min((k for k in known if k > i), default=None)
        if bef is not None and aft is not None:
            dt = flat[aft]["at"] - flat[bef]["at"]
            gap_sylls = aft - bef - 1
            if dt <= 12.0 and gap_sylls <= 24 and dt >= 0.12 * gap_sylls:
                s["at"] = flat[bef]["at"] + dt * (i - bef) / (aft - bef)
                s["weight"] = 0.12
    S, N = len(flat), len(groups)
    rest_b = [g["rest_before"] for g in groups]
    rest_a = [g["rest_after"] for g in groups]
    starts_bar = [
        g["starts_bar"] if g.get("starts_bar") is not None else (g["start"] % ticks_per_bar == 0)
        for g in groups
    ]
    starts_sec = [bool(g.get("starts_section")) for g in groups]
    inf = float("inf")
    f = [[inf] * (N + 1) for _ in range(S + 1)]
    took = [bytearray(N + 1) for _ in range(S + 1)]      # 1: on note n-1, 2: left out, 0: note n-1 skipped
    f[0] = [0.0] * (N + 1)
    for s in range(1, S + 1):
        cur = flat[s - 1]
        # A group skipped now lies between syllables s-1 and s: dearer inside a word than inside a line.
        if s >= S:
            gap = 0.0
        elif cur["tok"].endswith("-"):
            gap = HEARD_WORD_GAP
        else:
            gap = HEARD_LINE_GAP if flat[s]["line"] == cur["line"] else 0.0
        fs, fp, ts = f[s], f[s - 1], took[s]
        at, we, wt = cur["at"], cur["we"], cur["weight"]
        ls, le, punct, jp = cur["line_start"], cur["line_end"], cur["punct"], cur["joins_prev"]
        # A word is left out at its last syllable, all of it at once.
        fw = f[cur["word_from"]] if cur["out"] is not None else None
        if fw is not None:
            fs[0] = fw[0] + cur["out"]
            ts[0] = 2
        same_line_next = s < S and flat[s]["line"] == cur["line"]
        same_sec_next = s < S and owners is not None and owners[flat[s]["line"]] == owners[cur["line"]]
        for n in range(1, N + 1):
            skip_pen = gap
            if same_line_next and not cur["punct"]:
                if rest_a[n - 1] >= 16:
                    skip_pen += 1.10
                elif rest_a[n - 1] >= 8:
                    skip_pen += 0.80
            elif same_sec_next and rest_a[n - 1] >= 48:
                skip_pen += 1.20
            skip = fs[n - 1] + skip_pen
            if at is None:
                t_cost = 0.0
            elif we is not None:
                nt = times[n - 1]
                if nt < at:
                    dist = at - nt
                elif nt > we:
                    dist = nt - we
                else:
                    dist = 0.15 * (nt - at)
                t_cost = wt * (dist if dist <= HEARD_CAP else HEARD_CAP + 0.05 * (dist - HEARD_CAP))
            else:
                dist = abs(times[n - 1] - at)
                t_cost = wt * (dist if dist <= HEARD_CAP else HEARD_CAP + 0.05 * (dist - HEARD_CAP))
            p_cost = 0.05 if cur["skipped_block"] else 0.0
            if ls and rest_b[n - 1] < 2 and not starts_bar[n - 1]:
                p_cost += 0.06
            if le and rest_a[n - 1] < 1:
                p_cost += 0.06
            if not le and not punct:
                if rest_a[n - 1] >= 16:
                    p_cost += 1.10
                elif rest_a[n - 1] >= 8:
                    p_cost += 0.80
                elif rest_a[n - 1] >= 4:
                    p_cost += 0.35
            if same_sec_next and rest_a[n - 1] >= 48:
                p_cost += 1.20
            if jp:
                if rest_b[n - 1] >= 4:
                    p_cost += 0.80
                elif rest_b[n - 1] >= 2:
                    p_cost += 0.35
            put = fp[n - 1] + t_cost + p_cost
            out = fw[n] + cur["out"] if fw is not None else inf
            if put <= skip and put <= out:
                fs[n] = put
                ts[n] = 1
            elif out < skip:
                fs[n] = out
                ts[n] = 2
            else:
                fs[n] = skip
    placed = []
    dropped = 0
    s, n = S, N
    while s > 0:
        if took[s][n] == 1:
            placed.append((s - 1, n - 1))
            s -= 1
            n -= 1
        elif took[s][n] == 2:
            dropped += s - flat[s - 1]["word_from"]
            s = flat[s - 1]["word_from"]
        elif n == 0:
            break
        else:
            n -= 1
    # Words heard far from every note mean a score not in the audio's time (planned, or cut from another): the
    # words are then left to the melody alone.  Optional parenthesized phrases are excluded from the threshold.
    lead_words = sum(1 for w in words if not w.get("in_paren")) or len(words)
    misses = sorted(abs(times[gi] - flat[si]["at"]) for si, gi in placed
                    if flat[si]["weight"] >= 0.75 and not flat[si]["in_paren"])
    if len(misses) < max(3, lead_words // 4) or misses[len(misses) // 2] > HEARD_FAR:
        log.warning("The words heard in the recording do not line up with this score (%d of %d words found, "
                    "%.2fs from their notes): they are fitted to the melody alone", len(misses), lead_words,
                    misses[len(misses) // 2] if misses else 0.0)
        return 0
    log.info("Put %d syllables on the notes the recording sings them on (%d words heard there, %.2fs from their "
             "notes in the middle)%s", len(placed), len(misses), misses[len(misses) // 2],
             f"; {dropped} the recording does not sing were left off" if dropped else "")
    # Leading-melisma onset pullback: when a line-opening single-syllable word sits late on a melisma (either
    # unanchored or timestamped by Whisper only at its closing consonant right before the next word), move its onset
    # back to the start of the phrase after a rest or section barline as long as no other heard word sits there.
    placed.reverse()
    for idx in range(len(placed)):
        si, gi = placed[idx]
        cur = flat[si]
        if not cur["line_start"] or cur["in_paren"] or cur["skipped_block"] or cur["tok"].endswith("-"):
            continue
        prev_gi = placed[idx - 1][1] if idx > 0 else -1
        if gi <= prev_gi + 1:
            continue
        a = gi
        while a > prev_gi + 1 and rest_b[a] < 2:
            if starts_sec[a]:
                break
            a -= 1
        strict_boundary = (a == 0) or (rest_b[a] >= 4) or starts_sec[a]
        barline_boundary = (a == prev_gi + 1) and bool(starts_bar[a])
        if a >= gi or not (strict_boundary or barline_boundary):
            continue
        if not (0.45 <= times[gi] - times[a] <= 4.5):
            continue
        t_word = cur["at"] if cur["at"] is not None else times[gi]
        if any((times[a] - 0.25) <= sw[0] < (t_word - 0.15) and sw[1] > times[a] + 0.10 for sw in said):
            continue
        unanchored = cur["at"] is None or cur["weight"] < 0.5
        held_late = (
            cur["dur"] >= 0.50
            and (gi - a) >= 2
            and (starts_bar[a] or rest_b[a] >= 8)
            and (
                (idx + 1 < len(placed)
                 and flat[placed[idx + 1][0]]["line"] == cur["line"]
                 and times[placed[idx + 1][1]] - times[gi] <= 1.2)
                or rest_a[gi] >= 2
                or (gi + 1 < N and rest_a[gi + 1] >= 2)
            )
        )
        if (unanchored and strict_boundary) or held_late:
            placed[idx] = (si, a)
    for g in groups:
        for m in g["members"]:
            m["lyric"] = "_"
            m.pop("lyric_section", None)
    # Track first and last placed syllable of each parenthesized span so parentheses stay balanced.
    span_bounds: dict[Any, list[int]] = {}
    for si, gi in placed:
        sp = flat[si].get("paren_span")
        if sp is not None:
            if sp not in span_bounds:
                span_bounds[sp] = [si, si]
            else:
                span_bounds[sp][0] = min(span_bounds[sp][0], si)
                span_bounds[sp][1] = max(span_bounds[sp][1], si)
    for si, gi in placed:
        first = groups[gi]["members"][0]
        tok = flat[si]["tok"]
        sp = flat[si].get("paren_span")
        if sp is not None:
            if si == span_bounds[sp][0]:
                tok = "(" + tok
            if si == span_bounds[sp][1]:
                tok = tok + ")"
        first["lyric"] = tok
        if owners:
            first["lyric_section"] = owners[flat[si]["line"]]
    return len(placed)


def _first_sound(lines: list[str], ticks_per_bar: int, unit: float, tok_re) -> float:
    """The tick the score first sounds on, in any voice: its first note, or a chord named over whole bars before
    it (not one at the start of the bar a pickup opens, which is not played), as the piano roll finds it."""
    voice = None
    voice_tick: dict[str, float] = {}
    voice_tpb: dict[str, float] = {}
    default_tpb = float(ticks_per_bar)
    first_note = first_chord = float("inf")
    first_note_bar_start = first_chord_bar_start = -1.0
    for line in lines:
        raw = line.strip()
        if not raw or raw.startswith(("%", "w:", "W:")):
            continue
        if raw.startswith("V:"):
            m = re.match(r"^V:\s*(\S+)", raw)
            voice = m.group(1) if m else voice
            if voice is not None:
                voice_tick.setdefault(voice, 0.0)
                voice_tpb.setdefault(voice, default_tpb)
            continue
        if raw.startswith("M:"):
            tpb = _meter_ticks(raw[2:], default_tpb)
            if voice is None:
                default_tpb = tpb
            else:
                voice_tpb[voice] = tpb
            continue
        if re.match(r"^[A-Za-z]:", raw) or voice is None:
            continue
        for bar_text in [b for b in raw.split("|") if b.strip()]:
            bar_start = voice_tick[voice]
            cur_tpb = voice_tpb[voice]
            at = 0.0
            saw_z_bar = False
            for tm in tok_re.finditer(bar_text):
                tick = bar_start + at
                if tm.group(1):
                    if tick < first_chord:
                        first_chord = tick
                        first_chord_bar_start = bar_start
                elif tm.group(2):
                    if tm.group(2) == "Z":
                        at += _written_length(tm.group(3)) * cur_tpb
                        saw_z_bar = True
                    else:
                        at += _written_length(tm.group(3)) * unit
                elif tm.group(4):
                    if re.match(r"[A-Za-z]:", tm.group(4)):
                        if tm.group(4).startswith("M:"):
                            cur_tpb = _meter_ticks(tm.group(4)[2:], cur_tpb)
                            voice_tpb[voice] = cur_tpb
                        continue
                    inner = re.search(r"[A-Ga-g][,\']*([\d/]+)", tm.group(4))
                    if tick < first_note:
                        first_note = tick
                        first_note_bar_start = bar_start
                    at += _written_length(tm.group(5)) * (_written_length(inner.group(1)) if inner else 1.0) * unit
                elif tm.group(7):
                    if tick < first_note:
                        first_note = tick
                        first_note_bar_start = bar_start
                    at += _written_length(tm.group(8)) * unit
            voice_tick[voice] = bar_start + (at if saw_z_bar else cur_tpb)
    first = first_note
    if first_chord < first_note and (first_note == float("inf") or first_chord_bar_start != first_note_bar_start):
        first = first_chord
    return 0.0 if first == float("inf") else first


def _pickup_before(notes: list[dict[str, Any]], tick: float, ticks_per_bar: float) -> float:
    """Where a section's singing starts.  Its first words are often sung just before its bar line, as a pickup: notes
    in the bar before it that follow a beat's rest and run on into it are its own, if there are two or more: a lone
    one is as often a stray from the band, as transcribed (pianoroll.js pickupBefore)."""
    def rest(i: int) -> float:
        return notes[i]["start_tick"] - notes[i - 1]["start_tick"] - notes[i - 1]["dur"]
    first = next((i for i, n in enumerate(notes) if n["start_tick"] >= tick), 0)
    if first < 1 or notes[first]["start_tick"] - tick > 2:
        return tick
    start = first
    while start > 0 and notes[start - 1]["start_tick"] >= tick - ticks_per_bar and rest(start) < 4:
        start -= 1
    return notes[start]["start_tick"] if start < first - 1 and (start == 0 or rest(start) >= 4) else tick


def align_lyrics_to_abc(abc_text: str, lyrics_text: str, name_sections: bool = False,
                        heard: dict[str, Any] | None = None,
                        notes_out: list | None = None) -> str:
    """Embed lyrics into an ABC score with accurate w: lines matched to vocal melody notes.

    With `heard` ({"words": [[start, end, word], ...], "beats": [...], "downbeats": [...]}, seconds in the audio the
    score was transcribed from), each word goes on the note it is heard sung on (place_heard_words); the words are
    fitted to the melody alone when too few of them can be.

    Preserves ABC headers, chords, instrument staves, and section markers.  The sections keep the names the score
    gives them unless `name_sections` is asked for: a MIDI import, whose sections have no names of their own, takes
    them from the lyrics.  Renamed from words that were out of step with the sections (sections moved and words
    not), a transcribed score's sections were named for the wrong music, and the render sang a chorus's words to
    a verse.
    
    With `notes_out`, the Vocal notes are added to it as they were given words: each with its tick, length and
    syllable, and whether the syllable opens or closes its line (the Video tab times the sung lines from them).
    """
    if not abc_text or not lyrics_text or not lyrics_text.strip():
        return abc_text

    lyric_sections = sung_sections(lyrics_text)
    if not lyric_sections:
        return abc_text

    lines = abc_text.splitlines()

    # Determine initial header meter
    ticks_per_bar = 16
    for l in lines:
        if l.startswith("M:"):
            tpb_val = _meter_ticks(l[2:], 16.0)
            ticks_per_bar = max(1, round(tpb_val))
            break
    # Everything below counts in sixteenths: a rest of four is a beat's breath, a bar is sixteen.
    # A score says what its own lengths count in (L:1/32 for most plans, L:1/16 for most
    # transcriptions), and read as sixteenths regardless, a bar of thirty-two ran on into the
    # next bar and the notes of two bars were taken in the wrong order.
    unit = 16.0 / 8
    for l in lines:
        m = re.match(r"L:\s*(\d+)\s*/\s*(\d+)", l)
        if m and int(m.group(2)):
            unit = 16.0 * int(m.group(1)) / int(m.group(2))
            break

    # Parse vocal notes and bar structure from ABC, tracking mid-song meter changes (M:2/4, [M:3/4], ...)
    # Note regex: chord "...", rest z\d*, bracket chord [...]\d*, single note [_^=]*[A-Ga-g][,']*\d*
    tok_re = re.compile(
        r'\"([^\"]*)\"|([zZ])([\d/]*)|\[([^\]]+)\]([\d/]*)(-?)|([_^=]*[A-Ga-g][,\']*)([\d/]*)(-?)'
    )

    vocal_notes: list[dict[str, Any]] = []
    # Structure of lines: list of (line_type, content, extra_info)
    # line_type: 'header', 'section', 'voice_header', 'music_vocal', 'music_other', 'w_line', 'comment'
    parsed_lines = []
    curr_voice = None
    curr_bar = 0
    curr_tick = 0.0
    vocal_tpb = float(ticks_per_bar)
    bar_starts: list[float] = []

    # Map bar_num -> list of note objects
    bar_to_notes: dict[int, list[dict[str, Any]]] = {}
    # Track section tags with bar indices
    score_sections: list[dict[str, Any]] = []
    curr_sec_name = "% verse"

    for l in lines:
        raw = l.strip()
        if not raw:
            parsed_lines.append(("empty", l, None))
            continue
        if raw.startswith("w:") or raw.startswith("W:"):
            # Skip existing lyric lines; will be regenerated freshly
            continue
        if raw.startswith("%"):
            curr_sec_name = raw
            score_sections.append({"bar": curr_bar, "text": raw})
            parsed_lines.append(("section", l, curr_bar))
            continue
        if raw.startswith("V:"):
            vm = re.match(r"^V:\s*(\S+)", raw)
            if vm:
                curr_voice = vm.group(1)
            parsed_lines.append(("voice_header", l, curr_voice))
            continue
        if re.match(r"^[A-Za-z]:", raw):
            if raw.startswith("M:") and curr_voice in (None, "Vocal"):
                vocal_tpb = _meter_ticks(raw[2:], vocal_tpb)
            parsed_lines.append(("header", l, None))
            continue

        if curr_voice == "Vocal":
            # Musical bars line for Vocal
            bar_strs = [b.strip() for b in raw.split("|") if b.strip()]
            line_bar_indices = []
            for b_str in bar_strs:
                b_num = curr_bar
                b_start = curr_tick
                b_tpb = vocal_tpb
                curr_bar += 1
                bar_starts.append(b_start)
                line_bar_indices.append(b_num)
                b_notes = []
                cur_t = 0.0
                saw_z_bar = False
                for tm in tok_re.finditer(b_str):
                    if tm.group(1):  # chord
                        pass
                    elif tm.group(2):  # rest
                        if tm.group(2) == "Z":      # whole bars of rest
                            cur_t += _written_length(tm.group(3)) * b_tpb
                            saw_z_bar = True
                        else:
                            cur_t += _written_length(tm.group(3)) * unit
                    elif tm.group(4):  # chord bracket
                        if re.match(r"[A-Za-z]:", tm.group(4)):     # a field in the line, [M:2/4]: not a note
                            if tm.group(4).startswith("M:"):
                                b_tpb = _meter_ticks(tm.group(4)[2:], b_tpb)
                                vocal_tpb = b_tpb
                            continue
                        inner = re.search(r"[A-Ga-g][,\']*([\d/]+)", tm.group(4))
                        c_dur = _written_length(tm.group(5)) * (_written_length(inner.group(1)) if inner else 1.0) * unit
                        tied = tm.group(6) == "-"
                        note_obj = {
                            "bar": b_num,
                            "tick_in_bar": cur_t,
                            "start_tick": b_start + cur_t,
                            "dur": c_dur,
                            "tied": tied,
                            "pitch": tm.group(4),
                            "lyric": "",
                        }
                        b_notes.append(note_obj)
                        vocal_notes.append(note_obj)
                        cur_t += c_dur
                    elif tm.group(7):  # single note
                        n_dur = _written_length(tm.group(8)) * unit
                        tied = tm.group(9) == "-"
                        note_obj = {
                            "bar": b_num,
                            "tick_in_bar": cur_t,
                            "start_tick": b_start + cur_t,
                            "dur": n_dur,
                            "tied": tied,
                            "pitch": tm.group(7),
                            "lyric": "",
                        }
                        b_notes.append(note_obj)
                        vocal_notes.append(note_obj)
                        cur_t += n_dur
                bar_to_notes[b_num] = b_notes
                if saw_z_bar and b_tpb > 0:
                    z_bars = max(1, int(round(cur_t / b_tpb)))
                    curr_bar += z_bars - 1
                    curr_tick = b_start + cur_t
                else:
                    curr_tick = b_start + b_tpb
            parsed_lines.append(("music_vocal", l, line_bar_indices))
        else:
            parsed_lines.append(("music_other", l, None))

    if not vocal_notes:
        return abc_text

    vocal_notes.sort(key=lambda n: n["start_tick"])
    for ni in range(1, len(vocal_notes)):
        prev_n = vocal_notes[ni - 1]
        curr_n = vocal_notes[ni]
        if prev_n.get("tied") and abs(curr_n["start_tick"] - (prev_n["start_tick"] + prev_n["dur"])) < 1e-6:
            curr_n["tied_from_prev"] = True

    # Group vocal notes by score section
    if not score_sections:
        score_sections = [{"bar": 0, "text": "% verse"}]
    else:
        score_sections.sort(key=lambda x: x["bar"])

    vocal_score_sections = []
    starts = [_pickup_before(vocal_notes, bar_starts[s["bar"]], ticks_per_bar) if s["bar"] < len(bar_starts) else float("inf")
              for s in score_sections] + [float("inf")]
    for si, s_item in enumerate(score_sections):
        sec_notes = [n for n in vocal_notes if starts[si] <= n["start_tick"] < starts[si + 1]]
        if len(sec_notes) >= MIN_SUNG_NOTES or (sec_notes and len(score_sections) == 1):
            vocal_score_sections.append({
                "bar": s_item["bar"],
                "text": s_item["text"],
                "notes": sec_notes,
            })

    # Subdivide coarse sections at musical pauses if score has fewer sections than lyrics
    if vocal_score_sections and len(vocal_score_sections) < len(lyric_sections):
        refined = []
        for sec_item in vocal_score_sections:
            notes = sec_item["notes"]
            splits = [0]
            last_b = notes[0]["bar"]
            for ni in range(len(notes) - 1):
                e1 = notes[ni]["start_tick"] + notes[ni]["dur"]
                s2 = notes[ni + 1]["start_tick"]
                gap = s2 - e1
                b2 = notes[ni + 1]["bar"]
                if (gap >= 5 or (b2 - last_b) >= 14) and (b2 - last_b) >= 6:
                    splits.append(ni + 1)
                    last_b = b2
            splits.append(len(notes))
            if len(splits) > 2:
                for sp in range(len(splits) - 1):
                    sub_notes = notes[splits[sp] : splits[sp + 1]]
                    if sub_notes:
                        # The first piece is the section itself, keyed by the bar of its "%" line, so the
                        # name the lyrics give it is written there even when it opens with rests.
                        sub_bar = sec_item["bar"] if sp == 0 else sub_notes[0]["bar"]
                        refined.append({
                            "bar": sub_bar,
                            "text": sec_item["text"] if sp == 0 else "% verse",
                            "notes": sub_notes,
                        })
            else:
                refined.append(sec_item)
        if len(refined) > len(vocal_score_sections):
            vocal_score_sections = refined

    # Assign lyric sections monotonically to vocal score sections
    assigned_count = 0
    bar_to_section_tag: dict[int, str] = {}
    lyric_starts: dict[int, int] = {}
    has_explicit_lyric_sections = any(bool(s.get("name")) for s in lyric_sections)
    # The same count of sections can still be out of step: a heard line that runs across a section's end is filed
    # under the next one, so one section has more words than its notes and the one before it is left short.  A
    # section whose words cannot fit its notes is that sign, and the words are then fitted to the whole melody too.
    overflow = len(vocal_score_sections) == len(lyric_sections) and any(
        len(tokenize_lyric_lines(lsec["lines"])) > sum(1 for n in ssec["notes"] if not n.get("tied_from_prev"))
        for lsec, ssec in zip(lyric_sections, vocal_score_sections))
    if vocal_score_sections and lyric_sections and (len(vocal_score_sections) != len(lyric_sections) or overflow):
        # The score's sections were guessed from rests and the lyrics' from their headings, and
        # they rarely agree.  Sharing the lyric sections out by count puts a line in the wrong
        # place and every later one follows, so the words are fitted to the whole melody at once.
        all_lines: list[str] = []
        owners: list[int] = []
        for li, lsec in enumerate(lyric_sections):
            all_lines.extend(lsec["lines"])
            owners.extend([li] * len(lsec["lines"]))
        sung_notes = [n for s in vocal_score_sections for n in s["notes"]]
        assigned_count += assign_lyrics_to_vocal_notes(all_lines, sung_notes or vocal_notes, ticks_per_bar, owners)
        if has_explicit_lyric_sections:
            # Where each lyric section's first word is sung: a MIDI import's score is cut there (split_score_at).
            for n in sorted(sung_notes or vocal_notes, key=lambda n: n["start_tick"]):
                owner = n.get("lyric_section")
                if owner is not None and n.get("lyric") not in ("", "_") and owner not in lyric_starts:
                    lyric_starts[owner] = n["bar"]
            for si, sec_item in enumerate(vocal_score_sections):
                for n in sec_item["notes"]:
                    if n.get("lyric_section") is not None and n.get("lyric") not in ("", "_"):
                        tag = clean_section_tag(lyric_sections[n["lyric_section"]].get("name", ""), own_section_name(sec_item["text"]))
                        bar_to_section_tag[sec_item["bar"]] = f"% {tag}"
                        break
    elif vocal_score_sections and lyric_sections:
        curr_lyric_idx = 0
        num_score = len(vocal_score_sections)
        num_lyric = len(lyric_sections)
        last_assigned_tag = "outro"

        for vsi in range(num_score):
            target_sec = vocal_score_sections[vsi]
            target_notes = target_sec["notes"]
            if not target_notes:
                continue

            rem_score = num_score - vsi
            rem_lyric = num_lyric - curr_lyric_idx

            if rem_lyric <= 0:
                if has_explicit_lyric_sections:
                    bar_to_section_tag[target_sec["bar"]] = f"% {last_assigned_tag}"
                for n in target_notes:
                    n["lyric"] = "_"
                continue

            lines_to_assign = []
            assigned_tag = "verse"
            if rem_score <= 1:
                assigned_tag = clean_section_tag(lyric_sections[curr_lyric_idx].get("name", ""), own_section_name(target_sec["text"]))
                for li in range(curr_lyric_idx, num_lyric):
                    lines_to_assign.extend(lyric_sections[li]["lines"])
                curr_lyric_idx = num_lyric
            elif rem_score <= rem_lyric:
                take_count = rem_lyric // rem_score
                assigned_tag = clean_section_tag(lyric_sections[curr_lyric_idx].get("name", ""), own_section_name(target_sec["text"]))
                for li2 in range(curr_lyric_idx, curr_lyric_idx + take_count):
                    lines_to_assign.extend(lyric_sections[li2]["lines"])
                curr_lyric_idx += take_count
            else:
                assigned_tag = clean_section_tag(lyric_sections[curr_lyric_idx].get("name", ""), own_section_name(target_sec["text"]))
                lines_to_assign = lyric_sections[curr_lyric_idx]["lines"]
                curr_lyric_idx += 1

            last_assigned_tag = assigned_tag
            if has_explicit_lyric_sections:
                bar_to_section_tag[target_sec["bar"]] = f"% {assigned_tag}"
            if lines_to_assign:
                assigned_count += assign_lyrics_to_vocal_notes(lines_to_assign, target_notes, ticks_per_bar)

    # Fallback global alignment if no lyrics assigned
    if assigned_count == 0:
        all_lines = []
        for lsi in lyric_sections:
            all_lines.extend(lsi["lines"])
        assigned_count += assign_lyrics_to_vocal_notes(all_lines, vocal_notes, ticks_per_bar)

    first_tick = _first_sound(lines, ticks_per_bar, unit, tok_re) if heard and heard.get("words") else 0.0
    score_bpm_val = _score_bpm(lines) if heard and heard.get("words") else None
    groups_for_heard = _note_groups(vocal_notes) if heard and heard.get("words") else []
    if groups_for_heard:
        sec_bars = {s["bar"] for s in score_sections if s["bar"] > 0}
        for g in groups_for_heard:
            m0 = g["members"][0]
            g["starts_section"] = m0["bar"] in sec_bars and m0["tick_in_bar"] == 0
    timed_lines: list[str] = []
    owners: list[int] = []
    if heard and heard.get("words"):
        for li, lsec in enumerate(lyric_sections):
            timed_lines.extend(lsec["lines"])
            owners.extend([li] * len(lsec["lines"]))
    solved_anchors = (
        heard.get("anchors")
        or solve_beat_anchors(
            groups_for_heard, timed_lines, heard["words"], first_tick, ticks_per_bar,
            heard.get("beats") or [], heard.get("downbeats"), score_bpm_val,
        )
    ) if heard and heard.get("words") else None
    clock = beat_clock(first_tick, ticks_per_bar,
                       heard.get("beats") or [], heard.get("downbeats"),
                       score_bpm_val, anchors=solved_anchors) if heard and heard.get("words") else None
    if clock:
        if place_heard_words(groups_for_heard, timed_lines, heard["words"], clock, owners, ticks_per_bar):
            # The sections are named from where each one's words are now sung.
            bar_to_section_tag.clear()
            lyric_starts.clear()
            if has_explicit_lyric_sections:
                for n in vocal_notes:
                    owner = n.get("lyric_section")
                    if owner is not None and n.get("lyric") not in ("", "_") and owner not in lyric_starts:
                        lyric_starts[owner] = n["bar"]
                for sec_item in vocal_score_sections:
                    for n in sec_item["notes"]:
                        if n.get("lyric_section") is not None and n.get("lyric") not in ("", "_"):
                            tag = clean_section_tag(lyric_sections[n["lyric_section"]].get("name", ""),
                                                    own_section_name(sec_item["text"]))
                            bar_to_section_tag[sec_item["bar"]] = f"% {tag}"
                            break

    if notes_out is not None:
        notes_out.extend(vocal_notes)

    # Reconstruct ABC text with w: lines
    out_lines = []
    for l_type, l_content, l_extra in parsed_lines:
        if l_type == "section":
            sec_bar = l_extra
            new_tag = bar_to_section_tag.get(sec_bar) if name_sections else None
            if new_tag:
                out_lines.append(new_tag)
            else:
                out_lines.append(l_content)
        elif l_type == "music_vocal":
            out_lines.append(l_content)
            # Build matching w: line for the bars in this line
            bar_indices = l_extra
            bar_lyric_tokens = []
            has_lyrics_in_line = False

            for b_idx in bar_indices:
                b_notes = bar_to_notes.get(b_idx, [])
                tokens_in_bar = []
                for n in b_notes:
                    lyr = n.get("lyric", "")
                    if lyr:
                        tokens_in_bar.append(lyr)
                        has_lyrics_in_line = True
                    else:
                        tokens_in_bar.append("*")
                while tokens_in_bar and tokens_in_bar[-1] == "*":
                    tokens_in_bar.pop()
                bar_lyric_tokens.append(" ".join(tokens_in_bar))

            if has_lyrics_in_line:
                w_str = "w: " + " | ".join(bar_lyric_tokens) + " |"
                out_lines.append(w_str)
        else:
            out_lines.append(l_content)

    fitted = "\n".join(out_lines) + "\n"
    if name_sections and len(lyric_starts) > 1:
        # A guessed score whose sections do not match the lyrics' (a MIDI file's are guessed from its rests, and the
        # words were fitted to the whole melody above): the render pairs the words' sections with the score's in
        # order, so it sang one section's words to another's tune.  The score is cut where each section of the words
        # starts, and each piece takes that section's name.
        cuts, last = [], -1
        for owner in sorted(lyric_starts):
            bar = lyric_starts[owner]
            if bar > last:
                cuts.append((bar, clean_section_tag(lyric_sections[owner].get("name", ""))))
                last = bar
        fitted = split_score_at(fitted, cuts) or fitted
    return fitted


BARS_PER_LINE = 4


def split_score_at(abc_text: str, cuts: list[tuple[int, str]]) -> str | None:
    """The score with its sections cut at `cuts` ((bar, name), bars counted from 0) instead of where they were; the
    sections before the first cut are kept as they are.  Every voice is cut at the same bar and keeps its notes, and
    the Vocal voice its words.  None for a score laid out other than as a MIDI import writes one (each section's
    voices in plain bars, the same number in each), which is left as it is."""
    if not cuts:
        return None
    head: list[str] = []
    sections: list[dict[str, Any]] = []      # {"name", "start"}: where each existing section starts, in bars
    bars: dict[str, list[str]] = {}
    words: list[str | None] = []             # the Vocal voice's words, bar by bar
    order: list[str] = []
    voice = None
    last_vocal: list[int] = []
    for line in abc_text.splitlines():
        raw = line.strip()
        if not raw:
            continue
        if raw.startswith("%"):
            if order and len({len(b) for b in bars.values()}) != 1:
                return None
            sections.append({"name": raw, "start": len(bars.get(order[0], [])) if order else 0})
            voice = None
            continue
        if not sections:
            head.append(line)
            continue
        if raw.startswith("V:"):
            voice = (raw[2:].split() or [""])[0]
            if voice not in bars:
                if sections[-1]["start"] and order:
                    return None              # a voice that starts late: not a layout this knows
                bars[voice] = []
                order.append(voice)
            continue
        if raw.startswith("w:"):
            if voice != "Vocal" or not last_vocal:
                return None
            groups = raw[2:].split("|")
            if groups and not groups[-1].strip():
                groups = groups[:-1]
            if len(groups) != len(last_vocal):
                return None
            for index, group in zip(last_vocal, groups):
                words[index] = group.strip()
            last_vocal = []
            continue
        if re.match(r"^[A-Za-z]:", raw) or voice is None or "::" in raw or ":|" in raw or "|:" in raw or "[|" in raw:
            return None                      # a field in the body, repeats or endings: left as it is
        pieces = [b for b in raw.split("|") if b.strip()]
        start = len(bars[voice])
        bars[voice].extend(b.strip() for b in pieces)
        if voice == "Vocal":
            words.extend([None] * len(pieces))
            last_vocal = list(range(start, start + len(pieces)))
    if "Vocal" not in bars or len({len(b) for b in bars.values()}) != 1:
        return None
    total = len(bars["Vocal"])
    first = cuts[0][0]
    starts = [(sec["start"], sec["name"]) for sec in sections if sec["start"] < first]
    starts += [(bar, f"% {name}") for bar, name in cuts if 0 <= bar < total]
    if not starts or starts[0][0] != 0:
        return None
    out = list(head)
    for i, (start, name) in enumerate(starts):
        end = starts[i + 1][0] if i + 1 < len(starts) else total
        out.append(name)
        for voice in order:
            out.append(f"V: {voice}")
            for at in range(start, end, BARS_PER_LINE):
                upto = min(end, at + BARS_PER_LINE)
                out.append("|".join(bars[voice][at:upto]) + "|")
                if voice == "Vocal":
                    said = [words[k] or "" for k in range(at, upto)]
                    if any(said):
                        out.append("w: " + " | ".join(said) + " |")
    return "\n".join(out) + "\n"

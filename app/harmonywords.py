"""Harmony on chosen words (#91): a take's words as its lyrics write them, at the times they are sung.

The score cannot say where a word is sung.  A transcribed score's words were fitted to notes that a cover may sing
elsewhere (whole lines left out, sections named one along from the singing), and a planned song's render drifts from
its score's clock by seconds over a song.  So the take's separated vocal is heard instead: Whisper writes down what is
sung and when, word by word (jobs.hear_words), once per vocal.  The lyrics' words are matched to what was heard, in
order and by their letters, so a misheard word still takes the time of what was heard in its place; the lyrics' words
it did not hear are given what was sung between their neighbours.  Each lyric line goes in the section it starts in.
"""
from __future__ import annotations

import difflib
import re

from . import aligner
from .identities import STOCK_PHRASES

# Heard words this alike (difflib's ratio of their letters) or more count as the same word.
ALIKE = 0.6
# Words of the lyrics Whisper heard nothing in place of are spread over the singing (or the time) between the heard words
# either side, when that is no longer than this many seconds a word; past it they cannot be placed, and are left out.
MOST_GAP_A_WORD = 2.5
# A silence at least this long (seconds) separates distinct sections (e.g. an instrumental break): a missed run that
# belongs to one lyric section is kept on the side of its own section rather than stretched across the break.
SECTION_GAP = 4.0
# A clipped vocal tail or lead-in of a neighbouring line shorter than this (seconds) is ignored when separate singing
# exists for the missed line.
TAIL_MAX = 1.0


def _letters(text: str) -> str:
    return re.sub(r"[^\w]|_", "", (text or "").lower().replace("’", "'"))


def heard(segments: list[dict]) -> list[tuple[float, float, str]]:
    """The heard words in order, (start, end, word): each segment's own words, or, from an engine that gives none,
    its text spread over the segment by the words' lengths."""
    out: list[tuple[float, float, str]] = []
    for seg in segments or []:
        if STOCK_PHRASES.match(str(seg.get("text") or "").strip()):
            continue                   # what Whisper writes over silence ("Thank you."), not singing
        words = seg.get("words")
        if words:
            out.extend((float(a), float(b), str(w).strip()) for a, b, w in words if str(w).strip())
            continue
        tokens = str(seg.get("text") or "").split()
        total = sum(len(t) for t in tokens) or 1
        at, span = float(seg.get("start") or 0.0), float(seg.get("end") or 0.0) - float(seg.get("start") or 0.0)
        for token in tokens:
            share = span * len(token) / total
            out.append((round(at, 2), round(at + share, 2), token))
            at += share
    return [w for w in out if _letters(w[2])]


def match(wanted: list[str], got: list[str]) -> list[int | None]:
    """For each wanted word, the index of the heard word it is (or None): the order-keeping matching of the most
    likeness, so a repeated chorus is matched to its own singing and a word heard in no line is passed over."""
    a = [_letters(w) for w in wanted]
    b = [_letters(w) for w in got]
    n, m = len(a), len(b)
    like = [[0.0] * (m + 1) for _ in range(n + 1)]
    score = [[0.0] * (m + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        row, up = score[i], score[i - 1]
        for j in range(1, m + 1):
            x, y = a[i - 1], b[j - 1]
            r = 1.0 if x == y else difflib.SequenceMatcher(None, x, y).ratio() if x[:1] == y[:1] or abs(len(x) - len(y)) < 3 else 0.0
            like[i][j] = r if r >= ALIKE else 0.0
            row[j] = max(up[j], row[j - 1], up[j - 1] + like[i][j])
    out: list[int | None] = [None] * n
    i, j = n, m
    while i and j:
        if like[i][j] and score[i][j] == score[i - 1][j - 1] + like[i][j]:
            out[i - 1] = j - 1
            i, j = i - 1, j - 1
        elif score[i][j] == score[i - 1][j]:
            i -= 1
        else:
            j -= 1
    return out


def _spread(run: list[dict], pieces: list[tuple[float, float]]) -> None:
    """Words given times over stretches of singing, one after another, each its share by its length and kept within
    one stretch so no single word bridges a silence."""
    if len(pieces) == 1:
        a, b = pieces[0]
        total = sum(len(_letters(w["text"])) for w in run) or 1
        done = 0.0
        for w in run:
            share = (b - a) * len(_letters(w["text"])) / total
            w["at"], w["to"] = round(a + done, 2), round(a + done + share, 2)
            done += share
        return
    total_time = sum(b - a for a, b in pieces)
    total = sum(len(_letters(w["text"])) for w in run) or 1
    buckets: list[list[dict]] = [[] for _ in pieces]
    done = 0.0
    for w in run:
        share = total_time * len(_letters(w["text"])) / total
        mid = done + share * 0.5
        done += share
        acc = 0.0
        chosen = len(pieces) - 1
        for idx, (a, b) in enumerate(pieces):
            acc += b - a
            if mid <= acc:
                chosen = idx
                break
        buckets[chosen].append(w)
    for group, piece in zip(buckets, pieces):
        if group:
            _spread(group, [piece])


def _cluster_for_run(items: list, run: list[dict], prev_word: dict | None, next_word: dict | None) -> list:
    """When `run` belongs to one lyric section attached to only one neighbour and `items` straddles a long silence
    (e.g. an instrumental break), keep the cluster on the side of `run`'s own section."""
    if len(items) < 2 or not all(w["part"] == run[0]["part"] for w in run):
        return items
    same_prev = prev_word is not None and prev_word["part"] == run[0]["part"]
    same_next = next_word is not None and next_word["part"] == run[0]["part"]
    if same_prev == same_next:
        return items
    clusters = [[items[0]]]
    for item in items[1:]:
        if item[0] - clusters[-1][-1][1] >= SECTION_GAP:
            clusters.append([item])
        else:
            clusters[-1].append(item)
    if len(clusters) == 1:
        return items
    return clusters[-1] if same_next else clusters[0]


def _singing_for_run(sung: list[list[float]] | None, lo: float, hi: float, run: list[dict],
                     prev_word: dict | None, next_word: dict | None) -> list[tuple[float, float]]:
    """The sung stretches between `lo` and `hi` that belong to `run`, dropping clipped decaying tails of the previous
    phrase or early lead-ins of the next phrase when separate singing exists, and staying on `run`'s side of a long
    instrumental break."""
    hits = [(max(a, lo), min(b, hi), a < lo, b > hi) for a, b in (sung or []) if min(b, hi) > max(a, lo)]
    if len(hits) > 1 and prev_word is not None and hits[0][2]:
        if run[0]["part"] != prev_word["part"] or (run[0]["line"] != prev_word["line"] and hits[0][1] - hits[0][0] < TAIL_MAX):
            hits = hits[1:]
    if len(hits) > 1 and next_word is not None and hits[-1][3]:
        if run[-1]["part"] != next_word["part"] or (run[-1]["line"] != next_word["line"] and hits[-1][1] - hits[-1][0] < TAIL_MAX):
            hits = hits[:-1]
    trimmed = [(a, b) for a, b, _, _ in hits]
    return _cluster_for_run(trimmed, run, prev_word, next_word)


def timed(lyrics: str | None, segments: list[dict], sung: list[list[float]] | None = None) -> list[dict]:
    """The lyrics' sung words with where each is sung: {text, line and part (the lyrics' line and section, counted over
    the song), at, to}, seconds.  `sung` is where the vocal sings ([start, end], ...), for words Whisper did not hear:
    a line it missed is given the singing between the words either side of it.  Words that cannot be placed are left
    out."""
    words: list[dict] = []
    line_no = 0
    for part, section in enumerate(aligner.sung_sections(lyrics or "")):
        for line in section.get("lines") or []:
            for token in str(line).split():
                if _letters(token):
                    words.append({"text": token, "line": line_no, "part": part})
            line_no += 1
    got = heard(segments)
    if not words or not got:
        return []
    found = match([w["text"] for w in words], [g[2] for g in got])
    for word, index in zip(words, found):
        if index is not None:
            word["at"], word["to"] = got[index][0], got[index][1]
    # Runs of words not heard: what was heard between the heard words either side of them that matched nothing (a
    # word misheard as two, a made-up name heard as other words), or else the time between those words.
    i = 0
    while i < len(words):
        if "at" in words[i]:
            i += 1
            continue
        k = i
        while k < len(words) and "at" not in words[k]:
            k += 1
        run = words[i:k]
        prev_word = words[i - 1] if i > 0 else None
        next_word = words[k] if k < len(words) else None
        first = found[i - 1] + 1 if i > 0 else 0
        last = found[k] if k < len(words) else len(got)
        between = _cluster_for_run(got[first:last], run, prev_word, next_word)
        if len(between) >= len(run):
            # As many stretches of what was heard as there are words, cut where the singing pauses longest: a name
            # sung twice and heard as "you're falling", "you'll fall in" is one word over each.
            cuts = sorted(sorted(range(1, len(between)), key=lambda n: between[n][0] - between[n - 1][1],
                                 reverse=True)[:len(run) - 1])
            for w, a, b in zip(run, [0] + cuts, cuts + [len(between)]):
                w["at"], w["to"] = between[a][0], between[b - 1][1]
            i = k
            continue
        lo = prev_word["to"] if prev_word is not None else 0.0
        hi = next_word["at"] if next_word is not None else float("inf")
        singing = _singing_for_run(sung, lo, hi, run, prev_word, next_word)
        if between:
            pieces = [(between[0][0], between[-1][1])]
        elif singing and sum(b - a for a, b in singing) <= MOST_GAP_A_WORD * len(run):
            pieces = singing           # sung, but nothing was heard there
        elif 0 < i and k < len(words) and hi - lo <= MOST_GAP_A_WORD * len(run):
            pieces = [(lo, hi)]
        else:
            pieces = []
        if pieces and pieces[-1][1] > pieces[0][0]:
            _spread(run, pieces)
        i = k
    return [w for w in words if "at" in w]


# A section's edge, as the score places it, is moved to where a section of the lyrics starts being sung, this close:
# the score's clock is a few seconds from the singing at times, and a verse sung from just before its section's edge
# belongs to it.
SECTION_SNAP = 6.0


def _windows_on_lines(windows: list[tuple[int, float, float]], starts: list[float]) -> list[tuple[int, float, float]]:
    """The sections' edges moved to the nearest of `starts` (where the lyrics' sections start being sung) within
    SECTION_SNAP."""
    edges = [start for _, start, _ in windows[1:]]
    moved = []
    for edge in edges:
        near = min(starts, key=lambda s: abs(s - edge), default=None)
        moved.append(near if near is not None and abs(near - edge) <= SECTION_SNAP else edge)
    for n in range(1, len(moved)):
        moved[n] = max(moved[n], moved[n - 1])
    bounds = [windows[0][1]] + moved if windows else []
    return [(index, bounds[n], bounds[n + 1] if n + 1 < len(bounds) else end)
            for n, (index, _, end) in enumerate(windows)]


def snapped_windows(lyrics: str | None, segments: list[dict], windows: list[tuple[int, float, float]],
                    sung: list[list[float]] | None = None) -> list[tuple[int, float, float]]:
    """Section windows moved onto where the lyrics' sections are actually sung (within SECTION_SNAP)."""
    if not windows or not lyrics or not segments:
        return windows
    words = timed(lyrics, segments, sung)
    starts = [w["at"] for n, w in enumerate(words) if n == 0 or words[n - 1]["part"] != w["part"]]
    return _windows_on_lines(windows, starts) if starts else windows


def lines(lyrics: str | None, segments: list[dict], windows: list[tuple[int, float, float]],
          sung: list[list[float]] | None = None) -> dict[str, list[list[dict]]]:
    """The placed words in their lyric lines, by the harmony section each line starts in: {section: [[{text, from,
    to}, ...], ...]}, from and to in seconds of the take.  `windows` are the sections' (index, start, end), as the
    score places them; their edges are moved onto where the lyrics' sections start (_windows_on_lines)."""
    words = timed(lyrics, segments, sung)
    starts = [w["at"] for n, w in enumerate(words) if n == 0 or words[n - 1]["part"] != w["part"]]
    windows = _windows_on_lines(windows, starts)
    out: dict[str, list[list[dict]]] = {}
    last_line, rows, before = None, None, -1.0
    for word in words:
        # Each word's start names it on the page: kept apart from the one before, which Whisper can give the same.
        if word["at"] <= before:
            word["at"] = round(before + 0.01, 2)
            word["to"] = max(word["to"], word["at"])
        before = word["at"]
        if word["line"] != last_line:
            section = next((k for k, start, end in windows if start <= word["at"] < end), None)
            rows = out.setdefault(str(section), []) if section is not None else None
            if rows is not None:
                rows.append([])
            last_line = word["line"]
        if rows is not None:
            rows[-1].append({"text": word["text"], "from": word["at"], "to": word["to"]})
    return out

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
import statistics

from . import aligner
from .identities import STOCK_PHRASES

# Heard words this alike (difflib's ratio of their letters) or more count as the same word.
ALIKE = 0.6
# Words of the lyrics Whisper heard nothing in place of are spread over the singing (or the time) between the heard words
# either side, when that is no longer than this many seconds a word; past it they cannot be placed, and are left out.
MOST_GAP_A_WORD = 2.5
# Lower duration bounds (seconds a word) so unsung sections cannot be crammed into a single clipped or misheard word.
LEAST_GAP_A_WORD = 0.15
LEAST_SHORT_WORD = 0.08
# Upper voiced duration per word when trimming excess outer vocalise phrases from one side of a single-section run.
MOST_SUNG_A_WORD = 1.8
# A silence at least this long (seconds) separates distinct sections (e.g. an instrumental break): a missed run that
# belongs to one lyric section is kept on the side of its own section rather than stretched across the break.
SECTION_GAP = 4.0
# Maximum silence (seconds) between an unmatched cluster and its sole same-section anchor before treating it as unrelated.
ANCHOR_GAP = 2 * SECTION_GAP
# A clipped vocal tail or lead-in of a neighbouring line shorter than this (seconds) is ignored when separate singing
# exists for the missed line.
TAIL_MAX = 1.5


def _letters(text: str) -> str:
    return re.sub(r"[^\w]|_", "", (text or "").lower().replace("’", "'"))


def _heard_with_segments(segments: list[dict]) -> list[tuple[float, float, str, int]]:
    """Like `heard()`, also tagging each word with its Whisper segment index so extra lines break cleanly at segment
    boundaries."""
    out: list[tuple[float, float, str, int]] = []
    for seg_i, seg in enumerate(segments or []):
        if STOCK_PHRASES.match(str(seg.get("text") or "").strip()):
            continue                   # what Whisper writes over silence ("Thank you."), not singing
        words = seg.get("words")
        if words:
            out.extend((float(a), float(b), str(w).strip(), seg_i) for a, b, w in words if str(w).strip())
            continue
        tokens = str(seg.get("text") or "").split()
        total = sum(len(t) for t in tokens) or 1
        at, span = float(seg.get("start") or 0.0), float(seg.get("end") or 0.0) - float(seg.get("start") or 0.0)
        for token in tokens:
            share = span * len(token) / total
            out.append((round(at, 2), round(at + share, 2), token, seg_i))
            at += share
    return [w for w in out if _letters(w[2])]


def heard(segments: list[dict]) -> list[tuple[float, float, str]]:
    """The heard words in order, (start, end, word): each segment's own words, or, from an engine that gives none,
    its text spread over the segment by the words' lengths."""
    return [(a, b, w) for a, b, w, _ in _heard_with_segments(segments)]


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


def _drop_stranding_matches(
    words: list[dict], got: list[tuple[float, float, str]], found: list[int | None]
) -> list[int | None]:
    """Drop isolated cross-line matches that strand an interior word in a zero-gap adjacency (e.g. matching 'the'
    onto an hallucinated 'The' opening the next line)."""
    out = list(found)
    n = len(words)
    for idx in range(n):
        j = out[idx]
        if j is None:
            continue
        if (idx > 0 and out[idx - 1] is not None) or (idx + 1 < n and out[idx + 1] is not None):
            continue
        k = next((m for m in range(idx + 1, n) if out[m] is not None), None)
        if k is not None and k > idx + 1 and out[k] == j + 1 and words[idx]["line"] != words[k]["line"]:
            if got[j + 1][0] - got[j][1] <= 0.1:
                out[idx] = None
                continue
        p = next((m for m in range(idx - 1, -1, -1) if out[m] is not None), None)
        if p is not None and p < idx - 1 and out[p] == j - 1 and words[p]["line"] != words[idx]["line"]:
            if got[j][0] - got[j - 1][1] <= 0.1:
                out[idx] = None
                continue
    return out


def _has_voiced_overlap(start: float, end: float, sung: list[list[float]] | None) -> bool:
    """Whether `[start, end]` overlaps tracked voiced singing (always True when `sung` is omitted)."""
    if not sung:
        return True
    return any(min(float(pb), end) > max(float(pa), start) for pa, pb in sung)


def _min_run_span(run: list[dict], min_word_dur: float) -> float:
    """Minimum plausible span (seconds) for an unmatched run so short fused pairs stay valid while long unsung
    runs cannot collapse into a blip."""
    if len(run) >= 3:
        return min_word_dur * len(run)
    if len(run) == 2:
        return LEAST_SHORT_WORD * 2
    return 0.0


def _cluster_for_run(items: list, run: list[dict], prev_word: dict | None, next_word: dict | None) -> list:
    """When `run` belongs to one lyric section attached to only one neighbour and `items` straddles a long silence
    (e.g. an instrumental break), keep the cluster on the side of `run`'s own section and drop clusters too far
    from that anchor."""
    if not items or not all(w["part"] == run[0]["part"] for w in run):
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
    chosen = clusters[-1] if same_next else clusters[0]
    if same_next and next_word["at"] - chosen[-1][1] >= ANCHOR_GAP:
        return []
    if same_prev and chosen[0][0] - prev_word["to"] >= ANCHOR_GAP:
        return []
    return chosen


def _singing_for_run(sung: list[list[float]] | None, lo: float, hi: float, run: list[dict],
                     prev_word: dict | None, next_word: dict | None,
                     min_word_dur: float = LEAST_GAP_A_WORD) -> list[tuple[float, float]]:
    """The sung stretches between `lo` and `hi` that belong to `run`, dropping clipped decaying tails of the previous
    phrase or early lead-ins of the next phrase when separate singing exists, staying on `run`'s side of a long
    instrumental break, and trimming excess outer vocalise phrases from an unanchored side."""
    hits = [(max(a, lo), min(b, hi), a < lo, b > hi) for a, b in (sung or []) if min(b, hi) > max(a, lo)]
    if len(hits) > 1 and prev_word is not None and hits[0][2]:
        if run[0]["part"] != prev_word["part"] or (run[0]["line"] != prev_word["line"] and hits[0][1] - hits[0][0] < TAIL_MAX):
            hits = hits[1:]
    if len(hits) > 1 and next_word is not None and hits[-1][3]:
        if run[-1]["part"] != next_word["part"] or (run[-1]["line"] != next_word["line"] and hits[-1][1] - hits[-1][0] < TAIL_MAX):
            hits = hits[:-1]
    trimmed = [(a, b) for a, b, _, _ in hits]
    clustered = _cluster_for_run(trimmed, run, prev_word, next_word)
    if len(clustered) > 1 and all(w["part"] == run[0]["part"] for w in run):
        same_prev = prev_word is not None and prev_word["part"] == run[0]["part"]
        same_next = next_word is not None and next_word["part"] == run[0]["part"]
        if same_prev != same_next:
            max_sung = MOST_SUNG_A_WORD * len(run)
            min_sung = _min_run_span(run, min_word_dur)
            total = sum(b - a for a, b in clustered)
            while len(clustered) > 1 and total > max_sung:
                drop = clustered[0] if same_next else clustered[-1]
                rem = total - (drop[1] - drop[0])
                if rem < min_sung:
                    break
                clustered = clustered[1:] if same_next else clustered[:-1]
                total = rem
    return clustered


def _trim_word_start(at: float, to: float, sung: list[list[float]] | None) -> float:
    """Keep a Whisper word's start out of a previous line's decaying tail or long leading silence.

    Whisper often stamps the first word after a breath right at the end of the previous line.  When voiced singing
    (`sung`) shows a real breath gap (>= 0.35 s) between an earlier phrase tail and a later phrase that carries the
    end of the word (or >= 0.4 s of leading silence before singing starts), move `at` up to just before the real onset
    while keeping an 80 ms consonant margin."""
    if not sung or to <= at:
        return at
    overlaps = [(float(pa), float(pb)) for pa, pb in sung if float(pb) > at and float(pa) < to]
    if not overlaps:
        return at
    if len(overlaps) >= 2 and overlaps[0][0] < at < overlaps[-1][0] < to:
        prev_pb, next_pa, next_pb = overlaps[-2][1], overlaps[-1][0], overlaps[-1][1]
        if next_pa - prev_pb >= 0.35 and next_pb - next_pa >= 0.4 and next_pb >= to - 0.1:
            trimmed = max(prev_pb + 0.02, next_pa - 0.08)
            return round(min(trimmed, to - 0.02), 2) if trimmed < to else at
    if len(overlaps) == 1 and overlaps[0][0] - at >= 0.4 and overlaps[0][0] < to:
        trimmed = max(at, overlaps[0][0] - 0.08)
        return round(min(trimmed, to - 0.02), 2) if trimmed < to else at
    return at


def _timed_with_used(lyrics: str | None, segments: list[dict],
                     sung: list[list[float]] | None = None) -> tuple[list[dict], list[tuple[float, float, str]], set[int]]:
    """Place the lyrics' sung words onto Whisper's heard words, also returning `got` and the indices of `got` used."""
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
        return [], got, set()
    found = _drop_stranding_matches(words, got, match([w["text"] for w in words], [g[2] for g in got]))
    used: set[int] = set()
    matched_durs: list[float] = []
    for word, index in zip(words, found):
        if index is not None:
            at = _trim_word_start(got[index][0], got[index][1], sung)
            to = got[index][1]
            word["at"], word["to"] = at, to
            used.add(index)
            if to > at:
                matched_durs.append(to - at)
    med_word = statistics.median(matched_durs) if len(matched_durs) >= 6 else 0.0
    min_word_dur = max(LEAST_GAP_A_WORD, 0.35 * med_word)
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
        if (prev_word is None or next_word is None) and len({w["part"] for w in run}) > 1:
            anchor = next_word if prev_word is None else prev_word
            run = [w for w in run if w["part"] == anchor["part"]] if anchor is not None else []
        if not run:
            i = k
            continue
        tagged_between = [(got[idx][0], got[idx][1], got[idx][2], idx) for idx in range(first, last)]
        between = _cluster_for_run(tagged_between, run, prev_word, next_word)
        if len(between) >= len(run):
            used.update(item[3] for item in between)
            # As many stretches of what was heard as there are words, cut where the singing pauses longest: a name
            # sung twice and heard as "you're falling", "you'll fall in" is one word over each.
            cuts = sorted(sorted(range(1, len(between)), key=lambda n: between[n][0] - between[n - 1][1],
                                 reverse=True)[:len(run) - 1])
            for w, a, b in zip(run, [0] + cuts, cuts + [len(between)]):
                w["at"], w["to"] = _trim_word_start(between[a][0], between[b - 1][1], sung), between[b - 1][1]
            i = k
            continue
        lo = prev_word["to"] if prev_word is not None else 0.0
        hi = next_word["at"] if next_word is not None else float("inf")
        singing = _singing_for_run(sung, lo, hi, run, prev_word, next_word, min_word_dur)
        min_span = _min_run_span(run, min_word_dur)
        max_span = MOST_GAP_A_WORD * len(run)
        pieces: list[tuple[float, float]] = []
        if between:
            b_start = _trim_word_start(between[0][0], between[-1][1], sung)
            b_end = between[-1][1]
            b_span = b_end - b_start
            if (len(between) * 2 >= len(run)
                    and all(w["part"] == run[0]["part"] for w in run)
                    and min_span <= b_span <= max_span
                    and _has_voiced_overlap(b_start, b_end, sung)):
                pieces = [(b_start, b_end)]
                used.update(item[3] for item in between)
        if not pieces:
            detached_open = (
                (prev_word is None and next_word is not None and run[-1]["part"] != next_word["part"])
                or (next_word is None and prev_word is not None and run[0]["part"] != prev_word["part"])
            )
            sung_dur = sum(b - a for a, b in singing)
            if not detached_open and singing and min_span <= sung_dur <= max_span:
                pieces = singing           # sung, but nothing was heard there
            elif 0 < i and k < len(words) and min_span <= hi - lo <= max_span:
                pieces = [(lo, hi)]
        if pieces and pieces[-1][1] > pieces[0][0]:
            _spread(run, pieces)
        elif (len(run) == 1 and prev_word is not None and next_word is not None
              and prev_word["line"] == run[0]["line"] == next_word["line"]
              and hi <= lo):
            p_dur = prev_word["to"] - prev_word["at"]
            n_dur = next_word["to"] - next_word["at"]
            if max(p_dur, n_dur) >= 0.25:
                if p_dur >= n_dur:
                    _spread([prev_word, run[0]], [(prev_word["at"], prev_word["to"])])
                else:
                    _spread([run[0], next_word], [(next_word["at"], next_word["to"])])
        i = k
    return [w for w in words if "at" in w], got, used


def timed(lyrics: str | None, segments: list[dict], sung: list[list[float]] | None = None) -> list[dict]:
    """The lyrics' sung words with where each is sung: {text, line and part (the lyrics' line and section, counted over
    the song), at, to}, seconds.  `sung` is where the vocal sings ([start, end], ...), for words Whisper did not hear:
    a line it missed is given the singing between the words either side of it.  Words that cannot be placed are left
    out."""
    words, _, _ = _timed_with_used(lyrics, segments, sung)
    return words


# A section's edge, as the score places it, is moved to where a section of the lyrics starts being sung, this close:
# the score's clock is a few seconds from the singing at times, and a verse sung from just before its section's edge
# belongs to it.
SECTION_SNAP = 6.0


def _vocal_starts(segments: list[dict], sung: list[list[float]] | None = None) -> list[float]:
    """Starts of sung words that open after a long wordless break (>= SECTION_GAP), such as a chorus entering after
    an instrumental or humming bridge that the render repeated beyond the written lyrics."""
    got = heard(segments)
    if not got:
        return []
    out: list[float] = []
    prev_end: float | None = None
    for start, end, _ in got:
        if prev_end is not None and start - prev_end >= SECTION_GAP:
            at = _trim_word_start(start, end, sung)
            if sung:
                # Place the boundary cleanly in the silence between the earlier hum/phrase and this new phrase.
                hit = next(((float(pa), float(pb)) for pa, pb in sung if float(pb) > at and float(pa) < end + 0.5), None)
                if hit is not None:
                    prev_pb = max((float(pb) for _, pb in sung if float(pb) <= hit[0]), default=None)
                    if prev_pb is not None and prev_pb < hit[0]:
                        at = round((prev_pb + hit[0]) / 2.0, 2)
            out.append(at)
        prev_end = max(prev_end, end) if prev_end is not None else end
    return out


def _windows_on_lines(windows: list[tuple[int, float, float]], starts: list[float],
                      fallback: list[float] | None = None) -> list[tuple[int, float, float]]:
    """The sections' edges moved to the nearest of `starts` (where the lyrics' sections start being sung) within
    SECTION_SNAP, falling back to `fallback` (wordless-break vocal onsets) when no lyric start is that close."""
    edges = [start for _, start, _ in windows[1:]]
    moved = []
    for edge in edges:
        near = min(starts, key=lambda s: abs(s - edge), default=None)
        if near is not None and abs(near - edge) <= SECTION_SNAP:
            moved.append(near)
        elif fallback:
            fb = min(fallback, key=lambda s: abs(s - edge), default=None)
            moved.append(fb if fb is not None and abs(fb - edge) <= SECTION_SNAP else edge)
        else:
            moved.append(edge)
    for n in range(1, len(moved)):
        moved[n] = max(moved[n], moved[n - 1])
    bounds = [windows[0][1]] + moved if windows else []
    return [(index, bounds[n], bounds[n + 1] if n + 1 < len(bounds) else end)
            for n, (index, _, end) in enumerate(windows)]


def _snap_windows(windows: list[tuple[int, float, float]], words: list[dict], segments: list[dict],
                  sung: list[list[float]] | None = None) -> list[tuple[int, float, float]]:
    starts = [w["at"] for n, w in enumerate(words) if n == 0 or words[n - 1]["part"] != w["part"]]
    fallback = _vocal_starts(segments, sung)
    return _windows_on_lines(windows, starts, fallback=fallback) if (starts or fallback) else windows


def snapped_windows(lyrics: str | None, segments: list[dict], windows: list[tuple[int, float, float]],
                    sung: list[list[float]] | None = None) -> list[tuple[int, float, float]]:
    """Section windows moved onto where the lyrics' sections (or vocal entries after a wordless break) are actually
    sung (within SECTION_SNAP)."""
    if not windows or not lyrics or not segments:
        return windows
    words = timed(lyrics, segments, sung)
    return _snap_windows(windows, words, segments, sung)


def _extra_words(segments: list[dict], used: set[int], placed: list[dict],
                 sung: list[list[float]] | None = None) -> list[dict]:
    """Extra sung lines heard by Whisper that the render added beyond the written lyrics (such as a repeated chorus).

    Only contiguous runs of >= 3 unused heard words (or >= 2 spanning >= 1.5 s) well outside any placed lyric word
    and overlapping voiced singing are kept, split into lyric-sized lines on segment boundaries, punctuation, or pauses."""
    got = _heard_with_segments(segments)
    runs: list[list[tuple[float, float, str, int]]] = []
    cur: list[tuple[float, float, str, int]] = []
    prev_idx = -2
    for idx, item in enumerate(got):
        if idx in used:
            if cur:
                runs.append(cur)
                cur = []
            continue
        if cur and (idx != prev_idx + 1 or item[0] - cur[-1][1] >= 1.0):
            runs.append(cur)
            cur = []
        cur.append(item)
        prev_idx = idx
    if cur:
        runs.append(cur)

    matched_spans = [(w["at"], w["to"]) for w in placed]
    out: list[dict] = []
    next_line = -1
    for run in runs:
        if len(run) < 3 and not (len(run) >= 2 and run[-1][1] - run[0][0] >= 1.5):
            continue
        r_start, r_end = run[0][0], run[-1][1]
        if any(a - 0.5 < r_end and b + 0.5 > r_start for a, b in matched_spans):
            continue
        if sung and not any(min(float(pb), r_end) > max(float(pa), r_start) for pa, pb in sung):
            continue
        # Split long runs into readable lines at Whisper segment boundaries, punctuation, short pauses, or 8 words.
        line_words: list[tuple[float, float, str, int]] = []
        for idx, (a, b, raw, seg_i) in enumerate(run):
            a_trim = _trim_word_start(a, b, sung)
            if line_words and (seg_i != line_words[-1][3] or a_trim - line_words[-1][1] >= 0.45 or len(line_words) >= 8):
                for wa, wb, wt, _ in line_words:
                    out.append({"text": wt, "line": next_line, "part": -1, "at": wa, "to": wb})
                next_line -= 1
                line_words = []
            clean = raw.rstrip(",.;!?") or raw
            line_words.append((a_trim, b, clean, seg_i))
            if raw.endswith((",", ".", ";", "!", "?")) and idx < len(run) - 1:
                for wa, wb, wt, _ in line_words:
                    out.append({"text": wt, "line": next_line, "part": -1, "at": wa, "to": wb})
                next_line -= 1
                line_words = []
        if line_words:
            for wa, wb, wt, _ in line_words:
                out.append({"text": wt, "line": next_line, "part": -1, "at": wa, "to": wb})
            next_line -= 1
    return out


def lines(lyrics: str | None, segments: list[dict], windows: list[tuple[int, float, float]],
          sung: list[list[float]] | None = None) -> dict[str, list[list[dict]]]:
    """The placed words in their lyric lines, by the harmony section each line starts in: {section: [[{text, from,
    to}, ...], ...]}, from and to in seconds of the take.  `windows` are the sections' (index, start, end), as the
    score places them; their edges are moved onto where the lyrics' sections start (_windows_on_lines)."""
    words, _, used = _timed_with_used(lyrics, segments, sung)
    windows = _snap_windows(windows, words, segments, sung)
    extras = _extra_words(segments, used, words, sung)
    if extras:
        # Group by line and sort lines chronologically so extra repeated sections appear where they are sung.
        by_line: list[tuple[float, list[dict]]] = []
        for group_src in (words, extras):
            cur_id, cur_words = None, []
            for w in group_src:
                if w["line"] != cur_id:
                    if cur_words:
                        by_line.append((cur_words[0]["at"], cur_words))
                    cur_id, cur_words = w["line"], [w]
                else:
                    cur_words.append(w)
            if cur_words:
                by_line.append((cur_words[0]["at"], cur_words))
        by_line.sort(key=lambda pair: pair[0])
        words = [w for _, grp in by_line for w in grp]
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


def _lyric_section_label(raw: str) -> str:
    raw = (raw or "").strip()
    if not raw:
        return ""
    from . import voices
    canonical = voices.section_of(f"[{raw}]")
    label = canonical or raw
    return label[0].upper() + label[1:] if label else ""


def section_names(
    lyrics: str | None,
    segments: list[dict],
    windows: list[tuple[int, float, float]],
    sung: list[list[float]] | None = None,
    abc_names: list[str] | None = None,
    unsung: list[int] | None = None,
) -> dict[str, str]:
    """Actual section labels by ABC section index, derived from the matched lyric section headings.

    When a transcribed or planned score's `%` section markers drift or are mislabelled relative to what is actually
    sung (such as a cover with two `% intro` sections shifting Verse/Chorus labels off by one), this maps each sung
    section index to the lyric `[Section]` heading whose words are sung there.  If an interior unsung section still
    carries the old ABC label that the preceding section was just relabelled to, label it `Interlude` so the
    instrumental break does not appear as a duplicate Chorus or Verse."""
    if not windows or not lyrics or not segments:
        return {}
    lyric_secs = aligner.sung_sections(lyrics)
    if not lyric_secs:
        return {}
    words, _, used = _timed_with_used(lyrics, segments, sung)
    if not words:
        return {}
    snapped = _snap_windows(windows, words, segments, sung)
    extras = _extra_words(segments, used, words, sung)
    counts: dict[int, dict[int, int]] = {}
    totals: dict[int, int] = {}
    part_totals: dict[int, int] = {}
    last_line, cur_sec = None, None
    before = -1.0
    for word in words:
        at = round(before + 0.01, 2) if word["at"] <= before else word["at"]
        before = at
        if word["line"] != last_line:
            cur_sec = next((k for k, start, end in snapped if start <= at < end), None)
            last_line = word["line"]
        part = word.get("part", -1)
        if cur_sec is not None:
            totals[cur_sec] = totals.get(cur_sec, 0) + 1
            if 0 <= part < len(lyric_secs):
                by_part = counts.setdefault(cur_sec, {})
                by_part[part] = by_part.get(part, 0) + 1
                part_totals[part] = part_totals.get(part, 0) + 1
    for word in extras:
        sec_idx = next((k for k, start, end in snapped if start <= word["at"] < end), None)
        if sec_idx is not None:
            totals[sec_idx] = totals.get(sec_idx, 0) + 1
    # Only relabel when matched lyric sections map 1-to-1 onto distinct ABC sections.
    # When a render sings faster than the score clock so two lyric sections land in one ABC window,
    # relabelling by word count would overwrite Verse with Chorus or turn instrumental gaps into Interlude.
    matched_parts = {p for by_part in counts.values() for p in by_part}
    if len(counts) < len(matched_parts):
        return {}
    out: dict[str, str] = {}
    for sec_idx, by_part in counts.items():
        best_part = max(by_part, key=lambda p: (by_part[p], -p))
        total = totals.get(sec_idx, 0)
        if total and by_part[best_part] / total < 0.75:
            continue
        if part_totals.get(best_part, 0) and by_part[best_part] / part_totals[best_part] <= 0.5:
            continue
        label = _lyric_section_label(lyric_secs[best_part].get("name") or "")
        if label:
            out[str(sec_idx)] = label
    if abc_names and unsung:
        unsung_set = set(unsung)
        non_sung_tags = {"intro", "outro", "interlude", "instrumental", "solo", "break"}
        for pos, (sec_idx, _, _) in enumerate(windows):
            if (sec_idx in unsung_set and 0 < pos < len(windows) - 1 and str(sec_idx) not in out
                    and any(w_idx not in unsung_set for w_idx, _, _ in windows[pos + 1:])):
                abc_tag = (abc_names[pos] if pos < len(abc_names) else "").strip().lower()
                prev_idx = windows[pos - 1][0]
                prev_new = (out.get(str(prev_idx)) or "").strip().lower()
                prev_abc = (abc_names[pos - 1] if pos - 1 < len(abc_names) else "").strip().lower()
                if abc_tag and abc_tag not in non_sung_tags and prev_new == abc_tag and prev_abc != prev_new:
                    out[str(sec_idx)] = "Interlude"
    return out

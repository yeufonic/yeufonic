"""CTC forced alignment of known lyrics directly against a vocal audio stem.

Uses torchaudio's MMS_FA (Meta's 1,130-language forced-alignment backbone, already
bundled in torchaudio with zero extra pip dependencies) together with a phased-blank
NumPy Viterbi pass that keeps words and lyric lines tight while letting silence
between lines span arbitrary instrumental breaks.

Romanizes Latin/European accents, Russian Cyrillic, Korean Hangul, Japanese Kana,
and Arabic directly in pure Python, and automatically delegates Han/Kanji and any
other scripts to `uroman` when installed.
"""
from __future__ import annotations

import hashlib
import json
import logging
import os
import re
import subprocess
import threading
import unicodedata
import urllib.request
from pathlib import Path
from typing import Any, Callable

import numpy as np

from . import config

log = logging.getLogger("yeufonic.forced_align")

SYNC_VERSION = 4
COVER_SYNC_VERSION = 2
MODEL_URL = "https://dl.fbaipublicfiles.com/mms/torchaudio/ctc_alignment_mling_uroman/model.pt"
MODEL_SHA256 = "20ef12963ab4924bef49ac4fc7f58ad5da2ee43b2c11bc8c853c9b90ecdbc680"
MODEL_SIZE_BYTES = 1262047414
MODEL_SIZE_LABEL = "1.2 GB"
_MODEL_REL = Path("align") / "hub" / "checkpoints" / "model.pt"
_SAMPLE_RATE = 16000
_WINDOW_SECONDS = 30
_STRIDE_SECONDS = 20
_BLEND_SECONDS = 5.0
_HOP_SAMPLES = 320
# Phased blank-stay penalties (log-prob subtracted per 20 ms frame):
# - inside a single word: gently prefer contiguous speech without cramping slow held words
# - between words of one lyric line: very light during active singing so slow lines stay intact
# - on silent frames (vocal RMS < 6% of 95th percentile): extra penalty inside words/lines so a
#   line never stretches across silent bars, while breaks between lines remain free (0.0)
_INTRA_WORD_PEN = 0.04
_INTRA_LINE_PEN = 0.015
_SILENT_EXTRA_PEN = 0.20

_MODEL_LOCK = threading.Lock()
_UROMAN_INST: Any = None
_UROMAN_CHECKED = False

# Extra Latin ligatures / letters that NFKD does not decompose to ASCII.
_LATIN_EXTRA = str.maketrans({
    "ß": "ss", "æ": "ae", "œ": "oe", "ø": "o", "ð": "d", "þ": "th",
    "đ": "d", "ł": "l", "ı": "i", "ł": "l",
})

# Standard Russian / Slavic Cyrillic transliteration to MMS_FA Roman letters.
_CYRILLIC_MAP = {
    "а": "a", "б": "b", "в": "v", "г": "g", "д": "d", "е": "e", "ё": "yo",
    "ж": "zh", "з": "z", "и": "i", "й": "y", "к": "k", "л": "l", "м": "m",
    "н": "n", "о": "o", "п": "p", "р": "r", "с": "s", "т": "t", "у": "u",
    "ф": "f", "х": "kh", "ц": "ts", "ч": "ch", "ш": "sh", "щ": "shch",
    "ъ": "", "ы": "y", "ь": "", "э": "e", "ю": "yu", "я": "ya",
    "і": "i", "ї": "yi", "є": "ye", "ґ": "g",
}

# Standard Arabic consonant/vowel romanization.
_ARABIC_MAP = {
    "ا": "a", "أ": "a", "إ": "i", "آ": "a", "ب": "b", "ت": "t", "ث": "th",
    "ج": "j", "ح": "h", "خ": "kh", "د": "d", "ذ": "dh", "ر": "r", "ز": "z",
    "س": "s", "ش": "sh", "ص": "s", "ض": "d", "ط": "t", "ظ": "z", "ع": "a",
    "غ": "gh", "ف": "f", "ق": "q", "ك": "k", "ل": "l", "م": "m", "ن": "n",
    "ه": "h", "ة": "a", "و": "w", "ي": "y", "ى": "a", "ء": "", "ئ": "y", "ؤ": "w",
    "\u064e": "a", "\u064f": "u", "\u0650": "i",
}

# Korean Hangul Revised Romanization Jamo tables (U+AC00..U+D7A3).
_HANGUL_L = (
    "g", "kk", "n", "d", "tt", "r", "m", "b", "pp", "s", "ss", "",
    "j", "jj", "ch", "k", "t", "p", "h",
)
_HANGUL_V = (
    "a", "ae", "ya", "yae", "eo", "e", "yeo", "ye", "o", "wa", "wae",
    "oe", "yo", "u", "wo", "we", "wi", "yu", "eu", "ui", "i",
)
_HANGUL_T = (
    "", "k", "k", "k", "n", "n", "n", "t", "l", "l", "l", "l", "l", "l", "l", "l",
    "m", "p", "p", "t", "t", "ng", "t", "t", "k", "t", "p", "t",
)

# Japanese Hiragana (+ Katakana offset -0x60) Hepburn romanization.
_KANA_DIGRAPHS = {
    "きゃ": "kya", "きゅ": "kyu", "きょ": "kyo",
    "しゃ": "sha", "しゅ": "shu", "しょ": "sho",
    "ちゃ": "cha", "ちゅ": "chu", "ちょ": "cho",
    "にゃ": "nya", "にゅ": "nyu", "にょ": "nyo",
    "ひゃ": "hya", "ひゅ": "hyu", "ひょ": "hyo",
    "みゃ": "mya", "みゅ": "myu", "みょ": "myo",
    "りゃ": "rya", "りゅ": "ryu", "りょ": "ryo",
    "ぎゃ": "gya", "ぎゅ": "gyu", "ぎょ": "gyo",
    "じゃ": "ja", "じゅ": "ju", "じょ": "jo",
    "びゃ": "bya", "びゅ": "byu", "びょ": "byo",
    "ぴゃ": "pya", "ぴゅ": "pyu", "ぴょ": "pyo",
}
_KANA_SINGLE = {
    "あ": "a", "い": "i", "う": "u", "え": "e", "お": "o",
    "か": "ka", "き": "ki", "く": "ku", "け": "ke", "こ": "ko",
    "さ": "sa", "し": "shi", "す": "su", "せ": "se", "そ": "so",
    "た": "ta", "ち": "chi", "つ": "tsu", "て": "te", "と": "to",
    "な": "na", "に": "ni", "ぬ": "nu", "ね": "ne", "の": "no",
    "は": "ha", "ひ": "hi", "ふ": "fu", "へ": "he", "ほ": "ho",
    "ま": "ma", "み": "mi", "む": "mu", "め": "me", "も": "mo",
    "や": "ya", "ゆ": "yu", "よ": "yo",
    "ら": "ra", "り": "ri", "る": "ru", "れ": "re", "ろ": "ro",
    "わ": "wa", "を": "o", "ん": "n",
    "が": "ga", "ぎ": "gi", "ぐ": "gu", "げ": "ge", "ご": "go",
    "ざ": "za", "じ": "ji", "ず": "zu", "ぜ": "ze", "ぞ": "zo",
    "だ": "da", "ぢ": "ji", "づ": "zu", "de": "de", "で": "de", "ど": "do",
    "ば": "ba", "び": "bi", "ぶ": "bu", "べ": "be", "ぼ": "bo",
    "ぱ": "pa", "ぴ": "pi", "ぷ": "pu", "ぺ": "pe", "ぽ": "po",
    "ぁ": "a", "ぃ": "i", "ぅ": "u", "ぇ": "e", "ぉ": "o",
    "ゃ": "ya", "ゅ": "yu", "ょ": "yo", "っ": "", "ー": "",
}


class ForcedAlignError(RuntimeError):
    """Raised when forced alignment cannot run or is cancelled."""


def _get_uroman():
    global _UROMAN_INST, _UROMAN_CHECKED
    if not _UROMAN_CHECKED:
        _UROMAN_CHECKED = True
        try:
            import uroman  # type: ignore[import-not-found]
            _UROMAN_INST = uroman.Uroman()
        except Exception:  # noqa: BLE001
            _UROMAN_INST = None
    return _UROMAN_INST


def _kata_to_hira(ch: str) -> str:
    code = ord(ch)
    if 0x30A1 <= code <= 0x30F6:
        return chr(code - 0x60)
    return ch


def romanize_word(word: str) -> str:
    """Convert a lyric word from Latin, Cyrillic, Hangul, Kana, Arabic (or any script via uroman)
    into lowercase MMS_FA tokens (`a-z` and `'`)."""
    s = (word or "").strip()
    if not s:
        return ""
    # Replace curly apostrophes before normalization.
    s = s.replace("\u2019", "'").replace("\u2018", "'")

    # If the word contains non-ASCII CJK/other ideographs and uroman is installed, delegate to uroman.
    has_ideograph = any(0x4E00 <= ord(ch) <= 0x9FFF or 0x3400 <= ord(ch) <= 0x4DBF for ch in s)
    if has_ideograph:
        ur = _get_uroman()
        if ur is not None:
            try:
                rom = ur.romanize_string(s)
                cleaned = re.sub(r"[^a-z']", "", rom.lower()).strip("'")
                if cleaned:
                    return cleaned
            except Exception:  # noqa: BLE001
                pass

    # Built-in pure-Python romanization across Latin accents, Cyrillic, Hangul, Kana, and Arabic.
    norm_s = "".join(_kata_to_hira(ch) for ch in s.lower().translate(_LATIN_EXTRA))
    out: list[str] = []
    i = 0
    n = len(norm_s)
    while i < n:
        ch = norm_s[i]
        code = ord(ch)
        if "a" <= ch <= "z" or ch == "'":
            out.append(ch)
            i += 1
        elif 0xAC00 <= code <= 0xD7A3:
            idx = code - 0xAC00
            l_idx = idx // 588
            v_idx = (idx % 588) // 28
            t_idx = idx % 28
            out.append(_HANGUL_L[l_idx] + _HANGUL_V[v_idx] + _HANGUL_T[t_idx])
            i += 1
        elif i + 1 < n and norm_s[i : i + 2] in _KANA_DIGRAPHS:
            out.append(_KANA_DIGRAPHS[norm_s[i : i + 2]])
            i += 2
        elif ch in _KANA_SINGLE:
            out.append(_KANA_SINGLE[ch])
            i += 1
        elif ch in _CYRILLIC_MAP:
            out.append(_CYRILLIC_MAP[ch])
            i += 1
        elif ch in _ARABIC_MAP:
            out.append(_ARABIC_MAP[ch])
            i += 1
        else:
            # Decompose accented Latin letters (é -> e, ü -> u, ñ -> n).
            decomp = unicodedata.normalize("NFKD", ch)
            for dc in decomp:
                if "a" <= dc <= "z":
                    out.append(dc)
            i += 1
    cleaned = re.sub(r"[^a-z']", "", "".join(out)).strip("'")
    if not cleaned and any(ord(ch) > 127 for ch in s):
        ur = _get_uroman()
        if ur is not None:
            try:
                rom = ur.romanize_string(s)
                cleaned = re.sub(r"[^a-z']", "", rom.lower()).strip("'")
            except Exception:  # noqa: BLE001
                pass
    return cleaned


def parse_lyric_lines(lyrics_text: str) -> list[dict[str, str]]:
    """Parse plain or LRC-prefixed lyrics into ordered display lines with section tags."""
    out: list[dict[str, str]] = []
    section = ""
    for raw in (lyrics_text or "").splitlines():
        s = raw.strip()
        if not s:
            continue
        # Strip optional LRC timestamps like [01:23.45].
        s = re.sub(r"^(?:\[\d{1,2}:\d{2}(?:\.\d{1,3})?\]\s*)+", "", s).strip()
        if not s:
            continue
        m = re.match(r"^\[([^\]]+)\]$", s)
        if m:
            section = m.group(1).strip()
            continue
        clean = re.sub(r"\[[^\]]*\]", "", s).strip()
        if not clean:
            continue
        out.append({"section": section, "text": clean})
    return out


def _split_line_words(text: str) -> list[tuple[str, str]]:
    """Split a display line into (display_word, romanized_token) pairs.
    Handles both whitespace-delimited languages and unspaced CJK/Kana lines."""
    raw_tokens = re.findall(r"[^\s]+", text)
    pairs: list[tuple[str, str]] = []
    for tok in raw_tokens:
        # If a token contains CJK/Kana characters without spaces, split per character/digraph
        # so timestamps stay granular across the line.
        if any(0x3040 <= ord(c) <= 0x30FF or 0x4E00 <= ord(c) <= 0x9FFF for c in tok):
            for ch in tok:
                rom = romanize_word(ch)
                if rom:
                    pairs.append((ch, rom))
        else:
            rom = romanize_word(tok)
            if rom:
                pairs.append((tok, rom))
    return pairs


def ctc_viterbi_phased(
    log_probs: np.ndarray,
    tokens: list[int],
    blank_penalties: np.ndarray,
    blank: int = 0,
    silent_mask: np.ndarray | None = None,
    silent_extra_pen: float = _SILENT_EXTRA_PEN,
) -> tuple[list[tuple[int, int, float]], float]:
    """Viterbi CTC forced alignment with per-position, voice-activity-aware blank penalties.

    Expanded states: 2*L + 1
      - even state 2*i: blank before token i (2*L is trailing blank)
      - odd state 2*i + 1: token tokens[i]
    `blank_penalties[i]` (length L + 1) is subtracted from log_probs[t, blank] when staying
    in blank state 2*i: 0.0 between lyric lines (free across instrumental breaks), light
    during active singing, and strengthened by `silent_extra_pen` on silent frames so a
    line cannot stretch across silent bars.
    """
    T, _C = log_probs.shape
    L = len(tokens)
    if T == 0 or L == 0:
        return [], 0.0
    S = 2 * L + 1
    tok_arr = np.asarray(tokens, dtype=np.int32)

    E = np.empty((T, S), dtype=np.float32)
    E[:, 0::2] = log_probs[:, blank : blank + 1] - blank_penalties[None, :]
    if silent_mask is not None and len(silent_mask) == T and silent_extra_pen > 0.0:
        intra_mask = (blank_penalties > 0.0).astype(np.float32)
        E[:, 0::2] -= (silent_mask.astype(np.float32)[:, None] * intra_mask[None, :]) * np.float32(silent_extra_pen)
    E[:, 1::2] = log_probs[:, tok_arr]

    can_skip = np.zeros(S, dtype=np.bool_)
    for i in range(1, L):
        if tokens[i] != tokens[i - 1]:
            can_skip[2 * i + 1] = True
    idx_skip = np.where(can_skip)[0]

    neg = np.float32(-1e30)
    dp = np.full(S, neg, dtype=np.float32)
    dp[0] = E[0, 0]
    dp[1] = E[0, 1]
    bp = np.zeros((T, S), dtype=np.uint8)

    for t in range(1, T):
        prev = dp
        best = prev.copy()
        choice = np.zeros(S, dtype=np.uint8)

        cand1 = np.empty(S, dtype=np.float32)
        cand1[0] = neg
        cand1[1:] = prev[:-1]
        m1 = cand1 > best
        best[m1] = cand1[m1]
        choice[m1] = 1

        if len(idx_skip):
            c2 = prev[idx_skip - 2]
            m2 = c2 > best[idx_skip]
            win = idx_skip[m2]
            best[win] = c2[m2]
            choice[win] = 2

        dp = best + E[t]
        bp[t] = choice

    s = S - 1 if dp[S - 1] >= dp[S - 2] else S - 2
    total_score = float(dp[s])
    path = np.empty(T, dtype=np.int32)
    for t in range(T - 1, -1, -1):
        path[t] = s
        c = bp[t, s]
        if c == 1:
            s -= 1
        elif c == 2:
            s -= 2

    spans: list[tuple[int, int, float]] = []
    for i in range(L):
        st_state = 2 * i + 1
        frames = np.where(path == st_state)[0]
        if len(frames):
            f0, f1 = int(frames[0]), int(frames[-1]) + 1
            sc = float(np.mean(log_probs[frames, tokens[i]]))
            spans.append((f0, f1, sc))
        else:
            spans.append((0, 0, -10.0))
    return spans, total_score


# ------------------------------------------------------------------ lines that were never sung
# The Viterbi pass has to place every lyric line somewhere.  When the singer runs out of tune before the words do,
# the lines left over are crammed into whatever is there, far faster than anything around them and matching none of
# it, and they push the lines beside them out of place.  Those are found and left out, and only that stretch is
# timed again.  A line that is merely hard to make out is kept: it takes both signs, against the song's own medians.
# engine/custom_nodes/yue2_harmony/align.py has the same functions; tests/test_forced_align.py holds them together.
_UNSUNG_MIN_LETTERS = 10      # a word or two says nothing about speed
_UNSUNG_TRIES = 4             # lines tried at each step, the fastest first


def _line_facts(log_probs: np.ndarray, tokens: list[int], spans: list, a: int, b: int, fps: float) -> dict[str, float]:
    """One line's letters: first and last frame, how well they match the sound, and how many go by a second."""
    start, end = spans[a][0], spans[b - 1][1]
    total = frames = 0.0
    for k in range(a, b):
        f0, f1 = spans[k][0], spans[k][1]
        if f1 > f0:
            total += float(log_probs[f0:f1, tokens[k]].sum())
            frames += f1 - f0
    return {"start": start, "end": end, "letters": b - a, "match": total / frames if frames else -10.0,
            "speed": (b - a) / max(0.1, (end - start) / fps)}


def _looks_unsung(x: dict[str, float], match: float, speed: float, crammed: bool) -> bool:
    """Whether a line is too fast and too poor a match to have been sung, beside the song's median `match` and
    `speed`.  `crammed`: a line beside it was already left out, so less is asked."""
    if (x["letters"] >= _UNSUNG_MIN_LETTERS and x["speed"] >= max(18.0, 2.0 * speed)
            and x["match"] <= min(-5.5, match - 1.0)):
        return True
    return (crammed and x["letters"] >= 8 and x["speed"] >= max(11.0, 1.4 * speed) and x["match"] <= match - 1.5)


def leave_out_unsung(log_probs: np.ndarray, tokens: list[int], blank_pens: np.ndarray, lines: list[tuple[int, int]],
                     spans: list, fps: float, viterbi: Callable[..., list], silent_mask: np.ndarray | None = None,
                     ) -> tuple[list, set[int]]:
    """`spans` with the crammed stretches timed again, and which of `lines` (token ranges, in order) were not sung.
    `viterbi(log_probs, tokens, blank_pens, silent_mask)` gives the spans of a stretch and its total score."""
    n = len(lines)
    if n < 4:
        return spans, set()
    facts = [_line_facts(log_probs, tokens, spans, a, b, fps) for a, b in lines]
    match = float(np.median([x["match"] for x in facts]))
    speed = float(np.median([x["speed"] for x in facts]))
    seeds = [_looks_unsung(x, match, speed, False) for x in facts]
    spans, gone = list(spans), set()

    def timed(keep: list[int], t0: int, t1: int) -> tuple[list, list[dict[str, float]], float] | None:
        toks: list[int] = []
        pens = [0.0]
        ranges = []
        for k in keep:
            a, b = lines[k]
            ranges.append((len(toks), len(toks) + b - a))
            toks += tokens[a:b]
            pens += [float(p) for p in blank_pens[a + 1:b + 1]]
        if 2 * len(toks) >= t1 - t0:
            return None
        part = log_probs[t0:t1]
        got, score = viterbi(part, toks, np.asarray(pens, dtype=np.float32),
                             None if silent_mask is None else silent_mask[t0:t1])
        return got, [_line_facts(part, toks, got, a, b, fps) for a, b in ranges], score

    i = 0
    while i < n:
        if not seeds[i]:
            i += 1
            continue
        j = i
        while any(seeds[j + 1:j + 3]):
            j += 1
        lo, hi = max(0, i - 1), min(n - 1, j + 1)
        t0 = 0 if lo == 0 else int(spans[lines[lo - 1][1] - 1][1])
        t1 = len(log_probs) if hi == n - 1 else int(facts[hi + 1]["start"])
        keep, out = list(range(lo, hi + 1)), []
        now = timed(keep, t0, t1)
        while len(keep) > 1:
            if now is None:             # more letters than the stretch can hold
                worst = min(range(len(keep)), key=lambda q: facts[keep[q]]["match"])
                nxt = timed(keep[:worst] + keep[worst + 1:], t0, t1)
            else:
                bad = [q for q, x in enumerate(now[1]) if _looks_unsung(x, match, speed, bool(out))]
                if not bad:
                    break
                bad = sorted(bad, key=lambda q: -now[1][q]["speed"])[:_UNSUNG_TRIES]
                # the one the stretch is best off without, letter for letter
                tried = {q: timed(keep[:q] + keep[q + 1:], t0, t1) for q in bad}
                worst = max(bad, key=lambda q: (tried[q][2] - now[2]) / now[1][q]["letters"])
                nxt = tried[worst]
            out.append(keep.pop(worst))
            now = nxt
        for k in sorted(out):           # a line that fits in without hurrying the ones beside it was sung after all
            again = sorted(keep + [k])
            back = timed(again, t0, t1)
            if back is None or now is None:
                continue
            fresh = back[1][again.index(k)]
            beside = [x for q, x in zip(again, back[1]) if q != k]
            if (fresh["speed"] < max(13.0, 1.6 * speed)
                    and all(x["speed"] <= 1.25 * was["speed"] for x, was in zip(beside, now[1]))):
                keep, now = again, back
                out.remove(k)
        if now is not None:
            at = 0
            for k in keep:
                a, b = lines[k]
                for q in range(a, b):
                    s = now[0][at]
                    spans[q] = (s[0] + t0, s[1] + t0, *s[2:]) if s[1] > s[0] else s
                    at += 1
            gone.update(out)
        i = j + 1
    return spans, gone


def align_emissions_to_lyrics(
    log_probs: np.ndarray,
    frame_duration: float,
    lyrics_text: str,
    dictionary: dict[str, int],
    intra_word_pen: float = _INTRA_WORD_PEN,
    intra_line_pen: float = _INTRA_LINE_PEN,
    silent_mask: np.ndarray | None = None,
) -> dict[str, Any]:
    """Align CTC frame log-probabilities to lyric lines and words."""
    lines = parse_lyric_lines(lyrics_text)
    if not lines:
        raise ForcedAlignError("No lyric lines to align")

    flat_tokens: list[int] = []
    blank_pens: list[float] = [0.0]
    word_slices: list[dict[str, Any]] = []

    for li, ln in enumerate(lines):
        word_pairs = _split_line_words(ln["text"])
        if not word_pairs:
            continue
        for wi, (disp, rom) in enumerate(word_pairs):
            toks = [dictionary[ch] for ch in rom if ch in dictionary]
            if not toks:
                continue
            start_idx = len(flat_tokens)
            for ci, tok in enumerate(toks):
                flat_tokens.append(tok)
                if ci < len(toks) - 1:
                    blank_pens.append(intra_word_pen)
                elif wi < len(word_pairs) - 1:
                    blank_pens.append(intra_line_pen)
                else:
                    blank_pens.append(0.0)
            word_slices.append({"line": li, "raw": disp, "a": start_idx, "b": len(flat_tokens)})

    if not flat_tokens:
        raise ForcedAlignError("Lyrics could not be romanized for forced alignment")

    spans, _score = ctc_viterbi_phased(
        log_probs,
        flat_tokens,
        np.asarray(blank_pens, dtype=np.float32),
        blank=dictionary.get("-", 0),
        silent_mask=silent_mask,
    )

    ranges: dict[int, list[int]] = {}
    for ws in word_slices:
        ranges.setdefault(ws["line"], [ws["a"], ws["b"]])[1] = ws["b"]
    order = list(ranges)
    spans, unsung = leave_out_unsung(
        log_probs, flat_tokens, np.asarray(blank_pens, dtype=np.float32), [tuple(ranges[li]) for li in order], spans,
        1.0 / frame_duration,
        lambda lp, toks, pens, quiet: ctc_viterbi_phased(lp, toks, pens, blank=dictionary.get("-", 0), silent_mask=quiet),
        silent_mask=silent_mask,
    )
    left_out = {order[k] for k in unsung}
    for li in sorted(left_out):
        log.warning("Lyric sync: '%s' was not heard in the vocal, so it is left out", lines[li]["text"])

    by_line: dict[int, list[list[Any]]] = {}
    all_words: list[list[Any]] = []
    for ws in word_slices:
        if ws["line"] in left_out:
            continue
        sp = spans[ws["a"] : ws["b"]]
        if not sp:
            continue
        st = round(sp[0][0] * frame_duration, 3)
        en = round(max(st + 0.04, sp[-1][1] * frame_duration), 3)
        by_line.setdefault(ws["line"], []).append([ws["raw"], st, en])
        all_words.append([st, en, ws["raw"]])

    synced_lines: list[dict[str, Any]] = []
    for li, ln in enumerate(lines):
        wlist = by_line.get(li)
        if not wlist:
            continue
        synced_lines.append({
            "section": ln["section"],
            "text": ln["text"],
            "start": wlist[0][1],
            "end": wlist[-1][2],
            "words": wlist,
        })

    if not synced_lines:
        raise ForcedAlignError("Forced alignment produced no timed lines")

    return {
        "version": SYNC_VERSION,
        "engine": "mms_fa",
        "lines": synced_lines,
        "words": all_words,
    }


def find_model_file() -> Path | None:
    """Return the cached MMS_FA model.pt path if installed in MODELS_DIR or DATA_DIR, else None."""
    candidates = (
        Path(config.MODELS_DIR) / _MODEL_REL,
        Path(config.DATA_DIR) / "models" / _MODEL_REL,
    )
    for cand in candidates:
        try:
            if cand.is_file() and cand.stat().st_size > 1_000_000:
                return cand
        except OSError:
            continue
    return None


def model_downloaded() -> bool:
    """True when the 1.2 GB MMS_FA checkpoint is already present on disk."""
    return find_model_file() is not None


def _dir_writable(path: Path) -> bool:
    try:
        path.mkdir(parents=True, exist_ok=True)
        probe = path / ".write_probe"
        probe.write_bytes(b"")
        probe.unlink(missing_ok=True)
        return True
    except OSError:
        return False


def _writable_model_root() -> Path:
    """Prefer MODELS_DIR/align when writable (native installs share one copy with ComfyUI),
    otherwise fall back to DATA_DIR/models/align (Docker where MODELS_DIR is mounted read-only)."""
    models_root = Path(config.MODELS_DIR) / "align"
    if _dir_writable(models_root / "hub" / "checkpoints"):
        return models_root
    data_root = Path(config.DATA_DIR) / "models" / "align"
    (data_root / "hub" / "checkpoints").mkdir(parents=True, exist_ok=True)
    return data_root


def _align_model_dir() -> Path:
    """Directory holding (or ready to receive) MMS_FA's hub/checkpoints/model.pt."""
    found = find_model_file()
    if found is not None:
        return found.parents[2]
    return _writable_model_root()


def ensure_model_downloaded(
    progress: Callable[[float, str], None] | None = None,
    stop_event: threading.Event | None = None,
) -> Path:
    """Ensure MMS_FA model.pt is on disk, streaming with byte progress and SHA256 verification."""
    existing = find_model_file()
    if existing is not None:
        return existing

    root = _writable_model_root()
    dest = root / "hub" / "checkpoints" / "model.pt"
    part = dest.with_suffix(".pt.part")
    stage = f"Downloading lyric sync model ({MODEL_SIZE_LABEL})"
    if progress:
        progress(0.01, stage)

    req = urllib.request.Request(MODEL_URL, headers={"User-Agent": "Yeufonic"})
    sha = hashlib.sha256()
    got = 0
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            total = int(resp.headers.get("Content-Length") or MODEL_SIZE_BYTES)
            with part.open("wb") as fh:
                while True:
                    if stop_event and stop_event.is_set():
                        raise ForcedAlignError("Cancelled")
                    chunk = resp.read(1024 * 1024)
                    if not chunk:
                        break
                    fh.write(chunk)
                    sha.update(chunk)
                    got += len(chunk)
                    if progress and total > 0:
                        progress(min(0.99, got / float(total)), stage)
        if sha.hexdigest() != MODEL_SHA256:
            raise ForcedAlignError("Downloaded lyric sync model failed checksum verification")
        os.replace(part, dest)
    except Exception:
        part.unlink(missing_ok=True)
        raise
    return dest


def _decode_mono_16k(audio_path: Path) -> np.ndarray:
    try:
        raw = subprocess.check_output(
            ["ffmpeg", "-v", "error", "-i", str(audio_path), "-ac", "1", "-ar", str(_SAMPLE_RATE), "-f", "f32le", "-"],
            stderr=subprocess.PIPE,
            timeout=120,
        )
    except (subprocess.CalledProcessError, subprocess.TimeoutExpired, OSError) as exc:
        raise ForcedAlignError(f"Could not decode vocal audio: {exc}") from exc
    if not raw:
        raise ForcedAlignError("Vocal audio decoded empty")
    return np.frombuffer(raw, dtype=np.float32).copy()


def compute_silent_mask(
    wav_np: np.ndarray,
    n_frames: int,
    sample_rate: int = _SAMPLE_RATE,
    rel_threshold: float = 0.06,
) -> np.ndarray:
    """Boolean mask of frames whose short-time vocal RMS falls below `rel_threshold` of the 95th percentile."""
    if n_frames <= 0 or len(wav_np) == 0:
        return np.zeros(max(0, n_frames), dtype=bool)
    total_samples = len(wav_np)
    sq = wav_np.astype(np.float32) ** 2
    cs = np.concatenate(([0.0], np.cumsum(sq, dtype=np.float64)))
    hop = total_samples / float(n_frames)
    centers = np.clip((np.arange(n_frames, dtype=np.float64) + 0.5) * hop, 0, total_samples).astype(np.int64)
    half = max(1, int(0.05 * sample_rate))
    a = np.clip(centers - half, 0, total_samples)
    b = np.clip(centers + half, 0, total_samples)
    frm_rms = np.sqrt(np.maximum(0.0, (cs[b] - cs[a]) / np.maximum(1, b - a)))
    ref_rms = float(np.percentile(frm_rms, 95))
    if ref_rms <= 1e-4:
        return np.zeros(n_frames, dtype=bool)
    return frm_rms < (rel_threshold * ref_rms)


def condition_emissions(
    log_probs: np.ndarray,
    wav_np: np.ndarray,
    sample_rate: int = _SAMPLE_RATE,
    blank: int = 0,
) -> np.ndarray:
    """Neutralize flat-entropy non-speech frames and gently gate true vocal silence.

    On uncertain non-speech frames (reverb tails, hums, bleed), CTC models lift all
    letter log-probabilities together, giving non-speech tails an artificial bonus over
    soft sung phrases. Subtracting excess mean non-blank log-probability above the
    song's median removes that bias, and a gentle silence gate (-28 dB below the 95th
    percentile vocal RMS) stops lyric lines from bridging silent bars.
    """
    out = np.array(log_probs, dtype=np.float32, copy=True)
    n_frames, vocab = out.shape
    if n_frames == 0 or vocab <= 1:
        return out

    non_blank = [i for i in range(vocab) if i != blank]
    mean_letter = out[:, non_blank].mean(axis=1)
    ref_letter = float(np.median(mean_letter))
    excess = np.maximum(0.0, mean_letter - ref_letter)
    out[:, non_blank] -= excess[:, None]

    silent = compute_silent_mask(wav_np, n_frames, sample_rate=sample_rate, rel_threshold=0.04)
    if np.any(silent):
        out[silent[:, None] & np.isin(np.arange(vocab)[None, :], non_blank)] -= 2.5
    return out


# What the model tells apart, in its own order: blank, the letters, and torchaudio's "any sound" after them.
LETTERS = ("-", "a", "i", "e", "n", "o", "u", "t", "s", "r", "m", "k", "l", "d", "g", "h", "y", "b", "p", "w", "c", "v",
           "j", "z", "f", "'", "q", "x")
DICTIONARY = {letter: n for n, letter in enumerate((*LETTERS, "*"))}


def windows_of(total_samples: int) -> list[tuple[int, int]]:
    """The stretches of a recording the model hears one at a time, each overlapping the next."""
    if total_samples < 400:
        raise ForcedAlignError("Vocal audio is too short to align")
    win_len = _WINDOW_SECONDS * _SAMPLE_RATE
    starts = list(range(0, max(1, total_samples - win_len + 1), _STRIDE_SECONDS * _SAMPLE_RATE))
    if not starts or starts[-1] + win_len < total_samples:
        starts.append(max(0, total_samples - win_len))
    return [(start, min(total_samples, start + win_len)) for start in sorted(set(starts))]


def frames_of(samples: int) -> int:
    """How many frames the model hears in this many samples: one every 320, less what its first layers need to start."""
    for kernel, stride in ((10, 5), (3, 2), (3, 2), (3, 2), (3, 2), (2, 2), (2, 2)):
        samples = (samples - kernel) // stride + 1
    return samples


def split_windows(heard: np.ndarray, windows: list[tuple[int, int]]) -> list[np.ndarray]:
    """What the engine heard, one window after the other, as a table for each window."""
    frames = [frames_of(stop - start) for start, stop in windows]
    if heard.size != sum(frames) * len(LETTERS):
        raise ForcedAlignError("The engine's answer does not fit the recording")
    return np.split(heard.reshape(-1, len(LETTERS)), np.cumsum(frames)[:-1])


def blend_windows(total_samples: int, windows: list[tuple[int, int]], heard: list[np.ndarray]) -> np.ndarray:
    """What was heard in each window as one run of frames, each window fading into the next where they overlap."""
    total_frames = max(1, int(round(total_samples / float(_HOP_SAMPLES))))
    ramp = int(round(_BLEND_SECONDS * _SAMPLE_RATE / float(_HOP_SAMPLES)))
    acc = np.zeros((total_frames, heard[0].shape[1]), dtype=np.float64)
    wgt = np.zeros((total_frames, 1), dtype=np.float64)
    for (w_start, w_end), em in zip(windows, heard):
        g0 = int(round(w_start / float(_HOP_SAMPLES)))
        g1 = min(total_frames, g0 + em.shape[0])
        use_n = g1 - g0
        if use_n <= 0:
            continue
        wt = np.ones(use_n, dtype=np.float64)
        r = min(ramp, use_n)
        if w_start > 0:
            wt[:r] = np.linspace(0.05, 1.0, r)
        if w_end < total_samples:
            wt[-r:] = np.minimum(wt[-r:], np.linspace(1.0, 0.05, r))
        acc[g0:g1] += em[:use_n].astype(np.float64) * wt[:, None]
        wgt[g0:g1] += wt[:, None]
    valid = np.where(wgt[:, 0] > 0)[0]
    last_valid = int(valid[-1]) + 1 if len(valid) else total_frames
    return (acc[:last_valid] / np.maximum(wgt[:last_valid], 1e-6)).astype(np.float32)


def match_lyrics(wav_np: np.ndarray, emission: np.ndarray, lyrics_text: str) -> dict[str, Any]:
    """The words laid over what was heard in the recording (log probabilities, a row a frame)."""
    emission = condition_emissions(emission, wav_np, sample_rate=_SAMPLE_RATE, blank=DICTIONARY["-"])
    silent_mask = compute_silent_mask(wav_np, emission.shape[0], sample_rate=_SAMPLE_RATE, rel_threshold=0.06)
    frame_duration = len(wav_np) / emission.shape[0] / float(_SAMPLE_RATE)
    return align_emissions_to_lyrics(emission, frame_duration, lyrics_text, DICTIONARY, silent_mask=silent_mask)


def align_vocal_audio(
    vocal_path: Path,
    lyrics_text: str,
    progress: Callable[[float, str], None] | None = None,
    stop_event: threading.Event | None = None,
) -> dict[str, Any]:
    """Run MMS_FA acoustic inference (30 s chunks) and phased CTC Viterbi on `vocal_path`."""
    import torch
    import torchaudio

    vocal_path = Path(vocal_path)
    if not vocal_path.is_file():
        raise ForcedAlignError("Vocal audio file is missing")
    if not parse_lyric_lines(lyrics_text):
        raise ForcedAlignError("No lyrics to align")

    if not model_downloaded():
        ensure_model_downloaded(
            progress=(lambda frac, stg: progress(0.02 + 0.43 * frac, stg)) if progress else None,
            stop_event=stop_event,
        )
        base_p, span_p = 0.48, 0.42
    else:
        base_p, span_p = 0.12, 0.76

    if progress:
        progress(max(0.05, base_p - 0.04), "Loading alignment model")
    wav_np = _decode_mono_16k(vocal_path)
    if stop_event and stop_event.is_set():
        raise ForcedAlignError("Cancelled")

    model_dir = _align_model_dir()
    with _MODEL_LOCK:
        prev_home = torch.hub.get_dir()
        try:
            torch.hub.set_dir(str(model_dir / "hub"))
            model = torchaudio.pipelines.MMS_FA.get_model(with_star=False).eval()
        finally:
            torch.hub.set_dir(prev_home)

    windows = windows_of(len(wav_np))
    if progress:
        progress(base_p, "Aligning lyrics to vocal")
    heard = []
    with torch.inference_mode():
        for idx, (w_start, w_end) in enumerate(windows):
            if stop_event and stop_event.is_set():
                raise ForcedAlignError("Cancelled")
            # MMS_FA.get_model() already applies log_softmax internally.
            em, _ = model(torch.from_numpy(wav_np[w_start:w_end]).unsqueeze(0))
            heard.append(em[0].numpy())
            if progress:
                progress(min(0.90, base_p + span_p * ((idx + 1) / len(windows))), "Aligning lyrics to vocal")
    del model

    if progress:
        progress(0.92, "Matching lyric timestamps")
    result = match_lyrics(wav_np, blend_windows(len(wav_np), windows, heard), lyrics_text)
    if progress:
        progress(1.0, "Synced")
    return result


# ------------------------------------------------------------------ sidecar cache
def sync_cache_path(audio_path: Path) -> Path:
    return Path(audio_path).with_suffix(".sync.json")


def _audio_stamp(audio_path: Path) -> list[int]:
    st = Path(audio_path).stat()
    return [int(st.st_size), int(st.st_mtime_ns)]


def lyrics_digest(lyrics_text: str) -> str:
    norm = "\n".join(f"{ln['section']}|{ln['text']}" for ln in parse_lyric_lines(lyrics_text))
    return hashlib.sha1(norm.encode("utf-8")).hexdigest()[:16]


def save_sync(audio_path: Path, lyrics_text: str, result: dict[str, Any]) -> Path:
    audio_path = Path(audio_path)
    payload = {
        "version": SYNC_VERSION,
        "stamp": _audio_stamp(audio_path),
        "lyrics_hash": lyrics_digest(lyrics_text),
        "engine": result.get("engine") or "mms_fa",
        "lines": result.get("lines") or [],
        "words": result.get("words") or [],
    }
    if result.get("cover_aligned"):
        payload["cover_aligned"] = True
    if result.get("cover_sync_version") is not None:
        payload["cover_sync_version"] = int(result["cover_sync_version"])
    dest = sync_cache_path(audio_path)
    tmp = dest.with_suffix(".sync.tmp")
    tmp.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
    tmp.replace(dest)
    return dest


def load_sync(audio_path: Path, lyrics_text: str | None = None) -> dict[str, Any] | None:
    audio_path = Path(audio_path)
    cache = sync_cache_path(audio_path)
    if not audio_path.is_file() or not cache.is_file():
        return None
    try:
        saved = json.loads(cache.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    if saved.get("version") != SYNC_VERSION or not isinstance(saved.get("lines"), list):
        return None
    if str(saved.get("engine") or "").endswith("+beats"):
        if not saved.get("cover_aligned") or saved.get("cover_sync_version") != COVER_SYNC_VERSION:
            return None
    if saved.get("stamp") != _audio_stamp(audio_path):
        return None
    if lyrics_text is not None and saved.get("lyrics_hash") != lyrics_digest(lyrics_text):
        return None
    return saved


def copy_sync_cache(src_audio: Path, dst_audio: Path) -> bool:
    """Copy a cached .sync.json sidecar to a sample-aligned audio file (such as an instruments
    stem promoted to a karaoke take), updating its file stamp so the cache hits immediately."""
    src_cache = sync_cache_path(Path(src_audio))
    dst_audio = Path(dst_audio)
    if not src_cache.is_file() or not dst_audio.is_file():
        return False
    try:
        saved = json.loads(src_cache.read_text(encoding="utf-8"))
        if saved.get("version") != SYNC_VERSION or not isinstance(saved.get("lines"), list):
            return False
        saved["stamp"] = _audio_stamp(dst_audio)
        dst_cache = sync_cache_path(dst_audio)
        tmp = dst_cache.with_suffix(".sync.tmp")
        tmp.write_text(json.dumps(saved, ensure_ascii=False), encoding="utf-8")
        tmp.replace(dst_cache)
        return True
    except (OSError, ValueError):
        return False


def sync_to_heard_words(sync_data: dict[str, Any]) -> list[list[Any]]:
    """Return [[start, end, word], ...] compatible with Piano Roll Match to Take / Recording."""
    raw = sync_data.get("words")
    if isinstance(raw, list) and raw:
        return [w for w in raw if isinstance(w, list) and len(w) >= 3]
    out: list[list[Any]] = []
    for ln in sync_data.get("lines") or []:
        for w in ln.get("words") or []:
            if isinstance(w, list) and len(w) >= 3:
                out.append([w[1], w[2], w[0]])
    return out


def _map_source_time_to_take(src_t: float, pairs: list[list[float]]) -> float:
    """Invert piecewise-linear [take_t, source_t] pairs to map a source timestamp onto take time."""
    if len(pairs) < 2:
        return src_t
    if src_t <= pairs[0][1]:
        return max(0.0, pairs[0][0] + (src_t - pairs[0][1]))
    last = pairs[-1]
    if src_t >= last[1]:
        return max(0.0, last[0] + (src_t - last[1]))
    for i in range(len(pairs) - 1):
        t0, s0 = pairs[i]
        t1, s1 = pairs[i + 1]
        if s0 <= src_t <= s1:
            if s1 <= s0 + 1e-4:
                return t0
            return t0 + (src_t - s0) * (t1 - t0) / (s1 - s0)
    return src_t


def map_sync_with_pairs(sync_data: dict[str, Any], pairs: list[list[float]]) -> dict[str, Any]:
    """Remap a source recording's .sync.json timestamps onto a cover take using [take_t, source_t] beat pairs."""
    if len(pairs) < 2:
        return sync_data
    mapped_lines = []
    mapped_words = []
    for ln in sync_data.get("lines") or []:
        new_words = []
        for w in ln.get("words") or []:
            if len(w) >= 3:
                st = round(_map_source_time_to_take(float(w[1]), pairs), 3)
                en = round(max(st + 0.04, _map_source_time_to_take(float(w[2]), pairs)), 3)
                new_words.append([w[0], st, en])
                mapped_words.append([st, en, w[0]])
        st_l = new_words[0][1] if new_words else round(_map_source_time_to_take(float(ln["start"]), pairs), 3)
        en_l = new_words[-1][2] if new_words else round(max(st_l + 0.05, _map_source_time_to_take(float(ln["end"]), pairs)), 3)
        mapped_lines.append({
            "section": ln.get("section") or "",
            "text": ln.get("text") or "",
            "start": st_l,
            "end": en_l,
            "words": new_words,
        })
    return {
        "version": SYNC_VERSION,
        "engine": f"{sync_data.get('engine') or 'mms_fa'}+beats",
        "cover_aligned": True,
        "cover_sync_version": COVER_SYNC_VERSION,
        "lines": mapped_lines,
        "words": mapped_words,
    }

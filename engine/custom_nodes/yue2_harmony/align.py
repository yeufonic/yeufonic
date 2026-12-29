"""CTC forced alignment (MMS_FA) on the GPU, as a ComfyUI node.

Aligns known lyrics directly against a vocal audio stem using torchaudio's MMS_FA
backbone and a phased-blank NumPy CTC Viterbi pass. Releases GPU memory cleanly
when finished so renders keep full VRAM.
"""
from __future__ import annotations

import gc
import json
import logging
import os
import re
import unicodedata
from pathlib import Path
from typing import Callable

import numpy as np
import torch

_RATE = 16000
_WINDOW_SECONDS = 30
_STRIDE_SECONDS = 20
_BLEND_SECONDS = 5.0
_HOP_SAMPLES = 320
_INTRA_WORD_PEN = 0.04
_INTRA_LINE_PEN = 0.015
_SILENT_EXTRA_PEN = 0.20

_UROMAN_INST = None
_UROMAN_CHECKED = False

_LATIN_EXTRA = str.maketrans({
    "ß": "ss", "æ": "ae", "œ": "oe", "ø": "o", "ð": "d", "þ": "th",
    "đ": "d", "ł": "l", "ı": "i",
})

_CYRILLIC_MAP = {
    "а": "a", "б": "b", "в": "v", "г": "g", "д": "d", "е": "e", "ё": "yo",
    "ж": "zh", "з": "z", "и": "i", "й": "y", "к": "k", "л": "l", "м": "m",
    "н": "n", "о": "o", "п": "p", "р": "r", "с": "s", "т": "t", "у": "u",
    "ф": "f", "х": "kh", "ц": "ts", "ч": "ch", "ш": "sh", "щ": "shch",
    "ъ": "", "ы": "y", "ь": "", "э": "e", "ю": "yu", "я": "ya",
    "і": "i", "ї": "yi", "є": "ye", "ґ": "g",
}

_ARABIC_MAP = {
    "ا": "a", "أ": "a", "إ": "i", "آ": "a", "ب": "b", "ت": "t", "ث": "th",
    "ج": "j", "ح": "h", "خ": "kh", "د": "d", "ذ": "dh", "ر": "r", "ز": "z",
    "س": "s", "ش": "sh", "ص": "s", "ض": "d", "ط": "t", "ظ": "z", "ع": "a",
    "غ": "gh", "ف": "f", "ق": "q", "ك": "k", "ل": "l", "م": "m", "ن": "n",
    "ه": "h", "ة": "a", "و": "w", "ي": "y", "ى": "a", "ء": "", "ئ": "y", "ؤ": "w",
    "\u064e": "a", "\u064f": "u", "\u0650": "i",
}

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
    "だ": "da", "ぢ": "ji", "づ": "zu", "で": "de", "ど": "do",
    "ば": "ba", "び": "bi", "ぶ": "bu", "べ": "be", "ぼ": "bo",
    "ぱ": "pa", "ぴ": "pi", "ぷ": "pu", "ぺ": "pe", "ぽ": "po",
    "ぁ": "a", "ぃ": "i", "ぅ": "u", "ぇ": "e", "ぉ": "o",
    "ゃ": "ya", "ゅ": "yu", "ょ": "yo", "っ": "", "ー": "",
}


def usable() -> bool:
    try:
        import torchaudio
        return hasattr(torchaudio.pipelines, "MMS_FA")
    except Exception:  # noqa: BLE001
        return False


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
    return chr(code - 0x60) if 0x30A1 <= code <= 0x30F6 else ch


def _romanize_word(word: str) -> str:
    s = (word or "").strip().replace("\u2019", "'").replace("\u2018", "'")
    if not s:
        return ""
    if any(0x4E00 <= ord(ch) <= 0x9FFF or 0x3400 <= ord(ch) <= 0x4DBF for ch in s):
        ur = _get_uroman()
        if ur is not None:
            try:
                rom = ur.romanize_string(s)
                cleaned = re.sub(r"[^a-z']", "", rom.lower()).strip("'")
                if cleaned:
                    return cleaned
            except Exception:  # noqa: BLE001
                pass
    norm_s = "".join(_kata_to_hira(ch) for ch in s.lower().translate(_LATIN_EXTRA))
    out = []
    i, n = 0, len(norm_s)
    while i < n:
        ch = norm_s[i]
        code = ord(ch)
        if "a" <= ch <= "z" or ch == "'":
            out.append(ch)
            i += 1
        elif 0xAC00 <= code <= 0xD7A3:
            idx = code - 0xAC00
            out.append(_HANGUL_L[idx // 588] + _HANGUL_V[(idx % 588) // 28] + _HANGUL_T[idx % 28])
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
            for dc in unicodedata.normalize("NFKD", ch):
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


def _parse_lines(lyrics_text: str) -> list[dict[str, str]]:
    out = []
    sec = ""
    for raw in (lyrics_text or "").splitlines():
        s = re.sub(r"^(?:\[\d{1,2}:\d{2}(?:\.\d{1,3})?\]\s*)+", "", raw.strip()).strip()
        if not s:
            continue
        m = re.match(r"^\[([^\]]+)\]$", s)
        if m:
            sec = m.group(1).strip()
            continue
        clean = re.sub(r"\[[^\]]*\]", "", s).strip()
        if clean:
            out.append({"section": sec, "text": clean})
    return out


def _split_words(text: str) -> list[tuple[str, str]]:
    pairs = []
    for tok in re.findall(r"[^\s]+", text):
        if any(0x3040 <= ord(c) <= 0x30FF or 0x4E00 <= ord(c) <= 0x9FFF for c in tok):
            for ch in tok:
                rom = _romanize_word(ch)
                if rom:
                    pairs.append((ch, rom))
        else:
            rom = _romanize_word(tok)
            if rom:
                pairs.append((tok, rom))
    return pairs


def _ctc_viterbi_phased(
    log_probs: np.ndarray,
    tokens: list[int],
    blank_pens: np.ndarray,
    blank: int = 0,
    silent_mask: np.ndarray | None = None,
    silent_extra_pen: float = _SILENT_EXTRA_PEN,
):
    T = log_probs.shape[0]
    L = len(tokens)
    if T == 0 or L == 0:
        return [], 0.0
    S = 2 * L + 1
    tok_arr = np.asarray(tokens, dtype=np.int32)
    E = np.empty((T, S), dtype=np.float32)
    E[:, 0::2] = log_probs[:, blank : blank + 1] - blank_pens[None, :]
    if silent_mask is not None and len(silent_mask) == T and silent_extra_pen > 0.0:
        intra_mask = (blank_pens > 0.0).astype(np.float32)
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

    spans = []
    for i in range(L):
        frames = np.where(path == (2 * i + 1))[0]
        if len(frames):
            spans.append((int(frames[0]), int(frames[-1]) + 1))
        else:
            spans.append((0, 0))
    return spans, total_score


# ------------------------------------------------------------------ lines that were never sung
# The Viterbi pass has to place every lyric line somewhere.  When the singer runs out of tune before the words do,
# the lines left over are crammed into whatever is there, far faster than anything around them and matching none of
# it, and they push the lines beside them out of place.  Those are found and left out, and only that stretch is
# timed again.  A line that is merely hard to make out is kept: it takes both signs, against the song's own medians.
# app/forced_align.py has the same functions; tests/test_forced_align.py holds them together.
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


def _weights_dir() -> Path:
    import folder_paths

    root = Path(folder_paths.models_dir) / "align"
    os.makedirs(root, exist_ok=True)
    return root


def align(wave: torch.Tensor, rate: int, lyrics_text: str, on_progress=None, check=None) -> dict:
    import torchaudio

    mono = wave.float().mean(0, keepdim=True)
    if rate != _RATE:
        mono = torchaudio.functional.resample(mono, rate, _RATE)
    wav_t = mono[0].cpu()
    total_samples = int(wav_t.shape[0])

    bundle = torchaudio.pipelines.MMS_FA
    dictionary = bundle.get_dict()
    root = _weights_dir()

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    prev_home = torch.hub.get_dir()
    try:
        torch.hub.set_dir(str(root / "hub"))
        model = bundle.get_model(with_star=False).to(device).eval()
    finally:
        torch.hub.set_dir(prev_home)
    try:
        from .perms import open_up
        open_up(str(root))
    except Exception:  # noqa: BLE001
        pass

    try:
        win_len = _WINDOW_SECONDS * _RATE
        stride_len = _STRIDE_SECONDS * _RATE
        if total_samples < 400:
            raise RuntimeError("Vocal audio is too short to align")
        starts = list(range(0, max(1, total_samples - win_len + 1), stride_len))
        if not starts or starts[-1] + win_len < total_samples:
            starts.append(max(0, total_samples - win_len))
        starts = sorted(set(starts))

        total_frames = max(1, int(round(total_samples / float(_HOP_SAMPLES))))
        ramp = int(round(_BLEND_SECONDS * _RATE / float(_HOP_SAMPLES)))
        acc = None
        wgt = np.zeros((total_frames, 1), dtype=np.float64)

        with torch.inference_mode():
            for idx, w_start in enumerate(starts):
                if check:
                    check()
                w_end = min(total_samples, w_start + win_len)
                chunk = wav_t[w_start:w_end]
                if chunk.shape[0] < 400:
                    continue
                em, _ = model(chunk.unsqueeze(0).to(device))
                em_np = em[0].cpu().numpy().astype(np.float64)
                if acc is None:
                    acc = np.zeros((total_frames, em_np.shape[1]), dtype=np.float64)
                g0 = int(round(w_start / float(_HOP_SAMPLES)))
                g1 = min(total_frames, g0 + em_np.shape[0])
                use_n = g1 - g0
                if use_n > 0:
                    wt = np.ones(use_n, dtype=np.float64)
                    if w_start > 0:
                        r = min(ramp, use_n)
                        wt[:r] = np.linspace(0.05, 1.0, r)
                    if w_end < total_samples:
                        r = min(ramp, use_n)
                        wt[-r:] = np.minimum(wt[-r:], np.linspace(1.0, 0.05, r))
                    acc[g0:g1] += em_np[:use_n] * wt[:, None]
                    wgt[g0:g1] += wt[:, None]
                if on_progress:
                    on_progress(0.1 + 0.78 * ((idx + 1) / max(1, len(starts))))
        if acc is None:
            raise RuntimeError("Vocal audio is too short to align")
        # MMS_FA.get_model() already applies log_softmax internally.
        valid = wgt[:, 0] > 0
        last_valid = int(np.where(valid)[0][-1]) + 1 if np.any(valid) else total_frames
        log_probs = (acc[:last_valid] / np.maximum(wgt[:last_valid], 1e-6)).astype(np.float32)
    finally:
        del model
        gc.collect()
        if torch.cuda.is_available():
            torch.cuda.empty_cache()

    # Neutralize flat-entropy non-speech frames and gently gate true vocal silence (-28 dB).
    n_frames, vocab = log_probs.shape
    silent_vad = np.zeros(n_frames, dtype=bool)
    if n_frames > 0 and vocab > 1:
        mean_l = log_probs[:, 1:].mean(axis=1)
        ref_l = float(np.median(mean_l))
        log_probs[:, 1:] -= np.maximum(0.0, mean_l - ref_l)[:, None]
        wav_np = wav_t.numpy().astype(np.float32)
        sq = wav_np ** 2
        cs = np.concatenate(([0.0], np.cumsum(sq, dtype=np.float64)))
        hop = total_samples / float(n_frames)
        centers = np.clip((np.arange(n_frames, dtype=np.float64) + 0.5) * hop, 0, total_samples).astype(np.int64)
        half = max(1, int(0.05 * _RATE))
        a = np.clip(centers - half, 0, total_samples)
        b = np.clip(centers + half, 0, total_samples)
        frm_rms = np.sqrt(np.maximum(0.0, (cs[b] - cs[a]) / np.maximum(1, b - a)))
        ref_rms = float(np.percentile(frm_rms, 95))
        if ref_rms > 1e-4:
            silent_gate = frm_rms < (0.04 * ref_rms)
            if np.any(silent_gate):
                log_probs[silent_gate, 1:] -= 2.5
            silent_vad = frm_rms < (0.06 * ref_rms)

    lines = _parse_lines(lyrics_text)
    flat_tokens = []
    blank_pens = [0.0]
    word_slices = []
    for li, ln in enumerate(lines):
        word_pairs = _split_words(ln["text"])
        if not word_pairs:
            continue
        for wi, (disp, rom) in enumerate(word_pairs):
            toks = [dictionary[ch] for ch in rom if ch in dictionary]
            if not toks:
                continue
            a = len(flat_tokens)
            for ci, tok in enumerate(toks):
                flat_tokens.append(tok)
                if ci < len(toks) - 1:
                    blank_pens.append(_INTRA_WORD_PEN)
                elif wi < len(word_pairs) - 1:
                    blank_pens.append(_INTRA_LINE_PEN)
                else:
                    blank_pens.append(0.0)
            word_slices.append({"line": li, "raw": disp, "a": a, "b": len(flat_tokens)})

    if not flat_tokens:
        raise RuntimeError("Lyrics could not be romanized for forced alignment")

    spans, _score = _ctc_viterbi_phased(
        log_probs,
        flat_tokens,
        np.asarray(blank_pens, dtype=np.float32),
        blank=0,
        silent_mask=silent_vad,
    )
    ratio = total_samples / log_probs.shape[0] / float(_RATE)

    ranges = {}
    for ws in word_slices:
        ranges.setdefault(ws["line"], [ws["a"], ws["b"]])[1] = ws["b"]
    order = list(ranges)
    spans, unsung = leave_out_unsung(
        log_probs, flat_tokens, np.asarray(blank_pens, dtype=np.float32), [tuple(ranges[li]) for li in order], spans,
        1.0 / ratio,
        lambda lp, toks, pens, quiet: _ctc_viterbi_phased(lp, toks, pens, blank=0, silent_mask=quiet),
        silent_mask=silent_vad,
    )
    left_out = {order[k] for k in unsung}
    for li in sorted(left_out):
        logging.warning("Lyric sync: '%s' was not heard in the vocal, so it is left out", lines[li]["text"])

    by_line = {}
    all_words = []
    for ws in word_slices:
        if ws["line"] in left_out:
            continue
        sp = spans[ws["a"] : ws["b"]]
        if not sp:
            continue
        st = round(sp[0][0] * ratio, 3)
        en = round(max(st + 0.04, sp[-1][1] * ratio), 3)
        by_line.setdefault(ws["line"], []).append([ws["raw"], st, en])
        all_words.append([st, en, ws["raw"]])

    synced_lines = []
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
    if on_progress:
        on_progress(1.0)
    return {"version": 4, "engine": "mms_fa", "lines": synced_lines, "words": all_words}


class Yue2Align:
    """Force-aligns known lyrics directly against a separated vocal stem on the GPU."""

    CATEGORY = "audio"
    RETURN_TYPES = ("STRING",)
    RETURN_NAMES = ("alignment",)
    FUNCTION = "execute"

    @classmethod
    def INPUT_TYPES(cls):
        return {"required": {
            "audio": ("AUDIO",),
            "lyrics": ("STRING", {"default": "", "multiline": True}),
        }}

    def execute(self, audio, lyrics):
        import comfy.model_management
        import comfy.utils

        bar = comfy.utils.ProgressBar(100)
        result = align(
            audio["waveform"][0],
            audio["sample_rate"],
            lyrics,
            on_progress=lambda frac: bar.update_absolute(int(frac * 100), 100),
            check=comfy.model_management.throw_exception_if_processing_interrupted,
        )
        bar.update_absolute(100, 100)
        return (json.dumps(result, ensure_ascii=False),)

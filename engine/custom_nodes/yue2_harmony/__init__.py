"""Yeufonic: a harmony control for YuE2 score plans.

YuE2's planner tends to write one four-chord loop and use it for every section.
The stock repetition penalty cannot fix that: it pushes against every recent token,
bar lines and section names included, and breaks the score long before the chords
change.  This node pushes against recently used chords only.

While the planner writes a chord symbol ("Cmaj7"), candidate tokens that would
spell a recently used chord lose logits in proportion to that chord's share of
recent chord changes.  Holding the current chord is free up to a limit, so the
model keeps its own harmonic rhythm; past the limit, staying on the same root costs
more with every bar, so the song cannot settle on one chord.  Two ways to name "the
same chord":

  spelling  exact symbols.  Cmaj7 and C are different, so the model is free to
            recolour a chord; the result stays in the key.
  root      root pitch class.  C, Cmaj7 and C/E are one chord, so the model has
            to move somewhere new, and borrowed chords appear.

A section penalty keeps a new section from opening the way the one before it did: the
n-th chord a section moves to may not be the n-th chord the previous section moved to,
for its first few chords.  Nothing is forbidden outright and no chord is chosen: it only
costs the planner logits to copy the opening, so a chorus has to find its own way in.

A structure can be followed exactly.  Given the section names the lyrics asked for, in order, the
node steers only the name the planner writes after a "%" comment: the first section must be the first
name, the second the second, and once the list is used no further "%" comment may start, and the plan may not
end until every section has begun and the last has some chords.  It does not write the sections for
the planner or decide when one begins.

An optional bonus favours roots outside the key from the score's K: line, only on
a change of chord and only while few recent chords are already outside, so the
song cannot settle on an out-of-key chord.

A melody can be written into the plan: a hook (a hummed or sung tune, transcribed).  The plan opens with
the hook's own header, so it is in the hook's key, metre, note length and tempo, and every section of the
hook's name ("% chorus") holds the hook's bars, after which the next thing the planner writes is the next
section or the end.  The planner writes everything else, with the hook in what it has already written, so
the rest of the song follows on from it.  The text is held as the planner's own: the tokens that spell it,
the longest favoured, so it reads as the planner would have written it.

A guard keeps a freer plan singable.  At higher temperatures and penalties the planner changes the time signature
between sections, jumps the melody octaves up and down and writes double sharps; the guard takes a few logits from
each, and does nothing to a plan that does none of them.

The node wraps comfy.text_encoders.yue2.distribution for the length of one
generation and restores it afterwards.  With strength 0, no bonus and no guard, its output is
identical to the stock YuE2 Generate ABC node.
"""
import collections
import contextlib
import logging
import re

import comfy.text_encoders.yue2 as yue2

NOTE = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}
HEADER = re.compile(r"^[A-Za-z]:")
FOLLOW_LAST_CHORDS = 4  # chord symbols the last section needs before the plan may end
FOLLOW_BOOST = 50.0     # logits added to the tokens that spell the section the structure asks for next
HOOK_BOOST = 100.0      # logits added to the tokens that spell the hook's text; the longest gets HOOK_LONGEST more
METER_BAN = 100.0      # logits taken from a token that would change the time signature held
HOOK_LONGEST = 20.0
SECTION_LINE = re.compile(r"^%\s*([A-Za-z][\w -]*?)\s*$")
KEY_LINE = re.compile(r"^K:\s*([A-G][#b]?)(m?)", re.M)
MAJOR_STEPS = {0, 2, 4, 5, 7, 9, 11}
MINOR_STEPS = {0, 2, 3, 5, 7, 8, 10}
VOICE_LINE = re.compile(r"^V:\s*(\S+)")
MELODY_NOTE = re.compile(r"([A-Ga-g])([,']*)")
NOTE_MARKS = re.compile(r"[A-Ga-g,']")
NOT_MELODY = re.compile(r'"[^"]*"|\[[A-Za-z]:[^\]]*\]|![^!]*!')
DOUBLED = re.compile(r"[A-G](?:##|bb)")
GUARD_RANGE = 24        # semitones a melody may span before the guard costs anything
SILENT_LINES = 8        # lines of bare rests in a row (both voices, no chords) after which a plan with nothing left ends
REST_LINE = re.compile(r"^(?:[Zz]\d*\|?)+(?:V:.*)?$")
GUARD_LOWEST = -5       # and the lowest note it may sing before that does: the G below middle C, in pitches()
_VOCAB = {}


def pitches(line):
    """The notes of a line of melody, in semitones, near enough for its range (accidentals are not read)."""
    if HEADER.match(line) or line.startswith("%"):
        return []
    return [NOTE[n.upper()] + 12 * (n.islower() + marks.count("'") - marks.count(","))
            for n, marks in MELODY_NOTE.findall(NOT_MELODY.sub(" ", line))]


def root_of(text):
    """Pitch class of a chord's root, or None.  A lone letter counts as the natural."""
    if not text or text[0] not in NOTE:
        return None
    pc = NOTE[text[0]]
    if text[1:2] == "#":
        pc += 1
    elif text[1:2] == "b":
        pc -= 1
    return pc % 12


def vocabulary(clip):
    """Decoded text of every ABC-phase token, computed once per tokenizer."""
    raw = clip.tokenizer.tokenizer
    if id(raw) not in _VOCAB:
        _VOCAB.clear()
        _VOCAB[id(raw)] = raw.decode_batch([[i] for i in range(yue2.EOD)], skip_special_tokens=False)
    return _VOCAB[id(raw)]


def walk(text, line, partial):
    """Advance the chord-symbol state over text.  Quotes on header lines (V: name="...")
    are not chords.  Returns (line, partial, completed symbols)."""
    done = []
    for ch in text:
        if ch == "\n":
            line, partial = "", None
            continue
        if partial is None:
            if ch == '"' and not HEADER.match(line):
                partial = ""
        elif ch == '"':
            done.append(partial)
            partial = None
        else:
            partial += ch
        line += ch
    return line, partial, done


class HarmonyTracker:
    def __init__(self, vocab, mode="root", strength=0.0, window=16, hold_limit=8,
                 outside_bonus=0.0, outside_limit=0.25, candidates=64, section_strength=0.0, section_open=4,
                 sections=None, hook_head="", hook_body="", hook_section="", hold_meter=False, guard=0.0, guard_voice="Vocal"):
        # The guard: logits taken from what makes a plan unsingable (guard_bias).
        self.guard = float(guard)
        self.guard_voice = guard_voice
        self.voice = None                  # the voice being written
        self.silent = 0                    # lines of bare rests in a row
        self.under_way = False             # a line of music is written: the opening has set its time signature
        self.low = self.high = None        # the melody's lowest and highest notes so far, in semitones
        self.vocab = vocab
        self.mode = mode
        self.strength = strength
        self.hold_limit = hold_limit
        self.outside_bonus = outside_bonus if mode == "root" else 0.0
        self.outside_limit = outside_limit
        self.candidates = candidates
        self.section_strength = section_strength
        self.section_open = section_open
        self.wanted = [name.strip().lower() for name in (sections or []) if name and name.strip()]
        self.section_count = 0   # "% name" comment lines the planner has finished
        self.section_chords = 0  # chord symbols written since the last one
        self._allowed = {}
        self.opening = []        # the roots this section has moved through so far, up to section_open of them
        self.previous = []       # the same for the section before
        self.seen = 0
        self.line = ""
        self.partial = None
        self.changes = collections.deque(maxlen=window)
        self.held = 0            # consecutive chord symbols on the same root, in either mode
        self.last_root = None
        self.head = ""
        self.scale = None
        self.chord_starts = [i for i, t in enumerate(vocab) if t.startswith('"') and t[1:2] in NOTE]
        # The hook: text to hold the planner to (the header first), the section it fills, and its bars.
        self.hook_body = hook_body or ""
        self.hook_section = (hook_section or "").strip().lower() if self.hook_body else ""
        self.holding = hook_head or ""     # what is still to be written of the text being held
        # The time signature the head set is kept to: once it is written, no line may start another (M:) and no
        # bar may change it inline ([M:).  Held to a head alone, the planner would often switch to 4/4 at once.
        self.hold_meter = bool(hold_meter and hook_head)
        self.held_hook = False             # the text being held is the hook's bars, not the header
        self.after_hook = False            # the hook's bars are written: next is the next section or the end
        self.hook_line = ""
        self.hooks = 0                     # sections the hook has filled
        self._by_first = None
        self._sections_start = None

    @property
    def chord_active(self):
        return self.strength > 0 or self.outside_bonus > 0 or self.section_strength > 0

    @property
    def active(self):
        return self.chord_active or bool(self.wanted) or bool(self.holding or self.hook_body) or self.hold_meter or self.guard > 0

    # ------------------------------------------------------------- following
    def identity(self, symbol):
        return root_of(symbol) if self.mode == "root" else symbol

    def feed(self, history):
        for token in history[self.seen:]:
            text = self.vocab[token] if token < len(self.vocab) else ""
            if self.scale is None and self.mode == "root":
                self.head += text
                key = KEY_LINE.search(self.head)
                if key and "\n" in self.head[key.end():]:
                    steps = MINOR_STEPS if key.group(2) else MAJOR_STEPS
                    self.scale = {(root_of(key.group(1)) + s) % 12 for s in steps}
            self.follow_hook(text)
            self.follow_sections(text)
            if self.guard:
                self.follow_melody(text)
            self.line, self.partial, done = walk(text, self.line, self.partial)
            for symbol in done:
                root = root_of(symbol)
                if root is None:
                    continue
                self.section_chords += 1
                if len(self.opening) < self.section_open and (not self.opening or self.opening[-1] != root):
                    self.opening.append(root)
                # Holding is counted by root, so respelling a chord (E5, Em, Em7)
                # does not reset the count.
                if root == self.last_root:
                    self.held += 1
                else:
                    self.last_root = root
                    self.held = 1
                ident = self.identity(symbol)
                if not self.changes or self.changes[-1] != ident:
                    self.changes.append(ident)
        self.seen = len(history)

    def follow_hook(self, text):
        """Keep up with the hook: what is left of the text being held, and the lines the planner
        writes itself, where a section of the hook's name sets the hook's bars to be held next."""
        for ch in text:
            if self.holding:
                if ch == self.holding[0]:
                    self.holding = self.holding[1:]
                    if not self.holding:
                        self.after_hook, self.held_hook, self.hook_line = self.held_hook, False, ""
                    continue
                self.holding, self.held_hook = "", False     # off the text: only if a bonus was overruled
            self.after_hook = False
            if ch != "\n":
                self.hook_line += ch
                continue
            found = SECTION_LINE.match(self.hook_line)
            if self.hook_section and found and found.group(1).strip().lower() == self.hook_section:
                self.holding, self.held_hook = self.hook_body, True
                self.hooks += 1
            self.hook_line = ""

    def tokens_starting(self, text):
        """Every token that could be the next piece of `text`, looked up by its first character."""
        if self._by_first is None:
            self._by_first = collections.defaultdict(list)
            for i, piece in enumerate(self.vocab):
                if piece:
                    self._by_first[piece[0]].append((i, piece))
        return [(i, piece) for i, piece in self._by_first.get(text[:1], ()) if text.startswith(piece)]

    def hook_bias(self):
        """While text is held, a bonus to the tokens that spell it, the longest the most.  Just after the
        hook's bars, a bonus to starting the next section, or to the end when the structure has none left."""
        if self.holding:
            pieces = self.tokens_starting(self.holding)
            if not pieces:
                return None
            longest = max(pieces, key=lambda p: len(p[1]))[0]
            return [i for i, _ in pieces], [-(HOOK_BOOST + (HOOK_LONGEST if i == longest else 0.0)) for i, _ in pieces]
        if not self.after_hook:
            return None
        if self._sections_start is None:
            self._sections_start = [i for i, piece in enumerate(self.vocab) if piece.startswith("%") and not piece.startswith("%%")]
        end = getattr(yue2, "ABC_END", None)
        more = not self.wanted or self.section_count < len(self.wanted)
        ids = list(self._sections_start) if more else []
        if end is not None and (not self.wanted or not more):
            ids.append(end)
        return (ids, [-HOOK_BOOST] * len(ids)) if ids else None

    def follow_sections(self, text):
        """A comment line such as '% chorus' starts a section: what the last one opened with
        becomes what this one must not copy."""
        line = self.line
        for ch in text:
            if ch != "\n":
                line += ch
                continue
            if SECTION_LINE.match(line):
                self.previous, self.opening = self.opening, []
                self.section_count += 1
                self.section_chords = 0
            line = ""

    def section_penalty(self, root):
        """Cost of choosing this root, if it would repeat the previous section's opening at the same place."""
        if not self.section_strength or not self.previous:
            return 0.0
        place = len(self.opening)
        if self.opening and root == self.opening[-1]:
            return 0.0                        # holding the chord already chosen
        if place < len(self.previous) and place < self.section_open and root == self.previous[place]:
            return self.section_strength
        return 0.0

    def outside_share(self):
        if not self.scale or not self.changes:
            return 0.0
        return sum(1 for r in self.changes if r not in self.scale) / len(self.changes)

    # --------------------------------------------------------------- scoring
    def spelling_penalty(self, completed, partial):
        current = self.changes[-1]
        counts = collections.Counter(self.changes)
        total = len(self.changes)
        score = 0.0
        for symbol in completed:
            if root_of(symbol) is not None and symbol != current:
                score += counts[symbol] / total
        if partial and root_of(partial) is not None and not current.startswith(partial):
            score += sum(n for c, n in counts.items() if c.startswith(partial) and c != current) / total
        return self.strength * score

    def hold_penalty(self, root):
        if self.hold_limit and root == self.last_root and self.held >= self.hold_limit:
            return self.strength * (1 + self.held - self.hold_limit) / 4
        return 0.0

    def root_penalty(self, root, counter=None, outside_allowed=None):
        current = self.changes[-1]
        if root == current:
            return self.hold_penalty(root)
        count = counter[root] if counter is not None else collections.Counter(self.changes)[root]
        value = self.strength * count / len(self.changes)
        if outside_allowed is None:
            outside_allowed = bool(self.outside_bonus and self.scale is not None and self.outside_share() < self.outside_limit)
        if outside_allowed and root not in self.scale:
            value -= self.outside_bonus
        return value

    def bias(self, logits):
        """Logit adjustments for this step, as (ids, values): the chords' and the structure's together,
        or the hook's alone while it holds the planner to its text."""
        hook = self.hook_bias()
        if hook:
            return hook
        parts = [part for part in (self.chord_bias(logits) if self.chord_active else None,
                                   self.follow_bias(logits) if self.wanted else None,
                                   self.meter_bias(logits), self.guard_bias(logits)) if part]
        if len(parts) <= 1:
            return parts[0] if parts else None
        merged = {}
        for ids, values in parts:
            for token, value in zip(ids, values):
                merged[token] = merged.get(token, 0.0) + value
        return list(merged), list(merged.values())

    def meter_bias(self, logits):
        """Hold the time signature: at the start of a line no token may begin an M: line, and none may open an
        inline [M: anywhere.  No line of the body starts with an M otherwise (notes are A to G)."""
        cost = METER_BAN if self.hold_meter else self.guard if self.under_way else 0.0
        if not cost or self.holding:
            return None
        top = logits[0, :yue2.EOD].topk(self.candidates).indices.tolist()
        banned = [t for t in top if "[M" in self.vocab[t]
                  or (self.vocab[t].startswith("M") and (self.line == "" or self.line.endswith("[")))]
        return (banned, [cost] * len(banned)) if banned else None

    def follow_melody(self, text):
        """Keep the range of the melody's voice, a finished line at a time."""
        line = self.line
        for ch in text:
            if ch != "\n":
                line += ch
                continue
            named = VOICE_LINE.match(line)
            if named:
                self.voice = named.group(1)
            else:
                self.under_way = self.under_way or "|" in line
                self.silent = self.silent + 1 if REST_LINE.match(line) else 0
            if not named and self.voice == self.guard_voice:
                notes = pitches(line)
                if notes:
                    self.low = min(notes if self.low is None else [self.low, *notes])
                    self.high = max(notes if self.high is None else [self.high, *notes])
            line = ""

    def guard_bias(self, logits):
        """The end, for a plan that has written every section and goes on in silence: an outro could run to an hour of empty
        bars.  And two pulls that leave an ordinary plan alone.  A melody pays for each semitone past
        GUARD_RANGE wide and each below GUARD_LOWEST (a sung one only), and a chord root pays for a double sharp or flat."""
        if not self.guard or self.holding:
            return None
        end = getattr(yue2, "ABC_END", None)
        if end is not None and self.line == "" and self.silent >= SILENT_LINES and self.section_count >= len(self.wanted):
            return [end], [-HOOK_BOOST]
        found = {}
        if self.partial is not None:
            for t in logits[0, :yue2.EOD].topk(self.candidates).indices.tolist():
                if DOUBLED.search(self.partial + self.vocab[t].split('"')[0]) and not DOUBLED.search(self.partial):
                    found[t] = self.guard
        elif self.voice == self.guard_voice and not self.line.startswith("%") and not HEADER.match(self.line):
            for t in logits[0, :yue2.EOD].topk(self.candidates).indices.tolist():
                text = self.vocab[t].split("\n")[0].split('"')[0]
                if not NOTE_MARKS.search(text):
                    continue
                notes = pitches(self.line + text)
                if notes:
                    seen = notes + ([] if self.low is None else [self.low, self.high])
                    over = max(seen) - min(seen) - GUARD_RANGE
                    under = GUARD_LOWEST - min(notes) if self.guard_voice == "Vocal" else 0
                    if over > 0 or under > 0:
                        found[t] = (max(over, 0) + max(under, 0)) * self.guard / 8
        return (list(found), list(found.values())) if found else None

    def tokens_spelling(self, remaining):
        """Every token that could be the next piece of the text `remaining`, computed once for each."""
        if remaining not in self._allowed:
            self._allowed[remaining] = [i for i, text in enumerate(self.vocab) if text and remaining.startswith(text)]
        return self._allowed[remaining]

    def follow_bias(self, logits):
        """Hold the planner to the structure: after a "%" it may write only the next section's name, and
        once every section has been written it may not start another."""
        found = self.follow_line(logits)
        # The plan may not end with sections still to write, or before the last has some chords.
        end = getattr(yue2, "ABC_END", None)
        if end is not None and (self.section_count < len(self.wanted) or self.section_chords < FOLLOW_LAST_CHORDS):
            ids, values = (list(found[0]), list(found[1])) if found else ([], [])
            if end not in ids:
                ids.append(end)
                values.append(FOLLOW_BOOST)
            return ids, values
        return found

    def follow_line(self, logits):
        line = self.line
        if line.startswith("%%"):
            return None
        if line == "":
            if self.section_count < len(self.wanted):
                return None
            top = logits[0, :yue2.EOD].topk(self.candidates).indices.tolist()
            banned = [t for t in top if self.vocab[t].startswith("%")]
            return (banned, [FOLLOW_BOOST] * len(banned)) if banned else None
        if not line.startswith("%") or self.section_count >= len(self.wanted):
            return None
        target = " " + self.wanted[self.section_count]
        content = line[1:]
        if not target.startswith(content):
            return None                       # off the structure already (a comment that is not a section name)
        allowed = self.tokens_spelling(target[len(content):] + "\n")
        return (allowed, [-FOLLOW_BOOST] * len(allowed)) if allowed else None

    def chord_bias(self, logits):
        """Logit adjustments for the chords.  Only the top candidates
        are scored: a penalty only lowers a token, so one outside them could not be
        sampled either way.  A bonus can raise one, so chord openings are added."""
        if not self.chord_active or not self.changes:
            return None
        top = logits[0, :yue2.EOD].topk(self.candidates).indices.tolist()
        if self.outside_bonus and self.partial is None and any('"' in self.vocab[t] for t in top):
            top = list(dict.fromkeys(top + self.chord_starts))
        before = self.partial or ""
        counter = collections.Counter(self.changes)
        outside_allowed = bool(self.outside_bonus and self.scale is not None and self.outside_share() < self.outside_limit)
        root_penalties = {r: self.root_penalty(r, counter=counter, outside_allowed=outside_allowed) for r in range(12)}
        out_ids, values = [], []
        for token in top:
            text = self.vocab[token]
            if self.partial is None and '"' not in text:
                continue
            _, partial, done = walk(text, self.line, self.partial)
            if self.mode == "spelling":
                if not done and not partial:
                    continue
                value = self.spelling_penalty(done, partial)
                symbol = done[0] if done else partial
                r = root_of(symbol) if symbol else None
                if len(before) <= 1 and r is not None:
                    value += self.hold_penalty(r) + self.section_penalty(r)
            else:
                symbol = done[0] if done else partial
                r = root_of(symbol) if symbol else None
                # The root is decided at its letter, and at the step after it, where
                # an accidental or anything else settles sharp, flat or natural.
                if not symbol or r is None or len(before) >= 2:
                    continue
                value = root_penalties[r] + self.section_penalty(r)
            if value:
                out_ids.append(token)
                values.append(value)
        return (out_ids, values) if out_ids else None


@contextlib.contextmanager
def steering(tracker):
    """Steer the planner while it writes the ABC: each step, the tracker reads what has been written so far and
    takes logits from the tokens it holds back.

    ComfyUI's sampler has passed `distribution` either the whole history as a list (to September 2026) or, since
    its sampling stays on the GPU (comfyanonymous/ComfyUI#16626), a window of recent tokens as a tensor, written
    round-robin, with the newest at (step - 1) % window.  From the window, the tokens are read back one a step.  That
    sampler also records the step as a CUDA graph once the end token is allowed, and a replayed graph would never
    call this again: so while steering, that step's graph is turned off, and it runs as plain code."""
    import torch
    import comfy.model_prefetch as prefetch

    original = yue2.distribution
    original_pop = getattr(prefetch, "prefetch_queue_pop", None)
    written = []

    def distribution(logits, history, step, phase, *args, **kwargs):
        if phase == "abc":
            if isinstance(history, torch.Tensor):
                if step > len(written):
                    written.append(int(history[0, (step - 1) % history.shape[-1]]))
                tracker.feed(written)
            else:
                tracker.feed(history)
            adjust = tracker.bias(logits)
            if adjust:
                logits = logits.clone()
                ids = torch.tensor(adjust[0], device=logits.device, dtype=torch.long)
                logits[..., ids] -= torch.tensor(adjust[1], device=logits.device, dtype=logits.dtype)
        return original(logits, history, step, phase, *args, **kwargs)

    def without_graph(*args, **kwargs):
        # Only the sampling step (the "head" scope): the language model's own layers keep their graphs, and
        # turning those off too made a steered plan about three times slower.
        if kwargs.get("malloc_scope") == "head":
            kwargs["enable_graph"] = False
        return original_pop(*args, **kwargs)

    yue2.distribution = distribution
    if original_pop is not None:
        prefetch.prefetch_queue_pop = without_graph
    try:
        yield
    finally:
        yue2.distribution = original
        if original_pop is not None:
            prefetch.prefetch_queue_pop = original_pop


class YuE2GenerateABCHarmony:
    CATEGORY = "model/conditioning/yue2"
    RETURN_TYPES = ("STRING",)
    RETURN_NAMES = ("abc",)
    FUNCTION = "execute"
    DESCRIPTION = "YuE2 Generate ABC with control over how predictable the chord progression is."

    @classmethod
    def INPUT_TYPES(cls):
        return {"required": {
            "clip": ("CLIP",),
            "style": ("STRING", {"multiline": True}),
            "lyrics": ("STRING", {"multiline": True}),
            "seed": ("INT", {"default": 0, "min": 0, "max": 0xffffffffffffffff}),
            "mode": (["full", "melody"],),
            "max_abc_tokens": ("INT", {"default": 8192, "min": 1, "max": 20000}),
            "temperature": ("FLOAT", {"default": 0.7, "min": 0.0, "max": 5.0, "step": 0.05}),
            "top_p": ("FLOAT", {"default": 0.9, "min": 0.01, "max": 1.0, "step": 0.01}),
            "top_k": ("INT", {"default": 30, "min": 1, "max": 32768}),
            "repetition_penalty": ("FLOAT", {"default": 1.005, "min": 0.01, "max": 10.0, "step": 0.005}),
            "penalty_window": ("INT", {"default": 100, "min": 1, "max": 20000}),
            "chord_identity": (["root", "spelling"], {"tooltip": "root: C, Cmaj7 and C/E count as one chord. spelling: exact symbols."}),
            "chord_strength": ("FLOAT", {"default": 0.0, "min": 0.0, "max": 64.0, "step": 0.5,
                                         "tooltip": "Logits taken from a chord for its share of recent chord changes. 0 is off."}),
            "chord_window": ("INT", {"default": 16, "min": 1, "max": 512, "tooltip": "Recent chord changes remembered."}),
            "hold_limit": ("INT", {"default": 8, "min": 0, "max": 64, "tooltip": "Bars one root may hold before staying on it costs. 0 is no limit."}),
            "outside_bonus": ("FLOAT", {"default": 0.0, "min": 0.0, "max": 20.0, "step": 0.5,
                                        "tooltip": "Root mode: logits added to a change to a root outside the key."}),
            "outside_limit": ("FLOAT", {"default": 0.25, "min": 0.0, "max": 1.0, "step": 0.05,
                                        "tooltip": "The bonus stops while this share of recent chords is already outside the key."}),
        }, "optional": {
            "section_strength": ("FLOAT", {"default": 0.0, "min": 0.0, "max": 64.0, "step": 0.5,
                                           "tooltip": "Logits taken from a chord that would repeat how the previous section opened. 0 is off."}),
            "section_open": ("INT", {"default": 4, "min": 1, "max": 16,
                                     "tooltip": "How many of a section's first chords are compared with the previous section's."}),
            "follow_sections": ("STRING", {"default": "", "tooltip": "Section names in order, separated by commas. The plan may write only these, in this order. Empty is off."}),
            "hook_head": ("STRING", {"default": "", "multiline": True,
                                     "tooltip": "The header the plan opens with, through its K: line: the hook's key, metre, note length and tempo."}),
            "hook_body": ("STRING", {"default": "", "multiline": True,
                                     "tooltip": "The hook's bars as V: Vocal and V: Ins blocks, written into every section named below."}),
            "hook_section": ("STRING", {"default": "", "tooltip": "The section the hook fills, as the plan names it (chorus, verse). Empty is off."}),
            "hold_meter": ("BOOLEAN", {"default": False,
                                       "tooltip": "Keep the time signature the header sets: no M: line or inline [M: after it."}),
            "guard": ("FLOAT", {"default": 0.0, "min": 0.0, "max": 50.0, "step": 0.5,
                                "tooltip": "Logits taken from a change of time signature after the opening, a melody over two octaves wide or sung very low, and double sharps or flats. 0 is off."}),
            "guard_voice": ("STRING", {"default": "Vocal", "tooltip": "The voice whose range is guarded: Vocal, or Ins for an instrumental."}),
        }}

    def execute(self, clip, style, lyrics, seed, mode, max_abc_tokens, temperature, top_p, top_k, repetition_penalty,
                penalty_window, chord_identity, chord_strength, chord_window, hold_limit, outside_bonus, outside_limit,
                section_strength=0.0, section_open=4, follow_sections="", hook_head="", hook_body="", hook_section="",
                hold_meter=False, guard=0.0, guard_voice="Vocal"):
        tokens = clip.tokenize(style, lyrics=lyrics, cot=mode, seed=seed, max_tokens=max_abc_tokens, penalty_window=penalty_window)
        tracker = HarmonyTracker(vocabulary(clip), chord_identity, chord_strength, chord_window, hold_limit,
                                 outside_bonus, outside_limit, candidates=max(64, top_k),
                                 section_strength=section_strength, section_open=section_open,
                                 sections=[part for part in str(follow_sections or "").split(",") if part.strip()],
                                 hook_head=hook_head, hook_body=hook_body, hook_section=hook_section,
                                 guard=guard, guard_voice=guard_voice, hold_meter=hold_meter)
        generate = lambda: clip.generate(tokens, max_length=max_abc_tokens, temperature=temperature, top_p=top_p,
                                         top_k=top_k, repetition_penalty=repetition_penalty, seed=seed)
        if tracker.active:
            with steering(tracker):
                ids = generate()
        else:
            ids = generate()
        if tracker.hook_section:
            logging.info("YuE2 Generate ABC (Harmony): the hook filled %d %s section(s)", tracker.hooks, tracker.hook_section)
        return (clip.decode(ids),)


class Yue2PeakGuard:
    """Keeps a render from clipping when it is saved.

    The decoder can overshoot full scale, and the save then turns the floating point audio
    into 16-bit, which flattens every peak past it.  Here the audio is still floating point,
    so a limiter turns it down around the peaks that would clip, and only there; anything
    that stays under the ceiling passes through untouched.  The second output says what the
    peak was."""

    CATEGORY = "audio"
    RETURN_TYPES = ("AUDIO", "STRING")
    RETURN_NAMES = ("audio", "info")
    FUNCTION = "execute"

    @classmethod
    def INPUT_TYPES(cls):
        return {"required": {
            "audio": ("AUDIO",),
            "ceiling_db": ("FLOAT", {"default": -0.5, "min": -12.0, "max": 0.0, "step": 0.1,
                                     "tooltip": "The highest a peak may reach, in dB below full scale."}),
            "window_ms": ("FLOAT", {"default": 8.0, "min": 1.0, "max": 50.0, "step": 1.0,
                                    "tooltip": "How far either side of a peak the gain dips."}),
        }}

    def execute(self, audio, ceiling_db, window_ms=8.0):
        import math

        from . import peak as limiter

        wave = audio["waveform"]
        top = float(wave.abs().max()) if wave.numel() else 0.0
        ceiling = 10 ** (ceiling_db / 20)
        seen = f"peak {20 * math.log10(top):.2f} dBFS" if top > 0 else "silent"
        if top <= ceiling:
            return (audio, seen)
        window = int(audio["sample_rate"] * window_ms / 1000)
        limited = limiter.limit(wave, ceiling, window)
        return ({**audio, "waveform": limited},
                f"{seen}, limited to {ceiling_db:.1f} dBFS ({window_ms:g} ms window)")


# What the engine tells the app about itself: see watch.py. Never at the cost of the node.
try:
    from . import watch
    watch.install()
except Exception:  # noqa: BLE001
    pass

NODE_CLASS_MAPPINGS = {"YuE2GenerateABCHarmony": YuE2GenerateABCHarmony, "Yue2PeakGuard": Yue2PeakGuard}
NODE_DISPLAY_NAME_MAPPINGS = {"YuE2GenerateABCHarmony": "YuE2 Generate ABC (harmony)",
                              "Yue2PeakGuard": "Yeufonic peak guard"}

# The audio VAE's tiled decode without ComfyUI's slow tile blending (vae.py).  Never at the cost of the rest.
try:
    import comfy.utils
    from comfy_extras.nodes_audio import vae_decode_audio  # noqa: F401 - a ComfyUI old enough to lack it gets no node

    from .vae import Yue2VAEDecodeAudioTiled

    assert callable(comfy.utils.tiled_scale_multidim)
    NODE_CLASS_MAPPINGS["Yue2VAEDecodeAudioTiled"] = Yue2VAEDecodeAudioTiled
    NODE_DISPLAY_NAME_MAPPINGS["Yue2VAEDecodeAudioTiled"] = "Yeufonic VAE decode audio (tiled)"
except Exception:  # noqa: BLE001
    pass

# Stem separation needs demucs, which an engine built before it was added does not have: the node
# is simply not there then, and the app uses its own CPU separation.
try:
    import demucs  # noqa: F401

    from .separate import Yue2Separate

    NODE_CLASS_MAPPINGS["Yue2Separate"] = Yue2Separate
    NODE_DISPLAY_NAME_MAPPINGS["Yue2Separate"] = "Yeufonic stem separation (Demucs)"
except Exception:  # noqa: BLE001
    pass

# Saving a video model's clips (LTX-2.5) and caching pre-encoded prompt conditionings need only PIL, numpy, torch
# and ffmpeg: kept independent of librosa/transformers so WITH_TRAINER=0 engine builds still support LTX-2.5.
try:
    from .clip import (
        YeufonicLoadClipFrames,
        YeufonicLoadCond,
        YeufonicLoadLatent,
        YeufonicSaveClip,
        YeufonicSaveCond,
        YeufonicSaveLatent,
    )

    NODE_CLASS_MAPPINGS["YeufonicSaveClip"] = YeufonicSaveClip
    NODE_DISPLAY_NAME_MAPPINGS["YeufonicSaveClip"] = "Yeufonic save a video model's clip"
    NODE_CLASS_MAPPINGS["YeufonicLoadClipFrames"] = YeufonicLoadClipFrames
    NODE_DISPLAY_NAME_MAPPINGS["YeufonicLoadClipFrames"] = "Yeufonic load multi-frame clip tail"
    NODE_CLASS_MAPPINGS["YeufonicSaveCond"] = YeufonicSaveCond
    NODE_DISPLAY_NAME_MAPPINGS["YeufonicSaveCond"] = "Yeufonic save conditioning cache"
    NODE_CLASS_MAPPINGS["YeufonicLoadCond"] = YeufonicLoadCond
    NODE_DISPLAY_NAME_MAPPINGS["YeufonicLoadCond"] = "Yeufonic load conditioning cache"
    NODE_CLASS_MAPPINGS["YeufonicSaveLatent"] = YeufonicSaveLatent
    NODE_DISPLAY_NAME_MAPPINGS["YeufonicSaveLatent"] = "Yeufonic save Stage-1 latent"
    NODE_CLASS_MAPPINGS["YeufonicLoadLatent"] = YeufonicLoadLatent
    NODE_DISPLAY_NAME_MAPPINGS["YeufonicLoadLatent"] = "Yeufonic load Stage-1 latent"
except Exception:  # noqa: BLE001
    logging.getLogger(__name__).warning("the video clip saver node is not available", exc_info=True)

# Hearing a vocal's words on the GPU needs faster-whisper and CTranslate2 with a CUDA device; without them the node
# is not there and the app's own CPU Whisper does it.
try:
    from . import hear as _hear

    if _hear.usable():
        NODE_CLASS_MAPPINGS["Yue2Hear"] = _hear.Yue2Hear
        NODE_DISPLAY_NAME_MAPPINGS["Yue2Hear"] = "Yeufonic lyric hearing (Whisper)"
except Exception:  # noqa: BLE001
    pass
# Forced alignment of known lyrics against a vocal stem (torchaudio MMS_FA) on the GPU.
try:
    from . import align as _align

    if _align.usable():
        NODE_CLASS_MAPPINGS["Yue2Align"] = _align.Yue2Align
        NODE_DISPLAY_NAME_MAPPINGS["Yue2Align"] = "Yeufonic lyric alignment (MMS_FA)"
except Exception:  # noqa: BLE001
    pass
# Vocal personas (VOICE-PERSONA.md 8.6): a recording tokenised into semantic tokens, applied at render as a
# prefix.  The tokenise half needs the trainer's tokenizer head, which is a sibling custom node.
try:
    from .persona import Yue2PersonaGenerate
    from .persona_tokens import Yue2PersonaTokens

    NODE_CLASS_MAPPINGS["Yue2PersonaTokens"] = Yue2PersonaTokens
    NODE_DISPLAY_NAME_MAPPINGS["Yue2PersonaTokens"] = "Yeufonic persona: tokenise a recording"
    NODE_CLASS_MAPPINGS["Yue2PersonaGenerate"] = Yue2PersonaGenerate
    NODE_DISPLAY_NAME_MAPPINGS["Yue2PersonaGenerate"] = "YuE2 Generate with a voice prefix"
except Exception:  # noqa: BLE001
    pass
# Hearing a song while it is still being written looks into ComfyUI's own loop, so it is offered only where that is
# the loop it knows.
try:
    from . import early as _early

    if _early.usable():
        NODE_CLASS_MAPPINGS["Yue2GenerateMusicEarly"] = _early.Yue2GenerateMusicEarly
        NODE_DISPLAY_NAME_MAPPINGS["Yue2GenerateMusicEarly"] = "YuE2 Generate Music (heard as it is written)"
        NODE_CLASS_MAPPINGS["Yue2KSampler"] = _early.Yue2KSampler
        NODE_DISPLAY_NAME_MAPPINGS["Yue2KSampler"] = "Yeufonic KSampler (noise by the frame)"
except Exception:  # noqa: BLE001
    pass

"""The engine's yue2_harmony node: chord tracking and scoring, without ComfyUI."""
import importlib.util
import sys
import types
from pathlib import Path

import pytest

NODE = Path(__file__).resolve().parents[1] / "engine" / "custom_nodes" / "yue2_harmony" / "__init__.py"


@pytest.fixture(scope="module")
def harmony():
    stub = types.ModuleType("comfy.text_encoders.yue2")
    stub.EOD = 1000
    stub.ABC_END = 1001
    stub.distribution = lambda *a, **k: None
    saved = {k: sys.modules.get(k) for k in ("comfy", "comfy.text_encoders", "comfy.text_encoders.yue2")}
    sys.modules.update({"comfy": types.ModuleType("comfy"), "comfy.text_encoders": types.ModuleType("comfy.text_encoders"),
                        "comfy.text_encoders.yue2": stub})
    spec = importlib.util.spec_from_file_location("yue2_harmony_under_test", NODE)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    yield module
    for key, value in saved.items():
        if value is None:
            sys.modules.pop(key, None)
        else:
            sys.modules[key] = value


VOCAB = ['K:D\n', 'V: Vocal name="Vocal"\n', '"D"', 'z16|', '"Gmaj7"', '"A"', '"Bm"', '"G"', '"Gsus2"',
         '"Bb"', '"C"', '"F', '#m"', '"D', '"', '\n', '"Dsus2"']
IDS = {text: i for i, text in enumerate(VOCAB)}


def feed(harmony, mode, symbols, **kw):
    """A tracker that has read the key line, a header with a quoted name, then symbols."""
    t = harmony.HarmonyTracker(VOCAB, mode, kw.pop("strength", 8.0), **kw)
    history = [IDS['K:D\n'], IDS['V: Vocal name="Vocal"\n']]
    for symbol in symbols:
        history += [IDS[symbol], IDS['z16|']]
    t.feed(history)
    return t


def value(harmony, t, text):
    """What choosing text next would cost (negative: a bonus)."""
    _, partial, done = harmony.walk(text, t.line, t.partial)
    if t.mode == "spelling":
        symbol = done[0] if done else partial
        return t.spelling_penalty(done, partial) + t.hold_penalty(harmony.root_of(symbol))
    return t.root_penalty(harmony.root_of(done[0] if done else partial))


LOOP = ['"D"', '"Gmaj7"', '"A"', '"D"']


def test_header_quotes_are_not_chords(harmony):
    assert list(feed(harmony, "spelling", LOOP).changes) == ["D", "Gmaj7", "A", "D"]


def test_spelling_mode_lets_a_chord_be_respelled(harmony):
    t = feed(harmony, "spelling", LOOP)
    assert value(harmony, t, '"Gmaj7"') == 8.0 * 1 / 4
    assert value(harmony, t, '"Gsus2"') == 0        # a new spelling counts as a new chord
    assert value(harmony, t, '"D"') == 0            # holding the current chord is free


def test_root_mode_treats_spellings_as_one_chord(harmony):
    t = feed(harmony, "root", LOOP)
    assert value(harmony, t, '"Gsus2"') == value(harmony, t, '"Gmaj7"') == 8.0 * 1 / 4
    assert value(harmony, t, '"Bm"') == 0


def test_root_mode_limits_holding(harmony):
    t = feed(harmony, "root", ['"A"', '"D"', '"D"', '"D"'], hold_limit=2)
    assert t.held == 3
    assert value(harmony, t, '"D"') == 8.0 * (1 + 3 - 2) / 4


def test_spelling_mode_limits_holding_by_root(harmony):
    t = feed(harmony, "spelling", ['"A"', '"D"', '"D"', '"D"'], hold_limit=2)
    assert t.held == 3
    assert value(harmony, t, '"D"') == 8.0 * (1 + 3 - 2) / 4
    # A respelling of the same root does not escape the limit: it keeps the count.
    respelled = feed(harmony, "spelling", ['"A"', '"D"', '"D"', '"Dsus2"'], hold_limit=2)
    assert respelled.held == 3


def test_outside_bonus_only_on_a_change_and_below_the_limit(harmony):
    t = feed(harmony, "root", LOOP, outside_bonus=3.0, outside_limit=0.25)
    assert t.scale == {1, 2, 4, 6, 7, 9, 11}        # D major
    assert value(harmony, t, '"Bb"') == -3.0        # a change to a root outside the key
    held = feed(harmony, "root", ['"D"', '"C"'], outside_bonus=3.0)
    assert value(harmony, held, '"C"') == 0         # holding an outside chord earns nothing
    busy = feed(harmony, "root", ['"D"', '"C"', '"D"'], outside_bonus=3.0, outside_limit=0.25)
    assert value(harmony, busy, '"Bb"') == 0        # a third of recent chords are already outside


def test_an_accidental_after_the_letter_decides_the_root(harmony):
    t = harmony.HarmonyTracker(VOCAB, "root", 8.0, outside_bonus=3.0)
    t.feed([IDS['K:D\n'], IDS['"D"'], IDS['z16|'], IDS['"F']])   # the planner has written "F
    assert t.partial == "F"
    assert value(harmony, t, '#m"') == 0      # F#m: F# is in D major, so no bonus
    assert value(harmony, t, '"') == -3.0     # F natural is outside it


def test_off_is_inactive(harmony):
    assert not harmony.HarmonyTracker(VOCAB, "root", 0.0).active
    assert not harmony.HarmonyTracker(VOCAB, "spelling", 0.0, outside_bonus=5.0).active   # the bonus is root mode only


SECTION_VOCAB = VOCAB + ['% verse\n', '% chorus\n', '"Em"']
SECTION_IDS = {text: i for i, text in enumerate(SECTION_VOCAB)}


def follow(harmony, parts, **kw):
    t = harmony.HarmonyTracker(SECTION_VOCAB, "root", kw.pop("strength", 0.0), section_strength=kw.pop("section_strength", 6.0), **kw)
    t.feed([SECTION_IDS[p] for p in parts])
    return t


VERSE = ['K:D\n', '% verse\n', 'V: Vocal name="Vocal"\n', '"D"', 'z16|', '"Gmaj7"', 'z16|', '"A"', 'z16|', '"Bm"', 'z16|', '\n']


def test_a_section_may_not_open_the_way_the_last_one_did(harmony):
    t = follow(harmony, VERSE + ['% chorus\n', 'V: Vocal name="Vocal"\n'])
    assert t.previous == [2, 7, 9, 11]                  # D, G, A, B
    assert t.section_penalty(harmony.root_of("D")) == 6.0      # the first chord, as before
    assert t.section_penalty(harmony.root_of("G")) == 0.0      # a chord from the verse, at a different place
    t = follow(harmony, VERSE + ['% chorus\n', 'V: Vocal name="Vocal"\n', '"G"', 'z16|'])
    assert t.opening == [7]
    assert t.section_penalty(harmony.root_of("G")) == 0.0      # holding what it chose
    assert t.section_penalty(harmony.root_of("G") + 0) == 0.0
    assert t.section_penalty(harmony.root_of("A")) == 0.0      # the verse's third chord, at the second place
    t = follow(harmony, VERSE + ['% chorus\n', 'V: Vocal name="Vocal"\n', '"A"', 'z16|'])
    assert t.section_penalty(harmony.root_of("G")) == 6.0      # the verse's second chord, at the second place


def test_the_penalty_ends_after_the_chords_compared(harmony):
    t = follow(harmony, VERSE + ['% chorus\n', 'V: Vocal name="Vocal"\n', '"A"', 'z16|', '"Em"', 'z16|'], section_open=2)
    assert t.opening == [9, 4]
    assert t.section_penalty(harmony.root_of("A")) == 0.0      # past the two compared, nothing is penalised


def test_the_first_section_has_nothing_to_copy_and_off_is_off(harmony):
    t = follow(harmony, ['K:D\n', '% verse\n', 'V: Vocal name="Vocal"\n', '"D"', 'z16|'])
    assert t.previous == [] and t.section_penalty(harmony.root_of("D")) == 0.0
    t = follow(harmony, VERSE + ['% chorus\n', 'V: Vocal name="Vocal"\n'], section_strength=0.0)
    assert not t.active and t.section_penalty(harmony.root_of("D")) == 0.0


FOLLOW_VOCAB = ['\n', '%', ' verse', ' chorus', ' bridge', ' ver', 'se', '|\n', 'z16|', '"D"', ' pre', '-', 'chorus', '%%', 'V', ': Vocal']
FOLLOW_IDS = {text: i for i, text in enumerate(FOLLOW_VOCAB)}


class Logits:
    """Just enough of a tensor: topk over a row of scores."""
    def __init__(self, n):
        self.n = n

    def __getitem__(self, key):
        return self

    def topk(self, k):
        import types
        return types.SimpleNamespace(indices=types.SimpleNamespace(tolist=lambda: list(range(min(k, self.n)))))


def follower(harmony, parts, sections):
    t = harmony.HarmonyTracker(FOLLOW_VOCAB, "root", 0.0, sections=sections)
    t.feed([FOLLOW_IDS[p] for p in parts])
    return t


def test_after_a_percent_only_the_next_sections_name_is_allowed(harmony):
    t = follower(harmony, ['%'], ["verse", "chorus"])
    ids, values = t.follow_line(Logits(len(FOLLOW_VOCAB)))
    assert {FOLLOW_VOCAB[i] for i in ids} == {' ver', ' verse'} or {FOLLOW_VOCAB[i] for i in ids} >= {' verse'}
    assert FOLLOW_IDS[' chorus'] not in ids and FOLLOW_IDS[' bridge'] not in ids
    assert all(v < 0 for v in values)                   # a bonus: logits go up
    t = follower(harmony, ['%', ' verse', '\n', 'z16|', '|\n', '%'], ["verse", "chorus"])
    ids, _ = t.follow_line(Logits(len(FOLLOW_VOCAB)))
    assert FOLLOW_IDS[' chorus'] in ids and FOLLOW_IDS[' verse'] not in ids      # the second section is the chorus


def test_a_name_is_finished_with_a_newline_and_a_longer_name_is_spelt_out(harmony):
    t = follower(harmony, ['%', ' verse'], ["verse"])
    ids, _ = t.follow_line(Logits(len(FOLLOW_VOCAB)))
    assert [FOLLOW_VOCAB[i] for i in ids] == ['\n']                                # the name is whole: only the line's end
    t = follower(harmony, ['%', ' pre'], ["pre-chorus"])
    ids, _ = t.follow_line(Logits(len(FOLLOW_VOCAB)))
    assert FOLLOW_IDS['-'] in ids and FOLLOW_IDS['chorus'] not in ids               # a hyphen first


def test_once_the_structure_is_used_no_more_sections_may_start(harmony):
    t = follower(harmony, ['%', ' verse', '\n', 'z16|', '|\n'], ["verse"])
    ids, values = t.follow_line(Logits(len(FOLLOW_VOCAB)))
    assert {FOLLOW_VOCAB[i] for i in ids} == {'%', '%%'} and all(v > 0 for v in values)     # a penalty on every comment opener
    t = follower(harmony, ['%', ' verse', '\n', 'z16|', '|\n'], ["verse", "chorus"])
    assert t.follow_line(Logits(len(FOLLOW_VOCAB))) is None                         # more to come: the planner decides when


def test_a_line_that_is_not_a_section_comment_is_left_alone(harmony):
    t = follower(harmony, ['V', ': Vocal'], ["verse"])
    assert t.follow_line(Logits(len(FOLLOW_VOCAB))) is None
    t = follower(harmony, ['%%'], ["verse"])
    assert t.follow_line(Logits(len(FOLLOW_VOCAB))) is None
    assert follower(harmony, [], []).active is False and follower(harmony, [], ["verse"]).active is True


def test_the_plan_may_not_end_before_the_structure_is_written(harmony):
    t = follower(harmony, ['%', ' verse', '\n', 'z16|', '"D"', 'z16|'], ["verse", "chorus"])
    ids, values = t.follow_bias(Logits(len(FOLLOW_VOCAB)))
    assert 1001 in ids and values[ids.index(1001)] > 0                         # the end of the plan is penalised: a chorus is still to come
    t = follower(harmony, ['%', ' verse', '\n', '%', ' chorus', '\n'], ["verse", "chorus"])
    ids, values = t.follow_bias(Logits(len(FOLLOW_VOCAB)))
    assert 1001 in ids                                                            # every section has begun, but the last has no chords yet
    t = follower(harmony, ['%', ' verse', '\n', '%', ' chorus', '\n'] + ['"D"', 'z16|'] * 4, ["verse", "chorus"])
    got = t.follow_bias(Logits(len(FOLLOW_VOCAB)))
    assert got is None or 1001 not in got[0]                                     # all written, the last has chords: it may end


# ------------------------------------------------------------------ the hook
HEAD = 'X:1\nT:\nM:4/4\nL:1/16\nQ:1/4=100\nV: Vocal\nV: Ins\nK:Cm\n'
BODY = 'V: Vocal\nz8F4F2|E8z8|\nV: Ins\nz16|z16|\n'
WANTS = '% intro\nV: Vocal\n"C"c4|\nV: Ins\nZ|\n% chorus\n% pre-chorus\nV: Vocal\n"G"g4|\nV: Ins\nZ|\n% chorus\n'
HOOK_VOCAB = sorted(set(HEAD + BODY + WANTS + 'X:1\nM:3/4\nK:D\n% verse\n')) + ['V: Vocal\n', 'V: Ins\n', 'z16|', '%%']


def plan(harmony, wants, head=HEAD, body=BODY, section="chorus", sections=None, steps=400):
    """Write a plan the way the planner would, a token at a time: what the node favours most when it
    favours anything, else the next piece of what this planner wants to write, then the end."""
    t = harmony.HarmonyTracker(HOOK_VOCAB, "root", 0.0, sections=sections, hook_head=head, hook_body=body,
                               hook_section=section)
    history, written, at = [], "", 0
    for _ in range(steps):
        t.feed(history)
        adjust = t.bias(Logits(len(HOOK_VOCAB)))
        want = [i for i, piece in enumerate(HOOK_VOCAB) if wants.startswith(piece, at)]
        own = max(want, key=lambda i: len(HOOK_VOCAB[i])) if want else 1001
        bonuses = {i: v for i, v in zip(*adjust) if v < 0} if adjust else {}   # a positive value is a penalty
        if bonuses:
            best = min(bonuses.values())
            favoured = [i for i, v in bonuses.items() if v == best]
            token = own if own in favoured else favoured[0]
            if own not in bonuses and 1001 in bonuses and at >= len(wants):
                token = 1001
        else:
            token = own
        if token == 1001:
            break
        if wants.startswith(HOOK_VOCAB[token], at):
            at += len(HOOK_VOCAB[token])
        history.append(token)
        written += HOOK_VOCAB[token]
    return t, written


def test_the_plan_opens_with_the_hooks_header_and_every_chorus_holds_the_hook(harmony):
    t, written = plan(harmony, 'X:1\nM:3/4\nK:D\n' + WANTS)
    assert written.startswith(HEAD), "the planner's own header (3/4, D) gave way to the hook's"
    assert written.count('% chorus\n' + BODY) == 2 and t.hooks == 2
    assert '% pre-chorus\nV: Vocal\n"G"g4|' in written, "a pre-chorus is not a chorus: the planner writes it"
    assert '% intro\nV: Vocal\n"C"c4|' in written


def test_the_hook_is_spelt_with_the_longest_tokens(harmony):
    t = harmony.HarmonyTracker(HOOK_VOCAB, "root", 0.0, hook_head="", hook_body=BODY, hook_section="chorus")
    t.feed([HOOK_VOCAB.index(c) for c in '% chorus\n'])
    ids, values = t.bias(Logits(len(HOOK_VOCAB)))
    assert HOOK_VOCAB[ids[values.index(min(values))]] == 'V: Vocal\n'
    assert all(v < 0 for v in values)


def test_after_the_hook_comes_the_next_section_or_the_end(harmony):
    # Following a structure with the chorus last: after its hook, only the end.
    t, written = plan(harmony, '% verse\nV: Vocal\n"C"c4|\nV: Ins\nZ|\n% chorus\nV: Vocal\n"G"g4|\n', head="",
                      sections=["verse", "chorus"])
    assert written.endswith('% chorus\n' + BODY), "the planner's own chorus bars did not follow the hook"
    t = harmony.HarmonyTracker(HOOK_VOCAB, "root", 0.0, sections=["chorus", "verse"], hook_body=BODY, hook_section="chorus")
    t.feed([HOOK_VOCAB.index(c) for c in '% chorus\n'] + [HOOK_VOCAB.index(c) for c in BODY])
    ids, _ = t.bias(Logits(len(HOOK_VOCAB)))
    assert set(ids) == {HOOK_VOCAB.index('%')}, "a verse is still to come: the next section, and not the end"


def test_no_hook_is_no_change(harmony):
    t = harmony.HarmonyTracker(HOOK_VOCAB, "root", 0.0)
    assert t.active is False and t.hook_bias() is None
    t = harmony.HarmonyTracker(HOOK_VOCAB, "root", 0.0, hook_body=BODY, hook_section="chorus")
    assert t.active is True


# --------------------------------------------------------------- the time signature held
METER_VOCAB = ['X:1\nT:\nM:3/4\n', 'L:1/16\n', 'K:D\n', 'V: Vocal\n', 'M:4/4\n', 'M', ':4/4\n', '[M:4/4]', 'z12|', '"D"',
               'd4', '[', 'ce]', '% verse\n', '\n']


def test_once_the_head_sets_the_time_signature_nothing_may_change_it(harmony):
    t = harmony.HarmonyTracker(METER_VOCAB, "root", 0.0, hook_head='X:1\nT:\nM:3/4\n', hold_meter=True)
    assert t.active
    ids = lambda text: [METER_VOCAB.index(p) for p in text]
    t.feed(ids(['X:1\nT:\nM:3/4\n', 'L:1/16\n', 'K:D\n', 'V: Vocal\n']))       # at the start of a body line
    banned, values = t.bias(Logits(len(METER_VOCAB)))
    names = {METER_VOCAB[i] for i in banned}
    assert names == {'M:4/4\n', 'M', '[M:4/4]'} and all(v > 0 for v in values)
    t.feed(ids(['X:1\nT:\nM:3/4\n', 'L:1/16\n', 'K:D\n', 'V: Vocal\n', '"D"', 'd4']))   # inside a bar
    banned, _ = t.bias(Logits(len(METER_VOCAB)))
    assert {METER_VOCAB[i] for i in banned} == {'[M:4/4]'}, "a note or chord is never held back, only an inline change"


def test_the_time_signature_is_free_while_the_head_is_still_held_or_when_not_asked(harmony):
    t = harmony.HarmonyTracker(METER_VOCAB, "root", 0.0, hook_head='X:1\nT:\nM:3/4\n', hold_meter=True)
    assert t.meter_bias(Logits(len(METER_VOCAB))) is None, "the head itself writes an M: line"
    assert not harmony.HarmonyTracker(METER_VOCAB, "root", 0.0, hold_meter=True).active, "no head, nothing to hold"
    t = harmony.HarmonyTracker(METER_VOCAB, "root", 0.0, hook_head='X:1\nT:\nM:3/4\n')
    t.feed([METER_VOCAB.index('X:1\nT:\nM:3/4\n')])
    assert t.meter_bias(Logits(len(METER_VOCAB))) is None


# --------------------------------------------------------------- the guard
GUARD_VOCAB = ['X:1\nM:4/4\nK:C\n', '% verse\n', 'V: Vocal\n', 'V: Ins\n', '"C"', 'c4', "c''4", 'C,4', 'G,4', '|\n', 'M:9/8\n', '"', 'F#', '#', 'm"',
               "'"]


def guarded(harmony, text, voice="Vocal", guard=8.0):
    t = harmony.HarmonyTracker(GUARD_VOCAB, "root", 0.0, guard=guard, guard_voice=voice)
    t.feed([GUARD_VOCAB.index(piece) for piece in text])
    found = t.bias(Logits(len(GUARD_VOCAB)))
    return {GUARD_VOCAB[i]: v for i, v in zip(*found)} if found else {}


def test_the_guard_holds_the_time_signature_once_the_song_is_under_way(harmony):
    opening = ['X:1\nM:4/4\nK:C\n', '% verse\n', 'V: Vocal\n']
    assert 'M:9/8\n' not in guarded(harmony, opening), "the opening may set one"
    assert guarded(harmony, [*opening, '"C"', 'c4', '|\n'])['M:9/8\n'] == 8.0


def test_the_guard_costs_a_melody_only_past_two_octaves_and_below_a_low_g(harmony):
    sung = ['X:1\nM:4/4\nK:C\n', '% verse\n', 'V: Vocal\n', '"C"', 'c4', '|\n']
    taken = guarded(harmony, sung)
    assert 'c4' not in taken and "c''4" not in taken and 'G,4' not in taken      # two octaves up, and the low G: free
    assert taken['C,4'] == 7.0                                                  # seven semitones under the G
    assert guarded(harmony, [*sung[:-1], "c''4", '|\n'])['G,4'] == 17.0           # C6 down to G3: 41 semitones, 17 over


def test_the_guard_watches_the_melody_voice_only(harmony):
    ins = ['X:1\nM:4/4\nK:C\n', '% verse\n', 'V: Ins\n', 'c4', '|\n']
    assert 'C,4' not in guarded(harmony, ins)
    assert 'C,4' not in guarded(harmony, ins, voice="Ins"), "an instrument may play low"


def test_the_guard_holds_back_a_double_sharp(harmony):
    assert guarded(harmony, ['X:1\nM:4/4\nK:C\n', 'V: Vocal\n', '"', 'F#']) == {'#': 8.0}


def test_no_guard_leaves_the_planner_alone(harmony):
    assert harmony.HarmonyTracker(GUARD_VOCAB, "root", 0.0).active is False
    assert harmony.HarmonyTracker(GUARD_VOCAB, "root", 0.0, guard=6.0).active is True


def test_the_guard_ends_a_plan_that_goes_on_in_silence(harmony, monkeypatch):
    monkeypatch.setattr(harmony.yue2, "ABC_END", 99, raising=False)
    vocab = ['% outro\n', 'V: Vocal\n', 'V: Ins\n', 'Z4|\n', '"C"', 'c4|\n']
    def ending(lines, **options):
        t = harmony.HarmonyTracker(vocab, "root", 0.0, guard=6.0, **options)
        t.feed([vocab.index(piece) for piece in lines])
        found = t.guard_bias(Logits(len(vocab)))
        return bool(found) and found[0] == [99] and found[1][0] < 0
    silence = ['V: Vocal\n', 'Z4|\n', 'V: Ins\n', 'Z4|\n']
    assert not ending(['% outro\n', *silence * 3])
    assert ending(['% outro\n', *silence * 4])
    assert not ending(['% outro\n', *silence * 4, 'V: Ins\n', 'c4|\n']), "it plays again"
    assert not ending(['% outro\n', *silence * 4], sections=["outro", "chorus"]), "a section is still to come"

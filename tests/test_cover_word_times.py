"""A cover's words go on the notes the recording sings them on (#93): the times Whisper heard each word at when the
recording's lyrics were heard are kept, and a take's score is fitted by them, with the recording's beats, rather than
by the melody alone, which can put a line a bar or more from where it is sung."""
import types

from app import aligner, clicktrack, identities, library
from app.db import execute, one

# Eight eighth notes a bar at 120 to the quarter: note i starts 0.25 * i seconds in.
ABC = """X:1
T:Timed
M:4/4
L:1/16
Q:1/4=120
V: Vocal
V: Ins
K:C
% verse
V: Vocal
c2c2c2c2c2c2c2c2|c2c2c2c2c2c2c2c2|
V: Ins
[C,E,G,]16|[C,E,G,]16|
"""

WORDS = "[Verse]\nlantern over water\n"
BEATS = {"beats": [i * 0.5 for i in range(16)], "downbeats": [i * 2.0 for i in range(4)]}
# Heard on notes 4, 7 and 11.
HEARD = [[1.0, 1.2, " lantern"], [1.75, 1.9, " over"], [2.75, 3.0, " water"]]
# Long enough to render.
SONG = ABC.replace("c2c2c2c2c2c2c2c2|c2c2c2c2c2c2c2c2|", "c2c2c2c2c2c2c2c2|c2c2c2c2c2c2c2c2|" + "z16|" * 14) \
          .replace("[C,E,G,]16|[C,E,G,]16|", "[C,E,G,]16|" * 16)


def note_words(abc):
    """The vocal notes' syllables, in order, as the w: lines write them."""
    out = []
    for line in abc.splitlines():
        if line.startswith("w:"):
            for bar in line[2:].split("|")[:-1]:
                toks = bar.split()
                out.extend(toks + ["*"] * (8 - len(toks)))
    return out


def test_words_go_on_the_notes_they_are_heard_on():
    fitted = aligner.align_lyrics_to_abc(ABC, WORDS, heard={"words": HEARD, **BEATS})
    words = note_words(fitted)
    assert words.index("lan-") == 4
    assert words.index("o-") == 7
    assert words.index("wa-") == 11
    assert words.index("ter") == 12


def test_without_heard_words_the_melody_alone_decides():
    words = note_words(aligner.align_lyrics_to_abc(ABC, WORDS))
    assert words.index("lan-") == 0


def test_words_heard_far_from_the_notes_are_not_used():
    """A score that is not in the recording's time (planned, or cut from another) keeps the melody's fit."""
    late = [[s + 20.0, e + 20.0, w] for s, e, w in HEARD]
    assert aligner.align_lyrics_to_abc(ABC, WORDS, heard={"words": late, **BEATS}) == aligner.align_lyrics_to_abc(ABC, WORDS)


def test_no_beats_no_timed_fit():
    assert aligner.align_lyrics_to_abc(ABC, WORDS, heard={"words": HEARD, "beats": []}) == aligner.align_lyrics_to_abc(ABC, WORDS)


def test_the_first_beat_is_the_score_first_sound():
    """A score opening on a bar of rest in every voice: the recording's first beat is the first bar that sounds."""
    late = ABC.replace("V: Vocal\nc2", "V: Vocal\nz16|c2").replace("V: Ins\n[C", "V: Ins\nz16|[C")
    words = note_words(aligner.align_lyrics_to_abc(late, WORDS, heard={"words": HEARD, **BEATS}))
    assert words.index("lan-") == 8 + 4


def test_lines_from_segments_keeps_each_words_times():
    word = types.SimpleNamespace
    segs = [types.SimpleNamespace(start=1.0, end=2.0, text=" lantern over",
                                  words=[word(start=1.0, end=1.4, word=" lantern"), word(start=1.5, end=2.0, word=" over")]),
            {"start": 2.5, "end": 3.0, "text": " water", "words": [[2.5, 3.0, " water"]]}]
    kept = []
    identities.lines_from_segments(segs[:1], words=kept)
    assert kept == [[1.0, 1.4, " lantern"], [1.5, 2.0, " over"]]
    assert identities.word_times(segs[1]) == [[2.5, 3.0, " water"]]


def a_recording(tmp_path, words=True):
    path = tmp_path / "song.wav"
    path.write_bytes(b"RIFF" + b"\0" * 64)
    library.vocal_path(path).write_bytes(b"fLaC" + b"\0" * 64)
    if words:
        library.save_heard_words(path, HEARD)
    execute("""INSERT INTO sources(id, title, filename, stored_path, sha256, created_at, abc)
               VALUES('rec93', 'Song', 'song.wav', ?, 'abc', 1.0, ?)""", (str(path), ABC))
    return path


def test_the_kept_words_go_with_their_vocal(tmp_path):
    path = a_recording(tmp_path)
    assert library.heard_words(path) == HEARD
    assert library.words_path(path) in library.kept_beside(path)
    # Separated again, the vocal is another file, and the words heard in the old one are not read with it.
    library.vocal_path(path).write_bytes(b"fLaC" + b"\1" * 80)
    assert library.heard_words(path) is None


def test_a_cover_take_is_fitted_by_the_recordings_words(client, tmp_path, monkeypatch):
    a_recording(tmp_path)
    monkeypatch.setattr(clicktrack, "detect_beats", lambda path, *a, **k: dict(BEATS))
    made = client.post("/api/takes", json={"source_id": "rec93", "abc": SONG, "lyrics": WORDS})
    assert made.status_code == 200, made.text
    words = note_words(one("SELECT abc FROM takes WHERE id = ?", (made.json()["id"],))["abc"])
    assert words.index("lan-") == 4


def test_the_roll_reads_a_recordings_words_and_beats(client, tmp_path, monkeypatch):
    a_recording(tmp_path)
    monkeypatch.setattr(clicktrack, "detect_beats", lambda path, *a, **k: dict(BEATS))
    body = client.get("/api/sources/rec93/heard-words").json()
    assert body["words"] == HEARD
    assert body["beats"] == BEATS["beats"]


def test_a_recording_heard_before_words_were_kept_is_heard_once_when_asked(client, tmp_path, monkeypatch):
    import app.main as main
    a_recording(tmp_path, words=False)
    monkeypatch.setattr(clicktrack, "detect_beats", lambda path, *a, **k: dict(BEATS))
    assert client.get("/api/sources/rec93/heard-words").status_code == 404

    async def heard(vocal):
        return [{"start": 1.0, "end": 3.0, "text": "lantern over water", "words": HEARD}]
    monkeypatch.setattr(main.jobs, "hear_words", heard)
    first = client.get("/api/sources/rec93/heard-words?hear=1")
    assert first.status_code in (200, 202)
    if first.status_code == 202:
        first = client.get("/api/sources/rec93/heard-words?hear=1")
    assert first.json()["words"] == HEARD



def test_the_server_places_words_as_the_piano_roll_does():
    """The same score and heard words as the piano roll's Match to Take test: the same notes get the same syllables
    (the server holds the note left without a word, where the roll leaves it blank)."""
    abc = ("X:1\nM:4/4\nL:1/4\nQ:1/4=60\n"
           'V: Vocal clef=treble name="Vocal Melody" snm="Vocal"\nK:C\n'
           "V: Vocal\n"
           "z4|C D E F|G A B c|d z3|\n")
    heard = [[0.5, 1, "Red"], [1.5, 2, "sun"], [3.5, 4, "over"], [5.5, 6, "the"], [6.5, 7, "hill"],
             [7.5, 8, "blue"], [8.5, 9, "sea"]]
    fitted = aligner.align_lyrics_to_abc(abc, "[Verse]\nRed sun over the hill\nBlue sea",
                                         heard={"words": heard, "beats": [0.5 + k for k in range(16)]})
    w = next(l for l in fitted.splitlines() if l.startswith("w:"))
    sung = [t for bar in w[2:].split("|")[1:-1] for t in bar.split()]
    assert sung[:9] == ["Red", "sun", "_", "o-", "ver", "the", "hill", "Blue", "sea"]


def test_words_the_recording_does_not_sing_are_left_off():
    """Lyrics with a line this recording does not have (a spoken part cut from it): put on the notes, it pushes every
    word heard after it a bar or more late, so it is left off and the heard words keep their notes."""
    lyrics = "[Verse]\nred sun\nbest actress winner\nblue sea green tree\n"
    heard = [[0.0, 0.2, "red"], [0.25, 0.45, "sun"], [0.5, 0.7, "blue"], [0.75, 0.95, "sea"],
             [1.0, 1.2, "green"], [1.25, 1.45, "tree"]]
    words = note_words(aligner.align_lyrics_to_abc(ABC, lyrics, heard={"words": heard, **BEATS}))
    assert words[:6] == ["red", "sun", "blue", "sea", "green", "tree"]
    assert not any(w.startswith(("best", "ac", "win")) for w in words)


def test_words_the_hearing_missed_still_get_notes_where_there_is_room():
    """A word the hearing missed, with notes free around where it is sung, is not left off."""
    lyrics = "[Verse]\nred sun\nblue sea\n"
    heard = [[0.0, 0.2, "red"], [1.0, 1.2, "blue"], [1.25, 1.45, "sea"]]
    words = note_words(aligner.align_lyrics_to_abc(ABC, lyrics, heard={"words": heard, **BEATS}))
    assert words[0] == "red" and "sun" in words[1:4] and words[4:6] == ["blue", "sea"]


def test_double_time_and_half_time_beats_are_normalized_to_score_tempo():
    """A beat tracker running at 2x or 0.5x the score's Q: tempo still places every word on its sung note."""
    double_beats = [i * 0.25 for i in range(32)]   # 240 BPM beats against Q:1/4=120
    fitted_2x = aligner.align_lyrics_to_abc(ABC, WORDS, heard={
        "words": HEARD, "beats": double_beats, "downbeats": [i * 2.0 for i in range(4)],
    })
    words_2x = note_words(fitted_2x)
    assert words_2x.index("lan-") == 4
    assert words_2x.index("o-") == 7
    assert words_2x.index("wa-") == 11

    half_beats = [i * 1.0 for i in range(8)]       # 60 BPM beats against Q:1/4=120
    fitted_half = aligner.align_lyrics_to_abc(ABC, WORDS, heard={"words": HEARD, "beats": half_beats})
    words_half = note_words(fitted_half)
    assert words_half.index("lan-") == 4
    assert words_half.index("o-") == 7
    assert words_half.index("wa-") == 11


def test_misheard_words_sandwiched_between_anchors_keep_their_timing():
    """When Whisper mishears a word between two matched anchors, the heard timestamp in that gap still guides it."""
    lyrics = "[Verse]\nlantern silver water\n"
    heard = [[1.0, 1.2, " lantern"], [1.75, 2.0, " shiver"], [2.75, 3.0, " water"]]
    words = note_words(aligner.align_lyrics_to_abc(ABC, lyrics, heard={"words": heard, **BEATS}))
    assert words.index("lan-") == 4
    assert words.index("sil-") == 7
    assert words.index("wa-") == 11


def test_multi_beat_pickup_aligns_to_first_downbeat():
    """A score opening with a 2-beat pickup against an audio with a 3-beat pickup before its first downbeat."""
    abc = ("X:1\nM:4/4\nL:1/16\nQ:1/4=60\n"
           'V: Vocal clef=treble name="Vocal Melody" snm="Vocal"\nK:C\n'
           "V: Vocal\n"
           "z8c4d4|e4f4g4a4|\n")
    beats = [0.0, 1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0]
    downbeats = [3.0, 7.0]
    clock = aligner.beat_clock(8.0, 16, beats, downbeats, 60.0)
    # Bar 1 downbeat (tick 16) lands on downbeats[0] = 3.0s; the 2-beat pickup (tick 8) lands at 1.0s.
    assert abs(clock(16.0) - 3.0) < 1e-6
    assert abs(clock(8.0) - 1.0) < 1e-6


def test_syllabic_nt_contractions_split_into_two_syllables():
    """Syllabic -n't contractions take two notes while one-syllable contractions stay one."""
    assert aligner.split_word_syllables("Isn't") == ["Is-", "n't"]
    assert aligner.split_word_syllables("didn't") == ["did-", "n't"]
    assert aligner.split_word_syllables("couldn't") == ["could-", "n't"]
    assert aligner.split_word_syllables("don't") == ["don't"]
    assert aligner.split_word_syllables("can't") == ["can't"]


def test_long_whisper_span_does_not_pull_word_early_across_a_rest():
    """When Whisper absorbs a preceding rest into a word's start timestamp, the word stays after the rest with the
    rest of its phrase instead of jumping early onto a note before the rest."""
    abc = ("X:1\nM:4/4\nL:1/16\nQ:1/4=120\n"
           "V: Vocal\nV: Ins\nK:C\n"
           "% verse\nV: Vocal\n"
           "c2d2e2z8f2|g2a2b2z10|\n"
           "V: Ins\n[C,E,G,]16|[C,E,G,]16|\n")
    # Notes at: 0.0 (c2), 0.25 (d2), 0.50 (e2), [rest 0.75..1.75], 1.75 (f2), 2.00 (g2), 2.25 (a2), 2.50 (b2)
    # Whisper stretches "bright" backward across the rest: [0.50, 2.00], right before "sun" (2.00) and "shines" (2.25)
    lyrics = "[Verse]\nred sky, bright sun shines\n"
    heard = [[0.0, 0.25, "red"], [0.25, 0.50, "sky,"], [0.50, 2.00, "bright"],
             [2.00, 2.25, "sun"], [2.25, 2.50, "shines"]]
    fitted = aligner.align_lyrics_to_abc(abc, lyrics, heard={"words": heard, **BEATS})
    w_line = next(l for l in fitted.splitlines() if l.startswith("w:"))
    bars = [b.strip().split() for b in w_line[2:].split("|")[:-1]]
    # "bright" must land on note 3 (f2 at 1.75s, after the 8-tick rest), NOT on note 2 (e2 at 0.50s before the rest).
    assert bars[0] == ["red", "sky,", "_", "bright"]
    assert bars[1][:2] == ["sun", "shines"]


def test_mid_song_meter_change_keeps_later_bars_on_the_beat():
    """A 2/4 bar in the middle of a 4/4 score advances time by two beats, not four, so words after it stay locked."""
    abc = (
        "X:1\nM:4/4\nL:1/16\nQ:1/4=60\n"
        "V: Vocal\nV: Ins\nK:C\n"
        "% verse\n"
        "V: Vocal\n"
        "c4d4e4f4|\n"
        "V: Ins\n"
        "C16|\n"
        "V: Vocal\n"
        "M:2/4\n"
        "g4a4|\n"
        "V: Ins\n"
        "M:2/4\n"
        "Z|\n"
        "V: Vocal\n"
        "M:4/4\n"
        "c4d4e4f4|g4a4b4c'4|\n"
        "V: Ins\n"
        "M:4/4\n"
        "Z2|\n"
    )
    # 60 BPM = 1s/beat: bar 1 is 0..4s, bar 2 (2/4) is 4..6s, bar 3 is 6..10s, bar 4 is 10..14s.
    beats = [float(i) for i in range(18)]
    heard = [
        [0.0, 0.9, "One"], [1.0, 1.9, "two"], [2.0, 2.9, "three"], [3.0, 3.9, "four"],
        [4.0, 4.9, "five"], [5.0, 5.9, "six"],
        [6.0, 6.9, "north"], [7.0, 7.9, "wind"], [8.0, 8.9, "cold"], [9.0, 9.9, "rain"],
        [10.0, 10.9, "bright"], [11.0, 11.9, "sun"], [12.0, 12.9, "warm"], [13.0, 13.9, "day"],
    ]
    lyrics = "[Verse]\nOne two three four\nfive six\nnorth wind cold rain\nbright sun warm day\n"
    fitted = aligner.align_lyrics_to_abc(abc, lyrics, heard={"words": heard, "beats": beats})
    bars = [b.strip().split() for ln in fitted.splitlines() if ln.startswith("w:") for b in ln[2:].split("|")[:-1]]
    assert bars == [
        ["One", "two", "three", "four"],
        ["five", "six"],
        ["north", "wind", "cold", "rain"],
        ["bright", "sun", "warm", "day"],
    ]


def test_soft_distance_cap_stops_words_jumping_across_long_rest():
    """Past HEARD_CAP, distance still increases gently so a word after a long instrumental break does not jump
    backward onto an earlier phrase."""
    abc = (
        "X:1\nM:4/4\nL:1/16\nQ:1/4=60\n"
        "V: Vocal\nV: Ins\nK:C\n"
        "% verse\n"
        "V: Vocal\n"
        "c4d4e4f4|z16|z16|z16|z16|c4d4e4f4|\n"
        "V: Ins\n"
        "C16|C16|C16|C16|C16|C16|\n"
    )
    # Bar 1 notes at 0,1,2,3s; 4 empty bars (4..20s); bar 6 notes at 20,21,22,23s.
    # Second phrase heard slightly late (+1.8s past bar 6 start, just over HEARD_CAP=1.5s) while first phrase has
    # a free trailing note: "lantern" must stay on bar 6 (20s), not teleport 18s backward onto bar 1 (3s).
    beats = [float(i) for i in range(30)]
    heard = [
        [0.0, 0.8, "red"], [1.0, 1.8, "sky"], [2.0, 2.8, "blue"],
        [21.8, 22.3, "lantern"], [22.4, 22.8, "glows"], [22.9, 23.4, "soft"], [23.5, 24.0, "now"],
    ]
    lyrics = "[Verse]\nred sky blue\nlantern glows soft now\n"
    fitted = aligner.align_lyrics_to_abc(abc, lyrics, heard={"words": heard, "beats": beats})
    w_line = next(l for l in fitted.splitlines() if l.startswith("w:"))
    bars = [b.strip() for b in w_line[2:].split("|")[:-1]]
    assert "lan-" not in bars[0] and "lan-" in bars[-1]


def test_sandwiched_gap_does_not_transfer_hallucinated_times_across_long_solo():
    """Unmatched lyric words after a long instrumental break must not inherit timestamps from Whisper hallucinations
    during the solo and spill backward onto trailing notes of the previous phrase."""
    abc = (
        "X:1\nM:4/4\nL:1/16\nQ:1/4=60\n"
        "V: Vocal\nV: Ins\nK:C\n"
        "% verse\n"
        "V: Vocal\n"
        "c4d4e2f2g2a2|z16|z16|z16|z16|z16|c4d4z8|e4f4g4a4|\n"
        "V: Ins\n"
        "C16|C16|C16|C16|C16|C16|C16|C16|\n"
    )
    # Bar 0 (0..4s): "red sky" at 0..2s plus 4 trailing instrumental notes; bars 1-5 (4..24s): 20s solo;
    # bar 6 (24..26s): 2 notes for "echo call"; bar 7 (28..32s): "bright sun warm day".
    # Whisper hallucinates "thank you" at 4.5s during the solo (da == db == 2 over a 26s gap).
    beats = [float(i) for i in range(36)]
    heard = [
        [0.0, 0.8, "red"], [1.0, 1.8, "sky"],
        [4.5, 5.0, "thank"], [5.1, 5.6, "you"],
        [28.0, 28.8, "bright"], [29.0, 29.8, "sun"], [30.0, 30.8, "warm"], [31.0, 31.8, "day"],
    ]
    lyrics = "[Verse]\nred sky\n[Interlude]\n[Bridge]\nsoft call\n[Verse]\nbright sun warm day\n"
    fitted = aligner.align_lyrics_to_abc(abc, lyrics, heard={"words": heard, "beats": beats})
    w_line = next(l for l in fitted.splitlines() if l.startswith("w:"))
    bars = [b.strip().split() for b in w_line[2:].split("|")[:-1]]
    assert "soft" not in bars[0] and "call" not in bars[0]
    assert bars[6] == ["soft", "call"]


def test_opening_empty_bars_solve_anchor_when_audio_plays_intro_before_first_note():
    """When a score opens with empty bars (e.g. ambient pad before the first transcribed note), solve_score_anchor and
    align_lyrics_to_abc recover the true beat anchor instead of pinning the first note onto beat 0."""
    abc = (
        "X:1\nM:2/4\nL:1/32\nQ:1/4=60\n"
        "V: Vocal\nV: Ins\nK:C\n"
        "% intro\n"
        "V: Vocal\n"
        "Z3|z16|z16|z16|\n"
        "V: Ins\n"
        "Z3|C16|D16|E16|\n"
        "% verse\n"
        "V: Vocal\n"
        "c8d8|e8f8|g8a8|b8c'8|\n"
        "V: Ins\n"
        "Z4|\n"
    )
    # 60 BPM (1s/beat), M:2/4 (2 beats/bar): first transcribed note is bar 4 (beat 6), first vocal is bar 7 (beat 12).
    # Audio plays 2 intro bars (4 beats) before bar 4 enters at beat 4 -> true anchor = 2 (bar 7 vocal at beat 10 = 10s).
    beats = [float(i) for i in range(24)]
    heard = [
        [10.0, 10.8, "red"], [11.0, 11.8, "moon"],
        [12.0, 12.8, "calm"], [13.0, 13.8, "sea"],
        [14.0, 14.8, "warm"], [15.0, 15.8, "wind"],
        [16.0, 16.8, "soft"], [17.0, 17.8, "light"],
    ]
    lyrics = "[Verse]\nred moon\ncalm sea\nwarm wind\nsoft light\n"
    assert aligner.solve_score_anchor(abc, lyrics, heard, beats) == 2
    fitted = aligner.align_lyrics_to_abc(abc, lyrics, heard={"words": heard, "beats": beats})
    w_line = next(l for l in fitted.splitlines() if l.startswith("w:"))
    bars = [b.strip().split() for b in w_line[2:].split("|")[:-1]]
    assert bars == [["red", "moon"], ["calm", "sea"], ["warm", "wind"], ["soft", "light"]]


def test_piecewise_anchors_recover_bar_drop_across_long_interlude():
    """When a render drops bars during a long instrumental interlude (>= 16 beats), solve_score_anchors solves a
    post-interlude anchor so later verses stay locked in time."""
    # M:2/4 (2 beats/bar), 60 BPM (1s/beat):
    # Island 1: 4 bars of 2 notes (8 vocal groups, beats 0..8)
    # Interlude: 10 empty bars (20 beats, beats 8..28) -> render drops 2 bars (4 beats), so Island 2 starts at audio beat 24!
    # Island 2: 4 bars of 2 notes (8 vocal groups, score beats 28..36 -> audio beats 24..32)
    abc = (
        "X:1\nM:2/4\nL:1/32\nQ:1/4=60\n"
        "V: Vocal\nV: Ins\nK:C\n"
        "% verse\n"
        "V: Vocal\n"
        "c8d8|e8f8|g8a8|b8c'8|\n"
        "V: Ins\n"
        "C16|D16|E16|F16|\n"
        "% interlude\n"
        "V: Vocal\n"
        "Z10|\n"
        "V: Ins\n"
        "Z10|\n"
        "% verse\n"
        "V: Vocal\n"
        "c8d8|e8f8|g8a8|b8c'8|\n"
        "V: Ins\n"
        "C16|D16|E16|F16|\n"
    )
    beats = [float(i) for i in range(40)]
    heard = [
        [0.0, 0.8, "red"], [1.0, 1.8, "moon"], [2.0, 2.8, "calm"], [3.0, 3.8, "sea"],
        [4.0, 4.8, "warm"], [5.0, 5.8, "wind"], [6.0, 6.8, "soft"], [7.0, 7.8, "light"],
        # Island 2 arrives 4 beats early (at 24s instead of 28s) because the render dropped 2 bars in the interlude.
        [24.0, 24.8, "bright"], [25.0, 25.8, "star"], [26.0, 26.8, "dark"], [27.0, 27.8, "sky"],
        [28.0, 28.8, "blue"], [29.0, 29.8, "wave"], [30.0, 30.8, "high"], [31.0, 31.8, "tide"],
    ]
    lyrics = "[Verse]\nred moon\ncalm sea\nwarm wind\nsoft light\n[Interlude]\n[Verse]\nbright star\ndark sky\nblue wave\nhigh tide\n"
    anchors = aligner.solve_score_anchors(abc, lyrics, heard, beats)
    assert anchors is not None and len(anchors) >= 2
    assert anchors[0][1] == 0.0 and anchors[-1][1] == 4.0
    clk = aligner.beat_clock(0.0, 8, beats, anchors=anchors)
    assert abs(clk(0.0) - 0.0) < 1e-6
    assert abs(clk(28 * 4.0) - 24.0) < 1e-6
    fitted = aligner.align_lyrics_to_abc(abc, lyrics, heard={"words": heard, "beats": beats})
    w_lines = [ln for ln in fitted.splitlines() if ln.startswith("w:")]
    assert len(w_lines) == 2
    assert [b.strip().split() for b in w_lines[1][2:].split("|")[:-1]] == [
        ["bright", "star"], ["dark", "sky"], ["blue", "wave"], ["high", "tide"]
    ]


def test_parenthesized_echoes_land_on_transcribed_notes_while_spoken_lines_over_rests_drop():
    """Parenthesized phrases heard on transcribed vocal notes render in balanced parentheses; spoken parenthesized
    lines over rests are cleanly dropped without displacing lead lyrics."""
    abc = (
        "X:1\nM:4/4\nL:1/16\nQ:1/4=60\n"
        "V: Vocal\nV: Ins\nK:C\n"
        "% verse\n"
        "V: Vocal\n"
        "c4d4e4f4|z16|g4a4z8|\n"
        "V: Ins\n"
        "C16|D16|E16|\n"
    )
    # Bar 0 (0..4s): lead "red sky blue sea"; bar 1 (4..8s): silent rest with spoken "(quiet voice)";
    # bar 2 (8..10s): 2 transcribed vocal notes with sung echo "(soft call)".
    beats = [float(i) for i in range(16)]
    heard = [
        [0.0, 0.8, "red"], [1.0, 1.8, "sky"], [2.0, 2.8, "blue"], [3.0, 3.8, "sea"],
        [5.0, 5.8, "quiet"], [6.0, 6.8, "voice"],
        [8.0, 8.8, "soft"], [9.0, 9.8, "call"],
    ]
    lyrics = "[Verse]\nred sky blue sea\n(quiet voice)\n(soft call)\n"
    fitted = aligner.align_lyrics_to_abc(abc, lyrics, heard={"words": heard, "beats": beats})
    w_line = next(ln for ln in fitted.splitlines() if ln.startswith("w:"))
    bars = [b.strip().split() for b in w_line[2:].split("|")[:-1]]
    assert bars[0] == ["red", "sky", "blue", "sea"]
    assert bars[1] == []
    assert bars[2] == ["(soft", "call)"]


def test_skipped_lines_are_not_shredded_into_random_words():
    """When a take skips or improvises over multiple consecutive lines (with stray common words like 'you'
    or a fuzzy match like 'that's'/'what's' occurring in the improvised stretch), place_heard_words keeps
    the surrounding heard lines intact and leaves the skipped stretch blank instead of shredding random
    isolated words onto those notes."""
    abc = (
        "X:1\nM:4/4\nL:1/16\nQ:1/4=60\n"
        "V: Vocal\nV: Ins\nK:C\n"
        "% verse\n"
        "V: Vocal\n"
        "c4d4e4f4|g4a4b4c'4|c4d4e4f4|g4a4b4c'4|c4d4e4f4|\n"
        "V: Ins\n"
        "C16|D16|E16|F16|G16|\n"
    )
    beats = [float(i) for i in range(24)]
    # Bar 0 (0..4s): "red sky blue sea" (heard cleanly)
    # Bar 1-3 (4..16s): singer improvises unrelated words that happen to contain "that's" and "you"
    # Bar 4 (16..20s): "gold moon calm shore" (heard cleanly)
    heard = [
        [0.0, 0.8, "red"], [1.0, 1.8, "sky"], [2.0, 2.8, "blue"], [3.0, 3.8, "sea"],
        [4.0, 4.8, "that's"], [5.0, 5.8, "random"], [6.0, 6.8, "you"], [7.0, 7.8, "moonlight"],
        [8.0, 8.8, "silver"], [9.0, 9.8, "you"], [10.0, 10.8, "velvet"], [11.0, 11.8, "morning"],
        [12.0, 12.8, "drifting"], [13.0, 13.8, "far"], [14.0, 14.8, "away"], [15.0, 15.8, "now"],
        [16.0, 16.8, "gold"], [17.0, 17.8, "moon"], [18.0, 18.8, "calm"], [19.0, 19.8, "shore"],
    ]
    lyrics = (
        "[Verse]\n"
        "red sky blue sea\n"
        "what's the lantern by the harbour wall with you\n"
        "quiet harbour bells ring out across the lane to wake you\n"
        "gold moon calm shore\n"
    )
    fitted = aligner.align_lyrics_to_abc(abc, lyrics, heard={"words": heard, "beats": beats})
    w_line = next(ln for ln in fitted.splitlines() if ln.startswith("w:"))
    bars = [b.strip().split() for b in w_line[2:].split("|")[:-1]]
    assert bars[0] == ["red", "sky", "blue", "sea"]
    # Skipped middle bars must NOT contain shredded stray words like "what's" or "you"
    for b in bars[1:4]:
        assert all(tok == "_" for tok in b), f"expected blank/held skipped bar, got {b}"
    assert bars[4] == ["gold", "moon", "calm", "shore"]


def test_instrumental_break_hallucination_does_not_pull_outro_back():
    """An isolated Whisper hallucination (like 'thank you') inside a long instrumental break must not pull
    an unanchored Outro line backwards across the break onto the previous chorus's held notes."""
    abc = (
        "X:1\nM:4/4\nL:1/16\nQ:1/4=60\n"
        "V: Vocal\nV: Ins\nK:C\n"
        "% chorus\n"
        "V: Vocal\n"
        "c4d4e4f4|g4a4z8|\n"
        "V: Ins\n"
        "C16|D16|\n"
        "% interlude\n"
        "V: Vocal\n"
        "z16|z16|z16|z16|z16|z16|\n"
        "V: Ins\n"
        "C16|D16|E16|F16|G16|A16|\n"
        "% outro\n"
        "V: Vocal\n"
        "c4d4z8|e4f4g4a4|\n"
        "V: Ins\n"
        "C16|D16|\n"
    )
    beats = [float(i) for i in range(44)]
    # Chorus bars 0-1 (0..8s): "bright star shines on" (bar 1 has extra held/tail notes g4 a4 at 4..6s)
    # Interlude bars 2-7 (8..32s): 24 seconds of vocal silence, with a Whisper hallucination "thank you" at 18-19s
    # Outro bars 8-9 (32..40s): bar 8 has unanchored "you glow", bar 9 has heard "home safe warm night"
    heard = [
        [0.0, 0.8, "bright"], [1.0, 1.8, "star"], [2.0, 2.8, "shines"], [3.0, 3.8, "on"],
        [18.0, 18.8, "thank"], [19.0, 19.8, "you"],
        [36.0, 36.8, "home"], [37.0, 37.8, "safe"], [38.0, 38.8, "warm"], [39.0, 39.8, "night"],
    ]
    lyrics = (
        "[Chorus]\n"
        "bright star shines on\n\n"
        "[Outro]\n"
        "you glow\n"
        "home safe warm night\n"
    )
    fitted = aligner.align_lyrics_to_abc(abc, lyrics, heard={"words": heard, "beats": beats})
    w_lines = [ln for ln in fitted.splitlines() if ln.startswith("w:")]
    assert len(w_lines) == 2
    chorus_w, outro_w = w_lines[0], w_lines[1]
    assert "you" not in chorus_w.lower() and "glow" not in chorus_w.lower()
    assert "you" in outro_w.lower() and "glow" in outro_w.lower()


def test_single_line_not_torn_across_multi_beat_rest():
    """A two-word lyric line stays together on one side of a multi-beat rest even when a long word span
    overlaps a note on the far side of the rest."""
    abc = (
        "X:1\nM:4/4\nL:1/16\nQ:1/4=60\n"
        "V: Vocal\nV: Ins\nK:C\n"
        "% chorus\n"
        "V: Vocal\n"
        "c4d4e4f4|z4g2a2z8|z4b4z8|c4d4e4f4|\n"
        "V: Ins\n"
        "C16|D16|E16|F16|\n"
    )
    beats = [float(i) for i in range(20)]
    # Bar 0 (0..4s): "red sky blue sea"
    # Bar 1 has g2 at 5.0s, a2 at 5.5s, then 12 sixteenths (3 beats!) of rest until b4 at 9.0s in bar 2
    # Whisper hears "stay" at 4.9-5.3s and "here" with a long stretched span 6.2-9.1s
    # Bar 3 (12..16s): "gold moon calm shore"
    heard = [
        [0.0, 0.8, "red"], [1.0, 1.8, "sky"], [2.0, 2.8, "blue"], [3.0, 3.8, "sea"],
        [4.9, 5.3, "stay"], [6.2, 9.1, "here"],
        [12.0, 12.8, "gold"], [13.0, 13.8, "moon"], [14.0, 14.8, "calm"], [15.0, 15.8, "shore"],
    ]
    lyrics = (
        "[Chorus]\n"
        "red sky blue sea\n"
        "stay here\n"
        "gold moon calm shore\n"
    )
    fitted = aligner.align_lyrics_to_abc(abc, lyrics, heard={"words": heard, "beats": beats})
    w_line = next(ln for ln in fitted.splitlines() if ln.startswith("w:"))
    bars = [b.strip().split() for b in w_line[2:].split("|")[:-1]]
    assert bars[1] == ["stay", "here"], f"expected 'stay here' kept together before rest, got bars={bars}"


def test_beat_clock_aligns_downbeat_when_late_pickup_rounds_to_bar():
    """When a score opens with a late pickup (e.g. beat 3.75, rounding to bar 2 beat 1) and the
    beat tracker puts one beat in leading silence ahead of downbeats[0] (d0 = 1), the clock must
    still snap bar 2 beat 1 onto downbeats[0] instead of playing one beat ahead."""
    # Beats at 0.25, 0.75 (downbeat 0), 1.25, 1.75, 2.25, 2.75 (downbeat 1), ...
    beats = [0.25 + 0.5 * i for i in range(16)]
    downbeats = [0.75, 2.75, 4.75, 6.75]
    # first_tick = 15 (beat 3.75 in 4/4 with ticks_per_bar = 16 -> rounds to beat 4 = bar 2 beat 1)
    clock = aligner.beat_clock(15.0, 16, beats, downbeats, score_bpm=120.0)
    assert clock is not None
    # Bar 2 beat 1 (tick 16) must land on downbeats[0] (0.75s), not beats[0] (0.25s).
    assert abs(clock(16.0) - 0.75) < 1e-6
    assert abs(clock(32.0) - 2.75) < 1e-6


def test_abc_bar_chromas_respects_key_signature_and_chords():
    abc = (
        "X:1\nM:4/4\nL:1/8\nQ:1/4=120\n"
        "V: Vocal\nV: Ins\nK:Eb\n"
        "V: Vocal\n\"Eb\"e4 B4 | \"Fm\"c4 A4 |\n"
        "V: Ins\nZ2|\n"
    )
    chroma, first_tick, tpb, bpm = aligner._abc_bar_chromas(abc)
    assert tpb == 16 and bpm == 120.0 and first_tick == 0.0
    assert chroma.shape == (2, 12)
    # Bar 0 in K:Eb has Eb (3), G (7), Bb (10)
    assert chroma[0, 3] > 0.3 and chroma[0, 10] > 0.3 and chroma[0, 4] == 0.0
    # Bar 1 in K:Eb ("Fm" + c + A->Ab) has F (5), Ab (8), C (0)
    assert chroma[1, 5] > 0.2 and chroma[1, 8] > 0.3 and chroma[1, 0] > 0.3


def test_chroma_bar_viterbi_detects_dropped_bars_and_ignores_short_aligned_tail():
    import numpy as np

    def triad(pcs):
        v = np.zeros(12, dtype=np.float32)
        for p in pcs:
            v[p] = 1.0
        return v / np.linalg.norm(v)

    C, G, Am, F, Gb = triad((0, 4, 7)), triad((7, 11, 2)), triad((9, 0, 4)), triad((5, 9, 0)), triad((6, 10, 1))
    loop4 = [C, G, Am, F]
    # 40-bar score: 16 bars C-G-Am-F, 4 bars Gb hold (bars 16..19), 20 bars C-G-Am-F (bars 20..39)
    score = np.stack(loop4 * 4 + [Gb] * 4 + loop4 * 5)

    # Case 1: aligned audio that simply ends 4 bars early (36 bars) must NOT shift onto a periodic loop
    aligned_short = score[:36]
    p_al, g_al = aligner.solve_bar_shift_plateaus(score, aligned_short, def_shift=0)
    assert len(p_al) == 1 and p_al[0][2] == 0 and g_al <= 1e-6

    # Case 2: audio drops 2 bars of the Gb hold (only 2 bars of Gb, then 20 bars C-G-Am-F -> 38 bars)
    dropped = np.stack(loop4 * 4 + [Gb] * 2 + loop4 * 5)
    p_dr, g_dr = aligner.solve_bar_shift_plateaus(score, dropped, def_shift=0)
    shifted_bars = sum((b1 - b0 + 1) for b0, b1, sh in p_dr if sh != 0)
    assert g_dr >= 3.0 and (g_dr / shifted_bars) >= 0.08
    assert len(p_dr) == 2
    assert p_dr[0][2] == 0 and p_dr[1][2] == 2
    assert 18 <= p_dr[1][0] <= 20

    anchors = aligner._plateaus_to_anchors(p_dr, def_shift=0, def_anc=0, d0=0, beats_per_bar=4)
    assert anchors is not None and len(anchors) == 2
    assert anchors[0][1] == 0.0 and anchors[1][1] == 8.0
    # Monotone audio beat check: ka0 = b0 - a0 < ka1 = b1 - a1
    assert (anchors[0][0] - anchors[0][1]) < (anchors[1][0] - anchors[1][1])

    # Case 3: periodic 4-bar loop followed by a late 4-bar drop must hold def_shift=0 across the opening loop
    # instead of shifting bar 0 by +4 bars.
    long_loop = np.stack(loop4 * 10 + [Gb] * 4 + loop4 * 6)  # 60 bars; Gb at bars 40..43
    late_drop = np.stack(loop4 * 9 + [Gb] * 4 + loop4 * 6)   # 56 bars; Gb at bars 36..39 (4 bars earlier)
    p_ld, _ = aligner.solve_bar_shift_plateaus(long_loop, late_drop, def_shift=0)
    assert p_ld[0][0] == 0 and p_ld[0][2] == 0 and p_ld[0][1] >= 30


def _melisma_abc(with_verse: bool = False, with_second_chorus: bool = False) -> str:
    body = [
        "X:1\nM:4/4\nL:1/32\nQ:1/4=120\n"
        'V: Vocal clef=treble name="Vocal Melody" snm="Vocal"\n'
        'V: Ins clef=treble name="Ins Melody" snm="Inst."\n'
        "K:D\n"
    ]
    if with_verse:
        body.append("% verse\nV: Vocal\nc8d8e8f8|e8f8g8a8|\nV: Ins\nD32|D32|\n")
    else:
        body.append('% intro\nV: Vocal\n"A"z32|"A"z32|\nV: Ins\nA32|A32|\n')
    chorus_v = '"D"f8e4d4"G"c4d4c4B4|"D"A8z4A4"G"B4d4e4B4|"D"d8z24|'
    body.append(f"% chorus\nV: Vocal\n{chorus_v}\nV: Ins\nD32|D32|D32|\n")
    if with_second_chorus:
        body.append(f'V: Vocal\n"D"z32|{chorus_v}\nV: Ins\nD32|D32|D32|D32|\n')
    return "".join(body)


def test_leading_misheard_word_before_first_anchor_keeps_melisma_onset():
    """Whisper often mishears an elongated song-opening word before the first matched anchor (e.g. 'Ah,' for 'I'm');
    leading misheard recovery places 'I'm' on beat 1 of the phrase instead of _ _ _ _ _ _ I'm."""
    abc = _melisma_abc()
    beats = [0.5 * i for i in range(24)]
    downbeats = [2.0 * i for i in range(6)]
    heard = [
        [4.0, 4.6, "Ah,"],
        [6.0, 6.4, "the"], [6.75, 7.0, "one"], [7.0, 7.25, "who"], [7.25, 7.5, "wandered"], [7.75, 8.0, "home"],
    ]
    lyrics = "[Intro]\n\n[Chorus]\nI'm the one who wandered home\n"
    fitted = aligner.align_lyrics_to_abc(abc, lyrics, heard={"words": heard, "beats": beats, "downbeats": downbeats})
    w_lines = [ln for ln in fitted.splitlines() if ln.startswith("w:")]
    assert len(w_lines) == 1
    bars = [b.strip().split() for b in w_lines[0][2:].split("|")[:-1]]
    assert bars[0] == ["I'm", "_", "_", "_", "_", "_", "_"]
    assert bars[1] == ["the", "one", "who", "wan-", "dered", "home"]


def test_late_onset_melisma_pulls_back_after_rest_and_section_boundary():
    """When Whisper timestamps a held single-syllable opening word only near its closing consonant right before the
    next word, leading-melisma pullback moves it back to the section barline or post-rest onset while keeping any
    preceding verse melisma notes untouched."""
    abc = _melisma_abc(with_verse=True, with_second_chorus=True)
    beats = [0.5 * i for i in range(40)]
    downbeats = [2.0 * i for i in range(10)]
    heard = [
        [0.0, 0.4, "hand"], [0.5, 0.9, "and"], [1.0, 1.4, "said"], [1.5, 1.9, "now"],
        [5.25, 6.00, "I'm"], [6.00, 6.40, "the"], [6.75, 7.00, "one"],
        [7.00, 7.25, "who"], [7.25, 7.50, "wandered"], [7.75, 8.00, "home"],
        [13.25, 14.00, "I'm"], [14.00, 14.40, "the"], [14.75, 15.00, "one"],
        [15.00, 15.25, "who"], [15.25, 15.50, "wandered"], [15.75, 16.00, "home"],
    ]
    lyrics = (
        "[Verse]\n"
        "hand and said now\n\n"
        "[Chorus]\n"
        "I'm the one who wandered home\n"
        "I'm the one who wandered home\n"
    )
    for lyr_case in (lyrics, lyrics.replace("[Chorus]\n", "")):
        fitted = aligner.align_lyrics_to_abc(abc, lyr_case, heard={"words": heard, "beats": beats, "downbeats": downbeats})
        w_lines = [ln for ln in fitted.splitlines() if ln.startswith("w:")]
        assert len(w_lines) == 3
        verse_bars = [b.strip().split() for b in w_lines[0][2:].split("|")[:-1]]
        chorus1_bars = [b.strip().split() for b in w_lines[1][2:].split("|")[:-1]]
        chorus2_bars = [b.strip().split() for b in w_lines[2][2:].split("|")[:-1]]
        assert verse_bars[0] == ["hand", "and", "said", "now"]
        assert verse_bars[1] == ["_", "_", "_", "_"]
        assert chorus1_bars[0] == ["I'm", "_", "_", "_", "_", "_", "_"]
        assert chorus2_bars[0] == []
        assert chorus2_bars[1] == ["I'm", "_", "_", "_", "_", "_", "_"]


def test_leading_melisma_pullback_does_not_overwrite_unwritten_backing_words():
    """Pullback must not drag an opening word backward across leading notes where Whisper actually heard other words."""
    abc = (
        "X:1\nM:4/4\nL:1/32\nQ:1/4=120\n"
        'V: Vocal clef=treble name="Vocal Melody" snm="Vocal"\n'
        'V: Ins clef=treble name="Ins Melody" snm="Inst."\n'
        "K:D\n"
        "% intro\nV: Vocal\n\"A\"z32|\"A\"z32|\nV: Ins\nA32|A32|\n"
        "% chorus\nV: Vocal\n"
        '"D"f8e4d4"G"c4d4c4B4|"D"A8B8c8d8|\n'
        "V: Ins\nD32|D32|\n"
    )
    beats = [0.5 * i for i in range(20)]
    downbeats = [2.0 * i for i in range(5)]
    heard = [
        [4.0, 4.45, "It's"], [4.5, 4.7, "just"], [4.75, 4.95, "what"], [5.0, 5.2, "you"], [5.25, 5.5, "are"],
        [5.65, 6.25, "You're"], [6.3, 6.8, "calm"], [7.0, 7.4, "now"],
    ]
    lyrics = "[Intro]\n\n[Chorus]\nYou're calm now\n"
    fitted = aligner.align_lyrics_to_abc(abc, lyrics, heard={"words": heard, "beats": beats, "downbeats": downbeats})
    w_line = next(ln for ln in fitted.splitlines() if ln.startswith("w:"))
    bars = [b.strip().split() for b in w_line[2:].split("|")[:-1]]
    assert bars[0][0] == "_" and bars[0][-1] == "You're"


def test_the_words_heard_settle_how_a_take_is_lined_up_with_its_score(monkeypatch):
    """Where singing starts and stops fits a bar out nearly as well as in place; the words themselves do not."""
    from app import jobs, main
    words = "red moon calm sea warm wind soft light".split()
    abc = ("X:1\nM:2/4\nL:1/16\nQ:1/4=60\nV: Vocal\nV: Ins\nK:C\n% verse\nV: Vocal\n"
           "c4d4|e4f4|g4a4|b4c'4|\nV: Ins\nC8|D8|E8|F8|\n")
    lyrics = "[Verse]\nred moon\ncalm sea\nwarm wind\nsoft light\n"
    beats = [float(i) for i in range(20)]
    sung_at = lambda first: [[first + i, first + i + 0.8, w] for i, w in enumerate(words)]
    early, late = [[0.0, 2.0]], [[0.0, -2.0]]
    pick = lambda first, found: aligner.anchors_by_words(abc, lyrics, sung_at(first), beats, None, found)
    assert pick(0, [early, None]) == [[0.0, 0.0]]                 # the default wins, and is said outright
    assert pick(2, [None, early, late]) == late                   # the render opened with a bar more than the score
    assert pick(2, [late, None]) == late
    assert aligner.anchors_by_words(abc, lyrics, sung_at(0)[:3], beats, None, [early, None]) == early       # too few to tell

    take = {"audio_path": "/nowhere/a.flac", "abc": abc, "lyrics": lyrics}
    monkeypatch.setattr(jobs, "words_heard", lambda vocal: {"segments": [{"words": sung_at(0)}]})
    assert main._checked_by_words(take, {"beats": beats}, early) == [[0.0, 0.0]]
    monkeypatch.setattr(jobs, "words_heard", lambda vocal: None)
    assert main._checked_by_words(take, {"beats": beats}, early) == early                # not listened to: as it was


def test_the_words_shown_as_they_are_sung_are_spelled_as_written():
    lyrics = "[Verse]\nLanterns over quiet water,\nEvery window holds a light\n[Chorus]\nBring it home (soon) to me"
    said = ["Lanterns", "over", "what", "water", "every", "window", "holds", "a", "light", "ooh",
            "every", "window", "hold", "a", "light", "Bring", "it", "home", "you"]
    heard = [[float(i), i + 0.8, f" {w}"] for i, w in enumerate(said)]
    shown = aligner.words_as_written(lyrics, heard, [[0, 17.5]])
    assert [w for _, _, w in shown] == ["Lanterns", "over", "quiet", "water,", "Every", "window", "holds", "a", "light", "ooh",
                                        "Every", "window", "holds", "a", "light", "Bring", "it", "home"]      # twice sung, twice known
    assert [w[:2] for w in shown] == [h[:2] for h in heard[:-1]]                 # heard where nothing is sung: left out
    assert aligner.words_as_written("", heard[:2]) == [[0.0, 0.8, "Lanterns"], [1.0, 1.8, "over"]]
    assert aligner.words_as_written(lyrics, []) == []


def test_a_lines_first_word_is_shown_where_the_singing_starts_not_over_the_silence_before_it():
    lyrics = "[Verse]\nLanterns over water\nBring it home"
    heard = [[0.0, 1.0, "Lanterns"], [1.0, 1.6, "over"], [1.6, 2.4, "water"], [2.4, 5.3, "Bring"], [5.3, 5.6, "it"], [5.6, 6.9, "home"], [8.0, 9.5, "oh"]]
    phrases = [[0.6, 2.5], [3.1, 3.15], [5.0, 7.0], [9.0, 9.6]]             # a breath at 3.1
    shown = aligner.words_as_written(lyrics, heard, phrases)
    assert [(w, st) for st, _, w in shown] == [("Lanterns", 0.6), ("over", 1.0), ("water", 1.6), ("Bring", 5.0), ("it", 5.3), ("home", 5.6), ("oh", 9.0)]
    held = [[0.6, 1.0, "Lanterns"], [1.0, 1.6, "over"], [1.6, 5.1, "water"], [5.1, 5.3, "Bring"]]      # a last word drawn out to the next line
    assert [st for st, _, _ in aligner.words_as_written(lyrics, held, phrases)] == [0.6, 1.0, 1.6, 5.1]
    assert [st for st, _, _ in aligner.words_as_written(lyrics, heard)] == [h[0] for h in heard]       # where it sings is not known

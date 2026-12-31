"""The SQLite store: one connection per thread, the schema, numbered migrations,
and the settings table with an in-memory cache."""
from __future__ import annotations

import logging
import sqlite3
import threading
import time
from pathlib import Path

from . import config

log = logging.getLogger("yue2.db")

_local = threading.local()

# Bumped whenever a write is committed, so a value worked out from the database can be kept until the
# database changes (the LoRA picker's learned styles, polled every two seconds, were rebuilt on every poll).
_generation = 0


def generation() -> int:
    """A number that changes whenever anything is written to the database."""
    return _generation


def _changed() -> None:
    global _generation
    _generation += 1


def conn() -> sqlite3.Connection:
    """A connection for this thread, opened once.  Route handlers run on the event
    loop thread or in the threadpool, so each gets its own and none is shared."""
    path = str(config.DB_PATH)
    current = getattr(_local, "conn", None)
    if current is None or getattr(_local, "path", None) != path:
        current = sqlite3.connect(path, timeout=15)
        current.row_factory = sqlite3.Row
        # With the write-ahead log (migrate() turns it on) NORMAL cannot corrupt the database; it only waits for the
        # disk at checkpoints rather than on every commit, which made every write wait for the disk.
        # A power cut can lose the last moments' writes; a crash of the app loses nothing.
        current.execute("PRAGMA synchronous=NORMAL")
        _local.conn = current
        _local.path = path
    return current


from contextlib import contextmanager, suppress


@contextmanager
def transaction():
    """Group multiple statements into a single SQLite commit."""
    c = conn()
    outer = getattr(_local, "in_tx", False)
    _local.in_tx = True
    try:
        yield c
        if not outer:
            c.commit()
            _changed()
    except Exception:
        if not outer:
            c.rollback()
        raise
    finally:
        _local.in_tx = outer


def rows(sql: str, args: tuple | dict = ()) -> list[dict]:
    return [dict(r) for r in conn().execute(sql, args).fetchall()]


def one(sql: str, args: tuple | dict = ()) -> dict | None:
    row = conn().execute(sql, args).fetchone()
    return dict(row) if row is not None else None


def execute(sql: str, args: tuple | dict = ()) -> int:
    c = conn()
    if getattr(_local, "in_tx", False):
        return c.execute(sql, args).rowcount
    with c:
        count = c.execute(sql, args).rowcount
    if count:
        _changed()
    return count


# ---------------------------------------------------------------------- schema
BASE_SCHEMA = """
CREATE TABLE IF NOT EXISTS sources (
    id TEXT PRIMARY KEY,
    title TEXT NOT NULL,
    filename TEXT NOT NULL,
    stored_path TEXT NOT NULL,
    engine_file TEXT,
    sha256 TEXT NOT NULL,
    created_at REAL NOT NULL,
    abc TEXT,
    abc_updated_at REAL,
    transcribe_state TEXT NOT NULL DEFAULT 'none',
    transcribe_error TEXT,
    lyrics TEXT,
    lyrics_state TEXT NOT NULL DEFAULT 'none',
    lyrics_progress REAL NOT NULL DEFAULT 0,
    lyrics_stage TEXT,
    lyrics_error TEXT,
    duration REAL,
    lyrics_method TEXT,
    lyrics_match TEXT,
    corpus_song_id TEXT,
    origin TEXT NOT NULL DEFAULT 'upload',
    instrument INTEGER NOT NULL DEFAULT 0,
    take_id TEXT
);
CREATE TABLE IF NOT EXISTS takes (
    id TEXT PRIMARY KEY,
    kind TEXT NOT NULL DEFAULT 'cover',
    source_id TEXT,
    title TEXT NOT NULL,
    style TEXT NOT NULL,
    lyrics TEXT NOT NULL,
    abc TEXT,
    mode TEXT NOT NULL,
    seed INTEGER NOT NULL,
    checkpoint TEXT NOT NULL,
    max_duration REAL NOT NULL DEFAULT 360,
    status TEXT NOT NULL DEFAULT 'queued',
    stage TEXT,
    prompt_id TEXT,
    audio_path TEXT,
    duration REAL,
    error TEXT,
    favourite INTEGER NOT NULL DEFAULT 0,
    created_at REAL NOT NULL,
    finished_at REAL,
    elapsed REAL,
    auto_render INTEGER NOT NULL DEFAULT 0,
    variety TEXT NOT NULL DEFAULT 'normal',
    harmony INTEGER NOT NULL DEFAULT 0,
    space_id TEXT NOT NULL DEFAULT 'default',
    trashed_from TEXT,
    interpretation TEXT NOT NULL DEFAULT 'standard',
    feel TEXT NOT NULL DEFAULT 'steady',
    realaudio INTEGER NOT NULL DEFAULT 0,
    identity_id TEXT,
    persona_id TEXT,
    voice_id TEXT,
    voice_lora TEXT,
    voice_lora_strength REAL NOT NULL DEFAULT 1.0,
    voice_lora_clip REAL NOT NULL DEFAULT 0.0,
    vocal_check REAL,
    style_lora TEXT,
    style_lora_model REAL NOT NULL DEFAULT 1.0,
    style_lora_clip REAL NOT NULL DEFAULT 1.0,
    loudness REAL,
    sound_seed INTEGER,
    normalise INTEGER NOT NULL DEFAULT 0,
    normalised INTEGER NOT NULL DEFAULT 0,
    weak_dismissed INTEGER NOT NULL DEFAULT 0,
    engine TEXT,
    normalised_to REAL,
    sampler_steps INTEGER DEFAULT 32,
    avoid TEXT,
    target_key TEXT,
    target_bpm INTEGER,
    target_meter TEXT,
    take_note TEXT,
    sampling TEXT,
    recording_ref TEXT,
    max_abc_tokens INTEGER DEFAULT 8192,
    chord_hold_limit INTEGER DEFAULT 8,
    chord_outside_bonus REAL DEFAULT 0.0,
    chord_sections INTEGER,
    follow_structure INTEGER,
    voice_cues INTEGER,
    cap_typed INTEGER,
    opening_seconds REAL,
    brief TEXT,
    note_dismissed INTEGER NOT NULL DEFAULT 0,
    target_lufs REAL,
    fade_out_seconds REAL DEFAULT 3.0,
    fx_chain TEXT,
    parent_id TEXT,
    hook_abc TEXT,
    hook_section TEXT,
    cfg_scale REAL,
    voice_mix TEXT,
    end_fade REAL,
    vocal_harmony TEXT,
    vocal_harmony_from TEXT,
    vocal_harmony_note TEXT,
    refined TEXT,
    karaoke TEXT,
    title_no INTEGER
);
CREATE TABLE IF NOT EXISTS identities (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    trigger_word TEXT NOT NULL,
    description TEXT NOT NULL DEFAULT '',
    voice TEXT NOT NULL DEFAULT '',
    folder TEXT NOT NULL,
    consent INTEGER NOT NULL DEFAULT 0,
    created_at REAL NOT NULL,
    exported_at REAL,
    export_dir TEXT,
    lora TEXT
);
CREATE TABLE IF NOT EXISTS identity_songs (
    id TEXT PRIMARY KEY,
    identity_id TEXT NOT NULL,
    file TEXT NOT NULL,
    title TEXT NOT NULL,
    sha256 TEXT NOT NULL,
    duration REAL,
    bit_rate INTEGER,
    include INTEGER NOT NULL DEFAULT 1,
    flag TEXT,
    stored_path TEXT,
    vocals_state TEXT NOT NULL DEFAULT 'none',
    score_state TEXT NOT NULL DEFAULT 'none',
    lyrics_state TEXT NOT NULL DEFAULT 'none',
    style_state TEXT NOT NULL DEFAULT 'none',
    error TEXT,
    key TEXT,
    tempo INTEGER,
    lyrics TEXT NOT NULL DEFAULT '',
    lyrics_checked INTEGER NOT NULL DEFAULT 0,
    style_hint TEXT,
    position INTEGER NOT NULL DEFAULT 0,
    description TEXT NOT NULL DEFAULT '',
    lyrics_versions TEXT
);
CREATE TABLE IF NOT EXISTS voices (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    tokens_path TEXT,
    source_path TEXT,
    origin_identity TEXT,
    prefix_seconds REAL NOT NULL DEFAULT 48.0,
    head TEXT,
    state TEXT NOT NULL DEFAULT 'ready',
    error TEXT,
    created_at REAL NOT NULL,
    model_path TEXT,
    octave INTEGER NOT NULL DEFAULT 0,
    progress REAL NOT NULL DEFAULT 0,
    level_db REAL NOT NULL DEFAULT 0,
    likeness REAL NOT NULL DEFAULT 0.75,
    backing_db REAL NOT NULL DEFAULT 0,
    vocals_only INTEGER NOT NULL DEFAULT 0,
    room REAL NOT NULL DEFAULT 0.14,
    brightness INTEGER NOT NULL DEFAULT 1,
    protect REAL NOT NULL DEFAULT 0.33,
    dynamics REAL NOT NULL DEFAULT 0.25,
    formant REAL NOT NULL DEFAULT 1.0,
    wet REAL NOT NULL DEFAULT 1.0,
    tail_gate TEXT NOT NULL DEFAULT 'standard',
    rmvpe_thred REAL NOT NULL DEFAULT 0.08,
    f0_floor REAL NOT NULL DEFAULT 75.0,
    f0_method TEXT NOT NULL DEFAULT 'fcpe'
);
CREATE TABLE IF NOT EXISTS voice_recordings (
    id TEXT PRIMARY KEY,
    voice_id TEXT NOT NULL,
    kind TEXT NOT NULL,
    source_id TEXT,
    path TEXT,
    title TEXT,
    vocals_only INTEGER NOT NULL DEFAULT 0,
    seconds REAL,
    created_at REAL NOT NULL
);
CREATE TABLE IF NOT EXISTS spaces (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    created_at REAL NOT NULL
);
CREATE TABLE IF NOT EXISTS settings (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS stem_sets (
    id TEXT PRIMARY KEY,
    take_id TEXT,
    source_id TEXT,
    title TEXT NOT NULL,
    model TEXT NOT NULL,
    wanted TEXT NOT NULL,
    fmt TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'queued',
    stage TEXT,
    progress REAL NOT NULL DEFAULT 0,
    error TEXT,
    folder TEXT,
    created_at REAL NOT NULL,
    finished_at REAL,
    elapsed REAL
);
CREATE TABLE IF NOT EXISTS lora_runs (
    id TEXT PRIMARY KEY,
    identity_id TEXT NOT NULL,
    lora_name TEXT NOT NULL,
    steps INTEGER NOT NULL,
    rank INTEGER NOT NULL,
    state TEXT NOT NULL DEFAULT 'queued',
    stage TEXT,
    progress REAL NOT NULL DEFAULT 0,
    started_at REAL,
    finished_at REAL,
    elapsed REAL,
    error TEXT
);
CREATE TABLE IF NOT EXISTS saved_styles (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    prompt TEXT NOT NULL,
    created_at REAL NOT NULL
);
CREATE TABLE IF NOT EXISTS playlists (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    description TEXT NOT NULL DEFAULT '',
    created_at REAL NOT NULL,
    updated_at REAL NOT NULL,
    is_system INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS playlist_items (
    playlist_id TEXT NOT NULL,
    take_id TEXT NOT NULL,
    position INTEGER NOT NULL DEFAULT 0,
    added_at REAL NOT NULL,
    PRIMARY KEY (playlist_id, take_id)
);
"""

BASE_INDEXES = """
CREATE INDEX IF NOT EXISTS takes_created ON takes(created_at);
CREATE INDEX IF NOT EXISTS takes_source ON takes(source_id);
CREATE INDEX IF NOT EXISTS takes_space ON takes(space_id, created_at);
CREATE INDEX IF NOT EXISTS takes_parent_created ON takes(parent_id, created_at);
CREATE INDEX IF NOT EXISTS stem_sets_take ON stem_sets(take_id);
CREATE INDEX IF NOT EXISTS stem_sets_source ON stem_sets(source_id);
CREATE INDEX IF NOT EXISTS identity_songs_identity ON identity_songs(identity_id, position);
CREATE INDEX IF NOT EXISTS lora_runs_state ON lora_runs(state);
CREATE INDEX IF NOT EXISTS playlist_items_playlist ON playlist_items(playlist_id, position);
CREATE INDEX IF NOT EXISTS playlist_items_take ON playlist_items(take_id);
"""

# Takes of one title are told apart by a number: 1 for the first, 2 for the next one made (or renamed) with that title.
# Kept by the database, since takes are written from a dozen places, and never counted again: a take keeps its number
# when one before it is deleted or moved to another space.
_NUMBER_TAKE = """UPDATE takes SET title_no = 1 + COALESCE((SELECT MAX(title_no) FROM takes WHERE title = NEW.title AND id != NEW.id), 0)
    WHERE id = NEW.id;"""
TITLE_NUMBERS = (
    "CREATE INDEX IF NOT EXISTS takes_title ON takes(title, title_no);",
    f"CREATE TRIGGER IF NOT EXISTS take_numbered AFTER INSERT ON takes BEGIN {_NUMBER_TAKE} END;",
    f"""CREATE TRIGGER IF NOT EXISTS take_renumbered AFTER UPDATE OF title ON takes WHEN NEW.title IS NOT OLD.title
        BEGIN {_NUMBER_TAKE} END;""",
)


def _columns(table: str) -> set[str]:
    return {row["name"] for row in rows(f"PRAGMA table_info({table})")}


def _legacy_takes() -> None:
    """Databases from before numbered migrations.  Older takes tables had a
    mandatory source_id and no kind; songs have no source."""
    cols = _columns("takes")
    if "kind" not in cols:
        log.info("migrating takes: adding kind and auto_render, allowing a null source")
        c = conn()
        c.executescript(
            """
            ALTER TABLE takes RENAME TO takes_old;
            """
            + BASE_SCHEMA
            + """
            INSERT INTO takes (id, kind, source_id, title, style, lyrics, abc, mode, seed, checkpoint,
                               max_duration, status, stage, prompt_id, audio_path, duration, error,
                               favourite, created_at, finished_at, elapsed, auto_render)
                SELECT id, 'cover', source_id, title, style, lyrics, abc, mode, seed, checkpoint,
                       max_duration, status, stage, prompt_id, audio_path, duration, error,
                       favourite, created_at, finished_at, elapsed, 0
                FROM takes_old;
            DROP TABLE takes_old;
            """
        )
        cols = _columns("takes")
    if "variety" not in cols:
        log.info("migrating takes: adding variety")
        execute("ALTER TABLE takes ADD COLUMN variety TEXT NOT NULL DEFAULT 'normal'")


def _harmony() -> None:
    if "harmony" not in _columns("takes"):
        execute("ALTER TABLE takes ADD COLUMN harmony INTEGER NOT NULL DEFAULT 0")


DEFAULT_SPACE = "default"
TRASH_SPACE = "trash"
JAM_SPACE = "__jam__"


def _spaces() -> None:
    """Spaces hold takes.  Every take starts in Default, which cannot be deleted."""
    conn().executescript(BASE_SCHEMA)
    if "space_id" not in _columns("takes"):
        execute("ALTER TABLE takes ADD COLUMN space_id TEXT NOT NULL DEFAULT 'default'")
    execute("INSERT OR IGNORE INTO spaces(id, name, created_at) VALUES(?, 'Default', 0)", (DEFAULT_SPACE,))
    execute("CREATE INDEX IF NOT EXISTS takes_space ON takes(space_id, created_at)")


def _interpretation() -> None:
    if "interpretation" not in _columns("takes"):
        execute("ALTER TABLE takes ADD COLUMN interpretation TEXT NOT NULL DEFAULT 'standard'")


def _feel() -> None:
    if "feel" not in _columns("takes"):
        execute("ALTER TABLE takes ADD COLUMN feel TEXT NOT NULL DEFAULT 'steady'")


def _realaudio() -> None:
    if "realaudio" not in _columns("takes"):
        execute("ALTER TABLE takes ADD COLUMN realaudio INTEGER NOT NULL DEFAULT 0")


def _personas() -> None:
    conn().executescript(BASE_SCHEMA)
    tbls = {row["name"] for row in rows("SELECT name FROM sqlite_master WHERE type='table'")}
    if "persona_songs" in tbls:
        execute("CREATE INDEX IF NOT EXISTS persona_songs_persona ON persona_songs(persona_id, position)")
    if "identity_songs" in tbls:
        execute("CREATE INDEX IF NOT EXISTS identity_songs_identity ON identity_songs(identity_id, position)")


def _persona_song_description() -> None:
    tbls = {row["name"] for row in rows("SELECT name FROM sqlite_master WHERE type='table'")}
    for tbl in ("identity_songs", "persona_songs"):
        if tbl in tbls and "description" not in _columns(tbl):
            execute(f"ALTER TABLE {tbl} ADD COLUMN description TEXT NOT NULL DEFAULT ''")


def _persona_loras() -> None:
    tbls = {row["name"] for row in rows("SELECT name FROM sqlite_master WHERE type='table'")}
    for tbl in ("identities", "personas"):
        if tbl in tbls and "lora" not in _columns(tbl):
            execute(f"ALTER TABLE {tbl} ADD COLUMN lora TEXT")
    if "persona_id" not in _columns("takes"):
        execute("ALTER TABLE takes ADD COLUMN persona_id TEXT")
    if "identity_id" not in _columns("takes"):
        execute("ALTER TABLE takes ADD COLUMN identity_id TEXT")
    if "voice_lora" not in _columns("takes"):
        execute("ALTER TABLE takes ADD COLUMN voice_lora TEXT")
    if "voice_lora_strength" not in _columns("takes"):
        execute("ALTER TABLE takes ADD COLUMN voice_lora_strength REAL NOT NULL DEFAULT 1.0")


def _identities() -> None:
    tbls = {row["name"] for row in rows("SELECT name FROM sqlite_master WHERE type='table'")}
    if "personas" in tbls and "identities" not in tbls:
        execute("ALTER TABLE personas RENAME TO identities")
    elif "identities" not in tbls:
        conn().executescript(BASE_SCHEMA)

    if "persona_songs" in tbls and "identity_songs" not in tbls:
        execute("ALTER TABLE persona_songs RENAME TO identity_songs")
    elif "identity_songs" not in tbls:
        conn().executescript(BASE_SCHEMA)

    id_cols = _columns("identity_songs")
    if "persona_id" in id_cols and "identity_id" not in id_cols:
        execute("ALTER TABLE identity_songs RENAME COLUMN persona_id TO identity_id")

    take_cols = _columns("takes")
    if "identity_id" not in take_cols:
        execute("ALTER TABLE takes ADD COLUMN identity_id TEXT")
        if "persona_id" in take_cols:
            execute("UPDATE takes SET identity_id = persona_id WHERE identity_id IS NULL AND persona_id IS NOT NULL")
    if "persona_id" not in take_cols:
        execute("ALTER TABLE takes ADD COLUMN persona_id TEXT")

    execute("CREATE INDEX IF NOT EXISTS identity_songs_identity ON identity_songs(identity_id, position)")

    views = {row["name"] for row in rows("SELECT name FROM sqlite_master WHERE type='view'")}
    tbls_now = {row["name"] for row in rows("SELECT name FROM sqlite_master WHERE type='table'")}
    if "personas" not in tbls_now and "personas" not in views:
        conn().execute("CREATE VIEW personas AS SELECT * FROM identities")
    if "persona_songs" not in tbls_now and "persona_songs" not in views:
        conn().execute("CREATE VIEW persona_songs AS SELECT id, identity_id AS persona_id, identity_id, file, title, sha256, duration, bit_rate, include, flag, stored_path, vocals_state, score_state, lyrics_state, style_state, error, key, tempo, lyrics, lyrics_checked, style_hint, position, description FROM identity_songs")


def _indexes() -> None:
    conn().executescript(
        """
        CREATE INDEX IF NOT EXISTS takes_created ON takes(created_at);
        CREATE INDEX IF NOT EXISTS takes_source ON takes(source_id);
        CREATE INDEX IF NOT EXISTS stem_sets_take ON stem_sets(take_id);
        CREATE INDEX IF NOT EXISTS stem_sets_source ON stem_sets(source_id);
        """
    )


# Each entry brings the database from its position in the list to the next version.
# Append only.  A migration must be safe on a database that is already partly there.
def _vocal_check() -> None:
    """An instrumental keeps what a check of its finished audio found: the share
    of it that carries singing, or NULL while nothing has looked."""
    if "vocal_check" not in _columns("takes"):
        execute("ALTER TABLE takes ADD COLUMN vocal_check REAL")


def _style_lora() -> None:
    """A take keeps the style LoRA it was rendered through and both of its
    strengths, so the card can name it and Again can reproduce it."""
    columns = _columns("takes")
    if "style_lora" not in columns:
        execute("ALTER TABLE takes ADD COLUMN style_lora TEXT")
    if "style_lora_model" not in columns:
        execute("ALTER TABLE takes ADD COLUMN style_lora_model REAL NOT NULL DEFAULT 1.0")
    if "style_lora_clip" not in columns:
        execute("ALTER TABLE takes ADD COLUMN style_lora_clip REAL NOT NULL DEFAULT 1.0")


def _voice_lora_clip() -> None:
    """An Identity's LoRA usually holds a planner half as well as a voice, and
    the app has always applied it model-side only.  This keeps a strength for
    the other half.  It defaults to 0, which is exactly what every take made
    before this was rendered with."""
    if "voice_lora_clip" not in _columns("takes"):
        execute("ALTER TABLE takes ADD COLUMN voice_lora_clip REAL NOT NULL DEFAULT 0.0")


def _lora_runs() -> None:
    """A LoRA being trained from a corpus.  One runs at a time: it holds the GPU for
    the better part of an hour, so the app refuses to start anything else that needs
    the card while it does."""
    execute(
        """CREATE TABLE IF NOT EXISTS lora_runs (
               id TEXT PRIMARY KEY,
               identity_id TEXT NOT NULL,
               lora_name TEXT NOT NULL,
               steps INTEGER NOT NULL,
               rank INTEGER NOT NULL,
               state TEXT NOT NULL DEFAULT 'queued',
               stage TEXT,
               progress REAL NOT NULL DEFAULT 0,
               started_at REAL,
               finished_at REAL,
               elapsed REAL,
               error TEXT
           )"""
    )
    execute("CREATE INDEX IF NOT EXISTS lora_runs_state ON lora_runs(state)")


def _lyrics_method() -> None:
    """Which method heard a recording's lyrics: Whisper on this machine, or an
    external LLM listening with Whisper keeping the time.  Recorded because the
    LLM route falls back to Whisper when the model will not take audio, and the
    words alone do not say which happened."""
    if "lyrics_method" not in _columns("sources"):
        execute("ALTER TABLE sources ADD COLUMN lyrics_method TEXT")


def _source_duration() -> None:
    """How long a recording is, so a score transcribed from it can be checked
    against it: a plan whose tempo is wrong describes more music than the
    recording holds, and the cover then plays at that tempo."""
    if "duration" not in _columns("sources"):
        execute("ALTER TABLE sources ADD COLUMN duration REAL")


def _cover_lyrics() -> None:
    """A recording keeps the lyrics heard in it, the way it already keeps the
    score transcribed from it: written once, then reused."""
    columns = _columns("sources")
    for name, spec in (("lyrics", "TEXT"), ("lyrics_state", "TEXT NOT NULL DEFAULT 'none'"),
                       ("lyrics_progress", "REAL NOT NULL DEFAULT 0"), ("lyrics_stage", "TEXT"),
                       ("lyrics_error", "TEXT")):
        if name not in columns:
            execute(f"ALTER TABLE sources ADD COLUMN {name} {spec}")


def _lyrics_versions() -> None:
    """A corpus song keeps which versions of its words were heard (Whisper's, and the external
    model's) and which is in use, as JSON."""
    if "lyrics_versions" not in _columns("identity_songs"):
        execute("ALTER TABLE identity_songs ADD COLUMN lyrics_versions TEXT")


def _loudness() -> None:
    """A finished take keeps how loud it came out, in dB.  A render that loses its
    footing comes out quiet all the way through, thin and noisy, so a take far
    below the rest is flagged as probably spoiled."""
    if "loudness" not in _columns("takes"):
        execute("ALTER TABLE takes ADD COLUMN loudness REAL")


def _sound_seed() -> None:
    """A take can draw its sound from a seed of its own.  NULL means the take's own seed.
    Tried as "new voice, same notes" and found to change the voice very little: the
    voice is in what the note stage writes.  Kept so takes made that way still render
    as they were made."""
    if "sound_seed" not in _columns("takes"):
        execute("ALTER TABLE takes ADD COLUMN sound_seed INTEGER")


def _normalised() -> None:
    """A take can be brought up to the usual loudness.  normalise is asked for when the
    take is made, from the form; normalised says it was done, since the rendered file
    is kept beside the louder one."""
    if "normalise" not in _columns("takes"):
        execute("ALTER TABLE takes ADD COLUMN normalise INTEGER NOT NULL DEFAULT 0")
    if "normalised" not in _columns("takes"):
        execute("ALTER TABLE takes ADD COLUMN normalised INTEGER NOT NULL DEFAULT 0")


def _rendered_level() -> None:
    """A take's recorded level is the one it was rendered at.  Takes normalised before
    that was so had theirs replaced by the louder level; they are read again, from the
    file kept beside them, when the app starts."""
    execute("UPDATE takes SET loudness = NULL WHERE normalised = 1")


def _weak_dismissed() -> None:
    """A normalised take that was weak as rendered says so, and some of those sound
    fine.  Once listened to, the note can be dismissed; a new render brings it back."""
    if "weak_dismissed" not in _columns("takes"):
        execute("ALTER TABLE takes ADD COLUMN weak_dismissed INTEGER NOT NULL DEFAULT 0")


def _engine() -> None:
    """Which engine rendered a take: comfyui or yue2cpp, written when a render lands (0.0.53).  Takes
    rendered before that have none.  First added on a branch that tried another engine beside ComfyUI,
    which is why it sits at this place in the numbering."""
    if "engine" not in _columns("takes"):
        execute("ALTER TABLE takes ADD COLUMN engine TEXT")


def _normalised_to() -> None:
    """The loudness a take was normalised to, since Settings can choose it.  Empty for
    takes normalised before, which were all brought to -14 LUFS."""
    if "normalised_to" not in _columns("takes"):
        execute("ALTER TABLE takes ADD COLUMN normalised_to REAL")


def _source_corpus_song() -> None:
    """The corpus song a recording was made from, so the cover picker can say so
    whether its file was linked or had to be copied."""
    if "corpus_song_id" not in _columns("sources"):
        execute("ALTER TABLE sources ADD COLUMN corpus_song_id TEXT")


def _source_origin() -> None:
    """Categorisation for sources: 'upload' (default) or 'recording' for microphone/instrument takes."""
    if "origin" not in _columns("sources"):
        execute("ALTER TABLE sources ADD COLUMN origin TEXT NOT NULL DEFAULT 'upload'")


def _end_fade() -> None:
    """A fade over a take's last seconds, chosen in the player: heard as it plays and written into a file only when the
    take is saved.  Empty for none."""
    if "end_fade" not in _columns("takes"):
        execute("ALTER TABLE takes ADD COLUMN end_fade REAL")


def _vocal_harmony() -> None:
    """Vocal harmony (vocalharmony.py): what was asked for (the sections or kinds of section, their voices, levels and
    places), the take a harmony take was made from, and what could not be done as asked (vocal_harmony_note: a
    harmony asked for before the render, on a section the plan did not write, say)."""
    cols = _columns("takes")
    if "vocal_harmony_note" not in cols:
        execute("ALTER TABLE takes ADD COLUMN vocal_harmony_note TEXT")
    if "vocal_harmony" not in cols:
        execute("ALTER TABLE takes ADD COLUMN vocal_harmony TEXT")
    if "vocal_harmony_from" not in cols:
        execute("ALTER TABLE takes ADD COLUMN vocal_harmony_from TEXT")


def _source_take() -> None:
    """The take a recording was made from (Use as a recording), so the take can say it has one and the picker can
    list such recordings together."""
    if "take_id" not in _columns("sources"):
        execute("ALTER TABLE sources ADD COLUMN take_id TEXT")


def _hook() -> None:
    """A song made from a recorded tune keeps the tune it holds in its sections, so it is held again
    when the plan is written again: the tune's header and bars, and the section it fills."""
    cols = _columns("takes")
    if "hook_abc" not in cols:
        execute("ALTER TABLE takes ADD COLUMN hook_abc TEXT")
    if "hook_section" not in cols:
        execute("ALTER TABLE takes ADD COLUMN hook_section TEXT")


def _source_instrument() -> None:
    """A recording played on an instrument rather than sung or hummed: it has no words to hear,
    and a song made from it needs words of its own."""
    if "instrument" not in _columns("sources"):
        execute("ALTER TABLE sources ADD COLUMN instrument INTEGER NOT NULL DEFAULT 0")


def _advanced_take_settings() -> None:
    """Per-take generation and mix parameters (steps, avoid, key, bpm, token cap,
    harmony limits, target loudness, outro fade)."""
    cols = _columns("takes")
    if "sampler_steps" not in cols:
        execute("ALTER TABLE takes ADD COLUMN sampler_steps INTEGER DEFAULT 32")
    if "avoid" not in cols:
        execute("ALTER TABLE takes ADD COLUMN avoid TEXT")
    if "target_key" not in cols:
        execute("ALTER TABLE takes ADD COLUMN target_key TEXT")
    if "target_bpm" not in cols:
        execute("ALTER TABLE takes ADD COLUMN target_bpm INTEGER")
    if "max_abc_tokens" not in cols:
        execute("ALTER TABLE takes ADD COLUMN max_abc_tokens INTEGER DEFAULT 8192")
    if "chord_hold_limit" not in cols:
        execute("ALTER TABLE takes ADD COLUMN chord_hold_limit INTEGER DEFAULT 8")
    if "chord_outside_bonus" not in cols:
        execute("ALTER TABLE takes ADD COLUMN chord_outside_bonus REAL DEFAULT 0.0")
    if "target_lufs" not in cols:
        execute("ALTER TABLE takes ADD COLUMN target_lufs REAL")
    if "fade_out_seconds" not in cols:
        execute("ALTER TABLE takes ADD COLUMN fade_out_seconds REAL DEFAULT 3.0")


def _chord_sections() -> None:
    """Whether a section may open on the chords of the one before: null follows the Harmony step."""
    if "chord_sections" not in _columns("takes"):
        execute("ALTER TABLE takes ADD COLUMN chord_sections INTEGER")


def _follow_structure() -> None:
    """Whether a plan must follow the lyrics' structure exactly (null and 0: no)."""
    if "follow_structure" not in _columns("takes"):
        execute("ALTER TABLE takes ADD COLUMN follow_structure INTEGER")


def _brief() -> None:
    """What a song was said to be about when its lyrics were written, so Write lyrics can show it again."""
    if "brief" not in _columns("takes"):
        execute("ALTER TABLE takes ADD COLUMN brief TEXT")


def _cap_dismissed() -> None:
    """The note that a take ran to the length cap can be dismissed, as the weak-render note can (named `note_dismissed` from the next step)."""
    cols = _columns("takes")
    if "cap_dismissed" not in cols and "note_dismissed" not in cols:
        execute("ALTER TABLE takes ADD COLUMN cap_dismissed INTEGER NOT NULL DEFAULT 0")


def _note_dismissed() -> None:
    """One flag for the end-of-render notes on a card (ran to the cap, stopped before the last section)."""
    cols = _columns("takes")
    if "cap_dismissed" in cols and "note_dismissed" not in cols:
        execute("ALTER TABLE takes RENAME COLUMN cap_dismissed TO note_dismissed")


def _voice_cues() -> None:
    """Whether a take's score keeps to the voices its lyrics cue (null and 0: no)."""
    if "voice_cues" not in _columns("takes"):
        execute("ALTER TABLE takes ADD COLUMN voice_cues INTEGER")


def _cap_typed() -> None:
    """Whether a take's length cap was set by hand (null and 0: no, so it may rise to fit its plan)."""
    if "cap_typed" not in _columns("takes"):
        execute("ALTER TABLE takes ADD COLUMN cap_typed INTEGER")


def _opening_seconds() -> None:
    """The length of the Jam pass a take is the whole of, which it is to begin as (null: of none)."""
    if "opening_seconds" not in _columns("takes"):
        execute("ALTER TABLE takes ADD COLUMN opening_seconds REAL")


def _title_numbers() -> None:
    """A number for each take of a title (TITLE_NUMBERS), the ones already made counted in the order they were made."""
    if "title_no" not in _columns("takes"):
        execute("ALTER TABLE takes ADD COLUMN title_no INTEGER")
    count: dict[str, int] = {}
    for row in rows("SELECT id, title FROM takes ORDER BY created_at, id"):
        count[row["title"]] = count.get(row["title"], 0) + 1
        execute("UPDATE takes SET title_no = ? WHERE id = ?", (count[row["title"]], row["id"]))
    for statement in TITLE_NUMBERS:
        execute(statement)


def _parent_id() -> None:
    """The take a take was made from and is kept inside (null: a take of its own)."""
    if "parent_id" not in _columns("takes"):
        execute("ALTER TABLE takes ADD COLUMN parent_id TEXT")
    execute("CREATE INDEX IF NOT EXISTS takes_parent ON takes(parent_id)")


def _saved_styles() -> None:
    """Styles a user wrote and kept, to choose again from the style menu."""
    execute("""CREATE TABLE IF NOT EXISTS saved_styles (
        id TEXT PRIMARY KEY, name TEXT NOT NULL, prompt TEXT NOT NULL, created_at REAL NOT NULL)""")


def _playlists() -> None:
    """Playlists of takes, including the system Liked playlist populated from starred takes."""
    execute("""CREATE TABLE IF NOT EXISTS playlists (
        id TEXT PRIMARY KEY,
        name TEXT NOT NULL,
        description TEXT NOT NULL DEFAULT '',
        created_at REAL NOT NULL,
        updated_at REAL NOT NULL,
        is_system INTEGER NOT NULL DEFAULT 0
    )""")
    execute("""CREATE TABLE IF NOT EXISTS playlist_items (
        playlist_id TEXT NOT NULL,
        take_id TEXT NOT NULL,
        position INTEGER NOT NULL DEFAULT 0,
        added_at REAL NOT NULL,
        PRIMARY KEY (playlist_id, take_id)
    )""")
    execute("CREATE INDEX IF NOT EXISTS playlist_items_playlist ON playlist_items(playlist_id, position)")
    execute("CREATE INDEX IF NOT EXISTS playlist_items_take ON playlist_items(take_id)")
    now = time.time()
    execute("""INSERT OR IGNORE INTO playlists (id, name, description, created_at, updated_at, is_system)
               VALUES ('liked', 'Liked', 'Songs you have starred', ?, ?, 1)""", (now, now))
    execute("""INSERT OR IGNORE INTO playlist_items (playlist_id, take_id, position, added_at)
               SELECT 'liked', id, 0, created_at FROM takes WHERE favourite = 1""")


def _take_fx_chain() -> None:
    """Mastering rack / FX chain settings attached to a take."""
    cols = _columns("takes")
    if "fx_chain" not in cols:
        execute("ALTER TABLE takes ADD COLUMN fx_chain TEXT")



def _voices() -> None:
    """A voice: one person's recordings tokenised into a semantic token stream, applied at render as a prefix.

    Named voices, not personas: this database used to call a corpus a persona, and that name now means the
    songs-to-LoRA route.  A voice is the other route -- the tokens themselves, with no training.
    """
    execute("""CREATE TABLE IF NOT EXISTS voices (
        id TEXT PRIMARY KEY,
        name TEXT NOT NULL,
        tokens_path TEXT,
        source_path TEXT,
        origin_identity TEXT,
        prefix_seconds REAL NOT NULL DEFAULT 48.0,
        head TEXT,
        state TEXT NOT NULL DEFAULT 'ready',
        error TEXT,
        created_at REAL NOT NULL
    )""")
    if "voice_id" not in _columns("takes"):
        execute("ALTER TABLE takes ADD COLUMN voice_id TEXT")
    if "origin_identity" not in _columns("voices"):
        execute("ALTER TABLE voices ADD COLUMN origin_identity TEXT")


def _voices_trained() -> None:
    """Recorded voices became trained voice models (RVC): a model file, an octave and training progress.

    A voice made for the token route has no model: it is marked failed, and Regenerate trains it.
    """
    have = _columns("voices")
    for column, kind in (("model_path", "TEXT"), ("octave", "INTEGER NOT NULL DEFAULT 0"),
                         ("progress", "REAL NOT NULL DEFAULT 0")):
        if column not in have:
            execute(f"ALTER TABLE voices ADD COLUMN {column} {kind}")
    execute("UPDATE voices SET state = 'failed', error = 'made before voices were trained: Regenerate trains it' "
            "WHERE model_path IS NULL AND state != 'training'")


def _voice_level() -> None:
    """A recorded voice's vocal level in the mix, in dB over the rendered vocal's (set in the editor)."""
    if "level_db" not in _columns("voices"):
        execute("ALTER TABLE voices ADD COLUMN level_db REAL NOT NULL DEFAULT 0")


def _voice_likeness() -> None:
    """How closely a recorded voice keeps to its singer's own sounds (RVC's index rate), set on the Voices page."""
    if "likeness" not in _columns("voices"):
        execute("ALTER TABLE voices ADD COLUMN likeness REAL NOT NULL DEFAULT 0.75")


def _voice_backing() -> None:
    """The backing's level under a recorded voice, in dB, set on the Voices page."""
    if "backing_db" not in _columns("voices"):
        execute("ALTER TABLE voices ADD COLUMN backing_db REAL NOT NULL DEFAULT 0")


def _voice_sound() -> None:
    """A recorded voice's finishing, set on the Voices page: the room under its converted vocal, whether its upper
    range is lifted, how far breaths and consonants are protected (RVC's protect), and whose loudness contour it
    follows (RVC's RMS mix rate)."""
    have = _columns("voices")
    for column, kind in (("room", "REAL NOT NULL DEFAULT 0.14"), ("brightness", "INTEGER NOT NULL DEFAULT 1"),
                         ("protect", "REAL NOT NULL DEFAULT 0.33"), ("dynamics", "REAL NOT NULL DEFAULT 0.25")):
        if column not in have:
            execute(f"ALTER TABLE voices ADD COLUMN {column} {kind}")


def _voice_formant_wet() -> None:
    """A recorded voice's formant shift (below 1 deeper, above 1 brighter) and how much of the vocal it sings, the rest
    being the rendered vocal it was made from: 1.0 each, as every voice sounded before."""
    have = _columns("voices")
    for column in ("formant", "wet"):
        if column not in have:
            execute(f"ALTER TABLE voices ADD COLUMN {column} REAL NOT NULL DEFAULT 1.0")


def _take_list_index() -> None:
    """The library lists takes that are not inside another, newest first.  With the take's parent and its time in
    one index that is read in order and stops at the page's last card; with the parent alone, every such take was
    read and sorted, scores and all, on each poll of a library spanning every space."""
    execute("CREATE INDEX IF NOT EXISTS takes_parent_created ON takes(parent_id, created_at)")
    execute("DROP INDEX IF EXISTS takes_parent")


def _voice_cleanup() -> None:
    """Per-voice phrase-end tail gate, RMVPE voicing threshold, and lowest sung pitch floor."""
    have = _columns("voices")
    for column, spec in (
        ("tail_gate", "TEXT NOT NULL DEFAULT 'standard'"),
        ("rmvpe_thred", "REAL NOT NULL DEFAULT 0.08"),
        ("f0_floor", "REAL NOT NULL DEFAULT 75.0"),
    ):
        if column not in have:
            execute(f"ALTER TABLE voices ADD COLUMN {column} {spec}")


def _take_voice_mix() -> None:
    """A take's own octave, levels and likeness for its recorded voice, as JSON over the voice's defaults."""
    if "voice_mix" not in _columns("takes"):
        execute("ALTER TABLE takes ADD COLUMN voice_mix TEXT")


def _voice_vocals_only() -> None:
    """A recorded voice whose recordings are vocals alone: trained without separating them first."""
    if "vocals_only" not in _columns("voices"):
        execute("ALTER TABLE voices ADD COLUMN vocals_only INTEGER NOT NULL DEFAULT 0")


def _voice_recordings() -> None:
    """A voice trained on recordings holds several: made with the recorder, uploaded (both in its own folder), or a
    library recording, referenced by id.  A voice made from one uploaded recording keeps it as its first."""
    execute("""CREATE TABLE IF NOT EXISTS voice_recordings (
    id TEXT PRIMARY KEY,
    voice_id TEXT NOT NULL,
    kind TEXT NOT NULL,
    source_id TEXT,
    path TEXT,
    title TEXT,
    vocals_only INTEGER NOT NULL DEFAULT 0,
    seconds REAL,
    created_at REAL NOT NULL
);""")
    for row in rows("SELECT id, source_path, vocals_only, created_at FROM voices "
                    "WHERE source_path IS NOT NULL AND origin_identity IS NULL"):
        execute("INSERT INTO voice_recordings (id, voice_id, kind, path, title, vocals_only, created_at) "
                "VALUES (?, ?, 'uploaded', ?, ?, ?, ?)",
                (row["id"] + "r0", row["id"], row["source_path"], Path(row["source_path"]).name, row["vocals_only"],
                 row["created_at"]))


def _cfg_scale() -> None:
    """The music stage's guidance towards the style and words, set in Advanced; NULL is the engine's own."""
    if "cfg_scale" not in _columns("takes"):
        execute("ALTER TABLE takes ADD COLUMN cfg_scale REAL")

def _target_meter() -> None:
    """A time signature the plan is held to (Advanced → Time): the score opens with that M: line.  NULL is Auto."""
    if "target_meter" not in _columns("takes"):
        execute("ALTER TABLE takes ADD COLUMN target_meter TEXT")


def _take_note() -> None:
    """A note the person keeps on a take, in their own words (#71): what it is for, what to keep or cut."""
    if "take_note" not in _columns("takes"):
        execute("ALTER TABLE takes ADD COLUMN take_note TEXT")


def _sampling() -> None:
    """Sampling values set by hand (Advanced → Sampling, #72), as JSON: {"plan": {...}, "render": {...}}.  NULL
    follows Plan variety and the Interpretation, as every take before it did."""
    if "sampling" not in _columns("takes"):
        execute("ALTER TABLE takes ADD COLUMN sampling TEXT")


def _recording_ref() -> None:
    """The recording a take imported without it names (#60), as JSON (title, file, duration, sha256), so the take
    can be linked to it when it is imported later.  NULL once linked, and for every take made here."""
    if "recording_ref" not in _columns("takes"):
        execute("ALTER TABLE takes ADD COLUMN recording_ref TEXT")


def _keep_the_look() -> None:
    """Studio with the Studio Slate style became the default look; a library from before keeps its theme, Dark,
    unless one was chosen, and takes the Studio Slate style with it (the user's call: Classic is there to choose in
    Settings).  A new database never runs this: it starts at the latest version, and so with the new default."""
    execute("INSERT OR IGNORE INTO settings(key, value) VALUES('appearance.theme', 'dark')")


def _slate_for_all() -> None:
    """The Classic style an earlier build of migration 54 kept for an updated library goes: every library takes the
    Studio Slate style.  No release ever offered Classic before this, so it was never a choice anyone made."""
    execute("DELETE FROM settings WHERE key = 'appearance.ui_style' AND value = 'default'")

def _trash_space() -> None:
    """Built-in Trash space for deleted takes and deleted spaces' takes, plus trashed_from for Restore."""
    if "trashed_from" not in _columns("takes"):
        execute("ALTER TABLE takes ADD COLUMN trashed_from TEXT")
    clashes = rows("SELECT id, name FROM spaces WHERE lower(name) = 'trash' AND id != ?", (TRASH_SPACE,))
    for row in clashes:
        candidate = "Trash (space)"
        n = 2
        while one("SELECT 1 FROM spaces WHERE lower(name) = lower(?) AND id != ?", (candidate, row["id"])):
            candidate = f"Trash (space {n})"
            n += 1
        execute("UPDATE spaces SET name = ? WHERE id = ?", (candidate, row["id"]))
    execute("INSERT OR IGNORE INTO spaces(id, name, created_at) VALUES(?, 'Trash', 0)", (TRASH_SPACE,))


def _refined() -> None:
    """A take's Refine settings, as JSON strengths, once they have been chosen (its mastering is kept in fx_chain the
    same way).  NULL when none were, or every fix is off; a take kept from Refine starts with none."""
    if "refined" not in _columns("takes"):
        execute("ALTER TABLE takes ADD COLUMN refined TEXT")


def _lyrics_match() -> None:
    """Matched studio track metadata when lyrics came from an external lookup such as LRCLIB,
    stored as JSON (source, artist, title).  NULL when lyrics came from Whisper or another source."""
    if "lyrics_match" not in _columns("sources"):
        execute("ALTER TABLE sources ADD COLUMN lyrics_match TEXT")


def _karaoke() -> None:
    """Karaoke backing guide mode on a cover take (chorus_lift, beat_1, half_bar, full), or NULL
    for a normal sung cover.  The take keeps its lyrics and aligned vocal score for the piano roll."""
    if "karaoke" not in _columns("takes"):
        execute("ALTER TABLE takes ADD COLUMN karaoke TEXT")


def _voice_f0_method() -> None:
    """Per-voice F0 pitch tracker for Applio inference and audition (fcpe or rmvpe)."""
    if "f0_method" not in _columns("voices"):
        execute("ALTER TABLE voices ADD COLUMN f0_method TEXT NOT NULL DEFAULT 'fcpe'")


MIGRATIONS = [
    lambda: (conn().executescript(BASE_SCHEMA), _legacy_takes()),   # -> 1
    _indexes,                                                        # -> 2
    _harmony,                                                        # -> 3
    _spaces,                                                         # -> 4
    _interpretation,                                                 # -> 5
    _feel,                                                           # -> 6
    _realaudio,                                                      # -> 7
    _personas,                                                       # -> 8
    _persona_song_description,                                       # -> 9
    _persona_loras,                                                  # -> 10
    _identities,                                                     # -> 11
    _vocal_check,                                                    # -> 12
    _style_lora,                                                     # -> 13
    _voice_lora_clip,                                                # -> 14
    _cover_lyrics,                                                   # -> 15
    _source_duration,                                                # -> 16
    _lora_runs,                                                      # -> 17
    _lyrics_method,                                                  # -> 18
    _loudness,                                                       # -> 19
    _sound_seed,                                                     # -> 20
    _normalised,                                                     # -> 21
    _rendered_level,                                                 # -> 22
    _weak_dismissed,                                                 # -> 23
    _engine,                                                         # -> 24
    _normalised_to,                                                  # -> 25
    _source_corpus_song,                                             # -> 26
    _lyrics_versions,                                                # -> 27
    _advanced_take_settings,                                         # -> 28
    _chord_sections,                                                 # -> 29
    _follow_structure,                                               # -> 30
    _brief,                                                          # -> 31
    _cap_dismissed,                                                  # -> 32
    _note_dismissed,                                                 # -> 33
    _take_fx_chain,                                                  # -> 34
    _voice_cues,                                                     # -> 35
    _cap_typed,                                                      # -> 36
    _parent_id,                                                      # -> 37
    _saved_styles,                                                   # -> 38
    _playlists,                                                      # -> 39
    _source_origin,                                                  # -> 40
    _hook,                                                           # -> 41
    _source_instrument,                                              # -> 42
    _cfg_scale,                                                      # -> 43
    _voices,                                                         # -> 44
    _voices_trained,                                                 # -> 45
    _voice_level,                                                    # -> 46
    _voice_likeness,                                                 # -> 47
    _voice_backing,                                                  # -> 48
    _take_voice_mix,                                                 # -> 49
    _voice_vocals_only,                                              # -> 50
    _voice_recordings,                                               # -> 51
    _voice_sound,                                                    # -> 52
    _voice_formant_wet,                                              # -> 53
    _keep_the_look,                                                  # -> 54
    _target_meter,                                                   # -> 55
    _take_note,                                                      # -> 56
    _sampling,                                                       # -> 57
    _recording_ref,                                                  # -> 58
    _slate_for_all,                                                  # -> 59
    _trash_space,                                                    # -> 60
    _voice_cleanup,                                                  # -> 61
    _take_list_index,                                                # -> 62
    _source_take,                                                    # -> 63
    _end_fade,                                                       # -> 64
    _vocal_harmony,                                                  # -> 65
    _refined,                                                        # -> 66
    _lyrics_match,                                                   # -> 67
    _karaoke,                                                        # -> 68
    _voice_f0_method,                                                # -> 69
    _opening_seconds,                                                # -> 70
    _title_numbers,                                                  # -> 71
]


def migrate() -> None:
    """Create or bring the database up to date.  Safe to run on every start."""
    Path(config.DB_PATH).parent.mkdir(parents=True, exist_ok=True)
    c = conn()
    c.execute("PRAGMA journal_mode=WAL")
    version = c.execute("PRAGMA user_version").fetchone()[0]
    if version == 0 and c.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='takes'").fetchone() is None:
        c.executescript(
            BASE_SCHEMA
            + BASE_INDEXES
            + "\n".join(TITLE_NUMBERS)
            + f"""
            CREATE VIEW IF NOT EXISTS personas AS SELECT * FROM identities;
            CREATE VIEW IF NOT EXISTS persona_songs AS SELECT id, identity_id AS persona_id, identity_id, file, title, sha256, duration, bit_rate, include, flag, stored_path, vocals_state, score_state, lyrics_state, style_state, error, key, tempo, lyrics, lyrics_checked, style_hint, position, description FROM identity_songs;
            INSERT OR IGNORE INTO spaces(id, name, created_at) VALUES('{DEFAULT_SPACE}', 'Default', 0);
            INSERT OR IGNORE INTO spaces(id, name, created_at) VALUES('{TRASH_SPACE}', 'Trash', 0);
            INSERT OR IGNORE INTO playlists (id, name, description, created_at, updated_at, is_system) VALUES ('liked', 'Liked', 'Songs you have starred', 0, 0, 1);
            PRAGMA user_version = {len(MIGRATIONS)};
            """
        )
        c.commit()
    elif version < len(MIGRATIONS):
        with transaction():
            for number in range(version, len(MIGRATIONS)):
                log.info("database migration %d", number + 1)
                MIGRATIONS[number]()
                c.execute(f"PRAGMA user_version = {number + 1}")
    # A database a branch has already taken past this version, with a migration of its own under the same
    # number, still gets the columns added since.
    if "cfg_scale" not in _columns("takes"):
        with transaction():
            _cfg_scale()
    if "vocal_harmony_note" not in _columns("takes"):     # past 64 on a parked branch (animated artwork) first
        with transaction():
            _vocal_harmony()
    if "refined" not in _columns("takes"):              # a parked branch may have used 66 for its own
        with transaction():
            _refined()
    if "lyrics_match" not in _columns("sources"):
        with transaction():
            _lyrics_match()
    if "karaoke" not in _columns("takes"):
        with transaction():
            _karaoke()
    if "f0_method" not in _columns("voices"):
        with transaction():
            _voice_f0_method()
    if "opening_seconds" not in _columns("takes"):      # 70 was a voice experiment's own
        with transaction():
            _opening_seconds()
    if "title_no" not in _columns("takes"):
        with transaction():
            _title_numbers()
    if "trashed_from" not in _columns("takes") or not one("SELECT 1 FROM spaces WHERE id = ?", (TRASH_SPACE,)):
        with transaction():
            _trash_space()
    if not one("SELECT 1 FROM spaces WHERE id = ?", (JAM_SPACE,)):
        with transaction():
            execute("INSERT OR IGNORE INTO spaces(id, name, created_at) VALUES(?, 'Jam Scratch', 0)", (JAM_SPACE,))
    with suppress(Exception):
        c.execute("UPDATE identity_songs SET flag = NULL WHERE flag LIKE 'longer than%' AND duration <= 1500")
        c.commit()
    with _settings_lock:
        _settings_cache.clear()


# -------------------------------------------------------------------- settings
_settings_cache: dict[str, str | None] = {}
_settings_lock = threading.RLock()


def get_setting(key: str, default: str | None = None) -> str | None:
    with _settings_lock:
        if key not in _settings_cache:
            row = one("SELECT value FROM settings WHERE key = ?", (key,))
            _settings_cache[key] = row["value"] if row else None
        value = _settings_cache[key]
        return default if value is None else value


def delete_setting(key: str) -> None:
    with _settings_lock:
        execute("DELETE FROM settings WHERE key = ?", (key,))
        _settings_cache[key] = None


def set_setting(key: str, value: str) -> None:
    with _settings_lock:
        execute(
            "INSERT INTO settings(key, value) VALUES(?, ?) ON CONFLICT(key) DO UPDATE SET value = excluded.value",
            (key, value),
        )
        _settings_cache[key] = value


def bump_average(kind: str, seconds: float) -> None:
    key = f"avg_{kind}_seconds"
    old = get_setting(key)
    new = seconds if not old else (float(old) * 0.6 + seconds * 0.4)
    set_setting(key, f"{new:.1f}")

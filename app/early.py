"""Takes heard while they are still being made ("Play while rendering").

The engine sends the opening of a song as sound while it is still writing the rest (engine/custom_nodes/yue2_harmony/
early.py), in **pieces**, each beginning a moment before the last one ended.  A `Song` holds what has come so far, the
pieces blended into one another, and once the take is finished, the rest of it: the finished take, blended in where the
pieces stop.  So a player given `stream` hears one recording from its first second to its last, though it was made
twice, and is never told to change over.  One that wants to be somewhere else in what there is so far asks for the
same recording from that second on.

Nothing here is kept.  The take itself is rendered whole, as ever, and is the only thing saved.
"""
from __future__ import annotations

import asyncio
import io
import logging
import time
import wave
from pathlib import Path

import numpy as np

log = logging.getLogger(__name__)

RATE, CHANNELS = 48000, 2
HOLD = RATE // 10            # samples kept back from a player until what follows them is here to blend with
MATCH = 4 * RATE             # how much of the join is listened to, to set the finished take's level by
SETTLE = 8 * RATE            # and how long the level takes to become the finished take's own
KEEP = 600.0                 # seconds a finished song is kept for a player still going through it
BLOCK = RATE // 2            # samples encoded at a time
COLUMNS = 800                # of the waveform, over the whole length the song is expected to have

LIVE: dict[str, "Song"] = {}


def _faded(old: np.ndarray, new: np.ndarray) -> np.ndarray:
    """`old` turning into `new` over their length."""
    ramp = np.linspace(0.0, 1.0, len(old), endpoint=False, dtype=np.float32)[:, None]
    return (old * (1.0 - ramp) + new * ramp).astype(np.int16)


class Song:
    """The sound of a take so far, as 16-bit stereo samples."""

    def __init__(self, take_id: str, expected: float = 0.0):
        self.take_id = take_id
        self.expected = expected     # the seconds its score says it lasts, 0 when nothing does
        self.sound = np.zeros((0, CHANNELS), np.int16)
        self.pieces = 0
        self.players = 0
        self.over = False            # nothing more is coming: the whole take is here, or it failed
        self.whole = False
        self.touched = time.monotonic()

    @property
    def ready(self) -> int:
        """The samples a player may have."""
        return len(self.sound) if self.over else max(0, len(self.sound) - HOLD)

    @property
    def seconds(self) -> float:
        return round(self.ready / RATE, 2)

    @property
    def length(self) -> float:
        """The seconds it is likely to have in the end: what its score says, or what there is once that is more."""
        return self.seconds if self.whole else round(max(self.expected, self.seconds), 2)

    def peaks(self) -> dict:
        """Its waveform so far, as library.compute_peaks has a finished take's: nothing yet where it is not made."""
        peaks, rms = np.zeros(COLUMNS), np.zeros(COLUMNS)
        per = max(1, int(self.length * RATE) // COLUMNS)
        heard = np.abs(self.sound[:self.ready:16].astype(np.float32).mean(axis=1))      # the outline: every 16th sample will do
        per = max(1, per // 16)
        full = min(COLUMNS, len(heard) // per)
        frames = heard[:full * per].reshape(full, per)
        peaks[:full], rms[:full] = frames.max(axis=1, initial=0.0), np.sqrt(np.square(frames).mean(axis=1))
        scaled = lambda values: [round(float(v), 3) for v in values / (values.max() or 1.0)]
        return {"columns": COLUMNS, "peaks": scaled(peaks), "rms": scaled(rms), "seconds": self.seconds, "length": self.length}

    def add(self, sound: np.ndarray, start: int) -> None:
        """A piece that begins at sample `start` of the song."""
        have = len(self.sound)
        if start > have:
            raise ValueError(f"a piece begins at {start / RATE:.1f} s and there are only {have / RATE:.1f} s before it")
        # Not before what a player may have already had.
        start, sound = max(start, self.ready), sound[max(0, self.ready - start):]
        over = min(have - start, len(sound))
        self.sound = np.concatenate([self.sound[:start], _faded(self.sound[start:start + over], sound[:over]), sound[over:]])
        self.pieces += 1
        self.touched = time.monotonic()

    def finish(self, sound: np.ndarray) -> None:
        """The finished take, from where the pieces stop.  It may have been normalised, or sung again in another
        voice, so its level is brought to theirs at the join and let go to its own over the next few seconds."""
        at = self.ready
        if len(sound) > at:
            rest = sound[at:].astype(np.float32)
            before, same = self.sound[max(0, at - MATCH):at], sound[max(0, at - MATCH):at]
            theirs, its = (float(np.sqrt(np.mean(np.square(x, dtype=np.float64)))) if len(x) else 0.0 for x in (before, same))
            gain = min(2.0, max(0.25, theirs / its)) if theirs > 1.0 and its > 1.0 else 1.0
            n = min(SETTLE, len(rest))
            rest[:n] *= np.linspace(gain, 1.0, n, dtype=np.float32)[:, None]
            rest = np.clip(rest, -32768, 32767).astype(np.int16)
            over = min(len(self.sound) - at, len(rest))
            rest[:over] = _faded(self.sound[at:at + over], rest[:over])
            self.sound = np.concatenate([self.sound[:at], rest])
        self.whole = self.over = True
        self.touched = time.monotonic()


def begin(take_id: str, expected: float = 0.0) -> Song:
    """A take whose opening the engine will send.  One being made again starts again from nothing."""
    end(take_id)
    now = time.monotonic()
    for old in [k for k, s in LIVE.items() if s.over and not s.players and now - s.touched > KEEP]:
        LIVE.pop(old, None)
    song = LIVE[take_id] = Song(take_id, expected)
    return song


def end(take_id: str) -> None:
    """The take was stopped, failed, or is to be made again: whoever is listening hears it end here."""
    song = LIVE.pop(take_id, None)
    if song:
        song.over = True


def heard(take_id: str) -> float | None:
    """The seconds of an unfinished take that can be played now."""
    song = LIVE.get(take_id)
    return song.seconds if song and not song.over and song.pieces else None


def read(data: bytes) -> np.ndarray:
    """A piece, as the engine writes them: a 16-bit WAV."""
    with wave.open(io.BytesIO(data)) as f:
        if (f.getframerate(), f.getsampwidth()) != (RATE, 2):
            raise ValueError(f"a piece at {f.getframerate()} Hz, {8 * f.getsampwidth()} bits")
        sound = np.frombuffer(f.readframes(f.getnframes()), np.int16).reshape(-1, f.getnchannels())
    return sound if sound.shape[1] == CHANNELS else np.repeat(sound[:, :1], CHANNELS, axis=1)


def _decoded(path: Path) -> np.ndarray:
    import av

    out = []
    with av.open(str(path)) as f:
        same = av.AudioResampler(format="s16", layout="stereo", rate=RATE)
        for frame in f.decode(audio=0):
            out += [r.to_ndarray().reshape(-1, CHANNELS) for r in same.resample(frame)]
        out += [r.to_ndarray().reshape(-1, CHANNELS) for r in same.resample(None)]
    return np.concatenate(out) if out else np.zeros((0, CHANNELS), np.int16)


async def finished(take_id: str, path: Path) -> None:
    """The take is done: the rest of it, for whoever is part way through."""
    song = LIVE.get(take_id)
    if not song:
        return
    if not song.players:                 # nobody is: the next to play it plays the take
        end(take_id)
        return
    try:
        song.finish(await asyncio.to_thread(_decoded, path))
    except Exception as exc:  # noqa: BLE001
        log.warning("Playing early: could not go on to the finished take of %s: %s", take_id, exc)
        end(take_id)


def wav(song: Song) -> bytes:
    """What there is so far, as a file of its own: for Jam, which plays from memory."""
    out = io.BytesIO()
    with wave.open(out, "wb") as f:
        f.setnchannels(CHANNELS)
        f.setsampwidth(2)
        f.setframerate(RATE)
        f.writeframes(song.sound[:song.ready].tobytes())
    return out.getvalue()


class _Pipe(io.RawIOBase):
    """Where the encoder writes: a file that cannot be gone back in, emptied as it is read."""

    def __init__(self):
        self.held = bytearray()

    def writable(self) -> bool:
        return True

    def seekable(self) -> bool:
        return False

    def write(self, data) -> int:
        self.held += data
        return len(data)

    def taken(self) -> bytes:
        data = bytes(self.held)
        self.held.clear()
        return data


async def stream(song: Song, start: float = 0.0):
    """The song as one FLAC, from `start` seconds into it, sent as it is made: it waits where the sound has not been
    made yet."""
    import av

    song.players += 1
    pipe, at = _Pipe(), min(song.ready, max(0, round(start * RATE)))
    begun = at
    out = av.open(pipe, "w", format="flac")
    try:
        track = out.add_stream("flac", rate=RATE, layout="stereo")
        track.codec_context.format = "s16"
        while True:
            if at < song.ready:
                block = song.sound[at:min(song.ready, at + BLOCK)]
                frame = av.AudioFrame.from_ndarray(block.reshape(1, -1).copy(), format="s16", layout="stereo")
                frame.sample_rate, frame.pts = RATE, at - begun
                at += len(block)
                out.mux(track.encode(frame))
                data = pipe.taken()
                if data:
                    yield data
                await asyncio.sleep(0)
            elif song.over:
                break
            else:
                await asyncio.sleep(0.1)
        out.mux(track.encode(None))
        out.close()
        yield pipe.taken()
    finally:
        song.players -= 1
        song.touched = time.monotonic()

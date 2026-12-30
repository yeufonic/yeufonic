"""Playing a song while it is still being written.

YuE2 writes a song's tokens first, 25 for every second of it, and only then turns all of them into sound.  The tokens
of its opening are ready seconds after it starts, so `Yue2GenerateMusicEarly` stops writing for a moment, turns what
there is into sound, sends that to the app as a **piece**, and goes on writing.  A further piece is made only when the
one before is about to run out, so there are two or three to a song and not one every few seconds.

The pieces are for listening to while the song is made and nothing else: the take itself is rendered whole afterwards,
from the same tokens, as it always was.

Three things make a piece sound like the same moment of the finished take:

  the tokens     Writing is paused, never restarted, so they are the tokens it would have written anyway.
  the noise      The sound is shaped out of noise drawn from the seed.  ComfyUI draws it in an order that depends on the
                 song's length, which is not known yet, so `Yue2KSampler` (the finished take) and the pieces draw it
                 frame by frame instead: a song's opening gets the same noise however long the song turns out to be.
  what was made  A piece is made with the sound before it in view and held still, and a little past where it ends,
                 because the end of what the model is given is where it thinks the song stops.

The same node makes a whole song of a Jam pass that only had its opening (`opening_seconds`).  With the same seed and
words the two would still part within a second or two: what the writer reads comes out a hair different for every
length it is given room for, and one token chosen otherwise is another performance.  So the opening is written with the
room the pass had, which gives the pass's own tokens, and the writing goes on from there with room for the rest.
"""
from __future__ import annotations

import contextlib
import logging
import math
import os
import sys
import time
import wave

import torch

log = logging.getLogger(__name__)

RATE = 25                # frames (and tokens) a second of song
HOP = 1920               # samples a frame
LOOK = 64                # frames made past the end of a piece and thrown away
HISTORY = 1024           # frames before a piece that it is made with in view; fewer, and its tone wanders
LEAST, MOST = 150, 768   # frames a later piece adds
HALO = 32                # frames either side the decoder is given
OVERLAP = 3              # frames a piece starts before the last one ended, for whoever joins them to blend over
MARGIN = 3.0             # seconds a piece is started before it is needed
SWAP = 1.0               # seconds a piece takes besides shaping it: the model made ready, and the sound decoded
EVERY = 16               # tokens between looks: how often ComfyUI's own loop reads them back
WRITING = "YuE2 music sampling"      # what ComfyUI calls the loop that writes them
EVENT = "yeufonic.piece"

# Seconds a unit of `work` takes, as last measured here.  Until a piece has been made, what it is likely to be goes by
# how fast this card writes: about so much of the time a token takes.
_measured = {"unit": None}
SHARE = 3e-6


def work(prefix: int, frames: int, steps: int) -> float:
    """What shaping so many frames takes: each costs a fixed part, and one that grows with all it has in view (the
    words and score, the tokens and the other frames)."""
    return frames * steps * (2500.0 + prefix + 2.0 * frames)


def frame_noise(frames: int, seed: int) -> torch.Tensor:
    """(1, 64, frames) of noise, drawn a frame at a time: the first of it is the same whatever `frames` is."""
    generator = torch.Generator(device="cpu").manual_seed(seed)
    return torch.randn((frames, 64), generator=generator, dtype=torch.float32).T[None].contiguous()


class Plan:
    """When to make a piece, and how much of the song it should reach.  Times in seconds, lengths in frames."""

    def __init__(self, first: int, expected: int, steps: int, whole_steps: int, tail: float):
        self.first, self.expected, self.steps, self.whole_steps, self.tail = first, expected, steps, whole_steps, tail
        self.done = 0             # frames of the song sent so far
        self.began = None         # when the first piece was sent
        self.unit = _measured["unit"] or 0.0
        self.swap = SWAP
        self.prefix = 1500        # tokens of words and score: known once writing starts

    def making(self, frames: int) -> float:
        """The seconds a piece of so many new frames takes."""
        return work(self.prefix, min(self.done, HISTORY) + frames + LOOK, self.steps) * self.unit + self.swap

    def left(self, now: float) -> float:
        """The seconds of song not heard yet, by someone who pressed play the moment there was any."""
        return self.done / RATE - (now - self.began)

    def whole(self, total: int) -> float:
        return work(self.prefix, total, self.whole_steps) * self.unit + self.tail

    def opening(self) -> int:
        """How long the first piece is to be: long enough for the next to be written and made while it is heard."""
        return max(self.first, math.ceil((self.making(LEAST) + MARGIN) * 1.2 * RATE))

    def keeps_up(self, written: int, writing: float, total: int) -> bool:
        """Whether a song begun now would be finished before its listener reaches the end of it, the pieces made on
        the way included: they take a share of every second there is."""
        to_come = (total - written) * writing / max(1, written) + self.whole(total)
        share = self.making(MOST) * RATE / MOST
        return share < 0.7 and to_come / (1.0 - share) * 1.1 <= total / RATE

    def reach(self, written: int, writing: float, now: float, over: bool) -> int | None:
        """The frame the next piece should run to, or None for none now.  `writing` is the seconds spent writing."""
        total = written if over else max(self.expected, written)
        ready = written if over else written - LOOK
        if not self.unit:
            self.unit = SHARE * writing / max(1, written)
        if self.began is None:
            if over or ready < self.opening() or not self.keeps_up(written, writing, total):
                return None
            return ready
        left = self.left(now)
        if over:              # all that is left to wait for is the finished take
            short = self.whole(total) + MARGIN - left
            if short <= 0 or self.done >= written:
                return None
            # The piece takes time of its own, which it has to cover as well.
            wanted = max(LEAST, math.ceil((short + self.making(math.ceil(short * RATE))) * RATE))
            until = self.done + wanted
            until = written if written - until < LEAST else until
            return until if self.making(until - self.done) * RATE < until - self.done else None
        until = min(ready, self.done + MOST)
        # Never one that adds little for the time it takes: the writing would hardly get on, and the whole song wait.
        if until - self.done < max(LEAST, 2 * RATE * self.making(until - self.done)):
            return None
        return until if left <= self.making(until - self.done) + MARGIN else None


class Early:
    """The pieces of one song: watches it being written, and makes and sends each piece."""

    def __init__(self, model, clip, vae, name, seed, steps, whole_steps, sampler_name, scheduler, first, expected, tail,
                 opening=0, pieces=True):
        self.opening, self.before = opening, []      # tokens written with room for no more, and those once they are
        self.model, self.clip, self.vae, self.name, self.seed = model, clip, vae, name, seed
        self.steps, self.sampler_name, self.scheduler = steps, sampler_name, scheduler
        self.plan = Plan(round(first * RATE), round(expected * RATE), steps, whole_steps, tail)
        self.song = None          # the latents made so far
        self.noise = None
        self.level = None         # what the decoder's sound is divided by, the same for every piece
        self.count = 0
        self.stopped = not pieces
        self.spent = 0.0          # seconds of the writing that went on pieces
        self.started = None

    @contextlib.contextmanager
    def watching(self):
        """ComfyUI's writer, with a look at what it has every few tokens.  Put back as it was afterwards."""
        import comfy.utils

        writer = self.clip.cond_stage_model
        generate, trange, bar_of = writer._generate, comfy.utils.model_trange, comfy.utils.ProgressBar

        def steps(bar):
            tokens = None
            for step in bar:
                if step and step % EVERY == 0:
                    if tokens is None:      # the list the loop adds to as it goes
                        tokens = sys._getframe(1).f_locals["history"]
                    self.look(self.before + tokens if self.before else tokens)
                yield step

        def watched_trange(*args, **kwargs):
            bar = trange(*args, **kwargs)
            return steps(bar) if kwargs.get("desc") == WRITING else bar

        def watched(prefix, seed, max_tokens, phase, dtype, **kwargs):
            if phase != "semantic":
                return generate(prefix, seed, max_tokens, phase, dtype, **kwargs)
            self.prefix, self.dtype, self.most, self.plan.prefix = prefix, dtype, max_tokens, len(prefix)
            if 0 < self.opening < max_tokens:
                tokens, cut = opened(prefix, seed, max_tokens, phase, dtype, kwargs)
            else:
                tokens, cut = generate(prefix, seed, max_tokens, phase, dtype, **kwargs)
            self.look(tokens, over=True)
            return tokens, cut

        def opened(prefix, seed, max_tokens, phase, dtype, kwargs):
            """The opening as a song of its own length has it, and the rest written on from it."""
            def bar(total, *args, **more):              # one bar for the two
                shown, had = bar_of(max_tokens, *args, **more), len(self.before)
                move = shown.update_absolute
                shown.update_absolute = lambda value, *a, **k: move(had + value, max_tokens)
                return shown

            comfy.utils.ProgressBar = bar
            try:
                tokens, cut = generate(prefix, seed, self.opening, phase, dtype, **kwargs)
                if not cut:                             # a song that ended by itself
                    return tokens, cut
                self.before = tokens
                if kwargs.get("negative"):
                    kwargs = {**kwargs, "negative": kwargs["negative"] + tokens}
                rest, cut = generate(prefix + tokens, seed, max_tokens - len(tokens), phase, dtype, **kwargs)
                self.before = []
                return tokens + rest, cut
            finally:
                comfy.utils.ProgressBar = bar_of

        writer._generate, comfy.utils.model_trange = watched, watched_trange
        try:
            yield self
        finally:
            comfy.utils.model_trange = trange
            del writer._generate

    def look(self, tokens: list, over: bool = False) -> None:
        """Make a piece now, if one is due.  One that cannot be made is the last tried: the song matters more."""
        if self.stopped:
            return
        import comfy.model_management as mm
        import comfy.model_prefetch

        now = time.monotonic()
        if self.started is None:          # timed from the first look: loading the model is not the writing's own pace
            self.started, self.already = now, len(tokens)
            return
        a_token = (now - self.started - self.spent) / max(1, len(tokens) - self.already)
        until = self.plan.reach(len(tokens), a_token * len(tokens), now, over)
        if until is None:
            return
        # The writer records its steps on the card and plays them back, at the addresses they were recorded with.  What
        # follows moves things about, and a step played back after that writes nonsense: so they are let go of first,
        # and recorded again when it goes on.
        comfy.model_prefetch.cleanup_prefetch_queues()
        try:
            self.make(tokens, until, over)
        except mm.InterruptProcessingException:
            raise
        except Exception as exc:  # noqa: BLE001 - out of memory included
            self.stopped = True
            log.warning("Playing early: no more of this song before it is finished (%s: %s)", type(exc).__name__, exc)
            mm.soft_empty_cache()
        if not over:      # writing goes on, and its half of the model may have been moved off the card
            mm.load_models_gpu([self.clip.patcher])
            comfy.model_prefetch.cleanup_prefetch_queues()
        self.spent += time.monotonic() - now

    def make(self, tokens: list, until: int, over: bool) -> None:
        import comfy.sample

        plan, began = self.plan, time.monotonic()
        done, start = plan.done, max(0, plan.done - HISTORY)
        end = min(len(tokens), until + LOOK)
        if self.noise is None:
            self.noise = frame_noise(self.most, self.seed)
            self.song = torch.zeros_like(self.noise)
        cond, chunks = self.clip.cond_stage_model._acoustic_conditioning(self.prefix, tokens[start:end], self.dtype)
        kept, mask = done - start, None
        if kept:
            mask = torch.ones((1, 1, end - start))
            mask[..., :kept] = 0
        given = {"yue2_chunks": chunks}
        # The first steps are not timed as shaping: the model is read onto the card during them, which after a picture
        # or an idle spell takes several times as long as the shaping, and is not needed again for the next piece.
        timed = {}

        def stepped(step, x0, x, total):
            if step == 1 and total > 3:
                x0.flatten()[0].item()        # waits for the card
                timed.update(at=time.monotonic(), share=(total - 2) / total)

        made = comfy.sample.sample(
            self.model, self.noise[..., start:end].clone(), self.steps, 1.0, self.sampler_name, self.scheduler,
            [[cond, given]], [[torch.zeros_like(cond), given]], self.song[..., start:end].clone(),
            denoise=1.0, noise_mask=mask, callback=stepped, disable_pbar=True, seed=self.seed).cpu().float()
        del cond
        self.song[..., done:end] = made[..., kept:]
        shaping = (time.monotonic() - timed.get("at", began)) / timed.get("share", 1.0)
        plan.unit = _measured["unit"] = shaping / work(plan.prefix, end - start, self.steps)

        sound_from = max(0, done - OVERLAP)
        sound = self.sound(sound_from, until, end)
        self.count += 1
        plan.done = until
        now = time.monotonic()
        if plan.began is None:
            plan.began = now
        self.send(sound, sound_from, until)
        if self.count > 1:                # the first may have had the model to read from disk
            plan.swap = max(SWAP, now - began - shaping)
        log.info("Playing early: %.1f to %.1f s of the song in %.1f s (%.1f of it shaping), %d tokens written%s", done / RATE, until / RATE,
                 now - began, shaping, len(tokens), " (all of them)" if over else "")

    def sound(self, start: int, stop: int, end: int) -> torch.Tensor:
        """The song from frame `start` to `stop` as (channels, samples), decoded with a little either side."""
        import comfy.utils

        from .peak import limit
        from .vae import _quick_tiles

        low, high = max(0, start - HALO), min(end, stop + HALO)
        hook, comfy.utils.PROGRESS_BAR_HOOK = comfy.utils.PROGRESS_BAR_HOOK, None     # not the song's progress
        try:
            with _quick_tiles():
                sound = self.vae.decode_tiled(self.song[..., low:high], tile_x=512, tile_y=512, overlap=64)
        finally:
            comfy.utils.PROGRESS_BAR_HOOK = hook
        sound = sound.movedim(-1, 1).float().cpu()
        if self.level is None:            # as ComfyUI's own decode turns a loud song down, measured on the first piece
            self.level = max(1.0, float(sound.std()) * 5.0)
        sound = limit(sound / self.level, 0.944, 384)        # the peak guard the finished take has: -0.5 dB, 8 ms
        return sound[0, :, (start - low) * HOP:(stop - low) * HOP]

    def send(self, sound: torch.Tensor, start: int, stop: int) -> None:
        import folder_paths
        import server

        folder = os.path.join(folder_paths.get_temp_directory(), "yeufonic-early")
        os.makedirs(folder, exist_ok=True)
        name = f"{self.name}-{self.count:02d}.wav"
        samples = (sound.clamp(-1.0, 1.0) * 32767.0).round().to(torch.int16).T.contiguous().numpy()
        with wave.open(os.path.join(folder, name), "wb") as out:
            out.setnchannels(samples.shape[1])
            out.setsampwidth(2)
            out.setframerate(RATE * HOP)
            out.writeframes(samples.tobytes())
        instance = server.PromptServer.instance
        instance.send_sync(EVENT, {"prompt_id": instance.last_prompt_id, "n": self.count, "filename": name,
                                   "subfolder": "yeufonic-early", "type": "temp",
                                   "start": start / RATE, "end": stop / RATE})


class Yue2GenerateMusicEarly:
    """ComfyUI's YuE2 Generate Music, the same tokens and the same conditioning, with its opening sent as sound."""

    CATEGORY = "model/conditioning/yue2"
    RETURN_TYPES = ("CONDITIONING", "FLOAT")
    RETURN_NAMES = ("conditioning", "seconds")
    FUNCTION = "execute"

    @classmethod
    def INPUT_TYPES(cls):
        import comfy.samplers

        text = ("STRING", {"multiline": True})
        return {
            "required": {
                "clip": ("CLIP",), "style": text, "lyrics": text,
                "seed": ("INT", {"default": 0, "min": 0, "max": 2 ** 64 - 1}),
                "mode": (["full", "melody"],),
                "max_duration": ("FLOAT", {"default": 360.0, "min": 0.04, "max": 900.0}),
                "temperature": ("FLOAT", {"default": 1.0, "min": 0.0, "max": 5.0}),
                "top_p": ("FLOAT", {"default": 0.95, "min": 0.01, "max": 1.0}),
                "top_k": ("INT", {"default": 100, "min": 1, "max": 32768}),
                "repetition_penalty": ("FLOAT", {"default": 1.2, "min": 0.01, "max": 10.0}),
                "model": ("MODEL",), "vae": ("VAE",),
                "name": ("STRING", {"default": "song"}),
                "sound_seed": ("INT", {"default": 0, "min": 0, "max": 2 ** 64 - 1}),
                "steps": ("INT", {"default": 32, "min": 1, "max": 1000, "tooltip": "The finished take's."}),
                "early_steps": ("INT", {"default": 16, "min": 1, "max": 1000, "tooltip": "The pieces'."}),
                "sampler_name": (comfy.samplers.KSampler.SAMPLERS,),
                "scheduler": (comfy.samplers.KSampler.SCHEDULERS,),
                "first_seconds": ("FLOAT", {"default": 12.0, "min": 4.0, "max": 120.0}),
                "expected_seconds": ("FLOAT", {"default": 180.0, "min": 0.0, "max": 900.0}),
                "tail_seconds": ("FLOAT", {"default": 5.0, "min": 0.0, "max": 300.0,
                                           "tooltip": "From the last step to the take being ready to play."}),
            },
            "optional": {"abc": ("STRING", {"multiline": True, "default": ""}),
                         "opening_seconds": ("FLOAT", {"default": 0.0, "min": 0.0, "max": 900.0, "tooltip":
                             "The max_duration of a short one this is to be the whole of: it begins as that did."}),
                         "pieces": ("BOOLEAN", {"default": True}),
                         "cfg_scale": ("FLOAT", {"default": 1.0, "min": 0.0, "max": 100.0})},
        }

    def execute(self, clip, style, lyrics, seed, mode, max_duration, temperature, top_p, top_k, repetition_penalty,
                model, vae, name, sound_seed, steps, early_steps, sampler_name, scheduler, first_seconds,
                expected_seconds, tail_seconds, abc="", cfg_scale=None, opening_seconds=0.0, pieces=True):
        from comfy_extras.nodes_yue2 import YuE2GenerateMusic

        early = Early(model, clip, vae, name, sound_seed, early_steps, steps, sampler_name, scheduler, first_seconds,
                      min(max_duration, expected_seconds or max_duration), tail_seconds,
                      round(opening_seconds * RATE), pieces)
        with early.watching():
            made = YuE2GenerateMusic.execute(clip, style, lyrics, seed, mode, max_duration, temperature, top_p, top_k,
                                             repetition_penalty, abc=abc, cfg_scale=cfg_scale)
        return tuple(made.args)


class Yue2KSampler:
    """ComfyUI's KSampler with the noise drawn frame by frame (see the top of this file)."""

    CATEGORY = "sampling"
    RETURN_TYPES = ("LATENT",)
    FUNCTION = "sample"

    @classmethod
    def INPUT_TYPES(cls):
        import nodes

        return {**nodes.KSampler.INPUT_TYPES(), "optional": {"opening_frames": ("INT", {
            "default": 0, "min": 0, "max": 100000,
            "tooltip": "The length of a short song ComfyUI's own KSampler made, for its noise at the start of this one."})}}

    def sample(self, model, seed, steps, cfg, sampler_name, scheduler, positive, negative, latent_image, denoise=1.0, opening_frames=0):
        import comfy.sample
        import latent_preview

        latent = comfy.sample.fix_empty_latent_channels(model, latent_image["samples"], None,
                                                        latent_image.get("downscale_ratio_temporal"))
        noise = frame_noise(latent.shape[-1], seed).to(latent.dtype)
        if 0 < opening_frames <= latent.shape[-1]:
            noise[..., :opening_frames] = comfy.sample.prepare_noise(latent[..., :opening_frames], seed)
        samples = comfy.sample.sample(model, noise, steps, cfg, sampler_name, scheduler, positive, negative, latent,
                                      denoise=denoise, callback=latent_preview.prepare_callback(model, steps), seed=seed)
        return ({"samples": samples, "type": "audio"},)


def usable() -> bool:
    """Whether this ComfyUI is one the watching works on: the loop it looks into is there, by the names it uses."""
    import inspect

    import comfy.text_encoders.yue2 as yue2
    import comfy.utils

    source = inspect.getsource(yue2.YuE2TEModel._generate)
    return callable(comfy.utils.model_trange) and WRITING in source and "history.append(" in source \
        and f"% {EVERY} == 0" in source and callable(yue2.YuE2TEModel._acoustic_conditioning)

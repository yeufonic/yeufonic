"""The yue2.cpp engine: the app's ComfyUI graphs read as yue2.cpp requests, and yue2.cpp's
answers handed back shaped like ComfyUI's history, against a fake server."""
import asyncio
import json
import math
import shutil
import struct
import subprocess

import httpx
import numpy as np
import pytest

from app import config, engine_cpp, forced_align, stems
from app.engine_cpp import CppEngine, adapters_for, split_tracks, translate
from app.jobs import build_plan_graph, build_render_graph, build_transcribe_graph, extract_audio_item, extract_text_output

TAKE = {"id": "t1", "style": "indie pop", "lyrics": "[verse]\nla la", "abc": "X:1\nK:C\n", "seed": 42,
        "sound_seed": 7, "mode": "full", "max_duration": 120, "sampler_steps": 24, "interpretation": "loose"}


def test_a_render_becomes_a_synth_request():
    job = translate(build_render_graph(TAKE))
    body = job["body"]
    assert job["kind"] == "render" and job["path"] == "/synth"
    assert body["abc"] == "X:1\nK:C" and body["lyrics"] == "[verse]\nla la" and body["cot"] == "full"
    # The notes come from the take's seed, the sound from its sound seed, as on ComfyUI.
    assert body["lm_seed"] == 42 and body["seed"] == 7 and body["steps"] == 24
    assert body["duration"] == 120.0
    assert body["semantic_sampling"]["temperature"] == 1.2          # Loose
    assert body["semantic_sampling"]["max_tokens"] >= 120 * 25
    assert body["output_format"] == "wav32" and body["adapters"] == []
    assert job["output"] == "16"


def test_a_long_cap_raises_the_music_stage_budget_within_the_context():
    body = translate(build_render_graph({**TAKE, "max_duration": 600}))["body"]
    assert body["semantic_sampling"]["max_tokens"] == 600 * 25
    body = translate(build_render_graph({**TAKE, "max_duration": 900}))["body"]
    assert body["semantic_sampling"]["max_tokens"] == engine_cpp.SEMANTIC_CEILING


def test_the_budget_leaves_room_in_the_context_for_the_prompt():
    """A long score, words and style with the cap at 900 s: the server refused it ("prefix 3016 + budget 22000 + end
    exceeds context 24576") until the budget left room for the prompt, whose bytes bound its tokens."""
    take = {**TAKE, "max_duration": 900, "abc": "X:1\nK:C\n" + "c4d4e4f4|" * 370, "lyrics": "la " * 340,
            "style": "s" * 205}
    body = translate(build_render_graph(take))["body"]
    prompt = sum(len(body[k].encode()) for k in ("style", "lyrics", "abc"))
    assert prompt > engine_cpp.CONTEXT - engine_cpp.SEMANTIC_CEILING                 # the case that failed
    assert body["semantic_sampling"]["max_tokens"] + prompt + engine_cpp.PROMPT_FRAME < engine_cpp.CONTEXT
    assert body["semantic_sampling"]["max_tokens"] > 600 * 25                        # still room for a long song


def test_smaller_max_seq_caps_plan_and_render_budgets(monkeypatch):
    """Low-VRAM installs pass --max-seq 8192; both /plan and /synth must fit within that context."""
    monkeypatch.setattr(config, "YUE2CPP_MAX_SEQ", 8192)
    server = FakeServer()
    engine = _engine(server)

    async def go():
        await _finish(engine, await engine.submit(build_plan_graph(TAKE)))
        await _finish(engine, await engine.submit(build_render_graph(TAKE)))
    asyncio.run(go())
    plan_body = json.loads(server.requests[0][1])
    render_body = json.loads(server.requests[1][1])
    plan_prompt = sum(len(plan_body[k].encode()) for k in ("style", "lyrics"))
    render_prompt = sum(len(render_body[k].encode()) for k in ("style", "lyrics", "abc"))
    assert plan_body["abc_sampling"]["max_tokens"] + plan_prompt + engine_cpp.PROMPT_FRAME < 8192
    assert render_body["semantic_sampling"]["max_tokens"] + render_prompt + engine_cpp.PROMPT_FRAME < 8192


def test_each_lora_half_keeps_its_own_strength():
    take = {**TAKE, "style_lora": "style.safetensors", "style_lora_model": 0.7, "style_lora_clip": 0.5,
            "voice_lora": "voice.safetensors", "voice_lora_strength": 0.9}
    adapters = {a["name"]: a for a in translate(build_render_graph(take))["body"]["adapters"]}
    assert adapters["style.safetensors"]["scale_ar"] == 0.5 and adapters["style.safetensors"]["scale_nar"] == 0.7
    # A voice is the sound half alone.
    assert adapters["voice.safetensors"]["scale_ar"] == 0.0 and adapters["voice.safetensors"]["scale_nar"] == 0.9
    assert all(a["scale"] == 0.0 for a in adapters.values())


def test_an_instrumental_brings_its_planner_lora():
    take = {**TAKE, "kind": "instrumental", "feel": "steady"}
    adapters = translate(build_render_graph(take))["body"]["adapters"]
    inst = next(a for a in adapters if a["name"] == config.INSTRUMENTAL_LORA)
    assert inst["scale_ar"] > 0 and inst["scale_nar"] == 0.0


def test_a_lora_at_zero_on_both_halves_is_left_out():
    graph = build_render_graph({**TAKE, "style_lora": "off.safetensors", "style_lora_model": 0.0, "style_lora_clip": 0.0})
    assert translate(graph)["body"]["adapters"] == []


def test_a_plan_becomes_a_plan_request_with_its_variety_and_planner_lora():
    take = {**TAKE, "variety": "bold", "style_lora": "style.safetensors", "style_lora_clip": 0.6}
    job = translate(build_plan_graph(take))
    body = job["body"]
    assert job["kind"] == "plan" and job["path"] == "/plan"
    assert body["lm_seed"] == 42 and body["cot"] == "full"
    assert body["abc_sampling"]["temperature"] == 1.0 and body["abc_sampling"]["repetition_penalty"] == 1.03
    assert body["abc_sampling"]["max_tokens"] == 8192
    assert body["adapters"] == [{"name": "style.safetensors", "scale": 0.0, "scale_ar": 0.6, "scale_nar": 0.0}]
    assert job["output"] == "3"


def test_a_harmony_plan_carries_its_steering():
    job = translate(build_plan_graph({**TAKE, "harmony": 3, "follow_structure": 1, "kind": "song",
                                      "lyrics": "[verse]\nla\n[chorus]\nla"}))
    h = job["body"]["harmony"]
    assert job["kind"] == "plan" and h["chord_identity"] == "root" and h["chord_strength"] == 32.0
    assert h["section_strength"] > 0 and h["follow_sections"] == ["verse", "chorus"]


def test_a_familiar_plan_asks_for_no_steering():
    assert "harmony" not in translate(build_plan_graph(TAKE))["body"]


def test_a_hook_is_held_in_the_plan():
    hook = "X:1\nM:4/4\nL:1/16\nK:D\nV: Vocal\n|A4 F4|\n"
    h = translate(build_plan_graph({**TAKE, "hook_abc": hook, "hook_section": "chorus"}))["body"]["harmony"]
    assert h["hook_head"].endswith("K:D\n") and h["hook_body"].startswith("V: Vocal") and h["hook_section"] == "chorus"


def test_the_harmony_control_is_offered_when_the_build_has_it(monkeypatch):
    monkeypatch.setattr(config, "CHECKPOINT", config.CHECKPOINT)

    class Steering(FakeServer):
        def __call__(self, request):
            res = super().__call__(request)
            if request.url.path == "/props":
                body = json.loads(res.content)
                body["features"] = ["plan", "adapter_halves", "harmony"]
                return httpx.Response(200, json=body)
            return res
    engine = _engine(Steering())
    asyncio.run(engine.refresh_options())
    assert engine.options["harmony"] is True and engine.options["hook"] is True


def test_a_transcription_sends_the_uploaded_recording():
    job = translate(build_transcribe_graph("song.flac", "melody"))
    assert job == {"kind": "transcribe", "path": "/transcribe", "audio": "song.flac", "melody_only": True, "output": "4"}


def test_a_job_only_comfyui_can_run_is_refused_with_why():
    graph = {"1": {"class_type": "UNETLoader", "inputs": {}}, "2": {"class_type": "SamplerCustomAdvanced", "inputs": {}}}
    with pytest.raises(RuntimeError, match="ComfyUI engine"):
        translate(graph)


def test_adapters_follow_only_the_chains_that_reach_the_two_halves():
    graph = {"10": {"class_type": "CheckpointLoaderSimple", "inputs": {}},
             "20": {"class_type": "LoraLoader", "inputs": {"model": ["10", 0], "clip": ["10", 1], "lora_name": "a",
                                                           "strength_model": 0.3, "strength_clip": 0.4}},
             "21": {"class_type": "LoraLoader", "inputs": {"model": ["20", 0], "clip": ["10", 1], "lora_name": "b",
                                                           "strength_model": 0.8, "strength_clip": 0.9}}}
    # The text side reads a; the sampler reads b and, through it, a.
    got = {a["name"]: (a["scale_ar"], a["scale_nar"]) for a in adapters_for(graph, ["20", 1], ["21", 0])}
    assert got == {"a": (0.4, 0.3), "b": (0.0, 0.8)}


def _wav_f32(seconds=0.5, rate=48000, peak=1.4):
    n = int(seconds * rate)
    frames = b"".join(struct.pack("<ff", peak * math.sin(i / 20), peak * math.sin(i / 20)) for i in range(n))
    fmt = struct.pack("<HHIIHH", 3, 2, rate, rate * 8, 8, 32)
    return (b"RIFF" + struct.pack("<I", 4 + 8 + len(fmt) + 8 + len(frames)) + b"WAVE" + b"fmt " + struct.pack("<I", len(fmt))
            + fmt + b"data" + struct.pack("<I", len(frames)) + frames)


def _multipart(parts, boundary="yue2-batch-boundary"):
    out = b""
    for kind, data in parts:
        out += f"--{boundary}\r\nContent-Type: {kind}\r\n\r\n".encode() + data + b"\r\n"
    return out + f"--{boundary}--\r\n".encode()


def test_split_tracks_reads_the_replay_the_audio_and_the_latents():
    body = _multipart([("application/json", b'{"seed": 1}'), ("audio/wav", b"RIFFxx\r\n--not"), ("application/octet-stream", b"\x00\x01")])
    parts = split_tracks(body, 'multipart/mixed; boundary=yue2-batch-boundary')
    assert [p["type"] for p in parts] == ["application/json", "audio/wav", "application/octet-stream"]
    assert parts[1]["data"] == b"RIFFxx\r\n--not"


class FakeServer:
    """yue2.cpp's routes, enough for one job of each kind."""

    def __init__(self, listeners=()):
        self.requests = []
        self.jobs = {}
        self.listeners = list(listeners)
        self.heard = b""

    def __call__(self, request: httpx.Request) -> httpx.Response:
        path = request.url.path
        if path == "/props":
            return httpx.Response(200, json={
                "version": "test", "model": "/models/YuE2-3B-Q8_0.gguf",
                "device": {"name": "CUDA0", "description": "Test GPU", "memory_free": 8 << 30, "memory_total": 12 << 30},
                "listeners": self.listeners,
                "adapters": [{"name": config.INSTRUMENTAL_LORA, "ar": True, "nar": False},
                             {"name": "style.safetensors", "ar": True, "nar": True}]})
        if path == "/adapters/rescan":
            return httpx.Response(200, json={"status": "queued"})
        if path in ("/synth", "/plan", "/transcribe", "/separate", "/align"):
            self.requests.append((path, request.content))
            job_id = f"{len(self.jobs):016x}"
            self.jobs[job_id] = path
            return httpx.Response(200, json={"id": job_id})
        if path == "/job":
            job_id = request.url.params["id"]
            kind = self.jobs.get(job_id)
            if not kind:
                return httpx.Response(404, json={"error": "job not found"})
            if request.url.params.get("cancel"):
                return httpx.Response(200, json={"status": "cancelled"})
            if not request.url.params.get("result"):
                return httpx.Response(200, json={"status": "done"})
            if kind == "/plan":
                return httpx.Response(200, json={"abc": "X:1\nK:D\n|abc|", "truncated": False, "lm_seed": 42})
            if kind == "/transcribe":
                return httpx.Response(200, json={"abc": "X:1\nK:G\n|GAB|"})
            if kind in ("/separate", "/align"):
                return httpx.Response(200, content=self.heard, headers={"content-type": "application/octet-stream"})
            body = _multipart([("application/json", b"{}"), ("audio/wav", _wav_f32()), ("application/octet-stream", b"")])
            return httpx.Response(200, content=body, headers={"content-type": "multipart/mixed; boundary=yue2-batch-boundary"})
        return httpx.Response(404)


def _engine(server):
    engine = CppEngine("http://cpp")
    engine.POLL = 0.01
    engine.client = httpx.AsyncClient(base_url="http://cpp", transport=httpx.MockTransport(server))
    return engine


async def _finish(engine, pid):
    for _ in range(500):
        job = await engine.history(pid)
        if job:
            return job
        await asyncio.sleep(0.01)
    raise AssertionError("the job did not finish")


def test_options_say_what_this_engine_has(monkeypatch):
    monkeypatch.setattr(config, "CHECKPOINT", config.CHECKPOINT)
    engine = _engine(FakeServer())

    async def go():
        await engine.refresh_status()
        await engine.refresh_options()
    asyncio.run(go())
    options = engine.options
    assert engine.online and options["engine"] == "yue2cpp"
    for absent in ("harmony", "hook", "lyrics", "trainer", "pictures", "separate", "hear"):
        assert options[absent] is False
    assert options["instrumental"] is True and "style.safetensors" in options["loras"]
    assert config.CHECKPOINT == "YuE2-3B-Q8_0.gguf" and options["checkpoints"] == [config.CHECKPOINT]
    assert "yue2.cpp" in config.CHECKPOINT_LABELS[config.CHECKPOINT]
    gpu = engine.gpu()
    assert gpu["name"] == "Test GPU" and gpu["vram_total"] == 12 << 30


def test_it_separates_and_aligns_with_the_models_its_server_has(monkeypatch):
    monkeypatch.setattr(config, "CHECKPOINT", config.CHECKPOINT)
    engine = _engine(FakeServer(["htdemucs", "htdemucs_ft", "aligner", "something_else"]))
    asyncio.run(engine.refresh_options())
    assert engine.options["separate"] is True and engine.options["align"] is True
    assert engine.options["separate_demucs"] == ["htdemucs", "htdemucs_ft"]
    from app import jobs
    monkeypatch.setattr(jobs, "ENGINE", engine)
    monkeypatch.setattr(jobs, "gpu_wanted", lambda: True)
    engine.online = True
    can = {model: jobs._can_separate_on_engine(model) for model in ("htdemucs", "htdemucs_ft_2s", "htdemucs_6s", "bs_roformer")}
    assert can == {"htdemucs": True, "htdemucs_ft_2s": True, "htdemucs_6s": False, "bs_roformer": False}, \
        "a model its server does not have is left to the CPU"


def _separate_graph(audio, model, saves):
    graph = {"1": {"class_type": "LoadAudio", "inputs": {"audio": audio}},
             "2": {"class_type": "Yue2Separate", "inputs": {"audio": ["1", 0], "model": model, "shifts": 1, "overlap": 0.25}}}
    for n, stem in enumerate(saves):
        graph[str(3 + n)] = {"class_type": "SaveAudio",
                             "inputs": {"audio": ["2", stems.ENGINE_OUTPUTS.index(stem)], "filename_prefix": stem}}
    return graph


def test_a_separation_asks_only_for_the_sources_its_stems_need():
    job = translate(_separate_graph("a.flac", "htdemucs_ft", ["vocals"]))
    assert (job["path"], job["sources"], job["stems"]) == ("/separate", ["vocals"], {"3": "vocals"})
    job = translate(_separate_graph("a.flac", "htdemucs", ["instruments"]))
    assert job["sources"] == ["drums", "bass", "other"], "the instruments are everything but the voice"
    job = translate(_separate_graph("a.flac", "htdemucs_6s", ["guitar", "vocals"]))
    assert job["sources"] == ["vocals", "guitar"]


def _tone(seconds=0.5, rate=44100):
    return subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", f"sine=frequency=440:sample_rate={rate}:duration={seconds}",
                           "-f", "wav", "pipe:1"], capture_output=True, check=True).stdout


def _read(path):
    return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-f", "f32le", "pipe:1"],
                                        capture_output=True, check=True).stdout, dtype="<f4")


@pytest.mark.skipif(not shutil.which("ffmpeg"), reason="needs ffmpeg")
def test_the_stems_come_back_each_as_its_own_file(tmp_path):
    server = FakeServer(["htdemucs"])
    engine = _engine(server)
    frames = 22050
    parts = {"vocals": 0.5, "drums": 0.25, "bass": 0.125, "other": 0.9}
    server.heard = b"".join(np.full(frames * 2, level, dtype="<f4").tobytes() for level in parts.values())

    async def go():
        await engine.upload("song.wav", _tone())
        job = await _finish(engine, await engine.submit(_separate_graph("song.wav", "htdemucs", ["vocals", "instruments"])))
        assert job["status"]["status_str"] == "success", job["status"]
        return {node: await engine.download(out["audio"][0], tmp_path / f"{node}.flac") for node, out in job["outputs"].items()}
    files = asyncio.run(go())
    path, sent = server.requests[0]
    assert path == "/separate" and b"vocals,drums,bass,other" in sent and len(sent) > frames * 2 * 4, "the whole recording, in stereo"
    vocals, instruments = _read(files["3"]), _read(files["4"])
    assert len(vocals) == len(instruments) == frames * 2
    assert abs(vocals.mean() - 0.5) < 1e-3
    assert abs(instruments.max() - 1 / 1.01) < 1e-3, "turned down as a whole where it would clip"


@pytest.mark.skipif(not shutil.which("ffmpeg"), reason="needs ffmpeg")
def test_the_words_are_laid_over_what_the_engine_heard():
    """Two windows of a 40 s recording, each answering with the letters of its own stretch."""
    seconds, letters = 40, forced_align.LETTERS
    server = FakeServer(["aligner"])
    engine = _engine(server)
    windows = forced_align.windows_of(seconds * 16000)
    assert windows == [(0, 480000), (160000, 640000)]
    song = np.full((seconds * 50, len(letters)), -12.0, dtype="<f4")
    song[:, 0] = -0.01
    for n, letter in enumerate("hello"):
        at = 25 * 50 + n * 10                       # "hello" from 25 s, a letter every 0.2 s
        song[at:at + 4, 0], song[at:at + 4, letters.index(letter)] = -12.0, -0.01
    server.heard = b"".join(song[a // 320:a // 320 + forced_align.frames_of(b - a)].tobytes() for a, b in windows)
    graph = {"1": {"class_type": "LoadAudio", "inputs": {"audio": "voice.wav"}},
             "2": {"class_type": "Yue2Align", "inputs": {"audio": ["1", 0], "lyrics": "[Verse]\nhello"}},
             "3": {"class_type": "PreviewAny", "inputs": {"source": ["2", 0]}}}

    async def go():
        await engine.upload("voice.wav", _tone(seconds, 16000))
        return await _finish(engine, await engine.submit(graph))
    job = asyncio.run(go())
    assert job["status"]["status_str"] == "success", job["status"]
    line = json.loads(job["outputs"]["3"]["text"][0])["lines"][0]
    assert line["text"] == "hello" and abs(line["start"] - 25.0) < 0.1
    assert b"0:480000,160000:640000" in server.requests[0][1]


def test_an_answer_that_does_not_fit_the_recording_is_refused():
    with pytest.raises(forced_align.ForcedAlignError, match="does not fit"):
        forced_align.split_windows(np.zeros(28 * 10, dtype="<f4"), [(0, 480000)])


def test_the_lora_folder_is_read_again_only_when_it_changed(monkeypatch, tmp_path):
    """The server logs every LoRA as it reads them, and the options are looked at every few minutes."""
    monkeypatch.setattr(config, "CHECKPOINT", config.CHECKPOINT)
    monkeypatch.setattr(config, "MODELS_DIR", tmp_path)
    loras = tmp_path / "loras"
    loras.mkdir()
    for name in (config.INSTRUMENTAL_LORA, "style.safetensors"):
        (loras / name).write_bytes(b"x")
    (loras / "notes.txt").write_text("not a LoRA")
    rescans = []
    server = FakeServer()

    def counting(request):
        if request.url.path == "/adapters/rescan":
            rescans.append(1)
        return server(request)
    engine = _engine(counting)

    async def go():
        await engine.refresh_status()
        await engine.refresh_options()      # the server's own list has both: nothing to read
        await engine.refresh_options()
        assert not rescans
        (loras / "new.safetensors").write_bytes(b"y")
        await engine.refresh_options()      # a new file
        assert len(rescans) == 1
        await engine.refresh_options()
        assert len(rescans) == 1
        (loras / "new.safetensors").unlink()
        await engine.refresh_options()      # one taken away
        assert len(rescans) == 2
    asyncio.run(go())


def test_a_lora_added_before_the_app_started_is_read_at_its_first_look(monkeypatch, tmp_path):
    monkeypatch.setattr(config, "CHECKPOINT", config.CHECKPOINT)
    monkeypatch.setattr(config, "MODELS_DIR", tmp_path)
    (tmp_path / "loras").mkdir()
    (tmp_path / "loras" / "unlisted.safetensors").write_bytes(b"x")
    rescans = []
    server = FakeServer()

    def counting(request):
        if request.url.path == "/adapters/rescan":
            rescans.append(1)
        return server(request)
    engine = _engine(counting)
    asyncio.run(engine.refresh_options())
    assert len(rescans) == 1


def test_a_plan_comes_back_as_comfyuis_history_would_have_it():
    server = FakeServer()
    engine = _engine(server)

    async def go():
        pid = await engine.submit(build_plan_graph(TAKE))
        return await _finish(engine, pid)
    job = asyncio.run(go())
    assert job["status"]["status_str"] == "success"
    assert extract_text_output(job, "YuE2GenerateABC", "PreviewAny") == "X:1\nK:D\n|abc|"
    path, sent = server.requests[0]
    assert path == "/plan" and json.loads(sent)["lm_seed"] == 42


def test_a_transcription_takes_its_upload_with_it():
    server = FakeServer()
    engine = _engine(server)

    async def go():
        name = (await engine.upload("tune.wav", b"audio-bytes"))["name"]
        pid = await engine.submit(build_transcribe_graph(name, "melody"))
        return await _finish(engine, pid)
    job = asyncio.run(go())
    assert extract_text_output(job, "SheetSage2AudioToABC", "PreviewAny") == "X:1\nK:G\n|GAB|"
    path, sent = server.requests[0]
    assert path == "/transcribe" and b"audio-bytes" in sent and b"melody_only" in sent


@pytest.mark.skipif(not shutil.which("ffmpeg"), reason="needs ffmpeg")
def test_a_recording_it_cannot_read_is_made_a_wav_first():
    engine = _engine(FakeServer())
    flac = subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "sine=frequency=440:duration=0.3",
                           "-c:a", "flac", "-f", "flac", "pipe:1"], capture_output=True, check=True).stdout
    asyncio.run(engine.upload("tune.flac", flac))
    assert engine.uploads["tune.flac"][:4] == b"RIFF"


@pytest.mark.skipif(not shutil.which("ffmpeg"), reason="needs ffmpeg")
def test_a_render_comes_down_as_levelled_flac(tmp_path):
    engine = _engine(FakeServer())
    dest = tmp_path / "take.flac"

    async def go():
        pid = await engine.submit(build_render_graph(TAKE))
        job = await _finish(engine, pid)
        item = extract_audio_item(job, "SaveAudioAdvanced")
        await engine.download(item, dest)
        return job, item
    job, item = asyncio.run(go())
    assert item["type"] == "yue2cpp"
    probe = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_name,sample_fmt,sample_rate",
                            "-of", "json", str(dest)], capture_output=True, text=True, check=True)
    stream = json.loads(probe.stdout)["streams"][0]
    assert stream["codec_name"] == "flac" and stream["sample_fmt"] == "s16" and stream["sample_rate"] == "48000"
    # The fake's audio peaks at +3 dB over full scale; the guard brought it under the ceiling.
    peak = subprocess.run(["ffmpeg", "-v", "info", "-i", str(dest), "-af", "astats=measure_overall=Peak_level",
                           "-f", "null", "-"], capture_output=True, text=True).stderr
    level = float([l for l in peak.splitlines() if "Peak level dB" in l][-1].split(":")[-1])
    assert level <= config.PEAK_CEILING_DB + 0.3


def test_a_song_heard_while_it_is_written_asks_for_its_pieces_and_fetches_them():
    from app import early
    from app.jobs import with_early

    class Writing(FakeServer):
        looks = 0

        def __call__(self, request):
            ask = request.url.params
            if request.url.path == "/job" and ask.get("piece"):
                return httpx.Response(200, content=_wav_f32(2.0), headers={"content-type": "audio/wav"})
            if request.url.path == "/job" and not ask.get("result") and not ask.get("cancel"):
                self.looks += 1
                return httpx.Response(200, json={"status": "running" if self.looks < 4 else "done",
                                                 "pieces": [{"start": 0.0, "end": 2.0}] if self.looks > 1 else []})
            return super().__call__(request)

    assert "early" not in translate(build_render_graph(TAKE))["body"]
    graph = with_early(build_render_graph(TAKE), TAKE)
    asked, plain = translate(graph)["body"], translate(build_render_graph(TAKE))["body"]
    assert asked.pop("early") == {"steps": 16, "first": 12.0, "expected": pytest.approx(120, abs=120), "tail": 5.0}
    assert asked == plain                    # the take itself is asked for as ever
    engine = _engine(Writing())
    engine.POLL_EARLY = 0.01

    async def go():
        pid = await engine.submit(graph)
        await _finish(engine, pid)
        pieces = engine.pieces(pid)
        return pieces, early.read(await engine.piece(pid, pieces[0]))
    pieces, sound = asyncio.run(go())
    assert [(p["n"], p["start"], p["end"]) for p in pieces] == [(0, 0.0, 2.0)]
    assert sound.shape == (96000, 2) and abs(sound).max() <= 32768 * 10 ** ((config.PEAK_CEILING_DB + 0.3) / 20)
    assert not list(engine._scratch.glob("*-0.*"))


def test_a_failed_job_reports_the_engines_own_words():
    class Failing(FakeServer):
        def __call__(self, request):
            if request.url.path == "/job" and not request.url.params.get("result"):
                return httpx.Response(200, json={"status": "failed"})
            return super().__call__(request)
    engine = _engine(Failing())

    async def go():
        pid = await engine.submit(build_plan_graph(TAKE))
        await asyncio.sleep(0)
        engine._handle_log("[Server] Plan job 0000000000000000: {")
        engine._handle_log("[Plan] FATAL: cot must be full or melody to write a score")
        return await _finish(engine, pid)
    job = asyncio.run(go())
    assert job["status"]["status_str"] == "error"
    assert "cot must be full" in json.dumps(job["status"]["messages"])


def test_the_log_moves_the_progress_of_the_job_it_is_on():
    engine = _engine(FakeServer())
    pid = "p1"
    engine.progress[pid] = {"stage": None, "frac": 0.0, "value": None, "max": None, "kind": "render",
                            "started": 0, "executing": False, "stages": list(engine_cpp.STAGES["render"])}
    engine.server_ids[pid] = "abc123"
    engine._tasks[pid] = None
    engine._handle_log("[NAR] Step 3/32, 70 ms")               # before its job opened: someone else's
    assert engine.progress[pid]["stage"] is None
    engine._handle_log("[Server] Job abc123: {")
    assert engine.has_started(pid)
    engine._handle_log("[AR] Semantic 300/750")
    assert engine.progress[pid]["stage"] == "YuE2GenerateMusic" and engine.progress[pid]["frac"] == 0.4
    engine._handle_log("[NAR] Step 16/32, 73 ms")
    snap = engine.snapshot(pid)
    assert snap["label"] == "Rendering audio" and 0 < snap["progress"] < 1
    engine._handle_log("CUDA error: out of memory")
    assert engine.oom_at > 0


def test_the_engine_is_chosen_by_its_kind():
    assert isinstance(engine_cpp.make_engine("http://x", "yue2cpp"), CppEngine)
    assert not isinstance(engine_cpp.make_engine("http://x", "comfyui"), CppEngine)


# ------------------------------------------------------------------ Gemma beside it, in Ollama
from app import artwork  # noqa: E402
from app.jobs import _gemma_graph, build_lyrics_graph  # noqa: E402

LYRICS_RECORD = {"brief": "a harbour at night", "style": "folk", "structure": "verse-chorus", "seed": 9}


def test_a_lyric_draft_becomes_a_chat_with_its_sampling():
    job = translate(build_lyrics_graph(LYRICS_RECORD))
    assert job["kind"] == "text" and len(job["asks"]) == 1
    ask = job["asks"][0]
    assert "harbour" in ask["prompt"] and ask["output"] == "3"
    assert ask["options"]["temperature"] == 0.8 and ask["options"]["seed"] == 9
    assert ask["options"]["repeat_penalty"] == 1.05 and ask["options"]["num_predict"] == 900


def test_a_greedy_prompt_stays_greedy():
    ask = translate(_gemma_graph("Name three colours.", [], 60))["asks"][0]
    assert ask["options"] == {"num_predict": 60, "temperature": 0.0, "top_k": 1}


def test_listening_to_a_recording_needs_comfyui():
    with pytest.raises(RuntimeError, match="ComfyUI engine"):
        translate(_gemma_graph("What style is this?", ["clip.wav"], 180))


class FakeOllama:
    def __init__(self, models=("gemma4:e4b-it-qat",)):
        self.models = list(models)
        self.asked = []

    def __call__(self, request):
        if request.url.path == "/api/tags":
            return httpx.Response(200, json={"models": [{"name": m, "model": m} for m in self.models]})
        if request.url.path == "/api/chat":
            body = json.loads(request.content)
            self.asked.append(body)
            return httpx.Response(200, json={"message": {"role": "assistant", "content": "  [Verse]\nLights on the water  "}})
        return httpx.Response(404)


def _with_gemma(server, ollama):
    engine = _engine(server)
    engine.llm_model = "gemma4:e4b-it-qat"
    engine.llm = httpx.AsyncClient(base_url="http://gemma", transport=httpx.MockTransport(ollama))
    return engine


def test_gemma_is_offered_only_when_ollama_has_the_model(monkeypatch):
    monkeypatch.setattr(config, "CHECKPOINT", config.CHECKPOINT)
    engine = _with_gemma(FakeServer(), FakeOllama(models=()))
    asyncio.run(engine.refresh_options())
    assert engine.options["lyrics"] is False
    engine.llm = httpx.AsyncClient(base_url="http://gemma", transport=httpx.MockTransport(FakeOllama()))
    asyncio.run(engine.refresh_status())
    assert engine.options["lyrics"] is True
    monkeypatch.setattr(artwork, "engine_options", lambda: engine.options)
    assert artwork.gemma_ready()


def test_without_ollama_gemma_is_not_offered(monkeypatch):
    monkeypatch.setattr(config, "CHECKPOINT", config.CHECKPOINT)
    engine = _engine(FakeServer())
    asyncio.run(engine.refresh_options())
    assert engine.options["lyrics"] is False


def test_a_draft_comes_back_as_comfyuis_history_would_have_it():
    ollama = FakeOllama()
    engine = _with_gemma(FakeServer(), ollama)

    async def go():
        pid = await engine.submit(build_lyrics_graph(LYRICS_RECORD))
        return await _finish(engine, pid)
    job = asyncio.run(go())
    assert job["status"]["status_str"] == "success"
    assert extract_text_output(job, "TextGenerate", "PreviewAny") == "[Verse]\nLights on the water"
    sent = ollama.asked[0]
    # Unloaded as soon as it has answered, and not thinking aloud first.
    assert sent["keep_alive"] == 0 and sent["think"] is False and sent["stream"] is False
    assert sent["model"] == "gemma4:e4b-it-qat"


def test_a_picture_description_goes_to_gemma_too():
    take = {"id": "t1", "title": "Harbour", "style": "folk", "lyrics": "[verse]\nla"}
    job = translate(artwork.describe_graph(take, 5))
    assert job["kind"] == "text" and job["asks"][0]["options"]["seed"] == 5


def test_the_page_sends_familiar_when_the_engine_has_no_harmony_control():
    """The form starts at Varied: on yue2.cpp the slider is off, and a song must still be made, at Familiar."""
    from pathlib import Path
    js = (Path(__file__).resolve().parents[1] / "app" / "static" / "app.js").read_text(encoding="utf-8")
    helper = js[js.index("function harmonyStep() {"):js.index("function paintHarmony() {")]
    assert "harmony_available === false" in helper and "return 0;" in helper


# ------------------------------------------------------------------ FLUX.2 klein beside it
import base64  # noqa: E402

PNG = base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg==")


class FakePictures:
    def __init__(self, files=("diffusion_models/flux-2-klein-4b-fp8.safetensors", "text_encoders/Qwen3-4B-Q8_0.gguf",
                              "vae/flux2-vae.safetensors")):
        self.files = list(files)
        self.calls = []

    def __call__(self, request):
        path = request.url.path
        self.calls.append((path, json.loads(request.content) if request.content else None))
        if path == "/sdcpp/v1/model-files":
            return httpx.Response(200, json={"files": [{"id": f} for f in self.files]})
        if path in ("/sdcpp/v1/models/load", "/sdcpp/v1/models/unload", "/sdcpp/v1/models/refresh"):
            return httpx.Response(200, json={"state": "ready"})
        if path == "/sdcpp/v1/img_gen":
            return httpx.Response(202, json={"id": "job_1", "status": "queued"})
        if path == "/sdcpp/v1/jobs/job_1":
            return httpx.Response(200, json={"status": "completed",
                                             "result": {"images": [{"index": 0, "b64_json": base64.b64encode(PNG).decode()}]}})
        return httpx.Response(404)


def _with_pictures(server, pictures):
    engine = _engine(server)
    engine.pictures = httpx.AsyncClient(base_url="http://pictures", transport=httpx.MockTransport(pictures))
    return engine


def test_a_klein_picture_becomes_a_picture_request(monkeypatch):
    monkeypatch.setattr(artwork, "engine_options", lambda: {"klein": {"4b": ["flux-2-klein-4b-fp8.safetensors", "Qwen3-4B-Q8_0.gguf"]}})
    job = translate(artwork.picture_graph("a paper crown on a rooftop", 77, "yeufonic/picture-t1"))
    assert job["kind"] == "picture" and job["recipe"] == "flux2-klein-4b"
    assert job["files"] == {"diffusion_model": "diffusion_models/flux-2-klein-4b-fp8.safetensors",
                            "llm": "text_encoders/Qwen3-4B-Q8_0.gguf", "vae": "vae/flux2-vae.safetensors"}
    body = job["body"]
    assert "paper crown" in body["prompt"] and body["seed"] == 77 and (body["width"], body["height"]) == (1024, 1024)
    assert body["sample_params"]["sample_steps"] == artwork.LOCAL_STEPS and body["sample_params"]["sample_method"] == "euler"
    assert body["sample_params"]["guidance"]["txt_cfg"] == 1.0


def test_the_9b_has_its_own_recipe(monkeypatch):
    monkeypatch.setattr(artwork, "engine_options", lambda: {"klein": {"9b": ["flux-2-klein-9b-fp8.safetensors", "Qwen3-8B-Q8_0.gguf"]}})
    monkeypatch.setattr(artwork, "get_setting", lambda key, default=None: "9b" if key == "art.klein" else default)
    assert translate(artwork.picture_graph("x", 1, "p"))["recipe"] == "flux2-klein-9b"


def test_flux3_klein_becomes_a_flux3_picture_request(monkeypatch):
    monkeypatch.setattr(artwork, "engine_options",
                        lambda: {"klein": {"flux3": ["flux3-image-klein-Q8_0.gguf", "Qwen3VL-4B-Instruct-Q4_K_M.gguf"]}})
    monkeypatch.setattr(artwork, "get_setting", lambda key, default=None: "flux3" if key == "art.klein" else default)
    job = translate(artwork.picture_graph("a neon diner in the rain", 99, "yeufonic/picture-t1", as_given=True))
    assert job["kind"] == "picture" and job["recipe"] == "flux3-klein"
    assert job["files"] == {"diffusion_model": "diffusion_models/flux3-image-klein-Q8_0.gguf",
                            "llm": "text_encoders/Qwen3VL-4B-Instruct-Q4_K_M.gguf",
                            "vae": "vae/flux2-vae.safetensors"}
    body = job["body"]
    assert body["prompt"] == "a neon diner in the rain" and body["seed"] == 99
    assert (body["width"], body["height"]) == (1024, 1024)
    assert body["sample_params"]["sample_steps"] == artwork.FLUX3_STEPS
    assert body["sample_params"]["sample_method"] == "euler"
    assert body["sample_params"]["guidance"]["txt_cfg"] == 1.0


def test_fibo2_is_still_refused_on_yue2cpp(monkeypatch):
    monkeypatch.setattr(artwork, "engine_options",
                        lambda: {"klein": {"fibo2": ["fibo2_dev_int8_convrot.safetensors", "qwen3vl_4b_int8_convrot.safetensors"]}})
    monkeypatch.setattr(artwork, "get_setting", lambda key, default=None: "fibo2" if key == "art.klein" else default)
    with pytest.raises(RuntimeError, match="ComfyUI engine"):
        translate(artwork.picture_graph("a lighthouse", 1, "p", as_given=True))


def test_flux3_is_offered_with_gguf_weights_and_respects_server_recipes(monkeypatch):
    monkeypatch.setattr(config, "CHECKPOINT", config.CHECKPOINT)

    class PicturesWithRecipes(FakePictures):
        def __init__(self, files, recipes=("flux2-klein-4b", "flux2-klein-9b", "flux3-klein")):
            super().__init__(files=files)
            self.recipes = list(recipes)

        def __call__(self, request):
            if request.url.path == "/sdcpp/v1/recipes":
                return httpx.Response(200, json={"recipes": [{"id": r} for r in self.recipes]})
            return super().__call__(request)

    # ComfyUI's fused-QKV int8-convrot FLUX 3 file alone is not offered on yue2.cpp
    comfy_only = PicturesWithRecipes(files=("diffusion_models/flux3-image-klein-int8-convrot.safetensors",
                                            "text_encoders/Qwen3VL-4B-Instruct-Q4_K_M.gguf",
                                            "vae/flux2-vae.safetensors"))
    engine = _with_pictures(FakeServer(), comfy_only)
    asyncio.run(engine.refresh_options())
    assert engine.options["pictures"] is False and engine.options["klein"] == {}

    # GGUF model + Qwen3VL (no hyphen) or Qwen3-VL (unsloth hyphen) encoder + shared VAE -> offered
    gguf_files = ("diffusion_models/flux3-image-klein-Q8_0.gguf",
                  "text_encoders/Qwen3-VL-4B-Instruct-Q4_K_M.gguf",
                  "vae/flux2-vae.safetensors")
    engine.pictures = httpx.AsyncClient(base_url="http://pictures",
                                        transport=httpx.MockTransport(PicturesWithRecipes(files=gguf_files)))
    asyncio.run(engine.refresh_options())
    assert engine.options["pictures"] is True
    assert engine.options["klein"] == {"flux3": ["flux3-image-klein-Q8_0.gguf", "Qwen3-VL-4B-Instruct-Q4_K_M.gguf"]}

    # Older server without the flux3-klein recipe -> not offered even when files exist
    old_server = PicturesWithRecipes(files=gguf_files, recipes=("flux2-klein-4b", "flux2-klein-9b"))
    engine.pictures = httpx.AsyncClient(base_url="http://pictures", transport=httpx.MockTransport(old_server))
    asyncio.run(engine.refresh_options())
    assert engine.options["pictures"] is False and "flux3" not in engine.options["klein"]

    # ComfyUI's int8-convrot Qwen3-VL encoder also works as a fallback beside a GGUF FLUX 3 model
    shared_enc = PicturesWithRecipes(files=("diffusion_models/flux3-image-klein-Q8_0.gguf",
                                            "text_encoders/qwen3vl_4b_int8_convrot.safetensors",
                                            "vae/flux2-vae.safetensors"))
    engine.pictures = httpx.AsyncClient(base_url="http://pictures", transport=httpx.MockTransport(shared_enc))
    asyncio.run(engine.refresh_options())
    assert engine.options["klein"] == {"flux3": ["flux3-image-klein-Q8_0.gguf", "qwen3vl_4b_int8_convrot.safetensors"]}


def test_a_flux3_picture_is_drawn_then_unloaded(tmp_path, monkeypatch):
    monkeypatch.setattr(artwork, "engine_options",
                        lambda: {"klein": {"flux3": ["flux3-image-klein-Q8_0.gguf", "Qwen3VL-4B-Instruct-Q4_K_M.gguf"]}})
    monkeypatch.setattr(artwork, "get_setting", lambda key, default=None: "flux3" if key == "art.klein" else default)
    pictures = FakePictures(files=("diffusion_models/flux3-image-klein-Q8_0.gguf",
                                   "text_encoders/Qwen3VL-4B-Instruct-Q4_K_M.gguf",
                                   "vae/flux2-vae.safetensors"))
    engine = _with_pictures(FakeServer(), pictures)
    dest = tmp_path / "flux3.png"

    async def go():
        pid = await engine.submit(artwork.picture_graph("a tin roof at dusk", 12, "yeufonic/picture-t1", as_given=True))
        job = await _finish(engine, pid)
        item = next(out["images"][0] for out in job["outputs"].values() if out.get("images"))
        await engine.download(item, dest)
        return job
    job = asyncio.run(go())
    assert job["status"]["status_str"] == "success"
    assert dest.read_bytes() == PNG
    load_call = next(payload for path, payload in pictures.calls if path == "/sdcpp/v1/models/load")
    gen_call = next(payload for path, payload in pictures.calls if path == "/sdcpp/v1/img_gen")
    assert load_call["recipe"] == "flux3-klein"
    assert gen_call["sample_params"]["sample_steps"] == 16 and gen_call["seed"] == 12
    assert pictures.calls[-1][0] == "/sdcpp/v1/models/unload"


def test_klein_is_offered_only_with_a_model_an_encoder_it_reads_and_the_vae(monkeypatch):
    monkeypatch.setattr(config, "CHECKPOINT", config.CHECKPOINT)
    engine = _with_pictures(FakeServer(), FakePictures(files=("diffusion_models/flux-2-klein-4b-fp8.safetensors",
                                                              "text_encoders/qwen_3_4b_fp4_flux2.safetensors",
                                                              "vae/flux2-vae.safetensors")))
    asyncio.run(engine.refresh_options())
    assert engine.options["pictures"] is False       # ComfyUI's encoder alone: the server cannot read it
    engine.pictures = httpx.AsyncClient(base_url="http://pictures", transport=httpx.MockTransport(FakePictures()))
    asyncio.run(engine.refresh_status())
    assert engine.options["pictures"] is True
    assert engine.options["klein"] == {"4b": ["flux-2-klein-4b-fp8.safetensors", "Qwen3-4B-Q8_0.gguf"]}


def test_a_picture_is_drawn_then_its_model_let_go(tmp_path, monkeypatch):
    monkeypatch.setattr(artwork, "engine_options", lambda: {"klein": {"4b": ["flux-2-klein-4b-fp8.safetensors", "Qwen3-4B-Q8_0.gguf"]}})
    pictures = FakePictures()
    engine = _with_pictures(FakeServer(), pictures)
    dest = tmp_path / "picture.png"

    async def go():
        pid = await engine.submit(artwork.picture_graph("a lighthouse", 5, "yeufonic/picture-t1"))
        job = await _finish(engine, pid)
        item = next(out["images"][0] for out in job["outputs"].values() if out.get("images"))
        await engine.download(item, dest)
        return job
    job = asyncio.run(go())
    assert job["status"]["status_str"] == "success"
    assert dest.read_bytes() == PNG
    order = [path for path, _ in pictures.calls]
    assert order[0] == "/sdcpp/v1/models/load" and order[1] == "/sdcpp/v1/img_gen" and order[-1] == "/sdcpp/v1/models/unload"


def test_a_failed_picture_still_lets_go_of_its_model(monkeypatch):
    monkeypatch.setattr(artwork, "engine_options", lambda: {"klein": {"4b": ["flux-2-klein-4b-fp8.safetensors", "Qwen3-4B-Q8_0.gguf"]}})

    class Refusing(FakePictures):
        def __call__(self, request):
            if request.url.path == "/sdcpp/v1/img_gen":
                self.calls.append((request.url.path, None))
                return httpx.Response(400, json={"error": "too big"})
            return super().__call__(request)
    pictures = Refusing()
    engine = _with_pictures(FakeServer(), pictures)

    async def go():
        pid = await engine.submit(artwork.picture_graph("x", 5, "p"))
        return await _finish(engine, pid)
    job = asyncio.run(go())
    assert job["status"]["status_str"] == "error" and "refused" in json.dumps(job["status"]["messages"])
    assert pictures.calls[-1][0] == "/sdcpp/v1/models/unload"


def test_a_picture_waits_for_one_that_stepped_aside(monkeypatch):
    """A picture cancelled for song work may go on drawing on the server, which refuses another load until it is done
    ("model_busy"); the next picture waits for it rather than failing."""
    monkeypatch.setattr(artwork, "engine_options", lambda: {"klein": {"4b": ["flux-2-klein-4b-fp8.safetensors", "Qwen3-4B-Q8_0.gguf"]}})

    class Slow(FakePictures):
        """Draws for a few polls whatever it is told; while a job is drawing it refuses a load, as the real one does."""
        def __init__(self):
            super().__init__()
            self.drawing = 0
            self.jobs = 0

        def __call__(self, request):
            path = request.url.path
            if path == "/sdcpp/v1/models/load" and self.drawing:
                self.calls.append((path, "busy"))
                return httpx.Response(409, json={"code": "model_busy", "error": "Finish or cancel pending generation jobs"})
            if path == "/sdcpp/v1/img_gen":
                self.calls.append((path, None))
                self.jobs += 1
                self.drawing = 3
                return httpx.Response(202, json={"id": f"job_{self.jobs}", "status": "queued"})
            if path.startswith("/sdcpp/v1/jobs/") and path.endswith("/cancel"):
                self.calls.append((path, None))
                return httpx.Response(200, json={"status": "cancelling"})   # and draws on regardless
            if path.startswith("/sdcpp/v1/jobs/job_"):
                self.calls.append((path, None))
                self.drawing = max(0, self.drawing - 1)
                if self.drawing:
                    return httpx.Response(200, json={"status": "generating"})
                return httpx.Response(200, json={"status": "completed",
                                                 "result": {"images": [{"index": 0, "b64_json": base64.b64encode(PNG).decode()}]}})
            return super().__call__(request)

    pictures = Slow()
    engine = _with_pictures(FakeServer(), pictures)
    engine.POLL = engine.BUSY_WAIT = 0.01

    async def go():
        first = await engine.submit(artwork.picture_graph("a kite", 5, "p1"))
        while not engine.server_ids.get(first):
            await asyncio.sleep(0.005)
        await engine.cancel(first)                      # stepped aside: the app no longer waits for it
        engine.forget(first)
        second = await engine.submit(artwork.picture_graph("a harbour", 6, "p2"))
        return await _finish(engine, second)
    job = asyncio.run(go())
    assert job["status"]["status_str"] == "success"
    loads = [i for i, (path, _) in enumerate(pictures.calls) if path == "/sdcpp/v1/models/load"]
    unloads = [i for i, (path, _) in enumerate(pictures.calls) if path == "/sdcpp/v1/models/unload"]
    assert unloads and unloads[0] < loads[1]             # the first let go of its model before the second loaded


def test_a_file_put_in_after_the_server_started_is_looked_for_again(monkeypatch):
    """The server lists its files when it starts; a load naming one added since is refused, so it looks again."""
    monkeypatch.setattr(artwork, "engine_options", lambda: {"klein": {"4b": ["flux-2-klein-4b-fp8.safetensors", "Qwen3-4B-Q4_K_M.gguf"]}})

    class Late(FakePictures):
        refreshed = False

        def __call__(self, request):
            if request.url.path == "/sdcpp/v1/models/refresh":
                self.refreshed = True
            if request.url.path == "/sdcpp/v1/models/load" and not self.refreshed:
                self.calls.append((request.url.path, None))
                return httpx.Response(400, json={"code": "invalid_model_config", "error": "unknown model or incorrect category: llm"})
            return super().__call__(request)
    pictures = Late()
    engine = _with_pictures(FakeServer(), pictures)

    async def go():
        pid = await engine.submit(artwork.picture_graph("x", 5, "p"))
        return await _finish(engine, pid)
    assert asyncio.run(go())["status"]["status_str"] == "success"
    assert [p for p, _ in pictures.calls][:3] == ["/sdcpp/v1/models/load", "/sdcpp/v1/models/refresh", "/sdcpp/v1/models/load"]


def test_settings_say_when_the_chosen_klein_cannot_draw():
    from pathlib import Path
    js = (Path(__file__).resolve().parents[1] / "app" / "static" / "app.js").read_text(encoding="utf-8")
    note = js[js.index("function paintKleinFallback() {"):]
    note = note[:note.index("\n}\n")]
    assert "have.indexOf(chosen) < 0" in note and "draws." in note
    # FLUX 3 klein names its GGUF requirement on yue2.cpp; FIBO 2.0 is still said not to draw with yue2.cpp
    assert "FLUX 3 klein is not set up here" in note
    assert "fibo2: t('FIBO 2.0')" in js and "FIBO 2.0 does not draw with the yue2.cpp engine" in note


def test_a_song_too_long_for_a_small_context_says_how_much_fits(monkeypatch):
    """On the compact and low-VRAM models the score, words and style share an 8192 context with the music."""
    from app import jobs, score
    monkeypatch.setattr(score, "estimate", lambda abc: {"seconds": 240.0, "bars": 80, "bpm": 90})
    take = {"abc": "X:1\nK:C\n" + "z8|" * 1300, "lyrics": "la " * 400, "style": "pop", "max_duration": 360}
    monkeypatch.setattr(jobs, "ENGINE", type("E", (), {"context": lambda self: 8192})())
    room = jobs.context_room(take)
    prompt = sum(len(x.encode()) for x in (take["abc"], take["lyrics"], "pop"))
    assert room == round((8192 - engine_cpp.PROMPT_FRAME - prompt - 1) / engine_cpp.FRAME_RATE) and room < 240
    assert jobs.context_room({**take, "max_duration": room}) is None       # capped to what fits: nothing to say
    monkeypatch.setattr(jobs, "ENGINE", type("E", (), {"context": lambda self: engine_cpp.CONTEXT})())
    assert jobs.context_room(take) is None                                  # the full context holds it
    monkeypatch.setattr(jobs, "ENGINE", object())
    assert jobs.context_room(take) is None                                  # ComfyUI

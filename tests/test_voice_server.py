"""The voice service's training steps, with RVC and the separator stood in: the order, and that each gets its input.

It runs in its own image, so here its heavy parts are replaced and only its own code is run.
"""
import importlib.util
import pathlib

import pytest

SERVER = pathlib.Path(__file__).resolve().parent.parent / "voice" / "server.py"


@pytest.fixture
def server(tmp_path, monkeypatch):
    monkeypatch.setenv("VOICES_DIR", str(tmp_path / "voices"))
    spec = importlib.util.spec_from_file_location("voice_server", SERVER)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    monkeypatch.setattr(module, "LOGS", tmp_path / "logs")
    monkeypatch.setattr(module, "ASSETS", tmp_path / "assets")
    return module


def test_the_minutes_are_shared_equally_and_a_short_song_gives_all_it_has(server):
    assert server.share_out([300, 300, 300], 600) == [200, 200, 200]
    shares = server.share_out([60, 400, 400], 600)        # the short song gives its 60 s, the others 270 s each
    assert shares[0] == 60 and abs(shares[1] - 270) < 1e-6 and abs(shares[2] - 270) < 1e-6
    assert server.share_out([30, 40], 600) == [30, 40]     # less than asked for: all of it
    assert server.share_out([0, 100], 50) == [0, 50]


def test_an_excerpt_holds_its_share_of_singing_around_the_middle(server):
    np = pytest.importorskip("numpy")
    mask = np.array([0, 1, 1, 0, 1, 1, 1, 0, 0, 1], dtype=bool)
    a, b = server.excerpt_with(mask, 3)
    assert int(mask[a:b].sum()) == 3 and a <= 5 <= b
    a, b = server.excerpt_with(mask, 99)
    assert (a, b) == (0, len(mask))


def test_training_separates_each_recording_then_runs_the_steps(server, tmp_path, monkeypatch):
    np = pytest.importorskip("numpy")
    soundfile = pytest.importorskip("soundfile")      # in the voice image; not every test image has it
    sources = []
    for name in ("one.flac", "two.flac"):
        path = tmp_path / name
        path.write_bytes(b"audio")
        sources.append(str(path))
    separated, steps = [], []
    monkeypatch.setattr(server, "separate", lambda source, out: separated.append(source.name) or (source, source))
    tone = (np.sin(np.linspace(0, 2000, 44100 * 4)) * 0.3).astype("float32")
    monkeypatch.setattr(server, "mono", lambda source, dest: soundfile.write(str(dest), tone, 44100))

    def run(args, job=None, log=None):
        steps.append(pathlib.Path(args[0]).name)
        raise RuntimeError("stop here")       # the first RVC step: enough to know everything before it worked

    monkeypatch.setattr(server, "run", run)
    job = {"state": "running"}
    with pytest.raises(RuntimeError, match="stop here"):
        server.train(job, "v1", sources, True, 2, minutes=0.05)     # 3 s of singing, shared across two songs
    assert separated == ["one.flac", "two.flac"]
    assert steps == ["core.py"]
    staged = sorted((tmp_path / "voices" / "v1" / "work" / "trainset").iterdir())
    assert [p.name for p in staged] == ["000.wav", "001.wav"]
    assert all(abs(soundfile.info(str(p)).duration - 1.5) < 0.1 for p in staged)
    assert job["singing_seconds"] == 3


def test_a_stop_before_a_recording_is_separated_ends_the_run(server, tmp_path, monkeypatch):
    path = tmp_path / "one.flac"
    path.write_bytes(b"audio")
    monkeypatch.setattr(server, "separate", lambda source, out: pytest.fail("separated after a stop"))
    with pytest.raises(server.Stopped):
        server.train({"state": "running", "stop": True}, "v2", [str(path)], True, 2)


def test_the_reason_is_the_last_error_line(server, tmp_path):
    log = tmp_path / "train.log"
    log.write_text("starting\nTraceback (most recent call last):\n  File x\nRuntimeError: DataLoader worker exited\n"
                   "UserWarning: something\n")
    assert server._reason(log) == "RuntimeError: DataLoader worker exited"


def test_the_converted_vocal_is_lifted_to_the_rendered_ones_presence_and_level(server, tmp_path):
    np = pytest.importorskip("numpy")
    soundfile = pytest.importorskip("soundfile")
    pytest.importorskip("scipy")
    rate = 44100
    t = np.arange(rate * 4) / rate
    bright = (0.3 * np.sin(2 * np.pi * 400 * t) + 0.15 * np.sin(2 * np.pi * 4000 * t)).astype("float32")
    dull = (0.1 * np.sin(2 * np.pi * 400 * t) + 0.01 * np.sin(2 * np.pi * 4000 * t)).astype("float32")
    soundfile.write(str(tmp_path / "rendered.wav"), bright, rate)
    soundfile.write(str(tmp_path / "sung.wav"), dull, rate)
    server.settle(tmp_path / "rendered.wav", tmp_path / "sung.wav")
    settled, _ = soundfile.read(str(tmp_path / "sung.wav"), dtype="float32")
    assert server._presence(settled, rate) > server._presence(dull, rate) + 3
    assert abs(20 * np.log10(server._loudness(settled, rate) / server._loudness(bright, rate))) < 1.5


def test_on_a_mac_mps_fallback_is_enabled_and_extract_follows_preprocess(tmp_path, monkeypatch):
    np = pytest.importorskip("numpy")
    soundfile = pytest.importorskip("soundfile")
    monkeypatch.setenv("PYTORCH_ENABLE_MPS_FALLBACK", "")
    monkeypatch.delenv("PYTORCH_ENABLE_MPS_FALLBACK")
    monkeypatch.setenv("VOICE_DEVICE", "mps")
    monkeypatch.setenv("VOICES_DIR", str(tmp_path / "voices"))
    spec = importlib.util.spec_from_file_location("voice_server_mac", SERVER)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    monkeypatch.setattr(module, "LOGS", tmp_path / "logs")
    monkeypatch.setattr(module, "ASSETS", tmp_path / "assets")
    import os
    assert module.DEVICE == "mps"
    assert os.environ["PYTORCH_ENABLE_MPS_FALLBACK"] == "1"
    source = tmp_path / "one.flac"
    source.write_bytes(b"audio")
    commands = []
    tone = (np.sin(np.linspace(0, 2000, 44100 * 4)) * 0.3).astype("float32")
    monkeypatch.setattr(module, "mono", lambda src, dest: soundfile.write(str(dest), tone, 44100))

    def run(args, job=None, log=None):
        commands.append(args)
        if args[:2] == ["core.py", "preprocess"]:
            sliced = module.LOGS / "v-v1" / "sliced_audios"
            sliced.mkdir(parents=True, exist_ok=True)
            for i in range(3):
                soundfile.write(str(sliced / f"0_{i}.wav"), tone[:4410], 44100)
        elif args[:2] == ["core.py", "extract"]:
            raise RuntimeError("stop here")

    monkeypatch.setattr(module, "run", run)
    real_separate = module.separate
    monkeypatch.setattr(module, "separate", lambda src, out: (src, src))
    with pytest.raises(RuntimeError, match="stop here"):
        module.train({"state": "running"}, "v1", [str(source)], True, 2, minutes=0.05)
    prep, extract = commands[0], commands[1]
    assert prep[:2] == ["core.py", "preprocess"]
    assert extract[:2] == ["core.py", "extract"] and "rmvpe" in extract
    monkeypatch.setattr(module, "run", lambda args, job=None, log=None: commands.append(args))
    with pytest.raises(RuntimeError):
        real_separate(source, tmp_path / "sep")
    assert commands[-1][commands[-1].index("--device") + 1] == "mps"


def test_elsewhere_the_steps_stay_on_the_nvidia_card(server, tmp_path, monkeypatch):
    assert server.DEVICE == "cuda"
    commands = []
    monkeypatch.setattr(server, "run", lambda args, job=None, log=None: commands.append(args))
    source = tmp_path / "one.flac"
    source.write_bytes(b"audio")
    with pytest.raises(RuntimeError):
        server.separate(source, tmp_path / "sep")
    assert commands[-1][commands[-1].index("--device") + 1] == "cuda"


def test_clean_f0_removes_groan_plunges_and_isolated_blips(server):
    np = pytest.importorskip("numpy")
    # 12 frames of steady 220 Hz singing, followed by a 3-frame drop to 90 Hz / 60 Hz at phrase end,
    # silence, then a 2-frame stray 130 Hz blip in silence.
    f0 = np.array(
        [0.0, 0.0] + [220.0] * 10 + [100.0, 82.0, 60.0] + [0.0] * 8 + [130.0, 128.0] + [0.0] * 4,
        dtype="float32",
    )
    cleaned = server.clean_f0(f0)
    # Main sung phrase stays intact
    assert np.allclose(cleaned[2:12], 220.0)
    # Phrase-end plunge (100/82/60 Hz) and short stray blip (130/128 Hz) are zeroed out
    assert np.all(cleaned[12:] == 0.0)
    # Raising the pitch floor to 115 Hz drops low-pitched 100 Hz runs as well
    low_run = np.array([100.0] * 10, dtype="float32")
    assert np.all(server.clean_f0(low_run, floor_hz=115.0) == 0.0)
    assert np.allclose(server.clean_f0(low_run, floor_hz=75.0), 100.0)


def test_prepare_for_rvc_and_gate_to_source_silence_phrase_tails_without_cutting_singing(server, tmp_path):
    np = pytest.importorskip("numpy")
    soundfile = pytest.importorskip("soundfile")
    pytest.importorskip("scipy")
    rate = 44100
    t_sing = np.arange(rate) / rate
    t_tail = np.arange(rate) / rate
    # 1 s of 330 Hz singing at 0.35 amplitude, then 1 s of -42 dB low-frequency tail + 50 Hz rumble
    singing = 0.35 * np.sin(2 * np.pi * 330 * t_sing)
    tail = 0.0025 * np.sin(2 * np.pi * 110 * t_tail) + 0.004 * np.sin(2 * np.pi * 45 * t_tail)
    vocals = np.concatenate([singing, tail]).astype("float32")
    src_path = tmp_path / "vocals.wav"
    clean_path = tmp_path / "vocals_clean.wav"
    soundfile.write(str(src_path), vocals, rate)

    server.prepare_for_rvc(src_path, clean_path)
    cleaned, _ = soundfile.read(str(clean_path), dtype="float32")
    # Singing half stays virtually untouched; tail half (after release settles) is strongly attenuated
    assert float(np.sqrt(np.mean(cleaned[:rate] ** 2))) > 0.22
    assert float(np.sqrt(np.mean(cleaned[rate + rate // 4:] ** 2))) < 0.0005

    # Now simulate RVC outputting a loud 0.12 groan during the silent second half
    sung_with_groan = np.concatenate([singing, 0.12 * np.sin(2 * np.pi * 70 * t_tail)]).astype("float32")
    sung_path = tmp_path / "sung.wav"
    soundfile.write(str(sung_path), sung_with_groan, rate)
    server.gate_to_source(src_path, sung_path)
    gated, _ = soundfile.read(str(sung_path), dtype="float32")
    assert float(np.sqrt(np.mean(gated[:rate] ** 2))) > 0.22
    assert float(np.sqrt(np.mean(gated[rate + rate // 3:] ** 2))) < 0.003


def _convert_fakes(server, monkeypatch, tmp_path, warm_fails=False):
    """A conversion with every heavy step stood in: what ran, warm (in the service) or as a script."""
    np = pytest.importorskip("numpy")
    sf = pytest.importorskip("soundfile")
    voice = server.VOICES / "v1"
    voice.mkdir(parents=True)
    (voice / "model.pth").write_bytes(b"x")
    ran = []

    def fake_separated(source, out_dir):
        out_dir.mkdir(parents=True, exist_ok=True)
        tone = (0.1 * np.sin(np.arange(44100) / 10)).astype("float32")
        for name in ("Vocals", "Instrumental"):
            sf.write(str(out_dir / f"{source.stem}_{name}.flac"), np.stack([tone, tone], 1), 44100)
        return server._separated(source, out_dir)

    def separate_here(source, out_dir):
        ran.append("separate here")
        if warm_fails:
            raise RuntimeError("no card")
        return fake_separated(source, out_dir)

    def separate(source, out_dir):
        ran.append("separate script")
        return fake_separated(source, out_dir)

    def sing_here(voice_id, vocals, sung, *args, **kwargs):
        ran.append("sing here")
        if warm_fails:
            raise RuntimeError("no card")
        sf.write(str(sung), sf.read(str(vocals))[0], 44100)

    def run(args, job=None, log=None):
        ran.append("sing script")
        out = pathlib.Path(args[args.index("--output") + 1])
        sf.write(str(out), sf.read(args[args.index("--input") + 1])[0], 44100)

    monkeypatch.setattr(server, "separate_here", separate_here)
    monkeypatch.setattr(server, "separate", separate)
    monkeypatch.setattr(server, "sing_here", sing_here)
    monkeypatch.setattr(server, "run", run)
    monkeypatch.setattr(server, "prepare_for_rvc", lambda vocals, dest, tail_gate="standard": __import__("shutil").copy(vocals, dest))
    for name in ("gate_to_source", "shift_formants", "settle", "blend"):
        monkeypatch.setattr(server, name, lambda *a, **k: None)
    monkeypatch.setattr(server, "audition_free", lambda: ran.append("let go"))
    source = tmp_path / "take.flac"
    sf.write(str(source), np.zeros((44100, 2), "float32"), 44100)
    server.convert("v1", source, tmp_path / "out.flac", 0)
    assert (tmp_path / "out.flac").exists()
    return ran


def test_a_conversion_runs_in_the_service_and_lets_go_of_the_voice(server, monkeypatch, tmp_path):
    monkeypatch.setattr(server, "WARM_CONVERT", True)
    assert _convert_fakes(server, monkeypatch, tmp_path) == ["separate here", "sing here", "let go"]


def test_a_conversion_that_fails_in_the_service_runs_as_scripts(server, monkeypatch, tmp_path):
    monkeypatch.setattr(server, "WARM_CONVERT", True)
    ran = _convert_fakes(server, monkeypatch, tmp_path, warm_fails=True)
    assert ran == ["separate here", "separate script", "sing here", "sing script", "let go"]


def test_voice_warm_off_runs_the_scripts_as_before(server, monkeypatch, tmp_path):
    monkeypatch.setattr(server, "WARM_CONVERT", False)
    assert _convert_fakes(server, monkeypatch, tmp_path) == ["separate script", "sing script", "let go"]


def test_the_separators_card_copies_are_emptied(server):
    class Module:
        def __init__(self):
            self._group_cache = {"cuda": 1}
            self._band_layers_cache = [1]
            self.keep = {"a": 1}

        def modules(self):
            return [self]
    model = Module()
    server._drop_device_caches(model)
    assert model._group_cache == {} and model._band_layers_cache is None and model.keep == {"a": 1}


def test_mono_vocal_mix_preserves_unity_gain_and_stereo_vocal_keeps_channels(server, monkeypatch, tmp_path):
    np = pytest.importorskip("numpy")
    sf = pytest.importorskip("soundfile")
    voice = server.VOICES / "vmix"
    voice.mkdir(parents=True)
    (voice / "model.pth").write_bytes(b"x")
    rate = 44100
    t = np.arange(rate, dtype="float64") / rate
    mono_tone = (0.5 * np.sin(2 * np.pi * 440.0 * t)).astype("float32")
    stereo_tone = np.column_stack([
        (0.5 * np.sin(2 * np.pi * 440.0 * t)).astype("float32"),
        (0.2 * np.sin(2 * np.pi * 660.0 * t)).astype("float32"),
    ])

    vocals_in = tmp_path / "pre_vocals.wav"
    backing_in = tmp_path / "pre_backing.wav"
    sf.write(str(vocals_in), mono_tone, rate, subtype="FLOAT")
    sf.write(str(backing_in), np.zeros((rate, 2), dtype="float32"), rate, subtype="FLOAT")

    current_sung = {"data": mono_tone}
    monkeypatch.setattr(server, "WARM_CONVERT", True)
    monkeypatch.setattr(server, "separate_here", lambda s, d: (vocals_in, backing_in))
    monkeypatch.setattr(server, "prepare_for_rvc", lambda v, d, tail_gate="standard": __import__("shutil").copy(v, d))
    monkeypatch.setattr(server, "sing_here", lambda vid, v, s, *a, **k: sf.write(str(s), current_sung["data"], rate, subtype="FLOAT"))
    for name in ("gate_to_source", "shift_formants", "settle", "blend"):
        monkeypatch.setattr(server, name, lambda *a, **k: None)
    monkeypatch.setattr(server, "audition_free", lambda: None)

    out_mono = tmp_path / "out_mono.flac"
    server.convert("vmix", vocals_in, out_mono, 0)
    mixed_mono, _ = sf.read(str(out_mono), dtype="float32")
    assert mixed_mono.ndim == 2 and mixed_mono.shape[1] == 2
    # Before fix, ffmpeg downmixed mono to -3.01 dB (~0.3535); unity pan preserves ~0.50 on both channels.
    assert abs(float(np.max(np.abs(mixed_mono[:, 0]))) - 0.5) < 0.015
    assert abs(float(np.max(np.abs(mixed_mono[:, 1]))) - 0.5) < 0.015

    current_sung["data"] = stereo_tone
    out_stereo = tmp_path / "out_stereo.flac"
    server.convert("vmix", vocals_in, out_stereo, 0)
    mixed_stereo, _ = sf.read(str(out_stereo), dtype="float32")
    assert mixed_stereo.ndim == 2 and mixed_stereo.shape[1] == 2
    assert abs(float(np.max(np.abs(mixed_stereo[:, 0]))) - 0.5) < 0.015
    assert abs(float(np.max(np.abs(mixed_stereo[:, 1]))) - 0.2) < 0.015


def test_migrate_legacy_models_links_identical_rvc_weights(server):
    old_rmvpe = server.ASSETS / "rmvpe" / "rmvpe.pt"
    old_g = server.ASSETS / "pretrained_v2" / "f0G48k.pth"
    old_d = server.ASSETS / "pretrained_v2" / "f0D48k.pth"
    for p, data in ((old_rmvpe, b"rmvpe"), (old_g, b"f0g48"), (old_d, b"f0d48")):
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(data)

    server._migrate_legacy_models()

    assert (server.ASSETS / "predictors" / "rmvpe.pt").read_bytes() == b"rmvpe"
    assert (server.ASSETS / "pretraineds" / "hifi-gan" / "f0G48k.pth").read_bytes() == b"f0g48"
    assert (server.ASSETS / "pretraineds" / "hifi-gan" / "f0D48k.pth").read_bytes() == b"f0d48"


def test_refinegan_requires_download_confirmation_before_training(server, tmp_path, monkeypatch):
    missing = server.missing_optional_models(trainer="refinegan")
    paths = [m["path"] for m in missing]
    urls = {m["path"]: m["urls"] for m in missing}
    assert "embedders/spin-v2/pytorch_model.bin" in paths
    assert "pretraineds/refinegan/f0G32k.pth" in paths
    assert urls["embedders/spin-v2/pytorch_model.bin"] == [
        "https://huggingface.co/pshields/yeufonic-voice-models/resolve/main/embedders/spin-v2/pytorch_model.bin",
        "https://huggingface.co/IAHispano/Applio/resolve/main/Resources/embedders/spin-v2/pytorch_model.bin",
    ]
    assert urls["pretraineds/refinegan/f0G32k.pth"] == [
        "https://huggingface.co/pshields/yeufonic-voice-models/resolve/main/refinegan/f0G32k.pth",
        "https://huggingface.co/IAHispano/Applio/resolve/main/Resources/refinegan/f0G32k.pth",
    ]
    assert urls["pretraineds/refinegan/f0D32k.pth"] == [
        "https://huggingface.co/pshields/yeufonic-voice-models/resolve/main/refinegan/f0D32k.pth",
        "https://huggingface.co/IAHispano/Applio/resolve/main/Resources/refinegan/f0D32k.pth",
    ]
    assert len(missing) == 4

    with pytest.raises(server.NeedsDownloadError) as exc:
        server.train({"state": "running"}, "v_ref", [str(tmp_path / "x.flac")], True, 2,
                     trainer="refinegan", download_ok=False)
    assert exc.value.payload["needs_download"] is True
    assert exc.value.payload["size_mb"] > 600
    assert len(exc.value.payload["files"]) == 4

    # Fallback URL works when the primary mirror fails, with SHA-256 verification.
    import hashlib
    import io
    import urllib.error
    sample = b'{"ok":true}'
    item = {
        "path": "embedders/spin-v2/config.json",
        "size_bytes": len(sample),
        "sha256": hashlib.sha256(sample).hexdigest(),
        "url": "https://mirror.invalid/config.json",
        "urls": ["https://mirror.invalid/config.json", "https://fallback.invalid/config.json"],
    }

    def fake_urlopen(req, timeout=120):
        if "mirror.invalid" in req.full_url:
            raise urllib.error.HTTPError(req.full_url, 503, "Service Unavailable", {}, None)
        return io.BytesIO(sample)

    monkeypatch.setattr(server.urllib.request, "urlopen", fake_urlopen)
    server.download_optional_models([item])
    assert (server.ASSETS / "embedders" / "spin-v2" / "config.json").read_bytes() == sample


def test_detect_vocal_islands_and_convert_by_islands_keep_silence_quiet(server, monkeypatch, tmp_path):
    np = pytest.importorskip("numpy")
    sf = pytest.importorskip("soundfile")
    rate = 48000
    t = np.arange(int(0.5 * rate)) / rate
    burst = (0.3 * np.sin(2 * np.pi * 330.0 * t)).astype("float32")
    silence = np.zeros(int(3.0 * rate), dtype="float32")
    full = np.concatenate([burst, silence, burst])
    prep = tmp_path / "prepared.wav"
    sung = tmp_path / "sung.wav"
    sf.write(str(prep), full, rate, subtype="FLOAT")

    _, sr_out, islands = server.detect_vocal_islands(prep)
    assert sr_out == rate and len(islands) == 2 and islands[0][1] < islands[1][0]

    calls = []

    def fake_convert(vc, audio_16k, *args, **kwargs):
        calls.append(len(audio_16k))
        return np.full(round(len(audio_16k) * rate / 16000), 0.25, dtype="float32"), rate

    monkeypatch.setattr(server, "_applio_convert_array", fake_convert)
    server._convert_by_islands(type("VC", (), {"tgt_sr": rate})(), prep, sung, None, 0, "fcpe", 0.75, 0.33, 0.25)
    assert len(calls) == 2
    out, out_rate = sf.read(str(sung), dtype="float32")
    assert out_rate == rate and len(out) == len(full)
    # Middle of the 3.0s silence gap stays near zero
    mid = out[int(1.4 * rate) : int(2.6 * rate)]
    assert float(np.max(np.abs(mid))) < 1e-4


def test_prune_bad_clips_removes_nan_inf_and_silent_wavs(server, tmp_path):
    np = pytest.importorskip("numpy")
    sf = pytest.importorskip("soundfile")
    d = tmp_path / "sliced_audios"
    d.mkdir()
    rate = 32000
    good = (0.25 * np.sin(2 * np.pi * 220 * np.arange(rate) / rate)).astype("float32")
    nans = np.full(rate, np.nan, dtype="float32")
    infs = np.full(rate, np.inf, dtype="float32")
    silent = np.zeros(rate, dtype="float32")
    sf.write(str(d / "0_0_0.wav"), nans, rate, subtype="FLOAT")
    sf.write(str(d / "0_0_1.wav"), good, rate, subtype="FLOAT")
    sf.write(str(d / "0_0_2.wav"), silent, rate, subtype="FLOAT")
    sf.write(str(d / "0_0_3.wav"), infs, rate, subtype="FLOAT")

    kept = server._prune_bad_clips(d)
    assert [p.name for p in kept] == ["0_0_1.wav"]
    assert not (d / "0_0_0.wav").exists()
    assert not (d / "0_0_2.wav").exists()
    assert not (d / "0_0_3.wav").exists()


def test_terminate_proc_kills_child_process_tree(server, tmp_path):
    """Stopping a training step kills both the launcher process and any child subprocess it spawned."""
    import os
    import subprocess
    import sys
    import time

    if os.name == "nt":
        pytest.skip("POSIX process-group check")
    child_pid_file = tmp_path / "child.pid"
    child_term_file = tmp_path / "child.term"
    child_code = (
        "import pathlib, signal, sys, time\n"
        f"signal.signal(signal.SIGTERM, lambda *_: (pathlib.Path({str(child_term_file)!r}).write_text('term'), sys.exit(0)))\n"
        f"pathlib.Path({str(child_pid_file)!r}).write_text(str(__import__('os').getpid()))\n"
        "time.sleep(60)\n"
    )
    script = (
        "import subprocess, sys\n"
        f"p = subprocess.Popen([sys.executable, '-c', {child_code!r}])\n"
        "p.wait()\n"
    )
    proc = subprocess.Popen([sys.executable, "-c", script], start_new_session=True)
    deadline = time.monotonic() + 5.0
    while not child_pid_file.exists() and time.monotonic() < deadline:
        time.sleep(0.05)
    assert child_pid_file.exists()

    server._terminate_proc(proc, force=False)
    proc.wait(timeout=5)
    end = time.monotonic() + 3.0
    while not child_term_file.exists() and time.monotonic() < end:
        time.sleep(0.05)
    assert child_term_file.exists() and child_term_file.read_text() == "term"


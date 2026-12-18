"""The voice routes: a recording or a corpus queues training; rename, octave, regenerate, delete."""
import io

from app import jobs, persona
from app.db import execute


def _queued():
    found = []
    while not jobs.QUEUE.empty():
        found.append(jobs.QUEUE.get_nowait())
    return found


def test_a_recording_becomes_a_voice_in_training(client):
    made = client.post("/api/voices", files={"file": ("my-voice.wav", io.BytesIO(b"RIFF...."), "audio/wav")},
                       data={"name": "My voice", "octave": "-1"}).json()
    assert made["name"] == "My voice" and made["octave"] == -1 and made["state"] == "training"
    assert {"kind": "voice", "id": made["id"]} in _queued()
    assert [v["id"] for v in client.get("/api/voices").json()] == [made["id"]]
    changed = client.patch(f"/api/voices/{made['id']}", data={"name": "Mine", "octave": "1"}).json()
    assert changed["name"] == "Mine" and changed["octave"] == 1
    assert client.post(f"/api/voices/{made['id']}/regenerate").json()["queued"] is True
    assert {"kind": "voice", "id": made["id"]} in _queued()
    assert client.delete(f"/api/voices/{made['id']}").json()["deleted"] == made["id"]
    assert client.get("/api/voices").json() == []


def test_a_corpus_voice_trains_on_the_corpus_songs(client, tmp_path):
    from app import config, identities
    execute("INSERT INTO identities (id, name, trigger_word, folder, created_at) VALUES (?,?,?,?,?)",
            ("corpusv", "A corpus", "trig", str(tmp_path), 0.0))
    execute("INSERT INTO identity_songs (id, identity_id, title, file, sha256, include, position) VALUES (?,?,?,?,?,1,0)",
            ("songv1", "corpusv", "A song", "a-song.flac", "0" * 64))
    song = {"id": "songv1", "title": "A song", "file": "a-song.flac"}
    folder = identities.song_dir("corpusv", song)
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "original.flac").write_bytes(b"fLaC")
    made = client.post("/api/voices/from-identity", data={"identity_id": "corpusv"}).json()
    assert made["origin_identity"] == "corpusv" and made["state"] == "training"
    assert jobs.voice_sources(persona.one(made["id"])) == [{"path": str(folder / "original.flac"), "separate": True}]
    _queued()
    persona.delete(made["id"])


def test_a_corpus_with_no_songs_is_refused(client, tmp_path):
    execute("INSERT INTO identities (id, name, trigger_word, folder, created_at) VALUES (?,?,?,?,?)",
            ("corpusempty", "Empty", "trig", str(tmp_path), 0.0))
    assert client.post("/api/voices/from-identity", data={"identity_id": "corpusempty"}).status_code == 400


def test_a_non_audio_upload_and_a_missing_voice_are_refused(client):
    assert client.post("/api/voices", files={"file": ("notes.txt", io.BytesIO(b"hi"), "text/plain")}).status_code == 400
    assert client.patch("/api/voices/nope", data={"name": "x"}).status_code == 404
    assert client.delete("/api/voices/nope").status_code == 404


def test_without_a_voice_service_voices_are_not_offered(client, monkeypatch):
    from app import config
    monkeypatch.setattr(config, "VOICE_URL", "")
    assert client.get("/api/voices/service").json()["ok"] is False


def _model_bytes():
    return b"PK\x03\x04" + b"weights" * 10        # torch.save writes a zip; the app checks no further


def test_a_voice_exports_and_imports_back(client):
    import zipfile
    made = persona.create("Shared voice", octave=1)
    persona.model_file(made["id"]).write_bytes(_model_bytes())
    (persona.folder(made["id"]) / "model.index").write_bytes(b"index")
    persona.ready(made["id"], str(persona.model_file(made["id"])))
    got = client.get(f"/api/voices/{made['id']}/export")
    assert got.status_code == 200 and "Shared voice.voice.zip" in got.headers["content-disposition"]
    with zipfile.ZipFile(io.BytesIO(got.content)) as archive:
        assert sorted(archive.namelist()) == ["model.index", "model.pth", "voice.json"]
    back = client.post("/api/voices/import", files={"file": ("Shared voice.voice.zip", got.content, "application/zip")}).json()
    assert back["name"] == "Shared voice" and back["octave"] == 1 and back["state"] == "ready"
    assert persona.model_file(back["id"]).read_bytes() == _model_bytes()
    assert (persona.folder(back["id"]) / "model.index").read_bytes() == b"index"
    persona.delete(made["id"])
    persona.delete(back["id"])


def test_an_rvc_model_from_elsewhere_imports(client):
    import zipfile
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as archive:
        archive.writestr("Somebody/Somebody.pth", _model_bytes())
        archive.writestr("Somebody/trained_IVF1_Flat.index", b"t")
        archive.writestr("Somebody/added_IVF1_Flat.index", b"a")
    got = client.post("/api/voices/import", files={"file": ("Somebody.zip", buffer.getvalue(), "application/zip")}).json()
    assert got["name"] == "Somebody" and got["state"] == "ready"
    assert (persona.folder(got["id"]) / "model.index").read_bytes() == b"a"   # the added index is the one conversion uses
    bare = client.post("/api/voices/import", files={"file": ("Bare.pth", _model_bytes(), "application/octet-stream")}).json()
    assert bare["name"] == "Bare" and persona.usable(persona.one(bare["id"]))
    persona.delete(got["id"])
    persona.delete(bare["id"])


INDEX = b"IwFl" + b"\x00" * 40        # a faiss IVF-Flat index's tag, which is what RVC writes


def test_an_rvc_models_loose_files_import_together(client):
    got = client.post("/api/voices/import", files=[("file", ("Loose.pth", _model_bytes(), "application/octet-stream")),
                                                  ("file", ("Loose.index", INDEX, "application/octet-stream"))]).json()
    assert got["name"] == "Loose" and got["state"] == "ready" and got["has_index"] is True
    assert (persona.folder(got["id"]) / "model.index").read_bytes() == INDEX
    persona.delete(got["id"])


def test_a_voice_without_an_index_takes_one_later(client):
    bare = client.post("/api/voices/import", files={"file": ("Bare.pth", _model_bytes(), "application/octet-stream")}).json()
    assert bare["has_index"] is False
    assert client.post(f"/api/voices/{bare['id']}/index", files={"file": ("x.index", b"not an index at all", "x")}).status_code == 400
    assert client.post(f"/api/voices/{bare['id']}/index", files={"file": ("x.txt", INDEX, "x")}).status_code == 400
    got = client.post(f"/api/voices/{bare['id']}/index", files={"file": ("Bare.index", INDEX, "x")}).json()
    assert got["has_index"] is True and (persona.folder(bare["id"]) / "model.index").read_bytes() == INDEX
    untrained = persona.create("Untrained")
    assert client.post(f"/api/voices/{untrained['id']}/index", files={"file": ("u.index", INDEX, "x")}).status_code == 400
    persona.delete(bare["id"])
    persona.delete(untrained["id"])


def test_loose_files_that_do_not_make_one_voice_are_refused(client):
    pth, index = ("file", ("A.pth", _model_bytes(), "x")), ("file", ("A.index", INDEX, "x"))
    before = len(persona.all())
    for files in ([index], [pth, ("file", ("B.pth", _model_bytes(), "x"))], [pth, index, ("file", ("B.index", INDEX, "x"))],
                  [("file", ("A.zip", b"PK", "x")), index], [pth, ("file", ("A.index", b"garbage here", "x"))],
                  [pth, ("file", ("notes.txt", b"hi", "x"))]):
        assert client.post("/api/voices/import", files=files).status_code == 400
    assert len(persona.all()) == before


def test_what_is_not_a_voice_is_refused(client):
    assert client.post("/api/voices/import", files={"file": ("notes.txt", b"hi", "text/plain")}).status_code == 400
    assert client.post("/api/voices/import", files={"file": ("fake.pth", b"not a model", "x")}).status_code == 400
    assert client.post("/api/voices/import", files={"file": ("bad.zip", b"not a zip", "x")}).status_code == 400
    assert client.post("/api/voices/import", files={"file": ("bad.rar", b"not a rar", "x")}).status_code == 400
    made = persona.create("Untrained")
    assert client.get(f"/api/voices/{made['id']}/export").status_code == 400
    persona.delete(made["id"])


def test_an_rvc_model_in_a_rar_archive_imports(client, monkeypatch):
    from app import main as app_main
    rar_bytes = b"Rar!\x1a\x07\x01\x00" + b"\x00" * 32

    def fake_extract(archive_path, dest_dir):
        sub = dest_dir / "Singer"
        sub.mkdir(parents=True, exist_ok=True)
        (sub / "Singer.pth").write_bytes(_model_bytes())
        (sub / "trained_IVF1_Flat.index").write_bytes(b"t")
        (sub / "added_IVF1_Flat.index").write_bytes(INDEX)

    monkeypatch.setattr(app_main, "_extract_rar", fake_extract)
    got = client.post("/api/voices/import", files={"file": ("Singer.rar", rar_bytes, "application/x-rar-compressed")}).json()
    assert got["name"] == "Singer" and got["state"] == "ready" and got["has_index"] is True
    assert persona.model_file(got["id"]).read_bytes() == _model_bytes()
    assert (persona.folder(got["id"]) / "model.index").read_bytes() == INDEX
    persona.delete(got["id"])

    # Combining a .rar with a loose .index is refused just like a .zip
    assert client.post("/api/voices/import", files=[("file", ("A.rar", rar_bytes, "x")),
                                                    ("file", ("A.index", INDEX, "x"))]).status_code == 400

    # A .rar with no .pth inside is refused
    monkeypatch.setattr(app_main, "_extract_rar", lambda archive_path, dest_dir: (dest_dir / "readme.txt").write_text("hi"))
    assert client.post("/api/voices/import", files={"file": ("Empty.rar", rar_bytes, "x")}).status_code == 400

    # When no extractor is installed, _extract_rar gives a clear 400
    monkeypatch.undo()
    monkeypatch.setattr(app_main, "_rar_extractor", lambda: None)
    missing = client.post("/api/voices/import", files={"file": ("Singer.rar", rar_bytes, "x")})
    assert missing.status_code == 400 and "bsdtar" in missing.json()["detail"]


def test_a_voices_sound_settings_are_kept_in_their_steps_and_a_take_can_change_them(client):
    made = client.post("/api/voices", files={"file": ("a.wav", io.BytesIO(b"RIFF...."), "audio/wav")},
                       data={"name": "Settings"}).json()
    assert (made["room"], made["brightness"], made["protect"], made["dynamics"]) == (0.14, 1, 0.33, 0.25)
    changed = client.patch(f"/api/voices/{made['id']}", data={"room": "0.3", "brightness": "0", "protect": "0.1",
                                                               "dynamics": "0.9", "likeness": "0.5"}).json()
    assert (changed["room"], changed["brightness"], changed["protect"], changed["dynamics"]) == (0.28, 0, 0.15, 1.0)
    assert changed["likeness"] == 0.5
    from app.main import _voice_mix
    import json
    assert json.loads(_voice_mix({"room": 0, "brightness": 1, "protect": 0.5, "dynamics": 0.5,
                                  "f0_method": "rmvpe", "nonsense": 3})) == \
        {"room": 0.0, "brightness": 1, "protect": 0.5, "dynamics": 0.5, "f0_method": "rmvpe"}
    client.delete(f"/api/voices/{made['id']}")


def test_voice_trainer_setting_prompts_upfront_when_refinegan_weights_are_missing(client, monkeypatch):
    from app import config, jobs, main
    import httpx
    assert client.put("/api/settings", json={"key": "voice.trainer", "value": "refinegan"}).status_code == 200
    assert client.put("/api/settings", json={"key": "voice.trainer", "value": "bad"}).status_code == 400

    missing_items = [{"label": "Spin-v2 embedder + RefineGAN 32k", "mb": 674}]

    class FakeResp:
        def __init__(self, code, data):
            self.status_code = code
            self._data = data

        def json(self):
            return self._data

    class FakeClient:
        async def __aenter__(self):
            return self

        async def __aexit__(self, *a):
            return False

        async def get(self, url, **kw):
            return FakeResp(200, {
                "ok": True,
                "refinegan_ready": False,
                "refinegan_missing": missing_items,
                "refinegan_missing_mb": 674,
            })

        async def post(self, url, **kw):
            return FakeResp(200, {"id": "j1"})

    real_client = httpx.AsyncClient
    monkeypatch.setattr(main.httpx, "AsyncClient", lambda **kw: FakeClient())
    monkeypatch.setattr(jobs.httpx, "AsyncClient", lambda **kw: FakeClient())
    monkeypatch.setattr(config, "VOICE_URL", "http://voice")

    denied = client.post("/api/voices", files={"file": ("my.wav", io.BytesIO(b"RIFF...."), "audio/wav")},
                         data={"name": "RefineVoice"})
    assert denied.status_code == 409
    assert denied.json()["needs_download"] is True
    assert denied.json()["size_mb"] == 674

    allowed = client.post("/api/voices", files={"file": ("my.wav", io.BytesIO(b"RIFF...."), "audio/wav")},
                          data={"name": "RefineVoice", "download_ok": "1"})
    assert allowed.status_code == 200
    vid = allowed.json()["id"]
    while not jobs.QUEUE.empty():
        jobs.QUEUE.get_nowait()

    regen_denied = client.post(f"/api/voices/{vid}/regenerate")
    assert regen_denied.status_code == 409 and regen_denied.json()["needs_download"] is True
    regen_ok = client.post(f"/api/voices/{vid}/regenerate", json={"download_ok": True})
    assert regen_ok.status_code == 200
    while not jobs.QUEUE.empty():
        jobs.QUEUE.get_nowait()

    client.delete(f"/api/voices/{vid}")
    monkeypatch.setattr(main.httpx, "AsyncClient", real_client)
    monkeypatch.setattr(jobs.httpx, "AsyncClient", real_client)
    client.put("/api/settings", json={"key": "voice.trainer", "value": "hifigan"})


def test_voice_training_uses_stall_timeout_and_stops_service_on_stall(client, monkeypatch, tmp_path):
    """Active progress runs past the stall window; a genuine stall stops the voice service before failing."""
    import asyncio
    from app import config, jobs, persona

    clock = {"now": 1000.0}

    def fake_time():
        return clock["now"]

    async def fake_sleep(seconds):
        clock["now"] += 40.0

    monkeypatch.setattr(jobs.time, "time", fake_time)
    monkeypatch.setattr(jobs.asyncio, "sleep", fake_sleep)
    monkeypatch.setattr(jobs, "VOICE_POLL_SECONDS", 0.01)
    monkeypatch.setattr(jobs, "VOICE_TRAIN_STALL_TIMEOUT", 100.0)
    monkeypatch.setattr(jobs, "VOICE_TRAIN_TIMEOUT", 10000.0)
    monkeypatch.setattr(config, "VOICE_URL", "http://voice")

    async def fake_free():
        return None

    monkeypatch.setattr(jobs.ENGINE, "free", fake_free)

    class FakeResp:
        def __init__(self, code, data):
            self.status_code = code
            self._data = data

        def json(self):
            return self._data

    def run_case(states, write_model=False):
        voice = persona.create("LongVoice")
        vid = voice["id"]
        src = tmp_path / f"{vid}.wav"
        src.write_bytes(b"RIFF....")
        persona.add_file(vid, src, "upload", "clip.wav", True)
        calls = {"stops": [], "poll": 0}

        class FakeClient:
            async def __aenter__(self):
                return self

            async def __aexit__(self, *a):
                return False

            async def post(self, url, **kw):
                if url.endswith("/stop"):
                    calls["stops"].append(url)
                    return FakeResp(200, {"stopping": True})
                return FakeResp(200, {"job": f"job-{vid}"})

            async def get(self, url, **kw):
                if url.endswith("/health"):
                    return FakeResp(200, {"ok": True})
                idx = min(calls["poll"], len(states) - 1)
                calls["poll"] += 1
                st = states[idx]
                if st.get("state") == "done" and write_model:
                    persona.model_file(vid).parent.mkdir(parents=True, exist_ok=True)
                    persona.model_file(vid).write_bytes(b"weights")
                return FakeResp(200, st)

        monkeypatch.setattr(jobs.httpx, "AsyncClient", lambda **kw: FakeClient())
        persona.training(vid, 0.0)
        clock["now"] = 1000.0
        asyncio.run(jobs.run_voice_train(vid))
        rec = persona.one(vid)
        persona.delete(vid)
        return rec, calls

    # 5 polls * 40s = 200s (> 100s stall window), but activity keeps advancing so it succeeds.
    rec_ok, calls_ok = run_case([
        {"state": "running", "stage": "training", "progress": 0.2, "activity": 100},
        {"state": "running", "stage": "training", "progress": 0.2, "activity": 200},
        {"state": "running", "stage": "training", "progress": 0.3, "activity": 300},
        {"state": "running", "stage": "training", "progress": 0.5, "activity": 400},
        {"state": "done", "stage": "training", "progress": 1.0, "activity": 500},
    ], write_model=True)
    assert rec_ok["state"] == "ready"
    assert calls_ok["stops"] == []

    # Stalled at the exact same marker for >= 100s -> fails AND stops the voice service job.
    rec_stall, calls_stall = run_case([
        {"state": "running", "stage": "training", "progress": 0.2, "activity": 100},
    ])
    assert rec_stall["state"] == "failed"
    assert rec_stall["error"] == "training took too long"
    assert len(calls_stall["stops"]) == 1 and calls_stall["stops"][0].endswith("/stop")

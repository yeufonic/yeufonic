import asyncio
import io
import time
import zipfile

from app import config
from app.db import execute, one

from conftest import make_take, tone


def test_a_script_asks_the_browser_to_check_again(client):
    """The page asks for its scripts as app.js?v=<VERSION>, and the version moves only
    for a feature release. Without revalidation a deploy could leave a browser on the
    old files."""
    response = client.get("/static/app.js")
    assert response.status_code == 200
    assert response.headers["cache-control"] == "no-cache"
    assert response.headers.get("etag"), "a 304 needs an ETag to check against"


def test_starts_with_the_engine_offline(client):
    state = client.get("/api/state").json()
    assert state["engine"]["online"] is False
    assert state["engine"]["starting"] is True, "not answered yet, so starting rather than offline"
    assert "{{VERSION}}" not in client.get("/").text


def test_unknown_host_is_refused(client):
    assert client.get("/api/health", headers={"host": "evil.example"}).status_code == 421


def test_cross_site_write_is_refused(client):
    take = make_take()
    url = f"/api/takes/{take['id']}/favourite"
    assert client.post(url, headers={"origin": "http://evil.example"}).status_code == 403
    assert client.post(url, headers={"sec-fetch-site": "cross-site"}).status_code == 403
    assert client.post(url, headers={"origin": "http://localhost"}).status_code == 200
    assert client.post("/api/takes/nope/favourite").status_code == 404


def test_rename_take(client):
    take = make_take(title="Old Name")
    res = client.post(f"/api/takes/{take['id']}/rename", json={"title": "New Name"})
    assert res.status_code == 200
    assert res.json()["title"] == "New Name"
    assert one("SELECT title FROM takes WHERE id = ?", (take["id"],))["title"] == "New Name"
    assert client.post(f"/api/takes/{take['id']}/rename", json={"title": ""}).status_code == 422
    assert client.post("/api/takes/nope/rename", json={"title": "Test"}).status_code == 404


def test_upload_dedupes_and_limits_size(client):
    first = client.post("/api/sources", files={"file": ("My Song.wav", b"RIFF" + b"1" * 1000)}).json()
    assert first["duplicate"] is False and first["engine_file"] is None
    again = client.post("/api/sources", files={"file": ("copy.wav", b"RIFF" + b"1" * 1000)}).json()
    assert again["duplicate"] is True and again["id"] == first["id"]
    big = client.post("/api/sources", files={"file": ("big.wav", b"0" * (2 * 1024 * 1024))})
    assert big.status_code == 413
    assert not list(config.WORK_DIR.glob("upload-*"))


def test_transcribe_refuses_a_second_run(client):
    source = client.post("/api/sources", files={"file": ("s.wav", b"abc")}).json()
    execute("UPDATE sources SET transcribe_state = 'running' WHERE id = ?", (source["id"],))
    assert client.post(f"/api/sources/{source['id']}/transcribe").status_code == 409


def test_render_and_replan_refuse_a_busy_take(client):
    take = make_take(status="queued", abc="X:1" * 30)
    assert client.post(f"/api/takes/{take['id']}/render").status_code == 409
    assert client.post(f"/api/takes/{take['id']}/replan").status_code == 409


def test_a_new_plan_for_a_take_with_audio_is_a_new_take_beside_it(client, tmp_path):
    score = "X:1\nL:1/8\nK:C\nV:Vocal\n|\"C\"c4 d4|\"G\"e4 d4|\"Am\"c4 A4|\"F\"G8|\n" * 3
    audio = tmp_path / "heard.flac"
    audio.write_bytes(b"fLaC")
    heard = make_take(title="Quiet hours", abc=score, audio_path=str(audio), variety="normal")
    made = client.post(f"/api/takes/{heard['id']}/replan", json={"variety": "lively"}).json()
    assert made["id"] != heard["id"]
    # the take that was heard keeps its score, audio and state; the plan is written in the new one
    assert one("SELECT abc, audio_path, status FROM takes WHERE id = ?", (heard["id"],)) == \
        {"abc": score, "audio_path": str(audio), "status": "done"}
    new = one("SELECT title, abc, audio_path, status, variety, lyrics FROM takes WHERE id = ?", (made["id"],))
    assert new == {"title": "Quiet hours \u00b7 new plan", "abc": "", "audio_path": None, "status": "queued",
                   "variety": "lively", "lyrics": heard["lyrics"]}
    # one with no audio yet (a plan that failed there) is planned again in place, not copied once more
    execute("UPDATE takes SET status = 'failed' WHERE id = ?", (made["id"],))
    again = client.post(f"/api/takes/{made['id']}/replan", json={}).json()
    assert again["id"] == made["id"]


def test_render_take_honors_custom_seed(client):
    valid_score = "X:1\nL:1/8\nK:C\nV:Vocal\n|\"C\"c4 d4|\"G\"e4 d4|\"Am\"c4 A4|\"F\"G8|\n" * 3
    take = make_take(status="planned", abc=valid_score, seed=12345)
    resp = client.post(f"/api/takes/{take['id']}/render", json={"seed": 98765})
    assert resp.status_code == 200
    assert resp.json()["seed"] == 98765
    row = one("SELECT seed FROM takes WHERE id = ?", (take["id"],))
    assert row["seed"] == 98765

    # Omitting seed keeps the take's seed
    take2 = make_take(status="planned", abc=valid_score, seed=54321)
    resp2 = client.post(f"/api/takes/{take2['id']}/render", json={})
    assert resp2.status_code == 200
    assert resp2.json()["seed"] == 54321
    row2 = one("SELECT seed FROM takes WHERE id = ?", (take2["id"],))
    assert row2["seed"] == 54321


def test_cancel_a_queued_take(client):
    take = make_take(status="queued")
    assert client.post(f"/api/takes/{take['id']}/cancel").json()["cancelled"] is True
    row = one("SELECT * FROM takes WHERE id = ?", (take["id"],))
    assert row["status"] == "failed" and row["error"] == "cancelled"


def test_request_limits(client):
    assert client.post("/api/songs", json={"lyrics": "la", "max_duration": 5}).status_code == 422
    assert client.post("/api/songs", json={"lyrics": "la", "seed": -1}).status_code == 422
    assert client.put("/api/settings", json={"key": "stems.folder", "value": "/etc"}).status_code == 400


def _take_with_stems(data_dir):
    take = make_take(title="Has Stems")
    audio = tone(config.TAKES_DIR / f"has-stems-{take['id']}" / "has-stems.flac", 0.5)
    execute("UPDATE takes SET audio_path = ? WHERE id = ?", (str(audio), take["id"]))
    folder = config.STEMS_DIR / f"has-stems-st1"
    tone(folder / "vocals.wav", 0.3)
    tone(folder / "drums.wav", 0.3)
    execute("""INSERT INTO stem_sets(id, take_id, title, model, wanted, fmt, status, created_at, folder)
               VALUES('st1', ?, 'Has Stems', 'htdemucs', 'vocals,drums', 'wav', 'done', ?, ?)""",
            (take["id"], time.time(), str(folder)))
    return take, audio, folder


def test_delete_take_removes_rows_and_folders(client, data_dir):
    take, audio, folder = _take_with_stems(data_dir)
    # First delete moves to Trash, keeping rows and folders for restore.
    first = client.delete(f"/api/takes/{take['id']}")
    assert first.status_code == 200 and first.json()["trashed"] is True
    assert audio.parent.exists() and folder.exists()
    assert one("SELECT space_id FROM takes WHERE id = ?", (take["id"],))["space_id"] == "trash"
    # Second delete (from Trash) permanently removes rows and folders.
    second = client.delete(f"/api/takes/{take['id']}")
    assert second.status_code == 200 and second.json()["permanent"] is True
    assert not audio.parent.exists() and not folder.exists()
    assert one("SELECT id FROM stem_sets WHERE id = 'st1'") is None


def test_delete_take_whose_folder_is_already_gone(client):
    take = make_take(audio_path="/data/takes/nothing-here/x.flac")
    assert client.delete(f"/api/takes/{take['id']}").status_code == 200


def test_stem_files_only_serve_what_the_set_holds(client, data_dir):
    _take_with_stems(data_dir)
    assert client.get("/api/stem-sets/st1/vocals.wav").status_code == 200
    assert client.get("/api/stem-sets/st1/%2E%2E").status_code == 404
    assert client.get("/api/stem-sets/st1/other.wav").status_code == 404
    assert len(client.get("/api/stem-sets/st1/vocals.wav/peaks").json()["peaks"]) == 1024


def test_zip_is_built_on_disk_and_removed(client, data_dir):
    _take_with_stems(data_dir)
    response = client.get("/api/stem-sets/st1/zip")
    assert sorted(zipfile.ZipFile(io.BytesIO(response.content)).namelist()) == ["drums.wav", "vocals.wav"]
    assert not list(config.WORK_DIR.glob("zip-*"))


def test_takes_list_etag_filter_and_limit(client, data_dir):
    _take_with_stems(data_dir)
    make_take(title="Starred")
    execute("UPDATE takes SET favourite = 1 WHERE title = 'Starred'")
    first = client.get("/api/takes")
    assert first.headers["x-total-count"] == "2"
    assert client.get("/api/takes", headers={"if-none-match": first.headers["etag"]}).status_code == 304
    with_stems = [t for t in first.json() if t["title"] == "Has Stems"][0]
    assert with_stems["has_audio"] and [f["name"] for f in with_stems["stem_sets"][0]["files"]] == ["drums", "vocals"]
    starred = client.get("/api/takes?favourite=true").json()
    assert [t["title"] for t in starred] == ["Starred"]
    assert len(client.get("/api/takes?limit=1").json()) == 1


def test_takes_can_be_filtered_by_kind(client):
    for kind in ("song", "cover", "instrumental", "song"):
        make_take(title=f"A {kind}", kind=kind)
    titles = lambda query: sorted(t["title"] for t in client.get(f"/api/takes{query}").json())
    assert titles("?kinds=cover") == ["A cover"]
    assert titles("?kinds=song,instrumental") == ["A instrumental", "A song", "A song"]
    assert titles("?kinds=") == titles("") and len(titles("")) == 4              # none picked means every kind
    assert titles("?kinds=nonsense") == titles("")                                # an unknown kind is ignored
    assert client.get("/api/takes?kinds=song").headers["x-total-count"] == "2"    # the count follows the filter


def test_search_finds_every_word_in_title_style_lyrics_or_lora(client):
    make_take(title="Harbour Lights", style="folk, fiddle", lyrics="[Verse]\nboats come in")
    make_take(title="Night Drive", style="synthwave", lyrics="[Chorus]\nneon on the harbour wall")
    lora = make_take(title="Plain", style="pop")
    execute("UPDATE takes SET style_lora = 'Brass_Band_v2.safetensors' WHERE id = ?", (lora["id"],))

    def found(q):
        response = client.get("/api/takes", params={"q": q})
        return sorted(t["title"] for t in response.json()), response.headers["x-total-count"]

    assert found("HARBOUR") == (["Harbour Lights", "Night Drive"], "2")
    assert found("harbour neon") == (["Night Drive"], "1")
    assert found("fiddle boats") == (["Harbour Lights"], "1")
    assert found("brass_band") == (["Plain"], "1")
    assert found("brass%band") == ([], "0")      # typed characters are literal
    assert found("   ")[1] == "3"


def test_delete_source(client, data_dir):
    source = client.post("/api/sources", files={"file": ("gone.wav", b"xyz")}).json()
    assert client.delete(f"/api/sources/{source['id']}").status_code == 200
    assert not list(config.SOURCES_DIR.glob("*gone*"))
    assert one("SELECT id FROM sources WHERE id = ?", (source["id"],)) is None


def test_delete_source_cleans_engine_file(client, tmp_path, monkeypatch):
    source = client.post("/api/sources", files={"file": ("gone2.wav", b"xyz")}).json()
    eng_input = tmp_path / "engine_input"
    eng_input.mkdir()
    ef_file = eng_input / f"{source['id']}.wav"
    ef_file.write_bytes(b"engine audio")
    execute("UPDATE sources SET engine_file = ? WHERE id = ?", (f"{source['id']}.wav", source["id"]))
    monkeypatch.setattr(config, "ENGINE_INPUT_DIR", eng_input)
    assert client.delete(f"/api/sources/{source['id']}").status_code == 200
    assert not ef_file.exists()


def test_waiting_jobs_are_queued_again_on_start(data_dir):
    from fastapi.testclient import TestClient
    from app import jobs
    from app.main import app
    planned = make_take(status="queued", abc="")
    rendering = make_take(status="queued", abc="X:1" * 30)
    running = make_take(status="running")
    while not jobs.QUEUE.empty():
        jobs.QUEUE.get_nowait()
    # The worker would start taking jobs, so hold it back and read the queue.
    original = jobs.worker
    jobs.worker = lambda: asyncio.sleep(3600)
    try:
        with TestClient(app, base_url="http://localhost"):
            queued = []
            while not jobs.QUEUE.empty():
                queued.append(jobs.QUEUE.get_nowait())
    finally:
        jobs.worker = original
    assert {"kind": "plan", "id": planned["id"]} in queued
    assert {"kind": "render", "id": rendering["id"]} in queued
    assert one("SELECT status FROM takes WHERE id = ?", (running["id"],))["status"] == "failed"


def test_branch_in_health_and_state(client, monkeypatch):
    """Health and state endpoints report the active git branch for the About modal."""
    # Active branch detection
    active_branch = config.get_branch()
    assert isinstance(active_branch, str)

    health = client.get("/api/health").json()
    assert "branch" in health
    assert health["branch"] == active_branch

    state = client.get("/api/state").json()
    assert "branch" in state
    assert state["branch"] == active_branch

    # Environment variable override takes immediate effect without restart
    monkeypatch.setenv("GIT_BRANCH", "feature/custom-test-branch")
    assert config.get_branch() == "feature/custom-test-branch"
    assert client.get("/api/health").json()["branch"] == "feature/custom-test-branch"
    assert client.get("/api/state").json()["branch"] == "feature/custom-test-branch"


def test_free_engine_endpoint(client, monkeypatch):
    from app.main import CURRENT, ENGINE

    called = []

    async def fake_free():
        called.append(True)

    monkeypatch.setattr(ENGINE, "free", fake_free)

    # When idle: frees engine and returns ok
    CURRENT.clear()
    res = client.post("/api/engine/free")
    assert res.status_code == 200
    assert res.json()["ok"] is True
    assert res.json()["busy"] is False
    assert called == [True]

    # When busy with an ongoing render: refuses to free models
    called.clear()
    CURRENT["kind"] = "render"
    try:
        res_busy = client.post("/api/engine/free")
        assert res_busy.status_code == 200
        assert res_busy.json()["ok"] is False
        assert res_busy.json()["busy"] is True
        assert called == []
    finally:
        CURRENT.clear()


def test_visualizer_settings(client):
    res = client.get("/api/settings")
    assert res.status_code == 200
    by_key = {s["key"]: s for s in res.json()["settings"]}
    assert "appearance.mini_visualizer" in by_key
    assert "appearance.visualizer_art" in by_key
    assert "appearance.visualizer_mode" in by_key
    # A fresh install opens the visualizer on the brand scene; a saved choice is kept.
    assert by_key["appearance.visualizer_mode"]["value"] == "yeufonic"
    assert "yeufonic" in [o["value"] for o in by_key["appearance.visualizer_mode"]["options"]]

    # Update visualizer setting
    put_res = client.put("/api/settings", json={"key": "appearance.mini_visualizer", "value": "off"})
    assert put_res.status_code == 200
    updated = {s["key"]: s for s in put_res.json()["settings"]}
    assert updated["appearance.mini_visualizer"]["value"] == "off"

    # Reject invalid setting value
    invalid_res = client.put("/api/settings", json={"key": "appearance.mini_visualizer", "value": "invalid_mode"})
    assert invalid_res.status_code == 400



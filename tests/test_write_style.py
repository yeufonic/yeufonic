"""Tests for LLM-powered rich style prompt expansion ("Write style")."""
from unittest.mock import AsyncMock, patch
import time
import pytest

from app import jobs, llm, main
from app.db import set_setting


def test_build_style_prompt_song_and_instrumental():
    song_prompt = llm.build_style_prompt("moody 80s synthwave", instrumental=False)
    assert "Seed style: moody 80s synthwave" in song_prompt
    assert "Subgenre" in song_prompt or "subgenre" in song_prompt
    assert "Vocal character" in song_prompt

    inst_prompt = llm.build_style_prompt("ambient cello and piano", instrumental=True)
    assert "Seed style: ambient cello and piano" in inst_prompt
    assert "Instrumental only: no vocals" in inst_prompt


def test_clean_rich_style_tidies_preamble_bullets_markdown_and_duplicates():
    # Preamble + markdown + natural casing preserved
    raw = "Here is an expanded style prompt:\n**Late 80s Dark Synthwave**, Juno-106 analog pads, gated snare, 118 BPM, juno-106 analog pads."
    cleaned = llm.clean_rich_style(raw)
    assert cleaned == "Late 80s Dark Synthwave, Juno-106 analog pads, gated snare, 118 BPM"

    # Bullet list reply
    bullets = "Style:\n- Warm indie folk\n- Fingerpicked acoustic guitar\n- Brushed snare\n- Intimate close-mic mix"
    assert llm.clean_rich_style(bullets) == "Warm indie folk, Fingerpicked acoustic guitar, Brushed snare, Intimate close-mic mix"

    # Label prefix + quotes
    quoted = '"Expanded style: Neo-Soul, Fender Rhodes, laid-back 84 BPM, silky female vocals"'
    assert llm.clean_rich_style(quoted) == "Neo-Soul, Fender Rhodes, laid-back 84 BPM, silky female vocals"

    # Truncates on whole-tag boundary
    many = ", ".join(f"musical descriptor phrase {i}" for i in range(40))
    capped = llm.clean_rich_style(many, max_chars=80)
    assert len(capped) <= 80
    assert capped.endswith("phrase 1")


@pytest.mark.anyio
async def test_expand_style_external_llm():
    mock_reply = (
        "Late 80s Dream Pop, Shoegaze, chorus-drenched jangly electric guitar, warm analog synth pads, "
        "steady driving bassline, reverb-soaked snare, 116 BPM, hazy nostalgic mood, airy ethereal female vocals"
    )
    with patch("app.llm.chat_complete", new_callable=AsyncMock) as mock_chat:
        mock_chat.return_value = mock_reply
        out = await llm.expand_style("dreamy 80s guitar pop", instrumental=False)
        assert out == mock_reply
        user_msg = mock_chat.call_args[0][0][-1]["content"]
        assert "dreamy 80s guitar pop" in user_msg
        assert "Vocal character" in user_msg


@pytest.mark.anyio
async def test_expand_style_rejects_unusable_reply():
    with patch("app.llm.chat_complete", new_callable=AsyncMock) as mock_chat:
        mock_chat.return_value = "..."
        with pytest.raises(RuntimeError, match="no usable style"):
            await llm.expand_style("jazz")


def test_build_style_graph_structure():
    graph = jobs.build_style_graph({"prompt": "funky disco", "instrumental": False, "seed": 42})
    assert graph["1"]["class_type"] == "CLIPLoader"
    assert graph["2"]["class_type"] == "TextGenerate"
    assert graph["3"]["class_type"] == "PreviewAny"
    assert "funky disco" in graph["2"]["inputs"]["prompt"]
    assert graph["2"]["inputs"]["sampling_mode.seed"] == 42


def test_write_style_api_local_queues_on_gpu(client, monkeypatch):
    set_setting("llm.provider", "local")
    monkeypatch.setattr(jobs.ENGINE, "options_loaded", True)
    monkeypatch.setattr(jobs.ENGINE, "options", {"lyrics": True})
    jobs.STYLE_DRAFTS.clear()

    res = client.post("/api/style/write", json={"prompt": "warm acoustic folk"})
    assert res.status_code == 200
    draft = res.json()
    assert draft["status"] == "queued"
    assert draft["prompt"] == "warm acoustic folk"
    assert not jobs.QUEUE.empty()
    queued = jobs.QUEUE.get_nowait()
    assert queued == {"kind": "style", "id": draft["id"]}

    got = client.get(f"/api/style/write/{draft['id']}")
    assert got.status_code == 200
    assert got.json()["id"] == draft["id"]


def test_write_style_api_external_runs_without_gpu_queue(client, monkeypatch):
    set_setting("llm.provider", "external")
    set_setting("llm.api_url", "https://mock.api/v1")
    set_setting("llm.model", "mock-model")
    jobs.STYLE_DRAFTS.clear()

    expanded = "70s Acid Jazz, Fender Rhodes, slap bass, crisp syncopated breakbeat, 108 BPM, warm analog mix"
    with patch("app.llm.expand_style", new_callable=AsyncMock, return_value=expanded):
        res = client.post("/api/style/write", json={"prompt": "funky jazz", "instrumental": True})
        assert res.status_code == 200
        draft_id = res.json()["id"]
        # External LLM runs beside the GPU lane, never blocking on QUEUE
        assert jobs.QUEUE.empty()
        # Poll briefly until background task settles
        for _ in range(30):
            polled = client.get(f"/api/style/write/{draft_id}").json()
            if polled["status"] in ("done", "failed"):
                break
            time.sleep(0.02)
        assert polled["status"] == "done"
        assert polled["style"] == expanded
        assert polled["error"] is None


def test_write_style_external_falls_back_to_local_gemma(client, monkeypatch):
    set_setting("llm.provider", "external")
    set_setting("llm.api_url", "https://mock.api/v1")
    set_setting("llm.model", "mock-model")
    monkeypatch.setattr(jobs.ENGINE, "options_loaded", True)
    monkeypatch.setattr(jobs.ENGINE, "options", {"lyrics": True})
    jobs.STYLE_DRAFTS.clear()

    with patch("app.llm.expand_style", new_callable=AsyncMock, side_effect=RuntimeError("External LLM HTTP 429: quota")):
        res = client.post("/api/style/write", json={"prompt": "lo-fi hip hop"})
        assert res.status_code == 200
        draft_id = res.json()["id"]
        for _ in range(30):
            polled = client.get(f"/api/style/write/{draft_id}").json()
            if polled.get("warning"):
                break
            time.sleep(0.02)
        assert polled["status"] == "queued"
        assert "local Gemma" in polled["warning"]
        assert not jobs.QUEUE.empty()
        assert jobs.QUEUE.get_nowait() == {"kind": "style", "id": draft_id}


def test_write_style_api_rejects_unavailable_or_empty(client, monkeypatch):
    set_setting("llm.provider", "local")
    monkeypatch.setattr(jobs.ENGINE, "options_loaded", True)
    monkeypatch.setattr(jobs.ENGINE, "options", {"lyrics": False})
    monkeypatch.setattr(jobs.ENGINE, "kind", "comfyui")

    res = client.post("/api/style/write", json={"prompt": "rock"})
    assert res.status_code == 400
    assert "cannot write styles" in res.json()["detail"]

    monkeypatch.setattr(jobs.ENGINE, "kind", "yue2cpp")
    res_cpp = client.post("/api/style/write", json={"prompt": "rock"})
    assert res_cpp.status_code == 400
    assert "yue2.cpp" in res_cpp.json()["detail"]

    monkeypatch.setattr(jobs.ENGINE, "options", {"lyrics": True})
    res_blank = client.post("/api/style/write", json={"prompt": "   "})
    assert res_blank.status_code == 400


def test_write_style_cancel_and_404(client, monkeypatch):
    set_setting("llm.provider", "local")
    monkeypatch.setattr(jobs.ENGINE, "options_loaded", True)
    monkeypatch.setattr(jobs.ENGINE, "options", {"lyrics": True})
    jobs.STYLE_DRAFTS.clear()

    res = client.post("/api/style/write", json={"prompt": "ambient"})
    draft_id = res.json()["id"]

    cancel_res = client.post(f"/api/style/write/{draft_id}/cancel")
    assert cancel_res.status_code == 200
    assert cancel_res.json()["cancelled"] is True
    assert client.get(f"/api/style/write/{draft_id}").json()["error"] == "cancelled"

    assert client.get("/api/style/write/missing123").status_code == 404
    assert client.post("/api/style/write/missing123/cancel").status_code == 404


@pytest.mark.anyio
async def test_run_job_style_local_gemma_finishes_and_unloads(monkeypatch):
    set_setting("llm.provider", "local")
    jobs.STYLE_DRAFTS.clear()
    record = {
        "id": "sty1",
        "status": "queued",
        "prompt": "delta blues",
        "instrumental": False,
        "seed": 7,
        "created_at": time.time(),
        "style": None,
        "error": None,
        "warning": None,
    }
    jobs.STYLE_DRAFTS["sty1"] = record

    fake_graph = jobs.build_style_graph(record)
    fake_job = {
        "status": {"status_str": "success"},
        "prompt": [0, "p1", fake_graph],
        "outputs": {
            "3": {"text": ["1930s Mississippi Delta Blues, resonator slide guitar, foot-stomping rhythm, raw lo-fi room acoustics, 82 BPM, gritty soulful male vocals"]},
        },
    }
    freed = AsyncMock()
    monkeypatch.setattr(jobs.ENGINE, "submit", AsyncMock(return_value="p1"))
    monkeypatch.setattr(jobs, "_wait_for", AsyncMock(return_value=("done", fake_job)))
    monkeypatch.setattr(jobs.ENGINE, "free", freed)

    await jobs.run_job("style", "sty1")
    assert record["status"] == "done"
    assert "Mississippi Delta Blues" in record["style"]
    assert freed.await_count == 1


def test_stage_labels_and_job_title_for_style():
    jobs.STYLE_DRAFTS["sty99"] = {"id": "sty99", "prompt": "dark cinematic orchestral rock", "status": "queued"}
    assert main._job_title("style", "sty99") == "Style: dark cinematic orchestral rock"
    assert main._stage_label_for("style", "CLIPLoader") == "Loading the style writer"
    assert main._stage_label_for("style", "TextGenerate") == "Writing style"
    assert main._stage_label_for("lyrics", "TextGenerate") == "Writing lyrics"

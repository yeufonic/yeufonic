"""External LLM integration for Yeufonic.

Provides an OpenAI-compatible client for delegating Gemma's text tasks
(lyric drafting and song musical style analysis) to an external LLM
provider (e.g. OpenAI, Anthropic, Gemini, Groq, OpenRouter, Ollama, LM Studio).

When enabled in Settings, the external LLM takes over:
1. Lyrics generation (brief, style, structure -> parsed lyrics)
2. Musical style tag description for corpus songs (title, lyrics -> comma-separated tags)

All significant actions (requests, completions, token usage, errors, test connections)
are logged to the centralized logging system.
"""
from __future__ import annotations

import json
import logging
import re
import time
from typing import Any
import httpx

from app import config, voices
from app.db import get_setting
import app.lyrics as lyrics

log = logging.getLogger("yue2.llm")

DEFAULT_PROVIDER = "local"
DEFAULT_API_URL = "https://api.openai.com/v1"
DEFAULT_MODEL = "gpt-4o-mini"
REQUEST_TIMEOUT = 60.0

# Session-only state: when an external LLM error occurs, the UI shows a pop-up
# allowing the user to switch to local LLMs for the rest of this session without
# overwriting their saved Settings.
_SESSION_LOCAL_ONLY: bool = False
_ALERT_SEQ: int = 0
_LAST_ALERT: dict[str, Any] | None = None
_DISMISSED_AT: float = 0.0
DISMISS_QUIET_SECONDS: float = 10.0


def get_config() -> dict[str, str]:
    """Return the current LLM configuration from the settings store."""
    provider = (get_setting("llm.provider", DEFAULT_PROVIDER) or DEFAULT_PROVIDER).strip().lower()
    api_url = (get_setting("llm.api_url", DEFAULT_API_URL) or DEFAULT_API_URL).strip().rstrip("/")
    api_key = (get_setting("llm.api_key", "") or "").strip()
    raw_model = (get_setting("llm.model", "") or "").strip()
    if not raw_model or (raw_model.lower().startswith("gpt-") and "generativelanguage.googleapis.com" in api_url):
        if "generativelanguage.googleapis.com" in api_url:
            model = "gemini-flash-latest"
        else:
            model = DEFAULT_MODEL
    else:
        model = raw_model
    return {
        "provider": provider,
        "api_url": api_url,
        "api_key": api_key,
        "model": model,
    }


def is_session_local_only() -> bool:
    """Return True if the user opted to use local LLMs for the rest of this session."""
    return bool(_SESSION_LOCAL_ONLY)


def is_external_enabled() -> bool:
    """Return True if an external LLM provider is active and not paused for this session."""
    if _SESSION_LOCAL_ONLY:
        return False
    return get_config()["provider"] == "external"


def record_alert(
    *,
    model: str = "",
    endpoint: str = "",
    message: str = "",
    status_code: int | None = None,
) -> None:
    """Record an external LLM error so the UI can show a pop-up offering to switch to local for the session."""
    global _ALERT_SEQ, _LAST_ALERT
    if _SESSION_LOCAL_ONLY:
        return
    cfg = get_config()
    model = model or cfg.get("model") or DEFAULT_MODEL
    endpoint = endpoint or _endpoint_url(cfg.get("api_url") or DEFAULT_API_URL)
    now = time.time()
    if _LAST_ALERT and not _LAST_ALERT.get("dismissed"):
        _LAST_ALERT["model"] = model
        _LAST_ALERT["endpoint"] = endpoint
        _LAST_ALERT["status_code"] = status_code
        _LAST_ALERT["message"] = (message or "")[:500]
        _LAST_ALERT["at"] = now
        _LAST_ALERT["count"] = int(_LAST_ALERT.get("count", 1)) + 1
        return
    if _DISMISSED_AT and (now - _DISMISSED_AT) < DISMISS_QUIET_SECONDS:
        return
    _ALERT_SEQ += 1
    _LAST_ALERT = {
        "id": _ALERT_SEQ,
        "model": model,
        "endpoint": endpoint,
        "status_code": status_code,
        "message": (message or "")[:500],
        "at": now,
        "count": 1,
        "dismissed": False,
    }


def record_alert_from_exception(exc: BaseException) -> None:
    """Record an alert from a caught exception if chat_complete did not already record it."""
    if getattr(exc, "_llm_alert_recorded", False):
        return
    text = str(exc)
    m = re.search(r"\bHTTP\s+(\d{3})\b", text)
    code = int(m.group(1)) if m else None
    cleaned = re.sub(r"^External LLM (?:HTTP \d{3}:\s*|connection failed:\s*|request timed out:\s*)?", "", text).strip()
    record_alert(message=cleaned or text, status_code=code)
    try:
        setattr(exc, "_llm_alert_recorded", True)
    except Exception:
        pass


def set_session_local_only(enabled: bool) -> dict[str, Any]:
    """Switch to local LLMs for the rest of this session (or resume external LLM)."""
    global _SESSION_LOCAL_ONLY, _LAST_ALERT, _DISMISSED_AT
    _SESSION_LOCAL_ONLY = bool(enabled)
    if enabled:
        if _LAST_ALERT:
            _LAST_ALERT["dismissed"] = True
        log.info("User switched to local LLMs for the rest of this session")
    else:
        _LAST_ALERT = None
        _DISMISSED_AT = 0.0
        log.info("User resumed external LLM for this session")
    return alert_state()


def dismiss_alert() -> dict[str, Any]:
    """Dismiss the current external LLM alert while keeping external LLM active."""
    global _DISMISSED_AT
    if _LAST_ALERT:
        _LAST_ALERT["dismissed"] = True
    _DISMISSED_AT = time.time()
    log.info("User dismissed external LLM alert (continuing with external LLM)")
    return alert_state()


def reset_session_state() -> None:
    """Clear session fallback and alerts (e.g. when LLM settings change or tests run)."""
    global _SESSION_LOCAL_ONLY, _LAST_ALERT, _DISMISSED_AT
    _SESSION_LOCAL_ONLY = False
    _LAST_ALERT = None
    _DISMISSED_AT = 0.0


def alert_state() -> dict[str, Any]:
    """Current session fallback state and any unacknowledged alert for /api/state."""
    configured = get_config()["provider"] == "external"
    active_alert = (
        dict(_LAST_ALERT)
        if (_LAST_ALERT and not _LAST_ALERT.get("dismissed") and not _SESSION_LOCAL_ONLY and configured)
        else None
    )
    return {
        "session_local_only": bool(_SESSION_LOCAL_ONLY and configured),
        "configured_external": configured,
        "alert": active_alert,
    }


def _endpoint_url(base_url: str) -> str:
    """Normalize the base URL to point to /chat/completions."""
    cleaned = base_url.strip().rstrip("/")
    if "generativelanguage.googleapis.com" in cleaned:
        if not cleaned.endswith("/chat/completions"):
            if cleaned.endswith("/v1beta/openai") or cleaned.endswith("/v1/openai"):
                return f"{cleaned}/chat/completions"
            return "https://generativelanguage.googleapis.com/v1beta/openai/chat/completions"
        return cleaned

    if cleaned.endswith("/chat/completions"):
        return cleaned
    return f"{cleaned}/chat/completions"


async def chat_complete(
    messages: list[dict[str, Any]],
    *,
    temperature: float = 0.7,
    max_tokens: int | None = None,
    config_override: dict[str, str] | None = None,
    timeout: float | None = None,
) -> str:
    """Call the OpenAI-compatible chat completions endpoint and return the text reply."""
    cfg = get_config()
    if config_override:
        cfg.update(config_override)
    endpoint = _endpoint_url(cfg["api_url"])
    raw_model = cfg.get("model") or ""
    if not raw_model or (raw_model.lower().startswith("gpt-") and "generativelanguage.googleapis.com" in endpoint):
        model = "gemini-flash-latest" if "generativelanguage.googleapis.com" in endpoint else DEFAULT_MODEL
    else:
        model = raw_model
    api_key = cfg["api_key"]

    headers = {
        "Content-Type": "application/json",
        "User-Agent": f"Yeufonic/{config.VERSION}",
    }
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"

    payload: dict[str, Any] = {
        "model": model,
        "messages": messages,
        "temperature": temperature,
    }
    if max_tokens is not None:
        payload["max_tokens"] = max_tokens

    log.info("Sending chat completion to %s (model: %s, messages: %d)", endpoint, model, len(messages))
    t0 = time.perf_counter()

    async with httpx.AsyncClient(timeout=timeout or REQUEST_TIMEOUT) as client:
        try:
            resp = await client.post(endpoint, json=payload, headers=headers)
        except httpx.TimeoutException as exc:
            elapsed = time.perf_counter() - t0
            msg = f"External LLM request timed out after {elapsed:.1f}s"
            log.error("External LLM request to %s timed out after %.2fs", endpoint, elapsed)
            err = RuntimeError(msg)
            if config_override is None:
                record_alert(model=model, endpoint=endpoint, message=msg, status_code=None)
                setattr(err, "_llm_alert_recorded", True)
            raise err from exc
        except Exception as exc:
            elapsed = time.perf_counter() - t0
            msg = f"External LLM connection failed: {exc}"
            log.error("External LLM request to %s failed after %.2fs: %s", endpoint, elapsed, exc)
            err = RuntimeError(msg)
            if config_override is None:
                record_alert(model=model, endpoint=endpoint, message=str(exc), status_code=None)
                setattr(err, "_llm_alert_recorded", True)
            raise err from exc

    elapsed = time.perf_counter() - t0
    if resp.status_code != 200:
        err_msg = resp.text[:400]
        try:
            err_json = resp.json()
            if isinstance(err_json, list) and err_json and "error" in err_json[0]:
                err_msg = err_json[0]["error"].get("message") or err_msg
            elif isinstance(err_json, dict) and "error" in err_json:
                err_msg = err_json["error"].get("message") or err_msg
        except Exception:
            pass
        if "bidiGenerateContent" in err_msg or "-live" in model.lower():
            flash_alt = model.replace("-live", "-flash")
            err_msg = f"{err_msg} (Tip: '{model}' is a WebSocket streaming-only model. Use '{flash_alt}' for REST completions)."
        log.warning("External LLM error from %s: HTTP %d - %s", endpoint, resp.status_code, err_msg)
        err = RuntimeError(f"External LLM HTTP {resp.status_code}: {err_msg}")
        if config_override is None:
            record_alert(model=model, endpoint=endpoint, message=err_msg, status_code=resp.status_code)
            setattr(err, "_llm_alert_recorded", True)
        raise err

    try:
        data = resp.json()
        choice = data["choices"][0]
        content = choice.get("message", {}).get("content") or ""
    except Exception as exc:
        log.error("Failed to parse JSON response from %s: %s (body: %s)", endpoint, exc, resp.text[:300])
        raise RuntimeError(f"Invalid response from LLM provider: {exc}") from exc

    # A model that thinks before it answers spends the same budget on the thinking, and
    # a small budget left it one token for the answer: a corpus song's style came back
    # as "." with 145 of 150 tokens gone on thought.  Say so when it happens.
    if choice.get("finish_reason") == "length":
        log.warning("External LLM reply from %s (%s) was cut off at max_tokens=%s; the answer may be incomplete",
                    endpoint, model, max_tokens)

    usage = data.get("usage") or {}
    ptokens = usage.get("prompt_tokens", "?")
    ctokens = usage.get("completion_tokens", "?")
    log.info(
        "External LLM reply from %s (%s) in %.2fs (prompt_tokens=%s, completion_tokens=%s, chars=%d)",
        endpoint, model, elapsed, ptokens, ctokens, len(content),
    )
    return content


async def test_connection(config_override: dict[str, str] | None = None) -> dict[str, Any]:
    """Send a minimal test message to verify the external LLM configuration."""
    cfg = get_config()
    if config_override:
        cfg.update(config_override)
    raw_model = cfg.get("model") or ""
    if not raw_model or (raw_model.lower().startswith("gpt-") and "generativelanguage.googleapis.com" in cfg.get("api_url", "")):
        cfg["model"] = "gemini-flash-latest" if "generativelanguage.googleapis.com" in cfg.get("api_url", "") else DEFAULT_MODEL
    endpoint = _endpoint_url(cfg["api_url"])
    model = cfg["model"]
    log.info("Testing external LLM connection to %s (model: %s)...", endpoint, model)
    t0 = time.perf_counter()
    reply = await chat_complete(
        [
            {"role": "user", "content": "Ping test. Reply with the single word 'OK'."},
        ],
        temperature=0.0,
        max_tokens=1024,
        config_override=cfg,
    )
    latency_ms = int((time.perf_counter() - t0) * 1000)
    cleaned_reply = reply.strip()
    log.info("LLM connection test passed: model=%s, latency=%dms, reply='%s'", model, latency_ms, cleaned_reply[:30])
    return {
        "ok": True,
        "model": model,
        "latency_ms": latency_ms,
        "reply": cleaned_reply,
    }


async def generate_lyrics(brief: str, style: str, structure: str, lines: int = lyrics.DEFAULT_LINES,
                          sections: list[str] | None = None, feel: str = lyrics.DEFAULT_FEEL,
                          given: str | None = None, given_section: str = "chorus") -> dict[str, Any]:
    """Draft original lyrics using the external LLM, for a structure by name or the sections the person built."""
    prompt = lyrics.build_prompt(brief, style, structure, lines=lines, sections=sections, feel=feel,
                                 given=given, given_section=given_section)
    log.info("Starting external LLM lyrics generation (structure=%s, brief='%s')",
             ", ".join(sections) if sections else structure, brief[:50])

    messages = [
        {"role": "system", "content": "You are a professional songwriter and lyricist."},
        {"role": "user", "content": prompt},
    ]

    reply = await chat_complete(messages, temperature=0.8)
    parsed = lyrics.parse(reply)

    if not parsed.get("title"):
        parsed["title"] = lyrics.guess_title(parsed.get("lyrics", "")) or brief[:50] or "Untitled"

    log.info(
        "Finished external LLM lyrics generation: title='%s', sections=%d, problems=%s",
        parsed["title"], len(parsed.get("sections", [])), parsed.get("problems", []),
    )
    return {
        "title": parsed["title"],
        "lyrics": parsed["lyrics"],
        "sections": parsed.get("sections", []),
        "problems": parsed.get("problems", []),
    }


def clean_style_tags(raw: str, title: str = "") -> str:
    """Tidy raw LLM output into a comma-separated line of musical style tags."""
    text = (raw or "").strip().strip("\"'`")
    lines = [line.strip() for line in text.splitlines() if line.strip()]

    # If the reply is formatted as bullet points on multiple lines, join them with commas
    if len(lines) > 1 and all(line.startswith(("-", "*", "•")) for line in lines):
        text = ", ".join(line.lstrip("-*• ") for line in lines)
    elif lines:
        # If the first line is an introductory phrase (e.g. "Here are the tags:"), drop it
        if re.match(r"^(?:here (?:are|is)|tags?|style|output)\b", lines[0], re.IGNORECASE) and len(lines) > 1:
            text = lines[1]
        else:
            text = lines[0]

    # Strip a song title prefix like "Paper Lanterns - " or "Paper Lanterns:"
    if title:
        pattern = re.compile(rf"^(?:song\s*:\s*)?{re.escape(title)}\s*[-:–—]\s*", re.IGNORECASE)
        text = pattern.sub("", text)

    # Strip generic label prefixes like "Tags:" or "Style:"
    text = re.sub(r"^(?:tags|style|musical style|genre)\s*:\s*", "", text, flags=re.IGNORECASE)

    # Strip markdown emphasis
    text = text.replace("**", "").replace("*", "").replace("`", "")

    # Split, clean, deduplicate while preserving order
    seen = set()
    cleaned_tags = []
    for tag in text.split(","):
        clean_tag = " ".join(tag.split()).lower()
        if clean_tag and clean_tag not in seen:
            seen.add(clean_tag)
            cleaned_tags.append(clean_tag)

    return ", ".join(cleaned_tags)[:300]


async def describe_song_style(title: str, lyrics_text: str = "", artist: str = "") -> str:
    """Describe a corpus song's musical style as comma-separated tags using external LLM."""
    log.info("Starting external LLM style description for '%s'%s", title, f" by '{artist}'" if artist else "")

    user_content = [
        "Describe the musical style of the following song for the YuE2 music generator as one line of rich, comma-separated tags.\n"
        "Include specific details across: subgenre & era (avoid generic 'pop' or 'rock'), exact lead instruments, rhythm & drum groove, production aesthetics (reverb, tape warmth, stereo panning), and mood. Output only the tags.",
        f"\nSong: {title}",
    ]
    if artist and artist.strip():
        user_content.append(f"Artist/Corpus: {artist.strip()}")
    if lyrics_text and lyrics_text.strip():
        user_content.append(f"Lyrics excerpt:\n{lyrics_text.strip()[:600]}")

    user_prompt = "\n".join(user_content)

    messages = [
        {"role": "system", "content": "You are an expert musicologist and audio prompt engineer for an AI music generator. Output only the requested comma-separated tags."},
        {"role": "user", "content": user_prompt},
    ]

    # Room for a thinking model's thought as well as the tags (see chat_complete).
    reply = await chat_complete(messages, temperature=0.5, max_tokens=2048)
    tags = clean_style_tags(reply, title=title)
    if not re.search(r"[a-z]{3}", tags):
        # "." or "/" is not a style; failing lets the corpus screen offer Analyse style again.
        raise RuntimeError(f"the model returned no usable tags ({reply.strip()[:40]!r})")
    log.info("Finished external LLM style description for '%s': %s", title, tags)
    return tags


STYLE_EXPANSION_SYSTEM = (
    "You are an expert music producer, arranger, and audio prompt engineer for the YuE2 AI music generator. "
    "Expand the user's style idea into one rich, vivid, comma-separated line of specific musical descriptors. "
    "Output only the comma-separated style prompt on a single line: no titles, no explanations, no bullet points, no markdown."
)


def build_style_prompt(prompt: str, *, instrumental: bool = False) -> str:
    """Build a detailed prompt asking an LLM (external or local Gemma) to expand a brief
    style idea into a rich, specific YuE2 musical style prompt."""
    seed = " ".join((prompt or "").split())
    vocal_rule = (
        "- Instrumental only: no vocals or singing. Describe the lead melodic instruments and solo phrasing instead"
        if instrumental else
        "- Vocal character, timbre, phrasing, delivery and harmonies (preserve any vocal gender, tone or style the seed asks for; if the seed asks for instrumental, keep it instrumental)"
    )
    return (
        "Expand this musical style idea into a highly detailed, evocative style prompt for the YuE2 music generator:\n"
        f"Seed style: {seed}\n\n"
        "Preserve and build faithfully on every genre, era, instrument, mood, key, tempo or vocal detail in the seed, "
        "and flesh it out with concrete musical detail across all of these dimensions:\n"
        "- Specific subgenre, era, and regional or scene colour (avoid generic labels alone)\n"
        "- Exact lead and backing instruments, specific timbres, tones and playing techniques "
        "(e.g. fingerpicked acoustic guitar, Juno-106 analog synth pads, Fender Rhodes, muted trumpet, slap bass, legato strings)\n"
        "- Rhythm section, drum feel, percussion details, bass groove and specific tempo (BPM) if none was given\n"
        "- Harmonic colour, arrangement texture and dynamic arc (e.g. jazz seventh chords, sparse intimate verses building to anthemic chorus)\n"
        "- Production, mix, spatial and sonic aesthetics (e.g. warm analog tape saturation, lush hall reverb, crisp modern punch, wide stereo guitars, close-mic clarity)\n"
        "- Vivid mood, energy and atmosphere\n"
        f"{vocal_rule}\n\n"
        "Write 12 to 18 dense, concrete, comma-separated musical phrases on a single line (roughly 250 to 500 characters). "
        "Output ONLY the comma-separated style prompt."
    )


def clean_rich_style(raw: str, max_chars: int = 800) -> str:
    """Tidy an LLM's expanded style reply into one clean comma-separated line, preserving natural casing."""
    text = (raw or "").replace("\r", "").strip()
    lines = [line.strip() for line in text.splitlines() if line.strip() and not line.strip().startswith("```")]
    if not lines:
        return ""

    # Drop an introductory preamble line like "Here is an expanded style prompt:"
    if len(lines) > 1 and re.match(
        r"^(?:here(?:'s| is| are)|expanded|detailed|rich|style\s*prompt|tags?|style|output)\b.*:$",
        lines[0],
        re.IGNORECASE,
    ):
        lines = lines[1:]

    bullet_re = re.compile(r"^(?:[-*•]|\d+[.)])\s+")
    if len(lines) > 1 and all(bullet_re.match(line) for line in lines):
        text = ", ".join(bullet_re.sub("", line).strip() for line in lines)
    else:
        text = lines[0]

    text = text.strip().strip("\"'`")
    text = re.sub(
        r"^(?:expanded\s+style|style\s+prompt|musical\s+style|tags?|style|genre)\s*:\s*",
        "",
        text,
        flags=re.IGNORECASE,
    )
    text = text.replace("**", "").replace("*", "").replace("`", "").strip().strip("\"'")

    seen: set[str] = set()
    tags: list[str] = []
    for raw_tag in text.split(","):
        tag = " ".join(raw_tag.split()).strip(" .;")
        key = tag.lower()
        if tag and key not in seen:
            seen.add(key)
            tags.append(tag)

    # Fit within max_chars on a whole-tag boundary where possible.
    out: list[str] = []
    length = 0
    for tag in tags:
        extra = len(tag) + (2 if out else 0)
        if out and length + extra > max_chars:
            break
        out.append(tag)
        length += extra
    return ", ".join(out)[:max_chars]


async def expand_style(prompt: str, *, instrumental: bool = False) -> str:
    """Expand a brief style idea into a rich, detailed YuE2 style prompt using the external LLM."""
    user_prompt = build_style_prompt(prompt, instrumental=instrumental)
    log.info("Starting external LLM style expansion (instrumental=%s, seed='%s')", instrumental, (prompt or "")[:50])
    messages = [
        {"role": "system", "content": STYLE_EXPANSION_SYSTEM},
        {"role": "user", "content": user_prompt},
    ]
    # Room for a thinking model's thought as well as the style line (see chat_complete).
    reply = await chat_complete(messages, temperature=0.75, max_tokens=2048)
    result = clean_rich_style(reply)
    if not re.search(r"[A-Za-z]{3}", result):
        raise RuntimeError(f"the model returned no usable style ({reply.strip()[:40]!r})")
    log.info("Finished external LLM style expansion (%d chars): %s", len(result), result[:100])
    return result


def storyline_request(scene: str, title: str, style: str, lyrics_text: str,
                      sections: list[dict[str, Any]], current: str = "", picture: str = "",
                      board: dict[str, Any] | None = None, places: list[str] | None = None, threads: list[str] | None = None,
                      shows_singer: bool = True, voice: str = "", duo: bool = False) -> str:
    """What Gemma (or the external LLM) is asked for a storyline for the video model (LTX-2.5) over a take's sections:
    the scene in one line, the singer as they look, then a cue line per section saying what the story/B-roll shots
    show, in the form the Video tab reads ("chorus 1: ...", "bridge new: ...").  Pairs each sung section with its
    actual sung lyrics so visuals echo concrete lyric imagery while strictly preserving the coherent surroundings,
    lighting, and photographic look of the video's world.  `places` and `threads`: a few it could take, from the look.
    `shows_singer`: whether the attached picture has the singer in it; where it does not, `voice` is theirs."""
    board = board or {}
    chosen_cam = {cue for cue, sec in (board.get("sections") or {}).items() if sec.get("camera", "auto") != "auto"}
    has_sung = any(s.get("sung") for s in sections)

    def kind(s: dict) -> str:
        base_k = {True: ", sung", False: ", instrumental"}.get(s.get("sung"), "")
        cam_k = ", its camera move is chosen: do not describe the camera" if s["cue"] in chosen_cam else ""
        words = voices.spoken(s.get("words"))[:220]
        lyric_k = f' (lyrics sung here: "{words}")' if words else ""
        return base_k + cam_k + lyric_k

    listing = "\n".join(f"- {s['cue']} ({s['start']:.0f}s to {s['end']:.0f}s, {s['end'] - s['start']:.0f} seconds{kind(s)})"
                        for s in sections)
    wanted = []
    if board.get("place"):
        wanted.append(f"The place, as the person puts it: {board['place']}")
    if board.get("looks") and has_sung:
        wanted.append(f"The singer, as the person puts it: {board['looks']}")
    if board.get("mood"):
        wanted.append("Mood: " + ", ".join(board["mood"]))
    if board.get("light"):
        wanted.append("Light: " + {"golden": "golden hour", "day": "daylight", "dawn": "dawn", "dusk": "dusk",
                                   "night": "night", "neon": "neon"}.get(board["light"], board["light"]))
    if board.get("weather"):
        wanted.append("Weather: " + ", ".join(board["weather"]))
    if board.get("things"):
        wanted.append("Things to show in the story: " + ", ".join(board["things"]))
    who = board.get("who") or ("singer" if has_sung else "place")
    if has_sung:
        people = {
            "place": "Keep people out of story and cutaway shots: focus on places, objects in use, animals, "
                     "vehicles, weather and details from the song's world. ",
            "people": "People may appear in story and cutaway shots, faces and all, as long as they are busy doing "
                      "something with their hands or with each other (never looking at the camera, never singing). ",
        }.get(who, DUO_MAY_APPEAR if duo else "The singer or a companion may appear in some story shots, faces and all, as long as they are busy "
                   "doing something (never looking at the camera or mouthing words there). ")
        people += ("Give every scene something that happens. Never a lone figure walking away from the camera, and no "
                   "mist, empty streets or bleak weather unless the lyrics or the person's choices ask for them. ")
        opening = (
            "You are a music video director writing a multi-scene narrative storyboard for an AI video model.\n"
            "The video alternates between performance shots of the singer (handled automatically) and cinematic narrative / "
            "B-roll scenes that YOU write for every section of the song.\n"
            "NARRATIVE & LYRIC SPIRIT: Build a genuine visual story across the song's sections that reflects the mood, "
            "spirit, and unfolding story of the lyrics. For sung sections, weave in vivid visual moments inspired by what "
            "is actually being sung right then (not a rigid word-for-word literal slideshow, but the emotional spirit plus "
            "concrete visual imagery from those lines: a specific place, object, weather, gesture, vehicle, window, or "
            "reflection mentioned in that section).\n"
            "COHESION WITHOUT REPETITION: Unify the entire video through ONE shared visual style, geographical atmosphere, "
            "time of day, colour palette, and film look (established in Line 1) so every shot belongs to the same "
            "movie, while giving EACH section its own genuinely different location angle, subject, and narrative moment. "
            "NEVER keep repeating the album cover's exact composition or zooming into the same cover objects across sections."
        )
    else:
        people = {
            "place": "Keep the shots free of people, focusing on evocative places, objects, motion, light, weather, and scale. ",
            "people": "People may appear, faces and all, as long as they are busy doing something and not looking at the lens. ",
        }.get(who, "Focus on cinematic movement, lighting shifts, close-up details, and atmospheric vistas. ")
        opening = (
            "You are a cinematic music video director writing a cohesive multi-scene visual journey for an INSTRUMENTAL track.\n"
            "There is no singer. Every section is a distinct visual chapter building a clear dramatic arc across the piece "
            "(opening wide establish -> intimate textures & details -> rising motion -> climactic spectacle -> quiet "
            "contrast -> closing pullback).\n"
            "COHESION WITHOUT REPETITION: Unify the entire video through ONE shared visual world, colour palette, lighting "
            "mood, and film look (established in Line 1), while giving each section its own genuinely different vantage "
            "point, subject, and scene rather than repeating the same static cover view."
        )
    parts = [
        opening,
        f"\nThe attached picture is {picture}." if picture else "",
        (f"\nAlbum cover art (use ONLY as loose inspiration for colour palette, lighting mood, and photographic style; "
         f"DO NOT repeat its exact objects in every section, build a real story from the song instead): {scene.strip()}")
        if (has_sung and scene.strip()) else (f"\nThe cover picture (visual world & palette inspiration): {scene.strip()}" if scene.strip() else ""),
        f"Song title: {title}" if title else "",
        f"Musical style: {style}" if style else "",
        f"Full lyrics (for overarching narrative and theme):\n{lyrics_text.strip()[:2400]}" if (has_sung and lyrics_text and lyrics_text.strip()) else "",
        f"\nWhat the person has written so far (keep its ideas):\n{current.strip()[:3000]}" if (current.strip() and not board) else "",
        ("\nThe person's choices for the video (follow them):\n" + "\n".join(wanted)) if wanted else "",
        ("\nPlaces it could be. Take the one that suits these words best and make it this song's own:\n" + "\n".join(f"- {x}" for x in places)) if places else "",
        ("\nWhat could run through it from the first scene to the last. Take the one that suits these words best, and move it on in every section:\n"
         + "\n".join(f"- {x}" for x in threads)) if threads else "",
        f"\nThe sections, in order:\n{listing}",
        "\nReply in exactly this form and nothing else (no headings, no markdown, no bullets, do NOT write the words 'Line 1:' or 'Line 2:'):\n"
        "First line: ONE concise sentence describing the shared visual world, geographical setting, lighting, colour "
        "palette, and film look that unifies all scenes (do NOT list specific static cover props to repeat, and "
        "no people).\n"
        + ("Second line: 'Singer: ' then the singer as they appear, in one sentence: key visible features and attire, "
           + ("exactly as they look in the attached picture" if picture and shows_singer else
              {"male": "a man, ", "female": "a woman, "}.get(voice, "") + "only as the song's world suggests them")
           + ", inventing nothing (the same appearance and attire all through the video).\n"
           if has_sung else "Second line: Singer: none\n")
        + "Then one line per section, in order, starting with the section's name exactly as listed, a colon, then a "
        "vivid standalone narrative scene for that section: '<section>: <what happens>'.\n"
        "Rules for each section's line: present tense, 30 to 60 words, concrete visible subject, setting, and movement "
        "plus one camera move (none where its camera is chosen). Make EVERY section a clearly distinct narrative scene, "
        "location, or visual subject within the shared world and film look from the first line, capturing the spirit of "
        "the song and visually echoing key imagery from the lyrics sung in that section. Match energy to the music "
        "(quiet verses/bridges intimate and observational; choruses/climaxes wider and more dynamic). " + people
        + "Do not write front-facing lip-sync shots. NEVER put text-bearing signage (no neon "
        "signs, street signs, billboards, posters, graffiti, shop lettering, or license plates) in any scene; describe "
        "plain lights and plain walls instead. " + IN_ENGLISH,
    ]
    return "\n".join(x for x in parts if x)


def singer_prompt_request(words: str) -> str:
    """A few words about a singer made into a full prompt for an image model, which draws a name it is given by what
    the name sounds like: asked for somebody from a cartoon band named after an animal, it drew the animal."""
    return f"""You write prompts for an image model. Somebody wants a picture of a singer for a music video and has typed this:

{words}

Write the prompt for that picture: one paragraph of 90 to 130 words, in this order.
1. The medium and art style. Where they name a band, film, show, comic, game or artist, say how its characters are drawn or made in plain visible terms: 2D or 3D, the kind of line, how it is coloured, how faces and bodies are shaped. A band's name is often not what its members are: describe the members. The image model takes names literally, so a name is only ever given as 'in the style of' it, after the look is described. Where they name no style, it is a realistic photograph.
2. The singer: what kind of person or creature, age, build, the shape of the face, eyes, hair, expression.
3. Clothes, item by item, with colours, and anything held.
4. Three or four colours for the whole picture, and a plain background.

Rules:
- Keep everything they asked for, exactly. Add only what they left open, and make it particular, not generic.
- Any wording they want to see in the picture is given once, in double quotes, spelled exactly as they typed it, with where it is. No other writing is mentioned.
- One person, from the waist up and facing the viewer, the whole face clear with nothing in front of the mouth, unless they ask for something else.
- Say what is there, never what is not.

Reply with the paragraph only: no title, no notes, no quotation marks around it."""


def tidy_singer_prompt(reply: str) -> str:
    """The paragraph in a reply to singer_prompt_request, to fit the box it goes into; "" where there is none."""
    text = re.sub(r"^\s*(?:prompt|image prompt)\s*:\s*", "", " ".join(re.sub(r"```\w*|\*\*|^#.*$", " ", reply or "", flags=re.M).split()), flags=re.I)
    if text.startswith('"') and text.endswith('"') and text.count('"') % 2 == 0 and '"' not in text[1:].split(" ", 1)[0]:
        text = text[1:-1].strip()
    if len(text) > 1500:
        text = text[:1500].rsplit(". ", 1)[0].rstrip(".") + "."
    return text if len(text.split()) >= 25 else ""


def treatment_story_request(treatment: dict[str, Any], plots: list[str], title: str, lyrics_text: str,
                            sections: list[dict[str, Any]], place: str = "", looks: str = "", picture: str = "",
                            stars: bool = False, places: list[str] | None = None, styles: list[str] | None = None,
                            voice: str = "", duo: bool = False, drawing: bool = False) -> str:
    """The storyline of a video with a treatment: one of its plots, told through this song's words.  Answered in the
    same form as storyline_request.  `place`: where the person has set it, if they have.  `stars`: the singer is in it.
    `places`, `styles`: a few to choose from of where it could be set and how it could be drawn.  `voice`: whether a man
    or a woman is heard, for a singer there is no picture of.  `duo`: a woman and a man sing, and the story is theirs.
    `drawing`: the attached picture is one, and the video is to look like it.  Looked into beforehand: told to say so "only
    where the picture is a drawing", Gemma called a photograph a watercolour, and the whole video was painted."""
    duo = duo and stars
    heard = {"male": "a man", "female": "a woman"}.get(voice, "") if not (picture or looks) else ""
    first = f"First line: the place, its light and {treatment.get('colours') or 'its three main colours'}, in one sentence of at most 25 words, with no people in it"
    if styles:
        first += ", which ends with a comma and the art style, in exactly the words listed ('drawn as ...')"
        if picture and drawing and treatment["look"] == "Still from an animated film":
            first += ". The attached picture is itself a drawing, so that is instead 'drawn as ' and the art style of the picture, in at most 12 words"
    elif picture and stars and drawing:
        first += ". The attached picture is a drawing, so it ends with a comma, 'drawn as ' and the art style of the picture, in at most 12 words"
    asks_stage = bool(treatment.get("stage") and picture and stars and not place)

    def by(s: dict[str, Any]) -> str:
        who = str(s.get("by") or "").split() if duo else []
        return " by both singers" if who == ["both"] else " by the " + " singer and then the ".join(who) + " singer" if who else ""

    listing = "\n".join(
        f"- {s['cue']} ({s['end'] - s['start']:.0f} seconds): {treatment['arc'][s['part']]}"
        + (f"; the music is {treatment['drives'][s['drive']]}" if s.get("drive") else "")
        + (f'. Sung here{by(s)}: "{voices.spoken(s.get("words"))[:220]}"' if voices.spoken(s.get("words")) else "")
        for s in sections)
    return "\n".join(x for x in [
        f"You are {treatment['director']}. Write the story of a music video for an AI video model.",
        f"Song title: {title}" if title else "",
        f"Lyrics:\n{lyrics_text.strip()[:2400]}" if lyrics_text and lyrics_text.strip() else "",
        "\nPlots to choose from:\n" + "\n".join(f"- {p}" for p in plots),
        "Take the one that suits these words best and make it this song's own: its place, its people and what happens "
        "come from what the words are about.",
        f"It is set here, all of it: {place}" if place else
        ("\nPlaces it could be. Take the one that suits these words best and make it this song's own:\n" + "\n".join(f"- {x}" for x in places)) if places else "",
        ("\nArt styles it could be in. Take the one that suits these words best:\n" + "\n".join(f"- {x}" for x in styles)) if styles else "",
        f"How it feels: {treatment['energy']}",
        f"Never show: {treatment['avoid']}.",
        (f"The attached picture is {picture}. If it shows them on a stage or performing, that stage is the place: say what it and its light and "
         "colours are, and take none of the places above. If not, use it only to say what the singer looks like." if asks_stage else
         f"The attached picture is {picture}. Use it only to say what the singer looks like.") if picture else "",
        f"\nThe sections in order, and what each is for:\n{listing}",
        "\nReply in exactly this form and nothing else (no headings, no markdown, no bullets):\n"
        + first + ".\n"
        + (f"Second line: 'Singer: ' then {looks or ('the singer in one sentence: face, hair and build, nothing of their clothes, inventing nothing' if treatment.get('wear') else 'the singer in one sentence: visible features and clothes, inventing nothing')}.\n"
           if picture or looks else
           f"Second line: 'Singer: ' then the singer in one sentence: {heard}, grown up, and their face, hair, build and clothes, as suits these words.\n"
           if heard else "Second line: Singer: none\n")
        + ("Next line: 'On stage: yes' if the attached picture shows the singer on a stage or performing, else 'On stage: no'.\n" if asks_stage else "")
        + ("Third line: People: none\n" if duo else
           treatment["people"] if treatment.get("people") and (stars or treatment.get("models")) else
           "Third line: 'People: ' then the one other person who matters in the story: what they are called, then their hair and one "
           "plain piece of clothing with its colour (such as 'People: the woman with short grey hair in a yellow raincoat'), grown up. "
           "Where the singer is alone in it, 'People: none'.\n" if stars else
           "Third line: 'People: ' then the story's two main people, with a semicolon between them: what each is called, then "
        "their hair and one plain piece of clothing with its colour (such as 'People: the woman with short grey hair in a "
        "yellow raincoat; the man with a dark beard in a green cardigan'). Both are grown up and about the same age, and neither is the singer.\n")
        +         "Then one line for each section in order: its name exactly as listed, a colon, then 20 to 40 words in the present "
        "tense saying what happens there. In every section something happens that moves the plot on, "
        "not only a mood or more dancing, and it comes to an end in the last. "
        + ("The story is about the song's two singers, a woman and a man, who are always called 'the female singer' and 'the male singer', never only "
           "'the singer', and never said to look like anything. Some sections have one of them, some the other and some the two together, as the words "
           "sung there suggest. Nobody else matters in it. " if duo else
           "The main person of the story is the singer, who is always called 'the singer', and never said to look like anything. The other "
           "person is called by the same two or three words every time. " if stars else
           f"The two main {'characters' if treatment.get('models') else 'people'} are called by the same two or three words "
           f"every time (such as 'the {'fox' if treatment.get('models') else 'woman'}'), and their clothes are not said again. ") + "Nobody sings or looks at the camera. No written words or signs. "
        + IN_ENGLISH,
    ] if x)


# A song in another language had its story written in that, which the checks on who is in a scene cannot read
TWO_SINGERS = ("The two main people: the female singer and the male singer. Some shots show one of them, some the other and some the two "
               "together. There is nobody else in the story.")
IN_ENGLISH = "Write all of it in English, whatever language the song is in."


def treatment_shots_request(treatment: dict[str, Any], place: str, title: str, shots: list[dict[str, Any]],
                            story: list[tuple[str, str]], prior: list[str] | None = None, people: str = "",
                            stars: bool = False, duo: bool = False) -> str:
    """The scenes of a video with a treatment.  Each is told what kind of shot to be, since left to itself an LLM writes
    every video the same few; some are to picture the words sung there.  Answered as shot_director_request is."""
    duo = duo and stars
    lines = []
    for sh in shots:
        n, sec = int(sh["index"]), sh.get("section_cue") or "scene"
        length = max(1.0, float(sh.get("until", 0)) - float(sh.get("at", 0)))
        sung = voices.spoken(sh.get("sung"))[:160]
        if sh.get("fixed"):
            continue
        if sh.get("continues") is not None:
            lines.append(f"- SHOT {n} [GOES ON FROM SHOT {int(sh['continues'])}] ({sec}, {length:.0f}s)")
            continue
        # one or the other: told both, it kept to the kind of shot and lost the words
        lines.append(f"- SHOT {n} ({sec}, {length:.0f}s): " + (
            f'PICTURE THESE WORDS: "{sung}"' if sung and sh.get("pictures_words") else
            sh.get("kind") or "medium shot of one clear action"))
    return "\n".join(x for x in [
        f"You are {treatment['director']}, writing the shot list of a music video for an AI video model.",
        f"Song title: {title}" if title else "",
        f"The place: {place}",
        TWO_SINGERS if duo else
        "The main person: the singer. " + (f"The other person: {people}" if people else "There is nobody else in the story.") if stars else
        f"The two main people: {people}" if people else "",
        f"How it feels: {treatment['energy']}",
        f"Never show: {treatment['avoid']}.",
        "\nThe story:\n" + "\n".join(f"- {cue}: {text}" for cue, text in story if text) if any(t for _, t in story) else "",
        "\nShots written already (do not repeat them):\n" + "\n".join(prior[-8:]) if prior else "",
        "\nThe shots to write, each with the kind of shot it is or the words it pictures:\n" + "\n".join(lines),
        "\nRules:\n"
        "1. One line for every shot, in this form and nothing else: SHOT <number>: <20 to 40 words, present tense>\n"
        "2. Start with the framing. Then who or what is seen, doing one simple thing already under way, in which corner of the "
        "place, in what light and colour. End with one small camera move: never one that pulls back or shows more than the shot began with.\n"
        "3. Each shot is drawn by somebody who has read nothing else. "
        + ("Call the two 'the female singer' and 'the male singer' every time, never only 'the singer', and say nothing of their looks or clothes, "
           "which are known. Write " if duo else
           "Call the main person 'the singer' every time, and say nothing of their looks or clothes, which are known. Say what the "
           "other person looks like and wears every time, " if stars else "Say what the people look like and wear every time, ")
        + ("everything else plainly" if duo else "in exactly the words above" if people else "in the story's own words") + ", and never write 'they', 'the couple', 'the same' or 'again'.\n"
        "4. One or two people in a shot, never more. Others are only silhouettes or out of focus behind. No lifting, tumbling, jostling, spinning each other, "
        "fighting, piles of people or many hands. Arms stay close to the body or hold something, never waved, raised or flung out. "
        "A close-up of a hand shows one hand of one person, its sleeve in the picture, doing one plain thing: never hands joined, "
        "nor two people holding one thing.\n"
        + ("There are no people and no hands at all: the two are little models, each always 'it'.\n" if treatment.get("models") else "") +
        "5. A shot tells its section's part of the story. Where it says PICTURE THESE WORDS, show the "
        "thing or the action they name, as it would really happen in this place, so that somebody hearing the line sees the link. "
        "Words about singing, shouting or music are shown by what they do to things and people, never by an open mouth. "
        "Never show a thing nobody would have there, and never put one in a dancer's hands because it is sung.\n"
        "6. No two shots show the same thing.\n"
        "7. A shot that GOES ON stays with the same people in the same spot and takes the same action one step further, with no cut.\n"
        "8. Nobody sings or looks at the camera. No written words, signs, labels or logos. " + IN_ENGLISH
        + ("\n9. A shot of a thing or a place has nobody in it: do not mention anybody." if stars else ""),
    ] if x)


ON_STAGE_RE = re.compile(r"^\s*on stage\s*:\s*['\"]?(yes|no)\b.*(?:\n|\Z)", re.I | re.M)


def tidy_storyline(reply: str) -> str:
    """A storyline reply as lines: bullets, numbering, bold, 'Line N:' labels and code fences taken off."""
    lines = []
    for line in (reply or "").replace("\r", "").splitlines():
        line = re.sub(r"^\s*(?:[-*•]|\d+[.)])\s+", "", line).replace("**", "").strip()
        line = re.sub(r"^\s*Line\s+\d+\s*:\s*", "", line, flags=re.I).strip()
        if line and not line.startswith("```"):
            lines.append(line)
    return "\n".join(lines)


async def video_storyline(request: str) -> str:
    """The storyline from the external LLM."""
    reply = await chat_complete([{"role": "user", "content": request}], temperature=0.8, max_tokens=4096, timeout=180)
    return tidy_storyline(reply)


def director_cuts_request(title: str, style: str, shots: list[dict[str, Any]],
                          cutaways: str = "some", style_world: str = "") -> str:
    """Ask Gemma (or the external LLM) to act as the music-video editor and choose SINGER, CUTAWAY, or HOLD
    (stay continuously in the previous cutaway scene with no cut) for every sung shot based on the lyrics."""
    lines = []
    for sh in shots:
        idx = int(sh["index"])
        sec = sh.get("section_cue") or "scene"
        dur = max(1.0, float(sh.get("until", 0)) - float(sh.get("at", 0)))
        lyrics = voices.spoken(sh.get("sung"))[:160]
        if lyrics:
            lines.append(f'- SHOT {idx} ({sec}, {dur:.0f}s) | lyrics: "{lyrics}"')
        else:
            lines.append(f"- SHOT {idx} ({sec}, instrumental, {dur:.0f}s) [FIXED STORY]")

    if cutaways == "many":
        balance = (
            "Cutaway balance is MANY (story-forward): assign roughly 55-65% of sung shots to CUTAWAY (and HOLDs after "
            "CUTAWAY) and 35-45% to SINGER (and occasional HOLDs after SINGER). Mix punchy 1-line cuts with frequent "
            "unbroken 2-line takes (CUTAWAY then HOLD, or occasionally SINGER then HOLD) so shot lengths vary strongly "
            "between 6s single lines and 14-16s continuous two-line holds."
        )
    else:
        balance = (
            "Cutaway balance is SOME (balanced): assign roughly 50-60% of sung shots to SINGER and 40-50% to CUTAWAY. "
            "Frequently use HOLD right after SINGER or CUTAWAY (about 40% of transitions) so many shots stretch "
            "unbroken across two full sung lines (14-16s / 8 bars) instead of cutting every line."
        )

    parts = [
        "You are an acclaimed music video editor choosing the camera cut rhythm and shot lengths for a song.",
        f"Song title: {title}" if title else "",
        f"Musical style: {style}" if style else "",
        f"Visual world: {style_world.strip()[:260]}" if style_world and style_world.strip() else "",
        "\nTimeline in chronological order:\n" + "\n".join(lines),
        "\nLabels you may assign to sung shots:\n"
        "- SINGER: cut to the singer performing the line on camera.\n"
        "- CUTAWAY: cut to a fresh visual scene reflecting the lyrics.\n"
        "- HOLD: stay continuously on the PREVIOUS shot with NO cut (works after SINGER for a continuous 2-line "
        "singer take, OR after CUTAWAY for a continuous 2-line visual scene!). Only use HOLD inside the SAME section, "
        "and never use two HOLDs in a row.\n"
        "\nRules:\n"
        "1. Output ONLY lines for sung shots (skip [FIXED STORY] instrumental shots), in exact format:\n"
        "   SHOT <number>: SINGER\n"
        "   SHOT <number>: CUTAWAY\n"
        "   SHOT <number>: HOLD\n"
        "2. Break predictability and metronomic cuts! NEVER cut on every single line. Contrast short single-line cuts "
        "with sustained 2-line HOLDs (aim for 35-50% of transitions to be HOLDs across the song).\n"
        "3. Use 2-line story stretches (CUTAWAY followed by HOLD) where consecutive lyrics build vivid imagery, and "
        "2-line singer holds (SINGER followed by HOLD) on emotional vocal stretches or choruses.\n"
        "4. Match the words: vivid environmental/visual imagery fits CUTAWAY/HOLD; intimate personal confession, "
        "emotional climaxes, and main chorus hooks fit SINGER (usually land on SINGER at the start of Chorus 1).\n"
        f"5. {balance}\n"
        "6. Output ONLY the `SHOT <n>: <LABEL>` lines, with no headings, markdown, or explanation.",
    ]
    return "\n".join(x for x in parts if x)


def parse_director_cuts(reply: str, sung_indices: set[int], section_of: dict[int, str],
                        cutaways: str = "some") -> dict[str, dict[str, Any]]:
    """Parse 'SHOT <n>: SINGER | CUTAWAY | HOLD' lines into validated ltx_director_cuts entries.
    HOLD inherits the previous shot's camera ('singer' or 'away') inside the same section for an unbroken 2-line take."""
    raw_map: dict[int, str] = {}
    for raw in (reply or "").replace("\r", "").splitlines():
        line = re.sub(r"^\s*(?:[-*•])\s+", "", raw).replace("**", "").strip()
        if not line or line.startswith("```"):
            continue
        m = re.match(r"^(?:SHOT\s*)?(\d+)\s*[:\-–]\s*([A-Za-z_ ]+)", line, re.I)
        if not m:
            continue
        idx = int(m.group(1))
        if idx not in sung_indices:
            continue
        tok = m.group(2).strip().upper()
        if tok.startswith("SINGER"):
            raw_map[idx] = "singer"
        elif tok.startswith("HOLD"):
            raw_map[idx] = "hold"
        elif tok.startswith(("CUTAWAY", "AWAY", "STORY")):
            raw_map[idx] = "away"

    if not raw_map or (len(sung_indices) >= 4 and len(raw_map) < max(2, int(len(sung_indices) * 0.4))):
        return {}

    out: dict[str, dict[str, Any]] = {}
    consec_away = 0
    consec_singer = 0
    consec_hold = 0
    max_away = 3 if cutaways == "many" else 2
    max_singer = 2
    for idx in sorted(raw_map):
        kind = raw_map[idx]
        prev = out.get(str(idx - 1))
        same_sec = bool(prev and section_of.get(idx) == section_of.get(idx - 1))
        if kind == "hold":
            if same_sec and consec_hold < 1:
                prev_cam = prev["camera"]
                if prev_cam == "singer" and consec_singer < max_singer:
                    out[str(idx)] = {"camera": "singer", "hold": True}
                    consec_singer += 1
                    consec_away = 0
                    consec_hold += 1
                    continue
                if prev_cam == "away" and consec_away < max_away:
                    out[str(idx)] = {"camera": "away", "hold": True}
                    consec_away += 1
                    consec_singer = 0
                    consec_hold += 1
                    continue
            # Invalid/capped HOLD falls back cleanly to a fresh cut
            kind = "singer" if consec_away >= max_away else "away"
        if kind == "away":
            if consec_away >= max_away:
                out[str(idx)] = {"camera": "singer", "hold": False}
                consec_singer = 1
                consec_away = 0
                consec_hold = 0
            else:
                out[str(idx)] = {"camera": "away", "hold": False}
                consec_away += 1
                consec_singer = 0
                consec_hold = 0
        else:
            if consec_singer >= max_singer:
                out[str(idx)] = {"camera": "away", "hold": False}
                consec_away = 1
                consec_singer = 0
                consec_hold = 0
            else:
                out[str(idx)] = {"camera": "singer", "hold": False}
                consec_singer += 1
                consec_away = 0
                consec_hold = 0

    cams = {v["camera"] for v in out.values()}
    if len(sung_indices) >= 4 and len(cams) < 2:
        return {}
    return out


DUO_MAY_APPEAR = ("The song's two singers may appear in some shots, one of them or the two together, faces and all, as long as they are busy doing "
                  "something. They are always called 'the female singer' and 'the male singer', never only 'the singer', and nothing is said of "
                  "their looks. They never look at the camera and never sing. ")


def shot_director_request(style_world: str, title: str, style: str, shots: list[dict[str, Any]],
                          who: str = "place", looks: str = "",
                          prior_context: list[str] | None = None, duo: bool = False) -> str:
    """Ask Gemma (or the external LLM) to expand repeated section cutaways and multi-shot instrumental stretches into
    unique, non-repeating cinematic shot descriptions unified under the shared `style_world` film look."""
    people = {
        "place": "Strictly NO people in any shot: focus on places, interiors, objects in use, animals, vehicles, "
                 "machinery, weather and light.",
        "people": "People may appear in any shot, faces and all, as long as they are busy doing something with their "
                  "hands or with each other. They never look at the camera and never sing.",
    }.get(who, DUO_MAY_APPEAR if duo else ((f"The singer ({looks.strip()[:160]})" if looks and looks.strip() else "The singer")
                + " or a companion may appear in some shots, faces and all, as long as they are busy doing something. "
                  "They never look at the camera and never sing."))
    lines = []
    for sh in shots:
        idx = int(sh["index"])
        sec = sh.get("section_cue") or "scene"
        cam = "cutaway" if sh.get("camera") == "away" else "instrumental/story"
        dur = max(1.0, float(sh.get("until", 0)) - float(sh.get("at", 0)))
        lyrics = voices.spoken(sh.get("sung"))[:160]
        base_idea = " ".join(str(sh.get("seed_idea") or "").split())[:220]
        continues = sh.get("continues")
        if sh.get("fixed"):
            lines.append(f"- SHOT {idx} [ALREADY FILMED, DO NOT REWRITE OR REPEAT]: ({sec}, {cam}) {base_idea}")
        elif continues is not None:
            extra = [f'lyrics sung here: "{lyrics}"'] if lyrics else []
            tail = (" | " + " ; ".join(extra)) if extra else ""
            lines.append(f"- SHOT {idx} [WRITE CONTINUATION OF SHOT {int(continues)}]: ({sec}, {cam}, {dur:.0f}s){tail}")
        else:
            extra = []
            if sh.get("kind") and not (lyrics and sh.get("pictures_words")):      # one or the other, as for a treatment
                extra += [f'kind of shot: {sh["kind"]}'] + ([f'chapter: "{base_idea}"'] if base_idea else [])
            elif lyrics:
                extra.append(f'lyrics sung here (PRIMARY VISUAL CUE): "{lyrics}"')
            elif base_idea:
                extra.append(f'chapter mood/theme: "{base_idea}"')
            tail = (" | " + " ; ".join(extra)) if extra else ""
            lines.append(f"- SHOT {idx} [WRITE NEW]: ({sec}, {cam}, {dur:.0f}s){tail}")

    parts = [
        "You are a cinematic music video director writing a non-repeating shot list for an AI video model.",
        "Every shot marked [WRITE NEW] needs its OWN genuinely distinct visual subject, location angle, camera framing, "
        "and motion so the video NEVER recycles the same still image or scene twice. Every shot marked "
        "[WRITE CONTINUATION OF SHOT N] MUST also be written: it continues the EXACT SAME uninterrupted scene from "
        "SHOT N with NO cut, moving forward in the exact same direction.",
        f"\nShared visual world, palette, lighting and film look (keep ALL shots visually unified inside this exact film): "
        f"{style_world.strip()[:420] or 'Film photography with one palette and light.'}",
        f"Song title: {title}" if title else "",
        f"Musical style: {style}" if style else "",
        ("\nAlready filmed earlier in the video (do not repeat these subjects):\n" + "\n".join(prior_context[-6:]))
        if prior_context else "",
        "\nShots in chronological order:\n" + "\n".join(lines),
        "\nRules:\n"
        "1. Output ONE line for EVERY shot marked [WRITE NEW] or [WRITE CONTINUATION OF SHOT N], in the exact format:\n"
        "   SHOT <number>: <30 to 50 word vivid present-tense shot description with concrete visible subject, setting, "
        "natural movement, and one camera move>\n"
        "2. Do NOT output lines for [ALREADY FILMED] shots, headings, markdown, or commentary.\n"
        "3. ZERO repetition on [WRITE NEW] shots: every [WRITE NEW] shot MUST show a different subject, vantage point, "
        "or action from every [ALREADY FILMED] shot and from every other [WRITE NEW] shot. Vary shot scale strongly "
        "(macro detail, low angle, overhead, wide, medium, tracking, handheld) and give every shot something that HAPPENS. "
        "Never a lone figure walking away from the camera, and no mist, empty streets or bleak weather unless the lyrics "
        "or the shared world ask for them.\n"
        "4. LYRIC GROUNDING: When a cutaway shot gives `lyrics sung here`, build the visual image directly from the "
        "concrete nouns, action, or emotion of THOSE EXACT WORDS within the shared film world (do NOT fall back to "
        "objects from an earlier shot). When no lyrics are given (instrumental), build pure visual progression.\n"
        "5. CONTINUOUS HOLDS: On every shot marked [WRITE CONTINUATION OF SHOT N], you MUST output a SHOT <number>: "
        "line that stays in the EXACT SAME location, lighting, and objects as SHOT N with NO cut, keeping every moving "
        "vehicle, figure, and camera move travelling forward in the exact same direction (never reversing), while "
        "evolving the framing or atmosphere for the next line.\n"
        f"6. {people}\n"
        "7. NEVER describe text-bearing signage (no neon signs, street signs, billboards, posters, graffiti, shop "
        "lettering, or license plates) and nobody singing; plain lights and plain surfaces instead. " + IN_ENGLISH,
    ]
    return "\n".join(x for x in parts if x)


def parse_shot_director(reply: str, allowed_indices: set[int]) -> dict[int, str]:
    """Parse 'SHOT <n>: <description>' lines from the per-shot director reply."""
    out: dict[int, str] = {}
    for raw in (reply or "").replace("\r", "").splitlines():
        line = re.sub(r"^\s*(?:[-*•])\s+", "", raw).replace("**", "").strip()
        if not line or line.startswith("```"):
            continue
        m = re.match(r"^(?:SHOT\s*)?(\d+)\s*(?:\[[^\]]*\])?\s*[:\-–]\s*(.+)$", line, re.I)
        if not m:
            continue
        idx = int(m.group(1))
        desc = " ".join(m.group(2).split()).strip()
        if idx in allowed_indices and len(desc) >= 15:
            out[idx] = desc[:600]
    return out


# The tags a corpus draft may use: YuE2's own section names.
SECTION_NAMES = {"intro": "Intro", "verse": "Verse", "pre-chorus": "Pre-Chorus", "prechorus": "Pre-Chorus",
                 "chorus": "Chorus", "bridge": "Bridge", "outro": "Outro"}
# A section with no lines is an instrumental one, which only these can be.
INSTRUMENTAL_SECTIONS = {"Intro", "Bridge", "Outro"}


def _section_reply(reply: str, count: int) -> list[tuple[str, int | None, int | None]]:
    """The model's sections as (tag, first, last) line numbers, checked: every line
    once, in order, under a known tag.  Raises ValueError otherwise."""
    found = re.search(r"\[.*\]", reply or "", re.S)
    if not found:
        raise ValueError("no list of sections in the reply")
    items = json.loads(found.group(0))
    out, expect = [], 1
    for item in items:
        name = re.sub(r"[^a-z-]", "", str(item.get("tag", "")).lower().replace(" ", "-")).strip("-")
        name = re.sub(r"-?\d+$", "", name)
        tag = SECTION_NAMES.get(name)
        if not tag:
            raise ValueError(f"an unknown section {item.get('tag')!r}")
        first, last = item.get("from"), item.get("to")
        if first is None and last is None:
            if tag not in INSTRUMENTAL_SECTIONS:
                raise ValueError(f"a {tag} with no lines")
            out.append((tag, None, None))
            continue
        if not isinstance(first, int) or not isinstance(last, int) or first != expect or last < first:
            raise ValueError(f"lines out of order at {tag} {first}-{last}")
        out.append((tag, first, last))
        expect = last + 1
    if expect != count + 1:
        raise ValueError(f"it covered {expect - 1} of {count} lines")
    return out


# Singing that starts this late has an instrumental intro before it.
INTRO_SECONDS = 5.0


async def tag_sections(lines: list[dict]) -> list[tuple[str, list[str]]]:
    """Mark where each section of a corpus song begins, from the words as sung.

    The lines stay exactly as heard, in the order heard: the model only says which
    lines each section holds.  A chorus is found by its words coming back, which the
    music analysis cannot hear, and a section starts after a longer pause.  Only the
    lines and their times are sent, never the song's title or artist: it works the
    same on a recording nobody has heard.  SheetSage's sections are not sent: given
    them as a guide, the model copied them, a 16-line "verse" included, where from
    the words alone it found the verses and choruses inside it."""
    numbered = []
    before = 0.0
    for index, line in enumerate(lines, 1):
        pause = max(0.0, line["start"] - before)
        numbered.append(f"{index}. [{line['start']:.1f}s, after a {pause:.1f}s pause] {line['text']}")
        before = max(before, line["end"])
    prompt = (
        "These are the sung lines of a song recording, numbered, in the order they are sung, "
        "with the time each starts and the pause before it.\n\n" + "\n".join(numbered) + "\n\n"
        "Say which lines each section of the song holds, in order, as a songbook would mark them. "
        "Use only these tags: Intro, Verse, Pre-Chorus, Chorus, Bridge, Outro. Lines whose words come back "
        "later are usually the chorus; a new section usually starts after a longer pause. "
        "Every line must be in exactly one section, in order: never "
        "change, add, drop or reorder lines. A section with no singing, such as an instrumental intro, "
        "may be given with no lines.\n\n"
        'Reply with JSON only: a list like [{"tag": "Intro"}, {"tag": "Verse", "from": 1, "to": 4}, '
        '{"tag": "Chorus", "from": 5, "to": 8}], where from and to are line numbers.'
    )
    messages = [
        {"role": "system", "content": "You mark the sections of song lyrics. Output only the requested JSON."},
        {"role": "user", "content": prompt},
    ]
    # Room for a thinking model's thought as well as the answer (see chat_complete).
    # A thinking model can spend 4096 tokens on a long song before it answers.
    reply = await chat_complete(messages, temperature=0.2, max_tokens=8192)
    sections = _section_reply(reply, len(lines))
    texts = [line["text"] for line in lines]
    blocks = [(tag, [] if first is None else texts[first - 1:last]) for tag, first, last in sections]
    if lines[0]["start"] >= INTRO_SECONDS and blocks[0][0] != "Intro":
        blocks.insert(0, ("Intro", []))
    return blocks


def _models_url(base_url: str) -> str:
    """Normalize the base URL to point to /models endpoint."""
    cleaned = base_url.strip().rstrip("/")
    if "generativelanguage.googleapis.com" in cleaned:
        return "https://generativelanguage.googleapis.com/v1beta/openai/models"
    if cleaned.endswith("/chat/completions"):
        cleaned = cleaned[:-17].rstrip("/")
    if cleaned.endswith("/models"):
        return cleaned
    return f"{cleaned}/models"


async def fetch_models(config_override: dict[str, str] | None = None) -> list[dict[str, str]]:
    """Query the provider's /models endpoint to discover available text/chat models."""
    cfg = get_config()
    if config_override:
        cfg.update(config_override)
    models_url = _models_url(cfg["api_url"])
    api_key = cfg["api_key"]
    log.info("Fetching available models from %s...", models_url)

    headers = {
        "Content-Type": "application/json",
        "User-Agent": f"Yeufonic/{config.VERSION}",
    }
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"

    t0 = time.perf_counter()
    async with httpx.AsyncClient(timeout=15.0) as client:
        try:
            resp = await client.get(models_url, headers=headers)
        except Exception as exc:
            elapsed = time.perf_counter() - t0
            log.warning("Failed to fetch models from %s after %.2fs: %s", models_url, elapsed, exc)
            raise RuntimeError(f"Could not reach {models_url}: {exc}") from exc

    elapsed = time.perf_counter() - t0
    if resp.status_code != 200:
        err_msg = resp.text[:300]
        try:
            err_json = resp.json()
            if isinstance(err_json, dict) and "error" in err_json:
                err_msg = err_json["error"].get("message") or err_msg
        except Exception:
            pass
        log.warning("Models endpoint %s returned HTTP %d: %s", models_url, resp.status_code, err_msg)
        raise RuntimeError(f"HTTP {resp.status_code}: {err_msg}")

    try:
        data = resp.json()
    except Exception as exc:
        raise RuntimeError(f"Invalid JSON from models endpoint: {exc}") from exc

    raw_items = data.get("data") or data.get("models") or []
    excluded = (
        "embedding", "tts", "transcribe", "video", "veo", "audio", "lyria",
        "robotics", "image", "imagen", "dall-e", "whisper", "clip", "aqa",
        "babbage", "davinci", "moderation", "similarity", "search",
        "live", "bidi", "computer-use", "realtime", "omni", "deep-research",
        "antigravity", "customtools", "gemini-2.5-flash", "gemini-2.5-pro",
    )

    results: list[dict[str, str]] = []
    seen = set()
    for item in raw_items:
        mid = str(item.get("id") or item.get("name") or "").strip()
        if not mid:
            continue
        if mid.startswith("models/"):
            mid = mid[7:]
        if any(ex in mid.lower() for ex in excluded):
            continue
        if mid in seen:
            continue
        seen.add(mid)
        display_name = item.get("display_name") or item.get("name") or mid
        if display_name.startswith("models/"):
            display_name = display_name[7:]
        label = f"{display_name} ({mid})" if display_name != mid else mid
        results.append({"id": mid, "name": display_name, "label": label})

    # Sort models nicely: prioritize latest fast models, then flash, pro, mini, others
    def sort_key(m: dict[str, str]) -> tuple[int, str]:
        mid = m["id"].lower()
        if "3.8-flash" in mid or "flash-latest" in mid:
            priority = 0
        elif "flash" in mid:
            priority = 1
        elif "pro" in mid or "gpt-4o" in mid:
            priority = 2
        elif "mini" in mid:
            priority = 3
        else:
            priority = 4
        return (priority, mid)

    results.sort(key=sort_key)
    log.info("Discovered %d models from %s in %.2fs", len(results), models_url, elapsed)
    return results


# ------------------------------------------------------- hearing sung lyrics
HEAR_PROMPT = (
    "This is an isolated vocal track from a song. Transcribe the sung lyrics exactly as they "
    "are sung, one line per sung phrase, in order. Write a line out again every time it is "
    "sung, including repeated choruses. Do not add section labels, notes or commentary, and "
    "do not add words you cannot hear. If a word is unclear, write your best guess."
)
# An upload of a few megabytes and a reply of a few hundred words: measured at 7-13 s
# for a 3.5 minute song, so a minute is not enough headroom for a long one.
HEAR_TIMEOUT = 300.0


def _hear_lines(reply: str) -> list[str]:
    """The sung lines from a reply, without the section labels, fences and notes a
    model adds despite being asked not to.  The app lays out its own sections."""
    lines = []
    for raw in (reply or "").splitlines():
        line = raw.strip().strip("*").strip()
        if not line or line.startswith("```"):
            continue
        if re.fullmatch(r"[\[(].*[\])]", line):            # [Chorus], (instrumental)
            continue
        lines.append(line)
    return lines


# A model asked to write out a song it recognises may hold back and say why instead:
# the Gemini app, given a well-known song's lyrics and asked to lay them out, gave
# each section's first line and "...", then pointed at "licensed lyrics" on Genius or
# LyricFind.  Those words all match the song, so the agreement check passes them,
# and a notice would be laid out as sung lines.  These catch it.
ELIDED = re.compile(r"(\.\.\.|\u2026)\s*$")
# A notice talks about lyrics and where to find them, or refuses outright.  A sung
# line may say "genius" or "complete"; it is very unlikely to say "lyrics" with them.
NOTICE_REFUSAL = re.compile(r"\b(can(no|')t|unable to|not able to) (provide|reproduce|share|write out|transcribe)\b",
                            re.IGNORECASE)
NOTICE_LYRICS = re.compile(r"\blyrics?\b", re.IGNORECASE)
NOTICE_WHERE = re.compile(r"\b(licen[cs]ed?|copyright(ed)?|genius|lyricfind|musixmatch|azlyrics|full|complete"
                          r"|database|website|site|search(ing)?)\b", re.IGNORECASE)


def held_back(lines: list[str]) -> str | None:
    """Why a reply is not the whole song, or None when nothing says it is not."""
    # One line may trail off as sung; a held-back reply cut every section short.
    if sum(1 for line in lines if ELIDED.search(line)) >= 2:
        return "cut lines short"
    if any(NOTICE_REFUSAL.search(line) or (NOTICE_LYRICS.search(line) and NOTICE_WHERE.search(line))
           for line in lines):
        return "wrote a notice instead of the full lyrics"
    return None


async def hear_lyrics(vocal: "Path") -> list[str]:
    """Send a separated vocal to the external LLM and return the lines it hears.

    Works only with a model that accepts audio, such as Gemini through its
    OpenAI-compatible endpoint.  Nothing in the API says in advance whether a
    model does, so this simply asks: a model that refuses raises, and the caller
    falls back to Whisper.  Measured against the real lyrics of two songs, Gemini got
    1.5% and 23% of words wrong, three runs giving the same answer and adding no words.
    Whisper, once it listened to the whole vocal, got 1.5% and 25%: most of the gap
    this was built to close turned out to be Whisper's voice detector, since switched
    off (see identities.transcribe).

    The vocal goes out as mono 128 kbps MP3: about 1 MB a minute, which keeps the
    request well inside what providers accept inline."""
    import asyncio
    import base64
    import subprocess
    import tempfile
    from pathlib import Path as _Path

    with tempfile.TemporaryDirectory() as tmp:
        mp3 = _Path(tmp) / "vocal.mp3"
        done = await asyncio.to_thread(
            subprocess.run,
            ["ffmpeg", "-v", "error", "-y", "-i", str(vocal), "-ac", "1", "-b:a", "128k", str(mp3)],
            capture_output=True,
        )
        if done.returncode != 0 or not mp3.exists():
            raise RuntimeError("the vocal could not be encoded for upload")
        audio = base64.b64encode(mp3.read_bytes()).decode()
    messages = [{"role": "user", "content": [
        {"type": "text", "text": HEAR_PROMPT},
        {"type": "input_audio", "input_audio": {"data": audio, "format": "mp3"}},
    ]}]
    log.info("Asking the external LLM to hear a vocal (%.1f MB encoded)", len(audio) * 3 / 4 / 1e6)
    reply = await chat_complete(messages, temperature=0.0, timeout=HEAR_TIMEOUT)
    lines = _hear_lines(reply)
    if not lines:
        raise RuntimeError("the model returned no lyrics")
    return lines

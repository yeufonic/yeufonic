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

from app import config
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
                          sections: list[str] | None = None, feel: str = lyrics.DEFAULT_FEEL) -> dict[str, Any]:
    """Draft original lyrics using the external LLM, for a structure by name or the sections the person built."""
    prompt = lyrics.build_prompt(brief, style, structure, lines=lines, sections=sections, feel=feel)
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
                      board: dict[str, Any] | None = None) -> str:
    """What Gemma (or the external LLM) is asked for a storyline for the video model (LTX-2.5) over a take's sections:
    the scene in one line, the singer as they look, then a cue line per section saying what the story shots show, in
    the form the Animate tab reads ("chorus 1: ...", "bridge new: ...").  The singer's own shots are the app's.
    `picture` says what the picture Gemma is shown is ("the cover", "the singer"); "" when it sees none.  The take's
    title, style and words, and the picture's description: never an artist.  `board`: the Storyboard window's choices
    (mood, light, weather, things, who the instrumental shots show, the place and the singer as the person put them,
    and each section's chosen camera), for the storyline to follow."""
    board = board or {}
    chosen_cam = {cue for cue, sec in (board.get("sections") or {}).items() if sec.get("camera", "auto") != "auto"}

    def kind(s: dict) -> str:
        return {True: ", sung", False: ", instrumental"}.get(s.get("sung"), "") + \
            (", its camera move is chosen: do not describe the camera" if s["cue"] in chosen_cam else "")
    listing = "\n".join(f"- {s['cue']} ({s['start']:.0f}s to {s['end']:.0f}s, {s['end'] - s['start']:.0f} seconds{kind(s)})"
                        for s in sections)
    wanted = []
    if board.get("place"):
        wanted.append(f"The place, as the person puts it: {board['place']}")
    if board.get("looks"):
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
    who = board.get("who") or "singer"
    people = {
        "place": "In an instrumental section the shot has no people in it either. ",
        "people": "In an instrumental section people of the place may be in the shot, going about their day, never "
                  "looking at the camera; the singer is not. ",
    }.get(who, "In an instrumental section the singer may be in the shot, seen from a distance or from behind and "
               "always doing something (walking, turning away, reaching out), never standing still facing the camera "
               "and never a close-up. ")
    parts = [
        "You are a music video director writing shot descriptions for an AI video model.",
        "Write a storyline for a music video made by an image-to-video model from the song's cover picture. "
        "The video cuts between kinds of shot. The singer's shots, head and shoulders singing to the camera, are made "
        "for you. The story shots are yours to write: over the instrumental sections, and short cutaways from the "
        "singer in the sung sections.",
        f"\nThe attached picture is {picture}." if picture else "",
        f"\nThe cover picture: {scene.strip()}",
        f"Song title: {title}" if title else "",
        f"Musical style: {style}" if style else "",
        f"Lyrics:\n{lyrics_text.strip()[:3000]}" if lyrics_text and lyrics_text.strip() else "",
        f"\nWhat the person has written so far (keep its ideas):\n{current.strip()[:3000]}" if current.strip() else "",
        ("\nThe person's choices for the video (follow them):\n" + "\n".join(wanted)) if wanted else "",
        f"\nThe sections, in order:\n{listing}",
        "\nReply in exactly this form and nothing else (no headings, no markdown, no bullets):\n"
        "Line 1: the place, its light and its look as they are in the picture, in one paragraph on one line, with no "
        "people in it (the singer is the next line).\n"
        "Line 2: 'Singer: ' then the person who sings the song, in one sentence: age, hair, face, clothes, "
        + ("exactly as they look in the attached picture" if picture else "only as the cover picture's description gives them")
        + ", inventing nothing (the same person all through the video); or 'Singer: none' for a video with no singer.\n"
        "Then one line per section, in order, starting with the section's name exactly as listed, a colon, then what "
        "the story shots in that section show: '<section>: <what happens>'.\n"
        "Rules for each section's line: present tense, 30 to 60 words, concrete visible movement and one camera move "
        "(none where its camera is chosen); "
        "the energy follows the music (quiet sections calm, choruses fuller); the place carries on from section to "
        "section, and the story builds. In a sung section the shot has no people in it at all: the place, light, "
        "weather, animals and things moving. " + people +
        "Do not write the singer's own shots or the lyrics. No on-screen text. "
        "At most two sections may cut to a different shot or place: write those as '<section> new: <a full "
        "description of the new shot and its place>', since that section's story starts afresh from the cover.",
    ]
    return "\n".join(x for x in parts if x)


def tidy_storyline(reply: str) -> str:
    """A storyline reply as lines: bullets, numbering, bold and code fences taken off."""
    lines = []
    for line in (reply or "").replace("\r", "").splitlines():
        line = re.sub(r"^\s*(?:[-*•]|\d+[.)])\s+", "", line).replace("**", "").strip()
        if line and not line.startswith("```"):
            lines.append(line)
    return "\n".join(lines)


async def video_storyline(request: str) -> str:
    """The storyline from the external LLM."""
    reply = await chat_complete([{"role": "user", "content": request}], temperature=0.8, max_tokens=4096, timeout=180)
    return tidy_storyline(reply)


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

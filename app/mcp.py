"""Yeufonic as an MCP server: an agent can ask the app for songs, instrumentals and takes.

Only the part of the Model Context Protocol this needs: JSON-RPC 2.0 over one POST address (the
"streamable HTTP" transport, without sessions or server-sent streams), with the three requests a client makes
to use tools (`initialize`, `tools/list`, `tools/call`) and `ping`. A tool does what the page does, by
calling the app's own routes, so it has the same checks and the same effect, and a job it starts is an
ordinary take in the library.

It is off until `mcp.enabled` is switched on in Settings: a tool call can queue GPU work, and a client on
the same network could otherwise start it. The Host and cross-site checks the app applies to everything
apply to it too."""
from __future__ import annotations

import asyncio
import datetime
import json
import re
import time
from pathlib import Path
from typing import Any, Awaitable, Callable

from . import recipe as recipes
from . import vocalharmony, writtenharmony

PROTOCOL_VERSIONS = ("2025-06-18", "2025-03-26", "2024-11-05")
Api = Callable[..., Awaitable[Any]]      # api(method, path, json=None, params=None) -> the route's JSON

LIMIT = 100                              # most takes one call returns
MOST_WAIT = 55                           # seconds one wait_for_take may hold a call: short of a client's timeout
POLL = 2.0                               # how often it looks while waiting

# What the page sets for a new take, by the names it shows: kept here as words an agent can send, and checked
# against the app's own lists by the tests.
INTERPRETATIONS = ("standard", "tight", "loose", "settled", "restless", "wide")
HARMONY = ("familiar", "varied", "colourful", "adventurous", "outside")
VARIETY = ("calm", "normal", "lively", "bold", "quirky", "wild")
NEW_INTERPRETATION, NEW_COVER_INTERPRETATION, NEW_HARMONY = "wide", "standard", "varied"        # where a new take starts in the page
LYRIC_SHAPES = ("verse-chorus-bridge", "verse-chorus", "intro-outro", "story", "pop-pre-chorus", "hook-first", "short", "hip-hop",
                "double-bridge", "interlude", "full-pop")
LYRIC_FEELS = ("natural", "regular", "spoken", "loose", "punchy", "flowing")

_INTERPRETATION = {"interpretation": {
    "type": "string", "enum": list(INTERPRETATIONS),
    "description": "How the notes are performed: standard (YuE2's usual reading), tight (controlled, polished), loose (rougher, "
                   "spontaneous), settled (sits in a groove), restless (keeps moving, avoids repeating), wide (less obvious "
                   f"sounds). Default {NEW_INTERPRETATION} for songs and instrumentals, {NEW_COVER_INTERPRETATION} for covers."}}
_PLANNING = {
    "harmony": {"type": "string", "enum": list(HARMONY),
                "description": "How adventurous the chords are: familiar (often one loop), varied (avoids repeating chords, stays "
                               "in the key), colourful (verse and chorus differ), adventurous (borrows chords from outside the key), "
                               f"outside (further still). Default {NEW_HARMONY}, where a new take starts in the app."},
    "variety": {"type": "string", "enum": list(VARIETY),
                "description": "How freely the planner writes melody, structure and length: calm, normal (the default), lively, "
                               "bold, quirky, wild (may change key part way)."},
}
_LOCKS = {
    "key": {"type": "string", "description": "Move the plan to this key once it is written, such as 'A', 'F#' or 'Eb'. The plan's "
                                             "own mode (major or minor) is kept. A key named in the style is ignored by the planner: "
                                             "this is the way to choose one."},
    "tempo": {"type": "integer", "description": "Lock the tempo, in beats a minute (40 to 240). A tempo in the style is a hint; this "
                                                "is kept to."},
    "time": {"type": "string", "enum": ["4/4", "2/4", "3/4", "6/8"],
             "description": "The time signature the plan is written in: 3/4 for a waltz, 6/8 for a lilt. Left out, the planner "
                            "chooses, mostly in four. Not for a cover, which keeps its recording's."},
}
# A recorded voice (the Voices page): the take is rendered, then its vocal sung again in the voice.  Its settings by the
# words the editor shows; any left out are the voice's own defaults.
ROOMS = {"dry": 0.0, "subtle": 0.14, "more": 0.28}
BREATHS = {"kept": 0.15, "balanced": 0.33, "converted": 0.5}
DYNAMICS = {"take": 0.25, "even": 0.5, "voice": 1.0}
FORMANTS = {"deeper": 0.88, "a little deeper": 0.94, "as sung": 1.0, "a little brighter": 1.06, "brighter": 1.12}
_VOICE_SETTINGS = {"type": "object", "description": "This take's own settings for the voice; any left out are the voice's defaults "
                   "(see list_voices).", "properties": {
    "octave": {"type": "integer", "description": "-1, 0 or 1: a whole octave down or up, for a singer whose range is far from the take's."},
    "likeness": {"type": "number", "description": "0.25 to 1: how closely it keeps to the singer's own sounds. At 1 words the singer was "
                                                  "never heard singing can come out garbled."},
    "formant": {"type": "string", "enum": list(FORMANTS), "description": "The size of the voice, its pitch kept: deeper sounds larger, "
                                                                        "brighter smaller."},
    "blend": {"type": "number", "description": "0.25 to 1: how much of the vocal the voice sings; the rest is the rendered vocal."},
    "vocal_db": {"type": "number", "description": "The sung vocal's level in the mix, -3 to +6 dB."},
    "instruments_db": {"type": "number", "description": "The backing's level under it, -9 to 0 dB."},
    "room": {"type": "string", "enum": list(ROOMS), "description": "A short room under the vocal."},
    "brightness": {"type": "string", "enum": ["auto", "off"], "description": "auto lifts its upper range to match the rendered vocal's."},
    "breaths": {"type": "string", "enum": list(BREATHS), "description": "How far breaths and consonants keep the rendered vocal's "
                                                                        "sounds: kept stay clear, converted can tear."},
    "dynamics": {"type": "string", "enum": list(DYNAMICS), "description": "Whose loudness it follows from phrase to phrase: the take's, "
                                                                         "even, or the voice's own."},
}}
_VOICE = {
    "voice": {"type": "string", "description": "A recorded voice to sing it, by name (see list_voices): the take is rendered, then "
                                               "its vocal sung again in that voice."},
    "voice_settings": _VOICE_SETTINGS,
}
# Vocal harmony: copies of the take's own lead, retuned to sing with it, on the sections asked for.  Sections are named
# as the words name them, with their number among those of their kind ("chorus 2"); a kind alone ("chorus") is every
# one of that kind, and "whole song" every section.
WHOLE_SONG = "whole song"
_HARMONY_SECTIONS = {"type": "object", "description": "The sections to harmonise, each with its voices (up to the number "
                     "Settings allows, 3 unless changed): by kind and number as the words name them, such as \"chorus 2\" "
                     "for the second chorus; a kind alone, such as \"chorus\", for every chorus; \"whole song\" for all of "
                     "it. Voices: " + ", ".join(vocalharmony.VOICES) + ".",
                     "additionalProperties": {"type": "array", "items": {"type": "string", "enum": list(vocalharmony.VOICES)}}}
_HARMONY_MIX = {"type": "object", "description": "Each voice's level and place, by voice; left out, its own: about -8 to "
                f"-10 dB. level_db, {vocalharmony.LEVEL_MIN:g} to {vocalharmony.LEVEL_MAX:g}, is against the lead; pan, "
                f"{vocalharmony.PAN_MIN} (left) to {vocalharmony.PAN_MAX} (right), is where it sits.",
                "additionalProperties": {"type": "object", "properties": {"level_db": {"type": "number"},
                                                                          "pan": {"type": "number"}}}}
_HARMONY_SUNG_BY = {"type": "string", "enum": ["take", "yue2"], "description": "On a take sung in a recorded voice: "
                    "\"take\" (the default) has that voice sing the harmony, \"yue2\" has YuE2's own voice sing it, from "
                    "the render before the voice sang it."}
_VOCAL_HARMONY = {"vocal_harmony": {"type": "object", "description": "Harmony voices added as the take is rendered, sung "
                  "by the take's own voice: such as {\"sections\": {\"chorus\": [\"third_above\"]}}. Not for an "
                  "instrumental.", "properties": {"sections": _HARMONY_SECTIONS, "voices": _HARMONY_MIX,
                                                    "sung_by": _HARMONY_SUNG_BY}}}
_SONG_ONLY = {
    "follow_structure": {"type": "boolean", "description": "Plan exactly the sections the lyrics name, in order, and no others. "
                                                          "Default false: the planner may add an intro, an outro or an interlude, or "
                                                          "leave a section out."},
    "voices_follow_cues": {"type": "boolean", "description": "Move each line cued [male voice] or [female voice] in the lyrics to "
                                                            "where that voice sings. Default true; it does nothing without cues."},
}

TOOLS: list[dict] = [
    {
        "name": "list_takes",
        "description": "List takes in the library, newest first: id, title, kind (song, cover or instrumental), "
                       "status, length, style and when it was made. Titles are NOT unique: several takes can share one, "
                       "and `same_title_count` says so. When you show takes to a person, ALWAYS include the `short_id` as a "
                       "column, so they can name one exactly (every tool accepts it). Act on a take by its id; when more than "
                       "one matches what the person said, show the choices (short_id, made, length, style) and ask which. "
                       "Takes made from a take by try_more (or Variations and Checkpoints in the app) are kept INSIDE it and "
                       "are not in this list: a take that holds some says how many in `takes_inside` (and `being_made` for "
                       "those not finished), and `inside` with its id lists them. A query finds takes wherever they are, and "
                       "one found inside another says which in `inside_of`. Use get_take for one in full.",
        "inputSchema": {"type": "object", "properties": {
            "query": {"type": "string", "description": "Words that must appear in the title, style or lyrics."},
            "space": {"type": "string", "description": "Only the takes in this space, by name (see list_spaces)."},
            "favourites": {"type": "boolean", "description": "Only starred takes."},
            "inside": {"type": "string", "description": "The id of a take: list the finished takes kept inside it."},
            "limit": {"type": "integer", "description": f"How many, at most {LIMIT}. Default 20."},
        }},
    },
    {
        "name": "get_take",
        "description": "One take in full: how it was made, its status, any error, its lyrics or structure, and "
                       "once it has audio a `listen_url`. You cannot play sound yourself: to let the person hear the take, "
                       "open listen_url in their default browser (for example `xdg-open URL`, `wslview URL` or "
                       "`explorer.exe URL` in WSL, `open URL` on a Mac, `start URL` on Windows). Do not download the file.",
        "inputSchema": {"type": "object", "required": ["take_id"], "properties": {
            "take_id": {"type": "string"},
            "include_score": {"type": "boolean", "description": "Also return the score (ABC text). Default false: it is long."},
        }},
    },
    {
        "name": "wait_for_take",
        "description": "Wait for a take that is being made, for up to about a minute, and return as soon as it is done or "
                       "has failed (or, for a take that is not rendering, as soon as its plan is ready). Returns the same "
                       "as get_take plus `finished`: if it is false the take is still going, so call this again. Use this "
                       "after make_song, make_instrumental or render_take rather than asking the person to check back.",
        "inputSchema": {"type": "object", "required": ["take_id"], "properties": {
            "take_id": {"type": "string"},
            "seconds": {"type": "integer", "description": f"How long to wait, at most {MOST_WAIT}. Default 45."},
        }},
    },
    {
        "name": "list_spaces",
        "description": "The spaces takes are kept in, with how many each holds.",
        "inputSchema": {"type": "object", "properties": {}},
    },
    {
        "name": "make_instrumental",
        "description": "Make an instrumental from a style (and optionally a structure such as "
                       "'[intro]\\n[verse]\\n[chorus]\\n[outro]'). It plans the score and, unless render is false, "
                       "renders it. Takes minutes: check progress with get_take. Returns the new take.",
        "inputSchema": {"type": "object", "required": ["style"], "properties": {
            "style": {"type": "string", "description": "Comma-separated tags: genre, mood, instruments, tempo."},
            "structure": {"type": "string", "description": "One section tag per line, each with its time, such as "
                                                           "'[intro 0:00-0:10]\\n[verse 0:10-0:30]'. Omit and one is made for "
                                                           "max_duration (default about 2.5 minutes): leave it out unless the person "
                                                           "named the sections."},
            "max_duration": {"type": "integer", "description": "The most seconds the take may run, 10 to 900. Left out, the app's own setting (360 unless changed), raised to fit a longer plan. "
                                                                 "Ask for the length wanted: 60 for a minute."},
            "title": {"type": "string"},
            "seed": {"type": "integer"},
            "space": {"type": "string", "description": "The space to make it in, by name, such as \"EDM\" (see list_spaces). "
                                                      "Omit for the default space."},
            "style_lora": {"type": "string", "description": "A style LoRA to use, by name or title (see list_style_loras). Its "
                                                           "trigger word is added to the style for you."},
            "lora_planner": {"type": "number", "description": "How strongly it shapes the plan, 0 to 3. Default: the strength saved with it."},
            "lora_sound": {"type": "number", "description": "How strongly it shapes the sound, 0 to 3. Default: the strength saved with it."},
            "render": {"type": "boolean", "description": "Render as well as plan. Default true."},
            **_INTERPRETATION, **_PLANNING, **_LOCKS}},
    },
    {
        "name": "make_song",
        "description": "Make a song from a style and lyrics (section tags like [Verse] and [Chorus] in the lyrics). "
                       "It plans the score and, unless render is false, renders it. Takes minutes: check progress "
                       "with get_take. Returns the new take.",
        "inputSchema": {"type": "object", "required": ["style", "lyrics"], "properties": {
            "style": {"type": "string"},
            "lyrics": {"type": "string"},
            "max_duration": {"type": "integer", "description": "The most seconds the take may run, 10 to 900. Left out, the app's own setting (360 unless changed), raised to fit a longer plan. "
                                                                 "Ask for the length wanted: 60 for a minute."},
            "title": {"type": "string"},
            "seed": {"type": "integer"},
            "space": {"type": "string", "description": "The space to make it in, by name, such as \"EDM\" (see list_spaces). "
                                                      "Omit for the default space."},
            "style_lora": {"type": "string", "description": "A style LoRA to use, by name or title (see list_style_loras). Its "
                                                           "trigger word is added to the style for you."},
            "lora_planner": {"type": "number", "description": "How strongly it shapes the plan, 0 to 3. Default: the strength saved with it."},
            "lora_sound": {"type": "number", "description": "How strongly it shapes the sound, 0 to 3. Default: the strength saved with it."},
            "render": {"type": "boolean", "description": "Render as well as plan. Default true."},
            **_INTERPRETATION, **_PLANNING, **_LOCKS, **_SONG_ONLY, **_VOICE, **_VOCAL_HARMONY}},
    },
    {
        "name": "list_recordings",
        "description": "The recordings in the library that a cover can be made from: id, title, length, whether it has a score "
                       "(a cover needs one) and whether its words are known. Recordings can share a title: use the id.",
        "inputSchema": {"type": "object", "properties": {
            "query": {"type": "string", "description": "Words that must appear in the title."},
        }},
    },
    {
        "name": "make_cover",
        "description": "Make a cover of a recording from the library: the same song and melody, sung and played in a new style. "
                       "Needs the recording's id from list_recordings and a score for it. If no lyrics are given, the words heard "
                       "in the recording (or last used for a cover of it) are used. It renders straight away and takes minutes: "
                       "follow it with wait_for_take.",
        "inputSchema": {"type": "object", "required": ["recording_id", "style"], "properties": {
            "recording_id": {"type": "string"},
            "style": {"type": "string", "description": "Comma-separated tags: genre, mood, instruments, voice."},
            "lyrics": {"type": "string", "description": "Words with section tags like [Verse]. Omit to use the recording's own."},
            "title": {"type": "string"},
            "seed": {"type": "integer"},
            "max_duration": {"type": "integer", "description": "The most seconds it may run, 10 to 900. Default: the recording's length plus a margin."},
            "space": {"type": "string", "description": "The space to make it in, by name. Omit for the default space."},
            "style_lora": {"type": "string", "description": "A style LoRA to use, by name or title (see list_style_loras). Its "
                                                           "trigger word is added to the style for you."},
            "lora_planner": {"type": "number", "description": "How strongly it shapes the plan, 0 to 3. Default: the strength saved with it."},
            "lora_sound": {"type": "number", "description": "How strongly it shapes the sound, 0 to 3. Default: the strength saved with it."},
            **_INTERPRETATION, **_LOCKS, **_VOICE, **_VOCAL_HARMONY}},
    },
    {
        "name": "list_voices",
        "description": "The recorded voices on the Voices page that a song or cover can be sung in (the voice option of make_song, "
                       "make_cover and render_take): each one's name, whether it is ready, and its default settings. Empty when "
                       "the voice service is not running here.",
        "inputSchema": {"type": "object", "properties": {}},
    },
    {
        "name": "list_style_loras",
        "description": "The style LoRAs installed: ones trained on a corpus of songs, which carry a sound (and sometimes a voice). "
                       "Gives each one's name, title, trigger word, saved strengths and the styles it learned.",
        "inputSchema": {"type": "object", "properties": {}},
    },
    {
        "name": "try_more",
        "description": "Make more takes from an existing one: the same score and words rendered again with new seeds, as several "
                       "new takes to listen to together (the Try more button). Each is queued; follow them with wait_for_take. "
                       "They are kept inside the take they were made from (see list_takes), and a take that is itself inside "
                       "another cannot have more made from it.",
        "inputSchema": {"type": "object", "required": ["take_id"], "properties": {
            "take_id": {"type": "string"},
            "count": {"type": "integer", "description": "How many, 1 to 8. Default 4."},
        }},
    },
    {
        "name": "status",
        "description": "How busy Yeufonic is: which engine it runs (ComfyUI or yue2.cpp), whether that is online, what is running now "
                       "and with what progress, what is waiting, and whether a LoRA is being trained (which holds the GPU). Check "
                       "this before queuing something long. get_take says which engine rendered a take.",
        "inputSchema": {"type": "object", "properties": {}},
    },
    {
        "name": "transcribe_recording",
        "description": "Transcribe a recording in the library into a score, which a cover is made from. Takes a minute or two on the GPU. "
                       "Waits up to `wait_seconds` and returns the state; call again (or list_recordings) while it is still running. "
                       "Recordings can share a title: use the id from list_recordings.",
        "inputSchema": {"type": "object", "required": ["recording_id"], "properties": {
            "recording_id": {"type": "string"},
            "wait_seconds": {"type": "integer", "description": f"How long to wait for it, at most {MOST_WAIT}. Default 45."},
            "again": {"type": "boolean", "description": "Transcribe even though it has a score: this replaces the score, edits and all."},
        }},
    },
    {
        "name": "make_stems",
        "description": "Split a finished take into its parts. `kind` is 'four' (vocals, drums, bass and the rest, the default), "
                       "'vocals_and_instruments' (two parts, the usual choice for a backing track or an acapella), or 'six' (adds guitar "
                       "and piano). Runs on the CPU for minutes, beside other work. Follow it with get_stems.",
        "inputSchema": {"type": "object", "required": ["take_id"], "properties": {
            "take_id": {"type": "string"},
            "kind": {"type": "string", "enum": ["four", "vocals_and_instruments", "six"]},
            "only": {"type": "array", "items": {"type": "string"},
                     "description": "Keep only these parts, such as [\"vocals\"] (the others are still separated, not saved)."},
            "format": {"type": "string", "enum": ["wav", "flac", "mp3"], "description": "Default: the format set in Settings."},
        }},
    },
    {
        "name": "get_stems",
        "description": "The stems made from a take: each set's state, progress and, once done, its files with a link to open or save each "
                       "and one for the whole set as a zip. Waits up to `wait_seconds` for one that is still being made.",
        "inputSchema": {"type": "object", "required": ["take_id"], "properties": {
            "take_id": {"type": "string"},
            "wait_seconds": {"type": "integer", "description": f"How long to wait for a running set, at most {MOST_WAIT}. Default 0: just look."},
        }},
    },
    {
        "name": "star_take",
        "description": "Star a take (or, with starred false, unstar it). Use the take's id: titles are not unique.",
        "inputSchema": {"type": "object", "required": ["take_id"], "properties": {
            "take_id": {"type": "string"},
            "starred": {"type": "boolean", "description": "Default true."},
        }},
    },
    {
        "name": "rename_take",
        "description": "Change a take's title. Use the take's id: titles are not unique.",
        "inputSchema": {"type": "object", "required": ["take_id", "title"], "properties": {
            "take_id": {"type": "string"},
            "title": {"type": "string"},
        }},
    },
    {
        "name": "move_take",
        "description": "Move a take to another space, by the space's name. Reversible: move it back. Take the id from "
                       "list_takes; never act on a title, since several takes can share one.",
        "inputSchema": {"type": "object", "required": ["take_id", "space"], "properties": {
            "take_id": {"type": "string"},
            "space": {"type": "string", "description": "The space to move it to, by name (see list_spaces)."},
        }},
    },
    {
        "name": "delete_take",
        "description": "Delete a take for good: its audio and its record cannot be got back. Two steps. Called with just "
                       "take_id it deletes NOTHING and returns what it would delete, with any other takes that share the "
                       "title. Show the person that, ask whether to go ahead, and only if they say yes call again with "
                       "confirm true. A starred take also needs even_if_starred true, and the person must have said so. "
                       "Take the id from list_takes; never act on a title.",
        "inputSchema": {"type": "object", "required": ["take_id"], "properties": {
            "take_id": {"type": "string"},
            "confirm": {"type": "boolean", "description": "True only after the person has agreed to this deletion."},
            "even_if_starred": {"type": "boolean", "description": "Needed as well when the take is starred."},
        }},
    },
    {
        "name": "render_take",
        "description": "Render a planned take, or render a finished one again (with new_seed for a different result). With "
                       "voice, it is sung in that recorded voice this time (\"none\" for the model's own singing); left out, it "
                       "keeps the voice it had. With vocal_harmony, that harmony is added as it renders ({} for none); left "
                       "out, it keeps the harmony it was asked for. To harmonise a finished take without rendering it again, "
                       "use add_vocal_harmony.",
        "inputSchema": {"type": "object", "required": ["take_id"], "properties": {
            "take_id": {"type": "string"},
            "new_seed": {"type": "boolean"},
            **_VOICE,
            **_VOCAL_HARMONY,
        }},
    },
    {
        "name": "add_vocal_harmony",
        "description": "Add harmony voices to a finished song or cover: a new take with them, the original left as it is. "
                       "They are made from the take's own vocal, retuned, without rendering, in a minute or two. get_take "
                       "lists the take's `sections` by the names to use. A take imported with its harmony already in its "
                       "audio is rendered again with the new one instead. Notes written in the score's Harmony lane "
                       "(V: Harmony, the piano roll's; get_take's `harmony_written_in`) are sung too, in place of voices "
                       "chosen for their sections: sections may then be {}, and their level and pan are voices.written. "
                       "Follow it with wait_for_take.",
        "inputSchema": {"type": "object", "required": ["take_id", "sections"], "properties": {
            "take_id": {"type": "string"},
            "sections": _HARMONY_SECTIONS,
            "voices": _HARMONY_MIX,
            "sung_by": _HARMONY_SUNG_BY,
        }},
    },
    {
        "name": "cancel_take",
        "description": "Stop a take that is queued or running.",
        "inputSchema": {"type": "object", "required": ["take_id"], "properties": {"take_id": {"type": "string"}}},
    },
    {
        "name": "sing_again",
        "description": "The same score sung again with a new seed: a new take beside the original with a different voice and "
                       "slightly different phrasing (the Sing again button). The original is left as it is. Follow it with "
                       "wait_for_take.",
        "inputSchema": {"type": "object", "required": ["take_id"], "properties": {"take_id": {"type": "string"}}},
    },
    {
        "name": "make_variations",
        "description": "The same score and seed rendered once in each interpretation asked for (the Variations button), so the "
                       "only difference between them is how the notes are performed. They are kept inside the take they were "
                       "made from, like try_more's. Follow them with wait_for_take.",
        "inputSchema": {"type": "object", "required": ["take_id"], "properties": {
            "take_id": {"type": "string"},
            "interpretations": {"type": "array", "items": {"type": "string", "enum": list(INTERPRETATIONS)},
                                "description": "Which to make. Default: every one but the take's own."},
        }},
    },
    {
        "name": "new_words",
        "description": "The same score sung with other words: a new take beside the original, keeping its melody, key and tempo "
                       "(writing a new plan for new words would make a new tune). Not for an instrumental. Follow it with "
                       "wait_for_take.",
        "inputSchema": {"type": "object", "required": ["take_id", "lyrics"], "properties": {
            "take_id": {"type": "string"},
            "lyrics": {"type": "string", "description": "The new words, with section tags like [Verse]."},
            "title": {"type": "string", "description": "Default: the take's title with \"new words\" after it."},
            "new_seed": {"type": "boolean", "description": "Sing it with a new seed as well. Default false: the take's own."},
            **_INTERPRETATION,
        }},
    },
    {
        "name": "instrumental_from_take",
        "description": "The same score as an instrumental: the sung melody moved to an instrument and the words left out, as a new "
                       "take beside the original (the Make an instrumental button). Follow it with wait_for_take.",
        "inputSchema": {"type": "object", "required": ["take_id"], "properties": {
            "take_id": {"type": "string"},
            "title": {"type": "string", "description": "Default: the take's title with \"instrumental\" after it."},
        }},
    },
    {
        "name": "replan_take",
        "description": "Write a new plan for a take that has no audio yet (planned with render false, or whose plan failed), with "
                       "the same words and style, and optionally other planning settings. It replaces that take's score. For a "
                       "take that has audio, make a new take instead (make_song, new_words, try_more).",
        "inputSchema": {"type": "object", "required": ["take_id"], "properties": {
            "take_id": {"type": "string"},
            **_PLANNING, **_LOCKS,
            "follow_structure": _SONG_ONLY["follow_structure"],
        }},
    },
    {
        "name": "jam_roll",
        "description": "Jam (the app's Jam window): roll a short pass of an existing take with a new sound, to hear another take of "
                       "the same song. The pass keeps the take's melody and chords (its score) and renders them with the style given, "
                       "and is kept out of the library, in Jam's own space (see list_jam_passes); a take made from a pass, or a "
                       "Full Song, goes to the space the take came from. Use full_song true on a pass the person likes to render "
                       "the whole song with that pass's seed, as a new take in that space. replan true writes a new plan (new "
                       "chords and groove) from the take's words first. A sung pass sings the take's own words; a take with no "
                       "words gives instrumentals only. Queued: follow it with wait_for_take.",
        "inputSchema": {"type": "object", "required": ["take_id"], "properties": {
            "take_id": {"type": "string", "description": "The take to roll from: a library take (the Seed) or a pass from list_jam_passes."},
            "style": {"type": "string", "description": "The new sound, as comma-separated tags (genre, instruments, production, mood). "
                                                      "Omit to keep the take's own style."},
            "tempo": {"type": "integer", "description": "Beats per minute for the pass. Omit to keep the take's."},
            "instrumental": {"type": "boolean", "description": "True for no vocals. Default: as the take is."},
            "avoid": {"type": "string", "description": "What to steer away from, as tags: a hint, not a guarantee."},
            "replan": {"type": "boolean", "description": "Write a new plan from the take's words first (Plan & Roll): new chords, "
                                                         "groove and structure, for a change bigger than the sound. Slower. Default false."},
            "full_song": {"type": "boolean", "description": "Render the whole song rather than a short pass, as a take in the space the "
                                                            "take came from. From a pass, it keeps that pass's seed. Default false."},
            "seconds": {"type": "integer", "description": "How long a short pass runs. Default: the app's Length of a Jam pass setting (40)."},
            "style_lora": {"type": "string", "description": "A style LoRA to use, by name or title (see list_style_loras); its trigger word is added for you."},
            "lora_planner": {"type": "number", "description": "How strongly it shapes the plan, 0 to 3."},
            "lora_sound": {"type": "number", "description": "How strongly it shapes the sound, 0 to 3."},
            **_VOICE}},
    },
    {
        "name": "list_jam_passes",
        "description": "The passes rolled in Jam (by jam_roll or the Jam window), newest first. They are not in the library or any "
                       "space. Keep one by moving it to a space (move_take), make it whole with jam_roll and full_song true, or "
                       "remove it for good with delete_take.",
        "inputSchema": {"type": "object", "properties": {
            "limit": {"type": "integer", "description": "How many, 1 to 200. Default 20."},
        }},
    },
    {
        "name": "take_out",
        "description": "Make a take that is kept inside another (one made by try_more or make_variations) a take of its own "
                       "again, in the same space.",
        "inputSchema": {"type": "object", "required": ["take_id"], "properties": {"take_id": {"type": "string"}}},
    },
    {
        "name": "list_playlists",
        "description": "The playlists, with how many takes each holds and their length. Liked is always there and holds the "
                       "starred takes; Videos holds the takes that have a music video, and fills itself. With `playlist`, the takes in that one.",
        "inputSchema": {"type": "object", "properties": {
            "playlist": {"type": "string", "description": "A playlist's name: list the takes in it."},
        }},
    },
    {
        "name": "create_playlist",
        "description": "Make a new, empty playlist. Names must differ from the ones there are.",
        "inputSchema": {"type": "object", "required": ["name"], "properties": {
            "name": {"type": "string"},
            "description": {"type": "string"},
        }},
    },
    {
        "name": "add_to_playlist",
        "description": "Put takes in a playlist, by the playlist's name. A take already there stays once. Putting a take in "
                       "Liked stars it.",
        "inputSchema": {"type": "object", "required": ["playlist", "take_ids"], "properties": {
            "playlist": {"type": "string"},
            "take_ids": {"type": "array", "items": {"type": "string"}},
        }},
    },
    {
        "name": "remove_from_playlist",
        "description": "Take takes out of a playlist. The takes themselves are kept. Taking one out of Liked unstars it.",
        "inputSchema": {"type": "object", "required": ["playlist", "take_ids"], "properties": {
            "playlist": {"type": "string"},
            "take_ids": {"type": "array", "items": {"type": "string"}},
        }},
    },
    {
        "name": "make_picture",
        "description": "Make a new picture for a take, replacing the one it has, as the editor's Picture button does. It is "
                       "described and drawn the way Settings say (on this computer or by the external service). Drawing on "
                       "this computer waits until no song is being made, so it can take a while. Waits up to `wait_seconds` and "
                       "returns where it is; once ready, `picture_url` opens it in a browser (get_take gives it too).",
        "inputSchema": {"type": "object", "required": ["take_id"], "properties": {
            "take_id": {"type": "string"},
            "wait_seconds": {"type": "integer", "description": f"How long to wait for it, at most {MOST_WAIT}. Default 45."},
        }},
    },
    {
        "name": "list_styles",
        "description": "Styles ready to use: the person's saved styles, then the app's built-in ones. Without a query it gives the "
                       "saved styles in full and only the names of the built-in ones; with a query, every style whose name or "
                       "text has those words, in full. Use a style's text as the `style` of make_song, make_instrumental or "
                       "make_cover.",
        "inputSchema": {"type": "object", "properties": {
            "query": {"type": "string", "description": "Words to look for, such as \"synthwave\" or \"female vocals\"."},
        }},
    },
    {
        "name": "save_style",
        "description": "Keep a style under a name, beside the person's other saved styles in the app's style menu. A name already "
                       "saved (ignoring case) is written over: say so to the person first.",
        "inputSchema": {"type": "object", "required": ["name", "style"], "properties": {
            "name": {"type": "string"},
            "style": {"type": "string", "description": "The style text, without any style LoRA's trigger word."},
        }},
    },
    {
        "name": "create_space",
        "description": "Make a new, empty space to keep takes in. Names must differ from the ones there are (see list_spaces).",
        "inputSchema": {"type": "object", "required": ["name"], "properties": {"name": {"type": "string"}}},
    },
    {
        "name": "write_lyrics",
        "description": "Have the app write lyrics from a short brief, in its own song shapes, as the Write lyrics button does "
                       "(with the external LLM if one is set, else on this computer). It waits up to `wait_seconds`; if the words "
                       "are not ready, call again with the `draft_id` it returns. The words come back with a title, ready for "
                       "make_song or new_words. You can write lyrics yourself too: use this when the person asks for the "
                       "app's, or for one of its shapes or feels.",
        "inputSchema": {"type": "object", "properties": {
            "brief": {"type": "string", "description": "What the song is about, in a sentence or two."},
            "style": {"type": "string", "description": "The style it will be sung in, which colours the words."},
            "shape": {"type": "string", "enum": list(LYRIC_SHAPES), "description": "Which sections, in order. Default "
                                                                                   "verse-chorus-bridge."},
            "sections": {"type": "array", "items": {"type": "string"},
                         "description": "Sections of your own, in order, such as [\"Intro\", \"Verse\", \"Chorus\"], in place of a shape."},
            "lines": {"type": "integer", "description": "Lines in each section, 2 to 12. Default 6."},
            "feel": {"type": "string", "enum": list(LYRIC_FEELS),
                     "description": "How the lines sound: natural (short and long mixed, some rhymes; the default), regular (even "
                                    "rhyming lines), spoken (conversational, like rap), loose (some rhymes, very different "
                                    "lengths), punchy (short lines, repeated phrases), flowing (long lines that run on)."},
            "draft_id": {"type": "string", "description": "Wait again for a draft already asked for, instead of asking for a new one."},
            "wait_seconds": {"type": "integer", "description": f"How long to wait for the words, at most {MOST_WAIT}. Default 45."},
        }},
    },
    {
        "name": "save_take_recipe",
        "description": "A take's recipe, as the app's Save > Take gives it: what made the take (title, style, words, score, seeds, "
                       "settings, LoRAs by name, the mastering rack's settings) but not its audio. Returns the `recipe` itself, "
                       "which you can show, keep, change or write to a file named `file_name`, and links a person's browser "
                       "downloads: `recipe_url` (the recipe alone) and, once the take has audio, `with_audio_url` (the audio in "
                       "the format asked, with the recipe, as one zip). A recipe holds nothing of this install, so it can be "
                       "shared; import_take makes a new take from it here or on another Yeufonic.",
        "inputSchema": {"type": "object", "required": ["take_id"], "properties": {
            "take_id": {"type": "string"},
            "format": {"type": "string", "enum": ["flac", "wav", "mp3", "mp4"],
                       "description": "The audio's format in with_audio_url. Default flac. mp4 is a video of the take's picture, "
                                      "for a take that has one."},
        }},
    },
    {
        "name": "import_take",
        "description": "Make a new take from a recipe (a take file, `*.yeufonic.json`, as save_take_recipe or the app's Save gives it), "
                       "in a space if one is named. The take holds the plan, ready to render, and is not rendered: call "
                       "render_take with its id, or change it first. To change a recipe before importing it (another style or "
                       "LoRA, the same score and seed), edit its `take` object: the take's title, style, lyrics, seed and "
                       "settings are there. A LoRA it names that is not installed here is listed in `missing_loras`. A take "
                       "arrives as the kind it was saved as; a cover is linked to its recording when that recording is in "
                       "the library (`recording`: linked), and otherwise renders its own score (`recording`: missing).",
        "inputSchema": {"type": "object", "properties": {
            "recipe": {"type": "object", "description": "The recipe, as a JSON object."},
            "recipe_text": {"type": "string", "description": "Or the recipe file's text, when that is what you have."},
            "space": {"type": "string", "description": "The space to put it in, by name (see list_spaces). Default: Default."},
        }},
    },
]

# Without times the planner writes plans of ten minutes and more for an instrumental, which the app rejects as
# unreadable, so an instrumental an agent asks for always gets a structure with times, sized to the length asked.
_SHAPES = (                       # (longest song this shape is for, in seconds; sections with their weights)
    (100, (("intro", 1), ("verse", 3), ("chorus", 3), ("outro", 1))),
    (190, (("intro", 1), ("verse", 3), ("chorus", 3), ("verse", 3), ("chorus", 3), ("outro", 1))),
    (900, (("intro", 1), ("verse", 3), ("chorus", 3), ("verse", 3), ("chorus", 3), ("bridge", 2), ("chorus", 3), ("outro", 1))),
)
DEFAULT_SECONDS = 150


def _mmss(seconds: int) -> str:
    return f"{seconds // 60}:{seconds % 60:02d}"


def timed_structure(total: int) -> str:
    """Sections with times that add up to `total` seconds, in the form the instrumental LoRA reads."""
    total = max(30, min(900, int(total)))                  # four sections of five seconds or more need about this
    sections = next(shape for limit, shape in _SHAPES if total <= limit)
    weight = sum(w for _, w in sections)
    lengths = [max(5, round(total * w / weight)) for _, w in sections]
    lengths[-1] += total - sum(lengths)                    # rounding goes to the last section
    if lengths[-1] < 5:                                    # a very short song: take it from the longest
        longest = lengths.index(max(lengths[:-1]))
        lengths[longest] -= 5 - lengths[-1]
        lengths[-1] = 5
    out, clock = [], 0
    for (name, _), length in zip(sections, lengths):
        out.append(f"[{name} {_mmss(clock)}-{_mmss(clock + length)}]")
        clock += length
    return "\n".join(out)


JAM_SPACE = "__jam__"
TAKE_TOOLS = ("jam_roll", "try_more", "make_stems", "get_stems", "get_take", "wait_for_take", "move_take", "delete_take", "render_take", "cancel_take",
              "star_take", "rename_take", "sing_again", "make_variations", "new_words", "instrumental_from_take", "replan_take",
              "take_out", "make_picture", "save_take_recipe", "add_vocal_harmony")
_BRIEF = ("id", "title", "kind", "status", "duration", "style", "favourite", "error")


def _when(stamp: Any) -> str | None:
    """A time a person can tell takes apart by."""
    try:
        return datetime.datetime.fromtimestamp(float(stamp)).strftime("%Y-%m-%d %H:%M")
    except (TypeError, ValueError, OSError):
        return None


def _brief(take: dict, spaces: dict | None = None) -> dict:
    out = {key: take.get(key) for key in _BRIEF if take.get(key) not in (None, "")}
    out["has_audio"] = bool(take.get("has_audio"))
    out["short_id"] = str(take.get("id") or "")[:6]
    out["made"] = _when(take.get("created_at"))
    if spaces and take.get("space_id") in spaces:
        out["space"] = spaces[take["space_id"]]           # the name, which an agent can say to a person
    if take.get("children"):
        out["takes_inside"] = take["children"]            # list them with list_takes and `inside`
    if take.get("children_pending"):
        out["being_made"] = take["children_pending"]
    if take.get("parent_id"):
        out["inside_of"] = {"id": take["parent_id"], "title": take.get("parent_title")}
    return out


async def _space_names(api: Api) -> dict:
    return {space["id"]: space["name"] for space in await api("GET", "/api/spaces")}


_WORDS_HEAD = re.compile(r"^\s*\[([^\]]+)\]\s*$", re.M)


def _words_sections(lyrics: str | None) -> list[str]:
    """The sections of the words by kind, in order, as the page reads them: [Verse], [Chorus 2]; voice cues are not."""
    kinds = []
    for head in _WORDS_HEAD.finditer(lyrics or ""):
        if re.search("voice", head.group(1), re.I):
            continue
        kind = vocalharmony.kind_of(head.group(1))
        if vocalharmony.KIND.match(kind):
            kinds.append(kind)
    return kinds


def _score_sections(abc: str | None) -> list[str]:
    return [name for name, _, _ in vocalharmony.section_spans(abc)]


def _harmony_asked(raw: Any, where: str = "vocal_harmony") -> dict | None:
    """The harmony an agent asked for, by section name: {"sections": {name: [voice, ...]}, "voices": ..., "sung_by": ...},
    names and voices in the app's spelling.  None for none asked."""
    if raw in (None, "", {}):
        return None
    if not isinstance(raw, dict):
        raise ApiRefused(f"{where} must be an object such as {{\"sections\": {{\"chorus\": [\"third_above\"]}}}}.")
    sections = raw.get("sections")
    if sections in (None, {}):
        return None
    if not isinstance(sections, dict):
        raise ApiRefused("sections names each section, such as \"chorus 2\", with a list of its voices.")
    out: dict[str, Any] = {"sections": {}}
    for name, voices in sections.items():
        if isinstance(voices, str):
            voices = [voices]
        if not isinstance(voices, list):
            raise ApiRefused(f"the voices for '{name}' must be a list, such as [\"third_above\"].")
        out["sections"][re.sub(r"\s+", " ", str(name).strip().lower())] = [
            re.sub(r"[\s-]+", "_", str(v).strip().lower()) for v in voices]
    mix = raw.get("voices")
    if mix:
        if not isinstance(mix, dict):
            raise ApiRefused("voices gives each voice's level_db and pan, by voice.")
        out["voices"] = {re.sub(r"[\s-]+", "_", str(k).strip().lower()): v for k, v in mix.items()}
    if raw.get("sung_by"):
        out["sung_by"] = str(raw["sung_by"]).strip().lower()
    return out


def _harmony_on(asked: dict, kinds: list[str]) -> dict[int, list[str]]:
    """Each asked-for section as its place among `kinds` (the sections in order, by kind), -1 for the whole of a song
    whose sections are not named.  A kind alone is every section of that kind; a numbered one wins over it."""
    names = vocalharmony.numbered(kinds)
    picks: dict[int, list[str]] = {}
    ordered = sorted(asked["sections"].items(), key=lambda item: bool(vocalharmony.PART.match(item[0])))
    for key, voices in ordered:
        if key in (WHOLE_SONG, "whole", "all"):
            for index in range(len(kinds)) if kinds else [-1]:
                picks[index] = voices
            continue
        hits = [i for i, name in enumerate(names) if name == key] or [i for i, kind in enumerate(kinds) if kind == key]
        if not hits:
            there = ", ".join(names) if names else "none: use \"whole song\""
            raise ApiRefused(f"there is no section called '{key}'. The sections are: {there}.")
        for index in hits:
            picks[index] = voices
    return picks


def _harmony_extra(asked: dict) -> dict:
    return {key: asked[key] for key in ("voices", "sung_by") if asked.get(key)}


def _harmony_pending(asked: dict, abc: str | None, lyrics: str | None) -> dict:
    """A harmony to add as a take renders, by section of the words ("chorus 2"), so it lands on the plan's sections as
    the plan writes them: the score's sections where it has any, else the words'."""
    kinds = [vocalharmony.kind_of(name) for name in _score_sections(abc)] or _words_sections(lyrics)
    if not kinds and not (abc or "").strip():
        raise ApiRefused("the words name no sections ([Verse], [Chorus]) to put a harmony on.")
    picks = _harmony_on(asked, kinds)
    if not kinds:
        return {"sections": {"-1": picks[-1]}, **_harmony_extra(asked)}
    names = vocalharmony.numbered(kinds)
    return {"parts": {names[index]: voices for index, voices in picks.items()}, **_harmony_extra(asked)}


def _harmony_words(take: dict) -> dict | None:
    """A take's harmony as an agent asks for one: sections by name, voices, who sings it."""
    harmony = recipes.harmony_of(take)
    if not harmony:
        return None
    sections = harmony.get("parts") or harmony.get("kinds") or {}
    if harmony.get("sections"):
        sections = {WHOLE_SONG: voices for voices in harmony["sections"].values()}
    return {"sections": sections, **_harmony_extra(harmony)}


def _full(take: dict, include_score: bool, spaces: dict | None = None, base: str = "") -> dict:
    out = {key: value for key, value in take.items()
           if value is not None and key not in ("abc", "audio_path", "prompt_id", "live", "weak_dismissed", "voice_mix",
                                                "vocal_harmony", "vocal_harmony_from")}
    # The sections a harmony can be asked for on, by name, and the one it has.
    names = vocalharmony.numbered([vocalharmony.kind_of(n) for n in _score_sections(take.get("abc"))])
    if names and take.get("kind") != "instrumental":
        out["sections"] = names
    harmony = _harmony_words(take)
    if harmony:
        out["vocal_harmony"] = harmony
    if take.get("vocal_harmony_from"):
        out["harmony_made_from"] = take["vocal_harmony_from"]
    # Notes written in the score's Harmony lane (the piano roll's), sung by the take's own voice where they are.
    if writtenharmony.has_written(take.get("abc")):
        out["harmony_written_in"] = [names[k] if 0 <= k < len(names) else WHOLE_SONG
                                     for k in sorted(writtenharmony.written_sections(take.get("abc")))]
    if spaces and take.get("space_id") in spaces:
        out["space"] = spaces[take["space_id"]]
    if take.get("live"):
        out["progress"] = take["live"]
    if include_score:
        out["score"] = take.get("abc")
    if take.get("has_audio"):
        out["audio_url"] = f"/api/takes/{take['id']}/audio"
        # A link a person's browser plays. The agent cannot play sound itself: to let them hear it, open this.
        out["listen_url"] = f"{base}/api/takes/{take['id']}/audio"
    return out


def _settled(take: dict) -> bool:
    """Whether there is nothing more to wait for: done, failed, stopped, or a plan that is not going on to render."""
    status = take.get("status")
    if status in ("done", "failed", "cancelled", "stopped"):
        return True
    return status == "planned" and not take.get("auto_render")


MIN_PREFIX = 4


async def _take_id(api: Api, asked: Any) -> str:
    """The full id of the take a person or agent named: the whole id, or the start of it (as many characters as shown in
    the short_id column), when only one take begins that way. A title is never taken for an id."""
    ident = str(asked or "").strip().lower()
    if not ident:
        raise ApiRefused("which take? Give its id (the short_id column of list_takes will do).")
    try:
        await api("GET", f"/api/takes/{ident}")
        return ident
    except ApiRefused:
        pass
    if len(ident) < MIN_PREFIX or not all(ch in "0123456789abcdef" for ch in ident):
        raise ApiRefused(f"no such take: '{asked}'. Use a take's id, or the start of it from the short_id column (at least {MIN_PREFIX} characters).")
    found = [take for take in await api("GET", "/api/takes", params={"limit": 5000}) if take["id"].startswith(ident)]
    # Jam's passes are kept out of that list, and are named by their short ids too.
    found += [take for take in await api("GET", "/api/takes", params={"limit": 5000, "space_id": JAM_SPACE})
              if take["id"].startswith(ident)]
    if not found:
        raise ApiRefused(f"no such take: '{asked}'")
    if len(found) > 1:
        raise ApiRefused(f"'{asked}' starts {len(found)} takes (" + ", ".join(f"{take['id']} {take.get('title')!r}" for take in found[:6]) +
                         "). Use more of the id.")
    return found[0]["id"]


async def _space_of(api: Api, asked: Any) -> str | None:
    """The id of the space an agent named, by name (any case, with or without the word "space") or by id.
    None when it named none. A name that matches nothing is an error that lists the spaces there are."""
    name = str(asked or "").strip()
    if not name:
        return None
    spaces = await api("GET", "/api/spaces")
    for space in spaces:
        if space["id"] == name:
            return space["id"]
    wanted = {name.lower()}
    if name.lower().endswith(" space"):
        wanted.add(name[:-6].strip().lower())
    found = [space for space in spaces if space["name"].strip().lower() in wanted]
    if len(found) == 1:
        return found[0]["id"]
    names = ", ".join(space["name"] for space in spaces)
    raise ApiRefused(f"{'More than one space is' if found else 'No space is'} called '{name}'. The spaces are: {names}.")


_LORA_KINDS = ("planner", "decoder", "both", "unknown")


async def _style_loras(api: Api) -> list[dict]:
    """The style LoRAs the app offers: not the ones it applies for its own reasons."""
    state = await api("GET", "/api/state")
    return [item for item in (state.get("options") or {}).get("loras") or []
            if not item.get("reserved") and item.get("kind") in _LORA_KINDS]


def _lora_brief(item: dict) -> dict:
    strengths = item.get("strengths") or {}
    styles = [style.get("title") for style in (item.get("styles") or []) if style.get("title")][:12]
    out = {"name": item["name"], "title": item.get("title"), "trigger": item.get("trigger"), "kind": item.get("kind"),
           "saved_planner": strengths.get("planner"), "saved_sound": strengths.get("sound"),
           "note": (item.get("note") or "")[:300] or None, "learned_styles": styles or None}
    return {key: value for key, value in out.items() if value is not None}


def _has_tag(style: str, word: str) -> bool:
    return word.strip().lower() in [tag.strip().lower() for tag in style.split(",")]


async def _with_lora(api: Api, args: dict, body: dict) -> None:
    """Add the style LoRA an agent asked for to a create request: resolved by name or title, its trigger word put first
    in the style (a LoRA does very little without it), and its strengths the ones asked for, else the ones saved with it."""
    asked = str(args.get("style_lora") or "").strip()
    if not asked:
        return
    loras = await _style_loras(api)
    want = asked.lower()
    found = [item for item in loras if want in (item["name"].lower(), item["name"].lower().removesuffix(".safetensors"),
                                                 str(item.get("title") or "").strip().lower())]
    if len(found) != 1:
        names = ", ".join(f"{item.get('title') or item['name']}" for item in loras) or "none are installed"
        raise ApiRefused(f"{'More than one style LoRA is' if found else 'No style LoRA is'} called '{asked}'. They are: {names}.")
    item = found[0]
    strengths = item.get("strengths") or {}
    body["style_lora"] = item["name"]
    body["style_lora_clip"] = float(args["lora_planner"]) if args.get("lora_planner") is not None else float(strengths.get("planner", 1.0))
    body["style_lora_model"] = float(args["lora_sound"]) if args.get("lora_sound") is not None else float(strengths.get("sound", 1.0))
    trigger = (item.get("trigger") or "").strip()
    if trigger and not _has_tag(body.get("style", ""), trigger):
        body["style"] = trigger + (", " + body["style"] if body.get("style") else "")


def _voice_words(voice: dict) -> dict:
    """A voice's settings (its defaults, or a take's own) by the names the voice options use."""
    out = {}
    for key, name in (("octave", "octave"), ("likeness", "likeness"), ("wet", "blend"), ("level_db", "vocal_db"),
                      ("backing_db", "instruments_db")):
        if voice.get(key) is not None:
            out[name] = voice[key]
    for key, name, table in (("room", "room", ROOMS), ("protect", "breaths", BREATHS), ("dynamics", "dynamics", DYNAMICS),
                             ("formant", "formant", FORMANTS)):
        if voice.get(key) is not None:
            out[name] = min(table, key=lambda word: abs(table[word] - float(voice[key])))
    if voice.get("brightness") is not None:
        out["brightness"] = "auto" if voice["brightness"] else "off"
    return out


async def _voices(api: Api) -> list[dict]:
    if not (await api("GET", "/api/voices/service")).get("ok"):
        return []
    return await api("GET", "/api/voices")


async def _with_voice(api: Api, args: dict, body: dict, none_allowed: bool = False) -> None:
    """The recorded voice an agent named, by name (any case) or id, and the take's own settings for it, into a request."""
    asked = str(args.get("voice") or "").strip()
    if not asked:
        if args.get("voice_settings"):
            raise ApiRefused("voice_settings needs a voice to apply to.")
        return
    if none_allowed and asked.lower() == "none":
        body["voice_id"], body["voice_mix"] = "", {}
        return
    voices = [v for v in await _voices(api) if v.get("state") == "ready"]
    if not voices:
        raise ApiRefused("No recorded voice can sing here: the voice service is not running, or no voice is ready.")
    found = [v for v in voices if v["id"] == asked] or [v for v in voices if v["name"].strip().lower() == asked.lower()]
    if len(found) != 1:
        names = ", ".join(v["name"] for v in voices)
        raise ApiRefused(f"{'More than one voice is' if found else 'No ready voice is'} called '{asked}'. The voices are: {names}.")
    settings = args.get("voice_settings") or {}
    if not isinstance(settings, dict):
        raise ApiRefused("voice_settings must be an object.")
    mix: dict = {}
    for name, key in (("octave", "octave"), ("likeness", "likeness"), ("blend", "wet"), ("vocal_db", "level_db"),
                      ("instruments_db", "backing_db")):
        if settings.get(name) is not None:
            try:
                mix[key] = float(settings[name])
            except (TypeError, ValueError):
                raise ApiRefused(f"voice_settings.{name} must be a number.") from None
    for name, key, table in (("room", "room", ROOMS), ("breaths", "protect", BREATHS), ("dynamics", "dynamics", DYNAMICS),
                             ("formant", "formant", FORMANTS)):
        if settings.get(name) is not None:
            word = str(settings[name]).strip().lower()
            if word not in table:
                raise ApiRefused(f"voice_settings.{name} must be one of: {', '.join(table)}")
            mix[key] = table[word]
    if settings.get("brightness") is not None:
        word = str(settings["brightness"]).strip().lower()
        if word not in ("auto", "off"):
            raise ApiRefused("voice_settings.brightness must be auto or off")
        mix["brightness"] = 1 if word == "auto" else 0
    body["voice_id"] = found[0]["id"]
    body["voice_mix"] = mix


async def _voice_of_take(api: Api, take: dict, voices: list[dict] | None = None) -> dict:
    """What a take says about its recorded voice: the name, and its own settings where it has them."""
    if not take.get("voice_id"):
        return {}
    voices = voices if voices is not None else await _voices(api)
    found = next((v for v in voices if v["id"] == take["voice_id"]), None)
    if not found:
        return {}
    out = {"voice": found["name"]}
    own = take.get("voice_mix")
    if isinstance(own, str):
        try:
            own = json.loads(own or "{}")
        except ValueError:
            own = {}
    if own:
        out["voice_settings"] = _voice_words(own)
    return out


def _one_of(args: dict, key: str, choices: tuple, default: str | None = None) -> str | None:
    """A named choice an agent sent, checked against the names there are."""
    value = str(args.get(key) or "").strip().lower() or default
    if value is not None and value not in choices:
        raise ApiRefused(f"{key} must be one of: {', '.join(choices)}")
    return value


def _whole(args: dict, key: str) -> int:
    try:
        return int(args[key])
    except (TypeError, ValueError):
        raise ApiRefused(f"{key} must be a whole number") from None


async def _shape(api: Api, args: dict, body: dict, planning: bool = False, song: bool = False, new: bool = True,
                 cover: bool = False) -> None:
    """Put the settings that shape a take into a request, by the names the page shows. A new take starts where the page's
    does (Varied, Wide for songs and instrumentals, Standard for covers; Familiar on an engine without the harmony node,
    which cannot go higher); anything left out of a request about an existing take keeps what that take has."""
    default_interp = (NEW_COVER_INTERPRETATION if cover else NEW_INTERPRETATION) if new else None
    interpretation = _one_of(args, "interpretation", INTERPRETATIONS, default_interp)
    if interpretation:
        body["interpretation"] = interpretation
    if planning:
        start = None
        if new and not args.get("harmony"):
            options = (await api("GET", "/api/state")).get("options") or {}
            start = NEW_HARMONY if options.get("harmony_available") else None
        harmony = _one_of(args, "harmony", HARMONY, start)
        if harmony:
            body["harmony"] = HARMONY.index(harmony)
        variety = _one_of(args, "variety", VARIETY)
        if variety:
            body["variety"] = variety
    if str(args.get("key") or "").strip():
        body["target_key"] = str(args["key"]).strip()
    if args.get("tempo") not in (None, ""):
        body["target_bpm"] = _whole(args, "tempo")
    if args.get("time") in ("4/4", "2/4", "3/4", "6/8"):
        body["target_meter"] = args["time"]
    if song:
        for asked, field in (("follow_structure", "follow_structure"), ("voices_follow_cues", "voice_cues")):
            if args.get(asked) is not None:
                body[field] = 1 if args[asked] else 0


async def _playlist_of(api: Api, asked: Any) -> dict:
    """The playlist an agent named, by name (any case) or id. A name that matches nothing lists the ones there are."""
    name = str(asked or "").strip()
    playlists = await api("GET", "/api/playlists")
    found = [p for p in playlists if p["id"] == name] or [p for p in playlists if p["name"].strip().lower() == name.lower()]
    if len(found) == 1:
        return found[0]
    names = ", ".join(p["name"] for p in playlists)
    raise ApiRefused(f"{'More than one playlist is' if found else 'No playlist is'} called '{name}'. The playlists are: {names}.")


_DRAWING = ("queued", "writing", "drawing", "cutting")


async def _picture_url(api: Api, take: dict, base: str) -> str | None:
    """Where the picture shown for a take is, as the page shows it: its own, or for a take kept inside another, always
    that take's."""
    owner = take.get("parent_id") or take["id"]
    art = await api("GET", f"/api/takes/{owner}/art")
    if art.get("plain") or not art.get("has"):
        return None
    return f"{base}/api/takes/{owner}/art.png?v={art.get('v')}"


_STATIC = Path(__file__).with_name("static")
_CANNED = re.compile(r"name:\s*'((?:[^'\\]|\\.)*)',\s*prompt:\s*'((?:[^'\\]|\\.)*)'")


def builtin_styles() -> list[dict]:
    """The style menu's own styles, read from the page's script so there is one list."""
    script = (_STATIC / "app.js").read_text(encoding="utf-8")
    block = script[script.index("var CANNED_STYLES = ["):]
    block = block[:block.index("\n];")]
    return [{"name": re.sub(r"\\(.)", r"\1", name), "style": re.sub(r"\\(.)", r"\1", prompt)}
            for name, prompt in _CANNED.findall(block)]


def _matches(query: str, *texts: str) -> bool:
    words = query.lower().split()
    haystack = " ".join(texts).lower()
    return all(word in haystack for word in words)


def _made(made: dict, **more: Any) -> dict:
    """A new take a route queued, as an agent wants it: its id and short id, and what to do next."""
    out = {"id": made["id"], "short_id": made["id"][:6], "title": made.get("title"), "seed": made.get("seed"), **more}
    out["next"] = "It is rendering. Use wait_for_take with its id."
    return {key: value for key, value in out.items() if value is not None}


def _text(value: Any, error: bool = False) -> dict:
    return {"content": [{"type": "text", "text": value if isinstance(value, str) else json.dumps(value, indent=2, default=str)}],
            "isError": error}


_KINDS = {"four": "htdemucs", "vocals_and_instruments": "htdemucs_2s", "six": "htdemucs_6s"}
_TRANSCRIBING = ("queued", "running")


def _stem_set(item: dict, base: str) -> dict:
    out = {"id": item["id"], "status": item.get("status"), "model": item.get("model"), "parts": item.get("wanted"),
           "format": item.get("fmt"), "progress": item.get("progress"), "stage": item.get("stage"), "error": item.get("error")}
    if item.get("files"):
        out["files"] = [{"name": f["name"], "url": f"{base}/api/stem-sets/{item['id']}/{f['file']}"} for f in item["files"]]
        out["zip_url"] = f"{base}/api/stem-sets/{item['id']}/zip"
    return {key: value for key, value in out.items() if value not in (None, "")}


async def call_tool(name: str, args: dict, api: Api, base: str = "") -> dict:
    """Run one tool. A refusal from the app comes back as an error result the agent can read."""
    args = dict(args or {})
    try:
        if name in TAKE_TOOLS:
            args["take_id"] = await _take_id(api, args.get("take_id"))
        if name == "list_takes":
            limit = max(1, min(LIMIT, int(args.get("limit") or 20)))
            params = {"limit": limit, "q": args.get("query") or "", "favourite": bool(args.get("favourites"))}
            space = await _space_of(api, args.get("space") or args.get("space_id"))
            if space:
                params["space_id"] = space
            if args.get("inside"):
                params["inside"] = await _take_id(api, args["inside"])
            spaces = await _space_names(api)
            takes = await api("GET", "/api/takes", params=params)
            voices = await _voices(api) if any(take.get("voice_id") for take in takes) else []
            found = [{**_brief(take, spaces), **{k: v for k, v in (await _voice_of_take(api, take, voices)).items() if k == "voice"}}
                     for take in takes]
            same = {}
            for item in found:
                same[item.get("title")] = same.get(item.get("title"), 0) + 1
            for item in found:
                if same[item.get("title")] > 1:
                    item["same_title_count"] = same[item.get("title")]       # so an agent knows the title is not enough
            return _text(found)
        if name == "get_take":
            take = await api("GET", f"/api/takes/{args['take_id']}")
            result = _full(take, bool(args.get("include_score")), await _space_names(api), base)
            result.update(await _voice_of_take(api, take))
            result["picture_url"] = await _picture_url(api, take, base)
            return _text({key: value for key, value in result.items() if value is not None})
        if name == "wait_for_take":
            wait = max(1, min(MOST_WAIT, int(args.get("seconds") or 45)))
            deadline, started = time.monotonic() + wait, time.monotonic()
            while True:
                take = await api("GET", f"/api/takes/{args['take_id']}")
                if _settled(take) or time.monotonic() >= deadline:
                    break
                await asyncio.sleep(min(POLL, max(0.05, deadline - time.monotonic())))
            result = _full(take, False, await _space_names(api), base)
            result.update(await _voice_of_take(api, take))
            picture = await _picture_url(api, take, base)
            if picture:
                result["picture_url"] = picture
            result["finished"] = _settled(take)
            result["waited_seconds"] = round(time.monotonic() - started, 1)
            return _text(result)
        if name == "list_spaces":
            return _text(await api("GET", "/api/spaces"))
        if name in ("make_instrumental", "make_song"):
            body = {"style": args["style"], "auto_render": args.get("render") is not False}
            space = await _space_of(api, args.get("space") or args.get("space_id"))
            if space:
                body["space_id"] = space
            for key in ("title", "seed", "max_duration"):
                if args.get(key) not in (None, ""):
                    body[key] = args[key]
            await _with_lora(api, args, body)
            await _shape(api, args, body, planning=True, song=name == "make_song")
            if name == "make_song":
                await _with_voice(api, args, body)
                asked = _harmony_asked(args.get("vocal_harmony"))
                if asked:
                    body["vocal_harmony"] = _harmony_pending(asked, None, args["lyrics"])
            if name == "make_instrumental":
                # What the person asked for, or a timed structure for the length: never bare, which fails.
                body["structure"] = str(args.get("structure") or "").strip() or timed_structure(
                    int(args.get("max_duration") or DEFAULT_SECONDS))
                if not args.get("max_duration") and not args.get("structure"):
                    body["max_duration"] = DEFAULT_SECONDS + 30
                    body["cap_typed"] = False
                made = await api("POST", "/api/instrumentals", json=body)
            else:
                body["lyrics"] = args["lyrics"]
                made = await api("POST", "/api/songs", json=body)
            return _text(_brief(made, await _space_names(api)) if isinstance(made, dict) and "id" in made else made)
        if name == "list_recordings":
            query = str(args.get("query") or "").strip().lower()
            found = [{"id": r["id"], "title": r["title"], "length": r.get("duration"), "has_score": bool(r.get("has_score")),
                      "transcription": r.get("transcribe_state"), "words_known": bool(r.get("has_lyrics")),
                      "covers_made": r.get("take_count")}
                     for r in await api("GET", "/api/sources") if not query or query in (r.get("title") or "").lower()]
            return _text(found[:LIMIT])
        if name == "list_style_loras":
            return _text([_lora_brief(item) for item in await _style_loras(api)])
        if name == "make_cover":
            source = await api("GET", f"/api/sources/{args['recording_id']}")
            if not (source.get("abc") or "").strip():
                return _text(f"'{source.get('title')}' has no score yet, and a cover is made from its score. Transcribe it in the "
                             "app first (the Transcribe button beside the recording).", True)
            lyrics = str(args.get("lyrics") or "").strip()
            if not lyrics:
                heard = await api("GET", f"/api/sources/{args['recording_id']}/lyrics")
                lyrics = (heard.get("lyrics") or heard.get("last_used") or "").strip()
            sources = {r["id"]: r for r in await api("GET", "/api/sources")}
            seconds = (sources.get(source["id"]) or {}).get("score_seconds")
            body = {"source_id": source["id"], "style": args["style"], "lyrics": lyrics,
                    "max_duration": float(args["max_duration"]) if args.get("max_duration") else min(900.0, float(int(seconds or 350) + 10)),
                    "cap_typed": bool(args.get("max_duration"))}
            for key in ("title", "seed"):
                if args.get(key) not in (None, ""):
                    body[key] = args[key]
            space = await _space_of(api, args.get("space"))
            if space:
                body["space_id"] = space
            await _with_lora(api, args, body)
            await _shape(api, args, body, cover=True)
            await _with_voice(api, args, body)
            asked = _harmony_asked(args.get("vocal_harmony"))
            if asked:
                body["vocal_harmony"] = _harmony_pending(asked, source.get("abc"), lyrics)
            made = await api("POST", "/api/takes", json=body)
            if isinstance(made, dict) and "id" in made:
                return _text({"kind": "cover", **_brief(made, await _space_names(api))})     # the route's reply does not say
            return _text(made)
        if name == "try_more":
            count = max(1, min(8, int(args.get("count") or 4)))
            made = await api("POST", f"/api/takes/{args['take_id']}/tries", json={"mode": "seeds", "count": count})
            return _text({"queued": [{"id": t["id"], "short_id": t["id"][:6], "title": t["title"], "seed": t["seed"]}
                                     for t in made.get("created", [])],
                          "next": "Each is rendering. Use wait_for_take on any of them, or list_takes to see them all."})
        if name == "status":
            state = await api("GET", "/api/state")
            engine, current = state.get("engine") or {}, state.get("current")
            training = state.get("training")
            out = {"version": state.get("version"), "engine": engine.get("name"), "engine_version": engine.get("version"),
                   "engine_online": bool(engine.get("online")),
                   "engine_starting": bool(engine.get("starting")), "engine_error": engine.get("error"),
                   "running_now": ({"id": current.get("id"), "kind": current.get("kind"), "label": current.get("label"),
                                    "seconds": current.get("elapsed"), "progress": current.get("progress")} if current else None),
                   "waiting": [{"kind": q.get("kind"), "title": q.get("title"), "state": q.get("state")} for q in state.get("queue") or []
                               if q.get("state") != "running"],
                   "training": ({"lora": training.get("lora_name"), "progress": training.get("progress"), "stage": training.get("stage")}
                                if training else None),
                   "gpu": engine.get("gpu")}
            if not out["engine_online"]:
                out["advice"] = "The engine is not online, so nothing can be planned or rendered yet."
            return _text({key: value for key, value in out.items() if value not in (None, [], "")})
        if name == "save_take_recipe":
            take = await api("GET", f"/api/takes/{args['take_id']}")
            recipe = await api("GET", f"/api/takes/{args['take_id']}/recipe")
            fmt = args.get("format") or "flac"
            if fmt not in ("flac", "wav", "mp3", "mp4"):
                raise ApiRefused("the format must be flac, wav, mp3 or mp4")
            out = {"take_id": take["id"], "short_id": take["id"][:6], "title": take.get("title"),
                   "file_name": recipes.filename(take.get("title")),
                   "recipe_url": f"{base}/api/takes/{take['id']}/recipe", "recipe": recipe}
            if take.get("has_audio") and fmt == "mp4" and not take.get("art"):
                out["note"] = "This take has no picture, so it cannot be saved as a video: ask for flac, wav or mp3."
            elif take.get("has_audio"):
                out["with_audio_url"] = f"{base}/api/takes/{take['id']}/audio?download=true&format={fmt}&recipe=true"
            else:
                out["note"] = "This take has no audio yet, so there is only the recipe to save."
            return _text(out)
        if name == "import_take":
            recipe = args.get("recipe")
            if recipe is None and args.get("recipe_text"):
                try:
                    recipe = json.loads(args["recipe_text"])
                except ValueError as exc:
                    raise ApiRefused(f"recipe_text is not JSON: {exc}") from exc
            if not isinstance(recipe, dict):
                raise ApiRefused("give the recipe, as an object in `recipe` or as the file's text in `recipe_text`")
            body = {"recipe": recipe}
            space = await _space_of(api, args.get("space"))
            if space:
                body["space_id"] = space
            made = await api("POST", "/api/takes/import", json=body)
            out = {"id": made["id"], "short_id": made["id"][:6], "title": made.get("title"), "kind": made.get("kind"),
                   "status": "planned"}
            if made.get("missing_loras"):
                out["missing_loras"] = made["missing_loras"]
                out["about_loras"] = ("These LoRAs, named in the file, are not installed here. Rendering without them sounds "
                                      "different: install them (list_style_loras shows what is here) or change the take first.")
            if made.get("recording"):
                out["recording"] = made["recording"]
                out["about_recording"] = ("It is linked to its recording, in the library." if made["recording"] == "linked"
                                          else "Its recording is not on this PC: it renders its own score, and is linked "
                                               "to the recording once that is imported.")
            out["next"] = "It holds the plan and is not rendered. Use render_take with its id, then wait_for_take."
            return _text(out)
        if name == "transcribe_recording":
            ident = args["recording_id"]
            before = await api("GET", f"/api/sources/{ident}")
            if (before.get("abc") or "").strip() and before.get("transcribe_state") == "done" and not args.get("again"):
                return _text({"recording_id": ident, "title": before.get("title"), "transcription": "done", "has_score": True,
                              "next": "It already has a score, so nothing was run. Pass again true to transcribe it again (it replaces the score)."})
            try:
                await api("POST", f"/api/sources/{ident}/transcribe")
            except ApiRefused as refused:
                if "already being transcribed" not in str(refused):
                    raise
            wait = max(0, min(MOST_WAIT, int(args.get("wait_seconds") if args.get("wait_seconds") is not None else 45)))
            deadline = time.monotonic() + wait
            while True:
                source = await api("GET", f"/api/sources/{ident}")
                if source.get("transcribe_state") not in _TRANSCRIBING or time.monotonic() >= deadline:
                    break
                await asyncio.sleep(min(POLL, max(0.05, deadline - time.monotonic())))
            state = source.get("transcribe_state")
            out = {"recording_id": ident, "title": source.get("title"), "transcription": state,
                   "has_score": bool((source.get("abc") or "").strip())}
            if state == "failed":
                out["error"] = source.get("transcribe_error")
            elif state in _TRANSCRIBING:
                out["next"] = "Still transcribing: call again to wait longer."
            return _text({key: value for key, value in out.items() if value not in (None, "")})
        if name == "make_stems":
            kind = str(args.get("kind") or "four")
            if kind not in _KINDS:
                return _text(f"kind must be one of: {', '.join(_KINDS)}", True)
            body = {"model": _KINDS[kind], "stems": list(args.get("only") or [])}
            if args.get("format"):
                body["format"] = args["format"]
            made = await api("POST", f"/api/takes/{args['take_id']}/stems", json=body)
            return _text({"stem_set": made.get("id"), "parts": made.get("stems"), "format": made.get("format"), "status": made.get("status"),
                          "next": "Separating on the CPU takes minutes. Call get_stems with this take's id, with wait_seconds to wait."})
        if name == "get_stems":
            wait = max(0, min(MOST_WAIT, int(args.get("wait_seconds") or 0)))
            deadline = time.monotonic() + wait
            while True:
                sets = await api("GET", "/api/stem-sets", params={"take_id": args["take_id"]})
                running = [item for item in sets if item.get("status") in ("queued", "running")]
                if not running or time.monotonic() >= deadline:
                    break
                await asyncio.sleep(min(POLL, max(0.05, deadline - time.monotonic())))
            if not sets:
                return _text({"take_id": args["take_id"], "stem_sets": [], "message": "No stems have been made for this take. Use make_stems."})
            return _text({"take_id": args["take_id"], "stem_sets": [_stem_set(item, base) for item in sets], "any_running": bool(running)})
        if name == "star_take":
            starred = args.get("starred") is not False
            await api("POST", f"/api/takes/{args['take_id']}/favourite", params={"value": starred})
            return _text({"take_id": args["take_id"], "starred": starred})
        if name == "rename_take":
            return _text(await api("POST", f"/api/takes/{args['take_id']}/rename", json={"title": str(args.get("title") or "")}))
        if name == "move_take":
            space = await _space_of(api, args.get("space"))
            if not space:
                return _text("say which space to move it to", True)
            await api("POST", f"/api/takes/{args['take_id']}/move", json={"space_id": space})
            return _text(_brief(await api("GET", f"/api/takes/{args['take_id']}"), await _space_names(api)))
        if name == "delete_take":
            take = await api("GET", f"/api/takes/{args['take_id']}")
            if take.get("favourite") and not args.get("even_if_starred"):
                return _text(f"'{take.get('title')}' ({take['id']}) is starred, so it was not deleted. If the person really wants it "
                             "gone, ask them, then call again with confirm and even_if_starred both true.", True)
            inside = (take.get("children") or 0) + (take.get("children_pending") or 0)
            if not args.get("confirm"):
                spaces = await _space_names(api)
                same = [t for t in await api("GET", "/api/takes", params={"q": take.get("title") or "", "limit": LIMIT})
                        if t["id"] != take["id"] and t.get("title") == take.get("title")]
                return _text({
                    "deleted": False,
                    "message": "NOTHING WAS DELETED. This is the take that would be. Show the person its details, ask whether to "
                               "delete it for good, and if they agree call delete_take again with confirm true."
                               + (f" It holds {inside} other take{'' if inside == 1 else 's'} made from it, which would be "
                                  "deleted with it: say so." if inside else ""),
                    "would_delete": _brief(take, spaces) | ({"running": "it is being made and would be stopped"}
                                                           if take.get("status") in ("queued", "running") else {}),
                    "other_takes_with_this_title": [_brief(t, spaces) for t in same],
                })
            await api("DELETE", f"/api/takes/{args['take_id']}", params={"permanent": "true"})
            return _text({"deleted": True, "take": {"id": take["id"], "title": take.get("title"), "made": _when(take.get("created_at"))}})
        if name == "sing_again":
            return _text(_made(await api("POST", f"/api/takes/{args['take_id']}/revoice")))
        if name == "make_variations":
            take = await api("GET", f"/api/takes/{args['take_id']}")
            asked = [str(item).strip().lower() for item in args.get("interpretations") or []]
            unknown = [item for item in asked if item not in INTERPRETATIONS]
            if unknown:
                return _text(f"no interpretation called {', '.join(unknown)}: they are {', '.join(INTERPRETATIONS)}", True)
            wanted = asked or [item for item in INTERPRETATIONS if item != take.get("interpretation")]
            made = await api("POST", f"/api/takes/{args['take_id']}/variations", json={"interpretations": wanted})
            return _text({"queued": [{"id": t["id"], "short_id": t["id"][:6], "title": t["title"], "interpretation": t["interpretation"]}
                                     for t in made.get("created", [])],
                          "next": "Each is rendering, inside the take they came from. Use wait_for_take on any of them, or "
                                  "list_takes with `inside` to see them all."})
        if name == "new_words":
            body = {"lyrics": str(args.get("lyrics") or ""), "reseed": bool(args.get("new_seed"))}
            if args.get("title"):
                body["title"] = args["title"]
            await _shape(api, args, body, new=False)
            return _text(_made(await api("POST", f"/api/takes/{args['take_id']}/words", json=body)))
        if name == "instrumental_from_take":
            body = {"title": args["title"]} if args.get("title") else {}
            return _text(_made(await api("POST", f"/api/takes/{args['take_id']}/instrumental", json=body)))
        if name == "replan_take":
            take = await api("GET", f"/api/takes/{args['take_id']}")
            if take.get("has_audio"):
                return _text(f"'{take.get('title')}' has audio, and a new plan would leave it out of step with its score. Make a "
                             "new take instead: make_song with its words and style, new_words, or try_more.", True)
            body: dict = {}
            await _shape(api, args, body, planning=True, new=False)
            body.pop("interpretation", None)
            if args.get("follow_structure") is not None:
                body["follow_structure"] = 1 if args["follow_structure"] else 0
            made = await api("POST", f"/api/takes/{args['take_id']}/replan", json=body)
            return _text({"id": take["id"], "short_id": take["id"][:6], "title": take.get("title"), "seed": made.get("seed"),
                          "next": "A new plan is being written. Use wait_for_take with its id."})
        if name == "jam_roll":
            take = await api("GET", f"/api/takes/{args['take_id']}")
            if take.get("space_id") == "trash":
                return _text("That take is in Trash: restore it before jamming on it.", True)
            pass_of_jam = take.get("space_id") == JAM_SPACE
            full = bool(args.get("full_song"))
            instrumental = args["instrumental"] if args.get("instrumental") is not None else take.get("kind") == "instrumental"
            words = "" if take.get("kind") == "instrumental" else (take.get("lyrics") or "")
            if not instrumental and not words.strip():
                return _text("That take has no words to sing: roll it with instrumental true.", True)
            style = str(args.get("style") or "").strip() or take.get("style") or ""
            tempo = args.get("tempo") or take.get("target_bpm")
            if args.get("tempo") and not re.search(r"\b\d{2,3}\s*bpm\b", style, re.I):
                style = f"{style}, {int(args['tempo'])} BPM" if style else f"{int(args['tempo'])} BPM"
            settings = {item["key"]: item.get("value") for item in (await api("GET", "/api/settings")).get("settings", [])}
            seconds = int(args.get("seconds") or settings.get("jam.pass_seconds") or 40)
            cap = float(settings.get("takes.cap") or 360)
            body = {
                "title": take.get("title") or "Jam", "space_id": (take.get("trashed_from") if pass_of_jam else take.get("space_id")) or "default",
                "snippet": not full, "base_take_id": take["id"], "lock_score": not args.get("replan"),
                "instrumental": bool(instrumental), "style": style, "lyrics": "" if instrumental else words,
                "structure": (take.get("lyrics") or "") if take.get("kind") == "instrumental" else "",
                "max_duration": cap if full else seconds, "target_bpm": tempo,
                "realaudio": take.get("realaudio") is None or bool(take.get("realaudio")), "normalise": bool(take.get("normalise")),
                "sampler_steps": take.get("sampler_steps") if (full and pass_of_jam) else (32 if full else 24),
            }
            if args.get("avoid"):
                body["avoid"] = args["avoid"]
            if full and pass_of_jam and take.get("seed") is not None:
                body["seed"] = take["seed"]          # the pass made whole, not another take of the score
            body["title"] = f"{body['title']} (Jam)" if full else f"{body['title']} \u00b7 Jam pass"
            await _with_lora(api, args, body)
            await _with_voice(api, args, body)
            made = await api("POST", "/api/jam/roll", json=body)
            where = "a take in the space it came from" if full else "a pass in Jam's space (list_jam_passes)"
            return _text(_made(made, kept_as=where, keeps_score=not args.get("replan")))
        if name == "list_jam_passes":
            limit = max(1, min(200, int(args.get("limit") or 20)))
            passes = await api("GET", "/api/takes", params={"limit": limit, "space_id": JAM_SPACE})
            spaces = await _space_names(api)
            return _text([{**_brief(p), "jam_of_space": spaces.get(p.get("trashed_from"))} for p in passes])
        if name == "take_out":
            made = await api("POST", f"/api/takes/{args['take_id']}/promote")
            return _text({"id": made["id"], "was_inside": made.get("was_inside"),
                          "message": "It is a take of its own again, in the same space."})
        if name == "list_playlists":
            if not str(args.get("playlist") or "").strip():
                return _text([{"name": p["name"], "takes": p.get("count"), "minutes": round((p.get("total_duration") or 0) / 60, 1),
                               "description": p.get("description") or None, "liked": p["id"] == "liked" or None}
                              for p in await api("GET", "/api/playlists")])
            playlist = await _playlist_of(api, args["playlist"])
            full = await api("GET", f"/api/playlists/{playlist['id']}")
            spaces = await _space_names(api)
            return _text({"name": full["name"], "description": full.get("description") or None, "takes": [_brief(t, spaces) for t in full.get("items") or []]})
        if name == "create_playlist":
            if any(p["name"].strip().lower() == str(args.get("name") or "").strip().lower() for p in await api("GET", "/api/playlists")):
                return _text(f"there is already a playlist called {args.get('name')}", True)
            made = await api("POST", "/api/playlists", json={"name": str(args.get("name") or ""), "description": str(args.get("description") or "")})
            return _text({"name": made["name"], "description": made.get("description") or None, "takes": 0})
        if name in ("add_to_playlist", "remove_from_playlist"):
            playlist = await _playlist_of(api, args.get("playlist"))
            asked = args.get("take_ids")
            if isinstance(asked, str):
                asked = [asked]
            if not asked:
                return _text("say which takes, by id", True)
            ids = [await _take_id(api, item) for item in asked]
            for ident in ids:
                if name == "add_to_playlist":
                    await api("POST", f"/api/playlists/{playlist['id']}/items", json={"take_id": ident})
                else:
                    await api("DELETE", f"/api/playlists/{playlist['id']}/items/{ident}")
            now = next(p for p in await api("GET", "/api/playlists") if p["id"] == playlist["id"])
            return _text({"playlist": playlist["name"], ("added" if name == "add_to_playlist" else "removed"): ids, "takes_in_it": now.get("count")})
        if name == "make_picture":
            await api("POST", f"/api/takes/{args['take_id']}/art")
            wait = max(0, min(MOST_WAIT, int(args.get("wait_seconds") if args.get("wait_seconds") is not None else 45)))
            deadline = time.monotonic() + wait
            while True:
                art = await api("GET", f"/api/takes/{args['take_id']}/art")
                if art.get("state") not in _DRAWING or time.monotonic() >= deadline:
                    break
                await asyncio.sleep(min(POLL, max(0.05, deadline - time.monotonic())))
            out = {"take_id": args["take_id"], "picture": art.get("state"), "error": art.get("error"), "described_as": art.get("words")}
            if art.get("state") == "ready" or (art.get("state") not in _DRAWING and art.get("has")):
                out["picture"] = "ready"
                out["picture_url"] = f"{base}/api/takes/{args['take_id']}/art.png?v={art.get('v')}"
            elif art.get("state") in _DRAWING:
                out["next"] = ("Still being made" + (": it waits until no song is being made" if art.get("state") == "queued" else "")
                               + ". get_take gives picture_url once it is ready.")
            return _text({key: value for key, value in out.items() if value not in (None, "")})
        if name == "list_styles":
            query = str(args.get("query") or "").strip()
            saved = [{"name": item["name"], "style": item["prompt"]} for item in await api("GET", "/api/styles")]
            builtin = builtin_styles()
            if query:
                return _text({"saved": [item for item in saved if _matches(query, item["name"], item["style"])],
                              "built_in": [item for item in builtin if _matches(query, item["name"], item["style"])]})
            return _text({"saved": saved, "built_in_names": [item["name"] for item in builtin],
                          "next": "Call again with a query (a name, or words such as a genre) for the text of the built-in ones."})
        if name == "save_style":
            made = await api("POST", "/api/styles", json={"name": str(args.get("name") or ""), "prompt": str(args.get("style") or "")})
            return _text({"name": made["name"], "style": made["prompt"], "replaced_one_with_this_name": made.get("replaced")})
        if name == "create_space":
            made = await api("POST", "/api/spaces", json={"name": str(args.get("name") or "")})
            return _text({"name": made["name"], "takes": 0})
        if name == "write_lyrics":
            draft_id = str(args.get("draft_id") or "").strip()
            if not draft_id:
                if not str(args.get("brief") or "").strip():
                    return _text("say what the song is about in `brief`", True)
                body = {"brief": str(args["brief"]), "style": str(args.get("style") or ""),
                        "structure": _one_of(args, "shape", LYRIC_SHAPES, LYRIC_SHAPES[0]),
                        "feel": _one_of(args, "feel", LYRIC_FEELS, LYRIC_FEELS[0])}
                if args.get("sections"):
                    body["sections"] = list(args["sections"])
                if args.get("lines") not in (None, ""):
                    body["lines"] = _whole(args, "lines")
                draft_id = (await api("POST", "/api/lyrics", json=body))["id"]
            wait = max(0, min(MOST_WAIT, int(args.get("wait_seconds") if args.get("wait_seconds") is not None else 45)))
            deadline = time.monotonic() + wait
            while True:
                draft = await api("GET", f"/api/lyrics/{draft_id}")
                if draft.get("status") in ("done", "failed", "cancelled") or time.monotonic() >= deadline:
                    break
                await asyncio.sleep(min(POLL, max(0.05, deadline - time.monotonic())))
            out = {"draft_id": draft_id, "status": draft.get("status"), "title": draft.get("title"), "lyrics": draft.get("lyrics"),
                   "error": draft.get("error")}
            if draft.get("status") not in ("done", "failed", "cancelled"):
                out["next"] = "Still writing: call write_lyrics again with this draft_id."
            return _text({key: value for key, value in out.items() if value not in (None, "")})
        if name == "render_take":
            body = {"reseed": bool(args.get("new_seed"))}
            await _with_voice(api, args, body, none_allowed=True)
            if "vocal_harmony" in args:
                asked = _harmony_asked(args["vocal_harmony"])
                if asked:
                    take = await api("GET", f"/api/takes/{args['take_id']}")
                    body["vocal_harmony"] = _harmony_pending(asked, take.get("abc"), take.get("lyrics"))
                else:
                    body["vocal_harmony"] = {}                       # none
            made = await api("POST", f"/api/takes/{args['take_id']}/render", json=body)
            return _text(made)
        if name == "add_vocal_harmony":
            asked = _harmony_asked({key: args.get(key) for key in ("sections", "voices", "sung_by")}, "sections")
            take = await api("GET", f"/api/takes/{args['take_id']}")
            written = writtenharmony.has_written(take.get("abc"))
            if not asked and not written:
                return _text("choose the sections to harmonise and their voices, such as {\"chorus\": [\"third_above\"]}.", True)
            if not asked:      # the written notes alone, at the level and place asked for them
                asked = _harmony_asked({"sections": {WHOLE_SONG: []}, "voices": args.get("voices"),
                                        "sung_by": args.get("sung_by")}, "sections")
                asked["sections"] = {}
            kinds = [vocalharmony.kind_of(n) for n in _score_sections(take.get("abc"))]
            picks = _harmony_on(asked, kinds)
            made = await api("POST", f"/api/takes/{args['take_id']}/vocal-harmony",
                             json={"sections": {str(k): v for k, v in picks.items()}, **_harmony_extra(asked)})
            return _text({"id": made["id"], "short_id": made["id"][:6], "title": made["title"],
                          "next": ("It is being rendered again with this harmony, as the harmony it had is in its audio. "
                                   if made.get("rendered") else "The harmony is being made from the take's vocal. ")
                                  + "Use wait_for_take on it; the original take is unchanged."})
        if name == "list_voices":
            return _text([{"name": v["name"], "id": v["id"], "short_id": v["id"][:6], "ready": v.get("state") == "ready",
                           "state": v.get("state"), "defaults": _voice_words(v)} for v in await _voices(api)])
        if name == "cancel_take":
            return _text(await api("POST", f"/api/takes/{args['take_id']}/cancel"))
    except KeyError as missing:
        return _text(f"missing argument: {missing}", True)
    except ApiRefused as refused:
        return _text(str(refused), True)
    return _text(f"unknown tool: {name}", True)


class ApiRefused(Exception):
    """The app turned a request down, with its own reason."""


def error_reply(request_id: Any, code: int, message: str) -> dict:
    return {"jsonrpc": "2.0", "id": request_id, "error": {"code": code, "message": message}}


async def handle(message: Any, api: Api, version: str, base: str = "") -> dict | None:
    """One JSON-RPC message in, its reply out; None for a notification, which has none."""
    if not isinstance(message, dict) or message.get("jsonrpc") != "2.0":
        return error_reply(None, -32600, "not a JSON-RPC 2.0 request")
    request_id, method, params = message.get("id"), message.get("method"), message.get("params") or {}
    if "id" not in message:
        return None                                  # notifications/initialized, notifications/cancelled
    if method == "initialize":
        asked = params.get("protocolVersion")
        return {"jsonrpc": "2.0", "id": request_id, "result": {
            "protocolVersion": asked if asked in PROTOCOL_VERSIONS else PROTOCOL_VERSIONS[0],
            "capabilities": {"tools": {"listChanged": False}},
            "serverInfo": {"name": "yeufonic", "version": version},
            "instructions": "Yeufonic makes songs, covers and instrumentals with YuE2. Making one takes minutes: start it, then "
                            "call wait_for_take with its id, and again while `finished` is false. Do not poll with shell commands or "
                            "the app's web API: use these tools. To let the person hear a take, open its listen_url in their "
                            "browser. Several takes can share a title, so act on a take by its id, and whenever you list takes show "
                            "each one's short_id (any tool accepts it) so the person can name one exactly.",
        }}
    if method == "ping":
        return {"jsonrpc": "2.0", "id": request_id, "result": {}}
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": request_id, "result": {"tools": TOOLS}}
    if method == "tools/call":
        if not isinstance(params.get("name"), str):
            return error_reply(request_id, -32602, "a tool name is needed")
        return {"jsonrpc": "2.0", "id": request_id, "result": await call_tool(params["name"], params.get("arguments"), api, base)}
    return error_reply(request_id, -32601, f"method not found: {method}")

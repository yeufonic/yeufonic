"""What was set about a singer under their picture (hair, facial hair, glasses, clothes, mood, anything else), as the picture
and video models are told it.  A reference picture alone left them to draw a beard in one scene and none in the next."""
from __future__ import annotations

import re
from typing import Any

from . import treatments

KEYS = ("hair", "beard", "glasses", "clothes", "mood", "more")
# How they feel: what "looks" it in a scene, and the face they sing with in a shot of them (after "The expression is")
MOODS = {
    "happy": ("happy", "happy and warm, smiling between the lines"),
    "sad": ("sad", "sad and close to tears, the brows drawn together, and does not smile"),
    "angry": ("angry", "angry and hard, the brows lowered, singing with force, and does not smile"),
    "neutral": ("calm, with a neutral expression", "calm and neutral, relaxed and composed, singing naturally without exaggerated emotion"),
    "excited": ("excited", "excited and full of energy, the eyes wide and bright, grinning between the lines"),
    "chilled": ("relaxed and at ease", "laid-back and at ease, the eyes soft, with a faint easy smile"),
}
_GARMENT = (r"(?:t-?shirts?|shirts?|jackets?|coats?|suits?|dress(?:es)?|jumpers?|sweaters?|cardigans?|hoodies?|vests?|jeans|trousers|"
            r"blouses?|skirts?|gowns?|robes?|uniforms?|overalls)")
# Where a scene's own words say what one of them is like, which then stands for that scene.  "His hair in the wind", "raises
# their glasses" and "picks up a coat" say nothing of the kind.
_SAYS = {
    "beard": re.compile(r"\b(?:beard(?:ed|s)?|(?:moustache|mustache)[sd]?|stubbl[ey]|goatee|(?:clean|un)[- ]?shaven)\b", re.I),
    "hair": re.compile(r"\b(?:short|long|cropped|curly|wavy|straight|shaved|spiky|tied|shoulder-length)\b(?:[ ,-]+[\w-]+){0,2}[ ,-]+hair(?:ed)?\b|"
                       r"\b(?:bald|ponytail|pigtails|braids|dreadlocks|afro|mohawk|shaved head|hair tied)\b", re.I),
    "glasses": re.compile(r"\b(?:sunglasses|spectacles|eyeglasses|(?:wear(?:s|ing)?|in|with) (?:[\w-]+ ){0,3}glasses(?! of)|glasses (?:on|off|pushed))\b", re.I),
    "clothes": re.compile(r"\b(?:(?:wear(?:s|ing)?|dressed|clad)\b(?:[ ,-]+[\w-]+){0,6}?|in (?:an?|his|her|their)(?: [\w-]+){0,3}?)[ -]" + _GARMENT + r"\b", re.I),
    "mood": re.compile(r"\b(?:smil|grin|laugh|frown|scowl|sob|weep|glare|sulk)\w*|\b(?:cry|cries|crying|cried|tears|tearful)\b|"
                       r"\b(?:happ(?:y|ily)|joyful(?:ly)?|cheerful(?:ly)?|sad(?:ly)?|miserabl[ey]|heartbroken|angry|angrily|furious(?:ly)?|excited(?:ly)?|"
                       r"thrilled|calm(?:ly)?|relaxed|nervous(?:ly)?|worried|afraid)\b", re.I),
}
# Any mention of it, in a description of the singer that is to be corrected
_MENTIONS = {
    "beard": _SAYS["beard"],
    "hair": re.compile(r"(?<!\w)hair(?:ed|style|cut)?\b|" + _SAYS["hair"].pattern, re.I),
    "glasses": re.compile(r"\b(?:sun|eye)?glasses\b|\bspectacles\b", re.I),
}


_BARE_RE = re.compile(r"(?:clean|freshly|un)[- ]?shaven|beardless|bald\b", re.I)


def clean(raw: Any) -> dict[str, str]:
    raw = raw if isinstance(raw, dict) else {}
    said = {k: " ".join(str(raw.get(k) or "").split())[:120].strip(" .,;") for k in KEYS}
    said["mood"] = said["mood"].lower() if said["mood"].lower() in MOODS else ""
    return {k: v for k, v in said.items() if v}


def lasting(details: dict[str, str]) -> dict[str, str]:
    """What holds for every picture of them: not how they feel, which may be something else from one shot to the next."""
    return {k: v for k, v in details.items() if k != "mood"}


def unsaid(details: dict[str, str], text: str) -> dict[str, str]:
    """Those a scene's own words do not say otherwise."""
    return {k: v for k, v in details.items() if k not in _SAYS or not _SAYS[k].search(text or "")}


def face(details: dict[str, str]) -> str:
    """"clean-shaven" or "with a short beard": said in the same breath as whose face it is.  In a sentence of its own after the
    scene, a beard in the reference picture stayed."""
    said = details.get("beard", "")
    return said and (said if _BARE_RE.match(said) else f"with {said}")


def _clauses(details: dict[str, str]) -> list[str]:
    out = []
    for key, verb in (("beard", "has"), ("hair", "has"), ("glasses", "wears"), ("clothes", "is dressed in"), ("more", "has")):
        if said := details.get(key):
            bare = key in ("beard", "hair") and _BARE_RE.match(said)
            out.append(f"{'is' if bare else verb} {said}")
    return out


def sentence(who: str, details: dict[str, str]) -> str:
    """"The man is clean-shaven, has short curly hair and wears glasses."; "" where nothing was set."""
    said = _clauses(details) + ([f"looks {MOODS[details['mood']][0]}"] if details.get("mood") in MOODS else [])
    if not said:
        return ""
    return f"{who[0].upper()}{who[1:]} {', '.join(said[:-1]) + ' and ' if len(said) > 1 else ''}{said[-1]}."


def looks(text: str, details: dict[str, str]) -> str:
    """A description of the singer with what was set in place of what it said of the same.  Nothing where there is none:
    the picture says the rest, and how they feel is said of each shot (animation.in_mood)."""
    details = lasting(details)
    if not (text or "").strip() or not details:
        return text or ""
    text = treatments.undressed(text) if details.get("clothes") else text.strip(" .")
    gone = [_MENTIONS[k] for k in _MENTIONS if details.get(k)]
    bits = re.split(r"(\s*[,;]\s*(?:(?:and|with)\s+)?|\s+(?:and|with)\s+)", text)
    kept, joint = re.sub(r"\b(?:bearded|moustached|bespectacled|bald|clean-shaven)\s+", "", bits[0], flags=re.I) if gone else bits[0], ""
    for sep, bit in zip(bits[1::2], bits[2::2]):
        if any(x.search(bit) for x in gone):
            joint = joint or (sep if "with" in sep else "")     # "with a beard and a scar": the scar is still with them
            continue
        kept, joint = kept + (joint or sep) + bit, ""
    return ", ".join([kept.strip(" ,;."), *(re.sub(r"^(?:is|has) (?=dressed|clean|un|bald|fresh)|^has ", lambda m: "" if "is" in m.group(0) else "with ", c).replace("wears ", "wearing ") for c in _clauses(details))])


def kept(words: str, details: dict[str, str]) -> str:
    """"the same face, hair, build and clothes" of a reference picture, without what is not as it is there."""
    if details.get("hair"):
        words = words.replace("hair", "hair colour", 1)
    if details.get("clothes"):
        words = words.replace(", build and clothes", " and build").replace(", build, clothes and accessories", ", build and accessories")
    if said := face(details):
        words = re.sub(r"(face, hair(?: colour)?(?:,| and) build(?:,? and clothes|, clothes and accessories| and accessories)?)", rf"\1, but {said}", words, count=1).replace(f"but {said}, but dressed", f"but {said} and dressed")
    return words

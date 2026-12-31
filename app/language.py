"""A video's words in English, whatever language they were typed in.  The checks on who may be in a scene, and who the
singer is, read English, and so do the picture and video models best."""
from __future__ import annotations

import re
import unicodedata

# What is quoted is a sign or a line that is sung, and stays as it is
QUOTED_RE = re.compile(r'"[^"]*"|“[^”]*”|„[^“”]*[“”]|«[^»]*»|「[^」]*」|『[^』]*』')
_WORD_RE = re.compile(r"[^\W\d_]+")
# Small words that say which language a line is in.  One that both have ("in", "die", "was") says nothing.
_ENGLISH = frozenset("the of and with is are at to from by his her their its into onto under behind through while who that this over "
                     "she he they it for looks shot close wide woman man walks light".split())
_OTHERS = frozenset(
    "el la los las un una unos unas del al con por para que se su sus y está mira mujer hombre cantante "      # Spanish
    "le les des une du et dans avec sur est qui sa ses elle au aux femme homme chanteuse chanteur "             # French
    "der das dem den ein eine einen einem einer und mit im auf ist sich ihr ihre sein seine von zu sie er frau mann sänger sängerin "
    "il lo gli uno di che nel nella della dello al alla sul sulla è donna uomo "                                # Italian
    "os uma um da dos das em na nos nas ao com são mulher homem cantor cantora "                        # Portuguese
    "het een op aan bij naar zijn haar hij ze vrouw zanger zangeres".split())                               # Dutch


def foreign(text: str) -> bool:
    """Whether these words are in a language other than English, as far as can be told: another script, or more of the small
    words of another language than of English."""
    words = [w.lower() for w in _WORD_RE.findall(QUOTED_RE.sub(" ", text or ""))]
    letters = [c for w in words for c in w]
    if not letters:
        return False
    if sum("LATIN" not in unicodedata.name(c, "") for c in letters) > 0.4 * len(letters):
        return True
    return sum(w in _OTHERS for w in words) > sum(w in _ENGLISH for w in words)


def english_request(texts: list[str], two: bool = False) -> str:
    """What an LLM is asked, to have these in English.  `two`: the song has a man and a woman singing, so which of them is
    meant matters."""
    return "\n".join([
        "Translate these descriptions for a music video into plain English, for a picture model.",
        "",
        *(f"{n}. {' '.join(t.split())}" for n, t in enumerate(texts, 1)),
        "",
        "Rules:",
        "- One line for each, with its number, in the same order, and nothing else.",
        "- Say exactly what it says. Add nothing and leave nothing out.",
        "- The song has two singers, a woman and a man. Never write only 'the singer': where the word for the singer is feminine write "
        "'the female singer', and where it is masculine write 'the male singer'. The two of them together are 'both singers'." if two else
        "- The person who sings the song is always called 'the singer'.",
        "- Anything in quotation marks stays in them exactly as it is, in its own language.",
    ])


def parse(reply: str, texts: list[str]) -> dict[str, str]:
    """The English of each of these the reply has, by what was typed."""
    out: dict[str, str] = {}
    for line in (reply or "").splitlines():
        m = re.match(r"^\W*(\d+)\s*[.:)]\W*?\s*(\S.*)$", line)
        n = int(m.group(1)) if m else 0
        said = m.group(2).strip().strip("*").strip() if m else ""
        if 1 <= n <= len(texts) and said and not foreign(said):
            out.setdefault(texts[n - 1], said)
    if not out and len(texts) == 1:       # one alone comes back without its number
        said = " ".join((reply or "").split())
        if said and not foreign(said) and len(said) < 4 * len(texts[0]) + 200:
            out[texts[0]] = said
    return out

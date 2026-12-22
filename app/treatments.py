"""Treatments for music videos (#86): whole recipes for a kind of video, where a mood word alone left every one alike.

Each says what every part of a song is for, how long its shots are held, how its pictures look and where the singer
sings.  What happens is each song's own: the LLM is dealt a few of the treatment's plots, takes one and tells it through
the song, then writes every scene to a kind of shot it is dealt, some of them picturing the words sung there.

The stock of shots is for where no LLM is set up, or where one leaves a scene out or writes one that cannot be drawn.

A shot in the stock is (parts of the song, what is seen).  The parts: i intro, v verse, c chorus, b bridge, o outro; an
instrumental stretch elsewhere counts as a verse.  Drawing and filming them for real settled how one is written, by
hand or by the LLM:
- The framing comes first, then one or two people, never a crowd: bodies packed together grow into each other.  A crowd
  is silhouettes, or a blur behind.
- It says its own spot and light, for nothing else does.  With the whole party described after it, a close-up of a bowl
  was drawn as a kitchen with twenty guests, and so was every other shot.
- One simple action already going on, no tumbling, lifting or grabbing, and hands doing one thing.
- Asked to work the words sung into a shot that is already there, an LLM gives the dancers coal and bricks to hold.  It
  is asked instead for a scene of its own about them, and only for some."""
from __future__ import annotations

import random
import re
from typing import Any, Callable

TREATMENTS: dict[str, dict[str, Any]] = {
    "party": {
        "director": "a director of warm, lively party videos",
        "world": "A house party at night, coloured bulbs and mirror ball light in pink, amber and blue, rich warm colour",
        "look": "Film still, realistic photograph, joyful party mood, rich warm colour, strings of small coloured lights blurred in the background, natural skin.",
        "avoid": "empty streets, mist, rain, lone figures, anyone walking away, gloom, packed crowds seen close, plastic cups or stacks of cups",
        "energy": "Joyful and funny. People laugh, dance, play and make mischief, always in the middle of something. The camera is handheld and close to one or two people at a time.",
        "arc": {"i": "the party getting going", "v": "small funny moments between one or two friends",
                "c": "dancing at full tilt", "b": "a breather outside or on the stairs", "o": "the morning after, the last ones up"},
        "plots": (
            "In a crowded flat two strangers keep just missing each other, and dance together at last in the final chorus.",
            "The surprise birthday party: the birthday guest turns up much too early and everything is got ready around them.",
            "The lights go out in the middle of a party in a farmhouse, and it goes on by candles, torches and sparklers.",
            "A small dog steals the cake at a garden party in golden evening sun and leads two friends a chase.",
            "At a family party in a village hall the grandmother turns out to be the best dancer in the room.",
            "Two guests turn up to a rooftop fancy-dress party at dusk in the same costume and try to outdo each other.",
            "A party for two in a tiny seaside caravan keeps getting fuller until it spills out over the sand.",
            "At a pool party at dusk one guest in a good suit tries all night to stay dry.",
            "The neighbour who comes to complain about the noise ends up the last one dancing, in slippers.",
            "Two kitchen workers in a closed restaurant turn the clearing up into a party of their own.",
            "The last night of summer around a beach bonfire, two old friends together again.",
            "Moving day: two flatmates throw a party in rooms with nothing in them but boxes and one lamp.",
            "A wedding party in a barn, seen by the two youngest cousins who have found the sweets.",
            "Two bored night-shift workers in a launderette turn the music up and the machines become the dance floor.",
        ),
        "kinds": (
            ("ivcbo", "close-up of one thing from this place moving or being used, no face"),
            ("ivb", "medium shot of the two main people together, doing one thing"),
            ("vc", "medium shot of one main person in the middle of one clear action"),
            ("c", "medium shot of one main person dancing, something bright falling or turning round them"),
            ("c", "wide shot of dancers as dark silhouettes against bright coloured light"),
            ("vc", "low shot at floor level: one pair of feet, or something rolling or spilling"),
            ("vbo", "close-up from the side of one face laughing or taken by surprise"),
            ("vcbo", "an animal, or one odd and funny detail of the place"),
            ("cb", "close-up of one bright thing in this place that glows, burns or sparkles, no people"),
            ("c", "medium shot of the two main people dancing face to face"),
            ("io", "wide shot of the place itself, one person small in it or nobody"),
        ),
        "cartoon": True,     # one scene is drawn as a cartoon, for a surprise
        "glance": True,      # and in about every other video, somebody in one scene grins into the camera
        # seconds a scene is held, where the song is calm and where it is full
        "rhythm": {"calm": (5.0, 8.0), "full": (4.0, 6.0)},      # half this was jarring
        "moves": {"calm": ("bouncing on the beat, shoulders loose, the party carrying on behind. The camera is handheld and lively at the same distance",
                           "dancing on the spot, one hand waving to the beat, friends moving about behind. The camera bobs with the music at the same distance"),
                  "full": ("dancing hard, arms up, jumping with the beat, the whole room dancing behind. The handheld camera shakes with the beat at the same distance",
                           "leaning towards the lens and back, punching the air on the beat, friends jumping behind. The camera bounces with them",
                           "spinning round and landing facing the camera, both arms wide. The camera jolts with the beat at the same distance")},
        "singer": (("Party, close", "with a few people dancing out of focus behind them"),
                   ("Party, leaning", "leaning on something that belongs there, two or three people laughing out of focus behind them"),
                   ("Party, lights", "under strings of coloured lights, a few people dancing out of focus behind them")),
        "shots": (
            ("i", "Close-up of a mirror ball starting to turn under a dark ceiling, flecks of white light sliding over it. The camera looks up."),
            ("i", "Close-up of ice cubes and orange slices dropping into a glass bowl of red punch and splashing. The camera is still."),
            ("i", "Close-up of the needle coming down on a spinning black record, pink light sliding over the grooves. The camera eases in."),
            ("i", "Medium shot from inside a hallway as the front door swings open and two laughing friends step in out of the night, one holding a bunch of balloons. The camera backs away slowly."),
            ("iv", "Close-up of a string of coloured bulbs along a dark blue wall, lighting up one after another. The camera slides along them."),
            ("iv", "Medium shot of a man in headphones at a small mixing desk, nodding to the beat, one hand on a dial, lit blue and pink. The camera sways a little."),
            ("v", "Close-up of a hand lifting a slice of pizza out of its box, long strings of melted cheese stretching. The camera follows it up."),
            ("v", "Medium shot of a man in a loud patterned shirt dancing alone in a dark kitchen, lit by the open fridge behind him. The camera sways with him."),
            ("v", "Close-up of a small tan dog in a paper party hat sitting on a green sofa, tilting its head. The camera is still."),
            ("v", "Close-up of a tower of wooden blocks on a coffee table, swaying, then toppling over. The camera is at table height."),
            ("v", "Medium shot of a woman in big dark sunglasses and a gold paper crown, nodding to the beat in front of a plain red wall. The camera is still."),
            ("v", "Medium shot of two friends side by side on a staircase wound with string lights, one telling a story, the other laughing with her head back. The camera eases in."),
            ("vc", "Low shot at floor level of one pair of white trainers dancing on a shiny wooden floor, a yellow balloon rolling past. The camera is on the floor."),
            ("v", "Close-up from the side of a woman blowing soap bubbles, the bubbles drifting through pink light. The camera drifts with them."),
            ("v", "Medium shot of a man wearing a striped lampshade as a hat, taking a slow bow in front of a yellow wall. The camera dips with him."),
            ("v", "Close-up from the side of a woman with gold glitter on her cheeks, laughing beside a warm lamp. The camera is close and still."),
            ("c", "Wide shot from behind of a dance floor in silhouette, raised hands against beams of bright pink and blue light. The camera bobs with the beat."),
            ("c", "Medium shot of a woman dancing with her arms above her head, hair swinging, confetti falling around her, orange light behind. The camera circles her a little."),
            ("c", "Medium shot of a man in a silver jacket turning on the spot with his arms out, light glinting off the jacket. The camera turns with him."),
            ("c", "Medium shot of two friends dancing face to face in warm red light, shoulders bouncing, both laughing. The camera sways beside them."),
            ("c", "Confetti pouring down through beams of coloured light against a black ceiling. The camera looks straight up."),
            ("c", "Close-up from the side of a woman nodding hard to the beat, big gold earrings swinging, half her face lit pink. The camera shakes with the beat."),
            ("c", "Close-up of a mirror ball spinning fast, bright flecks of colour racing around the room behind it. The camera looks up."),
            ("c", "Close-up of a woman's sequin top as she dances, hundreds of points of light scattering from it. The camera is very close."),
            ("c", "Medium shot of a man jumping on the beat with both fists in the air, blue light streaking behind him. The camera jumps with him."),
            ("c", "Low shot of a man in a white vest dancing with his eyes closed and his arms wide, balloons falling past him. The camera looks up at him."),
            ("c", "Close-up of two paper cups knocking together, orange juice splashing up in bright drops against a dark background. The camera is still."),
            ("cb", "Medium shot of a woman twirling a sparkler in a dark garden, gold sparks trailing round her. The camera circles her slowly."),
            ("c", "Wide shot of three friends jumping in time on a lawn at night under strings of warm bulbs, well apart from each other. The camera is low in the grass."),
            ("c", "Close-up of one raised arm with glowing bracelets swaying against blurred purple light. The camera sways with it."),
            ("b", "Medium shot of two friends on a back step at night sharing a blanket and a slice of cake, giggling, garden lights soft behind them. The camera sits close beside them."),
            ("b", "Shot from above of a man lying on his back in dark grass, smiling and catching his breath, warm light on his face. The camera sinks slowly towards him."),
            ("b", "Close-up of a birthday cake with lit candles in the dark, a breath blowing them out one by one. The camera is still."),
            ("bo", "Medium shot of a couple swaying slowly in a dim kitchen, her cheek on his shoulder, one string of bulbs behind. The camera sways with them."),
            ("o", "Low shot of morning sun on a wooden floor covered in confetti, one blue balloon rolling slowly across. The camera is on the floor."),
            ("o", "Close-up of a small tan dog in a paper party hat asleep on a green cushion, confetti around it, morning sun. The camera eases closer."),
            ("o", "Medium shot of a man asleep in an armchair in morning sun, a gold paper crown slipped over one eye, balloons round his feet. The camera is still."),
            ("o", "Medium shot from the side of a woman in a sequin top drawing back a curtain, bright morning sun pouring over her. The camera is still."),
        ),
    },
    "heartbreak": {
        "director": "a director of quiet, close, honest break-up videos",
        "world": "A small flat over one long day, plain rooms, soft window light, warm wood, faded blue and cream",
        "look": "Quiet naturalistic photograph, soft natural light, clean clear air, muted colour.",
        "avoid": "mist, haze, empty streets, landscapes, neon, anyone walking away, umbrellas, abandoned buildings",
        "energy": "One small, ordinary action at a time, watched closely. The camera is still, or moves so little it is hardly noticed.",
        "arc": {"i": "the flat in the morning, signs that somebody has gone", "v": "ordinary jobs done alone, each finding something the other one left",
                "c": "memories of the two together in the same rooms, warm, close and happy",
                "b": "the one moment it all comes out", "o": "a small sign of carrying on"},
        "plots": (
            "Someone packs the other's things into one box over a day and finds it hard to close.",
            "The same breakfast table on many mornings, once laid for two and now for one.",
            "Someone goes on looking after the garden the two of them planted.",
            "A long train ride home, the empty seat opposite, and the journeys the two once made in it.",
            "The last evening in a small seaside house before the keys are handed back.",
            "Someone repaints a room, and each wall brings back what happened in front of it.",
            "A small cafe where they met: one works there still, and one table is always left free.",
            "Someone learns to cook the dish the other always made, and gets it wrong until the end.",
            "An old car being cleared out to be sold, with a whole summer still under its seats.",
            "The two share out their records on the floor, one pile each, stopping at the ones they danced to.",
            "A photographer develops the last roll of film the two of them took.",
            "Someone mends the bicycle the other left behind, and rides it at last.",
        ),
        "kinds": (
            ("ivcbo", "close-up of one object from this place and what one hand does with it"),
            ("ivbo", "wide shot of one spot with nobody in it and one small thing moving"),
            ("vb", "medium shot from the side of the main person at one quiet job"),
            ("v", "close-up of one thing the other person left behind"),
            ("vo", "close-up of light, water, steam or cloth moving"),
            ("c", "medium shot of the couple together, doing one ordinary happy thing"),
            ("c", "close-up of the couple, faces near each other, seen from the side"),
            ("c", "close-up of one small thing the couple share, nobody touching it"),
            ("cb", "medium shot of the couple laughing, sitting close together"),
            ("b", "medium shot from the side of the main person stopping what they are doing"),
        ),
        "rhythm": None,      # held as long as the song's own phrases
        "moves": {"calm": ("almost still, breathing between the lines, the eyes dropping and coming back. The camera does not move",
                           "sitting quite still, the head resting to one side. The camera does not move"),
                  "full": ("leaning forward a little as the line opens up, the shoulders rising. The camera eases in by a hair",
                           "one hand pushed back through the hair or over the head, then falling. The camera does not move")},
        "singer": (("Alone, window", "sitting alone beside a window, soft daylight on one side of the face"),
                   ("Alone, floor", "sitting alone on the floor against a plain wall, soft daylight from the side"),
                   ("Alone, table", "sitting alone at a small wooden table, soft daylight")),
        "shots": (
            ("i", "Wide shot of an unmade double bed in morning light, one pillow dented, the other smooth, a thin curtain stirring. The camera is completely still."),
            ("i", "Close-up of one toothbrush in a white cup on a basin, the tap dripping. The camera is still."),
            ("iv", "Close-up of coffee being poured into one of two cups on a wooden counter, steam rising. The camera is still."),
            ("iv", "Wide shot of a narrow hall with one coat on a row of empty hooks, sunlight sliding along the cream wall. The camera is still."),
            ("v", "Close-up of a single door key lying on a wooden table, a hand pushing it slowly away. The camera is very close and still."),
            ("v", "Close-up of hands folding a blue wool jumper with great care on a bed. The camera stays on the wool."),
            ("v", "Medium shot from behind of a person at a kitchen counter by the window, a chair pulled out beside them with nobody in it. The camera is still."),
            ("v", "Close-up of steam curling from a full bath, slow ripples running to the edge, light on the water. The camera is at the level of the water."),
            ("v", "Close-up of a record turning on a player on a wooden shelf, dust floating in the window light. The camera looks down on it."),
            ("v", "Medium shot of a cream wall with a pale empty square and a bare nail where a picture used to hang, sunlight crossing it. The camera moves in by a hair."),
            ("v", "Close-up of a pot plant with one brown leaf on a window sill, water from a glass darkening the soil. The camera is close and still."),
            ("v", "Medium shot of two armchairs with a lamp between them, a cushion still dented in one, late light on the wall. The camera slides very slightly to the side."),
            ("v", "Close-up of rain running down a window pane, a small warm lamp out of focus in the room behind. The camera is still."),
            ("vb", "Close-up of an open book on a bed cover, an old photograph of two people at the seaside lying between the pages. The camera holds close."),
            ("c", "Medium shot of a couple cooking side by side in a tiny kitchen, she holds out a spoon for him to taste, both smiling. The camera is close among the pans."),
            ("c", "Close-up of two full mugs side by side on a wooden table, steam rising from both, warm low sun behind. The camera is very close."),
            ("c", "Medium shot of a couple sitting on the floor of an empty room, leaning against each other and laughing, cardboard boxes around them. The camera sits on the floor with them."),
            ("c", "Medium shot of a couple dancing slowly in a kitchen, foreheads together, late sun behind them. The camera turns gently with them."),
            ("c", "Close-up of a woman asleep with her head on a man's shoulder on a sofa, late sun on both. The camera is close and still."),
            ("c", "Medium shot of a couple painting a wall cream, a dab of paint on her nose, both laughing. The camera stays in the doorway."),
            ("c", "Close-up from the side of a couple nose to nose by a bright window, smiling, light between their faces. The camera is still."),
            ("cb", "Medium shot of a couple under one blanket on a sofa, faces lit by a warm lamp, sharing a bowl of popcorn. The camera eases in a little."),
            ("b", "Close-up of a broken white cup on kitchen tiles, tea spreading slowly between the pieces. The camera is at floor level."),
            ("b", "Medium shot from the side of a person sitting on the edge of a bath, elbows on knees, head down, breathing out. The camera is still for the whole breath."),
            ("b", "Close-up of a phone lying face down on a bed cover, a hand reaching towards it, stopping, and drawing back. The camera looks down from above."),
            ("o", "Wide shot of an open window with a thin white curtain filling with air, light spreading over a wooden floor. The camera is still."),
            ("o", "Close-up of a new green shoot on a pot plant in bright morning sun on a window sill. The camera moves in very gently."),
            ("o", "Wide shot of a bed neatly made with clean white sheets, both pillows in the middle, bright morning light. The camera is still."),
        ),
    },
}


def get(name: Any) -> dict[str, Any] | None:
    return TREATMENTS.get(name) if isinstance(name, str) else None


def part_of(cue: str) -> str:
    """Which part of a song a section is, by its name."""
    cue = (cue or "").lower()
    for letter, words in (("c", ("chorus", "hook", "drop", "refrain")), ("b", ("bridge", "middle")), ("i", ("intro",)),
                          ("o", ("outro", "ending", "coda"))):
        if any(w in cue for w in words) and not (letter == "c" and "pre" in cue):
            return letter
    return "v"


def rhythm(name: Any, pacing: str, cue: str) -> tuple[float, float] | None:
    """How long a scene is held in this section, where the treatment cuts faster than the song's phrases.  Only at the
    pacing it was made for: another chosen in the Storyboard is the person's own."""
    beat = (get(name) or {}).get("rhythm")
    return (beat["full"] if part_of(cue) == "c" else beat["calm"]) if beat and pacing == "quick" else None


def move(name: Any, k: int, full: bool) -> str:
    """How the singer performs the k'th of their shots, or "" for the Storyboard's own choice."""
    ways = ((get(name) or {}).get("moves") or {}).get("full" if full else "calm") or ("",)
    return ways[k % len(ways)]


def words(name: str, k: int) -> str:
    """A shot from the stock as it is given to the picture and video models."""
    return TREATMENTS[name]["shots"][k][1]


def framing(name: str, k: int) -> str:
    return next((w for w in ("close", "wide") if words(name, k).lower().startswith(w)), "mid")


CARTOON = "Bright hand-drawn cartoon, bold outlines, flat colours: "
# Lips closed: a face with nothing to do but look into the lens is one LTX makes sing.
GLANCE = " Caught by the camera, they grin straight into the lens, lips closed."

# Bodies packed together are what comes out wrong; as silhouettes, or a blur behind, they do not.
CROWD_RE = re.compile(r"\b(?:crowds?|crowded|everyone|everybody|throngs?|groups?|dozens|packed|guests|partygoers|"
                      r"dancers|(?:three|four|five|six|seven|eight|nine|ten|several|many) (?:\w+ )?(?:people|friends|men|women))\b", re.I)
SOFT_RE = re.compile(r"\b(?:silhouett\w*|blurr?\w*|out of focus|(?:un|de)focus\w*)\b", re.I)


def drawable(text: str) -> bool:
    """Whether a scene an LLM wrote can be drawn: not a crowd seen close."""
    return not CROWD_RE.search(text) or bool(SOFT_RE.search(text))


# From a close-up, a camera that pulls back has LTX make up everything that was not in the picture: a hand held on a
# sofa turned out to be nobody's.
WIDENS_RE = re.compile(r"[,.;]?\s*(?:and |as |while |with )?(?:the camera |then )?(?:an? )?(?:\w+(?:, | ))?(?:\w+ )?(?:pull(?:s|ing)?[ -]?(?:back|out|away)|zoom(?:s|ing)? out|"
                       r"dolly(?:ing)? (?:back|out)|widen(?:s|ing)?)\b[^.;]*", re.I)


def steady(text: str) -> str:
    """A close-up's words with the camera kept still where it was to pull back."""
    if not re.match(r"(?:an? )?(?:extreme |very |medium )?(?:close|macro)", text, re.I) or not WIDENS_RE.search(text):
        return text
    kept = re.sub(r"[,.;]?\s*(?:the camera |then )?(?:an? )?(?:(?:very|extremely|barely|slow\w*|gentl\w+|subtl\w+|gradual\w*|slight\w*)[ ,]*)+$", "",
                  WIDENS_RE.sub("", text).rstrip(" ,;."), flags=re.I)
    return kept.rstrip(" ,;.") + ". The camera is still."


HANDS_RE = re.compile(r"\b(?:hands?|fingers?|fingertips?|wrists?|palms?|sleeves?)\b", re.I)


def handled_alone(text: str, people: list[str]) -> bool:
    """Not a close-up of two people's hands: those come out with one too many, or one that is nobody's."""
    close = re.match(r"(?:an? )?(?:\w+ ){0,2}(?:close|macro)", text, re.I)
    return not (close and HANDS_RE.search(text) and (len(seen_in(people, text)) > 1 or re.search(r"\b(?:their|joined|each other's)\b", text, re.I)))


def main_people(people: str) -> list[str]:
    """The two main people as the story describes them, one by one."""
    return [p.strip(" .") for p in (people or "").split(";") if p.strip(" .")][:2]


def seen_in(people: list[str], text: str) -> list[str]:
    """Which of the main people a scene shows, by how it names them or what they wear."""
    said = set(re.findall(r"[a-z]+", text.lower()))
    if re.search(r"\bsilhouett", text, re.I):
        return []
    if re.search(r"\b(?:the (?:couple|two)|a couple|both of them)\b", text, re.I):
        return people
    names = [re.split(r" (?:with|in|wearing)\b|,", p, maxsplit=1)[0].split()[-1:] for p in people]
    out = []
    for p, name in zip(people, names):
        looks = set(re.findall(r"[a-z]+", p.lower())) - {"the", "a", "an", "in", "with", "and", "of", "wearing", "hair"}
        named = name and names.count(name) == 1 and re.search(rf"\bthe {re.escape(name[0])}\b", text, re.I)
        if named or len(looks & said) >= max(2, len(looks) * 0.6):
            out.append(p)
    return out


def can_glance(text: str) -> bool:
    """Whether a scene has a face near enough to grin into the camera."""
    return bool(re.search(r"\b(?:friends?|m[ae]n|wom[ae]n|person|people|couple)\b", text, re.I)) \
        and bool(re.match(r"medium|close-up (?:from|of (?:a|one|two) (?:face|friend|man|woman))", text, re.I)) and not SOFT_RE.search(text)


def plots(name: str, n: int = 3) -> list[str]:
    """A few of the treatment's plots, for the LLM to take the one that suits the song."""
    return random.sample(TREATMENTS[name]["plots"], n)


def deal(name: str, wanted: list[tuple[int, str]], used: list[int], seed: int) -> dict[int, int]:
    """Shots from the stock for these scenes, (scene, section) in the song's order: the least used first (`used`: those
    the video has already), and never two of one framing together while there is a choice."""
    return _deal([s[0] for s in TREATMENTS[name]["shots"]], wanted, used, seed, lambda k: framing(name, k))


def kinds(name: str, wanted: list[tuple[int, str]], seed: int) -> dict[int, str]:
    """The kind of shot each of these scenes is to be, dealt so that no two alike come together."""
    stock = TREATMENTS[name]["kinds"]
    return {i: stock[k][1] for i, k in _deal([s[0] for s in stock], wanted, [], seed, lambda k: k).items()}


def _deal(parts: list[str], wanted: list[tuple[int, str]], used: list[int], seed: int,
          like: Callable[[int], Any]) -> dict[int, int]:
    rng = random.Random(seed)
    times = {k: used.count(k) for k in range(len(parts))}
    dealt: dict[int, int] = {}
    last = None
    for scene, cue in wanted:
        part = part_of(cue)
        pick = min((k for k in times if part in parts[k]), key=lambda k: (times[k], like(k) == last, rng.random()))
        times[pick] += 1
        dealt[scene], last = pick, like(pick)
    return dealt

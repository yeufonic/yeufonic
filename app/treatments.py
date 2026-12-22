"""Treatments for music videos (#86): whole recipes for a kind of video, where a mood word alone left every one alike.

Each says where it is set, what every part of a song is for, how long its shots are held, how its pictures look, where
the singer sings, and has a stock of shots written for it.  A video is dealt shots from the stock, a different hand each
time; the LLM bends each to the words sung there, and without one they are used as they are.

A shot in the stock is (parts of the song, framing, what happens).  The parts: i intro, v verse, c chorus, b bridge,
o outro; an instrumental stretch elsewhere counts as a verse.  Written as one thing already happening, since a shot may
last two seconds, and with nothing about who looks at the camera (animation.STORY_PEOPLE says that for all of them)."""
from __future__ import annotations

import random
from typing import Any

TREATMENTS: dict[str, dict[str, Any]] = {
    "party": {
        "director": "a director of loud, funny, warm party videos",
        "world": "A packed house party among friends in their late twenties, in a lived-in house with string lights, "
                 "coloured bulbs, a kitchen full of food and drinks and a lit-up back garden, bright and saturated",
        "look": "Candid party snapshot taken with hard direct flash, bright saturated colour, crisp faces, lively and unposed.",
        "avoid": "empty rooms, empty streets, mist, rain, lone figures, anyone walking away, slow drifting cameras, gloom",
        "energy": "Everything is mid-action, quick and physical. The camera is handheld and in among people.",
        "arc": {"i": "people arrive and the house fills up", "v": "small funny moments between friends in different rooms",
                "c": "everyone dancing at full tilt, the biggest and most crowded moments",
                "b": "a breather outside or on the stairs, two or three friends together", "o": "the happy wreckage of the party, the last ones up"},
        # seconds a scene is held, where the song is calm and where it is full
        "rhythm": {"calm": (2.8, 4.2), "full": (2.0, 2.8)},
        "moves": {"calm": ("bouncing on the beat, shoulders loose, the party carrying on behind. The camera is handheld and lively at the same distance",
                           "dancing on the spot, one hand waving to the beat, friends moving about behind. The camera bobs with the music at the same distance"),
                  "full": ("dancing hard, arms up, jumping with the beat, the whole room dancing behind. The handheld camera shakes with the beat at the same distance",
                           "leaning towards the lens and back, punching the air on the beat, friends jumping behind. The camera bounces with them",
                           "spinning round and landing facing the camera, both arms wide. The camera jolts with the beat at the same distance")},
        "singer": (("Party, close", "in the middle of a crowded living room at a house party, friends dancing close behind them, coloured bulbs and string lights"),
                   ("Party, kitchen", "leaning on the counter of a bright, busy kitchen at a house party, friends laughing behind them"),
                   ("Party, garden", "standing on a garden bench at a house party at night, string lights overhead and friends dancing around them")),
        "shots": (
            ("i", "wide", "The front door swings open and five friends burst in carrying bags of ice and balloons, coats already coming off. The camera backs down the hall ahead of them."),
            ("i", "close", "Hands plug in a string of coloured bulbs and the whole wall lights up red, yellow and blue. The camera whips up to follow the light."),
            ("i", "close", "Ice crashes into a big steel bowl of punch and orange slices bob and spin. The camera looks straight down from above."),
            ("i", "mid", "A man blows up a balloon with bulging cheeks until it slips and shoots across the room, his friend ducking and laughing. The camera whips after the balloon."),
            ("iv", "mid", "Two women share one mirror, doing each other's glittery eye make-up and cracking up. The handheld camera leans in over a shoulder."),
            ("v", "close", "A slice of pizza is pulled up with long strings of cheese and three hands grab for it at once. The camera pushes in fast."),
            ("v", "mid", "A man in a loud patterned shirt attempts a dance move in the kitchen, slides on his socks and grabs the fridge door. The camera jolts sideways with him."),
            ("v", "wide", "Eight people are squeezed onto one sofa, all reacting at once to a story, somebody tipping backwards over the arm. The camera swings along the row."),
            ("v", "close", "A tower of wooden blocks on a coffee table wobbles, hands fly up and it collapses everywhere. The camera is at table height."),
            ("v", "mid", "A woman in sunglasses balances a lampshade on her head and takes a deep bow while friends applaud. The camera tilts down with her."),
            ("v", "close", "A small dog in a paper party hat trots between dancing legs and steals a sausage roll. The camera follows at floor level."),
            ("vb", "mid", "Friends pack into the stairwell, one on every step, passing a huge bowl of crisps up over their heads. The camera climbs with the bowl."),
            ("vc", "close", "Trainers, boots and bare feet stamp and slide on a wooden floor, a dropped balloon bouncing among them. The camera skims the floor."),
            ("c", "wide", "The whole living room jumps in time, hands in the air, coloured light bouncing off the ceiling. The camera bounces in the middle of them."),
            ("c", "wide", "Confetti bursts over a packed dance floor and everyone throws their arms up through it. The camera looks up from below."),
            ("c", "mid", "A woman spins with her arms wide, hair flying across her face, friends clapping around her. The camera circles her quickly."),
            ("c", "mid", "Two friends dance back to back, shoulders pumping, then turn and point at each other. The handheld camera darts between them."),
            ("c", "mid", "A man is lifted onto his friends' shoulders and touches the ceiling with both hands. The camera shoots upwards with him."),
            ("c", "close", "Sunglasses, gold earrings and a huge grin flash past as someone shakes their head to the beat. The camera is very close and shaking."),
            ("c", "wide", "A conga line charges out of the kitchen through the living room, knocking a plant sideways. The camera runs backwards ahead of it."),
            ("c", "mid", "A silver sheet is flapped up and down by a ring of people while two friends dance underneath it. The camera dives under the sheet."),
            ("c", "close", "Cups knock together and juice leaps out in bright drops, caught by the flash. The camera snaps in on the splash."),
            ("cb", "wide", "In the back garden everyone dances on the grass under rows of string lights, somebody cartwheeling through the middle. The camera sweeps low across the lawn."),
            ("b", "mid", "Three friends lie on a trampoline under string lights, laughing until they can't breathe, bouncing gently. The camera looks down from above."),
            ("b", "close", "Two friends on the back step share a blanket and a slice of cake with two forks, giggling. The camera sits close beside them."),
            ("bo", "mid", "A couple slow-dance badly in the kitchen among the empties, treading on each other's feet and laughing. The camera sways with them."),
            ("o", "wide", "Morning sun floods a living room full of balloons, streamers and four people asleep in a heap on the sofa. The camera glides over them."),
            ("o", "close", "The small dog, still in its party hat, sleeps in an empty crisp bowl among the confetti. The camera eases closer."),
            ("o", "mid", "The last two dancers are still going in socks among the balloons as someone draws the curtains and sunshine pours in. The camera pulls back."),
        ),
    },
    "heartbreak": {
        "director": "a director of quiet, close, honest break-up videos",
        "world": "A small lived-in flat over one long day after a break-up, plain rooms, soft window light, warm wood and "
                 "faded blue and cream, everything clear and close enough to touch",
        "look": "Quiet naturalistic photograph in soft window light, clean clear air, muted cream, wood and faded blue, close and still.",
        "avoid": "mist, haze, empty streets, landscapes, neon, anyone walking away, umbrellas, abandoned buildings",
        "energy": "One small, ordinary action at a time, watched closely. The camera is still, or moves so little it is hardly noticed.",
        "arc": {"i": "the flat in the morning, signs that somebody has gone", "v": "ordinary jobs done alone, each finding something the other one left",
                "c": "memories of the two together in the same rooms, warm, close and happy",
                "b": "the one moment it all comes out", "o": "a small sign of carrying on"},
        "rhythm": None,      # held as long as the song's own phrases
        "moves": {"calm": ("almost still, breathing between the lines, the eyes dropping and coming back. The camera does not move",
                           "sitting quite still, the head resting to one side. The camera does not move"),
                  "full": ("leaning forward a little as the line opens up, the shoulders rising. The camera eases in by a hair",
                           "one hand pushed back through the hair or over the head, then falling. The camera does not move")},
        "singer": (("Flat, window", "sitting beside a tall window in a small quiet flat, soft daylight on one side of the face, plain cream wall behind"),
                   ("Flat, floor", "sitting on the bedroom floor of a small flat, back against the unmade bed, soft daylight from the side"),
                   ("Flat, kitchen", "sitting at a small wooden kitchen table with one cup on it, soft window light, shelves behind")),
        "shots": (
            ("i", "wide", "Morning light crosses an unmade double bed, slept in on one side only, the other pillow smooth. The camera is completely still while a curtain stirs."),
            ("i", "close", "Two toothbrush holes in a white cup, one toothbrush. A tap drips once into the basin. The camera is still."),
            ("iv", "close", "A coffee pot is poured into one cup, then the hand stops over a second cup and puts it back on the shelf. The camera holds on the hands."),
            ("iv", "wide", "A coat rack in a narrow hall with one coat and a row of bare hooks, sunlight sliding along the wall. The camera is still."),
            ("v", "close", "Fingers turn a door key off a shared key ring and lay it on a wooden table. The camera is very close and still."),
            ("v", "close", "A jumper is lifted from a drawer, held a moment, and folded again with great care. The camera stays on the hands and the wool."),
            ("v", "mid", "Someone eats toast standing at the kitchen counter, seen over the shoulder, a chair pulled out opposite with nobody in it. The camera is still."),
            ("v", "close", "Steam curls from a bath and a knee breaks the water, ripples running to the edge. The camera is at the level of the water."),
            ("v", "close", "A record turns on a player with its arm lifted off, a finger resting on the lid. The camera looks down on it."),
            ("v", "mid", "Hands take a picture frame off the wall and a clean pale square is left behind on the paint. The camera moves in by a hair."),
            ("v", "close", "A pot plant with one brown leaf is watered from a glass, the soil turning dark. The camera is close and still."),
            ("v", "close", "Two armchairs with one lamp between them, a cushion still dented in one. The camera slides very slightly to the side."),
            ("vb", "close", "A strip of photo-booth pictures is slid out from the pages of a book by a thumb. The camera holds close."),
            ("c", "mid", "Two people cook in the tiny kitchen, bumping hips, one tasting from the other's spoon and pulling a face. The camera is close among the pans."),
            ("c", "close", "Two hands find each other across a wooden table and the fingers lock. The camera is very close, warm light behind."),
            ("c", "mid", "Two people build a bed frame on the floor, one holding the plan upside down, both helpless with laughter. The camera sits on the floor with them."),
            ("c", "mid", "A couple dance slowly in socks on the kitchen tiles, foreheads together, late sun behind them. The camera turns gently with them."),
            ("c", "close", "A head rests on a shoulder on the sofa, one hand absently playing with the other's sleeve. The camera is close and still."),
            ("c", "wide", "Two people paint the living room wall cream, a dab of paint landing on a nose, a chase around the ladder. The camera stays in the doorway."),
            ("c", "close", "Someone cuts the other's hair by the window, biting their lip in concentration, a curl dropping to the floor. The camera is close on the scissors and the smile."),
            ("cb", "mid", "Two people under one blanket on the floor share a bowl of noodles, lit by a lamp. The camera eases in a little."),
            ("b", "close", "A cup slips off the draining board and breaks on the tiles, and a hand comes down slowly to the pieces. The camera is at floor level."),
            ("b", "mid", "Someone sits on the edge of the bath fully dressed, elbows on knees, seen from the side, breathing out. The camera is still for the whole breath."),
            ("b", "close", "A phone face down on a bed cover, a hand reaching for it, stopping, and drawing back. The camera looks down from above."),
            ("o", "wide", "The window is pushed up and the curtain fills with air, light spreading over the wooden floor. The camera is still."),
            ("o", "close", "A new shoot uncurls on the pot plant in bright morning sun on the sill. The camera moves in very gently."),
            ("o", "mid", "Clean sheets are shaken out over the bed and settle, both pillows moved to the middle. The camera is still."),
        ),
    },
}


FRAMED = {"close": "Close-up.", "mid": "Medium shot.", "wide": "Wide shot."}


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
    _, framing, what = TREATMENTS[name]["shots"][k]
    return f"{FRAMED[framing]} {what}"


def deal(name: str, wanted: list[tuple[int, str]], used: list[int], seed: int) -> dict[int, int]:
    """Shots from the stock for these scenes, (scene, section) in the song's order: the least used first (`used`: those
    the video has already), and never two of one framing together while there is a choice."""
    shots = TREATMENTS[name]["shots"]
    rng = random.Random(seed)
    times = {k: used.count(k) for k in range(len(shots))}
    dealt, last = {}, ""
    for scene, cue in wanted:
        part = part_of(cue)
        fits = [k for k, s in enumerate(shots) if part in s[0]]
        pick = min(fits, key=lambda k: (times[k], shots[k][1] == last, rng.random()))
        times[pick] += 1
        dealt[scene], last = pick, shots[pick][1]
    return dealt

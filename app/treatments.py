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

from . import concerts, eras, looks

TREATMENTS: dict[str, dict[str, Any]] = {
    # A short film with the singer in it.  It has no place, stock or plot of its own: the place is the song's, and the
    # plots are only shapes for a story to take.  Where nobody sings, two people are cast as in the others.
    "story": {
        "director": "a director of short films",
        "world": "",
        "look": "Film still, realistic photograph, natural skin, natural depth of field.",
        "stars": True,       # the singer is its main person, drawn from their own picture
        "avoid": "crowds seen close, lone figures walking away, mist or empty streets unless the words ask for them",
        "energy": "A short film: every scene moves the plot on, in the mood of the words.",
        "arc": {"i": "where the story is, and what somebody there wants or has lost", "v": "the next step of the story, and what gets in the way",
                "c": "the story's big moment so far", "b": "the turn: something hidden, lost or wrong comes to light", "o": "how it ends"},
        "plots": (
            "Something small and precious is lost, and looked for in one unlikely place after another.",
            "A thing has to be brought to somebody before the day is over, and everything on the way goes wrong.",
            "Two people keep just missing each other, and meet at last.",
            "Somebody secretly builds something odd out of scrap, and at the end it works.",
            "A stranger arrives with a locked case, and it is opened only in the last scene.",
            "Somebody comes back to a place they left long ago and finds what was hidden there.",
            "A small wrong is done early on, and the rest of the story is putting it right.",
            "Somebody follows a trail of clues that turns out to have been left for them.",
            "The last working day of an old place, and what is saved from it.",
            "Somebody takes the wrong bag, and living with what is in it changes their day.",
            "Two rivals at the same work end up needing each other.",
            "An animal turns up and will not leave, and leads somebody where they had to go.",
            "Somebody practises for one moment again and again, and it goes quite differently.",
            "A message found years too late is answered all the same.",
            "Somebody keeps a machine running through one long night while everybody else sleeps.",
            "A journey in an old vehicle that breaks down in just the right place.",
            "A plan to run away gets smaller and smaller until it is a picnic.",
            "Somebody pretends to be what they are not for a day, and one person sees through it.",
        ),
        "kinds": (
            ("ivcbo", "close-up of one object the story turns on, nobody touching it"),
            ("ivb", "medium shot of the main person in the middle of one plain action"),
            ("vb", "close-up from the side of the main person's face as they notice something"),
            ("vcb", "medium shot of the main person and the other person together, doing one thing"),
            ("c", "medium shot of the main person on the move, the camera keeping pace beside them"),
            ("c", "wide shot of the most striking sight in the story, the main person small in it"),
            ("vc", "something in motion: a vehicle, a machine, water or an animal, no people"),
            ("vbo", "close-up of one hand of the main person doing one plain thing, its sleeve in the picture"),
            ("cb", "close-up of light, fire, weather or colour changing in this place, no people"),
            ("vo", "medium shot of the other person doing something the main person does not see"),
            ("io", "wide shot of the place itself with nobody in it and one small thing moving"),
        ),
        "rhythm": None,
        "singer": None,      # where the singer stands in the story's place: wherever suits any place
    },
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


TREATMENTS.update(looks.LOOKS)
TREATMENTS.update(eras.LOOKS)
TREATMENTS["live"]["films"] = concerts.FILMS


def get(name: Any) -> dict[str, Any] | None:
    return TREATMENTS.get(name) if isinstance(name, str) else None


def filmed(name: Any, film: Any) -> dict[str, Any] | None:
    """A treatment as this way of filming it has it (its "films"): its own shots, camera and feel over the treatment's."""
    made = get(name)
    way = ((made or {}).get("films") or {}).get(film) if isinstance(film, str) else None
    return {**made, **way} if made and way else made


def next_film(name: Any, recent: list[str]) -> str:
    """A way of filming for a new story, or "" for a look with only one: none of those last used (`recent`, newest
    first), while at least three are left to choose from."""
    ways = list((get(name) or {}).get("films") or {})
    gone = [w for w in dict.fromkeys(recent) if w in ways][:max(0, len(ways) - 3)]
    return random.choice([w for w in ways if w not in gone]) if ways else ""


# The looks with no treatment show no people between the singer's shots.  Told only the look, an LLM set every video in
# the same place and shot it the same way, so each is dealt a few places it could be and something to run through it, and
# takes what suits the words; its scenes are then dealt kinds of shot, as a treatment's are.
WAYS: dict[str, dict[str, tuple[str, ...]]] = {
    "cover": {"threads": (
        "The same place through one whole day and night.", "What lies just outside the edges of the picture, further out each time.",
        "One thing from the picture sets out on a journey through its world.", "Weather arrives, breaks and clears.",
        "The place slowly fills with something: water, light, leaves or snow.", "One thing in the place sets off the next, all the way through.",
        "Things seen so close that they are a mystery, until the last scenes show what they belong to.",
        "The hidden side of the place: under it, behind it, inside its walls.", "The seasons going round once.")},
    "performance": {"places": (
        "An old theatre with its curtain up and its seats empty", "A workshop full of tools and half-made things", "A flat rooftop above a town",
        "A glasshouse of tall plants", "A disused swimming pool, tiled and dry", "An aircraft hangar with its doors open",
        "A wooden boathouse on a lake", "A recording room full of old machines and cables", "A salt flat under a huge sky",
        "A stone courtyard strung with lamps", "A ballroom being restored, ladders and dust sheets", "A railway shed with tall windows"),
        "threads": (
        "The place is got ready, used and left.", "What the music does to things: water shaking in a glass, dust jumping, lamps swinging.",
        "The light goes once round the place, from one side to the other.", "The machines and instruments of the place work by themselves.",
        "The place falls to pieces and is put together again.", "Something gets in from outside: leaves, birds, rain or the sun.")},
    "dreamy": {"places": (
        "An orchard in blossom beside a slow river", "A glasshouse full of ferns", "Pale dunes that run down to a calm sea", "A flooded meadow at sunrise",
        "A tall house of white rooms and long curtains", "A lake with small lamps floating on it", "A hillside of lavender", "Clear shallow water over coral and sand",
        "A library that opens onto a wood", "A little fairground at rest in long grass", "Gardens on a terrace above the clouds"),
        "threads": (
        "Things weigh less and less, until they float.", "One feather, seed or petal is carried from scene to scene.", "Indoors and outdoors trade places.",
        "Reflections show somewhere else.", "Everything slowly turns to one colour.", "Small things grown huge and huge things grown small.",
        "The tide comes in where there was never any sea.", "One thread of cloth or light is followed to its end.")},
    "neon": {"places": (
        "A harbour city at night, cranes and ferries, neon on black water", "Rooftops above a city at night, water tanks, aerials and neon haze",
        "An elevated railway between tower blocks at night, neon sliding along the carriages", "A night market after closing, wet awnings and coloured tubes of light",
        "A canal city at night, low bridges and neon in the water", "A steep city of stairways and cable cars at night, neon on wet stone",
        "A motorway interchange and an all-night petrol station in the rain", "Underground car parks and tunnels lit in pink and blue",
        "An arcade of machines and glass at night, rain on its roof", "A city seen from inside a taxi at night, rain and neon on the windows",
        "A factory quarter at night, pipes, steam and coloured lamps"),
        "threads": (
        "One vehicle crosses the whole city between dusk and dawn.", "The power fails block by block, and comes back.", "A cat's way home over the roofs.",
        "The rain, from the clouds down to the drains.", "One colour takes the city over from another.", "What the city's machines do while everybody sleeps.",
        "A parcel goes from hand to machine to doorstep.", "The city from its deepest tunnel up to its highest roof.")},
    "country": {"places": (
        "Rolling wheat fields and one great oak", "A high moor with stone walls and sheep", "Vineyards on steep hills", "A wide river valley with a wooden bridge",
        "A red desert plateau with one long road", "Green cliffs above a bright sea", "Mountain pastures and wooden barns", "Lake country, reeds and small boats",
        "A prairie farm with a windmill", "An orchard farm at picking time", "Forest hills with a small railway"),
        "threads": (
        "One old truck is on the road all day.", "A storm comes, passes and leaves everything washed.", "A river from its spring to its mouth.",
        "One farm's animals from first light to dusk.", "The wind crosses everything in turn.", "The harvest is brought in.",
        "A fence, a road or a railway line is followed over the hills.", "A kite, a hat or a letter blown across the land.")},
}
PLACE_KINDS = (
    ("io", "very wide shot of the whole place, one small thing moving in it"),
    ("ivcb", "close-up of one object as the light on it changes"),
    ("vc", "something travelling through the place, the camera keeping pace beside it"),
    ("c", "low shot close to the ground or the water, something rushing past"),
    ("cb", "the strongest colour or light in the place, filling the picture"),
    ("vbo", "an animal going about its business"),
    ("v", "a thing working by itself: a machine, a door, a wheel or a curtain"),
    ("cb", "straight down from high above on a pattern in the place"),
    ("ivo", "a view through something: a window, branches, an arch or wet glass"),
    ("vb", "close-up of water, smoke, cloth, leaves or dust moving"),
    ("c", "the biggest thing in the place, seen from its foot"),
)


def ways(look: Any, key: str, n: int = 3) -> list[str]:
    """A few of a look's places ("places"), of what could run through it ("threads") or of how it could be drawn
    ("styles"); none for a look without."""
    stock = (WAYS.get(look) or get(look) or {}).get(key) or ()
    return random.sample(stock, min(n, len(stock)))


def one_of(options: Any, place: str) -> str:
    """One of a treatment's `options` ("" of none): the same one for a whole video, picked by its story's place."""
    return options if isinstance(options, str) else options[sum((place or "").encode()) % len(options)] if options else ""


# Not of a room with its curtains drawn as the sun goes down.
_DRAWN_AS = r"(?<!curtain )(?<!curtains )(?<!blinds )(?<!shades )(?<!drapes )(?<!half )\bdrawn as (?!(?:the|they|he|she|it|night|evening|dusk|dawn|morning)\b)"
STYLE_RE = re.compile(_DRAWN_AS + r"(?:an? )?[^.;\n]+", re.I)

# Words that say a picture is a drawing. Only the words for that: "slipping comically" once turned a photographed kitchen
# into a drawn one.
STYLE_WORDS_RE = re.compile(
    r"\b(?:illustrat(?:ed|ions?|ive)|animat(?:ion|ed (?:film|style|world|series|look))|cartoon(?:s|ish)?|"
    r"comics?(?= (?:books?|strips?|style|art|panels?))|anime|cel[- ]shad\w*|hand[- ]drawn|graphic novels?|"
    r"painterly|(?:oil |digital )paintings? style|watercolou?rs?|inked(?= (?:outlines?|lines?|style|illustrations?|drawings?|panels?|look|world)))\b", re.I)
# The same words of a thing that is in the picture: a tattooed singer in a cartoon T-shirt, outside a comic book shop, had the
# whole video taken for a drawn one.
_A_THING_AFTER_RE = re.compile(
    r"(?:[ -](?!(?:with|of|in|on|and|over|at|by|near|full|style)\b)[\w-]+)?[ -](?:books?|shops?|stores?|stalls?|posters?|maps?|(?:t-?)?shirts?|tees?|"
    r"jumpers?|sweaters?|jackets?|hoodies?|ties?|socks?|prints?|patch(?:es)?|badges?|pins?|stickers?|mugs?|signs?|pages?|covers?|magazines?|"
    r"postcards?|cards?|sleeves?|menus?|paints?|paintbox(?:es)?|sets?|pads?|paper|tins?|museums?|studios?|galler(?:y|ies)|class(?:es)?|"
    r"exhibitions?|festivals?|artists?|painters?|characters?|murals?|labels?|notebooks?|sketchbooks?|envelopes?|clocks?|"
    r"sky|skies|clouds?|light|sunsets?|sunrises?|haze|dusk|dawn)\b(?! (?:style|art|look|world|panels?|colours?|colors?)\b)", re.I)
_A_THING_BEFORE_RE = re.compile(
    r"(?:\b(?:paint|sketch|hold|read|fold|fram|hang|carr|watch|sell|open|finish|pin|buy|draw|turn|leaf|flick|tear)\w*(?: through)? "
    r"(?:an?|the|her|his|their|some|one)(?: [\w-]+){0,2} |\b(?:framed|unfinished|half-finished|torn|wet|crumpled) )$", re.I)
_LIKE_ONE_RE = re.compile(r"\b(?:like|as|as if (?:in|from)|(?:style|look) of|out of)(?: (?:an?|the))?(?: [\w-]+){0,3} $", re.I)
# What a picture is said to be made with, where the words around it say it is that: "painted in oils", "as a pencil sketch"
_ART = (r"(?:paintings?|drawings?|sketch(?:es)?|pencils?|charcoal|pastels|gouache|oils|oil paint|ink wash|pen and ink|engravings?|woodcuts?|linocuts?|"
        r"digital art|artwork|3d render\w*)")
_ART_RE = re.compile(rf"\b{_ART}\b", re.I)
_STYLE_CLAUSE_RE = re.compile(
    rf",?\s*(?:\band )?(?:{_DRAWN_AS}[^,.;\n]*|\b(?:(?:painted|rendered|illustrated|sketched|animated|depicted|presented|drawn) (?:as|in|like|with)|"
    rf"(?:in|with) the (?:[\w-]+ )?(?:style|manner|look) of|resembling|reminiscent of|like) "
    rf"(?:(?!\b(?:and|while|as)\b)[^,.;\n])*?(?:{STYLE_WORDS_RE.pattern}|\b{_ART}\b)[^,.;\n]*)", re.I)
_PICTURE_OF_RE = re.compile(
    rf"^\s*(?:(?!of\b)[\w-]+\s+){{0,4}}?(?:{STYLE_WORDS_RE.pattern}|\b{_ART}\b)(?:\s+(?:style|art|scene|world|panel|film|{_ART}))*\s+(?:of|showing|depicting)\s+", re.I)
_STYLE_NOUN = r"(?:[ -](?:style|look|world|film|art|aesthetic|feel|quality|texture|effect|paintings?|illustrations?|drawings?|strips?|panels?|books?|outlines?|lines?))*"


def _style_said(text: str) -> list[re.Match[str]]:
    """The words of a text that say how the picture itself is made, and not what is in it."""
    return [m for m in STYLE_WORDS_RE.finditer(text) if _LIKE_ONE_RE.search(text[:m.start()])
            or not (_A_THING_AFTER_RE.match(text, m.end()) or _A_THING_BEFORE_RE.search(text[:m.start()]))]


def stylized(text: str) -> bool:
    """Whether these words are of a drawn or animated picture, and not of a real place with a drawing in it."""
    return bool(_style_said(text or ""))


def drawn_world(*said: str) -> bool:
    """Whether a video's world is a drawn one, or may be: any word for it will do."""
    return any(drawn_as(x) or stylized(x) or _ART_RE.search(x or "") for x in said)


def unstyled(text: str, whole: bool = False) -> str:
    """A description without what it says of an art style, for a video that is filmed: an LLM adds one unasked.  `whole`:
    it is of the video's place, which may be called a painting of one.  Drawings that are in the picture stay."""
    was = text or ""
    now = _STYLE_CLAUSE_RE.sub("", was)
    if whole:
        now = _PICTURE_OF_RE.sub("", now)
    for m in reversed(_style_said(now)):
        end = re.compile(_STYLE_NOUN, re.I).match(now, m.end()).end()
        before = re.sub(r",?\s*\b(?:with|in|and)(?: an?(?: [\w-]+)?)?\s*$", "", now[:m.start()], flags=re.I) if re.match(r"\s*(?:[,.;]|$)", now[end:]) else now[:m.start()]
        rest = now[end:].lstrip() if before[-1:] in ("", " ") else now[end:]
        if re.match(r"[^aeiou\W]", rest, re.I):
            before = re.sub(r"\b([Aa])n $", r"\1 ", before)
        now = before + rest
    if now == was:
        return was
    now = re.sub(r"\s+([,.;])", r"\1", re.sub(r"[ \t]{2,}", " ", now)).strip(" ,;")
    return now[:1].upper() + now[1:] if was.strip()[:1].isupper() else now


def drawn_as(place: str) -> str:
    """How the story's place says the video is drawn ("drawn as a ..."), or ""."""
    said = STYLE_RE.search(place or "")
    return said.group(0).strip(" ,") if said and not re.search(r"photo|realis|live.action", said.group(0), re.I) else ""


def film_look(name: Any, place: str) -> str:
    """How a treatment's pictures look.  One that is drawn, or whose singer is a drawing, takes the style its story's
    place names; where it names none, one of its own, the same for every picture of the video."""
    treatment = get(name) or {}
    look, styles, said = one_of(treatment.get("look"), place), treatment.get("styles"), drawn_as(place)
    if styles:
        return f"{look}, {said or one_of(styles, place)}. Not a photograph."
    return f"Still from an animated film, {said}. Not a photograph." if said and (treatment.get("stars") or treatment.get("pair")) else look


def part_of(cue: str) -> str:
    """Which part of a song a section is, by its name."""
    cue = (cue or "").lower()
    for letter, words in (("c", ("chorus", "hook", "drop", "refrain")), ("b", ("bridge", "middle")), ("i", ("intro",)),
                          ("o", ("outro", "ending", "coda"))):
        if any(w in cue for w in words) and not (letter == "c" and "pre" in cue):
            return letter
    return "v"


def rhythm(name: Any, pacing: str, cue: str, drive: str = "") -> tuple[float, float] | None:
    """How long a scene is held in this section, where the treatment cuts faster than the song's phrases.  Only at the
    pacing it was made for: another chosen in the Storyboard is the person's own."""
    beat = (get(name) or {}).get("rhythm")
    if beat and drive in beat:
        return beat[drive] if pacing == "quick" else None
    return (beat["full"] if part_of(cue) == "c" else beat["calm"]) if beat and pacing == "quick" else None


def move(name: Any, k: int, full: bool, drive: str = "", film: str = "") -> str:
    """How the singer performs the k'th of their shots, or "" for the Storyboard's own choice."""
    moves = (filmed(name, film) or {}).get("moves") or {}
    ways = moves.get(drive) or moves.get("full" if full else "calm") or ("",)
    return ways[k % len(ways)]


# How hard the music drives in a scene, as the part of a song whose kinds of shot suit it.
DRIVE_PARTS = {"fast": "chorus", "held": "verse", "quiet": "bridge"}


def holds(name: Any, drive: str, pacing: str) -> tuple[float, float] | None:
    """The shortest and longest a shot of singing is where a look follows the music; longer at a slower pacing."""
    span = ((get(name) or {}).get("holds") or {}).get(drive)
    slower = {"balanced": 1.3, "long": 1.7}.get(pacing, 1.0)
    return (span[0] * slower, min(14.0, span[1] * slower)) if span else None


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


CAMERA_RE = re.compile(r"\b(?:camera|pan(?:s|ning)?|track(?:s|ing)?|tilt(?:s|ing)?|dolly(?:ing)?|push(?:es|ing)? in|zoom(?:s|ing)?|orbit(?:s|ing)?|handheld)\b", re.I)


def steady(text: str) -> str:
    """A close-up's words with the camera kept still where it was to pull back, or where nothing is said of it: left to
    itself it drifts back too."""
    if not re.match(r"(?:an? )?(?:extreme |very |medium )?(?:close|macro)", text, re.I):
        return text
    if not WIDENS_RE.search(text):
        return text if CAMERA_RE.search(text) else text.rstrip(" ,;.") + ". The camera is still."
    kept = re.sub(r"[,.;]?\s*(?:the camera |then )?(?:an? )?(?:(?:very|extremely|barely|slow\w*|gentl\w+|subtl\w+|gradual\w*|slight\w*)[ ,]*)+$", "",
                  WIDENS_RE.sub("", text).rstrip(" ,;."), flags=re.I)
    return kept.rstrip(" ,;.") + ". The camera is still."


# Somebody against the light, with nothing of their face or skin to be seen.
UNLIT_RE = re.compile(r"\b(?:silhouettes?|dark (?:shapes?|outlines?))\b", re.I)
SINGER_UNLIT_RE = re.compile(r"\bthe (?:female |male )?singer\b(,?)(?= (?:(?:as|in|is|becomes) )?(?:an? )?(?:silhouettes?|dark (?:shape|outline))\b)", re.I)


def turned_away(text: str) -> str:
    """The singer as a dark shape is seen from behind: drawn from the front, the face half lost in the dark came out as
    somebody else's."""
    if re.search(r"\bfrom (?:behind|the back(?! of))\b", text, re.I):
        return text
    return SINGER_UNLIT_RE.sub(lambda m: m.group(0).rstrip(",") + ", seen from behind,", text, count=1)


HANDS_RE = re.compile(r"\b(?:hands?|fingers?|fingertips?|wrists?|palms?|sleeves?)\b", re.I)


def handled_alone(text: str, people: list[str]) -> bool:
    """Not a close-up of two people's hands: those come out with one too many, or one that is nobody's."""
    close = re.match(r"(?:an? )?(?:\w+ ){0,2}(?:close|macro)", text, re.I)
    return not (close and HANDS_RE.search(text) and (len(seen_in(people, text)) > 1 or re.search(r"\b(?:their|joined|each other's)\b", text, re.I)))


PERSON_RE = re.compile(r"\b(woman|man|girl|boy|lady|gentleman|android|robot|cyborg)\b", re.I)
# The singer, as a scene's words name them: "the singer", "the female singer", "female vocalist".  Not a backing singer.
SINGER_RE = re.compile(r"\b(?:(the|our) (?:(?:young|lead|main|solo) )?(?:(female|male) )?(?:lead )?(?:singer|vocalist)|(female|male) (?:lead )?(?:singer|vocalist))\b", re.I)


# Two singers at once: "both singers", "the two singers", "the female and male singers"
BOTH_RE = re.compile(r"\b(?:both(?: of)?(?: the)?(?: two)?|(?:the|our)(?: two)?(?: lead)?) (?:singers|vocalists)\b(')?|"
                     r"\b(?:the )?(?:female and (?:the )?male|male and (?:the )?female) (?:singer|vocalist)s?\b(')?", re.I)
PERSON_OF = {"female": "woman", "male": "man"}


def in_person(text: str, looks: str, duo: tuple[str, ...] = ()) -> str:
    """A scene's words for the picture and video models, with "the singer" as who they are to look at: called a singer,
    somebody at a workbench is given a microphone, or starts to sing.  `duo`: the main singer's voice and the other's,
    in a video with two."""
    said = PERSON_RE.search(looks or "")
    who = PERSON_OF[duo[0]] if duo else said.group(1).lower() if said else "person"
    if duo:
        text = BOTH_RE.sub(lambda m: " and ".join(f"the {PERSON_OF[v]}" + ("'s" if m.group(1) or m.group(2) else "") for v in duo), text)
    return SINGER_RE.sub(lambda m: f"{m.group(1) or 'the'} " + PERSON_OF.get(voice_named(m), who), text)


def singers_named(text: str, duo: tuple[str, ...] = ()) -> list[str]:
    """Whose pictures a scene is drawn from, by voice in the order they are named: "" for the one singer there is."""
    if not duo:
        return [""] if SINGER_RE.search(text) else []
    if BOTH_RE.search(text):
        return list(duo)
    return list(dict.fromkeys(voice_named(m) or duo[0] for m in SINGER_RE.finditer(text)))


def voice_named(m: re.Match) -> str:
    """"female" or "male" where a match of SINGER_RE says which singer it means, else ""."""
    return (m.group(2) or m.group(3) or "").lower()


# What somebody has on, in a description of them, and all that is said after it.
CLOTHES_RE = re.compile(r"(?:[,;]\s*(?:(?:and|with|in|who is|is) )?|\s+(?:(?:who is|is|and) )?)(?:wear(?:s|ing)|dressed|clad|clothed)\b.*|"
                        r"(?:[,;]\s*(?:(?:and|with|in) )?|\s+(?:and|with|in) )(?:(?!wear|dressed|clad|hair|beard|moustache|eyes|face|smile|build|skin|freckles)[\w-]+,? ){0,8}?"
                        r"(?:t-?shirts?|shirts?|jackets?|coats?|suits?|dress(?:es)?|jumpers?|sweaters?|cardigans?|hoodies?|tops?(?![ -]?hat)|vests?|jeans|trousers|"
                        r"blouses?|skirts?|gowns?|robes?|uniforms?|overalls|leathers?|clothes|clothing|outfits?)\b.*", re.I | re.S)


def undressed(looks: str) -> str:
    """What the singer looks like without what they wear, for a look that dresses them."""
    return CLOTHES_RE.sub("", " " + (looks or "")).strip(" ,;.")


def wear(name: Any, place: str, looks: str) -> str:
    """What the singer is dressed in for this look, or "" for their own clothes: those of any look that says nothing of
    them, or that the person has described.  A look's own story says none (`undressed`)."""
    return "" if CLOTHES_RE.search(" " + (looks or "")) else one_of((get(name) or {}).get("wear"), place)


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


def kinds(name: str, wanted: list[tuple[int, str]], seed: int, stars: bool = False, alone: bool = False, film: str = "") -> dict[int, str]:
    """The kind of shot each of these scenes is to be, dealt so that no two alike come together: a treatment's, or those
    for a look without one ("").  `stars`: its main person is the singer; `alone`: there is nobody else in it."""
    stock = [(parts, what.replace("the main person", "the singer") if stars else what)
             for parts, what in (filmed(name, film)["kinds"] if name else PLACE_KINDS) if not (alone and "the other person" in what)]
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

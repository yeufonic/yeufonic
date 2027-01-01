"""The library of sounds (sounds.js): the style's own words, read into sounds and strengths and written back."""
import json
import re
import shutil
import subprocess
from pathlib import Path

import pytest

STATIC = Path(__file__).resolve().parent.parent / "app" / "static"


def sounds(js: str):
    node = shutil.which("node")
    if not node:
        pytest.skip("node is not here")
    script = ("global.window = global; global.t = s => s;" + (STATIC / "sounds.js").read_text(encoding="utf-8")
              + f"\nconsole.log(JSON.stringify((() => {{ {js} }})()));")
    done = subprocess.run([node, "-e", script], capture_output=True, text=True, timeout=30)
    assert done.returncode == 0, done.stderr
    return json.loads(done.stdout)


def test_a_sounds_strength_is_a_word_put_to_it_and_read_back():
    got = sounds("return [1, 2, 3, 4].map(n => { const w = Sounds.worded('harp', n); return [w, Sounds.read(w)]; });")
    assert [w for w, _ in got] == ["subtle harp", "harp", "prominent harp", "lead harp focus"]
    assert [r for _, r in got] == [{"name": "harp", "level": n} for n in (1, 2, 3, 4)]
    assert sounds("return Sounds.read('lead synth');") == {"name": "lead synth", "level": 2}           # an instrument, not a strength


def test_a_style_is_changed_only_where_the_sound_is():
    def after(text, name, level):
        return sounds(f"return Sounds.written({json.dumps(text)}, {json.dumps(name)}, {level});")
    style = "Warm folk, prominent Harp, 96 BPM"
    assert after(style, "harp", 4) == "Warm folk, lead Harp focus, 96 BPM"
    assert after(style, "Harp", 2) == "Warm folk, Harp, 96 BPM"
    assert after(style, "harp", 0) == "Warm folk, 96 BPM"
    assert after(style, "Supersaw synth", 2) == style + ", supersaw synth"
    assert after("", "Moog bass", 1) == "subtle moog bass"
    assert after("harp, subtle harp", "harp", 3) == "prominent harp"                                     # written once


def test_every_sound_is_in_the_library_once_and_knows_its_shelf():
    shelves = sounds("return Sounds.palette;")
    assert set(shelves) == {"inst", "play", "genre", "prod", "rhythm"} == {tab[0] for tab in sounds("return Sounds.tabs;")}
    names = [name.lower() for shelf in shelves.values() for name in shelf]
    assert len(names) == len(set(names))
    for asked in ("supersaw synth", "pluck synth", "moog bass", "tremolo picking", "legato lines", "arpeggios"):
        assert asked in names
    wrong = sounds("const wrong = []; for (const k in Sounds.palette) { Sounds.palette[k].forEach(n => { if (Sounds.kind(n) !== k) { wrong.push([n, k, Sounds.kind(n)]); } }); } return wrong;")
    assert wrong == [], "a sound is coloured as its own kind"
    assert sounds("return Sounds.kind('hazy distorted guitar riffs');") == "inst" and sounds("return Sounds.kind('1970s');") == "genre"


def test_jam_and_the_style_box_share_it():
    page = (STATIC / "index.html").read_text(encoding="utf-8")
    assert re.search(r"sounds\.js.*app\.js.*jam\.js", page, re.S)
    assert "window.Sounds.palette" in (STATIC / "jam.js").read_text(encoding="utf-8")


def test_a_styles_strengths_are_kept_by_jam():
    jam = (STATIC / "jam.js").read_text(encoding="utf-8")
    words = jam[jam.index("  var GENDER_VOCAL_RE ="):jam.index("  function compileStyle(")]
    parts = jam[jam.index("  function partsFromStyle("):jam.index("  function applyLoraSong(", jam.index("  function partsFromStyle("))].rsplit("  /*", 1)[0]
    got = sounds("function knownTriggers() { return []; }\n" + words + parts
                 + "\nreturn partsFromStyle('lead harp focus, subtle vinyl crackle, warm folk, Harp, 96 BPM, male vocal');")
    assert [(p["name"], p["level"]) for p in got] == [("Harp", 4), ("Vinyl crackle", 1), ("Warm folk", 2)]

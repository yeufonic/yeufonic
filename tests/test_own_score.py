"""A score the person wrote, drawn in the piano roll or typed, with no take behind it: a new take sings it as it is."""
from app import jobs
from app.db import one

TUNE = ("X:1\nT:\nM:4/4\nL:1/16\nQ:1/4=96\nV: Vocal\nV: Ins\nK:C\n% verse\nV: Vocal\n"
        "C4D4E4F4|G8E8|F4E4D4C4|C16|\nV: Ins\nZ4|\n")
WORDS = "[Verse]\nSilver water under the bridge"


def asked():
    kind, take = jobs.QUEUE.get_nowait()["kind"], None
    assert jobs.QUEUE.empty()
    return kind


def test_a_song_from_ones_own_score_is_rendered_with_no_plan(client):
    made = client.post("/api/songs", json={"lyrics": WORDS, "style": "folk", "abc": TUNE, "seed": 7, "title": "Silver water"})
    assert made.status_code == 200, made.text
    take = one("SELECT * FROM takes WHERE id = ?", (made.json()["id"],))
    assert (take["kind"], take["abc"], take["lyrics"], take["seed"], take["status"]) == ("song", TUNE, WORDS, 7, "queued")
    assert asked() == "render"


def test_an_instrumental_from_ones_own_score_plays_a_sung_tune(client):
    made = client.post("/api/instrumentals", json={"style": "folk", "abc": TUNE, "structure": "[intro]"})
    assert made.status_code == 200, made.text
    take = one("SELECT * FROM takes WHERE id = ?", (made.json()["id"],))
    from app import instrumental
    assert take["kind"] == "instrumental" and not instrumental.sings(take["abc"]) and "C4D4E4F4" in take["abc"]
    assert take["lyrics"] == instrumental.structure_of(take["abc"])
    assert asked() == "render"


def test_a_score_too_short_to_sing_is_refused(client):
    short = TUNE.replace("C4D4E4F4|G8E8|F4E4D4C4|C16|", "C4D4E4F4|").replace("Z4|", "Z|")
    refused = client.post("/api/songs", json={"lyrics": WORDS, "abc": short})
    assert refused.status_code == 400 and "cannot be rendered" in refused.json()["detail"]
    assert jobs.QUEUE.empty()


def test_with_no_score_sent_a_plan_is_written_as_before(client):
    assert client.post("/api/songs", json={"lyrics": WORDS, "abc": "  "}).status_code == 200
    assert asked() == "plan"

"""What is set about a singer under their picture, as the picture and video models are told it."""
import pytest

from app import singer_details as sd


def test_a_sentence_says_only_what_was_set():
    assert sd.sentence("the man", {}) == ""
    assert sd.sentence("the man", {"beard": "clean-shaven"}) == "The man is clean-shaven."
    assert sd.sentence("the man", {"hair": "short hair", "beard": "light stubble", "glasses": "glasses", "clothes": "a dark suit", "more": "a scar"}) == \
        "The man has light stubble, has short hair, wears glasses, is dressed in a dark suit and has a scar."
    assert sd.sentence("the man", {"beard": "clean-shaven", "mood": "chilled"}) == "The man is clean-shaven and looks relaxed and at ease."


@pytest.mark.parametrize("scene,key,says", [
    ("The bearded singer waits at a bus stop", "beard", True),
    ("The singer in sunglasses drives on", "glasses", True),
    ("The singer wearing a long red coat crosses the bridge", "clothes", True),
    ("The singer, with long wet hair, steps out of the sea", "hair", True),
    ("The singer's hair blows in the wind", "hair", False),
    ("Friends raise their glasses to the singer", "glasses", False),
    ("The singer hangs a coat on a chair", "clothes", False),
    ("The singer sits in a chair", "hair", False),
    ("The singer laughs with friends", "mood", True),
    ("The singer walks down a street", "mood", False),
])
def test_a_scenes_own_words_about_them_stand(scene, key, says):
    assert (sd.unsaid({key: "x"}, scene) == {}) is says


@pytest.mark.parametrize("was,details,now", [
    ("A man in his thirties with short dark hair and a beard, wearing a denim jacket", {"beard": "clean-shaven"},
     "A man in his thirties with short dark hair, wearing a denim jacket, clean-shaven"),
    ("A man with a beard and a scar", {"beard": "clean-shaven"}, "A man with a scar, clean-shaven"),
    ("A bearded man in a denim jacket", {"beard": "clean-shaven", "clothes": "a dark suit"}, "A man, clean-shaven, dressed in a dark suit"),
    ("A woman with long hair", {"glasses": "glasses"}, "A woman with long hair, wearing glasses"),
    ("", {"beard": "clean-shaven"}, ""),
    ("A tall woman", {}, "A tall woman"),
])
def test_a_description_is_corrected_by_what_was_set(was, details, now):
    assert sd.looks(was, details) == now


def test_what_is_not_as_in_the_picture_is_not_kept_from_it():
    same = "with the same face, hair, build and clothes, in a new place"
    assert sd.kept(same, {"glasses": "glasses"}) == same
    assert sd.kept(same, {"beard": "clean-shaven"}) == "with the same face, hair, build and clothes, but clean-shaven, in a new place"
    assert sd.kept("face, hair, build, clothes and accessories", {"beard": "a goatee"}) == "face, hair, build, clothes and accessories, but with a goatee"
    assert sd.kept("face, hair, build and accessories, but dressed in a suit", {"beard": "clean-shaven", "hair": "short hair"}) \
        == "face, hair colour, build and accessories, but clean-shaven and dressed in a suit"
    assert sd.kept(same, {"hair": "braids", "clothes": "a dark suit"}) == "with the same face, hair colour and build, in a new place"
    assert sd.clean({"hair": "  long   hair. ", "beard": "", "other": "x"}) == {"hair": "long hair"}
    assert sd.clean({"mood": "Sad"}) == {"mood": "sad"} and sd.clean({"mood": "like a duck"}) == {}
    assert sd.looks("A tall woman", {"mood": "sad"}) == "A tall woman"          # said of each shot, and not of her

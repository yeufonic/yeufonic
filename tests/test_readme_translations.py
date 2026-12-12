"""The translated READMEs are whole translations of README.md: every section, every picture, every command.

Each section of a translation carries an ``<a id>`` with the English section's own anchor, so a link such as
``#quick-start`` means the same place in every language, and a section left out (or one added in English and not
yet translated) fails here.
"""
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
ENGLISH = ROOT / "README.md"
TRANSLATIONS = sorted(ROOT.glob("README.*.md"))


def _slug(heading: str) -> str:
    """GitHub's anchor for a heading."""
    text = heading.strip().lower()
    text = re.sub(r"[^\w\- ]", "", text)
    return text.replace(" ", "-")


def _sections(text: str) -> list[str]:
    return [_slug(m.group(2)) for m in re.finditer(r"^(##|###) (.+)$", text, re.M)]


def _anchors(text: str) -> list[str]:
    return re.findall(r'<a id="([^"]+)"></a>', text)


def _links(text: str) -> set[str]:
    return set(re.findall(r'\]\(#([^)]+)\)', text)) | set(re.findall(r'href="#([^"]+)"', text))


def _pictures(text: str) -> list[str]:
    return re.findall(r"\]\((docs/screenshots/[^)]+)\)", text)


def _code_blocks(text: str) -> int:
    return len(re.findall(r"^\s*```", text, re.M)) // 2


def test_there_are_translations():
    assert len(TRANSLATIONS) == 12


@pytest.mark.parametrize("path", TRANSLATIONS, ids=lambda p: p.name)
def test_every_section_is_translated(path):
    text = path.read_text(encoding="utf-8")
    assert _anchors(text) == _sections(ENGLISH.read_text(encoding="utf-8"))
    # and each anchor sits on the line before its section's heading
    for m in re.finditer(r'<a id="([^"]+)"></a>\n(.*)', text):
        assert m.group(2).startswith("#"), f"{m.group(1)} is not followed by a heading"


@pytest.mark.parametrize("path", TRANSLATIONS, ids=lambda p: p.name)
def test_every_link_within_the_page_lands(path):
    text = path.read_text(encoding="utf-8")
    missing = _links(text) - set(_anchors(text))
    assert not missing


@pytest.mark.parametrize("path", TRANSLATIONS, ids=lambda p: p.name)
def test_every_picture_and_command_is_there(path):
    english = ENGLISH.read_text(encoding="utf-8")
    text = path.read_text(encoding="utf-8")
    assert len(_pictures(text)) == len(_pictures(english))
    assert _code_blocks(text) == _code_blocks(english)


@pytest.mark.parametrize("path", TRANSLATIONS, ids=lambda p: p.name)
def test_guide_links_go_to_the_guide_in_that_language(path):
    text = path.read_text(encoding="utf-8")
    assert "app/static/guide.md" not in text

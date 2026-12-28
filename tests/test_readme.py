import re
import pathlib

T = pathlib.Path("README.md").read_text()


def test_has_both_lanes():
    assert "## Build" in T and "## Research direction" in T


def test_no_phone_number():
    assert not re.search(r"\+?\d[\d\s-]{9,}", T)


def test_no_star_counts():
    assert "stars" not in T.lower() and "⭐" not in T


def test_paper_is_coauthor():
    assert "co-author" in T.lower()
    assert "IEEE ICSCDS-2025" in T


def test_links_are_https():
    assert all(u.startswith("https://") for u in re.findall(r"\]\((http[^)]+)\)", T))

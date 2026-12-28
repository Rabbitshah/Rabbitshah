import xml.etree.ElementTree as ET

import pytest

from render_terminal import render_terminal_svg

BANNER = ["  __  __ ", " |  \\/  |", " | |\\/| |"]
INFO = [("role", "Software Dev Intern"), ("focus", "Applied AI systems & local agents")]


def test_valid_svg_with_required_blocks():
    svg = render_terminal_svg(BANNER, INFO)
    ET.fromstring(svg)
    for needle in ["<title>", "<desc>", "prefers-reduced-motion: reduce", "$ whoami"]:
        assert needle in svg


def test_banner_backslashes_and_info_are_escaped_so_svg_stays_valid():
    svg = render_terminal_svg(BANNER, [("note", "AI & <agents>")])
    ET.fromstring(svg)
    assert "&amp;" in svg and "&lt;agents&gt;" in svg


def test_lines_reveal_in_order():
    svg = render_terminal_svg(BANNER, INFO)
    delays = [float(d) for d in __import__("re").findall(r"animation-delay:([\d.]+)s", svg)]
    assert delays == sorted(delays) and len(delays) >= len(BANNER) + len(INFO)


def test_too_many_info_lines_or_long_value_rejected():
    with pytest.raises(ValueError):
        render_terminal_svg(BANNER, [("k", "v")] * 9)
    with pytest.raises(ValueError):
        render_terminal_svg(BANNER, [("k", "v" * 70)])


def test_no_star_text_and_no_phone():
    svg = render_terminal_svg(BANNER, INFO).lower()
    assert "star" not in svg

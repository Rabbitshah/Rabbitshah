import xml.etree.ElementTree as ET

import pytest

from render_hero import render_hero_svg

ARGS = ("Maanav Shah", "Applied AI systems, local-first agents", "Software Dev Intern")


def test_valid_svg_with_required_blocks():
    svg = render_hero_svg(*ARGS)
    ET.fromstring(svg)
    for needle in ["<title>", "<desc>", "prefers-color-scheme: dark", "prefers-reduced-motion: reduce"]:
        assert needle in svg


def test_long_pitch_rejected():
    with pytest.raises(ValueError):
        render_hero_svg("Maanav Shah", "x" * 61, "Intern")


def test_long_name_rejected():
    with pytest.raises(ValueError):
        render_hero_svg("N" * 31, "short pitch", "Intern")


def test_long_role_rejected():
    with pytest.raises(ValueError):
        render_hero_svg("Maanav Shah", "short pitch", "r" * 61)


def test_text_is_escaped_so_svg_stays_valid():
    svg = render_hero_svg("Maanav <Shah>", "AI & agents", "Intern")
    ET.fromstring(svg)
    assert "&amp;" in svg and "&lt;" in svg


def test_no_star_text():
    assert "star" not in render_hero_svg(*ARGS).lower()

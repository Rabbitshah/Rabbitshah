import xml.etree.ElementTree as ET
from datetime import date, timedelta

from render_stats import Summary, render_stats_svg, summarize
from stats_data import Day, ProfileStats


def _sample_days():
    days, d = [], date(2026, 1, 1)
    while d <= date(2026, 12, 27):
        days.append(Day(d, d.day % 5))
        d += timedelta(days=1)
    return days


SAMPLE_DAYS = _sample_days()


def test_summarize():
    days = [Day(date(2026, 12, i + 1), c) for i, c in enumerate([0, 2, 3, 0, 1])]
    assert summarize(days) == Summary(total=6, active_days=3, longest_streak=2)


def test_svg_is_valid_xml_with_accessibility_and_media_blocks():
    svg = render_stats_svg(ProfileStats(days=SAMPLE_DAYS, repo_count=33))
    ET.fromstring(svg)
    for needle in ["<title>", "<desc>", "prefers-color-scheme: dark", "prefers-reduced-motion: reduce"]:
        assert needle in svg


def test_label_says_public_and_no_stars():
    svg = render_stats_svg(ProfileStats(days=SAMPLE_DAYS, repo_count=33))
    assert "public contributions" in svg.lower()
    assert "star" not in svg.lower()


def test_one_bar_per_month_for_twelve_months():
    svg = render_stats_svg(ProfileStats(days=SAMPLE_DAYS, repo_count=33))
    assert svg.count('class="bar"') == 12


def test_zero_activity_shows_message_not_empty_chart():
    zeros = [Day(date(2026, 1, 1) + timedelta(days=i), 0) for i in range(30)]
    svg = render_stats_svg(ProfileStats(days=zeros, repo_count=33))
    ET.fromstring(svg)
    assert "No public activity in the last 12 months" in svg
    assert 'class="bar"' not in svg


def test_output_is_deterministic():
    stats = ProfileStats(days=SAMPLE_DAYS, repo_count=33)
    assert render_stats_svg(stats) == render_stats_svg(stats)


def _year_of_days(first, last, counts=None):
    days, d = [], first
    while d <= last:
        days.append(Day(d, (counts or {}).get(d, 0)))
        d += timedelta(days=1)
    return days


def test_headline_counts_only_the_twelve_months_that_are_drawn():
    days = _year_of_days(date(2025, 12, 28), date(2026, 12, 28),
                         {d.date: 1 for d in _year_of_days(date(2025, 12, 28), date(2026, 12, 28))})
    svg = render_stats_svg(ProfileStats(days=days, repo_count=1))
    # Jan 1 to Dec 28 2026 is 362 days; Dec 28-31 2025 sit outside the 12 drawn months.
    assert "362 public contributions in the last 12 months" in svg


def test_activity_only_in_the_oldest_partial_month_reads_as_no_activity():
    days = _year_of_days(date(2025, 12, 28), date(2026, 12, 28), {date(2025, 12, 29): 50})
    svg = render_stats_svg(ProfileStats(days=days, repo_count=1))
    assert "No public activity in the last 12 months" in svg
    assert 'class="bar"' not in svg

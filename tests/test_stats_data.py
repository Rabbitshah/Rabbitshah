import io
import json
import urllib.error
from datetime import date

import pytest

import stats_data
from stats_data import Day, ProfileStats, StatsFetchError, fetch_profile_stats, parse_calendar

CALENDAR = {"data": {"user": {
    "repositories": {"totalCount": 33},
    "contributionsCollection": {"contributionCalendar": {"weeks": [
        {"contributionDays": [{"date": "2026-12-06", "contributionCount": 0},
                              {"date": "2026-12-07", "contributionCount": 4}]},
        {"contributionDays": [{"date": "2026-12-13", "contributionCount": 2}]}]}}}}}


class FakeResponse(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


def test_parse_calendar_flattens_weeks():
    days = parse_calendar(CALENDAR)
    assert [d.count for d in days] == [0, 4, 2]
    assert days[1].date == date(2026, 12, 7)


def test_parse_calendar_rejects_error_payload():
    with pytest.raises(StatsFetchError):
        parse_calendar({"errors": [{"message": "Bad credentials"}]})


def test_fetch_returns_days_and_public_repo_count(monkeypatch):
    monkeypatch.setattr(stats_data.urllib.request, "urlopen",
                        lambda req, timeout: FakeResponse(json.dumps(CALENDAR).encode()))
    stats = fetch_profile_stats("Rabbitshah", "token")
    assert stats == ProfileStats(days=[Day(date(2026, 12, 6), 0), Day(date(2026, 12, 7), 4),
                                       Day(date(2026, 12, 13), 2)], repo_count=33)


@pytest.mark.parametrize("error", [
    urllib.error.URLError("network down"),
    urllib.error.HTTPError("https://api.github.com/graphql", 401, "Unauthorized", {}, None),
    TimeoutError("slow"),
])
def test_fetch_wraps_failures(monkeypatch, error):
    def boom(req, timeout):
        raise error
    monkeypatch.setattr(stats_data.urllib.request, "urlopen", boom)
    with pytest.raises(StatsFetchError):
        fetch_profile_stats("Rabbitshah", "token")

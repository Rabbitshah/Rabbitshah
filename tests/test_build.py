import xml.etree.ElementTree as ET
from datetime import date, timedelta

import pytest

import build
from stats_data import Day, ProfileStats, StatsFetchError

SAMPLE = ProfileStats(
    days=[Day(date(2026, 12, 1) + timedelta(days=i), i % 3) for i in range(20)], repo_count=33)


@pytest.fixture(autouse=True)
def token(monkeypatch):
    monkeypatch.setenv("GITHUB_TOKEN", "test-token")
    monkeypatch.delenv("PROFILE_TOKEN", raising=False)


def _raise(*args):
    raise StatsFetchError("boom")


def test_fetch_failure_leaves_files_untouched(tmp_path, monkeypatch):
    (tmp_path / "stats.svg").write_text("OLD")
    monkeypatch.setattr(build, "fetch_profile_stats", _raise)
    assert build.main(str(tmp_path)) == 1
    assert (tmp_path / "stats.svg").read_text() == "OLD"
    assert not (tmp_path / "hero.svg").exists()


def test_success_writes_both_valid_files(tmp_path, monkeypatch):
    monkeypatch.setattr(build, "fetch_profile_stats", lambda *a: SAMPLE)
    assert build.main(str(tmp_path)) == 0
    for name in ("hero.svg", "stats.svg", "terminal.svg"):
        ET.fromstring((tmp_path / name).read_text())


def test_missing_token_fails_without_writing(tmp_path, monkeypatch):
    monkeypatch.delenv("GITHUB_TOKEN")
    monkeypatch.setattr(build, "fetch_profile_stats", lambda *a: SAMPLE)
    assert build.main(str(tmp_path)) == 1
    assert list(tmp_path.iterdir()) == []


def test_profile_token_is_preferred(tmp_path, monkeypatch):
    seen = []
    monkeypatch.setenv("PROFILE_TOKEN", "pat")
    monkeypatch.setattr(build, "fetch_profile_stats", lambda login, token: seen.append(token) or SAMPLE)
    build.main(str(tmp_path))
    assert seen == ["pat"]

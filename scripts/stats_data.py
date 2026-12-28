"""Fetch and parse a GitHub user's public contribution calendar."""
import json
import urllib.error
import urllib.request
from dataclasses import dataclass
from datetime import date

API_URL = "https://api.github.com/graphql"

QUERY = """
query($login: String!) {
  user(login: $login) {
    repositories(privacy: PUBLIC) { totalCount }
    contributionsCollection {
      contributionCalendar {
        weeks { contributionDays { date contributionCount } }
      }
    }
  }
}
"""


class StatsFetchError(Exception):
    """Raised when GitHub data cannot be fetched or does not have the expected shape."""


@dataclass(frozen=True)
class Day:
    date: date
    count: int


@dataclass(frozen=True)
class ProfileStats:
    days: list
    repo_count: int


def _user(payload: dict) -> dict:
    if "errors" in payload:
        raise StatsFetchError(f"GitHub returned errors: {payload['errors']}")
    try:
        return payload["data"]["user"]
    except (KeyError, TypeError) as exc:
        raise StatsFetchError("payload has no data.user") from exc


def parse_calendar(payload: dict) -> list:
    user = _user(payload)
    try:
        weeks = user["contributionsCollection"]["contributionCalendar"]["weeks"]
        return [Day(date.fromisoformat(d["date"]), d["contributionCount"])
                for week in weeks for d in week["contributionDays"]]
    except (KeyError, TypeError, ValueError) as exc:
        raise StatsFetchError("payload has no contribution calendar") from exc


def fetch_profile_stats(login: str, token: str) -> ProfileStats:
    body = json.dumps({"query": QUERY, "variables": {"login": login}}).encode()
    request = urllib.request.Request(
        API_URL, data=body, method="POST",
        headers={"Authorization": f"bearer {token}", "User-Agent": "profile-stats",
                 "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(request, timeout=20) as response:
            payload = json.loads(response.read())
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
        raise StatsFetchError(f"could not fetch stats: {exc}") from exc
    try:
        repo_count = _user(payload)["repositories"]["totalCount"]
    except (KeyError, TypeError) as exc:
        raise StatsFetchError("payload has no repository count") from exc
    return ProfileStats(days=parse_calendar(payload), repo_count=repo_count)

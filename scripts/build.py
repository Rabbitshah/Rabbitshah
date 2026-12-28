"""Fetch GitHub stats and write assets/hero.svg and assets/stats.svg."""
import os
import sys
from pathlib import Path

from render_hero import render_hero_svg
from render_stats import render_stats_svg
from stats_data import StatsFetchError, fetch_profile_stats

LOGIN = "Rabbitshah"
NAME = "Maanav Shah"
PITCH = "Applied AI systems, local-first agents"
ROLE = "Software Dev Intern (Robotics & Intelligent Systems)"


def main(out_dir: str = "assets") -> int:
    token = os.environ.get("PROFILE_TOKEN") or os.environ.get("GITHUB_TOKEN")
    if not token:
        print("error: set PROFILE_TOKEN or GITHUB_TOKEN", file=sys.stderr)
        return 1
    try:
        stats = fetch_profile_stats(LOGIN, token)
    except StatsFetchError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    hero, card = render_hero_svg(NAME, PITCH, ROLE), render_stats_svg(stats)
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    (out / "hero.svg").write_text(hero)
    (out / "stats.svg").write_text(card)
    return 0


if __name__ == "__main__":
    sys.exit(main())

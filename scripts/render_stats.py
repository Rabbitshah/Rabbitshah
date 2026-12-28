"""Draw the profile stats card as a self-contained, animated SVG."""
from collections import OrderedDict
from dataclasses import dataclass

from stats_data import ProfileStats

WIDTH, HEIGHT = 600, 200
CHART_LEFT, CHART_BOTTOM, CHART_HEIGHT, BAR_WIDTH, BAR_GAP = 40, 170, 80, 28, 12
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
NO_ACTIVITY = "No public activity in the last 12 months"

STYLE = """
  text { font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; }
  .bg { fill: #ffffff; stroke: #d0d7de; }
  .t { fill: #1f2328; }
  .muted { fill: #656d76; }
  .bar { fill: #0969da; transform-box: fill-box; transform-origin: bottom;
         animation: grow 0.8s ease-out both; }
  @keyframes grow { from { transform: scaleY(0); } to { transform: scaleY(1); } }
  @media (prefers-color-scheme: dark) {
    .bg { fill: #0d1117; stroke: #30363d; }
    .t { fill: #e6edf3; }
    .muted { fill: #8b949e; }
    .bar { fill: #58a6ff; }
  }
  @media (prefers-reduced-motion: reduce) {
    .bar { animation: none; }
  }
"""


@dataclass(frozen=True)
class Summary:
    total: int
    active_days: int
    longest_streak: int


def summarize(days: list) -> Summary:
    total = sum(d.count for d in days)
    active = sum(1 for d in days if d.count > 0)
    longest = run = 0
    for d in days:
        run = run + 1 if d.count > 0 else 0
        longest = max(longest, run)
    return Summary(total=total, active_days=active, longest_streak=longest)


def _last_12_months(days: list) -> list:
    """Keep only the days in the 12 calendar months ending with the newest day.

    GitHub's calendar spans up to 13 calendar months; the oldest one is partial.
    The headline and the bars must cover the same days.
    """
    if not days:
        return days
    newest = days[-1].date
    first = newest.year * 12 + newest.month - 1 - 11
    return [d for d in days if d.date.year * 12 + d.date.month - 1 >= first]


def _monthly_totals(days: list) -> list:
    """Return [(month label, total)] in date order for the days given."""
    totals = OrderedDict()
    for d in days:
        key = (d.date.year, d.date.month)
        totals[key] = totals.get(key, 0) + d.count
    return [(MONTHS[month - 1], count) for (_, month), count in totals.items()]


def _bars(months: list) -> str:
    peak = max(count for _, count in months) or 1
    parts = []
    for i, (label, count) in enumerate(months):
        height = max(2, round(CHART_HEIGHT * count / peak)) if count else 2
        x = CHART_LEFT + i * (BAR_WIDTH + BAR_GAP)
        delay = f"{i * 0.06:.2f}s"
        parts.append(
            f'<rect class="bar" x="{x}" y="{CHART_BOTTOM - height}" width="{BAR_WIDTH}" '
            f'height="{height}" rx="3" style="animation-delay:{delay}"/>'
            f'<text class="muted" x="{x + BAR_WIDTH // 2}" y="{CHART_BOTTOM + 14}" '
            f'font-size="10" text-anchor="middle">{label}</text>')
    return "".join(parts)


def render_stats_svg(stats: ProfileStats) -> str:
    days = _last_12_months(stats.days)
    summary = summarize(days)
    headline = (f"{summary.total} public contributions in the last 12 months"
                if summary.total else NO_ACTIVITY)
    detail = (f"{summary.active_days} active days · longest run {summary.longest_streak} days · "
              f"{stats.repo_count} public repos")
    body = _bars(_monthly_totals(days)) if summary.total else ""
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{HEIGHT}" '
        f'viewBox="0 0 {WIDTH} {HEIGHT}" role="img">'
        f"<title>GitHub activity summary</title>"
        f"<desc>{headline}. {detail}.</desc>"
        f"<style>{STYLE}</style>"
        f'<rect class="bg" x="0.5" y="0.5" width="{WIDTH - 1}" height="{HEIGHT - 1}" rx="8"/>'
        f'<text class="t" x="20" y="28" font-size="14" font-weight="bold">{headline}</text>'
        f'<text class="muted" x="20" y="46" font-size="11">{detail}</text>'
        f"{body}</svg>")

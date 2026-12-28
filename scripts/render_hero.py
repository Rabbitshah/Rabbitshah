"""Draw the profile hero card as a self-contained, animated SVG."""
from xml.sax.saxutils import escape

WIDTH, HEIGHT = 800, 170
MAX_NAME, MAX_PITCH, MAX_ROLE = 30, 60, 60

STYLE = """
  text { font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; }
  .bg { fill: #ffffff; stroke: #d0d7de; }
  .name { fill: #1f2328; }
  .pitch { fill: #0969da; }
  .role { fill: #656d76; }
  .type { animation: type 2.2s steps(%(steps)d) 0.3s both; }
  @keyframes type { from { clip-path: inset(0 100%% 0 0); } to { clip-path: inset(0 0 0 0); } }
  @media (prefers-color-scheme: dark) {
    .bg { fill: #0d1117; stroke: #30363d; }
    .name { fill: #e6edf3; }
    .pitch { fill: #58a6ff; }
    .role { fill: #8b949e; }
  }
  @media (prefers-reduced-motion: reduce) {
    .type { animation: none; }
  }
"""


def _check(label: str, value: str, limit: int) -> None:
    if len(value) > limit:
        raise ValueError(f"{label} is {len(value)} characters; the limit is {limit}")


def render_hero_svg(name: str, pitch: str, role: str) -> str:
    _check("name", name, MAX_NAME)
    _check("pitch", pitch, MAX_PITCH)
    _check("role", role, MAX_ROLE)
    name_x, pitch_x, role_x = escape(name), escape(pitch), escape(role)
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{HEIGHT}" '
        f'viewBox="0 0 {WIDTH} {HEIGHT}" role="img">'
        f"<title>{name_x}</title>"
        f"<desc>{name_x}. {pitch_x}. {role_x}.</desc>"
        f"<style>{STYLE % {'steps': max(1, len(pitch))}}</style>"
        f'<rect class="bg" x="0.5" y="0.5" width="{WIDTH - 1}" height="{HEIGHT - 1}" rx="8"/>'
        f'<text class="name" x="30" y="70" font-size="36" font-weight="bold">{name_x}</text>'
        f'<text class="pitch type" x="30" y="108" font-size="18">{pitch_x}</text>'
        f'<text class="role" x="30" y="140" font-size="13">{role_x}</text>'
        f"</svg>")

"""Draw an animated terminal-style card (ASCII banner plus key facts) as an SVG."""
from xml.sax.saxutils import escape

WIDTH, LINE_H, ART_H, TOP, LEFT = 800, 18, 14, 64, 24
MAX_INFO, MAX_VALUE = 8, 60
STEP = 0.12  # seconds between lines
VALUE_X = 80  # pixels from the left margin to where values start

STYLE = """
  text { font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; font-size: 13px; white-space: pre; }
  .win { fill: #0d1117; stroke: #30363d; }
  .bar { fill: #161b22; }
  .prompt { fill: #7ee787; }
  .art { fill: #58a6ff; font-size: 12px; }
  .key { fill: #ffa657; }
  .val { fill: #e6edf3; }
  .line { animation: show 0.01s linear backwards; }
  .cursor { fill: #e6edf3; animation: blink 1s steps(1) infinite; }
  @keyframes show { from { opacity: 0; } to { opacity: 1; } }
  @keyframes blink { 50% { opacity: 0; } }
  @media (prefers-reduced-motion: reduce) {
    .line { animation: none; }
    .cursor { animation: none; }
  }
"""


def render_terminal_svg(banner: list, info: list) -> str:
    if len(info) > MAX_INFO:
        raise ValueError(f"{len(info)} info lines; the limit is {MAX_INFO}")
    for key, value in info:
        if len(value) > MAX_VALUE:
            raise ValueError(f"value for {key!r} is {len(value)} characters; the limit is {MAX_VALUE}")
    height = TOP + ART_H * len(banner) + LINE_H * (len(info) + 4) + 16
    parts, step = [], 0

    def delay() -> str:
        return f'style="animation-delay:{step * STEP:.2f}s"'

    parts.append(f'<text class="prompt line" x="{LEFT}" y="{TOP}" {delay()}>$ whoami</text>')
    y = TOP + LINE_H * 2
    for row in banner:
        step += 1
        parts.append(f'<text class="art line" x="{LEFT}" y="{y}" {delay()}>{escape(row)}</text>')
        y += ART_H
    y += LINE_H
    for key, value in info:
        step += 1
        parts.append(
            f'<text class="line" x="{LEFT}" y="{y}" {delay()}>'
            f'<tspan class="key">{escape(key)}</tspan>'
            f'<tspan class="val" x="{LEFT + VALUE_X}">{escape(value)}</tspan></text>')
        y += LINE_H
    parts.append(f'<rect class="cursor" x="{LEFT}" y="{y - 10}" width="8" height="14"/>')
    desc = "Terminal card. " + "; ".join(f"{k}: {v}" for k, v in info)
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{height}" '
        f'viewBox="0 0 {WIDTH} {height}" role="img" xml:space="preserve">'
        f"<title>Maanav Shah terminal card</title><desc>{escape(desc)}</desc>"
        f"<style>{STYLE}</style>"
        f'<rect class="win" x="0.5" y="0.5" width="{WIDTH - 1}" height="{height - 1}" rx="8"/>'
        f'<rect class="bar" x="1" y="1" width="{WIDTH - 2}" height="28" rx="7"/>'
        '<circle cx="20" cy="15" r="5" fill="#ff5f56"/><circle cx="40" cy="15" r="5" fill="#ffbd2e"/>'
        '<circle cx="60" cy="15" r="5" fill="#27c93f"/>'
        + "".join(parts) + "</svg>")

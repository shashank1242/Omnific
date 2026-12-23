"""Draw the README hero (docs/assets/hero*.svg) from the double-pendulum demo's real solver output.

Run: python scripts/make_readme_hero.py
"""

import json
from itertools import accumulate, pairwise
from math import cos, dist, sin
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEMO = ROOT / "apps/web/public/demo/double-pendulum/playback.json"
OUT = ROOT / "docs/assets"
W, H = 900, 380
PIVOT, ROD = (672.0, 165.0), 82.0  # pixels; both rods are 1 m
PROMPT = "a double pendulum released from rest"


def points() -> tuple[float, list, list]:
    data = json.loads(DEMO.read_text(encoding="utf-8"))
    a, b = (data["series"][k]["values"] for k in ("theta1", "theta2"))
    bob1 = [(PIVOT[0] + ROD * sin(x), PIVOT[1] + ROD * cos(x)) for x in a]
    bob2 = [(p[0] + ROD * sin(y), p[1] + ROD * cos(y)) for p, y in zip(bob1, b, strict=True)]
    return data["t"][-1] - data["t"][0], bob1, bob2


def svg(animated: bool) -> str:
    seconds, bob1, bob2 = points()
    step = 2 if animated else 1
    timing = f'dur="{seconds:g}s" repeatCount="indefinite"'
    lengths = [0.0, *accumulate(dist(p, q) for p, q in pairwise(bob2))]
    total = lengths[-1]
    trace = "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in bob2)

    def anim(attr: str, values: list[float]) -> str:
        if not animated:
            return ""
        kept = values[::step] + ([values[-1]] if (len(values) - 1) % step else [])
        return f'<animate attributeName="{attr}" values="{";".join(f"{v:.1f}" for v in kept)}" {timing}/>'

    def rod(p: list | None, q: list) -> str:
        (x1, y1), (x2, y2) = (p[-1] if p else PIVOT), q[-1]
        moves = [("x2", [v[0] for v in q]), ("y2", [v[1] for v in q])]
        if p:
            moves += [("x1", [v[0] for v in p]), ("y1", [v[1] for v in p])]
        return (f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="#e6e8ee" '
                f'stroke-width="3" stroke-linecap="round">{"".join(anim(*m) for m in moves)}</line>')

    def bob(q: list, r: int, fill: str) -> str:
        return (f'<circle cx="{q[-1][0]:.1f}" cy="{q[-1][1]:.1f}" r="{r}" fill="{fill}">'
                f'{anim("cx", [v[0] for v in q])}{anim("cy", [v[1] for v in q])}</circle>')

    # Offsets follow the bob's distance travelled, so the trail always ends at the bob.
    reveal = anim("stroke-dashoffset", [total - v for v in lengths])
    grid = "".join(f'<path d="M{x} 0V{H}"/>' for x in range(30, W, 30))
    grid += "".join(f'<path d="M0 {y}H{W}"/>' for y in range(20, H, 30))
    sans = "font-family=\"system-ui,-apple-system,'Segoe UI',Helvetica,Arial,sans-serif\""
    mono = 'font-family="ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"'
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="Omnific: a double pendulum tracing its chaotic path">
<defs>
<linearGradient id="trail" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#56b4e9"/><stop offset=".5" stop-color="#f0a3cb"/><stop offset="1" stop-color="#e69f00"/></linearGradient>
<clipPath id="card"><rect width="{W}" height="{H}" rx="16"/></clipPath>
</defs>
<g clip-path="url(#card)">
<rect width="{W}" height="{H}" fill="#0b0d12"/>
<g stroke="#171b24" fill="none">{grid}</g>
<text x="48" y="138" {sans} font-size="72" font-weight="800" letter-spacing="-2" fill="#fff">Omnific</text>
<text x="51" y="180" {sans} font-size="23" fill="#c3c8d4">Type a sentence.</text>
<text x="51" y="210" {sans} font-size="23" fill="#c3c8d4">Get a physics simulation.</text>
<rect x="50" y="246" width="360" height="42" rx="9" fill="#141923" stroke="#2c3444"/>
<text x="66" y="272" {mono} font-size="14.500" fill="#4ade80">&gt;<tspan fill="#e6e8ee" dx="8">{PROMPT}</tspan></text>
<path d="{trace}" fill="none" stroke="#252c3a" stroke-width="1.200"/>
<path d="{trace}" fill="none" stroke="url(#trail)" stroke-width="2.400" stroke-linejoin="round" stroke-dasharray="{total:.1f}">{reveal}</path>
{rod(None, bob1)}
{rod(bob1, bob2)}
<circle cx="{PIVOT[0]}" cy="{PIVOT[1]}" r="5" fill="#8a93a6"/>
{bob(bob1, 10, "#56b4e9")}
{bob(bob2, 12, "#e69f00")}
<text x="{W - 24}" y="{H - 18}" text-anchor="end" {mono} font-size="12" fill="#8a93a6">real solver output, not a drawing</text>
</g>
</svg>
"""


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "hero.svg").write_text(svg(True), encoding="utf-8", newline="\n")
    (OUT / "hero-static.svg").write_text(svg(False), encoding="utf-8", newline="\n")

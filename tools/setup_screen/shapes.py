"""What the setup screen's drawings are made of: gradients, paths and the file round them."""

from __future__ import annotations

from collections.abc import Sequence

Stops = Sequence[tuple[float, str, float]]
Point = tuple[float, float]

# Signs of the hunters, in a field of 10 by 9.
SIGNS = ("M0 0V9M4 3L8 0M4 9L8 6", "M0 0L5 4L0 9M8 1V8", "M0 9V3L4 0M8 0V9M4 5H8", "M0 0H7M3 4V9M7 6L10 9", "M0 1L4 9M4 1L8 5M8 1V3")


def number(value: float) -> str:
    return f"{value:.1f}".rstrip("0").rstrip(".")


def steps(stops: Stops) -> str:
    return "".join(f'<stop offset="{at}" stop-color="{colour}" stop-opacity="{alpha}"/>' for at, colour, alpha in stops)


def line(name: str, stops: Stops, x1: float = 0, y1: float = 0, x2: float = 0, y2: float = 1, units: bool = False) -> str:
    """A gradient along a line: over the shape it fills, or in the picture's `units`."""
    space = ' gradientUnits="userSpaceOnUse"' if units else ""
    return f'<linearGradient id="{name}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}"{space}>{steps(stops)}</linearGradient>'


def spot(name: str, stops: Stops, x: float = 0.5, y: float = 0.5, radius: float = 0.5, units: bool = False) -> str:
    space = ' gradientUnits="userSpaceOnUse"' if units else ""
    return f'<radialGradient id="{name}" cx="{x}" cy="{y}" r="{radius}"{space}>{steps(stops)}</radialGradient>'


def path(d: str, fill: str = "none", stroke: str | None = None, w: float = 1, o: float = 1, cap: str | None = None) -> str:
    """`w` is the line's width, `o` the opacity."""
    extra = f' stroke="{stroke}" stroke-width="{number(w)}"' if stroke else ""
    if cap:
        extra += f' stroke-linecap="{cap}" stroke-linejoin="round"'
    if o != 1:
        extra += f' opacity="{o:.2f}"'
    return f'<path d="{d}" fill="{fill}"{extra}/>'


def dot(x: float, y: float, radius: float, fill: str, o: float = 1) -> str:
    opacity = f' opacity="{o:.2f}"' if o != 1 else ""
    return f'<circle cx="{number(x)}" cy="{number(y)}" r="{number(radius)}" fill="{fill}"{opacity}/>'


def lines(points: Sequence[Point], close: bool = True) -> str:
    return "M" + "L".join(f"{number(x)} {number(y)}" for x, y in points) + ("Z" if close else "")


def smooth(points: Sequence[Point], close: bool = True) -> str:
    """A soft curve through the points."""
    n = len(points)
    drawn = f"M{number(points[0][0])} {number(points[0][1])}"
    for i in range(n if close else n - 1):
        a = points[(i - 1) % n] if close or i else points[i]
        b = points[i]
        c = points[(i + 1) % n]
        d = points[(i + 2) % n] if close or i + 2 < n else c
        out = (b[0] + (c[0] - a[0]) / 6, b[1] + (c[1] - a[1]) / 6)
        into = (c[0] - (d[0] - b[0]) / 6, c[1] - (d[1] - b[1]) / 6)
        drawn += "C" + " ".join(f"{number(x)} {number(y)}" for x, y in (out, into, c))
    return drawn + ("Z" if close else "")


def between(there: Sequence[Point], back: Sequence[Point]) -> str:
    """What lies between two soft curves, the second drawn the other way."""
    return smooth(there, False) + "L" + smooth(back, False)[1:] + "Z"


def darker(colour: str, share: float) -> str:
    return "#" + "".join(f"{int(int(colour[at : at + 2], 16) * share):02x}" for at in (1, 3, 5))


def document(width: int, height: int, defs: Sequence[str], drawn: Sequence[str]) -> str:
    size = f'viewBox="0 0 {width} {height}" width="{width}" height="{height}"'
    return f'<svg xmlns="http://www.w3.org/2000/svg" {size}>\n<defs>\n' + "\n".join(defs) + "\n</defs>\n" + "\n".join(drawn) + "\n</svg>\n"

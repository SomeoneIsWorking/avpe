#!/usr/bin/env python3
"""Draw the mission HUD's frames, one set of SVG files a faction, into the program's resources.

    python3 tools/draw_hud_frames.py [--check]

Everything is in the units of a 720-line picture. The program rasterizes each file at the window's scale:

    left            the cap round the minimap, whose place is a hole
    right, right-shop  the cap round the orders and the resources, and the wider one for two rows of large tiles
    middle          one period of what repeats between the caps
    box-*, tab-*, tile-*, slot, well, hint  boxes; PAD units lie outside the box's own edge, and what is within CORNER
                    of that edge keeps its size while the rest is stretched

The places (HEIGHT, RISE, the feet and the profile of the caps) are those of MissionHudLayout and MissionHudTheme.
With --check nothing is written; the exit code tells whether the files are what this script draws.
"""

from __future__ import annotations

import sys
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path

RESOURCES = Path(__file__).resolve().parents[1] / "thirdparty/pcsx2/bin/resources/avpe/hud"

RISE = 28.0  # of the pictures above the bar
HEIGHT = 172.0 + RISE
MAP = (10.0, RISE + 10.0, 162.0, RISE + 162.0)
LEFT_WIDTH = 190.0
GRID = 368.0  # from the grid's left edge to the picture's right
SHOP_GRID = GRID + 130.0
RESOURCES_WIDTH = 107.0
BEFORE_GRID = 132.0  # room in the right cap's picture for what lies on the ridge beside it
BOX = 48.0
PAD = 4.0
CORNER = 12.0
TAB = (74.0, 24.0)
BEHIND = "#030506"
HOLE = 'fill-rule="evenodd"'

Stops = list[tuple[float, str, float]]
Shape = Callable[[float, float, float, float], str]


def number(value: float) -> str:
    return f"{value:.2f}".rstrip("0").rstrip(".")


def path(d: str, fill: str = "none", stroke: str = "none", width: float = 1, opacity: float = 1, extra: str = "") -> str:
    parts = [f'<path d="{d}" fill="{fill}"']
    if stroke != "none":
        parts.append(f'stroke="{stroke}" stroke-width="{number(width)}"')
    if opacity != 1:
        parts.append(f'opacity="{number(opacity)}"')
    if extra:
        parts.append(extra)
    return " ".join(parts) + "/>"


def line(name: str, stops: Stops) -> str:
    return f'<linearGradient id="{name}" x1="0" y1="0" x2="0" y2="1">{steps(stops)}</linearGradient>'


def spot(name: str, stops: Stops, x: float = 0.5, y: float = 0.5, radius: float = 0.5) -> str:
    return f'<radialGradient id="{name}" cx="{x}" cy="{y}" r="{radius}">{steps(stops)}</radialGradient>'


def steps(stops: Stops) -> str:
    return "".join(f'<stop offset="{at}" stop-color="{colour}"' + (f' stop-opacity="{alpha}"' if alpha != 1 else "") + "/>"
                   for at, colour, alpha in stops)


def moves(*parts: object) -> str:
    return "".join(part if isinstance(part, str) else number(float(part)) + " " for part in parts)  # type: ignore[arg-type]


def cut(x0: float, y0: float, x1: float, y1: float) -> str:
    """Two corners cut off."""
    c = 6.0
    return moves("M", x0 + c, y0, "L", x1, y0, "L", x1, y1 - c, "L", x1 - c, y1, "L", x0, y1, "L", x0, y0 + c, "Z")


def blade(x0: float, y0: float, x1: float, y1: float) -> str:
    """All corners cut off, two of them long."""
    long, short = 9.0, 2.0
    return moves("M", x0 + long, y0, "L", x1 - short, y0, "L", x1, y0 + long, "L", x1, y1 - short, "L", x1 - long, y1,
                 "L", x0 + short, y1, "L", x0, y1 - long, "L", x0, y0 + short, "Z")


def bone(x0: float, y0: float, x1: float, y1: float) -> str:
    """Knuckles at the corners, a little drawn in between them."""
    r, k = 7.5, 1.4
    e = CORNER
    return moves("M", x0 + e, y0 + k, "L", x1 - e, y0 + k, "Q", x1 - r, y0 + k, x1 - r, y0, "Q", x1, y0, x1, y0 + r,
                 "Q", x1 - k, y0 + r, x1 - k, y0 + e, "L", x1 - k, y1 - e, "Q", x1 - k, y1 - r, x1, y1 - r,
                 "Q", x1, y1, x1 - r, y1, "Q", x1 - r, y1 - k, x1 - e, y1 - k, "L", x0 + e, y1 - k,
                 "Q", x0 + r, y1 - k, x0 + r, y1, "Q", x0, y1, x0, y1 - r, "Q", x0 + k, y1 - r, x0 + k, y1 - e,
                 "L", x0 + k, y0 + e, "Q", x0 + k, y0 + r, x0, y0 + r, "Q", x0, y0, x0 + r, y0,
                 "Q", x0 + r, y0 + k, x0 + e, y0 + k, "Z")


@dataclass
class Faction:
    name: str
    shape: Shape
    # Of the caps' body, the middle, a well, a box, one in force, an empty one.
    body: Stops
    middle: Stops
    well: Stops
    box: Stops
    hot: Stops
    empty: Stops
    line: str
    edge: str
    lip: str
    lit: str
    accent: str
    # What a portrait's shade goes over to; its ground is MissionHudTheme's.
    ground_edge: str
    # Where the caps meet the bar's upper edge, from the picture's left and from the grid.
    left_foot: float
    right_foot: float
    period: float
    more: list[str] = field(default_factory=list)


MARINES = Faction(
    "marines", cut,
    body=[(0, "#4b5c67", 1), (0.1, "#2b3842", 1), (0.55, "#19222a", 1), (1, "#0c1116", 1)],
    middle=[(0, "#2a363f", 1), (0.12, "#18212a", 1), (1, "#0b1015", 1)],
    well=[(0, "#020406", 1), (1, "#0b151d", 1)],
    box=[(0, "#2c4657", 1), (0.5, "#1a2c39", 1), (1, "#12202a", 1)],
    hot=[(0, "#6b5220", 1), (1, "#33280f", 1)],
    empty=[(0, "#0a1015", 1), (1, "#0e161c", 1)],
    line="#5f8ba6", edge="#8fb4c8", lip="#4d6a7b", lit="#a5e2ff", accent="#ffbe46",
    ground_edge="#10202b", left_foot=170, right_foot=14, period=24,
    more=[spot("rivet", [(0, "#9fb4c0", 1), (0.5, "#4d5f6b", 1), (1, "#141b20", 1)], 0.35, 0.35, 0.7),
          spot("lamp", [(0, "#d8f6ff", 1), (0.35, "#5cc8f2", 1), (1, "#5cc8f2", 0)])])

PREDATORS = Faction(
    "predators", blade,
    body=[(0, "#8a5a34", 1), (0.09, "#4d2b18", 1), (0.5, "#27130b", 1), (1, "#120805", 1)],
    middle=[(0, "#321a10", 1), (1, "#0f0704", 1)],
    well=[(0, "#050201", 1), (1, "#1a0c07", 1)],
    box=[(0, "#5a3018", 1), (0.5, "#36190d", 1), (1, "#220f08", 1)],
    hot=[(0, "#8c2413", 1), (1, "#3f0d07", 1)],
    empty=[(0, "#0f0604", 1), (1, "#1a0c08", 1)],
    line="#b87843", edge="#e0ae78", lip="#6b4024", lit="#ffcf98", accent="#ff3c28",
    ground_edge="#28110a", left_foot=178, right_foot=16, period=24,
    more=[line("fang", [(0, "#e0b078", 1), (0.4, "#8d5a33", 1), (1, "#2b150b", 1)])])

ALIENS = Faction(
    "aliens", bone,
    body=[(0, "#5b6b50", 1), (0.1, "#2c3a2b", 1), (0.5, "#141d16", 1), (1, "#080c09", 1)],
    middle=[(0, "#1b261c", 1), (1, "#070b08", 1)],
    well=[(0, "#020402", 1), (1, "#0c1610", 1)],
    box=[(0, "#33502f", 1), (0.5, "#1d301f", 1), (1, "#111e14", 1)],
    hot=[(0, "#76802a", 1), (1, "#343a12", 1)],
    empty=[(0, "#080d09", 1), (1, "#0d150f", 1)],
    line="#7fa070", edge="#b6cf9c", lip="#3f5a3d", lit="#d4ffa8", accent="#e6f05a",
    ground_edge="#17291a", left_foot=176, right_foot=12, period=51,
    more=[line("bone", [(0, "#aebd95", 1), (0.3, "#5f7355", 1), (0.75, "#1f2b20", 1), (1, "#0a0f0b", 1)])])

FACTIONS = (MARINES, PREDATORS, ALIENS)


def document(width: float, height: float, defs: list[str], drawn: list[str]) -> str:
    size = f'viewBox="0 0 {number(width)} {number(height)}" width="{number(width)}" height="{number(height)}"'
    inside = "".join(definition + "\n" for definition in defs)
    return f'<svg xmlns="http://www.w3.org/2000/svg" {size}>\n<defs>\n{inside}</defs>\n' + "\n".join(drawn) + "\n</svg>\n"


# ---- boxes ----

def box(faction: Faction, fill: Stops, stroke: str, width: float, *, lip: str | None = None, shine: float = 0.0,
        inner: str | None = None, size: tuple[float, float] = (BOX, BOX)) -> str:
    x0, x1, y1 = PAD, PAD + size[0], PAD + size[1]
    drawn = []
    if lip is not None:
        drawn.append(path(faction.shape(x0 - 2.5, x0 - 2.5, x1 + 2.5, y1 + 2.5), BEHIND, lip, 1))
    drawn.append(path(faction.shape(x0, x0, x1, y1), "url(#fill)", stroke, width))
    if inner is not None:
        drawn.append(path(faction.shape(x0 + 2.5, x0 + 2.5, x1 - 2.5, y1 - 2.5), "none", inner, 0.8, 0.45))
    if shine:
        drawn.append(path(moves("M", x0 + CORNER, x0 + 1.8, "H", x1 - CORNER), "none", "#ffffff", 1, shine))
    return document(x1 + PAD, y1 + PAD, [line("fill", fill)], drawn)


def brighter(stops: Stops, factor: float) -> Stops:
    def mix(colour: str) -> str:
        return "#" + "".join(f"{min(255, round(int(colour[at:at + 2], 16) * factor)):02x}" for at in (1, 3, 5))
    return [(at, mix(colour), alpha) for at, colour, alpha in stops]


def tile(faction: Faction, stroke: str, width: float) -> str:
    """Round a portrait, and over its corners."""
    size = BOX + 2 * PAD
    x0, x1 = PAD, PAD + BOX
    inside = faction.shape(x0, x0, x1, x1)
    drawn = [path(faction.shape(x0 - 2.5, x0 - 2.5, x1 + 2.5, x1 + 2.5) + inside, BEHIND, faction.lip, 1, extra=HOLE),
             path(inside, "none", stroke, width),
             path(moves("M", x0 + CORNER, x0 + 1.8, "H", x1 - CORNER), "none", "#ffffff", 1, 0.25)]
    return document(size, size, [], drawn)


def shade(faction: Faction) -> str:
    """Over a whole portrait: light in the middle, dark towards the edges. The one picture that is stretched as it is."""
    stops: Stops = [(0, faction.ground_edge, 0), (0.45, faction.ground_edge, 0.12), (1, faction.ground_edge, 0.95)]
    return document(BOX, BOX, [spot("shade", stops, 0.5, 0.42, 0.72)], [path(moves("M0 0H", BOX, "V", BOX, "H0Z"), "url(#shade)")])


def boxes(f: Faction) -> dict[str, str]:
    pressed = brighter([(1 - at, colour, alpha) for at, colour, alpha in reversed(f.box)], 0.75)
    return {
        "box-plain": box(f, f.box, f.line, 1.2, lip=f.lip, shine=0.22),
        "box-hover": box(f, brighter(f.box, 1.5), f.lit, 1.6, lip=f.lip, shine=0.4),
        "box-press": box(f, pressed, f.lit, 1.6, lip=f.lip),
        "box-lit": box(f, f.hot, f.accent, 2, lip=f.lip, shine=0.22),
        "box-lit-hover": box(f, brighter(f.hot, 1.3), f.accent, 2.4, lip=f.lip, shine=0.4),
        "box-barred": box(f, brighter(f.box, 0.4), f.lip, 1, lip="#0a0d0e"),
        "box-empty": box(f, f.empty, f.lip, 0.7),
        "slot": box(f, f.well, f.line, 1.1, lip=f.lip),
        "well": box(f, f.well, "#000000", 0.5, lip=f.lip),
        "tab-plain": box(f, f.middle, f.line, 1.2, size=TAB),
        "tab-hover": box(f, brighter(f.box, 1.5), f.lit, 1.4, size=TAB),
        "tab-press": box(f, pressed, f.lit, 1.4, size=TAB),
        "tab-lit": box(f, f.hot, f.accent, 1.8, size=TAB),
        "hint": box(f, [(0, f.box[1][1], 0.96), (0.35, f.well[1][1], 0.96), (1, f.well[0][1], 0.96)], f.edge, 1.4, inner=f.line),
        "tile-plain": tile(f, f.line, 1.2),
        "tile-hover": tile(f, f.lit, 2),
        "tile-press": tile(f, f.accent, 2),
        "tile-shade": shade(f),
    }


# ---- the bar ----

def map_ring(f: Faction) -> list[str]:
    x0, y0, x1, y1 = MAP
    hole = f.shape(x0 + 1, y0 + 1, x1 - 1, y1 - 1)
    return [path(f.shape(x0 - 3, y0 - 3, x1 + 3, y1 + 3) + hole, BEHIND, f.lip, 1, extra=HOLE),
            path(hole, "none", f.line, 1.5)]


def inner_edge(f: Faction, foot: float, way: float, inset: float) -> tuple[float, list[str]]:
    """The cap's profile from its flat top down to the bar and along to the picture's end, `way` towards the middle;
    where the flat part ends and the moves from there."""
    t = RISE + inset
    if f is MARINES:
        return foot - way * 20, [moves("L", foot - way * inset, t, "V", HEIGHT)]
    if f is PREDATORS:
        return foot - way * 32, [moves("C", foot - way * 28, 14 + inset, foot - way * 20, 22 + inset, foot - way * inset, t + 4,
                                       "C", foot - way * (8 + inset), t + 40, foot - way * (12 + inset), t + 90, foot - way * (8 + inset), HEIGHT)]
    return foot - way * 64, [moves("C", foot - way * 34, 9 + inset, foot - way * 16, 15 + inset, foot - way * inset, t + 5,
                                   "C", foot + way * (8 - inset), t + 50, foot - way * (16 + inset), t + 100, foot - way * (4 + inset), HEIGHT)]


def cap(f: Faction, outer: float, foot: float, way: float, inset: float = 0.0) -> str:
    """The cap's outline from the picture's edge `outer` to its foot, open at the bottom."""
    start, rest = inner_edge(f, foot, way, inset)
    if f is MARINES:
        top = moves("M", outer, 10 + inset, "H", start)
    elif f is PREDATORS:
        length = start - outer
        top = moves("M", outer, 8 + inset, "C", outer + length * 0.4, 6 + inset, outer + length * 0.8, 10 + inset, start, inset)
    else:
        length = start - outer
        top = moves("M", outer, 6 + inset, "C", outer + length * 0.35, 13 + inset, outer + length * 0.62, 0 + inset, start, 6 + inset)
    return top + "".join(rest)


def caps(f: Faction, outer: float, foot: float, way: float) -> list[str]:
    drawn = [path(cap(f, outer, foot, way) + moves("H", outer) + "Z", "url(#body)", extra=HOLE if way > 0 else "")]
    groove = {"marines": "#0a0f13", "predators": "#170a05", "aliens": "#0a0f0b"}[f.name]
    if f is ALIENS:
        drawn.append(path(cap(f, outer, foot, way), "none", groove, 1.4))
        drawn.append(path(cap(f, outer, foot, way, 2), "none", f.edge, 1.3, 0.85))
    else:
        drawn.append(path(cap(f, outer, foot, way, 0.8), "none", f.edge, 1.4, 0.9))
        drawn.append(path(cap(f, outer, foot, way, 4), "none", groove, 1.6))
    return drawn


MARKS = ("M0 0V9M4 3L8 0M4 9L8 6", "M0 0L5 4L0 9M8 1V8", "M0 9V3L4 0M8 0V9M4 5H8", "M0 0H7M3 4V9M7 6L10 9", "M0 1L4 9M4 1L8 5M8 1V3")


def rib(x: float, top: float) -> list[str]:
    return [path(moves("M", x, top, "C", x + 5, top + 6, x + 4, top + 12, x - 1, top + 17), "none", "#0a0f0b", 3),
            path(moves("M", x + 2, top, "C", x + 7, top + 6, x + 6, top + 12, x + 1, top + 17), "none", "#71876a", 0.9, 0.7)]


def rivet(x: float) -> str:
    return f'<circle cx="{number(x)}" cy="21" r="3.1" fill="url(#rivet)"/>'


def with_hole(f: Faction, drawn: list[str]) -> list[str]:
    """The first path is the cap's body; the minimap's place is taken out of it."""
    x0, y0, x1, y1 = MAP
    body = drawn[0].replace('Z"', "Z" + f.shape(x0 + 1, y0 + 1, x1 - 1, y1 - 1) + '"', 1)
    return [body, *drawn[1:]]


def left(f: Faction) -> str:
    drawn = with_hole(f, caps(f, 0, f.left_foot, 1))
    if f is MARINES:
        drawn += [rivet(7), rivet(144)]
        drawn += [f'<circle cx="{24 + lamp * 11}" cy="21" r="5" fill="url(#lamp)" opacity="{1 if lamp < 3 else 0.25}"/>' for lamp in range(4)]
    elif f is PREDATORS:
        drawn += [f'<g transform="translate({16 + mark * 18} 18)">{path(d, "none", "#ff4a28", 1.6, 0.9)}</g>' for mark, d in enumerate(MARKS)]
    else:
        for index in range(9):
            drawn += rib(14 + index * 15, 15)
    drawn += map_ring(f)
    return document(LEFT_WIDTH, HEIGHT, [line("body", f.body), *f.more], drawn)


def right(f: Faction, grid: float) -> str:
    width = grid + BEFORE_GRID
    start = BEFORE_GRID
    drawn = caps(f, width, start - f.right_foot, -1)
    seam = width - RESOURCES_WIDTH
    if f is MARINES:
        drawn += [path(moves("M", 4 + mark * 12, RISE + 2, "h6l-4 5h-6Z"), "#d99a2b", opacity=0.75) for mark in range(9)]
        drawn += [path(moves("M", seam, 16, "V", HEIGHT), "none", "#0a0f13", 2), path(moves("M", seam + 1.6, 16, "V", HEIGHT), "none", "#475a66", 0.8)]
        drawn += [rivet(x) for x in (start + 14, seam - 9, seam + 11, width - 8)]
        drawn += [path(moves("M", start + 34 + slit * 7, 18.5, "h4v5h-4Z"), "#05080a") for slit in range(12)]
    elif f is PREDATORS:
        places = [start + 60 + mark * 18 for mark in range(5)] + [width - 60, width - 42, width - 24]
        drawn += [f'<g transform="translate({number(x)} 18)">{path(MARKS[(mark * 2 + 1) % 5], "none", "#c98a52", 1.4, 0.75)}</g>' for mark, x in enumerate(places)]
        drawn += [path(moves("M", seam, 17, "V", HEIGHT), "none", "#170a05", 2), path(moves("M", seam + 1.6, 17, "V", HEIGHT), "none", "#6b4024", 0.8)]
    else:
        count = int((width - start - 24) // 16)
        for index in range(count + 1):
            drawn += rib(start + 14 + index * 16, 15)
    return document(width, HEIGHT, [line("body", f.body), *f.more], drawn)


def middle(f: Faction) -> str:
    """Shapes that reach over the period's end are drawn at its start as well."""
    w = f.period
    top = RISE + (2 if f is ALIENS else 0)
    drawn = [path(moves("M", 0, top, "H", w, "V", HEIGHT, "H", 0, "Z"), "url(#middle)")]
    if f is MARINES:
        drawn += [path(moves("M", 0, RISE + 0.75, "H", w), "none", "#54707f", 1.5), path(moves("M", 0, RISE + 4, "H", w), "none", "#05080a", 1.5)]
    elif f is PREDATORS:
        t = RISE
        for x in (-w, 0.0, w):
            drawn.append(path(moves("M", x, t + 7, "C", x + 6, t - 1, x + 18, t - 5, x + 31, t - 7, "C", x + 25, t - 1, x + 24, t + 4, x + 25, t + 7, "Z"),
                              "url(#fang)", "#1a0b05", 0.9))
        drawn += [path(moves("M", 0, t + 7, "H", w), "none", "#120704", 2), path(moves("M", 0, t + 8.6, "H", w), "none", "#6b4024", 0.9)]
    else:
        t = RISE
        for x in (-w, 0.0, w):
            drawn += [path(moves("M", x + 24, t, "C", x + 44, t + 50, x - 2, t + 100, x + 38, HEIGHT), "none", "#22331f", 5, 0.55),
                      path(moves("M", x + 22.5, t, "C", x + 42, t + 50, x - 4, t + 100, x + 36, HEIGHT), "none", "#50694a", 0.8, 0.5)]
        for joint in range(-1, 4):
            x = joint * 17.0
            drawn += [path(moves("M", x, t - 5, "C", x + 4, t - 10, x + 12, t - 10, x + 17, t - 5, "C", x + 20, t, x + 19, t + 6, x + 15, t + 9,
                                 "C", x + 10, t + 12, x + 4, t + 11, x + 1, t + 7, "C", x - 3, t + 3, x - 2, t - 2, x, t - 5, "Z"), "url(#bone)", "#0a0f0b", 1),
                      path(moves("M", x + 3, t - 5, "C", x + 7, t - 7.5, x + 11, t - 7, x + 13, t - 5), "none", "#dcebc4", 1, 0.55)]
    return document(w, HEIGHT, [line("middle", f.middle), *f.more], drawn)


def files() -> dict[Path, str]:
    drawn: dict[Path, str] = {}
    for f in FACTIONS:
        parts = {**boxes(f), "left": left(f), "right": right(f, GRID), "right-shop": right(f, SHOP_GRID), "middle": middle(f)}
        drawn |= {RESOURCES / f.name / f"{name}.svg": text for name, text in parts.items()}
    return drawn


def main() -> int:
    drawn = files()
    if sys.argv[1:] == ["--check"]:
        stale = [target for target, text in drawn.items() if not target.is_file() or target.read_text() != text]
        for target in stale:
            print(f"not as drawn: {target.name} of {target.parent.name}")
        return 1 if stale else 0
    for target, text in drawn.items():
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())

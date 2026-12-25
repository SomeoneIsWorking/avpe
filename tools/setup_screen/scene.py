"""Behind and before the emblem: the sky, and the ground where the three stand."""

from __future__ import annotations

import math
import random

from setup_screen.shapes import SIGNS, Point, between, document, dot, line, lines, number, path, smooth, spot

SKY = (2560, 1080)
LAND = (2560, 560)


def sky() -> str:
    w, h = SKY
    chance = random.Random(7)
    defs = [
        line("sky", [(0, "#05080d", 1), (0.45, "#0a121a", 1), (0.78, "#14222b", 1), (1, "#1a2a30", 1)]),
        spot("blue", [(0, "#2f6f96", 0.42), (0.5, "#1d4a68", 0.18), (1, "#12303f", 0)], 330, 900, 900, True),
        spot("green", [(0, "#6fae3a", 0.30), (0.5, "#3a6a2c", 0.12), (1, "#1d3a1c", 0)], 1230, 980, 700, True),
        spot("red", [(0, "#e0562a", 0.50), (0.4, "#9c3218", 0.22), (1, "#3a120a", 0)], 2180, 960, 950, True),
        spot("lamp", [(0, "#ffc46a", 0.30), (0.35, "#c9782c", 0.13), (1, "#5a2c10", 0)], 877, 430, 760, True),
        line("calm", [(0, "#04070a", 0), (0.45, "#04070a", 0.0), (0.62, "#04070a", 0.62), (1, "#04070a", 0.5)], 0, 0, 1, 0),
    ]
    drawn = [f'<rect width="{w}" height="{h}" fill="url(#{i})"/>' for i in ("sky", "blue", "green", "red", "lamp")]
    for _ in range(520):
        x, y = chance.uniform(0, w), chance.uniform(0, h * 0.72)
        b = chance.uniform(0, 1)
        drawn.append(dot(x, y, 0.6 + b**6 * 1.5, chance.choice(("#dfeaff", "#ffffff", "#ffe6c4")), (0.12 + 0.6 * b**3) * (1 - y / h * 1.1)))
    # thin clouds
    for _ in range(26):
        x, y = chance.uniform(-100, w), chance.uniform(430, 800)
        l = chance.uniform(300, 900)
        t = chance.uniform(4, 16)
        drawn.append(
            path(
                f"M{number(x)} {number(y)}C{number(x + l * 0.3)} {number(y - t)} {number(x + l * 0.7)} {number(y - t)} {number(x + l)} {number(y)}C{number(x + l * 0.7)} {number(y + t * 0.5)} {number(x + l * 0.3)} {number(y + t * 0.5)} {number(x)} {number(y)}Z",
                chance.choice(("#5d88a0", "#8a6a58", "#6f8a78")),
                o=chance.uniform(0.03, 0.08),
            )
        )
    drawn.append(f'<rect width="{w}" height="{h}" fill="url(#calm)"/>')
    return document(w, h, defs, drawn)


def ridge(y0: float, amp: float, step: float, rough: float, seed: int) -> list[Point]:
    """A line of hills across the picture and a little beyond."""
    chance = random.Random(seed)
    p: list[Point] = []
    x, y = -20.0, y0
    while x < LAND[0] + 140:
        y += chance.uniform(-amp, amp) * rough + (y0 - y) * 0.22
        p.append((x, y))
        x += chance.uniform(step * 0.5, step * 1.5)
    return p


def haze(drawn: list[str], x: float, y: float, a: float, b: float, name: str) -> None:
    drawn.append(f'<ellipse cx="{x}" cy="{y}" rx="{a}" ry="{b}" fill="url(#{name})"/>')


def tower(drawn: list[str], x: float, top: float, wd: float, base: float) -> None:
    for k in (-1, 1):
        drawn.append(path(f"M{x + k * wd * 0.28} {top}L{x + k * wd * 0.5} {base}", stroke="#2c414d", w=5))
    drawn.append(path(f"M{x - wd * 0.28} {top}L{x - wd * 0.5} {base}", stroke="#8fb6c8", w=1.3, o=0.7))
    n = int((base - top) / 26)
    for i in range(n):
        y0 = top + i * 26
        y1 = y0 + 26
        a = wd * (0.28 + 0.22 * i / n)
        b = wd * (0.28 + 0.22 * (i + 1) / n)
        drawn.append(
            path(
                f"M{number(x - a)} {y0}L{number(x + b)} {y1}M{number(x + a)} {y0}L{number(x - b)} {y1}M{number(x - b)} {y1}H{number(x + b)}",
                stroke="#263944",
                w=2.4,
            )
        )


def block(drawn: list[str], x: float, y: float, a: float, b: float, c: float = 10, fill: str = "url(#wall)") -> None:
    """`a` wide, down to `b`, with its upper corners cut off by `c`."""
    drawn.append(path(f"M{x + c} {y}H{x + a - c}L{x + a} {y + c}V{b}H{x}V{y + c}Z", fill, "#070c0f", 2))
    drawn.append(path(f"M{x} {y + c + 2}L{x + c} {y + 1}H{x + a - c}", stroke="#a6c8d8", w=1.8, o=0.7))


def windows(drawn: list[str], chance: random.Random, x: float, y: float, n: int, m: int, dx: float, dy: float, s: tuple[int, int]) -> None:
    for i in range(n):
        for j in range(m):
            q = chance.random()
            if q > 0.3:
                colour, opacity = ("#bfeaff", 0.9) if q > 0.62 else ("#3c6c82", 0.6)
                place = f'x="{x + i * dx}" y="{y + j * dy}" width="{s[0]}" height="{s[1]}"'
                drawn.append(f'<rect {place} fill="{colour}" opacity="{opacity}"/>')


def colony(drawn: list[str], chance: random.Random) -> None:
    base = 440
    drawn.append('<g transform="translate(208 170) scale(.64)">')
    haze(drawn, 560, 300, 520, 240, "cool")
    for (x, y), q in (((432, 96), -70), ((432, 96), 95), ((792, 150), 52)):  # searchlights
        drawn.append(path(lines([(x - 4, y), (x + 4, y), (x + q + 42, y - 330), (x + q - 42, y - 330)]), "url(#beam)", o=0.42))
    tower(drawn, 432, 104, 60, base)
    block(drawn, 404, 84, 56, 112, 8)
    haze(drawn, 432, 94, 46, 30, "cool")
    drawn.append(dot(432, 96, 5, "#f2fcff"))
    block(drawn, 468, 248, 150, base, 12)
    windows(drawn, chance, 486, 274, 9, 6, 14, 18, (8, 4))
    block(drawn, 500, 214, 70, 250, 8, "url(#wall2)")
    drawn.append(path("M535 214V150M535 168H556M535 184H520", stroke="#4d6c7c", w=3))
    drawn.append(dot(535, 148, 3, "#ff5a3c"))
    haze(drawn, 535, 148, 14, 14, "ember")
    block(drawn, 628, 296, 132, base, 10, "url(#wall2)")
    windows(drawn, chance, 642, 318, 8, 5, 14, 18, (8, 4))
    # a dome and a dish
    drawn.append(path("M300 440V372A74 74 0 0 1 448 372V440Z", "url(#wall)", "#070c0f", 2))
    drawn.append(path("M301 372A74 74 0 0 1 400 304", stroke="#a6c8d8", w=2, o=0.7))
    for k in (330, 360, 390, 420):
        drawn.append(path(f"M{k} 440V{316 + abs(k - 374) * 0.55:.0f}", stroke="#0b1318", w=2.4, o=0.8))
    drawn.append(path("M300 392H448M300 414H448", stroke="#0b1318", w=2.4, o=0.8))
    windows(drawn, chance, 312, 398, 10, 1, 13, 13, (7, 5))
    tower(drawn, 792, 158, 54, base)
    block(drawn, 768, 140, 48, 166, 7)
    haze(drawn, 792, 152, 40, 26, "cool")
    drawn.append(dot(792, 152, 4.4, "#f2fcff"))
    drawn.append(path("M690 296V262", stroke="#3c5563", w=6))
    drawn.append(path("M652 226Q664 282 726 272Q700 262 684 250Q664 238 652 226Z", "url(#wall)", "#070c0f", 2))
    drawn.append(path("M652 226Q664 282 726 272", stroke="#a6c8d8", w=1.6, o=0.6))
    drawn.append(path("M686 250L716 226", stroke="#5b7c8d", w=2.4))
    drawn.append(dot(717, 225, 3.4, "#bfeaff"))
    # a walkway between the towers and tanks before it
    drawn.append(path("M448 330H770M448 342H770", stroke="#2f4550", w=4))
    drawn.append(path("M448 328H770", stroke="#8fb6c8", w=1.2, o=0.6))
    for k in range(13):
        drawn.append(path(f"M{452 + k * 25} 342L{464 + k * 25} 330L{477 + k * 25} 342", stroke="#263944", w=2.2))
    for x in (216, 252, 850, 884):
        drawn.append(f'<rect x="{x}" y="386" width="30" height="58" rx="7" fill="url(#wall)" stroke="#070c0f" stroke-width="2"/>')
        drawn.append(path(f"M{x + 2} 402H{x + 28}M{x + 2} 424H{x + 28}", stroke="#0b1318", w=2.4))
    for k in range(6):
        drawn.append(path(f"M{638 + k * 20} 418h10l-7 12h-10Z", "#d99a2b", o=0.8))
    drawn.append("</g>")


def spire(drawn: list[str], x: float, top: float, wd: float, lean: float, dark: bool) -> None:

    def at(t: float) -> tuple[float, float, float]:
        """The middle, `t` of the way down, and half the width there."""
        return x + lean * (1 - t) ** 1.6, top + (470 - top) * t, wd * (0.05 + 0.42 * t + 0.12 * math.sin(t * 9) * t)

    left: list[Point] = []
    right: list[Point] = []
    for i in range(9):
        t = i / 8
        cx, cy, k = at(t)
        left.append((cx - k, cy))
        right.append((cx + k * 1.05, cy + 4))
    drawn.append(path(between(left, right[::-1]), "url(#hive2)" if dark else "url(#hive)", "#050905", 2.4))
    drawn.append(path(smooth(left[:7], False), stroke="#cfe6a4", w=2, o=0.35 if dark else 0.75))
    for i in range(1, 17):
        t = i / 17
        cx, cy, k = at(t)
        drawn.append(
            path(
                f"M{number(cx - k * 0.92)} {number(cy)}Q{number(cx)} {number(cy + 8 + 10 * t)} {number(cx + k * 0.95)} {number(cy + 3)}",
                stroke="#0a120a",
                w=2.6,
                o=0.7,
            )
        )
        if not dark:
            drawn.append(
                path(
                    f"M{number(cx - k * 0.85)} {number(cy + 3)}Q{number(cx - k * 0.2)} {number(cy + 10 + 9 * t)} {number(cx + k * 0.2)} {number(cy + 9 + 8 * t)}",
                    stroke="#a9c784",
                    w=1,
                    o=0.16,
                )
            )


def hive(drawn: list[str]) -> None:
    drawn.append('<g transform="translate(372 170) scale(.64)">')
    haze(drawn, 1240, 330, 560, 300, "mistg")

    for place in (
        (1010, 250, 96, 20, True),
        (1420, 236, 110, -34, True),
        (1100, 196, 120, 34, False),
        (1330, 170, 130, -30, False),
        (1215, 110, 150, 14, False),
    ):
        spire(drawn, *place)
    # arches of resin between them
    for x0, x1, y, t in (
        (1000, 1110, 392, 8),
        (1110, 1220, 350, 11),
        (1215, 1335, 338, 12),
        (1335, 1440, 390, 9),
        (960, 1060, 420, 7),
        (1400, 1500, 424, 7),
    ):
        drawn.append(path(f"M{x0} {y + 50}Q{(x0 + x1) / 2} {y - 46} {x1} {y + 50}", stroke="#0a120a", w=t + 5))
        drawn.append(path(f"M{x0} {y + 50}Q{(x0 + x1) / 2} {y - 46} {x1} {y + 50}", stroke="#0f180e", w=t))
        drawn.append(path(f"M{x0} {y + 48}Q{(x0 + x1) / 2} {y - 50} {x1} {y + 48}", stroke="#a9c784", w=1.4, o=0.5))

    drawn.append("</g>")


def egg(drawn: list[str], x: float, y: float, s: float, opened: bool) -> None:
    if opened:
        haze(drawn, x, y - 46 * s, 46 * s, 50 * s, "egg")
    drawn.append(
        path(
            f"M{number(x - 20 * s)} {number(y)}C{number(x - 32 * s)} {number(y - 22 * s)} {number(x - 20 * s)} {number(y - 50 * s)} {number(x - 8 * s)} {number(y - 56 * s)}Q{number(x)} {number(y - 48 * s)} {number(x + 8 * s)} {number(y - 56 * s)}C{number(x + 20 * s)} {number(y - 50 * s)} {number(x + 32 * s)} {number(y - 22 * s)} {number(x + 20 * s)} {number(y)}Z",
            "url(#eggs)",
            "#060a06",
            1.6,
        )
    )
    if opened:
        drawn.append(
            path(
                f"M{number(x - 8 * s)} {number(y - 55 * s)}Q{number(x)} {number(y - 40 * s)} {number(x + 8 * s)} {number(y - 55 * s)}Q{number(x)} {number(y - 62 * s)} {number(x - 8 * s)} {number(y - 55 * s)}Z",
                "#dcff86",
            )
        )
    drawn.append(
        path(
            f"M{number(x - 14 * s)} {number(y - 6 * s)}C{number(x - 22 * s)} {number(y - 24 * s)} {number(x - 14 * s)} {number(y - 42 * s)} {number(x - 8 * s)} {number(y - 46 * s)}",
            stroke="#d3e8ae",
            w=1.6 * s,
            o=0.5,
        )
    )


def fang(drawn: list[str], x: float, b: float, hh: float, lean: float, dark: bool = False) -> None:
    t = 1 if lean > 0 else -1
    k = hh * 0.2
    outer = [(x - k * t, b), (x - k * 1.15 * t, b - hh * 0.4), (x - k * 0.5 * t + lean * 0.3, b - hh * 0.78), (x + lean, b - hh)]
    inner = [(x + lean, b - hh), (x + k * 0.25 * t + lean * 0.35, b - hh * 0.66), (x + k * 0.45 * t, b - hh * 0.34), (x + k * 0.9 * t, b)]
    drawn.append(path(between(outer, inner), "url(#bladeb)" if dark else "url(#blade)", "#120603", 2.4))
    drawn.append(path(smooth(outer, False), stroke="#ffd9a4", w=2, o=0.3 if dark else 0.75))
    middle = [(p[0] * 0.55 + q[0] * 0.45, p[1] * 0.5 + q[1] * 0.5) for p, q in zip(outer, inner[::-1], strict=True)]
    drawn.append(path(smooth(middle, False), stroke="#1c0b05", w=2.4, o=0.6))


def hunting_ground(drawn: list[str]) -> None:
    """A ring of great blades."""
    drawn.append('<g transform="translate(676 170) scale(.64)">')
    haze(drawn, 1960, 380, 620, 250, "ember")
    haze(drawn, 1960, 400, 330, 110, "ember")

    for x, hh, l in ((1770, 120, 26), (1880, 146, 22), (2040, 146, -22), (2150, 120, -26)):
        fang(drawn, x, 440, hh, l, True)
    for x, hh, l in ((1660, 150, 48), (1780, 210, 54), (2140, 210, -54), (2262, 150, -48), (1560, 96, 34), (2362, 96, -34)):
        fang(drawn, x, 452, hh, l)
    drawn.append(path("M1836 452L1862 372H2058L2084 452Z", "url(#bladeb)", "#120603", 2.4))
    drawn.append(path("M1862 373H2058", stroke="#ffd9a4", w=2, o=0.6))
    drawn.append(path("M1850 412H2070", stroke="#1c0b05", w=2.4, o=0.8))
    for k in range(7):
        for ww, cc, op in ((3.4, "#ff4a20", 0.3), (1.3, "#ffb27a", 1)):
            drawn.append(
                f'<g transform="translate({1880 + k * 25} 383) scale(2)">' + path(SIGNS[(k * 2 + 1) % 5], stroke=cc, w=ww, o=op, cap="round") + "</g>"
            )
    haze(drawn, 1960, 366, 120, 46, "ember")
    drawn.append("</g>")


def mountains(drawn: list[str]) -> None:
    w, h = LAND
    p = ridge(168, 60, 46, 0.55, 3)
    drawn.append(path(lines([*p, (w + 140, h), (-20, h)]), "url(#far)"))
    drawn.append(path(lines(p, False), stroke="#6d8f9c", w=1.2, o=0.35))
    haze(drawn, 700, 300, 900, 110, "mist")
    haze(drawn, 2100, 310, 800, 120, "mistr")
    haze(drawn, 1250, 320, 560, 110, "mistg")
    p = ridge(258, 46, 34, 0.6, 9)
    drawn.append(path(lines([*p, (w + 140, h), (-20, h)]), "url(#mid)"))
    drawn.append(path(lines(p, False), stroke="#56727c", w=1.1, o=0.3))


def foreground(drawn: list[str], chance: random.Random) -> None:
    w, h = LAND
    p = ridge(452, 12, 60, 0.8, 21)
    drawn.append(path(lines([*p, (w + 140, h), (-20, h)]), "url(#near)"))
    drawn.append(path(lines(p, False), stroke="#7d97a0", w=1.4, o=0.35))
    for x, y, s, opened in (
        (1032, 466, 0.42, True),
        (1066, 474, 0.55, True),
        (1112, 470, 0.4, False),
        (1158, 480, 0.62, True),
        (1204, 470, 0.42, True),
        (1246, 476, 0.52, False),
        (1290, 468, 0.4, True),
    ):
        egg(drawn, x, y, s, opened)
    for _ in range(150):
        left, top = chance.uniform(0, w), chance.uniform(468, h)
        l = chance.uniform(20, 120)
        drawn.append(
            path(
                f"M{number(left)} {number(top)}q{number(l * 0.5)} {number(chance.uniform(-5, 3))} {number(l)} {number(chance.uniform(-2, 2))}",
                stroke="#8aa3ab" if left < 950 else "#9ab37c" if left < 1540 else "#c98a5a",
                w=chance.uniform(0.8, 2),
                o=chance.uniform(0.04, 0.16),
            )
        )
    p = ridge(520, 10, 80, 0.8, 33)
    drawn.append(path(lines([*p, (w + 140, h), (-20, h)]), "#030506", o=0.85))


GRADIENTS = [
    line("far", [(0, "#1d3039", 1), (1, "#101a20", 1)]),
    line("mid", [(0, "#121d23", 1), (1, "#0a1014", 1)]),
    line("near", [(0, "#0b1215", 1), (0.5, "#06090b", 1), (1, "#030506", 1)]),
    line("wall", [(0, "#16242c", 1), (0.4, "#0b1318", 1), (1, "#060a0d", 1)], 0, 0, 0.6, 1),
    line("wall2", [(0, "#101b22", 1), (1, "#070b0e", 1)]),
    line("beam", [(0, "#bfeaff", 0.55), (1, "#bfeaff", 0)], 0, 1, 0, 0),
    line("hive", [(0, "#1a2817", 1), (0.5, "#0c140c", 1), (1, "#060906", 1)], 0, 0, 0.6, 1),
    line("hive2", [(0, "#182616", 1), (1, "#0a110a", 1)]),
    spot("egg", [(0, "#d2ff7a", 0.6), (0.3, "#86cc3e", 0.28), (1, "#2d6a1c", 0)]),
    spot("eggs", [(0, "#25351f", 1), (0.6, "#0f180e", 1), (1, "#060906", 1)], 0.35, 0.3, 0.8),
    line("blade", [(0, "#4a2513", 1), (0.4, "#1c0c06", 1), (1, "#080302", 1)], 0, 0, 0.5, 1),
    line("bladeb", [(0, "#32170c", 1), (1, "#0e0503", 1)]),
    spot("ember", [(0, "#ff8a4a", 0.8), (0.4, "#e0461c", 0.34), (1, "#a02408", 0)]),
    spot("cool", [(0, "#9fe0ff", 0.62), (0.4, "#4aa6d2", 0.27), (1, "#1e5f80", 0)]),
    spot("mist", [(0, "#a9c4cc", 0.20), (1, "#a9c4cc", 0)]),
    spot("mistg", [(0, "#a4d86a", 0.40), (0.45, "#86bc50", 0.17), (1, "#6aa03a", 0)]),
    spot("mistr", [(0, "#ff7a40", 0.34), (1, "#c0401a", 0)]),
]


def land() -> str:
    drawn: list[str] = []
    chance = random.Random(7)
    mountains(drawn)
    colony(drawn, chance)
    hive(drawn)
    hunting_ground(drawn)
    foreground(drawn, chance)
    return document(*LAND, GRADIENTS, drawn)

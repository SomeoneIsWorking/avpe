"""The emblem: a game disc whose thirds are made by the Marines, the Aliens and the Predators."""

from __future__ import annotations

import math

from setup_screen.shapes import SIGNS, Point, between, darker, document, dot, line, lines, number, path, smooth, spot

SIZE = 1200
C = SIZE / 2  # the middle, both ways
GAP = 9  # from a seam to what lies beside it


def point(r: float, a: float) -> Point:
    """`r` from the middle, `a` degrees from the right, clockwise."""
    a = math.radians(a)
    return C + r * math.cos(a), C + r * math.sin(a)


def ring(r0: float, r1: float, a0: float, a1: float, gap: float = 0) -> str:
    """A piece of a ring; `gap` is what is left free at both ends, the same at any radius."""
    g0 = math.degrees(gap / r0)
    g1 = math.degrees(gap / r1)
    big = 1 if a1 - a0 > 180 else 0
    p = [point(r1, a0 + g1), point(r1, a1 - g1), point(r0, a1 - g0), point(r0, a0 + g0)]
    q = [f"{number(x)} {number(y)}" for x, y in p]
    return f"M{q[0]}A{r1} {r1} 0 {big} 1 {q[1]}L{q[2]}A{r0} {r0} 0 {big} 0 {q[3]}Z"


def arc(r: float, a0: float, a1: float, gap: float = 0) -> str:
    g = math.degrees(gap / r)
    x, y = point(r, a0 + g)
    u, v = point(r, a1 - g)
    return f"M{number(x)} {number(y)}A{r} {r} 0 {1 if a1 - a0 > 180 else 0} 1 {number(u)} {number(v)}"


def ray(r0: float, r1: float, a: float, off: float = 0) -> str:
    x, y = point(r0, a)
    u, v = point(r1, a)
    n = math.radians(a + 90)
    dx, dy = off * math.cos(n), off * math.sin(n)
    return f"M{number(x + dx)} {number(y + dy)}L{number(u + dx)} {number(v + dy)}"


def gradients(state: str) -> list[str]:
    ax = (C - 420, C - 420, C + 420, C + 420)
    return [
        line("rim", [(0, "#c7d3da", 1), (0.3, "#5d6a73", 1), (0.62, "#20272d", 1), (1, "#4b565e", 1)], *ax, units=True),
        line("steel", [(0, "#8199a8", 1), (0.45, "#435561", 1), (1, "#1c262e", 1)], C - 430, C - 430, C + 40, C + 140, True),
        line("steel2", [(0, "#5f7685", 1), (0.5, "#2f3e49", 1), (1, "#151d24", 1)], C - 430, C - 330, C + 20, C + 120, True),
        line("bronze2", [(0, "#a3632f", 1), (0.5, "#5a2f18", 1), (1, "#210f07", 1)], C + 20, C - 400, C + 400, C + 230, True),
        line("bone", [(0, "#c5d3a6", 1), (0.4, "#6c8258", 1), (1, "#1f2c1d", 1)], C - 250, C + 150, C + 170, C + 500, True),
        line("resin", [(0, "#3c5238", 1), (0.6, "#182419", 1), (1, "#0a110b", 1)], C - 200, C + 100, C + 160, C + 480, True),
        spot("acid", [(0, "#d9ff7a", 1), (0.5, "#86d83c", 0.9), (1, "#1f5a18", 0.25)], C, C + 120, 360, True),
        spot(
            "hub",
            {
                "bad": [(0, "#ff9a80", 1), (0.5, "#f0331c", 0.9), (0.8, "#a81208", 0.45), (1, "#700a04", 0)],
                "start": [(0, "#ffffff", 1), (0.6, "#ffeab0", 1), (0.85, "#ffb43c", 0.7), (1, "#ff8a10", 0.2)],
            }.get(state, [(0, "#fff2c4", 1), (0.5, "#ffbe46", 0.85), (0.8, "#ff8a1e", 0.35), (1, "#ff7a10", 0)]),
            C,
            C,
            170,
            True,
        ),
        spot("riv", [(0, "#dfe9ef", 1), (0.5, "#6d808d", 1), (1, "#141b20", 1)], 0.35, 0.35, 0.7),
        line("lay", [(0, "#ffffff", 0.13), (0.45, "#ffffff", 0), (0.55, "#000000", 0), (1, "#000000", 0.5)], *ax, units=True),
    ]


def marines(drawn: list[str], lit: bool) -> None:
    """Plates, left and up."""
    a0, a1 = 150, 270
    drawn.append(path(ring(158, 474, a0, a1, GAP), "#0a0f13"))
    n = 5
    for i in range(n):
        b0 = a0 + (a1 - a0) / n * i
        b1 = b0 + (a1 - a0) / n
        ga = GAP if i == 0 else 2.5
        gb = GAP if i == n - 1 else 2.5
        r1 = 470 if i % 2 else 482
        drawn.append(path(ring(394, r1, b0 + math.degrees(ga / 440), b1 - math.degrees(gb / 440)), "url(#steel)"))
        drawn.append(path(arc(r1 - 2.5, b0 + math.degrees(ga / 440), b1 - math.degrees(gb / 440)), stroke="#d9e6ee", w=3, o=0.75 if i > 1 else 0.4))
        drawn.append(path(arc(396, b0 + math.degrees(ga / 440), b1 - math.degrees(gb / 440)), stroke="#05080a", w=4, o=0.7))
        drawn.append(path(ray(396, r1, b1 - math.degrees(gb / 440), -1.5), stroke="#cfdfe8", w=1.6, o=0.35))
        for q in (b0 + 3.6, b1 - 3.6):
            for r in (410, r1 - 15):
                drawn.append(dot(*point(r, q), 5.2, "#0c1216"))
                drawn.append(dot(*point(r, q), 4, "url(#riv)"))
        if i % 2:  # a sunk panel with slots
            drawn.append(path(ring(424, 446, b0 + 7, b1 - 7), "#10171c"))
            drawn.append(path(arc(424, b0 + 7, b1 - 7), stroke="#7f97a5", w=1.4, o=0.6))
            for k in range(6):
                q = b0 + 8.7 + k * (b1 - b0 - 17.4) / 5
                drawn.append(path(ray(427, 443, q), stroke="#435763", w=4))
        else:  # hazard stripes
            drawn.append(path(ring(434, 457, b0 + 7, b1 - 7), "#0d1317"))
            for k in range(5):
                q = b0 + 7.4 + k * 1.82
                drawn.append(path(lines([point(455.5, q), point(455.5, q + 0.95), point(435.5, q + 1.85), point(435.5, q + 0.9)]), "#e5a02c", o=0.92))
            drawn.append(path(arc(420, b0 + 7, b1 - 7), stroke="#0b1115", w=2.4))
            drawn.append(path(arc(418, b0 + 7, b1 - 7), stroke="#9db4c1", w=1, o=0.5))
    # the channel with its lights
    drawn.append(path(ring(316, 388, a0, a1, GAP + 3), "#070c10"))
    for k in range(44):
        q = a0 + 4 + k * (a1 - a0 - 8) / 43
        drawn.append(path(ray(326, 341, q), stroke="#29414f", w=2.4))
        drawn.append(path(ray(362, 378 if k % 4 else 384, q), stroke="#5b7c8d", w=1.5, o=0.8 if k % 4 == 0 else 0.45))
    for k in range(15):
        q = a0 + 8 + k * (a1 - a0 - 16) / 14
        on = lit and k not in (3, 4, 11)
        if on:
            drawn.append(dot(*point(352, q), 9, "#5cc8f2", 0.22))
        drawn.append(dot(*point(352, q), 3.6, "#bdeeff" if on else "#1f3440"))
    drawn.append(path(arc(388, a0, a1, GAP + 3), stroke="#7e97a5", w=1.6, o=0.7))
    drawn.append(path(arc(316, a0, a1, GAP + 3), stroke="#92abb9", w=2, o=0.55))
    # inner plates
    for i, (b0, b1) in enumerate(((150, 184), (184, 236), (236, 270))):
        ga = math.degrees((GAP if i == 0 else 2) / 235)
        gb = math.degrees((GAP if i == 2 else 2) / 235)
        c = math.degrees(16 / 235)
        r0, r1 = 172, 310
        p = (
            [point(r1, b0 + ga + c * 0.6)]
            + [point(r1, b0 + ga + c * 0.6 + (b1 - gb - b0 - ga - c * 1.2) * k / 12) for k in range(1, 13)]
            + [point(r1 - 18, b1 - gb)]
            + [point(r0 + 14, b1 - gb * 1.25)]
            + [point(r0, b1 - gb - c)]
            + [point(r0, b1 - gb - c - (b1 - gb - b0 - ga - 2 * c) * k / 12) for k in range(1, 13)]
            + [point(r0 + 14, b0 + ga * 1.25)]
            + [point(r1 - 18, b0 + ga)]
        )
        drawn.append(path(lines(p), "url(#steel2)", "#0a0f13", 2))
        drawn.append(path(arc(r1 - 2, b0 + ga + c * 0.7, b1 - gb - c * 0.7), stroke="#b8ccd8", w=2.2, o=0.6))
        m = (b0 + b1) / 2
        w = (b1 - b0) / 2 - 9
        drawn.append(path(ring(232, 284, m - w, m + w), "#0d1419", "#0a0f13", 2))
        drawn.append(path(arc(232, m - w, m + w), stroke="#8ba4b2", w=1.5, o=0.55))
        for k in range(4):
            drawn.append(path(arc(243 + k * 10, m - w + 1.4, m + w - 1.4), stroke="#33454f", w=4))
        if i == 1 and lit:
            drawn.append(path(arc(258, m - w + 1.4, m - 2), stroke="#5cc8f2", w=4.4, o=0.9))
        for q in (b0 + ga + 4.5, b1 - gb - 4.5):
            drawn.append(dot(*point(298, q), 4.6, "#0c1216"))
            drawn.append(dot(*point(298, q), 3.4, "url(#riv)"))
        drawn.append(path(arc(204, b0 + ga + 5, b1 - gb - 5), stroke="#0c1216", w=2.4))
        drawn.append(path(arc(202, b0 + ga + 5, b1 - gb - 5), stroke="#8aa2b0", w=1, o=0.45))


def predators(defs: list[str], drawn: list[str], lit: bool) -> None:
    """Blades, right and up."""
    a0, a1 = 270, 390
    drawn.append(path(ring(158, 468, a0, a1, GAP), "#120704"))
    n = 11
    step = (a1 - a0 - 3) / n
    for i in reversed(range(n)):
        b = a0 + 1.6 + i * step
        e = step
        out = (
            [point(400, b), point(440, b + e * 0.18), point(470, b + e * 0.62), point(507 if i % 2 else 494, b + e * 1.32)]
            if i < n - 1
            else [point(400, b), point(438, b + e * 0.16), point(462, b + e * 0.5), point(484, b + e * 0.88)]
        )
        back = (
            [point(462, b + e * 1.12), point(424, b + e * 1.02), point(396, b + e * 1.0)]
            if i < n - 1
            else [point(452, b + e * 0.95), point(424, b + e * 0.95), point(396, b + e * 0.93)]
        )
        shape = between(out, back)
        t = 1 - i / n * 0.55
        p, q = point(398, b + e * 0.5), point(500, b + e * 1.1)
        defs.append(
            line(
                f"bl{i}",
                [(0, darker("#3a1a0c", t), 1), (0.45, darker("#a4622f", t), 1), (0.8, darker("#e3a767", t), 1), (1, darker("#ffe3b8", t), 1)],
                p[0],
                p[1],
                q[0],
                q[1],
                True,
            )
        )
        drawn.append(path(shape, f"url(#bl{i})", "#140703", 2.6))
        drawn.append(path(smooth(out, False), stroke="#ffe0b0", w=2.4, o=0.85 * t))
        drawn.append(
            path(smooth([point(408, b + e * 0.45), point(436, b + e * 0.58), point(462, b + e * 0.95)], False), stroke="#2a1208", w=2.4, o=0.8)
        )
    drawn.append(path(ring(392, 404, a0, a1, GAP), "url(#bronze2)", "#1c0b05", 2))
    drawn.append(path(arc(402, a0, a1, GAP + 2), stroke="#f0bd84", w=1.8, o=0.65))
    # signs burning in the channel
    drawn.append(path(ring(318, 388, a0, a1, GAP + 3), "#0c0402"))
    for k in range(13):
        angle = a0 + 7.5 + k * (a1 - a0 - 15) / 12
        x, y = point(353, angle)
        place = f"translate({number(x)} {number(y)}) rotate({number(angle + 90)}) scale(4.1) translate(-4.2 -4.5)"
        glow = [("#ff4a20", 3.4, 0.28), ("#ffb27a", 1.35, 1)] if lit else [("#43190d", 1.35, 1)]
        for colour, width, opacity in glow:
            drawn.append(f'<g transform="{place}">' + path(SIGNS[(k * 3 + 1) % 5], stroke=colour, w=width, o=opacity, cap="round") + "</g>")
    drawn.append(path(arc(320, a0, a1, GAP + 3), stroke="#d89a5e", w=2, o=0.55))
    drawn.append(path(arc(387, a0, a1, GAP + 3), stroke="#8a5029", w=2, o=0.8))
    # talons sweeping round the hub
    for i in (3, 2, 1, 0):
        b = a0 + 3 + i * 24.5
        e = (1, 1, 1, 0.8)[i]
        top = [point(174, b + e * 0), point(216, b + e * 3), point(260, b + e * 13), point(292, b + e * 29), point(313, b + e * 52)]
        low = [point(313, b + e * 52), point(272, b + e * 37), point(232, b + e * 29), point(196, b + e * 27), point(168, b + e * 31)]
        shape = between(top, low)
        p, q = point(180, b + e * 12), point(306, b + e * 44)
        defs.append(line(f"ta{i}", [(0, "#2a1108", 1), (0.4, "#8f5227", 1), (0.8, "#dc9d5c", 1), (1, "#ffe6bf", 1)], p[0], p[1], q[0], q[1], True))
        drawn.append(path(shape, f"url(#ta{i})", "#140703", 3))
        drawn.append(path(smooth(top, False), stroke="#ffe0b0", w=2.6, o=0.8 - 0.12 * i))
        drawn.append(
            path(
                smooth([point(186, b + e * 10), point(222, b + e * 12), point(256, b + e * 21), point(284, b + e * 34)], False),
                stroke="#241007",
                w=2.6,
                o=0.75,
            )
        )
        drawn.append(
            path(smooth([point(184, b + e * 11.6), point(219, b + e * 13.8), point(252, b + e * 22.4)], False), stroke="#f0b878", w=1.2, o=0.5)
        )
        for k in range(3):
            drawn.append(path(ray(186 + k * 3, 199 + k * 4, b + e * (17 + k * 4)), stroke="#241007", w=3, o=0.8, cap="round"))


def aliens(defs: list[str], drawn: list[str], lit: bool) -> None:
    """Spine and ribs, below."""
    a0, a1 = 30, 150
    drawn.append(path(ring(158, 470, a0, a1, GAP), "#050a06"))
    if lit:
        drawn.append(path(ring(196, 398, a0, a1, GAP + 6), "url(#acid)", o=0.62))
    n = 17
    for i in range(n):
        m = a0 + 5.4 + i * (a1 - a0 - 10.8) / (n - 1)
        lean = (m - 90) * 0.09
        p = [point(404, m - 1.5), point(350, m - 2.4 + lean * 0.5), point(296, m - 3 + lean), point(238, m - 3.6 + lean), point(190, m - 2.6)]
        q = [point(190, m + 2.8), point(238, m + 2.6 + lean), point(296, m + 1.7 + lean), point(350, m + 1.5 + lean * 0.5), point(404, m + 1.9)]
        drawn.append(path(between(p, q), "url(#resin)", "#040805", 2))
        drawn.append(
            path(
                smooth(
                    [
                        point(398, m - 0.9),
                        point(350, m - 1.7 + lean * 0.5),
                        point(296, m - 2.2 + lean),
                        point(238, m - 2.6 + lean),
                        point(196, m - 1.6),
                    ],
                    False,
                ),
                stroke="#9fbd83",
                w=2,
                o=0.62,
            )
        )
        for r in (384, 356, 328, 300, 272, 244):
            drawn.append(
                path(
                    smooth(
                        [
                            point(r, m - 1.4 + lean * (404 - r) / 160),
                            point(r - 7, m - 0.2 + lean * (404 - r) / 160),
                            point(r, m + 1.2 + lean * (404 - r) / 160),
                        ],
                        False,
                    ),
                    stroke="#0a130b",
                    w=2.4,
                    o=0.7,
                )
            )
    # the spine along the edge
    n = 19
    for i in range(n):
        m = a0 + 3.3 + i * (a1 - a0 - 6.6) / (n - 1)
        h = 3.7
        big = i % 2 == 0
        p = [
            point(404, m - h * 0.72),
            point(436, m - h * 0.95),
            point(466, m - h * 0.8),
            point(488 if big else 478, m - h * 0.1),
            point(466, m + h * 0.8),
            point(436, m + h * 0.95),
            point(404, m + h * 0.72),
            point(396, m),
        ]
        t = 0.42 + 0.58 * i / (n - 1)
        u, v = point(446, m + h * 0.45)
        defs.append(
            spot(
                f"bo{i}",
                [(0, darker("#d9e6b8", t), 1), (0.35, darker("#8fa674", t), 1), (0.75, darker("#3e5237", t), 1), (1, darker("#172114", t), 1)],
                u,
                v,
                46,
                True,
            )
        )
        drawn.append(path(smooth(p), f"url(#bo{i})", "#050905", 3))
        # ridges across it, a groove along it
        for r_, w_ in ((416, 0.62), (432, 0.74), (448, 0.72)):
            drawn.append(path(smooth([point(r_, m - h * w_), point(r_ + 7, m), point(r_, m + h * w_)], False), stroke="#0c140b", w=2.6, o=0.65))
            drawn.append(
                path(
                    smooth([point(r_ + 3, m - h * w_ * 0.9), point(r_ + 10, m), point(r_ + 3, m + h * w_ * 0.9)], False),
                    stroke="#e4f0c4",
                    w=1.1,
                    o=0.3 * t,
                )
            )
        drawn.append(
            path(
                smooth([point(462, m - h * 0.35), point(484 if big else 474, m - h * 0.08), point(462, m + h * 0.3)], False),
                stroke="#e9f5cc",
                w=1.6,
                o=0.45 * t,
            )
        )
    # a ribbed hose round the hub
    drawn.append(path(ring(166, 206, a0, a1, GAP), "#0a120b"))
    n = 30
    for i in range(n):
        m = a0 + 4 + i * (a1 - a0 - 8) / (n - 1)
        drawn.append(path(ray(171, 202, m), stroke="#0a110a", w=11, cap="round"))
        drawn.append(path(ray(172, 201, m), stroke="url(#bone)", w=7.4, cap="round"))


def seams(drawn: list[str], state: str) -> None:
    """The light between the thirds, and the shine of a disc over them."""
    seam = ("#ff2a18", "#ff4a30", "#ffd0c4") if state == "bad" else ("#ff9a2a", "#ffc862", "#fff3cf")
    for a in (30, 150, 270):
        if state != "gone":
            drawn.append(path(ray(150, 480, a), stroke=seam[0], w=26 if state == "start" else 15, o=0.22))
            drawn.append(path(ray(150, 476, a), stroke=seam[1], w=9 if state == "start" else 5.5, o=0.85))
            drawn.append(path(ray(150, 470, a), stroke=seam[2], w=3.4 if state == "start" else 1.8))
        else:
            drawn.append(path(ray(150, 474, a), stroke="#000", w=9))
    for middle, share in ((222, 1), (42, 0.6)):
        for q, w, c_, op in (
            (-9, 5, "#7fd8ff", 0.10),
            (-5, 6, "#ffffff", 0.10),
            (0, 4, "#ffffff", 0.15),
            (3, 5, "#ffe9a8", 0.12),
            (8, 5, "#ff9a7a", 0.09),
            (12, 3, "#c9a0ff", 0.07),
        ):
            drawn.append(
                path(
                    lines([point(160, middle + q), point(484, middle + q), point(484, middle + q + w), point(160, middle + q + w)]), c_, o=op * share
                )
            )
    drawn.append(path(ring(158, 484, 0, 180) + ring(158, 484, 180, 360), "url(#lay)"))


def hub(drawn: list[str], state: str) -> None:
    """As a disc has it."""
    lit = state != "gone"
    drawn.append(dot(C, C, 160, "#06090b"))
    drawn.append(f'<circle cx="{C}" cy="{C}" r="151" fill="none" stroke="url(#rim)" stroke-width="15"/>')
    drawn.append(f'<circle cx="{C}" cy="{C}" r="143" fill="none" stroke="#05080a" stroke-width="3"/>')
    for k in range(60):
        drawn.append(path(ray(147, 155, k * 6 + 3), stroke="#0a0f13", w=2.2, o=0.7))
    drawn.append(dot(C, C, 140, "#0d1317"))
    if lit:
        drawn.append(dot(C, C, 140, "url(#hub)"))
    for r, w, op in ((128, 1.2, 0.35), (112, 1.2, 0.3), (97, 5, 0.5)):
        drawn.append(
            f'<circle cx="{C}" cy="{C}" r="{r}" fill="none" stroke="{("#ffc4b8" if state == "bad" else "#ffe9b8") if lit else "#44515a"}" stroke-width="{w}" opacity="{op}"/>'
        )
    # three marks, one for each
    for a in (90, 210, 330):
        drawn.append(
            path(
                smooth([point(134, a - 5), point(110, a - 2), point(88, a + 7), point(104, a + 7), point(122, a + 5), point(134, a + 5)]),
                "#0a0d0f" if lit else "#1d262c",
            )
        )
    drawn.append(dot(C, C, 72, "#040607"))
    drawn.append(f'<circle cx="{C}" cy="{C}" r="72" fill="none" stroke="url(#rim)" stroke-width="7"/>')


def disc(state: str) -> str:
    """`state` is on, bad (the file is refused), gone (no longer where it was) or start."""
    defs = gradients(state)
    drawn = [dot(C, C, 486, "#05080a")]
    marines(drawn, state != "gone")
    predators(defs, drawn, state != "gone")
    aliens(defs, drawn, state != "gone")
    seams(drawn, state)
    hub(drawn, state)
    return document(SIZE, SIZE, defs, drawn)

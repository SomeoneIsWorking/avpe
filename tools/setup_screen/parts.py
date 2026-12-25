"""The buttons and the well, on one sheet for a screen of twice the usual sharpness, and the light of the start."""

from __future__ import annotations

from setup_screen.shapes import document, line, path, spot

N = 96  # one piece, in the sheet's pixels; the screen uses half


def cut(a: float, b: float, c: float) -> str:
    """A square from `a` to `b`, two of its corners cut off."""
    return f"M{a + c} {a}H{b}V{b - c}L{b - c} {b}H{a}V{a + c}Z"


def sheet() -> str:
    """Upper row the pieces, lower row the same with the focus ring."""
    defs = [
        line("go", [(0, "#ffdb8a", 1), (0.08, "#ffc65a", 1), (0.55, "#f2a52c", 1), (1, "#cf7f16", 1)]),
        line("goh", [(0, "#fff0c4", 1), (0.08, "#ffd982", 1), (0.55, "#ffbe4a", 1), (1, "#e8982a", 1)]),
        line("gop", [(0, "#b86c10", 1), (0.5, "#d08a20", 1), (1, "#d9942a", 1)]),
        line("ln", [(0, "#24343f", 0.80), (1, "#0f181e", 0.80)]),
        line("lnh", [(0, "#3b5566", 0.92), (1, "#1b2a34", 0.92)]),
        line("lnp", [(0, "#101a20", 0.95), (1, "#1b2a34", 0.95)]),
        line("well", [(0, "#04080b", 0.86), (1, "#0a1218", 0.86)]),
    ]
    drawn: list[str] = []

    def piece(i: int, j: int, fill: str, edge: str, ring: bool, shine: float) -> None:
        drawn.append(f'<g transform="translate({i * N} {j * N})">')
        if ring:
            drawn.append(path(cut(2, 94, 24), stroke="#ffffff", w=4))
        drawn.append(path(cut(9, 87, 20), "#030506", o=0.8))
        drawn.append(path(cut(11, 85, 19), fill, edge, 2))
        if shine:
            drawn.append(path("M32 14.6H82", stroke="#ffffff", w=2, o=shine))
        drawn.append("</g>")

    for j, ring in enumerate((False, True)):
        piece(0, j, "url(#go)", "#ffe6ac", ring, 0.75)
        piece(1, j, "url(#goh)", "#fff6dc", ring, 0.9)
        piece(2, j, "url(#gop)", "#ffcf74", ring, 0)
        piece(3, j, "url(#ln)", "#6f94a8", ring, 0.12)
        piece(4, j, "url(#lnh)", "#b4d4e4", ring, 0.25)
        piece(5, j, "url(#lnp)", "#6f94a8", ring, 0)
    piece(6, 0, "url(#well)", "#3f5868", False, 0)
    return document(N * 7, N * 2, defs, drawn)


def flare() -> str:
    """The light the disc gives when the game starts."""
    defs = [
        spot("a", [(0, "#ffe2a0", 0.85), (0.3, "#ffb040", 0.42), (0.6, "#e06a1a", 0.14), (1, "#a03a08", 0)]),
        spot("b", [(0, "#ffffff", 0.9), (0.2, "#ffd88a", 0.4), (1, "#ffb040", 0)]),
    ]
    drawn = ['<circle cx="600" cy="600" r="600" fill="url(#a)"/>']
    for angle in (30, 150, 270):
        drawn.append(f'<g transform="rotate({angle} 600 600)"><ellipse cx="900" cy="600" rx="300" ry="26" fill="url(#b)"/></g>')
    return document(1200, 1200, defs, drawn)

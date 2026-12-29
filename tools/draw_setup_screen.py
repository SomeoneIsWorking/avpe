#!/usr/bin/env python3
"""Draw the pictures of the setup screen, which asks for the game's disc, into the program's resources.

    python3 tools/draw_setup_screen.py [--check]

    disc, disc-bad, disc-gone, disc-start  the emblem while a disc is asked for, when a file is refused, when the disc
                    is no longer where it was, and when the game starts
    sky, land       behind and before the emblem
    parts           the buttons and the well, whose places on the sheet setup.rcss has
    flare           the light round the disc at the start

The program rasterizes them for its window when the screen opens; setup.rml and setup.rcss beside them are written by
hand. With --check nothing is written; the exit code tells whether the files are what this script draws.
"""

from __future__ import annotations

import sys
from pathlib import Path

from setup_screen.disc import disc
from setup_screen.parts import flare, sheet
from setup_screen.scene import land, sky

RESOURCES = Path(__file__).resolve().parents[1] / "thirdparty/pcsx2/bin/resources/avpe/setup"


def files() -> dict[Path, str]:
    emblems = {f"disc-{state}": disc(state) for state in ("bad", "gone", "start")}
    drawn = {"disc": disc("on"), **emblems, "sky": sky(), "land": land(), "parts": sheet(), "flare": flare()}
    return {RESOURCES / f"{name}.svg": text for name, text in drawn.items()}


def main() -> int:
    drawn = files()
    if sys.argv[1:] == ["--check"]:
        stale = [target for target, text in drawn.items() if not target.is_file() or target.read_text() != text]
        for target in stale:
            print(f"not as drawn: {target.name}")
        return 1 if stale else 0
    RESOURCES.mkdir(parents=True, exist_ok=True)
    for target, text in drawn.items():
        target.write_text(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())

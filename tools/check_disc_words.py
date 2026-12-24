#!/usr/bin/env python3
"""Name every text on the user's disc that speaks of a console, its cards or buttons and has no PC wording.

    uv run --frozen python tools/check_disc_words.py

Needs the disc of `.env`, so it runs on a developer's machine only. Exits 1 when a text is left.
"""

from __future__ import annotations

import sys
from pathlib import Path

from avpe.cli import load_env
from avpe.disc_words import without_wording
from avpe.launch import NATIVE_ASSET_DIR
from avpe.native_assets import provision_native_assets

WORDINGS = Path(__file__).resolve().parents[1] / "thirdparty/pcsx2/pcsx2/AVPE/NativeTbdText.cpp"


def main() -> int:
    left = without_wording(provision_native_assets(Path(load_env()["AVPE_CHD"]), NATIVE_ASSET_DIR), WORDINGS)
    for text in left:
        print(f"no PC wording: {text.decode('latin-1')!r}")
    return 1 if left else 0


if __name__ == "__main__":
    sys.exit(main())

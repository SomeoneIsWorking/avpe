#!/usr/bin/env python3
"""Keep the list of graphics pipelines the program builds before the game needs them.

    uv run --frozen python tools/known_pipelines.py <log>... [--anew]

A run writes each combination it had to build to its log. Those are added to the list, the ones seen in most logs first.
`--anew` drops the old list: after a change to the core's selectors, or to leave out what is no longer drawn. Then play with
an empty list first, all three factions, menus and fights, with light and mist on and off and in both looks.
"""

from __future__ import annotations

import argparse
import re
from collections import Counter
from pathlib import Path

LIST = Path(__file__).resolve().parents[1] / "thirdparty/pcsx2/bin/resources/avpe/known-pipelines.txt"
HEAD = "# Shader and state combinations AVP:E draws with, by the core's PipelineSelector. Written by tools/known_pipelines.py.\n"
COMBINATION = re.compile(r"\[avpe-pipelines\] (?:not prepared|built beside the game): ([0-9a-f]{64})\b")
LAYOUT = re.compile(r"\[avpe-pipelines(?::warn)?\] .*\blayout ([0-9a-f]{16})\b")


def read_list(text: str) -> tuple[str | None, list[str]]:
    """The layout and the combinations of a list."""
    lines = [line for line in text.splitlines() if line and not line.startswith("#")]
    layout = next((line.split()[1] for line in lines if line.startswith("layout ")), None)
    return layout, [line for line in lines if not line.startswith("layout ")]


def add(text: str, logs: list[str]) -> str:
    """The list with what the logs have to add."""
    layout, known = read_list(text)
    layouts = {found for log in logs for found in LAYOUT.findall(log)} | ({layout} if layout else set())
    if len(layouts) != 1:
        raise ValueError(f"the logs and the list are from one layout only, these are from {sorted(layouts) or 'none that is named'}")
    seen = Counter(combination for log in logs for combination in dict.fromkeys(COMBINATION.findall(log)))
    new = [combination for combination, _ in seen.most_common() if combination not in known]
    return HEAD + f"layout {layouts.pop()}\n" + "".join(f"{combination}\n" for combination in known + new)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("logs", nargs="+", type=Path)
    parser.add_argument("--anew", action="store_true")
    arguments = parser.parse_args()
    old = "" if arguments.anew or not LIST.exists() else LIST.read_text()
    new = add(old, [log.read_text(errors="replace") for log in arguments.logs])
    LIST.write_text(new)
    print(f"{len(read_list(new)[1])} combinations, {len(read_list(new)[1]) - len(read_list(old)[1])} of them new")


if __name__ == "__main__":
    main()

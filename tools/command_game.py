#!/usr/bin/env python3
"""Give the running product commands and wait for what it reports (docs/re/control-channel.md).

    uv run --frozen python tools/command_game.py <run folder> <what> [name=value ...]

The run is one of tools/play_product.py, whose folder holds the product's `control.json`. What there is:

    state                              what the game shows, as JSON
    go level=M1 [profile=Test]         from the start or the menus into this level, past film, briefing and intro
    wait screen=menu [saves.saved=1]   until the state says all of this
    picture FILE.png                   the finished picture, as the window shows it
    quit                               ends the game as closing its window does
    disc FILE.chd                      gives the setup window this file, as one dropped on it; ends when the game starts or
                                       the file is refused, with the reason (a program under Wine knows FILE as Z:\\...)

    profile name=Test     level name=MT1     go-on past=film|demo|briefing|intro|over
    pause                 item name=Pause_Option (or its CRC, from the state)              back
    point x=0.5 y=0.4     where the mouse would be, 0 to 1 of the picture; only the game hears of it
    button name=primary|secondary do=click|press|release [selection=toggle|type]
    order name=Attack     one of the bar's orders; the next click gives its place
    group number=1 do=recall|assign|add
    save                  load               select units=army|screen|none
    camera at=base|battle (or x=1 y=2)       setting setting="Frames a second" choice=1
    record on=1|0         keeps the last 12 seconds of picture and sound; `recorded` in the state is how many there are
    clip file=/FILE.avi   writes them, and says how much it is
    report do=open|write|leave-out|save|cancel|close [words=...]
                          the player's report of a problem; `report` in the state has its stage. The words go through the window's keys

A command that the game does not take now is refused with the reason, and nothing is sent twice.
"""

from __future__ import annotations

import argparse
import json
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from collections.abc import Callable
from pathlib import Path
from typing import Any

State = dict[str, Any]
# The longest wait before something is wrong; what is waited for is always a state.
PATIENCE = 180.0


class RefusedError(RuntimeError):
    """The game does not take the command now."""


class Game:
    def __init__(self, folder: Path) -> None:
        self.file = folder / "control.json"
        self.port = 0
        self.key = ""

    def _open(self, patience: float) -> None:
        deadline = time.monotonic() + patience
        while not self.file.is_file():
            if time.monotonic() > deadline:
                raise RuntimeError(f"the product did not write {self.file}")
            time.sleep(0.1)
        told = json.loads(self.file.read_text())
        self.port, self.key = told["port"], told["key"]

    def _send(self, method: str, path: str, fields: dict[str, str] | None = None) -> bytes:
        if not self.port:
            self._open(30)
        body = None if fields is None else urllib.parse.urlencode(fields).encode()
        request = urllib.request.Request(f"http://127.0.0.1:{self.port}/{path}", data=body, method=method, headers={"X-AVPE-Key": self.key})
        try:
            with urllib.request.urlopen(request, timeout=15) as response:
                return response.read()
        except urllib.error.HTTPError as error:
            answer = error.read()
            if error.code == 409:
                raise RefusedError(json.loads(answer)["refused"]) from error
            raise RuntimeError(f"{path}: HTTP {error.code}") from error

    def state(self) -> State:
        return json.loads(self._send("GET", "state").decode(errors="replace"))

    def picture(self) -> bytes:
        return self._send("GET", "picture")

    def command(self, what: str, /, **fields: object) -> dict[str, Any]:
        return json.loads(self._send("POST", what, {field: str(value) for field, value in fields.items()}))

    def until(self, is_meant: Callable[[State], bool], what: str, patience: float = PATIENCE) -> State:
        deadline = time.monotonic() + patience
        while not is_meant(state := self.state()):
            if time.monotonic() > deadline:
                raise RuntimeError(f"not {what} after {patience:.0f} s; the state: {json.dumps(state)}")
            time.sleep(0.1)
        return state

    def disc(self, file: str) -> State:
        """To the setup window, once it is open. A disc that it takes starts the game."""
        self.until(lambda now: now["screen"] == "setup", "at the setup window", 30)
        self.command("disc", file=file)
        state = self.until(lambda now: now["screen"] != "setup" or now["disc_refused"], "past the setup window")
        if state["screen"] == "setup":
            raise RefusedError(state["disc_refused"])
        return state

    def go(self, level: str, profile: str = "Test", patience: float = PATIENCE) -> State:
        """Into the level, each command given once the game says that it takes it."""
        opened = False
        refusal = ""
        deadline = time.monotonic() + patience
        while True:
            state = self.state()
            screen = state["screen"]
            if screen == "setup":
                raise RuntimeError(f"the setup window asks for the disc. {state['disc_refused']}")
            if screen == "mission" and state["level"] == level:
                return state
            if time.monotonic() > deadline:
                raise RuntimeError(f"not in {level} after {patience:.0f} s; refused: {refusal or 'nothing'}; the state: {json.dumps(state)}")
            try:
                if screen in ("film", "briefing", "intro") or (screen == "over" and not opened):
                    self.command("go-on", past=screen)
                elif screen in ("menu", "demo") and state["profile"] != profile:
                    self.command("profile", name=profile)
                    self.until(lambda now: now["profile"] == profile, f"with the profile {profile}", 30)
                elif screen in ("menu", "demo", "mission") and not opened:
                    self.command("level", name=level)
                    opened = True
            except RefusedError as error:
                # A briefing, an intro and a film take nothing in their first moments.
                refusal = str(error)
            time.sleep(0.1)


def value_at(state: State, path: str) -> str:
    value: Any = state
    for part in path.split("."):
        value = value[part]
    return str(value).lower() if isinstance(value, bool) else str(value)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("folder", type=Path)
    parser.add_argument("what")
    parser.add_argument("given", nargs="*")
    args = parser.parse_args()
    game = Game(args.folder)
    try:
        if args.what == "picture":
            Path(args.given[0]).write_bytes(game.picture())
            return 0
        if args.what == "disc":
            print(json.dumps(game.disc(args.given[0]), indent=1, ensure_ascii=False))
            return 0
        given = dict(part.split("=", 1) for part in args.given)
        if args.what == "state":
            state = game.state()
        elif args.what == "go":
            state = game.go(**given)
        elif args.what == "wait":
            state = game.until(lambda now: all(value_at(now, path) == value for path, value in given.items()), " ".join(args.given))
        else:
            if answer := game.command(args.what, **given):
                print(json.dumps(answer))
            return 0
        print(json.dumps(state, indent=1, ensure_ascii=False))
    except (RuntimeError, OSError) as error:
        print(f"command_game: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())

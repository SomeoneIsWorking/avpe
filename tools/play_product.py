#!/usr/bin/env python3
"""Play the real product hidden and silent, with real key and mouse events, taking pictures.

    uv run --frozen python tools/play_product.py <run folder> [--size 1280x720] [--seconds 600] [--fresh]

The product starts as `run.sh` starts it, inside a headless Gamescope, with its own data folder
`<run folder>/data` (kept between runs unless --fresh) and no sound device. It reads steps from the
FIFO `<run folder>/steps`, one a line, and answers each in `<run folder>/steps.log`:

    wait <seconds>          key <name>...            hold <name> <seconds>     type <text>
    move <x> <y>            click <x> <y> [1-5]      double <x> <y>
    drag <x0> <y0> <x1> <y1> [button]                down <button> / up <button>
    keydown <name> / keyup <name>                    shot <name>               quit

Keys are X names (Return, Escape, F11, alt+Return, w); x and y run from 0 to 1 over the screen.
Pictures are written to `<run folder>/<name>.png`. The run ends by itself after --seconds.
"""

from __future__ import annotations

import argparse
import os
import select
import shutil
import signal
import subprocess
import sys
import time
from pathlib import Path

from avpe.cli import load_env
from avpe.launch import NATIVE_ASSET_DIR, build_argv, build_environment
from avpe.native_assets import manifest_sha256, provision_native_assets
from avpe.pcsx2_config import ensure_product_config, ini_path, load_ini, save_ini


SILENT = {"SDL_AUDIODRIVER": "dummy", "PULSE_SERVER": "/nonexistent", "PIPEWIRE_REMOTE": "/nonexistent"}


def silence(data_dir: Path, bios_dir: Path) -> None:
    """The product's own first-run settings, without a sound device."""
    ensure_product_config(data_dir, bios_dir)
    path = ini_path(data_dir)
    sections = load_ini(path)
    sections.setdefault("SPU2/Output", {}).update({"Backend": "Null", "OutputMuted": "True"})
    save_ini(path, sections)


class Player:
    def __init__(self, folder: Path, size: tuple[int, int]) -> None:
        self.folder = folder
        self.size = size

    def _xdotool(self, *arguments: object) -> None:
        subprocess.run(["xdotool", *(str(argument) for argument in arguments)], check=True)

    def _move(self, x: str, y: str) -> None:
        self._xdotool("mousemove", round(float(x) * (self.size[0] - 1)), round(float(y) * (self.size[1] - 1)))
        time.sleep(0.15)

    def _press(self, button: str) -> None:
        self._xdotool("mousedown", button)
        time.sleep(0.08)
        self._xdotool("mouseup", button)

    def _shot(self, name: str) -> None:
        path = self.folder / f"{name}.png"
        path.unlink(missing_ok=True)
        subprocess.run(["gamescopectl", "screenshot", str(path)], check=True, stdout=subprocess.DEVNULL)
        deadline = time.monotonic() + 10
        while not (path.is_file() and path.stat().st_size):
            if time.monotonic() > deadline:
                raise RuntimeError("Gamescope wrote no picture")
            time.sleep(0.1)

    def step(self, line: str) -> bool:
        """Run one step; False ends the run."""
        name, *rest = line.split()
        match name:
            case "quit":
                return False
            case "wait":
                time.sleep(float(rest[0]))
            case "key":
                for key in rest:
                    self._xdotool("keydown", key)
                    time.sleep(0.08)
                    self._xdotool("keyup", key)
                    time.sleep(0.08)
            case "hold":
                self._xdotool("keydown", rest[0])
                time.sleep(float(rest[1]))
                self._xdotool("keyup", rest[0])
            case "keydown" | "keyup":
                self._xdotool(name, rest[0])
            case "type":
                self._xdotool("type", "--delay", 120, line.split(maxsplit=1)[1])
            case "move":
                self._move(rest[0], rest[1])
            case "click":
                self._move(rest[0], rest[1])
                self._press(rest[2] if len(rest) > 2 else "1")
            case "double":
                self._move(rest[0], rest[1])
                self._press("1")
                time.sleep(0.08)
                self._press("1")
            case "down" | "up":
                self._xdotool(f"mouse{name}", rest[0])
            case "drag":
                button = rest[4] if len(rest) > 4 else "1"
                self._move(rest[0], rest[1])
                self._xdotool("mousedown", button)
                for part in range(1, 11):
                    x, y = (float(rest[i]) + (float(rest[i + 2]) - float(rest[i])) * part / 10 for i in (0, 1))
                    self._move(str(x), str(y))
                self._xdotool("mouseup", button)
            case "shot":
                self._shot(rest[0])
            case _:
                raise RuntimeError(f"unknown step: {line}")
        return True


def play(folder: Path, size: tuple[int, int], seconds: float) -> int:
    """Runs inside Gamescope: start the product, then follow the FIFO."""
    configured = load_env()
    chd, bios = configured["AVPE_CHD"], Path(configured["AVPE_BIOS_DIR"])
    data_dir = folder / "data"
    silence(data_dir, bios)
    assets = provision_native_assets(Path(chd), NATIVE_ASSET_DIR)
    argv = build_argv(chd, data_dir)
    argv[argv.index("-logfile") + 1] = str(folder / "emulog.txt")
    environment = {**build_environment(os.environ, assets, manifest_sha256(assets)), **SILENT, "QT_QPA_PLATFORM": "xcb"}
    deadline = time.monotonic() + seconds
    player = Player(folder, size)
    fifo = os.open(folder / "steps", os.O_RDWR | os.O_NONBLOCK)
    with (folder / "product.log").open("w") as output, (folder / "steps.log").open("w", buffering=1) as answers:
        product = subprocess.Popen(argv, env=environment, stdout=output, stderr=subprocess.STDOUT)
        answers.write("started\n")
        pending = b""
        going = True
        while going and product.poll() is None and time.monotonic() < deadline:
            if select.select([fifo], [], [], 0.5)[0]:
                pending += os.read(fifo, 65536)
            while going and b"\n" in pending and product.poll() is None and time.monotonic() < deadline:
                line, pending = pending.split(b"\n", 1)
                text = line.decode().strip()
                if not text:
                    continue
                try:
                    going = player.step(text)
                    answers.write(f"ok {text}\n")
                except (RuntimeError, OSError, ValueError, IndexError, subprocess.CalledProcessError) as error:
                    answers.write(f"FAILED {text}: {error}\n")
        if product.poll() is None:
            product.terminate()
            try:
                product.wait(timeout=20)
            except subprocess.TimeoutExpired:
                product.kill()
                product.wait()
                answers.write("the product did not close in 20 s\n")
        answers.write(f"ended, exit {product.returncode}\n")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--size", default="1280x720")
    parser.add_argument("--seconds", type=float, default=600)
    parser.add_argument("--fresh", action="store_true", help="forget the last run's settings and saves")
    parser.add_argument("--inside", action="store_true", help=argparse.SUPPRESS)
    args = parser.parse_args()
    folder = args.folder.resolve()
    width, height = (int(part) for part in args.size.split("x"))
    if args.inside:
        return play(folder, (width, height), args.seconds)

    missing = [tool for tool in ("gamescope", "gamescopectl", "xdotool") if shutil.which(tool) is None]
    if missing:
        print(f"play_product: missing {', '.join(missing)}", file=sys.stderr)
        return 1
    folder.mkdir(parents=True, exist_ok=True)
    if args.fresh and (folder / "data").exists():
        shutil.rmtree(folder / "data")
    (folder / "steps").unlink(missing_ok=True)
    os.mkfifo(folder / "steps")
    environment = {key: value for key, value in os.environ.items() if key not in ("DISPLAY", "WAYLAND_DISPLAY")}
    command = [
        "gamescope", "--backend", "headless", "-W", str(width), "-H", str(height), "-w", str(width), "-h", str(height),
        "-r", "60", "--", sys.executable, __file__, str(folder), "--size", args.size, "--seconds", str(args.seconds), "--inside",
    ]
    with (folder / "gamescope.log").open("w") as output:
        gamescope = subprocess.Popen(
            command, env={**environment, **SILENT}, stdout=output, stderr=subprocess.STDOUT, start_new_session=True
        )
        try:
            return gamescope.wait(timeout=args.seconds + 60)
        except (subprocess.TimeoutExpired, KeyboardInterrupt):
            os.killpg(gamescope.pid, signal.SIGTERM)
            gamescope.wait()
            return 1


if __name__ == "__main__":
    sys.exit(main())

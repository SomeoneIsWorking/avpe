#!/usr/bin/env python3
"""Run the real product hidden and silent, for commands, pictures and single inputs.

    uv run --frozen python tools/play_product.py <run folder> [--size 1280x720] [--seconds 600] [--fresh]

The product starts as `run.sh` starts it, inside a headless Gamescope, with its own data folder
`<run folder>/data` (kept between runs unless --fresh) and no sound device. It takes commands as
`<run folder>/control.json` says: `tools/command_game.py` opens levels and menus, saves, loads, takes pictures
and waits for what the game reports.

Real keys, mouse and controller are for an input test, which sends the one input it is about on a screen that a
command opened, and for an agent that plays live. They go into the FIFO `<run folder>/input`, one a line; there is no way to wait
in it. Each is answered in `<run folder>/input.log` with the seconds since the start, as in `<run folder>/emulog.txt`:

    key <name>              type <text>              keydown <name> / keyup <name>
    move <x> <y>            click <x> <y> [1-5]      double <x> <y>
    drag <x0> <y0> <x1> <y1> [button]                down <button> / up <button>
    pad <button>            stick <x> <y>            shot <name>               quit

Keys are X names (Return, Escape, F11, alt+Return, w); x and y run from 0 to 1 over the screen. A stick stays where it is
put, and 0 0 lets it go. `shot` is the whole screen as `<run folder>/<name>.png`, for the windows before the game; the
game's own picture is a command. The run ends by itself after --seconds. A folder takes one run at a time.

With --program FILE that program is started instead, a package for one, with nothing prepared: no commands, no files
named, no settings, and an empty home for its data in `<run folder>/home` the first time. A Windows program (.exe)
runs under Wine, on a desktop as large as the screen; its own folders are in that home, and its user has a Polish letter in
the name, as some players have.

With --bios FILE the game runs on that console's BIOS instead of the port's own console ROM.

With --record-sound what would be heard is written to `<run folder>/sound.raw` (still no sound device): 32-bit
float stereo, 48 kHz.

With --pad the product also has a controller that nothing else on the machine sees (virtual_pad.c).
Its buttons are south, east, west, north, back, start, l3, r3, lb, rb, up, down, left and right; joined
with + they are pressed together. The left stick runs from -1 to 1.

The system's file window never opens: the product draws its own, and has no bus to ask by. With --portal ANSWER it asks a
stand-in instead, on a bus of its own (stand_in_portal.py: a file, dismiss, refuse or none); what it was asked is in
`<run folder>/portal.log`.
"""

from __future__ import annotations

import argparse
import fcntl
import os
import select
import shutil
import signal
import subprocess
import sys
import time
from pathlib import Path
from typing import TextIO

from avpe.cli import load_env
from avpe.launch import AVPE_BIN, build_argv
from avpe.pcsx2_config import ini_path, load_ini, save_ini


SILENT = {"SDL_AUDIODRIVER": "dummy", "PULSE_SERVER": "/nonexistent", "PIPEWIRE_REMOTE": "/nonexistent",
          "ALSA_CONFIG_PATH": "/dev/null"}
# The desktop's file window, asked for over the session's bus, would open on the user's own screen.
HIDDEN = {"DBUS_SESSION_BUS_ADDRESS": "disabled:", "AVPE_OWN_FILE_WINDOW": "1"}
# The user's own controllers must not play along; the id is virtual_pad.c's.
VIRTUAL_PAD_ID = "0x1209/0x4156"
ONLY_VIRTUAL_PAD = {"SDL_GAMECONTROLLER_IGNORE_DEVICES_EXCEPT": VIRTUAL_PAD_ID}
PAD_KINDS = ("Xbox360", "XboxOne", "PS3", "PS4", "PS5", "SwitchPro")


def silence(data_dir: Path, record: bool) -> None:
    """The product's own first-run settings, without a sound device."""
    subprocess.run([str(AVPE_BIN), "-datapath", str(data_dir), "--test-config"], check=True,
                   env={**os.environ, "QT_QPA_PLATFORM": "offscreen"})
    path = ini_path(data_dir)
    sections = load_ini(path)
    sections.setdefault("SPU2/Output", {}).update(
        {"Backend": "SDL", "OutputMuted": "False"} if record else {"Backend": "Null", "OutputMuted": "True"})
    # When a load begins and ends, and each read that still goes through the emulated drive.
    sections.setdefault("Logging", {})["EnableTimestamps"] = "true"
    sections.setdefault("EmuCore", {})["CdvdVerboseReads"] = "true"
    save_ini(path, sections)


# In the order of SDL_GAMEPAD_BUTTON_*; None is the guide button.
PAD_BUTTONS = ("south", "east", "west", "north", "back", None, "start", "l3", "r3", "lb", "rb", "up", "down", "left", "right")


def build_virtual_pad(folder: Path) -> Path:
    """Compile the controller against the SDL the product runs with."""
    library = folder / "virtual_pad.so"
    deps = Path(__file__).resolve().parents[1] / "build" / "deps"
    subprocess.run(
        ["cc", "-shared", "-fPIC", "-O1", f"-I{deps / 'include'}", "-o", str(library),
         str(Path(__file__).with_name("virtual_pad.c")), "-ldl"],
        check=True,
    )
    return library


class Player:
    def __init__(self, folder: Path, size: tuple[int, int]) -> None:
        self.folder = folder
        self.pad_state = folder / "virtual_pad.txt"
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

    def _pad(self, buttons: str = "", x: float = 0, y: float = 0) -> None:
        mask = sum(1 << PAD_BUTTONS.index(button) for button in buttons.split("+") if button)
        fresh = self.pad_state.with_suffix(".new")
        fresh.write_text(f"{mask:x} {round(x * 32767)} {round(y * 32767)}\n")
        fresh.replace(self.pad_state)

    def release_pad(self) -> None:
        self._pad()

    def _shot(self, name: str) -> None:
        path = self.folder / f"{name}.png"
        path.unlink(missing_ok=True)
        subprocess.run(["gamescopectl", "screenshot", str(path)], check=True, stdout=subprocess.DEVNULL)
        deadline = time.monotonic() + 10
        while not (path.is_file() and path.stat().st_size):
            if time.monotonic() > deadline:
                raise RuntimeError("Gamescope wrote no picture")
            time.sleep(0.1)

    def send(self, line: str) -> bool:
        """One input; False ends the run."""
        name, *rest = line.split()
        match name:
            case "quit":
                return False
            case "key":
                self._xdotool("keydown", rest[0])
                time.sleep(0.08)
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
            case "pad":
                self._pad(rest[0])
                time.sleep(0.12)
                self._pad()
            case "stick":
                self._pad(x=float(rest[0]), y=float(rest[1]))
            case "shot":
                self._shot(rest[0])
            case _:
                raise RuntimeError(f"unknown input: {line}")
        return True


def wine_environment(home: Path, sound: Path | None) -> dict[str, str]:
    """A Wine that touches nothing outside `home` and has no sound device; what would be heard can go to a file."""
    silent = "mscoree,mshtml,winemenubuilder.exe,winepulse.drv,wineoss.drv" + ("" if sound else ",winealsa.drv")
    if sound is not None:
        (home / "asound.conf").write_text(f"""pcm.avpe {{ type file slave.pcm {{ type null }} file "{sound}" format raw }}
pcm.!default {{ type plug slave {{ pcm avpe format FLOAT_LE rate 48000 channels 2 }} }}
ctl.!default {{ type hw card 0 }}
""")
    environment = {"WINEPREFIX": str(home / "wine"), "WINEDEBUG": os.environ.get("WINEDEBUG", "-all"), "USER": "Łukasz", "LOGNAME": "Łukasz", "LC_ALL": "C.UTF-8",
                   # Nothing to install, no menu entries, no sound device.
                   "WINEDLLOVERRIDES": f"{silent}=;" + os.environ.get("WINEDLLOVERRIDES", "")}
    subprocess.run(["wineboot", "--init"], env={**os.environ, "HOME": str(home), **environment}, check=True)
    # Wine links a new user's folders to those of HOME.
    if links := [path for path in (home / "wine/drive_c/users").rglob("*") if path.is_symlink() and not path.resolve().is_relative_to(home)]:
        raise RuntimeError(f"{links[0]} leads out of the Wine folder")
    return environment


def prepare(folder: Path, size: tuple[int, int], program: Path | None, bios: Path | None, sound: bool) -> tuple[list[str], dict[str, str]]:
    """What to start, and its environment."""
    if program is not None:
        home = folder / "home"
        home.mkdir(exist_ok=True)
        environment = {**os.environ, "HOME": str(home), "XDG_DATA_HOME": str(home), "XDG_CONFIG_HOME": str(home / "config"),
                       "XDG_CACHE_HOME": str(home / "cache")}
        if program.suffix == ".exe":
            desktop = f"/desktop=avpe,{size[0]}x{size[1]}"
            return ["wine", "explorer", desktop, str(program)], environment | wine_environment(home, folder / "sound.raw" if sound else None)
        return [str(program)], environment
    configured = load_env()
    disc = configured["AVPE_CHD"]
    data_dir = folder / "data"
    silence(data_dir, sound)
    argv = build_argv(disc, bios, data_dir)
    argv[argv.index("-logfile") + 1] = str(folder / "emulog.txt")
    argv.append(f"--control={folder / 'control.json'}")
    return argv, dict(os.environ)


def play(folder: Path, size: tuple[int, int], seconds: float, pad: str | None, sound: bool, program: Path | None, bios: Path | None,
         portal: str | None = None) -> int:
    """Runs inside Gamescope: start the product, then follow the FIFO."""
    argv, environment = prepare(folder, size, program, bios, sound)
    environment |= {**SILENT, **ONLY_VIRTUAL_PAD, "QT_QPA_PLATFORM": "xcb"}
    if sound and "WINEPREFIX" in environment:
        environment["ALSA_CONFIG_PATH"] = str(folder / "home" / "asound.conf")
    elif sound:
        # SDL's "disk" driver writes a file where a device would play.
        environment |= {"SDL_AUDIO_DRIVER": "disk", "SDL_AUDIODRIVER": "disk",
                        "SDL_AUDIO_DISK_OUTPUT_FILE": str(folder / "sound.raw")}
    if portal:
        del environment["AVPE_OWN_FILE_WINDOW"]
        argv = ["/usr/bin/python3", str(Path(__file__).with_name("stand_in_portal.py")), portal, str(folder / "portal.log"), "--", *argv]
    deadline = time.monotonic() + seconds
    player = Player(folder, size)
    if pad:
        player.release_pad()
        environment |= {"LD_PRELOAD": str(build_virtual_pad(folder)), "AVPE_VIRTUAL_PAD": str(player.pad_state),
                        "SDL_GAMECONTROLLERTYPE": f"{VIRTUAL_PAD_ID}={pad}"}
    fifo = os.open(folder / "input", os.O_RDWR | os.O_NONBLOCK)
    with (folder / "product.log").open("w") as output, (folder / "input.log").open("w", buffering=1) as answers:
        product = subprocess.Popen(argv, env=environment, stdout=output, stderr=subprocess.STDOUT)
        started = time.monotonic()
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
                    begun = time.monotonic() - started
                    going = player.send(text)
                    answers.write(f"ok {text} @{begun:.2f}\n")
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
    if program is not None and program.suffix == ".exe":
        subprocess.run(["wineserver", "-k"], env=environment, check=False)
    return 0


def take_lock(lock: TextIO, patience: float = 30) -> bool:
    """Whether the folder is this run's; one that is just closing gets some time for it."""
    deadline = time.monotonic() + patience
    while True:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            return True
        except BlockingIOError:
            if time.monotonic() >= deadline:
                return False
            time.sleep(0.2)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--size", default="1280x720")
    parser.add_argument("--seconds", type=float, default=600)
    parser.add_argument("--fresh", action="store_true", help="forget the last run's settings and saves")
    parser.add_argument("--pad", nargs="?", const="Xbox360", choices=PAD_KINDS, help="give the product a virtual controller, of this kind")
    parser.add_argument("--record-sound", action="store_true", help="write what would be heard to a file")
    parser.add_argument("--program", type=Path, help="start this instead of the build of this checkout")
    parser.add_argument("--bios", type=Path, help="run on this console's BIOS, to compare with")
    parser.add_argument("--portal", metavar="ANSWER", help="a stand-in for the desktop's file window, which answers this")
    parser.add_argument("--inside", action="store_true", help=argparse.SUPPRESS)
    args = parser.parse_args()
    folder = args.folder.resolve()
    width, height = (int(part) for part in args.size.split("x"))
    if args.inside:
        return play(folder, (width, height), args.seconds, args.pad, args.record_sound, args.program, args.bios, args.portal)

    missing = [tool for tool in ("gamescope", "gamescopectl", "xdotool") if shutil.which(tool) is None]
    if missing:
        print(f"play_product: missing {', '.join(missing)}", file=sys.stderr)
        return 1
    folder.mkdir(parents=True, exist_ok=True)
    # Two runs would share the saves, the settings and the shader cache, and only the later one would get the input.
    # Gamescope inherits the lock, so it is held until all of the run is gone.
    lock = (folder / "lock").open("w")
    if not take_lock(lock):
        print(f"play_product: another run still uses {folder}; send it quit", file=sys.stderr)
        return 1
    if args.fresh:
        for kept in ("data", "home"):
            shutil.rmtree(folder / kept, ignore_errors=True)
    (folder / "input").unlink(missing_ok=True)
    (folder / "control.json").unlink(missing_ok=True)
    os.mkfifo(folder / "input")
    environment = {key: value for key, value in os.environ.items() if key not in ("DISPLAY", "WAYLAND_DISPLAY")}
    command = [
        "gamescope", "--backend", "headless", "-W", str(width), "-H", str(height), "-w", str(width), "-h", str(height),
        "-r", "60", "--", sys.executable, __file__, str(folder), "--size", args.size, "--seconds", str(args.seconds), "--inside",
        *(["--pad", args.pad] if args.pad else []), *(["--record-sound"] if args.record_sound else []),
        *(["--program", str(args.program.resolve())] if args.program else []),
        *(["--bios", str(args.bios.resolve())] if args.bios else []),
        *(["--portal", args.portal] if args.portal else []),
    ]
    with (folder / "gamescope.log").open("w") as output:
        gamescope = subprocess.Popen(
            command, env={**environment, **SILENT, **HIDDEN}, stdout=output, stderr=subprocess.STDOUT, start_new_session=True,
            pass_fds=(lock.fileno(),),
        )
        try:
            return gamescope.wait(timeout=args.seconds + 60)
        except (subprocess.TimeoutExpired, KeyboardInterrupt):
            os.killpg(gamescope.pid, signal.SIGTERM)
            gamescope.wait()
            return 1


if __name__ == "__main__":
    sys.exit(main())

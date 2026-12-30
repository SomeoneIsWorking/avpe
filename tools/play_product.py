#!/usr/bin/env python3
"""Run the real product hidden and silent, for commands and pictures.

    uv run --frozen python tools/play_product.py <run folder> [--size 1280x720] [--seconds 600] [--fresh]

The product starts as `run.sh` starts it, inside a headless Gamescope, with its own data folder
`<run folder>/data` (kept between runs unless --fresh) and no sound device. It takes commands as
`<run folder>/control.json` says: `tools/command_game.py` opens levels and menus, saves, loads, takes pictures
and waits for what the game reports, and ends the run with `quit`. Nothing here presses a key or a button or moves a pointer.
The run ends by itself after --seconds. A folder takes one run at a time.

With --program FILE that program is started instead, a package for one, with nothing prepared: no commands (but with
--commands, which gives it `<run folder>/data` as its data folder too), no files named, no settings, and an empty home for its data in `<run folder>/home` the first time. A Windows program (.exe)
runs under Wine, on a desktop as large as the screen; its own folders are in that home, and its user has a Polish letter in
the name, as some players have. `hidden_run.py film` takes the pictures of such a run.

With --bios FILE the game runs on that console's BIOS instead of the port's own console ROM.

With --record-sound what would be heard is written to `<run folder>/sound.raw` (still no sound device): 32-bit
float stereo, 48 kHz.
"""

from __future__ import annotations

import argparse
import fcntl
import os
import shutil
import signal
import subprocess
import sys
import time
from pathlib import Path, PureWindowsPath
from typing import TextIO

from avpe.cli import load_env
from avpe.launch import AVPE_BIN, build_argv
from avpe.pcsx2_config import ini_path, load_ini, save_ini


SILENT = {"SDL_AUDIODRIVER": "dummy", "PULSE_SERVER": "/nonexistent", "PIPEWIRE_REMOTE": "/nonexistent",
          "ALSA_CONFIG_PATH": "/dev/null"}
# The desktop's file window, asked for over the session's bus, would open on the user's own screen.
HIDDEN = {"DBUS_SESSION_BUS_ADDRESS": "disabled:", "AVPE_OWN_FILE_WINDOW": "1"}
# The user's own controllers must not play along: SDL sees only the one of this id, which there is not.
NO_PAD = {"SDL_GAMECONTROLLER_IGNORE_DEVICES_EXCEPT": "0x0000/0x0000"}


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


def prepare(folder: Path, size: tuple[int, int], program: Path | None, bios: Path | None, sound: bool, commands: bool) -> tuple[list[str], dict[str, str]]:
    """What to start, and its environment."""
    if program is not None:
        home = folder / "home"
        home.mkdir(exist_ok=True)
        environment = {**os.environ, "HOME": str(home), "XDG_DATA_HOME": str(home), "XDG_CONFIG_HOME": str(home / "config"),
                       "XDG_CACHE_HOME": str(home / "cache")}
        named = [str(folder / "data"), str(folder / "control.json")]
        if program.suffix == ".exe":
            named = [str(PureWindowsPath("Z:" + name)) for name in named]
        start = [str(program), *(["-datapath", named[0], f"--control={named[1]}"] if commands else [])]
        if program.suffix == ".exe":
            desktop = f"/desktop=avpe,{size[0]}x{size[1]}"
            return ["wine", "explorer", desktop, *start], environment | wine_environment(home, folder / "sound.raw" if sound else None)
        return start, environment
    configured = load_env()
    disc = configured["AVPE_CHD"]
    data_dir = folder / "data"
    silence(data_dir, sound)
    argv = build_argv(disc, bios, data_dir)
    argv[argv.index("-logfile") + 1] = str(folder / "emulog.txt")
    argv.append(f"--control={folder / 'control.json'}")
    return argv, dict(os.environ)


def play(folder: Path, size: tuple[int, int], seconds: float, sound: bool, program: Path | None, bios: Path | None, commands: bool) -> int:
    """Runs inside Gamescope: start the product and wait for its end."""
    argv, environment = prepare(folder, size, program, bios, sound, commands)
    environment |= {**SILENT, **NO_PAD, "QT_QPA_PLATFORM": "xcb"}
    if sound and "WINEPREFIX" in environment:
        environment["ALSA_CONFIG_PATH"] = str(folder / "home" / "asound.conf")
    elif sound:
        # SDL's "disk" driver writes a file where a device would play.
        environment |= {"SDL_AUDIO_DRIVER": "disk", "SDL_AUDIODRIVER": "disk",
                        "SDL_AUDIO_DISK_OUTPUT_FILE": str(folder / "sound.raw")}
    with (folder / "product.log").open("w") as output:
        product = subprocess.Popen(argv, env=environment, stdout=output, stderr=subprocess.STDOUT)
        try:
            product.wait(timeout=seconds)
        except subprocess.TimeoutExpired:
            product.terminate()
            try:
                product.wait(timeout=20)
            except subprocess.TimeoutExpired:
                product.kill()
                product.wait()
                print("play_product: the product did not close in 20 s", file=sys.stderr)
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
    parser.add_argument("--record-sound", action="store_true", help="write what would be heard to a file")
    parser.add_argument("--program", type=Path, help="start this instead of the build of this checkout")
    parser.add_argument("--commands", action="store_true", help="let that program take commands")
    parser.add_argument("--bios", type=Path, help="run on this console's BIOS, to compare with")
    parser.add_argument("--inside", action="store_true", help=argparse.SUPPRESS)
    args = parser.parse_args()
    folder = args.folder.resolve()
    width, height = (int(part) for part in args.size.split("x"))
    if args.inside:
        return play(folder, (width, height), args.seconds, args.record_sound, args.program, args.bios, args.commands)

    if shutil.which("gamescope") is None:
        print("play_product: missing gamescope", file=sys.stderr)
        return 1
    folder.mkdir(parents=True, exist_ok=True)
    # Two runs would share the saves, the settings and the shader cache.
    # Gamescope inherits the lock, so it is held until all of the run is gone.
    lock = (folder / "lock").open("w")
    if not take_lock(lock):
        print(f"play_product: another run still uses {folder}; send it quit", file=sys.stderr)
        return 1
    if args.fresh:
        for kept in ("data", "home"):
            shutil.rmtree(folder / kept, ignore_errors=True)
    (folder / "control.json").unlink(missing_ok=True)
    environment = {key: value for key, value in os.environ.items() if key not in ("DISPLAY", "WAYLAND_DISPLAY")}
    command = [
        "gamescope", "--backend", "headless", "-W", str(width), "-H", str(height), "-w", str(width), "-h", str(height),
        "-r", "60", "--", sys.executable, __file__, str(folder), "--size", args.size, "--seconds", str(args.seconds), "--inside",
        *(["--record-sound"] if args.record_sound else []),
        *(["--program", str(args.program.resolve())] if args.program else []),
        *(["--commands"] if args.commands else []),
        *(["--bios", str(args.bios.resolve())] if args.bios else []),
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

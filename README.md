# Aliens Versus Predator: Extinction

Play *Aliens Versus Predator: Extinction*, the 2003 PlayStation 2 strategy game, as a PC game: mouse and keyboard, a
command bar with minimap and unit portraits, wide screens, and quick saves. You need your own copy of the game (USA
edition); no PS2 BIOS is needed.

AVPE, as this port is called for short, is not a recompilation. The original game runs on a built-in fork of the
[PCSX2](https://pcsx2.net) emulator, and the port replaces its controls, screens, saves and disc loading with PC ones.

[![Watch the trailer](docs/screenshots/trailer.webp)](https://youtu.be/ZvPAmM0C1Ok)

*[Watch the trailer](https://youtu.be/ZvPAmM0C1Ok) (52 seconds), or its [upright version](https://youtube.com/shorts/c0rX35jnfwQ) for phones.*

| | |
|---|---|
| ![Marines burning a rush of Aliens](docs/screenshots/marine.png) | ![Predators beside a pool of lava](docs/screenshots/predator.png) |
| ![An Alien Queen and her brood](docs/screenshots/alien.png) | ![The PC Settings page](docs/screenshots/pc-settings.png) |

New in 0.6.0:

- F8 reports a problem from inside the game: a description, a picture, the last 12 seconds and the log go into a folder, and nothing is sent;
- the drawing resolution "Auto" covers wide screens and 4K in full;
- with a second screen the mouse stays on the game's in full screen, on Linux and the Mac too;
- PC Settings shows the version.

New in 0.5.0:

- the mouse no longer lags, there is one cursor, and scrolling starts at once and is faster;
- F2 selects all fighters, and the Controls page opens in a mission too;
- the tutorials: the second no longer ends in the menu, instructions stay until their step is done, and finished ones get a tick;
- Windows uses Vulkan where it can, which light and soft mist need;
- a setup screen of its own, which stays until the first film instead of a black window.

New in 0.4.1:

- turning the camera no longer turns the light and the shadows, nor lets ponds fade;
- a quick save no longer waits for a busy disk;
- on a Mac the ground no longer has single wrong pixels.

New in 0.4.0:

- a first Mac version, for Apple silicon;
- the graphics card's programs are built before the game needs them, so the first explosion or flame no longer stops the picture
  (with Vulkan; it is done in the background, for longest at the first start);
- plants and stones at the edge of sight are as light as the ground below them, not black;
- the sharp text, panels and hints come, go and fade with the game's picture;
- F9 after a won mission saves the win first, then loads;
- the command bar leaves out orders that no selected unit can follow;
- the setup window opens the system's own file window on every Linux desktop that has one.

Since 0.3.0:

- a command bar with a frame of its own for Marines, Predators and Aliens, and menus and text drawn at your screen's resolution;
- finer textures, made on your computer from your disc; shadows, soft shade, and light from fire and lava; mist without hard
  edges. Each can be switched off in PC Settings, and one choice there brings back the look of the PS2. Light and mist need Vulkan,
  which the Mac version brings along;
- the buttons of your controller, or the keys you chose, in the menus' hints, the tutorials and the Controls page.

## Playing

The packages are on the [releases page](https://github.com/SomeoneIsWorking/avpe/releases):

- **Linux:** `AVPE-x86_64.AppImage`, one file. Make it executable and start it. It needs glibc 2.35 (Ubuntu 22.04, Fedora 36 or
  newer) and a graphics card with Vulkan or OpenGL 3.3.
- **Windows 10 or newer, 64-bit:** `AVPE-windows-x86_64.zip`. Unpack it and start `AVPE.exe` in the folder `AVPE`; nothing is
  installed. It is not signed, so Windows may warn about an unknown publisher at the first start.
- **Mac with Apple silicon (M1 or newer), macOS 11 or newer:** `AVPE-macos-arm64.zip`. Unpack it, move `AVPE.app` to
  Applications and open it. It does not run on Macs with an Intel processor.

**The first start on a Mac.** Apple has not checked the app, since that takes a paid developer's account, so macOS stops it once and says
"“AVPE” Not Opened":

1. Click **Done**, not "Move to Trash".
2. Open System Settings > Privacy & Security, scroll down to Security, and click **Open Anyway** beside AVPE.
3. Click **Open** when macOS asks again. From then on AVPE opens as any app.

The Mac version does not update itself: put the new app over the old one, and allow it again if macOS asks. Saves and settings are kept.

The Windows version was played under Wine and started on a Windows computer without the game, but not yet played on one. The Mac
version was tried on one Mac, an M2 with macOS 26, by test runs: the start, the first Marine mission, a big fight, a save and
a load. It was started without the game on macOS 15 and 26; older ones are untried. [Reports](https://github.com/SomeoneIsWorking/avpe/issues) are welcome.

The first time, a window asks for the game disc: an image of your own copy of the USA edition, as a `.chd`,
`.iso`, `.bin`, `.cso` or `.zso` file, chosen or dropped on the window. It is checked by what it holds, and the window
says what is wrong with a file it cannot use. The image stays where it is and is remembered, so from then on the game
starts by itself. If the image is moved, the window asks for it again.

No PS2 BIOS is needed. The game runs on an open console ROM that is built into the program,
[OpenPS2BIOS](https://github.com/TamaribaEmu/OpenPS2BIOS) (MIT).

The accepted disc:

| Edition | Serial | CRC32 of the disc as one `.bin` (632,509,248 bytes) | CRC32 of `SLUS_201.47` on it |
|---|---|---|---|
| Aliens Versus Predator: Extinction (USA) | SLUS-20147 | `466A3F61` | `969C7BEA` |

Any image format works as long as the game's program on the disc is unchanged.

Saves and settings are in `~/.local/share/AVPE` on Linux, in `%LOCALAPPDATA%\AVPE` on Windows and in `~/Library/Application Support/AVPE` on a Mac.

## Current status

The game is playable with mouse and keyboard or a controller: a PC strategy game's command bar and minimap, wide
screens, changeable keys, PC settings in the game's own options, quick saves and autosaves. It runs on a PCSX2 core.
What works and what does not is in
[`docs/project-state.md`](docs/project-state.md); the goals are in [`docs/project-goals.md`](docs/project-goals.md).

## Building

Linux and macOS are supported, and need:

- `uv`;
- a C++ compiler (GCC, Clang, or AppleClang), CMake, Ninja, and `ccache`;
- LLVM's own `clang` with MIPS, `ld.lld` and `llvm-objcopy` (20 or newer), and Python, for the console ROM;
- `git`, `bash`, `curl`, `make`, `patch`, `gzip`, `tar`, and `shasum`.

`./run.sh` builds the game and starts it. The first run fetches the submodules and builds Qt and the other libraries
under `build/deps/`, which takes a while. `uv run --frozen avpe doctor` names what is missing.

```sh
uv run --frozen python tools/package_appimage.py   # the Linux package, in podman: build/ubuntu/AVPE-x86_64.AppImage
uv run --frozen python tools/package_windows.py    # the Windows package, from Linux; the script says what it needs
uv run --frozen python tools/package_macos.py      # the Mac package, on a Mac with Apple silicon: build/macos/AVPE-macos-arm64.zip
uv run --frozen avpe provision                     # initialize or repair the tracked submodules
uv run --frozen avpe prepare                       # build without starting the game
uv run --frozen avpe import-saves --memory-card /path/to/card.ps2  # copy its saves into the game's folder
```

For development, a `.env` (see `.env.example`) can name the disc image, and a folder with a console's BIOS that the
control tests compare with. The disc's files are then unpacked with MAME's `chdman` into ignored `scratch/`, which the tests need. The program itself takes `--game=`,
and `--bios=` to run on a console's BIOS instead.

The diagnostic runner is a separate maintainer interface:

```sh
uv run --frozen python tools/run_control_test.py --seconds 30
```

It uses a surfaceless, null-muted process and isolated state. Its routes and
endpoints are documented in [`docs/re/control-channel.md`](docs/re/control-channel.md).

## Project layout

- `src/avpe/` — locked launcher orchestration, provisioning, asset validation,
  and diagnostic probe policy;
- `thirdparty/pcsx2/pcsx2-avpe/` — standalone AVPE frontend and host shell;
- `thirdparty/pcsx2/pcsx2/AVPE/` — AVP:E-specific emulator integration and
  native subsystem owners;
- `thirdparty/avpe-decomp/` — [the decomp](https://github.com/SomeoneIsWorking/avpe-decomp): symbol map and notes on how the
  game works;
- `tools/` — Python project tooling and control clients; and
- `docs/` — goals, factual state, ownership map and atomic issues.

The ownership boundaries are documented in [`docs/codemap.md`](docs/codemap.md)
and the project-specific rules are in [`AGENTS.md`](AGENTS.md).

## Contributing

Changes should preserve the project’s module boundaries. Before adding a new
path, consult [`docs/codemap.md`](docs/codemap.md) and identify the owning
subsystem; keep host composition, platform events, input policy, game behavior,
storage, and diagnostics in separate modules. Do not commit ROMs, disc images,
BIOS files, extracted game data, or machine-specific paths.

For behavior changes, add unit tests at the production boundary and update
`docs/project-state.md` only when an observable capability actually changes.
Maintainer verification uses the locked environment and the repository’s normal
verifier:

```sh
uv run --frozen --group verify python tools/verify.py
```

Detailed reverse-engineering and runtime artifacts belong under ignored
`scratch/`, not in the public repository. Copyrighted source material and
console firmware are not distributed here.

Built with AI assistance (Claude and other LLMs).

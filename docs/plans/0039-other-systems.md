---
id: 39
title: The port on Windows, then the Mac; what Android would take
status: in-progress
created: 2026-12-24
---

The user wants AVPE on more than Linux (2026-12-24, passed on by the fedora session). Windows comes first, since most players
are there, then the Mac. It is the next work after the frame rate (plan 0038).

## Windows

The core supports Windows upstream, so the work should be ours: the frontend (`pcsx2-avpe/`), the setup window, the folder for
saves and settings, the package, and whatever in `pcsx2/AVPE/` was only ever compiled for Linux. How the console ROM reaches
that build is open too: it is made for MIPS and does not depend on the system.

1. Build for Windows from this PC or the Ally, through the queue, as the other ports do (release and port-release skills).
2. Try the package under Wine, hidden and silent, from an empty data folder: setup, films, profile, a mission, F5, F9, quit.
   Release notes say that real Windows is untried until someone has tried it.
3. Ship it in the release beside `AVPE-x86_64.AppImage`, whose name must stay. `recomplauncher.json` gets the Windows package in
   the same release, and fedora gets the exact file name for the listings.

How it is built (2026-12-24): `tools/package_windows.py`, from Linux, with clang-cl, lld-link and Microsoft's headers and
libraries from an `xwin splat` tree. PCSX2 supports clang-cl itself, so its core stays as it is but for file names in the wrong
case and one macro; llvm-mingw, which the other ports use, would mean rewriting its Microsoft assembler and more. The
libraries are PCSX2's own pins for Windows (`build-dependencies.bat`), static, and so is the C runtime: a player installs
nothing. `shaderc_shared.dll` lies beside the program, which opens it by name.

What Wine showed, all fixed (2026-12-25): a buffer of 1 MB on the stack, which is all the stack a Windows thread has; a disc from
the file dialog refused for the direction of its slashes; a stop at the start with a controller connected; no picture when
Direct3D 12 does not start (the program now takes Vulkan, then Direct3D 11, remembers it, and searches again when that one fails
later); crash files in the folder the
program was started from, which now go to the player's data.

Direct3D under Wine needs more than Wine: its shader compiler cannot translate the core's shaders yet (texts scrambled, models
missing). With Microsoft's `d3dcompiler_47.dll` in the test's Wine folder and Proton's `d3d12.dll`, `d3d12core.dll`, `dxgi.dll` and
`d3d11.dll`, set as native in `WINEDLLOVERRIDES`, the picture is right. Windows finds no way back through code the core
generated, so a crash in it, or under it, ended the program without a crash file; `common/CrashHandler.cpp` now notices that case.

Real Windows is not at hand. `.github/workflows/windows-check.yml` starts the released package on a hosted Windows computer without
the game, by hand. README and release notes say what was tried where. First passed on 2026-12-25 on Windows Server 2025, from a
test draft since deleted ([run](https://github.com/SomeoneIsWorking/avpe/actions/runs/51685878966)): the core tests, the setup
window, and the console ROM drawing its message for an unreadable disc through Direct3D 11.

With the first release that has the Windows package, and not before: `"AVPE.exe"` after `"AppRun"` in `start.program` of
`recomplauncher.json` (`tools/release.py cut` refuses without it), and the download and `%LOCALAPPDATA%\AVPE` in the README.

Updates: the port has no updater; the AppImage only carries the address AppImage tools ask. An update on Windows would need the
shared `self-update` module: the signed list beside every release, the fixed name `AVPE-windows-x86_64.zip`, and a step that
puts the new files in place after the program has ended, as Windows does not let a running one be replaced. Not under
RecompLauncher, which updates by itself.

## Mac

Native on Apple silicon, no x86-64 package under Rosetta (the user, 2026-12-24). The core has no arm64 recompilers at our pinned
revision (`pcsx2/arm64/` holds the VIF one and helpers), so they come first: plan 0041. The mac-rc session has the hardware.

The package: `tools/package_macos.py`, on a Mac. PCSX2's own library pins and bundle, macOS 11 as the oldest system, Metal, the
player's data in `~/Library/Application Support/AVPE`. It is signed without a developer's name, so a player opens it the first time
by System Settings > Privacy & Security > Open Anyway. A hosted Mac makes it and starts it without the game:
`gh workflow run arm64-check.yml --ref arm64 -f part=app` (`packaging/macos/check.sh`).

The game on a Mac: `packaging/macos/job.sh`, for the queue that the Mac's own session keeps (one job at a time, shut off from the rest of
the machine). It runs the core's `GameRun` test out of the same app, so there is no window and no sound: `marine`, `fight`, `save` or `renderers`, by the steps
in `packaging/macos/job/`, each two minutes at most. Pictures, frame times, instructions and memory come back; nothing of the game does.
It ends by itself (exit code 75, the reason in `stopped.txt`) when the Mac gets hot, when its load is above its number of cores, or when the
queue had paused it. Before each run it waits up to ten minutes for room for its three threads.

### Light and mist on a Mac

They are Vulkan shaders (plan 0044, on main), and the Mac version draws by Metal. **They come through MoltenVK**, which runs Vulkan on
Metal, unless the job `renderers` on a real Mac finds the game clearly slower with it. Found 2026-12-25:

| | MoltenVK | written for Metal |
|---|---|---|
| licence | Apache 2.0, in it cereal, BSD; both fit the GPL and lie in the package | ours |
| size | in the package already, for PCSX2's own Vulkan choice: 1.5 MB packed, and 2 MB for shaderc | nothing |
| shaders | the ones of the other systems, unchanged | world.glsl (334 lines, ten passes) and the parts in tfx.glsl a second time, and again with every change |
| picture | the same as on Linux: no pixel more than 6 of 255 away, 0.19 on average; without the looks the same as Metal's to the pixel | to be made the same |

A hosted Mac can run it: `gh workflow run arm64-check.yml --ref arm64 -f part=looks` draws a made-up piece of world
(`world_look_tests.cpp`, 1920 x 1344) with no file of the game. A frame of it, on that virtual M1:

| | a frame | the first 60 frames, with the making of the shaders |
|---|---|---|
| Metal, without the looks | 0.33 ms | 0.16 s |
| MoltenVK, without | 0.27 ms | 0.45 s |
| MoltenVK, with light and mist | 4.7 ms | 1.7 s |

It has few draws; the game has hundreds a frame, and what those cost the processor through MoltenVK is what `renderers` measures.

What the build has to do, once this branch stands on main:

- Vulkan as the Mac's first choice (`GSUtil::GetPreferredRenderer`), Metal where MoltenVK does not start; there the two looks are shown as not possible.
- The looks give way to frames by the graphics card's load. On the hosted Mac Vulkan's clock for the card stands at 0, so nothing would
  ever give way. If a real Mac is the same, lateness alone has to decide there.
- main's `GSMTLSharedHeader.h` has the last three floats of `GSMTLMainPSUniform` twice: no Mac compiles it. The three after `world_frame` go.
- MoltenVK writes a line for each kind of draw, that Metal cannot turn primitive restart off. We use no such index; the line may be left out.
- Known to PCSX2: flashes with MoltenVK in one other game (their issue 12876, open). The pictures of `renderers` are to be looked at for that.

## Android

Not started. It uses the recompilers of plan 0041, then needs touch controls and an Android host in place of the Qt one.

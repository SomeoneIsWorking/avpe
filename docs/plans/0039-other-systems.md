---
id: 39
title: The port on Windows, then the Mac
status: done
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

Real Windows is not at hand here; players run it on Windows 11 (issue 0064). `.github/workflows/windows-check.yml` starts the released package on a hosted Windows computer without
the game, by hand. README and release notes say what was tried where. First passed on 2026-12-25 on Windows Server 2025, from a
test draft since deleted ([run](https://github.com/SomeoneIsWorking/avpe/actions/runs/51685878966)): the core tests, the setup
window, and the console ROM drawing its message for an unreadable disc through Direct3D 11.

0.4.0's package went through the same check on 2026-12-25. The first run ([run](https://github.com/SomeoneIsWorking/avpe/actions/runs/51826366711)) failed: the core
tests lay in a folder with a Polish letter, and GoogleTest starts a second process for one of them (`EeProgram.OneCycleABlockAtDeviceSpeed`) and hands the folder over in the
system's code page, which has no such letter. That is the test's fault, not the program's. `packaging/windows/check.ps1` now runs that one test from a plain folder and the
others from the folder with the letter; the second run ([run](https://github.com/SomeoneIsWorking/avpe/actions/runs/51826626227)) passed with the same files.

0.3.0 is the first release with the Windows package: `recomplauncher.json` names `"AVPE.exe"` after `"AppRun"` in `start.program`
(`tools/release.py cut` refuses without it), and the README has the download and `%LOCALAPPDATA%\AVPE`.

Updates: the port has no updater; the AppImage only carries the address AppImage tools ask. An update on Windows would need the
shared `self-update` module: the signed list beside every release, the fixed name `AVPE-windows-x86_64.zip`, and a step that
puts the new files in place after the program has ended, as Windows does not let a running one be replaced. Not under
RecompLauncher, which updates by itself.

## Mac

Native on Apple silicon, no x86-64 package under Rosetta (the user, 2026-12-24). The core has no arm64 recompilers at our pinned
revision (`pcsx2/arm64/` holds the VIF one and helpers), so they come first: plan 0041. The mac-rc session has the hardware.

The package: `tools/package_macos.py`, on a Mac. PCSX2's own library pins and bundle, macOS 11 as the oldest system, Metal, the
player's data in `~/Library/Application Support/AVPE`. A hosted Mac makes it and starts it without the game, from an empty home,
through MoltenVK and by Metal with MoltenVK taken out: `gh workflow run arm64-check.yml --ref main -f part=app` (`packaging/macos/check.sh`).
It is always `AVPE-macos-arm64.zip`, with `AVPE.app` in it. 0.4.0 is the first release with it: `recomplauncher.json` names `AVPE.app` in
`start.program` (`tools/release.py cut` refuses without it) and macOS 11 as the oldest system, and the README has the download, the first start and the
data's folder. The release takes the package that a hosted Mac makes from the release's own commit, by `--mac`.
The licences lie in the app, MoltenVK's among them. It does not update itself: a player puts the new app over the old one, and the data is elsewhere.

Every program and library in the package is built for macOS 11 (the package's check demands it), but it was started on macOS 15 and 26 only.

**The first start.** The app is signed without a developer's name and not checked by Apple, so Gatekeeper refuses it when it comes from the web:
`spctl` says "rejected" on hosted Macs with macOS 15.8.3 and 26.7.3 (part `first-start`, `packaging/macos/first_start.sh`). What a player does, by
[Apple's page](https://support.apple.com/en-us/102445): open the app once and dismiss the message; System Settings > Privacy & Security, down to
Security, "Open Anyway"; then "Open" when it asks again. From then on it opens as any app. Opening it by Control-click
[does not help since macOS 15](https://developer.apple.com/news/?id=saqachfa). Only a paid developer's account, with which Apple checks each package,
takes this away.

In the player's window macOS 15 and 26 say: "“AVPE” Not Opened", "Apple could not verify “AVPE” is free of malware that may harm your Mac or compromise
your privacy.", with the buttons "Move to Trash" and "Done". The right one is "Done"; the README says so, and the release notes have to.

For the release notes, the Mac's part:

> **Mac:** a first version for Apple silicon (M1 or newer, macOS 11 or newer), `AVPE-macos-arm64.zip`. Unpack it, move `AVPE.app` to Applications and open it.
> Apple has not checked it, so macOS stops the first start with "“AVPE” Not Opened". Click "Done", not "Move to Trash"; then System Settings > Privacy &
> Security, down to Security, "Open Anyway", and "Open". Light and soft mist are in it.
> Tried by test runs on one Mac, an M2 with macOS 26, not played through; no controller tried on a Mac.

**In a window on the Mac** (`packaging/macos/window_test.sh`, at most five minutes, by hand in the logged-in session): the player's program twice, then a
battle of the test build twice, in a window of the same size. The job queue has no window and closes the folder where macOS keeps
prepared graphics code, `$(getconf DARWIN_USER_CACHE_DIR)io.github.someoneisworking.avpe`. That folder is all that a start with a data folder of
its own leaves elsewhere, but for macOS's own lists. Once on the maintainer's M2 (macOS 26.7.3, 2026-12-25, build `3cbb0f5`), who worked at it meanwhile
(load 2 to 5), at three times the PS2's resolution with light and mist:

| | first start | second start |
|---|---|---|
| the program: graphics ready after | 5.9 s | 0.4 s |
| battle: frames a second, slowest second | 59.7, just under 50 | 59.9, 54.5 |
| late frames of 2400, the longest | 13, 86 ms | 2, 35 ms |
| graphics card a frame, memory at most | 12.2 ms, 1101 MB | 12.2 ms, 1097 MB |
| programs prepared at the start | 13.5 s | 1.9 s |

Four of the five late frames of the slowest second had waited for a processor. The game's threads had the class of ordinary work; now they have that of
what the user looks at (`BackgroundThread.cpp`). On a hosted Mac with twice as many busy programs as processors (part `busy`, the console ROM alone, one run
each) 1010 of 1800 frames were late before and 8 after, 11 and 6 without them. Not yet seen on the real one.

The 5.9 s are Metal's translation of the core's own shaders, before the list is begun, so the list does not hold up the first picture. The window was
black in that time; now "Loading" stands in it from the start (`pcsx2-avpe/mac/StartingSign.mm`), seen on hosted Macs with macOS 15 and 26.

The game on a Mac: `packaging/macos/job.sh`, for the queue that the Mac's own session keeps (one job at a time, shut off from the rest of
the machine). It runs the core's `GameRun` test out of the same app, so there is no window and no sound: `marine`, `fight`, `save`, `finished` or `renderers`, brought
to their place by commands (plan 0047), each two minutes at most. Pictures, frame times, instructions and memory come back; nothing of the game does.
It ends by itself (exit code 75, the reason in `stopped.txt`) when the Mac gets hot, when its load is above its number of cores, or when the
queue had paused it. Before each run it waits up to ten minutes for room for its three threads.

**Its pictures are the finished ones**, with all that is drawn over the game: a copy of the image that goes to the window, taken from the graphics card
after the last thing was drawn on it (`FinishedPicture.h`). A run without a window draws into a view that is in no window, on Linux into Vulkan's
headless surface, so nothing is left out: the same layer, swap chain and overlay code as in the program. On hosted Macs with a window (part `overlay`)
the copy is what macOS shows there, bit for bit, through MoltenVK and by Metal, on macOS 15 and 26. Only the "Loading" that stands before the graphics are
ready is not in it (`StartingSign.mm`). The job `finished` goes from the first frames through the menu and a load into the fight, with the settings of a
player who chose nothing.

### Light and mist on a Mac

They are Vulkan shaders (plan 0044, on main), and the Mac version draws by Metal. **They come through MoltenVK**, which runs Vulkan on
Metal, unless the job `renderers` on a real Mac finds the game clearly slower with it. Found 2026-12-25:

| | MoltenVK | written for Metal |
|---|---|---|
| licence | Apache 2.0, in it cereal, BSD; both fit the GPL and lie in the package | ours |
| size | in the package already, for PCSX2's own Vulkan choice: 1.5 MB packed, and 2 MB for shaderc | nothing |
| shaders | the ones of the other systems, unchanged | world.glsl (334 lines, ten passes) and the parts in tfx.glsl a second time, and again with every change |
| picture | the same as on Linux: no pixel more than 6 of 255 away, 0.19 on average; without the looks the same as Metal's to the pixel | to be made the same |

A hosted Mac can run it: `gh workflow run arm64-check.yml --ref main -f part=looks` draws a made-up piece of world
(`world_look_tests.cpp`, 1920 x 1344) with no file of the game. A frame of it, on that virtual M1:

| | a frame | the first 60 frames, with the making of the shaders |
|---|---|---|
| Metal, without the looks | 0.33 ms | 0.16 s |
| MoltenVK, without | 0.27 ms | 0.45 s |
| MoltenVK, with light and mist | 4.7 ms | 1.7 s |

It has few draws; the game has hundreds a frame. The fight on the maintainer's M2 (`renderers`, `20261225-120131-avpe-d659`, as fast as it goes at
three times the PS2's resolution, frames 2280 to 3900; it was stopped for a busy Mac in the second of two turns):

| | frames a second | processor, a frame | graphics card, a frame | memory at most |
|---|---|---|---|---|
| Metal | 115, 105 | 16.0, 16.9 ms, 211 M instructions | 3.0 ms | 778 MB |
| MoltenVK | 95 (with the stops below) | 15.9 ms, 212 M instructions | 2.9 ms | 1005 MB |
| MoltenVK, with light and mist | 90 (with the stops below) | 15.9 ms, 214 M instructions | 6.3 ms | 1034 MB |

- So the game is **not slower through MoltenVK**, and light and mist cost 3.4 ms of the 16.7 a frame has. The pictures show no flashes.
- There the first picture came after 18 s and each new kind of draw stopped the game for some 0.27 s. **That is the queue's doing**: it closes
  `/private/var/folders`, where macOS keeps what Metal's compiler made. Shown on a hosted Mac (`compiles.sh`, part `compiles`): the same program
  takes 39 s each time with that folder closed; without, 9 s on its first start and 1.5 s after it. By Metal it takes 1.3 and
  0.9 s, and 1.5 and 1.7 with the folder closed. (The 9 s were also the first start of that program at all.)
- What is left for a player is a longer first start, once, and short stops the first time a kind of draw is seen. **How long on a real Mac is
  not measured**: that takes a run outside the queue, or a queue that lets Metal keep its folder.
- The card's clock works through MoltenVK on a real Mac (it reads 0 on the hosted one only), so the looks give way to frames as elsewhere.

Therefore Vulkan is the Mac's first choice (`GSUtil::GetPreferredRenderer`), and Metal draws where MoltenVK does not start; the package's check asks
that it draws through MoltenVK.

- **The word over the picture** ("Loading") was missing or cut through MoltenVK on hosted Macs. All that was sent to the card was right, and
  Metal's own checks were silent. A program of Metal calls alone showed one cause: the card of a virtual Mac ("Apple Paravirtual device", macOS
  15.8.3 and 26.7.3) loses every indexed draw whose first corner is given by the draw and is 65536 or later. On macOS 26 the word was also missing in
  the first 650 frames; that came only in the program, not in the small one, and why is not known. Without indices it is whole in every frame
  looked at, on both systems, so on a Mac the overlay is drawn so. `loading_sign_tests.cpp` looks at the window (part `overlay`); it fails with the
  indexed draw on both. The world is drawn with such indices too, so **a hosted Mac's picture of a big scene proves nothing**. The real Mac's
  pictures of the world were like Linux's; its word was never looked at.
- **The programs prepared at the start** (issue 0055) work through MoltenVK with the same list: 228, on hosted Macs in 26 to 32 s beside the first start and
  0.3 to 7 s beside a later one, on a thread that steps back. On the real Mac see the table above. Those it asks for in the first second are on the list too, but come before their turn.
- MoltenVK writes a line for each kind of draw, that Metal cannot turn primitive restart off. We use no such index.
- Known to PCSX2: flashes with MoltenVK in one other game (their issue 12876, open). None in the nine pictures of the fight.
- Metal's counter over the picture (`MTL_HUD_ENABLED`) ended the program in three of three starts on a hosted macOS 26; without it none.

## Done

Both are in every release, Windows from 0.3.0 and the Mac from 0.4.0 on. Not tried: a campaign played on a Mac, macOS 11 to 14, a real controller on either, and no signature on either system.

Android is not part of it any more, and nobody has decided it: it would use the recompilers of plan 0041 and need touch controls and a host in place of the Qt one.

---
id: 39
title: The port on Windows, then the Mac; what Android would take
status: planned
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

## Mac

Read in the fork at the pinned revision, not built: `pcsx2/arm64/` holds the VIF recompiler and assembler helpers only
(`RecStubs.cpp` stands in for the rest). The recompilers for the main CPU, the IOP and the vector units are in `pcsx2/x86/`.
So an Apple silicon build would interpret them, far too slow to play, and a playable Mac build is x86-64 under Rosetta.
RecompLauncher takes only Apple silicon or universal Mac builds, so that package could go to GitHub and Quiver only.

The mac-rc session can try a build. Until one ships, the README names only what is released.

## Android

Not started. It needs arm64 recompilers for the main CPU, the IOP and both vector units, which the core does not have, then
touch controls and an Android host in place of the Qt one. The recompilers are by far the largest part, and the same ones would
give a native Mac build.

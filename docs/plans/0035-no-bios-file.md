---
id: 35
title: No BIOS file, an open console ROM in the program
status: done
created: 2026-12-24
---

The player gives the disc and nothing else. The user, 2026-12-24: "it needs to be HLE bios as I asked so people won't
need bios to play". The first public release waits for this.

## What the player gets

- The program starts, plays the films, loads, saves, sounds and answers to keyboard, mouse and pad with no BIOS file on
  the computer.
- No question about a BIOS anywhere.

## How

- The console's ROM is [OpenPS2BIOS](https://github.com/TamaribaEmu/OpenPS2BIOS) 0.8 (`828f71e`, MIT), in our own fork,
  built from source with the product and shipped with its licence in `resources/firmware/`. Its origin and what we may
  take are in the decomp's `docs/prior-art.md`.
- The product uses that ROM alone. It never looks for another one; without it the start fails and says so.
- `--bios=<file>`, for a developer, runs one start on a console's own BIOS to compare.
- The ROM writes what it cannot do to the EE's serial port and stops. `Firmware` reads those lines and logs them as
  errors with the service's name, so an unknown service is never silent.
- What fails is fixed in our fork. Nothing is taken from Sony's BIOS; it is only run beside ours to compare.

## Why not our own from nothing

The guest asks for the whole kernel: threads, semaphores, interrupts, SIF, and it patches the syscall table in the ROM's
memory (issue 0020). OpenPS2BIOS already does all of it, for this game with one change of ours: files of the disc are asked of the
emulator first (issue 0036). Its
limit is that the modules a game brings for the IOP are replaced by its own; that has done no harm here so far.

## Done when

From an empty data folder, with no BIOS on the machine that the product could find:

- [x] each campaign's first mission starts, is played, saved and loaded
- [x] sound comes out as on a console's BIOS (recorded and measured, not listened to)
- [x] a pad works
- [x] the package does the same (2026-12-24: the AppImage from an empty home; each campaign loads its own save)
- [x] the services the game used under a console's BIOS and under ours are compared (issue 0020)

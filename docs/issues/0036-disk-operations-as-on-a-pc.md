---
id: 36
title: Disk operations behave and take as long as on a PC with an SSD
status: resolved
symptom: Loads, saves and their screens waited as a console does
state_items: S024,S016
tags: loading,performance,saves
created: 2026-12-24
updated: 2026-12-24
---

The user, 2026-12-24: "It should behave like a PC game on disk operations, no DVD, no memory card, speeds should match
how they should be on a PC with SSD".

## To show or fix

1. No read of the disc goes through the emulated drive's timing, also when the player gave only a disc image. Count by
   file what still does, from the start to a mission.
2. No fixed or simulated wait is left: spin-up, seek, polling for the drive, waits counted in pictures, least times of
   Loading and Saving screens, fades that only cover a read, and the ten quiet fields before `LoadPace` lifts the limit.
3. Times, each split into real work and waiting: start to first picture, main menu to briefing, briefing to play, quick
   load, list of saves, save, quit to the menu. Waiting should be none; real work over about half a second gets a native
   routine whose result is proved byte for byte.
4. Nothing the player sees names or imitates a drive or a card, but for the window that asks for the disc image.

Sound across a fast load must not stutter or repeat.

## What was found and done, 2026-12-24

The player's own start had no unpacked store, only the developer's launch did: every table, film and sound went through
the emulated drive. Now `GameDiscFiles` reads the disc image itself, beside the drive, and the asset cache serves it to
the game's file calls. The developer's launch and `play_product.py` use the same way; the unpacked store is left to the
control tests. The open ROM reached its files past the point where they are served, so our fork of it now asks the
emulator first, as it did for host files.

What still goes through the emulated drive, from the start to a mission: the console's boot reads of `SYSTEM.CNF`, the
program and `IOPRP242.IMG`, the sound and pad modules, and some directory sectors; 2.9 MB in about 0.2 s. `DiscDrive` gives that drive no
spin-up, seek or reading time. Nothing goes through it after the start.

`LoadPace` lifts the speed limit from the call that starts a level, a save or a list of saves, not ten fields later. A
level counts as one load until its call returns, but for the briefing that waits for Enter in the middle of it. The
game's "Loading" and "Saving" screens have no least time; they wait two frames, to be drawn.

| from | to | seconds |
|---|---|---|
| program start | first film | 2.5: 1.4 the program itself (GPU, input devices, window), 1.0 the game's |
| a mission chosen | its briefing | 0.23 |
| Enter in the briefing | the mission | 0.09 |
| F9 | the mission as saved | 0.36, with 0.05 to 0.1 until the briefing is passed |
| Save or Load in a menu | the list | 0.21, of which 0.2 is the menu's own movement; the list takes 0.007 |
| F5, or a save in the menu | done | 0.13 to 0.16 |
| Quit | main menu | 0.11 |

From one run of each on the development PC, by the times in the program's log. All of it is work; no single routine
takes half a second, so none was replaced. With the ten fields still waited for,
a mission took 0.53 s to its briefing and F9 0.93 s.

The sound was recorded across a mission's start, F5, F9, a save and quitting: no block of it repeats across a load, so
nothing stutters. It was measured, not listened to.

`tools/check_disc_words.py` finds no text of the disc or the program that names a card or a console without other words
for it.

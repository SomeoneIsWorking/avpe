---
id: 36
title: Disk operations behave and take as long as on a PC with an SSD
status: open
symptom: Loads, saves and their screens may still wait as a console does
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

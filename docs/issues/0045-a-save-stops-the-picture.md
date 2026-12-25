---
id: 45
title: The picture stands still for a moment at a save
status: resolved
symptom: at an autosave or a quick save the picture stops, half a second at the session's first save and under a tenth after it
state_items: S034
tags: saves,frame-rate
created: 2026-12-24
updated: 2026-12-25
---

The game writes the whole mission in one frame: it goes through every object and field and packs the result.

## What took the time

Measured in the big fight's save: 58 ms of the console's work in one frame, and 70 to 103 ms at the first save of Marine 1. Translating
code that never ran before was suspected and is only 10 ms of it. The rest is about 83,600 searches (repeats, identities) and the game's own
walk through every field. Even with the searches for free, a frame or two were lost.

## Solution

Where the game would write its mission (`SaveAll`), the port copies the game's memory and lets it go on. `AVPE::MissionSave` writes the
mission from that copy on a thread of the PC and `SavePacking` packs it, in the game's own format; the file is written when the game closes
it. The game's searches are no longer needed and `NativeSaveSearch` is gone.

Two faults of the original are not copied: a pointer to an object that never was in a save before was lost, and only the first save of a
session held the alarms.

## Seen on 2026-12-25

- The same bytes as the game's own in all 29 saves compared (one in each mission of the three campaigns, eight in the big fight), but for words
  the game takes from whatever its stack held; the port writes 0 there.
- Eight quick saves in the big fight: the copy takes 9 ms and no frame is lost. The first took 32 ms, because the memory for the copy was
  new to the program; it is now taken when the game starts.
- Saves written this way load, by F9 and from the Load Game list.

## A busy disk held it up again

In the tour of 0.4.0's packages the first F5 of Alien 1 took 192 ms, where the others of 21 missions took 17 to 33 ms. The long frame began with the key.
`SaveGame` writes the profile's record before the mission, and that small file was still written and put in its place on the game's own thread; only the
mission went beside it. What the disk did then was not recorded, so that it was busy is the likely reason, not a seen one: the same small write
took 0.6 ms at most in 3,447 tries on the resting Ally, whose btrfs needs 226 ms on average to commit, and a rename can wait for that.

Now every file the game closes in a quick save or autosave is written beside it, one after the other, and the message "Quick save done" waits for all. A save from
the menu still waits, under the game's own "Saving".

- Alien 1 with each rename of a save made to take 200 ms: two F5 with two files each, longest frame 21 ms; F9 loads what was saved.
- `NativeSavesTest.GameGoesOnWhileItsFilesAreWritten` holds the disk still; the code of 0.4.0 stops in it.

In 0.4.0 the fault is still there.

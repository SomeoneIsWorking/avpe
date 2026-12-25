---
id: 55
title: The first time an effect is drawn, the game stops for a moment
status: resolved
symptom: with an empty shader cache single frames in a fight take 33 ms and more, each when an effect is drawn for the first time
state_items: S035
tags: graphics,performance,vulkan
created: 2026-12-25
updated: 2026-12-25
---

With Vulkan each combination of shader and drawing state is built by the graphics driver when it is first drawn, and the frame waits for it.
Later starts take it from the cache on the disk, so only a player's first hours show it, and again after each update of the driver.

- **The list:** `bin/resources/avpe/known-pipelines.txt` names the combinations that runs of all three factions used. It holds numbers of our own
  renderer's state and nothing of the game. `tools/known_pipelines.py` puts what new runs asked for into it. The list belongs to one layout
  of the key; a test fails when the core's key changes and the list does not.
- **Before they are needed:** `AVPE::PreparedPipelines` builds the list on a thread of its own from the program's start on.
- **Not on the list:** a draw that only adds light, relief or soft mist is drawn plainly until its own is built beside the game. Every other one
  is waited for as before, as leaving it out would show a wrong picture.
- **The player's texture filter** is part of the key. The list was recorded with 16x, so with any other choice, and with the PS2's look, nearly
  nothing on it was used. Now what is built follows the choice, at the start and when it is changed in play.

The same list serves Linux and Windows. No entry holds anything that depends on the graphics card or its driver: the parts of the key that do (reading
the picture while drawing, lines and points made wider, ordered access) are not used by this game. So a card by NVIDIA or Intel should ask for the same
programs. That is read from the code; it ran on AMD's only. The core's key had a field that lay across two words on Linux and after them on
Windows, so there the list was silently not used; now the word is filled up (`GSHWDrawConfig::PSSelector`), and the test of the list runs on
both. Direct3D and OpenGL are as before.

## Measured

The big fight on the Ally at 1080p from its first picture to the end of the mission (31 to 61 s), empty caches, nothing else at work,
the camera sent to the battle every four seconds. Times are those at which pictures were handed over, from a small Vulkan layer that also notes how long
each build took and on which thread:

| round | with the list: later than 25 ms / 40 ms, longest | with an empty list |
|---|---|---|
| 1 | 3 / 0, 35 ms | 17 / 8, 74 ms |
| 2 | 1 / 1, 52 ms | 21 / 9, 62 ms |
| 3 | 4 / 0, 35 ms | 30 / 9, 60 ms |

With an empty list the late pictures come in the first second and whenever something new is drawn, nearly all at the moment the drawing
thread builds. With the list two draws were still missing, both 15 s into the fight; they are on it now. The list takes 3 s of one thread
at the start of the program.

**The final list, one more round:** 3 later than 25 ms, none than 40, longest 30 ms, 59.9 pictures a second, one new program that took no time.

**All 21 missions**, half a minute each from its start on the Ally: the camera moved, an attack ordered, a session for each campaign. With 149 entries Marines asked
for 2 more, Predators for 11, Aliens for 6; 12 of them differ, and 11 of the 21 missions brought
nothing new. They are on the list now, 161 in all, which makes 252 programs. The 228
of before took 1.9 to 3.3 s of one thread of low priority at the start; the 252 took 20 s in the one run they had, with three other games at work
on the Ally, and Marine 1 then waited for none. The program took 0.80 to 0.85 GB in these sessions. Most of each map was still dark, so later parts of a mission can
ask for a few more; each is waited for once, as before. Two more tours of all 21, with walks and fights, found 3: 164.

**0.4.0's packages**, all 21 missions again from an empty cache, alone on the Ally at 1080p: Marines waited for none, Predators and Aliens for one each. With neither
did a frame take more than 60 ms. They are on the list now: 166.
In the big fight, three rounds in turn with 0.3.0, about 30 s each with the camera on the battle: later than 25 ms came 0, 1 and 1 pictures against 4, 2 and 6, the
longest 26 ms against 124 ms. In the round before, with empty caches, 6 against 23.

**Other filters:** changed from 16x to 8x in the menu, the list was built anew, and Marine 1 then asked for the same 2 as with 16x; so it did with the filter
off from the start, for which 440 programs are built in 3.5 s. In the menu itself, right after the change, 6 were waited for.

Not repeated at 4K. What mist and light cost there is in [plan 0044](../plans/0044-better-pictures.md).

**The numbers before this were wrong** (3, 68 and 100 late ones with the list, 4 without). They counted changes of the camera's matrix, which rests
when the camera does: the late ones came only while no key moved it, 275 with the list and 283 without in runs of 38 s. And after an empty cache the intro starts
later, one key press was lost, and the run landed in Marine 1. Whoever measures again: count pictures, not a word of the game, and check the mission.

Replays of 25 scenes and camera moves draw the same pictures with it and without; three moves differ in under 1 % of the pixels, as
the program before the change does from itself.

Tested: 536 core tests on Linux and as a Windows program under Wine, 81 port tests. The Windows program under Wine with Vulkan
(AMD), from an empty cache: menus and the first mission look right, and every shader of the run was made in its first five seconds.

Not tested: a real Windows computer; graphics by Intel or NVIDIA.

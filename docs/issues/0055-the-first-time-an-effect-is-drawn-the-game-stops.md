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

The same list serves NVIDIA and AMD, Linux and Windows. The core's key had a field that lay across two words on Linux and after them on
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

Not repeated at 4K. What mist and light cost there is in [plan 0044](../plans/0044-better-pictures.md).

**The numbers before this were wrong** (3, 68 and 100 late ones with the list, 4 without). They counted changes of the camera's matrix, which rests
when the camera does: the late ones came only while no key moved it, 275 with the list and 283 without in runs of 38 s. And after an empty cache the intro starts
later, one key press was lost, and the run landed in Marine 1. Whoever measures again: count pictures, not a word of the game, and check the mission.

Replays of 25 scenes and camera moves draw the same pictures with it and without; three moves differ in under 1 % of the pixels, as
the program before the change does from itself.

Tested: 532 core tests on Linux and as a Windows program under Wine, 81 port tests. The Windows program under Wine with Vulkan
(NVIDIA), from an empty cache: menus and the first mission look right, and every shader of the run was made in its first five seconds.

Not tested: a real Windows computer; graphics by Intel; how many draws of the other missions are not on the list.

---
id: 55
title: The first time an effect is drawn, the game stops for a moment
status: open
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

The same list serves NVIDIA and AMD on Linux. On Windows with Vulkan it is not measured yet. Direct3D and OpenGL are as before.

## Not finished

Works: no effect in the fight had to be built while the game waited (0 or 1 of the list's kind, against 74 to 78 without a list).
Not settled: whether the whole is better. One minute of the big fight on the Ally, empty caches, frames later than 25 ms:

| | 1080p | 4K |
|---|---|---|
| with the list | 3, 68, 100 | 1, 71 |
| the same program with an empty list | 4 | 5 (light and mist left out) |
| without this change (58242b7) | 5, 6, 73 | 6 (light and mist left out) |

Some runs lose 1 to 2 frames a second all through (68 to 100 late ones, all 33 ms, 58.5 a second), with and without this change, but more
often with the list. The cause is not known: other work on the Ally, or something the list does.

The one run with the time of each late frame (list, 1080p) had 1 late one in its first 55 seconds, then nearly every one in the last 5, up to
115 ms: no building was going on then, so other work on the Ally is likely, but it is one run.

- **Next:** `pace` with the time of each late frame, new and empty list in turn, three rounds, nothing else running. Late frames spread evenly
  point to the display's rhythm or the processor's; late frames at the start point to the threads that build. If the list is what is slower,
  prepare only until the first mission starts, or leave the change out.
- **Not tested:** Windows, neither the compile nor a run; pictures replayed with this change on top of issue 0054.
- Tested: 532 core tests, 81 port tests.

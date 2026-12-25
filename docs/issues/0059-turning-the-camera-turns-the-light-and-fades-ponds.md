---
id: 59
title: Turning the camera turns the light and fades ponds
status: resolved
symptom: at the start of Marine 4 the dark water behind the squad fades away as the camera is turned with the middle button, and the shadows on the ground turn with the camera
state_items: S035
tags: graphics,light,mist
created: 2026-12-26
updated: 2026-12-26
---

Both had one cause. The world's up is its third axis ([rendering notes](../../thirdparty/avpe-decomp/docs/notes/rendering.md)); the port took the
second for it, and the camera's way down the picture for the way up. As a mission starts the two mistakes nearly cancel: up came out 13 degrees off,
and the light was where it was meant to be. The camera turns around the third axis, so with every degree they no longer did.

Worked out from the camera's matrix in the running program, Marine 4, turned with the middle button:

| turned by | the light came from, on the ground | above the ground | flat ground against "up" | now |
|---|---|---|---|---|
| 0 | -125 | 39 | 0.976 | -125, 39, 1.000 |
| 14 | -97 | 46 | 0.946 | the same |
| 32 | -56 | 49 | 0.825 | the same |
| 61 | 5 | 39 | 0.474 | the same |
| 115 | 86 | -1 | -0.410 | the same |

- **Water:** a pond is known by lying flat (issue [0052](0052-water-with-light-and-soft-mist.md)), which is above 0.92 to 0.97. Turned by 14 degrees it
  was half a pond, by 32 none, and faded like mist. The colour of its corners had no part in it, and no limit was changed.
- **Shadows** went round by 211 degrees while the camera turned by 115, and were gone where the light came from below the ground.
- **Light of flames and lava** is thought to come from a little above them. That "above" was wrong in the same way.

The camera's matrix was never refused. The light at the start of a mission is as it was. `WorldCamera` now has right, down and forward, as the matrix
has them, and a test takes the measured matrices at four angles.

Seen after the fix: Marine 4 at the same five angles, tilted both ways and zoomed out. The water lies where the PS2 has it. The recorded frames of
issue 0052 (Predator 1, 3, 4, Marine 4, Alien 1, 2, 7, the big fight and four of falls and ponds), taken before any turn, are the same as before.

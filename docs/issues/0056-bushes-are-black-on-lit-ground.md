---
id: 56
title: Bushes at the edge of sight are black on lit ground
status: wontfix
symptom: in Marine 1 bushes near the edge of the squad's sight are wholly black although the ground under them is lit, and turn brown when the squad comes nearer
state_items: S035
tags: graphics,fog
created: 2026-12-25
updated: 2026-12-25
---

The original game does this. It is left as it is.

The game lights the ground at each corner of a square, but gives a plant one colour, that of the square its own place lies in
([rendering notes](../../thirdparty/avpe-decomp/docs/notes/rendering.md), "Fog of war"). One such model is a group of bushes up to 4 m from that
place. The black bush at the top right of Marine 1's start belongs to a group whose place, (188.8, 14.4), lies above the picture and has not been seen
yet. Once it is seen the whole group turns brown within half a second.

Nothing of ours writes to the fog or to a plant's colour. At 60 frames `GDecorManager` still has 30 turns a second, each with the time of a whole
turn, so the colour changes as fast as at 30.

Seen on 0.3.0 in the same scene three times, with the game's memory read beside each picture:

| | start | order given, 58.5 s | 59.2 s | 60.5 s |
|---|---|---|---|---|
| 30 frames, "As on the PS2", software renderer | black, 0 | 0 | 0.97 | 1 |
| 30 frames, "As on the PS2", Vulkan | black, 0 | 0 | 0.90 | 1 |
| as shipped: 60 frames, all looks on | black, 0 | 0.13 | 0.83 | 1 |

The numbers are the group's colour. In every picture it was that of its square, or on its way there. After F5 and F9 it was 1 as before.

Not compared with a console or an unchanged PCSX2: 30 frames and the software renderer still ran in our program.

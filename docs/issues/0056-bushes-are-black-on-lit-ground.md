---
id: 56
title: Bushes at the edge of sight are black on lit ground
status: resolved
symptom: in Marine 1 bushes near the edge of the squad's sight are wholly black although the ground under them is lit, and turn brown when the squad comes nearer
state_items: S035
tags: graphics,fog
created: 2026-12-25
updated: 2026-12-25
---

The original game does this. "As on the PS2" keeps it; the improved look shades each corner of a plant or stone as the ground below it.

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

## In the improved look

`AVPE::DecorFog` (the fork's `pcsx2/AVPE/DecorFog.*`). The game makes such a model with full light and an opacity nothing else keeps, 125 or 126 of
127. Before the corners are drawn the port finds the marked ones, takes each back to its place in the world, multiplies it by the fog of war there,
in between the squares' corners as `RenderMap` does for the ground, and puts the opacity right. All renderers get it. The fog, the colours in the
game's memory, saves and time stay the game's.

- Tried first and dropped: a mark above 128 (VU1 never writes more than 127) and an opacity below 1 before the game asks whether a model
  fades (it would then be sorted and mixed as one that does).
- Painted green for a test, in Alien 1 and Predator 1: plants, bones and stalagmites were marked, all with opacity 0.95 or 1; no unit, egg,
  building, ground or panel.
- On the Ally at 1080p, alone, Marine 1's start for 18 s and a walk of 15 s, off and on: 59.9 frames a second and no late one in both. The game's
  thread needs 0.7 % more cycles, the graphics thread 2.9 %.

Left as the game has it: a model that is fading, so for the 0.6 s in which large scenery appears it has one colour; large scenery whose own place
was never seen is not drawn at all; decor of another opacity than those two; units and buildings.

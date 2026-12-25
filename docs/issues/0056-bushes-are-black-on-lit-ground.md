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

`AVPE::DecorFog` (the fork's `pcsx2/AVPE/DecorFog.*`). The game makes such a model with full light and with another number for the way it is mixed, 7
to 9 in place of 0 to 2. Both draw the same, but the others leave a bit in the GS's `ALPHA` register that the GS does not use and the game never sets
([rendering notes](../../thirdparty/avpe-decomp/docs/notes/rendering.md), "What VU1 draws"). By that bit the port knows the marked draws. Before one
is drawn, each corner is taken back to its place in the world and multiplied by the fog of war there, in between the squares' corners as `RenderMap`
does for the ground. All renderers get it. The fog, the colours in the game's memory, saves and time stay the game's.

- Tried first and dropped: marks in the corners' opacity. Above 128 VU1 cuts them off; below 1 the game takes the model for a fading one; and 125 or
  126 of 127, which worked, is also what anything that fades passes on its way.
- Painted green for a test in all 21 missions, with walks, fights and cloaked Predators, and in Marine 2's big fight while 10 of 18 died: every
  plant, tree, bone, stone, beam, crate and pipe, a floodlight with its cone, and the dead the level itself lays out; no unit, cloaked, dying or
  dead, no egg, building, ground, mist, flame, blast, acid or panel. In a second tour nothing was marked, and no draw had the bit.
- The missions' decor has opacity 0.95, 0.97 and 1, blended or not. All of it is shaded.
- In play: F5 and F9, save and load from the menu, the next mission, and "Look of the world" to the PS2's and back, by pictures.
- It asks for no shader that was not prepared.
- Cost in Marine 2's big fight on the Ally at 1080p, alone on it, camera on the battle, three runs of 30 s with it and three without: 59.9 pictures
  a second in all six. Later than 25 ms came 0, 8 and 0 pictures with it, 1, 0 and 3 without; none than 40. In the first 5 s, where all runs
  show the same, the drawing thread has 17 % more instructions, 0.9 million a picture, by estimate 0.1 to 0.2 ms, and the game's thread 2 %. Later no two
  fights are alike.
- The Windows build's core tests pass under Wine, and Marine 1's start is right there with Vulkan and with Direct3D 11. Not on a Windows PC.

- Pieces of walls are such models too. In Alien 4 the top of the wall over the unlit floor right of the start is dark since 0.4.0, as its floor is; 0.3.0
  drew it fully lit.

Left as the game has it: a model that is fading, so for the 0.6 s in which large scenery appears it has one colour; large scenery whose own place
was never seen is not drawn at all; units and buildings.

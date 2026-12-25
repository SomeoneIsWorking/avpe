---
id: 52
title: Light burns a waterfall white, soft mist breaks the edge of ponds
status: resolved
symptom: in Predator 3 the top of a waterfall was plain white; with "Soft mist" the ponds of Predator 3 and Marine 4 lost their shore and got dark bands; in the opening scene of Alien 1 the mist had hard bands around the mounds
state_items: S035
tags: graphics,light,mist
created: 2026-12-25
updated: 2026-12-25
---

As on the PS2 the fall has its streaks; with "Light and shade" alone it was white.

- **Light:** the glow of the white streaks filled the darker ones between them, and white water counted as a lamp. Now neither falls on what is
  bright itself and lies in the middle of what shines, and white gives little light. Lava, flames and sparks have a colour and keep theirs.
- **Mist:** ponds are drawn as mist is: a flat, see-through sheet that writes no depth. Faded towards the ground, the shallow water went
  away, and next to the shore a band stayed. The corners' colour tells them apart: a pond is dark (10, 13, 14 of 128) and flat, mist is
  light, smoke is not flat. A fall is white and thick; faded, it was cut where it bends over the rock.
- **Distance:** how far a thing is comes from a line through the depth and the nearness of the corners seen in a frame, laid through the nearest
  and the farthest one. Where the game cuts a surface at the edge of the picture its corners are a little off, and one of them turned the
  line: mist faded in the wrong places, in steps along the ground's triangles. Now the line is the best fit through all corners inside the
  picture (`DepthLine.h`).
- **Lava:** with exact distances it also faded over bones lying just under it, as dark stripes. A thick sheet goes by the farthest thing within
  a 90th of the picture's height, so only its shore is soft.

Seen in replayed frames of Predator 1, 3 and 4, Marine 4, Alien 1 and 2 and the big fight, next to "As on the PS2".

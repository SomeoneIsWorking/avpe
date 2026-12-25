---
id: 53
title: A dark square stays over the world after a click in passing
status: resolved
symptom: in Marine 7 a half dark square stood right of the Processor after clicks near it, by chance, until a unit was selected
state_items: S031
tags: hud,portraits,rendering
created: 2026-12-25
updated: 2026-12-25
---

The bar's portraits come from the game's own 3D display (`GOrdering3dDisplay`), which the program has the game make when there is something
to picture. Its constructor switches on a layer of 100 by 100 points at (100, 100) that is cleared to half dark. `MissionPortraits` puts that
layer behind the bar while it shows a model, and switched it off afterwards only if it had shown one. If the selection was gone before the
display was made, nobody switched the layer off.

It is as old as the portraits (`6ff8b698c` in the fork), so the code of 0.2.1 has it too, and it has nothing to do with the world's light or
textures. It comes by chance, so single runs contradicted each other.

`MissionPortraits::PutOut` now switches the layer of our display off whenever it holds no model. Seen in Marine 7: a display without a model,
its layer off, no square in 28 pictures, and the portraits of eleven units as before.

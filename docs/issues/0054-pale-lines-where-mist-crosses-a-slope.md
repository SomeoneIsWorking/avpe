---
id: 54
title: Pale lines where mist crosses a slope
status: resolved
symptom: with "Soft mist" thin pale lines come and go on slopes, rocks and eggs where a sheet of mist cuts them, in the opening of Alien 1 above all; hard edges in the mist of Marine 2 and at the lava of Predator 1
state_items: S035
tags: graphics,mist
created: 2026-12-25
updated: 2026-12-25
---

- **Cause:** the soft mist compared two distances that come from two places. That of the ground came from the depth, that of the sheet from
  its corners' Q. The game often gives a corner the Q of the one before it, so a sheet was up to 2 m off, and seemed to lie behind the
  ground it was in front of. A rule from issue 0052 took "behind the ground" for "drawn later" and left the mist whole there: a strip along
  each crossing.
- **Fix:** the sheet's distance comes from its depth too, by the same line (`DepthLine.h`). Both agree with the depth test, so nothing seen is
  ever behind, and that rule is gone.
- **Marks on the ground** (blood, scorch, round shadows) get no soft mist at all: they are told apart by the draw, as for the shade (plan
  0044). Small splashes that show the whole of their picture stay whole where they lie on the ground; the size of the picture tells them from
  a sheet of mist, not only how flat they lie.
- Still pictures at normal size did not show it. Look at a row of frames, and at twice the brightness.

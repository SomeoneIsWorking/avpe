---
id: 66
title: Scrolling is slow and feels bad
status: resolved
symptom: at the screen's edge and with the arrow keys the camera starts and stops late
state_items: S024, S013
tags: input,camera
created: 2026-12-29
updated: 2026-12-29
---

The same review as issue 0065: scrolling is slow and feels bad.

**Measured** as in issue 0065, the keys and the edge being the same in each version, at the middle zoom. A camera distance is the way from the camera to what it looks at.

| | 0.4.1 | now |
|---|---|---|
| speed, camera distances a second | 0.70 | 1.20 |
| until nine tenths of it, ms | 1350 to 1450 | 95 to 117 |
| goes on after letting go, ms | 330 to 370 | 185 |
| unevenness from picture to picture | 3 to 8 % | 1 to 8 % |

The game speeds the camera up by 15 a second and lets it run out by 60, made for a stick, and its speed is the same at each zoom, so from far away it is slower
still (0.52). `CameraScroll` now moves it: as fast as the zoom shows ground, at once, and without the long run. The game's own move is still called when a scroll
begins, since a tutorial counts it. It is the same at every
zoom, tried from a camera distance of 14 to 45. PC Settings has "Scroll speed", 50 to 200 %; 100 % is the new speed.

The strip at the edge that scrolls is 0.6 % of the picture now, it was 2 %: at 4K 77 pixels, and with the new speed a selection box begun near the edge ran away with the view.
In a window nothing stops the cursor at the edge, so it is 2 % there, and 0.6 % over the order bar, except while a box is drawn. Both are a share of the picture, so the
size of the screen and the desktop's scaling change nothing.

Left as it is: about once in five seconds the game itself makes one frame more, so one picture moves by two steps and the next by none. That is its frame clock, not the scrolling.

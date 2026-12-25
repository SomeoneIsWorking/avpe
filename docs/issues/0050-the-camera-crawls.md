---
id: 50
title: The arrow keys and the window's edge move the camera at a crawl on some PCs
status: resolved
symptom: with a key held or the mouse at the window's edge the view moved a few pixels a second, or at full speed, by chance
state_items: S024
tags: input,camera,frame-rate
created: 2026-12-25
updated: 2026-12-25
---

The game's camera forgets the speed it was given after each frame, speeds up in a frame that has a move and slows down in one that has none.
The program sent its moves from a timer of 16 ms. A frame at 60 takes 16.7 ms, and a call waits for the game, so on a busy or slower PC only
every second or third frame had one: the camera slowed down as fast as it had gathered speed. At 30 frames a second it was hardly seen.

`NativeCameraInput::HeldMove` now keeps the last speed for up to four frames, until the next move comes.

Seen on 2026-12-25 in the same save on the same PC: a second of the left arrow moved the view 5 pixels before and a third of the screen after.

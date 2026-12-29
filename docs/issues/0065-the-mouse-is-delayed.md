---
id: 65
title: The mouse is delayed
status: resolved
symptom: the cursor trails the hand, clicks and the selection box come late
state_items: S020, S013
tags: input,mouse,latency
created: 2026-12-29
updated: 2026-12-29
---

A review on Quiver, passed on 2026-12-29: the mouse is very delayed.

**Measured** on Linux (Vulkan, the settings as shipped, 1280x720 at 60 Hz, a mouse moved 500 times a second over eight seconds of a mission): how long ago
the hand was where a stage has it, in ms, as median / nine of ten / longest.

| stage | 0.4.1 | now |
|---|---|---|
| the game's pointer | 32.3 / 33.3 / 64.6 | 1.1 / 1.8 / 3.9 |
| the cursor in a picture handed to the screen | 21.8 / 33.4 / 64.7 | 1.1 / 1.9 / 7.7 |
| the end of the selection box in a picture handed to the screen | 56.7 / 71.5 / 79.9 | 1.5 / 3.8 / 8.5 |
| moves taken a second | 30 | 445 |

From the right button's press to the order given to the units, median of 12 each, longest in brackets: 10 ms (16) with the mouse at rest, 20 ms (32) right after a move. For 0.4.1 this was not
measured; there each such order waited two pictures and behind the moves.

From the input's turn to the picture handed over are 0.8 ms: neither the frame nor the queue to the screen was the delay. The screen's own turn comes on
top and is not in the numbers.

**Cause.** The window gave each move to the game by two calls that wait, and each is served once a picture. So thirty moves a second got through, and what
was done with a click waited behind them.

**Now.** The window only puts events into `InputQueue`, where moves that nothing came between are one, and the game's thread works it off at the start of each
picture. The mission's cursor is the system's own with the game's shape (`GameCursor`): it is where the hand is, whatever the game does, and its size follows
the HUD's, so the picture's height. The selection box ends at the hand's newest place. With a controller the system's cursor is hidden and the game draws its own.

A click goes to where the cursor was when the button went down, also while the view scrolls. Seen in the game: the arrow, the cross over an enemy and with Attack chosen, the arrow with an order's picture, the system's
own arrow in the menus and in pause, none beside the game's own after a controller's stick was moved, the arrow again with the mouse, and the same after F11 both ways.

Its height is a thirtieth of the picture's: 24 pixels at 720, 36 at 1080, 48 at 1440, 72 at 4K, whatever the display scaling is, as the drawn one was.

Measured in single runs on a busy machine. Not measured on Windows or with Direct3D; not seen: another window coming to the front.

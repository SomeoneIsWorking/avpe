---
id: 69
title: The resolution that fits the window is not called Auto and can be too small in width
status: resolved
symptom: PC Settings says "Fits the window", and at 4K the picture is drawn less wide than the screen
state_items: S019, S020
tags: graphics,settings
created: 2026-12-29
updated: 2026-12-29
---

In 0.5.0 and before. Fixed after it.

- The label reads "Auto". It was the default before, and a choice of the player's is kept as before.
- `RenderScale::ForSurface` takes the smallest multiple of 640x448 that covers the window in width and in height; up to 8, as before. It looked at the
  height only. `Settings::FitResolution` gets both sizes from the window, in real pixels, at each change of its size.

The picture's real width is 640, also with the wide view: `NativeWideView` stretches the one 640x448 frame over the whole window (issue 0025). So the width has
to do for all of it, and a wide screen gets more than before:

| window | before | now | pixels to draw |
|---|---|---|---|
| 1280x800, 1920x1080, 2560x1440 | 2, 3, 4 | the same | the same |
| 3840x2160 | 5 | 6 | 1.4 times |
| 2560x1080 | 3 | 4 | 1.8 times |
| 3440x1440 | 4 | 6 | 2.3 times |
| 5120x1440 | 4 | 8 | 4 times |

At 4K with six times the PS2's resolution a ROG Ally's graphics card needs 11.4 to 16.0 ms a frame without light and mist (plan 0044), of 16.7. A player with less to
spare has the fixed choices.

A window narrower than 4:3 gets black bars above and below, so there the height asks for more than the picture needs (800x1280: 3 where 2 would do). The rule is
kept plain; hardly anyone plays so.

## Seen

In the program, hidden, by the log's line "drawing at N times the original resolution": 6 at 3440x1440 and at 3840x2160. While it ran: 1280x800 2, made wider
only to 1920x800 3, 2560x1080 4, 3440x1080 6. A fixed choice of 2 stayed 2 at a new size, and back on Auto it followed again. PC Settings reads "Auto".

Frame times in a fight of Marine 2 (`GameRun.FromOnePlaceOn`, 30 seconds from one quick save, light, mist and finer textures on, a Radeon RX 6700 XT, nothing
else running), the same fight to the last bit in both runs: 60 frames a second at 4 times and at 6 times. After the first second no frame took longer than 16.7 ms but one at each saved picture
at 6 times. The card was busy for 6.2 to 11.7 ms a frame at 4 times and for 11.4 to 11.8 at 6 times. It lowers its clock when it has little to do, so the two do not
give the cost of the pixels; they say that there is room. No weak card was tried at 3440x1440.

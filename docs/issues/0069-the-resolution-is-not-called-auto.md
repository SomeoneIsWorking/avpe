---
id: 69
title: The resolution that fits the window is not called Auto and can be too small in width
status: open
symptom: PC Settings says "Fits the window", and at 4K the picture is drawn less wide than the screen
state_items: S020
tags: graphics,settings
created: 2026-12-29
updated: 2026-12-29
---

For after the next release. The setting's default is to be "Auto", as in the user's other ports.

1. The label "Fits the window" becomes "Auto".
2. `RenderScale::ForSurfaceHeight` looks at the height only. It should take the smallest multiple that covers the window in both directions. By arithmetic, a 640x448 picture gets 3200 of 3840 pixels in
   width at 4K, and 21:9 falls short too.

To find out first: the real width of the game's picture, also with the wide view, and what the next multiple costs at 4K.

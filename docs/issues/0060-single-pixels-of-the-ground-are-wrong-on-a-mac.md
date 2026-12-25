---
id: 60
title: Single pixels of the ground are wrong on a Mac
status: resolved
symptom: on Apple's graphics chips the ground shows faint single pixels, darker or lighter than those around them, in dotted lines when enlarged
state_items: S033, S035
tags: graphics,mac
created: 2026-12-25
updated: 2026-12-26
---

Seen in the pictures of the runs on the maintainer's M2, by Metal and through MoltenVK nearly the same pixels: in a picture of 1920 x 1344 some 900 to 6000 in
Marine 1 and up to 16,000 in the big fight; on Linux with an AMD card mostly under 100 by the same count. Hard to see at normal size, as a faint
pattern on dark rock. In 0.4.0.

**Cause, shown in the game's own draws** (every draw's colour and depth of a square of 96 x 96 pixels, after frame 1300 of the fight, on the M2 and on Linux). The ground is
drawn in layers with the same corners and the same depth. The first is opaque, the next are mixed with it (source alpha), test GEQUAL and write
the depth again; the shader rounds each layer's depth down to a whole number. The shader promises the card that it only lowers the depth
(`depth_less`). On Apple's chips the depth that the shader is given can be a rounding step above the one the card tests. The first layer writes that; for a mixed
draw the card seems to rely on the promise and to reject the pixel by its own, lower depth, and the layer is missing there. (Measured: only mixed layers
lose pixels, and only with the promise. How the card does it inside is concluded from that.)

One such pixel: after the first layer colour 59 64 100, depth 8741032. After the mixed layer still 59 64 100; without the promise 16 17 29, as around it, with the same depth.
Around that depth (over 2^23) a step of the card's number is a whole step of the GS's, so rounding down cannot hide it. The pattern repeats every
32 pixels both ways.

| fight, picture at frame 1300, M2 | wrong pixels |
|---|---|
| as in 0.4.0, MoltenVK | 16,396 |
| shader without the promise, MoltenVK | 90 |
| the same by Metal | 111 |
| Linux, AMD | 88 |

**Mended for 0.4.1**: on Apple's chips the shader no longer promises it (`rounded_depth_above` in `GSDevice.h`). Elsewhere the shader is the same; nine of nine pictures of the fight on Linux are byte for byte the
same. `ground_layer_tests.cpp` holds it with two sheets: with the promise 180 to 103,605 of 2,580,480 pixels are missing on a hosted Mac by Metal and MoltenVK, but only
where the upper sheet is mixed; without it none.

Ruled out:
- The card picking another texel than the shader at a texel's edge: the same picture with the card's filter and the shader's mixing.
- Rounding the depth of draws that only test it (the first mend, 1e84c4e): the fight's pictures on the M2 stayed byte for byte the same. Taken out again.
- Other corners or another order of corners in the upper layers: they are the same.
- The depth that is written: the same in all 96 x 96 pixels with and without the promise.

**0.4.1 itself on the M2**, one run of the fight: 89 wrong pixels at frame 1300, at the other frames 300 at most in play. The graphics card took 11.2 ms a frame
on average; three runs without the mend took 10.2 to 11.0, so a cost of the mend is not to be told from the runs' own spread. That run had 371 late
frames of 2400 (the others 6 to 15) and 58.8 frames a second: the processor ran at 1.9 to 2.2 GHz and not at 2.7 to 3.2, for the same instructions a
frame. Why it ran slower is not known, and it was not run again.

Not looked at: Marine 1 with it on an M2.

---
id: 59
title: Single pixels of the ground are wrong on a Mac
status: in-progress
symptom: on Apple's graphics chips the ground shows faint single pixels, darker or lighter than those around them, in dotted lines when enlarged
state_items: S033, S035
tags: graphics,mac
created: 2026-12-25
updated: 2026-12-25
---

Seen in the pictures of the runs on the maintainer's M2, by Metal and through MoltenVK nearly the same pixels: in a picture of 1920 x 1344 some 900 to 6000 in
Marine 1 and up to 16,000 in the big fight; on Linux with an AMD card mostly under 100 by the same count. Not visible at normal size in the still
pictures. In 0.4.0.

**Cause, shown with one draw** (`ground_layer_tests.cpp`, a sheet of triangles and the same sheet on it in another colour). The ground is drawn in layers. The shader rounds the lowest
one's depth down to a whole number, as the GS has it; the upper ones only test it, and the graphics card takes its own depth for that. On Apple's
chips the depth that the shader is given can be a rounding step above the one that is tested. Where the depth passes a whole number, the upper
layer's pixel then counts as behind the lowest, and is missing.

| depth in the GS's numbers | missing of 2,580,480, hosted Mac (M1), Metal and MoltenVK | with the upper one's depth rounded too | AMD, Linux |
|---|---|---|---|
| 20,000 to 25,000 | 180 | 0 | 0 |
| 300,000 to 375,000 | 2,373 | 0 | 0 |
| 3 to 3.75 million | 16,949 | 0 | 0 |
| 12 to 15 million | 52,920 | 0 | 0 |
| 1 to 1.25 billion | 103,605 | 0 | 0 |

**Mended** in the fork (`shader_depth_apart` in `GSDevice.h`): on Apple's chips the draws that only test the depth round theirs in the shader too. Elsewhere nothing
changes. Their programs are prepared at the start beside those of the recorded list (`KeysToPrepare`).

Suspected first and wrong: that the card picks another texel than the shader at a texel's edge. The game never has the shader mix texels in Marine 1
(451,000 draws counted), and one draw with the card's filter and with the shader's mixing gave the same picture on a hosted Mac.

Open: the game's pictures from the M2 with the change, and what it costs there.

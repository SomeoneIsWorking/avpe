---
id: 33
title: The tutorials teach the controller and cannot be finished without one
status: resolved
symptom: '"Press and hold R2, then press Square"; a step stays although the order was given; the Basic tutorial stops at the minimap'
state_items: S013
tags: tutorial,keyboard,hud
created: 2026-12-24
updated: 2026-12-24
---

Every line named pad buttons. Many steps also stayed open: their triggers read what the console's menus write down about an
order (decomp `docs/notes/tutorials.md`), and the bar gives its orders without those menus.

- `NativeTbdText` words the lines for mouse and keyboard; in the controller layout they stay the game's own.
- `MissionRecords` writes the same records for the bar's orders: minimap jump, units added with Shift, orders looked at,
  route, gathering, reinforcements opened.
- Gather (G) was missing from the bar: Predators take skulls at one place, Aliens carry bodies from one place to another.

All five played to their end on 2026-12-24 with `tools/play_product.py`, by mouse and keyboard only, each step counted. Next
Level leads from one to the next.

Found on the way and fixed: the bar named the unit under the pointer instead of the selected one, and did not show a
Predator's or Shrine's energy or the credits left in an Atmo.

The tutorials' spoken lines (`STREAMS/TUT*`) have not been listened to; they may still name buttons.

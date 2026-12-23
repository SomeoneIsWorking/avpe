---
id: 31
title: A mission's intro shows the console's HUD when the mouse moves
status: resolved
symptom: during the opening camera flight a mouse move shows a round cursor and a click the old HUD over "Press Enter to Skip"
state_items: S031
tags: hud,mouse,intro
created: 2026-12-23
updated: 2026-12-23
---

The guest shows its HUD as soon as its pointer moves or selects, and it still took both during the intro. The PC bar, which
hides that HUD, waits for the intro to end; it also flashed up for the first 1.5 s, before the skip button is registered.

`MissionIntro::Runs` now reads the guest's own flag for the whole intro. While it runs the pointer, the camera keys and the
orders are not sent, and a click skips the intro as Enter and Esc do. The first click after it first tells the guest where
the cursor is.

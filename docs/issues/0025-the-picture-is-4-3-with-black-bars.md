---
id: 25
title: The picture is 4:3 with black bars
status: open
symptom: On every wide screen the game has black bars at both sides
state_items: S019,S031
tags: rendering,widescreen,hud
created: 2026-12-23
updated: 2026-12-23
---

## Known

- The view's shape is the constant 4/3 in `GAvPCamera::SetNewViewport` (`0x001AE240`). The world is drawn in windows 0
  and 6, menus and the HUD in others, so the world can widen by itself.
- The HUD's pieces have absolute places and are laid out again after the Uplink and goals screens (issue 0023), so moving
  them to the window's edges has to be repeated then. The minimap's click area must move with its picture.
- What the game culls at the sides must widen with the view.

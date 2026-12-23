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

## Plan

The guest's 640 x 448 picture is shown across the whole window, so everything the guest draws is squeezed first by
`(4/3) / window shape`:

1. World: the aspect passed to `CMatrix::Perspective` in `GAvPCamera::SetNewViewport` (`0x001AE2C0`), and the same constant
   in `GMenuCamera` (`0x002118B0`) and `GOrdering3dDisplay` (`0x001E2EB8`). Check `GetCullingBox` (`0x001000D0`) and the
   ground drawn at the sides.
2. Menus and HUD: the 2D windows' horizontal scale, kept at the centre for menus. Text places its letters by the window's
   matrix and the letters themselves in pixels, so both need it.
3. HUD pieces at the window's edges, and the mouse, key caps and minimap clicks by the same mapping.
4. Films keep their own shape.

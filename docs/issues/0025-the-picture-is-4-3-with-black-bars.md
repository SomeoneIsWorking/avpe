---
id: 25
title: The picture is 4:3 with black bars
status: investigating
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

## How it is done

`NativeWideView`: the guest's 640 x 448 frame is stretched over the window, and what it draws is narrowed first by
`(4/3) / window shape`, at the end of each frame, so a window can change its shape at any time. The guest facts are in
the decomp's `rendering.md`.

| drawn as | narrowed by |
|---|---|
| the world | a wider projection in windows 0 and 6; culling, picking and orders follow it |
| flat meshes | their window's slot |
| letters and billboards | their packet: place and glyph boxes |
| shapes in pixels (minimap, panels) | window 7's slot; a fade or a backdrop over the whole picture is widened to it. What window 7 would drop at the sides (the minimap in the PC bar) goes through window 6 |
| the Uplink's 3D unit | window 6's slot, while that window is a panel |
| films | not: they keep 4:3 |

Key caps, menu clicks and the minimap's click area use the same mapping (`PresentedDisplay::Flat`). In missions the PC bar
spans the window; the controller's HUD stays in the 4:3 middle.

## Open

- Seen at 16:9 in the front end, the first briefing, M1 in both layouts, the pause menu, the Uplink and the Bestiary. 21:9
  and the Alien and Predator screens are not seen.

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
| flat meshes | their own matrix (`PS2ProcessVerts`) |
| letters and billboards | their packet: place and glyph boxes |
| shapes in pixels (minimap, panels) | their corners; a fade or a backdrop over the whole picture stays |
| a window over a part of the picture (briefing text, the Uplink's 3D unit) | its slot and scissor |
| films | not: they keep 4:3 |
| the title screen | not: its picture is a black 4:3 one, so both sides are drawn black too |

Key caps, menu clicks and the minimap's click area use the same mapping (`PresentedDisplay::Flat`). In missions the PC bar
spans the window. The controller's HUD and the Uplink are spread to the window's edges (`HudAnchors`): each menu item goes
to the side its place is on, and the one picture that holds all their panel frames is cut into its triangle strips. The
other menus stay in the middle.

The briefing (the user, 2026-12-23: "would look nicer if the image was aligned left and the text was centered in the remaining
space"): the picture stands at the window's left edge; the page, by its longest line, the loading sign and "Press Enter" are
each in the middle of what the picture leaves.

## Open

- Seen at 16:9 in the front end, the first briefing, M1 in both layouts, the pause menu, the Uplink and the Bestiary; at 21:9
  in the front end, M1 and the Uplink. The Alien and Predator screens, and the controller HUD's order card, are not seen.

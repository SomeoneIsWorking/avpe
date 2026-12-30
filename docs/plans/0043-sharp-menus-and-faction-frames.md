---
id: 43
title: Sharp menus and faction frames
status: done
created: 2026-12-24
---

The user, 2026-12-24, with a picture of the main menu: "see if you can improve the custom faction HUDs and maybe we can also add HD text here
and SVG panels". Mock-ups: `scratch/hud/mock-{marine,predator,alien,menu}.png`, their SVG and the scripts beside them. The SVG library is
the one the core already links (plutosvg): gradients and paths, no filters.

## 1. Faction frames

- One frame a faction as SVG files in the program's resources, ours, drawn from nothing of the films or games: steel for Marines, bronze
  blades and cut marks for Predators, a spine and ribs for Aliens. Parts: left cap round the minimap, right cap round orders and
  resources, a middle that repeats, boxes for tiles, orders (plain, lit, empty) and resources.
- Rasterized at the window's scale, again when it changes; never scaled from a smaller picture.
- The caps rise 18 units over the bar. Group tabs stand clear of the ridge; what the caps cover does not answer the world.
- Portraits stand on a lit ground, brighter for Aliens, so eggs and drones are seen (issue 0040). Health in ten steps.
- Hover, press and lit states for each box. The shop, a single unit's panel and the hints get the same frames.

Built: `tools/draw_hud_frames.py` draws the files in `bin/resources/avpe/hud/<faction>/`, `SvgArt` rasterizes and draws them. The guest
clears a layer to no colour part over 0x7F, so the portraits' ground is no lighter than that. The shop has a wider right cap.

## 2. Menu panels

The game's menu panels keep their place, size, shape and colour: its own meshes say all of it, so each faction's menu, the chosen and
the barred item come by themselves. Lists, the load and profile windows, the Bestiary and question boxes too.

Built: `MenuPanels` knows the panels by their materials. The ground stays the game's, darker and less clear, so the icons on it are
still seen; the frame's line is hidden and drawn anew from the outline of its triangles (`PanelShape`), with light on the ground.
Corners made of a few straight parts become round again. A mesh with animation frames is
blended as the game does it: a volume slider's mark is one. The Controls and PC Settings pages use the same boxes.

## 3. Sharp text

The game's letters are small pictures. Their outlines are traced from the player's own disc and drawn at the window's resolution, so
the look stays and no font is shipped. All fonts: menus, briefings, in-mission messages, the Bestiary. Colour, fade and place stay the
game's. The logos are pictures and stay.

Built: `SharpText` takes the letters out of the game's packets, `GlyphTrace` draws each once for a window's size. A letter's edge is
the line where its coverage, enlarged as a smooth surface, passes 0.54; the ink's colour is a line fitted from top to foot, the shadow
is enlarged softly. The coloured signs among the letters are only enlarged smoothly.

## 4. The device in hand

A tutorial names the keys with mouse and keyboard, and with a controller the buttons of that one, at once when the player changes.

Built: `NativeTbdText` keeps the texts that depend on the device and writes them anew. The game draws copies of them, so `CzFont::Render`
is given the right one in place of a copy with the other device's words. A tutorial's wording for a controller is the
original's; its button pictures are drawn by `PadButtons` for the controller used last, by SDL's kind of it. A short text that stood
in the middle of something keeps its middle.

A key in such a text, the player's own or one that is always the same, is drawn as the cap the menus have; for a controller the button
that starts is. In a wording it stands in braces; `TextKeys` finds its letters among those `CzFont::Render` laid out and moves the rest
of the line aside.

In Options, Controls, the picture of a PS2 pad gives way to a list of the buttons of the controller in use (`PadControlsPage`), for the
layout with the focus; the three layouts stay the game's to choose from.

## Was shown by

Pictures of every menu and of each faction's mission at 1280x720, 1920x1080, 2560x1080 and 3840x2160; the cost of a frame before and
after; the controller layout unchanged but for its text.

Done: in the releases, seen in the menus and missions of each faction at these sizes.

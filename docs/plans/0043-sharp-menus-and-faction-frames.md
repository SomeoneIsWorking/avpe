---
id: 43
title: Sharp menus and faction frames
status: in-progress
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

The game's menu boxes keep their place, size and shape and are drawn from SVG in the faction's colour (blue at the main menu), chosen,
plain and barred. Lists, the load and profile windows, sliders and question boxes too. The game's own box is hidden only where ours is drawn.

## 3. Sharp text

The game's letters are small pictures. Their outlines are traced once from the player's own disc and drawn at the window's resolution, so
the look stays and no font is shipped. All fonts: menus, briefings, in-mission messages, the Bestiary. Colour, fade and place stay the
game's. A letter that cannot be traced well keeps the game's picture. The logos are pictures and stay.

## Shown by

Pictures of every menu and of each faction's mission at 1280x720, 1920x1080, 2560x1080 and 3840x2160; the cost of a frame before and
after; the controller layout unchanged but for its text.

---
id: 27
title: A PC RTS HUD in place of the converted controller panels
status: done
created: 2026-12-23
---

The user, 2026-12-23: the prompts name keys now, but the mission still plays like a console RTS. A PC RTS such as StarCraft
has a HUD along the bottom with icons to click; this port has the controller's panels with keys written on them.

## What the player gets

One bar along the bottom of the window, the same for all three species:

| part | shows | click |
|---|---|---|
| left | the minimap | moves the camera; right click sends the units |
| middle, one unit | its name, health, status and what it does | |
| middle, several units | an icon with a health bar for each | selects it; Shift takes it out; Ctrl keeps its kind |
| right | a grid of order icons for the selection: move, attack, patrol, hold, follow, the four stances, the unit's special orders | gives the order, or waits for its target; the key and a line of explanation appear on hover |
| above the bar | the control groups in use | selects one, twice goes there |
| top right | credits, unit count, dropship time | |

Reinforcements are the same grid: a button on the bar opens the units to buy as icons with their price, without selecting a
Comm Tech first where the game's rules allow it, and never a screen with Order, Clear, Select and Exit.

The controller's order card, its d-pad, the unit panel, the key caps on them and the Uplink screen are then not shown.

A controller stays usable (the user, 2026-12-23: "Try to retain the controller compatibility, we can switch between
controller and KB&M layouts, it's not critical though"): touching one brings the game's own HUD and prompts back, with the
buttons named A, B, X and Y; touching the keyboard or mouse brings the bar back.

## How

- The port draws the bar itself and hides the game's mission HUD. Pictures are the game's own where it has them (the
  Uplink's unit icons); order icons are drawn new in the game's style. Nothing is copied from StarCraft.
- Orders call the game's own functions on the selection (`GAvPPointer::Command*`; decomp `docs/notes/menus.md` and
  `pointer.md`), so the order card need not be open and its workarounds go.
- The bar spans the window, so the world fills it too (issue 0025).

## Steps

1. [x] A mock-up picture over a real mission frame, sent to the user on 2026-12-23; the bar is built after their word on it.
2. [x] Read the selection (units, kinds, health, stance) and the orders each allows. Seen with Marines; the unit's own
   order comes from its menu, so Aliens and Predators need no table, but neither is seen yet.
3. [x] The bar with minimap, selection, group tabs, resources, order grid and hover texts; the game's panels hidden. Seen
   in M1: M, A, P, W by key and click, tile click, Ctrl+click, group tab, minimap jump, right click, reinforcements.
4. [x] The bar over the whole window (issue 0025), with a PC arrow, a red cross over enemies and a drag box.
5. [x] Reinforcements in the bar in place of the Uplink screen. R or the ship button opens the
   shop with any selection or none; it sells what the game's own ordering menu holds, with that menu's texts; a unit's
   upgrade is the arrow on its tile (Shift and its key); Enter or a click sends. Seen in the first mission of both: units
   bought and landed, an upgrade paid and worn, Thermal Vision bought. Aliens buy
   upgrades only, as in the original: seen in Alien 3, a Drone upgrade paid. A unit's second special (L1 + R1) is E beside
   Q, with its price: the Queen's egg sack grown and laying, an egg hatched.
6. [x] Portraits of the units on the tiles, in the shop and beside a single unit's name (the user, 2026-12-23: "You can
   also make portraits for units"): the game's own models, drawn on the player's machine. The game's model display is made once more behind the bar and draws each unit
   there (decomp `docs/notes/rendering.md`); a single selected unit's portrait is live. Seen with all three factions.
7. [x] Controller: buttons bound when one is plugged in, and the layout follows the device touched last. Seen with the
   virtual pad of `tools/play_product.py --pad`; not yet with a real one.
8. [x] A theme of its own for each faction (the user, 2026-12-23: "And themed UIs for factions"): blue plates for Marines,
   bronze blades for Predators, green ribs for Aliens (`MissionHudTheme`). Seen in the first mission of each.
9. [x] Right click on the minimap sends the units there, and an armed order takes its place there; Shift + right click, on
   the ground or the minimap, adds to a route that starts when Shift is released. Seen in M1.
10. [x] Stop (S): the game's own cancel message, which it has no button for. Seen in M1.
11. [x] Gather (G) for Aliens and Predators, energy beside health for Predators and Shrines, credits left for an Atmo. Seen in the
    tutorials (issue 0033).

Done: all eleven are in the releases. Not tried, as nobody here has one: a real controller.

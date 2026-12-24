---
id: 40
title: The missions after the first were never tried on the released build
status: open
symptom: nobody has seen Marine, Predator or Alien missions 2 to 7 on the port but for single looks
state_items: S031
tags: missions,campaign,hud
created: 2026-12-24
updated: 2026-12-24
---

Each mission is looked at on the Ally with `tools/play_product.py`: briefing, intro, bar, the selection's tiles, the shop with
everything it sells, a landing, F5 and F9, the win and Next Level.

## The way there

The game's own means, no change of the program: in the profile's record (`BASLUS-20147…/BASLUS-20147…`, see the decomp's
`docs/notes/saves.md`) the word at `0x118` is the bits of the missions that may be chosen (`0x07F7F7F1` for all) and the one at
`0x11C`, set to 7, shows Cheats in the pause menu's Options: Gimme $10000, Player Invulnerable, Clear Fog Of War, Cheat Win.

## Done

- **Marine 1 to 7:** all good; every unit and good has a portrait, a name and a price; the special orders that a unit has are shown.
  After the seventh, Next Level is grey and Replay has the focus.
- **Predator 1 to 3:** all good; each leads to the next. Predator 4: the mission, the shop, the save and the load are good.

## Found

- [x] A large selection stands in two rows of small tiles, whose health bars covered the names.
- [ ] The Predators' gun (PredGun) stands too high in its picture and is cut off.

## Left

- [ ] Predator 5 to 7, Alien 1 to 7, and each Predator and Alien unit alone with its special orders used.
- [ ] Alien 1: older pictures were black with a pinkish wedge at the lower edge while the camera's box on the minimap stood in the map's
  corner. Is that only unexplored ground?
- [ ] Whether a film plays when a campaign is finished without the cheats.

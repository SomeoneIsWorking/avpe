---
id: 40
title: The missions after the first were never tried on the released build
status: resolved
symptom: nobody has seen Marine, Predator or Alien missions 2 to 7 on the port but for single looks
state_items: S031
tags: missions,campaign,hud
created: 2026-12-24
updated: 2026-12-30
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
- **Predator 1 to 7:** the mission, the shop, a landing, the save and the load are good; each leads to the next.
- **Alien 1 to 7:** the mission, the bar, the save and the load are good, the upgrades where there are any; each leads to the next. The
  black ground around the start of Alien 1 is only unexplored; the yellow box in the map's corner marks a place, not the camera.

## Found

- [x] A large selection stands in two rows of small tiles, whose health bars covered the names.
- [x] The Predators' gun (PredGun) stood too high in its picture and was cut off: the model's box leaves out the gun on its bones.
  `MissionPortraits::ReadReach` now adds the bones' attachment points.
- [x] The Aliens' eggs were hard to make out in the bar's tiles; the portraits stand on a lit ground now, and
  the models get light from everywhere (plan 0043).
- [x] The picture behind the Aliens' result screen left the sides of a wide window black, the Predators' those of a 21:9 one. A flat
  picture that covers the game's whole frame is now enlarged evenly until it covers the window (`NativeWideView::BackdropGrowth`).

## Left

- [x] Each Predator and Alien unit alone with its special orders used: Predators cloak and heal; Runner, Drone (hive node), Praetorian
  (Carrier for 700 credits, Ravager for 1200), the eggs. An order the credits do not last for did nothing and said nothing; it is
  grey now and its hint says why (`MissionHudSpecials::CanPay`).
- [x] What players of another port of the game (`github.com/Adolini1715/AVP-Extinction-Port`, issues 3 and 5) ran into, tried in ours:
  - ordering for more than the money allows: with 250 credits one Brawler goes in the list and everything else is greyed;
  - a right click on the minimap sends the units there;
  - an egg hatches with Q alone, and E makes the Praetorian one;
  - the Aliens' gather order takes a second place;
  - scrolling at the window's edge: too slow in ours as well, by chance (issue 0050).
- [x] The Alien ambush south of the start in Predator 1: units sent south met two fights on the way, were hurt and earned credits.
- [x] Whether a film plays when a campaign is finished without the cheats: none can, the disc has only the three logos and the intro.
- [x] Missions 4 to 7 of each faction with the units sent across the map, seen up to the fights and the failed screen.
  - Eggs, sentry guns and machines that are set up showed Move, Patrol, Follow and Waypoints. The bar now leaves out what none of the
    selected units can follow, by the unit's own mover and weapon (`MissionHudLayout::Offers`).
  - Eggs keep Attack and the stances: told not to attack they stay shut, and Attack on an enemy in reach makes them hatch and take it.
    A sentry gun keeps Attack, the stances and Stop. Hive nodes and set-up Processors cannot be selected in the game at all.
  - The see-through shell with a picture of a boat in Alien 7 is a radio dish on its tower, a `GDecor`, while the game fades it in
    out of the fog of war. It looks the same with "Look of the world" as on the PS2.
- [x] F9 at "Press Enter to Continue" of a lost mission did nothing; it loads there now (`QuickSave::LoadsFrom`). The game unlocks the
  next mission and writes the profile only after the prompt (`GEndGameSaveProfileMenu::Process`), so a load before that lost a win.
  After a win F9 says so, goes on to the screen with Next Level and loads from there (`QuickSave::StepAfterWin`).
- [x] After F9 the first click with the mouse not moved since went to the middle of the picture: the load makes a new pointer in the
  game. A press now tells it the place first (`HostPointerInput::Press`).
- [x] A dark square beside the Processor of Marine 7: issue 0053.

## 0.4.0's packages, 2026-12-25

The Linux package on the Ally at 1080p, alone, from an empty cache: all 21 missions from the start through orders, camera, a walk over the map, save, load and the prompt at the
end, no step failed. 59.9 to 60.2 frames a second in each, 0 to 10 frames of about 3,650 later than 25 ms, none than 60; 871 MB at most. The pictures against 0.3.0's
show no fault. The first F5 in Alien 1 held the picture up (issue 0045).

The rest of the check: from an empty data folder; saves and settings of 0.3.0 taken over; the PS2's look as in 0.3.0; menus, briefing, camera and pause menu
with a virtual pad only, no order given with it; the Windows package under Wine from an empty data folder with Vulkan (the first mission of each faction, F5, F9) and with
Direct3D 11 (Alien 1). Core tests: 1318 on Linux and under Wine.

## Resolution

All 21 were gone through and what was found is fixed. None was won by play, only by the game's own cheat: that stays in the state table (S031).

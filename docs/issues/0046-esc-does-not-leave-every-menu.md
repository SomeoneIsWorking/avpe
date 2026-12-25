---
id: 46
title: Esc and a click on "Back" leave every menu
status: resolved
symptom: Esc did nothing in the Bestiary's stats and in Pause Time; a click on the word "Back" chose the row in focus
state_items: S024
tags: input,menus
created: 2026-12-25
updated: 2026-12-25
---

A menu counts as open when it owns the calls for up, down, left and right. The Bestiary's stats and a pause's Pause Time have nothing
to choose and own none, so Enter and Esc were taken for a mission's keys. When no menu is open, `NativeMenuInput::Apply` now gives the two
keys to the item that is drawn with them on the screen (`PromptFrame::ItemForAction`), and only then to the mission.

A click found the key's cap but not the word that goes with it; in a menu it then stood for Enter on the row in focus. Now it finds both.

Tried by keyboard on 2026-12-25, each left with Esc: campaign list, Load Game, Tutorials, Options with Audio, Controls and PC Settings, the
Bestiary's lists, pages and stats, Extras and Credits; from a pause Save, Load, Bestiary, Options with Pause Time, Cheats and PC Settings,
Restart, Quit and the pause itself. By a click on the word: Options, Extras, Credits, the Bestiary's page and stats, Pause Time, the pause.
A controller does not go through this code. Tried on 2026-12-25 with a virtual one: Start closes the briefing and then pauses, and Y, the
game's own Back button, leaves Cheats, Options and the pause one by one until the mission goes on.

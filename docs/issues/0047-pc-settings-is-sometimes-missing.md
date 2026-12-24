---
id: 47
title: Options always has its PC Settings
status: resolved
symptom: now and then Options opens without "PC Settings"; opening it again brings it back
state_items: S024
tags: menus,threads
created: 2026-12-25
updated: 2026-12-25
---

`SettingsPage` has the game make the item in two steps: create it, then place, name and show it. The host thread handed over the first
step and only afterwards emptied the list of wanted calls. When it was late, the game had already asked for the second step, and that was
emptied too: the item existed, had its name and was never shown. Seen once in about 25 openings on a busy PC.

The list is now taken while the guest stands still (`TakeWanted`), and an item that is still not there or not shown after half a second is
asked for again, which also covers a call dropped because the menu was not the active one for a moment.

With a delay of 80 ms put after the hand-over, the old way lost the item 4 times out of 4 and the new way never (4 of 4).

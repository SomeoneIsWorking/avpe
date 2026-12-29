---
id: 68
title: The controls surprise a new player
status: resolved
symptom: a review calls the controls a mess
state_items: S013
tags: input,controls
created: 2026-12-29
updated: 2026-12-29
---

The same review as issue 0065, of 0.1.0 on Linux. The first two tutorials were played to their end and the first Marine mission was begun and a later one's fight fought by mouse and keyboard, doing only what the game says.

**Fixed since 0.1.0**, before this: scrolling at half the speed at 60 pictures a second, the first click after a load lost, Esc in every menu, orders shown that the chosen units cannot carry out.

**Fixed now**

- the delay of mouse and scrolling (issues 0065, 0066)
- keys pressed in a row: only the first counted, so 1 and Space right after Ctrl+1 did nothing. Up to eight wait now (`NativeUnitCommands`)
- a right click right after a move went to where the mouse was two pictures later
- Space after a battle did nothing, and a message in the middle of play was answered by any click (issue 0062)
- a key held while the window lost the focus stayed held
- a selection box begun near the screen's edge scrolled the view away (issue 0066)
- in full screen the cursor could leave to a second screen at the edge that scrolls

**Left, a matter of taste**

- A is Attack and W Waypoints, as in StarCraft; WASD does not move the view. Every key can be changed under Options, Controls, in the main menu only
- no key chooses all units at once; Backspace goes to the base and Space to the battle
- four control groups, as many as the game has
- a click on empty ground lets the chosen units go
- the tutorials' lines fade out and come again, and the first tutorial keeps the ring at the place of an earlier step while its line asks for another place, both as on the PS2

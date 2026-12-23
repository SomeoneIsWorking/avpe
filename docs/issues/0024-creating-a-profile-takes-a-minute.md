---
id: 24
title: Creating a profile takes about a minute
status: open
symptom: "Creating Profile... Please do not close the game." stands still, scene frozen, for about a minute
state_items: S015,S016
tags: profile,save,performance
created: 2026-12-23
updated: 2026-12-23
---

Seen once, on 2026-12-23, on a PC under heavy load: between 50 and 70 seconds. Not measured otherwise, so how much of
it is the PC's load is unknown.

## Next

Time it once with nothing else running (`build_turn.py --alone`), as host time and as guest frames, before looking for a
cause. The game writes the profile, four padded save slots and the icon files through the emulated memory card
(issue 0007).

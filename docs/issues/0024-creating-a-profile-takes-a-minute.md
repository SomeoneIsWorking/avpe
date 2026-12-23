---
id: 24
title: Creating a profile takes about a minute
status: resolved
symptom: "Creating Profile... Please do not close the game." stands still, scene frozen, for about a minute
state_items: S015,S016
tags: profile,save,performance
created: 2026-12-23
updated: 2026-12-23
---

Seen once, on 2026-12-23, on a PC under heavy load: between 50 and 70 seconds. Not measured otherwise, so how much of
it is the PC's load is unknown.

## Cause and fix

The game wrote about 2 MB through the emulated memory card, at a card's speed. Its saves are ordinary files now (plan 0029).
Two more waits went with it: the message stayed three seconds by the game's own rule, and writing a mission's save spent ten
seconds in two searches on the emulated processor, which the PC does now with the same result.

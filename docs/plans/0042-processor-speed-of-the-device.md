---
id: 42
title: The game's code runs at the speed of the device's processor
status: in-progress
created: 2026-12-24
---

The user, 2026-12-24: "I just meant processor speed should match the device it is on and if it causes bugs then we fix those".

The dynarec already runs the game's code on the device's processor, but the core counts how long it would have taken on the PS2's
and stops a frame there. That limit goes: a frame's work takes the time the device needs. The game's clock, sound and films follow
real time, and the rules keep their 30 turns a second (plan 0038). A raised fixed cycle rate is not the answer, it is the same limit
further away. Bugs that come from this are fixed at their cause.

Not part of it: replacing the vector units, the sound processor or the game's functions with native code. That happens only where a
measurement shows the device itself is too slow.

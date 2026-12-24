---
id: 42
title: The game's code on the PC's processor, without the console's
status: planned
created: 2026-12-24
---

The user, 2026-12-24: "I don't think we should use emulated processor". Static recompilation stays ruled out, so the game's code goes on being
translated while it runs (the dynarec). What goes is the model of a PS2 processor around it.

Bugs that come from it are fixed, not answered by going back ("If PC processor causes bugs then we should simply fix them").

## Order

1. **No PS2 clock for the game's code** (with plan 0038). A frame's work takes the time the PC needs. The game's clock, sound and
   films follow real time. No raised cycle rate as the way out: it is the same limit further away.
2. **Waiting is native.** Spins, finish polls and sleeps of the game become waits of the PC, found by their addresses in the decomp.
3. **Hot functions are native,** in the order measurement gives, each compared with the original (dynarec-overrides).
4. **The vector units and the sound processor:** first find out what the game runs on them, how much of the host's time that is, and
   which of it our own code could replace. Not planned further before that is known.

Each step keeps the game's rules the same as before it, shown by the comparison runs of plan 0038. The arm64 work (plan 0041) needs
less of the old model the further this goes; look at its scope again before starting it.

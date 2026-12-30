---
id: 37
title: Code prepared ahead of play, on the player's device
status: planned
created: 2026-12-24
---

The user's direction for every port on a recompiler, 2026-12-24, passed on by the fedora session: at setup, on the player's
device and from their own disc, the port's recompiler translates the code on a list the port ships, and keeps the result
between starts. The JIT stays for the rest. Rules: the dynarec-port skill; the first such plan is x86port's
`docs/plans/0003-prepared-code.md`. Nothing is built before the open work and the measurements below.

## The list

One file for SLUS-20147, made from our own runs: addresses reached, how hot each is, facts seen, such as a jump that always has
one target. Never code or bytes of the game. Sessions merge. Our own builds record; players' copies record and send nothing.

## What the PCSX2 core does now

Read in the fork's source, not measured.

- **Nothing is kept.** The EE, IOP and VU recompilers and the VIF unpackers write into 305 MB of memory of the process and never
  to a file. Every start translates all of it again, a block or VU program at a time, when it is first reached.
- **EE** (`recRecompile`): one block up to the next branch, on the thread that runs the game, into one buffer with one write
  position and static state, so it cannot run beside the game as it is.
- **What an EE block depends on besides the game's code:**
  - host addresses: the memory area is mapped where the system puts it, and code, data and helper functions are named by address;
  - settings of rounding, clamping, speed hacks and game fixes, and the processor's features;
  - our own hooks, whose calls are written into the blocks (`NativeEeExecutionHooks`);
  - page protection: a page that also holds data gets blocks that compare themselves with the game's bytes at each run. The
    bytes are inside the host code, one more reason never to ship a result;
  - loads and stores that faulted once are patched in place, from a table beside the code (`vtlb_AddLoadStoreInfo`).
- **VU** (`microVU`): programs are found by the bytes of VU memory and the pipeline's state at entry, not by address alone, so a
  list for them needs a hash of the program and that state.

## Two ways, the smaller first

1. **Translate the list at every start.** Keep nothing. During the start or a load, where the game waits anyway, translate the
   listed EE blocks as soon as the executable is in memory; later the VU programs met before. It needs a part of `recRecompile`
   without its side effects (deferred calls, the entry point, the loader's hooks), and care that a block translated early
   protects its page as one translated late does. No file, no versions to match.
2. **Keep the host code.** On top of that: a list of places to correct in each block, or a fixed place for the memory area, with
   a fallback when the system refuses it; the block, link and fault tables saved with it; and a key of the game's file, the
   build, the processor's features, the settings and the hooks. It changes the emitter's every use of an address, across EE,
   IOP and VU, and has to be carried through each update from PCSX2.

Heavier optimisation over whole functions is a third step, after either: the EE recompiler has no such passes now.

The first way meets the direction's aim, no translation in play, but not its words, "keeps the result between starts". Which
one is built is decided by the measurements.

## What is known since

No pause of translation was found in play. In 0.4.0 all 21 missions were played from an empty cache on the Ally: 0 to 10 of about 3,650 frames later than 25 ms, none than 60 (issue 0040); the start takes
1.6 seconds (plan 0042). So a player would hardly notice this plan; it is held for the user's word whether to drop it.

## To measure, in runs made for another reason

1. Blocks and VU programs translated from the start to five minutes of a mission: number, time in all, and the longest time in
   one frame. The start's work now runs without a speed limit (issue 0034), so count the start and play apart.
2. Whether pauses in play are translation at all. One stall of 0.64 s was seen once, with no cause found.
3. Time to translate the whole list in one go, in a test without the game's code in it.

If the list takes a fraction of a second, the first way is enough and the second gains nothing a player notices.

## Done when

- [ ] the three measurements are in this file and a way is chosen
- [ ] the list is recorded, merged and shipped, and holds no game code
- [ ] a start with it translates nothing on the list during play; a missing entry costs time and never correctness
- [ ] it is made again when the build, the disc, the processor or the settings change
- [ ] it can be deleted at any time and is in no package

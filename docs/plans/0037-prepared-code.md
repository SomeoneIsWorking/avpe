---
id: 37
title: Code prepared ahead of play, on the player's device
status: dropped
created: 2026-12-24
---

The user's direction for every port on a recompiler, 2026-12-24, passed on by the fedora session: at setup, on the player's
device and from their own disc, the port's recompiler translates the code on a list the port ships, and keeps the result
between starts. The JIT stays for the rest. Rules: the dynarec-port skill; the first such plan is x86port's
`docs/plans/0003-prepared-code.md`. Nothing is built before the open work and the measurements below.

**Not worth it for AVPE**, decided by the measurements of 2026-12-30 below. Nothing was built.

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

## Measured, 2026-12-30

Each block, VU program and VIF unpacker was timed as it was translated, in 0.6.0 with counters that are thrown away again, on a Ryzen 7 5700X with an RX 6700 XT at
1280x720. Two sessions, each from an empty cache in one process: the start, Marine 1 for four minutes with orders and camera moves, quick save and quick load, Alien 1 and
Predator 1 for a minute each, then the big fight. The intros were skipped. All but some 3 ms is on the EE's thread. Where the sessions differ, both have their number.

| phase | EE blocks, first time | time in all | most in one picture | again | pictures later than 20 ms | of them in time without translation |
|---|---|---|---|---|---|---|
| program start to title, 5.3 s | 28,755 | 205 ms | 96 ms | 2.8 ms | 13 / 11 | 6 / 7 |
| title to Marine 1, 2.3 s | 8,190 | 110 ms | 31 ms | 1.4 ms | 4 / 3 | 2 / 2 |
| its first 60 s | 3,077 | 60 ms | 8.6 / 7.4 ms | 1.1 ms | 1 / 1 | 1 / 0 |
| the next 180 s | 106 / 145 | 5 ms | 1.0 / 0.8 ms | 3.6 ms | 7 / 4 | 0 |
| quick load, 0.4 s | 678 / 646 | 10 ms | 2.6 ms | 0.4 ms | 1 / 1 | 0 |
| the 10 s after it | 4 / 8 | 0.1 / 0.3 ms | 0.1 ms | 0.2 ms | 0 | 0 |
| Alien 1: load, then 60 s | 1,290, 580 | 25 ms, 13 ms | 9.5, 3.3 ms | 1 ms | 2, then 2 / 1 | 1, then 0 |
| Predator 1: load, then 60 s | 720, 970 | 11 ms, 21 ms | 2.2, 3.2 ms | 1.5 ms | 1, then 14 / 1 | 0, then 1 / 0 |
| the big fight, 40 s | 4,580 | 102 ms | 6.4 ms | 0 | 1 / 1 | 0 |

- The rest of a session: IOP 4,074 blocks in 10 ms, nearly all at the start; VU 12 programs in 3 ms, the longest 1.6 ms, none in play; VIF 121 unpackers in 0.9 ms.
- A block takes 14 us in play. The longest in play took 0.6 ms. The 41 ms of the start's longest are one block, the one at the game's entry point, with what the
  program does there; it would stay.
- **The whole list in one go** (the third measurement): the first translations of a session, 55,600 in all, take 0.61 s here: 3.9 billion instructions, 2.5 billion
  cycles. Some 1.8 s on a processor three times slower.
- "Again" is code translated a second time after a write to its page: 1,630 blocks, 15 ms a session.
- The graphics pipelines and shaders are not in this. They are built at the start, 380 in 1.1 s on threads of their own, and 11 of the start's late pictures have some. None in play.

**A processor three times slower** (weak laptop, Steam Deck class), reckoned from the EE thread's own time for each picture, without the limiter's wait. How many
pictures take it more than 20 ms, and the longest, now and with all of the first translations done before:

| | pictures | now | prepared | longest now | prepared |
|---|---|---|---|---|---|
| Marine 1, first 60 s | 3,598 | 14 / 34 | 10 / 30 | 39 / 37 ms | 34 / 34 ms |
| the next 180 s | 10,797 | 1 / 4 | 1 / 4 | 28 / 34 ms | the same |
| Alien 1 | 3,628 | 0 | 0 | 19 ms | 16 ms |
| Predator 1 | 3,618 | 12 / 2 | 11 / 2 | 25 / 31 ms | the same |
| the big fight | 2,420 | 188 / 327 | 178 / 318 | 46 / 43 ms | 31 ms |

**Steady speed.** In the fight the EE's thread takes 35% of a core here, a fifth of that the limiter waiting for the clock. Half of the thread's time is translated
code, a sixth of a core; the VU's thread has 12% of one, nearly all translated. So 60 pictures a second are held with much to spare. At a third of the speed the fight's
usual picture takes 13 ms of the 16.7, and one in six to eight is late: by the code's steady cost, which preparing it does not change.

## Why it is not worth it

- On this PC one picture in both sessions' play was late by translation, by 6 ms; another passed the 20 ms by a hair.
- On the slow processor some pictures would be late by it, so it is not nothing: four in the first minute of a mission, about ten in 40 s of the big fight. That is few
  beside those that are late anyway. The longest ones, 5 to 15 ms shorter with the code prepared, are in the first quarter of a second after a load. The usual picture gains nothing.
- The first way moves time and saves none: each start would translate up to 0.4 s more here, over a second on the slow one, against 1.6 s for the whole start on the
  Ally (plan 0042). Per mission or in the background it would cost less, for the same small gain.
- The second way could save at most 0.2 s of the start and 0.1 s of the first load here, three times that on the slow one. That does not pay for changing every use of an address
  in three recompilers and carrying it through each update.
- Play agrees: in 0.4.0 all 21 missions from an empty cache on the Ally had 0 to 10 of about 3,650 pictures later than 25 ms, none than 60 (issue 0040).

**What would bring it back:** a player's log or a device with pauses in play that are translation; a recompiler that takes much longer for a block, as one that optimises
whole functions would, for which prepared code is the condition; or a system that forbids making code while the game runs. If a slow processor is to hold 60 in the big fight, the work is the
steady cost of the EE's code, not this plan.

## Done when

- [x] the three measurements are in this file and a way is chosen: neither
- [ ] the list is recorded, merged and shipped, and holds no game code
- [ ] a start with it translates nothing on the list during play; a missing entry costs time and never correctness
- [ ] it is made again when the build, the disc, the processor or the settings change
- [ ] it can be deleted at any time and is in no package

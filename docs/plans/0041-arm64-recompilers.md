---
id: 41
title: Recompilers for arm64, for the Mac first
status: done
created: 2026-12-24
---

The user wants the port native on arm64, not under Rosetta (2026-12-24, passed on by the fedora session). It comes after plan 0038
(60 frames) and Windows (plan 0039). The same work opens Android later.

## Prior art

Read through git on 2026-12-24. Nothing was built or run, so what a project says of itself is marked as its claim.

| project | licence | covers | base against ours (`e1dd0a085`, 2026-08-24) | verdict |
|---|---|---|---|---|
| [isztldav/pcsx2](https://github.com/isztldav/pcsx2), tip `c89cb8ae0`, 2026-07-06 | GPL-3.0+ | EE, FPU, MMI, IOP, VU0/VU1, COP2 macro mode, fastmem; about 22,800 lines in `pcsx2/arm64/`, about 3,500 outside (3,230 of them tests) | `fd46054fb`, 130 upstream commits behind | **the base**, up to the cut below |
| [ARMSX2](https://github.com/ARMSX2/ARMSX2), active, 3.0.5 | GPL-3.0 | all of it, the most complete and most tested (their claim); Mac, Linux, Windows, Android, iOS | newer than ours; about 70,000 lines in `pcsx2/arm64/`, much changed elsewhere | **code not taken** |
| [pontos2024/PCSX2_ARM64](https://github.com/pontos2024/PCSX2_ARM64) | no licence file | no native recompilers in its `arm64/`; ARMSX2 began from it | old | not used |
| PCSX2 upstream | GPL-3.0+ | VIF only, still so on 2026-12-24 | 542 commits ahead of ours | fixes to its x86 recompilers since our base are wanted |
| [PCSX2 pull request 15007](https://github.com/PCSX2/pcsx2/pull/15007) | GPL-3.0+ | a dynarec that keeps all guest registers in memory (a reviewer's words) | closed, refused | not used |

### Where the code came from

- **isztldav.** From 2026-06-04 on, small steps written out from PCSX2's own x86 recompilers, with a test for each group of
  instructions and a plan and progress file. Neither its files nor its messages name AetherSX2. Written with an AI agent.
- **ARMSX2** took isztldav's work in, and replaced it on 2026-07-19 with the recompilers of a project named yaps2. Commits of
  July 2026 by yaps2's author say that AetherSX2's shipped program was disassembled and compared: `bdefb9faf` ("verified against the
  3606 build disasm"), `738df26e7` ("AetherSX2 4248 parity"), `6ed6c46d0`, `4fb25f230`, `81f683a24` (names a Ghidra ledger).
  AetherSX2 was closed source. That is no proof of copied code, but it is the sign on which we do not take a fork's code.
- **isztldav's commits of 2026-07-05** port parts from yaps2 and ARMSX2, by their own messages: `98a1b328a`, `2ff13e033` (fastmem),
  `bab7a4170`, `5fdca929c`, `00d33844d`.

## Choice

Take over isztldav's recompilers as of `1a68703cc` (2026-06-28), with authorship kept, into our PCSX2 fork only; never into the MIT part.
From later commits only those that do not port from the other two (`9462a0409`, `37d4131a4`, `4d3002778`). What the cut leaves
out, first of all fastmem, we write from the x86 recompiler. Its MetalFX and other Metal changes stay out.

Writing our own from nothing would repeat about 20,000 lines that exist, are licensed for it and follow the code we already run.

The review below settled `acdcc8a9e`: it comes from ARMSX2 and is not taken.

## Steps

1. Done 2026-12-25: review the code at the cut, file by file, against the x86 recompilers (below).
2. Done 2026-12-25: the instruction parts brought in with their authorship, the block compilers of both processors written from x86,
   the faults below mended. Upstream's later fixes to the vector units (`4102a0bd2`, `62a79afff`, `d20a95c38`, `ebaf0a9a5`, `2fb06a920`,
   `ec637ff97`) are in the arm64 code only; the others are plan 0045.
3. Done 2026-12-25: tests for each unit, and the console's own ROM up to its picture (below).
4. The game on the Mac: the first missions, the same steps and pictures as on Linux, then its cost.
5. The Mac package, signed as the other ports' are.

## Tests

`.github/workflows/arm64-check.yml`, started by hand, runs them on arm64 Linux, x86-64 Linux and an arm64 Mac, without any file of the game.

- **Main processor** (`ee_block_tests.cpp`, `ee_program_tests.cpp`): each instruction against the interpreter; float instructions against
  what x86's recompiler does, for the interpreter differs from both. Changed code, links between blocks, exceptions, waits, hooks.
- **Second processor** (`iop_program_tests.cpp`): against its interpreter.
- **Vector units** (`vu_program_tests.cpp`): 469 cases, single instructions, random programs, branches and loops, as programs and as instructions of
  the main processor. The outcome has to be x86's, held as checksums in `vu_expected.inl`. Sixteen programs are not compared;
  the test names each with its reason: NaNs, and two faults of x86 that upstream has mended.
- **The whole console** (`console_rom_tests.cpp`): OpenPS2BIOS starts without a disc and asks for one, in the software renderer. On arm64 Linux the
  picture is the same file, byte for byte, as on x86-64.

The tests found one fault more in the code taken over: the constants of the arc tangent (`EATAN`) stood in the wrong order.

**The game** (`game_run_tests.cpp`, by hand only: it needs the disc) played steps from a file, without a window; since plan 0047 commands lead it there. By the PS2's clock x86 repeats
itself: every 60 frames the main memory's checksum and the cycle are the same in two runs. So arm64 is held to that. Under qemu on 2026-12-25,
in the software renderer:

- Start, films, title, new profile, menu, Marine 1, an order, a quick save: the same to the last bit and cycle at each of the 38 marks up to
  frame 2280. Then a quick load, which reads the date of the save: from there x86 differs from itself too. The load and the orders after it
  look right.
- The big fight of Marine 2, loaded from a player's save made on x86: the same at all 60 marks, up to frame 3600. A save made on arm64 loads on x86.
- Two faults showed only this way, both with a test now: the time of reading the status register was counted earlier than on x86, and the
  waiting second processor stopped where x86 goes on to its next event. Neither was visible in play.
- For the comparison x86 is built with one rule of arm64's: a block does not end where another begins (below, the size of the computer's pages).
- qemu is too slow for the game's time, and the port then lets the game draw fewer frames; `FramePace::IgnoreHost` turns that off for such a run.

Not there: fastmem, `FpuMulHack` and `GoemonTlbHack` (other games'), breakpoints on memory.

## Review of the cut (2026-12-25)

By reading only: nothing was built or run, so every fault below is one read in the code, not one seen. The test of each unit against
the interpreter (step 3) has to show it. x86 files are those of the same commit. "Lines" are the file's at the cut.

### Origin

- `acdcc8a9e` is ARMSX2's: it carries the macro `ARMSX2_ENABLE_EE_HOTPATH_DIAGNOSTICS` and code for iOS. 1,294 of the 4,309 lines of
  `aR5900.cpp` at the cut are still its author's: constant propagation, the cache of guest registers, the jump to a known next block.
  No other file has any. `656796423`, `dde553ba2` and the cache part of `545f48231` build on it. None of this is taken; it is written
  from `iCore.cpp`, `iR5900.cpp` and `iR5900Templates.cpp`.
- The rest is isztldav's, with 42 lines by archie2x in `aVU.cpp` and `aVU_Compile.inl`. Its comments name only PCSX2's x86 files. A search of the
  arm64 code, tests and port notes for the other projects finds nothing else. That does not prove an origin, but nothing speaks against it.
- `9462a0409` (an event test after ERET and EI) and `4d3002778` (FPU as in x86) are clean and wanted. `37d4131a4` (FlushCache skipped) needs
  the constants, so it is written with them.
- No network, process or file access, but for debug switches read from the environment, which stay out.

### File by file

| part | lines | against x86 | verdict |
|---|---|---|---|
| `aR5900.cpp`, block compiler | 4,309 | no list of blocks, no liveness, the ARMSX2 part woven in | **written by us**; taken from it: dispatchers, page protection, COP2 transfers and waits for VU0, DI, traps, decoding |
| `aR5900Analysis` | 601 | copy of the COP2 passes; no backward pass over registers | take, without the dump |
| `aR5900Arith`, `MultDiv`, `Branch`, `MMI` | 2,551 | same results; an overflow wraps, as in x86 | take |
| `aR5900LoadStore` | 422 | same results; no fastmem | take, fastmem by us |
| `aR5900FPU` | 1,090 | default mode follows the interpreter, full mode x86 | take with `4d3002778`, then faults 3 and 4 |
| `aR3000A` | 1,266 | instructions right; dispatcher in C++, registers in memory, no wait loops | take the instructions, **block part by us** |
| `aVU*` | 11,211 | close translation; faults 5 to 7 | take, about 770 lines of debug harness out |
| `AsmHelpers`, `Vif_*`, `RecStubs` | | one changed comment line each | ours stay; `RecStubs` goes when the VU part is in |
| `arm64_emit_test.cpp` | 3,118 | 240 tests with written-out expectations | take; our block tests are new |
| outside `arm64/` | | `FASTJMP_RETURNS_TWICE`, `intExecuteOneInst`, `iopExecuteOneInst`, choice of the recompilers, CMake | take; nothing of its GS, Metal, Qt or workflow changes |

### Faults

Each is fixed on the way in, with a test that fails without the fix.

1. **Changed code stays in use (EE).** `recClear` takes its size as bytes, the callers give words: after a change of the TLB only the
   first of four KB is cleared. It also clears only the entries inside the range, so a block that starts before it and reaches into it stays.
   Our deferred guest calls clear one word and depend on this.
2. **The same for the IOP**, where every store clears the one word it writes: code changed in the middle of a block stays old. x86 looks
   up the blocks that cover a range. Both need its list of blocks (`BaseblockEx.h`).
3. **FPU, default mode**: ADD and SUB lack the PS2's guard-bit mask (1.0 - 2^-26 gives 0x3F7FFFFF, x86 0x3F800000); DIV and SQRT round
   to zero where x86 rounds to nearest; RSQRT of zero takes the wrong sign. `4d3002778` states it repairs the first and the last; the
   rounding has to be checked with it.
4. **FPU, small**: `CFC1` returns the control register without its fixed bits; `FpuMulHack` is not there.
5. **VU, clamping**: `FMINNM`/`FMAXNM` turn a signalling-NaN pattern, on the PS2 a huge number, into -max; x86 gives +max. The same in SQRT.
   Default mode, values loaded from memory.
6. **VU, a conditional branch in a delay slot** compares 32 bits of a 16-bit register: -1 counts as 65535.
7. **VU, small**: the default NaN has the other sign on arm, so the sign flag can differ; a comparison with NaN misses the overflow flag.
8. **Interpreter steps count the PS2's cycles.** An instruction without a generator ends the block and goes through
   `intExecuteOneInst`: MADD and its kin, the moves of HI1/LO1, QFSRV, the SA register's, PREF, SYSCALL, EI, ERET, `MFC0 Count`. For our clock
   (plan 0042) such a step has to count as part of a block, and the frequent ones need generators.
9. **Missing in the block compiler**: the skipped timeout loop, the film-end pattern (`skipMPEG_By_Pattern`), patches,
   breakpoints, an event test after a read of a timer, the end of a block where a known one begins. `GoemonTlbHack` is for another game and stays out.
10. **To check in VIXL**: `armEmitCall`/`armEmitJmp` compute the distance before the scope that may emit a pool; if one is emitted there, the
    jump goes astray. `ArmConstantPool` checks for 8 free bytes and writes 16. Both are upstream's own code.

Upstream has since fixed faults that the arm64 code copied: `4102a0bd2` (mask of the flag hack in the state compare), `62a79afff` (width of
`xgkicklastcycle`), `d20a95c38` (order of the FBRST reset). Not in the arm64 code, by reading: `29ea20f06` (LWR). Which
of the others x86 took is in plan 0045, and `upstream_fix_tests.cpp` runs on arm64 too; the interpreter's (`1dff55d64`, `6d05c7ef1`, `d015b27b9`, `be8d00ac3`, `d2bb32f5c`) matter
to step 3, for the tests compare with it.

### Our own changes that reach into the x86 recompilers

| change | x86 | on arm64 |
|---|---|---|
| `NativeEeExecutionHooks` | a block starts at a hooked address, and before the instruction all registers go to memory and the hook runs; also in `recJR` | same place in our block compiler; hooks change registers, so cached ones and constants are dropped after it |
| `GuestClock`, one cycle a block | `scaleblockcycles_calculation` | `recScaleBlockCycles`, also used by the waits for VU0, and fault 8 |
| `EECallShuttle` | `TryCompleteDeferredCall` at the start of `recRecompile`; `recExecuteUntil` in the provider | the same two; depends on fault 1 |
| `NativeBiosTrace` | the skipped FlushCache; import calls of the IOP | with the constants; import calls go through the interpreter, which has the trace |
| `NativeIopReturnSites` | first thing in an IOP block | same |

The 60 frames, `TextureGate`, `DrawListWait` and the game's screens act through the hooks and need nothing of their own. The changes in `R5900.cpp`,
`Counters.cpp`, `VMManager.cpp` and `IopBios.cpp` are the same for every processor.

### What is left, by part

- Take over and bring to our base, with authorship: about 20,000 lines, 3,100 of them tests. Small conflicts.
- Write from x86: the EE's block compiler with constants, register cache, list of blocks and linking (the largest part, some 3,000 lines); fastmem
  with its backpatching (about 700); the IOP's block part (about 500); generators for the instructions of fault 8 (about 400).
- Fix: faults 3 to 7, a few lines each.
- Block tests against the interpreter for each unit, and a hand-started run on arm64 Linux and an arm64 Mac.

### Doubts

- Two of the parts, the instruction files and the VU, were read by helper agents. Read again by the main reviewer: the clamping, the branch
  in a delay slot, both notes of fault 10 and the COP2 transfers.
- Speed is unknown. Until the register cache is written, every guest register lives in memory.
- A Mac has pages of 16 KB, not 4: more code shares a page with data, and more blocks check themselves each time they run.
- arm and x86 differ in NaNs; the tests will show how much of that a game could see.

## On a real Mac (2026-12-25)

The jobs of `packaging/macos/job.sh`, one at a time. `$M` is `/mnt/Boy/avpe-arm64` on the PC they are sent from. Results lie in
`~/agents/queue/<job>/results` for a week.

| job | state | result |
|---|---|---|
| `marine` | `20261225-100107-avpe-0c3f`, exit 0, before the merge of 0.3.0 | the same memory as arm64 under qemu, 30 of 30 marks |
| `wakes` | exit 0 | below |
| `fight` | `20261225-114418-avpe-ce97`, exit 0, with 0.3.0 and the three changes below | below |
| `renderers` | `20261225-120131-avpe-d659`; four of its six runs whole, the fifth stopped at frame 3180 for a busy Mac (exit 75) | plan 0039, "Light and mist on a Mac": Vulkan is the Mac's first choice now |
| `save` | `20261225-122626-avpe-3f8e`, exit 0, through MoltenVK; one before it was stopped for a busy Mac | after the load squad and view are as they were saved, and orders are followed; 60 frames a second but for the stops of plan 0039; at most 988 MB, heat 0 |

The fight, by Metal at three times the PS2's resolution, without light and mist (the graphics card needs 3.0 ms a frame):

- **By the PS2's clock the Mac gives the same memory as x86**, 60 of 60 marks, where x86 is built with the same rule for blocks (see below).
- **At the game's speed it holds 60 frames a second through the fight.** Late frames: 42 at the start, 5 at a load (1260), single ones at 480, 540,
  600, 1080 and 3060, and 13 by frame 2160, the longest 232 ms. The processor's threads together are busy for 0.7 to 1.4 s a second.
- The 13 late frames: in that second the program did its usual work (5.05 thousand million instructions, 0.6 s busy; the seconds beside it 4.7),
  but 1.7 s went by and an instruction took 40 % more cycles. The two unthrottled runs by Metal have no late frame there. So something outside
  held it up; **what, that log does not say**. Since then each late frame in the log says how long the program worked, waited for a processor
  and read from the disk; what is left it slept.
- As fast as it goes: 3900 frames in 29.9 s, 100 to 150 a second in the fight, the longest of most stretches 12 to 24 ms.
- Memory at most: 768 MB at the game's speed, 775 MB as fast as it goes, 677 MB by the PS2's clock in software. Before each frame's work was handed
  over it was 1.2, 1.9 and 2.9 GB. Heat 0 throughout.
- The film of Electronic Arts, frames 180 to 360: 60 frames a second, 38 before.

**These jobs were not silent**: the tests' setting for no sound had a name the core no longer reads, so they opened the Mac's sound output. Mended;
the old `tests.zip` is out of use, and a run's log must not say "Creating Cubeb audio stream".

### What was changed for it

- **A sleep ends on time.** A sleep of 12 ms took 55 ms on this Mac, 99 at the longest: macOS puts timers off for a program that is started without
  a window. By a kqueue timer with `NOTE_CRITICAL` (`PreciseTimer` in `common/Darwin/DarwinMisc.cpp`) it takes 12.0, 70 at the longest. Players
  were hit less: on a hosted Mac an app with a window wakes after 16.2 ms, 22.6 at the longest, and by the new timer after 12.0. A higher class of
  thread or an activity helps the app with a window (13 ms), not this program (54). It is not App Nap: hidden for 45 s the app is no later.
  The check is `packaging/macos/wakes.sh`. PCSX2's own `SleepUntil` also ended at once on Apple silicon: its two time factors were changed round.
- **Metal hands its work over each frame** without a window too (`GSDeviceMTL::BeginPresent`), as Vulkan does.
- **A film no longer keeps a whole processor busy.** Its decoder and the game's main thread give their turn to each other until a field of the TV is
  over. Where the decoder waits for a free picture (`decBs0_wait_for_picture`), the time until the next event is passed on at once, by the
  device's clock only (`NativeEeExecutionHooks.cpp`). On x86 a frame of the film went from 16 to 8 ms.

### The size of the computer's pages, and the game's clock

With pages of 16 KB the game read another time from frame 95 on. **Shown** by a log of every block and every event test in both arm64 builds, under
qemu, up to frame 96:

- 612,197 event tests are the same in both. The next differs by cycles: in the console's own code, after `0x80019298`.
- The block at `0x80019314` has 72 instructions where nothing is translated behind it, and 40 where a block already begins at `0x800193b4`. Both
  forms occur in both builds, for a block ended where another began that existed, on arm64 as on x86.
- Each block rounds its cycles, so the two forms cost differently. Which one is made depends on what was thrown away before, and
  that goes by the computer's page: with 16 KB a write into the page beside takes this code away too, some 200 cycles before it is needed again.

So the PS2's clock depended on which blocks had been thrown away before. Now a block's length follows from its code alone, on arm64
(`FindEnd` in `aR5900.cpp`, test `OtherBlocksDoNotMoveTheClock`). x86 keeps its rule, with which the game was played and measured (plan 0045). **To
compare, x86 is built with the same rule and with `recRAMCopy` indexed by the address** (`$M/x86shape.patch`, `$M/recramcopy.patch`): the rule alone
gives the same marks but takes far longer (plan 0045). Marine 1, 30 marks up to frame 1800: arm64 with 16 KB pages and x86 are the same in memory and cycle.

The second processor's blocks still end where another begins. What is thrown away there goes by the word written, not by a page, so every
computer does the same.

### x86 beside main

Main's core (`a3450c39d`) and this branch's play the same steps, by the console's own frames (`GameRun`), on the Ally, 2026-12-25:

| the fight | main | arm64 branch |
|---|---|---|
| by the PS2's clock, 60 marks of memory and cycle | the same | the same |
| that run, instructions | 269.41, 269.43 G | 269.38 G |
| as the program plays it, alone on the machine, frames 1500 to 3900 | 204.8, 206.8 G, no late frame | 205.3, 204.9 G, no late frame |
| the films before it | 82.1, 76.8 G | 45.6, 42.3 G |

The films are cheaper for the wait that `FilmWaitPc` passes over. A comparison that sends keys by the clock is worth nothing here: the two programs ended up in
different campaigns, looking at black map.

### The plants' light on arm64

`DecorFog` (issue 0056) has a hook in the main processor's code and its mark comes from spare rows of VU1's table, so both recompilers take part. Port
`8c3915f`, 2026-12-25: with it on, Marine 1's start by the PS2's clock is the same in memory and cycle on arm64 (Linux, 4 KB pages, under qemu) and on x86
built with the same rule, 30 marks of 30 to frame 1800; with it off, x86 has the marks from before it, 30 of 30. The pictures with and without differ
in the bushes. On the M2 with the release build of 0.4.0 (`5bed1b1`): `marine` 30 of 30 marks (`20261225-191302-avpe-9103`), `fight` 60 of 60 (`20261225-191911-avpe-2438`),
`save` (`20261225-192553-avpe-f406`), and the bushes are brown through MoltenVK as on Linux. The save files' dates lie in the game's memory: a reference needs them in UTC, as the job has.

### Done

In the Mac package from 0.4.0 on (plan 0039), at 59.9 frames a second in a battle on an M2. Fastmem was left out: the numbers do not ask for it. Open, and only a real Mac can show it: whether the higher class
of the game's threads ended the late frames of the big fight (2 to 371 of 2400 in different runs, plan 0039 and 0.4.1's test).

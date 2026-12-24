---
id: 41
title: Recompilers for arm64, for the Mac first
status: planned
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

To settle in the review, before any build: `acdcc8a9e` (2026-06-08, 1,611 lines in `aR5900.cpp`, by an ARMSX2 founder, no source named).
If its origin stays open, that part is written again from the x86 one.

Known gaps, by its own progress file: the "likely" branches, QFSRV and most COP0 instructions call the interpreter, constants are not
propagated, and a block that reaches into a changed range from before it can be missed.

## Steps

1. Review the code at the cut, file by file, against the x86 recompilers.
2. Bring it to our base, then the upstream fixes to the x86 recompilers since then that apply to both (2026-11-20 to 11-29).
3. Block tests for each unit, EE, FPU, MMI, COP2, IOP, VU0, VU1: the same blocks and inputs through arm64, the interpreter and, on
   x86-64, its recompiler. Where the two old ones differ from each other, the difference is written down, not averaged.
4. The game on the Mac: the first missions, the same steps and pictures as on Linux, then its cost.
5. The Mac package, signed as the other ports' are.

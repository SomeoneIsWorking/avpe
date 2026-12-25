---
id: 45
title: PCSX2's fixes since our base
status: planned
created: 2026-12-25
---

PCSX2 has fixed its recompilers, interpreters and devices since our base (`e1dd0a085`, 2026-08-24). The new arm64 code has the
matching fixes where it had the same fault (plan 0041). The x86 recompilers and the interpreters stay as they are until this plan is
done, because the game was played and measured with them.

Read from the messages and changes only; none was seen to go wrong in this game.

## Wanted

| commit | what it repairs | why here |
|---|---|---|
| `08745a627`, `bf334ae6f` | VU1's own thread: a deadlock where its ring buffer starts over, a partial packet | the thread is on where the device has cores for it |
| `62a79afff`, `222285122`, `854604401` | widths and counts of VU cycles | after long play the upper half matters |
| `4102a0bd2`, `2fb06a920`, `ebaf0a9a5`, `ec637ff97` | VU recompiler: blocks reused with other flags, clamped registers kept as unchanged, MFIR | every model goes through VU1 |
| `d20a95c38` | order of a reset through FBRST | |
| `efa18efcb`, `469f33db7`, `73cbc95f7`, `86f456a74` | FPU: a source register changed by clamping, MADD's operands, flags changed by a swapped delay slot | the game's own arithmetic |
| `6916b1add`, `29ea20f06`, `0ffbb17d4`, `c834987ad`, `9f3b18f32`, `a731fc16c` | EE: DIV, LWR, PMADDUW, JALR with a swapped delay slot, MTPS | LWR's fault is in our tests as known on x86 |
| `2cfd8d3b1`, `e35bdddab`, `f0c84e938` | IOP recompiler: constants, code loaded by a device | |
| `cddc48935`, `a886f8efd`, `e1bbcfc41` | VIF: masks, reads and writes past the end | models and films pass through it |
| `3ca4302bc`, `52d8dc7eb`, `5f168815d` | IPU: picture modes, length of DATA, damaged slices | the films |
| `cf68d5193` | SPU2: a voice switched on and off at once | |
| `1e4f91a1c`, `68cca1216` | CDVD: speed over the disc, read ahead | only where the port does not answer the read itself |

Beside upstream's: x86's `recRAMCopy` is a byte array indexed by the address divided by four (`iR5900.cpp`), so neighbouring blocks overwrite each other's
copy and are translated again without need. Indexed by the address, for which the array is long enough, it saves those translations; seen while
arm64 was compared (plan 0041). It moves events by a few cycles, so it wants the five-minute run too.

Also our own: a block of the main processor ends where another begins that exists, so the PS2's clock depends on what was thrown away before. On
arm64 a block's length follows from its code alone (plan 0041). The same rule on x86 is one line, and makes both the same to the cycle.

## Only for the tests

The interpreters do not run in the product. `1dff55d64`, `6d05c7ef1`, `d015b27b9`, `be8d00ac3`, `d2bb32f5c`, `23d8b859c`, `3f682f675`,
`ecd94f0d5`, `d9a3f2b48`, `b4d6e2aa7`, `e149fdeca` would take cases out of the tests' `Corrected()`.

## Not wanted

`d69c14fde` raises the version of save states and with it refuses the players' own F5 saves. `d9dcb0abd` and `969c3b54b` change how the
copies of translated words are compared, which our own blocks depend on (`EECallShuttle`): only with a look of its own. Nothing of the
GS, Qt, the debugger and memory cards.

## Steps

1. One group a commit, authorship kept (`git cherry-pick -x`), in the order of the table.
2. After each: core tests on Linux and Windows, and on arm64. The tests' list of what is known wrong on x86 gets shorter with the EE and FPU
   groups; the expectations of the VU tests are written anew only where the commit says why.
3. The five-minute run of Marine 2 with the same orders, before and after the VU and the IPU group: pictures, instructions retired.
4. A film each, a save made before and loaded after.

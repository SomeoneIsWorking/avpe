---
id: 45
title: PCSX2's fixes since our base
status: done
created: 2026-12-25
---

PCSX2 has fixed its recompilers, interpreters and devices since our base (`e1dd0a085`, 2026-08-24). The arm64 code has the matching fixes where
it had the same fault (plan 0041). This is about x86, which most players have and with which the game was played and measured.

## How it was judged

- **By the game's program:** a search of its code for the instructions each fix is about.
- **By the game itself:** the 19 commits marked "tried", all in one build, against the same tree without them. Marine 1 for 1800 frames and the
  fight of Marine 2 from a save for 3600, by the PS2's clock and drawn in software, where a build repeats itself exactly (`game_run_tests.cpp`, on branch
  `arm64`). **Memory and cycle are the same at all 32 and 62 marks, the 18 pictures the same files, the instructions within 0.3 %.** So none of
  them mends anything in these runs, and none costs anything. All 1,270 core tests pass with them, the VU programs with x86's outcomes among them.
- **By a small test** where a fault can be shown without the game.

## Taken

Each fails its test without the fix and passes with it (`upstream_fix_tests.cpp`).

| commit | what it repairs | why |
|---|---|---|
| `08745a627` | VU1's own thread: a ring filled to the last word looked like an empty one, and all in it was lost, or both sides waited for each other | the thread is on for nearly every player; it takes 16 MB waiting to happen, so it is rare, but it would be a freeze |
| `cf68d5193` | sound: of two writes that switch voices on between two samples only the last counted | sounds that start together; heard only by who misses one |
| `29ea20f06` | LWR cleared the register's upper word where it loads a part of the lower | the game uses it in 27 places, all of them pairs that load the whole word, so it changes nothing here; it takes a known fault off the list |

## Not taken

| commit | why not |
|---|---|
| `4102a0bd2`, `2fb06a920`, `ebaf0a9a5`, `ec637ff97`: VU recompiler (tried) | none changes an outcome that can be shown: all VU programs of the tests give the same as before, and so does the game. They reach into how every model is drawn, and nothing here asks for them |
| `d20a95c38`: order of a reset through FBRST (tried) | one place, at the start, resets VU1 alone |
| `efa18efcb`, `469f33db7`, `73cbc95f7`, `86f456a74`: FPU (tried) | the same results in the game; `469f33db7` is for a mode that is off |
| `6916b1add`, `0ffbb17d4`, `c834987ad`, `9f3b18f32`, `a731fc16c`: DIV, PMADDUW, JALR, MTPS (tried) | PMADDUW and the JALR forms do not occur; MTPS in three places of the library |
| `2cfd8d3b1`, `f0c84e938`: second processor (tried) | the same in the game |
| `e35bdddab` | code loaded by the network adapter, which is not there |
| `62a79afff` | only with a hack that is off |
| `222285122`, `d69c14fde` | raise the version of save states, and with it refuse saves of players |
| `854604401`, `cddc48935` | the interpreter and an older VIF, neither runs in the product |
| `a886f8efd`, `e1bbcfc41` | VIF reads and writes past the end; nothing of it was seen |
| `bf334ae6f` | needs single packets of 7 MB for the graphics |
| `3ca4302bc`, `52d8dc7eb`, `5f168815d` | IPU: the films play right, and the change moves their time |
| `1e4f91a1c`, `68cca1216` | the disc's speed; the port answers the reads itself |
| `d9dcb0abd`, `969c3b54b` | how copies of translated words are compared, on which our own blocks depend (`EECallShuttle`) |
| the interpreters' fixes | they run in tests only |

Nothing of the GS, Qt, the debugger and memory cards was looked at. All of this comes by itself with the next change of our base; until then a fix is worth
taking alone only when something in the game asks for it.

## A block's length by its code alone: not on x86 for now

On x86 a block of the main processor ends where another begins that exists already, so the PS2's clock depends a little on what was
translated before. On arm64 its length follows from its code alone (plan 0041). The same rule on x86 is one line. The other candidate is
`recRAMCopy`, x86's copy of the words a block was made from: a byte array indexed by the address divided by four (`iR5900.cpp`), so neighbouring blocks
overwrite each other's copy and are translated again without need. Measured in the two runs above, instructions of the main processor's thread
in thousand millions:

| | as it is | the rule | `recRAMCopy` by the address | both |
|---|---|---|---|---|
| Marine 1, 1800 frames | 50.5 | 569 | 50.0 | 49.9 |
| the fight, 3600 frames | 94.4 | 2,238 | 93.0 | 92.7 |
| marks that differ from now | | 30 of 32, 60 of 62 | the same | the same |

- **The rule alone makes the main processor 11 and 24 times dearer**, as blocks then lie over each other and `recRAMCopy` never matches.
- **Both together cost nothing and save 1 to 2 % of that one thread**, and give the memory and cycle of the rule alone.
- **Neither is taken:** each moves the clock at nearly every mark, for a gain no player can see, and the game was played and measured as it is. If
  x86 and arm64 are to run alike to the cycle one day, it has to be both, never the rule alone, with the long run compared anew.

To compare x86 with arm64, build x86 with both (plan 0041 names the rule alone, which gives the same but takes far longer).

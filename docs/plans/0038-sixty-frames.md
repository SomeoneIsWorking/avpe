---
id: 38
title: Missions at 60 frames a second
status: done
created: 2026-12-24
---

The user saw that the port runs at 30 frames a second. First the game's own 60 is tried; only if its logic turns out to be bound to
frames does replay interpolation come in.

## 1. What the code says

- **The limit is a wait.** `CRendAPI::EndFrame` spins until 0.032, 0.049 or 0.065 seconds have passed since the frame's start, whichever
  comes next, then waits for the next field and swaps the pictures. Without the spin the next field alone sets the rate, 60, and a
  frame that takes longer falls to 30 by itself, as the console's did to 20 and 15.
- **Time is measured.** `CGameTimer::Process` takes the console's clock once a frame. `tFrameTime` is what really went by, `tGameTime`
  its sum; only a gap over `tBreakLimit` is cut. About 400 functions read one of the two or a unit's `FrameTime`: health, energy, attacks, effects,
  goals, timers, menus, the camera. The game already had to run at anything from 15 to 30.
- **Units walk in steps of a thirtieth of a second**, whatever the frame rate: `CMover::Process` and `GPathfindingMover::Process` add
  `tFrameTime` up and run `ProcessTimeslice` once for each 0.03333 s. So speed, turning and evasion cannot change, but at 60 a unit's
  place would change in every second picture only.

By frames, not time:

| what | effect at 60 |
|---|---|
| `GAIPlayer::ProcessTaskObjs` gives one of the computer player's tasks its turn each frame | it plans up to twice as often |
| `CPathFinder`'s budget is per frame (`GSectionMgr::Process`) | paths are found sooner |
| conditions of the units' AI are asked each frame | up to a sixtieth of a second sooner |
| an attack starts at the first frame after its time is up | a sixtieth of a second sooner at most, on average half that |
| `GMatOverload`, `GLightningBolt` and `GUnit::ProcessMaterials` roll dice each frame | flicker of effects |

The shots are the grave one: the next is set from the moment of this one, so the delay adds up. Measured without any
correction, bursts came every 0.083 s in place of 0.1 s. Dozens of pulses are built like that (`T + interval`).

## 2. So the rules keep their 30 turns

Built in the fork (`pcsx2/AVPE/FramePace`, `DrawnPlaces`), on by default, with 30 or 60 in PC Settings, applied at once:

- The spin in `EndFrame` waits for nothing at 60.
- `GObject::EngineProcess` gives each object its turn in every second frame only, with the clock (`tFrameTime`, `tPauseFrameTime`)
  showing the time since its last one. The rules therefore run exactly as at 30. A frame too slow for 60 is a turn of its own.
- What is only seen has its turn in every frame, by the address of its `Process`: renderer and animation, camera, pointer, input,
  particles, decals, trails, lights, faders, weather, scrolling text.
- What the rules moved is drawn between its last two places. The logic's own place is back before their next turn. Picking and the
  selection rings read the drawn place, for both happen while the picture is drawn.
- The PS2's clock no longer ends a frame before its work is done (plan 0042). The core's raised cycle rates were measured first: at
  180 % a big fight fell to 45, at 300 % it held 60 but for a handful of frames.
- A PC too slow for 60 gets one frame for each turn, then turns of three and four sixtieths as the busy console did, and the game's
  time does not slow down. When most turns of a second come late it goes a step down; it tries a step up after 20 seconds, then after
  80, then after 320, for each try costs about three seconds at 0.9 of the speed. The player's choice stays as it is.

## Saves, loads and what must not slide

A save, a load or a pause between two turns finds the rules' own places: they are put back before `SaveAll` and `LoadGame`. An object
gets no way drawn from where it was made, across more than 5 units in a turn, or when its handle is another's. Core tests cover the
quick save, the load, the pause, a new unit, a unit that dies, one that boards and one that is put elsewhere. Seen: F5 in the middle of
a walk, F9, and the units walk on from there.

## Measured: the same rules

Marine 2 from one save, the same orders, on the Ally unless said otherwise:

| | 30, as on the PS2 | 60 |
|---|---|---|
| walking speed at most: infantry, synthetic | 3.12, 4.00 | 3.12, 4.00 |
| reinforcements land after, five orders each | 25.4 to 25.7 s | 25.2 to 25.9 s |
| healing | 8.08/s | 8.08/s |
| an egg's life, median of 16 | 56.7 s | 56.7 s |
| the fight in the save after 5, 10, 20 s, three loads each | the same hits within the spread of 30 | |
| drawn steps of walking units, unevenness | | 0.7 % (median) |

The last fight comparison was repeated with the PS2's clock gone. One thing does differ from the console, at 30 too: in the big fight
the PS2's processor managed 20 turns a second, and now there are 30.

## Measured: speed

The big fight, 18 marines against a hive, 130 units, drawn:

| | game frame, median and p99 | CPU thread | host time of a frame's work, median, p90, p99 |
|---|---|---|---|
| this PC (Ryzen 7 5700X), 60 | 16.7, 16.7 ms, one of 2081 frames missed | | 4.6, 8.2, 10.6 ms |
| Ally with other jobs, 60 | 16.7, 16.7 ms, one of 2504 | 62 to 74 % of a core | 8.1, 15.6, 21.9 ms |
| Ally, all threads on one core, 60 | 16.7, 16.7 ms | 47 to 55 % | |
| the same with about half of that core taken away | 50.0 ms, 20 frames and turns, at the game's true speed | | |

The sound of the films at the start is the same at 30 and 60, without gaps. All 21 missions were
started, played for 20 seconds, saved, loaded and ended at 60 and the processor's speed, each campaign in one session, with e988194's
package, without a wrong picture (issue 0040); so was the run with all threads on one core.

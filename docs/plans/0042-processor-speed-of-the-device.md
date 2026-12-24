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

## Built

`AVPE::GuestClock`: in the player's program each translated block counts for one cycle, whatever it does. So the clock stands nearly
still while the game works, and it still moves, for a loop that waits for a transfer or an interrupt must come to its end. The PS2's
events (fields, transfers, sound, the second processor) keep their own times. A big fight's work went from 26 ms of the PS2's time to
2, and 7 in a frame with a turn of the rules; no frame waits for its transfers.

What else needed the old clock:

- [x] Loops that ask the time over and over now cost the device work instead. `EndFrame`'s, the briefing's and `CGameTimer::Stall`'s
  jump to the console's next event.
- [x] The start took 18 seconds: `GForceDelay` holds the console's first picture for five seconds in such a loop. It is not waited for
  any more, and the start went from 2.4 to 1.6 seconds.
- [x] Finish polls of the DMA, the GS and the second processor need nothing: the core skips such loops itself.

The control tests keep the PS2's time.

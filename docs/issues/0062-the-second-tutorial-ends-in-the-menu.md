---
id: 62
title: The second tutorial ends in the menu while it is played
status: resolved
symptom: the game goes back to the menu by itself in the middle of the second tutorial
state_items: S013, S033
tags: tutorial,windows
created: 2026-12-27
updated: 2026-12-29
---

A player's report of 0.4.1 on Windows 11 (Radeon RX 7800 XT, Intel i5), passed on by the user on 2026-12-27: the first tutorial could be
played, the second went back to the menu while it was being played. No log came with it.

**Cause.** The tutorial asks for "Press Space to see the battle". The game counts that only until some seconds after the last shot, and then does nothing on Space
(decomp `docs/notes/tutorials.md`), while the line stays. Who then walks there alone loses the Warrior the tutorial needs: "A unit required to finish the
tutorial has died. Please restart." The message waits for Enter, and any click answered it, one meant for the mission too, so it was hardly seen: next came the menu
of a failed mission.

**Now.** `MissionRecords::BattleAsked` notes the question whenever it is asked and shows the newest battle's place again, also after it is over. A message that breaks into play
(`NativeMenuInput::Result::InterruptsPlay`) is answered by Enter, Esc or a click on its prompt, not by a click elsewhere or an order's key.

Played to its end on 2026-12-29 by mouse and keyboard, with Space pressed half a minute after the battle: "Mission: Succeeded". The player's own case is not proven to be this
one, for no log came with it.

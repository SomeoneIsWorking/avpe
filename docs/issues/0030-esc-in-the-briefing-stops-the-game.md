---
id: 30
title: Esc in a mission's briefing stops the game for good
status: resolved
symptom: the briefing stays on "Press Enter" and neither Enter nor a click leaves it
state_items: S010
tags: menus,keyboard,briefing
created: 2026-12-23
updated: 2026-12-23
---

`GExitMissionGoalsButton`'s constructor waits until the briefing's menu is gone. Esc ran the menu's cancel, which only
hides it: its items then take no focus, so Enter was refused ("mission-goals exit focus did not resolve") and the wait never
ended. Esc now leaves the briefing as Enter does (`NativeMenuInput::EffectiveAction`).

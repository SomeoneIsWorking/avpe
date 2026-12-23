---
id: 32
title: Enter does nothing at the end of a mission
status: resolved
symptom: '"Press Enter to Continue" stays after a mission is won, so the campaign cannot go on'
state_items: S031
tags: menu,keyboard,campaign
created: 2026-12-23
updated: 2026-12-24
---

The menu input found a menu by its navigation callbacks. `GPressKeyToContinueMenu` has one button and registers none.

The in-game HUD's current menu now counts as the active menu when it is of that class; Enter and Esc both continue. Seen
live from a forced win of M1 through the end screen into M2.

The screen after it started on Load, the first button in its list, so a second Enter opened the saves. `NativeMissionEnd`
gives the menu its first choice: Next Level, or Replay when the mission is lost. Won seen live; lost by test.

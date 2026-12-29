---
id: 34
title: The window is black for eight seconds at every start
status: resolved
symptom: 'black window from its opening to the first film, 8 to 40 s; nothing says it is loading'
state_items: S024
tags: loading,performance,startup
created: 2026-12-24
updated: 2026-12-29
---

Not the disc and not the shaders: without any shader cache they add 0.8 s. The game loads its first files and spends five
seconds filling number tables (`TbdConstruct_CPresetFillData`, software doubles) at the PS2's speed.

`LoadPace` lifts the speed limit while the game runs neither a frame of its own nor a film. That covers the start, missions,
saves and menus. The first film starts 1.8 s after the window opens, before 8.4 s; a mission's briefing asks for Enter
within a second of the click. Until the first film the window said "Loading".

That sign came late: the window was black for 2.5 s of a first start and for one of a later one, until the graphics were ready,
and a new player saw "Starting the game" only for a moment before. Now that screen stays in the game's window until the game
shows its first picture, and fades into it ([plan 0046](../plans/0046-a-setup-screen-of-our-own.md)). A first start's longer
wait is the core's own shaders, 1.4 s with empty caches; those of the effects are made beside the game and hold nothing up.

Half a minute of a mission, its pause menu and the films never set it off. Not heard: what music does across a load, as
test runs have no sound. The control tests keep the PS2's speed, since they measure loads.

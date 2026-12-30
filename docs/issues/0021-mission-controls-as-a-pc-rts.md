---
id: 21
title: Mission controls as a PC RTS
status: resolved
created: 2026-10-10
updated: 2026-12-30
---

Goal: in a mission, mouse and keyboard work as in a PC RTS (StarCraft): click and drag-box
selection, double-click and Ctrl+click select a unit type, Shift+click adds or removes, right
click issues the context order, the cursor at the screen edge scrolls, the minimap jumps the
camera, Esc or Enter skips cinematics, and the command card is visible and clickable.

## Pointer model

The guest's side is in the decomp: [pointer.md](../../thirdparty/avpe-decomp/docs/notes/pointer.md). The port drives input type 1.

The mouse handlers and `SelectChanging`'s `PlaySound` wait on SIF, and the IOP's events are held back during a
synchronous shuttle call: 17 of 60 synchronous left clicks ran out of cycles, and a faulted shuttle refuses all native
input until a state load. They run on the deferred shuttle instead. The guest dispatches callbacks only when some
input fires, which an idle mission rarely does, so `NativeInputDispatch` makes the port's own call every frame.

## Gaps (M1, `scratch/prompt-probe/mission-normal-current.p2s`)

| PC RTS behaviour | observed |
|---|---|
| drag a rectangle from press to cursor | fixed: `NativeDragSelect` pins the corners to the press point and cursor after each `UpdateGrowBox`; holding still on empty ground selects nothing; the guest still draws its circle inside the box |
| click selects the unit under it | yes |
| double-click selects the type | fixed: `HostPointerInput` passes a mission double-click as a second click (unit-tested; the guest times it) |
| Ctrl+click / Shift+click | fixed: `NativeMouseButtons::Calls` runs the guest's own sequences: Shift is `SelectChanging(p, false, true)` (`0x001B26A0`), so `GfsPointer::Select` adds the box and toggles a clicked unit; Ctrl adds `DoubleClickSelectChanging` (`0x001B2790`); both end with `GInGameMenu::Refresh` (`0x00279670`) as `Input_ReleaseMouse1` does; live: 1, Shift 2, Shift 3, Shift on a selected unit 2, Ctrl on infantry 5 |
| cursor at the screen edge scrolls | fixed: `HostPointerInput` scrolls the camera at arrow-key speed while the cursor is within 2% of an image edge or in a letterbox bar, and stops when it leaves the window (unit-tested) |
| arrows scroll, wheel zooms | yes (camera input is unregistered while the left button is held) |
| Esc or Enter skips the intro | fixed: with no menu open, `NativeMenuInput` calls the `GSkipLevelIntro` button's registered `GMenuItem::HotKeyActivate` synchronously (the guest dispatches input only on pad events); its `Process` stops the intro and destroys the button; checked live from `scratch/prompt-probe/mission-current.p2s` |
| inline prompt text ("Press ✕ to Skip Intro") | fixed: "Press Enter to Skip"; still covered by the credits once the HUD shows during the intro |
| right click on an enemy attacks | fixed: `NativeMouseButtons` runs the registered DWIM button's focus key on press and hotkey on release, as Circle does, on the deferred shuttle; live from `scratch/rts-audit/contact.p2s` (five marines next to drones): an enemy gives attack `0x60030`, ground moves the squad |
| right click | gives the pointer's own command for what is under it, two input ticks after the press, once the guest has caught up with the pointer. Not there: holding the button to turn the formation, as the pad's Circle does |
| orders | the bar of plan 0027 gives them: M, A, P, F, W by key or click, then a click on the ground; W and P take several points and a right click or the key again sends them (M1). |
| minimap click jumps the camera | fixed: a left press or drag on the map calls `GAvPCamera::Move` (`0x001AF660`) with the world point under the pointer (`GMiniMap::GetCamPointerPos` mapping in `NativeMinimap`) and is not passed to selection; checked live at map centre (target 113, 113) and corner (9, 7) |
| command card always visible and clickable | fixed: the order grid of the bar (plan 0027), shown while units are selected, not during the briefing or the intro |
| buy units from a clickable production panel | fixed: R or the button in the bar opens the orders with any selection or none, as long as there is a Comm Tech or a shrine (plan 0027) |
| add to a group, take all on the screen | Shift+number runs the guest's `CreateGroup` over the group's units and the selection, then selects what was selected; Ctrl+A is the guest's own box over the picture above the bar (`MissionSelection`) |
| clicks never stall the shuttle | fixed: every mouse edge's calls run in order on the deferred shuttle; live: 180 mixed plain, Shift and Ctrl clicks with no overrun or refusal after one run of 60 with 36 refused edges that did not recur |

## Resolution

All of the table but the formation is in the product and was played with: the tutorials to their end (issue 0033), the first missions and a fight (issue 0068), each unit's orders in all
three factions (issue 0040). A right press gives its order at once, so turning the formation would need a gesture of its own; nobody has asked for it.

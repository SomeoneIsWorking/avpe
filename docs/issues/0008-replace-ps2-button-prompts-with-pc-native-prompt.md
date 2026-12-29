---
id: 8
title: Replace PS2 button prompts with PC-native prompts
status: open
symptom: The product still presents PlayStation 2 controller button prompts while keyboard and mouse are the shipping controls
state_items: S029
tags: input,ui,prompts,keyboard,mouse
created: 2026-08-27
updated: 2026-12-24
---

## Root cause

The prompts are rendered by AVP:E inside the guest frame, not by the PCSX2
frontend. PCSX2 presents the guest texture before its own optional OSD/UI
composition, and the standalone AVPE shell currently has no prompt overlay or
binding model.

## Prompt producer identified

The Select and Back prompt icons are `CRendPS2Mesh` resources drawn through
`CRendPS2Mesh::Render` (0x001884e0) and the workspace's
`CMeshWorkspace::GetMatrix` (0x001362c0) — the *same* implementation the
existing screen-bounds observer already hooks. Live capture in the Marine M1
pause menu, with the observer armed with the menu items' own image resources,
gives:

| prompt | resource | `CRendResource` vtable | render node | screen AABB |
|---|---|---|---|---|
| Select | 0x0135EB7C | 0x00334980 | 0x012E8AC0 | x 98..122, y 391..415 |
| Back | 0x0135EA3C | 0x00334980 | 0x012E95B0 | x 158..182, y 391..415 |

Both resolve through `resource->vtable[0x18]` = 0x001884e0 and
`workspace->vtable[0x14]` = 0x001362c0.

## Screen and drawing

The guest's screen space, culling rectangle and VU1 drawing are in the decomp:
[rendering.md](../../thirdparty/avpe-decomp/docs/notes/rendering.md). `src/avpe/ps2_submesh_stream.py` (last in b6a23e8) decodes the vertex stream.
`/snap` saves the 448-row framebuffer stretched to 480 rows, so scale its rows by 448/480 before comparing them.

## Measurement

The mesh-bounds probe reports the drawn sprite in framebuffer space
(`drawn_ymin_framebuffer`). In the Marine M1 pause menu both prompts measure a top edge at row
385.5 against a culling top of 391; the luminance threshold fires inside the disc's dark rim, which
spans framebuffer rows ~383..407, the VU1 prediction of 391..415 minus 8. The earlier "22 px below"
figure compared stretched snapshot rows (413) with framebuffer rows (391).

## Placement

A prompt's on-screen rect is its culling rect moved by the VU1 draw-env offset:

```text
offset = ViewportData slot origin - window centre - (2048 - framebuffer / 2)
       = (0, -8) for every window EndFrame writes
```

`NativePromptPlacement` reads the slot origin (`0x002CEBD0 + 0x60 * window + 0x50`) and the window
centre (`WD+0x1D0`/`+0x1D8`) at EndFrame's VIF1 kick (`0x001791AC`), so the 8 is the guest's own
value. Live in the Marine M1 pause menu, `/prompt/placement` reports Select at 98..122 x 383..407
and Back at 158..182 x 383..407.

## Glyph identity

In the decomp: [prompts.md](../../thirdparty/avpe-decomp/docs/notes/prompts.md). The glyph does not say what its item does, so a key cap
follows the drawing item: its `CRender` node is embedded at `GMenuItem+0x70`, its hotkey is at `+0x118` and its label
at `+0x148`.

## PC keys

The keys follow PC RTS conventions (StarCraft): Enter confirms, Esc backs out, arrows navigate, and
every other command takes a letter of its label. `NativePromptKeys` keys each frame's prompts in
draw order:

| item `HotKey` | key |
|---|---|
| `FrontEndSelect` `0x39504A77` | Enter (host Activate) |
| `FrontEndBack` `0xC5AA0E7F`, `MenuTriangle_Release` `0x2E16A928` | Esc (host Cancel) |
| none | Cross glyph Enter, Triangle glyph Esc, else a letter |
| any other (`MenuSquare_Release`, `MenuCircle_Release`, command-panel events) | first letter of the label not yet taken in the frame |

A letter key triggers its item through the item's own registered `GMenuItem::HotKeyActivate`
(`NativeMenuInput::ActivateItem`; surfaceless seam `POST /input/menu-item`). W/A/S/D are not
bound, so the letters stay free.

Esc fires the menu's Back item the same way, as the pad's Back does ([menus.md](../../thirdparty/avpe-decomp/docs/notes/menus.md)).
Calling `GMenu::Cancel` with no item instead left Load/New Profile undrawn after Esc from Load
Profile; live, Esc now returns from Load Profile to a drawn Load/New menu, from Audio to Options and
from the pause menu to the mission, and is refused on Load/New, which has no Back item. The ~30 s
return to the title from an idle front-end menu is the authored `GBaseMenu` `AttractDelay`, re-armed
on every focus change.

In the `avpe` product on Xvfb, real Enter/Esc key presses (xdotool) drove the profile menus and the
key caps read Enter over Select and Esc over Back, covering the glyphs. A windowed control test
(`run_control_test.py --window`) captured the M1 pause menu with caps over both glyphs.

Live in the Marine M1 pause menu, `/prompt/placement` keys Back `back` (item `0x012E9540`) and
Select `confirm` (item `0x012E8A60`); with focus on Resume, `POST /input/menu-item` on the Back item
dispatched its `HotKeyActivate` (`0x00120F40`) and the pause menu closed.

Button glyphs also appear inline in text: `TheFont` (CRC `0x519EE0DF`) maps bytes `0xA9..0xB4` to
Square, Circle, Triangle, Cross, R1, R2, L1, L2 and the four d-pad directions. `TitleFont` maps
`0xAC` to the registered sign, so the byte alone is not an identity. The tutorial strings and "Press
\xAC to Skip Intro" use these codes.

## Title text

The title's "Press START button" is TBD public `0x9BD83674`. TBD files are RIFF chunk sets
(`CTbdFile::LoadCore` `0x00173FC0`): `CTbdFile::SetupPublics` (`0x00174480`) publishes each PUBL
entry `{crc, region:4|offset:28}` into `CTbdFixupManager`'s symbol table (`pSymbolTable`
`0x00367350` to `{mask, buckets}`; bucket `{entries, last index, capacity}`; entry `{value, crc,
label}`), and `FixupExterns` resolves other files' references through it. The title object reads
the string once at creation, after `InitTypes`; a live write to the loaded bytes changes nothing
until the title TBD reloads (each return from the attract demo reloads it). `NativeTbdText`
therefore rewrites it at the `SetupPublics` epilogue (`0x00174520`), in place, to "Press " plus the
bound confirm key, only while the bytes are still exactly the original. Live: after an attract
cycle the title reads "Press Enter" and the log shows the rewrite at `0x015474B0`.

## Load-error screen

`CShell::MainLoop` (`0x0016F720`, the only caller of `CProfile::LoadGame`) creates
`GLevelLoadErrorMenu` (vtable `0x00342B50`) when a requested load (`CShell+0x808 & 2`) fails. Its
constructor unregisters every input callback, registers only FrontEndSelect to `Input_Exit`
(`0x00209E50`, clears `+0x27C`; registered once per bound pad event) and spins
`GInputDevice::Process` until that byte clears. With no per-frame callback the dispatch at
`0x001147CC` never runs, so `NativeMenuInput` admits Enter as a direct shuttle call of
`Input_Exit` on the exact registered owner; the shell then returns to the title. Its text
(public `0x421389F5`, or `0x1CE48D9B` when `CProfile::TargetCount` is 0) names the confirm key
through `NativeTbdText`. Repro: set profile `+0xC` to -1 and `CShell+0x808 |= 2`.

## Order panel

Holding R2 in a mission shows a `GCommandListMenu` whose buttons (`GCommandListButton`,
`GGuardButton` Follow, `GWaypointMoveButton` Waypoint) carry the order hotkeys. Each button's
`Process` greys it unless its order applies (Follow needs a unit under the pointer, Waypoint a
selection), and `GMenuItem::AttachHotkeys` (`0x00120E60`) registers `HotKeyActivate` only while
`flags(+0x10C) & 0x2010 == 0x10`, so a greyed button has no callback and its letter is refused.
The panel registers no navigation callbacks, so `ActivateItem` takes the menu from the item's
parent (`+0x0C`, which `GMenuItem::Activate` reports to). The panel's `GScrollingTextDisplay`
child has no handle; `GInputDevice::Register` takes an `HGOBJECT`, so handle-less descendants are
skipped rather than rejected. Live (Marine M1, units selected, R2 held): W ran the Waypoint branch
of `GCommandListMenu::ItemActivated` (`0x0027B3B0`; waypoint count 0 to 1, panel mode `0x4`) and P
set Patrol (mode `0x8`, Waypoint then greyed by the game).

## Dead ends

- A Qt sibling overlay: the render surface is a native child window and stacking is not portable;
  additive text would leave the PS2 glyphs visible. PCSX2's prompt font and ImGui OSD are unrelated.
- A different `GetMatrix` implementation for the prompts: they use `CMeshWorkspace::GetMatrix`.
- Unarmed correlation: one mission frame issues 448 dispatches; the observer must be armed with the
  two resource addresses.
- A 22 px offset carrier (draw-path translation, vertex data, GS registers, 448-vs-480 viewport
  scale): all measured or decoded as absent; the 22 px was snapshot stretch plus the VU1 `-8`.

## Command card

The order card is the in-game `GToggleMenuButton` (vtable `0x0035B3A0`, R2):
`RightBottomShoulderButton_Press` fires its `FocusKeyActivate` (`0x0027D1F0`), which, unless the
pointer is busy (`GAvPPointer+0x1B8`) or L1 shift (`GInGameMenu+0x290`) is held, sets
`GInGameMenu+0x293` and `SwitchMenu`s to the order menu at item `+0x114`; `_Release` fires its
`HotKeyActivate` (`0x0027D1B0`), which clears the flag and `Refresh`es back to the unit's menu.
The card replaces the unit's menu while shown, unregistering its items. The port keeps it up while units are
selected (until a pad is used) and closes it for the length of a unit-menu key. Unit-menu pad bindings (Marine): d-pad `Left_{Top,Right,Bottom,Left}ClusterButton_Release`
= control groups 1-4, Triangle `Right_TopClusterButton_Release` = event, Cross
`Right_BottomClusterButton_Release` = select, Square `Right_LeftClusterButton_Release` = jump to
base, R1 `RightTopShoulderButton_Release` = the unit's special, L1 shift, L2 grouping.

`NativeUnitCommands` runs each PC unit key as a short sequence of these registered callbacks, one
dispatch per frame:

| PC key | Sequence | Guest effect |
|---|---|---|
| unprompted letter, units selected | R2 press, card item by letter, R2 release | the order (label rule of the key caps, registry order: Aggressive A, No Attack N, Defensive D, Stand Ground S, Patrol P, Follow F, Waypoint W; Waypoint adds one at the pointer) |
| 1-4 | group item (d-pad up, right, down, left) | `GPlayerManager::SelectGroup`; a second press within the window centres the camera |
| Ctrl+1-4 | L2 press (`GGroupingButton`, `GInGameMenu+0x291/0x292`), group item, L2 release | `CreateGroup` |
| Space | event item | `GMiniMap::GoToBattleEvent` |
| Backspace | base item | `GAvPMenu::JumpToBase` |
| Q, unprompted | special item (`RightTopShoulderButton_Release`, R1) | the unit type's special, `GMarineUI::ItemActivated`: Comm Tech opens the Dropship Uplink (one unit selected), Synthetic drops an item, Atmos sets up, Demo Kit triggers, Loader drops or exits |

Unit-menu keys close the card first: its stance items take the same d-pad events.
Live: W placed a waypoint and returned to the unit menu; Ctrl+1 then
1 reselected a deselected marine;
Backspace moved the camera to the base; Q on the Comm Tech opened the Dropship Uplink, whose own
items then took key caps (Order O, Clear C, Select S, Exit Esc).

## Status panel

`GInGameStatMenu::Process` (`0x00281DD0`) shows the object `GAvPPointer::GetOneSelectedGobject(0, 0)`
returns: the first object under the pointer (`GAvPPointer+0x214`), not the selection. In the
original a selected unit's name and health vanish when the pointer leaves it and never appear after
a group recall. `NativeStatPanel` rewrites that call's empty result (`[sp+0x50]` at `0x00281DFC`)
to the first selected unit's handle, so a hovered object still wins and the selection fills in
otherwise. Live: the panel stayed after the pointer left the unit, appeared after recalling group
1, and cleared on deselect.

## Controller

`NativeTbdText` names the confirm key when a file of texts loads. With a controller in use then it names START, which
the title, the briefing and the intro of a mission all take. Seen with a virtual pad on 2026-12-24.

## Remaining gap

- A briefing's page is drawn once, so it keeps the words of the device it was opened with. The next press closes it.

## Resolution

Not resolved, for the gap above alone. In place of every glyph mesh, which is hidden, stands a PC key cap keyed by its item or, with a
controller, the button of the controller in use (`PadButtons`: Xbox, PlayStation and Nintendo, drawn as shapes). The buttons among
a text's letters are drawn the same way. `NativeTbdText` changes the texts when the player takes up another device (plan 0043).

---
id: 23
title: What the Xbox version's PC port does that this one does not
status: resolved
created: 2026-12-23
updated: 2026-12-30
---

Compared from source on 2026-12-23: `AVP-Extinction-Port` a15d2e7 (v0.1.4) and the `platform/` folder of
`AVP-Extinction-Decomp` d345720 (MIT; its `src/` has no licence and is evidence only). Nothing of it was run. Its
addresses are the Xbox program's and mean nothing here. Licences and what we may take: the decomp's
[prior-art.md](../../thirdparty/avpe-decomp/docs/prior-art.md).

## Gaps, in the order a player meets them

| # | the player | there | here |
|---|---|---|---|
| 1 | installs | a folder for the disc, one double click, a launcher with settings and updates | one program that asks for the disc in a window at the first start, takes it by its content and remembers it; no BIOS is needed; nothing is built on the player's machine; packages for Linux, Windows and Macs with Apple silicon |
| 2 | uses the front end with the mouse | point highlights, click chooses, right click goes back, wheel scrolls, the hints at the bottom are clickable | the same: the item under the pointer lights, a click chooses, a click on a key hint at the bottom acts as its key, a right click or Esc goes back, the wheel moves the choice |
| 3 | looks for settings | pages of the game's own menu: PC settings, key bindings, a picture of the keys | the Controls page lists the keys and changes them; PC Settings, in the main menu's options and the pause's, has the graphics, frame rate, autosaves and more (S018, S019); a list of the keys, no picture of them |
| 4 | plays on a wide screen | wider view, HUD at the window's edges, menus spread or centred | the same (issue 0025); the title's own black fills the sides |
| 5 | sees it move | frame cap of choice, 60 by default; the game advances by measured time | 60, or 30 by choice; the rules keep their 30 turns a second (plan 0038) |
| 6 | reads text | the letters drawn again at 4x | the original letters traced and drawn at the window's resolution (plan 0043) |
| 7 | reads a tutorial | text names the bound keys | done: text for mouse and keyboard, every step counts (issue 0033) |
| 8 | scrolls and looks | WASD, arrows, edges; wheel zoom to limits; middle drag turns and tilts; right drag grabs the ground | arrows (or any keys, as WASD), edges and the minimap; wheel zoom to limits; middle drag turns and tilts, a middle click straightens. No grabbing the ground: a right press gives its order at once, and telling a drag from it would hold back every order until the button is up |
| 9 | gives orders | Shift+right attack-move, Alt+right waypoint, clickable order wheel | order letters and a clickable card: the attack key and a click attack-moves, Shift+right adds to the route, which is what a waypoint is there, so Alt adds nothing |
| 10 | uses groups | Ctrl+number makes, Shift+Ctrl adds, number twice centres, Ctrl+A takes all on screen | the same: Ctrl+1-4 makes, Shift (with or without Ctrl) adds, a second press centres, Ctrl+A takes all on the screen above the bar (`MissionSelection`); the original has four groups |
| 11 | builds an army | the HUD's Dropship button and every row of the Uplink are clickable | the same, whatever is selected, and with nothing selected: R or the bar's button opens the orders as long as there is a Comm Tech, and every unit is a click or a key (plan 0027) |
| 12 | changes keys | every mission action can be rebound | done on the Controls page, for the camera, jumps, stances and orders; Esc, Enter, F11, the group numbers and the mouse are fixed, and keys that print no ASCII sign are refused |
| 13 | saves | F5 and F9 in the game's own list, three autosaves by game time | the game's own menus over ordinary files (plan 0029); the same: F5 and F9, and three autosaves in turn after every five minutes of game time; the game's Load Game list shows them all, the newest first, and its Save Game list its own four places (`SaveSlots`, `QuickSave`) |
| 14 | plugs in a pad | works beside the mouse, prompts follow the device used last | the same (plan 0027), with that controller's own buttons; not tried with a real pad |

## A first run, in the player's order

Played on 2026-12-23 with `tools/play_product.py`: hidden, real key and mouse events, a new data folder, 1280x720.

| # | what the player meets | state |
|---|---|---|
| 1 | the window opens white | black from the start |
| 2 | black for up to 40 s on the very first start, while shaders compile on a busy machine; about 10 s later | done: "Loading" for under two seconds (issue 0034) |
| 3 | Enter skips some films only: the game marks its logos as not skippable, and a press between two films is lost | any film ends on Enter, Esc or a click |
| 4 | the first line and the last column of the films half dark | done: every second half frame was shown a line lower over black, and the enlarged picture was mixed with the empty texels next to it (`AVPE/FilmEdges.h`) |
| 5 | black bars at the sides on every wide screen | done (issue 0025) |
| 6 | New Profile is named "Extinction 1"; no other name can be typed | done (issue 0026) |
| 7 | "Memory card (8MB) (for PlayStation®2) is unformatted. Do you want to format?" | the save card is formatted before the game looks |
| 8 | "Please do not turn off or reset the console", "MEMORY CARD slot 1" and thirty more | PC wording for each |
| 9 | "Profile Created! Press Enter to Continue" ignores Enter: the menu has no focused item. **The campaign could not be reached** | Enter presses the menu's confirm item |
| 10 | the key cap covers the words around it in "Press Enter to Continue" | the letters move apart |
| 11 | the mission briefing says "Press START button", the intro "Press ✕ to Skip Intro" | both name Enter |
| 12 | in a mission an order key or a click on the HUD does nothing, or sticks half done: the game calls no input callback in a frame without pad input, and ours waited for one | ours gets its own call every frame |
| 13 | the order card is shown only while Tab is held, with a d-pad picture for the stances | replaced by the bar of plan 0027: orders and stances with icons, keys and hover texts, the stance in force lit |
| 14 | the emulator's own notices over the game | none are shown |
| 15 | "Creating Profile" stands still for about a minute | done (issue 0024) |
| 16 | a click on the empty part of the Load Profile frame takes the focus from the profile | done: only rows take it |
| 17 | the Uplink's key caps cover the first letter of "Order", "Clear" and "Exit" | the caps stand beside the words |
| 18 | the wheel does not zoom the camera in a mission (three steps each way, no change seen) | done: the PS2 game has no camera zoom (its zoom input drives the minimap), so the wheel moves the camera itself (`NativeCameraOrbit`) |

## Better here

- Orders are the first letter of their label with nothing held; there a stance is Z, X, C or V.
- Double click and Ctrl+click take the type, Shift+click toggles, and drags box from the first pixel.
- The unit panel falls back to the selected unit.
- Loading reads the disc's files directly, with nothing waiting for a drive.
- Every part of the game runs its original code; there each function was translated or rewritten.

## Worth knowing before the same work here

- Menu and HUD items never enter the engine's pick list, so the mouse needs its own list of where each item was drawn.
  They then call the item's own focus and activate methods. A click on a save slot must press Activate on the menu
  instead: the slot's own activate loads. Uplink rows are not drawn like other items and need a fixed box.
- The smallest rectangle under the pointer wins, and a click taken by the HUD must not reach the ground.
- A mission applies relative pointer motion twice per frame. Absolute motion, as used here, avoids it.
- The camera's own limits (pitch 0.5 to 1.1, distance 10 to 45) apply in one input mode only; hold them everywhere.
- HUD pieces keep absolute positions and are laid out again after the Uplink and goals screens, so an offset has to be
  applied again. The minimap's rectangle must move with its picture.
- Autosave counts game time, never while a menu is up.
- A pad left plugged in turns the pointer back to pad mode; a mouse click must take it back first.
- A box released over the HUD's lower edge calls the Dropship.

## Resolution

Each gap is closed but two, which are left: no picture of a keyboard beside the list of keys, and no grabbing of the ground with the right button (no. 8 says why).

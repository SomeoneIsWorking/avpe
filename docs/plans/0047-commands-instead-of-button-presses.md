---
id: 47
title: Commands instead of button presses
status: done
created: 2026-12-29
---

The shared rules (re-harness `instructions/AGENTS.md`) want no scripted button presses in tests, checks or tools, none that walk a level, and none
that repeat the code. Since 2026-12-30 nothing may send input that another program could get (virtual pad, uinput, events to a display): a virtual pad started a game on
the user's desktop. Input inside the program, by its own channel, is allowed. A command calls the owner that the button would call, and a check waits for the state that the product reports.

Built and seen live on Linux on 2026-12-29: each command once in the real program, hidden, with its picture looked at. Open is the Mac, see the end.

## What broke the rules

| what | what it has proven | now |
|---|---|---|
| `tools/play_product.py`: steps `wait`, `hold`, several keys or pad buttons in a line | nearly all that was seen in the real program: the five tutorials to their end (issue 0033), the missions (0040), the bar (plan 0027), the setup screen (0046) | all input is gone: the steps, the FIFO with its keys, mouse and pad, and `virtual_pad.c`. The hidden start stays |
| `play_product.py --portal`, `stand_in_portal.py` | the setup window asks the desktop for its file window (issue 0057) | gone: only a press of "Choose file" asks |
| the control test's `/input/move-absolute`, `mouse-button`, `menu-pointer-*`, `menu-action`, `menu-item`, `unit-command`, `camera`, and their words in `avpe_http.py` | the game's own handlers for pointer, menus and units | gone, with the code that only they used |
| `GameRun.Steps` with `packaging/macos/job/*.steps` (6 files) | arm64 has x86's memory to the last bit in Marine 1 (38 marks) and in the big fight (60); frame times and the graphics card's cost on the Mac; quick save and load there (plans 0039, 0041) | `GameRun.FromOnePlaceOn`: gets there by `GameCommands` and counts the frames from there. The files are gone |
| `packaging/macos/job.sh`: `marine`, `fight`, `save`, `finished`, `renderers` | the same | level, quick save and profile instead of a file of steps. The comparison of the fight's memory goes, see below; `finished` has pictures of the fight only |
| `packaging/macos/window_test.sh`: `fight-1`, `fight-2` | 60 frames a second in a window on an M2 | the same battle, by command. `app-1` and `app-2` press nothing; their time is the length of what is measured |
| `packaging/macos/busy.sh` | the game's threads come before busy programs | only its file of one step is gone |
| `run_control_test.py` with `native_title_probe`, `native_pause_probe` (Start by `/input/press`), and the probes that walk menus: `native_bios_probe`, `native_game_load_probe`, `native_save_probe`, `native_pause_quit_probe`, `native_menu_probe`, `native_movie_probe`, `native_menu_pointer_dispatch_probe`; `avpe_http.py press` and `watch` | the native seams for BIOS calls, assets, saves, menus and films as they were made, in PCSX2's own window program | gone, with `/input/press`, `/input/menu-readiness`, `/debug` and the pad's injection. For a fault in those seams they are last in b6a23e8, the fork's part in 927dd72bd. The probes of assets, load times and the card stay: they press nothing |
| the primary and secondary button's walk in `run_control_test.py` (l. 200 to 320) | clicks select and order | gone with them |

What was looked at and stays:

- `tests/test_product_boot.py`: presses nothing and waits for the program's own end. A player whose disc cannot be started gets a reason instead of a
  window that hangs.
- `tests/test_play_product.py`: keeps the hidden run from opening windows on the user's desktop.
- The core's tests of `HostPointerInput`, the Controls page, PC Settings and `NativeMouseButtons`: they call plain classes with values and stand-ins for the guest.
  No Qt or SDL event is made, and neither the window nor `HostInputRouter` is in them.
- `loading_sign_tests`, `console_rom_tests`, `ground_layer_tests`, `world_look_tests`, `avpe_start_scene_tests`: whole consoles, but no button.
- `packaging/macos/check.sh`, `first_start.sh`, the workflow's `screencapture` lines and `packaging/windows/check.ps1`: no button. They take pictures
  after a time, on hosted computers without the game. `state` can end their waits once the game's window is there; the setup window before it
  has `/disc` and `/quit` since 2026-12-30.

## The commands

`GameCommands` (fork, `pcsx2/AVPE/`) has them, for the program and for the core's tests. `ControlChannel` (fork, `pcsx2-avpe/`) is the way in from outside,
`tools/command_game.py` the client. The contract is in [control-channel](../re/control-channel.md).

| command | owner it calls |
|---|---|
| `disc FILE` | the setup window, as a file dropped on it: the same SDL events, made inside the program |
| `profile name=` | `CProfile::BuildProfileList`, then `LoadProfile`, or `CPlayerProfile::Clear` and `CreateProfile`, as the two waiting menus call them |
| `level name=M1` (`A7`, `P3`, `MT1` for a tutorial) | `CShell::SetNextLevel` with the file of the game's own list |
| `go-on past=film` (`demo`, `briefing`, `intro`, `over`) | `NativeMenuInput`, as Enter does; refused where the game shows something else |
| `pause`, `item name=`, `back` | `NativeUnitCommands::Pause`, the item's own focus (`+0xB8`) and activation (`+0xC8`), as Enter on it does, `NativeMenuInput` |
| `save`, `load` | `QuickSave` |
| `select units=army`, `screen`, `none` | `MissionHud`, `MissionSelection` |
| `camera at=base`, `at=battle`, `x= y=` | `NativeUnitCommands`, `NativeCameraInput::LookAt` |
| `point x= y=`, `button name=secondary do=click` | the window's `HostPointerInput`, as the mouse; in a mission only |
| `order name=Attack`, `group number=1 do=recall` | `MissionHud::Order`, `MissionHud::AddToGroup`, `NativeUnitCommands`; in a mission only |
| `setting setting="Frames a second" choice=1` | `PlayerSettings::Choose` |
| `picture` | `FinishedPicture`: what the window shows, as PNG |
| `state` | the screen (`starting`, `loading`, `film`, `demo`, `menu`, `briefing`, `intro`, `mission`, `over`), level, profile, the menu with its items, time, won or over, credits, view, selected units, quick saves done, settings |
| `quit` | the window's close |

Pointer, buttons, orders and groups are there for an agent that plays a mission live. A purchase is a click in the shop.

**No door on a player's PC.** The program listens only with the argument `--control=FILE`, and only beside `-datapath`, so never on the player's own data; no
setting or variable opens it. It listens on the computer itself, at a port of the moment. A key made for that run stands in FILE, which only the
user who started the program may read, and which goes at the end; a request without it gets 403 and does nothing. The key goes in a header of its own,
which a web page cannot send. There is no way to the memory, to a function by its address or to the computer's own keys and pointer: the raw routes stay in the
control test's program, which no player gets. Who can start the program with an argument could already do all of this.

## What it does not do

- **The fight's memory on two computers.** `QuickSave` waits by the clock before it takes the loaded mission's briefing away, so two runs come out of a
  load on different frames. Marine 1 without a load is by the console's frames alone. For the fight it would have to count frames.
- **A profile's sound volumes and pad layout** are not taken over, as the menus do it after `LoadProfile`.
- **A load from the title.** `QuickSave` loads from the main menu, a pause or a mission. So a run opens a level first and loads there.
- **A profile beyond the fourth** in the list is refused by nothing done: the state keeps the old profile.
- **Pictures** come with Vulkan and Metal only.

## What the live runs changed

- A command that came while the program was still starting hung it: the channel now opens once the emulation thread runs.
- `HotKeyActivate` takes the focus away before it activates, so a row of a list did nothing. `item` focuses and activates instead.
- `state` called the moments between a briefing and the intro a mission. It is a loading until the mission's clock has run a quarter of a second.

Seen: a profile made and one loaded from the title; a level from the title, a pause, a mission and the menu after a lost mission; past the film, the demo, the briefing,
the intro and the end; the pause menu's items by name and by CRC, a list's row and its Yes and No; save, load, and a load without a save, which
says it failed; all, none and the screen's units; the view to a place and to the base; a setting; the picture; the refusals; quit. `camera at=battle` was taken where
no battle was, and moved nothing, as Space does there.

The fight is a quick save now, of the profile "Extinction 1", outside git. `GameRun.FromOnePlaceOn` in Marine 1, by the console's frames, was run twice on x86: the same clock and the same memory at all 15 marks.

## Not checked by any run

Only a player's hand shows these; the commands begin behind the window:

- a real keyboard, mouse or controller through the window: `HostWindow`, `HostInputRouter`, SDL's pads, and the pointer's delay (issues 0065, 0066);
- the setup window's buttons and the desktop's file window (issue 0057);
- the tutorials played by hand (issue 0033).

## Not run since

`job.sh marine` and `fight` on the Mac, with `AVPE_FIGHT_PROFILE="Extinction 1"`. They are for the next time a change needs the Mac, no work of their own.

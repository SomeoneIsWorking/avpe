# AVPE project state

Factual capability inventory. Epic intent is in
[`project-goals.md`](project-goals.md), what is known about the game in the decomp
([`avpe-decomp`](https://github.com/SomeoneIsWorking/avpe-decomp), pinned as `thirdparty/avpe-decomp`), atomic work in [`issues/`](issues/), and
ownership in [`codemap.md`](codemap.md).

`verified` — observed working. `partial` — named subset works, gap named.
`blocked` — named item prevents completion. `missing` — absent.

**Current focus:** S033, Windows (plan 0039); then S031, the later missions and the tutorials with a controller.

| id | capability | state | evidence or gap |
|---|---|---|---|
| S001 | Preflight, user-asset discovery, disc conversion | verified | `avpe doctor`, `.env.example`, `src/avpe/cli.py`, `tools/raw2352.py` |
| S002 | Game-native input and pointer map | verified | the decomp's [input](../thirdparty/avpe-decomp/docs/notes/input.md) and [pointer](../thirdparty/avpe-decomp/docs/notes/pointer.md) notes |
| S003 | Maintained PCSX2 fork builds the AVPE integration | verified | tracked gitlink + `deps.toml`; builds through `avpe prepare` |
| S004 | Surfaceless, silent control-test boot | verified | `tools/run_control_test.py` with offscreen Qt and null audio |
| S005 | Live control channel (status, EE memory, savestate, snapshot) | verified | `docs/re/control-channel.md`; `tools/avpe_http.py` |
| S006 | Reproducible mission state and located live cursor | verified | control-test mission state + `GMarinePointer` address |
| S007 | Reusable VM-thread EE-call shuttle | verified | fork-local `EECallShuttle`; fails closed on cycle budget |
| S008 | Native absolute pointer injection moves the cursor | verified | `NativeInput::MoveAbsolute` renders through guest input |
| S009 | Native mouse selection and command clicks | verified | mouse edges run the guest's handlers and DWIM buttons on the deferred shuttle (issue 0021); Audio-menu buttons work |
| S010 | Keyboard and mouse menu navigation | partial | every front-end menu opens and goes back by mouse and Esc in the product (2026-12-24); the Controls page lists the keys and changes them (issue #6) |
| S011 | Selector, camera, minimap, pointer-mode integration | partial | `Input_GPMove/Rotate/Zoom` invoked; minimap click/drag jumps the camera (live, issue 0021); no live selector-mode proof |
| S012 | Fresh-clone provisioning through the zero-argument launcher | partial | submodule + deps prefix + target build automated; Ghidra-class RE prerequisites and platform gaps remain (issue #18) |
| S013 | End-to-end windowed product playable with PC RTS controls | partial | the five tutorials played to their end by mouse and keyboard (issue 0033), the first mission of each campaign entered and played in part; no campaign mission won by play; open stumbles in issue 0023 |
| S014 | AVP:E save/load boundary and on-card schema | partial | `CProfile` create/load/save/list boundary and record layout grounded; editable field semantics unproven |
| S015 | Atomic PC-native save backend | verified | the game's own files in the folder `saves`, written whole and then renamed (`NativeSaveFolder`, `NativeSaveCalls`; plan 0029); profile creation, save, overwrite and load after a restart seen in the product (2026-12-23) |
| S016 | Game save/load without a virtual PS2 memory card | verified | no card is plugged in; the game sees one that is always there, formatted and with room; create, save, overwrite, load and the save at a mission's end seen in the product (plan 0029); quick save and quick load on F5 and F9, seen in a first mission of each campaign, in a fight, from pause and after a restart; an autosave after every five minutes of game time, listed with the others in the game's Load Game menu (2026-12-24); a save halts the picture for 0.13 s; the game itself has no delete |
| S017 | Existing memory-card progress imports into native saves | verified | `NativeSaveImport`: the card of an earlier version once, by itself; any other card image with `avpe import-saves` |
| S018 | Desktop options integrated into AVP:E's own menus | verified | the game makes a PC Settings item in both of its options menus, the main menu's and the pause's, and opens its page; used by mouse, keyboard, pad buttons and stick (2026-12-24) |
| S019 | Graphics, display, and resolution settings apply and persist | partial | full screen or window, drawing resolution, texture filtering, edge smoothing, vertical sync and autosaves apply at once; all but vertical sync, which was not changed, seen kept in the settings file, and over a restart; a saved choice that does not exist gives the default; the resolution Auto follows the window's size while the game runs (issue 0069); no choice of screen or display mode |
| S020 | AVPE-owned host shell owns window and presentation | partial | standalone `avpe` links the core with no PCSX2 main window; surface lifecycle not fully verified (issue #3) |
| S021 | AVP:E disc/file access boundary and asset namespace mapped | verified | `CZFile`/`CZRiffFile`/`CTbdFile` path grounded in `docs/codemap.md` |
| S022 | User disc provisions a validated native asset store | verified | `avpe assets`; exact `SYSTEM.CNF`, `SLUS_201.47`, `TBD/TBF.TBF` anchors |
| S023 | Supported asset requests use native storage, not emulated optical I/O | verified | `NativeAssetStore` + manifest SHA-256 admission; TBF, movies, FSSOUND streams |
| S024 | Native asset I/O preserves behavior and cuts loading time | verified | canonical-chunk match against the ISO oracle; the player's disc image is read directly, without the drive's time; every load under 0.4 s (issue 0036) |
| S025 | Required BIOS, kernel, and IOP service surface inventoried | partial | bounded census at `GET /bios/trace` with paired EE BIOS and IOP oracle returns; title completion, shutdown, and negative paths absent (issue #20) |
| S026 | Open implementation of the console services the game uses | partial | OpenPS2BIOS 0.8 (MIT), built from source in the fork (plan 0035); a missing service stops the ROM and is logged by name; none met so far; no mission after the first of each campaign played on it |
| S027 | Supported target boots and runs without retail BIOS bytes | partial | from an empty data folder on the ROM in the program: films, profile, menus, first missions of all three campaigns, orders, pause, saves, loads, quit to the menu, sound, a pad and a restart, in the Linux package too (2026-12-24); longer play not seen |
| S028 | Behaviour on the open ROM compared with a console's BIOS | partial | the same steps on both through all three first missions gave the same screens and sound at the same levels (2026-12-24); system calls and their results are the same to the title (issue #20) |
| S029 | Product prompts name PC actions instead of PS2 buttons | partial | every `MASTER.TBD` glyph-mesh prompt is covered by a key cap keyed by its drawing item (Enter confirm, Esc back, label letter for other commands, as in a PC RTS) at the VU1-placed rect; live placement and keys verified in the M1 pause menu; key caps seen in the product's profile menus (Enter/Esc); orders and stances are in the bar (`MissionHud`, plan 0027), 1-4/Ctrl+1-4 recall/assign control groups and Space/Backspace jump to event/base and Q fires the unit special (group, base and Comm Tech special verified live); with a controller the prompts, the tutorials and inline sentences show its own buttons and words (Xbox, PlayStation, Nintendo), and all change at once with the device in hand; only a briefing's page keeps its words until the next press (issue #8) |
| S030 | Released packages a player can download | partial | v0.1.0 to v0.5.0 ([releases](https://github.com/SomeoneIsWorking/avpe/releases)) for Linux x86-64, from 0.3.0 on for Windows x86-64 too (S033): built and checked on the maintainer's machines by `tools/package_appimage.py`, `tools/package_windows.py` and `tools/release.py`, from 0.4.0 on for Macs with Apple silicon too, made and started without the game on a hosted Mac (`arm64-check.yml`, `tools/package_macos.py`); the Linux package can be made on a hosted computer too (`linux-package.yml`); hosted CI has no other part but the Windows start |
| S031 | Every game screen behaves as a PC game, not the PS2 game | partial | issue 0023 lists the gaps in the player's order, issue 0022 each UI class: missions have a PC RTS bar with unit portraits and a theme for each faction, Marines and Predators order reinforcements and Aliens upgrades in it (plan 0027), in frames drawn for each faction at the window's scale; the game's menu panels and text are drawn at that scale too (plan 0043) and come, go and fade with its picture (issue 0058); the picture fills a wide window (issue 0025); all 21 missions gone through at 60 frames with orders, camera, the whole map, save, load, result and Next Level, won by the game's own cheat (issue 0040); none won by play |
| S032 | A player starts one program, chooses the disc in a window and plays | partial | from an empty data folder the setup screen takes the disc by its content and the game starts; the second start goes straight in; a wrong file is refused by name and a disc that moved is asked for again; no BIOS is asked for or needed (S027); the Linux package is made by `tools/package_appimage.py` and tried from the setup screen to all three campaigns, and unpacked as RecompLauncher starts it; released (S030); on Linux the desktop is asked for its file window whatever Qt theme it names, and all of it works with a controller alone but the system's window itself (issue 0057); a real desktop's file window, macOS and a Windows PC not tried |
| S033 | The port on Windows and the Mac | partial | the Windows package is made with clang-cl from Linux (`tools/package_windows.py`); under Wine, from an empty data folder and as a user with a Polish letter in the name: setup window, films, new profile, the first mission of each campaign and a saved battle of Marine 2 at 60 with mouse and keyboard, sound, F5, F9, save, load, PC Settings, window sizes, quit by the menu, the window's X and Alt+F4, with Vulkan, Direct3D 12 and Direct3D 11; no controller tried; on a hosted Windows computer without the game: core tests, setup window, the console ROM with Direct3D 11 (`windows-check.yml`, 0.4.0's package too); a package of the release from 0.3.0 on; not yet played on a Windows PC; plan 0039: Windows first, tried under Wine, then the Mac, native on Apple silicon with arm64 recompilers (plan 0041): on an M2 with macOS 26 the first Marine mission and the big fight with the same memory as on x86, a save and a load, a battle in a window at 59.9 frames a second; started without the game on macOS 15 and 26; not played through by hand, nothing older than macOS 15 tried; a package of the release from 0.4.0 on |
| S034 | 60 frames a second at the speed of the device's processor, the rules as before | verified | on by default, 30 in PC Settings; plans 0038, 0042: fights, walking, healing and landings as at 30, a fight of 130 units at 60, true speed on a PC too slow for it, films and their sound |
| S035 | The 3D world looks better than on the PS2, and as on the PS2 for who wants that | partial | finer textures made from the disc's own, soft shade, shadows, glow, light from flames and lava, relief, mist without hard lines, plants as light as the ground below them, filtering and edge smoothing, each a row in PC Settings and one row for the PS2's look; seen in ten missions of all three factions and at the start of all 21; the big fight at 60 on the Ally with all on (plan 0044); with Vulkan the graphics card's programs are built before the game needs them (issue 0055); light and water stay put when the camera turns (issue 0059); light and mist need Vulkan |

## Comparison baseline

User-visible differences from the original PS2 release. Everything not listed is unchanged
PS2 behaviour; issue 0022 lists it.

| area | original | this port |
|---|---|---|
| first start | the disc in a PS2 | a window asks for a copy of the disc, says why a wrong file is wrong, and keeps the choice |
| prompts | PS2 button glyphs; title and load errors "Press START button" | PC key caps over every glyph-mesh prompt; every "Press ..." sentence names Enter; no wording about consoles or memory cards |
| menus | pad | arrows, Enter/Space, Esc/Backspace, mouse, prompted letters |
| orders | hold R2, press a face button | the order grid of the bar: M, A, P, F, W, S to stop, stances Z, X, C, V, or a click, nothing held |
| Dropship Uplink, Skull Keeper and Queen menus | R1 on the unit, d-pad | R or the HUD's button; units and upgrades by click or key |
| films | some cannot be skipped | any ends on Enter, Esc or a click |
| new save | asks to format a memory card | the save file is made ready without a question |
| window | TV | fullscreen at the screen's resolution |
| control groups | d-pad recalls, L2 + d-pad assigns | 1-4 recalls, Ctrl+1-4 assigns, Shift+1-4 adds; Ctrl+A selects all on the screen; a unit's tile shows the numbers of its groups, and the tab of the group that is selected is lit |
| jumps and special | Triangle event, Square base, R1 special, L1 + R1 its second special | Space, Backspace, Q, E |
| quick save and load | none | F5 and F9 |
| autosaves | none | every five minutes of game time, the last three kept |
| PC settings | none | an item in both options menus: full screen, drawing resolution, look of the world, finer textures, light and shade, soft mist, texture filtering, edge smoothing, vertical sync, frames a second, autosaves, scroll speed, keeping the last seconds |
| a problem | none | F8, or the last row of PC Settings: a form with the last 12 seconds, a picture and the log, saved as a folder; nothing is sent (plan 0048) |
| look of the 3D world | textures of 256 pixels at most, one light a corner, round shadows, mist in flat sheets | four times finer textures, soft shade and shadows, glow around lava and shots, relief, mist that fades where it meets the ground; "As on the PS2" in PC Settings (plan 0044) |
| Load Game list | four places, empty ones too | the saves there are, the newest first, with the quick save and autosaves |
| camera | fixed heading and distance | wheel zooms, middle drag turns and tilts, middle click straightens |
| pause | Start | Esc (when no order waits and the shop is closed) |
| mouse selection | hold grows a selection disk around the press point | drag a box from the press point to the cursor; double-click or Ctrl+click selects the type; Shift+click adds or removes; the cursor at the edge scrolls |
| cursor | drawn in the game's picture, up to two frames behind | the system's own with the game's shape, always where the hand is (issue 0065) |
| scrolling | speeds up over more than a second, as fast at each zoom | at full speed after a tenth of a second, faster from farther away, with a setting (issue 0066) |
| minimap | pad only | left click or drag on the map moves the camera there; right click sends the units |
| mission intro | ✕ skips | Enter, Esc or a click skips |
| right click | moves the selection (Circle runs the context action) | the context action, as Circle: attack an enemy, move on ground; with Shift held, a route |
| unit status panel | the unit under the pointer only | the unit under the pointer, else the first selected unit |
| frames | 30 a second, 20 and 15 when busy | 60, with the rules' 30 turns between them; the PS2's processor sets no limit (plans 0038, 0042) |
| loading | optical reads | the files of the disc image read directly (S024), and no speed limit while loading (issue 0034, 0036) |


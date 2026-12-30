# AVPE control channel (in-emulator lucent HTTP server)

There are two. The program's own takes commands and is for all checks and live play. The other belongs to the control test in PCSX2's window
program, which no player gets, and has raw memory and calls.

## The program's commands (`ControlChannel`, `GameCommands`)

Why: [plan 0047](../plans/0047-commands-instead-of-button-presses.md).

`avpe -datapath DIR --control=FILE` listens on 127.0.0.1 at a free port and writes `{"port":…,"key":"…"}` to FILE once it does, before the setup window opens. Every request carries the
key as `X-AVPE-Key`, else it gets 403. A POST has its values as a form (`name=M1`).

| answer | what it means |
|---|---|
| 200 `{}` | done, or begun: the state says when it is over |
| 202 `{"waits":true}` | the game had no time for it in two seconds; it is done when it has. Do not send it again |
| 409 `{"refused":"…"}` | the game does not take it now, and why; nothing was done |

| request | values |
|---|---|
| GET `/state` | — |
| GET `/picture` | —; PNG of the next picture the window gets, by Vulkan and Metal |
| POST `/disc` | `file`: a whole path. The setup window takes it as a file dropped on it; refused once that is closed |
| POST `/profile` | `name` |
| POST `/level` | `name`: `M1`-`M7`, `A1`-`A7`, `P1`-`P7`, `MT1` and the other tutorials |
| POST `/go-on` | `past`: `film`, `demo`, `briefing`, `intro` or `over`, which must be what the game shows |
| POST `/pause`, `/back`, `/save`, `/load`, `/quit` | — |
| POST `/item` | `name`: the game's, as `Pause_Option`, or its CRC as the state has it. Rows of a list share one name, and the first is taken |
| POST `/select` | `units`: `army`, `screen` or `none` |
| POST `/camera` | `at`: `base` or `battle`; or `x` and `y` in the world |
| POST `/point` | `x`, `y`: where the mouse would be, 0 to 1 of the game's picture. The computer's own pointer stays where it is |
| POST `/button` | `name`: `primary` or `secondary`; `do`: `click`, `press` or `release`; `selection`: `replace`, `toggle` (Shift) or `type` (Ctrl) |
| POST `/order` | `name`: `Move`, `Attack`, `Patrol`, `Follow`, `Waypoints`, `Aggressive`, `Defensive`, `StandGround`, `NoAttack`, `Stop`, `Gather`, `Special`, `SecondSpecial`, `Reinforce`; refused when the bar does not offer it. The next click gives the place |
| POST `/group` | `number`: 1 to 4; `do`: `recall`, `assign` or `add` |
| POST `/setting` | `setting`: its title in PC Settings; `choice`: a number from 0 |
| POST `/record` | `on`: `1` keeps the last 12 seconds of picture and sound in memory, `0` stops and forgets them. On at the start, as PC Settings has it; pictures with Vulkan only |
| POST `/report` | `do`: `open`, `write` with `words`, `leave-out` (the recording), `save`, `cancel` or `close` (after the save) |
| POST `/clip` | `file`: a whole path; writes what is kept as an AVI file and answers its seconds, pictures, size and bytes. The recording goes on |

`tools/command_game.py` is the client: `go` leads into a level, `wait` waits for a state.

While the window that asks for the disc is open, `screen` is `setup` and only `/disc` and `/quit` are taken. `disc_refused` is empty until a file was
refused, then has the reason that stands in the window; the next `/disc` empties it. After a disc that is taken `screen` is `starting`. `command_game.py disc FILE` does it
all. A package's first start: `play_product.py FOLDER --fresh --program PACKAGE --commands`, then `disc` and `go`.

A command runs on the game's thread in one queue with the player's keys. `screen` is what the player has before them; a check waits for it and never for a time.
`/point`, `/button`, `/order` and `/group` are for a mission only; menus have `/item` and `/back`. Point and button go to the window's own `HostPointerInput`, as the
mouse does, so the bar and the minimap take them too. `selected` in the state has each unit's name, health and place (`at`, as `/camera` takes it), `groups` how many units each group has; an order or a group is done some frames after its answer.

`recorded` is how many seconds `/clip` would write. `saves` counts the quick saves and loads that are over, a load only when its mission is past the briefing.

`/report` is the player's own report (plan 0048), done as the form's buttons do it. `report` in the state: `stage` (`closed`, `editing`, `saved`), `words` as they stand in
the form, `seconds` of the recording that goes along, `folder` of the last one saved. `write` gives each letter to the window as its keyboard does, a tab for the next field, and
the state shows them a moment later. While the form is open the game stands still and takes no other command; `/picture` shows the form. "Open the folder" has no command.

## The control test's channel

The PCSX2 fork carries `pcsx2/AVPE/` — a loopback HTTP control channel built on
lucent (`3rdparty/lucent` submodule @ af80097, exception-free build support
added upstream). Started from PCSX2's QtHost after EmuThread::start(); port from env
`AVPE_HTTP_PORT` (default **28447**), bound strictly to 127.0.0.1.

## Endpoints

| Route | Body/Query | Effect |
|---|---|---|
| GET `/status` | — | VM identity plus `host_mode`, `surface`, `audio`, and per-run `nonce` |
| GET `/mem/read` | `addr=0xHEX&len=HEX` (≤4096) | EE bytes as hex (vtlb_ramRead, PINE-style) |
| GET `/mem/scan` | `start&end&hex=` (range ≤4MiB) | first 16 match addresses + hit count |
| GET `/memory-card/state` | — | CPU-thread slot-0 presence, savestate auto-eject ticks, busy state, and derived readiness |
| GET `/bios/trace` | — | current bounded BIOS/IOP observation snapshot |
| GET `/input/dispatch` | — | bounded normal `GInputDevice` callback-dispatch identities and pending/completed menu actions |
| POST `/bios/trace/start` | `{}` | clear and enable the bounded BIOS/IOP sink for a new phase |
| POST `/bios/trace/capture` | `{}` | atomically snapshot and disable the BIOS/IOP sink |
| POST `/bios/trace/start-game-load` | `{}` | arm the exact normal `CProfile::LoadGame` census boundary |
| POST `/bios/trace/capture-game-load` | `{}` | capture the completed load boundary and bounded BIOS/IOP slice |
| POST `/bios/trace/start-game-save` | `{}` | arm the exact normal `CProfile::SaveGame` census boundary |
| POST `/bios/trace/capture-game-save` | `{}` | capture the completed save boundary and bounded BIOS/IOP slice |
| POST `/bios/trace/start-shell-shutdown` | `{}` | arm the exact `CShell::Quit` to main-loop-return boundary |
| POST `/bios/trace/capture-shell-shutdown` | `{}` | capture the completed title-owned shutdown boundary |
| POST `/mem/write` | `{"addr":"0x..","hex":"aabb.."}` | raw writes (vtlb_ramWrite) |
| POST `/state/save` | `{"path":"/abs/x.p2s"}` | CPU-thread save + flush; success includes the native asset state captured immediately before serialization |
| POST `/state/load` | `{"path":"/abs/x.p2s"}` | CPU-thread load; success includes the native asset state captured immediately after restoration |
| POST `/guest/reset` | `{}` | CPU-thread real VM reset; success includes pre/post native state and the bounded cache snapshot |
| GET `/ee/deferred` | — | current deferred guest-call identity, queued/running/completed/failed state, saved caller, and restoration evidence |
| POST `/ee/call` | `{"function":"0x..","a0":"0x..",...,"cycle_budget":N}` | bounded VM-thread guest call through the AVPE EE-call shuttle |
| POST `/shutdown` | `{}` | graceful VM shutdown for the isolated control-test owner |

Client tool: `uv run python tools/avpe_http.py <status|memread|memwrite|statesave|stateload|eecall|waitpointer> ...`
memread addr/len are hex.

Agent and maintainer runtime verification enters through
`tools/run_control_test.py`, never `run.sh`. The runner allocates a loopback
port and nonce, removes desktop display sockets from the child environment,
uses an isolated settings profile, and accepts the process only when `/status`
reports the actual `control-test` / `surfaceless` / `null-muted` runtime state.
The nonce prevents a stale or unrelated process from satisfying the check.
`--window` instead starts a private Xvfb display, launches with
`-avpe-control-test-window` and the OpenGL renderer (Xvfb presents only through
GLX), requires `/status` surface `window`.
Guest/menu and memory-card routes refuse with HTTP 409 before a valid VM exists;
they never dispatch synchronously onto an unstarted emulation thread.
When a copied memory card accompanies a savestate, the runner also waits for
`/memory-card/state` to report the card present, its 60-frame auto-eject expired,
and no write busy state before driving the title. Before shutdown it waits for
the observed 300-frame post-write busy interval to clear, so a successful
process exit cannot hide an unflushed card operation.

## Verified live (SLUS-20147 boot, 2026-08-26)

- `/status` → Running / SLUS-20147 / 64DA78A3
- `/mem/read` byte-exact vs ELF file contents @0x00100000 (addressing proven)
- `/state/save` → scratch/states/title.p2s (4.9 MB); `/state/load` round-trips
- Live native recovery runs use the same routes and require exact atomic
  `native_asset_state` equality across save/load: descriptor fd/path/cursor,
  CDVD path/base-LSN/size/SHA-256, next-LSN, and zero active completion tokens.
- `/mem/write` read-back identical
- `/ee/call` invoked `CRenderer::GetResolution` at `0x00137b30`, returned
  `v0=0x003c9fe0` after 19 cycles, and the pointed structure read
  `0,0,640,448`; a one-cycle limit timed out and fail-closed later calls until
  a successful state load reset the shuttle.

No route here presses, clicks or moves the pointer; the program's own commands do.

The mission pointer (`pThe__11GAvPPointer`) does not exist during movies and menus. Guest facts are in the decomp's
[notes](../../thirdparty/avpe-decomp/docs/notes/).

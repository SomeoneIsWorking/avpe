# AVPE control channel (in-emulator lucent HTTP server)

There are two. The program's own takes commands and is for all checks and live play. The other belongs to the control test in PCSX2's window
program, which no player gets, and has raw memory and calls.

## The program's commands (`ControlChannel`, `GameCommands`)

Why: [plan 0047](../plans/0047-commands-instead-of-button-presses.md).

`avpe -datapath DIR --control=FILE` listens on 127.0.0.1 at a free port and writes `{"port":…,"key":"…"}` to FILE once it does. Every request carries the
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
| POST `/profile` | `name` |
| POST `/level` | `name`: `M1`-`M7`, `A1`-`A7`, `P1`-`P7`, `MT1` and the other tutorials |
| POST `/go-on` | `past`: `film`, `demo`, `briefing`, `intro` or `over`, which must be what the game shows |
| POST `/pause`, `/back`, `/save`, `/load`, `/quit` | — |
| POST `/item` | `name`: the game's, as `Pause_Option`, or its CRC as the state has it. Rows of a list share one name, and the first is taken |
| POST `/select` | `units`: `army`, `screen` or `none` |
| POST `/camera` | `at`: `base` or `battle`; or `x` and `y` in the world |
| POST `/setting` | `setting`: its title in PC Settings; `choice`: a number from 0 |

`tools/command_game.py` is the client: `go` leads into a level, `wait` waits for a state.

A command runs on the game's thread in one queue with the player's keys. `screen` is what the player has before them; a check waits for it and never for a time.
`saves` counts the quick saves and loads that are over, a load only when its mission is past the briefing.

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
| GET `/input/dispatch` | — | bounded normal `GInputDevice` callback-dispatch identities and pending/completed diagnostic actions |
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
| POST `/input/move-absolute` | `{"x":0.5,"y":0.5}` | normalized coordinates through the game-native absolute-pointer owner |
| POST `/input/mouse-button` | `{"button":"primary","edge":"press"}` | typed edge through the corresponding original AVP:E mouse handler |
| GET `/input/menu` | — | read-only active AVP:E menu owner, callback count, focus, and raw focused-item text pointer |
| GET `/input/movie-cancellation` | — | native movie ticket, player/decoder identity, pending/dispatch/lifetime outcome, and matching deferred-call ID |
| POST `/input/menu-action` | `{"action":"down"}` | typed menu direction, activate, or cancel; Activate first admits a live movie or attract cancellation without chaining into the next menu |
| POST `/input/menu-item` | `{"item":"0x012e9540"}` | activates one live menu item through its own registered `GMenuItem::HotKeyActivate`, focused or not, within the item's parent (`+0x0C`) and with no navigation menu required; the seam for prompted letter keys |
| POST `/input/unit-command` | `{"key":"W"}`, `{"show":"true"}`, `{"group":"1","assign":"true"}` `{"jump":"base"}` or `{"special":"true"}` | gives `MissionHud` a letter key, or requests a `NativeUnitCommands` command as the product's number, Space, Backspace and Q keys do; 409 while an earlier one runs |
| GET `/input/menu-pointer` | — | read-only active menu-capable pointer owner and focused item |
| POST `/input/menu-pointer-move` | `{"x":0.7,"y":0.4}` | absolute motion followed by deferred AVP:E menu hit-testing |
| POST `/input/menu-pointer-activate` | `{}` | deferred activation through the focused menu pointer item |
| GET `/ee/deferred` | — | current deferred guest-call identity, queued/running/completed/failed state, saved caller, and restoration evidence |
| POST `/ee/call` | `{"function":"0x..","a0":"0x..",...,"cycle_budget":N}` | bounded VM-thread guest call through the AVPE EE-call shuttle |
| POST `/shutdown` | `{}` | graceful VM shutdown for the isolated control-test owner |

Client tool: `uv run python tools/avpe_http.py <status|memread|memwrite|statesave|stateload|eecall|waitpointer|moveabsolute|mousebutton|menuaction|menupointerstate|menupointermove|menupointeractivate> ...`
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
- `/input/move-absolute` moved the live rendered cursor from `(128.48,95.06)`
  to `(512.35,94.71)` through `NativeInput`, with exact temporary-stack
  restoration attested at the same nonzero address for both calls; an
  out-of-range request returned 400 and the next coherent snapshot retained
  the second position.
- `/input/mouse-button` primary press/release changed selected object identity
  from `0x01993540` to `0x01975240`; secondary release retained the selected
  object and recorded AVP:E's move-message ID `0x60039` in its current-command
  field. Duplicate and unmatched edges fail with 409, unknown button names fail
  with 400, an invalid live pointer fails with 409, and state load clears
  held-edge state.
- `/input/menu-action` changed pause focus from Resume (`0x015DFB60`) to Save
  (`0x015E0640`), activated Save through deferred `GMenu::Input`, then invoked
  the destination menu's virtual cancel handler. Ownership changed
  `0x012E85A0 -> 0x015AFA70 -> 0x012E85A0`; both deferred calls restored their
  exact guest stack frames. An earlier Press START activation changed
  `0x01346590 -> 0x0147D230`, but a later identical saved-state run completed
  and restored the deferred guest call without changing the active menu; that
  saved-state transition is therefore not deterministic evidence.
- `/input/menu-pointer-move` used the active callback-owned pointer
  `0x015FE940` and AVP:E's own hit-test to focus Resume (`0x015DFB60`) at
  normalized `(0.7,0.3)` and Save (`0x015E0640`) at `(0.7,0.4)`. An invalid
  coordinate returned 400 without queuing work. Pointer activation then
  entered menu `0x015AFA70` through a deferred call with exact stack restore.

The mission pointer (`pThe__11GAvPPointer`) does not exist during movies and menus. Guest facts are in the decomp's
[notes](../../thirdparty/avpe-decomp/docs/notes/).

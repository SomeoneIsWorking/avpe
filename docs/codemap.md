# AVPE codemap

AVPE is organized as a native product host backed by a maintained PCSX2 fork,
with locked Python provisioning and test orchestration. The standalone product
frontend lives in the fork's `pcsx2-avpe` module; Python orchestration lives in
`src/avpe/`; emulator-thread control and native guest integration live in
`thirdparty/pcsx2/pcsx2/AVPE/`; what is known about the game itself lives in
the decomp, `thirdparty/avpe-decomp` (symbol map, notes, frontier, prior art).

Project intent is in [`project-goals.md`](project-goals.md), capability state is
in [`project-state.md`](project-state.md), and atomic work is in
[`issues/`](issues/). This file owns subsystem placement only.

## Ownership map

| Subsystem | Responsibility | Current or target location | Entry point | Deep doc |
|---|---|---|---|---|
| Launcher shim | Stable locked-environment product entry | `run.sh` | `uv run --frozen avpe launch` | — |
| CLI orchestration | User commands, environment discovery, preflight | `src/avpe/cli.py` | `main()` | — |
| Product preparation | Tracked-submodule readiness, build-tool refusal, CMake configuration, and standalone `avpe` target build | `src/avpe/build.py` | `prepare_product()` | — |
| Dependency provisioning | Gitlink inspection of the three build submodules plus recursive submodule initialization; dependency provenance | `src/avpe/dependencies.py`, `.gitmodules`, `deps.toml` | `provision_submodules()` | — |
| Guest addresses | Generated from the decomp's symbol map by `thirdparty/symbol-constants`, never written by hand. C++: `AVPE::Symbol::<name>`. Python: `guest("<name>")` | `thirdparty/avpe-decomp/config/`, `thirdparty/pcsx2/pcsx2/AVPE/GuestSymbols.h`, `src/avpe/guest_symbols.py` | `AVPE/GuestSymbols.h`, `guest()` | [decomp README](../thirdparty/avpe-decomp/README.md) |
| Dependency-prefix provisioning | Selects and invokes the tracked PCSX2 Qt/dependency workflow under top-level `build/`, with tool checks and post-build prefix validation | `src/avpe/dependency_prefix.py`, `thirdparty/pcsx2/.github/workflows/scripts/` | `provision_dependency_prefix()` | — |
| Product launch | A developer's start from the checkout: the disc of `.env` handed over when set, AVPE host argv, process lifetime | `src/avpe/launch.py` | `launch()` | — |
| Standalone frontend runtime | Product process composition, PCSX2 core thread/lifecycle, and host callbacks | `thirdparty/pcsx2/pcsx2-avpe/Runtime.*`, `EmulationThread.*`, `HostServices.cpp`, `Main.cpp` | `avpe` executable | — |
| Native host shell | Sole visible top-level window, render-surface lifecycle, resize/fullscreen, focus, product shutdown, termination signals | `thirdparty/pcsx2/pcsx2-avpe/HostWindow.*`, `HostTermination.*`, `RenderSurface.*`, `NativeWindow.*` | `AVPE::HostWindow`, `AVPE::HostTermination` | — |
| Product input routing | Qt key translation, held-key ownership across menu/game transitions, and typed action dispatch | `thirdparty/pcsx2/pcsx2-avpe/HostInputRouter.*`, `HostWindow.*` | `AVPE::HostInputRouter` | [decomp: input](../thirdparty/avpe-decomp/docs/notes/input.md) |
| Product mouse policy | Mouse motion, buttons, double-click and wheel to the live menu, the HUD's items, or the mission pointer and camera; edge scrolling; a click anywhere answers a menu with nothing focused | `thirdparty/pcsx2/pcsx2-avpe/HostPointerInput.*` | `AVPE::HostPointerInput` | [PC RTS controls](issues/0021-mission-controls-as-a-pc-rts.md) |
| Controllers | Binds every connected SDL pad to the first controller port, at start and when plugged in | `thirdparty/pcsx2/pcsx2-avpe/HostControllers.*` | `AVPE::HostControllers::Bind` | [HUD plan](plans/0027-a-pc-rts-hud.md) |
| Presentation bridge | GS-to-host window acquisition and narrow display/settings control | `thirdparty/pcsx2/pcsx2-avpe/HostServices.cpp`, `Runtime.*` | `Host::AcquireRenderWindow()` | — |
| Control-test runner | Silent surfaceless PCSX2 process, isolated profile/card working copies, observed pad-hold and card-readiness lifecycles, independent bounded card-write drain, loopback transport, timebox, exact process-group cleanup | `tools/run_control_test.py`, `src/avpe/control_http.py`, `src/avpe/input_probe.py`, `src/avpe/memory_card_probe.py` | `main()`, `press_buttons()`, `await_memory_card_ready()`, `drain_memory_card_writes()` | — |
| Diagnostic guest-buffer transport | Bounded loopback reads and writes of guest memory for grounded control probes; no title policy | `src/avpe/native_guest_buffer.py` | `read_guest_buffer()`, `write_guest_buffer()` | — |
| Control-test proof reporting | Shared JSON probe acceptance/error reporting and dispatch-bound menu-pointer proof policy for surfaceless diagnostics | `src/avpe/control_test.py`, `src/avpe/native_menu_pointer_dispatch_probe.py` | `report_json_probe()`, `probe_native_menu_pointer_dispatch()` | — |
| Gameplay Pause admission proof | Validated `GPauseHandler` timer guard, one physical Start press after guest-owned readiness, and live callback/menu proof | `src/avpe/native_pause_probe.py` | `probe_gameplay_pause_menu()` | — |
| Pause Quit confirmation discovery | Bounded selected-rectangle inspection, live text/action validation, and dispatch-bound focus proof for the pause-menu Quit confirmation; no BIOS capture policy | `src/avpe/native_pause_quit_probe.py` | `pause_selection_rectangles()`, `focus_pause_selection()` | — |
| Native cache proof policy | Bounded-cache snapshot validation and active-cache polling, independent of process orchestration | `src/avpe/native_asset_cache_probe.py` | `cache_snapshot_is_verified()` | — |
| BIOS/IOP trace proof policy | Clean-boot polling, strict bounded/ordered census acceptance, grounded mission-boundary validation, and phase-labelled artifact writing | `src/avpe/native_bios_probe.py` | `bios_trace_is_verified()`, `mission_boundary_is_verified()`, `run_bios_phase()` | — |
| Private BIOS diagnostic phase dispatch | Routes bounded semaphore, event-flag, and thread diagnostics without absorbing their service-specific policies | `src/avpe/native_bios_diagnostic_phases.py` | `run_diagnostic_phase()` | — |
| Title-menu lifecycle proof | Restored-title Start transition, live-menu admission, and exact focused physical activation; no profile persistence or BIOS event policy | `src/avpe/native_title_probe.py` | `reach_title_menu()`, `activate_title_menu()` | — |
| BIOS/IOP result-summary validation | Strict scalar encoding, range, extrema, and transition-count acceptance shared by trace event validation | `src/avpe/bios_result.py` | `event_result_is_verified()` | — |
| BIOS runtime-event interpretation | Shared occurrence-count validation, typed exception-transition/counter field validation, and joint-identity summaries retaining first counter samples; no IRQ scheduling or handler inference | `src/avpe/bios_runtime_events.py` | `event_occurrences()`, `runtime_event_is_verified()`, `summarize_runtime_events()` | — |
| Save-format evidence parser | Grounded BWJ decoding and fixed game-save prefix/marker summaries; no native backend ownership | `src/avpe/save_format.py` | `decode_bwj()`, `parse_game_save_record()` | — |
| Save descriptor evidence parser | Bounded live class-type/descriptor extraction and descriptor-defined wire-body splitting; leaves class-specific `SaveEx` payloads to RE | `src/avpe/save_descriptor_probe.py` | `inspect_class_type_database()`, `parse_serialized_descriptor_body()` | — |
| SaveEx payload evidence parser | Bounded readers for selected fixed, bitmap, message-queue, and conditional class payloads; no recursive stream ownership | `src/avpe/save_ex.py` | `parse_gunit_payload()`, `parse_gobject_ai_payload_from_database()` | — |
| Save object-stream evidence parser | Bounded recursive object structures, descriptor bodies, delayed handle-ordered `SaveEx` payloads, and JSON evidence reports; no native backend ownership | `src/avpe/save_stream.py` | `parse_serialized_object_stream()`, `serialize_object_stream()` | — |
| Saves folder | The game's save files in a folder of the user's data: read whole, written beside and renamed on close; refuses names that lead out | `thirdparty/pcsx2/pcsx2/AVPE/NativeSaveFolder.*` | `AVPE::NativeSaveFolder` | — |
| Memory card library | Answers the game's eleven `sceMc*` calls from the saves folder, each done at once; takes the three-second wait out of the messages | `thirdparty/pcsx2/pcsx2/AVPE/NativeSaveCalls.*`, called by `NativeEeExecutionHooks.*` | `AVPE::NativeSaveCalls::{Use,Install,Answer}` | — |
| Profile name | Types a new profile's name on the game's "Create Profile" screen: edits the guest's name buffer and has the menu redraw its text | `thirdparty/pcsx2/pcsx2/AVPE/NativeProfileName.*` | `AVPE::NativeProfileName::{Type,Step,Tick}` | [issue 0026](issues/0026-the-profile-name-cannot-be-typed.md) |
| Mission save | What a save holds of a mission, written from a copy of the game's memory while the game goes on | `thirdparty/pcsx2/pcsx2/AVPE/MissionSave.*` | `AVPE::MissionSave::{Write,SlotOf,MissingIdentities}` | — |
| Save packing | The game's own packing (BWJ) of what a save holds | `thirdparty/pcsx2/pcsx2/AVPE/SavePacking.*` | `AVPE::SavePacking::Pack` | — |
| Clock | The PC's local time for the date on a save | `thirdparty/pcsx2/pcsx2/AVPE/NativeClock.*` | `AVPE::NativeClock::Answer` | — |
| Native profile contract | Validated live `CProfile` object/payload capture | `thirdparty/pcsx2/pcsx2/AVPE/NativeProfileContract.*` | `AVPE::NativeProfileContract::CaptureCurrent` | — |
| Recompilers for arm64 | Both processors and the vector units on arm64, beside x86's in `pcsx2/x86/`; the instruction parts are David Isztl's | `thirdparty/pcsx2/pcsx2/arm64/` | `recCpu`, `psxRec`, `CpuMicroVU0`, `CpuMicroVU1` | [plan 0041](plans/0041-arm64-recompilers.md) |
| Console tests | Programs for the console's processors, run on any recompiler, and the console's own ROM started up to its picture | `thirdparty/pcsx2/tests/ctest/core/EeMachine.*`, `*_program_tests.cpp`, `ee_block_tests.cpp`, `console_rom_tests.cpp`; `.github/workflows/arm64-check.yml` | `EeMachine` | [plan 0041](plans/0041-arm64-recompilers.md) |
| User data folder | Where saves, settings and the kept choices live on each system and under RecompLauncher | `thirdparty/pcsx2/pcsx2/AVPE/PlayerDataFolder.*` | `AVPE::PlayerDataFolder::Find` | — |
| Game identity | The one disc this port runs: serial, checksums and size, for the setup screen, the addresses' guards and the README | `thirdparty/pcsx2/pcsx2/AVPE/GameIdentity.h` | `AVPE::GameIdentity` | — |
| Game disc | Tells the disc from anything else by content, with a reason for a refusal | `thirdparty/pcsx2/pcsx2/AVPE/GameDisc.*` | `AVPE::GameDisc::WhyNotTheDisc` | — |
| First run | What is still needed at a start: named disc, else the kept one, each judged, else the setup screen with the reason, which is the shared `setup-ui` in a window of its own | `thirdparty/pcsx2/pcsx2-avpe/FirstRun.*`, `SetupScreen.*`, `pcsx2/AVPE/DiscToStart.h`, `3rdparty/setup-ui` | `AVPE::FirstRun::Prepare` | — |
| Console words left on the disc | Lists every text of the user's own disc that names a console, a card or a button and has no PC wording; a local check, as it needs the disc | `src/avpe/disc_words.py`, `tools/check_disc_words.py`; the wordings are `NativeTbdText`'s | `disc_words.without_wording()` | — |
| Linux package | The AppImage: program, resources and libraries staged, checked for player files, missing parts and too new a glibc; built in the shared Ubuntu 22.04 image | `src/avpe/appimage.py`, `tools/package_appimage.py`, `packaging/`, `recomplauncher.json`, `thirdparty/ubuntu-build-image` | `tools/package_appimage.py` | — |
| Windows package | The zip that runs without installing: PCSX2's own library pins built static with clang-cl, the program staged, checked for DLLs no Windows has, and packed the same way each time | `src/avpe/windows_dependencies.py`, `src/avpe/windows_package.py`, `tools/package_windows.py`, `packaging/windows/`, `thirdparty/pcsx2/pcsx2-avpe/windows/` | `tools/package_windows.py` | — |
| Mac package | The app for Apple silicon in a zip: staged from PCSX2's bundle, its libraries checked to be its own and old enough, signed without a developer's name but with the right to translated code; `--tests` puts the core's tests into a second one | `src/avpe/mac_package.py`, `tools/package_macos.py`, `packaging/macos/check.sh`, `thirdparty/pcsx2/pcsx2-avpe/mac/`, `.github/workflows/arm64-check.yml` | `tools/package_macos.py` | [plan 0039](plans/0039-other-systems.md) |
| Game run | The game itself played by steps from a file without a window, for pictures, checksums of memory and frame times: on any computer by hand, on the Mac as a job | `thirdparty/pcsx2/tests/ctest/core/game_run_tests.cpp`, `WholeConsole.*`; `packaging/macos/job.sh`, `packaging/macos/job/` | `GameRun.Steps` | [plan 0041](plans/0041-arm64-recompilers.md) |
| Linux package, hosted | The AppImage from a hosted computer, in the same Ubuntu image, by hand | `.github/workflows/linux-package.yml` with `tools/package_appimage.py` | `gh workflow run linux-package.yml --ref main` | — |
| Windows check | The released package on a hosted Windows computer without the game: core tests (the one with a second process from a plain folder), setup window, the console ROM with an empty disc | `.github/workflows/windows-check.yml`, `packaging/windows/check.ps1` | started by hand for a release or draft | — |
| Release | A draft with the packages of the released commit, its tag, and the publishing after the draft's files were compared | `tools/release.py` | `cut`, `publish` |
| Memory card import | Reads the title's folders off a PS2 card image; once by itself for an earlier version's card, or for a card the player names (`avpe -import-card`, `avpe import-saves`) | `thirdparty/pcsx2/pcsx2/AVPE/NativeSaveImport.*` | `AVPE::NativeSaveImport::{ReadCard,ImportOnce,ImportCard}` | — |
| Native profile save probe | Validation policy for the bounded live `CProfile` payload snapshot captured at the exact game-save entry | `src/avpe/native_save_probe.py`; composed by `src/avpe/native_bios_probe.py` | `profile_snapshot_is_verified()` | — |
| Save message-type evidence parser | Bounded decoding of the live 256-slot CMessage creator/size table and strict fixed-size lookup | `src/avpe/save_message_types.py` | `parse_message_type_database()`, `fixed_message_size()` | — |
| Project verification | Python behavior, isolation, dependency, and source-structure regressions | `tests/`, `tools/verify.py` | `tools/verify.py` | — |
| Project logging | Single Python log-level gate | `src/avpe/log.py` | `log()` | — |
| Raw-sector conversion | Streaming, validated 2352-byte-sector to ISO block conversion | `src/avpe/raw_sector.py`; CLI in `tools/raw2352.py` | `strip_image()` | — |
| ISO asset extraction | Strict ISO9660 traversal and bounded file extraction | `src/avpe/iso9660.py` | `IsoImage` | — |
| Native asset provisioning | CHD extraction, supported-revision anchors, manifest/hash validation, atomic store publication | `src/avpe/native_assets.py` | `provision_native_assets()` | — |
| Native asset store admission | Exact launcher-admitted manifest identity, strict manifest-member index, file size/content validation, and generation-safe asset records | `src/avpe/native_assets.py`, `thirdparty/pcsx2/pcsx2/AVPE/NativeAssetStore.*` | `manifest_sha256()`, `AVPE::NativeAssetStore::Resolve()` | — |
| Control client | HTTP operations for state, memory, input, and snapshots | `tools/avpe_http.py` | `main()` | [control-channel contract](re/control-channel.md) |
| Control server | Loopback routes and VM/CPU-thread dispatch | `thirdparty/pcsx2/pcsx2/AVPE/AVPE.cpp/.h` | `AVPE::Start()` | [control-channel contract](re/control-channel.md) |
| EE-call execution | Deferred admission without register mutation, context installation at the outer VM executor boundary while the guest waits for the screen (issue 0028), return-PC stop, bounded synchronous calls, and result handling | `thirdparty/pcsx2/pcsx2/AVPE/EECallShuttle.cpp/.h`; executor composition in `VMManager.cpp` | `AVPE::EECallShuttle::{BeginVmExecution,EndVmExecution,RunTransaction}` | [decomp: input](../thirdparty/avpe-decomp/docs/notes/input.md) |
| EE execution observation composition | One narrow interpreter/recompiler dispatch point for AVPE mission timing, BIOS tracing, and demand-driven title yield observers | `thirdparty/pcsx2/pcsx2/AVPE/NativeEeExecutionHooks.cpp/.h`; narrow calls in both EE engines | `AVPE::NativeEeExecutionHooks::Observe()` | — |
| IOP return observation composition | Exact registered caller-return observation for oracle import result pairing; registered blocks only in the recompiler and a pending-call gate in the interpreter | `thirdparty/pcsx2/pcsx2/AVPE/NativeIopExecutionHooks.cpp/.h`; narrow calls in both IOP engines | `AVPE::NativeIopExecutionHooks::ObserveIopExecution()` | — |
| IOP return-site registry | Fixed process-lifetime serialized admission and lock-free exact membership lookup for oracle caller return PCs; no event or import policy | `thirdparty/pcsx2/pcsx2/AVPE/NativeIopReturnSites.cpp/.h` | `AVPE::NativeIopReturnSites::Register()`, `Contains()` | — |
| Native runtime configuration | One immutable, typed AVP:E environment snapshot for diagnostic switches, control-server settings, and native asset admission; product subsystems receive narrow accessors and never read process environment state | `thirdparty/pcsx2/pcsx2/AVPE/NativeConfig.cpp/.h` | `AVPE::NativeConfig` | [control-channel contract](re/control-channel.md) |
| Mission-modal host yield | Demand-driven host CPU message pumping only at the exact AVP:E mission-goals load loop while an EE-call transaction is pending | `thirdparty/pcsx2/pcsx2/AVPE/NativeHostYield.cpp/.h`; frontend pump in `pcsx2-avpe/EmulationThread.*` and `HostServices.cpp` | `AVPE::NativeHostYield::Observe()` | — |
| Input queue | The window's events for the game's thread, in their order; moves in a row become one | `thirdparty/pcsx2/pcsx2-avpe/InputQueue.*` | `AVPE::InputQueue::{Add,Move,Run}` | [issue 0065](issues/0065-the-mouse-is-delayed.md) |
| Game cursor | What the system's cursor looks like in a mission: painted by `MissionHudView`, made a picture without the graphics card, set by `HostWindow` | `thirdparty/pcsx2/pcsx2/AVPE/GameCursor.*` | `AVPE::GameCursor::{Show,Shown}` | [issue 0065](issues/0065-the-mouse-is-delayed.md) |
| Camera scrolling | How fast the keys and the edges move the view, how it starts and stops | `thirdparty/pcsx2/pcsx2/AVPE/CameraScroll.*`, called by `NativeCameraInput` | `AVPE::CameraScroll::{Go,Step,SetPace}` | [issue 0066](issues/0066-scrolling-is-slow-and-feels-bad.md) |
| Shared pointer motion | Normalized-coordinate validation, resolution lookup, bounded guest staging, and absolute game-pointer movement | `thirdparty/pcsx2/pcsx2/AVPE/NativePointerMotion.cpp/.h` | `AVPE::NativePointerMotion::MoveAbsolute()` | [decomp: pointer](../thirdparty/avpe-decomp/docs/notes/pointer.md) |
| Shared native input staging | Little-endian encoding of AVP:E's eight-byte float-pair `CInputData` prefix | `thirdparty/pcsx2/pcsx2/AVPE/NativeInputData.cpp/.h` | `AVPE::NativeInputData::EncodeFloatPair()` | [decomp: input](../thirdparty/avpe-decomp/docs/notes/input.md) |
| Native gameplay input | Live gameplay-pointer validation, selector policy, selection edges, and contextual commands | `thirdparty/pcsx2/pcsx2/AVPE/NativeInput.cpp/.h` | `AVPE::NativeInput::MoveAbsolute()` | [decomp: pointer](../thirdparty/avpe-decomp/docs/notes/pointer.md) |
| Native camera input | Original camera move/rotate/zoom calls, minimap jump (`NativeMinimap.cpp/.h` maps map pixels to world), and before/after state capture | `thirdparty/pcsx2/pcsx2/AVPE/NativeCameraInput.cpp/.h` | `AVPE::NativeCameraInput::Apply()` | [decomp: pointer](../thirdparty/avpe-decomp/docs/notes/pointer.md) |
| Native menu input | Callback-registry menu discovery, synchronous mission-goals modal focus, exact focus, text-pointer and item-name observation, hit-testing, activation/cancel composition, named-item activation, and bounded exact-state physical-pad admission | `thirdparty/pcsx2/pcsx2/AVPE/NativeMenuInput.cpp/.h` | `AVPE::NativeMenuInput` | [decomp: menus](../thirdparty/avpe-decomp/docs/notes/menus.md) |
| Native menu-item discovery | Bounded descendant/handle validation, ActivateFocused hotkey precedence, focused-item and slider callback admission, Back-item cancellation admission, attract-owner exclusion, exact mission-goals Exit lookup, and the guest item name hash that identifies an item when sibling items share an action value; no action invocation | `thirdparty/pcsx2/pcsx2/AVPE/NativeMenuItems.cpp/.h` | `AVPE::NativeMenuItems::{FindActivationCallback,FindAdjustmentCallback,FindCancellationCallback,FindCommandItem,FindHotkeyItem,FindMissionGoalsExitItem,ReadItemName}` | [decomp: menus](../thirdparty/avpe-decomp/docs/notes/menus.md) |
| Attract cancellation admission | Unique attract-owner and registered button-descriptor discovery; guest callback retains level/owner teardown | `thirdparty/pcsx2/pcsx2/AVPE/NativeAttractInput.cpp/.h` | `AVPE::NativeAttractInput::FindCancellation()` | [decomp: menus](../thirdparty/avpe-decomp/docs/notes/menus.md) |
| Movie cancellation | Single-player one-shot admission, original readiness condition, passive MPEG/player lifetime observation, and deferred abort dispatch at the host input poll; guest owns teardown | `thirdparty/pcsx2/pcsx2/AVPE/NativeMovieInput.cpp/.h` | `AVPE::NativeMovieInput::{RequestOnCPUThread,PollOnCPUThread}` | [decomp: movies](../thirdparty/avpe-decomp/docs/notes/movies.md) |
| Movie cancellation observation | Two explicit restored-player lifetimes, safe deferred return, title-only destination, and no inherited input; never a build gate | `src/avpe/native_movie_probe.py` | `probe_native_movie_cancellation()` via `tools/run_control_test.py --probe-native-logo` | [decomp: movies](../thirdparty/avpe-decomp/docs/notes/movies.md) |
| Input callback discovery contract | Shared descriptor offsets, bounds, read-only access seam, and admitted target value; no action policy | `thirdparty/pcsx2/pcsx2/AVPE/NativeInputCallbacks.h` | `AVPE::NativeInputCallbacks::{Access,Target}` | [decomp: input](../thirdparty/avpe-decomp/docs/notes/input.md) |
| Native menu control route | Typed menu/movie endpoint dispatch, diagnostic parsing, failure/status mapping, and JSON presentation for state/actions and readiness requests | `thirdparty/pcsx2/pcsx2/AVPE/NativeMenuRoute.cpp/.h` | `AVPE::NativeMenuRoute::Handle()` | [control-channel contract](re/control-channel.md) |
| Guest pad readiness | Read-only validated CPS2Input owner, port, initialization flags, libpad state, and current/previous reports; no input or menu mutation | `thirdparty/pcsx2/pcsx2/AVPE/NativePadReadiness.cpp/.h` | `AVPE::NativePadReadiness::IsReady()` | [decomp: input](../thirdparty/avpe-decomp/docs/notes/input.md) |
| Normal input-dispatch observer | Live `GInputDevice` registry admission, current `GAttractExit`-owner state, callback identities, owner-vtable evidence, and exact queued pointer/menu callback replacement at the shipping dispatch boundary; no title-lifecycle action policy | `thirdparty/pcsx2/pcsx2/AVPE/NativeInputDispatch.cpp/.h` | `AVPE::NativeInputDispatch` | [decomp: input](../thirdparty/avpe-decomp/docs/notes/input.md) |
| Title-transition observer | Passive, exact-PC recording of the validated `GPressStartMenu::ItemActivated` and dynamic `GProfileMenu::Create` entry order; no input, guest-memory, or profile-storage mutation | `thirdparty/pcsx2/pcsx2/AVPE/NativeTitleTransition.cpp/.h`, composed by `NativeEeExecutionHooks.*` | `AVPE::NativeTitleTransition::{Start,SnapshotJson}` | — |
| Title-transition control route | Diagnostic HTTP parsing, status mapping, and JSON presentation for title-to-profile transition observation; no observer policy | `thirdparty/pcsx2/pcsx2/AVPE/NativeTitleTransitionRoute.cpp/.h` | `AVPE::NativeTitleTransitionRoute::{Start,Snapshot}` | [control-channel contract](re/control-channel.md) |
| Live prompt-font observation | Bounded, read-only capture of the exact `CzFont::Render` font, glyph map, attached text resource, and text bytes; EE hooks compose it, and the route only presents the diagnostic snapshot | `thirdparty/pcsx2/pcsx2/AVPE/NativePromptTrace.*`, `NativePromptRoute.*` | `AVPE::NativePromptTrace::Observe()`, `AVPE::NativePromptRoute::Handle()` | [prompt producer investigation](issues/0008-replace-ps2-button-prompts-with-pc-native-prompt.md) |
| Live prompt render dispatch and screen bounds | Bounded, read-only capture of the `CRender::Display` draw dispatch for explicitly armed `CRendResource` addresses (resource/render-node/resolved `Render`/owning workspace/resolved `GetMatrix`) plus the `CMeshWorkspace::GetMatrix` screen-space AABB for the same resources; unarmed draws are counted, not stored. EE hooks compose it, and the route only presents the diagnostic snapshot | `thirdparty/pcsx2/pcsx2/AVPE/NativeMeshBoundsTrace.*`, `NativeMeshBoundsRoute.*` | `AVPE::NativeMeshBoundsTrace::ObserveRenderDispatch()`, `AVPE::NativeMeshBoundsRoute::Handle()` | [prompt producer investigation](issues/0008-replace-ps2-button-prompts-with-pc-native-prompt.md) |
| PS2 button-glyph identity | Resolves the five `MASTER.TBD` glyph meshes by name CRC through the guest TBD fixup symbol table | `thirdparty/pcsx2/pcsx2/AVPE/NativePromptGlyphs.*` | `AVPE::NativePromptGlyphs::{FindSymbol,Resolve,ButtonFor}` | [prompt producer investigation](issues/0008-replace-ps2-button-prompts-with-pc-native-prompt.md) |
| Prompt keys | Keys each prompted item from its `HotKey` and label: Enter for confirm, Esc for back, else the first free label letter | `thirdparty/pcsx2/pcsx2/AVPE/NativePromptKeys.*` | `AVPE::NativePromptKeys::{KindFor,Next}` | [prompt producer investigation](issues/0008-replace-ps2-button-prompts-with-pc-native-prompt.md) |
| Prompt placement | EE-thread collection of each frame's drawn glyph culling rects and their owning items, moved by the VU1 draw-env offset read from `ViewportData`, handed to `OverPicture` at EndFrame's VIF1 kick; `/prompt/placement` presents the last frame | `thirdparty/pcsx2/pcsx2/AVPE/NativePromptPlacement.*`, `NativePromptRoute.*` | `AVPE::NativePromptPlacement::{ObserveGetMatrixRect,ObserveFrameKick}` | [prompt producer investigation](issues/0008-replace-ps2-button-prompts-with-pc-native-prompt.md) |
| Mission HUD | The PC RTS bar in place of the controller HUD: what it shows (`MissionHudModel`), where everything is and the order table (`MissionHudLayout`), its drawing (`MissionHudView`), what can be bought by the Uplink's rules (`MissionHudShop`) and the goods of the game's own menu (`MissionHudGoods`), the orders only some units have (`MissionHudSpecials`), each faction's colours and shapes (`MissionHudTheme`), the units' portraits (`MissionPortraits`); hides the guest's panels by their CRender nodes, moves the guest's minimap into the bar, gives orders through `GAvPPointer::Command*` | `thirdparty/pcsx2/pcsx2/AVPE/MissionHud*.*` | `AVPE::MissionHud::{BeginFrame,Replaces,Press,Key,Render}` | [plan 0027](plans/0027-a-pc-rts-hud.md) |
| Setup screen's look | Document, stylesheet and pictures of the screen that asks for the disc, as a design for the shared `setup-ui`: puts in the disc's numbers and rasterizes the pictures for the screen; they are drawn by `tools/draw_setup_screen.py`, the document and stylesheet are written by hand | `thirdparty/pcsx2/pcsx2/AVPE/SetupLook.*`; files in `thirdparty/pcsx2/bin/resources/avpe/setup/`; `tools/setup_screen/` | `AVPE::SetupLook::Load` | [plan 0046](plans/0046-a-setup-screen-of-our-own.md) |
| Vector drawings | The port's own SVG files as textures at the window's scale, whole or as boxes whose corners keep their size; drawings the program makes itself by name; the mission frames are drawn by `tools/draw_hud_frames.py` | `thirdparty/pcsx2/pcsx2/AVPE/SvgArt.*`; files in `thirdparty/pcsx2/bin/resources/avpe/` | `AVPE::SvgArt::{Find,Make,DrawBox,Rasterize}` | [plan 0043](plans/0043-sharp-menus-and-faction-frames.md) |
| Menu panels | The game's flat menu panels at the window's resolution: takes the meshes of a ground, a frame's line and a focus out of PS2ProcessVerts by their materials (`MenuPanels`), finds their outlines and makes SVG of them (`PanelShape`); the port's own pages use the same boxes | `thirdparty/pcsx2/pcsx2/AVPE/{MenuPanels,PanelShape}.*`; hooks in `NativeEeExecutionHooks`, drawn by `GSRenderer` | `AVPE::MenuPanels::{Take,EndFrame,Render,DrawBox}` | [plan 0043](plans/0043-sharp-menus-and-faction-frames.md) |
| Sharp text | The game's text at the window's resolution: takes the letters of `CzFont::Render` out of the sprite packets (`SharpText`) and traces their pictures from the game's loaded sheets (`GlyphTrace`); a key named in a text gets a cap (`TextKeys` finds its letters and makes room) | `thirdparty/pcsx2/pcsx2/AVPE/{SharpText,GlyphTrace,TextKeys}.*`; hooks in `NativeEeExecutionHooks`, drawn by `GSRenderer` | `AVPE::SharpText::{BeginText,TakeLetters,EndFrame,Render}`, `AVPE::GlyphTrace::Draw` | [plan 0043](plans/0043-sharp-menus-and-faction-frames.md), [decomp: letters](../thirdparty/avpe-decomp/docs/notes/rendering.md) |
| What lies over a picture | Keeps the game's text, panels and prompts with the one of its two pictures they were drawn for, through frames that are drawn over it, lays over each what the game lays over its layer, and draws them, our bar and our pages | `thirdparty/pcsx2/pcsx2/AVPE/OverPicture.*`, `Veil.h`; told by `NativeEeExecutionHooks`, `Render` called by `GSRenderer` | `AVPE::OverPicture::{Take,BeginLayer,EndFrame,Clear,Render}` | [issue 0058](issues/0058-text-over-the-picture-comes-goes-and-fades-by-itself.md), [decomp: two pictures](../thirdparty/avpe-decomp/docs/notes/rendering.md) |
| Selection and groups | Selects units, all on the screen or all that fight wherever they are, and adds the selection to a control group, through the guest's own calls | `thirdparty/pcsx2/pcsx2/AVPE/MissionSelection.*` | `AVPE::MissionSelection::{Select,AddToGroup,SelectOnScreen,SelectArmy}` | — |
| Start scene | "Starting the game" in the game's window until its first picture: `SetupScreen` captures or draws it, `RenderSurface` (on a Mac `StartingSign`) shows it until the graphics present, the overlay from then on. Without one the overlay says "Loading" | `thirdparty/pcsx2/pcsx2/AVPE/StartScene.*`, `pcsx2-avpe/Opening.h`, `SetupScreen.*`, `RenderSurface.*` | `AVPE::StartScene::{Show,End,Render}` | [issue 0034](issues/0034-the-window-is-black-for-eight-seconds-at-the-start.md) |
| Load pace | Lifts the speed limit from the call that starts a load or a save, and while the game runs neither a frame nor a film; says when the start is over | `thirdparty/pcsx2/pcsx2/AVPE/LoadPace.*`; polled in `VMManager`, enabled by `pcsx2-avpe` only | `AVPE::LoadPace::{Beat,Field,RenderSign}` | [issue 0034](issues/0034-the-window-is-black-for-eight-seconds-at-the-start.md) |
| Frame pace | 60 frames a second with the rules at 30 turns: which objects have their turn, the clock they see, and fewer looks, then fewer frames, on a slow PC | `thirdparty/pcsx2/pcsx2/AVPE/FramePace.*`, called by `NativeEeExecutionHooks.*` | `AVPE::FramePace::{BeginFrame,IsTurn,TimeToReach}` | [plan 0038](plans/0038-sixty-frames.md) |
| Drawn places | Draws what the rules moved on its way between two turns, and gives them their own places back | `thirdparty/pcsx2/pcsx2/AVPE/DrawnPlaces.*`, called by `NativeEeExecutionHooks.*` | `AVPE::DrawnPlaces::{Move,Draw,Forget}` | [plan 0038](plans/0038-sixty-frames.md) |
| Guest clock | What the game's code costs on the PS2's clock: next to nothing in the player's program | `thirdparty/pcsx2/pcsx2/AVPE/GuestClock.h`, read by the EE recompiler | `AVPE::GuestClock` | [plan 0042](plans/0042-processor-speed-of-the-device.md) |
| Texture gate | The wait for a picture between two batches ends the ground's unpacking with gaps, which it is written over | `thirdparty/pcsx2/pcsx2/AVPE/TextureGate.*`, called by `NativeEeExecutionHooks.*` | `AVPE::TextureGate::Install` | [plan 0042](plans/0042-processor-speed-of-the-device.md) |
| Draw list wait | `EndFrame` ends in the game's own wait for its transfers, so that the drawing never reads memory the game has gone on to change or free | `thirdparty/pcsx2/pcsx2/AVPE/DrawListWait.*`, called by `NativeEeExecutionHooks.*` | `AVPE::DrawListWait::{Install,IsWaitLoop}` | [plan 0042](plans/0042-processor-speed-of-the-device.md) |
| Controls page | The keys in place of the PS2 pad's picture and layouts in Options, Controls, and choosing others by mouse or arrows; also in a mission's Options, in a menu that `SettingsPage` opens | `thirdparty/pcsx2/pcsx2/AVPE/ControlsPage.*`; hooks in `NativeEeExecutionHooks`, `NativeMenuInput`, `HostInputRouter` and `HostPointerInput` | `AVPE::ControlsPage::{Step,Replaces,Point,Press,Key,Render}` | [gaps](issues/0023-gaps-against-the-xbox-pc-port.md) |
| Controls page for a controller | What each button of the controller in use does in the layout with the focus, in place of the PS2 pad's picture; read from the menu's own text | `thirdparty/pcsx2/pcsx2/AVPE/PadControlsPage.*`; hooks in `NativeEeExecutionHooks` | `AVPE::PadControlsPage::{Read,Step,Replaces,Render}` | [plan 0043](plans/0043-sharp-menus-and-faction-frames.md), [decomp: menus](../thirdparty/avpe-decomp/docs/notes/menus.md) |
| Key bindings | Which key does what in a mission, its default, name and saved form; the bar, hints, tutorials and Controls page all name keys from here | `thirdparty/pcsx2/pcsx2/AVPE/KeyBindings.*`; saved by `pcsx2-avpe/Settings` in `[AVPE/Keys]` | `AVPE::KeyBindings::{ActionOf,KeyOf,LabelOf,Bind,Reset}` | [gaps](issues/0023-gaps-against-the-xbox-pc-port.md) |
| Settings page | The PC Settings item in both of the game's options menus and a mission's Controls item, and the page the first opens: full screen, resolution, the look of the world and its parts, vertical sync, frames a second, autosaves, scroll speed | `thirdparty/pcsx2/pcsx2/AVPE/SettingsPage.*`; hooks in `NativeEeExecutionHooks`, `HostPointerInput`; drawn by `GSRenderer`; what it shares with the Controls page in `MenuPage.*` | `AVPE::SettingsPage::{Step,Input,Press,Render}` | — |
| Player settings | The choices on that page, their names and defaults; applied and saved by `pcsx2-avpe/Settings` | `thirdparty/pcsx2/pcsx2/AVPE/PlayerSettings.*` | `AVPE::PlayerSettings::{ValueOf,Choose,OnChange}` | — |
| Finer textures | Which of the game's textures get a finer one, the threads that make them, the files they are kept in, and putting them in the core's texture cache | `thirdparty/pcsx2/pcsx2/AVPE/WorldTextures.*`, `WorldTextureCache.*`; asked by `GSTextureCache` | `AVPE::WorldTextures::{Ask,Find,TakeFinished}` | [plan 0044](plans/0044-better-pictures.md) |
| Making a texture | From the game's pixels to four times the size with all levels in BC7: the network where there are lines, smooth with specks on ground and rock, leaves with their cover | `thirdparty/pcsx2/pcsx2/AVPE/TextureMaker.*`, `PictureNetwork.*` (the small network on the processor), `BlockCompression.*`; the network's file by `tools/export_picture_network.py` | `AVPE::TextureMaker::Make` | [plan 0044](plans/0044-better-pictures.md) |
| Light and mist | Soft shade, shadows, glow, light from flames and lava, relief and mist that fades: where in a frame each comes, and how strong; the camera from the game's memory | `thirdparty/pcsx2/pcsx2/AVPE/WorldLight.*`, `WorldLightDraws.*` (what the core draws), `WorldCamera.*`, `DepthLine.h` (from depth to distance), `WorldPasses.h`; `LeafEdges.h` (leaves' edges, all renderers); `DecorFog.*` (plants and stones as light as the ground below them, all renderers); `GSDeviceVKWorld.cpp`, `world.glsl`, `tfx.glsl` (Vulkan) | `AVPE::WorldLight::Before` | [plan 0044](plans/0044-better-pictures.md) |
| Prepared pipelines | The combinations of shader and state the game draws with, built on a thread of their own from the program's start on, so no frame waits for the graphics driver; the plainer drawing while one that is not on the list is built | `thirdparty/pcsx2/pcsx2/AVPE/PreparedPipelines.*`, `BackgroundThread.*`; `GSDeviceVKPrepared.cpp` (Vulkan); the list `bin/resources/avpe/known-pipelines.txt` by `tools/known_pipelines.py` | `AVPE::PreparedPipelines::{Start,Take,TakeReady,Ask}` | [issue 0055](issues/0055-the-first-time-an-effect-is-drawn-the-game-stops.md) |
| Save slots | A profile's saves: the game's four, the quick save and three autosaves; which one a new save takes, their titles, and what the Load Game list shows | `thirdparty/pcsx2/pcsx2/AVPE/SaveSlots.*`, called by `NativeEeExecutionHooks` | `AVPE::SaveSlots::{In,ForAutosave,Count,NextRow}` | — |
| Quick save | F5, F9 and autosaves: the game's own save and load, where and when they are allowed, their messages, and the briefing skipped after a load | `thirdparty/pcsx2/pcsx2/AVPE/QuickSave.*`; keys from `HostInputRouter`, ticked by `HostWindow` | `AVPE::QuickSave::{Save,Load,Tick,Render}` | [gaps](issues/0023-gaps-against-the-xbox-pc-port.md) |
| Input layout | Whether the player uses keyboard and mouse or a controller now, by the last device touched | `thirdparty/pcsx2/pcsx2/AVPE/InputLayout.*` | `AVPE::InputLayout` | [plan 0027](plans/0027-a-pc-rts-hud.md) |
| Mission intro | Whether a mission's opening camera flight runs, when no pointer, camera or order goes to the guest | `thirdparty/pcsx2/pcsx2/AVPE/MissionIntro.h` | `AVPE::MissionIntro::Runs` | [issue 0031](issues/0031-the-intro-shows-the-console-hud.md) |
| Mission end | Which button the screen after a mission starts on | `thirdparty/pcsx2/pcsx2/AVPE/NativeMissionEnd.h` | `AVPE::NativeMissionEnd` | [issue 0032](issues/0032-enter-is-ignored-after-a-mission.md) |
| Mission records | What the console's menus write down about the player's orders, which the tutorials' steps read, written for the bar's orders too | `thirdparty/pcsx2/pcsx2/AVPE/MissionRecords.*` | `AVPE::MissionRecords` | [issue 0033](issues/0033-the-tutorials-teach-the-pad.md) |
| Finished tutorials | Notes a won tutorial in the profile's five free bits and draws a tick at it in the Tutorials menu | `thirdparty/pcsx2/pcsx2/AVPE/TutorialsDone.*`, called by `NativeEeExecutionHooks.*` | `AVPE::TutorialsDone` | [issue 0067](issues/0067-finished-tutorials-are-not-shown.md) |
| Tutorials' lines | Keeps the newest line of a tutorial on the screen until its step is done | `thirdparty/pcsx2/pcsx2/AVPE/TutorialLine.*`, called by `NativeEeExecutionHooks.*` | `AVPE::TutorialLine::Keep` | [decomp: tutorials](../thirdparty/avpe-decomp/docs/notes/tutorials.md) |
| Camera orbit | The mouse's zoom, turn and tilt in a mission: changes the guest camera's offset from the place it looks at, smoothly and within limits | `thirdparty/pcsx2/pcsx2/AVPE/NativeCameraOrbit.*`; the middle button in `HostPointerInput` | `AVPE::NativeCameraOrbit::{Wheel,Turn,Straighten,Step}` | [issue 0023](issues/0023-gaps-against-the-xbox-pc-port.md) |
| Unit commands | PC keys for in-mission unit commands as registered-callback sequences: control groups, event and base jumps, the unit special | `thirdparty/pcsx2/pcsx2/AVPE/NativeUnitCommands.*` | `AVPE::NativeUnitCommands::{CardOrder,SeeKeyboardOrMouse,RecallGroup,AssignGroup,JumpToEvent,JumpToBase,UseSpecial,Step}` | [prompt producer investigation](issues/0008-replace-ps2-button-prompts-with-pc-native-prompt.md) |
| Drawn items | Where each menu or HUD item's picture and label were drawn in the last frame | `thirdparty/pcsx2/pcsx2/AVPE/NativeDrawnItems.*` | `AVPE::NativeDrawnItems::{ObservePicture,ObserveLabel,Capture,ItemAt}` | [PC RTS controls](issues/0021-mission-controls-as-a-pc-rts.md) |
| Item pointer | The menu or HUD item under the mouse and its focus | `thirdparty/pcsx2/pcsx2/AVPE/NativeItemPointer.*` | `AVPE::NativeItemPointer::{Point,ClickHud}` | [PC RTS controls](issues/0021-mission-controls-as-a-pc-rts.md) |
| Prompt gap | Moves the letters of a sentence apart to make room for its key cap | `thirdparty/pcsx2/pcsx2/AVPE/NativePromptGap.*` | `AVPE::NativePromptGap::MakeRoom` | [prompts](issues/0008-replace-ps2-button-prompts-with-pc-native-prompt.md) |
| Mouse buttons | The guest calls each mouse edge makes, queued in order on the deferred shuttle: the pointer's mouse handlers, Shift (additive) and Ctrl (type) releases, and the right button as the pad's Circle on the registered DWIM button | `thirdparty/pcsx2/pcsx2/AVPE/NativeMouseButtons.*`, `NativeInput.*` | `AVPE::NativeMouseButtons::Calls`, `AVPE::NativeInput::ApplyButtonEdge` | [PC RTS controls](issues/0021-mission-controls-as-a-pc-rts.md) |
| Drag selection | A mouse-held selection box spans the press point and the cursor instead of growing | `thirdparty/pcsx2/pcsx2/AVPE/NativeDragSelect.*` | `AVPE::NativeDragSelect::ObserveGrowBox` | [PC RTS controls](issues/0021-mission-controls-as-a-pc-rts.md) |
| Status panel | The in-game unit status panel falls back to the first selected unit when nothing is under the pointer | `thirdparty/pcsx2/pcsx2/AVPE/NativeStatPanel.*` | `AVPE::NativeStatPanel::ObserveHoverResult` | [prompt producer investigation](issues/0008-replace-ps2-button-prompts-with-pc-native-prompt.md) |
| Key labels | The PC key names the host binds to menu actions, read by the prompt overlay and title text | `thirdparty/pcsx2/pcsx2/AVPE/NativeKeyLabels.*` | `AVPE::NativeKeyLabels::{Set,Get}` | [prompt producer investigation](issues/0008-replace-ps2-button-prompts-with-pc-native-prompt.md) |
| TBD text | PC wording for published TBD strings, in place at each file's `SetupPublics` exit and again when the player takes up another device; swaps the copies the game draws | `thirdparty/pcsx2/pcsx2/AVPE/NativeTbdText.*`; hooked from `NativeEeExecutionHooks` | `AVPE::NativeTbdText::{Rewrite,Follow,InPlaceOf,CentreShift,KeysIn}` | [plan 0043](plans/0043-sharp-menus-and-faction-frames.md), [prompt producer investigation](issues/0008-replace-ps2-button-prompts-with-pc-native-prompt.md) |
| Prompt overlay | GS-thread key caps, or the controller's buttons, in place of each published glyph, mapped from the guest framebuffer into the presented display rect | `thirdparty/pcsx2/pcsx2/AVPE/NativePromptOverlay.*`; called from `GSRenderer::EndPresentFrame` | `AVPE::NativePromptOverlay::{Publish,Render,DrawKeyCap}` | [prompt producer investigation](issues/0008-replace-ps2-button-prompts-with-pc-native-prompt.md) |
| Controller buttons | Which kind of controller was used last, what stands on its buttons, and their drawing as shapes, for prompts and for buttons among letters | `thirdparty/pcsx2/pcsx2/AVPE/PadButtons.*`; told by `SDLInputSource` | `AVPE::PadButtons::{See,Family,StartName,Label,Draw}` | [plan 0043](plans/0043-sharp-menus-and-faction-frames.md) |
| Presented display rect | The top-origin window rect the guest image is presented in, stored by the GS thread each present; window-to-image pointer normalization | `thirdparty/pcsx2/pcsx2/AVPE/PresentedDisplay.*`; stored from `GSRenderer` | `AVPE::PresentedDisplay::{Store,Load,TopOrigin,Normalize}` | [decomp: input](../thirdparty/avpe-decomp/docs/notes/input.md) |
| Wide picture | Fills a window of any shape: widens the world's projection and narrows flat meshes, letters and pixel shapes; films keep 4:3 | `thirdparty/pcsx2/pcsx2/AVPE/NativeWideView.*`; shape from `GSRenderer`, hooks in `NativeEeExecutionHooks` | `AVPE::NativeWideView::{Present,EndFrame,ToFrame,ToFlat}` | [picture](issues/0025-the-picture-is-4-3-with-black-bars.md), [decomp: rendering](../thirdparty/avpe-decomp/docs/notes/rendering.md) |
| Wide mission screens | Which side of a wide window each item of the controller HUD and the Uplink belongs to | `thirdparty/pcsx2/pcsx2/AVPE/HudAnchors.*`; applied by `NativeWideView` | `AVPE::HudAnchors::{Capture,SideOf}` | [picture](issues/0025-the-picture-is-4-3-with-black-bars.md) |
| Host menu bindings | The one key-to-menu-action table; the router reads actions from it and prompts read each action's first key label; library `avpe-menu-bindings`, linked by `avpe` and the `pcsx2-qt` control-test frontend | `thirdparty/pcsx2/pcsx2-avpe/HostMenuBindings.*` | `AVPE::HostMenuBindings::{ActionForKey,PromptLabel,PublishPromptLabels}` | [prompt producer investigation](issues/0008-replace-ps2-button-prompts-with-pc-native-prompt.md) |
| Synchronous mesh-bounds capture probe | Composes the pause-admission proof with the mesh-bounds trace arm/poll/capture/stop sequence entirely inside one control-test process, avoiding cross-turn HTTP timing dependence on a still-live VM | `src/avpe/native_mesh_bounds_probe.py` | `probe_native_mesh_bounds()` via `tools/run_control_test.py --probe-native-mesh-bounds` | [prompt producer investigation](issues/0008-replace-ps2-button-prompts-with-pc-native-prompt.md) |
| PS2 submesh vertex-stream decode | Decodes the stream header, scale vector and V4-16 vertex payload `PS2ProcessVerts` hands VU1 | `src/avpe/ps2_submesh_stream.py` | `decode_submesh_stream()`; `read_prompt_vertices()` in the mesh-bounds probe | [prompt producer investigation](issues/0008-replace-ps2-button-prompts-with-pc-native-prompt.md) |
| Frame snapshot route | Current GS frame capture and bounded bottom-up BGR BMP encoding for the diagnostic `/snap` response | `thirdparty/pcsx2/pcsx2/AVPE/NativeSnapshotRoute.*` | `AVPE::NativeSnapshotRoute::Handle()`, `EncodeBmp()` | [control-channel contract](re/control-channel.md) |
| Memory-card readiness observation | CPU-thread slot presence, savestate auto-eject countdown, busy state, and derived readiness; no card policy or mutation | `thirdparty/pcsx2/pcsx2/AVPE/NativeMemoryCardState.cpp/.h` | `AVPE::NativeMemoryCardState::Capture()` | [control-channel contract](re/control-channel.md) |
| Grounded BIOS-boundary control routes | HTTP status mapping and CPU-thread handoff for the game-load, game-save, and shell-shutdown census boundaries; no capture semantics or menu policy | `thirdparty/pcsx2/pcsx2/AVPE/NativeBiosBoundaryRoute.cpp/.h` | `AVPE::NativeBiosBoundaryRoute::{Start,Capture}*()` | — |
| Native asset I/O | AVP:E title gating, path normalization, store/cache lifecycle composition, and FSSOUND cdvdman sector mapping over admitted records | `thirdparty/pcsx2/pcsx2/AVPE/NativeAssets.*`; narrow ioman/cdvdman hooks in `IopBios.cpp` | `AVPE::NativeAssets::ResolveIomanOpen()`, `ResolveCdvdSearch()` | — |
| Disc image files | Finds and reads files of the player's disc image beside the emulated drive, for the asset cache | `thirdparty/pcsx2/pcsx2/AVPE/GameDiscFiles.*`; user data of sectors in `CDVD/InputIsoFile` | `AVPE::GameDiscFiles` |
| Disc drive without its time | No spin-up, seek or reading time for what still goes through the emulated drive | `thirdparty/pcsx2/pcsx2/AVPE/DiscDrive.*`; asked by `CDVD.cpp` | `AVPE::DiscDrive::Wait` |
| Native asset byte cache | Immutable 64 KiB pages, exact 512-page/32 MiB true-LRU bound, coalesced transient host reads, and generation invalidation shared by ioman and cdvdman | `thirdparty/pcsx2/pcsx2/AVPE/NativeAssetCache.*` | `AVPE::NativeAssetCache::ReadAt()` | — |
| Native ioman file adapter | Per-descriptor read/seek cursor over admitted records and the shared cache, with no persistent host file handle | `thirdparty/pcsx2/pcsx2/AVPE/NativeAssetFile.*` | `AVPE::NativeAssetFile::Open()` | — |
| Native CDVD completion pairing | Fixed-capacity, one-shot caller-stack pairing from claimed FSSOUND sector reads to their matching `sceCdGetError` result | `thirdparty/pcsx2/pcsx2/AVPE/NativeCdvdCompletion.*`; narrow import hooks in `IopBios.cpp` | `AVPE::NativeCdvdCompletion::Record()`, `Consume()` | — |
| Native asset save-state recovery evidence | Atomic CPU-thread descriptor/mapping snapshots and strict live round-trip proof policy over the shipping HLE save-state owner | `thirdparty/pcsx2/pcsx2/AVPE/NativeAssetStateSnapshot.*`, narrow descriptor enumeration in `IopBios.*`, `src/avpe/native_asset_probe.py` | `AVPE::NativeAssetStateSnapshot::CaptureJsonOnCPUThread()`, `probe_native_ioman_state_recovery()`, `probe_native_cdvd_state_recovery()` | — |
| Native guest reset evidence | CPU-thread reset boundary, production guest-reset epoch, cleanup attestation, and post-reset native-read proof policy | `thirdparty/pcsx2/pcsx2/AVPE/NativeGuestReset.*`, `R3000A.cpp`, `NativeAssetStateSnapshot.*`, `src/avpe/native_asset_probe.py` | `AVPE::NativeGuestReset::Handle()`, `AVPE::NativeAssets::RecordGuestReset()`, `probe_native_asset_guest_reset()` | — |
| Native asset byte differential | Bounded canonical-chunk assembly, PCSX2 ISO-reader oracle capture, strict source-separated comparison, and mismatch controls | `thirdparty/pcsx2/pcsx2/AVPE/NativeAssetByteTrace.*`, `src/avpe/asset_byte_compare.py` | `AVPE::NativeAssetByteTrace::CaptureIsoOracle()`, `compare_asset_byte_traces()` | — |
| Native load timing differential | Grounded guest/host boundary capture, actual-backend identity, strict symmetric sample validation, and drift/reduction controls | `thirdparty/pcsx2/pcsx2/AVPE/NativeLoadTiming.*`, `src/avpe/load_timing.py` | `AVPE::NativeLoadTiming::SnapshotJson()`, `compare_load_timing_samples()` | — |
| BIOS/IOP observation census | Trace lifecycle plus grounded mission entry/return, loader/chunk timing, nested `LoadCore` phases, indirect initializers, and object factories; no service behavior ownership | `thirdparty/pcsx2/pcsx2/AVPE/NativeBiosTrace.*`, `NativeMissionLoadTiming.*`, narrow calls in `IopBios.cpp` | `AVPE::NativeBiosTrace::SnapshotJson()`, `CaptureMissionBoundaryJson()` | — |
| Diagnostic semaphore phase | Private nonblocking EE semaphore lifecycle, signed result and stack-restoration admission, and v7 census capture; no title semaphore ownership or HLE implementation | `src/avpe/native_semaphore_probe.py` | `probe_semaphore_lifecycle()` via `tools/run_control_test.py --probe-bios-phase semaphore` | — |
| Diagnostic event-flag phase | Grounded non-waiting event-flag wrapper result vector and stack-restoration admission; no wait/clear semantics or HLE implementation | `src/avpe/native_event_flag_probe.py` | `probe_event_flag_invalid_id()` via `tools/run_control_test.py --probe-bios-phase event-flag-negative` | — |
| Diagnostic interrupt-handler phase | Captures grounded interrupt-controller wrapper result shapes for an all-ones handler token; no handler delivery or HLE implementation | `src/avpe/native_interrupt_handler_probe.py` | `probe_interrupt_handler_invalid_id()` via `tools/run_control_test.py --probe-bios-phase interrupt-handler-negative` | — |
| Diagnostic SIF-register phase | Captures grounded `sceSifGetReg` values for the five low selectors from a restored state; no SIF state mutation or HLE implementation | `src/avpe/native_sif_query_probe.py` | `probe_sif_registers()` via `tools/run_control_test.py --probe-bios-phase sif-query` | — |
| Diagnostic entry-address phase | Captures the grounded invalid-token result for `GetEntryAddress`; no valid loader lookup or HLE implementation | `src/avpe/native_entry_address_probe.py` | `probe_invalid_entry_address()` via `tools/run_control_test.py --probe-bios-phase entry-address-negative` | — |
| Diagnostic SIF-DMA phase | Captures the grounded invalid-token result for `sceSifDmaStat`; no DMA creation, completion, or HLE implementation | `src/avpe/native_sif_dma_probe.py` | `probe_invalid_sif_dma()` via `tools/run_control_test.py --probe-bios-phase sif-dma-negative` | — |
| Diagnostic OSD-config phase | Captures the grounded four-byte `GetOsdConfigParam` output-buffer write; no OSD policy or HLE implementation | `src/avpe/native_osd_config_probe.py` | `probe_osd_config_output()` via `tools/run_control_test.py --probe-bios-phase osd-config-output` | — |
| Diagnostic GS H-parameter phase | Captures the three grounded four-byte `GetGsHParam` output-buffer writes; no GS policy or HLE implementation | `src/avpe/native_gs_h_param_probe.py` | `probe_gs_h_param_output()` via `tools/run_control_test.py --probe-bios-phase gs-h-param-output` | — |
| Diagnostic OSD-config v2 phase | Captures the grounded full-span `GetOsdConfigParam2` output-buffer write; no OSD v2 policy or HLE implementation | `src/avpe/native_osd_config2_probe.py` | `probe_osd_config2_output()` via `tools/run_control_test.py --probe-bios-phase osd-config2-output` | — |
| Diagnostic COP0 phase | Captures a stable read-only subset of `GetCop0` register results from a restored state; volatile timing and exception registers remain excluded | `src/avpe/native_cop0_probe.py` | `probe_cop0_registers()` via `tools/run_control_test.py --probe-bios-phase cop0-query` | — |
| Diagnostic thread phase | Safe invalid-ID EE thread-service calls, signed result and stack-restoration admission, and v7 census capture; no thread creation, wakeup, or HLE implementation | `src/avpe/native_thread_probe.py` | `probe_thread_invalid_id()` via `tools/run_control_test.py --probe-bios-phase thread-negative` | — |
| Game-save census boundary | Exact `CProfile::SaveGame` profile-validated entry and final-return observation, including the live `CProfile` payload contract, BIOS/IOP capture scoping, and returned game result; no input policy or native-save implementation | `thirdparty/pcsx2/pcsx2/AVPE/NativeGameSaveBoundary.*`; composed by `NativeEeExecutionHooks.*` | `AVPE::NativeGameSaveBoundary::Start()`, `CaptureJson()` | — |
| Game-load census boundary | Exact `CProfile::LoadGame` profile-validated entry and final-return observation after live `GLoadPacifyMenu::Process`, plus the surfaceless normal-menu and synchronous mission-modal proof policy; no native-save implementation | `thirdparty/pcsx2/pcsx2/AVPE/NativeGameLoadBoundary.*`, composed by `NativeEeExecutionHooks.*`; `src/avpe/native_game_load_probe.py` | `AVPE::NativeGameLoadBoundary::Start()`, `CaptureJson()`; `run_game_load_phase()` | — |
| Guest-reset BIOS diagnostic | Arms the bounded BIOS sink around the real VM reset and records module-release presence or an explicit negative; no shutdown ownership or HLE implementation | `src/avpe/native_bios_reset_probe.py`, dispatched by `src/avpe/native_bios_probe.py` | `run_guest_reset_phase()` via `tools/run_control_test.py --probe-bios-phase guest-reset` | — |
| Shell-shutdown census boundary | Exact live `CShell::Quit` entry through `CShell::MainLoop` return, including BIOS/IOP capture scoping and quit-bit validation; no menu policy or host/VM lifecycle ownership | `thirdparty/pcsx2/pcsx2/AVPE/NativeShellShutdownBoundary.*`; composed by `NativeEeExecutionHooks.*` | `AVPE::NativeShellShutdownBoundary::Start()`, `CaptureJson()` | — |
| BIOS/IOP census event store | Bounded sequence-ordered event admission, identity/result-summary coalescing, JSON serialization, and exact EE BIOS and IOP oracle entry/return pairing under the trace owner's lock | `thirdparty/pcsx2/pcsx2/AVPE/NativeBiosEventStore.*` | `AVPE::NativeBiosEventStore::Store` | — |
| CPU exception observation | CPU-thread scoped before/after register snapshots across actual EE/IOP exception routines, including early returns; no CPU semantics or handler execution inference | `thirdparty/pcsx2/pcsx2/AVPE/NativeExceptionObservation.*` | `AVPE::NativeExceptionObservation` | — |
| Console ROM | The open ROM in the program, or a developer's `--bios=`; where the console's own settings are kept; the ROM's complaints about missing services as named errors; its own screen is kept from the player | `thirdparty/pcsx2/pcsx2/AVPE/Firmware.*`, `RomCover.*`, `3rdparty/openps2bios`, target `avpe-firmware` in `pcsx2-avpe/CMakeLists.txt` | `AVPE::Firmware` | — |
| Diagnostic UI | RmlUi developer-only diagnostics and inspection surfaces | target: a `DebugUI` module under `thirdparty/pcsx2/pcsx2-avpe/` | target: `AVPE::DebugUI` | target: debug-UI contract |
| Diagnostic pad injection | Bootstrap-only active-low DS2 injection | `thirdparty/pcsx2/pcsx2/SIO/Pad/PadDualshock2.cpp` | `GetButtons()` integration | [control-channel contract](re/control-channel.md) |
| RE helpers | Ghidra extraction, caller discovery, static-data inspection, singleton inventory | `tools/ghidra_scripts/`, `tools/pthe_syms.txt` | individual tools | [decomp: input](../thirdparty/avpe-decomp/docs/notes/input.md) |

## Source map

```text
run.sh                         locked launcher shim
src/avpe/                      host-side product orchestration
├── cli.py                     command and prerequisite owner
├── control_http.py            isolated loopback control transport
├── dependencies.py            submodule inspection/provisioning owner
├── iso9660.py                 strict user-disc filesystem reader
├── launch.py                  emulator process/config owner
├── log.py                     Python logging owner
├── native_assets.py           validated native-store provisioner
├── native_asset_cache_probe.py bounded-cache proof policy
├── native_asset_probe.py       native lifecycle and live save/load proof policy
├── native_bios_probe.py        clean-boot BIOS/IOP trace proof policy
├── native_bios_diagnostic_phases.py  private diagnostic phase dispatch
├── native_bios_call.py         shared typed EE-call transport for BIOS phases
├── native_semaphore_probe.py   private semaphore lifecycle proof policy
├── native_event_flag_probe.py  non-waiting event-flag result proof policy
├── native_interrupt_handler_probe.py  interrupt-handler result proof policy
├── native_sif_query_probe.py  SIF-register result proof policy
├── native_entry_address_probe.py  invalid GetEntryAddress result proof policy
├── native_sif_dma_probe.py  invalid SIF-DMA result proof policy
├── native_osd_config_probe.py  GetOsdConfigParam output proof policy
├── native_gs_h_param_probe.py  GetGsHParam output proof policy
├── native_osd_config2_probe.py  GetOsdConfigParam2 output proof policy
├── native_cop0_probe.py  GetCop0 register proof policy
├── native_guest_buffer.py       diagnostic guest-memory read/write transport
├── native_thread_probe.py      safe thread-service negative proof policy
├── native_title_probe.py       title-menu lifecycle and physical activation proof
├── native_game_load_probe.py   normal game-load flow and boundary proof policy
├── bios_result.py              strict bounded service-result validation
├── input_probe.py              observed diagnostic pad press/release lifecycle
├── memory_card_probe.py        isolated card copy and live readiness proof policy
├── native_menu_pointer_dispatch_probe.py dispatch-bound menu pointer proof policy
├── native_pause_probe.py       gameplay Pause timer/admission proof policy
├── native_pause_quit_probe.py  grounded pause Quit confirmation discovery
├── save_format.py              grounded BWJ/save-prefix parser
├── asset_byte_compare.py      strict native/ISO chunk comparator
├── load_timing.py             strict symmetric timing comparison policy
└── raw_sector.py              streaming raw-sector converter
tools/                         project automation and control clients
├── avpe_http.py               live control client
├── run_control_test.py        surfaceless and silent test process owner
├── play_product.py            the product in a headless Gamescope, a Windows one under Wine: keys, mouse, pictures
├── virtual_pad.c              a pad only the product sees (`play_product.py --pad`)
├── stand_in_portal.py         a desktop's file window on a bus of its own (`play_product.py --portal`)
├── verify.py                  local verification gates
├── raw2352.py                 disc-sector conversion
└── ghidra_scripts/            maintainer-only RE extraction
thirdparty/pcsx2/pcsx2/AVPE/   fork-side AVPE integration owner
├── GuestObjects.*             validated AVP:E guest object/handle reads
├── NativeConfig.*             immutable typed runtime configuration owner
├── NativeAssets.*             title-gated ioman/CDVD native asset boundary and observations
├── NativeAssetByteTrace.*     bounded native/ISO canonical-chunk evidence
├── NativeAssetCache.*         bounded immutable-page LRU and transient host reads
├── NativeCdvdCompletion.*     one-shot native read/GetError result pairing
├── NativeAssetFile.*          cache-backed ioman descriptor cursor
├── GameDiscFiles.*           files of the player's disc image, beside the drive
├── DiscDrive.*               the emulated drive's waits, none for this game
├── NativeAssetStore.*         exact manifest admission and validated member index
├── NativeAssetStateSnapshot.* atomic diagnostic view of frozen native I/O state
├── NativeLoadTiming.*         grounded native/optical loading-time evidence
├── NativeBiosEventStore.*     bounded BIOS/IOP events and exact return pairing
├── NativeExceptionObservation.* CPU-thread exception-transition snapshots
├── NativeBiosBoundaryRoute.*  grounded game-load/save/shutdown control routes
├── NativeBiosTrace.*          trace lifecycle and grounded mission load progress/boundary capture
├── NativeGameSaveBoundary.*   exact CProfile::SaveGame capture boundary
├── NativeGameLoadBoundary.*   exact CProfile::LoadGame capture boundary
├── NativeShellShutdownBoundary.* exact CShell::Quit to MainLoop-return capture boundary
├── NativeEeExecutionHooks.*   shared EE observer composition point
├── NativeIopExecutionHooks.*  exact registered IOP return observation point
├── NativeIopReturnSites.*     bounded exact IOP caller-return PC registry
├── NativeHostYield.*          exact mission-modal host CPU transaction yield
├── NativeInput.*              gameplay pointer and button semantics
├── NativeInputCallbacks.h     shared callback discovery/read contracts
├── NativeAttractInput.*       exact attract-button cancellation admission
├── NativeMovieInput.*         one-shot movie readiness and original abort dispatch
├── NativeInputDispatch.*      normal callback-dispatch observation and queued actions
├── NativeTitleTransition.*    passive title-to-profile handoff observation
├── NativeTitleTransitionRoute.* HTTP adapter for title-transition evidence
├── NativeMemoryCardState.*    CPU-thread card readiness observation
├── NativePadReadiness.*       guest controller initialization/report readiness
├── NativeMenuInput.*          callback/menu-modal discovery and typed menu actions
├── NativeMenuItems.*          bounded menu-item discovery and action eligibility
├── MissionHud*.*              the PC RTS bar of a mission
├── KeyBindings.*             which key does what in a mission
├── QuickSave.*               quick save, quick load and autosaves
├── SaveSlots.*               the saves of a profile, and the load list
├── LoadPace.*                loads at the PC's speed, and the sign at the start
├── StartScene.*              the setup screen's last picture, until the game shows something
├── FramePace.*               60 frames a second, the rules at 30 turns
├── DrawnPlaces.*             what moved, drawn between two turns
├── GuestClock.h              the game's code at the device's speed
├── DrawListWait.*            a frame's drawing is taken to its end before the game goes on
├── TextureGate.*             a picture's wait no longer leaves the unpacking with gaps on
├── ControlsPage.*            the keys on the Controls page
├── PadControlsPage.*         the controller's buttons there
├── SettingsPage.*            the PC Settings item and page
├── PlayerSettings.*          what is chosen there
├── WorldTextures.*           finer textures of the 3D world, made once and kept
├── WorldTextureCache.*       puts them in the core's texture cache
├── TextureMaker.*            makes one from the game's
├── TextureUse.h              how a draw uses a texture: each use has its own
├── PictureNetwork.*          the small network it uses
├── BlockCompression.*        BC7
├── PreparedPipelines.*       the graphics card's programs, built before the game needs them
├── BackgroundThread.*        a thread that gives way to the game
├── WorldLight.*              shade, shadows, glow and mist of a frame
├── WorldLightDraws.*         tells it what the core draws
├── DecorFog.*                plants and stones shaded by the fog of war at each corner
├── LeafEdges.h               which draws are leaves, for the shaders to narrow their edges
├── WorldCamera.*             the mission's camera
├── DepthLine.h               from the depth of the picture to distance
├── MenuPage.*                what the two pages share
├── SvgArt.*                  the port's own SVG drawings as textures
├── MenuPanels.*              the game's menu panels, drawn sharp
├── PanelShape.*              their outlines, and the SVG made of them
├── SharpText.*               the game's text, drawn sharp
├── OverPicture.*             text, panels and prompts kept with their picture, under its fades
├── Veil.h                    a colour that lies over what is drawn, and how it darkens or covers it
├── TextKeys.*                keys named in its texts
├── GlyphTrace.*              a letter's picture traced at any size
├── MissionPortraits.*         pictures of units for it, from the game's own model display
├── NativeWideView.*          the picture in a window wider than 4:3
├── InputLayout.*              keyboard and mouse, or controller
├── PadButtons.*               the buttons of the controller in use, drawn
├── NativeUnitCommands.*       PC keys for in-mission unit commands
├── NativeMouseButtons.*       guest calls each mouse edge makes
├── NativeStatPanel.*          status panel follows the selection
├── NativeDragSelect.*         mouse drag-box selection
├── NativeMenuRoute.*          native-menu diagnostic HTTP adapter
└── NativePointerMotion.*      shared absolute pointer movement mechanics
thirdparty/pcsx2/pcsx2-avpe/    standalone product frontend
├── Main.cpp                    process composition and product CLI
├── Runtime.*                   host-facing frontend orchestration
├── EmulationThread.*           PCSX2 core lifecycle owner
├── HostServices.cpp            PCSX2 Host callback implementation
├── HostInputRouter.*          key-to-typed-action policy
├── HostPointerInput.*         mouse policy and edge scrolling
├── InputQueue.*              the window's events for the game's thread
├── HostControllers.*         pads bound when they are plugged in
├── HostTermination.*          SIGTERM/SIGINT/SIGHUP to graceful window close
├── HostMenuBindings.*         key-to-menu-action table and Enter/Esc prompt labels
├── HostWindow.*               window and platform event capture
└── RenderSurface.*            low-level native graphics surface
docs/re/                       subsystem RE and operating contracts
docs/issues/                   atomic work and investigation points
```

## Where does new work go?

- Guest function invocation and EE register/PC lifetime belong in the dedicated
  fork-local `EECallShuttle` module, not the HTTP route implementation.
- EE instruction observation composition belongs in `NativeEeExecutionHooks`;
  exact title wait-loop host pumping belongs in `NativeHostYield`. Neither owns
  guest menu semantics or grows the interpreter/recompiler entry points.
- Gameplay keyboard/mouse semantics belong in fork-local `NativeInput`; menu
  discovery and actions belong in peer `NativeMenuInput`. Shared absolute
  pointer mechanics belong in `NativePointerMotion`; both semantic owners use
  validated object and handle reads through `GuestObjects`. Host clients only
  translate platform events into typed intent.
- The game's saves belong in fork-local `NativeSaveCalls` (the library's calls), `NativeSaveFolder` (files) and
  `NativeSaveImport` (reading a card); generic PCSX2 card emulation remains outside them, and no card is plugged in.
- AVP:E namespace, guest-visible asset semantics, and lifecycle composition
  belong in fork-local `NativeAssets`; exact manifest admission, member lookup,
  and content identity belong in its private `NativeAssetStore` peer. Bounded
  immutable pages and transient host reads belong in `NativeAssetCache`, while
  `NativeAssetFile` owns only the ioman descriptor cursor. Both ioman and
  cdvdman consume the same generation-safe cache through `NativeAssets`.
  The matching FSSOUND `sceCdGetError` result belongs in the bounded
  `NativeCdvdCompletion` peer rather than consulting unrelated optical state.
  Grounded CDVD/IOP hooks call that owner; they do not absorb game-specific
  file tables or host I/O policy.
- Native-versus-ISO byte evidence belongs in the peer `NativeAssetByteTrace`
  module and the strict Python comparator. It does not own shipping I/O policy
  and must stay disabled during loading-time measurements.
- Native-versus-optical timing evidence belongs in peer `NativeLoadTiming` and
  the strict Python timing policy. It does not own shipping cache policy, and
  it never runs with byte tracing enabled.
- What the console's kernel and modules do belongs in our fork of OpenPS2BIOS
  (`3rdparty/openps2bios`), not in hooks. The fork's BIOS, EE kernel and IOP
  integration points stay narrow and hold no second copy of a service.
- The visible native window and its platform lifecycle belong in the fork's
  standalone `thirdparty/pcsx2/pcsx2-avpe/` frontend. PCSX2's Qt application
  is a diagnostic/oracle frontend only and is absent from the product target.
- Desktop options are presented by AVP:E's existing menu system through a
  dedicated owner, `SettingsPage`. It changes `PlayerSettings`, which the
  standalone frontend's `Settings` listens to; that delegates to the existing PCSX2 graphics/display
  setting owners; the guest menu does not own host persistence policy.
- Optional RmlUi diagnostics belong in a dedicated `DebugUI/` frontend module.
  They may inspect the same narrow interfaces but do not become the shipping
  options surface or a second source of settings policy.
- New HTTP framing/server capability belongs in Lucent; AVPE owns only routes
  and game-specific semantics.
- New launcher commands compose modules under `src/avpe/`; discovery, build,
  and launch policy do not grow in `run.sh`.
- Reverse-engineered facts go in the relevant `docs/re/` contract; goals, project
  state, and issues retain their separate authorities.

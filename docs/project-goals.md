# AVPE project goals

Goals are epic-level product intent. Factual capability coverage lives in
[`project-state.md`](project-state.md), atomic work in [`issues/`](issues/),
and code ownership in [`codemap.md`](codemap.md).

## G001 — Desktop AVPE product

**Outcome.** A user who supplies a legally obtained *Aliens Versus Predator:
Extinction* disc image can provision and launch the current PC product through
`./run.sh` on a supported desktop system without supplying console firmware.

**Why.** The project exists to make AVP:E directly usable as a maintained PC
experience rather than a collection of reverse-engineering experiments.

**Success conditions.** The zero-argument launcher provisions portable inputs,
builds the maintained PCSX2 fork and AVPE host when needed, and opens the
windowed product in an AVPE-owned host shell. That shell owns the visible
window, input focus, product menus, and presentation lifecycle; PCSX2's generic
main window, render window, and emulator settings UI are not exposed in the
normal product. The documented native dependencies, a compatible C++ compiler,
`uv`, and the user-supplied game assets are sufficient; Ghidra and other
maintainer-only RE tools are not runtime or build prerequisites.

**Related state items.** S001, S003–S006, S012–S013, S020, S027.

## G002 — Native PC RTS control

**Outcome.** Menus and gameplay use a native keyboard-and-mouse control scheme
modeled on established PC RTS conventions, with StarCraft as the primary
interaction reference, routed into AVP:E's own input, pointer, selector,
camera, and command systems.

**Why.** A PC port should expose PC-native controls and preserve the game's
semantics instead of presenting keyboard/mouse as a virtual DualShock wrapper.

**Success conditions.** Absolute cursor motion, left-click and drag selection,
right-click contextual commands, keyboard shortcuts, camera movement, minimap
behavior, selector-mode changes, and every normal game menu (title, mission,
pause, and in-game) behave coherently with keyboard and mouse as a PC RTS and
are dynamically verified against the running game. In a mission the player has a
PC RTS HUD: a bar along the bottom with clickable icons for the selection and its
orders, not the console's panels with keys on them (plan 0027). Normal product menus and
gameplay show PC-native action prompts such as `Esc — Back`, mouse buttons, and
configured key bindings instead of PlayStation button glyphs. The reference
supplies interaction conventions, not copied StarCraft assets, code, or game
rules.

**Related state items.** S002, S005–S011, S013, S029.

## G003 — PC-native saves

**Outcome.** AVP:E progress is stored as ordinary PC save files owned by the
port, without exposing a virtual PS2 memory-card image or memory-card management
UI in the normal product path.

**Why.** Saves are durable user data. A PC product should give them explicit,
portable ownership, atomic persistence, and actionable failures rather than
embedding them in an opaque emulated-card container.

**Success conditions.** The game's save/load boundary and on-card schema are
grounded from the executable and real save data; profiles, slots, settings, and
autosave data round-trip through a versioned native backend; writes are atomic
and recoverable; corrupted or incompatible data is refused by name; a clean
restart loads the same progress; and existing AVP:E memory-card progress has a
one-time import path into the native representation.

**Related state items.** S014–S017.

## G004 — Native options and display configuration

**Outcome.** AVPE extends the game's own options menus with project-owned
graphics, display mode, and resolution controls appropriate to a desktop game.

**Why.** Product settings should be discoverable inside AVPE and expressed in
game-facing language rather than requiring users to navigate PCSX2's general
emulator interface or edit configuration files.

**Success conditions.** The game's normal options path exposes the desktop
settings, enumerates supported display choices, applies graphics and resolution
changes through their authoritative PCSX2 owners, persists them in
project-owned configuration, reports rejected combinations clearly, and
restores the same choices after a clean restart. The added controls use the
same PC-native prompts and keyboard/mouse behavior as the rest of the game.

**Related state items.** S018–S020, S029.

## G005 — PC-native asset I/O

**Outcome.** Normal AVP:E asset loading reads directly from native PC storage
instead of traversing the emulated PS2 optical-disc request, seek, and transfer
stack.

**Why.** Optical-drive latency and the many layers needed to reproduce it are
console constraints, not desirable PC behavior. Collapsing that path into
native file reads should make mission and transition loading substantially
faster while keeping the game's asset semantics intact.

**Success conditions.** The executable's disc/file boundary and supported
asset namespace are grounded; user-supplied disc content provisions into a
validated native asset store; and, after bootstrap, supported game asset
opens, searches, seeks, and reads complete when native host storage or the
bounded host cache completes them. Those operations do not enter the emulated
optical seek, sector-ready, or transfer-timing path and do not add console-disc
latency. Representative startup and mission/transition traces show zero
optical fallthrough for supported assets and materially lower loading time,
while byte content and the guest-visible success semantics exercised by the
title remain intact. Missing or invalid native-store inputs fail closed before
a native claim. Exhaustive reproduction of malformed-disc,
optical-media-error, and console-drive timing behavior is not a success
condition for the PC-native path.

**Related state items.** S021–S024.

## G006 — No BIOS file

**Outcome.** AVPE boots and runs the supported game revision on an open
implementation of the PS2 firmware that is part of the program, without a
retail BIOS.

**Why.** A PC-native release should not depend on opaque copyrighted console
firmware, and a player should not have to find one.

**Success conditions.** The firmware is OpenPS2BIOS, MIT, built from source in
our own fork (plan 0035). The game boots, loads, plays, saves, transitions and
quits with no retail BIOS bytes present; an unknown service fails by its exact
name; and the normal product cannot silently fall back to external firmware.
Behaviour is compared against a console's BIOS until each required service is
verified. OpenPS2BIOS is an independent rewrite, not clean-room work in the
strict sense, by its own README; nothing in our fork comes from Sony's code.

**Related state items.** S025–S028.

## Direction from the user

- 2026-12-23: go on with this port (it last moved on 10 November). The same day: every port that has no decomp of its own
  title gets one, before other work, and this port was one of them.
- 2026-12-23: keyboard prompts on the controller's panels still play like a console RTS; a mission needs a HUD along the
  bottom with clickable icons, as PC RTS games have (plan 0027).
- 2026-12-23: the user's game files may be copied to their own machines, for builds and test runs there.
- 2026-12-24: the port is published on GitHub, and "it needs to be HLE bios as I asked so people won't need bios to
  play": the first public release is the one that needs no BIOS file (G006).
- 2026-12-24: "It should behave like a PC game on disk operations, no DVD, no memory card, speeds should match how
  they should be on a PC with SSD" (issue 0036, before the release).
- 2026-12-24: no mention of memory cards or a console anywhere in the port.
- 2026-12-24: the port runs at 60 frames a second instead of 30, by the game itself if its logic allows, else by
  interpolation (plan 0038).
- 2026-12-24: the port should run on more than Linux: Windows first, then the Mac (plan 0039).
- 2026-12-24: on arm64 it runs natively, not under Rosetta, the Mac first (plan 0041).
- 2026-12-24: "Try to use PC processor not PS2, use dynarec" and "I don't think we should use emulated processor": the game's
  code runs as PC code through the dynarec, with no PS2 clock deciding how much fits in a frame, and parts of the console are
  replaced by native code over time (plan 0042).

## Constraints and non-goals

- The product is an AVPE-owned native host shell backed by a maintained PCSX2
  fork plus project integration; static recompilation is not the selected
  architecture.
- Shipping keyboard/mouse control directly drives game-native structures and
  functions. Pad injection may remain a diagnostic/bootstrap instrument, not
  the finished input architecture.
- StarCraft is a control-design reference only; AVPE does not reproduce its
  copyrighted presentation, assets, code, or title-specific mechanics.
- AVP:E's own menu system presents native options so the product has one
  coherent shipping UI stack. Existing PCSX2 graphics, display, and persistence
  subsystems remain authoritative for the settings themselves. RmlUi may be
  used for developer diagnostics, but is not the normal product options path.
- Native saves replace AVP:E's memory-card dependency only. A generic PS2
  memory-card manager or save backend for unrelated games is out of scope.
- PC-native asset I/O replaces AVP:E's normal game-data reads only. Copyrighted
  content remains derived from the user's own disc image and is never committed
  or distributed by the project.
- We fix the open firmware where this game needs it.
  General PS2 software compatibility and redistribution of Sony firmware are
  explicit non-goals.
- Copyrighted game and BIOS assets remain user supplied and untracked.
- The normal user launch is windowed through the AVPE shell. Surfaceless,
  timeboxed, and HTTP-controlled modes are developer/agent interfaces and are
  never routed through `run.sh`.
- Unrelated general-purpose PCSX2 features are outside this project's goals.

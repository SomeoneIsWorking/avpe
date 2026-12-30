---
id: 3
title: Replace PCSX2 product window with AVPE host shell
status: resolved
symptom: normal product and prior agent tests expose PCSX2's generic game render window instead of an AVPE-owned native shell
state_items: S013,S018,S020
tags: host,pcsx2,presentation,rmlui
created: 2026-08-26
updated: 2026-12-30
---

## Root cause

The product launcher starts PCSX2's Qt host directly, so PCSX2's generic
`MainWindow` / `DisplaySurface` owns the visible product window. Hiding the
emulator UI with `-nogui` does not change that ownership and cannot provide an
AVPE-native shell.

## Required change

Use the PCSX2 emulation core as a library behind an AVPE-owned executable, as a
frontend such as LRPS2/libretro does. AVPE owns presentation, input routing,
fullscreen and resize transitions, host settings ownership, and
product shutdown. `pcsx2-qt` remains only the diagnostic/oracle frontend and
must not be linked into or instantiated by the product.

## Current implementation

The `avpe` executable in `pcsx2-avpe/` links the `PCSX2` core library and owns
its CPU thread, VM lifecycle, settings, host callbacks, native render surface,
window, and PC input policy. The product launcher invokes that executable
directly. A structural regression rejects PCSX2 GUI sources or libraries in
the product target. The Clang link and offscreen configuration check pass.

The standalone settings owner must explicitly populate `ImGuiManager`'s text
font list from its bundled Roboto resource before GS startup. Without that
step, `AddTextFont()` necessarily returns null, renderer initialization fails,
and the normal launcher exits before it can boot the game. With the font list
initialized and batch mode reserved for the surfaceless control route, a normal
launcher run kept `avpe` alive through GS CRTC setup and multiple game FMVs.
The current isolated-display evidence for visible ownership, fullscreen, and
title keyboard delivery is recorded under S020 in `docs/project-state.md`.

## Resolution

`avpe` is the whole product, in every release since 0.1.0. Its window's lifecycle, sizes, full screen, focus and mouse were seen in it: issues 0064, 0065, 0069 and 0070.

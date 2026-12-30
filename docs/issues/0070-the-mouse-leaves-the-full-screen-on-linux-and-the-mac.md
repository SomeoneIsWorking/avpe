---
id: 70
title: The mouse leaves the full screen on Linux and the Mac
status: resolved
symptom: with a second screen beside the game's, the edge towards it does not scroll
state_items: S013, S033
tags: input,linux,mac
created: 2026-12-29
updated: 2026-12-30
---

In 0.5.0 and before. On Windows `HostWindow` kept the mouse on the game's screen while the game fills it (`ClipCursor`). On Linux and the Mac nothing did, so the cursor ran past the edge that
scrolls and onto the other screen. Known from the code.

`MouseHold` holds it now on all systems: while the game fills the screen, has the focus and is played with the mouse. A window, a controller, a lost focus and the setup
screen leave it free. Qt has no call for it (6.11): `setMouseGrabEnabled` gives the window the events and leaves the cursor free.

| system | how | when it is not to be had |
|---|---|---|
| Wayland | `pointer-constraints`, a confined pointer for the window's surface and one for the game's surface in it: KWin looks at the first, by its source; the protocol's text and other compositors go by the one under the cursor | a compositor without the protocol: as before |
| X11 | `XGrabPointer` with `confine_to`, through Qt's own connection and with `owner_events`, so the window gets its mouse events as before | another program has the mouse: it keeps it, and the game asks again each tick |
| Mac | the cursor is put back at the edge with `CGWarpMouseCursorPosition`, up to 16 ms after it left, and the game hears that it is there | no public call keeps it in; `NSWindow.mouseConfinementRect`, which SDL uses, is in no public header |
| Windows | `ClipCursor`, as before | |

Seen on 2026-12-30 in a hidden KWin 6.8.4 with two screens, the real game started in full screen, by the program's log and its Wayland messages:

- X11 (Xwayland in that KWin): the server gave the grab at the start, it was let go in a window, taken in full screen again, let go when another window took the focus,
  and taken again after it.
- Wayland: the constraints were asked for and dropped at the same moments, and KWin took them without an error.

Not checked:

- Wayland: that KWin turns the constraint on. It does so once the cursor is over the game, and no cursor ever comes into a hidden screen, as nothing here moves one.
  The log says "the compositor keeps the mouse on the game's screen" when it does.
- With a hand on the mouse: nowhere, so neither the cursor stopping at the edge nor the scrolling there nor the clicks under the X11 grab. No compositor but KWin was tried.
- The Mac: only built, never tried. Windows: the same calls in another file, compiled and not run since.

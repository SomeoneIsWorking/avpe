---
id: 70
title: The mouse leaves the full screen on Linux and the Mac
status: open
symptom: with a second screen beside the game's, the edge towards it does not scroll
state_items: S013, S033
tags: input,linux,mac
created: 2026-12-29
updated: 2026-12-29
---

On Windows `HostWindow` keeps the mouse on the game's screen while the game fills it (`ClipCursor`). On Linux and the Mac nothing does, so the cursor runs past the edge that
scrolls and onto the other screen. Known from the code; no computer with two screens was tried.

Qt has no call for it: `setMouseGrabEnabled` gives the window the events and leaves the cursor free. What there is: on X11 `XGrabPointer` with `confine_to`, on Wayland the
`pointer-constraints` protocol's confined pointer, on the Mac putting the cursor back with `CGWarpMouseCursorPosition`. Each has to let go with the focus, in a window, and
with a controller, as on Windows.

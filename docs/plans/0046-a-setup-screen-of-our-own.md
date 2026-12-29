---
id: 46
title: A setup screen of our own
status: done
created: 2026-12-26
---

The screen that asks for the disc had the shared `setup-ui`'s plain look. The user wants one made for this game, in the manner of the faction
frames (plan 0043).

## The design

- A game disc whose thirds are made by the Marines (plates, lamps), the Aliens (spine, ribs) and the Predators (blades, burning signs), over a
  land with a colony, a hive and a ring of blades. All of it ours, as vectors; nothing from the game's files, logos or the films.
- The disc shows the state: gold while it asks, red for a file that won't work, dark when the disc is no longer where it was, white with light
  round it when the game starts.
- Headings and buttons in Chakra Petch (SIL Open Font License, `ChakraPetch-license` beside it and in `ThirdPartyLicenses.html`), text in Roboto.
- Sizes follow the window's height; small and upright windows have rules of their own in `setup.rcss`. A long column scrolls.

## Built

- `tools/draw_setup_screen.py` draws the pictures into `bin/resources/avpe/setup/`, `setup.rml` and `setup.rcss` lie beside them.
- `SetupLook` reads them, puts in the disc's numbers of `GameIdentity` and rasterizes the pictures side by side for the screen's height. On a
  ROG Ally that takes 0.11 s for 800 lines, 0.16 s for 1080 and 0.28 s for 2160; reading the PNG files again takes about 0.05 s. So no
  finished pictures are packed (they would be 4 MB).
- `SetupScreen` hands it to `setup-ui` as the title's design, in a window of 1280x720 that can be made larger. Without the files the plain look is
  shown. `DiscRefusal` says which kind a refusal is, and each has its heading: "This file won't work", "Your disc isn't there" (dark disc), "This
  copy isn't whole", "The game didn't start". The last opens the screen a second time in the same process.
- Seen in pictures made with `setup-ui` at `3406342`: every state at 1920x1080 and 1280x800, and 3440x1440, 2560x1080, 3840x2160, 960x540,
  1024x768, 800x600, 640x480, 800x1280 and a phone's two ways; hover, press and focus; the list of files.
- Seen in the real window on Linux and in the Windows build under Wine: the first view, a refused file, the file window, the game starting; on
  Linux also the other three refusals. A hosted Mac showed the first view. On a ROG Ally the window opens after 0.31 s instead of 0.20 s.
- "Starting the game" stays from the click to the game's first film: `SetupScreen` hands over its last picture, and the game's window opens in the
  setup window's place with that picture in it. A start with the kept disc draws the same picture for its own window. `StartScene` has the rest.
- On Windows the window stays hidden until its first picture (`setup-ui` at `38dcec3`), so that it is not white before. The Windows build filmed once
  under Wine at 60 a second (2026-12-30): the empty desktop at 3.09 and 3.59 s, then at 4.00 s the whole screen, and nothing else after; no white
  picture. The version before was not filmed beside it, and a real Windows not seen.
- `setup-ui`'s own list of files now goes up from a drive's root to "Drives". In this look it reads well (a picture at 1280x720). The port itself
  opens the system's file window or Qt's, never this list.

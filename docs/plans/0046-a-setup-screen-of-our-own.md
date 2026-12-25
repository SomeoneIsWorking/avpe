---
id: 46
title: A setup screen of our own
status: in-progress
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
- Seen in pictures made with `setup-ui` at `3406342`: every state at 1920x1080 and 1280x800, and 3440x1440, 2560x1080, 3840x2160, 960x540,
  1024x768, 800x600, 640x480, 800x1280 and a phone's two ways; hover, press and focus; the list of files.

## Left

- `3rdparty/setup-ui` to `3406342` or later, and `SetupScreen` to hand `SetupLook` over as `ViewOptions::design`:
  - `font_path` Roboto, `bold_font_path` Chakra Petch; pictures as `design.files`; the height of the screen the window opens on.
  - `title` "Choose your game disc", `message` "Pick a copy of the USA disc, or drop it here.", `browse_label` "Choose file", `footer`
    "The disc stays on this computer.", `refused_title` "This file won’t work", `accepted_title` "Starting the game", `accepted_message`
    "This disc works. Have fun!", `details_label` "Show file details", `details_hide_label` "Hide file details". `hint` must not be empty,
    or the switch for the details is hidden; the details themselves are the document's.
  - A disc that is gone: `session.refuse(reason, {"Your disc isn’t there", "moved"})`.
  - Without a look the built-in one is shown.
- A real window with mouse, keys and a pad, on Linux, Windows and the Mac.

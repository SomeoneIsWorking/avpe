---
id: 61
title: The console ROM's own screen comes up for a file that is not the disc
status: resolved
symptom: a file dropped on the program's icon that is no game disc brings a black screen with "OpenPS2BIOS Version 0.8, This disc could not be read."
state_items: S027, S032
tags: setup,disc,rom
created: 2026-12-26
updated: 2026-12-26
---

Two ways led there:

- **A path without an option**, which is how a dropped file comes, was started as it was. The way was meant for tests.
- **The disc kept from the last time** was only looked for, not looked at. One replaced or damaged since was started too.

With no program to start, the console ROM shows its own screen, and that went to the window.

Now:

- Both are judged like a disc chosen on the setup screen, and a refusal opens that screen with the reason. A file dropped on the icon that is not the
  disc is refused too, not passed over for the kept one. The look takes 39 ms on the ROG Ally with a .chd.
- A copy that broke off is refused as well: the disc says how long it is. Damage in the middle of a file is not found, that would mean reading it all.
- `--unjudged-game=` starts any file, for tests. `-slowboot` and `-fastboot` are gone: the first went through the ROM's own screen.
- The picture stays black until the game's own program runs (`RomCover`). When the ROM comes to its own screen, the start ends and the setup screen
  says that the file could not be started. A disc chosen there starts in the same process; PCSX2 stopped itself at such a second start, as it put
  its handler for memory faults in twice.

A start with the disc never came to the ROM's own screen: the game's program is started in its place, and the ROM draws nowhere else. Its first look at
the drive would be in the log.

The checks of the Windows and Mac packages without the game start an empty disc with `--unjudged-game=` and look in the log for what the ROM says of
it. The Mac script and the Windows script were changed with this and have not run since.

---
id: 29
title: Saves as ordinary files instead of a memory card
status: done
created: 2026-12-23
---

A PC game keeps its saves in a folder. The game's own profile and save menus stay; the emulated memory card under them goes.

## What the player gets

- `saves/<profile>/` in AVPE's data folder, with the files the game always wrote. A profile can be copied, backed up or
  deleted by hand.
- No card to insert, format or run out of room on, and no waiting for one.
- Saves made with an earlier version, on its memory card, come over at the first start. The card is left as it is.
- `avpe import-saves --memory-card <card>` adds the profiles of any PS2 card image and leaves those already there alone.
- The date on a save is the PC's.

## How

1. The game's calls to the memory card library are answered from the folder (`NativeSaveCalls`, `NativeSaveFolder`). Done.
2. Import (`NativeSaveImport`). Done.
3. The two searches that took ten seconds of each mission save (`NativeSaveSearch`). Done; since 2026-12-25 the PC writes the whole mission itself (`MissionSave`, issue 0045).
4. Seen in the product: create, save, overwrite, load in a mission and after a restart, the save at a mission's end (the next
   mission and the medal are there after a restart).
   The PS2 game has no way to delete a profile or a save (the screens for it are unused data on the disc); a player deletes the folder.

The control test (`tools/run_control_test.py`, the `pcsx2-qt` build) still runs on a card image; only the product has the
folder.

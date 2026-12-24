---
id: 45
title: The picture stands still for a moment at a save
status: open
symptom: at an autosave or a quick save the picture stops, half a second at the session's first save and under a tenth after it
state_items: S034
tags: saves,frame-rate
created: 2026-12-24
updated: 2026-12-24
---

The game writes the whole mission in one frame: it goes through every object and field and packs the result.

Measured on the Ally: the third save of a mission took under 45 ms, the second 100 ms, the first 250 and 315 ms in two frames.

## Done

- The search for repeats and for object identities run on the PC (`AVPE::NativeSaveSearch`), now without copying the game's memory.
- `GObject::SavePointer` went through every object of the mission for each pointer; the object's parents and their children answer that.
- `GObject::Save` wrote each field's name into a text that nothing reads (`sprintf`, a fifth of the time). It no longer does.

## Open

What the first save does beyond the later ones: the translation of code that never ran before is the first suspect, not measured yet.

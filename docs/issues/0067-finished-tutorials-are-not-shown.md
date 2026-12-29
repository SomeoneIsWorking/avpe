---
id: 67
title: Finished tutorials are not shown
status: resolved
symptom: nothing in the profile or the Tutorials menu tells which tutorials were finished
state_items: S013
tags: tutorial,profile
created: 2026-12-29
updated: 2026-12-29
---

From the same report as issue 0062: progress in the tutorials is not kept in the profile.

The original keeps none (decomp `docs/notes/saves.md`): the five tutorials share one bit of the profile, set from the start, and every tutorial can always be chosen. Next Level leads from one to
the next.

**Added.** `TutorialsDone` notes a won tutorial in bits 27 to 31 of the word for the missions won with all goals, and the Tutorials menu has a tick at each finished one. The original has three uses of
that word, all with the bits of its missions only: the end screen adds the mission's bit, the campaign menu and `CampaignComplete` ask for missions'. So it neither changes nor reads the five, an old
profile loads as it is, and one with them works in the original.

Seen in the game: the first tutorial won, its bit in the saved profile, the tick at Basic Tutorial. The screen after a tutorial has the played one at Replay, which gets no tick.

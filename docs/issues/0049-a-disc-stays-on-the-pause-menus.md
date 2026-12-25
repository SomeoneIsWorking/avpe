---
id: 49
title: A grey disc stays on the pause menus after Pause Time
status: resolved
symptom: after the mouse moved in Pause Time, a small grey disc stood on every pause menu until the mission went on
state_items: S024
tags: input,menus
created: 2026-12-25
updated: 2026-12-25
---

The disc is the mission's own pointer (`GAvPPointer`), which shows itself as soon as it is moved. Pause Time has nothing to choose, so no menu
took the mouse and its moves went to the mission. `NativeInput` now leaves the pointer alone while the mission is paused, as it did in an intro.

Seen on 2026-12-25: Pause Time left by Esc and by a click, then Options and the pause menu, with no disc on any of them.

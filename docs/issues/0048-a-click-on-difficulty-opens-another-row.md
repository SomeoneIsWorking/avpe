---
id: 48
title: A click on "Difficulty" opens another row
status: resolved
symptom: in Options a click on Difficulty opened Audio, or Controls after a visit there, and the difficulty stayed as it was
state_items: S031
tags: input,menus
created: 2026-12-25
updated: 2026-12-25
---

First seen as "Controls stays on the screen after Esc and a click on Difficulty". Esc and the time between the two had no part in it: with
0 to 2 seconds between them Controls opened every time, and without a visit to Controls the same click opened Audio, the row that had
the focus.

Difficulty is a button with several states, and "Difficulty: Medium" is one of them, a child of the button with a picture of its own. The
pointer found the child as the smaller target and gave it the focus. The menu hears nothing of that, so it kept the row before and the click
acted on that one. A state now stands for its button (`NativeMenuItems::ReadSelectableItems`). The keyboard and a controller never had
the fault.

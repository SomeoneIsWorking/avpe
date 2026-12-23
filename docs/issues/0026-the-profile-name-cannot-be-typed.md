---
id: 26
title: The profile name cannot be typed
status: resolved
symptom: New Profile offers "Extinction 1" and nothing else
state_items: S016,S031
tags: profile,menus,keyboard
created: 2026-12-23
updated: 2026-12-23
---

The PS2 game makes the name itself and has no screen for typing one. Its name is a plain buffer
(`ProfileName__15GNewProfileMenu`) that "Create Profile" reads, so the name is now typed there, on the game's own screen
(`NativeProfileName`): the first letter replaces the made-up name, Backspace takes one back, an empty name keeps the made-up
one. Up to 16 letters, digits, spaces and `-.'!`; accents are dropped, as the game's font has none. The game itself refuses a
name that exists.

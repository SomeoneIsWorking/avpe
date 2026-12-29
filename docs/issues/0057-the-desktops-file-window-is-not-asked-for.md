---
id: 57
title: On a desktop that names a Qt theme, the package asks with Qt's own file window
status: resolved
symptom: with QT_QPA_PLATFORMTHEME set, as by users of qt6ct, "Choose file" opens Qt's plain window and not the desktop's
state_items: S032
tags: setup,linux,controller
created: 2026-12-25
updated: 2026-12-25
---

The desktop's file window comes through its portal, by a Qt theme that the package holds. The program named that theme only where the variable was
empty. Another name, `kde` or `qt6ct`, found no such theme in the package, and Qt showed its own window. Now it always names the portal's.

- **No portal, or one without a file window:** Qt's own window, as before.
- **A portal that refuses to open one:** nothing happened at the press of "Choose file", as Qt says it as if the player had closed the window. A window
  "closed" within 0.4 s is now taken for that, and Qt's own opens.
- **Hidden runs:** `AVPE_OWN_FILE_WINDOW` keeps the program to Qt's window on every system. `tools/play_product.py` sets it and gives the program no bus.

## With a controller alone

A opens the system's window. While it is open the setup window hears nothing of the controller, so B there does not close the game. After it was
closed without a choice, or a wrong file was refused, A opens it again and B ends. The right disc starts the game by itself.

What the system's window does with a controller is the system's matter. Qt's own window does nothing with it: where there is no portal, a keyboard or mouse is needed.

**`setup_ui::SystemDialog`** (SDL's dialogs) would bring nothing: it asks the same portal and the same windows of Windows and macOS, and without a portal
it needs the program zenity, where Qt has a window of its own.

Seen in the packaged program with a stand-in for the portal (`play_product.py --portal`, last in 855352c, as it needed a press of the button): a choice, none, a wrong file, a refusal, no file window; the
variable set to `kde` and `qt6ct`. The program was a new build in the folder of an earlier package. Not seen: a real desktop's window.

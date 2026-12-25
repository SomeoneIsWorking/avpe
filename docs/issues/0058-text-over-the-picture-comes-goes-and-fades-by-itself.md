---
id: 58
title: Text over the picture comes, goes and fades by itself
status: fixed
symptom: the briefing's text vanishes while the mission loads, "Press START" lies over the LOADING sign, and as a mission starts the bar or its figures, a bare "%d" and the old briefing stand bright on a black screen
state_items: S029, S031
tags: ui,text
created: 2026-12-25
updated: 2026-12-25
---

All of it was ours, in both layouts and in every build. With the game's own letters none of it is seen.

The game has two pictures ([rendering notes](../../thirdparty/avpe-decomp/docs/notes/rendering.md), "Two pictures, and what lies over them"). While it draws
one it shows the other. The port took text, panels and prompts out of the frame being drawn and showed them at once:

- **A frame early.** "Press START" came while the LOADING sign was still shown, and our own bar while the briefing was.
- **Gone while the mission loads.** The sign is drawn over a picture that stays as it is. A frame with nothing but the sign has no text, so ours was
  taken away.
- **Bright on black.** The game's fades lie over its picture, and ours was drawn after them. The "%d" is a counter that is not filled yet: the
  original draws it too, under a black fade.

`OverPicture` now keeps what is drawn over a picture with that picture, through frames drawn over it, and lays the game's fades over it: the one
over the whole picture and the one of the top layer. Our bar and pages fade with it. The messages of quick save and our own sign for a load do not.

Compared frame by frame at the start of Marine 2, as the mission loads and as it begins, with the controller layout, the PC layout and the game's own
letters: text, sign and prompt come and go in the same frames. The briefing's picture stands for two frames without its text in all three. In the
program: menus, a load, F5, F9 and the pause menu.

Not seen in play: the message of a missing controller and the one of a load that failed, which are drawn over a picture too, and a fade of a layer
below the top one (the Predators' end), which still leaves our text bright.

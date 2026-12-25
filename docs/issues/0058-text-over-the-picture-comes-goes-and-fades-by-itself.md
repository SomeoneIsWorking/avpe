---
id: 58
title: Text over the picture comes, goes and fades by itself
status: resolved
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

`OverPicture` now keeps what is drawn over a picture with that picture, through frames drawn over it, and lays over each text, panel and prompt what
the game lays over the layer it was drawn in: the fade over the whole picture, a layer's own colour, and the ground of each layer above. Our bar and
pages are in the top layer, where the mission's own figures are. The messages of quick save and our own sign for a load do not fade.

Compared frame by frame at the start of Marine 2, as the mission loads and as it begins, with the controller layout, the PC layout and the game's own
letters: text, sign and prompt come and go in the same frames. The briefing's picture stands for two frames without its text in all three. In the
program: menus, a load, F5, F9 and the pause menu.

## The rarer cases

- **The white flash as a frenzied Predator blows itself up** (`GPredatorEnderFadeOut`, a mission's and no ending's) lies over layer 0 only. "Battle in
  Progress!" goes with it; the figures, the map and our bar stay. Our text gives way to a colour by becoming transparent, so its dark edge does not
  turn white first; it is the same where the flash is full.
- **"Error Loading Level"**, which a broken save brings, and **the message of a missing controller**, which our pad never lets come, are drawn alone on a
  black ground. Nothing of ours is left there. Over a mission in the controller layout both were torn apart in the middle, the game's own letters
  too: `NativeWideView` took their halves for parts of the HUD. It leaves a picture that is drawn over another as it is.
- **Films** come only before the title: three logos and the intro. They have no subtitles, and nothing of ours is over them. A campaign starts and
  ends without one ([issue 0040](0040-missions-after-the-first.md)).

The flash, the broken save and the pulled controller were brought about in a test build, and compared with the game's own letters.

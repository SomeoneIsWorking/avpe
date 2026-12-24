---
id: 44
title: "Better pictures: textures, light, mist"
status: in-progress
created: 2026-12-24
---

The user, 2026-12-24, with a close-up of a vent in Alien 1: "this looks really low quality, I wonder if visuals can be improved somehow like
better lighting".

Seen in the game: the vent's texture is 128x128 and covers about 800 pixels; most others are 256x256 or less. Its light is one
colour a corner. The mist is flat sheets that cut the ground in hard lines. Texture filtering and edge smoothing are off by default.
A first try with four times larger textures, made from the game's own and put in through the core's replacement loader, shows clearly more
detail; its faults are a noisy ground, faint seams on the vent, and that it treats all
textures alike.

1. **Defaults:** texture filtering 16x and edge smoothing on, unless the cost on a weak device says no. Look at the white outlines on the
   menu's trees at 8 times the PS2's resolution.
2. **Textures:** made on the player's computer from their disc, once, kept beside the settings; nothing of the game is shipped. Ground,
   rock, plants, skin and metal each their own way; pictures with letters or panels left to plan 0043. Atlases without bleeding, tiles
   without seams.
3. **Light:** in every pixel instead of at the corners, with relief from the texture; soft shade where things meet (from the depth
   picture); shadows under units; glow of lava, flares and shots; more range between dark and bright. The mood of each mission stays,
   and what the game hides in the dark stays hidden.
4. **Mist** fades where it meets the ground.

Each is a row in PC Settings that can be switched off, with the original look as one choice for all. Measured on this PC and the Ally: 60 must
hold in the big fight. Shown by pictures of the same places before and after, all three factions.

## Design

How a frame is drawn is in the decomp's `docs/notes/rendering.md`. What follows from it: the depth picture holds solid things only, fog of
war and light are the corners' colours, multiplied on the texture, and the order is always ground, blob shadows, plants, units, mist and
glow, then everything flat.

- **What is hidden stays hidden:** relief and shade multiply what is drawn, so black stays black. Glow adds only light that is already
  in the picture.
- **Only the world is touched:** a draw in perspective that is tested against the depth. Letters, panels and icons are neither.
- **Textures:** Real-ESRGAN's small network ("general x4v3", BSD-3, 2.4 MB, shipped with the program) in the program's own code on the
  processor, on one to three threads of lowest priority. No graphics card has to be able to do it and no frame waits for it. The result is
  held to the original's colours, so a texture never changes its tone: all coarse differences and half of the fine ones are put back. Tiles are
  made with what lies across their edge, colour is spread under clear parts, the smaller levels keep a leaf's cover. Kept as BC7 beside the
  settings, so a texture is made once. Until it is ready the game's own is shown.
- **Light and mist** read the depth picture inside the core's Vulkan drawing, and are one pass each, not one per draw.
- **The PS2's look** is one row in PC Settings that sets all the others aside and keeps what they were.

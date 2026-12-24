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
- **Light and mist** read the depth picture inside the core's Vulkan drawing. Shade, shadows and glow are passes over the whole picture;
  relief and the mist's fade are worked out in the draws themselves.
- **The PS2's look** is one row in PC Settings that sets all the others aside and keeps what they were.

## Built

- **Textures.** Four times the size each way. The network draws what has lines and edges. On ground and rock, known by a roughness that is even
  all over the texture, it made brush strokes, so there the texture is enlarged smoothly and gets specks of the finer sizes. A pixel stays
  within the range of the game's texels beside it, else thin lines shine. The rule must read the texture alone: the game draws the same one
  whole and as a blended layer.
- **The network walks down the picture row by row through all its layers at once.** Layer after layer it streamed 21 MB each from memory: on
  the Ally one thread took 13 s a texture and the game fell to 45 to 50 frames. Now it takes about 3.5 s and 60 holds. One thread, two from 24
  processor threads up; it begins when no new texture was asked for in three seconds.
- **Light.** The shade is put on once, after the last solid thing and before the first mist. Shadows fall one way in all missions.
  Glow falls only on what lies around the bright thing. Relief is weak on purpose: at twice the strength leaves and gravel got shiny threads.
- **Cloaked units** cast no shade or shadow: they are drawn after it. While a unit cloaks, its round shadow fades; any strength up to 50
  counts as one, else the shade came before the units and was gone for all of them.
- **Mist** fades over 0.7 m in front of what it meets, thick sheets such as lava over less. It floats 0.8 m and more above flat ground, so
  it is as dense there as before.
- **PC Settings** has a row for each and "Look of the world", which sets them all aside.

## Measured

Being measured alone on the Ally; replays of the big fight at 1080p so far: 2.5 to 3.4 ms of graphics card before, 7 to 9 ms with all on.

## Left

- Light and mist work with Vulkan, which is what the program uses; elsewhere the choices do nothing.
- Cutscenes and the menus' backdrops get only the filtering and smoothing, and finer textures where the backdrop is in perspective.

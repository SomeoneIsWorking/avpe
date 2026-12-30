---
id: 44
title: "Better pictures: textures, light, mist"
status: done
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
  made with what lies across their edge, colour is spread under the clear parts of leaves, the smaller levels keep a leaf's cover. Kept as BC7 beside the
  settings, so a texture is made once. Until it is ready the game's own is shown.
- **Light and mist** read the depth picture inside the core's Vulkan drawing. Shade, shadows and glow are passes over the whole picture;
  relief and the mist's fade are worked out in the draws themselves.
- **The PS2's look** is one row in PC Settings that sets all the others aside and keeps what they were.

## Built

- **Textures.** Four times the size each way. The network draws what has lines and edges. On ground and rock, known by a roughness that is even
  all over the texture, it made brush strokes, so there the texture is enlarged smoothly and gets specks of the finer sizes. A pixel stays
  within the range of the game's texels beside it, else thin lines shine. That rule must read the texture alone: the game draws the same one
  whole and as a blended layer. How it is drawn decides two things, and each use has a file of its own: whether it repeats, and whether it is
  leaves, for only there may the colour under clear parts change ([issue 0051](../issues/0051-finer-textures-smear-the-ground.md)).
- **The network walks down the picture row by row through all its layers at once.** Layer after layer it streamed 21 MB each from memory: on
  the Ally one thread took 13 s a texture and the game fell to 45 to 50 frames. Now it takes about 3.5 s and 60 holds. One thread, two from 24
  processor threads up; it begins when no new texture was asked for in three seconds.
- **Light.** The shade is put on once, after the last solid thing and before the first mist. Shadows fall one way in all missions.
  Glow falls only on what lies around the bright thing.
- **Relief** takes its heights from shapes of the game's own texel size and larger. With the finer grain in it too, ground of many colours
  turned into one even bark. It is weak on purpose: at twice the strength leaves and gravel got shiny threads.
- **Light from bright things.** What shines at the end of the world's drawing and did not before the first mist is flame, blast, shot or
  lava. It becomes 20 by 14 lamps, each with its distance, 0.7 m above what lies behind it, and each lights what is within 8 m. It
  multiplies, so black stays black, and it fades in the outer 8 % of the picture, so nothing jumps as a flame leaves it.
- **Marks on the ground** (round shadows, blood, scorch) are drawn before the units and must not count as the first mist, else a fight has
  no shade on its units. They are laid over the ground's own triangles and so reach past their picture's edge; mist, smoke and flames are
  squares that show the whole of theirs. Their strength does not tell them apart.
- **Cloaked units** cast no shade or shadow: they are drawn after it.
- **Mist** fades over 0.7 m in front of what it meets, thick sheets such as lava over less. It floats 0.8 m and more above flat ground, so
  it is as dense there as before.
  Its distance comes from its depth, as that of the ground does; the corners' Q is often the one of the corner before
  ([issue 0054](../issues/0054-pale-lines-where-mist-crosses-a-slope.md)).
- **Water** is no mist: ponds are dark, flat sheets whose edge is the shore, falls are white and thick. Neither fades, and what is white gives
  little light ([issue 0052](../issues/0052-water-with-light-and-soft-mist.md)).
- **Leaves have edges one pixel wide.** The game tests a leaf's opacity against half and lets everything above it stand in the way of what
  is drawn behind it later. In between lies a whole texel, mixed with the sky: a white outline at 8 times the PS2's resolution. The shader
  narrows it to a pixel about the same half, so a leaf keeps its shape. Raising the game's test instead made flowers smaller and grass ragged.
- **Plants and stones are as light as the ground below them,** corner by corner. The game gives a whole group of bushes the light of one place, so
  bushes were black on lit ground ([issue 0056](../issues/0056-bushes-are-black-on-lit-ground.md)). Works with every renderer.
- **Frames go first.** When most of the turns of one second are late and the graphics card works over 80 % of the time, the light goes; if
  the next second is late too, the mist; only then does the game draw fewer frames. When the card has time the processor is what is slow,
  and the frames step down at once as before. Frames come back first, after 20, 80, then 320 s; a look comes back after the same rests and
  only when the card works under 60 % of the time. Each fades in a third of a second. The player's own choice is not touched.
- **Making textures rests** while the game loads and for five seconds after, for two seconds after each late turn, and while the card is over 90 % busy, in the middle of a texture too.
  Finished ones are not put on the card then either.
- **PC Settings** has a row for each and "Look of the world", which sets them all aside.

## Measured

On the Ally at 1080p, alone, a replay of the camera going over the big fight, in ms of the graphics card for a frame:

| The PS2's look | Smooth only | Textures only | Mist only | Light and mist | All |
|---|---|---|---|---|---|
| 2.6 | 3.1 | 2.6 | 2.8 | 6.7 | 8.6 |

Of the light, relief is 2.0, shade and shadows 1.2, glow and range 1.0, light from bright things 0.3. A frame has 16.7. The Ally's card
stays at 800 MHz while the processor is busy.

The game itself on the Ally at 1080p, alone, all on, from the first seconds of the big fight's save: with no texture made yet, three
runs, 59.4 to 60.1 frames a second, one or two of about 660 frames later than 25 ms, no look left out; with the textures kept, 59.8 and
60.0. Before, making textures during the load used up the chip's power, and some fights then began at 20 to 30.

At 4K on the Ally, alone, scenes replayed at six times the PS2's resolution, two rounds, in ms of the graphics card for a frame, finer textures in all:

| | Smooth only | and mist | and light | All |
|---|---|---|---|---|
| Mist all over the ground (Alien 7) | 14.9 | 16.0 | 32.9 | 33.6 |
| Flames (Alien 2) | 16.0 | 18.7 | 39.1 | 40.3 |
| The big fight, flames | 15.4 | 17.8 | 30.7 | 32.3 |
| Thin mist (Predator 3) | 11.4 | 12.2 | 28.8 | 29.2 |

So mist costs 1 to 3 ms at most and light 15 to 23. A frame has 16.7: light has no place at 4K on such a chip, and the game leaves it out there
by itself; in a fight with flames mist too. The card stayed at 800 MHz in all of these. A desktop card at 4K is not measured.

The Windows program under Wine: with Vulkan all of it is drawn, lava's light too; with Direct3D 11 the finer textures, and no light or mist.

## Done, and its limits

All four parts are in the releases.

- Light and mist work with Vulkan, which is what the program takes first (on Windows only since issue 0064). With Direct3D their rows are dim and say "Needs Vulkan"; the
  player's choice is kept for a start with Vulkan.
- Cutscenes and the menus' backdrops get only the filtering and smoothing, and finer textures where the backdrop is in perspective.

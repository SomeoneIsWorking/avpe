---
id: 51
title: Finer textures put smeared wedges and a straight seam on the ground
status: resolved
symptom: at the start of Alien 2 the ground had flat, smeared wedges and a vertical seam, only with "Finer textures" on
state_items: S035
tags: graphics,textures
created: 2026-12-25
updated: 2026-12-25
---

The game lays its ground in layers. The first is drawn with blending off, whole, and with the same textures as the soft patches over it:
27 to 44 % of such a texture is clear. In a replay of Alien 2 these are the draws 4 to 23.

Making a texture filled the colour under its clear parts with what lies beside them, for all textures that are mostly either solid or
clear. That is right for leaves only. On the ground it showed: streaks where the patch ends, and the edge of the ground's square as a seam.

What a texture holds does not tell how it is drawn, so the draw decides now (`AVPE::TextureUse`): the colour is filled in only for draws
with the test the game uses for leaves. The use is part of the texture's name, in the folder and in the texture cache, because the game uses one
texture in several ways. That also holds for whether it repeats, which before was taken from the draw that came first. The folder has a new number;
the program deletes those of other versions.

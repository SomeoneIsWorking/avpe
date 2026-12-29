---
id: 64
title: On Windows the program does not take Vulkan by itself
status: investigating
symptom: the settings page says that light and soft mist need Vulkan, which the driver lacks, on a Radeon RX 7800 XT
state_items: S033
tags: graphics,windows,vulkan
created: 2026-12-29
updated: 2026-12-29
---

A player's report of 0.4.1 (Windows 11, RX 7800 XT), passed on 2026-12-29: Vulkan is not recognised.

The core's automatic choice on Windows takes Direct3D 12 for every AMD and NVIDIA card of feature level 12.0 and asks for no Vulkan
(`D3D::GetPreferredRenderer`). Light and soft mist need Vulkan, so their rows then said that the driver lacks it, which nobody had looked at. Under Wine
Direct3D 12 does not start and Vulkan came next, so our own runs never showed it.

**Now.** Windows takes Vulkan first (`GSUtil::GetPreferredRenderer`), as the other systems do: not where the driver has none, has only a software one, or the card is Intel's, where the core
refuses it. A graphics card goes before the processor's own graphics, since the first of the list is used. Where Vulkan does not start, the program goes on to
Direct3D 11 by itself and keeps that. Settings kept by 0.4.1 are asked once again (`VulkanFirst` in the settings), so whoever has it gets Vulkan with the next start.

The log file, `PCSX2/logs/emulog.txt` in the player's data folder, says which one was tried, why it was refused or did not start, and with which one the pictures are drawn. The rows in PC Settings
say that Vulkan is not in use and point to it.

Compiled for Windows; not run on a Windows PC with such a card.

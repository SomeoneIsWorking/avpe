---
id: 64
title: On Windows the program does not take Vulkan by itself
status: resolved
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
refuses it. A graphics card goes before the processor's own graphics, since the first of the list is used. Without Vulkan the core chooses Direct3D 12 or 11 by the card. Where
what was chosen does not start, the program goes on by itself, Direct3D 11 last, and keeps the one that did start. Settings kept by 0.4.1 are asked once again (`VulkanFirst` in the settings), so whoever has it gets Vulkan with the next start.

The log file, `PCSX2/logs/emulog.txt` in the player's data folder, says which one was tried, why it was refused or did not start, and with which one the pictures are drawn. The rows in PC Settings
say that Vulkan is not in use and point to it.

**Seen** with the Windows package under Wine, on a Radeon RX 6700 XT, with settings that said Direct3D 11 as 0.4.1 keeps them:

- the log says "GS: Vulkan chosen by itself" and "The pictures are drawn with Vulkan"; a Marine fight has its light and mist, and PC Settings says On for both
- the same with Vulkan taken away from the program: "VK: The Vulkan library does not load", Direct3D 12 chosen and "Failed to create device", then "The pictures are drawn
  with Direct3D 11, which is kept", with nobody doing anything; PC Settings says "Needs Vulkan" for light and mist. The models are missing there and the title is scrambled, which is
  Wine's shader compiler (plan 0039), so this run says nothing about how Direct3D looks

Not run on a Windows PC, nor with the reporter's card. Should Vulkan be missing there still, the log file has the reason.

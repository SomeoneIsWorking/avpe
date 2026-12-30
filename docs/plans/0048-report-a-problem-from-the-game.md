---
id: 48
title: Report a problem from the game
status: done
created: 2026-12-29
---

The player reports a problem without leaving the game, with the last 12 seconds and the log. Built, and in 0.6.0. With its finished packages
a report was saved on Linux, on Windows under Wine and on an M2, and none held the user's name or home folder outside the words typed. Not watched: that no connection
is opened meanwhile, which rests on the code having none. Fantastic Quest 0.4.0 has it (its plan 0304) and is the
example: F8, the game stands still, the form plays the recording, the report is a folder beside the saves.

## What the player sees

- **F8** at any time, or the last row of **PC Settings**, "Report a problem", which a controller reaches too. F8 is free, but a player may have put an order on it: then
  the order keeps it and the row remains.
- The game pauses. The form shows the picture and plays the recording, silent, takes the words, and lets the recording be left out. It names what goes in: words,
  picture, recording, log, and facts (version, system, graphics card, settings, level). No save and no memory state, which hold parts of the game.
- **Save** writes `bug-reports/<id>/` in the player's data folder. Then "Open the folder" and "Back to the game".
- **Nothing is sent.** The program makes no connection of its own. "Open the report page" in the browser, where the player attaches the files, is bug-report's plan
  0003, on hold until the user says.
- PC Settings also gets "Keep the last seconds", on or off. The recording is in memory only until Save.

## Parts

| part | from |
|---|---|
| ring of JPEG pictures and sound, AVI file | Lucent `clip_recorder.h`, `clip.h` (the fork has `5083d63`, with `lucent/privacy.h` too) |
| folder, `report.json`, README | Lucent `bug_report.h` |
| form with the recording | shared `bug-report`, a submodule of the fork |
| who opens it, facts, pause, commands | new `AVPE/ProblemReport.*` in the fork |

**Pictures.** From the window's own image at the end of a present. The core's `GetCurrent()`, which its video capture takes, lacks the port's bar, menus and text.
`FinishedPicture` already reads that image in Vulkan's and Metal's `EndPresent`, but at full size, waiting for the card, and not with Direct3D. It gets a second way: when
`Recorder::due` says so (12 a second), the card shrinks the image to 288 rows, the copy is fetched some frames later, and a picture that is not ready is skipped.
OpenGL and Direct3D 11 and 12 get no recording, and their reports go without. The window's images must then be
readable in a player's program too (`Allow`).

**Sound.** In `spu2Output`, beside the core's own capture: before volume and stretching, so a muted game still records sound. Mixed to mono at 24 kHz it is 0.6 MB for 12 seconds, of the ring's 4.

**The form's drawing.** `Form` needs an RmlUi context, and the game's window has none: the port's pages are ImGui. The form is drawn by the CPU into a picture, only when
something changes, and shown as `StartScene` shows its own.

**Log.** `emulog.txt` begins anew at each start, so it is this start's. A cleaned copy goes in, at most its first 64 KB and its last 1 MB. The home folder becomes `~` in all its
spellings (`/home/x`, `/Users/x`, `C:\Users\x`, with either slash, Wine's `Z:`), the user's name in any other path `<user>`, and the disc keeps its file name only. The facts too. In 0.6.0 the disc's folder still stood there where the core names it alone
("HLE Host: Set 'host:' root path to"); since 2026-12-30 it is `<folder of the disc>`, also where a link leads to it.

## Missing in the shared parts

1. Lucent: the cleaning of names from a text, for all ports, beside `bug_report.h`.
2. setup-ui: its CPU drawing of an RmlUi document (`soft_canvas`, the renderer over it) is private. It has to be a part others can use, with key and mouse input that does
   not come from SDL.
3. bug-report: a line in the form for what else goes in, and a page after Save.

## Licences

The fork is GPL-3.0 or later; Lucent, setup-ui, bug-report and RmlUi are MIT and may go into it, with their notices in `ThirdPartyLicenses.html`. Never the other way: all that is written after
PCSX2's code (`GSCapture`, the devices) stays in the fork, and the three missing parts are written anew in their MIT repositories. Code from elsewhere goes into the fork only
if its licence clearly allows GPL-3.0.

## Cost

Known from Fantastic Quest on a ROG Ally: 5 million instructions a frame, and 19 million for each picture packed, on a thread of its own. Here to be measured on the
maintainer's PC, as the disc never goes to the Ally: in the big fight's quick save (`GameRun`, which plays the same fight each time), recording on against off, one run each,
with the `perf-units` tools: instructions by thread, the graphics card's ms a frame and its clock, frames later than 25 ms.
Aim: no more late frames, under 0.2 ms of the card, no wait on the GS thread. If it misses: 8 pictures a second, then off by default on such a device.

**Measured 2026-12-30: the aim is met**, on a Radeon RX 6700 XT at three times the PS2's resolution in 1920x1080, 1800 frames of the fight, one run off and one on.

| | off | on |
|---|---|---|
| frames later than 25 ms | 2, both in the first second | 2, both in the first second |
| the card for one small picture, by its own timestamps | - | 0.10 ms, at most 0.12 (12 a second) |
| GS thread, million instructions a frame | 10.9 | 11.0 |
| the game's thread | 45.2 | 45.3 |
| a thread of its own | - | 2.6; 12.8 for each picture packed |

The card's clock could be read but not held still, and it moved between 500 and 1945 MHz. So its time for whole frames (6.0 ms off, 6.9 on, the same in the last ten
seconds) says nothing about the recorder; the timestamps around its own passes do. No wait: a picture is fetched only once its fence has passed, one at a time.

The clip of the real program (big fight, 1280x720): 144 pictures of 512x288 and 12 seconds of sound in 2.3 MB, with the port's bar in it. Against a film of the same moments
the sound comes 0.12 s earlier in the clip, always the same, also over a load: the program's own sound buffer is not in it.

## Seen in the program (2026-12-30)

By commands, with Vulkan. In Marine 1 on Linux: open, write, save and close, and the army then walked where it was sent; letters that are orders, typed into the form through the
window's keys, stood in the words and gave none; open and cancel left no folder; with "Keep the last seconds" off the form shows no recording and the report has none. The
form, the saved page and PC Settings at 1280x800, 1920x1080 and 3840x2160. The Windows package under Wine, for a user with a Polish letter in the name: one saved report,
which had no log at first, as Windows does not let a file be read that way while the program writes it. The reports of both held neither the user's name (but where the player
wrote it) nor the home folder. The big fight with the recorder on: 2 of 1800 frames late, in the first second, as without it.

Not seen: the key F8 itself and a real controller, as no tool here presses either; "Open the folder"; the form on a Mac, where it was only built.

## Steps

Checks use the control channel's commands and wait for `state` (plan 0047): new `report do=open|write|leave-out|save|cancel|close`, and in `state`
the form's stage, the seconds kept and the folder saved. No button presses, no walk through a level.

| step | checked by |
|---|---|
| 1. Done. The three shared parts, each in its repository | their own tests; for names: a log with each spelling has none left |
| 2. Done. New pins; recorder with picture and sound, Vulkan first | `level`, wait for 12 kept seconds, write the clip: the port's bar is in it, sound and picture agree |
| 3. Done. Cost, on this PC | as above; decides whether the rest goes on as planned |
| 4. Dropped. Metal, Direct3D 11 and 12: few players have them, as Windows and the Mac use Vulkan first. Their report goes without a recording, and so does OpenGL's | - |
| 5. Done. `ProblemReport`, the form, F8 and the row | `report` commands to a saved folder; the inbox tool reads it; the game goes on; pictures of the form at 1280x800 and 4K. Letters typed there by the control channel stand in the words and give no orders |
| 6. Done, on a Mac not seen. The log | the saved report of a real start on each system, searched for the user's and the computer's name |
| 7. Packages | one report from each finished package; no connection opened meanwhile |

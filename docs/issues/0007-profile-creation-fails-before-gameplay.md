---
id: 7
title: Profile creation fails before gameplay
status: resolved
symptom: The windowed product reaches profile creation but cannot create a profile, preventing entry into gameplay
state_items: S013,S014,S016
tags: profile,save,memory-card,playability
created: 2026-08-27
updated: 2026-12-23
---

## Root cause

The profile was created; the player could not leave the screen that said so. "Profile Created! Press ... to
Continue" (as other one-button messages) has no focused item, and the port only activated the focused one, so
Enter did nothing. `NativeMenuInput::FindMenuActivation` now activates such a message's own button, and a
click anywhere does the same. Seen in a new data folder on 2026-12-23: profile created, campaign entered,
the profile there again after a restart.

Before that was known: profile creation is not one card write: the game creates the
profile directory and outer record, then provisions four padded save slots,
`List.ico`, `blart.dat`, and `icon.sys`. The product card contains the generated
`BASLUS-20147F991C326` directory string and `Extinction 1`, so the initial
creation path reached persistent storage and a later stage or subsequent menu
transition may be the failing operation.

## What was tried / dead ends

Static analysis mapped the complete high-level `CProfile` boundary and outer
record. The isolated control runner
now accepts `--memory-card-source`, works only on a copied card, and reports
byte changes. No symptom-only patch has been applied to the legacy memory-card
path because G003 replaces that path with native saves.

### Finding (2026-08-29)

The available ignored source card contains one valid profile record and its
fixed 0x20-byte payload. The observed display name is `Extinction 1` and the
directory is `BASLUS-20147F991C326`. This is a live payload/default
observation, not the deliberately differing pair required to resolve the
unknown fields; the card contains no grounded pair of differing game saves.

### Finding (2026-08-29, runtime owner)

A BIOS-backed pause-menu state exposed the live `CProfile` instance and its
`SetGameData` fields: object `0x003B2620`, payload `0x003D6A40`, size `0x20`,
revision `0x1CD9DEE3`, and four save targets. A direct diagnostic call to
`CProfile::SaveProfile` exceeded the 3,000,000-cycle shuttle budget and was
recovered by loading the known state. This is evidence that the save routine
must be exercised through its normal game path; it is not evidence that the
card write itself failed.

Targeted caller analysis identified the normal save path through
`GSavePacifyMenu::Process` (`0x00202F40`) and the overwrite/end-game variants
at `0x00202640` and `0x002092C0`. The save menu supplies the save name,
description, slot, and species to the `CShell` forwarder, so a direct four-
register diagnostic call cannot reproduce the `CProfile::SaveGame` ABI. The
remaining work is to decode the differing payloads, prove a load round-trip,
and identify the native interception boundary.

### Finding (2026-09-08, first product persistence seam)

The live `CProfile` layout is now a shared validated owner. At the grounded
`CProfile::SaveGame` entry/return PCs, the product captures the fixed 0x20-byte
profile payload and, on a zero result, atomically updates the existing
`avpe-native-save-v1` container under the PCSX2 user-data root. Before the
grounded `CProfile::LoadGame` entry it validates the stored revision, slot count,
payload size, and SHA-256 before restoring the payload to the live guest buffer.
This is a real profile persistence seam, but it does not yet replace the
numbered game-record card writes or establish a card-free path.

An isolated 2026-09-08 normal Save Game probe reached the seam and wrote the
native container under the PCSX2 user-data root. The boundary returned zero and
the stored profile payload matched the live capture byte-for-byte. The working
card still changed, so the run does not claim native slot persistence or card-
free conformance.

### Finding (2026-08-29, two normal game saves)

Two isolated BIOS-backed runs exercised the title's Save Game menu. The first
populated `BASLUS-20147F991C326/0.SAV`; a second run from that copied card
populated `BASLUS-20147F991C326/1.SAV` and returned to the pause/game flow
before clean shutdown. The two 0x7E400-byte save spans share the same outer
compatibility fields but their serialized bodies differ in 154,166 bytes.
This establishes a normal title-owned multi-slot write path and state-dependent
save content. It does not yet identify the decompressed object/class
differences, prove a load round-trip, or isolate the native interception point.

### Finding (2026-08-29, object fields are class-descriptor driven)

The `GObject::Save`/`Load` decompilation at `0x0011DA30`/`0x0011D570` closes
the apparent gap between the 16-byte object header and the opaque body. The
body is emitted by walking each class's descriptor table, not by writing a
self-describing field tag. Scalar kinds `1`–`5` and `8` write descriptor-sized
bytes (rounded to four for short values). Pointer kind `6` writes an 8-byte
field description and a 4-byte saved-object identity; kind `7` writes the
description and one pointer identity; kind `9` writes the description and one
identity per array element, requiring all identities to resolve consistently.
The loader consumes the same descriptor-defined sequence after resolving the
class ID through `FindClassTypeEntry`.

The next save-schema slice is class-specific payload decoding and
field-difference evidence. A generic record decoder or guessed field tags
would not preserve the game's loader contract and is explicitly out of scope.

### Finding (2026-08-29, live class descriptors and extra payloads)

The BIOS-backed paused state exposes the title's class-type database at
`0x003B10B0`: 831 live entries with capacity 832. The bounded descriptor probe
resolved every one of the 67 class IDs present in both retained game saves,
covering 6,304 descriptor fields. It also confirmed the descriptor sentinel is
the first zero field-ID word, even when the sentinel's trailing bytes are
nonzero. The reusable splitter now validates scalar widths and pointer-field
wire descriptions, extracts saved-object identities, and reports the exact
byte boundary before a class-specific `SaveEx` payload.

`SaveAll` emits each root's complete recursive object structure before walking
the saved-object handle array and writing virtual `SaveEx` payloads in that
order. The live parent chains select `GObject` for 47 observed classes,
`GUnit` for 9, `GObjectAI` for 6, `GPlayerManager` for 3, `GDropShip` for 1,
and `GFOWSaver` for 1. The binary also contains grounded serializers for other
classes (`GHiveNode`, `GAlienCarrier`, `GChestBurster`, `GHugger`, `GDropPod`,
and `GAlarm`) that were not selected by these 67 saves. Their payloads are not
descriptor fields: `GObjectAI` has a variable message queue and
`GPlayerManager` has conditional counted state. Bounded readers in
`src/avpe/save_ex.py` plus `src/avpe/save_stream.py` now cover the selected
fixed, bitmap, message-queue, and conditional group layouts. The AI reader
consumes the grounded message-type table, including its dynamic-size fallback;
the player-manager reader uses the saved state word's grounded active
predicate. The typed analyzer parses both retained records completely: 1,262
objects, 189 roots, and the exact top-level terminator in each record. The
selected payload counts are 109 `GUnit`, one `GDropShip`, 107 `GObjectAI`, ten
active `GPlayerManager`, and one `GFOWSaver`, with 1,034 base `GObject`
records. This is wire-boundary evidence only; editable field meanings, load
round-trip, and the native writer remain open.

### Finding (2026-08-31, complete retained-record stream boundaries)

The production typed parser was run with the live 67-class descriptor inventory
and 256-slot message-type inventory against `slot0.bin` and `slot1.bin`. Both
records consumed all 1,262 serialized objects and their delayed SaveEx payloads
through the top-level terminator, with eight zero padding bytes remaining.
The focused parser tests include nested structure, delayed SaveEx ordering, and
unknown-class rejection. The raw records remain ignored user-supplied evidence;
no derived game bytes are tracked.

### Finding (2026-09-08, native container foundation)

The new `src/avpe/native_save_store.py` provides an `avpe-native-save-v1`
container bound to the supported serial/CRC, stores independently validated
profile payload and slots with SHA-256 integrity, and atomically replaces the
host file. Shipping parser-backed tests round-trip the grounded profile plus
two distinct records and reject truncated, corrupt, and incompatible
containers. This advances the host persistence
boundary only; live CProfile interception, profile/settings/autosave ownership,
and memory-card import remain unresolved.

### Finding (2026-09-08, live profile payload at save entry)

The production `NativeGameSaveBoundary` observer now snapshots the admitted
`CProfile::SaveGame` argument and its grounded `+0x18/+0x1c/+0x20/+0x24` fields,
then validates the bounded payload through the capture policy. A repeatable
BIOS-backed Pause → Save run captured object `0x003B2620`, payload
`0x003D6A40`, size `0x20`, revision `0x1CD9DEE3`, four save slots, and the
known 32-byte profile payload. This is the runtime input seam for the future
native bridge; it remains read-only evidence and does not intercept the card
writer or claim native persistence.

### Finding (2026-09-08, existing-card import)

The host importer now reads the PS2 card's superblock, indirect FAT, and
logical directory/file chains with bounded traversal. It validates the exact
AVP:E profile directory and profile record, skips zero-padded save files, and
passes every non-empty numbered slot through the shipping BWJ/object-stream
parser before atomically replacing the native container. The ignored supplied
card produced one valid 0x20-byte profile and no populated slots. This advances
provisioning only; the explicit `avpe import-saves` command now exposes the
validated operation, while live profile/game-slot interception and two distinct
import records remain open.

### Finding (2026-08-29, message type table)

The live `MessageTypeDatabase` at `0x003B10C0` is a fixed 256-slot table whose
entries store creator address, size, and name pointer. The lookup uses only the
message type's low byte. The live probe found 92 registered slots and one
dynamic-size slot (`0x67`, `0xffffffff`); the latter follows `CMessage::GetSize`
by reading the message instance's 16-bit size at offset `+0x0c`. The pure
decoder now resolves fixed sizes, applies that dynamic fallback, and rejects
unregistered types by name rather than silently treating them as fixed records.

### Finding (2026-08-29, BWJ stream)

Ghidra decompilation of `CBWJCompressor` and `GObject::SaveAll` grounded the
save stream parser in `src/avpe/save_format.py`. Both retained records decode
with mode `0x07FF`, shift `5`, and length mask `0x1F`; the decoded fixed prefix
contains `M01/background.tbd`, matching repeated game-time values, an 8 KiB
handle bitmap, and the object stream at decoded offset `0x2028`. Slot 0 and
slot 1 decode to 640,724 and 640,836 bytes and each has 190 occurrences of
`0x7FEA419D` plus 2,335 occurrences of `0xBADF00DE`. These are marker
occurrences, not object counts: `0x7FEA419D` covers top-level objects and the
top-level end record, while `0xBADF00DE` is shared by nested headers and end
markers. The parser now recognizes the grounded 16-byte object headers and
rejects truncated headers or unbalanced marker structure without assigning
gameplay meaning. Both records contain 189 top-level objects, 1,073 nested
objects, 1,262 nested end records, one top-level end record, depth 3, and 67
distinct class IDs with identical histograms. The class IDs remain opaque, and
no editable-field semantics or load round-trip has been claimed.

### Finding (2026-09-05, title profile transition stops before provisioning)

The isolated, surfaceless title-profile control path loaded its existing title
state with a copied formatted card and waited through real post-savestate card
reinsertion. Its first direct activation was correctly rejected: the selected
`LoadMenuKillMe` row has no direct registered activation callback. The phase
now instead uses the established one-shot physical-pad route, admitted only
for the exact live title-menu vtable and focused action; it reported the action
as dispatched through the normal input owner. After that dispatch, the game
published no active menu (all menu, focus, and vtable addresses zero) instead
of the expected `GProfileMenu`, and the copied card remained byte-identical
through shutdown. This falsifies profile storage as the immediate cause for
this state: the ungrounded boundary is the guest transition after
`LoadMenuKillMe` and before profile-menu publication. The windowed-product
symptom remains unresolved; the next discriminator must observe that title
lifecycle transition rather than treating a missing direct callback or a card
write as its cause.

### Finding (2026-09-05, title handoff requires passive runtime observation)

Ghidra confirms that `GPressStartMenu::ItemActivated` at `0x00209F30` handles
the selected item by calling the shared `GMenu::Load` path; it does not directly
construct a profile menu. `GProfileMenu::Create` at `0x002075F0` has no
call-type references, consistent with the title's dynamic class/factory
dispatch. Static callers therefore cannot distinguish a missing title action
from a successful load followed by an immediate lifecycle loss. The bounded,
passive EE observer now records those two exact function entries in order,
without altering input, guest state, or profile storage.

### Finding (2026-09-05, physical title injection preceded pad initialization)

The passive observer was armed before the exact-vtable/focus physical Cross
request. The control runner rebuilds its `pcsx2-qt` surfaceless oracle target
before launch, so this observation ran against current source rather than a
stale frontend. The emulated controller reported Cross on its active-low wire
for the full injected interval, but the title menu remained unchanged and the
observer recorded zero entries at both `GPressStartMenu::ItemActivated`
(`0x00209F30`) and `GProfileMenu::Create` (`0x002075F0`), with zero invalid or
unexpected entries. The readiness route's `dispatched` state therefore proves
only that it scheduled pad injection; it does not prove that the normal title
callback consumed it. Live guest-buffer sampling then identified the cause:
the complete hold occurred during CPS2Input initialization, before its first
valid report. The state/offset evidence and read-only admission contract are
in [the input-path authority](../../thirdparty/avpe-decomp/docs/notes/input.md). This was not a pressure
mapping, profile-construction, or card-provisioning failure.

`NativePadReadiness` (gone with plan 0047, last in the fork at 927dd72bd) delayed the one queued diagnostic physical action until
the actual pad is reading with valid current/previous reports. The phase
driver also waited through the temporary old/new-menu overlap before demanding
`GProfileMenu`; a 409 transition observation is not a settled menu.
The unchanged 45-second `title-profile` scenario passed with the original
`title-real.p2s` and isolated source card: press-start entry ordinal 1, profile
creation ordinal 2, zero invalid/unexpected entries, settled profile vtable
`0x00343750`, then the profile action reached `GLoadProfileMenu` vtable
`0x00343350`. Its census contained 479 records with zero overflow, 950/950
paired EE calls, and 1,501 returns from 1,506 IOP oracle entries (five pending
at capture). The card changed zero bytes and the process shut down gracefully.
This restores the title/profile service-inventory slice; it does not prove
profile creation, persistence, or normal gameplay.

## Resolution

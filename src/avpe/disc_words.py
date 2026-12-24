"""Finds the texts on the user's own disc that name a console, its cards or its buttons and have no PC wording."""

from __future__ import annotations

import re
import struct
from collections.abc import Iterator
from pathlib import Path

CONSOLE_WORDS = re.compile(
    rb"memory card|play ?station|console|\bcard\b|dualshock|xbox|\bps2\b|\bdvd\b|\bformat|controller"
    rb"|start button|analog stick|[\xa9-\xb4]",
    re.IGNORECASE,
)
# What the menus' font can draw: 0xA9 to 0xB4 are the controller's buttons in it.
TEXT = re.compile(rb"[\n\x20-\x7e\xa9-\xb4]{6,}(?=\0)")
# Packed numbers can look like a text with a button in it.
PROSE = re.compile(rb"[A-Za-z]{4}.* |[A-Za-z]{4}.*\n", re.DOTALL)
# In the program itself, and no player sees them: names of devices, a developer's messages, a text nothing refers to.
NEVER_SHOWN = {
    b"Bad formatting string to vSetText!",
    b"ERROR : Pixel format unsupported!!!",
    b"PS2 DualShock2",
    b"Xbox Controller",
    b"Your Xbox doesn't have enough free blocks\nto recover a profile.\nYou need to free %d more blocks.",
}
_STRING = r'"((?:[^"\\]|\\.)*)"'
_WORDING = re.compile(r"\{((?:" + _STRING + r"\s*)+),\s*(?:" + _STRING + r"\s*)+(?:,\s*true)?\}", re.DOTALL)


def unpack(data: bytes) -> bytes:
    """The objects of a DATX chunk: 16-bit units, a flag word for every sixteen, back references of (distance, length)."""
    units = struct.unpack(f"<{len(data) // 2}H", data[: len(data) // 2 * 2])
    if not units or units[0] == 0:
        return b""
    length_bits = 16 - units[0].bit_length()
    out: list[int] = []
    stream = iter(units[1:])
    try:
        while True:
            flags = next(stream)
            for bit in range(15, -1, -1):
                unit = next(stream)
                if not flags >> bit & 1:
                    out.append(unit)
                    continue
                if unit == 0:
                    raise StopIteration
                distance = unit >> length_bits
                if distance == 0 or distance > len(out):
                    raise StopIteration
                for _ in range(unit & ((1 << length_bits) - 1)):
                    out.append(out[-distance])
    except StopIteration:
        return struct.pack(f"<{len(out)}H", *out)


def object_chunks(tbf: bytes) -> Iterator[bytes]:
    for tag in (b"DATX", b"DATA"):
        at = tbf.find(tag)
        while at >= 0:
            size = struct.unpack_from("<I", tbf, at + 4)[0]
            if size <= len(tbf) - at - 8:
                yield unpack(tbf[at + 12 : at + 8 + size]) if tag == b"DATX" else tbf[at + 8 : at + 8 + size]
            at = tbf.find(tag, at + 1)


def console_texts(data: bytes) -> set[bytes]:
    return {found for found in TEXT.findall(data) if CONSOLE_WORDS.search(found) and PROSE.search(found)}


def worded_texts(source: str) -> set[bytes]:
    """The originals of NativeTbdText's table, from its source."""
    texts = set()
    for wording in _WORDING.finditer(source):
        joined = "".join(re.findall(_STRING, wording.group(1)))
        texts.add(joined.encode("latin-1").decode("unicode_escape").encode("latin-1"))
    return texts


def without_wording(files: Path, wordings: Path) -> list[bytes]:
    """`files` is the unpacked disc, `wordings` the source of NativeTbdText."""
    found = console_texts((files / "SLUS_201.47").read_bytes()) - NEVER_SHOWN
    for chunk in object_chunks((files / "TBD" / "TBF.TBF").read_bytes()):
        found |= console_texts(chunk)
    return sorted(found - worded_texts(wordings.read_text(encoding="utf-8")))

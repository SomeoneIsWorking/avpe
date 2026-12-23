"""AVP:E guest addresses and field offsets by name, from the avpe-decomp symbol map."""

from __future__ import annotations

from collections.abc import Mapping
from functools import cache
import importlib.util
from pathlib import Path
from types import MappingProxyType


THIRDPARTY = Path(__file__).resolve().parents[2] / "thirdparty"


@cache
def guest_symbols() -> Mapping[str, int]:
    """Every constant the C++ build gets, read by the same tool."""
    path = THIRDPARTY / "symbol-constants" / "symbol_constants.py"
    spec = importlib.util.spec_from_file_location("symbol_constants", path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load {path}")
    tool = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(tool)
    root, images = tool.mapped_images(THIRDPARTY / "avpe-decomp" / "config" / "images.toml")
    return MappingProxyType(
        {
            name: int(value.removesuffix("u"), 16)
            for image in images
            for _, name, value in tool.load_image(root, image)
        }
    )


def guest(name: str) -> int:
    """The address, size or field offset of one mapped name."""
    return guest_symbols()[name]


def guest_hex(name: str) -> str:
    """The address as the control channel prints it."""
    return f"0x{guest(name):08X}"

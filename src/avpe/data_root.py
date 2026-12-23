"""Platform user-data location of AVPE."""

from __future__ import annotations

from collections.abc import Mapping
from pathlib import Path


def resolve_native_data_root(
    environment: Mapping[str, str],
    *,
    system: str,
    home: Path,
) -> Path:
    """Resolve AVPE's persistent user-data root without using the checkout."""
    if system == "Linux":
        configured = environment.get("XDG_DATA_HOME")
        if configured and not Path(configured).is_absolute():
            raise ValueError("XDG_DATA_HOME must be an absolute path for AVPE user data")
        root = Path(configured) if configured else home / ".local" / "share"
    elif system == "Darwin":
        root = home / "Library" / "Application Support"
    elif system == "Windows":
        configured = environment.get("LOCALAPPDATA") or environment.get("APPDATA")
        root = Path(configured) if configured else home / "AppData" / "Local"
    else:
        raise ValueError(f"unsupported save-path platform: {system}")
    return root / "AVPE"

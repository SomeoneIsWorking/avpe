"""The Windows package: a ZIP that runs where it is unpacked, with no game files in it."""

from __future__ import annotations

import re
import shutil
import subprocess
import zipfile
from pathlib import Path

from avpe.appimage import LAUNCHER_MANIFEST, PackageError, copy, stage_licences, unwanted_files
from avpe.windows_dependencies import LICENCES as LIBRARY_LICENCES

ARTIFACT = "AVPE-windows-x86_64.zip"
TESTS = "core_test.exe"  # for the check on a Windows computer; no player gets it
FOLDER = "AVPE"
PROGRAM = "AVPE.exe"
SHADERC = "shaderc_shared.dll"
FIRMWARE = "resources/firmware/OpenPS2BIOS.bin"
FIRMWARE_LICENCE = "resources/firmware/LICENSE"
# What makes the finer textures; its licence goes with it.
PICTURE_NETWORK = "resources/avpe/picture-network.dat"
PICTURE_NETWORK_LICENCE = "resources/avpe/picture-network.LICENSE"
# What Windows 10 and later bring. Anything else a program asks for would be missing on a player's computer.
SYSTEM_DLLS = frozenset(
    f"{name}.dll" for name in (
        "advapi32", "authz", "avrt", "bcrypt", "cfgmgr32", "comctl32", "comdlg32", "crypt32", "d3d11", "d3d12", "d3d9", "d3dcompiler_47",
        "dbghelp", "dinput8", "dsound", "dwmapi", "dwrite", "dxgi", "gdi32", "hid", "imm32", "iphlpapi", "kernel32", "mpr",
        "netapi32", "netutils", "ntdll", "ole32", "oleaut32", "opengl32", "powrprof", "propsys", "psapi", "rpcrt4", "secur32", "setupapi",
        "shcore", "shell32", "shlwapi", "srvcli", "uiautomationcore", "user32", "userenv", "uxtheme", "version", "winhttp", "winmm", "ws2_32", "wtsapi32",
    )
)
SYSTEM_SETS = re.compile(r"(?:api-ms-win|ext-ms-win)-[a-z0-9-]+\.dll")


def stage(root: Path, installed: Path, prefix: Path, folder: Path) -> None:
    """Lay the installed product out as the folder a player unpacks."""
    if folder.exists():
        shutil.rmtree(folder)
    copy(installed / "bin" / "avpe.exe", folder / PROGRAM)
    copy(installed / "bin" / SHADERC, folder / SHADERC)
    shutil.copytree(installed / "bin" / "resources", folder / "resources")
    copy(root / LAUNCHER_MANIFEST, folder / LAUNCHER_MANIFEST)
    stage_licences(root, folder / "licences")
    for licence in sorted((prefix / LIBRARY_LICENCES).iterdir()):
        copy(licence, folder / "licences" / licence.name)


def imported_dlls(listing: str) -> set[str]:
    """The DLLs in what `llvm-readobj --coff-imports` prints, those opened at the first call too."""
    return {name.lower() for name in re.findall(r"^\s*Name: (\S+\.dll)\s*$", listing, re.M | re.I)}


def foreign_dlls(imports: set[str], packed: set[str]) -> list[str]:
    return sorted(name for name in imports - SYSTEM_DLLS - packed if not SYSTEM_SETS.fullmatch(name))


def check(folder: Path) -> None:
    """Refuse a package with a player's files in it, without its parts, or that needs what Windows has not got."""
    problems = [
        f"missing {name}"
        for name in (PROGRAM, SHADERC, LAUNCHER_MANIFEST, "resources/GameIndex.yaml", "resources/fonts/Roboto-Regular.ttf",
                     "resources/avpe/setup/setup.rml", "resources/fonts/ChakraPetch-SemiBold.ttf", "resources/fonts/ChakraPetch-license",
                     "resources/shaders/dx11/tfx.fx", "licences/PCSX2-GPLv3.txt", FIRMWARE_LICENCE,
                     PICTURE_NETWORK, PICTURE_NETWORK_LICENCE)
        if not (folder / name).is_file()
    ]
    problems += unwanted_files(folder, FIRMWARE)
    programs = [path for path in sorted(folder.rglob("*")) if path.suffix.lower() in (".exe", ".dll")]
    packed = {path.name.lower() for path in programs}
    for path in programs:
        listing = subprocess.run(["llvm-readobj", "--coff-imports", str(path)], check=True, capture_output=True, text=True).stdout
        imports = imported_dlls(listing)
        if not imports:
            problems.append(f"{path.name} names no DLL")
        problems += [f"{path.name} needs {name}" for name in foreign_dlls(imports, packed)]
    if problems:
        raise PackageError("; ".join(problems))


def pack(folder: Path, output: Path) -> None:
    """The same bytes for the same files: no time and no order of this computer goes in."""
    output.unlink(missing_ok=True)
    with zipfile.ZipFile(output, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for path in sorted(folder.rglob("*")):
            if path.is_file():
                entry = zipfile.ZipInfo(f"{FOLDER}/{path.relative_to(folder).as_posix()}", date_time=(2005, 1, 1, 0, 0, 0))
                entry.compress_type = zipfile.ZIP_DEFLATED
                entry.external_attr = 0o644 << 16
                archive.writestr(entry, path.read_bytes())

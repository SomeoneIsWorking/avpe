"""The Mac package: a ZIP with an app for Apple silicon that runs from where it is put, with no game files in it."""

from __future__ import annotations

import plistlib
import re
import shutil
import subprocess
from pathlib import Path

from avpe.appimage import LAUNCHER_MANIFEST, PackageError, copy, stage_licences, unwanted_files

ARTIFACT = "AVPE-macos-arm64.zip"
APP = "AVPE.app"
# The core's own floor, and the first system there is for these processors.
OLDEST_SYSTEM = "11.0"
PROGRAM = "Contents/MacOS/avpe"
RESOURCES = "Contents/Resources"
FRAMEWORKS = "Contents/Frameworks"
FIRMWARE = f"{APP}/{RESOURCES}/firmware/OpenPS2BIOS.bin"
ENTITLEMENTS = "thirdparty/pcsx2/pcsx2-avpe/mac/avpe.entitlements"
MOLTENVK_LICENCE = "packaging/macos/MoltenVK.txt"
_OF_THE_SYSTEM = ("/usr/lib/", "/System/Library/")
_MACH_O = b"\xcf\xfa\xed\xfe"


def stage(root: Path, built: Path, version: str, prefix: Path, folder: Path) -> None:
    """Lay the built app out as the package holds it, signed."""
    if folder.exists():
        shutil.rmtree(folder)
    app = folder / APP
    shutil.copytree(built, app, symlinks=True)
    copy(root / LAUNCHER_MANIFEST, folder / LAUNCHER_MANIFEST)
    stage_licences(root, app / RESOURCES / "licences")
    # Only this package has it, and the core's own list leaves it out.
    copy(root / MOLTENVK_LICENCE, app / RESOURCES / "licences/MoltenVK.txt")

    plist = app / "Contents/Info.plist"
    about = plistlib.loads(plist.read_bytes())
    about |= {"CFBundleShortVersionString": version, "CFBundleVersion": version}
    plist.write_bytes(plistlib.dumps(about))

    files = programs(app)
    for file in files:
        # The folders of the computer it was built on: a player's computer may have other libraries there.
        for path in build_folders(_run("otool", "-l", file)):
            _run("install_name_tool", "-delete_rpath", path, file)
        # A library's name for itself, which can be such a folder too.
        if _run("otool", "-D", file).splitlines()[-1].startswith(str(prefix)):
            _run("install_name_tool", "-id", f"@rpath/{file.name}", file)
    # Without a developer's name, so macOS asks a player once. The app last: it seals all the others.
    for file in files:
        if file != app / PROGRAM:
            _run("codesign", "--force", "--sign", "-", file)
    _run("codesign", "--force", "--sign", "-", "--options", "runtime", "--entitlements", root / ENTITLEMENTS, app)


def with_tests(root: Path, package: Path, tests: Path, prefix: Path, folder: Path) -> None:
    """The same app with the core's tests beside its program, for a Mac that has neither our libraries nor this checkout."""
    if folder.exists():
        shutil.rmtree(folder)
    shutil.copytree(package / APP, folder / APP, symlinks=True)
    app = folder / APP
    program = app / "Contents/MacOS" / tests.name
    copy(tests, program)
    for name in re.findall(r"^\t(.+) \(compatibility version", _run("otool", "-L", program), re.M):
        if name.startswith(str(prefix)):
            _run("install_name_tool", "-change", name, f"@executable_path/../Frameworks/{Path(name).name}", program)
    for file in (program, app):
        _run("codesign", "--force", "--sign", "-", "--options", "runtime", "--entitlements", root / ENTITLEMENTS, file)


def programs(folder: Path) -> list[Path]:
    def is_program(path: Path) -> bool:
        with path.open("rb") as source:
            return source.read(4) == _MACH_O

    return [path for path in sorted(folder.rglob("*")) if path.is_file() and not path.is_symlink() and is_program(path)]


def build_folders(load_commands: str) -> list[str]:
    """The folders outside the app where a program looks for libraries, from `otool -l`."""
    found = re.findall(r"cmd LC_RPATH\n\s*cmdsize \d+\n\s*path (.+) \(offset \d+\)", load_commands)
    return [path for path in found if not path.startswith("@")]


def oldest_system(load_commands: str) -> str:
    """The first macOS a program starts on, from `otool -l`."""
    found = re.search(r"^\s*minos ([\d.]+)$", load_commands, re.M)
    return found[1] if found else "none named"


def foreign_libraries(listing: str, packed: set[str]) -> list[str]:
    """What `otool -L` names that neither the system nor the app has."""
    names = re.findall(r"^\t(.+) \(compatibility version", listing, re.M)
    return [name for name in names if not name.startswith(_OF_THE_SYSTEM) and not (name.startswith("@") and Path(name).name in packed)]


def check(folder: Path) -> None:
    """Refuse a package with a player's files in it, without its parts, or that needs what a Mac has not got."""
    app = folder / APP
    parts = (
        PROGRAM, "Contents/PlugIns/platforms/libqcocoa.dylib", f"{RESOURCES}/avpe.icns", f"{RESOURCES}/GameIndex.yaml",
        f"{RESOURCES}/Metal23.metallib", f"{RESOURCES}/fonts/Roboto-Regular.ttf", f"{RESOURCES}/firmware/LICENSE",
        f"{RESOURCES}/avpe/setup/setup.rml", f"{RESOURCES}/fonts/ChakraPetch-SemiBold.ttf", f"{RESOURCES}/fonts/ChakraPetch-license",
        f"{RESOURCES}/licences/PCSX2-GPLv3.txt",
        f"{RESOURCES}/licences/MoltenVK.txt", f"{RESOURCES}/avpe/picture-network.dat", f"{RESOURCES}/avpe/picture-network.LICENSE",
    )
    wanted = [folder / LAUNCHER_MANIFEST, *(app / part for part in parts)]
    problems = [f"missing {path.relative_to(folder)}" for path in wanted if not path.is_file()]
    problems += unwanted_files(folder, FIRMWARE)
    files = programs(app)
    packed = {path.name for path in (app / FRAMEWORKS).glob("*")}
    for path in files:
        commands = _run("otool", "-l", path)
        if oldest_system(commands) != OLDEST_SYSTEM:
            problems.append(f"{path.name} is for macOS {oldest_system(commands)}, not {OLDEST_SYSTEM}")
        problems += [f"{path.name} looks in {place}" for place in build_folders(commands)]
        problems += [f"{path.name} needs {name}" for name in foreign_libraries(_run("otool", "-L", path), packed)]
    # Only programs keep their signatures among the app's code when something else than the Mac's own tools unpacks it.
    problems += [
        f"{path.relative_to(folder)} is no program"
        for place in ("Contents/MacOS", FRAMEWORKS, "Contents/PlugIns")
        for path in sorted((app / place).rglob("*"))
        if path.is_file() and not path.is_symlink() and path not in files
    ]
    if problems:
        raise PackageError("; ".join(problems))
    _run("codesign", "--verify", "--deep", "--strict", app)


def pack(folder: Path, output: Path) -> None:
    output.unlink(missing_ok=True)
    _run("ditto", "-c", "-k", "--norsrc", folder, output)


def _run(*command: str | Path) -> str:
    words = [str(word) for word in command]
    result = subprocess.run(words, capture_output=True, text=True)
    if result.returncode:
        raise PackageError(f"{' '.join(words)}: {result.stderr.strip() or result.stdout.strip()}")
    return result.stdout

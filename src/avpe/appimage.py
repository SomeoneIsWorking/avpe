"""The Linux package: one AppImage a player starts, with no game files in it."""

from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import subprocess
import tarfile
import urllib.request
from dataclasses import dataclass
from pathlib import Path

APP_ID = "io.github.SomeoneIsWorking.avpe"
REPOSITORY = "SomeoneIsWorking/avpe"
ARTIFACT = "AVPE-x86_64.AppImage"
# Tells AppImage updaters which blocks of a newer package differ; published beside it.
ZSYNC = f"{ARTIFACT}.zsync"
UPDATE_INFORMATION = f"gh-releases-zsync|{REPOSITORY.replace('/', '|')}|latest|{ZSYNC}"
# Which commit a package was built from; stays on the maintainer's computer.
RECORD = f"{ARTIFACT}.json"
LAUNCHER_MANIFEST = "recomplauncher.json"
# Ubuntu 22.04, the oldest system the AppImage catalog tests on.
GLIBC_FLOOR = (2, 35)

# Each folder of Qt plugins the product uses; None takes every file of it.
QT_PLUGINS: dict[str, tuple[str, ...] | None] = {
    "platforms": ("libqxcb.so", "libqwayland.so", "libqoffscreen.so"),
    "platformthemes": ("libqxdgdesktopportal.so",),
    "platforminputcontexts": None,
    "wayland-decoration-client": None,
    "wayland-graphics-integration-client": None,
    "wayland-shell-integration": None,
    "xcbglintegrations": None,
}
# Opened by name while the product runs, so no other file asks for it.
OPENED_LIBRARIES = ("libshaderc_shared.so.1",)
# The console ROM built from OpenPS2BIOS, whose text no console's own BIOS has; its licence goes with it.
FIRMWARE = "usr/bin/resources/firmware/OpenPS2BIOS.bin"
FIRMWARE_LICENCE = "usr/bin/resources/firmware/LICENSE"
FIRMWARE_MARK = b"OpenPS2BIOS"
# What makes the finer textures; its licence goes with it.
PICTURE_NETWORK = "usr/bin/resources/avpe/picture-network.dat"
PICTURE_NETWORK_LICENCE = "usr/bin/resources/avpe/picture-network.LICENSE"
# "runner" is nobody, but the account on GitHub's computers.
_PERSONS_FOLDER = re.compile(rb"/(?:home|Users)/(?!runner/)[A-Za-z0-9_.-]+/")
_FORBIDDEN_SUFFIXES = frozenset(
    {".bin", ".chd", ".cso", ".elf", ".irx", ".iso", ".nvm", ".p2s", ".ps2", ".rom", ".sav", ".zso"}
)


class PackageError(RuntimeError):
    """The package could not be made, or holds what it may not."""


@dataclass(frozen=True)
class Tool:
    name: str
    url: str
    sha256: str


LINUXDEPLOY = Tool(
    "linuxdeploy-x86_64.AppImage",
    "https://github.com/linuxdeploy/linuxdeploy/releases/download/1-alpha-20251107-1/linuxdeploy-x86_64.AppImage",
    "c20cd71e3a4e3b80c3483cef793cda3f4e990aca14014d23c544ca3ce1270b4d",
)
APPIMAGETOOL = Tool(
    "appimagetool-x86_64.AppImage",
    "https://github.com/AppImage/appimagetool/releases/download/1.9.1/appimagetool-x86_64.AppImage",
    "ed4ce84f0d9caff66f50bcca6ff6f35aae54ce8135408b3fa33abfc3cb384eb0",
)
RUNTIME = Tool(
    "runtime-x86_64",
    "https://github.com/AppImage/type2-runtime/releases/download/20251108/runtime-x86_64",
    "2fca8b443c92510f1483a883f60061ad09b46b978b2631c807cd873a47ec260d",
)
# Older versions, linuxdeploy's own among them, write libraries the loader crashes on.
PATCHELF = Tool(
    "patchelf-0.19.1-x86_64.tar.gz",
    "https://github.com/NixOS/patchelf/releases/download/0.19.1/patchelf-0.19.1-x86_64.tar.gz",
    "a6818fef80128fb354423234ecacdcca3e993913d774e5d8346bc63f70fed4cf",
)


def fetch(tool: Tool, folder: Path) -> Path:
    path = folder / tool.name
    if not (path.is_file() and _sha256(path) == tool.sha256):
        folder.mkdir(parents=True, exist_ok=True)
        fresh = path.with_name(path.name + ".download")
        urllib.request.urlretrieve(tool.url, fresh)
        if (found := _sha256(fresh)) != tool.sha256:
            fresh.unlink()
            raise PackageError(f"{tool.url} has SHA-256 {found}, not the pinned {tool.sha256}")
        fresh.replace(path)
    path.chmod(0o755)
    return path


def stage(root: Path, installed: Path, prefix: Path, appdir: Path) -> None:
    """Lay the installed product out as an AppDir; its libraries come later, from what the files ask for."""
    if appdir.exists():
        shutil.rmtree(appdir)
    usr = appdir / "usr"
    shutil.copytree(installed / "bin", usr / "bin", symlinks=True)
    for folder, names in QT_PLUGINS.items():
        source = installed / "plugins" / folder
        for file in sorted(source.glob("*.so")) if names is None else [source / name for name in names]:
            copy(file, usr / "plugins" / folder / file.name)
    for name in OPENED_LIBRARIES:
        found = [folder / name for folder in (prefix / "lib", prefix / "lib64") if (folder / name).is_file()]
        copy(found[0] if found else prefix / "lib" / name, usr / "lib" / name)
    for binary in elf_files(appdir):
        subprocess.run(["strip", "--strip-unneeded", str(binary)], check=True)

    packaging = root / "packaging"
    copy(packaging / f"{APP_ID}.desktop", usr / "share/applications" / f"{APP_ID}.desktop")
    copy(packaging / f"{APP_ID}.svg", usr / "share/icons/hicolor/scalable/apps" / f"{APP_ID}.svg")
    copy(packaging / f"{APP_ID}.appdata.xml", usr / "share/metainfo" / f"{APP_ID}.appdata.xml")
    copy(root / LAUNCHER_MANIFEST, appdir / LAUNCHER_MANIFEST)

    stage_licences(root, usr / "share/doc/avpe")


def stage_licences(root: Path, folder: Path) -> None:
    """The licences of the port and of the sources built into its program, in every package."""
    source = root / "thirdparty" / "pcsx2"
    for file, name in (
        (root / "LICENSE", "AVPE.txt"),
        (source / "COPYING.GPLv3", "PCSX2-GPLv3.txt"),
        (source / "bin/docs/ThirdPartyLicenses.html", "PCSX2-third-party.html"),
        (source / "3rdparty/RmlUi/LICENSE.txt", "RmlUi.txt"),
        (source / "3rdparty/setup-ui/LICENSE", "setup-ui.txt"),
        (source / "3rdparty/bug-report/LICENSE", "bug-report.txt"),
        (source / "3rdparty/lucent/LICENSE", "lucent.txt"),
    ):
        copy(file, folder / name)


def bundle(appdir: Path, prefix: Path, tools: Path, output: Path) -> None:
    """Add the libraries the files ask for, check the result, and pack it."""
    with tarfile.open(fetch(PATCHELF, tools)) as archive:
        archive.extract("./bin/patchelf", tools / "patchelf", filter="data")
    environment = {
        **os.environ,
        "APPIMAGE_EXTRACT_AND_RUN": "1",
        "ARCH": "x86_64",
        "LD_LIBRARY_PATH": f"{prefix / 'lib'}:{prefix / 'lib64'}",
        # Stripped before: patchelf followed by strip breaks Qt's libraries.
        "NO_STRIP": "1",
        "PATCHELF": str(tools / "patchelf/bin/patchelf"),
    }
    share = appdir / "usr/share"
    command = [
        str(fetch(LINUXDEPLOY, tools)), "--appdir", str(appdir),
        "--executable", str(appdir / "usr/bin/avpe"),
        "--desktop-file", str(share / "applications" / f"{APP_ID}.desktop"),
        "--icon-file", str(share / "icons/hicolor/scalable/apps" / f"{APP_ID}.svg"),
    ]
    command += [f"--deploy-deps-only={appdir / 'usr/plugins' / folder}" for folder in QT_PLUGINS]
    subprocess.run(command, env=environment, cwd=output.parent, check=True)
    check(appdir)
    zsync = output.with_name(ZSYNC)
    for file in (output, zsync, output.with_name(RECORD)):
        file.unlink(missing_ok=True)
    subprocess.run(
        [str(fetch(APPIMAGETOOL, tools)), "--runtime-file", str(fetch(RUNTIME, tools)),
         "--updateinformation", UPDATE_INFORMATION, str(appdir), str(output)],
        env=environment, cwd=output.parent, check=True,
    )
    if not zsync.is_file():
        raise PackageError(f"no {ZSYNC} was made; zsyncmake is missing")


def source_commit(root: Path) -> str:
    """What is built, for the release to compare with; changed files say so and are never released."""
    def git(*arguments: str) -> str:
        return subprocess.run(["git", "-C", str(root), *arguments], check=True, capture_output=True, text=True).stdout.strip()

    return git("rev-parse", "HEAD") + ("-changed" if git("status", "--porcelain") else "")


def write_record(package: Path, commit: str) -> None:
    package.with_name(f"{package.name}.json").write_text(json.dumps({"commit": commit, "sha256": _sha256(package)}) + "\n", encoding="utf-8")


def check(appdir: Path) -> None:
    """Refuse a package with a player's files in it, without its parts, or too new for the oldest system."""
    problems = [
        f"missing {name}"
        for name in ("AppRun", LAUNCHER_MANIFEST, "usr/bin/avpe", "usr/bin/qt.conf",
                     "usr/bin/resources/GameIndex.yaml", "usr/bin/resources/fonts/Roboto-Regular.ttf",
                     "usr/bin/resources/avpe/setup/setup.rml", "usr/bin/resources/fonts/ChakraPetch-SemiBold.ttf", "usr/bin/resources/fonts/ChakraPetch-license",
                     "usr/lib/libshaderc_shared.so.1", "usr/plugins/platforms/libqxcb.so", FIRMWARE_LICENCE,
                     PICTURE_NETWORK, PICTURE_NETWORK_LICENCE)
        if not (appdir / name).exists()
    ]
    # At the root, where a launcher reads it.
    if b"\nX-OpenSU-BoxArt=" not in _read(appdir / f"{APP_ID}.desktop"):
        problems.append(f"{APP_ID}.desktop names no cover")
    problems += unwanted_files(appdir, FIRMWARE)
    for path in elf_files(appdir):
        if (needed := glibc_needed(path)) > GLIBC_FLOOR:
            problems.append(f"{path.relative_to(appdir)} needs glibc {needed[0]}.{needed[1]}")
    if problems:
        raise PackageError("; ".join(problems))


def unwanted_files(folder: Path, firmware: str) -> list[str]:
    """What no package may hold: another console ROM than ours, a player's files, the folders of who built it."""
    problems = [] if FIRMWARE_MARK in _read(folder / firmware) else [f"{firmware} is not the port's own console ROM"]
    files = [path for path in sorted(folder.rglob("*")) if path.is_file()]
    problems += [
        f"a player's file: {path.relative_to(folder)}"
        for path in files
        if path.suffix.lower() in _FORBIDDEN_SUFFIXES and path != folder / firmware
    ]
    problems += [f"{path.relative_to(folder)} names a person's folder" for path in files if _PERSONS_FOLDER.search(path.read_bytes())]
    return problems


def _read(path: Path) -> bytes:
    return path.read_bytes() if path.is_file() else b""


def elf_files(folder: Path) -> list[Path]:
    def is_elf(path: Path) -> bool:
        with path.open("rb") as source:
            return source.read(4) == b"\x7fELF"

    return [path for path in sorted(folder.rglob("*")) if path.is_file() and not path.is_symlink() and is_elf(path)]


def glibc_needed(path: Path) -> tuple[int, int]:
    listing = subprocess.run(["readelf", "-V", "--wide", str(path)], check=True, capture_output=True, text=True).stdout
    return newest_glibc(listing)


def newest_glibc(listing: str) -> tuple[int, int]:
    versions = [(int(major), int(minor)) for major, minor in re.findall(r"Name: GLIBC_(\d+)\.(\d+)", listing)]
    return max(versions, default=(0, 0))


def copy(source: Path, target: Path) -> None:
    if not source.is_file():
        raise PackageError(f"missing {source}")
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, target)


def _sha256(path: Path) -> str:
    with path.open("rb") as source:
        return hashlib.file_digest(source, "sha256").hexdigest()

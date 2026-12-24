"""The Windows libraries of the product, built on Linux from the sources PCSX2's own Windows script pins.

They are static, so the package is one program; only shaderc is a DLL, because the core opens it by name.
"""

from __future__ import annotations

import hashlib
import re
import shutil
import subprocess
import tarfile
import urllib.request
import zipfile
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPTS = ROOT / "thirdparty" / "pcsx2" / ".github" / "workflows" / "scripts"
TOOLCHAIN = ROOT / "packaging" / "windows" / "clang-cl-x86_64.cmake"
# Beside each library in the package, as its licence asks.
LICENCES = "licences"


class DependencyError(RuntimeError):
    """A source is not the pinned one, or a library did not build."""


@dataclass(frozen=True)
class Source:
    archive: str
    url: str
    sha256: str


def pinned_sources(script: str) -> dict[str, Source]:
    """The archives a PCSX2 dependency script for Windows downloads, by their name without the version."""
    variables = dict(re.findall(r"^set ([A-Z0-9_]+)=(\S+)$", script, re.M))

    def expand(text: str) -> str:
        return re.sub(r"%(\w+)%", lambda found: variables[found[1]], text)

    pinned: dict[str, Source] = {}
    for name, url, sha256 in re.findall(r'^call :downloadfile "([^"]+)" "?([^" ]+)"? ([0-9a-f]{64})', script, re.M):
        # A patch comes after what it patches.
        pinned.setdefault(name.partition("%")[0].rstrip("-") or "SDL", Source(expand(name), expand(url), sha256))
    return pinned


class Builder:
    def __init__(self, work: Path, prefix: Path, sdk: Path, host_qt: Path, jobs: int) -> None:
        self.work, self.prefix, self.host_qt, self.jobs = work, prefix, host_qt, jobs
        self.sources = pinned_sources((SCRIPTS / "windows" / "build-dependencies.bat").read_text(encoding="utf-8"))
        self.common = [
            f"-DCMAKE_TOOLCHAIN_FILE={TOOLCHAIN}", f"-DAVPE_WINDOWS_SDK={sdk}", f"-DCMAKE_PREFIX_PATH={prefix}",
            f"-DCMAKE_INSTALL_PREFIX={prefix}", "-DCMAKE_INSTALL_LIBDIR=lib", "-DCMAKE_BUILD_TYPE=Release",
            # Some name so old a CMake that the toolchain file's choice of the C runtime comes too late.
            "-DCMAKE_POLICY_DEFAULT_CMP0091=NEW",
            # ccache hands out a precompiled header older than the file it was made from.
            "-DCMAKE_DISABLE_PRECOMPILE_HEADERS=ON",
        ]

    def unpack(self, name: str, folder: Path) -> Path:
        """The one folder the source holds, fresh and in a folder of its own."""
        source = self.sources[name]
        archive = self.work / "downloads" / source.archive
        archive.parent.mkdir(parents=True, exist_ok=True)
        if not archive.is_file():
            partial = archive.with_name(archive.name + ".part")
            request = urllib.request.Request(source.url, headers={"User-Agent": "curl/8"})
            with urllib.request.urlopen(request) as response, partial.open("wb") as out:
                shutil.copyfileobj(response, out)
            partial.replace(archive)
        with archive.open("rb") as opened:
            if (found := hashlib.file_digest(opened, "sha256").hexdigest()) != source.sha256:
                raise DependencyError(f"{archive} has SHA-256 {found}, not the pinned {source.sha256}")
        if folder.exists():
            shutil.rmtree(folder)
        folder.mkdir(parents=True)
        if archive.suffix == ".zip":
            with zipfile.ZipFile(archive) as opened:
                opened.extractall(folder)
        else:
            with tarfile.open(archive) as opened:
                opened.extractall(folder, filter="data")
        inner = list(folder.iterdir())
        if len(inner) != 1:
            raise DependencyError(f"{archive} holds {len(inner)} entries, not one folder")
        return inner[0]

    def library(self, name: str, *options: str, inside: str = ".", licences: tuple[str, ...] = ("LICENSE",),
                prepare: Callable[[Path], None] | None = None) -> None:
        source = self.unpack(name, self.work / "sources" / name)
        if prepare is not None:
            prepare(source)
        build = self.work / "build" / name
        if build.exists():
            shutil.rmtree(build)
        for command in (
            ["cmake", "-S", str(source / inside), "-B", str(build), "-G", "Ninja", *self.common, "-DBUILD_SHARED_LIBS=OFF", *options],
            ["cmake", "--build", str(build), "--parallel", str(self.jobs)],
            ["cmake", "--install", str(build)],
        ):
            subprocess.run(command, check=True)
        for licence in licences:
            target = self.prefix / LICENCES / f"{'-'.join([name, *Path(licence).with_suffix('').parts[-2:]])}.txt"
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source / licence, target)
        shutil.rmtree(build)
        shutil.rmtree(self.work / "sources" / name)

    def shaderc_parts(self, source: Path) -> None:
        for name, folder in (("shaderc-glslang", "glslang"), ("shaderc-spirv-headers", "spirv-headers"), ("shaderc-spirv-tools", "spirv-tools")):
            self.unpack(name, self.work / "sources" / name).rename(source / "third_party" / folder)
        subprocess.run(["patch", "-p1", "-d", str(source), "-i", str(SCRIPTS / "common" / "shaderc-changes.patch")], check=True)


def _zlib(builder: Builder) -> None:
    builder.library("zlib", "-DZLIB_BUILD_SHARED=OFF", "-DZLIB_BUILD_TESTING=OFF")
    # FindZLIB does not look for the name zlib gives its static library.
    shutil.copyfile(builder.prefix / "lib" / "zs.lib", builder.prefix / "lib" / "zlib.lib")


def _webp(builder: Builder) -> None:
    builder.library(
        "libwebp", *(f"-DWEBP_BUILD_{part}=OFF" for part in (
            "ANIM_UTILS", "CWEBP", "DWEBP", "GIF2WEBP", "IMG2WEBP", "VWEBP", "WEBPINFO", "WEBPMUX", "LIBWEBPMUX", "EXTRAS")),
        licences=("COPYING",))
    # FindWebP knows one library, which calls the other.
    webp, sharpyuv, both = (builder.prefix / "lib" / name for name in ("libwebp.lib", "libsharpyuv.lib", "both.lib"))
    subprocess.run(["llvm-lib", "/nologo", f"/out:{both}", str(webp), str(sharpyuv)], check=True)
    both.replace(webp)


def _qt_beside_pcsx2(qt: Path) -> None:
    """What Qt needs changed to be linked into one program with PCSX2's core."""
    for name, old, new in (
        # Clang's own runtime library, needed on arm64 only; a Clang for Linux has not got the one for Windows.
        ("src/corelib/CMakeLists.txt", "Core CONDITION MSVC AND CLANG\n", "Core CONDITION FALSE\n"),
        # Both have a copy of this library, in different versions.
        ("src/3rdparty/D3D12MemoryAllocator/D3D12MemAlloc.h", "#pragma once\n", "#pragma once\n#define D3D12MA QtD3D12MA\n"),
    ):
        text = (qt / name).read_text()
        if text.count(old) != 1:
            raise DependencyError(f"{qt / name} is not as known")
        (qt / name).write_text(text.replace(old, new))


# In the order they need each other.
STEPS: dict[str, Callable[[Builder], None]] = {
    "zlib": _zlib,
    "png": lambda builder: builder.library("lpng", "-DPNG_TESTS=OFF", "-DPNG_SHARED=OFF", "-DPNG_STATIC=ON", "-DPNG_TOOLS=OFF",
                                           # Its files for pkg-config are made by a Windows computer only, yet installed by any.
                                           "-DSKIP_INSTALL_FILES=ON"),
    "jpeg": lambda builder: builder.library(
        "libjpeg-turbo", "-DENABLE_SHARED=OFF", "-DENABLE_STATIC=ON", "-DWITH_TURBOJPEG=OFF", "-DWITH_TOOLS=OFF", "-DWITH_TESTS=OFF",
        licences=("LICENSE.md", "README.ijg")),
    "lz4": lambda builder: builder.library(
        "lz4", "-DBUILD_STATIC_LIBS=ON", "-DLZ4_BUILD_CLI=OFF", "-DLZ4_BUILD_LEGACY_LZ4C=OFF", inside="build/cmake", licences=("lib/LICENSE",)),
    "zstd": lambda builder: builder.library(
        "zstd", "-DZSTD_BUILD_SHARED=OFF", "-DZSTD_BUILD_STATIC=ON", "-DZSTD_BUILD_PROGRAMS=OFF", "-DZSTD_USE_STATIC_RUNTIME=ON",
        inside="build/cmake"),
    "webp": _webp,
    "freetype": lambda builder: builder.library(
        "freetype", "-DFT_REQUIRE_ZLIB=TRUE", "-DFT_REQUIRE_PNG=TRUE", "-DFT_DISABLE_BZIP2=TRUE", "-DFT_DISABLE_BROTLI=TRUE",
        "-DFT_DISABLE_HARFBUZZ=TRUE", licences=("docs/FTL.TXT",)),
    # The setup window is SDL's; the game's own is Qt's.
    "sdl": lambda builder: builder.library(
        "SDL", "-DSDL_SHARED=OFF", "-DSDL_STATIC=ON", "-DSDL_POWER=OFF", "-DSDL_SENSOR=OFF", "-DSDL_DIALOG=OFF", "-DSDL_TRAY=OFF",
        "-DSDL_TEST_LIBRARY=OFF", licences=("LICENSE.txt",)),
    "plutovg": lambda builder: builder.library("plutovg", "-DPLUTOVG_BUILD_EXAMPLES=OFF"),
    "plutosvg": lambda builder: builder.library("plutosvg", "-DPLUTOSVG_ENABLE_FREETYPE=ON", "-DPLUTOSVG_BUILD_EXAMPLES=OFF"),
    "ryml": lambda builder: builder.library("rapidyaml", licences=("LICENSE.txt", "ext/c4core/LICENSE.txt")),
    "directx": lambda builder: builder.library("DirectX-Headers", "-DDXHEADERS_BUILD_TEST=OFF", "-DDXHEADERS_BUILD_GOOGLE_TEST=OFF"),
    "shaderc": lambda builder: builder.library(
        "shaderc", "-DSHADERC_SKIP_TESTS=ON", "-DSHADERC_SKIP_EXAMPLES=ON", "-DSHADERC_SKIP_COPYRIGHT_CHECK=ON",
        prepare=builder.shaderc_parts,
        licences=("LICENSE", *(f"third_party/{part}" for part in ("glslang/LICENSE.txt", "spirv-headers/LICENSE", "spirv-tools/LICENSE")))),
    "qt": lambda builder: builder.library(
        "qtbase-everywhere-src", f"-DQT_HOST_PATH={builder.host_qt}", "-DQT_QMAKE_TARGET_MKSPEC=win32-clang-msvc",
        f"-DCMAKE_STAGING_PREFIX={builder.prefix}", "-DCMAKE_INSTALL_PREFIX=/qt", # it writes the latter into the program
        "-DFEATURE_static_runtime=ON", "-DQT_BUILD_EXAMPLES=OFF", "-DQT_BUILD_TESTS=OFF",
        "-DINPUT_opengl=no", "-DINPUT_openssl=no", "-DFEATURE_freetype=OFF", "-DFEATURE_vulkan=OFF",
        *(f"-DFEATURE_{feature}=OFF" for feature in ("sql", "network", "dbus", "testlib", "printsupport", "xml", "concurrent", "icu", "winsdkicu", "androiddeployqt")),
        "-DFEATURE_system_png=ON", "-DFEATURE_system_jpeg=ON", "-DFEATURE_system_zlib=ON",
        licences=("LICENSES/LGPL-3.0-only.txt", "LICENSES/GPL-3.0-only.txt", *(f"src/3rdparty/{part}" for part in (
            "blake2/COPYING", "double-conversion/LICENSE", "easing/LICENSE", "harfbuzz-ng/COPYING", "md4c/LICENSE.md", "pcre2/LICENCE.md",
            "pcre2/LICENSE-SLJIT", "rfc6234/LICENSE", "sha3/BRG_ENDIAN_LICENSE", "sha3/CC0_LICENSE", "tinycbor/LICENSE",
            "D3D12MemoryAllocator/LICENSE.txt"))), prepare=_qt_beside_pcsx2),
}


def provision(work: Path, prefix: Path, sdk: Path, host_qt: Path, jobs: int) -> None:
    """Build what the prefix has not got yet; each library that is in it left a mark."""
    builder = Builder(work, prefix, sdk, host_qt, jobs)
    marks = prefix / "built"
    marks.mkdir(parents=True, exist_ok=True)
    for name, build in STEPS.items():
        if (marks / name).is_file():
            continue
        print(f"windows_dependencies: {name}", flush=True)
        try:
            build(builder)
        except (OSError, KeyError, subprocess.CalledProcessError) as error:
            raise DependencyError(f"{name} did not build: {error}") from error
        (marks / name).touch()
    # Fetched again should one of them have to be built anew.
    for kind in ("downloads", "sources", "build"):
        shutil.rmtree(work / kind, ignore_errors=True)

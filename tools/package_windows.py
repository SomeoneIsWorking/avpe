#!/usr/bin/env python3
"""Build the Windows package, AVPE-windows-x86_64.zip, on Linux with clang-cl.

    uv run --frozen python tools/package_windows.py [--jobs N] [--work FOLDER]

It needs clang-cl, lld-link and the llvm tools of one LLVM, CMake, Ninja, nasm, make and

- Microsoft's headers and import libraries as `xwin splat` lays them out (--sdk or AVPE_WINDOWS_SDK, by default
  ~/.local/share/xwin). Whoever runs xwin accepts Microsoft's licence for them; nothing here downloads them.
- the Linux build's own Qt for its tools (--host-qt, by default build/deps, which `avpe launch` makes).

The first run builds the libraries, which takes some 3 GB in the work folder (by default build/windows).
"""

from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path

from avpe.appimage import PackageError, source_commit, write_record
from avpe.windows_dependencies import TOOLCHAIN, DependencyError, provision
from avpe.windows_package import ARTIFACT, FOLDER, TESTS, check, pack, stage

ROOT = Path(__file__).resolve().parent.parent
TOOLS = ("clang-cl", "lld-link", "llvm-lib", "llvm-ml64", "llvm-mt", "llvm-rc", "llvm-readobj", "cmake", "ninja", "nasm", "make", "patch")


def build(work: Path, prefix: Path, sdk: Path, host_qt: Path, jobs: int, tests: bool) -> Path:
    tree, installed = work / "tree", work / "install"
    if installed.exists():
        shutil.rmtree(installed)
    subprocess.run(
        [
            "cmake", "-S", str(ROOT / "thirdparty" / "pcsx2"), "-B", str(tree), "-G", "Ninja", "-DCMAKE_BUILD_TYPE=Release",
            f"-DCMAKE_TOOLCHAIN_FILE={TOOLCHAIN}", f"-DAVPE_WINDOWS_SDK={sdk}", f"-DCMAKE_PREFIX_PATH={prefix}",
            f"-DQT_HOST_PATH={host_qt}", f"-DCMAKE_INSTALL_PREFIX={installed}", "-DENABLE_PCSX2_QT=OFF", "-DDISABLE_ADVANCE_SIMD=ON",
            "-DCMAKE_EXPORT_COMPILE_COMMANDS=ON", f"-DPython3_EXECUTABLE={sys.executable}",
        ],
        check=True,
    )
    targets = ["avpe", *(["core_test"] if tests else [])]
    subprocess.run(["cmake", "--build", str(tree), "--parallel", str(jobs), "--target", *targets], check=True)
    subprocess.run(["cmake", "--install", str(tree), "--component", "avpe"], check=True)
    return installed


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--jobs", type=int, default=os.cpu_count() or 1)
    parser.add_argument("--work", type=Path, default=ROOT / "build" / "windows")
    parser.add_argument("--sdk", type=Path, default=Path(os.environ.get("AVPE_WINDOWS_SDK") or Path.home() / ".local/share/xwin"))
    parser.add_argument("--host-qt", type=Path, default=ROOT / "build" / "deps")
    parser.add_argument("--tests", action="store_true", help="build core_test.exe too, to run on Windows or under Wine")
    args = parser.parse_args()
    if missing := [tool for tool in TOOLS if shutil.which(tool) is None]:
        print(f"package_windows: missing {', '.join(missing)}", file=sys.stderr)
        return 1
    if not (args.sdk / "sdk" / "include" / "um").is_dir():
        print(f"package_windows: no Windows SDK at {args.sdk}; `xwin --accept-license splat --output {args.sdk}` makes one", file=sys.stderr)
        return 1
    work, sdk = args.work.resolve(), args.sdk.resolve()
    prefix, folder, output = work / "deps", work / FOLDER, work / ARTIFACT
    try:
        commit = source_commit(ROOT)
        provision(work, prefix, sdk, args.host_qt.resolve(), args.jobs)
        stage(ROOT, build(work, prefix, sdk, args.host_qt.resolve(), args.jobs, args.tests), prefix, folder)
        check(folder)
        pack(folder, output)
        write_record(output, commit)
        if args.tests:
            shutil.copyfile(work / "tree" / "bin" / TESTS, work / TESTS)
    except (DependencyError, PackageError, OSError, subprocess.CalledProcessError) as error:
        print(f"package_windows: {error}", file=sys.stderr)
        return 1
    print(f"package_windows: {output}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

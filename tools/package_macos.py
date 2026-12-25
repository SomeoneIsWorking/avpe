#!/usr/bin/env python3
"""Build the Mac package, AVPE-macos-arm64.zip, on a Mac with Apple silicon.

    uv run --frozen python tools/package_macos.py [--jobs N] [--work FOLDER] [--deps FOLDER] [--tests]

It needs Xcode, CMake, Ninja, and from Homebrew llvm and lld, whose compiler knows the console's processors, for the
console ROM. The first run builds the libraries (by default into build/deps), Qt among them, which takes an hour or so.
"""

from __future__ import annotations

import argparse
import os
import platform
import subprocess
import sys
import tomllib
from pathlib import Path

from avpe.appimage import PackageError, source_commit, write_record
from avpe.dependency_prefix import DependencyPrefixError, dependency_prefix_complete, provision_dependency_prefix
from avpe.mac_package import ARTIFACT, OLDEST_SYSTEM, check, pack, stage, with_tests

ROOT = Path(__file__).resolve().parent.parent
HOMEBREW = Path("/opt/homebrew")
FIRMWARE_TOOLS = {
    "CLANG": HOMEBREW / "opt/llvm/bin/clang",
    "LLD": HOMEBREW / "opt/lld/bin/ld.lld",
    "OBJCOPY": HOMEBREW / "opt/llvm/bin/llvm-objcopy",
}


def build(work: Path, prefix: Path, jobs: int, tests: bool) -> Path:
    tree = work / "tree"
    subprocess.run(
        [
            "cmake", "-S", str(ROOT / "thirdparty" / "pcsx2"), "-B", str(tree), "-G", "Ninja", "-DCMAKE_BUILD_TYPE=Release",
            f"-DCMAKE_PREFIX_PATH={prefix}", f"-DCMAKE_OSX_DEPLOYMENT_TARGET={OLDEST_SYSTEM}", "-DENABLE_PCSX2_QT=OFF",
            "-DUSE_BACKTRACE=OFF",
            # Its libraries are made for this system, not for a player's.
            f"-DCMAKE_IGNORE_PREFIX_PATH={HOMEBREW}",
            *(f"-DAVPE_FIRMWARE_{name}={path}" for name, path in FIRMWARE_TOOLS.items()),
            f"-DAVPE_FIRMWARE_PYTHON={sys.executable}",
        ],
        check=True,
    )
    targets = ["avpe-postprocess-bundle", *(["core_test"] if tests else [])]
    subprocess.run(["cmake", "--build", str(tree), "--parallel", str(jobs), "--target", *targets, "--", "-k", "0"], check=True)
    return tree / "pcsx2-avpe" / "avpe.app"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--jobs", type=int, default=os.cpu_count() or 1)
    parser.add_argument("--work", type=Path, default=ROOT / "build" / "macos")
    parser.add_argument("--deps", type=Path, default=ROOT / "build" / "deps")
    parser.add_argument("--tests", action="store_true", help="make tests.zip too: the app with core_test in it")
    args = parser.parse_args()
    if (platform.system(), platform.machine()) != ("Darwin", "arm64"):
        print("package_macos: this needs a Mac with Apple silicon", file=sys.stderr)
        return 1
    if missing := [str(tool) for tool in FIRMWARE_TOOLS.values() if not tool.exists()]:
        print(f"package_macos: missing {', '.join(missing)}; `brew install llvm lld`", file=sys.stderr)
        return 1
    work, prefix = args.work.resolve(), args.deps.resolve()
    work.mkdir(parents=True, exist_ok=True)
    folder, output = work / "package", work / ARTIFACT
    version = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]["version"]
    try:
        commit = source_commit(ROOT)
        if not dependency_prefix_complete(prefix):
            provision_dependency_prefix(ROOT, prefix)
        stage(ROOT, build(work, prefix, args.jobs, args.tests), version, prefix, folder)
        check(folder)
        pack(folder, output)
        write_record(output, commit)
        if args.tests:
            test = next(path for path in (work / "tree").rglob("core_test") if path.is_file())
            with_tests(ROOT, folder, test, prefix, work / "tests")
            pack(work / "tests", work / "tests.zip")
    except (DependencyPrefixError, PackageError, OSError, subprocess.CalledProcessError) as error:
        print(f"package_macos: {error}", file=sys.stderr)
        return 1
    print(f"package_macos: {output}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Build the Linux package, build/ubuntu/AVPE-x86_64.AppImage, in the shared Ubuntu 22.04 image.

    uv run --frozen python tools/package_appimage.py [--jobs N] [--engine podman|docker]

The container sees build/ubuntu as this checkout's build folder, so its Qt, its build tree and the host's stay apart.
The first run builds Qt.
"""

from __future__ import annotations

import argparse
import os
import subprocess
import sys
from pathlib import Path

from avpe.appimage import ARTIFACT, PackageError, bundle, stage, write_record
from avpe.build import BuildError, BuildPaths, prepare_product_package

ROOT = Path(__file__).resolve().parent.parent
IMAGE_SOURCE = ROOT / "thirdparty" / "ubuntu-build-image"
CONTAINER_BUILD = ROOT / "build" / "ubuntu"
# Where the container sees the checkout. Compilers write source paths into programs, and a package names nobody's folders.
INSIDE = Path("/avpe")


def package() -> Path:
    """Runs inside the container."""
    paths = BuildPaths(ROOT)
    installed = prepare_product_package(ROOT)
    appdir = paths.build_dir / "AVPE.AppDir"
    output = paths.build_dir / ARTIFACT
    stage(ROOT, installed, paths.dependency_prefix, appdir)
    bundle(appdir, paths.dependency_prefix, paths.build_dir / "tools", output)
    return output


def run_in_container(engine: str, jobs: int) -> None:
    sys.path.insert(0, str(IMAGE_SOURCE))
    import ubuntu_build_image

    build = INSIDE / "build"
    (CONTAINER_BUILD / "home").mkdir(parents=True, exist_ok=True)
    subprocess.run(
        [
            engine, "run", "--rm", *ubuntu_build_image.run_options(engine),
            "-v", f"{ROOT}:{INSIDE}", "-v", f"{CONTAINER_BUILD}:{build}", "-w", str(INSIDE),
            "-e", f"CCACHE_BASEDIR={INSIDE}",
            "-e", f"HOME={build / 'home'}", "-e", f"UV_PROJECT_ENVIRONMENT={build / 'venv'}",
            ubuntu_build_image.ensure(engine),
            # Every builder counts the processors it may use.
            "taskset", "--cpu-list", f"0-{jobs - 1}",
            "uv", "run", "--frozen", "python", "tools/package_appimage.py", "--inside",
        ],
        check=True,
    )


def source_commit() -> str:
    """What is built, for the release to compare with; changed files say so and are never released."""
    def git(*arguments: str) -> str:
        return subprocess.run(["git", "-C", str(ROOT), *arguments], check=True, capture_output=True, text=True).stdout.strip()

    return git("rev-parse", "HEAD") + ("-changed" if git("status", "--porcelain") else "")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--engine", choices=("podman", "docker"), default="podman")
    parser.add_argument("--jobs", type=int, default=os.cpu_count() or 1)
    parser.add_argument("--inside", action="store_true", help=argparse.SUPPRESS)
    args = parser.parse_args()
    try:
        if args.inside:
            print(f"package_appimage: {package()}")
        else:
            commit = source_commit()
            run_in_container(args.engine, args.jobs)
            write_record(CONTAINER_BUILD / ARTIFACT, commit)
            print(f"package_appimage: {CONTAINER_BUILD / ARTIFACT}")
    except (BuildError, PackageError, OSError, subprocess.CalledProcessError) as error:
        print(f"package_appimage: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())

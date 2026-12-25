#!/usr/bin/env python3
"""Make a release: a draft with the Linux package, its tag, and then the publishing.

    uv run --frozen python tools/package_appimage.py            # on one of the maintainer's Linux computers
    uv run --frozen python tools/release.py cut 0.1.0 --notes-file NOTES.md --package build/ubuntu/AVPE-x86_64.AppImage
    uv run --frozen python tools/release.py publish 0.1.0

Before the package, clang-tidy with .clang-tidy (the analyzer too, warnings as errors) passes on every source of ours, in
a build of that commit; no `cut` checks this:

    find thirdparty/pcsx2/pcsx2/AVPE thirdparty/pcsx2/pcsx2-avpe -name '*.cpp' | xargs -P 6 -n 1 clang-tidy -p build --quiet

`cut` takes only the package that was built from this very commit, which the record beside it says, and only when main,
or release-0.2 for a repair of 0.2, is clean and pushed and pyproject.toml has the version. It makes the draft with its files before the tag, so nobody is
told of a release without its package. `publish` downloads the draft's files, compares them with their sums and makes the
release public. The draft is made from here and not by a workflow, which would send a notice to every watcher.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
import tomllib
from pathlib import Path

from avpe.appimage import ARTIFACT, RECORD, REPOSITORY, ZSYNC

ROOT = Path(__file__).resolve().parent.parent
SUMS = "SHA256SUMS.txt"


class ReleaseError(RuntimeError):
    """The release may not be made."""


def output(*command: str) -> str:
    return subprocess.run(command, cwd=ROOT, check=True, capture_output=True, text=True).stdout.strip()


def run(*command: str) -> None:
    print("release:", " ".join(command), flush=True)
    subprocess.run(command, cwd=ROOT, check=True)


def digest(path: Path) -> str:
    with path.open("rb") as source:
        return hashlib.file_digest(source, "sha256").hexdigest()


def check_package(package: Path, commit: str) -> list[Path]:
    """The package's files, when they are whole and of this commit."""
    files = [package.with_name(name) for name in (ARTIFACT, ZSYNC, RECORD)]
    if package.name != ARTIFACT:
        raise ReleaseError(f"the package is called {ARTIFACT}, for the updaters look for that name")
    if missing := [file.name for file in files if not file.is_file()]:
        raise ReleaseError(f"beside {package} there is no {', '.join(missing)}")
    record = json.loads(files[2].read_text(encoding="utf-8"))
    if record["commit"] != commit:
        raise ReleaseError(f"{package} was built from {record['commit']}, and the release is {commit}")
    if record["sha256"] != digest(package):
        raise ReleaseError(f"{package} is not the file that was built")
    return files[:2]


def branch_for(version: str, current: str) -> str:
    """The branch a release is cut from: main, or release-0.2 for a repair of 0.2 that leaves out what main has since."""
    repairs = f"release-{version.rpartition('.')[0]}"
    if current not in ("main", repairs):
        raise ReleaseError(f"a release is cut from main or {repairs}, not from {current or 'no branch'}")
    return current


def check_tree(version: str) -> str:
    branch = branch_for(version, output("git", "branch", "--show-current"))
    if output("git", "status", "--porcelain"):
        raise ReleaseError(f"a release is cut from a clean {branch}")
    run("git", "fetch", "--quiet", "origin", branch)
    commit = output("git", "rev-parse", "HEAD")
    if commit != output("git", "rev-parse", "FETCH_HEAD"):
        raise ReleaseError(f"push {branch} first")
    found = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]["version"]
    if found != version:
        raise ReleaseError(f"pyproject.toml has version {found}, not {version}")
    return commit


def cut(version: str, notes: Path, package: Path) -> None:
    tag = f"v{version}"
    if not notes.is_file() or not notes.read_text(encoding="utf-8").strip():
        raise ReleaseError(f"{notes} holds no release notes")
    commit = check_tree(version)
    files = check_package(package.resolve(), commit)
    with tempfile.TemporaryDirectory() as folder:
        sums = Path(folder) / SUMS
        sums.write_text("".join(f"{digest(file)}  {file.name}\n" for file in files), encoding="utf-8")
        run("gh", "release", "create", tag, "--repo", REPOSITORY, "--draft", "--target", commit, "--title",
            f"AVPE {version}", "--notes-file", str(notes.resolve()), *map(str, files), str(sums))
    run("git", "tag", tag, commit)
    run("git", "push", "--quiet", "origin", tag)
    print(f"release: {tag} is a draft; look at it, then run the publish step")


def publish(version: str) -> None:
    tag = f"v{version}"
    with tempfile.TemporaryDirectory(dir=ROOT / "build") as folder:
        run("gh", "release", "download", tag, "--repo", REPOSITORY, "--dir", folder)
        listed = dict(reversed(line.split("  ", 1)) for line in (Path(folder) / SUMS).read_text().splitlines())
        for name in (ARTIFACT, ZSYNC):
            if listed.get(name) != digest(Path(folder) / name):
                raise ReleaseError(f"the draft's {name} is not the one that was sent")
    run("gh", "release", "edit", tag, "--repo", REPOSITORY, "--draft=false", "--latest")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    steps = parser.add_subparsers(dest="step", required=True)
    cutting = steps.add_parser("cut")
    cutting.add_argument("version")
    cutting.add_argument("--notes-file", type=Path, required=True)
    cutting.add_argument("--package", type=Path, required=True)
    steps.add_parser("publish").add_argument("version")
    args = parser.parse_args()
    if shutil.which("gh") is None:
        print("release: gh is missing", file=sys.stderr)
        return 1
    try:
        if args.step == "cut":
            cut(args.version, args.notes_file, args.package)
        else:
            publish(args.version)
    except (ReleaseError, OSError, subprocess.CalledProcessError) as error:
        print(f"release: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())

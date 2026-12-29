#!/usr/bin/env python3
"""Make a release: a draft with the packages, its tag, and then the publishing.

    uv run --frozen python tools/package_appimage.py            # on one of the maintainer's Linux computers, or hosted:
    gh workflow run linux-package.yml --ref main                # then gh run download <run> -n linux-package -D build/ubuntu
    uv run --frozen python tools/package_windows.py --tests     # on one of them too
    uv run --frozen python tools/release.py cut 0.1.0 --notes-file NOTES.md --package build/ubuntu/AVPE-x86_64.AppImage \\
        --windows build/windows/AVPE-windows-x86_64.zip --mac build/macos/AVPE-macos-arm64.zip
    gh workflow run windows-check.yml -f release=v0.1.0         # the Windows package on a Windows computer, without the game
    uv run --frozen python tools/release.py publish 0.1.0

Before the package, clang-tidy with .clang-tidy (the analyzer too, warnings as errors) passes on every source of ours, in
a build of that commit; no `cut` checks this:

    find thirdparty/pcsx2/pcsx2/AVPE thirdparty/pcsx2/pcsx2-avpe -name '*.cpp' | xargs -P 6 -n 1 clang-tidy -p build --quiet

A release without the Windows package leaves out --windows and the check, one without the Mac package --mac. A hosted Mac makes
that one and starts it without the game, from the commit of the release:

    gh workflow run arm64-check.yml --ref main -f part=app
    gh run download <run> -n mac-app -D build/macos

`cut` takes only packages that were built from this very commit, which the record beside each says, and only when main,
or release-0.2 for a repair of 0.2, is clean and pushed and pyproject.toml has the version. It makes the draft with its
files before the tag, so nobody is told of a release without its package. `publish` downloads the draft's files,
compares them with their sums, takes away the core_test.exe that only the Windows check needs, and makes the release
public. The draft is made from here and not by a workflow, which would send a notice to every watcher.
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

from avpe import mac_package, windows_package
from avpe.appimage import ARTIFACT, LAUNCHER_MANIFEST, REPOSITORY, ZSYNC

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


def check_package(package: Path, name: str, beside: str | None, commit: str) -> list[Path]:
    """The package and the file that goes with it, if one does, when they are whole and of this commit."""
    files = [package, *([package.with_name(beside)] if beside else [])]
    record_file = package.with_name(f"{name}.json")
    if package.name != name:
        raise ReleaseError(f"the package is called {name}, for the updaters look for that name")
    if missing := [file.name for file in (*files, record_file) if not file.is_file()]:
        raise ReleaseError(f"beside {package} there is no {', '.join(missing)}")
    record = json.loads(record_file.read_text(encoding="utf-8"))
    if record["commit"] != commit:
        raise ReleaseError(f"{package} was built from {record['commit']}, and the release is {commit}")
    if record["sha256"] != digest(package):
        raise ReleaseError(f"{package} is not the file that was built")
    return files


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


def check_launcher(manifest: Path, windows: bool, mac: bool) -> None:
    """RecompLauncher's file names the Windows program and the Mac's app when the release has them, and only then."""
    named = json.loads(manifest.read_text(encoding="utf-8"))["start"]["program"]
    for system, program, packed in (("Windows", windows_package.PROGRAM, windows), ("Mac", mac_package.APP, mac)):
        if (program in named) != packed:
            raise ReleaseError(f"{manifest.name} has to name {program} when a release has the {system} package, and only then")


def cut(version: str, notes: Path, package: Path, windows: Path | None, mac: Path | None) -> None:
    tag = f"v{version}"
    if not notes.is_file() or not notes.read_text(encoding="utf-8").strip():
        raise ReleaseError(f"{notes} holds no release notes")
    commit = check_tree(version)
    check_launcher(ROOT / LAUNCHER_MANIFEST, windows is not None, mac is not None)
    files = check_package(package.resolve(), ARTIFACT, ZSYNC, commit)
    if windows is not None:
        files += check_package(windows.resolve(), windows_package.ARTIFACT, windows_package.TESTS, commit)
    if mac is not None:
        files += check_package(mac.resolve(), mac_package.ARTIFACT, None, commit)
    with tempfile.TemporaryDirectory() as folder:
        sums = Path(folder) / SUMS
        sums.write_text("".join(f"{digest(file)}  {file.name}\n" for file in files if file.name != windows_package.TESTS), encoding="utf-8")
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
        for name in {ARTIFACT, ZSYNC, *listed}:
            if not (Path(folder) / name).is_file() or listed.get(name) != digest(Path(folder) / name):
                raise ReleaseError(f"the draft's {name} is not the one that was sent")
        if (Path(folder) / windows_package.TESTS).is_file():
            run("gh", "release", "delete-asset", tag, windows_package.TESTS, "--repo", REPOSITORY, "--yes")
    run("gh", "release", "edit", tag, "--repo", REPOSITORY, "--draft=false", "--latest")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    steps = parser.add_subparsers(dest="step", required=True)
    cutting = steps.add_parser("cut")
    cutting.add_argument("version")
    cutting.add_argument("--notes-file", type=Path, required=True)
    cutting.add_argument("--package", type=Path, required=True)
    cutting.add_argument("--windows", type=Path)
    cutting.add_argument("--mac", type=Path)
    steps.add_parser("publish").add_argument("version")
    args = parser.parse_args()
    if shutil.which("gh") is None:
        print("release: gh is missing", file=sys.stderr)
        return 1
    try:
        if args.step == "cut":
            cut(args.version, args.notes_file, args.package, args.windows, args.mac)
        else:
            publish(args.version)
    except (ReleaseError, OSError, subprocess.CalledProcessError) as error:
        print(f"release: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())

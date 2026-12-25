import itertools
import json
import sys
import tempfile
import unittest
from pathlib import Path

from avpe import mac_package
from avpe.appimage import ARTIFACT, RECORD, ZSYNC, write_record

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from release import ReleaseError, branch_for, check_launcher, check_package  # noqa: E402


class PackageOfTheCommitTests(unittest.TestCase):
    def setUp(self) -> None:
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.package = Path(folder.name) / ARTIFACT
        self.package.write_bytes(b"package")
        self.package.with_name(ZSYNC).write_bytes(b"zsync")
        write_record(self.package, "abc")

    def test_its_own_commits_package_is_taken(self) -> None:
        self.assertEqual([file.name for file in check_package(self.package, ARTIFACT, ZSYNC, "abc")], [ARTIFACT, ZSYNC])

    def test_another_commits_package_is_refused(self) -> None:
        with self.assertRaisesRegex(ReleaseError, "built from abc"):
            check_package(self.package, ARTIFACT, ZSYNC, "def")

    def test_a_changed_package_is_refused(self) -> None:
        self.package.write_bytes(b"another")
        with self.assertRaisesRegex(ReleaseError, "not the file"):
            check_package(self.package, ARTIFACT, ZSYNC, "abc")

    def test_a_missing_part_is_named(self) -> None:
        self.package.with_name(ZSYNC).unlink()
        with self.assertRaisesRegex(ReleaseError, ZSYNC):
            check_package(self.package, ARTIFACT, ZSYNC, "abc")

    def test_the_mac_package_has_no_file_beside_it(self) -> None:
        package = self.package.with_name(mac_package.ARTIFACT)
        package.write_bytes(b"app")
        write_record(package, "abc")
        self.assertEqual(check_package(package, mac_package.ARTIFACT, None, "abc"), [package])
        with self.assertRaisesRegex(ReleaseError, "built from abc"):
            check_package(package, mac_package.ARTIFACT, None, "def")

    def test_the_record_holds_no_folder(self) -> None:
        self.assertEqual(set(json.loads(self.package.with_name(RECORD).read_text())), {"commit", "sha256"})


class LauncherTests(unittest.TestCase):
    def test_the_launchers_file_names_a_program_only_with_its_package(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            manifest = Path(folder) / "recomplauncher.json"
            for windows, mac in itertools.product((False, True), repeat=2):
                program = ["AppRun", *(["AVPE.exe"] if windows else []), *(["AVPE.app"] if mac else [])]
                manifest.write_text(json.dumps({"start": {"program": program}}))
                check_launcher(manifest, windows, mac)
                for wrong in ((not windows, mac), (windows, not mac)):
                    with self.assertRaises(ReleaseError):
                        check_launcher(manifest, *wrong)


class BranchOfTheReleaseTests(unittest.TestCase):
    def test_main_makes_any_release(self) -> None:
        self.assertEqual(branch_for("0.3.0", "main"), "main")

    def test_a_repair_comes_from_the_branch_of_its_series(self) -> None:
        self.assertEqual(branch_for("0.2.1", "release-0.2"), "release-0.2")

    def test_any_other_branch_is_refused(self) -> None:
        for current in ("release-0.1", "after-0.2", "release-0.2.1", ""):
            with self.subTest(current), self.assertRaises(ReleaseError):
                branch_for("0.2.1", current)

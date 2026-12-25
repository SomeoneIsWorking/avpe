import json
import sys
import tempfile
import unittest
from pathlib import Path

from avpe.appimage import ARTIFACT, RECORD, ZSYNC, write_record

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from release import ReleaseError, branch_for, check_package  # noqa: E402


class PackageOfTheCommitTests(unittest.TestCase):
    def setUp(self) -> None:
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.package = Path(folder.name) / ARTIFACT
        self.package.write_bytes(b"package")
        self.package.with_name(ZSYNC).write_bytes(b"zsync")
        write_record(self.package, "abc")

    def test_its_own_commits_package_is_taken(self) -> None:
        self.assertEqual([file.name for file in check_package(self.package, "abc")], [ARTIFACT, ZSYNC])

    def test_another_commits_package_is_refused(self) -> None:
        with self.assertRaisesRegex(ReleaseError, "built from abc"):
            check_package(self.package, "def")

    def test_a_changed_package_is_refused(self) -> None:
        self.package.write_bytes(b"another")
        with self.assertRaisesRegex(ReleaseError, "not the file"):
            check_package(self.package, "abc")

    def test_a_missing_part_is_named(self) -> None:
        self.package.with_name(ZSYNC).unlink()
        with self.assertRaisesRegex(ReleaseError, ZSYNC):
            check_package(self.package, "abc")

    def test_the_record_holds_no_folder(self) -> None:
        self.assertEqual(set(json.loads(self.package.with_name(RECORD).read_text())), {"commit", "sha256"})


class BranchOfTheReleaseTests(unittest.TestCase):
    def test_main_makes_any_release(self) -> None:
        self.assertEqual(branch_for("0.3.0", "main"), "main")

    def test_a_repair_comes_from_the_branch_of_its_series(self) -> None:
        self.assertEqual(branch_for("0.2.1", "release-0.2"), "release-0.2")

    def test_any_other_branch_is_refused(self) -> None:
        for current in ("release-0.1", "after-0.2", "release-0.2.1", ""):
            with self.subTest(current), self.assertRaises(ReleaseError):
                branch_for("0.2.1", current)

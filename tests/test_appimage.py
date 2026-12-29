import json
import re
import shutil
import tempfile
import unittest
from pathlib import Path

from avpe.appimage import (
    APP_ID,
    FIRMWARE,
    FIRMWARE_LICENCE,
    FIRMWARE_MARK,
    PICTURE_NETWORK,
    PICTURE_NETWORK_LICENCE,
    PackageError,
    check,
    newest_glibc,
)
from avpe.native_assets import SUPPORTED_ANCHORS

ROOT = Path(__file__).resolve().parents[1]
DESKTOP_ENTRY = f"{APP_ID}.desktop"
IDENTITY = (ROOT / "thirdparty/pcsx2/pcsx2/AVPE/GameIdentity.h").read_text(encoding="utf-8")


def identity(name: str) -> str:
    match = re.search(rf"\b{name} = ([^;]+);", IDENTITY)
    assert match is not None, name
    return match[1].strip('"')


class PackageTests(unittest.TestCase):
    def setUp(self) -> None:
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.appdir = Path(folder.name)
        for name in ("AppRun", "recomplauncher.json", "usr/bin/avpe", "usr/bin/qt.conf",
                     "usr/bin/resources/GameIndex.yaml", "usr/bin/resources/fonts/Roboto-Regular.ttf",
                     "usr/bin/resources/avpe/setup/setup.rml", "usr/bin/resources/fonts/ChakraPetch-SemiBold.ttf", "usr/bin/resources/fonts/ChakraPetch-license",
                     "usr/lib/libshaderc_shared.so.1", "usr/plugins/platforms/libqxcb.so", FIRMWARE_LICENCE,
                     PICTURE_NETWORK, PICTURE_NETWORK_LICENCE):
            (self.appdir / name).parent.mkdir(parents=True, exist_ok=True)
            (self.appdir / name).write_text("x")
        (self.appdir / FIRMWARE).write_bytes(b"\0" + FIRMWARE_MARK)
        shutil.copy(ROOT / "packaging" / DESKTOP_ENTRY, self.appdir)

    def test_a_consoles_bios_in_the_place_of_ours_is_refused(self) -> None:
        (self.appdir / FIRMWARE).write_text("another ROM")
        with self.assertRaisesRegex(PackageError, "console ROM"):
            check(self.appdir)

    def test_a_whole_package_without_a_players_files_passes(self) -> None:
        check(self.appdir)

    def test_a_bios_or_a_disc_is_refused(self) -> None:
        for name in ("scph39001.bin", "game.CHD"):
            with self.subTest(name):
                (self.appdir / "usr" / name).write_text("x")
                with self.assertRaisesRegex(PackageError, re.escape(name)):
                    check(self.appdir)

    def test_the_build_machines_folders_are_refused(self) -> None:
        (self.appdir / "usr/bin/avpe").write_bytes(b"\0/home/test/avpe/Main.cpp\0")
        with self.assertRaisesRegex(PackageError, "usr/bin/avpe names a person's folder"):
            check(self.appdir)

    def test_a_desktop_entry_without_its_cover_is_refused(self) -> None:
        (self.appdir / DESKTOP_ENTRY).write_text("[Desktop Entry]\nName=AVPE\n")
        with self.assertRaisesRegex(PackageError, "no cover"):
            check(self.appdir)

    def test_a_missing_part_is_named(self) -> None:
        (self.appdir / "usr/bin/avpe").unlink()
        with self.assertRaisesRegex(PackageError, "missing usr/bin/avpe"):
            check(self.appdir)

    def test_the_newest_glibc_counts_by_number(self) -> None:
        self.assertEqual(newest_glibc("Name: GLIBC_2.4 \n Name: GLIBC_2.35\n Name: GLIBC_2.9"), (2, 35))
        self.assertEqual(newest_glibc(""), (0, 0))


class AcceptedDiscTests(unittest.TestCase):
    """What a player reads about the accepted disc is the table the game goes by."""

    def test_the_readme_lists_the_disc(self) -> None:
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        for name in ("Serial", "ImageCrc32", "ProgramCrc32"):
            self.assertIn(identity(name).removeprefix("0x"), readme, name)

    def test_the_launcher_file_names_the_disc(self) -> None:
        manifest = json.loads((ROOT / "recomplauncher.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["inputs"][0]["check"], {"ids": [identity("Serial")]})

    def test_the_asset_store_is_of_the_same_program(self) -> None:
        self.assertIn(identity("ProgramName"), SUPPORTED_ANCHORS)


if __name__ == "__main__":
    unittest.main()

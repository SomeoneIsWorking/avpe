import tempfile
import unittest
import zipfile
from pathlib import Path

from avpe.windows_dependencies import SCRIPTS, pinned_sources
from avpe.windows_package import foreign_dlls, imported_dlls, pack

LISTING = """
Import {
  Name: KERNEL32.dll
  ImportLookupTableRVA: 0x1
  Symbol: CreateFileW (1)
}
Import {
  Name: api-ms-win-core-path-l1-1-0.dll
}
DelayImport {
  Name: MSVCP140.dll
}
"""


class WindowsPackageTests(unittest.TestCase):
    def test_a_dll_windows_has_not_got_is_named(self) -> None:
        self.assertEqual(foreign_dlls(imported_dlls(LISTING), set()), ["msvcp140.dll"])
        self.assertEqual(foreign_dlls(imported_dlls(LISTING), {"msvcp140.dll"}), [])

    def test_the_same_files_make_the_same_zip(self) -> None:
        with tempfile.TemporaryDirectory() as name:
            folder = Path(name) / "AVPE"
            (folder / "resources").mkdir(parents=True)
            for file in ("resources/b", "a"):
                (folder / file).write_text("x")
            pack(folder, Path(name) / "one.zip")
            (folder / "a").touch()
            pack(folder, Path(name) / "two.zip")
            self.assertEqual((Path(name) / "one.zip").read_bytes(), (Path(name) / "two.zip").read_bytes())
            with zipfile.ZipFile(Path(name) / "one.zip") as archive:
                self.assertEqual(archive.namelist(), ["AVPE/a", "AVPE/resources/b"])


class PinTests(unittest.TestCase):
    def test_every_library_is_pinned_and_a_patch_does_not_take_its_place(self) -> None:
        sources = pinned_sources((SCRIPTS / "windows" / "build-dependencies.bat").read_text(encoding="utf-8"))
        self.assertTrue(sources["lpng"].archive.endswith(".zip"))
        self.assertTrue(sources["SDL"].url.startswith("https://libsdl.org/release/SDL3-"))
        self.assertFalse([source for source in sources.values() if "%" in source.url + source.archive])


if __name__ == "__main__":
    unittest.main()

import unittest
from pathlib import Path

from avpe.data_root import resolve_native_data_root


class DataRootTests(unittest.TestCase):
    def test_linux_honors_xdg_data_home(self) -> None:
        self.assertEqual(
            resolve_native_data_root(
                {"XDG_DATA_HOME": "/xdg/data"}, system="Linux", home=Path("/home/test")
            ),
            Path("/xdg/data/AVPE"),
        )

    def test_linux_defaults_to_home_data_directory(self) -> None:
        self.assertEqual(
            resolve_native_data_root({}, system="Linux", home=Path("/home/test")),
            Path("/home/test/.local/share/AVPE"),
        )

    def test_linux_rejects_relative_xdg_data_home(self) -> None:
        with self.assertRaisesRegex(ValueError, "XDG_DATA_HOME must be an absolute path"):
            resolve_native_data_root(
                {"XDG_DATA_HOME": "relative/data"}, system="Linux", home=Path("/home/test")
            )

    def test_macos_uses_application_support(self) -> None:
        self.assertEqual(
            resolve_native_data_root({}, system="Darwin", home=Path("/Users/test")),
            Path("/Users/test/Library/Application Support/AVPE"),
        )

    def test_windows_prefers_local_appdata(self) -> None:
        self.assertEqual(
            resolve_native_data_root(
                {"LOCALAPPDATA": "C:/Users/test/AppData/Local", "APPDATA": "ignored"},
                system="Windows",
                home=Path("C:/Users/test"),
            ),
            Path("C:/Users/test/AppData/Local/AVPE"),
        )

    def test_unknown_platform_fails_by_name(self) -> None:
        with self.assertRaisesRegex(ValueError, "unsupported save-path platform"):
            resolve_native_data_root({}, system="Plan9", home=Path("/home/test"))

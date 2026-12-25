import unittest
from pathlib import Path
from unittest import mock

from tools import play_product, stand_in_portal


class NothingOpensOnTheDesktopTests(unittest.TestCase):
    def test_a_run_has_no_bus_and_the_product_draws_its_own_file_window(self):
        self.assertEqual(play_product.HIDDEN["DBUS_SESSION_BUS_ADDRESS"], "disabled:")
        source = (Path(play_product.__file__).parents[1] / "thirdparty/pcsx2/pcsx2-avpe/SetupScreen.cpp").read_text()
        self.assertTrue(any(f'"{name}"' in source for name in play_product.HIDDEN if name.startswith("AVPE_")))

    def test_the_stand_ins_bus_starts_no_program_of_the_desktop(self):
        self.assertNotIn("servicedir", stand_in_portal.BUS)
        self.assertNotIn("<include", stand_in_portal.BUS)

    def test_the_stand_in_gets_a_bus_of_its_own(self):
        with mock.patch.object(stand_in_portal.subprocess, "Popen") as started, mock.patch.dict("os.environ", play_product.HIDDEN), \
                mock.patch.object(stand_in_portal.signal, "signal"):
            started.return_value.__enter__.return_value.stdout.readline.return_value = "unix:path=/private\n"
            started.return_value.poll.return_value = 0
            started.return_value.wait.return_value = 0
            with mock.patch("sys.argv", ["stand_in_portal.py", "dismiss", "/dev/null", "--", "avpe"]):
                self.assertEqual(stand_in_portal.main(), 0)
        for call in started.call_args_list[1:]:
            self.assertEqual(call.kwargs["env"]["DBUS_SESSION_BUS_ADDRESS"], "unix:path=/private")


if __name__ == "__main__":
    unittest.main()

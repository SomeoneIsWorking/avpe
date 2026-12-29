import unittest
from pathlib import Path

from tools import play_product


class NothingOpensOnTheDesktopTests(unittest.TestCase):
    def test_a_run_has_no_bus_and_the_product_draws_its_own_file_window(self):
        self.assertEqual(play_product.HIDDEN["DBUS_SESSION_BUS_ADDRESS"], "disabled:")
        source = (Path(play_product.__file__).parents[1] / "thirdparty/pcsx2/pcsx2-avpe/SetupScreen.cpp").read_text()
        self.assertTrue(any(f'"{name}"' in source for name in play_product.HIDDEN if name.startswith("AVPE_")))


if __name__ == "__main__":
    unittest.main()

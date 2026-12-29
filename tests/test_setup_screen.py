import re
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FORK = ROOT / "thirdparty/pcsx2"
LOOK = FORK / "bin/resources/avpe/setup"


class SetupScreenTests(unittest.TestCase):
    def test_the_pictures_are_what_the_script_draws(self) -> None:
        script = ROOT / "tools/draw_setup_screen.py"
        result = subprocess.run([sys.executable, str(script), "--check"], capture_output=True, text=True, check=False)
        self.assertEqual(result.returncode, 0, result.stdout)

    def test_every_picture_of_the_stylesheet_is_drawn(self) -> None:
        shown = set(re.findall(r"([\w-]+)\.png", (LOOK / "setup.rcss").read_text()))
        drawn = set(re.findall(r'Drawing\{"([\w-]+)"', (FORK / "pcsx2/AVPE/SetupLook.cpp").read_text()))
        self.assertEqual(shown, drawn)
        self.assertEqual(shown, {path.stem for path in LOOK.glob("*.svg")})

    def test_the_document_has_what_the_screen_fills(self) -> None:
        # By 3rdparty/setup-ui/docs/design.md; the picker's six belong together.
        wanted = {"screen", "title", "message", "status", "browse", "details-toggle", "footer"}
        wanted |= {"picker", *(f"picker-{part}" for part in ("title", "path", "rows", "count", "buttons"))}
        self.assertLessEqual(wanted, set(re.findall(r'id="([\w-]+)"', (LOOK / "setup.rml").read_text())))


if __name__ == "__main__":
    unittest.main()

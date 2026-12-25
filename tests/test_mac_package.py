import unittest

from avpe.mac_package import build_folders, foreign_libraries, oldest_system

COMMANDS = """Load command 9
      cmd LC_BUILD_VERSION
  cmdsize 32
 platform 1
    minos 11.0
      sdk 15.5
Load command 20
          cmd LC_RPATH
      cmdsize 56
         path /opt/homebrew/lib (offset 12)
Load command 21
          cmd LC_RPATH
      cmdsize 48
         path @executable_path/../Frameworks (offset 12)
"""
LIBRARIES = """AVPE.app/Contents/MacOS/avpe:
\t@executable_path/../Frameworks/libzstd.1.dylib (compatibility version 1.0.0, current version 1.5.7)
\t@rpath/libmissing.dylib (compatibility version 1.0.0, current version 1.0.0)
\t/opt/homebrew/lib/libpng16.dylib (compatibility version 1.0.0, current version 1.0.0)
\t/usr/lib/libSystem.B.dylib (compatibility version 1.0.0, current version 1351.0.0)
"""


class MacPackageTests(unittest.TestCase):
    def test_what_a_mac_has_not_got_is_named(self) -> None:
        self.assertEqual(foreign_libraries(LIBRARIES, {"libzstd.1.dylib"}), ["@rpath/libmissing.dylib", "/opt/homebrew/lib/libpng16.dylib"])

    def test_folders_of_the_computer_it_was_built_on(self) -> None:
        self.assertEqual(build_folders(COMMANDS), ["/opt/homebrew/lib"])

    def test_the_oldest_system(self) -> None:
        self.assertEqual(oldest_system(COMMANDS), "11.0")


if __name__ == "__main__":
    unittest.main()

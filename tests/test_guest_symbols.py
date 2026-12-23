import unittest

from avpe.guest_symbols import guest, guest_hex


class GuestSymbolsTests(unittest.TestCase):
    def test_reads_symbols_labels_and_fields_of_the_map(self) -> None:
        self.assertEqual(guest("Quit__6CShellFv"), 0x0016F8D0)
        self.assertEqual(guest("CShell_MainLoop_exit"), 0x0016F8C8)
        self.assertEqual(guest("WorkSpace") + guest("VertexWorkSpace_Windows"), 0x003C66A0)
        self.assertEqual(guest_hex("__vt__12GProfileMenu"), "0x00343750")

    def test_refuses_an_unmapped_name(self) -> None:
        with self.assertRaises(KeyError):
            guest("NoSuchFunction")


if __name__ == "__main__":
    unittest.main()

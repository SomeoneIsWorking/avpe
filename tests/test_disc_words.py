import struct
import tempfile
import unittest
from pathlib import Path

from avpe import disc_words

WORDINGS = Path(__file__).resolve().parents[1] / "thirdparty/pcsx2/pcsx2/AVPE/NativeTbdText.cpp"


class DiscWordsTests(unittest.TestCase):
    def test_a_packed_chunk_unpacks(self) -> None:
        # Four bits of length: "abab" and "ab" again from two units back.
        units = [0x0FFF, 0b0011 << 12, 0x6261, 0x6463, (2 << 4) | 2, 0]
        self.assertEqual(disc_words.unpack(struct.pack("<6H", *units)), b"abcdabcd")

    def test_a_text_without_wording_is_named(self) -> None:
        known = b"Memory card (8MB) (for PlayStation\xac2) is not formatted."
        new = b"Insert the memory card."
        objects = known + b"\0" + new + b"\0A guided flying disc.\0"
        with tempfile.TemporaryDirectory() as folder:
            files = Path(folder)
            (files / "TBD").mkdir()
            (files / "TBD" / "TBF.TBF").write_bytes(b"DATA" + struct.pack("<I", len(objects)) + objects)
            (files / "SLUS_201.47").write_bytes(b"PS2 DualShock2\0")
            self.assertEqual(disc_words.without_wording(files, WORDINGS), [new])


if __name__ == "__main__":
    unittest.main()

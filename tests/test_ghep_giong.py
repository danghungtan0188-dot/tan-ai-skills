import sys
import tempfile
import unittest
import wave
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from doc_giong_nhe import tach_doan  # noqa: E402
from ghep_giong import ghep  # noqa: E402


class TestGhepGiong(unittest.TestCase):
    def _wav(self, thu_muc, ten, giay, tan_so=24000):
        p = Path(thu_muc) / ten
        with wave.open(str(p), "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(tan_so)
            w.writeframes(np.full(int(giay * tan_so), 1000, np.int16).tobytes())
        return p

    def test_do_dai_va_khoang_nghi(self):
        with tempfile.TemporaryDirectory() as d:
            a = self._wav(d, "a.wav", 2)
            tan_so, x = ghep([[a, 0, None, 0.5], [a, 0.5, 1.5, 1.0]])
        self.assertAlmostEqual(len(x) / tan_so, 0.3 + 2 + 0.5 + 1 + 1, places=3)
        self.assertEqual(int(x[0]), 0)
        self.assertEqual(int(x[-1]), 0)

    def test_khac_tan_so_thi_bao_loi(self):
        with tempfile.TemporaryDirectory() as d:
            a, b = self._wav(d, "a.wav", 1), self._wav(d, "b.wav", 1, 48000)
            with self.assertRaises(ValueError):
                ghep([[a, 0, None, 0], [b, 0, None, 0]])

    def test_tach_doan_theo_dong_trong(self):
        self.assertEqual(tach_doan("Một.\nHai.\n\n\nBa.\n"), ["Một. Hai.", "Ba."])


if __name__ == "__main__":
    unittest.main()

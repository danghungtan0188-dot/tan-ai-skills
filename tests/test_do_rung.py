"""Do rung tay: may dung yen hay pan deu khong duoc bao rung o hai dau doan (loi 23/12/2026)."""

import sys
import unittest
from pathlib import Path

import numpy as np

GOC = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(GOC / "skills" / "bien-tap-video-thong-minh-song-ngu-tan" / "scripts"))

import do_rung as dr  # noqa: E402


class TestDoRungMep(unittest.TestCase):
    def test_may_dung_yen_khong_rung(self):
        r = dr.rung_tu_duong_di(np.zeros((40, 2)))
        self.assertLess(r.max(), 0.01)

    def test_pan_deu_khong_bao_rung_o_mep(self):
        # Pan cham 2 px moi khung: truoc day convolve 'same' bao rung gia ~8 px o hai dau
        r = dr.rung_tu_duong_di(np.tile([2.0, 0.0], (40, 1)))
        self.assertLess(r[:5].max(), 1.5, "dau doan bi bao rung gia")
        self.assertLess(r[-5:].max(), 1.5, "cuoi doan bi bao rung gia")

    def test_rung_that_van_bat_duoc(self):
        d = np.zeros((40, 2))
        d[18:24, 0] = [6, -6, 6, -6, 6, -6]  # lac qua lai 6 px
        r = dr.rung_tu_duong_di(d)
        self.assertGreater(r[18:24].max(), 1.5)
        self.assertLess(r[:10].max(), 0.5)

    def test_rong(self):
        self.assertEqual(len(dr.rung_tu_duong_di([])), 0)


if __name__ == "__main__":
    unittest.main()

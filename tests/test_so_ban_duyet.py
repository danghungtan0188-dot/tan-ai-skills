"""so_ban_duyet.py: phim sap giao khac ban da duyet o dau thi bao dung cho do. Nguong do tren phim that 02/01/2027."""
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "skills" / "bien-tap-video-thong-minh-song-ngu-tan" / "scripts"))
import so_ban_duyet as sb  # noqa: E402


def phim(canh, net=5.0):
    """canh = [(so nhan dang, so khung)]; moi so mot hinh ngau nhien rieng."""
    g = np.concatenate([np.repeat(np.random.default_rng(i).normal(size=(1, 400)), n, 0) for i, n in canh]).astype(np.float32)
    return g / np.linalg.norm(g, axis=1, keepdims=True), np.full(len(g), net)


class TestSoBanDuyet(unittest.TestCase):
    def setUp(self):
        self.duyet = phim([(1, 10), (2, 10), (3, 10)])

    def test_giong_het_thi_qua(self):
        self.assertEqual(sb.so(self.duyet, self.duyet), [])

    def test_them_lop_phu_va_lech_nua_giay_van_qua(self):
        g, n = phim([(1, 11), (2, 9), (3, 10)])
        g = g + np.random.default_rng(9).normal(scale=.02, size=g.shape).astype(np.float32)   # giong con khoang 0,9
        g /= np.linalg.norm(g, axis=1, keepdims=True)
        self.assertGreater(float((g[0] @ self.duyet[0][0])), .85)
        self.assertEqual(sb.so(self.duyet, (g, n)), [])

    def test_trao_canh_bi_bat_dung_cho_va_chi_qua_khi_da_gat(self):
        moi = phim([(1, 10), (7, 10), (3, 10)])
        self.assertEqual([x[:2] for x in sb.so(self.duyet, moi)], [(5.0, 10.0)])
        self.assertEqual(sb.so(self.duyet, moi, [(5, 10)]), [])
        self.assertEqual(len(sb.so(self.duyet, moi, [(0, 4)])), 1)

    def test_chuyen_canh_ngan_khong_bao_nham(self):
        self.assertEqual(sb.so(self.duyet, phim([(1, 9), (8, 2), (2, 9), (3, 10)])), [])

    def test_phim_ngan_di_hoac_dai_them_deu_bao(self):
        for canh in ([(1, 10), (2, 10)], [(1, 10), (2, 10), (3, 10), (4, 12)]):
            self.assertEqual(len(sb.so(self.duyet, phim(canh))), 1, canh)

    def test_man_den_khong_thay_duoc_canh_that(self):
        g, n = phim([(1, 10), (2, 10), (3, 10)])
        n = n.copy()
        n[10:20] = 0
        self.assertEqual(len(sb.so(self.duyet, (g, n))), 1)

    def test_phim_hong_thi_ma_2(self):
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "hong.mp4"
            f.write_bytes(b"khong phai phim")
            self.assertEqual(sb.main([str(f), str(f)]), 2)


if __name__ == "__main__":
    unittest.main()

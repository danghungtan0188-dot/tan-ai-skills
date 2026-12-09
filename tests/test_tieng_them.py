"""12 tieng dong them (motion-graphics-tan/scripts/tieng_them.py) + lenh bo_tieng.py: du loai, tat dinh, khong NaN, do dai hop ly, chay kho khong ghi."""

import math
import random
import shutil
import subprocess
import sys
import tempfile
import unittest
import wave
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
SCRIPTS = REPO / "skills" / "motion-graphics-tan" / "scripts"
sys.path.insert(0, str(SCRIPTS))

import tieng_them  # noqa: E402

TEN = {"ding", "tien", "chup_anh", "nhip_tim", "bum_tram", "glitch", "bong_bong", "thong_bao",
       "lat_trang", "bung_tay", "tich_tac", "sai"}


def tao(ten, seed=7):
    random.seed(seed)
    return tieng_them.tao(ten)


class TestTieng(unittest.TestCase):
    def test_du_12_loai_va_co_mo_ta(self):
        self.assertEqual(set(tieng_them.DANH_MUC), TEN)
        for ten, m in tieng_them.DANH_MUC.items():
            self.assertTrue(m["mo_ta"] and m["khi_dung"], ten)

    def test_moi_loai_hop_le(self):
        for ten in TEN:
            s = tao(ten)
            dai = len(s) / tieng_them.SR
            self.assertTrue(0.05 <= dai <= 2.5, f"{ten}: {dai:.2f}s")
            self.assertTrue(all(math.isfinite(x) for x in s), ten)
            dinh = max(abs(x) for x in s)
            self.assertTrue(0.05 < dinh < 8, f"{ten}: dinh {dinh}")
            # khong im lang qua nua dau (tieng phai vang ngay, de dat dung luc)
            dau = s[: int(0.12 * tieng_them.SR)]
            self.assertGreater(max(abs(x) for x in dau), 0.02 * dinh, ten)

    def test_tat_dinh(self):
        for ten in TEN:
            self.assertEqual(tao(ten, 3), tao(ten, 3), ten)

    def test_cac_loai_khac_nhau(self):
        mau = {ten: tuple(round(x, 4) for x in tao(ten)[:2000]) for ten in TEN}
        self.assertEqual(len(set(mau.values())), len(TEN))

    def test_ten_la_bi_tu_choi(self):
        with self.assertRaises(KeyError):
            tieng_them.tao("khong-co")


class TestLenh(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def chay(self, *a):
        return subprocess.run([sys.executable, str(SCRIPTS / "bo_tieng.py"), *a], capture_output=True, text=True,
                              encoding="utf-8", check=False)

    def test_xem_khong_ghi(self):
        r = self.chay("--ra", str(self.tmp / "ra"), "--xem")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("bum_tram", r.stdout)
        self.assertFalse((self.tmp / "ra").exists())

    def test_ghi_mot_loai_va_trang_nghe(self):
        r = self.chay("--ra", str(self.tmp / "ra"), "--chi", "ding", "sai")
        self.assertEqual(r.returncode, 0, r.stderr)
        for ten in ("ding", "sai"):
            with wave.open(str(self.tmp / "ra" / f"{ten}.wav")) as w:
                self.assertEqual((w.getnchannels(), w.getframerate()), (2, 48000))
        html = (self.tmp / "ra" / "nghe-thu.html").read_text(encoding="utf-8")
        self.assertIn('src="ding.wav"', html)
        self.assertNotIn("tien.wav", html)

    def test_ten_sai_tra_loi(self):
        self.assertEqual(self.chay("--ra", str(self.tmp), "--chi", "khong-co", "--xem").returncode, 2)


if __name__ == "__main__":
    unittest.main()

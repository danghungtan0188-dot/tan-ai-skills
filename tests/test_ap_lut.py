"""LUT tu lam: .cube dung thu tu, ap LUT cho mau khop bo loc goc, --manh tron dung, khong ghi de file vao."""

import contextlib
import io
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np
from PIL import Image

GOC = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(GOC / "tai-nguyen"))

import ap_lut as al  # noqa: E402

CO_FFMPEG = shutil.which("ffmpeg") is not None


def doc(p):
    return np.asarray(Image.open(p).convert("RGB"), dtype=float)


class ApLut(unittest.TestCase):
    def setUp(self):
        self._td = tempfile.TemporaryDirectory()
        self.td = Path(self._td.name)

    def tearDown(self):
        self._td.cleanup()

    def test_cong_thuc_chi_dung_filter_doi_mau(self):
        ct = al.cong_thuc()
        self.assertGreaterEqual(len(ct), 20)
        for k, v in ct.items():
            self.assertTrue(v["n"] and v["f"], k)
            for cam in ("vignette", "noise", "blur", "unsharp", "scale", "crop"):
                self.assertNotIn(cam, v["f"], f"{k}: {cam} khong phai loc mau tung diem, LUT khong chua duoc")

    def test_hald_sang_cube_dung_thu_tu(self):
        n = 4                                    # Hald muc 2: 4x4x4 = 64 diem, anh 8x8
        i = np.arange(64)
        r, g, b = i % n, (i // n) % n, i // (n * n)
        Image.fromarray((np.stack([r, g, b], 1) * 85).astype("uint8").reshape(8, 8, 3)).save(self.td / "h.png")
        al.hald_sang_cube(self.td / "h.png", self.td / "h.cube", "thu", "")
        dong = (self.td / "h.cube").read_text().splitlines()
        self.assertIn("LUT_3D_SIZE 4", dong)
        so = [x for x in dong if x[:1].isdigit()]
        self.assertEqual(len(so), 64)
        self.assertEqual(so[1], "0.333333 0.000000 0.000000")   # r chay nhanh nhat
        self.assertEqual(so[4], "0.000000 0.333333 0.000000")

    @unittest.skipUnless(CO_FFMPEG, "can ffmpeg")
    def test_lut_khop_bo_loc_goc(self):
        src = al.anh_thu(self.td / "goc.png")
        for ten in ("ban-tin", "dien-anh", "den-trang", "phim-cu", "nang-chieu"):
            with self.subTest(lut=ten):
                subprocess.run(al.lenh(src, self.td / "x.png", al.tim_lut(ten), 1.0), check=True)
                subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-vf",
                                f"{al.cong_thuc()[ten]['f']},format=rgb24", "-frames:v", "1", str(self.td / "y.png")], check=True)
                lech = np.abs(doc(self.td / "x.png") - doc(self.td / "y.png")).mean()
                self.assertLess(lech, 2.5, f"LUT lech bo loc goc {lech:.2f}/255")
                self.assertGreater(np.abs(doc(self.td / "x.png") - doc(src)).mean(), 1, "LUT khong doi gi")

    @unittest.skipUnless(CO_FFMPEG, "can ffmpeg")
    def test_manh_tron_giua_goc_va_lut(self):
        src = al.anh_thu(self.td / "goc.png")
        anh = {}
        for m in (0.0, 0.5, 1.0):
            subprocess.run(al.lenh(src, self.td / f"{m}.png", al.tim_lut("den-trang"), m), check=True)
            anh[m] = doc(self.td / f"{m}.png")
        self.assertLess(np.abs(anh[0.0] - doc(src)).mean(), 1.5)
        self.assertLess(np.abs(anh[0.5] - (anh[0.0] + anh[1.0]) / 2).mean(), 1.5)

    def test_khong_ghi_de_va_xem_khong_chay(self):
        f = self.td / "a.jpg"
        f.write_bytes(b"x")
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            al.main([str(f), str(f), "--lut", "am"])
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertEqual(al.main([str(f), str(self.td / "b.jpg"), "--lut", "am", "--manh", "0.6", "--xem"]), 0)
        self.assertIn("all_opacity=0.600", out.getvalue())
        self.assertFalse((self.td / "b.jpg").exists())


if __name__ == "__main__":
    unittest.main()

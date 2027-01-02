"""Dai lua vang (motion-graphics-tan) va chuyen canh giu nguyen do dai (hieu-ung-video), rut tu phong su Cong an xa 02/01/2027."""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

try:
    import cv2
    import numpy as np
except ImportError:
    raise unittest.SkipTest("may chua co opencv")

REPO = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(REPO / "skills" / "motion-graphics-tan" / "scripts"), str(REPO / "skills" / "hieu-ung-video" / "scripts")]
import chuyen_canh_giu_dai as cc  # noqa: E402
import lua_vang as lv  # noqa: E402


def canh(f: Path, mau: str, khung=30, co="320x180"):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"color={mau}:s={co}:r=25", "-frames:v", str(khung),
                    "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p", str(f)], check=True)


class TestLuaVang(unittest.TestCase):
    def test_moi_hat_mot_chuyen_dong_va_hai_hat_lien_nhau_chay_nguoc_chieu(self):
        ds = [lv.kieu(i) for i in range(1, 31)]
        self.assertEqual(len({(z["vong"], z["bien"], z["cuon"], z["pha"]) for z in ds}), 30)
        self.assertEqual(lv.kieu(5), lv.kieu(5))
        for a, b in zip(ds, ds[1:]):
            self.assertLess(a["vong"] * b["vong"], 0)

    def test_lua_nam_dung_goc_khong_vao_giua_khung(self):
        for goc, guong in (("tren", False), ("tren", True), ("duoi", False)):
            a = lv.khung(60, lv.kieu(3, goc, guong))[..., 3]
            co = {"tl": a[:540, :960], "tr": a[:540, 960:], "bl": a[540:, :960], "br": a[540:, 960:]}
            can = {("tren", False): "tl", ("tren", True): "tr", ("duoi", False): "br"}[goc, guong]
            self.assertGreater(co[can].mean(), 5)
            for ten, x in co.items():
                if ten != can:
                    self.assertLess(x.mean(), co[can].mean() * .35, (goc, guong, ten))
            self.assertLess(a[430:650, 760:1160].mean(), 3)   # vung giua de cho mat nguoi

    def test_lua_co_chuyen_dong_va_hien_mo_dan(self):
        z = lv.kieu(2, "tren")
        self.assertGreater(np.abs(lv.khung(50, z)[..., 3].astype(int) - lv.khung(62, z)[..., 3]).mean(), .5)
        self.assertLess(lv.do_dam(0, 100), .2)
        self.assertEqual(lv.do_dam(50, 100), 1)
        self.assertLess(lv.do_dam(99, 100), .1)

    def test_gan_vao_canh_giu_so_khung_va_khong_ghi_de_goc(self):
        with tempfile.TemporaryDirectory() as d:
            f, r = Path(d) / "a.mp4", Path(d) / "ra.mp4"
            canh(f, "navy", 12)
            self.assertEqual(lv.main(["--gan", str(f), "--ra", str(r), "--goc", "tren", "--hat", "2"]), 0)
            self.assertEqual(int(cv2.VideoCapture(str(r)).get(7)), 12)
            with self.assertRaises(SystemExit):
                lv.main(["--gan", str(f), "--ra", str(f)])


class TestChuyenCanhGiuDai(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.d = Path(self._tmp.name)
        (self.d / "v").mkdir()
        for ten, mau in (("a", "red"), ("b", "blue"), ("c", "green")):
            canh(self.d / "v" / f"{ten}.mp4", mau)

    def tearDown(self):
        self._tmp.cleanup()

    def chay(self, *a):
        return cc.main([str(self.d / "v"), str(self.d / "r"), *a])

    def test_so_khung_tung_canh_khong_doi_va_mau_chuyen_dan(self):
        self.assertEqual(self.chay("--canh", "a", "b", "c", "--kieu", "mo", "cat"), 0)
        for t in "abc":
            self.assertEqual(int(cv2.VideoCapture(str(self.d / "r" / f"{t}.mp4")).get(7)), 30, t)
        v = cv2.VideoCapture(str(self.d / "r" / "a.mp4"))
        k = []
        while True:
            ok, g = v.read()
            if not ok:
                break
            k.append(g.mean((0, 1)))
        self.assertGreater(k[21][2], 200)            # truoc cho noi: van do
        self.assertLess(k[21][0], 20)
        self.assertGreater(k[29][0], 60)             # cuoi canh: xanh da tron vao
        b = cv2.VideoCapture(str(self.d / "r" / "b.mp4"))
        b.set(1, 29)
        self.assertLess(b.read()[1].mean((0, 1))[1], 20)   # cho noi "cat": khong tron mau canh c

    def test_moi_kieu_bat_dau_gan_canh_cu_ket_thuc_gan_canh_moi(self):
        a, b = np.zeros((90, 160, 3), np.uint8) + np.uint8([0, 0, 200]), np.zeros((90, 160, 3), np.uint8) + np.uint8([200, 0, 0])
        for k in cc.KIEU:
            dau, cuoi = cc.tron(k, a, b, .5 / 16).astype(int), cc.tron(k, a, b, 15.5 / 16).astype(int)
            self.assertLess(np.abs(dau - a).mean(), 15, k)
            self.assertLess(np.abs(cuoi - b).mean(), 15, k)

    def test_bao_loi_dau_vao(self):
        self.assertEqual(self.chay("--canh", "a", "z"), 1)
        self.assertEqual(self.chay("--canh", "a", "b", "--kieu", "la"), 1)
        self.assertEqual(self.chay("--canh", "a", "b", "c", "--kieu", "mo", "mo", "mo"), 1)
        canh(self.d / "v" / "n.mp4", "red", 10)
        self.assertEqual(self.chay("--canh", "a", "n"), 1)
        self.assertEqual(self.chay("--canh", "a", "b", "--xem"), 0)
        self.assertFalse((self.d / "r").exists())
        self.assertEqual(cc.main([str(self.d / "v"), str(self.d / "v"), "--canh", "a", "b"]), 1)


if __name__ == "__main__":
    unittest.main()

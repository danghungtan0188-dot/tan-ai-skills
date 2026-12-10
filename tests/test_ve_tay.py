"""Ve tay tu anh (hieu-ung-video/scripts/ve_tay.py).

Luat net muc: diem toi (adaptiveThreshold) la muc; o 10 px co muc moi vao duong but; duong but di qua moi o
dung mot lan; tat dinh.
Luat vung: moi diem anh thuoc vung dau tien phu no; vung tru vung sau va vung "che" cua chinh no -> vung chua toi
luot luon trong (mau giay); vung ngoai anh, thoi gian chong nhau, dai <= 0 -> loi ro, exit 2.
Luat thoi gian: 2/3 thoi gian vung ve net, 1/3 to mau; xong vung thi vung do dung mau anh goc; giu khung cuoi
>= 0,8 s; khong co vung -> ca anh mot vung. Khung ra giu ti le anh (them le mau giay), khong keo meo.
"""

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

REPO = Path(__file__).resolve().parents[1]
LENH = REPO / "skills" / "hieu-ung-video" / "scripts" / "ve_tay.py"
sys.path.insert(0, str(LENH.parent))

import ve_tay as vt  # noqa: E402

CO_FFMPEG = shutil.which("ffmpeg") is not None and shutil.which("ffprobe") is not None


def anh_thu(p: Path) -> Path:
    im = Image.new("RGB", (400, 300), (250, 250, 248))
    d = ImageDraw.Draw(im)
    d.rectangle([40, 60, 160, 180], fill=(220, 40, 40), outline=(10, 10, 10), width=4)
    d.ellipse([240, 80, 360, 200], fill=(40, 80, 220), outline=(10, 10, 10), width=4)
    im.save(p)
    return p


def chay(*args):
    return subprocess.run([sys.executable, str(LENH), *map(str, args)], capture_output=True, text=True,
                          encoding="utf-8", errors="replace")


class Co(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.anh = anh_thu(self.tmp / "anh.png")

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)


class TestMucVaDuong(Co):
    def test_ban_do_muc(self):
        mau = np.asarray(Image.open(self.anh).convert("RGB"))
        muc = vt.ban_do_muc(mau)
        self.assertTrue(muc[60:64, 40:160].any())          # vien vuong
        self.assertFalse(muc[10:40, 10:380].any())         # giay trang
        self.assertFalse(muc[100:140, 80:120].any())       # long vuong to dac, khong phai net

    def test_duong_di_qua_moi_o_mot_lan(self):
        mau = np.asarray(Image.open(self.anh).convert("RGB"))
        muc = vt.ban_do_muc(mau)
        mat = np.ones(muc.shape, bool)
        duong = vt.duong_but(muc & mat, 10)
        o = {(int(r), int(c)) for r, c in zip(*np.nonzero(vt.o_co_muc(muc & mat, 10)))}
        self.assertEqual(len(duong), len(set(duong)))
        self.assertEqual(set(duong), o)
        self.assertEqual(duong, vt.duong_but(muc & mat, 10))

    def test_khong_co_muc_thi_duong_rong(self):
        self.assertEqual(vt.duong_but(np.zeros((50, 50), bool), 10), [])


class TestVung(Co):
    def test_mat_na_tru_vung_sau_va_che(self):
        vung = vt.kiem_vung({"vung": [
            {"x": 0, "y": 0, "w": 400, "h": 300, "bat_dau": 0, "dai": 2, "che": [[0, 0, 50, 50]]},
            {"x": 200, "y": 0, "w": 200, "h": 300, "bat_dau": 2, "dai": 2}]}, (400, 300))
        m = vt.mat_na(vung, (300, 400), lambda x, y: (x, y), 1.0)
        self.assertFalse(m[0][:, 200:].any())
        self.assertFalse(m[0][:50, :50].any())
        self.assertTrue(m[0][100:, :200].all())
        self.assertTrue(m[1][:, 200:].all())
        self.assertFalse((m[0] & m[1]).any())

    def test_vung_ngoai_anh_bao_loi(self):
        with self.assertRaises(ValueError):
            vt.kiem_vung({"vung": [{"x": 350, "y": 0, "w": 100, "h": 50, "bat_dau": 0, "dai": 1}]}, (400, 300))

    def test_thoi_gian_chong_nhau_bao_loi(self):
        with self.assertRaises(ValueError):
            vt.kiem_vung({"vung": [{"x": 0, "y": 0, "w": 100, "h": 100, "bat_dau": 0, "dai": 3},
                                   {"x": 100, "y": 0, "w": 100, "h": 100, "bat_dau": 2, "dai": 1}]}, (400, 300))

    def test_dai_khong_duong_bao_loi(self):
        with self.assertRaises(ValueError):
            vt.kiem_vung({"vung": [{"x": 0, "y": 0, "w": 10, "h": 10, "bat_dau": 0, "dai": 0}]}, (400, 300))

    def test_khong_co_vung_thi_ca_anh(self):
        vung = vt.kiem_vung(None, (400, 300), giay=6)
        self.assertEqual(len(vung), 1)
        self.assertEqual((vung[0]["x"], vung[0]["y"], vung[0]["w"], vung[0]["h"]), (0, 0, 400, 300))
        self.assertAlmostEqual(vung[0]["bat_dau"] + vung[0]["dai"], 5.0)


class TestKhung(Co):
    def test_giu_ti_le(self):
        tl, (ox, oy, s) = vt.dat_anh((400, 300), (1920, 1080))
        self.assertEqual(tl, (1440, 1080))
        self.assertEqual((ox, oy), (240, 0))
        self.assertAlmostEqual(s, 3.6)

    def test_cac_khung(self):
        vung = [{"x": 0, "y": 0, "w": 200, "h": 300, "bat_dau": 0.0, "dai": 1.5, "che": []},
                {"x": 200, "y": 0, "w": 200, "h": 300, "bat_dau": 1.5, "dai": 1.5, "che": []}]
        ve = vt.Ve(self.anh, vung, (400, 300), fps=20)
        self.assertGreaterEqual(ve.tong, 3.0 + 0.8)
        giay = ve.giay_nen
        khung = {}
        for k, fr in ve.cac_khung(but=False):
            khung[k] = fr.copy()                            # bo sinh dung lai bo dem
        self.assertEqual(len(khung), round(ve.tong * 20))
        giua = khung[10]                                    # 0,5 s: vung 1 dang ve net
        self.assertTrue((giua[:, 220:] == giay).all())      # vung 2 chua toi luot: trang
        self.assertTrue((giua[:, :200] == vt.MUC).all(axis=-1).any())
        xong1 = khung[31]                                   # 1,55 s: vung 1 da xong mau
        goc = ve.mau
        self.assertLess(np.abs(xong1[:, :200].astype(int) - goc[:, :200]).mean(), 1.0)
        cuoi = khung[len(khung) - 1]
        self.assertLess(np.abs(cuoi.astype(int) - goc).mean(), 1.0)

    def test_canh_bao_chi_tinh_cho_co_hinh(self):
        """Nen giay trong khong tinh; hinh nam ngoai moi vung thi phai bao."""
        chi_vuong = [{"x": 30, "y": 50, "w": 140, "h": 140, "bat_dau": 0.0, "dai": 1.0, "che": []}]
        self.assertGreater(vt.Ve(self.anh, chi_vuong, (400, 300), fps=10).chua_phu, 0.3)   # thieu hinh tron
        hai = chi_vuong + [{"x": 230, "y": 70, "w": 140, "h": 140, "bat_dau": 1.0, "dai": 1.0, "che": []}]
        self.assertLess(vt.Ve(self.anh, hai, (400, 300), fps=10).chua_phu, 0.01)

    def test_tat_dinh(self):
        vung = vt.kiem_vung(None, (400, 300), giay=2)
        a = [fr.copy() for _, fr in vt.Ve(self.anh, vung, (400, 300), fps=10).cac_khung()]
        b = [fr.copy() for _, fr in vt.Ve(self.anh, vung, (400, 300), fps=10).cac_khung()]
        self.assertTrue(all((x == y).all() for x, y in zip(a, b)))


class TestLenh(Co):
    def test_xem_khong_ghi(self):
        ra = self.tmp / "ra.mp4"
        p = chay(self.anh, "--ra", ra, "--xem")
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertIn("vung", p.stdout.lower())
        self.assertFalse(ra.exists())

    def test_vung_sai_exit_2(self):
        v = self.tmp / "vung.json"
        v.write_text(json.dumps({"vung": [{"x": 0, "y": 0, "w": 900, "h": 10, "bat_dau": 0, "dai": 1}]}))
        p = chay(self.anh, "--ra", self.tmp / "ra.mp4", "--vung", v, "--xem")
        self.assertEqual(p.returncode, 2)
        self.assertIn("LOI", p.stdout + p.stderr)

    @unittest.skipUnless(CO_FFMPEG, "can ffmpeg")
    def test_dung_that(self):
        ra = self.tmp / "ra.mp4"
        p = chay(self.anh, "--ra", ra, "--giay", "2", "--khung", "640x360")
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        info = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json",
                                          str(ra)], capture_output=True, text=True).stdout)
        v = [s for s in info["streams"] if s["codec_type"] == "video"][0]
        self.assertEqual((v["width"], v["height"]), (640, 360))
        self.assertAlmostEqual(float(info["format"]["duration"]), 2.0, delta=0.15)


if __name__ == "__main__":
    unittest.main()

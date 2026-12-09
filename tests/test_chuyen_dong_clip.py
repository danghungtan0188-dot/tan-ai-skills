"""Chuyen dong clip vao/ra/combo (hieu-ung-video/scripts/chuyen_dong_clip.py): du 12 kieu, moi kieu chay that bang ffmpeg ra dung
kich thuoc/so khung, giu tieng, khong ghi de goc, chay kho khong ghi, tat dinh."""

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
LENH = REPO / "skills" / "hieu-ung-video" / "scripts" / "chuyen_dong_clip.py"
sys.path.insert(0, str(LENH.parent))

import chuyen_dong_clip as cdc  # noqa: E402

CO_FFMPEG = shutil.which("ffmpeg") is not None


class TestKieu(unittest.TestCase):
    def test_du_12_kieu(self):
        self.assertEqual((len(cdc.VAO), len(cdc.RA), len(cdc.COMBO)), (6, 4, 2))

    def test_bo_loc_tat_dinh_va_khong_ngau_nhien(self):
        a = cdc.bo_loc("zoom-vao", "mo-den-ra", "rung-tay", 3.0, 0.6, 640, 360, 25)
        self.assertEqual(a, cdc.bo_loc("zoom-vao", "mo-den-ra", "rung-tay", 3.0, 0.6, 640, 360, 25))
        self.assertNotIn("random", a)
        self.assertTrue(a.endswith("[v]"))


@unittest.skipUnless(CO_FFMPEG, "can ffmpeg")
class TestChayThat(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = Path(tempfile.mkdtemp())
        cls.goc = cls.tmp / "goc.mp4"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc2=s=320x180:r=25:d=1.6", "-f", "lavfi", "-i",
                        "sine=f=440:d=1.6", "-shortest", "-c:v", "libx264", "-preset", "ultrafast", "-c:a", "aac", str(cls.goc)], check=True)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def chay(self, *a):
        return subprocess.run([sys.executable, str(LENH), *a], capture_output=True, text=True, encoding="utf-8", check=False)

    def kiem(self, f):
        r = subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-show_entries", "stream=codec_type,width,height,nb_read_frames",
                            "-of", "json", str(f)], capture_output=True, text=True, check=True)
        return json.loads(r.stdout)["streams"]

    def test_moi_kieu_ra_dung_khung_va_giu_tieng(self):
        for nhom, ds in (("--vao", cdc.VAO), ("--ra-kieu", cdc.RA), ("--combo", cdc.COMBO)):
            for k in ds:
                ra = self.tmp / f"{k}.mp4"
                r = self.chay(str(self.goc), str(ra), nhom, k, "--dai", "0.5")
                self.assertEqual(r.returncode, 0, f"{k}: {r.stderr[-400:]}")
                s = self.kiem(ra)
                v = next(x for x in s if x["codec_type"] == "video")
                self.assertEqual((v["width"], v["height"]), (320, 180), k)
                self.assertTrue(38 <= int(v["nb_read_frames"]) <= 41, f"{k}: {v['nb_read_frames']} khung")
                self.assertTrue(any(x["codec_type"] == "audio" for x in s), k)

    def test_xoay_khong_lo_goc_den(self):
        """Clip trang toan khung: khung xoay manh nhat (dau xoay-vao, cuoi xoay-ra) 4 goc van phai trang."""
        trang = self.tmp / "trang.mp4"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "color=c=white:s=320x180:r=25:d=1.6", "-c:v", "libx264",
                        "-preset", "ultrafast", str(trang)], check=True)
        for k, nhom, ss in (("xoay-vao", "--vao", "0"), ("xoay-ra", "--ra-kieu", "1.55")):
            ra = self.tmp / f"goc-{k}.mp4"
            self.assertEqual(self.chay(str(trang), str(ra), nhom, k, "--dai", "0.5").returncode, 0)
            for x, y in ((0, 0), (312, 0), (0, 172), (312, 172)):
                px = subprocess.run(["ffmpeg", "-v", "error", "-ss", ss, "-i", str(ra), "-frames:v", "1", "-vf", f"crop=8:8:{x}:{y}",
                                     "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True, check=True).stdout
                self.assertGreater(sum(px) / len(px), 200, f"{k} goc ({x},{y}) bi den")

    def test_phong_khong_lech_tam(self):
        """zoom-vao: phong quanh TAM -> duong ranh den|trang o x=160 phai dung yen khi khung dang phong.
        (crop chi doc iw luc khoi dong nen cat lech, duong ranh troi sang trai - loi 09/12.)"""
        nua = self.tmp / "nua.mp4"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "color=c=white:s=320x180:r=25:d=1.6", "-vf",
                        "drawbox=x=0:y=0:w=160:h=ih:color=black:t=fill", "-c:v", "libx264", "-preset", "ultrafast", str(nua)], check=True)
        ra = self.tmp / "phong.mp4"
        self.assertEqual(self.chay(str(nua), str(ra), "--vao", "zoom-vao", "--dai", "0.8").returncode, 0)
        for ss in ("0.2", "0.4"):
            for x, toi in ((153, True), (164, False)):
                px = subprocess.run(["ffmpeg", "-v", "error", "-ss", ss, "-i", str(ra), "-frames:v", "1", "-vf", f"crop=3:20:{x}:80",
                                     "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True, check=True).stdout
                tb = sum(px) / len(px)
                self.assertTrue(tb < 60 if toi else tb > 200, f"t={ss} x={x} do sang {tb:.0f}: duong ranh bi troi")

    def test_ghep_vao_ra_combo(self):
        ra = self.tmp / "ghep.mp4"
        r = self.chay(str(self.goc), str(ra), "--vao", "xoay-vao", "--ra-kieu", "truot-ra-trai", "--combo", "ken-burns", "--dai", "0.5")
        self.assertEqual(r.returncode, 0, r.stderr[-400:])
        self.assertTrue(ra.exists())

    def test_xem_khong_ghi(self):
        ra = self.tmp / "khong.mp4"
        r = self.chay(str(self.goc), str(ra), "--vao", "zoom-vao", "--xem")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("ffmpeg", r.stdout)
        self.assertFalse(ra.exists())

    def test_khong_ghi_de_goc_va_kieu_sai(self):
        self.assertEqual(self.chay(str(self.goc), str(self.goc), "--vao", "zoom-vao").returncode, 2)
        self.assertEqual(self.chay(str(self.goc), str(self.tmp / "x.mp4"), "--vao", "khong-co").returncode, 2)

    def test_doan_hieu_ung_dai_hon_clip(self):
        self.assertEqual(self.chay(str(self.goc), str(self.tmp / "y.mp4"), "--vao", "zoom-vao", "--ra-kieu", "zoom-ra", "--dai", "1.0").returncode, 2)


if __name__ == "__main__":
    unittest.main()

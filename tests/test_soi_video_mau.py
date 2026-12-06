"""Hoc phong cach tu video mau (scripts/soi_video_mau.py + docs/hoc-phong-cach.md + /hoc-phong-cach).

Video thu tao bang ffmpeg: 3 canh mau (2 s, 3 s, 1,5 s) + tieng sin -> may phai do dung 3 canh dung do dai.
"""

import importlib.util
import json
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("soi_video_mau", REPO / "scripts" / "soi_video_mau.py")
svm = importlib.util.module_from_spec(spec)
spec.loader.exec_module(svm)


class TestTinhNhip(unittest.TestCase):
    def test_nhip_tu_diem_cat(self):
        n = svm.nhip([2.0, 5.0], 6.5)
        self.assertEqual(n["canh"], [2.0, 3.0, 1.5])
        self.assertEqual((n["so_canh"], n["ngan_nhat"], n["dai_nhat"], n["trung_vi"]), (3, 1.5, 3.0, 2.0))

    def test_khong_co_cat_la_mot_canh(self):
        self.assertEqual(svm.nhip([], 4.0)["canh"], [4.0])

    def test_ti_le(self):
        self.assertEqual(svm.ti_le(1080, 1920), "9:16")
        self.assertEqual(svm.ti_le(1920, 1080), "16:9")
        self.assertEqual(svm.ti_le(1080, 1080), "1:1")


@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "can ffmpeg")
class TestVideoThat(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = Path(tempfile.mkdtemp())
        cls.mau = cls.tmp / "mau.mp4"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "color=red:s=360x640:d=2,format=yuv420p",
                        "-f", "lavfi", "-i", "color=blue:s=360x640:d=3", "-f", "lavfi", "-i", "color=green:s=360x640:d=1.5",
                        "-f", "lavfi", "-i", "sine=f=440:d=6.5", "-filter_complex", "[0:v][1:v][2:v]concat=n=3:v=1[v]",
                        "-map", "[v]", "-map", "3:a", "-r", "25", "-c:v", "libx264", "-preset", "faster", "-crf", "20", "-c:a", "aac",
                        str(cls.mau)], check=True)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def test_xem_khong_ghi_gi(self):
        ra = self.tmp / "kho"
        self.assertEqual(svm.main([str(self.mau), "--ra", str(ra), "--xem"]), 0)
        self.assertFalse(ra.exists())

    def test_do_dung_3_canh_va_viet_phong_cach(self):
        ra = self.tmp / "ra"
        self.assertEqual(svm.main([str(self.mau), "--ra", str(ra)]), 0)
        sd = json.loads((ra / "so-do.json").read_text(encoding="utf-8"))
        self.assertEqual(sd["nhip"]["so_canh"], 3)
        for do, mong in zip(sd["nhip"]["canh"], [2.0, 3.0, 1.5]):
            self.assertAlmostEqual(do, mong, delta=0.1)
        self.assertEqual((sd["thong_so"]["rong"], sd["thong_so"]["cao"]), (360, 640))
        self.assertIsNotNone(sd["do_to"]["lufs"])
        self.assertTrue(list(ra.glob("anh-ghep-*.jpg")))
        self.assertIn("2s/o", (ra / "anh-ghep.txt").read_text(encoding="utf-8"))
        md = (ra / "phong-cach.md").read_text(encoding="utf-8")
        self.assertIn("9:16", md)
        self.assertIn("Nhật ký góp ý", md)
        for yt in ("Nhịp cắt", "Chữ & font", "Màu", "Bố cục", "Chuyển cảnh", "Âm thanh"):
            self.assertIn(yt, md)

    def test_khong_ghi_de_phong_cach_da_dien(self):
        ra = self.tmp / "ra2"
        ra.mkdir()
        (ra / "phong-cach.md").write_text("da dien tay", encoding="utf-8")
        svm.main([str(self.mau), "--ra", str(ra)])
        self.assertEqual((ra / "phong-cach.md").read_text(encoding="utf-8"), "da dien tay")

    def test_thieu_video(self):
        self.assertEqual(svm.main([str(self.tmp / "khong-co.mp4"), "--ra", str(self.tmp / "x")]), 2)


class TestTaiLieuVaLenh(unittest.TestCase):
    def test_lenh_tro_dung_file(self):
        lenh = (REPO / ".claude" / "commands" / "hoc-phong-cach.md").read_text(encoding="utf-8")
        for p in set(re.findall(r"((?:scripts|docs)/[\w./-]+\.(?:py|md))", lenh)):
            with self.subTest(p):
                self.assertTrue((REPO / p).is_file(), p)
        self.assertIn("Dừng lượt", lenh.replace("**", ""))

    def test_tai_lieu_co_luat_chi_de_hoc(self):
        doc = (REPO / "docs" / "hoc-phong-cach.md").read_text(encoding="utf-8")
        self.assertIn("chỉ để học", doc)
        self.assertIn("soi_video_mau.py", doc)


if __name__ == "__main__":
    unittest.main()

"""Hoi quy bai hoc 17/11/2026: do hoa 30 hinh/giay ghep vao ban 25 hinh/giay bi giat ma xem khung tinh khong thay
(skills/bien-tap-video-thong-minh-song-ngu-tan/scripts/kiem_giat_hinh.py)."""

import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills" / "bien-tap-video-thong-minh-song-ngu-tan" / "scripts"))
import kiem_giat_hinh  # noqa: E402


@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "can ffmpeg")
class TestKiemGiatHinh(unittest.TestCase):
    def doan(self, nguon_fps: int) -> list:
        """Hop trang chay ngang 6 s dung o nguon_fps roi doi sang 25 hinh/giay (dung kieu loi da gap)."""
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / f"hop{nguon_fps}.mp4"
            loc = (f"color=c=gray:s=640x360:r={nguon_fps}:d=6[b];color=c=white:s=80x120:r={nguon_fps}:d=6[o];"
                   "[b][o]overlay=x='mod(t*150,560)':y=120,fps=25")
            subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-filter_complex", loc,
                            "-c:v", "libx264", "-preset", "faster", "-pix_fmt", "yuv420p", str(f)], check=True)
            fps = kiem_giat_hinh.fps_video(f)
            return kiem_giat_hinh.gom_doan(kiem_giat_hinh.tim_loi(kiem_giat_hinh.do_lech(f)), fps)

    def test_chuyen_dong_deu_khong_bao(self):
        self.assertEqual(self.doan(25), [])

    def test_bat_30_sang_25_khung_rot(self):
        doan = self.doan(30)
        self.assertTrue(doan, "30 -> 25 phai bi bat")
        self.assertGreater(sum(x["rot"] for x in doan), 0, "phai co khung rot")
        self.assertTrue(all(x["nhip"] for x in doan), "loi do lech fps phai deu nhip")

    def test_bat_24_va_20_sang_25_khung_lap(self):
        for fps in (24, 20):
            doan = self.doan(fps)
            self.assertTrue(doan, f"{fps} -> 25 phai bi bat")
            self.assertGreater(sum(x["lap"] for x in doan), 0, "phai co khung lap")
            self.assertTrue(all(x["nhip"] for x in doan), "loi do lech fps phai deu nhip")

    def test_mot_khung_le_khong_bao(self):
        # chi 1-2 khung la trong chuyen dong deu (vd. vat dung lai that) thi khong bao doan giat
        d = [2.0] * 100
        d[50] = 0.0
        self.assertEqual(kiem_giat_hinh.gom_doan(kiem_giat_hinh.tim_loi(d), 25), [])

    def test_loi_khong_deu_nhip_chi_xem_lai(self):
        # may cam tay: khung la cach quang lung tung -> co doan nhung nhip = None (khong tinh KHONG DAT)
        d = [2.0] * 100
        for i in (20, 31, 34, 47):
            d[i] = 0.0
        doan = kiem_giat_hinh.gom_doan(kiem_giat_hinh.tim_loi(d), 25)
        self.assertEqual(len(doan), 1)
        self.assertIsNone(doan[0]["nhip"])


if __name__ == "__main__":
    unittest.main()

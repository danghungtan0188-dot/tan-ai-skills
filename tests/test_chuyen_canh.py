"""Chuyen canh (hieu-ung-video/scripts/chuyen_canh.py): 27 kieu xfade, noi nhieu clip khac khung/fps/co-khong tieng ra dung do dai,
moi kieu chay that, tieng dong luc chuyen, khong ghi de, chay kho khong ghi, clip qua ngan bi tu choi."""

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
LENH = REPO / "skills" / "hieu-ung-video" / "scripts" / "chuyen_canh.py"
sys.path.insert(0, str(LENH.parent))

import chuyen_canh as cc  # noqa: E402

CO_FFMPEG = shutil.which("ffmpeg") is not None


class TestKieu(unittest.TestCase):
    def test_27_kieu_5_nhom_khong_trung_xfade(self):
        self.assertEqual(len(cc.KIEU), 27)
        self.assertEqual({v[1] for v in cc.KIEU.values()}, set(cc.NHOM))
        xs = [v[0] for v in cc.KIEU.values()]
        self.assertEqual(len(xs), len(set(xs)))

    def test_moc_chuyen(self):
        self.assertEqual(cc.moc([3.0, 2.0, 4.0], 0.5), [2.5, 4.0])

    @unittest.skipUnless(CO_FFMPEG, "can ffmpeg")
    def test_ffmpeg_co_du_kieu(self):
        co = cc.xfade_co()
        self.assertGreater(len(co), 30)  # kiem chinh bo doc: phai doc ra danh sach that, khong rong
        self.assertEqual([k for k, v in cc.KIEU.items() if v[0] not in co], [])


@unittest.skipUnless(CO_FFMPEG, "can ffmpeg")
class TestChayThat(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = Path(tempfile.mkdtemp())
        cls.a, cls.b, cls.c = cls.tmp / "a.mp4", cls.tmp / "b.mp4", cls.tmp / "c.mp4"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc2=s=320x180:r=25:d=1.5", "-f", "lavfi", "-i",
                        "sine=f=440:d=1.5", "-shortest", "-c:v", "libx264", "-preset", "ultrafast", "-c:a", "aac", str(cls.a)], check=True)
        # b: khac khung + fps, khong tieng; c: doc 9:16
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "smptebars=s=640x480:r=30:d=1.2", "-c:v", "libx264",
                        "-preset", "ultrafast", str(cls.b)], check=True)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc=s=180x320:r=25:d=1.3", "-f", "lavfi", "-i",
                        "sine=f=660:d=1.3", "-shortest", "-c:v", "libx264", "-preset", "ultrafast", "-c:a", "aac", str(cls.c)], check=True)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def chay(self, *a):
        return subprocess.run([sys.executable, str(LENH), *map(str, a)], capture_output=True, text=True, encoding="utf-8", check=False)

    def thong_so(self, f):
        r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,width,height:format=duration", "-of", "json", str(f)],
                           capture_output=True, text=True, check=True)
        return json.loads(r.stdout)

    def test_noi_3_clip_khac_nhau(self):
        ra = self.tmp / "noi.mp4"
        r = self.chay(ra, self.a, self.b, self.c, "--kieu-tung", "hoa-tan", "day-trai", "--dai", "0.4")
        self.assertEqual(r.returncode, 0, r.stderr[-600:])
        j = self.thong_so(ra)
        v = next(s for s in j["streams"] if s["codec_type"] == "video")
        self.assertEqual((v["width"], v["height"]), (320, 180))
        self.assertTrue(any(s["codec_type"] == "audio" for s in j["streams"]))
        self.assertAlmostEqual(float(j["format"]["duration"]), 1.5 + 1.2 + 1.3 - 0.8, delta=0.12)

    def test_moi_kieu_chay_that(self):
        for k in cc.KIEU:
            ra = self.tmp / f"k-{k}.mp4"
            r = self.chay(ra, self.a, self.c, "--kieu", k, "--dai", "0.4")
            self.assertEqual(r.returncode, 0, f"{k}: {r.stderr[-300:]}")
            self.assertAlmostEqual(float(self.thong_so(ra)["format"]["duration"]), 2.4, delta=0.12, msg=k)

    def test_tieng_dong_luc_chuyen(self):
        ra = self.tmp / "tieng.mp4"
        r = self.chay(ra, self.b, self.b, "--kieu", "chop-trang", "--dai", "0.4", "--tieng", "whoosh")
        self.assertEqual(r.returncode, 0, r.stderr[-600:])
        self.assertFalse((self.tmp / "tieng.tieng-chuyen.wav").exists())
        # b khong co tieng: am thanh ra phai co tieng whoosh quanh diem chuyen (0,8 s), khong im het
        do = subprocess.run(["ffmpeg", "-v", "info", "-ss", "0.6", "-t", "0.8", "-i", str(ra), "-af", "volumedetect", "-f", "null", "-"],
                            capture_output=True, text=True, check=True).stderr
        dinh = float(do.split("max_volume:")[1].split("dB")[0])
        self.assertGreater(dinh, -40)

    def test_xem_khong_ghi_va_cac_loi(self):
        ra = self.tmp / "khong.mp4"
        r = self.chay(ra, self.a, self.b, "--xem")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertFalse(ra.exists())
        self.assertEqual(self.chay(self.a, self.a, self.b).returncode, 2)                       # ghi de file vao
        self.assertEqual(self.chay(ra, self.a, self.b, "--kieu", "khong-co").returncode, 2)     # kieu sai
        self.assertEqual(self.chay(ra, self.a, self.b, self.c, "--kieu-tung", "mo").returncode, 2)  # thieu kieu
        self.assertEqual(self.chay(ra, self.a, self.b, self.c, "--dai", "0.7").returncode, 2)  # b giua qua ngan (1,2 < 1,5)


if __name__ == "__main__":
    unittest.main()

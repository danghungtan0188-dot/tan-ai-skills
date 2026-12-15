"""May quay ao + tua muot (hieu-ung-video/scripts/may_quay.py): toan hoc moc giay, khung cat khong vuot mep, do dai that, dung tam that,
phong cham khong giat, tua dung cho, chay kho khong ghi, tham so sai bi chan."""

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
LENH = REPO / "skills" / "hieu-ung-video" / "scripts" / "may_quay.py"
sys.path.insert(0, str(LENH.parent))

import may_quay as mq  # noqa: E402

CO_FFMPEG = shutil.which("ffmpeg") is not None


class TestToan(unittest.TestCase):
    def test_khuc_phu_kin_clip(self):
        k = mq.khuc_toc([(1, 2), (2, .5), (4, 1)], 6)
        self.assertAlmostEqual(k[0][0], 0)
        for (a, d, _), (b, _, _) in zip(k, k[1:]):
            self.assertAlmostEqual(a + d, b)
        self.assertAlmostEqual(k[-1][0] + k[-1][1], 6)

    def test_toc_deu_thi_do_dai_chia_dung(self):
        k = mq.khuc_toc([(0, 2)], 6)
        self.assertAlmostEqual(mq.giay_moi(k, 6), 3)
        self.assertAlmostEqual(mq.giay_moi(None, 2.5), 2.5)

    def test_doi_toc_dan_khong_nhay(self):
        v = [x[2] for x in mq.khuc_toc([(0, 3), (2, .5)], 2)]
        self.assertEqual(v, sorted(v, reverse=True))
        self.assertLess(max(a - b for a, b in zip(v, v[1:])), .5)

    def test_khung_cat_luon_trong_hinh(self):
        for z in (1, 1.3, 4):
            for x in (0, .5, 1):
                w, a, b = mq.o_cat(z, x, 1 - x)
                self.assertTrue(0 <= a <= 1 - w + 1e-9 and 0 <= b <= 1 - w + 1e-9)

    def test_moi_kieu_ra_moc_hop_le(self):
        for k in mq.KIEU:
            mq.kiem_moc(k, mq.kieu_quay(k, 8, 4, (.6, .4)), 8)
        for k in mq.NHIP:
            mq.kiem_moc(k, mq.kieu_toc(k, 8, 4), 8)

    def test_moc_sai_bi_chan(self):
        for s in ("0-2", "a:1", "0:1@5"):
            with self.assertRaises(ValueError):
                mq.doc_toc(s)
        with self.assertRaises(ValueError):
            mq.doc_quay("0:1@50")
        with self.assertRaises(ValueError):
            mq.kiem_moc("x", [(2, 1), (1, 1)], 5)
        with self.assertRaises(ValueError):
            mq.kiem_moc("x", [(9, 1)], 5)


@unittest.skipUnless(CO_FFMPEG, "can ffmpeg")
class TestChayThat(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = Path(tempfile.mkdtemp())
        # nen den; o trang 24x24 tam (240, 60) = 75%, 33,3%; do sang khung tang theo giay o dai duoi (de doc lai giay goc)
        cls.goc = cls.ve("goc.mp4", "drawbox=x=228:y=48:w=24:h=24:color=white:t=fill", True)
        cls.giay = cls.tmp / "giay.mp4"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "color=c=black:s=64x64:r=25:d=4,format=gray,geq=lum='20+T*50'",
                        "-pix_fmt", "yuv420p", "-c:v", "libx264", "-crf", "10", str(cls.giay)], check=True)

    @classmethod
    def ve(cls, ten, loc, tieng=False):
        f = cls.tmp / ten
        am = ["-f", "lavfi", "-i", "sine=f=440:d=4"] if tieng else []
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "color=c=black:s=320x180:r=25:d=4", *am, "-vf", loc,
                        "-c:v", "libx264", "-crf", "12", "-preset", "ultrafast", *(["-c:a", "aac", "-shortest"] if tieng else []), str(f)], check=True)
        return f

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def chay(self, *a, ma=0):
        r = subprocess.run([sys.executable, str(LENH), *map(str, a)], capture_output=True, text=True, encoding="utf-8", check=False)
        self.assertEqual(r.returncode, ma, r.stdout + r.stderr[-600:])
        return r.stdout

    def tt(self, f):
        r = subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-show_entries", "stream=codec_type,width,height,nb_read_frames,duration",
                            "-of", "json", str(f)], capture_output=True, text=True, check=True)
        s = json.loads(r.stdout)["streams"]
        return next(x for x in s if x["codec_type"] == "video"), next((x for x in s if x["codec_type"] == "audio"), None)

    def xam(self, f, khung=None):
        """list cac khung xam (bytes)."""
        v, _ = self.tt(f)
        n = v["width"] * v["height"]
        d = subprocess.run(["ffmpeg", "-v", "error", "-i", str(f), "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True, check=True).stdout
        ds = [d[i:i + n] for i in range(0, len(d), n)]
        return (ds if khung is None else ds[khung]), v["width"]

    def tam(self, b, w):
        """trong tam vung sang (x, y) va tong sang."""
        sx = sy = s = 0
        for i, p in enumerate(b):
            if p > 40:
                s += p
                sx += p * (i % w)
                sy += p * (i // w)
        return sx / s, sy / s, s

    def test_toi_dich_dua_muc_tieu_ve_giua(self):
        ra = self.tmp / "dich.mp4"
        self.chay(self.goc, ra, "--kieu", "toi-dich", "--tam", "70,40", "--moc", "1")
        dau, w = self.xam(ra, 5)
        cuoi, _ = self.xam(ra, 95)
        x0, y0, s0 = self.tam(dau, w)
        x1, y1, s1 = self.tam(cuoi, w)
        self.assertAlmostEqual(x0, 239.5, delta=1)
        self.assertAlmostEqual(y0, 59.5, delta=1)
        # o cat rong .625; tam 70% vuot mep phai nen trai bi keo ve 1 - .625 = .375
        self.assertAlmostEqual(x1, (240 / 320 - .375) * 1.6 * 320 - .5, delta=2)
        self.assertAlmostEqual(y1, (60 / 180 - .0875) * 1.6 * 180 - .5, delta=2)
        self.assertAlmostEqual(s1 / s0, 1.6 ** 2, delta=.25)

    def test_phong_cham_khong_giat(self):
        """tam o trang phai di deu: khong co khung dung yen roi nhay ca pixel nhu zoompan."""
        ra = self.tmp / "cham.mp4"
        self.chay(self.goc, ra, "--quay", "0:1@50,50 4:1.2@50,50")
        ds, w = self.xam(ra)
        x = [self.tam(b, w)[0] for b in ds[30:70:4]]
        buoc = [b - a for a, b in zip(x, x[1:])]
        self.assertTrue(all(b > 0.2 for b in buoc), buoc)
        self.assertLess(max(buoc) - min(buoc), .45, buoc)

    def test_tua_dung_do_dai_va_dung_cho(self):
        ra = self.tmp / "tua.mp4"
        toc = [(1, 2), (2, .5)]
        out = self.chay(self.giay, ra, "--toc", "1:2 2:0.5")
        k = mq.khuc_toc(toc, 4)
        T2 = mq.giay_moi(k, 4)
        self.assertIn(f"{T2:.2f}s", out)
        ds, _ = self.xam(ra)
        self.assertAlmostEqual(len(ds) / 25, T2, delta=.06)
        for goc in (.5, 1.5, 3):
            i = round(mq.giay_moi(k, goc) * 25)
            sang = sum(ds[i]) / len(ds[i])
            self.assertAlmostEqual((sang - 20) / 50, goc, delta=.15, msg=f"giay goc {goc}")

    def test_tieng(self):
        ra = self.tmp / "t1.mp4"
        self.chay(self.goc, ra, "--kieu", "day-cham")
        self.assertIsNotNone(self.tt(ra)[1])
        self.assertIn("bo tieng", self.chay(self.goc, ra, "--nhip", "nhanh-cham"))
        self.assertIsNone(self.tt(ra)[1])
        self.chay(self.goc, ra, "--nhip", "nhanh-cham", "--giu-tieng")
        v, t = self.tt(ra)
        self.assertAlmostEqual(float(v["duration"]), float(t["duration"]), delta=.12)

    def test_co_hinh_ra(self):
        ra = self.tmp / "co.mp4"
        self.chay(self.goc, ra, "--kieu", "keo-lui", "--co", "640x360")
        v, _ = self.tt(ra)
        self.assertEqual((v["width"], v["height"], int(v["nb_read_frames"])), (640, 360, 100))

    def test_luoi_va_chay_kho(self):
        anh, ra = self.tmp / "luoi.jpg", self.tmp / "khong.mp4"
        self.chay(self.goc, "--luoi", anh, "--giay", "1")
        self.assertGreater(anh.stat().st_size, 1000)
        self.assertIn("SE LAM", self.chay(self.goc, ra, "--kieu", "dap", "--xem"))
        self.assertFalse(ra.exists())

    def test_soi_bao_dung_doan_mem(self):
        self.assertEqual(mq.doan_mem([60] * 8 + [40, 40] + [60] * 8, .25), [(2.0, 2.5)])
        self.assertEqual(mq.doan_mem([60] * 20, .25), [])
        f = self.tmp / "mem.mp4"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc2=s=640x360:r=25:d=6", "-vf",
                        "boxblur=6:enable='between(t,3,4)'", "-c:v", "libx264", "-crf", "12", "-preset", "ultrafast", str(f)], check=True)
        anh = self.tmp / "soi.jpg"
        out = self.chay(f, "--soi", anh)
        self.assertGreater(anh.stat().st_size, 1000)
        self.assertEqual(out.count("CHU Y"), 1, out)
        self.assertIn("tu 3.", out)

    def test_net_tu_dat_khi_phong_to(self):
        ra = self.tmp / "n.mp4"
        self.assertIn("unsharp", self.chay(self.goc, ra, "--kieu", "toi-dich", "--moc", "1", "--xem"))
        self.assertNotIn("unsharp", self.chay(self.goc, ra, "--kieu", "day-cham", "--xem"))

    def test_tham_so_sai(self):
        ra = self.tmp / "sai.mp4"
        for a in (["--toc", "0:99"], ["--quay", "0:0.5@50,50"], ["--kieu", "toi-dich", "--moc", "3.9"], ["--kieu", "dap", "--moc", "9"],
                  ["--kieu", "dap", "--tam", "x"], ["--toc", "0:1", "--nhip", "tua-giua"], []):
            self.chay(self.goc, ra, *a, ma=2)
        self.chay(self.goc, self.goc, "--kieu", "dap", ma=2)
        self.assertFalse(ra.exists())


if __name__ == "__main__":
    unittest.main()

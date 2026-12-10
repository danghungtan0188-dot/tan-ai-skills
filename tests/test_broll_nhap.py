"""Ban nhap B-roll (bien-tap-video-thong-minh-song-ngu-tan/scripts/broll_nhap.py).

Luat chon: tu khoa co dau khop dung dau, khong dau khop ban bo dau, dung ranh gioi tu; moi canh kho dung mot lan;
hai canh lien nhau khac nguon; canh kho phai du dai; tat dinh.
Luat ban nhap: moi doan kich ban mot canh theo thu tu; canh co clip -> clip toan khung; canh thieu -> the co ly do va
nhan can quay; chon duoc ma chua co file -> thieu "khong-co-file"; video ra dai dung tong canh; giong (neu co) dung cho;
--xem khong ghi; so nhan sai -> bao loi ro, exit 2; danh sach thieu ghi ra file .md.
"""

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
LENH = REPO / "skills" / "bien-tap-video-thong-minh-song-ngu-tan" / "scripts" / "broll_nhap.py"
sys.path.insert(0, str(LENH.parent))

import broll_nhap as bn  # noqa: E402

CO_FFMPEG = shutil.which("ffmpeg") is not None
TU_KHOA = {"song-nuoc": ["kênh", "sông"], "nong-nghiep": ["lúa", "nong dan"], "le-hoi": ["lễ hội"], "hop": ["họp"]}
SO_NHAN = [{"nguon": "kenh-1", "tu": 0, "den": 20, "nhan": ["song-nuoc"]},
           {"nguon": "kenh-2", "tu": 0, "den": 20, "nhan": ["song-nuoc"]},
           {"nguon": "lua-ngan", "tu": 0, "den": 1, "nhan": ["nong-nghiep"]},
           {"nguon": "khong-file", "tu": 0, "den": 20, "nhan": ["le-hoi"]}]


def canh(*loi, dai=2.0):
    return [{"so": i, "dai": dai, "loi": t} for i, t in enumerate(loi, 1)]


class TestKhop(unittest.TestCase):
    def test_dau_va_ranh_gioi_tu(self):
        self.assertEqual(bn.khop_nhan("Cuộc họp sáng nay", TU_KHOA), ["hop"])
        self.assertEqual(bn.khop_nhan("Hợp tác xã", TU_KHOA), [])           # co dau: hop != hợp
        self.assertEqual(bn.khop_nhan("Nông dân ra đồng", TU_KHOA), ["nong-nghiep"])  # khong dau khop ban bo dau
        self.assertEqual(bn.khop_nhan("Kênhh lạ", TU_KHOA), [])             # ranh gioi tu
        self.assertEqual(bn.khop_nhan("Lúa bên dòng kênh", TU_KHOA), ["nong-nghiep", "song-nuoc"])  # theo vi tri

    def test_kiem_so_nhan(self):
        with self.assertRaises(ValueError):
            bn.kiem_so_nhan({"canh": [{"nguon": "../x", "tu": 0, "den": 2, "nhan": ["hop"]}]}, TU_KHOA)
        with self.assertRaises(ValueError):
            bn.kiem_so_nhan({"canh": [{"nguon": "a", "tu": 3, "den": 2, "nhan": ["hop"]}]}, TU_KHOA)
        with self.assertRaises(ValueError):
            bn.kiem_so_nhan({"canh": [{"nguon": "a", "tu": 0, "den": 2, "nhan": ["khong-co"]}]}, TU_KHOA)


class TestChon(unittest.TestCase):
    def test_khac_nguon_lien_ke_va_ly_do(self):
        kq = bn.chon(canh("Dòng kênh.", "Con sông.", "Đồng lúa.", "Hôm nay trời đẹp."), SO_NHAN, TU_KHOA, {})
        self.assertEqual(kq["chon"][1]["nguon"], "kenh-1")
        self.assertEqual(kq["chon"][2]["nguon"], "kenh-2")
        self.assertEqual({t["so"]: t["ly_do"] for t in kq["thieu"]}, {3: "ngan", 4: "khong-tu-khoa"})

    def test_tat_dinh(self):
        ds = canh("Dòng kênh.", "Con sông.", "Lễ hội.")
        self.assertEqual(bn.chon(ds, SO_NHAN, TU_KHOA, {}), bn.chon(ds, list(reversed(SO_NHAN)), TU_KHOA, {}))


class TestKeHoach(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        (self.tmp / "kenh-1.MP4").write_bytes(b"x")   # duoi hoa van tim duoc

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_phan_loai(self):
        ds = canh("Dòng kênh.", "Trời đẹp.", "Đồng lúa.", "Lễ hội.")
        kh = bn.ke_hoach(ds, bn.chon(ds, SO_NHAN, TU_KHOA, {}), {}, TU_KHOA, self.tmp)
        self.assertEqual([k["so"] for k in kh], [1, 2, 3, 4])
        self.assertEqual((kh[0]["loai"], kh[0]["nguon"]), ("clip", "kenh-1"))
        self.assertEqual((kh[1]["loai"], kh[1]["ly_do"], kh[1]["nhan"]), ("thieu", "khong-tu-khoa", []))
        self.assertEqual((kh[2]["ly_do"], kh[2]["nhan"]), ("ngan", ["nong-nghiep"]))
        self.assertEqual(kh[3]["ly_do"], "khong-co-file")

    def test_canh_tu_dien(self):
        (self.tmp / "tu-chon.mp4").write_bytes(b"x")
        ds = canh("Trời đẹp.")
        da_co = {"1": {"nguon": "tu-chon", "tu": 4, "den": 9}}
        kh = bn.ke_hoach(ds, bn.chon(ds, SO_NHAN, TU_KHOA, da_co), da_co, TU_KHOA, self.tmp)
        self.assertEqual((kh[0]["loai"], kh[0]["nguon"], kh[0]["tu"]), ("clip", "tu-chon", 4))


@unittest.skipUnless(CO_FFMPEG, "can ffmpeg")
class TestDungThat(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = Path(tempfile.mkdtemp())
        t = cls.tmp
        (t / "clip").mkdir()
        (t / "giong").mkdir()
        (t / "kich-ban.txt").write_text("Dòng kênh mùa khô.\n\nĐồng lúa nứt nẻ vì thiếu nước ngọt.\n", encoding="utf-8")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc2=s=640x360:r=25:d=12", "-c:v", "libx264",
                        "-preset", "ultrafast", str(t / "clip" / "kenh-1.mp4")], check=True)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "sine=f=440:d=1.5", str(t / "giong" / "doan-01.wav")], check=True)
        (t / "nhan.json").write_text(json.dumps({"canh": SO_NHAN}), encoding="utf-8")
        (t / "tk.json").write_text(json.dumps({"nhan": TU_KHOA}), encoding="utf-8")

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def chay(self, ra, *them):
        t = self.tmp
        return subprocess.run([sys.executable, str(LENH), "--kich-ban", str(t / "kich-ban.txt"), "--clip", str(t / "clip"),
                               "--so-nhan", str(t / "nhan.json"), "--tu-khoa", str(t / "tk.json"), "--giong", str(t / "giong"),
                               "--ra", str(ra), *them], capture_output=True, text=True, encoding="utf-8", check=False)

    def test_xem_khong_ghi(self):
        ra = self.tmp / "xem.mp4"
        r = self.chay(ra, "--xem")
        self.assertEqual(r.returncode, 0, r.stderr[-500:])
        self.assertIn("THIEU", r.stdout)
        self.assertFalse(ra.exists())
        self.assertFalse(ra.with_suffix(".thieu.md").exists())

    def test_storyboard(self):
        """--chi-storyboard: chi ra <ra>.storyboard.png (luoi moi o mot canh), khong dung video."""
        ra = self.tmp / "sb.mp4"
        r = self.chay(ra, "--chi-storyboard")
        self.assertEqual(r.returncode, 0, r.stderr[-500:])
        self.assertFalse(ra.exists())
        sb = ra.with_suffix(".storyboard.png")
        from PIL import Image
        im = Image.open(sb).convert("RGB")
        self.assertEqual(im.width, bn.SB_COT * bn.SB_W)                     # 2 canh, luoi SB_COT cot
        self.assertEqual(im.height, bn.SB_TIEU_DE + bn.SB_H)                # mot hang
        o1 = im.crop((40, bn.SB_TIEU_DE + 40, bn.SB_W - 40, bn.SB_TIEU_DE + 120)).getcolors(1 << 20)
        self.assertGreater(len(o1), 50, "o canh 1 phai la anh clip (nhieu mau), khong phai o trong")
        r_, g_, _ = im.getpixel((bn.SB_W + bn.SB_W // 2, bn.SB_TIEU_DE + 3))   # o canh 2: vach do the THIEU
        self.assertGreater(r_, 150)
        self.assertLess(g_, 90)

    def test_chu_storyboard_khong_tran_o(self):
        """Loi dai cat 2 dong + ' …': moi dong phai vua o (cach cat ngay - chi them ' …' - tung tran sang o ben)."""
        import random

        from PIL import Image, ImageDraw
        d = ImageDraw.Draw(Image.new("RGB", (10, 10)))
        f = bn._font(bn.FONT_THUONG, 19)
        rong = bn.SB_W - 24
        tu = "tại khu vực trung tâm và phía đông Thái Bình Dương tăng cao bất thường nguồn nước ngọt hạn mặn".split()
        rng, cat_ngay_tran = random.Random(3), 0
        for _ in range(200):
            chu = " ".join(rng.choice(tu) for _ in range(rng.randint(30, 60)))
            ra = bn.hai_dong(d, chu, f, rong)
            self.assertLessEqual(len(ra), 2)
            for s in ra:
                self.assertLessEqual(d.textlength(s, font=f), rong, s)
            ds = bn._xuong_dong(d, chu, f, rong)
            cat_ngay_tran += d.textlength(ds[1].rstrip(" ,.") + " …", font=f) > rong
        self.assertGreater(cat_ngay_tran, 0, "bo du lieu phai co ca truong hop cach cat ngay bi tran")

    def test_dung_that_co_storyboard(self):
        ra = self.tmp / "co-sb.mp4"
        self.assertEqual(self.chay(ra).returncode, 0)
        self.assertTrue(ra.with_suffix(".storyboard.png").exists())

    def test_so_nhan_sai_bao_loi(self):
        sai = self.tmp / "sai.json"
        sai.write_text(json.dumps({"canh": [{"nguon": "a", "tu": 5, "den": 1, "nhan": ["hop"]}]}), encoding="utf-8")
        t = self.tmp
        r = subprocess.run([sys.executable, str(LENH), "--kich-ban", str(t / "kich-ban.txt"), "--clip", str(t / "clip"), "--so-nhan",
                            str(sai), "--tu-khoa", str(t / "tk.json"), "--ra", str(t / "x.mp4")],
                           capture_output=True, text=True, encoding="utf-8", check=False)
        self.assertEqual(r.returncode, 2)
        self.assertIn("so nhan", r.stdout + r.stderr)

    def test_dung_that(self):
        ra = self.tmp / "nhap.mp4"
        r = self.chay(ra)
        self.assertEqual(r.returncode, 0, r.stderr[-800:])
        kh = json.loads(ra.with_suffix(".ke-hoach.json").read_text(encoding="utf-8"))
        self.assertEqual([k["loai"] for k in kh], ["clip", "thieu"])
        self.assertAlmostEqual(kh[0]["dai"], 1.5 + bn.DEM_TRUOC + bn.DEM_SAU, delta=0.05)   # do theo giong that
        self.assertIn("Đồng lúa nứt nẻ", ra.with_suffix(".thieu.md").read_text(encoding="utf-8"))
        j = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,width,height:format=duration",
                                       "-of", "json", str(ra)], capture_output=True, text=True, check=True).stdout)
        v = next(s for s in j["streams"] if s["codec_type"] == "video")
        self.assertEqual((v["width"], v["height"]), (1280, 720))
        self.assertAlmostEqual(float(j["format"]["duration"]), sum(k["dai"] for k in kh), delta=0.15)
        # canh 2 la the thieu: vach do tren cung
        px = subprocess.run(["ffmpeg", "-v", "error", "-sseof", "-0.5", "-i", str(ra), "-frames:v", "1", "-vf", "crop=40:6:600:2",
                             "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
        n = len(px) / 3
        self.assertGreater(sum(px[0::3]) / n, 150)
        self.assertLess(sum(px[1::3]) / n, 90)
        # giong canh 1 vao sau DEM_TRUOC giay: truoc do im, sau do co tieng
        def dinh(ss, dai):
            e = subprocess.run(["ffmpeg", "-v", "info", "-ss", str(ss), "-t", str(dai), "-i", str(ra), "-af", "volumedetect", "-f", "null", "-"],
                               capture_output=True, text=True, check=True).stderr
            return float(e.split("max_volume:")[1].split("dB")[0])
        self.assertLess(dinh(0, bn.DEM_TRUOC - 0.1), -60)
        self.assertGreater(dinh(bn.DEM_TRUOC + 0.2, 1.0), -30)


if __name__ == "__main__":
    unittest.main()

"""Khuon video so sanh A-B 9:16 (video-thuyet-minh/scripts/so_sanh_ab.py).

Luat nhip: cau 1 vao luc 0,55 s; cau sau = cau truoc + do dai + 0,32 s (cung ben) hoac 0,42 s (doi ben);
chu cau ra luc bat dau + do dai + 0,25 s; video dai = cau cuoi ket thuc + 1,5 s. Co giong -> do dai that (ffprobe);
chua co -> uoc 0,30 s/tu (toi thieu 1,2 s). Tat dinh.
Luat noi dung: tu khoa danh dau *...*; dau * le -> loi; "ben" chi nhan a | b | ca-hai | (bo trong);
thieu ten A/B hay khong co cau -> bao loi ro, exit 2; chu moi cau vua vung chu (860 px, toi da 3 dong).
Luat hinh: 1080x1920; cau noi ve A -> the A sang, the B mo; tu khoa to mau; --xem khong ghi gi.
"""

import json
import random
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
LENH = REPO / "skills" / "video-thuyet-minh" / "scripts" / "so_sanh_ab.py"
sys.path.insert(0, str(LENH.parent))

import so_sanh_ab as ss  # noqa: E402

CO_FFMPEG = shutil.which("ffmpeg") is not None and shutil.which("ffprobe") is not None

MAU = {
    "kenh": "ATT NEWS",
    "a": {"ten": "Thiên thạch"},
    "b": {"ten": "Sao băng"},
    "loi": [
        {"chu": "Thiên thạch là *đá* rơi xuống đất", "ben": "a"},
        {"chu": "Sao băng là *vệt sáng* trên trời", "ben": "b"},
        {"chu": "Hai thứ *khác nhau* hoàn toàn", "ben": "ca-hai"},
    ],
}


def chay(*args):
    return subprocess.run([sys.executable, str(LENH), *map(str, args)], capture_output=True, text=True,
                          encoding="utf-8", errors="replace")


class TestNhip(unittest.TestCase):
    def test_moc_thoi_gian(self):
        loi = ss.kiem_spec(MAU)["loi"]
        tl = ss.dong_thoi_gian(loi, [2.0, 3.0, 1.5])
        self.assertAlmostEqual(tl["cau"][0]["vao"], 0.55)
        self.assertAlmostEqual(tl["cau"][1]["vao"], 0.55 + 2.0 + 0.42)   # doi ben a -> b
        self.assertAlmostEqual(tl["cau"][2]["vao"], tl["cau"][1]["vao"] + 3.0 + 0.42)
        self.assertAlmostEqual(tl["cau"][0]["ra"], 0.55 + 2.0 + 0.25)
        self.assertAlmostEqual(tl["tong"], tl["cau"][2]["vao"] + 1.5 + 1.5)

    def test_cung_ben_nghi_ngan_hon(self):
        loi = [{"chu": "một", "ben": "a"}, {"chu": "hai", "ben": "a"}]
        tl = ss.dong_thoi_gian(loi, [1.0, 1.0])
        self.assertAlmostEqual(tl["cau"][1]["vao"], 0.55 + 1.0 + 0.32)

    def test_cau_cuoi_giu_den_het(self):
        tl = ss.dong_thoi_gian(ss.kiem_spec(MAU)["loi"], [2.0, 2.0, 2.0])
        self.assertAlmostEqual(tl["cau"][-1]["ra"], tl["tong"])

    def test_uoc_do_dai_khi_chua_co_giong(self):
        self.assertAlmostEqual(ss.uoc_do_dai("một hai ba bốn năm sáu bảy tám chín mười"), 3.0)
        self.assertAlmostEqual(ss.uoc_do_dai("ngắn"), 1.2)

    def test_tat_dinh(self):
        loi = ss.kiem_spec(MAU)["loi"]
        self.assertEqual(ss.dong_thoi_gian(loi, [1.1, 2.2, 3.3]), ss.dong_thoi_gian(loi, [1.1, 2.2, 3.3]))


class TestNoiDung(unittest.TestCase):
    def test_tach_tu_khoa(self):
        self.assertEqual(ss.tach_tu_khoa("Là *đá* rơi *xuống đất*"),
                         [("Là ", False), ("đá", True), (" rơi ", False), ("xuống đất", True)])

    def test_dau_sao_le_bao_loi(self):
        with self.assertRaises(ValueError):
            ss.tach_tu_khoa("Là *đá rơi")

    def test_ben_sai_bao_loi(self):
        sai = json.loads(json.dumps(MAU))
        sai["loi"][0]["ben"] = "c"
        with self.assertRaises(ValueError):
            ss.kiem_spec(sai)

    def test_thieu_ten_bao_loi(self):
        sai = json.loads(json.dumps(MAU))
        del sai["b"]["ten"]
        with self.assertRaises(ValueError):
            ss.kiem_spec(sai)

    def test_khong_co_cau_bao_loi(self):
        sai = json.loads(json.dumps(MAU))
        sai["loi"] = []
        with self.assertRaises(ValueError):
            ss.kiem_spec(sai)

    def test_chu_vua_vung(self):
        rng = random.Random(7)
        tu = ["thiên", "thạch", "sao", "băng", "*vệt sáng*", "rơi", "xuống", "mặt", "đất", "khí", "quyển",
              "Nghìn", "*hai nghìn không trăm hai mươi sáu*", "nhiệt", "độ", "cao"]
        vua = 0
        for _ in range(60):
            cau = " ".join(rng.choice(tu) for _ in range(rng.randint(2, 14)))
            try:
                dong, co = ss.xep_chu(cau)
            except ValueError:          # cau that su qua dai -> bao loi, khong tran
                continue
            vua += 1
            self.assertLessEqual(len(dong), 3, cau)
            f = ss.font(co)
            for d in dong:
                rong = sum(f.getlength(t) for t, _ in d)
                self.assertLessEqual(rong, ss.CHU_W, cau)
        self.assertGreater(vua, 40)

    def test_cau_qua_dai_bao_loi(self):
        with self.assertRaises(ValueError):
            ss.xep_chu(" ".join(["nghiêng"] * 80))


class TestLenh(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.spec = self.tmp / "so-sanh.json"
        self.spec.write_text(json.dumps(MAU, ensure_ascii=False), encoding="utf-8")

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_xem_khong_ghi(self):
        ra = self.tmp / "ra.mp4"
        p = chay(self.spec, "--ra", ra, "--xem")
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertIn("0.55", p.stdout)
        self.assertFalse(ra.exists())

    def test_spec_sai_exit_2(self):
        self.spec.write_text(json.dumps({"a": {"ten": "A"}, "loi": []}), encoding="utf-8")
        p = chay(self.spec, "--ra", self.tmp / "ra.mp4", "--xem")
        self.assertEqual(p.returncode, 2)
        self.assertIn("LOI", p.stdout + p.stderr)

    def test_khung_hinh(self):
        """A dang noi -> the A sang hon the B; tu khoa co mau hong trong vung chu."""
        loi = ss.kiem_spec(MAU)["loi"]
        tl = ss.dong_thoi_gian(loi, [2.0, 2.0, 2.0])
        ve = ss.Ve(ss.kiem_spec(MAU), tl, None)
        im = ve.khung(tl["cau"][0]["vao"] + 1.0)
        self.assertEqual(im.size, (1080, 1920))
        import numpy as np
        a = np.asarray(im.convert("L"))
        trai = a[ss.THE_Y:ss.THE_Y + ss.THE_H, ss.THE_X[0]:ss.THE_X[0] + ss.THE_W].mean()
        phai = a[ss.THE_Y:ss.THE_Y + ss.THE_H, ss.THE_X[1]:ss.THE_X[1] + ss.THE_W].mean()
        self.assertGreater(trai, phai + 3)
        rgb = np.asarray(im)[ss.CHU_Y:ss.CHU_Y + ss.CHU_H]
        hong = (rgb[..., 0] > 200) & (rgb[..., 1] < 120) & (rgb[..., 2] > 120)
        self.assertGreater(int(hong.sum()), 200)

    @unittest.skipUnless(CO_FFMPEG, "can ffmpeg")
    def test_dung_that_co_giong(self):
        giong = self.tmp / "giong"
        giong.mkdir()
        for i, d in enumerate([1.0, 1.4, 0.8], 1):
            subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", f"sine=f=440:d={d}", "-ar", "48000",
                            str(giong / f"loi-{i:02d}.wav")], check=True)
        ra = self.tmp / "ra.mp4"
        p = chay(self.spec, "--ra", ra, "--giong", giong)
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        info = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json",
                                          str(ra)], capture_output=True, text=True).stdout)
        v = [s for s in info["streams"] if s["codec_type"] == "video"][0]
        self.assertEqual((v["width"], v["height"]), (1080, 1920))
        self.assertTrue(any(s["codec_type"] == "audio" for s in info["streams"]))
        mong = 0.55 + 1.0 + 0.42 + 1.4 + 0.42 + 0.8 + 1.5
        self.assertAlmostEqual(float(info["format"]["duration"]), mong, delta=0.15)


if __name__ == "__main__":
    unittest.main()

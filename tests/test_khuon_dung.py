"""Khuon dung chung tu Excel (25/12/2026): dung video khong can AI -- dien du-an.xlsx roi bam lenh.

Phan doc Excel / kiem / tinh lich. Phan dung hinh va tron tieng kiem bang chay that (xem nhat ky).
"""

import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "skills" / "bien-tap-video-thong-minh-song-ngu-tan" / "scripts"))

from khuon_dung import bang  # noqa: E402

MUC_CU = [  # trich lich.py video tri an 23/12/2026
    dict(id="h2", loai="h", dai=2.0, canh=[("C0505", 4.68, 0.55, 1.10, 1.20, .62, .58)],
         khoa=("Những người đi qua", "CHIẾN TRANH", "")),
    dict(id="mo", loai="i", dai=6.0),
    dict(id="v3", loai="t", cau=[3], nen=("C0510", 22.0, 0.5), the="tien"),
    dict(id="s1", loai="s", clip="C0504", vao=0.0, ra=13.44, ban_tep="s1"),
    dict(id="s4", loai="s", clip="C0502", vao=0.0, ra=12.0, ban_tep="s2b", ban_t=1.0, on_dinh=1),
    dict(id="v14", loai="v", cau=[14, 15], canh=[("C0507", 5.5, 0.60, 1.00, 1.10, .50, .40),
                                                ("anh", "C0505", 3.0, 1.45, 1.65, .36, .30)],
         khoa=("Truyền thống", "UỐNG NƯỚC NHỚ NGUỒN", ""), mo_ra=8),
    dict(id="v9", loai="v", cau=[3], canh=[("C0504", 0.0, 0.70, 1.00, 1.08, .50, .35)], bochu="que-huong"),
    dict(id="ket", loai="l", dai=5.0),
]
PD = {3: "1 tỷ 400 triệu đồng.", 14: "Sự đồng hành,", 15: "bồi đắp truyền thống."}


class TestExcel(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.goc = Path(self._tmp.name)
        self.x = self.goc / "du-an.xlsx"

    def tearDown(self):
        self._tmp.cleanup()

    def test_tao_mau_co_3_trang_va_dong_vi_du(self):
        bang.tao_mau(self.x)
        cfg = bang.doc(self.x)
        self.assertTrue(cfg["muc"])
        self.assertTrue(cfg["pd"])
        self.assertIn("thu_muc_clip", cfg["chung"])

    def test_ghi_roi_doc_giu_nguyen_muc(self):
        bang.ghi(self.x, {"chung": {"thu_muc_clip": "clip"}, "pd": PD, "muc": MUC_CU})
        cfg = bang.doc(self.x)
        self.assertEqual(cfg["pd"], PD)
        m = {x["id"]: x for x in cfg["muc"]}
        self.assertEqual(m["v14"]["canh"], MUC_CU[5]["canh"])  # 2 canh: dong thu hai de trong ma
        self.assertEqual(m["v14"]["cau"], [14, 15])
        self.assertEqual(m["v14"]["khoa"], ("Truyền thống", "UỐNG NƯỚC NHỚ NGUỒN", ""))
        self.assertEqual(m["v14"]["mo_ra"], 8)
        self.assertEqual(m["h2"]["canh"][0], MUC_CU[0]["canh"][0])
        self.assertEqual(m["v3"]["nen"], ("C0510", 22.0, 0.5))
        self.assertEqual(m["s4"]["ban_tep"], "s2b")
        self.assertEqual(m["s4"]["ban_t"], 1.0)
        self.assertEqual(m["s4"]["on_dinh"], 1)
        self.assertEqual(m["s1"]["ra"], 13.44)
        self.assertEqual([x["loai"] for x in cfg["muc"]], [x["loai"] for x in MUC_CU])


class TestKiem(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.goc = Path(self._tmp.name)
        (self.goc / "clip").mkdir()
        for c in ("C0505", "C0510", "C0504", "C0502", "C0507"):
            (self.goc / "clip" / f"{c}.MP4").write_bytes(b"x")
        (self.goc / "media" / "giong").mkdir(parents=True)
        for n in PD:
            (self.goc / "media" / "giong" / f"doan-{n:02d}.wav").write_bytes(b"x")
        self.cfg = {"chung": {"thu_muc_clip": "clip"}, "pd": dict(PD), "muc": [dict(m) for m in MUC_CU]}

    def tearDown(self):
        self._tmp.cleanup()

    def test_du_an_dung_khong_loi(self):
        self.assertEqual(bang.kiem(self.cfg, self.goc), [])

    def test_bo_chu_va_chu_khoa_cung_canh_thi_chong_nhau(self):
        """Loi that khi chay tron ven 25/12: 'QUE HUONG' de len 'BAM NUT' o cung mep duoi."""
        self.cfg["muc"][-2]["khoa"] = ("Bước 2", "BẤM NÚT", "")
        loi = bang.kiem(self.cfg, self.goc)
        self.assertTrue(any("v9" in x and "Bộ chữ" in x and "Chữ khóa" in x for x in loi), loi)

    def test_banner_va_chu_khoa_cung_canh_thi_chong_nhau(self):
        s1 = next(m for m in self.cfg["muc"] if m["id"] == "s1")
        s1["khoa"] = ("", "PHỎNG VẤN", "")
        self.assertTrue(any("s1" in x and "Banner" in x for x in bang.kiem(self.cfg, self.goc)))

    def test_thieu_clip(self):
        (self.goc / "clip" / "C0502.MP4").unlink()
        self.assertTrue(any("C0502" in x and "s4" in x for x in bang.kiem(self.cfg, self.goc)))

    def test_cau_khong_co_trong_loi_doc(self):
        del self.cfg["pd"][15]
        self.assertTrue(any("15" in x and "v14" in x for x in bang.kiem(self.cfg, self.goc)))

    def test_thieu_file_giong(self):
        (self.goc / "media" / "giong" / "doan-03.wav").unlink()
        self.assertTrue(any("doan-03.wav" in x for x in bang.kiem(self.cfg, self.goc)))

    def test_tieng_that_ra_phai_lon_hon_vao(self):
        self.cfg["muc"][3]["ra"] = 0.0
        self.assertTrue(any("s1" in x for x in bang.kiem(self.cfg, self.goc)))

    def test_ma_trung(self):
        self.cfg["muc"].append(dict(MUC_CU[1]))
        self.assertTrue(any("trùng" in x for x in bang.kiem(self.cfg, self.goc)))


class TestLich(unittest.TestCase):
    def test_tinh_giay_nhu_ban_tri_an(self):
        cfg = {"chung": {}, "pd": PD, "muc": [dict(m) for m in MUC_CU]}
        L = bang.lap_lich(cfg, lambda n: 2.0)
        m = {x["id"]: x for x in L["muc"]}
        self.assertEqual(m["h2"]["t0"], 0.0)
        self.assertEqual(m["mo"]["t0"], 2.0)
        # the: chu len truoc 0,55 s; 1 cau 2 s + nghi 0,35 + 0,1 = 3,00
        self.assertEqual(m["v3"]["dai"], 3.0)
        self.assertEqual(m["v3"]["giong"], [dict(cau=3, t=0.55, dai=2.0)])
        # loi binh 2 cau: 0,25 + 2 + 0,35 + 2 + 0,35 + 0,1 = 5,05
        self.assertEqual(m["v14"]["dai"], 5.04)
        self.assertEqual(m["s1"]["dai"], 13.44)
        self.assertAlmostEqual(L["tong"], sum(x["dai"] for x in L["muc"]), places=2)


class TestLenh(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.goc = Path(self._tmp.name) / "du-an"
        sys.path.insert(0, str(REPO_ROOT / "skills" / "bien-tap-video-thong-minh-song-ngu-tan" / "scripts"))
        import khuon
        self.k = khuon

    def tearDown(self):
        self._tmp.cleanup()

    def test_tao_khong_ghi_de(self):
        self.assertEqual(self.k.main(["tao", str(self.goc)]), 0)
        self.assertTrue((self.goc / "du-an.xlsx").exists())
        self.assertTrue((self.goc / "clip").is_dir())
        self.assertEqual(self.k.main(["tao", str(self.goc)]), 1)

    def test_kiem_mau_chua_co_clip_thi_bao_loi(self):
        self.k.main(["tao", str(self.goc)])
        self.assertEqual(self.k.main(["kiem", str(self.goc)]), 1)

    def test_tat_ca_xem_khong_ghi_lich(self):
        self.k.main(["tao", str(self.goc)])
        self.k.main(["tat-ca", str(self.goc), "--xem"])
        self.assertFalse((self.goc / "lich.json").exists())

    def test_chua_co_excel(self):
        self.assertEqual(self.k.main(["kiem", str(self.goc)]), 1)


class TestHinh(unittest.TestCase):
    def test_the_ket_cach_ghi_cu_tim_trong_thu_muc_do_hoa(self):
        """Loi that khi dien tap 25/12: 'kl_ket' tim trong thu muc du an thay vi thu muc do hoa -> 0 khung."""
        import json
        from khuon_dung import hinh
        with tempfile.TemporaryDirectory() as t:
            goc, dh = Path(t).resolve() / "da", Path(t).resolve() / "dh-chung"
            goc.mkdir()
            (goc / "lich.json").write_text(json.dumps({"chung": {"do_hoa": dh.as_posix()}, "muc": [], "pd": {}}), encoding="utf-8")
            hinh.nap(goc)
            self.assertEqual(hinh._ket({"tep": "kl_ket"}), dh / "kl" / "ket")
            self.assertEqual(hinh._ket({"tep": "the/ket.mov"}), goc / "the" / "ket.mov")


class TestFont(unittest.TestCase):
    """Loi that khi chay tron ven 25/12: du an khong co font-face.css rieng -> url font sai -> 'NetworkError',
    va bo font chung thieu Montserrat VN (chu khoa se len font khac)."""

    def _du_an(self, t, css=None):
        import json
        from khuon_dung import hinh
        goc = Path(t).resolve() / "da"
        (goc / "dh").mkdir(parents=True)
        if css is not None:
            (goc / "dh" / "font-face.css").write_text(css, encoding="utf-8")
        (goc / "lich.json").write_text(json.dumps({"chung": {}, "muc": [], "pd": {}}), encoding="utf-8")
        return hinh.nap(goc)

    def test_font_chung_tro_file_that_va_du_ho(self):
        import re
        from khuon_dung import do_hoa
        with tempfile.TemporaryDirectory() as t:
            css = do_hoa._font_css(self._du_an(t))
        urls = re.findall(r"url\('([^']+)'\)", css)
        self.assertGreater(len(urls), 20)
        from urllib.parse import unquote, urlparse
        for u in urls:
            self.assertTrue(u.startswith("file:///"), u)
            self.assertTrue(Path(unquote(urlparse(u).path).lstrip("/")).exists(), u)
        self.assertEqual(do_hoa.font_thieu(css), [])

    def test_font_rieng_tro_file_khong_co_thi_bao_loi(self):
        from khuon_dung import do_hoa
        with tempfile.TemporaryDirectory() as t:
            da = self._du_an(t, "@font-face { font-family: 'Anton VN'; src: url('assets/fonts/khong-co.woff2'); }")
            with self.assertRaises(FileNotFoundError):
                do_hoa._font_css(da)


if __name__ == "__main__":
    unittest.main()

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
        self.assertEqual(m["v3"]["cau"], [3])  # mot cau ghi thanh so, doc lai van la danh sach

    def test_giao_dien_excel_de_dien(self):
        """Mau Excel: o chon, kiem so, trang Huong dan; khong doi thu tu cot/trang ma may doc."""
        from openpyxl import load_workbook
        bang.ghi(self.x, {"chung": {"thu_muc_clip": "clip"}, "pd": PD, "muc": MUC_CU})
        wb = load_workbook(self.x)
        self.assertEqual(wb.sheetnames, ["Cảnh", "Lời đọc", "Chung", "Hướng dẫn", "_ds"])
        self.assertEqual(wb["_ds"].sheet_state, "hidden")
        ws = wb["Cảnh"]
        self.assertEqual([c.value for c in ws[1]], [h for _, h, _ in bang.COT])
        self.assertEqual(ws["C5"].value, 3)  # v3: cau 3 la so, khong phai chu "3"
        kiem = {str(dv.sqref).split(":")[0]: dv for dv in ws.data_validations.dataValidation}
        loai = kiem["B3"]
        self.assertEqual(loai.type, "list")
        self.assertIn("_ds!", loai.formula1)
        toc = kiem[f"{bang._cot_chu('toc')}3"]
        self.assertEqual((toc.type, toc.formula1, toc.formula2), ("decimal", "0.2", "4"))
        self.assertTrue(wb["Chung"].column_dimensions["D"].hidden)  # khoa may doc, nguoi khong can thay
        self.assertTrue(str(wb["Lời đọc"]["D2"].value).startswith("=IF("))

    def test_kieu_bo_chu_banner_lay_tu_cong_cu(self):
        bo_chu, banner = bang._ds_kieu()
        self.assertIn("que-huong", bo_chu)
        self.assertIn("thuc-hien", banner)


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
        for d in ("dh/kl/mo-laser2", "dh/kl/ket"):
            (self.goc / d).mkdir(parents=True)
        for f in ("dh/lop/logo-mau.png", "dh/bo-chu-mo/chu-que-huong.mov"):
            (self.goc / f).parent.mkdir(parents=True, exist_ok=True)
            (self.goc / f).write_bytes(b"x")
        self.cfg = {"chung": {"thu_muc_clip": "clip"}, "pd": dict(PD), "muc": [dict(m) for m in MUC_CU]}

    def tearDown(self):
        self._tmp.cleanup()

    def test_thieu_logo_the_mo_ket_nhac_o_trang_chung(self):
        """Tap duot 26/12: du an moi tro toi dh/kl/mo-laser2... khong co -> Kiem phai bao, khong de toi luc dung moi do."""
        import shutil
        shutil.rmtree(self.goc / "dh")
        self.cfg["chung"]["nhac"] = "media/nhac/khong-co.mp3"
        loi = [x for x in bang.kiem(self.cfg, self.goc) if x.startswith("Chung")]
        for o in ("Logo", "Thẻ mở", "Chữ thẻ mở", "Thẻ kết", "Nhạc nền"):
            self.assertTrue(any(o in x and "trang Chung" in x for x in loi), (o, loi))

    def test_khong_co_canh_mo_ket_thi_khong_doi_the(self):
        import shutil
        shutil.rmtree(self.goc / "dh" / "kl")
        self.cfg["muc"] = [m for m in self.cfg["muc"] if m["loai"] not in ("i", "l")]
        self.assertEqual([x for x in bang.kiem(self.cfg, self.goc) if x.startswith("Chung")], [])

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

    def test_tao_lay_logo_the_nhac_tu_du_an_truoc(self):
        """Tap duot 26/12: du an moi phai dung ngay logo, the mo/ket, nhac cua du an truoc (cung thu muc cha),
        khong chep (~630 MB) ma ghi duong dan day du vao trang Chung."""
        with tempfile.TemporaryDirectory() as t:
            cha = Path(t)
            truoc = cha / "truoc"
            for d in ("dh/kl/mo-laser2", "dh/kl/ket", "media/nhac"):
                (truoc / d).mkdir(parents=True)
            for f in ("dh/lop/logo-mau.png", "dh/bo-chu-mo/chu-que-huong.mov", "media/nhac/nen.mp3"):
                (truoc / f).parent.mkdir(parents=True, exist_ok=True)
                (truoc / f).write_bytes(b"x")
            self.assertEqual(self.k.main(["tao", str(cha / "moi")]), 0)
            c = bang.doc(cha / "moi" / "du-an.xlsx")["chung"]
            for k, f in (("logo", "dh/lop/logo-mau.png"), ("the_mo", "dh/kl/mo-laser2"), ("the_ket", "dh/kl/ket"),
                         ("chu_the_mo", "dh/bo-chu-mo/chu-que-huong.mov"), ("nhac", "media/nhac/nen.mp3")):
                self.assertEqual(Path(c[k]).resolve(), (truoc / f).resolve(), k)

    def test_tao_chay_thu_khong_ghi_gi(self):
        with tempfile.TemporaryDirectory() as t:
            self.assertEqual(self.k.main(["tao", str(Path(t) / "moi"), "--xem"]), 0)
            self.assertEqual(list(Path(t).iterdir()), [])

    def test_tao_khong_ghi_de(self):
        self.assertEqual(self.k.main(["tao", str(self.goc)]), 0)
        self.assertTrue((self.goc / "du-an.xlsx").exists())
        self.assertTrue((self.goc / "clip").is_dir())
        x = self.goc / "du-an.xlsx"
        x.write_bytes(x.read_bytes() + b"")  # giu nguyen noi dung
        truoc = x.read_bytes()
        # bam lai "Tao du an" tren du an da co: khong ghi de, khong bao LOI do (ma 0)
        self.assertEqual(self.k.main(["tao", str(self.goc)]), 0)
        self.assertEqual(x.read_bytes(), truoc)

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

    def test_dung_giua_chung_khong_de_lai_file_do(self):
        """Bam Dung luc dang dung canh: file canh cu phai con nguyen, khong co mp4 do dang mang ten that
        (neu khong, lan Lam het sau coi file do la canh da dung xong)."""
        import json
        import numpy as np
        from khuon_dung import hinh
        with tempfile.TemporaryDirectory() as t:
            goc = Path(t).resolve() / "da"
            goc.mkdir()
            (goc / "lich.json").write_text(json.dumps({"chung": {}, "muc": [], "pd": {}}), encoding="utf-8")
            hinh.nap(goc)
            hinh.DA.RA.mkdir(parents=True)
            cu = hinh.DA.RA / "v1.mp4"
            cu.write_bytes(b"canh cu dung xong")
            goc_khung = hinh.khung_muc

            def bi_dung(m):  # 2 khung roi bi dung
                yield np.zeros((hinh.H, hinh.W, 3), np.uint8)
                yield np.zeros((hinh.H, hinh.W, 3), np.uint8)
                raise KeyboardInterrupt
            hinh.khung_muc = bi_dung
            try:
                with self.assertRaises(KeyboardInterrupt):
                    hinh.render({"id": "v1", "dai": 2.0})
            finally:
                hinh.khung_muc = goc_khung
            self.assertEqual(cu.read_bytes(), b"canh cu dung xong")
            self.assertEqual(sorted(x.name for x in hinh.DA.RA.glob("*.mp4")), ["v1.mp4"])


    def test_xoa_file_tam_khi_windows_con_giu(self):
        """CI Windows: ffmpeg da tat nhung file tam con bi giu mot luc -> thu lai, khong nem loi che loi goc."""
        from unittest import mock
        from khuon_dung import hinh
        with tempfile.TemporaryDirectory() as t:
            tam = Path(t) / "v1.tam.mp4"
            tam.write_bytes(b"x")
            goc = Path.unlink
            lan = []

            def giu(self, missing_ok=False):
                lan.append(1)
                if len(lan) < 3:
                    raise PermissionError(32, "dang bi giu")
                return goc(self, missing_ok=missing_ok)
            with mock.patch.object(Path, "unlink", giu), mock.patch("time.sleep"):
                hinh._xoa_tam(tam)
            self.assertFalse(tam.exists())
            self.assertEqual(len(lan), 3)
            with mock.patch.object(Path, "unlink", side_effect=PermissionError(32, "x")), mock.patch("time.sleep"):
                hinh._xoa_tam(tam)  # het lan thu: im lang, khong nem loi


def _clip_24(p: Path, giay: float = 2.0):
    """Clip that 24 hinh/giay, hinh truot deu: lap khung la lo ngay."""
    import subprocess
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"testsrc2=s=320x180:r=24:d={giay + 1}",
                    "-f", "lavfi", "-i", f"sine=440:d={giay + 1}", "-vf", "crop=240:135:x='n':y=20", "-t", str(giay),
                    "-c:v", "libx264", "-preset", "ultrafast", "-c:a", "aac", str(p)], check=True)


class TestLamCham(unittest.TestCase):
    """30/12/2026: canh Toc do 0,7 lap khung deu nhip 3 khung (kiem_giat_hinh.py KHONG DAT)."""

    def test_chi_noi_khi_thieu_khung(self):
        from khuon_dung.noi_khung import can_noi
        self.assertTrue(can_noi(24, 0.7, 25))
        self.assertFalse(can_noi(50, 0.5, 25))   # du khung that: giu nguyen goc
        self.assertFalse(can_noi(24, 1.0, 25))   # toc do goc: khong dong toi

    def test_du_khung_het_nguon_va_cat_canh(self):
        import numpy as np
        from khuon_dung import noi_khung
        den, trang = np.zeros((90, 160, 3), np.uint8), np.full((90, 160, 3), 255, np.uint8)
        ra = list(noi_khung.noi([den, trang], 24, 0.5, 25, 10))
        self.assertEqual(len(ra), 10)
        self.assertEqual({int(f.mean()) for f in ra}, {0, 255})  # cat canh: khong hoa hai canh vao nhau
        self.assertEqual(list(noi_khung.noi([], 24, 0.5, 25, 5)), [])

    def test_doc_clip_that_khong_con_khung_lap(self):
        import json
        import numpy as np
        from khuon_dung import hinh
        with tempfile.TemporaryDirectory() as d:
            goc = Path(d)
            (goc / "clip").mkdir()
            _clip_24(goc / "clip" / "a.mp4")
            (goc / "lich.json").write_text(json.dumps({"fps": 25, "tong": 2, "muc": [], "pd": {}, "chung": {
                "thu_muc_clip": "clip", "clip_goc": "a"}}), encoding="utf-8")
            hinh.nap(goc)
            ks = [f[::8, ::8].astype(np.int16) for f in hinh.doc_clip("a", 0.2, 0.7, 30)]
        self.assertEqual(len(ks), 30)
        lech = [float(np.abs(a - b).mean()) for a, b in zip(ks, ks[1:])]
        self.assertGreater(min(lech), 0.25 * float(np.median(lech)))


class TestBanNhap(unittest.TestCase):
    """Ban nhap ghep thang clip tho: phai dung giay cua ban that, khong dung toi canh da dung."""

    MUC = [dict(id="h1", loai="h", dai=1.0, t0=0.0, canh=[["a", 0, 1, 1, 1, .5, .5], ["anh", "a", 1.0, 1, 1, .5, .5]]),
           dict(id="mo", loai="i", dai=0.4, t0=1.0),
           dict(id="t1", loai="t", dai=0.4, t0=1.4, cau=[1], the="dh/the/t1.mov", the_3d="so-lieu|Kết quả|15/15"),
           dict(id="s1", loai="s", dai=0.6, t0=1.8, clip="a", vao=0.5),
           dict(id="v1", loai="v", dai=1.0, t0=2.4, cau=[1], canh=[["a", 1.5, 0.7, 1, 1, .5, .5]])]

    def _du_an(self, goc: Path):
        import json
        (goc / "clip").mkdir()
        _clip_24(goc / "clip" / "a.mp4")
        (goc / "lich.json").write_text(json.dumps({"fps": 25, "tong": 3.4, "muc": self.MUC, "pd": {"1": "Câu đọc thử có dấu."},
                                                   "chung": {"thu_muc_clip": "clip"}}), encoding="utf-8")

    def test_nhan_chi_ro_canh_clip_va_the(self):
        from khuon_dung import nhap
        tren, giua = nhap.nhan(self.MUC[4], nhap.phan_hinh(self.MUC[4], 25))
        self.assertIn("v1", tren)
        self.assertIn("a 1.5s x0.7", tren)
        self.assertEqual(giua, "")
        self.assertIn("15/15", nhap.nhan(self.MUC[2], nhap.phan_hinh(self.MUC[2], 25))[1])
        self.assertEqual(sum(x["khung"] for x in nhap.phan_hinh(self.MUC[0], 25)), 25)

    def test_lam_that_dung_do_dai_co_tieng_don_file_tam(self):
        import subprocess
        from khuon_dung import nhap
        with tempfile.TemporaryDirectory() as d:
            goc = Path(d)
            self._du_an(goc)
            self.assertIsNone(nhap.lam(goc, xem=True))
            self.assertFalse((goc / "ra").exists())
            ra = nhap.lam(goc)
            o = subprocess.check_output(["ffprobe", "-v", "error", "-count_frames", "-show_entries",
                                         "stream=codec_type,nb_read_frames,width", "-of", "csv=p=0", str(ra)], text=True)
            self.assertIn("video,640,85", o)  # 3,4 giay x 25
            self.assertIn("audio", o)
            self.assertEqual([p.name for p in (goc / "ra").iterdir()], ["nhap.mp4"])

    def test_clip_mat_thi_bao_ten(self):
        from khuon_dung import nhap
        with tempfile.TemporaryDirectory() as d:
            goc = Path(d)
            self._du_an(goc)
            (goc / "clip" / "a.mp4").unlink()
            with self.assertRaisesRegex(FileNotFoundError, "clip a"):
                nhap.lam(goc)


class TestNhanGiongAI(unittest.TestCase):
    """28/12/2026: giong doc AI phai co nhan (Nghi dinh 142/2026, Dieu 18). Mac dinh co, tat phai ghi ro."""

    def test_mac_dinh_co_tat_bang_khong_va_doi_cau(self):
        self.assertEqual(bang.nhan_giong_ai({}, {1: "Lời."}), bang.NHAN_GIONG_AI)
        self.assertEqual(bang.nhan_giong_ai({}, {}), "")  # video khong loi doc
        self.assertEqual(bang.nhan_giong_ai({"nhan_ai": " Không "}, {1: "Lời."}), "")
        self.assertEqual(bang.nhan_giong_ai({"nhan_ai": "Câu khác"}, {1: "Lời."}), "Câu khác")

    def _khung(self, chung, loai="l"):
        import json
        import cv2
        import numpy as np
        from khuon_dung import doi, hinh
        with tempfile.TemporaryDirectory() as t:
            goc = Path(t).resolve()
            (goc / "dh/kl/ket").mkdir(parents=True)
            cv2.imwrite(str(goc / "dh/kl/ket/0001.png"), np.full((hinh.H, hinh.W, 3), 200, np.uint8))
            m = {"id": "ket", "loai": "l", "dai": 0.2, "t0": 0}
            L = {"chung": chung, "muc": [m], "pd": {"1": "Lời."}}
            (goc / "lich.json").write_text(json.dumps(L), encoding="utf-8")
            hinh.nap(goc)
            return list(hinh.khung_muc(m)), doi.van_tay(dict(m, loai=loai), L, hinh.DA), hinh

    def test_the_ket_co_nhan_moi_khung_o_mep_duoi(self):
        co, vt_co, hinh = self._khung({})
        khong, vt_khong, _ = self._khung({"nhan_ai": "không"})
        self.assertEqual(len(co), 5)
        for f, g in zip(co, khong):
            dong, cot = abs(f - g).max(axis=2).nonzero()
            self.assertGreater(len(dong), 1000)
            self.assertGreater(dong.min(), hinh.H * 0.85)
            self.assertLess(dong.max(), hinh.H - 40)
            self.assertGreater(cot.min(), 90)
            self.assertLess(cot.max(), hinh.W - 90)
        self.assertNotEqual(vt_co, vt_khong)  # bat/tat nhan thi canh ket dung lai

    def test_canh_khac_khong_phai_dung_lai(self):
        self.assertEqual(self._khung({}, "h")[1], self._khung({"nhan_ai": "không"}, "h")[1])

    def test_cau_dai_van_nam_trong_khung(self):
        from khuon_dung import hinh
        self.assertLess(hinh.anh_nhan_ai("Giọng đọc trong video được tạo bằng trí tuệ nhân tạo, " * 2)[0].shape[1], hinh.W - 180)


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


class TestSuaExcel(unittest.TestCase):
    """Sua Excel roi bam Lam het: may phai lam lai DUNG phan da doi (truoc day giu ban cu ma khong bao)."""

    def setUp(self):
        import json
        from khuon_dung import doi, hinh
        self.doi, self.hinh, self.json = doi, hinh, json
        self._tmp = tempfile.TemporaryDirectory()
        self.goc = Path(self._tmp.name).resolve() / "da"
        (self.goc / "media" / "giong").mkdir(parents=True)
        (self.goc / "ra" / "doan").mkdir(parents=True)
        self.cfg = {"chung": {"giong": "hung-tan-chan-that"}, "pd": {1: "Câu một.", 2: "Câu hai."}, "muc": []}

    def tearDown(self):
        self._tmp.cleanup()

    def _wav(self, n):
        (self.goc / "media" / "giong" / f"doan-{n:02d}.wav").write_bytes(b"x")

    def test_giong_chua_co_thi_doc(self):
        self.assertEqual([n for n, _ in self.doi.cau_can_doc(self.cfg, self.goc)], [1, 2])

    def test_giong_sua_chu_hoac_doi_giong_thi_doc_lai(self):
        for n in (1, 2):
            self._wav(n)
            self.doi.da_doc(self.cfg, self.goc, n)
        self.assertEqual(self.doi.cau_can_doc(self.cfg, self.goc), [])
        self.cfg["pd"][2] = "Câu hai đã sửa."
        self.assertEqual([n for n, _ in self.doi.cau_can_doc(self.cfg, self.goc)], [2])
        self.cfg["chung"]["giong"] = "mc-an-thanh-thuy"
        self.assertEqual([n for n, _ in self.doi.cau_can_doc(self.cfg, self.goc)], [1, 2])

    def test_giong_cu_khong_ghi_chu_thi_giu(self):
        self._wav(1)
        self._wav(2)
        self.assertEqual(self.doi.cau_can_doc(self.cfg, self.goc), [])

    def test_chu_khoa_sua_chu_thi_ve_lai(self):
        lop = self.goc / "dh" / "lop"
        lop.mkdir(parents=True)
        D = {"k_v1_chu": "<b>A</b>", "k_v2_chu": "<b>B</b>"}
        for k in D:
            (lop / f"{k}.png").write_bytes(b"x")
        (lop / "lop.json").write_text(self.json.dumps({k: [0, 0, 1, 1] for k in D}), encoding="utf-8")
        self.doi.da_ve(D, lop)
        self.assertEqual(self.doi.lop_can_ve(D, lop), {})
        D2 = dict(D, k_v2_chu="<b>B sửa</b>", k_v3_chu="<b>mới</b>")
        self.assertEqual(sorted(self.doi.lop_can_ve(D2, lop)), ["k_v2_chu", "k_v3_chu"])

    def test_banner_tu_tao_sua_chu_thi_lam_lai_file_nguoi_dung_thi_giu(self):
        f = self.goc / "dh" / "banner" / "s1.mov"
        f.parent.mkdir(parents=True)
        lenh = ["py", "-X", "utf8", "banner_dai.py", "thuc-hien", "--chu", "Ông A", "--ra", "tam"]
        self.assertTrue(self.doi.dong_can_lam(f, lenh))
        f.write_bytes(b"x")
        self.assertFalse(self.doi.dong_can_lam(f, lenh))  # file nguoi dung tu dat
        self.doi.da_lam_dong(f, lenh)
        self.assertFalse(self.doi.dong_can_lam(f, lenh))
        lenh2 = lenh[:6] + ["Ông B"] + lenh[7:]
        self.assertTrue(self.doi.dong_can_lam(f, lenh2))
        self.assertFalse(self.doi.dong_can_lam(f, lenh[:8] + ["tam-khac"]))  # chi doi thu muc tam: khong tinh

    def _lich(self, muc, pd=None):
        L = {"chung": {}, "pd": pd or {"1": "Câu một."}, "muc": muc}
        (self.goc / "lich.json").write_text(self.json.dumps(L, ensure_ascii=False), encoding="utf-8")
        self.hinh.nap(self.goc)
        return L

    def test_canh_sua_dong_excel_hoac_cau_thi_dung_lai_doi_t0_thi_khong(self):
        m = {"id": "v1", "loai": "v", "cau": [1], "dai": 3.0, "t0": 0.0, "canh": [["C0001", 1, 1, 1, 1.1, .5, .5]]}
        L = self._lich([m])
        da = self.hinh.DA
        self.assertEqual(self.doi.canh_can_dung(L, da), [("v1", "chưa có")])
        (da.RA / "v1.mp4").write_bytes(b"x")
        self.doi.da_dung(m, L, da)
        self.assertEqual(self.doi.canh_can_dung(L, da), [])
        L = self._lich([dict(m, t0=9.5)])  # canh truoc dai ra: canh nay chi doi vi tri, hinh giong het
        self.assertEqual(self.doi.canh_can_dung(L, self.hinh.DA), [])
        L = self._lich([dict(m, dong=m.get("dong", 5) + 3)])  # tap duot 26/12: xoa 1 dong o tren -> so dong doi
        self.assertEqual(self.doi.canh_can_dung(L, self.hinh.DA), [])
        L = self._lich([dict(m, canh=[["C0001", 2, 1, 1, 1.1, .5, .5]])])
        self.assertEqual(self.doi.canh_can_dung(L, self.hinh.DA), [("v1", "đã sửa")])
        L = self._lich([m], pd={"1": "Câu một đã sửa."})
        self.assertEqual(self.doi.canh_can_dung(L, self.hinh.DA), [("v1", "đã sửa")])

    def test_canh_cu_chua_co_van_tay_thi_giu(self):
        m = {"id": "v1", "loai": "v", "cau": [1], "dai": 3.0, "t0": 0.0}
        L = self._lich([m])
        (self.hinh.DA.RA / "v1.mp4").write_bytes(b"x")
        self.assertEqual(self.doi.canh_can_dung(L, self.hinh.DA), [])


class TestLopDong(unittest.TestCase):
    """28/12/2026: thieu banner thi dung im lang bo qua; doi giong lam the .mov ngan hon canh."""

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.goc = Path(self._tmp.name)

    def tearDown(self):
        self._tmp.cleanup()

    def loi(self, m, giay=0.0):
        import khuon
        return khuon.loi_lop_dong([m], lambda p: self.goc / p, lambda m: self.goc / f"{m['id']}.mov", giay=lambda p: giay)

    def test_banner_chua_ve_thi_chan(self):
        m = dict(id="v4", loai="v", dai=5.0, banner="tin-xa")
        self.assertIn("do-hoa", self.loi(m)[0])
        (self.goc / "v4.mov").write_bytes(b"x")
        self.assertEqual(self.loi(m), [])

    def test_the_ngan_hon_canh_thi_chan(self):
        (self.goc / "the4.mov").write_bytes(b"x")
        m = dict(id="the4", loai="t", dai=12.6, the="the4.mov")
        self.assertIn("thiếu đuôi", self.loi(m, 11.52)[0])
        self.assertEqual(self.loi(m, 12.8), [])
        self.assertEqual(self.loi(m, 12.56), [])  # thieu 1 khung khong thay duoc

    def test_the_ve_san_va_canh_khong_lop_thi_qua(self):
        self.assertEqual(self.loi(dict(id="t1", loai="t", dai=3.0, the="tien")), [])
        self.assertEqual(self.loi(dict(id="v1", loai="v", dai=3.0)), [])


class TestCheDoDoHoa(unittest.TestCase):
    def test_ba_che_do(self):
        from khuon_dung import tieng
        for chu, ra in (("tắt", "tat"), ("Không", "tat"), ("chỉ laser", "chi-laser"), ("chi-laser", "chi-laser"), ("", "du"), (None, "du")):
            self.assertEqual(tieng.che_do_do_hoa(chu), ra, chu)


class TestNgheLai(unittest.TestCase):
    def test_so_sanh_chi_ra_chu_lech(self):
        import nghe_lai
        khop, lech = nghe_lai.so_sanh("Một đoạn đê đã nứt.", "một đoạn đê đã nít")
        self.assertAlmostEqual(khop, 0.8)
        self.assertEqual(lech, [("nứt", "nít")])


if __name__ == "__main__":
    unittest.main()

class TestSuaBangNut(unittest.TestCase):
    """Cua so Chinh sua ghi thang vao du-an.xlsx: giu giao dien, doc lai dung, hoan tac duoc."""

    def setUp(self):
        from khuon_dung import sua
        self.sua = sua
        self._tmp = tempfile.TemporaryDirectory()
        self.x = Path(self._tmp.name) / "du-an.xlsx"
        bang.ghi(self.x, {"chung": {"thu_muc_clip": "clip"}, "pd": dict(PD), "muc": MUC_CU})

    def tearDown(self):
        self._tmp.cleanup()

    def _canh(self, dong):
        return [dong[g[0]]["id"] for g in self.sua.nhom(dong)]

    def test_luu_giu_giao_dien_va_doc_lai_dung(self):
        from openpyxl import load_workbook
        dong = self.sua.doc_dong(self.x)
        i = self._canh(dong).index("v14")
        g = self.sua.nhom(dong)[i]
        self.assertEqual(len(g), 2)  # v14 co 1 clip noi tiep
        dong[g[0]]["k_lon"] = self.sua.gia_tri("k_lon", "CHỮ MỚI")
        dong[g[0]]["vao"] = self.sua.gia_tri("vao", "7,5")
        loi = self.sua.doc_loi(self.x)
        loi[14] = "Câu sửa bằng nút."
        bk = self.sua.luu(self.x, dong, loi)
        self.assertTrue(bk.exists())
        cfg = bang.doc(self.x)
        m = {x["id"]: x for x in cfg["muc"]}
        self.assertEqual(m["v14"]["khoa"][1], "CHỮ MỚI")
        self.assertEqual(m["v14"]["canh"][0][1], 7.5)
        self.assertEqual(len(m["v14"]["canh"]), 2)
        self.assertEqual(cfg["pd"][14], "Câu sửa bằng nút.")
        wb = load_workbook(self.x)
        self.assertEqual(wb["_ds"].sheet_state, "hidden")
        self.assertTrue(wb["Cảnh"].data_validations.dataValidation)
        self.assertTrue(wb["Cảnh"].conditional_formatting)
        self.assertEqual(wb["Cảnh"]["A1"].fill.fgColor.rgb[-6:], "1F3A5F")

    def test_them_nhan_doi_xoa_doi_cho(self):
        s = self.sua
        dong = s.doc_dong(self.x)
        n = len(s.nhom(dong))
        dong, j = s.them_canh(dong, 0, "loi-binh")
        self.assertEqual(self._canh(dong)[j], "v1")
        self.assertEqual(len(s.nhom(dong)), n + 1)
        i = self._canh(dong).index("v14")
        dong, k = s.nhan_doi(dong, i)
        self.assertEqual(len(s.nhom(dong)[k]), 2)  # ban sao mang theo clip noi tiep
        self.assertNotEqual(self._canh(dong)[k], "v14")
        dong, k2 = s.doi_cho(dong, i, -1)
        self.assertEqual(self._canh(dong)[k2], "v14")
        self.assertEqual(len(s.nhom(dong)[k2]), 2)
        dong = s.xoa(dong, k2, dong_con=1)
        self.assertEqual(len(s.nhom(dong)[k2]), 1)
        dong = s.xoa(dong, k2)
        self.assertNotIn("v14", self._canh(dong))
        s.luu(self.x, dong)
        self.assertEqual([m["id"] for m in bang.doc(self.x)["muc"]], self._canh(dong))

    def test_go_sai_bao_tieng_viet(self):
        with self.assertRaises(ValueError):
            self.sua.gia_tri("toc", "nhanh")
        with self.assertRaises(ValueError):
            self.sua.gia_tri("mo_vao", "2.5")
        with self.assertRaises(ValueError):
            self.sua.gia_tri("cau", "ba")
        self.assertEqual(self.sua.gia_tri("cau", "7; 8"), "7;8")
        self.assertEqual(self.sua.gia_tri("cau", "3"), 3)
        self.assertIsNone(self.sua.gia_tri("clip", "  "))

    def test_luu_trang_chung(self):
        c = self.sua.doc_chung(self.x)
        c["thu_muc_clip"] = "D:/clip moi"
        c["file_ra"] = "tap-duot.mp4"
        c["nhac"] = ""
        self.sua.luu(self.x, chung=c)
        moi = bang.doc(self.x)["chung"]
        self.assertEqual(moi["thu_muc_clip"], "D:/clip moi")
        self.assertEqual(moi["file_ra"], "tap-duot.mp4")
        self.assertEqual(moi["nhac"], "")
        self.assertEqual(len(bang.doc(self.x)["muc"]), len(MUC_CU))  # canh khong bi dong toi

    def test_hoan_tac_lay_lai_ban_truoc(self):
        truoc = self.x.read_bytes()
        dong = self.sua.doc_dong(self.x)
        dong[0]["k_lon"] = "SAI"
        self.sua.luu(self.x, dong)
        self.assertNotEqual(self.x.read_bytes(), truoc)
        self.assertIsNotNone(self.sua.hoan_tac(self.x))
        self.assertEqual(self.x.read_bytes(), truoc)
        self.assertIsNone(self.sua.hoan_tac(self.x))  # het ban de lui

    def test_loi_cua_mot_canh(self):
        dong = self.sua.doc_dong(self.x)
        i = self._canh(dong).index("s1")
        dong[self.sua.nhom(dong)[i][0]]["ra"] = 0  # Ra < Vao? vao=0 -> Ra phai lon hon Vao
        self.sua.luu(self.x, dong)
        loi = self.sua.loi_cua_canh(self.x, "s1")
        self.assertTrue(any("Ra (giây) phải lớn hơn Vào" in x for x in loi), loi)
        self.assertFalse(any("cảnh s4" in x for x in loi))


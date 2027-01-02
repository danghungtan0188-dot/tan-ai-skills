"""Cua so bam nut cua khuon Excel (ATT-NEWS.bat): lenh dung, nho du an, bam nut that tren du an trong."""
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "skills" / "bien-tap-video-thong-minh-song-ngu-tan" / "scripts"))
import menu_khuon as mk  # noqa: E402


class TestLenhNut(unittest.TestCase):
    def setUp(self):
        self.da = Path("D:/x/kenh/du-an/le-hoi")

    def test_xuat_ra_desktop_khong_ghi_de_du_an(self):
        c = mk.lenh("xuat", self.da)
        self.assertEqual(c[3:5], [str(mk.KHUON), "xuat"])
        self.assertEqual(Path(c[c.index("--ra") + 1]), Path.home() / "Desktop" / "le-hoi.mp4")

    def test_dung_canh_va_dung_lai(self):
        c = mk.lenh("dung", self.da, "v1, s3 ", lai=True)
        self.assertEqual(c[4:], ["dung", str(self.da), "v1", "s3", "--lai", "--nguoi-bam"])
        self.assertEqual(mk.lenh("dung", self.da)[4:], ["dung", str(self.da), "--nguoi-bam"])

    def test_khung_can_o_nhap(self):
        with self.assertRaises(ValueError):
            mk.lenh("khung", self.da, "")
        self.assertEqual(mk.lenh("khung", self.da, "v1:2.5 s1:1")[-1], "v1:2.5,s1:1")

    def test_chay_thu_them_xem(self):
        self.assertEqual(mk.lenh("tat-ca", self.da, xem=True)[-1], "--xem")
        self.assertNotIn("--xem", mk.lenh("tao", self.da, xem=True))

    def test_mo_excel_khong_chay_lenh(self):
        self.assertIsNone(mk.lenh("excel", self.da))

    def test_moi_nut_deu_co_lenh(self):
        for ma, _, _ in mk.VIEC:
            if ma not in ("excel", "khung"):
                self.assertIsNotNone(mk.lenh(ma, self.da), ma)

    def test_giu_canh_giu_nguyen_ten_clip_co_khoang_trang(self):
        self.assertEqual(mk.lenh("soi", self.da, "v3:gio tay, 2")[4:], ["soi", str(self.da), "--cho-qua", "v3:gio tay, 2"])
        self.assertEqual(mk.lenh("soi", self.da)[4:], ["soi", str(self.da)])

    def test_doc_lai_cau_va_xem_thu_the(self):
        self.assertEqual(mk.lenh("giong", self.da, "3, 5")[4:], ["giong", str(self.da), "3", "5"])
        c = mk.lenh("the-anh", self.da, "sao-vang|Chữ, tay|CHỮ  LỚN|a")
        self.assertEqual(c[3:7], [str(mk.THE_3D), "sao-vang", "--chu", "Chữ, tay|CHỮ  LỚN|a"])
        self.assertTrue(mk.THE_3D.exists())

    def test_moi_nut_deu_nam_trong_bang(self):
        co = [m for *_, ds in mk.NHOM_NUT for m in ds] + ["tat-ca"]
        self.assertEqual(co, [m for m, _, _ in mk.VIEC])

    def test_dung_tat_ca_chuong_trinh_con(self):
        """Nut Dung phai tat ca ffmpeg / giong doc ben trong, khong de chay ngam lam may nong."""
        c = mk.lenh_dung(1234)
        if sys.platform == "win32":
            self.assertEqual(c, ["taskkill", "/T", "/F", "/PID", "1234"])
        else:
            self.assertIsNone(c)

    def test_bat_mo_cua_so(self):
        s = (REPO_ROOT / "ATT-NEWS.bat").read_text(encoding="utf-8")
        self.assertIn("menu_khuon.py", s)
        self.assertTrue((REPO_ROOT / "skills/bien-tap-video-thong-minh-song-ngu-tan/scripts/menu_khuon.py").exists())


class TestSoTay(unittest.TestCase):
    """So tay docs/so-tay/index.html: du moi loi may bao, du moi nut, du anh -- dung khi khong co AI."""

    def setUp(self):
        import html
        import re
        self.re = re
        self.sotay = html.unescape(mk.SO_TAY.read_text(encoding="utf-8"))
        self.chu = re.sub(r"<[^>]+>", " ", self.sotay)
        self.chu = re.sub(r"\s+", " ", self.chu)

    def _cau_loi(self, f, mau):
        """Doan chu co dinh dai nhat cua moi cau bao loi (bo phan {bien})."""
        s = (mk.DAY / f).read_text(encoding="utf-8")
        ra = []
        for m in self.re.finditer(mau, s):
            tho = self.re.sub(r"\{[^}]*\}", "\x00", m.group(1))
            doan = [x.strip(" :.(-") for x in self.re.split(r"\x00|->|\(|\)|;", tho)]
            ra.append(max(doan, key=len))
        return ra

    def test_moi_loi_kiem_excel_co_cach_sua(self):
        cau = self._cau_loi("khuon_dung/bang.py", r'loi\.append\(f?"([^"]+)"')
        self.assertGreaterEqual(len(cau), 14)
        for c in cau:
            self.assertTrue(c in self.chu, f"so tay thieu loi: {c}")

    def test_moi_loi_khi_chay_co_cach_sua(self):
        cau = []
        for f in ("khuon.py", "khuon_dung/tieng.py", "khuon_dung/hinh.py", "khuon_dung/do_hoa.py", "khuon_dung/sua.py", "khuon_dung/nhap.py",
                  "menu_khuon.py"):
            cau += self._cau_loi(f, r'raise (?:ValueError|RuntimeError)\(f?"([^"]+)"')
        cau += ["Chưa có du-an.xlsx", "Chưa tính giây", "dừng giữa chừng", "Font trỏ tới file không có"]
        for c in cau:
            self.assertTrue(c in self.chu, f"so tay thieu loi: {c}")

    def test_moi_nut_va_anh(self):
        for _, nhan, _ in mk.VIEC:
            self.assertIn(nhan.strip("▶ ").upper() if nhan.startswith("▶") else nhan, self.chu)
        for a in self.re.findall(r'src="([^"]+)"', self.sotay):
            self.assertTrue((mk.SO_TAY.parent / a).exists(), a)


class TestTrangThai(unittest.TestCase):
    """Cham trang thai canh moi nut va nut 'nen bam tiep'."""

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.da = Path(self._tmp.name) / "du-an"

    def tearDown(self):
        self._tmp.cleanup()

    def test_chua_co_du_an_thi_bam_tao(self):
        tt = mk.trang_thai(self.da)
        self.assertIs(tt["tao"][0], False)
        self.assertEqual(mk.buoc_tiep(tt), "tao")

    def test_du_an_mau_chua_co_clip_thi_bam_kiem(self):
        sys.path.insert(0, str(mk.DAY))
        import khuon
        self.assertEqual(khuon.main(["tao", str(self.da)]), 0)
        tt = mk.trang_thai(self.da)
        self.assertIs(tt["tao"][0], True)
        self.assertIs(tt["kiem"][0], False)  # mau tro toi clip chua co
        self.assertIs(tt["giong"][0], False)
        self.assertIn("2 câu", tt["giong"][1])
        self.assertIs(tt["lich"][0], False)
        self.assertEqual(mk.buoc_tiep(tt), "kiem")

    def test_soi_con_loi_thi_nhac_sua_va_nghe_lai_theo_dung_file(self):
        """Soi con loi -> buoc tiep la Soi; doc lai cau (file moi hon) thi ket qua nghe lai cu khong con tinh."""
        import json
        from khuon_dung import bang
        import khuon
        khuon.main(["tao", str(self.da)])
        cfg = bang.doc(self.da / "du-an.xlsx")
        self.assertEqual(mk._tt_nghe_lai(self.da, cfg), "")
        f = bang.file_giong(self.da, 1, cfg["chung"])
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_bytes(b"x")
        (self.da / "thu").mkdir(exist_ok=True)
        k = self.da / "thu" / "nghe-lai.json"
        k.write_text(json.dumps({"1": {"khop": .5, "lech": ["x"], "tep": f.stat().st_mtime}}), encoding="utf-8")
        self.assertIn("nên nghe bằng tai câu 1", mk._tt_nghe_lai(self.da, cfg))
        k.write_text(json.dumps({"1": {"khop": .5, "lech": ["x"], "tep": f.stat().st_mtime - 60}}), encoding="utf-8")
        self.assertEqual(mk._tt_nghe_lai(self.da, cfg), "")

    def test_xong_het_thi_khong_con_buoc(self):
        tt = {m: (True, "") for m, _, _ in mk.VIEC}
        self.assertIsNone(mk.buoc_tiep(tt))


class TestBamNutThat(unittest.TestCase):
    """Mo cua so that (an), bam nut 'Tao du an' roi 'Kiem Excel' tren du an trong."""

    def setUp(self):
        try:
            import tkinter as tk
            self.root = tk.Tk()
        except Exception as e:  # may khong co man hinh
            self.skipTest(f"khong mo duoc Tk: {e}")
        self.root.withdraw()
        self._tmp = tempfile.TemporaryDirectory()
        self._nho = mk.NHO
        mk.NHO = Path(self._tmp.name) / "nho.json"
        self.m = mk.Menu(self.root)
        self.da = Path(self._tmp.name) / "du-an-thu"
        self.m.du_an.set(str(self.da))

    def tearDown(self):
        mk.NHO = self._nho
        self.root.destroy()
        self._tmp.cleanup()

    def _bam(self, viec):
        self.m.bam(viec, cho=True)
        self.m._doc_q()
        return self.m.log.get("1.0", "end")

    def test_nut_cuoi_khong_bi_cat(self):
        """30/12/2026: them nut thu 13 thi Kiem video roi ra ngoai mep duoi cua so."""
        self.m.tom.config(text="Còn việc: 7. Soi cảnh — 2 chỗ cần xem, bấm để sửa")  # dong dai, xuong 2 hang
        self.root.update_idletasks()
        cao = int(self.root.geometry().split("x")[1].split("+")[0]) if self.root.winfo_viewable() else self.root.minsize()[1]
        ty = max(1.0, self.root.winfo_fpixels("1i") / 96)
        cao = max(cao, min(int(740 * ty), self.root.winfo_screenheight() - int(70 * ty)))
        self.assertLessEqual(self.root.winfo_reqheight(), cao)

    def test_tao_roi_kiem(self):
        log = self._bam("tao")
        self.assertTrue((self.da / "du-an.xlsx").exists(), log)
        self.assertIn("XONG", log)
        log = self._bam("kiem")
        self.assertIn("LỖI", log)  # mau chua co clip, chua co giong
        self.assertIn("CÓ LỖI", log)
        self.assertEqual(mk.doc_nho()["du_an"], str(self.da))

    def test_chua_chon_du_an(self):
        self.m.du_an.set("")
        self.m.bam("kiem")
        self.assertIn("Chưa chọn", self.m.log.get("1.0", "end"))


if __name__ == "__main__":
    unittest.main()

class TestCuaSoChinhSua(unittest.TestCase):
    """Nut CHINH SUA: mo cua so (an), sua o + nut sua nhanh, Luu -> Excel doi dung, Hoan tac lay lai."""

    def setUp(self):
        try:
            import tkinter as tk
            self.root = tk.Tk()
        except Exception as e:  # may khong co man hinh
            self.skipTest(f"khong mo duoc Tk: {e}")
        self.root.withdraw()
        self._tmp = tempfile.TemporaryDirectory()
        self._nho = mk.NHO
        mk.NHO = Path(self._tmp.name) / "nho.json"
        self.da = Path(self._tmp.name) / "du-an"
        sys.path.insert(0, str(mk.DAY))
        import khuon
        khuon.main(["tao", str(self.da)])
        self.m = mk.Menu(self.root)
        self.m.du_an.set(str(self.da))

    def tearDown(self):
        mk.NHO = self._nho
        if self.m.cua_sua:
            self.m.cua_sua.w.destroy()
        self.root.destroy()
        self._tmp.cleanup()

    def test_lenh_xem_truoc(self):
        self.assertEqual(mk.lenh("xem", self.da, "v2")[4:], ["xem", str(self.da), "v2"])
        with self.assertRaises(ValueError):
            mk.lenh("xem", self.da, "")

    def test_sua_bang_nut_roi_luu_vao_excel(self):
        from khuon_dung import bang
        self.m.mo_sua()
        cs = self.m.cua_sua
        self.assertIsNotNone(cs)
        ma = [cs.dong[g[0]]["id"] for g in cs.nhom]
        cs.chon_canh(ma.index("v1"))
        cs.bien["k_lon"].set("CHỮ SỬA BẰNG NÚT")
        cs.sua_nhanh({"z0": 1, "z1": 1.12})
        cs.sua_nhanh({"tat_pd": "có"})
        cs.chon_canh(ma.index("h1"))  # doi canh: o cua v1 duoc giu
        self.assertTrue(cs.luu())
        v1 = {x["id"]: x for x in bang.doc(self.da / "du-an.xlsx")["muc"]}["v1"]
        self.assertEqual(v1["khoa"][1], "CHỮ SỬA BẰNG NÚT")
        self.assertEqual(v1["canh"][0][4], 1.12)
        self.assertTrue(v1.get("tat_pd"))
        self.assertFalse(cs.ban)

    def test_trang_chung_luu_va_bao_loi(self):
        from khuon_dung import bang
        self.m.mo_sua()
        cs = self.m.cua_sua
        cs.bien_chung["file_ra"].set("tap-duot.mp4")
        cs.bien_chung["logo"].set("khong-co/logo.png")
        self.assertTrue(cs.luu())
        c = bang.doc(self.da / "du-an.xlsx")["chung"]
        self.assertEqual(c["file_ra"], "tap-duot.mp4")
        self.assertIn("Logo", cs.tt.cget("text"))  # bao loi trang Chung ngay khi luu

    def test_dat_the_3d_bang_nut(self):
        """Nut The do hoa 3D: them canh the moi, chu co dau | duoc doi, luu vao Excel va mo lai dung noi dung."""
        from khuon_dung import bang
        self.m.mo_sua()
        cs = self.m.cua_sua
        n = len(cs.nhom)
        cs.chon_canh(0)
        cs.the_3d()
        the = cs.cua_the
        the.dung()  # chua go chu lon: bao loi, khong them canh
        self.assertEqual(len(cs.nhom), n)
        self.assertIn("thiếu chữ lớn", the.nhac.cget("text"))
        for (v, _, _), x in zip(the.o, ["Vụ này", "ĐƯỢC MÙA|LỚN", "Lúa"]):
            v.set(x)
        the.dung()
        self.assertEqual(len(cs.nhom), n + 1)
        cs.bien["cau"].set("1")
        self.assertTrue(cs.luu())
        m = [x for x in bang.doc(self.da / "du-an.xlsx")["muc"] if x["loai"] == "t" and "|" in str(x.get("the"))]
        self.assertEqual(m[0]["the"], "sao-vang|Vụ này|ĐƯỢC MÙA/LỚN|Lúa")
        cs.the_3d()
        self.assertEqual(cs.cua_the.o[1][0].get(), "ĐƯỢC MÙA/LỚN")
        cs.cua_the.w.destroy()

    def test_cua_so_soi_liet_ke_loi_va_nut_giu(self):
        import json
        (self.da / "soi.json").write_text(json.dumps({"dat": False, "loi_ma": [["v1:a b", "RUNG: v1 (0:08) a b"]]}), encoding="utf-8")
        goi = []
        self.m.chay = lambda viec, o="", sau=None: goi.append((viec, o))
        self.m.mo_soi()
        (ma, sua_nut, giu_nut), = self.m.cua_soi.nut
        giu_nut.invoke()
        self.assertEqual(goi, [("soi", "v1:a b")])
        self.assertIn("Chống rung", self.m.cua_soi.ds.get("1.0", "end"))
        sua_nut.invoke()
        cs = self.m.cua_sua
        self.assertEqual(cs.dong[cs.nhom[cs.chon[0]][0]]["id"], "v1")
        self.m.cua_soi.dong()
        self.assertIsNone(self.m.cua_soi)

    def test_go_sai_khong_luu(self):
        self.m.mo_sua()
        cs = self.m.cua_sua
        truoc = (self.da / "du-an.xlsx").read_bytes()
        cs.bien["toc"].set("nhanh")
        self.assertFalse(cs.luu())
        self.assertIn("Tốc độ", cs.tt.cget("text"))
        self.assertEqual((self.da / "du-an.xlsx").read_bytes(), truoc)

    def test_sua_loi_doc_va_hoan_tac(self):
        from tkinter import messagebox
        from khuon_dung import bang
        self.m.mo_sua()
        cs = self.m.cua_sua
        cs.cau_chon = 1
        cs.o_cau.delete("1.0", "end")
        cs.o_cau.insert("1.0", "Câu sửa trong cửa sổ.")
        self.assertTrue(cs.luu())
        self.assertEqual(bang.doc(self.da / "du-an.xlsx")["pd"][1], "Câu sửa trong cửa sổ.")
        hoi = messagebox.askyesno
        messagebox.askyesno = lambda *a, **k: True
        try:
            cs.hoan_tac()
        finally:
            messagebox.askyesno = hoi
        self.assertNotEqual(bang.doc(self.da / "du-an.xlsx")["pd"][1], "Câu sửa trong cửa sổ.")


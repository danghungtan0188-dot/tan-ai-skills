"""Tieu de nhieu lop (skills/motion-graphics-tan: assets/tieu-de-preset + scripts/render_tieu_de.py).

Khong render video: chi kiem danh sach kieu, nhip (mot nguon trong index.html), ke hoach tieng dong, --xem, va file tieng.
"""

import contextlib
import hashlib
import importlib.util
import io
import re
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
SKILL = REPO / "skills" / "motion-graphics-tan"
sys.path.insert(0, str(SKILL / "scripts"))
spec = importlib.util.spec_from_file_location("render_tieu_de", SKILL / "scripts" / "render_tieu_de.py")
rtd = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rtd)
HTML = (SKILL / "assets" / "tieu-de-preset" / "index.html").read_text(encoding="utf-8")
MOI = ("tit-tin", "con-so", "tin-vui")
SANG = ("kim-sa", "dia-danh", "thu-moi", "dac-san", "dang-cap")  # nhom sang trong 25/12/2026


class TestDanhSachKieu(unittest.TestCase):
    def test_kieu_py_khop_kieu_html(self):
        self.assertEqual(set(rtd.KIEU), set(rtd.doc_vao()))
        for k in MOI:
            self.assertIn(k, rtd.KIEU)

    def test_moi_kieu_co_chu_mau_va_kieu_vao_biet(self):
        for k, vao in rtd.doc_vao().items():
            with self.subTest(k):
                self.assertEqual(len(rtd.MAU_CHU[k]), 4)  # nhan, chinh, phu, vien
                self.assertIn(vao, rtd.NHIP_VAO)

    def test_nhan_bien_html_liet_ke_du_kieu(self):
        nhan = re.search(r'"label":"Kiểu \(([^)]*)\)"', HTML).group(1)
        self.assertEqual({x.strip() for x in nhan.split(",")}, set(rtd.KIEU))

    def test_co_bien_vien(self):
        self.assertIn('"id":"vien"', HTML)
        self.assertIn('id="td-vien"', HTML)

    def test_font_kieu_moi_du_dau_viet(self):
        css = (SKILL / "assets" / "tieu-de-preset" / "fonts" / "font-face.css").read_text(encoding="utf-8")
        for f in ("Anton VN", "Oswald VN", "Great Vibes VN"):
            self.assertIn(f, css)

    def test_nhom_sang_trong(self):
        for k in SANG:
            self.assertIn(k, rtd.KIEU)
        css = (SKILL / "assets" / "tieu-de-preset" / "fonts" / "font-face.css").read_text(encoding="utf-8")
        self.assertIn("Playfair VN", css)
        for tep in re.findall(r"url\('assets/fonts/([^']+)'\)", css):
            self.assertTrue((SKILL / "assets" / "tieu-de-preset" / "fonts" / tep).exists(), tep)

    def test_sheen_icon_py_khop_html(self):
        khoi = HTML[HTML.index("const KIEU = {"):HTML.index("const ICON = {")]
        ten = list(re.finditer(r'^\s+"([\w-]+)":\s+\{', khoi, re.M))
        co_sheen, co_icon = set(), set()
        for i, m in enumerate(ten):
            doan = khoi[m.end(): ten[i + 1].start() if i + 1 < len(ten) else len(khoi)]
            if "sheen: true" in doan:
                co_sheen.add(m.group(1))
            if re.search(r'icon: "\w+"', doan):
                co_icon.add(m.group(1))
        self.assertEqual(co_sheen, rtd.SHEEN)
        self.assertEqual(co_icon, rtd.ICON)

    def test_mau_kenh_trong_tit_tin(self):
        khoi = HTML[HTML.index('"tit-tin"'):HTML.index('"con-so"')]
        for ma in ("#00164E", "#FFCD2D"):  # navy, vang cua so tay thuong hieu ATT
            self.assertIn(ma, khoi)


class TestNhipVaTieng(unittest.TestCase):
    def test_nhip_doc_tu_html(self):
        n = rtd.doc_nhip()
        self.assertGreater(n["T"], 0)
        for vao in rtd.NHIP_VAO - {"go"}:
            self.assertIn(vao, n["vao"])

    def ke(self, kieu, vien="", chinh="ABC", giay=4.0):
        return rtd.ke_am(kieu, {"chinh": chinh, "vien": vien}, giay)

    def ten(self, ds):
        return [e[1] for e in ds]

    def test_moi_kieu_vao_co_tieng_dac_trung_dung_moc_cham(self):
        n = rtd.doc_nhip()
        dac_trung = {"bat": "pop", "dap": "impact", "quet": "whoosh-dai", "troi": "chime", "nhay": "click",
                     "ve": "scratch", "go": "typing", "truot": "click", "dem": "tick"}
        vao = rtd.doc_vao()
        for k in rtd.KIEU:
            with self.subTest(k):
                ds = self.ke(k)
                self.assertIn(dac_trung[vao[k]], self.ten(ds))
                if vao[k] not in ("go", "ve", "nhay", "quet", "dem"):
                    cham = n["T"] + n["vao"][vao[k]] * (rtd.CHAM_BAT if vao[k] == "bat" else 1)
                    self.assertTrue(any(abs(t - cham) < 0.02 for t, ten, _ in ds if ten == dac_trung[vao[k]]), k)

    def test_cac_kieu_khong_cung_mot_bo_tieng(self):
        bo = {tuple(sorted(set(self.ten(self.ke(k))))) for k in rtd.KIEU}
        self.assertGreaterEqual(len(bo), 8)

    def test_vien_chi_co_pop_khi_co_chu(self):
        n = rtd.doc_nhip()
        co = self.ke("tit-tin", vien="08/12/2026")
        khong = self.ke("tit-tin", vien="")
        self.assertEqual(len([e for e in co if e[1] == "pop-vien"]), 1)
        self.assertFalse([e for e in khong if e[1] == "pop-vien"])
        t = [e[0] for e in co if e[1] == "pop-vien"][0]
        self.assertAlmostEqual(t, n["nhan"] + n["vienSau"], delta=0.01)

    def test_go_chu_go_dung_so_ky_tu(self):
        ds = self.ke("go-chu", chinh="CHỐNG LỪA ĐẢO")
        go = [e for e in ds if e[1] == "typing"][0]
        self.assertEqual(go[2]["chars"], len("CHỐNG LỪA ĐẢO".replace(" ", "")))

    def test_tin_vui_co_chuong(self):
        self.assertIn("chime", self.ten(self.ke("tin-vui")))

    def test_anh_kim_quet_co_tieng_lap_lanh_dung_moc(self):
        n, vao = rtd.doc_nhip(), rtd.doc_vao()
        for k in rtd.SHEEN:
            with self.subTest(k):
                t = n["T"] + n["vao"][vao[k]] + n["sheenSau"]
                self.assertTrue(any(abs(x - t) < 0.02 for x, ten, _ in self.ke(k) if ten == "lap-lanh"))
        self.assertNotIn("lap-lanh", self.ten(self.ke("vang-kim")))

    def test_bieu_tuong_co_tieng_bat(self):
        for k in rtd.ICON:
            self.assertIn("pop-icon", self.ten(self.ke(k)))
        self.assertNotIn("pop-icon", self.ten(self.ke("kim-sa")))

    def test_moi_moc_nam_trong_the(self):
        for k in rtd.KIEU:
            for giay in (2.5, 4.0):
                for t, ten, _ in self.ke(k, vien="x", giay=giay):
                    with self.subTest(k=k, giay=giay, ten=ten):
                        self.assertGreaterEqual(t, 0)
                        self.assertLess(t, giay)

    def test_file_tieng_tat_dinh(self):
        with tempfile.TemporaryDirectory() as d:
            a, b = Path(d) / "a.wav", Path(d) / "b.wav"
            rtd.tieng("con-so", {"chinh": "2.500", "vien": "Nguồn: UBND xã"}, 4.0, a)
            rtd.tieng("con-so", {"chinh": "2.500", "vien": "Nguồn: UBND xã"}, 4.0, b)
            self.assertGreater(a.stat().st_size, 10000)
            self.assertEqual(hashlib.sha256(a.read_bytes()).hexdigest(), hashlib.sha256(b.read_bytes()).hexdigest())


class TestChayKho(unittest.TestCase):
    def test_xem_khong_ghi_gi(self):
        with tempfile.TemporaryDirectory() as d:
            ra = Path(d) / "ra"
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                ma = rtd.main(["tit-tin", "--vien", "08/12/2026", "--ra", str(ra), "--xem"])
            self.assertEqual(ma, 0)
            self.assertFalse(ra.exists())
            self.assertIn("tit-tin", out.getvalue())
            self.assertIn("pop-vien", out.getvalue())


if __name__ == "__main__":
    unittest.main()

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
        self.assertEqual(c[3:5], [str(mk.KHUON), "ghep"])
        self.assertEqual(Path(c[c.index("--ra") + 1]), Path.home() / "Desktop" / "le-hoi.mp4")

    def test_dung_canh_va_dung_lai(self):
        c = mk.lenh("dung", self.da, "v1, s3 ", lai=True)
        self.assertEqual(c[4:], ["dung", str(self.da), "v1", "s3", "--lai"])
        self.assertEqual(mk.lenh("dung", self.da)[4:], ["dung", str(self.da)])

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

    def test_bat_mo_cua_so(self):
        s = (REPO_ROOT / "ATT-NEWS.bat").read_text(encoding="utf-8")
        self.assertIn("menu_khuon.py", s)
        self.assertTrue((REPO_ROOT / "skills/bien-tap-video-thong-minh-song-ngu-tan/scripts/menu_khuon.py").exists())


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

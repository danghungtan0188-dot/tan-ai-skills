"""The 3D go chu la ra (motion-graphics-tan/scripts/the_3d.py) va duong noi vao khuon Excel."""
import sys
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "skills" / "bien-tap-video-thong-minh-song-ngu-tan" / "scripts"))
from khuon_dung import bang  # noqa: E402

T3 = bang._the_3d()


class TestTheBaD(unittest.TestCase):
    def test_kiem_chu(self):
        self.assertIsNone(T3.kiem_chu("sao-vang", "Tay|LỚN|a|b"))
        self.assertIn("không có thẻ", T3.kiem_chu("la-hoac", "a|b"))
        self.assertIn("thiếu chữ lớn", T3.kiem_chu("sao-vang", "a"))
        self.assertIn("chỉ có chỗ cho 3", T3.kiem_chu("ba-khau", "a|b|1|2|3|4"))
        self.assertIn("Tên=giá trị", T3.kiem_chu("so-lieu", "a|b|Lúa"))
        self.assertIsNone(T3.kiem_chu("so-lieu", "a|b|Lúa=5 tấn"))

    def test_moi_kieu_co_canh_va_du_file(self):
        s = T3.HTML.read_text(encoding="utf-8")
        for k in T3.KIEU:
            self.assertIn(f"'{k}'", s)
        for x in ("font.css", "bang.jpg"):
            self.assertTrue((T3.HTML.parent / x).exists(), x)
        self.assertTrue(T3._three().exists())
        import re
        for u in re.findall(r"url\('([^']+)'\)", (T3.HTML.parent / "font.css").read_text(encoding="utf-8")):
            self.assertTrue((T3.HTML.parent / u).exists(), u)

    def test_vao_lich_khong_can_clip_va_dai_bang_canh(self):
        """The 3D khong can Clip nen; file ra la dh/the/<ma>.mov, sai chu thi kiem bao ngay."""
        m = {"id": "t1", "loai": "t", "dong": 3, "cau": [1], "the": "sao-vang|Tay|LỚN|a"}
        cfg = {"chung": {}, "pd": {1: "Xin chào."}, "muc": [m]}
        loi = bang.kiem(cfg, REPO / "khong-co")
        self.assertFalse([x for x in loi if "làm nền mờ" in x or "Thẻ 3D" in x], loi)
        m["the"] = "sao-vang|Tay"
        self.assertTrue([x for x in bang.kiem(cfg, REPO / "khong-co") if "Thẻ 3D chưa đúng" in x])

    def test_the_mov_cu_van_can_clip_nen(self):
        m = {"id": "t1", "loai": "t", "dong": 3, "cau": [1], "the": "the.mov"}
        self.assertTrue([x for x in bang.kiem({"chung": {}, "pd": {1: "a"}, "muc": [m]}, REPO / "khong-co") if "làm nền mờ" in x])


if __name__ == "__main__":
    unittest.main()

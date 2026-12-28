"""Kiem caption (bien-tap-video-thong-minh-song-ngu-tan/scripts/kiem_caption.py).

Luat (theo skill tin-da-nen-tang): moi con so trong caption phai co trong kich ban (ke ca kich ban viet so bang chu cho giong
doc); ten rieng (cum >= 2 chu hoa) khong co trong kich ban -> canh bao; khong chu giat tit; toi da 3 hashtag; tieu de <= 70 ky
tu, khong viet hoa toan bo; co canh AI thi phai ghi "Hinh anh minh hoa bang AI"; cau hoi cuoi bai -> canh bao. Loi -> exit 1.
"""

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
LENH = REPO / "skills" / "bien-tap-video-thong-minh-song-ngu-tan" / "scripts" / "kiem_caption.py"
sys.path.insert(0, str(LENH.parent))

import kiem_caption as kc  # noqa: E402

KB = ("Theo dự báo, mùa khô năm hai nghìn không trăm hai mươi sáu đến sớm. Xã An Thạnh Thủy có 2.000 hộ trồng lúa, "
      "mười lăm phần trăm diện tích bị ảnh hưởng. Ông Nguyễn Văn Bình cho biết bà con đã trữ nước ngọt.")


def loi(caption, **kw):
    return [m for m in kc.kiem(caption, KB, **kw) if m[0] == "LOI"]


def canh_bao(caption, **kw):
    return [m for m in kc.kiem(caption, KB, **kw) if m[0] == "CANH-BAO"]


class TestSo(unittest.TestCase):
    def test_so_co_trong_kich_ban_du_viet_bang_chu(self):
        self.assertEqual(loi("Mùa khô 2026 đến sớm, 15% diện tích lúa bị ảnh hưởng. 2.000 hộ trồng lúa."), [])

    def test_so_bia_bi_bat(self):
        ds = loi("Mùa khô 2027 đến sớm, 30% diện tích bị ảnh hưởng.")
        self.assertEqual(sorted(m[1] for m in ds), ["so-khong-co", "so-khong-co"])
        self.assertTrue(any("2027" in m[2] for m in ds))
        self.assertTrue(any("30%" in m[2] for m in ds))

    def test_so_trong_hashtag_va_gio_khong_tinh_sai(self):
        self.assertEqual(loi("Mùa khô 2026. #ATTNEWS #AnThanhThuy"), [])


class TestLuatKhac(unittest.TestCase):
    def test_giat_tit(self):
        self.assertEqual([m[1] for m in loi("SỐC: mùa khô đến sớm!")], ["giat-tit"])
        self.assertEqual([m[1] for m in loi("Bạn sẽ bất ngờ khi biết mùa khô 2026 đến sớm")], ["giat-tit"])

    def test_hashtag_toi_da_3(self):
        self.assertEqual(loi("Mùa khô đến sớm. #ATTNEWS #DongThap #HanMan"), [])
        self.assertEqual([m[1] for m in loi("Mùa khô đến sớm. #ATTNEWS #DongThap #HanMan #NongNghiep")], ["qua-nhieu-hashtag"])

    def test_tieu_de(self):
        dai = "Tiêu đề: " + "Mùa khô đến sớm ở xã An Thạnh Thủy " * 3
        self.assertEqual([m[1] for m in loi(dai)], ["tieu-de-dai"])
        self.assertEqual([m[1] for m in loi("Tiêu đề: MÙA KHÔ ĐẾN SỚM Ở XÃ AN THẠNH THỦY")], ["tieu-de-viet-hoa"])
        self.assertEqual(loi("Tiêu đề: Mùa khô đến sớm ở xã An Thạnh Thủy"), [])

    def test_nhan_ai(self):
        self.assertEqual([m[1] for m in loi("Mùa khô đến sớm.", co_ai=True)], ["thieu-nhan-ai"])
        self.assertEqual(loi("Mùa khô đến sớm.\nHình ảnh minh họa bằng AI.", co_ai=True), [])

    def test_giong_ai_phai_co_dong_nhan(self):
        self.assertEqual([m[1] for m in loi("Mùa khô đến sớm.", giong_ai=True)], ["thieu-nhan-giong"])
        self.assertIn("thieu-nhan-giong", [m[1] for m in loi("Giọng đọc hay ai cũng khen.", giong_ai=True)])
        self.assertEqual(loi("Mùa khô đến sớm.\nGiọng đọc trong video được tạo bằng AI.", giong_ai=True), [])

    def test_ten_rieng_la_canh_bao(self):
        cb = canh_bao("Ông Trần Văn Nam cho biết mùa khô đến sớm.")
        self.assertEqual([m[1] for m in cb], ["ten-khong-co"])
        self.assertEqual(canh_bao("Ông Nguyễn Văn Bình cho biết bà con đã trữ nước ngọt ở An Thạnh Thủy."), [])

    def test_tach_cum_ten(self):
        self.assertEqual(kc._cum_ten("Sáng nay, Ông Lê Văn Tám (Chủ tịch UBND xã) và Bà Hai đến Ấp Tân Hòa. Nước mặn"),
                         ["Ông Lê Văn Tám", "Bà Hai", "Ấp Tân Hòa"])

    def test_cau_hoi_cuoi_bai(self):
        self.assertEqual([m[1] for m in canh_bao("Mùa khô đến sớm.\nBạn đã trữ nước chưa?")], ["hoi-cuoi-bai"])


class TestLenh(unittest.TestCase):
    def test_exit_code(self):
        with tempfile.TemporaryDirectory() as t:
            kb, cap = Path(t) / "kich-ban.txt", Path(t) / "caption.txt"
            kb.write_text(KB, encoding="utf-8")
            cap.write_text("Mùa khô 2026 đến sớm. #ATTNEWS", encoding="utf-8")
            r = subprocess.run([sys.executable, str(LENH), str(cap), "--kich-ban", str(kb)], capture_output=True, text=True,
                               encoding="utf-8", check=False)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            self.assertIn("DAT", r.stdout)
            cap.write_text("Mùa khô 2027 đến sớm.", encoding="utf-8")
            r = subprocess.run([sys.executable, str(LENH), str(cap), "--kich-ban", str(kb)], capture_output=True, text=True,
                               encoding="utf-8", check=False)
            self.assertEqual(r.returncode, 1)
            self.assertIn("2027", r.stdout)


if __name__ == "__main__":
    unittest.main()

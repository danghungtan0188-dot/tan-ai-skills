"""scripts/kiem_nhanh.py: kiem nhanh truoc PR (GitHub att-news khong chay CI vi loi thanh toan)."""

import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "scripts"))

import kiem_nhanh  # noqa: E402


class TestChonTest(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.t = Path(self._tmp.name)
        (self.t / "test_phieu_chot.py").write_text("import phieu_chot", encoding="utf-8")
        (self.t / "test_ky_thuat.py").write_text('SKILL / "dai-logo-ve-net"', encoding="utf-8")
        (self.t / "test_khac.py").write_text("x = 1", encoding="utf-8")

    def tearDown(self):
        self._tmp.cleanup()

    def chon(self, doi):
        return kiem_nhanh.chon_test(doi, self.t)

    def test_doi_script_chay_test_nhac_ten(self):
        self.assertEqual(self.chon(["skills/a/scripts/phieu_chot.py"]), ["test_phieu_chot"])

    def test_ban_chep_claude_agents_cung_tinh(self):
        self.assertEqual(self.chon([".claude/skills/a/scripts/phieu_chot.py"]), ["test_phieu_chot"])

    def test_index_html_lay_ten_thu_muc(self):
        self.assertEqual(self.chon(["skills/m/assets/ky-thuat/dai-logo-ve-net/index.html"]), ["test_ky_thuat"])

    def test_doi_chinh_file_test(self):
        self.assertEqual(self.chon(["tests/test_khac.py"]), ["test_khac"])

    def test_chi_doi_tai_lieu_khong_test_nao(self):
        self.assertEqual(self.chon(["skills/a/references/ghi-chu.md"]), [])

    def test_khong_trung_lap_va_co_thu_tu(self):
        self.assertEqual(self.chon(["skills/a/scripts/phieu_chot.py", "tests/test_phieu_chot.py"]), ["test_phieu_chot"])


class TestDongBo(unittest.TestCase):
    """Ban ~/.claude/skills tro ve thu muc main: o nhanh thi lech la dung, khong tinh la hong."""
    RIENG = "Skill: 37  |  ban sao khop: 74/74\nBan chep rieng o ~/.claude/skills da lech voi repo\n  - motion-graphics-tan"
    THIEU = "Skill: 37  |  ban sao khop: 72/74\nChua dong bo:\n  - x"

    def test_o_nhanh_chi_lech_ban_rieng_thi_dat(self):
        self.assertTrue(kiem_nhanh.dong_bo_dat(1, self.RIENG, "feat/x"))

    def test_o_main_lech_ban_rieng_van_hong(self):
        self.assertFalse(kiem_nhanh.dong_bo_dat(1, self.RIENG, "main"))

    def test_ban_sao_trong_repo_thieu_luon_hong(self):
        self.assertFalse(kiem_nhanh.dong_bo_dat(1, self.THIEU, "feat/x"))


class TestChayThat(unittest.TestCase):
    def test_xem_chi_in_khong_chay(self):
        self.assertEqual(kiem_nhanh.main(["--xem"]), 0)


if __name__ == "__main__":
    unittest.main()

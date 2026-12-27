"""Chuan hoa kich ban truoc khi may doc (bai hoc 26/12/2026: doc sai "40", "74,2", du tieng khi may tu che cau)."""
import contextlib
import io
import sys
import tempfile
import unittest
import wave
from pathlib import Path
from unittest import mock

G = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(G / "skills/tan-giong-doc-ban-tin/scripts"), str(G / "scripts"),
                str(G / "skills/bien-tap-video-thong-minh-song-ngu-tan/scripts")]
import chuan_loi as cl  # noqa: E402
import doc_giong_nhe as dg  # noqa: E402


class TestChuanLoi(unittest.TestCase):
    def test_so_ngay_viet_tat_thanh_chu(self):
        for goc, doc in {
            "giảm từ 40% xuống 0,4%": "giảm từ bốn mươi phần trăm xuống không phẩy bốn phần trăm",
            "đạt 74,2 triệu đồng": "đạt bảy mươi tư phẩy hai triệu đồng",
            "tăng 9-10%": "tăng chín đến mười phần trăm",
            "ngày 22-5-2026": "ngày hai mươi hai tháng năm năm hai nghìn không trăm hai mươi sáu",
            "ngày 22-5": "ngày hai mươi hai tháng năm",
            "lần thứ XIV, quý I": "lần thứ mười bốn, quý một",
            "UBND xã – đơn vị đi đầu": "Ủy ban nhân dân xã, đơn vị đi đầu",
        }.items():
            self.assertEqual(cl.chuan(goc), doc)
            self.assertEqual(cl.con_sai(doc), [])

    def test_cho_khong_doan_duoc_thi_bao_loi(self):
        for goc in ("đạt 15/15 chỉ tiêu", "sản phẩm OCOP", "triệu đồng/người"):
            self.assertTrue(cl.con_sai(cl.chuan(goc)), goc)

    def test_cach_doc_rieng(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "cach-doc.txt"
            p.write_text("# ghi chú\nOCOP = ô cốp\n15/15 = mười lăm trên mười lăm\n", encoding="utf-8")
            doc = cl.chuan("đạt 15/15 chỉ tiêu OCOP", cl.doc_cach_doc(p))
        self.assertEqual(doc, "đạt mười lăm trên mười lăm chỉ tiêu ô cốp")
        self.assertEqual(cl.con_sai(doc), [])


class TestCheVe(unittest.TestCase):
    def test_ve_ngan_va_khong_mat_chu(self):
        c = ("Đảng bộ và nhân dân toàn xã đoàn kết một lòng, vượt qua khó khăn, hoàn thành nhiều chỉ tiêu quan trọng "
             "để xây dựng quê hương ngày càng giàu đẹp và văn minh với quyết tâm cao nhất trong năm mới. Chào xuân.")
        ve = cl.che_ve(c)
        self.assertTrue(all(len(v) <= cl.TOI_DA for v in ve), ve)
        self.assertEqual(" ".join(ve), c)

    def test_khong_co_cho_ngat_thi_bao_loi(self):
        self.assertIn("vế dài", cl.con_sai("nhân dân " * 15)[0])


class TestDocTungVe(unittest.TestCase):
    def test_doc_tung_ve_roi_noi_co_khoang_lang(self):
        da_doc = []

        def doc_mot(_, chu, ra):
            da_doc.append(chu)
            with wave.open(str(ra), "wb") as w:
                w.setnchannels(1); w.setsampwidth(2); w.setframerate(1000)
                w.writeframes(b"\1\0" * 500)

        with tempfile.TemporaryDirectory() as d:
            ra = Path(d) / "01_1.wav"
            dg.doc_doan(None, ["vế một", "vế hai"], ra, doc_mot)
            with wave.open(str(ra)) as w:
                self.assertEqual(w.getnframes(), 500 + 180 + 500)
            self.assertEqual([p.name for p in Path(d).iterdir()], ["01_1.wav"])
        self.assertEqual(da_doc, ["vế một", "vế hai"])

    def test_con_loi_thi_khong_nap_may_doc(self):
        with tempfile.TemporaryDirectory() as d:
            kb = Path(d) / "kb.txt"
            kb.write_text("Đạt 15/15 chỉ tiêu.", encoding="utf-8")
            with mock.patch.object(sys, "argv", ["x", str(kb), d, "--mau", "m.wav", "--loi-mau", "l.txt"]), \
                    contextlib.redirect_stdout(io.TextIOWrapper(io.BytesIO(), encoding="utf-8")):
                with self.assertRaises(SystemExit) as e:
                    dg.main()
        self.assertIn("CHƯA ĐỌC", str(e.exception))

    def test_khuon_khong_doc_khi_loi_chua_dat(self):
        import khuon
        with tempfile.TemporaryDirectory() as d, contextlib.redirect_stdout(io.StringIO()):
            self.assertIsNone(khuon.chuan_loi_doc(Path(d), {1: "đạt 15/15"}, [1]))
            self.assertEqual(khuon.chuan_loi_doc(Path(d), {1: "đạt 40%"}, [1]), {1: "đạt bốn mươi phần trăm"})


if __name__ == "__main__":
    unittest.main()

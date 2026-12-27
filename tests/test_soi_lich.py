"""Soi canh truoc khi dung: canh lap, rung, het clip phai chan duoc buoc dung (bai hoc video Dau an 2026)."""
import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

SC = Path(__file__).resolve().parents[1] / "skills/bien-tap-video-thong-minh-song-ngu-tan/scripts"
sys.path.insert(0, str(SC))
import soi_lich as sl  # noqa: E402


def c(clip, vao, ra=None):
    return [clip, vao, 1.0, 1.0, 1.1, 0.5, 0.5] + ([ra] if ra is not None else [])


def lich(*muc):
    t, ra = 0.0, []
    for i, (dai, them) in enumerate(muc, 1):
        ra.append(dict(id=f"v{i}", t0=t, dai=dai, **them))
        t += dai
    return dict(fps=25, tong=t, muc=ra, chung={})


class TestKhuc(unittest.TestCase):
    def test_chia_thoi_luong_nhu_luc_dung(self):
        ks = sl.khuc(lich((10, dict(canh=[c("A", 1, 4), c("B", 0), ["anh", "C", 2, 1, 1.1, .5, .5]]))))
        self.assertEqual([(k["clip"], k["vao"], k["ra"], k["luc"]) for k in ks],
                         [("A", 1, 4, 0.0), ("B", 0, 3.5, 3.0), ("C", 2, 2, 6.5)])


class TestLap(unittest.TestCase):
    def dem(self, *muc):
        loi, nhac = sl.tim_lap(sl.khuc(lich(*muc)))
        return len(loi), len(nhac)

    def test_chong_khuc_la_lap(self):
        self.assertEqual(self.dem((5, dict(canh=[c("A", 0)])), (5, dict(canh=[c("A", 3)]))), (1, 0))

    def test_noi_sat_nhau_o_hai_canh_van_la_lap(self):
        self.assertEqual(self.dem((5, dict(canh=[c("A", 0)])), (5, dict(canh=[c("A", 5.4)]))), (1, 0))

    def test_cach_xa_hoac_khac_clip_thi_khong(self):
        self.assertEqual(self.dem((5, dict(canh=[c("A", 0)])), (5, dict(canh=[c("A", 6.5)])), (5, dict(canh=[c("B", 0)]))), (0, 0))

    def test_nen_mo_chi_nhac(self):
        self.assertEqual(self.dem((5, dict(canh=[c("A", 0)])), (5, dict(nen=["A", 0, 1]))), (0, 1))


class TestGiongHinh(unittest.TestCase):
    def test_hai_clip_khac_nhau_nhung_hinh_nhu_mot(self):
        import numpy as np
        r = np.random.default_rng(1)

        def tho():
            return np.kron(r.integers(0, 255, (18, 32, 1)), np.ones((8, 8, 3))).astype(np.uint8)

        a, b = tho(), tho()
        ks = sl.khuc(lich((5, dict(canh=[c("A", 0)])), (5, dict(canh=[c("B", 0)])), (5, dict(canh=[c("C", 0)]))))
        loi = sl.tim_giong(ks, [[a], [b], [np.clip(a.astype(int) + 8, 0, 255).astype(np.uint8)]])
        self.assertEqual([x[0] for x in loi], ["v3:C"])


class TestSoiChanDung(unittest.TestCase):
    def setUp(self):
        self.td = tempfile.TemporaryDirectory()
        self.addCleanup(self.td.cleanup)
        self.da = Path(self.td.name)
        (self.da / "clip").mkdir()
        for n in "AB":
            (self.da / "clip" / f"{n}.mp4").write_bytes(b"")

    def soi(self, L, rung=0.2, dai=60, **kw):
        (self.da / "lich.json").write_text(json.dumps(L), encoding="utf-8")
        with mock.patch.object(sl, "do_dai_clip", return_value=dai), contextlib.redirect_stdout(io.StringIO()):
            return sl.soi(self.da, do_clip=lambda *_: [0.1, rung], anh=False, **kw)

    def test_dat_thi_cho_dung_doi_canh_thi_chan_lai(self):
        L = lich((5, dict(canh=[c("A", 0)])))
        self.assertIn("Chưa soi", sl.chan_dung(self.da, L))
        self.assertEqual(self.soi(L), 0)
        self.assertIsNone(sl.chan_dung(self.da, L))
        self.assertIn("đã đổi", sl.chan_dung(self.da, lich((5, dict(canh=[c("A", 2)])))))

    def test_rung_va_het_clip_bi_chan(self):
        L = lich((5, dict(canh=[c("A", 0)])))
        self.assertEqual(self.soi(L, rung=2.0), 1)
        self.assertIn("RUNG", sl.chan_dung(self.da, L))
        self.assertEqual(self.soi(L, dai=3), 1)
        self.assertIn("NGẮN", sl.chan_dung(self.da, L))

    def test_nguoi_dung_cho_qua_thi_duoc_dung(self):
        L = lich((5, dict(canh=[c("A", 0)])))
        self.assertEqual(self.soi(L, rung=2.0, cho_qua=["v1:A"]), 0)
        self.assertIsNone(sl.chan_dung(self.da, L))

    def test_khuon_dung_dung_lai_khi_soi_chua_dat(self):
        import khuon
        L = lich((5, dict(canh=[c("A", 0)])), (5, dict(canh=[c("A", 1)])))
        with mock.patch.object(khuon, "soi", return_value=1) as s, contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(khuon._soi_truoc_khi_dung(self.da, L), 1)
        s.assert_called_once()


if __name__ == "__main__":
    unittest.main()

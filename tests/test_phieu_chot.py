"""Phieu chot dau + cong giao (bai hoc video tri an 23/12/2026): may phai CHAN that, khong chi ghi chu.

Chay: python -m unittest tests.test_phieu_chot -v
"""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "skills" / "bien-tap-video-thong-minh-song-ngu-tan" / "scripts"))
import phieu_chot  # noqa: E402

HOOK = REPO / "kenh" / "hooks" / "chan_phieu_chot.py"


def phieu_dat(goc: Path) -> dict:
    """Phieu da dien du, nguoi dung da duyet, cham du PASS co so do."""
    (goc / "mau.wav").write_bytes(b"x")
    (goc / "logo.png").write_bytes(b"x")
    p = phieu_chot.phieu_mau()
    p["video"] = "Tri an thuong binh"
    p["giong"]["file_mau"] = "mau.wav"
    p["kieu_chu"] = "que-huong"
    p["banner"] = "banner_dai do"
    p["tieng_that"] = True
    p["thanh_phan_dung_lai"] = [{"ten": "logo", "file_goc": "logo.png"}]
    p["duyet"] = {"nguoi_dung": True, "ngay": "2026-12-24", "loi_duyet": "Làm luôn"}
    for m in phieu_chot.MUC_CHAM:
        p["cham"][m] = {"ket_qua": "PASS", "bang_chung": "-14.5 LUFS"}
    p["cham"]["diem"] = 9.2
    video = goc / "ra" / "ban.mp4"
    video.parent.mkdir(exist_ok=True)
    video.write_bytes(b"ban dung 1")
    phieu_chot.gan_file(p, video)
    return p


class TestPhieuChotDau(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.goc = Path(self._tmp.name)
        self.p = phieu_dat(self.goc)

    def tearDown(self):
        self._tmp.cleanup()

    def test_phieu_du_thi_dat(self):
        self.assertEqual(phieu_chot.kiem_phieu(self.p, self.goc), [])
        self.assertEqual(phieu_chot.kiem_giao(self.p, self.goc), [])

    def test_phieu_mau_chua_dien_bi_chan(self):
        loi = phieu_chot.kiem_phieu(phieu_chot.phieu_mau(), self.goc)
        for muc in ("video", "kieu_chu", "banner", "tieng_that", "duyet"):
            self.assertTrue(any(x.startswith(muc) for x in loi), muc)

    def test_giong_khac_binh_phan_khi_anh_chua_chon(self):
        self.p["giong"]["ten"] = "Hùng Tân chân thật - script"
        self.assertTrue(any("giong" in x for x in phieu_chot.kiem_phieu(self.p, self.goc)))
        self.p["giong"]["nguoi_dung_chon"] = True
        self.assertEqual(phieu_chot.kiem_phieu(self.p, self.goc), [])

    def test_file_mau_giong_khong_co_that(self):
        self.p["giong"]["file_mau"] = "khong-co.wav"
        self.assertTrue(any("file mẫu giọng" in x for x in phieu_chot.kiem_phieu(self.p, self.goc)))

    def test_tieng_do_hoa_ngoai_laser(self):
        self.p["tieng_do_hoa"] = "whoosh-pop"
        self.assertTrue(any(x.startswith("tieng_do_hoa") for x in phieu_chot.kiem_phieu(self.p, self.goc)))

    def test_loc_tap_am_cu(self):
        self.p["loc_tap_am"] = "afftdn=nf=-28"
        self.assertTrue(any(x.startswith("loc_tap_am") for x in phieu_chot.kiem_phieu(self.p, self.goc)))
        self.p["tieng_that"] = False
        self.assertEqual(phieu_chot.kiem_phieu(self.p, self.goc), [])

    def test_thanh_phan_dung_lai_khong_co_file_goc(self):
        self.p["thanh_phan_dung_lai"].append({"ten": "the mo laser", "file_goc": ""})
        self.assertTrue(any("the mo laser" in x for x in phieu_chot.kiem_phieu(self.p, self.goc)))

    def test_muc_diem_duoi_9(self):
        self.p["muc_diem"] = 8
        self.assertTrue(any(x.startswith("muc_diem") for x in phieu_chot.kiem_phieu(self.p, self.goc)))

    def test_chua_duyet(self):
        self.p["duyet"]["loi_duyet"] = ""
        self.assertTrue(any(x.startswith("duyet") for x in phieu_chot.kiem_phieu(self.p, self.goc)))


class TestCongGiao(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.goc = Path(self._tmp.name)
        self.p = phieu_dat(self.goc)

    def tearDown(self):
        self._tmp.cleanup()

    def test_diem_8_5_khong_duoc_giao(self):
        self.p["cham"]["diem"] = 8.5
        self.assertTrue(any("8.5 < 9" in x for x in phieu_chot.kiem_giao(self.p, self.goc)))

    def test_muc_fail_khong_duoc_giao(self):
        self.p["cham"]["tap_am"] = {"ket_qua": "FAIL", "bang_chung": "nen on -37 dB"}
        self.assertTrue(any(x.startswith("cham.tap_am") for x in phieu_chot.kiem_giao(self.p, self.goc)))

    def test_pass_khong_so_do(self):
        self.p["cham"]["thanh_phan_dung_lai"] = {"ket_qua": "PASS", "bang_chung": "nhìn ổn"}
        self.assertTrue(any("số đo" in x for x in phieu_chot.kiem_giao(self.p, self.goc)))

    def test_render_lai_sau_khi_cham_bi_chan(self):
        (self.goc / "ra" / "ban.mp4").write_bytes(b"ban dung 2, da render lai")
        self.assertTrue(any("đã đổi sau khi chấm" in x for x in phieu_chot.kiem_giao(self.p, self.goc)))

    def test_chua_gan_file(self):
        self.p["cham"]["file"] = {"duong": "", "dau_van": ""}
        self.assertTrue(any(x.startswith("cham.file") for x in phieu_chot.kiem_giao(self.p, self.goc)))

    def test_thoi_luong_lech_so_voi_tham_khao(self):
        self.p["tham_khao"] = {"video": "mau.mp4", "thoi_luong": 60}
        self.assertTrue(any(x.startswith("cham.thoi_luong") for x in phieu_chot.kiem_giao(self.p, self.goc)))
        self.p["cham"]["thoi_luong"] = {"ket_qua": "PASS", "bang_chung": "62.0 s so với 60 s, lệch 3.3%"}
        self.assertEqual(phieu_chot.kiem_giao(self.p, self.goc), [])

    def test_dau_van_file_lon_doi_o_cuoi(self):
        f = self.goc / "lon.mp4"
        f.write_bytes(b"a" * (20 << 20))
        truoc = phieu_chot.dau_van(f)
        with f.open("r+b") as g:
            g.seek(-10, 2)
            g.write(b"b" * 10)
        self.assertNotEqual(truoc, phieu_chot.dau_van(f))

    def test_chua_tu_cham(self):
        self.p["cham"]["diem"] = None
        self.assertTrue(any(x.startswith("cham.diem") for x in phieu_chot.kiem_giao(self.p, self.goc)))


@unittest.skipUnless(HOOK.exists(), "hook chi co trong att-news (kenh/)")
class TestHookChanPhieuChot(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.du_an = Path(self._tmp.name) / "kenh" / "du-an" / "thu-chot"
        self.du_an.mkdir(parents=True)

    def tearDown(self):
        self._tmp.cleanup()

    def chay(self, lenh: str, cwd: str | None = None) -> subprocess.CompletedProcess:
        payload = {"tool_name": "Bash", "tool_input": {"command": lenh}, "cwd": cwd or self._tmp.name}
        return subprocess.run([sys.executable, str(HOOK)], input=json.dumps(payload), capture_output=True,
                              text=True, encoding="utf-8")

    def ghi(self, p: dict):
        phieu_chot.ghi_phieu(self.du_an, p)

    def test_dung_khi_chua_co_phieu_bi_chan(self):
        r = self.chay(f"python {self.du_an / 'dung.py'}")
        self.assertEqual(r.returncode, 2)
        self.assertIn("chua co phieu chot", r.stderr)

    def test_dung_trong_cwd_du_an_bi_chan(self):
        self.assertEqual(self.chay("python dung.py --doan 3", cwd=str(self.du_an)).returncode, 2)

    def test_dung_khi_phieu_dat_thi_qua(self):
        self.ghi(phieu_dat(self.du_an))
        self.assertEqual(self.chay(f"python {self.du_an / 'tron.py'}").returncode, 0)

    def test_dung_khi_phieu_chua_duyet_bi_chan(self):
        p = phieu_dat(self.du_an)
        p["duyet"]["nguoi_dung"] = False
        self.ghi(p)
        r = self.chay(f"python {self.du_an / 'ghep.py'}")
        self.assertEqual(r.returncode, 2)
        self.assertIn("duyet", r.stderr)

    def test_giao_ra_desktop_khi_diem_duoi_muc_bi_chan(self):
        p = phieu_dat(self.du_an)
        p["cham"]["diem"] = 8.5
        self.ghi(p)
        r = self.chay(f'cp "{self.du_an / "ra" / "ban.mp4"}" "C:/Users/x/Desktop/tri-an.mp4"')
        self.assertEqual(r.returncode, 2)
        self.assertIn("GIAO", r.stderr)
        # cung phieu do, lenh dung (khong ra Desktop) van duoc chay de sua tiep
        self.assertEqual(self.chay(f"python {self.du_an / 'dung.py'}").returncode, 0)

    def test_giao_khi_dat_thi_qua(self):
        self.ghi(phieu_dat(self.du_an))
        r = self.chay(f'cp "{self.du_an / "ra" / "ban.mp4"}" "C:/Users/x/Desktop/tri-an.mp4"')
        self.assertEqual(r.returncode, 0, r.stderr)

    def test_doc_clip_tu_desktop_khong_phai_giao(self):
        self.ghi(phieu_dat(self.du_an) | {"cham": {}})
        r = self.chay(f'ffmpeg -i "C:/Users/x/Desktop/clip.mp4" -c copy "{self.du_an / "media" / "clip.mp4"}"')
        self.assertEqual(r.returncode, 0, r.stderr)

    def test_lenh_ngoai_du_an_khong_dung_toi(self):
        self.assertEqual(self.chay("python scripts/video_qa.py a.mp4 --strict").returncode, 0)
        self.assertEqual(self.chay("cp a.mp4 C:/Users/x/Desktop/a.mp4").returncode, 0)

    def test_git_bash_duong_dan(self):
        r = self.chay("cd /d/GitHub/att-news/kenh/du-an/khong-co-that && python dung.py")
        self.assertEqual(r.returncode, 2)


if __name__ == "__main__":
    unittest.main()

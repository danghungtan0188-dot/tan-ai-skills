"""Phieu chot dau + cong giao (bai hoc video tri an 23/12/2026): may phai CHAN that, khong chi ghi chu.

Chay: python -m unittest tests.test_phieu_chot -v
"""

import json
import subprocess
import sys
import tempfile
import unittest
from unittest import mock
import wave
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
    # Bai hoc 23/12 vong (1) + (3): canh trao khong chu, chu banner dung nguyen van da duyet.
    p["canh_sach"] = [{"t0": 60, "t1": 75, "ly_do": "trao sổ tiết kiệm"}]
    p["ten_chuc_danh"] = ["Ông Ngô Văn Sơn – Thương binh, ấp Bình Thọ"]
    p["duyet"] = {"nguoi_dung": True, "ngay": "2026-12-24", "loi_duyet": "Làm luôn"}
    for m in phieu_chot.MUC_CHAM:
        p["cham"][m] = {"ket_qua": "PASS", "bang_chung": "-14.5 LUFS"}
    p["chua_kiem"] = []
    p["cham"]["diem"] = 9.2
    video = goc / "ra" / "ban.mp4"
    video.parent.mkdir(exist_ok=True)
    video.write_bytes(b"ban dung 1")
    phieu_chot.gan_file(p, video)
    ghi_lop_chu(goc, [
        {"loai": "capcut", "t0": 10, "t1": 13, "chu": "Uống nước nhớ nguồn"},
        {"loai": "banner", "t0": 40, "t1": 46, "chu": "Ông  Ngô Văn Sơn – Thương binh, ấp Bình Thọ"},
    ])
    nhap = goc / "ra" / "nhap.mp4"
    nhap.write_bytes(b"ban nhap")
    p["bai_hoc"] = [{"chu_de": "giọng", "ngay": "2026-12-28", "bai": "đọc lại 24 câu", "cach_tranh": "duyệt mẫu trước"}]
    p["tham_dinh"] = bao_cao(p)
    p["ban_nhap"] = {"file": "ra/nhap.mp4", "nguoi_dung_duyet": False, "gop_y": ""}
    phieu_chot.duyet_nhap(p, goc, "ok, làm bản đẹp")
    goi_mau(goc, p)
    return p


def bao_cao(p: dict, **sua) -> dict:
    """Bao cao dat cua nguoi kiem rieng, gan dung file dang cham."""
    td = phieu_chot.de_tham_dinh(p)
    for m in td["muc"].values():
        m.update(ket_qua="PASS", bang_chung="xem 0:05, 1:12")
    return {**td, "nguoi_kiem": "video-reviewer", "diem": 9.0, "yeu_nhat": "1:12 chữ hơi nhỏ", **sua}


def ghi_wav(tep: Path, giay: float) -> None:
    with wave.open(str(tep), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(8000)
        w.writeframes(b"\0\0" * int(8000 * giay))


def goi_mau(goc: Path, p: dict, loi_duyet: str = "Được, dựng đi") -> None:
    """Goi mau 6 thu da gui va nguoi dung da duyet."""
    d = goc / "thu" / "mau"
    d.mkdir(parents=True, exist_ok=True)
    ghi_wav(d / "giong.wav", 16)
    for ten in ("tieu-de", "the", "banner", "hieu-ung", "bang-canh"):
        (d / f"{ten}.jpg").write_bytes(ten.encode())
    phieu_chot.ghi_mau(p, goc, {"giong": d / "giong.wav", "tieu_de": d / "tieu-de.jpg", "the": d / "the.jpg",
                                "banner": d / "banner.jpg", "hieu_ung": d / "hieu-ung.jpg", "bang_canh": d / "bang-canh.jpg"}, 9.1, "thẻ hơi nhiều chữ")
    if loi_duyet:
        phieu_chot.duyet_mau(p, goc, loi_duyet)


def ghi_lop_chu(goc: Path, lop: list) -> None:
    (goc / "lop_chu.json").write_text(json.dumps(lop, ensure_ascii=False), encoding="utf-8")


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
        goi_mau(self.goc, self.p)  # doi giong thi phai gui mau moi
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

    def test_canh_sach_va_ten_chua_chot(self):
        p = phieu_chot.phieu_mau()
        loi = phieu_chot.kiem_phieu(p, self.goc)
        self.assertTrue(any(x.startswith("canh_sach") for x in loi))
        self.assertTrue(any(x.startswith("ten_chuc_danh") for x in loi))
        # Ghi ro "khong co" ([]) la da chot.
        self.p["canh_sach"] = []
        self.p["ten_chuc_danh"] = []
        self.assertFalse(any(x.startswith(("canh_sach", "ten_chuc_danh")) for x in phieu_chot.kiem_phieu(self.p, self.goc)))

    def test_canh_sach_sai_dang(self):
        self.p["canh_sach"] = [{"t0": 75, "t1": 60}]
        self.assertTrue(any(x.startswith("canh_sach") for x in phieu_chot.kiem_phieu(self.p, self.goc)))

    def test_chua_duyet(self):
        self.p["duyet"]["loi_duyet"] = ""
        self.assertTrue(any(x.startswith("duyet") for x in phieu_chot.kiem_phieu(self.p, self.goc)))


class TestBaiHocCu(unittest.TestCase):
    """Bai hoc co ghi ma khong ap dung: nhan viec la phai hien ra, chua ghi cach tranh thi khong dung."""

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.goc = Path(self._tmp.name) / "du-an"
        self.goc.mkdir()
        self.nk = Path(self._tmp.name) / "nhat-ky.md"
        self.nk.write_text(
            "| 2026-10-01 | A | 1:00 | giọng cũ, phải đọc lại giọng | `x` |\n"
            "| 2026-12-01 | B | 2:00 | giọng mới, đọc lại hai lần | `x` |\n"
            "| 2026-12-02 | công cụ | — | giọng giọng giọng của công cụ | `x` |\n"
            "| 2026-11-01 | C | 1:30 | bảng thông báo triều cường bị mờ | `x` |\n", encoding="utf-8")

    def tearDown(self):
        self._tmp.cleanup()

    def test_lay_bai_moi_nhat_cua_chu_de_va_bai_giong_viec(self):
        bai = [x["bai"] for x in phieu_chot.bai_hoc_lien_quan("tin triều cường", self.nk)]
        self.assertEqual(bai, ["giọng mới, đọc lại hai lần", "bảng thông báo triều cường bị mờ"])

    def test_nhat_ky_that_ra_du_chu_de(self):
        ds = phieu_chot.bai_hoc_lien_quan("dựng bản tin")
        self.assertEqual([x["chu_de"] for x in ds][:len(phieu_chot.CHU_DE_BAI_HOC)], list(phieu_chot.CHU_DE_BAI_HOC))
        self.assertLessEqual(len(ds), phieu_chot.SO_BAI_HOC)

    def test_chua_ghi_cach_tranh_thi_chua_duoc_dung(self):
        p = phieu_dat(self.goc)
        p["bai_hoc"] = None
        self.assertEqual(len(phieu_chot.kiem_phieu(p, self.goc)), 1)
        phieu_chot.ghi_phieu(self.goc, p)
        self.assertEqual(phieu_chot.main(["bai-hoc", str(self.goc)]), 1)
        n = len(phieu_chot.doc_phieu(self.goc)["bai_hoc"])
        self.assertEqual(phieu_chot.main(["bai-hoc", str(self.goc), str(n + 1), "sai số"]), 1)
        for i in range(1, n + 1):
            ma = phieu_chot.main(["bai-hoc", str(self.goc), str(i), "duyệt mẫu trước khi dựng"])
        self.assertEqual(ma, 0)
        self.assertEqual(phieu_chot.kiem_phieu(phieu_chot.doc_phieu(self.goc), self.goc), [])


class TestNguoiKhacKiem(unittest.TestCase):
    """Luat 'nguoi dung khong tu cham' phai la chot: thieu bao cao rieng dung file nay thi khong giao."""

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.goc = Path(self._tmp.name)
        self.p = phieu_dat(self.goc)

    def tearDown(self):
        self._tmp.cleanup()

    def loi(self, **sua):
        self.p["tham_dinh"] = bao_cao(self.p, **sua)
        return phieu_chot.kiem_giao(self.p, self.goc)

    def test_du_bao_cao_thi_qua(self):
        self.assertEqual(self.loi(), [])
        self.assertEqual(self.loi(nguoi_kiem="người: Anh Tư"), [])

    def test_chua_co_bao_cao_thi_chan(self):
        self.p["tham_dinh"] = {}
        self.assertEqual(len(phieu_chot.kiem_giao(self.p, self.goc)), 1)

    def test_nguoi_dung_tu_kiem_ban_khac_diem_thap_thieu_yeu_nhat_deu_chan(self):
        for sua in ({"nguoi_kiem": "video-editor"}, {"nguoi_kiem": ""}, {"dau_van": "1:khac"}, {"diem": 8.9},
                    {"diem": None}, {"diem": True}, {"yeu_nhat": ""}):
            self.assertEqual(len(self.loi(**sua)), 1, sua)

    def test_tung_muc_phai_dat_va_co_moc_giay(self):
        for kq, bc in (("FAIL", "0:42 mặt bị cắt"), ("", ""), ("PASS", "ổn cả"), ("NOT RUN", "")):
            td = bao_cao(self.p)
            td["muc"]["hinh_khop_loi"] = {"ket_qua": kq, "bang_chung": bc}
            self.p["tham_dinh"] = td
            self.assertEqual(len(phieu_chot.kiem_giao(self.p, self.goc)), 1, kq)

    def test_giong_chua_nghe_duoc_thi_phai_khai(self):
        td = bao_cao(self.p)
        td["muc"]["giong"] = {"ket_qua": "NOT RUN", "bang_chung": ""}
        self.p["tham_dinh"] = td
        self.assertEqual(len(phieu_chot.kiem_giao(self.p, self.goc)), 1)
        td["chua_kiem"] = ["giọng: máy không nghe được cảm xúc"]
        self.assertEqual(phieu_chot.kiem_giao(self.p, self.goc), [])

    def test_de_kiem_khong_lo_diem_tu_cham(self):
        self.p["cham"]["diem"] = 9.7
        self.assertNotIn("9.7", json.dumps(phieu_chot.de_tham_dinh(self.p)))

    def test_lenh_ghi_bao_cao_va_render_lai_thi_het_hieu_luc(self):
        td = bao_cao(self.p)
        self.p["tham_dinh"] = {}
        phieu_chot.ghi_phieu(self.goc, self.p)
        f = self.goc / "bao-cao.json"
        f.write_text(json.dumps(td, ensure_ascii=False), encoding="utf-8")
        self.assertEqual(phieu_chot.main(["tham-dinh", str(self.goc), str(f), "--xem"]), 0)
        self.assertEqual(phieu_chot.doc_phieu(self.goc)["tham_dinh"], {})
        self.assertEqual(phieu_chot.main(["tham-dinh", str(self.goc), str(f)]), 0)
        p = phieu_chot.doc_phieu(self.goc)
        ban = self.goc / "ra" / "ban.mp4"
        ban.write_bytes(b"ban dung 2")
        phieu_chot.gan_file(p, ban)
        self.assertEqual(phieu_chot.kiem_giao(p, self.goc),
                         ["tham_dinh: báo cáo của bản khác (đã render lại) -> cho kiểm lại bản này"])


class TestDuyetMau(unittest.TestCase):
    """28/12/2026 (video gia co de): dung xong ca phim moi dua nghe giong -> doc lai 24 cau, dung lai 20 canh.
    Tu nay phai gui goi mau va co nguyen van loi duyet thi moi duoc dung."""

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.goc = Path(self._tmp.name)
        self.p = phieu_dat(self.goc)

    def tearDown(self):
        self._tmp.cleanup()

    def loi(self):
        return [x for x in phieu_chot.kiem_phieu(self.p, self.goc) if x.startswith("mau")]

    def test_du_mau_va_da_duyet_thi_qua(self):
        self.assertEqual(self.loi(), [])

    def test_chua_gui_mau_thi_chan_du_phieu_da_duyet(self):
        for trong in (None, {}):
            self.p["mau"] = trong
            self.assertTrue(self.loi(), trong)
        del self.p["mau"]
        self.assertTrue(self.loi())

    def test_gui_mau_ma_chua_co_loi_duyet_thi_chan(self):
        goi_mau(self.goc, self.p, loi_duyet="")
        self.assertTrue(any("chưa duyệt" in x for x in self.loi()))

    def test_gui_mau_moi_thi_loi_duyet_cu_het_hieu_luc(self):
        goi_mau(self.goc, self.p, loi_duyet="")
        self.assertFalse(self.p["mau"].get("loi_duyet"))

    def test_doi_giong_kieu_chu_banner_sau_khi_duyet_thi_chan(self):
        for doi in (lambda p: p["giong"].update(ten="Đức Trí"), lambda p: p.update(kieu_chu="khac"),
                    lambda p: p.update(banner="tin-xa xanh")):
            self.p = phieu_dat(self.goc)
            doi(self.p)
            self.assertTrue(any("đã đổi" in x for x in self.loi()))

    def test_sua_file_mau_sau_khi_duyet_thi_chan(self):
        (self.goc / "thu/mau/banner.jpg").write_bytes(b"khac")
        self.assertTrue(any("banner" in x and "đã đổi" in x for x in self.loi()))

    def test_mat_file_mau_thi_chan(self):
        (self.goc / "thu/mau/giong.wav").unlink()
        self.assertTrue(any("giong" in x for x in self.loi()))

    def test_mau_giong_qua_ngan_hoac_qua_dai_khong_nhan(self):
        d = self.goc / "thu/mau"
        for giay in (4, 60):
            ghi_wav(d / "giong.wav", giay)
            with self.assertRaises(ValueError):
                phieu_chot.ghi_mau(self.p, self.goc, {"giong": d / "giong.wav", "tieu_de": "khong", "the": "khong",
                                   "banner": "khong", "hieu_ung": "khong", "bang_canh": d / "bang-canh.jpg"}, 9, "x")

    def test_video_khong_co_the_thi_ghi_khong_con_giong_va_bang_canh_bat_buoc(self):
        d = self.goc / "thu/mau"
        du = {"giong": d / "giong.wav", "tieu_de": "khong", "the": "khong", "banner": "khong", "hieu_ung": "khong", "bang_canh": d / "bang-canh.jpg"}
        phieu_chot.ghi_mau(self.p, self.goc, du, 9, "x")
        phieu_chot.duyet_mau(self.p, self.goc, "ok")
        self.assertEqual(self.loi(), [])
        for bat_buoc in ("giong", "bang_canh"):
            with self.assertRaises(ValueError):
                phieu_chot.ghi_mau(self.p, self.goc, du | {bat_buoc: "khong"}, 9, "x")

    def test_phai_tu_cham_va_noi_cho_yeu(self):
        d = self.goc / "thu/mau"
        du = {"giong": d / "giong.wav", "tieu_de": "khong", "the": "khong", "banner": "khong", "hieu_ung": "khong", "bang_canh": d / "bang-canh.jpg"}
        for diem, yeu in ((None, "x"), (9, " "), (11, "x")):
            with self.assertRaises(ValueError):
                phieu_chot.ghi_mau(self.p, self.goc, du, diem, yeu)

    def test_chua_gui_mau_thi_khong_ghi_duyet_duoc(self):
        self.p["mau"] = {}
        with self.assertRaises(ValueError):
            phieu_chot.duyet_mau(self.p, self.goc, "ok")

    def test_lenh_mau_roi_duyet_mau(self):
        self.p["mau"] = {}
        phieu_chot.ghi_phieu(self.goc, self.p)
        d = self.goc / "thu/mau"
        lenh = ["mau", str(self.goc), "--giong", str(d / "giong.wav"), "--tieu-de", str(d / "tieu-de.jpg"), "--the", "khong",
                "--banner", str(d / "banner.jpg"), "--hieu-ung", str(d / "hieu-ung.jpg"), "--bang-canh", str(d / "bang-canh.jpg"), "--diem", "8.8", "--yeu", "giọng còn đều"]
        self.assertEqual(phieu_chot.main([*lenh, "--xem"]), 0)
        self.assertEqual(phieu_chot.doc_phieu(self.goc)["mau"], {})
        self.assertEqual(phieu_chot.main(lenh), 0)
        self.assertEqual(phieu_chot.main(["kiem", str(self.goc)]), 1)
        self.assertEqual(phieu_chot.main(["duyet-mau", str(self.goc), "Giọng này được"]), 0)
        self.assertEqual(phieu_chot.main(["kiem", str(self.goc)]), 0)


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

    def test_chu_de_len_canh_sach(self):
        """Vong (1) video 23/12: chu CapCut de len tam bang do dang trao."""
        ghi_lop_chu(self.goc, [{"loai": "capcut", "t0": 70, "t1": 73, "chu": "Nghĩa tình"}])
        self.assertTrue(any(x.startswith("lop_chu") and "trao sổ" in x for x in phieu_chot.kiem_giao(self.p, self.goc)))

    def test_chu_capcut_qua_day(self):
        ghi_lop_chu(self.goc, [{"loai": "capcut", "t0": t, "t1": t + 2, "chu": "x"} for t in (100, 110, 120, 130)])
        self.assertTrue(any("quá dày" in x for x in phieu_chot.kiem_giao(self.p, self.goc)))
        ghi_lop_chu(self.goc, [{"loai": "capcut", "t0": t, "t1": t + 2, "chu": "x"} for t in (100, 125, 150, 175)])
        self.assertEqual(phieu_chot.kiem_giao(self.p, self.goc), [])

    def test_banner_sai_chuc_danh(self):
        """Vong (3) video 23/12: chuc danh sai 2 lan."""
        ghi_lop_chu(self.goc, [{"loai": "banner", "t0": 40, "t1": 46, "chu": "Ông Ngô Văn Sơn – Thương binh, ấp Bình Thạnh"}])
        self.assertTrue(any("chưa duyệt" in x for x in phieu_chot.kiem_giao(self.p, self.goc)))

    def test_thieu_lop_chu(self):
        (self.goc / "lop_chu.json").unlink()
        self.assertTrue(any(x.startswith("lop_chu") for x in phieu_chot.kiem_giao(self.p, self.goc)))

    def test_ban_nhap_chua_duyet(self):
        self.p["ban_nhap"]["nguoi_dung_duyet"] = False
        self.assertTrue(any(x.startswith("ban_nhap") for x in phieu_chot.kiem_giao(self.p, self.goc)))
        self.p["ban_nhap"] = {"file": "ra/khong-co.mp4", "nguoi_dung_duyet": True, "gop_y": "ok"}
        self.assertTrue(any(x.startswith("ban_nhap") for x in phieu_chot.kiem_giao(self.p, self.goc)))

    def test_chua_tu_cham(self):
        self.p["cham"]["diem"] = None
        self.assertTrue(any(x.startswith("cham.diem") for x in phieu_chot.kiem_giao(self.p, self.goc)))


class TestNhanLenh(unittest.TestCase):
    """Buoc nhan lenh (25/12/2026): dien san phieu tu loi anh + kich ban + du an truoc + mac dinh kenh, ra MOT bang duyet."""

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        goc = Path(self._tmp.name)
        self.moi, self.truoc = goc / "moi", goc / "truoc"
        self.moi.mkdir()
        (self.truoc / "dh" / "lop").mkdir(parents=True)
        (self.truoc / "dh" / "kl").mkdir(parents=True)
        (self.truoc / "dh" / "lop" / "logo-mau.png").write_bytes(b"x")
        self.kb = goc / "kich-ban.txt"
        self.kb.write_text("Sáng nay, ông Ngô Văn Sơn, thương binh ấp Bình Thọ, nhận sổ tiết kiệm. "
                           "Bà Trần Thị Mai, Chủ tịch UBND xã, trao quà.", encoding="utf-8")

    def tearDown(self):
        self._tmp.cleanup()

    def nhan(self, loi, **k):
        return phieu_chot.nhan_lenh(self.moi, loi, kich_ban=k.get("kb", self.kb), du_an_truoc=k.get("truoc", self.truoc))

    def test_doc_loi_anh(self):
        p, nguon = self.nhan("Dựng phóng sự trao quà tết, khoảng 3 phút, có phỏng vấn, giọng Hùng Tân")
        self.assertEqual(p["do_dai"], 180)
        self.assertIs(p["tieng_that"], True)
        self.assertEqual(p["giong"]["ten"], "Hùng Tân chân thật")
        self.assertIs(p["giong"]["nguoi_dung_chon"], True)
        for m in ("do_dai", "tieng_that", "giong"):
            self.assertEqual(nguon[m], "anh nói")

    def test_khong_noi_thi_mac_dinh_hoac_hoi(self):
        p, nguon = self.nhan("Dựng video trao quà")
        self.assertEqual(p["giong"]["ten"], phieu_chot.GIONG_MAC_DINH)
        self.assertEqual(nguon["giong"], "mặc định kênh")
        self.assertIsNone(p["do_dai"])
        self.assertEqual(nguon["do_dai"], "cần anh quyết")
        self.assertIsNone(p["tieng_that"])
        self.assertEqual(nguon["tieng_that"], "cần anh quyết")

    def test_khong_phong_van(self):
        p, _ = self.nhan("video 90 giây, không phỏng vấn")
        self.assertIs(p["tieng_that"], False)
        self.assertEqual(p["do_dai"], 90)

    def test_thanh_phan_dung_lai_lay_file_that_du_an_truoc(self):
        p, nguon = self.nhan("Dựng video")
        logo = [t for t in p["thanh_phan_dung_lai"] if t["ten"] == "logo"][0]
        self.assertTrue(Path(logo["file_goc"]).exists())
        self.assertTrue(nguon["thanh_phan_dung_lai"].startswith("video trước"))

    def test_khong_co_du_an_truoc_thi_hoi(self):
        p, nguon = self.nhan("Dựng video", truoc=None)
        self.assertEqual(nguon["thanh_phan_dung_lai"], "cần anh quyết")

    def test_do_ten_chuc_danh_tu_kich_ban(self):
        p, nguon = self.nhan("Dựng video")
        self.assertIn("Ông Ngô Văn Sơn, thương binh ấp Bình Thọ", p["ten_chuc_danh"])
        self.assertIn("Bà Trần Thị Mai, Chủ tịch UBND xã", p["ten_chuc_danh"])
        self.assertEqual(nguon["ten_chuc_danh"], "cần anh duyệt nguyên văn")

    def test_loi_chay_that_25_12(self):
        """Bat duoc khi chay that tren kich ban video tri an: phut le, ten du an truoc, ten video, chuc danh dung truoc ten."""
        self.kb.write_text("Trao sổ cho hai thương binh Ngô Văn Sơn và Võ Văn Lợi, ấp Bình Thọ.", encoding="utf-8")
        p, nguon = self.nhan("Dựng phóng sự trao sổ tiết kiệm, khoảng 3 phút 30, có phỏng vấn")
        self.assertEqual(p["do_dai"], 210)
        self.assertEqual(phieu_chot._so_giay("dài 2:45"), 165)
        self.assertEqual(nguon["thanh_phan_dung_lai"], "video trước: truoc")
        self.assertFalse(p["video"].lower().startswith("dựng"))
        self.assertTrue(p["video"][0].isupper())
        self.assertIn("Ngô Văn Sơn – thương binh", p["ten_chuc_danh"])
        self.assertIn("Võ Văn Lợi – thương binh", p["ten_chuc_danh"])

    def test_canh_sach_de_xuat_chua_co_giay(self):
        p, _ = self.nhan("Dựng phóng sự trao sổ tiết kiệm")
        self.assertTrue(any("trao" in c["mo_ta"] for c in p["canh_sach"]))
        # luc nhan lenh chua biet giay: phieu van qua buoc kiem truoc khi dung ve muc nay
        self.assertFalse(any(x.startswith("canh_sach") for x in phieu_chot.kiem_phieu(p, self.moi)))

    def test_canh_sach_chua_co_giay_thi_chua_duoc_giao(self):
        goc = Path(self._tmp.name) / "giao"
        goc.mkdir()
        p = phieu_dat(goc)
        p["canh_sach"] = [{"mo_ta": "trao sổ", "t0": None, "t1": None}]
        self.assertTrue(any("chưa có giây" in x for x in phieu_chot.kiem_giao(p, goc)))

    def test_bang_duyet_mot_lan(self):
        p, nguon = self.nhan("Dựng phóng sự trao quà, 3 phút")
        bang = phieu_chot.bang_duyet(p, nguon)
        for chu in ("| Mục |", "anh nói", "mặc định kênh", "Cần anh quyết", "Ông Ngô Văn Sơn"):
            self.assertIn(chu, bang)

    def test_lenh_nhan_ghi_phieu_va_bang_khong_ghi_de(self):
        ma = phieu_chot.main(["nhan", str(self.moi), "Dựng video trao quà, 2 phút", "--kich-ban", str(self.kb),
                              "--theo", str(self.truoc)])
        self.assertEqual(ma, 0)
        self.assertTrue((self.moi / "chot.json").exists())
        self.assertTrue((self.moi / "duyet-lan-dau.md").exists())
        self.assertEqual(phieu_chot.main(["nhan", str(self.moi), "khác"]), 1)

    def test_xem_khong_ghi_gi(self):
        ma = phieu_chot.main(["nhan", str(self.moi), "Dựng video", "--xem"])
        self.assertEqual(ma, 0)
        self.assertFalse((self.moi / "chot.json").exists())


class TestBanNhap(unittest.TestCase):
    def test_lenh_nhap_540p_va_bang_khung(self):
        cmds = phieu_chot.lenh_nhap(Path("ban.mp4"), Path("ra/ban-nhap.mp4"))
        self.assertIn("scale=-2:540", cmds[0])
        self.assertTrue(cmds[1][-1].endswith("ban-nhap.jpg"))

    def test_xem_khong_xuat_gi(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(phieu_chot.lam_nhap(Path(d), Path("ban.mp4"), xem=True), 0)
            self.assertFalse((Path(d) / "ra").exists())


class TestSoLanSua(unittest.TestCase):
    """28/12/2026: mot cho sua 2 lan van loi thi dung, neu lua chon, anh quyet moi lam tiep."""

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.goc = Path(self._tmp.name)
        phieu_chot.ghi_phieu(self.goc, phieu_dat(self.goc))

    def tearDown(self):
        self._tmp.cleanup()

    def chay(self, *a):
        return phieu_chot.main([a[0], str(self.goc), *a[1:]])

    def test_sua_hai_lan_van_loi_thi_dung(self):
        self.assertEqual([self.chay("sua", "Cảnh v5", f"rung lần {i}") for i in (1, 2)], [0, 0])
        self.assertEqual(self.chay("sua", "cảnh  V5", "vẫn rung"), 1)
        loi = phieu_chot.kiem_giao(phieu_chot.doc_phieu(self.goc), self.goc)
        self.assertEqual(len(loi), 1, loi)
        self.assertIn("đã sửa 2 lần", loi[0])

    def test_cho_khac_dem_rieng(self):
        for cho in ("v1", "v2", "v3"):
            self.assertEqual(self.chay("sua", cho, "lặp"), 0)

    def test_anh_quyet_thi_lam_tiep_roi_lai_dem(self):
        for i in range(3):
            self.chay("sua", "v5", f"rung {i}")
        self.assertEqual(self.chay("quyet", "v5", "đổi clip khác đi"), 0)
        self.assertEqual(phieu_chot.kiem_so_lan_sua(phieu_chot.doc_phieu(self.goc)), [])
        self.assertEqual(self.chay("sua", "v5", "lại rung"), 0)
        self.assertEqual(self.chay("sua", "v5", "lại rung nữa"), 1)

    def test_quyet_cho_chua_ghi(self):
        self.assertEqual(self.chay("quyet", "v9", "ok"), 1)


class TestKhoaCanhDaDuyet(unittest.TestCase):
    """01/01/2027, phong su Cong an xa: bao sua may canh cuoi, may thay luon canh da duyet -> nguoi dung: "lam la phai hoi toi"."""

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.goc = Path(self._tmp.name)
        self.p = phieu_dat(self.goc)

    def tearDown(self):
        self._tmp.cleanup()

    def lich(self, **clip):
        muc = [{"id": ma, "t0": i * 4, "dai": 4, "canh": [[c, 2, 1]]} for i, (ma, c) in enumerate(clip.items())]
        (self.goc / "lich.json").write_text(json.dumps({"muc": muc}), encoding="utf-8")

    def duyet_lich(self):
        self.lich(v1="A.mp4", v2="B.mp4", v3="C.mp4")
        phieu_chot.duyet_nhap(self.p, self.goc, "được, chỉ đổi v2")

    def khoa(self):
        return [x for x in phieu_chot.kiem_truoc_khi_dung(self.p, self.goc) if x.startswith("khoa")]

    def test_doi_canh_khong_hoi_thi_khong_cho_dung(self):
        self.duyet_lich()
        self.assertEqual(self.khoa(), [])
        self.lich(v1="A.mp4", v2="X.mp4", v3="Y.mp4")
        phieu_chot.ghi_doi_canh(self.p, "v2", "đổi v2 đi")
        self.assertEqual(len(self.khoa()), 1)
        self.assertIn("'v3'", self.khoa()[0])
        phieu_chot.ghi_doi_canh(self.p, "v3", "ok v3 mới")
        self.assertEqual(self.khoa(), [])

    def test_them_hoac_bo_canh_cung_bi_chan(self):
        self.duyet_lich()
        self.lich(v1="A.mp4", v2="B.mp4")
        self.assertEqual(len(self.khoa()), 1)
        self.lich(v1="A.mp4", v2="B.mp4", v3="C.mp4", v4="D.mp4")
        self.assertEqual(len(self.khoa()), 1)

    def test_doi_canh_can_loi_anh_va_ma_dung(self):
        self.duyet_lich()
        for cho, loi in (("v2", ""), ("v9", "ok"), ("20:10", "ok"), ("", "ok")):
            with self.assertRaises(ValueError, msg=(cho, loi)):
                phieu_chot.ghi_doi_canh(self.p, cho, loi)

    def test_nhap_moi_thi_loi_duyet_cu_het_hieu_luc(self):
        (self.goc / "ra" / "nhap.mp4").write_bytes(b"nhap khac")
        self.assertEqual(len(self.khoa()), 1)

    def test_chua_khoa_thi_khong_giao(self):
        self.p["khoa"] = {}
        self.assertEqual([x.split(":")[0] for x in phieu_chot.kiem_giao(self.p, self.goc)], ["ban_nhap"])

    def test_lenh_duyet_nhap_va_doi_canh(self):
        self.lich(v1="A.mp4")
        phieu_chot.ghi_phieu(self.goc, self.p)
        chay = lambda *a: phieu_chot.main([a[0], str(self.goc), *a[1:]])  # noqa: E731
        self.assertEqual(chay("duyet-nhap"), 1)
        self.assertEqual(chay("duyet-nhap", "duyệt"), 0)
        self.assertEqual(chay("doi-canh", "v1"), 1)
        self.assertEqual(chay("doi-canh", "v1", "đổi v1", "--xem"), 0)
        self.assertEqual(phieu_chot.doc_phieu(self.goc)["doi_canh"], [])
        self.assertEqual(chay("doi-canh", "v1", "đổi v1"), 0)
        self.assertEqual(phieu_chot.doc_phieu(self.goc)["doi_canh"], [{"cho": "v1", "loi_anh": "đổi v1"}])

    def test_khong_dung_khuon_thi_so_phim_va_chi_bo_qua_khuc_da_gat(self):
        phieu_chot.ghi_doi_canh(self.p, "312:318", "đổi khúc này")
        goi = []

        def gia(cmd, **_):
            goi.append([str(c) for c in cmd])
            return subprocess.CompletedProcess(cmd, 1, "KẾT LUẬN: 1 KHÚC KHÁC", "")
        with mock.patch.object(phieu_chot.subprocess, "run", gia):
            kq = phieu_chot.do_khop_duyet(self.p, self.goc, self.goc / "ra" / "ban.mp4")
        self.assertEqual(kq["ket_qua"], "FAIL")
        self.assertEqual(goi[0][-2:], ["--cho-phep", "312:318"])


class TestXuat(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.goc = Path(self._tmp.name) / "du-an-thu"
        self.goc.mkdir()
        self.ban = Path(self._tmp.name) / "Desktop"
        self.ban.mkdir()
        self.p = phieu_dat(self.goc)
        phieu_chot.ghi_phieu(self.goc, self.p)

    def tearDown(self):
        self._tmp.cleanup()

    def test_du_cong_thi_chep_khong_ghi_de(self):
        (self.ban / "du-an-thu.mp4").write_bytes(b"ban cu cua anh")
        self.assertEqual(phieu_chot.xuat(self.goc, self.ban), 0)
        self.assertEqual((self.ban / "du-an-thu.mp4").read_bytes(), b"ban cu cua anh")
        self.assertEqual((self.ban / "du-an-thu-2.mp4").read_bytes(), b"ban dung 1")

    def test_phieu_cham_trong_thi_khong_chep(self):
        """Dung ca video Dau an 2026: da duyet cong 1, bang cham trong, van ra Desktop."""
        self.p["cham"] = phieu_chot.phieu_mau()["cham"]
        phieu_chot.ghi_phieu(self.goc, self.p)
        self.assertEqual(phieu_chot.xuat(self.goc, self.ban), 1)
        self.assertEqual(list(self.ban.iterdir()), [])

    def test_bien_ban_nhac_nhan_giong_ai_tru_khi_nguoi_doc_that(self):
        self.assertEqual(phieu_chot.xuat(self.goc, self.ban), 0)
        bb = self.goc / "ra" / "bien-ban-giao.md"
        self.assertIn(phieu_chot.NHAN_GIONG_AI, bb.read_text(encoding="utf-8"))
        self.p["giong"]["nguoi_that"] = True
        phieu_chot.ghi_phieu(self.goc, self.p)
        self.assertEqual(phieu_chot.xuat(self.goc, self.ban), 0)
        self.assertNotIn(phieu_chot.NHAN_GIONG_AI, bb.read_text(encoding="utf-8"))

    def test_bien_ban_co_bang_chung_va_cho_chua_kiem(self):
        self.p["chua_kiem"] = ["giây 40–52: chưa nghe lại"]
        phieu_chot.ghi_sua(self.p, "v5", "rung")
        phieu_chot.ghi_phieu(self.goc, self.p)
        self.assertEqual(phieu_chot.xuat(self.goc, self.ban), 0)
        bb = (self.goc / "ra" / "bien-ban-giao.md").read_text(encoding="utf-8")
        for m in phieu_chot.MUC_CHAM:
            self.assertIn(f"| {m} | PASS |", bb)
        for chu in ("giây 40–52: chưa nghe lại", "Làm luôn", "ok, làm bản đẹp", "v5: 1 lần", self.p["cham"]["file"]["dau_van"]):
            self.assertIn(chu, bb)

    def test_giao_thi_tu_ghi_so_va_loi_lot_vao_cung_dong(self):
        import csv
        phieu_chot.ghi_sua(self.p, "v5", "rung")
        phieu_chot.ghi_phieu(self.goc, self.p)
        so = self.goc.parent / phieu_chot.SO_THEO_DOI
        self.assertEqual(phieu_chot.xuat(self.goc, self.ban, xem=True), 0)
        self.assertFalse(so.exists())
        so.write_text("video,loi_lot\nvideo-khac,3\n", encoding="utf-8-sig")
        self.assertEqual(phieu_chot.xuat(self.goc, self.ban), 0)
        self.assertEqual(phieu_chot.main(["loi-lot", str(self.goc), "cảnh 1:20 lặp"]), 0)
        with so.open(encoding="utf-8-sig", newline="") as f:
            r = list(csv.DictReader(f))
        self.assertEqual([x["video"] for x in r], ["video-khac", "du-an-thu"])
        self.assertEqual((r[0]["loi_lot"], r[1]["loi_lot"], r[1]["loi_lot_la_gi"]), ("3", "1", "cảnh 1:20 lặp"))
        self.assertEqual((r[1]["lan_giao"], r[1]["diem_nguoi_kiem"], r[1]["lan_bao_loi"], r[1]["lan_gui_mau"]), ("1", "9.0", "1", "1"))

    def test_bo_trong_chua_kiem_thi_khong_giao(self):
        self.p["chua_kiem"] = None
        self.assertTrue(any(x.startswith("chua_kiem") for x in phieu_chot.kiem_giao(self.p, self.goc)))

    def test_xem_khong_chep(self):
        self.assertEqual(phieu_chot.xuat(self.goc, self.ban, xem=True), 0)
        self.assertEqual(list(self.ban.iterdir()), [])

    def test_co_lich_ma_chua_soi_canh_thi_khong_giao(self):
        (self.goc / "lich.json").write_text(json.dumps({"muc": []}), encoding="utf-8")
        loi = phieu_chot.kiem_giao(self.p, self.goc)
        self.assertEqual([x for x in loi if x.startswith("soi_canh")], loi)
        self.assertEqual(len(loi), 1)
        import soi_lich
        (self.goc / "soi.json").write_text(json.dumps({"dau_van": soi_lich.dau_van({"muc": []}), "dat": True}), encoding="utf-8")
        self.assertEqual(phieu_chot.kiem_giao(self.p, self.goc), [])


class TestCongDungKhuon(unittest.TestCase):
    """khuon.py tung lot cong vi hook chi biet dung.py/tron.py/ghep.py: nay khuon tu chan, mo phien o dau cung vay."""

    def setUp(self):
        import khuon
        self.k = khuon
        self._tmp = tempfile.TemporaryDirectory()
        self.goc = Path(self._tmp.name).resolve() / "moi"
        khuon.main(["tao", str(self.goc)])
        (self.goc / "lich.json").write_text(json.dumps({"muc": []}), encoding="utf-8")

    def tearDown(self):
        self._tmp.cleanup()

    def in_ra(self, *a):
        import contextlib
        import io
        b = io.StringIO()
        with contextlib.redirect_stdout(b):
            rc = self.k.main([a[0], str(self.goc), *a[1:]])
        return rc, b.getvalue()

    def test_moi_lenh_dung_deu_bi_chan_khi_chua_co_phieu(self):
        for viec in ("dung", "tron", "ghep", "tat-ca"):
            rc, chu = self.in_ra(viec)
            self.assertEqual(rc, 1, viec)
            self.assertIn("CHƯA ĐƯỢC DỰNG", chu, viec)

    def test_phieu_chua_duyet_bi_chan_da_duyet_thi_qua(self):
        p = phieu_dat(self.goc)
        p["duyet"]["nguoi_dung"] = False
        phieu_chot.ghi_phieu(self.goc, p)
        self.assertEqual(self.k.cong_dung(self.goc), 1)
        p["duyet"]["nguoi_dung"] = True
        phieu_chot.ghi_phieu(self.goc, p)
        self.assertEqual(self.k.cong_dung(self.goc), 0)

    def test_doi_giong_trong_excel_sau_khi_duyet_mau_thi_chan(self):
        from khuon_dung import bang
        phieu_chot.ghi_phieu(self.goc, phieu_dat(self.goc))
        self.assertEqual(self.k.cong_dung(self.goc), 0)
        cfg = bang.doc(self.goc / self.k.TEN_EXCEL)
        cfg["chung"]["giong"] = "nam"
        bang.ghi(self.goc / self.k.TEN_EXCEL, cfg)
        self.assertEqual(self.k.cong_dung(self.goc), 1)

    def test_khong_xuat_thang_ra_ngoai_du_an(self):
        phieu_chot.ghi_phieu(self.goc, phieu_dat(self.goc))
        self.assertEqual(self.k.cong_dung(self.goc, ra=self.goc / "ra" / "v.mp4"), 0)
        self.assertEqual(self.k.cong_dung(self.goc, ra=Path("v.mp4")), 1)  # tuong doi = thu muc dang dung, khong phai du an
        self.assertEqual(self.k.cong_dung(self.goc, ra=self.goc.parent / "v.mp4"), 1)

    def test_nguoi_dung_tu_bam_thi_chi_nhac(self):
        self.assertEqual(self.k.cong_dung(self.goc, nguoi_bam=True), 0)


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

    def test_khuon_dung_khi_chua_co_phieu_bi_chan(self):
        for viec in ("dung", "tron", "ghep", "tat-ca"):
            r = self.chay(f'python "skills/x y/khuon.py" {viec} {self.du_an} v3 --lai')
            self.assertEqual(r.returncode, 2, viec)

    def test_khuon_xem_soi_khung_khong_bi_chan(self):
        for duoi in (f"tat-ca {self.du_an} --xem", f"soi {self.du_an}", f"khung {self.du_an} v1:2"):
            self.assertEqual(self.chay(f"python khuon.py {duoi}").returncode, 0, duoi)

    def test_ai_khong_duoc_dung_co_nguoi_bam(self):
        self.ghi(phieu_dat(self.du_an))
        self.assertEqual(self.chay(f"python khuon.py dung {self.du_an}").returncode, 0)
        r = self.chay(f"python khuon.py dung {self.du_an} --nguoi-bam")
        self.assertEqual(r.returncode, 2)
        self.assertIn("nguoi-bam", r.stderr)

    def test_lenh_giau_trong_file_sh_cung_bi_chan(self):
        """02/01/2027: phim ra Desktop bang `bash vv/ghep12.sh`, chot chi doc dong lenh nen khong thay."""
        vv = self.du_an / "vv"
        vv.mkdir()
        (vv / "trong.sh").write_text('D="/c/Users/x/Desktop"\ncp ra/ban.mp4 "$D/phim.mp4"\n', encoding="utf-8")
        (vv / "ngoai.sh").write_text("bash vv/trong.sh\n", encoding="utf-8")
        (vv / "soi.sh").write_text("ls ra\n", encoding="utf-8")
        (vv / "bam.ps1").write_text("python khuon.py dung . --nguoi-bam\n", encoding="utf-8")
        for lenh in ("bash vv/trong.sh", "bash vv/ngoai.sh", f'cd "{self.du_an}" && ./vv/trong.sh', "pwsh -File vv/bam.ps1"):
            self.assertEqual(self.chay(lenh, cwd=str(self.du_an)).returncode, 2, lenh)
        for lenh in ("bash vv/soi.sh", "cat vv/trong.sh", "cat dung.py", "python -m py_compile dung.py"):
            self.assertEqual(self.chay(lenh, cwd=str(self.du_an)).returncode, 0, lenh)
        self.ghi(phieu_dat(self.du_an))
        self.assertEqual(self.chay("bash vv/trong.sh", cwd=str(self.du_an)).returncode, 0)

    def test_chay_qua_nhe_py_van_bi_chan(self):
        self.assertEqual(self.chay("python nhe.py dung.py v3", cwd=str(self.du_an)).returncode, 2)

    def test_git_bash_duong_dan(self):
        r = self.chay("cd /d/GitHub/att-news/kenh/du-an/khong-co-that && python dung.py")
        self.assertEqual(r.returncode, 2)


if __name__ == "__main__":
    unittest.main()

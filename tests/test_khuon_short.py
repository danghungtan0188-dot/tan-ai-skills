"""Khuon video ngan (khuon_short.py): 4 phong cach tro dung kieu co that, xoay vong, ke hoach dung buoc, dau van tay, tron nhac, kiem."""

import argparse
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

GOC = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(GOC / "skills" / "hieu-ung-video" / "scripts"))
sys.path.insert(0, str(GOC / "skills" / "motion-graphics-tan" / "scripts"))
sys.path.insert(0, str(GOC / "skills" / "bien-tap-video-thong-minh-song-ngu-tan" / "scripts"))

import khuon_short as ks  # noqa: E402

CO_FFMPEG = shutil.which("ffmpeg") is not None


def tham(**k):
    d = dict(tu=None, den=None, tieu_de=None, banner=None, anh_nhan=None, nhac=None, kich_ban=None, tu_khoa=None,
             luc_tieu_de=0.3, giay_tieu_de=3.5, luc_banner=None, giay_banner=6)
    d.update(k)
    return argparse.Namespace(**d)


NGANG = {"w": 1920, "h": 1080, "giay": 20.0, "co_tieng": True}
DOC = {"w": 1080, "h": 1920, "giay": 20.0, "co_tieng": True}


class BoPhongCach(unittest.TestCase):
    def test_du_4_phong_cach(self):
        self.assertEqual(set(ks.doc_phong_cach()), {"ban-tin-dai", "mc-ke-chuyen", "phong-su-que-huong", "tuyen-truyen-trang-trong"})

    def test_moi_kieu_co_that(self):
        import banner_dai
        import bo_chu
        import phu_de_kieu
        import json
        lut = set(json.loads((GOC / "tai-nguyen" / "lut" / "cong-thuc.json").read_text(encoding="utf-8")))
        pd = set(phu_de_kieu.doc_kieu())
        for ten, pc in ks.doc_phong_cach().items():
            for k in pc["tieu_de"]:
                self.assertIn(k, bo_chu.BO, f"{ten}: tieu de {k}")
            for k in pc["phu_de"]:
                self.assertIn(k, pd, f"{ten}: phu de {k}")
            for k in pc["lut"]:
                self.assertIn(k, lut, f"{ten}: LUT {k}")
            self.assertIn(pc["banner"]["loai"], banner_dai.MAU, f"{ten}: banner")
            for m in pc["banner"].get("mau", []):
                self.assertIn(m, banner_dai.MAU_XA)
            self.assertGreaterEqual(len(pc["tieu_de"]), 2, f"{ten}: can >=2 kieu tieu de de xoay vong")

    def test_tim_script_cua_skill_khac(self):
        self.assertTrue(ks.tim_script("tai-nguyen", "ap_lut.py").exists())
        self.assertTrue(ks.tim_script("motion-graphics-tan", "scripts", "bo_chu.py").exists())


class XoayVong(unittest.TestCase):
    def test_chua_dung_thi_lay_truoc(self):
        self.assertEqual(ks.chon_xoay(["a", "b", "c"], []), "a")
        self.assertEqual(ks.chon_xoay(["a", "b", "c"], ["a"]), "b")

    def test_het_thi_lay_lau_nhat(self):
        self.assertEqual(ks.chon_xoay(["a", "b", "c"], ["c", "a", "b", "a"]), "c")

    def test_chi_tinh_cung_phong_cach_va_ep_duoc(self):
        pc = ks.doc_phong_cach()["mc-ke-chuyen"]
        nk = [{"phong_cach": "mc-ke-chuyen", "tieu_de": "tai-sao", "phu_de": "karaoke-vang", "lut": "chan-dung"},
              {"phong_cach": "ban-tin-dai", "tieu_de": "hap-dan"}]
        c = ks.chon("mc-ke-chuyen", pc, nk, {})
        self.assertEqual((c["tieu_de"], c["phu_de"], c["lut"]), ("hap-dan", "nay-tu", "am"))
        self.assertEqual(ks.chon("mc-ke-chuyen", pc, nk, {"lut": "tai-lieu"})["lut"], "tai-lieu")

    def test_chi_xoay_kieu_dung_so_manh(self):
        pc = ks.doc_phong_cach()["ban-tin-dai"]
        dem = {k: len(ks.mau_tieu_de(k)) for k in pc["tieu_de"]}
        for n in set(dem.values()):
            self.assertEqual(dem[ks.chon("ban-tin-dai", pc, [], {}, n, dem.get)["tieu_de"]], n)

    def test_kiem_chu_bat_sai_so_manh_truoc(self):
        pc = ks.doc_phong_cach()["ban-tin-dai"]
        self.assertEqual(ks.kiem_chu(pc, "tin-nong", "A|B|C", "TIN TỨC|X"), [])
        loi = " ".join(ks.kiem_chu(pc, "tin-nong", "A|B", "X|Y|Z|W"))
        self.assertIn("tieu de", loi)
        self.assertIn("banner", loi)

    def test_nhat_ky_hong_dong_bo_qua(self):
        with tempfile.TemporaryDirectory() as t:
            p = Path(t) / "nk.jsonl"
            ks.ghi_nhat_ky({"phong_cach": "x"}, p)
            with p.open("a", encoding="utf-8") as f:
                f.write("{hong\n")
            self.assertEqual(ks.doc_nhat_ky(p), [{"phong_cach": "x"}])


class KeHoach(unittest.TestCase):
    def setUp(self):
        self._t = tempfile.TemporaryDirectory()
        self.t = Path(self._t.name)
        self.vao = self.t / "vao.mp4"
        self.vao.write_bytes(b"x")
        self.bo = ks.doc_phong_cach()

    def tearDown(self):
        self._t.cleanup()

    def kh(self, pc="ban-tin-dai", tt=NGANG, **k):
        c = ks.chon(pc, self.bo[pc], [], {})
        return ks.lap_ke_hoach(self.vao, self.t / "ra.mp4", pc, self.bo[pc], c, tham(**k), tt)

    def test_ngang_co_khung_doc_khong_mo_nen(self):
        self.assertEqual([b.ten for b in self.kh().buoc], ["cat", "khung", "mau", "phu-de", "tron"])

    def test_doc_bo_khung_mc_co_mo_nen(self):
        self.assertEqual([b.ten for b in self.kh("mc-ke-chuyen", DOC).buoc], ["cat", "mo-nen", "mau", "phu-de", "tron"])

    def test_tieu_de_banner_thanh_lop(self):
        kh = self.kh(tieu_de="A|B", banner="TIN TỨC|X", tu=2, den=14)
        self.assertEqual([b.ten for b in kh.buoc][-3:], ["tieu-de", "banner", "tron"])
        self.assertAlmostEqual(kh.do_dai, 12)
        tron = " ".join(kh.buoc[-1].lenh)
        self.assertIn("chu-tin-nong-doc.mov", tron)
        self.assertIn("banner-tin-xa-doc.mov", tron)
        self.assertIn("+4.1/TB", tron, "banner vao sau tieu de 0,3 giay")
        self.assertIn("--mau navy", " ".join(kh.buoc[-2].lenh))
        self.assertIn("--dat tren", " ".join(kh.buoc[-3].lenh), "tieu de dat mep tren, tranh mat")

    def test_video_ngan_banner_vao_som(self):
        tron = " ".join(self.kh(tieu_de="A|B|C", banner="TIN TỨC|X", tu=0, den=8).buoc[-1].lenh)
        self.assertIn("+2/TB", tron, "8 giay, banner 6 giay: vao o giay 2 thay vi 4,1")

    def test_den_qua_do_dai_clip_thi_lay_theo_clip(self):
        self.assertAlmostEqual(self.kh(tu=2, den=30).do_dai, 18)

    def test_doi_tham_so_doi_van_tay_tu_buoc_do_tro_di(self):
        a = self.kh(tu=0, den=10)
        b = self.kh(tu=0, den=10)
        c = self.kh(tu=0, den=11)
        self.assertEqual([x.ra for x in a.buoc], [x.ra for x in b.buoc], "cung tham so -> dung lai ket qua")
        self.assertTrue(all(x.ra != y.ra for x, y in zip(a.buoc, c.buoc)), "doi doan cat -> moi buoc sau lam lai")
        d = ks.lap_ke_hoach(self.vao, self.t / "ra.mp4", "ban-tin-dai", self.bo["ban-tin-dai"],
                            {"tieu_de": "tin-nong", "phu_de": "to-tu-vang", "lut": "ban-tin", "mau_banner": "navy"},
                            tham(tu=0, den=10), NGANG)
        self.assertEqual([x.ra for x in a.buoc[:3]], [x.ra for x in d.buoc[:3]], "doi kieu phu de: giu cat/khung/mau")
        self.assertNotEqual(a.buoc[3].ra, d.buoc[3].ra)

    def test_moi_lenh_ffmpeg_doc_moi_file_mot_lan(self):
        nhac = self.t / "n.mp3"
        nhac.write_bytes(b"x")
        lenh = [b.lenh for b in self.kh(tieu_de="A|B|C", banner="TIN TỨC|X", nhac=str(nhac)).buoc if b.lenh[0] == "ffmpeg"]
        lenh.append(ks.lenh_chup_kiem(self.t / "ra.mp4", self.t / "k.jpg", 8))
        for l_ in lenh:
            vao = [l_[i + 1] for i, x in enumerate(l_) if x == "-i"]
            self.assertEqual(len(vao), len(set(vao)), l_)

    def test_tron_nhac_co_ha_theo_giong(self):
        nhac = self.t / "n.mp3"
        nhac.write_bytes(b"x")
        lenh = " ".join(self.kh(nhac=str(nhac)).buoc[-1].lenh)
        self.assertIn("sidechaincompress", lenh)
        self.assertIn("-stream_loop -1", lenh)
        self.assertIn("loudnorm=I=-14", lenh)
        self.assertNotIn("sidechaincompress", " ".join(self.kh().buoc[-1].lenh))


class KhongCoLoi(unittest.TestCase):
    def test_nhan_biet_doan_khong_loi(self):
        with tempfile.TemporaryDirectory() as t:
            p = Path(t) / "a.loi.json"
            self.assertFalse(ks.khong_co_loi(p), "chua nghe thi khong ket luan")
            p.write_text("[]", encoding="utf-8")
            self.assertTrue(ks.khong_co_loi(p))
            p.write_text('{"segments": [{"text": "  "}]}', encoding="utf-8")
            self.assertTrue(ks.khong_co_loi(p))
            p.write_text('[{"text": "xin chào"}]', encoding="utf-8")
            self.assertFalse(ks.khong_co_loi(p))


@unittest.skipUnless(CO_FFMPEG, "can ffmpeg")
class KiemThat(unittest.TestCase):
    def test_kiem_bat_dung_loi(self):
        with tempfile.TemporaryDirectory() as t:
            dung, sai = Path(t) / "dung.mp4", Path(t) / "sai.mp4"
            for p, kt, af in ((dung, "1080x1920", "volume=0.35"), (sai, "1920x1080", "volume=0.05")):
                subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"color=c=gray:s={kt}:d=3:r=10", "-f", "lavfi",
                                "-i", "sine=f=440:d=3:sample_rate=48000", "-af", f"{af},loudnorm=I=-14:TP=-1.5" if p == dung else af,
                                "-c:v", "libx264", "-preset", "ultrafast", "-c:a", "aac", "-shortest", str(p)], check=True)
            self.assertEqual(ks.kiem(dung, 3.0), [])
            loi = " ".join(ks.kiem(sai, 5.0))
            for chu in ("kich thuoc", "dai", "LUFS"):
                self.assertIn(chu, loi)

    def test_xem_khong_tao_file(self):
        with tempfile.TemporaryDirectory() as t:
            vao, ra = Path(t) / "v.mp4", Path(t) / "ra.mp4"
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "color=c=gray:s=320x180:d=2:r=10", "-c:v", "libx264",
                            "-preset", "ultrafast", str(vao)], check=True)
            self.assertEqual(ks.main([str(vao), "-o", str(ra), "--phong-cach", "ban-tin-dai", "--xem"]), 0)
            self.assertFalse(ra.exists())
            self.assertFalse(ra.with_suffix(".khuon").exists())

    def test_khong_ghi_de_vao(self):
        with tempfile.TemporaryDirectory() as t:
            vao = Path(t) / "v.mp4"
            vao.write_bytes(b"x")
            with self.assertRaises(SystemExit):
                ks.main([str(vao), "-o", str(vao), "--phong-cach", "ban-tin-dai", "--xem"])


if __name__ == "__main__":
    unittest.main()

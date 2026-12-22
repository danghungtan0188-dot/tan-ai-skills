"""Khung doc bam mat (khung_doc.py): chon tam, vung chet, nen mo khi khong du mat, doi canh, render that bam dung vat."""

import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

GOC = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(GOC / "skills" / "hieu-ung-video" / "scripts"))

import khung_doc as kd  # noqa: E402

CO_FFMPEG = shutil.which("ffmpeg") is not None


def mat_tai(cx: float, rong: float = 0.06) -> tuple[float, float, float, float]:
    return (cx - rong / 2, 0.3, cx + rong / 2, 0.45)


class ChonTam(unittest.TestCase):
    def test_mot_mat(self):
        self.assertAlmostEqual(kd.chon_tam([mat_tai(0.3)], 0.3), 0.3)

    def test_hai_nguoi_gan_lay_giua(self):
        self.assertAlmostEqual(kd.chon_tam([mat_tai(0.40), mat_tai(0.50)], 0.316), 0.45, places=3)

    def test_hai_nguoi_xa_lay_mat_to(self):
        self.assertAlmostEqual(kd.chon_tam([mat_tai(0.2, 0.05), mat_tai(0.8, 0.09)], 0.316), 0.8, places=3)

    def test_khong_mat(self):
        self.assertIsNone(kd.chon_tam([], 0.3))

    def test_be_ngang_khung(self):
        self.assertEqual(kd.be_ngang_khung(1920, 1080, "9:16"), 606)
        self.assertEqual(kd.be_ngang_khung(1920, 1080, "1:1"), 1080)
        self.assertEqual(kd.be_ngang_khung(720, 1280, "4:5"), 720, "video da doc: khong cat rong hon goc")


class KeHoach(unittest.TestCase):
    CW = 0.316

    def test_rung_nho_khung_dung_yen(self):
        tam = [0.5 + (0.01 if i % 2 else -0.01) for i in range(30)]
        trai = kd.bam(tam, self.CW)
        self.assertLess(max(trai) - min(trai), 0.002, "mat xe dich trong vung chet: khung khong rung theo")

    def test_di_xa_khung_di_theo_va_muot(self):
        tam = [0.3] * 15 + [0.7] * 25
        trai = kd.bam(tam, self.CW)
        self.assertAlmostEqual(trai[-1] + self.CW / 2, 0.7 - kd.VUNG_CHET * self.CW, places=3)
        buoc = [abs(b - a) for a, b in zip(trai, trai[1:])]
        self.assertLess(max(buoc), 0.4 * 0.4, "trung binh truot: khong nhay mot phat")

    def test_kep_trong_khung(self):
        trai = kd.bam([0.02] * 10, self.CW)
        self.assertEqual(min(trai), 0.0)
        trai = kd.bam([0.99] * 10, self.CW)
        self.assertAlmostEqual(max(trai), 1 - self.CW)

    def test_canh_khong_mat_thanh_nen_mo_va_doi_canh_tach_canh(self):
        mau = [kd.Mau(round(i * 0.2, 3), [mat_tai(0.3)]) for i in range(20)]
        mau += [kd.Mau(round(4 + i * 0.2, 3), [], doi_canh=(i == 0)) for i in range(20)]
        ds = kd.lap_ke_hoach(mau, self.CW, 8.0)
        self.assertEqual([c.kieu for c in ds], ["bam", "mo"])
        self.assertEqual((ds[0].bd, ds[0].kt, ds[1].bd, ds[1].kt), (0.0, 4.0, 4.0, 8.0))

    def test_doi_canh_khung_nhay_ngay_khong_truot_ngang(self):
        mau = [kd.Mau(round(i * 0.2, 3), [mat_tai(0.2)]) for i in range(20)]
        mau += [kd.Mau(round(4 + i * 0.2, 3), [mat_tai(0.8)], doi_canh=(i == 0)) for i in range(20)]
        ds = kd.lap_ke_hoach(mau, self.CW, 8.0)
        self.assertEqual(len(ds), 2)
        self.assertAlmostEqual(ds[1].diem[0][1] + self.CW / 2, 0.8, places=3, msg="canh moi bat dau dung cho mat moi")

    def test_mat_mat_vai_mau_van_bam(self):
        mau = [kd.Mau(round(i * 0.2, 3), [] if i % 3 == 0 else [mat_tai(0.6)]) for i in range(20)]
        ds = kd.lap_ke_hoach(mau, self.CW, 4.0)
        self.assertEqual(ds[0].kieu, "bam")

    def test_sendcmd_moi_khung_mot_lenh_tang_dan(self):
        ds = [kd.Canh(0.0, 2.0, "bam", [(0.0, 0.1), (1.0, 0.3), (1.8, 0.3)])]
        dong = kd.lenh_sendcmd(ds, 1000, 25).strip().splitlines()
        self.assertEqual(len(dong), 50)
        t = [float(x.split()[0]) for x in dong]
        self.assertEqual(t, sorted(t))
        self.assertIn("crop@b x 180;", dong[10], "giay 0,4: noi suy 0,1 -> 0,3")
        self.assertIn("crop@b x 300;", dong[25])


@unittest.skipUnless(CO_FFMPEG, "can ffmpeg")
class RenderThat(unittest.TestCase):
    """Video gia 640x360: o trang chay ngang. Mat gia dat dung cho o trang -> khung doc phai giu o trang o giua."""

    def _vat_x(self, video: Path, t: float, td: Path) -> float:
        anh = td / f"k{t}.pgm"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(t), "-i", str(video), "-frames:v", "1",
                        "-vf", "format=gray", str(anh)], check=True)
        raw = anh.read_bytes()
        w, h = (int(x) for x in raw.split(b"\n")[1].split())
        px = raw[-w * h:]
        cot = [x for y in range(h) for x in range(w) if px[y * w + x] > 200]
        return sum(cot) / len(cot) / w

    def test_bam_dung_vat_va_canh_mo(self):
        with tempfile.TemporaryDirectory() as d:
            td = Path(d)
            vao = td / "vao.mp4"
            # overlay (khong phai drawbox): x tinh lai moi khung -> o trang chay that
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "color=c=black:s=640x360:r=25:d=6",
                            "-f", "lavfi", "-i", "color=c=white:s=40x80:r=25:d=6",
                            "-f", "lavfi", "-i", "sine=f=440:d=6", "-filter_complex",
                            "[0][1]overlay=x='40+min(t,4)*120':y=140[v]", "-map", "[v]", "-map", "2:a", "-shortest",
                            "-c:v", "libx264", "-preset", "ultrafast", "-c:a", "aac", str(vao)], check=True)
            mau = [kd.Mau(round(i * 0.2, 3), [((60 + min(i * 0.2, 4) * 120 - 20) / 640, 0.39,
                                               (60 + min(i * 0.2, 4) * 120 + 20) / 640, 0.61)]) for i in range(20)]
            mau += [kd.Mau(round(4 + i * 0.2, 3), [], doi_canh=(i == 0)) for i in range(10)]
            W, H = 640, 360
            cwp = kd.be_ngang_khung(W, H, "9:16")
            ds = kd.lap_ke_hoach(mau, cwp / W, 6.0)
            self.assertEqual([c.kieu for c in ds], ["bam", "mo"])
            (td / "lenh.txt").write_text(kd.lenh_sendcmd(ds, W, 25), encoding="utf-8")
            ra = td / "ra.mp4"
            loc = kd.bo_loc(ds, W, H, cwp, 360, 640, "lenh.txt")
            subprocess.run(kd.lenh_ffmpeg(vao, ra, loc, 0.0, None), check=True, cwd=td)
            info = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=width,height,codec_type",
                                   "-of", "csv=p=0", str(ra)], capture_output=True, text=True).stdout
            self.assertIn("video,360,640", info.replace("\r", ""))
            self.assertIn("audio", info, "giu tieng")
            for t in (1.0, 2.5, 3.5):
                self.assertLess(abs(self._vat_x(ra, t, td) - 0.5), 0.2, f"giay {t}: vat lech khoi giua khung")
            # canh nen mo (4-6 s): hinh goc nam ngang giua, vat o ben phai (x goc ~0,81) -> khong cat mat vat
            self.assertGreater(self._vat_x(ra, 5.0, td), 0.7)


if __name__ == "__main__":
    unittest.main()

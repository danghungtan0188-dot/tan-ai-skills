"""Lam mo nen sau nguoi (mo_nen.py): mat na elip, khong mo khi khong co nguoi, chia khuc tach, render that net/mo dung cho."""

import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

GOC = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(GOC / "skills" / "hieu-ung-video" / "scripts"))

import khung_doc as kd  # noqa: E402
import mo_nen as mn  # noqa: E402

CO_FFMPEG = shutil.which("ffmpeg") is not None


def co_bo_ma(ten: str) -> bool:
    if not CO_FFMPEG:
        return False
    out = subprocess.run(["ffmpeg", "-hide_banner", "-encoders"], capture_output=True, text=True).stdout
    return f" {ten} " in out


def doc_pgm(p: Path) -> tuple[int, int, bytes]:
    raw = p.read_bytes()
    w, h = (int(x) for x in raw.split(b"\n")[1].split())
    return w, h, raw[-w * h:]


def do_net(px: bytes, w: int, x0: int, y0: int, x1: int, y1: int) -> float:
    """Trung binh chenh lech giua hai diem anh canh nhau trong vung: cao = net, thap = mo."""
    s = n = 0
    for y in range(y0, y1):
        for x in range(x0, x1 - 1):
            s += abs(px[y * w + x] - px[y * w + x + 1])
            n += 1
    return s / n


def khung(video: Path, t: float, ra: Path) -> tuple[int, int, bytes]:
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(t), "-i", str(video), "-frames:v", "1",
                    "-vf", "format=gray", str(ra)], check=True)
    return doc_pgm(ra)


class Elip(unittest.TestCase):
    def test_elip_dau_va_than_bao_mat(self):
        dau, than = mn.elip_nguoi((0.4, 0.2, 0.5, 0.35))
        self.assertAlmostEqual(dau[0], 0.45)
        self.assertGreater(than[1], dau[1], "than nam duoi dau")
        self.assertGreater(than[2], dau[2], "than rong hon dau")

    def test_khong_nguoi_khong_mo(self):
        m = mn.mat_na_khung([], 40, 20)
        self.assertEqual(int(m.min()), 255)

    def test_mat_na_trong_trang_ngoai_den(self):
        m = mn.mat_na_khung([(0.5, 0.5, 0.2, 0.3)], 100, 50)
        self.assertEqual(int(m[25, 50]), 255)
        self.assertEqual(int(m[2, 2]), 0)

    def test_lam_muot_khong_tron_qua_doi_canh(self):
        mau = [kd.Mau(round(i * 0.2, 3), [(0.1, 0.2, 0.2, 0.4)]) for i in range(10)]
        mau += [kd.Mau(round(2 + i * 0.2, 3), [(0.7, 0.2, 0.8, 0.4)], doi_canh=(i == 0)) for i in range(10)]
        ke = mn.ke_hoach_elip(mau)
        self.assertAlmostEqual(ke[10][1][0][0], 0.75, places=6, msg="canh moi: elip dung ngay cho nguoi moi")
        self.assertAlmostEqual(ke[9][1][0][0], 0.15, places=6)

    def test_mau_khong_nguoi_ra_rong(self):
        ke = mn.ke_hoach_elip([kd.Mau(0.0, []), kd.Mau(0.2, [(0.4, 0.2, 0.5, 0.35)])])
        self.assertEqual(ke[0][1], [])
        self.assertEqual(len(ke[1][1]), 2)


class Tach(unittest.TestCase):
    def test_chia_khuc(self):
        self.assertEqual(mn.chia_khuc(0, 20), [(0, 8), (8, 16), (16, 20)])
        self.assertEqual(mn.chia_khuc(10, 27), [(10, 18), (18, 27)], "khuc cuoi 1 s: gop vao khuc truoc")

    def test_tach_qua_dai_bi_chan(self):
        with tempfile.TemporaryDirectory() as d:
            vao = Path(d) / "v.mp4"
            if CO_FFMPEG:
                subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc2=s=160x90:d=40",
                                "-c:v", "libx264", "-preset", "ultrafast", str(vao)], check=True)
            else:
                self.skipTest("can ffmpeg")
            with self.assertRaises(SystemExit):
                mn.main([str(vao), "-o", str(Path(d) / "r.mp4"), "--kieu", "tach", "--tu", "0", "--den", "40"])


@unittest.skipUnless(CO_FFMPEG, "can ffmpeg")
class RenderThat(unittest.TestCase):
    def test_elip_net_trong_mo_ngoai(self):
        with tempfile.TemporaryDirectory() as d:
            td = Path(d)
            vao = td / "vao.mp4"
            # o ban co 4 px khap khung: cho nao cung co chi tiet de do net/mo
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i",
                            "nullsrc=s=640x360:r=25:d=2,geq=lum='255*mod(floor(X/4)+floor(Y/4),2)':cb=128:cr=128",
                            "-f", "lavfi", "-i", "sine=d=2", "-shortest", "-c:v", "libx264", "-preset", "ultrafast",
                            "-crf", "10", "-pix_fmt", "yuv420p", "-c:a", "aac", str(vao)], check=True)
            ra = td / "ra.mp4"
            ke = [(0.0, [(0.25, 0.5, 0.12, 0.3)])]          # mot elip ben trai
            mn.chay_elip(vao, ra, ke, 640, 360, 25.0, 2.0, 18, 0.0, None)
            w, _, goc = khung(vao, 1.0, td / "g.pgm")
            _, _, kq = khung(ra, 1.0, td / "k.pgm")
            trong = (130, 150, 190, 210)     # giua elip
            ngoai = (440, 60, 600, 300)      # nua phai
            self.assertGreater(do_net(kq, w, *trong), 0.7 * do_net(goc, w, *trong), "trong elip phai giu net")
            self.assertLess(do_net(kq, w, *ngoai), 0.5 * do_net(goc, w, *ngoai), "ngoai elip phai mo")
            info = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type:format=duration",
                                   "-of", "csv=p=0", str(ra)], capture_output=True, text=True).stdout
            self.assertIn("audio", info, "giu tieng")

    @unittest.skipUnless(co_bo_ma("libvpx-vp9"), "can libvpx-vp9")
    def test_ghep_tach_nguoi_net_nen_mo(self):
        with tempfile.TemporaryDirectory() as d:
            td = Path(d)
            doan, nguoi, ra = td / "d.mp4", td / "n.webm", td / "r.mp4"
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i",
                            "nullsrc=s=320x180:r=25:d=1,geq=lum='255*mod(floor(X/4)+floor(Y/4),2)':cb=128:cr=128",
                            "-c:v", "libx264", "-preset", "ultrafast", "-crf", "10", "-pix_fmt", "yuv420p", str(doan)],
                           check=True)
            # "nguoi" gia: o trang 80x80 tren nen trong suot
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "color=c=black@0.0:s=320x180:r=25:d=1",
                            "-f", "lavfi", "-i", "color=c=white:s=80x80:r=25:d=1", "-filter_complex",
                            "[0]format=yuva420p[a];[a][1]overlay=40:50:format=auto,format=yuva420p[v]", "-map", "[v]",
                            "-c:v", "libvpx-vp9", "-pix_fmt", "yuva420p", "-auto-alt-ref", "0", str(nguoi)], check=True)
            subprocess.run(mn.lenh_ghep_tach(doan, nguoi, ra, 18, 320, 180), check=True)
            w, _, goc = khung(doan, 0.5, td / "g.pgm")
            _, _, kq = khung(ra, 0.5, td / "k.pgm")
            self.assertGreater(kq[90 * w + 80], 230, "cho co nguoi: lay nguoi (o trang)")
            self.assertLess(do_net(kq, w, 180, 20, 310, 160), 0.5 * do_net(goc, w, 180, 20, 310, 160), "nen phai mo")


if __name__ == "__main__":
    unittest.main()

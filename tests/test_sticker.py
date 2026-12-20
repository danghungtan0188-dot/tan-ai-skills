"""Sticker emoji Fluent (MIT): du file + giay phep, kiem an toan SVG/PNG, tham so --dan, render that dung luc/dung cho."""

import contextlib
import io
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

GOC = Path(__file__).resolve().parents[1]
SK = GOC / "skills" / "hieu-ung-video"
sys.path.insert(0, str(SK / "scripts"))

import sticker as st  # noqa: E402
import tai_sticker as ts  # noqa: E402

CO_FFMPEG = shutil.which("ffmpeg") is not None


class Sticker(unittest.TestCase):
    def test_du_file_va_giay_phep(self):
        d = json.loads((st.GOC / "danh-sach.json").read_text(encoding="utf-8"))
        self.assertEqual(d["_nguon"]["giay_phep"], "MIT")
        self.assertEqual(len(d["_nguon"]["commit"]), 40, "ghim dung commit")
        self.assertIn("MIT License", (st.GOC / "LICENSE-fluent-emoji.txt").read_text(encoding="utf-8"))
        self.assertGreaterEqual(len(st.DS), 60)
        thu = {p.name for p in (st.GOC / "fluent").iterdir()}
        self.assertEqual(thu, {f"{k}.{d_}" for k in st.DS for d_ in ("png", "svg")}, "file thua/thieu so voi danh sach")
        for k, v in st.DS.items():
            with self.subTest(id=k):
                self.assertTrue(v["n"] and v["nhom"] and v["goc"])
                b = (st.GOC / "fluent" / f"{k}.png").read_bytes()
                ts.png_an_toan(b)
                ts.svg_an_toan((st.GOC / "fluent" / f"{k}.svg").read_bytes())

    def test_kiem_svg_chan_ma_doc(self):
        xau = [b'<svg xmlns="http://www.w3.org/2000/svg"><script>alert(1)</script></svg>',
               b'<svg xmlns="http://www.w3.org/2000/svg"><rect onload="x()"/></svg>',
               b'<svg xmlns="http://www.w3.org/2000/svg" xmlns:l="http://www.w3.org/1999/xlink"><use l:href="http://x/a.svg#b"/></svg>',
               b'<!DOCTYPE s [<!ENTITY a "b">]><svg xmlns="http://www.w3.org/2000/svg">&a;</svg>',
               b"<html></html>"]
        for b in xau:
            with self.subTest(b=b[:30]), self.assertRaises(Exception):
                ts.svg_an_toan(b)
        ts.svg_an_toan(b'<svg xmlns="http://www.w3.org/2000/svg"><use href="#a"/></svg>')
        with self.assertRaises(ValueError):
            ts.png_an_toan(b"GIF89a")

    def test_tim_duong_ca_mau_da(self):
        cay = ["assets/Thumbs up/Default/3D/thumbs_up_3d_default.png", "assets/Thumbs up/Default/Flat/thumbs_up_flat_default.svg",
               "assets/Thumbs up/Dark/3D/thumbs_up_3d_dark.png", "assets/Fire/3D/fire_3d.png", "assets/Fire/Flat/fire_flat.svg"]
        self.assertEqual(ts.tim_duong(cay, "Thumbs up")["png"], cay[0])
        self.assertEqual(ts.tim_duong(cay, "Fire")["svg"], cay[4])
        with self.assertRaises(ValueError):
            ts.tim_duong(cay, "Rocket")

    def test_tham_so_dan(self):
        d = st.Dan.doc("like, 0.8, 0.2, 180, 1, 3.5, bat")
        self.assertEqual((d.id, d.co, d.kieu), ("like", 180, "bat"))
        for sai in ("khong-co,0.5,0.5,100,0,2,bat", "like,1.2,0.5,100,0,2,bat", "like,0.5,0.5,900,0,2,bat",
                    "like,0.5,0.5,100,1,1.2,bat", "like,0.5,0.5,100,0,2,bay", "like,0.5,0.5"):
            with self.subTest(sai=sai), self.assertRaises(ValueError):
                st.Dan.doc(sai)

    def test_lenh_va_xem(self):
        with tempfile.TemporaryDirectory() as td:
            v = Path(td) / "a.mp4"
            v.write_bytes(b"x")
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                self.assertEqual(st.main([str(v), str(Path(td) / "b.mp4"), "--dan", "like,0.5,0.5,100,0,2,xoay",
                                          "--dan", "lua,0.2,0.2,80,1,3,nay", "--xem"]), 0)
            s = out.getvalue()
            self.assertIn("[v1]", s)
            self.assertIn("rotate=", s)
            self.assertIn("-threads 2", s)
            self.assertFalse((Path(td) / "b.mp4").exists())
            with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
                st.main([str(v), str(v), "--dan", "like,0.5,0.5,100,0,2,bat"])

    @unittest.skipUnless(CO_FFMPEG, "can ffmpeg")
    def test_render_that_dung_luc_dung_cho(self):
        import numpy as np
        from PIL import Image
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "color=c=0x406080:s=320x180:d=2:r=25",
                            "-f", "lavfi", "-i", "sine=d=2", "-shortest", "-c:v", "libx264", "-preset", "ultrafast",
                            "-c:a", "aac", str(td / "a.mp4")], check=True)
            for kieu in st.KIEU:
                with self.subTest(kieu=kieu):
                    subprocess.run(st.lenh(td / "a.mp4", td / "b.mp4", [st.Dan.doc(f"tim-do,0.75,0.5,80,0.6,1.8,{kieu}")]),
                                   check=True)
                    a = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type", "-of", "csv=p=0",
                                        str(td / "b.mp4")], capture_output=True, text=True).stdout.split()
                    self.assertEqual(a, ["video", "audio"], "giu tieng")

                    def khung(t):
                        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(t), "-i", str(td / "b.mp4"), "-frames:v", "1",
                                        str(td / "k.png")], check=True)
                        return np.asarray(Image.open(td / "k.png").convert("RGB"), dtype=int)
                    nen = np.array([0x40, 0x60, 0x80])
                    truoc, giua = khung(0.3), khung(1.2)
                    self.assertLess(np.abs(truoc - nen).sum(axis=2).max(), 40, "chua toi gio ma da co sticker")
                    lech = np.abs(giua - nen).sum(axis=2) > 60
                    ys, xs = np.nonzero(lech)
                    self.assertGreater(len(xs), 300, "khong thay sticker")
                    self.assertAlmostEqual(xs.mean() / 320, 0.75, delta=0.06)
                    self.assertAlmostEqual(ys.mean() / 180, 0.5, delta=0.12)


if __name__ == "__main__":
    unittest.main()

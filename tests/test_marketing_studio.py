"""skills/marketing-studio: bo dung video marketing 8 buoc (hoc cach to chuc tu AgentKit Marketing + video mau Mibi).

Kiem: SKILL.md co mo ta kich hoat + ranh gioi "Khong dung cho", lien ket tai lieu ton tai; 4 script chay dung phan tinh toan
(khong can ffmpeg): tao khung du an, do nhip tren tieng click tong hop 120 BPM, cham DAT/SUA/CHAN, lenh xuat kho.
"""

import importlib.util
import math
import re
import struct
import sys
import tempfile
import unittest
import wave
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
SKILL = REPO_ROOT / "skills" / "marketing-studio"


def nap(ten: str):
    spec = importlib.util.spec_from_file_location(ten, SKILL / "scripts" / f"{ten}.py")
    m = importlib.util.module_from_spec(spec)
    sys.modules[ten] = m
    spec.loader.exec_module(m)
    return m


class TestSkillMd(unittest.TestCase):
    def setUp(self):
        self.md = (SKILL / "SKILL.md").read_text(encoding="utf-8")

    def test_frontmatter_va_ranh_gioi(self):
        m = re.match(r"^---\nname: (.+)\ndescription: (.+?)\n---\n", self.md, re.S)
        self.assertIsNotNone(m)
        self.assertEqual(m.group(1).strip(), "marketing-studio")
        mo_ta = m.group(2)
        self.assertLessEqual(len(mo_ta), 1024)
        self.assertIn("Không dùng cho", mo_ta)
        for ten in ("tro-ly-video-ban-tin-tan", "video-use", "kich-ban-video-marketing", "marketing"):
            self.assertIn(ten, mo_ta, f"mo ta phai chuyen viec cho {ten}")

    def test_lien_ket_ton_tai(self):
        for duong in re.findall(r"\]\((references/[^)]+)\)", self.md):
            self.assertTrue((SKILL / duong).is_file(), duong)
        for s in ("mk_du_an.py", "mk_nhip.py", "mk_xuat.py", "mk_kiem.py"):
            self.assertTrue((SKILL / "scripts" / s).is_file(), s)

    def test_luat_cung(self):
        for cum in ("Không bịa", "Cổng duyệt", "Không tải media", "một việc nặng một lúc"):
            self.assertIn(cum, self.md)


class TestDuAn(unittest.TestCase):
    def test_ten_thu_muc_bo_dau(self):
        m = nap("mk_du_an")
        self.assertEqual(m.ten_thu_muc("Thanh long ruột đỏ!"), "thanh-long-ruot-do")
        self.assertEqual(m.ten_thu_muc("***"), "du-an")

    def test_tao_va_khong_ghi_de(self):
        m = nap("mk_du_an")
        with tempfile.TemporaryDirectory() as t:
            goc = Path(t)
            d = m.tao("App Mibi", goc, "2026-12-02", xem=True)
            self.assertFalse(d.exists(), "--xem khong duoc ghi")
            d = m.tao("App Mibi", goc, "2026-12-02", xem=False)
            self.assertEqual(d.name, "2026-12-02-app-mibi")
            for f in ("brief.md", "thuong-hieu.md", "kich-ban.md", "storyboard.json", "edl.md", "nhac.txt", "dang-bai.md", "qc.md"):
                self.assertTrue((d / f).is_file(), f)
            (d / "brief.md").write_text("cua toi", encoding="utf-8")
            m.tao("App Mibi", goc, "2026-12-02", xem=False)
            self.assertEqual((d / "brief.md").read_text(encoding="utf-8"), "cua toi")


class TestNhip(unittest.TestCase):
    def test_do_120_bpm_tren_click_tong_hop(self):
        m = nap("mk_nhip")
        sr, bpm, giay = 22050, 120, 12
        mau = [0.0] * (sr * giay)
        for k in range(int(giay * bpm / 60)):
            i0 = int(k * 60 / bpm * sr)
            for j in range(600):  # click 1 kHz ngan, tat dan
                if i0 + j < len(mau):
                    mau[i0 + j] += 0.8 * math.sin(2 * math.pi * 1000 * j / sr) * math.exp(-j / 120)
        with tempfile.TemporaryDirectory() as t:
            p = Path(t) / "click.wav"
            with wave.open(str(p), "wb") as w:
                w.setnchannels(1)
                w.setsampwidth(2)
                w.setframerate(sr)
                w.writeframes(b"".join(struct.pack("<h", int(max(-1, min(1, x)) * 32767)) for x in mau))
            env = m.duong_bao(m.doc_am(p))
        do = m.do_bpm(env)
        self.assertLess(abs(do - 120), 3, f"do duoc {do:.1f} BPM")
        phach = m.moc_phach(env, do)
        self.assertLess(abs(phach[1] - phach[0] - 0.5), 0.05)
        cat = m.goi_y_cat(phach[phach <= 10], 4, 10)
        self.assertEqual(cat, sorted(cat))
        self.assertTrue(all(0 < x < 10 for x in cat))


class TestKiem(unittest.TestCase):
    def test_cham(self):
        m = nap("mk_kiem")
        tot = {"w": 1080, "h": 1920, "fps": 30, "dai": 30, "co_tieng": True, "I": -14.2, "TP": -1.6, "den": [(0.0, 0.2)]}
        self.assertTrue(all(c == "DAT" for *_, c in m.cham(tot, "9:16", -14)))
        sai_kho = dict(tot, w=1920, h=1080)
        self.assertIn("CHAN", [c for *_, c in m.cham(sai_kho, "9:16", -14)])
        nho = dict(tot, I=-16.0)
        self.assertIn(("Do to", "-16.0 LUFS (muc tieu -14)", "SUA"), m.cham(nho, "9:16", -14))
        cam = dict(tot, co_tieng=False)
        self.assertIn("CHAN", [c for *_, c in m.cham(cam, "9:16", -14)])
        den_giua = dict(tot, den=[(10.0, 11.2)])
        self.assertEqual(m.cham(den_giua, "9:16", -14)[-1][2], "CHAN")


class TestXuat(unittest.TestCase):
    def test_lenh_kho_va_tieng(self):
        m = nap("mk_xuat")
        c = m.lenh(Path("goc.mp4"), Path("ra.mp4"), "9:16", -14, None, tieng=True)
        s = " ".join(c)
        self.assertIn("-threads 2", s)
        self.assertIn("scale=1080:1920:force_original_aspect_ratio=decrease", s)
        self.assertIn("boxblur", s)
        self.assertIn("loudnorm=I=-14", s)
        self.assertIn("linear=true", s)
        self.assertNotIn("-map 0:a", " ".join(m.lenh(Path("g.mp4"), Path("r.mp4"), "1:1", -14, None, tieng=False)))


if __name__ == "__main__":
    unittest.main(verbosity=2)

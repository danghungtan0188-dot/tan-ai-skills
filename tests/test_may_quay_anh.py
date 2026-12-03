"""skills/may-quay-anh: may quay 2.5D cho anh tinh (tach lop do sau trong Docker + 8 kieu may quay HyperFrames).

Kiem khong can Docker/mo hinh/trinh duyet: chia lop theo do sau tren anh do sau tong hop, du 8 kieu, HTML sinh ra tat dinh
va dung hop dong HyperFrames, SKILL.md co ranh gioi va lien ket script.
"""

import importlib.util
import re
import sys
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
SKILL = REPO_ROOT / "skills" / "may-quay-anh"


def nap(ten: str):
    spec = importlib.util.spec_from_file_location(ten, SKILL / "scripts" / f"{ten}.py")
    m = importlib.util.module_from_spec(spec)
    sys.modules[ten] = m
    spec.loader.exec_module(m)
    return m


class TestTachLop(unittest.TestCase):
    def test_chia_lop_theo_ty_le(self):
        try:
            import numpy as np
        except ImportError:
            self.skipTest("khong co numpy")
        m = nap("tach_lop")
        sau = np.tile(np.linspace(0, 1, 100, dtype=np.float32), (50, 1))  # trai xa -> phai gan
        truoc, giua = m.chia_lop(sau, 0.2, 0.3)
        self.assertAlmostEqual(float(truoc.mean()), 0.2, delta=0.02)
        self.assertAlmostEqual(float(giua.mean()), 0.3, delta=0.02)
        self.assertFalse((truoc & giua).any())
        self.assertTrue(truoc[:, -1].all() and not truoc[:, 0].any(), "lop truoc phai la phan gan nhat")


class TestKieuMayQuay(unittest.TestCase):
    def setUp(self):
        self.m = nap("mq_dung")

    def test_du_8_kieu_va_4_hieu_ung(self):
        self.assertEqual(set(self.m.KIEU), {"day-vao", "keo-lui", "crash-zoom", "truot-ngang", "bay-vong", "nang-ha", "flycam", "rung-tay"})
        self.assertEqual(set(self.m.FX), {"bui", "nang", "suong", "hat-sang"})

    def test_html_tat_dinh_va_dung_hop_dong(self):
        for kieu in self.m.KIEU:
            for khung in self.m.KHUNG:
                with self.subTest(kieu=kieu, khung=khung):
                    a = self.m.tao_html(kieu, khung, 4.0, list(self.m.FX))
                    self.assertEqual(a, self.m.tao_html(kieu, khung, 4.0, list(self.m.FX)), "phai tat dinh")
                    self.assertNotRegex(a, r"Math\.random|Date\.now|repeat:\s*-1")
                    self.assertIn('window.__timelines["main"] = tl', a)
                    self.assertEqual(a.count('class="clip"'), 1)
                    for i in range(3):
                        self.assertIn(f'src="assets/lop-{i}-', a)
                    w, h = self.m.KHUNG[khung]
                    self.assertIn(f'data-width="{w}" data-height="{h}"', a)

    def test_lop_gan_di_nhieu_hon_lop_xa(self):
        a = self.m.tao_html("truot-ngang", "16:9", 4.0, [])
        x = [float(v) for v in re.findall(r'tl\.fromTo\("#l\d", \{"scale": [\d.]+, "x": (-?[\d.]+)', a)]
        self.assertEqual(len(x), 3)
        self.assertLess(abs(x[0]), abs(x[1]))
        self.assertLess(abs(x[1]), abs(x[2]))

    def test_skill_md(self):
        md = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        self.assertTrue(md.startswith("---\nname: may-quay-anh\n"))
        self.assertIn("Không dùng", md)
        for s in ("mq_dung.py", "mq_bang.py"):
            self.assertIn(s, md)
            self.assertTrue((SKILL / "scripts" / s).is_file())
        self.assertTrue((SKILL / "docker" / "Dockerfile").is_file())


if __name__ == "__main__":
    unittest.main(verbosity=2)

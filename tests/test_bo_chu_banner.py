"""Bo chu 63 kieu va banner truyen hinh 17 loai (motion-graphics-tan): du lieu khop khung, font du dau Viet, tieng trong the, chay kho khong ghi.

Khong render video (CI khong co trinh duyet): soi hinh bang --bang truoc khi giao.
"""

import contextlib
import hashlib
import io
import json
import re
import sys
import tempfile
import unittest
from pathlib import Path

TS = Path(__file__).resolve().parents[1] / "skills" / "motion-graphics-tan"
sys.path.insert(0, str(TS / "scripts"))

import banner_dai as bd  # noqa: E402
import bo_chu as bc  # noqa: E402

H_CHU = (TS / "assets" / "bo-chu" / "index.html").read_text(encoding="utf-8")
H_BAN = (TS / "assets" / "banner-dai" / "index.html").read_text(encoding="utf-8")


def khoa(html, ten):
    """Cac khoa cap mot cua `const TEN = {...};`"""
    khoi = html[html.index(f"const {ten} = {{"):]
    khoi = khoi[: khoi.index("\n      };")]
    return set(re.findall(r'(?:^|[\s,{])"?([a-z][a-z0-9-]*)"?: [\[\(]', khoi))


def chay(mod, *a):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        ma = mod.main([str(x) for x in a])
    return ma, out.getvalue()


class TestBoChu(unittest.TestCase):
    def test_vat_trang_tri_co_that_va_nam_gan_chu(self):
        vat_js = (TS / "assets" / "bo-chu" / "vat.js").read_text(encoding="utf-8")
        ten = set(re.findall(r'^    "([a-z-]+)": \{', vat_js, re.M))
        self.assertEqual(len(ten), 12)
        dung = set()
        for k, v in bc.BO.items():
            for tv, x, y, co, lop in v.get("v", []):
                with self.subTest(k=k, vat=tv):
                    self.assertIn(tv, ten)
                    self.assertTrue(-.5 <= x <= 1.5 and -.5 <= y <= 1.5 and .2 <= co <= 1.5)
                    self.assertIn(lop, (0, 1))
                    dung.add(tv)
        self.assertEqual(dung, ten, "vat nao cung phai co it nhat mot kieu dung")
        # chuyen dong lap phai dem huu han, render moi tat dinh
        self.assertNotIn("repeat: -1", vat_js)

    def test_vat_duoc_chen_va_co_tieng(self):
        h = bc.dung_html({"o": [{"kieu": "thanh-toan"}]}, 4, False)
        self.assertNotIn("/*VAT*/", h)
        self.assertIn('"dong-ho"', h)
        ke = bc.ke_am("thanh-toan", bc.doc_chu("thanh-toan", None), 4)
        self.assertIn("vat", [x for _, x in ke])
        self.assertEqual(ke, sorted(ke))
        self.assertNotIn("vat", [x for _, x in bc.ke_am("que-huong", bc.doc_chu("que-huong", None), 4)])

    def test_du_63_kieu_va_chi_dung_font_mau_da_khai(self):
        self.assertEqual(len(bc.BO), 63)
        font, mau, hop = khoa(H_CHU, "FONT"), khoa(H_CHU, "MAU"), khoa(H_CHU, "HOP")
        for k, v in bc.BO.items():
            for al, _, _, ds in v["h"]:
                self.assertIn(al, "tgp")
                for m in ds:
                    with self.subTest(k=k, m=m[:4]):
                        if not m[0].startswith("@"):
                            self.assertIn(m[0].rstrip("2"), font)
                            self.assertEqual(m[0].endswith("2"), "|" in m[3])
                        self.assertIn(m[2], mau)
                        tc = m[4] if len(m) > 4 else {}
                        if "hop" in tc:
                            self.assertIn(tc["hop"], hop)

    def test_font_co_bo_chu_viet_va_file_that(self):
        css = (TS / "assets" / "bo-chu" / "fonts" / "font-face.css").read_text(encoding="utf-8")
        for f in re.findall(r'\["([^"]+ VN)"', H_CHU[H_CHU.index("const FONT"):H_CHU.index("const MAU")]):
            if f in bc.MUON:
                continue
            khoi = [x for x in css.split("@font-face") if f"'{f}'" in x]
            self.assertTrue(any("U+1EA0-1EF9" in x for x in khoi), f)
        for x in re.findall(r"assets/fonts/([\w.-]+\.woff2)", css):
            self.assertTrue((TS / "assets" / "bo-chu" / "fonts" / x).exists(), x)

    def test_font_duoc_chen_dung_cho(self):
        """Loi 16/12: dau cho chen font nam trong ghi chu dau file nen moi kieu ra cung mot font mac dinh."""
        h = bc.dung_html({"o": [{"kieu": "que-huong"}]}, 4, False)
        dau_style = h.index("<style>")
        self.assertGreater(h.index("@font-face"), dau_style)
        self.assertEqual(H_CHU.count("/*FONTS*/"), 1)
        self.assertEqual(H_BAN.count("/*FONTS*/"), 1)

    def test_chu(self):
        self.assertEqual(bc.doc_chu("que-huong", "A||C"), ["A", "", "C"])
        self.assertEqual(bc.doc_chu("5-buoc", "3|việc/cần làm|hôm nay")[1], "việc|cần làm")
        for sai in ("A|B", "||"):
            with self.assertRaises(ValueError):
                bc.doc_chu("que-huong", sai)

    def test_chu_khong_pha_duoc_trang(self):
        h = bc.dung_html({"o": [{"kieu": "que-huong", "chu": ["</script><b>", "B", "C"]}]}, 4, False)
        self.assertEqual(h.count("</script>"), H_CHU.count("</script>"))


class TestBanner(unittest.TestCase):
    def test_moi_loai_co_khung_va_nguoc_lai(self):
        self.assertEqual(set(bd.MAU), khoa(H_BAN, "BAN"))
        self.assertEqual(len(bd.MAU), 17)

    def test_bieu_tuong_trong_mau_co_that(self):
        icon = set(re.findall(r'^\s+(\w+): "M', H_BAN, re.M))
        for x in bd.MAU["diem-tin"]["chu"][2:]:
            self.assertIn(x.split("@")[0], icon)

    def test_so_dong(self):
        self.assertEqual(len(bd.doc_chu("diem-tin", "A|B|c")), 3)
        for loai, sai in (("phong-su", "A|B"), ("diem-tin", "A|B"), ("goc-man", "A|B|C|D"), ("phat-bieu", "|B")):
            with self.assertRaises(ValueError):
                bd.doc_chu(loai, sai)

    def test_chu_duoc_lam_sach_truoc_khi_vao_trang(self):
        self.assertNotRegex(H_BAN, r"\$\{(?:s|c\[\d\])\}")   # moi chu phai qua E() hoac chu()

    def test_anh_nhan_chi_nhan_anh_that_cho_dung_loai(self):
        with tempfile.TemporaryDirectory() as d:
            a = Path(d) / "a.jpg"
            a.write_bytes(b"x")
            self.assertEqual(bd.doc_nhan("tin-xa", None), [])
            self.assertEqual(bd.doc_nhan("tin-xa", f"{a}, {a}"), [a, a])
            sai = (("phong-su", str(a)),                       # loai khong co o anh
                   ("tin-xa", str(Path(d) / "khong-co.jpg")),   # file khong ton tai
                   ("tin-xa", str(Path(d) / "a.txt")),          # sai duoi
                   ("tin-xa", ",".join([str(a)] * 7)))          # qua 6 anh
            for loai, s in sai:
                with self.assertRaises(ValueError, msg=s):
                    bd.doc_nhan(loai, s)

    def test_bang_mau_tin_xa_khop_trang(self):
        khoi = H_BAN[H_BAN.index("const MAU_XA"):H_BAN.index("const vienDay")]
        self.assertEqual(set(re.findall(r"^\s+(\w+):\s*\{", khoi, re.M)), set(bd.MAU_XA))

    def test_tin_xa_khong_anh_co_vong_quay_va_anh_chay_ca_banner(self):
        self.assertIn('class="xoay"', H_BAN)
        self.assertIn(".xoay", H_BAN[H_BAN.index("tl ="):])
        # anh trong o chay tu 0 den het D, khong dung giua chung
        self.assertRegex(H_BAN, r"tl\.fromTo\(e, \{ scale: [\d.]+, xPercent[^}]+\}, \{[^}]*duration: D, ease: \"none\" \}, 0\)")


class TestChung(unittest.TestCase):
    def test_tieng_nam_trong_the_va_tat_dinh(self):
        for mod, ds, chu in ((bc, bc.BO, bc.manh_chu), (bd, bd.MAU, lambda k: bd.MAU[k]["chu"])):
            for k in ds:
                for giay in (3.0, 6.0):
                    ke = mod.ke_am(k, chu(k), giay)
                    self.assertTrue(ke and all(0 <= t < giay for t, _ in ke), k)
            k = next(iter(ds))
            with tempfile.TemporaryDirectory() as d:
                bam = []
                for x in "ab":
                    f = Path(d) / f"{x}.wav"
                    mod.tieng(mod.ke_am(k, chu(k), 4), 4, f)
                    bam.append(hashlib.sha256(f.read_bytes()).hexdigest())
                self.assertEqual(*bam)

    def test_chay_kho_khong_ghi_va_tham_so_sai(self):
        with tempfile.TemporaryDirectory() as d:
            ra = Path(d) / "ra"
            for mod, k in ((bc, "que-huong"), (bd, "phong-su")):
                ma, out = chay(mod, k, "--xem", "--ra", ra)
                self.assertEqual(ma, 0)
                self.assertIn("SE LAM", out)
                self.assertEqual(chay(mod, k, "--chu", "mot", "--ra", ra)[0], 2)
                self.assertEqual(chay(mod, k, "--giay", "1", "--ra", ra)[0], 2)
            self.assertEqual(chay(bc, "que-huong", "--rong", "3", "--ra", ra)[0], 2)
            self.assertEqual(chay(bc, "que-huong", "--nen", Path(d) / "khong.jpg", "--png")[0], 2)
            self.assertEqual(chay(bd, "phong-su", "--nen", Path(d) / "khong.jpg", "--png")[0], 2)
            self.assertFalse(ra.exists())

    def test_kho_doc(self):
        for h in (bc.dung_html({"o": [{"kieu": "que-huong"}]}, 5, True), bd.dung_html("phong-su", bd.MAU["phong-su"]["chu"], 5, True)):
            self.assertIn('data-width="1080" data-height="1920"', h)
            self.assertNotIn('data-duration="4"', h)

    def test_nhip_la_json_mot_dong(self):
        for mod in (bc, bd):
            self.assertIn("T", mod.nhip())
            json.dumps(mod.nhip())


if __name__ == "__main__":
    unittest.main()

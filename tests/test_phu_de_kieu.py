"""20 kieu phu de ASS: giu dung chu va dau Viet, khong tran dong, karaoke/to tu khop gio tung chu (khong troi),
doc JSON whisper/whisperX/SRT, chu nam trong khung khi render that (9:16), khong ghi de file vao."""

import contextlib
import io
import json
import re
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

GOC = Path(__file__).resolve().parents[1]
SK = GOC / "skills" / "bien-tap-video-thong-minh-song-ngu-tan"
sys.path.insert(0, str(SK / "scripts"))

import phu_de_kieu as pd  # noqa: E402

CO_FFMPEG = shutil.which("ffmpeg") is not None
FONT_WINDOWS = {"Arial", "Segoe UI", "Segoe UI Black", "Segoe UI Semibold", "Times New Roman", "Tahoma"}
CAU = ["Ưu tiên làm đường liên ấp Bình Thủy, nối dài thêm hai cây số rưỡi",
       "Cử tri ặc biệt quan tâm: chợ, trường học, trạm y tế xã An Thạnh Thủy"]


def tu_cau(cau=CAU, buoc=0.31):
    ra, t = [], 0.2
    for c in cau:
        ws = c.split()
        for j, w in enumerate(ws):
            ra.append(pd.Tu(w, t, t + buoc - 0.03, het_cau=j == len(ws) - 1))
            t += buoc
        t += 0.4
    return ra


def su_kien(ass):
    return [ln.split(",", 9) for ln in ass.splitlines() if ln.startswith("Dialogue:")]


def bo_the(txt):
    return re.sub(r"\{[^}]*\}", "", txt).replace(r"\N", " ")


def cs(s):
    h, m, r = s.split(":")
    return round((int(h) * 3600 + int(m) * 60 + float(r)) * 100)


class KieuPhuDe(unittest.TestCase):
    def test_du_20_kieu_hop_le(self):
        self.assertEqual(len(pd.KIEU), 20)
        for ten, k in pd.KIEU.items():
            with self.subTest(kieu=ten):
                self.assertIn(k["che_do"], {"cau", "karaoke", "to-tu", "tung-tu", "mot-tu"})
                self.assertIn(k["font"], FONT_WINDOWS, "chi dung font Windows du dau Viet")
                self.assertIn(k.get("vi_tri", "duoi"), pd.CANH)
                for c in ("chu", "vien", "sang", "nhan", "hop", "nen_tu", "quang", "mau_bong"):
                    if c in k:
                        self.assertRegex(k[c], r"^#[0-9A-Fa-f]{6}$")
                if k["che_do"] in ("karaoke", "to-tu"):
                    self.assertTrue("sang" in k or "nen_tu" in k, "kieu tung chu phai co mau to")

    def test_giu_dung_chu_va_dau_moi_kieu_moi_khung(self):
        tu = tu_cau()
        for ten, k in pd.KIEU.items():
            for khung, (w, h) in pd.KHUNG.items():
                with self.subTest(kieu=ten, khung=khung):
                    ass, ds = pd.tao_ass(tu, ten, w, h, {"Bình", "Thủy"})
                    self.assertEqual([x.chu for kh in ds for x in kh.tu], [x.chu for x in tu])
                    ev = [e for e in su_kien(ass) if e[0].endswith(" 1")]
                    if k["che_do"] in ("cau", "karaoke"):
                        self.assertEqual(" ".join(bo_the(e[9]) for e in ev), " ".join(x.chu for x in tu))
                    else:
                        for e in ev:   # moi su kien chua dung chu cua khoi, khong mat dau
                            for w_ in bo_the(e[9]).split():
                                self.assertIn(w_, [x.chu for x in tu])

    def test_khong_tran_dong(self):
        dai = tu_cau(["Chủ tịch Ủy ban nhân dân xã An Thạnh Thủy phát biểu khai mạc hội nghị tiếp xúc cử tri cuối năm "
                      "hai nghìn không trăm hai mươi sáu tại hội trường văn hóa"])
        for ten, k in pd.KIEU.items():
            for khung, (w, h) in pd.KHUNG.items():
                with self.subTest(kieu=ten, khung=khung):
                    toi_da = pd.so_ky_tu_dong(k, w, h)
                    for kh in pd.chia_khoi(dai, k, w, h):
                        self.assertLessEqual(len(kh.dong), 2)
                        for d in kh.dong:
                            self.assertLessEqual(len(" ".join(kh.tu[i].chu for i in d)), toi_da)

    def test_khong_co_chu_mo_coi(self):
        tu = tu_cau(["Sáng nay, người dân ấp Bình Thủy nô nức đi bầu cử",
                     "Hơn chín mươi tám phần trăm cử tri đã bỏ phiếu"])
        for ten, k in pd.KIEU.items():
            if k["che_do"] == "mot-tu":
                continue
            for khung, (w, h) in pd.KHUNG.items():
                with self.subTest(kieu=ten, khung=khung):
                    for kh in pd.chia_khoi(tu, k, w, h):
                        self.assertGreater(len(kh.tu), 1, "khoi chi co 1 chu (chu mo coi)")

    def test_karaoke_khop_gio_khong_troi(self):
        tu = tu_cau(buoc=0.337)       # buoc le: de lo sai so lam tron
        for ten in ("karaoke-vang", "karaoke-xanh"):
            ass, ds = pd.tao_ass(tu, ten, 1920, 1080)
            for e, kh in zip(su_kien(ass), ds):
                k = [int(x) for x in re.findall(r"\\kf(\d+)", e[9])]
                self.assertEqual(len(k), len(kh.tu))
                self.assertEqual(sum(k), cs(e[2]) - cs(e[1]), "tong \\kf phai bang do dai khoi")
                moc = cs(e[1])
                for x, d in zip(kh.tu, k):
                    self.assertEqual(moc, round(x.bd * 100), "chu bat dau to dung luc noi")
                    moc += d

    def test_to_tu_dung_luc_va_noi_lien(self):
        tu = tu_cau()
        for ten in ("to-tu-vang", "danh-dau", "nay-tu", "tung-tu", "mot-tu"):
            ev = [e for e in su_kien(pd.tao_ass(tu, ten, 1080, 1920)[0]) if e[0].endswith(" 1")]
            self.assertEqual(len(ev), len(tu))
            for e, x in zip(ev, tu):
                self.assertEqual(cs(e[1]), round(x.bd * 100))
            for a, b in zip(ev, ev[1:]):
                self.assertLessEqual(cs(a[2]), cs(b[1]), "hai su kien khong chong nhau")

    def test_tung_tu_giu_bo_cuc(self):
        ev = su_kien(pd.tao_ass(tu_cau(), "tung-tu", 1920, 1080)[0])
        self.assertIn(r"{\alpha&HFF&}", ev[0][9])
        self.assertEqual(len(bo_the(ev[0][9]).split()), len(bo_the(ev[3][9]).split()), "chu chua noi van chiem cho")

    def test_doc_json_whisperx_va_srt(self):
        with tempfile.TemporaryDirectory() as td:
            j = Path(td) / "a.json"
            j.write_text(json.dumps({"segments": [{"start": 1.0, "end": 3.0, "text": "Ngày 20/12 bầu cử", "words": [
                {"word": " Ngày", "start": 1.0, "end": 1.3}, {"word": "20/12"},
                {"word": "bầu cử", "start": 2.0, "end": 2.8}]}]}, ensure_ascii=False), encoding="utf-8")
            tu, xx = pd.doc_vao(j)
            self.assertFalse(xx)
            self.assertEqual([x.chu for x in tu], ["Ngày", "20/12", "bầu", "cử"])
            self.assertTrue(all(a.bd <= b.bd for a, b in zip(tu, tu[1:])))
            self.assertAlmostEqual(tu[1].bd, 1.3)
            s = Path(td) / "a.srt"
            s.write_text("1\n00:00:01,000 --> 00:00:03,500\nXin chào\nbà con\n\n2\n00:00:04,000 --> 00:00:05,000\nHết\n",
                         encoding="utf-8")
            tu, xx = pd.doc_vao(s)
            self.assertTrue(xx)
            self.assertEqual([x.chu for x in tu], ["Xin", "chào", "bà", "con", "Hết"])
            self.assertAlmostEqual(tu[-1].kt, 5.0)
            self.assertTrue(tu[3].het_cau)

    def test_thoat_ky_tu_ass(self):
        ass, _ = pd.tao_ass([pd.Tu("{\\b1}hack", 0, 1, True)], "ban-tin", 1920, 1080)
        self.assertNotIn("{\\b1}", su_kien(ass)[0][9])

    @unittest.skipUnless(CO_FFMPEG, "can ffmpeg")
    def test_render_that_chu_nam_trong_khung(self):
        import numpy as np
        from PIL import Image
        tu = tu_cau()
        w, h = pd.KHUNG["9:16"]
        with tempfile.TemporaryDirectory() as td:
            for ten in ("mot-tu", "danh-dau", "ban-tin-hop", "phong-van"):
                with self.subTest(kieu=ten):
                    ass = Path(td) / f"{ten}.ass"
                    ass.write_text(pd.tao_ass(tu, ten, w, h)[0], encoding="utf-8")
                    rong = Path(td) / "rong.ass"
                    rong.write_text(pd.tao_ass(tu, ten, w, h)[0].split("[Events]")[0] + "[Events]\n", encoding="utf-8")
                    t = tu[9].bd + 0.05
                    pd.chup(ass, w, h, t, Path(td) / "c.png")
                    pd.chup(rong, w, h, t, Path(td) / "k.png")
                    a = np.asarray(Image.open(Path(td) / "c.png").convert("L"), dtype=int)
                    b = np.asarray(Image.open(Path(td) / "k.png").convert("L"), dtype=int)
                    ys, xs = np.nonzero(np.abs(a - b) > 40)
                    self.assertGreater(len(xs), 500, "khong thay chu: font khong nap?")
                    self.assertGreaterEqual(xs.min(), w * 0.02)
                    self.assertLessEqual(xs.max(), w * 0.98)
                    self.assertGreaterEqual(ys.min(), h * 0.02)
                    self.assertLessEqual(ys.max(), h * 0.98)

    def test_cli_khong_ghi_de_va_xem(self):
        with tempfile.TemporaryDirectory() as td:
            s = Path(td) / "a.srt"
            s.write_text("1\n00:00:01,000 --> 00:00:02,000\nXin chào\n", encoding="utf-8")
            with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
                pd.main([str(s), str(s)])
            out = io.StringIO()
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
                self.assertEqual(pd.main([str(s), str(Path(td) / "b.ass"), "--kieu", "karaoke-vang", "--xem"]), 0)
            self.assertFalse((Path(td) / "b.ass").exists())
            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                self.assertEqual(pd.main([str(s), str(Path(td) / "b.ass"), "--khung", "9:16"]), 0)
            self.assertIn("PlayResY: 1920", (Path(td) / "b.ass").read_text(encoding="utf-8"))


NGHE_GIA = [{"start": 0.5, "end": 2.6, "text": "uu tien lam duong lien ap binh thuy",
             "words": [{"word": w, "start": 0.5 + 0.3 * i, "end": 0.75 + 0.3 * i} for i, w in
                       enumerate("uu tien lam duong lien ap binh thuy".split())]}]


class NgheVaKichBan(unittest.TestCase):
    """--nghe: video -> faster-whisper -> karaoke. Whisper gia lap (CI khong tai mo hinh)."""

    def test_sua_theo_kich_ban_giu_moc_thay_chu(self):
        nghe = [{"start": 0.5, "end": 2.6, "text": "", "words": [
            {"word": w, "start": 0.5 + 0.3 * i, "end": 0.75 + 0.3 * i}
            for i, w in enumerate("Ưu tiên làm đường liên ấp Bình Thủ".split())]}]
        doan, khop = pd.sua_theo_kich_ban(nghe, "Ưu tiên làm đường liên ấp Bình Thủy. Nối dài hai cây số.")
        self.assertEqual([d["text"] for d in doan], ["Ưu tiên làm đường liên ấp Bình Thủy.", "Nối dài hai cây số."])
        tu = [w for d in doan for w in d["words"]]
        self.assertEqual(tu[1]["word"], "tiên")
        self.assertAlmostEqual(tu[1]["start"], 0.8, msg="chu khop: lay dung moc whisper")
        self.assertEqual(tu[7]["word"], "Thủy.", "chu whisper nghe sai -> lay chu kich ban")
        bd = [w["start"] for w in tu]
        self.assertEqual(bd, sorted(bd), "moc tang dan")
        self.assertTrue(all(w["end"] > w["start"] for w in tu))
        self.assertGreater(khop, 0.4)

    def test_kich_ban_lech_hoan_toan_bao_it_khop(self):
        _, khop = pd.sua_theo_kich_ban(NGHE_GIA, "Hôm nay trời nắng đẹp")
        self.assertLess(khop, 0.6)

    def test_cli_video_vao_goi_nghe_ghi_loi_json(self):
        goc = pd.nghe
        goi = []
        pd.nghe = lambda media, mo_hinh="base": goi.append((media, mo_hinh)) or json.loads(json.dumps(NGHE_GIA))
        try:
            with tempfile.TemporaryDirectory() as td:
                v = Path(td) / "v.mp4"
                v.write_bytes(b"gia")
                ra = Path(td) / "r.ass"
                with contextlib.redirect_stdout(io.StringIO()):
                    self.assertEqual(pd.main([str(v), str(ra), "--kieu", "karaoke-vang", "--mo-hinh", "small"]), 0)
                self.assertEqual(goi[0][1], "small")
                loi = json.loads(ra.with_suffix(".loi.json").read_text(encoding="utf-8"))
                self.assertEqual(loi[0]["words"][0]["word"], "uu")
                self.assertIn("\\kf", ra.read_text(encoding="utf-8"), "ra karaoke tung chu")
                kb = Path(td) / "kb.txt"
                kb.write_text("Ưu tiên làm đường liên ấp Bình Thủy", encoding="utf-8")
                with contextlib.redirect_stdout(io.StringIO()):
                    pd.main([str(v), str(ra), "--kieu", "karaoke-vang", "--kich-ban", str(kb)])
                self.assertIn("Thủy", ra.read_text(encoding="utf-8"), "chu lay tu kich ban, co dau")
        finally:
            pd.nghe = goc

    def test_kich_ban_can_video_vao(self):
        with tempfile.TemporaryDirectory() as td:
            s = Path(td) / "a.srt"
            s.write_text("1\n00:00:01,000 --> 00:00:02,000\nXin chào\n", encoding="utf-8")
            with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
                pd.main([str(s), str(Path(td) / "b.ass"), "--kich-ban", str(s)])


if __name__ == "__main__":
    unittest.main()

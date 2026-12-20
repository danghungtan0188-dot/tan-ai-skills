"""So tai nguyen chung: gom moi kieu chu, vat, hieu ung, chuyen canh, phu de, loc mau, chinh mau, mau video dang co trong repo
vao MOT file tai-nguyen.json (8 nhom), kem nguon, giay phep, lenh dung. So dung tu chinh cac file du lieu nen luon khop repo.

    python tai-nguyen/so_tai_nguyen.py --dung              # dung lai tai-nguyen.json
    python tai-nguyen/so_tai_nguyen.py --ds                # dem theo nhom
    python tai-nguyen/so_tai_nguyen.py tim "tin nong"      # tim (khong can go dau)
    python tai-nguyen/so_tai_nguyen.py tim vang --nhom chu
    python tai-nguyen/so_tai_nguyen.py --kiem              # file co khop repo va du nguon/giay phep khong (dung trong test)

Khong chay render, khong mang, chi doc file: may nhe.
"""
from __future__ import annotations

import argparse
import ast
import json
import re
import sys
import unicodedata
from pathlib import Path

GOC = Path(__file__).resolve().parents[1]
RA = Path(__file__).resolve().parent / "tai-nguyen.json"
SK = GOC / "skills"
MG = SK / "motion-graphics-tan"
NHOM = {
    "chu": "Chữ, tiêu đề, banner",
    "sticker": "Biểu tượng, vật trang trí",
    "hieu-ung": "Hiệu ứng hình, máy quay",
    "chuyen-canh": "Chuyển cảnh",
    "phu-de": "Phụ đề",
    "loc-mau": "Bộ lọc màu, LUT",
    "chinh-mau": "Chỉnh sáng, màu, nét",
    "mau-video": "Mẫu video, thẻ đồ họa",
}
TU_LAM = "Tự làm trong repo"
VI = {  # nghia tieng Viet cho ten tieng Anh trong presets.py, de tim bang tieng Viet
    "natural": "tự nhiên", "vibrant": "tươi rực", "cinematic": "điện ảnh tối góc", "warm": "ấm", "cool": "lạnh",
    "bw": "đen trắng", "vintage": "cổ điển hạt phim", "news_clean": "bản tin sạch nét",
    "flash_white": "chớp trắng", "shake": "rung lắc", "glitch_rgb": "nhiễu tách màu glitch", "film_grain": "hạt phim",
    "vignette": "tối góc", "zoom_blur": "nhòe mờ", "light_leak": "ánh hắt ấm",
    "title_clean": "tiêu đề trắng viền xanh", "gold_impact_title": "tiêu đề vàng đậm", "lower_third": "tên chức danh", "news_banner": "băng tin viền đỏ",
}


def _ast(f: Path) -> ast.Module:
    return ast.parse(f.read_text(encoding="utf-8"))


def dict_ten(f: Path, ten: str) -> dict:
    """Dict hang so cap module ten `ten` (khong import file: khong chay code ben ngoai)."""
    for n in _ast(f).body:
        dich = n.targets[0] if isinstance(n, ast.Assign) else n.target if isinstance(n, ast.AnnAssign) else None
        if isinstance(dich, ast.Name) and dich.id == ten:
            return ast.literal_eval(n.value)
    raise KeyError(f"{f.name}: khong thay {ten}")


def dict_trong_ham(f: Path, ham: str) -> list[str]:
    """Khoa cua dict viet thang trong ham (presets.py)."""
    for n in ast.walk(_ast(f)):
        if isinstance(n, ast.FunctionDef) and n.name == ham:
            for d in ast.walk(n):
                if isinstance(d, ast.Dict) and d.keys and all(isinstance(k, ast.Constant) for k in d.keys):
                    return [k.value for k in d.keys]
    raise KeyError(f"{f.name}: khong thay dict trong {ham}")


def rel(p: Path) -> str:
    return p.relative_to(GOC).as_posix()


def bo_dau(s: str) -> str:
    s = unicodedata.normalize("NFD", s.lower().replace("đ", "d"))
    return "".join(c for c in s if unicodedata.category(c) != "Mn")


def muc(nhom, loai, ten, mo_ta, nguon: Path, lenh, giay_phep=TU_LAM, xem: Path | None = None, the=()) -> dict:
    return {"id": f"{nhom}/{loai}/{ten}", "nhom": nhom, "loai": loai, "ten": ten, "mo_ta": mo_ta,
            "the": sorted({*the, *re.findall(r"[a-z0-9]+", bo_dau(f"{ten} {mo_ta}"))}),
            "nguon": rel(nguon), "giay_phep": giay_phep, "lenh": lenh, "xem": rel(xem) if xem and xem.exists() else None}


def chu() -> list[dict]:
    ra = []
    kieu = json.loads((MG / "assets/bo-chu/kieu.json").read_text(encoding="utf-8"))["kieu"]
    for k, v in kieu.items():
        loai = "chu-kem-vat" if v.get("v") else "bo-chu"
        ra.append(muc("chu", loai, k, v["n"], MG / "assets/bo-chu/kieu.json",
                      f"python skills/motion-graphics-tan/scripts/bo_chu.py {k}", "Tự làm; font OFL", MG / "assets/bo-chu/bang-1.jpg"))
    mau = json.loads((MG / "assets/banner-dai/mau.json").read_text(encoding="utf-8"))
    for k, v in mau.items():
        if k.startswith("_"):
            continue
        ra.append(muc("chu", "banner-dai", k, v.get("n", k) if isinstance(v, dict) else k, MG / "assets/banner-dai/mau.json",
                      f"python skills/motion-graphics-tan/scripts/banner_dai.py {k}", xem=MG / "assets/banner-dai/bang.jpg"))
    td = MG / "scripts/render_tieu_de.py"
    kieu_td = ast.literal_eval(next(n.value for n in _ast(td).body if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "KIEU"))
    for k in kieu_td:
        ra.append(muc("chu", "tieu-de", k, "tiêu đề nhiều lớp (title preset)", td, f"python skills/motion-graphics-tan/scripts/render_tieu_de.py {k}"))
    js = (MG / "assets/chu-dong/chu-dong.js").read_text(encoding="utf-8")
    for nhom, co, ta in (("VAO", "--vao", "chữ động: kiểu vào"), ("RA", "--ra", "chữ động: kiểu ra"), ("LAP", "--lap", "chữ động: kiểu lặp")):
        khoi = js[js.index(f"const {nhom} = {{"):]
        for k in re.findall(r'^\s+"([\w-]+)": \(', khoi[: khoi.index("\n  };")], re.M):
            ra.append(muc("chu", f"chu-dong-{nhom.lower()}", k, ta, MG / "assets/chu-dong/chu-dong.js",
                          f"python skills/motion-graphics-tan/scripts/render_chu_dong.py {co} {k}"))
    pr = SK / "chuyen-gia-edit-video-tan/scripts/presets.py"
    for k in dict_trong_ham(pr, "text_style"):
        ra.append(muc("chu", "kieu-ffmpeg", k, f"{VI.get(k, k)}: kiểu chữ drawtext ffmpeg (viền, bóng)", pr, f"presets.text_style('{k}')"))
    return ra


def sticker() -> list[dict]:
    ra = []
    for f in sorted((SK / "chuyen-gia-edit-video-tan/assets/broadcast/icons").glob("*.svg")):
        ra.append(muc("sticker", "bieu-tuong", f.stem, "biểu tượng SVG tĩnh cho đồ họa đài", f,
                      "presets.sticker_overlay(...) hoặc scripts/icons.py", xem=f))
    sd = SK / "hieu-ung-video/assets/sticker"
    for k, v in json.loads((sd / "danh-sach.json").read_text(encoding="utf-8")).items():
        if not k.startswith("_"):
            ra.append(muc("sticker", f"emoji-{v['nhom']}", k, v["n"], sd / "fluent" / f"{k}.png",
                          f"python skills/hieu-ung-video/scripts/sticker.py vao.mp4 ra.mp4 --dan {k},0.85,0.25,180,1,3.5,bat",
                          "MIT (Microsoft Fluent Emoji)", sd / "bang.jpg"))
    for k, v in json.loads((sd / "noto-dong.json").read_text(encoding="utf-8")).items():
        if not k.startswith("_"):
            ra.append(muc("sticker", f"emoji-dong-{v['nhom']}", f"dong-{k}", f"{v['n']} (tự chuyển động)", sd / "noto-dong.json",
                          f"python skills/hieu-ung-video/scripts/sticker.py vao.mp4 ra.mp4 --dan dong-{k},0.85,0.25,180,1,3.5,bat",
                          "CC BY 4.0 (Google Noto) - phải ghi nguồn", sd / "bang-dong.jpg"))
    vat = (MG / "assets/bo-chu/vat.js").read_text(encoding="utf-8")
    for k in re.findall(r'^    "([a-z-]+)": \{', vat, re.M):
        ra.append(muc("sticker", "vat-dong", k, "vật trang trí SVG có chuyển động, đi kèm bộ chữ", MG / "assets/bo-chu/vat.js",
                      'thêm "v" trong kieu.json của bo_chu', xem=MG / "assets/bo-chu/bang-5.jpg"))
    return ra


def hieu_ung() -> list[dict]:
    ra = []
    pr = SK / "chuyen-gia-edit-video-tan/scripts/presets.py"
    for k in dict_trong_ham(pr, "effect"):
        ra.append(muc("hieu-ung", "ffmpeg", k, f"{VI.get(k, k)}: hiệu ứng ffmpeg có độ mạnh và thời điểm", pr, f"presets.effect('{k}', start, end, strength)"))
    mq = SK / "hieu-ung-video/scripts/may_quay.py"
    for k, v in dict_ten(mq, "KIEU").items():
        ra.append(muc("hieu-ung", "may-quay", k, v, mq, f"python skills/hieu-ung-video/scripts/may_quay.py vao.mp4 ra.mp4 --kieu {k}"))
    for k, v in dict_ten(mq, "NHIP").items():
        ra.append(muc("hieu-ung", "tua-nhip", k, v, mq, f"python skills/hieu-ung-video/scripts/may_quay.py vao.mp4 ra.mp4 --nhip {k}"))
    cd = SK / "hieu-ung-video/scripts/chuyen_dong_clip.py"
    for ten, co in (("VAO", "--vao"), ("RA", "--ra"), ("COMBO", "--combo")):
        for k, v in dict_ten(cd, ten).items():
            ra.append(muc("hieu-ung", f"clip-{ten.lower()}", k, v, cd, f"python skills/hieu-ung-video/scripts/chuyen_dong_clip.py {co} {k}"))
    return ra


def chuyen_canh() -> list[dict]:
    ra = []
    cc = SK / "hieu-ung-video/scripts/chuyen_canh.py"
    for k, (xf, nhom, ta) in dict_ten(cc, "KIEU").items():
        ra.append(muc("chuyen-canh", f"xfade-{nhom}", k, f"{ta} (xfade {xf})", cc,
                      f"python skills/hieu-ung-video/scripts/chuyen_canh.py ra.mp4 a.mp4 b.mp4 --kieu {k}"))
    gc = GOC / "do-hoa/src/mau/GhepCanh.tsx"
    if gc.exists():
        for k in sorted(set(re.findall(r'from "@remotion/transitions/([\w-]+)"', gc.read_text(encoding="utf-8")))):
            ra.append(muc("chuyen-canh", "remotion", k, "chuyển cảnh Remotion trong mẫu GhepCanh", gc, "mẫu GhepCanh (do-hoa)", "Remotion (giấy phép Remotion)"))
    return ra


def phu_de() -> list[dict]:
    b = SK / "bien-tap-video-thong-minh-song-ngu-tan/scripts"
    ds = [
        (b / "moc_tung_chu.py", "moc-tung-chu", "mốc thời gian từng chữ (whisper) để chữ khớp lời"),
        (b / "make_bilingual_ass.py", "song-ngu-ass", "phụ đề song ngữ Anh trên, Việt dưới (ASS)"),
        (b / "make_lower_thirds_ass.py", "lower-third-ass", "tên, chức danh dạng phụ đề ASS"),
        (b / "export_subtitles.py", "xuat-srt-vtt", "xuất SRT tiếng Việt, tiếng Anh, VTT"),
        (b / "phu_de_tranh_mat.py", "tranh-mat", "dời phụ đề khỏi vùng mặt người"),
        (b / "kiem_caption.py", "kiem-caption", "kiểm phụ đề trước khi đăng"),
        (MG / "assets/ky-thuat/phu-de-to-tu", "to-tu-khoa", "phụ đề tô từ khóa (thẻ HyperFrames)"),
    ]
    ra = [muc("phu-de", "cong-cu", ten, ta, f, f"xem {rel(f)}") for f, ten, ta in ds if f.exists()]
    kj = b.parent / "assets/phu-de-kieu/kieu.json"
    for k, v in json.loads(kj.read_text(encoding="utf-8")).items():
        if not k.startswith("_"):
            ra.append(muc("phu-de", f"kieu-{v['che_do']}", k, v["n"], kj,
                          f"python skills/bien-tap-video-thong-minh-song-ngu-tan/scripts/phu_de_kieu.py loi.json ra.ass --kieu {k}",
                          "Tự làm; font Windows", b.parent / "assets/phu-de-kieu/bang-16x9.jpg"))
    return ra


def loc_mau() -> list[dict]:
    ra = []
    pr = SK / "chuyen-gia-edit-video-tan/scripts/presets.py"
    for k in dict_trong_ham(pr, "filter_preset"):
        ra.append(muc("loc-mau", "ffmpeg", k, f"{VI.get(k, k)}: bộ lọc màu ffmpeg", pr, f"presets.filter_preset('{k}')"))
    gr = SK / "video-use/helpers/grade.py"
    for k in dict_ten(gr, "PRESETS"):
        ra.append(muc("loc-mau", "grade", k, "kiểu chỉnh màu của video-use", gr, f"python skills/video-use/helpers/grade.py --preset {k}", "MIT (Browser Use)"))
    ct = GOC / "tai-nguyen/lut/cong-thuc.json"
    for k, v in json.loads(ct.read_text(encoding="utf-8")).items():
        if not k.startswith("_"):
            ra.append(muc("loc-mau", "lut", k, v["n"], ct, f"python tai-nguyen/ap_lut.py vao.mp4 ra.mp4 --lut {k} --manh 0.8",
                          "Tự làm (CC0)", GOC / "tai-nguyen/lut/xem/bang.jpg"))
    return ra


def chinh_mau() -> list[dict]:
    pr = SK / "chuyen-gia-edit-video-tan/scripts/presets.py"
    ds = [("brightness", "độ sáng"), ("contrast", "tương phản"), ("saturation", "bão hòa màu"), ("gamma", "gamma"),
          ("temperature", "nhiệt màu ấm/lạnh"), ("sharpen", "làm nét"), ("denoise", "khử nhiễu"), ("vignette", "tối góc")]
    ra = [muc("chinh-mau", "thong-so", k, ta, pr, f"presets.adjustment({{'{k}': ...}})") for k, ta in ds]
    gr = SK / "video-use/helpers/grade.py"
    ra.append(muc("chinh-mau", "tu-dong", "auto-grade", "tự đo clip rồi chỉnh sáng, tương phản, màu", gr,
                  "python skills/video-use/helpers/grade.py --auto", "MIT (Browser Use)"))
    return ra


def mau_video() -> list[dict]:
    ra = []
    dm = GOC / "do-hoa/danh-muc.json"
    if dm.exists():
        for k, v in json.loads(dm.read_text(encoding="utf-8"))["mau"].items():
            ra.append(muc("mau-video", "remotion", k, v["dungKhi"], dm, f"Remotion composition {k} (do-hoa)", "Tự làm; Remotion", the=[bo_dau(v["nhom"])]))
    for d in sorted((MG / "assets/mau").iterdir()):
        if d.is_dir():
            ra.append(muc("mau-video", "phong-cach", d.name, "thẻ mẫu phong cách motion graphics", d / "index.html",
                          f"python skills/motion-graphics-tan/scripts/render_mau.py {d.name}"))
    for d in sorted((MG / "assets/ky-thuat").iterdir()):
        if d.is_dir() and (d / "index.html").exists():
            ra.append(muc("mau-video", "the-ky-thuat", d.name, "thẻ kỹ thuật HyperFrames", d / "index.html",
                          f"python skills/motion-graphics-tan/scripts/render_mau.py {d.name}"))
    return ra


def dung() -> dict:
    ds = chu() + sticker() + hieu_ung() + chuyen_canh() + phu_de() + loc_mau() + chinh_mau() + mau_video()
    trung = {x["id"] for x in ds if sum(y["id"] == x["id"] for y in ds) > 1}
    if trung:
        raise SystemExit(f"id trung: {sorted(trung)}")
    return {"_ghi_chu": "File sinh tu dong bang tai-nguyen/so_tai_nguyen.py --dung. Khong sua tay.",
            "nhom": NHOM, "dem": {k: sum(x["nhom"] == k for x in ds) for k in NHOM}, "tai_nguyen": ds}


def tim(so: dict, cau: str, nhom: str | None) -> list[dict]:
    tu = re.findall(r"[a-z0-9]+", bo_dau(cau))
    kq = []
    for x in so["tai_nguyen"]:
        if nhom and x["nhom"] != nhom:
            continue
        the = set(x["the"]) | set(re.findall(r"[a-z0-9]+", bo_dau(x["id"])))
        if all(t in the for t in tu):   # moi tu phai khop tron mot the, khong khop mau chu ("ho" khong khop "phong")
            cum = " ".join(re.findall(r"[a-z0-9]+", bo_dau(f"{x['ten']} {x['mo_ta']}")))
            kq.append(((bo_dau(x["ten"]) == "-".join(tu)) * 10 + (" ".join(tu) in cum) * 5, x))
    return [x for _, x in sorted(kq, key=lambda z: -z[0])]


def main(argv: list[str] | None = None) -> int:
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("lenh", nargs="?", choices=["tim"])
    ap.add_argument("cau", nargs="?")
    ap.add_argument("--nhom", choices=list(NHOM))
    ap.add_argument("--dung", action="store_true")
    ap.add_argument("--ds", action="store_true")
    ap.add_argument("--kiem", action="store_true")
    a = ap.parse_args(argv)
    if a.dung:
        so = dung()
        RA.write_text(json.dumps(so, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print(f"-> {rel(RA)}: {len(so['tai_nguyen'])} muc")
        a.ds = True
    if a.kiem:
        moi, cu = dung(), json.loads(RA.read_text(encoding="utf-8"))
        loi = [] if moi == cu else ["tai-nguyen.json cu: chay --dung"]
        loi += [x["id"] for x in moi["tai_nguyen"] if not x["giay_phep"] or "?" in x["giay_phep"] or not (GOC / x["nguon"]).exists()]
        print("KIEM:", "ok" if not loi else f"LOI {loi[:10]}")
        return 1 if loi else 0
    so = json.loads(RA.read_text(encoding="utf-8"))
    if a.ds:
        for k, v in so["nhom"].items():
            print(f"{k:12} {so['dem'][k]:4}  {v}")
        print(f"{'tong':12} {len(so['tai_nguyen']):4}")
        return 0
    if a.lenh == "tim" and a.cau:
        kq = tim(so, a.cau, a.nhom)
        for x in kq[:20]:
            print(f"{x['id']:40} {x['mo_ta'][:60]}\n{'':40} {x['lenh']}")
        print(f"({len(kq)} ket qua)")
        return 0 if kq else 1
    ap.error("chon --dung, --ds, --kiem hoac tim <tu khoa>")
    return 2


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Ban nhap B-roll: kich ban -> moi cau (doan) mot canh -> tu khoa -> chon canh trong kho clip da gan nhan
-> video nhap: canh co clip phat toan khung, canh thieu hien the "THIEU B-ROLL" ghi loi + nhan can quay.

    python broll_nhap.py --kich-ban kich-ban.txt --clip D:/kho --so-nhan nhan.json --ra nhap.mp4 --xem
    python broll_nhap.py --kich-ban kich-ban.txt --clip D:/kho --so-nhan nhan.json --giong giong/ --ra nhap.mp4

Vao:
  --kich-ban  moi doan (cach nhau dong trong) = mot canh.
  --clip      thu muc clip; ten clip = "nguon" trong so nhan (+ .mp4/.MP4/.mov).
  --so-nhan   {"canh": [{"nguon", "tu", "den", "nhan": [...], "co", "ghi_chu"}]} - ghi SAU KHI XEM ANH (survey_rushes.py).
  --tu-khoa   {"nhan": {"ten-nhan": ["tu khoa", ...]}}; mac dinh references/broll-tu-khoa.json (21 nhan ban tin).
  --giong     (tuy chon) doan-01.wav, doan-02.wav...: do dai canh theo giong that va ghep giong vao nhap.
  --tu-chon   (tuy chon) {"so canh": {"nguon", "tu", "den"}}: canh nguoi dung chon tay, may giu nguyen.
Ra: <ra>.mp4 (1280x720) + <ra>.ke-hoach.json + <ra>.thieu.md (danh sach can quay them).

Khop: tu khoa co dau khop dung dau (hop != hợp), khong dau khop ban bo dau, dung ranh gioi tu. Moi canh kho dung
mot lan; hai canh lien nhau khac nguon; canh kho phai dai >= canh + du phong. Tat dinh: cung vao -> cung ra.
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import tempfile
import unicodedata
from pathlib import Path

HERE = Path(__file__).resolve().parent
TU_KHOA_MAC_DINH = HERE.parent / "references" / "broll-tu-khoa.json"
DEM_TRUOC, DEM_SAU = 0.35, 0.55        # giay truoc / sau giong moi canh (nhu may dung kenh)
GIAY_MOI_TU = 0.30                     # chua co giong thi uoc tinh
DU_PHONG = 0.3
W, H, FPS = 1280, 720, 25
SB_COT, SB_W, SB_H, SB_ANH, SB_TIEU_DE = 4, 480, 360, 270, 72   # storyboard: 4 cot, o 480x360 (anh 480x270 + 2 dong chu)
DUOI = (".mp4", ".MP4", ".mov", ".MOV", ".mkv")
FONT_DAM = ["C:/Windows/Fonts/arialbd.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "/Library/Fonts/Arial Bold.ttf"]
FONT_THUONG = ["C:/Windows/Fonts/arial.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "/Library/Fonts/Arial.ttf"]
LY_DO = {"khong-tu-khoa": "Lời chưa có từ khóa nào khớp nhãn — thêm từ khóa hoặc tự chọn cảnh",
         "khong-co-canh": "Kho chưa có cảnh mang nhãn này — cần quay thêm",
         "ngan": "Cảnh hợp trong kho đều ngắn hơn cảnh cần",
         "het-canh": "Cảnh hợp đã dùng hết hoặc trùng nguồn với cảnh kề bên",
         "khong-co-file": "Đã chọn được cảnh nhưng chưa có file clip trong thư mục"}
_TEN_NGUON = re.compile(r"^[\w][\w.-]*$")


# ---------- khop tu khoa ----------
def _chuan(s: str) -> str:
    return " ".join(unicodedata.normalize("NFC", s).lower().split())


def bo_dau(s: str) -> str:
    """Bo dau, chu thuong; moi chu NFC -> mot chu (giu vi tri)."""
    return "".join("d" if c in "đĐ" else unicodedata.normalize("NFD", c)[0] for c in _chuan(s))


def _mau(kw: str) -> re.Pattern:
    return re.compile(r"(?<!\w)" + r"\s+".join(re.escape(t) for t in kw.split()) + r"(?!\w)")


def khop_nhan(loi: str, tu_khoa: dict[str, list[str]]) -> list[str]:
    """Nhan co tu khoa trong loi, theo vi tri xuat hien dau tien (hoa: theo ten nhan)."""
    co_dau, khong_dau = _chuan(loi), bo_dau(loi)
    vi_tri: dict[str, int] = {}
    for nhan, ds in tu_khoa.items():
        for kw in ds:
            k = _chuan(kw)
            m = _mau(k).search(khong_dau if k == bo_dau(k) else co_dau)
            if m and m.start() < vi_tri.get(nhan, 10**9):
                vi_tri[nhan] = m.start()
    return sorted(vi_tri, key=lambda n: (vi_tri[n], n))


def kiem_so_nhan(d: dict, tu_khoa: dict) -> list[dict]:
    ra = []
    for i, h in enumerate(d.get("canh", []), 1):
        ng, tu, den, nhan = h.get("nguon"), h.get("tu"), h.get("den"), h.get("nhan")
        if not isinstance(ng, str) or not _TEN_NGUON.match(ng) or ".." in ng:
            raise ValueError(f"so nhan hang {i}: 'nguon' phai la ten file (khong duong dan), co: {ng!r}")
        if not all(isinstance(x, (int, float)) and not isinstance(x, bool) for x in (tu, den)) or not 0 <= tu < den:
            raise ValueError(f"so nhan hang {i} ({ng}): can 0 <= tu < den")
        if not isinstance(nhan, list) or not nhan or not all(isinstance(n, str) for n in nhan):
            raise ValueError(f"so nhan hang {i} ({ng}): 'nhan' phai la danh sach khong rong")
        la = [n for n in nhan if n not in tu_khoa]
        if la:
            raise ValueError(f"so nhan hang {i} ({ng}): nhan {la} khong co trong tu dien tu khoa")
        ra.append(h)
    return ra


def chon(canh: list[dict], so_nhan: list[dict], tu_khoa: dict, da_co: dict, du_phong: float = DU_PHONG) -> dict:
    """canh: [{so, dai, loi}]; da_co: canh tu chon {so: {nguon, tu, den}}. -> {chon: {so: {...}}, thieu: [{so, ly_do}]}"""
    kho = sorted(so_nhan, key=lambda h: (h["nguon"], h["tu"], h["den"]))
    dung = {(c["nguon"], c["tu"], c["den"]) for c in da_co.values()}
    nguon_tai = {int(so): c["nguon"] for so, c in da_co.items()}
    kq, thieu = {}, []
    for c in sorted(canh, key=lambda x: x["so"]):
        so = c["so"]
        if str(so) in da_co:
            continue
        nhan = khop_nhan(c["loi"], tu_khoa)
        if not nhan:
            thieu.append({"so": so, "ly_do": "khong-tu-khoa"})
            continue
        ung = [h for h in kho if set(h["nhan"]) & set(nhan)]
        du_dai = [h for h in ung if h["den"] - h["tu"] >= c["dai"] + du_phong - 1e-9]
        duoc = [h for h in du_dai if (h["nguon"], h["tu"], h["den"]) not in dung
                and h["nguon"] not in (nguon_tai.get(so - 1), nguon_tai.get(so + 1))]
        if not duoc:
            thieu.append({"so": so, "ly_do": "khong-co-canh" if not ung else "ngan" if not du_dai else "het-canh"})
            continue

        def diem(h, nhan=nhan):
            trung = [n for n in h["nhan"] if n in nhan]
            return (-len(set(trung)), min(nhan.index(n) for n in trung), h["nguon"], h["tu"], h["den"])

        h = min(duoc, key=diem)
        dung.add((h["nguon"], h["tu"], h["den"]))
        nguon_tai[so] = h["nguon"]
        kq[so] = {"nguon": h["nguon"], "tu": h["tu"], "den": h["den"], "nhan": [n for n in nhan if n in h["nhan"]]}
    return {"chon": kq, "thieu": thieu}


# ---------- ke hoach ----------
def tim_file(thu: Path, nguon: str) -> Path | None:
    for d in DUOI:
        if (thu / f"{nguon}{d}").exists():
            return thu / f"{nguon}{d}"
    return None


def ke_hoach(canh: list[dict], kq: dict, da_co: dict, tu_khoa: dict, thu_clip: Path) -> list[dict]:
    """Moi canh mot dong theo thu tu: {so, dai, loi, loai: clip|thieu, nguon, tu, file | ly_do, nhan} (+ wav, giong_lech neu co)."""
    thieu = {t["so"]: t["ly_do"] for t in kq["thieu"]}
    co = {**{int(k): v for k, v in da_co.items()}, **kq["chon"]}
    ra = []
    for c in sorted(canh, key=lambda x: x["so"]):
        so = c["so"]
        dong = {k: c[k] for k in ("so", "dai", "loi")}
        for k in ("wav", "giong_lech"):
            if c.get(k) is not None:
                dong[k] = c[k]
        x = co.get(so)
        f = tim_file(thu_clip, x["nguon"]) if x else None
        if x and f:
            dong.update(loai="clip", nguon=x["nguon"], tu=x["tu"], file=str(f))
        else:
            dong.update(loai="thieu", ly_do=thieu.get(so, "khong-co-file"), nhan=khop_nhan(c["loi"], tu_khoa))
            if x:
                dong["nguon"] = x["nguon"]
        ra.append(dong)
    return ra


def do_dai(f: Path) -> float:
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(f)],
                       capture_output=True, text=True, check=True)
    return float(r.stdout.strip())


def doc_canh(kich_ban: Path, giong: Path | None) -> list[dict]:
    ds = [" ".join(p.split()) for p in re.split(r"\n\s*\n", kich_ban.read_text(encoding="utf-8-sig")) if p.strip()]
    ra = []
    for i, loi in enumerate(ds, 1):
        wav = giong / f"doan-{i:02d}.wav" if giong else None
        g = do_dai(wav) if wav and wav.exists() else round(GIAY_MOI_TU * len(loi.split()) + 0.4, 2)
        c = {"so": i, "dai": round(DEM_TRUOC + g + DEM_SAU, 2), "loi": loi}
        if wav and wav.exists():
            c.update(wav=str(wav), giong_lech=DEM_TRUOC)
        ra.append(c)
    return ra


# ---------- dung video ----------
def _font(ds: list[str], co: int):
    from PIL import ImageFont
    for f in ds:
        if Path(f).exists():
            return ImageFont.truetype(f, co)
    raise OSError("khong tim thay font co dau tieng Viet (Arial hoac DejaVu)")


def _xuong_dong(d, chu: str, font, rong: int) -> list[str]:
    dong, ra = "", []
    for tu in chu.split():
        thu = (dong + " " + tu).strip()
        if d.textlength(thu, font=font) <= rong:
            dong = thu
        else:
            ra.append(dong)
            dong = tu
    return ra + ([dong] if dong else [])


def ve_the(k: dict, ra: Path) -> None:
    from PIL import Image, ImageDraw
    im = Image.new("RGB", (W, H), (26, 28, 34))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 12], fill=(214, 40, 40))
    d.text((64, 52), f"CẢNH {k['so']}  ·  THIẾU B-ROLL  ·  {k['dai']:.1f} giây", font=_font(FONT_DAM, 44), fill=(255, 92, 80))
    d.text((64, 124), LY_DO[k["ly_do"]], font=_font(FONT_THUONG, 28), fill=(225, 225, 225))
    nhan = ", ".join(k["nhan"]) if k["nhan"] else "(chưa có nhãn — thêm từ khóa vào từ điển)"
    d.text((64, 172), "Nhãn cần quay: " + nhan, font=_font(FONT_DAM, 30), fill=(255, 205, 80))
    f = _font(FONT_THUONG, 34)
    dong = _xuong_dong(d, "“" + k["loi"] + "”", f, W - 128)
    if len(dong) > 9:
        dong = dong[:8] + [dong[8] + " …"]
    for i, s in enumerate(dong):
        d.text((64, 250 + i * 48), s, font=f, fill=(248, 248, 248))
    im.save(ra)


def ve_nhan_goc(k: dict, ra: Path) -> None:
    from PIL import Image, ImageDraw
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    f = _font(FONT_DAM, 26)
    chu = f"CẢNH {k['so']} · {k['nguon']} · từ {k['tu']:g}s"
    d.rounded_rectangle([24, 24, 48 + d.textlength(chu, font=f), 72], 8, fill=(0, 0, 0, 160))
    d.text((36, 31), chu, font=f, fill=(255, 255, 255, 255))
    im.save(ra)


def lenh_canh(k: dict, tam: Path, ra: Path) -> list[str]:
    dai = k["dai"]
    c = ["ffmpeg", "-v", "error", "-y", "-threads", "2"]
    if k["loai"] == "clip":
        anh = tam / f"n{k['so']:02d}.png"
        ve_nhan_goc(k, anh)
        c += ["-ss", f"{k['tu']:g}", "-i", k["file"], "-loop", "1", "-i", str(anh)]
        v = (f"[0:v]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS},setsar=1,"
             f"tpad=stop_mode=clone:stop_duration={dai:g}[b];[b][1:v]overlay=0:0:shortest=1,format=yuv420p[v]")
    else:
        anh = tam / f"t{k['so']:02d}.png"
        ve_the(k, anh)
        c += ["-loop", "1", "-i", str(anh), "-f", "lavfi", "-i", "color=c=black:s=16x16:r=1"]
        v = f"[0:v]fps={FPS},setsar=1,format=yuv420p[v]"
    if k.get("wav"):
        ms = int(round(k.get("giong_lech", 0) * 1000))
        c += ["-i", k["wav"]]
        a = f"[2:a]aresample=48000,aformat=channel_layouts=stereo,adelay={ms}:all=1,apad,atrim=0:{dai:g}[a]"
    else:
        c += ["-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo"]
        a = f"[2:a]atrim=0:{dai:g}[a]"
    return c + ["-filter_complex", f"{v};{a}", "-map", "[v]", "-map", "[a]", "-t", f"{dai:g}", "-c:v", "libx264", "-preset", "faster",
                "-crf", "23", "-threads", "2", "-c:a", "aac", "-b:a", "128k", "-ar", "48000", str(ra)]


def dung_nhap(kh: list[dict], ra: Path) -> None:
    """Dung video nhap tu ke hoach (moi canh mot doan, noi bang concat, khong ma hoa lai)."""
    ra.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="broll-nhap-") as t:
        tam = Path(t)
        ds = []
        for k in kh:
            p = tam / f"c{k['so']:03d}.mp4"
            subprocess.run(lenh_canh(k, tam, p), check=True)
            ds.append(p)
        (tam / "ds.txt").write_text("".join(f"file '{p.as_posix()}'\n" for p in ds), encoding="utf-8")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(tam / "ds.txt"), "-c", "copy",
                        "-movflags", "+faststart", str(ra)], check=True)


def _khung_clip(k: dict):
    """Anh giua canh clip (tu + dai/2), da cat 16:9 ve SB_W x SB_ANH."""
    import io

    from PIL import Image
    t = k["tu"] + k["dai"] / 2
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:g}", "-i", k["file"], "-frames:v", "1", "-vf",
                        f"scale={SB_W}:{SB_ANH}:force_original_aspect_ratio=increase,crop={SB_W}:{SB_ANH}", "-f", "image2pipe",
                        "-vcodec", "png", "-"], capture_output=True, check=True)
    return Image.open(io.BytesIO(r.stdout)).convert("RGB")


def hai_dong(d, chu: str, font, rong: int) -> list[str]:
    """Toi da 2 dong vua `rong` px; dai hon thi dong 2 cat bot tu va them ' …' (van vua o)."""
    ds = _xuong_dong(d, chu, font, rong)
    if len(ds) <= 2:
        return ds
    cuoi = ds[1]
    while cuoi and d.textlength(cuoi.rstrip(" ,.") + " …", font=font) > rong:
        cuoi = cuoi.rsplit(" ", 1)[0] if " " in cuoi else cuoi[:-1]
    return [ds[0], cuoi.rstrip(" ,.") + " …"]


def ve_storyboard(kh: list[dict], ra: Path, tieu_de: str = "") -> None:
    """Mot anh luoi de duyet nhanh: moi o mot canh (anh giua clip, hoac o THIEU vach do), duoi la so canh, giay, loi."""
    from PIL import Image, ImageDraw
    hang = -(-len(kh) // SB_COT)
    im = Image.new("RGB", (SB_COT * SB_W, SB_TIEU_DE + hang * SB_H), (18, 19, 23))
    d = ImageDraw.Draw(im)
    n = sum(k["loai"] == "clip" for k in kh)
    d.text((24, 18), f"STORYBOARD B-ROLL{' · ' + tieu_de if tieu_de else ''} · {n}/{len(kh)} cảnh có clip · {sum(k['dai'] for k in kh):.0f} giây",
           font=_font(FONT_DAM, 32), fill=(255, 255, 255))
    f_so, f_loi, f_the = _font(FONT_DAM, 22), _font(FONT_THUONG, 19), _font(FONT_DAM, 30)
    for i, k in enumerate(kh):
        x, y = (i % SB_COT) * SB_W, SB_TIEU_DE + (i // SB_COT) * SB_H
        if k["loai"] == "clip":
            im.paste(_khung_clip(k), (x, y))
        else:
            d.rectangle([x, y, x + SB_W - 1, y + SB_ANH - 1], fill=(40, 30, 32))
            d.rectangle([x, y, x + SB_W - 1, y + 9], fill=(214, 40, 40))
            d.text((x + 20, y + 40), "THIẾU B-ROLL", font=f_the, fill=(255, 92, 80))
            nhan = _xuong_dong(d, "Cần: " + (", ".join(k["nhan"]) or "thêm từ khóa / tự chọn"), f_loi, SB_W - 40)
            for j, s in enumerate(nhan[:3]):
                d.text((x + 20, y + 92 + j * 28), s, font=f_loi, fill=(255, 205, 80))
        d.rectangle([x, y, x + SB_W - 1, y + SB_H - 1], outline=(60, 62, 70))
        nguon = f" · {k['nguon']}" if k["loai"] == "clip" else ""
        d.text((x + 12, y + SB_ANH + 8), f"CẢNH {k['so']} · {k['dai']:.1f}s{nguon}", font=f_so, fill=(255, 255, 255))
        for j, s in enumerate(hai_dong(d, k["loi"], f_loi, SB_W - 24)):
            d.text((x + 12, y + SB_ANH + 38 + j * 24), s, font=f_loi, fill=(200, 200, 205))
    ra.parent.mkdir(parents=True, exist_ok=True)
    im.save(ra)


def ghi_thieu(kh: list[dict], ra: Path) -> int:
    th = [k for k in kh if k["loai"] == "thieu"]
    dong = [f"# Cảnh còn thiếu B-roll ({len(th)}/{len(kh)})", "", "| Cảnh | Giây | Lý do | Nhãn cần quay | Lời |", "|---|---|---|---|---|"]
    for k in th:
        dong.append(f"| {k['so']} | {k['dai']:.1f} | {LY_DO[k['ly_do']]} | {', '.join(k['nhan']) or '—'} | {k['loi']} |")
    ra.write_text("\n".join(dong) + "\n", encoding="utf-8")
    return len(th)


def in_bang(kh: list[dict]) -> None:
    for k in kh:
        if k["loai"] == "clip":
            print(f"{k['so']:>3} {k['dai']:>6.2f}s  {k['nguon']} tu {k['tu']:g}s")
        else:
            print(f"{k['so']:>3} {k['dai']:>6.2f}s  THIEU {k['ly_do']}  nhan: {', '.join(k['nhan']) or '-'}")


def main(argv: list[str] | None = None) -> int:
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--kich-ban", type=Path, required=True)
    ap.add_argument("--clip", type=Path, required=True, help="thu muc clip")
    ap.add_argument("--so-nhan", type=Path, required=True)
    ap.add_argument("--tu-khoa", type=Path, default=TU_KHOA_MAC_DINH)
    ap.add_argument("--giong", type=Path, help="thu muc doan-XX.wav")
    ap.add_argument("--tu-chon", type=Path, help='{"so canh": {"nguon", "tu", "den"}}')
    ap.add_argument("--ra", type=Path, required=True, help="video nhap .mp4")
    ap.add_argument("--xem", action="store_true", help="chay kho: in ke hoach, khong ghi gi")
    ap.add_argument("--chi-storyboard", action="store_true", help="chi ve <ra>.storyboard.png (vai giay), khong dung video")
    a = ap.parse_args(argv)
    try:
        tk = json.loads(a.tu_khoa.read_text(encoding="utf-8"))["nhan"]
        sn = kiem_so_nhan(json.loads(a.so_nhan.read_text(encoding="utf-8")), tk)
        da_co = json.loads(a.tu_chon.read_text(encoding="utf-8")) if a.tu_chon else {}
        canh = doc_canh(a.kich_ban, a.giong)
    except (OSError, ValueError, KeyError) as e:
        print("LOI:", e)
        return 2
    kh = ke_hoach(canh, chon(canh, sn, tk, da_co), da_co, tk, a.clip)
    n_clip = sum(k["loai"] == "clip" for k in kh)
    in_bang(kh)
    print(f"{n_clip}/{len(kh)} canh co clip, {len(kh) - n_clip} THIEU; tong {sum(k['dai'] for k in kh):.1f}s"
          f"{'' if a.giong else ' (chua co giong: do dai uoc tinh theo so tu)'}")
    if a.xem:
        print("SE LAM (chua chay):", a.ra, "+ .storyboard.png + .ke-hoach.json + .thieu.md")
        return 0
    sb = a.ra.with_suffix(".storyboard.png")
    ve_storyboard(kh, sb, a.kich_ban.parent.name)
    print("->", sb)
    if a.chi_storyboard:
        return 0
    dung_nhap(kh, a.ra)
    a.ra.with_suffix(".ke-hoach.json").write_text(json.dumps(kh, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    ghi_thieu(kh, a.ra.with_suffix(".thieu.md"))
    print("->", a.ra)
    return 0


if __name__ == "__main__":
    sys.exit(main())

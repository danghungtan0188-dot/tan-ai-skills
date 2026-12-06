"""Soi mot video mau de hoc phong cach dung: do thong so, nhip cat, do to, lam anh ghep, (tuy chon) nghe loi bang whisper,
roi viet ban nhap phong-cach.md theo 6 yeu to (docs/hoc-phong-cach.md). Chi doc video, khong sua, khong tai gi tu mang.

  python scripts/soi_video_mau.py <video> --ra <thu muc> --xem     # chay kho: in se lam gi
  python scripts/soi_video_mau.py <video> --ra <thu muc>           # thong so + nhip cat + do to + anh ghep + phong-cach.md
  python scripts/soi_video_mau.py <video> --ra <thu muc> --loi     # them whisper (nang: medium int8, 1 luong CPU)
  python scripts/soi_video_mau.py <video> --ra <thu muc> --vung 0.1,0.3,0.8,0.4   # chi do cat trong 1 vung

--vung x,y,rong,cao tinh theo ti le khung (0..1), goc tren trai. Dung cho video dang lai co khung tieu de dung yen
chiem gan het man hinh: do ca khung thi thay doi o o nho bi "pha loang", may dem thieu cat. Xem anh ghep de chon vung.

Anh ghep khong in gio len hinh (drawtext lam ffmpeg sap tren Windows): o thu k (dem tu 0, trai->phai, tren->duoi)
cua to n la giay (n-1)*so_o*2 + k*2 — ghi san trong anh-ghep.txt.
"""
from __future__ import annotations

import argparse
import json
import re
import statistics
import subprocess
import sys
from pathlib import Path

BUOC = 2.0   # giay giua 2 o anh ghep


def thong_so(f: Path) -> dict:
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,width,height,r_frame_rate,sample_rate:format=duration",
                        "-of", "json", str(f)], capture_output=True, text=True, check=True)
    d = json.loads(r.stdout)
    v = next((s for s in d["streams"] if s["codec_type"] == "video"), None)
    if not v:
        raise SystemExit(f"{f}: khong co hinh")
    a, b = (int(x) for x in v["r_frame_rate"].split("/"))
    return {"rong": v["width"], "cao": v["height"], "fps": round(a / b, 3) if b else 0, "dai": round(float(d["format"]["duration"]), 2),
            "co_tieng": any(s["codec_type"] == "audio" for s in d["streams"])}


def ti_le(w: int, h: int) -> str:
    for ten, r in (("9:16", 9 / 16), ("16:9", 16 / 9), ("1:1", 1.0), ("4:5", 0.8), ("4:3", 4 / 3)):
        if abs(w / h - r) < 0.03:
            return ten
    return f"{w}:{h}"


def doc_vung(s: str) -> tuple[float, float, float, float]:
    """'x,y,rong,cao' theo ti le khung (0..1) -> tuple; sai thi ValueError."""
    p = s.split(",")
    if len(p) != 4:
        raise ValueError(f"--vung can 4 so x,y,rong,cao: {s!r}")
    x, y, w, h = (float(v) for v in p)
    if x < 0 or y < 0 or w <= 0 or h <= 0 or x + w > 1 + 1e-9 or y + h > 1 + 1e-9:
        raise ValueError(f"--vung phai nam trong khung (0..1): {s!r}")
    return x, y, w, h


def diem_cat(f: Path, nguong: float = 0.3, vung: tuple[float, float, float, float] | None = None) -> list[float]:
    """Moc doi canh (giay) bang bo loc scene cua ffmpeg. Nguong 0.3: bat cat cung, bo qua chuyen dong thuong.
    vung: chi so khung trong vung do (cat truoc khi thu nho)."""
    cat = f"crop=trunc(iw*{vung[2]}/2)*2:trunc(ih*{vung[3]}/2)*2:iw*{vung[0]}:ih*{vung[1]}," if vung else ""
    e = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-threads", "2", "-i", str(f), "-an", "-vf",
                        f"{cat}scale=320:-2,select='gt(scene,{nguong})',showinfo", "-f", "null", "-"], capture_output=True, text=True, check=False).stderr
    return [round(float(t), 2) for t in re.findall(r"pts_time:([\d.]+)", e)]


def nhip(cat: list[float], dai: float) -> dict:
    moc = [0.0, *cat, dai]
    canh = [round(b - a, 2) for a, b in zip(moc, moc[1:]) if b - a > 0.04]
    return {"so_canh": len(canh), "tb": round(statistics.mean(canh), 2), "trung_vi": round(statistics.median(canh), 2),
            "ngan_nhat": min(canh), "dai_nhat": max(canh), "canh": canh}


def do_to(f: Path) -> dict:
    e = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-threads", "2", "-i", str(f), "-vn", "-af", "ebur128=peak=true",
                        "-f", "null", "-"], capture_output=True, text=True, check=False).stderr
    tom = e[e.rfind("Summary:"):]
    i, lra = re.search(r"I:\s+(-?[\d.]+) LUFS", tom), re.search(r"LRA:\s+([\d.]+) LU", tom)
    return {"lufs": float(i.group(1)) if i else None, "lra": float(lra.group(1)) if lra else None}


def anh_ghep(f: Path, ts: dict, ra: Path) -> list[Path]:
    doc = ts["cao"] > ts["rong"]
    o, cot, hang = ("216:384", 8, 4) if doc else ("384:216", 6, 6)
    for cu in ra.glob("anh-ghep-*.jpg"):
        cu.unlink()
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-threads", "2", "-i", str(f), "-vf",
                    f"fps=1/{BUOC:g},scale={o}:force_original_aspect_ratio=decrease,pad={o}:(ow-iw)/2:(oh-ih)/2,tile={cot}x{hang}",
                    str(ra / "anh-ghep-%02d.jpg")], check=True)
    to = sorted(ra.glob("anh-ghep-*.jpg"))
    so_o = cot * hang
    dong = [f"{p.name}: o 0 = {(n * so_o) * BUOC:g}s ... o {so_o - 1} = {((n + 1) * so_o - 1) * BUOC:g}s ({cot} cot x {hang} hang, {BUOC:g}s/o)"
            for n, p in enumerate(to)]
    (ra / "anh-ghep.txt").write_text("\n".join(dong) + "\n", encoding="utf-8")
    return to


def nghe(f: Path, ra: Path) -> Path:
    from faster_whisper import WhisperModel
    m = WhisperModel("medium", device="cpu", compute_type="int8", cpu_threads=1)
    seg, info = m.transcribe(str(f), vad_filter=True, beam_size=5)
    p = ra / "loi.txt"
    with p.open("w", encoding="utf-8") as g:
        g.write(f"ngon ngu: {info.language} ({info.language_probability:.2f})\n")
        for s in seg:
            g.write(f"[{s.start:6.1f}-{s.end:6.1f}] {s.text.strip()}\n")
    return p


def viet_phong_cach(f: Path, ts: dict, nh: dict, dt: dict, to: list[Path], co_loi: bool, vung=None) -> str:
    return f"""# Phong cách học từ: {f.name}

Bản nháp do `scripts/soi_video_mau.py` viết. Số đo là thật; các ô `…` điền sau khi xem ảnh ghép{' và đọc `loi.txt`' if co_loi else ''}.
Cách điền: [docs/hoc-phong-cach.md](docs/hoc-phong-cach.md). Chỉ để học — không dùng lại hình, tiếng, nhạc của video mẫu.

| | Số đo |
|---|---|
| Khung | {ts['rong']}×{ts['cao']} ({ti_le(ts['rong'], ts['cao'])}), {ts['fps']:g} hình/giây, dài {ts['dai']:g} s |
| Nhịp cắt | {nh['so_canh']} cảnh; trung bình {nh['tb']:g} s, trung vị {nh['trung_vi']:g} s, ngắn nhất {nh['ngan_nhat']:g} s, dài nhất {nh['dai_nhat']:g} s{f" (chỉ đo trong vùng x,y,rộng,cao = {','.join(f'{v:g}' for v in vung)})" if vung else ''} |
| Độ to | {dt['lufs'] if dt['lufs'] is not None else 'không có tiếng'} LUFS, dải động {dt['lra'] if dt['lra'] is not None else '–'} LU |
| Ảnh ghép | {len(to)} tờ, mỗi ô {BUOC:g} s (`anh-ghep.txt` ghi ô nào là giây nào) |

## 6 yếu tố

| Yếu tố | Thấy gì (kèm mốc giây) | Áp vào kênh thế nào |
|---|---|---|
| 1. Nhịp cắt | … | … |
| 2. Chữ & font | … | Font phải đủ dấu tiếng Việt (`scripts/kiem_font_viet.py`) |
| 3. Màu | … (mã hex) | … |
| 4. Bố cục & hiệu ứng | … | Chữ không che mặt |
| 5. Chuyển cảnh | … | … |
| 6. Âm thanh | giọng, tiếng động, nhạc, độ to đo được ở trên | Chuẩn kênh: −23 LUFS phát sóng, −14 LUFS mạng xã hội |

## Bảng loại cảnh (kiểu cảnh lặp lại — gom mọi lần xuất hiện)

| Loại cảnh | Thiết kế | Chuyển động | Khi nào dùng |
|---|---|---|---|
| … | … | … | … |

## Nhật ký góp ý (V1 → Vn)

| Bản | Người dùng góp ý | Đã sửa | Thành luật/test? |
|---|---|---|---|
| V1 | | | |
"""


def main(argv: list[str] | None = None) -> int:
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("video", type=Path)
    ap.add_argument("--ra", type=Path, required=True, help="thu muc ket qua")
    ap.add_argument("--loi", action="store_true", help="nghe loi bang whisper (nang)")
    ap.add_argument("--nguong", type=float, default=0.3, help="nguong doi canh (0..1), mac dinh 0.3")
    ap.add_argument("--vung", help="chi do cat trong vung x,y,rong,cao theo ti le khung 0..1 (video dang lai)")
    ap.add_argument("--xem", action="store_true", help="chay kho: chi in se lam gi")
    a = ap.parse_args(argv)
    if not a.video.is_file():
        print(f"LOI: khong thay video {a.video}")
        return 2
    try:
        vung = doc_vung(a.vung) if a.vung else None
    except ValueError as loi:
        print(f"LOI: {loi}")
        return 2
    ts = thong_so(a.video)
    if a.xem:
        print(f"SE LAM (chua chay): {a.video.name} {ts['rong']}x{ts['cao']} {ts['dai']}s -> {a.ra}: do nhip cat (nguong {a.nguong}{', vung ' + a.vung if vung else ''}), "
              f"do to, anh ghep {BUOC:g}s/o, phong-cach.md" + (", whisper loi.txt" if a.loi else ""))
        return 0
    a.ra.mkdir(parents=True, exist_ok=True)
    nh = nhip(diem_cat(a.video, a.nguong, vung), ts["dai"])
    dt = do_to(a.video) if ts["co_tieng"] else {"lufs": None, "lra": None}
    to = anh_ghep(a.video, ts, a.ra)
    (a.ra / "so-do.json").write_text(json.dumps({"thong_so": ts, "nhip": nh, "do_to": dt, "vung": list(vung) if vung else None}, ensure_ascii=False, indent=1), encoding="utf-8")
    if a.loi and ts["co_tieng"]:
        print("loi:", nghe(a.video, a.ra))
    md = a.ra / "phong-cach.md"
    if md.exists():
        print(f"giu nguyen {md} (da co, co the da dien tay)")
    else:
        md.write_text(viet_phong_cach(a.video, ts, nh, dt, to, a.loi, vung), encoding="utf-8")
    print(f"{ts['rong']}x{ts['cao']} {ti_le(ts['rong'], ts['cao'])}, {ts['dai']}s | {nh['so_canh']} canh, TB {nh['tb']}s | "
          f"{dt['lufs']} LUFS | {len(to)} to anh ghep -> {a.ra}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

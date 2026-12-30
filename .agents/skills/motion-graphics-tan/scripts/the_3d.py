"""The do hoa 3D: go chu la ra, khong can viet ma. Chay tren may (Chrome, khong can card roi), khong can mang.

    python the_3d.py --ds                                             # 8 canh va moi canh hop noi dung gi
    python the_3d.py sao-vang --chu "Điểm sáng|NÔNG THÔN MỚI|Đường sạch|Nhà đẹp" --anh --ra D:/tam     # 1 anh xem truoc
    python the_3d.py so-lieu --chu "Vụ này|SẢN LƯỢNG|Lúa=12.500 tấn|Dừa=8.300 tấn" --giay 9 --ra D:/tam  # -> the-so-lieu.mov
    python the_3d.py --bang --ra D:/tam                               # anh mau ca 8 canh
    them --xem: chi in viec se lam, khong ghi gi

--chu: chữ tay|CHỮ LỚN|nhãn 1|nhãn 2|nhãn 3 ; nhãn "Vết nứt@3.5" hiện ở giây 3,5; so-lieu: "Tên=giá trị" (tối đa 5).
Khuon Excel goi file nay khi cot The ghi "kiểu|chữ tay|CHỮ LỚN|..." (khuon.py do-hoa), giay = do dai canh.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
import time
from pathlib import Path
from urllib.parse import quote

HTML = Path(__file__).resolve().parents[1] / "assets" / "the-3d" / "the.html"
FPS = 25
KIEU = {  # ten: (hop noi dung gi, so nhan toi da)
    "ba-luc-luong": ("bờ đê bao đất: nhiều đơn vị cùng làm", 3),
    "mat-cat-de": ("mặt cắt đê, vết nứt: giải thích nguyên nhân", 3),
    "vung-que": ("cù lao, nhà, lúa, dừa: lợi ích cho vùng quê", 3),
    "ba-khau": ("3 bục: các bước làm việc", 3),
    "quan-dan": ("hoa sen, nón lá, mũ cối: tình quân dân", 3),
    "so-lieu": ("cột số liệu mọc lên: Tên=giá trị", 5),
    "mua-xuan": ("mai vàng, pháo giấy: Tết, chúc mừng", 3),
    "sao-vang": ("sao vàng lấp lánh, sen: dùng cho mọi nội dung", 3),
}
THAP = 0x00004000 if sys.platform == "win32" else 0


def tach(chu: str) -> dict:
    """'tay|LỚN|nhãn 1|...' -> {tay, to, nhan}."""
    p = [x.strip() for x in chu.split("|")]
    return {"tay": p[0], "to": p[1] if len(p) > 1 else "", "nhan": [x for x in p[2:] if x]}


def kiem_chu(kieu: str, chu: str) -> str | None:
    """Loi tieng Viet, hoac None. Goi truoc khi ve de bao ngay, khong ton thoi gian."""
    if kieu not in KIEU:
        return f"không có thẻ '{kieu}'; chọn {' | '.join(KIEU)}"
    d, toi_da = tach(chu), KIEU[kieu][1]
    if not d["to"]:
        return "thẻ thiếu chữ lớn (ghi: kiểu|chữ tay|CHỮ LỚN|nhãn 1|nhãn 2)"
    if len(d["nhan"]) > toi_da:
        return f"thẻ {kieu} chỉ có chỗ cho {toi_da} nhãn (đang {len(d['nhan'])})"
    if kieu == "so-lieu" and (not d["nhan"] or any("=" not in x for x in d["nhan"])):
        return "thẻ so-lieu cần nhãn dạng Tên=giá trị (Lúa=12.500 tấn)"
    return None


def _three() -> Path:
    for p in Path(__file__).resolve().parents:
        if (p / "vendor/three/three.module.js").exists():
            return p / "vendor/three/three.module.js"
    raise FileNotFoundError("Thiếu vendor/three/three.module.js")


def _trang(b, kieu: str, chu: str | None, giay: float | None, t: float):
    ct = {"canh": kieu, "t": t, "three": _three().as_uri(), **({"dai": giay} if giay else {}), **(tach(chu) if chu else {})}
    tr = b.new_page(viewport={"width": 1920, "height": 1080})
    loi: list[str] = []
    tr.on("pageerror", lambda e: loi.append(str(e)))
    tr.goto(HTML.as_uri() + "#" + quote(json.dumps(ct, ensure_ascii=False)))
    try:
        tr.wait_for_function("document.title=='xong'||window.LOI", timeout=90000)
        loi += [x for x in [tr.evaluate("window.LOI||''")] if x]
    except Exception:  # noqa: BLE001 -- qua gio: bao bang tieng Viet
        loi.append("quá 90 giây")
    if loi:
        raise SystemExit(f"LỖI: thẻ {kieu} không vẽ được: {'; '.join(loi)}")
    tran = tr.evaluate("TRAN")
    if tran:
        raise SystemExit(f"LỖI: thẻ {kieu} chữ quá dài, không vừa khung: {'; '.join(tran)} -> viết ngắn lại")
    return tr


def _chrome(p):
    return p.chromium.launch(channel="chrome", args=["--allow-file-access-from-files", "--enable-unsafe-swiftshader",
                                                     "--use-angle=swiftshader"])


def anh(kieu: str, chu: str | None, giay: float, ra: Path) -> Path:
    from playwright.sync_api import sync_playwright
    ra.mkdir(parents=True, exist_ok=True)
    tep = ra / f"the-{kieu}.jpg"
    with sync_playwright() as p:
        b = _chrome(p)
        _trang(b, kieu, chu, giay, round(giay * .85, 2)).screenshot(path=str(tep), type="jpeg", quality=92)
        b.close()
    return tep


def video(kieu: str, chu: str, giay: float, ra: Path) -> Path:
    from playwright.sync_api import sync_playwright
    ra.mkdir(parents=True, exist_ok=True)
    tep, n, t0 = ra / f"the-{kieu}.mov", round(giay * FPS), time.time()
    tam = tep.with_suffix(".tam.mov")
    with sync_playwright() as p:
        b = _chrome(p)
        tr = _trang(b, kieu, chu, giay, 0)
        f = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "image2pipe", "-c:v", "mjpeg", "-framerate", str(FPS), "-i", "-",
                              "-c:v", "libx264", "-preset", "veryfast", "-crf", "14", "-pix_fmt", "yuv420p", "-colorspace", "bt709",
                              "-color_primaries", "bt709", "-color_trc", "bt709", "-vf", "scale=out_color_matrix=bt709:out_range=tv",
                              "-threads", "2", str(tam)], stdin=subprocess.PIPE, creationflags=THAP)
        for i in range(n):
            tr.evaluate("x=>ve(x)", i / FPS)
            f.stdin.write(tr.screenshot(type="jpeg", quality=95))
            if i and i % 50 == 0:
                print(f"  thẻ {kieu}: {i}/{n} khung", flush=True)
        f.stdin.close()
        if f.wait():
            raise SystemExit(f"LỖI: ffmpeg không ghi được {tep.name}")
        b.close()
    tam.replace(tep)
    print(f"{tep} · {n} khung · {time.time() - t0:.0f} s")
    return tep


def bang(ra: Path) -> Path:
    from PIL import Image
    from playwright.sync_api import sync_playwright
    ra.mkdir(parents=True, exist_ok=True)
    tam, to = ra / "_the.jpg", Image.new("RGB", (4 * 480, 2 * 270), "white")
    with sync_playwright() as p:
        b = _chrome(p)
        for i, k in enumerate(KIEU):
            tr = _trang(b, k, None, None, {"vung-que": 14, "mua-xuan": 6.6}.get(k, 9.6))
            tr.screenshot(path=str(tam), type="jpeg", quality=92)
            tr.close()
            im = Image.open(tam)
            im.resize((960, 540), Image.LANCZOS).save(ra / f"{k}.jpg", quality=86)
            to.paste(im.resize((480, 270), Image.LANCZOS), (i % 4 * 480, i // 4 * 270))
        b.close()
    tam.unlink(missing_ok=True)
    to.save(ra / "bang.jpg", quality=90)
    return ra / "bang.jpg"


def main(argv: list[str] | None = None) -> int:
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("kieu", nargs="?")
    ap.add_argument("--chu", default="")
    ap.add_argument("--giay", type=float, default=8.0)
    ap.add_argument("--ra", type=Path, default=Path("the-3d"))
    ap.add_argument("--anh", action="store_true", help="chỉ xuất 1 ảnh xem trước")
    ap.add_argument("--bang", action="store_true", help="ảnh mẫu cả 8 cảnh")
    ap.add_argument("--ds", action="store_true", help="liệt kê các cảnh")
    ap.add_argument("--xem", action="store_true", help="chạy khô")
    a = ap.parse_args(argv)
    if a.ds:
        for k, (hop, n) in KIEU.items():
            print(f"{k:<14} {hop} (tối đa {n} nhãn)")
        return 0
    if not a.bang:
        loi = kiem_chu(a.kieu or "", a.chu)
        if loi:
            print("LỖI:", loi)
            return 1
    if a.xem:
        print(f"Sẽ vẽ {'bảng 8 cảnh' if a.bang else a.kieu + (' 1 ảnh' if a.anh else f' {a.giay:g} s, {round(a.giay * FPS)} khung')} -> {a.ra}")
        return 0
    print(bang(a.ra) if a.bang else anh(a.kieu, a.chu, a.giay, a.ra) if a.anh else video(a.kieu, a.chu, a.giay, a.ra))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

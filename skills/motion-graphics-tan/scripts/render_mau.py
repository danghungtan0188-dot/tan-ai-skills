"""Render mot the mau phong cach (assets/mau/<ten>/index.html) de XEM: check -> render -> anh 4 khung.

Chi render TREN MAY (`hyperframes render`), khong bao gio `cloud render` (dich vu tra phi HeyGen).

    python render_mau.py swiss                 # -> <ra>/swiss.mp4 + <ra>/swiss.soi.png
    python render_mau.py swiss --ra D:/tam
    python render_mau.py swiss --trong-suot    # -> swiss.webm nen trong suot, de dua vao ghep_lop.py cua video-marketing
    python render_mau.py dai-intro-san-khau --bien ten="ATT NEWS" --kem D:/logo.png --bien logo=assets/kem/logo.png
                                               # doi chu/anh: --kem chep anh vao du an (assets/kem/<ten file>)
    python render_mau.py dai-logo-lap-manh --nhan-dien          # nap logo/mau/chu tu assets/nhan-dien.json
    python render_mau.py dai-logo-ve-net --nhan-dien D:/don-vi-khac.json --bien ten="TÊN KHÁC"
    python render_mau.py dai-ruy-bang-vang --nen D:/canh-that.mp4   # dat the len canh that cua kenh (anh hoac video)

Moi lan render tu xuat them <ten>.bang.jpg: 12 khung deu nhau (4x3) de soi nhip ma khong mo video.

Exit 0 = check ok + render dung thoi luong; 1 = co loi (in ra).
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HYPERFRAMES = "hyperframes@0.8.226"
MAU = Path(__file__).resolve().parents[1] / "assets" / "mau"
FONT = MAU.parent / "fonts"  # font co bo chu tieng Viet, xem SKILL.md
KY_THUAT = MAU.parent / "ky-thuat"  # the ky thuat hoc tu 86 video (references/ky-thuat.md)


def tim_the(ten: str) -> Path:
    """Tim the theo ten: phong cach (assets/mau/) truoc, roi ky thuat (assets/ky-thuat/)."""
    for goc in (MAU, KY_THUAT):
        if (goc / ten / "index.html").is_file():
            return goc / ten / "index.html"
    raise SystemExit(f"khong co the '{ten}' trong assets/mau/ hay assets/ky-thuat/")
CAU_HINH = {"$schema": "https://hyperframes.heygen.com/schema/hyperframes.json",
            "registry": "https://raw.githubusercontent.com/heygen-com/hyperframes/main/registry",
            "paths": {"blocks": "compositions", "components": "compositions/components", "assets": "assets"}}


def thoi_luong_goc(html: str) -> float:
    m = re.search(r'data-composition-id="main"[^>]*data-duration="([\d.]+)"', html)
    if not m:
        raise SystemExit("index.html thieu root data-composition-id=\"main\" co data-duration")
    return float(m.group(1))


def bo_nen(html: str) -> str:
    """Doi nen xam xem thu (--nen) thanh trong suot."""
    if "--nen: #8a8f96" not in html:
        raise SystemExit("index.html thieu '--nen: #8a8f96' nen khong xuat trong suot duoc")
    return html.replace("--nen: #8a8f96", "--nen: transparent", 1)


def doc_bien(cap: list[str]) -> dict:
    """['ten=ATT NEWS', 'logo=assets/kem/logo.png'] -> {'ten': 'ATT NEWS', ...}."""
    ket = {}
    for c in cap:
        if "=" not in c:
            raise SystemExit(f"--bien can dang ID=GIA_TRI, nhan: {c}")
        k, v = c.split("=", 1)
        ket[k.strip()] = v
    return ket


NHAN_DIEN = MAU.parent / "nhan-dien.json"  # bo nhan dien dung chung (logo, mau, ten, khau hieu)


def nap_nhan_dien(tep: Path, html: str) -> tuple[dict, list[Path]]:
    """Lay cac khoa cua file nhan dien trung ID bien cua the. Tra (bien, anh can chep vao du an).

    logo la duong dan anh -> chep vao assets/kem/ va doi gia tri thanh duong dan trong du an; null -> bo qua."""
    m = re.search(r"data-composition-variables='(.*?)'", html, re.S)
    co = {b["id"] for b in json.loads(m.group(1).replace("&#39;", "'"))} if m else set()
    du_lieu = json.loads(tep.read_text(encoding="utf-8"))
    bien, anh = {}, []
    for k, v in du_lieu.items():
        if k.startswith("_") or k not in co or v in (None, ""):
            continue
        if k == "logo":
            duong = Path(v) if Path(v).is_absolute() else tep.parent / v
            if not duong.is_file():
                raise SystemExit(f"nhan dien: khong thay logo {duong}")
            anh.append(duong)
            v = f"assets/kem/{duong.name}"
        bien[k] = v
    return bien, anh


# Loc SVG khong ve khi render (headless Chrome cua HyperFrames). Loi that 25/12/2026: feMorphology tren anh
# logo (dai-logo-ve-net) -> vien sang bien mat trong ban render du xem truoc van thay. Dung CSS drop-shadow thay.
LOC_KHONG_VE = {"feMorphology": "feMorphology tren anh khong ve khi render (25/12/2026) -> dung CSS "
                                "filter: brightness(0) drop-shadow(...) + mix-blend-mode: screen nhu dai-logo-ve-net"}


def loi_loc_svg(html: str) -> list[str]:
    """Chan loc SVG da biet khong ve khi render, TRUOC khi ton thoi gian render. Chi bat the that, bo qua chu thich."""
    return [ly_do for ten, ly_do in LOC_KHONG_VE.items() if re.search(rf"<{ten}\b", html)]


def la_khung_ngang(html: str) -> bool:
    """The 1920x1080 (do hoa dai, data-resolution="landscape") thay vi 1080x1920."""
    return 'data-resolution="landscape"' in html


def lenh_soi(mp4: Path, ra: Path, fps: int, giay: float, ngang: bool = False) -> list[str]:
    """4 khung o 10%, 30%, 60%, 93% thoi luong, ghep ngang."""
    n = [round(fps * giay * k) for k in (0.1, 0.3, 0.6, 0.93)]
    chon = "+".join(f"eq(n\\,{i})" for i in n)
    return ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(mp4), "-vf",
            f"select='{chon}',scale={'480:270' if ngang else '270:480'},tile=4x1", "-frames:v", "1", "-fps_mode", "vfr", str(ra)]


def lenh_bang(mp4: Path, ra: Path, giay: float, ngang: bool = False, fps: int = 30) -> list[str]:
    """Bang 12 khung deu nhau (4x3) tu 4% den 96% thoi luong: soi nhip vao/giu/ra ma khong can mo video."""
    n = [round(fps * giay * (0.04 + 0.92 * k / 11)) for k in range(12)]
    chon = "+".join(f"eq(n\\,{i})" for i in n)
    return ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(mp4), "-vf",
            f"select='{chon}',scale={'480:270' if ngang else '270:480'},tile=4x3:padding=6:color=white",
            "-frames:v", "1", "-fps_mode", "vfr", "-q:v", "3", str(ra)]


DUOI_ANH = {".jpg", ".jpeg", ".png", ".webp", ".bmp"}


def lenh_nen(webm: Path, nen: Path, ra: Path, giay: float, ngang: bool = False) -> list[str]:
    """Dat the nen trong suot (.webm VP9 alpha) len canh that cua kenh (anh hoac video) -> mp4 de soi nhu that."""
    khung = "1920:1080" if ngang else "1080:1920"
    vao_nen = ["-loop", "1", "-i", str(nen)] if nen.suffix.lower() in DUOI_ANH else ["-stream_loop", "-1", "-i", str(nen)]
    return ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", *vao_nen, "-c:v", "libvpx-vp9", "-i", str(webm),
            "-filter_complex", f"[0:v]scale={khung}:force_original_aspect_ratio=increase,crop={khung},setsar=1[n];"
            f"[n][1:v]overlay=0:0:shortest=1,format=yuv420p[v]",
            "-map", "[v]", "-an", "-t", f"{giay:.2f}", "-r", "30", "-c:v", "libx264", "-crf", "20", str(ra)]


def _npx(*a: str, cwd: Path) -> subprocess.CompletedProcess:
    return subprocess.run(["npx", "-y", HYPERFRAMES, *a], cwd=cwd, capture_output=True, text=True,
                          encoding="utf-8", errors="replace", shell=sys.platform == "win32")


def main() -> int:
    for _s in (sys.stdout, sys.stderr):
        try:
            _s.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("ten", help="ten thu muc trong assets/mau/ hoac assets/ky-thuat/")
    ap.add_argument("--ra", type=Path, default=Path(tempfile.gettempdir()) / "motion-graphics-tan")
    ap.add_argument("--trong-suot", action="store_true", help="xuat .webm VP9 alpha thay vi .mp4 nen xam")
    ap.add_argument("--bien", action="append", default=[], metavar="ID=GIA_TRI",
                    help="doi bien cua the (chu, duong dan anh), lap lai duoc")
    ap.add_argument("--kem", action="append", default=[], type=Path, metavar="ANH",
                    help="chep anh vao du an thanh assets/kem/<ten file>, de dung trong --bien")
    ap.add_argument("--nhan-dien", nargs="?", const=NHAN_DIEN, type=Path, metavar="JSON",
                    help="nap logo/mau/chu dung chung (mac dinh assets/nhan-dien.json); --bien viet de len")
    ap.add_argument("--nen", type=Path, metavar="ANH_HOAC_VIDEO",
                    help="dat the len canh that cua kenh (tu render nen trong suot roi ghep) -> <ten>.nen.mp4")
    a = ap.parse_args()
    bien = doc_bien(a.bien)
    nguon = tim_the(a.ten)
    html = nguon.read_text(encoding="utf-8")
    if loc := loi_loc_svg(html):
        for x in loc:
            print("  LOI loc SVG:", x)
        return 1
    if a.nen:
        if not a.nen.is_file():
            raise SystemExit(f"khong thay canh nen: {a.nen}")
        a.trong_suot = True  # ghep len canh that can kenh alpha
    if a.nhan_dien:
        nd, anh_nd = nap_nhan_dien(a.nhan_dien, html)
        bien = {**nd, **bien}
        a.kem += anh_nd
        print("nhan dien:", ", ".join(f"{k}={v}" for k, v in nd.items()) or "khong khoa nao trung bien cua the")
    for anh in a.kem:
        if not anh.is_file():
            raise SystemExit(f"khong thay anh: {anh}")
    giay = thoi_luong_goc(html)
    if a.trong_suot:
        html = bo_nen(html)
    a.ra.mkdir(parents=True, exist_ok=True)
    # Windows: tien trinh render (Chrome) con giu file vai giay -> don thu muc tam khong duoc thi bo qua
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tam:
        du_an = Path(tam).resolve()
        (du_an / "index.html").write_text(html, encoding="utf-8")
        shutil.copytree(FONT, du_an / "assets" / "fonts", ignore=shutil.ignore_patterns("*.json"))
        (du_an / "hyperframes.json").write_text(json.dumps(CAU_HINH), encoding="utf-8")
        for anh in a.kem:
            (du_an / "assets" / "kem").mkdir(parents=True, exist_ok=True)
            shutil.copy2(anh, du_an / "assets" / "kem" / anh.name)
        kiem = _npx("check", "--json", cwd=du_an)
        try:
            ket = json.loads(kiem.stdout)
        except ValueError:
            print(kiem.stdout[-800:], kiem.stderr[-800:])
            return 1
        # Doc MOI muc cua check (lint, layout, contrast, craft...): tung bo sot contrast nen render ra the loi.
        phat_hien = [f for v in ket.values() if isinstance(v, dict) for f in v.get("findings", [])]
        loi = [f for f in phat_hien if f.get("severity") == "error"]
        canh_bao = sorted({f["code"] for f in phat_hien if f.get("severity") == "warning"})
        print(f"check: {'ok' if ket.get('ok') else 'LOI'}; loi {len(loi)}; canh bao {canh_bao or 'khong'}")
        for f in loi:
            print("  LOI", f.get("code"), f.get("message"), "| Fix:", f.get("fixHint"))
        if loi or not ket.get("ok"):
            return 1
        mp4 = a.ra / f"{a.ten}.{'webm' if a.trong_suot else 'mp4'}"
        dinh_dang = ["--format", "webm"] if a.trong_suot else []
        doi = ["--variables", json.dumps(bien, ensure_ascii=False)] if bien else []
        r = _npx("render", "--quality", "draft", *dinh_dang, *doi, "-o", str(mp4), cwd=du_an)
        if r.returncode or not mp4.exists():
            print(r.stdout[-1200:], r.stderr[-1200:])
            return 1
    dai = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                str(mp4)], capture_output=True, text=True).stdout.strip() or 0)
    ngang = la_khung_ngang(html)
    if a.nen:
        ghep = a.ra / f"{a.ten}.nen.mp4"
        subprocess.run(lenh_nen(mp4, a.nen, ghep, giay, ngang), check=True)
        print(f"tren canh that: {ghep}")
        mp4 = ghep  # soi + bang lay tu ban da ghep: thay dung mau, do tuong phan tren hinh that
    soi = a.ra / f"{a.ten}.soi.png"
    bang = a.ra / f"{a.ten}.bang.jpg"
    subprocess.run(lenh_bang(mp4, bang, giay, ngang), check=True)
    subprocess.run(lenh_soi(mp4, soi, 30, giay, ngang), check=True)
    # Anh cat sat the o do phan giai goc de soi chu: anh thu nho khong lo loi sai font.
    chu = a.ra / f"{a.ten}.chu.png"
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-ss", f"{giay * 0.6:.2f}", "-i", str(mp4),
                    "-frames:v", "1", "-vf", "crop=1100:620:410:230" if ngang else "crop=800:1000:140:170", str(chu)], check=True)
    dung = abs(dai - giay) < 0.1
    print(f"render: {mp4} ({dai:.2f}s / mong {giay}s {'DUNG' if dung else 'LECH'}); anh 4 khung: {soi}; "
          f"bang 12 khung: {bang}; soi chu: {chu}")
    return 0 if dung else 1


if __name__ == "__main__":
    raise SystemExit(main())

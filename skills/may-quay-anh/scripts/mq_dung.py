#!/usr/bin/env python3
"""May quay 2.5D cho anh tinh (kieu Higgsfield, mien phi, chay tren may): tach lop theo do sau roi dung chuyen dong may quay.

  python mq_dung.py anh.jpg --kieu day-vao --xem              # chay thu: in se lam gi, khong ghi
  python mq_dung.py anh.jpg --kieu crash-zoom --giay 4         # ra <anh>-crash-zoom.mp4 canh anh
  python mq_dung.py anh.jpg --kieu bay-vong --fx bui,nang --khung 9:16 --ra D:/xuat

Kieu: day-vao, keo-lui, crash-zoom, truot-ngang, bay-vong, nang-ha, flycam, rung-tay.
Hieu ung (--fx, cach bang dau phay): bui, nang, suong, hat-sang.
Tach lop chay trong Docker (att-depth:1, tu build lan dau) de Smart App Control khong chan; ket qua tach duoc giu lai
(<anh>.mq/lop/) nen doi kieu may quay khong phai tach lai. Render HyperFrames 1 trinh duyet, khong GPU, 25 hinh/giay.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import shutil
import subprocess
import sys
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1]
HYPERFRAMES = "hyperframes@0.8.226"
IMAGE = "att-depth:1"
FPS = 25
KHUNG = {"16:9": (1920, 1080), "9:16": (1080, 1920), "1:1": (1080, 1080)}
SAU = (0.25, 0.6, 1.0)  # he so di chuyen nen / giua / truoc: lop gan truot nhieu hon -> chieu sau

# Moi kieu: diem dau -> diem cuoi cua "may quay" (s = phong, x/y = px o khung 1920, r = do xoay), duong cong, he so lop rieng.
KIEU: dict[str, dict] = {
    "day-vao":     {"ten": "Dolly in — tiến chậm vào chủ thể", "tu": {"s": 1.0, "x": 0, "y": 0, "r": 0}, "toi": {"s": 1.2, "x": 0, "y": -10, "r": 0}, "ease": "sine.inOut"},
    "keo-lui":     {"ten": "Pull out — lùi ra lộ toàn cảnh", "tu": {"s": 1.24, "x": 0, "y": -12, "r": 0}, "toi": {"s": 1.0, "x": 0, "y": 0, "r": 0}, "ease": "sine.inOut"},
    "crash-zoom":  {"ten": "Crash zoom — lao nhanh vào, mờ chuyển động", "tu": {"s": 1.0, "x": 0, "y": 0, "r": 0}, "toi": {"s": 1.55, "x": 0, "y": -20, "r": 0},
                    "ease": "power4.in", "cham": 0.55, "mo": True},
    "truot-ngang": {"ten": "Truck — trượt ngang, lớp trước lệch lớp sau", "tu": {"s": 1.08, "x": 90, "y": 0, "r": 0}, "toi": {"s": 1.08, "x": -90, "y": 0, "r": 0}, "ease": "sine.inOut"},
    "bay-vong":    {"ten": "Orbit — bay vòng quanh chủ thể", "tu": {"s": 1.1, "x": 110, "y": 0, "r": -1.5}, "toi": {"s": 1.16, "x": -110, "y": 0, "r": 1.5},
                    "ease": "sine.inOut", "sau": (-0.45, 0.15, 1.0)},
    "nang-ha":     {"ten": "Crane — máy nâng lên", "tu": {"s": 1.08, "x": 0, "y": 80, "r": 0}, "toi": {"s": 1.1, "x": 0, "y": -80, "r": 0}, "ease": "sine.inOut"},
    "flycam":      {"ten": "Flycam — tiến và nâng cùng lúc", "tu": {"s": 1.0, "x": -20, "y": 70, "r": 0}, "toi": {"s": 1.22, "x": 20, "y": -50, "r": 0}, "ease": "power1.inOut"},
    "rung-tay":    {"ten": "Handheld — rung nhẹ như cầm tay", "tu": {"s": 1.06, "x": 0, "y": 0, "r": 0}, "toi": {"s": 1.12, "x": 0, "y": 0, "r": 0},
                    "ease": "none", "rung": True},
}
FX = ("bui", "nang", "suong", "hat-sang")


def tao_html(kieu: str, khung: str, giay: float, fx: list[str], nhan: str = "") -> str:
    """Sinh index.html HyperFrames (3 lop assets/lop-*.png). Thuan Python de test; khong ngau nhien (so gia ngau nhien co dinh)."""
    k = KIEU[kieu]
    w, h = KHUNG[khung]
    sau = k.get("sau", SAU)
    tl = []
    for i, he in enumerate(sau):
        def gt(p, he=he):
            s = 1 + (p["s"] - 1) * (0.55 + 0.45 * abs(he))
            return {"scale": round(s, 4), "x": round(p["x"] * he * w / 1920, 1), "y": round(p["y"] * he * h / 1080, 1), "rotation": round(p["r"] * he, 3)}
        a, b = gt(k["tu"]), gt(k["toi"])
        if k.get("cham"):  # crash zoom: troi cham phan dau roi lao nhanh
            giua = {kk: (a[kk] + (b[kk] - a[kk]) * 0.08) for kk in a}
            tl.append(f'tl.fromTo("#l{i}", {json.dumps(a)}, {{...{json.dumps(giua)}, duration: {giay * k["cham"]:.3f}, ease: "sine.inOut"}}, 0)'
                      f'.to("#l{i}", {{...{json.dumps(b)}, duration: 0.38, ease: "{k["ease"]}"}}, {giay * k["cham"]:.3f})')
        elif k.get("rung"):  # handheld: rung tat dinh bang tong 3 song sin, cap 6 khung/giay
            buoc = max(4, int(giay * 6))
            kf = []
            for j in range(buoc + 1):
                t = j / buoc
                rx = (4.0 * math.sin(t * 17.3) + 2.2 * math.sin(t * 31.7 + 1.3)) * he
                ry = (3.2 * math.sin(t * 13.1 + 0.7) + 1.6 * math.sin(t * 29.9)) * he
                kf.append({"scale": round(a["scale"] + (b["scale"] - a["scale"]) * t, 4), "x": round(rx, 2), "y": round(ry, 2),
                           "rotation": round(0.25 * math.sin(t * 11.0) * he, 3)})
            tl.append(f'tl.set("#l{i}", {json.dumps(kf[0])}, 0)')
            for j in range(1, buoc + 1):
                tl.append(f'tl.to("#l{i}", {{...{json.dumps(kf[j])}, duration: {giay / buoc:.4f}, ease: "sine.inOut"}}, {giay * (j - 1) / buoc:.4f})')
        else:
            tl.append(f'tl.fromTo("#l{i}", {json.dumps(a)}, {{...{json.dumps(b)}, duration: {giay:.3f}, ease: "{k["ease"]}"}}, 0)')
    if k.get("mo"):
        c = giay * k["cham"]
        tl.append(f'tl.fromTo("#mo", {{opacity: 0}}, {{opacity: 1, duration: 0.3, ease: "power2.in"}}, {c:.3f}).to("#mo", {{opacity: 0, duration: 0.45, ease: "power2.out"}}, {c + 0.32:.3f})')
        tl.append(f'tl.fromTo("#chop", {{opacity: 0}}, {{opacity: 0.55, duration: 0.06}}, {c + 0.36:.3f}).to("#chop", {{opacity: 0, duration: 0.35}}, {c + 0.42:.3f})')
    fx_html, fx_js = [], []
    if "bui" in fx:  # 46 hat bui troi len, vi tri tu day so co dinh
        hat, hs = [], 9
        for j in range(46):
            hs = (hs * 16807) % 2147483647
            x = hs % w
            hs = (hs * 16807) % 2147483647
            y = hs % h
            hs = (hs * 16807) % 2147483647
            r = 1.5 + (hs % 30) / 10
            hat.append(f'<i class="bui" style="left:{x}px;top:{y}px;width:{r * 2:.1f}px;height:{r * 2:.1f}px"></i>')
            fx_js.append(f'tl.fromTo($$(".bui")[{j}], {{y: 0, opacity: 0}}, {{y: -{40 + hs % 120}, x: {(hs % 60) - 30}, opacity: 0.9, duration: {giay:.3f}, ease: "none"}}, 0)')
        fx_html.append("".join(hat))
    if "nang" in fx:
        fx_html.append('<div id="nang"></div>')
        fx_js.append(f'tl.fromTo("#nang", {{rotation: -8, opacity: 0.35}}, {{rotation: 6, opacity: 0.6, duration: {giay:.3f}, ease: "sine.inOut"}}, 0)')
    if "suong" in fx:
        fx_html.append('<div id="suong1" class="suong"></div><div id="suong2" class="suong"></div>')
        fx_js.append(f'tl.fromTo("#suong1", {{x: -160}}, {{x: 120, duration: {giay:.3f}, ease: "none"}}, 0).fromTo("#suong2", {{x: 140}}, {{x: -100, duration: {giay:.3f}, ease: "none"}}, 0)')
    if "hat-sang" in fx:
        bong, hs = [], 21
        for j in range(14):
            hs = (hs * 16807) % 2147483647
            x = hs % w
            hs = (hs * 16807) % 2147483647
            y = hs % h
            d = 30 + hs % 90
            bong.append(f'<i class="bong" style="left:{x}px;top:{y}px;width:{d}px;height:{d}px"></i>')
            fx_js.append(f'tl.fromTo($$(".bong")[{j}], {{opacity: 0, scale: 0.6}}, {{opacity: {0.25 + (hs % 40) / 100:.2f}, scale: 1, x: {(hs % 80) - 40}, duration: {giay:.3f}, ease: "sine.inOut"}}, 0)')
        fx_html.append("".join(bong))
    nhan_html = f'<div id="nhan">{nhan}</div>' if nhan else ""
    return f"""<!doctype html>
<html lang="vi" data-resolution="{'portrait' if h > w else 'landscape'}">
<head><meta charset="UTF-8" /><meta name="viewport" content="width={w}, height={h}" />
<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
<style>
* {{ margin: 0; padding: 0; box-sizing: border-box; }}
html, body {{ width: {w}px; height: {h}px; overflow: hidden; background: #000; }}
#root {{ position: relative; width: 100%; height: 100%; overflow: hidden; }}
.lop {{ position: absolute; left: -6%; top: -6%; width: 112%; height: 112%; object-fit: cover; transform-origin: 50% 50%; }}
#mo {{ position: absolute; inset: 0; opacity: 0; backdrop-filter: blur(14px); -webkit-backdrop-filter: blur(14px); }}
#chop {{ position: absolute; inset: 0; background: #fff; opacity: 0; }}
#toi {{ position: absolute; inset: 0; pointer-events: none; background: radial-gradient(ellipse at 50% 45%, rgba(0,0,0,0) 55%, rgba(0,0,0,.42) 100%); }}
.bui {{ position: absolute; border-radius: 50%; background: rgba(255,244,214,.85); box-shadow: 0 0 8px rgba(255,236,190,.8); opacity: 0; }}
#nang {{ position: absolute; left: -30%; top: -60%; width: 160%; height: 160%; transform-origin: 20% 10%; mix-blend-mode: screen;
  background: repeating-conic-gradient(from 200deg at 20% 10%, rgba(255,226,160,.0) 0deg, rgba(255,226,160,.22) 3deg, rgba(255,226,160,0) 7deg, rgba(255,226,160,0) 14deg); filter: blur(6px); }}
.suong {{ position: absolute; left: -20%; width: 140%; height: 45%; filter: blur(40px); background: linear-gradient(90deg, rgba(235,240,245,0), rgba(235,240,245,.38), rgba(235,240,245,0)); }}
#suong1 {{ top: 55%; }} #suong2 {{ top: 70%; opacity: .7; }}
.bong {{ position: absolute; border-radius: 50%; background: radial-gradient(circle, rgba(255,236,180,.8), rgba(255,236,180,0) 70%); mix-blend-mode: screen; opacity: 0; }}
#nhan {{ position: absolute; left: 40px; top: 36px; padding: 12px 22px; border-radius: 12px; background: rgba(0,0,0,.72); color: #fff; font: 700 34px/1.2 Arial, sans-serif; }}
</style></head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{giay:g}" data-width="{w}" data-height="{h}">
 <div id="canh" class="clip" data-start="0" data-duration="{giay:g}" data-track-index="1" data-layout-allow-overlap data-layout-allow-occlusion style="position:absolute;inset:0">
  <img id="l0" class="lop" src="assets/lop-0-nen.png" alt="" />
  <img id="l1" class="lop" src="assets/lop-1-giua.png" alt="" />
  <img id="l2" class="lop" src="assets/lop-2-truoc.png" alt="" />
  {"".join(fx_html)}
  <div id="mo"></div><div id="chop"></div><div id="toi"></div>{nhan_html}
 </div>
</div>
<script>
const tl = gsap.timeline({{ paused: true }});
const $$ = (s) => Array.from(document.querySelectorAll(s));
// {k["ten"]}
{chr(10).join(tl)}
{chr(10).join(fx_js)}
window.__timelines["main"] = tl;
tl.seek(0);
</script>
</body></html>
"""


def chay(cmd: list[str], **kw) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", **kw)


def tach(anh: Path, thu_muc: Path, xem: bool) -> Path:
    """Tach 3 lop trong Docker (giu ket qua; da co thi dung lai)."""
    lop = thu_muc / "lop"
    if (lop / "lop-2-truoc.png").is_file():
        print("da co lop tach, dung lai:", lop)
        return lop
    if xem:
        print(f"[se chay] docker run {IMAGE} python /skill/scripts/tach_lop.py /vao/{anh.name} /ra  -> {lop}")
        return lop
    if chay(["docker", "image", "inspect", IMAGE]).returncode:
        print("build Docker image lan dau:", IMAGE)
        subprocess.run(["docker", "build", "-q", "-t", IMAGE, str(SKILL / "docker")], check=True)
    lop.mkdir(parents=True, exist_ok=True)
    hf = Path.home() / ".cache" / "huggingface"
    hf.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ, MSYS_NO_PATHCONV="1")
    r = chay(["docker", "run", "--rm", "--cpus", "2", "-v", f"{SKILL}:/skill:ro", "-v", f"{anh.parent.resolve()}:/vao:ro",
              "-v", f"{lop.resolve()}:/ra", "-v", f"{hf}:/root/.cache/huggingface", IMAGE,
              "python", "/skill/scripts/tach_lop.py", f"/vao/{anh.name}", "/ra"], env=env)
    if r.returncode or not (lop / "lop-2-truoc.png").is_file():
        raise SystemExit(f"tach lop loi:\n{r.stdout[-1500:]}\n{r.stderr[-1500:]}")
    print(r.stdout.strip().splitlines()[-1])
    return lop


def du_an(lop: Path, noi: Path, kieu: str, khung: str, giay: float, fx: list[str], nhan: str = "") -> Path:
    (noi / "assets").mkdir(parents=True, exist_ok=True)
    for f in ("lop-0-nen.png", "lop-1-giua.png", "lop-2-truoc.png"):
        shutil.copy2(lop / f, noi / "assets" / f)
    (noi / "index.html").write_text(tao_html(kieu, khung, giay, fx, nhan), encoding="utf-8")
    (noi / "hyperframes.json").write_text(json.dumps({"paths": {"assets": "assets"}}), encoding="utf-8")
    return noi


def npx(*a: str, cwd: Path) -> subprocess.CompletedProcess:
    return subprocess.run(["npx", "-y", HYPERFRAMES, *a], cwd=cwd, capture_output=True, text=True, encoding="utf-8",
                          errors="replace", shell=sys.platform == "win32")


def main() -> int:
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("anh", type=Path)
    ap.add_argument("--kieu", default="day-vao", choices=list(KIEU))
    ap.add_argument("--giay", type=float, default=5.0)
    ap.add_argument("--khung", default="16:9", choices=list(KHUNG))
    ap.add_argument("--fx", default="", help="hieu ung, cach bang dau phay: " + ", ".join(FX))
    ap.add_argument("--ra", type=Path, help="thu muc ra (mac dinh: canh anh)")
    ap.add_argument("--xem", action="store_true", help="chay thu: in se lam gi, khong ghi file")
    a = ap.parse_args()
    if not a.anh.is_file():
        ap.error(f"khong thay anh {a.anh}")
    fx = [f.strip() for f in a.fx.split(",") if f.strip()]
    sai = [f for f in fx if f not in FX]
    if sai:
        ap.error(f"hieu ung khong co: {sai}")
    if not 2 <= a.giay <= 15:
        ap.error("--giay trong khoang 2-15")
    goc = a.anh.parent / f"{a.anh.stem}.mq"
    ra = (a.ra or a.anh.parent) / f"{a.anh.stem}-{a.kieu}{'-' + a.khung.replace(':', 'x') if a.khung != '16:9' else ''}.mp4"
    print(f"{a.kieu}: {KIEU[a.kieu]['ten']} · {a.giay:g} s · {a.khung} · fx={fx or 'khong'} -> {ra}")
    lop = tach(a.anh, goc, a.xem)
    if a.xem:
        print("[se dung] HyperFrames check + render 25 hinh/giay, 1 trinh duyet, khong GPU. Chay thu xong, chua ghi gi.")
        return 0
    noi = du_an(lop, goc / f"phim-{a.kieu}-{a.khung.replace(':', 'x')}", a.kieu, a.khung, a.giay, fx)
    k = npx("check", "--json", cwd=noi)
    try:
        loi = [f for v in json.loads(k.stdout).values() if isinstance(v, dict) for f in v.get("findings", []) if f.get("severity") == "error"]
    except ValueError:
        loi = [{"code": "check-khong-doc-duoc", "message": k.stderr[-300:]}]
    if loi:
        raise SystemExit("check loi: " + "; ".join(f"{f.get('code')} {f.get('message', '')[:120]}" for f in loi))
    r = npx("render", "--fps", str(FPS), "--workers", "1", "--no-browser-gpu", "--quality", "delivery", "-o", str(ra.resolve()), cwd=noi)
    if r.returncode or not ra.is_file():
        raise SystemExit(f"render loi:\n{r.stdout[-1200:]}\n{r.stderr[-1200:]}")
    print("XONG:", ra)
    return 0


if __name__ == "__main__":
    sys.exit(main())

"""Chuyen dong clip vao / ra / combo (12 kieu) bang ffmpeg, nhu muc Animation cua clip trong app dung video.

    python skills/hieu-ung-video/scripts/chuyen_dong_clip.py --ds
    python skills/hieu-ung-video/scripts/chuyen_dong_clip.py goc.mp4 ra.mp4 --vao zoom-vao --ra mo-den-ra --combo ken-burns --xem
    python skills/hieu-ung-video/scripts/chuyen_dong_clip.py goc.mp4 ra.mp4 --vao xoay-vao --dai 0.5
    python skills/hieu-ung-video/scripts/chuyen_dong_clip.py --bang D:/tam/bang.jpg [--nguon clip.mp4]   # bang xem truoc 12 kieu

Moi kieu la mot bieu thuc theo thoi gian t (giay); vao/ra/combo nhan voi nhau nen dung chung duoc. Tat dinh, khong ngau nhien.
Giu nguyen tieng (copy). ffmpeg -threads 2, x264 preset faster. Khong ghi de file goc.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path

# p = tien do 0..1 cua doan vao (dau clip) / ra (cuoi clip); E_RA(p) = de dan, E_VAO = cham dan
VAO = {
    "mo-den": "mo dan tu den",
    "zoom-vao": "phong lui tu 1,25 ve 1 (dap vao)",
    "truot-trai": "truot vao tu ben phai",
    "truot-len": "truot len tu duoi",
    "xoay-vao": "xoay -8 do ve 0 kem phong",
    "nay-vao": "phong 1,18 roi nay ve 1",
}
RA = {
    "mo-den-ra": "toi dan ve den",
    "zoom-ra": "phong to 1 -> 1,3 roi het",
    "truot-ra-trai": "truot ra ben trai",
    "xoay-ra": "xoay 0 -> 8 do kem phong",
}
COMBO = {
    "ken-burns": "phong rat cham 1 -> 1,12 suot clip",
    "rung-tay": "rung nhe nhu cam tay suot clip",
}


def _p_vao(d: float) -> str:
    return f"min(1,t/{d:g})"


def _p_ra(T: float, d: float) -> str:
    return f"max(0,min(1,(t-{T - d:g})/{d:g}))"


def bieu_thuc(vao: str | None, ra: str | None, combo: str | None, T: float, d: float) -> dict:
    """{zoom, dx, dy, goc, ox, oy, mo_vao, mo_ra}: bieu thuc ffmpeg theo t. dx/dy: lech khung cat; ox/oy: lech khi truot (px theo W/H)."""
    pv, pr = _p_vao(d), _p_ra(T, d)
    cham = f"(1-pow(1-{pv},3))"      # vao: cham dan
    de = f"pow({pr},3)"               # ra: nhanh dan
    z, dx, dy, goc, ox, oy = ["1"], ["0"], ["0"], ["0"], ["0"], ["0"]
    if vao == "zoom-vao":
        z.append(f"(1+0.25*(1-{cham}))")
    elif vao == "xoay-vao":
        z.append(f"(1+0.3*(1-{cham}))")
        goc.append(f"(-0.1396*(1-{cham}))")
    elif vao == "nay-vao":
        z.append(f"(1+0.18*abs(cos(2.5*PI*{pv}))*(1-{pv}))")   # luon >= 1: khung cat khong vuot anh
    elif vao == "truot-trai":
        ox.append(f"(W*(1-{cham}))")
    elif vao == "truot-len":
        oy.append(f"(H*(1-{cham}))")
    if ra == "zoom-ra":
        z.append(f"(1+0.3*{de})")
    elif ra == "xoay-ra":
        z.append(f"(1+0.3*{de})")
        goc.append(f"(0.1396*{de})")
    elif ra == "truot-ra-trai":
        ox.append(f"(-W*{de})")
    if combo == "ken-burns":
        z.append(f"(1+0.12*t/{T:g})")
    elif combo == "rung-tay":
        z.append("1.05")
        dx.append("(9*sin(t*7.3)+5*sin(t*17.1))")
        dy.append("(7*sin(t*6.1+1)+4*sin(t*13.7))")
    return {"zoom": "*".join(z), "dx": "+".join(dx), "dy": "+".join(dy), "goc": "+".join(goc), "ox": "+".join(ox), "oy": "+".join(oy),
            "mo_vao": vao == "mo-den", "mo_ra": ra == "mo-den-ra"}


def bo_loc(vao, ra, combo, T: float, d: float, W: int, H: int, fps: float) -> str:
    """Chuoi -filter_complex: [0:v] -> [v]. Chuan hoa ve WxH truoc, roi phong/cat/xoay/truot/mo."""
    b = bieu_thuc(vao, ra, combo, T, d)
    zoom = b["zoom"].replace("W", str(W)).replace("H", str(H))
    loc = [f"[0:v]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1"]
    if b["goc"] != "0":
        # Xoay tren khung WxH CO DINH (rotate khong chiu khung doi co giua chung: ffmpeg CI loi -22).
        loc.append(f"rotate=a='{b['goc']}':c=black")
    if zoom != "1":
        # Phong quanh tam SAU khi xoay: phong >= cos+W/H*sin che het goc den.
        loc.append(f"scale=w='trunc({W}*({zoom})/2)*2':h='trunc({H}*({zoom})/2)*2':eval=frame")
    chuoi = ",".join(loc)
    if zoom != "1" or b["ox"] != "0" or b["oy"] != "0":
        # Dat khung len nen WxH bang overlay (doc lai kich thuoc tung khung). KHONG dung crop: crop chi doc iw/ih
        # luc khoi dong nen khung doi co se cat lech ve goc tren-trai (loi 09/12).
        ox = b["ox"].replace("W", str(W))
        oy = b["oy"].replace("H", str(H))
        x = f"({W}-overlay_w)/2+({ox})-({b['dx']})"
        y = f"({H}-overlay_h)/2+({oy})-({b['dy']})"
        chuoi += f"[c];color=c=black:s={W}x{H}:r={fps:g}:d={T:g}[n];[n][c]overlay=x='{x}':y='{y}':eval=frame:shortest=1"
    if b["mo_vao"]:
        chuoi += f",fade=t=in:st=0:d={d:g}"
    if b["mo_ra"]:
        chuoi += f",fade=t=out:st={max(0.0, T - d):g}:d={d:g}"
    return chuoi + ",format=yuv420p[v]"


def do(f: Path) -> dict:
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,width,height,r_frame_rate:format=duration",
                        "-of", "json", str(f)], capture_output=True, text=True, check=True)
    j = json.loads(r.stdout)
    v = next(s for s in j["streams"] if s["codec_type"] == "video")
    a, b = v["r_frame_rate"].split("/")
    return {"W": int(v["width"]), "H": int(v["height"]), "fps": float(a) / float(b), "T": float(j["format"]["duration"]),
            "tieng": any(s["codec_type"] == "audio" for s in j["streams"])}


def lenh(goc: Path, ra: Path, vao, ra_kieu, combo, d: float, m: dict) -> list[str]:
    W, H = m["W"] - m["W"] % 2, m["H"] - m["H"] % 2
    c = ["ffmpeg", "-v", "error", "-y", "-threads", "2", "-i", str(goc), "-filter_complex",
         bo_loc(vao, ra_kieu, combo, m["T"], d, W, H, m["fps"]), "-map", "[v]"]
    if m["tieng"]:
        c += ["-map", "0:a", "-c:a", "copy"]
    return c + ["-c:v", "libx264", "-preset", "faster", "-crf", "18", "-threads", "2", "-t", f"{m['T']:g}", str(ra)]


def bang(out: Path, nguon: Path | None) -> None:
    """Moi kieu 3 khung (dau / giua / cuoi doan hieu ung) tren clip thu 2 s -> mot anh luoi."""
    with tempfile.TemporaryDirectory(prefix="cdc-") as t:
        tam = Path(t)
        src = tam / "nguon.mp4"
        if nguon:
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-threads", "2", "-i", str(nguon), "-t", "2", "-vf", "scale=480:270:force_original_aspect_ratio=increase,crop=480:270",
                            "-an", "-c:v", "libx264", "-preset", "faster", str(src)], check=True)
        else:
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc2=s=480x270:r=25:d=2", "-c:v", "libx264",
                            "-preset", "faster", str(src)], check=True)
        m = do(src)
        hang = []
        for nhom, ds in (("vao", VAO), ("ra", RA), ("combo", COMBO)):
            for k in ds:
                ra = tam / f"{k}.mp4"
                arg = {"vao": None, "ra_kieu": None, "combo": None, {"vao": "vao", "ra": "ra_kieu", "combo": "combo"}[nhom]: k}
                subprocess.run(lenh(src, ra, arg["vao"], arg["ra_kieu"], arg["combo"], 0.6, m), check=True)
                moc = {"vao": (0.0, 0.2, 0.45), "ra": (1.45, 1.7, 1.92), "combo": (0.1, 1.0, 1.9)}[nhom]
                anh = []
                for i, s in enumerate(moc):
                    a = tam / f"{k}-{i}.png"
                    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{s:g}", "-i", str(ra), "-frames:v", "1", str(a)], check=True)
                    anh.append(a)
                h = tam / f"hang-{k}.png"
                subprocess.run(["ffmpeg", "-v", "error", "-y", *sum((["-i", str(a)] for a in anh), []), "-filter_complex",
                                "[0][1][2]hstack=inputs=3,pad=iw:ih+30:0:30:white,drawbox=x=0:y=0:w=iw:h=30:color=white:t=fill",
                                str(h)], check=True)
                hang.append((k, h))
        print("thu tu hang:", ", ".join(k for k, _ in hang))
        subprocess.run(["ffmpeg", "-v", "error", "-y", *sum((["-i", str(h)] for _, h in hang), []), "-filter_complex",
                        f"vstack=inputs={len(hang)}", str(out)], check=True)
    print("->", out)


def main(argv: list[str] | None = None) -> int:
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("goc", nargs="?", type=Path)
    ap.add_argument("ra", nargs="?", type=Path)
    ap.add_argument("--vao")
    ap.add_argument("--ra-kieu", "--ra-k", dest="ra_kieu", help="kieu ra (vd mo-den-ra)")
    ap.add_argument("--combo")
    ap.add_argument("--dai", type=float, default=0.6, help="do dai doan vao/ra (giay)")
    ap.add_argument("--xem", action="store_true", help="chay kho: in lenh ffmpeg, khong ghi")
    ap.add_argument("--ds", action="store_true")
    ap.add_argument("--bang", type=Path, help="ghi anh bang xem truoc 12 kieu")
    ap.add_argument("--nguon", type=Path, help="--bang: dung clip nay thay cho clip thu")
    a = ap.parse_args(argv)
    if a.ds:
        for nhom, ds in (("VAO", VAO), ("RA", RA), ("COMBO", COMBO)):
            for k, mo in ds.items():
                print(f"{nhom:5} {k:14} {mo}")
        return 0
    if a.bang:
        if a.xem:
            print(f"SE LAM (chua chay): bang 12 kieu -> {a.bang}")
            return 0
        bang(a.bang, a.nguon)
        return 0
    loi = [f"{n} {v}" for n, v, ds in (("--vao", a.vao, VAO), ("--ra-kieu", a.ra_kieu, RA), ("--combo", a.combo, COMBO)) if v and v not in ds]
    if loi:
        print("khong co kieu:", ", ".join(loi), "(xem --ds)")
        return 2
    if not (a.goc and a.ra):
        ap.error("can file goc va file ra (hoac --ds / --bang)")
    if not (a.vao or a.ra_kieu or a.combo):
        ap.error("chon it nhat mot trong --vao / --ra-kieu / --combo")
    if a.goc.resolve() == a.ra.resolve():
        print("khong ghi de file goc: chon ten file ra khac")
        return 2
    m = do(a.goc)
    if a.dai * (2 if a.vao and a.ra_kieu else 1) > m["T"]:
        print(f"clip {m['T']:.2f}s ngan hon doan hieu ung --dai {a.dai:g}")
        return 2
    c = lenh(a.goc, a.ra, a.vao, a.ra_kieu, a.combo, a.dai, m)
    if a.xem:
        print("SE LAM (chua chay):", subprocess.list2cmdline(c))
        return 0
    subprocess.run(c, check=True)
    print("->", a.ra)
    return 0


if __name__ == "__main__":
    sys.exit(main())

"""May quay ao + tua nhanh/cham muot tren clip that, bang ffmpeg (khong cai them gi).

    python skills/hieu-ung-video/scripts/may_quay.py --ds                                                   # cac kieu co san
    python skills/hieu-ung-video/scripts/may_quay.py goc.mp4 --soi soi.jpg                                  # LAM TRUOC: doan mo, canh chong
    python skills/hieu-ung-video/scripts/may_quay.py goc.mp4 --luoi luoi.jpg --giay 3                       # anh co luoi % de chon tam
    python skills/hieu-ung-video/scripts/may_quay.py goc.mp4 ra.mp4 --kieu toi-dich --tam 62,40 --moc 3     # dua may toi mot nguoi
    python skills/hieu-ung-video/scripts/may_quay.py goc.mp4 ra.mp4 --nhip nhanh-cham --moc 3               # tua nhanh roi cham lai o giay 3
    python skills/hieu-ung-video/scripts/may_quay.py goc.mp4 ra.mp4 --toc "0:2 3:0.5 6:1" --quay "0:1@50,50 4:1.6@62,40" --xem

Moi moc deu la giay cua CLIP GOC; tua xong may quay tu doi sang giay moi. --toc "giay:toc do" (2 = nhanh gap doi, 0.5 = cham mot nua).
--quay "giay:phong@x,y" (x, y la % cua khung hinh). Giua hai moc doi em (smoothstep). Khung cat tinh le pixel nen khong giat.
Tat dinh. x264 preset faster, mac dinh 2 luong. Khong ghi de file goc.
"""
from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

from chuyen_dong_clip import do

KIEU = {
    "day-cham": "day cham vao tam suot clip (1 -> 1,12): phong van, anh huong trang trong",
    "keo-lui": "lui ra lo toan canh (1,35 -> 1): ket doan, gioi thieu dia diem",
    "lia-phai": "lia ngang sang phai: day nguoi, canh dong, hang ghe",
    "lia-trai": "lia ngang sang trai",
    "nang-len": "nang may tu duoi len: bang ron, toa nha, cot co",
    "toi-dich": "dung yen toi --moc roi dua may toi --tam trong 1,4 giay va giu do: chi vao mot nguoi",
    "dap": "phong giat vao --tam o --moc (0,24 giay): mang xa hoi, khong dung cho tin trang trong",
}
NHIP = {
    "nhanh-cham": "nhanh 2,2 lan, cham con 0,5 quanh --moc, roi binh thuong: nhan khoanh khac",
    "cham-nhanh": "binh thuong roi nhanh dan tu --moc: ket doan, sang canh khac",
    "tua-giua": "binh thuong, tua nhanh 4 lan doan giua, roi binh thuong: di chuyen dai, cong viec lap lai",
}
MIN_TOC, MAX_TOC, MAX_PHONG = 0.1, 8.0, 4.0
BUOC = 12   # so khuc chia moi doan doi toc


def doc_toc(s: str) -> list[tuple[float, float]]:
    ra = []
    for x in s.split():
        m = re.fullmatch(r"([\d.]+):([\d.]+)", x)
        if not m:
            raise ValueError(f"--toc sai o '{x}' (dung: giay:toc, vd 0:2 3:0.5)")
        ra.append((float(m[1]), float(m[2])))
    return ra


def doc_quay(s: str) -> list[tuple[float, float, float, float]]:
    ra = []
    for x in s.split():
        m = re.fullmatch(r"([\d.]+):([\d.]+)@([\d.]+),([\d.]+)", x)
        if not m:
            raise ValueError(f"--quay sai o '{x}' (dung: giay:phong@x,y, vd 0:1@50,50)")
        ra.append((float(m[1]), float(m[2]), float(m[3]) / 100, float(m[4]) / 100))
    return ra


def kieu_quay(k: str, T: float, moc: float, tam: tuple[float, float]) -> list[tuple[float, float, float, float]]:
    x, y = tam
    if k == "day-cham":
        return [(0, 1, x, y), (T, 1.12, x, y)]
    if k == "keo-lui":
        return [(0, 1.35, x, y), (T, 1, .5, .5)]
    if k in ("lia-phai", "lia-trai"):
        a, b = (.35, .65) if k == "lia-phai" else (.65, .35)
        return [(0, 1.3, a, y), (T, 1.3, b, y)]
    if k == "nang-len":
        return [(0, 1.3, x, .7), (T, 1.3, x, .3)]
    dai, z = (1.4, 1.6) if k == "toi-dich" else (.24, 1.45)
    if moc + dai > T:
        raise ValueError(f"--moc {moc:g} qua sat cuoi clip {T:.2f}s ({k} can {dai:g}s)")
    return [(moc, 1, .5, .5), (moc + dai, z, x, y)]


def kieu_toc(k: str, T: float, moc: float) -> list[tuple[float, float]]:
    if k == "tua-giua":
        e = min(.6, T / 8)
        return [(T * .25, 1), (T * .25 + e, 4), (T * .75 - e, 4), (T * .75, 1)]
    if k == "cham-nhanh":
        return [(moc, 1), (T, 3)]
    e = min(.5, moc / 2, (T - moc) / 3)
    if e < .15:
        raise ValueError(f"--moc {moc:g} qua sat dau/cuoi clip {T:.2f}s")
    return [(moc - e, 2.2), (moc, .5), (moc + e, .5), (moc + 2 * e, 1)]


def kiem_moc(ten: str, moc: list[tuple], T: float) -> None:
    g = [m[0] for m in moc]
    if not g:
        raise ValueError(f"{ten}: can it nhat mot moc")
    if any(b <= a for a, b in zip(g, g[1:])):
        raise ValueError(f"{ten}: cac moc giay phai tang dan")
    if g[-1] > T + .05:
        raise ValueError(f"{ten}: moc {g[-1]:g}s nam ngoai clip {T:.2f}s")


def em(p: float) -> float:
    return p * p * (3 - 2 * p)


def khuc_toc(moc: list[tuple[float, float]], T: float) -> list[tuple[float, float, float]]:
    """(tu giay goc, dai, toc do) lien nhau phu het clip; doan doi toc chia BUOC khuc theo smoothstep."""
    ra = []
    if moc[0][0] > 0:
        ra.append((0.0, moc[0][0], moc[0][1]))
    for (a, va), (b, vb) in zip(moc, moc[1:]):
        if va == vb:
            ra.append((a, b - a, va))
            continue
        d = (b - a) / BUOC
        ra += [(a + i * d, d, va + (vb - va) * em((i + .5) / BUOC)) for i in range(BUOC)]
    if moc[-1][0] < T:
        ra.append((moc[-1][0], T - moc[-1][0], moc[-1][1]))
    return ra


def giay_moi(khuc: list[tuple[float, float, float]] | None, t: float) -> float:
    """Giay t cua clip goc roi vao giay nao sau khi tua."""
    return t if khuc is None else sum(min(max(t - a, 0), d) / v for a, d, v in khuc)


def loc_toc(khuc: list[tuple[float, float, float]]) -> str:
    return "setpts='(" + "+".join(f"clip(T-{a:.5f},0,{d:.5f})*{1 / v:.6f}" for a, d, v in khuc) + ")/TB'"


def o_cat(z: float, x: float, y: float) -> tuple[float, float, float]:
    """(rong theo phan khung, trai, tren): keo tam vao trong neu khung cat cham mep. Noi suy thang giua hai o hop le luon hop le."""
    w = 1 / z
    return w, min(max(x - w / 2, 0), 1 - w), min(max(y - w / 2, 0), 1 - w)


def loc_quay(moc: list[tuple[float, float, float, float]], fps: float) -> str:
    """perspective noi suy le pixel (zoompan/crop lam tron pixel nen phong cham bi giat). on = so khung ra."""
    o = [(t, *o_cat(z, x, y)) for t, z, x, y in moc]

    def bt(i: int) -> str:
        s = f"{o[0][i]:.6f}"
        for a, b in zip(o, o[1:]):
            if abs(b[i] - a[i]) > 1e-9:
                p = f"clip((on/{fps:g}-{a[0]:.4f})/{b[0] - a[0]:.4f},0,1)"
                s += f"+({b[i] - a[i]:.6f})*(3*pow({p},2)-2*pow({p},3))"
        return f"({s})"
    w, x, y = bt(1), bt(2), bt(3)
    t, p, r, d = f"W*{x}", f"W*({x}+{w})", f"H*{y}", f"H*({y}+{w})"
    return (f"perspective=x0='{t}':y0='{r}':x1='{p}':y1='{r}':x2='{t}':y2='{d}':x3='{p}':y3='{d}'"
            ":interpolation=cubic:sense=source:eval=frame")


def loc_tieng(khuc: list[tuple[float, float, float]]) -> str:
    """Tieng doi toc theo, giu cao do: gop khuc thanh doan >= 0,3s vi atempo can cua so du dai."""
    doan, a0, dai, moi = [], khuc[0][0], 0.0, 0.0
    for i, (a, d, v) in enumerate(khuc):
        dai, moi = dai + d, moi + d / v
        if dai >= .3 or i == len(khuc) - 1:
            doan.append((a0, dai, moi))
            a0, dai, moi = a + d, 0.0, 0.0
    s = f"[0:a]asplit={len(doan)}" + "".join(f"[s{i}]" for i in range(len(doan))) + ";"
    for i, (a, d, m) in enumerate(doan):
        v, chuoi = d / m, []
        while v > 2 or v < .5:
            chuoi.append("atempo=2" if v > 2 else "atempo=0.5")
            v = v / 2 if v > 2 else v * 2
        chuoi.append(f"atempo={v:.6f}")
        s += f"[s{i}]atrim={a:.5f}:{a + d:.5f},asetpts=PTS-STARTPTS,{','.join(chuoi)},apad,atrim=0:{m:.5f}[a{i}];"
    return s + "".join(f"[a{i}]" for i in range(len(doan))) + f"concat=n={len(doan)}:v=0:a=1[a]"


def lenh(goc: Path, ra: Path, m: dict, toc: list | None, quay: list | None, fps: float, muot: str, tieng: bool, luong: int,
         co: tuple[int, int] | None, net: float = 0) -> tuple[list[str], float]:
    khuc = khuc_toc(toc, m["T"]) if toc else None
    T2 = giay_moi(khuc, m["T"])
    loc = ["setpts=PTS-STARTPTS"]
    if khuc:
        loc.append(loc_toc(khuc))
    if muot == "mci":
        loc.append(f"minterpolate=fps={fps:g}:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1")
    else:
        loc.append(f"minterpolate=fps={fps:g}:mi_mode=blend" if muot == "blend" else f"fps={fps:g}")
    W, H = co or (m["W"] - m["W"] % 2, m["H"] - m["H"] % 2)
    # phong to ve co ra TRUOC khi cat: chi noi suy mot lan o co lon, net hon cat nho roi moi keo to
    loc.append(f"scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H},setsar=1")
    if quay:
        loc.append(loc_quay([(giay_moi(khuc, t), z, x, y) for t, z, x, y in quay], fps))
    if net > 0:
        loc.append(f"unsharp=5:5:{net:g}:5:5:0")
    loc.append(f"tpad=stop_mode=clone:stop_duration=1,trim=0:{T2:.5f},format=yuv420p[v]")
    f, am = "[0:v]" + ",".join(loc), []
    if m["tieng"] and not khuc:
        am = ["-map", "0:a", "-c:a", "copy"]
    elif m["tieng"] and tieng:
        f += ";" + loc_tieng(khuc)
        am = ["-map", "[a]", "-c:a", "aac", "-b:a", "192k"]
    n = str(luong)
    return ["ffmpeg", "-v", "error", "-y", "-threads", n, "-filter_complex_threads", n, "-i", str(goc), "-filter_complex", f, "-map", "[v]", *am,
            "-c:v", "libx264", "-preset", "faster", "-crf", "18", "-threads", n, "-movflags", "+faststart", str(ra)], T2


def doan_mem(net: list[float], buoc: float, nguong: float = .9) -> list[tuple[float, float]]:
    """Doan mem net: do net < nguong x trung vi cua 4 giay quanh no."""
    k, ra = max(2, round(2 / buoc)), []
    for i, v in enumerate(net):
        quanh = sorted(net[max(0, i - k):i + k + 1])
        if v < nguong * quanh[len(quanh) // 2]:
            t = i * buoc
            if ra and abs(ra[-1][1] - t) < 1e-6:
                ra[-1] = (ra[-1][0], t + buoc)
            else:
                ra.append((t, t + buoc))
    return ra


def soi(goc: Path, anh: Path, T: float) -> list[tuple[float, float]]:
    """Bang khung 4 khung/giay co ghi giay (nhin canh chong, chuyen mo) + do net tung khung."""
    b = max(.25, T / 60)
    font = Path("C:/Windows/Fonts/arialbd.ttf")
    chu = ""
    if font.exists():
        chu = r",drawtext=fontfile='C\:/Windows/Fonts/arialbd.ttf':text='%{pts\:flt}':fontsize=26:fontcolor=yellow:borderw=3:x=6:y=6"
    n = min(60, int(T / b) + 1)
    r = subprocess.run(["ffmpeg", "-v", "error", "-y", "-threads", "1", "-i", str(goc), "-filter_complex",
                        f"[0:v]fps=1/{b:g}:round=up,split[a][b];[a]scale=384:-2{chu},tile=6x{-(-n // 6)}[v];"
                        "[b]scale=1280:-2,format=gray,sobel,signalstats,metadata=print:key=lavfi.signalstats.YAVG:file=-,nullsink",
                        "-map", "[v]", "-frames:v", "1", "-q:v", "3", str(anh)], capture_output=True, text=True, check=True)
    return doan_mem([float(x) for x in re.findall(r"YAVG=([\d.]+)", r.stdout)], b)


def luoi(goc: Path, anh: Path, giay: float) -> list[str]:
    """Mot khung co luoi 10% va so: nhin ra --tam x,y."""
    font = Path("C:/Windows/Fonts/arialbd.ttf")
    ve = "scale=1600:-2,drawgrid=w=iw/10:h=ih/10:t=2:c=yellow@0.6"
    if font.exists():
        ten = str(font).replace("\\", "/").replace(":", "\\:")
        for i in range(1, 10):
            chung = f"fontfile='{ten}':text='{i * 10}':fontsize=30:fontcolor=white:borderw=3"
            ve += f",drawtext={chung}:x=w*{i}/10-tw/2:y=6,drawtext={chung}:x=6:y=h*{i}/10-th/2"
    return ["ffmpeg", "-v", "error", "-y", "-threads", "1", "-ss", f"{giay:g}", "-i", str(goc), "-frames:v", "1", "-vf", ve, "-q:v", "3", str(anh)]


def main(argv: list[str] | None = None) -> int:
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("goc", nargs="?", type=Path)
    ap.add_argument("ra", nargs="?", type=Path)
    ap.add_argument("--ds", action="store_true", help="liet ke kieu may quay va nhip")
    ap.add_argument("--kieu", choices=KIEU, help="kieu may quay co san")
    ap.add_argument("--quay", help='tu dat moc: "giay:phong@x,y ..."')
    ap.add_argument("--nhip", choices=NHIP, help="kieu tua co san")
    ap.add_argument("--toc", help='tu dat moc: "giay:toc ..."')
    ap.add_argument("--tam", default="50,50", help="tam x,y theo %% khung hinh (xem --luoi)")
    ap.add_argument("--moc", type=float, help="giay cua clip goc can nhan (mac dinh giua clip)")
    ap.add_argument("--muot", choices=["khong", "blend", "mci"], default="khong", help="bu khung khi quay cham: blend nhe, mci muot nhat nhung nang may")
    ap.add_argument("--giu-tieng", action="store_true", help="khi tua: giu tieng goc, doi toc theo (mac dinh bo tieng)")
    ap.add_argument("--fps", type=float, default=25)
    ap.add_argument("--co", help="co hinh ra, vd 1920x1080 (mac dinh nhu goc)")
    ap.add_argument("--net", type=float, help="lam net 0..1,5 (mac dinh: tu dat 0,5 khi phong qua net goc)")
    ap.add_argument("--soi", type=Path, help="lam truoc: bang khung co ghi giay + bao doan clip goc bi mem net")
    ap.add_argument("--luong", type=int, default=2)
    ap.add_argument("--luoi", type=Path, help="chi xuat mot khung co luoi %%")
    ap.add_argument("--giay", type=float, default=0, help="--luoi: lay khung o giay nay")
    ap.add_argument("--xem", action="store_true", help="chay kho: in lenh, khong ghi")
    a = ap.parse_args(argv)
    if a.ds:
        for ten, ds in (("KIEU", KIEU), ("NHIP", NHIP)):
            for k, mo in ds.items():
                print(f"{ten:5} {k:12} {mo}")
        return 0
    if not a.goc or not a.goc.exists():
        print("can file goc co that (hoac --ds)")
        return 2
    if a.soi:
        if a.xem:
            print(f"SE LAM (chua chay): soi {a.goc} -> {a.soi}")
            return 0
        mem = soi(a.goc, a.soi, do(a.goc)["T"])
        print("->", a.soi)
        for x, y in mem:
            print(f"CHU Y: clip goc mem net tu {x:.2f}s den {y:.2f}s: dung nhan hay phong vao day")
        print("Nho nhin bang khung: cho hai canh chong len nhau (chuyen mo) thi dung quay cham.")
        return 0
    if a.luoi:
        c = luoi(a.goc, a.luoi, a.giay)
        if a.xem:
            print("SE LAM (chua chay):", subprocess.list2cmdline(c))
            return 0
        subprocess.run(c, check=True)
        print("->", a.luoi)
        return 0
    if not a.ra or a.goc.resolve() == a.ra.resolve():
        print("can file ra, khac file goc (khong ghi de)")
        return 2
    if (a.kieu and a.quay) or (a.nhip and a.toc) or not (a.kieu or a.quay or a.nhip or a.toc):
        print("chon --kieu HOAC --quay, --nhip HOAC --toc; it nhat mot thu")
        return 2
    m = do(a.goc)
    try:
        moc = m["T"] / 2 if a.moc is None else a.moc
        if not 0 <= moc <= m["T"]:
            raise ValueError(f"--moc {moc:g} nam ngoai clip {m['T']:.2f}s")
        t = re.fullmatch(r"([\d.]+),([\d.]+)", a.tam)
        if not t:
            raise ValueError("--tam dung dang x,y, vd 62,40")
        quay = doc_quay(a.quay) if a.quay else kieu_quay(a.kieu, m["T"], moc, (float(t[1]) / 100, float(t[2]) / 100)) if a.kieu else None
        toc = doc_toc(a.toc) if a.toc else kieu_toc(a.nhip, m["T"], moc) if a.nhip else None
        if quay:
            kiem_moc("--quay", quay, m["T"])
            if any(not 1 <= z <= MAX_PHONG or not 0 <= x <= 1 or not 0 <= y <= 1 for _, z, x, y in quay):
                raise ValueError(f"--quay: phong trong 1..{MAX_PHONG:g}, x va y trong 0..100")
        if toc:
            kiem_moc("--toc", toc, m["T"])
            if any(not MIN_TOC <= v <= MAX_TOC for _, v in toc):
                raise ValueError(f"toc do phai trong {MIN_TOC:g}..{MAX_TOC:g}")
        co = tuple(int(x) for x in a.co.split("x")) if a.co else None
        if co and (len(co) != 2 or any(x < 2 or x % 2 for x in co)):
            raise ValueError("--co dang 1920x1080, hai so chan")
    except ValueError as e:
        print("LOI:", e)
        return 2
    phong = max((z for _, z, _, _ in quay), default=1) if quay else 1
    net = a.net if a.net is not None else .5 if phong * (co[0] if co else m["W"]) > 1.2 * m["W"] else 0
    if not 0 <= net <= 1.5:
        print("LOI: --net trong 0..1.5")
        return 2
    c, T2 = lenh(a.goc, a.ra, m, toc, quay, a.fps, a.muot, a.giu_tieng, max(1, a.luong), co, net)
    print(f"{m['T']:.2f}s -> {T2:.2f}s")
    if phong > 1.5 * m["W"] / (co[0] if co else m["W"]):
        print("CHU Y: phong sau hon 1,5 lan so voi net cua goc, hinh se mem")
    if toc and a.muot == "khong" and min(v for _, v in toc) * m["fps"] < a.fps * .6:
        print("CHU Y: quay cham hon so khung cua goc, se giat; them --muot mci (clip ngan)")
    if toc and m["tieng"] and not a.giu_tieng:
        print("CHU Y: da bo tieng goc vi doi toc do (--giu-tieng de giu)")
    if a.xem:
        print("SE LAM (chua chay):", subprocess.list2cmdline(c))
        return 0
    subprocess.run(c, check=True)
    print("->", a.ra)
    return 0


if __name__ == "__main__":
    sys.exit(main())

"""Bo chu nhieu lop kieu goi chu CapCut (assets/bo-chu, 63 kieu): net but + chu in, mat kim loai, quang sang, vet sang quet. Du dau tieng Viet.
12 kieu cuoi co vat trang tri ve bang code (assets/bo-chu/vat.js): chia khoa, vuong mien, buom, sao, co vua, mat, tien, dong ho, cup, ten lua, tim, loa.

    python bo_chu.py --ds                                                         # 63 kieu va dung khi nao
    python bo_chu.py que-huong --chu "Đậm chất|MIỀN TÂY|trong từng khung hình"     # .mov nen trong suot + tieng
    python bo_chu.py dac-dia --png                                                # anh tinh trong suot (thumbnail)
    python bo_chu.py que-huong --dat tren-trai --png --nen khung.jpg               # thu cho dat tren khung hinh that: khong che mat
    python bo_chu.py tin-nong --doc --giay 5 --xem                                # kho doc, chay kho
    python bo_chu.py --bang [--ra thu-muc]                                        # bang xem truoc ca 63 kieu

--chu: cac manh chu theo thu tu, ngan bang dau |. Bo bot manh nao thi de trong giua hai dau |. Manh hai dong ghi bang dau /.
Chi render tren may, 1 trinh duyet, khong GPU. Ket qua mac dinh o thu muc tam.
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

sys.path.insert(0, str(Path(__file__).resolve().parent))
from render_tieu_de import CAU_HINH, _npx, anh_tinh, kiem  # noqa: E402

TS = Path(__file__).resolve().parents[1] / "assets"
GOC = TS / "bo-chu"
BO = json.loads((GOC / "kieu.json").read_text(encoding="utf-8"))["kieu"]
MUON = ("Playfair VN", "Montserrat VN")   # font dung chung o assets/fonts
COT, HANG = 4, 4
DAT = ("giua", "tren", "duoi", "trai", "phai", "tren-trai", "tren-phai", "duoi-trai", "duoi-phai")


def manh_chu(kieu: str) -> list[str]:
    return [m[3] for h in BO[kieu]["h"] for m in h[3] if not m[0].startswith("@")]


def doc_chu(kieu: str, chu: str | None) -> list[str]:
    mau = manh_chu(kieu)
    if chu is None:
        return mau
    ds = [x.strip() for x in chu.split("|")]
    if len(ds) != len(mau):
        raise ValueError(f"kieu {kieu} can {len(mau)} manh chu, dang co {len(ds)}. Mau: {'|'.join(x.replace('|', '/') for x in mau)}")
    if not any(ds):
        raise ValueError("can it nhat mot manh chu")
    return [x.replace("/", "|") if "|" in m else x for x, m in zip(ds, mau)]


def dung_html(canh: dict, giay: float, doc: bool, nen: str = "transparent") -> str:
    chung = json.loads((TS / "fonts" / "font-face.json").read_text(encoding="utf-8"))
    font = (GOC / "fonts" / "font-face.css").read_text(encoding="utf-8") + "\n".join(x for f in MUON for x in chung[f])
    h = (GOC / "index.html").read_text(encoding="utf-8")
    h = h.replace("/*FONTS*/", font, 1).replace("/*KIEU*/{}", json.dumps(BO, ensure_ascii=False), 1)
    h = h.replace("/*VAT*/", (GOC / "vat.js").read_text(encoding="utf-8"), 1)
    h = h.replace("/*CANH*/{}", json.dumps(canh, ensure_ascii=False).replace("</", "<\\/"), 1).replace("--nen: transparent", f"--nen: {nen}", 1)
    if doc:
        h = h.replace('data-width="1920" data-height="1080"', 'data-width="1080" data-height="1920"')
        h = h.replace("width=1920, height=1080", "width=1080, height=1920").replace('data-resolution="landscape"', 'data-resolution="portrait"')
    return re.sub(r'data-duration="[\d.]+"', f'data-duration="{giay:g}"', h)


def du_an(tam: Path, html: str, anh: Path | None = None) -> None:
    (tam / "index.html").write_text(html, encoding="utf-8")
    f = tam / "assets" / "fonts"
    f.mkdir(parents=True)
    for x in [*(GOC / "fonts").glob("*.woff2"), *(TS / "fonts").glob("playfair*.woff2"), *(TS / "fonts").glob("montserrat*.woff2")]:
        shutil.copy2(x, f / x.name)
    if anh:
        shutil.copy2(anh, tam / "assets" / f"nen{anh.suffix.lower()}")
    (tam / "hyperframes.json").write_text(json.dumps(CAU_HINH), encoding="utf-8")


def nhip() -> dict:
    return json.loads(re.search(r"const NHIP = (\{.*?\});", (GOC / "index.html").read_text(encoding="utf-8"))[1])


def ke_am(kieu: str, chu: list[str], giay: float) -> list[tuple[float, str]]:
    """Tieng dat dung luc tung manh vao: net but = but viet, chu in = vut, nhan = pop; vet sang = chuong nhe."""
    n, ra, i = nhip(), [], 0
    t = n["T"]
    for h in BO[kieu]["h"]:
        for m in h[3]:
            icon = m[0].startswith("@")
            if not icon:
                i += 1
                if not chu[i - 1]:
                    continue
            tc = m[4] if len(m) > 4 else {}
            ten = "but" if icon or m[0][:2] in ("ky", "co") else "hop" if tc.get("hop") else "vut"
            ra.append((round(t, 3), ten))
            t += n["cach"]
    ra += [(round(n["vat"] + j * .25, 3), "vat") for j in range(len(BO[kieu].get("v", [])))]
    ra += [(round(t + .35 + n["quet"] * .35, 3), "chuong"), (round(giay - n["ra"], 3), "ra")]
    ra.sort()
    return [(x, y) for x, y in ra if x < giay]


def tieng(ke: list[tuple[float, str]], giay: float, wav: Path) -> None:
    from sfx.mix import Mix
    from sfx.synth import chime, pop, scratch, whoosh
    mix = Mix(giay, seed=7)
    for t, ten in ke:
        if ten == "but":
            mix.put(t, scratch(.6), .1, -.2)
        elif ten == "vut":
            mix.put(t, whoosh(.4, 300, 2600, peak=.5), .2, .15)
        elif ten == "hop":
            mix.put(t, whoosh(.35, 400, 3000, peak=.6), .16, -.3)
            mix.put(t + .16, pop(990., 520.), .12, .2)
        elif ten == "vat":   # vat trang tri bat vao: vut ngan + pop tron
            mix.put(t, whoosh(.3, 500, 2200, peak=.5), .12, .3)
            mix.put(t + .22, pop(660., 330., .2), .14, .3)
        elif ten == "chuong":
            mix.put(t, chime([783.99, 1046.5, 1318.5], dur=1.3, tau=.45), .07, .2)
        else:
            mix.put(t, whoosh(.4, 2400, 300, peak=.35), .12)
    mix.master(target_lufs=-20.0)
    mix.write(str(wav))


def xuat(kieu: str, chu: list[str], giay: float, doc: bool, png: bool, ra_dir: Path, co_tieng: bool,
         dat: str = "giua", rong: float | None = None, anh: Path | None = None) -> Path:
    ra_dir.mkdir(parents=True, exist_ok=True)
    canh = {"o": [{"kieu": kieu, "chu": chu}], "tinh": png, "dat": dat, "rong": rong}
    nen = f"center/cover url(assets/nen{anh.suffix.lower()})" if anh else "transparent"
    with tempfile.TemporaryDirectory(prefix="bo-chu-", ignore_cleanup_errors=True) as t:
        tam = Path(t).resolve()
        du_an(tam, dung_html(canh, giay, doc, nen), anh)
        if not anh:
            kiem(tam, kieu)
        ten = f"chu-{kieu}{'-doc' if doc else ''}"
        if png:
            f = anh_tinh(tam, giay, (ra_dir / f"{ten}.png").resolve())
            print("->", f)
            return f
        mov = (ra_dir / f"{ten}.mov").resolve()
        r = _npx("render", "--workers", "1", "--no-browser-gpu", "--format", "mov", "--quality", "delivery", "-o", str(mov), cwd=tam)
        if r.returncode or not mov.exists():
            raise SystemExit(f"render loi:\n{r.stdout[-1200:]}\n{r.stderr[-1200:]}")
        if co_tieng:
            wav, tmp = tam / "t.wav", mov.with_name(mov.stem + ".tam.mov")
            tieng(ke_am(kieu, chu, giay), giay, wav)
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-threads", "2", "-i", str(mov), "-i", str(wav), "-map", "0:v", "-map", "1:a",
                            "-c:v", "copy", "-c:a", "pcm_s16le", "-t", f"{giay:g}", str(tmp)], check=True)
            tmp.replace(mov)
    print("->", mov)
    return mov


def bang(ra_dir: Path, ten: list[str] | None = None, nen: str = "#14171d") -> list[Path]:
    """Anh tinh 16 kieu moi trang, ghi theo thu tu --ds (trai sang phai, tren xuong duoi)."""
    ra_dir.mkdir(parents=True, exist_ok=True)
    ds, ra, moi = ten or list(BO), [], COT * HANG
    for i in range(0, len(ds), moi):
        canh = {"o": [{"kieu": k} for k in ds[i:i + moi]], "cot": COT, "hang": max(2, -(-len(ds[i:i + moi]) // COT)), "tinh": True}
        with tempfile.TemporaryDirectory(prefix="bo-chu-", ignore_cleanup_errors=True) as t:
            tam = Path(t).resolve()
            du_an(tam, dung_html(canh, 4, False, nen))
            kiem(tam, f"bang {i // moi + 1}")
            ra.append(anh_tinh(tam, 4, (ra_dir / f"bo-chu-bang-{i // moi + 1}.png").resolve()))
            print("->", ra[-1], "|", ", ".join(ds[i:i + moi]))
    return ra


def main(argv: list[str] | None = None) -> int:
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("kieu", nargs="?", choices=list(BO), metavar="kieu")
    ap.add_argument("--chu", help="cac manh chu, ngan bang |")
    ap.add_argument("--giay", type=float, default=4)
    ap.add_argument("--doc", action="store_true", help="kho doc 1080x1920")
    ap.add_argument("--png", action="store_true")
    ap.add_argument("--dat", choices=DAT, default="giua", help="cho dat chu; canh co nguoi thi dung de giua")
    ap.add_argument("--rong", type=float, help="be ngang chu so voi khung, 0.2-0.95")
    ap.add_argument("--nen", type=Path, help="--png: dat thu len khung hinh nay")
    ap.add_argument("--bang", action="store_true")
    ap.add_argument("--ds", action="store_true")
    ap.add_argument("--xem", action="store_true", help="chay kho")
    ap.add_argument("--khong-tieng", action="store_true")
    ap.add_argument("--ra", type=Path, default=Path(tempfile.gettempdir()) / "bo-chu")
    a = ap.parse_args(argv)
    if a.ds:
        for k, v in BO.items():
            print(f"{k:14} {v['n']:32} {'|'.join(x.replace('|', '/') for x in manh_chu(k))}")
        return 0
    if a.bang:
        if a.xem:
            print(f"SE LAM (chua chay): bang {len(BO)} kieu -> {a.ra}")
            return 0
        bang(a.ra)
        return 0
    if not a.kieu:
        ap.error("chon kieu, hoac --ds / --bang")
    try:
        chu = doc_chu(a.kieu, a.chu)
        if a.giay < 2.8:
            raise ValueError("--giay toi thieu 2.8 (vao + doc + ra)")
        if a.rong is not None and not .2 <= a.rong <= .95:
            raise ValueError("--rong trong khoang 0.2-0.95")
        if a.nen and not (a.png and a.nen.exists()):
            raise ValueError("--nen phai la file co that va chi dung voi --png")
    except ValueError as e:
        print("LOI:", e)
        return 2
    if a.xem:
        print(f"SE LAM (chua chay): {a.kieu} {'9:16' if a.doc else '16:9'} {a.giay:g}s {'png' if a.png else 'mov'} -> {a.ra}")
        print("  chu:", " | ".join(chu))
        if not a.png and not a.khong_tieng:
            print("  tieng:", ", ".join(f"{t:g}s {x}" for t, x in ke_am(a.kieu, chu, a.giay)))
        return 0
    xuat(a.kieu, chu, a.giay, a.doc, a.png, a.ra, not a.khong_tieng, a.dat, a.rong, a.nen)
    return 0


if __name__ == "__main__":
    sys.exit(main())

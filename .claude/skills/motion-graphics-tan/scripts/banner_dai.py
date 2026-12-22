"""Bo banner truyen hinh (assets/banner-dai, 17 loai): tam kim loai vat, kinh, son mai, the danh so, dong chu chay. Du dau tieng Viet.

    python banner_dai.py --ds
    python banner_dai.py phong-su --chu "PHÓNG SỰ|Ông Nguyễn Văn Mẫu|Trưởng ấp Bình Thủy"         # .mov nen trong suot + tieng
    python banner_dai.py diem-tin --chu "ĐIỂM TIN TRONG TUẦN|Xã An Thạnh Thủy|sach@Tin một|bong@Tin hai" --giay 8
    python banner_dai.py tin-nong --png --nen khung.jpg                                          # anh thu, dat tren khung hinh that
    python banner_dai.py --bang [--nen khung.jpg]                                                # bang xem truoc ca bo
    python banner_dai.py tin-xa --chu "TIN TỨC|TÊN TIN" --anh-nhan song.jpg,ruong.jpg       # o ben trai chay anh

--chu: cac dong theo thu tu cua loai (xem --ds), ngan bang |. Bieu tuong trong diem-tin: sach bong nha lua tim loa xe ghim sao.
Chi render tren may, 1 trinh duyet, khong GPU.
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
GOC = TS / "banner-dai"
MAU = json.loads((GOC / "mau.json").read_text(encoding="utf-8"))
THAY_DOI = {"diem-tin": (3, 7), "sap-toi": (2, 5), "goc-man": (1, 3)}   # loai co so dong thay doi


def doc_chu(loai: str, chu: str | None) -> list[str]:
    mau = MAU[loai]["chu"]
    if chu is None:
        return mau
    ds = [x.strip() for x in chu.split("|")]
    it, nhieu = THAY_DOI.get(loai, (len(mau), len(mau)))
    if not it <= len(ds) <= nhieu:
        raise ValueError(f"{loai} can {it if it == nhieu else f'{it}-{nhieu}'} dong, dang co {len(ds)}. Mau: {'|'.join(mau)}")
    if not ds[0]:
        raise ValueError("dong dau khong duoc trong")
    return ds


CO_NHAN = ("tin-xa", "thuc-hien")
MAU_XA = ("navy", "do", "la")   # khop MAU_XA trong index.html


def doc_nhan(loai: str, s: str | None) -> list[Path]:
    """--anh-nhan: 1-6 anh chay trong o vat ben trai (tin-xa, thuc-hien). Co anh thi o la anh, khong co thi o ghi nhan chu."""
    if not s:
        return []
    if loai not in CO_NHAN:
        raise ValueError("--anh-nhan chi dung cho " + ", ".join(CO_NHAN))
    ds = [Path(x.strip()) for x in s.split(",") if x.strip()]
    if not 1 <= len(ds) <= 6:
        raise ValueError("--anh-nhan can 1-6 anh")
    for p in ds:
        if p.suffix.lower() not in (".jpg", ".jpeg", ".png", ".webp") or not p.is_file():
            raise ValueError(f"anh nhan khong hop le: {p}")
    return ds


def dung_html(loai: str, chu: list[str], giay: float, doc: bool, nen: str | None = None, so_nhan: int = 0,
              mau: str | None = None) -> str:
    chung = json.loads((TS / "fonts" / "font-face.json").read_text(encoding="utf-8"))["Montserrat VN"]
    font = (TS / "bo-chu" / "fonts" / "font-face.css").read_text(encoding="utf-8") + "\n".join(chung)
    h = (GOC / "index.html").read_text(encoding="utf-8").replace("/*FONTS*/", font, 1)
    h = h.replace("/*CANH*/{}", json.dumps({"loai": loai, "chu": chu, "nhan": [f"assets/nhan{i}.jpg" for i in range(so_nhan)], "mau": mau}, ensure_ascii=False).replace("</", "<\\/"), 1)
    if nen:
        h = h.replace("--nen: transparent", f"--nen: {nen}", 1)
    if doc:
        h = h.replace('data-width="1920" data-height="1080"', 'data-width="1080" data-height="1920"')
        h = h.replace("width=1920, height=1080", "width=1080, height=1920").replace('data-resolution="landscape"', 'data-resolution="portrait"')
    return re.sub(r'data-duration="[\d.]+"', f'data-duration="{giay:g}"', h)


def du_an(tam: Path, html: str, anh: Path | None = None, nhan: list[Path] | None = None) -> None:
    (tam / "index.html").write_text(html, encoding="utf-8")
    f = tam / "assets" / "fonts"
    f.mkdir(parents=True)
    for x in [*(TS / "bo-chu" / "fonts").glob("*.woff2"), *(TS / "fonts").glob("montserrat*.woff2")]:
        shutil.copy2(x, f / x.name)
    if anh:
        shutil.copy2(anh, tam / "assets" / f"nen{anh.suffix.lower()}")
    for i, p in enumerate(nhan or []):          # anh o nhan: doi ve jpg 640 px cho nhe
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(p), "-vf", "scale=640:-2", "-frames:v", "1", "-q:v", "3",
                        str(tam / "assets" / f"nhan{i}.jpg")], check=True)
    (tam / "hyperframes.json").write_text(json.dumps(CAU_HINH), encoding="utf-8")


def nhip() -> dict:
    return json.loads(re.search(r"const NHIP = (\{.*?\});", (GOC / "index.html").read_text(encoding="utf-8"))[1])


def ke_am(loai: str, chu: list[str], giay: float) -> list[tuple[float, str]]:
    """Tieng dat dung luc tam va the vao; mot nguon nhip voi hinh (NHIP trong index.html)."""
    n = nhip()
    T = n["T"]
    ra = [(T, "bao" if loai == "tin-nong" else "vut"), (T + .5, "cham")]
    if loai == "diem-tin":
        ra += [(T + .55 + i * .22, "the") for i in range(len(chu) - 2)]
    if loai == "sap-toi":
        ra += [(T + .25 + i * .16, "the") for i in range(len(chu) - 1)]
    ra += [(T + 1.3, "sang"), (giay - n["ra"], "ra")]
    return sorted((round(t, 3), x) for t, x in ra if t < giay)


def tieng(ke: list[tuple[float, str]], giay: float, wav: Path) -> None:
    from sfx.mix import Mix
    from sfx.synth import blip, chime, impact, pop, whoosh
    mix = Mix(giay, seed=7)
    for t, ten in ke:
        if ten == "vut":
            mix.put(t, whoosh(.55, 250, 2800, peak=.5), .24, -.3)
        elif ten == "bao":
            mix.put(t, whoosh(.35, 400, 3800, peak=.8), .22, -.2)
            mix.put(t + .2, impact(.7), .24)
            mix.put(t + .5, blip(880., dur=.22, tau=.08), .1)
            mix.put(t + .72, blip(880., dur=.22, tau=.08), .1)
        elif ten == "cham":
            mix.put(t, pop(760., 420.), .12, .2)
        elif ten == "the":
            mix.put(t, whoosh(.3, 400, 2600, peak=.5), .13, .2)
            mix.put(t + .2, pop(980., 560., dur=.1), .09, .3)
        elif ten == "sang":
            mix.put(t, chime([783.99, 1046.5, 1318.5], dur=1.2, tau=.4), .05, .2)
        else:
            mix.put(t, whoosh(.4, 2400, 300, peak=.35), .12)
    mix.master(target_lufs=-20.0)
    mix.write(str(wav))


def xuat(loai: str, chu: list[str], giay: float, doc: bool, png: bool, ra_dir: Path, co_tieng: bool, anh: Path | None = None,
         nhan: list[Path] | None = None, mau: str | None = None) -> Path:
    ra_dir.mkdir(parents=True, exist_ok=True)
    nen = f"center/cover url(assets/nen{anh.suffix.lower()})" if anh else None
    with tempfile.TemporaryDirectory(prefix="banner-", ignore_cleanup_errors=True) as t:
        tam = Path(t).resolve()
        du_an(tam, dung_html(loai, chu, giay, doc, nen, len(nhan or []), mau), anh, nhan)
        if not anh:
            kiem(tam, loai)
        ten = f"banner-{loai}{'-doc' if doc else ''}"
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
            tieng(ke_am(loai, chu, giay), giay, wav)
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-threads", "2", "-i", str(mov), "-i", str(wav), "-map", "0:v", "-map", "1:a",
                            "-c:v", "copy", "-c:a", "pcm_s16le", "-t", f"{giay:g}", str(tmp)], check=True)
            tmp.replace(mov)
    print("->", mov)
    return mov


def bang(ra_dir: Path, anh: Path | None, doc: bool = False) -> Path:
    """Moi loai mot anh tinh, ghep 3 cot (kho doc: 7 cot)."""
    cot, w, h = (7, 405, 720) if doc else (3, 960, 540)
    with tempfile.TemporaryDirectory(prefix="banner-bang-") as t:
        ds = [xuat(k, MAU[k]["chu"], 6, doc, True, Path(t), False, anh) for k in MAU]
        n, out = len(ds), (ra_dir / f"banner-bang{'-doc' if doc else ''}.jpg").resolve()
        ra_dir.mkdir(parents=True, exist_ok=True)
        loc = "".join(f"[{i}]scale={w}:{h}[s{i}];" for i in range(n)) + "".join(f"[s{i}]" for i in range(n)) + \
            f"xstack=inputs={n}:layout=" + "|".join(f"{(i % cot) * w}_{(i // cot) * h}" for i in range(n)) + ":fill=0x3a4048"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-threads", "2", *sum((["-i", str(a)] for a in ds), []), "-filter_complex", loc,
                        "-frames:v", "1", "-q:v", "3", str(out)], check=True)
    print("bang ->", out, "|", ", ".join(MAU))
    return out


def main(argv: list[str] | None = None) -> int:
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("loai", nargs="?", choices=list(MAU), metavar="loai")
    ap.add_argument("--chu", help="cac dong, ngan bang |")
    ap.add_argument("--giay", type=float, default=6)
    ap.add_argument("--doc", action="store_true", help="kho doc 1080x1920")
    ap.add_argument("--png", action="store_true")
    ap.add_argument("--nen", type=Path, help="--png / --bang: dat thu len khung hinh nay")
    ap.add_argument("--bang", action="store_true")
    ap.add_argument("--ds", action="store_true")
    ap.add_argument("--xem", action="store_true", help="chay kho")
    ap.add_argument("--khong-tieng", action="store_true")
    ap.add_argument("--anh-nhan", help="tin-xa/thuc-hien: 1-6 anh (ngan bang dau phay) chay trong o vat ben trai")
    ap.add_argument("--mau", choices=MAU_XA, help="tin-xa/thuc-hien: bang mau (mac dinh navy)")
    ap.add_argument("--ra", type=Path, default=Path(tempfile.gettempdir()) / "banner-dai")
    a = ap.parse_args(argv)
    if a.ds:
        for k, v in MAU.items():
            print(f"{k:10} {v['n']:42} {'|'.join(v['chu'])}")
        return 0
    if a.nen and (not a.nen.exists() or not (a.png or a.bang)):
        print("LOI: --nen phai la file co that va chi dung voi --png / --bang")
        return 2
    if a.bang:
        if a.xem:
            print(f"SE LAM (chua chay): bang {len(MAU)} loai -> {a.ra}")
            return 0
        bang(a.ra, a.nen, a.doc)
        return 0
    if not a.loai:
        ap.error("chon loai, hoac --ds / --bang")
    try:
        chu = doc_chu(a.loai, a.chu)
        if a.giay < 3:
            raise ValueError("--giay toi thieu 3 (vao + doc + ra)")
        nhan = doc_nhan(a.loai, a.anh_nhan)
        if a.mau and a.loai not in CO_NHAN:
            raise ValueError("--mau chi dung cho " + ", ".join(CO_NHAN))
    except ValueError as e:
        print("LOI:", e)
        return 2
    if a.xem:
        print(f"SE LAM (chua chay): {a.loai} {'9:16' if a.doc else '16:9'} {a.giay:g}s {'png' if a.png else 'mov'} -> {a.ra}")
        print("  chu:", " | ".join(chu))
        if nhan:
            print("  anh o nhan:", ", ".join(p.name for p in nhan))
        if not a.png and not a.khong_tieng:
            print("  tieng:", ", ".join(f"{t:g}s {x}" for t, x in ke_am(a.loai, chu, a.giay)))
        return 0
    xuat(a.loai, chu, a.giay, a.doc, a.png, a.ra, not a.khong_tieng, a.nen, nhan, a.mau)
    return 0


if __name__ == "__main__":
    sys.exit(main())

"""Khuon video ngan 9:16: mot lenh, 4 phong cach, buoc nao xong roi thi lan sau dung lai.

    python khuon_short.py --ds                                                   # 4 phong cach
    python khuon_short.py vao.mp4 -o ra.mp4 --phong-cach mc-ke-chuyen --xem      # in ke hoach, khong chay
    python khuon_short.py vao.mp4 -o ra.mp4 --phong-cach ban-tin-dai --tu 5 --den 40 \\
        --tieu-de "TIN NÓNG|TRIỀU CƯỜNG DÂNG CAO" --banner "TIN TỨC|AN THẠNH THỦY: GIA CỐ BỜ BAO" \\
        [--nhac nhac.mp3] [--kich-ban loi.txt] [--anh-kiem kiem.jpg]

Cac buoc (moi buoc goi script co san cua repo, ket qua de trong <ra>.khuon/, ten file co dau van tay tham so):
  1 cat        ffmpeg cat doan --tu/--den (video doc thi dua ve 1080x1920 luon)
  2 khung      khung_doc.py: ngang -> 9:16 bam mat
  3 mo-nen     mo_nen.py kieu elip (chi phong cach co mo_nen)
  4 mau        tai-nguyen/ap_lut.py
  5 phu-de     phu_de_kieu.py: faster-whisper nghe moc tung chu, dot phu de (--kich-ban: giu moc, thay chu dung)
  6 tieu-de    bo_chu.py --doc --dat tren (dau video, tranh mat)
  7 banner     banner_dai.py --doc
  8 tron       chong tieu de + banner, nhac nen ha xuong khi co giong (sidechain), loudnorm -14 LUFS
  9 kiem       1080x1920, do dai, do to -14 +-1,5, khong cam

Xoay vong: moi phong cach co vai lua chon (kieu tieu de, phu de, LUT, mau banner). Lenh chon cai lau chua dung nhat theo
nhat ky ~/.tan-khuon-short/nhat-ky.jsonl, de video sau khong giong het video truoc. Muon co dinh: --kieu-tieu-de,
--kieu-phu-de, --lut.
Chay nhe: moi buoc mot tien trinh, uu tien thap (BelowNormal), ffmpeg -threads 2. Khong ghi de file vao.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import subprocess
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path

DAY = Path(__file__).resolve()
SKILL = DAY.parents[1]
PHONG_CACH_JSON = SKILL / "assets" / "khuon-short" / "phong-cach.json"
NHAT_KY = Path.home() / ".tan-khuon-short" / "nhat-ky.jsonl"
W, H = 1080, 1920
LUFS = -14.0
UU_TIEN_THAP = getattr(subprocess, "BELOW_NORMAL_PRIORITY_CLASS", 0)


def tim_script(*duong: str) -> Path:
    """Tim script cua skill khac: cung thu muc skills/ (repo, .claude/skills, .agents/skills) hoac goc repo."""
    for goc in DAY.parents:
        for p in (goc / Path(*duong), goc / "skills" / Path(*duong)):
            if p.exists():
                return p
    raise SystemExit(f"khong tim thay {'/'.join(duong)}")


def nap(ten: str):
    """Nap script motion-graphics-tan (bo_chu, banner_dai) de kiem chu truoc khi chay viec nang."""
    import importlib
    thu_muc = str(tim_script("motion-graphics-tan", "scripts", f"{ten}.py").parent)
    if thu_muc not in sys.path:
        sys.path.insert(0, thu_muc)
    return importlib.import_module(ten)


def mau_tieu_de(kieu: str) -> list[str]:
    return nap("bo_chu").manh_chu(kieu)


def kiem_chu(pc: dict, kieu_td: str | None, tieu_de: str | None, banner: str | None) -> list[str]:
    """Bat loi so manh chu ngay tu dau (truoc cat, whisper, render)."""
    loi = []
    if tieu_de and kieu_td:
        try:
            nap("bo_chu").doc_chu(kieu_td, tieu_de)
        except ValueError as e:
            loi.append(f"tieu de: {e}")
    if banner:
        try:
            nap("banner_dai").doc_chu(pc.get("banner", {}).get("loai", "tin-xa"), banner)
        except ValueError as e:
            loi.append(f"banner: {e}")
    return loi


def doc_phong_cach() -> dict[str, dict]:
    d = json.loads(PHONG_CACH_JSON.read_text(encoding="utf-8"))
    return {k: v for k, v in d.items() if not k.startswith("_")}


# ---------- xoay vong ----------

def doc_nhat_ky(p: Path = NHAT_KY) -> list[dict]:
    if not p.exists():
        return []
    ra = []
    for dong in p.read_text(encoding="utf-8").splitlines():
        try:
            ra.append(json.loads(dong))
        except json.JSONDecodeError:
            continue
    return ra


def chon_xoay(lua_chon: list[str], da_dung: list[str]) -> str:
    """Cai chua dung bao gio truoc (theo thu tu danh sach); het thi cai dung lau nhat."""
    for x in lua_chon:
        if x not in da_dung:
            return x
    lan_cuoi = {x: max(i for i, y in enumerate(da_dung) if y == x) for x in lua_chon}
    return min(lua_chon, key=lambda x: lan_cuoi[x])


def chon(pc_ten: str, pc: dict, nhat_ky: list[dict], ep: dict[str, str | None], so_manh: int | None = None,
         dem=None) -> dict[str, str | None]:
    """so_manh: so manh chu tieu de nguoi dung dua -> chi xoay giua cac kieu dung so manh do (dem(kieu) -> so manh)."""
    cu = [n for n in nhat_ky if n.get("phong_cach") == pc_ten]
    ra: dict[str, str | None] = {}
    for khoa in ("tieu_de", "phu_de", "lut"):
        ds = pc[khoa]
        if khoa == "tieu_de" and so_manh and dem:
            ds = [k for k in ds if dem(k) == so_manh] or ds
        ra[khoa] = ep.get(khoa) or chon_xoay(ds, [n.get(khoa) for n in cu])
    mau = pc.get("banner", {}).get("mau")
    ra["mau_banner"] = chon_xoay(mau, [n.get("mau_banner") for n in cu]) if mau else None
    return ra


def ghi_nhat_ky(muc: dict, p: Path = NHAT_KY) -> None:
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("a", encoding="utf-8") as f:
        f.write(json.dumps(muc, ensure_ascii=False) + "\n")


# ---------- ke hoach ----------

@dataclass
class Buoc:
    ten: str
    lenh: list[str]
    ra: Path
    ghi_chu: str = ""
    vao: Path | None = None


@dataclass
class KeHoach:
    buoc: list[Buoc] = field(default_factory=list)
    chon: dict = field(default_factory=dict)
    cuoi: Path | None = None
    do_dai: float | None = None


def van_tay(*phan: object) -> str:
    return hashlib.sha1(json.dumps([str(x) for x in phan], ensure_ascii=False).encode("utf-8")).hexdigest()[:8]


def ffprobe(p: Path) -> dict:
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,width,height:format=duration", "-of", "json",
                        str(p)], capture_output=True, text=True, encoding="utf-8", errors="replace")
    d = json.loads(r.stdout or "{}")
    v = next((s for s in d.get("streams", []) if s.get("codec_type") == "video"), {})
    return {"w": v.get("width"), "h": v.get("height"), "giay": float(d.get("format", {}).get("duration") or 0),
            "co_tieng": any(s.get("codec_type") == "audio" for s in d.get("streams", []))}


def py(script: Path, *tham: object) -> list[str]:
    return [sys.executable, str(script), *map(str, tham)]


def lap_ke_hoach(vao: Path, ra: Path, pc_ten: str, pc: dict, chon_: dict, a: argparse.Namespace, thong_tin: dict) -> KeHoach:
    kh = KeHoach(chon=chon_)
    lam = ra.with_suffix(".khuon")
    tu, den = a.tu or 0.0, a.den
    doc = bool(thong_tin["w"] and thong_tin["h"] and thong_tin["w"] < thong_tin["h"])
    het = min(den, thong_tin["giay"]) if den is not None and thong_tin["giay"] else (den if den is not None else thong_tin["giay"])
    kh.do_dai = het - tu
    try:
        moc = vao.stat().st_mtime_ns
    except OSError:
        moc = 0
    truoc = f"{vao.resolve()}@{moc}"

    def them(ten: str, duoi: str, lenh_fn, ghi_chu: str = "", *tham: object) -> Path:
        nonlocal truoc
        out = lam / f"{len(kh.buoc) + 1:02d}-{ten}-{van_tay(truoc, ten, *tham)}{duoi}"
        kh.buoc.append(Buoc(ten, lenh_fn(out), out, ghi_chu))
        truoc = out.name
        return out

    # 1 cat
    loc = f"scale={W}:{H}:force_original_aspect_ratio=decrease,pad={W}:{H}:(ow-iw)/2:(oh-ih)/2,setsar=1," if doc else ""
    cat_tham = ["-ss", f"{tu:g}"] + (["-to", f"{den:g}"] if den is not None else [])
    # clip khong co tieng: them tieng cam de cac buoc sau (tron, loudnorm) chay duoc; buoc kiem se bao "tieng cam"
    cam = [] if thong_tin.get("co_tieng", True) else ["-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-map", "0:v", "-map", "1:a",
                                                       "-shortest"]
    cur = them("cat", ".mp4", lambda o: ["ffmpeg", "-v", "error", "-y", "-threads", "2", *cat_tham, "-i", str(vao), *cam, "-vf",
                                          f"{loc}fps=30", "-c:v", "libx264", "-preset", "veryfast", "-crf", "17",
                                          "-c:a", "aac", "-b:a", "192k", "-ar", "48000", str(o)], "", tu, den, doc, bool(cam))
    # 2 khung doc
    if not doc:
        c = cur
        cur = them("khung", ".mp4", lambda o: py(tim_script("hieu-ung-video", "scripts", "khung_doc.py"), c, "-o", o,
                                                 "--khung", "9:16", "--rong", W))
    # 3 mo nen
    if pc.get("mo_nen"):
        c = cur
        cur = them("mo-nen", ".mp4", lambda o: py(tim_script("hieu-ung-video", "scripts", "mo_nen.py"), c, "-o", o,
                                                  "--muc", 12), "", 12)
    # 4 mau
    c, lut, manh = cur, chon_["lut"], pc.get("manh_lut", 0.7)
    cur = them("mau", ".mp4", lambda o: py(tim_script("tai-nguyen", "ap_lut.py"), c, o, "--lut", lut, "--manh", manh), lut, lut, manh)
    # 5 phu de
    c, kpd = cur, chon_["phu_de"]
    kb = Path(a.kich_ban).resolve() if a.kich_ban else None

    def lenh_pd(o: Path) -> list[str]:
        l_ = py(tim_script("bien-tap-video-thong-minh-song-ngu-tan", "scripts", "phu_de_kieu.py"), c, o.with_suffix(".ass"),
                "--kieu", kpd, "--khung", "9:16", "--ra-video", o)
        if a.tu_khoa:
            l_ += ["--tu-khoa", a.tu_khoa]
        return l_ + (["--kich-ban", str(kb)] if kb else [])
    kb_moc = kb.stat().st_mtime_ns if kb and kb.exists() else None
    cur = them("phu-de", ".mp4", lenh_pd, kpd, kpd, kb, kb_moc, a.tu_khoa)
    kh.buoc[-1].vao = c
    nen = cur
    # 6 tieu de, 7 banner (render .mov trong suot)
    lop: list[tuple[Path, float, float]] = []
    if a.tieu_de:
        kt, g = chon_["tieu_de"], a.giay_tieu_de
        d = them("tieu-de", "", lambda o: py(tim_script("motion-graphics-tan", "scripts", "bo_chu.py"), kt, "--chu", a.tieu_de,
                                             "--doc", "--dat", "tren", "--giay", g, "--ra", o), kt, kt, a.tieu_de, g)
        lop.append((d / f"chu-{kt}-doc.mov", a.luc_tieu_de, g))
    if a.banner:
        b = pc.get("banner", {})
        loai, g, mau = b.get("loai", "tin-xa"), a.giay_banner, chon_.get("mau_banner")

        def lenh_bn(o: Path) -> list[str]:
            l_ = py(tim_script("motion-graphics-tan", "scripts", "banner_dai.py"), loai, "--chu", a.banner, "--doc", "--giay", g,
                    "--ra", o)
            return l_ + (["--mau", mau] if mau else []) + (["--anh-nhan", a.anh_nhan] if a.anh_nhan else [])
        d = them("banner", "", lenh_bn, f"{loai} {mau or ''}".strip(), loai, a.banner, g, mau, a.anh_nhan)
        luc = a.luc_banner if a.luc_banner is not None else (a.luc_tieu_de + a.giay_tieu_de + 0.3 if a.tieu_de else 0.5)
        if a.luc_banner is None and kh.do_dai and luc + g > kh.do_dai:
            luc = max(0.5, kh.do_dai - g)   # video ngan: dua banner len som de hien du thoi gian
        lop.append((d / f"banner-{loai}-doc.mov", luc, g))
    # 8 tron
    nhac = Path(a.nhac).resolve() if a.nhac else None
    cuoi = them("tron", ".mp4", lambda o: lenh_tron(nen, lop, nhac, pc.get("nhac_db", -22), o, kh.do_dai), "",
                *[(str(p), t, g) for p, t, g in lop], nhac, pc.get("nhac_db"))
    kh.cuoi = cuoi
    return kh


def lenh_tron(nen: Path, lop: list[tuple[Path, float, float]], nhac: Path | None, nhac_db: float, ra: Path,
              do_dai: float | None) -> list[str]:
    vao = ["-i", str(nen)]
    for p, _, _ in lop:
        vao += ["-i", str(p)]
    if nhac:
        vao += ["-stream_loop", "-1", "-i", str(nhac)]
    f, v = [], "[0:v]"
    for i, (_, t, _) in enumerate(lop, 1):
        f.append(f"[{i}:v]setpts=PTS-STARTPTS+{t:g}/TB[l{i}]")
        f.append(f"{v}[l{i}]overlay=0:0:eof_action=pass[v{i}]")
        v = f"[v{i}]"
    am = ["[0:a]asplit=2[g][gs]" if nhac else "[0:a]anull[g]"]
    tron = ["[g]"]
    for i, (_, t, _) in enumerate(lop, 1):
        ms = int(t * 1000)
        am.append(f"[{i}:a]adelay={ms}|{ms},volume=0.5[s{i}]")
        tron.append(f"[s{i}]")
    if nhac:
        n = len(lop) + 1
        am.append(f"[{n}:a]volume={nhac_db}dB[m]")
        am.append("[m][gs]sidechaincompress=threshold=0.03:ratio=8:attack=20:release=400[md]")
        tron.append("[md]")
    am.append(f"{''.join(tron)}amix=inputs={len(tron)}:duration=first:normalize=0,"
              f"loudnorm=I={LUFS:g}:TP=-1.5:LRA=11,aresample=48000[a]")
    loc = ";".join(f + am) if f else ";".join(am)
    map_v = v if lop else "0:v"
    lenh = ["ffmpeg", "-v", "error", "-y", "-threads", "2", *vao, "-filter_complex", loc, "-map", map_v, "-map", "[a]",
            "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
            "-movflags", "+faststart"]
    if do_dai:
        lenh += ["-t", f"{do_dai:.3f}"]
    return lenh + [str(ra)]


# ---------- chay + kiem ----------

def do_to(p: Path) -> float | None:
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-threads", "2", "-i", str(p), "-vn", "-af", "ebur128", "-f", "null", "-"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    m = re.findall(r"I:\s+(-?[\d.]+) LUFS", r.stderr)
    return float(m[-1]) if m else None


def kiem(p: Path, do_dai: float | None) -> list[str]:
    loi = []
    if not p.exists():
        return [f"khong co file {p}"]
    t = ffprobe(p)
    if (t["w"], t["h"]) != (W, H):
        loi.append(f"kich thuoc {t['w']}x{t['h']}, can {W}x{H}")
    if do_dai and abs(t["giay"] - do_dai) > 0.5:
        loi.append(f"dai {t['giay']:.2f}s, can {do_dai:.2f}s")
    if not t["co_tieng"]:
        loi.append("khong co tieng")
    else:
        lu = do_to(p)
        if lu is None or lu < -60:
            loi.append("tieng cam")
        elif abs(lu - LUFS) > 1.5:
            loi.append(f"do to {lu:.1f} LUFS, can {LUFS:g} +-1,5")
    return loi


def khong_co_loi(loi_json: Path) -> bool:
    """whisper da nghe xong ma khong ra chu nao (doan chi co nhac, tieng hien truong)."""
    if not loi_json.exists():
        return False
    try:
        d = json.loads(loi_json.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return False
    doan = d.get("segments", []) if isinstance(d, dict) else d
    return not any(str(x.get("text", "")).strip() for x in doan)


def chay(kh: KeHoach) -> list[tuple[str, str, float]]:
    """Chay tung buoc; buoc co ket qua roi thi bo qua. Tra ve (buoc, 'lam'|'dung lai', giay)."""
    nk = []
    for b in kh.buoc:
        if b.ra.exists() and (b.ra.is_dir() and any(b.ra.glob("*.mov")) or b.ra.is_file() and b.ra.stat().st_size > 0):
            nk.append((b.ten, "dung lai", 0.0))
            print(f"[{b.ten}] da co, dung lai: {b.ra.name}")
            continue
        b.ra.parent.mkdir(parents=True, exist_ok=True)
        print(f"[{b.ten}] dang lam {b.ghi_chu}".rstrip())
        t0 = time.time()
        r = subprocess.run(b.lenh, creationflags=UU_TIEN_THAP)
        if r.returncode and b.ten == "phu-de" and b.vao and khong_co_loi(b.ra.with_suffix(".loi.json")):
            print("[phu-de] doan nay khong co loi noi: bo qua phu de")
            shutil.copyfile(b.vao, b.ra)
            nk.append((b.ten, "bo qua (khong co loi)", time.time() - t0))
            continue
        if r.returncode:
            raise SystemExit(f"[{b.ten}] loi (ma {r.returncode}). Lenh: {' '.join(b.lenh)}")
        nk.append((b.ten, "lam", time.time() - t0))
    return nk


def lenh_chup_kiem(video: Path, ra: Path, do_dai: float, n: int = 6) -> list[str]:
    """6 khung deu nhau ghep ngang. Doc video MOT lan (doc mot file nhieu lan -i co the treo ffmpeg)."""
    return ["ffmpeg", "-v", "error", "-y", "-threads", "2", "-i", str(video), "-vf",
            f"fps={n / do_dai:.5f},scale=270:480,setsar=1,tile={n}x1", "-frames:v", "1", "-q:v", "3", str(ra)]


def chup_kiem(video: Path, ra: Path, do_dai: float) -> None:
    subprocess.run(lenh_chup_kiem(video, ra, do_dai), check=True)
    print("anh kiem ->", ra)


def main(argv: list[str] | None = None) -> int:
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass
    bo = doc_phong_cach()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("vao", nargs="?")
    ap.add_argument("-o", "--ra")
    ap.add_argument("--phong-cach", choices=list(bo))
    ap.add_argument("--tu", type=float)
    ap.add_argument("--den", type=float)
    ap.add_argument("--tieu-de", help="cac manh chu tieu de, ngan bang | (bo trong = khong co tieu de)")
    ap.add_argument("--banner", help="cac dong banner, ngan bang | (bo trong = khong co banner)")
    ap.add_argument("--anh-nhan", help="banner tin-xa: anh cua kenh chay trong o trai, ngan bang dau phay")
    ap.add_argument("--nhac", help="file nhac nen (tu dong ha xuong khi co giong)")
    ap.add_argument("--kich-ban", help="file .txt loi dung de sua chu phu de")
    ap.add_argument("--tu-khoa", help="tu nhan manh trong phu de, ngan bang dau phay")
    ap.add_argument("--kieu-tieu-de")
    ap.add_argument("--kieu-phu-de")
    ap.add_argument("--lut")
    ap.add_argument("--luc-tieu-de", type=float, default=0.3)
    ap.add_argument("--giay-tieu-de", type=float, default=3.5)
    ap.add_argument("--luc-banner", type=float)
    ap.add_argument("--giay-banner", type=float, default=6)
    ap.add_argument("--anh-kiem", help="chup 6 khung ban cuoi vao anh nay")
    ap.add_argument("--xem", action="store_true", help="in ke hoach + lenh, khong chay")
    ap.add_argument("--ds", action="store_true")
    a = ap.parse_args(argv)

    if a.ds:
        for k, v in bo.items():
            print(f"{k:26} {v['mo_ta']}")
            print(f"{'':26} tieu de: {', '.join(v['tieu_de'])} | phu de: {', '.join(v['phu_de'])} | LUT: {', '.join(v['lut'])}")
        return 0
    if not (a.vao and a.ra and a.phong_cach):
        ap.error("can vao, -o va --phong-cach (hoac --ds)")
    vao, ra = Path(a.vao).resolve(), Path(a.ra).resolve()
    if not vao.exists():
        ap.error(f"khong co file {vao}")
    if vao == ra:
        ap.error("khong ghi de file vao")
    if a.tu is not None and a.den is not None and a.den <= a.tu:
        ap.error("--den phai lon hon --tu")
    pc = bo[a.phong_cach]
    for khoa, gt in (("tieu_de", a.kieu_tieu_de), ("phu_de", a.kieu_phu_de)):
        if gt and gt not in pc[khoa]:
            print(f"luu y: {gt} khong nam trong danh sach {khoa} cua {a.phong_cach}, van dung theo y anh")
    ep = {"tieu_de": a.kieu_tieu_de, "phu_de": a.kieu_phu_de, "lut": a.lut}
    so_manh = len(a.tieu_de.split("|")) if a.tieu_de else None
    chon_ = chon(a.phong_cach, pc, doc_nhat_ky(), ep, so_manh, lambda k: len(mau_tieu_de(k)))
    loi_chu = kiem_chu(pc, chon_["tieu_de"], a.tieu_de, a.banner)
    if loi_chu:
        goi_y = "\n".join(f"  {k:12} {'|'.join(m.replace('|', '/') for m in mau_tieu_de(k))}" for k in pc["tieu_de"])
        ap.error("; ".join(loi_chu) + f"\nCac kieu tieu de cua {a.phong_cach} va so manh mau:\n{goi_y}")
    kh = lap_ke_hoach(vao, ra, a.phong_cach, pc, chon_, a, ffprobe(vao))
    if kh.do_dai and kh.do_dai > 90:
        print(f"luu y: dai {kh.do_dai:.0f}s, video ngan nen duoi 60s")

    print(f"Phong cach {a.phong_cach}: tieu de {chon_['tieu_de']}, phu de {chon_['phu_de']}, LUT {chon_['lut']}"
          + (f", banner {chon_['mau_banner']}" if chon_.get("mau_banner") else ""))
    if a.xem:
        for b in kh.buoc:
            co = "da co" if b.ra.exists() else "se lam"
            print(f"  [{b.ten}] {co} -> {b.ra.name}\n      {' '.join(b.lenh)}")
        print(f"  ban cuoi -> {ra}")
        return 0

    t0 = time.time()
    nk = chay(kh)
    shutil.copyfile(kh.cuoi, ra)
    loi = kiem(ra, kh.do_dai)
    if a.anh_kiem and kh.do_dai:
        chup_kiem(ra, Path(a.anh_kiem).resolve(), kh.do_dai)
    ghi_nhat_ky({"luc": time.strftime("%Y-%m-%d %H:%M"), "phong_cach": a.phong_cach, **chon_, "ra": str(ra),
                 "giay_dung": round(time.time() - t0, 1), "loi": loi})
    for ten, tt, g in nk:
        print(f"  {ten:8} {tt}{f' {g:.0f}s' if g else ''}")
    print("KIEM:", "DAT" if not loi else "CHUA DAT - " + "; ".join(loi))
    print("->", ra)
    return 0 if not loi else 1


if __name__ == "__main__":
    raise SystemExit(main())

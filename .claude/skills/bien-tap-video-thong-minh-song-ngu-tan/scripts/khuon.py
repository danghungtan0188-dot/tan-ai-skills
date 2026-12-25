"""Dung video tu MOT file Excel -- khong can AI. Khuon lay tu video "Tri an thuong binh" 23/12/2026.

    python khuon.py tao     kenh/du-an/<ten>          # tao thu muc + du-an.xlsx mau (dien Excel roi chay tiep)
    python khuon.py kiem    kenh/du-an/<ten>          # kiem Excel: thieu clip, thieu giong, sai loai... (khong ghi gi)
    python khuon.py giong   kenh/du-an/<ten> [--xem]  # doc giong cau nao chua co (media/giong/doan-XX.wav)
    python khuon.py lich    kenh/du-an/<ten>          # tinh giay tung canh -> lich.json, in bang
    python khuon.py do-hoa  kenh/du-an/<ten> [--xem]  # ve chu khoa, banner ten, bo chu CapCut chua co
    python khuon.py dung    kenh/du-an/<ten> [v1 s1] [--xem] [--lai]   # dung canh chua co (hoac canh chi ten)
    python khuon.py khung   kenh/du-an/<ten> v1:2.5,s1:1    # xuat anh 1 khung de xem truoc (thu/khung-v1-2.5.jpg)
    python khuon.py tron    kenh/du-an/<ten> [--xem]  # tron tieng -> ra/tieng.wav (-14 LUFS)
    python khuon.py ghep    kenh/du-an/<ten> [--xem] [--ra file.mp4]
    python khuon.py tat-ca  kenh/du-an/<ten> [--xem]  # kiem -> lich -> do-hoa -> dung -> tron -> ghep

Moi buoc chay nhe (uu tien thap, mot viec nang mot luc, nghi 4 s giua cac canh). Loi in tieng Viet, ghi ro canh / dong Excel.
Exit 0 = dat; 1 = co loi.
"""
from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from khuon_dung import bang  # noqa: E402

TEN_EXCEL = "du-an.xlsx"


def _thap():
    if sys.platform == "win32":
        import ctypes
        ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x00004000)


def _do_dai(p: Path) -> float:
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)]))


def tao(du_an: Path) -> int:
    x = du_an / TEN_EXCEL
    if x.exists():
        print(f"Đã có {x}, không ghi đè."); return 1
    for d in ("clip", "media/giong", "media/nhac", "dh", "ra"):
        (du_an / d).mkdir(parents=True, exist_ok=True)
    bang.tao_mau(x)
    print(f"Đã tạo {x}\nBước tiếp: chép clip vào {du_an / 'clip'}, điền 3 trang Excel (Chung, Lời đọc, Cảnh), rồi chạy kiem.")
    return 0


def kiem(du_an: Path, cfg=None, can_giong=True) -> int:
    cfg = cfg or bang.doc(du_an / TEN_EXCEL)
    loi = bang.kiem(cfg, du_an)
    if not can_giong:
        loi = [x for x in loi if "thiếu giọng" not in x]
    for x in loi:
        print("  LỖI", x)
    print(f"Excel: {len(cfg['muc'])} cảnh, {len(cfg['pd'])} câu lời đọc. "
          + ("ĐẠT" if not loi else f"{len(loi)} lỗi -> sửa Excel rồi chạy lại kiem"))
    return 1 if loi else 0


def giong(du_an: Path, xem=False) -> int:
    cfg = bang.doc(du_an / TEN_EXCEL)
    sy = bang_tim("skills") / "tan-giong-doc-ban-tin" / "scripts" / "synthesize.py"
    ten_giong = cfg["chung"].get("giong") or "hung-tan-chan-that"
    them = (cfg["chung"].get("giong_them") or "").split()
    thieu = [n for n in sorted(cfg["pd"]) if not bang.file_giong(du_an, n, cfg["chung"]).exists()]
    print(f"Giọng {ten_giong}: {len(thieu)} câu chưa có" + (f" ({', '.join(map(str, thieu))})" if thieu else ""))
    if xem or not thieu:
        return 0
    tam = du_an / "media" / "_cau"
    tam.mkdir(parents=True, exist_ok=True)
    for n in thieu:
        f = bang.file_giong(du_an, n, cfg["chung"])
        (tam / f"cau-{n:02d}.txt").write_text(cfg["pd"][n], encoding="utf-8")
        subprocess.run([sys.executable, "-X", "utf8", str(sy), "--input", str(tam / f"cau-{n:02d}.txt"), "--voice", ten_giong,
                        "--out-dir", str(f.parent), "--out-name", f.stem, "--no-mp3", *them], check=True)
        print(f"  xong câu {n} -> {f.name}", flush=True)
        time.sleep(3)
    return 0


def bang_tim(ten: str) -> Path:
    from khuon_dung.hinh import _tim_len
    return _tim_len(ten)


def lich(du_an: Path, in_bang=True) -> int:
    cfg = bang.doc(du_an / TEN_EXCEL)
    if kiem(du_an, cfg):
        return 1
    L = bang.lap_lich(cfg, lambda n: _do_dai(bang.file_giong(du_an, n, cfg["chung"])))
    bang.ghi_lich(du_an, L)
    if in_bang:
        for m in L["muc"]:
            print(f"  {m['id']:>5} {bang.TEN_LOAI[m['loai']]:<10} {m['t0']:7.2f} s  +{m['dai']:5.2f} s")
    print(f"lich.json: {len(L['muc'])} cảnh, tổng {L['tong'] // 60:.0f} phút {L['tong'] % 60:04.1f} giây")
    return 0


def do_hoa(du_an: Path, xem=False) -> int:
    from khuon_dung import do_hoa as dh, hinh
    da = hinh.nap(du_an)
    lop = dh.ve_lop(da, xem=xem)
    print(f"chữ khóa / thẻ riêng {'sẽ vẽ' if xem else 'đã vẽ'}: {len(lop)} lớp")
    xong = dh.ve_dong(da, xem=xem)
    if not xem:
        print(f"banner / bộ chữ đã làm: {len(xong)} file")
    return 0


def dung(du_an: Path, ids: list[str], xem=False, lai=False) -> int:
    from khuon_dung import hinh
    da = hinh.nap(du_an)
    M = {m["id"]: m for m in da.L["muc"]}
    sai = [i for i in ids if i not in M]
    if sai:
        print("Không có cảnh:", ", ".join(sai)); return 1
    ids = ids or [m["id"] for m in da.L["muc"] if lai or not (da.RA / f"{m['id']}.mp4").exists()]
    if xem:
        for i in ids:
            print(f"  sẽ dựng {i} ({bang.TEN_LOAI[M[i]['loai']]}, {M[i]['dai']} s)")
        return 0
    for i in ids:
        t0 = time.time()
        out, k = hinh.render(M[i])
        print(f"  xong {i}: {k} khung, {time.time() - t0:.0f} s", flush=True)
        time.sleep(4)
    return 0


def khung(du_an: Path, spec: str) -> int:
    import cv2
    from khuon_dung import hinh
    da = hinh.nap(du_an)
    M = {m["id"]: m for m in da.L["muc"]}
    for s in spec.split(","):
        i, t = s.split(":")
        g = hinh.mot_khung(M[i], float(t))
        p = du_an / "thu" / f"khung-{i}-{t}.jpg"
        p.parent.mkdir(exist_ok=True)
        cv2.imwrite(str(p), g, [cv2.IMWRITE_JPEG_QUALITY, 92])
        print(p)
    return 0


def main(argv: list[str] | None = None) -> int:
    for _s in (sys.stdout, sys.stderr):
        try:
            _s.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("viec", choices=["tao", "kiem", "giong", "lich", "do-hoa", "dung", "khung", "tron", "ghep", "tat-ca"])
    ap.add_argument("du_an", type=Path)
    ap.add_argument("them", nargs="*", help="dung: ma canh; khung: v1:2.5,s1:1")
    ap.add_argument("--xem", action="store_true", help="chay kho: in se lam gi, khong ghi / khong render")
    ap.add_argument("--lai", action="store_true", help="dung: dung lai ca canh da co")
    ap.add_argument("--ra", type=Path, help="ghep: duong dan mp4 cuoi")
    a = ap.parse_args(argv)
    du_an = a.du_an.resolve()
    if a.viec == "tao":
        return tao(du_an)
    if not (du_an / TEN_EXCEL).exists():
        print(f"Chưa có {du_an / TEN_EXCEL}. Chạy: python khuon.py tao {a.du_an}"); return 1
    _thap()
    from khuon_dung import tieng
    if a.viec == "kiem":
        return kiem(du_an)
    if a.viec == "giong":
        return giong(du_an, a.xem)
    if a.viec == "lich":
        return lich(du_an)
    if a.viec in ("do-hoa", "dung", "khung", "tron", "ghep") and not (du_an / "lich.json").exists():
        print("Chưa có lich.json. Chạy lich trước."); return 1
    if a.viec == "do-hoa":
        return do_hoa(du_an, a.xem)
    if a.viec == "dung":
        return dung(du_an, a.them, a.xem, a.lai)
    if a.viec == "khung":
        return khung(du_an, ",".join(a.them))
    if a.viec == "tron":
        out = tieng.tron(du_an, a.xem)
        print("->", out) if out else None
        return 0
    if a.viec == "ghep":
        out = tieng.ghep(du_an, a.ra, a.xem)
        print("->", out) if out else None
        return 0
    # tat-ca
    if a.xem:
        rc = kiem(du_an, can_giong=False)
        print("Sẽ chạy: giong -> lich -> do-hoa -> dung -> tron -> ghep")
        return rc
    for buoc in (lambda: giong(du_an), lambda: lich(du_an, False), lambda: do_hoa(du_an), lambda: dung(du_an, [])):
        if buoc():
            return 1
    tieng.tron(du_an)
    out = tieng.ghep(du_an, a.ra)
    print("XONG ->", out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

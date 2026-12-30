"""Nhan ra cho da sua trong Excel de lam lai DUNG phan do -- sua Excel xong bam "Lam het" la du.

- Giong: canh file doan-XX.wav luu doan-XX.txt (giong + cau da doc). Cau doi chu / doi giong -> doc lai.
- Do hoa: lop chu khoa luu ma noi dung (lop/noi-dung.json); banner/bo chu tu tao luu <file>.lenh.txt.
- Canh: ra/doan/<id>.van-tay luu dau van tay cua dong Excel + cau + file do hoa + giong ma canh dung toi.
File cu chua co dau van tay (du an lam truoc ban nay) duoc coi la chua doi, khong dung lai ca loat.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

from . import bang

CHUNG_ANH_HUONG_HINH = ("thu_muc_clip", "logo", "the_mo", "chu_the_mo", "the_ket", "clip_sang", "ten_giu", "so_am", "mau",
                        "do_hoa")


def ma_bam(x) -> str:
    return hashlib.sha1(json.dumps(x, sort_keys=True, ensure_ascii=False, default=str).encode("utf-8")).hexdigest()[:16]


# ---------- giong ----------
def _ghi_chu_giong(cfg: dict, n: int) -> str:
    return f"{cfg['chung'].get('giong') or 'hung-tan-chan-that'} {cfg['chung'].get('giong_them') or ''}".strip() + "\n" + cfg["pd"][n]


def cau_can_doc(cfg: dict, goc: Path) -> list[tuple[int, str]]:
    """[(so cau, ly do)]: chua co file giong, hoac chu/giong da doi so voi lan doc truoc."""
    ra = []
    for n in sorted(cfg["pd"]):
        f = bang.file_giong(goc, n, cfg["chung"])
        if not f.exists():
            ra.append((n, "chưa có"))
            continue
        ghi = f.with_suffix(".txt")
        if ghi.exists() and ghi.read_text(encoding="utf-8") != _ghi_chu_giong(cfg, n):
            ra.append((n, "đã sửa chữ hoặc đổi giọng"))
    return ra


def da_doc(cfg: dict, goc: Path, n: int) -> None:
    bang.file_giong(goc, n, cfg["chung"]).with_suffix(".txt").write_text(_ghi_chu_giong(cfg, n), encoding="utf-8")


# ---------- lop chu khoa ----------
def lop_can_ve(D: dict, thu_muc: Path) -> dict:
    """Lop chua co PNG, hoac noi dung (chu) da doi so voi lan ve truoc."""
    nd = _doc_json(thu_muc / "noi-dung.json")
    meta = _doc_json(thu_muc / "lop.json")
    return {k: h for k, h in D.items()
            if k not in meta or not (thu_muc / f"{k}.png").exists() or (k in nd and nd[k] != ma_bam(h))}


def da_ve(D: dict, thu_muc: Path) -> None:
    p = thu_muc / "noi-dung.json"
    nd = _doc_json(p)
    nd.update({k: ma_bam(h) for k, h in D.items()})
    p.write_text(json.dumps(nd, indent=0, sort_keys=True), encoding="utf-8")


# ---------- banner / bo chu tu tao ----------
def _ghi_lenh(dich: Path) -> Path:
    return dich.with_name(dich.name + ".lenh.txt")


def dong_can_lam(dich: Path, lenh: list[str]) -> bool:
    """Chua co file, hoac file do khuon tao truoc day voi chu/kieu khac. File nguoi dung tu dat (khong co .lenh.txt): giu."""
    if not dich.exists():
        return True
    g = _ghi_lenh(dich)
    return g.exists() and g.read_text(encoding="utf-8") != ma_bam(lenh[3:-2])  # bo python/duong dan tam


def da_lam_dong(dich: Path, lenh: list[str]) -> None:
    _ghi_lenh(dich).write_text(ma_bam(lenh[3:-2]), encoding="utf-8")


# ---------- canh ----------
def _moc(p: Path) -> float | None:
    return round(p.stat().st_mtime, 2) if p.exists() else None


def van_tay(m: dict, L: dict, da, bo: tuple = ("t0", "dong")) -> str:
    """Moi thu ma hinh cua canh phu thuoc: dong Excel (tru t0 = vi tri trong video, dong = so dong Excel: xoa/them
    dong o tren lam so dong doi ma hinh giong het), chu cac cau, muc Chung lien quan, file do hoa, giong."""
    from . import hinh
    mm = {k: v for k, v in m.items() if k not in bo}
    files = sorted(da.DH.glob(f"lop/k_{m['id']}_*.png"))
    if m.get("banner") or m.get("ban_tep"):
        files.append(hinh.tep_banner(m))
    if m.get("bochu"):
        files.append(hinh.tep_bo_chu(m))
    files += [bang.file_giong(da.goc, n, L.get("chung", {})) for n in m.get("cau", [])]
    if m.get("the_3d"):
        files.append(da.duong(m["the"]))
    if (da.goc / "the_rieng.py").exists() and m.get("the"):
        files.append(da.goc / "the_rieng.py")
    nhan = bang.nhan_giong_ai(L.get("chung", {}), L.get("pd", {})) if m["loai"] == "l" else ""
    return ma_bam({**({"nhan_ai": nhan} if nhan else {}), "muc": mm, "cau": [L["pd"].get(str(n), L["pd"].get(n)) for n in m.get("cau", [])],
                   "chung": {k: L.get("chung", {}).get(k) for k in CHUNG_ANH_HUONG_HINH},
                   "tep": [(f.name, _moc(f)) for f in files]})


def canh_can_dung(L: dict, da) -> list[tuple[str, str]]:
    ra = []
    for m in L["muc"]:
        mp4 = da.RA / f"{m['id']}.mp4"
        vt = da.RA / f"{m['id']}.van-tay"
        if not mp4.exists():
            ra.append((m["id"], "chưa có"))
        # van tay cu (truoc 26/12) con tinh ca so dong Excel: van nhan, khong dung lai ca video
        elif vt.exists() and vt.read_text(encoding="utf-8") not in (van_tay(m, L, da), van_tay(m, L, da, ("t0",))):
            ra.append((m["id"], "đã sửa"))
    return ra


def da_dung(m: dict, L: dict, da) -> None:
    (da.RA / f"{m['id']}.van-tay").write_text(van_tay(m, L, da), encoding="utf-8")


def _doc_json(p: Path) -> dict:
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}

"""Sua du-an.xlsx bang nut (cua so Chinh sua) -- khong can mo Excel.

Doc / ghi tung dong trang Canh va tung cau trang Loi doc, chi ghi GIA TRI o (giu mau, o chon, kiem so cua mau Excel).
Moi lan luu: chep ban cu vao ra/sao-luu/ (Hoan tac lay lai ban gan nhat). File dang mo trong Excel/WPS -> bao ro.
"""
from __future__ import annotations

import re
import shutil
import time
from pathlib import Path

from khuon_dung import bang

KHOA = [k for k, _, _ in bang.COT]
TEN = {k: h for k, h, _ in bang.COT}
GOI_Y = {k: g for k, _, g in bang.COT}
SO = {"vao", "toc", "z0", "z1", "cx", "cy", "dai", "ra", "ban_t"}
SO_NGUYEN = {"ban_dy", "mo_vao", "mo_ra"}
DAU_MA = {"mo-nhanh": "h", "the-mo": "mo", "loi-binh": "v", "the": "t", "tieng-that": "s", "ket": "ket"}
GIU_SAO_LUU = 30


# ---------- doc ----------
def doc_dong(x: Path) -> list[dict]:
    """Moi dong trang Canh (tu dong 3, bo dong trong) -> dict khoa COT -> gia tri (None = trong)."""
    from openpyxl import load_workbook
    ws = load_workbook(x, data_only=True)["Cảnh"]
    ra = []
    for r in ws.iter_rows(min_row=3, max_col=len(KHOA), values_only=True):
        d = {k: (None if v in ("", None) else v) for k, v in zip(KHOA, list(r) + [None] * len(KHOA))}
        if any(v is not None for v in d.values()):
            ra.append(d)
    return ra


def doc_loi(x: Path) -> dict[int, str]:
    return bang.doc(x)["pd"]


def nhom(dong: list[dict]) -> list[list[int]]:
    """Gom dong thanh canh: dong co Ma + cac dong noi tiep (Ma trong) ngay duoi."""
    ra: list[list[int]] = []
    for i, d in enumerate(dong):
        if d.get("id") not in (None, "") or not ra:
            ra.append([i])
        else:
            ra[-1].append(i)
    return ra


# ---------- doi gia tri o nhap ----------
def gia_tri(k: str, s) -> object:
    """Chu go trong o nhap -> gia tri ghi Excel. Sai so -> ValueError tieng Viet."""
    if s is None:
        return None
    if isinstance(s, (int, float)) and not isinstance(s, bool):
        return s
    s = str(s).strip()
    if s == "":
        return None
    if k in SO or k in SO_NGUYEN:
        try:
            v = float(s.replace(",", "."))
        except ValueError:
            raise ValueError(f"{TEN[k]}: phải là số (đang gõ '{s}')") from None
        if k in SO_NGUYEN:
            if v != int(v):
                raise ValueError(f"{TEN[k]}: phải là số nguyên (đang gõ '{s}')")
            return int(v)
        return int(v) if v == int(v) and k in ("vao", "ra", "dai") and "." not in s and "," not in s else v
    if k == "cau":
        so = [x for x in re.split(r"[;,\s]+", s) if x]
        if not all(x.isdigit() for x in so):
            raise ValueError(f"Câu: gõ số câu, nhiều câu ngăn bằng dấu ; (đang gõ '{s}')")
        return int(so[0]) if len(so) == 1 else ";".join(so)
    return s


def chu_o(v) -> str:
    """Gia tri Excel -> chu hien trong o nhap."""
    if v is None:
        return ""
    if isinstance(v, float) and v == int(v):
        return str(int(v))
    return str(v)


# ---------- thao tac canh ----------
def ma_moi(dong: list[dict], loai: str) -> str:
    dau = DAU_MA.get(loai, "c")
    co = {str(d.get("id")) for d in dong if d.get("id")}
    if dau in ("mo", "ket") and dau not in co:
        return dau
    n = 1
    while f"{dau}{n}" in co:
        n += 1
    return f"{dau}{n}"


def them_canh(dong: list[dict], sau: int | None, loai: str) -> tuple[list[dict], int]:
    """Them canh moi sau canh so `sau` (None = cuoi). Tra (dong moi, so thu tu canh moi)."""
    g = nhom(dong)
    d = {k: None for k in KHOA}
    d.update(id=ma_moi(dong, loai), loai=loai)
    if loai in ("mo-nhanh",):
        d.update(dai=2, toc=1, z0=1, z1=1.1, cx=0.5, cy=0.5, vao=0)
    elif loai in ("the-mo", "ket"):
        d.update(dai=6 if loai == "the-mo" else 5)
    elif loai == "loi-binh":
        d.update(vao=0, toc=0.7, z0=1, z1=1.08, cx=0.5, cy=0.4)
    elif loai == "tieng-that":
        d.update(vao=0, ra=5)
    vi = len(dong) if sau is None or sau >= len(g) - 1 else g[sau + 1][0]
    moi = dong[:vi] + [d] + dong[vi:]
    return moi, (len(g) if sau is None else sau + 1)


def them_clip(dong: list[dict], canh: int) -> list[dict]:
    """Them 1 clip noi tiep (dong Ma trong) vao cuoi canh."""
    g = nhom(dong)
    goc = dong[g[canh][0]]
    d = {k: None for k in KHOA}
    d.update(clip=goc.get("clip"), vao=0, toc=goc.get("toc"), z0=goc.get("z0"), z1=goc.get("z1"),
             cx=goc.get("cx"), cy=goc.get("cy"))
    vi = g[canh][-1] + 1
    return dong[:vi] + [d] + dong[vi:]


def nhan_doi(dong: list[dict], canh: int) -> tuple[list[dict], int]:
    g = nhom(dong)
    ban = [dict(dong[i]) for i in g[canh]]
    ban[0]["id"] = ma_moi(dong, str(ban[0].get("loai") or ""))
    vi = g[canh][-1] + 1
    return dong[:vi] + ban + dong[vi:], canh + 1


def xoa(dong: list[dict], canh: int, dong_con: int | None = None) -> list[dict]:
    """Xoa ca canh, hoac chi 1 clip noi tiep (dong_con = 1, 2... trong canh)."""
    g = nhom(dong)[canh]
    bo = {g[dong_con]} if dong_con else set(g)
    return [d for i, d in enumerate(dong) if i not in bo]


def doi_cho(dong: list[dict], canh: int, buoc: int) -> tuple[list[dict], int]:
    """Dua canh len (-1) / xuong (+1), ca cac clip noi tiep di theo."""
    g = nhom(dong)
    j = canh + buoc
    if not 0 <= j < len(g):
        return dong, canh
    thu_tu = list(range(len(g)))
    thu_tu[canh], thu_tu[j] = thu_tu[j], thu_tu[canh]
    return [dong[i] for c in thu_tu for i in g[c]], j


# ---------- ghi ----------
def _kiem_mo(x: Path) -> None:
    try:
        with open(x, "r+b"):
            pass
    except PermissionError:
        raise RuntimeError("File du-an.xlsx đang mở trong Excel/WPS -> lưu và đóng file đó rồi bấm Lưu lại") from None


def sao_luu(x: Path) -> Path:
    tm = x.parent / "ra" / "sao-luu"
    tm.mkdir(parents=True, exist_ok=True)
    p = tm / f"du-an-{time.strftime('%Y%m%d-%H%M%S')}.xlsx"
    n = 1
    while p.exists():
        p = tm / f"du-an-{time.strftime('%Y%m%d-%H%M%S')}-{n}.xlsx"
        n += 1
    shutil.copy2(x, p)
    for cu in sorted(tm.glob("du-an-*.xlsx"))[:-GIU_SAO_LUU]:
        cu.unlink(missing_ok=True)
    return p


def doc_chung(x: Path) -> dict[str, str]:
    return bang.doc(x)["chung"]


def luu(x: Path, dong: list[dict] | None = None, loi: dict[int, str] | None = None,
        chung: dict[str, str] | None = None) -> Path:
    """Ghi gia tri vao du-an.xlsx (giu giao dien). Tra file sao luu ban truoc."""
    from openpyxl import load_workbook
    _kiem_mo(x)
    bk = sao_luu(x)
    wb = load_workbook(x)
    if dong is not None:
        ws = wb["Cảnh"]
        het = max(ws.max_row, 3 + len(dong))
        for r in range(3, het + 1):
            for j, k in enumerate(KHOA, start=1):
                ws.cell(r, j).value = dong[r - 3].get(k) if r - 3 < len(dong) else None
    if loi is not None:
        ws = wb["Lời đọc"]
        so = sorted(loi)
        het = max(ws.max_row, 1 + len(so))
        for i, r in enumerate(range(2, het + 1)):
            ws.cell(r, 1).value = so[i] if i < len(so) else None
            ws.cell(r, 2).value = loi[so[i]] if i < len(so) else None
            if ws.cell(r, 3).value is None:  # dong moi ngoai vung mau: them cong thuc dem chu / giay
                ws.cell(r, 3).value = f'=IF(B{r}="","",LEN(TRIM(B{r}))-LEN(SUBSTITUTE(TRIM(B{r})," ",""))+1)'
                ws.cell(r, 4).value = f'=IF(B{r}="","",ROUND(C{r}/3.7,1))'
    if chung is not None:  # trang Chung: cot B = gia tri, cot D (an) = khoa
        ws = wb["Chung"]
        for r in range(2, ws.max_row + 1):
            k = ws.cell(r, 4).value
            if k in chung:
                v = str(chung[k] or "").strip()
                ws.cell(r, 2).value = v or None
    wb.save(x)
    return bk


def hoan_tac(x: Path) -> Path | None:
    """Lay lai ban sao luu gan nhat (bo ban do di de bam tiep thi lui them). None = khong con gi de hoan tac."""
    ds = sorted((x.parent / "ra" / "sao-luu").glob("du-an-*.xlsx"))
    if not ds:
        return None
    _kiem_mo(x)
    shutil.copy2(ds[-1], x)
    ds[-1].unlink()
    return ds[-1]


def loi_cua_canh(x: Path, ma: str) -> list[str]:
    """Loi Kiem Excel cua mot canh (bo loi 'thieu giong': Lam het tu doc)."""
    cfg = bang.doc(x)
    return [m for m in bang.kiem(cfg, x.parent) if "thiếu giọng" not in m and (f"cảnh {ma} " in m or m.startswith(f"{ma}:"))]


def loi_chung(x: Path) -> list[str]:
    """Loi Kiem cua trang Chung (logo, the mo/ket, nhac... khong thay)."""
    return [m for m in bang.kiem(bang.doc(x), x.parent) if m.startswith("Chung")]

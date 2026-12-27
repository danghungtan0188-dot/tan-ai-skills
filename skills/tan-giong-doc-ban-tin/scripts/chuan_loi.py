#!/usr/bin/env python3
"""Chuan hoa kich ban TRUOC khi may doc: doi so, ngay, viet tat thanh chu; che cau dai thanh ve ngan; chi ra cho may de doc sai.

    python chuan_loi.py kich-ban.txt                    # in tung doan: goc -> may se doc; exit 1 neu con cho phai sua
    python chuan_loi.py kich-ban.txt --ra kich-ban-doc.txt   # ghi ban da chuan hoa (giu nguyen so doan)
    python chuan_loi.py kich-ban.txt --cach-doc cach-doc.txt # moi dong: OCOP = ô cốp

Khong co --cach-doc thi tu tim cach-doc.txt canh file kich ban. Khong sua file goc; phu de van dung ban goc.

Bai hoc 26/12/2026 (video "Dau an 2026"): may doc sai "40", "74,2"; cau dai bi may tu che lam du tieng o moi noi,
nghe re. Vi vay: khong dua chu so / viet tat vao may doc, va tu che ve duoi 100 ky tu.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from normalize_vi import normalize_text, number_to_words  # noqa: E402

TOI_DA = 100
LA_MA = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100}
TU_NOI = r"\s(?=(?:và|nhưng|để|với|trong|nhằm|góp phần|đồng thời|từ đó|qua đó|bằng|tại|cho|khi|là)\s)"


def _la_ma(m: re.Match) -> str:
    s, tong = m.group(2), 0
    for a, b in zip(s, s[1:] + " "):
        tong += -LA_MA[a] if LA_MA.get(b, 0) > LA_MA[a] else LA_MA[a]
    return m.group(1) + number_to_words(tong)


def doc_cach_doc(p: Path | None) -> dict[str, str]:
    if not p or not p.exists():
        return {}
    kq = {}
    for i, d in enumerate(p.read_text(encoding="utf-8-sig").splitlines(), 1):
        if not d.strip() or d.lstrip().startswith("#"):
            continue
        if "=" not in d:
            raise ValueError(f"{p.name} dòng {i}: phải viết dạng  chữ gốc = cách đọc")
        a, b = (x.strip() for x in d.split("=", 1))
        if a and b:
            kq[a] = b
    return kq


def chuan(chu: str, cach_doc: dict[str, str] | None = None) -> str:
    """Mot doan -> loi may se doc."""
    chu = " ".join(chu.split())
    for a in sorted(cach_doc or {}, key=len, reverse=True):
        chu = re.sub(rf"(?<!\w){re.escape(a)}(?!\w)", lambda _: cach_doc[a], chu)
    chu = re.sub(r"\b((?:[Tt]hứ|[Kk]h[óo]a|[Kk]hoá|[Qq]uý|[Kk]ỳ|[Tt]hế kỷ|[Cc]hương|[Pp]hần)\s)([IVXLC]+)\b", _la_ma, chu)
    # khoang: 9-10% -> 9 den 10%; khong dung vao ngay thang (22-5, 22-5-2003)
    chu = re.sub(r"(?<![\w.,/-])(?<!ngày )(\d[\d.,]*)\s?[-–]\s?(\d[\d.,]*)(?![\d/-])(?=\s?%|\s|[.,;:!?]|$)", r"\1 đến \2", chu)
    chu = re.sub(r"\s+[-–—]\s+", ", ", chu)
    chu = normalize_text(chu)
    return re.sub(r"\s+([.,;:!?])", r"\1", " ".join(chu.split()))


def _gop(manh: list[str], toi_da: int) -> list[str]:
    kq: list[str] = []
    for x in manh:
        if kq and len(kq[-1]) + 1 + len(x) <= toi_da:
            kq[-1] += " " + x
        else:
            kq.append(x)
    return kq


def che_ve(chu: str, toi_da: int = TOI_DA) -> list[str]:
    """Che thanh ve <= toi_da ky tu: het cau, roi dau phay, roi truoc tu noi. Khong bo, khong them chu."""
    ve = []
    for cau in re.split(r"(?<=[.!?;:])\s+", chu.strip()):
        if len(cau) <= toi_da:
            ve.append(cau)
            continue
        for p in _gop(re.split(r"(?<=,)\s+", cau), toi_da):
            ve += [p] if len(p) <= toi_da else _gop(re.split(TU_NOI, p), toi_da)
    return [v for v in ve if v]


def con_sai(doc: str, toi_da: int = TOI_DA) -> list[str]:
    """Cho may de doc sai, phai sua truoc khi doc."""
    loi = []
    for x in dict.fromkeys(re.findall(r"\S*\d\S*", doc)):
        loi.append(f"còn chữ số '{x.strip('.,;:!?')}': viết ra chữ")
    for x in dict.fromkeys(re.findall(r"(?<!\w)[A-ZĐ]{2,}(?!\w)", doc)):
        loi.append(f"chữ viết tắt / viết hoa '{x}': thêm cách đọc vào cach-doc.txt (ví dụ: {x} = ...)")
    for x in dict.fromkeys(re.findall(r"[%/&+@#=<>*_~|\\^\[\]{}]", doc)):
        loi.append(f"ký hiệu '{x}': viết ra chữ")
    for v in che_ve(doc, toi_da):
        if len(v) > toi_da:
            loi.append(f"vế dài {len(v)} ký tự, không có chỗ ngắt: thêm dấu phẩy vào '{v[:45]}...'")
    return loi


def nen_nghe(doc: str) -> list[str]:
    """Tu co chu cai khong co trong tieng Viet: may hay doc sai, nen nghe ky (khong chan)."""
    return list(dict.fromkeys(re.findall(r"(?<!\w)\w*[fjwzFJWZ]\w*(?!\w)", doc)))


def tach_doan(van_ban: str) -> list[str]:
    return [" ".join(d.split()) for d in re.split(r"\n\s*\n", van_ban.strip()) if d.strip()]


def kiem(doan: list[tuple[str, str]], cach_doc: dict[str, str] | None = None, in_ra=print) -> tuple[list[str], int]:
    """[(ten doan, chu goc)] -> (loi may se doc tung doan, so loi). In goc -> doc khi khac nhau."""
    ra, so_loi = [], 0
    for ten, goc in doan:
        doc = chuan(goc, cach_doc)
        ra.append(doc)
        loi, nghe = con_sai(doc), nen_nghe(doc)
        if doc != " ".join(goc.split()) or loi or nghe:
            in_ra(f"{ten}\n   gốc: {' '.join(goc.split())}\n   đọc: {' | '.join(che_ve(doc))}")
        for x in loi:
            in_ra(f"   LỖI {x}")
        if nghe:
            in_ra(f"   nghe kỹ: {', '.join(nghe)}")
        so_loi += len(loi)
    in_ra(f"Chuẩn hóa lời đọc: {len(doan)} đoạn, " + ("ĐẠT" if not so_loi else f"{so_loi} lỗi, sửa hết rồi mới đọc giọng"))
    return ra, so_loi


def main(argv: list[str] | None = None) -> int:
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("kich_ban", type=Path)
    ap.add_argument("--ra", type=Path)
    ap.add_argument("--cach-doc", type=Path)
    a = ap.parse_args(argv)
    if a.ra and a.ra.resolve() == a.kich_ban.resolve():
        ap.error("--ra trùng file gốc: chọn tên khác, không ghi đè kịch bản gốc")
    cd = doc_cach_doc(a.cach_doc or a.kich_ban.with_name("cach-doc.txt"))
    ds = tach_doan(a.kich_ban.read_text(encoding="utf-8-sig"))
    ra, loi = kiem([(f"Đoạn {i}", d) for i, d in enumerate(ds, 1)], cd)
    if a.ra and not loi:
        a.ra.write_text("\n\n".join(ra) + "\n", encoding="utf-8")
        print("->", a.ra)
    return 1 if loi else 0


if __name__ == "__main__":
    raise SystemExit(main())

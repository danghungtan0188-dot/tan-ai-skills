#!/usr/bin/env python3
"""Kiem caption / bai dang truoc khi dang (luat skill tin-da-nen-tang): may chan loi de lot khi AI viet caption.

    python kiem_caption.py caption.txt --kich-ban kich-ban.txt [--them nguon.json ...] [--co-ai]

LOI (exit 1):
  so-khong-co        con so trong caption khong co trong kich ban (so viet bang chu cho giong doc van khop: 2026 =
                     "hai nghin khong tram hai muoi sau", 15% = "muoi lam phan tram").
  giat-tit           "SOC", "ban se bat ngo", "gay bao"...
  qua-nhieu-hashtag  hon 3 hashtag.
  tieu-de-dai        dong "Tieu de:" dai hon 70 ky tu.   tieu-de-viet-hoa: tieu de viet hoa toan bo.
  thieu-nhan-ai      co canh AI (--co-ai) ma khong ghi "Hinh anh minh hoa bang AI".
CANH-BAO (nguoi kiem lai):
  ten-khong-co       cum ten rieng (>= 2 chu viet hoa lien nhau) khong co trong kich ban / nguon.
  hoi-cuoi-bai       cau hoi o cuoi bai (de keo binh luan).
May chi bat loi co the do; van phai doc lai: y chinh, giong dai, chuc danh.
"""
from __future__ import annotations

import argparse
import re
import sys
import unicodedata
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "tan-giong-doc-ban-tin" / "scripts"))
from normalize_vi import normalize_text  # noqa: E402  (cung bo doi so -> chu cua giong doc)

TIEU_DE_TOI_DA = 70
HASHTAG_TOI_DA = 3
GIAT_TIT = ["sốc", "gây sốc", "không thể tin", "bạn sẽ bất ngờ", "bất ngờ chưa", "gây bão", "chấn động", "rúng động",
            "kinh hoàng", "cực hot", "hot nhất", "xem ngay kẻo", "sự thật đằng sau", "ai cũng phải", "không ai ngờ"]
NHAN_AI = ("hình ảnh minh họa bằng ai", "hình ảnh minh hoạ bằng ai")
_NHAN_GIONG = re.compile(r"[Gg]iọng (?:đọc|nói)[^.!?\n]*(?<!\w)(?:AI|trí tuệ nhân tạo)(?!\w)")  # "AI" viet hoa, khong phai "ai cung khen"
_SO = re.compile(r"\d(?:[\d.,/:-]*\d)?%?")
_HASHTAG = re.compile(r"#\w+")


def _chuan(s: str) -> str:
    return " ".join(unicodedata.normalize("NFC", s).lower().split())


def _co(cum: str, van: str) -> bool:
    """cum co trong van (da _chuan), dung ranh gioi tu."""
    return re.search(r"(?<!\w)" + re.escape(cum) + r"(?!\w)", van) is not None


def _so_co(so: str, kb: str, kb_chu: str) -> bool:
    if _co(_chuan(so), kb):
        return True
    chu = _chuan(normalize_text(so))
    return bool(chu) and _co(chu, kb_chu)


def _cum_ten(van: str) -> list[str]:
    """Cum >= 2 tu viet hoa dung lien nhau (khong qua dau cau), vd 'Nguyen Van Binh', 'An Thanh Thuy'."""
    ra: list[str] = []
    cum: list[str] = []

    def chot():
        if len(cum) >= 2:
            ra.append(" ".join(cum))
        cum.clear()

    for t in van.split():
        if t[0] in "(['\"“‘":                           # mo ngoac / mo nhay cung ket thuc cum truoc
            chot()
        loi = t.strip("\"'“”‘’()[],.;:!?…")
        if loi and loi[0].isupper() and loi.replace("-", "").isalpha():
            cum.append(loi)
        else:
            chot()
        if t.rstrip("\"'“”’)")[-1:] in ",.;:!?…":    # dau cau ket thuc cum
            chot()
    chot()
    return ra


def kiem(caption: str, kich_ban: str, co_ai: bool = False, giong_ai: bool = False) -> list[tuple[str, str, str]]:
    """-> [(LOI|CANH-BAO, ma, chi tiet)]"""
    ra: list[tuple[str, str, str]] = []
    kb, kb_chu = _chuan(kich_ban), _chuan(normalize_text(kich_ban))
    tags = _HASHTAG.findall(caption)
    than = _HASHTAG.sub(" ", caption)
    for so in dict.fromkeys(_SO.findall(than)):
        if not _so_co(so, kb, kb_chu):
            ra.append(("LOI", "so-khong-co", f"'{so}' khong co trong kich ban (doc la '{normalize_text(so)}')"))
    thuong = _chuan(than)
    for t in GIAT_TIT:
        if _co(t, thuong):
            ra.append(("LOI", "giat-tit", f"chu giat tit '{t}'"))
            break
    if len(tags) > HASHTAG_TOI_DA:
        ra.append(("LOI", "qua-nhieu-hashtag", f"{len(tags)} hashtag (toi da {HASHTAG_TOI_DA}): {' '.join(tags)}"))
    for dong in caption.splitlines():
        m = re.match(r"\s*ti[êe]u đ[ềe]\s*:\s*(.*)$", dong, re.I)
        if not m:
            continue
        td = m.group(1).strip()
        if len(td) > TIEU_DE_TOI_DA:
            ra.append(("LOI", "tieu-de-dai", f"tieu de {len(td)} ky tu (toi da {TIEU_DE_TOI_DA})"))
        chu = [c for c in td if c.isalpha()]
        if len(chu) > 8 and sum(c.isupper() for c in chu) / len(chu) > 0.8:
            ra.append(("LOI", "tieu-de-viet-hoa", "tieu de viet hoa toan bo"))
    if co_ai and not any(n in thuong for n in NHAN_AI):
        ra.append(("LOI", "thieu-nhan-ai", "co canh AI: phai ghi 'Hinh anh minh hoa bang AI'"))
    if giong_ai and not _NHAN_GIONG.search(unicodedata.normalize("NFC", than)):
        ra.append(("LOI", "thieu-nhan-giong", "giong doc AI: phai ghi 'Giọng đọc trong video được tạo bằng AI.'"))
    for cum in dict.fromkeys(_cum_ten(than)):
        c = _chuan(cum)
        bo_dau_cau = " ".join(c.split()[1:])
        if not _co(c, kb) and not (len(c.split()) >= 3 and _co(bo_dau_cau, kb)):
            ra.append(("CANH-BAO", "ten-khong-co", f"'{cum}' khong co trong kich ban: kiem ten, chuc danh"))
    dong_cuoi = [d.strip() for d in _HASHTAG.sub("", caption).splitlines() if d.strip()]
    if dong_cuoi and dong_cuoi[-1].endswith("?"):
        ra.append(("CANH-BAO", "hoi-cuoi-bai", f"cau hoi cuoi bai: '{dong_cuoi[-1]}'"))
    return ra


def main(argv: list[str] | None = None) -> int:
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("caption", type=Path)
    ap.add_argument("--kich-ban", type=Path, required=True)
    ap.add_argument("--them", type=Path, nargs="*", default=[], help="tu lieu da duyet khac (so nguon, ghi cong...)")
    ap.add_argument("--co-ai", action="store_true", help="video co canh/anh tao bang AI")
    ap.add_argument("--giong-ai", action="store_true", help="loi doc bang giong AI: bat buoc dong nhan giong AI")
    a = ap.parse_args(argv)
    kb = "\n".join(p.read_text(encoding="utf-8-sig") for p in [a.kich_ban, *a.them])
    ds = kiem(a.caption.read_text(encoding="utf-8-sig"), kb, a.co_ai, a.giong_ai)
    for muc, ma, ct in ds:
        print(f"{muc:8} {ma:18} {ct}")
    n = sum(m[0] == "LOI" for m in ds)
    print(f"CHUA DAT: {n} loi" if n else f"DAT ({len(ds)} canh bao can doc lai)" if ds else "DAT")
    return 1 if n else 0


if __name__ == "__main__":
    sys.exit(main())

"""Tai sticker emoji tu Microsoft Fluent Emoji (MIT) theo danh-sach.json, ghim dung mot commit.

    python skills/hieu-ung-video/scripts/tai_sticker.py --xem     # chi liet ke se tai gi, bao nhieu
    python skills/hieu-ung-video/scripts/tai_sticker.py           # tai cai con thieu (da co thi bo qua)

Moi emoji 2 file: <id>.png (ban 3D) va <id>.svg (ban phang). Kiem truoc khi luu: PNG dung dau file,
SVG doc bang defusedxml va tu choi <script>, thuoc tinh on*, lien ket ra ngoai. File > 600 KB bi tu choi.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import urllib.parse
import urllib.request
from pathlib import Path

from defusedxml import ElementTree as DET

GOC = Path(__file__).resolve().parents[1] / "assets" / "sticker"
API = "https://api.github.com/repos/microsoft/fluentui-emoji/git/trees/{sha}?recursive=1"
RAW = "https://raw.githubusercontent.com/microsoft/fluentui-emoji/{sha}/{path}"
TOI_DA = 600 * 1024
UA = {"User-Agent": "att-news-sticker-fetch"}


def danh_sach() -> tuple[dict, dict]:
    d = json.loads((GOC / "danh-sach.json").read_text(encoding="utf-8"))
    return d["_nguon"], {k: v for k, v in d.items() if not k.startswith("_")}


def lay(url: str, toi_da: int = TOI_DA) -> bytes:
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:   # noqa: S310 (https co dinh)
        b = r.read(toi_da + 1)
    if len(b) > toi_da:
        raise ValueError(f"qua lon: {url}")
    return b


def svg_an_toan(b: bytes) -> None:
    goc = DET.fromstring(b)
    if not goc.tag.endswith("svg"):
        raise ValueError("khong phai SVG")
    for e in goc.iter():
        ten = e.tag.split("}")[-1].lower()
        if ten in ("script", "foreignobject", "iframe"):
            raise ValueError(f"SVG co the <{ten}>")
        for k, v in e.attrib.items():
            k = k.split("}")[-1].lower()
            if k.startswith("on"):
                raise ValueError(f"SVG co thuoc tinh {k}")
            if k == "href" and not v.startswith("#"):
                raise ValueError(f"SVG lien ket ra ngoai: {v[:40]}")


def png_an_toan(b: bytes) -> None:
    if not b.startswith(b"\x89PNG\r\n\x1a\n"):
        raise ValueError("khong phai PNG")


def tim_duong(cay: list[str], goc: str) -> dict[str, str]:
    """Duong dan 3D png va Flat svg cua mot emoji (emoji co mau da: lay thu muc Default)."""
    ra = {}
    for kieu, duoi, khoa in (("3D", ".png", "png"), ("Flat", ".svg", "svg")):
        mau = [p for p in cay if re.fullmatch(rf"assets/{re.escape(goc)}/(Default/)?{kieu}/[^/]+{re.escape(duoi)}", p)]
        if len(mau) != 1:
            raise ValueError(f"{goc} {kieu}: tim thay {len(mau)} file")
        ra[khoa] = mau[0]
    return ra


TOI_DA_DONG = 2 * 1024 * 1024


def webp_dong_an_toan(b: bytes) -> None:
    """Dung WebP (RIFF....WEBP), co chunk ANIM (anh dong), khong qua 2 MB."""
    if len(b) > TOI_DA_DONG:
        raise ValueError("WebP qua lon")
    if b[:4] != b"RIFF" or b[8:12] != b"WEBP":
        raise ValueError("khong phai WebP")
    if b"ANIM" not in b[12:200]:
        raise ValueError("WebP khong phai anh dong")


def tai_noto(xem: bool) -> int:
    d = json.loads((GOC / "noto-dong.json").read_text(encoding="utf-8"))
    nguon = d.pop("_nguon")
    d = {k: v for k, v in d.items() if not k.startswith("_")}
    thu_muc = GOC / "noto"
    viec = []
    for k, v in d.items():
        if not re.fullmatch(r"[0-9a-f]{4,6}(_[0-9a-f]{4,6})*", v["ma"]):
            raise ValueError(f"ma emoji la: {v['ma']!r}")
        dich = thu_muc / f"{k}.webp"
        if not dich.exists():
            viec.append((nguon["url"].format(ma=v["ma"]), dich))
    print(f"{len(d)} emoji dong ({nguon['giay_phep']}), can tai {len(viec)} file")
    print(f"Nho ghi nguon: {nguon['ghi_nguon']}")
    if xem:
        for u, p in viec[:5]:
            print(f"  {u} -> {p.name}")
        return 0
    thu_muc.mkdir(parents=True, exist_ok=True)
    tong = 0
    for u, dich in viec:
        b = lay(u, TOI_DA_DONG)
        webp_dong_an_toan(b)
        dich.write_bytes(b)
        tong += len(b)
    print(f"-> {thu_muc}: {len(viec)} file, {tong / 1024 / 1024:.1f} MB (khong dua len git)")
    return 0


def main(argv: list[str] | None = None) -> int:
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--xem", action="store_true", help="chi liet ke, khong tai")
    ap.add_argument("--noto", action="store_true", help="tai 44 emoji dong Google Noto (CC BY 4.0) thay vi Fluent")
    a = ap.parse_args(argv)
    if a.noto:
        return tai_noto(a.xem)
    nguon, ds = danh_sach()
    sha = nguon["commit"]
    cay = [x["path"] for x in json.loads(lay(API.format(sha=sha), 30 * 1024 * 1024))["tree"] if x["type"] == "blob"]
    thu_muc = GOC / "fluent"
    viec = []
    for id_, v in ds.items():
        for khoa, p in tim_duong(cay, v["goc"]).items():
            dich = thu_muc / f"{id_}.{khoa}"
            if not dich.exists():
                viec.append((p, dich))
    print(f"{len(ds)} emoji, can tai {len(viec)} file (commit {sha[:7]})")
    if a.xem:
        for p, d in viec[:10]:
            print(f"  {p} -> {d.name}")
        return 0
    thu_muc.mkdir(parents=True, exist_ok=True)
    tong = 0
    for p, dich in viec:
        b = lay(RAW.format(sha=sha, path=urllib.parse.quote(p)))
        (png_an_toan if dich.suffix == ".png" else svg_an_toan)(b)
        dich.write_bytes(b)
        tong += len(b)
    print(f"-> {thu_muc}: {len(viec)} file, {tong / 1024:.0f} KB")
    return 0


if __name__ == "__main__":
    sys.exit(main())

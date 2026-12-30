"""Nghe chep lai giong doc roi so voi kich ban, chay NHE cho may hay sap nguon (2 luong, uu tien thap).

    python nghe_lai.py <du_an> [so cau...]        # tung cau media/giong/doan-NN.wav
    python nghe_lai.py <du_an> --tron             # ca ban da tron nhac ra/tieng.wav
    them --xem de chi in viec se lam

Mac dinh dung mo hinh "small". 28/12/2026: nap large-v3-turbo voi 4 luong dung luc may sap nguon.
"small" hay nghe nham dau giong mien Nam (de/de, nut/nit): cau lech thi nghe bang tai, khong tu ket luan la doc sai.
"""
from __future__ import annotations

import argparse
import ctypes
import difflib
import json
import re
import sys
import time
import unicodedata
from pathlib import Path


def tu(chu: str) -> list[str]:
    return re.findall(r"\w+", unicodedata.normalize("NFC", chu.lower()))


def so_sanh(kich_ban: str, nghe: str) -> tuple[float, list[tuple[str, str]]]:
    """(do khop 0..1, [(trong kich ban, may nghe ra)])"""
    a, b = tu(kich_ban), tu(nghe)
    r = difflib.SequenceMatcher(None, a, b, autojunk=False)
    return r.ratio(), [(" ".join(a[p:q]), " ".join(b[u:v])) for o, p, q, u, v in r.get_opcodes() if o != "equal"]


def loi_doc(du_an: Path) -> tuple[dict[int, str], object]:
    """({so cau: chu}, ham so cau -> file giong). Uu tien du-an.xlsx (chu dang dung that), khong co thi kich-ban.txt."""
    if (du_an / "du-an.xlsx").exists():
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        from khuon_dung import bang
        cfg = bang.doc(du_an / "du-an.xlsx")
        return dict(cfg["pd"]), lambda n: bang.file_giong(du_an, n, cfg["chung"])
    ds = (du_an / "kich-ban.txt").read_text(encoding="utf-8").strip().split("\n\n")
    return dict(enumerate(ds, 1)), lambda n: du_an / f"media/giong/doan-{n:02d}.wav"


def chay_nhe() -> None:
    if sys.platform == "win32":
        k = ctypes.windll.kernel32
        k.GetCurrentProcess.restype = ctypes.c_void_p
        k.SetPriorityClass(ctypes.c_void_p(k.GetCurrentProcess()), 0x00004000)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("du_an", type=Path)
    ap.add_argument("cau", nargs="*", type=int)
    ap.add_argument("--tron", action="store_true")
    ap.add_argument("--mo-hinh", default="small")
    ap.add_argument("--xem", action="store_true")
    a = ap.parse_args(argv)
    pd, giong = loi_doc(a.du_an)
    la = [n for n in a.cau if n not in pd]
    if la:
        print("LỖI: không có câu", ", ".join(map(str, la)), "trong trang Lời đọc")
        return 1
    viec = [("tron", a.du_an / "ra/tieng.wav", " ".join(pd.values()))] if a.tron else \
        [(str(n), giong(n), pd[n]) for n in (a.cau or sorted(pd))]
    thieu = [str(f) for _, f, _ in viec if not f.exists()]
    if thieu:
        print("Thiếu file:", *thieu, sep="\n  ")
        return 1
    if a.xem:
        print(f"Sẽ nghe {len(viec)} file bằng mô hình {a.mo_hinh}, 2 luồng")
        return 0
    chay_nhe()
    kq: dict = {}
    from faster_whisper import WhisperModel
    m = WhisperModel(a.mo_hinh, device="cpu", compute_type="int8", cpu_threads=2)
    for ten, f, chu in viec:
        khop, lech = so_sanh(chu, " ".join(s.text for s in m.transcribe(str(f), language="vi", condition_on_previous_text=False)[0]))
        print(f"{ten}: khớp {khop:.2f}", lech or "", flush=True)
        kq[ten] = {"khop": round(khop, 3), "lech": lech, "tep": f.stat().st_mtime}
        time.sleep(0.5)
    p = a.du_an / "thu" / "nghe-lai.json"
    cu = json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}
    p.parent.mkdir(exist_ok=True)
    p.write_text(json.dumps({**cu, **kq}, ensure_ascii=False, indent=1), encoding="utf-8")
    can = [t for t, k in kq.items() if k["lech"]]
    print(f"NGHE LẠI: {len(kq)} file, {len(can)} chỗ máy nghe khác kịch bản" + (f" ({', '.join(can)}) -> mở nghe bằng tai" if can else ""))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

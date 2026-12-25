"""Kiem nhanh truoc khi mo / gop PR: chi chay test lien quan toi file da doi + kiem dong bo skill + so tai nguyen.

GitHub Actions cua att-news khong chay (loi thanh toan) -> day la cong kiem tren may, vai giay thay vi ~9 phut.

    python scripts/kiem_nhanh.py            # so voi origin/main + file dang sua + file moi
    python scripts/kiem_nhanh.py --xem      # chi in se chay gi
    python scripts/kiem_nhanh.py --tat-ca   # chay toan bo tests/ (truoc khi gop vao main)

Chon test: file doi o skills/, .claude/skills/, .agents/skills/ ... lay ten file (index.html, SKILL.md -> ten thu
muc cha); test nao nhac ten do thi chay. File test bi doi thi chay chinh no.
Exit 0 = dat; 1 = co loi.
"""
from __future__ import annotations

import argparse
import re
import subprocess
import sys
import time
from pathlib import Path

GOC = Path(__file__).resolve().parents[1]
TEN_CHUNG = {"index", "SKILL", "README", "__init__", "NGUON"}


def _git(*a: str) -> list[str]:
    r = subprocess.run(["git", *a], cwd=GOC, capture_output=True, text=True, encoding="utf-8", errors="replace")
    return [x.strip() for x in r.stdout.splitlines() if x.strip()]


def file_da_doi(goc: str = "origin/main") -> list[str]:
    tat = _git("diff", "--name-only", f"{goc}...HEAD") + _git("diff", "--name-only", "HEAD") + \
        _git("ls-files", "--others", "--exclude-standard")
    return list(dict.fromkeys(tat))


def _dau_hieu(f: str) -> str | None:
    p = Path(f)
    if p.suffix not in {".py", ".html", ".json", ".md", ".js", ".ts", ".css", ".ps1"}:
        return None
    ten = p.parent.name if p.stem in TEN_CHUNG else p.stem
    if p.suffix == ".md" and p.stem not in TEN_CHUNG and "scripts" not in p.parts:
        return None  # tai lieu thuong: khong co test nhac ten
    return ten or None


def chon_test(doi: list[str], thu_muc_test: Path) -> list[str]:
    test = sorted(thu_muc_test.glob("test_*.py"))
    noi_dung = {t.stem: t.read_text(encoding="utf-8", errors="replace") for t in test}
    chon: list[str] = []
    for f in doi:
        p = Path(f)
        if p.name.startswith("test_") and p.suffix == ".py" and p.stem in noi_dung:
            chon.append(p.stem)
            continue
        dh = _dau_hieu(f)
        if not dh:
            continue
        mau = re.compile(rf"(?<![\w-]){re.escape(dh)}(?![\w-])")
        chon += [ten for ten, nd in noi_dung.items() if mau.search(nd)]
    return list(dict.fromkeys(chon))


def dong_bo_dat(ma: int, ra: str, nhanh: str) -> bool:
    """sync_skills --check: o nhanh, neu ban sao trong repo khop du va chi ban ~/.claude/skills lech
    (no tro ve thu muc main, chua co thay doi cua nhanh) thi coi la dat."""
    if ma == 0:
        return True
    m = re.search(r"ban sao khop: (\d+)/(\d+)", ra)
    return bool(nhanh != "main" and m and m.group(1) == m.group(2) and "Ban chep rieng" in ra)


def main(argv: list[str] | None = None) -> int:
    for _s in (sys.stdout, sys.stderr):
        try:
            _s.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--xem", action="store_true", help="chi in se chay gi")
    ap.add_argument("--tat-ca", action="store_true", help="chay toan bo tests/")
    ap.add_argument("--so-voi", default="origin/main", help="nhanh goc de so (mac dinh origin/main)")
    a = ap.parse_args(argv)
    doi = file_da_doi(a.so_voi)
    nhanh = (_git("branch", "--show-current") or ["?"])[0]
    test = ["discover"] if a.tat_ca else chon_test(doi, GOC / "tests")
    viec = [("dong bo skill", [sys.executable, "-X", "utf8", "scripts/sync_skills.py", "--check"])]
    if (GOC / "tai-nguyen" / "so_tai_nguyen.py").exists():
        viec.append(("so tai nguyen", [sys.executable, "-X", "utf8", "tai-nguyen/so_tai_nguyen.py", "--kiem"]))
    if test == ["discover"]:
        viec.append(("toan bo test", [sys.executable, "-X", "utf8", "-m", "unittest", "discover", "-s", "tests"]))
    elif test:
        viec.append((f"{len(test)} test lien quan", [sys.executable, "-X", "utf8", "-m", "unittest",
                                                     *[f"tests.{t}" for t in test]]))
    print(f"file da doi: {len(doi)}; test chon: {', '.join(test) or 'khong co (chi doi tai lieu?)'}")
    if a.xem:
        for ten, lenh in viec:
            print(f"  se chay [{ten}]: {' '.join(lenh[3:])}")
        return 0
    hong = 0
    for ten, lenh in viec:
        t0 = time.monotonic()
        r = subprocess.run(lenh, cwd=GOC, capture_output=True, text=True, encoding="utf-8", errors="replace")
        dong = [x for x in (r.stdout + r.stderr).splitlines() if x.strip()]
        dat = r.returncode == 0
        if ten == "dong bo skill" and not dat and dong_bo_dat(r.returncode, r.stdout, nhanh):
            dat, dong = True, dong + ["(ban ~/.claude/skills tro ve main, se khop sau khi gop)"]
        print(f"{'PASS' if dat else 'FAIL'}  {ten} ({time.monotonic() - t0:.1f}s)  {dong[-1] if dong else ''}")
        if not dat:
            hong += 1
            print("\n".join(dong[-25:]))
    print("KET LUAN:", "DAT" if not hong else f"HONG {hong} muc")
    return 1 if hong else 0


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
"""Tao khung du an video marketing: mk/<YYYY-MM-DD>-<ten>/ voi du file mau cho 8 buoc.

  python mk_du_an.py "Thanh long ruot do"            # tao trong ./mk/
  python mk_du_an.py "Thanh long ruot do" --xem      # chay thu: in ra se tao gi, khong ghi
  python mk_du_an.py "App Mibi" --goc D:/du-an --ngay 2026-12-02

Khong ghi de file da co (an toan khi chay lai). thuong-hieu.md chi tao neu chua co.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import sys
import unicodedata
from pathlib import Path


def ten_thu_muc(ten: str) -> str:
    """'Thanh long ruột đỏ!' -> 'thanh-long-ruot-do' (bo dau, chi a-z0-9 va gach)."""
    s = unicodedata.normalize("NFD", ten.replace("đ", "d").replace("Đ", "D"))
    s = "".join(c for c in s if unicodedata.category(c) != "Mn").lower()
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")
    return s or "du-an"


def mau_file(ten: str) -> dict[str, str]:
    bang = "| # | Giây | Hình | Chữ trên màn hình | Lời đọc | Âm thanh | Nguồn / duyệt |\n|---|---|---|---|---|---|---|\n"
    return {
        "brief.md": f"# Brief: {ten}\n\n- Mục tiêu kinh doanh:\n- Chỉ số chính (nhắn tin / đơn / gọi):\n- Khách hàng (bối cảnh, nỗi đau, mong muốn, lý do còn ngại):\n"
                    "- Lời hứa một câu:\n- Bằng chứng đã có (nguồn, ngày):\n- Lời kêu gọi (một):\n- Kênh + khổ (9:16 / 1:1 / 16:9):\n"
                    "- Độ dài:\n- Tư liệu (đường dẫn):\n- Hạn:\n- Người duyệt:\n\nChưa có thông tin thì ghi CẦN XÁC NHẬN — không tự điền.\n",
        "thuong-hieu.md": f"# Thương hiệu: {ten}\n\n## Nhận diện\n- Màu chính / phụ / nhấn:\n- Logo (file nền trong):\n- Font (đủ dấu tiếng Việt?):\n"
                          "- Linh vật / chữ ký lặp mọi video:\n\n## Giọng\n- Xưng hô:\n- Giọng văn:\n- Giọng đọc:\n- Câu cấm nói:\n\n"
                          "## Chuyển động\n- Tính cách (vui tươi / sang trọng / doanh nghiệp / sôi động):\n\n## Liên hệ in trên video\n-\n\n## Bằng chứng đã duyệt\n-\n",
        "kich-ban.md": f"# Kịch bản: {ten}\n\nKhung hỏi–đáp (references/kich-ban-hoi-dap.md). Lời hứa trong 3 s đầu.\n\n"
                       "| # | Giây | Hỏi (chữ) | Đáp (chữ) | Lời đọc | Hình | Nguồn số liệu |\n|---|---|---|---|---|---|---|\n",
        "storyboard.md": f"# Storyboard: {ten}\n\n{bang}",
        "storyboard.json": json.dumps({"ten": ten, "khung": "9:16", "fps": 30, "canh": []}, ensure_ascii=False, indent=1) + "\n",
        "edl.md": "# Bảng quyết định dựng\n\n| Vào–ra | Clip nguồn | Giữ / bỏ | Thay đổi hình | Thay đổi tiếng | Chữ / đồ họa | Lý do |\n|---|---|---|---|---|---|---|\n",
        "nhac.txt": "# Nhạc dùng trong video (giấy phép + dòng ghi công)\n# Ví dụ: \"Inspired\" – Kevin MacLeod (incompetech.com), giấy phép CC BY 4.0\n",
        "dang-bai.md": f"# Bài đăng: {ten}\n\nKHÔNG tự đăng. Mỗi kênh: câu mở, thân, lời kêu gọi, hashtag (khi có ích), ghi công nhạc, alt text, sự kiện đo.\n\n"
                       "## Facebook\n\n## Zalo\n\n## TikTok\n",
        "qc.md": "# Kiểm tra\n\nChạy: python skills/marketing-studio/scripts/mk_kiem.py xuat/<file>.mp4\n",
    }


def tao(ten: str, goc: Path, ngay: str, xem: bool) -> Path:
    thu_muc = goc / "mk" / f"{ngay}-{ten_thu_muc(ten)}"
    for con in ("", "giong", "xuat", "tu-lieu"):
        d = thu_muc / con
        print(("[se tao] " if xem else "") + str(d) + "/")
        if not xem:
            d.mkdir(parents=True, exist_ok=True)
    for ten_file, noi_dung in mau_file(ten).items():
        p = thu_muc / ten_file
        if p.exists():
            print(f"  giu nguyen (da co): {p.name}")
            continue
        print(("  [se tao] " if xem else "  tao ") + p.name)
        if not xem:
            p.write_text(noi_dung, encoding="utf-8")
    return thu_muc


def main() -> int:
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("ten", help="ten du an (co dau duoc)")
    ap.add_argument("--goc", type=Path, default=Path.cwd(), help="thu muc chua mk/ (mac dinh: thu muc hien tai)")
    ap.add_argument("--ngay", default=dt.date.today().isoformat(), help="YYYY-MM-DD (mac dinh: hom nay)")
    ap.add_argument("--xem", action="store_true", help="chay thu, khong ghi gi")
    a = ap.parse_args()
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", a.ngay):
        ap.error("--ngay phai dang YYYY-MM-DD")
    d = tao(a.ten, a.goc, a.ngay, a.xem)
    print(("Chay thu xong, chua ghi gi: " if a.xem else "Xong: ") + str(d))
    return 0


if __name__ == "__main__":
    sys.exit(main())

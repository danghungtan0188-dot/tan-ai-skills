#!/usr/bin/env python3
"""Phieu chot dau + cong truoc khi giao cho moi video dung trong kenh/du-an/<ten>/.

Bai hoc 23/12/2026 (video "Tri an thuong binh"): sai giong (VieNeu thay Binh Phan), thua tieng do hoa,
loc tap am yeu, logo cat lai mat chu T xanh, giao ban tu cham 8,5 khi nguoi dung doi >= 9. Moi loi da
nam trong tai lieu nhung khong gi chan -> nguoi dung phai bat sua nhieu vong. Phieu nay bien no thanh chot chan:

    python phieu_chot.py tao  kenh/du-an/<ten>            # tao chot.json mau (mac dinh dung luat da chot)
    python phieu_chot.py kiem kenh/du-an/<ten>            # truoc khi dung: phieu du muc + nguoi dung da duyet
    python phieu_chot.py nhap kenh/du-an/<ten> NHAP.mp4   # ban nhap nhanh (540p + bang khung) gui anh xem ca nhip phim
    python phieu_chot.py do   kenh/du-an/<ten> BAN.mp4    # do may (video_qa, tieng cam, lap canh) ghi vao phieu
    python phieu_chot.py giao kenh/du-an/<ten>            # truoc khi giao: moi muc cham PASS co so do, diem >= muc
                                                          # va ket qua cham gan dung file (render lai -> cham lai)

Exit 0 = dat; 1 = chua dat (in tung loi); 2 = khong doc duoc phieu.
Hook kenh/hooks/chan_phieu_chot.py goi kiem/giao de chan lenh dung va lenh xuat ra Desktop.

Them 25/12/2026 (2 vong sua video 23/12 chua co gi chan + gom gop y vao 1 vong):
  canh_sach      khoanh khac chinh (trao so, trao bang) KHONG dat chu; [] = da hoi, khong co
  ten_chuc_danh  nguyen van chu banner anh da duyet; banner lech 1 chu la chan
  lop_chu.json   nguoi dung ghi moi lop chu da dat {loai: capcut|banner|the|chu, t0, t1, chu} de may soat
  ban_nhap       ban nhap ca phim anh da xem va gop y truoc khi lam ban dep
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
import unicodedata
from pathlib import Path

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass

TEN_PHIEU = "chot.json"
REPO = Path(__file__).resolve().parents[3]
SCRIPTS = Path(__file__).resolve().parent

# Nguoi dung nghe so sanh va chot 23/12/2026 (references/quy-trinh-phong-su-trao-qua.md).
LOC_CHUAN = ("highpass=f=120,lowpass=f=7500,afftdn=nr=24:nf=-40:tn=1,anlmdn=s=6:p=0.002:r=0.006,"
             "agate=threshold=0.015:ratio=3:attack=5:release=300")
GIONG_MAC_DINH = "Bình Phan"
TIENG_DO_HOA = {"chi-laser", "tat"}
DIEM_TOI_THIEU = 9.0
MUC_CHAM = {
    "giong_nghe_lai": "whisper nghe lại bản đã trộn, so kịch bản (ngày, giờ, con số, tên)",
    "do_to": "video_qa --strict --audio: độ to tổng −18..−12 LUFS, đỉnh",
    "tap_am": "nền ồn đoạn tiếng thật (dB) trước/sau lọc",
    "chu_che_mat": "soi khung: chữ/banner không che mặt",
    "lap_canh": "kiem_lap_canh.py",
    "tieng_cam": "kiem_tieng_cam.py",
    "thanh_phan_dung_lai": "soi phóng to logo/thẻ mở/kết so với file gốc (đủ màu, đúng file)",
}
MUC_MAY_DO = {"do_to", "lap_canh", "tieng_cam"}
CHU_TOI_DA_MOI_PHUT = 3   # chu CapCut: toi da 3 cho trong 60 s bat ky (video 23/12 dat 12, bo 5 moi vua)
LOAI_CHU = {"capcut", "banner", "the", "chu"}
SAI_SO_THOI_LUONG = 0.10   # Popost: lech qua 10% so voi video tham khao / do dai da chot = hong (muc tieu 3%)


def phieu_mau() -> dict:
    return {
        "video": "",
        "giong": {
            "ten": GIONG_MAC_DINH,
            "cong_cu": "VietVoice-TTS",
            "file_mau": "~/.codex/skills/giong-doc-binh-phan/assets/mau-giong.wav",
            "nguoi_dung_chon": False,
        },
        "kieu_chu": "",
        "banner": "",
        "tieng_that": None,
        "tieng_do_hoa": "chi-laser",
        "loc_tap_am": LOC_CHUAN,
        "loc_khac_nguoi_dung_duyet": False,
        "thanh_phan_dung_lai": [
            {"ten": "thẻ mở/kết laser", "file_goc": ""},
            {"ten": "logo", "file_goc": ""},
        ],
        "canh_sach": None,          # [{"t0": giay, "t1": giay, "ly_do": "trao sổ"}]; [] = không có
        "chu_toi_da_moi_phut": CHU_TOI_DA_MOI_PHUT,
        "ten_chuc_danh": None,      # ["Ông Ngô Văn Sơn – Thương binh, ấp Bình Thọ", ...]; [] = không banner tên
        "lop_chu": "lop_chu.json",
        "ban_nhap": {"file": "", "nguoi_dung_duyet": False, "gop_y": ""},
        "tham_khao": {"video": "", "thoi_luong": None},
        "muc_diem": DIEM_TOI_THIEU,
        "duyet": {"nguoi_dung": False, "ngay": "", "loi_duyet": ""},
        "cham": {**{m: {"ket_qua": "", "bang_chung": ""} for m in MUC_CHAM}, "diem": None,
                 "file": {"duong": "", "dau_van": ""}},
    }


def _file_co_that(duong: str, goc: Path) -> bool:
    if not duong:
        return False
    p = Path(duong).expanduser()
    if not p.is_absolute():
        p = goc / p
    return p.exists()


def _trong(x) -> bool:
    return not isinstance(x, str) or not x.strip()


def kiem_phieu(phieu: dict, goc: Path) -> list[str]:
    """Loi cua phieu chot dau (truoc khi dung). Rong = dat."""
    loi = []
    if _trong(phieu.get("video")):
        loi.append("video: chưa ghi tên video")
    g = phieu.get("giong") or {}
    if _trong(g.get("ten")) or _trong(g.get("cong_cu")):
        loi.append("giong: thiếu tên giọng hoặc công cụ")
    if not _file_co_that(g.get("file_mau", ""), goc):
        loi.append(f"giong: không thấy file mẫu giọng '{g.get('file_mau', '')}' (lấy đúng file đã làm ra giọng đó)")
    if g.get("ten") != GIONG_MAC_DINH and g.get("nguoi_dung_chon") is not True:
        loi.append(f"giong: '{g.get('ten')}' khác giọng mặc định {GIONG_MAC_DINH} -> chỉ dùng khi anh chọn "
                   "(ghi nguoi_dung_chon: true)")
    for muc in ("kieu_chu", "banner"):
        if _trong(phieu.get(muc)):
            loi.append(f"{muc}: chưa chốt")
    if not isinstance(phieu.get("tieng_that"), bool):
        loi.append("tieng_that: chưa chốt có dùng tiếng thật không (true/false)")
    if phieu.get("tieng_do_hoa") not in TIENG_DO_HOA:
        loi.append(f"tieng_do_hoa: '{phieu.get('tieng_do_hoa')}' không hợp lệ, chỉ {sorted(TIENG_DO_HOA)} "
                   "(anh chốt 23/12: chỉ giữ tiếng laser)")
    if phieu.get("tieng_that") is True and phieu.get("loc_tap_am") != LOC_CHUAN \
            and phieu.get("loc_khac_nguoi_dung_duyet") is not True:
        loi.append("loc_tap_am: khác bộ lọc anh đã chốt -> dùng LOC_CHUAN hoặc cho anh nghe so sánh rồi ghi "
                   "loc_khac_nguoi_dung_duyet: true")
    tp = phieu.get("thanh_phan_dung_lai")
    if not isinstance(tp, list):
        loi.append("thanh_phan_dung_lai: phải là danh sách (rỗng nếu không dùng lại gì)")
    else:
        for t in tp:
            if not _file_co_that((t or {}).get("file_goc", ""), goc):
                loi.append(f"thanh_phan_dung_lai: '{(t or {}).get('ten', '?')}' không thấy file gốc "
                           f"'{(t or {}).get('file_goc', '')}' (lấy đúng file gốc, không tự làm bản thay)")
    cs = phieu.get("canh_sach")
    if not isinstance(cs, list):
        loi.append("canh_sach: chưa hỏi anh khoảnh khắc chính nào không đặt chữ (trao sổ, trao bảng...); "
                   "không có thì ghi []")
    else:
        for c in cs:
            t0, t1 = (c or {}).get("t0"), (c or {}).get("t1")
            if not (isinstance(t0, (int, float)) and isinstance(t1, (int, float)) and 0 <= t0 < t1):
                loi.append(f"canh_sach: {c} phải có t0 < t1 (giây trên video cuối)")
    tc = phieu.get("ten_chuc_danh")
    if not isinstance(tc, list) or any(_trong(x) for x in tc):
        loi.append("ten_chuc_danh: chưa liệt kê nguyên văn tên, chức danh, địa danh trên banner cho anh duyệt; "
                   "không có banner tên thì ghi []")
    td = phieu.get("chu_toi_da_moi_phut", CHU_TOI_DA_MOI_PHUT)
    if not isinstance(td, (int, float)) or not 1 <= td <= 6:
        loi.append("chu_toi_da_moi_phut: phải từ 1 đến 6")
    muc = phieu.get("muc_diem")
    if not isinstance(muc, (int, float)) or muc < DIEM_TOI_THIEU:
        loi.append(f"muc_diem: phải >= {DIEM_TOI_THIEU:g} (anh đòi ≥ 9)")
    d = phieu.get("duyet") or {}
    if d.get("nguoi_dung") is not True or _trong(d.get("ngay")) or _trong(d.get("loi_duyet")):
        loi.append("duyet: anh chưa duyệt phiếu (cần nguoi_dung: true, ngay, loi_duyet = nguyên văn lời anh)")
    return loi


def dau_van(video: Path) -> str:
    """Dau van re cua file: kich thuoc + sha256 cua 8 MB dau va 8 MB cuoi. Render lai la doi."""
    n = video.stat().st_size
    h = hashlib.sha256()
    with video.open("rb") as f:
        h.update(f.read(8 << 20))
        if n > 16 << 20:
            f.seek(-(8 << 20), 2)
            h.update(f.read())
    return f"{n}:{h.hexdigest()[:16]}"


def gan_file(phieu: dict, video: Path) -> None:
    """Gan ket qua cham vao DUNG file nay (Popost: ket luan buoc vao ban da render, render lai thi het hieu luc)."""
    phieu.setdefault("cham", {})["file"] = {"duong": str(video.resolve()), "dau_van": dau_van(video)}


def kiem_file_cham(phieu: dict) -> list[str]:
    f = (phieu.get("cham") or {}).get("file") or {}
    p = Path(f.get("duong") or "")
    if not f.get("duong") or not p.is_file():
        return ["cham.file: chưa gắn kết quả chấm vào file video nào (chạy `phieu_chot.py do <du_an> <video>`)"]
    if dau_van(p) != f.get("dau_van"):
        return [f"cham.file: {p.name} đã đổi sau khi chấm (render lại) -> chạy lại `do` và chấm lại các mục tay"]
    return []


def kiem_giao(phieu: dict, goc: Path) -> list[str]:
    """Loi cua cong truoc khi giao. Rong = duoc giao."""
    loi = kiem_phieu(phieu, goc)
    cham = phieu.get("cham") or {}
    for m, cach in MUC_CHAM.items():
        c = cham.get(m) or {}
        if c.get("ket_qua") != "PASS":
            loi.append(f"cham.{m}: {c.get('ket_qua') or 'chưa chấm'} ({cach})")
        elif _trong(c.get("bang_chung")) or not re.search(r"\d", c["bang_chung"]):
            loi.append(f"cham.{m}: PASS nhưng không có số đo thật trong bang_chung")
    loi += kiem_file_cham(phieu)
    loi += kiem_lop_chu(phieu, goc)
    loi += kiem_ban_nhap(phieu, goc)
    if ((phieu.get("tham_khao") or {}).get("thoi_luong")) and (cham.get("thoi_luong") or {}).get("ket_qua") != "PASS":
        loi.append(f"cham.thoi_luong: lệch quá {SAI_SO_THOI_LUONG:.0%} so với thời lượng tham khảo hoặc chưa đo")
    diem, muc = cham.get("diem"), phieu.get("muc_diem", DIEM_TOI_THIEU)
    if not isinstance(diem, (int, float)):
        loi.append("cham.diem: chưa tự chấm điểm")
    elif isinstance(muc, (int, float)) and diem < muc:
        loi.append(f"cham.diem: {diem:g} < {muc:g} -> sửa tiếp, không giao")
    return loi


def _chuan(chu: str) -> str:
    return " ".join(unicodedata.normalize("NFC", chu).split())


def kiem_lop_chu(phieu: dict, goc: Path) -> list[str]:
    """Soat lop chu da dat: khong de canh sach, CapCut khong qua day, banner dung nguyen van da duyet."""
    tep = goc / (phieu.get("lop_chu") or "lop_chu.json")
    try:
        lop = json.loads(tep.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return [f"lop_chu: không đọc được {tep.name} (ghi mọi lớp chữ đã đặt: loai, t0, t1, chu; không có chữ thì [])"]
    if not isinstance(lop, list):
        return [f"lop_chu: {tep.name} phải là danh sách"]
    loi = []
    for x in lop:
        if (x or {}).get("loai") not in LOAI_CHU or not isinstance(x.get("t0"), (int, float)) \
                or not isinstance(x.get("t1"), (int, float)):
            loi.append(f"lop_chu: {x} sai dạng (loai thuộc {sorted(LOAI_CHU)}, t0, t1 là giây)")
    if loi:
        return loi
    for c in phieu.get("canh_sach") or []:
        for x in lop:
            if x["t0"] < c["t1"] and x["t1"] > c["t0"]:
                loi.append(f"lop_chu: {x['loai']} '{x.get('chu', '')}' {x['t0']:g}-{x['t1']:g} s đè cảnh sạch "
                           f"{c['t0']:g}-{c['t1']:g} s ({c.get('ly_do', '')}) -> dời hoặc bỏ")
    toi_da = phieu.get("chu_toi_da_moi_phut", CHU_TOI_DA_MOI_PHUT)
    moc = sorted(x["t0"] for x in lop if x["loai"] == "capcut")
    for i, t in enumerate(moc):
        trong_phut = [m for m in moc[i:] if m < t + 60]
        if len(trong_phut) > toi_da:
            loi.append(f"lop_chu: chữ CapCut quá dày, {len(trong_phut)} chỗ trong 60 s từ {t:g} s (tối đa {toi_da:g})")
            break
    duyet = {_chuan(t) for t in phieu.get("ten_chuc_danh") or []}
    for x in lop:
        if x["loai"] == "banner" and _chuan(x.get("chu", "")) not in duyet:
            loi.append(f"lop_chu: banner '{x.get('chu', '')}' chưa duyệt trong ten_chuc_danh (sai một chữ cũng chặn)")
    return loi


def kiem_ban_nhap(phieu: dict, goc: Path) -> list[str]:
    bn = phieu.get("ban_nhap") or {}
    if not _file_co_that(bn.get("file", ""), goc):
        return ["ban_nhap: chưa có bản nháp cả phim (chạy `phieu_chot.py nhap <du_an> <video>` rồi gửi anh xem)"]
    if bn.get("nguoi_dung_duyet") is not True or _trong(bn.get("gop_y")):
        return ["ban_nhap: anh chưa xem bản nháp (ghi nguoi_dung_duyet: true, gop_y = nguyên văn lời anh)"]
    return []


def doc_phieu(du_an: Path) -> dict:
    return json.loads((du_an / TEN_PHIEU).read_text(encoding="utf-8"))


def ghi_phieu(du_an: Path, phieu: dict) -> None:
    (du_an / TEN_PHIEU).write_text(json.dumps(phieu, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def _dong_cuoi(chu: str) -> str:
    dong = [d.strip() for d in chu.splitlines() if d.strip()]
    return dong[-1][:300] if dong else ""


def do_may(du_an: Path, video: Path) -> dict:
    """Chay lan luot (mot viec nang mot luc) cac bo kiem may, ghi ket qua vao phieu."""
    lenh = {
        "do_to": [sys.executable, str(REPO / "scripts" / "video_qa.py"), str(video), "--strict", "--audio"],
        "tieng_cam": [sys.executable, str(SCRIPTS / "kiem_tieng_cam.py"), str(video)],
        "lap_canh": [sys.executable, str(SCRIPTS / "kiem_lap_canh.py"), str(video)],
    }
    phieu = doc_phieu(du_an)
    cham = phieu.setdefault("cham", {})
    for muc, cmd in lenh.items():
        r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
        cham[muc] = {"ket_qua": "PASS" if r.returncode == 0 else "FAIL",
                     "bang_chung": f"exit {r.returncode}: {_dong_cuoi(r.stdout + r.stderr)}"}
        print(f"{cham[muc]['ket_qua']}  {muc}  {cham[muc]['bang_chung']}")
    goc_tl = (phieu.get("tham_khao") or {}).get("thoi_luong")
    if goc_tl:
        r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                            str(video)], capture_output=True, text=True)
        tl = float(r.stdout.strip() or 0)
        lech = abs(tl - goc_tl) / goc_tl
        cham["thoi_luong"] = {"ket_qua": "PASS" if lech <= SAI_SO_THOI_LUONG else "FAIL",
                              "bang_chung": f"{tl:.2f} s so với {goc_tl:g} s, lệch {lech:.1%}"}
        print(f"{cham['thoi_luong']['ket_qua']}  thoi_luong  {cham['thoi_luong']['bang_chung']}")
    gan_file(phieu, video)
    ghi_phieu(du_an, phieu)
    return phieu


def lenh_nhap(video: Path, ra: Path) -> list[list[str]]:
    """Ban nhap 540p (nhe, nhanh) + bang khung 4 cot moi 10 s de anh xem ca nhip phim mot lan."""
    return [
        ["ffmpeg", "-y", "-v", "error", "-i", str(video), "-vf", "scale=-2:540", "-c:v", "libx264",
         "-preset", "veryfast", "-crf", "32", "-c:a", "aac", "-b:a", "96k", "-threads", "2", str(ra)],
        ["ffmpeg", "-y", "-v", "error", "-i", str(video), "-vf",
         "fps=1/10,scale=480:-2,drawtext=fontfile='C\\:/Windows/Fonts/arialbd.ttf':text='%{pts\\:hms}':x=8:y=8:fontsize=22:fontcolor=white:box=1:boxcolor=black@0.6,"
         "tile=4x6", "-frames:v", "1", str(ra.with_suffix(".jpg"))],
    ]


def lam_nhap(du_an: Path, video: Path, xem: bool = False) -> int:
    ra = du_an / "ra" / f"{video.stem}-nhap.mp4"
    cmds = lenh_nhap(video, ra)
    for c in cmds:
        print(" ".join(c))
    if xem:
        print("(chạy thử, chưa xuất gì)")
        return 0
    ra.parent.mkdir(parents=True, exist_ok=True)
    for c in cmds:
        r = subprocess.run(c, capture_output=True, text=True, encoding="utf-8", errors="replace")
        if r.returncode:
            print(f"FAIL  {_dong_cuoi(r.stderr)}", file=sys.stderr)
            return 1
    phieu = doc_phieu(du_an)
    phieu["ban_nhap"] = {"file": ra.relative_to(du_an).as_posix(), "nguoi_dung_duyet": False, "gop_y": ""}
    ghi_phieu(du_an, phieu)
    print(f"Bản nháp: {ra}\nBảng khung: {ra.with_suffix('.jpg')}\n"
          "Gửi anh xem cả phim, gom góp ý một lần, rồi ghi nguoi_dung_duyet + gop_y.")
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("viec", choices=["tao", "kiem", "nhap", "do", "giao"])
    ap.add_argument("du_an", type=Path)
    ap.add_argument("video", type=Path, nargs="?")
    ap.add_argument("--xem", action="store_true", help="nhap: in lệnh, không xuất")
    a = ap.parse_args(argv)
    if a.viec == "tao":
        if (a.du_an / TEN_PHIEU).exists():
            print(f"Đã có {a.du_an / TEN_PHIEU}, không ghi đè.")
            return 1
        ghi_phieu(a.du_an, phieu_mau())
        print(f"Đã tạo {a.du_an / TEN_PHIEU}. Điền các mục rồi đưa anh duyệt trước khi dựng.")
        return 0
    if a.viec == "nhap":
        if not a.video:
            ap.error("nhap cần đường dẫn video")
        try:
            return lam_nhap(a.du_an, a.video, a.xem)
        except (OSError, ValueError) as e:
            print(f"Không đọc được phiếu {a.du_an / TEN_PHIEU}: {e}", file=sys.stderr)
            return 2
    try:
        if a.viec == "do":
            if not a.video:
                ap.error("do cần đường dẫn video")
            do_may(a.du_an, a.video)
        phieu = doc_phieu(a.du_an)
    except (OSError, ValueError) as e:
        print(f"Không đọc được phiếu {a.du_an / TEN_PHIEU}: {e}", file=sys.stderr)
        return 2
    loi = kiem_giao(phieu, a.du_an) if a.viec in ("giao", "do") else kiem_phieu(phieu, a.du_an)
    for x in loi:
        print(f"FAIL  {x}")
    ten = "giao" if a.viec in ("giao", "do") else "dựng"
    print(f"KẾT LUẬN: {'ĐƯỢC ' + ten.upper() if not loi else 'CHƯA ĐƯỢC ' + ten.upper()} ({len(loi)} lỗi)")
    return 0 if not loi else 1


if __name__ == "__main__":
    raise SystemExit(main())

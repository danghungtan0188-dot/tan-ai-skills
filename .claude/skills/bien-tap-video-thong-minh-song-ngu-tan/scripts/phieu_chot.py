#!/usr/bin/env python3
"""Phieu chot dau + cong truoc khi giao cho moi video dung trong kenh/du-an/<ten>/.

Bai hoc 23/12/2026 (video "Tri an thuong binh"): sai giong (VieNeu thay Binh Phan), thua tieng do hoa,
loc tap am yeu, logo cat lai mat chu T xanh, giao ban tu cham 8,5 khi nguoi dung doi >= 9. Moi loi da
nam trong tai lieu nhung khong gi chan -> nguoi dung phai bat sua nhieu vong. Phieu nay bien no thanh chot chan:

    python phieu_chot.py nhan kenh/du-an/<ten> "<loi anh>" [--kich-ban FILE] [--theo DU_AN_TRUOC] [--xem]
                                                          # NHAN LENH: dien san phieu tu loi anh + kich ban + du an truoc
                                                          # + mac dinh kenh, ra MOT bang duyet-lan-dau.md cho anh duyet
    python phieu_chot.py tao  kenh/du-an/<ten>            # tao chot.json mau (mac dinh dung luat da chot)
    python phieu_chot.py mau  kenh/du-an/<ten> --giong G.wav --tieu-de A.jpg --the B.jpg --banner C.jpg --bang-canh D.jpg
                              --diem 9 --yeu "<cho yeu nhat>" [--xem]    # goi mau gui anh TRUOC khi dung (khong co the: --the khong)
    python phieu_chot.py duyet-mau kenh/du-an/<ten> "<nguyen van loi anh>"  # anh da nghe, xem mau; doi giong/mau sau do -> duyet lai
    python phieu_chot.py bai-hoc kenh/du-an/<ten> [SO "<cach tranh>"]   # loi cu lien quan; ghi cach tranh tung loi truoc khi dung
    python phieu_chot.py tham-dinh kenh/du-an/<ten> [BAO-CAO.json]      # khong co file: in de cho nguoi kiem rieng; co file: ghi ket qua
    python phieu_chot.py loi-lot kenh/du-an/<ten> "<loi anh thay sau khi giao>"   # ghi so theo doi
    python phieu_chot.py kiem kenh/du-an/<ten>            # truoc khi dung: phieu du muc + nguoi dung da duyet
    python phieu_chot.py nhap kenh/du-an/<ten> NHAP.mp4   # ban nhap nhanh (540p + bang khung) gui anh xem ca nhip phim
    python phieu_chot.py duyet-nhap kenh/du-an/<ten> "<nguyen van loi anh>"   # anh da xem ca phim nhap -> KHOA tung canh
    python phieu_chot.py doi-canh kenh/du-an/<ten> <ma canh | giay:giay> "<nguyen van loi anh>"  # chi canh anh gat moi duoc doi
    python phieu_chot.py do   kenh/du-an/<ten> BAN.mp4    # do may (video_qa, tieng cam, lap canh, giat hinh) ghi vao phieu
    python phieu_chot.py sua  kenh/du-an/<ten> "<cho>" "<loi>"      # ghi moi lan phai sua lai mot cho; qua 2 lan -> DUNG
    python phieu_chot.py quyet kenh/du-an/<ten> "<cho>" "<nguyen van loi anh>"   # anh da chon huong -> lam tiep
    python phieu_chot.py xuat kenh/du-an/<ten> [--xem]    # du cong giao thi chep dung file da cham ra Desktop
    python phieu_chot.py giao kenh/du-an/<ten>            # truoc khi giao: moi muc cham PASS co so do, diem >= muc
                                                          # va ket qua cham gan dung file (render lai -> cham lai)

Exit 0 = dat; 1 = chua dat (in tung loi); 2 = khong doc duoc phieu.
Hook kenh/hooks/chan_phieu_chot.py goi kiem/giao de chan lenh dung va lenh xuat ra Desktop.

Them 25/12/2026 (2 vong sua video 23/12 chua co gi chan + gom gop y vao 1 vong):
  canh_sach      khoanh khac chinh (trao so, trao bang) KHONG dat chu; [] = da hoi, khong co
  ten_chuc_danh  nguyen van chu banner anh da duyet; banner lech 1 chu la chan
  lop_chu.json   nguoi dung ghi moi lop chu da dat {loai: capcut|banner|the|chu, t0, t1, chu} de may soat
  ban_nhap       ban nhap ca phim anh da xem va gop y truoc khi lam ban dep

Them 02/01/2027 (phong su Cong an xa: thay canh anh da duyet, dai lua va chu ky lam lai nhieu lan):
  khoa / doi_canh  duyet-nhap khoa tung canh; canh nao khac ban da duyet ma khong co loi anh trong doi_canh -> khong dung, khong giao
  mau.hieu_ung     lua vang, chuyen canh, chu ky...: bang 2-4 kieu tren khung hinh that cho anh chon truoc khi lam ca phim
"""
from __future__ import annotations

import argparse
import csv
import datetime
import hashlib
import json
import re
import shutil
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
    "giat_hinh": "kiem_giat_hinh.py: chuyển động không giật đều nhịp (lệch số hình/giây)",
    "khop_ban_duyet": "so_ban_duyet.py: không cảnh nào khác bản anh đã duyệt, trừ cảnh anh đã gật",
    "thanh_phan_dung_lai": "soi phóng to logo/thẻ mở/kết so với file gốc (đủ màu, đúng file)",
}
MUC_MAY_DO = {"do_to", "lap_canh", "tieng_cam", "giat_hinh", "khop_ban_duyet"}
CHU_TOI_DA_MOI_PHUT = 3   # chu CapCut: toi da 3 cho trong 60 s bat ky (video 23/12 dat 12, bo 5 moi vua)
LOAI_CHU = {"capcut", "banner", "the", "chu"}
NHAN_GIONG_AI = "Giọng đọc trong video được tạo bằng AI."  # Nghi dinh 142/2026, Dieu 18: ghi o mo ta bai dang
# Goi mau (28/12/2026, video gia co de): dung xong ca phim moi dua nghe giong -> doc lai 24 cau, dung lai 20 canh.
MUC_MAU = {"giong": "giọng đọc", "tieu_de": "tiêu đề mở", "the": "thẻ đồ họa", "banner": "banner",
           "hieu_ung": "hiệu ứng (bảng 2–4 kiểu trên khung hình thật)", "bang_canh": "bảng cảnh"}
MAU_BAT_BUOC = ("giong", "bang_canh")
GIAY_MAU_GIONG = (10, 30)
SUA_TOI_DA = 2             # mot cho sua 2 lan chua duoc -> dung, neu nguyen nhan + lua chon, anh quyet (28/12/2026)
# Nguoi dung khong tu cham bai cua minh (30/12/2026): ban cuoi phai co nguoi khac xem va ghi bao cao rieng.
NGUOI_KIEM = ("video-reviewer", "kenh-kiem-dinh")   # hoac "người: <tên>"
MUC_THAM_DINH = {
    "hinh_khop_loi": "từng câu: hình có đúng ý câu không, mặt có bị cắt không",
    "canh_lap_rung": "xem cả phim: cảnh lặp, rung, đứng hình, phụ đề cũ còn sót",
    "chu_do_hoa": "chữ không che mặt, đủ dấu, đọc kịp, đúng tên và chức danh trong kịch bản",
    "mo_ket": "logo, thẻ mở, thẻ kết: đủ màu, không cụt, không giật",
    "giong": "nghe chép lại so kịch bản (NOT RUN được, nhưng phải ghi vào chua_kiem)",
}
_MOC = re.compile(r"\b\d{1,2}:\d{2}\b")
NHAT_KY = SCRIPTS.parent / "references" / "nhat-ky-ban-tin.md"
CHU_DE_BAI_HOC = {   # moi chu de lay bai hoc moi nhat, de ke hoach nao cung phai tra loi
    "giọng": r"giọng|đọc lại|phát âm|TTS",
    "chọn cảnh": r"lặp cảnh|cảnh lặp|\brung\b|đứng hình|flycam",
    "chữ, banner": r"banner|che mặt|phụ đề",
    "thẻ, đồ họa": r"\bthẻ\b|đồ họa|logo",
    "âm thanh": r"tạp âm|LUFS|tiếng thật|\brè\b|mối nối",
}
SO_BAI_HOC = 8
SO_THEO_DOI = "so-theo-doi.csv"
SAI_SO_THOI_LUONG = 0.10   # Popost: lech qua 10% so voi video tham khao / do dai da chot = hong (muc tieu 3%)


def phieu_mau() -> dict:
    return {
        "video": "",
        "giong": {
            "ten": GIONG_MAC_DINH,
            "cong_cu": "VietVoice-TTS",
            "file_mau": "~/.codex/skills/giong-doc-binh-phan/assets/mau-giong.wav",
            "nguoi_dung_chon": False,
            "nguoi_that": False,    # true = người đọc thật, không phải giọng AI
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
        "do_dai": None,             # giây, mục tiêu bản cuối
        "canh_sach": None,          # [{"mo_ta": "trao sổ", "t0": giay, "t1": giay}]; giây điền sau bản nháp; [] = không có
        "chu_toi_da_moi_phut": CHU_TOI_DA_MOI_PHUT,
        "ten_chuc_danh": None,      # ["Ông Ngô Văn Sơn – Thương binh, ấp Bình Thọ", ...]; [] = không banner tên
        "lop_chu": "lop_chu.json",
        "ban_nhap": {"file": "", "nguoi_dung_duyet": False, "gop_y": ""},
        "khoa": {},                 # lenh `duyet-nhap` tu ghi: dau van ban nhap + tung canh trong lich
        "doi_canh": [],             # lenh `doi-canh` tu ghi: [{"cho": "v3" hoac "312:318", "loi_anh"}]
        "tham_khao": {"video": "", "thoi_luong": None},
        "muc_diem": DIEM_TOI_THIEU,
        "mau": {},                  # lenh `mau` / `duyet-mau` tu ghi
        "bai_hoc": None,            # lenh `nhan` / `bai-hoc` tu lay tu nhat ky: [{"chu_de", "ngay", "bai", "cach_tranh"}]
        "tham_dinh": {},            # lenh `tham-dinh` tu ghi
        "giao": [],                 # lenh `xuat` tu ghi moi lan giao
        "loi_lot": [],              # lenh `loi-lot`: loi anh thay SAU khi giao
        "duyet": {"nguoi_dung": False, "ngay": "", "loi_duyet": ""},
        "sua": [],                  # [{"cho", "loi": [...], "quyet": [...]}] - lenh `sua` / `quyet` tu ghi
        "chua_kiem": None,          # ["giây 40-52: chưa nghe lại vì..."]; [] = không sót gì; bỏ trống là không được giao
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
            if t0 is None and t1 is None and not _trong((c or {}).get("mo_ta")):
                continue  # luc nhan lenh chua biet giay: chi can mo ta; giay bat buoc truoc khi giao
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
    return loi + kiem_bai_hoc(phieu) + kiem_mau(phieu, goc)


def _cau_hinh_mau(phieu: dict, goc: Path) -> dict:
    """Lua chon ma goi mau dai dien. Doi mot thu la mau cu khong con dung. Giong that su doc nam trong Excel cua khuon."""
    g = phieu.get("giong") or {}
    ra = {"giọng": [g.get("ten"), g.get("cong_cu"), g.get("file_mau")],
          "kiểu chữ": phieu.get("kieu_chu"), "banner": phieu.get("banner")}
    excel = goc / "du-an.xlsx"  # = khuon.TEN_EXCEL
    if excel.exists():
        from khuon_dung import bang
        chung = bang.doc(excel)["chung"]
        ra["giọng trong Excel"] = [chung.get(k) or "" for k in ("giong", "giong_them", "thu_muc_giong")]
    return ra


def _do_giay(tep: Path) -> float:
    if tep.suffix.lower() == ".wav":
        import wave
        try:
            with wave.open(str(tep)) as w:
                return w.getnframes() / w.getframerate()
        except (wave.Error, EOFError):
            pass  # wav dang float: de ffprobe do
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(tep)],
                       capture_output=True, text=True)
    try:
        return float(r.stdout.strip())
    except ValueError:
        raise ValueError(f"không đo được độ dài {tep.name}") from None


def ghi_mau(phieu: dict, goc: Path, tep: dict, diem, yeu: str) -> dict:
    """Ghi goi mau se gui anh. Goi moi xoa loi duyet cu. Sai -> ValueError, phieu giu nguyen."""
    ra = {}
    for muc, ten in MUC_MAU.items():
        f = tep.get(muc)
        if str(f) == "khong":
            if muc in MAU_BAT_BUOC:
                raise ValueError(f"{ten}: video nào cũng phải có mẫu này")
            ra[muc] = {"file": "khong"}
            continue
        if not f or not Path(f).is_file():
            raise ValueError(f"{ten}: không thấy file mẫu '{f or ''}' (video không có phần này thì ghi khong)")
        f = Path(f).resolve()
        ra[muc] = {"file": f.relative_to(goc.resolve()).as_posix() if f.is_relative_to(goc.resolve()) else f.as_posix(),
                   "dau_van": dau_van(f)}
    giong = Path(tep["giong"])
    giay = _do_giay(giong)
    if not GIAY_MAU_GIONG[0] <= giay <= GIAY_MAU_GIONG[1]:
        raise ValueError(f"giọng đọc: mẫu dài {giay:.1f} s, cần {GIAY_MAU_GIONG[0]}–{GIAY_MAU_GIONG[1]} s, đọc từ chính kịch bản này")
    if isinstance(diem, bool) or not isinstance(diem, (int, float)) or not 0 <= diem <= 10:
        raise ValueError("diem: phải tự chấm gói mẫu từ 0 đến 10")
    if _trong(yeu):
        raise ValueError("yeu: phải nói chỗ yếu nhất cho anh biết trước khi dựng")
    phieu["mau"] = {"tep": ra, "diem": diem, "yeu": _chuan(yeu), "cau_hinh": _cau_hinh_mau(phieu, goc)}
    phieu["lan_mau"] = phieu.get("lan_mau", 0) + 1
    return phieu["mau"]


def duyet_mau(phieu: dict, goc: Path, loi_anh: str) -> None:
    if _trong(loi_anh):
        raise ValueError("cần nguyên văn lời anh")
    loi = _lech_mau(phieu, goc)
    if loi:
        raise ValueError("; ".join(loi))
    phieu["mau"]["loi_duyet"] = _chuan(loi_anh)


def _lech_mau(phieu: dict, goc: Path) -> list[str]:
    """Goi mau thieu, hoac khong con dung voi thu sap dung."""
    m = phieu.get("mau")
    if not isinstance(m, dict) or not m.get("tep"):
        return ["mau: chưa gửi gói mẫu (giọng 10–30 s, tiêu đề, thẻ, banner, hiệu ứng, bảng cảnh) -> làm mẫu rồi chạy "
                "`phieu_chot.py mau`, gửi anh nghe và xem TRƯỚC khi dựng"]
    loi = []
    for muc in MUC_MAU:
        t = m["tep"].get(muc) or {}
        if t.get("file") == "khong" and muc not in MAU_BAT_BUOC:
            continue
        if not t.get("dau_van") or not _file_co_that(t.get("file", ""), goc):
            loi.append(f"mau.{muc}: không thấy file mẫu '{t.get('file', '')}'")
        elif dau_van(goc / t["file"]) != t["dau_van"]:
            loi.append(f"mau.{muc}: file mẫu đã đổi sau khi gửi -> chạy lại `mau` và xin duyệt lại")
    cu = m.get("cau_hinh") or {}
    for ten, gia in _cau_hinh_mau(phieu, goc).items():
        if cu.get(ten) != gia:
            loi.append(f"mau: {ten} đã đổi sau khi gửi mẫu ({cu.get(ten)} -> {gia}) -> làm mẫu mới, xin duyệt lại")
    return loi


def kiem_mau(phieu: dict, goc: Path) -> list[str]:
    loi = _lech_mau(phieu, goc)
    if not loi and _trong(phieu["mau"].get("loi_duyet")):
        loi.append("mau: anh chưa duyệt gói mẫu -> gửi anh nghe, xem, rồi `phieu_chot.py duyet-mau` bằng nguyên văn lời anh")
    return loi


# ---------- bai hoc cu ----------
def _dong_nhat_ky(tep: Path) -> list[dict]:
    ra = []
    for dong in tep.read_text(encoding="utf-8").splitlines() if tep.exists() else []:
        o = [c.strip() for c in dong.strip().strip("|").split("|")]
        if dong.startswith("| 20") and len(o) == 5 and re.search(r"\d", o[2]):  # co do dai = video that, bo dong nang cap cong cu
            ra.append({"ngay": o[0], "video": o[1], "bai": o[3]})
    return ra


def _tu_khoa(chu: str) -> set[str]:
    return {t for t in re.findall(r"\w+", unicodedata.normalize("NFC", chu).lower()) if len(t) > 3 and not t.isdigit()}


def bai_hoc_lien_quan(loi: str, tep: Path = NHAT_KY, toi_da: int = SO_BAI_HOC) -> list[dict]:
    """Bai moi nhat cua tung chu de, roi them bai co nhieu tu hiem trung voi loi giao. Cung dau vao -> cung ket qua."""
    ds = _dong_nhat_ky(tep)
    ra, dung = [], set()

    def them(i: int, chu_de: str) -> None:
        dung.add(i)
        ra.append({"chu_de": chu_de, "ngay": ds[i]["ngay"], "bai": ds[i]["bai"], "cach_tranh": ""})

    for chu_de, mau in CHU_DE_BAI_HOC.items():
        hop = [i for i, x in enumerate(ds) if i not in dung and len(re.findall(mau, x["bai"], re.I)) >= 2]
        if hop:
            them(max(hop, key=lambda i: (ds[i]["ngay"], i)), chu_de)
    tu = [_tu_khoa(x["video"] + " " + x["bai"]) for x in ds]
    can = _tu_khoa(loi)
    diem = {i: sum(1 / sum(w in t for t in tu) for w in can & tu[i]) for i in range(len(ds))
            if i not in dung and len(can & tu[i]) >= 2}
    for i in sorted(diem, key=lambda i: (-diem[i], -i))[:max(0, toi_da - len(ra))]:
        if diem[i] > 0:
            them(i, "giống việc này")
    return ra


def kiem_bai_hoc(phieu: dict) -> list[str]:
    ds = phieu.get("bai_hoc")
    if ds is None:
        return ["bai_hoc: chưa xem lại lỗi cũ -> phieu_chot.py bai-hoc <dự án>"]
    return [f"bai_hoc {i}: chưa ghi cách tránh ({x['chu_de']}) -> phieu_chot.py bai-hoc <dự án> {i} \"<cách tránh>\""
            for i, x in enumerate(ds, 1) if _trong(x.get("cach_tranh"))]


def in_bai_hoc(ds: list[dict]) -> str:
    dong = ["Lỗi cũ phải tránh lần này:"]
    for i, x in enumerate(ds, 1):
        bai = x["bai"] if len(x["bai"]) <= 420 else x["bai"][:417].rsplit(" ", 1)[0] + "…"
        dong += [f"  {i}. [{x['chu_de']}, {x['ngay']}] {bai}", f"     Cách tránh: {x.get('cach_tranh') or '(chưa ghi)'}"]
    return "\n".join(dong)


# ---------- nguoi khac kiem ----------
def de_tham_dinh(phieu: dict) -> dict:
    """De dua cho nguoi kiem rieng: KHONG co diem tu cham, de ho khong bi dan theo."""
    f = phieu["cham"]["file"]
    return {"nguoi_kiem": "", "file": f["duong"], "dau_van": f["dau_van"],
            "muc": {m: {"ket_qua": "", "bang_chung": "", "can_xem": cach} for m, cach in MUC_THAM_DINH.items()},
            "diem": None, "yeu_nhat": "", "chua_kiem": []}


def _loi_tham_dinh(td: dict, dau_van_cham: str, muc_diem: float) -> list[str]:
    if not td:
        return ["tham_dinh: chưa có người khác kiểm bản cuối -> phieu_chot.py tham-dinh <dự án> (người dựng không tự chấm)"]
    loi, ten = [], str(td.get("nguoi_kiem") or "").strip()
    if ten not in NGUOI_KIEM and not re.match(r"người:\s*\S", unicodedata.normalize("NFC", ten)):
        loi.append(f"tham_dinh.nguoi_kiem: '{ten}' phải là {', '.join(NGUOI_KIEM)} hoặc 'người: <tên>', khác người dựng")
    if td.get("dau_van") != dau_van_cham:
        loi.append("tham_dinh: báo cáo của bản khác (đã render lại) -> cho kiểm lại bản này")
    muc = td.get("muc") if isinstance(td.get("muc"), dict) else {}
    for m in MUC_THAM_DINH:
        c = muc.get(m) or {}
        kq, bc = c.get("ket_qua"), str(c.get("bang_chung") or "")
        if kq == "NOT RUN" and m == "giong" and td.get("chua_kiem"):
            continue
        if kq != "PASS":
            loi.append(f"tham_dinh.{m}: {kq or 'chưa kiểm'} {bc}".rstrip())
        elif not _MOC.search(bc):
            loi.append(f"tham_dinh.{m}: PASS nhưng không có mốc phút:giây đã xem")
    if _trong(td.get("yeu_nhat")):
        loi.append("tham_dinh.yeu_nhat: chưa nêu chỗ yếu nhất")
    diem = td.get("diem")
    if isinstance(diem, bool) or not isinstance(diem, (int, float)) or not 0 <= diem <= 10:
        loi.append("tham_dinh.diem: chưa có điểm 0–10")
    elif diem < muc_diem:
        loi.append(f"tham_dinh.diem: {diem:g} < {muc_diem:g} -> sửa tiếp, không giao")
    return loi


def kiem_tham_dinh(phieu: dict) -> list[str]:
    muc = phieu.get("muc_diem", DIEM_TOI_THIEU)
    return _loi_tham_dinh(phieu.get("tham_dinh") or {}, ((phieu.get("cham") or {}).get("file") or {}).get("dau_van"),
                          muc if isinstance(muc, (int, float)) else DIEM_TOI_THIEU)


# ---------- so theo doi ----------
COT_SO = ("video", "ngay_giao", "lan_giao", "diem_tu_cham", "diem_nguoi_kiem", "lan_gui_mau", "cho_phai_sua",
          "lan_bao_loi", "loi_lot", "loi_lot_la_gi")


def ghi_so(du_an: Path, phieu: dict) -> Path:
    """Mot du an mot dong trong kenh/du-an/so-theo-doi.csv, tinh lai tu phieu (mo duoc bang Excel)."""
    tep, ten = du_an.resolve().parent / SO_THEO_DOI, du_an.resolve().name
    cu = []
    if tep.exists():
        with tep.open(encoding="utf-8-sig", newline="") as f:
            cu = [r for r in csv.DictReader(f)]
    giao, sua, lot = phieu.get("giao") or [], phieu.get("sua") or [], phieu.get("loi_lot") or []
    dong = {"video": ten, "ngay_giao": giao[-1]["ngay"] if giao else "", "lan_giao": len(giao),
            "diem_tu_cham": (phieu.get("cham") or {}).get("diem"), "diem_nguoi_kiem": (phieu.get("tham_dinh") or {}).get("diem"),
            "lan_gui_mau": phieu.get("lan_mau", 0), "cho_phai_sua": len(sua), "lan_bao_loi": sum(len(x["loi"]) for x in sua),
            "loi_lot": len(lot), "loi_lot_la_gi": "; ".join(x["loi"] for x in lot)}
    vi_tri = next((i for i, r in enumerate(cu) if r.get("video") == ten), len(cu))
    cu[vi_tri:vi_tri + 1] = [dong]
    with tep.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, COT_SO, extrasaction="ignore")
        w.writeheader()
        w.writerows(cu)
    return tep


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


def _con_lai(x: dict) -> int:
    """So lan con duoc sua: moi lan anh quyet mo them SUA_TOI_DA lan."""
    return SUA_TOI_DA * (1 + len(x.get("quyet") or [])) - len(x.get("loi") or [])


def kiem_so_lan_sua(phieu: dict) -> list[str]:
    return [f"sua: '{x.get('cho')}' đã sửa {len(x['loi']) - 1} lần vẫn lỗi ({x['loi'][-1]}) -> DỪNG, nêu nguyên nhân và "
            "các lựa chọn, chờ anh quyết (phieu_chot.py quyet)" for x in phieu.get("sua") or [] if _con_lai(x) < 0]


def ghi_sua(phieu: dict, cho: str, loi: str) -> dict:
    """Ghi them mot lan bi loi o mot cho. Lan dau = phat hien; tu lan sau = sua roi van loi."""
    ds = phieu.setdefault("sua", [])
    x = next((d for d in ds if _chuan(d["cho"]).lower() == _chuan(cho).lower()), None)
    if x is None:
        x = {"cho": _chuan(cho), "loi": [], "quyet": []}
        ds.append(x)
    x["loi"].append(_chuan(loi))
    return x


def kiem_soi(goc: Path) -> list[str]:
    """Du an dung bang khuon (co lich.json): lan soi canh phai dat va khop lich dang dung."""
    p = goc / "lich.json"
    if not p.exists():
        return []
    import soi_lich
    try:
        ly_do = soi_lich.chan_dung(goc, json.loads(p.read_text(encoding="utf-8")))
    except (OSError, ValueError, KeyError) as e:
        ly_do = f"không đọc được lịch / kết quả soi: {e}"
    return [f"soi_canh: {ly_do}"] if ly_do else []


# ---------- khoa canh da duyet ----------
_KHOANG = re.compile(r"^(\d+(?:\.\d+)?):(\d+(?:\.\d+)?)$")


def canh_trong_lich(goc: Path) -> dict | None:
    """Moi canh lay khuc nao cua clip nao. None = du an khong dung khuon (khong co lich.json)."""
    p = goc / "lich.json"
    if not p.exists():
        return None
    import soi_lich
    ra: dict[str, list] = {}
    for k in soi_lich.khuc(json.loads(p.read_text(encoding="utf-8"))):
        ra.setdefault(k["ma"], []).append([k["clip"], round(float(k["vao"]), 2)])
    return ra


def duyet_nhap(phieu: dict, goc: Path, loi_anh: str) -> None:
    """Anh da xem ca phim nhap. Tu day bang canh bi khoa."""
    bn = phieu.get("ban_nhap") or {}
    if _trong(loi_anh):
        raise ValueError("cần nguyên văn lời anh")
    if not _file_co_that(bn.get("file", ""), goc):
        raise ValueError("chưa có bản nháp cả phim để duyệt")
    bn.update(nguoi_dung_duyet=True, gop_y=_chuan(loi_anh))
    phieu["khoa"] = {"file": bn["file"], "dau_van": dau_van(goc / bn["file"]), "canh": canh_trong_lich(goc)}
    phieu["doi_canh"] = []


def ghi_doi_canh(phieu: dict, cho: str, loi_anh: str) -> None:
    """cho = ma canh (v3) hoac khuc giay (312:318), dung loi anh vua gat."""
    if _trong(loi_anh):
        raise ValueError("cần nguyên văn lời anh: cảnh đã duyệt chỉ đổi khi anh gật")
    if not phieu.get("khoa"):
        raise ValueError("chưa khóa bảng cảnh (chạy duyet-nhap trước)")
    cho = str(cho or "").strip()
    m = _KHOANG.match(cho)
    if m and not float(m[1]) < float(m[2]):
        raise ValueError(f"khúc {cho}: giây đầu phải nhỏ hơn giây cuối")
    canh = phieu["khoa"].get("canh")
    if not m and (canh is None or cho not in canh):
        raise ValueError(f"'{cho}' không phải mã cảnh trong bản đã duyệt; dự án không dùng khuôn thì ghi khúc giây, vd 312:318")
    phieu.setdefault("doi_canh", []).append({"cho": cho, "loi_anh": _chuan(loi_anh)})


def kiem_khoa(phieu: dict, goc: Path) -> list[str]:
    """Truoc khi dung: bang canh trong lich phai dung ban da duyet, tru canh anh da gat. Chua duyet nhap thi chua khoa gi."""
    k = phieu.get("khoa") or {}
    if not k:
        return []
    if not _file_co_that(k.get("file", ""), goc) or dau_van(goc / k["file"]) != k.get("dau_van"):
        return ["khoa: bản nháp đã duyệt bị đổi hoặc mất -> gửi anh xem lại bản nháp, rồi duyet-nhap"]
    cu, moi = k.get("canh"), canh_trong_lich(goc)
    if cu is None or moi is None:
        return []
    gat = {d["cho"] for d in phieu.get("doi_canh") or []}
    return [f"khoa: cảnh '{ma}' khác bản anh đã duyệt -> trả lại cảnh cũ, hoặc gửi ảnh cũ/mới cho anh, anh gật mới chạy "
            f'phieu_chot.py doi-canh <dự án> {ma} "<lời anh>"'
            for ma in sorted({*cu, *moi}) if cu.get(ma) != moi.get(ma) and ma not in gat]


def khoang_duoc_doi(phieu: dict) -> list[str]:
    return [d["cho"] for d in phieu.get("doi_canh") or [] if _KHOANG.match(d["cho"])]


def do_khop_duyet(phieu: dict, du_an: Path, video: Path) -> dict:
    """Muc cham khop_ban_duyet. Khuon: so lich (nhap ghep clip tho, hinh the khac ban cuoi). Khong khuon: so tung khung."""
    k = phieu.get("khoa") or {}
    if not k:
        return {"ket_qua": "FAIL", "bang_chung": "chưa khóa bản nháp (duyet-nhap)"}
    loi = kiem_khoa(phieu, du_an)
    if loi or k.get("canh") is not None:
        return {"ket_qua": "FAIL" if loi else "PASS",
                "bang_chung": loi[0] if loi else f"{len(k['canh'])} cảnh đúng lịch đã duyệt, {len(phieu.get('doi_canh') or [])} cảnh anh cho đổi"}
    cmd = [sys.executable, str(SCRIPTS / "so_ban_duyet.py"), str(du_an / k["file"]), str(video)]
    for x in khoang_duoc_doi(phieu):
        cmd += ["--cho-phep", x]
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode:
        print(r.stdout.strip())
    return {"ket_qua": "PASS" if r.returncode == 0 else "FAIL", "bang_chung": f"exit {r.returncode}: {_dong_cuoi(r.stdout + r.stderr)}"}


def kiem_truoc_khi_dung(phieu: dict, goc: Path) -> list[str]:
    """Cong dung day du, dung chung cho khuon.py va hook."""
    return kiem_phieu(phieu, goc) + kiem_so_lan_sua(phieu) + kiem_khoa(phieu, goc)


def kiem_giao(phieu: dict, goc: Path) -> list[str]:
    """Loi cua cong truoc khi giao. Rong = duoc giao."""
    loi = kiem_truoc_khi_dung(phieu, goc) + kiem_soi(goc)
    cham = phieu.get("cham") or {}
    for m, cach in MUC_CHAM.items():
        c = cham.get(m) or {}
        if c.get("ket_qua") != "PASS":
            loi.append(f"cham.{m}: {c.get('ket_qua') or 'chưa chấm'} ({cach})")
        elif _trong(c.get("bang_chung")) or not re.search(r"\d", c["bang_chung"]):
            loi.append(f"cham.{m}: PASS nhưng không có số đo thật trong bang_chung")
    ck = phieu.get("chua_kiem")
    if not isinstance(ck, list) or any(_trong(x) for x in ck):
        loi.append("chua_kiem: chưa khai chỗ nào chưa kiểm được (không sót gì thì ghi [])")
    loi += kiem_file_cham(phieu)
    loi += kiem_tham_dinh(phieu)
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
        if c.get("t0") is None or c.get("t1") is None:
            loi.append(f"canh_sach: '{c.get('mo_ta', '')}' chưa có giây trên bản cuối (xem bản nháp rồi điền t0, t1)")
            continue
        for x in lop:
            if x["t0"] < c["t1"] and x["t1"] > c["t0"]:
                loi.append(f"lop_chu: {x['loai']} '{x.get('chu', '')}' {x['t0']:g}-{x['t1']:g} s đè cảnh sạch "
                           f"{c['t0']:g}-{c['t1']:g} s ({c.get('mo_ta') or c.get('ly_do', '')}) -> dời hoặc bỏ")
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
        return ['ban_nhap: anh chưa xem bản nháp (anh xem xong: phieu_chot.py duyet-nhap <dự án> "<nguyên văn lời anh>")']
    if not phieu.get("khoa"):
        return ["ban_nhap: chưa khóa bảng cảnh đã duyệt -> phieu_chot.py duyet-nhap"]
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
        "giat_hinh": [sys.executable, str(SCRIPTS / "kiem_giat_hinh.py"), str(video)],
    }
    phieu = doc_phieu(du_an)
    cham = phieu.setdefault("cham", {})
    for muc, cmd in lenh.items():
        r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
        cham[muc] = {"ket_qua": "PASS" if r.returncode == 0 else "FAIL",
                     "bang_chung": f"exit {r.returncode}: {_dong_cuoi(r.stdout + r.stderr)}"}
        print(f"{cham[muc]['ket_qua']}  {muc}  {cham[muc]['bang_chung']}")
    cham["khop_ban_duyet"] = do_khop_duyet(phieu, du_an, video)
    print(f"{cham['khop_ban_duyet']['ket_qua']}  khop_ban_duyet  {cham['khop_ban_duyet']['bang_chung']}")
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
    phieu["khoa"] = {}
    ghi_phieu(du_an, phieu)
    print(f"Bản nháp: {ra}\nBảng khung: {ra.with_suffix('.jpg')}\n"
          "Gửi anh xem cả phim, gom góp ý một lần, rồi chạy duyet-nhap bằng nguyên văn lời anh.")
    return 0


def nhan_mo_ta(phieu: dict) -> str:
    """Dong phai dan vao mo ta bai dang. Chi bo khi phieu ghi giong.nguoi_that: true (nguoi doc that)."""
    return "" if (phieu.get("giong") or {}).get("nguoi_that") is True else NHAN_GIONG_AI


def bien_ban(phieu: dict, ra: Path) -> str:
    """Bien ban giao: bang chung tung muc, cho sua nhieu lan, cho chua kiem duoc. Chi lay tu phieu, khong them loi."""
    c, o = phieu["cham"], lambda s: str(s).replace("|", "/").replace("\n", " ")
    dong = [f"# Biên bản giao: {phieu['video']}", "", f"- File: `{ra}`", f"- Dấu vân tay: `{c['file']['dau_van']}`",
            f"- Điểm tự chấm: {c['diem']:g} (mức đòi {phieu.get('muc_diem', DIEM_TOI_THIEU):g})",
            f"- Người kiểm riêng: {o(phieu['tham_dinh']['nguoi_kiem'])}, {phieu['tham_dinh']['diem']:g} điểm; "
            f"yếu nhất: {o(phieu['tham_dinh']['yeu_nhat'])}",
            f"- Duyệt kế hoạch ({phieu['duyet']['ngay']}): “{o(phieu['duyet']['loi_duyet'])}”",
            f"- Góp ý bản nháp: “{o(phieu['ban_nhap']['gop_y'])}”", "",
            "| Mục | Kết quả | Ai kiểm | Bằng chứng |", "|---|---|---|---|"]
    for m in [*MUC_CHAM, *(["thoi_luong"] if "thoi_luong" in c else [])]:
        ai = "máy đo" if m in MUC_MAY_DO | {"thoi_luong"} else "người dựng"
        dong.append(f"| {m} | {c[m]['ket_qua']} | {ai} | {o(c[m]['bang_chung'])} |")
    for m in MUC_THAM_DINH:
        x = phieu["tham_dinh"]["muc"][m]
        dong.append(f"| kiểm riêng: {m} | {x['ket_qua']} | {o(phieu['tham_dinh']['nguoi_kiem'])} | {o(x['bang_chung'])} |")
    chua = [*phieu["chua_kiem"], *(phieu["tham_dinh"].get("chua_kiem") or [])]
    dong += ["", "## Chỗ chưa kiểm được", *([f"- {o(x)}" for x in chua] or ["- Không có"])]
    if phieu.get("sua"):
        dong += ["", "## Chỗ đã phải sửa", *[f"- {o(x['cho'])}: {len(x['loi'])} lần báo lỗi, lần cuối: {o(x['loi'][-1])}"
                                            for x in phieu["sua"]]]
    if nhan_mo_ta(phieu):
        dong += ["", "## Dán vào mô tả khi đăng", "", nhan_mo_ta(phieu)]
    return "\n".join(dong) + "\n"


def xuat(du_an: Path, dich: Path | None = None, xem: bool = False) -> int:
    """Chep DUNG file da cham ra Desktop khi du cong giao. Khong ghi de: trung ten thi them -2, -3."""
    phieu = doc_phieu(du_an)
    loi = kiem_giao(phieu, du_an)
    if loi:
        for x in loi:
            print(f"FAIL  {x}")
        print(f"KẾT LUẬN: CHƯA ĐƯỢC GIAO ({len(loi)} lỗi), chưa chép gì")
        return 1
    nguon = Path(phieu["cham"]["file"]["duong"])
    dich = dich or Path.home() / "Desktop"
    ra, i = dich / f"{du_an.resolve().name}{nguon.suffix}", 2
    while ra.exists():
        ra, i = dich / f"{du_an.resolve().name}-{i}{nguon.suffix}", i + 1
    if xem:
        print(f"Sẽ chép {nguon} -> {ra} (chạy thử, chưa chép)")
        return 0
    shutil.copy2(nguon, ra)
    if dau_van(ra) != phieu["cham"]["file"]["dau_van"]:
        print(f"FAIL  {ra} khác bản đã chấm, chép lại", file=sys.stderr)
        return 1
    bb = du_an / "ra" / "bien-ban-giao.md"
    bb.parent.mkdir(parents=True, exist_ok=True)
    bb.write_text(bien_ban(phieu, ra), encoding="utf-8")
    phieu.setdefault("giao", []).append({"ngay": datetime.date.today().isoformat(), "file": str(ra)})
    ghi_phieu(du_an, phieu)
    try:
        print(f"Sổ theo dõi: {ghi_so(du_an, phieu)}")
    except OSError as e:   # so dang mo trong Excel: van da giao xong, chi nhac
        print(f"CHƯA GHI sổ theo dõi ({e}) -> đóng Excel, lần `loi-lot` hoặc `xuat` sau sẽ ghi lại")
    print(f"ĐÃ GIAO: {ra} (khớp bản đã chấm)\nBiên bản: {bb}")
    if nhan_mo_ta(phieu):
        print(f"NHỚ dán vào mô tả khi đăng: {nhan_mo_ta(phieu)}")
    return 0


# ---------- nhan lenh ----------
GIONG_BIET = {  # ten anh hay goi -> (ten, cong cu, file mau)
    "bình phan": (GIONG_MAC_DINH, "VietVoice-TTS", "~/.codex/skills/giong-doc-binh-phan/assets/mau-giong.wav"),
    "hùng tân": ("Hùng Tân chân thật", "VieNeu-TTS", "~/.tan-giong-doc-ban-tin/voices/giong_cua_toi.json"),
    "mc": ("MC Đài An Thạnh Thủy", "VieNeu-TTS", "~/.tan-giong-doc-ban-tin/voices/giong_cua_toi.json"),
}
# Mac dinh kenh da chot (23-24/12/2026, quy-trinh-phong-su-trao-qua.md); file that lay tu du an truoc.
MAC_DINH_KENH = {
    "kieu_chu": "bo_chu.py que-huong (chữ CapCut vàng phát sáng)",
    "banner": "banner_dai.py thuc-hien --mau do",
    "thanh_phan_dung_lai": [("thẻ mở/kết laser", "dh/kl"), ("logo", "dh/lop/logo-mau.png")],
}
TU_CANH_CHINH = ("trao", "tặng", "cắt băng", "ký kết", "khánh thành", "gắn huy hiệu", "bỏ phiếu", "khen thưởng")
_HO = r"[A-ZĐÀ-Ỹ][a-zà-ỹđ]+"
_TEN = re.compile(rf"\b(Ông|Bà|ông|bà|Đồng chí|đồng chí)\s+((?:{_HO}\s){{1,3}}{_HO})((?:,| –| -)\s[^.;:,\n]{{3,60}})?")


def _so_giay(loi: str) -> int | None:
    m = re.search(r"(\d+):(\d{2})\b", loi)
    if m:
        return int(m.group(1)) * 60 + int(m.group(2))
    m = re.search(r"(\d+)\s*phút\s*(\d+)", loi, re.I)  # "3 phút 30", "3 phút 30 giây"
    if m:
        return int(m.group(1)) * 60 + int(m.group(2))
    m = re.search(r"(\d+(?:[.,]\d+)?)\s*(phút|giây|s\b)", loi, re.I)
    if not m:
        return None
    v = float(m.group(1).replace(",", "."))
    return round(v * 60 if m.group(2).lower() == "phút" else v)


def _tieng_that(loi: str) -> bool | None:
    l = loi.lower()
    if re.search(r"không\s+(có\s+)?(phỏng vấn|tiếng thật|tiếng gốc)|chỉ giọng đọc", l):
        return False
    if re.search(r"phỏng vấn|tiếng thật|tiếng gốc|lời nhân vật", l):
        return True
    return None


_VAI = ("thương binh", "cựu chiến binh", "liệt sĩ", "chủ tịch", "phó chủ tịch", "bí thư", "phó bí thư", "trưởng ấp",
        "giám đốc", "nghệ nhân", "anh hùng lao động")
_VAI_TEN = re.compile(rf"\b((?i:{'|'.join(_VAI)}))\s+((?:{_HO}\s){{1,3}}{_HO}(?:\s+và\s+(?:{_HO}\s){{1,3}}{_HO})*)")


def do_ten_chuc_danh(chu: str) -> list[str]:
    """Ung vien ten + chuc danh trong kich ban (anh duyet nguyen van truoc khi lam banner).
    Hai kieu: "Ong X, chuc danh" va "chuc danh X va Y" (kich ban video tri an 23/12)."""
    ra = []
    for m in _VAI_TEN.finditer(chu):
        for ten_ng in re.split(r"\s+và\s+", m.group(2)):
            x = _chuan(f"{ten_ng} – {m.group(1).lower()}")
            if x not in ra:
                ra.append(x)
    for m in _TEN.finditer(chu):
        x = f"{m.group(1)[0].upper()}{m.group(1)[1:]} {m.group(2)}" + (m.group(3) or "")
        x = _chuan(x)
        if x not in ra:
            ra.append(x)
    return ra


def _tim_du_an_truoc(du_an: Path) -> Path | None:
    """Du an gan nhat (cung thu muc cha) co logo mau cua kenh."""
    ung = [d for d in du_an.resolve().parent.iterdir()
           if d.is_dir() and d.resolve() != du_an.resolve() and (d / "dh" / "lop" / "logo-mau.png").exists()]
    return max(ung, key=lambda d: d.stat().st_mtime) if ung else None


def nhan_lenh(du_an: Path, loi: str, kich_ban: Path | None = None, du_an_truoc: Path | None = None,
              ten: str | None = None) -> tuple[dict, dict]:
    """Dien san phieu tu loi anh -> kich ban -> chot.json du an truoc -> mac dinh kenh. Tra (phieu, nguon tung muc)."""
    p, nguon = phieu_mau(), {}
    l = loi.lower()
    p["video"] = ten or re.sub(r"^(dựng|làm|edit|cắt|tạo)\s+", "", re.split(r"[,.;\n]", loi.strip())[0], flags=re.I)[:80]
    p["video"] = p["video"][:1].upper() + p["video"][1:]
    nguon["video"] = "anh nói"
    cu = {}
    if du_an_truoc and (du_an_truoc / TEN_PHIEU).exists():
        cu = json.loads((du_an_truoc / TEN_PHIEU).read_text(encoding="utf-8"))
    ten_truoc = f"video trước: {du_an_truoc.resolve().name}" if du_an_truoc else ""
    # giong
    goi = next((k for k in GIONG_BIET if re.search(rf"giọng\s+(đọc\s+)?{k}", l)), None)
    if goi:
        g = GIONG_BIET[goi]
        p["giong"] = {"ten": g[0], "cong_cu": g[1], "file_mau": g[2], "nguoi_dung_chon": True}
        nguon["giong"] = "anh nói"
    elif cu.get("giong"):
        p["giong"] = cu["giong"]; nguon["giong"] = ten_truoc
    else:
        nguon["giong"] = "mặc định kênh"
    # do dai, tieng that
    p["do_dai"] = _so_giay(loi)
    nguon["do_dai"] = "anh nói" if p["do_dai"] else "cần anh quyết"
    p["tieng_that"] = _tieng_that(loi)
    nguon["tieng_that"] = "anh nói" if p["tieng_that"] is not None else "cần anh quyết"
    # chu, banner, tieng do hoa, loc, mat do chu
    for m in ("kieu_chu", "banner", "tieng_do_hoa", "loc_tap_am", "chu_toi_da_moi_phut"):
        if cu.get(m) not in (None, ""):
            p[m] = cu[m]; nguon[m] = ten_truoc
        else:
            if m in MAC_DINH_KENH:
                p[m] = MAC_DINH_KENH[m]
            nguon[m] = "mặc định kênh"
    # thanh phan dung lai: dung file THAT cua du an truoc, khong tu lam ban thay
    tp = []
    for ten_tp, rel in MAC_DINH_KENH["thanh_phan_dung_lai"]:
        f = (du_an_truoc / rel) if du_an_truoc else None
        tp.append({"ten": ten_tp, "file_goc": f.resolve().as_posix() if f and f.exists() else ""})
    p["thanh_phan_dung_lai"] = tp
    nguon["thanh_phan_dung_lai"] = ten_truoc if all(t["file_goc"] for t in tp) else "cần anh quyết"
    # canh sach, ten chuc danh
    kb = kich_ban.read_text(encoding="utf-8") if kich_ban else ""
    tu = [t for t in TU_CANH_CHINH if t in l or t in kb.lower()]
    p["canh_sach"] = [{"mo_ta": f"khoảnh khắc {t} (không đặt chữ)", "t0": None, "t1": None} for t in tu]
    nguon["canh_sach"] = "đề xuất từ lời anh/kịch bản, giây điền sau bản nháp" if tu else "cần anh quyết"
    if not tu:
        p["canh_sach"] = None
    p["ten_chuc_danh"] = do_ten_chuc_danh(kb) if kb else None
    nguon["ten_chuc_danh"] = "cần anh duyệt nguyên văn" if p["ten_chuc_danh"] else "cần anh quyết"
    p["nguon_dien"] = nguon
    p["bai_hoc"] = bai_hoc_lien_quan(loi + " " + kb)
    return p, nguon


_NHAN_MUC = {"video": "Tên video", "giong": "Giọng đọc", "do_dai": "Độ dài", "tieng_that": "Tiếng thật (phỏng vấn)",
             "kieu_chu": "Kiểu chữ", "banner": "Banner tên", "tieng_do_hoa": "Tiếng đồ họa", "loc_tap_am": "Lọc tạp âm",
             "chu_toi_da_moi_phut": "Mật độ chữ CapCut", "thanh_phan_dung_lai": "Thẻ mở/kết, logo",
             "canh_sach": "Cảnh không đặt chữ", "ten_chuc_danh": "Tên, chức danh trên banner"}


def _gia_tri(m: str, v) -> str:
    if m == "giong":
        return f"{v['ten']} ({v['cong_cu']})"
    if m == "do_dai":
        return f"{v // 60} phút {v % 60:02d} giây" if v else "—"
    if m == "tieng_that":
        return {True: "có", False: "không"}.get(v, "—")
    if m == "loc_tap_am":
        return "bộ lọc chuẩn đã chốt" if v == LOC_CHUAN else "khác chuẩn"
    if m == "chu_toi_da_moi_phut":
        return f"tối đa {v} chỗ / 60 giây"
    if m == "thanh_phan_dung_lai":
        return "<br>".join(f"{t['ten']}: `{t['file_goc'] or 'chưa có'}`" for t in v)
    if m == "canh_sach":
        return "<br>".join(c["mo_ta"] for c in v) if v else "—"
    if m == "ten_chuc_danh":
        return "<br>".join(v) if v else "—"
    return str(v) if v not in (None, "") else "—"


def bang_duyet(p: dict, nguon: dict) -> str:
    """MOT bang cho anh duyet mot lan: muc, gia tri, nguon. Muc 'can anh' gom lai cuoi bang."""
    dong = ["## Duyệt một lần trước khi dựng", "", f"**{p['video']}**", "", "| Mục | Giá trị | Nguồn |", "|---|---|---|"]
    for m, ten in _NHAN_MUC.items():
        dong.append(f"| {ten} | {_gia_tri(m, p.get(m))} | {nguon.get(m, 'mặc định kênh')} |")
    hoi = [_NHAN_MUC[m] for m in _NHAN_MUC if str(nguon.get(m, "")).startswith("cần anh")]
    dong += ["", "**Cần anh quyết / duyệt:** " + (", ".join(hoi) if hoi else "không còn mục nào"),
             "", "Anh sửa mục nào thì nói, không thì trả lời \"duyệt\". Em ghi `duyet` vào chot.json rồi mới dựng."]
    return "\n".join(dong) + "\n"


def _lenh_mau(a) -> int:
    try:
        p = doc_phieu(a.du_an)
    except (OSError, ValueError) as e:
        print(f"Không đọc được phiếu {a.du_an / TEN_PHIEU}: {e}", file=sys.stderr)
        return 2
    try:
        if a.viec == "duyet-mau":
            duyet_mau(p, a.du_an, a.video)
        else:
            ghi_mau(p, a.du_an, {k: getattr(a, k) for k in MUC_MAU}, a.diem, a.yeu)
    except ValueError as e:
        print(f"CHƯA GHI: {e}")
        return 1
    m = p["mau"]
    if a.viec == "duyet-mau":
        print(f"Đã ghi lời duyệt gói mẫu: {m['loi_duyet']}")
    else:
        for k, ten in MUC_MAU.items():
            print(f"  {ten}: {m['tep'][k]['file']}")
        print(f"  tự chấm {m['diem']:g}/10, yếu nhất: {m['yeu']}")
    if a.xem:
        print("(chạy thử, chưa ghi gì)")
        return 0
    ghi_phieu(a.du_an, p)
    if a.viec == "mau":
        print("Gửi anh các file trên, CHỜ anh trả lời, rồi chạy duyet-mau.")
    return 0


def _lenh_so_sach(a) -> int:
    """bai-hoc, tham-dinh, loi-lot."""
    try:
        p = doc_phieu(a.du_an)
    except (OSError, ValueError) as e:
        print(f"Không đọc được phiếu {a.du_an / TEN_PHIEU}: {e}", file=sys.stderr)
        return 2
    if a.viec == "bai-hoc":
        if p.get("bai_hoc") is None:
            p["bai_hoc"] = bai_hoc_lien_quan(str(p.get("video") or ""))
        if a.video:
            if not a.video.isdigit() or not 1 <= int(a.video) <= len(p["bai_hoc"]) or _trong(a.loi):
                print(f'Cần số từ 1 tới {len(p["bai_hoc"])} và "<cách tránh>"')
                return 1
            p["bai_hoc"][int(a.video) - 1]["cach_tranh"] = _chuan(a.loi)
        print(in_bai_hoc(p["bai_hoc"]))
        loi = kiem_bai_hoc(p)
    elif a.viec == "tham-dinh":
        loi = kiem_file_cham(p)
        if loi:
            print(f"CHƯA GHI: {loi[0]}")
            return 1
        if not a.video:
            print(json.dumps(de_tham_dinh(p), ensure_ascii=False, indent=2))
            print("Đưa đề này cho người kiểm riêng, KHÔNG kèm điểm tự chấm. Điền xong: phieu_chot.py tham-dinh <dự án> <báo cáo.json>",
                  file=sys.stderr)
            return 0
        try:
            td = json.loads(Path(a.video).read_text(encoding="utf-8-sig"))
        except (OSError, ValueError) as e:
            print(f"Không đọc được báo cáo {a.video}: {e}", file=sys.stderr)
            return 2
        if not isinstance(td, dict):
            print("Báo cáo sai dạng: phải theo đúng đề đã in")
            return 1
        p["tham_dinh"] = td
        loi = kiem_tham_dinh(p)
    else:
        if _trong(a.video):
            print('loi-lot cần "<lỗi anh thấy>"')
            return 1
        p.setdefault("loi_lot", []).append({"ngay": datetime.date.today().isoformat(), "loi": _chuan(a.video)})
        loi = []
    for x in loi:
        print(f"FAIL  {x}")
    if a.xem:
        print("(chạy thử, chưa ghi gì)")
        return 1 if loi else 0
    ghi_phieu(a.du_an, p)
    if a.viec == "loi-lot":
        try:
            print(f"Đã ghi {ghi_so(a.du_an, p)}. Tìm chốt nào đáng lẽ bắt được lỗi này rồi sửa chốt đó (/rut-kinh-nghiem).")
        except OSError as e:
            print(f"Đã ghi vào phiếu, CHƯA ghi được sổ ({e}) -> đóng Excel rồi chạy lại xuat/loi-lot", file=sys.stderr)
            return 1
    return 1 if loi else 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("viec", choices=["nhan", "tao", "kiem", "nhap", "do", "giao", "sua", "quyet", "xuat", "mau", "duyet-mau",
                                     "bai-hoc", "tham-dinh", "loi-lot", "duyet-nhap", "doi-canh"])
    ap.add_argument("du_an", type=Path)
    ap.add_argument("video", nargs="?", help="nhap/do: đường dẫn video; nhan: nguyên văn lời anh; sua/quyet: tên chỗ")
    ap.add_argument("loi", nargs="?", help="sua: lỗi thấy được; quyet: nguyên văn lời anh")
    ap.add_argument("--xem", action="store_true", help="nhan/nhap/xuat: in kết quả, không ghi file")
    ap.add_argument("--kich-ban", type=Path, help="nhan: file kịch bản để dò tên, chức danh, cảnh chính")
    ap.add_argument("--theo", type=Path, help="nhan: dự án trước để lấy lựa chọn và file thẻ/logo (mặc định: dự án gần nhất)")
    ap.add_argument("--ten", help="nhan: tên video")
    for muc, ten in MUC_MAU.items():
        ap.add_argument("--" + muc.replace("_", "-"), help=f"mau: file mẫu {ten}"
                        + ("" if muc in MAU_BAT_BUOC else ", hoặc khong"))
    ap.add_argument("--diem", type=float, help="mau: điểm tự chấm gói mẫu, 0–10")
    ap.add_argument("--yeu", help="mau: chỗ yếu nhất, nói thật với anh")
    a = ap.parse_args(argv)
    if a.viec in ("mau", "duyet-mau"):
        return _lenh_mau(a)
    if a.viec in ("duyet-nhap", "doi-canh"):
        try:
            p = doc_phieu(a.du_an)
        except (OSError, ValueError) as e:
            print(f"Không đọc được phiếu {a.du_an / TEN_PHIEU}: {e}", file=sys.stderr)
            return 2
        try:
            duyet_nhap(p, a.du_an, a.video) if a.viec == "duyet-nhap" else ghi_doi_canh(p, a.video, a.loi)
        except ValueError as e:
            print(f"CHƯA GHI: {e}")
            return 1
        if a.xem:
            print("(chạy thử, chưa ghi gì)")
            return 0
        ghi_phieu(a.du_an, p)
        print("Đã khóa bảng cảnh: từ giờ chỉ đổi cảnh anh gật (doi-canh)." if a.viec == "duyet-nhap"
              else f"Được đổi {a.video}. Mọi cảnh khác giữ nguyên.")
        return 0
    if a.viec in ("bai-hoc", "tham-dinh", "loi-lot"):
        return _lenh_so_sach(a)
    if a.viec == "nhan":
        if not a.video:
            ap.error("nhan cần nguyên văn lời anh")
        if (a.du_an / TEN_PHIEU).exists():
            print(f"Đã có {a.du_an / TEN_PHIEU}, không ghi đè.")
            return 1
        truoc = a.theo or _tim_du_an_truoc(a.du_an) if a.du_an.exists() else a.theo
        p, nguon = nhan_lenh(a.du_an, a.video, a.kich_ban, truoc, a.ten)
        bang = bang_duyet(p, nguon)
        print(bang)
        print(in_bai_hoc(p["bai_hoc"]))
        if a.xem:
            print("(chạy thử, chưa ghi gì)")
            return 0
        a.du_an.mkdir(parents=True, exist_ok=True)
        ghi_phieu(a.du_an, p)
        (a.du_an / "duyet-lan-dau.md").write_text(bang, encoding="utf-8")
        print(f"Đã ghi {a.du_an / TEN_PHIEU} và {a.du_an / 'duyet-lan-dau.md'}")
        return 0
    if a.viec in ("sua", "quyet", "xuat"):
        try:
            if a.viec == "xuat":
                return xuat(a.du_an, xem=a.xem)
            if _trong(a.video) or _trong(a.loi):
                ap.error(f'{a.viec} cần "<chỗ>" và "<{"lỗi" if a.viec == "sua" else "nguyên văn lời anh"}>"')
            p = doc_phieu(a.du_an)
        except (OSError, ValueError) as e:
            print(f"Không đọc được phiếu {a.du_an / TEN_PHIEU}: {e}", file=sys.stderr)
            return 2
        if a.viec == "sua":
            x = ghi_sua(p, a.video, a.loi)
        else:
            x = next((d for d in p.get("sua") or [] if _chuan(d["cho"]).lower() == _chuan(a.video).lower()), None)
            if x is None:
                print(f"Chưa ghi lần sửa nào cho '{a.video}'")
                return 1
            x.setdefault("quyet", []).append(_chuan(a.loi))
        ghi_phieu(a.du_an, p)
        dung = [d for d in kiem_so_lan_sua(p) if d.startswith(f"sua: '{x['cho']}'")]
        print(dung[0] if dung else f"'{x['cho']}': đã ghi {len(x['loi'])} lần lỗi, còn được sửa {_con_lai(x) + 1} lần")
        return 1 if dung else 0
    if a.video is not None:
        a.video = Path(a.video)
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
    loi = kiem_giao(phieu, a.du_an) if a.viec in ("giao", "do") else kiem_truoc_khi_dung(phieu, a.du_an)
    for x in loi:
        print(f"FAIL  {x}")
    ten = "giao" if a.viec in ("giao", "do") else "dựng"
    print(f"KẾT LUẬN: {'ĐƯỢC ' + ten.upper() if not loi else 'CHƯA ĐƯỢC ' + ten.upper()} ({len(loi)} lỗi)")
    return 0 if not loi else 1


if __name__ == "__main__":
    raise SystemExit(main())

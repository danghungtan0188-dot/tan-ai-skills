"""Doc / ghi / kiem du-an.xlsx va tinh lich canh (lich.json) -- khong can AI.

du-an.xlsx co 3 trang:
  Chung   : Muc | Gia tri        (thu muc clip, logo, the mo/ket, nhac, ten giu lien dong...)
  Loi doc : Cau | Chu            (moi cau mot dong; giong doc o media/giong/doan-XX.wav)
  Canh    : moi dong mot canh. Dong de trong Ma ma co Clip = canh noi tiep cua dong tren (cung loi doc).
Khuon lay tu video "Tri an thuong binh" 23/12/2026 (kenh/du-an/tri-an-thuong-binh-vingroup).
"""
from __future__ import annotations

import json
from pathlib import Path

FPS = 25
DEM = 0.35  # nghi sau moi cau loi binh (giay)
LOAI = {"mo-nhanh": "h", "the-mo": "i", "loi-binh": "v", "the": "t", "tieng-that": "s", "ket": "l"}
TEN_LOAI = {v: k for k, v in LOAI.items()}
DUOI_CLIP = (".MP4", ".mp4", ".MOV", ".mov", ".mts", ".MTS")

# (khoa trong lich, tieu de cot, giai thich hien o dong 2)
COT = [
    ("id", "Mã", "tên ngắn, không trùng (v1, s1...). Để trống = cảnh nối tiếp dòng trên"),
    ("loai", "Loại", "mo-nhanh | the-mo | loi-binh | the | tieng-that | ket"),
    ("cau", "Câu", "số câu lời đọc, nhiều câu: 7;8"),
    ("clip", "Clip", "tên file clip không cần đuôi (C0505)"),
    ("vao", "Vào (giây)", "giây bắt đầu lấy trong clip"),
    ("toc", "Tốc độ", "1 = thường, 0.6 = chậm"),
    ("z0", "Zoom đầu", "1 = không zoom"),
    ("z1", "Zoom cuối", ""),
    ("cx", "Tâm ngang", "0..1, điểm giữ khi zoom"),
    ("cy", "Tâm dọc", "0..1"),
    ("anh", "Ảnh tĩnh", "có = lấy 1 khung làm ảnh rồi zoom chậm"),
    ("dai", "Dài (giây)", "cho mo-nhanh, the-mo, ket"),
    ("ra", "Ra (giây)", "tiếng thật: giây kết thúc trong clip"),
    ("k_tay", "Chữ tay", "dòng chữ viết tay trên chữ lớn"),
    ("k_lon", "Chữ lớn", "chữ đỏ lớn mép dưới"),
    ("k_vien", "Chữ viền", "nhãn vàng dưới chữ lớn"),
    ("bochu", "Bộ chữ", "kiểu bo_chu.py (que-huong) hoặc kiểu|chữ1|chữ2"),
    ("banner", "Banner kiểu", "kiểu banner_dai.py (thuc-hien, phong-su, tin-xa)"),
    ("ban_chu", "Banner chữ", "các dòng ngăn bằng | (Bà Nguyễn Thị A|Chủ tịch UBND xã)"),
    ("ban_tep", "Banner tệp", "tên file .mov trong dh/banner (mặc định = Mã)"),
    ("ban_t", "Banner giây", "giây banner hiện (mặc định 0.6)"),
    ("ban_dy", "Banner dịch", "dời banner xuống bao nhiêu điểm ảnh"),
    ("on_dinh", "Ổn định", "có = chống rung clip"),
    ("the", "Thẻ", "file .mov (render_mau / tieu-de) đặt trên nền mờ; hoặc tên thẻ riêng trong the_rieng.py"),
    ("mo_vao", "Mờ vào (khung)", "số khung hiện dần từ đen"),
    ("mo_ra", "Mờ ra (khung)", "số khung tối dần về đen"),
    ("tat_pd", "Tắt phụ đề", "có = không hiện phụ đề lời đọc"),
    ("sfx", "Tiếng động", "chime 1.9; pop 2.2 (tên giây, tính từ đầu cảnh)"),
    ("ghi_chu", "Ghi chú", "để anh ghi, máy bỏ qua"),
]
CHUNG = [
    ("ten_video", "Tên video", ""),
    ("thu_muc_clip", "Thư mục clip", "đường dẫn thư mục chứa clip thô"),
    ("logo", "Logo", "PNG trong suốt, góc trên phải"),
    ("the_mo", "Thẻ mở", "thư mục khung hình KetLaser (mo-laser2)"),
    ("chu_the_mo", "Chữ thẻ mở", ".mov bo_chu đặt trên thẻ mở"),
    ("the_ket", "Thẻ kết", "thư mục khung hình KetLaser kết"),
    ("nhac", "Nhạc nền", "mp3/wav có giấy phép"),
    ("clip_sang", "Clip sáng thêm", "clip trong nhà cần sáng thêm, ngăn bằng ;"),
    ("ten_giu", "Tên giữ liền", "tên riêng không xuống dòng giữa chừng, ngăn bằng ;"),
    ("so_am", "Số âm", "số đọc dài: 400=2; 23/12=6 (canh chữ chạy theo giọng)"),
    ("mau", "Màu", "công thức trong tai-nguyen/lut (mặc định ban-tin+am)"),
    ("giong", "Giọng đọc", "hung-tan-chan-that | mc-an-thanh-thuy | nam | nu (tan-giong-doc-ban-tin)"),
    ("giong_them", "Giọng thêm", "tham số thêm cho synthesize.py, vd --sua-tr"),
    ("thu_muc_giong", "Thư mục giọng", "nơi có doan-01.wav, doan-02.wav... (mặc định media/giong)"),
    ("do_hoa", "Thư mục đồ họa", "chữ khóa, banner, bộ chữ (mặc định dh)"),
    ("file_ra", "File ra", "tên file mp4 cuối trong ra/"),
]
VI_DU_CHUNG = {"ten_video": "Tên video mẫu", "thu_muc_clip": "clip", "logo": "dh/lop/logo-mau.png",
               "the_mo": "dh/kl/mo-laser2", "chu_the_mo": "dh/bo-chu-mo/chu-que-huong.mov", "the_ket": "dh/kl/ket",
               "nhac": "media/nhac/nhac.mp3", "giong": "hung-tan-chan-that", "clip_sang": "", "ten_giu": "", "so_am": "", "mau": "ban-tin+am",
               "file_ra": "video.mp4"}
VI_DU_PD = {1: "Câu lời đọc thứ nhất.", 2: "Câu lời đọc thứ hai, có dấu phẩy."}
VI_DU_MUC = [
    dict(id="h1", loai="h", dai=2.0, canh=[("C0001", 3.0, 1.0, 1.0, 1.1, .5, .4)], khoa=("Chữ tay", "CHỮ LỚN", "")),
    dict(id="mo", loai="i", dai=6.0),
    dict(id="v1", loai="v", cau=[1], canh=[("C0001", 10.0, 0.7, 1.0, 1.08, .5, .4)]),
    dict(id="s1", loai="s", clip="C0002", vao=0.0, ra=10.0, banner="thuc-hien", ban_chu="Ông Nguyễn Văn A|Chức danh"),
    dict(id="v2", loai="v", cau=[2], canh=[("C0001", 20.0, 0.7, 1.0, 1.08, .5, .4), ("anh", "C0002", 4.0, 1.2, 1.35, .5, .5)],
         mo_ra=10),
    dict(id="ket", loai="l", dai=5.0),
]
CO = {"có", "co", "x", "1", "yes", "true"}


def _so(v, mac_dinh=None):
    if v in (None, ""):
        return mac_dinh
    if isinstance(v, (int, float)):
        return v
    return float(str(v).replace(",", "."))


def _chu(v) -> str:
    return "" if v is None else str(v).strip()


def _co(v) -> bool:
    return _chu(v).lower() in CO


def _ds(v) -> list[str]:
    return [x.strip() for x in _chu(v).split(";") if x.strip()]


# ---------- ghi ----------
def _dong_canh(m: dict) -> list[dict]:
    """1 muc -> cac dong Excel (dong 2 tro di: canh noi tiep, de trong Ma)."""
    d = {k: "" for k, _, _ in COT}
    d.update(id=m["id"], loai=TEN_LOAI[m["loai"]], cau=";".join(map(str, m.get("cau", []))))
    if m.get("khoa"):
        d["k_tay"], d["k_lon"], d["k_vien"] = m["khoa"]
    for k in ("dai", "ra", "bochu", "banner", "ban_chu", "ban_tep", "ban_t", "ban_dy", "the", "mo_vao", "mo_ra", "sfx"):
        if m.get(k) not in (None, ""):
            d[k] = m[k]
    for k in ("on_dinh", "tat_pd"):
        if m.get(k):
            d[k] = "có"
    if m["loai"] == "s":
        d.update(clip=m["clip"], vao=m["vao"])
    if m["loai"] == "t" and m.get("nen"):
        d.update(clip=m["nen"][0], vao=m["nen"][1], toc=m["nen"][2])
    if m["loai"] == "l" and m.get("tep") and not d["the"]:
        d["the"] = m["tep"]
    ra = [d]
    for i, c in enumerate(m.get("canh", [])):
        dd = d if i == 0 else {k: "" for k, _, _ in COT}
        if c[0] == "anh":
            _, clip, t, z0, z1, cx, cy = c
            dd.update(clip=clip, vao=t, z0=z0, z1=z1, cx=cx, cy=cy, anh="có")
        else:
            clip, vao, toc, z0, z1, cx, cy = c
            dd.update(clip=clip, vao=vao, toc=toc, z0=z0, z1=z1, cx=cx, cy=cy)
        if i:
            ra.append(dd)
    return ra


def ghi(p: Path, cfg: dict) -> None:
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font, PatternFill
    wb = Workbook()
    ws = wb.active
    ws.title = "Cảnh"
    ws.append([h for _, h, _ in COT])
    ws.append([g for _, _, g in COT])
    for c in ws[1]:
        c.font = Font(bold=True, color="FFFFFF")
        c.fill = PatternFill("solid", fgColor="C4161C")
    for c in ws[2]:
        c.font = Font(italic=True, color="808080", size=9)
        c.alignment = Alignment(wrap_text=True, vertical="top")
    for m in cfg["muc"]:
        for d in _dong_canh(m):
            ws.append([d[k] for k, _, _ in COT])
    ws.freeze_panes = "B3"
    for i, (_, h, _) in enumerate(COT):
        ws.column_dimensions[ws.cell(1, i + 1).column_letter].width = max(9, len(h) + 3)
    ld = wb.create_sheet("Lời đọc")
    ld.append(["Câu", "Chữ (phụ đề hiện đúng chữ này; giọng ở media/giong/doan-XX.wav)"])
    for n in sorted(cfg["pd"], key=int):
        ld.append([int(n), cfg["pd"][n]])
    ld.column_dimensions["B"].width = 120
    ch = wb.create_sheet("Chung")
    ch.append(["Mục", "Giá trị", "Ghi chú", "Khóa"])
    for k, h, g in CHUNG:
        ch.append([h, cfg["chung"].get(k, ""), g, k])
    ch.column_dimensions["A"].width = 18
    ch.column_dimensions["B"].width = 60
    ch.column_dimensions["C"].width = 60
    for ws_ in (ld, ch):
        for c in ws_[1]:
            c.font = Font(bold=True)
    p.parent.mkdir(parents=True, exist_ok=True)
    wb.save(p)


def tao_mau(p: Path) -> None:
    ghi(p, {"chung": VI_DU_CHUNG, "pd": VI_DU_PD, "muc": VI_DU_MUC})


# ---------- doc ----------
def doc(p: Path) -> dict:
    from openpyxl import load_workbook
    wb = load_workbook(p, data_only=True)
    chung = {}
    for r in wb["Chung"].iter_rows(min_row=2, values_only=True):
        if r and len(r) >= 4 and r[3]:
            chung[r[3]] = _chu(r[1])
    pd = {}
    for r in wb["Lời đọc"].iter_rows(min_row=2, values_only=True):
        if r and r[0] not in (None, "") and _chu(r[1]):
            pd[int(r[0])] = _chu(r[1])
    muc, khoa = [], [k for k, _, _ in COT]
    for so, r in enumerate(wb["Cảnh"].iter_rows(min_row=3, values_only=True), start=3):
        d = dict(zip(khoa, list(r) + [None] * (len(khoa) - len(r))))
        if all(v in (None, "") for v in d.values()):
            continue
        canh = _canh(d)
        if _chu(d["id"]) == "":
            if muc and canh:
                muc[-1].setdefault("canh", []).append(canh)
            continue
        muc.append(_muc(d, canh, so))
    return {"chung": chung, "pd": pd, "muc": muc}


def _canh(d: dict):
    clip = _chu(d["clip"])
    if not clip:
        return None
    z0, z1, cx, cy = _so(d["z0"], 1.0), _so(d["z1"], 1.0), _so(d["cx"], .5), _so(d["cy"], .5)
    if _co(d["anh"]):
        return ("anh", clip, _so(d["vao"], 0.0), z0, z1, cx, cy)
    return (clip, _so(d["vao"], 0.0), _so(d["toc"], 1.0), z0, z1, cx, cy)


def _muc(d: dict, canh, so: int) -> dict:
    lo = _chu(d["loai"]).lower()
    m = {"id": _chu(d["id"]), "loai": LOAI.get(lo, "?" + lo), "dong": so}
    if _chu(d["cau"]):
        m["cau"] = [int(float(x)) for x in str(d["cau"]).replace(",", ";").split(";") if x.strip()]
    if any(_chu(d[k]) for k in ("k_tay", "k_lon", "k_vien")):
        m["khoa"] = (_chu(d["k_tay"]), _chu(d["k_lon"]), _chu(d["k_vien"]))
    for k in ("dai", "ra", "ban_t", "ban_dy", "mo_vao", "mo_ra"):
        if d[k] not in (None, ""):
            v = _so(d[k])
            m[k] = int(v) if k in ("ban_dy", "mo_vao", "mo_ra") else v
    for k in ("bochu", "banner", "ban_chu", "ban_tep", "the", "sfx"):
        if _chu(d[k]):
            m[k] = _chu(d[k])
    for k in ("on_dinh", "tat_pd"):
        if _co(d[k]):
            m[k] = 1
    lo = m["loai"]
    if lo == "s" and canh:
        m.update(clip=canh[1] if canh[0] == "anh" else canh[0], vao=_so(d["vao"], 0.0))
    elif lo == "t" and canh:
        m["nen"] = (canh[0], canh[1], canh[2])
    elif canh:
        m["canh"] = [canh]
    if lo == "l" and m.get("the"):
        m["tep"] = m.pop("the")
    return m


# ---------- kiem ----------
def tim_clip(chung: dict, goc: Path, ten: str) -> Path | None:
    tm = Path(chung.get("thu_muc_clip") or "clip").expanduser()
    tm = tm if tm.is_absolute() else goc / tm
    for d in DUOI_CLIP:
        if (tm / f"{ten}{d}").exists():
            return tm / f"{ten}{d}"
    return None


def file_giong(goc: Path, n: int, chung: dict | None = None) -> Path:
    tm = Path((chung or {}).get("thu_muc_giong") or "media/giong").expanduser()
    return (tm if tm.is_absolute() else goc / tm) / f"doan-{n:02d}.wav"


def kiem(cfg: dict, goc: Path) -> list[str]:
    """Loi bang tieng Viet, ghi ro ma canh / dong Excel de anh sua."""
    loi, thay = [], set()
    chung = cfg["chung"]
    for m in cfg["muc"]:
        ten = f"cảnh {m['id']}" + (f" (dòng {m['dong']})" if m.get("dong") else "")
        if m["id"] in thay:
            loi.append(f"{ten}: mã bị trùng")
        thay.add(m["id"])
        lo = m["loai"]
        if lo.startswith("?"):
            loi.append(f"{ten}: loại '{lo[1:]}' không có; chọn {' | '.join(LOAI)}")
            continue
        if lo in ("v", "t"):
            if not m.get("cau"):
                loi.append(f"{ten}: lời bình/thẻ phải có số câu")
            for n in m.get("cau", []):
                if n not in cfg["pd"] and str(n) not in cfg["pd"]:
                    loi.append(f"{ten}: câu {n} không có trong trang Lời đọc")
                elif not file_giong(goc, n, chung).exists():
                    loi.append(f"{ten}: thiếu giọng {file_giong(goc, n, chung).name} (đọc giọng trước)")
        if lo in ("h", "i", "l") and not m.get("dai"):
            loi.append(f"{ten}: cần cột Dài (giây)")
        if lo in ("h", "v") and not m.get("canh"):
            loi.append(f"{ten}: cần Clip")
        if lo == "t" and not m.get("nen"):
            loi.append(f"{ten}: thẻ cần Clip làm nền mờ")
        if lo == "s":
            if not m.get("clip"):
                loi.append(f"{ten}: tiếng thật cần Clip")
            if not (_so(m.get("ra"), 0) > _so(m.get("vao"), 0)):
                loi.append(f"{ten}: Ra (giây) phải lớn hơn Vào")
        if m.get("khoa") and m.get("bochu"):
            loi.append(f"{ten}: có cả Bộ chữ và Chữ khóa -> hai chữ đè lên nhau ở mép dưới; chỉ giữ một"
                       " (hoặc tách thành 2 cảnh)")
        if m.get("khoa") and (m.get("banner") or m.get("ban_tep") or m.get("ban_chu")):
            loi.append(f"{ten}: có cả Banner tên và Chữ khóa -> đè lên nhau ở mép dưới; chỉ giữ một")
        clips = [c[1] if c[0] == "anh" else c[0] for c in m.get("canh", [])]
        clips += [m["clip"]] if m.get("clip") else []
        clips += [m["nen"][0]] if m.get("nen") else []
        for c in clips:
            if not tim_clip(chung, goc, c):
                loi.append(f"{ten}: không thấy clip {c} trong thư mục clip")
        for c in m.get("canh", []):
            z0, z1, cx, cy = c[3:]
            if min(z0, z1) < 1:
                loi.append(f"{ten}: zoom phải ≥ 1 (đang {min(z0, z1)})")
            if not (0 <= cx <= 1 and 0 <= cy <= 1):
                loi.append(f"{ten}: tâm ngang/dọc phải trong 0..1")
    return loi


# ---------- lich ----------
def lap_lich(cfg: dict, do_dai) -> dict:
    """Giong nhu lich.py video tri an: loi binh bat dau 0,25 s, the 0,55 s; nghi 0,35 s sau moi cau; lam tron khung."""
    t, muc = 0.0, []
    for m0 in cfg["muc"]:
        m = dict(m0)
        if m["loai"] in ("v", "t"):
            m["giong"] = []
            u = 0.25 if m["loai"] == "v" else 0.55
            for n in m["cau"]:
                d = do_dai(n)
                m["giong"].append(dict(cau=n, t=round(u, 3), dai=round(d, 3)))
                u += d + DEM
            m["dai"] = round(u + 0.1, 3)
        elif m["loai"] == "s":
            m["dai"] = round(m["ra"] - m["vao"], 3)
        m["dai"] = round(round(m["dai"] * FPS) / FPS, 3)
        m["t0"] = round(t, 3)
        t += m["dai"]
        muc.append(m)
    pd = {str(k): v for k, v in cfg["pd"].items()}
    return dict(fps=FPS, tong=round(t, 3), muc=muc, pd=pd, chung=cfg["chung"])


def ghi_lich(goc: Path, lich: dict) -> Path:
    p = goc / "lich.json"
    p.write_text(json.dumps(lich, ensure_ascii=False, indent=1), encoding="utf-8")
    return p

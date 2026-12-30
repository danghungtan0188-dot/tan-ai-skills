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
    ("id", "Mã", "v1, s1... không trùng. Trống = nối dòng trên"),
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
    ("ra", "Ra (giây)", "tiếng thật: giây kết thúc trong clip; cảnh thường: dừng cảnh ở giây này (đoạn sạch ngắn), các cảnh còn lại chia phần thời gian còn lại"),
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
    ("the", "Thẻ", "file .mov (render_mau / tieu-de) đặt trên nền mờ; hoặc kiểu|chữ tay|CHỮ LỚN|nhãn 1|nhãn 2 (máy tự vẽ thẻ 3D, bấm Tạo thẻ)"),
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
    ("clip_goc", "Clip giữ màu gốc", "đầu tên clip không chỉnh màu (flycam_), ngăn bằng ;"),
    ("clip_cam", "Clip tắt tiếng nền", "đầu tên clip có nhạc/giọng cũ, không lấy tiếng nền (canh_;flycam_)"),
    ("tieng_do_hoa", "Tiếng đồ họa", "tắt = không có tiếng vút/pop; chỉ laser = chỉ tiếng tia laser ở thẻ mở và thẻ kết"),
    ("ten_giu", "Tên giữ liền", "tên riêng không xuống dòng giữa chừng, ngăn bằng ;"),
    ("so_am", "Số âm", "số đọc dài: 400=2; 23/12=6 (canh chữ chạy theo giọng)"),
    ("mau", "Màu", "công thức trong tai-nguyen/lut (mặc định ban-tin+am)"),
    ("giong", "Giọng đọc", "tan-truyen-cam | hung-tan-chan-that | mc-an-thanh-thuy | nam | nu (tan-giong-doc-ban-tin)"),
    ("giong_them", "Giọng thêm", "tham số thêm cho synthesize.py, vd --sua-tr; tan-truyen-cam dùng --style doc_truyen --am"),
    ("thu_muc_giong", "Thư mục giọng", "nơi có doan-01.wav, doan-02.wav... (mặc định media/giong)"),
    ("do_hoa", "Thư mục đồ họa", "chữ khóa, banner, bộ chữ (mặc định dh)"),
    ("nhan_ai", "Nhãn giọng AI", "để trống = tự ghi trên thẻ kết khi có lời đọc; không = giọng người đọc thật; hoặc gõ câu khác"),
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
NHAN_GIONG_AI = "Giọng đọc trong video được tạo bằng AI"  # Nghi dinh 142/2026, Dieu 18 (28/12/2026)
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
    d.update(id=m["id"], loai=TEN_LOAI[m["loai"]], cau=(m["cau"][0] if len(m.get("cau", [])) == 1 else ";".join(map(str, m.get("cau", [])))))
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
            clip, vao, toc, z0, z1, cx, cy = c[:7]
            dd.update(clip=clip, vao=vao, toc=toc, z0=z0, z1=z1, cx=cx, cy=cy)
            if len(c) > 7: dd["ra"] = c[7]  # canh dung dung den giay nay trong clip (doan sach ngan)
        if i:
            ra.append(dd)
    return ra


# ---------- giao dien Excel ----------
# Nhom cot (mau tieu de) -- thu tu cot KHONG doi (file cu van doc duoc).
NHOM = [
    ("Cơ bản", "1F3A5F", "DCE6F2", ("id", "loai", "cau")),
    ("Hình", "0E7C86", "D9F0F2", ("clip", "vao", "toc", "z0", "z1", "cx", "cy", "anh", "dai", "ra")),
    ("Chữ", "C4161C", "FBE0E1", ("k_tay", "k_lon", "k_vien", "bochu")),
    ("Banner tên", "C96A12", "FCE9D6", ("banner", "ban_chu", "ban_tep", "ban_t", "ban_dy")),
    ("Hiệu ứng", "5B3F8C", "E8E1F3", ("on_dinh", "the", "mo_vao", "mo_ra", "tat_pd", "sfx")),
    ("Ghi chú", "6B7280", "F1F2F4", ("ghi_chu",)),
]
RONG = {"id": 7, "loai": 12, "cau": 7, "clip": 10, "vao": 8, "toc": 8, "z0": 8, "z1": 8, "cx": 8, "cy": 8, "anh": 8,
        "dai": 8, "ra": 8, "k_tay": 16, "k_lon": 20, "k_vien": 16, "bochu": 16, "banner": 14, "ban_chu": 32,
        "ban_tep": 10, "ban_t": 8, "ban_dy": 8, "on_dinh": 8, "the": 14, "mo_vao": 8, "mo_ra": 8, "tat_pd": 8,
        "sfx": 22, "ghi_chu": 28}
MAU_LOAI = {"mo-nhanh": "FFF4CC", "the-mo": "E5E7EB", "loi-binh": "EAF2FB", "the": "FDF0DC", "tieng-that": "E6F4EA",
            "ket": "E5E7EB"}
# (kieu, tham so, nhac khi chon o, bao loi)
KIEM_SO = {
    "vao": ("decimal", (0, 36000), "Giây bắt đầu lấy trong clip, ví dụ 12.5", "Vào phải là số giây ≥ 0"),
    "toc": ("decimal", (0.2, 4), "1 = thường, 0.6 = chậm, 1.5 = nhanh", "Tốc độ trong khoảng 0.2 đến 4"),
    "z0": ("decimal", (1, 3), "1 = không zoom, 1.2 = phóng 20%", "Zoom từ 1 đến 3"),
    "z1": ("decimal", (1, 3), "Zoom lúc kết cảnh. Lớn hơn Zoom đầu = đẩy vào", "Zoom từ 1 đến 3"),
    "cx": ("decimal", (0, 1), "0 = mép trái, 0.5 = giữa, 1 = mép phải", "Tâm ngang từ 0 đến 1"),
    "cy": ("decimal", (0, 1), "0 = mép trên, 0.5 = giữa, 1 = mép dưới", "Tâm dọc từ 0 đến 1"),
    "dai": ("decimal", (0.5, 60), "Số giây cảnh kéo dài (mở nhanh, thẻ mở, kết)", "Dài từ 0.5 đến 60 giây"),
    "ra": ("decimal", (0, 36000), "Tiếng thật: giây kết thúc trong clip (lớn hơn Vào)", "Ra phải là số giây"),
    "ban_t": ("decimal", (0, 60), "Giây banner hiện ra, tính từ đầu cảnh", "Banner giây từ 0 đến 60"),
    "ban_dy": ("whole", (-500, 500), "Dời banner xuống (số dương) hoặc lên (số âm), đơn vị điểm ảnh", "Số nguyên"),
    "mo_vao": ("whole", (0, 75), "Số khung hiện dần từ đen (25 khung = 1 giây)", "Số nguyên 0 đến 75"),
    "mo_ra": ("whole", (0, 75), "Số khung tối dần về đen (25 khung = 1 giây)", "Số nguyên 0 đến 75"),
}


def _cot_chu(k: str) -> str:
    """Chu cot Excel cua mot khoa trong COT (vd 'toc' -> 'F')."""
    from openpyxl.utils import get_column_letter
    return get_column_letter([x for x, _, _ in COT].index(k) + 1)


def _ds_kieu() -> tuple[list[str], list[str]]:
    """Kieu bo chu / banner lay tu chinh cong cu (motion-graphics-tan); khong doc duoc thi de trong (o van go tay duoc)."""
    import importlib.util
    ra = []
    for ten, bien in (("bo_chu", "BO"), ("banner_dai", "MAU")):
        try:
            for g in Path(__file__).resolve().parents:
                f = g / "skills" / "motion-graphics-tan" / "scripts" / f"{ten}.py"
                if f.exists():
                    sp = importlib.util.spec_from_file_location(f"_kieu_{ten}", f)
                    md = importlib.util.module_from_spec(sp)
                    sp.loader.exec_module(md)
                    ra.append(sorted(getattr(md, bien)))
                    break
            else:
                ra.append([])
        except Exception:  # noqa: BLE001 -- chi la goi y trong Excel
            ra.append([])
    return ra[0], ra[1]


GIONG_DS = ["tan-truyen-cam", "hung-tan-chan-that", "mc-an-thanh-thuy", "nam", "nu"]


def _the_3d():
    """Mo-dun the_3d.py (ds kieu + kiem chu); None khi repo thieu skill motion-graphics-tan."""
    import importlib.util
    for g in Path(__file__).resolve().parents:
        f = g / "skills" / "motion-graphics-tan" / "scripts" / "the_3d.py"
        if f.exists():
            sp = importlib.util.spec_from_file_location("the_3d", f)
            md = importlib.util.module_from_spec(sp)
            sp.loader.exec_module(md)
            return md
    return None


def la_the_3d(the) -> bool:
    """Cot The ghi 'kieu|chu tay|CHU LON|nhan...' = the may tu ve; con lai la file .mov hoac the rieng."""
    return "|" in str(the or "")


def ghi(p: Path, cfg: dict) -> None:
    from openpyxl import Workbook
    from openpyxl.comments import Comment
    from openpyxl.formatting.rule import FormulaRule
    from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
    from openpyxl.utils import get_column_letter as cot
    from openpyxl.worksheet.datavalidation import DataValidation

    FONT = "Segoe UI"
    mong = Side(style="thin", color="D0D5DD")
    vien = Border(left=mong, right=mong, top=mong, bottom=mong)
    nhom_cua = {k: (ten, dam, nhat) for ten, dam, nhat, ks in NHOM for k in ks}
    wb = Workbook()

    # --- danh sach chon (trang an) ---
    bo_chu, banner = _ds_kieu()
    ds = wb.create_sheet("_ds")
    cot_ds = {"loai": list(LOAI), "co": ["có"], "bochu": bo_chu, "banner": banner, "giong": GIONG_DS}
    vung = {}
    for j, (k, v) in enumerate(cot_ds.items(), start=1):
        for i, x in enumerate(v, start=1):
            ds.cell(i, j, x)
        if v:
            vung[k] = f"=_ds!${cot(j)}$1:${cot(j)}${len(v)}"
    ds.sheet_state = "hidden"

    # --- trang Canh ---
    ws = wb.active
    ws.title = "Cảnh"
    ws.sheet_properties.tabColor = "C4161C"
    ws.append([h for _, h, _ in COT])
    ws.append([g for _, _, g in COT])
    for j, (k, h, g) in enumerate(COT, start=1):
        ten, dam, nhat = nhom_cua[k]
        c1, c2 = ws.cell(1, j), ws.cell(2, j)
        c1.font = Font(name=FONT, bold=True, color="FFFFFF", size=10)
        c1.fill = PatternFill("solid", fgColor=dam)
        c1.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        c1.border = vien
        c1.comment = Comment(f"[{ten}] {g}" if g else f"[{ten}]", "ATT NEWS")
        c2.font = Font(name=FONT, italic=True, color="5B6472", size=8)
        c2.fill = PatternFill("solid", fgColor=nhat)
        c2.alignment = Alignment(vertical="top", wrap_text=True)
        c2.border = vien
        ws.column_dimensions[cot(j)].width = RONG.get(k, 10)
    ws.row_dimensions[1].height = 32
    ws.row_dimensions[2].height = 84
    for m in cfg["muc"]:
        for d in _dong_canh(m):
            ws.append([None if d[k] in ("", None) else d[k] for k, _, _ in COT])  # "" lam WPS bao loi o
    cuoi = max(ws.max_row, 3) + 200  # cho san cho them canh
    n = len(COT)
    for r in range(3, cuoi + 1):
        for j in range(1, n + 1):
            c = ws.cell(r, j)
            c.font = Font(name=FONT, size=10, bold=(j == 1))
            c.border = vien
            c.alignment = Alignment(vertical="center", wrap_text=COT[j - 1][0] in ("ban_chu", "ghi_chu", "sfx"))
    het = f"$A$3:${cot(n)}${cuoi}"
    lo = "$B3"
    # mau dong theo loai canh; dong noi tiep (ma trong, co clip) mau xam nhat
    def nen(m):  # to mau co dieu kien: Excel/WPS doc mau o bgColor
        return PatternFill(fill_type="solid", start_color=m, end_color=m, bgColor=m)
    ws.conditional_formatting.add(het, FormulaRule(formula=['AND($A3="",$D3<>"")'], fill=nen("EEF0F3"),
                                                   font=Font(name=FONT, italic=True, color="4B5563")))
    for loai, mau in MAU_LOAI.items():
        ws.conditional_formatting.add(het, FormulaRule(formula=[f'{lo}="{loai}"'], fill=nen(mau)))
    # o chon + kiem so
    vi = {k: j for j, (k, _, _) in enumerate(COT, start=1)}

    def gan(k, dv):
        dv.add(f"{cot(vi[k])}3:{cot(vi[k])}{cuoi}")
        ws.add_data_validation(dv)
    gan("loai", DataValidation(type="list", formula1=vung["loai"], allow_blank=True, showErrorMessage=True,
                               errorTitle="Loại cảnh", error="Chọn trong danh sách: " + ", ".join(LOAI),
                               promptTitle="Loại cảnh", prompt="Bấm mũi tên để chọn loại cảnh", showInputMessage=True))
    for k in ("anh", "on_dinh", "tat_pd"):
        gan(k, DataValidation(type="list", formula1=vung["co"], allow_blank=True, promptTitle=dict(
            (a, b) for a, b, _ in COT)[k], prompt="Chọn \"có\" hoặc để trống", showInputMessage=True))
    for k, ds_k, tieu_de in (("bochu", "bochu", "Bộ chữ CapCut"), ("banner", "banner", "Kiểu banner")):
        if ds_k in vung:  # cho phep go them tham so ("que-huong|Chu 1", "thuc-hien --mau do") -> chi canh bao
            gan(k, DataValidation(type="list", formula1=vung[ds_k], allow_blank=True, showErrorMessage=True,
                                  errorStyle="information", errorTitle=tieu_de,
                                  error="Không có trong danh sách. Nếu anh gõ thêm chữ hoặc tham số thì bấm OK.",
                                  promptTitle=tieu_de, prompt="Bấm mũi tên để chọn kiểu", showInputMessage=True))
    for k, (kieu, (a, b), nhac, loi) in KIEM_SO.items():
        gan(k, DataValidation(type=kieu, operator="between", formula1=str(a), formula2=str(b), allow_blank=True,
                              showErrorMessage=True, errorTitle="Số chưa đúng", error=loi,
                              promptTitle=dict((x, y) for x, y, _ in COT)[k], prompt=nhac, showInputMessage=True))
    ws.freeze_panes = "B3"
    ws.sheet_view.zoomScale = 110

    # --- trang Loi doc ---
    ld = wb.create_sheet("Lời đọc")
    ld.sheet_properties.tabColor = "1F3A5F"
    ld.append(["Câu", "Chữ (phụ đề hiện đúng chữ này)", "Số chữ", "Giây ước tính"])
    for j, w in enumerate((7, 110, 9, 13), start=1):
        c = ld.cell(1, j)
        c.font = Font(name=FONT, bold=True, color="FFFFFF")
        c.fill = PatternFill("solid", fgColor="1F3A5F")
        c.alignment = Alignment(horizontal="center", vertical="center")
        ld.column_dimensions[cot(j)].width = w
    ld.row_dimensions[1].height = 26
    ld.cell(1, 2).comment = Comment("Mỗi câu một dòng. Sửa chữ ở đây thì bấm Làm hết: máy tự đọc lại câu đó.", "ATT NEWS")
    ld.cell(1, 4).comment = Comment("Ước tính theo giọng Hùng Tân: khoảng 3,7 chữ mỗi giây (đo trên 17 câu thật). "
                                    "Giây thật có sau khi đọc giọng.", "ATT NEWS")
    so = sorted(cfg["pd"], key=int)
    for n_ in so:
        ld.append([int(n_), cfg["pd"][n_]])
    het_ld = max(ld.max_row, 2) + 100
    for r in range(2, het_ld + 1):
        ld.cell(r, 3, f'=IF(B{r}="","",LEN(TRIM(B{r}))-LEN(SUBSTITUTE(TRIM(B{r})," ",""))+1)')
        # do that 17 cau giong Hung Tan (video tri an 23/12/2026): 3,74 chu/giay, dao dong 3,27-4,37
        ld.cell(r, 4, f'=IF(B{r}="","",ROUND(C{r}/3.7,1))')
        for j in range(1, 5):
            c = ld.cell(r, j)
            c.font = Font(name=FONT, size=11 if j == 2 else 10, bold=(j == 1), color="6B7280" if j > 2 else None)
            c.border = vien
            c.alignment = Alignment(vertical="center", wrap_text=(j == 2), horizontal="center" if j != 2 else None)
        ld.row_dimensions[r].height = 30
    ld.freeze_panes = "B2"

    # --- trang Chung ---
    ch = wb.create_sheet("Chung")
    ch.sheet_properties.tabColor = "0E7C86"
    ch.append(["Mục", "Giá trị (điền ô vàng)", "Ghi chú", "Khóa"])
    for j, w in enumerate((20, 64, 62, 14), start=1):
        c = ch.cell(1, j)
        c.font = Font(name=FONT, bold=True, color="FFFFFF")
        c.fill = PatternFill("solid", fgColor="0E7C86")
        c.alignment = Alignment(vertical="center")
        ch.column_dimensions[cot(j)].width = w
    ch.row_dimensions[1].height = 26
    for i, (k, h, g) in enumerate(CHUNG, start=2):
        ch.append([h, cfg["chung"].get(k) or None, g, k])
        ch.cell(i, 1).font = Font(name=FONT, bold=True)
        ch.cell(i, 2).font = Font(name=FONT)
        ch.cell(i, 2).fill = PatternFill("solid", fgColor="FFF7D6")
        ch.cell(i, 3).font = Font(name=FONT, italic=True, color="6B7280", size=9)
        for j in range(1, 5):
            ch.cell(i, j).border = vien
            ch.cell(i, j).alignment = Alignment(vertical="center", wrap_text=(j == 3))
        ch.row_dimensions[i].height = 24
        if k == "giong":
            dv = DataValidation(type="list", formula1=vung["giong"], allow_blank=True, errorStyle="information",
                                promptTitle="Giọng đọc", prompt="Chọn giọng", showInputMessage=True)
            dv.add(f"B{i}")
            ch.add_data_validation(dv)
    ch.column_dimensions["D"].hidden = True  # khoa cho may doc; nguoi dien khong can thay
    ch.freeze_panes = "B2"

    # --- trang Huong dan ---
    hd = wb.create_sheet("Hướng dẫn")
    hd.sheet_properties.tabColor = "6B7280"
    hd.column_dimensions["A"].width = 4
    hd.column_dimensions["B"].width = 26
    hd.column_dimensions["C"].width = 100
    dong = [("t", "ATT NEWS – Điền file này để dựng video, không cần AI"),
            ("", ""),
            ("h", "3 trang cần điền"),
            ("Chung", "Thư mục clip, logo, thẻ mở/kết, nhạc, giọng đọc. Điền ô vàng, điền một lần cho cả video."),
            ("Lời đọc", "Mỗi câu một dòng. Phụ đề hiện đúng chữ này. Cột Giây ước tính để canh độ dài."),
            ("Cảnh", "Mỗi dòng một cảnh, theo thứ tự xuất hiện. Dòng để trống Mã = thêm clip vào cảnh ngay trên."),
            ("", ""),
            ("h", "Màu cột trang Cảnh")]
    dong += [(ten, f"Các cột: {', '.join(dict((a, b) for a, b, _ in COT)[k] for k in ks)}") for ten, _, _, ks in NHOM]
    dong += [("", ""), ("h", "Loại cảnh (cột Loại)")]
    dong += [(lo_, gt) for lo_, gt in (
        ("mo-nhanh", "Mấy cảnh mở đầu nhanh có chớp: Clip, Vào, Tốc độ, Zoom, Dài; thêm Chữ tay/lớn/viền nếu muốn."),
        ("the-mo", "Thẻ mở KetLaser + logo + chữ: chỉ cần Dài."),
        ("loi-binh", "Cảnh có giọng đọc: Câu, Clip, Vào, Tốc độ, Zoom, Tâm."),
        ("the", "Thẻ thông tin trên nền mờ: Câu, Clip (nền), Thẻ (file .mov)."),
        ("tieng-that", "Phỏng vấn, tiếng hiện trường: Clip, Vào, Ra; Banner kiểu + Banner chữ."),
        ("ket", "Thẻ kết: Dài."))]
    dong += [("", ""), ("h", "Luật dễ quên"),
             ("Một chữ ở mép dưới", "Cảnh có Chữ khóa thì không điền Bộ chữ hoặc Banner (đè lên nhau)."),
             ("Sửa video", "Sửa Excel, lưu, rồi bấm Làm hết trong cửa sổ ATT-NEWS: máy tự làm lại đúng phần đã sửa."),
             ("Sổ tay đầy đủ", "Nút Sổ tay trong cửa sổ ATT-NEWS (docs/so-tay/index.html).")]
    for i, (a, b) in enumerate(dong, start=1):
        if a == "t":
            hd.cell(i, 2, b).font = Font(name=FONT, bold=True, size=16, color="C4161C")
            hd.row_dimensions[i].height = 30
        elif a == "h":
            hd.cell(i, 2, b).font = Font(name=FONT, bold=True, size=12, color="1F3A5F")
            hd.row_dimensions[i].height = 22
        else:
            hd.cell(i, 2, a).font = Font(name=FONT, bold=True)
            hd.cell(i, 3, b).font = Font(name=FONT)
            hd.cell(i, 3).alignment = Alignment(wrap_text=True, vertical="top")
            mau = next((nhat for ten, _, nhat, _ in NHOM if ten == a), MAU_LOAI.get(a))
            if mau:
                hd.cell(i, 2).fill = PatternFill("solid", fgColor=mau)
    hd.sheet_view.showGridLines = False

    wb.move_sheet("_ds", offset=len(wb.sheetnames))
    wb.active = 0
    p.parent.mkdir(parents=True, exist_ok=True)
    wb.save(p)


TAI_SAN = (  # (khoa trang Chung, file trong du an, can khi co canh loai...)  None = luon can
    ("logo", "dh/lop/logo-mau.png", None),
    ("the_mo", "dh/kl/mo-laser2", "i"),
    ("chu_the_mo", "dh/bo-chu-mo/chu-que-huong.mov", "i"),
    ("the_ket", "dh/kl/ket", "l"),
)


def tai_san_truoc(du_an: Path) -> dict:
    """Logo, the mo/ket, chu the mo, nhac cua du an gan nhat cung thu muc cha (co logo kenh).
    Tra duong dan day du -- khong chep (~630 MB moi du an)."""
    cha = du_an.resolve().parent
    if not cha.is_dir():
        return {}
    ung = [d for d in cha.iterdir() if d.is_dir() and d.resolve() != du_an.resolve()
           and (d / "dh" / "lop" / "logo-mau.png").exists()]
    ra = {}
    if ung:
        truoc = max(ung, key=lambda d: d.stat().st_mtime)
        ra = {k: str((truoc / f).resolve()) for k, f, _ in TAI_SAN if (truoc / f).exists()}
    nhac = [f for d in cha.iterdir() if d.is_dir() and d.resolve() != du_an.resolve()
            for f in (d / "media" / "nhac").glob("*") if f.suffix.lower() in (".mp3", ".wav", ".m4a")]
    if nhac:
        ra["nhac"] = str(max(nhac, key=lambda f: f.stat().st_mtime).resolve())
    return ra


def tao_mau(p: Path) -> None:
    ghi(p, {"chung": {**VI_DU_CHUNG, **tai_san_truoc(p.parent)}, "pd": VI_DU_PD, "muc": VI_DU_MUC})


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
    c = (clip, _so(d["vao"], 0.0), _so(d["toc"], 1.0), z0, z1, cx, cy)
    return c + (_so(d["ra"]),) if d.get("ra") not in (None, "") and _chu(d["loai"]).lower() != "tieng-that" else c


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
        if lo == "t" and la_the_3d(m.get("the")):
            kieu, _, chu = m["the"].partition("|")
            sai = _the_3d().kiem_chu(kieu.strip(), chu)
            if sai:
                loi.append(f"{ten}: Thẻ 3D chưa đúng: {sai}")
        elif lo == "t" and not m.get("nen"):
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
            z0, z1, cx, cy = c[3:7]
            if min(z0, z1) < 1:
                loi.append(f"{ten}: zoom phải ≥ 1 (đang {min(z0, z1)})")
            if not (0 <= cx <= 1 and 0 <= cy <= 1):
                loi.append(f"{ten}: tâm ngang/dọc phải trong 0..1")
    loai = {m["loai"] for m in cfg["muc"]}
    can = [(k, mac) for k, mac, lo in TAI_SAN if lo is None or lo in loai]
    if "l" in loai and all(m.get("tep") for m in cfg["muc"] if m["loai"] == "l"):
        can = [x for x in can if x[0] != "the_ket"]  # canh ket nao cung co file rieng
    if chung.get("nhac"):
        can.append(("nhac", None))
    ten_o = {k: h for k, h, _ in CHUNG}
    for k, mac in can:
        v = str(chung.get(k) or mac)
        p = Path(v).expanduser()
        p = p if p.is_absolute() else goc / p
        if not p.exists():
            loi.append(f"Chung: không thấy {ten_o.get(k, k)} ({v}) -> sửa ô {ten_o.get(k, k)} ở trang Chung, "
                       f"trỏ tới file của dự án trước")
    return loi


def nhan_giong_ai(chung: dict, pd: dict) -> str:
    """Dong nhan tren the ket. Khuon doc loi bang AI nen mac dinh co nhan; ghi 'khong' khi giong nguoi doc that."""
    v = str(chung.get("nhan_ai") or "").strip()
    if v.lower() in {"không", "khong"}:
        return ""
    return v or (NHAN_GIONG_AI if pd else "")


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
        if m["loai"] == "t" and la_the_3d(m.get("the")):  # may tu ve, dai dung bang canh -> khong bao gio het the giua chung
            m["the_3d"] = m["the"]
            m["the"] = f"{cfg['chung'].get('do_hoa') or 'dh'}/the/{m['id']}.mov"
        m["t0"] = round(t, 3)
        t += m["dai"]
        muc.append(m)
    pd = {str(k): v for k, v in cfg["pd"].items()}
    return dict(fps=FPS, tong=round(t, 3), muc=muc, pd=pd, chung=cfg["chung"])


def ghi_lich(goc: Path, lich: dict) -> Path:
    p = goc / "lich.json"
    p.write_text(json.dumps(lich, ensure_ascii=False, indent=1), encoding="utf-8")
    return p

"""Dung video tu MOT file Excel -- khong can AI. Khuon lay tu video "Tri an thuong binh" 23/12/2026.

    python khuon.py tao     kenh/du-an/<ten> [--xem]  # tao thu muc + du-an.xlsx mau (dien Excel roi chay tiep)
    python khuon.py kiem    kenh/du-an/<ten>          # kiem Excel: thieu clip, thieu giong, sai loai... (khong ghi gi)
    python khuon.py giong   kenh/du-an/<ten> [--xem]  # doc giong cau nao chua co (media/giong/doan-XX.wav)
    python khuon.py giong   kenh/du-an/<ten> 3 5      # doc lai cau 3 va 5 (nghe chua ung)
    python khuon.py nghe-thu kenh/du-an/<ten>         # doc vai cau dau 10-30 s bang giong dang chon -> thu/nghe-thu.wav
    python khuon.py nghe-lai kenh/du-an/<ten> [3 5]   # may nghe chep lai giong, chi ra cho khac kich ban
    python khuon.py kiem-video kenh/du-an/<ten> [--ra file.mp4]   # soi video da xuat: am luong, tieng cam, lap, giat + bang anh
    python khuon.py lich    kenh/du-an/<ten>          # tinh giay tung canh -> lich.json, in bang
    python khuon.py soi     kenh/du-an/<ten> [--cho-qua v35:C0555]   # do canh lap, rung, het clip + bang anh; CHUA DAT thi khong dung
    python khuon.py nhap    kenh/du-an/<ten> [--xem]  # ban nhap ghep thang clip tho + giong -> ra/nhap.mp4 (doi canh truoc khi dung)
    python khuon.py do-hoa  kenh/du-an/<ten> [--xem]  # ve chu khoa, banner ten, bo chu CapCut chua co
    python khuon.py dung    kenh/du-an/<ten> [v1 s1] [--xem] [--lai]   # dung canh chua co (hoac canh chi ten)
    python khuon.py khung   kenh/du-an/<ten> v1:2.5,s1:1    # xuat anh 1 khung de xem truoc (thu/khung-v1-2.5.jpg)
    python khuon.py tron    kenh/du-an/<ten> [--xem]  # tron tieng -> ra/tieng.wav (-14 LUFS)
    python khuon.py ghep    kenh/du-an/<ten> [--xem] [--ra file.mp4]
    python khuon.py tat-ca  kenh/du-an/<ten> [--xem]  # kiem -> lich -> soi -> do-hoa -> dung -> tron -> ghep

dung / tron / ghep / tat-ca doi phieu chot (chot.json) da duoc nguoi dung duyet; chua duyet thi khong chay.
Xuat ra ngoai du an (Desktop) phai qua `phieu_chot.py xuat`. Cua so nut bam gui kem --nguoi-bam: nguoi dung tu bam
la tu quyet, chi NHAC cho con thieu. Tro ly AI khong duoc them co nay.

Moi buoc chay nhe (uu tien thap, mot viec nang mot luc, nghi 4 s giua cac canh). Loi in tieng Viet, ghi ro canh / dong Excel.
Exit 0 = dat; 1 = co loi.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from khuon_dung import bang, doi  # noqa: E402

TEN_EXCEL = "du-an.xlsx"


def _thap():
    if sys.platform == "win32":
        import ctypes
        ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x00004000)


def _do_dai(p: Path) -> float:
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)]))


def tao(du_an: Path, xem=False) -> int:
    x = du_an / TEN_EXCEL
    if x.exists():
        print(f"Dự án đã có sẵn {x.name} (giữ nguyên, không ghi đè). Muốn sửa thì bấm 2. Mở Excel."); return 0
    if xem:
        print(f"Sẽ tạo {x} và các thư mục clip, media/giong, media/nhac, dh, ra (chạy thử: chưa tạo gì)"); return 0
    for d in ("clip", "media/giong", "media/nhac", "dh", "ra"):
        (du_an / d).mkdir(parents=True, exist_ok=True)
    bang.tao_mau(x)
    print(f"Đã tạo {x}\nBước tiếp: chép clip vào {du_an / 'clip'}, điền 3 trang Excel (Chung, Lời đọc, Cảnh), rồi chạy kiem.")
    return 0


def kiem(du_an: Path, cfg=None, can_giong=True) -> int:
    cfg = cfg or bang.doc(du_an / TEN_EXCEL)
    loi = bang.kiem(cfg, du_an)
    if not can_giong:
        loi = [x for x in loi if "thiếu giọng" not in x]
    for x in loi:
        print("  LỖI", x)
    print(f"Excel: {len(cfg['muc'])} cảnh, {len(cfg['pd'])} câu lời đọc. "
          + ("ĐẠT" if not loi else f"{len(loi)} lỗi -> sửa Excel, lưu, rồi bấm lại 3. Kiểm Excel"))
    return 1 if loi else 0


def chuan_loi_doc(du_an: Path, pd: dict, cau: list) -> dict | None:
    """Loi may se doc cho cac cau; None khi con cho may de doc sai (da in ra)."""
    sys.path.insert(0, str(bang_tim("skills") / "tan-giong-doc-ban-tin" / "scripts"))
    import chuan_loi
    ra, loi = chuan_loi.kiem([(f"  câu {n}", pd[n]) for n in cau], chuan_loi.doc_cach_doc(du_an / "cach-doc.txt"))
    return None if loi else dict(zip(cau, ra))


def giong(du_an: Path, xem=False, chi: list[int] | None = None, lai=False) -> int:
    """Doc cau can doc. chi = chi cac cau nay; lai = doc lai ca khi da co (nghe chua ung)."""
    cfg = bang.doc(du_an / TEN_EXCEL)
    sy = bang_tim("skills") / "tan-giong-doc-ban-tin" / "scripts" / "synthesize.py"
    ten_giong = cfg["chung"].get("giong") or "hung-tan-chan-that"
    them = (cfg["chung"].get("giong_them") or "").split()
    la = [n for n in chi or [] if n not in cfg["pd"]]
    if la:
        print(f"Không có câu {', '.join(map(str, la))} trong trang Lời đọc"); return 1
    can = doi.cau_can_doc(cfg, du_an)
    if chi:
        can = [(n, "đọc lại") for n in chi] if lai else [x for x in can if x[0] in chi]
    thieu = [n for n, _ in can]
    print(f"Giọng {ten_giong}: {len(thieu)} câu cần đọc" + "".join(f"\n  câu {n}: {ly_do}" for n, ly_do in can))
    loi_doc = chuan_loi_doc(du_an, cfg["pd"], thieu) if thieu else {}
    if loi_doc is None:
        print("CHƯA ĐỌC GIỌNG: sửa trang Lời đọc, hoặc tạo cach-doc.txt trong dự án (mỗi dòng: OCOP = cách đọc)")
        return 1
    if not xem:  # file giong cu chua co ghi chu: ghi lai (coi nhu khop chu hien tai)
        for n in cfg["pd"]:
            f = bang.file_giong(du_an, n, cfg["chung"])
            if n not in thieu and f.exists() and not f.with_suffix(".txt").exists():
                doi.da_doc(cfg, du_an, n)
    if xem or not thieu:
        return 0
    tam = du_an / "media" / "_cau"
    tam.mkdir(parents=True, exist_ok=True)
    for n in thieu:
        f = bang.file_giong(du_an, n, cfg["chung"])
        (tam / f"cau-{n:02d}.txt").write_text(loi_doc[n], encoding="utf-8")
        subprocess.run([sys.executable, "-X", "utf8", str(sy), "--input", str(tam / f"cau-{n:02d}.txt"), "--voice", ten_giong,
                        "--out-dir", str(f.parent), "--out-name", f.stem, "--no-mp3", *them], check=True)
        doi.da_doc(cfg, du_an, n)
        print(f"  xong câu {n} -> {f.name}", flush=True)
        time.sleep(3)
    return 0


def nghe_thu(du_an: Path, xem=False) -> int:
    """Doc vai cau dau (uoc 12 s tro len) bang giong dang chon roi noi lai de nghe duyet TRUOC khi doc ca bai.
    Cau da doc duoc dung luon, khong phi. Bai hoc 28/12/2026: dung xong ca phim moi biet giong chua ung."""
    cfg = bang.doc(du_an / TEN_EXCEL)
    if not cfg["pd"]:
        print("Trang Lời đọc chưa có câu nào"); return 1
    chon, uoc = [], 0.0
    for n in sorted(cfg["pd"]):
        chon.append(n)
        uoc += len(cfg["pd"][n].split()) / 3.67
        if uoc >= 12:
            break
    print(f"Nghe thử giọng {ten_giong(cfg)}: câu {', '.join(map(str, chon))} (khoảng {uoc:.0f} giây)")
    if xem:
        return 0
    if giong(du_an, chi=chon):
        return 1
    ra = du_an / "thu" / "nghe-thu.wav"
    ra.parent.mkdir(exist_ok=True)
    vao = [x for n in chon for x in ("-i", str(bang.file_giong(du_an, n, cfg["chung"])))]
    loc = "".join(f"[{i}:a]aresample=48000,aformat=channel_layouts=mono,apad=pad_dur=0.35[a{i}];" for i in range(len(chon)))
    subprocess.run(["ffmpeg", "-v", "error", "-y", *vao, "-filter_complex",
                    loc + "".join(f"[a{i}]" for i in range(len(chon))) + f"concat=n={len(chon)}:v=0:a=1[o]", "-map", "[o]", str(ra)], check=True)
    ra.with_suffix(".txt").write_text(ten_giong(cfg), encoding="utf-8")
    print(f"NGHE: {ra}")
    return 0


def ten_giong(cfg: dict) -> str:
    c = cfg["chung"]
    return f"{c.get('giong') or 'hung-tan-chan-that'} {c.get('giong_them') or ''}".strip()


def kiem_video(du_an: Path, video: Path | None = None, xem=False) -> int:
    """Soi ban da xuat: chay lan luot 4 bo kiem may + bang anh de xem mat. Khong sua gi trong video."""
    v = video or du_an / "ra" / (bang.doc(du_an / TEN_EXCEL)["chung"].get("file_ra") or "video.mp4")
    if not v.exists():
        print(f"Chưa có video {v} -> bấm Xuất video trước"); return 1
    goc = Path(__file__).resolve().parent
    py = [sys.executable, "-X", "utf8"]
    qa = next(g / "scripts" / "video_qa.py" for g in goc.parents if (g / "scripts" / "video_qa.py").exists())
    viec = [("Âm lượng, khung hình", [*py, str(qa), str(v), "--strict", "--audio"]),
            ("Tiếng bị câm", [*py, str(goc / "kiem_tieng_cam.py"), str(v)]),
            ("Cảnh lặp", [*py, str(goc / "kiem_lap_canh.py"), str(v)]),
            ("Giật hình", [*py, str(goc / "kiem_giat_hinh.py"), str(v)])]
    if xem:
        print("Sẽ kiểm " + v.name + ": " + ", ".join(t for t, _ in viec) + ", rồi xuất bảng ảnh"); return 0
    hong = 0
    for ten, c in viec:
        r = subprocess.run(c, capture_output=True, text=True, encoding="utf-8", errors="replace")
        hong += r.returncode != 0
        print(f"  {'ĐẠT ' if r.returncode == 0 else 'LỖI '} {ten}", flush=True)
        if r.returncode:
            print("       " + "\n       ".join([x for x in (r.stdout + r.stderr).splitlines() if x.strip()][-4:]), flush=True)
            if ten == "Giật hình":
                print("       Thường do cảnh làm chậm (Tốc độ dưới 1): đặt Tốc độ = 1 cho cảnh ở giây đó rồi làm lại.", flush=True)
    d, b = _do_dai(v), du_an / "thu" / "bang-video.jpg"
    b.parent.mkdir(exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-threads", "2", "-i", str(v), "-vf", f"fps={31.9 / d:.5f},scale=400:-2,tile=8x4:padding=4",
                    "-frames:v", "1", str(b)], check=True)
    (du_an / "thu" / "kiem-video.json").write_text(json.dumps({"tep": str(v), "luc": v.stat().st_mtime, "hong": hong}), encoding="utf-8")
    print(f"ANH: {b}")
    print(f"KIỂM VIDEO: {'ĐẠT' if not hong else f'{hong} mục cần xem'} · {v.name} · {d // 60:.0f} phút {d % 60:04.1f} giây. Vẫn nên xem hết một lượt bằng mắt và tai.")
    return 1 if hong else 0


def _lich_moi(du_an: Path) -> int:
    """Excel hoac giong moi hon lich.json: tu tinh lai, nguoi bam khong phai nho buoc 'Tinh giay'."""
    p = du_an / "lich.json"
    cfg = bang.doc(du_an / TEN_EXCEL)
    f = [du_an / TEN_EXCEL, *(bang.file_giong(du_an, n, cfg["chung"]) for n in cfg["pd"])]
    if p.exists() and all(not x.exists() or x.stat().st_mtime <= p.stat().st_mtime + 1 for x in f):
        return 0
    print("Excel hoặc giọng vừa đổi: tính lại giây từng cảnh")
    return lich(du_an, False)


def bang_tim(ten: str) -> Path:
    from khuon_dung.hinh import _tim_len
    return _tim_len(ten)


def lich(du_an: Path, in_bang=True) -> int:
    cfg = bang.doc(du_an / TEN_EXCEL)
    if kiem(du_an, cfg):
        return 1
    L = bang.lap_lich(cfg, lambda n: _do_dai(bang.file_giong(du_an, n, cfg["chung"])))
    bang.ghi_lich(du_an, L)
    if in_bang:
        for m in L["muc"]:
            print(f"  {m['id']:>5} {bang.TEN_LOAI[m['loai']]:<10} {m['t0']:7.2f} s  +{m['dai']:5.2f} s")
    print(f"lich.json: {len(L['muc'])} cảnh, tổng {L['tong'] // 60:.0f} phút {L['tong'] % 60:04.1f} giây")
    return 0


def do_hoa(du_an: Path, xem=False) -> int:
    from khuon_dung import do_hoa as dh, hinh
    da = hinh.nap(du_an)
    lop = dh.ve_lop(da, xem=xem)
    print(f"chữ khóa / thẻ riêng {'sẽ vẽ' if xem else 'đã vẽ'}: {len(lop)} lớp")
    xong = dh.ve_dong(da, xem=xem)
    if not xem:
        print(f"banner / bộ chữ đã làm: {len(xong)} file")
    return 0


def cong_dung(du_an: Path, nguoi_bam=False, ra: Path | None = None) -> int:
    """Cong truoc phan ton cong: phieu chot da duyet, khong cho nao sua qua so lan, khong xuat thang ra ngoai du an.
    Bai hoc 26/12/2026: hook chi chan dung.py/tron.py/ghep.py nen dung bang khuon.py lot het cac cong."""
    import phieu_chot
    if not (du_an / phieu_chot.TEN_PHIEU).exists():
        if nguoi_bam:  # nguoi tu lam bang nut thi khong co phieu: khong nhac bang tu ky thuat
            return 0
        loi = ["chưa có phiếu chốt -> phieu_chot.py nhan <dự án> \"<lời anh>\" rồi đưa bảng cho anh duyệt"]
    else:
        try:
            phieu = phieu_chot.doc_phieu(du_an)
            loi = phieu_chot.kiem_phieu(phieu, du_an) + phieu_chot.kiem_so_lan_sua(phieu)
        except ValueError as e:
            loi = [f"không đọc được {phieu_chot.TEN_PHIEU}: {e}"]
    if ra and not ra.resolve().is_relative_to(du_an.resolve()):
        loi.append(f"xuất ra ngoài dự án ({ra}) -> ghép trong ra/, chấm đủ, rồi chạy phieu_chot.py xuat <dự án>")
    if not loi:
        return 0
    if nguoi_bam:
        print(f"NHẮC: phiếu chốt còn {len(loi)} mục chưa đủ (anh tự bấm nên máy vẫn làm):")
    else:
        print("CHƯA ĐƯỢC DỰNG:")
    for x in loi:
        print("  -", x)
    return 0 if nguoi_bam else 1


def soi(du_an: Path, cho_qua: list[str] = ()) -> int:
    import soi_lich
    return soi_lich.soi(du_an, list(cho_qua))


def ban_nhap(du_an: Path, xem=False) -> int:
    """Ghep nhap tu clip tho. Khong doi phieu duyet: day la thu de nguoi dung xem ROI moi duyet."""
    from khuon_dung import nhap
    t0 = time.time()
    ra = nhap.lam(du_an, xem)
    if not ra:
        return 0
    import phieu_chot
    if (du_an / phieu_chot.TEN_PHIEU).exists():  # ban nhap moi thi loi duyet ban cu het hieu luc
        phieu = phieu_chot.doc_phieu(du_an)
        phieu["ban_nhap"] = {"file": ra.relative_to(du_an).as_posix(), "nguoi_dung_duyet": False, "gop_y": ""}
        phieu_chot.ghi_phieu(du_an, phieu)
    print(f"BẢN NHÁP: {ra} ({time.time() - t0:.0f} giây)\n"
          "Xem cả phim, ghi mã cảnh cần đổi (chữ vàng góc trên), sửa trong Chỉnh sửa hoặc Excel rồi làm nháp lại.")
    return 0


def _soi_truoc_khi_dung(du_an: Path, L: dict) -> int:
    """Lich chua soi hoac canh da doi: tu soi. Con loi thi khong dung."""
    import soi_lich
    if soi_lich.chan_dung(du_an, L) is None:
        return 0
    print("Soi cảnh trước khi dựng (lặp, rung, hết clip)...", flush=True)
    if soi(du_an) == 0:
        return 0
    print("KHÔNG DỰNG: bấm nút Soi cảnh để xem từng lỗi, rồi đổi cảnh hoặc bấm Giữ cảnh này. "
          "(Lệnh: khuon.py soi <dự án> --cho-qua <mã trong ngoặc vuông>)")
    return 1


def _giay_mov(p: Path) -> float:
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)],
                                capture_output=True, text=True, check=True).stdout.strip())


def loi_lop_dong(ds: list, tep_the, tep_banner, giay=_giay_mov, fps: int = 25) -> list[str]:
    """Banner/the dong phai CO file va the phai du dai. Truoc 28/12/2026: thieu banner thi may im lang bo qua,
    doi giong lam cau dai ra thi the .mov het khung truoc canh."""
    loi = []
    for m in ds:
        if (m.get("banner") or m.get("ban_tep")) and not tep_banner(m).exists():
            loi.append(f"{m['id']}: chưa có banner {tep_banner(m).name} -> chạy khuon.py do-hoa trước")
        if m["loai"] == "t" and str(m.get("the", "")).lower().endswith((".mov", ".webm")):
            p = tep_the(m["the"])
            if not p.exists():
                loi.append(f"{m['id']}: chưa có thẻ {p.name}")
            elif giay(p) < m["dai"] - 1.5 / fps:
                loi.append(f"{m['id']}: thẻ {p.name} dài {giay(p):.2f} s, cảnh cần {m['dai']:.2f} s "
                           "(thiếu đuôi, thẻ sẽ biến mất) -> xuất thẻ dài hơn, hoặc vẽ thêm phần đuôi rồi nối")
    return loi


def dung(du_an: Path, ids: list[str], xem=False, lai=False) -> int:
    from khuon_dung import hinh
    da = hinh.nap(du_an)
    M = {m["id"]: m for m in da.L["muc"]}
    sai = [i for i in ids if i not in M]
    if sai:
        print("Không có cảnh:", ", ".join(sai), "(xem cột Mã trong trang Cảnh)"); return 1
    if ids:
        ly_do = {i: "chọn tay" for i in ids}
    elif lai:
        ly_do = {m["id"]: "dựng lại hết" for m in da.L["muc"]}
    else:
        ly_do = dict(doi.canh_can_dung(da.L, da))
        for m in da.L["muc"]:  # canh cu chua co van tay: ghi lai (coi nhu khop Excel hien tai)
            if m["id"] not in ly_do and not xem and not (da.RA / f"{m['id']}.van-tay").exists():
                doi.da_dung(m, da.L, da)
    ids = list(ly_do)
    print(f"Cần dựng {len(ids)} cảnh" + ("" if ids else " (không có gì đổi)"))
    thieu = loi_lop_dong([M[i] for i in ids], da.duong, hinh.tep_banner, fps=da.FPS)
    if thieu:
        print("KHÔNG DỰNG:", *thieu, sep="\n  - ")
        return 1
    if xem:
        for i in ids:
            print(f"  sẽ dựng {i} ({bang.TEN_LOAI[M[i]['loai']]}, {M[i]['dai']} s): {ly_do[i]}")
        return 0
    if ids and _soi_truoc_khi_dung(du_an, da.L):
        return 1
    for f in da.RA.glob("*.tam.mp4"):  # file tam con sot khi bam Dung luc dang dung
        f.unlink(missing_ok=True)
    for i in ids:
        t0 = time.time()
        out, k = hinh.render(M[i])
        doi.da_dung(M[i], da.L, da)
        print(f"  xong {i} ({ly_do[i]}): {k} khung, {time.time() - t0:.0f} s", flush=True)
        time.sleep(4)
    return 0


def khung(du_an: Path, spec: str) -> int:
    import cv2
    from khuon_dung import hinh
    da = hinh.nap(du_an)
    M = {m["id"]: m for m in da.L["muc"]}
    for s in spec.split(","):
        if ":" not in s:
            raise ValueError(f"Xem khung: gõ cảnh:giây, ví dụ v1:2.5 (đang gõ '{s}')")
        i, t = s.split(":", 1)
        if i not in M:
            raise ValueError(f"Không có cảnh {i} (xem cột Mã trong trang Cảnh)")
        g = hinh.mot_khung(M[i], float(t))
        p = du_an / "thu" / f"khung-{i}-{t}.jpg"
        p.parent.mkdir(exist_ok=True)
        cv2.imwrite(str(p), g, [cv2.IMWRITE_JPEG_QUALITY, 92])
        print(p)
    return 0


def xem_canh(du_an: Path, ids: list[str]) -> int:
    """Xem truoc canh vua sua (nut Xem truoc cua cua so Chinh sua): doc giong cau can doc, tinh giay, ve do hoa,
    roi chup khung giua canh. Khong dung video. In dong 'ANH: <file>' cho cua so hien anh."""
    for buoc in (lambda: giong(du_an), lambda: lich(du_an, False), lambda: do_hoa(du_an)):
        if buoc():
            return 1
    from khuon_dung import hinh
    M = {m["id"]: m for m in hinh.nap(du_an).L["muc"]}
    sai = [i for i in ids if i not in M]
    if sai or not ids:
        raise ValueError(f"Không có cảnh {', '.join(sai) or '(trống)'} (xem cột Mã trong trang Cảnh)")
    for i in ids:
        t = round(M[i]["dai"] / 2, 2)
        khung(du_an, f"{i}:{t}")
        print(f"ANH: {du_an / 'thu' / f'khung-{i}-{t}.jpg'}")
    return 0


def main(argv: list[str] | None = None) -> int:
    """Loi du doan duoc in mot dong tieng Viet (khong in khoi ma Python) de nguoi khong biet code doc duoc."""
    try:
        return _main(argv)
    except (FileNotFoundError, RuntimeError, ValueError, KeyError) as e:
        print(f"LỖI: {e.args[0] if e.args else e}")
        return 1
    except subprocess.CalledProcessError as e:
        print(f"LỖI: công cụ {Path(str(e.cmd[3] if len(e.cmd) > 3 else e.cmd[0])).name} dừng giữa chừng (mã {e.returncode})."
              " Đọc các dòng ngay phía trên.")
        return 1


def _main(argv: list[str] | None = None) -> int:
    for _s in (sys.stdout, sys.stderr):
        try:
            _s.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("viec", choices=["tao", "kiem", "giong", "nghe-thu", "nghe-lai", "kiem-video", "lich", "soi", "nhap", "do-hoa", "dung", "khung", "xem", "tron", "ghep", "xuat", "tat-ca"])
    ap.add_argument("du_an", type=Path)
    ap.add_argument("them", nargs="*", help="dung: ma canh; khung: v1:2.5,s1:1")
    ap.add_argument("--xem", action="store_true", help="chay kho: in se lam gi, khong ghi / khong render")
    ap.add_argument("--lai", action="store_true", help="dung: dung lai ca canh da co")
    ap.add_argument("--cho-qua", action="append", default=[], metavar="MA:CLIP",
                    help="soi: nguoi dung da xem va dong y giu canh nay")
    ap.add_argument("--nguoi-bam", action="store_true", help="chi cua so nut bam dung: nguoi dung tu bam, chi nhac")
    ap.add_argument("--ra", type=Path, help="ghep: duong dan mp4 cuoi")
    a = ap.parse_args(argv)
    du_an = a.du_an.resolve()
    if a.viec == "tao":
        return tao(du_an, a.xem)
    if not (du_an / TEN_EXCEL).exists():
        print(f"Chưa có {TEN_EXCEL} trong {du_an} -> chọn đúng thư mục dự án, hoặc bấm 1. Tạo dự án mới"); return 1
    _thap()
    from khuon_dung import tieng
    if a.viec == "kiem":
        return kiem(du_an)
    if a.viec in ("giong", "nghe-lai"):
        if not all(x.isdigit() for x in a.them):
            raise ValueError(f"Gõ số câu, ví dụ 3 5 (đang gõ '{' '.join(a.them)}')")
    if a.viec == "giong":
        return giong(du_an, a.xem, [int(x) for x in a.them] or None, lai=bool(a.them))
    if a.viec == "nghe-thu":
        return nghe_thu(du_an, a.xem)
    if a.viec == "nghe-lai":
        import nghe_lai
        return nghe_lai.main([str(du_an), *a.them, *(["--xem"] if a.xem else [])])
    if a.viec == "kiem-video":
        return kiem_video(du_an, a.ra, a.xem)
    if a.viec == "lich":
        return lich(du_an)
    if a.viec == "xem":
        return xem_canh(du_an, a.them)
    if a.viec in ("soi", "nhap", "do-hoa", "dung", "khung", "tron", "ghep", "xuat"):
        if a.xem and not (du_an / "lich.json").exists():
            print("Chưa tính giây -> bấm Soi cảnh trước (máy tự tính)"); return 1
        if not a.xem and _lich_moi(du_an):
            return 1
    if a.viec in ("dung", "tron", "ghep", "xuat", "tat-ca") and not a.xem and cong_dung(du_an, a.nguoi_bam, a.ra):
        return 1
    if a.viec == "soi":
        return soi(du_an, a.cho_qua)
    if a.viec == "nhap":
        return ban_nhap(du_an, a.xem)
    if a.viec == "do-hoa":
        return do_hoa(du_an, a.xem)
    if a.viec == "dung":
        return dung(du_an, a.them, a.xem, a.lai)
    if a.viec == "khung":
        return khung(du_an, ",".join(a.them))
    if a.viec == "tron":
        out = tieng.tron(du_an, a.xem)
        print("->", out) if out else None
        return 0
    if a.viec in ("ghep", "xuat"):
        if a.viec == "xuat":  # nut Xuat: tron tieng roi ghep, mot lan bam
            tieng.tron(du_an, a.xem)
        out = tieng.ghep(du_an, a.ra, a.xem)
        print("->", out) if out else None
        return 0
    # tat-ca
    if a.xem:
        rc = kiem(du_an, can_giong=False)
        print("Sẽ chạy: giong -> lich -> soi -> do-hoa -> dung -> tron -> ghep")
        return rc
    for buoc in (lambda: giong(du_an), lambda: lich(du_an, False), lambda: soi(du_an), lambda: do_hoa(du_an),
                 lambda: dung(du_an, [])):
        if buoc():
            return 1
    tieng.tron(du_an)
    out = tieng.ghep(du_an, a.ra)
    print("XONG ->", out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

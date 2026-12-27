"""Cua so bam nut cho khuon dung Excel -- dung va sua video khong can AI, khong can go lenh.

Mo bang ATT-NEWS.bat (thu muc goc repo) hoac: python menu_khuon.py
Moi nut chay mot lenh cua khuon.py; chu chay hien trong o duoi. Mot viec mot luc (may de nong).
"""
from __future__ import annotations

import json
import os
import queue
import subprocess
import sys
import threading
from pathlib import Path

DAY = Path(__file__).resolve().parent
KHUON = DAY / "khuon.py"
NHO = Path.home() / ".att-news-menu.json"

SO_TAY = DAY.parents[2] / "docs" / "so-tay" / "index.html"

# (ma, nhan nut, giai thich)
VIEC = [
    ("tao", "1. Tạo dự án mới", "Tạo thư mục + file Excel mẫu"),
    ("excel", "2. Mở Excel", "Điền 3 trang: Chung, Lời đọc, Cảnh"),
    ("kiem", "3. Kiểm Excel", "Báo lỗi theo cảnh, theo dòng"),
    ("giong", "4. Đọc giọng", "Đọc câu chưa có giọng hoặc vừa sửa chữ"),
    ("lich", "5. Tính giây", "Tính thời lượng từng cảnh"),
    ("do-hoa", "6. Vẽ đồ họa", "Chữ khóa, banner tên, bộ chữ"),
    ("khung", "7. Xem 1 khung", "Gõ cảnh:giây, ví dụ v1:2.5"),
    ("dung", "8. Dựng cảnh", "Trống = cảnh chưa có hoặc đã sửa; hoặc gõ v1 s3"),
    ("tron", "9. Trộn tiếng", "Giọng + tiếng thật + nhạc, -14 LUFS"),
    ("xuat", "10. Xuất ra Desktop", "Ghép video, lưu ra Desktop"),
    ("tat-ca", "▶  Làm hết", "Chạy bước 3 → 10, tự làm lại đúng phần đã sửa"),
]
NHOM_NUT = [("①  Chuẩn bị", ("tao", "excel", "kiem", "giong")),
            ("②  Dựng", ("lich", "do-hoa", "khung", "dung")),
            ("③  Xuất", ("tron", "xuat"))]


def _moi(p: Path, *sau: Path) -> bool:
    """p co va khong cu hon cac file sau."""
    if not p.exists():
        return False
    t = p.stat().st_mtime
    return all(not f.exists() or f.stat().st_mtime <= t + 1 for f in sau)


def trang_thai(du_an: Path) -> dict[str, tuple[bool | None, str]]:
    """Moi buoc: (True = xong, False = con viec, None = chua biet/khong ap dung, chu hien canh nut).
    Chi doc file, khong ghi gi -- an toan goi sau moi lan bam."""
    sys.path.insert(0, str(DAY))
    from khuon_dung import bang, doi
    du_an = Path(du_an)
    x = du_an / "du-an.xlsx"
    if not x.exists():
        return {"tao": (False, "chưa có du-an.xlsx trong thư mục này")}
    tt: dict[str, tuple[bool | None, str]] = {"tao": (True, "đã có du-an.xlsx")}
    try:
        cfg = bang.doc(x)
    except Exception as e:  # noqa: BLE001
        return dict(tt, excel=(False, f"không đọc được Excel: {e}"))
    tt["excel"] = (None, f"{len(cfg['muc'])} cảnh, {len(cfg['pd'])} câu")
    loi = [m for m in bang.kiem(cfg, du_an) if "thiếu giọng" not in m]
    tt["kiem"] = (True, "đạt") if not loi else (False, f"{len(loi)} lỗi, bấm để xem")
    can = doi.cau_can_doc(cfg, du_an)
    tt["giong"] = (True, f"đủ {len(cfg['pd'])} câu") if not can else (False, f"{len(can)} câu cần đọc")
    lich = du_an / "lich.json"
    giong = [bang.file_giong(du_an, n, cfg["chung"]) for n in cfg["pd"]]
    if not _moi(lich, x, *giong):
        tt["lich"] = (False, "Excel hoặc giọng mới sửa, cần tính lại" if lich.exists() else "chưa tính")
        return tt
    L = json.loads(lich.read_text(encoding="utf-8"))
    tt["lich"] = (True, f"{L['tong'] // 60:.0f} phút {L['tong'] % 60:04.1f} giây")
    try:
        from khuon_dung import do_hoa, hinh
        da = hinh.nap(du_an)
        n_lop = len(doi.lop_can_ve(do_hoa.lop_can_ve(da), da.DH / "lop"))
        n_dong = len(do_hoa.lenh_dong(da))
        tt["do-hoa"] = (True, "đủ") if not (n_lop or n_dong) else (False, f"{n_lop + n_dong} hình cần vẽ")
        if n_lop or n_dong:
            tt["dung"] = (False, "vẽ đồ họa trước")
            return tt
        canh = doi.canh_can_dung(L, da)
        sua = sum(1 for _, ly in canh if ly == "đã sửa")
        tt["dung"] = (True, f"đủ {len(L['muc'])} cảnh") if not canh else (
            False, f"{len(canh)} cảnh cần dựng" + (f" ({sua} đã sửa)" if sua else ""))
        if canh:
            return tt
        doan = [da.RA / f"{m['id']}.mp4" for m in L["muc"]]
        tieng = du_an / "ra" / "tieng.wav"
        tt["tron"] = (True, "xong") if _moi(tieng, lich, *giong) else (False, "cần trộn lại" if tieng.exists() else "chưa trộn")
        if tt["tron"][0]:
            v = ten_ra(du_an)
            tt["xuat"] = (True, f"đã xuất {v.name}") if _moi(v, tieng, *doan) else (False, "chưa xuất bản mới nhất")
    except Exception as e:  # noqa: BLE001 -- trang thai chi de xem, khong chan bam nut
        tt.setdefault("do-hoa", (None, f"chưa xem được: {e}"))
    return tt

CO_O = {"khung", "dung"}  # nut dung o nhap ben phai


def ten_ra(du_an: Path) -> Path:
    """Video cuoi luu ra Desktop, ten theo thu muc du an -- khong ghi de file trong du an."""
    return Path.home() / "Desktop" / f"{Path(du_an).name}.mp4"


def lenh(viec: str, du_an: Path, o: str = "", xem: bool = False, lai: bool = False) -> list[str] | None:
    """Lenh khuon.py cho mot nut; None = nut khong chay lenh (mo Excel)."""
    if viec == "excel":
        return None
    goc = [sys.executable, "-X", "utf8", str(KHUON)]
    o = " ".join(o.replace(",", " ").split())
    if viec == "xuat":
        c = [*goc, "ghep", str(du_an), "--ra", str(ten_ra(du_an))]
    elif viec == "tat-ca":
        c = [*goc, "tat-ca", str(du_an), "--ra", str(ten_ra(du_an))]
    elif viec == "khung":
        if not o:
            raise ValueError("Gõ cảnh:giây vào ô bên phải, ví dụ v1:2.5")
        c = [*goc, "khung", str(du_an), o.replace(" ", ",")]
    elif viec == "xem":
        if not o:
            raise ValueError("Chọn cảnh cần xem trước")
        c = [*goc, "xem", str(du_an), *o.split()]
    elif viec == "dung":
        c = [*goc, "dung", str(du_an), *o.split()]
        if lai:
            c.append("--lai")
    else:
        c = [*goc, viec, str(du_an)]
    if xem and viec not in ("tao", "khung", "xem"):
        c.append("--xem")
    elif viec in ("dung", "tron", "xuat", "tat-ca"):
        c.append("--nguoi-bam")  # nguoi dung tu bam: phieu chot thieu thi chi nhac
    return c


def lenh_dung(pid: int) -> list[str] | None:
    """Lenh tat ca cay tien trinh (khuon.py + ffmpeg + giong doc) tren Windows; None = dung terminate()."""
    return ["taskkill", "/T", "/F", "/PID", str(pid)] if sys.platform == "win32" else None


def doc_nho() -> dict:
    try:
        return json.loads(NHO.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def ghi_nho(**k) -> None:
    d = doc_nho()
    d.update({a: str(b) for a, b in k.items()})
    NHO.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")


def mo(p: Path) -> None:
    if sys.platform == "win32":
        os.startfile(str(p))  # noqa: S606 -- mo file/thu muc bang ung dung mac dinh cua Windows


DO, XANH_DAM, CAM, XANH_LA, XAM, NEN = "#C4161C", "#1F3A5F", "#C96A12", "#0E7C3A", "#6B7280", "#F4F6F9"
DAU = {True: ("✓", XANH_LA), False: ("●", CAM), None: ("•", XAM)}


def buoc_tiep(tt: dict) -> str | None:
    """Buoc dau tien con viec, theo thu tu nut -- de to noi nut can bam."""
    return next((m for m, _, _ in VIEC if tt.get(m, (None,))[0] is False), None)


class Menu:
    def __init__(self, root):
        import tkinter as tk
        from tkinter import ttk
        self.tk, self.root = tk, root
        root.title("ATT NEWS – Dựng video từ Excel")
        ty = max(1.0, root.winfo_fpixels("1i") / 96)  # man hinh 125% -> cua so to theo, chu net
        rong, cao = int(1220 * ty), int(700 * ty)
        cao = min(cao, root.winfo_screenheight() - int(70 * ty))  # chua cho thanh tac vu
        root.geometry(f"{rong}x{cao}+{int(20 * ty)}+{int(8 * ty)}")
        root.minsize(int(1100 * ty), min(int(620 * ty), cao))
        root.configure(bg=NEN)
        self.q: queue.Queue = queue.Queue()
        self.p: subprocess.Popen | None = None
        self.nut: list = []
        self.nut_ma: dict = {}
        self.dau: dict = {}
        self.tt: dict = {}
        self._hen = None
        self.cua_sua = None
        self._sau = None
        self._ra: list[str] = []

        st = ttk.Style(root)
        try:
            st.theme_use("clam")
        except tk.TclError:
            pass
        F = "Segoe UI"
        st.configure(".", font=(F, 10), background=NEN)
        st.configure("The.TFrame", background="white")
        st.configure("The.TLabel", background="white")
        st.configure("Nhom.TLabel", background="white", foreground=XANH_DAM, font=(F, 11, "bold"))
        st.configure("Mo.TLabel", background="white", foreground=XAM, font=(F, 9))
        st.configure("The.TCheckbutton", background="white")
        st.configure("TButton", padding=(10, 5))
        st.configure("Tiep.TButton", background="#FFE9C7", foreground="#7A3E00", font=(F, 10, "bold"))
        st.map("Tiep.TButton", background=[("active", "#FFD99A")])

        # --- dai tieu de
        dau = tk.Frame(root, bg=DO, height=54)
        dau.pack(fill="x")
        tk.Label(dau, text="ATT NEWS", bg=DO, fg="white", font=(F, 18, "bold")).pack(side="left", padx=(16, 10), pady=8)
        tk.Label(dau, text="Dựng và sửa video từ Excel — không cần AI", bg=DO, fg="#FFD7D9",
                 font=(F, 11)).pack(side="left")
        tk.Button(dau, text="📖  Sổ tay", command=self.so_tay, bg="white", fg=DO, relief="flat",
                  font=(F, 10, "bold"), padx=12, pady=4, cursor="hand2").pack(side="right", padx=14)

        # --- du an
        da = ttk.Frame(root, style="The.TFrame", padding=(12, 10))
        da.pack(fill="x", padx=12, pady=(10, 6))
        ttk.Label(da, text="Dự án", style="Nhom.TLabel").pack(side="left")
        self.du_an = tk.StringVar(value=doc_nho().get("du_an", ""))
        ttk.Entry(da, textvariable=self.du_an, font=(F, 10)).pack(side="left", padx=8, fill="x", expand=True)
        ttk.Button(da, text="Chọn thư mục…", command=self.chon).pack(side="left")
        ttk.Button(da, text="Mở thư mục", command=lambda: self._mo_tm("")).pack(side="left", padx=(6, 0))
        self.du_an.trace_add("write", lambda *_: self._hen_lam_moi())

        than = tk.Frame(root, bg=NEN)
        than.pack(fill="both", expand=True, padx=12, pady=(0, 10))
        trai = tk.Frame(than, bg=NEN)
        trai.pack(side="left", fill="y")
        phai = ttk.Frame(than, style="The.TFrame", padding=10)
        phai.pack(side="left", fill="both", expand=True, padx=(10, 0))

        # --- nut lon Lam het
        lon = ttk.Frame(trai, style="The.TFrame", padding=(12, 10))
        lon.pack(fill="x", pady=(0, 8))
        b = tk.Button(lon, text="▶  LÀM HẾT", command=lambda: self.bam("tat-ca"), bg=DO, fg="white",
                      activebackground="#A01015", activeforeground="white", relief="flat",
                      font=(F, 14, "bold"), padx=18, pady=6, cursor="hand2")
        b.pack(side="left")
        self.nut.append(b)
        self.nut_ma["tat-ca"] = b
        b2 = tk.Button(lon, text="✎  CHỈNH SỬA", command=self.mo_sua, bg=XANH_DAM, fg="white",
                       activebackground="#152B47", activeforeground="white", relief="flat",
                       font=(F, 12, "bold"), padx=12, pady=8, cursor="hand2")
        b2.pack(side="left", padx=(8, 0))
        kc = ttk.Frame(lon, style="The.TFrame")
        kc.pack(side="left", padx=12, fill="x", expand=True)
        ttk.Label(kc, text="Sửa Excel → lưu → bấm đây.", style="The.TLabel", font=(F, 10, "bold")).pack(anchor="w")
        ttk.Label(kc, text="Máy tự làm lại đúng phần đã sửa, xuất video ra Desktop.", style="Mo.TLabel").pack(anchor="w")
        self.tom = ttk.Label(kc, text="", style="The.TLabel", foreground=CAM, font=(F, 10, "bold"))
        self.tom.pack(anchor="w", pady=(2, 0))

        # --- 3 nhom buoc
        self.o_khung, self.o_dung = tk.StringVar(), tk.StringVar()
        self.xem = tk.BooleanVar(value=False)
        self.lai = tk.BooleanVar(value=False)
        ten = {m: (n, g) for m, n, g in VIEC}
        for tieu_de, ma_s in NHOM_NUT:
            k = ttk.Frame(trai, style="The.TFrame", padding=(12, 8))
            k.pack(fill="x", pady=(0, 8))
            ttk.Label(k, text=tieu_de, style="Nhom.TLabel").grid(row=0, column=0, columnspan=3, sticky="w", pady=(0, 4))
            r = 1
            for ma in ma_s:
                nhan, gt = ten[ma]
                bt = ttk.Button(k, text=nhan, width=19, command=lambda m=ma: self.bam(m))
                bt.grid(row=r, column=0, sticky="w", pady=2)
                self.nut.append(bt)
                self.nut_ma[ma] = bt
                d = tk.Label(k, text="•", fg=XAM, bg="white", font=(F, 12, "bold"), width=2)
                d.grid(row=r, column=1)
                tr = ttk.Label(k, text=gt, style="Mo.TLabel", width=46)
                tr.grid(row=r, column=2, sticky="w")
                self.dau[ma] = (d, tr, gt)
                r += 1
                if ma in ("khung", "dung"):
                    o = ttk.Frame(k, style="The.TFrame")
                    o.grid(row=r, column=2, sticky="w", pady=(0, 4))
                    ttk.Label(o, text="Gõ:", style="Mo.TLabel").pack(side="left")
                    ttk.Entry(o, textvariable=self.o_khung if ma == "khung" else self.o_dung, width=16).pack(side="left", padx=4)
                    if ma == "dung":
                        ttk.Checkbutton(o, text="Dựng lại cả cảnh đã có", variable=self.lai,
                                        style="The.TCheckbutton").pack(side="left", padx=4)
                    r += 1

        # --- phai: nhat ky
        hang = ttk.Frame(phai, style="The.TFrame")
        hang.pack(fill="x", pady=(0, 6))
        ttk.Label(hang, text="Máy đang làm gì", style="Nhom.TLabel").pack(side="left")
        self.dung_nut = ttk.Button(hang, text="■ Dừng", command=self.dung, state="disabled")
        self.dung_nut.pack(side="right")
        ttk.Button(hang, text="Mở video", command=self.mo_video).pack(side="right", padx=6)
        ttk.Checkbutton(hang, text="Chạy thử (chỉ in sẽ làm gì)", variable=self.xem,
                        style="The.TCheckbutton").pack(side="right", padx=6)
        khung_log = tk.Frame(phai, bg="white")
        khung_log.pack(fill="both", expand=True)
        cuon = ttk.Scrollbar(khung_log)
        cuon.pack(side="right", fill="y")
        self.log = tk.Text(khung_log, wrap="word", font=("Consolas", 10), bg="#FBFBFC", fg="#1F2937",
                           relief="flat", padx=10, pady=8, yscrollcommand=cuon.set)
        self.log.pack(fill="both", expand=True)
        cuon.configure(command=self.log.yview)
        self.log.tag_configure("loi", foreground="#B42318", font=("Consolas", 10, "bold"))
        self.log.tag_configure("xong", foreground=XANH_LA, font=("Consolas", 10, "bold"))
        self.log.tag_configure("tieu_de", foreground=XANH_DAM, font=("Segoe UI", 11, "bold"))
        self.viet("Chọn thư mục dự án (hoặc bấm 1. Tạo dự án mới).\n"
                  "Chấm xanh ✓ = xong, chấm cam ● = còn việc. Nút tô vàng = bước nên bấm tiếp.\n")
        root.update_idletasks()  # cao vua du noi dung (cot nut ben trai), khong vuot thanh tac vu
        can = root.winfo_reqheight()
        if can > root.winfo_height():
            cao = min(can, root.winfo_screenheight() - int(70 * ty))
            root.geometry(f"{rong}x{cao}")
        root.after(100, self._doc_q)
        self._hen_lam_moi()

    # ---- trang thai
    def _hen_lam_moi(self, cho: int = 500):
        if self._hen is not None:
            self.root.after_cancel(self._hen)
        self._hen = self.root.after(cho, self._lam_moi)

    def _lam_moi(self):
        self._hen = None
        da = self.du_an.get().strip()
        if not da:
            self.q.put(("tt", {}))
            return

        def lam():
            try:
                self.q.put(("tt", trang_thai(Path(da))))
            except Exception as e:  # noqa: BLE001 -- chi de hien, khong chan nut
                self.q.put(("tt", {"tao": (None, f"chưa xem được trạng thái: {e}")}))
        threading.Thread(target=lam, daemon=True).start()

    def _ve_tt(self, tt: dict):
        self.tt = tt
        for ma, (d, tr, gt) in self.dau.items():
            ok, chu = tt.get(ma, (None, None))
            ky, mau = DAU[ok]
            d.configure(text=ky, fg=mau)
            tr.configure(text=chu or gt, foreground=mau if ok is not None else XAM)
        tiep = buoc_tiep(tt)
        for ma, bt in self.nut_ma.items():
            if ma != "tat-ca":
                bt.configure(style="Tiep.TButton" if ma == tiep else "TButton")
        if not tt:
            self.tom.configure(text="")
        elif tiep is None and tt.get("xuat", (None,))[0]:
            self.tom.configure(text="✓ Video đã xuất bản mới nhất", foreground=XANH_LA)
        elif tiep:
            self.tom.configure(text=f"Còn việc: {dict((m, n) for m, n, _ in VIEC)[tiep]} — {tt[tiep][1]}",
                               foreground=CAM)

    # ---- thao tac
    def mo_sua(self):
        """Mo cua so Chinh sua (sua canh, loi doc bang nut)."""
        da = self.du_an.get().strip()
        if not da or not (Path(da) / "du-an.xlsx").exists():
            self.viet("Chưa có du-an.xlsx: chọn thư mục dự án hoặc bấm 1. Tạo dự án mới.\n")
            return
        if self.cua_sua is not None:
            self.cua_sua.w.lift()
            return
        import menu_sua
        try:
            self.cua_sua = menu_sua.ChinhSua(self, Path(da))
        except Exception as e:  # noqa: BLE001 -- bao loi tieng Viet thay vi dong cua so
            self.viet(f"LỖI: không mở được Chỉnh sửa: {e}\n")

    def chay(self, viec: str, o: str = "", sau=None):
        """Chay mot viec voi o nhap rieng; sau(rc, cac_dong) goi khi xong (cua so Chinh sua dung)."""
        if self.p is not None:
            self.viet("Đang chạy việc khác, chờ xong (hoặc bấm Dừng).\n")
            return
        self._sau = sau
        self.bam(viec, o=o)

    def so_tay(self):
        mo(SO_TAY) if SO_TAY.exists() else self.viet(f"Chưa có sổ tay: {SO_TAY}\n")

    def mo_video(self):
        v = ten_ra(Path(self.du_an.get().strip() or "."))
        mo(v) if v.exists() else self.viet(f"Chưa có video {v.name} trên Desktop: bấm LÀM HẾT.\n")

    def chon(self):
        from tkinter import filedialog
        d = filedialog.askdirectory(title="Chọn thư mục dự án (có du-an.xlsx)", initialdir=self.du_an.get() or None)
        if d:
            self.du_an.set(d)
            ghi_nho(du_an=d)

    def _mo_tm(self, con: str):
        p = Path(self.du_an.get()) / con
        if p.exists():
            mo(p)
        else:
            self.viet(f"Chưa có thư mục {p}\n")

    def viet(self, s: str):
        t = s.lstrip()
        tag = ("loi",) if t.startswith(("LỖI", "CÓ LỖI", "Traceback")) or " LỖI:" in s else (
            ("xong",) if t.startswith(("XONG", "Video:")) else ("tieu_de",) if t.startswith("===") else ())
        self.log.insert("end", s, tag)
        self.log.see("end")

    def bam(self, viec: str, cho=False, o: str | None = None):
        if self.p is not None:
            self.viet("Đang chạy việc khác, chờ xong (hoặc bấm Dừng).\n")
            return
        da = self.du_an.get().strip()
        if not da:
            self.viet("Chưa chọn thư mục dự án.\n")
            return
        du_an = Path(da)
        ghi_nho(du_an=du_an)
        if viec == "excel":
            x = du_an / "du-an.xlsx"
            mo(x) if x.exists() else self.viet("Chưa có du-an.xlsx: bấm 1. Tạo dự án mới.\n")
            return
        try:
            if o is None:
                o = self.o_khung.get() if viec == "khung" else self.o_dung.get() if viec == "dung" else ""
            c = lenh(viec, du_an, o, self.xem.get(), self.lai.get())
        except ValueError as e:
            self.viet(f"{e}\n")
            self._sau = None
            return
        ten = dict((m, n) for m, n, _ in VIEC).get(viec, "Xem trước cảnh " + (o or ""))
        self.viet(f"\n=== {ten.strip('▶ ')} ===\n")
        self._ra = []
        self._bat(False)
        t = threading.Thread(target=self._chay, args=(c, viec, du_an), daemon=True)
        t.start()
        if cho:
            t.join()

    def _chay(self, c, viec, du_an):
        env = dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONUTF8="1")
        try:
            self.p = subprocess.Popen(c, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                                      encoding="utf-8", errors="replace", env=env,
                                      creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
            for dong in self.p.stdout:
                self.q.put(dong)
            rc = self.p.wait()
        except OSError as e:
            self.q.put(f"Không chạy được: {e}\n")
            rc = 1
        self.p = None
        self.q.put(("xong", viec, rc, du_an))

    def _doc_q(self):
        try:
            while True:
                x = self.q.get_nowait()
                if isinstance(x, tuple) and x[0] == "tt":
                    self._ve_tt(x[1])
                elif isinstance(x, tuple):
                    _, viec, rc, du_an = x
                    self.viet("XONG.\n" if rc == 0 else f"CÓ LỖI (mã {rc}). Đọc dòng LỖI ở trên, làm theo rồi bấm lại.\n")
                    self._bat(True)
                    if rc == 0 and not self.xem.get():
                        if viec == "khung":
                            self._mo_tm("thu")
                        elif viec in ("xuat", "tat-ca") and ten_ra(du_an).exists():
                            self.viet(f"Video: {ten_ra(du_an)}\n")
                    self._hen_lam_moi(50)
                    sau, self._sau = self._sau, None
                    if sau:
                        sau(rc, list(self._ra))
                else:
                    self._ra.append(x)
                    self.viet(x)
        except queue.Empty:
            pass
        self.root.after(100, self._doc_q)

    def _bat(self, on: bool):
        for b in self.nut:
            b.configure(state="normal" if on else "disabled")
        self.dung_nut.configure(state="disabled" if on else "normal")

    def dung(self):
        p = self.p
        if p is None:
            return
        c = lenh_dung(p.pid)
        if c:
            subprocess.run(c, capture_output=True, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        else:
            p.terminate()
        self.viet("Đã dừng. Bấm lại nút đó thì máy làm tiếp phần còn thiếu.\n")


def main():
    import tkinter as tk
    if sys.platform == "win32":
        try:  # chu net tren man hinh phong to 125%/150% (khong thi Windows keo gian, chu nhoe)
            import ctypes
            ctypes.windll.shcore.SetProcessDpiAwareness(1)
        except (AttributeError, OSError):
            pass
    root = tk.Tk()
    Menu(root)
    root.mainloop()


if __name__ == "__main__":
    main()

"""Cua so Chinh sua (nut CHINH SUA trong ATT-NEWS.bat): sua canh va loi doc bang o va nut, khong can mo Excel.

Ghi thang vao du-an.xlsx qua khuon_dung/sua.py (giu giao dien Excel, sao luu moi lan luu, Hoan tac duoc).
Xem truoc = khuon.py xem <ma> (doc giong cau vua sua, tinh giay, ve do hoa, chup khung giua canh).
"""
from __future__ import annotations

from pathlib import Path

from khuon_dung import bang, sua

F = "Segoe UI"
NEN, DO, XANH_DAM, XANH_LA, CAM, XAM = "#F4F6F9", "#C4161C", "#1F3A5F", "#0E7C3A", "#C96A12", "#6B7280"
LOAI = list(bang.LOAI)
TEN_LOAI = {"mo-nhanh": "mở nhanh", "the-mo": "thẻ mở", "loi-binh": "lời bình", "the": "thẻ", "tieng-that": "tiếng thật",
            "ket": "kết"}
CO = {"anh", "on_dinh", "tat_pd"}
TRANG = [  # (ten trang, cac o)
    ("🎞  Hình", ["loai", "cau", "clip", "vao", "ra", "dai", "toc", "z0", "z1", "cx", "cy", "anh", "on_dinh"]),
    ("🔤  Chữ", ["k_tay", "k_lon", "k_vien", "bochu"]),
    ("🏷  Banner tên", ["banner", "ban_chu", "ban_tep", "ban_t", "ban_dy"]),
    ("✨  Hiệu ứng", ["the", "mo_vao", "mo_ra", "tat_pd", "sfx", "ghi_chu"]),
]
O_CLIP_NOI = {"clip", "vao", "toc", "z0", "z1", "cx", "cy", "anh"}  # dong clip noi tiep chi dung cac o nay
NHANH = [  # (nhan, {o: gia tri}) -- nut sua nhanh cho canh dang chon
    ("🔍 Zoom chậm vào", {"z0": 1, "z1": 1.12}),
    ("🔎 Kéo ra", {"z0": 1.12, "z1": 1}),
    ("⏸ Không zoom", {"z0": 1, "z1": 1}),
    ("🐢 Chậm lại", {"toc": 0.6}),
    ("▶ Tốc độ thường", {"toc": 1}),
    ("⚡ Nhanh hơn", {"toc": 1.3}),
    ("🌗 Mờ vào + ra", {"mo_vao": 12, "mo_ra": 12}),
    ("🖼 Ảnh tĩnh", {"anh": "có"}),
    ("🎥 Chống rung", {"on_dinh": "có"}),
    ("🚫 Tắt phụ đề", {"tat_pd": "có"}),
]


def nhan_canh(dong: list[dict], g: list[int], pd: dict) -> list[str]:
    """Dong hien trong danh sach canh: canh + cac clip noi tiep."""
    d = dong[g[0]]
    lo = str(d.get("loai") or "")
    mo_ta = ""
    if d.get("cau") not in (None, ""):
        n = str(d["cau"]).split(";")[0]
        mo_ta = pd.get(int(float(n)), "") if n.strip().replace(".", "").isdigit() else ""
    mo_ta = mo_ta or d.get("k_lon") or d.get("ban_chu") or d.get("the") or d.get("clip") or ""
    ra = [f"{d.get('id') or '?':<5} {TEN_LOAI.get(lo, lo):<10} {str(mo_ta)[:38]}"]
    ra += [f"        ↳ clip {dong[i].get('clip') or '?'}" for i in g[1:]]
    return ra


CHON = {"thu_muc_clip": "thu_muc", "logo": "anh", "the_mo": "thu_muc", "chu_the_mo": "mov", "the_ket": "thu_muc",
        "nhac": "nhac", "thu_muc_giong": "thu_muc"}
LOC_TEP = {"anh": [("Ảnh PNG", "*.png"), ("Tất cả", "*.*")], "mov": [("Video .mov", "*.mov"), ("Tất cả", "*.*")],
           "nhac": [("Nhạc", "*.mp3 *.wav *.m4a"), ("Tất cả", "*.*")]}


class ChinhSua:
    def __init__(self, menu, du_an: Path):
        import tkinter as tk
        from tkinter import ttk
        self.tk, self.ttk, self.menu = tk, ttk, menu
        self.du_an = Path(du_an)
        self.x = self.du_an / "du-an.xlsx"
        self.w = w = tk.Toplevel(menu.root)
        w.title(f"Chỉnh sửa – {self.du_an.name}")
        w.configure(bg=NEN)
        ty = max(1.0, w.winfo_fpixels("1i") / 96)
        w.geometry(f"{int(1240 * ty)}x{min(int(760 * ty), w.winfo_screenheight() - int(80 * ty))}+{int(40 * ty)}+{int(16 * ty)}")
        self.ban = False  # co thay doi chua luu
        self.chon: tuple[int, int] | None = None  # (canh, dong con)
        self.cau_chon: int | None = None
        self._anh = None
        self.bien: dict = {}
        self.o: dict = {}
        self.nap()

        # --- dai tren
        dau = tk.Frame(w, bg=XANH_DAM)
        dau.pack(fill="x")
        tk.Label(dau, text="✎  CHỈNH SỬA", bg=XANH_DAM, fg="white", font=(F, 15, "bold")).pack(side="left", padx=14, pady=8)
        tk.Label(dau, text="Chọn cảnh → sửa ô hoặc bấm nút → Lưu. Mỗi lần lưu có bản sao, bấm Hoàn tác để lấy lại.",
                 bg=XANH_DAM, fg="#D6E2F0", font=(F, 10)).pack(side="left")
        self.so = ttk.Notebook(w)
        self.so.pack(fill="both", expand=True, padx=10, pady=(8, 0))
        self._trang_canh()
        self._trang_loi()
        self._trang_chung()

        # --- thanh duoi
        duoi = tk.Frame(w, bg=NEN)
        duoi.pack(fill="x", padx=10, pady=8)
        tk.Button(duoi, text="💾  Lưu", command=self.luu, bg=XANH_LA, fg="white", relief="flat", font=(F, 11, "bold"),
                  padx=14, pady=4, cursor="hand2").pack(side="left")
        tk.Button(duoi, text="👁  Xem trước cảnh", command=self.xem_truoc, bg="white", fg=XANH_DAM, relief="flat",
                  font=(F, 11, "bold"), padx=12, pady=4, cursor="hand2").pack(side="left", padx=8)
        tk.Button(duoi, text="▶  Lưu và làm video", command=self.lam_video, bg=DO, fg="white", relief="flat",
                  font=(F, 11, "bold"), padx=14, pady=4, cursor="hand2").pack(side="left")
        tk.Button(duoi, text="↶  Hoàn tác", command=self.hoan_tac, bg="white", relief="flat", font=(F, 10),
                  padx=10, pady=4, cursor="hand2").pack(side="left", padx=8)
        self.tt = tk.Label(duoi, text="", bg=NEN, font=(F, 10, "bold"), anchor="w", justify="left", wraplength=int(560 * ty))
        self.tt.pack(side="left", fill="x", expand=True, padx=6)
        w.bind("<Control-s>", lambda e: self.luu())
        w.protocol("WM_DELETE_WINDOW", self.dong_cua_so)
        self.ve_ds()
        if self.nhom:
            self.chon_canh(0, 0)
        self.ve_cau()
        self._ve_chung()

    # ---------- du lieu
    def nap(self):
        self.dong = sua.doc_dong(self.x)
        self.pd = sua.doc_loi(self.x)
        self.chung = sua.doc_chung(self.x)
        self.moc = self.x.stat().st_mtime
        self.nhom = sua.nhom(self.dong)
        self.nap_clip()
        self.bo_chu, self.kieu_banner = bang._ds_kieu()

    def nap_clip(self):
        try:
            tm = Path(self.chung.get("thu_muc_clip") or "clip")
            tm = tm if tm.is_absolute() else self.du_an / tm
            self.clips = sorted({p.stem for p in tm.iterdir() if p.suffix.lower() in (".mp4", ".mov", ".mxf", ".mts", ".jpg", ".png")}) if tm.is_dir() else []
        except OSError:
            self.clips = []
        if "clip" in getattr(self, "o", {}):
            self.o["clip"].configure(values=self.clips)

    def bao(self, s: str, mau=XANH_LA):
        self.tt.configure(text=s, fg=mau)

    # ---------- trang Canh
    def _trang_canh(self):
        tk, ttk = self.tk, self.ttk
        f = tk.Frame(self.so, bg=NEN)
        self.so.add(f, text="  🎬  Cảnh  ")
        trai = tk.Frame(f, bg="white")
        trai.pack(side="left", fill="y", padx=(0, 8), pady=8)
        tk.Label(trai, text="Các cảnh (theo thứ tự trong video)", bg="white", fg=XANH_DAM, font=(F, 11, "bold")).pack(anchor="w", padx=10, pady=(8, 4))
        self.ds = tk.Listbox(trai, width=46, height=22, font=("Consolas", 10), activestyle="none", exportselection=False,
                             selectbackground="#FFE9C7", selectforeground="#3B2300", relief="flat", highlightthickness=0)
        self.ds.pack(fill="y", expand=True, padx=10)
        self.ds.bind("<<ListboxSelect>>", lambda e: self._bam_ds())
        nut = tk.Frame(trai, bg="white")
        nut.pack(fill="x", padx=10, pady=8)
        self.loai_moi = tk.StringVar(value="loi-binh")
        h1 = tk.Frame(nut, bg="white")
        h1.pack(fill="x")
        ttk.Button(h1, text="＋ Thêm cảnh", command=self.them_canh).pack(side="left")
        ttk.Combobox(h1, textvariable=self.loai_moi, values=LOAI, width=11, state="readonly").pack(side="left", padx=4)
        ttk.Button(h1, text="＋ Thêm clip vào cảnh", command=self.them_clip).pack(side="left")
        tk.Button(nut, text="🎴  Thẻ đồ họa 3D (chọn mẫu, gõ chữ)", command=self.the_3d, bg="#FFE9C7", fg="#7A3E00", relief="flat",
                  font=(F, 10, "bold"), pady=3, cursor="hand2").pack(fill="x", pady=(6, 0))
        h2 = tk.Frame(nut, bg="white")
        h2.pack(fill="x", pady=(6, 0))
        for t, c in (("⧉ Nhân đôi", self.nhan_doi), ("▲ Lên", lambda: self.doi_cho(-1)), ("▼ Xuống", lambda: self.doi_cho(1)),
                     ("🗑 Xóa", self.xoa)):
            ttk.Button(h2, text=t, command=c).pack(side="left", padx=(0, 4))

        phai = tk.Frame(f, bg="white")
        phai.pack(side="left", fill="both", expand=True, pady=8)
        self.tieu_de = tk.Label(phai, text="", bg="white", fg=DO, font=(F, 13, "bold"), anchor="w")
        self.tieu_de.pack(fill="x", padx=12, pady=(8, 2))
        nh = tk.Frame(phai, bg="white")
        nh.pack(fill="x", padx=12)
        tk.Label(nh, text="Sửa nhanh:", bg="white", fg=XAM, font=(F, 9)).grid(row=0, column=0, sticky="w")
        for j, (t, gt) in enumerate(NHANH):
            ttk.Button(nh, text=t, command=lambda g=gt: self.sua_nhanh(g)).grid(row=j // 5, column=1 + j % 5, sticky="we", padx=2, pady=2)
        giua = tk.Frame(phai, bg="white")
        giua.pack(fill="both", expand=True, padx=12, pady=6)
        self.the = ttk.Notebook(giua)
        self.the.pack(side="left", fill="both", expand=True)
        for ten, ks in TRANG:
            t = tk.Frame(self.the, bg="white", padx=8, pady=6)
            self.the.add(t, text=ten)
            for r, k in enumerate(ks):
                tk.Label(t, text=sua.TEN[k], bg="white", font=(F, 10, "bold"), anchor="w", width=14).grid(row=r, column=0, sticky="w", pady=2)
                v = tk.StringVar()
                v.trace_add("write", lambda *_: self._doi())
                if k in CO:
                    o = ttk.Checkbutton(t, variable=v, onvalue="có", offvalue="")
                elif k == "loai":
                    o = ttk.Combobox(t, textvariable=v, values=LOAI, width=30, state="readonly")
                elif k in ("clip", "bochu", "banner"):
                    ds = {"clip": self.clips, "bochu": self.bo_chu, "banner": self.kieu_banner}[k]
                    o = ttk.Combobox(t, textvariable=v, values=ds, width=30)
                else:
                    o = ttk.Entry(t, textvariable=v, width=34 if k in ("ban_chu", "k_lon", "sfx", "ghi_chu", "the") else 14)
                o.grid(row=r, column=1, sticky="w", padx=6)
                tk.Label(t, text=sua.GOI_Y.get(k, ""), bg="white", fg=XAM, font=(F, 9), anchor="w", justify="left",
                         wraplength=250).grid(row=r, column=2, sticky="w")
                self.bien[k], self.o[k] = v, o
            if ten.endswith("Hình"):
                self.xem_cau = tk.Label(t, text="", bg="#F1F5F9", fg="#334155", font=(F, 10, "italic"), anchor="w",
                                        justify="left", wraplength=560)
                self.xem_cau.grid(row=len(ks), column=0, columnspan=3, sticky="we", pady=(8, 0))
        ty = max(1.0, self.w.winfo_fpixels("1i") / 96)
        hop = tk.Frame(giua, bg="#E5E7EB", width=int(330 * ty), height=int(186 * ty))
        hop.pack(side="left", padx=(10, 0), anchor="n")
        hop.pack_propagate(False)
        self.khung_anh = tk.Label(hop, text="Bấm  👁 Xem trước cảnh\nđể thấy khung giữa cảnh", bg="#E5E7EB", fg=XAM,
                                  font=(F, 10))
        self.khung_anh.pack(fill="both", expand=True)
        self._hop_anh = hop

    def ve_ds(self):
        self.nhom = sua.nhom(self.dong)
        self.ds.delete(0, "end")
        self._vi = []  # dong listbox -> (canh, dong con)
        for c, g in enumerate(self.nhom):
            for j, s in enumerate(nhan_canh(self.dong, g, self.pd)):
                self.ds.insert("end", s)
                self._vi.append((c, j))
                if j:
                    self.ds.itemconfigure("end", fg=XAM)
        if self.chon and self.chon in self._vi:
            i = self._vi.index(self.chon)
            self.ds.selection_clear(0, "end")
            self.ds.selection_set(i)
            self.ds.see(i)

    def _bam_ds(self):
        s = self.ds.curselection()
        if not s:
            return
        c, j = self._vi[s[0]]
        if self.chon == (c, j):
            return
        if not self.ghi_o():
            self.ve_ds()
            return
        self.chon_canh(c, j)

    def chon_canh(self, c: int, j: int = 0):
        if self.chon is not None and self.chon != (c, j) and not self.ghi_o():
            return  # o dang go sai: giu canh cu de anh sua
        self.chon = (c, j)
        d = self.dong[self.nhom[c][j]]
        self._dang_nap = True
        for k, v in self.bien.items():
            v.set(sua.chu_o(d.get(k)))
            trang = "!disabled" if (j == 0 or k in O_CLIP_NOI) else "disabled"
            self.o[k].state([trang])
        self._dang_nap = False
        ma = self.dong[self.nhom[c][0]].get("id")
        self.tieu_de.configure(text=f"Cảnh {ma}" + (f" – clip thứ {j + 1}" if j else "") +
                               f"   ({TEN_LOAI.get(str(self.dong[self.nhom[c][0]].get('loai')), '')})")
        self._ve_cau_xem()
        self.ve_ds()

    def _ve_cau_xem(self):
        s = self.bien["cau"].get()
        cau = [x for x in s.replace(",", ";").split(";") if x.strip().isdigit()]
        self.xem_cau.configure(text="  ".join(f"Câu {n}: {self.pd.get(int(n), '(chưa có trong Lời đọc)')}" for n in cau) or "")

    def _doi(self):
        if not getattr(self, "_dang_nap", False):
            self.ban = True
            if "cau" in self.bien:
                self._ve_cau_xem()

    def ghi_o(self) -> bool:
        """O nhap -> dong dang chon. Go sai -> bao do, tra False."""
        if self.chon is None:
            return True
        c, j = self.chon
        if c >= len(self.nhom) or j >= len(self.nhom[c]):
            return True
        d = self.dong[self.nhom[c][j]]
        moi = {}
        try:
            for k, v in self.bien.items():
                if j and k not in O_CLIP_NOI:
                    continue
                moi[k] = sua.gia_tri(k, v.get())
        except ValueError as e:
            self.bao(f"⚠ {e}", DO)
            return False
        d.update(moi)
        return True

    def sua_nhanh(self, gt: dict):
        if self.chon is None:
            return
        for k, v in gt.items():
            if self.chon[1] and k not in O_CLIP_NOI:
                continue
            self.bien[k].set(sua.chu_o(v))
        self.bao("Đã sửa trong ô. Bấm 💾 Lưu để ghi vào Excel.", CAM)

    # ---------- nut danh sach
    def _sau_doi(self, c, j=0, ghi=True):
        self.ban = True
        self.nhom = sua.nhom(self.dong)
        self.chon = None
        self.chon_canh(min(c, len(self.nhom) - 1), j)

    def them_canh(self):
        if not self.ghi_o():
            return
        c = self.chon[0] if self.chon else None
        self.dong, k = sua.them_canh(self.dong, c, self.loai_moi.get())
        self._sau_doi(k)
        self.bao("Đã thêm cảnh. Điền Clip / Câu rồi bấm 💾 Lưu.", CAM)

    def the_3d(self):
        """Cua so chon mau the 3D; canh dang chon la the thi sua the do, khong thi them canh the moi ngay sau."""
        import menu_phu
        if not self.ghi_o():
            return
        d = self.dong[self.nhom[self.chon[0]][0]] if self.chon else {}
        self.cua_the = menu_phu.TheMau(self, str(d.get("the") or "") if d.get("loai") == "the" else "")

    def dat_the(self, the: str) -> bool:
        if not self.ghi_o():
            return False
        c = self.chon[0] if self.chon else None
        moi = c is None or self.dong[self.nhom[c][0]].get("loai") != "the"
        if moi:
            self.dong, c = sua.them_canh(self.dong, c, "the")
        self.dong[sua.nhom(self.dong)[c][0]]["the"] = the
        self._sau_doi(c)
        self.bao("Đã đặt thẻ. " + ("Điền ô Câu (thẻ này đi với câu đọc nào), rồi bấm 💾 Lưu." if moi else "Bấm 💾 Lưu."), CAM)
        return True

    def them_clip(self):
        if not self.chon or not self.ghi_o():
            return
        c = self.chon[0]
        self.dong = sua.them_clip(self.dong, c)
        self._sau_doi(c, len(sua.nhom(self.dong)[c]) - 1)

    def nhan_doi(self):
        if not self.chon or not self.ghi_o():
            return
        self.dong, k = sua.nhan_doi(self.dong, self.chon[0])
        self._sau_doi(k)

    def doi_cho(self, b):
        if not self.chon or not self.ghi_o():
            return
        self.dong, k = sua.doi_cho(self.dong, self.chon[0], b)
        self._sau_doi(k)

    def xoa(self):
        from tkinter import messagebox
        if not self.chon:
            return
        c, j = self.chon
        ma = self.dong[self.nhom[c][0]].get("id")
        if not messagebox.askyesno("Xóa", f"Xóa {'clip thứ ' + str(j + 1) + ' của ' if j else ''}cảnh {ma}?\n"
                                   "(Sau khi Lưu vẫn lấy lại được bằng Hoàn tác)", parent=self.w):
            return
        self.dong = sua.xoa(self.dong, c, j or None)
        self._sau_doi(max(0, c - (0 if j else 1)) if self.dong else 0)

    # ---------- trang Chung
    def _trang_chung(self):
        """Ca video dung chung: thu muc clip, logo, the mo/ket, nhac, giong, ten file ra. Nut Chon mo hop chon."""
        tk, ttk = self.tk, self.ttk
        f = tk.Frame(self.so, bg="white", padx=14, pady=10)
        self.so.add(f, text="  ⚙  Chung  ")
        tk.Label(f, text="Điền một lần cho cả video. Bấm 📂 Chọn để chọn thư mục / file thay vì gõ đường dẫn.",
                 bg="white", fg=XANH_DAM, font=(F, 11, "bold"), anchor="w").grid(row=0, column=0, columnspan=4, sticky="w", pady=(0, 8))
        self.bien_chung: dict = {}
        for r, (k, ten, goi_y) in enumerate(bang.CHUNG, start=1):
            tk.Label(f, text=ten, bg="white", font=(F, 10, "bold"), anchor="w", width=15).grid(row=r, column=0, sticky="w", pady=1)
            v = tk.StringVar()
            v.trace_add("write", lambda *_: self._doi())
            if k == "giong":
                o = ttk.Combobox(f, textvariable=v, values=bang.GIONG_DS, width=58)
            else:
                o = ttk.Entry(f, textvariable=v, width=60)
            o.grid(row=r, column=1, sticky="w", padx=6)
            if k in CHON:
                ttk.Button(f, text="📂 Chọn", command=lambda k=k: self._chon_tep(k)).grid(row=r, column=2, padx=2)
            tk.Label(f, text=goi_y, bg="white", fg=XAM, font=(F, 9), anchor="w").grid(row=r, column=3, sticky="w", padx=6)
            self.bien_chung[k] = v

    def _ve_chung(self):
        self._dang_nap = True
        for k, v in self.bien_chung.items():
            v.set(str(self.chung.get(k) or ""))
        self._dang_nap = False

    def _chon_tep(self, k: str):
        from tkinter import filedialog
        kieu = CHON[k]
        cu = self.bien_chung[k].get()
        dau = Path(cu) if cu and Path(cu).is_absolute() else self.du_an
        dau = dau if dau.is_dir() else dau.parent
        tieu_de = dict((a, b) for a, b, _ in bang.CHUNG)[k]
        if kieu == "thu_muc":
            p = filedialog.askdirectory(parent=self.w, initialdir=str(dau), title=tieu_de)
        else:
            p = filedialog.askopenfilename(parent=self.w, initialdir=str(dau), title=tieu_de,
                                           filetypes=LOC_TEP.get(kieu, [("Tất cả", "*.*")]))
        if p:
            self.bien_chung[k].set(p)

    def _doc_o_chung(self) -> dict:
        return {k: v.get().strip() for k, v in self.bien_chung.items()}

    # ---------- trang Loi doc
    def _trang_loi(self):
        tk, ttk = self.tk, self.ttk
        f = tk.Frame(self.so, bg=NEN)
        self.so.add(f, text="  🎙  Lời đọc  ")
        trai = tk.Frame(f, bg="white")
        trai.pack(side="left", fill="y", padx=(0, 8), pady=8)
        tk.Label(trai, text="Các câu (phụ đề hiện đúng chữ này)", bg="white", fg=XANH_DAM, font=(F, 11, "bold")).pack(anchor="w", padx=10, pady=(8, 4))
        self.ds_cau = tk.Listbox(trai, width=52, height=22, font=(F, 10), activestyle="none", exportselection=False,
                                 selectbackground="#FFE9C7", selectforeground="#3B2300", relief="flat", highlightthickness=0)
        self.ds_cau.pack(fill="y", expand=True, padx=10)
        self.ds_cau.bind("<<ListboxSelect>>", lambda e: self._bam_cau())
        h = tk.Frame(trai, bg="white")
        h.pack(fill="x", padx=10, pady=8)
        ttk.Button(h, text="＋ Thêm câu", command=self.them_cau).pack(side="left")
        ttk.Button(h, text="🗑 Xóa câu", command=self.xoa_cau).pack(side="left", padx=4)
        phai = tk.Frame(f, bg="white")
        phai.pack(side="left", fill="both", expand=True, pady=8)
        self.nhan_cau = tk.Label(phai, text="", bg="white", fg=DO, font=(F, 13, "bold"), anchor="w")
        self.nhan_cau.pack(fill="x", padx=12, pady=(8, 4))
        self.o_cau = tk.Text(phai, height=6, wrap="word", font=(F, 13), relief="solid", bd=1, padx=8, pady=6)
        self.o_cau.pack(fill="x", padx=12)
        self.o_cau.bind("<<Modified>>", self._go_cau)
        self.dem = tk.Label(phai, text="", bg="white", fg=XAM, font=(F, 10), anchor="w")
        self.dem.pack(fill="x", padx=12, pady=4)
        tk.Label(phai, text="Sửa chữ xong bấm 💾 Lưu. Khi làm video, máy tự đọc lại đúng câu đã sửa và dựng lại cảnh dùng câu đó.\n"
                            "Số và ngày (23/12, 1,4 tỷ) máy tự đổi thành chữ khi đọc.",
                 bg="white", fg=XAM, font=(F, 10), anchor="w", justify="left").pack(fill="x", padx=12, pady=8)

    def ve_cau(self):
        self.ds_cau.delete(0, "end")
        self._so_cau = sorted(self.pd)
        for n in self._so_cau:
            self.ds_cau.insert("end", f"{n:>3}.  {self.pd[n][:60]}")
        if self.cau_chon in self._so_cau:
            i = self._so_cau.index(self.cau_chon)
            self.ds_cau.selection_set(i)
            self.ds_cau.see(i)

    def _bam_cau(self):
        s = self.ds_cau.curselection()
        if not s:
            return
        self._ghi_cau()
        self.cau_chon = self._so_cau[s[0]]
        self._dang_nap_cau = True
        self.o_cau.delete("1.0", "end")
        self.o_cau.insert("1.0", self.pd[self.cau_chon])
        self.o_cau.edit_modified(False)
        self._dang_nap_cau = False
        self.nhan_cau.configure(text=f"Câu {self.cau_chon}")
        self._dem()

    def _go_cau(self, e=None):
        if self.o_cau.edit_modified():
            if not getattr(self, "_dang_nap_cau", False):
                self.ban = True
            self.o_cau.edit_modified(False)
            self._dem()

    def _dem(self):
        s = self.o_cau.get("1.0", "end").strip()
        n = len(s.split())
        dung = [str(self.dong[g[0]].get("id")) for g in sua.nhom(self.dong)
                if str(self.cau_chon) in str(self.dong[g[0]].get("cau") or "").replace(",", ";").split(";")]
        self.dem.configure(text=f"{n} chữ  ≈ {n / 3.7:.1f} giây (giọng Hùng Tân ~3,7 chữ/giây)     "
                                f"Dùng ở cảnh: {', '.join(dung) or 'chưa cảnh nào (điền số câu ở cột Câu của cảnh)'}")

    def _ghi_cau(self):
        if self.cau_chon is None or self.cau_chon not in self.pd:
            return
        s = " ".join(self.o_cau.get("1.0", "end").split())
        if s and s != self.pd[self.cau_chon]:
            self.pd[self.cau_chon] = s
            self.ban = True
            self.ve_cau()

    def them_cau(self):
        self._ghi_cau()
        n = max(self.pd, default=0) + 1
        self.pd[n] = "Câu mới."
        self.cau_chon = n
        self.ban = True
        self.ve_cau()
        self._bam_cau()
        self.o_cau.focus_set()
        self.o_cau.tag_add("sel", "1.0", "end")

    def xoa_cau(self):
        from tkinter import messagebox
        if self.cau_chon is None:
            return
        dung = [str(self.dong[g[0]].get("id")) for g in self.nhom
                if str(self.cau_chon) in str(self.dong[g[0]].get("cau") or "").replace(",", ";").split(";")]
        hoi = f"Xóa câu {self.cau_chon}?" + (f"\nCảnh đang dùng câu này: {', '.join(dung)} (nhớ sửa cột Câu)." if dung else "")
        if messagebox.askyesno("Xóa câu", hoi, parent=self.w):
            del self.pd[self.cau_chon]
            self.cau_chon = None
            self.ban = True
            self.o_cau.delete("1.0", "end")
            self.ve_cau()

    # ---------- luu / xem / hoan tac
    def luu(self) -> bool:
        from tkinter import messagebox
        if not self.ghi_o():
            return False
        self._ghi_cau()
        if self.x.stat().st_mtime > self.moc + 1:
            if not messagebox.askyesno("Excel vừa đổi", "File du-an.xlsx vừa được sửa ở nơi khác (Excel/WPS).\n"
                                       "Ghi đè bằng nội dung trong cửa sổ này?\n(Bản kia vẫn được sao lưu, Hoàn tác lấy lại được)",
                                       parent=self.w):
                return False
        try:
            chung = self._doc_o_chung()
            sua.luu(self.x, self.dong, self.pd, chung)
        except (RuntimeError, OSError) as e:
            self.bao(f"⚠ {e}", DO)
            return False
        self.moc = self.x.stat().st_mtime
        self.ban = False
        if chung != {k: str(self.chung.get(k) or "") for k in chung}:  # doi thu muc clip -> nap lai o chon clip
            self.chung = chung
            self.nap_clip()
        loi = sua.loi_chung(self.x)
        if self.chon:
            ma = str(self.dong[self.nhom[self.chon[0]][0]].get("id"))
            loi += sua.loi_cua_canh(self.x, ma)
        if loi:
            self.bao("Đã lưu, nhưng còn lỗi:\n" + "\n".join(loi[:3]), DO)
        else:
            self.bao("✓ Đã lưu vào Excel." + (f" Cảnh {ma} không có lỗi." if self.chon else ""), XANH_LA)
        self.menu._hen_lam_moi(50)
        return True

    def xem_truoc(self):
        if not self.chon or not self.luu():
            return
        ma = str(self.dong[self.nhom[self.chon[0]][0]].get("id"))
        self.bao(f"Đang xem trước cảnh {ma}… (đọc giọng câu mới nếu có, vẽ đồ họa; xem chữ chạy ở cửa sổ chính)", CAM)
        self.menu.chay("xem", ma, sau=self._hien_anh)

    def _hien_anh(self, rc, dong):
        if rc != 0:
            self.bao("⚠ Xem trước có lỗi: đọc dòng LỖI ở cửa sổ chính.", DO)
            return
        anh = [s.split("ANH:", 1)[1].strip() for s in dong if s.startswith("ANH:")]
        if not anh:
            return
        from PIL import Image, ImageTk
        im = Image.open(anh[-1])
        ty = max(1.0, self.w.winfo_fpixels("1i") / 96)
        im.thumbnail((int(330 * ty), int(186 * ty)))
        self._anh = ImageTk.PhotoImage(im)
        self.khung_anh.configure(image=self._anh, text="")
        self.bao(f"✓ Khung giữa cảnh: {Path(anh[-1]).name}", XANH_LA)

    def lam_video(self):
        if self.luu():
            self.menu.bam("tat-ca")
            self.bao("Đang làm video (chỉ làm lại phần đã sửa). Xem tiến độ ở cửa sổ chính.", CAM)

    def hoan_tac(self):
        from tkinter import messagebox
        if not messagebox.askyesno("Hoàn tác", "Lấy lại bản Excel trước lần Lưu gần nhất?", parent=self.w):
            return
        try:
            p = sua.hoan_tac(self.x)
        except RuntimeError as e:
            self.bao(f"⚠ {e}", DO)
            return
        if p is None:
            self.bao("Không còn bản nào để hoàn tác.", CAM)
            return
        self.nap()
        self.ban = False
        self.chon = None
        self.ve_ds()
        if self.nhom:
            self.chon_canh(0, 0)
        self.ve_cau()
        self.bao(f"↶ Đã lấy lại bản {p.stem.removeprefix('du-an-')}.", XANH_LA)
        self.menu._hen_lam_moi(50)

    def dong_cua_so(self):
        from tkinter import messagebox
        self._ghi_cau()
        if self.ban:
            tl = messagebox.askyesnocancel("Chưa lưu", "Có thay đổi chưa lưu. Lưu vào Excel trước khi đóng?", parent=self.w)
            if tl is None or (tl and not self.luu()):
                return
        self.w.destroy()
        self.menu.cua_sua = None

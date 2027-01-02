"""Hai cua so phu cua ATT-NEWS.bat, de nguoi khong biet lenh van lam duoc:

- CuaSoSoi: ket qua Soi canh (anh + tung loi), moi loi co nut 'Sua canh' va 'Giu canh nay'.
- TheMau:   chon mau the 3D, go chu, xem thu anh, dua vao canh.
"""
from __future__ import annotations

import json
from pathlib import Path

from khuon_dung import bang

DO, XANH_DAM, CAM, XANH_LA, XAM, NEN = "#C4161C", "#1F3A5F", "#C96A12", "#0E7C3A", "#6B7280", "#F4F6F9"
F = "Segoe UI"
CACH_SUA = {  # tu dau cua dong loi (soi_lich.py) -> noi de hieu + cach sua
    "LẶP": "Hai chỗ lấy cùng một đoạn clip, người xem thấy lại cảnh cũ. Đổi giây Vào hoặc đổi clip.",
    "GIỐNG HÌNH": "Hai cảnh nhìn gần như nhau. Đổi một cảnh sang clip khác.",
    "RUNG": "Đoạn này máy quay bị rung. Đổi giây Vào sang đoạn êm hơn, hoặc bật Chống rung.",
    "NGẮN": "Clip hết trước khi cảnh xong, cuối cảnh sẽ đứng hình. Đổi giây Vào sớm hơn, hoặc thêm clip.",
    "THIẾU CLIP": "Không thấy file clip. Kiểm tên clip và Thư mục clip.",
}


def doc_soi(du_an: Path) -> list[tuple[str, str]]:
    """[(ma, dong loi)] con lai cua lan soi gan nhat."""
    p = Path(du_an) / "soi.json"
    if not p.exists():
        return []
    return [(m, c) for m, c in json.loads(p.read_text(encoding="utf-8")).get("loi_ma", [])]


def cach_sua(chu: str) -> str:
    return next((v for k, v in CACH_SUA.items() if chu.startswith(k)), "")


def _anh(tep: Path, rong: int, cao: int):
    from PIL import Image, ImageTk
    im = Image.open(tep).convert("RGB")
    im.thumbnail((rong, cao))
    return ImageTk.PhotoImage(im)


class CuaSoSoi:
    def __init__(self, menu, du_an: Path):
        import tkinter as tk
        self.tk, self.menu, self.du_an = tk, menu, Path(du_an)
        self.w = w = tk.Toplevel(menu.root)
        self.ty = max(1.0, w.winfo_fpixels("1i") / 96)
        w.title(f"Soi cảnh – {self.du_an.name}")
        w.configure(bg=NEN)
        w.geometry(f"{int(1180 * self.ty)}x{int(620 * self.ty)}+{int(50 * self.ty)}+{int(30 * self.ty)}")
        self.dau = tk.Label(w, bg=XANH_DAM, fg="white", font=(F, 14, "bold"), anchor="w", padx=14, pady=8)
        self.dau.pack(fill="x")
        than = tk.Frame(w, bg=NEN)
        than.pack(fill="both", expand=True, padx=10, pady=10)
        phai = tk.Frame(than, bg="white")
        phai.pack(side="right", fill="y", padx=(10, 0))
        cuon = tk.Scrollbar(phai)
        cuon.pack(side="right", fill="y")
        self.ds = tk.Text(phai, width=50, wrap="word", bg="white", relief="flat", font=(F, 10), padx=10, pady=8,
                          cursor="arrow", yscrollcommand=cuon.set)
        self.ds.pack(fill="both", expand=True)
        cuon.configure(command=self.ds.yview)
        self.ds.tag_configure("loi", foreground=DO, font=(F, 10, "bold"))
        self.ds.tag_configure("cach", foreground="#334155")
        self.khung = tk.Label(than, bg="#E5E7EB", fg=XAM, font=(F, 10), cursor="hand2")
        self.khung.pack(side="left", fill="both", expand=True)
        self.khung.bind("<Button-1>", lambda e: self._phong_to())
        duoi = tk.Frame(w, bg=NEN)
        duoi.pack(fill="x", padx=10, pady=(0, 10))
        tk.Button(duoi, text="🔍  Soi lại", command=lambda: menu.bam("soi"), bg=XANH_LA, fg="white", relief="flat",
                  font=(F, 11, "bold"), padx=14, pady=4, cursor="hand2").pack(side="left")
        tk.Label(duoi, text="Bấm vào ảnh để phóng to. Bảng này là mọi cảnh theo thứ tự: nhìn xem có mặt người bị cắt, chữ cũ, cảnh trùng.",
                 bg=NEN, fg=XAM, font=(F, 9)).pack(side="left", padx=12)
        w.protocol("WM_DELETE_WINDOW", self.dong)
        self.nut: list = []
        self.ve()

    def ve(self):
        tk = self.tk
        loi = doc_soi(self.du_an)
        self.dau.configure(text=f"🔍  SOI CẢNH — {len(loi)} chỗ cần xem" if loi else "🔍  SOI CẢNH — ĐẠT, không còn chỗ nào cần sửa",
                           bg=DO if loi else XANH_LA)
        tep = self.du_an / "thu" / "soi-canh.jpg"
        if tep.exists():
            self._im = _anh(tep, int(740 * self.ty), int(500 * self.ty))
            self.khung.configure(image=self._im, text="")
        else:
            self.khung.configure(text="Chưa có ảnh: bấm Soi lại")
        self.ds.configure(state="normal")
        self.ds.delete("1.0", "end")
        self.nut = []
        for ma, chu in loi:
            canh = ma.split(":")[0]
            self.ds.insert("end", chu + "\n", "loi")
            self.ds.insert("end", cach_sua(chu) + "\n", "cach")
            h = tk.Frame(self.ds, bg="white")
            a = tk.Button(h, text=f"✎ Sửa cảnh {canh}", command=lambda c=canh: self.sua(c), bg=XANH_DAM, fg="white",
                          relief="flat", font=(F, 10, "bold"), padx=10, cursor="hand2")
            b = tk.Button(h, text="✓ Giữ cảnh này", command=lambda m=ma: self.giu(m), bg="#E8EDF3", relief="flat",
                          font=(F, 10), padx=10, cursor="hand2")
            a.pack(side="left")
            b.pack(side="left", padx=6)
            self.nut.append((ma, a, b))
            self.ds.window_create("end", window=h)
            self.ds.insert("end", "\n\n")
        if not loi:
            self.ds.insert("end", "Không thấy cảnh lặp, rung hay clip hết sớm.\n\nBấm 9. Vẽ thẻ và chữ để làm tiếp, hoặc LÀM HẾT.", "cach")
        self.ds.configure(state="disabled")

    def giu(self, ma: str):
        """Da xem va muon giu: soi lai, bo qua ma nay (nho luon cho cac lan sau)."""
        self.menu.chay("soi", ma)

    def sua(self, canh: str):
        self.menu.mo_sua()
        cs = self.menu.cua_sua
        if cs is None:
            return
        for i, g in enumerate(cs.nhom):
            if str(cs.dong[g[0]].get("id")) == canh:
                cs.chon_canh(i, 0)
        cs.w.lift()

    def _phong_to(self):
        self.menu.mo_tep(self.du_an / "thu" / "soi-canh.jpg")

    def dong(self):
        self.menu.cua_soi = None
        self.w.destroy()


class TheMau:
    """Chon 1 trong 8 mau the 3D, go chu, xem thu, dua vao canh. Ket qua: 'kieu|chu tay|CHU LON|nhan...' o cot The."""

    def __init__(self, cs, cu: str = ""):
        import tkinter as tk
        from tkinter import ttk
        from PIL import Image, ImageTk
        self.cs, self.md = cs, bang._the_3d()
        self.w = w = tk.Toplevel(cs.w)
        ty = max(1.0, w.winfo_fpixels("1i") / 96)
        w.title("Thẻ đồ họa 3D – gõ chữ là ra")
        w.configure(bg="white")
        w.geometry(f"+{int(70 * ty)}+{int(20 * ty)}")
        tk.Label(w, text="🎴  THẺ ĐỒ HỌA 3D: chọn mẫu → gõ chữ → Xem thử → Dùng thẻ này", bg=XANH_DAM, fg="white",
                 font=(F, 13, "bold"), anchor="w", padx=14, pady=8).pack(fill="x")
        mau = tk.Frame(w, bg="white")
        mau.pack(padx=12, pady=8)
        bang_anh = Image.open(self.md.HTML.parent / "bang.jpg")
        self.kieu = tk.StringVar(value="sao-vang")
        self._im = []
        for i, (k, (hop, _)) in enumerate(self.md.KIEU.items()):
            x, y = i % 4 * 480, i // 4 * 270
            im = ImageTk.PhotoImage(bang_anh.crop((x, y, x + 480, y + 270)).resize((int(232 * ty), int(130 * ty))))
            self._im.append(im)
            tk.Radiobutton(mau, image=im, text=hop, compound="top", variable=self.kieu, value=k, command=self._doi_kieu,
                           bg="white", selectcolor="#FFE9C7", indicatoron=False, font=(F, 9), wraplength=int(228 * ty),
                           cursor="hand2", bd=3).grid(row=i // 4, column=i % 4, padx=4, pady=4, sticky="n")
        duoi = tk.Frame(w, bg="white")
        duoi.pack(fill="x", padx=14, pady=(0, 12))
        nhap = tk.Frame(duoi, bg="white")
        nhap.pack(side="left", anchor="n")
        self.o = []
        for r, ten in enumerate(["Chữ tay (dòng nhỏ)", "CHỮ LỚN (tiêu đề)", "Nhãn 1", "Nhãn 2", "Nhãn 3", "Nhãn 4", "Nhãn 5"]):
            nh = tk.Label(nhap, text=ten, bg="white", font=(F, 10, "bold"), width=17, anchor="w")
            nh.grid(row=r, column=0, sticky="w", pady=2)
            v = tk.StringVar()
            e = ttk.Entry(nhap, textvariable=v, width=38)
            e.grid(row=r, column=1, pady=2)
            self.o.append((v, e, nh))
        self.nhac = tk.Label(nhap, text="", bg="white", fg=XAM, font=(F, 9), justify="left", wraplength=int(430 * ty), anchor="w")
        self.nhac.grid(row=7, column=0, columnspan=2, sticky="w", pady=(4, 0))
        nut = tk.Frame(nhap, bg="white")
        nut.grid(row=8, column=0, columnspan=2, sticky="w", pady=8)
        tk.Button(nut, text="👁  Xem thử", command=self.xem, bg="#E8EDF3", relief="flat", font=(F, 11, "bold"), padx=12,
                  pady=4, cursor="hand2").pack(side="left")
        tk.Button(nut, text="✓  Dùng thẻ này", command=self.dung, bg=XANH_LA, fg="white", relief="flat", font=(F, 11, "bold"),
                  padx=12, pady=4, cursor="hand2").pack(side="left", padx=8)
        hop = tk.Frame(duoi, bg="#E5E7EB", width=int(480 * ty), height=int(270 * ty))
        hop.pack(side="right", anchor="n")
        hop.pack_propagate(False)
        self.hinh = tk.Label(hop, bg="#E5E7EB", fg=XAM, font=(F, 10), text="Bấm Xem thử để thấy thẻ thật với chữ của bạn")
        self.hinh.pack(fill="both", expand=True)
        self.ty = ty
        if bang.la_the_3d(cu):
            p = [x.strip() for x in cu.split("|")]
            self.kieu.set(p[0] if p[0] in self.md.KIEU else "sao-vang")
            for (v, _, _), x in zip(self.o, p[1:]):
                v.set(x)
        self._doi_kieu()

    def _doi_kieu(self):
        n = self.md.KIEU[self.kieu.get()][1]
        for i, (_, e, _) in enumerate(self.o[2:]):
            e.state(["!disabled" if i < n else "disabled"])
        so = self.kieu.get() == "so-lieu"
        self.bao("Mỗi nhãn ghi Tên=giá trị, ví dụ: Lúa=12.500 tấn. Cùng đơn vị thì cột cao thấp đúng tỉ lệ." if so else
                 "Nhãn hiện dần theo câu đọc. Muốn đúng giây thì thêm @, ví dụ: Vết nứt@3.5", XAM)

    def bao(self, s: str, mau=DO):
        self.nhac.configure(text=s, fg=mau)

    def chu(self) -> str:
        n = 2 + self.md.KIEU[self.kieu.get()][1]
        p = [v.get().replace("|", "/").strip() for v, _, _ in self.o[:n]]
        while len(p) > 2 and not p[-1]:
            p.pop()
        return "|".join([self.kieu.get(), *p])

    def _dung_chu(self) -> str | None:
        kieu, _, chu = self.chu().partition("|")
        sai = self.md.kiem_chu(kieu, chu)
        if sai:
            self.bao("⚠ " + sai)
        return None if sai else f"{kieu}|{chu}"

    def xem(self):
        the = self._dung_chu()
        if the:
            self.bao("Đang vẽ thử…", CAM)
            self.cs.menu.chay("the-anh", the, sau=self._hien)

    def _hien(self, rc, dong):
        if not self.w.winfo_exists():
            return
        if rc:
            self.bao("⚠ " + next((s.strip() for s in dong if "LỖI" in s), "Chưa vẽ được, đọc dòng LỖI ở cửa sổ chính."))
            return
        self._anh_that = _anh(self.cs.du_an / "thu" / f"the-{self.kieu.get()}.jpg", int(480 * self.ty), int(270 * self.ty))
        self.hinh.configure(image=self._anh_that, text="")
        self.bao("Ưng rồi thì bấm ✓ Dùng thẻ này.", XANH_LA)

    def dung(self):
        the = self._dung_chu()
        if the and self.cs.dat_the(the):
            self.w.destroy()

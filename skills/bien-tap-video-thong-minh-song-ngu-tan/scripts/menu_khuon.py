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

# (ma, nhan nut, giai thich)
VIEC = [
    ("tao", "1. Tạo dự án mới", "Tạo thư mục + file Excel mẫu"),
    ("excel", "2. Mở Excel", "Điền 3 trang: Chung, Lời đọc, Cảnh"),
    ("kiem", "3. Kiểm Excel", "Báo lỗi theo cảnh, theo dòng"),
    ("giong", "4. Đọc giọng", "Đọc các câu chưa có giọng"),
    ("lich", "5. Tính giây", "Tính thời lượng từng cảnh"),
    ("do-hoa", "6. Vẽ đồ họa", "Chữ khóa, banner tên, bộ chữ"),
    ("khung", "7. Xem 1 khung", "Gõ vào ô: v1:2.5 (cảnh:giây)"),
    ("dung", "8. Dựng cảnh", "Gõ vào ô: v1 s3, để trống = cảnh chưa có"),
    ("tron", "9. Trộn tiếng", "Giọng + tiếng thật + nhạc, -14 LUFS"),
    ("xuat", "10. Xuất ra Desktop", "Ghép video, lưu ra Desktop"),
    ("tat-ca", "Làm hết 3→10", "Chạy liền các bước, xuất ra Desktop"),
]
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
    elif viec == "dung":
        c = [*goc, "dung", str(du_an), *o.split()]
        if lai:
            c.append("--lai")
    else:
        c = [*goc, viec, str(du_an)]
    if xem and viec != "tao" and viec != "khung":
        c.append("--xem")
    return c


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


class Menu:
    def __init__(self, root):
        import tkinter as tk
        from tkinter import ttk
        self.tk, self.root = tk, root
        root.title("ATT NEWS – Dựng video từ Excel")
        root.geometry("1000x620+40+20")
        root.minsize(900, 560)
        self.q: queue.Queue = queue.Queue()
        self.p: subprocess.Popen | None = None
        self.nut: list = []

        tren = ttk.Frame(root, padding=8)
        tren.pack(fill="x")
        ttk.Label(tren, text="Dự án:").pack(side="left")
        self.du_an = tk.StringVar(value=doc_nho().get("du_an", ""))
        ttk.Entry(tren, textvariable=self.du_an, width=80).pack(side="left", padx=6, fill="x", expand=True)
        ttk.Button(tren, text="Chọn thư mục…", command=self.chon).pack(side="left")
        ttk.Button(tren, text="Mở thư mục", command=lambda: self._mo_tm("")).pack(side="left", padx=4)

        giua = ttk.Frame(root, padding=(8, 0))
        giua.pack(fill="x")
        self.o_khung, self.o_dung = tk.StringVar(), tk.StringVar()
        self.xem = tk.BooleanVar(value=False)
        self.lai = tk.BooleanVar(value=False)
        for i, (ma, nhan, gt) in enumerate(VIEC):
            b = ttk.Button(giua, text=nhan, width=22, command=lambda m=ma: self.bam(m))
            b.grid(row=i, column=0, sticky="w", pady=2)
            self.nut.append(b)
            ttk.Label(giua, text=gt, foreground="#555").grid(row=i, column=1, sticky="w", padx=8)
            if ma == "khung":
                ttk.Entry(giua, textvariable=self.o_khung, width=24).grid(row=i, column=2, sticky="w")
            if ma == "dung":
                ttk.Entry(giua, textvariable=self.o_dung, width=24).grid(row=i, column=2, sticky="w")
                ttk.Checkbutton(giua, text="Dựng lại cả cảnh đã có", variable=self.lai).grid(row=i, column=3, sticky="w", padx=6)
        duoi = ttk.Frame(root, padding=8)
        duoi.pack(fill="x")
        ttk.Checkbutton(duoi, text="Chạy thử (--xem): chỉ in sẽ làm gì, không ghi, không render", variable=self.xem).pack(side="left")
        self.dung_nut = ttk.Button(duoi, text="Dừng", command=self.dung, state="disabled")
        self.dung_nut.pack(side="right")
        ttk.Button(duoi, text="Mở thư mục video ra", command=lambda: self._mo_tm("ra")).pack(side="right", padx=4)

        self.log = tk.Text(root, height=10, wrap="word", font=("Segoe UI", 10))
        self.log.pack(fill="both", expand=True, padx=8, pady=(0, 8))
        self.viet("Chọn thư mục dự án (hoặc bấm 1 để tạo mới), rồi bấm lần lượt từ trên xuống.\n")
        root.after(100, self._doc_q)

    # ---- thao tac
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
        self.log.insert("end", s)
        self.log.see("end")

    def bam(self, viec: str, cho=False):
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
            mo(x) if x.exists() else self.viet("Chưa có du-an.xlsx: bấm 1 để tạo.\n")
            return
        try:
            o = self.o_khung.get() if viec == "khung" else self.o_dung.get() if viec == "dung" else ""
            c = lenh(viec, du_an, o, self.xem.get(), self.lai.get())
        except ValueError as e:
            self.viet(f"{e}\n")
            return
        self.viet(f"\n=== {dict((m, n) for m, n, _ in VIEC)[viec]} ===\n")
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
                if isinstance(x, tuple):
                    _, viec, rc, du_an = x
                    self.viet("XONG.\n" if rc == 0 else f"CÓ LỖI (mã {rc}). Đọc dòng LỖI ở trên, sửa Excel rồi bấm lại.\n")
                    self._bat(True)
                    if rc == 0 and not self.xem.get():
                        if viec == "khung":
                            self._mo_tm("thu")
                        elif viec in ("xuat", "tat-ca") and ten_ra(du_an).exists():
                            self.viet(f"Video: {ten_ra(du_an)}\n")
                else:
                    self.viet(x)
        except queue.Empty:
            pass
        self.root.after(100, self._doc_q)

    def _bat(self, on: bool):
        for b in self.nut:
            b.configure(state="normal" if on else "disabled")
        self.dung_nut.configure(state="disabled" if on else "normal")

    def dung(self):
        if self.p is not None:
            self.p.terminate()
            self.viet("Đã dừng.\n")


def main():
    import tkinter as tk
    root = tk.Tk()
    Menu(root)
    root.mainloop()


if __name__ == "__main__":
    main()

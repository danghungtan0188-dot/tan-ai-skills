#!/usr/bin/env python3
"""Khung dọc bám mặt: video ngang 16:9 → 9:16 (hoặc 4:5, 1:1), khung trượt mượt theo người nói.

    python khung_doc.py vao.mp4 -o ra-doc.mp4                       # cả video, 9:16
    python khung_doc.py vao.mp4 -o ra.mp4 --tu 12 --den 20 --khung 4:5
    python khung_doc.py vao.mp4 -o ra.mp4 --xem                     # chỉ dò mặt + in kế hoạch, không render
    python khung_doc.py vao.mp4 -o ra.mp4 --anh-kiem kiem.jpg       # render xong chụp 8 khung để soát

Cách làm (như "Auto reframe" của CapCut, nhưng chạy trên máy):
1. Dò mặt bằng YuNet (OpenCV, MIT, có sẵn trong repo) mỗi 0,2 giây, đồng thời dò chỗ chuyển cảnh.
2. Mỗi cảnh: khung đi theo mặt to nhất (hai người đứng gần thì lấy giữa hai người). Có **vùng chết**: mặt xê dịch
   ít thì khung đứng yên, nhìn như người quay chứ không như máy rung. Rồi làm mượt trung bình trượt ~1 giây.
3. Cảnh **không đủ mặt** (cảnh toàn, B-roll, mặt quá nhỏ) → kiểu **nền mờ**: hình gốc nằm giữa, nền là chính
   hình đó phóng to làm mờ. Không cắt mù mất nội dung.
4. Sang cảnh mới thì khung nhảy ngay tới chỗ mặt mới, không trượt ngang qua.

Giới hạn: chỗ chuyển cảnh chỉ biết trong khoảng 0,2 giây, có thể lệch khung tối đa 5 khung hình đầu cảnh mới.
Chạy nhẹ: OpenCV 2 luồng, ffmpeg `-threads 2`. Không ghi đè file vào.
"""
from __future__ import annotations

import argparse
import math
import subprocess
import sys
import tempfile
from dataclasses import dataclass, field
from pathlib import Path

MODEL = (Path(__file__).resolve().parents[2] / "bien-tap-video-thong-minh-song-ngu-tan" / "assets" / "models"
         / "face_detection_yunet_2023mar.onnx")
KHUNG = {"9:16": (9, 16), "4:5": (4, 5), "1:1": (1, 1)}
BUOC = 0.2           # giây giữa hai lần dò
NGUONG_CANH = 0.5    # tương quan biểu đồ màu giữa hai mẫu thấp hơn → chuyển cảnh
TI_LE_CO_MAT = 0.5   # cảnh có mặt ở ít hơn tỉ lệ này số mẫu → kiểu nền mờ
VUNG_CHET = 0.10     # mặt lệch khỏi tâm khung ít hơn (× bề ngang khung) thì khung đứng yên
MUOT = 1.0           # giây, cửa sổ trung bình trượt
MAT_NHO = 0.04       # mặt hẹp hơn (× bề ngang video) thì bỏ qua: người ở xa, không đáng bám


@dataclass
class Mau:
    t: float
    mat: list[tuple[float, float, float, float]]   # (x0, y0, x1, y1) chuẩn hoá 0–1
    doi_canh: bool = False


@dataclass
class Canh:
    bd: float
    kt: float
    kieu: str                      # "bam" | "mo"
    diem: list[tuple[float, float]] = field(default_factory=list)   # (giây, mép trái khung, chuẩn hoá 0–1)


# ---------- dò ----------

def quet(video: Path, tu: float = 0.0, den: float | None = None, buoc: float = BUOC) -> tuple[list[Mau], tuple]:
    """Dò mặt + chuyển cảnh. Trả (mẫu với giây tính từ `tu`, (rộng, cao, fps))."""
    import cv2
    cv2.setNumThreads(2)
    cap = cv2.VideoCapture(str(video))
    if not cap.isOpened():
        raise SystemExit(f"Không mở được {video}")
    fps = cap.get(cv2.CAP_PROP_FPS) or 25
    W, H = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)), int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    w = 480
    h = round(w * H / W)
    det = cv2.FaceDetectorYN.create(str(MODEL), "", (w, h), 0.7)
    if tu > 0:
        cap.set(cv2.CAP_PROP_POS_MSEC, tu * 1000)
    moi = max(1, round(buoc * fps))
    out: list[Mau] = []
    truoc = None
    n = 0
    while cap.grab():
        t = tu + n / fps
        if den is not None and t > den:
            break
        if n % moi == 0:
            ok, fr = cap.retrieve()
            if ok:
                nho = cv2.resize(fr, (w, h))
                _, F = det.detect(nho)
                mat = []
                for x, y, bw, bh in ([] if F is None else F[:, :4]):
                    if bw / w >= MAT_NHO:
                        mat.append((max(0.0, x / w), max(0.0, y / h), min(1.0, (x + bw) / w), min(1.0, (y + bh) / h)))
                hsv = cv2.cvtColor(cv2.resize(nho, (64, 36)), cv2.COLOR_BGR2HSV)
                hist = cv2.calcHist([hsv], [0, 1], None, [16, 8], [0, 180, 0, 256])
                cv2.normalize(hist, hist)
                doi = truoc is not None and cv2.compareHist(truoc, hist, cv2.HISTCMP_CORREL) < NGUONG_CANH
                truoc = hist
                out.append(Mau(round(n / fps, 3), mat, doi))
        n += 1
    cap.release()
    if not out:
        raise SystemExit(f"Không đọc được khung hình nào từ {video}")
    return out, (W, H, fps)


# ---------- lập kế hoạch ----------

def be_ngang_khung(W: int, H: int, khung: str) -> int:
    """Bề ngang vùng cắt trên video gốc (px, số chẵn) để ra đúng tỉ lệ khung, giữ nguyên chiều cao."""
    a, b = KHUNG[khung]
    return min(W, int(H * a / b) // 2 * 2)


def chon_tam(mat: list[tuple[float, float, float, float]], cw: float) -> float | None:
    """Tâm ngang (0–1) khung nên đặt. cw = bề ngang khung (chuẩn hoá theo bề ngang video)."""
    if not mat:
        return None
    x0, x1 = min(m[0] for m in mat), max(m[2] for m in mat)
    if len(mat) > 1 and x1 - x0 <= 0.8 * cw:      # hai người đứng gần: lấy cả hai
        return (x0 + x1) / 2
    to = max(mat, key=lambda m: (m[2] - m[0]) * (m[3] - m[1]))
    return (to[0] + to[2]) / 2


def tach_canh(mau: list[Mau], het: float) -> list[list[Mau]]:
    nhom: list[list[Mau]] = []
    for m in mau:
        if not nhom or m.doi_canh:
            nhom.append([])
        nhom[-1].append(m)
    return nhom


def bam(tam: list[float], cw: float, buoc: float = BUOC) -> list[float]:
    """Vùng chết + trung bình trượt. Trả mép trái khung (0–1) từng mẫu."""
    cur = tam[0]
    giu = []
    for x in tam:
        lech = x - cur
        if abs(lech) > VUNG_CHET * cw:              # ra khỏi vùng chết: kéo khung tới mép vùng chết
            cur = x - math.copysign(VUNG_CHET * cw, lech)
        giu.append(cur)
    r = max(0, round(MUOT / buoc / 2))
    muot = [sum(giu[max(0, i - r): i + r + 1]) / len(giu[max(0, i - r): i + r + 1]) for i in range(len(giu))]
    return [min(max(c - cw / 2, 0.0), 1.0 - cw) for c in muot]


def lap_ke_hoach(mau: list[Mau], cw: float, het: float) -> list[Canh]:
    """mau: kết quả quet. cw: bề ngang khung chuẩn hoá. het: giây cuối (thời lượng đoạn)."""
    ds: list[Canh] = []
    nhom = tach_canh(mau, het)
    for i, g in enumerate(nhom):
        bd = g[0].t if i else 0.0
        kt = nhom[i + 1][0].t if i + 1 < len(nhom) else het
        tam = [chon_tam(m.mat, cw) for m in g]
        co = [x for x in tam if x is not None]
        if cw >= 0.999 or len(co) < TI_LE_CO_MAT * len(tam):
            ds.append(Canh(bd, kt, "mo"))
            continue
        # chỗ mất mặt: lấy mặt gần nhất trước đó (đầu cảnh thì lấy mặt đầu tiên)
        dien, cuoi = [], co[0]
        for x in tam:
            cuoi = x if x is not None else cuoi
            dien.append(cuoi)
        trai = bam(dien, cw)
        ds.append(Canh(bd, kt, "bam", [(max(bd, m.t), x) for m, x in zip(g, trai)]))
    return ds


# ---------- ffmpeg ----------

def lam_mo(muc: int) -> str:
    """boxblur trên ảnh đã thu 1/4; bán kính tự co theo cỡ ảnh (boxblur báo lỗi nếu lớn hơn nửa cạnh ngắn)."""
    return (f"boxblur=luma_radius='min({muc},min(w,h)/2-1)':luma_power=2:"
            f"chroma_radius='min({muc},min(cw,ch)/2-1)':chroma_power=2")


def lenh_sendcmd(ds: list[Canh], W: int, fps: float) -> str:
    """Mỗi khung hình một lệnh đặt mép trái crop (nội suy tuyến tính giữa các mẫu)."""
    dong = []
    for c in ds:
        if c.kieu != "bam" or not c.diem:
            continue
        t = c.bd
        while t < c.kt - 1e-6:
            truoc = [d for d in c.diem if d[0] <= t] or c.diem[:1]
            sau = [d for d in c.diem if d[0] > t] or c.diem[-1:]
            (t0, x0), (t1, x1) = truoc[-1], sau[0]
            x = x0 if t1 <= t0 else x0 + (x1 - x0) * (t - t0) / (t1 - t0)
            dong.append(f"{t:.3f} crop@b x {int(round(x * W))};")
            t += 1 / fps
    return "\n".join(dong) + "\n"


def bo_loc(ds: list[Canh], W: int, H: int, cwp: int, ra_w: int, ra_h: int, cmd: str | None) -> str:
    co_bam = any(c.kieu == "bam" for c in ds)
    co_mo = any(c.kieu == "mo" for c in ds)
    x0 = next((int(c.diem[0][1] * W) for c in ds if c.kieu == "bam" and c.diem), (W - cwp) // 2)
    nhanh_bam = (f"{'sendcmd=f=' + cmd + ',' if cmd else ''}crop@b=w={cwp}:h={H}:x={x0}:y=0,"
                 f"scale={ra_w}:{ra_h},setsar=1")
    nhanh_mo = (f"split[m1][m2];[m1]scale={ra_w}:{ra_h}:force_original_aspect_ratio=increase,crop={ra_w}:{ra_h},"
                f"scale=iw/4:-2,{lam_mo(10)},scale={ra_w}:{ra_h},setsar=1[nen];[m2]scale={ra_w}:-2,setsar=1[giua];"
                f"[nen][giua]overlay=(W-w)/2:(H-h)/2")
    if co_bam and not co_mo:
        return f"[0:v]{nhanh_bam},format=yuv420p[v]"
    if co_mo and not co_bam:
        return f"[0:v]{nhanh_mo},format=yuv420p[v]"
    bat = "+".join(f"between(t,{c.bd:.3f},{c.kt - 0.001:.3f})" for c in ds if c.kieu == "mo")
    return (f"[0:v]split[s1][s2];[s1]{nhanh_bam}[b];[s2]{nhanh_mo}[mo];"
            f"[b][mo]overlay=0:0:enable='{bat}',format=yuv420p[v]")


def lenh_ffmpeg(vao: Path, ra: Path, loc: str, tu: float, den: float | None) -> list[str]:
    cat = (["-ss", f"{tu:.3f}"] if tu > 0 else []) + (["-to", f"{den:.3f}"] if den is not None else [])
    return (["ffmpeg", "-hide_banner", "-loglevel", "error", "-y"] + cat +
            ["-i", str(vao.resolve()), "-filter_complex", loc, "-map", "[v]", "-map", "0:a?",
             "-c:v", "libx264", "-preset", "faster", "-crf", "18", "-threads", "2",
             "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(ra.resolve())])


def anh_kiem(video: Path, ra: Path, so: int = 8) -> None:
    dai = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                str(video)], capture_output=True, text=True, check=True).stdout.strip())
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(video), "-vf",
                    f"fps={so}/{max(dai, 0.1):.3f},scale=270:-2,tile={so // 2}x2:padding=6:color=0x202020",
                    "-frames:v", "1", "-threads", "2", str(ra)], check=True)


def tom_tat(ds: list[Canh]) -> str:
    dong = []
    for c in ds:
        if c.kieu == "bam":
            xs = [x for _, x in c.diem]
            dong.append(f"  {c.bd:7.2f}–{c.kt:7.2f}s  bám mặt  (mép trái {min(xs):.2f}–{max(xs):.2f})")
        else:
            dong.append(f"  {c.bd:7.2f}–{c.kt:7.2f}s  nền mờ   (không đủ mặt)")
    return "\n".join(dong)


def main(argv: list[str] | None = None) -> int:
    for st in (sys.stdout, sys.stderr):
        try:
            st.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("vao", type=Path)
    ap.add_argument("-o", "--ra", type=Path, required=True)
    ap.add_argument("--khung", default="9:16", choices=list(KHUNG))
    ap.add_argument("--rong", type=int, default=1080, help="bề ngang video ra (px)")
    ap.add_argument("--tu", type=float, default=0.0)
    ap.add_argument("--den", type=float)
    ap.add_argument("--xem", action="store_true", help="dò + in kế hoạch và lệnh, không render")
    ap.add_argument("--anh-kiem", type=Path, help="render xong chụp 8 khung vào ảnh này")
    a = ap.parse_args(argv)
    if not a.vao.exists():
        ap.error(f"không thấy {a.vao}")
    if a.ra.resolve() == a.vao.resolve():
        ap.error("không ghi đè file vào")
    mau, (W, H, fps) = quet(a.vao, a.tu, a.den)
    if a.den is not None:
        het = a.den - a.tu
    else:
        het = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                    str(a.vao)], capture_output=True, text=True, check=True).stdout.strip()) - a.tu
    cwp = be_ngang_khung(W, H, a.khung)
    ds = lap_ke_hoach(mau, cwp / W, het)
    p, q = KHUNG[a.khung]
    ra_w = a.rong // 2 * 2
    ra_h = round(ra_w * q / p / 2) * 2
    print(f"{a.vao.name}: {W}x{H} {fps:.2f} fps, {len(mau)} mẫu, {len(ds)} cảnh → {a.khung} {ra_w}x{ra_h}")
    print(tom_tat(ds))
    with tempfile.TemporaryDirectory() as td:
        cmd = None
        if any(c.kieu == "bam" for c in ds):
            (Path(td) / "lenh.txt").write_text(lenh_sendcmd(ds, W, fps), encoding="utf-8")
            cmd = "lenh.txt"     # chạy ffmpeg trong td: tránh phải thoát dấu ":" của đường dẫn Windows
        lenh = lenh_ffmpeg(a.vao, a.ra, bo_loc(ds, W, H, cwp, ra_w, ra_h, cmd), a.tu, a.den)
        if a.xem:
            print(subprocess.list2cmdline(lenh))
            return 0
        a.ra.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(lenh, check=True, cwd=td)
    print(f"-> {a.ra}")
    if a.anh_kiem:
        anh_kiem(a.ra, a.anh_kiem)
        print(f"-> {a.anh_kiem}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

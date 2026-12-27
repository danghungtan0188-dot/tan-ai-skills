"""Đọc kịch bản từng đoạn bằng VietVoice-TTS, chạy nhẹ để máy không sập.

    C:/Python314/python.exe scripts/doc_giong_nhe.py kich-ban.txt doan/ --mau mau-giong.wav --loi-mau loi-mau.txt

Trước khi đọc, lời được chuẩn hóa (số, ngày, viết tắt thành chữ; xem chuan_loi.py). Còn chỗ máy dễ đọc sai thì
DỪNG, không đọc. Câu dài được chẻ thành vế dưới 100 ký tự, đọc từng vế rồi nối, để máy không tự chẻ làm dư tiếng.
Chỉ xem lời sẽ đọc: thêm --xem.

Mỗi đoạn (ngăn bởi dòng trống) ra một file NN_<seed>.wav. Đoạn đã có thì bỏ qua,
nên máy sập giữa chừng chỉ mất đoạn đang đọc. Chạy kèm scripts/canh_may.ps1.
"""
import argparse
import ctypes
import os
import re
import sys
import time
from pathlib import Path

NHAN_TIET_KIEM = 0xF00  # luồng 8-11 = nhân E của i5-12450H; máy khác phải đổi bằng --nhan


def tach_doan(van_ban):
    return [" ".join(d.split()) for d in re.split(r"\n\s*\n", van_ban.strip()) if d.strip()]


def noi_ve(cac_ve, ra, nghi=0.18):
    """Nối WAV các vế, chèn khoảng lặng giữa hai vế."""
    import wave
    khung, ts = [], None
    for p in cac_ve:
        with wave.open(str(p), "rb") as w:
            t = w.getparams()[:3]
            if ts not in (None, t):
                raise ValueError(f"{p.name}: khác định dạng với vế trước")
            ts = t
            khung.append(w.readframes(w.getnframes()))
    kenh, rong, hz = ts
    with wave.open(str(ra), "wb") as w:
        w.setnchannels(kenh); w.setsampwidth(rong); w.setframerate(hz)
        w.writeframes((b"\0" * (int(hz * nghi) * kenh * rong)).join(khung))


def doc_doan(tts, ve, ra, doc_mot, nghi_may=0.0):
    """Đọc từng vế ra file tạm (có rồi thì bỏ qua), đủ vế mới nối thành ra."""
    import hashlib
    ds = []
    for v in ve:
        f = ra.with_name(f"{ra.stem}.{hashlib.sha1(v.encode()).hexdigest()[:8]}.ve.wav")
        if not f.exists():
            tam = f.with_suffix(".tmp.wav")
            doc_mot(tts, v, tam)
            os.replace(tam, f)
            time.sleep(nghi_may)
        ds.append(f)
    tam = ra.with_suffix(".tmp.wav")
    noi_ve(ds, tam)
    os.replace(tam, ra)
    for f in set(ds):
        f.unlink()


def ep_nhan(mat_na):
    k = ctypes.WinDLL("kernel32")
    k.GetCurrentProcess.restype = ctypes.c_void_p
    k.SetProcessAffinityMask.argtypes = [ctypes.c_void_p, ctypes.c_size_t]
    return bool(k.SetProcessAffinityMask(k.GetCurrentProcess(), mat_na))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("kich_ban", type=Path)
    p.add_argument("thu_muc", type=Path)
    p.add_argument("--mau", type=Path, required=True, help="WAV giọng mẫu (được chủ giọng cho phép)")
    p.add_argument("--loi-mau", type=Path, required=True, help="TXT đúng lời trong giọng mẫu")
    p.add_argument("--seed", type=int, default=9527, help="đoạn nào đọc sai thì đọc lại bằng seed khác")
    p.add_argument("--doan", type=int, nargs="*", help="chỉ đọc các đoạn này (đánh số từ 1)")
    p.add_argument("--nghi", type=float, default=8, help="giây nghỉ giữa hai đoạn")
    p.add_argument("--nhan", type=lambda s: int(s, 0), default=NHAN_TIET_KIEM, help="mặt nạ nhân CPU, 0 = không ép")
    p.add_argument("--cach-doc", type=Path, help="mỗi dòng: chữ gốc = cách đọc (mặc định cach-doc.txt cạnh kịch bản)")
    p.add_argument("--xem", action="store_true", help="chỉ in lời sẽ đọc, không đọc")
    a = p.parse_args()

    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/tan-giong-doc-ban-tin/scripts"))
    import chuan_loi
    for s in (sys.stdout, sys.stderr):
        s.reconfigure(encoding="utf-8", errors="replace")
    goc = tach_doan(a.kich_ban.read_text(encoding="utf-8-sig"))
    chon = a.doan or list(range(1, len(goc) + 1))
    cach = chuan_loi.doc_cach_doc(a.cach_doc or a.kich_ban.with_name("cach-doc.txt"))
    loi_doc, sai = chuan_loi.kiem([(f"Đoạn {i}", goc[i - 1]) for i in chon], cach)
    if sai:
        sys.exit("CHƯA ĐỌC: sửa kịch bản hoặc thêm vào cach-doc.txt rồi chạy lại")
    if a.xem:
        return
    if a.nhan and not ep_nhan(a.nhan):
        sys.exit("Không ép được nhân CPU: kiểm tra lại --nhan cho máy này")
    from vietvoicetts.api import TTSApi
    from vietvoicetts.core import ModelConfig

    loi_mau = a.loi_mau.read_text(encoding="utf-8-sig").strip()
    a.thu_muc.mkdir(parents=True, exist_ok=True)
    cau_hinh = ModelConfig(inter_op_num_threads=1, intra_op_num_threads=2, speed=0.96, random_seed=a.seed)
    with TTSApi(cau_hinh) as tts:
        def doc_mot(may, chu, ra):
            may.synthesize_to_file(chu, str(ra), reference_audio=str(a.mau), reference_text=loi_mau)

        for i, loi in zip(chon, loi_doc):
            ra = a.thu_muc / f"{i:02d}_{a.seed}.wav"
            if ra.exists():
                continue
            doc_doan(tts, chuan_loi.che_ve(loi), ra, doc_mot, min(a.nghi, 1))
            print("XONG", i, len(goc), flush=True)
            time.sleep(a.nghi)


if __name__ == "__main__":
    main()

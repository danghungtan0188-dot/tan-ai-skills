"""Đọc kịch bản từng đoạn bằng VietVoice-TTS, chạy nhẹ để máy không sập.

    C:/Python314/python.exe scripts/doc_giong_nhe.py kich-ban.txt doan/ --mau mau-giong.wav --loi-mau loi-mau.txt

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
    a = p.parse_args()

    if a.nhan and not ep_nhan(a.nhan):
        sys.exit("Không ép được nhân CPU: kiểm tra lại --nhan cho máy này")
    from vietvoicetts.api import TTSApi
    from vietvoicetts.core import ModelConfig

    doan = tach_doan(a.kich_ban.read_text(encoding="utf-8-sig"))
    loi_mau = a.loi_mau.read_text(encoding="utf-8-sig").strip()
    a.thu_muc.mkdir(parents=True, exist_ok=True)
    cau_hinh = ModelConfig(inter_op_num_threads=1, intra_op_num_threads=2, speed=0.96, random_seed=a.seed)
    with TTSApi(cau_hinh) as tts:
        for i in a.doan or range(1, len(doan) + 1):
            ra = a.thu_muc / f"{i:02d}_{a.seed}.wav"
            if ra.exists():
                continue
            tam = ra.with_suffix(".tmp.wav")
            tts.synthesize_to_file(doan[i - 1], str(tam), reference_audio=str(a.mau), reference_text=loi_mau)
            os.replace(tam, ra)
            print("XONG", i, len(doan), flush=True)
            time.sleep(a.nghi)


if __name__ == "__main__":
    main()

"""Ghép các đoạn WAV thành một bài đọc theo danh sách JSON, dùng lại câu đã đọc ở bài trước.

    python scripts/ghep_giong.py ghep.json bai.wav

ghep.json: [["doan/01.wav", tu_giay, den_giay_hoac_null, nghi_sau_giay], ...]
Chỉ cắt ở chỗ lặng. Không ghi đè file đã có.
"""
import json
import sys
import wave
from pathlib import Path

import numpy as np


def ghep(muc, dau=0.3, mep=0.012):
    tan_so, ra = None, []
    for tep, tu, den, nghi in muc:
        with wave.open(str(tep)) as w:
            if w.getnchannels() != 1 or w.getsampwidth() != 2 or tan_so not in (None, w.getframerate()):
                raise ValueError(f"{tep}: cần WAV 16-bit mono, cùng tần số với các đoạn khác")
            x = np.frombuffer(w.readframes(w.getnframes()), np.int16)
            if tan_so is None:
                tan_so = w.getframerate()
                ra.append(np.zeros(int(dau * tan_so), np.int16))
        x = x[int(tu * tan_so):None if den is None else int(den * tan_so)].astype(float)
        n = int(mep * tan_so)
        if len(x) < 2 * n:
            raise ValueError(f"{tep}: khoảng cắt {tu}-{den} quá ngắn")
        x[:n] *= np.linspace(0, 1, n)
        x[-n:] *= np.linspace(1, 0, n)
        ra += [x.astype(np.int16), np.zeros(int(nghi * tan_so), np.int16)]
    return tan_so, np.concatenate(ra)


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    dich = Path(sys.argv[2])
    if dich.exists():
        sys.exit(f"Đã có {dich}, không ghi đè")
    tan_so, x = ghep(json.loads(Path(sys.argv[1]).read_text(encoding="utf-8")))
    with wave.open(str(dich), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(tan_so)
        w.writeframes(x.tobytes())
    print(f"{dich}: {len(x) / tan_so:.1f} giây")


if __name__ == "__main__":
    main()

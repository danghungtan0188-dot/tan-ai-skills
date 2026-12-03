#!/usr/bin/env python3
"""Tach mot anh thanh 3 lop theo do sau (nen / giua / truoc) de dung chuyen dong may quay 2.5D.

Chay TRONG Docker (image att-depth:1) — mq_dung.py goi san. Chay tay:
  docker run --rm --cpus 2 -v <skill>:/skill:ro -v <thu-muc-anh>:/vao:ro -v <ra>:/ra \
    -v %USERPROFILE%/.cache/huggingface:/root/.cache/huggingface att-depth:1 \
    python /skill/scripts/tach_lop.py /vao/anh.jpg /ra

Mo hinh: Depth Anything V2 Small (Apache-2.0) ban ONNX cua onnx-community (~100 MB, tai mot lan vao cache HuggingFace).
Ra: do-sau.png, lop-0-nen.png (anh da va cho trong), lop-1-giua.png, lop-2-truoc.png (PNG nen trong), tach.json.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

MO_HINH = ("onnx-community/depth-anything-v2-small", "onnx/model.onnx")
RONG_TOI_DA = 1920


def chia_lop(sau: np.ndarray, ty_le_truoc: float = 0.22, ty_le_giua: float = 0.30) -> tuple[np.ndarray, np.ndarray]:
    """sau: do gan 0..1 (1 = gan nhat). Tra ve (mat na truoc, mat na giua) kieu bool.

    Lop truoc = ty_le_truoc dien tich gan nhat; lop giua = ty_le_giua tiep theo; con lai la nen.
    Thuan numpy de test duoc khong can OpenCV/mo hinh.
    """
    nguong_truoc = np.quantile(sau, 1 - ty_le_truoc)
    nguong_giua = np.quantile(sau, 1 - ty_le_truoc - ty_le_giua)
    truoc = sau >= nguong_truoc
    giua = (sau >= nguong_giua) & ~truoc
    return truoc, giua


def do_sau(anh_rgb: np.ndarray) -> np.ndarray:
    import onnxruntime as ort
    from huggingface_hub import hf_hub_download

    import cv2

    duong = hf_hub_download(MO_HINH[0], MO_HINH[1])
    phien = ort.InferenceSession(duong, providers=["CPUExecutionProvider"])
    h, w = anh_rgb.shape[:2]
    k = 518 / max(h, w)
    nh, nw = max(14, round(h * k / 14) * 14), max(14, round(w * k / 14) * 14)
    x = cv2.resize(anh_rgb, (nw, nh), interpolation=cv2.INTER_CUBIC).astype(np.float32) / 255
    x = (x - np.array([0.485, 0.456, 0.406], np.float32)) / np.array([0.229, 0.224, 0.225], np.float32)
    x = x.transpose(2, 0, 1)[None]
    ten_vao = phien.get_inputs()[0].name
    ra = phien.run(None, {ten_vao: x})[0]
    d = np.squeeze(ra).astype(np.float32)
    d = cv2.resize(d, (w, h), interpolation=cv2.INTER_CUBIC)
    d = (d - d.min()) / max(1e-6, float(d.max() - d.min()))  # Depth Anything ra "do gan": lon = gan
    return cv2.GaussianBlur(d, (0, 0), 3)


def main() -> int:
    import cv2

    sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) < 3:
        print(__doc__)
        return 2
    vao, ra = Path(sys.argv[1]), Path(sys.argv[2])
    ra.mkdir(parents=True, exist_ok=True)
    bgr = cv2.imread(str(vao), cv2.IMREAD_COLOR)
    if bgr is None:
        raise SystemExit(f"khong doc duoc anh {vao}")
    if bgr.shape[1] > RONG_TOI_DA:
        k = RONG_TOI_DA / bgr.shape[1]
        bgr = cv2.resize(bgr, (RONG_TOI_DA, round(bgr.shape[0] * k)), interpolation=cv2.INTER_AREA)
    h, w = bgr.shape[:2]
    sau = do_sau(cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB))
    cv2.imwrite(str(ra / "do-sau.png"), (sau * 255).astype(np.uint8))
    truoc, giua = chia_lop(sau)
    nhan = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))
    m_truoc = cv2.morphologyEx(truoc.astype(np.uint8) * 255, cv2.MORPH_OPEN, nhan)
    m_giua_truoc = cv2.morphologyEx((truoc | giua).astype(np.uint8) * 255, cv2.MORPH_OPEN, nhan)

    def va(anh: np.ndarray, mat_na: np.ndarray) -> np.ndarray:
        """Va cho trong (inpaint) tren anh nho cho nhanh roi phong lai, chi thay vung mat na."""
        rong = cv2.dilate(mat_na, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (31, 31)))
        k = 640 / max(h, w)
        nho = cv2.resize(anh, (round(w * k), round(h * k)), interpolation=cv2.INTER_AREA)
        mn = cv2.resize(rong, nho.shape[1::-1], interpolation=cv2.INTER_NEAREST)
        vn = cv2.inpaint(nho, mn, 9, cv2.INPAINT_TELEA)
        lon = cv2.resize(vn, (w, h), interpolation=cv2.INTER_CUBIC)
        a = (cv2.GaussianBlur(rong, (0, 0), 6).astype(np.float32) / 255)[..., None]
        return (lon * a + anh * (1 - a)).astype(np.uint8)

    def lop(anh: np.ndarray, mat_na: np.ndarray) -> np.ndarray:
        alpha = cv2.GaussianBlur(mat_na, (0, 0), 2.5)  # mep mem, khong rang cua
        return np.dstack([anh, alpha])

    nen = va(bgr, m_giua_truoc)                       # nen: xoa ca giua + truoc roi va
    giua_anh = va(bgr, m_truoc)                       # giua: xoa vung truoc de khi truoc truot khong lo "bong ma"
    cv2.imwrite(str(ra / "lop-0-nen.png"), nen)
    cv2.imwrite(str(ra / "lop-1-giua.png"), lop(giua_anh, m_giua_truoc))
    cv2.imwrite(str(ra / "lop-2-truoc.png"), lop(bgr, m_truoc))
    tt = {"anh": vao.name, "rong": w, "cao": h, "ty_le_truoc": round(float((m_truoc > 0).mean()), 3),
          "ty_le_giua_truoc": round(float((m_giua_truoc > 0).mean()), 3), "mo_hinh": "/".join(MO_HINH)}
    (ra / "tach.json").write_text(json.dumps(tt, ensure_ascii=False, indent=1), encoding="utf-8")
    print("xong", json.dumps(tt, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())

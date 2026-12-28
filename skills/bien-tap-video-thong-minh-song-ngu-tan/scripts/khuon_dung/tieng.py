"""Tron tieng tu lich.json -> <du_an>/ra/tieng.wav (48 kHz stereo, -14 LUFS, dinh -2 dBTP).

Lay nguyen tron.py cua video "Tri an thuong binh" 23/12/2026:
giong doc -16 LUFS; tieng that -18 LUFS (loc tap am); tieng hien truong nho duoi loi doc;
nhac nen (trang Chung) nho duoi loi, ha sau duoi tieng that, len o mo/ket; tieng dong tu tong hop (sfx).
Tieng dong them theo canh: cot "Tieng dong" ("chime 1.9; pop 2.2; chime-thap 2.2; whoosh 0").
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

from . import bang
from .hinh import THAP, _tim_len

SFX = {"chime": ([1046.5, 1318.5, 1568.0], 0.10), "chime-thap": ([784.0, 987.8, 1174.7], 0.09)}


def lufs(path, ss=None, t=None):
    cmd = ["ffmpeg", "-v", "info"] + (["-ss", str(ss)] if ss is not None else []) + (["-t", str(t)] if t else []) + \
          ["-i", str(path), "-vn", "-af", "ebur128", "-f", "null", "-"]
    o = subprocess.run(cmd, capture_output=True, text=True, creationflags=THAP).stderr
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", o)[-1])


def doc_sfx(chu: str) -> list[tuple[str, float]]:
    """'chime 1.9; pop 2.2' -> [('chime', 1.9), ('pop', 2.2)]"""
    ra = []
    for x in bang._ds(chu):
        ten, _, giay = x.partition(" ")
        ra.append((ten.strip().lower(), float(giay.replace(",", ".") or 0)))
    return ra


def che_do_do_hoa(chu) -> str:
    """'tắt' -> khong tieng; 'chỉ laser' -> chi tieng tia laser o the mo/ket; con lai -> du tieng."""
    c = str(chu or "").strip().lower()
    if c in ("tắt", "tat", "khong", "không", "0"):
        return "tat"
    return "chi-laser" if "laser" in c else "du"


def tieng_laser(L, ra: Path) -> Path:
    sys.path.insert(0, str(_tim_len("skills") / "motion-graphics-tan" / "scripts"))
    from sfx.mix import Mix
    from sfx.synth import whoosh
    mx = Mix(L["tong"])
    for m in L["muc"]:
        if m["loai"] in ("i", "l"):
            mx.put(m["t0"] + 0.1, whoosh(1.4, 700, 5200, peak=0.85), 0.30)
    p = ra / "sfx.wav"
    mx.write(str(p))
    return p


def tieng_dong(L, ra: Path) -> Path:
    sys.path.insert(0, str(_tim_len("skills") / "motion-graphics-tan" / "scripts"))
    from sfx.mix import Mix
    from sfx.synth import chime, pop, whoosh
    mx = Mix(L["tong"])
    for m in L["muc"]:
        t0 = m["t0"]
        if m["loai"] == "h":
            mx.put(max(0, t0 - 0.12), whoosh(0.3, 600, 3200, peak=0.5), 0.22)
        if m["loai"] == "v" and "khoa" in m:
            mx.put(t0 + 0.4, whoosh(0.25, 900, 2600, peak=0.35), 0.07); mx.put(t0 + 0.62, pop(880, 440), 0.12)
        if m["loai"] == "t":
            mx.put(t0, whoosh(0.4, 400, 1800, peak=0.4), 0.12)
        for ten, a in doc_sfx(m.get("sfx", "")):
            if ten in SFX:
                mx.put(t0 + a, chime(SFX[ten][0], dur=1.2, tau=0.5), SFX[ten][1])
            elif ten == "pop":
                mx.put(t0 + a + .1, pop(660 + a * 60, 440), 0.10)
            elif ten == "whoosh":
                mx.put(t0 + a, whoosh(0.4, 400, 1800, peak=0.4), 0.12)
    p = ra / "sfx.wav"
    mx.write(str(p))
    return p


def tron(goc: Path, xem=False) -> Path | None:
    goc = Path(goc).resolve()
    L = json.loads((goc / "lich.json").read_text(encoding="utf-8"))
    chung = L.get("chung", {})
    duong = lambda p: (Path(p).expanduser() if Path(p).expanduser().is_absolute() else goc / p)  # noqa: E731
    thu_giong = duong(chung.get("thu_muc_giong") or "media/giong")
    nhac = duong(chung["nhac"]) if chung.get("nhac") else None
    ra = goc / "ra"; ra.mkdir(exist_ok=True)
    TONG = L["tong"]
    vao, loc, k = [], [], 0

    def them(path, ss=None, t=None, f="", T=0.0):
        nonlocal k
        vao.extend((["-ss", f"{ss:.3f}"] if ss is not None else []) + (["-t", f"{t:.3f}"] if t else []) + ["-i", str(path)])
        loc.append(f'[{k}:a]aresample=48000,aformat=channel_layouts=stereo{"," + f if f else ""},adelay={int(T * 1000)}:all=1[a{k}]')
        k += 1

    clip = lambda c: bang.tim_clip(chung, goc, c)  # noqa: E731
    muc = L["muc"]
    cam = tuple(bang._ds(chung.get("clip_cam")))
    for m in muc:  # giong doc
        for g in m.get("giong", []):
            p = thu_giong / f"doan-{g['cau']:02d}.wav"
            them(p, f=f"highpass=f=70,volume={-16 - lufs(p):.2f}dB", T=m["t0"] + g["t"])
    for m in muc:  # tieng that
        if m["loai"] == "s":
            p = clip(m["clip"]); d = m["dai"]
            gain = -18 - lufs(p, m["vao"], d)
            them(p, m["vao"], d, f"highpass=f=120,lowpass=f=7500,afftdn=nr=24:nf=-40:tn=1,anlmdn=s=6:p=0.002:r=0.006,"
                 f"agate=threshold=0.015:ratio=3:attack=5:release=300,volume={gain:.2f}dB,afade=t=in:d=0.15,"
                 f"afade=t=out:st={d - 0.25:.2f}:d=0.25", m["t0"])
    for m in muc:  # tieng hien truong duoi loi doc
        if m["loai"] in ("v", "h") and m.get("canh"):
            c = m["canh"][0]
            if c[0] in ("anh", "the") or (cam and c[0].startswith(cam)): continue  # clip da dung san (con nhac/giong cu): khong lay tieng nen
            d = m["dai"]
            them(clip(c[0]), c[1], d, f"highpass=f=150,afftdn=nf=-28:tn=1,lowpass=f=8000,volume=-20dB,afade=t=in:d=0.2,"
                 f"afade=t=out:st={d - 0.3:.2f}:d=0.3", m["t0"])
    if nhac and nhac.exists():  # nhac: muc theo tung doan (dB so voi muc chuan -16)
        nl = -16 - lufs(nhac)
        pts = [(m["t0"], m["t0"] + m["dai"], {"h": -7, "l": -6, "i": -6, "s": -27}.get(m["loai"], -17)) for m in muc]
        expr = "+".join(f"between(t,{a:.2f},{b:.2f})*{10 ** (lv / 20):.4f}" for a, b, lv in pts)
        vao.extend(["-stream_loop", "-1", "-i", str(nhac)])
        loc.append(f"[{k}:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{TONG:.2f},volume={nl:.2f}dB,"
                   f"volume='{expr}':eval=frame,afade=t=in:d=0.4,afade=t=out:st={TONG - 3:.2f}:d=3[a{k}]")
        k += 1
    if xem:
        print(k, "nguon tieng (chua tinh tieng dong)" + ("" if nhac and nhac.exists() else "; KHONG co nhac nen"))
        return None
    che_do = che_do_do_hoa(chung.get("tieng_do_hoa"))
    if che_do != "tat":
        sf = tieng_laser(L, ra) if che_do == "chi-laser" else tieng_dong(L, ra)
        vao.extend(["-i", str(sf)]); loc.append(f"[{k}:a]aresample=48000,aformat=channel_layouts=stereo,highpass=f=250[a{k}]"); k += 1
    g = ";".join(loc) + ";" + "".join(f"[a{i}]" for i in range(k)) + f"amix=inputs={k}:normalize=0:duration=longest,atrim=0:{TONG:.3f}[tho]"
    tho = ra / "tieng-tho.wav"
    (ra / "tron.txt").write_text(g, encoding="utf-8")
    subprocess.run(["ffmpeg", "-v", "error", "-y", *vao, "-filter_complex_script", str(ra / "tron.txt"), "-map", "[tho]",
                    "-ar", "48000", str(tho)], check=True, creationflags=THAP)
    o = subprocess.run(["ffmpeg", "-v", "info", "-i", str(tho), "-af", "loudnorm=I=-14:TP=-2.0:LRA=11:print_format=json",
                        "-f", "null", "-"], capture_output=True, text=True, creationflags=THAP).stderr
    j = json.loads(o[o.rindex("{"):o.rindex("}") + 1])
    ln = (f"loudnorm=I=-14:TP=-2.0:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}"
          f":measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true")
    out = ra / "tieng.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(tho), "-af", ln + ",aresample=48000", "-ar", "48000", str(out)],
                   check=True, creationflags=THAP)
    return out


def ghep(goc: Path, ra_file: Path | None = None, xem=False) -> Path | None:
    """Noi ra/doan/<id>.mp4 theo lich + ra/tieng.wav -> mp4 cuoi."""
    goc = Path(goc).resolve()
    L = json.loads((goc / "lich.json").read_text(encoding="utf-8"))
    ra_file = ra_file or goc / "ra" / (L.get("chung", {}).get("file_ra") or "video.mp4")
    ds = [goc / "ra" / "doan" / f"{m['id']}.mp4" for m in L["muc"]]
    thieu = [d.name for d in ds if not d.exists()]
    if thieu:
        raise RuntimeError("Thiếu cảnh đã dựng: " + ", ".join(thieu) + " -> bấm 8. Dựng cảnh trước")
    if not (goc / "ra" / "tieng.wav").exists():
        raise RuntimeError("Chưa trộn tiếng -> bấm 9. Trộn tiếng trước")
    lst = goc / "ra" / "ds.txt"
    lst.write_text("".join(f"file '{d.as_posix()}'\n" for d in ds), encoding="utf-8")
    cmd = ["ffmpeg", "-v", "error", "-y", "-threads", "2", "-f", "concat", "-safe", "0", "-i", str(lst), "-i", str(goc / "ra" / "tieng.wav"),
           "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-movflags", "+faststart",
           "-shortest", str(ra_file)]
    if xem:
        print(" ".join(cmd)); return None
    subprocess.run(cmd, check=True, creationflags=THAP)
    return ra_file

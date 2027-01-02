"""Ban nhap re: ghep thang clip tho + giong doc -> <du_an>/ra/nhap.mp4 (640x360), chua ve the, chua dung canh.

De nguoi dung doi canh TRUOC khi dung that. Moi canh co nhan ma canh, ten clip, giay lay; the/mo/ket la o giu cho ghi chu.
Khong co: mau, logo, zoom, chu dong, nhac, lam cham muot -- canh lam cham trong ban nhap se hoi khung, ban dung that thi khong.
"""
from __future__ import annotations

import json
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from . import bang, hinh

W, H = 640, 360
VUA = f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1,format=yuv420p"


def phan_hinh(m: dict, fps: int) -> list[dict]:
    """Cac manh hinh cua canh: {clip, vao, toc, khung, dung (anh dung yen), mo (lam mo lam nen the)}. clip None = nen tron."""
    n = round(m["dai"] * fps)
    if m["loai"] == "s":
        return [dict(clip=m["clip"], vao=m["vao"], toc=1.0, khung=n)]
    if m["loai"] == "t" and m.get("nen"):
        c, vao, toc = m["nen"][:3]
        return [dict(clip=c, vao=vao, toc=toc, khung=n, mo=True)]
    if not m.get("canh"):
        return [dict(clip=None, khung=n)]
    ra = []
    for c, k in zip(m["canh"], hinh.chia_khung(m["canh"], n, fps)):
        if c[0] == "the":
            ra.append(dict(clip=c[2], vao=c[3], toc=1.0, khung=k, mo=True))
        elif c[0] == "anh":
            ra.append(dict(clip=c[1], vao=c[2], toc=1.0, khung=k, dung=True))
        else:
            ra.append(dict(clip=c[0], vao=c[1], toc=c[2], khung=k))
    return [x for x in ra if x["khung"] > 0]


def nhan(m: dict, cac: list[dict]) -> tuple[str, str]:
    """(dong nhan goc tren, chu to giua khung cho canh la the)."""
    tren = f"{m['id']} · {bang.TEN_LOAI[m['loai']]}"
    clip = ", ".join(f"{x['clip']} {x['vao']:g}s" + (f" x{x['toc']:g}" if x["toc"] != 1 else "") for x in cac if x["clip"])
    giua = ""
    if m["loai"] in ("i", "l"):
        giua = "THẺ MỞ" if m["loai"] == "i" else "THẺ KẾT"
    elif m["loai"] == "t":
        giua = "THẺ: " + str(m.get("the_3d") or Path(str(m.get("the", ""))).stem).replace("|", " ")
    return tren + (" · " + clip if clip else ""), giua


def _phong(co: int):
    p = Path("C:/Windows/Fonts/seguisb.ttf")
    return ImageFont.truetype(str(p), co) if p.exists() else ImageFont.load_default(co)


def _xuong_dong(chu: str, f, rong: int) -> list[str]:
    ra, cur = [], ""
    for w in chu.split():
        if cur and f.getlength(f"{cur} {w}") > rong:
            ra.append(cur)
            cur = w
        else:
            cur = f"{cur} {w}".strip()
    return ra + ([cur] if cur else [])


def ve_nhan(tren: str, giua: str, duoi: str, dich: Path) -> None:
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)

    def khoi(dong, f, y, mau):
        for s in dong:
            r = f.getlength(s)
            d.text(((W - r) / 2, y), s, font=f, fill=mau, stroke_width=2, stroke_fill=(0, 0, 0, 255))
            y += f.size + 5
    f = _phong(14)
    y = 6
    for s in _xuong_dong(tren, f, W - 24)[:2]:
        d.rectangle((6, y, 14 + f.getlength(s), y + 20), fill=(0, 0, 0, 170))
        d.text((10, y), s, font=f, fill=(255, 224, 90, 255))
        y += 21
    if giua:
        ds = _xuong_dong(giua, _phong(26), W - 60)[:4]
        khoi(ds, _phong(26), H / 2 - 16 * len(ds), (255, 255, 255, 255))
    ds = _xuong_dong(duoi, _phong(15), W - 40)[:3]  # cau doc cua ca canh, khong chay theo tieng
    khoi(ds, _phong(15), H - 8 - 20 * len(ds), (255, 255, 255, 255))
    im.save(dich)


def lenh_canh(cac: list[dict], duong_clip, anh_nhan: Path, dich: Path, fps: int) -> list[str]:
    vao, loc = [], []
    for i, x in enumerate(cac):
        giay = x["khung"] / fps
        if x["clip"] is None:
            vao += ["-f", "lavfi", "-t", f"{giay:.3f}", "-i", f"color=c=0x8a1c1c:s={W}x{H}:r={fps}"]
            nhip = "null"
        else:
            vao += ["-ss", f"{x['vao']:.3f}", "-t", f"{giay * x['toc'] + 0.5:.3f}", "-i", str(duong_clip(x["clip"]))]
            nhip = f"trim=end_frame=1,loop=loop=-1:size=1,setpts=N/{fps}/TB" if x.get("dung") else f"setpts=(PTS-STARTPTS)/{x['toc']}"
        loc.append(f"[{i}:v]{nhip},fps={fps},{VUA}{',boxblur=8,eq=brightness=-0.12' if x.get('mo') else ''},"
                   f"tpad=stop_mode=clone:stop_duration={giay + 1:.2f},trim=end_frame={x['khung']},setpts=PTS-STARTPTS[c{i}]")
    n = len(cac)
    loc.append("".join(f"[c{i}]" for i in range(n)) + f"concat=n={n}:v=1:a=0[v];[v][{n}:v]overlay=0:0,format=yuv420p[o]")
    return ["ffmpeg", "-v", "error", "-y", "-threads", "2", *vao, "-i", str(anh_nhan), "-filter_complex_threads", "2",
            "-filter_complex", ";".join(loc), "-map", "[o]", "-frames:v", str(sum(x["khung"] for x in cac)),
            "-r", str(fps), "-c:v", "libx264", "-preset", "ultrafast", "-crf", "26", "-threads", "2", str(dich)]


def lenh_tieng(L: dict, giong, duong_clip, dich: Path) -> list[str]:
    """Giong doc + tieng that dung cho; khong nhac, khong loc on: chi de nghe nhip."""
    vao, loc = [], []

    def them(ts, t0, loc_them=""):
        i = len(loc)
        vao.extend(ts)
        loc.append(f"[{i}:a]aresample=48000,aformat=channel_layouts=stereo{loc_them},adelay={round(t0 * 1000)}:all=1[a{i}]")
    for m in L["muc"]:
        for g in m.get("giong", []):
            them(["-i", str(giong(g["cau"]))], m["t0"] + g["t"])
        if m["loai"] == "s":
            them(["-ss", f"{m['vao']:.3f}", "-t", f"{m['dai']:.3f}", "-i", str(duong_clip(m["clip"]))], m["t0"])
    k = len(loc)
    if not k:
        return ["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-t", f"{L['tong']:.3f}", "-i", "anullsrc=r=48000:cl=stereo", str(dich)]
    loc.append("".join(f"[a{i}]" for i in range(k)) + f"amix=inputs={k}:normalize=0:duration=longest,loudnorm=I=-16:TP=-2,"
               f"aresample=48000,apad,atrim=0:{L['tong']:.3f}[o]")
    return ["ffmpeg", "-v", "error", "-y", *vao, "-filter_complex", ";".join(loc), "-map", "[o]", "-ar", "48000", str(dich)]


def _chay(cmd: list[str], ten: str) -> None:
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", creationflags=hinh.THAP)
    if r.returncode:
        raise RuntimeError(f"Bản nháp chưa làm được {ten}: {(r.stderr.strip().splitlines() or ['không rõ lỗi'])[-1]}")


def _dem_khung(p: Path) -> int:
    o = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=nb_frames",
                        "-of", "default=nw=1:nk=1", str(p)], capture_output=True, text=True).stdout.strip()
    return int(o) if o.isdigit() else 0


def lam(goc: Path, xem: bool = False) -> Path | None:
    import shutil
    goc = Path(goc).resolve()
    L = json.loads((goc / "lich.json").read_text(encoding="utf-8"))
    fps, chung = L.get("fps", 25), L.get("chung", {})
    dich = goc / "ra" / "nhap.mp4"
    if xem:
        print(f"Sẽ ghép nháp {len(L['muc'])} cảnh, {L['tong']:.0f} giây -> {dich} (chạy thử: chưa ghi gì)")
        return None

    def clip(c):
        p = bang.tim_clip(chung, goc, c)
        if not p:
            raise FileNotFoundError(f"Không thấy clip {c} trong thư mục clip")
        return p
    tam = goc / "ra" / "nhap-tam"  # thu muc rieng cua ban nhap: xoa sau khi xong
    tam.mkdir(parents=True, exist_ok=True)
    try:
        ds = []
        for i, m in enumerate(L["muc"]):
            cac = phan_hinh(m, fps)
            tren, giua = nhan(m, cac)
            duoi = " ".join(str(L["pd"].get(str(n), "")) for n in m.get("cau", []))
            ve_nhan(tren, giua, duoi, tam / f"{i:03d}.png")
            _chay(lenh_canh(cac, clip, tam / f"{i:03d}.png", tam / f"{i:03d}.mp4", fps), f"cảnh {m['id']}")
            can, co = sum(x["khung"] for x in cac), _dem_khung(tam / f"{i:03d}.mp4")
            if co != can:  # hut khung la hinh lech tieng tu day tro di
                raise RuntimeError(f"Bản nháp chưa làm được cảnh {m['id']}: chỉ có {co}/{can} khung (giây Vào vượt quá clip?)")
            ds.append(f"file '{i:03d}.mp4'")
            print(f"  nháp {m['id']} ({i + 1}/{len(L['muc'])})", flush=True)
        (tam / "ds.txt").write_text("\n".join(ds), encoding="utf-8")
        _chay(lenh_tieng(L, lambda n: bang.file_giong(goc, n, chung), clip, tam / "tieng.wav"), "phần tiếng")
        _chay(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(tam / "ds.txt"), "-i", str(tam / "tieng.wav"),
               "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart",
               str(tam / "nhap.mp4")], "bước ghép")
        try:
            (tam / "nhap.mp4").replace(dich)
        except PermissionError:
            raise RuntimeError("Bản nháp cũ đang mở trong trình xem video -> đóng lại rồi bấm Bản nháp lần nữa") from None
    finally:
        shutil.rmtree(tam, ignore_errors=True)
    return dich

"""20 kieu phu de (ASS, libass trong ffmpeg): ban tin, hop toi, karaoke, to tu dang noi, but da quang, nay tu,
tung chu, mot chu to giua khung, neon... tu file moc tung chu (JSON whisper/faster-whisper/whisperX) hoac SRT.

    python phu_de_kieu.py --ds
    python phu_de_kieu.py loi.json ra.ass --kieu karaoke-vang [--khung 9:16] [--tu-khoa "bầu cử,20/12"]
    python phu_de_kieu.py loi.srt ra.ass --kieu ban-tin-hop
    python phu_de_kieu.py loi.json ra.ass --kieu to-tu-vang --video vao.mp4 --ra-video ra.mp4 [--xem]
    python phu_de_kieu.py --bang bang.jpg [--khung 9:16]                 # bang xem thu ca 20 kieu (chup khung, khong render video)
    python phu_de_kieu.py vao.mp4 ra.ass --kieu karaoke-vang --ra-video ra.mp4 [--kich-ban loi.txt]
        # MOT LENH: video -> faster-whisper nghe moc tung chu (ghi ra.loi.json) -> phu de karaoke -> dot vao video.
        # Co kich ban dung (--kich-ban) thi giu moc whisper, thay chu bang kich ban (ten rieng, so, dau dung).

Dau vao JSON: [{"start","end","text","words":[{"word","start","end"}]}] hoac {"segments": [...]}. Doan khong co "words"
(hoac SRT) thi chia gio theo do dai chu: XAP XI, chi hop kieu "cau"; muon tung chu khop giong thi lay moc bang whisper.
Chong tran dong: toi da 2 dong/khoi, so ky tu moi dong tinh theo khung va co chu. Font Windows co san (du dau Viet).
Khong ghi de file vao; dot vao video bang ffmpeg -threads 2.
"""
from __future__ import annotations

import argparse
import json
import math
import re
import subprocess
import sys
import tempfile
import unicodedata
from dataclasses import dataclass, field
from pathlib import Path

GOC = Path(__file__).resolve().parents[1] / "assets" / "phu-de-kieu"
KHUNG = {"16:9": (1920, 1080), "9:16": (1080, 1920), "1:1": (1080, 1080), "4:5": (1080, 1350)}
CANH = {"duoi": 2, "tren": 8, "giua": 5, "duoi-trai": 1}
RONG_CHU = 0.45        # be ngang 1 ky tu / co chu: do that Segoe UI Black tieng Viet ~0,37, de du an toan
TOI_DA_DONG = 42       # chuan phu de truyen hinh: khong qua ~42 ky tu moi dong
NGAT_LANG = 0.7        # lang lau hon (giay) thi sang khoi moi
GIU_TOI_THIEU = 0.8    # khoi "cau" hien it nhat (giay) neu khong cham khoi sau


def doc_kieu() -> dict[str, dict]:
    d = json.loads((GOC / "kieu.json").read_text(encoding="utf-8"))
    return {k: v for k, v in d.items() if not k.startswith("_")}


KIEU = doc_kieu()


@dataclass
class Tu:
    chu: str
    bd: float
    kt: float
    het_cau: bool = False       # tu cuoi cua mot doan/cau: khoi phai ngat sau tu nay


@dataclass
class Khoi:
    tu: list[Tu]
    dong: list[list[int]] = field(default_factory=list)   # chi so tu tren tung dong
    bd: float = 0.0
    kt: float = 0.0


# ---------- doc dau vao ----------

def nfc(s: str) -> str:
    return unicodedata.normalize("NFC", s).strip()


def chia_theo_do_dai(chu: list[str], bd: float, kt: float) -> list[Tu]:
    """Doan khong co moc tung chu: chia thoi gian theo so ky tu (xap xi)."""
    tong = sum(len(c) + 1 for c in chu) or 1
    ra, t = [], bd
    for c in chu:
        d = (kt - bd) * (len(c) + 1) / tong
        ra.append(Tu(c, t, t + d))
        t += d
    return ra


def tu_doan(doan: list[dict]) -> tuple[list[Tu], bool]:
    """Danh sach tu tu cac doan whisper. Tra (tu, xap_xi)."""
    ra: list[Tu] = []
    xap_xi = False
    for d in doan:
        ws = [w for w in d.get("words") or [] if nfc(w.get("word", ""))]
        if ws:
            tam = [Tu(nfc(w["word"]), w.get("start"), w.get("end")) for w in ws]
            # whisperX: so/ky hieu co the thieu moc -> noi suy tu hai ben
            for i, w in enumerate(tam):
                if w.bd is None:
                    w.bd = tam[i - 1].kt if i else float(d["start"])
                if w.kt is None:
                    w.kt = next((x.bd for x in tam[i + 1:] if x.bd is not None), float(d["end"]))
        else:
            tam = chia_theo_do_dai(nfc(d.get("text", "")).split(), float(d["start"]), float(d["end"]))
            xap_xi = True
        tach: list[Tu] = []
        for w in tam:        # mot "word" whisper co the dinh 2 chu ("Bình Thủy"): tach ra, chia gio
            phan = w.chu.split()
            tach += [w] if len(phan) == 1 else chia_theo_do_dai(phan, float(w.bd), float(w.kt))
        if tach:
            tach[-1].het_cau = True
        ra += tach
    for w in ra:
        w.bd, w.kt = float(w.bd), max(float(w.kt), float(w.bd) + 0.01)
    return ra, xap_xi


def doc_srt(txt: str) -> list[dict]:
    doan = []
    for khoi in re.split(r"\r?\n\s*\r?\n", txt.strip()):
        dong = [x for x in khoi.splitlines() if x.strip()]
        i = next((k for k, x in enumerate(dong) if "-->" in x), None)
        if i is None:
            continue
        a, b = [s.strip() for s in dong[i].split("-->")]
        doan.append({"start": giay(a), "end": giay(b.split()[0]), "text": " ".join(dong[i + 1:])})
    return doan


def giay(s: str) -> float:
    h, m, rest = s.replace(",", ".").split(":")
    return int(h) * 3600 + int(m) * 60 + float(rest)


DUOI_NGHE = {".mp4", ".mov", ".mkv", ".webm", ".m4v", ".wav", ".mp3", ".m4a", ".aac", ".flac"}


def nghe(media: Path, mo_hinh: str = "small") -> list[dict]:
    """Video/âm thanh → [{"start","end","text","words":[{"word","start","end"}]}] bằng faster-whisper (chạy trên máy).

    Mặc định `small` (~460 MB, trong cache Hugging Face): thử 8 s MC, `base` sai 4 chỗ, `small` chỉ sai 1 dấu tên riêng.
    Chữ sai thì sửa bằng --kich-ban."""
    from faster_whisper import WhisperModel
    with tempfile.TemporaryDirectory() as td:
        wav = Path(td) / "a.wav"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(media), "-vn", "-ac", "1", "-ar", "16000", str(wav)],
                       check=True)
        m = WhisperModel(mo_hinh, device="cpu", compute_type="int8", cpu_threads=2)   # máy hay nóng: 2 luồng
        seg, _ = m.transcribe(str(wav), language="vi", beam_size=3, word_timestamps=True, vad_filter=True,
                              condition_on_previous_text=False)
        ra = []
        for s in seg:
            ws = [{"word": w.word.strip(), "start": round(w.start, 3), "end": round(w.end, 3)}
                  for w in (s.words or []) if w.word.strip()]
            if ws:
                ra.append({"start": round(s.start, 3), "end": round(s.end, 3), "text": s.text.strip(), "words": ws})
    return ra


def sua_theo_kich_ban(doan: list[dict], kich_ban: str) -> tuple[list[dict], float]:
    """Giữ MỐC whisper, thay CHỮ bằng kịch bản đúng (tên riêng, số, dấu). Trả (đoạn mới theo câu, tỉ lệ chữ khớp)."""
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from moc_tung_chu import canh_chu, ti_le_khop
    nghe_ = [(w["word"], float(w["start"])) for d in doan for w in d.get("words") or []]
    if not nghe_:
        raise SystemExit("whisper không nghe được chữ nào: không canh được kịch bản")
    het = max(float(w["end"]) for d in doan for w in d.get("words") or [])
    cau = [c.split() for c in re.split(r"(?<=[.!?…])\s+|\n+", nfc(kich_ban)) if c.strip()]
    chu = [w for c in cau for w in c]
    bd = canh_chu(chu, nghe_, nghe_[0][1], het)
    kt = [bd[i + 1] if i + 1 < len(bd) else het for i in range(len(bd))]
    ra, i = [], 0
    for c in cau:
        ws = [{"word": w, "start": bd[i + k], "end": max(kt[i + k], bd[i + k] + 0.05)} for k, w in enumerate(c)]
        ra.append({"start": ws[0]["start"], "end": ws[-1]["end"], "text": " ".join(c), "words": ws})
        i += len(c)
    return ra, ti_le_khop(chu, [w for w, _ in nghe_])


def doc_vao(p: Path) -> tuple[list[Tu], bool]:
    txt = p.read_text(encoding="utf-8-sig")
    if p.suffix.lower() == ".srt":
        return tu_doan(doc_srt(txt))
    d = json.loads(txt)
    return tu_doan(d["segments"] if isinstance(d, dict) else d)


# ---------- chia khoi, chia dong ----------

def ti_le(w: int, h: int) -> float:
    """He so co chu theo canh ngan 1080; khung doc (9:16, 4:5) to them 30% vi xem tren dien thoai."""
    return min(w, h) / 1080 * (1.3 if h > w * 1.2 else 1.0)


def so_ky_tu_dong(k: dict, w: int, h: int) -> int:
    co = k["co"] * ti_le(w, h)
    return max(8, min(TOI_DA_DONG, math.floor(w * 0.88 / (RONG_CHU * co))))


def chia_dong(chu: list[str], toi_da: int) -> list[list[int]] | None:
    """1 dong neu vua; khong thi 2 dong can nhat (moi dong <= toi_da). None neu khong vua."""
    dai = lambda a, b: sum(len(c) for c in chu[a:b]) + max(0, b - a - 1)   # noqa: E731
    n = len(chu)
    if dai(0, n) <= toi_da:
        return [list(range(n))]
    tot = None
    for c in range(1, n):
        if dai(0, c) <= toi_da and dai(c, n) <= toi_da:
            lech = abs(dai(0, c) - dai(c, n)) + (0 if dai(0, c) <= dai(c, n) + 6 else 3)   # dong tren hoi ngan dep hon
            if tot is None or lech < tot[0]:
                tot = (lech, c)
    return None if tot is None else [list(range(tot[1])), list(range(tot[1], n))]


def chia_deu(cau: list[Tu], toi_da: int) -> list[list[Tu]]:
    """Chia mot cau thanh it khoi nhat (moi khoi vua 2 dong), cac khoi dai gan bang nhau: khong de 1 chu mo coi."""
    n = len(cau)
    vua = [[chia_dong([x.chu for x in cau[a:b]], toi_da) is not None for b in range(n + 1)] for a in range(n + 1)]
    dai = lambda a, b: sum(len(x.chu) + 1 for x in cau[a:b])   # noqa: E731
    for k in range(1, n + 1):
        # tot[j][i]: (dai khoi lon nhat nho nhat, diem cat) khi chia i chu dau thanh j khoi
        tot: list[dict[int, tuple[int, int]]] = [{0: (0, 0)}] + [{} for _ in range(k)]
        for j in range(1, k + 1):
            for i in range(1, n + 1):
                for a in range(i):
                    if a in tot[j - 1] and vua[a][i]:
                        v = max(tot[j - 1][a][0], dai(a, i))
                        if i not in tot[j] or v < tot[j][i][0]:
                            tot[j][i] = (v, a)
        if n in tot[k]:
            cat, i = [], n
            for j in range(k, 0, -1):
                a = tot[j][i][1]
                cat.append(cau[a:i])
                i = a
            return cat[::-1]
    return [[x] for x in cau]          # chu dai qua mot dong: moi chu mot khoi


def chia_khoi(tu: list[Tu], k: dict, w: int, h: int) -> list[Khoi]:
    toi_da = so_ky_tu_dong(k, w, h)
    if k["che_do"] == "mot-tu":
        return [Khoi([x], [[0]], x.bd, x.kt) for x in tu]
    cau: list[list[Tu]] = []            # ngat theo cuoi cau / lang dai
    for x in tu:
        if not cau or cau[-1][-1].het_cau or x.bd - cau[-1][-1].kt > NGAT_LANG:
            cau.append([])
        cau[-1].append(x)
    ds = [Khoi(nhom) for c in cau for nhom in chia_deu(c, toi_da)]
    for i, kh in enumerate(ds):
        kh.dong = chia_dong([c.chu for c in kh.tu], toi_da) or [list(range(len(kh.tu)))]   # 1 chu dai qua: de nguyen
        kh.bd = kh.tu[0].bd
        sau = ds[i + 1].tu[0].bd if i + 1 < len(ds) else math.inf
        kt = kh.tu[-1].kt
        if sau - kt < 0.5:                 # gan khoi sau: noi lien, khong nhay chop
            kt = sau
        kh.kt = min(max(kt, kh.bd + GIU_TOI_THIEU), sau)
    return ds


# ---------- viet ASS ----------

def mau(hex_: str, mo: float = 0.0) -> str:
    """#RRGGBB -> &HAABBGGRR (mo 0 = dac, 1 = trong suot)."""
    r, g, b = hex_[1:3], hex_[3:5], hex_[5:7]
    return f"&H{round(mo * 255):02X}{b}{g}{r}".upper()


def tg(t: float) -> str:
    cs = round(t * 100)
    return f"{cs // 360000}:{cs // 6000 % 60:02d}:{cs // 100 % 60:02d}.{cs % 100:02d}"


def thoat(s: str) -> str:
    return s.replace("\\", "/").replace("{", "(").replace("}", ")")


def bo_dau_cau(s: str) -> str:
    return re.sub(r"[^\w/%-]", "", nfc(s).lower())


def dong_style(ten: str, k: dict, w: int, h: int) -> str:
    s = ti_le(w, h)
    hop = "hop" in k
    karaoke = k["che_do"] == "karaoke"
    chinh = mau(k["sang"]) if karaoke else mau(k["chu"])
    phu = mau(k["chu"])
    vien = mau(k["hop"], k.get("hop_mo", 0)) if hop else mau(k.get("vien", "#000000"))
    nen = mau(k.get("mau_bong", "#000000"), 0.35)
    can = CANH[k.get("vi_tri", "duoi")]
    doc = h > w * 1.2       # khung doc: day phu de len khoi vung nut bam TikTok/Reels/Shorts
    mv = round(h * (0.42 if can == 5 else 0.22 if doc and can in (1, 2) else 0.075))
    ml = round(w * 0.06)
    return (f"Style: {ten},{k['font']},{round(k['co'] * s)},{chinh},{phu},{vien},{nen},{-1 if k.get('dam') else 0},0,0,0,"
            f"100,100,0,0,{3 if hop else 1},{round(k.get('day_vien', 3) * s, 1)},{round(k.get('bong', 0) * s, 1)},"
            f"{can},{ml},{ml},{mv},1")


def mo_dau(k: dict) -> str:
    t = ""
    if k.get("vao") == "mo":
        t += r"\fad(150,150)"
    if k.get("vao") == "bung":
        t += r"\fscx80\fscy80\t(0,160,\fscx100\fscy100)"
    if k.get("mo_bong"):
        t += rf"\blur{k['mo_bong']}"
    return "{" + t + "}" if t else ""


def la_tu_khoa(chu: str, tu_khoa: set[str]) -> bool:
    return bool(tu_khoa) and bo_dau_cau(chu) in tu_khoa


def van_ban(kh: Khoi, k: dict, s: float, tu_khoa: set[str], hien: int | None = None, an_tu: int | None = None,
            karaoke: bool = False) -> str:
    """Chu cua khoi; `hien` = chi so tu dang noi (to len); `an_tu` = tu nay tro di trong suot (giu bo cuc)."""
    goc_c, vien_c, day = mau(k["chu"]), mau(k.get("vien", "#000000")), round(k.get("day_vien", 3) * s, 1)
    phan = []
    for d, idx in enumerate(kh.dong):
        tung = []
        for i in idx:
            w = kh.tu[i]
            chu = thoat(w.chu)
            kw = la_tu_khoa(w.chu, tu_khoa)
            if karaoke:
                cs = round((kh.tu[i + 1].bd if i + 1 < len(kh.tu) else kh.kt) * 100) - round(w.bd * 100)
                mau_kw = rf"\1c{mau(k['nhan'])}\2c{mau(k['nhan'])}" if kw else ""
                hoan = rf"{{\1c{mau(k['sang'])}\2c{goc_c}}}" if kw else ""
                tung.append(rf"{{\kf{max(cs, 1)}{mau_kw}}}{chu}{hoan}")
                continue
            if an_tu is not None and i == an_tu:
                tung.append(r"{\alpha&HFF&}" + chu)
                continue
            if hien == i:
                tag = rf"\1c{mau(k['sang'])}" if "sang" in k else ""
                if "nen_tu" in k:
                    tag += rf"\3c{mau(k['nen_tu'])}\bord{round(k.get('day_vien', 3) * s * 2.6, 1)}\shad0"
                if k.get("nay"):
                    tag += r"\fscx125\fscy125\t(0,120,\fscx100\fscy100)"
                elif k.get("phong"):
                    tag += rf"\fscx{k['phong']}\fscy{k['phong']}"
                if kw and "nen_tu" not in k:
                    tag += rf"\1c{mau(k['nhan'])}"
                tung.append("{" + tag + "}" + chu + rf"{{\1c{goc_c}\3c{vien_c}\bord{day}\fscx100\fscy100}}")
            elif kw:
                tung.append(rf"{{\1c{mau(k['nhan'])}}}{chu}{{\1c{goc_c}}}")
            else:
                tung.append(chu)
        phan.append(" ".join(tung))
    return r"\N".join(phan)


def tao_ass(tu: list[Tu], ten: str, w: int, h: int, tu_khoa: set[str] | None = None) -> tuple[str, list[Khoi]]:
    k = KIEU[ten]
    s = ti_le(w, h)
    tk = {bo_dau_cau(x) for x in (tu_khoa or set()) if bo_dau_cau(x)}
    ds = chia_khoi(tu, k, w, h)
    ev: list[str] = []

    def them(lop: int, a: float, b: float, txt: str) -> None:
        if round(b * 100) > round(a * 100):
            ev.append(f"Dialogue: {lop},{tg(a)},{tg(b)},{ten},,0,0,0,,{txt}")

    for kh in ds:
        cd = k["che_do"]
        dau = mo_dau(k)
        if "quang" in k:   # lop quang neon phia sau, ca khoi
            qt = rf"{{\1a&HFF&\3c{mau(k['quang'])}\bord{round(k['day_vien'] * s * 3, 1)}\blur8\shad0}}"
            them(0, kh.bd, kh.kt, qt + r"\N".join(" ".join(thoat(kh.tu[i].chu) for i in d) for d in kh.dong))
        if cd == "cau":
            them(1, kh.bd, kh.kt, dau + van_ban(kh, k, s, tk))
        elif cd == "karaoke":
            them(1, kh.bd, kh.kt, dau + van_ban(kh, k, s, tk, karaoke=True))
        else:
            for i, w_ in enumerate(kh.tu):
                b = kh.tu[i + 1].bd if i + 1 < len(kh.tu) else kh.kt
                if cd in ("to-tu", "mot-tu"):
                    them(1, w_.bd, b, dau + van_ban(kh, k, s, tk, hien=i))
                elif cd == "tung-tu":
                    # tu chua noi: trong suot (\alpha&HFF& keo den het khoi) nen bo cuc dong khong nhay
                    an = i + 1 if i + 1 < len(kh.tu) else None
                    them(1, w_.bd, b, dau + van_ban(kh, k, s, tk, an_tu=an))
    head = "\n".join([
        "[Script Info]", "; Tao boi phu_de_kieu.py (ATT NEWS)", "ScriptType: v4.00+", f"PlayResX: {w}", f"PlayResY: {h}",
        "WrapStyle: 2", "ScaledBorderAndShadow: yes", "YCbCr Matrix: TV.709", "",
        "[V4+ Styles]",
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, "
        "Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, "
        "MarginV, Encoding",
        dong_style(ten, k, w, h), "",
        "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"])
    return head + "\n" + "\n".join(ev) + "\n", ds


# ---------- dot vao video, bang xem thu ----------

def duong_ffmpeg(p: Path) -> str:
    return p.resolve().as_posix().replace(":", "\\:").replace("'", "\\'")


def lenh_dot(video: Path, ass: Path, ra: Path) -> list[str]:
    return ["ffmpeg", "-v", "error", "-y", "-threads", "2", "-i", str(video), "-vf", f"subtitles='{duong_ffmpeg(ass)}'",
            "-c:v", "libx264", "-preset", "faster", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "copy",
            "-movflags", "+faststart", str(ra)]


MAU_LOI = [  # loi mau tu viet (khong lay cua ai), co moc gia lap 0,32 s/chu
    "Sáng nay, người dân ấp Bình Thủy nô nức đi bầu cử",
    "Hơn chín mươi tám phần trăm cử tri đã bỏ phiếu",
]


def tu_mau() -> list[Tu]:
    ra, t = [], 0.3
    for cau in MAU_LOI:
        ws = cau.split()
        for j, c in enumerate(ws):
            ra.append(Tu(c, t, t + 0.28, het_cau=j == len(ws) - 1))
            t += 0.32
        t += 0.5
    return ra


def chup(ass: Path, w: int, h: int, t: float, ra: Path) -> None:
    nen = (f"gradients=s={w}x{h}:c0=0x2E5E8C:c1=0xC9A36B:x0=0:y0=0:x1={w}:y1={h}:n=2:seed=7:speed=0:d=8,format=yuv420p")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", nen, "-vf", f"subtitles='{duong_ffmpeg(ass)}'",
                    "-ss", f"{t:.2f}", "-frames:v", "1", str(ra)], check=True)


def bang(out: Path, khung: str) -> None:
    from PIL import Image, ImageDraw, ImageFont
    w, h = KHUNG[khung]
    tu = tu_mau()
    t = tu[6].bd + 0.12     # giua chu "ấp": thay ro tu dang noi / karaoke dang to
    nho = (640, round(640 * h / w)) if w >= h else (360, round(360 * h / w))
    o = []
    with tempfile.TemporaryDirectory() as td:
        for ten in KIEU:
            ass = Path(td) / f"{ten}.ass"
            ass.write_text(tao_ass(tu, ten, w, h, {"bầu", "cử"})[0], encoding="utf-8")
            png = Path(td) / f"{ten}.png"
            chup(ass, w, h, t, png)
            o.append((ten, Image.open(png).convert("RGB").resize(nho, Image.LANCZOS)))
    cot = 4 if w >= h else 5
    hang = -(-len(o) // cot)
    tam = Image.new("RGB", (cot * (nho[0] + 10) + 10, hang * (nho[1] + 36) + 10), (24, 24, 24))
    d = ImageDraw.Draw(tam)
    try:
        f = ImageFont.truetype("arial.ttf", 20)
    except OSError:
        f = ImageFont.load_default()
    for i, (ten, im) in enumerate(o):
        x, y = 10 + (i % cot) * (nho[0] + 10), 10 + (i // cot) * (nho[1] + 36)
        tam.paste(im, (x, y))
        d.text((x + 4, y + nho[1] + 6), ten, fill=(255, 255, 255), font=f)
    out.parent.mkdir(parents=True, exist_ok=True)
    tam.save(out, quality=88)
    print(f"-> {out} ({len(o)} kieu, khung {khung})")


def main(argv: list[str] | None = None) -> int:
    for st in (sys.stdout, sys.stderr):
        try:
            st.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("vao", nargs="?", type=Path)
    ap.add_argument("ra", nargs="?", type=Path)
    ap.add_argument("--kieu", default="ban-tin", choices=list(KIEU))
    ap.add_argument("--khung", default="16:9", choices=list(KHUNG))
    ap.add_argument("--tu-khoa", default="", help="cac tu nhan manh, cach nhau dau phay")
    ap.add_argument("--video", type=Path)
    ap.add_argument("--ra-video", type=Path)
    ap.add_argument("--kich-ban", type=Path, help="(vao la video) file .txt loi dung: giu moc whisper, thay chu")
    ap.add_argument("--mo-hinh", default="small", help="(vao la video) mo hinh faster-whisper: small (mac dinh) | base (nhanh, sai nhieu)")
    ap.add_argument("--xem", action="store_true", help="chi in, khong ghi file")
    ap.add_argument("--ds", action="store_true")
    ap.add_argument("--bang", type=Path)
    a = ap.parse_args(argv)
    if a.ds:
        for k, v in KIEU.items():
            print(f"{k:14} {v['che_do']:8} {v['n']}")
        return 0
    if a.bang:
        bang(a.bang, a.khung)
        return 0
    if not (a.vao and a.ra):
        ap.error("can vao (.json/.srt hoac video/am thanh) va ra (.ass), hoac --ds / --bang")
    if not a.vao.exists():
        ap.error(f"khong thay {a.vao}")
    if a.ra.resolve() == a.vao.resolve():
        ap.error("khong ghi de file vao")
    la_media = a.vao.suffix.lower() in DUOI_NGHE
    if la_media and a.ra_video and not a.video:
        a.video = a.vao                  # video vao vua la nguon loi vua la video de dot phu de
    if a.video and not a.ra_video:
        ap.error("--video can --ra-video")
    if a.ra_video and a.video and a.ra_video.resolve() == a.video.resolve():
        ap.error("khong ghi de video vao")
    if a.kich_ban and not la_media:
        ap.error("--kich-ban chi dung khi vao la video/am thanh")
    if la_media:
        print(f"nghe {a.vao.name} bang faster-whisper ({a.mo_hinh}, CPU 2 luong)...", flush=True)
        doan = nghe(a.vao, a.mo_hinh)
        if a.kich_ban:
            doan, khop = sua_theo_kich_ban(doan, a.kich_ban.read_text(encoding="utf-8-sig"))
            print(f"kich ban: khop {khop:.0%} chu voi loi nghe duoc"
                  + ("" if khop >= 0.6 else "  <-- IT KHOP: kiem kich ban dung video chua, moc phan lon la noi suy"))
        loi = a.ra.with_suffix(".loi.json")
        if not a.xem:
            loi.write_text(json.dumps(doan, ensure_ascii=False, indent=1), encoding="utf-8")
            print(f"-> {loi} (moc tung chu, dung lai khong can nghe lai)")
        tu, xap_xi = tu_doan(doan)
    else:
        tu, xap_xi = doc_vao(a.vao)
    if not tu:
        ap.error("file vao khong co chu nao")
    if xap_xi and KIEU[a.kieu]["che_do"] != "cau":
        print("CANH BAO: khong co moc tung chu (SRT hoac thieu 'words'): gio tung chu chi xap xi. "
              "Lay moc bang whisper, hoac dung kieu che_do 'cau'.", file=sys.stderr)
    w, h = KHUNG[a.khung]
    txt, ds = tao_ass(tu, a.kieu, w, h, {x.strip() for x in a.tu_khoa.split(",")})
    print(f"{len(tu)} chu, {len(ds)} khoi, kieu {a.kieu}, khung {a.khung} ({w}x{h})")
    if a.xem:
        if a.video:
            print(subprocess.list2cmdline(lenh_dot(a.video, a.ra, a.ra_video)))
        return 0
    a.ra.write_text(txt, encoding="utf-8")
    print(f"-> {a.ra}")
    if a.video:
        subprocess.run(lenh_dot(a.video, a.ra, a.ra_video), check=True)
        print(f"-> {a.ra_video}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

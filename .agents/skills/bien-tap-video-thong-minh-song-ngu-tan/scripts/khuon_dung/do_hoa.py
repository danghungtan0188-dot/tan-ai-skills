"""Ve do hoa can san truoc khi dung: chu khoa (3 lop PNG trong suot), banner ten (banner_dai.py), bo chu CapCut (bo_chu.py).

Lay tu dh/dohoa.py cua video "Tri an thuong binh" 23/12/2026. Chu khoa chup bang Playwright (Chrome cua may, khong GPU),
cat sat, ghi toa do vao <do_hoa>/lop/lop.json. The viet rieng: <du_an>/the_rieng.py co ham lop() -> {ten: html}.
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

from . import doi
from .hinh import DuAn, _tim_len, tep_banner, tep_bo_chu

FONT_CHUNG = _tim_len("skills") / "motion-graphics-tan" / "assets" / "tieu-de-preset" / "fonts" / "font-face.css"


def _url_tuyet_doi(css: str, goc: Path) -> str:
    """Doi url('...') tuong doi trong font-face thanh file:/// tuyet doi. Thu: goc/url, roi goc/<ten file>
    (font-face.css chung ghi 'assets/fonts/x.woff2' nhung file nam ngay canh). Khong thay file -> bao loi ro."""
    import re

    def doi(m):
        u = m.group(1)
        for c in (goc / u, goc / Path(u).name):
            if c.exists():
                return f"url('{c.resolve().as_uri()}')"
        raise FileNotFoundError(f"Font trỏ tới file không có: {u} (tìm trong {goc})")
    return re.sub(r"""url\(\s*['"]?(?!data:|file:|https?:)([^'")]+?)['"]?\s*\)""", doi, css)


FONT_JSON = FONT_CHUNG.parents[2] / "fonts" / "font-face.json"  # motion-graphics-tan/assets/fonts
FONT_CAN = ("Anton VN", "Oswald VN", "Pacifico VN", "Montserrat VN", "Playfair VN")  # CSS/JS ben duoi dung


def font_thieu(css: str) -> list[str]:
    return [f for f in FONT_CAN if f"'{f}'" not in css]


def _font_css(da: DuAn) -> str:
    """font-face cua du an (<do_hoa>/font-face.css) neu co; khong thi bo font chung cua tieu-de-preset
    + Montserrat VN (bo chung thieu). Thieu ho font nao -> bao loi, khong de chu len font khac."""
    p = da.DH / "font-face.css"
    if p.exists():
        css = _url_tuyet_doi(p.read_text(encoding="utf-8"), p.parent)
    else:
        css = _url_tuyet_doi(FONT_CHUNG.read_text(encoding="utf-8"), FONT_CHUNG.parent)
    if "'Montserrat VN'" not in css:
        them = json.loads(FONT_JSON.read_text(encoding="utf-8"))["Montserrat VN"]
        css += "\n" + _url_tuyet_doi("\n".join(them), FONT_JSON.parent)
    thieu = font_thieu(css)
    if thieu:
        raise RuntimeError(f"{p.name} thiếu font: {', '.join(thieu)} (chữ khóa sẽ sai dấu tiếng Việt)")
    return css


CSS = r'''
*{margin:0;padding:0;box-sizing:border-box}html,body{width:1920px;height:1080px;overflow:hidden;background:transparent}
#root{position:relative;width:1920px;height:1080px}
.an{visibility:hidden}
.duoi{position:absolute;left:0;right:0;bottom:118px;display:flex;justify-content:center}
.khoi{position:relative;display:flex;flex-direction:column;align-items:center}
.tay{position:relative;z-index:3;white-space:nowrap;line-height:1.15;color:#fff;align-self:flex-start;margin:0 0 -.24em 34px;transform:rotate(-4deg);
 font-family:'Pacifico VN';font-size:74px;
 text-shadow:0 4px 0 #5a0008,2px 2px 0 #5a0008,-2px 2px 0 #5a0008,2px -2px 0 #5a0008,-2px -2px 0 #5a0008,0 0 14px rgba(40,0,0,.85),0 0 30px rgba(40,0,0,.6)}
.vien{font-family:'Oswald VN';font-weight:700;font-size:44px;line-height:1.25;letter-spacing:.05em;padding:.14em .9em .18em;border-radius:99px;white-space:nowrap;
 background:linear-gradient(180deg,#FFE58A,#FFC21A);color:#7a0610;border:4px solid #fff;margin-top:4px;box-shadow:0 10px 22px rgba(40,0,0,.45)}
.pd{position:absolute;left:0;right:0;bottom:34px;display:flex;justify-content:center}
.pd span{font-family:'Montserrat VN';font-weight:600;font-size:33px;line-height:1.3;color:#fff;padding:.22em .9em .26em;border-radius:12px;
 background:rgba(12,4,4,.62);text-shadow:0 2px 3px rgba(0,0,0,.8);max-width:1640px;text-align:center}
.giua{position:absolute;left:0;right:0;display:flex;flex-direction:column;align-items:center}
.nhan{font-family:'Montserrat VN';font-weight:800;font-size:34px;letter-spacing:.22em;color:#FFD571;text-shadow:0 2px 8px rgba(0,0,0,.7)}
.gach{width:120px;height:5px;border-radius:3px;background:linear-gradient(90deg,#FFE58A,#E9A400);box-shadow:0 0 12px rgba(255,200,60,.6)}
.phu{font-family:'Montserrat VN';font-weight:600;font-size:36px;color:#fff;text-shadow:0 2px 8px rgba(0,0,0,.8);white-space:nowrap}
.hop{font-family:'Montserrat VN';font-weight:700;font-size:34px;color:#fff;padding:.5em 1.1em;border-radius:18px;white-space:nowrap;
 background:linear-gradient(180deg,rgba(150,10,20,.92),rgba(95,0,8,.92));border:3px solid #FFD571;box-shadow:0 12px 26px rgba(0,0,0,.5)}
.hop b{color:#FFE58A;font-weight:800}
.trich{font-family:'Playfair VN';font-style:italic;font-weight:600;font-size:56px;line-height:1.3;color:#fff;text-align:center;text-shadow:0 3px 12px rgba(0,0,0,.85);white-space:nowrap}
.trich em{color:#FFD571;font-style:italic}
.ngoac{font-family:'Playfair VN';font-weight:900;font-size:220px;line-height:.6;color:#E9A400;opacity:.9}
'''

JS = r'''
const BONG="drop-shadow(0 14px 20px rgba(0,0,0,.55))";
const KIEU={dov:{f:"Anton VN",to:["#ff8f7e","#f0202a","#b5000f","#7a0008"],v:"#2b0004",nv:14,ngoai:"#FFD54A",loc:`drop-shadow(0 10px 0 #3d0006) ${BONG}`},
 vang:{f:"Anton VN",to:["#fffbe0","#ffe066","#ffb300","#c46a00"],v:"#3b1d00",nv:12,ngoai:"#7a0610",loc:`drop-shadow(0 9px 0 #2b1500) ${BONG}`},
 vangk:{f:"Anton VN",to:["#fffbe0","#ffe066","#ffb300","#c46a00"],v:"#3b1d00",nv:14,ngoai:"",loc:`drop-shadow(0 10px 0 #2b1500) ${BONG}`},
 trang:{f:"Anton VN",to:["#ffffff","#ffffff","#f1e6d8","#d9c6ad"],v:"#5a0008",nv:12,ngoai:"",loc:`drop-shadow(0 8px 0 #3d0006) ${BONG}`}};
const NS="http://www.w3.org/2000/svg";let soG=0;
function chu(el){const K=KIEU[el.dataset.k],co=+el.dataset.co,S=document.createElementNS(NS,"svg"),mk=(g,a,c=S)=>{const e=document.createElementNS(NS,g);for(const k in a)e.setAttribute(k,a[k]);c.appendChild(e);return e};
 const noi=el.textContent;el.textContent="";el.appendChild(S);const id="g"+(soG++),df=mk("defs",{}),g=mk("linearGradient",{id,x1:0,y1:0,x2:0,y2:1},df);K.to.forEach((c,i)=>mk("stop",{offset:`${i/(K.to.length-1)*100}%`,"stop-color":c},g));
 const x=mk("text",{x:"50%",y:"52%","text-anchor":"middle","dominant-baseline":"central","font-family":K.f,"font-size":co,"paint-order":"stroke fill","stroke-linejoin":"round",fill:`url(#${id})`});x.textContent=noi;
 const nv=K.nv*Math.min(1.25,Math.max(.5,co/230));S.setAttribute("height",Math.ceil(co*1.5));S.style.cssText="display:block;overflow:visible;filter:"+K.loc;
 x.setAttribute("stroke",K.v);x.setAttribute("stroke-width",nv);
 if(K.ngoai){const y=x.cloneNode(true);y.setAttribute("fill","none");y.setAttribute("stroke",K.ngoai);y.setAttribute("stroke-width",nv+11*Math.max(.6,co/210));S.insertBefore(y,x)}}
function do_(S){const x=S.querySelector("text:last-of-type"),el=S.parentNode;let co=+el.dataset.co,mx=+(el.dataset.max||1760);
 let L=x.getComputedTextLength(),w=Math.ceil(L+(co*.14+14)*2);
 if(w>mx){co=Math.floor(co*mx/w);S.querySelectorAll("text").forEach(t=>t.setAttribute("font-size",co));S.setAttribute("height",Math.ceil(co*1.5));L=x.getComputedTextLength();w=Math.ceil(L+(co*.14+14)*2)}
 S.setAttribute("width",w);S.setAttribute("viewBox",`0 0 ${w} ${S.getAttribute("height")}`)}
window.ve=async(html)=>{document.body.removeAttribute("data-xong");document.getElementById("root").innerHTML=html;
 await document.fonts.ready;await Promise.all(["400 80px 'Anton VN'","700 80px 'Oswald VN'","400 80px 'Pacifico VN'","600 80px 'Montserrat VN'","800 80px 'Montserrat VN'","italic 600 80px 'Playfair VN'","900 80px 'Playfair VN'"].map(f=>document.fonts.load(f,"ẤỬỦạ")));
 document.querySelectorAll(".chu").forEach(chu);await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)));
 document.querySelectorAll(".chu svg").forEach(do_);await new Promise(r=>requestAnimationFrame(r));return 1};
'''



def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;")


def khoa(tay, lon, vien, an, kieu="dov", co=150):
    """bo chu mep duoi: an = tap phan bi an (de chup rieng tung lop)"""
    c = lambda p: " an" if p in an else ""  # noqa: E731
    h = '<div class="duoi"><div class="khoi">'
    if tay:
        h += f'<div class="tay{c("tay")}">{esc(tay)}</div>'
    h += f'<div class="chu{c("chu")}" data-k="{kieu}" data-co="{co}">{esc(lon)}</div>'
    if vien:
        h += f'<div class="vien{c("vien")}">{esc(vien)}</div>'
    return h + "</div></div>"


def lop_can_ve(da: DuAn) -> dict:
    D = {}
    for m in da.L["muc"]:
        if m.get("khoa"):
            tay, lon, vien = m["khoa"]
            parts = [p for p, v in (("tay", tay), ("chu", lon), ("vien", vien)) if v]
            for p in parts:
                D[f"k_{m['id']}_{p}"] = khoa(tay, lon, vien, set(parts) - {p}, co=150 if m["loai"] == "v" else 170)
    if da.the_rieng is not None and hasattr(da.the_rieng, "lop"):
        D.update(da.the_rieng.lop())
    return D


def ve_lop(da: DuAn, chi: list[str] | None = None, xem=False, ve_lai=False) -> list[str]:
    tat_ca = lop_can_ve(da)
    meta_p = da.DH / "lop" / "lop.json"
    meta = json.loads(meta_p.read_text()) if meta_p.exists() else {}
    if chi:
        D = {k: v for k, v in tat_ca.items() if any(k.startswith(c) for c in chi)}
    elif not ve_lai:
        D = doi.lop_can_ve(tat_ca, da.DH / "lop")
    else:
        D = dict(tat_ca)
    if not xem and (da.DH / "lop").exists():  # lop cu chua co ma noi dung: ghi lai (coi nhu khop)
        nd = doi._doc_json(da.DH / "lop" / "noi-dung.json")
        doi.da_ve({k: h for k, h in tat_ca.items() if k not in D and k not in nd}, da.DH / "lop")
    if xem or not D:
        return list(D)
    from PIL import Image
    from playwright.sync_api import sync_playwright
    (da.DH / "lop").mkdir(parents=True, exist_ok=True)
    nen = da.DH / "lop" / "_nen.html"
    nen.write_text(f'<!doctype html><html lang="vi"><head><meta charset="utf-8"><style>{_font_css(da)}{CSS}</style></head>'
                   f'<body><div id="root"></div><script>{JS}</script></body></html>', encoding="utf-8")
    with sync_playwright() as p:
        b = p.chromium.launch(channel="chrome", args=["--disable-gpu"])
        pg = b.new_page(viewport={"width": 1920, "height": 1080})
        pg.goto(nen.as_uri())
        tmp = da.DH / "lop" / "_tam.png"
        for k, h in D.items():
            pg.evaluate("h=>window.ve(h)", h)
            pg.screenshot(path=str(tmp), omit_background=True)
            im = Image.open(tmp).convert("RGBA")
            bb = im.getchannel("A").point(lambda a: 255 if a > 3 else 0).getbbox()
            if not bb:
                print("RONG", k); continue
            x0, y0, x1, y1 = bb
            im.crop(bb).save(da.DH / "lop" / f"{k}.png")
            meta[k] = [x0, y0, x1 - x0, y1 - y0]
        b.close()
        tmp.unlink(missing_ok=True)
    meta_p.write_text(json.dumps(meta, indent=0))
    doi.da_ve(D, da.DH / "lop")
    return list(D)


def lenh_dong(da: DuAn) -> list[tuple[Path, Path, list[str]]]:
    """(file dich, file cong cu se ra, lenh) cho banner / bo chu CHUA co .mov. Cot Banner kieu co the kem tham so:
    "thuc-hien --mau do"."""
    sk = _tim_len("skills") / "motion-graphics-tan" / "scripts"
    py = [sys.executable, "-X", "utf8"]
    ra = []
    for m in da.L["muc"]:
        if m.get("banner") and m.get("ban_chu"):
            loai, *them = m["banner"].split()
            tam = tep_banner(m).parent / f"_tam-{m['id']}"
            lenh = [*py, str(sk / "banner_dai.py"), loai, "--chu", m["ban_chu"], *them, "--ra", str(tam)]
            if doi.dong_can_lam(tep_banner(m), lenh):
                ra.append((tep_banner(m), tam / f"banner-{loai}.mov", lenh))
        if m.get("the_3d"):
            kieu, _, chu = m["the_3d"].partition("|")
            dich = da.duong(m["the"])
            tam = dich.parent / f"_tam-{m['id']}"
            lenh = [*py, str(sk / "the_3d.py"), kieu.strip(), "--chu", chu, "--giay", f"{m['dai']:g}", "--ra", str(tam)]
            if doi.dong_can_lam(dich, lenh):
                ra.append((dich, tam / f"the-{kieu.strip()}.mov", lenh))
        if m.get("bochu"):
            kieu, _, chu = m["bochu"].partition("|")
            tam = tep_bo_chu(m).parent / f"_tam-{m['id']}"
            lenh = [*py, str(sk / "bo_chu.py"), kieu.strip(), *(["--chu", chu] if chu else []), "--ra", str(tam)]
            if doi.dong_can_lam(tep_bo_chu(m), lenh):
                ra.append((tep_bo_chu(m), tam / f"chu-{kieu.strip()}.mov", lenh))
    return ra


def ve_dong(da: DuAn, xem=False) -> list[Path]:
    """Chay tung lenh (mot trinh duyet mot luc), chuyen file ra dung ten."""
    xong = []
    for dich, ra_file, lenh in lenh_dong(da):
        if xem:
            print("  se chay:", " ".join(lenh[3:]), "->", dich.relative_to(da.goc) if da.goc in dich.parents else dich)
            continue
        subprocess.run(lenh, check=True)
        dich.parent.mkdir(parents=True, exist_ok=True)
        ra_file.replace(dich)
        doi.da_lam_dong(dich, lenh)
        for f in ra_file.parent.glob("*"):
            f.unlink()
        ra_file.parent.rmdir()
        xong.append(dich)
    return xong

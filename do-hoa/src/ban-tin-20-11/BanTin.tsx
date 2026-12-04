// Thân bản tin 20/11/2026: điểm tin → tin 1 (ảnh, chuyển cảnh, số liệu) → tin 2 (đồ hoạ bóng chuyền) → câu kết.
// Mọi mốc lấy từ moc.json (giây tính từ đầu cả bản tin); khung 0 của composition = moDau + intro.
import React from "react";
import {
  AbsoluteFill, Easing, Img, continueRender, delayRender, interpolate, random, spring, staticFile,
  useCurrentFrame, useVideoConfig,
} from "remotion";
import { FPS } from "../chung";

export type Cau = { id: string; doan: string; bd: number; kt: number; hien: string };
export type Moc = { moDau: number; intro: number; ketBd: number; tong: number; uoc: number; cau: Cau[] };

const kep = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const muot = Easing.bezier(0.16, 1, 0.3, 1);
const F = "'Montserrat VN', Arial, sans-serif";
const M = {
  ngoc: "#19C2C9", bien: "#0B7FB0", dam: "#07386A", vang: "#FFD84D", cam: "#FF8A3D",
  trang: "#FFFFFF", pdNen: "#0E4A22", pdVien: "#4FD27A",
};
const lr = (t: number, a: number, b: number, x = 0, y = 1, e = muot) => interpolate(t, [a, b], [x, y], { ...kep, easing: e });

// ---------- font tiếng Việt ----------
const VN = "U+0102-0103, U+0110-0111, U+0128-0129, U+0168-0169, U+01A0-01A1, U+01AF-01B0, U+0300-0301, U+0303-0304, U+0308-0309, U+0323, U+0329, U+1EA0-1EF9, U+20AB";
const LX = "U+0100-02BA, U+02BD-02C5, U+02C7-02CC, U+02CE-02D7, U+02DD-02FF, U+1D00-1DBF, U+1E00-1E9F, U+1EF2-1EFF, U+2020, U+20A0-20AB, U+20AD-20C4, U+2113, U+2C60-2C7F, U+A720-A7FF";
const LA = "U+0000-00FF, U+0131, U+0152-0153, U+02BB-02BC, U+02C6, U+02DA, U+02DC, U+2000-206F, U+20AC, U+2122, U+2191, U+2193, U+2212, U+2215, U+FEFF, U+FFFD";
const useFont = () => {
  const [h] = React.useState(() => delayRender("font"));
  React.useEffect(() => {
    const ds = [["vietnamese", VN], ["latin-ext", LX], ["latin", LA]].map(([n, r]) =>
      new FontFace("Montserrat VN", `url(${staticFile(`fonts/montserrat-vn-normal-${n}.woff2`)})`, { weight: "400 900", unicodeRange: r }));
    Promise.all(ds.map((d) => d.load().then((x) => document.fonts.add(x)))).then(() => continueRender(h)).catch(() => continueRender(h));
  }, [h]);
};

// ---------- nền tươi ----------
const NenTuoi: React.FC<{ t: number; mau?: [string, string, string] }> = ({ t, mau = [M.ngoc, M.bien, M.dam] }) => (
  <AbsoluteFill>
    <AbsoluteFill style={{ background: `radial-gradient(ellipse at ${50 + 12 * Math.sin(t * 0.3)}% ${40 + 8 * Math.cos(t * 0.25)}%, ${mau[0]} 0%, ${mau[1]} 48%, ${mau[2]} 100%)` }} />
    <AbsoluteFill style={{ background: "radial-gradient(ellipse at 88% 4%, rgba(255,214,102,0.45) 0%, rgba(255,140,90,0.12) 32%, transparent 58%)" }} />
    <svg width={1920} height={1080} style={{ position: "absolute", mixBlendMode: "screen" }}>
      {Array.from({ length: 6 }, (_, k) => {
        const x = ((random(`nx${k}`) * 1.5 + t * (0.03 + random(`nv${k}`) * 0.04)) % 1.5) * 1920 - 300;
        return <line key={k} x1={x - 900} y1={1180} x2={x + 200} y2={-100} stroke="#E8FFFB" strokeOpacity={0.1 + 0.08 * Math.sin(t + k)} strokeWidth={30 + random(`nw${k}`) * 60} style={{ filter: "blur(18px)" }} />;
      })}
      {Array.from({ length: 30 }, (_, i) => {
        const x = random(`dx${i}`) * 1920 + Math.sin(t * 0.5 + i) * 25, y = random(`dy${i}`) * 1080 + Math.cos(t * 0.4 + i) * 20;
        return <circle key={i} cx={x} cy={y} r={2 + random(`dr${i}`) * 3} fill="#FFFFFF" opacity={0.25 + 0.3 * Math.sin(t * 1.5 + i)} />;
      })}
    </svg>
  </AbsoluteFill>
);

// ---------- ảnh có chuyển động máy + chuyển cảnh ----------
type Shot = { anh: string; bd: number; kt: number; vao: string; dong: string };
const DONG = ["vao", "trai", "ra", "len", "phai", "vao", "xuong", "ra"];
const VAO = ["sang", "truot", "zoom", "xeo", "mo", "truot", "sang", "zoom", "xeo"];

const AnhCanh: React.FC<{ s: Shot; t: number }> = ({ s, t }) => {
  const TR = 0.55;
  if (t < s.bd - TR || t > s.kt + TR) return null;
  const p = lr(t, s.bd - TR, s.bd); // 0→1 lúc vào
  const k = interpolate(t, [s.bd - TR, s.kt + TR], [0, 1], kep);
  let sc = 1.08, x = 0, y = 0;
  if (s.dong === "vao") sc = 1.04 + 0.1 * k;
  if (s.dong === "ra") sc = 1.16 - 0.1 * k;
  if (s.dong === "trai") x = 40 - 80 * k;
  if (s.dong === "phai") x = -40 + 80 * k;
  if (s.dong === "len") y = 30 - 60 * k;
  if (s.dong === "xuong") y = -30 + 60 * k;
  const st: React.CSSProperties = {};
  let op = 1;
  if (s.vao === "mo") op = p;
  if (s.vao === "zoom") { sc *= 1.35 - 0.35 * p; op = p; st.filter = `blur(${(1 - p) * 14}px)`; }
  if (s.vao === "truot") { x += (1 - p) * 1920; st.filter = `blur(${(1 - p) * 10}px)`; }
  if (s.vao === "xeo") st.clipPath = `polygon(0 0, ${140 * p}% 0, ${140 * p - 40}% 100%, 0 100%)`;
  if (s.vao === "sang") op = p;
  return (
    <AbsoluteFill style={{ opacity: op, ...st }}>
      <Img src={staticFile(`anh/${s.anh}.jpg`)} style={{ width: "100%", height: "100%", objectFit: "cover", transform: `translate(${x}px, ${y}px) scale(${sc})` }} />
      <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(0,20,40,0.28) 0%, transparent 22%, transparent 70%, rgba(0,20,30,0.45) 100%)" }} />
      {s.vao === "sang" ? <AbsoluteFill style={{ background: "radial-gradient(ellipse at 30% 40%, rgba(255,240,200,0.95), rgba(255,180,90,0.4) 40%, transparent 75%)", opacity: interpolate(t, [s.bd - TR, s.bd - 0.15, s.bd + 0.35], [0, 1, 0], kep), mixBlendMode: "screen" }} /> : null}
    </AbsoluteFill>
  );
};

// Vệt sáng quét chéo ở điểm nối hai đoạn
const VetSang: React.FC<{ t: number; luc: number }> = ({ t, luc }) => {
  const p = interpolate(t, [luc - 0.45, luc + 0.45], [0, 1], kep);
  if (p <= 0 || p >= 1) return null;
  const x = -600 + p * 3200;
  return (
    <AbsoluteFill style={{ mixBlendMode: "screen", pointerEvents: "none" }}>
      <div style={{ position: "absolute", left: x - 260, top: -300, width: 520, height: 1700, transform: "rotate(18deg)", background: "linear-gradient(90deg, transparent, rgba(255,250,230,0.95), transparent)", filter: "blur(30px)" }} />
      <AbsoluteFill style={{ background: "white", opacity: interpolate(p, [0.35, 0.5, 0.65], [0, 0.55, 0], kep) }} />
    </AbsoluteFill>
  );
};

// ---------- thẻ chữ dùng chung ----------
const BannerTin: React.FC<{ t: number; bd: number; kt: number; so: string; ten: string; phu: string }> = ({ t, bd, kt, so, ten, phu }) => {
  if (t < bd || t > kt + 0.6) return null;
  const v = lr(t, bd, bd + 0.7), r = lr(t, kt, kt + 0.5);
  const w = lr(t, bd + 0.15, bd + 0.9);
  return (
    <div style={{ position: "absolute", left: 70, top: 64, opacity: 1 - r, transform: `translateX(${(1 - v) * -80}px)`, fontFamily: F }}>
      <div style={{ display: "flex", alignItems: "stretch", filter: "drop-shadow(0 10px 26px rgba(0,30,50,0.45))" }}>
        <div style={{ background: `linear-gradient(160deg, ${M.vang}, ${M.cam})`, color: M.dam, fontWeight: 900, fontSize: 34, padding: "18px 22px", borderRadius: "16px 0 0 16px", display: "flex", alignItems: "center" }}>{so}</div>
        <div style={{ background: "rgba(255,255,255,0.94)", borderRadius: "0 16px 16px 0", padding: "14px 30px 14px 26px", clipPath: `inset(0 ${(1 - w) * 100}% 0 0)` }}>
          <div style={{ fontSize: 44, fontWeight: 900, color: M.dam, letterSpacing: 0.5 }}>{ten}</div>
          <div style={{ fontSize: 26, fontWeight: 600, color: M.bien, marginTop: 2 }}>{phu}</div>
        </div>
      </div>
      <div style={{ height: 6, width: `${w * 100}%`, marginTop: 8, borderRadius: 3, background: `linear-gradient(90deg, ${M.ngoc}, ${M.vang})` }} />
    </div>
  );
};

const Ghim: React.FC<{ s?: number }> = ({ s = 44 }) => (
  <svg viewBox="0 0 100 100" width={s} height={s}>
    <path d="M50 94C30 70 18 55 18 38a32 32 0 0 1 64 0c0 17-12 32-32 56z" fill={M.cam} />
    <circle cx="50" cy="38" r="13" fill="#FFF" />
  </svg>
);

const DinhVi: React.FC<{ t: number; bd: number; kt: number; dong1: string; dong2: string }> = ({ t, bd, kt, dong1, dong2 }) => {
  if (t < bd || t > kt + 0.5) return null;
  const v = spring({ frame: Math.max(0, (t - bd) * FPS), fps: FPS, config: { damping: 14 } });
  const r = lr(t, kt, kt + 0.5);
  return (
    <div style={{ position: "absolute", left: 70, top: 64, opacity: 1 - r, fontFamily: F, display: "flex", alignItems: "center", gap: 16, background: "rgba(7,56,106,0.82)", border: "2px solid rgba(255,255,255,0.35)", borderRadius: 60, padding: "12px 34px 12px 16px", transform: `scale(${0.6 + 0.4 * v})`, transformOrigin: "left center", boxShadow: "0 12px 30px rgba(0,0,0,0.35)" }}>
      <div style={{ transform: `translateY(${-8 * Math.abs(Math.sin((t - bd) * 5)) * (1 - lr(t, bd, bd + 1.2))}px)` }}><Ghim /></div>
      <div>
        <div style={{ color: "#FFF", fontWeight: 800, fontSize: 32 }}>{dong1}</div>
        <div style={{ color: M.vang, fontWeight: 600, fontSize: 24 }}>{dong2}</div>
      </div>
    </div>
  );
};

const SoDem: React.FC<{ t: number; bd: number; kt: number; so: number; nhan: string }> = ({ t, bd, kt, so, nhan }) => {
  if (t < bd || t > kt + 0.5) return null;
  const v = lr(t, bd, bd + 0.6), d = Math.round(lr(t, bd + 0.2, bd + 1.6, 0, so, Easing.out(Easing.cubic))), r = lr(t, kt, kt + 0.5);
  return (
    <div style={{ position: "absolute", right: 80, top: 70, opacity: v * (1 - r), transform: `translateY(${(1 - v) * -40}px)`, fontFamily: F, background: "rgba(255,255,255,0.93)", borderRadius: 24, padding: "14px 36px", display: "flex", alignItems: "center", gap: 22, boxShadow: "0 14px 36px rgba(0,0,0,0.35)", borderBottom: `6px solid ${M.vang}` }}>
      <div style={{ fontSize: 110, fontWeight: 900, color: M.cam, lineHeight: 1 }}>{d}</div>
      <div style={{ fontSize: 30, fontWeight: 800, color: M.dam, lineHeight: 1.2, whiteSpace: "pre-line" }}>{nhan}</div>
    </div>
  );
};

const TheVinhDanh: React.FC<{ t: number; bd: number; kt: number }> = ({ t, bd, kt }) => {
  if (t < bd + 0.3 || t > kt + 0.5) return null;
  const v = lr(t, bd + 0.3, bd + 1.0), r = lr(t, kt, kt + 0.5), q = lr(t, bd + 0.8, bd + 1.8, 0, 1, Easing.inOut(Easing.quad));
  return (
    <div style={{ position: "absolute", right: 70, top: 70, width: 560, opacity: v * (1 - r), transform: `scale(${0.85 + 0.15 * v})`, transformOrigin: "top right", fontFamily: F, overflow: "hidden", borderRadius: 22, background: "linear-gradient(150deg, #FFF6D8, #FFE08A)", border: "4px solid #E8B730", boxShadow: "0 16px 40px rgba(0,0,0,0.4)", padding: "22px 30px" }}>
      <div style={{ fontSize: 24, fontWeight: 800, color: "#B5121B", letterSpacing: 4 }}>BẰNG KHEN</div>
      <div style={{ fontSize: 40, fontWeight: 900, color: M.dam, marginTop: 6 }}>Thầy Điêu Minh Tâm</div>
      <div style={{ fontSize: 24, fontWeight: 600, color: "#5A4300", marginTop: 6 }}>của Chủ tịch UBND tỉnh Đồng Tháp</div>
      <div style={{ position: "absolute", top: -40, left: -200 + q * 900, width: 120, height: 400, transform: "rotate(20deg)", background: "linear-gradient(90deg, transparent, rgba(255,255,255,0.9), transparent)" }} />
    </div>
  );
};

// Ảnh bay vào xếp chồng, ảnh cuối phủ kín khung
const AnhBay: React.FC<{ t: number; bd: number; kt: number; anh: string[] }> = ({ t, bd, kt, anh }) => {
  if (t < bd - 0.5 || t > kt + 0.6) return null;
  const n = anh.length, buoc = Math.min(0.9, (kt - bd) / (n + 1.5));
  return (
    <AbsoluteFill>
      <NenTuoi t={t} />
      {anh.map((a, i) => {
        const t0 = bd + i * buoc, v = spring({ frame: Math.max(0, (t - t0) * FPS), fps: FPS, config: { damping: 13, mass: 0.8 } });
        if (t < t0) return null;
        const cuoi = i === n - 1, phu = cuoi ? lr(t, t0 + 1.2, t0 + 2.0) : 0;
        const goc = (random(`g${i}`) - 0.5) * 16 * (1 - phu), dx = (i - (n - 1) / 2) * 330 * (1 - phu);
        const w = 760 + (1920 - 760) * phu, h = w * 9 / 16 + (1080 - (1920 * 9) / 16) * phu;
        return (
          <div key={a} style={{ position: "absolute", left: 960 + dx - w / 2, top: 520 - h / 2 + (1 - v) * 900, width: w, height: h, transform: `rotate(${goc}deg)`, border: `${12 * (1 - phu)}px solid #FFF`, boxShadow: "0 24px 50px rgba(0,0,0,0.45)", overflow: "hidden" }}>
            <Img src={staticFile(`anh/${a}.jpg`)} style={{ width: "100%", height: "100%", objectFit: "cover", transform: `scale(${1 + 0.06 * lr(t, t0, kt + 0.6)})` }} />
          </div>
        );
      })}
    </AbsoluteFill>
  );
};

// ---------- phụ đề: thẻ chữ chạy theo mẫu khung xanh lá ----------
const chiaTrang = (s: string) => {
  const tu = s.split(" "), dong: string[] = [];
  let d = "";
  for (const w of tu) { if ((d + " " + w).trim().length > 42) { dong.push(d.trim()); d = w; } else d = (d + " " + w).trim(); }
  if (d) dong.push(d);
  const trang: string[][] = [];
  for (let i = 0; i < dong.length; i += 2) trang.push(dong.slice(i, i + 2));
  return trang;
};
const PhuDe: React.FC<{ t: number; cau: Cau[] }> = ({ t, cau }) => {
  const c = cau.find((x) => t >= x.bd - 0.05 && t < x.kt + 0.25);
  if (!c) return null;
  const trang = chiaTrang(c.hien), tong = trang.reduce((a, p) => a + p.join(" ").length, 0);
  let bd = c.bd, idx = 0;
  for (let i = 0; i < trang.length; i++) {
    const dai = ((c.kt - c.bd) * trang[i].join(" ").length) / tong;
    if (t < bd + dai || i === trang.length - 1) { idx = i; break; }
    bd += dai;
  }
  const p = trang[idx], daiTrang = ((c.kt - c.bd) * p.join(" ").length) / tong;
  const tuTrang = p.join(" ").split(" ");
  const tien = lr(t, bd, bd + daiTrang * 0.92, 0, 1, Easing.linear) * tuTrang.length;
  const v = lr(t, c.bd - 0.05, c.bd + 0.25), r = idx === trang.length - 1 ? lr(t, c.kt, c.kt + 0.25) : 0;
  let dem = 0;
  return (
    <div style={{ position: "absolute", left: 0, right: 0, bottom: 74, display: "flex", justifyContent: "center", opacity: v * (1 - r), fontFamily: F }}>
      <div style={{ maxWidth: 1240, padding: "12px 34px 14px", borderRadius: 14, background: `linear-gradient(180deg, #145C2C 0%, ${M.pdNen} 55%, #093A1A 100%)`, border: `2px solid ${M.pdVien}`, boxShadow: `0 0 18px rgba(79,210,122,0.45), inset 0 1px 0 rgba(255,255,255,0.18), 0 10px 26px rgba(0,0,0,0.45)`, textAlign: "center", transform: `translateY(${(1 - v) * 16}px)` }}>
        {p.map((dong, i) => (
          <div key={i} style={{ fontSize: 42, fontWeight: 700, lineHeight: 1.32, color: "#FFF" }}>
            {dong.split(" ").map((w, j) => {
              const k = dem++, a = interpolate(tien - k, [0, 0.6], [0, 1], kep);
              return <span key={j} style={{ opacity: a, display: "inline-block", transform: `translateY(${(1 - a) * 10}px)`, marginRight: 11 }}>{w}</span>;
            })}
          </div>
        ))}
      </div>
    </div>
  );
};

// ---------- điểm tin ----------
const DiemTin: React.FC<{ t: number; g: (id: string) => Cau; het: number }> = ({ t, g, het }) => {
  const bd = g("m1").bd - 0.6;
  if (t > het + 0.6) return null;
  const tieuDe = "ĐIỂM TIN TRONG TUẦN".split("");
  const the = [
    { c: g("m3"), so: "01", chu: "Họp mặt kỷ niệm 44 năm\nNgày Nhà giáo Việt Nam", ic: "sach" },
    { c: g("m4"), so: "02", chu: "Chuẩn bị Giải bóng chuyền nam\nchào mừng Ngày Văn hóa Việt Nam", ic: "bong" },
  ];
  return (
    <AbsoluteFill style={{ fontFamily: F }}>
      <NenTuoi t={t} />
      <div style={{ position: "absolute", top: 120, left: 0, right: 0, textAlign: "center" }}>
        {tieuDe.map((ch, i) => {
          const a = lr(t, bd + 0.2 + i * 0.04, bd + 0.7 + i * 0.04);
          return <span key={i} style={{ display: "inline-block", fontSize: 96, fontWeight: 900, color: "#FFF", opacity: a, transform: `translateY(${(1 - a) * 60}px) scale(${0.7 + 0.3 * a})`, textShadow: "0 8px 24px rgba(0,30,60,0.5)", whiteSpace: "pre" }}>{ch}</span>;
        })}
        <div style={{ margin: "14px auto 0", height: 8, width: 520 * lr(t, bd + 0.9, bd + 1.6), borderRadius: 4, background: `linear-gradient(90deg, ${M.vang}, ${M.cam})` }} />
        <div style={{ marginTop: 18, fontSize: 38, fontWeight: 700, color: M.vang, opacity: lr(t, g("m2").bd, g("m2").bd + 0.6) }}>Xã An Thạnh Thủy</div>
      </div>
      {the.map((x, i) => {
        const v = spring({ frame: Math.max(0, (t - x.c.bd) * FPS), fps: FPS, config: { damping: 15 } });
        if (t < x.c.bd) return null;
        const nhip = t > g("m5").bd ? 1 + 0.03 * Math.sin((t - g("m5").bd) * 6) : 1;
        return (
          <div key={i} style={{ position: "absolute", left: 210, top: 470 + i * 200, width: 1500, height: 170, display: "flex", alignItems: "center", transform: `translateX(${(1 - v) * (i ? 1400 : -1400)}px) scale(${nhip})`, background: "rgba(255,255,255,0.95)", borderRadius: 26, boxShadow: "0 18px 40px rgba(0,30,60,0.35)", overflow: "hidden" }}>
            <div style={{ width: 190, height: "100%", background: `linear-gradient(160deg, ${M.vang}, ${M.cam})`, display: "flex", alignItems: "center", justifyContent: "center", fontSize: 84, fontWeight: 900, color: M.dam }}>{x.so}</div>
            <div style={{ flex: 1, padding: "0 40px", fontSize: 46, fontWeight: 800, color: M.dam, lineHeight: 1.2, whiteSpace: "pre-line" }}>{x.chu}</div>
            <div style={{ width: 150, display: "flex", justifyContent: "center" }}>{x.ic === "bong" ? <Bong s={110} t={t} /> : <Sach s={110} />}</div>
          </div>
        );
      })}
    </AbsoluteFill>
  );
};

const Sach: React.FC<{ s: number }> = ({ s }) => (
  <svg viewBox="0 0 100 100" width={s} height={s}>
    <path d="M50 26c-10-7-28-7-38-2v54c10-5 28-5 38 2c10-7 28-7 38-2V24c-10-5-28-5-38 2z" fill="#E6F7FB" stroke={M.bien} strokeWidth={4} />
    <path d="M50 26v54" stroke={M.bien} strokeWidth={4} />
    <path d="M64 14l14 14-22 22-16 4 4-16z" fill={M.cam} />
  </svg>
);

// bóng chuyền: vòng tròn + 3 múi cong vàng/xanh, xoay theo t
const Bong: React.FC<{ s: number; t: number; xoay?: number }> = ({ s, t, xoay = 60 }) => (
  <svg viewBox="-52 -52 104 104" width={s} height={s} style={{ transform: `rotate(${t * xoay}deg)`, filter: "drop-shadow(0 8px 14px rgba(0,0,0,0.35))" }}>
    <circle r="48" fill="#FFF" />
    <path d="M0-48C26-30 30 10 12 46" fill="none" stroke="#1E5BD6" strokeWidth="10" />
    <path d="M-46 14C-20 0 22 6 42 26" fill="none" stroke={M.vang} strokeWidth="10" />
    <path d="M-30-37C-10-14-14 24-34 34" fill="none" stroke="#1E5BD6" strokeWidth="10" />
    <circle r="48" fill="none" stroke="#D5DCE6" strokeWidth="3" />
    <ellipse cx="-16" cy="-20" rx="16" ry="10" fill="#FFF" opacity="0.5" />
  </svg>
);

// ---------- tin 2: đồ hoạ ----------
const NenAnh: React.FC<{ anh: string; t: number; mo?: number; phu?: string }> = ({ anh, t, mo = 8, phu = "linear-gradient(135deg, rgba(7,56,106,0.78), rgba(11,127,176,0.55) 55%, rgba(255,138,61,0.45))" }) => (
  <AbsoluteFill>
    <Img src={staticFile(`anh/${anh}.jpg`)} style={{ width: "100%", height: "100%", objectFit: "cover", filter: `blur(${mo}px)`, transform: `scale(${1.1 + 0.02 * Math.sin(t * 0.4)})` }} />
    <AbsoluteFill style={{ background: phu }} />
  </AbsoluteFill>
);

const Canh: React.FC<{ t: number; bd: number; kt: number; children: React.ReactNode }> = ({ t, bd, kt, children }) => {
  if (t < bd - 0.5 || t > kt + 0.5) return null;
  const v = lr(t, bd - 0.5, bd), r = lr(t, kt, kt + 0.5);
  return <AbsoluteFill style={{ opacity: v, transform: `scale(${1.12 - 0.12 * v + 0.08 * r})`, filter: `blur(${(1 - v) * 12}px)` }}>{children}</AbsoluteFill>;
};

const Tin2: React.FC<{ t: number; g: (id: string) => Cau }> = ({ t, g }) => {
  const b = (i: number) => g(`b${i}`);
  const sp = (t0: number, d = 14) => spring({ frame: Math.max(0, (t - t0) * FPS), fps: FPS, config: { damping: d } });
  // cảnh 1: tên giải
  const c1 = { bd: b(1).bd - 0.6, kt: b(3).bd - 0.3 };
  const c2 = { bd: b(3).bd - 0.3, kt: b(5).bd - 0.3 };
  const c3 = { bd: b(5).bd - 0.3, kt: b(7).bd - 0.3 };
  const c4 = { bd: b(7).bd - 0.3, kt: b(8).bd - 0.3 };
  const c5 = { bd: b(8).bd - 0.3, kt: b(10).bd - 0.3 };
  const c6 = { bd: b(10).bd - 0.3, kt: b(11).kt + 0.6 };
  const doi = [
    { ten: "Khối\nỦy ban", t0: b(5).bd + (b(5).kt - b(5).bd) * 0.42 },
    { ten: "Khối\nĐảng", t0: b(5).bd + (b(5).kt - b(5).bd) * 0.66 },
    { ten: "Khối\nGiáo dục", t0: b(5).bd + (b(5).kt - b(5).bd) * 0.88 },
  ];
  const lienQuan = b(6).bd + 0.05;
  const giua = b(7).bd + (b(7).kt - b(7).bd) * 0.52; // "tranh các giải..." → bục giải
  return (
    <AbsoluteFill style={{ fontFamily: F }}>
      <Canh t={t} bd={c1.bd} kt={c1.kt}>
        <NenAnh anh="44" t={t} mo={4} />
        <div style={{ position: "absolute", left: 160 + (1 - sp(c1.bd + 0.2, 10)) * 1500, top: 300 }}><Bong s={420} t={t} xoay={90} /></div>
        <div style={{ position: "absolute", left: 680, top: 250, right: 80 }}>
          <div style={{ fontSize: 34, fontWeight: 800, color: M.vang, letterSpacing: 6, opacity: lr(t, c1.bd + 0.5, c1.bd + 1) }}>XÃ AN THẠNH THỦY</div>
          {["GIẢI BÓNG CHUYỀN", "NAM"].map((d, i) => {
            const a = sp(c1.bd + 0.7 + i * 0.25, 12);
            return <div key={i} style={{ fontSize: i ? 160 : 104, fontWeight: 900, color: "#FFF", lineHeight: 1.02, transform: `translateX(${(1 - a) * 300}px) skewX(${(1 - a) * -12}deg)`, opacity: a, textShadow: "0 10px 30px rgba(0,0,0,0.45)" }}>{d}</div>;
          })}
          {["Chào mừng Ngày Văn hóa Việt Nam", "Ngày hội Đại đoàn kết toàn dân tộc năm 2026"].map((d, i) => {
            const t0 = i ? b(2).bd : c1.bd + 1.6, a = lr(t, t0, t0 + 0.6);
            return <div key={i} style={{ marginTop: i ? 10 : 22, display: "inline-block", fontSize: 34, fontWeight: 700, color: M.dam, background: i ? M.vang : "#FFF", borderRadius: 40, padding: "8px 26px", opacity: a, transform: `translateY(${(1 - a) * 20}px)` }}>{d}</div>;
          })}
        </div>
      </Canh>

      <Canh t={t} bd={c2.bd} kt={c2.kt}>
        <NenAnh anh="45" t={t} mo={3} phu="linear-gradient(135deg, rgba(7,56,106,0.72), rgba(11,127,176,0.35) 60%, rgba(255,138,61,0.35))" />
        {/* đồng hồ khai mạc */}
        <div style={{ position: "absolute", left: 170, top: 210, transform: `scale(${sp(c2.bd + 0.2)})`, transformOrigin: "center" }}>
          <div style={{ fontSize: 34, fontWeight: 800, color: M.vang, letterSpacing: 5, marginBottom: 14 }}>KHAI MẠC</div>
          <div style={{ display: "flex", gap: 16 }}>
            {["0", "7", ":", "0", "0"].map((ch, i) => {
              const lat = lr(t, c2.bd + 0.4 + i * 0.12, c2.bd + 0.8 + i * 0.12);
              const so = ch === ":" ? ":" : lat < 1 ? String(Math.floor(random(`so${i}${Math.floor(t * 12)}`) * 10)) : ch;
              return ch === ":" ? <div key={i} style={{ fontSize: 150, fontWeight: 900, color: "#FFF" }}>:</div> : (
                <div key={i} style={{ width: 130, height: 190, borderRadius: 18, background: "linear-gradient(180deg, #0D2F57 50%, #07223F 50%)", color: "#FFF", fontSize: 150, fontWeight: 900, display: "flex", alignItems: "center", justifyContent: "center", boxShadow: "0 14px 30px rgba(0,0,0,0.45)", transform: `rotateX(${(1 - lat) * 80}deg)` }}>{so}</div>
              );
            })}
          </div>
          <div style={{ marginTop: 16, fontSize: 40, fontWeight: 800, color: "#FFF" }}>sáng</div>
        </div>
        {/* tờ lịch */}
        <div style={{ position: "absolute", right: 210, top: 170, width: 420, borderRadius: 26, overflow: "hidden", background: "#FFF", boxShadow: "0 20px 44px rgba(0,0,0,0.45)", transform: `translateY(${(1 - sp(c2.bd + 0.6)) * -600}px) rotate(${(1 - sp(c2.bd + 0.6)) * 10}deg)` }}>
          <div style={{ background: `linear-gradient(90deg, ${M.cam}, #F0532E)`, color: "#FFF", fontSize: 40, fontWeight: 900, textAlign: "center", padding: "16px 0" }}>THÁNG 11</div>
          <div style={{ fontSize: 210, fontWeight: 900, color: M.dam, textAlign: "center", lineHeight: 1.1 }}>24</div>
          <div style={{ fontSize: 34, fontWeight: 700, color: M.bien, textAlign: "center", paddingBottom: 18 }}>2026</div>
        </div>
        {/* địa điểm */}
        {t > b(4).bd ? (
          <div style={{ position: "absolute", left: 170, right: 170, top: 640, display: "flex", alignItems: "center", gap: 24, background: "rgba(255,255,255,0.95)", borderRadius: 26, padding: "18px 34px", transform: `translateY(${(1 - sp(b(4).bd)) * 400}px)`, boxShadow: "0 16px 36px rgba(0,0,0,0.4)" }}>
            <div style={{ position: "relative" }}>
              <Ghim s={90} />
              <div style={{ position: "absolute", left: 45 - 60 * ((t * 1.2) % 1), top: 80 - 14 * ((t * 1.2) % 1), width: 120 * ((t * 1.2) % 1), height: 28 * ((t * 1.2) % 1), border: `3px solid ${M.cam}`, borderRadius: "50%", opacity: 1 - ((t * 1.2) % 1) }} />
            </div>
            <div>
              <div style={{ fontSize: 46, fontWeight: 900, color: M.dam }}>Sân Nhà Văn hóa – Thể thao</div>
              <div style={{ fontSize: 32, fontWeight: 700, color: M.bien }}>UBND xã An Thạnh Thủy</div>
            </div>
          </div>
        ) : null}
      </Canh>

      <Canh t={t} bd={c3.bd} kt={c3.kt}>
        <NenTuoi t={t} mau={["#3FD3C6", "#1479B8", "#08305E"]} />
        <div style={{ position: "absolute", top: 70, left: 0, right: 0, textAlign: "center" }}>
          <span style={{ fontSize: 150, fontWeight: 900, color: M.vang, textShadow: "0 10px 30px rgba(0,0,0,0.4)" }}>{Math.round(lr(t, c3.bd + 0.3, c3.bd + 1.5, 0, 8))}</span>
          <span style={{ fontSize: 64, fontWeight: 900, color: "#FFF", marginLeft: 24 }}>ĐỘI BÓNG</span>
        </div>
        {doi.map((d, i) => {
          const a = sp(d.t0, 11);
          if (t < d.t0) return null;
          return (
            <div key={i} style={{ position: "absolute", top: 330, left: 250 + i * 500, width: 420, height: 210, borderRadius: 28, background: "#FFF", transform: `scale(${a})`, boxShadow: "0 16px 36px rgba(0,0,0,0.35)", display: "flex", alignItems: "center", gap: 18, padding: "0 26px", borderTop: `10px solid ${[M.cam, "#D7262E", M.ngoc][i]}` }}>
              <Bong s={110} t={t + i} xoay={30} />
              <div style={{ fontSize: 46, fontWeight: 900, color: M.dam, whiteSpace: "pre-line", lineHeight: 1.1 }}>{d.ten}</div>
            </div>
          );
        })}
        {t > lienQuan ? (
          <>
            {Array.from({ length: 14 }, (_, i) => {
              const xa = 150 + i * 124, ya = 980;
              const dich = 5 * i / 14 | 0, xb = 300 + dich * 330, yb = 700;
              const di = lr(t, lienQuan + 0.9 + i * 0.03, lienQuan + 1.6 + i * 0.03, 0, 1, Easing.inOut(Easing.cubic));
              const a = sp(lienQuan + i * 0.04, 9);
              return (
                <div key={i} style={{ position: "absolute", left: xa + (xb - xa) * di - 30, top: ya + (yb - ya) * di - 30, width: 60, height: 60, borderRadius: 30, background: M.vang, color: M.dam, fontSize: 18, fontWeight: 900, display: "flex", alignItems: "center", justifyContent: "center", transform: `scale(${a * (1 - 0.6 * di)})`, opacity: 1 - di * 0.9 }}>ẤP</div>
              );
            })}
            <div style={{ position: "absolute", left: 0, right: 0, top: 905, textAlign: "center", fontSize: 30, fontWeight: 800, color: "#FFF", opacity: lr(t, lienQuan, lienQuan + 0.4) * (1 - lr(t, lienQuan + 1.3, lienQuan + 1.8)) }}>14 ấp trên địa bàn xã</div>
            {Array.from({ length: 5 }, (_, i) => {
              const a = sp(lienQuan + 1.4 + i * 0.1, 11);
              if (t < lienQuan + 1.4 + i * 0.1) return null;
              return (
                <div key={i} style={{ position: "absolute", left: 210 + i * 330, top: 610, width: 290, height: 170, borderRadius: 24, background: `linear-gradient(160deg, ${M.vang}, ${M.cam})`, transform: `scale(${a})`, boxShadow: "0 14px 30px rgba(0,0,0,0.35)", display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", color: M.dam }}>
                  <div style={{ fontSize: 28, fontWeight: 800 }}>LIÊN QUÂN</div>
                  <div style={{ fontSize: 80, fontWeight: 900, lineHeight: 1 }}>{i + 1}</div>
                </div>
              );
            })}
          </>
        ) : null}
      </Canh>

      <Canh t={t} bd={c4.bd} kt={c4.kt}>
        <NenTuoi t={t} mau={["#FFB35C", "#E8642E", "#5A1E3A"]} />
        {/* nhánh đấu loại trực tiếp: 8 → 4 → 2 → cúp */}
        <svg width={1920} height={1080} style={{ position: "absolute", opacity: 1 - lr(t, giua - 0.3, giua + 0.3) }}>
          {Array.from({ length: 8 }, (_, i) => {
            const ben = i < 4 ? 0 : 1, k = i % 4, x = ben ? 1700 : 220, y = 200 + k * 190;
            const a = lr(t, c4.bd + 0.2 + i * 0.06, c4.bd + 0.5 + i * 0.06);
            return <rect key={i} x={x - 90} y={y - 32} width={180} height={64} rx={14} fill="#FFF" opacity={a} />;
          })}
          {[0, 1].map((ben) => [0, 1, 2, 3].map((k) => {
            const x1 = ben ? 1610 : 310, x2 = ben ? 1450 : 470, y1 = 200 + k * 190, y2 = 295 + (k >> 1) * 380;
            const d = lr(t, c4.bd + 0.8, c4.bd + 1.6);
            return <path key={`${ben}${k}`} d={`M${x1} ${y1} H${(x1 + x2) / 2} V${y2} H${x2}`} stroke={M.vang} strokeWidth={8} fill="none" strokeDasharray={600} strokeDashoffset={600 * (1 - d)} />;
          }))}
          {[0, 1].map((ben) => [0, 1].map((k) => {
            const x1 = ben ? 1450 : 470, x2 = ben ? 1180 : 740, y1 = 295 + k * 380, y2 = 485;
            const d = lr(t, c4.bd + 1.6, c4.bd + 2.4);
            return <path key={`b${ben}${k}`} d={`M${x1} ${y1} H${(x1 + x2) / 2} V${y2} H${x2}`} stroke="#FFF" strokeWidth={8} fill="none" strokeDasharray={800} strokeDashoffset={800 * (1 - d)} />;
          }))}
          <text x={960} y={260} textAnchor="middle" fontFamily={F} fontWeight={900} fontSize={64} fill="#FFF" opacity={lr(t, c4.bd + 0.3, c4.bd + 0.9)}>LOẠI TRỰC TIẾP</text>
          <g transform={`translate(960 520) scale(${spring({ frame: Math.max(0, (t - c4.bd - 2.3) * FPS), fps: FPS, config: { damping: 9 } })})`}>
            <path d="M-80 -110h160v40c0 60-40 100-80 100s-80-40-80-100z" fill={M.vang} stroke="#FFF" strokeWidth={6} />
            <path d="M-80-90c-50 0-50 70 0 70M80-90c50 0 50 70 0 70" fill="none" stroke={M.vang} strokeWidth={12} />
            <rect x={-18} y={30} width={36} height={50} fill={M.vang} />
            <rect x={-70} y={80} width={140} height={34} rx={8} fill="#FFF" />
          </g>
        </svg>
        {/* bục giải */}
        {t > giua - 0.3 ? (
          <div style={{ position: "absolute", left: 0, right: 0, bottom: 230, display: "flex", justifyContent: "center", alignItems: "flex-end", gap: 24, opacity: lr(t, giua - 0.3, giua + 0.2) }}>
            {[{ n: "NHÌ", h: 260, c: "#DDE6EE" }, { n: "NHẤT", h: 360, c: M.vang }, { n: "BA", h: 200, c: "#F0A46A" }].map((x, i) => {
              const a = sp(giua + [0.25, 0, 0.5][i], 12);
              return (
                <div key={i} style={{ width: 300, height: x.h * a, background: x.c, borderRadius: "20px 20px 0 0", display: "flex", alignItems: "flex-start", justifyContent: "center", paddingTop: 20, fontSize: 56, fontWeight: 900, color: M.dam, overflow: "hidden", boxShadow: "0 -6px 30px rgba(255,255,255,0.35)" }}>{x.n}</div>
              );
            })}
          </div>
        ) : null}
        {t > giua + 1.2 ? (
          <div style={{ position: "absolute", left: 0, right: 0, top: 170, textAlign: "center", transform: `scale(${sp(giua + 1.2, 10)})` }}>
            <span style={{ fontSize: 60, fontWeight: 900, color: M.dam, background: "#FFF", borderRadius: 50, padding: "14px 44px", boxShadow: "0 14px 30px rgba(0,0,0,0.35)" }}>+ 5 GIẢI KHUYẾN KHÍCH</span>
          </div>
        ) : null}
      </Canh>

      <Canh t={t} bd={c5.bd} kt={c5.kt}>
        <NenTuoi t={t} />
        {[
          { chu: "Gặp gỡ", t0: b(8).bd + (b(8).kt - b(8).bd) * 0.62 },
          { chu: "Giao lưu", t0: b(8).bd + (b(8).kt - b(8).bd) * 0.74 },
          { chu: "Rèn luyện sức khỏe", t0: b(8).bd + (b(8).kt - b(8).bd) * 0.84 },
          { chu: "Phong trào thể thao", t0: b(9).bd + (b(9).kt - b(9).bd) * 0.15 },
          { chu: "Tình đoàn kết", t0: b(9).bd + (b(9).kt - b(9).bd) * 0.55 },
        ].map((x, i) => {
          if (t < x.t0) return null;
          const a = sp(x.t0, 11), pos = [[300, 250], [1000, 250], [520, 440], [150, 640], [1100, 640]][i];
          return (
            <div key={i} style={{ position: "absolute", left: pos[0], top: pos[1], transform: `scale(${a}) rotate(${(1 - a) * -8}deg)`, background: i < 3 ? "#FFF" : `linear-gradient(150deg, ${M.vang}, ${M.cam})`, color: M.dam, fontSize: 64, fontWeight: 900, borderRadius: 60, padding: "18px 50px", boxShadow: "0 16px 34px rgba(0,30,60,0.35)", display: "flex", alignItems: "center", gap: 20 }}>
              <span style={{ width: 26, height: 26, borderRadius: 13, background: i < 3 ? M.ngoc : "#FFF" }} />{x.chu}
            </div>
          );
        })}
        {/* cán bộ – lực lượng vũ trang – người dân: dải biểu tượng người */}
        <div style={{ position: "absolute", left: 0, right: 0, top: 110, display: "flex", justifyContent: "center", gap: 26, opacity: lr(t, c5.bd + 0.2, c5.bd + 0.8) }}>
          {Array.from({ length: 9 }, (_, i) => (
            <svg key={i} viewBox="0 0 40 60" width={46} height={70} style={{ transform: `translateY(${Math.sin(t * 4 + i) * 5}px)` }}>
              <circle cx="20" cy="12" r="9" fill="#FFF" /><path d="M6 58V36c0-9 6-14 14-14s14 5 14 14v22z" fill={i % 3 === 1 ? M.vang : "#FFF"} />
            </svg>
          ))}
        </div>
      </Canh>

      <Canh t={t} bd={c6.bd} kt={c6.kt}>
        <NenTuoi t={t} mau={["#5FE0D0", "#1A8FC4", "#0A2F5C"]} />
        {/* sân bóng chuyền phối cảnh */}
        <svg width={1920} height={1080} style={{ position: "absolute" }}>
          <polygon points="460,520 1460,520 1780,1000 140,1000" fill="#F08A4B" stroke="#FFF" strokeWidth={8} />
          <polygon points="400,560 1520,560 1640,760 280,760" fill="#E9733A" opacity={0.6} />
          <line x1={300} y1={760} x2={1620} y2={760} stroke="#FFF" strokeWidth={8} />
          <line x1={390} y1={620} x2={1530} y2={620} stroke="#FFF" strokeWidth={5} opacity={0.8} />
          <line x1={225} y1={880} x2={1695} y2={880} stroke="#FFF" strokeWidth={5} opacity={0.8} />
          {/* lưới */}
          <rect x={230} y={600} width={1460} height={120} fill="none" stroke="#FFF" strokeWidth={6} />
          {Array.from({ length: 30 }, (_, i) => <line key={i} x1={230 + i * 50} y1={600} x2={230 + i * 50} y2={720} stroke="#FFF" strokeOpacity={0.45} strokeWidth={2} />)}
          {Array.from({ length: 5 }, (_, i) => <line key={`h${i}`} x1={230} y1={600 + i * 30} x2={1690} y2={600 + i * 30} stroke="#FFF" strokeOpacity={0.45} strokeWidth={2} />)}
          <rect x={222} y={590} width={14} height={340} fill="#FFF" /><rect x={1684} y={590} width={14} height={340} fill="#FFF" />
        </svg>
        {(() => {
          const ph = ((t - c6.bd) % 2.6) / 2.6, x = 300 + ph * 1320, y = 820 - Math.sin(ph * Math.PI) * 620;
          return <div style={{ position: "absolute", left: x - 60, top: y - 60 }}><Bong s={120} t={t} xoay={360} /></div>;
        })()}
        <div style={{ position: "absolute", left: 0, right: 0, top: 120, textAlign: "center", fontSize: 76, fontWeight: 900, color: "#FFF", textShadow: "0 10px 28px rgba(0,0,0,0.4)", transform: `scale(${sp(c6.bd + 0.3, 12)})` }}>
          KHAI MẠC <span style={{ color: M.vang }}>7:00 · 24/11</span>
        </div>
      </Canh>
    </AbsoluteFill>
  );
};

// ---------- câu kết ----------
const KetChu: React.FC<{ t: number; g: (id: string) => Cau }> = ({ t, g }) => {
  const bd = g("k1").bd - 0.5;
  if (t < bd - 0.5) return null;
  const v = lr(t, bd - 0.5, bd);
  const chu = "HOẠT ĐỘNG NỔI BẬT TRONG TUẦN".split(" ");
  const chip = [
    { c: "Vui tươi", t0: g("k1").bd + (g("k1").kt - g("k1").bd) * 0.45 },
    { c: "Gắn kết cộng đồng", t0: g("k1").bd + (g("k1").kt - g("k1").bd) * 0.75 },
    { c: "Phong phú đời sống văn hóa, tinh thần", t0: g("k2").bd + (g("k2").kt - g("k2").bd) * 0.3 },
  ];
  return (
    <AbsoluteFill style={{ opacity: v, fontFamily: F }}>
      <NenTuoi t={t} />
      <div style={{ position: "absolute", top: 190, left: 120, right: 120, textAlign: "center" }}>
        {chu.map((w, i) => {
          const a = spring({ frame: Math.max(0, (t - bd - i * 0.12) * FPS), fps: FPS, config: { damping: 12 } });
          return <span key={i} style={{ display: "inline-block", margin: "0 16px", fontSize: 108, fontWeight: 900, color: i >= 3 ? M.vang : "#FFF", transform: `translateY(${(1 - a) * 80}px) scale(${a})`, textShadow: "0 10px 30px rgba(0,30,60,0.45)" }}>{w}</span>;
        })}
      </div>
      <div style={{ position: "absolute", top: 560, left: 0, right: 0, display: "flex", justifyContent: "center", gap: 24, flexWrap: "wrap", padding: "0 140px" }}>
        {chip.map((x, i) => {
          if (t < x.t0) return null;
          const a = spring({ frame: Math.max(0, (t - x.t0) * FPS), fps: FPS, config: { damping: 12 } });
          return <div key={i} style={{ transform: `scale(${a})`, background: "rgba(255,255,255,0.95)", color: M.dam, fontSize: 46, fontWeight: 800, borderRadius: 50, padding: "14px 40px", boxShadow: "0 14px 30px rgba(0,30,60,0.35)" }}>{x.c}</div>;
        })}
      </div>
    </AbsoluteFill>
  );
};

// ---------- danh sách ảnh tin 1 (mỗi ảnh một lần) ----------
const ANH_TIN1: Record<string, string[]> = {
  a1: ["01", "35"], a2: ["17", "20", "02"], a3: ["16", "14"], a4: ["04", "08"], a5: ["13", "11"], a6: ["12"],
  a7: ["33", "37"], a8: ["31", "36", "26"], a9: ["28", "25"], a10: ["19", "15"], a11: ["10", "06"], a12: ["09", "18"],
};

export const BanTin: React.FC<Moc> = (moc) => {
  useFont();
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const OFF = moc.moDau + moc.intro;
  const t = frame / fps + OFF;
  const g = (id: string) => moc.cau.find((c) => c.id === id) as Cau;

  // ảnh tin 1 nối liền nhau: ảnh đầu của câu bắt đầu đúng lúc câu bắt đầu, ảnh cuối kéo tới ảnh kế tiếp
  const shots: Shot[] = [];
  Object.entries(ANH_TIN1).forEach(([id, ds]) => {
    const c = g(id);
    ds.forEach((a, k) => {
      const bd = c.bd + ((c.kt - c.bd) * k) / ds.length;
      shots.push({ anh: a, bd: k === 0 && id === "a1" ? c.bd - 0.9 : bd, kt: 0, vao: "", dong: "" });
    });
  });
  shots.forEach((s, i) => {
    s.kt = i + 1 < shots.length ? shots[i + 1].bd : g("a13").bd;
    s.vao = VAO[i % VAO.length];
    s.dong = DONG[i % DONG.length];
  });

  const hetMo = g("a1").bd - 0.9, a13 = g("a13"), bdTin2 = g("b1").bd - 0.6, bdKet = g("k1").bd - 0.5;
  return (
    <AbsoluteFill style={{ backgroundColor: "#000" }}>
      {t < hetMo + 0.6 ? <DiemTin t={t} g={g} het={hetMo} /> : null}
      {t > hetMo - 0.6 && t < a13.bd + 0.6 ? shots.map((s, i) => <AnhCanh key={i} s={s} t={t} />) : null}
      <AnhBay t={t} bd={a13.bd} kt={bdTin2} anh={["05", "07", "23"]} />
      {t > bdTin2 - 0.6 && t < bdKet + 0.6 ? <Tin2 t={t} g={g} /> : null}
      {t > bdKet - 0.6 ? <KetChu t={t} g={g} /> : null}

      <BannerTin t={t} bd={g("a1").bd} kt={g("a2").kt} so="TIN 1" ten="ẤM ÁP NGÀY NHÀ GIÁO VIỆT NAM" phu="Kỷ niệm 44 năm Ngày Nhà giáo Việt Nam (20/11/1982 – 20/11/2026)" />
      <DinhVi t={t} bd={g("a3").bd} kt={g("a4").kt} dong1="Trường THCS và THPT Bình Phục Nhứt" dong2="Xã An Thạnh Thủy · 20/11/2026" />
      <SoDem t={t} bd={g("a5").bd} kt={g("a5").kt} so={16} nhan={"giáo viên\nđược khen thưởng"} />
      <TheVinhDanh t={t} bd={g("a6").bd} kt={g("a6").kt} />
      <DinhVi t={t} bd={g("a7").bd} kt={g("a9").kt} dong1="Trường Mầm non An Thạnh Thủy" dong2="Họp mặt kỷ niệm 44 năm Ngày Nhà giáo" />
      <BannerTin t={t} bd={g("b1").bd + 0.3} kt={g("b2").kt} so="TIN 2" ten="SẴN SÀNG CHO GIẢI BÓNG CHUYỀN NAM" phu="Khai mạc 7 giờ sáng 24/11/2026" />

      {[hetMo, a13.bd, bdTin2, bdKet].map((l, i) => <VetSang key={i} t={t} luc={l} />)}
      <PhuDe t={t} cau={moc.cau} />
    </AbsoluteFill>
  );
};

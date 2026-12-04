// Thẻ dự báo thời tiết 3 ngày cho bản tin ATT NEWS. Số liệu lấy thật bằng scripts/lay_thoi_tiet.py (Open-Meteo),
// mẫu chỉ dựng hình: 3 thẻ ngày mọc lần lượt, biểu tượng nắng/mưa vẽ bằng SVG có chuyển động, nhiệt độ đếm lên.
// Dòng `nguon` (nguồn + giờ cập nhật) luôn in lên hình — dự báo, không phải thời gian thực.
import React from "react";
import { AbsoluteFill, Easing, interpolate, useCurrentFrame, useVideoConfig } from "remotion";
import { z } from "zod";
import { coBan, FONT, FPS, LogoATT, MAU, NEN_NAVY, vaoRa } from "../chung";

const bieuTuong = z.enum(["nang", "may-nang", "may", "mua", "dong", "suong"]);

export const thoiTietSchema = coBan.extend({
  noi: z.string(),
  ngay: z
    .array(
      z.object({
        nhan: z.string(),
        troi: z.string(),
        bieuTuong,
        cao: z.number(),
        thap: z.number(),
        mua: z.number().min(0).max(100),
        gio: z.number().min(0),
      }),
    )
    .min(1)
    .max(3),
  nguon: z.string(),
});

const kep = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const muot = Easing.bezier(0.16, 1, 0.3, 1);

const MatTroi: React.FC<{ t: number; cx: number; cy: number; r: number }> = ({ t, cx, cy, r }) => (
  <g>
    <g transform={`rotate(${t * 20} ${cx} ${cy})`}>
      {Array.from({ length: 8 }, (_, i) => (
        <line
          key={i}
          x1={cx}
          y1={cy - r * 1.35}
          x2={cx}
          y2={cy - r * 1.75}
          stroke={MAU.vang}
          strokeWidth={r * 0.18}
          strokeLinecap="round"
          transform={`rotate(${i * 45} ${cx} ${cy})`}
        />
      ))}
    </g>
    <circle cx={cx} cy={cy} r={r} fill={MAU.vang} />
  </g>
);

const May: React.FC<{ x: number; y: number; s: number; mau?: string }> = ({ x, y, s, mau = "white" }) => (
  <g transform={`translate(${x} ${y}) scale(${s})`} fill={mau}>
    <circle cx={-28} cy={6} r={22} />
    <circle cx={0} cy={-8} r={30} />
    <circle cx={30} cy={6} r={22} />
    <rect x={-50} y={6} width={102} height={22} rx={11} />
  </g>
);

/** Hộp 200×200, tâm (100,100). `t` = giây kể từ khi thẻ hiện. */
const BieuTuong: React.FC<{ loai: z.infer<typeof bieuTuong>; t: number; co: number }> = ({ loai, t, co }) => {
  const troi = Math.sin(t * 1.4) * 6; // mây trôi nhẹ
  const giot = (lech: number) => ((t * 1.6 + lech) % 1) * 46;
  return (
    <svg width={co} height={co} viewBox="0 0 200 200">
      {loai === "nang" && <MatTroi t={t} cx={100} cy={100} r={42} />}
      {loai === "may-nang" && (
        <>
          <MatTroi t={t} cx={122} cy={72} r={32} />
          <May x={88 + troi} y={118} s={1.1} />
        </>
      )}
      {loai === "may" && (
        <>
          <May x={118 - troi} y={82} s={0.85} mau={MAU.xanhNhat} />
          <May x={88 + troi} y={112} s={1.15} />
        </>
      )}
      {(loai === "mua" || loai === "dong") && (
        <>
          {[60, 92, 124].map((x, i) => (
            <line
              key={x}
              x1={x}
              y1={128 + giot(i * 0.33)}
              x2={x - 6}
              y2={146 + giot(i * 0.33)}
              stroke={MAU.xanhNhat}
              strokeWidth={7}
              strokeLinecap="round"
              opacity={1 - giot(i * 0.33) / 46}
            />
          ))}
          <May x={96 + troi} y={92} s={1.2} mau={loai === "dong" ? "#B9C2D6" : "white"} />
          {loai === "dong" && (
            <polygon
              points="104,112 84,150 100,150 90,184 124,138 106,138 118,112"
              fill={MAU.vang}
              opacity={Math.sin(t * 9) > 0.6 ? 1 : 0.35}
            />
          )}
        </>
      )}
      {loai === "suong" && (
        <>
          <May x={100} y={78} s={1.05} />
          {[124, 146, 168].map((y, i) => (
            <line
              key={y}
              x1={40 + troi * (i % 2 ? 1 : -1)}
              y1={y}
              x2={160 + troi * (i % 2 ? 1 : -1)}
              y2={y}
              stroke={MAU.xanhNhat}
              strokeWidth={8}
              strokeLinecap="round"
              opacity={0.85 - i * 0.2}
            />
          ))}
        </>
      )}
    </svg>
  );
};

export const ThoiTiet: React.FC<z.infer<typeof thoiTietSchema>> = (p) => {
  const frame = useCurrentFrame();
  const { width, durationInFrames } = useVideoConfig();
  const doc = p.tiLe === "9:16";
  const s = width / (doc ? 1080 : 1920);
  const vaoTieuDe = interpolate(frame, [0.2 * FPS, 1.0 * FPS], [0, 1], { ...kep, easing: muot });

  return (
    <AbsoluteFill style={{ opacity: vaoRa(frame, durationInFrames, 0.4, 0.6), fontFamily: FONT, color: "white" }}>
      <AbsoluteFill style={{ background: NEN_NAVY }} />
      <div style={{ position: "absolute", top: 60 * s, right: (doc ? 60 : 80) * s }}>
        <LogoATT cao={70 * s} />
      </div>

      <div
        style={{
          position: "absolute",
          top: (doc ? 200 : 90) * s,
          left: (doc ? 70 : 120) * s,
          opacity: vaoTieuDe,
          transform: `translateX(${(1 - vaoTieuDe) * -60 * s}px)`,
        }}
      >
        <div style={{ fontSize: 40 * s, fontWeight: 700, letterSpacing: 6 * s, color: MAU.vang }}>
          DỰ BÁO THỜI TIẾT
        </div>
        <div style={{ fontSize: (doc ? 76 : 84) * s, fontWeight: 700, marginTop: 6 * s }}>{p.noi}</div>
        <div style={{ width: 160 * s, height: 8 * s, background: MAU.vang, marginTop: 18 * s, borderRadius: 4 * s }} />
      </div>

      <div
        style={{
          position: "absolute",
          left: (doc ? 70 : 120) * s,
          right: (doc ? 70 : 120) * s,
          top: (doc ? 520 : 360) * s,
          display: "flex",
          flexDirection: doc ? "column" : "row",
          gap: (doc ? 36 : 40) * s,
        }}
      >
        {p.ngay.map((n, i) => {
          const batDau = (1.0 + i * 0.45) * FPS;
          const vao = interpolate(frame, [batDau, batDau + 0.8 * FPS], [0, 1], { ...kep, easing: muot });
          const t = Math.max(0, (frame - batDau) / FPS);
          const dem = (so: number) =>
            Math.round(interpolate(frame, [batDau + 0.3 * FPS, batDau + 1.5 * FPS], [0, so], { ...kep, easing: muot }));
          const thanhMua = interpolate(frame, [batDau + 0.5 * FPS, batDau + 1.7 * FPS], [0, n.mua / 100], {
            ...kep,
            easing: muot,
          });
          return (
            <div
              key={i}
              style={{
                flex: 1,
                opacity: vao,
                transform: `translateY(${(1 - vao) * 80 * s}px)`,
                background: "rgba(255,255,255,0.08)",
                border: `${2 * s}px solid rgba(255,255,255,0.18)`,
                borderTop: `${8 * s}px solid ${i === 0 ? MAU.vang : MAU.xanhNhat}`,
                borderRadius: 24 * s,
                padding: `${(doc ? 26 : 34) * s}px ${(doc ? 40 : 36) * s}px`,
                display: "flex",
                flexDirection: doc ? "row" : "column",
                alignItems: "center",
                gap: (doc ? 30 : 8) * s,
              }}
            >
              <BieuTuong loai={n.bieuTuong} t={t} co={(doc ? 190 : 210) * s} />
              <div style={{ flex: 1, display: "flex", flexDirection: "column", alignItems: doc ? "flex-start" : "center" }}>
                <div style={{ fontSize: 40 * s, fontWeight: 700, color: i === 0 ? MAU.vang : "white" }}>{n.nhan}</div>
                <div style={{ fontSize: 32 * s, color: MAU.xanhNhat, marginTop: 6 * s }}>{n.troi}</div>
                <div style={{ fontSize: 86 * s, fontWeight: 700, marginTop: 10 * s, whiteSpace: "nowrap" }}>
                  {dem(n.thap)}°<span style={{ color: MAU.xanhNhat, fontWeight: 400 }}> – </span>
                  {dem(n.cao)}°C
                </div>
                <div style={{ width: (doc ? 520 : 400) * s, marginTop: 14 * s }}>
                  <div style={{ display: "flex", justifyContent: "space-between", fontSize: 30 * s }}>
                    <span>Khả năng mưa</span>
                    <span style={{ fontWeight: 700 }}>{dem(n.mua)}%</span>
                  </div>
                  <div
                    style={{
                      height: 12 * s,
                      marginTop: 8 * s,
                      background: "rgba(255,255,255,0.15)",
                      borderRadius: 6 * s,
                      overflow: "hidden",
                    }}
                  >
                    <div style={{ width: `${thanhMua * 100}%`, height: "100%", background: MAU.xanhNhat }} />
                  </div>
                  <div style={{ fontSize: 30 * s, marginTop: 12 * s }}>
                    Gió mạnh nhất <b>{dem(n.gio)} km/h</b>
                  </div>
                </div>
              </div>
            </div>
          );
        })}
      </div>

      <div
        style={{
          position: "absolute",
          left: (doc ? 70 : 120) * s,
          bottom: (doc ? 140 : 60) * s,
          fontSize: 26 * s,
          color: MAU.xanhNhat,
          opacity: interpolate(frame, [2.4 * FPS, 3.2 * FPS], [0, 0.9], kep),
        }}
      >
        {p.nguon}
      </div>
    </AbsoluteFill>
  );
};

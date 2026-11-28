import React, { createContext, useContext } from "react";
import { Easing, interpolate, useCurrentFrame } from "remotion";
import { theme } from "../theme";

/** مفتاح كاميرا: أي نقطة من العالم في منتصف الكادر، وكم عرض العالم الظاهر */
export type CamKey = { f: number; x: number; y: number; w: number };
export type CamState = { x: number; y: number; w: number; scale: number };

const ease = Easing.bezier(0.65, 0, 0.35, 1);

export const cameraAt = (keys: CamKey[], frame: number): CamState => {
  const opt = { easing: ease, extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
  // نستخدم استيفاء متتابع بين كل مفتاحين بتسهيل ناعم
  let i = 0;
  while (i < keys.length - 2 && frame > keys[i + 1].f) i++;
  const a = keys[i];
  const b = keys[Math.min(i + 1, keys.length - 1)];
  const range: [number, number] = a.f === b.f ? [a.f, a.f + 1] : [a.f, b.f];
  const x = interpolate(frame, range, [a.x, b.x], opt);
  const y = interpolate(frame, range, [a.y, b.y], opt);
  // التكبير يُستوفى لوغاريتمياً حتى يبدو الزوم طبيعياً
  const w = Math.exp(interpolate(frame, range, [Math.log(a.w), Math.log(b.w)], opt));
  return { x, y, w, scale: theme.format.width / w };
};

const CamCtx = createContext<CamState>({ x: 0, y: 0, w: 1080, scale: 1 });
export const useCamera = () => useContext(CamCtx);

/**
 * كاميرا عالم واحدة متصلة (بدون قطعات داخل اللوحة) مع ضبابية حركة خفيفة
 * تتناسب مع سرعة الكاميرا وضبابية زوم عند التكبير السريع.
 */
export const WorldCamera: React.FC<{ keys: CamKey[]; children: React.ReactNode }> = ({
  keys,
  children,
}) => {
  const frame = useCurrentFrame();
  const cam = cameraAt(keys, frame);
  const prev = cameraAt(keys, frame - 1);
  const speed = Math.hypot(cam.x - prev.x, cam.y - prev.y) * cam.scale; // px/إطار على الشاشة
  const zoomSpeed = Math.abs(Math.log(cam.w / prev.w)) * 100;
  const blur = Math.min(5, speed * 0.05 + zoomSpeed * 0.6);

  return (
    <CamCtx.Provider value={cam}>
      <div style={{ position: "absolute", inset: 0, overflow: "hidden", filter: blur > 0.3 ? `blur(${blur.toFixed(2)}px)` : undefined }}>
        {children}
      </div>
    </CamCtx.Provider>
  );
};

/** طبقة بارالاكس: الخلفية 0.92، الأوراق 1، المقدمة القريبة من العدسة 1.2 */
export const Layer: React.FC<{ parallax: number; children: React.ReactNode; style?: React.CSSProperties }> = ({
  parallax,
  children,
  style,
}) => {
  const cam = useCamera();
  const s = cam.scale * (parallax > 1 ? parallax : 1);
  const { width, height } = theme.format;
  return (
    <div
      style={{
        position: "absolute",
        left: 0,
        top: 0,
        width: 0,
        height: 0,
        transform: `translate(${width / 2}px, ${height / 2}px) scale(${s}) translate(${-cam.x * parallax}px, ${-cam.y * parallax}px)`,
        transformOrigin: "0 0",
        ...style,
      }}
    >
      {children}
    </div>
  );
};

/** مجموعة أدلة: تخرج عن التركيز قليلاً عندما تكون على طرف الكادر */
export const Group: React.FC<{ cx: number; cy: number; children: React.ReactNode }> = ({ cx, cy, children }) => {
  const cam = useCamera();
  const d = Math.hypot((cx - cam.x) / cam.w, ((cy - cam.y) / cam.w) * 0.6);
  const px = interpolate(d, [0.42, 0.85], [0, 3.5], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return <div style={{ filter: px > 0.2 ? `blur(${(px / cam.scale).toFixed(2)}px)` : undefined }}>{children}</div>;
};

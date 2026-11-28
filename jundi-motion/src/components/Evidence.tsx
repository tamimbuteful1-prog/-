import React from "react";
import { Easing, interpolate, random, spring, useCurrentFrame, useVideoConfig } from "remotion";
import QRCode from "qrcode";
import { theme } from "../theme";

const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;

/** دبوس معدني: لمعة أعلى اليسار وظل خاص به */
export const Pin: React.FC<{ x: number; y: number; at: number; size?: number }> = ({ x, y, at, size = 38 }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  if (frame < at) return null;
  const p = spring({ frame: frame - at, fps, config: { damping: 14, stiffness: 260 } });
  const s = interpolate(p, [0, 1], [1.8, 1]);
  const h = interpolate(p, [0, 1], [26, 6]); // ارتفاع الدبوس عن الورقة → طول الظل
  return (
    <div style={{ position: "absolute", left: x - size / 2, top: y - size / 2, width: size, height: size }}>
      <div
        style={{
          position: "absolute",
          left: h * 0.8,
          top: h,
          width: size,
          height: size,
          borderRadius: "50%",
          background: "rgba(0,0,0,0.5)",
          filter: `blur(${3 + h * 0.25}px)`,
        }}
      />
      <div
        style={{
          position: "absolute",
          inset: 0,
          borderRadius: "50%",
          transform: `scale(${s})`,
          background:
            "radial-gradient(circle at 32% 28%, #ffffff 0%, #e4e7ea 14%, #a1a8ae 45%, #5b6268 75%, #2f3438 100%)",
          boxShadow: "inset -2px -3px 4px rgba(0,0,0,0.35)",
        }}
      />
    </div>
  );
};

/** خيط قطني متدلٍّ (منحنى بيزييه) يُرسم مع تقدّم القصة */
export const Thread: React.FC<{
  from: [number, number];
  to: [number, number];
  start: number;
  end: number;
  sag?: number;
}> = ({ from, to, start, end, sag = 0.18 }) => {
  const frame = useCurrentFrame();
  const p = interpolate(frame, [start, end], [0, 1], { ...clamp, easing: Easing.inOut(Easing.cubic) });
  if (p <= 0) return null;
  const [x1, y1] = from;
  const [x2, y2] = to;
  const len = Math.hypot(x2 - x1, y2 - y1);
  const mx = (x1 + x2) / 2;
  const my = (y1 + y2) / 2 + len * sag;
  const d = `M ${x1} ${y1} Q ${mx} ${my} ${x2} ${y2}`;
  const minX = Math.min(x1, x2, mx) - 60;
  const minY = Math.min(y1, y2, my) - 60;
  const W = Math.max(x1, x2, mx) - minX + 120;
  const H = Math.max(y1, y2, my) - minY + 120;
  const dash = { pathLength: 1, strokeDasharray: 1, strokeDashoffset: 1 - p } as const;
  return (
    <svg
      width={W}
      height={H}
      viewBox={`${minX} ${minY} ${W} ${H}`}
      style={{ position: "absolute", left: minX, top: minY, overflow: "visible" }}
    >
      <g fill="none" strokeLinecap="round">
        <path d={d} stroke="rgba(0,0,0,0.35)" strokeWidth={9} transform="translate(14 22)" style={{ filter: "blur(6px)" }} {...dash} />
        <path d={d} stroke="rgba(0,0,0,0.5)" strokeWidth={6} transform="translate(4 6)" style={{ filter: "blur(2px)" }} {...dash} />
        <path d={d} stroke={theme.colors.thread} strokeWidth={6} {...dash} />
        <path
          d={d}
          stroke="rgba(255,220,210,0.28)"
          strokeWidth={1.6}
          transform="translate(-1 -1.5)"
          pathLength={1}
          strokeDasharray="0.006 0.004"
          opacity={interpolate(p, [0.85, 1], [0, 1], clamp)}
        />
      </g>
    </svg>
  );
};

/** دائرة بالقلم الأحمر مرسومة باليد حول كلمة */
export const RedCircle: React.FC<{
  x: number;
  y: number;
  w: number;
  h: number;
  start: number;
  dur?: number;
  seed?: string;
}> = ({ x, y, w, h, start, dur = 18, seed = "c" }) => {
  const frame = useCurrentFrame();
  const p = interpolate(frame, [start, start + dur], [0, 1], { ...clamp, easing: Easing.out(Easing.quad) });
  if (p <= 0) return null;
  const pts: string[] = [];
  const steps = 64;
  const a0 = -2.4;
  for (let i = 0; i <= steps; i++) {
    const a = a0 + (i / steps) * Math.PI * 2.18;
    const wob = 1 + (random(`${seed}${Math.floor(i / 8)}`) - 0.5) * 0.06 + (i / steps) * 0.07;
    pts.push(`${(w / 2) * (1 + Math.cos(a) * wob)},${(h / 2) * (1 + Math.sin(a) * wob)}`);
  }
  return (
    <svg
      width={w}
      height={h}
      style={{ position: "absolute", left: x, top: y, overflow: "visible", mixBlendMode: "multiply" }}
    >
      <polyline
        points={pts.join(" ")}
        fill="none"
        stroke={theme.colors.redPen}
        strokeWidth={8}
        strokeLinecap="round"
        strokeLinejoin="round"
        pathLength={1}
        strokeDasharray={1}
        strokeDashoffset={1 - p}
        opacity={0.88}
        filter="url(#inkRough)"
      />
    </svg>
  );
};

/** ختم مطاطي بإطار، يُضرب (تصغير + دوران) */
export const Stamp: React.FC<{ x: number; y: number; at: number; text: string; rotate?: number; size?: number }> = ({
  x,
  y,
  at,
  text,
  rotate = -10,
  size = 110,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  if (frame < at) return null;
  const p = spring({ frame: frame - at, fps, config: { damping: 18, stiffness: 320 } });
  const s = interpolate(p, [0, 1], [2.3, 1]);
  const r = interpolate(p, [0, 1], [rotate - 14, rotate]);
  const o = interpolate(frame - at, [0, 3], [0, 0.9], clamp);
  return (
    <div
      style={{
        position: "absolute",
        left: x,
        top: y,
        transform: `translate(-50%,-50%) rotate(${r}deg) scale(${s})`,
        opacity: o,
        mixBlendMode: "multiply",
      }}
    >
      <svg width={size * 4.2} height={size * 1.9} style={{ overflow: "visible" }}>
        <g filter="url(#stampRough)">
          <rect x={6} y={6} width={size * 4.2 - 12} height={size * 1.9 - 12} rx={18} fill="none" stroke={theme.colors.redPen} strokeWidth={10} />
          <rect x={22} y={22} width={size * 4.2 - 44} height={size * 1.9 - 44} rx={10} fill="none" stroke={theme.colors.redPen} strokeWidth={4} />
          <text
            x="50%"
            y="54%"
            textAnchor="middle"
            dominantBaseline="middle"
            fill={theme.colors.redPen}
            style={{ font: `800 ${size}px ${theme.fonts.heading}` }}
          >
            {text}
          </text>
        </g>
      </svg>
    </div>
  );
};

/** ظهور نص بالحبر كلمة كلمة (كلمات كاملة حتى لا تنكسر الحروف المتصلة). استخدم " | " لسطر جديد */
export const InkText: React.FC<{
  text: string;
  start: number;
  size: number;
  font?: "heading" | "body";
  weight?: number;
  color?: string;
  lineHeight?: number;
  style?: React.CSSProperties;
}> = ({ text, start, size, font = "heading", weight = 800, color = theme.colors.ink, lineHeight = 1.25, style }) => {
  const frame = useCurrentFrame();
  const words = text.split(" ");
  return (
    <div
      style={{
        direction: "rtl",
        fontFamily: theme.fonts[font],
        fontWeight: weight,
        fontSize: size,
        lineHeight,
        color,
        ...style,
      }}
    >
      {words.map((w, i) => {
        if (w === "|") return <br key={i} />;
        const t = frame - (start + i * theme.motion.wordStagger);
        const p = interpolate(t, [0, 9], [0, 1], { ...clamp, easing: Easing.out(Easing.cubic) });
        return (
          <span
            key={i}
            style={{
              display: "inline-block",
              opacity: p * 0.94,
              filter: `blur(${(1 - p) * 6}px)`,
              transform: `translateY(${(1 - p) * 10}px)`,
              marginInlineEnd: "0.25em",
            }}
          >
            {w}
          </span>
        );
      })}
    </div>
  );
};

/** خط يد (رقعة) يُكشف من اليمين إلى اليسار كأنه يُكتب */
export const Handwriting: React.FC<{ text: string; start: number; dur?: number; size?: number; style?: React.CSSProperties }> = ({
  text,
  start,
  dur = 26,
  size = 86,
  style,
}) => {
  const frame = useCurrentFrame();
  const p = interpolate(frame, [start, start + dur], [0, 1], clamp);
  return (
    <div
      style={{
        direction: "rtl",
        fontFamily: theme.fonts.hand,
        fontWeight: 700,
        fontSize: size,
        lineHeight: 1.4,
        color: theme.colors.hand,
        clipPath: `inset(-20% 0 -20% ${(1 - p) * 100}%)`,
        mixBlendMode: "multiply",
        ...style,
      }}
    >
      {text}
    </div>
  );
};

/** رمز QR مرسوم كمربعات حبر */
export const QR: React.FC<{ url: string; size: number }> = ({ url, size }) => {
  const qr = QRCode.create(url, { errorCorrectionLevel: "M" });
  const n = qr.modules.size;
  const cell = size / n;
  const rects: React.ReactNode[] = [];
  for (let r = 0; r < n; r++)
    for (let c = 0; c < n; c++)
      if (qr.modules.get(r, c)) rects.push(<rect key={`${r}-${c}`} x={c * cell} y={r * cell} width={cell + 0.4} height={cell + 0.4} />);
  return (
    <svg width={size} height={size} style={{ mixBlendMode: "multiply" }}>
      <g fill={theme.colors.ink} opacity={0.92}>
        {rects}
      </g>
    </svg>
  );
};

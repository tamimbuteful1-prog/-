import React from "react";
import { interpolate, random, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { theme } from "../theme";

type Variant = "a4" | "torn" | "note";

const tornPolygon = (seed: string) => {
  // حواف ممزقة غير منتظمة
  const pts: string[] = [];
  const n = 18;
  for (let i = 0; i <= n; i++) pts.push(`${(i / n) * 100}% ${random(`${seed}t${i}`) * 3.2}%`);
  for (let i = 0; i <= n; i++) pts.push(`${100 - random(`${seed}r${i}`) * 2.6}% ${(i / n) * 100}%`);
  for (let i = n; i >= 0; i--) pts.push(`${(i / n) * 100}% ${100 - random(`${seed}b${i}`) * 3.6}%`);
  for (let i = n; i >= 0; i--) pts.push(`${random(`${seed}l${i}`) * 2.4}% ${(i / n) * 100}%`);
  return `polygon(${pts.join(",")})`;
};

/**
 * ورقة حقيقية: رمادي دافئ، حبيبات ثابتة، طيّتان قطريتان باهتتان، تدرّج ضوء خفيف،
 * ظل بمستويين. تهبط من الأعلى وتستقر بتجاوز بسيط.
 */
export const Paper: React.FC<{
  x: number;
  y: number;
  w: number;
  h: number;
  rotate?: number;
  variant?: Variant;
  dropAt: number;
  seed?: string;
  padding?: number;
  children?: React.ReactNode;
}> = ({ x, y, w, h, rotate = 0, variant = "a4", dropAt, seed = "p", padding = 70, children }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame - dropAt;
  if (t < 0) return null;

  const p = spring({ frame: t, fps, config: theme.motion.paperDrop });
  const lift = Math.max(0, 1 - p); // يمكن أن يصبح سالباً قليلاً عند التجاوز
  const settle = 1 - p; // للتجاوز
  const opacity = interpolate(t, [0, 5], [0, 1], { extrapolateRight: "clamp" });

  const fold = variant === "a4" ? 90 : 0;
  const clip =
    variant === "torn"
      ? tornPolygon(seed)
      : variant === "a4"
        ? `polygon(0 0, calc(100% - ${fold}px) 0, 100% ${fold}px, 100% 100%, 0 100%)`
        : undefined;
  const base = variant === "note" ? theme.colors.note : theme.colors.paper;

  return (
    <div
      style={{
        position: "absolute",
        left: x,
        top: y,
        width: w,
        height: h,
        opacity,
        transform: `translateY(${settle * -260}px) rotate(${rotate + settle * 7}deg) scale(${1 + lift * 0.14})`,
        filter: lift > 0.02 ? theme.shadows.lifted(lift) : theme.shadows.resting,
      }}
    >
      <div
        style={{
          position: "absolute",
          inset: 0,
          clipPath: clip,
          background: [
            // طيّتان قطريتان باهتتان
            "linear-gradient(118deg, transparent 47.6%, rgba(0,0,0,0.07) 48.2%, rgba(255,255,255,0.16) 48.8%, transparent 49.6%)",
            "linear-gradient(32deg, transparent 61.4%, rgba(0,0,0,0.06) 62%, rgba(255,255,255,0.13) 62.6%, transparent 63.4%)",
            // تدرّج ضوء
            "linear-gradient(140deg, rgba(255,255,255,0.2) 0%, rgba(255,255,255,0) 45%, rgba(0,0,0,0.1) 100%)",
            base,
          ].join(","),
          overflow: "hidden",
        }}
      >
        <svg width={w} height={h} style={{ position: "absolute", inset: 0, mixBlendMode: "multiply" }}>
          <rect width={w} height={h} filter="url(#paperFibers)" opacity={0.5} />
          <rect width={w} height={h} filter="url(#paperGrain)" opacity={0.45} />
        </svg>
        <div
          style={{
            position: "absolute",
            inset: 0,
            padding,
            boxSizing: "border-box",
            direction: "rtl",
            color: theme.colors.ink,
          }}
        >
          {children}
        </div>
      </div>
      {variant === "a4" && (
        // الزاوية المطوية (ظهر الورقة)
        <div
          style={{
            position: "absolute",
            right: 0,
            top: 0,
            width: fold,
            height: fold,
            clipPath: "polygon(0 0, 0 100%, 100% 100%)",
            background: "linear-gradient(225deg, #b3b0a4 0%, #d6d3c8 60%, #c2bfb3 100%)",
            filter: "drop-shadow(-3px 4px 4px rgba(0,0,0,0.35))",
          }}
        />
      )}
    </div>
  );
};

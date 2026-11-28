import React from "react";
import { random } from "remotion";
import { theme } from "../theme";

/** فلاتر SVG مشتركة (حبيبات الورق، نسيج اللوحة، خشونة الحبر) — تُعرَّف مرة واحدة */
export const SvgDefs: React.FC = () => (
  <svg width={0} height={0} style={{ position: "absolute" }}>
    <defs>
      <filter id="paperGrain" x="0" y="0" width="100%" height="100%">
        <feTurbulence type="fractalNoise" baseFrequency="0.85" numOctaves={3} seed={7} />
        <feColorMatrix values="0 0 0 0 0.2  0 0 0 0 0.18  0 0 0 0 0.15  0 0 0 -1.1 0.75" />
      </filter>
      <filter id="paperFibers" x="0" y="0" width="100%" height="100%">
        <feTurbulence type="fractalNoise" baseFrequency="0.012 0.04" numOctaves={4} seed={3} />
        <feColorMatrix values="0 0 0 0 0.3  0 0 0 0 0.28  0 0 0 0 0.24  0 0 0 0.9 -0.35" />
      </filter>
      <filter id="fabric" x="0" y="0" width="100%" height="100%">
        <feTurbulence type="fractalNoise" baseFrequency="1.6 0.9" numOctaves={2} seed={11} />
        <feColorMatrix values="0 0 0 0 0.75  0 0 0 0 0.8  0 0 0 0 0.85  0 0 0 0.55 -0.12" />
      </filter>
      <filter id="cork" x="0" y="0" width="100%" height="100%">
        <feTurbulence type="fractalNoise" baseFrequency="0.035" numOctaves={5} seed={21} />
        <feColorMatrix values="0 0 0 0 0.05  0 0 0 0 0.07  0 0 0 0 0.09  0 0 0 1.4 -0.45" />
      </filter>
      <filter id="inkRough">
        <feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves={2} seed={4} result="n" />
        <feDisplacementMap in="SourceGraphic" in2="n" scale={2.2} />
      </filter>
      <filter id="stampRough">
        <feTurbulence type="fractalNoise" baseFrequency="0.55" numOctaves={3} seed={9} result="n" />
        <feColorMatrix in="n" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 -2.4 1.55" result="m" />
        <feComposite in="SourceGraphic" in2="m" operator="in" />
      </filter>
    </defs>
  </svg>
);

/** مقتطفات ورق قديمة باهتة (~13%) على اللوحة */
const Ghost: React.FC<{ x: number; y: number; w: number; h: number; r: number; seed: number }> = ({ x, y, w, h, r, seed }) => (
  <div
    style={{
      position: "absolute",
      left: x,
      top: y,
      width: w,
      height: h,
      transform: `rotate(${r}deg)`,
      background: theme.colors.paper,
      opacity: 0.13,
      padding: 40,
      boxSizing: "border-box",
    }}
  >
    {Array.from({ length: Math.floor(h / 46) }).map((_, i) => (
      <div
        key={i}
        style={{
          height: 12,
          marginBottom: 34,
          marginInlineStart: i % 5 === 0 ? 0 : random(`g${seed}${i}`) * 60,
          width: `${55 + random(`w${seed}${i}`) * 45}%`,
          background: theme.colors.ink,
          opacity: 0.7,
        }}
      />
    ))}
  </div>
);

export const Board: React.FC<{ x: number; y: number; w: number; h: number }> = ({ x, y, w, h }) => {
  const ghosts = [
    { x: 1450, y: 300, w: 620, h: 820, r: 6 },
    { x: -150, y: 1650, w: 700, h: 560, r: -4 },
    { x: 2750, y: 1050, w: 540, h: 760, r: -8 },
    { x: 1900, y: 2450, w: 760, h: 600, r: 3 },
    { x: 150, y: 3350, w: 680, h: 900, r: 5 },
    { x: 3100, y: 3000, w: 600, h: 700, r: -3 },
    { x: 400, y: -200, w: 500, h: 520, r: -6 },
  ];
  return (
    <div style={{ position: "absolute", left: x, top: y, width: w, height: h, overflow: "hidden" }}>
      <div
        style={{
          position: "absolute",
          inset: 0,
          background: `radial-gradient(ellipse at 40% 35%, ${theme.colors.board} 0%, ${theme.colors.boardDeep} 85%)`,
        }}
      />
      <svg width={w} height={h} style={{ position: "absolute", inset: 0 }}>
        <rect width={w} height={h} filter="url(#cork)" />
        <rect width={w} height={h} filter="url(#fabric)" opacity={0.35} />
      </svg>
      <div style={{ position: "absolute", left: -x, top: -y }}>
        {ghosts.map((g, i) => (
          <Ghost key={i} {...g} seed={i} />
        ))}
        {/* علامات رصاص خفيفة: دوائر، أسهم، X */}
        <svg width={5000} height={5200} style={{ position: "absolute", left: 0, top: 0 }}>
          <g stroke="rgba(205,212,218,0.13)" strokeWidth={5} fill="none" strokeLinecap="round">
            <ellipse cx={1700} cy={1250} rx={210} ry={130} transform="rotate(-12 1700 1250)" />
            <path d="M 450 2150 q 260 -90 520 20 m -60 -60 l 60 60 l -80 30" />
            <path d="M 2700 2350 l 120 120 m 0 -120 l -120 120" />
            <ellipse cx={2950} cy={4100} rx={260} ry={150} transform="rotate(8 2950 4100)" />
            <path d="M 600 3100 q 300 160 650 40 m -70 -55 l 70 55 l -90 25" />
            <path d="M 3200 700 l 100 100 m 0 -100 l -100 100" />
          </g>
        </svg>
      </div>
    </div>
  );
};

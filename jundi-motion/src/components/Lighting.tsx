import React from "react";
import { useCurrentFrame } from "remotion";
import { theme } from "../theme";

/**
 * إضاءة سينمائية فوق كل شيء:
 * - ضوء انتباه ضيّق (عتمة شعاعية حول مركز الكادر)
 * - ضوء رئيسي بارد خفيف من الأعلى يساراً
 * - بقعة كهرمانية دافئة للحظات الإيجابية (warm من 0 إلى 1)
 * - فينييت نهائي ≤ 20% + حبيبات فيلم متحركة
 */
export const Lighting: React.FC<{ warm?: number }> = ({ warm = 0 }) => {
  const frame = useCurrentFrame();
  const { width, height } = theme.format;
  return (
    <div style={{ position: "absolute", inset: 0, pointerEvents: "none" }}>
      <div
        style={{
          position: "absolute",
          inset: 0,
          background:
            "radial-gradient(ellipse 62% 44% at 50% 48%, rgba(0,0,0,0) 0%, rgba(0,0,0,0) 45%, rgba(8,12,16,0.55) 100%)",
        }}
      />
      <div
        style={{
          position: "absolute",
          inset: 0,
          mixBlendMode: "soft-light",
          background: "radial-gradient(ellipse 80% 60% at 22% 12%, rgba(150,185,220,0.45) 0%, rgba(150,185,220,0) 70%)",
        }}
      />
      <div
        style={{
          position: "absolute",
          inset: 0,
          opacity: warm,
          mixBlendMode: "soft-light",
          background: "radial-gradient(ellipse 55% 40% at 55% 52%, rgba(255,176,90,0.85) 0%, rgba(255,150,70,0) 75%)",
        }}
      />
      <div
        style={{
          position: "absolute",
          inset: 0,
          boxShadow: `inset 0 0 ${width * 0.35}px rgba(0,0,0,${theme.motion.vignette})`,
        }}
      />
      <svg width={width} height={height} style={{ position: "absolute", inset: 0, mixBlendMode: "overlay", opacity: 0.22 }}>
        <filter id="filmGrain">
          <feTurbulence type="fractalNoise" baseFrequency="0.95" numOctaves={1} seed={frame % 12} />
          <feColorMatrix type="saturate" values="0" />
        </filter>
        <rect width={width} height={height} filter="url(#filmGrain)" />
      </svg>
    </div>
  );
};

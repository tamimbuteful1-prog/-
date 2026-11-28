/**
 * ثيم مبادرة جندي على الحدود الرقمية
 * كل الألوان والخطوط والحركات تُقرأ من هنا فقط — لا تكتب ألواناً يدوياً في المشاهد.
 */
export const theme = {
  format: { width: 1080, height: 1920, fps: 30 },

  colors: {
    // لوحة الألوان (للطبقات والبطاقات الختامية والصفحات) — ممنوع الأصفر
    navy: "#1E252C", // كحلي فحمي
    charcoal: "#15191D", // أسود فحمي
    brick: "#B53539", // أحمر قرميدي
    ivory: "#EAE4D6", // أبيض عاجي
    warmGrey: "#A19B90", // رمادي دافئ

    // مواد اللوحة
    board: "#2A333B",
    boardDeep: "#182027",
    paper: "#CBC9BE",
    note: "#D8D5C9",
    ink: "#18242B", // حبر النص
    hand: "#344B71", // خط اليد
    redPen: "#9E2F2C", // قلم أحمر / أختام
    thread: "#7B3435", // خيط قطني
  },

  fonts: {
    heading: "Cairo", // 800
    body: "IBM Plex Sans Arabic", // 400–600
    hand: "Aref Ruqaa", // 700
  },

  // لغة الحركة
  motion: {
    paperDrop: { damping: 11, mass: 0.9, stiffness: 120 }, // هبوط مع تجاوز بسيط
    pinDelay: 14, // إطارات بين هبوط الورقة وتثبيتها
    wordStagger: 5, // إطارات بين كل كلمة
    parallax: { background: 0.92, paper: 1, foreground: 1.2 },
    foregroundBlur: 7,
    vignette: 0.2, // ≤ 20%
  },

  shadows: {
    resting:
      "drop-shadow(2px 3px 2px rgba(0,0,0,0.55)) drop-shadow(14px 24px 26px rgba(0,0,0,0.38))",
    lifted: (k: number) =>
      `drop-shadow(${2 + 10 * k}px ${3 + 16 * k}px ${2 + 10 * k}px rgba(0,0,0,${0.55 - 0.2 * k})) drop-shadow(${14 + 30 * k}px ${24 + 50 * k}px ${26 + 40 * k}px rgba(0,0,0,${0.38 - 0.1 * k}))`,
  },
} as const;

export type Theme = typeof theme;

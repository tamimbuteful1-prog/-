import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { theme } from "../theme";
import { CamKey, Group, Layer, WorldCamera } from "../components/Camera";
import { Board, SvgDefs } from "../components/Board";
import { Paper } from "../components/Paper";
import { Handwriting, InkText, Pin, QR, RedCircle, Stamp, Thread } from "../components/Evidence";
import { Lighting } from "../components/Lighting";

/**
 * مشهد تجريبي (15 ثانية): لوحة تحقيق تتنقّل فيها كاميرا واحدة بين ثلاث مجموعات أدلة
 * ثم البطاقة الختامية (المبادرة + QR منصة معيار) على نفس اللوحة.
 *
 * لإضافة التعليق الصوتي والموسيقى ضع الملفات في public/ ثم أضف:
 *   <Audio src={staticFile("vo.mp3")} />
 *   <Audio src={staticFile("music.mp3")} volume={(f) => (voiceActive(f) ? 0.12 : 0.3)} />
 *   <Sequence from={22}><Audio src={staticFile("sfx/pin.wav")} volume={0.5} /></Sequence>
 */

// كاميرا العالم: نقطة المنتصف + عرض العالم الظاهر
const CAMERA: CamKey[] = [
  { f: 0, x: 960, y: 860, w: 1500 },
  { f: 30, x: 920, y: 900, w: 1280 },
  { f: 108, x: 950, y: 960, w: 1320 },
  { f: 150, x: 2290, y: 1700, w: 1260 },
  { f: 212, x: 2300, y: 1720, w: 1180 },
  { f: 252, x: 1160, y: 2740, w: 1300 },
  { f: 328, x: 1170, y: 2780, w: 1180 },
  { f: 374, x: 2270, y: 3560, w: 1400 },
  { f: 450, x: 2270, y: 3600, w: 1230 },
];

// مواقع الدبابيس (إحداثيات العالم) — الخيوط تربط بينها
const PIN = {
  a: [900, 448] as [number, number],
  b: [2310, 1462] as [number, number],
  c: [1150, 2442] as [number, number],
  end: [2250, 3192] as [number, number],
};

const label: React.CSSProperties = {
  fontFamily: theme.fonts.body,
  fontWeight: 600,
  fontSize: 30,
  letterSpacing: 1,
  opacity: 0.6,
  marginBottom: 18,
};

/** قصاصات قريبة من العدسة تعبر الكادر أثناء حركة الكاميرا */
const Foreground: React.FC = () => (
  <Layer parallax={theme.motion.parallax.foreground} style={{ filter: `blur(${theme.motion.foregroundBlur}px)`, opacity: 0.8 }}>
    <Paper x={1860} y={1470} w={520} h={300} rotate={-14} variant="torn" dropAt={-100} seed="fg1" />
    <Thread from={[1500, 1250]} to={[2500, 1900]} start={-10} end={-5} sag={0.05} />
    <Paper x={1980} y={2620} w={460} h={280} rotate={9} variant="torn" dropAt={-100} seed="fg2" />
    <Paper x={1920} y={3700} w={560} h={320} rotate={-6} variant="torn" dropAt={-100} seed="fg3" />
  </Layer>
);

export const JundiDemo: React.FC = () => {
  const frame = useCurrentFrame();
  const warm = interpolate(frame, [292, 318, 338, 360], [0, 0.75, 0.75, 0.25], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  return (
    <AbsoluteFill style={{ backgroundColor: theme.colors.charcoal }}>
      <SvgDefs />
      <WorldCamera keys={CAMERA}>
        {/* الخلفية: اللوحة */}
        <Layer parallax={theme.motion.parallax.background}>
          <Board x={-1500} y={-1500} w={6400} h={7200} />
        </Layer>

        {/* الأوراق والأدلة */}
        <Layer parallax={theme.motion.parallax.paper}>
          {/* ── المجموعة A ── */}
          <Group cx={900} cy={900}>
            <Paper x={520} y={400} w={760} h={980} rotate={-2.5} dropAt={6} seed="a">
              <div style={label}>ملف ٠١ — الانتباه</div>
              <InkText text="عقلك فيه | ثغرة" start={26} size={134} />
              <InkText
                text="كل يوم تمرّ عليك آلاف الرسائل المصمَّمة لتتخطّى تفكيرك وتصل مباشرة إلى قرارك."
                start={52}
                size={46}
                font="body"
                weight={600}
                lineHeight={1.6}
                style={{ marginTop: 40 }}
              />
              <RedCircle x={330} y={432} w={390} h={200} start={64} seed="ca" />
            </Paper>
            <Paper x={1150} y={1270} w={420} h={360} rotate={5} variant="note" dropAt={80} seed="n1" padding={50}>
              <Handwriting text="والمعلن يعرفها" start={98} size={70} style={{ marginTop: 60 }} />
            </Paper>
          </Group>

          {/* ── المجموعة B ── */}
          <Group cx={2300} cy={1750}>
            <Paper x={1880} y={1420} w={860} h={660} rotate={3} variant="torn" dropAt={136} seed="b" padding={80}>
              <div style={label}>قصاصة — ملف ٠٢</div>
              <InkText text="كل نقرة | تُسجَّل" start={158} size={150} lineHeight={1.2} />
              <InkText
                text="ما تشاهده، كم تتوقف، وماذا تتجاهل."
                start={176}
                size={42}
                font="body"
                weight={400}
                style={{ marginTop: 26, opacity: 0.85 }}
              />
            </Paper>
            <Stamp x={2110} y={1580} at={196} text="مرصود" rotate={-11} size={96} />
          </Group>

          {/* ── المجموعة C ── */}
          <Group cx={1150} cy={2760}>
            <Paper x={740} y={2400} w={820} h={760} rotate={1.8} dropAt={238} seed="c">
              <div style={label}>ملف ٠٣ — الخلاصة</div>
              <InkText text="لكن القرار | يبقى قرارك" start={262} size={120} />
              <InkText
                text="حين تعرف كيف يُصنع التأثير، يصبح الاختيار لك."
                start={286}
                size={46}
                font="body"
                weight={600}
                lineHeight={1.6}
                style={{ marginTop: 40 }}
              />
              <RedCircle x={150} y={232} w={360} h={190} start={302} seed="cc" />
            </Paper>
          </Group>

          {/* ── الختام ── */}
          <Group cx={2250} cy={3560}>
            <Paper x={1800} y={3150} w={900} h={470} rotate={-1.5} dropAt={350} seed="e1" padding={70}>
              <div style={label}>مبادرة</div>
              <InkText text="جندي على | الحدود الرقمية" start={372} size={104} lineHeight={1.2} />
            </Paper>
            <Paper x={2000} y={3660} w={540} h={680} rotate={3} variant="note" dropAt={372} seed="e2" padding={50}>
              <div style={{ display: "flex", flexDirection: "column", alignItems: "center", gap: 22 }}>
                <InkText text="منصة معيار" start={394} size={64} />
                <QR url="https://tamimimpact.com/" size={360} />
                <div style={{ ...label, direction: "ltr", opacity: 0.7, marginBottom: 0 }}>tamimimpact.com</div>
              </div>
            </Paper>
          </Group>

          {/* الخيوط فوق الأوراق، والدبابيس فوق الخيوط */}
          <Thread from={PIN.a} to={PIN.b} start={112} end={166} />
          <Thread from={PIN.b} to={PIN.c} start={214} end={262} />
          <Thread from={PIN.c} to={PIN.end} start={334} end={384} />
          <Pin x={PIN.a[0]} y={PIN.a[1]} at={20} />
          <Pin x={1358} y={1302} at={94} />
          <Pin x={PIN.b[0]} y={PIN.b[1]} at={150} />
          <Pin x={PIN.c[0]} y={PIN.c[1]} at={252} />
          <Pin x={PIN.end[0]} y={PIN.end[1]} at={364} />
          <Pin x={2270} y={3690} at={386} />
        </Layer>

        <Foreground />
      </WorldCamera>
      <Lighting warm={warm} />
    </AbsoluteFill>
  );
};

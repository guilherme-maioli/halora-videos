import { AbsoluteFill, Audio, Easing, OffthreadVideo, Sequence, interpolate, staticFile, useCurrentFrame } from "remotion";
import { loadFont } from "@remotion/google-fonts/Poppins";
import { KeyPhrase } from "./KeyPhrase";
import type { ReelProps, Screen, Segment } from "./types";

const { fontFamily } = loadFont("normal", { weights: ["700"], subsets: ["latin", "latin-ext"] });
loadFont("italic", { weights: ["700"], subsets: ["latin", "latin-ext"] });

const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const ease = Easing.bezier(0.16, 1, 0.3, 1);

const Shot: React.FC<{ s: Segment }> = ({ s }) => {
  const f = useCurrentFrame();
  let scale = interpolate(f, [0, s.len], s.zoom);
  if (s.punch) {
    const p = s.punch.at - s.at;
    const k = interpolate(f, [p, p + 6], [0, 1], { ...clamp, easing: ease }) * interpolate(f, [p + s.punch.len, p + s.punch.len + 12], [1, 0], { ...clamp, easing: Easing.inOut(Easing.cubic) });
    scale += (s.punch.scale - scale) * k;
  }
  return (
    <AbsoluteFill style={{ transform: `scale(${scale})`, transformOrigin: s.lift ? "50% 100%" : "50% 40%" }}>
      <OffthreadVideo muted src={staticFile("source.mp4")} trimBefore={s.src} style={{ width: "100%", height: "100%" }} />
    </AbsoluteFill>
  );
};

export const CARD = { x: 70, y: 1036, w: 940, h: 590 };

const Card: React.FC<{ s: Screen; first: boolean; last: boolean }> = ({ s, first, last }) => {
  const f = useCurrentFrame();
  const len = s.to - s.from;
  const p = first ? interpolate(f, [0, 10], [0, 1], { ...clamp, easing: ease }) : 1;
  const o = last ? interpolate(f, [len - 8, len], [1, 0], clamp) : 1;
  // screens that follow each other dissolve inside the same card
  const mix = first ? 1 : interpolate(f, [0, 7], [0, 1], clamp);
  return (
    <div style={{ position: "absolute", left: CARD.x, top: CARD.y, width: CARD.w, height: CARD.h, borderRadius: 30, overflow: "hidden", opacity: p * o * mix, transform: `translateY(${(1 - p) * 40}px) scale(${0.97 + 0.03 * p})`, boxShadow: first || last ? "0 24px 60px rgba(40,28,18,.28)" : undefined }}>
      <OffthreadVideo muted src={staticFile(s.file)} style={{ width: "100%", height: "100%" }} />
    </div>
  );
};

export const Reel: React.FC<ReelProps> = ({ colors, segments, captions, phrases, screens }) => (
  <AbsoluteFill style={{ background: "#e8e0d8" }}>
    {segments.map((s) => <Sequence key={s.at} from={s.at} durationInFrames={s.len} premountFor={15}><Shot s={s} /></Sequence>)}
    <Audio src={staticFile("voice.wav")} />
    {screens.map((s, i) => {
      const joinsNext = screens[i + 1]?.from === s.to;
      // stay on screen under the next card's dissolve
      const hold = joinsNext ? 8 : 0;
      return <Sequence key={s.file} from={s.from} durationInFrames={s.to - s.from + hold} premountFor={15}><Card s={s} first={screens[i - 1]?.to !== s.from} last={!joinsNext} /></Sequence>;
    })}
    {phrases.map((p) => <Sequence key={p.from} from={p.from} durationInFrames={p.to - p.from}><KeyPhrase phrase={p} color={colors.phrase} font={fontFamily} /></Sequence>)}
    {captions.map((c) => (
      <Sequence key={c.from} from={c.from} durationInFrames={c.to - c.from}>
        <div style={{ position: "absolute", top: 222, width: "100%", textAlign: "center", fontFamily, fontWeight: 700, fontSize: 54, letterSpacing: "-0.05em", color: colors.caption }}>{c.t}</div>
      </Sequence>
    ))}
  </AbsoluteFill>
);

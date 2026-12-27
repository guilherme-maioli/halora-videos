import { AbsoluteFill, Easing, Img, OffthreadVideo, Sequence, interpolate, interpolateColors, staticFile, useCurrentFrame } from "remotion";
import { loadFont } from "@remotion/google-fonts/Poppins";
import { KeyPhrase } from "./KeyPhrase";
import type { SoloProps } from "./types";

const { fontFamily } = loadFont("normal", { weights: ["700"], subsets: ["latin", "latin-ext"] });
loadFont("italic", { weights: ["700"], subsets: ["latin", "latin-ext"] });
const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const ease = Easing.bezier(0.16, 1, 0.3, 1);

// A Reel without a presenter: a photo (or, with no photo.file, the hook alone) opens it, one large Halora window carries it, the logo closes it.
export const Solo: React.FC<SoloProps> = ({ colors, photo, window: w, end, phrases, screens }) => {
  const f = useCurrentFrame();
  const lift = interpolate(f, [photo.to - 8, photo.to + 14], [0, 1], { ...clamp, easing: Easing.inOut(Easing.cubic) });
  const enter = interpolate(f, [photo.to - 2, photo.to + 20], [0, 1], { ...clamp, easing: ease });
  const leave = interpolate(f, [end - 12, end + 2], [0, 1], { ...clamp, easing: Easing.in(Easing.cubic) });
  const logo = interpolate(f, [end + 14, end + 32], [0, 1], { ...clamp, easing: ease });
  return (
    <AbsoluteFill style={{ background: interpolateColors(f, [end - 6, end + 10], [colors.background, "#f7f5f3"]) }}>
      {photo.file && f < photo.to + 16 ? (
        <AbsoluteFill style={{ transform: `translateY(${-lift * 100}%)`, overflow: "hidden" }}>
          <Img src={staticFile(photo.file)} style={{ width: "100%", height: "100%", objectFit: "cover", transform: `scale(${interpolate(f, [0, photo.to + 16], [1.0, 1.08])})`, transformOrigin: photo.origin ?? "50% 62%" }} />
        </AbsoluteFill>
      ) : null}
      {screens.map((s) => (
        <Sequence key={s.file} from={s.from} durationInFrames={s.to - s.from} premountFor={15}>
          <div style={{ position: "absolute", left: w.x, top: w.y, width: w.w, height: w.h, borderRadius: 36, overflow: "hidden", transform: `translateY(${(1 - enter) * 700 + leave * 1400}px)`, boxShadow: "0 30px 80px rgba(60,42,28,.26)" }}>
            <OffthreadVideo muted src={staticFile(s.file)} style={{ width: "100%", height: "100%" }} />
          </div>
        </Sequence>
      ))}
      {phrases.map((p) => (
        <Sequence key={p.from} from={p.from} durationInFrames={p.to - p.from}>
          <KeyPhrase phrase={p} color={p.color ?? colors.phrase} font={fontFamily} flat={!p.color} />
        </Sequence>
      ))}
      {f > end ? <Img src={staticFile("logo.svg")} style={{ position: "absolute", left: 330, top: 1130, width: 420, opacity: logo, transform: `translateY(${(1 - logo) * 24}px)` }} /> : null}
    </AbsoluteFill>
  );
};

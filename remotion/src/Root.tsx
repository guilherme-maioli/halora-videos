import { Composition } from "remotion";
import { Reel } from "./Reel";
import { Solo } from "./Solo";
import type { ReelProps, SoloProps } from "./types";

const empty: ReelProps = { frames: 30, colors: { caption: "#58412f", phrase: "#fff3b0" }, segments: [], captions: [], phrases: [], screens: [] };

const emptySolo: SoloProps = { frames: 30, colors: { caption: "#58412f", phrase: "#58412f", background: "#e3dbd3" }, photo: { from: 0, to: 1, file: "fondo.jpg" }, window: { x: 50, y: 560, w: 980, h: 1000 }, end: 30, phrases: [], screens: [] };

export const Root: React.FC = () => (
  <>
  <Composition id="Reel" component={Reel} width={1080} height={1920} fps={30} durationInFrames={30} defaultProps={empty}
    calculateMetadata={({ props }) => ({ durationInFrames: props.frames })} />
  <Composition id="Solo" component={Solo} width={1080} height={1920} fps={30} durationInFrames={30} defaultProps={emptySolo}
    calculateMetadata={({ props }) => ({ durationInFrames: props.frames })} />
  </>
);

export type Segment = { src: number; at: number; len: number; zoom: [number, number]; lift: boolean; punch: { at: number; scale: number; len: number } | null };
export type Phrase = { from: number; to: number; lines: { text: string; at: number }[]; entry?: "type" | "rise"; y?: number; size?: number; color?: string };
export type Screen = { from: number; to: number; file: string; start?: number };
export type SoloProps = {
  frames: number;
  colors: { caption: string; phrase: string; background: string };
  photo: { from: number; to: number; file?: string; origin?: string };
  window: { x: number; y: number; w: number; h: number };
  end: number;
  phrases: Phrase[];
  screens: Screen[];
};
export type ReelProps = {
  frames: number;
  colors: { caption: string; phrase: string };
  segments: Segment[];
  captions: { t: string; from: number; to: number }[];
  phrases: Phrase[];
  screens: Screen[];
};

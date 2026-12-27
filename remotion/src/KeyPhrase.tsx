import { Easing, interpolate, useCurrentFrame } from "remotion";
import type { Phrase } from "./types";

type Token = { text: string; italic: boolean; underline: boolean };

// *word* is italic, _words_ are underlined; both can be combined: _*word*_
const parse = (line: string): Token[] => {
  const out: Token[] = [];
  let italic = false, underline = false, buf = "";
  const push = () => { if (buf) out.push({ text: buf, italic, underline }); buf = ""; };
  for (const c of line) {
    if (c === "*") { push(); italic = !italic; }
    else if (c === "_") { push(); underline = !underline; }
    else buf += c;
  }
  push();
  return out;
};

// deep enough for a light striped shirt as well as dark clothes
const SHADOW = "0 1px 3px rgba(38,26,16,.6), 0 2px 10px rgba(38,26,16,.55), 0 3px 30px rgba(38,26,16,.7)";
const ease = Easing.bezier(0.16, 1, 0.3, 1);

// Frame is relative to the phrase; `at` of each line is absolute, so offset comes in.
export const KeyPhrase: React.FC<{ phrase: Phrase; color: string; font: string; flat?: boolean }> = ({ phrase, color, font, flat }) => {
  const frame = useCurrentFrame() + phrase.from;
  const out = interpolate(frame, [phrase.to - 5, phrase.to], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  let typed = Math.floor((frame - phrase.from) * 0.95);
  const total = phrase.lines.reduce((n, l) => n + l.text.replace(/[*_]/g, "").length, 0);
  return (
    <div style={{ position: "absolute", left: 90, right: 90, top: phrase.y ?? 1290, textAlign: "center", opacity: out, color, fontFamily: font, fontWeight: 700, fontSize: phrase.size ?? 82, lineHeight: 1.12, letterSpacing: "-0.05em", textShadow: flat ? "none" : SHADOW }}>
      {phrase.lines.map((line, i) => {
        const p = interpolate(frame - line.at, [0, 11], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: ease });
        const rise = phrase.entry !== "type";
        return (
          <div key={i} style={{ whiteSpace: "pre", opacity: rise ? p : 1, transform: rise ? `translateY(${(1 - p) * 26}px)` : undefined }}>
            {parse(line.text).map((t, j) => {
              const n = t.text.length;
              const shown = rise ? n : Math.max(0, Math.min(n, typed));
              const cursor = !rise && typed >= 0 && typed < n && frame - phrase.from < total * 1.2;
              if (!rise) typed -= n;
              const full = rise ? interpolate(frame - line.at, [6, 18], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: ease }) : shown / n;
              return (
                <span key={j} style={{ position: "relative", display: "inline-block", whiteSpace: "pre", fontStyle: t.italic ? "italic" : "normal" }}>
                  {t.text.slice(0, shown)}
                  {cursor ? <span style={{ position: "absolute", top: "0.16em", width: 4, height: "0.86em", background: color }} /> : null}
                  <span style={{ opacity: 0 }}>{t.text.slice(shown)}</span>
                  {t.underline ? <span style={{ position: "absolute", left: 0, right: 0, bottom: "-0.02em", height: 6, borderRadius: 3, background: color, transform: `scaleX(${full})`, transformOrigin: "left" }} /> : null}
                </span>
              );
            })}
          </div>
        );
      })}
    </div>
  );
};

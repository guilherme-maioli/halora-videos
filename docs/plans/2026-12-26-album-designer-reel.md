# Album designer Reel: build plan

Spec: `docs/design/2026-12-26-halora-reels-design.md`. The team asked to start with
`raw/copy_D9E41A5A-424A-48E3-95A5-339DC5B4920F.MP4` instead of the video1 rebuild, using
video1 and video2 as the style reference.

Working name: `maquetador`. Output: `output/maquetador.mp4`.

- [x] 1. `scripts/analyze.py`: Whisper words, silences and a draft plan in `work/<name>/`.
- [x] 2. `scripts/prepare.py`: frame-aligned cuts, voice track at -14 LUFS, captions on the new timeline.
- [x] 3. `remotion/`: Reel composition with zooms, word captions, key phrases and screen slots.
- [x] 4. `scripts/qa.py`: re-transcribe the render, compare words, check loudness, black and frozen frames.
- [x] 5. Project memory: `CLAUDE.md`, `style/`, `.claude/skills/edit-reel/`.
- [x] 6. Album designer screens in HyperFrames. Needs a look at the real product first.
- [x] 7. Design pass (Impeccable), final faceting (Taste), delivery.

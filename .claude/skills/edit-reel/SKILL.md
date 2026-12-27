---
name: edit-reel
description: Edit a raw Spanish clip from raw/ into a finished Halora Instagram Reel in output/. Use whenever the team asks to edit, cut, caption or finish a video, or to change a Reel made here.
---

# Edit a Reel

Read `style/STYLE.md` and `style/LEARNINGS.md` first. Pick a short `<name>` for the video.
Run `python3 scripts/instructions.py` and follow what the owner wrote in `instructions/` for this video.

No clip? Follow "Reels without a presenter" in STYLE.md; steps 1 and 2 are replaced by looking at the real app page.

1. **Listen.** `python3 scripts/analyze.py raw/<clip> <name>` writes `work/<name>/analysis.json` with words, pauses and
   suggested segments. Read the whole text. Look for repeated takes and for words Whisper got wrong (`style/vocabulary.json`).
2. **Look.** Pull a few frames: wall and clothes colours, where her head and chin are.
3. **Plan.** Write `work/<name>/plan.json` in source seconds; copy the shape of `work/maquetador/plan.json`:
   `segments` (from, to, zoom, optional punch, lift), `phrases`, `screens`, `colors`, `captionFix`.
4. **Screens.** For each Halora process she names:
   - Recording in `raw/<name>/`? Trim it to `work/<name>/public/<file>.mp4`. Check it for private data.
   - Already in `screens/src/`? Reuse it. Copy it under a new name if the timing or content must change.
   - Otherwise look at the real app (the team signs in; only look), then write `screens/src/<screen>.html`.
     First line `<!-- duration: N -->`, markup, then a script using `place`, `move`, `click`, `show`, `hide`, `tl`.
   - Photos: `python3 scripts/photos.py list`, then `pick <name>` (random unused session), look at its overview sheet, then
     `use <name> role=N@x,y ...` (N is the photo number; x,y in % is what stays visible when cropped). In the screen, put
     `<!-- photos: <name> -->` on line 2 and `class="photo ph-<role>"`. See `screens/src/` for the roles used so far.
     No unused session left: ask for new photos, or which session to repeat.
   - `python3 scripts/screens.py`, then in `screens/`: `../scripts/hf.sh check --json`. Fix every error.
   - To time an action: word start in `props.json` minus the screen's start, divided by 30.
5. **Draft.** `scripts/render.sh <name> draft`. For one part only: `scripts/render.sh <name> draft 860-1000`.
6. **Design pass (Impeccable).** On stills: what is read first, grouping, spacing, contrast, text length, nothing scattered.
7. **Final faceting (Taste).** `python3 scripts/qa.py <name> <file>`, then look at every sheet in `work/<name>/qa/`,
   and at full-size frames of each phrase and screen:
   - Captions match the voice, accents right, "halora" spelled right.
   - Nothing covers her face; the caption does not touch her hair.
   - Text clear of Instagram's top bar, bottom text and right-hand buttons, and readable at phone size.
   - Each screen action lands on its word; the cursor does not hide a label; numbers agree between screens.
   - No private data, invented features, black or frozen frames, or jumps.
   - The weakest second of the video: fix it.
8. **Deliver.** `scripts/render.sh <name> final`, run the check again on that file, and tell the team the length,
   what was cut, which screens are rebuilt, and anything still open.
   Then `python3 scripts/done.py <name>` moves the raw clip to `raw/editados/`. For a new version of a finished video,
   just render again: the project already points to the moved clip.
   Last, `python3 scripts/instructions.py` creates its sheet for the owner (`done <name>` if they had changed one).
9. **Learn.** Add corrections that apply to every video to `style/LEARNINGS.md`; update STYLE.md if a rule changed.

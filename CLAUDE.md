# Halora Reels

Turns raw Spanish talking-head clips in `raw/` into finished Instagram Reels in `output/`, in Halora's own style.
Halora (https://app.halora.app) is a SaaS for photographers.

When asked to edit a video, or to make one without a clip (Halora screens only), use the `edit-reel` skill. Before planning, always read:
1. `style/STYLE.md`: the look and the cutting rules.
2. `style/LEARNINGS.md`: corrections from the team. They win over STYLE.md.

Rules
- Talk to the team in the language they write in. Everything on screen is in Spanish.
- `raw/` holds clips still to edit; `raw/editados/` holds the finished ones. After delivering a video, run
  `python3 scripts/done.py <name>` to move its clip there.
- `process.html` shows the owner how each Reel was edited (local only). `render.sh` and `done.py` refresh it;
  by hand: `python3 scripts/process.py`. Edit its look in `scripts/process.html`, never in the generated file.
- `instructions/` is where the owner writes: one sheet per Reel, plus filled copies of `new-video.md` for new clips.
  Before any edit, and when the owner says "apply my instructions", run `python3 scripts/instructions.py`: it prints what
  they changed. Turn that into `plan.json`, render a new version, then `python3 scripts/instructions.py done <name>`.
  Never overwrite a sheet the owner changed. Ask when a change is unclear.
- The owner works in the chat by default: they put a clip in `raw/` or ask for a change, and Claude edits and delivers.
  The editing page is optional; open it or point to it only when they ask.
- `scripts/editor.sh` opens the owner's editing page (`scripts/editor.py`, `scripts/editor.html`; this computer only). There
  they cut sentences, change key phrases, remove screens and make new versions without Claude, so `plan.json` may have
  changed since you last read it: always reread it. `"removed"` in a plan is what the page can bring back; keep it.
  `instructions/<name>-notes.md` holds their notes ("apply my notes"), `instructions/new-<clip>.md` their wishes for a new clip.
  An unfinished edit sits in `work/<name>/draft-edit.json`. A changed `plan.json` discards it, so ask the owner first.
- Never change the content or name of files in `raw/`, or replace a file in `output/`: new versions get `-v2`, `-v3`.
- Never retouch the presenter's face or body. Crop, zoom and light colour correction only.
- Never invent a Halora screen or label. Look at the real app or ask for a recording.
- Photos on screen come from `raw/example_photos/` (approved by the owner): one session per video, no repeats, see STYLE.md.
  A picture the owner sends for a video wins. Reels without a presenter use session photos only if the feature is about photos.
- No real client names or emails on screen, and no other client photos, without approval. In a live account, only look:
  never press "Enviar al cliente", "Exportar", "Eliminar" or save anything.
- The project lives in a private GitHub repository, without clips, client photos or finished videos (`.gitignore` keeps them out:
  never force them in). All memory is in `CLAUDE.md`, `style/` and the skill, so it travels with it. When the owner asks to save or
  sync, commit and push; at the start of work on another computer, pull first. `README.md` explains a new computer.
- When the team corrects something that applies to every video, add it to `style/LEARNINGS.md` right away.

Who does what: Whisper listens, HyperFrames (`screens/`) animates Halora screens, Remotion (`remotion/`)
builds the Reel, Impeccable guides layout and text, Taste is the final faceting.
Design: `docs/design/2026-12-26-halora-reels-design.md`.

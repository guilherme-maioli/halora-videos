# Halora Reels

Turns raw Spanish clips into finished Instagram Reels for [Halora](https://app.halora.app), and makes Reels from Halora screens
alone. The work is done by asking Claude Code in this folder.

## On a new computer

Linux, macOS, or Windows with WSL.

1. Install the [GitHub CLI](https://cli.github.com), then run `gh auth login` and choose GitHub.com, **HTTPS**, and "yes" to
   using it for Git. Then: `gh repo clone guilherme-maioli/halora-videos && cd halora-videos`
2. `scripts/setup.sh`. It says what is missing and how to install it; run it again until it ends with "Ready".
3. Copy these folders from the other computer (USB disk or a private cloud folder). They are never on GitHub:
   - `raw/`: clips and `example_photos/`. Needed to use real photos and to change Reels that have a presenter.
   - `output/`: finished videos. Needed so new versions get the right number.
   - `work/` and `screens/assets/demo/`: needed only to change a Reel made earlier. Keep the files that came from GitHub.
4. Open Claude Code here and ask, for example "edit the new video".

## Moving between computers

- Before leaving a computer, tell Claude "save the project to GitHub".
- On the other one, tell Claude "get the latest version from GitHub" before starting.

## Where things are

| Folder | What |
|---|---|
| `CLAUDE.md`, `style/` | The memory: rules, style, and everything learned from corrections |
| `.claude/skills/edit-reel/` | How a Reel is made, step by step |
| `screens/` | Halora screens, animated with HyperFrames |
| `remotion/` | Puts the Reel together |
| `work/<name>/plan.json` | The edit of each Reel |
| `scripts/` | The tools; `scripts/editor.sh` opens the editing page |
| `raw/`, `output/` | Clips and finished videos, only on the computer |

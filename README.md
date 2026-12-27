# Halora Reels

Makes the Instagram Reels for [Halora](https://app.halora.app), a SaaS for photographers. A raw clip in Spanish goes in, a finished
Reel comes out, always in the same style.

## Why I created this project

I run Halora on my own, and I want to show photographers what it does with short videos on Instagram. I was editing them by hand in
CapCut: cutting the pauses, adding the captions, placing the Halora screens.

I wanted to:

- **Send a raw video and get the final one back**, without editing each one by hand.
- **Keep my own way of editing.** The style was learned from two Reels I made myself, and it is saved here, so every new video follows it.
- **Show the real experience of using Halora** while the presenter talks: my video and my app mixed together.
- **Have a project that learns.** When I correct something, it is written down and applies to the next videos.
- **Work from any computer**, with the same style and the same memory.

## What it makes

- **Reels from a clip:** the pauses are cut, the words appear as captions, and animated Halora screens follow what is being said.
- **Reels without a clip:** the Halora screens tell the story alone, for example to present a new feature.

Everything on screen is in Spanish. Halora screens copy the real app, with invented names, and numbers are checked in the app first.

| Reel | About |
|---|---|
| `maquetador` | The album designer |
| `galerias` | Selection galleries and delivery galleries |
| `marca` | Delivery galleries that match the photographer's brand |
| `inicio` | The new Halora home and its widgets (no clip) |
| `control-horario` | Time control for the team (no clip) |

## How it works

I ask Claude Code in this folder, in my own words: "edit the new video", or "in galerias, change the first phrase to...".
Earlier versions are never replaced: a change makes `-v2`, `-v3` and so on.

| Tool | Job |
|---|---|
| Whisper | Listens to the clip and finds the words and pauses |
| HyperFrames | Animates the Halora screens |
| Remotion | Puts the Reel together |
| Impeccable | Guides layout and text |
| Taste | The final faceting: looks for what could be better before delivery |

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

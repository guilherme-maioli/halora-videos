# Halora Reels: design

Status: approved 2026-12-26. First Reel made: `output/maquetador.mp4`.

## Intent

Halora is a SaaS for photographers (https://app.halora.app). The team records talking-head
clips in Spanish and edits them by hand in CapCut. This project turns a raw clip into a
finished Instagram Reel in the team's own style, showing the Halora product while she talks.
The style is stored inside the project, so every new video follows it.

## How it is used

1. Put a clip in `raw/`, for example `raw/video3.MP4`. If there are screen recordings for it,
   put them in `raw/video3/`.
2. Ask Claude Code, in this folder: "edit video3".
3. Get `output/video3.mp4` plus a short report: what was cut, which screens were used, and
   anything the final check could not settle.
4. Ask for changes in plain words. A correction that applies to all videos is added to the style file.

## Goals

- One request takes a raw clip to a finished 9:16 Reel.
- The result is recognisably the same style as `output/video1.MP4` and `output/video2.mov`.
- Halora screens appear when the voice mentions them.
- The style, the word corrections and the lessons live in the project folder.

## Non-goals

- Publishing to Instagram.
- A web app or a visual editor.
- Dubbing, translation, AI voices or avatars.
- Adding music or sound effects by default. The two examples have no obvious music.

## What would make it a failure

- Cut-off words, or words changed so she appears to say something she did not.
- A Halora screen showing a feature that does not exist.
- Private data visible. `output/video2.mov` shows an account email at about 0:22.
- Any change to files in `raw/`, or to the existing files in `output/`.
- Retouching her face or body. Only crop, zoom and light colour correction are allowed.

## The style, measured from the two examples

| Element | Rule |
|---|---|
| Speed | 1.0x. Speech is never sped up. |
| Pauses | Pauses between sentences are removed; about 0.05 to 0.3 s stays. Raw pauses were 0.4 to 2 s. |
| Retakes | Repeated or failed takes are removed. Around 13 to 16 s of raw video2 was cut this way. |
| Start and end | Starts on the first word; ends about 0.2 s after the last one. |
| Zoom | Slow push from 1.00 to about 1.06-1.08 in a sentence, back to 1.00 at the next one. |
| Emphasis zoom | Quick punch-in to about 1.10-1.17 on a key word, at most about 1.30, used rarely. |
| Word caption | One word at a time, lowercase, Poppins bold, tight spacing, centred at about 15% of the height. Commas and full stops are dropped; question marks stay. Hidden while a screen fills the frame. |
| Key phrase | A short rewrite of the idea, not a transcript. 1 to 3 lines at chest height (about 70-80%), lowercase Poppins bold, one word in italics, last word or line underlined. About 4 to 6 per video. |
| Key phrase entry | Typewriter with a cursor in the opening hook of video1. |
| Text colour | One colour per video, chosen for contrast: dark brown (about `#58412f`) or pale yellow (about `#fff3b0`). |
| Rebuilt screen | Off-white rounded card, about 68% of the width, over the torso at about 66-93% of the height. Fades in over about 0.3 s. A cursor moves and clicks in time with the voice. |
| Recordings | Fill the frame or nearly so, cropped and zoomed to the relevant area, 1 to 2 s per shot. |
| Closing | Ends on a question to the viewer, shown as a key phrase. |

Known weakness to improve: brown key phrases are hard to read over the striped shirt in
video1. New videos must pass a contrast check, while keeping the same look.

## Approaches considered

- **A. Remotion builds the Reel, HyperFrames makes the Halora screens. Chosen.** Closest to the
  request, and the screens are reusable. Costs a second render when a screen changes.
- **B. HyperFrames for everything.** One tool and faster changes, but drops Remotion.
- **C. Remotion for everything.** One tool, but drops HyperFrames and its effects.

## How it works

1. **Listen (Whisper).** The `turbo` model, in Spanish, with a time for each word, on the local GPU.
   A word list fixes known mistakes: "Alora", "Allora" and "a Lora" become "Halora".
2. **Plan.** Claude writes one edit plan per video: parts to keep, zooms, captions, key phrases,
   and which screen shows when. All later steps read this plan, so a change means editing it
   and rendering again.
3. **Screens (HyperFrames).** Each Halora process is a reusable animated screen, exported with a
   transparent background. They copy the real product's look (Lora headings, Inter text,
   off-white cards) with invented names and real photos from `raw/example_photos/`.
4. **Reel (Remotion).** Combines footage, cuts, zooms, captions, key phrases, screens and recordings.
5. **Design pass (Impeccable).** Layout, spacing, hierarchy, text rules and contrast, on still frames.
6. **Final faceting (Taste).** The last check, on the rendered file. Problems are fixed and the
   check runs again before delivery.

Impeccable and Taste are made for web interfaces. The project keeps a video checklist based
on their rules rather than applying them literally.

### Rebuilt screens or recordings

Rebuilt by default. If recordings came with the clip, use them for what they show. Other
companies' software, such as Lightroom, is only shown with recordings. If a screen has never
been seen, ask for a recording or screenshot; never invent it.

### Final faceting checklist

- No clipped words: transcribe the finished file and compare it with the plan.
- Captions match the voice, with correct Spanish accents and "halora" spelled correctly.
- Text and cards never cover her face.
- Text stays clear of Instagram's interface at the top, bottom and right edge.
- Text is readable at phone size, with enough contrast on the frames behind it.
- No emails, phone numbers, or real client names or photos on screen, unless approved.
- Each screen appears with the words it illustrates.
- No black frames, frozen frames or visible jumps; sound and lips stay in sync.

## Output

MP4, H.264 with AAC sound, 1080x1920, 30 fps, about -14 LUFS. The raw clips are 720x1280, so the
footage is enlarged while text and screens are drawn at full sharpness.

## Project memory

- `CLAUDE.md`: how to run an edit here, and which files to read first.
- `style/STYLE.md`: the rules above, updated from corrections.
- `style/vocabulary.json`: word corrections.
- `style/LEARNINGS.md`: dated corrections and the reason for each.
- `.claude/skills/edit-reel/`: the step-by-step editing process.

## Order of work

1. Project memory and the Whisper and planning steps.
2. The Remotion Reel: cuts, zooms, captions and key phrases.
3. The calendar and board screens from video1.
4. Test: rebuild video1 from its raw clip as `output/video1-auto.mp4` and compare it with the
   CapCut version.
5. After the team approves that, collect references for the missing screens, then edit the
   three new clips:
   - `copy_3784E779...` (35 s): selection galleries compared with delivery galleries.
   - `copy_42BE2F68...` (43 s): delivery galleries that match your brand.
   - `copy_D9E41A5A...` (70 s): the album designer.

## Open questions for the team

- Where the reference for the gallery and album designer screens comes from.
- Answered 2026-12-26: Halora is one person, so Remotion's free licence applies.

Done means: the cuts in the video1 test fall within about 0.2 s of the CapCut version, every
faceting check passes, and the team is happy with how it looks.

## Left to the builder

File formats, code structure, animation details, how checks are automated, and exact numbers
inside the ranges above.

## Constraints

- Linux, Node 22, Python 3.12, RTX 3070 with 8 GB, 14 GB of memory: run one heavy render at a time.
- Impeccable is not installed yet. Taste, HyperFrames, Remotion and Whisper are available.
- Remotion is free for individuals and organisations of up to 3 people.
- Transcription and rendering run on this computer, and nothing is uploaded to other services.
  Claude does read transcripts and still frames to plan and check, and those go to Anthropic
  as part of using Claude Code.

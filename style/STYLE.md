# Style

Measured from the team's CapCut edits (`output/video1.MP4`, `output/video2.mov`) and used in `maquetador`.
Positions are for a 1080x1920 frame.

## Cuts
- Speech stays at 1.0x. Pauses between sentences go; about 0.1 to 0.3 s stays.
- Failed or repeated takes go. Start on the first word, end about 0.2 s after the last.
- Never change what she means. Do not cut inside a word.

## Zoom
- Slow push of about 5 to 8% during a sentence, back to the start at the next one.
- Quick punch-in to 1.14 to 1.20 on the strongest word of some sentences, not all.
- Clips recorded at 720x1280: punch-ins stay at 1.13 or less, they turn soft beyond that.
- While a Halora card is showing: `"lift": true` and zoom 1.04 to 1.075, so her chin stays clear of the card.

## Word caption
- One word at a time, lowercase, Poppins bold 54 px, centred, top at 222 px. No commas or full stops; question marks stay.
- It must not touch her hair at full zoom.

## Key phrases
- A short rewrite of the idea, not a transcript, and always faithful to what she said.
- 1 to 3 lines, lowercase Poppins bold 78 to 82 px, about 1290 px from the top.
- One word in *italics*, last word or line _underlined_. The hook types itself in; the others rise in.
- About 18 characters a line at most, so text stays on her clothes and off the wall.
- None while a card is showing. End on one: a question if she asks one, otherwise the main promise.

## Colour
- Pale wall: caption in dark brown `#58412f`. Dark or warm wall: pale yellow `#fff3b0`.
- Dark clothes: key phrases in pale yellow. Light clothes: test on stills; when dark hair falls
  over a light shirt, pale yellow with the brown shadow reads best (`galerias`).
- Key phrases have a soft brown shadow.

## Halora screens
- Card 940x590 at x 70, y 1036, radius 30, soft shadow. Consecutive screens dissolve inside the same card.
- Each action lands on the word that names it. The cursor moves first and clicks on the word.
- Push the camera in on small controls. Real labels, Lora titles, Inter text, colours in `screens/assets/halora.css`.
- Demo names are invented ("Los primeros días de Leo", cliente Lucía Ferrer) and fit the kind of session shown.
- Software from other companies (Lightroom) only with a recording from the team.

## Photos in the Halora screens
- Always real photos from `raw/example_photos/`, never illustrations. The owner supplies them for use in the videos.
- One session per video: `sesion1-1` to `sesion1-8` is one session. Never mix sessions in a video.
- The session is picked at random among those no video has used. `style/photos-used.json` keeps the record.
- Do not repeat a photo inside a screen. The same album spread may come back in a later screen.
- Build each spread from one colour set (skin tones, blue, orange...), mixing a portrait with details.
- Menus, cursor and messages never cover a face in the photos.

## Reels without a presenter (first one: `inicio`)
- `plan.json` has `"kind": "solo"` and times in Reel seconds; copy `work/inicio/plan.json`. No `analysis.json`, no `done.py`,
  and `qa.py` does not apply (no voice): check stills, black frames and format by hand.
- Order: the hook (about 3 s; on a real photo with clean wall, or alone on the background when photos have nothing to do
  with the feature: leave out `photo.file`, phrase at y 780), one large Halora window (980x1000 at y 560), a
  question or announcement with the logo on `#f7f5f3` (its light detail vanishes on beige). Background `#e3dbd3`, key phrases at y 270, no shadow.
- The opening picture is one the owner sent for that video, or a session photo when the feature is about photos.
- `work/<name>/public/` needs `logo.svg` (copy `screens/assets/halora-logo.svg`) and, with a photo, `fondo.jpg` (9:16, 2300 px tall).
- One idea per phrase, about 3 s each, and the camera moves to the widget the phrase names.
- The window is an HTML screen in `screens/tall/src/`: `python3 scripts/screens.py tall`, then the check inside `screens/tall/`.
- Second one: `control-horario` (screen `screens/tall/src/horario.html`). One story over a working day: the employee's page
  first, then the studio's page. A change made in one place (an approved correction) must also show in every table on screen.
- Over a dark opening photo, the phrase takes its own `"color": "#fff3b0"`; `photo.origin` sets the point the photo zooms around.

## Sound and file
- Voice only, -14 LUFS, no music or effects unless asked. MP4, H.264, 1080x1920, 30 fps.

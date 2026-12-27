# Learnings

Corrections and lessons, newest first. Each one: date, what, why.

- 2026-12-27: any number shown in a Reel is checked in the real app first. The owner thought the home had more than 70 widgets; the
  "Añadir widget" window listed exactly 40 that day (live and UAT). Count again before reusing the number.
- 2026-12-27: `inicio` opens on a picture the owner sent (a laptop with the Halora login) instead of a client's baby. A picture the
  owner gives for one video wins over the photo sessions. Crop it to 9:16 beforehand, keep its subject whole, aim the zoom with
  `photo.origin`, and read every word in it: that one had a typo on the laptop screen ("contraseñe"). Tell the owner about it.
- 2026-12-27: the owner replaced a scene-setting hook ("mientras haces fotos tu equipo ficha") with one that names the feature and
  its benefit ("el control horario de tu equipo, sin salir de Halora"). For a feature Reel, open like that. The phrase after it
  must add something new, not repeat it. Three lines need about 3.7 s: move everything after them by the same amount.
- 2026-12-27: a feature that is not public yet can be seen in the UAT app (uatapp.halora.app). The owner gives the access code in the
  chat: never write it in a file. Only look, invent all names, and remind the owner to post after the launch.
- 2026-12-27: Reels without a presenter have no sound (the owner adds music in Instagram), and their first frame has no text yet:
  suggest a second to use as cover.
- 2026-12-27: the owner did not want a session photo opening `control-horario`. Without a presenter, use photos only when the
  feature is about photos; otherwise open with the hook alone. For a new feature, close with "ya disponible en Halora".
- 2026-12-26: in `marca` the owner asked for a version without WeTransfer in the text. When she names another company, write
  what it is ("un enlace") in the key phrase and leave the name out of the captions (`captionFix` with an empty text).
- 2026-12-26: `diseno` (in `marca`) works well as a product moment: the finished gallery first, then it shrinks into the
  editor, changes on the words that name them, and opens again as the client sees it. One continuous screen beats several cuts.
- 2026-12-26: Whisper wrote "estos otros procesos" for "estos dos procesos". When a word sounds odd in the sentence, cut out
  that second and transcribe it again, slowed down, then fix it with `captionFix`.
- 2026-12-26: the app code shows no share button in the client's delivery gallery, so no screen shows one. Clients pick
  favourites with a heart, buy extra packs, or tick "Las quiero todas"; in delivery they use "Descargar todo".
- 2026-12-26: the owner liked almost everything in the first `maquetador`, except the drawn pictures. Use real photos from
  `raw/example_photos/`, one random session per video, no repeats. Keep the rest of that video's style.
- 2026-12-26: yellow key phrases that run past the blazer vanish on a pale wall. Keep lines short.
- 2026-12-26: Whisper stretches a sentence's first word into the pause before it, and its last word past the cut.
  `prepare.py` allows for both and lists any word it drops. Read that list.
- 2026-12-26: Whisper writes Halora as "Alora", "Allora" or "a Lora". Fixes live in `vocabulary.json`.
- 2026-12-26: an account email was readable in `output/video2.mov` around 0:22. Check every recording for private data.

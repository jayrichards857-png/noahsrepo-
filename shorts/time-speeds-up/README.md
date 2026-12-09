# Why does time speed up as you get older? (YouTube Short)

A 54-second vertical (1080×1920) Short in a low-poly 3D style, built with Three.js and narrated with the ElevenLabs "Chase" voiceover (`narration.mp3`).

The narrator is a low-poly version of the guy on the left in the avatar picture: afro, wooden-mannequin joints and a black tee.

## Scenes

| Time | Scene |
|---|---|
| 0–6.7 s | Narrator in his living room, title card, the clock spins and calendar pages fly on "blink of an eye" |
| 6.7–10.4 s | Close-up, a lightbulb pops up on "science" |
| 10.4–21.5 s | Two researchers, then a crowd of 1,865 people grows outward as the counter climbs; the older people light up |
| 21.5–23.6 s | Push-in: "here's where it gets interesting" |
| 23.6–29.9 s | Kid version walks to school, waves, a friend runs in, balloons |
| 29.9–35.3 s | Colourful, all-different memory cards stream into a long trail across the sky |
| 35.3–42.6 s | Grown-up in a diorama apartment: sleep, wake, work, home, looping faster and faster |
| 42.6–48 s | Identical grey memory cards stack into one and vanish while the months fly by |
| 48–54.4 s | Back in the living room for the ending |

## Make it again

```bash
npm install
npm run stills     # a few test pictures in stills/
npm run frames     # every frame into frames/ (about 15 minutes with no graphics card)
npm run video      # joins frames and narration into time-speeds-up.mp4
```

- **Timing:** everything is in `scene.js`. Shot times are in `SHOTS`, captions in `CAPS`, and the counters in `updateOverlay`.
- **Captions:** words in `*stars*` show in red.
- **Lip-sync:** `amp.json` is the loudness of the narration for each frame, and it drives the narrator's mouth.
- **Caption timing:** `transcript.json` has the word timings from Whisper that the captions were lined up to.

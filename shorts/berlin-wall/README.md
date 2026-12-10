# The night the Berlin Wall opened (YouTube Short)

A 41.6-second vertical (1080×1920) Short in a low-poly 3D style, built with Three.js and narrated with the ElevenLabs "Chase" voiceover (`narration.mp3`).

The narrator is a low-poly version of the guy with the afro from the avatar picture, here in a denim jacket over his black tee. His mother, little sister and the friend with the mustache are on the West side of the wall.

## Scenes

| Time | Scene |
|---|---|
| 0–5.1 s | East Berlin at night. The narrator talks to camera, turns, and the camera cranes up over the wall to his family waving from a viewing platform in the West |
| 5.1–9.4 s | A model of the city by day: the wall rises all the way around West Berlin while the year counts 1961 → 1989 (the TV tower appears in 1969) |
| 9.4–12.4 s | Over his shoulder: his family waving from across the wall |
| 12.4–15.1 s | The death strip: watchtower, sweeping searchlight, anti-vehicle obstacles, a border guard on patrol |
| 15.1–19.1 s | His apartment, Thursday 9 November, 18:53: the press conference is on TV |
| 19.1–22.1 s | He jumps out of his armchair |
| 22.1–24.7 s | Thousands of people (and Trabants) pack the road to a checkpoint |
| 24.7–27.6 s | A guard lifts the barrier, the gates swing open and the crowd pours through |
| 27.6–30.1 s | He hugs his mum and sister on the West side; strangers hug around them |
| 30.1–32.3 s | His friend pulls him up onto the wall in front of the Brandenburg Gate |
| 32.3–36.9 s | The city model at night: the wall sinks and the old death strip fills with light |
| 36.9–41.6 s | On top of the wall, then a pull-back to the crowd and the floodlit Brandenburg Gate. End card: November 9, 1989 |

## Make it again

```bash
npm install
npm run stills     # a few test pictures in stills/
npm run frames     # every frame into frames/ (roughly 10–15 minutes with no graphics card)
npm run video      # joins frames and narration into berlin-wall.mp4
```

- **Scenes:** `scene.js`. Shot times are in `SHOTS`, captions in `CAPS`, and the clock and counters in `updateOverlay`.
- **Characters and renderer:** `engine.js` holds the shared low-poly helpers, the mannequin characters (hair styles, jackets, uniform caps) and the renderer with ambient occlusion.
- **Captions:** words in `*stars*` show in red.
- **Lip-sync:** `amp.json` is the loudness of the narration for each frame, and it drives the narrator's mouth.
- **Caption timing:** `transcript.json` has the word timings from Whisper that the captions were lined up to.

## History notes

- The 28 years run from 13 August 1961 to 9 November 1989: 10,315 days. 9 November 1989 was a Thursday.
- The new travel rules were read out near the end of an East German press conference, at about 18:53. The spokesman said they applied "immediately", which was not what had been planned, and that is what sent people to the checkpoints.
- Bornholmer Straße was the first crossing to open, around 23:30 (some sources say a little earlier).
- People climbed onto the wall in front of the Brandenburg Gate in the early hours of 10 November and in the days after; the gate itself did not open as a crossing until 22 December 1989.
- The wall panels are modelled on the "Grenzmauer 75" segments (3.6 m high with a round pipe on top) and the tower on the square BT-9 type. The checkpoint, the TV picture and all the people are generic, not real places or people.

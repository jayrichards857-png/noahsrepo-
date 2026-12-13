# The War of the Stray Dog (Greece and Bulgaria, 1925)

A 56-second vertical (1080×1920) low-poly 3D documentary Short, set to the supplied narration (53.2 s of voice plus an end card). In October 1925 a shooting on the Greek–Bulgarian border led Greece to send its army into Bulgaria. Bulgaria appealed to the League of Nations, the League ordered Greece out, and the troops left within a week. The popular story says it all began when a Greek soldier ran across the border after his dog.

The narrator is the blocky guy with curly brown hair and a black tee. He opens the Short at a border stone with a dog, holds up a 1925 front page in the archives, and walks the old border with the dog at the end.

## Find the bun guy

The guy with the bun (thin moustache, soul patch, silver chains, black tee) is hidden in the Petrich shot (**26.95–29.7 s**). He's in the town square behind the Bulgarian soldiers at the wall, between the first and second soldier from the left, peeking over a newspaper by the plane tree.

## Shots

| Time (s) | Shot |
|---|---|
| 0–5.0 | Today, on the Greek–Bulgarian border in the Belasitsa mountains: the narrator points to the dog sitting by a white border stone. The dog woofs on "Here's how". |
| 5.0–7.05 | The pass from above, with a Greek and a Bulgarian border post and their flags; the year rolls back from 2026 to 1925. |
| 7.05–11.7 | The chase: the dog runs up the track towards the border, with its owner, a Greek soldier, running after it. |
| 11.7–17.1 | The crossing. The dog runs past the border stone. A Bulgarian sentry steps out of his box, shouts and raises his rifle. A shot comes just before "shots" and another just after "fired". The soldier throws himself down, birds burst out of the trees, and the dog runs back to him and cowers. |
| 17.1–21.4 | The map table: Petrich, the border, and a red arrow for the Greek advance. |
| 21.4–26.95 | 22 October: a Greek column marches over the pass into Bulgaria behind an officer. |
| 26.95–29.7 | Petrich: Bulgarian soldiers and townspeople behind a low wall in the square. |
| 29.7–33.3 | Sofia at dusk: an official reads out the appeal and a telegraph operator keys it. |
| 33.3–35.65 | The League of Nations Council in Paris: the chairman stands and reads the order. |
| 35.65–37.3 | 28 October: the Greek soldiers walk home over the pass at dusk. |
| 37.3–43.35 | The archives today: the narrator holds up a 1925 front page, lays it on the table and shrugs. The dog tilts its head on "dog" and gives a questioning woof. |
| 43.35–56.0 | Today: the narrator and the dog walk the old border and stop. He finishes the story to camera and waves goodbye, the dog barks twice, and the camera pulls back and up for the end card. |

## Files

- `war-of-the-stray-dog.mp4`: the finished Short (1080×1920, 30 fps, 56 s, H.264 with AAC audio).
- `scene.js`: the whole timeline (13 shots), the cast, the cameras and the lighting for each shot. Every frame is a pure function of time, and shots cross-dissolve over 0.3 s.
  - Hands always reach real targets. The torso leans until both hands can reach, and rifles are posed so both hands land exactly on the stock. When the sentry brings his rifle up to aim, his right hand keeps hold of it all the way. The arms are boxes, so in the archive the hands are lifted until the lowest corner of each arm clears the desk top: the hands rest on the newspaper, never inside the table.
  - The gunshots, the muzzle flashes, the soldier ducking and the dog flinching all key off one list of shot times (`FLASHES` in `overlay.js`), which the soundtrack uses too.
  - Walking speeds match the stride, so feet don't slide. The march and the footsteps in the mix use the same step times.
- `dog.js`: the blocky village dog. It has a two-part body that tips back to sit, two-segment legs, floppy ears, a jaw that opens to pant or bark, and a two-part tail. Poses include sit, trot, gallop, bark, pant, a head tilt and a cower.
- `sets.js`: the sets and props.
  - The mountain pass: autumn beech and pine forest, a meadow along the crest, a track, white border stones, border huts with flags, and the sentry box.
  - The town square in Petrich, the government office in Sofia (with a telegraph and the cathedral domes outside), the Council room in Paris, the map table and the archive.
  - The map relief is built from Natural Earth country shapes with 1925 borders (Southern Dobruja belonged to Romania then). `tools/mask.mjs` writes the land grid to `balkmap.json` (`cd tools && npm install && node mask.mjs`).
- `blocky.js`: the character rig. This Short adds a kepi for the Greek soldiers, a running cycle, and a skirt option.
- `overlay.js` and `index.html`: the on-screen graphics, in the SunshineStudios palette of cream and gold, with red for keywords.
  - On top, a date and place header. The year rolls from 2026 to 1925 and back.
  - Top left, a counter of the days Greek troops spent in Bulgaria (0 → 6).
  - Also: the title, word-by-word italic captions, fact chips, map labels and the end card.
- `body.py` → `mix.py` and `master.sh`: the soundtrack, mixed under `narration.mp3` and mastered to −14 LUFS with a −1.5 dBTP ceiling. Every sound is synthesized with numpy, with no samples and no licensed music.
  - **The score** is an original Balkan-flavoured cue in D Hijaz (D–E♭–F♯–G–A–B♭–C). It's scored for a kaval-like shepherd's flute, tamburica, accordion and tapan drum, with a brass band for the march and strings, brass and timpani for the drama.
  - **How it follows the story:**
    - A gentle flute tune opens the Short, with a dark brass chord on "war".
    - A quick 7/8 dance plays for the chase.
    - The dance stops on "But". A tense drone follows, with a heartbeat on the drum and a stab for the sentry's shout. The music drops out at the shots.
    - Strings swell under the map, with a snare roll into a brass-band march that keeps step with the column's boots.
    - Two drum hits mark "refused to back down".
    - A hopeful plucked line plays under the appeal from Sofia.
    - In Paris, formal chords resolve to D major and a bell on "withdraw". The march returns softly as the troops go home.
    - A tiptoeing tune plays in the archives, with a flute trill on "crazy" and a little whoop on "dog".
    - The flute theme comes home in D for the ending.
  - **Sound effects and ambience:** mountain wind, leaves and birdsong. The dog pants, its paws patter as it runs, and it woofs three times, each synced to its mouth. You hear the soldier's boots and kit, the sentry's rifle coming up, and two rifle shots echoing round the pass, with the bolt in between. Birds' wings beat, the dog whimpers, and the birdsong stops after the shots. A grease pencil draws on the map, and the marching column's boots and kit keep step. The town square murmurs. The telegraph key clicks every dot and dash the operator taps. The Council room has its own room tone. Crickets sing at dusk. The archive has a clock, and the newspaper is laid on the table. At the end you hear the narrator's footsteps and the dog trotting.
  - **Overlay sounds** (header changes, counter ticks, chips, map pins and the end card) come from `events.json`, which `ev.js` exports from the page.

## Build

```bash
npm install
npm run frames
npm run events
npm run mix
npm run video
```

The `frames` step renders headless with Chromium and Playwright and takes a while on a CPU.

## Facts used on screen

- **Where:** the incident happened on the Greek–Bulgarian border in the Belasitsa mountains, at the Demir Kapia pass, near the Bulgarian town of Petrich.
- **When:** on 18 or 19 October 1925. Greek accounts give the 18th; the Bulgarian news agency BTA gives the 19th.
- **The shooting:** Greece reported that Bulgarian soldiers had fired on a Greek border post and killed a Greek captain and a sentry. The popular version says a Greek soldier ran across the border after his dog and was shot by a Bulgarian sentry.
- **The invasion:** Greece, then ruled by General Theodoros Pangalos, sent troops into Bulgaria on 22 October. They advanced towards Petrich.
- **Bulgaria's answer:** Bulgaria told its soldiers not to resist and appealed to the League of Nations.
- **The League:** the League Council met in Paris, with the French foreign minister Aristide Briand presiding. It ordered both sides to stop fighting and Greece to withdraw. Greek troops had left Bulgaria by midnight on 28 October, as confirmed by foreign military attachés sent to watch.
- **The inquiry:** a League commission led by the British diplomat Sir Horace Rumbold blamed Greece. Greece was ordered to pay Bulgaria £45,000.
- **Its reputation:** the crisis is often called one of the League of Nations' great successes. It's often contrasted with the Corfu incident of 1923, when the League failed to stand up to Italy.

## Narration vs. the record

- **"Reportedly chasing his dog":** the stray-dog story is how the crisis is popularly remembered, but historians debate it. The Greek government's own version at the time was an attack on a border post, with no dog in it. The Short shows the dog story as a story, and the chips say so ("The story says…", "Greece's version: … No dog.").
- **Casualties:** figures differ between sources. Around 50 people are usually said to have died, many of them Bulgarian civilians. The Short doesn't show anyone being killed or put a number on screen.
- **"Bulgaria refused to back down":** Bulgaria didn't give in to Greece, but it didn't fight back either. Its army was told not to resist, and it took the dispute to the League. The Petrich shot shows soldiers and townspeople standing firm without firing.
- **The day counter:** it runs from 0 on 22 October to 6 on 28 October. The values shown in between (1 day at Petrich and in Sofia, 4 days in Paris) are approximate.

## Simplifications

- Every soldier, official, operator and delegate is a generic composite character, not a likeness. Pangalos, Briand, Rumbold and the other real people are never shown. The uniforms (Greek khaki with a kepi, Bulgarian grey-green with a peaked cap) carry no insignia.
- The two shots, the dog stopping, and the dog running back to its owner are a dramatization of the popular story. Nobody recorded the moment, and the shots fired at the soldier miss.
- The border in the Belasitsa mountains is stylized: a meadow and a track along a forested crest, with two border huts and a sentry box. The border stones are simplified markers.
- Petrich, the Sofia office, the Paris Council room and the archive are stylized. Whether the Greek army actually entered Petrich isn't shown; the Short only says they marched towards it.
- The newspaper front page and the typed pages are props with made-up layouts. They aren't copies of real 1925 papers.

## Sources

The facts above were checked against web search results summarizing the pages below. The full pages themselves couldn't be opened from the build environment.

- Wikipedia: Incident at Petrich; Theodoros Pangalos
- BTA (Bulgarian News Agency): the 1925 border incident and the League of Nations
- TIME magazine archive (1925): reports on the Greco-Bulgarian crisis
- University teaching pages and history-revision sites on the League of Nations' successes (the Greek–Bulgarian dispute)

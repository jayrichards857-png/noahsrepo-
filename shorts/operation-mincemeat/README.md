# The man who never was (Operation Mincemeat, 1943)

A 43-second vertical (1080×1920) low-poly 3D documentary Short, set to the supplied narration (40.4 s of voice plus an end card). In 1943 British intelligence dressed the body of a dead man as a Royal Marines officer, "Major William Martin". They chained a briefcase of fake secret letters to him and let the sea carry him ashore in Spain. The letters said the Allies would invade Greece and Sardinia, not Sicily. German intelligence believed them.

The narrator is the blocky guy with curly brown hair and a black tee. He opens the Short in a London intelligence office and closes it at the grave in Huelva.

## Find the bun guy

The guy with the bun (thin moustache, soul patch, silver chains, black tee) is hidden in the London street shot (**4.45–6.95 s**). He's on the right-hand pavement, leaning on the second lamp post with a newspaper, and peeking over it at the camera.

## Shots

| Time (s) | Shot |
|---|---|
| 0–4.45 | January 1943, a London intelligence office: the narrator, a map of the Mediterranean, the briefcase and its chain on the desk. |
| 4.45–6.95 | Whitehall, 1943: taped windows, sandbags, a red bus, taxis, barrage balloons and a clock tower in the haze. |
| 6.95–10.5 | Two officers open the file marked OPERATION MINCEMEAT / MOST SECRET. |
| 10.5–15.55 | A fake identity from above: love letters, a photo of "Pam", a ring receipt and a bank overdraft letter. A rubber stamp is inked and pressed onto the naval identity card as "Major William Martin" is spoken. |
| 15.55–18.65 | The letter goes into the briefcase. The officer pushes the lid over and it falls shut. |
| 18.65–22.4 | The map table: an officer points from Greece ("the fake target") to Sicily ("the real target"). |
| 22.4–25.2 | Off Huelva, 30 April. A submarine slips away and dives before dawn. The body floats face down in a life jacket with the briefcase. A sardine boat finds him in the morning; the clock runs from 04:15 to 09:30. |
| 25.2–27.85 | May, a night office in Madrid: the letter is photographed under a copy camera, and the flash goes off. |
| 27.85–32.65 | 12 May, German high command: officers push their pieces to Sardinia and Greece with map rakes. |
| 32.65–35.85 | 10 July, Sicily: landing craft run in, the ramp drops and soldiers wade ashore as the countdown hits 0. |
| 35.85–43.0 | Huelva today: the headstone, then the narrator at the grave, and the end card. |

## Files

- `scene.js`: the whole timeline (11 shots), the cast, the cameras and the lighting for each shot. Every frame is a pure function of time, and shots cross-dissolve over 0.3 s.
  - Hands always reach real targets. The torso leans until the arm can reach; held sticks (the pointer and the map rakes) are posed as an arm plus a stick.
  - Map labels follow points projected from the 3D camera.
- `sets.js`: the sets and props.
  - The office: parquet, a green dado, a taped window, filing cabinets, a desk lamp, telephone and typewriter, a wall map and clock.
  - The Whitehall street, the map room, the Madrid office and the sea off Huelva, with a submarine and a sardine boat.
  - The Sicilian beach with landing craft, ships and aircraft, and the Huelva cemetery.
  - The props: the folder, the identity card, the pocket litter, the stamp, the briefcase and its chain.
  - The map relief is built from Natural Earth coastlines: `tools/mask.mjs` turns the world-atlas data into the land grid in `medmap.json` (`cd tools && npm install && node mask.mjs ../medmap.json`).
- `blocky.js`: the character rig. This Short adds an officer's peaked cap, a Brodie helmet, a beret and an inflated life jacket.
- `overlay.js` and `index.html`: the on-screen graphics, in the SunshineStudios palette of cream and gold, with red for keywords.
  - On top, a month and place header with a big year. It becomes a clock at sea and runs from 1943 to 2026 at the grave.
  - Top left, a countdown of "days until the real invasion" (167 → 0).
  - The title, word-by-word italic captions, fact chips, the "Major William Martin" card, map pins and the end card.
- `body.py` → `mix.py` and `master.sh`: the soundtrack, mixed under `narration.mp3` and mastered to −14 LUFS with a −1.5 dBTP ceiling. Every sound is synthesized with numpy, with no samples and no licensed music.
  - **The score** is an original 1940s spy-thriller cue in D minor for pizzicato strings, clarinet, muted trumpet, a brass section, snare and timpani.
  - **How it follows the story:**
    - A walking pizzicato and a clarinet theme open the Short, with a dark brass chord on "dead man".
    - A horn call plays over a brushed snare for London.
    - A clock-like pulse and a snare roll build to a bright D-major brass hit on "Major William Martin".
    - Low tremolo plays for the false documents. A march builds to "Greece", with a hit on "Sicily".
    - Night bells play at sea, then strings swell with the dawn.
    - A sneaky low pizzicato plays in Madrid, with a brass sting on the camera flash. Timpani pulse under the German map moves.
    - At Sicily there's a held breath, then a D-major fanfare as the ramp drops.
    - The theme returns in D major at the grave and comes to rest.
  - **Sound effects and ambience:** office room tone and a ticking clock; the street, the bus, footsteps and a far taxi horn; the file opening; the stamp on the ink pad and on the card; the letter sliding in, the lid shutting with its catches, and a pat. There's the pointer tapping the map and the submarine's diesels fading as it dives. The sea brings bubbles, gulls and the sardine boat's put-put engine. Madrid has crickets outside, a shutter and the flash. In the map room, pieces scrape across the board. At Sicily: the landing craft's engine, ramp chains, the ramp hitting the water, boots on steel and then splashing, aircraft overhead and naval guns far off. At the end, birds and a church bell across Huelva.
  - **Overlay sounds** (header changes, counter ticks, chips, the name card and map pins) come from `events.json`, which `ev.js` exports from the page.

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

- **The plan:** Operation Mincemeat was run by British naval intelligence and MI5 in 1943. It aimed to convince Germany that the Allies' next target after North Africa was Greece and Sardinia, not Sicily.
- **The man:** the body was that of Glyndwr Michael, a homeless Welshman who died in London in January 1943 after swallowing rat poison. (Sources differ on the exact date; the countdown starts from 24 January.) He was given the identity of "Major William Martin, Royal Marines".
- **Pocket litter:** to make "Martin" believable, he carried love letters and a photo from a fiancée called "Pam", a receipt for an engagement ring, and a letter from Lloyds Bank about an overdraft of £79 19s 2d, among other things.
- **The letters:** the key document was a personal letter from Lieutenant-General Sir Archibald Nye to General Sir Harold Alexander. It pointed to a landing in Greece and treated Sicily as only a cover story. It was written by a real general so that it would ring true. A second letter, from Lord Louis Mountbatten, joked about sardines to point at Sardinia. The briefcase was chained to the body.
- **Off Huelva:** the submarine HMS Seraph left the Clyde on 19 April with the body in a sealed canister. Before dawn on 30 April (about 04:15) it surfaced about a mile off Huelva, on the southwest coast of Spain, and slipped the body into the sea in a life jacket. A local fisherman found it that morning, at about 09:30.
- **German intelligence:** Spain was neutral but friendly to Germany. The letters were secretly opened, photographed and resealed, and the copies reached German intelligence. The letters were handed back to the British about two weeks later, and the British could tell they had been opened.
- **The result:** in May 1943 German high command ordered the defence of Sardinia and the Peloponnese strengthened. The 1st Panzer Division was moved from France to Greece. The countdown's 12 May date follows the directive date given in the sources consulted.
- **Sicily:** the Allied invasion of Sicily, Operation Husky, began on 10 July 1943. The countdown runs to that day: 167 days from 24 January, 156 from 4 February, 82 from 19 April, 71 from 30 April and 59 from 12 May.
- **The grave:** "Major William Martin" was buried with military honours in Huelva. In 1996 a historian identified him as Glyndwr Michael, and his real name was added to the headstone later in the 1990s. The Commonwealth War Graves Commission looks after the grave.

## Narration vs. the record

- **"Helped change the course of the war":** that it fooled Hitler and his staff is well documented, through German orders and intercepted messages. How much it changed the outcome is debated. Sicily was taken in 38 days, but historians differ on how much the deception lowered Allied losses.
- **"A dead man":** a few writers have argued that the body was a different man, a sailor from HMS Dasher. That is a minority view, and the Short follows the standard account (Glyndwr Michael).

## Simplifications

- Every officer, the Madrid photographer and the fishermen are generic composite characters, not likenesses. The planners Ewen Montagu and Charles Cholmondeley, the generals and the German commanders are never shown.
- The German officers wear plain field grey with no insignia, and no Nazi symbols appear anywhere.
- The body is shown only briefly, face down in its life jacket, never in a graphic way. The real body was sealed in a canister of dry ice for the journey, which isn't shown.
- The briefcase floats beside the body rather than being shown on its chain. The rubber stamp is a dramatization: the real identity card carried the official stamps it needed, but nobody filmed it being stamped.
- The photographing of the letter is staged with a copy stand in Madrid. Where and exactly how the letters were opened and copied are told differently in different accounts.
- The map moves are symbolic. Pieces go to Sardinia and to Greece, and the chip mentions the panzer division sent from France to Greece. The real redeployments were larger and spread over weeks.
- The countdown dates in shots 1–3 (24 January, 4 February) mark the man's death and the planning, and are approximate.
- The Whitehall street, the map room, the landing beach and the cemetery are stylized. The Huelva headstone's wording is approximated, and its lower lines are deliberately blurred.

## Sources

The facts above were checked against web search results summarizing the pages below. The full pages themselves couldn't be opened from the build environment.

- Wikipedia: Operation Mincemeat; Glyndwr Michael; HMS Seraph; Allied invasion of Sicily
- Commonwealth War Graves Commission: the record for Glyndwr Michael ("served as Major William Martin, RM"), Huelva
- The National WWII Museum: articles on Operation Mincemeat
- History.com and the Imperial War Museums: Operation Mincemeat summaries

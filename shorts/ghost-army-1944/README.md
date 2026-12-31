# The Ghost Army, 1944–1945

A 52-second vertical Short about the American unit that fought with rubber tanks, recorded sound and fake radio messages. Low-poly blocky 3D, rendered frame by frame with Three.js. The voice is the supplied narration (`narration.mp3`).

Video: `ghost-army.mp4` (1080×1920, 30 fps, 51.6 s).

## Shots

| Time | What you see |
|---|---|
| 0–2.1 | Four soldiers pick up a Sherman tank and turn it round, in a French field with hedgerows, cows, a village and wooded hills behind. |
| 2.1–3.3 | They carry it past two Frenchmen with bicycles, who cannot believe it. |
| 3.3–5.6 | An army seen through field glasses, and the German officer who is looking at it. |
| 5.6–7.7 | **The narrator** pushes a finger into the armour. Curly hair, pale field jacket, web belt with canteen, wool trousers, canvas leggings, russet boots. The outfit stays the same for the whole video. |
| 7.7–12.7 | Camp Forrest, Tennessee, 20 January 1944: the recruits arrive, and the camera climbs until 1,100 men fill the camp. |
| 12.7–15.6 | One barrack, three bays: artists, actors, sound men. |
| 15.6–18.3 | The real thing: steel Shermans in a village street. |
| 18.3–21.2 | A rubber one swells up from a flat bundle. Two men walk past carrying a jeep. |
| 21.2–24.4 | A wire recorder, then the loudspeakers on a half-track. The recorded army appears as outlines in the dark. |
| 24.4–29.3 | A radio operator in the back of a truck, another unit's number stencilled on a bumper, and flags pushed into place on a German map. |
| 29.3–34.7 | A German trench, and over its edge the "army" on the far side of a river, with campfires, trucks, woods and hills behind. Then the wood full of empty tents. |
| 34.7–38.7 | The operations as pins on a map, then the decoys near the Rhine from the air. |
| 38.7–44.2 | The files are stamped SECRET, the years go by, and in 1996 they are opened. |
| 44.2–46.0 | A veteran tells his family. |
| 46.0–51.6 | Back to the field: mist, and the tank from the first shot has its plug pulled. End card. |

## Facts used

- The 23rd Headquarters Special Troops was activated on 20 January 1944 at Camp Forrest, Tennessee, with about 1,100 men in four units: the 603rd Camouflage Engineers (many of them artists, with the inflatables), a signal company (fake radio traffic), the 3132nd Signal Service Company (sound) and the 406th Combat Engineers.
- The radio men learned to imitate another operator's way of sending Morse code. The sound men played recordings from spools of wire through 500-pound speakers on half-tracks.
- They painted other units' markings on their vehicles, and at Brest they lit fires, pitched tents and hung out laundry for the enemy to see.
- A rubber Sherman weighed 93 pounds. A real one weighed more than 30 tons.
- Their last and largest operation was Viersen, 18 to 24 March 1945, near the Rhine. They posed as the 30th and 79th Infantry Divisions, with nearly 100 extra rubber vehicles for each, and rubber guns besides.
- A bill awarding them the Congressional Gold Medal was signed on 1 February 2022.

The 21 pins on the map stand for operations named in the unit's own history, each placed at or near the area that history describes. They are approximate: some operations covered a wide front.

Things to know about the narration and the story:
- **"Activated in 1944 … classified until 1996."** Most accounts give 1996, but the secret was not airtight. *Smithsonian* magazine printed an article about the unit in April 1985.
- **Actors.** Accounts list actors among the men's civilian jobs, next to artists, architects, set designers, engineers and lawyers. The men also acted on the job, wearing other units' shoulder patches.
- **How far the sound carried.** Sources disagree. Wikipedia says 15 miles. The unit's history site quotes an observer who found it convincing within about 2.5 miles. The video gives no distance.
- **Strength.** Accounts of how many men they could appear to be run from 30,000 to 40,000. The counter shows 30,000, about two divisions.

What is staged or simplified:
- The men with bicycles come from a story told by veteran Arthur Shilstone, about two Frenchmen who saw four Americans pick up a tank. How they looked is invented, and the exact place is not known.
- The officer with field glasses, the map room, the archive and the family in 1996 are imagined scenes.
- The camp, the village, the river and the wood are simplified period settings, not measured copies.
- The ghost badge is left out, because the unit did not wear it during the war.
- Nobody in the video is a portrait of a real person.

## Sources

Read: [Ghost Army Legacy Project, unit history](https://ghostarmy.org/about/history) and its copy of the [Official History of the 23rd](https://ghostarmy.org/thearchive/Official-History-of-the-23rd/intro/), and [Ghost Army](https://en.wikipedia.org/wiki/Ghost_Army) (Wikipedia).

Also used, some only as excerpts in search results: [Smithsonian Magazine](https://www.smithsonianmag.com/history/when-an-army-of-artists-fooled-hitler-71563360/), [Task & Purpose](https://taskandpurpose.com/culture/ghost-army-wwii/), [Live Science](https://www.livescience.com/wwii-ghost-army.html), [HistoryNet](https://www.historynet.com/new-museum-exhibit-reveals-secrets-of-world-war-iis-ghost-army.htm), [National WWII Museum](https://www.nationalww2museum.org/war/articles/wwii-museum-exhibit-ghost-army), [History.com](https://www.history.com/news/ghost-army-world-war-ii), [99% Invisible](https://99percentinvisible.org/episode/show-of-force/) and [Hackaday](https://hackaday.com/2015/12/16/rubber-tanks-and-sonic-trucks-the-ghost-army-of-world-war-ii).

## Sound

Everything except the voice is synthesized in `body_main.py`: no samples and no existing music. The score is original, in D minor: a wartime march for strings, brass and field drums, haunted by a theremin that plays the "ghost" tune. When the files are opened, the same march comes back in D major, slow and warm. Then the air goes out of the tank. Mastered to −14 LUFS.

## Rebuild

```
npm install
bash build.sh      # scene.js from nm/
npm run events     # overlay times for the sound
npm run mix        # score, effects, mix, master (python3 with numpy, and ffmpeg)
npm run frames     # 1548 frames, three workers (each needs 3 to 4 GB of memory; start it again if a browser crashes, finished frames are kept)
npm run video
```
The vehicles are in `army.js`, the people in `cast.js`, the landscapes in `field.js` and `field2.js`, the rooms and the map in `quarters.js`. The shots are in `nm/`. `npm run clipcheck` tests every person, limb by limb, against everything near them. `npm run popcheck` looks for things that appear or vanish in view, `npm run zcheck` for surfaces that flicker against each other. `python3 jump.py` looks through the finished frames for things that jump in a single step. That last check runs with contact shading off, so look at far slopes in the finished frames too: the shading is faded out beyond 44 metres (`engine.js`) because it left dark specks there.

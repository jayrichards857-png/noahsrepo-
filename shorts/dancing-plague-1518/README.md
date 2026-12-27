# The Dancing Plague of 1518 (Strasbourg)

A 50-second vertical Short about the summer when a street in Strasbourg started dancing and could not stop. Low-poly blocky 3D, rendered frame by frame with Three.js. The voice is the supplied narration (`narration.mp3`).

Video: `dancing-plague-1518.mp4` (1080×1920, 30 fps, 50.4 s).

## Shots

| Time | What you see |
|---|---|
| 0–2.7 | POV: market day below the cathedral. One woman is already whirling. On "suddenly" the whole square starts, and so do your own hands. |
| 2.7–5.4 | A priest, a physician and a soldier shrug over somebody's dropped shopping and two hens. The camera rises over the dancing crowd. |
| 5.4–8.8 | **The narrator** on the tanners' quay: slashed red sleeves, brown laced jerkin, white collar, green hose with garters, belt pouch. The cube hair is the same as in the earlier Shorts. |
| 8.8–10.2 | Over the roofs to the cathedral with its single spire. Storks cross. |
| 10.2–11.8 | A map: today's France is shaded and a pin drops on Strasbourg. |
| 11.8–15.7 | Frau Troffea in her lane. A foot taps, and then she cannot stop. There is no music here, only her shoes. |
| 15.7–18.6 | Six days in three seconds. Each morning more of the watchers have joined in. |
| 18.6–20.1 | More than thirty dancers. |
| 20.1–21.7 | A quill fills a chronicle page with little dancing figures. |
| 21.7–24.2 | The camera lifts until about 170 figures fill the square. |
| 24.2–26.4 | The council has no idea. The physician holds up a flask, an old hound sleeps through it. |
| 26.4–29.4 | Carpenters hammer a stage together, then hired pipers and drummers play on it. |
| 29.4–31.7 | **The narrator** in a guild hall, where strong men hold up exhausted dancers. |
| 31.7–33.9 | A poor house at night. A man's foot starts to tap. |
| 33.9–35.1 | People kneel before Saint Vitus. |
| 35.1–38.2 | A bread queue in the rain in front of a closed granary. |
| 38.2–41.4 | A wagon brings dancers to the shrine near Saverne. Red shoes with crosses slow down and stop, behind a row of the shoes people took off. |
| 41.4–44.4 | **The narrator** at an old book in the archive. |
| 44.4–45.9 | The same lane at dusk in 1518, then today. |
| 45.9–50.4 | **The narrator** among the cafés, until his own foot starts. End card. |

## Facts used

- It began in mid-July 1518. Many accounts give July 14, when a woman danced outside her half-timbered house, with no music, for about a week.
- More than thirty people had joined within days. By August the figures run from 50 to 400. One chronicle says 400 within a month.
- Physicians blamed "overheated blood" and advised letting people dance it out. The council opened guild halls, had stages put up in the horse and grain markets, and paid pipers, drummers and strong people to keep the dancers upright. It made things worse, and the council then banned public dancing and music.
- Dancers were taken by wagon to a shrine of Saint Vitus near Saverne. They were given small crosses and red shoes with crosses painted on them. By early September it was over.
- The historian John Waller explains it as mass psychogenic illness: people under extreme stress from famine and disease, who believed that Saint Vitus could curse them with dancing. He finds the ergot (poisoned rye) theory unlikely.
- Strasbourg was then a free imperial city of the Holy Roman Empire, not a French one. The cathedral's single 142 m spire was finished in 1439.

**Where to be careful.**
- The name Frau Troffea comes from later chronicles. The video says so on screen.
- Some retellings say that many dancers died. According to the sources below, no document from 1518 records a death count, so the video neither shows nor mentions deaths.
- Waller's explanation is a theory. The video labels it as one, and the end card says that nobody knows for certain.
- For National Geographic and The Public Domain Review we could only read excerpts in search results, not the full articles.

What is dramatised or simplified:
- Time and place are squeezed. The dancing did not begin everywhere at one moment, and the square is a mixture of the city's markets, not one exact spot.
- The six-day counter follows the "about a week" of the accounts. Which neighbour joined on which day is invented.
- The faces, the houses, the lane, the shrine and the pages of the chronicle are our designs. So is the "same lane today".
- The clothes follow general knowledge of dress on the Upper Rhine in the 1510s, not a source listed here.
- The council scene, the tapping foot in the poor house, the bread queue, the man at the granary and the row of old shoes at the shrine are staged to picture hunger and fear.
- The narrator is a guide, not a real person.

## Sources

[Wikipedia: Dancing plague of 1518](https://en.wikipedia.org/wiki/Dancing_plague_of_1518), [The Public Domain Review](https://publicdomainreview.org/essay/the-dancing-plague-of-1518/), [National Geographic](https://www.nationalgeographic.com/history/article/dancing-plague-of-1518-strasbourg-choreomania), [History.com](https://www.history.com/articles/what-was-the-dancing-plague-of-1518), [Observatory](https://observatory.wiki/How_a_Month-Long_Dancing_Plague_Drove_Hundreds_in_1518_to_Dance_to_Collapse), [Strasbourg Walk](https://strasbourgwalk.com/strasbourg-dancing-plague/), [A. M. Blackmere](https://amblackmere.substack.com/p/the-dancing-plague-of-strasbourg). The city: [German History in Documents and Images](https://germanhistorydocs.org/en/from-the-reformations-to-the-thirty-years-war-1500-1648/constitution-schwoerbrief-of-the-imperial-city-of-strasbourg-1482), Wikipedia ([History of Strasbourg](https://en.wikipedia.org/wiki/History_of_Strasbourg), [Cathedral](https://en.wikipedia.org/wiki/Strasbourg_Cathedral)).

## Sound

Everything except the voice is synthesized in `body_main.py`: no samples and no existing music. One dance tune in D runs through the score, written for shawms, pipe, tabor and hurdy-gurdy at 125 beats a minute, and the feet in the picture land on the same beat. Frau Troffea gets no tune, only her steps over low strings. The band piles up day by day, plays in a bright key for the hired pipers, turns sour in the guild hall, and slows to a stop at the shrine. At the end a single pipe starts again. Hammers, the quill, storks clapping their bills, rain, the wagon and the bells are timed to the picture. Mastered to −14 LUFS.

## Rebuild

```
npm install
bash build.sh                 # scene.js from nm/
node ev.js && npm run mix     # needs python3 with numpy, and ffmpeg
npm run frames                # 1512 frames
python3 qa.py                 # jumps that are not shot changes
npm run video
```
The city, the lane, the quay and the map are in `town.js` and `strass.js`, the interiors and the shrine in `rooms.js`, the people in `cast.js`, and the dance steps and crowd figures in `dance.js`. The shots are in `nm/`. `npm run clipcheck` tests every person, limb by limb, against everything near them, and `node selfck.js` tests each person's legs and arms against their own clothes and head in every dance step. `npm run zcheck` looks for flickering surfaces, `node smooth.js` for jerky motion and `node blockck.js` for anything standing in front of the camera.

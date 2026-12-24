# The City Under The Basement (Derinkuyu, 1963)

A 48-second vertical Short about the man who knocked down a wall in his basement and found Derinkuyu, an underground city in central Turkey. Low-poly blocky 3D, rendered frame by frame with Three.js. The voice is the supplied narration (`narration.mp3`).

Video: `derinkuyu.mp4` (1080×1920, 30 fps, 47.6 s).

## Shots

| Time | What you see |
|---|---|
| 0–2.7 | POV: your hammer hits the basement wall twice and it comes down. |
| 2.7–5.3 | Pull back out of the cellar: the whole buried city lights up, level by level, under the village. |
| 5.3–8.0 | **The narrator** in the village, 1963 (khaki field shirt, red neckerchief, satchel, boots), with the same cube hair as in the earlier Shorts. |
| 8.0–10.1 | The homeowner at work with a pick. |
| 10.1–12.4 | From inside the passage: his lamp appears in the gap. |
| 12.4–14.7 | **The narrator** beside the broken wall. |
| 14.7–16.3 | A map of Turkey. The pin goes in at Derinkuyu. |
| 16.3–20.7 | Down through the levels. |
| 20.7–24.6 | A tunnel by lamplight, a kitchen, a storeroom, and straight down the well. |
| 24.6–26.7 | The church. |
| 26.7–28.7 | A hall full of families. |
| 28.7–33.9 | The stone door rolls shut. The raiders pound on the other side. |
| 33.9–37.9 | Whole communities living below. |
| 37.9–41.4 | **The narrator** back in the sun, then the camera sinks through the ground under his feet. |
| 41.4–43.2 | A family at supper, right on top of it. |
| 43.2–47.6 | The lamps come on again. End card. |

## Facts used

- The usual account: in 1963 a local man renovating his house broke through a wall and found a passage. His name was not recorded. Another version says his chickens kept vanishing through a gap.
- Derinkuyu goes down about 85 m (280 ft). Eighteen levels is the figure usually quoted. About eight are open to visitors.
- It is said to have had room for up to 20,000 people. Some sources say 10,000.
- It has stables, kitchens, wine and oil presses, storerooms, wells, churches and a school room.
- The passages are low and narrow, so attackers would have had to come through stooped and in single file. This is widely repeated by travel and history sites.
- Round stone doors weighing up to about half a ton were rolled across the passages from the inside.
- Shafts brought in fresh air and carried away smoke from the kitchens. The main one, about 55 m deep, was also a well.
- Who dug it first, and when, is still argued about.

**Where the narration stretches it.** It says people lived above the city "for centuries without knowing". That is not right. Cappadocian Greeks knew the tunnels and hid in them into the 20th century. They had to leave in the 1923 population exchange, so the place was forgotten for about 40 years, not for centuries. The video says so on screen, in a caption, in the "forgotten since" counter and on the end card.

What is dramatised or simplified:
- The cutaway of the city is our own layout. It is not a survey and not to scale, and it shows eight levels.
- The homeowner, villagers, families, priest and raiders are invented block figures. The raid is a general one, not a recorded event.
- The village street and house are typical of the area, not copies of real buildings.

## Sources

[History.com](https://www.history.com/articles/derinkuyu-turkey-underground-city), [Atlas Obscura](https://atlasobscura.com/places/derinkuyu-underground-city), [Big Think](https://bigthink.com/strange-maps/derinkuyu-underground-city/), [IFLScience](https://www.iflscience.com/in-1963-a-man-found-an-ancient-underground-cave-city-while-renovating-his-house-82395), [Snopes](https://www.snopes.com/fact-check/man-unearths-underground-city-turkey/), [Engineers Ireland](https://www.engineersireland.ie/Engineers-Journal/Civil/worlds-largest-underground-city-at-derinkuyu-shows-off-genius-of-ancient-urban-planning), [Greek Reporter](https://greekreporter.com/2025/03/30/greeks-of-cappadocia-turkey/) and Wikipedia on the [underground city](https://en.wikipedia.org/wiki/Derinkuyu_underground_city). They were read as search results and summaries, and some of the numbers differ between them. The map outlines come from [Natural Earth](https://www.naturalearthdata.com/) (public domain).

## Sound

Everything except the voice is synthesized in `body_main.py`: no samples and no existing music. The score uses a long-necked lute, a breathy flute, a goatskin frame drum, low strings and voices. It starts on one held note in the cellar, opens up as the lamps come on, goes hollow in the passage, steps down with each level, holds a sung chord for the church, turns to drums for the door, and settles on the last frame. The hammer, falling blocks, pick, map pin, rolling stone, raiders and lamps are timed to the picture. Mastered to −14 LUFS.

## Rebuild

```
npm install
bash build.sh                 # scene.js from nm/
node ev.js && npm run mix     # needs python3 with numpy, and ffmpeg
npm run frames                # 1428 frames
python3 qa.py                 # jumps that are not shot changes
npm run video
```
The rock is built in `cave.js`, the rooms and the cutaway in `city.js`, the props in `props.js`, the shots in `nm/`. `npm run clipcheck`, `npm run rockcheck`, `npm run zcheck` and `node smooth.js` look for overlapping objects, people touching the rock, flickering surfaces and jerky motion.

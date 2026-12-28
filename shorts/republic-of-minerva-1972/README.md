# The Republic of Minerva

A 55-second vertical Short about the man who tried to build his own country on a reef in the Pacific in 1972. Low-poly blocky 3D, rendered frame by frame with Three.js. The voice is the supplied narration (`narration.mp3`).

Video: `republic-of-minerva-1972.mp4` (1080×1920, 30 fps, 55.4 s).

## Shots

| Time | What you see |
|---|---|
| 0–2.3 | POV: you push a flagpole into the sand and the flag opens. |
| 2.3–4.2 | Michael Oliver sets a paper flag on a model island. |
| 4.2–7.1 | North and South Minerva from the air. |
| 7.1–8.8 | Oliver on a balcony in Las Vegas. |
| 8.8–10.6 | POV: the plan unrolls over a sea chart. |
| 10.6–12.3 | Hotels and houses pop up on the model island. |
| 12.3–15.1 | **The narrator** walks past the counters for taxes, welfare, subsidies and controls as the shutters come down. Teal hibiscus shirt, white T-shirt, cream flares, canvas shoes, shell necklace. The outfit stays the same for the whole video. |
| 15.1–17.3 | High tide: the narrator is standing in the sea. |
| 17.3–19.3 | Under the water, on top of the reef. |
| 19.3–21.8 | A tug pulls a barge of sand across the map from Australia. |
| 21.8–25.3 | The crane drops its sand, and the island grows. |
| 25.3–26.6 | The flag goes up the marker. |
| 26.6–27.9 | POV: the 35-dollar Minerva coin. |
| 27.9–31.7 | The declaration is typed, and the letters are stamped. |
| 31.7–34.2 | The whole Republic, and the empty ocean around it. |
| 34.2–38.6 | The palace in Tonga, and King Tāufaʻāhau Tupou IV with the news. |
| 38.6–39.9 | POV: a pen rings both reefs on the chart in one stroke. |
| 39.9–42.6 | The ferry *Olovaha*, soldiers and a brass band. One flag comes down and another goes up. |
| 42.6–45.5 | The sea takes the island back, and the flag goes under with it. |
| 45.5–49.5 | A sandcastle with its own flag, and a wave. |
| 49.5–55.4 | The narrator with a globe. End card. |

## Facts used

- Michael Oliver was a Lithuanian-born property developer in Las Vegas. His plan was a state with no taxes, welfare, subsidies or economic controls, living on tourism, fishing and light industry.
- The Minerva Reefs are about 485 km (300 miles) southwest of Tongatapu, Tonga's main island. North Minerva is roughly a ring. South Minerva has two joined lagoons.
- In 1971 barges brought sand from Australia. The builders also made mounds of coral and concrete with tall markers for a flag.
- Independence was declared on 19 January 1972 in letters to neighbouring countries.
- The Republic had its own coin: 35 Minerva dollars.
- On 15 June 1972 Tonga proclaimed its claim to the reefs, under the names Teleki Tokelau and Teleki Tonga. The expedition followed within days and raised the Tongan flag. A brass band went along on the *Olovaha*.

Things to know about the narration and the story:
- Tāufaʻāhau Tupou IV is described as taking part himself. Sources disagree on the exact days of the landing, so the label says only "June 1972".
- The reefs are awash at high tide, so "wasn't even above the ocean" is right for most of the day. Parts do show at low tide.
- "Finished within months" fits: January to June 1972 is about five months. In 1982 another American group occupied the reef for about three weeks and was removed. Fiji also disputes Tonga's claim.
- The surviving coins are dated 1973, after the Republic had ended.

What is staged or simplified:
- We don't know whether Oliver went to the reef himself, so he is shown only in Las Vegas.
- His office, the balcony, the signs and the skyline are our designs. So are the palace verandah, the uniforms and the ship's details, which are reconstructions.
- Descriptions of the Minerva flag vary. This is a gold torch in a ring on blue.
- The countries on the four letters (Fiji, Tonga, Australia, New Zealand) and the wording of the typed page are staged.
- The two reefs are drawn closer together than they are. The tug's route and starting point are approximate.
- The counters are a joke about "very little government control", not a real place.
- The island grows in two seconds. The real work took months.
- The people are simple blocky figures. The real people are not caricatures.

## Sources

Read: [Republic of Minerva](https://en.wikipedia.org/wiki/Republic_of_Minerva), [Minerva Reefs](https://en.wikipedia.org/wiki/Minerva_Reefs) and [Queen of the Isles](https://en.wikipedia.org/wiki/Queen_of_the_Isles) (Wikipedia).

Read only as excerpts in search results: [Slate](https://slate.com/news-and-politics/2022/05/michael-oliver-republic-of-minerva-history-libertarian-micronations-tonga.html), [Cabinet](https://www.cabinetmagazine.org/issues/18/newfoundlands.php), [Flags of the World](https://www.crwflags.com/fotw/flags/to_min.html), [Papers Past](https://paperspast.natlib.govt.nz/newspapers/CHP19720701.2.133), [Queen of the Isles site](http://www.queenoftheisles.com/HTML/Republic%20of%20Minerva.html), [Artificial Islands](https://artificialislands.org/island/republic-of-minerva), [Eurasia Border Review](https://src-h.slav.hokudai.ac.jp/publictn/eurasia_border_review/Vol91/V9N1_05-Waqanivala.pdf), [Numista](https://en.numista.com/71337), [Atlas Obscura](https://www.atlasobscura.com/places/republic-of-minerva), [Yahoo](https://www.yahoo.com/news/world/articles/1972-american-millionaire-tried-build-141100482.html), [Tāufaʻāhau Tupou IV](https://en.wikipedia.org/wiki/T%C4%81ufa%CA%BB%C4%81hau_Tupou_IV) (Wikipedia).

## Sound

Everything except the voice is synthesized in `body_main.py`: no samples and no existing music. The score is original, in F. One cocky little tune does all the work: on ukulele and lap steel for the daydream, on far too much brass for the Republic, in the minor when the sea comes back, and home again for the last question. Tonga gets hollow-log drums, low brass and a small marching band. It does not quote any real anthem or any Tongan music. Mastered to −14 LUFS.

## Rebuild

```
npm install
bash build.sh                 # scene.js from nm/
node ev.js && npm run mix     # needs python3 with numpy, and ffmpeg
npm run frames                # 1662 frames
python3 qa.py                 # jumps that are not shot changes
npm run video
```
The reef, the crane barge and the aerial view are in `reef.js`, the office, the counters, the map and the desk in `rooms.js`, the palace, the *Olovaha* and the beaches in `tonga.js`, small Pacific props in `pac.js`, and the people in `cast.js`. The shots are in `nm/`. `npm run clipcheck` tests every person, limb by limb, against everything near them. `npm run zcheck` looks for flickering surfaces, `python3 flickmc.py` for anything that shows in one frame only, `node smooth.js` for jerky motion and `node blockck.js` for anything standing in front of the camera.

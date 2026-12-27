# Castle Bravo (March 1, 1954)

A 47-second vertical Short about the nuclear test at Bikini Atoll that turned out far bigger than planned, and about the people it reached. Low-poly blocky 3D, rendered frame by frame with Three.js. The voice is the supplied narration (`narration.mp3`).

Video: `castle-bravo-1954.mp4` (1080×1920, 30 fps, 46.8 s).

The tone is serious on purpose. Real people were hurt by this test. Nobody is shown injured, and there is nothing about how the weapon worked.

## Shots

| Time | What you see |
|---|---|
| 0–2.6 | POV: before dawn on a Japanese fishing boat. The western horizon lights up like a sunrise and your hands come up against the glare. |
| 2.6–4.4 | Observers in dark goggles on a ship, the fireball reflected in the lenses. |
| 4.4–6.2 | The same people from behind, with the cloud over the fleet. The shock wave arrives and papers fly. |
| 6.2–8.2 | **The narrator** in the chart room with the folder: "Operation Castle, Bravo". Chambray shirt, khaki trousers, field glasses, film badge. The cube hair is the same as in the earlier Shorts. |
| 8.2–11.2 | POV: a pin goes into the chart at Bikini, then the atoll from the air with the test site marked. |
| 11.2–13.8 | **The narrator** on the test island in February 1954: trucks, tents, a tower, workers. |
| 13.8–15.3 | An American classroom in the Cold War: a duck-and-cover drill. |
| 15.3–18.5 | The blast. A dashed outline shows the size that was expected; the cloud bursts through it. |
| 18.5–20.9 | The ash drifts east over Ailinginae, Rongelap, Rongerik and Utirik. |
| 20.9–22.5 | Ash sinking through a coral reef. |
| 22.5–25.4 | Rongelap: children catch the white flakes, then POV, a child's cupped hands. |
| 25.4–27.3 | March 3: the islanders walk down to the boats. |
| 27.3–29.6 | The deck of the Lucky Dragon No. 5, hauling its line in the falling ash. |
| 29.6–31.9 | The boat home at Yaizu on March 14. |
| 31.9–33.8 | **The narrator** in Tokyo, in front of a march. The banner says "Ban atomic and hydrogen bombs". |
| 33.8–35.3 | A radiation counter over tuna at a fish market. |
| 35.3–37.0 | POV: signing the petition. |
| 37.0–38.4 | The cloud as an old photograph. |
| 38.4–40.7 | The crater today, with a line measured across it. |
| 40.7–46.8 | **The narrator** at a shore memorial at dusk. End card. |

## Facts used

- Castle Bravo was detonated on March 1, 1954 at Bikini Atoll. It yielded about 15 megatons. The prediction was about 5 or 6 (sources differ; the video says "about 6"). It is the largest nuclear test the United States has made, about 1,000 times the Hiroshima bomb.
- The crater is about 6,500 feet wide, which is over a mile.
- The fallout was largely pulverised coral. It fell on Rongelap, Ailinginae, Rongerik and Utirik. Children on Rongelap played in it like snow. The people of Rongelap were taken off on March 3, about two days after the test.
- The Daigo Fukuryū Maru (Lucky Dragon No. 5) had 23 men aboard and was about 80 miles east of Bikini, outside the announced danger zone. The crew saw the sky in the west light up. Ash fell on them hours later. They came home to Yaizu on March 14. The radio operator, Aikichi Kuboyama, died on September 23, 1954.
- The petition against the bomb in Japan collected over 30 million signatures (figure from the Hiroshima and Nagasaki museums).
- March 1 is a national remembrance day in the Marshall Islands.

No factual error was found in the narration.

What is dramatised or simplified:
- Time is compressed. The shock wave took minutes, not seconds, to reach the ships. The cloud took minutes to grow. The 30 million signatures took more than a year.
- "Seemed to rise in the west" is our wording for what the fishermen described. The opening shot is staged.
- The ship, the test island, the village, the reef, the harbour, the market and the Tokyo street are our designs, not copies of particular places. The memorial stone on the shore is invented. The boat's white hull is an assumption.
- The atoll and island positions are simplified. The dashed outline shows the idea of "smaller", not a calculated size.
- The "old photograph" is our own 3D scene, toned and cropped, and is labelled as restaged.
- The clothes, the faces and the everyday objects follow general knowledge, not a source listed here. No real person is portrayed. The narrator is a guide.

## Sources

Read, partly as summaries: [Castle Bravo](https://en.wikipedia.org/wiki/Castle_Bravo), [Daigo Fukuryū Maru](https://en.wikipedia.org/wiki/Daigo_Fukury%C5%AB_Maru), [Bikini Atoll](https://en.wikipedia.org/wiki/Bikini_Atoll), [Rongelap Atoll](https://en.wikipedia.org/wiki/Rongelap_Atoll) (all Wikipedia).

Read only as excerpts in search results: [Brookings](https://www.brookings.edu/articles/castle-bravo-the-largest-u-s-nuclear-explosion), [Nuclear Museum](https://ahf.nuclearmuseum.org/ahf/history/castle-bravo/), [the US government's Castle Bravo history (DTRIAC)](https://apps.dtic.mil/sti/pdfs/ADA572278.pdf), [National Security Archive](https://nsarchive2.gwu.edu/nukevault/ebb459/), [OSTI evacuation study](https://www.osti.gov/servlets/purl/2372648), [Hiroshima and Nagasaki museums](https://en.hiroshima-nagasaki-museum.org/assets/doc/44/), [Remembrance Day, Marshall Islands](https://en.wikipedia.org/wiki/Remembrance_Day_(Marshall_Islands)), [Arms Control Association](https://www.armscontrol.org/index%2Ephp/node/7196), [Daigo Fukuryu Maru Exhibition Hall](https://d5f.org/en).

Coastlines on the chart: Natural Earth (public domain).

## Sound

Everything except the voice is synthesized in `body_main.py`: no samples and no existing music. One slow tune in C minor runs through the score. It is a few notes over dark water, stops when the light comes, is taken up by the full orchestra at the blast, and is then heard plainly on one piano when the ash falls on Rongelap. It becomes a march in Tokyo and ends in C major at the memorial. The opening flash has no bang, because light arrives first and the sound is late. Mastered to −14 LUFS.

## Rebuild

```
npm install
bash build.sh                 # scene.js from nm/
node ev.js && npm run mix     # needs python3 with numpy, and ffmpeg
npm run frames                # 1404 frames
python3 qa.py                 # jumps that are not shot changes
npm run video
```
The islands, the ships and the reef are in `pacific.js`, the fishing boat, Yaizu, Tokyo and the market in `japan.js`, the chart room and the classroom in `rooms.js`, the cloud in `cloud.js` and the people in `cast.js`. The shots are in `nm/`. `npm run clipcheck` tests every person, limb by limb, against everything near them. `npm run zcheck` looks for flickering surfaces, `node smooth.js` for jerky motion and `node blockck.js` for anything standing in front of the camera.

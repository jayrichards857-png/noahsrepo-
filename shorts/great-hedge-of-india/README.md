# The Great Hedge of India

A 45-second vertical Short about the wall of living thorns that British officials grew across India to protect a tax on salt. Low-poly blocky 3D, rendered frame by frame with Three.js. The voice is the supplied narration (`narration.mp3`).

Video: `great-hedge-of-india.mp4` (1080×1920, 30 fps, 45.6 s).

## Shots

| Time | What you see |
|---|---|
| 0–2.4 | POV: a bag of salt in one hand, you walk up to the hedge and prick a finger. |
| 2.4–4.1 | The line from the air, running to the horizon between fields and villages. |
| 4.1–5.2 | **The narrator** on a lookout with a brass telescope: linen jacket, green waistcoat, red neckerchief, tall boots. The outfit stays the same for the whole video. |
| 5.2–6.3 | Through the telescope: no army, just a farmer and his donkey. |
| 6.3–8.6 | POV: coins into an officer's palm, a sack of salt on the table. |
| 8.6–10.8 | A customs office. |
| 10.8–13.1 | Sambhar Lake: rakers, salt heaps and a camel caravan. |
| 13.1–15.3 | Two stacks of coins on the map: the salt tax on each side of the line. |
| 15.3–17.9 | Planting, and the hedge grows behind the narrator. |
| 17.9–19.9 | Along the thorns: babool, Indian plum, karonda, prickly pear. |
| 19.9–22.0 | Hedge, trees, a stone wall and a river gorge. |
| 22.0–24.9 | The line is drawn across the map, 4,000 km. |
| 24.9–29.0 | The mounted patrol, then the work gangs. |
| 29.0–30.7 | Night: a bag of salt comes over the top. |
| 30.7–32.8 | The narrator walks along the hedge. |
| 32.8–34.3 | Every bundle is checked at the gate. |
| 34.3–37.2 | A pinch of salt in the pot, and supper. |
| 37.2–39.0 | The upkeep book, and the money going out. |
| 39.0–40.7 | A storm tears out whole lengths of hedge. |
| 40.7–43.0 | April 1, 1879: the gate stands open. |
| 43.0–45.6 | Today: a low bank in the fields. End card. |

## Facts used

- The Inland Customs Line ran for over 4,000 km (about 2,500 miles), about the distance from London to Constantinople.
- The hedge covered only part of it. The live hedge was at least 1,300 km (800 miles) long. Elsewhere there was dry thorn, stone wall, or a ditch and bank.
- It stood at least 8 feet high and 4 feet thick, and in places 12 feet high and 14 feet thick. Plants included babool, Indian plum, karonda, prickly pear and euphorbia.
- A. O. Hume began the live-hedge trials in 1869.
- The tax was 3.25 rupees per maund (about 37 kg) in Bengal and less than a third of that elsewhere. People inside the line ate about half as much salt.
- The staff peaked at 14,188 men in 1872. Guards worked day and night shifts, and smugglers threw salt over the hedge.
- Upkeep in 1869–70 was 1.62 million rupees. Fire, storms, white ants and rats kept damaging the hedge.
- The line was given up on April 1, 1879. The salt tax itself lasted until 1946.
- In 1998 the writer Roy Moxham found a small raised bank in Etawah district that he identified as a remnant.

One thing to know about the narration: "too expensive and difficult to maintain" is a simplification. The line ended when the tax was made more equal across India and the British controlled the main salt sources, such as Sambhar Lake. The salt tax went on.

What is staged or simplified:
- The office, its people, the gate, the lookout and the kitchen are our designs, not copies of real places. No portrait of A. O. Hume or anyone else is intended.
- The map is drawn by hand. The route of the line and the shaded area are approximate.
- The two coin stacks (13 and 4) stand for "less than a third". They are not exact sums.
- Uniforms are a reconstruction. The hedge grows in two seconds; the real one took years.
- The bank at the end is a reconstruction too.
- The people are simple blocky figures.

## Sources

Read: [Inland Customs Line](https://en.wikipedia.org/wiki/Inland_Customs_Line) (Wikipedia).

Read only as excerpts in search results: [TheCollector](https://www.thecollector.com/british-empire-thorn-hedge-india/), [Atlas Obscura](https://www.atlasobscura.com/articles/colonial-india-british-hedge-salt-tax), [Amusing Planet](https://www.amusingplanet.com/2020/02/the-great-hedge-of-india.html), [Brewminate](https://brewminate.com/the-great-hedge-of-india-how-britain-built-a-2300-mile-barrier-to-tax-salt/), [Kipling Society](https://www.kiplingsociety.co.uk/rg_marque_salt.htm), [The Irish Times](https://www.irishtimes.com/news/hedging-their-bets-1.279706), [Avery Review](https://averyreview.com/issues/57/empire-salt-tax), [Live History India](https://livehistoryindia.com/story/religious-places/the-great-hedge-of-india), [Allan Octavian Hume](https://en.wikipedia.org/wiki/Allan_Octavian_Hume) (Wikipedia).

## Sound

Everything except the voice is synthesized in `body_main.py`: no samples and no existing music. The score is original, in D, over a tanpura-like drone, with sitar-like plucks, bamboo flute, hand drums and a reed organ. One short tune comes back in different moods: sharp for the thorns, warm for the people, and as a pompous fife-and-drum march for the offices. The storm breaks it up and the flute has the last word. It is inspired by the sound of Indian instruments and is not a performance of a particular raga. Mastered to −14 LUFS.

## Rebuild

```
npm install
bash build.sh                 # scene.js from nm/
node ev.js && npm run mix     # needs python3 with numpy, and ffmpeg
npm run frames                # 1368 frames
python3 qa.py                 # jumps that are not shot changes
npm run video
```
The hedge and its plants are in `hedge.js`, the plain with the patrol road and the gate in `plain.js`, the salt lake and the gorge in `lake.js`, the office, the map and the kitchen in `rooms.js`, the animals in `fauna.js` and `horse.js`, and the people in `cast.js`. The shots are in `nm/`. `npm run clipcheck` tests every person, limb by limb, against everything near them. `npm run zcheck` looks for flickering surfaces, `node smooth.js` for jerky motion and `node blockck.js` for anything standing in front of the camera.

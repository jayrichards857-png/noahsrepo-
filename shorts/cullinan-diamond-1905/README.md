# The Cullinan Diamond (1905)

A 50-second vertical Short about the largest gem-quality rough diamond ever found, and how it reached London: in the post, while everybody watched a decoy on a ship. Low-poly blocky 3D, rendered frame by frame with Three.js. The voice is the supplied narration (`narration.mp3`).

Video: `cullinan-diamond-1905.mp4` (1080×1920, 30 fps, 50.6 s).

## Shots

| Time | What you see |
|---|---|
| 0–2.6 | POV: you lower a fist-sized diamond into a plain box at a post office counter. **The narrator** is behind it, a postman in a navy tunic with scarlet piping. The outfit stays the same for the whole video. |
| 2.6–4.6 | You push the parcel across and he stamps it. |
| 4.6–7.2 | The Premier Mine, an open pit with terraces, carts and pick crews. |
| 7.2–9.0 | Frederick Wells sees a flash in the pit wall and works the stone loose. |
| 9.0–10.8 | A pin goes into the map near Pretoria. |
| 10.8–14.1 | The scales in the mine office count up to 3,106 carats. |
| 14.1–17.9 | One carat, the previous record holder (Excelsior) and the Cullinan side by side, then the crowd in the bank in Johannesburg. |
| 17.9–19.4 | A night street, everybody reading about it. |
| 19.4–21.1 | The mail route from Cape Town to England. |
| 21.1–24.6 | The plan: two stones on the table. The fake goes into the strongbox. |
| 24.6–28.3 | The strongbox goes up the gangway in front of the press, and the liner puts to sea. |
| 28.3–30.1 | The captain locks it in his safe and stands guard. |
| 30.1–33.6 | POV: the real stone goes into a plain box, gets string, stamps and a label. |
| 33.6–35.4 | The narrator drops it in with hundreds of other parcels. |
| 35.4–36.5 | London. The box is opened. It worked. |
| 36.5–39.3 | The Transvaal votes to buy it for £150,000. |
| 39.3–41.6 | Sandringham, November 9, 1907: it is presented to Edward VII. |
| 41.6–44.2 | Amsterdam, February 10, 1908: Joseph Asscher splits it, then the nine great stones. |
| 44.2–45.9 | The Great Star of Africa in the Sovereign's Sceptre. |
| 45.9–50.6 | The narrator at the Tower of London. End card. |

## Facts used

- Found on January 26, 1905 (some sources say January 25) at the Premier Mine at Cullinan, east of Pretoria, about 18 feet below the surface.
- 3,106 carats, about 621 grams. That is roughly three times the Excelsior, found in 1893.
- Shown at the Standard Bank in Johannesburg to an estimated 8,000 to 9,000 visitors.
- Detectives were put on the liner Kenilworth Castle and a parcel was locked in the captain's safe. That was the decoy. The diamond itself went to S. Neumann & Co. in London by registered post, in a plain box.
- The Transvaal's Legislative Council voted 42 to 19 for the purchase in August 1907. It was bought in October for £150,000 and presented to Edward VII at Sandringham on November 9, his birthday.
- Joseph Asscher split it in Amsterdam on February 10, 1908. It became nine major stones and 96 small brilliants. Cullinan I, the Great Star of Africa (530.2 carats), is in the Sovereign's Sceptre with Cross at the Tower of London.

One thing to know about the narration: it calls Wells a miner. He was the mine's surface manager.

What is dramatised or simplified:
- The diamond is drawn bigger than life next to the people so that it reads on a phone. The real stone was about 10 × 6 × 6 cm.
- No period photograph of the pit was found, so its shape is a reconstruction. The office, the night street, the meeting, the dock, the cabin, the sorting room, the dealers' room and the council chamber are our designs, not copies of the real rooms.
- The meeting with two stones on a table is staged. Sources describe the decoy as a parcel or packet in the safe. The large strongbox and the fake stone follow the narration.
- The ship's colours, the painting at Sandringham, the newspapers and the street crowd are invented or general knowledge. So are the men beside Wells and the colleagues around Asscher.
- The mail route is drawn as the usual one and the distance is rounded.
- The story that Asscher fainted after the blow is disputed and is left out. It took more than one attempt: the first blade broke. The video shows only the blow that worked.
- The people are simple blocky figures, not portraits.

## Sources

Read: [Cullinan Diamond](https://en.wikipedia.org/wiki/Cullinan_Diamond) and [Premier Mine](https://en.wikipedia.org/wiki/Premier_Mine) (Wikipedia).

Read only as excerpts in search results: [HISTORY.com](https://www.history.com/this-day-in-history/january-25/worlds-largest-diamond-found), [World History Encyclopedia](https://www.worldhistory.org/Cullinan_Diamond/), [Guinness World Records](https://www.guinnessworldrecords.com/news/2023/11/how-the-worlds-largest-diamond-came-to-be-part-of-the-uks-crown-jewels-760624), [EARTH Magazine](https://www.earthmagazine.org/article/january-26-1905-worlds-largest-gem-quality-diamond-unearthed/), [Royal Collection Trust](https://www.rct.uk/collection/stories/the-crown-jewels/mr-asscher-using-the-hammer-for-the-first-operation-on-the-cullinan-diamond), [RMS Kenilworth Castle](https://en.wikipedia.org/wiki/RMS_Kenilworth_Castle_(1903)), [GG Archives](https://www.ggarchives.com/OT/Ships/KenilworthCastle.html), [The Heritage Portal](https://www.theheritageportal.co.za/article/stories-diamond-mine-early-days), [Wellcome Collection](https://wellcomecollection.org/works/yy4f97vm).

Coastlines on the maps: Natural Earth (public domain).

## Sound

Everything except the voice is synthesized in `body_main.py`: no samples and no existing music. The score is a small caper in G minor for plucked strings, clarinet, bassoon, marimba and horns. It tiptoes at the post office counter, puffs itself up into a mock-grand march for the decoy, goes back on tiptoe while the real stone is wrapped, and turns to the major when the trick works. The nine stones are nine rising notes. Mastered to −14 LUFS.

## Rebuild

```
npm install
bash build.sh                 # scene.js from nm/
node ev.js && npm run mix     # needs python3 with numpy, and ffmpeg
npm run frames                # 1518 frames
python3 qa.py                 # jumps that are not shot changes
npm run video
```
The mine, its office and the bank are in `mine.js`, the post office rooms in `post.js`, the street and the meeting in `night.js`, the dock and the ship in `port.js`, Sandringham, the council, Amsterdam and the Tower in `royal.js`, the diamond in `gem.js` and the people in `cast.js`. The shots are in `nm/`. `npm run clipcheck` tests every person, limb by limb, against everything near them. `npm run zcheck` looks for flickering surfaces, `node smooth.js` for jerky motion and `node blockck.js` for anything standing in front of the camera.

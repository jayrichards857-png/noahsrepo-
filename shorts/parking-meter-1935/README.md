# The first parking meter

A 52-second vertical Short about the Park-O-Meter, the coin-operated parking meter that went up in Oklahoma City in July 1935. Low-poly blocky 3D, rendered frame by frame with Three.js. The voice is the supplied narration (`narration.mp3`).

Video: `parking-meter-1935.mp4` (1080×1920, 30 fps, 52.4 s).

## Shots

| Time | What you see |
|---|---|
| 0–3.4 | POV: your hand puts a nickel in the first meter and turns the handle. The red EXPIRED flag drops and the pointer winds to 60 minutes. |
| 3.4–7.4 | **The narrator** walks down a busy 1935 street. Green waistcoat with a watch chain, striped tie, white shirt with sleeve garters, brown pinstripe trousers. The outfit stays the same for the whole video. |
| 7.4–10.2 | A family gets the keys to a new car while a counter runs from 9.2 to 26.5 million registered vehicles. |
| 10.2–14.2 | Robinson Avenue jammed from kerb to kerb, and one driver looking for a space. |
| 14.2–18.5 | Carl Magee at the office window, then the idea on paper: a coin plus a clock makes a meter. |
| 18.5–22.8 | The 1933 working model on a college workbench, and the cover going on the finished Park-O-Meter. |
| 22.8–25.4 | A newsboy with the headline on opening day, 16 July 1935. |
| 25.4–28.2 | Workmen bolt the first meter to its post on First Street and Robinson Avenue. |
| 28.2–32.4 | A driver pays a nickel, and the hour runs down to a red flag. |
| 32.4–34.5 | A cross crowd around one meter. |
| 34.5–37.8 | Two couples pay a nickel and play bridge in the parking space. |
| 37.8–40.8 | A map: meters spread from Oklahoma City across the country, 0 to 140,000. |
| 40.8–45.0 | The same pavement in 1955, 1985 and today. |
| 45.0–48.6 | Pay, with a nickel in hand, or go round the block again. |
| 48.6–52.4 | The narrator by an expired meter while the same red car goes past twice. End card. |

## Facts used

- Carl C. Magee was a lawyer and newspaper editor in Oklahoma City, and served on the chamber of commerce's traffic committee. Downtown workers were leaving their cars in the spaces all day, so shoppers could not park.
- He applied for a patent on a coin-operated meter in December 1932. In 1933 a design contest was held at Oklahoma A&M College, and Professor Holger G. Thuesen and Gerald A. Hale built the working model known as the "Black Maria".
- The first Park-O-Meters went into use on 16 July 1935 at First Street and Robinson Avenue. A nickel bought an hour. The meters stood at 20-foot intervals, matching the painted spaces.
- The first models took a coin, had a dial to start the clockwork, and showed a pointer and a flag when time ran out.
- Some motorists were furious. Two couples paid a nickel, set up a folding table in the space and played bridge.
- Registered motor vehicles in the U.S.: 9,239,161 in 1920 and 26,546,126 in 1935 (Federal Highway Administration table MV-200).
- By the early 1940s there were more than 140,000 parking meters in the U.S. Dallas and Miami were among the early cities.

Things to know about the narration and the story:
- "Invented in 1935" is a shortcut. The idea and the first patent application date from 1932 and the working model from 1933. 1935 is when the first meters were installed. (Wikipedia dates the working model to 1935; the Oklahoma Historical Society dates its photo to 1933.)
- Sources give different numbers for the first batch: 145, 150, 174 and 175. So no number is shown.
- Not everyone was against it. Merchants were split at first, and shops without meters soon asked for them.

What is staged or simplified:
- I could not find a readable description or a clear photo of the exact 1935 model, so the meter's shape, colours, label and lettering are a period-style design of our own. The "Black Maria" is a stand-in too.
- The street is a simplified Robinson Avenue. The two Art Deco towers were built in 1931 and really stood there, but they are moved a little so that you can see them. That First Street is today's Park Avenue is my own reading of the maps, not something a source states.
- Shop names, the flour advert, the newspaper and its headline ("Meters start today") and the licence plates are invented.
- Carl Magee is a respectful blocky figure, not a portrait. Everyone else is invented, including the driver, the crowd, the officer and the bridge players.
- On the map only Oklahoma City, Dallas and Miami are placed and named from sources. The other dots stand for the spread and are not a list of cities.
- The 1955, 1985 and present-day streets are imagined versions of one pavement.

## Sources

Read: [Parking meter](https://en.wikipedia.org/wiki/Parking_meter), [Carl Magee](https://en.wikipedia.org/wiki/Carl_Magee), [First National Center](https://en.wikipedia.org/wiki/First_National_Center_(Oklahoma_City)) and [City Place Tower](https://en.wikipedia.org/wiki/City_Place_Tower_(Oklahoma_City)) (Wikipedia).

Read only as excerpts in search results, because the pages could not be opened from here: [Encyclopedia of Oklahoma History](https://www.okhistory.org/publications/enc/entry?entry=PA015), [Chronicles of Oklahoma, 1969](https://gateway.okhistory.org/ark:/67531/metadc2124049/m2/1/high_res_d/1969-v47-n02_a07.pdf), [an Oklahoma State University thesis, 1968](https://core.ac.uk/download/215201032.pdf), [Encyclopedia of the Great Plains](https://plainshumanities.unl.edu/encyclopedia/doc/egp.tra.023.html), [U.S. Patent 2,118,318](https://patents.google.com/patent/US2118318), [FHWA table MV-200](https://www.fhwa.dot.gov/ohim/Summary95/mv200.pdf), [HISTORY](https://www.history.com/this-day-in-history/july-16/worlds-first-parking-meter-installed), [Hagley Museum](https://www.hagley.org/research/news/hagley-vault/date-may-24-1938), [Smithsonian](https://dashboard.si.edu/object/dual-brand-parking-meter:nmah_763114), [JSTOR Daily](https://daily.jstor.org/when-did-we-start-paying-to-park-our-cars), [America Comes Alive](https://americacomesalive.com/the-story-of-parking-meters/), [The Spokesman-Review](https://www.spokesman.com/further-review/the-first-parking-meters).

## Sound

Everything except the voice is synthesized in `body_main.py`: no samples and no existing music. The score is original, in G, for a small 1930s western-swing band: two fiddles, clarinet, muted trumpet, tenor banjo, upright bass and brushes, over the tick of the meter's own clockwork. The band gets stuck in the traffic jam, sneaks through the workshop and plays in full on opening day. The same tune then crosses four eras in four styles, and ends as an open question on a vibraphone. Mastered to −14 LUFS.

## Rebuild

```
npm install
bash build.sh      # scene.js from nm/
npm run events     # overlay times for the sound
npm run mix        # score, effects, mix, master (python3 with numpy, and ffmpeg)
npm run frames     # 1572 frames, four workers (each needs 3 to 4 GB of memory; start it again if a browser crashes, finished frames are kept)
npm run video
```
The meters and other props are in `props.js`, the cars and the tram in `cars.js`, the street and its three later versions in `okc.js`, the showroom, office, workshop and map room in `rooms35.js`, and the people in `cast.js`. The shots are in `nm/`. `npm run clipcheck` tests every person, limb by limb, against everything near them. `npm run popcheck` looks for things that appear or vanish in view, `npm run zcheck` for surfaces that fight for the same depth, `python3 flickmc.py` for anything that shows in one frame only, `node smooth.js` for jerky motion and `node blockck.js` for anything standing in front of the camera.

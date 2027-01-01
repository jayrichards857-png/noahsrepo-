# The letter that arrived a century late

A 53.6-second vertical Short about a letter posted in Bath in February 1916 that dropped through a London letterbox in 2021. Low-poly blocky 3D, rendered frame by frame with Three.js. The voice is the supplied narration; the script is followed word for word.

Video: `lost-letter-1916.mp4` (1080×1920, 30 fps, 53.6 s).

## What happens

| Time | Picture |
| --- | --- |
| 0.0–4.7 | From inside a pillar box, the narrator posts a letter. It falls out of a front door a century later and lands on the mat among the takeaway menus. |
| 4.7–8.3 | Bath, February 1916: the tram, soldiers, the Abbey, and the narrator at the pillar box. |
| 8.3–11.1 | The mail train crosses a relief map from Bath to London. |
| 11.1–14.3 | The Sydenham sorting office. One theory: the letter slipped out of sight here. |
| 14.3–18.4 | 1916 to 2021 in one shot. Sorting rooms of each period slide past above while the letter lies under the floor. |
| 18.4–24.0 | Crystal Palace, 2021. The old letter goes through the door with the day's post. |
| 24.0–28.4 | The stamp under a magnifying glass: King George V. |
| 28.4–34.0 | Katie Marsh with her stamp album, and Christabel Mennell writing in Bath with a heavy cold. |
| 34.0–42.2 | Katie's chair empties and becomes a chair of today. The people at the address are puzzled. |
| 42.2–45.2 | Nobody at the delivery office can explain it. |
| 45.2–49.7 | "My dear Katie" is written in 1916 and read over the London of today. |
| 49.7–53.6 | The narrator with a pocket watch; another letter goes into the box. End card. |

The narrator wears a postman's uniform of the period all the way through: navy jacket with red piping, a number badge, collar and tie, red-striped trousers and a canvas bag.

## Facts used

- The letter was posted in Bath in February 1916 to Katie Marsh, wife of the stamp dealer Oswald Marsh, by her friend Christabel Mennell, daughter of a tea merchant, who was on holiday there. She wrote: "I've been most miserable here with a very heavy cold."
- It came through the letterbox of a flat in Hamlet Road, south London, in 2021. The people there saw '16 on the postmark and first thought of 2016, then noticed that the stamp showed a king and not a queen.
- They gave it to the editor of a local history magazine, the Norwood Review. His theory is that it was lost in a corner of the Sydenham sorting office.
- Royal Mail: "Incidents like this happen very occasionally, and we are uncertain what has happened in this incident."
- Bath had double-deck open-top electric trams, blue and primrose, from 1904 to 1939. The Crystal Palace was still standing in 1916; the tall transmitter was built in the 1950s.

What is staged or simplified:
- **"107 years too late"** is the narration's figure. It fits February 2023, when the story was in the news. The letter was delivered in 2021, which is 105 years after it was posted. The video shows all three dates.
- **Where the letter spent the century is not known.** The gap in the floor acts out one theory, and the video labels it as a theory.
- What Katie, Oswald and Christabel looked like is invented. The couple at the flat are invented people and not likenesses of the residents. So are the postal workers, in plain red with no company logo.
- The name is spelled Mennell in the captions, as local historians spell it. Some news reports print Mennel.
- The envelope and the letter are redrawn props based on the published photographs. Only the quoted words of the letter are legible.
- Streets, rooms and the map are simplified.

## Sources

Read: [CNN, February 16, 2023](https://www.cnn.com/2023/02/16/uk/letter-1916-london-intl-gbr-scli/index.html), [Deseret News, February 17, 2023](https://www.deseret.com/2023/2/17/23604179/london-letter-delivered-100-years-later), and on Wikipedia [Bath Tramways](https://en.wikipedia.org/wiki/Bath_Tramways), [The Crystal Palace](https://en.wikipedia.org/wiki/The_Crystal_Palace), [Crystal Palace transmitting station](https://en.wikipedia.org/wiki/Crystal_Palace_transmitting_station) and [Pillar box](https://en.wikipedia.org/wiki/Pillar_box).

Used only as excerpts in search results: [Postal Museum, postal uniforms](https://www.postalmuseum.org/collections/highlights/postal-uniforms/) and [Post Office uniforms and vehicles](https://www.igg.org.uk/gansg/00-app1/postphon.htm).

## Sound

Everything except the voice is synthesized in `body_main.py`: no samples and no existing music. The score is original, in F. It grows out of a short call in the style of a mail coachman's post horn. Horn and parlour piano play it in 1916, each decade under the floor takes a turn with its own instrument, and a soft synthesizer has it in 2021. When the letter is read, old and new play it together. Mastered to −14 LUFS.

## Rebuild

```
npm install
bash build.sh          # joins nm/*.js into scene.js and checks it
npm run frames         # 1608 frames, about 20 minutes on 4 cores
npm run events && npm run mix
npm run video
```

Checks: `npm run clipcheck`, `npm run zcheck`, `npm run popcheck`, `npm run planecheck`, and after rendering `python3 flick.py`, `python3 flick2.py`, `python3 jump.py`, `python3 qa.py`.

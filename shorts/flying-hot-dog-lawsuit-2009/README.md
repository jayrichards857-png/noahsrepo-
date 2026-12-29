# The flying hot dog lawsuit

A 57-second vertical Short about *Coomer v. Kansas City Royals Baseball Corporation*: the fan who was hit in the eye by a hot dog thrown by a team mascot in 2009, and the six years that followed. Low-poly blocky 3D, rendered frame by frame with Three.js. The voice is the supplied narration (`narration.mp3`).

Video: `flying-hot-dog-lawsuit-2009.mp4` (1080×1920, 30 fps, 57.6 s).

## Shots

| Time | What you see |
|---|---|
| 0–2.6 | POV: the mascot throws a hot dog behind his back, and it comes straight at you. |
| 2.6–4.1 | The home side trots in, with the mascot on the dugout roof behind them. |
| 4.1–5.0 | The hit, seen from the dugout. |
| 5.0–6.4 | The foil-wrapped hot dog in slow motion through the rain. |
| 6.4–7.9 | The lit ballpark from the air. |
| 7.9–10.6 | **The narrator** sells hot dogs in the aisle next to John Coomer and his father. Striped shirt, red bow tie, blue apron with gold trim. The outfit stays the same for the whole video. |
| 10.6–12.9 | Sluggerrr's entrance. |
| 12.9–15.3 | The Hotdog Launch: throws, an air gun and a cool box full of foil. |
| 15.3–17.5 | Coomer is looking at the scoreboard when it lands. |
| 17.5–21.1 | An eye exam, then a model eye whose retina peels away. |
| 21.1–23.0 | The courthouse steps in Kansas City, with the lawsuit. |
| 23.0–25.1 | Time stops, seen from the stands: the hot dog hangs in the air behind a lion who is facing the other way. |
| 25.1–29.6 | The team's lawyer and a board, then the narrator among foul balls, beach balls and popcorn. |
| 29.6–34.1 | The Missouri Supreme Court, outside and inside. The gavel falls on "ruled". |
| 34.1–38.9 | Three exhibits: foul ball ✓, broken bat ✓, hot dog ✗. |
| 38.9–42.9 | Back in the trial court. The card turns over on "twist". |
| 42.9–47.7 | The second jury, and a verdict form with 0% written in both boxes. |
| 47.7–51.9 | Six years along one table, with a model for each step. |
| 51.9–57.6 | One more hot dog. The narrator catches it and thinks. End card. |

## Facts used

- 8 September 2009, Kauffman Stadium, Detroit at Kansas City, on a wet night. John Coomer, of Overland Park, Kansas, was there with his father. He had been to about 175 Royals games.
- The mascot is Sluggerrr (three r's), a lion whose mane is shaped like a crown. The Hotdog Launch had run between innings since 2000: an air gun for the far seats, and throws by hand for the near ones.
- Sluggerrr was on the dugout roof and threw the hot dog behind his back. Coomer was looking at the scoreboard. He was later found to have a detached retina.
- He sued in February 2010. In 2011 a first jury put 100% of the fault on Coomer. The Court of Appeals reversed that in 2013.
- On 24 June 2014 the Missouri Supreme Court ruled that being hit by a mascot's hot dog "is not one of the risks inherent in watching a Royals home game" (437 S.W.3d 184), and sent the case back.
- On 17 June 2015 a second jury in Jackson County found neither side at fault: 0% and 0%.

Things to know about the narration and the story:
- The narration goes straight to the Supreme Court. The first trial, which Coomer lost, is on the narrator's card and on the table of years.
- "Six-year legal battle" counts from the throw in September 2009. From the filing of the suit it was a little over five years.
- Reports differ on whether the hot dog was in foil or bubble wrap. We use foil.
- The score of the game is left off the scoreboard because the sources we could see did not agree on it.

What is staged or simplified:
- The lion is our own blocky design with a crown-shaped mane. It is not a copy of the team's costume, and there are no team or league logos.
- The seat positions, the size of the crowd near the dugout, and the exact path of the throw are ours. About 12,000 people were there, so the real stands were emptier than ours.
- The lawyers, judges, jurors, doctor and nurse are invented figures, not likenesses. The verdict form, the lawyer's board and the card are props with our wording.
- The courthouse, the Supreme Court Building and the ballpark are simplified. The three exhibits are a way to picture the ruling. The court did not list them like that.
- Beach balls and a flying foul ball are there to show "unexpected things". We don't know that either happened that night. The places of the players on the field are staged too.

## Sources

Read: [Kauffman Stadium](https://en.wikipedia.org/wiki/Kauffman_Stadium) and [List of Major League Baseball mascots](https://en.wikipedia.org/wiki/List_of_Major_League_Baseball_mascots) (Wikipedia).

Read only as excerpts in search results: [the opinion at Justia](https://law.justia.com/cases/missouri/supreme-court/2014/sc93214.html), [CourtListener](https://www.courtlistener.com/opinion/2680265/john-coomer-v-kansas-city-royals-baseball-corporation/), [Courthouse News](https://www.courthousenews.com/hot-dog-launchcase-must-be-tried/), [KMBC](https://www.kmbc.com/article/jury-finds-no-fault-in-royals-mascot-lawsuit/3688962), [CBS Sports](https://www.cbssports.com/mlb/news/royals-mascot-sluggerrr-cleared-of-wrongdoing-in-hot-dog-accident/), [Coverage Opinions](https://www.coverageopinions.info/Vol3Issue11/Sluggerrr.html), [Baker Sterchi](https://www.bakersterchi.com/sluggerrr-can-still-swing-away), [KCUR](https://www.kcur.org/news/2021-08-25/a-man-with-a-tail-a-crown-and-a-dream-job-as-the-royals-mascot), [Washington Examiner](https://www.washingtonexaminer.com/sports/2198854/fan-injured-by-flying-hot-dog-at-royals-game-has-lawsuit-reinstated-by-mo-sc/).

## Sound

Everything except the voice is synthesized in `body_main.py`: no samples and no existing music. The score is original, in C. A ballpark organ owns the tune. When the lawyers arrive it goes on tiptoe with plucked strings and a bassoon, the high court hears it as a hymn, the jury gets a drum roll, and the organ brings it home for the last question. It does not quote any real ballpark song. Mastered to −14 LUFS.

## Rebuild

```
npm install
bash build.sh      # scene.js from nm/
npm run events     # times taken from the scene
npm run mix        # score, effects, mix, master (python3 with numpy, and ffmpeg)
npm run frames     # 1728 frames, four workers
npm run video
```
The ballpark is in `park.js`; the clinic, the courtrooms, the library and the verdict form in `rooms.js`; Kansas City and Jefferson City in `town.js`; the people and the lion in `cast.js`. The shots are in `nm/`. `npm run clipcheck` tests every person, limb by limb, against everything near them. `npm run zcheck` looks for surfaces that fight for the same depth, `python3 flickmc.py` for anything that shows in one frame only, `node smooth.js` for jerky motion and `node blockck.js` for anything standing in front of the camera.

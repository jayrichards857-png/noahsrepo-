# Brock v. Brock, 1995

A 57-second vertical Short about Robert Lee Brock, the Virginia prisoner who sued himself for $5 million and asked the state to pay. Low-poly blocky 3D, rendered frame by frame with Three.js. The voice is the supplied narration (`narration.mp3`), word for word.

Video: `brock-v-brock-1995.mp4` (1080×1920, 30 fps, 57.4 s).

## Shots

| Time | What you see |
|---|---|
| 0–4.6 | A courtroom with the same man at both tables, PLAINTIFF and DEFENDANT, pointing at himself. The judge looks from one to the other. |
| 4.6–9.4 | The prison at Chesapeake, Virginia, and Brock crossing the yard with his legal pad. |
| 9.4–14.1 | In the dormitory he writes it out by hand: "Robert Lee Brock, Plaintiff, v. Robert Lee Brock, Defendant". |
| 14.1–17.1 | He accuses the man in the washroom mirror. |
| 17.1–22.2 | The night of July 1, 1993: a tavern, blue lights, a cell door. |
| 22.2–24.8 | **The narrator** in the court's file room. Curly hair, camel blazer, blue shirt, striped tie, PRESS badge. The outfit stays the same for the whole video. |
| 24.8–32.0 | Both Brocks turn to a third man, STATE OF VIRGINIA, while a counter climbs to $5,000,000. His pockets are empty. He asks his own reflection for the money. |
| 32.0–36.0 | Twenty-three years go by at the fence, and an old Brock pays the state back out of a hand truck. |
| 36.0–40.4 | The judge is not convinced. The order is stamped DISMISSED. |
| 40.4–48.6 | His copy arrives with the mail, the folder is filed, and the story is in the papers. |
| 48.6–57.4 | The narrator on the courthouse steps, then Brock against Brock, and both of them against Virginia. The gavel falls. End card. |

## Facts used

- Brock was held at Indian Creek Correctional Center in Chesapeake, serving 23 years for breaking and entering and grand larceny.
- He wrote the seven-page lawsuit by hand and filed it in federal court in 1995.
- He said: "I partook of alcoholic beverages in 1993, July 1st, as a result I caused myself to violate my religious beliefs. This was done by my going out and getting arrested."
- He asked for $5 million, and for the state to pay it: "since I can't work and am a ward of the state". He added: "When I get out I'd pay it back".
- The Virginian-Pilot reported the split as $3 million for his wife and children and $2 million for his own support over 23 years.
- Judge Rebecca Beach Smith dismissed the case as frivolous on Thursday, April 6, 1995. The words on the order in the video are hers: "Plaintiff has presented an innovative approach to civil rights litigation. However, his claim and especially the relief sought are totally ludicrous."
- The Deseret News in Salt Lake City, Utah, printed the story on April 9, 1995.

What is staged or simplified:
- **There was no trial.** The case was dismissed on paper, so the courtroom with two Brocks is a picture of the idea, not of an event. The mirror, the turned-out pockets and the man from the State are invented for the same reason.
- **The gate in 2018** is only his promise acted out: 1995 plus 23 years. Whether he was released, and when, was not found.
- What Brock and the judge looked like is invented. So are the tavern and the arrest, beyond the date and the drinking in his own statement.
- The prison, the dormitory, the court offices and the street are simplified. The courthouse follows the general look of the 1934 federal building in Norfolk. The prison clothes follow a 1996 newspaper description: dark blue denim trousers and light blue chambray shirts.
- "The Morning Record" is a made-up newspaper. The order, the envelope and the folder are props, and no real case number is shown.
- The claim that he was the first person ever to sue himself is common online but was not confirmed, so the video does not make it.

## Sources

Read: [Deseret News, April 9, 1995](https://www.deseret.com/1995/4/9/19168705/inmate-sues-himself-for-5-million), [TIME, "Top 10 Outrageous Legal Battles"](https://content.time.com/time/specials/packages/article/0,28804,1899500_1899502_1899496,00.html), [Indian Creek Correctional Center](https://en.wikipedia.org/wiki/Indian_Creek_Correctional_Center) and [Walter E. Hoffman United States Courthouse](https://en.wikipedia.org/wiki/Walter_E._Hoffman_United_States_Courthouse) (Wikipedia).

Used only as excerpts in search results, because the pages themselves no longer open: [The Virginian-Pilot, April 8, 1995](https://scholar.lib.vt.edu/VA-news/VA-Pilot/issues/1995/vp950408/04080237.htm) and [May 1996](https://scholar.lib.vt.edu/VA-news/VA-Pilot/issues/1996/vp960531/05310525.htm).

## Sound

Everything except the voice is synthesized in `body_main.py`: no samples and no existing music. The score is original, in D Dorian, a scale that reads the same upside down. The plaintiff is a clarinet on the left. The defendant is a bassoon on the right, playing the same tune turned upside down. When both play at once, the tune argues with itself. Mastered to −14 LUFS.

## Rebuild

```
npm install
bash build.sh          # joins nm/*.js into scene.js and checks it
npm run frames         # 1722 frames, about 25 minutes on 4 cores
npm run events && npm run mix
npm run video
```

Checks: `npm run clipcheck`, `npm run zcheck`, `npm run popcheck`, `npm run planecheck`, and after rendering `python3 flick.py`, `python3 flick2.py`, `python3 jump.py`, `python3 qa.py`.

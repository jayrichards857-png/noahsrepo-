# They Drew Mickey Without Asking (1971 to 1978)

A 44-second vertical Short about *Walt Disney Productions v. Air Pirates*: a group of San Francisco cartoonists put Mickey Mouse in an underground comic, and Disney sued. Low-poly blocky 3D, rendered frame by frame with Three.js. The voice is the supplied narration (`narration.mp3`).

Video: `air-pirates.mp4` (1080×1920, 30 fps, 44.2 s).

## Shots

| Time | What you see |
|---|---|
| 0–2.3 | POV: your hand inks a mouse on a drawing board. Two cartoonists look up. |
| 2.3–4.4 | The warehouse studio, early 1971: all five artists at work. |
| 4.4–6.5 | **The narrator** in the studio (black T-shirt, fringed suede waistcoat, peace medal, flares), with the same cube hair as in the earlier Shorts. |
| 6.5–8.7 | The printing press. Covers drop onto the belt and one flies up at you. |
| 8.7–10.0 | A rack of underground comics. |
| 10.0–12.2 | The San Francisco street: a cable car, shoppers, readers. |
| 12.2–14.2 | Disney's boardroom. The comic slides down the table and two fists come down. |
| 14.2–15.9 | October 21, 1971. A clerk stamps the complaint. |
| 15.9–17.7 | The artists walk into the courtroom. |
| 17.7–19.9 | Two easels: the original, then the comic. |
| 19.9–22.1 | The comic is held up in court as a joke. |
| 22.1–24.8 | **The narrator** in front of a free-speech mural. |
| 24.8–26.7 | 1978: the appeals courthouse. |
| 26.7–28.8 | Three judges. |
| 28.8–29.9 | The ruling lands on the desk. |
| 29.9–33.9 | A clear sheet slides across and the two drawings line up: ears, eyes, smile, shorts. |
| 33.9–36.3 | The front page. |
| 36.3–38.5 | **The narrator** at a blackboard: how far can parody go? |
| 38.5–40.3 | The pen goes down beside the finished mouse. |
| 40.3–44.2 | The group watches a silent black-and-white cartoon. End card. |

## Facts used

- Dan O'Neill formed the Air Pirates in early 1971 with Bobby London, Shary Flenniken, Gary Hallgren and Ted Richards. They worked in a warehouse on Harrison Street in San Francisco.
- *Air Pirates Funnies* ran for two issues, July and August 1971.
- O'Neill had copies smuggled into a Disney board meeting.
- Disney sued on October 21, 1971. The suit named O'Neill, Hallgren, London and Richards, but not Flenniken.
- The district court ruled for Disney in 1972. The Ninth Circuit decided the appeal on September 5, 1978 (581 F.2d 751). Three judges agreed that the comics infringed Disney's copyright and rejected the First Amendment argument. They sent the trademark part back to the lower court.
- The Supreme Court declined to hear the case in 1979, and the two sides settled in 1980.
- The 1928 version of Mickey entered the US public domain on January 1, 2024. Disney still holds Mickey trademarks, and its modern versions of the character are still under copyright.

What is dramatised or recreated:
- The cartoonists, executives, lawyers and judges are plain block figures. Their faces and clothes are guesses, not portraits.
- The boardroom scene is staged. The smuggled copies are reported; the slide down the table and the fists are not.
- Every drawing was made for this Short. No Air Pirates page, Disney artwork or Disney logo is copied. The mouse is our own drawing of the black-and-white 1928 design, and the comic version only adds a headband, sunglasses and a peace medal. The real comics were for adults, and nothing from their stories is shown.
- *The Bay Courier*, the other comic titles, the shop signs, the court papers and the exhibits are invented or recreated. The papers do not quote the ruling.
- The film overlay is a picture of "they had copied too much". It is not a record of what the judges did.
- The film on the wall is our own drawing of a mouse at a ship's wheel, not footage from *Steamboat Willie*.

This is commentary on a court case that used our own drawings. That is not a legal guarantee, so check before using it commercially.

## Sources

Wikipedia on the [Air Pirates](https://en.wikipedia.org/wiki/Air_Pirates) and on [the case](https://en.wikipedia.org/wiki/Walt_Disney_Productions_v._Air_Pirates); the opinion on [CourtListener](https://www.courtlistener.com/opinion/358756/walt-disney-productions-v-the-air-pirates/) and [vLex](https://case-law.vlex.com/vid/walt-disney-productions-v-888477388); [Duke Law](https://web.law.duke.edu/cspd/mickey/), [NPR](https://www.npr.org/2024/01/01/1221606624/mickey-mouse-public-domain-disney) and the [Miami Business Law Review](https://business-law-review.law.miami.edu/trademarks-role-after-copyright-expiration-lessons-from-steamboat-willie/) on 2024.

## Sound

Everything except the voice is synthesized in `body_main.py`: no samples and no existing music. The score starts as a loose early-1970s groove (wah guitar, electric piano, organ, bass, light drums), stops dead in the boardroom, tightens into strings and timpani for the courts, uses vibes while the drawings are compared, and ends as a small upright-piano rag. The pen, press, cable-car gong, fists, stamp, footsteps, overlay, front page, chalk and projector are timed to the picture. Mastered to −14 LUFS.

## Rebuild

```
npm install
bash build.sh                 # scene.js from nm/
node ev.js && npm run mix     # needs python3 with numpy, and ffmpeg
npm run frames                # 1326 frames
python3 qa.py                 # jumps that are not shot changes
npm run video
```
The sets are in `lot.js`, the drawings in `toon.js`, the shots in `nm/`. `npm run clipcheck`, `npm run zcheck` and `node smooth.js` look for overlapping objects, flickering surfaces and jerky motion.

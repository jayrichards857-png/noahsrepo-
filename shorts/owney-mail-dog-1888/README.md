# Owney, the mail dog

A 61-second vertical Short about the stray dog who rode the mail trains, and then a steamship, around the world. Low-poly blocky 3D, rendered frame by frame with Three.js. The voice is the supplied narration (`narration.mp3`).

Video: `owney-mail-dog.mp4` (1080×1920, 30 fps, 61.2 s).

## Shots

| Time | What you see |
|---|---|
| 0–4.3 | Owney stands in the open door of a speeding mail car, ears and tags in the wind. The camera pulls away until the whole train sweeps past. |
| 4.3–6.2 | He trots straight past a baffled ticket collector. |
| 6.2–8.3 | **The narrator** crouches beside him: curly hair, dark green waistcoat with a brass badge and watch chain, sleeve garters, dark red bow tie, striped trousers. The outfit stays the same for the whole video. |
| 8.3–10.2 | A street in Albany, 1888, from dog height. |
| 10.2–18.5 | He sniffs his way into the post office, is given a bowl, and climbs onto the mailbags. |
| 18.5–24.4 | He leaps onto the mail train, crosses the West, and rides with the clerks as they sort. |
| 24.4–29.6 | Tacoma, August 1895. A steamship at the wharf, and a crowd waving a dog up the gangway. |
| 29.6–32.7 | The bow at sea, then the route drawn around a library globe. |
| 32.7–34.0 | A customs check in Yokohama. |
| 34.0–37.5 | Japan, China, Singapore, Egypt. The same trot on four waterfronts, cut on each name. |
| 37.5–44.0 | Postmen fasten tags to his collar. The tags click on one by one. He shakes, and rings. |
| 44.0–47.2 | He is so loaded down that he has to lie down. |
| 47.2–49.8 | The Postmaster General's office, where the harness goes on. |
| 49.8–53.9 | A platform full of railway mail clerks, and the group photograph. |
| 53.9–61.2 | The museum, today. End card. |

## Facts used

- Owney was a terrier mix who turned up at the Albany, New York, post office about 1888. He slept on the mailbags and would not let anyone but mail clerks touch them.
- Clerks thought he was lucky, because no train he rode was ever in a wreck.
- He sailed from Tacoma, Washington, on the steamship *Victoria* on 19 August 1895, with a travelling bag, a blanket, a brush and comb and his medal harness. At Yokohama his bag was examined. He came home through Hong Kong, Singapore, the Suez Canal, Algiers and the Azores to New York.
- The newspaper account of the trip says more than 200 tags were added on the way.
- Postmaster General John Wanamaker had the harness made.
- He is said to have covered more than 140,000 miles. The museum has 372 of his tags. He has been with the Smithsonian since 1911 and was restored in 2011, the year he appeared on a stamp.

Things to know about the narration and the story:
- **The harness came before the voyage.** The narration tells it afterwards. Wanamaker was Postmaster General from 1889 to 1893, and the harness was already in Owney's bag in 1895. The video keeps the narration's order and puts no date on the office scene.
- **Nobody knows how many tags he had.** One source says 1,017. The counter on screen says so.
- Sources give the voyage different lengths, from 113 to 132 days, and different return dates (23 or 28 December).
- **The narration leaves out how he died.** Owney was shot in Toledo, Ohio, on 11 June 1897, on the local postmaster’s orders. He was said to have attacked a clerk and a U.S. marshal, and accounts of what happened differ. Mail clerks refused to bury him and asked for him to be preserved.

What is staged or simplified:
- The ticket gate in the opening is a joke about the line "without ever buying a ticket".
- The bowl, the lying-down scene, the WELCOME OWNEY platform and the group photograph are imagined scenes.
- The trains, the *Victoria*, the post office, the office in Washington, the four waterfronts and the museum hall are simplified period settings, not measured copies. Some details, such as the mountain over Tacoma, Mount Fuji behind Yokohama and the lighthouse at Port Said, come from general knowledge.
- The day and month of the Japanese stops are given differently in different accounts, so the video says only "October 1895".
- Wanamaker is a respectful blocky figure, not a portrait. Everyone else is invented.

## Sources

Read: [Owney (dog)](https://en.wikipedia.org/wiki/Owney_(dog)) and [Railway post office](https://en.wikipedia.org/wiki/Railway_post_office) (Wikipedia), and an 1890s newspaper account reprinted by [Click Americana](https://clickamericana.com/media/newspapers/owney-worlds-most-famous-dog-traveled-the-globe-1890s).

Read only as excerpts in search results, because the pages could not be opened from here: [National Postal Museum](https://postalmuseum.si.edu/exhibition/mail-by-rail/owney-mascot-of-the-railway-mail-service), [Smithsonian Magazine](https://www.smithsonianmag.com/arts-culture/owney-the-mail-dog-48862403/), [USPS Postal Facts](https://facts.usps.com/owney-the-postal-dog/), [Trains](https://www.trains.com/trn/railroads/history/owney-the-railroad-post-office-dog/) and [Philadelphia Magazine](https://www.phillymag.com/news/2016/07/27/owney-post-office-dog-john-wanamaker/).

Looked at for his appearance: photographs of the preserved Owney and an engraving of him on a mail sack, on Wikimedia Commons.

## Sound

Everything except the voice is synthesized in `body_main.py`: no samples and no existing music. The score is original, in G: a railway rag for banjo, fiddle, clarinet, cornet, mouth organ and tuba, over brushes that chug like a train. The one tune goes round the world with the dog. Each port hands it to a different instrument, the museum plays it slowly on a celesta, and it comes out of an old phonograph for the photograph. Mastered to −14 LUFS.

## Rebuild

```
npm install
bash build.sh      # scene.js from nm/
npm run events     # overlay times for the sound
npm run mix        # score, effects, mix, master (python3 with numpy, and ffmpeg)
npm run frames     # 1836 frames, three workers (each needs 3 to 4 GB of memory; start it again if a browser crashes, finished frames are kept)
npm run video
```
Owney is in `owney.js`, the people in `cast.js`, the mail in `mail.js`, the trains and landscapes in `rail.js`, the Albany street and post office in `albany.js`, the stations in `station.js`, the ship, globe and waterfronts in `ports.js`, and the office and museum in `rooms27.js`. The shots are in `nm/`. `npm run clipcheck` tests every person, limb by limb, against everything near them. `node tagck.js` tests every one of Owney's tags against every other one, standing, walking, sitting and lying down. `npm run popcheck` looks for things that appear or vanish in view, `npm run zcheck` for surfaces that fight for the same depth, `npm run planecheck` for large flat surfaces laid at exactly the same height, `python3 flickmc.py` for anything that shows in one frame only, `node smooth.js` for jerky motion and `node blockck.js` for anything standing in front of the camera.

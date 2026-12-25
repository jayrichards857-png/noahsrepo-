# The Birds That Hid The Sun (the passenger pigeon, 1855 to 1914)

A 55-second vertical Short about the bird that once darkened whole skies, and about Martha, the last one. Low-poly blocky 3D, rendered frame by frame with Three.js. The voice is the supplied narration (`narration.mp3`).

Video: `passenger-pigeon.mp4` (1080×1920, 30 fps, 55.0 s).

## Shots

| Time | What you see |
|---|---|
| 0–2.7 | POV: you shade your eyes in the street, and the front of the flock reaches the sun. |
| 2.7–5.0 | From the rooftops: the town goes dark under it. |
| 5.0–7.5 | **The narrator** on a hill over the forest, dressed as a field naturalist of 1855 (bottle-green waistcoat, blue neckcloth, rolled linen sleeves, satchel, boots), with the same cube hair as in the earlier Shorts. |
| 7.5–10.4 | A map of North America. The flocks move from the South up to the Great Lakes. |
| 10.4–13.4 | **The narrator** on High Street in Columbus, Ohio, 1855. |
| 13.4–17.9 | A cloud comes up behind the roofs. The street goes dark, the gas lamps are lit, some people kneel. |
| 17.9–23.5 | They land: on awnings, in the trees, on the rooftops, all over a farm field. |
| 23.5–28.0 | POV: a pocket watch runs on. Then **the narrator** waits on a bench next to a man who has fallen asleep. |
| 28.0–32.2 | Over the forest, with the birds pouring overhead. The counter climbs to 3 billion. |
| 32.2–35.0 | A net springs shut, shotguns go off, and barrels are loaded at the railroad in Petoskey, Michigan, 1878. |
| 35.0–37.9 | A big tree comes down, then the whole valley. |
| 37.9–40.6 | The map again. The birds and the woods thin out to one light, at Cincinnati. |
| 40.6–43.0 | **The narrator** among the stumps. One bird leaves a dead tree. |
| 43.0–48.3 | Cincinnati Zoo, September 1914: **the narrator** at the bird house, Martha up close, then an empty branch. |
| 48.3–55.0 | The first shot again, but this time the sky empties. One feather comes down. End card. |

## Facts used

- Columbus, 1855: a flock looked at first like a growing cloud, blotted out the sun, and took almost two hours to pass. Some people ran for cover and some knelt and prayed.
- John James Audubon described a flock in Kentucky in 1813 that kept passing for three days, with the light dimmed "as by an eclipse".
- The usual estimate for the whole species is 3 to 5 billion birds.
- Petoskey, Michigan, 1878: roughly 50,000 birds killed a day for nearly five months, by one estimate. Hunters used nets and bait and shipped the birds in barrels by rail.
- The birds lived on beechnuts and acorns, so they needed very large forests. Those were being cleared at the same time.
- Martha died at the Cincinnati Zoo on September 1, 1914. The bird houses there had pagoda-style roofs, built in 1875.
- Males were blue-grey with a wine-red breast. Females, like Martha, were browner and duller.

**Where to be careful.**
- The Columbus story comes to us through later retellings. We could not trace the original newspaper report, so the video says "by one account".
- Nobody ever counted the birds. The 3 billion on the counter is an estimate, and the plunge to 1 is an illustration, not a record. It says so on screen.
- Martha's age is usually given as 29. Her age and where she was hatched are disputed, so the video says "about".

What is dramatised or simplified:
- High Street, the farm, the net site, the depot and the zoo are typical of their time, not copies of real photographs. Shop names and faces are invented.
- The hunting scene is a general one. No bird is shown being hurt.
- The narrator is a guide. He was not there in 1855 or in 1914.

## Sources

[Barry Yeoman](https://barryyeoman.com/2014/05/passenger-pigeon-extinct/), [IFLScience](https://www.iflscience.com/how-the-passenger-pigeon-which-dominated-north-american-skies-for-thousands-of-years-went-extinct-82284), [AMNH](https://www.amnh.org/explore/news-blogs/passenger-pigeons), [Indiana historical marker](https://www.in.gov/history/state-historical-markers/find-a-marker/find-historical-markers-by-county/indiana-historical-markers-by-county/passenger-pigeon-extinction/), [Scientific American](https://www.scientificamerican.com/article/3-billion-to-zero-what-happened-to-the-passenger-pigeon/), [Northern Express](https://northernexpress.com/news/feature/article-7041-the-passing-of-the-passenger-pigeon), [University of Michigan](https://prod.lsa.umich.edu/lsa/news-events/all-news/search-news/100-years-without-the-passenger-pigeon.html), [W. B. Mershon, The Passenger Pigeon](https://gutenberg.org/files/44729/44729-h/44729-h.htm), [Smithsonian NMNH](https://naturalhistory.si.edu/research/vertebrate-zoology/birds/collections-overview/martha-last-passenger-pigeon), [Smithsonian Archives](https://siarchives.si.edu/blog/martha-cold-and-lonely-last-migration), [US Fish and Wildlife Service](https://www.fws.gov/story/2014-08/many-few-none), [Cincinnati Zoo](https://cincinnatizoo.org/animals-archive/project-passenger-pigeon/) and [Center for Biological Diversity](https://www.biologicaldiversity.org/species/birds/passenger_pigeon/natural_history.html). They were read as search results and summaries, and some of the details differ between them. The map outlines come from [Natural Earth](https://www.naturalearthdata.com/) (public domain).

## Sound

Everything except the voice is synthesized in `body_main.py`: no samples and no existing music. Piano, a country fiddle, horns and strings share one five-note rising figure. It gathers while the sun goes out, plays as a street tune in Columbus, opens to its widest over the billions, is broken up by the drums of the hunt, loses its notes one at a time as the flocks go, and is left to a lone piano at the zoo. The wing roar, hooves, lamps, watch, net, shotguns, barrels, saw and falling tree are timed to the picture. Mastered to −14 LUFS.

## Rebuild

```
npm install
bash build.sh                 # scene.js from nm/
node ev.js && npm run mix     # needs python3 with numpy, and ffmpeg
npm run frames                # 1650 frames
python3 qa.py                 # jumps that are not shot changes
npm run video
```
The flocks (up to about 40,000 birds at once) are in `birds.js`, the town in `town.js`, the forest, farm, valley, depot, map and zoo in `land.js`, the shots in `nm/`. `npm run clipcheck`, `npm run birdcheck`, `npm run zcheck` and `node smooth.js` look for overlapping objects, birds poking into things, flickering surfaces and jerky motion. `mkcull.sh` rebuilds the list of perches that are left empty because a bird would not fit.

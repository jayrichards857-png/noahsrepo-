# The Great Molasses Flood (Boston, 1919)

A 50.6-second vertical (1080×1920) low-poly 3D documentary Short, built around the supplied ElevenLabs narration (49.3 s of voice, then the end card). The look follows the MindFeed-style reference clips:
- a serif header showing the date and the place;
- a big counter at top left;
- italic serif captions with keywords in red;
- small fact chips;
- a warm vintage grade, which turns to sepia for the 1915–1918 flashback.

The narration:

> Imagine walking down the street when suddenly a giant wave of molasses comes rushing toward you. This actually happened in Boston, and the disaster changed the city forever. On January 15th, 1919, a massive storage tank holding millions of gallons of molasses suddenly burst. A huge wave of sticky molasses rushed through the streets, knocking buildings off their foundations and sweeping away everything in its path. People were trapped, horses struggled to escape, and rescue crews had trouble moving through the thick mess. But here's what made it even worse. The disaster could have been prevented. The tank had shown signs of leaking, but serious problems with its construction and safety had not been properly addressed. The cleanup took weeks, and the neighborhood was left badly damaged. Today, it's remembered as the Great Molasses Flood of Boston.

**The narrator** is the curly-haired guy in the black tee. He appears twice: on Commercial Street ("On January 15th…") and at the edge of the flood at dusk ("But here's what made it even worse").

**Only the narrator lip-syncs.** Everyone else keeps their mouth closed.

**No bun guy in this one.**

## The set

Commercial Street in the North End, about 1919:
- the riveted steel tank, 50 ft tall and 90 ft across, by the harbor;
- the Atlantic Avenue Elevated running down the street on steel columns;
- brick tenements with shopfronts and awnings on the inland side;
- a wooden house, the Engine 31 fire station and a freight shed on the harbor side;
- streetcar rails on granite setts, gas lamps, a pier and ships in the harbor.

Beyond the street, so that the city reads as big from every angle:
- several thousand low-poly buildings of the North End, downtown (taller), the waterfront, Charlestown and East Boston, all with lit windows;
- landmarks: the Custom House Tower, church steeples and the Bunker Hill Monument.

The molasses is a single height field. It spreads out from the tank as a wave with a rounded front, piles up against the buildings, runs over the bulkhead into the harbor, then settles. Panels of the tank peel outward, the roof drops, buildings are shoved off their foundations and the El columns buckle, all on the wave's own timing.

## Shots

| Time (s) | Shot |
|---|---|
| 0–2.5 | A man walks down Commercial Street at lunchtime. Title: "the great Molasses Flood". |
| 2.5–5.8 | A brown wave rolls down the street behind him. He turns and runs. |
| 5.8–8.3 | Boston from the air: the tank on Commercial Street and the Custom House Tower downtown. |
| 8.3–10.35 | The narrator on Commercial Street. |
| 10.35–12.75 | Wednesday 15 January 1919. A dray wagon passes the tank and a train crosses on the El. Counter: 2 °F to 40 °F. |
| 12.75–16.0 | Low angle up the tank. Counter: 2,300,000 gallons; 50 ft tall · 90 ft across. |
| 16.0–17.6 | Rivets pop and the wall bursts open. |
| 17.6–21.1 | From above: the wave spreads through the streets. Counter: 35 mph; up to 25 ft high. |
| 21.1–23.2 | The wave knocks the house and the fire station off their foundations. (chip: the fire station) |
| 23.2–25.3 | The El's girders buckle and a wagon is swept away. (chip: the elevated railway) |
| 25.3–26.6 | A man stuck in the molasses, arms up. |
| 26.6–28.2 | A horse struggles in front of its wagon. (chip: horses) |
| 28.2–31.25 | Sailors and a fireman wade in with a rope. Counter: 21 lives lost; about 150 injured. (chip: Navy sailors) |
| 31.25–33.3 | The narrator at the edge of the flood at dusk. |
| 33.3–37.3 | Flashback, 1915–1918: molasses drips from the tank's seams, and a woman and a boy catch it in pails. (chip: neighbors collected the leaking molasses) |
| 37.3–41.75 | Painters on a hanging stage paint the grey tank brown. A worker points out the leaks and the manager waves him off. (chips: painted brown to hide the leaks; never tested with water · its steel was too thin) |
| 41.75–45.85 | February 1919, weeks later: firemen hose the street with salt water and workers shovel sand. |
| 45.85–50.6 | Boston at dusk from the air. Big title: "The Great Molasses Flood". End card: "2.3 million gallons · 21 lives lost · about 150 injured". |

## Facts used, and how sure they are

Checked against several sources in this session:
- The tank stood on Commercial Street in the North End, about 50 ft tall.
- It held about 2.3 million gallons of molasses.
- The wave moved at about 35 mph and was up to about 25 ft high.
- 21 people were killed and about 150 injured.
- Buildings were knocked off their foundations and the Atlantic Avenue Elevated was damaged.

Widely reported, but written from general knowledge rather than checked source by source in this session:
- The tank was about 90 ft across.
- It had been near 2 °F a few days earlier, and it warmed to about 40 °F that day.
- The fire station (Engine 31) was knocked off its foundation.
- Sailors from a Navy ship nearby ran to help.
- The tank leaked, the company painted it brown to hide the leaks, and neighbors collected the leaking molasses.
- The tank was never tested with water and its steel was too thin.
- Firemen washed the molasses away with salt water from the harbor, and sand was used to soak it up. The cleanup took weeks.

Simplifications:
- The street layout, the buildings and the people are representative, not exact copies.
- The walker, the trapped man and the flashback scenes are illustrations of what the narration describes, not specific named people.
- Exact damage to the El (which girders, how far they bent) is stylized.
- The wave's shape is a simplified model.

Sources:
- Wikipedia, "Great Molasses Flood"
- Popular Science, "The Great Molasses Flood"
- NPR, "A Deadly Tsunami Of Molasses In Boston's North End" (15 January 2019)
- History.com, "The Great Molasses Flood of 1919"
- Honolulu Star-Advertiser, 100-years-ago coverage

## Sound

Everything is synthesized in numpy (`body_main.py`); there are no samples or existing music.

The score is an original piece in D minor:
- a heartbeat and high string tremolo for the hook;
- a lonely piano motif over Boston;
- a calm celesta tune for lunchtime that turns sour under the tank;
- a full hit on "burst";
- a driving string ostinato with brass and timpani for the wave;
- slow strings and piano for the trapped people, the horses and the rescue;
- a ticking pizzicato-and-celesta mystery for the flashback;
- warm piano for the cleanup;
- horns and strings on the motif under the title.

Sound effects are timed to the picture:
- boots on brick, then running;
- horse hooves and iron wheels, and the El train overhead;
- the tank's steel groaning, then rivets shearing off on the same schedule as the ones in the picture;
- tearing steel and the roar of the wave;
- timber walls giving way, and the El's girders screeching;
- thick sloshing, a horse's whinny and boots pulled through molasses;
- drips into tin pails, paint brushes on steel, the hose, and spades in sand;
- gulls, harbor waves and street murmur, plus soft ticks and paper sounds for the overlay.

The music sits about 13 dB under the voice and ducks further while the narrator speaks. The final mix is mastered to −14 LUFS.

## Clipping

`clipcheck2.js` tests every visible character's parts against every other character, every prop and every nearby set piece, every 0.2 s, using oriented boxes. Fixes made:
- two street lamps in the runners' paths were removed;
- the rescuers' boots were lifted above the rails;
- the flashback's pails were set on the tank's concrete base, and the woman and boy were moved off it;
- the painters' stage was moved out from the tank wall;
- the manager was moved off the curb;
- a shoveler was moved away from an El column;
- the horse was moved clear of the wagon.

What remains is intended contact: hands gripping brushes and shovels, and the struggling horse's legs below street level, hidden inside the molasses.

## Rebuild

```
npm run events && npm run mix && npm run frames && npm run video
```

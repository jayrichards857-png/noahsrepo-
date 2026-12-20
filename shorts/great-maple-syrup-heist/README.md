# The Great Maple Syrup Heist (Quebec, 2011–2012)

A 53.6-second vertical (1080×1920) low-poly 3D documentary Short, built around the supplied ElevenLabs narration (51.9 s of voice, then the end card). The look follows the MindFeed-style reference clips:
- a serif header showing the place and the date;
- a big counter at top left;
- italic serif captions with keywords in red;
- small fact chips;
- an inset map of eastern Canada;
- a warm vintage grade.

The narration:

> People were stealing millions of dollars worth of maple syrup from Canada. But the craziest part? They were replacing it with water. It sounds ridiculous, but this actually happened. In 2011, a massive maple syrup reserve in Quebec became the target of a secret theft. The thieves found a way to siphon syrup out of enormous barrels and replace it with water, making it look like nothing was missing. But they weren't stealing just a few bottles. They were taking thousands of tons of syrup worth millions of dollars. For months, the operation went unnoticed. Then, investigators discovered what was happening, uncovering one of the strangest thefts in Canadian history. By the time it was over, around 3,000 tons of maple syrup had disappeared. And just like that, Canada had experienced one of its sweetest and most ridiculous criminal schemes.

**The narrator** is the curly-haired guy in the black tee. He appears twice: in the warehouse aisle ("It sounds ridiculous…") and in a snowy sugar bush with sap buckets on the maples ("And just like that…").

**Only the narrator lip-syncs.** Everyone else keeps their mouth closed.

**No bun guy in this one.**

## The set

- **The reserve.** A rented steel warehouse in Saint-Louis-de-Blandford, Quebec. It holds 8,800 white steel drums on wooden pallets, stacked five tiers high in long double rows with aisles between. There are high-bay lamps, three dock doors, a snowy yard, an access road and a highway, with farm fields and spruce and maple forest around it.
- **The sugar shack.** The thieves' shack in the woods: plank walls, a tin roof with a steam vent, a stainless tank, a transfer pump, a bench and bare bulbs.
- **The sugar bush.** Bare maples with galvanised sap buckets.
- **Vehicles.** A forklift, two box trucks and two police cruisers.

## Shots

| Time (s) | Shot |
|---|---|
| 0–3.25 | Night, inside the reserve. A thief with a flashlight; a forklift carries a pallet of drums down the aisle. Title. |
| 3.25–5.85 | The shack. Amber syrup is siphoned out of an open drum through a hose to the pump. |
| 5.85–8.15 | A garden hose refills the same drum with water. |
| 8.15–11.45 | The narrator in the reserve. |
| 11.45–14.25 | Aerial: the warehouse in the snow. Header: "Quebec, Canada", with an inset map. |
| 14.25–17.4 | Crane shot over the rows of drums. (chip: Quebec makes about 3/4 of the world's maple syrup) |
| 17.4–19.75 | Night at the dock door, in falling snow. The forklift lifts a pallet into a truck. (chip: trucks carried barrels to a remote sugar shack) |
| 19.75–22.4 | The shack: one drum drains into the tank while another is refilled with water. (chip) |
| 22.4–24.7 | Back in the reserve, the forklift slides the pallet into its gap at the top of the stack. (chip: inspected only once a year) |
| 24.7–26.5 | Three small bottles of syrup, then pull back to the stacks. |
| 26.5–31.15 | Two trucks on the highway at night. Counters: 9,571 barrels; worth about C$18.7 million. (chip: sold in small batches in New Brunswick and Vermont) |
| 31.15–33.8 | Time-lapse of the warehouse from winter to summer. |
| 33.8–37.0 | July 2012, the yearly count. The inspector walks across the top of the stack; a drum tips under his foot and he nearly falls. (chip) |
| 37.0–40.35 | Police at the warehouse. An empty drum. (chips: the barrel was empty; more than a dozen arrests) |
| 40.35–45.4 | Cutaway from above: most of the drums vanish in a wave. Counter: 3,000 tonnes. (chip: the ringleader got 8 years and a $9.4M fine) |
| 45.4–48.1 | The narrator in the sugar bush. |
| 48.1–53.6 | Dusk aerial. Big title, then the end card: "9,571 barrels · about 3,000 tonnes · worth C$18.7 million". |

## Facts used, and how sure they are

Checked against several sources in this session:
- The syrup was stolen from the Federation of Quebec Maple Syrup Producers' (FPAQ) strategic reserve, kept in a rented warehouse in Saint-Louis-de-Blandford, Quebec.
- The theft took place over several months in 2011–2012.
- 9,571 barrels were stolen, worth about C$18.7 million, close to 3,000 tonnes of syrup.
- The thieves trucked barrels to a remote sugar shack, drained them, refilled them with water and returned them to the stacks.
- The syrup was sold in small batches, including in New Brunswick and Vermont.
- The theft was found in July 2012 during the inventory, when an inspector climbing the stacked barrels nearly fell because one was empty.
- Barrels were checked only about once a year.
- Quebec produces roughly three quarters of the world's maple syrup.
- Richard Vallières, the ringleader, was sentenced to 8 years and a C$9.4 million fine.

Simplifications and caveats:
- **Arrests.** Reports differ: about 17 per Wikipedia, 16 per CTV. The chip says "more than a dozen".
- **Fine.** The fine was cut on appeal (2020) and then largely restored by the Supreme Court of Canada (2022). The chip gives the original sentence.
- **Barrel weight.** "About 270 kg (600 lb) per barrel" is a commonly quoted average.
- **Representative, not exact.** The warehouse layout, the stacks, the shack, the trucks and the people are representative, not copies of the real ones. The thieves are generic figures, not portraits of the convicted men.
- **Staging.** The tipping drum and the police scene are staged illustrations of what was reported.

Sources:
- Wikipedia, "Great Canadian Maple Syrup Heist"
- CBC News coverage of the theft and trials
- CTV News
- Bloomberg Businessweek
- NPR
- Global News
- The Canadian Encyclopedia

## Sound

Everything is synthesized in numpy (`body_main.py`); there are no samples or existing music.

The score is an original playful-suspense heist piece in A minor at 100 bpm:
- a sneaky pizzicato walking bass, woodblock ticks and brushes;
- string stabs and a short heist motif;
- comic celesta plinks for the siphon and the hose;
- a wide, warm string chord over the reserve;
- a growing groove for the night jobs;
- three bottle plinks before a hit on "They…";
- a music-box arpeggio that speeds up through the seasons;
- a ticking tremolo for the inspector, with a hit when the drum tips;
- low brass for the police;
- a falling celesta cascade as the barrels vanish;
- warm piano in the sugar bush;
- the motif in A major on horns and strings under the title.

Sound effects are timed to the picture:
- the forklift's motor, its hydraulic lift, and the pallet being set down;
- the reverse beeps;
- footsteps at the walkers' stride;
- the pump hum and syrup glugs;
- the hose filling a drum, its pitch rising as the drum fills;
- the truck's diesel at the dock;
- two trucks and road hiss on the highway;
- boots on drum lids;
- the hollow boom and wobble of the empty drum;
- a siren whoop and radio chatter;
- soft sparkles for the vanishing drums;
- sap drips in the buckets.

Ambience comes from warehouse room tone, wind and summer birds. The music sits about 13 dB under the voice and ducks further while the narrator speaks. The final mix is mastered to −14 LUFS.

## Clipping and flicker

**`clipcheck3.js`** checks for overlapping objects every 0.5 s across the whole video, using oriented boxes. It tests:
- every visible character against every other character, every prop and every nearby set piece;
- the forklift, the trucks, the loose drums and the carried pallet against the set and against each individual drum and pallet in the stacks.

Fixes made:
- the shack's spare drums moved away from the crouching thief;
- the thief filling a drum moved out from under a light bulb;
- the second thief moved clear of the draining drum;
- the pallet now rests on the fork tines, which stay in its pockets when it is set down;
- the trucks sit on the road surface, and their wheels reset between shots;
- the inspector is raised while the drum rocks under him;
- the clipboard is held by its edge.

What remains is intended contact: hands gripping the flashlight, the clipboard and the steering wheel, and fork tines inside the pallet's pockets.

**`zcheck.js`** looks for flicker (z-fighting): two surfaces that lie in the same plane, face the same way and overlap. It runs at one time in every shot. Fixes made:
- the roof panels meeting at the ridge (warehouse, shack and steam vent);
- the shack's window frame and pane;
- the truck's rear door frame, header and roll-up door, and the front wheels against the cab;
- the forklift's mast cross-bar and fork shanks;
- the flashlight lens and the clipboard clip;
- the water stream's end cap on the water surface.

Every shot now checks clean.

## Rebuild

```
npm run events && npm run mix && npm run frames && npm run video
```

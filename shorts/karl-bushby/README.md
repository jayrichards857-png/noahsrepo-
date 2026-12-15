# The 28-Year Walk Home (Karl Bushby, 1998–2026)

A 71-second vertical (1080×1920) low-poly 3D documentary Short, set to the supplied narration (67.6 s of voice plus an end card). The opening line is a newer take in the same voice, "Imagine leaving your home one day, not knowing you won't return for 28 years." (see "Narration vs. the record"). On 1 November 1998 Karl Bushby, a former British Army paratrooper from Hull, set off on foot from Punta Arenas at the southern tip of Chile. His aim was to walk home to England with one rule: never use transport to move forward. He crossed the Darién Gap jungle, the deserts of Mexico and the frozen Bering Strait. Where the land routes were closed to him, he swam the Caspian Sea and, at the very end, the English Channel. He reached his mother's home in Hull on 2 November 2026, 28 years later.

The narrator is the blocky guy with curly brown hair and a black tee. He opens the Short outside a front door on a terraced street, and closes it on the same street at dusk under the bunting.

**Only the narrator lip-syncs.** His mouth is the only one driven by the narration. Everyone else keeps their mouth closed, and when people laugh or cheer it shows in their eyes, heads and arms, not their mouths.

**No bun guy in this one.** Unlike the earlier Shorts, the guy with the bun isn't hidden anywhere in this Short. His spot in the Hull crowd is taken by an ordinary neighbour.

## Karl at different ages

Karl is built from the two photos supplied:
- **The young photo (1998):** long, messy blond hair, a scruffy ginger-blond beard, a navy long-sleeved top and a pale pendant on a cord.
- **The older photo (2026):** blond hair swept back, a grey-white beard, and a black zip hoodie with orange trim.

The looks in between are interpolated from those two photos. No other reference photos of him were used: web pages and images couldn't be downloaded from the build environment. Over the stages, the hair gets shorter and is combed back, the beard fades from ginger-blond to grey-white, and lines appear around the eyes. The clothes change to suit each place.

| Year | Where in the Short | Look |
|---|---|---|
| 1998–2002 | Punta Arenas, the truck, the storm, the jungle, the desert | the young photo: shaggy blond hair, ginger-blond beard, navy top, cart |
| 2006 | the Bering Strait | red parka, hood up, goggles pushed up, a paler beard |
| 2006 → 2019 | the ageing montage | shorter hair, combed back; the beard greying; a fleece, then hoodies |
| 2024 | the Caspian Sea | dark wetsuit, orange swim cap, goggles, grey-blond beard |
| 2026 | the Channel, Hull | the older photo: swept-back blond hair, grey-white beard, black hoodie with orange trim |

## Shots

| Time (s) | Shot |
|---|---|
| 0–5.55 | The narrator talks to camera outside a front door on a terraced street. He opens his hands on "Imagine", thumbs over his shoulder at the door on "home", and raises both hands on "28 years". |
| 5.55–12.4 | The globe. A plane takes off and gets crossed out ("no planes"), then a straight line over the ocean gets crossed out ("no shortcuts"). The route draws itself on foot from Punta Arenas, up the Americas, across Asia and Europe, to Hull. |
| 12.4–18.4 | Punta Arenas, 1 November 1998: young Karl shrugs on the harness of his two-wheeled cart beside the town sign and sets off up the road. The name card appears. |
| 18.4–23.85 | Patagonia: a pickup pulls up beside him and the driver leans over to offer a lift. Seen over Karl's shoulder, he shakes his head, smiles and waves it on. |
| 23.85–27.45 | "Almost impossible": wind and driving rain on a long climb. He leans into the storm with the cart, and lightning flashes on "impossible". |
| 27.45–29.0 | The Darién Gap, 2001: he walks a jungle trail through the mist, looking around him. |
| 29.0–30.55 | Mexico, 2002: walking through the desert past saguaro cactuses with the cart. |
| 30.55–34.3 | The Bering Strait, March 2006: Karl and a companion in parkas haul sledges across the pack ice in blowing snow, past pressure ridges. |
| 34.3–36.4 | Back to the globe: the routes through Russia and Iran are crossed out, and a new line appears across the Caspian Sea. |
| 36.4–38.65 | The Kazakh shore, 2024: Karl, in a wetsuit and swim cap, pulls his goggles down and wades into the sea with a fellow swimmer. The support boat waits offshore. |
| 38.65–43.25 | Swimming the Caspian. The days-at-sea counter runs to 31, and the camera rises to show how small they are in the open sea. |
| 43.25–47.85 | The years go by: Karl walks through the landscapes while the year counter runs from 1998 to 2026. Each time a post slides across the lens he's a few years older, until he stops on the French clifftop as his 2026 self and looks out to sea. |
| 47.85–50.55 | The English Channel: he swims towards the white cliffs, with the support boat ahead. |
| 50.55–54.15 | Hull, 2 November 2026: a "WELCOME HOME SON" banner over the door, bunting and a crowd of neighbours. Karl walks up the street, and his mum opens the door and steps out to meet him. |
| 54.15–56.0 | The hug, seen from inside her hall through the open front door, while the street cheers. The camera pushes in slowly. Once they are holding each other, their laughing settles and both close their eyes, smiling. |
| 56.0–64.7 | The numbers: the globe turns with the whole route lit up. The miles counter runs to 31,000, the four continents he walked light up one by one, and "28 years" fills the screen. |
| 64.7–71.0 | The narrator, on the street at dusk under the bunting, finishes the story. The camera rises above the street for the end card and a fade to black. |

## Files

- `karl-bushby.mp4`: the finished Short (1080×1920, 30 fps, 71 s, H.264 with AAC audio).
- `scene.js`: the whole timeline (17 shots), the cameras, lighting and effects. Every frame is a pure function of time, and shots cross-dissolve over 0.3 s.
  - **Lip-sync rule:** `say()` (mouth shapes from the narration's loudness in `amp.json`) is only ever called on the narrator. `laugh()` and `cheer()` keep the mouth shut.
  - **Things connect where they should:** the cart's shafts are hitched to Karl's harness, the hauling traces on the ice run from his harness to the sledge, and his hands pull his goggles down on the shore, and in the hug his arms go over his mum's shoulders while hers go round his waist. The hug was worked out so that nothing passes through anything.
  - **Walking:** walking speed matches the stride, so feet don't slide. Walkers slow their steps to a stop rather than freezing.
  - **Effects:** rain and lightning, jungle mist, blowing snow, waves, splashes from each swim stroke, and dusk light from the street lamps.
- `cast.js`: Karl at each age (see above), plus generic characters: his mum, the truck driver, the companions on the ice and in the water, and the Hull crowd.
- `sets.js`: the sets.
  - **Hull:** a terraced street of red-brick houses with bunting, flags and the banner. Mum's house has an open front door, a hall and a shelf.
  - **The journey:** the Patagonian road out of Punta Arenas, with the town sign and the Strait of Magellan; the jungle trail; the Mexican desert; and the Bering Strait sea ice.
  - **The water:** the Caspian Sea and the English Channel, with the support boat and the white cliffs, plus the French clifftop.
  - **Props:** the cart, the pickup (with an open cab so the driver sits in a footwell on a bench seat) and the sledges.
  - **The globe:** a low-poly globe.
- `blocky.js` and `engine.js`: the character rig and parts (hair styles, beards, parka, wetsuit, swim cap, goggles, hoodie with trim).
- `globe.json`: the land grid for the globe, built by `tools/globemask.mjs` from the public-domain Natural Earth data in `world-atlas`.
- `overlay.js` and `index.html`: the on-screen graphics, in the SunshineStudios palette (golden yellow, warm orange, cream, dark accents) after the reference POV clips.
  - **Header:** place, date and a journey bar from 1998 to 2026.
  - **Counters:** days at sea, and miles on foot.
  - **Text:** the title card, the name card, captions that build word by word with keywords in gold, fact chips, map labels with red crosses, and the end card.
- `mkcaps.py`: builds `captions.json` and `amp.json` from `transcript.json`, the word timings of the narration. The name is spelled **Karl**.
- `lib_head.py` + `body_lib.py` + `instr_extra.py` + `body_main.py` → `mix.py` and `master.sh`: the soundtrack, mixed under `narration.wav` (the original `narration.mp3` with the newer take of the opening line spliced in, as described below) and mastered by `master.sh` with one fixed gain and a limiter to −14 LUFS, true peak about −2 dBTP. A fixed gain means the loud and quiet parts keep the levels they were mixed at. Every sound is synthesized with numpy, with no samples and no licensed music.
  - **The score** is an original piece in D major at 84 bpm.
    - A quiet piano motif opens the hook and becomes the journey theme. Pizzicato comes in for the globe, and the theme plays as he sets off.
    - It turns minor for the storm, with low strings and a timpani roll into the lightning. Toms drive the jungle and the desert, and high, icy strings and celesta play over the Bering Strait.
    - It falls away to a low drone when the borders close, then rebuilds into the Caspian, where the theme returns with full strings and horn.
    - A clock-like pulse runs under the decades, with the chord moving on at each wipe. It hushes for the Channel. On the walk up the Hull street it starts soft: strings, a pad and a few piano notes. It swells as his mum opens the door, a harp glissando and a soft timpani lead into the hug, and the theme plays on violins over warm, unhurried chords. The crowd is kept a little under the music there.
    - It stays warm under the numbers, with a hit on "28 years", and ends on the opening motif and a last open chord.
    - The music sits about 13 dB under the voice and ducks while he speaks.
  - **Sound effects** are timed to the picture: the harness going on, cart wheels and footsteps at the walking pace, the truck braking, idling and pulling away, rain and thunder, jungle insects and leaves, desert cicadas, footsteps in snow and the sledges scraping, waves and splashes on each stroke, the boat's engine, ticks for the year counter, the door latch and hinge, the crowd's cheer and applause, and the street at dusk.
  - **Overlay sounds** for the title, header, counters, chips and end card come from `events.json`, which `ev.js` exports from the page.
- Checking tools:
  - `probe.js` renders single test frames from any camera, `face.js` renders a close-up of any character's face, and `sheet.py` makes contact sheets. `tools/proj.py` projects points to the screen for framing.
  - `measure.js` gives a character's position on screen, and `partinfo.js` and `drvbox.js` measure body parts.
  - `clipcheck.js` (with `clipfilter.py`) tests every body part of every visible character against every other character and prop for overlaps, frame by frame. It was run over the whole Short.
  - `camclear.js` checks that the camera never goes inside anything.
  - `nancheck.js` checks for broken (NaN) poses, the cause of a "missing heads" bug that was fixed.
  - `qa.py` looks for jumps between frames outside the cuts.

## Build

```bash
npm install
npm run frames
npm run events
npm run mix
npm run video
```

The `frames` step renders headless with Chromium and Playwright and takes a while on a CPU.

## Facts used on screen

- **The start:** Karl Bushby, a former paratrooper from Hull, set off from Punta Arenas, Chile, on 1 November 1998, aged 29. He pulled a two-wheeled cart of supplies.
- **The rule:** no transport to move forward. When he had to leave the route (for visas, or to wait out a ban), he came back to the exact spot he'd left and walked on from there.
- **The Darién Gap (2001):** the roadless jungle between Colombia and Panama took him about two months, including time in detention.
- **The Bering Strait (March 2006):** with French adventurer Dimitri Kieffer he crossed from Alaska to Russia over frozen sea ice. A roundabout route of about 14 days, partly swimming between floes. Russian authorities detained them when they arrived.
- **Stalled for years:** visa problems and bans held him up for long stretches. A Russian visa ban followed, and later the routes through Russia and Iran were closed to him.
- **The Caspian Sea (2024):** with fellow long-distance walker Angela Maxwell he swam about 288 km from Kazakhstan to Azerbaijan in about 31 days, with support boats.
- **The English Channel (2026):** Eurotunnel refused to let him walk through the tunnel, so he swam it: about 20 hours in the water over three days, landing near Dover in early October 2026.
- **Home:** he arrived in Hull on 2 November 2026, where his mother welcomed him at her home.
- **The totals:** around 31,000 miles (about 50,000 km) on foot, across four continents (South America, North America, Asia and Europe), in 28 years.

## Narration vs. the record

- **The opening line:** the original recording said "Imagine leaving your home one day, knowing you won't return for 28 years." Nobody knew that at the start: the delays along the way (visa bans, closed borders, detentions) are a big part of why it took 28 years. A newer take of the narration in the same voice says "not knowing" instead. Only its opening line is used (`newvo/new.mp3`, 0–5.36 s, with the pause after "one day" shortened by 0.14 s and its level matched): the newer take is timed differently from the original further in, and the whole video is cut to the original. The original recording takes over from "No planes" at exactly its original time. The captions and the narrator's lip-sync for the opening come from the spliced audio.
- **The Caspian Sea:** the narration, the days counter (it reaches 31 as he says "31 days"), the headers (Kazakhstan 2024, Caspian Sea 2024), the route (Aktau to Baku, with Russia and Iran crossed out) and the fact chip (about 288 km, with Angela Maxwell) were checked against each other and agree.
- **"His name was Karl Bushby":** he is alive. The past tense is just storytelling.
- **"Without using transportation to move forward":** right. He did use transport to leave the route and return to the same spot (for visa runs, for example), which his rule allowed.
- **"He swam across the Caspian Sea for 31 days":** most sources say about 31 days at sea. One account says 32 days, with 27 of them spent swimming.
- **"Swimming across the English Channel":** it was done over three days, about 20 hours of swimming in all, not in one go.
- **"Reached his mother's front door":** reports say his mum welcomed him at her home in Hull. The door, the crowd and the banner in the Short are a dramatization, not a reconstruction of the real street.
- **"Around 31,000 miles":** that's the figure most reports give. The exact distance depends on how it's counted.

## Simplifications

- **Karl's looks** between the two supplied photos are interpolated, not taken from photos of him at those ages (see above).
- **Other people** are generic composite characters, not likenesses of real people. That includes his mum, the companion on the ice (standing in for Dimitri Kieffer), the fellow swimmer (standing in for Angela Maxwell), the truck driver and the crowd.
- **The truck** that stops to offer a lift is an illustration of his rule, not a known event.
- **Places:** the sets are stylized, not the real streets or roads. The ageing montage reuses the journey's landscapes as backdrops, so they don't show where he actually was in those years.
- **The route** on the globe is approximate. It follows the main stages reported (the Americas, the Bering Strait, Siberia, Mongolia, China, Kazakhstan, the Caspian, the Caucasus, Turkey, Europe, the Channel), not his exact path.
- **The years on screen:** the header years for the storm (1999) and the desert (2002) are approximate.
- **The swims** are shown in short stretches with the support boat nearby. The boats are generic.

## Sources

The facts above were checked against web search results summarizing the pages below. The full pages themselves couldn't be opened from the build environment.

- Wikipedia: Karl Bushby
- ExplorersWeb: "Karl Bushby and Angela Maxwell Swim Across the Caspian Sea"
- ExplorersWeb: "Karl Bushby is Home After 28 Years"
- ITV News Calendar (6 October 2026): "Man who set out to walk globe arrived back in UK 28 years later"
- ITV News Calendar (2 November 2026): coverage of his return to Hull
- Yorkshire Post: coverage of his homecoming
- NPR / GPB (22 October 2026): coverage of his walk
- Fox News: coverage of his walk
- National World: coverage of his walk
- Euronews (2 November 2026): coverage of his return home
- Backpacker: the Goliath Expedition
- AOL / Yahoo: "The Guy Who Is Literally Walking Around the Entire World Is Almost Home"

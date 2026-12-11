# The disappearance of Flight MH370

A 70.4-second vertical (1080×1920) low-poly 3D documentary Short, set to the supplied narration. On 8 March 2014 the Boeing 777 took off from Kuala Lumpur for Beijing with 239 people on board. Forty minutes later it vanished from civilian radar. Satellite data later pointed to the southern Indian Ocean, and debris washed up on Réunion in 2015. The main wreckage has still not been found.

The narrator is the blocky guy with the afro and the black tee. He appears in the terminal, the control room, at the map table, on the beach, at the memorial wall and in the final shot.

## Files

- `scene.js` holds the whole timeline: 21 shots, the cast, the cameras and the per-shot lighting. Every frame is a pure function of time, and shots cross-dissolve over 0.3 s.
- `plane.js` builds the 777 used in the terminal, takeoff and cruise shots. It has retracting landing gear and working navigation, strobe and landing lights. The livery is generic, with the registration 9M-MRO and no airline logo. A grey patrol jet is built from the same model.
- `interiors.js` builds the indoor sets:
  - the KLIA terminal and its memorial wall
  - the Beijing arrivals hall
  - the air traffic control room, with a live radar screen and a push-to-talk radio panel
  - the press briefing room
  - the map room
  - the 777 cabin
- `outdoor.js` builds the outdoor sets:
  - the runway and the night sky above the clouds
  - an ocean whose waves the ships float on
  - the navy and survey ships
  - the globe with the satellite and its ping arcs
  - the seabed with the towed sonar
  - the Réunion beach with the flaperon
- `geo.js` handles the maps. It reads Natural Earth coastlines (`world-atlas`) for the vintage chart, the radar screen and the globe texture, and holds the flight paths and the seven satellite arcs.
- `blocky.js` is the character rig. It has knees, and poses for sitting and kneeling.
- `overlay.js` and `index.html` draw the on-screen text, which matches the documentary look:
  - a serif header with the place and date, and a clock that rolls from 00:41 to 01:21
  - rolling counters (239 on board, 40 minutes, 7 pings, 120,000 km², days missing)
  - cream-paper captions revealed word by word, with keywords underlined in crimson
  - archival-style info cards, the title card and the end card
- `mix.py` and `master.sh` produce the soundtrack, mixed under `narration.mp3` and mastered to −14 LUFS with a −1.5 dBTP ceiling. Every sound is synthesized with numpy, with no samples and no licensed music.
  - The score is an original piano, strings and pad piece. It is gentle at the start and drops out with a low hit on "disappeared". A suspense ostinato runs through the control room, then come an emotional theme for the families, glassy arpeggios for the satellite and a drum build for the search. A low, dark section marks "remained missing" before the closing theme.
  - The sound effects and ambience cover the airport PA chime, the jet takeoff, cabin hum, radar beeps, radio squelch with nothing coming back, camera shutters, the split-flap board, the sea, the patrol aircraft, satellite and sonar pings, storm waves, surf on pebbles, footsteps, gulls and candle crackle.
  - The overlay ticks and paper sounds come from `events.json`, which `ev.js` exports from the page.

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

- **The flight:** Saturday, 8 March 2014. MH370 took off at 00:41 local time with 227 passengers and 12 crew. The aircraft was the Boeing 777-200ER registered 9M-MRO.
- **Loss of contact:** the transponder signal was lost at about 01:21, around 40 minutes after takeoff. No distress call was received.
- **Satellite data:** Inmarsat's satellite over the Indian Ocean (64.5°E) logged seven "handshakes" after radar contact was lost. The last one was at 08:19. Analysis of these placed the end of the flight along an arc in the southern Indian Ocean, which Malaysia announced on 24 March 2014.
- **The seafloor search:** it covered about 120,000 km² and was suspended in January 2017. Later privately funded searches by Ocean Infinity also failed to find the main wreckage.
- **The flaperon:** the right flaperon washed ashore at Saint-André, Réunion, on 29 July 2015, 508 days after the disappearance. It was later confirmed to be from 9M-MRO.
- **Days missing:** the counter reaches 4,661, counted to 11 December 2026.

Sources:
- [Wikipedia: Search for Malaysia Airlines Flight 370](https://en.wikipedia.org/wiki/Search_for_Malaysia_Airlines_Flight_370)
- [Wikipedia: Timeline of Malaysia Airlines Flight 370](https://www.wikipedia.org/wiki/Timeline_of_Malaysia_Airlines_Flight_370)
- [CBS News: timeline from takeoff to the final satellite signal](https://cbsnews.com/news/from-take-off-to-final-satellite-signal-a-timeline-of-malaysia-airlines-flight-370)
- [PBS NewsHour: underwater search suspended](https://www.pbs.org/newshour/world/after-three-years-hunt-for-missing-malaysia-airlines-flight-370-is-suspended)
- [Al Jazeera: underwater search suspended](https://www.aljazeera.com/news/2017/1/17/underwater-search-for-mh370-is-suspended)
- [Ocean Infinity: conclusion of the 2018 search](https://oceaninfinity.com/news/conclusion-of-the-search-for-malaysian-airlines-flight-mh370/)
- [Malaysia Ministry of Transport: 2025–2026 search update to families](https://www.mot.gov.my/en/Kenyataan%20Media/Year%202026/MH370%20Search%20Operation%202025-2026%20-%20Update%20to%20Families.pdf)
- [Interesting Engineering: search resumes](https://interestingengineering.com/culture/search-for-missing-mh370-resumes)

## Simplifications

- **Maps and globe:** the radar screen, the chart and the globe are simplified for illustration. The arcs, the radar track and the southern track are drawn by hand from the published maps. They are not the investigators' exact data. The satellite is drawn much closer to the Earth than it really is.
- **People:** no real person is portrayed. The controllers, officials, reporters, families and beach workers are generic characters. The crew are not shown, and the film does not suggest any theory of what happened.
- **Airline and airport:** the aircraft carries no airline logo. On the arrivals board, every flight except MH370 is blurred and replaced with "XX 000". The notes on the memorial wall are illegible scribbles rather than invented messages. The end card reads "In memory of the 239 people on board".

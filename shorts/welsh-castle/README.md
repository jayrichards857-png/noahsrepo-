# The man who built his own castle (Mynyddislwyn, Wales)

A 52-second vertical (1080×1920) low-poly 3D documentary Short, set to the supplied narration (49.6 s of voice plus a 2.6 s end card). Starting in 2019, army veteran Mikey Allen spent about four years building a dry-stone castle by hand on Mynyddislwyn mountain, above Wattsville in Caerphilly County Borough, south Wales. In 2024 the council said it broke planning rules and ordered it taken down.

The narrator is the blocky guy with curly brown hair and a black tee. He appears in front of the castle in the opening, again on "But building a castle wasn't as simple…", and at dusk in the last shot.

## Find the bun guy

The guy with the bun (thin moustache, soul patch, two silver chains, black tee, jeans, white trainers) is hidden in the background of one shot. He's in the crowd scene, **40.4–45.1 s**. Look right of centre, standing on the grass beside the castle's right-hand wall, behind the visitors. He's holding a phone up for a selfie with the castle.

## Files

- `scene.js` holds the whole timeline: 19 shots, the cast, the cameras and the per-shot lighting (misty morning, bright day, golden hour, overcast, dusk, and a day-night time-lapse). Every frame is a pure function of time. Shots cross-dissolve over 0.3 s, and the 2019 → 2023 shot is a before/after wipe.
- `sets.js` builds the world:
  - the hillside: a shelf on the slope with the hill climbing behind and the valley falling away in front, field patchwork and dry-stone field walls, bracken and moor, sheep, broadleaf trees and thorns, conifer plantations on the far slopes, blocky clouds
  - the terraced village in the valley, with slate roofs, chimneys and windows that light up at dusk
  - the farm track down the slope, the stone heap and the rocky outcrop he collects from
  - the castle itself, built from thousands of individual stones laid in courses. It can be shown at any stage of the build, from bare grass to finished: walls with battlements (some merlons missing, ruin-style), a round tower with an arrow slit, a square tower, a log lintel over the gate, and a courtyard with a fire pit, log benches and a log store
  - the golden wireframe "dream" castle
  - props: a wheelbarrow, the council car, a planning notice on a post, a clipboard, phones, a ghost mini digger
- `blocky.js` is the character rig (the bun hairstyle, chains, beard, gloves and lanyard were added for this Short).
- `overlay.js` and `index.html` draw the on-screen graphics, themed on the castle:
  - every big letter and number is a carved stone block that drops into place with a clack (the "HIS OWN CASTLE" title, the year header, the counters and the end card)
  - a "stone carried by hand" counter that climbs to 100+ tonnes, and "people helped there: 10,000+"
  - captions on a parchment scroll, revealed word by word, with keywords underlined in red
  - a parchment card with a wax seal for Mikey Allen, a council planning-enforcement notice with a "Breach" stamp, and a newspaper clipping
  - the 2019 / 2023 labels on the before/after wipe
- `mix.py` and `master.sh` produce the soundtrack, mixed under `narration.mp3` and mastered to −14 LUFS with a −1.5 dBTP ceiling. Every sound is synthesized with numpy, with no samples and no licensed music.
  - The score is an original Welsh-flavoured folk piece in 6/8 for harp, tin whistle, strings and frame drum, in D major and B minor.
  - It opens with wonder, turns warm for Mikey, and shimmers with bells as the dream castle appears. The full band plays over the valley, then drops to one thin line when the crew vanishes. A building jig runs under the stone collecting, speeds up through the time-lapse and swells into the wipe. It turns low and noble for "medieval times", climbs as the towers rise, and resolves warmly on "reality".
  - On "But" it stops. A wry, uncertain pizzicato follows, then a ticking suspense pulse and dissonant strings for the council. A driving build carries the controversy, and the opening theme returns, gentle and resolved, for the ending.
  - Sound effects and ambience: hill wind, skylarks and sheep; stones knocking, grinding and settling; a stone dropped into the steel barrow and a squeaky wheel; the ghost crew's muffled work noise and the poof as they vanish; air rushing past in the aerial; whooshes and a rattle of stones through the time-lapse; a raven; evening blackbirds; the council car on gravel and its handbrake; paper, cable ties being pulled tight and a pen on the clipboard; crowd murmur and phone camera shutters; crickets and a crackling fire at dusk.
  - The stone-block clacks, parchment and card sounds, the wax seal, the stamp and the wipe come from `events.json`, which `ev.js` exports from the page.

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

- **The builder:** Mikey (Mike) Allen, a former soldier with the 2nd Battalion, The Royal Welsh, who served in Afghanistan. He has spoken about living with PTSD. He built the castle as a place for veterans and others to heal; it became the base of his charity, Endex.
- **The build:** he started in 2019 on farmland on Mynyddislwyn mountain, near Wattsville, after a local farmer offered him the land. Over about four years he built it by hand from more than 100 tonnes of locally gathered stone and logs he cut from damaged trees, as dry-stone work with no cement. He learned dry-stone walling with help from the Dry Stone Walling Association of Wales.
- **Visitors:** reports say more than 10,000 people were supported there, including veterans, military widows, children with additional needs, stroke survivors and NHS staff.
- **The council:** in February 2024 Caerphilly County Borough Council planning officials said it breached planning rules, because agricultural land was being used for recreation. The council ordered it taken down. A BBC headline in 2024 read "Castle on hill visited by thousands must come down".
- **Afterwards:** he appealed, and supporters crowdfunded under "Keep Wattsville Castle". He also said he would rebuild it somewhere within the rules. Wikipedia's Wattsville article says the demolition was expected to be completed in 2025. I couldn't confirm the final outcome.

## Narration vs. the record

- The voiceover never says why he built it. The info card adds that he is an army veteran who wanted a place where veterans could heal.
- "His name was Mikey Allen" is past-tense storytelling. As far as the sources show, he is alive.
- "Without a construction crew" fits the reports that he built it by hand without builders or machinery. He did learn from the Dry Stone Walling Association of Wales, and some coverage mentions others helping, so the ghost-crew shot is about the absence of a hired construction crew.
- "Looked like a castle straight out of medieval times" is fair as a description. It was built in the style of a castle ruin, not as a working fortress.

Sources:
- [Caerphilly Observer: Afghanistan veteran builds castle on Mynyddislwyn](https://caerphilly.observer/news/1007029/afghanistan-veteran-mike-allen-builds-castle-on-mynyddislwyn)
- [BBC, via Yahoo News: Castle on hill visited by thousands must come down](https://www.yahoo.com/news/castle-hill-visited-thousands-must-215416012.html)
- [Yorkshire Evening Post: Ex-soldier pledges to rebuild mountain therapy castle](https://www.yorkshireeveningpost.co.uk/watch-this/ex-soldier-pledges-to-rebuild-mountain-therapy-castle-4630372)
- [Construction Management: Ex-soldier builds therapy fort for wellbeing days](https://constructionmanagement.co.uk/ex-soldier-builds-therapy-fort-for-wellbeing-days/)
- [Talker News: Ex-soldier with PTSD helps other veterans at castle he built on a mountain](https://talker.news/2022/01/07/ex-soldier-with-ptsd-helps-other-veterans-at-castle-he-built-on-a-mountain/)
- [JustGiving: Keep Wattsville Castle](https://www.justgiving.com/crowdfunding/michael-allen-933)
- [Wikipedia: Wattsville](https://en.wikipedia.org/wiki/Wattsville)
- [Western Mail (PressReader), 14 May 2024](https://www.pressreader.com/uk/western-mail/20240514/281599540597181)

## Simplifications

- **The castle:** its layout (four walls, a round tower, a square tower, a courtyard with a fire pit) is illustrative, not a survey of the real building. The size and dry-stone, ruin-style look follow the descriptions.
- **People:** Mikey Allen is shown as a generic bearded builder in work clothes, not a likeness. The council officer, the visitors and the ghost crew are generic characters. The notice-on-a-post scene illustrates the enforcement action; it doesn't recreate a filmed event.
- **Dates:** "2019 – 2023" comes from reports that he spent about four years building it. It was already in use by early 2022, so the castle grew while people were visiting.
- **The newspaper clipping:** it quotes the BBC's 2024 headline in a generic clipping style. It isn't a copy of a real page.
- **The landscape:** the valley, the terraced village and the forestry are a low-poly impression of the Sirhowy valley around Wattsville, not an exact map.

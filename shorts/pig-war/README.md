# The Pig War (San Juan Island, 1859)

A 48.6-second vertical (1080×1920) low-poly 3D documentary Short, built around the supplied narration (46.7 s of voice, then the end card). The look follows the MindFeed-style reference clips:
- a serif header showing the day and the place;
- a big counter at top left;
- serif captions with keywords in red;
- small fact chips;
- a warm, vintage grade, with drifting clouds in the sky.

The narration:

> In 1859, one pig nearly caused a war between America and Britain. It all started when an American farmer caught a pig eating his potatoes. Angry, he shot it. But the pig belonged to a British company, and Britain wasn't happy. The argument quickly turned into a much bigger problem. Both Britain and America claimed ownership of the island. Soon, American soldiers arrived, and British warships surrounded the area. For months, both sides prepared for a conflict that could have started a war between two nations. But here's the crazy part. Not a single shot was fired. Instead, both countries agreed to peacefully settle the dispute. In 1872, the island was officially awarded to the United States. And the only casualty of the entire pig war? The pig.

**The narrator** is the curly-haired guy in the black tee. He appears once, at the potato patch, for "the only casualty of the entire Pig War?".

**Only the narrator lip-syncs.** Everyone else keeps their mouth closed.

**No bun guy in this one.**

## Shots

| Time (s) | Shot |
|---|---|
| 0–2.95 | Close-up: a black pig rooting in a potato patch. Title: "the Pig War". |
| 2.95–5.35 | The US Army camp on the ridge, with sentries and the 33-star flag. A British frigate lies in the bay. |
| 5.35–9.45 | Wednesday 15 June 1859. Lyman Cutlar comes out of his cabin with his rifle and sees the pig in his potatoes. (chip: Lyman Cutlar, an American settler) |
| 9.45–11.1 | He raises the rifle and fires. Smoke, and birds burst from the firs. The pig is not shown being hit. |
| 11.1–13.0 | The Hudson's Bay Company's Belle Vue farm: the sign and the sheep. Charles Griffin, who ran the farm, sets off. (chip: it belonged to the Hudson's Bay Company) |
| 13.0–15.0 | Griffin confronts Cutlar outside the cabin. (chip: Cutlar offered $10 · the company wanted $100) |
| 15.0–21.6 | Map: Vancouver Island (British) and Washington Territory (American). The US claim (Haro Strait) and the British claim (Rosario Strait) draw on either side of San Juan Island. (chip: an 1846 treaty didn't say which channel) |
| 21.6–23.5 | Wednesday 27 July 1859, Griffin Bay. Captain George Pickett's company marches up from the wharf. Counter: 64 soldiers. |
| 23.5–25.95 | Three Royal Navy frigates in Griffin Bay. (chip: Royal Navy frigates under Captain Hornby) |
| 25.95–28.65 | US soldiers dig the redoubt and haul a field gun into place. Pickett watches. Counter: by 31 August 1859, 461 Americans, dug in with 14 cannon. |
| 28.65–31.45 | On a frigate's deck: Royal Marines, seamen and an officer at the guns. (chip: Admiral Baynes refused a "war over a pig") |
| 31.45–35.2 | "Not a single shot was fired": a field gun in its embrasure, the frigates beyond, and a bird lands on the muzzle. Counter: shots fired, 0. |
| 35.2–39.0 | Joint occupation, 1860–1872. A US officer and a Royal Marines officer shake hands. (chip: both sides kept a camp on the island) |
| 39.0–41.3 | Monday 21 October 1872, Berlin. Kaiser Wilhelm I signs the arbitration award. (chip: Kaiser Wilhelm I of Germany settled it) |
| 41.3–43.2 | Map: the British line is wiped away and San Juan Island turns blue. (chip: the Royal Marines left in November 1872) |
| 43.2–45.8 | The narrator at the potato patch. |
| 45.8–48.6 | A little "THE PIG 1859" marker in the potato patch at sunset. Counter: casualties, 1 (one pig). End card: "The Pig War · 13 years · not one shot between the armies · casualties: one pig". |

## Facts and sources

Checked by web search against the National Park Service (San Juan Island National Historical Park) and other published summaries of the dispute.

What the Short shows:
- **The shot:** on 15 June 1859, Lyman Cutlar, an American settler, shot a pig belonging to the Hudson's Bay Company that was rooting in his potato patch. He offered $10 for it and the company asked $100.
- **The dispute:** the 1846 Oregon Treaty set the border "through the middle of the channel" between Vancouver Island and the mainland, but didn't say which channel. The US claimed Haro Strait and Britain claimed Rosario Strait, which put San Juan Island in both claims.
- **The landing:** Captain George Pickett's company of the 9th US Infantry landed on 27 July 1859.
- **The ships:** Captain Geoffrey Hornby's Royal Navy frigates came into Griffin Bay.
- **The build-up:** by 31 August 1859 there were 461 Americans on the island, with 14 cannon (NPS figures).
- **Baynes:** Rear Admiral Robert Baynes refused to land troops and start a war, reportedly calling it a war "over a squabble about a pig".
- **Joint occupation:** from March 1860, Royal Marines held English Camp on the north of the island and the US Army held American Camp on the south.
- **The award:** Kaiser Wilhelm I, as arbitrator, ruled for the Haro Strait line on 21 October 1872, so San Juan Island went to the United States. The Royal Marines left on 25 November 1872.
- **The casualty:** the pig was the only casualty.

## Caveats

- **The ships:** sources differ on the number of British warships at different times. Three are shown here, and some accounts say five.
- **Pickett's men:** given as 64 here, the NPS number. Some accounts say 66.
- **The British strength:** often quoted as about 2,000 men and 70 guns. That figure was not checked against the NPS and isn't shown on screen.
- **The pig:** its breed isn't known. It is shown as a black boar.
- **The people:** the figures are generic stand-ins, not likenesses of Cutlar, Griffin, Pickett or the Kaiser.
- **The flags:** the 1859 US flag had 33 stars, as shown. The ships fly a simplified Union Flag ensign, not the exact naval ensign of the day.
- **The marker:** the "THE PIG 1859" headboard in the last shot is an artistic flourish. There is no such marker.
- **The award document:** the text on the paper in the Berlin shot is a short paraphrase in German, not the real award.

## How it's made

Everything is generated in code: no stock footage, samples or existing music.
- **Pictures:** Three.js scenes rendered frame by frame in headless Chromium (`render.js`). The characters are blocky rigs (`blocky.js`, `cast.js`) and the pig is a separate rig (`pig.js`). Sets, ships, the map and the study are in `sets.js`, and the shots are in `scene.js`.
- **Sky:** procedural clouds in the sky shader, drifting slowly over time.
- **Overlay:** the header, counter, captions, chips and end card are in `overlay.js` and `index.html`. Captions come from the narration's word timings (`mkcaps.py`).
- **Lip-sync:** the narrator's mouth follows the narration's loudness (`amp.json`).
- **Clipping check:** `clipcheck2.js` tests every visible body part against every other character, prop and nearby set piece, every 0.1 s, and reports overlaps deeper than 2 cm. The only remaining contacts are deliberate: hands gripping the rifle, the shovels, the quill and each other in the handshake.
- **Score and sound:** an original fife-and-drum score in D major / B minor and all sound effects, synthesized with numpy (`body_main.py`, plus the shared `lib_head.py`, `body_lib.py` and `instr_extra.py`). The sound effects are timed to the picture: footsteps from walking speeds, the pig's rooting rhythm, the shot at 10.26 s, the spades, the handshake and the Kaiser's pen. The mix is mastered to −14 LUFS (`master.sh`).

Rebuild:

```bash
npm install
node render.js frames 4 1
cat lib_head.py body_lib.py instr_extra.py body_main.py > mix.py && python3 mix.py && ./master.sh
npm run video
```

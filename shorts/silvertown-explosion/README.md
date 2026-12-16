# The Silvertown Explosion (19 January 1917)

A 47-second vertical (1080×1920) low-poly 3D documentary Short, built around the supplied narration (43.3 s of voice, then an end card). The look follows the reference POV clips:
- a serif header showing the day and the clock;
- a big counter at top left;
- serif captions with keywords in red;
- a warm, vintage grade.

At 6:52 pm on Friday 19 January 1917, about 50 tons of TNT exploded at the Brunner Mond works in Silvertown, East London. The plant had been purifying TNT for the war since 1915. The narration:

> In 1917, a massive explosion ripped through London, making people believe the Germans were attacking. But it wasn't an air raid. It was a factory. In East London, workers were producing explosives for World War I. Then, a fire broke out, and moments later, around 50 tons of TNT exploded. The blast destroyed nearby buildings, shattered windows, and shook neighborhoods across London. The explosion killed 73 people and injured more than 400. But what made this disaster even worse? Warnings had been raised about the factory's dangerous location, but it continued producing explosives. It became known as the Silvertown Explosion, one of Britain's worst industrial disasters.

**The narrator** is the blocky guy with curly brown hair and a black tee. He appears once, standing in the wrecked road the morning after, to ask "what made this disaster even worse?"

**Only the narrator lip-syncs.** Everyone else keeps their mouth closed. Nobody but the narrator smiles: faces are neutral, and turn worried from the moment the fire starts.

**No bun guy in this one.**

## Shots

| Time (s) | Shot |
|---|---|
| 0–4.0 | Fort Street at 6:52 pm, under gas lamps. A man walks home, and a neighbour stands on her doorstep. At the end of the street a fireball rises over the works. The shock wave reaches them: the camera shakes, the lit windows go dark, slates come off the roofs, and both of them duck with their arms over their heads. Title: "The night London shook". |
| 4.0–6.66 | The neighbours come out and look up at the glowing sky. One man points: is it the Germans? (chip: Zeppelin raids since 1915) |
| 6.66–9.92 | "But it wasn't an air raid": from the smoke rising into an empty sky, the camera tilts down to the burning wreck of the works. |
| 9.92–11.25 | The works by day, 1915–17: on the Thames among the terraces, with London stretching away behind. |
| 11.25–13.85 | Inside the melt-pot room: men stir the molten TNT with paddles while another carries a crate. |
| 13.85–16.55 | A pot catches fire. The men run for the door, and the chief chemist, Andrea Angel, waves them out. |
| 16.55–20.0 | Outside, the melt house is burning. Firemen are at the gate with a hose and the fire engine is in the road. The clock ticks to 6:52, the TNT counter reaches 50 tons, and the plant explodes. At the blast the picture cuts wide down Fort Street: a fireball, a mushroom cloud and debris. |
| 20.0–22.2 | The blast hits the houses on the road: windows burst, the fronts fall in, and the roofs and chimneys are torn off. |
| 22.2–23.3 | A parlour on Fort Street: a mother and daughter at tea. The window blows in. |
| 23.3–25.72 | Map: the shock spreads across London. Across the river, a gasholder at Greenwich blows up. (chip: heard up to 100 miles away) |
| 25.72–30.06 | The morning after: a stretcher carried down the ruined road, a nurse with an injured man, a constable directing, and firemen damping down the ruins. Counters: 73 killed, more than 400 injured. |
| 30.06–32.6 | The narrator in the wrecked road. |
| 32.6–35.8 | 1915: the plant in the middle of crowded streets, with a red danger zone around it. |
| 35.8–38.22 | The work went on, 1915 → 1917. (chip: the inquiry called it a "totally unsuitable" site) |
| 38.22–47.0 | Rising over the smoking ruins: "it became known as The Silvertown Explosion", then the end card and a fade to black. |

## Facts and sources

Checked against:
- the London Museum;
- Historic England;
- the Royal Society of Chemistry;
- London Fire Brigade history;
- History Workshop / The Conversation;
- history.co.uk;
- Wikipedia's article and the sources it cites.

What the Short shows:
- **Date and time:** Friday 19 January 1917, 6:52 pm.
- **Place:** the Brunner Mond works, Silvertown, West Ham.
- **What happened:** a fire broke out in the melt-pot room, and about 50 tons of TNT exploded.
- **Casualties:** 73 killed (69 at once) and more than 400 injured.
- **Damage:** about 900 homes destroyed or made uninhabitable, and tens of thousands damaged.
- **How far it reached:** the blast was heard up to about 100 miles away. A gasholder across the river at Greenwich exploded.
- **The fire station:** Silvertown fire station, opposite the works, was destroyed, and firemen were among the dead.
- **Andrea Angel:** the chief chemist was killed helping workers get out. He was later awarded the Edward Medal.
- **The plant:** it began purifying TNT in September 1915. Brunner Mond had opposed doing it there, in a crowded area.
- **The inquiry:** the official inquiry called the site "totally unsuitable" and criticised the company over safety.
- **The war:** Zeppelins had been bombing London since 1915.

### Narration vs. the record, and simplifications
- **"Making people believe the Germans were attacking":** London had been under Zeppelin and later aeroplane raids, and accounts say many people first thought the explosion was an air raid. How widely people believed this can't be measured, so the Short shows a few neighbours wondering rather than a panic.
- **"Warnings had been raised":** the record supports this. Brunner Mond objected to making TNT in a populated area, and the inquiry found the site unsuitable. The Short doesn't invent named warnings or letters.
- **Clock times:** the header times during the fire (6:49 to 6:52 pm) are approximate. The fire is usually described as burning for a few minutes before the explosion. 6:52 pm is the recorded time of the blast.
- **People:** apart from the chemist, Andrea Angel, everyone is a generic composite: workers, neighbours, firemen, a constable, a nurse and a family. A police constable did help evacuate the area, but his details couldn't be confirmed, so he isn't named or shown as a specific person.
- **Places and buildings:** the works, the melt house, the street layout and the map are simplified reconstructions, not surveys. The Thames on the map is hand-drawn and approximate. The "danger zone" ring is illustrative, not a measured blast radius. The background city is plain blocks to suggest the size of London.
- **The explosion:** it's stylized as low-poly fireball and smoke shapes and is not a physical simulation.

## Files

- `silvertown-explosion.mp4`: the finished Short (1080×1920, 30 fps, 47 s, H.264 with AAC audio).
- `scene.js`: the 14 shots, cameras, lighting and effects. Every frame is a pure function of time.
  - **Lip-sync:** only the narrator's mouth follows the narration (`say()` and `amp.json`).
  - **Effects:**
    - the fireball and mushroom cloud, made of faceted low-poly lumps that cool from yellow to soot;
    - smoke columns;
    - flames, embers and debris;
    - glass shards;
    - the collapsing house fronts and flying roofs;
    - the hose jet;
    - camera shake.
- `cast.js` and `blocky.js`: the characters and their period clothes:
  - flat caps, a bowler, waistcoats and braces;
  - firemen's brass helmets and a police custodian helmet;
  - a nurse's apron with a red cross;
  - long skirts, which are hidden when someone sits so they don't cut through the chair.
- `sets.js`:
  - North Woolwich Road and Fort Street, with brick terraces, granite setts, flagstone pavements and gas lamps;
  - the fire station;
  - the works, with its wall and gate sign, main building, melt house, chimney, sheds, tanks, a jetty and a sailing barge, plus its burning ruin;
  - the river, and the Greenwich gasholder;
  - a low-detail city skyline of blocks, chimneys and church towers on both banks;
  - the melt-pot room and the parlour;
  - the map.
- `overlay.js` and `index.html`: the MindFeed-style overlay (header clock, counters, captions with red keywords, fact chips, map labels, title and end cards).
- `mkcaps.py`: builds `captions.json` and `amp.json` from `transcript.json`, the word timings of the narration.
- `lib_head.py` + `body_lib.py` + `instr_extra.py` + `body_main.py` → `mix.py`, then `master.sh`: the soundtrack. Every sound is synthesized with numpy, with no samples and no licensed music. It is mastered to −14 LUFS, true peak about −2 dBTP.
  - **The score** is an original piece in D minor at 70 bpm. It moves through:
    - a still, uneasy night;
    - a heartbeat pulse while the street looks up;
    - a hit on "factory";
    - a pizzicato working pulse for 1915;
    - a driving string ostinato and a riser into the blast, then silence and ringing ears;
    - a low cluster under the collapse;
    - a sombre piano theme for the morning after;
    - a semitone "warning" horn over a ticking pulse;
    - a hit on "Explosion" and a final resolved D-major chord.
  - **Sound effects** are timed to the picture:
    - footsteps at the walking and running speeds;
    - gas lamps hissing;
    - the two blasts (crack, sub punch and long rumble);
    - slates, glass and debris;
    - fire roar and crackle;
    - the paddles in the melt and steam;
    - the fire catching;
    - the hose and the engine's pump;
    - collapsing fronts;
    - teacups and the window blowing in;
    - the shock rolling across the map;
    - the morning wind.
  - **Narration stays on top:** the music sits about 13 dB under the voice and ducks while he speaks. Effects duck under speech too. The second blast is held down for the word "exploded", then swells in the pause after it.
- **Checks:**
  - `clipcheck2.js` tests every visible character's meshes against every other character, every prop and every nearby set mesh (oriented boxes, separating-axis test), frame by frame. `clipsum.py` summarises its output. The only contacts left are deliberate: hands gripping the paddles, the nurse's hand on the injured man's shoulder, and the workers stepping into the dark doorway as they run out.
  - `probe.js` renders stills from any camera, and `meshinfo.js` identifies a mesh by id.

### Rebuild

```bash
npm install
```

```bash
python3 mkcaps.py
```

```bash
node ev.js
```

```bash
cat lib_head.py body_lib.py instr_extra.py body_main.py > mix.py && python3 mix.py && ./master.sh
```

```bash
node render.js frames 4 1
```

```bash
npm run video
```

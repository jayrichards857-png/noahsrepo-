# The Christmas Truce (Western Front, 1914)

A 57-second vertical (1080×1920) low-poly 3D documentary Short, set to the supplied narration (53.8 s of voice plus an end card). At Christmas 1914, along stretches of the Western Front, British and German soldiers stopped fighting. They sang carols to each other, climbed out of their trenches, shook hands in no man's land, swapped small gifts and, in a few places, kicked a football about. Within days the war was back.

The narrator is the blocky guy with curly brown hair and a black tee. He opens the Short standing in no man's land on Christmas Eve and closes it beside the little candle tree left in the snow.

**Only the narrator lip-syncs.** His mouth is the only one driven by the narration. The singers' mouths follow the notes of the carols they are singing, from the same note list (`carols.json`) the soundtrack sings from. Everyone else keeps their mouth closed while the narrator talks, and when the soldiers laugh it shows in their eyes and shoulders, not their mouths.

## Find the bun guy

The guy with the bun (thin moustache, soul patch, silver chains, black tee and jeans) is hidden in the football match (**40.6–42.6 s**). He's in the crowd of soldiers watching the game, at the right-hand edge of the picture, standing next to a German in a field cap with a red band. When the goal goes in, everyone else throws their arms up; he doesn't.

## Shots

| Time (s) | Shot |
|---|---|
| 0–5.55 | Christmas Eve, in no man's land. The narrator talks to camera while candles light up one by one on the little trees along the German parapet behind him. On "the enemy" he points back over his shoulder, and a German on the fire-step stands up and waves. A flare drifts over the line. |
| 5.55–11.05 | December 1914: the Western Front from the air. Two lines of trenches zig-zag across a frozen, shell-pocked landscape, with smoke on the horizon and gun flashes in the distance. |
| 11.05–14.85 | Looking down a freezing British trench: two men warm their hands at a brazier, one blows into his hands on the fire-step, one stamps his feet, and a sentry peers towards the German line. |
| 14.85–17.6 | Over the sentry's shoulder: the German parapet, 30 metres away across no man's land. A German peeks back. |
| 17.6–20.95 | Christmas Eve night in the German trench: a soldier kneels and lights the candles on a small tree, one by one, with a match. |
| 20.95–24.4 | He starts to sing "Stille Nacht" (Silent Night) behind the little tree. The camera pulls back along the trench and rises as more Germans come along the trench, join in and lift their heads to the sky. |
| 24.4–27.25 | In the British trench the sentry hears it and turns his head. The camera pulls back and rises to show the men behind him in the trench look up and start to sing back. |
| 27.25–28.25 | Over the British sentry's shoulder: "O Come, All Ye Faithful" carries across no man's land to the candle trees on the German parapet. |
| 28.25–30.15 | Christmas morning: a German soldier climbs his ladder and steps out over the parapet. |
| 30.15–31.65 | A British soldier climbs out too, while others peek over the top. |
| 31.65–33.3 | They walk out into no man's land and meet in the middle. |
| 33.3–35.8 | They shake hands, and the British soldier gives the German a small brass gift tin. |
| 35.8–38.6 | Two British and two German soldiers share food: a sausage one way, chocolate the other. They laugh, and one pats another on the shoulder. |
| 38.6–40.6 | Over a German soldier's shoulder: a British soldier runs up and kicks a football to him, and he traps it under his boot. |
| 40.6–42.6 | A kickabout with caps for goalposts. A German shoots, the British keeper dives the wrong way, and the crowd of soldiers cheers the goal. |
| 42.6–44.65 | The camera cranes up over the game, with both sides watching. |
| 44.65–47.65 | Boxing Day: the soldiers walk back to their own trenches. The little tree and the ball are left in the snow. One German turns and waves. A flare goes up and the guns start again on the horizon. |
| 47.65–57.0 | The narrator, beside the tree left in the snow, finishes the story. The camera pulls back and up over the battlefield for the end card and a fade to black. |

## Files

- `christmas-truce.mp4`: the finished Short (1080×1920, 30 fps, 57 s, H.264 with AAC audio).
- `scene.js`: the whole timeline (18 shots), the cast, the cameras, the lighting and the effects. Every frame is a pure function of time, and shots cross-dissolve over 0.3 s.
  - **Lip-sync rule:** `say()` (mouth shapes from the narration's loudness in `amp.json`) is only ever called on the narrator. `sing()` opens the singers' mouths on each note of their carol, by vowel, from `carols.json`. `laugh()` closes the eyes and shakes the shoulders, with the mouth shut.
  - **Hands reach real targets:** the match touches each wick, hands meet in the handshake, and the tin, sausage and chocolate pass from hand to hand. The torso leans until the hand can reach, and two-bone leg IK puts the trapping foot on the ball.
  - **Climbing:** the climbers' feet land on the ladder rungs. Their hands slide up the rails and hold the tops, never above their shoulders.
  - **Football:** the kicker's foot meets the ball on the frame it starts to roll.
  - **Walking:** walking speed matches the stride, so feet don't slide.
  - **Effects:** falling snow, smoke columns, breath puffs in the cold, mist at dawn, flares and distant gun flashes. Candle flames have a glow, and the lit trees cast real warm light. The lighting goes from grey, cold daylight in the trenches, to warm candlelight at night, to bright frost on Christmas Day, to pale dawn and dusk at the end.
- `sets.js`: the battlefield. Two trench lines 30 m apart, with sandbagged parapets, fire-steps, duckboards, ladders and braziers. Barbed wire on pickets, shell holes, and a frozen no man's land of mud and snow (value noise, so the snow lies in patches). Little candle trees on the parapets, and smoke, shattered trees and ruined farms on the horizon.
- `blocky.js`: the character rig. This Short adds the 1914 headgear: the British peaked service-dress cap, the German Pickelhaube under its field-grey cloth cover, and the soft German field cap.
- `carols.py` → `carols.json`: the two carols as timed notes (syllable, vowel, mouth openness, pitch). Both melodies are public domain: "Stille Nacht" (Franz Gruber, 1818) and "Adeste Fideles" / "O Come, All Ye Faithful" (18th century).
- `overlay.js` and `index.html`: the on-screen graphics, in the style of the reference POV clips.
  - **Header:** the place and date, with a clock that runs from Christmas Eve to Boxing Day.
  - **Counter:** top left, the distance between the British and the Germans in our scene. It shows 30 m, falls to 0 m when they meet, and goes back to 30 m on Boxing Day.
  - **Text:** the serif title, word-by-word italic captions with red keywords, fact chips, and the end card.
- `mkcaps.py`: builds `captions.json` (the caption chunks) and `amp.json` (the narrator's mouth openness per frame) from `transcript.json`, the word timings of the narration.
- `body_lib.py` + `body_main.py` → `body.py` → `mix.py` and `master.sh`: the soundtrack, mixed under `narration.mp3` and mastered to −14 LUFS with a −1.5 dBTP ceiling. Every sound is synthesized with numpy, with no samples and no licensed music.
  - **The score** is an original orchestral cue that builds from almost nothing to the full orchestra:
    - A lone celesta opens over the hook.
    - Low strings play a lament for the battlefield from the air, then thin out to a single cold note in the trench.
    - A harp plays while the candles are lit, with a chime as each one catches.
    - The strings hold the harmony under the singing.
    - When both sides climb out, violins take up "O Come, All Ye Faithful", and the horns and a timpani roll build to a full C major chord as the two men shake hands.
    - The food shot resolves warmly.
    - Bouncy pizzicato, glockenspiel and brushes play under the football, with a hit for the goal.
    - On Boxing Day the music falls back to a low drone.
    - The ending reprises "Silent Night" on celesta and strings.
  - **The singing** is synthesized too. A source-filter "formant" voice model turns the carol notes into sung vowels for each man, with slightly different voices, timing and vibrato. One German starts alone and others join him. The British answer in harmony, and the German choir fades into the distance as the British sing back.
  - **Sound effects:** wind, distant guns, a flare going up, a brazier crackling, boots on duckboards, breath in the cold, a match strike and candles catching. Also ladder rungs and footsteps in the snow, cloth on the handshake, the tin's clink and a wrapper's rustle, closed-mouth chuckles, the ball being kicked, trapped and hitting the snow, a cheer for the goal, and crows on Boxing Day.
  - **Overlay sounds** for the title, header, counter, chips and end card come from `events.json`, which `ev.js` exports from the page.
- Checking tools:
  - `probe.js` renders single test frames from any camera, and `face.js` renders a close-up of any character's face.
  - `sheet.py` makes contact sheets, `tools/proj.py` projects points to the screen for framing, and `qa.py` looks for jumps between frames outside the cuts.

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

- **The setting:** the Western Front in Flanders, December 1914. The war was about five months old. After weeks of rain the trenches were flooded with mud, then a hard frost set in around Christmas Eve.
- **Christmas trees:** thousands of small Christmas trees were sent to the German troops, and many were set up with candles along the German trenches.
- **The singing:** many accounts describe Germans singing "Stille Nacht" on Christmas Eve, and the British singing back. In one often-quoted British account, the two sides took turns singing carols, and when the British began "O Come, All Ye Faithful" the Germans joined in with the Latin words, "Adeste Fideles".
- **Unofficial:** no one ordered it. The truces were started by the men themselves in different places along the line, and senior commanders disapproved.
- **Gifts:** men swapped tobacco, food, buttons and badges. British soldiers that Christmas had received gift tins like the one in the handshake shot.
- **Football:** a handful of reliable accounts mention football in no man's land. Where they do, it sounds like a friendly kickabout, not an organized match.
- **How it ended:** in most places the fighting was back within days, though in some sectors the quiet lasted longer.
- **How many:** estimates of how many soldiers took part run up to about 100,000. That is an estimate, not a count.

## Narration vs. the record

- **"Something unbelievable happened":** it wasn't one event. There were many separate local truces along the front, and in other places the fighting went on through Christmas.
- **"Climbed out of their trenches":** in many places the men met on Christmas Day, which is how the Short shows it, but some met on Christmas Eve. Some truces also included burying the dead lying in no man's land. The Short doesn't show that part.
- **"Some even played football together":** the evidence is thin and much argued over. The Short shows a small kickabout with caps for goalposts. It's a dramatization, not a known match, and no score is shown.
- **"The next day, the fighting returned":** the Short shows the guns coming back on Boxing Day. In reality the end came at different times in different sectors, from Boxing Day to the New Year.
- **The distance:** our trenches are 30 metres apart. In reality no man's land varied along the line, from a few dozen metres to several hundred.

## Simplifications

- **Characters:** every soldier is a generic composite character, not a likeness of a real person.
  - The British wear khaki service dress with a peaked cap. The Germans wear field grey, with either the Pickelhaube under its cloth cover or a soft field cap.
  - Nobody has a steel helmet: those only arrived in 1915–16.
  - There are no regimental insignia.
- **The sector:** it isn't a specific real place. It's a stylized stretch of Flanders front with two trench lines, wire, shell holes and shattered trees.
- **Weather:** the frost is in the record. The light snow falling in some shots is for the look of the film: snow is mentioned in some places but not everywhere.
- **Clock and counter:** the clock times in the header are illustrative, not from a specific account. The distance counter is for our scene only.
- **Night lighting:** Christmas Eve is lit like a film night, so the soldiers can be seen.
- **The carols:** both carols are shortened to their first lines. The voices are synthesized from scratch: they sing the tunes and vowels, not clear words.
- **The ending:** the gun flashes and the flare on Boxing Day stand for "the fighting returned". Nobody is shown being hurt.

## Sources

The facts above were checked against web search results summarizing the pages below. The full pages themselves couldn't be opened from the build environment.

- World History Encyclopedia: The Christmas Truce
- History.com: soldier accounts of the 1914 Christmas Truce
- NPR (25 December 2014): the Christmas Truce at 100
- Sports Illustrated (25 December 2018): the Christmas Truce and football
- Smithsonian Magazine: The Story of the WWI Christmas Truce
- The Gazette (UK official public record): the Christmas Truce of 1914
- TIME (2014): the Christmas Truce
- Historic UK: the Christmas Truce 1914
- The Long, Long Trail: Christmas Truce legends, myths and realities
- Wikipedia: Service Dress (British Army)
- Military Trader: the British "Gor' Blimey" trench cap

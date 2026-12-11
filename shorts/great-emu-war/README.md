# The Great Emu War

A 47.8-second vertical (1080×1920) low-poly 3D history Short, narrated over the supplied voice-over. Western Australia, 1932: emus wreck the wheat crops, farmers ask the federal government for help, the army sends three soldiers with two Lewis guns, and the emus win.

- `scene.js`: the timeline. It has 19 shots, the cast, the cameras and the physics helpers (IK emu legs, wheat that bends around the birds, the fence wire that stretches and snaps, spent cases that land on the ground). Every frame is a pure function of time, and shots cross-dissolve.
- `blocky.js`: the blocky character rig. The narrator is the curly-haired guy in the black tee.
- `emu.js`: the instanced emu herd with two-bone IK legs, so feet stay planted.
- `farm.js` and `props.js`: the wheatbelt farm and dam, the 1930s truck, the Lewis gun, and the minister's office.
- `overlay.js` and `index.html`: the typewriter text. The header types itself, the odometer counters roll, captions are typed onto paper with highlighter sweeps, and stamps slam down.
- `mix.py` and `master.sh`: an original synthesized march score with typewriter, stamp, emu, fence, truck and gunfire sound effects, mixed under `narration.mp3` and mastered to −14 LUFS. The typing and stamp cues come from `events.json`, which is exported from the page with `window.overlayEvents()`.

## Build

```bash
npm install
npm run frames
npm run mix
npm run video
```

## History notes

On-screen dates and numbers follow the published accounts. Major G.P.W. Meredith of the Royal Australian Artillery led two soldiers with two Lewis guns and 10,000 rounds in the Campion district. Shooting began on 2 November 1932, and the force was recalled on 10 December 1932. Meredith's report claimed 986 kills for 9,860 rounds, but that figure is the army's own count.

Sources: [Wikipedia: Emu War](https://en.wikipedia.org/wiki/Emu_War), [Britannica: Emu War](https://www.britannica.com/topic/Emu-War), [History Hit: The Great Emu War](https://www.historyhit.com/the-great-emu-war/).

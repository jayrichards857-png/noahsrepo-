# The well that uncovered an army (Terracotta Army, 1974)

A 44.6-second vertical (1080×1920) low-poly 3D documentary Short, set to the supplied narration (41.2 s of voice plus a 3.4 s end card). In March 1974, farmers digging a well near Xiyang village, Lintong (east of Xi'an, Shaanxi) hit fragments of a life-sized clay soldier. They had found the edge of the Terracotta Army, the buried guard of the tomb of Qin Shi Huang, China's first emperor.

The narrator is the blocky guy with curly brown hair and a black tee. He appears in the field at the start, again on "But they had no idea…", and at the glass rail of the museum hall in the last shot.

## Find the bun guy

The guy with the bun (thin moustache, soul patch, silver chains, black tee) is hidden in the last shot (**41.45–44.6 s**). He's among the museum visitors at the rail over Pit 1, in the second row just right of the narrator. He's half hidden behind a grey-haired visitor, with his phone held up over that visitor's shoulder. His camera flash goes off at **43.0 s**.

## Shots

| Time (s) | Shot |
|---|---|
| 0–3.75 | Spring 1974, a dry field. The narrator; behind him, villagers digging a well with a wooden tripod and bucket. |
| 3.75–7.45 | A cutaway of the well. The hoe strikes something hard (4.72 s), and a clay face is brushed clear. |
| 7.45–9.75 | The pieces laid out on a mat: a head, an armoured torso, an arm, a forearm, a shin and a bronze arrowhead. |
| 9.75–11.95 | The whole soldier rises in gold beside two farmers, with a life-size scale bar. |
| 11.95–14.95 | "But they had no idea…" The narrator; the farmers turn the head over in their hands. |
| 14.95–18.1 | The cutaway again, deeper: corridors full of soldiers under the well. |
| 18.1–20.15 | Archaeologists at work in Pit 1: brushes, a trowel, a string grid, fallen figures. |
| 20.15–25.5 | From the east end of Pit 1: the vanguard and the corridors, then up into an aerial view of the whole pit. |
| 25.5–29.2 | Close on faces, topknots and armour plates. |
| 29.2–32.2 | Back in time to a workshop around 210 BC: figures being finished, painted and fired. |
| 32.2–36.0 | The plain around 210 BC: the pit being roofed over, then the camera turns west to the emperor's tomb mound. |
| 36.0–39.75 | The cutaway once more, under a field whose days, nights and seasons race past. |
| 39.75–41.45 | The buried soldier's view up the well as the hoe comes down. |
| 41.45–44.6 | Today: the museum hall over Pit 1, visitors at the rail, end card. |

## Files

- `scene.js`: the whole timeline (15 shots, the cast, the cameras and the per-shot lighting). Every frame is a pure function of time. Shots cross-dissolve over 0.3 s. Labels pinned to the scene (the scale bar and the map pins) follow points projected from the 3D camera.
- `sets.js`: the 1974 field and Xiyang village; the well, its cutaway and the corridors under it; Pit 1 with 11 lanes (9 corridors between rammed-earth walls, plus two flank corridors), brick floors, the vanguard, chariot teams and the excavation edge; the roof going on around 210 BC; the museum hall; the Qin workshop and kiln; the tomb mound with its walls.
- `warriors.js`: the clay soldier builder. Armour types, poses, hairstyles (topknots, braids, caps), moustaches and beards, three levels of detail, and painted versions. It also builds the broken pieces, cut from the same model.
- `blocky.js`: the character rig (a 1970s soft cap and a straw sun hat were added for this Short).
- `overlay.js` and `index.html`: the on-screen graphics, in the SunshineStudios palette of cream, gold and terracotta, with cinnabar red for keywords. A place and year header on top, a stat block top-left, the title, italic word-by-word captions, fact chips, the emperor card with a 秦 (Qin) seal, the scale bar, the pit label, the map pins and the end card.
- `body.py` → `mix.py` and `master.sh`: the soundtrack, mixed under `narration.mp3` and mastered to −14 LUFS with a −1.5 dBTP ceiling. Every sound is synthesized with numpy, with no samples and no licensed music.
  - The score is an original piece in D minor pentatonic for plucked zither, a clay vessel flute, bronze chime bells, strings and deep drums. It deliberately avoids the stock "oriental riff".
  - It opens warm and curious, tightens to a hit on the hoe strike, then shimmers as the face appears. One note plays for each piece found, and a golden swell carries the life-size soldier. It drops away on "But", turns dark and low beneath the earth, and starts a working pulse for the dig. The full ensemble plays for the thousands of warriors, with a bell on each of "features", "hairstyles" and "armor". A falling zither glissando goes back 2,000 years. Slow drums and bells play for the emperor's tomb (the big bell lands on "Qin"). A turning ostinato runs under the centuries, there's a hush and a hit for the second strike, and a warm major resolution ends the hall shot.
  - Sound effects and ambience: wind and skylarks; the shovel and the rope over the pulley; the hoe hitting clay; soil, brushes and trowels; clay pieces set on the mat and the tink of a bronze arrowhead; a rumble and lamps glowing on underground, with drips; footsteps; the kiln fire; a sweep for each day and crickets for each night of the time-lapse; the museum crowd and phone shutters.
  - Overlay sounds (ticks, chips, the seal, map pins, header changes) come from `events.json`, which `ev.js` exports from the page.

## Build

```bash
npm install
npm run frames
npm run events
npm run mix
npm run video
```

The `frames` step renders headless with Chromium and Playwright and takes a while on a CPU. The 秦 seal on the emperor card uses the WenQuanYi Zen Hei font if it is installed; otherwise the browser falls back to another CJK font.

## Facts used on screen

- **The find:** in late March 1974 (sources give the 23rd or the 29th), during a drought, Yang Zhifa and other villagers from Xiyang, in Lintong District east of Xi'an, were digging a well. A few metres down they hit fragments of a terracotta figure, including a head, along with bronze arrowheads. Zhao Kangmin of the local museum recognized them as Qin-dynasty work, and archaeologists began excavating later in 1974.
- **The army:** an estimated 8,000+ soldiers across three pits, plus about 130 chariots with 520 horses and 150 cavalry horses (a 2007 estimate). Only part of it has been excavated, so the totals are estimates.
- **Pit 1:** about 230 × 62 m, with an estimated 6,000 figures. Its corridors are separated by rammed-earth walls, floored with small bricks and were once roofed with timber. Infantry figures are life-sized, averaging about 1.8 m.
- **Making them:** bodies and heads were made from moulds and then finished by hand: hair, moustaches, faces and armour detail. Heads were made separately and attached. They were fired in kilns and originally painted in bright colours, most of which has flaked away.
- **Purpose and date:** the army guards the mausoleum of Qin Shi Huang (259–210 BC), who unified China in 221 BC. Work on the mausoleum began in 246 BC, and the army was buried around 210–209 BC, over 2,000 years ago. The army lies about 1.5 km east of the tomb mound, which is still largely unexcavated.

## Narration vs. the record

- **"Each soldier had unique facial features":** widely repeated, and true in the sense that no two finished figures are quite alike. The heads were built from a limited set of moulds, though, and individualized by hand afterwards. They weren't each sculpted from scratch.
- **"Pieces of a life-sized clay soldier":** the well diggers found fragments, not one neat set. The "5 pieces of one clay soldier" counter and the golden soldier are a dramatization of that moment.
- **"Remained buried, waiting to be discovered":** yes, though not intact. The pits' timber roofs collapsed (Pit 1 also shows signs of an early fire), and most figures were found broken and have been pieced back together. The fallen figures in the dig shot nod to that.

## Simplifications

- The cutaways under the well are illustrations. The real well hit the edge of the buried army, not a neat corridor directly beneath, and the real corridors were filled with collapsed roof and earth, not open voids.
- The pit model is shorter than the real 230 m.
- The wooden chariots are left out (they rotted away), so the horse teams stand alone, as they do in the pit today.
- Faces, armour and hair are blocky stand-ins for the real, much finer detail.
- The workshop is an imagined reconstruction of how figures were finished, painted and fired.
- The roof shown going on in 210 BC is simplified.
- The 1970s villagers and archaeologists are generic characters, not likenesses of Yang Zhifa, Zhao Kangmin or anyone else.
- Qin Shi Huang is never shown, because there's no reliable portrait of him.
- The museum hall is a simplified arched hall over Pit 1 (the real hall opened in 1979).

## Sources

- Wikipedia: [Terracotta Army](https://en.wikipedia.org/wiki/Terracotta_Army), [Yang Zhifa](https://en.wikipedia.org/wiki/Yang_Zhifa), [Mausoleum of Qin Shi Huang](https://en.wikipedia.org/wiki/Mausoleum_of_Qin_Shi_Huang)
- Smarthistory: [The Terracotta Warriors](https://smarthistory.org/the-terracotta-warriors/)
- World History Encyclopedia: [Terracotta Army](https://www.worldhistory.org/Terracotta_Army/)
- The Met: [Terracotta Warriors, Age of Empires](https://www.metmuseum.org/articles/terracotta-warriors-age-of-empires)
- National Geographic: articles on Emperor Qin and the terracotta warriors
- Travel China Guide: who found the terracotta warriors; infantry figures; kneeling archers
- USC Scalar, *Terracotta Army*: Pit 1
- BBC: obituary of Zhao Kangmin
- swissinfo: "The man who dug a well and found an army"

# The Cadaver Synod: POV, you're on trial and already dead (Rome, 897)

A 43.6-second vertical (1080×1920) low-poly 3D documentary Short, built around the supplied narration (40 s of voice, then the end card). It keeps the regular SunshineStudios look: blocky figures with squared heads and painted faces, cream serif titles with red keywords and a warm vintage grade.

The narration:

> Imagine being put on trial after you're already dead. In the year 897, Pope Stephen VI ordered the body of his predecessor, Pope Formosus, to be dug up and brought into a courtroom. But this wasn't a normal trial. Formosus was dressed in his old papal robes, placed on a throne, and accused of breaking church laws. A deacon was even assigned to speak on behalf of the corpse. Stephen declared him guilty and stripped him of his papal status. But the bizarre decision caused outrage in Rome, and just months later, Stephen himself was overthrown and imprisoned. This became known as the Cadaver Synod, one of the strangest trials in history.

**The narrator** is the curly-haired guy, with springy hooked curls and an open smile modelled on the supplied reference picture, dressed as a Roman notary of the 890s: a rust wool tunic with purple stripes, a green cloak pinned at the shoulder with a brooch, leg wraps and leather shoes, and a wax tablet for his notes. He wears the same outfit in all four of his scenes.

**Only the narrator lip-syncs.** Everyone else keeps their mouth closed. **No bun guy in this one.**

## Shots

| Time (s) | Shot |
|---|---|
| 0–1.9 | Through the accused's own eyes: pale blocky hands on the arms of a throne, and a furious pope pointing at you. Title. |
| 1.9–3.6 | The reveal: you have been dead for nine months. |
| 3.6–5.4 | **The narrator** in a street in Rome. |
| 5.4–8.4 | Stephen VI gives the order. |
| 8.4–10.3 | The grave is opened and the shrouded body comes up on ropes. |
| 10.3–11.3 | A map: from St Peter's to the Lateran. |
| 11.3–12.2 | Carried up the nave on a bier, through the crowd. |
| 12.2–14.3 | **The narrator** in the court. |
| 14.3–17.0 | The chasuble and the tall white papal cap go on. |
| 17.0–18.2 | On the throne, with the whole court watching. |
| 18.2–20.8 | The charge is read. The head slumps. |
| 20.8–24.4 | The deacon points at the corpse, bends down to listen, and waits. |
| 24.4–27.6 | Guilty. The cap comes off and the robes are on the floor. |
| 27.6–31.1 | Rome rises up. |
| 31.1–32.4 | Months later, the opening shot turned round: now it is Stephen in the throne, and the crowd comes up the nave with torches. |
| 32.4–34.0 | Stephen is dragged down his own church and loses the cap. |
| 34.0–35.0 | The cell. |
| 35.0–36.4 | **The narrator** walks through the court. |
| 36.4–37.6 | A leaf turns in an illuminated chronicle: *Synodus Horrenda*. |
| 37.6–40.4 | **The narrator** beside Formosus. |
| 40.4–43.6 | The grave closed again, with candles. End card. |

## Facts used

- Formosus died on 4 April 896. The trial was held about January 897, so he had been dead for about nine months.
- It took place in the Lateran basilica, the pope's own cathedral.
- He was accused of perjury, of moving from one diocese to another and of seizing the papacy. The question on screen shortens one from the medieval account: "Why did you usurp the universal Roman See?"
- A deacon was appointed to answer for him.
- He was found guilty, his vestments were taken off and his acts as pope were annulled.
- His body was buried, then thrown into the Tiber.
- An uprising deposed Stephen, who was imprisoned and strangled in the summer of 897.
- In December 897 Theodore II annulled the synod and had Formosus buried again in St Peter's. John IX confirmed this in 898 and banned trials of the dead.
- No pope has used the name Formosus since.
- The three-tiered papal crown did not exist yet. Popes of this period are thought to have worn a tall white cap.

Notes on the narration and the story:
- **"His predecessor."** Loosely true. Boniface VI was pope for about 15 days between Formosus and Stephen VI.
- **Left out:** the three fingers Formosus used for blessings were cut off. That was too grim for this Short, so it is only noted here.
- **Stephen's number.** Some lists call him Stephen VII. The narration's "VI" is the usual one today.

What is dramatised:
- The faces, the deacon bending down to listen, the slumping head and the exact staging of the trial.
- The narrator, the crowd and the dug-up body, which is drawn as a clean cartoon skeleton rather than realistically.
- The look of the Lateran. The basilica of 897 no longer exists, so the set is based on what is known of early Roman basilicas: a five-aisled hall, reused columns, a mosaic apse and hangings.
- The illuminated chronicle page. It was drawn for this Short and is not a real document. The writing on it is decorative strokes, not Latin text.
- The mob entering the basilica. The sources say there was an uprising and Stephen was deposed, not where he was seized.
- The clergy standing round the apse, and the mosaic saints behind them, which are invented figures.
- The map is schematic and the route is a guess.

## Sources

Read directly: Wikipedia on the [Cadaver Synod](https://en.wikipedia.org/wiki/Cadaver_Synod), [Pope Formosus](https://en.wikipedia.org/wiki/Pope_Formosus), [Pope Stephen VI](https://en.wikipedia.org/wiki/Pope_Stephen_VI) and the [Lateran basilica](https://en.wikipedia.org/wiki/Archbasilica_of_Saint_John_Lateran).

Used through search extracts: [National Geographic](https://www.nationalgeographic.com/history/history-magazine/article/vatican-dead-pope-on-trial), [JSTOR Daily](https://daily.jstor.org/the-cadaver-synod-putting-a-dead-pope-on-trial/), [Medievalists.net](https://www.medievalists.net/2025/05/cadaver-synod), [TheCollector](https://www.thecollector.com/cadaver-synod-pope-formosus/), and Wikipedia on the [papal tiara](https://en.wikipedia.org/wiki/Origins_of_the_papal_tiara) and [vestments](https://en.wikipedia.org/wiki/Origins_of_ecclesiastical_vestments).

## Sound

Everything except the voice is synthesized in `body_main.py`: no samples and no existing music. One short chant in the Dorian mode, written for this Short, is the thread. Synthetic low voices carry it with organ, lyre, frame drum, fiddle and bells. It threatens in the hook, climbs with the ropes, dresses the dead man like a king, tiptoes round the deacon, falls with the verdict, becomes the uprising's drums and ends in the major. The footsteps, ropes, robes, scroll, cap, turning page, cell gate and tomb lid are timed to the picture. Mastered to −14 LUFS.

## Rebuild

```
npm install
bash build.sh                 # scene.js from nm/
node ev.js && npm run mix     # needs python3 with numpy, and ffmpeg
npm run frames                # 1308 frames
python3 qa.py                 # jumps that are not shot changes
npm run video
```
`npm run clipcheck`, `npm run zcheck` and `node smooth.js` look for overlapping objects, flickering surfaces and jerky motion.

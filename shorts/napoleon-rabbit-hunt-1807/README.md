# The day Napoleon lost to rabbits

A 65.4-second vertical Short about the rabbit hunt of July 1807, when a few hundred hungry tame rabbits are said to have chased Napoleon back to his carriage. Low-poly blocky 3D, rendered frame by frame with Three.js. The voice is the supplied narration; the script is followed word for word.

Video: `napoleon-rabbit-hunt-1807.mp4` (1080×1920, 30 fps, 65.4 s).

## What happens

| Time | Picture |
| --- | --- |
| 0.0–7.7 | Napoleon and his men run from a flood of rabbits, yelling. Then the plan: a proud pose, a gun lowered as the ears come up, and the chase again. |
| 7.7–14.8 | The narrator in the park; Marshal Berthier in his study, planning the day on a map with carved pieces. |
| 14.8–19.3 | Farmers bring rabbits by the basket. The hunting party lines up. |
| 19.3–24.8 | The mistake: the narrator feeds a carrot to a rabbit that isn't afraid. Tame rabbits crowd a farmer; a wild one bolts. |
| 24.8–31.9 | The cages open, nobody runs away, and then everybody runs the wrong way. |
| 31.9–44.4 | Confusion, a closing ring, rabbits at the boots, whips and shooing that change nothing. |
| 44.4–48.8 | The party turns and runs for the carriages, shouting. |
| 48.8–56.5 | The conqueror with his map of Europe, and the same man backing away from rabbits. |
| 56.5–60.0 | No enemy army, no battlefield: a quiet lawn full of rabbits. |
| 60.0–65.4 | The coach gallops off with the rabbits behind it. A rabbit sits behind the hat that was left in the grass. End card. |

The narrator wears the same outfit all the way through: a russet tailcoat with a green collar, a striped yellow waistcoat, white cravat, buff breeches, riding boots and a leather game bag.

## Facts used

- The hunt is placed in July 1807, just after the Treaties of Tilsit. Alexandre Berthier, Napoleon's chief of staff, organized it on his own land outside Paris.
- He had rabbits bought from farms, one account says a thousand. They were tame, used to people bringing food, and had not been fed that day.
- "All those rabbits … suddenly collected first in knots, then in a body; … and in an instant the whole phalanx flung itself upon Napoleon." Coachmen cracked their whips, and the rabbits came back round the sides. Napoleon retreated to his carriage.
- Napoleon's hunt wore green coats with gold and silver lace, and he wore the green coat of the Chasseurs of the Guard with a plain black hat.

What is uncertain, staged or simplified:
- **The story rests mainly on one book**, the memoirs of General Paul Thiébault, printed in the 1890s, decades after the event. He disliked Berthier, and some historians doubt the story or think he made it funnier than it was. The video says "As told in one general's memoirs".
- **The number of rabbits differs** from account to account, from hundreds to 3,000. The narration says hundreds.
- **The exact park is not certain.** The château and gardens are invented in the style of the time and are not a model of Berthier's house.
- The trees, flower beds, fountains, flag, birds, butterflies and hens are set dressing, added to make the scenes feel alive. No source describes them.
- The park plan, the other guests, the servants and the farmers are invented. The bodyguard in the turban stands for Roustam Raza, who attended Napoleon in those years; I found no source that puts him at this hunt.
- The map shows the French Empire and its client states in simplified outline. The coastline comes from Natural Earth (public domain).

## Sources

Read: [Deseret News, October 4, 2023](https://www.deseret.com/u-s-world/2023/10/4/23901896/the-battle-napoleon-bonaparte-lost-to-rabbits), which quotes Thiébault's memoirs, and on Wikipedia [Louis-Alexandre Berthier](https://en.wikipedia.org/wiki/Louis-Alexandre_Berthier), [Château de Grosbois](https://en.wikipedia.org/wiki/Ch%C3%A2teau_de_Grosbois) and [Uniforms of Napoleon](https://en.wikipedia.org/wiki/Uniforms_of_Napoleon).

Used only as excerpts in search results: [Mental Floss](https://www.mentalfloss.com/article/51364/time-napoleon-was-attacked-rabbits), [Just History Posts](https://justhistoryposts.com/2023/01/27/a-brief-moment-of-history-when-napoleon-took-on-rabbits/), [Curious Rambler](https://curiousrambler.com/when-napoleon-met-his-bunnyloo/), [the Spectator's review of the memoirs, 1896](https://archive.spectator.co.uk/article/17th-october-1896/20/baron-thi-e-bault) and [a surviving imperial hunt uniform](https://www.proantic.com/en/1694624-uniform-of-the-hunting-party-of-emperor-napoleon-i-gal-sorbier.html).

## Sound

The music and all the other sounds are synthesized in `body_main.py`; no existing music. The shouts are real people, cut from three recordings on Wikimedia Commons (kept in `voices/`), re-pitched a little so they don't sound like one man, and mixed under the narrator:

- `shout.wav`: [UncleSigmund, "ahhh"](https://commons.wikimedia.org/wiki/File:UncleSigmund_-_ahhh_(cc0)_(freesound).mp3), from Freesound, CC0
- `grunts.wav`: [Male pain grunts](https://commons.wikimedia.org/wiki/File:Male_pain_grunts.ogg), by stilgar, public domain
- `hups.wav`: [Male grunts jumps](https://commons.wikimedia.org/wiki/File:Male_grunts_jumps.ogg), by stilgar, public domain

Under them run the synthetic cries of the first version, which stand for the rabbits.

The score is original, in D. Napoleon has a hunting call built only from notes a valveless horn can play; the rabbits have a hopping figure on plucked strings. The call keeps being interrupted, and in the last chase the orchestra plays the rabbits' tune. Mastered to −14 LUFS.

## Rebuild

```
npm install
bash build.sh          # joins nm/*.js into scene.js and checks it
npm run frames         # 1962 frames, about 26 minutes on 4 cores
npm run events && npm run mix
npm run video
```

Checks: `npm run clipcheck`, `npm run zcheck`, `npm run popcheck`, `npm run planecheck`, `node rabchk.js 0 65 0.3` (rabbits overlapping each other or a leg), `node rabpop.js 0 65` (rabbits that appear, vanish or jump while they can be seen), and after rendering `python3 flick.py`, `python3 flick2.py`, `python3 jump.py`, `python3 qa.py`.

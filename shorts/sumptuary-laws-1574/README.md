# Sumptuary laws: when your outfit was illegal (London, 1574)

A 38-second vertical (1080×1920) low-poly 3D documentary Short, built around the supplied narration (34.8 s of voice, then the end card). It keeps the regular SunshineStudios look: blocky figures with squared heads and painted faces, cream serif titles and a warm vintage grade.

The narration:

> Imagine being told you couldn't wear certain clothes because you weren't rich enough. Hundreds of years ago, governments across Europe introduced something called sumptuary laws. These rules controlled what people could wear based on their social class. In some places, ordinary people couldn't wear expensive fabrics, certain colors, or luxurious decorations reserved for the wealthy. The goal was to keep social classes separate and stop people from dressing above their position. Breaking these rules could even lead to fines. Basically, your outfit could actually get you into trouble.

**The narrator** is the curly-haired guy, dressed as a London tradesman of the 1570s: a leather jerkin over a blue wool doublet, brown trunk hose, a small ruff and a flat cap in his hand. He wears the same outfit in both of his scenes.

**Only the narrator lip-syncs.** Everyone else keeps their mouth closed. **No bun guy in this one.**

## Shots

| Time (s) | Shot |
|---|---|
| 0–2.7 | Through your own eyes: purple silk sleeves in a London market, and a constable who walks straight up to you. Title. |
| 2.7–4.7 | Three pennies in your palm while an earl and his lady go by and the constable bows to them. |
| 4.7–6.4 | **The narrator** in the lane. |
| 6.4–8.3 | A map: France 1294, Florence 1281, England 1363, Scotland 1429. |
| 8.3–10.6 | A crier reads the proclamation by Cheapside Cross. (chip: what "sumptuary" means) |
| 10.6–14.8 | Up the stairs, one rank at a time: labourer, gentleman, earl, Queen Elizabeth I. |
| 14.8–18.7 | A draper pulls the velvet away from a maid. |
| 18.7–19.6 | Royal purple comes up out of the dye vat. |
| 19.6–22.9 | Florence, 1384: an official counts the buttons on a gown. |
| 22.9–25.2 | A procession, with everyone else held back behind the halberds. |
| 25.2–28.4 | An apprentice admires himself in his master's velvet. The master comes home. |
| 28.4–31.3 | The magistrate, and ten pounds counted out coin by coin. |
| 31.3–34.7 | **The narrator** in the market while Richard Walweyn is marched off in his enormous trunk hose (1565). |
| 34.7–38 | The whole street, dressed however it likes. End card. |

## Facts used

- Laws tying dress to station appear in Europe from the later 13th century: Florence first in 1281, France in 1279 and 1294, England in 1363, Scotland in 1429.
- England's act of 1483 kept damask and satin for people of rank, or with an income of £40 a year.
- Elizabeth I's proclamation of 15 June 1574 kept purple silk and cloth of gold tissue for the royal family. It cited penalties of £10 for each day of wear and three months in prison.
- In Florence in 1384, officials stopped and inspected women in the street. Rules there had limited buttons since 1356.
- Richard Walweyn, a servant, was arrested in London in January 1565 for "a very monsterous and outraygeous greate payre of hose".
- England repealed its laws of apparel in 1604.
- "Sumptuary" comes from the Latin word for expense.

Notes on the narration and the story:
- **"The goal was to keep social classes separate."** True, but only part of it. The laws were also meant to curb spending on luxuries and imports.
- **They were weakly enforced.** Breaking the rules was common and prosecutions were rare. The end card says so.
- **The £10 a day and prison** was the maximum in the English law, not a typical outcome.

What is dramatised:
- The hook, the maid and the draper, the apprentice in his master's velvet and the scene before the magistrate are typical situations, not recorded events.
- Walweyn's face, the earl and the officials are stand-ins. Elizabeth I is a respectful blocky likeness.
- The rank staircase is a visual idea, not a real room. The colours, crowds and streets are simplified; Cheapside Cross and the timber houses are based on the period, not on a survey.

## Sources

[Wikipedia: Sumptuary law](https://en.wikipedia.org/wiki/Sumptuary_law) was read directly. The rest were used through search extracts:
[Shakespeare's Globe](https://www.shakespearesglobe.com/discover/blogs-and-features/2019/04/16/elizabethan-sumptuary-laws-fashion-policing-in-shakespeares-england/),
[Folger Shakespeare Library](https://www.folger.edu/blogs/shakespeare-and-beyond/sumptuary-laws-rules-dressing-shakespeare-england/),
[Elizabethan Sumptuary Statutes](https://elizabethan.org/sumptuary/),
[Hooper, *The Tudor Sumptuary Laws*](https://zenodo.org/records/1431734/files/article.pdf),
[Medievalists.net on Florence](https://www.medievalists.net/2021/05/sumptuary-laws-in-medieval-florence/),
[Inquiries Journal on Florence and Venice](https://www.inquiriesjournal.com/articles/777/3/womens-fashion-and-the-renaissance-considering-fashion-womens-expression-and-sumptuary-law-in-florence-and-venice).
The 1604 repeal is supported by the Folger page and by the [House of Commons Journal, 23 June 1604](https://www.british-history.ac.uk/commons-jrnl/vol1/23-june-1604-2nd-scribe). One other source gives 1603.

## Sound

Everything except the voice is synthesized in `body_main.py`: no samples and no existing music. One galliard tune, written for this Short and scored for lute, recorder, viols, cornett, sackbut, curtal and tabor, is cut off when the constable stops, climbs with the ranks on the stairs, tiptoes round the shop and comes home in the major at the end. The coins, buttons, pins, footsteps, dye vat, door and drum roll are timed to the picture. Mastered to −14 LUFS.

## Rebuild

```
npm install
bash build.sh                 # scene.js from nm/
node ev.js && npm run mix     # needs python3 with numpy and scipy, and ffmpeg
npm run frames                # 1140 frames
python3 qa.py                 # jumps that are not shot changes
npm run video
```
`npm run clipcheck`, `npm run zcheck` and `node smooth.js` look for overlapping objects, flickering surfaces and jerky motion.

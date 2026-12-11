# Character reference: the guy with the bun

Low-poly 3D reference pictures in the same wooden-mannequin style as the two-character avatar (big round eyes, open grin, visible joints, black tee).

| File | What it is |
|---|---|
| `hero.png` | 2048×2048 waving portrait on a sunny hills background, like the avatar |
| `reference-sheet.png` | Close-up, front / 3/4 / side / back views and the colour palette |
| `head-closeup.png` | 1200×1200 head and shoulders |
| `turnaround.png` | The four full-body views on their own |

**Look:** dark brown hair in a top-knot bun with a short fringe, thick dark eyebrows, thin mustache, small soul patch, two silver chains (one chunky, one fine), black tee, blue jeans, white sneakers.

## Make it again

```bash
npm install
npm run hero
npm run head
npm run turnaround
npm run sheet      # needs head-closeup.png and turnaround.png
```

The character is built in `char.js` (`makeGuy`). `engine.js` holds the mannequin body and the hair styles; this one uses `hair: 'crop'` with `bun: true`.

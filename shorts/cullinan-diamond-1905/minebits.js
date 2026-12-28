import { ico } from './engine.js';
import { scatter } from './kit.js';
import { W1, grass, rocks } from './land.js';
export { grass, rocks };
// rocks at exact places: [x, y, z, sx, sy, sz, turn, colour]
export const scatterRocks = (G, L) => { const g = ico(1, 0); return scatter(g, W1(), L, G); };

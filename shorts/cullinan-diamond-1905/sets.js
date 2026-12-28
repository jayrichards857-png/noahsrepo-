// All the sets, built once and switched on and off per shot.
import { THREE, makeTextures } from './kit.js';
import { landTextures } from './land.js';
import { buildMine } from './mine.js';
import { buildPost } from './post.js';
import { buildNight } from './night.js';
import { buildPort } from './port.js';
import { buildRoyal } from './royal.js';
export const S = {};
export const SETS = ['post', 'sort', 'dealer', 'pit', 'office', 'bank', 'chart', 'street', 'meet', 'capeM', 'dock', 'sea', 'LIN', 'cabin', 'chamber', 'sand', 'shop', 'jewel'];
export async function buildSets(scene) { S.root = new THREE.Group(); scene.add(S.root); makeTextures(); landTextures(); buildMine(S); buildPost(S); buildNight(S, await (await fetch('world.json')).json()); buildPort(S); buildRoyal(S); for (const k of SETS) S[k].visible = false; }

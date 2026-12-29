// All the sets, built once and switched on and off per shot.
import { THREE, makeTextures } from './kit.js';
import { landTextures } from './land.js';
import { buildStreets, buildBlock, shops5 } from './okc.js';
import { buildRooms } from './rooms35.js';
export const S = {};
export const SETS = ['street', 'k55', 'k85', 'know', 'block', 'show', 'office', 'work', 'map'];
export async function buildSets(scene) { S.root = new THREE.Group(); scene.add(S.root); makeTextures(); landTextures(); S.shops5 = shops5; buildStreets(S); buildBlock(S); buildRooms(S); for (const k of SETS) S[k].visible = false; }

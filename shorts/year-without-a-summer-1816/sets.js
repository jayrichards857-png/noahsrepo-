// All the sets, built once and switched on and off per shot.
import { THREE, makeTextures } from './kit.js';
import { bitTextures } from './bits.js';
import { landTextures } from './land.js';
import { buildSwabia } from './swabia.js';
import { buildYankee } from './yankee.js';
import { buildTambora } from './tambora.js';
import { buildSky } from './skyhigh.js';
export const S = {};
export const SETS = ['swab', 'bread', 'grain', 'common', 'farm', 'corn', 'dead', 'road', 'kitchen', 'bay', 'sea', 'cald', 'map', 'hill', 'strat', 'haze', 'earth'];
export async function buildSets(scene) { S.root = new THREE.Group(); scene.add(S.root); makeTextures(); bitTextures(); landTextures(); const land = await (await fetch('land.json')).json(); buildSwabia(S); buildYankee(S); buildTambora(S); buildSky(S, land); for (const k of SETS) S[k].visible = false; }

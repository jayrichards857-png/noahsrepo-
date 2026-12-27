// All the sets, built once and switched on and off per shot.
import { THREE, makeTextures } from './kit.js';
import { landTextures } from './land.js';
import { buildDayton } from './dayton.js';
import { buildDunes } from './dunes.js';
import { buildTravel } from './travel.js';
export const S = {};
export const SETS = ['street', 'shop', 'study', 'tunnel', 'dunes', 'memorial', 'liner', 'globe', 'usmap', 'skies', 'apron'];
export async function buildSets(scene) { S.root = new THREE.Group(); scene.add(S.root); makeTextures(); landTextures(); buildDayton(S); buildDunes(S); await buildTravel(S); for (const k of SETS) S[k].visible = false; }

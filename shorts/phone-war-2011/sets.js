// All the sets, built once and switched on and off per shot.
import { THREE, makeTextures } from './kit.js';
import { buildWar } from './war.js';
import { addDetail } from './detail.js';
export const S = { slots: {} };
export const SETS = ['city', 'court', 'board', 'map', 'hall', 'arch', 'scotus', 'bench', 'delib', 'desk'];
export async function buildSets(scene) { const land = await (await fetch('land.json')).json(); S.root = new THREE.Group(); scene.add(S.root); makeTextures(); buildWar(S, land); addDetail(S); for (const k of SETS) S[k].visible = false; }

// All the sets, built once and switched on and off per shot.
import { THREE, makeTextures } from './kit.js';
import { buildRome } from './rome.js';
export const S = { slots: {} };
export const SETS = ['nave', 'tomb', 'rome', 'cell', 'map'];
export function buildSets(scene) { S.root = new THREE.Group(); scene.add(S.root); makeTextures(); buildRome(S); for (const k of SETS) S[k].visible = false; }

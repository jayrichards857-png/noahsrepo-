// All the sets, built once and switched on and off per shot.
import { THREE, makeTextures } from './kit.js';
import { buildLot } from './lot.js';
export const S = { slots: {}, obst: {} };
export const SETS = ['studio', 'press', 'street', 'board', 'desk', 'court', 'cths', 'bench', 'hall'];
export async function buildSets(scene) { S.root = new THREE.Group(); scene.add(S.root); makeTextures(); buildLot(S); for (const k of SETS) S[k].visible = false; }

// All the sets, built once and switched on and off per shot.
import { THREE, makeTextures } from './kit.js';
import { landTextures } from './land.js';
import { buildPlain } from './plain.js';
import { buildRooms } from './rooms.js';
import { buildLake } from './lake.js';
export const S = {};
export const SETS = ['plain', 'office', 'kitchen', 'lake', 'ravine'];
export async function buildSets(scene) { S.root = new THREE.Group(); scene.add(S.root); makeTextures(); landTextures(); buildPlain(S); buildRooms(S); buildLake(S); for (const k of SETS) S[k].visible = false; }

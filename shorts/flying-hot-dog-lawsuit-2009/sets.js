// All the sets, built once and switched on and off per shot.
import { THREE, makeTextures } from './kit.js';
import { landTextures } from './land.js';
import { bitTextures } from './bits.js';
import { buildPark } from './park.js';
import { buildRooms } from './rooms.js';
import { buildTown } from './town.js';
export const S = {};
export const SETS = ['park', 'clinic', 'kc', 'msc', 'bench', 'jury', 'lib', 'vroom'];
export async function buildSets(scene) { S.root = new THREE.Group(); scene.add(S.root); makeTextures(); landTextures(); bitTextures(); buildPark(S); buildRooms(S); buildTown(S); for (const k of SETS) S[k].visible = false; }

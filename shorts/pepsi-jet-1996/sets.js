// All the sets, built once and switched on and off per shot.
import { THREE, makeTextures } from './kit.js';
import { landTextures } from './land.js';
import { bitTextures } from './bits.js';
import { buildHood, buildSchool, buildSteps } from './out90.js';
import { buildRooms } from './in90.js';
export const S = {};
export const SETS = ['hood', 'school', 'steps', 'store', 'living', 'den', 'lodge', 'office', 'clerk', 'court', 'appeal'];
export async function buildSets(scene) { S.root = new THREE.Group(); scene.add(S.root); makeTextures(); landTextures(); bitTextures(); buildHood(S); buildSchool(S); buildSteps(S); buildRooms(S); for (const k of SETS) S[k].visible = false; }

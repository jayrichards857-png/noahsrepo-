// All the sets, built once and switched on and off per shot.
import { THREE, makeTextures } from './kit.js';
import { landTextures } from './land.js';
import { buildReef } from './reef.js';
import { buildRooms } from './rooms.js';
import { buildTonga } from './tonga.js';
export const S = {};
export const SETS = ['reef', 'under', 'air', 'office', 'hall', 'map', 'desk', 'palace', 'sea', 'beach'];
export async function buildSets(scene) { S.root = new THREE.Group(); scene.add(S.root); makeTextures(); landTextures(); buildReef(S); buildRooms(S, await (await fetch('world.json')).json()); buildTonga(S); for (const k of SETS) S[k].visible = false; }

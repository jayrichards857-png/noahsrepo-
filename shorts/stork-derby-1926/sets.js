// All the sets, built once and switched on and off per shot.
import { THREE, makeTextures } from './kit.js';
import { landTextures } from './land.js';
import { buildToronto } from './toronto.js';
import { buildRooms } from './rooms26.js';
export const S = {};
export const SETS = ['bay', 'home', 'yard', 'park', 'office', 'vault', 'reg', 'kitchen', 'press', 'news', 'court'];
export async function buildSets(scene) { S.root = new THREE.Group(); scene.add(S.root); makeTextures(); landTextures(); buildToronto(S); buildRooms(S); for (const k of SETS) S[k].visible = false; }

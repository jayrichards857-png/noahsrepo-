// All the sets, built once and switched on and off per shot.
import { THREE, makeTextures } from './kit.js';
import { landTextures } from './land.js';
import { buildPacific } from './pacific.js';
import { buildJapan } from './japan.js';
import { buildRooms } from './rooms.js';
export const S = {};
export const SETS = ['deck', 'isle', 'bikini', 'chain', 'reef', 'village', 'crater', 'shore', 'boat', 'port', 'tokyo', 'market', 'chart', 'class'];
export async function buildSets(scene) { S.root = new THREE.Group(); scene.add(S.root); makeTextures(); landTextures(); buildPacific(S); buildJapan(S); buildRooms(S, await (await fetch('world.json')).json()); for (const k of SETS) S[k].visible = false; }

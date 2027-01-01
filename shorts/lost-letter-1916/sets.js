// All the sets, built once and switched on and off per shot. ?sets=a,b builds only those (for quick stills).
import { THREE, makeTextures } from './kit.js';
import { landTextures } from './land.js';
import { buildBath } from './bath.js';
import { ROOMS } from './rooms.js';
import { MODERN } from './modern.js';
export const S = {};
const only = (new URLSearchParams(location.search).get('sets') || '').split(',').filter(Boolean);
const BUILD = { bath: buildBath, ...ROOMS, ...MODERN };
export const SETS = Object.keys(BUILD).filter(k => !only.length || only.includes(k));
export async function buildSets(scene) { S.root = new THREE.Group(); scene.add(S.root); makeTextures(); landTextures(); for (const k of SETS) { BUILD[k](S); S[k].visible = false; } }

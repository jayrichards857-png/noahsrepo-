// All the sets, built once and switched on and off per shot. ?sets=a,b builds only those (for quick stills).
import { THREE, makeTextures } from './kit.js';
import { landTextures } from './land.js';
import { IN95 } from './inside.js';
import { buildYard, buildRoad, buildStreet } from './outside.js';
export const S = {};
const only = (new URLSearchParams(location.search).get('sets') || '').split(',').filter(Boolean);
const BUILD = { ...IN95, yard: buildYard, road: buildRoad, street: buildStreet };
export const SETS = Object.keys(BUILD).filter(k => !only.length || only.includes(k));
export async function buildSets(scene) { S.root = new THREE.Group(); scene.add(S.root); makeTextures(); landTextures(); for (const k of SETS) { BUILD[k](S); S[k].visible = false; } }

// All the sets, built once and switched on and off per shot.
import { THREE, makeTextures } from './kit.js';
import { buildCity } from './city.js';
export const S = { slots: {}, obst: {} };
export const SETS = ['cellar', 'village', 'tunnel', 'kitchen', 'store', 'well', 'church', 'hall', 'gate', 'map', 'slice'];
export async function buildSets(scene) { S.root = new THREE.Group(); scene.add(S.root); makeTextures(); buildCity(S, await (await fetch('land.json')).json()); for (const k of SETS) S[k].visible = false; }

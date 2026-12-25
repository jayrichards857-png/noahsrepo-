// All the sets, built once and switched on and off per shot.
import { THREE, makeTextures } from './kit.js';
import { bitTextures } from './bits.js';
import { townTextures, buildTown } from './town.js';
import { buildLand } from './land.js';
export const S = { slots: {}, obst: {} };
const FN = { town: 'town', farm: 'farm', land: 'land', valley: 'valley', net: 'net', depot: 'depot', mapna: 'mapna', zoo: 'zoo' };
export const SETS = Object.keys(FN);
export async function buildSets(scene) { S.root = new THREE.Group(); scene.add(S.root); makeTextures(); bitTextures(); townTextures(); buildTown(S); buildLand(S, await (await fetch('land.json')).json()); for (const k of SETS) S[k].visible = false; }

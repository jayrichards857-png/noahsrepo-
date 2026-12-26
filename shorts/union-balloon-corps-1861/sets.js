// All the sets, built once and switched on and off per shot.
import { THREE, makeTextures } from './kit.js';
import { bitTextures } from './bits.js';
import { landTextures } from './land.js';
import { buildLand } from './camp.js';
import { mall, office, dio, river, vmap } from './wash.js';
export const S = {};
export const SETS = ['land', 'mall', 'office', 'dio', 'riv', 'vmap'];
export async function buildSets(scene) { S.root = new THREE.Group(); scene.add(S.root); makeTextures(); bitTextures(); landTextures(); const only = new URLSearchParams(location.search).get('sets'); const T = { land: buildLand, mall, office, dio, riv: river, vmap }; for (const k of SETS) { const t0 = performance.now(); T[k](S); void only; if (window.TIMES) console.warn(k, (performance.now() - t0).toFixed(0)); } for (const k of SETS) S[k].visible = false; }

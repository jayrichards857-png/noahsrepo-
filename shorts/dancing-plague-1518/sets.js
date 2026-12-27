// All the sets, built once and switched on and off per shot.
import { THREE, makeTextures } from './kit.js';
import { landTextures } from './land.js';
import { strassTextures } from './strass.js';
import { square, lane, quay, city, vmap } from './town.js';
import { council, guild, home, chapel, shrine, archive, desk } from './rooms.js';
export const S = {};
export const SETS = ['square', 'lane', 'quay', 'city', 'vmap', 'council', 'guild', 'home', 'chapel', 'shrine', 'archive', 'desk'];
export async function buildSets(scene) { S.root = new THREE.Group(); scene.add(S.root); makeTextures(); landTextures(); strassTextures(); const data = await (await fetch('map.json')).json(); const T = { square, lane, quay, city, vmap: s => vmap(s, data), council, guild, home, chapel, shrine, archive, desk }; for (const k of SETS) { const t0 = performance.now(); T[k](S); if (window.TIMES) console.warn(k, (performance.now() - t0).toFixed(0)); } for (const k of SETS) S[k].visible = false; }

// All the sets, built once and switched on and off per shot.
import { THREE, makeTextures } from './kit.js';
import { buildLanes } from './lanes.js';
import { buildRooms } from './rooms.js';
export const S = { slots: {}, wins: [] };
export const SETS = ['lond', 'cheap', 'drap', 'dye', 'flor', 'rank', 'cham', 'court', 'map'];
export function buildSets(scene, mapData) { S.root = new THREE.Group(); scene.add(S.root); makeTextures(); buildLanes(S); buildRooms(S, mapData); S.root.traverse(o => { if (o.isMesh) (Array.isArray(o.material) ? o.material : [o.material]).forEach(m => { if (m.userData && m.userData.win && !S.wins.includes(m)) S.wins.push(m); }); }); S.winLit = k => S.wins.forEach(m => { m.emissiveIntensity = k; m.color.setScalar(1 - 0.75 * Math.min(1, k)); }); for (const k of SETS) S[k].visible = false; }

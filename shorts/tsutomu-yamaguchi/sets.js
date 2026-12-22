// All the sets, built once and switched on and off per shot.
import { THREE, makeTextures } from './kit.js';
import { buildHiroshima, buildRuins, buildNagasaki, buildRiver } from './cities.js';
import { buildOffice, buildHome, buildStudy, buildHall, buildCivic, buildSlip, buildRail } from './rooms.js';
export const S = { slots: {} };
export const SETS = ['hiro', 'ruin', 'naga', 'river', 'office', 'home', 'study', 'hall', 'civic', 'slip', 'rail'];
export function buildSets(scene) { S.root = new THREE.Group(); scene.add(S.root); makeTextures(); buildHiroshima(S); buildRuins(S); buildNagasaki(S); buildRiver(S); buildOffice(S); buildHome(S); buildStudy(S); buildHall(S); buildCivic(S); buildSlip(S); buildRail(S); for (const k of SETS) S[k].visible = false; }

// All the sets, built once and switched on and off per shot. ?sets=a,b builds only those (for quick stills).
import { THREE, makeTextures } from './kit.js';
import { landTextures } from './land.js';
import { buildFR, buildVG } from './field.js';
import { buildNG, buildBV, buildVL, buildTR, buildCP } from './field2.js';
import { buildBY, buildRT, buildMR, buildTN, buildAR, buildDK, buildLV, buildEU } from './quarters.js';
export const S = {};
const only = (new URLSearchParams(location.search).get('sets') || '').split(',').filter(Boolean);
let EUD = {};
const BUILD = { fr: buildFR, vg: buildVG, ng: buildNG, bv: buildBV, vl: buildVL, tr: buildTR, cp: buildCP, by: buildBY, rt: buildRT, mr: buildMR, tn: buildTN, ar: buildAR, dk: buildDK, lv: buildLV, eu: s => buildEU(s, EUD) };
export const SETS = Object.keys(BUILD).filter(k => !only.length || only.includes(k));
export async function buildSets(scene) { S.root = new THREE.Group(); scene.add(S.root); makeTextures(); landTextures(); EUD = await (await fetch('eu.json')).json(); for (const k of SETS) { BUILD[k](S); S[k].visible = false; } }

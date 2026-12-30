// All the sets, built once and switched on and off per shot. ?sets=a,b builds only those (for quick stills).
import { THREE, makeTextures } from './kit.js';
import { landTextures } from './land.js';
import { ringWorld, loco90, mailcar, coach, crane, onArc, RR } from './rail.js';
import { G3 } from './g6.js';
import { buildAlbany, buildPO } from './albany.js';
import { buildStation, buildDepot } from './station.js';
import { buildCarI } from './inside.js';
import { buildTacoma, buildVic, buildSea, buildJapanQ, buildChina, buildSing, buildEgypt, buildCustoms, buildGlobe } from './ports.js';
import { buildOffice, buildMuseum } from './rooms27.js';
export const S = {};
const only = (new URLSearchParams(location.search).get('sets') || '').split(',').filter(Boolean);
const ring = k => S => { const g = S[k] = G3(); S.root.add(g); const w = S[k + 'W'] = ringWorld({ seed: k === 'farm' ? 3 : 8, kind: k }); w.position.set(RR, 0, 0); g.add(w); };
let WORLD = [];
const BUILD = { farm: ring('farm'), west: ring('west'), alb: buildAlbany, pof: buildPO, stn: buildStation, dep: buildDepot, carI: buildCarI, tac: buildTacoma, vic: buildVic, sea: buildSea, jpn: buildJapanQ, chn: buildChina, sgp: buildSing, egy: buildEgypt, cus: buildCustoms, glb: s => buildGlobe(s, WORLD), ofc: buildOffice, mus: buildMuseum };
export const SETS = Object.keys(BUILD).filter(k => !only.length || only.includes(k));
// the train on its curve: the engine leads, the mail car comes next to the tender, coaches behind
function trainOn(S) { const T = S.train = G3(); S.root.add(T); S.loco = loco90(); T.add(onArc(S.loco, 18.7)); S.mcar = mailcar(); T.add(onArc(S.mcar, 0)); S.coach = ['EMPIRE STATE', 'HUDSON', 'MOHAWK', 'GENESEE'].map((n, i) => { const c = coach({ name: n, col: ['#6e2f28', '#6e2f28', '#5e3a24', '#6e2f28'][i], seed: i + 2 }); T.add(onArc(c, -18.5 * (i + 1))); return c; }); T.traverse(o => { o.userData.noClip = true; }); }
export async function buildSets(scene) { S.root = new THREE.Group(); scene.add(S.root); makeTextures(); landTextures(); WORLD = await (await fetch('world.json')).json(); for (const k of SETS) { BUILD[k](S); S[k].visible = false; } trainOn(S); S.train.visible = false; void crane; }

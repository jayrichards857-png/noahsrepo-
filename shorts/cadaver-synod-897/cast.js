// The cast. Rome in 897: wool tunics with woven stripes, cloaks pinned at the shoulder, legs wrapped in bands; women in long tunics and veils.
// Clergy: a white alb, a bell-shaped chasuble, tonsured heads. Bishops had no mitres yet and the pope had no triple crown, only a tall white cap.
// The pope alone wears the pallium, a white wool band with dark crosses. Only the narrator lip-syncs.
// No portraits of these popes survive from life, so every face is a stand-in.
import { THREE } from './engine.js';
import { makeBlocky } from './blocky.js';
import { bake } from './kit.js';
const MAN = (seed, skin, hair, hc, tu, hem, legs, o = {}) => ({ seed, skin, hair, hairColor: hc, shirt: tu, sleeves: 'long', tunicq: true, hemc: hem, pants: legs, winin: '#cbb994', shoes: '#3a281c', ...o });
const WOM = (seed, skin, hc, gown, veil, o = {}) => ({ seed, skin, hair: 'bob', hairColor: hc, shirt: gown, sleeves: 'long', gown, wide: 0.48, girdle: '#6a4a30', peplum: gown, palla: veil, pants: gown, shoes: '#3a281c', ...o });
const CLER = (seed, skin, hc, plan, orph, o = {}) => ({ seed, skin, hair: 'tonsure', hairColor: hc, shirt: '#f3ecdc', sleeves: 'long', gown: '#f0e8d6', wide: 0.48, planeta: plan, orph, pants: '#efe7d4', shoes: '#4a2e20', lapq: true, ...o });
const MONK = (seed, skin, hc, c, o = {}) => ({ seed, skin, hair: 'tonsure', hairColor: hc, shirt: c, sleeves: 'long', gown: c, wide: 0.48, cowl: c, peplum: c, girdle: '#cbb48a', pants: c, shoes: '#3a281c', dalm: true, ...o });
const GUARD = (seed, skin, hc, o = {}) => MAN(seed, skin, 'short', hc, '#8a2e26', '#d2a84c', '#6a5a44', { mail: '#8b9096', hat: 'spangen', cloak: '#5e1f1c', ...o });
export const LOOKS = {
  nar: { skin: '#f1caa6', hair: 'curly', hairColor: '#7a4526', browColor: '#4a2c18', seed: 11, shirt: '#a4552e', sleeves: 'long', tunicq: true, hemc: '#e2bf6a', clavi: '#5e2a4a', mantle: '#3f5e4a', cloak: '#3f5e4a', pants: '#8a7a5e', winin: '#d8c8a0', shoes: '#4a2e20' },
  steph: CLER(301, '#e9bd98', '#4a3a30', '#8e1f2c', '#dcae48', { beard: '#4a3a30', pall: true, hat: 'phryg', hatColor: '#f8f4ea', bandColor: '#d8a83c', lappets: true, wrinkles: 0.4, cuffs: '#dcae48' }),
  steph2: { ...MAN(301, '#e3b893', 'tonsure', '#4a3a30', '#cfc3a6', '#b8aa8a', '#a89a7c', { beard: '#4a3a30', wrinkles: 0.6, winin: null }) },
  form: CLER(816, '#cdb88e', '#8a7a62', '#b8893a', '#f0dca0', { hair: 'none', skull: true, pall: true, hat: 'phryg', hatColor: '#e8e0cc', bandColor: '#b8903a', shirt: '#ddd2b8', gown: '#d9cdb2', cuffs: '#b8903a' }),
  form2: CLER(816, '#cdb88e', '#8a7a62', null, null, { hair: 'none', skull: true, planeta: null, shirt: '#cfc2a4', gown: '#cbbd9e' }),
  deac: { ...CLER(311, '#f3cda8', '#7a4a26', null, null), planeta: null, clavi: '#9c2a30', dalm: true, eyeScale: 1.12, shirt: '#f6f0e2', gown: '#f4eddd' },
  nota: { ...MONK(312, '#e8bd96', '#2e221a', '#4a5468'), cowl: null, cloak: '#38404e' }, nota2: { ...MONK(313, '#f0c8a2', '#9a6434', '#6a5a3e'), cowl: null, cloak: '#54472e' },
  b0: CLER(321, '#eec4a0', '#cfc7ba', '#2f5a4a', '#d8b45a', { beard: '#cfc7ba', wrinkles: 0.8 }), b1: CLER(322, '#dcae86', '#2a201a', '#3c4f86', '#d8b45a', { beard: '#2a201a' }), b2: CLER(323, '#f1cba6', '#8a5a30', '#8a5426', '#ecd08a'), b3: CLER(324, '#e4b790', '#8a8074', '#6a2a4c', '#d8b45a', { wrinkles: 0.6 }),
  b4: CLER(325, '#d9a77e', '#1e1712', '#a8842e', '#f2e0a4', { beard: '#1e1712' }), b5: CLER(326, '#f3d0ae', '#d8d0c4', '#4a6a72', '#e2c06a', { beard: '#d8d0c4', wrinkles: 0.9 }), b6: CLER(327, '#ecc29c', '#5a3e28', '#9a3a2a', '#ecd08a'), b7: CLER(328, '#e6ba92', '#6a4a30', '#5c6a34', '#e2c878', { beard: '#6a4a30' }),
  m0: MONK(331, '#eac09a', '#5a3e28', '#4a3a2c'), m1: MONK(332, '#f0c8a4', '#8a6236', '#3a3430'), m2: MONK(333, '#dcae86', '#2a201a', '#5a4632', { beard: '#2a201a' }), m3: MONK(334, '#eec6a2', '#b8b0a4', '#433a36', { wrinkles: 0.7, beard: '#b8b0a4' }),
  g0: GUARD(341, '#e4b790', '#3a2a1e', { beard: '#3a2a1e' }), g1: GUARD(342, '#efc8a4', '#8a5a30', { mustache: true }), g2: GUARD(343, '#dba981', '#2a201a', { mustache: true }), g3: GUARD(344, '#eac09a', '#a4743c', { beard: '#a4743c' }),
  dig: MAN(351, '#d9a981', 'shaggy', '#3a2a1e', '#8a7a58', '#6a5a3e', '#6a5e4a', { hairLen: 0.35, sleeves: 'rolled', beard: '#3a2a1e' }), dig2: MAN(352, '#e8bc94', 'short', '#8a5a30', '#6e7a62', '#4e5a46', '#7a6a50', { sleeves: 'rolled' }), dig3: MAN(353, '#c99670', 'short', '#1e1712', '#8a5a3a', '#6a4028', '#5e5444', { sleeves: 'rolled', mustache: true }),
  // Romans
  a0: MAN(401, '#e8bd96', 'short', '#2e221a', '#3e5a7a', '#d8b860', '#7a6a50', { beard: '#2e221a' }), a1: MAN(402, '#f0c8a4', 'shaggy', '#7a5230', '#7a8a4a', '#e0cc8a', '#8a7a5e', { hairLen: 0.4, cloak: '#4e4a32', mantle: '#4e4a32' }), a2: MAN(403, '#d9a77e', 'short', '#1e1712', '#b07a34', '#7a3a24', '#6a5a46'), a3: MAN(404, '#edc39e', 'grey', '#cfc7ba', '#8a4a3a', '#e0c070', '#8a806a', { wrinkles: 0.8, beard: '#cfc7ba', cloak: '#8a5a48', mantle: '#8a5a48' }),
  a4: MAN(405, '#e2b48c', 'side', '#5a3e26', '#c9b88e', '#8a3a30', '#6e604a'), a5: MAN(406, '#f2ccaa', 'short', '#a8743c', '#5a4a6a', '#d8b860', '#8a7c64', { cloak: '#3e3450', mantle: '#3e3450' }), a6: MAN(407, '#dcae86', 'bald', '#6a5a4a', '#6a7f82', '#c8b47a', '#7a6c56', { beard: '#6a5a4a' }), a7: MAN(408, '#eec49e', 'shaggy', '#3a2a1e', '#a8483a', '#e8d08a', '#6e6250', { hairLen: 0.5, mustache: true }), a8: MAN(409, '#e6ba92', 'short', '#4a3424', '#7a6248', '#c8a860', '#5e5444', { apron: '#c8b890', sleeves: 'rolled' }),
  w0: WOM(421, '#f3d0b0', '#6a4228', '#9a4a3a', '#efe4cc'), w1: WOM(422, '#e8bc96', '#2a1e18', '#4a6a86', '#d8c49a'), w2: WOM(423, '#f5d6b8', '#a4683a', '#c49a4e', '#f2ead8'), w3: WOM(424, '#dcae88', '#1e1712', '#5e7a56', '#c8a878'), w4: WOM(425, '#f0cba8', '#cfc8bc', '#6a5a5e', '#e2d8c4', { wrinkles: 0.8 }), w5: WOM(426, '#ecc4a0', '#5a3a24', '#8a4a6a', '#e8d4b4'), w6: WOM(427, '#f2ccaa', '#8a5a30', '#3e6a66', '#e6c8a0'),
  c0: MAN(441, '#f5d4b4', 'short', '#8a5a34', '#c08a3e', '#7a3a24', '#c8b48e', { eyeScale: 1.12, winin: null }), c1: { ...WOM(442, '#f3d0b0', '#6a4228', '#6a8a92', '#f0e6d0'), eyeScale: 1.12, palla: null }, c2: MAN(443, '#e8bc94', 'shaggy', '#2e221a', '#7a8a5a', '#e0cc8a', '#b8a684', { hairLen: 0.4, eyeScale: 1.12, winin: null }),
};
export const make = key => makeBlocky(LOOKS[key]);
// a background figure: posed once and merged by material, so a full crowd stays light; clones share geometry
const cache = {};
export function fig(key, pose = null, id = 0) { const k = key + '|' + id; if (!cache[k]) { const P = make(key); if (pose) pose(P); P.root.position.set(0, 0, 0); P.root.rotation.set(0, 0, 0); P.root.updateMatrixWorld(true); P.root.traverse(o => { if (o.visible === false) o.userData.dead = true; }); const kill = []; P.root.traverse(o => { if (o.userData.dead) kill.push(o); }); kill.forEach(o => o.parent && o.parent.remove(o)); const g = new THREE.Group(); g.add(P.root); cache[k] = bake(g, true); } const c = cache[k].clone(true); c.name = 'fig'; return c; }

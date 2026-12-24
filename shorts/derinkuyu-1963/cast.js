// The cast. The narrator is dressed as a field explorer of the early 1960s: khaki shirt with rolled sleeves and pockets, red neckerchief,
// satchel on a strap, brown trousers and boots. The homeowner (his name was never recorded) and everybody else are invented faces in plain
// Anatolian village clothes of the day, or in the tunics and veils of the centuries when the city was a refuge. Only the narrator lip-syncs.
import { THREE, mesh, rbox, at, shade } from './engine.js';
import { makeBlocky } from './blocky.js';
import { M, bake } from './kit.js';
const MAN = (seed, skin, hair, hc, tu, hem, legs, o = {}) => ({ seed, skin, hair, hairColor: hc, shirt: tu, sleeves: 'long', tunicq: true, hemc: hem, pants: legs, winin: '#cbb994', shoes: '#3a281c', ...o });
const WOM = (seed, skin, hc, gown, veil, o = {}) => ({ seed, skin, hair: 'bob', hairColor: hc, shirt: gown, sleeves: 'long', gown, wide: 0.48, girdle: '#6a4a30', peplum: gown, palla: veil, pants: gown, shoes: '#3a281c', ...o });
const RAID = (seed, skin, hc, tu, o = {}) => MAN(seed, skin, 'short', hc, tu, '#a8843e', '#5a4c3e', { mail: '#868b90', hat: 'spangen', ...o });
const VM = (seed, skin, hair, hc, shirt, vest, pants, o = {}) => ({ seed, skin, hair, hairColor: hc, shirt, vest, sleeves: 'long', pants, shoes: '#2e2018', ...o });
const VW = (seed, skin, hc, gown, scarf, apron, o = {}) => ({ seed, skin, hair: 'bob', hairColor: hc, shirt: gown, sleeves: 'long', gown, wide: 0.45, lapron: apron, girdle: shade(gown, -0.12), scarf, pants: gown, shoes: '#2e2018', ...o });
export const LOOKS = {
  nar: { skin: '#f1caa6', hair: 'curly', hairColor: '#6b4124', browColor: '#4a2c18', seed: 11, shirt: '#b89a66', sleeves: 'rolled', pockets: '#b89a66', muffler: '#a8362c', satchel: '#6a4226', pants: '#5a4632', shoes: '#4a2e1c', explorer: true },
  man: VM(801, '#dca882', 'short', '#2a1d16', '#e6dcc4', '#5a4632', '#4a4238', { mustache: true, hat: 'flatcap', hatColor: '#6a5a48', sleeves: 'rolled', wrinkles: 0.3 }),
  // the village, 1963
  v0: VM(811, '#d9a47c', 'grey', '#b8b0a4', '#d8ccb0', '#4a4a52', '#3f3a34', { mustache: true, hat: 'flatcap', hatColor: '#4a4a52', wrinkles: 0.9 }), v1: VM(812, '#e2b08a', 'short', '#33241a', '#a8b4b8', '#6a4a34', '#4e463c', { hat: 'flatcap', hatColor: '#7a6448' }), v2: VM(813, '#cf9a72', 'side', '#1e1612', '#efe6d2', '#3a3f4a', '#5a5046', { mustache: true }), v3: VM(814, '#e6b892', 'short', '#4a3424', '#8a9a7a', null, '#4a4a42', { hat: 'flatcap', hatColor: '#5a5a4a', jacket: '#6e6250' }),
  w0: VW(821, '#e4b48e', '#2a1d16', '#8a3f4a', '#f0e6d0', '#e6d4a8'), w1: VW(822, '#dca882', '#33241a', '#3f6a6a', '#e0b050', '#c4553e'), w2: VW(823, '#ecc09a', '#4a3424', '#6a5a7a', '#c4705a', '#e8dcc0'), w3: VW(824, '#d6a27a', '#8a8074', '#5a5048', '#e8e0d0', '#7a6a58', { wrinkles: 0.9 }),
  k0: { ...VM(831, '#e6b890', 'short', '#2e2018', '#c9582e', null, '#5a5a62'), eyeScale: 1.12, sleeves: 'short' }, k1: { ...VW(832, '#eac09a', '#3a281c', '#d89a3a', '#a8362c', null), eyeScale: 1.12, scarf: null, hair: 'long' }, k2: { ...VM(833, '#dca882', 'shaggy', '#1e1612', '#5a7f8a', null, '#6a5a44'), hairLen: 0.3, eyeScale: 1.12 },
  // people sheltering, about a thousand years earlier
  a0: MAN(841, '#e0b08a', 'short', '#2e221a', '#3e5a7a', '#d8b860', '#7a6a50', { beard: '#2e221a' }), a1: MAN(842, '#e8bc94', 'shaggy', '#5a3e28', '#7a8a4a', '#e0cc8a', '#8a7a5e', { hairLen: 0.4, cloak: '#4e4a32', mantle: '#4e4a32' }), a2: MAN(843, '#d9a77e', 'short', '#1e1712', '#b07a34', '#7a3a24', '#6a5a46'), a3: MAN(844, '#e4b48e', 'grey', '#cfc7ba', '#8a4a3a', '#e0c070', '#8a806a', { wrinkles: 0.8, beard: '#cfc7ba' }), a4: MAN(845, '#dcae86', 'side', '#3a281c', '#c9b88e', '#8a3a30', '#6e604a'), a5: MAN(846, '#cf9c74', 'short', '#1e1712', '#6a7f82', '#c8b47a', '#7a6c56', { beard: '#1e1712' }),
  b0: WOM(851, '#ecc29c', '#6a4228', '#9a4a3a', '#efe4cc'), b1: WOM(852, '#e0ae86', '#2a1e18', '#4a6a86', '#d8c49a'), b2: WOM(853, '#f0cba6', '#8a5a30', '#c49a4e', '#f2ead8'), b3: WOM(854, '#d8a680', '#1e1712', '#5e7a56', '#c8a878'), b4: WOM(855, '#e6ba92', '#cfc8bc', '#6a5a5e', '#e2d8c4', { wrinkles: 0.8 }), b5: WOM(856, '#e2b48c', '#4a3020', '#8a4a6a', '#e8d4b4'),
  c0: MAN(861, '#eec4a0', 'short', '#5a3e28', '#c08a3e', '#7a3a24', '#c8b48e', { eyeScale: 1.12, winin: null }), c1: { ...WOM(862, '#ecc29c', '#4a3020', '#6a8a92', '#f0e6d0'), eyeScale: 1.12, palla: null }, c2: MAN(863, '#dcae86', 'shaggy', '#2e221a', '#7a8a5a', '#e0cc8a', '#b8a684', { hairLen: 0.4, eyeScale: 1.12, winin: null }),
  pri: { seed: 871, skin: '#dcae86', hair: 'long', hairColor: '#8a8074', beard: '#a8a094', shirt: '#efe6d2', sleeves: 'long', gown: '#efe6d2', wide: 0.47, planeta: '#8a2e2a', orph: '#dcae48', pants: '#efe6d2', shoes: '#3a281c', wrinkles: 0.7 },
  // the raiders in the tunnel: generic helmets and mail, no particular people
  r0: RAID(881, '#e0b08a', '#3a2a1e', '#5a3a30', { beard: '#3a2a1e' }), r1: RAID(882, '#d6a27a', '#2a201a', '#4a4a3a', { mustache: true }), r2: RAID(883, '#e6ba92', '#6a4a30', '#3f4a54', { beard: '#6a4a30' }), r3: RAID(884, '#cf9c74', '#1e1712', '#6a4a2e'),
};
export const make = key => { const o = LOOKS[key], P = makeBlocky({ ...o, rich: true }), B = P.body, nb = (w, h, d, r, c, x, y, z, p, ro = 0.85) => at(mesh(rbox(w, h, d, r), M(c, ro), { cast: false }), x, y, z, p);
  if (o.explorer) { for (let i = 0; i < 4; i++) nb(0.022, 0.022, 0.012, 0.005, '#6a4a2c', 0, 0.16 + i * 0.1, 0.158, B, 0.5); for (const s of [-1, 1]) for (const l of P.legs) if (l.s === s) { nb(0.292, 0.09, 0.33, 0.03, '#5a3822', 0, -0.32, 0.012, l.knee, 0.6); nb(0.3, 0.022, 0.338, 0.01, '#3a2416', 0, -0.285, 0.012, l.knee, 0.6); } }
  return P; };
// a background figure: posed once and merged by material, so a full crowd stays light; clones share geometry
const cache = {};
export function fig(key, pose = null, id = 0) { const k = key + '|' + id; if (!cache[k]) { const P = make(key); if (pose) pose(P); P.root.position.set(0, 0, 0); P.root.rotation.set(0, 0, 0); P.root.updateMatrixWorld(true); P.root.traverse(o => { if (o.visible === false) o.userData.dead = true; }); const kill = []; P.root.traverse(o => { if (o.userData.dead) kill.push(o); }); kill.forEach(o => o.parent && o.parent.remove(o)); const g = new THREE.Group(); g.add(P.root); if (P.hold) g.add(P.hold); cache[k] = bake(g, true); } const c = cache[k].clone(true); c.name = 'fig'; return c; }

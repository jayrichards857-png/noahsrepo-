// The cast, 1815 and 1816. The narrator is dressed for a summer that turned to winter: an indigo wool greatcoat with shoulder capes and brass
// buttons, a mustard waistcoat, a linen cravat, a knitted rust-red muffler, buff trousers and boots. He keeps the outfit in every scene.
// Everybody else is an invented face in working clothes of the time and place. Only the narrator lip-syncs.
import { THREE, mesh, rbox, at, shade } from './engine.js';
import { makeBlocky } from './blocky.js';
import { M, bake } from './kit.js';
const W = (seed, skin, hair, hc, shirt, pants, o = {}) => ({ seed, skin, hair, hairColor: hc, shirt, pants, sleeves: 'long', shoes: '#2e2018', ...o });
const L = (seed, skin, hc, gown, o = {}) => ({ seed, skin, hair: 'bob', hairColor: hc, shirt: gown, sleeves: 'long', gown, wide: 0.45, girdle: shade(gown, -0.12), pants: gown, shoes: '#2a1e18', ...o });
const kid = o => ({ ...o, eyeScale: 1.12 });
export const LOOKS = {
  nar: { seed: 11, skin: '#f1caa6', hair: 'curly', hairColor: '#6b4124', browColor: '#4a2c18', shirt: '#33486e', sleeves: 'long', pants: '#b99c6c', boots: '#33241b', shoes: '#33241b', tails: '#33486e', tailLen: 0.42, greatcoat: { c: '#33486e', vest: '#c8973c', cravat: '#f4ecd8', muffler: '#a83c2a' } },
  // the Swabian Jura, 1816
  a0: W(1601, '#e8bc94', 'short', '#4a3222', '#e8dcc2', '#5a4a38', { stock: '#d8ccb4', jacket: '#3a4a5c', hat: 'felt', hatColor: '#2a2622', bandColor: '#4a3a2c', beard: '#4a3222', btn: '#b8b4a8' }),
  a1: L(1602, '#efc6a0', '#6a4228', '#7a3340', { lapron: '#e6dcc6', kerch: '#efe6d2', cap: '#f0e8d6' }),
  a2: W(1603, '#dca882', 'grey', '#c8c0b4', '#d8ccb0', '#4a4238', { stock: '#8a8274', jacket: '#5a3a2e', hat: 'felt', hatColor: '#3a322a', bandColor: '#1e1a16', beard: '#cfc8bc', wrinkles: 0.8, btn: '#c8a050' }),
  a3: L(1604, '#e6b892', '#2e2018', '#3f5a6e', { lapron: '#8a3a34', kerch: '#d8a850', cap: '#33302e' }),
  a4: kid(W(1605, '#f0c8a2', 'shaggy', '#b07a3a', '#e4d8bc', '#6a5238', { hairLen: 0.35, stock: '#e0d4ba', vest: '#8a3a2e' })),
  a5: kid(L(1606, '#f2ccaa', '#8a5a30', '#5f7a4a', { hair: 'long', lapron: '#efe6d2', kerch: '#c8604a' })),
  a6: W(1607, '#ecc29c', 'side', '#3a281c', '#1e1c1e', '#1e1c1e', { stock: '#1a181a', jacket: '#1e1c1e', bands: true }),
  a7: W(1608, '#e6b892', 'bald', '#5a4632', '#f0e8d6', '#8a7a62', { stock: '#e8dec8', apron: '#f4eee0', mustache: true, bakercap: true }),
  a8: L(1609, '#e2b08a', '#b8b0a4', '#4a4a52', { wrinkles: 0.9, lapron: '#6a5a4a', kerch: '#8a8078', cap: '#e8e0d0' }),
  a9: W(1610, '#d8a47c', 'short', '#2a1d16', '#b8a88a', '#5a5444', { stock: '#a89a80', vest: '#6a4a30', braces: '#3a2a1e', mustache: true }),
  // New England, 1816
  n0: W(1621, '#e8bc94', 'short', '#6a4a30', '#e8dcc4', '#8a7a5e', { braces: '#4a3222', hat: 'straw', hatColor: '#dcc07c', bandColor: '#5a3a24' }),
  n1: L(1622, '#f0cba6', '#8a5a30', '#b8653c', { lapron: '#efe6d2', kerch: '#f4ecd8', bonnet: '#e6d8b8', ribbon: '#b8653c' }),
  n2: W(1623, '#e2b08a', 'side', '#2e2018', '#4a5a48', '#6a5c48', { jacket: '#4a5a48', tails: '#4a5a48', tailLen: 0.38, hat: 'tophat', hatColor: '#3a322a', bandColor: '#1c1814', muffler: '#c8a050', mitten: '#a83c2a' }),
  n3: W(1624, '#8a5a3c', 'short', '#17120f', '#d8ccb0', '#5a4a3a', { vest: '#7a3a2e', hat: 'straw', hatColor: '#c8a868', bandColor: '#33506a' }),
  n4: L(1625, '#e6b892', '#2e2018', '#4a6a8a', { lapron: '#e8dec8', kerch: '#d8a850', cap: '#f4ecd8' }),
  n5: W(1626, '#e6b892', 'grey', '#d0c8bc', '#8a8274', '#5a5448', { frockc: '#8f8a78', hat: 'felt', hatColor: '#4a4036', bandColor: '#2a241e', beard: '#d0c8bc', wrinkles: 0.8 }),
  n6: L(1627, '#7e5238', '#1c1512', '#6a5a7a', { lapron: '#e6dcc6', kerch: '#efe6d2', bonnet: '#d8c8a4', ribbon: '#6a5a7a' }),
  n7: W(1628, '#dca882', 'short', '#8a4a26', '#a8543a', '#5e5240', { braces: '#33241a', beard: '#8a4a26', hat: 'felt', hatColor: '#6a5a46', bandColor: '#3a2e24' }),
  n8: L(1629, '#ecc29c', '#c8c0b4', '#5a4a44', { wrinkles: 0.9, lapron: '#c8bca4', kerch: '#6a7a8a', cap: '#f0e8d8' }),
  k0: kid(W(1631, '#efc6a0', 'shaggy', '#8a5a30', '#d8caa8', '#6a5a44', { hairLen: 0.35, braces: '#3a2a1e', hat: 'straw', hatColor: '#dcc07c', bandColor: '#7a3a2e' })),
  k1: kid(L(1632, '#f2ccaa', '#a8703a', '#d8a048', { hair: 'long', lapron: '#f2ead8', kerch: '#7a9ab0' })),
  k2: kid(W(1633, '#8e5e40', 'short', '#1c1512', '#c8b48a', '#4e4a40', { vest: '#4a6a5a' })),
  n9: W(1630, '#e6b892', 'side', '#5a3a26', '#e0d4ba', '#7a6a50', { vest: '#5a4a3a', beard: '#5a3a26' }),
  // the coast of Sumbawa, 1815: checked sarongs, short jackets and headcloths
  s0: W(1641, '#a8744e', 'short', '#17120f', '#7a3a30', '#e0d2b0', { shoes: '#a8744e', headc: '#b8862e', sar: ['#8a3a2e', '#d8a84a'] }),
  s1: L(1642, '#b07a52', '#17120f', '#3f6a6a', { slim: true, hair: 'updo', kerch: '#d8a04a', sarw: ['#7a2f3a', '#d8a84a'] }),
  s2: W(1643, '#9a6844', 'short', '#17120f', '#d8c49a', '#5a4a38', { shoes: '#9a6844', headc: '#7a2f2a', sar: ['#3a4a6a', '#c8b48a'], mustache: true }),
  s3: L(1644, '#a8744e', '#1c1512', '#b8603a', { slim: true, hair: 'updo', kerch: '#e6d4a4', sarw: ['#4a3a5a', '#d8a84a'] }),
  s4: W(1645, '#b8825a', 'grey', '#b8b0a4', '#4a5a4a', '#c8b48a', { shoes: '#b8825a', headc: '#e0c890', sar: ['#6a3a2a', '#c89a4a'], wrinkles: 0.8, beard: '#c0b8ac' }),
  s5: kid(W(1646, '#a8744e', 'short', '#17120f', '#c8a04a', '#8a5a3a', { shoes: '#a8744e', sleeves: 'short', sar: ['#8a5a2e', '#e0c890'] })),
  s6: W(1647, '#94623f', 'short', '#17120f', '#3a5a6a', '#d0c09a', { shoes: '#94623f', headc: '#8a3a30', sar: ['#a8763a', '#5a2f28'] }),
  // the crew of a ship offshore
  c0: W(1651, '#e2b08a', 'short', '#6a4228', '#3f5a7a', '#d8ccb0', { muffler: '#a83c2a', hat: 'sailor', hatColor: '#2a2622', bandColor: '#33506a', beard: '#6a4228' }),
  c1: W(1652, '#8a5a3c', 'short', '#17120f', '#d8ccb0', '#4a5a6a', { muffler: '#c8a050' }),
  c2: W(1653, '#d8a47c', 'side', '#2a1d16', '#2f3f5e', '#e0d6c0', { jacket: '#2f3f5e', tails: '#2f3f5e', tailLen: 0.36, hat: 'tophat', hatColor: '#1e1c1c', bandColor: '#0e0c0c', btn: '#d0a548' }),
};
const cl = { cast: false };
const dress = P => {
  const o = P.o, B = P.body, H = P.head, nb = (w, h, d, r, c, x, y, z, p = B, ro = 0.88) => at(mesh(rbox(w, h, d, r), M(c, ro), cl), x, y, z, p);
  if (o.greatcoat) { const { c, vest, cravat, muffler } = o.greatcoat, hi = shade(c, 0.05), lo = shade(c, -0.055), br = '#d8ac4c';
    // open fronts over a waistcoat and cravat
    nb(0.2, 0.52, 0.014, 0.006, vest, 0, 0.27, 0.152); for (let i = 0; i < 5; i++) nb(0.02, 0.02, 0.012, 0.005, br, 0, 0.1 + i * 0.075, 0.162, B, 0.35); nb(0.012, 0.012, 0.01, 0.004, br, 0.07, 0.2, 0.161, B, 0.35);
    for (const s of [-1, 1]) { nb(0.19, 0.63, 0.03, 0.012, c, 0.19 * s, 0.315, 0.156); nb(0.016, 0.62, 0.008, 0.003, lo, 0.099 * s, 0.315, 0.172); for (let i = 0; i < 4; i++) nb(0.03, 0.03, 0.014, 0.006, br, 0.135 * s, 0.09 + i * 0.105, 0.176, B, 0.35); const l = nb(0.09, 0.2, 0.026, 0.01, hi, 0.118 * s, 0.46, 0.172); l.rotation.z = 0.3 * s; nb(0.12, 0.034, 0.02, 0.008, lo, 0.2 * s, 0.14, 0.176); }
    nb(0.575, 0.06, 0.316, 0.02, lo, 0, 0.03, 0);
    // two shoulder capes on the body, and their continuation on each sleeve
    for (const [y, h, w, d, k] of [[0.5, 0.25, 0.592, 0.345, c], [0.555, 0.145, 0.604, 0.362, hi]]) { nb(w, h, 0.05, 0.02, k, 0, y, -d / 2 + 0.018); for (const s of [-1, 1]) { nb(0.05, h, d, 0.02, k, s * (w / 2 - 0.02), y, 0.004); } nb(w, 0.016, 0.054, 0.006, lo, 0, y - h / 2 + 0.01, -d / 2 + 0.018); }
    for (const a of P.arms) { nb(0.25, 0.25, 0.3, 0.035, c, 0.004 * a.s, -0.07, 0, a.sh); nb(0.262, 0.145, 0.312, 0.035, hi, 0.004 * a.s, -0.015, 0, a.sh); nb(0.253, 0.016, 0.303, 0.006, lo, 0.004 * a.s, -0.186, 0, a.sh); nb(0.236, 0.1, 0.276, 0.025, hi, 0, -0.41, 0, a.sh); nb(0.024, 0.024, 0.012, 0.005, br, 0.121 * a.s, -0.41, 0.05, a.sh, 0.35); }
    // collar, cravat, muffler with a fringe
    nb(0.46, 0.09, 0.05, 0.02, hi, 0, 0.665, -0.155); for (const s of [-1, 1]) { const q = nb(0.05, 0.085, 0.24, 0.02, hi, 0.215 * s, 0.655, -0.03); q.rotation.z = -0.18 * s; }
    nb(0.16, 0.07, 0.03, 0.012, cravat, 0, 0.555, 0.166); for (const s of [-1, 1]) { const q = nb(0.075, 0.055, 0.03, 0.012, cravat, 0.045 * s, 0.528, 0.182); q.rotation.z = 0.5 * s; }
    nb(0.4, 0.095, 0.33, 0.04, muffler, 0, 0.638, 0.02); for (let i = 0; i < 9; i++) nb(0.01, 0.085, 0.006, 0.003, shade(muffler, -0.05), -0.16 + i * 0.04, 0.638, 0.186); { const g = at(new THREE.Group(), -0.105, 0.6, 0.198, B); g.rotation.z = -0.1; nb(0.115, 0.36, 0.034, 0.014, muffler, 0, -0.17, 0, g); for (const y of [-0.24, -0.29]) nb(0.118, 0.018, 0.037, 0.006, '#e8d8b0', 0, y, 0, g); for (let i = 0; i < 5; i++) nb(0.012, 0.05, 0.016, 0.005, muffler, -0.045 + i * 0.0225, -0.37, 0, g); }
    // a dusting of snow on hair and shoulders, switched on outdoors
    const S = P.snow = new THREE.Group(); B.add(S); S.visible = false; for (const [w, h, d, x, y, z] of [[0.2, 0.035, 0.2, 0.17, 0.672, -0.06], [0.17, 0.03, 0.18, -0.19, 0.668, -0.03]]) nb(w, h, d, 0.014, '#f4f7fa', x, y, z, S, 0.95); const HS = P.snowH = new THREE.Group(); H.add(HS); HS.visible = false; for (const a of P.arms) { const q = nb(0.2, 0.03, 0.22, 0.012, '#f4f7fa', 0, 0.066, 0, a.sh, 0.95); a.snow = q; q.visible = false; } }
  if (o.cap) { const c = o.cap; nb(0.545, 0.1, 0.43, 0.04, c, 0, 0.485, -0.045, H); nb(0.545, 0.36, 0.09, 0.04, c, 0, 0.32, -0.235, H); for (const s of [-1, 1]) nb(0.05, 0.36, 0.34, 0.02, c, 0.262 * s, 0.32, -0.08, H); nb(0.56, 0.035, 0.05, 0.015, shade(c, -0.06), 0, 0.47, 0.17, H); }
  if (o.bonnet) { const c = o.bonnet, r = o.ribbon; nb(0.545, 0.08, 0.43, 0.03, c, 0, 0.49, -0.05, H); for (const s of [-1, 1]) nb(0.045, 0.44, 0.42, 0.018, c, s * 0.264, 0.27, -0.05, H); nb(0.545, 0.47, 0.05, 0.02, c, 0, 0.27, -0.268, H); const t = nb(0.62, 0.04, 0.2, 0.015, c, 0, 0.54, 0.24, H); t.rotation.x = -0.28; for (const s of [-1, 1]) { const b = nb(0.04, 0.4, 0.18, 0.015, c, s * 0.3, 0.33, 0.235, H); b.rotation.y = s * 0.3; } nb(0.565, 0.045, 0.05, 0.015, r, 0, 0.51, 0.13, H); for (const s of [-1, 1]) nb(0.014, 0.42, 0.05, 0.005, r, s * 0.292, 0.28, 0.12, H); nb(0.13, 0.05, 0.03, 0.012, r, 0, -0.005, 0.19, H); }
  if (o.mitten) for (const a of P.arms) { nb(0.236, 0.2, 0.276, 0.05, o.mitten, 0, -0.56, 0, a.sh); nb(0.242, 0.03, 0.282, 0.012, '#efe2c0', 0, -0.475, 0, a.sh); }
  if (o.btn) for (const s of [-1, 1]) for (let i = 0; i < 5; i++) nb(0.022, 0.022, 0.012, 0.005, o.btn, 0.115 * s, 0.1 + i * 0.09, 0.172, B, 0.4);
  if (o.bands) { for (const s of [-1, 1]) { const q = nb(0.05, 0.15, 0.012, 0.005, '#f6f2e8', 0.032 * s, 0.53, 0.176); q.rotation.z = 0.12 * s; } }
  if (o.bakercap) { nb(0.5, 0.09, 0.46, 0.035, '#f4eee0', 0, 0.475, 0, H); nb(0.44, 0.09, 0.4, 0.04, '#f8f4e8', 0, 0.54, -0.01, H); }
  if (o.frockc) { const c = o.frockc; nb(0.585, 0.63, 0.33, 0.04, c, 0, 0.315, 0); nb(0.59, 0.3, 0.335, 0.04, c, 0, -0.09, 0); nb(0.34, 0.05, 0.26, 0.02, shade(c, -0.05), 0, 0.64, 0.01); for (const y of [0.52, 0.42]) nb(0.024, 0.024, 0.012, 0.005, '#6a5a44', 0, y, 0.168); for (const x of [-0.18, -0.06, 0.06, 0.18]) nb(0.01, 0.24, 0.008, 0.003, shade(c, -0.06), x, 0.2, 0.166); }
  if (o.headc) { const c = o.headc, h2 = shade(c, 0.09); nb(0.545, 0.1, 0.49, 0.035, c, 0, 0.415, -0.01, H); nb(0.55, 0.025, 0.495, 0.01, h2, 0, 0.4, -0.01, H); nb(0.5, 0.1, 0.44, 0.045, c, 0, 0.495, -0.015, H); const k = nb(0.07, 0.17, 0.04, 0.015, c, 0.17, 0.53, 0.225, H); k.rotation.z = -0.45; nb(0.09, 0.06, 0.05, 0.02, h2, 0.13, 0.43, 0.245, H); }
  if (o.sar) { const [c, k] = o.sar; nb(0.592, 0.36, 0.335, 0.045, c, 0, -0.1, 0); for (const y of [-0.02, -0.12, -0.22]) nb(0.597, 0.018, 0.34, 0.006, k, 0, y, 0); for (const x of [-0.18, -0.06, 0.06, 0.18]) nb(0.016, 0.34, 0.342, 0.006, k, x, -0.1, 0); nb(0.585, 0.06, 0.322, 0.02, k, 0, 0.085, 0); nb(0.11, 0.14, 0.03, 0.012, k, 0.1, 0.02, 0.17); }
  if (o.sarw) { const [c, k] = o.sarw; for (const [y, r0] of [[0.2, 0.34], [0.34, 0.324], [0.48, 0.312]]) { const g = new THREE.CylinderGeometry(r0 - 0.012, r0 + 0.004, 0.06, 18); g.scale(1, 1, 0.905); at(mesh(g, M(y === 0.34 ? c : k, 0.9), cl), 0, y, 0, P.root); } }
  return P;
};
// an ankle joint: the shoe can stay flat on a step while the shin leans
const ankles = P => { P.anks = P.legs.map(l => { const a = at(new THREE.Group(), 0, -0.3, 0, l.knee); for (const m of [...l.knee.children]) if (m !== a && m.isMesh && m.position.y < -0.3) { m.position.y += 0.3; a.add(m); } return a; }); return P; };
// a worried mouth for the narrator: the same shape turned down at the corners
const sadMouth = P => { if (P.o.hair !== 'curly') return P; const G = at(new THREE.Group(), P.open.position.x, P.open.position.y, P.open.position.z, P.open.parent), D = new THREE.Shape(); D.moveTo(-0.054, -0.026); D.quadraticCurveTo(-0.05, 0.03, 0, 0.032); D.quadraticCurveTo(0.05, 0.03, 0.054, -0.026); D.quadraticCurveTo(0, -0.012, -0.054, -0.026); at(mesh(new THREE.ExtrudeGeometry(D, { depth: 0.008, bevelEnabled: false, curveSegments: 8 }), M('#2a1010', 0.7), { cast: false }), 0, 0, 0, G); const T = new THREE.Shape(); T.moveTo(-0.036, 0.016); T.quadraticCurveTo(0, 0.034, 0.036, 0.016); T.lineTo(0.036, 0.009); T.quadraticCurveTo(0, 0.02, -0.036, 0.009); T.closePath(); at(mesh(new THREE.ExtrudeGeometry(T, { depth: 0.004, bevelEnabled: false, curveSegments: 6 }), M('#f6f2ea', 0.5), { cast: false }), 0, 0, 0.0075, G); G.visible = false; P.sad = G; return P; };
export const make = key => { const P = makeBlocky({ ...LOOKS[key], rich: true }); P.o = { ...P.o, ...LOOKS[key] }; return sadMouth(ankles(dress(P))); };
// a background figure: posed once and merged by material, so a full crowd stays light; clones share geometry
const cache = {};
export function fig(key, pose = null, id = 0) { const k = key + '|' + id; if (!cache[k]) { const P = make(key); if (pose) pose(P); P.root.position.set(0, 0, 0); P.root.rotation.set(0, 0, 0); P.root.updateMatrixWorld(true); P.root.traverse(o => { if (o.visible === false) o.userData.dead = true; }); const kill = []; P.root.traverse(o => { if (o.userData.dead) kill.push(o); }); kill.forEach(o => o.parent && o.parent.remove(o)); const g = new THREE.Group(); g.add(P.root); if (P.hold) g.add(P.hold); cache[k] = bake(g, true); } const c = cache[k].clone(true); c.name = 'fig'; return c; }

// The cast. The narrator is dressed for a December morning on the Halifax waterfront in 1917: a navy double-breasted pea coat with the collar
// turned up, a cream fisherman's sweater, a mustard wool scarf, brown tweed trousers and black boots. He keeps the outfit in every scene.
// Everybody else is an invented face in the working clothes of the time and place. Only the narrator lip-syncs.
import { THREE, mesh, rbox, at, shade } from './engine.js';
import { makeBlocky } from './blocky.js';
import { M, bake } from './kit.js';
const W = (seed, skin, hair, hc, shirt, pants, o = {}) => ({ seed, skin, hair, hairColor: hc, shirt, pants, sleeves: 'long', shoes: '#2a201a', ...o });
const L = (seed, skin, hc, gown, o = {}) => ({ seed, skin, hair: 'bun', hairColor: hc, shirt: gown, sleeves: 'long', gown, wide: 0.4, girdle: shade(gown, -0.1), pants: gown, shoes: '#241a16', ...o });
const kid = o => ({ ...o, eyeScale: 1.12 });
export const LOOKS = {
  nar: { seed: 11, skin: '#f1caa6', hair: 'curly', hairColor: '#6b4124', browColor: '#4a2c18', shirt: '#1f2c44', sleeves: 'long', pants: '#6e5238', shoes: '#1e1a18', boots: '#1e1a18', pea: { c: '#1f2c44', knit: '#efe4cc', scarf: '#d49a34' } },
  // Halifax, 1917
  h0: W(1701, '#e2b08a', 'short', '#5a3a26', '#c8b898', '#4a443c', { topc: '#4a4238', hat: 'flatcap', hatColor: '#5a5248', mustache: true, muff: '#8a3a30' }),
  h1: L(1702, '#efc6a0', '#6a4228', '#4a3a5a', { topc: '#4a3a5a', hat: 'lady', hatColor: '#33283e', bandColor: '#c8a050', muff: '#d8ccb4' }),
  h2: W(1703, '#dca882', 'grey', '#c8c0b4', '#efe8d8', '#2e2c2e', { topc: '#2e3238', hat: 'bowler', hatColor: '#1e1c1e', bandColor: '#0e0c0e', mustache: true, tie: '#7a2f2a', wrinkles: 0.7, whiskers: false }),
  h3: W(1704, '#7e5238', 'short', '#17120f', '#b8a88a', '#3e3a36', { topc: '#5a4630', hat: 'flatcap', hatColor: '#3a3a3e', muff: '#c89a4a' }),
  h4: L(1705, '#8a5a3e', '#17120f', '#7a2f34', { topc: '#7a2f34', hat: 'lady', hatColor: '#4a1e24', bandColor: '#e0c890', muff: '#e6dcc4' }),
  h5: kid(W(1706, '#f0c8a2', 'shaggy', '#a8703a', '#d8ccb0', '#5a4a38', { hairLen: 0.4, topc: '#6a5236', hat: 'flatcap', hatColor: '#7a6244', muff: '#3a5a7a', strapb: '#6a3e24' })),
  h6: kid(L(1707, '#f2ccaa', '#8a5a30', '#a83c34', { hair: 'long', topc: '#a83c34', tam: '#33486e', muff: '#efe6d2', strapb: '#5a3620' })),
  h7: kid(W(1708, '#8e5e40', 'short', '#1c1512', '#c8b48a', '#3e4a58', { topc: '#3f5a52', hat: 'flatcap', hatColor: '#4a4238', muff: '#c8604a' })),
  h8: W(1709, '#e8bc94', 'short', '#4a3222', '#8a7a52', '#8a7a52', { tunic: true, belt: '#5a3a22', hat: 'sdcap', hatColor: '#8a7a52', puttees: '#7a6c48', mustache: true }),
  h9: W(1710, '#e6b892', 'short', '#7a4a28', '#26324e', '#26324e', { hat: 'sailor', hatColor: '#26324e', bandColor: '#161c2c', navy: '#26324e' }),
  h10: L(1711, '#e2b08a', '#c8c0b4', '#3e4448', { wrinkles: 0.9, topc: '#3e4448', shawl: '#7a6a5a', kch: '#8a8078' }),
  h11: L(1712, '#ecc29c', '#7a4a2a', '#6a86a0', { lapron: '#efe6d2' }),
  h12: kid(W(1713, '#f2ccaa', 'side', '#c89a54', '#e0d4ba', '#6a4a3a', { braces: '#3a2a1e' })),
  h13: kid(L(1714, '#f0c8a2', '#6a3a20', '#c8a050', { hair: 'long', lapron: '#f2ead8' })),
  h14: W(1715, '#d8a47c', 'side', '#2a1d16', '#e8e0cc', '#4a4a4c', { vest: '#4a4a4c', braces: '#2a2622', tie: '#33506a', mustache: true }),
  h15: W(1716, '#c48c64', 'short', '#17120f', '#a8543a', '#4a4238', { topc: '#3a4a3e', hat: 'felt', hatColor: '#4a3c30', bandColor: '#2a201a' }),
  // the crew of the Mont-Blanc
  f0: W(1721, '#d8a47c', 'short', '#2a1d16', '#e6dcc8', '#33405a', { stripes: '#33405a', pom: true }),
  f1: W(1722, '#e2b08a', 'side', '#3a281c', '#1e2636', '#1e2636', { dbl: '#d0a548', hat: 'peaked', hatColor: '#1e2636', beard: '#3a281c', topc: '#1e2636' }),
  f2: W(1723, '#c08a60', 'bald', '#2a1d16', '#a89a80', '#3a3630', { braces: '#2a2018', muff: '#a83c2a', beard: '#2a1d16' }),
  f3: W(1724, '#e6b892', 'short', '#8a5a30', '#4a6480', '#3a3e46', { pom: true, muff: '#d8ccb0' }),
  // firemen of the engine Patricia
  p0: W(1731, '#e2b08a', 'short', '#4a3222', '#22242c', '#22242c', { dbl: '#d0a548', hat: 'leather', topc: '#22242c', mustache: true }),
  p1: W(1732, '#e8bc94', 'short', '#8a5a30', '#22242c', '#22242c', { dbl: '#d0a548', hat: 'leather', topc: '#22242c' }),
  p2: W(1733, '#d8a47c', 'short', '#2a1d16', '#22242c', '#22242c', { dbl: '#d0a548', hat: 'leather', topc: '#22242c', beard: '#4a3222' }),
  // Boston: doctors, nurses, railwaymen, a governor's clerk
  b0: W(1741, '#e8bc94', 'grey', '#b8b0a4', '#efe8d8', '#3a3a3e', { topc: '#4a4640', hat: 'bowler', hatColor: '#26262a', bandColor: '#101012', mustache: true, tie: '#33506a', armr: true }),
  b1: W(1742, '#e2b08a', 'side', '#3a281c', '#efe8d8', '#2e3038', { topc: '#33384a', hat: 'felt', hatColor: '#5a5450', bandColor: '#2a2624', specs: true, tie: '#7a2f2a', armr: true }),
  b2: { ...L(1743, '#f0cba6', '#8a5a30', '#8fa0b0', {}), nurse: true }, b3: { ...L(1744, '#ecc29c', '#2e2018', '#8fa0b0', {}), nurse: true }, b4: { ...L(1745, '#e6b892', '#b8703a', '#8fa0b0', {}), nurse: true },
  b5: W(1746, '#7e5238', 'short', '#17120f', '#2a3a5a', '#2a3a5a', { dbl: '#d0a548', hat: 'kepi', hatColor: '#a8342c', bandColor: '#7a221c' }),
  b6: W(1747, '#dca882', 'short', '#6a4a30', '#8a6a48', '#4a4640', { vest: '#3a3a3e', hat: 'flatcap', hatColor: '#4a4a4e', braces: '#2a2018', muff: '#4a6a5a' }),
  b7: W(1748, '#e6b892', 'short', '#4a3222', '#22242c', '#22242c', { dbl: '#d0a548', hat: 'kepi', hatColor: '#22242c', bandColor: '#101218', whiskers: false, mustache: true }),
  // today
  m0: W(1751, '#8a5a3c', 'short', '#17120f', '#3a6a8a', '#33384a', { puff: '#d8642e', beanie: '#33486e' }), m1: W(1752, '#f0c8a2', 'long', '#a8703a', '#e8e0d0', '#2e3a54', { puff: '#3f7a6a', beanie: '#e8dcc4', slim: true }),
  m2: kid(W(1753, '#e6b892', 'shaggy', '#5a3a26', '#d8ccb0', '#4a4a52', { hairLen: 0.4, puff: '#c8342c', beanie: '#f0e8d8' })), m3: W(1754, '#d8a47c', 'grey', '#c8c0b4', '#e0d8c8', '#4a4640', { puff: '#4a5a3a', beanie: '#a83c2a', beard: '#c8c0b4', wrinkles: 0.7 }),
  m4: kid(W(1755, '#a8744e', 'long', '#17120f', '#e8d0a0', '#5a4a6a', { puff: '#d8a034', beanie: '#7a3a5a' })), m5: W(1756, '#e8bc94', 'side', '#3a281c', '#d8d0c0', '#3a4458', { puff: '#33486e', beanie: '#2a2c30' }),
  m6: W(1757, '#c48c64', 'bob', '#2a1d16', '#e8dcc8', '#3a3a42', { puff: '#8a3a5a', beanie: '#d8a84a', slim: true }), m7: W(1758, '#e2b08a', 'bald', '#6a4a30', '#f0e8d8', '#4a5260', { puff: '#5a5e66', beanie: '#3f6a4a', beard: '#6a4a30' }),
};
const cl = { cast: false };
const dress = P => {
  const o = P.o, B = P.body, H = P.head, nb = (w, h, d, r, c, x, y, z, p = B, ro = 0.88) => at(mesh(rbox(w, h, d, r), M(c, ro), cl), x, y, z, p);
  if (o.pea) { const { c, knit, scarf } = o.pea, hi = shade(c, 0.05), lo = shade(c, -0.04), br = '#d8ac4c';
    // the knitted jersey in the open neck
    nb(0.26, 0.3, 0.014, 0.006, knit, 0, 0.5, 0.152); for (let i = 0; i < 6; i++) nb(0.012, 0.28, 0.01, 0.004, shade(knit, -0.06), -0.1 + i * 0.04, 0.5, 0.16);
    // double-breasted fronts, broad lapels, welt pockets, two rows of brass anchor buttons
    nb(0.572, 0.44, 0.03, 0.012, c, 0, 0.2, 0.158); nb(0.012, 0.42, 0.008, 0.003, lo, 0.075, 0.2, 0.174); for (const s of [-1, 1]) { nb(0.17, 0.3, 0.03, 0.012, c, 0.2 * s, 0.5, 0.157); const l = nb(0.115, 0.27, 0.028, 0.01, hi, 0.148 * s, 0.505, 0.178); l.rotation.z = 0.32 * s; const l2 = nb(0.1, 0.09, 0.026, 0.01, hi, 0.2 * s, 0.6, 0.176); l2.rotation.z = -0.35 * s; for (let i = 0; i < 3; i++) nb(0.036, 0.036, 0.014, 0.007, br, 0.105 * s, 0.09 + i * 0.125, 0.178, B, 0.35); const w = nb(0.035, 0.13, 0.016, 0.006, lo, 0.222 * s, 0.17, 0.178); w.rotation.z = -0.18 * s; }
    nb(0.585, 0.17, 0.326, 0.03, c, 0, -0.035, 0); nb(0.59, 0.016, 0.33, 0.006, lo, 0, -0.112, 0); nb(0.014, 0.16, 0.332, 0.004, lo, 0, -0.035, -0.002);
    // turned-up collar and scarf
    nb(0.5, 0.15, 0.05, 0.02, hi, 0, 0.7, -0.165); for (const s of [-1, 1]) { const q = nb(0.05, 0.14, 0.25, 0.02, hi, 0.232 * s, 0.692, -0.035); q.rotation.z = -0.2 * s; }
    nb(0.415, 0.1, 0.335, 0.042, scarf, 0, 0.64, 0.02); for (let i = 0; i < 9; i++) nb(0.01, 0.09, 0.006, 0.003, shade(scarf, -0.06), -0.16 + i * 0.04, 0.64, 0.189); for (const [x, r, h] of [[0.03, 0.12, 0.2], [-0.05, -0.1, 0.24]]) { const g = at(new THREE.Group(), x, 0.6, 0.196, B); g.rotation.z = r; nb(0.1, h, 0.03, 0.012, scarf, 0, -h / 2, 0, g); for (const y of [-h + 0.05, -h + 0.085]) nb(0.103, 0.014, 0.033, 0.005, '#8a3a2a', 0, y, 0, g); for (let i = 0; i < 5; i++) nb(0.011, 0.04, 0.014, 0.004, scarf, -0.04 + i * 0.02, -h - 0.015, 0, g); }
    for (const a of P.arms) { nb(0.236, 0.1, 0.276, 0.025, hi, 0, -0.41, 0, a.sh); for (const z of [-0.03, 0.05]) nb(0.024, 0.024, 0.012, 0.005, br, 0.121 * a.s, -0.41, z, a.sh, 0.35); nb(0.238, 0.014, 0.278, 0.005, lo, 0, -0.352, 0, a.sh); }
    // a dusting of snow on hair and shoulders, switched on outdoors
    const S = P.snow = new THREE.Group(); B.add(S); S.visible = false; for (const [w, h, d, x, y, z] of [[0.17, 0.03, 0.18, 0.2, 0.668, 0.03], [0.17, 0.03, 0.18, -0.2, 0.668, 0.0]]) nb(w, h, d, 0.014, '#f4f7fa', x, y, z, S, 0.95); for (const a of P.arms) { const q = nb(0.2, 0.03, 0.22, 0.012, '#f4f7fa', 0, 0.066, 0, a.sh, 0.95); a.snow = q; q.visible = false; } }
  // a plain winter topcoat: closed front, collar, lapels, buttons, pockets; the skirt of the coat falls to the knee on men
  if (o.topc) { const c = o.topc, hi = shade(c, 0.05), lo = shade(c, -0.045); nb(0.578, 0.62, 0.322, 0.035, c, 0, 0.31, 0); if (!o.gown) nb(0.585, 0.2, 0.33, 0.035, c, 0, -0.06, 0); nb(0.4, 0.07, 0.31, 0.02, hi, 0, 0.645, 0.0); for (const s of [-1, 1]) { const l = nb(0.1, 0.22, 0.022, 0.01, hi, 0.075 * s, 0.515, 0.168); l.rotation.z = 0.34 * s; nb(0.12, 0.03, 0.016, 0.006, lo, 0.17 * s, 0.14, 0.166); if (!o.dbl) nb(0.026, 0.026, 0.012, 0.006, '#2a201a', 0.03, 0.1 + (s + 1) * 0.11, 0.168, B, 0.4); } nb(0.01, 0.6, 0.006, 0.003, lo, 0.0, 0.26, 0.163); if (o.dbl) for (const s of [-1, 1]) for (const y of [0.42, 0.3, 0.18, 0.06]) nb(0.03, 0.03, 0.014, 0.006, o.dbl, 0.11 * s, y, 0.168, B, 0.35); for (const a of P.arms) { nb(0.232, 0.5, 0.272, 0.03, c, 0, -0.2, 0, a.sh); nb(0.24, 0.08, 0.28, 0.02, hi, 0, -0.42, 0, a.sh); } }
  if (o.muff) { const c = o.muff; nb(0.41, 0.095, 0.335, 0.04, c, 0, 0.64, 0.015); const g = at(new THREE.Group(), -0.09, 0.6, 0.19, B); g.rotation.z = -0.1; nb(0.1, 0.26, 0.026, 0.01, c, 0, -0.12, 0, g); nb(0.103, 0.02, 0.029, 0.006, shade(c, -0.1), 0, -0.21, 0, g); }
  if (o.strapb) { for (const z of [0.186, -0.18]) { const b = nb(0.045, 0.66, 0.012, 0.004, o.strapb, 0.0, 0.33, z); b.rotation.z = 0.62; } nb(0.05, 0.26, 0.24, 0.02, '#8a3a30', 0.315, 0.0, -0.02); nb(0.055, 0.2, 0.2, 0.015, '#33506a', 0.36, 0.0, -0.01); for (const z of [-0.08, 0.05]) nb(0.12, 0.28, 0.02, 0.006, o.strapb, 0.335, 0.0, z); }
  if (o.tam) { nb(0.56, 0.07, 0.5, 0.03, o.tam, 0, 0.49, -0.02, H); nb(0.5, 0.06, 0.44, 0.025, shade(o.tam, 0.05), 0, 0.535, -0.02, H); nb(0.08, 0.07, 0.08, 0.03, '#c8604a', 0, 0.585, -0.02, H); }
  if (o.navy) { const n2 = shade(o.navy, 0.06); nb(0.5, 0.3, 0.03, 0.012, '#4a6a9a', 0, 0.52, -0.165); for (const y of [0.4, 0.425]) nb(0.5, 0.01, 0.034, 0.004, '#f0ead8', 0, y, -0.166); for (const s of [-1, 1]) { const q = nb(0.1, 0.26, 0.02, 0.008, '#4a6a9a', 0.1 * s, 0.53, 0.16); q.rotation.z = 0.36 * s; } nb(0.08, 0.13, 0.02, 0.008, '#1a1a20', 0, 0.42, 0.166); void n2; for (const a of P.arms) nb(0.234, 0.012, 0.274, 0.004, '#f0ead8', 0, -0.41, 0, a.sh); }
  if (o.shawl) { const c = o.shawl; nb(0.62, 0.24, 0.36, 0.05, c, 0, 0.55, 0); for (const a of P.arms) nb(0.262, 0.24, 0.31, 0.04, c, 0, -0.06, 0, a.sh); nb(0.16, 0.3, 0.03, 0.012, shade(c, -0.04), 0, 0.42, 0.185); nb(0.62, 0.018, 0.365, 0.006, shade(c, -0.1), 0, 0.46, 0); }
  if (o.kch) { const c = o.kch; nb(0.545, 0.1, 0.45, 0.04, c, 0, 0.485, -0.04, H); nb(0.545, 0.42, 0.09, 0.04, c, 0, 0.29, -0.235, H); for (const s of [-1, 1]) nb(0.05, 0.42, 0.36, 0.02, c, 0.262 * s, 0.29, -0.07, H); nb(0.1, 0.07, 0.05, 0.015, shade(c, -0.06), 0, 0.02, 0.17, H); }
  if (o.stripes) { for (let i = 0; i < 6; i++) nb(0.566, 0.03, 0.306, 0.012, o.stripes, 0, 0.1 + i * 0.09, 0); for (const a of P.arms) for (let i = 0; i < 4; i++) nb(0.226, 0.026, 0.266, 0.01, o.stripes, 0, -0.06 - i * 0.1, 0, a.sh); }
  if (o.pom) { nb(0.52, 0.09, 0.46, 0.03, '#26304a', 0, 0.47, -0.01, H); nb(0.54, 0.05, 0.48, 0.03, '#33405e', 0, 0.525, -0.01, H); nb(0.09, 0.07, 0.09, 0.03, '#c8342c', 0, 0.575, -0.01, H); nb(0.523, 0.03, 0.463, 0.01, '#14182a', 0, 0.445, -0.01, H); }
  if (o.specs) { for (const s of [-1, 1]) for (const [x, y, w, h] of [[0, 0.055, 0.12, 0.014], [0, -0.055, 0.12, 0.014], [0.055, 0, 0.014, 0.11], [-0.055, 0, 0.014, 0.11]]) nb(w, h, 0.012, 0.004, '#c8a050', 0.105 * s + x, 0.258 + y, 0.232, H, 0.4); nb(0.09, 0.012, 0.012, 0.004, '#c8a050', 0, 0.27, 0.232, H, 0.4); }
  if (o.armr) { const a = P.arms[0]; nb(0.246, 0.11, 0.286, 0.02, '#f4efe2', 0, -0.22, 0, a.sh); nb(0.012, 0.075, 0.03, 0.004, '#c8202a', 0.124 * a.s, -0.22, 0, a.sh); nb(0.012, 0.03, 0.075, 0.004, '#c8202a', 0.124 * a.s, -0.22, 0, a.sh); nb(0.03, 0.075, 0.012, 0.004, '#c8202a', 0, -0.22, 0.144, a.sh); nb(0.075, 0.03, 0.012, 0.004, '#c8202a', 0, -0.22, 0.144, a.sh); }
  if (o.nurse) { const n = '#26304e', r = '#a8342c', wh = '#f6f2e8'; nb(0.4, 0.5, 0.02, 0.01, wh, 0, 0.3, 0.16); nb(0.16, 0.05, 0.022, 0.008, '#c8202a', 0, 0.42, 0.17); nb(0.05, 0.16, 0.022, 0.008, '#c8202a', 0, 0.42, 0.17); nb(0.36, 0.07, 0.32, 0.02, wh, 0, 0.64, 0.0);
    // navy cape, thrown open on a red lining
    nb(0.62, 0.92, 0.05, 0.02, n, 0, 0.17, -0.19); for (const s of [-1, 1]) { const q = nb(0.05, 0.6, 0.34, 0.02, n, 0.31 * s, 0.33, -0.02); void q; const f = nb(0.1, 0.52, 0.03, 0.012, r, 0.245 * s, 0.36, 0.172); f.rotation.z = -0.06 * s; const c1 = nb(0.12, 0.1, 0.05, 0.02, n, 0.12 * s, 0.655, 0.15); c1.rotation.z = -0.3 * s; } for (const a of P.arms) { nb(0.25, 0.3, 0.3, 0.035, n, 0.006 * a.s, -0.08, 0, a.sh); nb(0.254, 0.02, 0.304, 0.008, r, 0.006 * a.s, -0.232, 0, a.sh); nb(0.236, 0.08, 0.276, 0.02, wh, 0, -0.42, 0, a.sh); }
    nb(0.52, 0.09, 0.44, 0.03, wh, 0, 0.485, -0.03, H); nb(0.5, 0.07, 0.36, 0.03, wh, 0, 0.545, -0.04, H); nb(0.1, 0.03, 0.012, 0.004, '#c8202a', 0, 0.5, 0.194, H); nb(0.03, 0.09, 0.012, 0.004, '#c8202a', 0, 0.5, 0.194, H); }
  if (o.puff) { const c = o.puff, lo = shade(c, -0.05); nb(0.62, 0.7, 0.37, 0.07, c, 0, 0.31, 0); for (let i = 0; i < 4; i++) nb(0.63, 0.016, 0.38, 0.006, lo, 0, 0.1 + i * 0.14, 0); nb(0.026, 0.66, 0.012, 0.005, shade(c, -0.14), 0, 0.31, 0.188); nb(0.43, 0.1, 0.35, 0.045, lo, 0, 0.655, 0.0); for (const a of P.arms) { nb(0.262, 0.5, 0.3, 0.055, c, 0.004 * a.s, -0.21, 0, a.sh); for (let i = 0; i < 3; i++) nb(0.266, 0.014, 0.304, 0.005, lo, 0.004 * a.s, -0.1 - i * 0.13, 0, a.sh); } }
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

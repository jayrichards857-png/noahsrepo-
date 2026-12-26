// The cast, 1991 to today. The narrator is dressed as a Cambridge computer researcher of 1991: a forest-green Fair Isle jumper over a
// collared shirt, brown corduroys and desert boots. He keeps the outfit in every scene. Everybody else is an invented face in the clothes of
// the year shown; nobody is a portrait of a real researcher. Only the narrator lip-syncs.
import { THREE, mesh, rbox, at, shade } from './engine.js';
import { makeBlocky } from './blocky.js';
import { M, bake, tex, TM, hsh } from './kit.js';
// knitwear: c is the wool, bands a list of [height, kind, colour, colour]
const J = (seed, skin, hair, hc, c, bands, collar, pants, o = {}) => ({ seed, skin, hair, hairColor: hc, shirt: c, jumper: { c, bands, collar }, sleeves: 'long', pants, shoes: '#6a4a30', ...o });
const T = (seed, skin, hair, hc, shirt, pants, o = {}) => ({ seed, skin, hair, hairColor: hc, shirt, pants, sleeves: 'long', shoes: '#e4dfd4', ...o });
const FI = [[0.505, 'dia', '#efe2c0', '#a8442e'], [0.4, 'zig', '#d8a44a', '#efe2c0'], [0.3, 'dia', '#efe2c0', '#a8442e'], [0.2, 'dot', '#d8a44a', '#d8a44a']];
export const LOOKS = {
  nar: J(11, '#f1caa6', 'curly', '#6b4124', '#2f5a42', FI, '#d6e2ee', '#7a5636', { browColor: '#4a2c18', shoes: '#b08a5a' }),
  // the Systems Group and the coffee club, 1991
  r0: J(701, '#f0c8a2', 'side', '#4a3020', '#8a3a34', [[0.42, 'dia', '#e8d8b4', '#3a4a6a'], [0.3, 'dia', '#e8d8b4', '#3a4a6a']], '#f0ece0', '#4a4a52', { glasses: true }),
  r1: T(702, '#f3d0b0', 'long', '#a4683a', '#4f7f8a', '#3d5070', { jacket: '#5a78a0' }),
  r2: T(703, '#8a5a3c', 'short', '#17120f', '#e4dcc8', '#6a5a46', { sleeves: 'rolled', necktie: '#8a3a34', beard: '#17120f' }),
  r3: J(704, '#efc8a4', 'shaggy', '#8a5a30', '#c49a4a', [[0.4, 'zig', '#6a4a30', '#efe2c0']], '#5a7fa8', '#3f4a5e', { hairLen: 0.4, beard: '#8a5a30' }),
  r4: J(705, '#d9a77e', 'bob', '#1c1512', '#5a4a7a', [[0.45, 'dot', '#e8d8b4', '#e8d8b4'], [0.33, 'dot', '#d87a5a', '#d87a5a']], '#f0ece0', '#3a3a44', { glasses: true }),
  r5: T(706, '#edc49c', 'grey', '#b8b2a8', '#d8d0bc', '#6a6048', { jacket: '#7a5c3e', necktie: '#3f5a4a', wrinkles: 0.8, glasses: true, shoes: '#4a3222' }),
  r6: J(707, '#a8744e', 'short', '#17120f', '#3f5f8a', [[0.42, 'bar', '#e8e0cc', '#a8442e'], [0.36, 'bar', '#a8442e', '#a8442e']], '#e8e0cc', '#7a6a50'),
  r7: T(708, '#f0c8a2', 'side', '#1c181a', '#b8543e', '#4a4238', { vest: '#4a4a3a', sleeves: 'long' }),
  r8: J(709, '#f2ccaa', 'updo', '#8a4a2a', '#c8b48a', [[0.42, 'dia', '#8a3a34', '#3f5a4a'], [0.28, 'dia', '#3f5a4a', '#8a3a34']], '#ffffff', '#5a3a44'),
  r9: T(710, '#e8bc96', 'bald', '#6a5a4a', '#6e8a6a', '#4a4a54', { mustache: true, pockets: '#6e8a6a' }),
  // 1993
  g0: T(721, '#efc6a0', 'short', '#6a4a2e', '#4a6a8a', '#4a4238', { vest: '#7a3f34', glasses: true }),
  g1: J(722, '#f0cba8', 'side', '#3a2a1e', '#5a6e5a', [[0.43, 'zig', '#e8d8b4', '#c4604a']], '#e8e0cc', '#4a4a52', { beard: '#3a2a1e' }),
  // students and passers-by, Cambridge
  e0: T(731, '#f3d0b0', 'long', '#c08a4a', '#7a3a44', '#3a4a6a', { muffler: '#a83a34', jacket: '#4a5a44' }), e1: T(732, '#8a5a3c', 'short', '#17120f', '#c9a24a', '#4a4238', { jacket: '#3a4a6a', muffler: '#e0b050' }), e2: T(733, '#f0c8a2', 'bob', '#1c181a', '#5a7f8a', '#5a5040', { jacket: '#8a5a3a', satchel: '#6a4226' }), e3: T(734, '#eec4a0', 'side', '#7a5230', '#e4dcc8', '#3f4a5e', { jacket: '#5e4a3a', satchel: '#3a2a20' }), e4: T(735, '#d9a77e', 'short', '#2a1e18', '#6a8a6a', '#6a5a46', { jacket: '#2f3f4e', muffler: '#c46a3a' }), e5: T(736, '#f0cba8', 'grey', '#cfc8bc', '#d8d0bc', '#5a4a3a', { jacket: '#6a5a44', necktie: '#7a2f3a', wrinkles: 0.8 }),
  // elsewhere in the world, 1993
  s0: J(741, '#f2ccaa', 'long', '#d0a060', '#a8483a', [[0.42, 'zig', '#f0ece0', '#f0ece0'], [0.32, 'dia', '#f0ece0', '#2f4a6a']], '#f0ece0', '#3f4a5e'), s1: T(742, '#eec6a0', 'shaggy', '#5a3a22', '#4a6a5a', '#4a4a54', { hoodie: '#4a5a7a', trim: '#e8e0cc', hairLen: 0.35 }), s2: J(743, '#7a4e34', 'short', '#17120f', '#c49a4a', [[0.42, 'bar', '#4a3222', '#4a3222']], '#f0ece0', '#3a3a44', { glasses: true }),
  s3: T(744, '#c08a60', 'updo', '#1c1512', '#e07a4a', '#5a4a3a'), s4: T(745, '#a8744e', 'short', '#17120f', '#f0e6cc', '#4a5a5a', { sleeves: 'short', mustache: true }), s5: T(746, '#e8bd96', 'side', '#1c181a', '#5a9a9a', '#6a5a46', { sleeves: 'short', glasses: true }),
  // museum visitors, today
  v0: T(751, '#f0cba8', 'long', '#6a4228', '#7a9ab0', '#3a4a6a', { satchel: '#6a4630' }), v1: T(752, '#8a5a3c', 'short', '#17120f', '#c4604a', '#33383f', { hoodie: '#5a6e8a', trim: '#e8e0cc' }), v2: T(753, '#eec4a0', 'grey', '#cfc8bc', '#8a9a7a', '#6a6048', { wrinkles: 0.8, glasses: true, jacket: '#5e6a7a' }), v3: T(754, '#e6ba90', 'bob', '#1c181a', '#e0b86a', '#4a4a54'), v4: T(755, '#f3d0b0', 'side', '#a4683a', '#4a7a6a', '#5a5040', { beard: '#a4683a' }), v5: T(756, '#c08a60', 'updo', '#17120f', '#8a4a6a', '#3a3a44', { jacket: '#c8b48a' }),
};
const pat = {};
const bandTex = (kind, bg, a, b) => { const k = kind + bg + a + b; return pat[k] || (pat[k] = (() => { const t = tex(192, 32, (g, w, h) => { g.fillStyle = bg; g.fillRect(0, 0, w, h); const px = (x, y, c, s = 4) => { g.fillStyle = c; g.fillRect(x, y, s, s); }; for (let i = 0; i < 48; i++) { const X = i * 4, u = i % 8; if (kind === 'dia') { const d = Math.abs(u - 4); px(X, 12 - 4 * (4 - d) / 1.35 | 0, a); px(X, 16 + 4 * (4 - d) / 1.35 | 0, a); if (d < 2) px(X, 14, b); px(X, 0, u % 2 ? a : bg); px(X, 28, u % 2 ? a : bg); } if (kind === 'zig') { px(X, 4 + 4 * Math.abs(u - 4), a); px(X, 10 + 4 * Math.abs(u - 4), b); } if (kind === 'dot') { if (u % 4 === 0) { px(X, 8, a, 6); } if (u % 4 === 2) px(X, 20, b, 6); } if (kind === 'bar') { px(X, 4, a); px(X, 8, a); px(X, 12, b); px(X, 16, b); px(X, 20, a); px(X, 24, a); } } }); t.wrapS = THREE.RepeatWrapping; t.magFilter = THREE.NearestFilter; return t; })()); };
const bandMat = {}, bm = (w, ...k) => { const n = k.join() + w; if (!bandMat[n]) { const t = bandTex(...k).clone(); t.repeat.set(w * 3.1, 1); t.needsUpdate = true; bandMat[n] = TM(t, 0.96); } return bandMat[n]; };
// an ankle joint: the shoe can stay flat on a step while the shin leans
const ankles = P => { P.anks = P.legs.map(l => { const a = at(new THREE.Group(), 0, -0.3, 0, l.knee); for (const m of [...l.knee.children]) if (m !== a && m.isMesh && m.position.y < -0.3) { m.position.y += 0.3; a.add(m); } return a; }); return P; };
const sadMouth = P => { if (P.o.hair !== 'curly') return P; const G = at(new THREE.Group(), P.open.position.x, P.open.position.y, P.open.position.z, P.open.parent), D = new THREE.Shape(); D.moveTo(-0.054, -0.026); D.quadraticCurveTo(-0.05, 0.03, 0, 0.032); D.quadraticCurveTo(0.05, 0.03, 0.054, -0.026); D.quadraticCurveTo(0, -0.012, -0.054, -0.026); at(mesh(new THREE.ExtrudeGeometry(D, { depth: 0.008, bevelEnabled: false, curveSegments: 8 }), M('#2a1010', 0.7), { cast: false }), 0, 0, 0, G); const T = new THREE.Shape(); T.moveTo(-0.036, 0.016); T.quadraticCurveTo(0, 0.034, 0.036, 0.016); T.lineTo(0.036, 0.009); T.quadraticCurveTo(0, 0.02, -0.036, 0.009); T.closePath(); at(mesh(new THREE.ExtrudeGeometry(T, { depth: 0.004, bevelEnabled: false, curveSegments: 6 }), M('#f6f2ea', 0.5), { cast: false }), 0, 0, 0.0075, G); G.visible = false; P.sad = G; return P; };
export const make = key => sadMouth(ankles(make0(key)));
const make0 = key => {
  const o = LOOKS[key], P = makeBlocky({ ...o, rich: true }); if (!o.jumper) return P;
  const { c, bands, collar } = o.jumper, B = P.body, d = (w, h, z, col, x, y, Z) => at(mesh(rbox(w, h, z, Math.min(w, h, z) * 0.4), M(col, 0.95), { cast: false }), x, y, Z, B);
  const wrap = (p, W, D, h, y, spec) => { const m = [bm(D, ...spec), bm(D, ...spec), M(c, 0.95), M(c, 0.95), bm(W, ...spec), bm(W, ...spec)], b = at(new THREE.Mesh(new THREE.BoxGeometry(W, h, D), m), 0, y, 0, p); b.receiveShadow = true; b.userData.knit = true; return b; };
  for (const [y, kind, a, b] of bands) wrap(B, 0.566, 0.306, 0.086, y, [kind, c, a, b]);
  d(0.576, 0.075, 0.316, shade(c, -0.05), 0, 0.045, 0);   // ribbed hem, cuffs and neck
  for (let i = 0; i < 12; i++) d(0.012, 0.06, 0.006, shade(c, -0.1), -0.25 + i * 0.0455, 0.045, 0.159);
  d(0.3, 0.045, 0.25, shade(c, -0.05), 0, 0.632, 0.012); for (const s of [-1, 1]) { const q = d(0.125, 0.05, 0.034, collar, 0.07 * s, 0.622, 0.142); q.rotation.z = -0.38 * s; }
  for (const a of P.arms) { const cu = at(mesh(rbox(0.23, 0.07, 0.27, 0.02), M(shade(c, -0.05), 0.95), { cast: false }), 0, -0.425, 0, a.sh); void cu; const [, kind, x, y] = bands[0]; wrap(a.sh, 0.226, 0.266, 0.075, -0.2, [kind, c, x, y]); }
  return P;
};
// a background figure: posed once and merged by material, so a full crowd stays light; clones share geometry
const cache = {};
const unarray = r => r.traverse(o => { if (!o.isMesh || !Array.isArray(o.material)) return; const g = o.geometry.toNonIndexed(), ms = o.material, G = new THREE.Group(); o.updateMatrix(); for (let i = 0; i < 6; i++) { const s = new THREE.BufferGeometry(); for (const n of ['position', 'normal', 'uv']) { const a = g.attributes[n]; s.setAttribute(n, new THREE.Float32BufferAttribute(a.array.slice(i * 6 * a.itemSize, (i + 1) * 6 * a.itemSize), a.itemSize)); } const m = new THREE.Mesh(s, ms[i]); m.receiveShadow = true; G.add(m); } o.userData.swap = G; });
export function fig(key, pose = null, id = 0) { const k = key + '|' + id; if (!cache[k]) { const P = make(key); unarray(P.root); const sw = []; P.root.traverse(o => o.userData.swap && sw.push(o)); for (const o of sw) { const G = o.userData.swap; G.position.copy(o.position); G.quaternion.copy(o.quaternion); G.scale.copy(o.scale); o.parent.add(G); o.parent.remove(o); } if (pose) pose(P); P.root.position.set(0, 0, 0); P.root.rotation.set(0, 0, 0); P.root.updateMatrixWorld(true); P.root.traverse(o => { if (o.visible === false) o.userData.dead = true; }); const kill = []; P.root.traverse(o => { if (o.userData.dead) kill.push(o); }); kill.forEach(o => o.parent && o.parent.remove(o)); const g = new THREE.Group(); g.add(P.root); if (P.hold) g.add(P.hold); cache[k] = bake(g, true); } const c = cache[k].clone(true); c.name = 'fig'; return c; }

// Low-poly Boeing 777-200ER (and a grey two-engine patrol jet from the same parts).
// Plane space: nose toward +z, up +y, left wing toward +x. Root sits on the ground under the main gear with the
// gear down; the fuselage axis is AXIS_Y above it. 1 unit = 1 m.
import { THREE, mat, mesh, rbox, box, cyl, at, V, clamp, lerp, mergeGeometries } from './engine.js';

export const AXIS_Y = 5.3;
const sm = (c, rough = 0.5, extra = {}) => mat(c, { rough, flat: false, ...extra });

// fuselage cross-section along z: [z, radius, centre y offset]
function fuselageProfile(L) {
  const P = [];
  const nose = 31.7 * L, tail = -32 * L;
  for (let i = 0; i <= 14; i++) { const k = i / 14, z = lerp(24 * L, nose, k); const r = 3.1 * Math.sqrt(Math.max(0, 1 - Math.pow(k, 2.1))); P.push([z, Math.max(r, 0.02), -0.55 * k * k]); }
  P.reverse();
  const body = [];
  for (let i = 1; i < 10; i++) body.push([lerp(24 * L, -13 * L, i / 10), 3.1, 0]);
  const tl = [];
  for (let i = 0; i <= 12; i++) { const k = i / 12, z = lerp(-13 * L, tail, k); tl.push([z, lerp(3.1, 0.45, Math.pow(k, 1.25)), 2.3 * Math.pow(k, 1.6)]); }
  return [...P, ...body, ...tl].sort((a, b) => b[0] - a[0]);
}

function fuselageGeo(L, seg = 36) {
  const prof = fuselageProfile(L), pos = [], uv = [], idx = [];
  const z0 = prof[prof.length - 1][0], z1 = prof[0][0];
  prof.forEach(([z, r, yc], i) => {
    for (let j = 0; j <= seg; j++) {
      const a = (j / seg) * Math.PI * 2; // a = 0 at the top, increasing toward +x (left side)
      pos.push(Math.sin(a) * r, yc + Math.cos(a) * r * 1.02, z); uv.push(j / seg, (z - z0) / (z1 - z0));
    }
  });
  for (let i = 0; i < prof.length - 1; i++) for (let j = 0; j < seg; j++) {
    const a = i * (seg + 1) + j, b = a + seg + 1;
    idx.push(a, a + 1, b, b, a + 1, b + 1);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setIndex(idx);
  g.computeVertexNormals();
  return { g, prof, z0, z1 };
}
export function fuselageRadius(L, z) { const p = fuselageProfile(L); for (let i = 0; i < p.length - 1; i++) if (z <= p[i][0] && z >= p[i + 1][0]) { const k = (z - p[i + 1][0]) / (p[i][0] - p[i + 1][0]); return [lerp(p[i + 1][1], p[i][1], k), lerp(p[i + 1][2], p[i][2], k)]; } return [0, 0]; }

// livery: white upper body, grey belly, a navy and crimson cheatline, registration on the rear fuselage
function liveryTex({ belly = '#b9c0c8', body = '#f4f5f6', stripes = true, reg = '9M-MRO', z0, z1 }) {
  const c = document.createElement('canvas'); c.width = 2048; c.height = 512; const g = c.getContext('2d');
  // u (x) is the angle around the fuselage from the top; v (y) runs tail -> nose (flipped by canvas)
  const U = a => (a / (Math.PI * 2)) * 2048;
  g.fillStyle = body; g.fillRect(0, 0, 2048, 512);
  g.fillStyle = belly; g.fillRect(U(Math.PI * 0.62), 0, U(Math.PI * 0.76) - 0, 512);
  if (stripes) for (const side of [1, -1]) {
    const a0 = side > 0 ? 0 : Math.PI * 2;
    const band = (from, to, col) => { g.fillStyle = col; const x0 = U(a0 + side * from), x1 = U(a0 + side * to); g.fillRect(Math.min(x0, x1), 0, Math.abs(x1 - x0), 512); };
    band(1.66, 1.72, '#a52a2e'); band(1.74, 1.78, '#1f2d55');
  }
  if (reg) { // registration, readable on both sides
    const vz = z => (1 - (z - z0) / (z1 - z0)) * 512;
    for (const side of [1, -1]) {
      g.save(); const x = U(side > 0 ? 1.35 : Math.PI * 2 - 1.35), y = vz(-17);
      g.translate(x, y); g.rotate(side > 0 ? Math.PI / 2 : -Math.PI / 2); g.scale(1, 0.55);
      g.fillStyle = '#2a2f3a'; g.font = 'bold 22px Arial'; g.textAlign = 'center'; g.fillText(reg, 0, 8); g.restore();
    }
  }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t;
}

// a lofted surface (wing / tailplane / fin) from root and tip sections
function surface(root, tip, { thick = [1, 0.3], vertical = false } = {}) {
  // root/tip: { x, y, le, te } in plane space (for a vertical fin x <-> y swap)
  const sec = (s, th) => { const c = s.le - s.te; return [[s.le, 0], [s.le - c * 0.12, th * 0.5], [s.le - c * 0.45, th * 0.55], [s.te, 0.03], [s.le - c * 0.45, -th * 0.35], [s.le - c * 0.12, -th * 0.35]]; };
  const A = sec(root, thick[0]), B = sec(tip, thick[1]), pos = [];
  const P = (s, p) => vertical ? [s.x + p[1], s.y, p[0]] : [s.x, s.y + p[1], p[0]];
  const n = A.length;
  for (let i = 0; i < n; i++) {
    const a0 = P(root, A[i]), a1 = P(root, A[(i + 1) % n]), b0 = P(tip, B[i]), b1 = P(tip, B[(i + 1) % n]);
    pos.push(...a0, ...b0, ...a1, ...a1, ...b0, ...b1);
  }
  for (const [s, S, flip] of [[root, A, 1], [tip, B, -1]]) for (let i = 1; i < n - 1; i++) { const p0 = P(s, S[0]), p1 = P(s, S[i]), p2 = P(s, S[i + 1]); if (flip > 0) pos.push(...p0, ...p2, ...p1); else pos.push(...p0, ...p1, ...p2); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.computeVertexNormals();
  return g;
}

function glowTex() {
  const c = document.createElement('canvas'); c.width = c.height = 128; const g = c.getContext('2d');
  const gr = g.createRadialGradient(64, 64, 0, 64, 64, 64); gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(0.15, 'rgba(255,255,255,0.8)'); gr.addColorStop(0.45, 'rgba(255,255,255,0.18)'); gr.addColorStop(1, 'rgba(255,255,255,0)');
  g.fillStyle = gr; g.fillRect(0, 0, 128, 128); return new THREE.CanvasTexture(c);
}
let _glow = null;
export function glowSprite(color, size) {
  _glow = _glow || glowTex();
  const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: _glow, color, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, fog: false }));
  s.scale.set(size, size, 1); s.userData.noAO = true; s.renderOrder = 5; return s;
}

export function makeJet({ L = 1, engines = 2, color = '#f4f5f6', belly = '#b9c0c8', stripes = true, reg = '9M-MRO', windows = true, patrol = false, accent = null } = {}) {
  const G = new THREE.Group(), body = at(new THREE.Group(), 0, AXIS_Y * (patrol ? 0.72 : 1), 0, G);
  const J = { G, body, L, lights: {}, gear: [] };
  const { g, z0, z1 } = fuselageGeo(L);
  const skin = new THREE.MeshStandardMaterial({ map: liveryTex({ body: color, belly, stripes, reg, z0, z1 }), roughness: 0.38, metalness: 0.15 });
  at(mesh(g, skin), 0, 0, 0, body);
  const white = sm(color, 0.4), grey = sm('#9aa2ab', 0.45, { metal: 0.3 }), dark = sm('#22262c', 0.5), metal = sm('#c4c8cc', 0.3, { metal: 0.8 });
  // cockpit windows
  const cw = sm('#1a2430', 0.15, { metal: 0.2 });
  if (!accent) for (const s of [-1, 1]) for (let k = 0; k < 3; k++) {
    const w = at(mesh(box(0.55, 0.42, 0.08), cw, { cast: false }), s * (0.55 + k * 0.62) , 0.95 - k * 0.12, 28.6 * L - k * 0.55 * L, body);
    w.rotation.set(-0.5, s * (0.35 + k * 0.32), 0);
  }
  if (accent) { // a windscreen that follows the nose, and a coloured line under the cabin windows
    const patch = (a0, a1, zA, zB, na, nz, m, off = 0.025) => { const pos = [], idx = []; for (let i = 0; i <= nz; i++) { const z = lerp(zA, zB, i / nz), [r, yc] = fuselageRadius(L, z * L); for (let j = 0; j <= na; j++) { const a = lerp(a0, a1, j / na); pos.push(Math.sin(a) * (r + off), yc + Math.cos(a) * (r * 1.02 + off), z * L); } } for (let i = 0; i < nz; i++) for (let j = 0; j < na; j++) { const a = i * (na + 1) + j, b = a + na + 1; idx.push(a, b, a + 1, b, b + 1, a + 1); } const q = new THREE.BufferGeometry(); q.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); q.setIndex(idx); q.computeVertexNormals(); at(mesh(q, m, { cast: false }), 0, 0, 0, body); };
    const glass = new THREE.MeshStandardMaterial({ color: '#1c2632', roughness: 0.12, metalness: 0.3, side: THREE.DoubleSide }), line = new THREE.MeshStandardMaterial({ color: accent, roughness: 0.45, side: THREE.DoubleSide });
    for (const s of [-1, 1]) { patch(s * 0.05, s * 0.44, 28.15, 29.5, 4, 5, glass); patch(s * 0.49, s * 0.86, 28.0, 29.35, 4, 5, glass); patch(s * 0.91, s * 1.2, 27.85, 29.0, 4, 5, glass); patch(s * 1.7, s * 1.84, -12.5, 24, 2, 24, line, 0.03); patch(s * 1.7, s * 1.84, 24, 30.2, 2, 12, line, 0.03); }
  }
  // passenger windows: warm and lit at night
  if (windows) {
    const geo = new THREE.BoxGeometry(0.06, 0.38, 0.26), list = [];
    for (let z = -13.5 * L; z < 22 * L; z += 0.54 * L) { if (Math.abs(z - 15.5 * L) < 0.9 || Math.abs(z - 1 * L) < 0.8 || Math.abs(z + 11 * L) < 0.8) continue; list.push(z); }
    const wm = new THREE.MeshStandardMaterial({ color: '#2c3540', emissive: '#ffcf8a', emissiveIntensity: 0, roughness: 0.2 });
    const im = new THREE.InstancedMesh(geo, wm, list.length * 2); const m4 = new THREE.Matrix4(); let n = 0;
    for (const z of list) for (const s of [-1, 1]) { m4.makeTranslation(s * 3.1, 0.65, z); im.setMatrixAt(n++, m4); }
    im.castShadow = false; body.add(im); J.windowMat = wm;
    // doors (outlines)
    const dm = sm('#d6d9dd', 0.5);
    for (const z of [22.4, 15.5, 1, -11]) for (const s of [-1, 1]) at(mesh(box(0.04, 1.9, 1.05), dm, { cast: false }), s * 3.11, 0.2, z * L, body);
  }
  // wings
  const wy = -1.9 * (patrol ? 0.75 : 1), span = 30.4 * L, sweep = Math.tan((patrol ? 25 : 31.6) * Math.PI / 180), dih = Math.tan(6 * Math.PI / 180);
  const rootLE = 6 * L, rootTE = -7 * L, tipC = 3.4 * L;
  J.wingTip = [];
  for (const s of [-1, 1]) {
    const tipLE = rootLE - (span - 3) * sweep;
    const geo = surface({ x: s * 2.6, y: wy, le: rootLE, te: rootTE }, { x: s * span, y: wy + (span - 3) * dih, le: tipLE, te: tipLE - tipC }, { thick: [1.25 * L, 0.3 * L] });
    if (s < 0) { const p = geo.attributes.position; for (let i = 0; i < p.count; i += 3) { const ax = p.getX(i + 1), ay = p.getY(i + 1), az = p.getZ(i + 1); p.setXYZ(i + 1, p.getX(i + 2), p.getY(i + 2), p.getZ(i + 2)); p.setXYZ(i + 2, ax, ay, az); } geo.computeVertexNormals(); }
    at(mesh(geo, white), 0, 0, 0, body);
    // wing-body fairing
    const fair = at(mesh(rbox(5.8, 1.6, 15 * L, 0.6), sm(belly, 0.45)), 0, wy - 0.3, -0.5 * L, body); fair.scale.x = 1;
    J.wingTip.push(V(s * span, wy + (span - 3) * dih + 0.1, tipLE - tipC * 0.5));
    // engines on the wings
    const eng = engines === 4 ? [0.3, 0.6] : [0.315];
    for (const f of eng) {
      const ex = s * span * f, ez = rootLE - (Math.abs(ex) - 3) * sweep, ey = wy + (Math.abs(ex) - 3) * dih;
      const R = (patrol ? 1.0 : 1.75) * L, len = (patrol ? 4.2 : 7.0) * L;
      const ng = new THREE.LatheGeometry([V(R * 0.86, len * 0.5, 0), V(R * 0.97, len * 0.47, 0), V(R, len * 0.38, 0), V(R * 0.96, 0, 0), V(R * 0.78, -len * 0.4, 0), V(R * 0.56, -len * 0.5, 0)].map(v => new THREE.Vector2(v.x, v.y)), 22);
      const nac = at(new THREE.Group(), ex, ey - R - 0.02 * L, ez + len * 0.32, body);
      const shell = at(mesh(ng, sm('#e9ebee', 0.35, { metal: 0.15 })), 0, 0, 0, nac); shell.rotation.x = Math.PI / 2;
      const inner = at(mesh(cyl(R * 0.84, R * 0.84, 0.2, 22), dark, { cast: false }), 0, 0, len * 0.46, nac); inner.rotation.x = Math.PI / 2;
      const spin = at(mesh(new THREE.ConeGeometry(R * 0.25, R * 0.45, 14), metal, { cast: false }), 0, 0, len * 0.5, nac); spin.rotation.x = Math.PI / 2;
      const noz = at(mesh(new THREE.ConeGeometry(R * 0.42, R * 1.1, 14), sm('#7c8288', 0.4, { metal: 0.6 })), 0, 0, -len * 0.62, nac); noz.rotation.x = -Math.PI / 2;
      at(mesh(rbox(0.35 * L, R * 0.9, len * 0.75, 0.1), white), 0, R * 0.75, -len * 0.05, nac); // pylon
    }
  }
  // tailplane
  for (const s of [-1, 1]) {
    const geo = surface({ x: s * 1.2, y: 1.6, le: -24.5 * L, te: -30 * L }, { x: s * 10.8 * L, y: 2.4, le: -31 * L, te: -33.2 * L }, { thick: [0.7, 0.2] });
    if (s < 0) { const p = geo.attributes.position; for (let i = 0; i < p.count; i += 3) { const ax = p.getX(i + 1), ay = p.getY(i + 1), az = p.getZ(i + 1); p.setXYZ(i + 1, p.getX(i + 2), p.getY(i + 2), p.getZ(i + 2)); p.setXYZ(i + 2, ax, ay, az); } geo.computeVertexNormals(); }
    at(mesh(geo, white), 0, 0, 0, body);
  }
  // fin (with an abstract navy / crimson flash — not an airline logo)
  const finG = surface({ x: 0, y: 2.6, le: -20.5 * L, te: -30.6 * L }, { x: 0, y: 12.2 * L, le: -29.6 * L, te: -33.4 * L }, { thick: [0.75, 0.25], vertical: true });
  at(mesh(finG, accent ? sm(accent, 0.45) : white), 0, 0, 0, body);
  if (stripes) {
    const fl = (y0, y1, col, dz) => { const g2 = surface({ x: 0, y: y0, le: lerp(-20.5, -29.6, (y0 - 2.6) / 9.6) * L - dz, te: lerp(-30.6, -33.4, (y0 - 2.6) / 9.6) * L }, { x: 0, y: y1, le: lerp(-20.5, -29.6, (y1 - 2.6) / 9.6) * L - dz, te: lerp(-30.6, -33.4, (y1 - 2.6) / 9.6) * L }, { thick: [0.78, 0.7], vertical: true }); at(mesh(g2, sm(col, 0.45), { cast: false }), 0, 0, 0, body); };
    fl(6.2, 7.0, '#a52a2e', 1.4); fl(7.3, 7.8, '#1f2d55', 2.2);
  }
  // landing gear (down): nose gear and two six-wheel main bogies
  const tyre = sm('#1b1c1e', 0.8), strutM = sm('#bfc3c7', 0.35, { metal: 0.6 });
  const AY = AXIS_Y * (patrol ? 0.72 : 1), TOP = AY - 1.55; // strut tops sit 1.55 m below the axis, inside the belly
  const gearUnit = (x, z, wheelsZ, wheelsX, side) => {
    const u = at(new THREE.Group(), x, -1.55, z, body); u.userData.side = side;
    const strutH = TOP - 0.65;
    at(mesh(cyl(0.18, 0.18, strutH, 10), strutM), 0, -strutH / 2, 0, u);
    for (const wz of wheelsZ) for (const wx of wheelsX) { const w = at(mesh(cyl(0.65, 0.65, 0.42, 16), tyre), wx, -TOP + 0.65, wz, u); w.rotation.z = Math.PI / 2; at(mesh(cyl(0.3, 0.3, 0.44, 10), strutM, { cast: false }), wx, -TOP + 0.65, wz, u).rotation.z = Math.PI / 2; }
    if (wheelsZ.length > 1) at(mesh(box(0.25, 0.22, Math.abs(wheelsZ[0] - wheelsZ[wheelsZ.length - 1]) + 0.4), strutM), 0, -TOP + 0.65, (wheelsZ[0] + wheelsZ[wheelsZ.length - 1]) / 2, u);
    J.gear.push(u); return u;
  };
  gearUnit(0, 25.6 * L, [0], [-0.26, 0.26], 0);
  for (const s of [-1, 1]) gearUnit(s * 5.5, -2.2 * L, [-1.45, 0, 1.45], [-0.45, 0.45], s);
  // lights: red left tip, green right tip, white strobes, red beacons, landing lights
  const lights = J.lights;
  lights.red = at(glowSprite('#ff2a2a', 3.2), ...J.wingTip[1].toArray(), body);
  lights.green = at(glowSprite('#2aff7a', 3.2), ...J.wingTip[0].toArray(), body);
  lights.strobes = J.wingTip.map(p => at(glowSprite('#ffffff', 9), p.x, p.y, p.z - 0.6, body));
  lights.tailStrobe = at(glowSprite('#ffffff', 6), 0, 2.6, -32.2 * L, body);
  lights.beaconTop = at(glowSprite('#ff3322', 4.5), 0, 3.25, -4 * L, body);
  lights.beaconBot = at(glowSprite('#ff3322', 4.5), 0, -3.2, 4 * L, body);
  lights.landing = [-1, 1].map(s => at(glowSprite('#fff4dc', 7), s * 4.2, wy - 0.2, 4.5 * L, body));
  J.setGear = k => { // 1 = down, 0 = stowed in the belly
    J.gear.forEach(u => { u.visible = k > 0.03; const s = u.userData.side; if (s === 0) u.rotation.set(-(1 - k) * 1.55, 0, 0); else u.rotation.set(0, 0, -s * (1 - k) * 1.5); });
  };
  J.setLights = (t, { landing = 0, windows = 0 } = {}) => {
    const strobe = (t % 1.2) < 0.06 || ((t % 1.2) > 0.14 && (t % 1.2) < 0.2) ? 1 : 0;
    lights.strobes.forEach(s => { s.material.opacity = strobe; s.visible = strobe > 0; });
    lights.tailStrobe.visible = strobe > 0;
    const bc = 0.5 + 0.5 * Math.sin(t * Math.PI * 2 * 0.9); lights.beaconTop.material.opacity = bc ** 3; lights.beaconBot.material.opacity = ((0.5 + 0.5 * Math.sin(t * Math.PI * 2 * 0.9 + Math.PI)) ** 3);
    lights.landing.forEach(s => { s.visible = landing > 0.01; s.material.opacity = landing; });
    if (J.windowMat) J.windowMat.emissiveIntensity = windows;
  };
  J.setGear(1);
  return J;
}

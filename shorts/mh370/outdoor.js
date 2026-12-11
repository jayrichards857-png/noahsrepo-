// Outdoor sets: runway at night, the sky above the clouds, the ocean (with buoyant ships), space, underwater, the beach.
import { THREE, mat, mesh, rbox, box, cyl, at, V, rng, clamp, lerp, mergeGeometries, shade } from './engine.js';
import { glowSprite } from './plane.js';
import { makeGlobeTex, lonLatToVec, ARCS, PLACES } from './geo.js';

const sm = (c, rough = 0.7, extra = {}) => mat(c, { rough, flat: false, ...extra });

// ================= RUNWAY (night) =================
export function buildRunway(root) {
  const G = at(new THREE.Group(), 0, 0, 0, root);
  const len = 1400, wid = 60;
  at(mesh(new THREE.PlaneGeometry(1600, 2400).rotateX(-Math.PI / 2), mat('#121a14', { rough: 1 })), 0, -0.02, 300, G); // grass
  at(mesh(new THREE.PlaneGeometry(wid, len).rotateX(-Math.PI / 2), mat('#2a2c2f', { rough: 0.85 })), 0, 0, len / 2 - 200, G);
  // markings: centreline dashes, threshold bars, side stripes
  const mk = [], white = mat('#c9ccd0', { rough: 0.6 });
  for (let z = -150; z < len - 200; z += 60) mk.push([0, z, 0.9, 30]);
  for (let i = 0; i < 8; i++) for (const s of [-1, 1]) mk.push([s * (4 + i * 3), -185, 1.8, 30]);
  for (const s of [-1, 1]) mk.push([s * (wid / 2 - 1), len / 2 - 200, 0.9, len]);
  for (let z = 150; z < 600; z += 150) for (const s of [-1, 1]) for (let i = 0; i < 3; i++) mk.push([s * (6 + i * 2.6), z, 1.8, 22]);
  const mg = mergeGeometries(mk.map(([x, z, w, l]) => new THREE.PlaneGeometry(w, l).rotateX(-Math.PI / 2).translate(x, 0.015, z)));
  at(mesh(mg, white, { cast: false }), 0, 0, 0, G);
  // lights: white edge lights, centreline lights, green threshold, blue taxiway
  const lights = [];
  for (let z = -195; z < len - 200; z += 30) for (const s of [-1, 1]) lights.push([s * (wid / 2 + 1), z, '#fff2d0', 2.6]);
  for (let z = -180; z < len - 200; z += 15) lights.push([0.0, z, '#ffffff', 1.4]);
  for (let x = -wid / 2; x <= wid / 2; x += 4) lights.push([x, -200, '#3dff7a', 2.4]);
  for (let z = -100; z < len - 200; z += 25) lights.push([-wid / 2 - 70, z, '#3b6bff', 1.8]);
  const capG = new THREE.CylinderGeometry(0.18, 0.22, 0.35, 8);
  const caps = new THREE.InstancedMesh(capG, mat('#e9e2c8', { emissive: '#ffe9b8', ei: 1.4 }), lights.length); const m4 = new THREE.Matrix4();
  lights.forEach(([x, z], i) => { m4.makeTranslation(x, 0.18, z); caps.setMatrixAt(i, m4); }); G.add(caps);
  lights.forEach(([x, z, c, s]) => at(glowSprite(c, s * 1.6), x, 0.5, z, G));
  // a few buildings and the terminal's glow on the horizon
  const R = rng(5);
  for (let i = 0; i < 26; i++) { const b = at(mesh(box(20 + R() * 40, 6 + R() * 18, 14 + R() * 30), mat('#1b2027', { rough: 0.9 })), 220 + R() * 400, 0, -100 + R() * 1200, G); b.position.y = b.geometry.parameters.height / 2; }
  for (let i = 0; i < 60; i++) at(glowSprite(R() < 0.5 ? '#ffb45c' : '#fff0c8', 3 + R() * 4), 210 + R() * 420, 2 + R() * 20, -100 + R() * 1300, G);
  // control tower silhouette
  const tw = at(new THREE.Group(), 300, 0, 700, G);
  at(mesh(cyl(4, 6, 110, 10), mat('#1c2128', { rough: 0.8 })), 0, 55, 0, tw);
  at(mesh(cyl(12, 7, 14, 12), mat('#202833', { rough: 0.6 })), 0, 116, 0, tw);
  at(mesh(cyl(12.2, 12.2, 4, 12), mat('#2b3646', { emissive: '#7fb4ff', ei: 0.35 })), 0, 118, 0, tw);
  at(glowSprite('#ff3322', 6), 0, 126, 0, tw);
  return G;
}

// ================= SKY (night, above the clouds) =================
export function buildSky(root) {
  const G = at(new THREE.Group(), 0, 0, 0, root);
  // cloud deck: a big faceted sheet with puffy tops
  const N = 140, S = 9000, g = new THREE.PlaneGeometry(S, S, N, N).rotateX(-Math.PI / 2), p = g.attributes.position, R = rng(17);
  const hills = Array.from({ length: 160 }, () => [(R() - 0.5) * S, (R() - 0.5) * S, 120 + R() * 260, 30 + R() * 90]);
  for (let i = 0; i < p.count; i++) {
    const x = p.getX(i), z = p.getZ(i); let y = 0;
    for (const [hx, hz, r, h] of hills) { const d = Math.hypot(x - hx, z - hz) / r; if (d < 1) y += h * (1 - d * d) ** 2; }
    y += 18 * Math.sin(x * 0.004 + z * 0.002) + 12 * Math.sin(z * 0.006 - x * 0.003);
    p.setY(i, y);
  }
  g.computeVertexNormals();
  const deck = at(mesh(g, mat('#8a9bb8', { rough: 1 }), { cast: false }), 0, -420, 0, G);
  // stars
  const sp = [], sr = rng(3);
  for (let i = 0; i < 1600; i++) { const a = sr() * Math.PI * 2, e = 0.05 + sr() * 1.45, r = 7000; sp.push(Math.cos(a) * Math.cos(e) * r, Math.sin(e) * r, Math.sin(a) * Math.cos(e) * r); }
  const sg = new THREE.BufferGeometry(); sg.setAttribute('position', new THREE.Float32BufferAttribute(sp, 3));
  const stars = new THREE.Points(sg, new THREE.PointsMaterial({ color: '#dfe8ff', size: 2.2, sizeAttenuation: false, fog: false, transparent: true, opacity: 0.85 }));
  stars.userData.noAO = true; G.add(stars);
  const moon = at(glowSprite('#f4f1e2', 900), -2600, 2100, -4200, G);
  const moonDisc = at(new THREE.Sprite(new THREE.SpriteMaterial({ color: '#fbf8ec', fog: false })), -2600, 2100, -4200, G); moonDisc.scale.set(150, 150, 1); moonDisc.userData.noAO = true;
  return { G, deck, stars };
}

// ================= OCEAN =================
// Height field shared by the surface mesh and anything that floats on it. State: amplitude scale and wind direction.
export const SEA = { amp: 1, chop: 1, dir: 0.3 };
const WAVES = [ // [wavelength m, amplitude m, direction offset rad, phase]
  [90, 1.1, 0.0, 0.0], [57, 0.7, 0.35, 1.3], [33, 0.38, -0.5, 2.1], [21, 0.22, 0.9, 0.7], [13, 0.12, -1.1, 4.2], [8, 0.06, 0.4, 1.9]];
export function seaH(x, z, t) {
  let y = 0;
  for (const [L, A, d, ph] of WAVES) {
    const k = (2 * Math.PI) / L, w = Math.sqrt(9.81 * k), a = SEA.dir + d;
    y += A * (L < 30 ? SEA.chop : 1) * Math.sin(k * (Math.cos(a) * x + Math.sin(a) * z) - w * t + ph);
  }
  return y * SEA.amp;
}
export function buildOcean(scene) {
  const N = 150, S = 420;
  const g = new THREE.PlaneGeometry(S, S, N, N).rotateX(-Math.PI / 2).toNonIndexed();
  const col = new Float32Array(g.attributes.position.count * 3); g.setAttribute('color', new THREE.BufferAttribute(col, 3));
  const m = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.32, metalness: 0.05, flatShading: true, side: THREE.DoubleSide });
  const O = mesh(g, m, { cast: false, receive: true }); scene.add(O);
  const base = g.attributes.position.array.slice();
  const cBase = new THREE.Color(), cFoam = new THREE.Color(), tmp = new THREE.Color();
  O.userData.update = (cx, cz, t, { color = '#1f4d63', foam = '#dfe9ee', foamAt = 1.1, far = 1 } = {}) => {
    const step = S / N, ox = Math.round(cx / step) * step, oz = Math.round(cz / step) * step;
    O.position.set(ox, 0, oz);
    cBase.set(color); cFoam.set(foam);
    const p = g.attributes.position.array;
    for (let i = 0; i < p.length; i += 3) {
      const x = base[i] + ox, z = base[i + 2] + oz, h = seaH(x, z, t);
      p[i + 1] = h;
      const f = clamp((h / SEA.amp - foamAt) / 0.5) * (SEA.amp > 0.9 ? 1 : 0.4);
      tmp.copy(cBase).lerp(cFoam, f * 0.85); tmp.multiplyScalar(0.85 + 0.15 * clamp(h / (SEA.amp * 1.5) + 0.5));
      col[i] = tmp.r; col[i + 1] = tmp.g; col[i + 2] = tmp.b;
    }
    g.attributes.position.needsUpdate = true; g.attributes.color.needsUpdate = true;
  };
  return O;
}
// rigid body riding the waves: heave from the average, pitch and roll from the slopes
export function float(obj, x, z, yaw, t, L = 60, B = 14, draft = 0) {
  const c = Math.cos(yaw), s = Math.sin(yaw);
  const pt = (f, r) => seaH(x + s * f + c * r, z + c * f - s * r, t);
  const bow = pt(L / 2, 0), stern = pt(-L / 2, 0), port = pt(0, B / 2), stbd = pt(0, -B / 2);
  obj.position.set(x, (bow + stern + port + stbd) / 4 - draft, z);
  obj.rotation.set(0, 0, 0); obj.rotateY(yaw);
  obj.rotateX(-Math.atan2(bow - stern, L)); obj.rotateZ(Math.atan2(port - stbd, B));
  return { bow, stern };
}

// loft between two outlines (same vertex count): used for hulls
function loft(top, bottom, yTop, yBot) {
  const pos = [], n = top.length;
  for (let i = 0; i < n; i++) { const j = (i + 1) % n; const a = [top[i][0], yTop, top[i][1]], b = [top[j][0], yTop, top[j][1]], c = [bottom[i][0], yBot, bottom[i][1]], d = [bottom[j][0], yBot, bottom[j][1]]; pos.push(...a, ...c, ...b, ...b, ...c, ...d); }
  for (let i = 1; i < n - 1; i++) { pos.push(top[0][0], yTop, top[0][1], top[i + 1][0], yTop, top[i + 1][1], top[i][0], yTop, top[i][1]); pos.push(bottom[0][0], yBot, bottom[0][1], bottom[i][0], yBot, bottom[i][1], bottom[i + 1][0], yBot, bottom[i + 1][1]); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.computeVertexNormals(); return g;
}
const hullOutline = (L, B, k = 1) => { const o = []; for (let i = 0; i <= 10; i++) { const f = i / 10; o.push([B / 2 * k * (f < 0.6 ? 1 : Math.cos((f - 0.6) / 0.4 * Math.PI / 2)), -L / 2 + f * L]); } const r = o.map(([x, z]) => [-x, z]).reverse(); return [...o, ...r.slice(1, -1), [-B / 2 * k, -L / 2]].filter((p, i, a) => i === 0 || p[0] !== a[i - 1][0] || p[1] !== a[i - 1][1]); };

// ship facing +z. kind: 'navy' (grey) or 'survey' (orange and white, with a stern A-frame and a towed-sonar winch)
export function makeShip(kind = 'navy') {
  const S = new THREE.Group(), L = kind === 'navy' ? 70 : 64, B = 13;
  const hullC = kind === 'navy' ? '#6f7880' : '#d4572b', top = kind === 'navy' ? '#8c959c' : '#f2f0ea';
  const outT = hullOutline(L, B), outB = hullOutline(L * 0.92, B * 0.6);
  at(mesh(loft(outT, outB, 4, -3.5), sm(hullC, 0.6)), 0, 0, 0, S);
  at(mesh(loft(hullOutline(L * 0.995, B * 0.995), hullOutline(L * 0.95, B * 0.9), 0.7, -0.4), sm('#7a2b22', 0.7)), 0, 0, 0, S); // boot-top band
  at(mesh(new THREE.ShapeGeometry(new THREE.Shape(outT.map(([x, z]) => new THREE.Vector2(x, -z)))).rotateX(-Math.PI / 2), sm('#5d6468', 0.8)), 0, 4.02, 0, S);
  // superstructure
  const zSup = kind === 'navy' ? 8 : 14;
  at(mesh(rbox(B * 0.8, 4.2, 18, 0.3), sm(top, 0.55)), 0, 6.1, zSup, S);
  at(mesh(rbox(B * 0.7, 3.2, 10, 0.3), sm(top, 0.55)), 0, 9.8, zSup + 2, S);
  at(mesh(box(B * 0.72, 1.0, 0.2), sm('#1b2530', 0.2, { metal: 0.3 })), 0, 10.2, zSup + 7.05, S); // bridge windows
  for (const s of [-1, 1]) at(mesh(box(2.6, 0.25, 2), sm(top, 0.55)), s * (B * 0.35 + 1.3), 9.6, zSup + 5.5, S); // bridge wings
  const mast = at(mesh(cyl(0.25, 0.3, 9, 8), sm('#d8d8d8', 0.5)), 0, 15.8, zSup + 1, S);
  at(mesh(box(4, 0.25, 0.25), sm('#d8d8d8', 0.5)), 0, 18, zSup + 1, S);
  at(mesh(cyl(1.2, 1.2, 0.5, 12), sm('#e6e6e6', 0.4)), 0, 19.8, zSup + 1, S); // radar dome base
  if (kind === 'navy') {
    at(mesh(cyl(1.6, 2.0, 5, 10), sm('#5f676e', 0.6)), 0, 10.5, zSup - 7, S); // funnel
    at(mesh(rbox(5, 1.2, 6, 0.2), sm('#7b848b', 0.6)), 0, 4.6, -24, S); // helideck hangar edge
    at(mesh(box(3, 1, 1), sm('#6b737a', 0.6)), 0, 5, 28, S);
  } else {
    at(mesh(cyl(1.4, 1.6, 4, 10), sm('#2a2a2a', 0.6)), 2.5, 13.5, zSup - 5, S);
    const af = at(new THREE.Group(), 0, 4, -L / 2 + 2, S); // stern A-frame
    for (const s of [-1, 1]) { const leg = at(mesh(box(0.6, 9, 0.6), sm('#e7b520', 0.5)), s * 4, 4.2, -1.4, af); leg.rotation.x = 0.3; }
    at(mesh(box(8.6, 0.7, 0.7), sm('#e7b520', 0.5)), 0, 8.4, -2.7, af);
    at(mesh(cyl(1.4, 1.4, 4, 14), sm('#3b4046', 0.6)), 0, 1.2, 6, af).rotation.z = Math.PI / 2; // winch drum
  }
  // nav lights
  at(glowSprite('#ff3333', 2.2), B * 0.45, 9.6, zSup + 6, S); at(glowSprite('#33ff77', 2.2), -B * 0.45, 9.6, zSup + 6, S); at(glowSprite('#ffffff', 2.4), 0, 20.6, zSup + 1, S);
  S.userData.L = L; S.userData.B = B;
  return S;
}

// ================= SPACE =================
export function buildSpace(root) {
  const G = at(new THREE.Group(), 0, 0, 0, root);
  const R = 60;
  const globe = at(mesh(new THREE.SphereGeometry(R, 96, 64), new THREE.MeshStandardMaterial({ map: makeGlobeTex(), roughness: 0.85, metalness: 0 }), { cast: false, receive: false }), 0, 0, 0, G);
  const atmo = at(mesh(new THREE.SphereGeometry(R * 1.04, 64, 48), new THREE.MeshBasicMaterial({ color: '#8fc8ff', transparent: true, opacity: 0.22, side: THREE.BackSide, depthWrite: false, blending: THREE.AdditiveBlending }), { cast: false, receive: false }), 0, 0, 0, G); atmo.userData.noAO = true;
  // stars
  const sp = [], sr = rng(9);
  for (let i = 0; i < 2600; i++) { const u = sr() * 2 - 1, a = sr() * Math.PI * 2, r = 2500; sp.push(Math.sqrt(1 - u * u) * Math.cos(a) * r, u * r, Math.sqrt(1 - u * u) * Math.sin(a) * r); }
  const sg = new THREE.BufferGeometry(); sg.setAttribute('position', new THREE.Float32BufferAttribute(sp, 3));
  const stars = new THREE.Points(sg, new THREE.PointsMaterial({ color: '#e8eeff', size: 1.8, sizeAttenuation: false, transparent: true, opacity: 0.9 })); stars.userData.noAO = true; G.add(stars);
  // geostationary satellite over 64.5°E (drawn much closer than real scale)
  const satPos = lonLatToVec(PLACES.SAT[0], PLACES.SAT[1], R * 1.55);
  const sat = at(new THREE.Group(), satPos.x, satPos.y, satPos.z, G);
  sat.lookAt(0, 0, 0);
  const gold = sm('#c99a3a', 0.35, { metal: 0.8 }), panel = new THREE.MeshStandardMaterial({ color: '#1d2f5c', roughness: 0.3, metalness: 0.4, emissive: '#0b1430', emissiveIntensity: 0.4 });
  at(mesh(rbox(1.6, 1.6, 2.0, 0.08), gold), 0, 0, 0, sat);
  for (const s of [-1, 1]) {
    at(mesh(cyl(0.06, 0.06, 1.4, 6), sm('#bbbbbb', 0.4, { metal: 0.6 })), s * 1.5, 0, 0, sat).rotation.z = Math.PI / 2;
    const pnl = at(mesh(box(4.2, 0.05, 1.5), panel), s * 4.3, 0, 0, sat);
    for (let k = -1; k <= 1; k++) at(mesh(box(0.04, 0.06, 1.52), sm('#c0c0c0', 0.4, { metal: 0.6 }), { cast: false }), s * 4.3 + k * 1.4, 0, 0, sat);
  }
  const dish = at(mesh(new THREE.SphereGeometry(1.1, 18, 8, 0, Math.PI * 2, 0, 0.9), dblSide(sm('#e8e8e8', 0.4))), 0, 0, 1.6, sat); dish.rotation.x = -Math.PI / 2;
  // ping rings: expanding shells from the satellite toward the Earth
  const ringTex = (() => { const c = document.createElement('canvas'); c.width = c.height = 256; const g = c.getContext('2d'); const gr = g.createRadialGradient(128, 128, 108, 128, 128, 127); gr.addColorStop(0, 'rgba(255,255,255,0)'); gr.addColorStop(0.55, 'rgba(255,255,255,0.95)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = gr; g.fillRect(0, 0, 256, 256); return new THREE.CanvasTexture(c); })();
  const pings = Array.from({ length: 7 }, () => { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: ringTex, color: '#8fd6ff', transparent: true, depthWrite: false, blending: THREE.AdditiveBlending })); s.userData.noAO = true; G.add(s); return s; });
  // arcs on the globe (glowing lines just above the surface)
  const arcs = ARCS.map((ang, i) => {
    const pts = []; for (let k = 0; k <= 90; k++) { const b = (55 + (95 * k) / 90) * Math.PI / 180, a = ang * Math.PI / 180, p1 = 0; const lat = Math.asin(Math.cos(a) * 0 + Math.sin(a) * Math.cos(b)) * 180 / Math.PI; const lon = PLACES.SAT[0] + Math.atan2(Math.sin(b) * Math.sin(a), Math.cos(a)) * 180 / Math.PI; pts.push(lonLatToVec(lon, lat, R * 1.004)); }
    const ln = new THREE.Line(new THREE.BufferGeometry().setFromPoints(pts), new THREE.LineBasicMaterial({ color: i === 6 ? '#ff6a5c' : '#9fe0ff', transparent: true, opacity: 0 }));
    ln.userData.noAO = true; G.add(ln); return ln;
  });
  return { G, globe, sat, satPos, pings, arcs, R };
}
const dblSide = m => { m.side = THREE.DoubleSide; return m; };

// ================= UNDERWATER =================
export function buildUnder(root) {
  const G = at(new THREE.Group(), 0, 0, 0, root);
  const N = 120, S = 700, g = new THREE.PlaneGeometry(S, S, N, N).rotateX(-Math.PI / 2), p = g.attributes.position, R = rng(41);
  const bumps = Array.from({ length: 90 }, () => [(R() - 0.5) * S, (R() - 0.5) * S, 20 + R() * 70, -3 + R() * 12]);
  for (let i = 0; i < p.count; i++) { const x = p.getX(i), z = p.getZ(i); let y = 0; for (const [bx, bz, r, h] of bumps) { const d = Math.hypot(x - bx, z - bz) / r; if (d < 1) y += h * (1 - d * d) ** 2; } y += 1.2 * Math.sin(x * 0.05) * Math.sin(z * 0.04); p.setY(i, y); }
  g.computeVertexNormals();
  const floorMat = new THREE.MeshStandardMaterial({ color: '#4a5a5e', roughness: 1, flatShading: true });
  const floor = at(mesh(g, floorMat, { cast: false }), 0, -60, 0, G);
  const floorH = (x, z) => { let y = 0; for (const [bx, bz, r, h] of bumps) { const d = Math.hypot(x - bx, z - bz) / r; if (d < 1) y += h * (1 - d * d) ** 2; } return -60 + y + 1.2 * Math.sin(x * 0.05) * Math.sin(z * 0.04); };
  // rocks
  for (let i = 0; i < 70; i++) { const x = (R() - 0.5) * 300, z = (R() - 0.5) * 300, r = 0.4 + R() * 1.6; const rk = at(mesh(new THREE.IcosahedronGeometry(r, 0), mat('#3d4a4d', { rough: 1 })), x, floorH(x, z) + r * 0.3, z, G); rk.rotation.set(R() * 3, R() * 3, R() * 3); }
  // towed sonar vehicle (towfish), facing +z
  const fish = at(new THREE.Group(), 0, 0, 0, G);
  const yel = sm('#e8b21c', 0.45);
  const bodyG = new THREE.CapsuleGeometry(0.55, 4.2, 6, 14); bodyG.rotateX(Math.PI / 2);
  at(mesh(bodyG, yel), 0, 0, 0, fish);
  for (const s of [-1, 1]) at(mesh(box(1.8, 0.08, 0.8), yel), s * 0.9, 0, -1.8, fish);
  at(mesh(box(0.08, 1.4, 0.8), yel), 0, 0.6, -1.8, fish);
  for (const s of [-1, 1]) at(mesh(box(0.06, 0.25, 2.6), sm('#222', 0.4)), s * 0.56, -0.15, 0.4, fish); // transducers
  at(glowSprite('#ffffff', 1.4), 0, -0.3, 2.6, fish);
  const cable = at(mesh(cyl(0.05, 0.05, 1, 6), sm('#1a1a1a', 0.5)), 0, 0, 0, G);
  // sonar fan beams (one each side) and the imaged swath they leave behind
  const beamMat = new THREE.MeshBasicMaterial({ color: '#7fe8ff', transparent: true, opacity: 0.12, side: THREE.DoubleSide, depthWrite: false, blending: THREE.AdditiveBlending });
  const beams = [-1, 1].map(s => { const sh = new THREE.Shape(); sh.moveTo(0, 0); sh.lineTo(s * 70, -1); sh.lineTo(s * 70, -2.5); sh.closePath(); const b = at(mesh(new THREE.ShapeGeometry(sh), beamMat, { cast: false, receive: false }), 0, 0, 0, fish); b.userData.noAO = true; b.rotation.x = 0; return b; });
  const swathMat = new THREE.MeshBasicMaterial({ color: '#79d9e8', transparent: true, opacity: 0.0, depthWrite: false, blending: THREE.AdditiveBlending });
  const swath = at(mesh(new THREE.PlaneGeometry(1, 1).rotateX(-Math.PI / 2), swathMat, { cast: false, receive: false }), 0, 0, 0, G); swath.userData.noAO = true;
  // marine snow
  const ms = [], mr = rng(8); for (let i = 0; i < 3200; i++) ms.push((mr() - 0.5) * 120, -mr() * 70, (mr() - 0.5) * 120);
  const mg2 = new THREE.BufferGeometry(); mg2.setAttribute('position', new THREE.Float32BufferAttribute(ms, 3));
  const snow = new THREE.Points(mg2, new THREE.PointsMaterial({ color: '#d6eef2', size: 0.16, transparent: true, opacity: 0.7, depthWrite: false, map: (() => { const c = document.createElement('canvas'); c.width = c.height = 64; const g = c.getContext('2d'); const gr = g.createRadialGradient(32, 32, 0, 32, 32, 32); gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(0.45, 'rgba(255,255,255,0.6)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = gr; g.fillRect(0, 0, 64, 64); return new THREE.CanvasTexture(c); })() })); snow.userData.noAO = true; G.add(snow);
  // light shafts from the surface
  const shaftTex = (() => { const c = document.createElement('canvas'); c.width = 64; c.height = 256; const g2 = c.getContext('2d'); const gr = g2.createLinearGradient(0, 0, 0, 256); gr.addColorStop(0, 'rgba(255,255,255,0.7)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); g2.fillStyle = gr; g2.fillRect(0, 0, 64, 256); const gx = g2.createLinearGradient(0, 0, 64, 0); gx.addColorStop(0, 'rgba(0,0,0,1)'); gx.addColorStop(0.5, 'rgba(0,0,0,0)'); gx.addColorStop(1, 'rgba(0,0,0,1)'); g2.globalCompositeOperation = 'destination-out'; g2.fillStyle = gx; g2.fillRect(0, 0, 64, 256); return new THREE.CanvasTexture(c); })();
  const shafts = [];
  for (let i = 0; i < 9; i++) { const s = at(mesh(new THREE.PlaneGeometry(3 + mr() * 4, 46), new THREE.MeshBasicMaterial({ map: shaftTex, color: '#9fd7e6', transparent: true, opacity: 0.16, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide }), { cast: false, receive: false }), (mr() - 0.5) * 30, -22, (mr() - 0.5) * 30, G); s.rotation.set(0.12 * (mr() - 0.5), mr() * 3, 0.2 * (mr() - 0.5)); s.userData.noAO = true; shafts.push(s); }
  // sonar ping ring on the seabed
  const ring = at(mesh(new THREE.RingGeometry(0.96, 1, 96).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ color: '#8ff0ff', transparent: true, opacity: 0, depthWrite: false, blending: THREE.AdditiveBlending }), { cast: false, receive: false }), 0, 0, 0, G); ring.userData.noAO = true;
  return { G, fish, cable, beams, swath, snow, shafts, ring, floorH };
}

// ================= BEACH (Saint-André, Réunion) =================
export function buildBeach(root) {
  const G = at(new THREE.Group(), 0, 0, 0, root);
  // the beach slopes down toward -z into the sea; shoreline near z = 0
  const N = 110, S = 260, g = new THREE.PlaneGeometry(S, S, N, N).rotateX(-Math.PI / 2), p = g.attributes.position, R = rng(13);
  const groundH = (x, z) => { // gently sloping black-pebble beach, rising to a grassy back-shore
    const beach = 0.045 * z + 0.25 * Math.sin(x * 0.08) * clamp(z / 10 + 0.5);
    const back = clamp((z - 38) / 25) ** 2 * 7;
    return beach + back + 0.08 * Math.sin(x * 1.3 + z * 0.7) * clamp(z / 4);
  };
  for (let i = 0; i < p.count; i++) p.setY(i, groundH(p.getX(i), p.getZ(i)));
  g.computeVertexNormals();
  const cols = new Float32Array(p.count * 3), cc = new THREE.Color();
  for (let i = 0; i < p.count; i++) { const z = p.getZ(i), y = p.getY(i); const wet = clamp(1 - (z + 2) / 6); cc.set(z > 40 ? '#4f6b34' : '#3a3633').lerp(new THREE.Color('#25221f'), wet * 0.7); if (z > 30 && z <= 40) cc.lerp(new THREE.Color('#5b5a3a'), (z - 30) / 10); cols[i * 3] = cc.r; cols[i * 3 + 1] = cc.g; cols[i * 3 + 2] = cc.b; }
  g.setAttribute('color', new THREE.BufferAttribute(cols, 3));
  at(mesh(g, new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.95, flatShading: true })), 0, 0, 40, G).userData.ground = true;
  const H = (x, z) => groundH(x, z - 40);
  // pebbles
  const pg = new THREE.IcosahedronGeometry(1, 0), pn = 900, im = new THREE.InstancedMesh(pg, mat('#2c2a29', { rough: 0.75 }), pn), m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler();
  for (let i = 0; i < pn; i++) { const x = (R() - 0.5) * 90, z = R() * 34 + 37, s = 0.04 + R() * 0.12; e.set(R() * 3, R() * 3, R() * 3); q.setFromEuler(e); m4.compose(V(x, H(x, z) + s * 0.25, z), q, V(s * 1.3, s * 0.7, s)); im.setMatrixAt(i, m4); }
  im.receiveShadow = true; im.castShadow = true; G.add(im);
  // casuarina-like trees and a few palms on the back-shore
  const trunkM = sm('#5a4636', 0.9), leafM = mat('#3f6a3a', { rough: 0.9 }), palmLeaf = mat('#4f7d3c', { rough: 0.85 });
  for (let i = 0; i < 26; i++) {
    const x = -70 + i * 5.6 + (R() - 0.5) * 3, z = 82 + R() * 18, y = H(x, z);
    if (R() < 0.6) { const h = 8 + R() * 5; at(mesh(cyl(0.18, 0.3, h, 6), trunkM), x, y + h / 2, z, G); for (let k = 0; k < 3; k++) { const c = at(mesh(new THREE.ConeGeometry(2.6 - k * 0.6, 3.6, 7), leafM), x, y + h - 1.5 + k * 1.8, z, G); c.rotation.y = R() * 3; } }
    else { const h = 7 + R() * 4, tr = at(new THREE.Group(), x, y, z, G); const lean = (R() - 0.5) * 0.4; tr.rotation.z = lean; at(mesh(cyl(0.16, 0.24, h, 6), trunkM), 0, h / 2, 0, tr); for (let k = 0; k < 7; k++) { const lf = at(new THREE.Group(), 0, h, 0, tr); lf.rotation.y = (k / 7) * Math.PI * 2; const l = at(mesh(box(0.7, 0.06, 3.6), palmLeaf), 0, -0.6, 1.7, lf); l.rotation.x = 0.55; } }
  }
  // mountains behind (Piton des Neiges massif, much simplified)
  const mtM = mat('#3e5a3a', { rough: 1 }), mtF = mat('#5b6f4c', { rough: 1 });
  for (let i = 0; i < 9; i++) { const x = -260 + i * 70 + (R() - 0.5) * 40, z = 420 + R() * 160, h = 120 + R() * 200, r = 140 + R() * 90; const m = at(mesh(new THREE.ConeGeometry(r, h, 7, 2), i % 2 ? mtM : mtF, { cast: false }), x, h / 2 - 10, z, G); m.rotation.y = R() * 3; m.scale.z = 0.7; }
  // the flaperon: a long tapered wedge, white, fouled with goose barnacles, one corner broken off
  const fl = at(new THREE.Group(), 0, 0, 0, G);
  const shp = new THREE.Shape(); shp.moveTo(-1.35, 0.45); shp.lineTo(1.35, 0.32); shp.lineTo(1.35, -0.42); shp.lineTo(1.0, -0.55); shp.lineTo(0.85, -0.42); shp.lineTo(-1.35, -0.5); shp.closePath();
  const flG = new THREE.ExtrudeGeometry(shp, { depth: 0.16, bevelEnabled: true, bevelThickness: 0.03, bevelSize: 0.03, bevelSegments: 1 });
  flG.translate(0, 0, -0.08); flG.rotateX(-Math.PI / 2);
  // taper the trailing edge: thin toward +z (local)
  { const pp = flG.attributes.position; const B0 = -0.11; for (let i = 0; i < pp.count; i++) { const zz = pp.getZ(i); const k = clamp((zz + 0.5) / 1.0); pp.setY(i, B0 + (pp.getY(i) - B0) * lerp(1.0, 0.3, k)); } flG.computeVertexNormals(); }
  at(mesh(flG, sm('#e7e3d8', 0.6)), 0, 0, 0, fl);
  const topY = (x, z) => -0.11 + 0.22 * lerp(1.0, 0.3, clamp((z + 0.5) / 1.0));
  const barn = new THREE.InstancedMesh(new THREE.SphereGeometry(0.024, 7, 5), sm('#6f665c', 0.75), 140);
  for (let i = 0; i < 140; i++) { const x = -1.3 + R() * 1.6 + (R() < 0.3 ? R() * 0.9 : 0), z = -0.42 + R() * 0.8; e.set(0, R() * 3, 0); q.setFromEuler(e); m4.compose(V(x, topY(x, z) + 0.006, z), q, V(1.25, 0.42, 0.8)); barn.setMatrixAt(i, m4); }
  fl.add(barn); barn.castShadow = true;
  const barnTop = new THREE.InstancedMesh(new THREE.SphereGeometry(0.022, 6, 4), sm('#d2c9bb', 0.6), 90);
  for (let i = 0; i < 90; i++) { const x = -1.3 + R() * 1.4, z = -0.42 + R() * 0.8; m4.compose(V(x, topY(x, z) + 0.012, z), q.identity(), V(0.8, 0.35, 0.8)); barnTop.setMatrixAt(i, m4); }
  fl.add(barnTop);
  fl.userData.bottom = -0.11;
  // swash foam: thin translucent sheets that run up the slope and drain back
  const foamTex = (() => { const c = document.createElement('canvas'); c.width = 512; c.height = 128; const g2 = c.getContext('2d'); for (let i = 0; i < 900; i++) { g2.fillStyle = `rgba(255,255,255,${0.2 + R() * 0.6})`; const x = R() * 512, y = R() * 128 * (R() < 0.6 ? 0.25 : 1); g2.beginPath(); g2.ellipse(x, y, 2 + R() * 9, 1 + R() * 3, 0, 0, 7); g2.fill(); } const t = new THREE.CanvasTexture(c); t.wrapS = THREE.RepeatWrapping; return t; })();
  const swash = [0, 1, 2].map(i => { const m = at(mesh(new THREE.PlaneGeometry(120, 7, 60, 4).rotateX(-Math.PI / 2), new THREE.MeshStandardMaterial({ map: foamTex, color: '#ffffff', transparent: true, opacity: 0.5, depthWrite: false, roughness: 0.4 }), { cast: false, receive: false }), 0, 0, 0, G); m.userData.noAO = true; m.renderOrder = 2; return m; });
  const waterSheet = at(mesh(new THREE.PlaneGeometry(120, 18, 60, 6).rotateX(-Math.PI / 2), new THREE.MeshStandardMaterial({ color: '#2f6c7a', transparent: true, opacity: 0.55, roughness: 0.15, depthWrite: false }), { cast: false, receive: true }), 0, 0, 0, G);
  waterSheet.userData.noAO = true;
  return { G, H, flaperon: fl, swash, waterSheet };
}

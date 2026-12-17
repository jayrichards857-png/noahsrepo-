// Sets for "The Serum Run" (Alaska, January-February 1925): Front Street in Nome with the hospital, a hospital ward,
// the winter trail through the interior (spruce, a roadhouse, the telegraph line), the railway depot at Nenana with the
// train, the frozen Norton Sound, Central Park in New York (December 1925) with Balto's statue, and a stylized map of
// Alaska. Each set is its own group, shown one at a time, and exports the height of its walkable ground.
import { THREE, rng, V, mat, mesh, box, cyl, rbox, at, mergeGeometries, shade } from './engine.js';
import { makeHusky, dogSit } from './husky.js';

const sm = (c, rough = 0.85, extra = {}) => mat(c, { rough, flat: false, ...extra });
const fl = (c, rough = 0.9) => mat(c, { rough, flat: true });
const glow = (c, ei = 1.5) => mat(c, { emissive: c, ei, flat: false });
const hash2 = (i, j) => { const h = Math.sin(i * 127.1 + j * 311.7) * 43758.5453; return h - Math.floor(h); };
export const vnoise = (x, z) => { const i = Math.floor(x), j = Math.floor(z), fx = x - i, fz = z - j, u = fx * fx * (3 - 2 * fx), v = fz * fz * (3 - 2 * fz);
  return (hash2(i, j) * (1 - u) + hash2(i + 1, j) * u) * (1 - v) + (hash2(i, j + 1) * (1 - u) + hash2(i + 1, j + 1) * u) * v; };
const sstep = (a, b, x) => { const k = Math.min(1, Math.max(0, (x - a) / (b - a))); return k * k * (3 - 2 * k); };

function canvasTex(w, h, draw, rep = [1, 1]) { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rep[0], rep[1]); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t; }
const texMat = (t, rough = 0.9, extra = {}) => new THREE.MeshStandardMaterial({ map: t, roughness: rough, ...extra });
const speck = (g, w, h, n, cols, r, smin = 1, smax = 3) => { for (let i = 0; i < n; i++) { g.fillStyle = cols[Math.floor(r() * cols.length)]; const s = smin + r() * (smax - smin); g.fillRect(r() * w, r() * h, s, s); } };
function terrainMesh(cx, cz, w, d, sx, sz, hf, cf, rough = 0.95) {
  const g = new THREE.PlaneGeometry(w, d, sx, sz); g.rotateX(-Math.PI / 2); const p = g.attributes.position, col = new Float32Array(p.count * 3);
  for (let i = 0; i < p.count; i++) { const x = p.getX(i) + cx, z = p.getZ(i) + cz, h = hf(x, z); p.setXYZ(i, x, h, z); const c = cf(x, z, h); col[i * 3] = c.r; col[i * 3 + 1] = c.g; col[i * 3 + 2] = c.b; }
  g.setAttribute('color', new THREE.BufferAttribute(col, 3)); g.computeVertexNormals();
  return mesh(g, new THREE.MeshStandardMaterial({ vertexColors: true, roughness: rough, flatShading: true }), { cast: false });
}
const C = hex => new THREE.Color(hex);
const mix = (a, b, k) => a.clone().lerp(b, Math.min(1, Math.max(0, k)));
function scatter(parent, geo, material, n, fn, { cast = true, receive = true } = {}) {
  const im = new THREE.InstancedMesh(geo, material, n), o = new THREE.Object3D(); let k = 0;
  for (let i = 0; i < n * 4 && k < n; i++) { o.position.set(0, 0, 0); o.rotation.set(0, 0, 0); o.scale.set(1, 1, 1); if (fn(i, o) === false) continue; o.updateMatrix(); im.setMatrixAt(k++, o.matrix); }
  im.count = k; im.castShadow = cast; im.receiveShadow = receive; parent.add(im); return im;
}
const G = (geo, x, y, z, rx = 0, ry = 0, rz = 0, s = null) => { const g = geo.clone(); if (s) g.scale(...s); if (rx) g.rotateX(rx); if (rz) g.rotateZ(rz); if (ry) g.rotateY(ry); g.translate(x, y, z); return g; };
const colored = (geo, hex) => { const g = geo.index ? geo.toNonIndexed() : geo.clone(); const c = C(hex), n = g.attributes.position.count, a = new Float32Array(n * 3); for (let i = 0; i < n; i++) a.set([c.r, c.g, c.b], i * 3); g.setAttribute('color', new THREE.BufferAttribute(a, 3)); if (g.attributes.uv) g.deleteAttribute('uv'); return g; };
const vcMat = (rough = 0.9) => new THREE.MeshStandardMaterial({ vertexColors: true, roughness: rough, flatShading: true });
function lineMesh(points, r, material, sides = 4) { const curve = new THREE.CatmullRomCurve3(points); return mesh(new THREE.TubeGeometry(curve, Math.max(4, points.length * 3), r, sides, false), material, { cast: false }); }

export const TEX = {};
function makeTextures() {
  const r = rng(1925);
  // weathered painted clapboard (Nome's frame buildings) and bare logs (roadhouses)
  TEX.clap = canvasTex(256, 256, (g, w, h) => { g.fillStyle = '#d8d0c4'; g.fillRect(0, 0, w, h);
    for (let y = 0; y < h; y += 16) { const v = r(); g.fillStyle = `rgba(255,250,240,${0.05 + v * 0.1})`; g.fillRect(0, y, w, 13); g.fillStyle = 'rgba(40,30,20,0.35)'; g.fillRect(0, y + 13, w, 3); }
    speck(g, w, h, 900, ['rgba(60,46,32,0.18)', 'rgba(255,255,255,0.08)'], r, 1, 3); }, [2, 2]);
  TEX.logs = canvasTex(256, 256, (g, w, h) => { for (let y = 0; y < h; y += 32) { const v = r(); const gr = g.createLinearGradient(0, y, 0, y + 32); gr.addColorStop(0, `rgb(${70 + v * 20},${52 + v * 14},${36 + v * 10})`); gr.addColorStop(0.5, `rgb(${118 + v * 24},${88 + v * 18},${58 + v * 12})`); gr.addColorStop(1, `rgb(${56 + v * 16},${42 + v * 12},${28 + v * 8})`); g.fillStyle = gr; g.fillRect(0, y, w, 32); }
    speck(g, w, h, 600, ['rgba(30,20,12,0.3)'], r, 1, 4); }, [3, 2]);
  TEX.planks = canvasTex(256, 256, (g, w, h) => { for (let x = 0; x < w; x += 32) { const v = r(); g.fillStyle = `rgb(${110 + v * 30},${82 + v * 22},${54 + v * 14})`; g.fillRect(x, 0, 31, h); g.fillStyle = 'rgba(20,14,8,0.5)'; g.fillRect(x + 31, 0, 1, h);
      for (let y = 0; y < h; y += 96 + r() * 60) g.fillRect(x, y, 31, 1); } speck(g, w, h, 500, ['rgba(30,20,12,0.25)'], r, 1, 3); }, [3, 3]);
  // packed snow with sled tracks and boot prints
  TEX.snow = canvasTex(512, 512, (g, w, h) => { g.fillStyle = '#e6ebf0'; g.fillRect(0, 0, w, h);
    speck(g, w, h, 4000, ['rgba(160,175,195,0.18)', 'rgba(255,255,255,0.5)', 'rgba(190,200,215,0.2)'], r, 1, 4);
    g.strokeStyle = 'rgba(150,160,175,0.35)'; for (let k = 0; k < 9; k++) { const y = 80 + r() * 350; g.lineWidth = 3 + r() * 5; g.beginPath(); g.moveTo(0, y); for (let x = 0; x <= w; x += 32) g.lineTo(x, y + Math.sin(x / 70 + k) * 6); g.stroke(); } }, [8, 2]);
  TEX.wardwall = canvasTex(256, 256, (g, w, h) => { g.fillStyle = '#d6d0c0'; g.fillRect(0, 0, w, h); for (let x = 0; x < w; x += 20) { g.fillStyle = 'rgba(60,50,40,0.18)'; g.fillRect(x, 0, 2, h); } speck(g, w, h, 700, ['rgba(80,70,50,0.1)', 'rgba(255,255,255,0.1)'], r, 1, 3); }, [3, 1]);
  TEX.floor = canvasTex(256, 256, (g, w, h) => { for (let y = 0; y < h; y += 24) { const v = r(); g.fillStyle = `rgb(${120 + v * 30},${86 + v * 20},${56 + v * 14})`; g.fillRect(0, y, w, 23); g.fillStyle = 'rgba(30,20,10,0.5)'; g.fillRect(0, y + 23, w, 1); } speck(g, w, h, 500, ['rgba(30,20,12,0.25)'], r, 1, 3); }, [3, 3]);
  const signTex = (txt, bg = '#2a2a26', fg = '#ece2c6', wpx = 1024) => canvasTex(wpx, 160, (g, w, h) => { g.fillStyle = bg; g.fillRect(0, 0, w, h); g.strokeStyle = fg; g.lineWidth = 6; g.strokeRect(10, 10, w - 20, h - 20);
    g.font = '700 84px "Playfair Display"'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = fg; g.fillText(txt, w / 2, h / 2 + 6); });
  TEX.signs = { hosp: signTex('HOSPITAL', '#ece4d0', '#3a2a22'), store: signTex('GENERAL STORE'), hotel: signTex('HOTEL', '#3a2a22'), hard: signTex('HARDWARE', '#2e3a30'), bakery: signTex('BAKERY', '#4a2a22'), drug: signTex('DRUG STORE', '#2a2e3a'),
    nenana: signTex('NENANA', '#ece4d0', '#2a2a2a', 768), road: signTex('ROADHOUSE', '#3a2a1e', '#e8dcc0', 768) };
  TEX.plaque = canvasTex(256, 128, (g, w, h) => { g.fillStyle = '#4a3a22'; g.fillRect(0, 0, w, h); g.strokeStyle = '#c8a860'; g.lineWidth = 4; g.strokeRect(6, 6, w - 12, h - 12); g.font = '700 34px "Playfair Display"'; g.textAlign = 'center'; g.fillStyle = '#d8b870'; g.fillText('BALTO', w / 2, 52); g.font = '600 16px "Playfair Display"'; g.fillText('1925', w / 2, 86); });
}

// ================= PROPS =================
// a basket sled: two long runners with upturned front ends, stanchions, a slatted bed, side rails and a driving bow
// (handlebar) at the back. Origin on the ground under the middle, faces +z. userData.bar: the handlebar grips (local).
export function makeSled({ load = true, serum = true } = {}) {
  const g = new THREE.Group(), wood = sm('#8a6a44', 0.7), dk = sm('#5a4430', 0.75), canvas = sm('#b8aa88', 0.95), rope = sm('#6a5a3a', 0.9);
  for (const s of [-1, 1]) {
    at(mesh(box(0.06, 0.05, 3.05), dk), 0.3 * s, 0.025, -0.325, g);                                       // runner
    for (let i = 0; i < 4; i++) { const a = (i + 0.5) / 4 * Math.PI / 2; at(mesh(box(0.06, 0.05, 0.14), dk), 0.3 * s, 0.025 + Math.sin(a) * 0.32, 1.2 + Math.sin(a) * 0.02 + (1 - Math.cos(a)) * 0.04 + i * 0.07, g).rotation.x = -a; }
    for (const z of [-1.0, -0.35, 0.3, 0.9]) at(mesh(box(0.04, 0.36, 0.04), wood), 0.3 * s, 0.22, z, g);   // stanchions
    at(mesh(box(0.04, 0.04, 2.1), wood), 0.3 * s, 0.62, -0.05, g);                                       // side rail
    at(mesh(box(0.04, 0.62, 0.04), wood), 0.3 * s, 0.68, -1.18, g).rotation.x = 0.12;                     // handlebar upright
    at(mesh(box(0.12, 0.02, 0.36), sm('#3a2e24', 0.9)), 0.3 * s, 0.06, -1.64, g);                        // footboard on the runner tail
  }
  at(mesh(box(0.62, 0.04, 2.1), wood), 0, 0.4, -0.05, g);                                                 // bed
  at(mesh(cyl(0.025, 0.025, 0.66, 6), wood), 0, 1.0, -1.22, g).rotation.z = Math.PI / 2;                  // handlebar grip
  at(mesh(box(0.66, 0.04, 0.04), wood), 0, 0.42, 1.08, g);                                                // brush bow
  const L = new THREE.Group(); g.add(L);
  if (load) { at(mesh(rbox(0.52, 0.24, 1.1, 0.08), canvas), 0, 0.54, -0.25, L); for (const z of [-0.6, -0.2, 0.2]) at(mesh(box(0.54, 0.02, 0.03), rope, { cast: false }), 0, 0.665, z, L); }
  const pkg = new THREE.Group(); at(mesh(cyl(0.16, 0.16, 0.5, 10), sm('#d0c4a0', 0.95)), 0, 0, 0, pkg).rotation.z = Math.PI / 2;
  for (const x of [-0.15, 0.0, 0.15]) at(mesh(cyl(0.165, 0.165, 0.025, 10), rope, { cast: false }), x, 0, 0, pkg).rotation.z = Math.PI / 2;
  at(pkg, 0, 0.83, -0.55, g); pkg.rotation.y = Math.PI / 2; pkg.visible = serum;   // lashed lengthwise on top of the load, behind the handlebar
  g.userData = { bar: [V(-0.26, 1.0, -1.22), V(0.26, 1.0, -1.22)], pkg, load: L, stand: V(0, 0.08, -1.66) };
  return g;
}
// the serum package on its own (canvas-wrapped cylinder, about 20 lb), held by the scene
export function makePackage() { const pkg = new THREE.Group(); const rope = sm('#6a5a3a', 0.9);
  at(mesh(cyl(0.16, 0.16, 0.5, 10), sm('#d0c4a0', 0.95)), 0, 0, 0, pkg).rotation.z = Math.PI / 2;
  for (const x of [-0.15, 0.0, 0.15]) at(mesh(cyl(0.165, 0.165, 0.025, 10), rope, { cast: false }), x, 0, 0, pkg).rotation.z = Math.PI / 2; return pkg; }
// a doctor's syringe and a small vial
export function makeSyringe() { const g = new THREE.Group(); at(mesh(cyl(0.012, 0.012, 0.12, 8), mat('#d8e4ec', { rough: 0.1, metal: 0.3 })), 0, 0, 0, g); at(mesh(cyl(0.002, 0.002, 0.05, 4), sm('#c0c0c0', 0.2, { metal: 0.9 })), 0, 0.085, 0, g); at(mesh(cyl(0.004, 0.004, 0.04, 4), sm('#c0c0c0', 0.3, { metal: 0.8 })), 0, -0.08, 0, g); return g; }
// a spruce: stacked cones with snow on each tier (vertex colours, merged)
function spruceGeo(h = 6, r = 1.3, snow = 0.6) { const parts = [colored(G(cyl(0.12, 0.16, h * 0.25, 5), 0, h * 0.12, 0), '#3a2a1e')];
  const tiers = 4; for (let i = 0; i < tiers; i++) { const k = i / tiers, rr = r * (1 - k * 0.72), hh = h * 0.36, y = h * 0.18 + k * h * 0.68;
    parts.push(colored(G(new THREE.ConeGeometry(rr, hh, 6), 0, y + hh / 2, 0, 0, i * 0.5), i % 2 ? '#24382a' : '#2a4030'));
    parts.push(colored(G(new THREE.ConeGeometry(rr * 0.82, hh * 0.38, 6), 0, y + hh * 0.66, 0, 0, i * 0.5 + 0.3), snow > 0.5 ? '#e4eaf0' : '#b8c4cc')); }
  return mergeGeometries(parts); }
// a telegraph pole with a cross-arm
function poleGeo() { return mergeGeometries([colored(G(cyl(0.09, 0.12, 6.5, 6), 0, 3.25, 0), '#4a3a2a'), colored(G(box(1.4, 0.12, 0.12), 0, 6.1, 0), '#4a3a2a'), colored(G(box(0.1, 0.12, 0.1), -0.55, 6.22, 0), '#3a5a4a'), colored(G(box(0.1, 0.12, 0.1), 0.55, 6.22, 0), '#3a5a4a')]); }

// a frame building with a false front: body w x h x d, facade at local z = 0 facing +z
function falseFront(g, { w = 8, h = 5, d = 9, color = '#8a7a64', front = 1.6, sign = null, door = 'center', upper = true, snowy = true, lit = null, glassM }) {
  const wallM = texMat(TEX.clap, 0.9, { color: C(color) }), trimM = sm(shade(color, -0.18), 0.8), roofM = sm('#3a3632', 0.9), snowM = fl('#e8edf2', 0.95);
  const B = new THREE.Group(); g.add(B);
  at(mesh(box(w, h, d), wallM), 0, h / 2, -d / 2, B);
  // gable roof behind the false front, snow on it
  const roof = new THREE.Shape(); roof.moveTo(-w / 2 - 0.2, 0); roof.lineTo(0, w * 0.28); roof.lineTo(w / 2 + 0.2, 0); roof.closePath();
  const rg = new THREE.ExtrudeGeometry(roof, { depth: d - 0.6, bevelEnabled: false }); rg.translate(0, 0, -d + 0.1);
  at(mesh(rg, roofM), 0, h, 0, B); if (snowy) { const sg = rg.clone(); sg.scale(1.0, 1.0, 1.0); at(mesh(sg, snowM, { cast: false }), 0, h + 0.07, 0, B); }
  // false front parapet and cornice
  at(mesh(box(w + 0.1, front, 0.18), wallM), 0, h + front / 2, 0.05, B);
  at(mesh(box(w + 0.5, 0.22, 0.4), trimM), 0, h + front, 0.12, B);
  at(mesh(box(w + 0.5, 0.06, 0.42), snowM, { cast: false }), 0, h + front + 0.14, 0.12, B);
  for (const s of [-1, 1]) at(mesh(box(0.22, h + front, 0.24), trimM), (w / 2 + 0.02) * s, (h + front) / 2, 0.12, B);
  if (sign) { const sgm = mesh(new THREE.PlaneGeometry(Math.min(w - 1, 6.4), 1.0), texMat(TEX.signs[sign], 0.8), { cast: false }); at(sgm, 0, h + front * 0.45, 0.16, B); }
  // ground-floor: door and shop windows; upper floor: sash windows
  const gm = glassM;
  const dx = door === 'center' ? 0 : door === 'left' ? -w / 2 + 1.3 : w / 2 - 1.3;
  at(mesh(box(1.1, 2.2, 0.08), sm('#3a2a20', 0.8)), dx, 1.1, 0.04, B);
  at(mesh(box(1.3, 0.14, 0.14), trimM), dx, 2.28, 0.08, B);
  for (const x of [-w / 2 + 1.4, w / 2 - 1.4]) if (Math.abs(x - dx) > 1.5) { at(mesh(box(1.6, 1.5, 0.06), gm, { cast: false }), x, 1.45, 0.04, B); at(mesh(box(1.8, 0.12, 0.14), trimM), x, 2.26, 0.08, B); at(mesh(box(1.8, 0.1, 0.18), trimM), x, 0.66, 0.08, B); }
  if (upper && h > 4.2) for (let i = 0; i < Math.max(2, Math.floor(w / 2.6)); i++) { const n = Math.max(2, Math.floor(w / 2.6)), x = (i - (n - 1) / 2) * (w / n);
    at(mesh(box(0.8, 1.15, 0.06), gm, { cast: false }), x, h - 1.4, 0.04, B); at(mesh(box(1.0, 0.1, 0.14), trimM), x, h - 0.78, 0.08, B); at(mesh(box(1.0, 0.08, 0.16), snowM, { cast: false }), x, h - 2.0, 0.1, B); }
  // snow banked against the front
  for (const [a, b] of [[-w / 2 - 0.2, dx - 0.9], [dx + 0.9, w / 2 + 0.2]]) if (b - a > 0.4) at(mesh(rbox(b - a, 0.35, 0.7, 0.15), snowM, { cast: false }), (a + b) / 2, 0.02, 0.4, B).scale.y = 0.7;
  return B;
}

// ================= SETS =================
export const S = {};
export const H = {};

// ---------- NOME, 1925: Front Street ----------
// Front Street runs along x (street |z| < 5). The north row of buildings has facades at z = 6 facing -z... (south),
// the south row facades at z = -6 facing +z. The hospital stands on the north side at x = 6. South of the street the
// shore and the frozen Bering Sea; north, the rest of the town and low white hills. Ground y = 0.
export const HOSP = V(6, 0, 6);   // hospital door (on the north facade, facing -z)
function buildNome(scene) {
  const g = new THREE.Group(); scene.add(g); S.nome = g; g.visible = false; H.nome = () => 0;
  const glassM = mat('#ffcf88', { emissive: '#ffb860', ei: 0, rough: 0.3, flat: false }); g.userData.glass = glassM;
  const street = mesh(new THREE.PlaneGeometry(400, 12), texMat(TEX.snow, 0.95, { color: C('#e2e6ec') }), { cast: false }); street.rotation.x = -Math.PI / 2; street.position.y = 0.005; g.add(street);
  // ground: snowy terrain beyond the street, hills to the north, the flat sea ice to the south
  const hf = (x, z) => z > 8 ? Math.max(0, (z - 60) * 0.06) * (0.6 + vnoise(x / 60, z / 60)) + vnoise(x / 18, z / 18) * 0.4 * sstep(8, 20, z) : z < -30 ? -0.3 : -0.3 * sstep(-12, -30, z);
  g.add(terrainMesh(0, 0, 1600, 1600, 120, 120, hf, (x, z, h) => mix(C('#dfe6ee'), C('#f2f5f8'), vnoise(x / 9, z / 9) * 0.7 + (z < -30 ? 0.2 : 0))));
  // hills
  for (let i = 0; i < 14; i++) { const r = rng(300 + i); const hm = mesh(new THREE.SphereGeometry(1, 9, 6), fl(i % 2 ? '#e8edf2' : '#dde4ec'), { cast: false }); hm.scale.set(90 + r() * 120, 30 + r() * 40, 70 + r() * 60); hm.position.set(-700 + i * 110 + r() * 40, -12, 380 + r() * 260); g.add(hm); }
  // Front Street: the north row (facing -z) and the south row (facing +z)
  const cols = ['#9a8468', '#7a6a58', '#8a5a48', '#6a7078', '#a89478', '#7a6450', '#8c7c6a', '#5e6a60'];
  const north = [[-46, 9, 5.5, 'hotel'], [-36, 8, 4.5, null], [-27, 7, 5.2, 'bakery'], [-18.5, 8, 4.0, null], [-9, 9, 5.6, 'store'], [6, 12, 6.2, 'hosp'], [19, 8, 4.4, 'drug'], [28, 7, 5.0, null], [37, 9, 4.2, 'hard'], [47, 8, 5.4, null]];
  const south = [[-44, 8, 4.4, null], [-34, 9, 5.4, 'hard'], [-23, 8, 4.2, null], [-13, 8, 5.0, 'hotel'], [-3, 9, 4.4, null], [8, 8, 5.6, 'store'], [18, 9, 4.0, null], [28, 8, 5.2, 'bakery'], [38, 9, 4.6, null], [48, 8, 4.0, null]];
  const R = rng(77);
  north.forEach(([x, w, h, sign], i) => { const b = falseFront(g, { w, h, d: 10, color: sign === 'hosp' ? '#cfc6b4' : cols[i % cols.length], sign, door: sign === 'hosp' ? 'center' : ['left', 'center', 'right'][i % 3], glassM }); b.position.set(x, 0, 6); b.rotation.y = Math.PI; });
  south.forEach(([x, w, h, sign], i) => { const b = falseFront(g, { w, h, d: 9, color: cols[(i + 3) % cols.length], sign, door: ['center', 'right', 'left'][i % 3], glassM }); b.position.set(x, 0, -6); });
  // a boardwalk in front of each row, half buried in snow
  for (const z of [5.2, -5.2]) { const bw = mesh(box(104, 0.12, 1.4), texMat(TEX.planks, 0.9, { color: C('#b8a890') }), { cast: false }); bw.position.set(0, -0.062, z); g.add(bw); }
  // lanterns beside doors (glow at night)
  const lamps = []; const lampM = mat('#ffd28a', { emissive: '#ffb860', ei: 0, flat: false });
  for (const [x, z] of [[2.4, 5.6], [9.6, 5.6], [-9, 5.6], [19, 5.6], [-13, -5.6], [8, -5.6], [28, -5.6], [-27, 5.6], [37, 5.6]]) { const l = new THREE.Group(); at(mesh(box(0.22, 0.32, 0.22), lampM, { cast: false }), 0, 2.7, 0, l); at(mesh(box(0.3, 0.06, 0.3), sm('#1a1816', 0.5)), 0, 2.9, 0, l); at(mesh(box(0.05, 0.05, 0.4), sm('#1a1816', 0.5)), 0, 2.85, Math.sign(z) * 0.2, l); l.position.set(x, 0, z); g.add(l); lamps.push(l); }
  g.userData.lamps = lamps; g.userData.lampM = lampM;
  // the rest of the town: low plain blocks with snowy roofs, chimneys, the odd church steeple
  const blk = [], roofs = [];
  for (let i = 0; i < 260; i++) { const x = (R() - 0.5) * 520, z = R() < 0.55 ? 14 + R() * 220 : -16 - R() * 8; if (Math.abs(z) < 14 && Math.abs(x) < 56) continue; if (z < 0 && Math.abs(x) < 56) continue;
    const w = 5 + R() * 7, d = 6 + R() * 6, h = 3 + R() * 4; blk.push(colored(G(box(w, h, d), x, h / 2, z, 0, (R() - 0.5) * 0.1), cols[i % cols.length])); roofs.push(colored(G(box(w + 0.3, 0.3, d + 0.3), x, h + 0.15, z, 0, 0), '#e6ebf0'));
    if (R() < 0.3) blk.push(colored(G(box(0.5, 1.2, 0.5), x + w * 0.25, h + 0.6, z, 0, 0), '#5a4a40')); }
  for (const [x, z] of [[-70, 60], [90, 120]]) { blk.push(colored(G(box(6, 7, 11), x, 3.5, z), '#e0dccf')); blk.push(colored(G(box(2.6, 7, 2.6), x, 10.5, z + 5), '#e0dccf')); blk.push(colored(G(new THREE.ConeGeometry(2.1, 5, 4), x, 16.5, z + 5, 0, Math.PI / 4), '#4a4440')); }
  g.add(mesh(mergeGeometries(blk), vcMat(), { cast: true })); g.add(mesh(mergeGeometries(roofs), vcMat(), { cast: false }));
  // poles and wires along the street
  const pg = poleGeo(); scatter(g, pg, vcMat(), 12, (i, o) => { o.position.set(-55 + i * 10, 0, -4.6); });
  // pressure ridges on the sea ice offshore
  const iR = rng(9); scatter(g, new THREE.DodecahedronGeometry(1, 0), fl('#d4e0ea'), 160, (i, o) => { o.position.set((iR() - 0.5) * 700, -0.4, -60 - iR() * 300); o.scale.set(1 + iR() * 3, 0.6 + iR() * 1.6, 1 + iR() * 2); o.rotation.set(iR() * 3, iR() * 3, iR() * 3); }, { cast: false });
  return g;
}

// ---------- THE WARD ----------
// A small ward in Nome's hospital: room x in [-3.2, 3.2], z in [-2.6, 2.6], floor y = 0, back wall at z = -2.6 with a window.
export const BED = V(-1.0, 0, -0.9);   // the child's bed: along z, the pillow at -z
function buildWard(scene) {
  const g = new THREE.Group(); scene.add(g); S.ward = g; g.visible = false; H.ward = () => 0;
  const wall = texMat(TEX.wardwall, 0.9), wood = sm('#7a5a3c', 0.7), iron = sm('#e8e4dc', 0.5, { metal: 0.3 }), linen = sm('#ece8e0', 0.95), blanket = sm('#6a4a3a', 0.95), dark = sm('#2a2622', 0.6);
  const floor = mesh(new THREE.PlaneGeometry(6.4, 5.2), texMat(TEX.floor, 0.85)); floor.rotation.x = -Math.PI / 2; g.add(floor);
  at(mesh(box(6.4, 3.2, 0.1), wall), 0, 1.6, -2.65, g); at(mesh(box(0.1, 3.2, 5.2), wall), -3.25, 1.6, 0, g); at(mesh(box(0.1, 3.2, 5.2), wall), 3.25, 1.6, 0, g);
  at(mesh(box(6.4, 0.1, 5.2), sm('#cfc8b8', 0.9)), 0, 3.2, 0, g);
  at(mesh(box(6.4, 0.16, 0.04), wood), 0, 0.08, -2.58, g); at(mesh(box(0.04, 0.16, 5.2), wood), -3.18, 0.08, 0, g);
  // window in the back wall: night or morning light outside (winMat)
  const winMat = mat('#2a3a5a', { emissive: '#2a3a5a', ei: 1, flat: false }); g.userData.winMat = winMat;
  at(mesh(box(1.3, 1.5, 0.04), winMat, { cast: false }), 1.3, 1.75, -2.58, g);
  for (const [w, h, x, y] of [[1.5, 0.1, 1.3, 2.55], [1.5, 0.12, 1.3, 0.95], [0.08, 1.5, 0.6, 1.75], [0.08, 1.5, 2.0, 1.75], [1.3, 0.05, 1.3, 1.75], [0.05, 1.5, 1.3, 1.75]]) at(mesh(box(w, h, 0.1), wood), x, y, -2.55, g);
  at(mesh(box(1.5, 0.06, 0.2), wood), 1.3, 0.92, -2.48, g);
  // beds: iron frames, mattress, pillow, blanket
  const bed = (x, z, made = true) => { const b = new THREE.Group(); b.position.set(x, 0, z); g.add(b);
    for (const sz of [-1, 1]) { at(mesh(box(0.95, 0.06, 0.06), iron), 0, sz < 0 ? 0.95 : 0.7, sz * 1.0, b); for (const sx of [-1, 1]) at(mesh(cyl(0.025, 0.025, sz < 0 ? 1.0 : 0.75, 6), iron), sx * 0.46, (sz < 0 ? 1.0 : 0.75) / 2, sz * 1.0, b); }
    for (const sx of [-1, 1]) at(mesh(box(0.04, 0.06, 2.0), iron), sx * 0.46, 0.42, 0, b);
    at(mesh(rbox(0.9, 0.14, 1.95, 0.05), linen), 0, 0.5, 0, b);
    at(mesh(rbox(0.6, 0.1, 0.34, 0.05), linen), 0, 0.62, -0.75, b);
    if (made) at(mesh(rbox(0.94, 0.06, 1.3, 0.03), blanket), 0, 0.6, 0.3, b);
    return b; };
  bed(BED.x, BED.z, false); bed(2.0, -0.9, true);
  g.userData.blanket = at(mesh(rbox(0.94, 0.1, 1.25, 0.04), blanket), BED.x, 0.6, BED.z + 0.35, g);
  // a medicine cabinet with bottles, a table with a kerosene lamp, a stove with a pipe
  const cab = new THREE.Group(); cab.position.set(-2.4, 0, -2.38); g.add(cab);
  at(mesh(box(1.2, 1.8, 0.4), wood), 0, 0.9 + 0.3, 0, cab); at(mesh(box(1.1, 1.1, 0.02), mat('#b8c8d0', { rough: 0.05, metal: 0.2, opacity: 0.35 }), { cast: false }), 0, 1.5, 0.21, cab);
  const R = rng(4); for (let s = 0; s < 3; s++) for (let i = 0; i < 5; i++) if (R() < 0.6) at(mesh(cyl(0.04, 0.045, 0.16 + R() * 0.08, 8), mat(R() < 0.5 ? '#6a3a1e' : '#2a4a3a', { rough: 0.15 })), -0.4 + i * 0.2, 1.06 + s * 0.36 + 0.08, 0.02, cab);
  for (let s = 0; s < 3; s++) at(mesh(box(1.1, 0.03, 0.36), wood), 0, 1.0 + s * 0.36, 0, cab);
  const tbl = new THREE.Group(); tbl.position.set(0.15, 0, -1.9); g.add(tbl);
  at(mesh(box(0.9, 0.05, 0.6), wood), 0, 0.78, 0, tbl); for (const [x, z] of [[-0.4, -0.25], [0.4, -0.25], [-0.4, 0.25], [0.4, 0.25]]) at(mesh(box(0.05, 0.78, 0.05), wood), x, 0.39, z, tbl);
  at(mesh(cyl(0.08, 0.1, 0.12, 8), sm('#8a6a30', 0.3, { metal: 0.6 })), 0.15, 0.87, 0, tbl); g.userData.lampGlass = at(mesh(cyl(0.06, 0.08, 0.2, 8), mat('#ffe0a0', { emissive: '#ffc070', ei: 1.5, flat: false })), 0.15, 1.03, 0, tbl);
  at(mesh(box(0.22, 0.04, 0.16), sm('#e0d8c8', 0.9)), -0.2, 0.82, 0.05, tbl);   // a chart
  const stove = new THREE.Group(); stove.position.set(2.7, 0, 1.6); g.add(stove); at(mesh(cyl(0.3, 0.32, 0.8, 10), dark), 0, 0.45, 0, stove); at(mesh(cyl(0.07, 0.07, 2.4, 8), dark), 0, 2.0, 0, stove);
  at(mesh(box(0.18, 0.12, 0.02), mat('#ff8a30', { emissive: '#ff6a10', ei: 1.2 }), { cast: false }), 0, 0.4, 0.31, stove);
  const chair = new THREE.Group(); chair.position.set(-1.0 + 1.0, 0, -0.45); chair.rotation.y = Math.PI / 2; g.add(chair); at(mesh(box(0.45, 0.05, 0.45), wood), 0, 0.46, 0, chair); for (const [x, z] of [[-0.2, -0.2], [0.2, -0.2], [-0.2, 0.2], [0.2, 0.2]]) at(mesh(box(0.04, 0.46, 0.04), wood), x, 0.23, z, chair); at(mesh(box(0.45, 0.5, 0.04), wood), 0, 0.72, 0.21, chair);
  g.userData.chair = chair;
  return g;
}

// ---------- THE TRAIL: the winter trail through the interior ----------
// The trail runs along x near z = 0 (packed, flat); low hills either side, spruce, a log roadhouse at (-7, 0, -11),
// the telegraph line along z = 9. Heights from trailH.
export const trailH = (x, z) => { const f = sstep(5, 22, Math.abs(z)); return (vnoise(x / 45, z / 45) * 6 + vnoise(x / 13, z / 13) * 1.2 - 2.4) * f + (z > 60 ? (z - 60) * 0.05 : 0) + (z < -80 ? (-80 - z) * 0.04 : 0) + 0.25 * vnoise(x / 30, 0.5) - 0.12; };
function buildTrail(scene) {
  const g = new THREE.Group(); scene.add(g); S.trail = g; g.visible = false; H.trail = trailH;
  g.add(terrainMesh(0, 0, 1400, 1400, 140, 140, trailH, (x, z, h) => mix(mix(C('#dfe6ee'), C('#f4f6f9'), vnoise(x / 7, z / 7)), C('#cfd8e2'), Math.abs(z) < 2.2 ? 0.35 : 0)));
  const R = rng(51);
  // spruce forest (thicker away from the trail)
  const trees = scatter(g, spruceGeo(6, 1.4, 1), vcMat(), 1500, (i, o) => { const x = (R() - 0.5) * 700, z = (R() - 0.5) * 700; if (Math.abs(z) < 9 + R() * 8 || (Math.abs(x + 7) < 14 && z < -2 && z > -24)) return false;
    if (vnoise(x / 40 + 3, z / 40) < 0.35) return false; const s = 0.6 + R() * 0.9; o.position.set(x, trailH(x, z) - 0.2, z); o.scale.set(s, s * (0.9 + R() * 0.4), s); o.rotation.y = R() * 6; });
  g.userData.trees = trees;
  // the telegraph line on its poles, wires sagging between them
  const poles = []; for (let x = -300; x <= 300; x += 36) poles.push(V(x, trailH(x, 9), 9));
  scatter(g, poleGeo(), vcMat(), poles.length, (i, o) => { if (i >= poles.length) return false; o.position.copy(poles[i]); o.rotation.z = (hash2(i, 2) - 0.5) * 0.08; });
  const wm = sm('#2a2a2a', 0.6); for (const off of [-0.55, 0.55]) for (let i = 0; i < poles.length - 1; i++) { const a = poles[i].clone().add(V(0, 6.28, off)), b = poles[i + 1].clone().add(V(0, 6.28, off)); const m = a.clone().lerp(b, 0.5); m.y -= 0.8; g.add(lineMesh([a, m, b], 0.015, wm, 3)); }
  // the roadhouse: a low log cabin with a snowy roof, a lit window, a stovepipe
  const rh = new THREE.Group(); rh.position.set(-7, trailH(-7, -11), -11); g.add(rh); g.userData.roadhouse = rh;
  const logM = texMat(TEX.logs, 0.9);
  at(mesh(box(9, 3, 6), logM), 0, 1.5, 0, rh);
  const roof = new THREE.Shape(); roof.moveTo(-3.4, 0); roof.lineTo(0, 1.8); roof.lineTo(3.4, 0); roof.closePath(); const rg = new THREE.ExtrudeGeometry(roof, { depth: 9.6, bevelEnabled: false }); rg.rotateY(Math.PI / 2); rg.translate(-4.8, 3, 0);
  at(mesh(rg, sm('#4a3a2a', 0.9)), 0, 0, 0, rh); const sg = rg.clone(); sg.translate(0, 0.1, 0); at(mesh(sg, fl('#e8edf2')), 0, 0, 0, rh);
  const winM = mat('#ffcf88', { emissive: '#ffb050', ei: 1.6, flat: false }); g.userData.rhWin = winM;
  for (const x of [-2.4, 2.4]) at(mesh(box(1.0, 0.9, 0.06), winM, { cast: false }), x, 1.7, 3.02, rh);
  at(mesh(box(1.1, 2.1, 0.08), sm('#3a2a1e', 0.8)), 0, 1.05, 3.02, rh);
  at(mesh(new THREE.PlaneGeometry(2.6, 0.5), texMat(TEX.signs.road, 0.8), { cast: false }), 0, 2.55, 3.06, rh);
  at(mesh(cyl(0.12, 0.12, 1.6, 8), sm('#1e1c1a', 0.6)), 2.6, 4.2, -1, rh);
  at(mesh(rbox(10, 0.5, 1.2, 0.2), fl('#e8edf2')), 0, 0.1, 3.4, rh);
  // a woodpile and a cache on stilts
  for (let i = 0; i < 8; i++) at(mesh(cyl(0.12, 0.12, 1.6, 6), logM), -5.4, 0.15 + Math.floor(i / 4) * 0.24, -1 + (i % 4) * 0.25 + (i >= 4 ? 0.12 : 0), rh).rotation.x = Math.PI / 2;
  const cache = new THREE.Group(); cache.position.set(5.5, 0, -2); rh.add(cache); for (const [x, z] of [[-0.7, -0.7], [0.7, -0.7], [-0.7, 0.7], [0.7, 0.7]]) at(mesh(cyl(0.1, 0.1, 2.2, 6), logM), x, 1.1, z, cache); at(mesh(box(1.8, 1.2, 1.8), logM), 0, 2.8, 0, cache); at(mesh(box(2.2, 0.2, 2.2), fl('#e8edf2')), 0, 3.5, 0, cache);
  // drifts along the trail
  scatter(g, new THREE.SphereGeometry(1, 8, 5), fl('#eef2f6'), 120, (i, o) => { const x = (R() - 0.5) * 500, z = (R() < 0.5 ? -1 : 1) * (3.2 + R() * 3); o.position.set(x, trailH(x, z) - 0.3, z); o.scale.set(2 + R() * 4, 0.5 + R() * 0.5, 0.8 + R()); }, { cast: false });
  return g;
}

// ---------- NENANA: the railway depot, 27 January 1925 ----------
// Rails along x at z = -6; a plank platform z in [-4.5, -2.5]; the depot building at x in [-17, -7], z in [-2.4, 3.6];
// an open snowy yard north of the platform where the team waits. The frozen Tanana River lies south (z < -25).
export const TRAIN_X = 0;   // the baggage car's door at x = 2
function makeTrain() { const g = new THREE.Group(), blk = sm('#1c1a18', 0.55, { metal: 0.4 }), red = sm('#6a2a22', 0.8), brass = sm('#b8963c', 0.3, { metal: 0.8 }), wood = sm('#4a3a2e', 0.8), wheelM = sm('#141210', 0.6, { metal: 0.5 });
  // locomotive (faces +x) at x 6..20
  const L = new THREE.Group(); L.position.x = 13; g.add(L);
  at(mesh(cyl(0.85, 0.85, 7, 14), blk), 1.0, 2.3, 0, L).rotation.z = Math.PI / 2;
  at(mesh(cyl(0.9, 0.9, 1.0, 14), sm('#2a2826', 0.6, { metal: 0.3 })), 4.6, 2.3, 0, L).rotation.z = Math.PI / 2;  // smokebox
  at(mesh(cyl(0.32, 0.24, 1.3, 10), blk), 4.4, 3.65, 0, L); at(mesh(cyl(0.42, 0.42, 0.18, 10), blk), 4.4, 4.33, 0, L);   // stack
  at(mesh(cyl(0.36, 0.42, 0.7, 10), brass), 1.6, 3.3, 0, L); at(mesh(cyl(0.26, 0.3, 0.5, 10), blk), -0.6, 3.2, 0, L);   // domes
  at(mesh(box(0.5, 0.5, 0.5), mat('#fff0c8', { emissive: '#ffe0a0', ei: 2.5 })), 5.2, 3.1, 0, L); g.userData.headlight = L.children[L.children.length - 1];
  at(mesh(box(2.6, 2.4, 2.8), blk), -3.4, 3.0, 0, L); at(mesh(box(3.0, 0.2, 3.1), blk), -3.4, 4.3, 0, L);       // cab
  for (const s of [-1, 1]) at(mesh(box(0.9, 0.8, 0.04), mat('#ffcf88', { emissive: '#ffb050', ei: 1.0 })), -3.1, 3.3, 1.41 * s, L);
  for (const x of [-1.4, 0.2, 1.8]) for (const s of [-1, 1]) { const w = at(mesh(cyl(0.75, 0.75, 0.16, 16), wheelM), x, 0.9, 0.8 * s, L); w.rotation.x = Math.PI / 2; }
  for (const s of [-1, 1]) { at(mesh(box(3.6, 0.1, 0.06), sm('#8a8a8a', 0.4, { metal: 0.8 })), 0.2, 0.9, 0.92 * s, L); at(mesh(cyl(0.38, 0.38, 0.14, 12), wheelM), 4.0, 0.5, 0.8 * s, L).rotation.x = Math.PI / 2; }
  const cc = new THREE.Shape(); cc.moveTo(0, -1.0); cc.lineTo(1.2, 0); cc.lineTo(0, 1.0); cc.closePath(); const cg = new THREE.ExtrudeGeometry(cc, { depth: 0.9, bevelEnabled: false }); cg.rotateX(-Math.PI / 2); cg.translate(5.1, 0.1, 0);
  at(mesh(cg, red), 0, 0, 0, L);                                                                              // pilot (cow-catcher)
  at(mesh(box(7.6, 0.3, 2.4), blk), 0.6, 1.4, 0, L);
  // tender
  const T = new THREE.Group(); T.position.x = 5; g.add(T); at(mesh(box(5, 2.2, 2.7), blk), 0, 2.0, 0, T); at(mesh(box(5.1, 0.3, 2.8), fl('#e8edf2')), 0, 3.15, 0, T);
  for (const x of [-1.6, 1.6]) for (const s of [-1, 1]) at(mesh(cyl(0.45, 0.45, 0.14, 12), wheelM), x, 0.5, 0.8 * s, T).rotation.x = Math.PI / 2;
  // the baggage car (door at x = 2 on the platform side, +z)
  const B = new THREE.Group(); B.position.x = -5; g.add(B); at(mesh(box(13, 3.0, 2.9), red), 0, 2.4, 0, B); at(mesh(box(13.4, 0.3, 3.2), sm('#2a2622', 0.8)), 0, 4.0, 0, B); at(mesh(box(13.4, 0.35, 3.25), fl('#e8edf2')), 0, 4.25, 0, B);
  at(mesh(box(1.6, 2.2, 0.06), mat('#ffcf88', { emissive: '#ffb050', ei: 1.1 })), 7, 2.2, 1.46, B);         // the open, lit door (world x = 2)
  for (const x of [-4.5, 4.5]) for (const s of [-1, 1]) for (const dx of [-0.8, 0.8]) at(mesh(cyl(0.45, 0.45, 0.14, 12), wheelM), x + dx, 0.5, 0.8 * s, B).rotation.x = Math.PI / 2;
  at(mesh(box(13, 0.4, 2.4), blk), 0, 0.95, 0, B);
  return g; }
function buildNenana(scene) {
  const g = new THREE.Group(); scene.add(g); S.nenana = g; g.visible = false; H.nenana = (x, z) => (z > -4.5 && z < -2.5 ? 0.3 : 0);
  const hf = (x, z) => z < -25 ? -1.2 : z < -9 ? -1.2 * sstep(-9, -25, z) : z > 40 ? (z - 40) * 0.08 * (0.5 + vnoise(x / 40, z / 40)) : 0;
  g.add(terrainMesh(0, 0, 1400, 1400, 120, 120, hf, (x, z) => mix(C('#e0e7ee'), C('#f3f6f9'), vnoise(x / 8, z / 8))));
  const yard = mesh(new THREE.PlaneGeometry(120, 12), texMat(TEX.snow, 0.95, { color: C('#e4e8ee') }), { cast: false }); yard.rotation.x = -Math.PI / 2; yard.position.set(0, 0.006, 3.5); g.add(yard);
  // track: ties and two rails, on a low bed
  const tieG = box(2.6, 0.12, 0.25); scatter(g, tieG, sm('#3a2e24', 0.9), 160, (i, o) => { o.position.set(-80 + i, 0.06, -6); }, { cast: false });
  for (const s of [-1, 1]) at(mesh(box(170, 0.1, 0.08), sm('#5a5856', 0.4, { metal: 0.7 })), 0, 0.17, -6 + 0.72 * s, g);
  // platform
  at(mesh(box(40, 0.3, 2.0), texMat(TEX.planks, 0.9, { color: C('#a89880') })), -2, 0.15, -3.5, g); at(mesh(box(40, 0.1, 2.0), fl('#e8edf2')), -2, 0.31, -3.5, g).scale.set(1, 1, 0.3);
  // the depot: two storeys, clapboard, a bay, the NENANA board
  const D = new THREE.Group(); D.position.set(-12, 0, 0.6); g.add(D); const glassM = mat('#ffcf88', { emissive: '#ffb050', ei: 1.4, flat: false }); g.userData.glass = glassM;
  const wallM = texMat(TEX.clap, 0.9, { color: C('#c8b48a') }), trim = sm('#5a3a28', 0.8);
  at(mesh(box(10, 5.6, 6), wallM), 0, 2.8, 0, D);
  const roof = new THREE.Shape(); roof.moveTo(-3.8, 0); roof.lineTo(0, 2.2); roof.lineTo(3.8, 0); roof.closePath(); const rg = new THREE.ExtrudeGeometry(roof, { depth: 10.8, bevelEnabled: false }); rg.rotateY(Math.PI / 2); rg.translate(-5.4, 5.6, 0);
  at(mesh(rg, sm('#4a2e26', 0.85)), 0, 0, 0, D); const sg = rg.clone(); sg.translate(0, 0.1, 0); at(mesh(sg, fl('#e8edf2')), 0, 0, 0, D);
  for (const x of [-3, 0, 3]) { at(mesh(box(1.0, 1.3, 0.06), glassM, { cast: false }), x, 1.6, -3.02, D); at(mesh(box(1.0, 1.1, 0.06), glassM, { cast: false }), x, 4.0, -3.02, D); at(mesh(box(1.0, 1.3, 0.06), glassM, { cast: false }), x, 1.6, 3.02, D); }
  at(mesh(new THREE.PlaneGeometry(3.6, 0.6), texMat(TEX.signs.nenana, 0.8), { cast: false }), 0, 3.0, -3.06, D).rotation.y = Math.PI;
  at(mesh(box(10.6, 0.2, 7.6), trim), 0, 2.4, -0.6, D);                                     // canopy over the platform side
  const lamps = []; for (const x of [-6, 2, 10]) { const l = new THREE.Group(); l.position.set(x, 0.3, -2.7); g.add(l); at(mesh(cyl(0.06, 0.08, 3.4, 6), sm('#1e1c1a', 0.5)), 0, 1.7, 0, l); at(mesh(box(0.3, 0.4, 0.3), mat('#ffd28a', { emissive: '#ffc070', ei: 1.0 }), { cast: false }), 0, 3.55, 0, l); lamps.push(l); }
  g.userData.lamps = lamps;
  const train = makeTrain(); train.position.set(0, 0.23, -6); g.add(train); g.userData.train = train;
  // spruce on the far bank and behind the town; a few cabins
  const R = rng(61); scatter(g, spruceGeo(7, 1.5, 1), vcMat(), 700, (i, o) => { const x = (R() - 0.5) * 700, z = R() < 0.5 ? -60 - R() * 300 : 30 + R() * 300; const s = 0.7 + R() * 0.8; o.position.set(x, hf(x, z), z); o.scale.set(s, s, s); o.rotation.y = R() * 6; });
  const cab = []; for (let i = 0; i < 26; i++) { const x = -70 + i * 5.5 + R() * 2, z = 16 + R() * 26; if (Math.abs(x + 12) < 9) continue; const w = 4 + R() * 3, h = 2.6 + R() * 1.5; cab.push(colored(G(box(w, h, 5), x, h / 2, z), R() < 0.5 ? '#6a4e36' : '#8a7458')); cab.push(colored(G(box(w + 0.4, 0.3, 5.4), x, h + 0.15, z), '#e8edf2')); }
  g.add(mesh(mergeGeometries(cab), vcMat()));
  return g;
}

// ---------- NORTON SOUND: the sea ice ----------
// A vast flat ice sheet at y = 0, jumbled pressure ridges, drifting snow, a dark open lead far off (z ~ -150).
function buildIce(scene) {
  const g = new THREE.Group(); scene.add(g); S.ice = g; g.visible = false; H.ice = () => 0;
  g.add(terrainMesh(0, 0, 3000, 3000, 150, 150, (x, z) => (vnoise(x / 6, z / 6) - 0.5) * 0.08, (x, z) => mix(mix(C('#d4dee8'), C('#eef3f7'), vnoise(x / 20, z / 20)), C('#bcccdc'), vnoise(x / 70 + 5, z / 70) * 0.5)));
  const lead = mesh(new THREE.PlaneGeometry(1600, 14), mat('#1a2630', { rough: 0.15, metal: 0.2 }), { cast: false }); lead.rotation.x = -Math.PI / 2; lead.rotation.z = 0.12; lead.position.set(0, 0.02, -160); g.add(lead); g.userData.lead = lead;
  const R = rng(71); const ridgeM = fl('#dbe6ef');
  // ridges: lines of tilted ice blocks
  for (let k = 0; k < 40; k++) { const cx = (R() - 0.5) * 800, cz = (R() - 0.5) * 700, a = R() * Math.PI, len = 20 + R() * 60; if (Math.abs(cz) < 14 && Math.abs(cx) < 260) continue;
    scatter(g, new THREE.BoxGeometry(1, 1, 1), ridgeM, Math.round(len * 1.2), (i, o) => { const u = (R() - 0.5) * len; o.position.set(cx + Math.cos(a) * u + (R() - 0.5) * 2, 0.2 + R() * 0.6, cz + Math.sin(a) * u + (R() - 0.5) * 2); o.rotation.set((R() - 0.5) * 1.2, R() * 3, (R() - 0.5) * 1.2); const s = 0.6 + R() * 1.8; o.scale.set(s * (1 + R()), s * (0.4 + R() * 0.8), s * 0.6); }); }
  // loose blocks near the route for scale
  scatter(g, new THREE.BoxGeometry(1, 1, 1), ridgeM, 90, (i, o) => { const x = (R() - 0.5) * 400, z = (R() < 0.5 ? -1 : 1) * (6 + R() * 30); o.position.set(x, 0.1, z); o.rotation.set((R() - 0.5) * 0.8, R() * 3, (R() - 0.5) * 0.8); const s = 0.3 + R() * 0.9; o.scale.set(s * 1.4, s * 0.6, s); });
  return g;
}

// ---------- CENTRAL PARK, 17 December 1925 ----------
// The statue on its rock at the origin; a path along x at z = 6; bare trees; Manhattan's skyline behind (z < -250).
export const STATUE = V(0, 0, -1.5);
function buildPark(scene) {
  const g = new THREE.Group(); scene.add(g); S.park = g; g.visible = false; H.park = () => 0;
  g.add(terrainMesh(0, 0, 1600, 1600, 100, 100, (x, z) => (vnoise(x / 30, z / 30) - 0.5) * 0.6 * sstep(10, 40, Math.hypot(x, z - 3)), (x, z) => mix(mix(C('#9aa48e'), C('#dfe4e6'), 0.55 + 0.35 * vnoise(x / 6, z / 6)), C('#6e7a62'), vnoise(x / 25, z / 25) * 0.3)));
  const path = mesh(new THREE.PlaneGeometry(200, 3.2), sm('#8a8680', 0.95), { cast: false }); path.rotation.x = -Math.PI / 2; path.position.set(0, 0.03, 6.2); g.add(path);
  // the rock outcrop and the bronze dog standing on it
  const R = rng(81); const rockParts = []; for (let i = 0; i < 9; i++) rockParts.push(G(new THREE.DodecahedronGeometry(1, 0), (R() - 0.5) * 1.6, 0.2 + R() * 0.3, (R() - 0.5) * 1.0, R(), R(), R(), [1.0 + R() * 0.5, 0.7 + R() * 0.4, 0.9 + R() * 0.4]));
  const rock = mesh(mergeGeometries(rockParts), fl('#7a7672', 0.95)); rock.position.copy(STATUE); g.add(rock);
  const top = mesh(box(1.5, 0.3, 1.0), fl('#7a7672')); top.position.set(STATUE.x, 1.05, STATUE.z); g.add(top);
  const bronze = makeHusky({ bronze: '#8a6840' }); bronze.root.scale.setScalar(1.6); bronze.root.position.set(STATUE.x, 1.2, STATUE.z); bronze.root.rotation.y = 0.5;
  bronze.neck.rotation.x = -0.15; bronze.head.rotation.y = -0.2; bronze.legs[0].hip.rotation.x = -0.25; bronze.legs[1].hip.rotation.x = 0.1; g.add(bronze.root); g.userData.statue = bronze;
  const pl = mesh(new THREE.PlaneGeometry(0.6, 0.3), texMat(TEX.plaque, 0.4, { metalness: 0.4 }), { cast: false }); pl.position.set(STATUE.x + 0.1, 0.55, STATUE.z + 1.05); pl.rotation.x = -0.25; g.add(pl);
  // bare trees
  const bark = sm('#3a3230', 0.9); const treeParts = [];
  const branch = (p, dir, len, r, depth) => { const e = p.clone().addScaledVector(dir, len); const c = cyl(r * 0.6, r, len, 5); const q = new THREE.Quaternion().setFromUnitVectors(V(0, 1, 0), dir); const m = new THREE.Matrix4().compose(p.clone().addScaledVector(dir, len / 2), q, V(1, 1, 1)); c.applyMatrix4(m); treeParts.push(c);
    if (depth > 0) for (let k = 0; k < 2 + (depth > 1 ? 1 : 0); k++) { const nd = dir.clone().add(V((R() - 0.5) * 1.3, 0.35 + R() * 0.3, (R() - 0.5) * 1.3)).normalize(); branch(e, nd, len * (0.55 + R() * 0.2), r * 0.6, depth - 1); } };
  branch(V(0, 0, 0), V(0, 1, 0), 3.2, 0.22, 3); const treeGeo = mergeGeometries(treeParts);
  scatter(g, treeGeo, bark, 70, (i, o) => { const x = (R() - 0.5) * 140, z = -10 - R() * 90 + (R() < 0.3 ? 30 + R() * 40 : 0); if (Math.hypot(x, z) < 9 || Math.abs(z - 6.2) < 4) return false; o.position.set(x, 0, z); const s = 1.2 + R() * 1.2; o.scale.set(s, s, s); o.rotation.y = R() * 6; });
  // lamp posts along the path, benches
  for (const x of [-12, 9, 30]) { at(mesh(cyl(0.07, 0.1, 3.6, 8), sm('#1e2220', 0.5, { metal: 0.4 })), x, 1.8, 8.2, g); at(mesh(cyl(0.22, 0.14, 0.5, 8), mat('#f0e8d0', { emissive: '#ffe8b0', ei: 0.3 })), x, 3.85, 8.2, g); }
  for (const x of [-7, 15]) { const b = new THREE.Group(); b.position.set(x, 0, 8.4); g.add(b); at(mesh(box(1.8, 0.06, 0.45), sm('#5a4430', 0.8)), 0, 0.45, 0, b); at(mesh(box(1.8, 0.4, 0.05), sm('#5a4430', 0.8)), 0, 0.75, 0.22, b); for (const s of [-1, 1]) at(mesh(box(0.06, 0.45, 0.45), sm('#1e2220', 0.5)), 0.8 * s, 0.22, 0, b); }
  // Manhattan beyond the trees: 1920s blocks, setbacks, a few towers (low detail)
  const bl = []; for (let i = 0; i < 260; i++) { const x = (R() - 0.5) * 1400, z = -260 - R() * 600; const w = 15 + R() * 30, d = 15 + R() * 30; let h = 20 + R() * 40; if (R() < 0.15) h += 40 + R() * 80;
    const col = ['#8a8278', '#a49a8a', '#7a7068', '#b0a490', '#6e6a66'][i % 5]; bl.push(colored(G(box(w, h, d), x, h / 2, z), col)); if (h > 70) { bl.push(colored(G(box(w * 0.65, h * 0.25, d * 0.65), x, h + h * 0.125, z), col)); if (R() < 0.4) bl.push(colored(G(new THREE.ConeGeometry(w * 0.2, h * 0.2, 4), x, h * 1.35, z, 0, Math.PI / 4), '#5a5650')); } }
  g.add(mesh(mergeGeometries(bl), vcMat(), { cast: false }));
  return g;
}

// ---------- THE MAP: Alaska (stylized, approximate) ----------
// 1 unit = 10 km. x east, -z north, centred near (-157, 63.5). Labels are pinned by the overlay.
const LON0 = -157, LAT0 = 63.5, KX = 111.32 * Math.cos(63.5 * Math.PI / 180) / 10, KZ = 11.1;
export const MAPLL = (lon, lat) => V((lon - LON0) * KX, 0, -(lat - LAT0) * KZ);
export const ROUTE_LL = [[-149.09, 64.56], [-149.9, 64.87], [-150.63, 65.0], [-151.4, 65.1], [-152.08, 65.17], [-153.3, 65.0], [-154.6, 64.93], [-155.49, 64.74], [-156.2, 64.73], [-156.93, 64.74], [-157.6, 64.73], [-158.1, 64.72], [-158.72, 64.33],
  [-159.6, 64.0], [-160.79, 63.87], [-161.05, 64.1], [-161.2, 64.33], [-161.7, 64.5], [-162.3, 64.68], [-162.7, 64.6], [-163.03, 64.54], [-163.7, 64.53], [-164.1, 64.52], [-164.75, 64.49], [-165.41, 64.5]];
export const TRAIN_LL = [[-149.9, 61.22], [-149.44, 61.58], [-150.1, 62.32], [-149.6, 63.0], [-148.9, 63.39], [-148.97, 63.86], [-149.09, 64.56]];
export const MAPPINS = { nome: MAPLL(-165.41, 64.5), anch: MAPLL(-149.9, 61.22), nenana: MAPLL(-149.09, 64.56), shak: MAPLL(-161.2, 64.33), golovin: MAPLL(-163.03, 64.54), sound: MAPLL(-162.4, 63.9), fair: MAPLL(-147.7, 64.84), mid: MAPLL(-158.4, 64.45) };
const COAST = [[-141, 69.65], [-143.5, 70.1], [-146, 70.2], [-148.5, 70.35], [-150.5, 70.45], [-152.3, 70.85], [-154, 70.9], [-156.6, 71.3], [-157.9, 70.85], [-159.5, 70.75], [-161.5, 70.3], [-163, 69.95], [-164.5, 69.0], [-166.2, 68.85], [-166.8, 68.35], [-165, 68.05], [-163.7, 67.65],
  [-162.6, 67.1], [-163.6, 66.6], [-162.0, 66.65], [-161.9, 66.3], [-163.8, 66.1], [-165, 66.2], [-166.2, 65.95], [-168.1, 65.6], [-167.0, 65.3], [-166.4, 65.25], [-166.6, 64.75], [-166.2, 64.6], [-165.41, 64.5], [-164.8, 64.47], [-164.0, 64.52], [-163.2, 64.52], [-162.6, 64.72], [-161.6, 64.95], [-161.15, 64.93],
  [-161.0, 64.6], [-161.2, 64.35], [-160.9, 64.0], [-160.8, 63.85], [-161.3, 63.5], [-162.2, 63.55], [-163.0, 63.05], [-164.4, 63.0], [-165.0, 62.5], [-165.8, 62.0], [-165.0, 61.4], [-166.1, 60.9], [-165.2, 60.5], [-164.0, 60.0], [-162.4, 59.9], [-162.0, 59.0], [-161.6, 58.6], [-160.0, 58.8], [-158.6, 58.7],
  [-157.2, 58.6], [-157.6, 57.6], [-158.6, 56.9], [-160.5, 55.8], [-162.6, 55.0], [-164.8, 54.4], [-163.0, 54.9], [-161.0, 55.4], [-158.6, 56.0], [-156.5, 57.0], [-155.0, 57.9], [-154.0, 58.6], [-153.2, 59.3], [-152.4, 60.0], [-151.6, 60.7], [-150.4, 61.25], [-149.8, 61.4], [-149.6, 61.1],
  [-151.2, 60.7], [-151.8, 59.8], [-151.9, 59.2], [-150.5, 59.4], [-149.4, 59.95], [-148.3, 60.3], [-147.0, 60.6], [-146.0, 60.85], [-145.0, 60.3], [-143.9, 60.0], [-142.0, 60.05], [-140.0, 59.75], [-139.6, 59.55], [-137.5, 58.9], [-136.3, 58.2], [-135.0, 57.0], [-133.5, 55.5], [-131.5, 54.8], [-130.0, 55.3],
  [-130.5, 56.1], [-132.0, 57.0], [-133.5, 58.5], [-135.5, 59.8], [-137.5, 59.4], [-139.0, 60.0], [-141, 60.3]];
const YUKON = [[-141, 64.8], [-143.5, 65.6], [-145.25, 66.56], [-148, 66.0], [-150.0, 65.6], [-152.08, 65.17], [-153.5, 64.95], [-155.49, 64.74], [-156.93, 64.74], [-158.1, 64.72], [-158.72, 64.33], [-159.5, 63.2], [-160.4, 62.6], [-162.0, 62.1], [-163.5, 62.3], [-164.5, 62.7]];
const TANANA = [[-143.0, 63.3], [-145.5, 64.1], [-147.7, 64.8], [-149.09, 64.56], [-150.63, 65.0], [-152.08, 65.17]];
const KUSKO = [[-154.6, 62.9], [-156.3, 61.6], [-158.5, 61.2], [-160.6, 60.6], [-162.0, 60.0]];
const ISLANDS = [[[-166.4, 60.4], [-165.6, 60.3], [-165.5, 59.8], [-166.6, 59.9]], [[-171.7, 63.8], [-169.5, 63.4], [-168.7, 63.15], [-170.5, 63.0], [-171.8, 63.4]], [[-154.0, 58.0], [-152.3, 58.3], [-152.0, 57.4], [-153.5, 56.8], [-154.6, 57.2]],
  [[-180, 69], [-172.0, 66.0], [-170.0, 65.9], [-169.7, 65.4], [-172.5, 64.4], [-173.5, 64.3], [-177, 65.0], [-180, 65]]];
function buildMap(scene) {
  const g = new THREE.Group(); scene.add(g); S.map = g; g.visible = false; H.map = () => 0;
  const LO0 = -180, LO1 = -128, LA0 = 52, LA1 = 72, W = 2048, Hh = 2048;
  const X = lon => (lon - LO0) / (LO1 - LO0) * W, Y = lat => (1 - (lat - LA0) / (LA1 - LA0)) * Hh;
  const poly = (c, pts) => { c.beginPath(); pts.forEach(([lo, la], i) => i ? c.lineTo(X(lo), Y(la)) : c.moveTo(X(lo), Y(la))); c.closePath(); };
  const tex = canvasTex(W, Hh, (c, w, h) => { const r = rng(5);
    c.fillStyle = '#5a6e78'; c.fillRect(0, 0, w, h);                                          // sea
    c.strokeStyle = 'rgba(220,230,235,0.07)'; c.lineWidth = 2; for (let y = 0; y < h; y += 14) { c.beginPath(); c.moveTo(0, y); c.lineTo(w, y); c.stroke(); }
    for (const pts of [COAST, ...ISLANDS]) { poly(c, pts); c.fillStyle = '#d9c9a4'; c.fill(); c.strokeStyle = '#6a5440'; c.lineWidth = 5; c.stroke(); }
    // texture on the land
    c.save(); poly(c, COAST); c.clip(); for (let i = 0; i < 9000; i++) { c.fillStyle = r() < 0.5 ? 'rgba(120,90,60,0.07)' : 'rgba(255,250,235,0.07)'; c.fillRect(r() * w, r() * h, 4 + r() * 10, 3 + r() * 8); }
    const lat2 = la => la; c.fillStyle = 'rgba(255,255,255,0.18)'; c.fillRect(0, 0, w, Y(lat2(67.5)));                  // the snowy north, lighter
    c.restore();
    // rivers
    c.lineCap = 'round'; c.lineJoin = 'round'; for (const [pts, lw] of [[YUKON, 7], [TANANA, 5], [KUSKO, 5]]) { c.strokeStyle = '#6a8898'; c.lineWidth = lw; c.beginPath(); pts.forEach(([lo, la], i) => i ? c.lineTo(X(lo), Y(la)) : c.moveTo(X(lo), Y(la))); c.stroke(); }
    // graticule
    c.strokeStyle = 'rgba(60,40,30,0.18)'; c.lineWidth = 1.5; c.setLineDash([8, 8]); for (let lo = -180; lo <= -130; lo += 5) { c.beginPath(); c.moveTo(X(lo), 0); c.lineTo(X(lo), h); c.stroke(); } for (let la = 55; la <= 70; la += 5) { c.beginPath(); c.moveTo(0, Y(la)); c.lineTo(w, Y(la)); c.stroke(); }
    c.setLineDash([]); c.font = 'italic 600 34px "Playfair Display"'; c.fillStyle = 'rgba(230,240,245,0.55)'; c.textAlign = 'center'; c.fillText('Bering Sea', X(-172), Y(59)); c.fillText('Gulf of Alaska', X(-146), Y(57.5)); c.fillText('Norton Sound', X(-163.3), Y(63.45));
    c.font = '600 40px Rubik'; c.fillStyle = 'rgba(80,60,40,0.55)'; c.fillText('A L A S K A', X(-152), Y(67.2)); c.font = '600 26px Rubik'; c.fillText('CANADA', X(-135.5), Y(64)); c.fillText('RUSSIA', X(-176), Y(67)); });
  const wkm = (LO1 - LO0), hkm = (LA1 - LA0);
  // the plane is laid out in map units: x = (lon - LON0) * KX, z = -(lat - LAT0) * KZ
  const pw = wkm * KX, ph = hkm * KZ; const plane = mesh(new THREE.PlaneGeometry(pw, ph), new THREE.MeshStandardMaterial({ map: tex, roughness: 0.95 }), { cast: false, receive: true });
  plane.rotation.x = -Math.PI / 2; plane.position.set(((LO0 + LO1) / 2 - LON0) * KX, 0, -((LA0 + LA1) / 2 - LAT0) * KZ); g.add(plane);
  // mountains: the Alaska Range and the Brooks Range as low-poly peaks
  const R = rng(91); const mt = [];
  const range = (pts, n, hmax) => { for (let i = 0; i < n; i++) { const k = R() * (pts.length - 1), j = Math.floor(k), u = k - j; const lo = pts[j][0] + (pts[j + 1][0] - pts[j][0]) * u + (R() - 0.5) * 0.8, la = pts[j][1] + (pts[j + 1][1] - pts[j][1]) * u + (R() - 0.5) * 0.4;
    const p = MAPLL(lo, la), hh = hmax * (0.4 + R() * 0.6); mt.push(colored(G(new THREE.ConeGeometry(hh * 0.9, hh, 5), p.x, hh / 2, p.z, 0, R() * 3), '#b8a88a')); mt.push(colored(G(new THREE.ConeGeometry(hh * 0.36, hh * 0.4, 5), p.x, hh * 0.8, p.z, 0, R() * 3), '#f2f0ea')); } };
  range([[-155.5, 61.5], [-152.5, 62.6], [-150.5, 63.1], [-147.5, 63.4], [-144, 63.0], [-141.5, 62.5]], 70, 3.2);
  range([[-162, 68.2], [-157, 68.0], [-152, 68.2], [-147, 68.4], [-142, 68.6]], 60, 2.4);
  range([[-145, 61.5], [-141.5, 61.0], [-139, 60.5]], 25, 3.0);
  g.add(mesh(mergeGeometries(mt), vcMat(), { cast: true }));
  // the route (drawn progressively by the scene) and the train line
  const toV = ll => ll.map(([lo, la]) => MAPLL(lo, la).setY(0.12));
  const routeCurve = new THREE.CatmullRomCurve3(toV(ROUTE_LL), false, 'catmullrom', 0.3);
  const route = mesh(new THREE.TubeGeometry(routeCurve, 400, 0.38, 6, false), mat('#d8402e', { emissive: '#b0301e', ei: 0.4, flat: false }), { cast: false }); route.userData.noAO = true; g.add(route);
  const trainCurve = new THREE.CatmullRomCurve3(toV(TRAIN_LL), false, 'catmullrom', 0.3);
  const train = mesh(new THREE.TubeGeometry(trainCurve, 200, 0.26, 6, false), mat('#2a2622', { flat: false }), { cast: false }); g.add(train);
  // dashes: hide every other ring of the train tube by drawing it as separate short tubes instead
  g.remove(train); const dash = []; for (let i = 0; i < 40; i++) { const a = i / 40, b = a + 0.6 / 40; dash.push(new THREE.TubeGeometry(new THREE.CatmullRomCurve3([trainCurve.getPoint(a), trainCurve.getPoint((a + b) / 2), trainCurve.getPoint(b)]), 3, 0.26, 5, false)); }
  const trainM = mesh(mergeGeometries(dash), mat('#2a2622', { flat: false }), { cast: false }); g.add(trainM);
  // town dots and the 20 relay markers
  const dotM = () => mat('#f6eedf', { flat: false }); const dots = {};
  for (const k of ['nome', 'anch', 'nenana']) { const d = mesh(cyl(0.9, 0.9, 0.35, 16), dotM(), { cast: false }); d.position.copy(MAPPINS[k]).setY(0.2); g.add(d); dots[k] = d; }
  const relays = []; for (let i = 0; i < 20; i++) { const d = mesh(cyl(0.5, 0.5, 0.4, 12), mat('#f6eedf', { emissive: '#ffd0a0', ei: 0.3, flat: false }), { cast: false }); d.position.copy(routeCurve.getPoint(i / 19)).setY(0.3); g.add(d); relays.push(d); }
  g.userData = { route, routeCurve, train: trainM, dots, relays, routeIdx: route.geometry.index.count };
  return g;
}

export function buildSets(scene) { makeTextures(); buildNome(scene); buildWard(scene); buildTrail(scene); buildNenana(scene); buildIce(scene); buildPark(scene); buildMap(scene); }
